# observability: spec delta (0006)

## ADDED Requirements

### Requirement: Every application surface is traced

When telemetry is configured, each CLI command, HTTP request and MCP tool call SHALL produce
one OpenTelemetry span, a count and a duration measurement.

#### Scenario: A CLI command
- **WHEN** `<cli> hello JJ` runs with an in-memory span exporter installed
- **THEN** exactly one span named `cli.hello` SHALL be exported with status OK

#### Scenario: An HTTP request
- **WHEN** a test client calls `POST /hello`
- **THEN** one span named for the method and route SHALL be exported
- **AND** an incoming `traceparent` header SHALL be continued, not replaced

#### Scenario: An MCP tool call
- **WHEN** a client calls the `greet` tool
- **THEN** one span named `mcp.greet` SHALL be exported

#### Scenario: A failure is visible
- **WHEN** the public API raises inside any of the three surfaces
- **THEN** the span status SHALL be ERROR and the exception SHALL be recorded once

### Requirement: Telemetry is off unless configured

With no OTLP endpoint configured, or without the `otel` extra, the application SHALL export
nothing and SHALL NOT import the OpenTelemetry SDK.

#### Scenario: Not configured
- **WHEN** `<cli> hello JJ` runs with no `OTEL_EXPORTER_OTLP_ENDPOINT`
- **THEN** `sys.modules` SHALL NOT contain `opentelemetry.sdk`
- **AND** no network connection SHALL be attempted

#### Scenario: Extra missing but endpoint set
- **WHEN** an endpoint is configured in an environment without the `otel` extra
- **THEN** the command SHALL still succeed
- **AND** one warning on stderr SHALL name the extra and its install command

#### Scenario: Startup cost
- **WHEN** `<cli> --version` runs with the extra installed and no endpoint
- **THEN** it SHALL finish within the time budget set in the test

### Requirement: The core stays free of telemetry

No module under `core/` SHALL import OpenTelemetry or the project's telemetry module.

#### Scenario: Architecture test
- **WHEN** `tests/architecture/test_layering.py` runs
- **THEN** it SHALL fail if a `core/` module imports `opentelemetry` or `<pkg>.telemetry`
- **AND** `opentelemetry` SHALL be imported only by `<pkg>/telemetry.py`

### Requirement: Telemetry carries no secrets or inputs

Span attributes SHALL come from an allowlist and SHALL NOT contain secret values, request
bodies or tool arguments.

#### Scenario: Sentinel secret
- **WHEN** a sentinel secret is configured and passed through each surface
- **THEN** neither the value nor its last four characters SHALL appear in any exported span,
  metric or log record

#### Scenario: Unknown attribute
- **WHEN** code sets a span attribute whose name is not on the allowlist
- **THEN** the telemetry helper SHALL drop it and a test SHALL fail

### Requirement: Logs lead to traces

A log record emitted while a span is active SHALL carry that span's trace and span ids.

#### Scenario: Correlation
- **WHEN** an adapter logs during a request
- **THEN** the record SHALL include `trace_id` and `span_id` equal to the active span's

### Requirement: A trace is visible locally

The repository SHALL provide a local stack that shows a trace without a cloud account.

#### Scenario: Local stack
- **WHEN** a developer runs `docker compose --profile observability up` and calls
  `GET /healthz`
- **THEN** a trace for that request SHALL be findable in the local Grafana
- **AND** `docs/OBSERVABILITY.md` SHALL list the exact commands and the URL

### Requirement: Deployed applications export to the provider

The Terraform for each cloud target SHALL be able to run a collector that exports OTLP to
that provider's tracing and metrics services.

#### Scenario: Collector by variable
- **WHEN** the Terraform variable that enables telemetry is true
- **THEN** the plan SHALL include a collector next to the service and the service SHALL
  receive `OTEL_EXPORTER_OTLP_ENDPOINT` pointing at it
- **AND WHEN** it is false
- **THEN** the plan SHALL include no collector and no telemetry permission
