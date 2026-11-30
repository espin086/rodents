# Runbook: deploy

**Last exercised:** 2026-11-28, local macOS (local path only; container path not yet exercised)

Scope today: running the application locally or in the container image. Cloud deploys come with
change 0004 and will extend this page.

## Symptom

A new version must run somewhere, or the HTTP adapter is not answering.

## Impact

Until it runs, nothing serves requests. Callers of `/healthz` and `/status` get a refused connection.

## Check

```bash
git log --oneline -3
rodents --version
make check
```

`make check` passes, and the version matches `src/rodents/__about__.py`.

## Fix

Local path:

1. `uv sync --locked --all-extras`
2. `rodents serve --port 8000`

Container path (needs Docker):

1. `make docker`
2. `docker compose up api`

## Verify

```bash
curl -s http://127.0.0.1:8000/healthz
```

Expected output: `{"status":"ok"}`.

## Escalate

Open an incident issue with the version, the `serve` log and the `curl` output.
See [incident](incident.md).
