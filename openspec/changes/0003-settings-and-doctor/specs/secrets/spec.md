# secrets — spec delta (0003)

## ADDED Requirements

### Requirement: Secrets live behind a port

Secret-valued settings SHALL be read and written through a `SecretsBackend` protocol
(`get`, `set`, `names`), with the `0600` config file as the default `file` adapter, and every
adapter SHALL pass one shared conformance suite.

#### Scenario: File backend by default
- **WHEN** no secrets backend is configured
- **THEN** `file` SHALL be used, secrets SHALL live only in the `0600` config file, and no
  cloud SDK or vendor CLI SHALL be imported or invoked

#### Scenario: Conformance
- **WHEN** a new backend is registered
- **THEN** it SHALL pass `tests/secrets/test_conformance.py` (round trip, `names()` returns
  names only, a missing key reads `None`, a value never reaches stdout, stderr or a log)
- **AND** `tests/architecture/test_layering.py` SHALL fail if a backend's SDK or CLI wrapper
  is imported outside `secrets/`

### Requirement: Missing secrets are found by name

`<cli> secrets check` (and `doctor`'s `secret:<key>` lines) SHALL name every `secret=True`
setting as `present` or `missing`, with the fix, and SHALL never print a value.

#### Scenario: Every missing secret and its fix
- **WHEN** `<cli> secrets check` runs with two required secrets unset
- **THEN** it SHALL print each as `missing → run: <cli> secrets set <key>  (obtain: <url>)`,
  print present ones as `present (from <source>)`, and exit `1`
- **AND** an optional missing secret SHALL be a warning naming the commands in `affects`

#### Scenario: Secrets are entered once, in memory
- **WHEN** `<cli> secrets set <key>` runs
- **THEN** it SHALL prompt without echo (or read one line from stdin when not a TTY), pass
  the value to the backend from memory, and confirm by key name only
- **AND** `<cli> secrets set <key> <value>` SHALL be refused as a usage error (exit 2)
  naming the prompt form, so a value never enters shell history or a process list

#### Scenario: Names only
- **WHEN** `<cli> secrets list` runs
- **THEN** it SHALL print setting keys, backend and presence, never a value or a fragment

### Requirement: Redaction at the formatter

Output and logs SHALL redact secret-named keys and credentials inside URLs at the formatter,
not at call sites.

#### Scenario: Sentinel never appears
- **WHEN** a sentinel secret is set through any backend and `doctor`, `config show`,
  `secrets list`, an error message or a log line renders in any format and log level
- **THEN** the sentinel SHALL appear nowhere on stdout or stderr

#### Scenario: Config-file secret in cloud mode is a failure
- **WHEN** a non-`file` backend is selected (a fake one in this change's tests; `gcp`/`aws`
  in 0004) and a `secret=True` key is found in the
  local config file
- **THEN** `doctor` SHALL fail `secret:<key>` with the fix "remove it from the file and
  re-enter it with `<cli> secrets set <key>`"
