"""telemetry.py is off by default, warns once without its extra, and drops unlisted attributes."""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Iterator
from typing import Any

import pytest

from rodents import telemetry

pytest.importorskip("opentelemetry.sdk")
from opentelemetry.sdk.metrics.export import InMemoryMetricReader
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter,
)


@pytest.fixture(autouse=True)
def _clean(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    for name in telemetry.ENDPOINT_VARS:
        monkeypatch.delenv(name, raising=False)
    telemetry.shutdown()
    yield
    telemetry.shutdown()


def test_noop_without_endpoint_imports_no_sdk() -> None:
    env = {name: os.environ[name] for name in os.environ if not name.startswith("OTEL_")}
    code = (
        "import sys\n"
        "from rodents import telemetry\n"
        "assert telemetry.setup() is False\n"
        "with telemetry.span('x', {'surface': 'cli'}):\n"
        "    pass\n"
        "bad = [m for m in sys.modules if m.startswith('opentelemetry')]\n"
        "assert not bad, bad\n"
    )
    done = subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stderr


def test_missing_extra_warns_once_and_continues(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://127.0.0.1:4318")
    monkeypatch.setitem(sys.modules, "opentelemetry.sdk.metrics", None)
    assert telemetry.setup() is False
    assert telemetry.setup() is False
    with telemetry.span("still-works"):
        pass
    err = capsys.readouterr().err
    assert err.count("telemetry:") == 1
    assert 'pip install "rodents[otel]"' in err


def test_unlisted_attribute_is_dropped() -> None:
    exporter = InMemorySpanExporter()
    assert telemetry.setup(span_exporter=exporter, metric_reader=InMemoryMetricReader()) is True
    with telemetry.span("cli.run", {"surface": "cli", "request_body": "secret-body"}):
        pass
    (done,) = exporter.get_finished_spans()
    attrs: dict[str, Any] = dict(done.attributes or {})
    assert attrs == {"surface": "cli"}


def _no_watch(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make ``run`` return at once instead of watching until Ctrl+C."""
    monkeypatch.setattr("rodents.foreground.watch", lambda *args, **kwargs: None)


def test_cli_command_emits_one_span(
    spans: InMemorySpanExporter, monkeypatch: pytest.MonkeyPatch
) -> None:
    from typer.testing import CliRunner

    from rodents.cli.main import app

    _no_watch(monkeypatch)
    result = CliRunner().invoke(app, ["run"])
    assert result.exit_code == 0
    (done,) = spans.get_finished_spans()
    assert done.name == "cli.run"
    assert done.status.status_code.name == "UNSET"
    assert dict(done.attributes or {}) == {"surface": "cli", "cli.command": "run"}


def test_error_sets_status_and_records_once(spans: InMemorySpanExporter) -> None:
    with pytest.raises(RuntimeError), telemetry.span("cli.boom", {"surface": "cli"}):
        raise RuntimeError("kaboom")
    with pytest.raises(ValueError), telemetry.span("cli.bad", {"surface": "cli"}):
        raise ValueError("a user-typed name")
    boom, bad = spans.get_finished_spans()
    assert boom.status.status_code.name == "ERROR"
    assert [e.name for e in boom.events] == ["exception"]
    assert [e.name for e in bad.events] == ["exception"]
    assert "a user-typed name" not in repr(dict(bad.events[0].attributes or {}))
    assert dict(bad.events[0].attributes or {})["exception.type"] == "ValueError"


def _points(reader: Any, metric: str) -> dict[str, int]:
    """Observation counts per surface for one metric."""
    data = reader.get_metrics_data()
    found: dict[str, int] = {}
    for resource in data.resource_metrics:
        for scope in resource.scope_metrics:
            for m in scope.metrics:
                if m.name == metric:
                    for point in m.data.data_points:
                        count = getattr(point, "count", None) or point.value
                        found[point.attributes["surface"]] = count
    return found


def test_duration_histogram_per_surface(
    spans: InMemorySpanExporter, monkeypatch: pytest.MonkeyPatch
) -> None:
    import anyio
    from fastapi.testclient import TestClient
    from mcp import Client
    from typer.testing import CliRunner

    from rodents.cli.main import app
    from rodents.mcp_server.server import build_server
    from rodents.rest.app import create_app

    _no_watch(monkeypatch)
    CliRunner().invoke(app, ["run"])
    TestClient(create_app()).get("/healthz")

    async def call() -> None:
        async with Client(build_server()) as client:
            await client.call_tool("status", {})

    anyio.run(call)
    reader = spans.metric_reader  # type: ignore[attr-defined]
    assert _points(reader, "rodents.duration") == {"cli": 1, "http": 1, "mcp": 1}
    assert _points(reader, "rodents.requests") == {"cli": 1, "http": 1, "mcp": 1}


def test_log_record_carries_active_trace_ids(
    spans: InMemorySpanExporter, caplog: pytest.LogCaptureFixture
) -> None:
    import logging

    log = logging.getLogger("rodents.test")
    caplog.set_level(logging.INFO)
    with telemetry.span("cli.logging", {"surface": "cli"}) as cur:
        log.info("inside")
        ctx = cur.get_span_context()
    log.info("outside")
    inside, outside = (r for r in caplog.records if r.name == "rodents.test")
    assert inside.trace_id == format(ctx.trace_id, "032x")  # type: ignore[attr-defined]
    assert inside.span_id == format(ctx.span_id, "016x")  # type: ignore[attr-defined]
    assert outside.trace_id == ""  # type: ignore[attr-defined]


SENTINEL = "s3ntinel-Secr3t-9f2a"


def _all_exported_text(spans: Any, caplog: pytest.LogCaptureFixture) -> str:
    parts = [repr(s.to_json()) for s in spans.get_finished_spans()]
    data = spans.metric_reader.get_metrics_data()
    parts.append(data.to_json() if data else "")
    parts += [f"{r.getMessage()} {r.__dict__.get('trace_id', '')}" for r in caplog.records]
    return "\n".join(parts)


def test_sentinel_secret_never_exported(
    spans: InMemorySpanExporter,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import anyio
    from fastapi.testclient import TestClient
    from mcp import Client
    from typer.testing import CliRunner

    from rodents.cli.main import app
    from rodents.mcp_server.server import build_server
    from rodents.rest.app import create_app

    monkeypatch.setenv("API_TOKEN", SENTINEL)
    CliRunner().invoke(app, ["run", "--start-time", SENTINEL])
    client = TestClient(create_app())
    client.put(
        f"/config?token={SENTINEL}",
        json={"start_time": SENTINEL},
        headers={"authorization": f"Bearer {SENTINEL}"},
    )
    client.get(f"/healthz?api_key={SENTINEL}", headers={"x-api-key": SENTINEL})

    async def call() -> None:
        async with Client(build_server()) as c:
            await c.call_tool("configure", {"start_time": SENTINEL})
            await c.call_tool("configure", {"delay_mean": SENTINEL})

    anyio.run(call)
    text = _all_exported_text(spans, caplog)
    assert SENTINEL not in text
    assert SENTINEL[-4:] not in text


def test_version_command_within_startup_budget() -> None:
    import time

    env = {name: os.environ[name] for name in os.environ if not name.startswith("OTEL_")}
    started = time.perf_counter()
    done = subprocess.run(
        [sys.executable, "-m", "rodents.cli.main", "--version"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    elapsed = time.perf_counter() - started
    assert done.returncode == 0, done.stderr
    assert elapsed < 2.0, f"--version took {elapsed:.2f}s with the extra installed and no endpoint"
