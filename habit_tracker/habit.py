"""Habit model and streak calculations."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from typing import Iterable, List, Dict, Any


@dataclass
class Habit:
    """Represent a habit with periodic completion requirements."""

    name: str
    task: str
    periodicity: str
    created_at: datetime
    completions: List[datetime] = field(default_factory=list)

    def check_off(self, completed_at: datetime | None = None) -> None:
        """Mark the habit as completed at the given time."""
        self.completions.append(completed_at or datetime.now())

    def to_dict(self) -> Dict[str, Any]:
        """Serialize the habit to a JSON-friendly dictionary."""
        return {
            "name": self.name,
            "task": self.task,
            "periodicity": self.periodicity,
            "created_at": self.created_at.isoformat(),
            "completions": [completion.isoformat() for completion in self.completions],
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "Habit":
        """Deserialize a habit from a dictionary."""
        return cls(
            name=payload["name"],
            task=payload["task"],
            periodicity=payload["periodicity"],
            created_at=datetime.fromisoformat(payload["created_at"]),
            completions=[datetime.fromisoformat(value) for value in payload.get("completions", [])],
        )


def _period_start(value: datetime, periodicity: str) -> date:
    if periodicity == "daily":
        return value.date()
    if periodicity == "weekly":
        return value.date() - timedelta(days=value.weekday())
    raise ValueError(f"Unsupported periodicity: {periodicity}")


def period_starts(completions: Iterable[datetime], periodicity: str) -> List[date]:
    """Return sorted period starts derived from completions."""
    starts = {_period_start(value, periodicity) for value in completions}
    return sorted(starts)


def longest_streak(completions: Iterable[datetime], periodicity: str) -> int:
    """Return the longest streak length for a list of completions."""
    starts = period_starts(completions, periodicity)
    if not starts:
        return 0
    delta = timedelta(days=1 if periodicity == "daily" else 7)
    longest = current = 1
    for previous, current_start in zip(starts, starts[1:]):
        if current_start - previous == delta:
            current += 1
        else:
            longest = max(longest, current)
            current = 1
    return max(longest, current)


def habit_longest_streak(habit: Habit) -> int:
    """Return the longest streak for a habit."""
    return longest_streak(habit.completions, habit.periodicity)
