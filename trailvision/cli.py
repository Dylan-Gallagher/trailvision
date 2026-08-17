from __future__ import annotations

import argparse
import json
from pathlib import Path

import uvicorn

from .api import create_app, seed_demo
from .repository import SessionRepository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trailvision",
        description="Multimodal timing and telemetry for action-sports video",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    demo = subcommands.add_parser("demo", help="seed deterministic replay data")
    demo.add_argument("--db", type=Path, default=Path("data/trailvision.db"))
    demo.add_argument("--json", action="store_true", help="print the session payload")

    serve = subcommands.add_parser("serve", help="run the API and review dashboard")
    serve.add_argument("--db", type=Path, default=Path("data/trailvision.db"))
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8080)
    return parser


def main() -> None:
    arguments = build_parser().parse_args()
    if arguments.command == "demo":
        repository = SessionRepository(arguments.db)
        session_id = seed_demo(repository)
        if arguments.json:
            print(json.dumps(repository.get_session(session_id), indent=2))
        else:
            print(f"seeded {session_id} in {arguments.db}")
        return

    application = create_app(arguments.db)
    uvicorn.run(application, host=arguments.host, port=arguments.port)


if __name__ == "__main__":
    main()
