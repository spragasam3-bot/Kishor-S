# Todo Project

A lightweight, robust Python Todo application with persistent text-file storage, featuring both an **Interactive Menu Mode** and a direct **Command-Line Interface (CLI)**.

## Project Structure

```text
todo_project/
│
├── todo.py        # Main Python script for managing tasks
├── tasks.txt      # Plain-text persistent storage for all tasks
└── README.md      # Documentation and usage guide
```

---

## Getting Started

Make sure you have Python 3 installed. Navigate to the project directory:

```bash
cd todo_project
```

### 1. Web Localhost Interface (Recommended)

Start the modern web application on localhost:

```bash
python todo.py web
# or: python server.py
```
Then open your browser at:
👉 **[http://localhost:5000](http://localhost:5000)** *(or [http://127.0.0.1:5000](http://127.0.0.1:5000))*

Features included in Web Mode:
- ✨ **Rich Glassmorphism UI** with Dark / Light mode toggle
- 📊 **Real-time Task Metrics** and dynamic completion progress bar
- 🔍 **Instant Search & Filter** (All, Pending, Completed)
- 📝 **Inline Editing** (click the edit icon on any task)
- 💾 **Real-time sync** with `tasks.txt`
- 🎉 **Confetti celebration** when all tasks are finished!

---

### 2. Interactive Menu Mode

Run the script without any arguments:

```bash
python todo.py
```

---

### 3. Command-Line (CLI) Mode

You can also run commands directly from your terminal:

| Action | Command |
| :--- | :--- |
| **Start Web App** | `python todo.py web` *(runs on `http://localhost:5000`)* |
| **Add a Task** | `python todo.py add "Buy groceries"` |
| **List All Tasks** | `python todo.py list` *(or `python todo.py ls`)* |
| **Filter Tasks** | `python todo.py list --filter pending`<br>`python todo.py list --filter done` |
| **Mark as Done** | `python todo.py done <task_number>` *(e.g., `python todo.py done 1`)* |
| **Mark as Pending** | `python todo.py undone <task_number>` |
| **Edit a Task** | `python todo.py edit <task_number> "Updated description"` |
| **Delete a Task** | `python todo.py delete <task_number>` *(or `rm`, `del`)* |
| **Clear Done Tasks** | `python todo.py clear` |

---

## Storage Format (`tasks.txt`)

Tasks are automatically saved to `tasks.txt` in a human-readable format:

```text
# Tasks storage file
[ ] | 2026-08-26 20:06 | Buy groceries
[x] | 2026-08-26 20:06 | Learn Python
```
