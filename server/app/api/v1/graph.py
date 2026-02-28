"""
Graph API — knowledge graph queries and statistics.
"""

import logging
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.knowledge_graph.service import GraphService

logger = logging.getLogger(__name__)
router = APIRouter()

_graph_service = GraphService()


class GraphStatsResponse(BaseModel):
    total_entities: int
    total_relations: int
    total_chunks: int
    entity_types: Dict[str, int]


class EntityNode(BaseModel):
    id: str
    name: str
    entity_type: str
    description: str = ""
    source_chunks: List[str] = []


class RelationEdge(BaseModel):
    source: str
    target: str
    relation: str
    evidence: str = ""


class GraphNeighborsResponse(BaseModel):
    entity: EntityNode
    neighbors: List[EntityNode]
    relations: List[RelationEdge]


@router.get("/stats", response_model=GraphStatsResponse)
async def graph_stats(document_id: Optional[str] = None):
    """Get knowledge graph statistics."""
    try:
        stats = _graph_service.get_stats(document_id=document_id)
        return GraphStatsResponse(**stats)
    except Exception as e:
        logger.exception("Graph stats failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/entities", response_model=List[EntityNode])
async def list_entities(
    document_id: Optional[str] = None,
    entity_type: Optional[str] = None,
    limit: int = 50,
):
    """List entities in the knowledge graph."""
    try:
        entities = _graph_service.list_entities(
            document_id=document_id,
            entity_type=entity_type,
            limit=limit,
        )
        return [EntityNode(**e) for e in entities]
    except Exception as e:
        logger.exception("List entities failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/neighbors/{entity_id}", response_model=GraphNeighborsResponse)
async def get_neighbors(entity_id: str, max_hops: int = 2):
    """Get neighboring entities and relations for a given entity."""
    try:
        result = _graph_service.get_neighbors(entity_id=entity_id, max_hops=max_hops)
        return GraphNeighborsResponse(
            entity=EntityNode(**result["entity"]),
            neighbors=[EntityNode(**n) for n in result["neighbors"]],
            relations=[RelationEdge(**r) for r in result["relations"]],
        )
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Entity '{entity_id}' not found")
    except Exception as e:
        logger.exception("Get neighbors failed for %s", entity_id)
        raise HTTPException(status_code=500, detail=str(e))
