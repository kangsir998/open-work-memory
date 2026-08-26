from __future__ import annotations

import argparse
import json
from pathlib import Path

from .models import Observation, WorkItem
from .projection import MarkdownProjector


def main() -> None:
    parser = argparse.ArgumentParser(description="Export body-free work memory to Markdown.")
    parser.add_argument("--input", type=Path, required=True, help="Sanitized JSON input")
    parser.add_argument("--vault", type=Path, required=True, help="Markdown destination")
    parser.add_argument("--day", required=True, help="Local day in YYYY-MM-DD")
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    observations = [Observation(**item) for item in payload.get("observations", [])]
    items = [
        WorkItem(**{**item, "people": tuple(item.get("people", []))})
        for item in payload.get("items", [])
    ]
    MarkdownProjector(args.vault).export_all(args.day, observations, items)


if __name__ == "__main__":
    main()
