# 0006: Tasks

Implementation starts only after this planning PR merges (`CONTRIBUTING.md`). One coherent
commit per task, each under two hours and named by the test that proves it.

Tasks marked **(maintainer)** need access or a decision an agent does not have.
Waves A and D need no other change. Wave B needs 0005. Wave C needs 0003 and 0004.

## Wave A: repository standards

- [x] **A1. One formatter (maintainer confirms design D3).** Configure the chosen formatter,
      remove the other from pre-commit, CI, `AGENTS.md`, `CONTRIBUTING.md`, the pull request
      template and `.claude/rules`. Reformat in one commit with no other change and add its
      hash to `.git-blame-ignore-revs`.
      Test: `tests/test_hooks.py::test_one_formatter_named_everywhere`; CI format check.
- [x] **A2. Pre-commit set.** Add the hooks in design D4, pin each, move slow hooks to
      `pre-push`, add `make hooks`, run `pre-commit run --all-files` in CI.
      Test: `tests/test_hooks.py::test_hook_inventory_matches_design`,
      `::test_every_hook_is_pinned`, `::test_slow_hooks_run_at_push`.
- [x] **A3. CODEOWNERS, issue forms, pull request template.** Area lines, `plan` and
      `incident` forms, blank issues off, the new template line.
      Test: `tests/test_repo_files.py::test_codeowners_has_default_and_area_owners`,
      `::test_issue_forms_are_valid_and_complete`, `::test_pr_template_sections`.
- [x] **A4. Runbooks.** Index, template, `deploy`, `rollback`, `incident`, `rotate-secret`,
      `release`. `deploy`, `rollback` and `rotate-secret` are completed in wave C when the
      commands exist; until then they carry the local and container paths only.
      Test: `tests/test_docs.py::test_runbooks_have_required_sections`,
      `::test_runbook_commands_exist`.
- [x] **A5. QUICKSTART, local stages.** Stages create and run locally, with expected output.
      A CI job runs them in a renamed copy.
      Test: `tests/test_docs.py::test_quickstart_stages_and_proof_commands`; CI job `quickstart`.
- [x] **A6. CI and release hardening.** Explicit `permissions` in every workflow, pinned
      actions, one summary job as the required check, image scan, changelog format test.
      Test: `tests/architecture/test_deployment_files.py::test_workflows_declare_permissions_and_pin_actions`,
      `tests/test_changelog_section.py::test_unreleased_exists_and_versions_are_dated`.

## Wave B: observability (needs 0005)

- [x] **B1. `telemetry.py` and the `otel` extra.** `setup()`, `tracer()`, `meter()`, the
      attribute allowlist, the no-op path. Read the OpenTelemetry Python docs first and
      record the version floors.
      Test: `tests/test_telemetry.py::test_noop_without_endpoint_imports_no_sdk`,
      `::test_missing_extra_warns_once_and_continues`,
      `::test_unlisted_attribute_is_dropped`.
- [x] **B2. Spans on the three surfaces.** CLI command, HTTP request with `traceparent`
      continuation, MCP tool call; error status.
      Test: `tests/test_telemetry.py::test_cli_command_emits_one_span`,
      `tests/rest/test_tracing.py::test_request_span_continues_traceparent`,
      `tests/mcp_server/test_tracing.py::test_tool_call_emits_one_span`,
      `tests/test_telemetry.py::test_error_sets_status_and_records_once`.
- [x] **B3. Metrics and log correlation.** Counter and duration histogram per surface;
      `trace_id` and `span_id` on log records.
      Test: `tests/test_telemetry.py::test_duration_histogram_per_surface`,
      `::test_log_record_carries_active_trace_ids`.
- [x] **B4. Guard rails.** Core purity, redaction, startup budget.
      Test: `tests/architecture/test_layering.py::test_core_has_no_telemetry_imports`,
      `::test_only_telemetry_module_imports_opentelemetry`,
      `tests/test_telemetry.py::test_sentinel_secret_never_exported`,
      `::test_version_command_within_startup_budget`.
- [x] **B5. Local stack and docs.** Compose profile `observability`, `docs/OBSERVABILITY.md`,
      the "see a trace" stage of QUICKSTART.
      Test: `tests/architecture/test_deployment_files.py::test_compose_has_observability_profile`;
      a screenshot of the trace in Grafana in the pull request.
