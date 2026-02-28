"""
MCP Tool: extract_tasks — pull actionable tasks from text.
"""

import json
import logging

logger = logging.getLogger(__name__)


def register(mcp):
    @mcp.tool()
    def extract_tasks(text: str, document_id: str = "") -> str:
        """Extract actionable tasks from the given text using LLM analysis. Returns structured task list."""
        from app.core.tasks.extractor import extract_tasks_from_text
        from app.core.tasks.planner import prioritize_tasks

        try:
            raw_tasks = extract_tasks_from_text(text, document_id=document_id or None)
            prioritized = prioritize_tasks(raw_tasks)

            return json.dumps({
                "tasks": prioritized,
                "count": len(prioritized),
            }, indent=2)
        except Exception as e:
            logger.exception("extract_tasks failed")
            return json.dumps({"error": str(e)})
