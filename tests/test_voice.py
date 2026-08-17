from trailvision.models import EventKind
from trailvision.voice import detections_from_transcript


def test_whisper_compatible_transcript_uses_word_timestamps() -> None:
    transcript = {
        "segments": [
            {
                "start": 8.0,
                "text": "Start Red Ridge and here we go",
                "confidence": 0.93,
                "words": [
                    {"word": " Start", "start": 8.1, "end": 8.35},
                    {"word": " Red", "start": 8.36, "end": 8.55},
                ],
            },
            {
                "start": 69.0,
                "text": "Finish!",
                "confidence": 0.89,
                "words": [{"word": " Finish", "start": 69.2, "end": 69.5}],
            },
        ]
    }

    detections = detections_from_transcript(transcript)

    assert [item.kind for item in detections] == [EventKind.START, EventKind.FINISH]
    assert detections[0].timestamp == 8.35
    assert detections[0].trail_name == "Red Ridge"
    assert detections[1].timestamp == 69.2
