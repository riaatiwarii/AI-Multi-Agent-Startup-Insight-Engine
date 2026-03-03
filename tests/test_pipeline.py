from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_pipeline_run_and_history() -> None:
    client = TestClient(app)
    payload = {
        "topic": "ai appointment follow up",
        "budget_usd": 900,
        "target_region": "US",
        "use_llm": False,
    }
    response = client.post("/pipeline/run", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["market_research"]["signals"]
    assert "executive_summary" in data
    assert data["run_id"] >= 1

    history = client.get("/pipeline/runs?limit=5")
    assert history.status_code == 200
    assert len(history.json()) >= 1
