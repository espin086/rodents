## ADDED Requirements

### Requirement: Shared agent instructions
The template SHALL expose one shared instruction source and discoverable existing skills to Claude and Codex.

#### Scenario: Both agents discover the same skill
- **WHEN** a Git checkout preserving symlinks is opened in either supported agent
- **THEN** the shared instructions and skill body resolve to the same repository files without duplicated procedure text
- **AND** runtime-specific hooks and permissions are not represented as cross-agent controls

### Requirement: Issue then merged plan before implementation
Humans and agents SHALL identify an issue, create an OpenSpec planning PR, and wait for its merge before implementing the capability.

#### Scenario: Plan is unmerged
- **WHEN** a planning PR is absent or still open
- **THEN** only planning and investigation proceed and application feature implementation waits

#### Scenario: Plan is merged
- **WHEN** the maintainer merges the plan into the default branch
- **THEN** implementation starts from that plan and links the issue, planning PR, change and task IDs

### Requirement: Small review units
Contributors SHALL make one coherent commit per completed task and keep implementation PRs focused on a small capability.

#### Scenario: Work crosses independent capabilities
- **WHEN** a proposed PR spans unrelated tasks or exceeds the review target
- **THEN** it is split or carries a concrete atomicity explanation, preserving tests with their code

### Requirement: Informative project home page
The template SHALL include a static page explaining current capabilities, how to start, and how to inquire about enterprise hosting.

#### Scenario: User asks about hosting
- **WHEN** a visitor follows the hosting inquiry link
- **THEN** a repository issue form explains visibility and requests no confidential information
- **AND** the page does not imply a hosted product or SLA is already available

### Requirement: Verified plan gate after rollout
The follow-up gate SHALL validate linked issue, merged planning PR into default branch, and merge ancestry using trusted read-only policy logic.

#### Scenario: Forged or unrelated plan
- **WHEN** an implementation PR names an unmerged, wrong-repository, wrong-base or non-ancestor planning PR
- **THEN** the gate fails with an actionable error

#### Scenario: Planning PR includes implementation
- **WHEN** a planning-only PR changes application implementation
- **THEN** the gate rejects the combined change and requests a separate implementation PR after plan merge

#### Scenario: Fork changes checker
- **WHEN** a fork PR edits its copy of the policy checker
- **THEN** validation still uses trusted base policy with no secret-bearing execution of fork code
