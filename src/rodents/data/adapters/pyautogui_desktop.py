"""The real desktop, driven with PyAutoGUI. Imported on first use, never at package import."""

from __future__ import annotations

import platform
from typing import Any

from rodents.data.desktop import DesktopError

# The same keys the first version of rodents pressed.
MAC_TABS = {"next": ("command", "shift", "["), "previous": ("command", "shift", "]")}
OTHER_TABS = {"next": ("ctrl", "tab"), "previous": ("ctrl", "shift", "tab")}


def _load() -> Any:
    """Import PyAutoGUI or say why the desktop cannot be driven."""
    try:
        import pyautogui
    except Exception as exc:  # a missing display raises KeyError or an Xlib error, not ImportError
        raise DesktopError(
            f"cannot control this desktop ({type(exc).__name__}: {exc}). "
            "rodents needs a graphical session and permission to control the pointer."
        ) from exc
    return pyautogui


class PyAutoGuiDesktop:
    """A ``Desktop`` over PyAutoGUI. Its fail-safe stays on: fling the pointer into a corner
    of the screen and the next action raises, which stops the jiggler."""

    def __init__(self) -> None:
        self._gui = _load()
        self._tabs = MAC_TABS if platform.system() == "Darwin" else OTHER_TABS

    def _call(self, name: str, *args: Any, **kwargs: Any) -> Any:
        try:
            return getattr(self._gui, name)(*args, **kwargs)
        except Exception as exc:
            raise DesktopError(f"{type(exc).__name__}: {exc}".rstrip(": ")) from exc

    def size(self) -> tuple[int, int]:
        """Return the screen width and height in pixels."""
        width, height = self._call("size")
        return int(width), int(height)

    def move_to(self, x: int, y: int, duration: float) -> None:
        """Glide the pointer to ``(x, y)`` over ``duration`` seconds."""
        self._call("moveTo", x, y, duration=duration)

    def next_tab(self) -> None:
        """Press the next-tab keys."""
        self._call("hotkey", *self._tabs["next"])

    def previous_tab(self) -> None:
        """Press the previous-tab keys."""
        self._call("hotkey", *self._tabs["previous"])
