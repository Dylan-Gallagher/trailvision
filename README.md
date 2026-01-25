# MTB Trail Timing

A CLI tool for tracking your MTB trail times using voice detection on GoPro videos.

## Features

- 🎬 Extracts audio from GoPro MP4 videos
- 🎤 Uses Whisper AI to detect "Start [trail name]" and "Stop" voice commands
- ⏱️ Calculates trail duration automatically
- 💾 Stores runs in SQLite database
- 📊 View your times over time to track improvement
- 📤 Export data to JSON/CSV for future frontend integration

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd video-mtb-timing
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install the CLI tool:
```bash
pip install -e .
```

## Usage

### Process a Video

Process a GoPro video to detect trail start/stop times:

```bash
mtb-time process your_video.mp4
```

The tool will:
- Extract audio from the video
- Transcribe speech using Whisper AI
- Detect "Start [trail name]" and "Stop" commands
- Calculate durations and save to database

**Voice Commands:**
- Say **"Start [trail name]"** when you pass the start line (e.g., "Start North Shore")
- Say **"Stop"** when you reach the finish line

You can do multiple runs in one video - just repeat the start/stop pattern for each trail!

### List All Runs

View all your recorded runs:

```bash
mtb-time list-runs
```

### List Runs for a Specific Trail

Filter runs by trail name:

```bash
mtb-time list-runs --trail "North Shore"
```

### List All Trails

See all unique trails with statistics:

```bash
mtb-time list-trails
```

This shows:
- Trail name
- Total number of runs
- Average time across all runs

### Export Data

Export all runs to JSON:

```bash
mtb-time export-trails --format json
```

Export to CSV:

```bash
mtb-time export-trails --format csv
```

## Examples

**Track multiple trails in one video:**
1. Start recording
2. Say "Start Trail A"
3. Ride Trail A
4. Say "Stop"
5. Move to Trail B
6. Say "Start Trail B"
7. Ride Trail B
8. Say "Stop"
9. Stop recording

```bash
mtb-time process ride_2024-01-25.mp4
```

**See your progress on a specific trail:**

```bash
mtb-time list-runs --trail "North Shore"
mtb-time list-trails
```

## Requirements

- Python 3.8+
- GoPro videos in MP4 format
- Clear voice commands (no wind noise if possible)

## Tips for Best Results

- Speak clearly when saying start/stop commands
- Avoid recording with heavy wind noise
- Allow a moment of silence before and after commands
- Use consistent trail names for accurate tracking

## Database

All data is stored in `data/mtb_timings.db` (SQLite).

## Future Enhancements

- Web frontend for visualizing progress charts
- Video trimming to create isolated trail videos
- Multiple export formats
- Backup/sync to cloud storage

## License

MIT