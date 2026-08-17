from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any


class EventKind(StrEnum):
    START = "start"
    FINISH = "finish"


class DetectionSource(StrEnum):
    VOICE = "voice"
    IMU = "imu"
    VISION = "vision"
    MANUAL = "manual"


@dataclass(frozen=True, slots=True)
class Detection:
    timestamp: float
    kind: EventKind
    source: DetectionSource
    confidence: float
    trail_name: str | None = None
    evidence: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.timestamp < 0:
            raise ValueError("detection timestamp cannot be negative")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("detection confidence must be between 0 and 1")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class FusedEvent:
    timestamp: float
    kind: EventKind
    confidence: float
    trail_name: str | None
    contributors: tuple[Detection, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "kind": self.kind,
            "confidence": self.confidence,
            "trail_name": self.trail_name,
            "contributors": [item.to_dict() for item in self.contributors],
        }


@dataclass(frozen=True, slots=True)
class TrailRun:
    id: str
    trail_name: str
    start_time: float
    finish_time: float
    duration: float
    confidence: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    events: tuple[FusedEvent, ...]
    runs: tuple[TrailRun, ...]
    anomalies: tuple[str, ...]
