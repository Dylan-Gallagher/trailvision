from fastapi.testclient import TestClient

from trailvision.api import create_app
from trailvision.demo import SESSION_ID


def test_api_serves_seeded_replay(tmp_path) -> None:
    app = create_app(tmp_path / "api.db")

    with TestClient(app) as client:
        health = client.get("/api/health")
        sessions = client.get("/api/sessions")
        detail = client.get(f"/api/sessions/{SESSION_ID}")
        dashboard = client.get("/")

    assert health.json()["status"] == "ok"
    assert sessions.json()[0]["run_count"] == 3
    assert len(detail.json()["telemetry"]) == 501
    assert dashboard.status_code == 200
    assert "TrailVision" in dashboard.text


def test_unknown_session_is_404(tmp_path) -> None:
    with TestClient(create_app(tmp_path / "api.db")) as client:
        response = client.get("/api/sessions/not-real")

    assert response.status_code == 404
