# Observability

Why: when a command is slow or a request fails, a trace shows which step took the time and which
call raised. Telemetry here is off until you point it at a collector, and it exports nothing
you did not allow.

The application emits OpenTelemetry spans, metrics and log correlation ids. It sends them to an
OTLP endpoint you set. Without the endpoint, or without the `otel` extra, nothing is imported and
nothing is sent.

## See a trace locally

Three commands. The first needs Docker and starts one container (Grafana, Tempo, Loki, Prometheus
and an OpenTelemetry collector). The other two run the app on your machine.

```bash
docker compose --profile observability up -d lgtm
OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 uv run rodents serve --port 8000
curl -s http://127.0.0.1:8000/healthz
```

Then open <http://127.0.0.1:3000> (Grafana; the stack's default login is `admin` / `admin`, and the
port is bound to loopback only). In Explore, pick the Tempo data source, search for service
`rodents`, and open the span `http.GET /healthz`. Metrics are in the Prometheus data
source as `rodents_requests_total` and `rodents_duration_seconds`.

Stop the stack with `docker compose --profile observability down`.

## What is emitted

| Surface | Span | Notes |
|---|---|---|
| CLI | `cli.run` | one per command, covering the settings check and the start, not the hours it then runs; `serve` and `mcp` are traced per request and per tool call instead |
| HTTP | `http.<METHOD> <route>` | an incoming `traceparent` header is continued |
| MCP | `mcp.<tool>` | tool arguments are not recorded |
| Terminal UI | `tui.<action>` | one per action; what the user typed is not recorded |

- Metrics: a counter `rodents.requests` and a histogram `rodents.duration`,
  labeled `surface` (`cli`, `http`, `mcp`, `tui`) and `outcome` (`ok`, `error`).
- Logs: each record gets `trace_id` and `span_id` (empty outside a span). Add them to your log
  format to jump from a log line to its trace.
- An exception sets the span to ERROR and is recorded once. For `ValueError`, `TypeError`,
  `KeyError` and `ValidationError` only the type is recorded, since their messages carry input.

## Configuration

Standard OpenTelemetry variables. Install the extra first: `uv sync --extra otel` (or
`pip install "rodents[otel] @ git+https://github.com/espin086/rodents"`).

| Variable | Effect |
|---|---|
| `OTEL_EXPORTER_OTLP_ENDPOINT` | where to send; unset means telemetry is off |
| `OTEL_SERVICE_NAME` | overrides the service name `rodents` |
| `OTEL_RESOURCE_ATTRIBUTES` | extra resource attributes such as `deployment.environment=dev` |
| `OTEL_TRACES_SAMPLER` | sampling, for example `parentbased_traceidratio` |

If the endpoint is set but the extra is missing, one warning prints on stderr and the command
runs normally.

## What never leaves the process

Span attributes pass an allowlist in `src/rodents/telemetry.py`. Query strings, headers,
request bodies and tool arguments are not on it. Adding an attribute means editing that set in a
reviewed change.

Cloud collectors for Google Cloud and AWS arrive with the cloud deploy change 0004.
