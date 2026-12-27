# To-Do Manager

A command-line to-do app that saves tasks in `tasks.json`, so they stay after you close it.

## How to run

Requires Python 3.6 or later.

    python todo.py

## Commands

| Command | What it does |
|---|---|
| `add` | Asks for a title and an optional due date (YYYY-MM-DD) |
| `list` | Shows pending tasks first, sorted by due date; tasks without a date come last |
| `done <id>` | Marks a task as done, for example `done 2` |
| `delete <id>` | Deletes a task, for example `delete 3` |
| `quit` | Exits the program |

## Task file

Each task has an `id`, `title`, `due` (date or null) and `done` status. The file is saved after every change.
If it is missing or damaged, the program warns you and starts with an empty list. A damaged file is kept as `tasks.json.bak`.
