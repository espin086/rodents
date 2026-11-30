"""The jiggler: one background thread that acts on a desktop while started.

Not ``core/`` (it sleeps and owns a thread) and not an adapter (no surface talks to it
directly). The decisions it makes come from ``core/``: when to act (``schedule``) and what to
do (``moves``). The public functions in ``service.py`` drive one shared instance.
"""

from __future__ import annotations

import random
import threading
from collections.abc import Callable
from datetime import datetime, time

from rodents.core.config import Config
from rodents.core.moves import Action, next_action, next_delay
from rodents.core.schedule import Status, describe, phase
from rodents.data.desktop import Desktop

JOIN_TIMEOUT = 2.0


def _real_desktop() -> Desktop:
    from rodents.data.adapters.pyautogui_desktop import PyAutoGuiDesktop

    return PyAutoGuiDesktop()


def _perform(desktop: Desktop, action: Action, duration: float) -> None:
    if action.kind == "move":
        desktop.move_to(action.x, action.y, duration)
    elif action.kind == "next_tab":
        desktop.next_tab()
    else:
        desktop.previous_tab()


class Jiggler:
    """Start, stop and configure the background movement. Safe to call from any thread."""

    def __init__(
        self,
        desktop: Desktop | None = None,
        *,
        desktop_factory: Callable[[], Desktop] = _real_desktop,
        clock: Callable[[], time] | None = None,
        rng: random.Random | None = None,
        idle_poll: float = 1.0,
    ) -> None:
        self._desktop = desktop
        self._desktop_factory = desktop_factory
        self._clock = clock or (lambda: datetime.now().time())
        self._rng = rng or random.Random()  # noqa: S311 - timing jitter, not a secret
        self._idle_poll = idle_poll
        self._lock = threading.Lock()
        self._config = Config()
        self._halt: threading.Event | None = None  # present while started
        self._thread: threading.Thread | None = None
        self._actions = 0
        self._last_action = ""
        self._error = ""

    def configure(self, config: Config) -> Status:
        """Replace the settings. A running jiggler uses them from its next action."""
        with self._lock:
            self._config = config
        return self.status()

    def status(self) -> Status:
        """Report the state now."""
        with self._lock:
            return describe(
                self._halt is not None,
                self._clock(),
                self._config,
                self._actions,
                self._last_action,
                self._error,
            )

    def start(self) -> Status:
        """Start acting. Raises ``DesktopError`` when the desktop cannot be driven."""
        with self._lock:
            if self._halt is None:
                if self._desktop is None:
                    self._desktop = self._desktop_factory()
                size = self._desktop.size()
                self._error = ""
                self._halt = threading.Event()
                self._thread = threading.Thread(
                    target=self._loop,
                    args=(self._desktop, size, self._halt),
                    name="rodents-jiggler",
                    daemon=True,
                )
                self._thread.start()
        return self.status()

    def stop(self) -> Status:
        """Stop acting. Returns once the thread has ended, or after a short wait."""
        with self._lock:
            halt, self._halt = self._halt, None
            thread, self._thread = self._thread, None
        if halt is not None:
            halt.set()
        if thread is not None and thread is not threading.current_thread():
            thread.join(JOIN_TIMEOUT)
        return self.status()

    def toggle(self) -> Status:
        """Stop when started, start when stopped."""
        with self._lock:
            started = self._halt is not None
        return self.stop() if started else self.start()

    def _loop(self, desktop: Desktop, size: tuple[int, int], halt: threading.Event) -> None:
        """Wait, then act, until halted. The wait comes first so the user can change window."""
        try:
            while not halt.is_set():
                with self._lock:
                    config = self._config
                if phase(True, self._clock(), config) != "active":
                    halt.wait(self._idle_poll)
                    continue
                if halt.wait(next_delay(self._rng, config.delay_mean, config.delay_std_dev)):
                    break
                action = next_action(self._rng, size[0], size[1], config.switch_tabs)
                _perform(desktop, action, config.move_duration)
                with self._lock:
                    self._actions += 1
                    self._last_action = action.description
        except Exception as exc:
            with self._lock:
                if self._halt is halt:
                    self._halt = None
                    self._thread = None
                    self._error = str(exc) or type(exc).__name__