- [ ] **B6. Settings.** Declare the `OTEL_*` variables in the 0003 registry so `doctor`
      reports them. If 0003 has not merged, add this task to it in a planning amendment.
      Test: `tests/architecture/test_settings.py::test_every_env_var_read_is_a_declared_setting`.
      Not done in this change set: it needs change 0003 (the settings registry), which has not
      been built. The `OTEL_*` variables are documented in `docs/OBSERVABILITY.md` meanwhile.

## Wave C: deploy buttons (needs 0003 and 0004)

- [ ] **C1. Planning amendment to 0004.** Add `<cli> deploy cloud bootstrap` and the
      collector variable to 0004's specs in a separate planning pull request, merged first.
      Check: the amendment's merge commit is an ancestor of the wave C branch.
- [ ] **C2. Google Cloud walkthrough and button.** `docs/deploy/gcp.md` as a Cloud Shell
      tutorial. Take the button URL format from Google's current documentation.
      Test: `tests/test_docs.py::test_walkthroughs_use_only_cli_deploy_commands`,
      `tests/test_readme.py::test_deploy_buttons_present_with_honest_caption`.
- [ ] **C3. AWS bootstrap template, walkthrough and button.** The CloudFormation bootstrap
      stack, `docs/deploy/aws.md`, the release step that publishes the template when
      `AWS_BOOTSTRAP_BUCKET` is set. Take the Launch Stack URL format from AWS's current
      documentation, and re-check whether CloudShell can now open with a repository cloned.
      Test: `tests/test_bootstrap_template.py::test_only_state_bucket_and_bounded_role`,
      `::test_bucket_is_encrypted_versioned_and_private`,
      `tests/test_release_script.py::test_bootstrap_upload_skipped_without_bucket`.
- [ ] **C4. Collector in Terraform.** The optional collector for each target, off by default.
      Test: `tests/deploy/test_terraform_plan.py::test_collector_absent_by_default`,
      `::test_collector_present_when_enabled` (plan against a mock provider, no account).
- [ ] **C5. Infrastructure checks in CI.** `terraform fmt -check`, `validate`, `tflint`, a
      misconfiguration scan on changes under `deploy/`; a test that no workflow applies.
      Test: `tests/architecture/test_deployment_files.py::test_no_workflow_applies_infrastructure`;
      CI job `iac`.
- [ ] **C6. Use each button once (maintainer).** Follow each to a verified deployment in a
      throwaway project and account, then destroy. Paste the date and the `test` and
      `destroy` output under this task. Complete the deploy, rollback and rotate-secret
      runbooks and the last two QUICKSTART stages from what was run.
      Check: output pasted here for Google Cloud and for AWS.

## Wave D: README

- [x] **D1. Coverage publishing.** `scripts/coverage_badge.py` turns the coverage report into
      the badge JSON; a job on the default branch writes it to the `badges` branch.
      Test: `tests/test_coverage_badge.py::test_known_report_gives_known_percentage`,
      `::test_color_thresholds`.
- [x] **D2. Banner and README.** SVG banner for light and dark themes, the first-screen
      order, status badges, "Built with" logos, install commands, links to QUICKSTART,
      runbooks and CHANGELOG.
      Test: `tests/test_readme.py::test_first_screen_order`,
      `::test_every_workflow_badge_has_a_workflow`, `::test_no_static_status_claims`,
      `::test_built_with_logos_match_real_tooling`; two theme screenshots in the pull request.
- [x] **D3. Rename covers the README.** Banner text, badge URLs, button URLs, alt text.
      Test: `tests/test_rename.py::test_readme_badges_and_banner_follow_the_rename`.
- [x] **D4. Scorecard workflow.** Added now, badge shown only once the repository is public.
      Test: `tests/test_readme.py::test_scorecard_badge_only_with_workflow`.

## Wave E: publication (maintainer; last)

- [x] **E1. Scan and read-through.** Done 2026-11-29: `gitleaks` over full history and over
      the working tree found no leaks; the personal email and private repository names were
      replaced in tracked files. Old commits still carry the email and a hostname as commit
      metadata; the maintainer accepted that on 2026-11-28 (the same address is public in
      another repository's history).
      Original task: `gitleaks` over full history; search every tracked file,
      merged change folders included, for client names, private paths and private
      repositories. Rewrite or remove what is found. Stop on a key.
      Check: both outputs pasted in #32.
- [ ] **E2. Public, template flag, pin.** Set visibility, tick "Template repository", pin on
      the profile, add the template to the profile README's featured projects.
      Check: an anonymous request to the repository returns 200; the coverage, release and
      scorecard badges render.
