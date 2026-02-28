"""
Task planner — prioritizes and organizes extracted tasks.
"""

import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


def prioritize_tasks(tasks: List[Dict]) -> List[Dict]:
    """Sort tasks by priority and due date."""
    def sort_key(task):
        priority = PRIORITY_ORDER.get(task.get("priority", "medium"), 1)
        due = task.get("due_date") or "9999-12-31"  # No due date = lowest urgency
        return (priority, due)

    return sorted(tasks, key=sort_key)


def group_by_assignee(tasks: List[Dict]) -> Dict[str, List[Dict]]:
    """Group tasks by assignee."""
    groups: Dict[str, List[Dict]] = {}
    for task in tasks:
        assignee = task.get("assignee") or "Unassigned"
        groups.setdefault(assignee, []).append(task)
    return groups


def group_by_document(tasks: List[Dict]) -> Dict[str, List[Dict]]:
    """Group tasks by source document."""
    groups: Dict[str, List[Dict]] = {}
    for task in tasks:
        doc_id = task.get("document_id") or "no_document"
        groups.setdefault(doc_id, []).append(task)
    return groups
