---
change: 0003-settings-and-doctor
milestone: template v0.2.0
depends_on: [0000-template-foundation, 0002-review-workflow]
status: proposed
issue: https://github.com/AI-Solutions-Lab-LLC/rodents/issues/10
---

# 0003 — Settings registry, doctor and secrets checks

Planning-only. This change must merge before any of its tasks is implemented
(`CONTRIBUTING.md`). Refs #10.

## Outcome

A repo made from this template diagnoses itself, and every failing line says how to fix it:

```
<cli> init                          # walks every declared setting; secrets typed without echo
<cli> doctor                        # runtime, configuration, settings, secrets, storage, providers
<cli> doctor --offline --format json
<cli> doctor --fix                  # safe repairs only (file modes, migrations); never a secret
<cli> doctor --strict               # warnings fail too — the CI and container health mode
<cli> secrets check                 # every required secret by NAME: present | missing → fix
<cli> secrets set <key>             # no-echo prompt; value never on argv, disk (cloud) or a log
<cli> config show                   # masked; `config set <key> <value>` for non-secrets
```

`doctor` exits `0` when the install works, `1` when a check fails. The container's
`HEALTHCHECK` and `deploy check` (0004) run these same checks, so there is one definition of
"this install works". Every setting is declared once in `settings.py`; `init`, `doctor`,
`config` and the secrets commands are derived from that declaration.

## Why

an earlier project proved this shape (`src/<pkg>/settings.py`, `src/<pkg>/doctor.py`,
`tests/cli/test_settings.py`, `tests/cli/test_doctor.py`): one declaration per setting, a
check registry where a failing result without a fix hint is a `ValueError`, an architecture
test that fails the build on an undeclared `os.environ` read, and a test that every setting
and provider has a doctor check. Every new AISL repo re-derives it by hand, and the template
today ships only `hello`. JJ's requirement (issue #10): the CLI must find every missing secret
locally and in the cloud, and a `doctor` command must check everything about the CLI once it
is deployed. 0004 adds the cloud checks; this change is the registry they plug into.

Context-lake pages relied on:

- `context-lake/openspec/project.md` — ADR seed **ADR-L-013** (settings declared once,
  `<PREFIX>_` env vars, config file at `0600`, `init`/`doctor` derived from the declaration)
  and **ADR-L-016** (redaction at the formatter).
- `context-lake/docs/proposals/python-cli-template/hosting-and-automation.md` — "Local, AISL,
  personal, and production secrets" (never commit, prompt, log or cache a value).
- `context-lake/context/30-adr/local/ADR-L-013-settings-and-doctor.md` (lake change 0010,
  `proposed`) records the decision; the submodule pin carries it.

Prior art lifted: an earlier private project changes `0001-foundation-data-and-cli`
(settings, doctor), `0005-docker-distribution` (`deploy check`, health = doctor),
`0014-onboarding-defaults` (one essential setting; the rest `advanced`).

## What changes

- **Capability `settings-registry`**: `src/<pkg>/settings.py` with `Setting` (key, env,
  description, type, default, required, secret, obtain, affects, advanced, choices,
  validate_live) and `declare()`. Resolution order flag → env → config file → default, in
  `config.py`. `ENV_PREFIX` derived from the package name by `scripts/rename.py`. An
  architecture test scans `src/` and fails on any `os.environ` read outside
  `settings.py`/`config.py`/`cli/main.py`.
- **Capability `doctor`**: `src/<pkg>/doctor.py` with `Check`, `CheckResult`, `CheckReport`,
  `declare_check()`, `run_checks()` and `exit_code()`; `<cli> doctor` with `--offline`,
  `--fix`, `--strict`, `--only`, `--format table|json|csv`. Built-in checks: python-version,
  version, newer-release, installer, config-file, `setting:<key>` per setting,
  `setting-live:<key>` per live validator, `secret:<key>` per secret, disk-space, extras.
  Storage and provider checks register themselves when a project adds those layers.
- **Capability `secrets`**: a `SecretsBackend` protocol (`file` adapter here; `gcp` and
  `aws` adapters in 0004) with one conformance suite; `<cli> secrets check|set|list`;
  masking rule (`key`/`token`/`secret`/`password` in the name) and redaction at the
  formatter; config file created at mode `0600`, repaired by `doctor --fix`.
- **Harness**: `.claude/rules/settings-and-doctor.md` (path-scoped to `src/**`, `tests/**`);
  review checklist rows for undeclared settings and secret exposure.
- **Docs**: `README.md` command table; `docs/HOSTING-PROFILES.md` "secrets by execution
  location" now names the commands.

## Non-goals

- Cloud checks, cloud secret backends and deployment commands (change 0004).
- A storage port or providers; the registry only reserves the `storage`/`providers` check
  categories and the `affects` field they use.
- A web settings page (belongs to a project's API change, as in an earlier project, change 0004).
- Rotating or deleting secrets. `doctor --fix` never creates, changes or deletes a secret.

## Risks

- Scope creep toward a full an earlier project port. Mitigation: the tasks list is the boundary; each task
  is under two hours and names its test.
- The `hello` example command disappears from tests that reference it. Mitigation: A1 keeps
  `hello` until `init`/`doctor` land, then D1 removes it with its tests in one commit.
- Startup budget (0000 `harness` spec: `CLAUDE.md` + rules under 150 lines). Mitigation:
  the new rule is 18 lines; the budget after this PR is measured in the PR body.
