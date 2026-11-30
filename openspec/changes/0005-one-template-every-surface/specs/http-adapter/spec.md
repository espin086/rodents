# http-adapter: spec delta (0005)

## ADDED Requirements

### Requirement: An optional FastAPI adapter over the public API

The package SHALL provide `create_app()` in `<pkg>.rest.app`, installed by the `api` extra,
that exposes the public API over HTTP and holds no logic of its own.

#### Scenario: Health and version
- **WHEN** a test client calls `GET /healthz` and `GET /version` on `create_app()`
- **THEN** `/healthz` SHALL return 200 with `{"status": "ok"}`
- **AND** `/version` SHALL return 200 with the value of `__version__`

#### Scenario: A public function over HTTP
- **WHEN** a client sends `POST /hello` with `{"name": "JJ"}`
- **THEN** the response SHALL be 200 and its body SHALL carry the value `greet("JJ")` returns

#### Scenario: Invalid input is the caller's error
- **WHEN** a client sends `POST /hello` with `{"name": "  "}`
- **THEN** the response SHALL be 422 and its body SHALL carry the `ValueError` message
- **AND** no traceback SHALL appear in the body

#### Scenario: No server at import
- **WHEN** `<pkg>.rest.app` is imported
- **THEN** no socket SHALL be opened and no application object SHALL exist at module level

### Requirement: The CLI starts the HTTP adapter

`<cli> serve` SHALL run the app with uvicorn and SHALL bind to loopback unless told otherwise.

#### Scenario: Default bind
- **WHEN** `<cli> serve` runs with no flags
- **THEN** it SHALL listen on `127.0.0.1:8000`

#### Scenario: The extra is missing
- **WHEN** `<cli> serve` runs in an environment without the `api` extra
- **THEN** it SHALL exit with code 3
- **AND** stderr SHALL name the extra and give the exact install command for uv and for pip

#### Scenario: In the container
- **WHEN** `docker run -p 8000:8000 <image> serve --host 0.0.0.0` runs
- **THEN** `GET /healthz` from the host SHALL return 200
