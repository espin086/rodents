# Runbook: rollback

**Last exercised:** 2026-11-28, local macOS (local path only; container path not yet exercised)

Scope today: returning a local checkout or the container image to the previous version. Cloud
rollback comes with change 0004.

## Symptom

The version just deployed fails its health check or breaks a caller, and the previous version
worked.

## Impact

Callers see errors until the previous version runs again.

## Check

```bash
git log --oneline -5
rodents --version
```

Pick the last commit or tag that was healthy.

## Fix

Local path:

1. `git switch --detach <previous-commit-or-tag>`
2. `uv sync --locked --all-extras`

Container path (needs Docker):

1. `git switch --detach <previous-commit-or-tag>`
2. `make docker`
3. `docker compose up api`

Then open an issue to fix forward on a branch. Do not commit to `main`.

## Verify

```bash
rodents --version
```

The output is the previous version's number, and `curl -s http://127.0.0.1:8000/healthz`
returns `{"status":"ok"}` once `serve` runs.

## Escalate

Record the failing version, the commit you returned to and the symptom in an incident issue.
See [incident](incident.md).
