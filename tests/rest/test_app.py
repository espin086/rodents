"""HTTP adapter tests. Behaviour lives in the library; these check wiring only."""

from __future__ import annotations

import subprocess
import sys

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from rodents import DesktopError, Status, __version__, service, status
from rodents.engine import Jiggler
from rodents.rest.app import create_app


def _client() -> TestClient:
    return TestClient(create_app(), raise_server_exceptions=False)


def test_healthz_and_version() -> None:
    client = _client()
    health = client.get("/healthz")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
    version = client.get("/version")
    assert version.status_code == 200
    assert version.json() == {"version": __version__}


def test_status_matches_library() -> None:
    response = _client().get("/status")
    assert response.status_code == 200
    assert response.json() == status().model_dump()
    assert response.json()["state"] == "stopped"


def test_config_start_toggle_stop() -> None:
    """Scenario: Every surface drives the same jiggler."""
    client = _client()
    applied = client.put("/config", json={"delay_mean": 30, "switch_tabs": False})
    assert applied.status_code == 200
    assert applied.json()["config"]["delay_mean"] == 30.0
    assert applied.json()["config"]["delay_std_dev"] == 6.0, "a field left out is the default"
    assert client.post("/start").json()["state"] == "active"
    assert status().state == "active"
    assert client.post("/toggle").json()["state"] == "stopped"
    assert client.post("/toggle").json()["state"] == "active"
    assert client.post("/stop").json()["state"] == "stopped"
    assert status().config.switch_tabs is False


def test_bad_setting_is_422_without_traceback() -> None:
    response = _client().put("/config", json={"start_time": "9am"})
    assert response.status_code == 422
    assert response.json() == {"detail": "start time must be HH:MM in 24-hour time, got '9am'"}
    assert "Traceback" not in response.text


def test_no_desktop_is_503() -> None:
    """Scenario: A machine without a desktop refuses to start."""

    def no_display() -> None:
        raise DesktopError("cannot control this desktop")

    service.install(Jiggler(desktop_factory=no_display))  # type: ignore[arg-type]
    response = _client().post("/start")
    assert response.status_code == 503
    assert response.json() == {"detail": "cannot control this desktop"}


def test_unexpected_error_is_500_without_traceback(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom() -> Status:
        raise RuntimeError("secret detail")

    monkeypatch.setattr("rodents.rest.app.status", boom)
    response = _client().get("/status")
    assert response.status_code == 500
    assert response.json() == {"detail": "internal error"}
    assert "secret detail" not in response.text


def test_import_creates_no_app_or_socket() -> None:
    code = (
        "import socket\n"
        "def deny(*a, **k):\n    raise AssertionError('socket opened')\n"
        "socket.socket.connect = deny\nsocket.socket.bind = deny\n"
        "import rodents.rest.app as m\n"
        "from fastapi import FastAPI\n"
        "assert not [v for v in vars(m).values() if isinstance(v, FastAPI)]\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    assert isinstance(create_app(), FastAPI)
