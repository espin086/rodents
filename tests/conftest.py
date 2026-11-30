"""Shared fixtures. Every test runs against a fake desktop: no pointer moves, no key is pressed."""

from __future__ import annotations

import time as clock
from collections.abc import Callable, Iterator
from datetime import time

import pytest

from rodents import service, telemetry
from rodents.engine import Jiggler

NOON = time(12, 0)


class FakeDesktop:
    """A ``Desktop`` that records what it was asked to do."""

    def __init__(self, size: tuple[int, int] = (1920, 1080)) -> None:
        self.screen = size
        self.calls: list[tuple[object, ...]] = []
        self.fail_with: Exception | None = None

    def size(self) -> tuple[int, int]:
        return self.screen

    def _record(self, *call: object) -> None:
        if self.fail_with is not None:
            raise self.fail_with
        self.calls.append(call)

    def move_to(self, x: int, y: int, duration: float) -> None:
        self._record("move", x, y, duration)

    def next_tab(self) -> None:
        self._record("next_tab")

    def previous_tab(self) -> None:
        self._record("previous_tab")


def wait_until(condition: Callable[[], bool], timeout: float = 5.0) -> bool:
    """Poll ``condition`` until it holds or ``timeout`` seconds pass."""
    deadline = clock.monotonic() + timeout
    while clock.monotonic() < deadline:
        if condition():
            return True
        clock.sleep(0.005)
    return condition()


@pytest.fixture
def desktop() -> FakeDesktop:
    return FakeDesktop()


@pytest.fixture(autouse=True)
def shared_jiggler(desktop: FakeDesktop) -> Iterator[Jiggler]:
    """Give the public functions a jiggler on the fake desktop, at noon, for every test."""
    jiggler = Jiggler(desktop, clock=lambda: NOON, idle_poll=0.01)
    service.install(jiggler)
    yield jiggler
    service.install(None)


@pytest.fixture
def spans(monkeypatch: pytest.MonkeyPatch) -> Iterator[object]:
    """Turn telemetry on with in-memory exporters. Yields the span exporter."""
    pytest.importorskip("opentelemetry.sdk")
    from opentelemetry.sdk.metrics.export import InMemoryMetricReader
    from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

    for name in telemetry.ENDPOINT_VARS:
        monkeypatch.delenv(name, raising=False)
    telemetry.shutdown()
    exporter = InMemorySpanExporter()
    reader = InMemoryMetricReader()
    assert telemetry.setup(span_exporter=exporter, metric_reader=reader)
    exporter.metric_reader = reader  # type: ignore[attr-defined]
    yield exporter
    telemetry.shutdown()
