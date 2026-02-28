"""
Task schemas — Pydantic models for task-related operations.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TaskItem(BaseModel):
    """A single task / action item."""
    task_id: str
    title: str
    description: Optional[str] = None
    priority: str = Field(default="medium", description="low | medium | high | critical")
    status: str = Field(default="pending", description="pending | in_progress | done | cancelled")
    assignee: Optional[str] = None
    source_document_id: Optional[str] = None
    due_date: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[str] = None


class TaskExtractRequest(BaseModel):
    """Request to extract tasks from text."""
    text: str
    document_id: Optional[str] = None


class TaskExtractResponse(BaseModel):
    """Response from task extraction."""
    tasks: List[TaskItem]
    source_document_id: Optional[str] = None
    extracted_at: str


class TaskUpdateRequest(BaseModel):
    """Request to update a task."""
    status: Optional[str] = None
    priority: Optional[str] = None
    assignee: Optional[str] = None
    due_date: Optional[str] = None


class TaskListResponse(BaseModel):
    """Response for task listing."""
    tasks: List[TaskItem]
    total: int
