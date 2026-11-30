# 0005: Tasks

Implementation starts only after this planning PR merges (`CONTRIBUTING.md`). One coherent
commit per task, each under two hours and named by the test that proves it. Per
`.claude/rules/one-pr-per-spec.md` the work lands as one implementation pull request unless
the maintainer asks for a stack; waves A and B are the natural first cut if so.

Tasks marked **(maintainer)** need access or a decision an agent does not have.

## Wave A: one template (#30)

- [x] **A1. Reconciliation table.** Diff this repo against `espin086/template-python-cli` on
      fresh clones. Commit `unification.md` here: every differing or one-sided file, the side
      that wins, the reason. No file is ported in this task.
      Test: `tests/test_unification_table.py::test_every_listed_file_exists_on_the_winning_side`.
- [x] **A2. Port the issue-link gate.** `.claude/hooks/pr-issue-link.sh`,
      `.claude/rules/pr-issue-link.md` and its `.agents/rules` link, `.codex/hooks.json`,
      gate 5 in `.github/scripts/check_pr_gates.py`, the hook wiring in `.claude/settings.json`.
      Test: `tests/test_hooks.py::test_pr_create_without_closing_keyword_is_denied`,
      `::test_pr_create_with_body_file_closing_keyword_passes`,
      `tests/test_pr_gates.py::test_gate5_fails_without_closing_issue`,
      `::test_gate5_exempts_dependabot`, `::test_gate5_passes_for_plan_sub_issue`.
- [x] **A3. Reconcile the remaining files** per `unification.md` (review workflow without a
      key, bot exemptions, docs). One commit per behavior ported.
      Test: the existing suite plus each ported behavior's test from the personal copy.
- [ ] **A4. Repoint downstream syncs (maintainer for the capstone repo).** Set
      `source_repo_path: espin086/rodents` in `refinery` and
      `econometrics`, add the read token secret the private source needs, run each sync once.
      Each is its own pull request in that repository, closing its own issue.
      Check: one successful `template-sync` run per repository, linked in #30.
- [x] **A5. Archive the personal copy.** Done on 2026-11-28 at the maintainer's request, ahead
      of A2 to A4: its open issue moved here as #38, its description points here, the template
      flag is off, and it is archived. Its files stay readable for A1 to A3, and downstream
      syncs that still name it receive nothing new until A4 repoints them.
      Check: `gh api repos/espin086/template-python-cli --jq .archived` prints `true`.

- [x] **A6. Names follow the move (maintainer re-adds secrets).** Replace the organization's
      name, URLs and image namespace with `espin086` in `pyproject.toml`, `README.md`,
      `docs/`, `site/`, `Makefile`, `compose.yaml`, `Dockerfile` labels, workflows and
      `scripts/rename.py` defaults. Re-add the repository secrets listed in design D9.
      Test: `tests/test_hooks.py::test_no_organization_names_outside_change_history`.

## Wave B: the lake folder

- [x] **B1. Remove the submodule.** Delete `.gitmodules` and the gitlink, add a zero-byte
      `context-lake/.gitkeep`, drop `.gitmodules` from `.templatesyncignore`.
      Test: `tests/test_context_lake_folder.py::test_no_gitmodules_and_no_gitlink`,
      `::test_only_gitkeep_is_tracked_and_it_is_empty`.
- [x] **B2. Guard hook.** Local pre-commit hook `no-lake-gitlink` with the fix in its message.
      Test: `tests/test_context_lake_folder.py::test_gitlink_at_lake_path_fails_the_hook`
      (builds a throwaway repository in `tmp_path`).
- [x] **B3. Harness wording and hooks.** `AGENTS.md`, `context-lake-first.md`, the `lake`
      skill, `lake-lookup.sh`, `session-context.sh`, the four agents, `review-pr`,
      `claude-review.yml`, `openspec/config.yaml`, `docs/CONTEXT-LAKE.md`, `SECURITY.md`,
      `README.md`: an empty folder is normal; no submodule commands.
      Test: `tests/test_hooks.py::test_lake_lookup_is_silent_when_folder_is_empty`,
      `::test_session_context_reports_an_empty_lake_once`,
      `::test_no_submodule_instructions_remain`.
- [x] **B4. Never ships.** Keep the sdist exclude and `.dockerignore` entry; prove it.
      Test: `tests/test_packaging.py::test_lake_files_are_not_in_wheel_or_sdist`.
- [x] **B5. Supersede 0001 and write `docs/MIGRATING.md`.** Mark
      `0001-connect-context-lake` superseded by this change. Document the commands a
      downstream repository runs to drop its submodule and keep an empty folder.
      Test: `openspec validate --all`.

## Wave C: packaging

- [x] **C1. Metadata.** SPDX `license`, `license-files`, no license classifier, hatchling
      floor, `[dependency-groups] dev`, extras `api`, `mcp`, `all`.
      Test: `tests/test_packaging.py::test_license_expression_and_files`,
      `::test_dev_tools_are_a_dependency_group_not_an_extra`, `::test_extras_are_api_mcp_all`.
- [x] **C2. Lock and commands.** Commit `uv.lock`. `make install` uses
      `uv sync --locked --all-extras`, `make build` uses `uv build`, `make audit` audits the
      exported lock. CI runs `uv lock --check` and installs from the lock.
      Test: `tests/architecture/test_deployment_files.py::test_makefile_and_ci_install_from_the_lock`;
      CI job `lock-check`.
