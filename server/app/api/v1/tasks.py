"""
Tasks API — extract, list, and manage actionable tasks.
"""

import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.tasks.extractor import extract_tasks_from_text
from app.core.tasks.planner import prioritize_tasks
from app.core.memory.manager import MemoryManager

logger = logging.getLogger(__name__)
router = APIRouter()

# In-memory task store (production: use DB)
_task_store: List[dict] = []
_memory = MemoryManager()


class TaskItem(BaseModel):
    id: str
    title: str
    description: str = ""
    priority: str = "medium"
    source_document: Optional[str] = None
    status: str = "pending"
    due_date: Optional[str] = None


class ExtractTasksRequest(BaseModel):
    text: str
    document_id: Optional[str] = None


class ExtractTasksResponse(BaseModel):
    tasks: List[TaskItem]
    count: int


@router.post("/extract", response_model=ExtractTasksResponse)
async def extract_tasks(req: ExtractTasksRequest):
    """Extract actionable tasks from text using LLM."""
    try:
        raw_tasks = extract_tasks_from_text(req.text, document_id=req.document_id)
        prioritized = prioritize_tasks(raw_tasks)

        task_items = []
        for t in prioritized:
            item = TaskItem(
                id=t["id"],
                title=t["title"],
                description=t.get("description", ""),
                priority=t.get("priority", "medium"),
                source_document=req.document_id,
                status="pending",
                due_date=t.get("due_date"),
            )
            task_items.append(item)
            _task_store.append(item.model_dump())

        return ExtractTasksResponse(tasks=task_items, count=len(task_items))
    except Exception as e:
        logger.exception("Task extraction failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[TaskItem])
async def list_tasks(status: Optional[str] = None):
    """List all extracted tasks, optionally filtered by status."""
    tasks = _task_store
    if status:
        tasks = [t for t in tasks if t.get("status") == status]
    return [TaskItem(**t) for t in tasks]


@router.patch("/{task_id}")
async def update_task(task_id: str, status: Optional[str] = None, priority: Optional[str] = None):
    """Update a task's status or priority."""
    for t in _task_store:
        if t["id"] == task_id:
            if status:
                t["status"] = status
            if priority:
                t["priority"] = priority
            return t
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
