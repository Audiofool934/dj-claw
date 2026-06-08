"""Command line interface for the public DJ Claw runtime."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .distill import distill_taste_memory
from .planner import build_generation_brief
from .storage import read_json, read_jsonl, write_json


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="djclaw", description="DJ Claw public runtime")
    subparsers = parser.add_subparsers(dest="command", required=True)

    distill = subparsers.add_parser("distill", help="Distill taste events into taste memory")
    distill.add_argument("--events", required=True, help="Input JSONL taste-event file")
    distill.add_argument("--profile-id", default="local", help="Profile id for the output memory")
    distill.add_argument("--out", help="Optional output JSON file")

    brief = subparsers.add_parser("brief", help="Build a generation brief from taste memory")
    brief.add_argument("--memory", required=True, help="Input taste-memory JSON file")
    brief.add_argument("--goal", required=True, help="Creative or recommendation goal")
    brief.add_argument("--scene", help="Listening scene or context")
    brief.add_argument("--title", help="Optional prompt-package title")
    brief.add_argument("--out", help="Optional output JSON file")

    args = parser.parse_args(argv)

    if args.command == "distill":
        result = distill_taste_memory(read_jsonl(args.events), profile_id=args.profile_id)
        return _emit(result, args.out)
    if args.command == "brief":
        result = build_generation_brief(read_json(args.memory), goal=args.goal, scene=args.scene, title=args.title)
        return _emit(result, args.out)
    raise AssertionError(f"Unhandled command: {args.command}")


def _emit(payload: dict, out: str | None) -> int:
    if out:
        write_json(Path(out), payload)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
