"""Working hours and the status text, against known answers."""

from __future__ import annotations

from datetime import time

import pytest

from rodents.core.config import make_config
from rodents.core.schedule import describe, in_working_hours, phase

NINE, SIX_PM = time(9, 0), time(18, 0)
TEN_PM, SIX_AM = time(22, 0), time(6, 0)


@pytest.mark.parametrize(
    ("now", "inside"),
    [
        (time(8, 59), False),
        (time(9, 0), True),
        (time(12, 0), True),
        (time(18, 0), True),
        (time(18, 1), False),
    ],
)
def test_same_day_window(now: time, inside: bool) -> None:
    """Scenario: A window on one day includes both ends."""
    assert in_working_hours(now, NINE, SIX_PM) is inside


@pytest.mark.parametrize(
    ("now", "inside"),
    [
        (time(21, 59), False),
        (time(22, 0), True),
        (time(23, 59), True),
        (time(0, 0), True),
        (time(6, 0), True),
        (time(6, 1), False),
        (time(12, 0), False),
    ],
)
def test_overnight_window(now: time, inside: bool) -> None:
    """Scenario: A window may cross midnight."""
    assert in_working_hours(now, TEN_PM, SIX_AM) is inside


def test_phase() -> None:
    """Scenario: A started jiggler waits outside working hours."""
    config = make_config()
    assert phase(False, time(12, 0), config) == "stopped"
    assert phase(True, time(12, 0), config) == "active"
    assert phase(True, time(20, 0), config) == "waiting"
    assert phase(True, time(20, 0), make_config(working_hours_only=False)) == "active"


def test_status_text_for_each_state() -> None:
    """Scenario: Each state reads as a sentence."""
    config = make_config()
    stopped = describe(False, time(12, 0), config, 0, "", "")
    assert (stopped.state, stopped.title) == ("stopped", "Stopped")
    assert stopped.summary == "Not moving the mouse."
    assert stopped.detail == "0 actions so far."

    active = describe(True, time(12, 0), config, 1, "switched to the next tab", "")
    assert (active.state, active.title) == ("active", "Active")
    assert active.summary == "Moving the mouse until 18:00."
    assert active.detail == "1 action so far. Last: switched to the next tab."

    waiting = describe(True, time(20, 0), config, 3, "", "")
    assert waiting.state == "waiting"
    assert waiting.summary == "Outside working hours (09:00 to 18:00). Not moving."

    always = describe(True, time(20, 0), make_config(working_hours_only=False), 0, "", "")
    assert always.summary == "Moving the mouse at any hour."


def test_an_error_shows_only_while_stopped() -> None:
    """Scenario: A failure on the desktop stops the jiggler and is reported."""
    config = make_config()
    failed = describe(False, time(12, 0), config, 2, "", "fail-safe triggered")
    assert (failed.state, failed.title) == ("error", "Error")
    assert failed.summary == "Stopped after an error: fail-safe triggered"
    assert describe(True, time(12, 0), config, 2, "", "old").state == "active"
