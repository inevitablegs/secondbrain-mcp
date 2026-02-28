"""
Task scheduler — manages task persistence and status updates.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)

_TASKS_FILE = Path(settings.MARKDOWN_STORE_DIR).parent / "tasks.json"


def _load_tasks() -> List[Dict]:
    """Load tasks from persistent storage."""
    if _TASKS_FILE.exists():
        try:
            return json.loads(_TASKS_FILE.read_text(encoding="utf-8"))
        except Exception:
            return []
    return []


def _save_tasks(tasks: List[Dict]) -> None:
    """Save tasks to persistent storage."""
    _TASKS_FILE.parent.mkdir(parents=True, exist_ok=True)
    _TASKS_FILE.write_text(json.dumps(tasks, indent=2, default=str), encoding="utf-8")


def add_tasks(new_tasks: List[Dict]) -> List[Dict]:
    """Add new tasks to the store."""
    tasks = _load_tasks()
    tasks.extend(new_tasks)
    _save_tasks(tasks)
    return new_tasks


def get_tasks(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    document_id: Optional[str] = None,
) -> List[Dict]:
    """Get tasks with optional filters."""
    tasks = _load_tasks()

    if status:
        tasks = [t for t in tasks if t.get("status") == status]
    if priority:
        tasks = [t for t in tasks if t.get("priority") == priority]
    if document_id:
        tasks = [t for t in tasks if t.get("document_id") == document_id]

    return tasks


def update_task(task_id: str, updates: Dict) -> Optional[Dict]:
    """Update a task by ID."""
    tasks = _load_tasks()
    for task in tasks:
        if task.get("id") == task_id:
            task.update(updates)
            task["updated_at"] = datetime.now().isoformat()
            _save_tasks(tasks)
            return task
    return None
