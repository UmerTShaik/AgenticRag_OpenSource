from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_query_returns_grounded_answer() -> None:
    response = client.post(
        "/api/v1/query",
        json={"question": "What are common production pitfalls in Agentic RAG?"},
    )
    payload = response.json()

    assert response.status_code == 200
    assert payload["route"] == "retrieve"
    assert payload["citations"]
    assert "Grounded answer" in payload["answer"]
