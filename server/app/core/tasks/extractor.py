"""
Task extractor — extracts actionable tasks from text using LLM.
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
from uuid import uuid4

from app.config import settings

logger = logging.getLogger(__name__)

TASK_EXTRACTION_PROMPT = """You are a task extraction assistant. Extract actionable tasks
from the following text.

For each task, provide:
- title: short actionable title
- description: brief description
- priority: "high", "medium", or "low"
- due_date: if mentioned (YYYY-MM-DD format), else null
- assignee: if mentioned, else null

Return valid JSON array:
[{{"title": "...", "description": "...", "priority": "...", "due_date": null, "assignee": null}}]

Text:
\"\"\"{text}\"\"\""""


def extract_tasks_from_text(
    text: str,
    document_id: Optional[str] = None,
) -> List[Dict]:
    """Extract tasks from text using LLM analysis."""
    if not text.strip():
        return []

    try:
        return _extract_with_llm(text, document_id)
    except Exception as e:
        logger.warning("LLM task extraction failed: %s — using fallback", e)
        return _extract_fallback(text, document_id)


def _extract_with_llm(text: str, document_id: Optional[str]) -> List[Dict]:
    """Extract tasks using LLM."""
    llm = settings.get_llm()
    prompt = TASK_EXTRACTION_PROMPT.format(text=text[:4000])

    response = llm.invoke(prompt)
    content = response if isinstance(response, str) else str(response)

    # Parse JSON
    content = content.strip()
    if content.startswith("```"):
        lines = content.split("\n")
        content = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])

    try:
        tasks = json.loads(content.strip())
    except json.JSONDecodeError:
        logger.warning("Failed to parse task extraction JSON")
        return []

    # Enrich with IDs and metadata
    enriched = []
    for task in tasks:
        enriched.append({
            "id": str(uuid4())[:8],
            "title": task.get("title", "Untitled Task"),
            "description": task.get("description", ""),
            "priority": task.get("priority", "medium"),
            "status": "pending",
            "due_date": task.get("due_date"),
            "assignee": task.get("assignee"),
            "document_id": document_id,
            "created_at": datetime.now().isoformat(),
        })
    return enriched


def _extract_fallback(text: str, document_id: Optional[str]) -> List[Dict]:
    """Rule-based task extraction fallback."""
    import re

    tasks = []
    # Look for action items, TODO, FIXME, etc.
    patterns = [
        re.compile(r"(?:TODO|FIXME|ACTION|TASK):\s*(.+)", re.IGNORECASE),
        re.compile(r"- \[ \]\s*(.+)"),  # Markdown unchecked checkboxes
        re.compile(r"(?:need to|should|must|will)\s+(.+?)(?:\.|$)", re.IGNORECASE),
    ]

    for pattern in patterns:
        for match in pattern.finditer(text):
            title = match.group(1).strip()[:200]
            if len(title) > 10:
                tasks.append({
                    "id": str(uuid4())[:8],
                    "title": title,
                    "description": "",
                    "priority": "medium",
                    "status": "pending",
                    "due_date": None,
                    "assignee": None,
                    "document_id": document_id,
                    "created_at": datetime.now().isoformat(),
                })

    return tasks
