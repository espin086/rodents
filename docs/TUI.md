# Terminal UI

`rodents tui` opens a full-screen terminal app built on
[Textual](https://textual.textualize.io/). It is the main way to run rodents: set the options,
start and stop with a key, and watch the status. It calls the same public functions as the
CLI, the HTTP API and the MCP server.

Why a screen: a form with visible state and key hints is easier to trust than a list of flags
for a tool that takes over your pointer. You can see at a glance whether it is moving, and one
key stops it. The colors, spacing and keys come from
[project-template](https://github.com/espin086/project-template), so its other projects look
related.

![The terminal UI in the dark theme](assets/tui-dark.svg)

![The terminal UI in the light theme](assets/tui-light.svg)

## Run it

```bash
rodents tui            # dark theme
rodents tui --light    # light theme
```

It needs an interactive terminal and a graphical session. On macOS, allow the terminal under
Privacy & Security, Accessibility.

| Key | Does |
|---|---|
| Ctrl+R | Start: apply the settings in the form, then move the mouse |
| Ctrl+S | Stop moving the mouse |
| F5 | Start when stopped, stop when started |
| Enter | Apply the settings without starting |
| Ctrl+L | Put the default settings back in the form |
| Ctrl+T | Switch between the dark and light theme |
| Ctrl+P | Open the command palette |
| F1 | Show the key list |
| Ctrl+Q | Stop and quit |

Every key works while a field has the focus: none of them is a key the text field uses for
editing, and a test holds that. The Start, Stop and Apply buttons do the same as their keys.

## What the screen shows

- **Status card.** Its border title is the state: `Stopped`, `Active`, `Waiting` (started,
  but outside working hours) or `Error` (the desktop refused, for example PyAutoGUI's
  fail-safe after the pointer hit a corner). Below it, the number of actions and the last one.
  It refreshes twice a second.
- **Settings card.** Delay mean, delay standard deviation and move duration in seconds, the
  working hours as 24-hour `HH:MM`, and two switches: only in working hours, and switch
  browser tabs. Start reads the form, so there is no separate save step.
- **Notice card.** The result of the last key: done, or the reason a setting was refused. A
  refused setting changes nothing and starts nothing. Stop never reads the form, so a bad
  field cannot block it.

The first action comes one delay after Start, which leaves time to bring the browser to the
front. To stop, come back to the terminal and press Ctrl+S. To stop from another window, use
`rodents run` instead, which binds a system-wide hotkey (see the README).

## Where things live

| File | Holds | Rule |
|---|---|---|
| `src/rodents/tui/theme.py` | The two themes: every color, once | The only file with a hex color |
| `src/rodents/tui/app.tcss` | Layout, spacing, borders | Uses `$variables` only |
| `src/rodents/tui/app.py` | Widgets, key bindings, event handlers | Calls the package root; no logic |
| `tests/tui/` | Headless tests | No terminal, no network, no test plugin |

## Standard colors

Two themes, `house-dark` and `house-light`, share one set of roles. Style a widget by role and it
works in both.

| Role | Variable | Dark | Light | Use it for |
|---|---|---|---|---|
| Background | `$background` | `#0B0E14` | `#F5F6FA` | The page |
| Surface | `$surface` | `#131825` | `#FFFFFF` | Cards |
| Panel | `$panel` | `#1D2434` | `#E7EAF3` | Inputs, modals, anything raised above a card |
| Foreground | `$foreground` | `#D9DEEA` | `#1A1F2E` | Body text |
| Primary | `$primary` | `#8B9BFF` | `#3F4FD9` | Brand: titles, focus rings, the main button |
| Secondary | `$secondary` | `#2DD4E8` | `#0A7388` | Key hints, links, the cursor |
| Accent | `$accent` | `#F472B6` | `#B8246F` | One point of emphasis per screen at most |
| Success | `$success` | `#3DD68C` | `#0E7541` | A completed action |
| Warning | `$warning` | `#F5B544` | `#8A5800` | Needs attention, not broken |
| Error | `$error` | `#FF6B7A` | `#C22538` | A refusal or a failure |

Every text role in the table reaches a contrast ratio of at least 4.5 to 1 (WCAG 2.1 AA for
normal text) on all three layers, in both themes. `tests/tui/test_theme.py` computes the ratio
for each of the 42 pairs and fails a color that falls short, so a rebrand cannot ship
unreadable text.

Textual derives the rest from these: `$primary-darken-1` to `-3`, `$primary-lighten-1` to `-3`,
`$primary-muted`, `$text-muted`, `$text-disabled`. Use those before adding a color.

To rebrand a project, change the hex values in `theme.py`. Nothing else needs to move.

## Look and feel

- **The card is the unit of layout.** A rounded border, a title on the border, padding `1 2`,
  one blank row between cards, 76 cells wide at most and centered. Give a new block the `card`
  class.
- **Three layers.** Page on `$background`, cards on `$surface`, controls and modals on `$panel`.
  Depth comes from the layer, never from a new color.
- **Focus is always visible.** A blurred border is `$border-blurred`; the focused card and
  control turn `$border` (the primary color).
- **State colors carry meaning only.** Green is a result, red is a refusal. Neither is used for
  decoration, and every state also changes the border title, so color is never the only signal.
- **One hero per screen** names the app. One primary button per card.
- **Every key is in the footer** with a short verb, and F1 lists them all.

## Practices

1. **Adapters hold no logic.** A handler reads a widget, calls a function from the package
   root and shows the answer. `tests/architecture/test_adapters.py` applies the same limits as
   the other adapters: no loops, no arithmetic, at most 12 statements per function, no import
   from `core/`.
2. **Never block the event loop.** Anything that calls the library runs in a worker:
   `@work(thread=True, exclusive=True)`, with the result posted back through
   `call_from_thread`. `exclusive=True` cancels the previous run when the user submits again.
3. **Styles in `.tcss`, loaded with `CSS_PATH`.** No inline `CSS` string, no `styles.x = ...`
   in Python. State is a CSS class (`-ok`, `-error`) that Python adds or removes.
4. **Colors in one module.** A hex value outside `theme.py` fails a test.
5. **User text is never markup.** Widgets that show input or library output are built with
   `markup=False`, so a name like `[bold]` is shown as typed and cannot break the screen.
6. **Errors are a state, not a crash.** A `ValueError` from the library goes to the result card
   and the app keeps running.
7. **Keys are declared, described and discoverable.** Each is a `Binding` with a description.
   Bindings that must work while a field has focus use Ctrl or a function key, because a
   focused input takes plain letters.
8. **Focus starts where the user types.** `AUTO_FOCUS` names the first field.
9. **Secondary views are screens.** Help is a `ModalScreen` closed with Escape, not a widget
   that is shown and hidden.
10. **Test headless.** `App.run_test()` gives a pilot that presses keys and clicks. The tests
    run it under `asyncio.run`, so no async test plugin is needed. After an action that starts
    a worker: `await pilot.pause()`, then `await app.workers.wait_for_complete()`.
11. **Trace actions, not input.** One span per action (`tui.start`) with the surface and the
    action name. The settings are never an attribute.
12. **Respect the terminal.** Textual turns the app monochrome when `NO_COLOR` is set. Check a
    new screen at 80 by 24 as well as full size.

## Add a control for a new public function

1. Add the function to `core/` and export it from the package root (`__all__`).
2. Add its widgets in `compose()`, a handler that passes the input to a worker, and a worker
   that calls the function. `run_command` and the `COMMANDS` table already do this for the
   five functions; add a row.
3. Add a test in `tests/tui/test_app.py` that drives it with the pilot.

`tests/architecture/test_adapters.py` fails until every public callable is on every surface or
listed in `ADAPTER_EXEMPTIONS` with a reason.

## Develop

```bash
uv run textual run --dev src/rodents/tui/app.py:TuiApp   # live CSS reload
uv run textual console                                            # print() and logs
```

Both need `textual-dev`, which is not a dependency of the template: `uv pip install textual-dev`.

Refresh the screenshots above after a visual change with `App.save_screenshot()` under
`run_test()`.

## Further reading

Textual's own guide: [design and themes](https://textual.textualize.io/guide/design/),
[workers](https://textual.textualize.io/guide/workers/),
[testing](https://textual.textualize.io/guide/testing/),
[screens](https://textual.textualize.io/guide/screens/). The API names on this page were
checked against the installed Textual 8.2.8.
