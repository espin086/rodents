# repo-standards: spec delta (0006)

## ADDED Requirements

### Requirement: One Python formatter

The repository SHALL format Python with exactly one tool, and pre-commit, CI and the agent
rules SHALL name the same one.

#### Scenario: Same tool everywhere
- **WHEN** `tests/test_hooks.py` reads `.pre-commit-config.yaml`, `ci.yml`, `AGENTS.md`,
  `CONTRIBUTING.md` and the pull request template
- **THEN** every formatting instruction SHALL name the formatter chosen in design D3
- **AND** no second formatter SHALL be configured or mentioned

#### Scenario: The tree is already formatted
- **WHEN** CI runs the formatter in check mode
- **THEN** it SHALL report no change

#### Scenario: The reformat does not hide in blame
- **WHEN** the one-time reformat commit lands
- **THEN** its hash SHALL be listed in `.git-blame-ignore-revs`

### Requirement: Pre-commit hooks cover every file type the template ships

Hooks SHALL check Python, YAML, TOML, Markdown links, shell, Dockerfiles, workflows,
Terraform, the lock file, OpenSpec changes and secrets.

#### Scenario: Hook inventory
- **WHEN** `tests/test_hooks.py` reads `.pre-commit-config.yaml`
- **THEN** it SHALL find the hooks listed in design D4
- **AND** every hook SHALL be pinned to a tag or a commit

#### Scenario: Fast commits
- **WHEN** a developer commits one Python file
- **THEN** only hooks at the commit stage SHALL run, and type checking and Terraform linting
  SHALL run at push

#### Scenario: CI runs the same hooks
- **WHEN** CI runs
- **THEN** it SHALL run `pre-commit run --all-files` for every stage

### Requirement: Ownership and templates are complete

The repository SHALL ship CODEOWNERS by area, issue forms for every kind of issue the
workflow uses, and a pull request template that matches the workflow.

#### Scenario: CODEOWNERS
- **WHEN** `tests/test_repo_files.py` reads `.github/CODEOWNERS`
- **THEN** it SHALL define a default owner and separate lines for `deploy/`, `.github/` and
  `openspec/`
- **AND** `scripts/rename.py` SHALL be able to set the owner

#### Scenario: Issue forms
- **WHEN** the same test lists `.github/ISSUE_TEMPLATE/`
- **THEN** it SHALL find forms for bug, change, plan, incident and hosting, each valid
  against GitHub's issue-form schema
- **AND** blank issues SHALL be disabled

#### Scenario: Pull request template
- **WHEN** the test reads the pull request template
- **THEN** it SHALL contain the stage, issue, OpenSpec change, validation, risk and rollback
  sections, and a line for observability and deploy impact

### Requirement: Runbooks exist and were exercised

`docs/runbooks/` SHALL hold an index, a template and runbooks for deploy, rollback, incident,
secret rotation and release.

#### Scenario: Structure
- **WHEN** `tests/test_docs.py` reads each runbook
- **THEN** each SHALL have the sections symptom, impact, check, fix, verify and escalate
- **AND** every command in a code block SHALL be a command the CLI or the Makefile defines

#### Scenario: Exercised
- **WHEN** a runbook merges
- **THEN** its "last exercised" line SHALL carry a date and the environment it was run in

### Requirement: A QUICKSTART that ends deployed

`QUICKSTART.md` SHALL take a reader from creating a project to a deployed, verified and
torn-down application.

#### Scenario: Five stages, each provable
- **WHEN** `tests/test_docs.py` reads `QUICKSTART.md`
- **THEN** it SHALL find the stages create, run locally, see a trace, deploy, verify and
  tear down
- **AND** each stage SHALL end with a command whose expected output is shown

#### Scenario: Local stages run in CI
- **WHEN** CI runs the quickstart job
- **THEN** it SHALL execute the commands of the first two stages in a copy made with
  `scripts/rename.py` and they SHALL succeed

### Requirement: CI and release are complete and legible

CI SHALL run on every pull request and publish what it measured, and the release SHALL be
one reviewed merge.

#### Scenario: What CI runs
- **WHEN** a pull request opens
- **THEN** CI SHALL run hooks, type check, tests on the supported Python versions with a
  coverage floor, build, dependency audit, image build and scan, and the OpenSpec and
  pull-request gates
- **AND** one final job SHALL summarize the result as the single required check

#### Scenario: Coverage is published
- **WHEN** CI finishes on the default branch
- **THEN** the measured coverage percentage SHALL be written where the README badge reads it

#### Scenario: Least privilege
- **WHEN** `tests/architecture/test_deployment_files.py` reads every workflow
- **THEN** each SHALL declare `permissions` explicitly, every third-party action SHALL be
  pinned, and no workflow triggered by a fork SHALL have access to secrets

### Requirement: The changelog keeps its format

`CHANGELOG.md` SHALL follow Keep a Changelog headings and SHALL always have an
`[Unreleased]` section.

#### Scenario: Format check
- **WHEN** `tests/test_changelog_section.py` runs
- **THEN** it SHALL fail if `[Unreleased]` is missing or a version heading lacks a date
