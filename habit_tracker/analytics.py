"""Functional analytics helpers for habits."""
from __future__ import annotations

from typing import Iterable, List, Optional

from .habit import Habit, habit_longest_streak


def list_habits(habits: Iterable[Habit]) -> List[Habit]:
    """Return all tracked habits."""
    return list(habits)


def habits_by_periodicity(habits: Iterable[Habit], periodicity: str) -> List[Habit]:
    """Return habits with the given periodicity."""
    return list(filter(lambda habit: habit.periodicity == periodicity, habits))


def longest_streak_overall(habits: Iterable[Habit]) -> Optional[Habit]:
    """Return the habit with the longest streak."""
    habits_list = list(habits)
    if not habits_list:
        return None
    return max(habits_list, key=habit_longest_streak)


def longest_streak_for_habit(habits: Iterable[Habit], name: str) -> int:
    """Return the longest streak length for a specific habit."""
    match = next((habit for habit in habits if habit.name == name), None)
    if not match:
        raise ValueError(f"Habit '{name}' not found")
    return habit_longest_streak(match)
