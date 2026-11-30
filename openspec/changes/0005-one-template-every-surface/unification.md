# 0005: Reconciliation of the two templates

Why this exists: two repositories carried the same project template, so a fix landed in one
and not the other. This table is the review step before anything is ported (design D8). It
lists every tracked file that differs between this repository (`espin086/rodents`,
"this") and the archived `espin086/template-python-cli` ("personal"), and every file that
exists on one side only.

How it was made: both repositories were cloned fresh and compared with `git ls-files -s`.
Symbolic links and gitlinks were skipped and are listed as rows by their path. Files with the
same content on both sides are not listed.

| Count | Files |
|---|---|
| identical on both sides | 55 |
| differ | 44 |
| only in this repository | 53 |
| only in the personal copy | 7 |
| symbolic links and gitlinks, compared by path | 13 |

Winner column:

- `this`: this repository's file stays as it is. The Task column names a later task that edits
  it for another reason.
- `personal`: the personal copy has behavior this repository lacks. The file is ported by the
  named task.
- `merge`: both sides carry something worth keeping. The named task combines them.
- `remove`: neither side keeps the file in the unified template. The named task removes it or
  leaves it unported.

`tests/test_unification_table.py` reads this table. A `this` or `merge` file must exist now. A
`personal` file must exist once its task is ticked in `tasks.md`.

## Behavior only the personal copy has

1. The gate that every pull request closes an issue: hook, rule, Codex hook file, gate 5 in
   `check_pr_gates.py`, its workflow step and tests (task A2).
2. Wording that every pull request, not only the last one, carries a closing keyword, in the
   pull request template, `AGENTS.md` and `CONTRIBUTING.md` (task A3).

Design D8 also names "skip Claude review when no key is configured" and bot exemptions. This
repository already has both, in a more complete form (separate concurrency groups per event, a
skip for bot pull requests), so the personal copy does not win either one.

## Files that differ

| File | Winner | Task | Reason |
|---|---|---|---|
| `.claude/agents/implementer.md` | this | B3 | Reads the lake index; personal copy dropped the lake. Wording becomes conditional in B3. |
| `.claude/agents/reviewer.md` | this | B3 | Same lake wording. |
| `.claude/agents/security-reviewer.md` | this | B3 | Same lake wording. |
| `.claude/agents/spec-author.md` | this | B3 | Same lake wording. |
| `.claude/hooks/session-context.sh` | this | B3 | Reports the lake state; personal copy has no lake line. B3 makes an empty lake a normal state. |
| `.claude/rules/openspec-gate.md` | this | B3 | Points design decisions at the lake; B3 rewords. |
| `.claude/settings.json` | merge | A2 | This repository has the lake lookup hook; personal wires `pr-issue-link.sh`. Both are kept. |
| `.claude/skills/propose/SKILL.md` | this | B3 | Has the `/lake` step; B3 makes it conditional. |
| `.claude/skills/review-pr/SKILL.md` | this | B3 | Checks lake conformance; B3 makes it conditional. |
| `.claude/skills/review-pr/references/checklist.md` | this | - | Carries the settings and cloud checks the personal copy lacks. |
| `.dockerignore` | this | - | Same entries in a different order. |
| `.github/CODEOWNERS` | this | - | Owner `@espin086` is set; personal has a placeholder comment. |
| `.github/ISSUE_TEMPLATE/change.yml` | this | - | Has the lake pages field, which stays as an optional field. |
| `.github/dependabot.yml` | this | - | Sets the `build` prefix for dev dependencies so titles pass the title gate. |
| `.github/pull_request_template.md` | merge | A3 | Personal wording `Closes #` wins; this repository's secrets line stays minus the word "lake". |
| `.github/scripts/check_pr_gates.py` | merge | A2 | Personal gate 5 and `is_bot` helper added to this file. |
| `.github/workflows/ci.yml` | this | C2 | Rebuilds the runtime stage so security patches apply. C2 edits the install steps. |
| `.github/workflows/claude-review.yml` | this | B3 | Already skips without a key and keeps comment runs from cancelling each other. B3 rewords the lake steps. |
| `.github/workflows/pr-gates.yml` | merge | A2 | Personal adds the issue count step, `PR_BODY` and `issues: read`; this repository's bot note stays. |
| `.github/workflows/release.yml` | this | A6 | Has the runtime cache rebuild. A6 changes the image namespace. |
| `.github/workflows/template-sync.yml` | this | A6 | A6 points the source at `espin086/rodents`. |
| `.pre-commit-config.yaml` | this | B2 | Excludes the lake folder from formatters. B2 adds the gitlink guard. |
| `.templatesyncignore` | this | B1 | Keeps `context-lake`. B1 drops `.gitmodules` from the list. |
| `AGENTS.md` | merge | A3 | Personal adds the every-PR-closes-an-issue bullet. This repository's settings and cloud bullets stay. |
| `CHANGELOG.md` | this | - | Longer history, and the changelog keeps its old names by rule. |
| `CONTRIBUTING.md` | merge | A3 | Personal wording on `Closes` for every pull request and gate 5 wins. The rest is this repository's. |
| `Dockerfile` | this | C3 | Only the image source label differs. C3 rewrites the file as multi-stage. |
| `LICENSE` | this | - | Names the copyright holder instead of "The Authors". |
| `Makefile` | this | C2 | Only the image namespace differs. C2 changes install and build. |
| `README.md` | this | B3 | Describes the lake; B3 rewrites that part. |
| `SECURITY.md` | this | B3 | Has a contact address. B3 removes the lake sentence. |
| `compose.yaml` | this | A6 | Only the image namespace differs. |
| `docs/AGENT-HARNESS.md` | this | - | Records the Codex discovery check the personal copy dropped. |
| `docs/HARNESS.md` | this | B3 | Lists the lake lookup hook. B3 rewords. |
| `docs/HOME-PAGE.md` | this | - | Describes the private lake; the page is not in B3's list, so it is left. |
| `docs/HOSTING-PROFILES.md` | this | - | Carries the cloud target table the personal copy lacks. |
| `docs/RELEASING.md` | this | A6 | Org secret wording changes in A6. |
| `openspec/config.yaml` | this | B3 | Links lake pages; B3 rewords. |
| `openspec/project.md` | this | B3 | Lists the lake and planned changes; B3 rewords. |
| `pyproject.toml` | this | C1 | Newer dev tool floors. C1 and A6 edit the metadata. |
| `scripts/rename.py` | this | A6 | Also renames the image namespace. A6 changes the defaults. |
| `site/index.html` | this | A6 | Names the former organization; A6 renames. |
| `tests/test_hooks.py` | merge | A2 | Personal pull request hook tests are added; this repository's lake tests stay. |
| `tests/test_pr_gates.py` | merge | A2 | Personal gate 5 tests and the `body` and `linked` options are added. |

