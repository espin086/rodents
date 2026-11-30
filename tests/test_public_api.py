"""The package root is the public API. These tests make a change to it a visible diff."""

from __future__ import annotations

import inspect
import subprocess
import sys
import textwrap
from pathlib import Path

import rodents

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = [
    "Config",
    "DesktopError",
    "Status",
    "__version__",
    "configure",
    "start",
    "status",
    "stop",
    "toggle",
]


def test_all_matches_snapshot() -> None:
    assert sorted(rodents.__all__) == sorted(SNAPSHOT)


def test_every_public_name_is_documented_and_typed() -> None:
    for name in rodents.__all__:
        obj = getattr(rodents, name)  # AttributeError means a missing name
        if not callable(obj):
            continue
        assert inspect.getdoc(obj), f"{name} has no docstring"
        if inspect.isclass(obj):
            continue  # data and error types: their fields are typed, mypy --strict checks them
        sig = inspect.signature(obj)
        assert sig.return_annotation is not inspect.Signature.empty, f"{name} has no return type"
        for param in sig.parameters.values():
            assert param.annotation is not inspect.Parameter.empty, f"{name}.{param.name} untyped"


def test_import_has_no_side_effects_and_loads_no_adapter() -> None:
    code = textwrap.dedent(
        """
        import sys
        import rodents
        bad = [m for m in ("typer", "fastapi", "uvicorn", "mcp", "rich") if m in sys.modules]
        assert not bad, bad
        """
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == ""
    assert result.stderr == ""


def test_consumer_script_typechecks(tmp_path: Path) -> None:
    script = tmp_path / "consumer.py"
    script.write_text(
        "from rodents import Config, Status, __version__, configure\n"
        "from rodents import start, status, stop, toggle\n\n"
        "now: Status = configure(delay_mean=10, start_time='08:00', switch_tabs=False)\n"
        "config: Config = now.config\n"
        "states: list[str] = [f().state for f in (start, toggle, stop, status)]\n"
        "version: str = __version__\n"
    )
    result = subprocess.run(
        [sys.executable, "-m", "mypy", "--strict", str(script)],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
