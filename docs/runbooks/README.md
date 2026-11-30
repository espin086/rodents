# Runbooks

A runbook is the short list of commands someone follows when a thing breaks or must change.
Each one has the same sections (symptom, impact, check, fix, verify, escalate), uses only
commands this repository defines, and ends with a "Last exercised" line that says when and where
it was actually run.

| Runbook | Use it when |
|---|---|
| [deploy](deploy.md) | you are putting a version live |
| [rollback](rollback.md) | the live version is worse than the one before it |
| [incident](incident.md) | users report a failure or an alert fires |
| [rotate-secret](rotate-secret.md) | a token or key leaked or reached its expiry |
| [release](release.md) | you are cutting a new version number |

Cloud commands (`deploy cloud ...`) arrive with change 0004, so the deploy, rollback and
rotate-secret runbooks cover local and container paths only for now.

Write a new runbook from [TEMPLATE.md](TEMPLATE.md).
