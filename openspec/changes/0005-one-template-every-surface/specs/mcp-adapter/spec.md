# mcp-adapter: spec delta (0005)

## ADDED Requirements

### Requirement: A thin MCP server over the public API

The package SHALL provide `build_server()` in `<pkg>.mcp_server.server`, installed by the
`mcp` extra and built on the official `mcp` Python SDK, that exposes one tool per public
callable.

#### Scenario: Tools mirror the public API
- **WHEN** an MCP client lists tools on the server
- **THEN** there SHALL be one tool per callable in `<pkg>.__all__` that is not exempted
- **AND** each tool's name SHALL equal the function name and its description SHALL be the
  first line of the function's docstring

#### Scenario: A tool call returns the library's answer
- **WHEN** a client calls the `greet` tool with `{"name": "JJ"}`
- **THEN** the result text SHALL equal `greet("JJ")`

#### Scenario: Invalid input is a tool error
- **WHEN** a client calls the `greet` tool with `{"name": "  "}`
- **THEN** the result SHALL be flagged as an error and carry the `ValueError` message
- **AND** the server SHALL keep running

### Requirement: The CLI starts the MCP server on stdio

`<cli> mcp` SHALL run the server over stdio and SHALL keep stdout for protocol messages only.

#### Scenario: Handshake over stdio
- **WHEN** a test starts `<cli> mcp` as a subprocess and sends an `initialize` request
- **THEN** the first line on stdout SHALL be a valid JSON-RPC response
- **AND** nothing that is not a protocol message SHALL be written to stdout

#### Scenario: The extra is missing
- **WHEN** `<cli> mcp` runs in an environment without the `mcp` extra
- **THEN** it SHALL exit with code 3
- **AND** stderr SHALL name the extra and give the exact install command for uv and for pip

### Requirement: Adapters hold no logic

Every adapter SHALL call the public API and SHALL contain no business logic, and `core/`
SHALL NOT import an adapter. Tests SHALL enforce both.

#### Scenario: Core stays pure
- **WHEN** `tests/architecture/test_adapters.py` runs
- **THEN** it SHALL fail if any module under `core/` imports `<pkg>.cli`, `<pkg>.rest`,
  `<pkg>.mcp_server`, `fastapi`, `uvicorn` or `mcp`

#### Scenario: An adapter grows logic
- **WHEN** an adapter function contains a loop, arithmetic, or more statements than the
  limit set in the test
- **THEN** the test SHALL fail and name the function

#### Scenario: Parity across surfaces
- **WHEN** a callable is added to `<pkg>.__all__` and wired to the CLI only
- **THEN** the parity test SHALL fail and name the missing HTTP route and MCP tool
- **AND** adding the callable to `ADAPTER_EXEMPTIONS` with a reason SHALL make it pass
