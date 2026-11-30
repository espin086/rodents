# release-pipeline — spec delta (0000)

## ADDED Requirements

### Requirement: One definition of green

The release gate SHALL be the same workflow as the pull-request gate.

#### Scenario: Release reuses CI
- **WHEN** the release workflow verifies a commit
- **THEN** it SHALL invoke `ci.yml` via `workflow_call` and restate no gate of its own

#### Scenario: Single required status check
- **WHEN** branch rules are configured for `main`
- **THEN** `All checks passed` SHALL be required and SHALL fail if any dependency failed,
  was cancelled, or was skipped

### Requirement: Version-gated publishing

Publishing SHALL be driven by `__version__` in `src/<pkg>/__about__.py`.

#### Scenario: New version on main
- **WHEN** a push to `main` declares a version absent from PyPI and `RELEASE_ENABLED` is `true`
- **THEN** the pipeline SHALL build, verify, publish the wheel and sdist to PyPI with
  attestations, push the image tagged `<version>`, `<major>.<minor>` and `latest` to Docker
  Hub and GHCR for amd64 and arm64, and create GitHub release `v<version>` whose notes are
  the matching `CHANGELOG.md` section

#### Scenario: Unchanged version on main
- **WHEN** a push to `main` declares a version already on PyPI
- **THEN** nothing SHALL publish and the run summary SHALL say what to bump

#### Scenario: Missing CHANGELOG section
- **WHEN** a release is attempted for a version with no `## [<version>]` section
- **THEN** `changelog_section.py` SHALL exit 1 and the GitHub release SHALL not be created

### Requirement: Image is safe by default

The published image SHALL run unprivileged and SHALL be scanned before release.

#### Scenario: Non-root runtime
- **WHEN** the image runs
- **THEN** the process SHALL run as a non-root user and `--version` SHALL print the package version

#### Scenario: Vulnerability scan blocks
- **WHEN** Trivy finds a fixable CRITICAL or HIGH vulnerability in the image
- **THEN** CI SHALL fail
