# context-lake-folder: spec delta (0005)

Supersedes the `context-lake-link` capability planned in `0001-connect-context-lake`.

## ADDED Requirements

### Requirement: The lake is a plain, empty folder

The template SHALL track `context-lake/` as an ordinary directory that holds no content, and
SHALL NOT track a submodule.

#### Scenario: No submodule
- **WHEN** `tests/test_context_lake_folder.py` inspects the repository
- **THEN** `.gitmodules` SHALL NOT exist
- **AND** `git ls-files -s context-lake` SHALL list no entry with mode `160000`

#### Scenario: Present and empty
- **WHEN** the same test lists tracked files under `context-lake/`
- **THEN** the only tracked file SHALL be `context-lake/.gitkeep`
- **AND** that file SHALL be zero bytes

#### Scenario: Clone without credentials
- **WHEN** a user with no access to any other repository runs
  `git clone --recurse-submodules` on a project made from the template
- **THEN** the clone SHALL succeed and `context-lake/` SHALL exist

### Requirement: A gitlink cannot return by accident

A pre-commit hook SHALL refuse a commit whose index holds a gitlink at `context-lake`.

#### Scenario: A lake repository cloned into the folder
- **WHEN** a repository is cloned into `context-lake/` and `git add context-lake` is run
- **THEN** the `no-lake-gitlink` hook SHALL fail the commit
- **AND** its message SHALL give the commands that remove the gitlink and keep the files

### Requirement: The folder never ships and is never synced

The folder SHALL be excluded from the wheel, the sdist and the image, and the template sync
SHALL NOT modify it in a downstream repository.

#### Scenario: Build with a filled lake
- **WHEN** distributions and the image are built with files present under `context-lake/`
- **THEN** none of those files SHALL appear in the wheel, the sdist or the image

#### Scenario: Sync leaves a project's lake alone
- **WHEN** the template sync runs in a downstream repository that has files in `context-lake/`
- **THEN** the sync pull request SHALL contain no change under `context-lake/`

### Requirement: The harness works with an empty lake

Agent rules, the `lake` skill and the session hooks SHALL treat an empty folder as a normal
state and SHALL NOT claim conformance to pages that do not exist.

#### Scenario: Empty folder
- **WHEN** a session starts in a project whose `context-lake/` holds only `.gitkeep`
- **THEN** the session context SHALL say once that the project has no lake pages
- **AND** `lake-lookup.sh` SHALL exit 0 without output

#### Scenario: Filled folder
- **WHEN** `context-lake/README.md` exists
- **THEN** the rule SHALL direct the agent to read it as the index before a design decision

#### Scenario: No stale wording
- **WHEN** `tests/test_hooks.py` scans `AGENTS.md`, `.claude/`, `.agents/`, `docs/` and
  `openspec/config.yaml`
- **THEN** it SHALL find no instruction to initialize, update or bump a `context-lake`
  submodule
