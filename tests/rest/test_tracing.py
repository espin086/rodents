"""One span per HTTP request, continuing an incoming traceparent."""

from __future__ import annotations

import pytest

pytest.importorskip("opentelemetry.instrumentation.fastapi")
from fastapi.testclient import TestClient

from rodents.rest.app import create_app


def test_request_span_continues_traceparent(spans: object) -> None:
    trace_id, parent_id = "0af7651916cd43dd8448eb211c80319c", "b7ad6b7169203331"
    client = TestClient(create_app())
    response = client.post("/stop", headers={"traceparent": f"00-{trace_id}-{parent_id}-01"})
    assert response.status_code == 200
    finished = spans.get_finished_spans()  # type: ignore[attr-defined]
    assert [s.name for s in finished] == ["http.POST /stop"]
    (request_span,) = finished
    assert format(request_span.context.trace_id, "032x") == trace_id
    assert format(request_span.parent.span_id, "016x") == parent_id


def test_failure_marks_the_request_span_error(
    spans: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    def boom() -> object:
        raise RuntimeError("down")

    monkeypatch.setattr("rodents.rest.app.stop", boom)
    client = TestClient(create_app(), raise_server_exceptions=False)
    assert client.post("/stop").status_code == 500
    (request_span,) = spans.get_finished_spans()  # type: ignore[attr-defined]
    assert request_span.status.status_code.name == "ERROR"
    assert [e.name for e in request_span.events].count("exception") == 1
