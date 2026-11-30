"""Command-line entry point."""

from __future__ import annotations

import importlib
from types import ModuleType

import typer
from rich.console import Console

from rodents import (
    DesktopError,
    __version__,
    configure,
    foreground,
    start,
    status,
    stop,
    telemetry,
    toggle,
)

app = typer.Typer(no_args_is_help=True, add_completion=False)
console = Console()


def _version_callback(value: bool) -> None:
    if value:
        # Plain print: machine-readable, no Rich number colouring under FORCE_COLOR.
        typer.echo(__version__)
        raise typer.Exit


def _need(extra: str, module: str) -> ModuleType:
    """Import an optional module or exit 3 with the install line for uv and pip."""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        spec = f"rodents[{extra}]"
        typer.echo(
            f"This command needs the '{extra}' extra. Install it with:\n"
            f'  uv tool install "{spec}"\n  pip install "{spec}"',
            err=True,
        )
        raise typer.Exit(code=3) from exc


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="Print the version and exit.",
    ),
) -> None:
    """rodents command line."""
    telemetry.setup()


@app.command()
def run(
    delay_mean: float = typer.Option(
        12.0, "--delay-mean", "--delay_mean", help="Mean seconds between actions."
    ),
    delay_std_dev: float = typer.Option(
        6.0, "--delay-std-dev", "--delay_std_dev", help="Standard deviation of that delay."
    ),
    move_duration: float = typer.Option(
        0.5, "--move-duration", "--move_duration", help="Seconds one pointer move takes."
    ),
    start_time: str = typer.Option("09:00", "--start-time", help="Working hours start, HH:MM."),
    end_time: str = typer.Option("18:00", "--end-time", help="Working hours end, HH:MM."),
    any_hour: bool = typer.Option(False, "--any-hour", help="Ignore the working hours."),
    tabs: bool = typer.Option(True, "--tabs/--no-tabs", help="Also switch browser tabs."),
    hotkey: bool = typer.Option(
        True, "--hotkey/--no-hotkey", help="Bind the global start/stop hotkey."
    ),
) -> None:
    """Move the mouse from this terminal until Ctrl+C. For a screen with keys, use `tui`."""
    try:
        with telemetry.span("cli.run", {"surface": "cli", "cli.command": "run"}):
            configure(
                delay_mean, delay_std_dev, move_duration, start_time, end_time, not any_hour, tabs
            )
            start()
        foreground.watch(status, typer.echo, toggle if hotkey else None)
    except ValueError as exc:
        typer.echo(f"error: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    except DesktopError as exc:
        typer.echo(f"error: {exc}", err=True)
        raise typer.Exit(code=4) from exc
    finally:
        stop()


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", help="Interface to bind. Loopback by default."),
    port: int = typer.Option(8000, help="Port to listen on."),
) -> None:
    """Run the HTTP adapter with uvicorn (needs the api extra)."""
    uvicorn = _need("api", "uvicorn")
    rest = _need("api", "rodents.rest.app")
    uvicorn.run(rest.create_app(), host=host, port=port)


@app.command()
def mcp() -> None:
    """Run the MCP server over stdio (needs the mcp extra)."""
    server = _need("mcp", "rodents.mcp_server.server")
    server.build_server().run("stdio")


@app.command()
def tui(
    light: bool = typer.Option(False, "--light", help="Start in the light theme."),
) -> None:
    """Open the terminal UI: set the options, then start and stop with a key."""
    screen = _need("tui", "rodents.tui.app")
    try:
        screen.build_app(light=light).run()
    finally:
        stop()


if __name__ == "__main__":
    app()
