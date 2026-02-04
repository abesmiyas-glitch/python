# Habit Tracker

A lightweight habit tracking backend built with modern Python. It supports daily and weekly habits, lets you check off completions, and provides analytics for streaks via a CLI. Data is persisted in a local SQLite database using Python's built-in `sqlite3` module.

## Requirements

- Python 3.7+

## Setup

This project has no runtime dependencies outside the Python standard library. For tests, install `pytest`:

```bash
python -m pip install --upgrade pip
pip install pytest
```

## Quick start

Initialize the tracker with five predefined habits and four weeks of example data:

```bash
python -m habit_tracker.cli init
```

List habits:

```bash
python -m habit_tracker.cli list
```

Check off a habit (timestamp optional):

```bash
python -m habit_tracker.cli checkoff "Drink Water"
python -m habit_tracker.cli checkoff "Drink Water" --completed-at 2024-02-01T09:00:00
```

Create a new habit:

```bash
python -m habit_tracker.cli create "Stretch" "Stretch for 5 minutes" daily
```

Delete a habit:

```bash
python -m habit_tracker.cli delete "Stretch"
```

Analyze habits:

```bash
python -m habit_tracker.cli analyze --periodicity daily
python -m habit_tracker.cli analyze --longest
python -m habit_tracker.cli analyze --habit-name "Gym"
```

### Data storage

Habits are stored in `data/habits.db` using SQLite. The `init` command populates the database with predefined habits from `data/fixtures.json`, which contains four weeks of sample tracking data for testing and validation purposes.

## Development

Run the tests:

```bash
pytest
```

## Design notes

- Each habit is modeled as a `Habit` class with creation time, periodicity, and completion timestamps.
- Analytics functions are implemented in a functional style without side effects (pure functions over habit data).
- SQLite persistence keeps the project lightweight and easy to inspect or migrate to a larger database later.
