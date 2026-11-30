# tui-adapter: spec delta (0007)

## ADDED Requirements

### Requirement: A thin terminal UI over the public API

The package SHALL provide `build_app()` in `<pkg>.tui.app`, installed by the `tui` extra and
built on Textual, that exposes every public callable and holds no logic.

#### Scenario: A submitted name shows the library's answer
- **WHEN** a user types `JJ` in the name field and presses Enter
- **THEN** the result card SHALL show `greet("JJ")`
- **AND** the result card SHALL be in the success state

#### Scenario: The button and the Enter key share one handler
- **WHEN** a user types `Ada` and clicks the Greet button
- **THEN** the result card SHALL show `greet("Ada")`

#### Scenario: Invalid input is an error state, not a crash
- **WHEN** a user submits a blank name
- **THEN** the result card SHALL show the `ValueError` message in the error state
- **AND** the app SHALL keep running and accept the next submission

#### Scenario: Text that looks like markup is shown as typed
- **WHEN** a user submits `[bold]JJ[/nope]`
- **THEN** the result card SHALL show `greet("[bold]JJ[/nope]")` unchanged

#### Scenario: Clear returns the screen to its first state
- **WHEN** a user presses Ctrl+L after a result
- **THEN** the field SHALL be empty and focused and the result card SHALL leave the success state

#### Scenario: Help is a modal screen
- **WHEN** a user presses F1
- **THEN** a modal screen SHALL list the keys
- **AND** Escape SHALL close it

#### Scenario: Every key the app binds is discoverable
- **WHEN** the app's bindings are listed
- **THEN** each SHALL have a description shown in the footer

#### Scenario: An action is traced and its input is not recorded
- **WHEN** a user submits a name
- **THEN** one span named `tui.greet` SHALL be opened with `surface` and `tui.action` only

### Requirement: Standard colors in one module

`<pkg>.tui.theme` SHALL define one dark and one light theme with the same roles, and no other
file in the adapter SHALL declare a color.

#### Scenario: Both themes define every role
- **WHEN** the themes are inspected
- **THEN** each SHALL set background, surface, panel, foreground, primary, secondary, accent,
  success, warning and error
- **AND** both SHALL define the same variable keys

#### Scenario: Text colors meet WCAG AA on every layer
- **WHEN** the contrast of each text role against background, surface and panel is computed
- **THEN** each ratio SHALL be at least 4.5 to 1 in both themes

#### Scenario: Colors are declared in one module
- **WHEN** the stylesheet and the app module are read
- **THEN** neither SHALL contain a literal color
- **AND** the app SHALL load its styles from a `.tcss` file and register both themes

#### Scenario: One key switches between the two standard themes
- **WHEN** a user presses Ctrl+T
- **THEN** the app SHALL switch from the dark theme to the light theme, and back on the next press

### Requirement: The CLI opens the terminal UI

`<cli> tui` SHALL build the app and run it.

#### Scenario: The command opens the app
- **WHEN** `<cli> tui` runs with the `tui` extra installed
- **THEN** the app SHALL start in the dark theme

#### Scenario: The light theme can be chosen at start
- **WHEN** `<cli> tui --light` runs
- **THEN** the app SHALL start in the light theme

#### Scenario: The extra is missing
- **WHEN** `<cli> tui` runs in an environment without the `tui` extra
- **THEN** it SHALL exit with code 3
- **AND** stderr SHALL name the extra and give the exact install command for uv and for pip
