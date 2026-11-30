# readme-trust-signals: spec delta (0006)

## ADDED Requirements

### Requirement: The README opens with identity and evidence

`README.md` SHALL open with a banner, one sentence on what the project does, a row of status
badges, and a separate row of technology logos.

#### Scenario: Order of the first screen
- **WHEN** `tests/test_readme.py` reads the top of `README.md`
- **THEN** it SHALL find, in order, the banner image, the one-sentence statement, the status
  badges, the deploy buttons and the install commands, before any other heading

#### Scenario: Readable in both themes
- **WHEN** the banner is rendered on GitHub's light and dark themes
- **THEN** its text SHALL remain readable in both, shown by two screenshots in the
  implementation pull request

### Requirement: Every status badge is backed by the repository

A status badge SHALL reflect something the repository's workflows or published metadata
produce, and SHALL NOT state a fixed claim.

#### Scenario: Workflow badges
- **WHEN** a badge links to a workflow
- **THEN** that workflow file SHALL exist in `.github/workflows/`

#### Scenario: No hard-coded claims
- **WHEN** a status badge URL is a static image whose message is a result such as
  "passing", "100%" or "secure"
- **THEN** `tests/test_readme.py` SHALL fail and name the badge

#### Scenario: Required set
- **WHEN** the test lists the status badges
- **THEN** it SHALL find CI, coverage, CodeQL, release and license
- **AND** a supply-chain scorecard badge SHALL be present only when its workflow exists

### Requirement: The coverage badge shows the measured figure

The coverage badge SHALL display the percentage CI measured on the default branch.

#### Scenario: Fed by CI
- **WHEN** CI finishes on the default branch
- **THEN** a job SHALL publish the percentage from the coverage report to the location the
  badge reads
- **AND** the script that writes it SHALL be tested against a known coverage report

#### Scenario: Never above the floor's truth
- **WHEN** coverage falls below the floor in `Makefile`
- **THEN** CI SHALL fail before the badge is updated

### Requirement: Technology logos are labeled as tooling

Logos for the tools the project is built with SHALL be grouped under their own label and
SHALL NOT be mixed with status badges.

#### Scenario: Separation
- **WHEN** the test reads the README
- **THEN** the technology logos SHALL sit under a "Built with" label
- **AND** each SHALL name a tool that appears in `pyproject.toml`, the Dockerfile, the
  workflows or `deploy/`

### Requirement: Badges and banner follow a rename

After `scripts/rename.py` runs, no badge, button or banner SHALL name the template.

#### Scenario: Renamed project
- **WHEN** the rename test runs in a copy with a new name
- **THEN** every badge URL, the banner text and the image alt text SHALL carry the new name

### Requirement: The repository is public and pinned only after its checks

The repository SHALL be made public, marked as a template and pinned on the owner's profile
only after a clean key scan of full history and a read-through for private names.

#### Scenario: Gate before publication
- **WHEN** wave E starts
- **THEN** a `gitleaks` scan over full history SHALL report no finding
- **AND** a search of every tracked file, merged change folders included, for client names,
  private paths and private repositories SHALL report no finding

#### Scenario: A finding stops publication
- **WHEN** either check reports a finding
- **THEN** the repository SHALL stay private and the finding SHALL be recorded in the issue
