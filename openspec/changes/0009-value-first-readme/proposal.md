---
change: 0009-value-first-readme
milestone: next
depends_on: [0005-one-template-every-surface]
status: implemented
issue: https://github.com/espin086/rodents/issues/26
---

# 0009: The README leads with the value rodents adds

Closes #26. Docs-only maintenance, so the plan and the change land in one pull request
(`.claude/rules/one-pr-per-spec.md`).

## Why

A visitor decides from the first screen whether a project is worth their time, and this README opened
with setup and tooling. It now follows the value-first standard from project-template
(`docs/README-STANDARD.md`, espin086/project-template#57).

## What Changes

- `README.md` rewritten to the standard. Setup and internals move under "Get started", "How it works"
  and "For developers"; nothing true is removed.
- `docs/README-STANDARD.md` copied from the template (the weekly sync brings the same file).
- `tests/test_readme.py`: the first screen has no commands, and the sections appear in the standard's order.

## Impact

Docs and one test file. No code, packaging or workflow change.
