"""The public functions. Each drives the one jiggler of this process.

A process has one pointer to move, so it has one jiggler. It is built on first use; importing
rodents starts nothing. ``install`` swaps it, which is how tests supply a fake desktop.
"""

from __future__ import annotations

import threading

from rodents.core.config import (
    DEFAULT_DELAY_MEAN,
    DEFAULT_DELAY_STD_DEV,
    DEFAULT_END_TIME,
    DEFAULT_MOVE_DURATION,
    DEFAULT_START_TIME,
    make_config,
)
from rodents.core.schedule import Status
from rodents.engine import Jiggler

_lock = threading.Lock()
_jiggler: Jiggler | None = None


def _shared() -> Jiggler:
    global _jiggler
    with _lock:
        if _jiggler is None:
            _jiggler = Jiggler()
        return _jiggler


def install(jiggler: Jiggler | None) -> None:
    """Replace the shared jiggler (``None`` builds a fresh one on next use). For tests."""
    global _jiggler
    with _lock:
        old, _jiggler = _jiggler, jiggler
    if old is not None and old is not jiggler:
        old.stop()


def configure(
    delay_mean: float | str = DEFAULT_DELAY_MEAN,
    delay_std_dev: float | str = DEFAULT_DELAY_STD_DEV,
    move_duration: float | str = DEFAULT_MOVE_DURATION,
    start_time: str = DEFAULT_START_TIME,
    end_time: str = DEFAULT_END_TIME,
    working_hours_only: bool = True,
    switch_tabs: bool = True,
) -> Status:
    """Set every jiggler setting at once; a setting left out returns to its default.

    Delays and the move duration are seconds. Times are 24-hour ``HH:MM``. Raises
    ``ValueError`` that names the setting when one cannot be used, and changes nothing.
    """
    config = make_config(
        delay_mean,
        delay_std_dev,
        move_duration,
        start_time,
        end_time,
        working_hours_only,
        switch_tabs,
    )
    return _shared().configure(config)


def start() -> Status:
    """Start moving the mouse with the current settings.

    Raises ``DesktopError`` when this machine's pointer cannot be controlled.
    """
    return _shared().start()


def stop() -> Status:
    """Stop moving the mouse."""
    return _shared().stop()


def toggle() -> Status:
    """Start the jiggler when it is stopped, stop it when it is started."""
    return _shared().toggle()


def status() -> Status:
    """Report whether the jiggler is active, waiting for working hours or stopped."""
    return _shared().status()
