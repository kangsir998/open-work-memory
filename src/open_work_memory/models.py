from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


@dataclass(frozen=True)
class Observation:
    """A body-free, timestamped operational signal.

    ``summary`` should already be redacted. Source message bodies never belong
    in this model or in the generated long-term pages.
    """

    observed_at: str
    source: Literal["direct", "mention", "meeting", "manual"]
    state: Literal["pending", "closed", "quiet"]
    reply_dimensions: dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class WorkItem:
    """A durable work entity written only after explicit confirmation."""

    key: str
    title: str
    status: str = "active"
    people: tuple[str, ...] = ()
    project_key: str = ""
    confirmed: bool = False
