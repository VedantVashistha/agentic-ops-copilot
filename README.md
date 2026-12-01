# Agentic Ops Copilot

An autonomous AI operations assistant built with **FastAPI**, **LangGraph**, **LangChain**, and **Google Gemini (`gemini-3.5-flash-lite`)**. It routes natural-language business questions across structured **SQLite** sales data and an unstructured **ChromaDB** policy vector store, logging every interaction and tool call for auditability.

## Live Demo
- **Interactive API Docs (Swagger UI):** [https://agentic-ops-copilot.onrender.com/docs](https://agentic-ops-copilot.onrender.com/docs)

## Architecture

```text
User Query (POST /ask)
        │
        ▼
┌───────────────────┐
│   FastAPI App     │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐      ┌──────────────────────────────────┐
│  LangGraph ReAct  │─────▶│ Tool 1: query_sales_db (SQLite)  │
│  Agent (Gemini)   │      │ Read-only SELECT sandbox         │
└─────────┬─────────┘      └──────────────────────────────────┘
          │
          │                ┌──────────────────────────────────┐
          └───────────────▶│ Tool 2: lookup_policy_docs       │
                           │ ChromaDB semantic vector search  │
                           └──────────────────────────────────┘
          │
          ▼
  Audit Log (agent_logs table) ──▶ JSON Response (answer + tools_used)
```

## Key Features
- **Tool-Routing ReAct Agent:** Decides autonomously whether to query numeric metrics, retrieve company SLA/refund policies, or combine both in a single turn.
- **SQL Injection & Mutation Guard:** Enforces read-only `SELECT` execution on `ops_data.db`, blocking `DROP`, `DELETE`, `UPDATE`, and `INSERT` statements from LLM-generated queries.
- **Semantic Policy Retrieval (RAG):** Indexes SLA, refund, and approval rules in ChromaDB for natural-language lookup.
- **Audit Trail:** Persists every user prompt, invoked tool list, final answer, and UTC timestamp in SQLite (`agent_logs`).
- **Automated CI:** Runs deterministic `pytest` API tests on every push via GitHub Actions without requiring external API keys.

## Tech Stack
- **Backend:** Python 3.12, FastAPI, Uvicorn, Pydantic
- **Agent & LLM:** LangGraph, LangChain, `langchain-google-genai` (`gemini-3.5-flash-lite`)
- **Data & Storage:** SQLite (`ops_data.db`), ChromaDB
- **Testing & CI/CD:** Pytest, HTTPX, GitHub Actions, Render

## Project Structure

```text
agentic-ops-copilot/
├── app/
│   ├── __init__.py
│   ├── agent.py       # LangGraph ReAct agent and tool definitions
│   ├── db.py          # SQLite schema, seed data, read-only SQL runner, audit logs
│   ├── main.py        # FastAPI application and endpoints
│   └── rag.py         # ChromaDB collection and policy search
├── tests/
│   └── test_api.py    # Unit and endpoint tests with mocked agent
├── .github/workflows/
│   └── ci.yml         # GitHub Actions pytest pipeline
├── requirements.txt
└── README.md
```

## Local Setup

1. **Clone the repository and create a virtual environment:**
   ```powershell
   git clone [https://github.com/](https://github.com/)<your-username>/agentic-ops-copilot.git
   cd agentic-ops-copilot
   py -3.12 -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Set your Gemini API key and start the server:**
   ```powershell
   $env:GOOGLE_API_KEY="your_gemini_api_key"
   uvicorn app.main:app --reload --port 8000
   ```

3. **Open interactive API docs:**
   Visit `http://127.0.0.1:8000/docs` in your browser.

## API Usage

### Health Check
```bash
curl [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
```
```json
{
  "status": "ok"
}
```

### Ask Operations Agent
```bash
curl -X POST [http://127.0.0.1:8000/ask](http://127.0.0.1:8000/ask) \
  -H "Content-Type: application/json" \
  -d '{"question": "What is total CloudSuite revenue and what is the Sev-1 SLA?"}'
```
```json
{
  "answer": "The total revenue for CloudSuite is $355,000, and the Enterprise SLA response time for Sev-1 incidents is 1 hour.",
  "tools_used": [
    "query_sales_db",
    "lookup_policy_docs"
  ]
}
```

## Running Tests

```powershell
python -m pytest
```

## Deployment (Render)
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Environment Variable:** `GOOGLE_API_KEY`
