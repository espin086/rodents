# readme-standard: spec delta (0009)

## ADDED Requirements

### Requirement: The README leads with value

The README SHALL open with the banner, a one-sentence value statement and live status badges, with no
commands before the first section, and its sections SHALL follow the order in `docs/README-STANDARD.md`.

#### Scenario: The first screen has no commands
- **WHEN** the README is read up to its first `## ` heading
- **THEN** it SHALL contain the banner, the value sentence and the live status badges
- **AND** it SHALL NOT contain a code block

#### Scenario: Sections follow the standard
- **WHEN** the README's `## ` headings are listed
- **THEN** "Why it matters", "What you can do with it", "See it in action", "Get started", "How it works",
  "Status and roadmap" and "For developers" SHALL appear in that order
- **AND** the setup commands SHALL appear after "Get started" and the Built with logos after "How it works"