- [x] **C3. Image from the lock.** Multi-stage Dockerfile: `uv sync --locked --no-dev
      --no-editable --all-extras` into a venv, copied to a non-root runtime stage.
      Test: `tests/architecture/test_deployment_files.py::test_dockerfile_uses_uv_sync_locked_and_no_pip`;
      `make docker` smoke for `--version`.
- [x] **C4. uv tool install smoke.** CI job builds the wheel, installs it with
      `uv tool install` in a clean home, runs `<cli> --version`.
      Test: CI job `install-smoke`; `tests/test_packaging.py::test_console_script_is_declared`.

## Wave D: public Python API

- [x] **D1. Root exports.** `__all__`, re-exports, docstrings, the snapshot test, the clean
      import test, a typed consumer script checked with `mypy --strict`.
      Test: `tests/test_public_api.py::test_all_matches_snapshot`,
      `::test_every_public_name_is_documented_and_typed`,
      `::test_import_has_no_side_effects_and_loads_no_adapter`,
      `::test_consumer_script_typechecks`.
- [x] **D2. CLI calls the root.** `cli/main.py` imports from the package root.
      Test: `tests/test_cli.py` (existing) and
      `tests/architecture/test_adapters.py::test_adapters_import_the_package_root`.

## Wave E: HTTP adapter

- [x] **E1. `rest/app.py`.** `create_app()`, `/healthz`, `/version`, `POST /hello`, error
      mapping.
      Test: `tests/rest/test_app.py::test_healthz_and_version`, `::test_hello_matches_library`,
      `::test_blank_name_is_422_without_traceback`, `::test_import_creates_no_app_or_socket`.
- [x] **E2. `<cli> serve`.** Flags `--host`, `--port`; loopback default; missing-extra exit 3.
      Test: `tests/test_cli.py::test_serve_defaults_to_loopback`,
      `::test_serve_without_api_extra_exits_3_with_install_line`.
- [x] **E3. Compose service.** `compose.yaml` gains an `api` service with an explicit
      `--host 0.0.0.0` and a port mapping.
      Test: `tests/architecture/test_deployment_files.py::test_compose_api_service_binds_explicitly`;
      manual `docker compose up api` and `curl /healthz`, recorded in the PR.

## Wave F: MCP adapter

- [x] **F1. `mcp_server/server.py`.** Read the SDK's current docs first and record the
      version floor. `build_server()`, one tool per public callable, error mapping.
      Test: `tests/mcp_server/test_server.py::test_tools_mirror_public_api`,
      `::test_greet_tool_matches_library`, `::test_blank_name_is_a_tool_error`.
- [x] **F2. `<cli> mcp`.** stdio transport, logs to stderr, missing-extra exit 3.
      Test: `tests/mcp_server/test_stdio.py::test_initialize_handshake_over_stdio`,
      `::test_stdout_carries_only_protocol_messages`,
      `tests/test_cli.py::test_mcp_without_extra_exits_3_with_install_line`.
- [x] **F3. Adapter architecture tests.** Core purity, thinness limit, parity with
      `ADAPTER_EXEMPTIONS`.
      Test: `tests/architecture/test_adapters.py::test_core_imports_no_adapter`,
      `::test_adapter_functions_hold_no_logic`,
      `::test_every_public_callable_is_on_every_surface_or_exempt`.
- [x] **F4. `docs/MCP.md`.** Client configuration for Claude Code and Codex with `uvx`.
      Test: `tests/test_docs.py::test_mcp_doc_names_the_real_console_script`.

## Wave G: Homebrew

- [x] **G1. Formula renderer.** `scripts/brew_formula.py`, pure render plus thin `__main__`.
      Test: `tests/test_brew_formula.py::test_render_matches_known_answer`,
      `::test_class_name_is_camel_case_of_the_distribution`,
      `::test_requirements_carry_hashes`.
- [x] **G2. `publish-brew` job.** After `publish-pypi`, only with `BREW_TAP` set and target
      public PyPI; opens a pull request on the tap.
      Test: `tests/test_release_script.py::test_brew_job_is_skipped_without_tap`,
      `::test_brew_job_opens_a_pull_request_and_never_pushes`.
- [ ] **G3. Tap and real-machine check (maintainer).** Create the tap repository. On macOS
      run `brew install --formula`, `brew test`, `brew audit` on a rendered formula for a
      published project. Record the output here. If the wheel install is blocked, switch to
      `resource` blocks (design D5) and update G1's fixture.
      Check: the three commands' output pasted under this task.
- [x] **G4. Docs.** `docs/RELEASING.md` gains the tap setup; `README.md` gains the install
      table.
      Test: `tests/test_docs.py::test_readme_lists_every_install_path`.

## Wave H: rename, harness, close-out

- [x] **H1. `scripts/rename.py`.** Extras, entry points, image, formula class, MCP server name.
      Test: `tests/test_rename.py::test_renamed_copy_passes_its_own_checks`,
      `::test_no_old_names_remain_outside_history`.
- [x] **H2. Harness text.** `AGENTS.md` first line and layering rule name the three adapters;
      `FORBIDDEN_IN_CORE` gains the adapter modules; startup budget measured.
      Test: `tests/test_hooks.py::test_startup_budget_under_150_lines`.
- [x] **H3. Changelog and version.** `[Unreleased]` lines for every user-visible change.
      Test: `tests/test_changelog_section.py` (existing).
- [ ] **H4. Settings follow-up.** If 0003 has merged, declare `serve` host and port and the
      MCP transport as settings; otherwise add this as a task to 0003 in a planning amendment.
      Test: named in whichever change carries it.
      Status: left open; change 0003 has not merged, so this needs a planning amendment to 0003.
