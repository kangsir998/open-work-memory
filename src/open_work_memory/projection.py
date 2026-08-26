from __future__ import annotations

import os
import re
from collections import defaultdict
from dataclasses import asdict
from datetime import date, timedelta
from pathlib import Path
from typing import Iterable

from .models import Observation, WorkItem


AUTO_START = "<!-- open-work-memory:auto:start -->"
AUTO_END = "<!-- open-work-memory:auto:end -->"


class MarkdownProjector:
    """One-way, privacy-preserving projection into a Markdown vault.

    The caller owns source data. This class receives body-free observations and
    explicitly confirmed work items, then preserves the user's manual section
    each time it refreshes the generated part of a note.
    """

    def __init__(self, vault: Path) -> None:
        self.vault = vault

    @staticmethod
    def _safe_stem(value: str) -> str:
        stem = re.sub(r"[\\/:*?\"<>|#\[\]]+", "-", value).strip(" .-")
        return stem[:80] or "untitled"

    @staticmethod
    def _day(value: str) -> str:
        return value[:10]

    @staticmethod
    def _average(values: list[float]) -> float | None:
        return round(sum(values) / len(values), 2) if values else None

    def _write(self, path: Path, text: str, manual_heading: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            current = path.read_text(encoding="utf-8")
            marker = f"\n{manual_heading}"
            if marker in current:
                text = text.split(marker, 1)[0] + marker + current.split(marker, 1)[1]
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(text.rstrip() + "\n", encoding="utf-8")
        os.replace(temporary, path)

    def export_day(
        self,
        day: str,
        observations: Iterable[Observation],
        items: Iterable[WorkItem],
    ) -> None:
        day_observations = [item for item in observations if self._day(item.observed_at) == day]
        confirmed = [item for item in items if item.confirmed]
        source_counts = defaultdict(int)
        state_counts = defaultdict(int)
        for item in day_observations:
            source_counts[item.source] += 1
            state_counts[item.state] += 1
        related = [item for item in confirmed if item.project_key or item.people]
        lines = [
            f"- Qualifying signals: **{len(day_observations)}**",
            f"- Direct: **{source_counts['direct']}** | Mentions: **{source_counts['mention']}** | Meetings: **{source_counts['meeting']}**",
            f"- Pending: **{state_counts['pending']}** | Closed: **{state_counts['closed']}** | Quiet: **{state_counts['quiet']}**",
        ]
        links = "\n".join(
            f"- [[Information/{self._safe_stem(item.key)}-{self._safe_stem(item.title)}|{item.title}]]"
            for item in related
        ) or "- No confirmed related items yet."
        self._write(
            self.vault / "Daily" / f"{day}.md",
            f"""---
type: daily-work-memory
date: \"{day}\"
privacy: body-free
---

# {day} work log

## Generated
{AUTO_START}
> This page stores operational counts and confirmed links, not chat transcripts.

{chr(10).join(lines)}

## Confirmed relationships
{links}
{AUTO_END}

## My notes

""",
            "## My notes",
        )

    def export_analysis(self, day: str, observations: Iterable[Observation]) -> None:
        rows = [item for item in observations if self._day(item.observed_at) == day]
        dimensions: dict[str, list[float]] = defaultdict(list)
        for row in rows:
            for key, value in row.reply_dimensions.items():
                dimensions[key].append(float(value))
        averages = "\n".join(
            f"- {key}: {average:.2f}"
            for key, values in sorted(dimensions.items())
            if (average := self._average(values)) is not None
        ) or "- No scored replies for this day."
        self._write(
            self.vault / "Analysis" / f"{day}.md",
            f"""---
type: work-observation
date: \"{day}\"
privacy: body-free
---

# {day} communication observation

## Generated
{AUTO_START}
> These are observable workflow signals, not personality, emotion, or performance judgments.

## Reply structure averages
{averages}
{AUTO_END}

## My reflection

""",
            "## My reflection",
        )

    def export_relationships(self, items: Iterable[WorkItem]) -> None:
        confirmed = [item for item in items if item.confirmed]
        item_lines = []
        for item in confirmed:
            people = ", ".join(item.people) or "No confirmed people"
            project = item.project_key or "No confirmed project"
            item_lines.append(f"- **{item.title}** · Project: {project} · People: {people}")
            self._write(
                self.vault / "Information" / f"{self._safe_stem(item.key)}-{self._safe_stem(item.title)}.md",
                f"""---
type: confirmed-work-item
key: \"{item.key}\"
status: \"{item.status}\"
privacy: body-free
---

# {item.title}

## Generated
{AUTO_START}
- Project: {project}
- People: {people}
{AUTO_END}

## My corrections

""",
                "## My corrections",
            )
        self._write(
            self.vault / "Information" / "relationships.md",
            f"""---
type: confirmed-relationship-overview
privacy: body-free
---

# People, work items, and projects

## Generated
{AUTO_START}
> Only explicitly confirmed records appear below.

{chr(10).join(item_lines) or '- No confirmed records yet.'}
{AUTO_END}

## My corrections

""",
            "## My corrections",
        )

    def export_trend(self, day: str, observations: Iterable[Observation]) -> None:
        end = date.fromisoformat(day)
        rows = list(observations)
        lines = []
        for offset in range(6, -1, -1):
            current = (end - timedelta(days=offset)).isoformat()
            count = sum(self._day(item.observed_at) == current for item in rows)
            lines.append(f"- [[Analysis/{current}|{current}]]: {count} qualifying signals")
        self._write(
            self.vault / "Trends" / "last-7-days.md",
            f"""---
type: work-trend
window_end: \"{day}\"
privacy: body-free
---

# Last 7 days

## Generated
{AUTO_START}
> Missing data does not prove that work did not occur.

{chr(10).join(lines)}
{AUTO_END}

## My review

""",
            "## My review",
        )

    def export_all(
        self,
        day: str,
        observations: Iterable[Observation],
        items: Iterable[WorkItem],
    ) -> None:
        observation_list = list(observations)
        item_list = list(items)
        self.export_day(day, observation_list, item_list)
        self.export_analysis(day, observation_list)
        self.export_relationships(item_list)
        self.export_trend(day, observation_list)
