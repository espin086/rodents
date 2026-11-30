"""The terminal UI sets, starts and stops the jiggler through the public API, by key."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

import pytest
from textual.pilot import Pilot
from textual.widgets import Input, Static, Switch

from rodents import DesktopError, service, status, telemetry
from rodents.engine import Jiggler
from rodents.tui.app import HELP, HelpScreen, TuiApp, build_app
from rodents.tui.theme import DARK, LIGHT
from tests.conftest import FakeDesktop, wait_until


def _drive(steps: Callable[[TuiApp, Pilot[None]], Awaitable[None]], *, light: bool = False) -> None:
    """Run ``steps`` against a headless app. Plain asyncio: no test plugin needed."""

    async def go() -> None:
        app = build_app(light=light)
        async with app.run_test(size=(100, 44)) as pilot:
            await steps(app, pilot)

    asyncio.run(go())


async def _settle(app: TuiApp, pilot: Pilot[None]) -> None:
    await pilot.pause()
    await app.workers.wait_for_complete()
    await pilot.pause()


async def _press(app: TuiApp, pilot: Pilot[None], key: str) -> None:
    await pilot.press(key)
    await _settle(app, pilot)


def _fill(app: TuiApp, **values: str) -> None:
    for field, value in values.items():
        app.query_one(f"#{field}", Input).value = value


def _card(app: TuiApp, name: str) -> Static:
    return app.query_one(f"#{name}", Static)


def test_the_screen_opens_stopped_with_the_default_settings() -> None:
    """Scenario: The form opens with the defaults."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.pause()
        assert app.settings() == {
            "delay_mean": "12",
            "delay_std_dev": "6",
            "move_duration": "0.5",
            "start_time": "09:00",
            "end_time": "18:00",
            "working_hours_only": True,
            "switch_tabs": True,
        }
        assert _card(app, "status").border_title == "Stopped"
        assert _card(app, "status").has_class("-stopped")
        assert app.focused is app.query_one("#delay-mean", Input)

    _drive(steps)


def test_ctrl_r_applies_the_form_and_starts_and_ctrl_s_stops(desktop: FakeDesktop) -> None:
    """Scenario: One key starts with the settings in the form and one key stops."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        _fill(app, **{"delay-mean": "0.01", "delay-std-dev": "0", "move-duration": "0"})
        app.query_one("#switch-tabs", Switch).value = False
        await _press(app, pilot, "ctrl+r")
        assert status().state == "active"
        assert status().config.delay_mean == 0.01
        assert status().config.switch_tabs is False
        assert _card(app, "status").border_title == "Active"
        assert _card(app, "status").has_class("-active")
        assert _card(app, "notice").has_class("-ok")
        assert wait_until(lambda: len(desktop.calls) >= 2)
        await _press(app, pilot, "ctrl+s")
        assert status().state == "stopped"
        assert _card(app, "status").border_title == "Stopped"
        assert not _card(app, "status").has_class("-active")
        assert {call[0] for call in desktop.calls} == {"move"}

    _drive(steps)


def test_f5_toggles_and_applies_the_form_when_it_starts() -> None:
    """Scenario: One key flips between started and stopped."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        _fill(app, **{"delay-mean": "45"})
        await _press(app, pilot, "f5")
        assert status().state == "active"
        assert status().config.delay_mean == 45.0
        _fill(app, **{"delay-mean": "not a number"})
        await _press(app, pilot, "f5")
        assert status().state == "stopped", "a bad field never blocks a stop"

    _drive(steps)


def test_the_buttons_do_the_same_as_the_keys() -> None:
    """Scenario: The buttons and the keys share their handlers."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        _fill(app, **{"delay-mean": "30"})
        await pilot.click("#start")
        await _settle(app, pilot)
        assert status().state == "active"
        await pilot.click("#stop")
        await _settle(app, pilot)
        assert status().state == "stopped"
        _fill(app, **{"delay-mean": "20"})
        await pilot.click("#apply")
        await _settle(app, pilot)
        assert status().config.delay_mean == 20.0
        assert status().state == "stopped"

    _drive(steps)


def test_enter_applies_the_settings_without_starting() -> None:
    """Scenario: Enter applies the settings without starting."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        _fill(app, **{"start-time": "22:00", "end-time": "06:00"})
        await _press(app, pilot, "enter")
        assert (status().config.start_time, status().config.end_time) == ("22:00", "06:00")
        assert status().state == "stopped"
        assert str(_card(app, "notice").render()) == "Apply: done."

    _drive(steps)


def test_a_bad_setting_is_shown_as_an_error_and_nothing_starts() -> None:
    """Scenario: Invalid input is an error state, not a crash."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        _fill(app, **{"start-time": "9am"})
        await _press(app, pilot, "ctrl+r")
        notice = _card(app, "notice")
        assert str(notice.render()) == "start time must be HH:MM in 24-hour time, got '9am'"
        assert notice.has_class("-error")
        assert notice.border_title == "Error"
        assert status().state == "stopped"
        _fill(app, **{"start-time": "09:00"})
        await _press(app, pilot, "ctrl+r")
        assert notice.has_class("-ok")
        assert not notice.has_class("-error")
        assert status().state == "active"

    _drive(steps)


def test_user_text_is_never_read_as_markup() -> None:
    """Scenario: Text that looks like markup is shown as typed."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        _fill(app, **{"delay-mean": "[bold]1[/nope]"})
        await _press(app, pilot, "enter")
        shown = str(_card(app, "notice").render())
        assert shown == "delay mean must be a number, got '[bold]1[/nope]'"

    _drive(steps)


