# Runbook: deploy

**Last exercised:** 2026-11-28, local macOS (local path only; container path not yet exercised)

Scope today: running the application locally or in the container image. Cloud deploys come with
change 0004 and will extend this page.

## Symptom

A new version must run on a machine, or `rodents` does not start there.

## Impact

Until it runs, the pointer on that machine is not moved and the screen can go idle.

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
2. `rodents tui`, then Ctrl+R

Container path (needs Docker):

1. `make docker`
2. `docker compose run --rm app --version` (a container has no screen; this checks the image only)

## Verify

```bash
rodents --version
```

The output is the new version, and the status card of `rodents tui` reads `Active`.

## Escalate

Open an incident issue with the version, the text of the status and notice cards.
See [incident](incident.md).
