# settings-registry — spec delta (0003)

## ADDED Requirements

### Requirement: One declaration per setting

Every configurable value SHALL be declared exactly once in `settings.py` as a `Setting`
with key, env name, description, type, default, `required`, `secret`, `obtain`, `affects`,
`advanced` and optional `choices` and `validate_live`; `init`, `doctor`, `config` and
`secrets` SHALL be derived from those declarations.

#### Scenario: Declaration shape
- **WHEN** the registry is loaded
- **THEN** every setting SHALL have a non-empty key, env name and description, a type in
  `str|int|float|bool|path`, and booleans for `required`, `secret` and `advanced`
- **AND** declaring the same key or env name twice SHALL raise at import

#### Scenario: Four consumers, one source
- **WHEN** a setting is added to `settings.py`
- **THEN** `<cli> init` SHALL prompt for it (unless `advanced`), `<cli> doctor` SHALL report
  `setting:<key>`, `<cli> config show` SHALL list it, and `<cli> config set <key>` SHALL
  accept it, with no other file edited

#### Scenario: An undeclared environment variable fails the build
- **WHEN** any module under `src/` other than `settings.py`, `config.py` or `cli/main.py`
  reads `os.environ`, `os.environ.get` or `os.getenv`
- **THEN** `tests/architecture/test_settings.py` SHALL fail naming the file
- **AND WHEN** a read names an env var that no setting declares
- **THEN** the same test SHALL fail naming the variable

#### Scenario: Prefixed names
- **WHEN** a setting is declared without `standard=True`
- **THEN** its env name SHALL start with the package prefix (`PROJECT_TEMPLATE_` until
  `scripts/rename.py` rewrites it)
- **AND** a `standard=True` setting (an externally standardized name such as `OTEL_*`) SHALL
  keep its published spelling

### Requirement: Resolution and precedence

A value SHALL resolve as flag, then environment variable, then config file, then default,
and every command SHALL report the source it resolved from on request.

#### Scenario: Precedence
- **WHEN** a setting is present in the environment and in the config file with different
  values
- **THEN** the environment value SHALL win and `config show --source` SHALL say `env`

#### Scenario: Config file is private
- **WHEN** `<cli> init` or `<cli> config set` creates the config file
- **THEN** it SHALL be created at mode `0600` in the user config directory
- **AND** `<cli> doctor` SHALL fail `config-file` with the exact `chmod` fix when the mode is
  wider (skipped on Windows)

#### Scenario: Coercion errors are configuration errors
- **WHEN** an environment variable carries a value that does not parse as the declared type
  or is outside `choices`
- **THEN** the command SHALL exit 3 naming the setting, the received value and the
  `config set` fix, with no traceback

### Requirement: One essential setting at most

`<cli> init` SHALL ask only for settings declared `advanced=False`, so a first run asks the
fewest questions that make the tool useful.

#### Scenario: Init asks the essentials only
- **WHEN** `<cli> init` runs without `--advanced`
- **THEN** it SHALL prompt only for non-advanced settings, without echo for `secret=True`
- **AND** every advanced setting SHALL remain settable through `config set` and the
  environment
