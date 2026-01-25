import sqlite3
import os
from datetime import datetime
from typing import List, Optional, cast

from .models import TrailRun


class DatabaseManager:
    def __init__(self, db_path: str = "data/mtb_timings.db"):
        self.db_path = db_path
        self._ensure_db_dir()
        self._init_db()

    def _ensure_db_dir(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS trail_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trail_name TEXT NOT NULL,
                video_filename TEXT,
                start_time REAL,
                stop_time REAL,
                duration REAL,
                date_created TEXT
            )
        """
        )
        conn.commit()
        conn.close()

    def add_run(self, run: TrailRun) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO trail_runs (trail_name, video_filename, start_time, stop_time, duration, date_created)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                run.trail_name,
                run.video_filename,
                run.start_time,
                run.stop_time,
                run.duration,
                run.date_created.isoformat(),
            ),
        )
        run_id = cast(int, cursor.lastrowid)
        conn.commit()
        conn.close()
        return run_id

    def get_all_runs(self) -> List[TrailRun]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, trail_name, video_filename, start_time, stop_time, duration, date_created
            FROM trail_runs
            ORDER BY date_created DESC
        """
        )
        rows = cursor.fetchall()
        conn.close()

        return [
            TrailRun(
                id=row[0],
                trail_name=row[1],
                video_filename=row[2],
                start_time=row[3],
                stop_time=row[4],
                duration=row[5],
                date_created=datetime.fromisoformat(row[6]),
            )
            for row in rows
        ]

    def get_runs_by_trail(self, trail_name: str) -> List[TrailRun]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, trail_name, video_filename, start_time, stop_time, duration, date_created
            FROM trail_runs
            WHERE trail_name = ?
            ORDER BY date_created DESC
        """,
            (trail_name,),
        )
        rows = cursor.fetchall()
        conn.close()

        return [
            TrailRun(
                id=row[0],
                trail_name=row[1],
                video_filename=row[2],
                start_time=row[3],
                stop_time=row[4],
                duration=row[5],
                date_created=datetime.fromisoformat(row[6]),
            )
            for row in rows
        ]

    def get_unique_trails(self) -> List[str]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT DISTINCT trail_name
            FROM trail_runs
            ORDER BY trail_name
        """
        )
        trails = [row[0] for row in cursor.fetchall()]
        conn.close()
        return trails

    def delete_run(self, run_id: int) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM trail_runs WHERE id = ?", (run_id,))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
