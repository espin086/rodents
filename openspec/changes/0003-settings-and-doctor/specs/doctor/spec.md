# doctor — spec delta (0003)

## ADDED Requirements

### Requirement: Checks are declared, like settings

Every diagnostic SHALL be a declared `Check` (name, category, `run`, optional idempotent
`fix`, `network` flag) in a registry, and a failing result SHALL carry the exact next step.

#### Scenario: Every line is actionable
- **WHEN** a check constructs a `CheckResult` with status `fail` and no `fix_hint`
- **THEN** construction SHALL raise `ValueError`, so a complaint without a fix cannot ship

#### Scenario: What 0003 checks
- **WHEN** `<cli> doctor` runs
- **THEN** it SHALL report at least `python-version`, `version`, `newer-release`,
  `installer`, `config-file`, `disk-space`, `extras`, one `setting:<key>` per declared
  setting, one `setting-live:<key>` per live validator and one `secret:<key>` per
  `secret=True` setting
- **AND** a test SHALL fail when a declared setting or a registered provider has no check

#### Scenario: Installer is detected, not assumed
- **WHEN** the tool was installed with pip, pipx, uv, or runs in the container image
- **THEN** `installer` SHALL name which, and any upgrade hint SHALL use that installer's
  command

### Requirement: Output, exit code and modes

`<cli> doctor` SHALL support `--format table|json|csv`, `--offline`, `--fix`, `--strict`
and `--only <categories|names>`, and SHALL exit `0` when the install works.

#### Scenario: Output
- **WHEN** `--format table` renders on a TTY
- **THEN** checks SHALL be grouped by category in the fixed order runtime, configuration,
  settings, secrets, storage, providers, deployment, cloud, one glyph line per check, a
  `→ <fix>` line under every warn or fail, and a one-line summary
- **AND WHEN** `--format json` is requested
- **THEN** stdout SHALL be exactly one JSON document with `checks`, `summary` and `exit_code`

#### Scenario: Exit code
- **WHEN** any check fails
- **THEN** the exit code SHALL be `1`
- **AND WHEN** only warnings remain
- **THEN** the exit code SHALL be `0` without `--strict` and `1` with it

#### Scenario: Offline
- **WHEN** `--offline` is given
- **THEN** every `network=True` check SHALL report `skip` with the reason and SHALL NOT be
  attempted
- **AND** a network check without `--offline` SHALL time out at five seconds and report
  `warn`, never hang

#### Scenario: Safe automatic repair
- **WHEN** `--fix` is given
- **THEN** only checks with a registered `fix` SHALL be repaired, each idempotent, each
  reporting what it did and re-run afterwards
- **AND** no fix SHALL create, change, delete or move a secret; a test asserts every check's
  `touches_secret` is false and that the config file's secret bytes are unchanged

#### Scenario: Secrets never appear
- **WHEN** a sentinel secret value is configured and `doctor` renders in any format
- **THEN** neither the value nor its last four characters SHALL appear on stdout or stderr;
  a secret setting SHALL read `present` or `missing`

### Requirement: One implementation of health

The container health check and any project health endpoint SHALL run doctor's checks rather
than a separate notion of health.

#### Scenario: Health is doctor
- **WHEN** the image's `HEALTHCHECK` runs
- **THEN** it SHALL invoke `<cli> doctor --offline --strict --only runtime,configuration,secrets`
- **AND** `tests/architecture/test_deployment_files.py` SHALL fail if the Dockerfile
  declares a different health command

#### Scenario: Doctor in the container
- **WHEN** `docker run <image> doctor` runs
- **THEN** it SHALL diagnose the container's own install — non-root user, resolved settings,
  writable data directory when one is declared — with the same actionable lines as a local
  install
