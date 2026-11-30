# 0007: Design

## D1. A fourth thin adapter

`tui/` sits beside `cli/`, `rest/` and `mcp_server/`. `app.py` imports the package root and is
held to the adapter limits in `tests/architecture/test_adapters.py`. It exposes `build_app()`,
which mirrors `create_app()` and `build_server()`: build, do not run.

## D2. Textual

Textual is the maintained Python framework for full-screen terminal apps, is typed (the repo
runs mypy strict), has a headless test driver, and has a theme system with named color roles.
The extra requires `textual>=8.2`, the version the API names were checked against (8.2.8).

## D3. Colors in one module

`theme.py` holds two `textual.theme.Theme` objects, `house-dark` and `house-light`, with the
same roles and the same variable keys. The stylesheet and the app code may not contain a hex
color; a test reads both files and fails one that does. The neutral name `house` survives
`scripts/rename.py`.

Contrast: each of foreground, primary, secondary, accent, success, warning and error against
each of background, surface and panel, in both themes, is at least 4.5 to 1 (WCAG 2.1 success
criterion 1.4.3). The test carries the WCAG formula and three known answers for it.

## D4. Layout in one stylesheet

`app.tcss`, loaded with `CSS_PATH`. The card (round border, border title, padding `1 2`, 76
cells at most) is the unit. State is a CSS class set from Python (`-ok`, `-error`).

## D5. The library runs in a worker

A handler passes the field's value to a thread worker (`@work(thread=True, exclusive=True)`),
which calls the public function and posts the answer back with `call_from_thread`. `greet` is
fast, but the template's job is to show the shape a slow call needs.

## D6. Tests without a plugin

`App.run_test()` is async. Each test wraps its steps in `asyncio.run`, so the dev group gains no
dependency. Snapshot tests are left out: they need `pytest-textual-snapshot` and a stored SVG
per test, which is a cost a project can take on when its screens settle.

## D7. Keys

Ctrl+L clear, Ctrl+T theme, F1 help; Ctrl+Q and Ctrl+P are Textual's own. All work while the
field has focus, which plain letters would not.
