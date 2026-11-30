# Tasks

## Foundation review artifacts

- [x] Share AGENTS instructions and link existing skills/rules for Codex; verify real link resolution.
- [x] Standardize issue/plan/implementation PR guidance, task-sized commits, and shared skills.
- [x] Add a static home page, hosting inquiry form and explicit publication setup instructions.
- [x] Add hosted profile and opt-in automation examples linked to the context lake.
- [x] Validate specs, links, shell/YAML, package checks and distribution exclusions.

## After the planning PR merges — separate implementation PR

- [x] Open tracking issue #3 before starting the stronger gate implementation.
- [ ] Implement trusted API-backed issue/merged-plan/ancestry verification with fork-safe tokens.
- [ ] Cover passing merged-plan flow and rejected missing/wrong/unmerged/modified plans.
- [ ] Integrate the stronger gate into the required check and verify branch rules require it.

Validation: 35 offline tests passed with 100% package coverage; Ruff, mypy and both
OpenSpec changes passed. Codex 0.154.0 discovered all 11 linked skills without errors.
Actionlint and shell checks passed; mirror integration fixtures covered drift, stale source,
rerun/no-op, deletion and exact gitlink retention. Wheel/sdist built and passed strict Twine
checks, excluding private context and agent/site/template artifacts. Desktop home page
rendered in Chrome; Pages, cloud deployment and live mirrors remain unactivated.

- [x] Preserve merged connection PR #2 and advance the lake pin to the published review revision.
