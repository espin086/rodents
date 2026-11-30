# Quickstart

From a clone to a running rodents, in minutes. Each stage ends with one command that proves it
worked, and the output you should see.

## Stage 1: Install

You need Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/espin086/rodents
cd rodents
uv sync --locked --all-extras
uv run rodents --version
```

Expected output:

```text
0.1.0
```

## Stage 2: Run locally

Ask the library what the jiggler is doing. Nothing moves yet:

```bash
uv run python -c "import rodents; print(rodents.status().summary)"
```

Expected output:

```text
Not moving the mouse.
```

Then open the terminal UI. It needs an interactive terminal and a graphical session:

```bash
uv run rodents tui
```

Press Ctrl+R. Expected in the status card, inside working hours:

```text
Moving the mouse until 18:00.
```

Ctrl+S stops, F1 lists the keys and Ctrl+Q quits. On macOS the pointer moves only after your
terminal is allowed under Privacy & Security, Accessibility. The screen is described in
[docs/TUI.md](docs/TUI.md).

To check the HTTP adapter instead, start it and ask for its health:

```bash
uv run rodents serve --port 8000
curl -s http://127.0.0.1:8000/healthz
```

Expected output of `curl`:

```text
{"status":"ok"}
```

## Stage 3: See a trace

Needs Docker for the local Grafana stack, and the `otel` extra (already installed by the
`--all-extras` of stage 1). The full explanation is in [docs/OBSERVABILITY.md](docs/OBSERVABILITY.md).

```bash
docker compose --profile observability up -d lgtm
OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 uv run rodents serve --port 8000
curl -s http://127.0.0.1:8000/healthz
```

Expected output of `curl`:

```text
{"status":"ok"}
```

Then open <http://127.0.0.1:3000>, go to Explore, choose the Tempo data source and find the span
`http.GET /healthz` for service `rodents`.
