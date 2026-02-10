import json
from pathlib import Path

import pytest

from habit_tracker.analytics import (
    habits_by_periodicity,
    longest_streak_for_habit,
    longest_streak_overall,
)
from habit_tracker.habit import Habit, habit_longest_streak, longest_streak


@pytest.fixture()
def fixture_habits():
    data = json.loads(Path("data/fixtures.json").read_text(encoding="utf-8"))
    return [Habit.from_dict(item) for item in data]


def test_longest_streak_daily():
    completions = [
        "2024-01-01T09:00:00",
        "2024-01-02T09:00:00",
        "2024-01-04T09:00:00",
    ]
    completions = [Habit.from_dict({
        "name": "Test",
        "task": "Task",
        "periodicity": "daily",
        "created_at": "2024-01-01T00:00:00",
        "completions": completions,
    }).completions][0]
    assert longest_streak(completions, "daily") == 2


def test_habits_by_periodicity(fixture_habits):
    daily = habits_by_periodicity(fixture_habits, "daily")
    weekly = habits_by_periodicity(fixture_habits, "weekly")
    assert len(daily) == 3
    assert len(weekly) == 2


def test_longest_streak_overall(fixture_habits):
    habit = longest_streak_overall(fixture_habits)
    assert habit.name == "Drink Water"
    assert habit_longest_streak(habit) == 28


def test_longest_streak_for_habit(fixture_habits):
    streak = longest_streak_for_habit(fixture_habits, "Gym")
    assert streak == 4


def test_longest_streak_for_habit_missing(fixture_habits):
    with pytest.raises(ValueError):
        longest_streak_for_habit(fixture_habits, "Missing")
