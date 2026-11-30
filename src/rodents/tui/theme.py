"""The standard colors for every terminal screen. Change a color here and nowhere else.

Two themes share one set of roles, so a screen styled with ``$primary`` or ``$surface`` works
in both. Every text role reaches a WCAG contrast ratio of at least 4.5 to 1 on the background,
surface and panel layers; ``tests/tui/test_theme.py`` fails a color that does not.

Roles:

- ``background``, ``surface``, ``panel``: three layers, from the page to a raised element.
- ``foreground``: body text.
- ``primary``: the brand color. Focus rings, titles, the main button.
- ``secondary``: key hints, links, the cursor.
- ``accent``: one point of emphasis per screen at most.
- ``success``, ``warning``, ``error``: state only, never decoration.
"""

from __future__ import annotations

from textual.theme import Theme

DARK = "house-dark"
LIGHT = "house-light"

HOUSE_DARK = Theme(
    name=DARK,
    dark=True,
    background="#0B0E14",
    surface="#131825",
    panel="#1D2434",
    foreground="#D9DEEA",
    primary="#8B9BFF",
    secondary="#2DD4E8",
    accent="#F472B6",
    success="#3DD68C",
    warning="#F5B544",
    error="#FF6B7A",
    variables={
        "border": "#8B9BFF",
        "border-blurred": "#2B3448",
        "block-cursor-background": "#8B9BFF",
        "block-cursor-foreground": "#0B0E14",
        "block-cursor-text-style": "bold",
        "button-color-foreground": "#0B0E14",
        "footer-background": "#131825",
        "footer-key-foreground": "#2DD4E8",
        "footer-description-foreground": "#D9DEEA",
        "input-cursor-background": "#2DD4E8",
        "input-cursor-foreground": "#0B0E14",
        "input-selection-background": "#8B9BFF 35%",
        "link-color": "#2DD4E8",
        "scrollbar": "#2B3448",
        "scrollbar-hover": "#3A4560",
        "scrollbar-active": "#8B9BFF",
        "scrollbar-background": "#0B0E14",
    },
)

HOUSE_LIGHT = Theme(
    name=LIGHT,
    dark=False,
    background="#F5F6FA",
    surface="#FFFFFF",
    panel="#E7EAF3",
    foreground="#1A1F2E",
    primary="#3F4FD9",
    secondary="#0A7388",
    accent="#B8246F",
    success="#0E7541",
    warning="#8A5800",
    error="#C22538",
    variables={
        "border": "#3F4FD9",
        "border-blurred": "#C9CEDD",
        "block-cursor-background": "#3F4FD9",
        "block-cursor-foreground": "#FFFFFF",
        "block-cursor-text-style": "bold",
        "button-color-foreground": "#FFFFFF",
        "footer-background": "#E7EAF3",
        "footer-key-foreground": "#0A7388",
        "footer-description-foreground": "#1A1F2E",
        "input-cursor-background": "#0A7388",
        "input-cursor-foreground": "#FFFFFF",
        "input-selection-background": "#3F4FD9 25%",
        "link-color": "#0A7388",
        "scrollbar": "#C9CEDD",
        "scrollbar-hover": "#AEB5C9",
        "scrollbar-active": "#3F4FD9",
        "scrollbar-background": "#F5F6FA",
    },
)

THEMES = (HOUSE_DARK, HOUSE_LIGHT)
