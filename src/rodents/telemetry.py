"""OpenTelemetry setup for the adapters. The only module that imports ``opentelemetry``.

Telemetry is off unless ``OTEL_EXPORTER_OTLP_ENDPOINT`` (or the traces variant) is set and the
``otel`` extra is installed. With neither, nothing is imported and nothing is exported: ``tracer()``
and ``meter()`` return no-op objects that need no SDK. ``core/`` never imports this module.
"""

from __future__ import annotations

import logging
import os
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

SERVICE_NAME = "rodents"
EXTRA_SPEC = "rodents[otel]"
ENDPOINT_VARS = ("OTEL_EXPORTER_OTLP_ENDPOINT", "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT")

# The only span attributes that leave the process. Request bodies, tool arguments, headers and
# secrets are not on it, so a new attribute is a reviewed change to this set.
ALLOWED_ATTRIBUTES = frozenset(
    {
        "cli.command",
        "mcp.tool",
        "tui.action",
        "http.method",
        "http.request.method",
        "http.route",
        "http.status_code",
        "http.response.status_code",
        "surface",
        "outcome",
        "error.type",
    }
)


class _NoopSpan:
    def set_attribute(self, key: str, value: Any) -> None:
        return None

    def set_attributes(self, attributes: dict[str, Any]) -> None:
        return None

    def __enter__(self) -> _NoopSpan:
        return self

    def __exit__(self, *exc: object) -> None:
        return None


class _NoopTracer:
    def start_as_current_span(self, name: str, **kwargs: Any) -> _NoopSpan:
        return _NoopSpan()


class _NoopInstrument:
    def add(self, amount: float, attributes: dict[str, Any] | None = None) -> None:
        return None

    def record(self, amount: float, attributes: dict[str, Any] | None = None) -> None:
        return None


class _NoopMeter:
    def create_counter(self, name: str, **kwargs: Any) -> _NoopInstrument:
        return _NoopInstrument()

    def create_histogram(self, name: str, **kwargs: Any) -> _NoopInstrument:
        return _NoopInstrument()


class _AllowlistExporter:
    """Wrap a span exporter so only allowlisted attributes leave the process.

    Instrumentation libraries add attributes of their own (full URLs with query strings, hosts,
    user agents). Filtering at export keeps those, and anything else, from carrying input.
    """

    def __init__(self, inner: Any) -> None:
        self._inner = inner

    def export(self, spans: Any) -> Any:
        from opentelemetry.sdk.trace import ReadableSpan

        clean = [
            ReadableSpan(
                name=s.name,
                context=s.context,
                parent=s.parent,
                resource=s.resource,
                attributes=allowed(dict(s.attributes or {})),
                events=s.events,
                links=s.links,
                kind=s.kind,
                status=s.status,
                start_time=s.start_time,
                end_time=s.end_time,
                instrumentation_scope=s.instrumentation_scope,
            )
            for s in spans
        ]
        return self._inner.export(clean)

    def shutdown(self) -> None:
        self._inner.shutdown()

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        return bool(self._inner.force_flush(timeout_millis))


def _guarded(exporter: Any) -> Any:
    """The exporter behind the allowlist. Typed ``Any``: the SDK base class is a lazy import."""
    return _AllowlistExporter(exporter)


class _State:
    tracer_provider: Any = None
    meter_provider: Any = None
    tracer: Any = _NoopTracer()
    meter: Any = _NoopMeter()
    warned: bool = False
    counter: Any = None
    histogram: Any = None
    log_factory: Any = None


_state = _State()


def endpoint_configured() -> bool:
    return any(os.environ.get(name) for name in ENDPOINT_VARS)


def enabled() -> bool:
    return _state.tracer_provider is not None


def setup(*, span_exporter: Any = None, metric_reader: Any = None) -> bool:
    """Turn telemetry on when configured. Returns whether it is on. Safe to call repeatedly.

    ``span_exporter`` and ``metric_reader`` let tests install in-memory ones; they count as
    configuration, so no endpoint is needed.
    """
    if enabled():
        return True
    if not (endpoint_configured() or span_exporter is not None or metric_reader is not None):
        return False
    try:
        from opentelemetry.sdk.metrics import MeterProvider
        from opentelemetry.sdk.resources import SERVICE_NAME as RESOURCE_SERVICE_NAME
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor
    except ImportError:
        if not _state.warned:
            _state.warned = True
            print(
                "telemetry: an OTLP endpoint is set but the 'otel' extra is not installed, "
                f'so nothing is exported. Install it with: pip install "{EXTRA_SPEC}"',
                file=sys.stderr,
            )
        return False

    resource = Resource.create({RESOURCE_SERVICE_NAME: SERVICE_NAME})
    tracer_provider = TracerProvider(resource=resource)
    if span_exporter is not None:
        tracer_provider.add_span_processor(SimpleSpanProcessor(_guarded(span_exporter)))
    else:
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

        tracer_provider.add_span_processor(BatchSpanProcessor(_guarded(OTLPSpanExporter())))

    readers = [metric_reader] if metric_reader is not None else []
    if metric_reader is None:
        from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
        from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader

        readers = [PeriodicExportingMetricReader(OTLPMetricExporter())]
    meter_provider = MeterProvider(resource=resource, metric_readers=readers)

    _state.tracer_provider = tracer_provider
    _state.meter_provider = meter_provider
    _state.tracer = tracer_provider.get_tracer(SERVICE_NAME)
    _state.meter = meter_provider.get_meter(SERVICE_NAME)
    _state.counter = _state.meter.create_counter(
        "rodents.requests", description="Commands, requests and tool calls."
    )
    _state.histogram = _state.meter.create_histogram(
        "rodents.duration", unit="s", description="Duration per surface."
    )
    _install_log_correlation()
    return True


