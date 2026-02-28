"""
Knowledge graph builder — constructs a MultiDiGraph from extracted entities.

Reference: amd-hackathon/knowledge/graph_builder.py
"""

import json
import logging
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List

import networkx as nx

from app.config import settings
from app.core.knowledge_graph.extractor import extract_entities_and_relations

logger = logging.getLogger(__name__)


def _entity_key(name: str) -> str:
    """Normalize entity name to a canonical key."""
    return name.strip().lower()


def build_knowledge_graph(document_id: str, chunks) -> nx.MultiDiGraph:
    """Build a knowledge graph from document chunks.

    1. Extract entities and relations from each chunk using LLM
    2. Build a NetworkX MultiDiGraph with entity and chunk nodes
    3. Persist to disk

    Reference: amd-hackathon/knowledge/graph_builder.py
    """
    graph = nx.MultiDiGraph()
    entity_nodes: Dict[str, Dict] = {}

    for chunk in chunks:
        # Extract entities and relations from each chunk
        extraction = extract_entities_and_relations(
            text=chunk.text,
            chunk_id=chunk.chunk_id,
            intensity="minimal" if chunk.char_count < 3000 else "moderate",
        )

        chunk_node_id = f"chunk:{chunk.chunk_id}"
        graph.add_node(
            chunk_node_id,
            type="chunk",
            chunk_id=chunk.chunk_id,
            heading=chunk.heading,
            section_path=chunk.section_path,
        )

        # Add entity nodes and edges
        for entity in extraction.get("entities", []):
            name = entity.get("name")
            if not name:
                continue
            key = _entity_key(name)
            node_id = f"entity:{key}"

            if node_id not in entity_nodes:
                entity_nodes[node_id] = {
                    "type": "entity",
                    "name": name,
                    "entity_type": entity.get("type", "OTHER"),
                    "description": entity.get("description", ""),
                    "aliases": entity.get("aliases", []),
                    "documents": set([document_id]),
                    "source_chunks": set(),
                }
            entity_nodes[node_id]["source_chunks"].add(chunk.chunk_id)

            # Entity → Chunk mention edge
            graph.add_edge(node_id, chunk_node_id, relation="mentions")

        # Add relation edges
        for relation in extraction.get("relations", []):
            source = relation.get("source")
            target = relation.get("target")
            rel_type = relation.get("relation")
            if not source or not target or not rel_type:
                continue

            source_node = f"entity:{_entity_key(source)}"
            target_node = f"entity:{_entity_key(target)}"

            # Ensure both entity nodes exist
            for nid, name in [(source_node, source), (target_node, target)]:
                if nid not in entity_nodes:
                    entity_nodes[nid] = {
                        "type": "entity",
                        "name": name,
                        "entity_type": "OTHER",
                        "description": "",
                        "aliases": [],
                        "documents": set([document_id]),
                        "source_chunks": set(),
                    }

            graph.add_edge(
                source_node,
                target_node,
                relation=rel_type,
                evidence=relation.get("evidence", ""),
                chunk_id=chunk.chunk_id,
            )

    # Add all entity nodes to graph
    for node_id, data in entity_nodes.items():
        serializable = {
            **data,
            "documents": list(data["documents"]),
            "source_chunks": list(data["source_chunks"]),
        }
        graph.add_node(node_id, **serializable)

    # Persist graph
    _save_graph(graph, document_id)

    logger.info(
        "Built knowledge graph for %s: %d nodes, %d edges",
        document_id, graph.number_of_nodes(), graph.number_of_edges(),
    )
    return graph


def _save_graph(graph: nx.MultiDiGraph, document_id: str) -> Path:
    """Persist graph to disk as node-link JSON."""
    graph_dir = Path(settings.GRAPH_PERSIST_DIR)
    graph_dir.mkdir(parents=True, exist_ok=True)
    graph_path = graph_dir / f"{document_id}_knowledge_graph.json"

    data = nx.node_link_data(graph)
    with open(graph_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)

    logger.info("Saved knowledge graph: %s", graph_path)
    return graph_path


def load_graph(document_id: str) -> nx.MultiDiGraph:
    """Load a persisted knowledge graph from disk."""
    graph_path = Path(settings.GRAPH_PERSIST_DIR) / f"{document_id}_knowledge_graph.json"
    if not graph_path.exists():
        return nx.MultiDiGraph()

    with open(graph_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return nx.node_link_graph(data)


def load_all_graphs() -> nx.MultiDiGraph:
    """Load and merge all persisted knowledge graphs."""
    merged = nx.MultiDiGraph()
    graph_dir = Path(settings.GRAPH_PERSIST_DIR)
    if not graph_dir.exists():
        return merged

    for graph_file in graph_dir.glob("*_knowledge_graph.json"):
        try:
            with open(graph_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            g = nx.node_link_graph(data)
            merged = nx.compose(merged, g)
        except Exception as e:
            logger.warning("Failed to load graph %s: %s", graph_file, e)

    return merged
