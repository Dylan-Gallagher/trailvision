from trailvision.demo import demo_detections
from trailvision.fusion import analyze, fuse_detections
from trailvision.models import Detection, DetectionSource, EventKind


def test_demo_fuses_to_three_complete_runs() -> None:
    result = analyze(demo_detections())

    assert len(result.events) == 6
    assert len(result.runs) == 3
    assert result.anomalies == ()
    assert all(run.trail_name == "Red Ridge" for run in result.runs)
    assert result.runs[2].duration < result.runs[0].duration


def test_fusion_preserves_contributors_and_weights_timestamp() -> None:
    events = fuse_detections(
        [
            Detection(10.0, EventKind.START, DetectionSource.VOICE, 0.95, "A"),
            Detection(10.4, EventKind.START, DetectionSource.IMU, 0.60),
        ]
    )

    assert len(events) == 1
    assert len(events[0].contributors) == 2
    assert events[0].trail_name == "A"
    assert 10.0 < events[0].timestamp < 10.4
    assert events[0].confidence > 0.9


def test_orphan_finish_is_an_anomaly() -> None:
    result = analyze([Detection(5.0, EventKind.FINISH, DetectionSource.VISION, 0.8)])

    assert result.runs == ()
    assert result.anomalies == ("orphan_finish@5.000",)
