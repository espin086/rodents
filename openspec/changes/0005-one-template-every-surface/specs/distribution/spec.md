# distribution: spec delta (0005)

## ADDED Requirements

### Requirement: Current packaging metadata

`pyproject.toml` SHALL declare its license as an SPDX expression with license files, keep
development tools in dependency groups, and declare one extra per optional adapter.

#### Scenario: License metadata
- **WHEN** `tests/test_packaging.py` reads `pyproject.toml` and the built wheel's metadata
- **THEN** `project.license` SHALL be the string `MIT` and `project.license-files` SHALL
  include `LICENSE`
- **AND** no `License ::` classifier SHALL be present
- **AND** the wheel metadata SHALL carry `License-Expression: MIT`

#### Scenario: Development tools are not published
- **WHEN** the same test reads the wheel metadata
- **THEN** no `Provides-Extra: dev` SHALL be present
- **AND** `pyproject.toml` SHALL declare the tools under `[dependency-groups]`

#### Scenario: Extras
- **WHEN** the test reads the wheel metadata
- **THEN** `Provides-Extra` SHALL list exactly `api`, `mcp` and `all`
- **AND** `all` SHALL install both adapters

### Requirement: One locked resolution

The repository SHALL commit `uv.lock`, and development, CI and the image SHALL install from
it without re-resolving.

#### Scenario: The lock is current
- **WHEN** CI runs `uv lock --check`
- **THEN** it SHALL pass, and SHALL fail when `pyproject.toml` changed without the lock

#### Scenario: The image matches the lock
- **WHEN** the image is built
- **THEN** the Dockerfile SHALL install with `uv sync --locked` and SHALL NOT invoke
  `pip install`
- **AND** `tests/architecture/test_deployment_files.py` SHALL fail otherwise

#### Scenario: One image, three entry points
- **WHEN** `docker run <image> --version`, `docker run <image> serve --help` and
  `docker run <image> mcp --help` run
- **THEN** each SHALL exit 0 as a non-root user

### Requirement: Installable with uv

A built wheel SHALL install as a uv tool and run.

#### Scenario: Tool install from the wheel
- **WHEN** CI builds the wheel and runs `uv tool install` on it in a clean home directory
- **THEN** `<cli> --version` SHALL print the version in `__about__.py`

#### Scenario: Documented install paths
- **WHEN** a reader opens `README.md`
- **THEN** it SHALL give the commands for `uv tool install`, `uvx`, `pip install`,
  `brew install` and `docker run`, and for each adapter's extra

### Requirement: Installable with Homebrew

The repository SHALL generate a Homebrew formula from a release and SHALL propose it to a
tap, only when a tap is configured.

#### Scenario: The formula is a pure render
- **WHEN** `scripts/brew_formula.py` renders with a fixture name, version, sdist URL, sha256
  and pinned requirements
- **THEN** the output SHALL equal the committed known-answer formula byte for byte

#### Scenario: Release proposes, never pushes
- **WHEN** a release publishes to PyPI and the repository variable `BREW_TAP` is set
- **THEN** the `publish-brew` job SHALL open a pull request on that tap with the formula
- **AND** it SHALL NOT push to the tap's default branch

#### Scenario: No tap, no job
- **WHEN** `BREW_TAP` is unset, or the release target is not public PyPI
- **THEN** `publish-brew` SHALL be skipped and the release SHALL still succeed

#### Scenario: Verified on a real machine
- **WHEN** the maintainer runs `brew install --formula`, `brew test` and `brew audit` on the
  rendered formula on macOS
- **THEN** all three SHALL pass before `BREW_TAP` is set in any repository
- **AND** the result SHALL be recorded in task G3

### Requirement: Rename covers every new name

`scripts/rename.py` SHALL rename the adapters' entry points, extras, image name, formula
class and MCP server name.

#### Scenario: Rename, then everything still passes
- **WHEN** `scripts/rename.py` runs in a copy of the template with a new name
- **THEN** `make check` SHALL pass in that copy
- **AND** a search for the old distribution, package and class names SHALL find nothing
  outside `openspec/changes/` and `CHANGELOG.md`
