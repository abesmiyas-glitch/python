"""Command line interface for the habit tracker."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

from .analytics import (
    habits_by_periodicity,
    list_habits,
    longest_streak_for_habit,
    longest_streak_overall,
)
from .habit import Habit, habit_longest_streak
from .storage import add_completion, add_habit, delete_habit, load_habits, replace_habits

DATA_FILE = Path("data/habits.db")
FIXTURE_FILE = Path("data/fixtures.json")


def _load_fixture_habits() -> List[Habit]:
    with FIXTURE_FILE.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return [Habit.from_dict(item) for item in payload]


def _format_habit(habit: Habit) -> str:
    return f"{habit.name} ({habit.periodicity}) - {habit.task}"


def cmd_init(args: argparse.Namespace) -> None:
    habits = _load_fixture_habits()
    replace_habits(args.data_file, habits)
    print(f"Initialized {len(habits)} habits in {args.data_file}.")


def cmd_list(args: argparse.Namespace) -> None:
    habits = list_habits(load_habits(args.data_file))
    if not habits:
        print("No habits tracked yet.")
        return
    for habit in habits:
        print(_format_habit(habit))


def cmd_create(args: argparse.Namespace) -> None:
    habit = Habit(
        name=args.name,
        task=args.task,
        periodicity=args.periodicity,
        created_at=args.created_at,
    )
    add_habit(args.data_file, habit)
    print(f"Created habit '{args.name}'.")


def cmd_delete(args: argparse.Namespace) -> None:
    removed = delete_habit(args.data_file, args.name)
    if removed == 0:
        print(f"Habit '{args.name}' not found.")
        return
    print(f"Deleted habit '{args.name}'.")


def cmd_checkoff(args: argparse.Namespace) -> None:
    completed_at = args.completed_at or __import__("datetime").datetime.now()
    if add_completion(args.data_file, args.name, completed_at):
        print(f"Checked off '{args.name}'.")
        return
    print(f"Habit '{args.name}' not found.")


def cmd_analyze(args: argparse.Namespace) -> None:
    habits = load_habits(args.data_file)
    if args.periodicity:
        matching = habits_by_periodicity(habits, args.periodicity)
        for habit in matching:
            print(_format_habit(habit))
        return
    if args.longest:
        habit = longest_streak_overall(habits)
        if habit is None:
            print("No habits tracked yet.")
            return
        streak = habit_longest_streak(habit)
        print(f"Longest streak: {habit.name} with {streak} periods.")
        return
    if args.habit_name:
        streak = longest_streak_for_habit(habits, args.habit_name)
        print(f"Longest streak for {args.habit_name}: {streak} periods.")
        return
    for habit in habits:
        streak = habit_longest_streak(habit)
        print(f"{habit.name}: longest streak {streak} periods")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Habit tracker CLI")
    parser.add_argument(
        "--data-file",
        type=Path,
        default=DATA_FILE,
        help="Path to the habit SQLite database.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="Load predefined habits.")
    init_parser.set_defaults(func=cmd_init)

    list_parser = subparsers.add_parser("list", help="List all habits.")
    list_parser.set_defaults(func=cmd_list)

    create_parser = subparsers.add_parser("create", help="Create a new habit.")
    create_parser.add_argument("name")
    create_parser.add_argument("task")
    create_parser.add_argument("periodicity", choices=["daily", "weekly"])
    create_parser.add_argument(
        "--created-at",
        type=lambda value: __import__("datetime").datetime.fromisoformat(value),
        default=__import__("datetime").datetime.now(),
        help="ISO timestamp for creation time.",
    )
    create_parser.set_defaults(func=cmd_create)

    delete_parser = subparsers.add_parser("delete", help="Delete a habit.")
    delete_parser.add_argument("name")
    delete_parser.set_defaults(func=cmd_delete)

    checkoff_parser = subparsers.add_parser("checkoff", help="Mark a habit as complete.")
    checkoff_parser.add_argument("name")
    checkoff_parser.add_argument(
        "--completed-at",
        type=lambda value: __import__("datetime").datetime.fromisoformat(value),
        default=None,
        help="ISO timestamp for completion time.",
    )
    checkoff_parser.set_defaults(func=cmd_checkoff)

    analyze_parser = subparsers.add_parser("analyze", help="Analyze habits.")
    analyze_parser.add_argument("--periodicity", choices=["daily", "weekly"])
    analyze_parser.add_argument("--longest", action="store_true")
    analyze_parser.add_argument("--habit-name")
    analyze_parser.set_defaults(func=cmd_analyze)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
