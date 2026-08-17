from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

from .models import Detection, DetectionSource, EventKind

START_PATTERN = re.compile(r"\b(?:start|begin)\s+([\w][\w\s'-]{1,48})", re.IGNORECASE)
FINISH_PATTERN = re.compile(r"\b(?:stop|finish|end)\b", re.IGNORECASE)
FILLER_PATTERN = re.compile(
    r"\s+(?:and|so|yeah|okay|well|then|now|we(?:'re|'ll)?|i(?:'m)?|this)\b.*$",
    re.IGNORECASE,
)


def detections_from_transcript(
    transcript: Mapping[str, Any], minimum_confidence: float = 0.55
) -> tuple[Detection, ...]:
    """Convert a Whisper-compatible transcript into auditable candidates.

    Model execution is optional; this adapter only depends on the stable JSON
    boundary, which keeps timestamp parsing deterministic and unit-testable.
    """
    detections: list[Detection] = []
    segments: Sequence[Mapping[str, Any]] = transcript.get("segments", [])
    for segment in segments:
        text = str(segment.get("text", "")).strip()
        words: Sequence[Mapping[str, Any]] = segment.get("words", [])
        confidence = float(segment.get("confidence", 0.85))
        if confidence < minimum_confidence:
            continue

        start_match = START_PATTERN.search(text)
        if start_match:
            trail_name = FILLER_PATTERN.sub("", start_match.group(1)).strip()
            command_word = next(
                (
                    word
                    for word in words
                    if str(word.get("word", "")).strip().lower() in {"start", "begin"}
                ),
                None,
            )
            timestamp = float(
                command_word.get("end", segment.get("start", 0.0))
                if command_word
                else segment.get("start", 0.0)
            )
            detections.append(
                Detection(
                    timestamp=timestamp,
                    kind=EventKind.START,
                    source=DetectionSource.VOICE,
                    confidence=confidence,
                    trail_name=trail_name,
                    evidence={"text": text},
                )
            )
            continue

        if FINISH_PATTERN.search(text):
            command_word = next(
                (
                    word
                    for word in words
                    if str(word.get("word", "")).strip().lower()
                    in {"stop", "finish", "end"}
                ),
                None,
            )
            timestamp = float(
                command_word.get("start", segment.get("start", 0.0))
                if command_word
                else segment.get("start", 0.0)
            )
            detections.append(
                Detection(
                    timestamp=timestamp,
                    kind=EventKind.FINISH,
                    source=DetectionSource.VOICE,
                    confidence=confidence,
                    evidence={"text": text},
                )
            )
    return tuple(detections)
