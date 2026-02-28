"""Unit tests for task extraction and planning."""

import pytest
from app.core.tasks.planner import prioritize_tasks, group_by_assignee


def test_prioritize_tasks():
    tasks = [
        {"title": "Low task", "priority": "low"},
        {"title": "High task", "priority": "high"},
        {"title": "Medium task", "priority": "medium"},
    ]
    sorted_tasks = prioritize_tasks(tasks)
    assert sorted_tasks[0]["priority"] == "high"
    assert sorted_tasks[-1]["priority"] == "low"


def test_group_by_assignee():
    tasks = [
        {"title": "Task 1", "assignee": "Alice"},
        {"title": "Task 2", "assignee": "Bob"},
        {"title": "Task 3", "assignee": "Alice"},
        {"title": "Task 4", "assignee": None},
    ]
    groups = group_by_assignee(tasks)
    assert len(groups["Alice"]) == 2
    assert len(groups["Bob"]) == 1
    assert "Unassigned" in groups or None in groups
