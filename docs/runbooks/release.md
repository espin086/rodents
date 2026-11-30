# Runbook: release

**Last exercised:** 2026-11-28, local macOS (steps 1 to 3; the merge and publish run in `release.yml`, not yet exercised here)

The long form, with one-time setup, is [docs/RELEASING.md](../RELEASING.md).

## Symptom

Changes are merged and users should get them under a new version number.

## Impact

Until released, `pip install` and the image tag give users the old behavior.

## Check

```bash
make check
git log --oneline -5
```

`make check` passes and `CHANGELOG.md` `[Unreleased]` lists the user-visible changes.

## Fix

1. Bump `__version__` in `src/rodents/__about__.py`.
2. Rename `## [Unreleased]` to `## [X.Y.Z] - YYYY-MM-DD` in `CHANGELOG.md` and add a fresh empty `[Unreleased]`.
3. Run `uv run python .github/scripts/changelog_section.py X.Y.Z` and confirm it prints the notes.
4. Open a pull request titled `release: vX.Y.Z` and merge it. `release.yml` does the rest.

## Verify

```bash
uv run python .github/scripts/changelog_section.py X.Y.Z
```

The notes print. After the merge, the release workflow's `github-release` job is green.

## Escalate

If a publish job fails, open an incident issue with the failing job's name and log line.
Versions on PyPI are immutable, so fix forward with the next patch number.
