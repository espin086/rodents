# Runbook: rollback

**Last exercised:** 2026-11-28, local macOS (local path only; container path not yet exercised)

Scope today: returning a local checkout or the container image to the previous version. Cloud
rollback comes with change 0004.

## Symptom

The version just deployed does not start or does not move the pointer, and the previous version
worked.

## Impact

The screen can go idle until the previous version runs again.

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
3. `docker compose run --rm app --version`

Then open an issue to fix forward on a branch. Do not commit to `main`.

## Verify

```bash
rodents --version
```

The output is the previous version's number.

## Escalate

Record the failing version, the commit you returned to and the symptom in an incident issue.
See [incident](incident.md).
