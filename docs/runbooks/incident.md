# Runbook: incident

**Last exercised:** 2026-11-28, local macOS (the check commands; filing the issue not yet exercised)

## Symptom

Users report a failure, a release job fails, or a health check stops answering.

## Impact

State who is affected and since when, with an absolute time and time zone.

## Check

```bash
rodents --version
gh run list --limit 5
git log --oneline -5
curl -s http://127.0.0.1:8000/healthz
```

A healthy service prints `{"status":"ok"}`. A failed run in `gh run list` names the workflow to open.

## Fix

1. Stabilize first. If the last deploy caused it, follow [rollback](rollback.md).
2. Open an issue with the Incident form (`.github/ISSUE_TEMPLATE/incident.yml`).
3. Fix forward on a branch with a test that reproduces the failure, then open a pull request that
   closes the issue.

## Verify

```bash
make check
```

The suite passes, and the symptom no longer reproduces with the commands under Check.

## Escalate

Tag the maintainer in the incident issue with the version, the command output and the time the
symptom started. For a vulnerability, follow [SECURITY.md](../../SECURITY.md) instead of a public issue.
