"""Settings are checked in one place, against known answers."""

from __future__ import annotations

from datetime import time

import pytest

from rodents.core.config import Config, make_config, parse_clock


def test_defaults_are_the_ones_rodents_always_had() -> None:
    """Scenario: The defaults match the first version."""
    assert make_config() == Config(
        delay_mean=12.0,
        delay_std_dev=6.0,
        move_duration=0.5,
        start_time="09:00",
        end_time="18:00",
        working_hours_only=True,
        switch_tabs=True,
    )


def test_numbers_may_arrive_as_text() -> None:
    """Scenario: A terminal field holds text."""
    config = make_config(" 10 ", "2.5", "0", "9:05", "17:30", False, False)
    assert (config.delay_mean, config.delay_std_dev, config.move_duration) == (10.0, 2.5, 0.0)
    assert (config.start_time, config.end_time) == ("09:05", "17:30")
    assert not config.working_hours_only and not config.switch_tabs


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"delay_mean": "abc"}, "delay mean must be a number, got 'abc'"),
        ({"delay_mean": ""}, "delay mean must be a number, got ''"),
        ({"delay_mean": 0}, "delay mean must be greater than 0 seconds, got 0"),
        ({"delay_mean": "nan"}, "delay mean must be a finite number, got 'nan'"),
        ({"delay_std_dev": -1}, "delay standard deviation must be at least 0 seconds, got -1"),
        ({"move_duration": "-0.5"}, "move duration must be at least 0 seconds, got -0.5"),
        ({"start_time": "9am"}, "start time must be HH:MM in 24-hour time, got '9am'"),
        ({"end_time": "24:00"}, "end time must be between 00:00 and 23:59, got '24:00'"),
        ({"end_time": "12:5"}, "end time must be HH:MM in 24-hour time, got '12:5'"),
    ],
)
def test_a_bad_setting_is_named(kwargs: dict[str, object], message: str) -> None:
    """Scenario: A setting that cannot be used is refused by name."""
    with pytest.raises(ValueError) as refused:
        make_config(**kwargs)  # type: ignore[arg-type]
    assert str(refused.value) == message


def test_parse_clock_known_answers() -> None:
    assert parse_clock("00:00", "t") == time(0, 0)
    assert parse_clock("23:59", "t") == time(23, 59)
    assert parse_clock(" 7:30 ", "t") == time(7, 30)
