"""
Graph storage client — NetworkX persistence wrapper.

Reference: amd-hackathon/knowledge/graph_builder.py for graph serialization.
"""

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import networkx as nx
from networkx.readwrite import json_graph

from app.config import settings

logger = logging.getLogger(__name__)


def _graph_dir() -> Path:
    return settings.STORAGE_PATH / "graph_db"


def save_graph(graph: nx.MultiDiGraph, document_id: str) -> str:
    """Save a NetworkX graph to JSON file."""
    graph_dir = _graph_dir()
    graph_dir.mkdir(parents=True, exist_ok=True)

    filepath = graph_dir / f"{document_id}.json"
    data = json_graph.node_link_data(graph)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)

    logger.info("Saved graph for %s (%d nodes, %d edges)", document_id, graph.number_of_nodes(), graph.number_of_edges())
    return str(filepath)


def load_graph(document_id: str) -> Optional[nx.MultiDiGraph]:
    """Load a graph from JSON file."""
    filepath = _graph_dir() / f"{document_id}.json"
    if not filepath.exists():
        return None

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    return json_graph.node_link_graph(data, directed=True, multigraph=True)


def load_all_graphs() -> nx.MultiDiGraph:
    """Load and merge all per-document graphs."""
    merged = nx.MultiDiGraph()
    graph_dir = _graph_dir()

    if not graph_dir.exists():
        return merged

    for filepath in graph_dir.glob("*.json"):
        try:
            g = load_graph(filepath.stem)
            if g:
                merged = nx.compose(merged, g)
        except Exception as e:
            logger.warning("Failed to load graph %s: %s", filepath.name, e)

    logger.info("Merged graph: %d nodes, %d edges", merged.number_of_nodes(), merged.number_of_edges())
    return merged


def delete_graph(document_id: str) -> bool:
    """Delete a graph file."""
    filepath = _graph_dir() / f"{document_id}.json"
    if filepath.exists():
        filepath.unlink()
        return True
    return False


def list_graphs() -> List[str]:
    """List all stored graph document IDs."""
    graph_dir = _graph_dir()
    if not graph_dir.exists():
        return []
    return [p.stem for p in graph_dir.glob("*.json")]


def graph_stats() -> Dict[str, Any]:
    """Get aggregated graph statistics."""
    graph_ids = list_graphs()
    total_nodes = 0
    total_edges = 0

    for gid in graph_ids:
        g = load_graph(gid)
        if g:
            total_nodes += g.number_of_nodes()
            total_edges += g.number_of_edges()

    return {
        "graph_count": len(graph_ids),
        "total_nodes": total_nodes,
        "total_edges": total_edges,
    }
