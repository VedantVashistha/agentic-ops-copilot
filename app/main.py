from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel
from app.db import init_db, log_interaction
from app.agent import build_agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Agentic Ops Copilot", lifespan=lifespan)


class QueryRequest(BaseModel):
    question: str


def _extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
            else:
                parts.append(str(item))
        return "\n".join(parts).strip()
    return str(content)


@app.get("/")
def root():
    return {"service": "Agentic Ops Copilot", "status": "ok", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask_agent(req: QueryRequest):
    agent = build_agent()
    result = agent.invoke({"messages": [("user", req.question)]})
    final_text = _extract_text(result["messages"][-1].content)
    tools_called = [
        m.name for m in result["messages"] if getattr(m, "type", "") == "tool"
    ]
    tool_summary = ",".join(tools_called) if tools_called else "none"
    log_interaction(req.question, tool_summary, final_text)
    return {"answer": final_text, "tools_used": tools_called}
