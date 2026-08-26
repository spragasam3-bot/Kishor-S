"""Lightweight, zero-dependency Web Server for Todo Manager.
Serves the modern frontend and REST API linked directly to tasks.txt.
"""

import os
import sys
import json
import urllib.parse
from http.server import HTTPServer, SimpleHTTPRequestHandler
from typing import Optional

# Import TodoManager and Task from todo.py
SCRIPT_DIR = os.path.abspath(os.path.dirname(os.path.abspath(__file__)))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from todo import TodoManager, Task, TASKS_FILE

WEB_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "web"))


class TodoAPIHandler(SimpleHTTPRequestHandler):
    """Custom HTTP handler serving the web UI from WEB_DIR and REST API."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    @property
    def manager(self) -> TodoManager:
        return TodoManager(TASKS_FILE)

    def _send_json(self, data, status: int = 200):
        """Helper to send JSON response."""
        response_bytes = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(response_bytes)

    def _read_json_body(self) -> dict:
        """Read and parse JSON body from request."""
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length > 0:
            body = self.rfile.read(content_length)
            return json.loads(body.decode("utf-8"))
        return {}

    def do_OPTIONS(self):
        """Handle CORS pre-flight."""
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        """Handle GET requests for static files and REST API."""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        # REST API endpoint: GET /api/tasks
        if path == "/api/tasks":
            mgr = self.manager
            tasks_data = [
                {
                    "id": idx,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at
                }
                for idx, task in enumerate(mgr.tasks, start=1)
            ]
            self._send_json(tasks_data)
            return

        # Serve static files from WEB_DIR via SimpleHTTPRequestHandler
        super().do_GET()

    def do_POST(self):
        """Handle POST requests."""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        if path == "/api/tasks":
            body = self._read_json_body()
            description = body.get("description", "").strip()
            if not description:
                self._send_json({"error": "Task description cannot be empty"}, status=400)
                return

            mgr = self.manager
            task = mgr.add_task(description)
            new_id = len(mgr.tasks)
            self._send_json({
                "id": new_id,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at
            }, status=201)
            return

        if path == "/api/tasks/clear-completed":
            mgr = self.manager
            removed = mgr.clear_completed()
            self._send_json({"removed_count": removed}, status=200)
            return

        self.send_error(404, "Endpoint not found")

    def do_PUT(self):
        """Handle PUT requests to update task status or description."""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        if path.startswith("/api/tasks/"):
            try:
                task_id = int(path.split("/")[-1])
            except ValueError:
                self._send_json({"error": "Invalid task ID"}, status=400)
                return

            body = self._read_json_body()
            mgr = self.manager

            if 1 <= task_id <= len(mgr.tasks):
                task = mgr.tasks[task_id - 1]
                if "completed" in body:
                    task.completed = bool(body["completed"])
                if "description" in body and body["description"].strip():
                    task.description = body["description"].strip()

                mgr.save_tasks()
                self._send_json({
                    "id": task_id,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at
                })
                return
            else:
                self._send_json({"error": f"Task #{task_id} not found"}, status=404)
                return

        self.send_error(404, "Endpoint not found")

    def do_DELETE(self):
        """Handle DELETE requests to remove a task."""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        if path.startswith("/api/tasks/"):
            try:
                task_id = int(path.split("/")[-1])
            except ValueError:
                self._send_json({"error": "Invalid task ID"}, status=400)
                return

            mgr = self.manager
            deleted_task = mgr.delete_task(task_id)
            if deleted_task:
                self._send_json({"message": f"Task #{task_id} deleted successfully"})
                return
            else:
                self._send_json({"error": f"Task #{task_id} not found"}, status=404)
                return

        self.send_error(404, "Endpoint not found")


def run_server(port: int = 5000, host: str = "127.0.0.1", open_browser: bool = False):
    """Start the HTTP server on specified host and port."""
    server_address = (host, port)
    httpd = HTTPServer(server_address, TodoAPIHandler)
    url = f"http://localhost:{port}"
    print("\n==================================================", flush=True)
    print(f"  [*] TaskFlow Web Server running at: {url}", flush=True)
    print(f"  [*] Local network address: http://127.0.0.1:{port}", flush=True)
    print(f"  [*] Syncing tasks with: {TASKS_FILE}", flush=True)
    print("==================================================", flush=True)
    print("Press Ctrl+C to stop the server.\n", flush=True)

    if open_browser:
        import webbrowser
        webbrowser.open(url)

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...", flush=True)
        httpd.server_close()
        print("Server stopped.", flush=True)


if __name__ == "__main__":
    port = 5000
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    run_server(port=port)
