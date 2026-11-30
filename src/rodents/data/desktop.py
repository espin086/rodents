"""The desktop as the jiggler sees it. A driver in ``adapters/`` or a test fake fills it."""

from __future__ import annotations

from typing import Protocol


class DesktopError(RuntimeError):
    """The desktop cannot be driven: no display, no permission, or the driver refused."""


class Desktop(Protocol):
    """The four things the jiggler asks of a desktop. Each may raise ``DesktopError``."""

    def size(self) -> tuple[int, int]:
        """Return the screen width and height in pixels."""
        ...

    def move_to(self, x: int, y: int, duration: float) -> None:
        """Glide the pointer to ``(x, y)`` over ``duration`` seconds."""
        ...

    def next_tab(self) -> None:
        """Press the keys that show the next tab of the focused window."""
        ...

    def previous_tab(self) -> None:
        """Press the keys that show the previous tab of the focused window."""
        ...
