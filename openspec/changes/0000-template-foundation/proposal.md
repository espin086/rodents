---
change: 0000-template-foundation
milestone: template v0.1.0
depends_on: []
status: proposed
---

# 0000 — Template foundation

## Outcome

A new AISL repo made from this template ships its first release with no setup beyond
secrets and a version bump:

```
Use this template  ->  python scripts/rename.py my-tool  ->  git submodule update --init
-> bump __about__.py + CHANGELOG  ->  merge PR  ->  live on PyPI, Docker Hub, GHCR, GitHub Releases
```

Every PR is checked four ways before merge: CI (lint, types, tests, build, image, audit),
policy gates (OpenSpec change present, CHANGELOG line, SemVer, Conventional Commits),
Claude bug-hunt review with inline comments, and Claude conformance review against the
OpenSpec change and the context lake.

## Why

JJ is a sole developer running several repos under `AI-Solutions-Lab-LLC`. Each repo
re-derived its CI, release flow, and agent configuration by hand, and design decisions were
re-explained per repo. This template fixes the mechanics once and puts the design memory in
one shared submodule (`context-lake`, a private `context-lake` repository)
so agents read decisions instead of asking for them.

Release engineering is lifted from an earlier private project change
`0000-release-engineering` (its `ci.yml`, `release.yml`, `check_release.py` and contract
tests), which proved the version-gated flow against live PyPI.

## What changes

- **Capability `release-pipeline`**: reusable CI gate, version-gated publish to PyPI
  (Trusted Publishing + attestations), multi-arch image to Docker Hub and GHCR with SBOM
  and provenance, GitHub release with notes cut from `CHANGELOG.md`.
- **Capability `pr-gates`**: `.github/workflows/pr-gates.yml` + `check_pr_gates.py`.
  Major paths require an `openspec/changes/**` touch; `src/` requires a CHANGELOG line;
  a version bump requires a matching CHANGELOG section; PR title is Conventional Commits.
  `skip-openspec` / `skip-changelog` labels bypass with a stated reason.
- **Capability `harness`**: `.claude/` with five hooks (session context, lake lookup,
  main-branch guard, OpenSpec reminder, stop checklist), five agents (implementer,
  reviewer, security-reviewer, spec-author, release-manager), five skills (`/lake`,
  `/propose`, `/ship`, `/review-pr`, `/release`), five short rules, and a deny-list in
  `settings.json`. Total agent + skill + CLAUDE.md text under 200 lines; everything
  else is looked up in the lake on demand.
- **Claude PR review**: `claude-review.yml` runs the Anthropic `code-review` plugin for
  inline bug comments and a second conformance pass that follows `/review-pr`.
- **Package skeleton**: `src/rodents/{core,cli}`, architecture tests, packaging
  tests, Dockerfile (uv build stage, non-root runtime), `compose.yaml`, `Makefile`,
  pre-commit (ruff, mypy, actionlint, hadolint, gitleaks, no-commit-to-main).
- **Repo hygiene**: CONTRIBUTING, SECURITY, CHANGELOG (Keep a Changelog), PR and issue
  templates, CODEOWNERS, labeler, Dependabot, CodeQL, `template-sync.yml` so downstream
  repos receive template updates as PRs, `scripts/apply-ruleset.sh` for branch rules.
- **Submodule**: `context-lake/` pinned to the lake's `main`.

## Non-goals

- A web or API adapter (add per project as its own change).
- Windows CI (macOS + Linux only; add if a project needs it).
- Required human reviewers. Sole-developer policy: PR required, zero approvals.
- Any content inside the context lake itself; that repo has its own OpenSpec.

## Risks

- `claude-review.yml` costs API tokens per push. Mitigation: `--max-turns`, drafts skipped,
  concurrency cancels superseded runs.
- Trivy / pip-audit can go red on a transitive advisory with no fix. Mitigation:
  documented ignore path in `docs/RELEASING.md`.
- `template-sync` needs a token that can read the private template. Mitigation: documented;
  the job is a no-op until configured.
