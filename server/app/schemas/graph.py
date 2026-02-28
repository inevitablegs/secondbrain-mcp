"""
Graph schemas — Pydantic models for knowledge graph operations.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class GraphEntity(BaseModel):
    """An entity in the knowledge graph."""
    entity_key: str
    name: str
    entity_type: str
    description: Optional[str] = None
    mention_count: int = 1
    confidence: float = 1.0


class GraphRelation(BaseModel):
    """A relation between entities."""
    source: str
    target: str
    relation_type: str
    weight: float = 1.0


class GraphNeighbor(BaseModel):
    """A neighbor of an entity with traversal info."""
    entity_key: str
    name: str
    entity_type: str
    relation_type: str
    direction: str = "outgoing"  # outgoing | incoming
    depth: int = 1


class GraphStatsResponse(BaseModel):
    """Knowledge graph statistics."""
    total_nodes: int
    total_edges: int
    entity_count: int
    chunk_count: int
    graph_count: int


class GraphNeighborsRequest(BaseModel):
    """Request for entity neighbors."""
    entity_id: str
    max_depth: int = Field(default=2, ge=1, le=5)
    max_results: int = Field(default=20, ge=1, le=100)


class GraphNeighborsResponse(BaseModel):
    """Response for entity neighbors."""
    entity_id: str
    neighbors: List[GraphNeighbor]
    total: int


class GraphEntitiesResponse(BaseModel):
    """Response for entity listing."""
    entities: List[GraphEntity]
    total: int
