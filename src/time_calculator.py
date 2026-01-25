from typing import List, Tuple, Optional
from datetime import datetime
from .models import TrailRun


class TimeCalculator:
    def __init__(self):
        pass

    def calculate_runs(
        self, events: List[Tuple[float, str]], video_filename: str
    ) -> List[TrailRun]:
        runs = []
        current_trail: Optional[str] = None
        start_time: Optional[float] = None

        for timestamp, event in events:
            if event.startswith("START:"):
                trail_name = event[6:]
                current_trail = trail_name
                start_time = timestamp
            elif (
                event == "STOP" and start_time is not None and current_trail is not None
            ):
                duration = timestamp - start_time
                run = TrailRun(
                    trail_name=current_trail,
                    video_filename=video_filename,
                    start_time=start_time,
                    stop_time=timestamp,
                    duration=duration,
                    date_created=datetime.now(),
                )
                runs.append(run)
                current_trail = None
                start_time = None

        return runs
