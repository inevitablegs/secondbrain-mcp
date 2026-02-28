"""
Knowledge graph service — high-level API for graph queries.

Reference: amd-hackathon/retrieval/graph_expander.py for BFS traversal.
"""

import logging
from collections import defaultdict
from typing import Any, Dict, List, Optional

import networkx as nx

from app.core.knowledge_graph.builder import load_all_graphs, load_graph

logger = logging.getLogger(__name__)


class GraphService:
    """Service for querying the knowledge graph."""

    def __init__(self):
        self._graph: Optional[nx.MultiDiGraph] = None

    @property
    def graph(self) -> nx.MultiDiGraph:
        if self._graph is None:
            self._graph = load_all_graphs()
        return self._graph

    def reload(self):
        """Force reload from disk."""
        self._graph = None

    def get_stats(self, document_id: Optional[str] = None) -> Dict[str, Any]:
        """Get graph statistics."""
        g = load_graph(document_id) if document_id else self.graph

        entity_types = defaultdict(int)
        total_entities = 0
        total_chunks = 0

        for node, data in g.nodes(data=True):
            node_type = data.get("type", "")
            if node_type == "entity":
                total_entities += 1
                entity_types[data.get("entity_type", "OTHER")] += 1
            elif node_type == "chunk":
                total_chunks += 1

        return {
            "total_entities": total_entities,
            "total_relations": g.number_of_edges(),
            "total_chunks": total_chunks,
            "entity_types": dict(entity_types),
        }

    def list_entities(
        self,
        document_id: Optional[str] = None,
        entity_type: Optional[str] = None,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """List entities in the graph."""
        g = load_graph(document_id) if document_id else self.graph
        entities = []

        for node, data in g.nodes(data=True):
            if data.get("type") != "entity":
                continue
            if entity_type and data.get("entity_type", "").lower() != entity_type.lower():
                continue

            entities.append({
                "id": node,
                "name": data.get("name", node),
                "entity_type": data.get("entity_type", "OTHER"),
                "description": data.get("description", ""),
                "source_chunks": list(data.get("source_chunks", [])),
            })

            if len(entities) >= limit:
                break

        return entities

    def get_neighbors(
        self,
        entity_id: str,
        max_hops: int = 2,
    ) -> Dict[str, Any]:
        """Get neighboring entities using BFS traversal.

        Reference: amd-hackathon/retrieval/graph_expander.py
        """
        g = self.graph

        # Normalize entity ID
        if not entity_id.startswith("entity:"):
            entity_id = f"entity:{entity_id.strip().lower()}"

        if entity_id not in g:
            raise KeyError(f"Entity {entity_id} not found in graph")

        entity_data = dict(g.nodes[entity_id])
        entity = {
            "id": entity_id,
            "name": entity_data.get("name", entity_id),
            "entity_type": entity_data.get("entity_type", "OTHER"),
            "description": entity_data.get("description", ""),
            "source_chunks": list(entity_data.get("source_chunks", [])),
        }

        # BFS to find neighbors
        visited = {entity_id}
        queue = [(entity_id, 0)]
        neighbors = []
        relations = []

        while queue:
            current, depth = queue.pop(0)
            if depth >= max_hops:
                continue

            for _, target, edge_data in g.edges(current, data=True):
                if target not in visited:
                    visited.add(target)
                    target_data = dict(g.nodes.get(target, {}))

                    if target_data.get("type") == "entity":
                        neighbors.append({
                            "id": target,
                            "name": target_data.get("name", target),
                            "entity_type": target_data.get("entity_type", "OTHER"),
                            "description": target_data.get("description", ""),
                            "source_chunks": list(target_data.get("source_chunks", [])),
                        })
                        queue.append((target, depth + 1))

                    relations.append({
                        "source": current,
                        "target": target,
                        "relation": edge_data.get("relation", "related_to"),
                        "evidence": edge_data.get("evidence", ""),
                    })

            # Also check incoming edges
            for source, _, edge_data in g.in_edges(current, data=True):
                if source not in visited:
                    visited.add(source)
                    source_data = dict(g.nodes.get(source, {}))

                    if source_data.get("type") == "entity":
                        neighbors.append({
                            "id": source,
                            "name": source_data.get("name", source),
                            "entity_type": source_data.get("entity_type", "OTHER"),
                            "description": source_data.get("description", ""),
                            "source_chunks": list(source_data.get("source_chunks", [])),
                        })
                        queue.append((source, depth + 1))

                    relations.append({
                        "source": source,
                        "target": current,
                        "relation": edge_data.get("relation", "related_to"),
                        "evidence": edge_data.get("evidence", ""),
                    })

        return {
            "entity": entity,
            "neighbors": neighbors,
            "relations": relations,
        }
