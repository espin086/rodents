"""The standard colors: one place, two themes, readable on every layer."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from textual.theme import Theme

from rodents.tui import theme as house
from rodents.tui.app import TuiApp

TUI = Path(house.__file__).parent
LAYERS = ("background", "surface", "panel")
TEXT_ROLES = ("foreground", "primary", "secondary", "accent", "success", "warning", "error")
# WCAG 2.1 success criterion 1.4.3 (AA) for normal text.
MIN_CONTRAST = 4.5
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")


def _luminance(color: str) -> float:
    """Relative luminance, WCAG 2.1: 0.2126 R + 0.7152 G + 0.0722 B over linearized sRGB."""
    channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast(a: str, b: str) -> float:
    """Contrast ratio, WCAG 2.1: (L1 + 0.05) / (L2 + 0.05) with L1 the lighter color."""
    lighter, darker = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def test_the_contrast_formula_matches_known_answers() -> None:
    assert _contrast("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert _contrast("#777777", "#FFFFFF") == pytest.approx(4.48, abs=0.01)
    assert _contrast("#123456", "#123456") == pytest.approx(1.0)


@pytest.mark.parametrize("theme", house.THEMES, ids=lambda t: t.name)
def test_every_role_is_set(theme: Theme) -> None:
    """Scenario: Both themes define every role."""
    for role in (*LAYERS, *TEXT_ROLES):
        assert HEX.fullmatch(getattr(theme, role) or ""), f"{theme.name} has no {role}"


def test_there_is_one_dark_and_one_light_theme_with_the_same_variables() -> None:
    """Scenario: Both themes define every role."""
    assert [t.dark for t in house.THEMES] == [True, False]
    assert [t.name for t in house.THEMES] == [house.DARK, house.LIGHT]
    assert house.HOUSE_DARK.variables.keys() == house.HOUSE_LIGHT.variables.keys()


@pytest.mark.parametrize("theme", house.THEMES, ids=lambda t: t.name)
@pytest.mark.parametrize("role", TEXT_ROLES)
@pytest.mark.parametrize("layer", LAYERS)
def test_text_roles_are_readable_on_every_layer(theme: Theme, role: str, layer: str) -> None:
    """Scenario: Text colors meet WCAG AA on every layer."""
    ratio = _contrast(getattr(theme, role), getattr(theme, layer))
    assert ratio >= MIN_CONTRAST, f"{theme.name}: {role} on {layer} is {ratio:.2f} to 1"


def test_the_stylesheet_names_no_color_of_its_own() -> None:
    """Scenario: Colors are declared in one module."""
    for sheet in sorted(TUI.glob("*.tcss")):
        declarations = [
            line.split(":", 1)[1] for line in sheet.read_text().splitlines() if ":" in line
        ]
        literal = [d.strip() for d in declarations if HEX.search(d) or "rgb(" in d or "hsl(" in d]
        assert not literal, f"{sheet.name} hard-codes a color: {literal}"


def test_the_app_code_names_no_color_of_its_own() -> None:
    """Scenario: Colors are declared in one module."""
    assert not HEX.findall((TUI / "app.py").read_text())


def test_the_app_registers_both_themes_and_no_inline_css() -> None:
    """Scenario: Colors are declared in one module."""
    app = TuiApp()
    assert {house.DARK, house.LIGHT} <= set(app.available_themes)
    assert TuiApp.CSS == ""
    assert (TUI / str(TuiApp.CSS_PATH)).is_file()
