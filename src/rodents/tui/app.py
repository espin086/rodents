"""Terminal UI adapter over Textual: set the options, then start and stop with a key.

No logic here. Colors live in ``theme.py`` and layout in ``app.tcss``. Practices: ``docs/TUI.md``.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, ClassVar

from textual import on, work
from textual.app import App, ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.css.query import NoMatches
from textual.screen import ModalScreen
from textual.widgets import Button, Footer, Header, Input, Label, Static, Switch

from rodents import (
    Config,
    DesktopError,
    Status,
    __version__,
    configure,
    start,
    status,
    stop,
    telemetry,
    toggle,
)
from rodents.tui.theme import DARK, HOUSE_DARK, HOUSE_LIGHT, LIGHT

HELP = """\
Ctrl+R     Apply the settings and start
Ctrl+S     Stop moving the mouse
F5         Start when stopped, stop when started
Enter      Apply the settings without starting
Ctrl+L     Put the defaults back in the form
Ctrl+T     Switch the dark and light theme
Ctrl+P     Open the command palette
F1         Show this help
Ctrl+Q     Stop and quit

The first action comes one delay after Start, so
you have time to bring the browser to the front.
Come back to this window to press a key."""

HINT = "Ctrl+R starts, Ctrl+S stops, Enter applies the settings. F1 lists every key."
POLL_SECONDS = 0.5
DEFAULTS = Config()
STARTED = ("active", "waiting")
Settings = dict[str, Any]


def _apply(settings: Settings) -> Status:
    return configure(**settings)


def _start(settings: Settings) -> Status:
    configure(**settings)
    return start()


def _stop(_settings: Settings) -> Status:
    return stop()


def _toggle(settings: Settings) -> Status:
    """Stop when started. When stopped, apply the form first, as Start does."""
    return toggle() if status().state in STARTED else _start(settings)


COMMANDS: dict[str, Callable[[Settings], Status]] = {
    "apply": _apply,
    "start": _start,
    "stop": _stop,
    "toggle": _toggle,
}


class HelpScreen(ModalScreen[None]):
    """The key list, over the page. Escape closes it."""

    BINDINGS: ClassVar[list[BindingType]] = [Binding("escape,f1", "dismiss", "Close")]

    def compose(self) -> ComposeResult:
        yield Static(HELP, id="help", markup=False)

    def on_mount(self) -> None:
        panel = self.query_one("#help", Static)
        panel.border_title = "Keys"
        panel.border_subtitle = "Esc to close"


class Hero(Vertical):
    """The block that names the app. One per screen."""

    def compose(self) -> ComposeResult:
        yield Label(TuiApp.TITLE, id="hero-title")
        yield Label("Human-looking mouse moves that keep this computer awake.", id="hero-tagline")


class Field(Vertical):
    """One labelled text field of the settings form."""

    def __init__(self, label: str, field_id: str, value: str) -> None:
        super().__init__(classes="field")
        self._label = label
        self._field_id = field_id
        self._value = value

    def compose(self) -> ComposeResult:
        yield Label(self._label, classes="field-label")
        yield Input(value=self._value, id=self._field_id)


class Toggle(Horizontal):
    """One labelled on/off setting of the form."""

    def __init__(self, label: str, switch_id: str, value: bool) -> None:
        super().__init__(classes="toggle")
        self._label = label
        self._switch_id = switch_id
        self._value = value

    def compose(self) -> ComposeResult:
        yield Switch(value=self._value, id=self._switch_id)
        yield Label(self._label, classes="toggle-label")


class TuiApp(App[None]):
    """The terminal screen: a status card, the settings form and the last result."""

    TITLE = "rodents"
    SUB_TITLE = f"v{__version__}"
    CSS_PATH = "app.tcss"
    AUTO_FOCUS = "#delay-mean"
    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("ctrl+r", "start", "Start"),
        Binding("ctrl+s", "stop", "Stop"),
        Binding("f5", "start_stop", "Start/Stop"),
        Binding("ctrl+l", "defaults", "Defaults"),
        Binding("ctrl+t", "toggle_theme", "Theme"),
        Binding("f1", "help", "Help"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.register_theme(HOUSE_DARK)
        self.register_theme(HOUSE_LIGHT)
        self.theme = DARK

    def compose(self) -> ComposeResult:
        yield Header()
        with VerticalScroll(id="page"):
            yield Hero(id="hero")
            yield Static("", id="status", classes="card", markup=False)
            with Vertical(id="form", classes="card"):
                yield Horizontal(
                    Field("Delay mean (s)", "delay-mean", f"{DEFAULTS.delay_mean:g}"),
                    Field("Delay std dev (s)", "delay-std-dev", f"{DEFAULTS.delay_std_dev:g}"),
                    Field("Move duration (s)", "move-duration", f"{DEFAULTS.move_duration:g}"),
                    classes="fields",
                )
                yield Horizontal(
                    Field("Work starts (HH:MM)", "start-time", DEFAULTS.start_time),
                    Field("Work ends (HH:MM)", "end-time", DEFAULTS.end_time),
                    classes="fields",
                )
                yield Horizontal(
                    Toggle("Only in working hours", "working-hours-only", True),
                    Toggle("Switch browser tabs", "switch-tabs", True),
                    classes="toggles",
                )
                yield Horizontal(
                    Button("Start", id="start", variant="primary"),
                    Button("Stop", id="stop"),
                    Button("Apply", id="apply"),
                    classes="actions",
                )
            yield Static(HINT, id="notice", classes="card", markup=False)
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#form").border_title = "Settings"
        self.query_one("#notice").border_title = "Keys"
        self.show_status(status())
        self.set_interval(POLL_SECONDS, self.poll)

    def settings(self) -> Settings:
        """Read the form as it is. Checking the values is the library's job."""
        return {
            "delay_mean": self.query_one("#delay-mean", Input).value,
            "delay_std_dev": self.query_one("#delay-std-dev", Input).value,
            "move_duration": self.query_one("#move-duration", Input).value,
            "start_time": self.query_one("#start-time", Input).value,
            "end_time": self.query_one("#end-time", Input).value,
            "working_hours_only": self.query_one("#working-hours-only", Switch).value,
            "switch_tabs": self.query_one("#switch-tabs", Switch).value,
        }

    @on(Input.Submitted)
    @on(Button.Pressed, "#apply")
    def action_apply(self) -> None:
        """Hand the form to the library without starting."""
        self.run_command("apply", self.settings())

    @on(Button.Pressed, "#start")
    def action_start(self) -> None:
        """Apply the form, then start."""
        self.run_command("start", self.settings())

    @on(Button.Pressed, "#stop")
    def action_stop(self) -> None:
        """Stop. The form is not read, so a bad field never blocks a stop."""
        self.run_command("stop", {})

    def action_start_stop(self) -> None:
        """Start when stopped, stop when started."""
        self.run_command("toggle", self.settings())

    @work(thread=True, exclusive=True, group="command")
    def run_command(self, name: str, settings: Settings) -> None:
        """Call the public API off the event loop and post the answer back to it."""
        try:
            with telemetry.span(f"tui.{name}", {"surface": "tui", "tui.action": name}):
                now = COMMANDS[name](settings)
        except (ValueError, DesktopError) as exc:
            self.call_from_thread(self.show_notice, str(exc), "-error", "Error")
        else:
            self.call_from_thread(self.show_notice, f"{name.capitalize()}: done.", "-ok", "Done")
            self.call_from_thread(self.show_status, now)

    @work(thread=True, exclusive=True, group="poll")
    def poll(self) -> None:
        """Ask the library for the status. The timer calls this twice a second."""
        self.call_from_thread(self.show_status, status())

    def show_status(self, now: Status) -> None:
        """Put the status in its card. The state is a CSS class and the border title."""
        try:
            card = self.query_one("#status", Static)
        except NoMatches:  # a poll that lands while the screen is closing has nowhere to draw
            return
        card.set_classes(f"card -{now.state}")
        card.border_title = now.title
        card.update(f"{now.summary}\n{now.detail}")

    def show_notice(self, text: str, state: str, title: str) -> None:
        """Put one result in the notice card. ``state`` is the CSS class that colors it."""
        try:
            notice = self.query_one("#notice", Static)
        except NoMatches:  # as in show_status: a late answer while the screen is closing
            return
        notice.set_classes(f"card {state}")
        notice.border_title = title
        notice.update(text)

    def action_defaults(self) -> None:
        """Put the default settings back in the form. Nothing is applied until asked."""
        self.query_one("#delay-mean", Input).value = f"{DEFAULTS.delay_mean:g}"
        self.query_one("#delay-std-dev", Input).value = f"{DEFAULTS.delay_std_dev:g}"
        self.query_one("#move-duration", Input).value = f"{DEFAULTS.move_duration:g}"
        self.query_one("#start-time", Input).value = DEFAULTS.start_time
        self.query_one("#end-time", Input).value = DEFAULTS.end_time
        self.query_one("#working-hours-only", Switch).value = DEFAULTS.working_hours_only
        self.query_one("#switch-tabs", Switch).value = DEFAULTS.switch_tabs
        self.show_notice("Defaults are back in the form. Enter applies them.", "", "Keys")

    def action_toggle_theme(self) -> None:
        """Switch between the two standard themes."""
        self.theme = LIGHT if self.theme == DARK else DARK

    def action_help(self) -> None:
        """Open the key list."""
        self.push_screen(HelpScreen())


def build_app(*, light: bool = False) -> TuiApp:
    """Build the app. Nothing runs until the caller calls ``run()``."""
    telemetry.setup()
    app = TuiApp()
    app.theme = LIGHT if light else DARK
    return app
