"""The settings of the jiggler and the one function that checks them.

Every surface hands its raw input to ``make_config``. Numbers may arrive as text, because a
terminal field holds text; a value that cannot be used raises ``ValueError`` with a message
that names the setting.
"""

from __future__ import annotations

import math
from datetime import time

from pydantic import BaseModel, ConfigDict

DEFAULT_DELAY_MEAN = 12.0
DEFAULT_DELAY_STD_DEV = 6.0
DEFAULT_MOVE_DURATION = 0.5
DEFAULT_START_TIME = "09:00"
DEFAULT_END_TIME = "18:00"


class Config(BaseModel):
    """What the jiggler does and when. Times are 24-hour ``HH:MM`` text."""

    model_config = ConfigDict(frozen=True)

    delay_mean: float = DEFAULT_DELAY_MEAN
    delay_std_dev: float = DEFAULT_DELAY_STD_DEV
    move_duration: float = DEFAULT_MOVE_DURATION
    start_time: str = DEFAULT_START_TIME
    end_time: str = DEFAULT_END_TIME
    working_hours_only: bool = True
    switch_tabs: bool = True


def parse_clock(text: str, label: str) -> time:
    """Read 24-hour ``HH:MM`` text. Raises ``ValueError`` that names ``label``."""
    hours, sep, minutes = text.strip().partition(":")
    if not (sep and hours.isdigit() and minutes.isdigit() and len(minutes) == 2):
        raise ValueError(f"{label} must be HH:MM in 24-hour time, got {text!r}")
    if int(hours) > 23 or int(minutes) > 59:
        raise ValueError(f"{label} must be between 00:00 and 23:59, got {text!r}")
    return time(int(hours), int(minutes))


def _number(value: float | str, label: str, *, minimum: float, strict: bool = False) -> float:
    """Read a finite number at or above ``minimum`` (above it when ``strict``)."""
    try:
        number = float(str(value).strip())
    except ValueError:
        raise ValueError(f"{label} must be a number, got {str(value)!r}") from None
    if not math.isfinite(number):
        raise ValueError(f"{label} must be a finite number, got {str(value)!r}")
    if number < minimum or (strict and number == minimum):
        bound = "greater than" if strict else "at least"
        raise ValueError(f"{label} must be {bound} {minimum:g} seconds, got {number:g}")
    return number


def make_config(
    delay_mean: float | str = DEFAULT_DELAY_MEAN,
    delay_std_dev: float | str = DEFAULT_DELAY_STD_DEV,
    move_duration: float | str = DEFAULT_MOVE_DURATION,
    start_time: str = DEFAULT_START_TIME,
    end_time: str = DEFAULT_END_TIME,
    working_hours_only: bool = True,
    switch_tabs: bool = True,
) -> Config:
    """Check every setting and return the configuration. Raises ``ValueError`` on a bad one."""
    start = parse_clock(start_time, "start time")
    end = parse_clock(end_time, "end time")
    return Config(
        delay_mean=_number(delay_mean, "delay mean", minimum=0, strict=True),
        delay_std_dev=_number(delay_std_dev, "delay standard deviation", minimum=0),
        move_duration=_number(move_duration, "move duration", minimum=0),
        start_time=start.strftime("%H:%M"),
        end_time=end.strftime("%H:%M"),
        working_hours_only=working_hours_only,
        switch_tabs=switch_tabs,
    )
