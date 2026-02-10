"""Persistence helpers for habits using sqlite3."""
from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Iterable, List

from .habit import Habit


def connect(path: Path) -> sqlite3.Connection:
    """Connect to the SQLite database, ensuring parent directories exist."""
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(path: Path) -> None:
    """Initialize the SQLite schema if it does not exist."""
    with connect(path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                task TEXT NOT NULL,
                periodicity TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS completions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                completed_at TEXT NOT NULL,
                FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE
            )
            """
        )


def replace_habits(path: Path, habits: Iterable[Habit]) -> None:
    """Replace all habits and completions with the provided list."""
    init_db(path)
    with connect(path) as connection:
        connection.execute("DELETE FROM completions")
        connection.execute("DELETE FROM habits")
        for habit in habits:
            cursor = connection.execute(
                """
                INSERT INTO habits (name, task, periodicity, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (habit.name, habit.task, habit.periodicity, habit.created_at.isoformat()),
            )
            habit_id = cursor.lastrowid
            connection.executemany(
                """
                INSERT INTO completions (habit_id, completed_at)
                VALUES (?, ?)
                """,
                [(habit_id, completion.isoformat()) for completion in habit.completions],
            )


def add_habit(path: Path, habit: Habit) -> None:
    """Insert a new habit into the database."""
    init_db(path)
    with connect(path) as connection:
        connection.execute(
            """
            INSERT INTO habits (name, task, periodicity, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (habit.name, habit.task, habit.periodicity, habit.created_at.isoformat()),
        )


def delete_habit(path: Path, name: str) -> int:
    """Delete a habit by name. Returns the number of rows removed."""
    init_db(path)
    with connect(path) as connection:
        cursor = connection.execute("DELETE FROM habits WHERE name = ?", (name,))
    return cursor.rowcount


def add_completion(path: Path, name: str, completed_at: datetime) -> bool:
    """Add a completion for a habit by name. Returns True if added."""
    init_db(path)
    with connect(path) as connection:
        habit_row = connection.execute(
            "SELECT id FROM habits WHERE name = ?",
            (name,),
        ).fetchone()
        if habit_row is None:
            return False
        connection.execute(
            """
            INSERT INTO completions (habit_id, completed_at)
            VALUES (?, ?)
            """,
            (habit_row["id"], completed_at.isoformat()),
        )
    return True


def load_habits(path: Path) -> List[Habit]:
    """Load habits and their completions from the database."""
    if not path.exists():
        return []
    init_db(path)
    with connect(path) as connection:
        habits_rows = connection.execute(
            "SELECT id, name, task, periodicity, created_at FROM habits"
        ).fetchall()
        completions_rows = connection.execute(
            "SELECT habit_id, completed_at FROM completions ORDER BY completed_at"
        ).fetchall()

    completions_map: dict[int, List[datetime]] = {}
    for row in completions_rows:
        completions_map.setdefault(row["habit_id"], []).append(
            datetime.fromisoformat(row["completed_at"])
        )

    habits: List[Habit] = []
    for row in habits_rows:
        habits.append(
            Habit(
                name=row["name"],
                task=row["task"],
                periodicity=row["periodicity"],
                created_at=datetime.fromisoformat(row["created_at"]),
                completions=completions_map.get(row["id"], []),
            )
        )
    return habits