def test_outside_working_hours_the_card_says_waiting(desktop: FakeDesktop) -> None:
    """Scenario: The status card follows the jiggler."""
    from datetime import time

    service.install(Jiggler(desktop, clock=lambda: time(20, 0), idle_poll=0.01))

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await _press(app, pilot, "ctrl+r")
        card = _card(app, "status")
        assert card.border_title == "Waiting"
        assert card.has_class("-waiting")
        assert "Outside working hours (09:00 to 18:00)" in str(card.render())

    _drive(steps)


def test_the_status_card_refreshes_on_its_own(desktop: FakeDesktop) -> None:
    """Scenario: The status card follows the jiggler."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        _fill(app, **{"delay-mean": "0.01", "delay-std-dev": "0", "move-duration": "0"})
        await _press(app, pilot, "ctrl+r")
        assert wait_until(lambda: len(desktop.calls) >= 3)
        await pilot.pause(1.2)  # two poll periods, no key pressed
        await _settle(app, pilot)
        assert "actions so far. Last: " in str(_card(app, "status").render())

    _drive(steps)


def test_a_late_answer_while_the_screen_closes_is_dropped() -> None:
    """Scenario: A late answer while the screen closes is dropped.

    The poll timer and a command can both answer after the cards are gone. On macOS CI that
    raised ``NoMatches`` in the worker and failed the app on exit.
    """

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.pause()
        await _card(app, "status").remove()
        await _card(app, "notice").remove()
        app.show_status(status())
        app.show_notice("late", "-ok", "Done")

    _drive(steps)


def test_no_desktop_is_an_error_card_and_the_app_keeps_running() -> None:
    """Scenario: A machine without a desktop refuses to start."""

    def no_display() -> None:
        raise DesktopError("cannot control this desktop")

    service.install(Jiggler(desktop_factory=no_display))  # type: ignore[arg-type]

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await _press(app, pilot, "ctrl+r")
        notice = _card(app, "notice")
        assert str(notice.render()) == "cannot control this desktop"
        assert notice.has_class("-error")
        assert _card(app, "status").border_title == "Stopped"

    _drive(steps)


def test_ctrl_l_puts_the_defaults_back_without_applying_them() -> None:
    """Scenario: Defaults return to the form on one key."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        _fill(app, **{"delay-mean": "99", "end-time": "23:00"})
        app.query_one("#switch-tabs", Switch).value = False
        await _press(app, pilot, "enter")
        await _press(app, pilot, "ctrl+l")
        assert app.settings()["delay_mean"] == "12"
        assert app.settings()["end_time"] == "18:00"
        assert app.settings()["switch_tabs"] is True
        assert status().config.delay_mean == 99.0, "nothing is applied until asked"

    _drive(steps)


def test_the_app_starts_in_the_standard_dark_theme_and_toggles() -> None:
    """Scenario: One key switches between the two standard themes."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        assert app.theme == DARK
        await pilot.press("ctrl+t")
        assert app.theme == LIGHT
        await pilot.press("ctrl+t")
        assert app.theme == DARK

    _drive(steps)


def test_light_flag_starts_in_the_light_theme() -> None:
    """Scenario: The light theme can be chosen at start."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        assert app.theme == LIGHT

    _drive(steps, light=True)


def test_help_opens_as_a_modal_and_escape_closes_it() -> None:
    """Scenario: Help is a modal screen."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.press("f1")
        await pilot.pause()
        assert isinstance(app.screen, HelpScreen)
        await pilot.press("escape")
        await pilot.pause()
        assert not isinstance(app.screen, HelpScreen)

    _drive(steps)


def test_every_binding_has_a_description_and_is_in_the_help() -> None:
    """Scenario: Every key the app binds is discoverable."""
    for binding in TuiApp.BINDINGS:
        assert binding.description  # type: ignore[union-attr]
        key = binding.key.replace("ctrl+", "Ctrl+").replace("f", "F", 1)  # type: ignore[union-attr]
        assert key.lower() in HELP.lower(), key


def test_the_keys_do_not_collide_with_text_editing() -> None:
    """Scenario: The keys work while a field has the focus."""
    taken = {key for b in Input.BINDINGS for key in b.key.split(",")}  # type: ignore[union-attr]
    ours = {b.key for b in TuiApp.BINDINGS}  # type: ignore[union-attr]
    assert not ours & taken, ours & taken


def test_an_action_is_one_tui_span_without_the_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: An action is traced and its input is not recorded."""
    seen: list[tuple[str, dict[str, object]]] = []
    real = telemetry.span

    def spy(name: str, attributes: dict[str, object] | None = None, **kwargs: object):  # type: ignore[no-untyped-def]
        seen.append((name, dict(attributes or {})))
        return real(name, attributes, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(telemetry, "span", spy)

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await _press(app, pilot, "ctrl+r")
        await _press(app, pilot, "ctrl+s")

    _drive(steps)
    assert seen == [
        ("tui.start", {"surface": "tui", "tui.action": "start"}),
        ("tui.stop", {"surface": "tui", "tui.action": "stop"}),
    ]
    assert telemetry.allowed(seen[0][1]) == seen[0][1]
