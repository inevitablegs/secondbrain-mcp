"""
MCP Tool: memory_store — store and recall long-term memory.
"""

import json
import logging

logger = logging.getLogger(__name__)


def register(mcp):
    @mcp.tool()
    def memory_store(action: str, content: str = "", query: str = "",
                     tags: str = "", category: str = "general", top_k: int = 5) -> str:
        """Store or recall information from long-term memory.
        action: 'store' to save content, 'recall' to search, 'list' to list all.
        tags: comma-separated tags for storing."""
        from app.core.memory.service import MemoryService

        service = MemoryService()

        try:
            if action == "store":
                tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
                item = service.store(content=content, tags=tag_list, category=category)
                return json.dumps({"stored": item}, indent=2)

            elif action == "recall":
                memories = service.recall(query=query, top_k=top_k)
                return json.dumps({
                    "query": query,
                    "memories": memories,
                    "count": len(memories),
                }, indent=2)

            elif action == "list":
                memories = service.list_all(category=category if category != "general" else None)
                return json.dumps({
                    "memories": memories,
                    "count": len(memories),
                }, indent=2)

            else:
                return json.dumps({"error": f"Unknown action: {action}. Use 'store', 'recall', or 'list'."})

        except Exception as e:
            logger.exception("memory_store failed")
            return json.dumps({"error": str(e)})