def shutdown() -> None:
    """Flush and turn telemetry off again. Tests call this between cases."""
    for provider in (_state.tracer_provider, _state.meter_provider):
        if provider is not None:
            provider.shutdown()
    _state.tracer_provider = None
    _state.meter_provider = None
    _state.tracer = _NoopTracer()
    _state.meter = _NoopMeter()
    _state.counter = None
    _state.histogram = None
    _state.warned = False
    if _state.log_factory is not None:
        logging.setLogRecordFactory(_state.log_factory)
        _state.log_factory = None


def tracer() -> Any:
    return _state.tracer


def meter() -> Any:
    return _state.meter


def allowed(attributes: dict[str, Any]) -> dict[str, Any]:
    """Keep only allowlisted attributes. Everything else is dropped, never exported."""
    return {k: v for k, v in attributes.items() if k in ALLOWED_ATTRIBUTES}


def _install_log_correlation() -> None:
    """Give every log record ``trace_id`` and ``span_id`` (empty when no span is active)."""
    if _state.log_factory is not None:
        return
    from opentelemetry import trace

    previous = logging.getLogRecordFactory()
    _state.log_factory = previous

    def factory(*args: Any, **kwargs: Any) -> logging.LogRecord:
        record = previous(*args, **kwargs)
        context = trace.get_current_span().get_span_context()
        valid = context.is_valid
        record.trace_id = format(context.trace_id, "032x") if valid else ""
        record.span_id = format(context.span_id, "016x") if valid else ""
        return record

    logging.setLogRecordFactory(factory)


def record_measurement(surface: str, outcome: str, seconds: float) -> None:
    """Count one command, request or tool call and record its duration."""
    attributes = {"surface": surface, "outcome": outcome}
    if _state.counter is not None:
        _state.counter.add(1, attributes)
        _state.histogram.record(seconds, attributes)


# Exception types whose message can carry user input. Only the type is recorded for these.
REDACT_MESSAGE_TYPES = frozenset({"ValueError", "ValidationError", "KeyError", "TypeError"})


def _fail(current: Any, exc: BaseException) -> None:
    """Set ERROR on the span and record the exception once. No-op without telemetry."""
    if not enabled():
        return
    from opentelemetry.trace import Status, StatusCode

    kind = type(exc).__name__
    current.set_status(Status(StatusCode.ERROR))
    current.set_attribute("error.type", kind)
    if kind in REDACT_MESSAGE_TYPES:
        current.add_event("exception", {"exception.type": kind})
    else:
        current.record_exception(exc)


@contextmanager
def span(
    name: str,
    attributes: dict[str, Any] | None = None,
    *,
    passthrough: tuple[type[BaseException], ...] = (),
) -> Iterator[Any]:
    """One span with allowlisted attributes. A no-op without telemetry.

    An exception sets the span status to ERROR and is recorded once. Types in ``passthrough``
    (for example a CLI's normal exit) are not failures.
    """
    with tracer().start_as_current_span(
        name, record_exception=False, set_status_on_exception=False
    ) as current:
        current.set_attributes(allowed(attributes or {}))
        started = time.perf_counter()
        outcome = "ok"
        try:
            yield current
        except passthrough:
            raise
        except BaseException as exc:
            outcome = "error"
            _fail(current, exc)
            raise
        finally:
            surface = (attributes or {}).get("surface")
            if surface:
                record_measurement(str(surface), outcome, time.perf_counter() - started)


def instrument_app(app: Any) -> None:
    """Trace each request of a FastAPI app as ``http.<METHOD> <route>``, continuing traceparent."""
    if not enabled():
        return
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

    def rename(request_span: Any, _scope: Any) -> None:
        name = getattr(request_span, "name", None)
        if name and request_span.is_recording():
            request_span.update_name(f"http.{name}")

    async def measure(request: Any, call_next: Any) -> Any:
        started = time.perf_counter()
        outcome = "error"
        try:
            response = await call_next(request)
            outcome = "error" if response.status_code >= 500 else "ok"
            return response
        finally:
            record_measurement("http", outcome, time.perf_counter() - started)

    app.middleware("http")(measure)

    FastAPIInstrumentor.instrument_app(
        app,
        server_request_hook=rename,
        tracer_provider=_state.tracer_provider,
        exclude_spans=["send", "receive"],
    )
