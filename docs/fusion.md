# Fusion design

Each candidate has a timestamp, event kind, modality, confidence, optional
trail name, and evidence payload. TrailVision clusters same-kind candidates
inside a 1.25-second window.

For candidate confidence `c` and modality reliability `r`, the timestamp weight
is `c × r`. The fused timestamp is their weighted mean. Combined confidence is
the complement of all weighted candidates failing:

```text
confidence = 1 - product(1 - min(c × r, 0.999))
```

This is a practical evidence-aggregation heuristic, not a calibrated
probability model. Its assumptions are visible in code and can be replaced by
a learned calibration layer once labelled field data exists.

Fused events pass through a small state machine:

- `START` opens a run; a second start emits `start_while_active`.
- `FINISH` closes the run; a finish without a start emits `orphan_finish`.
- durations outside the configured range emit `invalid_duration`.
- an open start at end-of-stream emits `unclosed_start`.

The deterministic demo deliberately removes voice evidence from one finish.
The two remaining modalities still produce a run, but its confidence is lower
and the dashboard shows exactly which evidence was absent.

