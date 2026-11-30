# python-api: spec delta (0005)

## ADDED Requirements

### Requirement: The package root is the public Python API

The package SHALL expose its supported Python API from the package root, list it in
`__all__`, and ship type information.

#### Scenario: Import and call
- **WHEN** a user runs `from <pkg> import greet` in an environment with no extras installed
- **THEN** the import SHALL succeed
- **AND** `greet("JJ")` SHALL return the same value the CLI prints for `<cli> hello JJ`

#### Scenario: The list is the contract
- **WHEN** `tests/test_public_api.py` runs
- **THEN** it SHALL fail if a name in `__all__` is missing from the module, has no docstring,
  or is a callable without complete type hints
- **AND** it SHALL fail if `__all__` differs from the snapshot in the test, so a change to
  the public API is a visible diff

#### Scenario: Typed for consumers
- **WHEN** the wheel is built
- **THEN** it SHALL contain `py.typed`
- **AND** `mypy --strict` over a consumer script that calls the public API SHALL pass

### Requirement: Importing the library has no side effects

Importing the package root SHALL NOT import an adapter, read the environment, open a file,
write to stdout or configure logging.

#### Scenario: Clean import
- **WHEN** the package root is imported in a subprocess
- **THEN** `sys.modules` SHALL NOT contain `typer`, `fastapi`, `uvicorn` or `mcp`
- **AND** stdout and stderr SHALL be empty
