# 0000 — Tasks

## Wave A — package and gates

- [x] **A1. Package skeleton** — `src/rodents/{__about__,core/greeting,cli/main}`;
      test: `tests/test_cli.py`, `tests/test_core.py`.
- [x] **A2. Architecture tests** — `tests/architecture/test_layering.py`.
- [x] **A3. Packaging invariants** — `tests/test_packaging.py` (SemVer regex parity with
      `check_release.py`, CHANGELOG section for current version).
- [x] **A4. CI workflow** — `ci.yml`: lint (+actionlint, hadolint), mypy, pytest matrix,
      openspec validate, build smoke, docker build + Trivy, pip-audit, `all-green`.
- [x] **A5. PR gates** — `pr-gates.yml` + `check_pr_gates.py`; test: `tests/test_pr_gates.py`.

## Wave B — release

- [x] **B1. Release decision** — `check_release.py` (from an earlier project); test: `tests/test_release_script.py`.
- [x] **B2. Release workflow** — PyPI, Docker Hub + GHCR, GitHub release with CHANGELOG notes;
      test: `tests/test_changelog_section.py`.
- [x] **B3. Docker** — multi-stage `Dockerfile`, `.dockerignore`, `compose.yaml`; verified by
      `make docker`.

## Wave C — harness

- [x] **C1. `.claude/settings.json`** — allow/deny + hook wiring.
- [x] **C2. Hooks** — five scripts; test: `tests/test_hooks.py` (run each with fixture JSON).
- [x] **C3. Agents and skills** — five each, under 200 lines total; rules under 40 lines each.
- [x] **C4. Claude review workflow** — bug hunt + conformance + `@claude` on demand.

## Wave D — repo and lake

- [x] **D1. Hygiene files** — CONTRIBUTING, SECURITY, CHANGELOG, templates, labeler, Dependabot,
      CodeQL, template-sync, `apply-ruleset.sh`, `rename.py`.
- [ ] **D2. Context lake submodule** — add `context-lake` at its first `main` commit.
- [ ] **D3. GitHub setup** — repo created as template in `AI-Solutions-Lab-LLC`, ruleset applied,
      `ANTHROPIC_API_KEY` secret set, `RELEASE_ENABLED` left unset until PyPI publisher exists.
