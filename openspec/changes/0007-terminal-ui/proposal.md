---
change: 0007-terminal-ui
milestone: template v0.3.0
depends_on: [0005-one-template-every-surface]
status: implemented
issue: https://github.com/espin086/rodents/issues/48
---

# 0007: A terminal UI with standard colors

Closes #48. The maintainer asked for this change and its implementation in one session, so the
plan and the code land in one pull request (`.claude/rules/one-pr-per-spec.md`). This is an
exception to the plan-first sequence in `CONTRIBUTING.md`, stated here so a reviewer can refuse it.

## Outcome

A project made from this template has a full-screen terminal app on day one:

```
uv run <cli> tui            # opens the app in the dark theme
uv run <cli> tui --light    # opens it in the light theme
```

The app calls the public API, like the other adapters. Its colors come from one module and its
layout from one stylesheet, so every project from the template looks related and a rebrand is a
change to one file.

## Why

The template ships a CLI, an HTTP API and an MCP server. None of them is a screen a person can
sit in front of. A project that wants one starts from an empty file: it picks its own colors and
keys, puts logic in widgets, and ships screens with no tests. Two projects from the same
template then look unrelated, and text contrast is whatever the author's terminal happened to
show.

## What changes

- **Adapter.** `src/<pkg>/tui/app.py` with `build_app()`, built on Textual, installed by a new
  `tui` extra. `all` includes it. `<cli> tui` runs it; without the extra the command exits 3
  with the install line.
- **Standard colors.** `src/<pkg>/tui/theme.py` defines `house-dark` and `house-light` with the
  same roles. Tests hold every text role to a 4.5 to 1 contrast ratio on every layer.
- **Look and feel.** `src/<pkg>/tui/app.tcss` holds layout and uses theme variables only.
- **Architecture tests.** The adapter joins `ADAPTER_FILES`; `core/` may not import `textual`
  or `<pkg>.tui`.
- **Telemetry.** One `tui.<action>` span per action; `tui.action` joins the attribute allowlist.
- **Docs.** `docs/TUI.md` (practices, colors, look and feel), a README row, the layering rule.

## Non-goals

- No dashboard, table or chart widgets. The example is one form over `greet`.
- No snapshot tests and no new test plugin. Pilot tests under `asyncio.run` cover behavior.
- No saved user preference for the theme. `--light` picks it at start; Ctrl+T switches it.
- No `textual serve` (browser) target and no `textual-dev` dependency.

## Risks

| Risk | Answer |
|---|---|
| Textual changes its theme or test API | The extra pins `textual>=8.2`; `uv.lock` pins the exact version; the pilot tests fail on a break |
| The adapter grows logic | It is under the same statement, loop and arithmetic limits as the other adapters |
| A rebrand ships unreadable text | The contrast test runs on every text role, layer and theme |
| Headless tests are flaky | Each test waits for workers to finish before it asserts |

## Rollback

Delete `src/<pkg>/tui/`, `tests/tui/`, `docs/TUI.md`, the `tui` command and the `tui` extra,
then relock. No other surface depends on it.
