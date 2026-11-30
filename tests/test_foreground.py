"""The foreground watcher reports each change once and survives a missing hotkey."""

from __future__ import annotations

import threading
from collections.abc import Callable

from rodents import DesktopError, configure, foreground, start, status, stop
from tests.conftest import FakeDesktop, wait_until


def test_reports_each_status_change_once_and_binds_the_hotkey() -> None:
    """Scenario: The command line reports status changes until interrupted."""
    lines: list[str] = []
    done = threading.Event()
    bound: list[Callable[[], object]] = []

    def register(callback: Callable[[], object]) -> str:
        bound.append(callback)
        return "ctrl+m"

    configure(delay_mean=30)
    start()
    watcher = threading.Thread(
        target=foreground.watch,
        args=(status, lines.append, stop),
        kwargs={"poll": 0.01, "done": done, "register": register},
    )
    watcher.start()
    assert wait_until(lambda: len(lines) >= 2)
    bound[0]()  # the hotkey
    assert wait_until(lambda: len(lines) >= 3)
    done.set()
    watcher.join(5)
    assert lines[0] == "Global hotkey ctrl+m starts and stops the movement."
    assert lines[1].startswith("Active: Moving the mouse until 18:00.")
    assert lines[2].startswith("Stopped: Not moving the mouse.")
    assert len(lines) == 3


def test_a_missing_hotkey_is_a_note_not_a_crash() -> None:
    """Scenario: The global hotkey is unavailable."""
    lines: list[str] = []
    done = threading.Event()
    done.set()

    def register(_callback: Callable[[], object]) -> str:
        raise DesktopError("global hotkey ctrl+m is unavailable (needs root)")

    foreground.watch(status, lines.append, stop, done=done, register=register)
    assert lines == [
        "No global hotkey: global hotkey ctrl+m is unavailable (needs root). Press Ctrl+C to stop."
    ]


def test_ctrl_c_ends_the_watch() -> None:
    lines: list[str] = []

    def interrupted() -> object:
        raise KeyboardInterrupt

    foreground.watch(interrupted, lines.append)  # type: ignore[arg-type]
    assert lines == ["Interrupted."]


def test_an_error_ends_the_watch(desktop: FakeDesktop) -> None:
    """Scenario: A failure on the desktop stops the jiggler and is reported."""
    lines: list[str] = []
    desktop.fail_with = DesktopError("boom")
    configure(delay_mean=0.01, delay_std_dev=0)
    start()
    foreground.watch(status, lines.append, poll=0.01)
    assert lines[-1].startswith("Error: Stopped after an error: boom")
