"""The drivers call PyAutoGUI and ``keyboard`` and turn their failures into ``DesktopError``."""

from __future__ import annotations

import sys
import types

import pytest

from rodents import DesktopError
from rodents.data.adapters import keyboard_hotkey, pyautogui_desktop


class FakeGui(types.ModuleType):
    def __init__(self) -> None:
        super().__init__("pyautogui")
        self.calls: list[tuple[object, ...]] = []

    def size(self) -> tuple[int, int]:
        return (1440, 900)

    def moveTo(self, x: int, y: int, duration: float = 0.0) -> None:  # noqa: N802
        self.calls.append(("moveTo", x, y, duration))

    def hotkey(self, *keys: str) -> None:
        if keys == ("boom",):
            raise RuntimeError("fail-safe")
        self.calls.append(("hotkey", *keys))


@pytest.fixture
def gui(monkeypatch: pytest.MonkeyPatch) -> FakeGui:
    fake = FakeGui()
    monkeypatch.setitem(sys.modules, "pyautogui", fake)
    return fake


@pytest.mark.parametrize(
    ("system", "next_keys", "previous_keys"),
    [
        ("Darwin", ("command", "shift", "["), ("command", "shift", "]")),
        ("Windows", ("ctrl", "tab"), ("ctrl", "shift", "tab")),
        ("Linux", ("ctrl", "tab"), ("ctrl", "shift", "tab")),
    ],
)
def test_desktop_calls_pyautogui(
    gui: FakeGui,
    monkeypatch: pytest.MonkeyPatch,
    system: str,
    next_keys: tuple[str, ...],
    previous_keys: tuple[str, ...],
) -> None:
    """Scenario: The tab keys follow the operating system."""
    monkeypatch.setattr("platform.system", lambda: system)
    desktop = pyautogui_desktop.PyAutoGuiDesktop()
    assert desktop.size() == (1440, 900)
    desktop.move_to(10, 20, 0.5)
    desktop.next_tab()
    desktop.previous_tab()
    assert gui.calls == [
        ("moveTo", 10, 20, 0.5),
        ("hotkey", *next_keys),
        ("hotkey", *previous_keys),
    ]


def test_a_driver_failure_is_a_desktop_error(gui: FakeGui) -> None:
    desktop = pyautogui_desktop.PyAutoGuiDesktop()
    desktop._tabs = {"next": ("boom",), "previous": ("boom",)}
    with pytest.raises(DesktopError, match="RuntimeError: fail-safe"):
        desktop.next_tab()


def test_no_display_is_a_desktop_error(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: A machine without a desktop refuses to start."""
    monkeypatch.setitem(sys.modules, "pyautogui", None)  # makes the import fail
    with pytest.raises(DesktopError, match="needs a graphical session"):
        pyautogui_desktop.PyAutoGuiDesktop()


def test_hotkey_registers_with_the_keyboard_library(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[tuple[str, object]] = []
    fake = types.ModuleType("keyboard")
    fake.add_hotkey = lambda keys, callback: seen.append((keys, callback))  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "keyboard", fake)
    monkeypatch.setattr("platform.system", lambda: "Darwin")
    assert keyboard_hotkey.register(print) == "command+m"
    monkeypatch.setattr("platform.system", lambda: "Linux")
    assert keyboard_hotkey.register(print) == "ctrl+m"
    assert keyboard_hotkey.register(print, "f9") == "f9"
    assert seen == [("command+m", print), ("ctrl+m", print), ("f9", print)]


def test_hotkey_failure_is_a_desktop_error(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: The global hotkey is unavailable."""
    fake = types.ModuleType("keyboard")

    def refuse(_keys: str, _callback: object) -> None:
        raise ImportError("You must be root to use this library on linux.")

    fake.add_hotkey = refuse  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "keyboard", fake)
    with pytest.raises(DesktopError, match="must be root"):
        keyboard_hotkey.register(print, "ctrl+m")
