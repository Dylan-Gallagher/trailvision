from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .demo import SESSION_ID, build_demo
from .repository import SessionRepository

PACKAGE_ROOT = Path(__file__).parent
STATIC_ROOT = PACKAGE_ROOT / "static"


def seed_demo(repository: SessionRepository) -> str:
    detections, analysis, telemetry = build_demo()
    repository.replace_session(
        SESSION_ID,
        title="Red Ridge · Evening laps",
        source_name="GX010184.MP4 + GoPro telemetry",
        duration=250.0,
        detections=detections,
        analysis=analysis,
        telemetry=telemetry,
    )
    return SESSION_ID


def create_app(database_path: str | Path | None = None) -> FastAPI:
    resolved_database = Path(
        database_path or os.environ.get("TRAILVISION_DB", "data/trailvision.db")
    )
    repository = SessionRepository(resolved_database)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        if not repository.list_sessions():
            seed_demo(repository)
        yield

    app = FastAPI(
        title="TrailVision API",
        version="0.2.0",
        description="Replayable multimodal timing for action-sports video",
        lifespan=lifespan,
    )
    app.state.repository = repository

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": "0.2.0"}

    @app.get("/api/sessions")
    def sessions() -> list[dict]:
        return repository.list_sessions()

    @app.get("/api/sessions/{session_id}")
    def session(session_id: str) -> dict:
        payload = repository.get_session(session_id)
        if payload is None:
            raise HTTPException(status_code=404, detail="session not found")
        return payload

    @app.post("/api/demo/reset")
    def reset_demo() -> dict[str, str]:
        return {"session_id": seed_demo(repository)}

    @app.get("/")
    def dashboard() -> FileResponse:
        return FileResponse(STATIC_ROOT / "index.html")

    app.mount("/static", StaticFiles(directory=STATIC_ROOT), name="static")
    return app


app = create_app()
