---
change: 0008-rodents-terminal-control
milestone: rodents v0.1.0
depends_on: [0005-one-template-every-surface, 0007-terminal-ui]
status: implemented
issue: https://github.com/espin086/rodents/issues/16
---

# 0008: rodents on the project template, with a terminal UI to control it

Closes #16. The maintainer asked for the template and the terminal UI in one session, so the plan and the
code land together (`.claude/rules/one-pr-per-spec.md`). This is an exception to the plan-first
sequence in `CONTRIBUTING.md`, stated here so a reviewer can refuse it.

## Outcome

```
pip install rodents
rodents tui        # set the options; Ctrl+R starts, Ctrl+S stops, F5 flips, F1 lists the keys
```

A person configures, starts and stops the mouse jiggler from one terminal screen, and sees
whether it is active, waiting for working hours or stopped. `rodents run` keeps the
no-screen behaviour of 0.0.9, old option names included.

## Why

rodents 0.0.9 was one file, `rodents/jiggler.py`: flags only, a global hotkey that needs root
on macOS and Linux as the only control, no tests, a `setup.py` and unpinned CI. Importing the
module started the jiggler. There was no way to see what it was doing or change a setting
without restarting it.

## What changes

- **Template.** The tree of `espin086/project-template` (harness, gates, workflows, docs,
  runbooks, `src/` layout, `uv` lock) with the package renamed to `rodents`. `scripts/rename.py`
  and its tests are removed: the rename is done. `template-sync.yml` points back at the template.
- **Core.** `core/config.py` (settings and their checks), `core/schedule.py` (working hours,
  the state, the status text), `core/moves.py` (the next action and delay, from a supplied
  random source). Pure, tested against known answers.
- **Engine.** `engine.py`: one daemon thread that acts while started and inside working hours.
  `service.py`: the public functions `configure`, `start`, `stop`, `toggle`, `status` over one
  shared jiggler. `foreground.py`: the loop behind `rodents run`.
- **Drivers.** `data/desktop.py` is the `Desktop` protocol; `data/adapters/` holds the
  PyAutoGUI and `keyboard` drivers, imported on first use.
- **Adapters.** `tui/` is the settings form with keys; `cli/` gains `run`. The template's
  `rest/` and `mcp_server/` adapters, their `api` and `mcp` extras, the `serve` and `mcp`
  commands and `docs/MCP.md` are removed: the maintainer does not want them in rodents.
- **Packaging.** `pyproject.toml` with hatchling, version 0.1.0, Python 3.11 or newer. Textual
  is a base dependency, because the screen is the main way to run rodents. `numpy` is dropped.

## Non-goals

- Saving settings between runs. The form opens with the defaults; change 0003 (settings
  registry) is where persistence belongs.
- A global hotkey inside the terminal UI. `rodents run` keeps it.
- Controlling a jiggler in another process. Each surface drives the jiggler of its own process.
- An HTTP API or an MCP server. Removed on the maintainer's decision; the library and the
  two adapters are the whole surface.
- Removing the Docker image and its release job. A container cannot move a pointer, so the
  image is only a packaging check; taking it out of the pipeline is a separate change.
- Publishing by hand. `release.yml` publishes 0.1.0 to PyPI when this merges to `main`, if the
  repository is armed (`RELEASE_ENABLED=true`, PyPI trusted publisher; `docs/RELEASING.md`).

## Behaviour changes from 0.0.9

Listed in `CHANGELOG.md` under 0.1.0: the `run` subcommand, the first action after one delay,
a manual stop that stays stopped, Linux tab keys, named refusals with exit codes 2 and 4, and
a desktop failure shown as an error state.

## Prior work

- `openspec/changes/0005-one-template-every-surface/`: one public API behind every adapter.
- `openspec/changes/0007-terminal-ui/`: the Textual adapter, the two themes and `docs/TUI.md`.
- The project has no context-lake pages; nothing is claimed against one.
