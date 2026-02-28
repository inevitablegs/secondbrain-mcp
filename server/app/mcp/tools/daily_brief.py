"""
MCP Tool: daily_brief — generate a daily productivity briefing.
"""

import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def register(mcp):
    @mcp.tool()
    def daily_brief(date: str = "") -> str:
        """Generate a daily briefing summarizing pending tasks, recent knowledge, and upcoming items."""
        from app.core.rag.retriever import hybrid_retrieve
        from app.core.rag.generator import generate_answer
        from app.core.memory.service import MemoryService

        target_date = date or datetime.now().strftime("%Y-%m-%d")
        memory_service = MemoryService()

        try:
            # Gather recent memories
            recent_memories = memory_service.recall(
                query=f"recent activity {target_date}",
                top_k=10,
            )

            # Search for tasks and recent knowledge
            task_context = hybrid_retrieve(
                query="pending tasks deadlines action items",
                top_k=5,
            )

            # Build brief context
            context_parts = []
            if recent_memories:
                context_parts.append("## Recent Memories\n")
                for m in recent_memories:
                    context_parts.append(f"- {m['content']}")

            if task_context["chunks"]:
                context_parts.append("\n## Relevant Knowledge\n")
                for c in task_context["chunks"]:
                    context_parts.append(f"- {c['text'][:200]}")

            context = "\n".join(context_parts) if context_parts else "No recent activity found."

            prompt = f"""Generate a concise daily briefing for {target_date}.
Include: pending tasks, key knowledge highlights, and suggested priorities.

Context:
{context}"""

            brief = generate_answer(query=prompt, chunks=task_context.get("chunks", []))

            return json.dumps({
                "date": target_date,
                "brief": brief,
                "memories_count": len(recent_memories),
                "knowledge_chunks": len(task_context.get("chunks", [])),
            }, indent=2)
        except Exception as e:
            logger.exception("daily_brief failed")
            return json.dumps({"error": str(e)})
