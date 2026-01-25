import whisper
import re
from typing import List, Dict, Optional, Tuple


class SpeechDetector:
    def __init__(self, model_size: str = "medium"):
        self.model_size = model_size
        self.model = whisper.load_model(model_size)

    def transcribe(self, audio_path: str, word_timestamps: bool = True) -> Dict:
        result = self.model.transcribe(audio_path, word_timestamps=word_timestamps)
        return result

    def extract_start_stop_times(
        self, transcription: Dict, debug: bool = False
    ) -> List[Tuple[float, str]]:
        start_stop_events = []
        start_pattern = re.compile(
            r"(?:start|begin)\s+([A-Za-z0-9\s]+?)(?:\s+(?:and|so|yeah|oh|okay|well|um|uh|but|then|now|we'll|we're|i'm|it's|that's|this is)|$)",
            re.IGNORECASE,
        )
        stop_pattern = re.compile(r"(?:stop|end|finish)", re.IGNORECASE)

        if debug:
            print(f"\n🔍 Debug - Transcription:")
            print("=" * 60)

        for segment in transcription["segments"]:
            text = segment["text"].strip()

            if debug and "words" in segment:
                print(f"\n[{segment['start']:.2f}s - {segment['end']:.2f}s] {text}")

            start_match = start_pattern.search(text)
            stop_match = stop_pattern.search(text)

            if "words" in segment:
                for word in segment["words"]:
                    word_text = word["word"].lower().strip()
                    word_start = word["start"]
                    word_end = word["end"]

                    if debug and "words" in segment:
                        print(f"  [{word_start:.2f}s - {word_end:.2f}s] {word['word']}")

                    if word_text == "start" and start_match:
                        trail_name = start_match.group(1).strip()
                        trail_name = re.sub(r"\s+", " ", trail_name)
                        if trail_name:
                            start_stop_events.append((word_end, f"START:{trail_name}"))
                            if debug:
                                print(f"    >>> START command at {word_end:.2f}s")
                    elif word_text == "stop" and stop_match and not start_match:
                        start_stop_events.append((word_start, "STOP"))
                        if debug:
                            print(f"    >>> STOP command at {word_start:.2f}s")

        if debug:
            print("=" * 60)
            print(f"\n🔍 Debug - Detected events:")
            for timestamp, event in start_stop_events:
                print(f"  [{timestamp:.2f}s] {event}")
            print()

        return start_stop_events
