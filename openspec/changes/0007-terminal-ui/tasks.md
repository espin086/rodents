# 0007: Tasks

One pull request (`.claude/rules/one-pr-per-spec.md`). Each task is named by the test that
proves it.

- [x] **1. Extra and command.** `tui` extra (`textual>=8.2`), in `all`; `<cli> tui [--light]`.
      Test: `tests/test_cli.py::test_tui_without_extra_exits_3_with_install_line`,
      `::test_tui_builds_the_app_in_the_chosen_theme_and_runs_it`,
      `tests/test_packaging.py::test_extras_are_api_mcp_tui_all`.
- [x] **2. Standard colors.** `tui/theme.py` with `house-dark` and `house-light`.
      Test: `tests/tui/test_theme.py::test_every_role_is_set`,
      `::test_there_is_one_dark_and_one_light_theme_with_the_same_variables`,
      `::test_text_roles_are_readable_on_every_layer`.
- [x] **3. Stylesheet.** `tui/app.tcss`, theme variables only, shipped in the wheel.
      Test: `tests/tui/test_theme.py::test_the_stylesheet_names_no_color_of_its_own`,
      `::test_the_app_code_names_no_color_of_its_own`,
      `::test_the_app_registers_both_themes_and_no_inline_css`,
      `tests/test_packaging.py` (the wheel carries `tui/app.tcss`).
- [x] **4. The app.** `tui/app.py`: form over `greet`, worker, error state, clear, theme
      switch, help modal.
      Test: every test in `tests/tui/test_app.py`.
- [x] **5. Architecture.** The adapter joins `ADAPTER_FILES`; `core/` may not import it.
      Test: `tests/architecture/test_adapters.py`, `tests/architecture/test_layering.py`.
- [x] **6. Telemetry.** `tui.greet` span; `tui.action` allowlisted.
      Test: `tests/tui/test_app.py::test_a_greeting_is_one_tui_span_without_the_name`.
- [x] **7. Docs.** `docs/TUI.md`, README row and extras text, `docs/OBSERVABILITY.md`,
      `QUICKSTART.md` stage 2, the banner, `AGENTS.md`, `.claude/rules/layering.md`, `CHANGELOG.md`.
      Test: `tests/test_docs.py`, `tests/test_readme.py`, `tests/test_check_md_links.py`.
