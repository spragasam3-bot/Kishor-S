"""Todo Application - CLI & Interactive Task Manager
Project Structure:
  todo_project/
  ├── todo.py
  └── tasks.txt
"""

import os
import sys
import argparse
from datetime import datetime
from typing import List, Dict, Optional

# Resolve tasks.txt path relative to this script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TASKS_FILE = os.path.join(SCRIPT_DIR, "tasks.txt")


class Task:
    """Represents a single task."""
    def __init__(self, description: str, completed: bool = False, created_at: Optional[str] = None):
        self.description = description.strip()
        self.completed = completed
        self.created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M")

    def to_file_line(self) -> str:
        """Serialize task to file line format: [x]|timestamp|description"""
        status_marker = "x" if self.completed else " "
        return f"[{status_marker}] | {self.created_at} | {self.description}\n"

    @classmethod
    def from_file_line(cls, line: str) -> Optional["Task"]:
        """Deserialize task from file line."""
        line = line.strip()
        if not line or line.startswith("#"):
            return None

        parts = [p.strip() for p in line.split("|", 2)]
        if len(parts) < 2:
            return None

        status_part = parts[0]
        completed = "[x]" in status_part.lower()

        if len(parts) == 3:
            created_at = parts[1]
            description = parts[2]
        else:
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
            description = parts[1]

        return cls(description=description, completed=completed, created_at=created_at)


class TodoManager:
    """Manages loading, modifying, and saving tasks."""
    def __init__(self, filepath: str = TASKS_FILE):
        self.filepath = filepath
        self.tasks: List[Task] = []
        self.load_tasks()

    def load_tasks(self) -> None:
        """Load tasks from file. Creates the file if it does not exist."""
        self.tasks = []
        if not os.path.exists(self.filepath):
            # Create the file
            with open(self.filepath, "w", encoding="utf-8") as f:
                f.write("# Tasks storage file\n")
            return

        with open(self.filepath, "r", encoding="utf-8") as f:
            for line in f:
                task = Task.from_file_line(line)
                if task:
                    self.tasks.append(task)

    def save_tasks(self) -> None:
        """Save all tasks to file."""
        with open(self.filepath, "w", encoding="utf-8") as f:
            f.write("# Tasks storage file\n")
            for task in self.tasks:
                f.write(task.to_file_line())

    def add_task(self, description: str) -> Task:
        """Add a new task."""
        task = Task(description=description)
        self.tasks.append(task)
        self.save_tasks()
        return task

    def list_tasks(self, filter_type: str = "all") -> List[tuple[int, Task]]:
        """Return indexed list of tasks based on filter ('all', 'pending', 'done')."""
        result = []
        for idx, task in enumerate(self.tasks, start=1):
            if filter_type == "pending" and task.completed:
                continue
            if filter_type == "done" and not task.completed:
                continue
            result.append((idx, task))
        return result

    def mark_done(self, index: int) -> Optional[Task]:
        """Mark task at 1-based index as completed."""
        if 1 <= index <= len(self.tasks):
            task = self.tasks[index - 1]
            task.completed = True
            self.save_tasks()
            return task
        return None

    def mark_undone(self, index: int) -> Optional[Task]:
        """Mark task at 1-based index as pending."""
        if 1 <= index <= len(self.tasks):
            task = self.tasks[index - 1]
            task.completed = False
            self.save_tasks()
            return task
        return None

    def edit_task(self, index: int, new_description: str) -> Optional[Task]:
        """Edit description of task at 1-based index."""
        if 1 <= index <= len(self.tasks):
            task = self.tasks[index - 1]
            task.description = new_description.strip()
            self.save_tasks()
            return task
        return None

    def delete_task(self, index: int) -> Optional[Task]:
        """Delete task at 1-based index."""
        if 1 <= index <= len(self.tasks):
            task = self.tasks.pop(index - 1)
            self.save_tasks()
            return task
        return None

    def clear_completed(self) -> int:
        """Remove all completed tasks. Returns number of removed tasks."""
        initial_count = len(self.tasks)
        self.tasks = [t for t in self.tasks if not t.completed]
        removed = initial_count - len(self.tasks)
        if removed > 0:
            self.save_tasks()
        return removed


# ==========================================
# Terminal Display Helpers
# ==========================================

def print_banner():
    print("\n" + "=" * 50)
    print("             TODO LIST MANAGER            ")
    print("=" * 50)


def display_tasks(tasks_with_idx: List[tuple[int, Task]], title: str = "Tasks"):
    print(f"\n--- {title} ({len(tasks_with_idx)}) ---")
    if not tasks_with_idx:
        print("  No tasks found.")
        return

    for idx, task in tasks_with_idx:
        status = "[x]" if task.completed else "[ ]"
        status_text = "DONE" if task.completed else "PENDING"
        print(f"  {idx:2d}. {status} {task.description:<30} ({task.created_at})")
    print()


# ==========================================
# Interactive Mode
# ==========================================

