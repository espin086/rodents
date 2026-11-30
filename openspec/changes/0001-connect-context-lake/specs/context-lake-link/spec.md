## ADDED Requirements

### Requirement: Pinned private context

The template SHALL track a `context-lake` gitlink and a `.gitmodules` entry
whose URL is a private `context-lake` repository.
The pin SHALL include the requested CLI/FastAPI review documentation.

#### Scenario: Initialize as a maintainer
- **WHEN** an authorized maintainer initializes the submodule
- **THEN** its HEAD SHALL match the parent's gitlink
- **AND** `context-lake/docs/proposals/python-cli-template/README.md` SHALL exist

### Requirement: No private checkout for automated review

Automated review checkout SHALL disable submodule recursion and use local
guidance when private context is unavailable.

#### Scenario: Review without lake credentials
- **WHEN** a review workflow checks out the template
- **THEN** it SHALL NOT attempt to fetch the private submodule
- **AND** review guidance SHALL NOT claim lake conformance without access

### Requirement: Documentation-only runtime boundary

The submodule SHALL NOT be required by the Python package or included in
its distribution artifacts. Setup documentation SHALL explain optional access.

#### Scenario: Build with context initialized
- **WHEN** distributions are built with the submodule present
- **THEN** wheel and sdist contents SHALL exclude private context files

#### Scenario: Contributor without access
- **WHEN** the submodule is absent
- **THEN** normal CLI/package operations SHALL remain available
- **AND** documentation SHALL explain how authorized maintainers initialize it
