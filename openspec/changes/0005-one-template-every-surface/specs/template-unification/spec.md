# template-unification: spec delta (0005)

## ADDED Requirements

### Requirement: Every pull request closes an issue

The template SHALL carry the gate that the personal copy added: a pull request with no
closing reference to an issue is refused locally and in CI.

#### Scenario: Local hook
- **WHEN** an agent runs `gh pr create` with a body that has no closing keyword
- **THEN** `.claude/hooks/pr-issue-link.sh` SHALL deny the command and say how to fix it
- **AND** `.codex/hooks.json` SHALL run the same script for Codex

#### Scenario: CI gate
- **WHEN** a pull request whose `closingIssuesReferences` is empty reaches the `PR gates`
  workflow
- **THEN** the gate SHALL fail, and no label SHALL bypass it
- **AND** pull requests opened by Dependabot SHALL be exempt

#### Scenario: A planning pull request
- **WHEN** a planning pull request closes its `Plan:` sub-issue and references the feature
  issue with `Refs`
- **THEN** the gate SHALL pass and the feature issue SHALL stay open

### Requirement: One source for downstream repositories

Every repository that syncs from a template SHALL name
`espin086/rodents` as its source.

#### Scenario: Downstream configuration
- **WHEN** `.github/workflows/template-sync.yml` is read in `refinery`, `econometrics` and
  a third downstream repository
- **THEN** `source_repo_path` SHALL be `espin086/rodents`

#### Scenario: A sync run works
- **WHEN** the sync workflow is run by hand once in each of those repositories
- **THEN** the run SHALL succeed and SHALL open a pull request or report no changes

### Requirement: The template names its real owner

After the move to `espin086`, the template SHALL NOT name the former organization outside
merged change folders and the changelog.

#### Scenario: No stale owner
- **WHEN** `tests/test_hooks.py` searches tracked files outside `openspec/changes/` and
  `CHANGELOG.md`
- **THEN** it SHALL find no `AI-Solutions-Lab-LLC`, `aisolutionslab` or `AISL`

### Requirement: No second template

After the downstream repositories are repointed, no other project template SHALL remain
active.

#### Scenario: Reconciliation is reviewed first
- **WHEN** wave A starts
- **THEN** `unification.md` in this change folder SHALL list every file that differs or
  exists on one side only, the side that wins and the reason, before any file is ported

#### Scenario: The personal copy is archived
- **WHEN** wave A is complete
- **THEN** `espin086/template-python-cli` SHALL be archived, SHALL NOT be marked as a
  template repository, and its description SHALL point to this repository
- **AND** its open issue SHALL have been moved to this repository first
