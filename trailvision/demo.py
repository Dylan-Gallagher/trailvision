from __future__ import annotations

import math
from dataclasses import dataclass

from .fusion import analyze
from .models import AnalysisResult, Detection, DetectionSource, EventKind

SESSION_ID = "demo-red-ridge-2026"


@dataclass(frozen=True, slots=True)
class TelemetrySample:
    timestamp: float
    speed_kph: float
    acceleration_g: float
    visual_motion: float

    def to_dict(self) -> dict[str, float]:
        return {
            "timestamp": self.timestamp,
            "speed_kph": self.speed_kph,
            "acceleration_g": self.acceleration_g,
            "visual_motion": self.visual_motion,
        }


def demo_detections() -> tuple[Detection, ...]:
    """Deterministic candidates from three independently modelled modalities."""
    candidates: list[Detection] = []
    runs = [
        (12.30, 74.65, "Red Ridge"),
        (93.05, 153.15, "Red Ridge"),
        (174.40, 233.05, "Red Ridge"),
    ]
    offsets = {
        DetectionSource.VOICE: (0.00, 0.04),
        DetectionSource.IMU: (0.16, -0.11),
        DetectionSource.VISION: (-0.08, 0.14),
    }
    confidences = {
        DetectionSource.VOICE: (0.96, 0.94),
        DetectionSource.IMU: (0.78, 0.82),
        DetectionSource.VISION: (0.88, 0.90),
    }
    for run_index, (start, finish, trail) in enumerate(runs):
        for source, (start_offset, finish_offset) in offsets.items():
            # The second finish intentionally lacks voice evidence to demonstrate
            # that fusion can retain a high-confidence event without one modality.
            if run_index == 1 and source is DetectionSource.VOICE:
                candidates.append(
                    Detection(
                        timestamp=start + start_offset,
                        kind=EventKind.START,
                        source=source,
                        confidence=confidences[source][0],
                        trail_name=trail,
                        evidence={"phrase": "start Red Ridge"},
                    )
                )
                continue
            candidates.extend(
                [
                    Detection(
                        timestamp=start + start_offset,
                        kind=EventKind.START,
                        source=source,
                        confidence=confidences[source][0],
                        trail_name=trail if source is DetectionSource.VOICE else None,
                        evidence={"run_index": run_index + 1},
                    ),
                    Detection(
                        timestamp=finish + finish_offset,
                        kind=EventKind.FINISH,
                        source=source,
                        confidence=confidences[source][1],
                        evidence={"run_index": run_index + 1},
                    ),
                ]
            )
    return tuple(candidates)


def demo_telemetry(
    duration: float = 250.0, step: float = 0.5
) -> tuple[TelemetrySample, ...]:
    windows = [(12.3, 74.65), (93.05, 153.15), (174.4, 233.05)]
    samples: list[TelemetrySample] = []
    previous_speed = 0.0
    sample_count = int(duration / step) + 1
    for index in range(sample_count):
        timestamp = index * step
        active = next(
            (
                (start, finish)
                for start, finish in windows
                if start <= timestamp <= finish
            ),
            None,
        )
        if active is None:
            speed = max(0.0, 2.0 + 1.4 * math.sin(timestamp * 0.19))
            motion = 0.08 + 0.03 * math.sin(timestamp * 0.11)
        else:
            start, finish = active
            progress = (timestamp - start) / (finish - start)
            speed = (
                22.0
                + 8.0 * math.sin(progress * math.pi)
                + 3.2 * math.sin(timestamp * 0.41)
            )
            motion = 0.58 + 0.24 * abs(math.sin(timestamp * 0.73))
        acceleration = (speed - previous_speed) / 3.6 / step / 9.80665
        previous_speed = speed
        samples.append(
            TelemetrySample(
                timestamp=round(timestamp, 3),
                speed_kph=round(speed, 3),
                acceleration_g=round(acceleration, 4),
                visual_motion=round(max(0.0, min(motion, 1.0)), 4),
            )
        )
    return tuple(samples)


def build_demo() -> tuple[
    tuple[Detection, ...], AnalysisResult, tuple[TelemetrySample, ...]
]:
    detections = demo_detections()
    return detections, analyze(detections), demo_telemetry()
