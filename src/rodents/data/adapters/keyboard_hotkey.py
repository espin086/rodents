"""A system-wide hotkey through the ``keyboard`` library, for when the terminal is not focused.

The library needs elevated rights on macOS and Linux, so registering can fail. The caller
treats that as "no hotkey", not as a crash.
"""

from __future__ import annotations

import platform
from collections.abc import Callable

from rodents.data.desktop import DesktopError


def default_hotkey() -> str:
    """Command+M on macOS, Ctrl+M elsewhere: the keys the first version of rodents used."""
    return "command+m" if platform.system() == "Darwin" else "ctrl+m"


def register(callback: Callable[[], object], hotkey: str | None = None) -> str:
    """Call ``callback`` whenever the hotkey is pressed anywhere. Returns the hotkey's name."""
    keys = hotkey or default_hotkey()
    try:
        import keyboard

        keyboard.add_hotkey(keys, callback)
    except Exception as exc:
        raise DesktopError(f"global hotkey {keys} is unavailable ({exc})") from exc
    return keys
