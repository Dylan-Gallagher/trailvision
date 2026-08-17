# TrailVision

TrailVision is a local-first analysis and review system for action-sports video.
It turns noisy start/finish candidates from voice, IMU, and vision pipelines
into confidence-weighted, fully auditable trail runs with synchronized
telemetry.

![TrailVision session replay dashboard](docs/trailvision-dashboard.jpg)

## From prototype to product-shaped system

This repository began as Dylan Gallagher's `video-mtb-timing` CLI: extract
GoPro audio, run Whisper, recognize “start”/“stop,” and store times in SQLite.
That original implementation is preserved under `legacy/` and in the Git
history. Version 0.2 rebuilds the idea around deterministic domain logic,
provenance, replayability, an API, and a review UI.

## What is implemented

- confidence-weighted fusion of voice, IMU, vision, and manual detections;
- source reliability priors, timestamp fusion, and retained raw contributors;
- an explicit run-pairing state machine with anomaly reporting;
- a Whisper-compatible transcript adapter that uses word timestamps;
- normalized SQLite storage for sessions, raw candidates, fused events, runs,
  and 501-point telemetry replays;
- FastAPI endpoints, generated OpenAPI docs, and a responsive no-build web UI;
- a deterministic three-run replay that demonstrates missing-modality recovery;
- seven tests covering the core, transcript boundary, database, API, and UI
  delivery, plus Ruff and JavaScript syntax checks in CI.

The included demo data is synthetic and labelled as such. It proves the
pipeline and review workflow; it is not an accuracy claim for an untrained
vision model. Real model adapters can emit the same `Detection` contract and be
evaluated independently.

## Quick start

[`uv`](https://docs.astral.sh/uv/) is the fastest path:

```bash
uv sync --extra dev
uv run trailvision demo --db data/trailvision.db
uv run trailvision serve --db data/trailvision.db --port 8080
```

Open `http://127.0.0.1:8080`. API documentation is at `/docs`.

Run the quality gates:

```bash
uv run ruff format --check trailvision tests
uv run ruff check trailvision tests
uv run pytest
node --check trailvision/static/app.js
```

## Why the fusion boundary matters

Every model or sensor is an interchangeable producer of:

```python
Detection(
    timestamp=74.79,
    kind=EventKind.FINISH,
    source=DetectionSource.VISION,
    confidence=0.90,
    evidence={"run_index": 1},
)
```

The core combines candidates close in time, but never throws away their
provenance. A human can see which sources agreed, inspect confidence, and replay
the same analysis from stored inputs. The domain engine has no FastAPI,
database, Whisper, or browser dependency, so it remains easy to test.

See [architecture](docs/architecture.md) and [fusion design](docs/fusion.md)
for the deeper engineering notes.

## Repository map

- `trailvision/fusion.py`: deterministic event fusion and run state machine.
- `trailvision/voice.py`: Whisper JSON → voice candidates.
- `trailvision/repository.py`: transactional, idempotent SQLite replay store.
- `trailvision/api.py`: API and static dashboard delivery.
- `trailvision/static/`: responsive session-review interface.
- `tests/`: behavior and integration tests.
- `legacy/`: the original first-version implementation.

TrailVision is licensed under the MIT License.

