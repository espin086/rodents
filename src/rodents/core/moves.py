"""What the jiggler does next and how long it waits. The caller supplies the random source.

Rules, kept from the first version of rodents:

- A pointer target is drawn from a normal distribution centred on the screen, with a standard
  deviation of one sixth of the width and of the height, then clamped to the screen. So 99.7%
  of raw draws already land on the screen and the pointer favours the middle.
- A delay is drawn from a normal distribution ``N(mean, std_dev)`` and clamped at zero, so
  the gaps between actions are never evenly spaced.
- With tab switching on, each of the three actions is equally likely.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Literal

Kind = Literal["move", "next_tab", "previous_tab"]

SPREAD = 6  # screen size divided by this is one standard deviation


@dataclass(frozen=True)
class Action:
    """One thing to do on the desktop. ``x`` and ``y`` matter for ``move`` only."""

    kind: Kind
    x: int = 0
    y: int = 0

    @property
    def description(self) -> str:
        """A short sentence for the status line."""
        if self.kind == "move":
            return f"moved the pointer to ({self.x}, {self.y})"
        return (
            "switched to the next tab"
            if self.kind == "next_tab"
            else "switched to the previous tab"
        )


def _clamp(value: float, size: int) -> int:
    return int(max(0, min(value, size - 1)))


def next_action(rng: random.Random, width: int, height: int, switch_tabs: bool) -> Action:
    """Choose the next action for a screen of ``width`` by ``height`` pixels."""
    kinds: tuple[Kind, ...] = ("next_tab", "move", "previous_tab") if switch_tabs else ("move",)
    kind = rng.choice(kinds)
    if kind != "move":
        return Action(kind)
    x = rng.gauss(width / 2, width / SPREAD)
    y = rng.gauss(height / 2, height / SPREAD)
    return Action("move", _clamp(x, width), _clamp(y, height))


def next_delay(rng: random.Random, mean: float, std_dev: float) -> float:
    """Draw the seconds to wait before the next action: ``max(0, N(mean, std_dev))``."""
    return max(0.0, rng.gauss(mean, std_dev))
