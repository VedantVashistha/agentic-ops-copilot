@'
# Agentic Ops Copilot

An autonomous AI operations assistant built with **FastAPI**, **LangGraph**, **LangChain**, and **Google Gemini (`gemini-3.5-flash-lite`)**. It routes natural-language business questions across structured **SQLite** sales data and an unstructured **ChromaDB** policy vector store, logging every interaction and tool call for auditability.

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
