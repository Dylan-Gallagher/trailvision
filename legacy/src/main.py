import typer
from .database import DatabaseManager
from .audio_processor import AudioProcessor
from .speech_detector import SpeechDetector
from .time_calculator import TimeCalculator

app = typer.Typer()
db = DatabaseManager()


@app.command()
def list_runs(
    trail: str = typer.Option(None, "--trail", "-t", help="Filter by trail name"),
):
    """List all trail runs, optionally filtered by trail name"""
    if trail:
        runs = db.get_runs_by_trail(trail)
        typer.echo(f"\n📊 Runs for '{trail}':\n")
    else:
        runs = db.get_all_runs()
        typer.echo("\n📊 All Trail Runs:\n")

    if not runs:
        typer.echo("No runs found.")
        return

    for run in runs:
        typer.echo(
            f"  [ID:{run.id}] {run.trail_name}: {run.duration_formatted} "
            f"({run.date_created.strftime('%Y-%m-%d %H:%M')})"
        )


@app.command()
def delete_run(run_id: int = typer.Argument(..., help="ID of the run to delete")):
    """Delete a specific run by ID"""
    success = db.delete_run(run_id)
    if success:
        typer.echo(f"\n✅ Deleted run {run_id}")
    else:
        typer.echo(f"\n❌ Run {run_id} not found")


@app.command()
def list_trails():
    """List all unique trail names"""
    trails = db.get_unique_trails()

    if not trails:
        typer.echo("\nNo trails found.")
        return

    typer.echo("\n🏔️  All Trails:\n")
    for trail in trails:
        trail_runs = db.get_runs_by_trail(trail)
        total_runs = len(trail_runs)
        avg_duration = (
            sum(r.duration for r in trail_runs) / total_runs if total_runs > 0 else 0
        )
        minutes = int(avg_duration // 60)
        seconds = avg_duration % 60
        typer.echo(
            f"  • {trail} ({total_runs} runs, avg: {minutes:02d}:{seconds:05.2f})"
        )


@app.command()
def export_trails(
    format: str = typer.Option(
        "json", "--format", "-f", help="Export format (json/csv)"
    ),
):
    """Export all trail runs to JSON or CSV"""
    runs = db.get_all_runs()

    if not runs:
        typer.echo("No runs to export.")
        return

    if format == "json":
        import json

        data = [
            {
                "trail_name": run.trail_name,
                "video_filename": run.video_filename,
                "start_time": run.start_time,
                "stop_time": run.stop_time,
                "duration": run.duration,
                "date_created": run.date_created.isoformat(),
            }
            for run in runs
        ]
        typer.echo(json.dumps(data, indent=2))
    elif format == "csv":
        import csv
        import sys
        from io import StringIO

        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(
            [
                "trail_name",
                "video_filename",
                "start_time",
                "stop_time",
                "duration",
                "date_created",
            ]
        )
        for run in runs:
            writer.writerow(
                [
                    run.trail_name,
                    run.video_filename,
                    run.start_time,
                    run.stop_time,
                    run.duration,
                    run.date_created.isoformat(),
                ]
            )
        typer.echo(output.getvalue())
    else:
        typer.echo(f"Unknown format: {format}. Use 'json' or 'csv'.")


@app.command()
def process_video(
    video_path: str = typer.Argument(..., help="Path to MP4 video file"),
    model: str = typer.Option(
        "medium",
        "--model",
        "-m",
        help="Whisper model size (tiny/base/small/medium/large)",
    ),
    debug: bool = typer.Option(
        False,
        "--debug",
        "-d",
        help="Show transcription debug output",
    ),
):
    """Process a video file to detect trail start/stop times"""
    try:
        typer.echo(f"\n🎬 Processing video: {video_path}")

        audio_processor = AudioProcessor(video_path)
        typer.echo("   Extracting audio...")
        audio_path = audio_processor.extract_audio()

        speech_detector = SpeechDetector(model_size=model)
        typer.echo(f"   Transcribing audio (using {model} model)...")
        transcription = speech_detector.transcribe(audio_path)

        typer.echo("   Extracting start/stop events...")
        events = speech_detector.extract_start_stop_times(transcription, debug=debug)

        audio_processor.cleanup()

        if not events:
            typer.echo("\n⚠️  No start/stop commands detected in video.")
            typer.echo("   Make sure you say 'Start [trail name]' and 'Stop' clearly.")
            return

        time_calculator = TimeCalculator()
        runs = time_calculator.calculate_runs(events, video_path)

        if not runs:
            typer.echo("\n⚠️  No complete start/stop pairs found.")
            typer.echo("   Ensure each trail has both a start and stop command.")
            return

        typer.echo(f"\n✅ Found {len(runs)} trail runs:")
        for run in runs:
            typer.echo(
                f"   • {run.trail_name}: {run.duration_formatted} "
                f"(start: {run.start_time:.1f}s, stop: {run.stop_time:.1f}s)"
            )

        for run in runs:
            db.add_run(run)

        typer.echo(f"\n💾 Saved {len(runs)} runs to database.")

    except FileNotFoundError as e:
        typer.echo(f"\n❌ Error: {e}")
        raise typer.Exit(code=1)
    except Exception as e:
        typer.echo(f"\n❌ Error processing video: {e}")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