## Files only in this repository

| File | Winner | Task | Reason |
|---|---|---|---|
| `.agents/skills/lake` | this | B3 | Link to the `lake` skill the personal copy never had. |
| `.claude/hooks/lake-lookup.sh` | this | B3 | Lake lookup on prompt submit. B3 makes it silent on an empty folder. |
| `.claude/rules/cloud-deploy.md` | this | - | Rule for change 0004. |
| `.claude/rules/context-lake-first.md` | this | B3 | Becomes "read the lake when the project has one". |
| `.claude/rules/settings-and-doctor.md` | this | - | Rule for change 0003. |
| `.claude/skills/lake/SKILL.md` | this | B3 | The `lake` skill. |
| `docs/CONTEXT-LAKE.md` | this | B3 | Lake setup guide, rewritten for a plain folder. |
| `openspec/changes/0000-template-foundation` | this | B5 | Merged change history. |
| `openspec/changes/0001-connect-context-lake` | this | B5 | Merged change history. B5 marks it superseded. |
| `openspec/changes/0002-review-workflow` | this | - | Merged change history. |
| `openspec/changes/0003-settings-and-doctor` | this | - | Planned change. |
| `openspec/changes/0004-cloud-deployment` | this | - | Planned change. |
| `openspec/changes/0005-one-template-every-surface` | this | - | This change. |
| `openspec/changes/0006-production-ready-project` | this | - | Planned change. |
| `templates/github/mirror-personal.yml` | this | - | Inactive activation example. |
| `templates/scripts/prepare-mirror.sh` | this | - | Companion to the mirror example. |
| `templates/scripts/test-mirror.sh` | this | - | Companion to the mirror example. |
| `.gitmodules` | remove | B1 | The submodule goes; the lake becomes a plain folder (design D7). |
| `context-lake` | merge | B1 | A gitlink here, a plain folder in the personal copy. B1 keeps the folder, tracks only `.gitkeep`. |

## Files only in the personal copy

| File | Winner | Task | Reason |
|---|---|---|---|
| `.claude/hooks/pr-issue-link.sh` | personal | A2 | Denies `gh pr create` without a closing keyword. |
| `.claude/rules/pr-issue-link.md` | personal | A2 | The rule behind the hook and gate 5. |
| `.codex/hooks.json` | personal | A2 | Runs the same hook for Codex. |
| `context-lake/README.md` | remove | B1 | A stub index. The unified folder tracks only an empty `.gitkeep`. |
| `openspec/changes/0001-pr-issue-link` | remove | A2 | The personal copy's plan for the gate. Change 0005 carries the same requirement, and the number is taken here by `0001-connect-context-lake`. |

## Links compared by path

`.agents/rules` and the ten other `.agents/skills/*` links are identical on both sides. They
are not listed as differences. `.agents/rules` links the whole `.claude/rules/` folder, so the
ported rule file needs no link of its own.
