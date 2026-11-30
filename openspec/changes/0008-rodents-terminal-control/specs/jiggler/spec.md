# jiggler: spec delta (0008)

## ADDED Requirements

### Requirement: Settings are checked once, by name

The library SHALL build the configuration in `core/config.py` from raw values and refuse an
unusable one with a `ValueError` that names the setting.

#### Scenario: The defaults match the first version
- **WHEN** no setting is given
- **THEN** the delay mean SHALL be 12 s, its standard deviation 6 s, the move duration 0.5 s
- **AND** the working hours SHALL be 09:00 to 18:00, with tab switching on

#### Scenario: A terminal field holds text
- **WHEN** a number arrives as text such as `" 10 "`
- **THEN** it SHALL be read as the number 10

#### Scenario: A setting that cannot be used is refused by name
- **WHEN** a setting is not a number, is negative, or a time is not 24-hour `HH:MM`
- **THEN** a `ValueError` SHALL name the setting and quote the value
- **AND** the current configuration SHALL not change

### Requirement: Working hours bound the movement

A started jiggler SHALL act only inside the working-hours window unless the window is turned off.

#### Scenario: A window on one day includes both ends
- **WHEN** the window is 09:00 to 18:00
- **THEN** 09:00 and 18:00 SHALL be inside and 08:59 and 18:01 outside

#### Scenario: A window may cross midnight
- **WHEN** the window is 22:00 to 06:00
- **THEN** 23:59 and 06:00 SHALL be inside and 12:00 outside

#### Scenario: A started jiggler waits outside working hours
- **WHEN** the jiggler is started outside the window
- **THEN** its state SHALL be `waiting` and the desktop SHALL not be touched
- **AND** it SHALL begin acting when the window opens

#### Scenario: Each state reads as a sentence
- **WHEN** the status is built for `stopped`, `active`, `waiting` or `error`
- **THEN** it SHALL carry a title, a one-sentence summary and the action count

### Requirement: Actions and delays are random and bounded

The next action and delay SHALL be drawn from a supplied random source by `core/moves.py`.

#### Scenario: The pointer target favours the middle of the screen
- **WHEN** a move is drawn for a 1920 by 1080 screen
- **THEN** x SHALL come from N(960, 320) and y from N(540, 180)

#### Scenario: A draw off the screen is pulled back onto it
- **WHEN** a draw falls outside the screen
- **THEN** it SHALL be clamped to the nearest edge pixel

#### Scenario: With tab switching on, three actions are equally likely
- **WHEN** tab switching is on
- **THEN** the action SHALL be chosen uniformly from next tab, move and previous tab

#### Scenario: Tab switching can be turned off
- **WHEN** tab switching is off
- **THEN** every action SHALL be a pointer move

#### Scenario: Delays are drawn from N(mean, std_dev) and clamped at zero
- **WHEN** a delay is drawn
- **THEN** it SHALL be `max(0, N(mean, std_dev))`

### Requirement: Start, stop and toggle one shared jiggler

The package root SHALL export `configure`, `start`, `stop`, `toggle` and `status`, each
returning the status, all driving one jiggler per process.

#### Scenario: Start moves the mouse and stop ends it
- **WHEN** `start()` is called inside working hours
- **THEN** the desktop SHALL receive actions until `stop()` returns
- **AND** none after it

#### Scenario: The first action comes after one delay
- **WHEN** the jiggler starts
- **THEN** it SHALL wait one delay before its first action

#### Scenario: Toggle starts a stopped jiggler and stops a started one
- **WHEN** `toggle()` is called twice
- **THEN** the state SHALL go to `active` and back to `stopped`

#### Scenario: Settings applied while started take effect from the next action
- **WHEN** `configure()` is called while the jiggler is started
- **THEN** actions chosen after it SHALL follow the new settings without a restart

#### Scenario: Every surface drives the same jiggler
- **WHEN** the HTTP API or the MCP server configures, starts, toggles and stops
- **THEN** `status()` in the same process SHALL report each change

### Requirement: A desktop that cannot be driven is reported, not a crash

Desktop libraries SHALL be imported only in `data/adapters/`, on first use, and every failure
SHALL surface as `DesktopError`.

#### Scenario: A machine without a desktop refuses to start
- **WHEN** `start()` runs where the pointer cannot be controlled
- **THEN** it SHALL raise `DesktopError` and the state SHALL stay `stopped`
- **AND** the CLI SHALL exit 4, HTTP SHALL answer 503, MCP SHALL return a tool error and the
  terminal UI SHALL show the message in its notice card

#### Scenario: A failure on the desktop stops the jiggler and is reported
- **WHEN** an action fails while the jiggler is started
- **THEN** the jiggler SHALL stop and the state SHALL be `error` with the message
- **AND** the next `start()` SHALL clear it

#### Scenario: The tab keys follow the operating system
- **WHEN** the driver switches tabs
- **THEN** it SHALL press Command+Shift+[ and ] on macOS and Ctrl+Tab and Ctrl+Shift+Tab elsewhere

### Requirement: The command line runs the jiggler in the foreground

`rodents run` SHALL configure, start, report and stop.

#### Scenario: The run command starts the jiggler with its options
- **WHEN** `rodents run` is given options
- **THEN** it SHALL apply them, start, and stop the jiggler when the command returns

#### Scenario: The flags of the first version still work
- **WHEN** `--delay_mean`, `--delay_std_dev` or `--move_duration` is given
- **THEN** it SHALL be read as its hyphenated form

#### Scenario: The command line reports status changes until interrupted
- **WHEN** the status changes while `run` is watching
- **THEN** one line SHALL be printed per change

#### Scenario: The global hotkey is unavailable
- **WHEN** the system-wide hotkey cannot be bound
- **THEN** `run` SHALL say so and carry on
