"""CLI adapter tests. Behaviour lives in core; these check wiring only."""

from __future__ import annotations

import sys

import pytest
from typer.testing import CliRunner

from rodents import DesktopError, Status, __version__, service, status
from rodents.cli.main import app
from rodents.engine import Jiggler

runner = CliRunner()


def test_version_flag() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.stdout


def _watch_once(calls: list[dict[str, object]]):  # type: ignore[no-untyped-def]
    """Stand in for the foreground loop: record what the jiggler was doing, then return."""

    def watch(status, report, toggle=None, **_kw):  # type: ignore[no-untyped-def]
        calls.append({"status": status(), "hotkey": toggle is not None})
        report("watched")

    return watch


def test_run_configures_starts_watches_and_stops(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: The run command starts the jiggler with its options."""
    calls: list[dict[str, object]] = []
    monkeypatch.setattr("rodents.foreground.watch", _watch_once(calls))
    result = runner.invoke(
        app,
        [
            "run",
            "--delay-mean",
            "10",
            "--delay-std-dev",
            "5",
            "--move-duration",
            "1",
            "--start-time",
            "08:00",
            "--end-time",
            "17:00",
            "--no-tabs",
        ],
    )
    assert result.exit_code == 0, result.output
    assert "watched" in result.output
    seen = calls[0]["status"]
    assert isinstance(seen, Status)
    assert seen.state == "active"
    assert seen.config.model_dump() == {
        "delay_mean": 10.0,
        "delay_std_dev": 5.0,
        "move_duration": 1.0,
        "start_time": "08:00",
        "end_time": "17:00",
        "working_hours_only": True,
        "switch_tabs": False,
    }
    assert calls[0]["hotkey"] is True
    assert status().state == "stopped", "the jiggler stops when the command returns"


def test_run_accepts_the_old_underscore_flags(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: The flags of the first version still work."""
    calls: list[dict[str, object]] = []
    monkeypatch.setattr("rodents.foreground.watch", _watch_once(calls))
    result = runner.invoke(
        app,
        [
            "run",
            "--delay_mean",
            "10",
            "--delay_std_dev",
            "5",
            "--move_duration",
            "1",
            "--any-hour",
            "--no-hotkey",
        ],
    )
    assert result.exit_code == 0, result.output
    seen = calls[0]["status"]
    assert isinstance(seen, Status)
    assert (seen.config.delay_mean, seen.config.delay_std_dev, seen.config.move_duration) == (
        10.0,
        5.0,
        1.0,
    )
    assert seen.config.working_hours_only is False
    assert calls[0]["hotkey"] is False


def test_run_with_a_bad_setting_is_a_usage_error() -> None:
    """Scenario: A setting that cannot be used is refused by name."""
    result = runner.invoke(app, ["run", "--start-time", "9am"])
    assert result.exit_code == 2
    assert "start time must be HH:MM in 24-hour time, got '9am'" in result.output
    assert status().state == "stopped"


def test_run_without_a_desktop_exits_4(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: A machine without a desktop refuses to start."""

    def no_display() -> None:
        raise DesktopError("cannot control this desktop")

    service.install(Jiggler(desktop_factory=no_display))  # type: ignore[arg-type]
    result = runner.invoke(app, ["run"])
    assert result.exit_code == 4
    assert "cannot control this desktop" in result.output


def test_serve_defaults_to_loopback(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr("uvicorn.run", lambda app, **kw: calls.append({"app": app, **kw}))
    result = runner.invoke(app, ["serve"])
    assert result.exit_code == 0
    assert calls[0]["host"] == "127.0.0.1"
    assert calls[0]["port"] == 8000


def test_serve_passes_host_and_port(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr("uvicorn.run", lambda app, **kw: calls.append(kw))
    result = runner.invoke(app, ["serve", "--host", "0.0.0.0", "--port", "9000"])  # noqa: S104
    assert result.exit_code == 0
    assert calls[0] == {"host": "0.0.0.0", "port": 9000}  # noqa: S104


def test_serve_without_api_extra_exits_3_with_install_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setitem(sys.modules, "uvicorn", None)
    result = runner.invoke(app, ["serve"])
    assert result.exit_code == 3
    assert 'uv tool install "rodents[api]"' in result.output
    assert 'pip install "rodents[api]"' in result.output


def test_mcp_without_extra_exits_3_with_install_line(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "rodents.mcp_server.server", None)
    result = runner.invoke(app, ["mcp"])
    assert result.exit_code == 3
    assert 'uv tool install "rodents[mcp]"' in result.output
    assert 'pip install "rodents[mcp]"' in result.output


def test_tui_without_extra_exits_3_with_install_line(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: The extra is missing."""
    monkeypatch.setitem(sys.modules, "rodents.tui.app", None)
    result = runner.invoke(app, ["tui"])
    assert result.exit_code == 3
    assert 'uv tool install "rodents[tui]"' in result.output
    assert 'pip install "rodents[tui]"' in result.output


@pytest.mark.parametrize(("args", "light"), [(["tui"], False), (["tui", "--light"], True)])
def test_tui_builds_the_app_in_the_chosen_theme_and_runs_it(
    monkeypatch: pytest.MonkeyPatch, args: list[str], light: bool
) -> None:
    """Scenario: The command opens the app."""
    from rodents.tui import app as screen
    from rodents.tui.theme import DARK, LIGHT

    started: list[str] = []
    monkeypatch.setattr(screen.TuiApp, "run", lambda self: started.append(self.theme))
    result = runner.invoke(app, args)
    assert result.exit_code == 0
    assert started == [LIGHT if light else DARK]


def test_leaving_the_tui_stops_the_jiggler(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: Quitting stops the movement."""
    from rodents import start
    from rodents.tui import app as screen

    monkeypatch.setattr(screen.TuiApp, "run", lambda self: start())
    assert runner.invoke(app, ["tui"]).exit_code == 0
    assert status().state == "stopped"
