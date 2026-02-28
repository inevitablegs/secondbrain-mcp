"""
MCP Tool: graph_query — query the knowledge graph.
"""

import json
import logging

logger = logging.getLogger(__name__)


def register(mcp):
    @mcp.tool()
    def graph_query(entity_name: str = "", document_id: str = "", action: str = "stats") -> str:
        """Query the knowledge graph. Actions: 'stats' for overview, 'neighbors' for entity relations, 'entities' to list entities."""
        from app.core.knowledge_graph.service import GraphService

        service = GraphService()

        try:
            if action == "stats":
                stats = service.get_stats(document_id=document_id or None)
                return json.dumps(stats, indent=2)

            elif action == "neighbors" and entity_name:
                result = service.get_neighbors(entity_id=entity_name, max_hops=2)
                return json.dumps(result, indent=2, default=str)

            elif action == "entities":
                entities = service.list_entities(
                    document_id=document_id or None,
                    limit=50,
                )
                return json.dumps({"entities": entities, "count": len(entities)}, indent=2)

            else:
                return json.dumps({"error": "Provide action='stats|neighbors|entities'. For neighbors, also provide entity_name."})

        except Exception as e:
            logger.exception("graph_query failed")
            return json.dumps({"error": str(e)})
