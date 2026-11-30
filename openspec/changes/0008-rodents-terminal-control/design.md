# 0008: Design

## One jiggler per process, functions at the root

Every adapter exposes every public callable, so the public API is five functions, not a class: `configure`, `start`, `stop`,
`toggle`, `status`. They drive one shared `Jiggler`, built on first use in `service.py`. A
process has one pointer, so one jiggler is the honest model. `service.install()` swaps it;
`tests/conftest.py` uses that to give every test a fake desktop.

`Config`, `Status` and `DesktopError` are exported as types and listed in
`ADAPTER_EXEMPTIONS`: they are what the functions take, return and raise, not operations.

## Where the thread lives

`core/` stays pure: no clock, no thread, no sleep. It answers three questions from plain
data: is this setting usable, is now inside working hours, what is the next action and delay.
`engine.py` owns the thread and asks `core/` those questions with an injected clock and random
source. The architecture test forbids `threading`, `time` and the engine modules in `core/`.

## Wait first, then act

The loop waits one delay before the first action. In 0.0.9 the first action was immediate,
which was fine when the terminal sat behind the browser. Started from a screen in the focused
terminal, an immediate Ctrl+Tab would go to the terminal itself.

## Stop means stopped

0.0.9 tracked a "manually stopped" flag that the next working-hours window cleared. With a
screen that shows the state, a simpler rule reads better: started or stopped is the user's
choice, and `waiting` is a started jiggler outside its hours. Stop never restarts on its own.

## Keys

Ctrl+R (run) and Ctrl+S (stop) are the pair; F5 flips. All three bubble past a focused
`Input`, whose own bindings (Ctrl+A, E, D, K, U, W, X, C, V) are avoided; a test compares the
two sets. Start reads the form, so configure-and-start is one key. Stop passes no settings, so
a field with a typo cannot block it.

## Failures are a state

A driver error in the loop (PyAutoGUI's corner fail-safe, a lost display) ends the thread and
is kept as the `error` state until the next start. `start()` on a machine without a desktop
raises `DesktopError`: exit 4 on the CLI and a red notice card in the terminal UI.

## Kept from the template unchanged

The harness, hooks, gates, release pipeline, telemetry module, themes and stylesheet rules.
Template-only tests (`test_rename.py`, `test_unification_table.py`) are removed with the
script and the claim they checked.

## No HTTP API, no MCP server

The first pass kept the template's `rest/` and `mcp_server/` adapters. The maintainer asked for
them to go: a mouse jiggler is driven by the person at the machine, and a network or agent
surface that moves the pointer is reach nobody asked for. The telemetry module loses its
FastAPI hook and the `http.*` and `mcp.tool` attributes with them.

## Late answers are dropped

The status poll and every command run in worker threads and post back to the event loop. One
can land after the screen has started closing, when its card no longer exists. On macOS CI
that raised `NoMatches` in the worker and failed the app at exit (issue #23). `show_status`
and `show_notice` return when their card is gone: there is nowhere left to draw.
