# 0004 — Tasks

Implementation starts only after this planning PR merges and after 0003's waves A–C are on
`main`. One coherent commit per task; 1–3 tasks per PR; each task under two hours and named
by the test that proves it. No task creates a cloud resource in CI; the bounded smoke
environment in Wave D is created by a human from their terminal and recorded in the PR.

## Wave A — target model and the no-pinning rule

- [ ] **A1. Cloud settings** — declare `cloud_target`, `gcp_project`, `aws_account_id`,
      `cloud_region`, `cloud_env`, `secrets_backend`, `iac_state_bucket`; all advanced, none
      with a default; missing → exit 3 with the `config set` fix before any vendor call. Also
      declare `GOOGLE_APPLICATION_CREDENTIALS` and `AWS_ACCESS_KEY_ID` as `standard=True`
      settings read only to refuse a long-lived key identity.
      Test: `tests/cli/test_cloud_settings.py::test_cloud_commands_exit_3_naming_the_missing_setting`,
      `::test_no_cloud_setting_has_a_default`,
      `tests/cli/test_deploy_cloud.py::test_refuses_long_lived_key_identity`.
- [ ] **A2. Architecture: nothing is pinned to an owner's project** — a scan of `src/`,
      `deploy/`, `templates/`, `tests/`, `docs/`, `.github/` for GCP project-id shapes,
      12-digit AWS account ids, `*.iam.gserviceaccount.com`, `arn:aws:iam::` with an account,
      `gs://`/`s3://` bucket names and registry hosts outside a `vars.`/`${{` reference.
      Test: `tests/architecture/test_cloud_target.py::test_no_project_account_or_bucket_literal_anywhere`,
      `::test_ambient_vendor_env_is_not_read`.
- [ ] **A3. `CloudTarget` port + conformance suite** — `whoami`, `secrets`, `iac_backend`,
      `service_url`, `health`, `budget`; fake adapter for tests; the suite is what `gcp` and
      `aws` must pass.
      Test: `tests/cloud/test_conformance.py` (parametrized over registered targets),
      `tests/architecture/test_layering.py::test_vendor_sdk_and_cli_only_inside_cloud_adapters`.

## Wave B — secrets in the cloud

- [ ] **B1. `gcp` secrets backend** — `gcloud secrets versions add <name> --data-file=-` with
      the value on stdin; `names()` from `gcloud secrets list`; runtime read through the SDK
      in the `[gcp]` extra; explicit `--project` from settings, never ambient.
      Test: `tests/secrets/test_conformance.py[gcp]` with a recorded fake `gcloud`,
      `tests/secrets/test_gcp.py::test_value_never_in_argv_or_env`.
- [ ] **B2. `aws` secrets backend** — `aws secretsmanager put-secret-value --secret-id <name>
      --secret-string file:///dev/stdin` (create on first set); `names()` from
      `list-secrets`; runtime read through `boto3` in the `[aws]` extra; explicit `--region`.
      Test: `tests/secrets/test_conformance.py[aws]` with a recorded fake `aws`,
      `tests/secrets/test_aws.py::test_value_never_in_argv_or_env`.
- [ ] **B3. Cloud mode refuses secrets on disk** — with `secrets_backend != file`, a
      `secret=True` key in the config file fails `secret:<key>` with the remove-and-re-enter
      fix; `secrets check` reports vendor-store presence by name.
      Test: `tests/cli/test_secrets.py::test_cloud_mode_flags_a_secret_in_the_local_file`,
      `::test_check_in_cloud_mode_names_missing_store_entries`.

## Wave C — doctor --cloud and the deploy commands

- [ ] **C1. `doctor --cloud` checks** — `cloud:target`, `cloud:identity`, `cloud:project`,
      `cloud:iac-binary`, `cloud:iac-state`, `cloud:iac-drift`, `cloud:iam`, `cloud:image`,
      `cloud:service`, `cloud:budget`; all network, five-second bound, each with a fix.
      Test: `tests/cli/test_doctor_cloud.py::test_names_every_missing_secret_and_its_fix`,
      `::test_reports_identity_project_state_and_binary_versions`,
      `::test_offline_skips_every_cloud_check`, `::test_prints_no_value`,
      `::test_iam_names_extra_or_missing_binding`,
      `::test_service_200_without_token_fails_with_ingress_fix`,
      `::test_hanging_vendor_call_warns_after_bound`.
