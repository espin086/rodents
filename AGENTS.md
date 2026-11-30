# rodents

A mouse jiggler on `espin086/project-template`. Pure logic in `src/rodents/core/`, the public
API at the package root, four thin adapters: `cli/`, `rest/` (extra `api`), `mcp_server/` (extra `mcp`),
`tui/` (colors only in `tui/theme.py`, practices in `docs/TUI.md`). The jiggler thread is `engine.py`; `service.py` holds the public
functions (`configure`, `start`, `stop`, `toggle`, `status`) over one shared jiggler. Desktop
drivers sit behind a `Protocol` in `data/`; only `data/adapters/` imports `pyautogui` or
`keyboard`. Tests never touch the real desktop: `tests/conftest.py` installs a fake one.
Spec-driven: no major change without an OpenSpec change folder. Design memory, when a project has
any, lives in the `context-lake/` folder, not in this file.

## Read order (progressive disclosure)

1. `context-lake/README.md` (the lake index) when the folder has pages and a task needs a
   design decision, a rule, or a template. Open only the pages the index points to. An empty
   folder is normal: use local docs and specs and do not claim lake conformance.
2. `openspec/project.md` and the active change under `openspec/changes/` when implementing.
3. Read applicable `.agents/rules/` files (linked to `.claude/rules/`). Claude loads its
   rules automatically; Codex must read them explicitly, including path-scoped rules.
4. Skills (`lake`, `propose`, `ship`, `review-pr`, `release`) carry the procedures.
   Claude uses `/name`; Codex can invoke `$name`. Commands/tools differ; procedures are shared.

## Commands

```
make install     # uv venv + editable install + pre-commit
make check       # ruff, mypy, pytest (offline), openspec validate  = the PR gate
make docker      # build image and smoke-test --version
openspec new change <slug>   # start a change (or /propose)
```

## Hard rules (details in the linked rules and CONTRIBUTING.md)

- Never commit on `main`. Branch, PR, green `All checks passed`, squash-merge.
- One local session, one PR per spec. No PR size limit: work a spec or large body of work locally on one branch, verify locally, open one PR at the end with one `Closes #N` per issue. Sub-issues and OpenSpec tasks track the pieces. No mid-work CI waits. Stacks are opt-in. Rule: `.claude/rules/one-pr-per-spec.md`.
- `core/` never imports I/O, logging, env, or `cli/`. `tests/architecture/` fails otherwise.
- Every scenario in a spec delta has a test that names it. Math and logic tested against known
  answers, never live data (`@pytest.mark.network` for the rest).
- `CHANGELOG.md` `[Unreleased]` gets a line for every user-visible change.
- Release = bump `src/rodents/__about__.py` + CHANGELOG section + merge. Nothing manual.
- Secrets never enter the repo or a prompt. Agent-specific settings are not universal controls.
- Every PR closes a GitHub issue: `Closes #<n>` in the body, fixes and releases included.
  No issue yet? Create it first (`gh issue create`). A planning PR closes its `Plan:`
  sub-issue. `.claude/hooks/pr-issue-link.sh` (Claude and `.codex/hooks.json`) and PR gate 5
  enforce it. Why: `.claude/rules/pr-issue-link.md`.
- Planned with change 0003: every setting is declared once in `settings.py`; `doctor` checks it
  and every failing line carries its fix (`.claude/rules/settings-and-doctor.md`).
- Planned with change 0004: the CLI may deploy cloud infrastructure (GCP or AWS), only securely
  and never pinned to a project: operator identity, Terraform with remote locked state,
  plan-then-apply, secrets by reference, CI never applies (`.claude/rules/cloud-deploy.md`).
- Follow `CONTRIBUTING.md`: issue → planning PR → maintainer merges plan → implementation PR.
  An unmerged plan is not permission to code. Work one task per coherent commit.
- After every Python edit: `ruff format <file>` then `ruff check --select I --fix <file>`
  (line length 100, set in `pyproject.toml`). Ruff is the only formatter. Do not manually
  reorder imports.

## Code Review Rules

Check the linked issue, merged planning PR, accepted scope, task-to-commit mapping, and
`CONTRIBUTING.md` PR size target. Flag missing tests, secret exposure, adapter leaks, an undeclared setting or
env read, a project/account/bucket literal, a cloud mutation outside the CLI, and
unjustified scope changes. Do not claim lake
conformance when the project has no lake pages. Agents open PRs and address findings; the maintainer merges.
