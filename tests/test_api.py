from unittest.mock import patch
from fastapi.testclient import TestClient
import app.main as main_module


class DummyMsg:
    def __init__(self, content: str, msg_type: str = "ai", name: str | None = None):
        self.content = content
        self.type = msg_type
        self.name = name


class DummyAgent:
    def invoke(self, payload):
        return {
            "messages": [
                DummyMsg(payload["messages"][0][1], "human"),
                DummyMsg("", "tool", name="query_sales_db"),
                DummyMsg("West CloudSuite Q4 revenue is 210000.0.", "ai"),
            ]
        }


def test_health():
    with TestClient(main_module.app) as client:
        res = client.get("/health")
        assert res.status_code == 200
        assert res.json() == {"status": "ok"}


def test_ask_endpoint():
    with patch.object(main_module, "build_agent", return_value=DummyAgent()):
        with TestClient(main_module.app) as client:
            res = client.post("/ask", json={"question": "What is Q4 revenue?"})
            assert res.status_code == 200
            data = res.json()
            assert "210000.0" in data["answer"]
            assert data["tools_used"] == ["query_sales_db"]