- [ ] **C2. Terraform modules** — `deploy/terraform/gcp/` and `deploy/terraform/aws/` with the
      same variables (`app`, `env`, `region`, `image_digest`, `secret_names`) and outputs
      (`service_url`, `job_names`, `secret_names`, `state_bucket`); pinned versions and lock
      files; `prevent_destroy` on data; labels/tags; budgets; least-privilege identities;
      CI job `terraform fmt -check` + `validate` with no credentials.
      Test: `tests/architecture/test_terraform.py::test_both_targets_declare_the_same_variables_and_outputs`,
      `::test_data_resources_carry_prevent_destroy`, `::test_no_sensitive_variable_has_a_default`,
      `::test_ci_never_applies`,
      `::test_ingress_is_authenticated_images_by_digest_and_public_ingress_has_no_default`,
      `::test_budget_alerts_scale_bounds_and_labels`.
- [ ] **C3. `deploy cloud plan|apply`** — saved plan per env, drift check, preflight with
      `doctor --cloud`, refuse local state, refuse a stale plan, confirm or `--yes`, argv
      lists only, scrubbed subprocess env, outputs printed for the CLI to read.
      Test: `tests/cli/test_deploy_cloud.py::test_apply_refuses_without_a_fresh_plan`,
      `::test_apply_refuses_when_preflight_fails`, `::test_local_state_is_refused`,
      `::test_no_secret_in_argv_env_or_planfile_summary`.
- [ ] **C4. `deploy cloud test|destroy`** — `test`: health, unauthenticated call rejected,
      bounded authenticated read, results per step, never mutates; `destroy`: compute, IAM,
      schedules and secret containers by default; data only with `--include-data`, a typed
      confirmation and a verified export on record.
      Test: `tests/cli/test_deploy_cloud.py::test_test_never_mutates`,
      `::test_destroy_excludes_data_without_include_data_and_typed_confirmation`.
- [ ] **C5. Container path** — `deploy check|env|compose` (an earlier project, change 0005): doctor's checks plus
      image, mount, bind, token; generated compose references secrets by name only; a
      non-loopback bind with no token is an error.
      Test: `tests/cli/test_deploy.py::test_compose_references_secrets_by_name_only`,
      `::test_exposed_bind_without_token_is_an_error`, `::test_check_runs_doctor_plus_deployment_checks`.

## Wave D — CI deploy, harness, proof

- [ ] **D1. Parametrize the CI digest deploy** — `templates/github/cloud-run.yml` takes region
      and registry host from `vars.`; add `templates/github/aws-deploy.yml` (OIDC role,
      digest-only, `environment: production`, `CLOUD_DEPLOY_ENABLED` gate); both only roll a
      revision to an already-applied service; actionlint clean.
      Test: `tests/test_templates.py::test_deploy_workflows_use_oidc_and_digests_only`,
      `::test_deploy_workflows_have_no_region_or_project_literal`.
- [ ] **D2. Harness** — `settings.json` denies `terraform apply|destroy`, `gcloud run deploy`,
      `aws apprunner|ecs … (create|update|delete)` from agent Bash; rule and checklist rows
      (this PR); `docs/CLOUD-DEPLOYMENT.md` runbook including manual secret rotation.
      Test: `tests/test_hooks.py::test_settings_deny_cloud_mutations`; `bash scripts/check-agent-links.sh`.
- [ ] **D3. Bounded smoke on each target** — a human runs `deploy cloud plan|apply|test|destroy`
      against a throwaway `smoke` env on GCP and on AWS from their own terminal, records
      outputs (names, not values) in the PR, and confirms the budget alert exists and the
      service rejected an unauthenticated call. Not run in CI.
      Test: `tests/network/test_cloud_smoke.py` (`@pytest.mark.network`, `--target` option),
      recorded in the PR body as the acceptance evidence.
