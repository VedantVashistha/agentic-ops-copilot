import sqlite3
from datetime import datetime, timezone

DB_PATH = "ops_data.db"


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY,
            region TEXT,
            product TEXT,
            revenue REAL,
            quarter TEXT
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS agent_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT,
            tool_used TEXT,
            response TEXT,
            created_at TEXT
        )
        """
    )
    cur.execute("SELECT COUNT(*) FROM sales")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO sales (region, product, revenue, quarter) VALUES (?, ?, ?, ?)",
            [
                ("North", "CloudSuite", 145000.0, "Q3"),
                ("South", "EdgeGateway", 98000.0, "Q3"),
                ("West", "CloudSuite", 210000.0, "Q4"),
            ],
        )
    conn.commit()
    conn.close()


def run_readonly_sql(query: str) -> str:
    normalized = query.strip().lower()
    if not normalized.startswith("select"):
        return "Error: Only SELECT queries are permitted."
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        rows = cur.execute(query).fetchall()
        return str(rows)
    except Exception as exc:
        return f"SQL Error: {exc}"
    finally:
        conn.close()


def log_interaction(query: str, tool_used: str, response: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO agent_logs (query, tool_used, response, created_at) VALUES (?, ?, ?, ?)",
        (query, tool_used, response, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()
