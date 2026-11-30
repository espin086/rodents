---
paths: ["src/**"]
---
# Layering

- `core/`: pure functions over plain data. No I/O, no logging, no `os.environ`, no `typer`,
  no `rich`. Docstrings cite the formula or rule they implement.
- Adapters are `cli/`, `rest/`, `mcp_server/` and `tui/`. Each imports the package root (never `core/`),
  holds no loops, arithmetic or more than 12 statements per function, and exposes every public
  callable or lists it in `ADAPTER_EXEMPTIONS`. `core/` imports none of them.
- `cli/`: parse arguments, call `core`, format output. Every command supports `--format`
  when it prints data. Exit codes: 1 internal, 2 usage, 3 config, 4 provider, 5 insufficient data.
- `tui/`: colors only in `theme.py`, layout only in `app.tcss` with theme variables, library
  calls in a worker. A hex color anywhere else fails `tests/tui/test_theme.py`. See `docs/TUI.md`.
- Anything swappable (storage, providers) sits behind a `Protocol` in `data/` with a shared
  conformance test. Drivers only in `data/adapters/`.
- Enforced by `tests/architecture/test_layering.py`. Extend `FORBIDDEN_IN_CORE` as needed.
