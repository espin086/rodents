"""What the jiggler does next, with the random source pinned."""

from __future__ import annotations

import random

from rodents.core.moves import Action, next_action, next_delay


class Scripted(random.Random):
    """A random source that returns what the test tells it to."""

    def __init__(self, choice_index: int = 0, gauss: list[float] | None = None) -> None:
        super().__init__(0)
        self._choice_index = choice_index
        self._gauss = list(gauss or [])
        self.gauss_calls: list[tuple[float, float]] = []

    def choice(self, seq):  # type: ignore[no-untyped-def,override]
        return seq[self._choice_index]

    def gauss(self, mu: float = 0.0, sigma: float = 1.0) -> float:
        self.gauss_calls.append((mu, sigma))
        return self._gauss.pop(0)


def test_a_move_is_drawn_around_the_screen_centre() -> None:
    """Scenario: The pointer target favours the middle of the screen."""
    rng = Scripted(choice_index=1, gauss=[700.4, 500.9])
    assert next_action(rng, 1920, 1080, True) == Action("move", 700, 500)
    assert rng.gauss_calls == [(960.0, 320.0), (540.0, 180.0)]


def test_a_move_is_clamped_to_the_screen() -> None:
    """Scenario: A draw off the screen is pulled back onto it."""
    assert next_action(Scripted(1, [-50.0, 5000.0]), 1920, 1080, True) == Action("move", 0, 1079)
    assert next_action(Scripted(1, [1920.0, -1.0]), 1920, 1080, True) == Action("move", 1919, 0)


def test_tab_switches_are_two_of_three_choices() -> None:
    """Scenario: With tab switching on, three actions are equally likely."""
    assert next_action(Scripted(0), 1920, 1080, True) == Action("next_tab")
    assert next_action(Scripted(2), 1920, 1080, True) == Action("previous_tab")


def test_without_tab_switching_every_action_is_a_move() -> None:
    """Scenario: Tab switching can be turned off."""
    rng = random.Random(7)
    kinds = {next_action(rng, 800, 600, False).kind for _ in range(200)}
    assert kinds == {"move"}


def test_every_action_stays_on_the_screen() -> None:
    rng = random.Random(11)
    for _ in range(2000):
        action = next_action(rng, 800, 600, True)
        assert 0 <= action.x <= 799 and 0 <= action.y <= 599


def test_delay_is_normal_and_never_negative() -> None:
    """Scenario: Delays are drawn from N(mean, std_dev) and clamped at zero."""
    rng = Scripted(gauss=[9.25, -3.0])
    assert next_delay(rng, 12.0, 6.0) == 9.25
    assert next_delay(rng, 12.0, 6.0) == 0.0
    assert rng.gauss_calls == [(12.0, 6.0), (12.0, 6.0)]


def test_descriptions() -> None:
    assert Action("move", 3, 4).description == "moved the pointer to (3, 4)"
    assert Action("next_tab").description == "switched to the next tab"
    assert Action("previous_tab").description == "switched to the previous tab"
