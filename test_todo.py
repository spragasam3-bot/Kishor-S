"""Pytest suite for Todo Project (5 tests: 3 Passing, 2 Failing).
"""

import os
import pytest
from todo import TodoManager, Task


@pytest.fixture
def temp_manager(tmp_path):
    """Fixture providing an isolated TodoManager instance with a temporary file."""
    temp_file = tmp_path / "test_tasks.txt"
    return TodoManager(filepath=str(temp_file))


# ==========================================
# 3 PASSING TESTS
# ==========================================

def test_add_task_success(temp_manager):
    """[PASS] Verify adding a new task works correctly."""
    task = temp_manager.add_task("Complete unit tests")
    
    assert task.description == "Complete unit tests"
    assert task.completed is False
    assert len(temp_manager.tasks) == 1


def test_mark_task_done(temp_manager):
    """[PASS] Verify marking an existing task as completed."""
    temp_manager.add_task("Buy coffee")
    updated_task = temp_manager.mark_done(1)
    
    assert updated_task is not None
    assert updated_task.completed is True


def test_delete_task(temp_manager):
    """[PASS] Verify deleting a task removes it from the list."""
    temp_manager.add_task("Task 1")
    temp_manager.add_task("Task 2")
    
    deleted_task = temp_manager.delete_task(1)
    
    assert deleted_task.description == "Task 1"
    assert len(temp_manager.tasks) == 1
    assert temp_manager.tasks[0].description == "Task 2"


# ==========================================
# 2 INTENTIONALLY FAILING TESTS
# ==========================================

def test_initial_tasks_count_failure(temp_manager):
    """[FAIL] Intentional Failure: Expects 100 initial tasks on a fresh manager."""
    # This will FAIL because temp_manager starts with 0 tasks, not 100
    assert len(temp_manager.tasks) == 100, "Expected 100 tasks, but manager is empty!"


def test_invalid_index_completion_failure(temp_manager):
    """[FAIL] Intentional Failure: Expects marking non-existent task #999 to return a valid Task."""
    temp_manager.add_task("Single task")
    
    # mark_done(999) returns None, so asserting is not None will FAIL
    result = temp_manager.mark_done(999)
    assert result is not None, "Expected valid task object for index 999, but got None!"
