# pr-gates — spec delta (0000)

## ADDED Requirements

### Requirement: No major change without a spec

A PR touching a major path SHALL carry an OpenSpec change folder or an explicit bypass label.

#### Scenario: Major path without a change folder
- **WHEN** a PR changes `src/`, `.github/`, `.claude/`, `Dockerfile`, `pyproject.toml` or
  `compose.yaml` and touches nothing under `openspec/changes/` and lacks label `skip-openspec`
- **THEN** the `PR gates` check SHALL fail with an error naming the fix

#### Scenario: Bypass label
- **WHEN** the PR carries `skip-openspec`
- **THEN** the OpenSpec gate SHALL pass

### Requirement: CHANGELOG and version stay coherent

Code changes SHALL be logged and version bumps SHALL have a matching CHANGELOG section.

#### Scenario: Code without changelog
- **WHEN** `src/` changes and `CHANGELOG.md` does not and label `skip-changelog` is absent
- **THEN** the check SHALL fail

#### Scenario: Version bump without section
- **WHEN** `__about__.py` changes to version X and `CHANGELOG.md` has no `## [X]` heading
- **THEN** the check SHALL fail

#### Scenario: Non-SemVer version
- **WHEN** `__about__.py` changes to a value not matching the accepted PEP 440 subset
- **THEN** the check SHALL fail

### Requirement: Conventional PR titles

PR titles SHALL follow Conventional Commits so squash-merge history is machine-readable.

#### Scenario: Title format
- **WHEN** the PR title does not match `type(scope)?!?: summary` with an allowed type
- **THEN** the check SHALL fail
