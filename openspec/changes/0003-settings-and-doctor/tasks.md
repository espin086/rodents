# 0003 — Tasks

Implementation starts only after this planning PR merges (`CONTRIBUTING.md`). One coherent
commit per task; 1–3 tasks per PR; each task under two hours and named by the test that proves it.

## Wave A — settings registry

- [ ] **A1. `settings.py` + `config.py`** — `Setting`, `declare()`, `all_settings()`,
      `get_setting()`, resolution flag → env → file → default, `ENV_PREFIX` from the package
      name, `display_value()` masking. Keep `hello`.
      Test: `tests/test_settings.py::test_declaration_shape`, `::test_resolution_order`,
      `::test_secret_name_rule_and_masking`, `::test_declare_rejects_duplicates`,
      `::test_coercion_error_exits_3_naming_the_setting_and_fix`.
- [ ] **A2. Architecture: no undeclared env reads** — AST scan of `src/` for
      `os.environ[...]`, `os.environ.get(...)`, `os.getenv(...)`; every literal must be a
      declared env name and every reader must be in the allowed set.
      Test: `tests/architecture/test_settings.py::test_every_env_var_read_is_a_declared_setting`,
      `::test_no_module_touches_os_environ_outside_the_resolution_chain`,
      `::test_every_declared_env_var_starts_with_the_prefix`.
- [ ] **A3. `config set|show` and `init`** — `init` walks non-advanced settings, no-echo for
      secrets, writes the file at `0600`; `config show` masks and `--source` names where each
      value came from; `config set` refuses a secret value on argv with exit 2 and points at
      `secrets set`.
      Test: `tests/cli/test_init.py::test_init_writes_0600_and_never_echoes`,
      `::test_init_prompts_only_non_advanced`, `tests/cli/test_config.py::test_show_masks_secrets`,
      `::test_show_source_names_env_over_file`, `::test_set_refuses_secret_on_argv`,
      `tests/cli/test_settings_consumers.py::test_new_setting_reaches_init_doctor_config`
      (declares a setting in a fixture registry and asserts all four consumers see it).

## Wave B — doctor

- [ ] **B1. Check registry** — `doctor.py` with `Check`, `CheckResult` (fail requires a hint),
      `CheckReport`, `declare_check()`, `run_checks(offline, fix, only)`, `exit_code(strict)`,
      fixed category order.
      Test: `tests/test_doctor.py::test_failure_lines_always_carry_a_next_step`,
      `::test_categories_report_in_fixed_order`, `::test_declare_rejects_duplicates`.
- [ ] **B2. Built-in checks** — python-version, version, newer-release (network),
      installer (pip/pipx/uv/container detected, not assumed), config-file (exists, parses,
      mode `0600`, `fix` = chmod), `setting:<key>` for every setting, `setting-live:<key>`
      for every live validator, disk-space, extras.
      Test: `tests/test_doctor.py::test_every_setting_has_a_check`,
      `::test_installer_is_detected_not_assumed`, `::test_offline_skips_rather_than_fails`.
- [ ] **B3. `<cli> doctor` command** — `--offline`, `--fix`, `--strict`, `--only`,
      `--format table|json|csv`; grouped TTY rendering with glyphs and `→ fix` lines; JSON is
      one document; exit code contract.
      Test: `tests/cli/test_doctor.py::test_tty_rendering_groups_by_category`,
      `::test_json_is_one_parseable_document`, `::test_exit_code_contract`,
      `::test_warnings_do_not_change_exit_code_without_strict`.
- [ ] **B4. Safe repair** — `--fix` repairs file mode and, when a project registers storage,
      pending migrations; asserts no check has `touches_secret`; the secret bytes in the file
      are identical before and after.
      Test: `tests/cli/test_doctor.py::test_fix_repairs_permissions_but_never_secrets`.

## Wave C — secrets

- [ ] **C1. `SecretsBackend` port + file adapter + conformance suite** — `get`, `set`,
      `names`; the file adapter is the `0600` config file; the suite is parametrized so 0004's
      `gcp`/`aws` adapters are one new file each.
      Test: `tests/secrets/test_conformance.py` (parametrized over registered backends),
      `tests/architecture/test_layering.py::test_secret_backends_only_in_secrets_adapters`.
- [ ] **C2. `secrets check|set|list`** — `check` lists every `secret=True` setting by name as
      `present` / `missing → run: <cli> secrets set <key>` and exits 1 on a missing required
      one; `set` prompts without echo or reads stdin, refuses argv values; `list` prints names
      only. `doctor` registers `secret:<key>` from the same function.
      Test: `tests/cli/test_secrets.py::test_check_names_every_missing_secret_with_its_fix`,
      `::test_set_refuses_value_on_argv`, `::test_set_reads_stdin_without_echo`,
      `::test_list_shows_names_only`,
      `::test_non_file_backend_flags_a_secret_in_the_local_file` (uses the fake non-file
      backend from C1's conformance suite, so 0003 completes without 0004).
- [ ] **C3. Redaction** — formatter-level redaction of secret-named keys and credentials in
      URLs; sentinel value never appears in `doctor`, `config show`, `secrets *`, logs, in any
      format.
      Test: `tests/test_redaction.py::test_sentinel_never_appears_in_any_output`.

## Wave D — harness, container, docs

- [ ] **D1. Remove `hello`, wire health** — delete the example command and its tests;
      Dockerfile `HEALTHCHECK` runs `doctor --offline --strict --only runtime,configuration,secrets`;
      `make docker` smoke also runs `doctor --offline`.
      Test: `tests/architecture/test_deployment_files.py::test_health_is_doctor_not_a_second_notion`,
      `tests/test_cli.py::test_doctor_in_container_reports_the_same_lines`.
- [ ] **D2. Rule and checklist** — `.claude/rules/settings-and-doctor.md` (this PR),
      `references/checklist.md` rows, README command table, CHANGELOG line, `rename.py`
      rewrites `ENV_PREFIX`.
      Test: `tests/test_rename.py::test_rename_rewrites_env_prefix`; `bash scripts/check-agent-links.sh`.
