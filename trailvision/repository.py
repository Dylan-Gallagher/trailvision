from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .demo import TelemetrySample
from .models import AnalysisResult, Detection


def _decode_json_column(
    row: sqlite3.Row, encoded_name: str, decoded_name: str
) -> dict[str, Any]:
    result = dict(row)
    result[decoded_name] = json.loads(result.pop(encoded_name))
    return result


class SessionRepository:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    source_name TEXT NOT NULL,
                    duration REAL NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                    timestamp REAL NOT NULL,
                    kind TEXT NOT NULL,
                    source TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    trail_name TEXT,
                    evidence_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS fused_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                    timestamp REAL NOT NULL,
                    kind TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    trail_name TEXT,
                    contributors_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS trail_runs (
                    id TEXT NOT NULL,
                    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                    trail_name TEXT NOT NULL,
                    start_time REAL NOT NULL,
                    finish_time REAL NOT NULL,
                    duration REAL NOT NULL,
                    confidence REAL NOT NULL,
                    PRIMARY KEY (session_id, id)
                );
                CREATE TABLE IF NOT EXISTS telemetry (
                    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                    timestamp REAL NOT NULL,
                    speed_kph REAL NOT NULL,
                    acceleration_g REAL NOT NULL,
                    visual_motion REAL NOT NULL,
                    PRIMARY KEY (session_id, timestamp)
                );
                """
            )

    def replace_session(
        self,
        session_id: str,
        *,
        title: str,
        source_name: str,
        duration: float,
        detections: Iterable[Detection],
        analysis: AnalysisResult,
        telemetry: Iterable[TelemetrySample],
    ) -> None:
        created_at = datetime.now(UTC).isoformat()
        with self._connect() as connection:
            connection.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
            connection.execute(
                "INSERT INTO sessions VALUES (?, ?, ?, ?, ?)",
                (session_id, title, source_name, duration, created_at),
            )
            connection.executemany(
                """
                INSERT INTO detections (
                    session_id, timestamp, kind, source, confidence, trail_name,
                    evidence_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        session_id,
                        item.timestamp,
                        item.kind,
                        item.source,
                        item.confidence,
                        item.trail_name,
                        json.dumps(item.evidence, separators=(",", ":")),
                    )
                    for item in detections
                ],
            )
            connection.executemany(
                """
                INSERT INTO fused_events (
                    session_id, timestamp, kind, confidence, trail_name,
                    contributors_json
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        session_id,
                        item.timestamp,
                        item.kind,
                        item.confidence,
                        item.trail_name,
                        json.dumps(
                            [
                                contributor.to_dict()
                                for contributor in item.contributors
                            ],
                            separators=(",", ":"),
                        ),
                    )
                    for item in analysis.events
                ],
            )
            connection.executemany(
                """
                INSERT INTO trail_runs VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        item.id,
                        session_id,
                        item.trail_name,
                        item.start_time,
                        item.finish_time,
                        item.duration,
                        item.confidence,
                    )
                    for item in analysis.runs
                ],
            )
            connection.executemany(
                "INSERT INTO telemetry VALUES (?, ?, ?, ?, ?)",
                [
                    (
                        session_id,
                        item.timestamp,
                        item.speed_kph,
                        item.acceleration_g,
                        item.visual_motion,
                    )
                    for item in telemetry
                ],
            )

    def list_sessions(self) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT s.*, COUNT(r.id) AS run_count,
                       COALESCE(MIN(r.duration), 0) AS best_time
                FROM sessions s
                LEFT JOIN trail_runs r ON r.session_id = s.id
                GROUP BY s.id
                ORDER BY s.created_at DESC
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def get_session(self, session_id: str) -> dict[str, Any] | None:
        with self._connect() as connection:
            session = connection.execute(
                "SELECT * FROM sessions WHERE id = ?", (session_id,)
            ).fetchone()
            if session is None:
                return None
            detections = connection.execute(
                "SELECT * FROM detections WHERE session_id = ? ORDER BY timestamp",
                (session_id,),
            ).fetchall()
            events = connection.execute(
                "SELECT * FROM fused_events WHERE session_id = ? ORDER BY timestamp",
                (session_id,),
            ).fetchall()
            runs = connection.execute(
                "SELECT * FROM trail_runs WHERE session_id = ? ORDER BY start_time",
                (session_id,),
            ).fetchall()
            telemetry = connection.execute(
                "SELECT * FROM telemetry WHERE session_id = ? ORDER BY timestamp",
                (session_id,),
            ).fetchall()

        payload = dict(session)
        payload["detections"] = [
            _decode_json_column(row, "evidence_json", "evidence") for row in detections
        ]
        payload["events"] = [
            _decode_json_column(row, "contributors_json", "contributors")
            for row in events
        ]
        payload["runs"] = [dict(row) for row in runs]
        payload["telemetry"] = [dict(row) for row in telemetry]
        payload["anomalies"] = []
        return payload
