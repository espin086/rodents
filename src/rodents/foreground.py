"""Keep a started jiggler in the foreground of a terminal until Ctrl+C.

The command line calls this after ``start()``. It reports each change of status, and can bind
a system-wide hotkey so the jiggler can be toggled while another window has the focus.
"""

from __future__ import annotations

import threading
from collections.abc import Callable

from rodents.core.schedule import Status
from rodents.data.desktop import DesktopError


def _register(callback: Callable[[], object]) -> str:
    from rodents.data.adapters.keyboard_hotkey import register

    return register(callback)


def watch(
    status: Callable[[], Status],
    report: Callable[[str], None],
    toggle: Callable[[], object] | None = None,
    *,
    poll: float = 1.0,
    done: threading.Event | None = None,
    register: Callable[[Callable[[], object]], str] = _register,
) -> None:
    """Report status changes until Ctrl+C (or ``done`` is set). ``toggle`` binds the hotkey."""
    done = done or threading.Event()
    if toggle is not None:
        try:
            report(f"Global hotkey {register(toggle)} starts and stops the movement.")
        except DesktopError as exc:
            report(f"No global hotkey: {exc}. Press Ctrl+C to stop.")
    last = ""
    try:
        while not done.is_set():
            now = status()
            line = f"{now.title}: {now.summary} {now.detail}"
            if line != last:
                report(line)
                last = line
            if now.state == "error":
                break
            done.wait(poll)
    except KeyboardInterrupt:
        report("Interrupted.")
