# Architecture

TrailVision is split at replayable data boundaries rather than framework
boundaries.

```text
video/audio/telemetry
        |
  modality adapters
 (voice / IMU / vision)
        |
 raw Detection candidates ----------------------+
        |                                        |
 confidence-weighted temporal fusion             | provenance
        |                                        |
 fused start/finish events <---------------------+
        |
 run-pairing state machine
        |
 SQLite replay package
        |
 FastAPI ---- OpenAPI
        |
 review dashboard + JSON export
```

The fusion layer imports only Python's standard library and TrailVision's data
models. It can run in an embedded ingest worker, an offline evaluator, or an API
process without changing its behavior.

SQLite writes a session transactionally. Reprocessing the same session ID
replaces the prior derived data, preventing duplicate runs while retaining a
simple replay contract. Raw candidates and fused events live in separate
tables; event contributors are serialized with the derived row so each result
is self-explaining through the API.

The browser has no privileged state. It requests session JSON, renders the
timeline and telemetry as SVG/DOM, and can export the same replay package shown
on screen. That keeps the UI deployable as static assets and the core usable
without it.

