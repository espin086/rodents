# harness — spec delta (0000)

## ADDED Requirements

### Requirement: Progressive disclosure

The agent harness SHALL keep always-loaded text small and defer detail to the context lake.

#### Scenario: Startup budget
- **WHEN** a Claude Code session starts in the repo
- **THEN** `CLAUDE.md` plus all `.claude/rules/*.md` SHALL total under 150 lines, and the
  session hook SHALL inject only the branch, active changes, and the lake index path

#### Scenario: Lake lookup by prompt
- **WHEN** a user prompt contains words that appear in lake page filenames or bodies
- **THEN** the prompt hook SHALL inject at most six lake page paths and no page bodies

### Requirement: Guard rails

Hooks and settings SHALL stop the mistakes that cost the most: editing main, skipping the spec, publishing by hand.

#### Scenario: Edit on main
- **WHEN** an Edit, Write, or a Bash `git commit`/`git push` runs while HEAD is `main`
- **THEN** the hook SHALL block with exit 2 and name the branch rule

#### Scenario: Major edit without change
- **WHEN** a file under a major path is edited and `openspec/changes/` has no active change
- **THEN** the hook SHALL emit a reminder and SHALL NOT block

#### Scenario: Denied operations
- **WHEN** an agent attempts `docker push`, `twine upload`, `gh release create`,
  `gh pr merge`, force push, or reading `.env*`
- **THEN** `settings.json` SHALL deny it

### Requirement: Automated PR review

Every PR SHALL receive two automated Claude reviews without a mention.

#### Scenario: Every non-draft push
- **WHEN** a non-draft PR is opened or updated
- **THEN** one workflow SHALL post inline bug findings and one SHALL post a single
  conformance comment with a PASS / WARN / BLOCK verdict citing spec and lake paths
