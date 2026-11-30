# 0008: Tasks

One pull request (`.claude/rules/one-pr-per-spec.md`). Each task is named by the test that
proves it.

- [x] **1. Template.** Copy `espin086/project-template`, rename the package, drop the spent
      rename script, point `template-sync.yml` back at the template, pin `secret-scan.yml`.
      Test: `tests/architecture/test_deployment_files.py`, `tests/test_packaging.py`,
      `tests/test_repo_files.py`, `tests/test_hooks.py`, `tests/test_pr_gates.py`.
- [x] **2. Core.** `core/config.py`, `core/schedule.py`, `core/moves.py`.
      Test: `tests/core/test_config.py`, `tests/core/test_schedule.py`, `tests/core/test_moves.py`.
- [x] **3. Drivers.** `data/desktop.py`, `data/adapters/pyautogui_desktop.py`,
      `data/adapters/keyboard_hotkey.py`.
      Test: `tests/data/test_drivers.py`,
      `tests/architecture/test_layering.py::test_only_drivers_import_the_desktop_libraries`.
- [x] **4. Engine and public API.** `engine.py`, `service.py`, the package root.
      Test: `tests/test_engine.py`, `tests/test_public_api.py`.
- [x] **5. Command line.** `rodents run`, `foreground.py`, old flag names.
      Test: `tests/test_cli.py`, `tests/test_foreground.py`.
- [x] **6. Terminal UI.** Status card, settings form, notice card, keys, help.
      Test: every test in `tests/tui/test_app.py`; `tests/tui/test_theme.py` unchanged.
- [x] **7. No HTTP, no MCP.** Remove `rest/`, `mcp_server/`, the `serve` and `mcp` commands,
      the `api` and `mcp` extras and `docs/MCP.md`.
      Test: `tests/test_packaging.py::test_extras_are_otel_tui_all`,
      `tests/architecture/test_adapters.py` (two adapter files).
- [x] **8. Architecture.** Exemptions for the data types; `core/` may not import the engine,
      threads or the drivers.
      Test: `tests/architecture/test_adapters.py`, `tests/architecture/test_layering.py`.
- [x] **9. Docs.** README, QUICKSTART, `docs/TUI.md`, screenshots, CHANGELOG 0.1.0.
      Test: `tests/test_readme.py`, `tests/test_docs.py`, `scripts/check_md_links.py`.
- [ ] **10. Issue.** Open the GitHub issue this change closes and put its link in
      `proposal.md` before the pull request. Not done: no pull request was asked for yet.
- [ ] **11. On a real desktop.** Run `rodents tui` on macOS and on Windows and watch the
      pointer move. Not done: the work was verified against a fake desktop, on a machine
      with no display.
