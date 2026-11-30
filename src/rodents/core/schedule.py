"""When the jiggler acts, and how its state reads to a person.

Rule: a window ``start``-``end`` on one day holds every time from ``start`` to ``end``
inclusive. When ``start`` is later than ``end`` the window crosses midnight (22:00-06:00) and
holds every time at or after ``start`` or at or before ``end``.
"""

from __future__ import annotations

from datetime import time
from typing import Literal

from pydantic import BaseModel, ConfigDict

from rodents.core.config import Config, parse_clock

State = Literal["stopped", "waiting", "active", "error"]

TITLES: dict[State, str] = {
    "stopped": "Stopped",
    "waiting": "Waiting",
    "active": "Active",
    "error": "Error",
}


class Status(BaseModel):
    """What the jiggler is doing now. ``state`` is the fact; the other text is for people."""

    model_config = ConfigDict(frozen=True)

    state: State
    title: str
    summary: str
    detail: str
    actions: int
    last_action: str
    config: Config


def in_working_hours(now: time, start: time, end: time) -> bool:
    """Return whether ``now`` is inside the window, which may cross midnight."""
    if start <= end:
        return start <= now <= end
    return now >= start or now <= end


def phase(armed: bool, now: time, config: Config) -> State:
    """Return ``stopped`` when not started, else ``active`` inside the window or ``waiting``."""
    if not armed:
        return "stopped"
    if not config.working_hours_only:
        return "active"
    start = parse_clock(config.start_time, "start time")
    end = parse_clock(config.end_time, "end time")
    return "active" if in_working_hours(now, start, end) else "waiting"


def _summary(state: State, config: Config, error: str) -> str:
    if state == "error":
        return f"Stopped after an error: {error}"
    if state == "stopped":
        return "Not moving the mouse."
    if state == "waiting":
        return f"Outside working hours ({config.start_time} to {config.end_time}). Not moving."
    if config.working_hours_only:
        return f"Moving the mouse until {config.end_time}."
    return "Moving the mouse at any hour."


def describe(
    armed: bool, now: time, config: Config, actions: int, last_action: str, error: str
) -> Status:
    """Build the status from the engine's facts. An error shows only while stopped."""
    state: State = "error" if error and not armed else phase(armed, now, config)
    count = "1 action" if actions == 1 else f"{actions} actions"
    detail = f"{count} so far. Last: {last_action}." if last_action else f"{count} so far."
    return Status(
        state=state,
        title=TITLES[state],
        summary=_summary(state, config, error),
        detail=detail,
        actions=actions,
        last_action=last_action,
        config=config,
    )
