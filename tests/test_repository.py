from trailvision.api import seed_demo
from trailvision.demo import SESSION_ID
from trailvision.repository import SessionRepository


def test_sqlite_round_trip_is_idempotent(tmp_path) -> None:
    repository = SessionRepository(tmp_path / "trailvision.db")

    seed_demo(repository)
    seed_demo(repository)
    payload = repository.get_session(SESSION_ID)

    assert payload is not None
    assert len(repository.list_sessions()) == 1
    assert len(payload["runs"]) == 3
    assert len(payload["events"]) == 6
    assert len(payload["detections"]) == 17
    assert len(payload["telemetry"]) == 501
