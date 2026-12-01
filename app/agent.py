from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from app.db import run_readonly_sql
from app.rag import search_policies


@tool
def query_sales_db(sql_query: str) -> str:
    """Run a read-only SQLite SELECT query on table `sales(id, region, product, revenue, quarter)`."""
    return run_readonly_sql(sql_query)


@tool
def lookup_policy_docs(topic: str) -> str:
    """Search company SLA, refund, and discount policies from the vector database."""
    return search_policies(topic)


SYSTEM_PROMPT = """You are an Operations AI Analyst.
1. Use `query_sales_db` for numeric metrics, revenue, or regional sales.
2. Use `lookup_policy_docs` for SLA, refund, or discount rules.
3. Combine both tools if a question spans metrics and policy. Cite exact numbers."""


def build_agent():
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)
    return create_react_agent(
        llm,
        tools=[query_sales_db, lookup_policy_docs],
        prompt=SYSTEM_PROMPT,
    )