def interactive_mode(manager: TodoManager):
    print_banner()
    while True:
        print("\n[Menu Options]")
        print(" 1. View All Tasks")
        print(" 2. Add New Task")
        print(" 3. Mark Task as Done")
        print(" 4. Mark Task as Pending")
        print(" 5. Edit Task")
        print(" 6. Delete Task")
        print(" 7. Clear Completed Tasks")
        print(" 8. Exit")

        choice = input("\nEnter choice (1-8): ").strip()

        if choice == "1":
            display_tasks(manager.list_tasks("all"), "All Tasks")
        elif choice == "2":
            desc = input("Enter task description: ").strip()
            if desc:
                task = manager.add_task(desc)
                print(f"Task added: '{task.description}'")
            else:
                print("Task description cannot be empty.")
        elif choice == "3":
            display_tasks(manager.list_tasks("pending"), "Pending Tasks")
            try:
                idx = int(input("Enter task number to mark as done: "))
                task = manager.mark_done(idx)
                if task:
                    print(f"Completed: '{task.description}'")
                else:
                    print("Invalid task number.")
            except ValueError:
                print("Please enter a valid number.")
        elif choice == "4":
            display_tasks(manager.list_tasks("done"), "Completed Tasks")
            try:
                idx = int(input("Enter task number to mark as pending: "))
                task = manager.mark_undone(idx)
                if task:
                    print(f"Marked as pending: '{task.description}'")
                else:
                    print("Invalid task number.")
            except ValueError:
                print("Please enter a valid number.")
        elif choice == "5":
            display_tasks(manager.list_tasks("all"), "All Tasks")
            try:
                idx = int(input("Enter task number to edit: "))
                new_desc = input("Enter new description: ").strip()
                if new_desc:
                    task = manager.edit_task(idx, new_desc)
                    if task:
                        print(f"Updated task {idx}: '{task.description}'")
                    else:
                        print("Invalid task number.")
                else:
                    print("Description cannot be empty.")
            except ValueError:
                print("Please enter a valid number.")
        elif choice == "6":
            display_tasks(manager.list_tasks("all"), "All Tasks")
            try:
                idx = int(input("Enter task number to delete: "))
                task = manager.delete_task(idx)
                if task:
                    print(f"Deleted: '{task.description}'")
                else:
                    print("Invalid task number.")
            except ValueError:
                print("Please enter a valid number.")
        elif choice == "7":
            removed = manager.clear_completed()
            print(f"Cleared {removed} completed task(s).")
        elif choice == "8" or choice.lower() in ("q", "exit", "quit"):
            print("Goodbye!")
            break
        else:
            print("Invalid choice, please select 1-8.")


# ==========================================
# CLI Subcommand Mode
# ==========================================

def setup_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Todo CLI Application",
        formatter_class=argparse.RawTextHelpFormatter
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Add
    parser_add = subparsers.add_parser("add", help="Add a new task")
    parser_add.add_argument("description", nargs="+", help="Task description")

    # List
    parser_list = subparsers.add_parser("list", aliases=["ls"], help="List tasks")
    parser_list.add_argument(
        "--filter",
        choices=["all", "pending", "done"],
        default="all",
        help="Filter tasks by status"
    )

    # Done / Complete
    parser_done = subparsers.add_parser("done", aliases=["complete"], help="Mark a task as done")
    parser_done.add_argument("index", type=int, help="Task number (1-based index)")

    # Undone
    parser_undone = subparsers.add_parser("undone", help="Mark a task as pending")
    parser_undone.add_argument("index", type=int, help="Task number (1-based index)")

    # Edit
    parser_edit = subparsers.add_parser("edit", help="Edit a task description")
    parser_edit.add_argument("index", type=int, help="Task number (1-based index)")
    parser_edit.add_argument("description", nargs="+", help="New task description")

    # Delete / Remove
    parser_del = subparsers.add_parser("delete", aliases=["del", "rm"], help="Delete a task")
    parser_del.add_argument("index", type=int, help="Task number (1-based index)")

    # Clear
    subparsers.add_parser("clear", help="Clear all completed tasks")

    # Web / Server
    parser_web = subparsers.add_parser("web", aliases=["serve", "gui"], help="Start the web UI server on localhost")
    parser_web.add_argument("--port", type=int, default=5000, help="Port to run web server on (default: 5000)")
    parser_web.add_argument("--open", action="store_true", help="Automatically open web browser")

    # Interactive
    subparsers.add_parser("interactive", aliases=["menu"], help="Launch interactive menu")

    return parser


def main():
    manager = TodoManager()
    parser = setup_cli_parser()

    if len(sys.argv) == 1:
        # Launch interactive mode when run without arguments
        interactive_mode(manager)
        return

    args = parser.parse_args()

    if args.command in ("web", "serve", "gui"):
        from server import run_server
        run_server(port=args.port, open_browser=args.open)
    elif args.command in ("interactive", "menu"):
        interactive_mode(manager)
    elif args.command == "add":
        desc = " ".join(args.description)
        task = manager.add_task(desc)
        print(f"Task added: '{task.description}'")
    elif args.command in ("list", "ls"):
        tasks = manager.list_tasks(args.filter)
        display_tasks(tasks, f"{args.filter.capitalize()} Tasks")
    elif args.command in ("done", "complete"):
        task = manager.mark_done(args.index)
        if task:
            print(f"Marked as done: '{task.description}'")
        else:
            print(f"Error: Task #{args.index} not found.")
            sys.exit(1)
    elif args.command == "undone":
        task = manager.mark_undone(args.index)
        if task:
            print(f"Marked as pending: '{task.description}'")
        else:
            print(f"Error: Task #{args.index} not found.")
            sys.exit(1)
    elif args.command == "edit":
        new_desc = " ".join(args.description)
        task = manager.edit_task(args.index, new_desc)
        if task:
            print(f"Updated task #{args.index}: '{task.description}'")
        else:
            print(f"Error: Task #{args.index} not found.")
            sys.exit(1)
    elif args.command in ("delete", "del", "rm"):
        task = manager.delete_task(args.index)
        if task:
            print(f"Deleted task #{args.index}: '{task.description}'")
        else:
            print(f"Error: Task #{args.index} not found.")
            sys.exit(1)
    elif args.command == "clear":
        removed = manager.clear_completed()
        print(f"Cleared {removed} completed task(s).")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
