"""To-Do Manager that saves tasks in a JSON file."""
import json
import os
from datetime import datetime

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")

HELP = """Commands:
  add          add a new task
  list         show all tasks
  done <id>    mark a task as done
  delete <id>  delete a task
  quit         exit the program"""


def valid_date(text):
    """Return True if text is a real date in YYYY-MM-DD form."""
    try:
        return datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d") == text
    except (ValueError, TypeError):
        return False


def valid_task(task):
    """Return True if a loaded task has the expected fields."""
    return (
        isinstance(task, dict)
        and type(task.get("id")) is int
        and isinstance(task.get("title"), str)
        and (task.get("due") is None or valid_date(task["due"]))
        and isinstance(task.get("done"), bool)
    )


def load_tasks(path=FILE):
    """Load tasks. If the file is missing or damaged, warn and return []."""
    try:
        with open(path, encoding="utf-8") as file:
            tasks = json.load(file)
        if not isinstance(tasks, list) or not all(map(valid_task, tasks)):
            raise ValueError("wrong format")
        return tasks
    except FileNotFoundError:
        print("Warning: tasks file not found. Starting with an empty list.")
    except (OSError, ValueError, RecursionError):
        print("Warning: tasks file is damaged or unreadable. Starting empty.")
        try:
            os.replace(path, path + ".bak")
            print(f"The old file was kept as {path}.bak")
        except OSError:
            pass
    return []


def save_tasks(tasks, path=FILE):
    """Write all tasks to the JSON file."""
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(tasks, file, indent=2)
    except OSError as error:
        print(f"Error: could not save tasks ({error})")


def add_task(tasks, title, due=None):
    """Add a task with the next free id and return it."""
    title = title.strip()
    if not title:
        raise ValueError("Title cannot be empty.")
    if due and not valid_date(due):
        raise ValueError("Date must be a real date in YYYY-MM-DD form.")
    new_id = max((task["id"] for task in tasks), default=0) + 1
    task = {"id": new_id, "title": title, "due": due or None, "done": False}
    tasks.append(task)
    return task


def find_task(tasks, task_id):
    """Return the task with this id, or raise ValueError."""
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise ValueError(f"No task with id {task_id}.")


def sorted_tasks(tasks):
    """Pending tasks first, then by due date; tasks without a date go last."""
    return sorted(tasks, key=lambda t: (t["done"], t["due"] or "9999-99-99"))


def show_tasks(tasks):
    """Print the task list."""
    if not tasks:
        print("No tasks yet.")
    for task in sorted_tasks(tasks):
        status = "done" if task["done"] else "pending"
        due = task["due"] or "no date"
        print(f"{task['id']}. [{status}] {task['title']} (due: {due})")


def ask_new_task(tasks):
    """Ask for a title and an optional due date until both are valid."""
    title = input("Title: ").strip()
    while not title:
        title = input("Title cannot be empty. Title: ").strip()
    due = input("Due date (YYYY-MM-DD, or press Enter to skip): ").strip()
    while due and not valid_date(due):
        due = input("Invalid date. Use YYYY-MM-DD or press Enter: ").strip()
    return add_task(tasks, title, due)


def main():
    """Read commands until the user quits."""
    tasks = load_tasks()
    print(HELP)
    try:
        while True:
            parts = input("\n> ").split()
            if not parts:
                continue
            command, args = parts[0].lower(), parts[1:]
            if command == "quit" and not args:
                break
            if command == "list" and not args:
                show_tasks(tasks)
            elif command == "add" and not args:
                task = ask_new_task(tasks)
                save_tasks(tasks)
                print(f"Added task {task['id']}.")
            elif command in ("done", "delete"):
                try:
                    if len(args) != 1:
                        raise ValueError(f"Usage: {command} <id>")
                    try:
                        task_id = int(args[0])
                    except ValueError:
                        raise ValueError("The id must be a number.") from None
                    task = find_task(tasks, task_id)
                except ValueError as error:
                    print(error)
                    continue
                if command == "done":
                    task["done"] = True
                else:
                    tasks.remove(task)
                save_tasks(tasks)
                print(f"Task {task_id} {'marked done' if command == 'done' else 'deleted'}.")
            else:
                print("Unknown command.\n" + HELP)
    except (KeyboardInterrupt, EOFError):
        print()
    print("Goodbye!")


if __name__ == "__main__":
    main()
