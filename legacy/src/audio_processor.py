import os
from moviepy.video.io.VideoFileClip import VideoFileClip
from pathlib import Path


class AudioProcessor:
    def __init__(self, video_path: str):
        self.video_path = Path(video_path)
        self.audio_path = self.video_path.with_suffix(".wav")

    def extract_audio(self) -> str:
        if not self.video_path.exists():
            raise FileNotFoundError(f"Video file not found: {self.video_path}")

        video = VideoFileClip(str(self.video_path))
        video.audio.write_audiofile(str(self.audio_path))
        video.close()

        return str(self.audio_path)

    def cleanup(self):
        if self.audio_path.exists():
            os.remove(self.audio_path)
