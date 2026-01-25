from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class TrailRun:
    trail_name: str
    video_filename: str
    start_time: float
    stop_time: float
    duration: float
    date_created: datetime
    id: Optional[int] = None

    @property
    def duration_formatted(self) -> str:
        minutes = int(self.duration // 60)
        seconds = self.duration % 60
        return f"{minutes:02d}:{seconds:05.2f}"
