from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from math import prod

from .models import (
    AnalysisResult,
    Detection,
    DetectionSource,
    EventKind,
    FusedEvent,
    TrailRun,
)

SOURCE_RELIABILITY: dict[DetectionSource, float] = {
    DetectionSource.VOICE: 0.92,
    DetectionSource.IMU: 0.76,
    DetectionSource.VISION: 0.84,
    DetectionSource.MANUAL: 1.0,
}


def _cluster(
    detections: Iterable[Detection], window_seconds: float
) -> list[list[Detection]]:
    ordered = sorted(detections, key=lambda item: (item.kind, item.timestamp))
    clusters: list[list[Detection]] = []
    for detection in ordered:
        if (
            not clusters
            or clusters[-1][0].kind != detection.kind
            or detection.timestamp - clusters[-1][-1].timestamp > window_seconds
        ):
            clusters.append([detection])
        else:
            clusters[-1].append(detection)
    return clusters


def fuse_detections(
    detections: Iterable[Detection], window_seconds: float = 1.25
) -> tuple[FusedEvent, ...]:
    """Fuse nearby, same-kind observations without hiding their provenance."""
    if window_seconds <= 0:
        raise ValueError("fusion window must be positive")

    events: list[FusedEvent] = []
    for cluster in _cluster(detections, window_seconds):
        weights = [
            item.confidence * SOURCE_RELIABILITY[item.source] for item in cluster
        ]
        weight_sum = sum(weights)
        if weight_sum == 0:
            continue
        timestamp = (
            sum(
                item.timestamp * weight
                for item, weight in zip(cluster, weights, strict=True)
            )
            / weight_sum
        )
        confidence = 1.0 - prod(1.0 - min(weight, 0.999) for weight in weights)

        names: defaultdict[str, float] = defaultdict(float)
        for item, weight in zip(cluster, weights, strict=True):
            if item.trail_name:
                names[item.trail_name.strip()] += weight
        trail_name = max(names, key=names.get) if names else None
        events.append(
            FusedEvent(
                timestamp=timestamp,
                kind=cluster[0].kind,
                confidence=confidence,
                trail_name=trail_name,
                contributors=tuple(sorted(cluster, key=lambda item: item.timestamp)),
            )
        )
    return tuple(sorted(events, key=lambda event: event.timestamp))


def pair_runs(
    events: Iterable[FusedEvent],
    min_duration: float = 3.0,
    max_duration: float = 3600.0,
) -> tuple[tuple[TrailRun, ...], tuple[str, ...]]:
    active: FusedEvent | None = None
    runs: list[TrailRun] = []
    anomalies: list[str] = []
    for event in sorted(events, key=lambda item: item.timestamp):
        if event.kind is EventKind.START:
            if active is not None:
                anomalies.append(f"start_while_active@{event.timestamp:.3f}")
            active = event
            continue
        if active is None:
            anomalies.append(f"orphan_finish@{event.timestamp:.3f}")
            continue

        duration = event.timestamp - active.timestamp
        if not min_duration <= duration <= max_duration:
            anomalies.append(f"invalid_duration:{duration:.3f}@{event.timestamp:.3f}")
            active = None
            continue
        trail_name = active.trail_name or "Untitled trail"
        runs.append(
            TrailRun(
                id=f"run-{len(runs) + 1:03d}",
                trail_name=trail_name,
                start_time=active.timestamp,
                finish_time=event.timestamp,
                duration=duration,
                confidence=(active.confidence * event.confidence) ** 0.5,
            )
        )
        active = None
    if active is not None:
        anomalies.append(f"unclosed_start@{active.timestamp:.3f}")
    return tuple(runs), tuple(anomalies)


def analyze(detections: Iterable[Detection]) -> AnalysisResult:
    events = fuse_detections(detections)
    runs, anomalies = pair_runs(events)
    return AnalysisResult(events=events, runs=runs, anomalies=anomalies)
