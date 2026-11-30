"""The jiggler thread: it acts while started and inside working hours, and stops cleanly."""

from __future__ import annotations

import threading
from datetime import time

import pytest

from rodents import DesktopError, configure, start, status, stop, toggle
from rodents.core.config import make_config
from rodents.engine import Jiggler
from tests.conftest import FakeDesktop, wait_until

FAST = {"delay_mean": 0.01, "delay_std_dev": 0, "move_duration": 0}


def test_start_acts_and_stop_ends_it(desktop: FakeDesktop) -> None:
    """Scenario: Start moves the mouse and stop ends it."""
    assert status().state == "stopped"
    configure(**FAST)
    assert start().state == "active"
    assert wait_until(lambda: len(desktop.calls) >= 3)
    assert stop().state == "stopped"
    count = len(desktop.calls)
    assert not wait_until(lambda: len(desktop.calls) > count, timeout=0.1)
    assert status().actions == count
    assert status().last_action


def test_the_first_action_waits_one_delay(desktop: FakeDesktop) -> None:
    """Scenario: The first action comes after one delay."""
    configure(delay_mean=30, delay_std_dev=0)
    start()
    assert not wait_until(lambda: bool(desktop.calls), timeout=0.1)
    assert stop().actions == 0


def test_start_twice_runs_one_thread(desktop: FakeDesktop) -> None:
    configure(**FAST)
    start()
    start()
    workers = [t for t in threading.enumerate() if t.name == "rodents-jiggler"]
    assert len(workers) == 1
    stop()
    assert stop().state == "stopped"


def test_toggle_flips_the_state() -> None:
    """Scenario: Toggle starts a stopped jiggler and stops a started one."""
    configure(delay_mean=30)
    assert toggle().state == "active"
    assert toggle().state == "stopped"


def test_no_action_outside_working_hours(desktop: FakeDesktop) -> None:
    """Scenario: A started jiggler waits outside working hours."""
    now = [time(20, 0)]
    jiggler = Jiggler(desktop, clock=lambda: now[0], idle_poll=0.005)
    jiggler.configure(make_config(**FAST))
    assert jiggler.start().state == "waiting"
    assert not wait_until(lambda: bool(desktop.calls), timeout=0.1)
    now[0] = time(9, 30)
    assert wait_until(lambda: bool(desktop.calls))
    assert jiggler.status().state == "active"
    jiggler.stop()


def test_new_settings_reach_a_running_jiggler(desktop: FakeDesktop) -> None:
    """Scenario: Settings applied while started take effect from the next action."""
    configure(**FAST, switch_tabs=True)
    start()
    assert wait_until(lambda: len(desktop.calls) >= 2)
    configure(**FAST, switch_tabs=False)
    assert wait_until(lambda: status().actions >= 2)
    mark = len(desktop.calls) + 2  # at most one action was already chosen
    assert wait_until(lambda: len(desktop.calls) >= mark + 20)
    stop()
    assert {call[0] for call in desktop.calls[mark:]} == {"move"}


def test_a_desktop_failure_stops_the_jiggler_and_is_reported(desktop: FakeDesktop) -> None:
    """Scenario: A failure on the desktop stops the jiggler and is reported."""
    desktop.fail_with = DesktopError("FailSafeException: pointer in a corner")
    configure(**FAST)
    start()
    assert wait_until(lambda: status().state == "error")
    assert "FailSafeException" in status().summary
    desktop.fail_with = None
    assert start().state == "active"  # starting again clears the error
    stop()


def test_start_without_a_desktop_raises_and_stays_stopped() -> None:
    """Scenario: A machine without a desktop refuses to start."""

    def no_display() -> FakeDesktop:
        raise DesktopError("cannot control this desktop")

    jiggler = Jiggler(desktop_factory=no_display)
    with pytest.raises(DesktopError, match="cannot control this desktop"):
        jiggler.start()
    assert jiggler.status().state == "stopped"
