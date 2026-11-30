"""FastAPI adapter. Import creates no app and opens no socket; call ``create_app()``.

The API drives the pointer of the machine it runs on, so ``serve`` binds loopback by default.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from rodents import (
    Config,
    DesktopError,
    Status,
    __version__,
    configure,
    start,
    status,
    stop,
    telemetry,
    toggle,
)


def _bad_input(_request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


def _no_desktop(_request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": str(exc)})


def _unexpected(_request: Request, _exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": "internal error"})


def _add_probes(app: FastAPI) -> None:
    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        """Liveness probe."""
        return {"status": "ok"}

    @app.get("/version")
    def version() -> dict[str, str]:
        """Return the package version."""
        return {"version": __version__}


def _add_controls(app: FastAPI) -> None:
    @app.get("/status")
    def get_status() -> Status:
        """Report what the jiggler is doing."""
        return status()

    @app.put("/config")
    def put_config(body: Config) -> Status:
        """Replace the settings. A field left out returns to its default."""
        return configure(**body.model_dump())

    @app.post("/start")
    def post_start() -> Status:
        """Start moving the mouse."""
        return start()

    @app.post("/stop")
    def post_stop() -> Status:
        """Stop moving the mouse."""
        return stop()

    @app.post("/toggle")
    def post_toggle() -> Status:
        """Start when stopped, stop when started."""
        return toggle()


def create_app() -> FastAPI:
    """Build the application. A factory, so tests need no server."""
    app = FastAPI(title="rodents", version=__version__)
    app.add_exception_handler(ValueError, _bad_input)
    app.add_exception_handler(DesktopError, _no_desktop)
    app.add_exception_handler(Exception, _unexpected)
    _add_probes(app)
    _add_controls(app)
    telemetry.instrument_app(app)
    return app
