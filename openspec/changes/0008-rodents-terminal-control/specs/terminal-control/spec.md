# terminal-control: spec delta (0008)

## ADDED Requirements

### Requirement: The terminal UI sets, starts and stops the jiggler by key

`rodents tui` SHALL open a Textual app with a status card, the settings as a form and a
notice card, and SHALL drive the jiggler through the public functions only.

#### Scenario: The command opens the app
- **WHEN** a user runs `rodents tui` or `rodents tui --light`
- **THEN** the app SHALL start in the dark or the light theme

#### Scenario: The extra is missing
- **WHEN** the terminal UI module cannot be imported
- **THEN** the command SHALL exit 3 and print the install lines

#### Scenario: The form opens with the defaults
- **WHEN** the app starts
- **THEN** every field SHALL hold its default, the status card SHALL read `Stopped`
- **AND** the focus SHALL be on the first field

#### Scenario: One key starts with the settings in the form and one key stops
- **WHEN** a user edits the form and presses Ctrl+R
- **THEN** the settings SHALL be applied and the jiggler started
- **AND** Ctrl+S SHALL stop it

#### Scenario: One key flips between started and stopped
- **WHEN** a user presses F5
- **THEN** a stopped jiggler SHALL start with the form's settings and a started one SHALL stop
- **AND** a field that cannot be used SHALL not block the stop

#### Scenario: The buttons and the keys share their handlers
- **WHEN** a user clicks Start, Stop or Apply
- **THEN** the effect SHALL be that of Ctrl+R, Ctrl+S or Enter

#### Scenario: Enter applies the settings without starting
- **WHEN** a user presses Enter in a field
- **THEN** the settings SHALL be applied and the state SHALL not change

#### Scenario: Defaults return to the form on one key
- **WHEN** a user presses Ctrl+L
- **THEN** every field SHALL hold its default and nothing SHALL be applied

#### Scenario: Quitting stops the movement
- **WHEN** the app exits
- **THEN** the jiggler SHALL be stopped

### Requirement: The screen always shows the truth

The status card SHALL follow the jiggler's state, and a refusal SHALL be shown as a state,
never as a crash.

#### Scenario: The status card follows the jiggler
- **WHEN** the jiggler's state or action count changes
- **THEN** the status card SHALL show it within a second, with no key pressed
- **AND** the state SHALL be both a color and the card's border title

#### Scenario: A late answer while the screen closes is dropped
- **WHEN** a status refresh or a command result arrives after the cards are gone
- **THEN** it SHALL be dropped and the app SHALL exit without an error

#### Scenario: Invalid input is an error state, not a crash
- **WHEN** a user starts with a setting that cannot be used
- **THEN** the notice card SHALL show the message in the error state and nothing SHALL start
- **AND** the app SHALL keep running and accept the next key

#### Scenario: Text that looks like markup is shown as typed
- **WHEN** a field holds `[bold]1[/nope]`
- **THEN** the message SHALL quote it unchanged

### Requirement: Keys are discoverable and safe

Every key binding SHALL be listed on screen and SHALL work while a text field has the focus.

#### Scenario: Every key the app binds is discoverable
- **WHEN** the app's bindings are listed
- **THEN** each SHALL have a description in the footer and a line in the F1 help

#### Scenario: The keys work while a field has the focus
- **WHEN** the app's bindings are compared with the text field's editing keys
- **THEN** none SHALL be shared

#### Scenario: Help is a modal screen
- **WHEN** a user presses F1
- **THEN** a modal screen SHALL list the keys and Escape SHALL close it

#### Scenario: One key switches between the two standard themes
- **WHEN** a user presses Ctrl+T
- **THEN** the theme SHALL switch between `house-dark` and `house-light`

#### Scenario: The light theme can be chosen at start
- **WHEN** the app is built with `light=True`
- **THEN** it SHALL start in `house-light`

#### Scenario: An action is traced and its input is not recorded
- **WHEN** a user starts and stops
- **THEN** one `tui.start` and one `tui.stop` span SHALL be made, with no setting as an attribute
