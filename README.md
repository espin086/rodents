<p align="center">
  <img src="docs/assets/banner.svg" alt="rodents: human-looking mouse moves that keep your computer awake" width="100%">
</p>

**Keeps your computer awake and showing as active while you are away, by moving the mouse and switching browser tabs at random, human-looking intervals.**

[![CI](https://github.com/espin086/rodents/actions/workflows/ci.yml/badge.svg)](https://github.com/espin086/rodents/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fespin086%2Frodents%2Fbadges%2Fcoverage.json)](https://github.com/espin086/rodents/actions/workflows/ci.yml)
[![CodeQL](https://github.com/espin086/rodents/actions/workflows/codeql.yml/badge.svg)](https://github.com/espin086/rodents/actions/workflows/codeql.yml)
[![License](https://img.shields.io/github/license/espin086/rodents)](https://github.com/espin086/rodents/blob/main/LICENSE)

## Why it matters

A computer nobody touches goes to sleep, locks its screen or shows its user as away, even when a
download, a long job or a session you want to keep open is still running. rodents moves the pointer and flips browser tabs with gaps that follow a normal distribution,
so the intervals are never evenly spaced, and it can stay inside the working hours you set. You start and stop it from one terminal screen with a few keys.

## What you can do with it

| You want to | rodents gives you |
|---|---|
| Keep a computer from sleeping or locking | Mouse moves and tab switches until you stop them |
| Avoid an obvious pattern | Delays and pointer targets drawn from a normal distribution, so the gaps are never evenly spaced |
| Act only during the working day | A start and an end time (09:00 to 18:00 by default); outside them it waits and moves nothing |
| Control it without hunting for a window | A terminal screen with Ctrl+R to start and Ctrl+S to stop, plus a system-wide hotkey from the command line |
| Tune how it behaves | Seven settings in the screen, the command line or Python: delay, spread, move speed, hours and tab switching |
| Call it from your own script | A small Python library: set the options, start, stop, toggle and read the status |

## See it in action

The terminal screen while rodents is running, with the status card reading Active, the action count
and the last action:

![rodents running: the status card reads Active, with the action count and the last action](docs/assets/tui-dark.svg)

| | |
|---|---|
| **When it opens.** Stopped, with the default settings in the form. | **Outside working hours.** Started, but waiting: nothing moves until the window opens. |
| ![The screen as it opens: stopped, default settings](docs/assets/tui-stopped.svg) | ![Started outside working hours: the status card reads Waiting](docs/assets/tui-waiting.svg) |
| **A setting that cannot be used.** The reason is shown in red and nothing starts. | **F1.** Every key, over the page. Escape closes it. |
| ![A start time of 9am is refused in the notice card](docs/assets/tui-error.svg) | ![The key list opened with F1](docs/assets/tui-help.svg) |

## Get started

```bash
uvx --from "rodents @ git+https://github.com/espin086/rodents" rodents tui   # Python 3.11 or newer
```

The terminal screen opens with Ctrl+R to start and Ctrl+S to stop. This installs the unreleased
0.1.0 from GitHub; `pip install rodents` gives the older 0.0.9 from PyPI, which has no `rodents tui`
until 0.1.0 is released.

Fill in the settings, press Ctrl+R, then bring your browser to the front. Come back to the terminal
and press Ctrl+S to stop. The first action comes one delay after you start, so there is time to
change window. rodents needs a graphical session. On macOS, allow your terminal under System
Settings, Privacy & Security, Accessibility, or the pointer will not move. PyAutoGUI's fail-safe
stays on: fling the pointer into a corner of the screen and rodents stops with an error.

## How it works

rodents draws each delay from a normal distribution around the mean you set and aims each pointer
move at a spot that clusters around the middle of the screen. Between actions it checks the working
hours window and waits when the time is outside it. The terminal screen and the command line are thin
adapters over one small library.

![Delays follow a normal distribution](images/normal_distribution.png)

**Built with**
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?logo=uv&logoColor=white)
![Textual](https://img.shields.io/badge/Textual-3F4FD9)
![Typer](https://img.shields.io/badge/Typer-000000?logo=typer&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![OpenTelemetry](https://img.shields.io/badge/OpenTelemetry-425CC7?logo=opentelemetry&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-D7FF64?logo=ruff&logoColor=black)
![pre-commit](https://img.shields.io/badge/pre--commit-FAB040?logo=pre-commit&logoColor=black)
![OpenSpec](https://img.shields.io/badge/OpenSpec-444444)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?logo=githubactions&logoColor=white)

## Status and roadmap

In use, in alpha. Versions up to 0.0.9 are on PyPI. Version 0.1.0 (terminal screen, Python API,
OpenTelemetry tracing) is recorded in the [CHANGELOG](CHANGELOG.md) and installs from GitHub until it
is released. The HTTP and MCP adapters were removed in 0.1.0. Planned changes are written up as
OpenSpec changes under `openspec/changes/`.

**Disclaimer.** rodents is intended for educational and testing purposes only. It should not be used
for any malicious activity or to mislead anyone about your presence. The developers are not
responsible for misuse of, or damage caused by, this tool.

## For developers

### Settings

The same settings are fields in the terminal UI, options of `rodents run` and the arguments of
`rodents.configure()`.

| Setting | `rodents run` option | Default | Meaning |
|---|---|---|---|
| Delay mean | `--delay-mean` | 12 | Mean seconds between two actions |
| Delay std dev | `--delay-std-dev` | 6 | Standard deviation of that delay, in seconds |
| Move duration | `--move-duration` | 0.5 | Seconds one pointer move takes; 0.5 looks most natural |
| Work starts | `--start-time` | 09:00 | Start of working hours, 24-hour `HH:MM` |
| Work ends | `--end-time` | 18:00 | End of working hours; earlier than the start means overnight |
| Only in working hours | `--any-hour` turns it off | on | Outside the hours rodents waits and moves nothing |
| Switch browser tabs | `--no-tabs` turns it off | on | Also press the next-tab and previous-tab keys |

Open one browser window with the tabs you want rodents to cycle through, and keep it in front while
rodents runs.

### Terminal UI

`rodents tui` opens a full-screen app. Add `--light` for the light theme.

| Key | Does |
|---|---|
| Ctrl+R | Start: apply the settings in the form, then move the mouse |
| Ctrl+S | Stop moving the mouse |
| F5 | Start when stopped, stop when started |
| Enter | Apply the settings without starting |
| Ctrl+L | Put the default settings back in the form |
| Ctrl+T | Switch between the dark and light theme |
| F1 | Show the key list |
| Ctrl+Q | Stop and quit |

The status card at the top shows whether rodents is active, waiting for working hours or stopped,
how many actions it has made and what the last one was. A setting that cannot be used is shown in red
and nothing starts. The colors and the rules behind the screen are in [docs/TUI.md](docs/TUI.md).

`rodents tui --light`, or Ctrl+T at any time, switches to the light theme:

![The same screen in the light theme](docs/assets/tui-light.svg)

### Without the screen

```bash
rodents run --delay-mean 10 --delay-std-dev 5 --move-duration 1
```

`rodents run` starts at once and prints each change of status until Ctrl+C. It also binds a
system-wide hotkey, Command+M on macOS and Ctrl+M elsewhere, that starts and stops the movement
while another window has the focus. The hotkey needs elevated rights on macOS and Linux; when it
cannot be bound, `run` says so and carries on. `--no-hotkey` skips it. The old option names with
underscores (`--delay_mean`) still work.

### Python library

The terminal UI and the command line call these five functions and nothing else:

```python
import rodents

rodents.configure(delay_mean=10, working_hours_only=False)
rodents.start()
print(rodents.status().summary)   # Moving the mouse at any hour.
rodents.toggle()                  # stops; call it again to start
rodents.stop()
```

### Install

`pip install rodents` includes the terminal UI. One extra is optional: `otel`, for
[OpenTelemetry tracing](docs/OBSERVABILITY.md), off until you set an endpoint. `all` installs
it too, and `tui` is kept as an extra name that adds nothing.

| Path | Command | Works |
|---|---|---|
| pip, from PyPI | `pip install rodents` | versions up to 0.0.9 now; this version after its release |
| uv tool, from PyPI | `uv tool install "rodents[all]"` | after the next release |
| uv tool, from GitHub | `uv tool install "rodents[all] @ git+https://github.com/espin086/rodents"` | now |
| uvx, no install | `uvx --from "rodents @ git+https://github.com/espin086/rodents" rodents tui` | now |
| pip, from GitHub | `pip install "rodents[all] @ git+https://github.com/espin086/rodents"` | now |
| Homebrew | `brew install espin086/tap/rodents` | after a release with `BREW_TAP` set |
| Docker | `docker run --rm espin086/rodents --version` | after a release with registry secrets set |

A container has no screen, so the image cannot move a pointer; it only proves the package installs.
Release setup is in [docs/RELEASING.md](docs/RELEASING.md).

### Contributing

rodents is built on [espin086/project-template](https://github.com/espin086/project-template):
spec-driven changes, one gate (`make check`) and a version-gated release.

| Step | Tool | Enforced by |
|---|---|---|
| Decide | read `context-lake/README.md` if present (`/lake`) | `.claude/rules/context-lake-first.md` |
| Spec | `openspec new change <slug>` (`/propose`) | `pr-gates.yml` fails PRs without a change folder |
| Build | test first, `core/` pure, adapters thin | `tests/architecture/`, `mypy --strict`, ruff |
| Ship | branch, `make check`, PR (`/ship`) | ruleset: PR required, `All checks passed` + `PR gates` |
| Review | two Claude passes + `@claude` on demand | `claude-review.yml` |
| Release | bump `__about__.py` + CHANGELOG (`/release`) | `release.yml`, version-gated |
| Evolve | weekly `template-sync.yml` PR | `.templatesyncignore` protects project files |

```bash
make install     # uv env from the lock file, pre-commit hooks
make check       # ruff, mypy, pytest, openspec validate
```

Find or open an [issue](https://github.com/espin086/rodents/issues) first; the full loop is in
[CONTRIBUTING.md](CONTRIBUTING.md). Contributions are released under the MIT License.

### Layout

```
src/rodents/   core/ (pure logic)  engine.py service.py (the jiggler)  data/ (desktop drivers)
               cli/ tui/ (thin adapters)  __about__.py (version)
tests/         core, data, engine, cli, tui, architecture, packaging and gate contracts
openspec/      config.yaml, project.md, changes/, specs/
context-lake/  optional folder for design decisions (empty)
.claude/       settings.json, hooks/, agents/, skills/, rules/  (see docs/HARNESS.md)
.github/       workflows/{ci,pr-gates,claude-review,release,codeql,coverage-badge,labeler,secret-scan,template-sync}.yml
Dockerfile compose.yaml Makefile .pre-commit-config.yaml
```

### Read next

- [QUICKSTART](QUICKSTART.md) from a clone to a running screen
- [CHANGELOG](CHANGELOG.md), [CONTRIBUTING](CONTRIBUTING.md) and [SECURITY](SECURITY.md)
- [Terminal UI](docs/TUI.md), [Observability](docs/OBSERVABILITY.md), [Releasing](docs/RELEASING.md)
- [Runbooks](docs/runbooks/README.md) and the [project home page](site/index.html)

## License

rodents is released under the [MIT License](LICENSE).
