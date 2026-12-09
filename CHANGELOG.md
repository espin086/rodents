# Changelog

All notable changes to this project are recorded here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[SemVer](https://semver.org/). A push to `main` whose version is not yet on
PyPI publishes that version (see `docs/RELEASING.md`).

## [Unreleased]

### Changed

- README rewritten value first: why it matters, what you can do with it, then setup (#26).

## [0.1.0] - 2026-11-30

rodents moves onto [project-template](https://github.com/espin086/project-template) and gains a
terminal UI. Needs Python 3.11 or newer.

### Added

- Terminal UI: `rodents tui` opens a screen with a status card, the settings as a form and
  keys to drive it. Ctrl+R applies the settings and starts, Ctrl+S stops, F5 flips between the
  two, Enter applies without starting, Ctrl+L restores the defaults, Ctrl+T switches the dark
  and light theme, F1 lists the keys, Ctrl+Q stops and quits. `--light` starts in the light theme.
  A status refresh that arrives while the screen is closing is dropped, so quitting never errors.
- Public Python API: `rodents.configure()`, `start()`, `stop()`, `toggle()` and `status()`.
- Two settings: "only in working hours" (`--any-hour` turns it off) and "switch browser tabs"
  (`--no-tabs` turns it off).
- Optional OpenTelemetry tracing (extra `otel`), and the template's gates: CI,
  CodeQL, pre-commit hooks, OpenSpec-gated changes and a version-gated release workflow.

### Changed

- The command is now `rodents run`; plain `rodents` prints the help. The old option names with
  underscores (`--delay_mean`, `--delay_std_dev`, `--move_duration`) still work.
- The first action comes one delay after starting, not at once, so there is time to change window.
- Stopping with the global hotkey keeps rodents stopped until it is started again. It used to
  restart on its own at the next working-hours window.
- On Linux the tab keys are Ctrl+Tab and Ctrl+Shift+Tab, as on Windows. It used to print
  "Unsupported operating system".
- A setting that cannot be used (a negative delay, a time that is not `HH:MM`) is refused with
  a message that names it; exit code 2. A machine whose pointer cannot be controlled exits 4.
- A failure while moving, PyAutoGUI's corner fail-safe included, stops rodents and is shown as
  an error instead of ending the program with a traceback.
- Packaging moves from `setup.py` to `pyproject.toml` with a locked `uv` environment. `numpy`
  is no longer a dependency.

### Fixed

- Importing the package no longer starts the jiggler. In 0.0.9 `rodents/jiggler.py` called
  `run_jiggler()` at module level.

[Unreleased]: https://github.com/espin086/rodents/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/espin086/rodents/releases/tag/v0.1.0
