"""
Memory API — store and recall user memory / notes.
"""

import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.memory.manager import MemoryManager
from app.core.memory.service import MemoryService

logger = logging.getLogger(__name__)
router = APIRouter()

_memory_service = MemoryService()


class MemoryStoreRequest(BaseModel):
    content: str
    tags: Optional[List[str]] = None
    category: Optional[str] = None


class MemoryItem(BaseModel):
    id: str
    content: str
    tags: List[str] = []
    category: str = "general"
    created_at: str


class MemoryRecallRequest(BaseModel):
    query: str
    top_k: int = 5


class MemoryRecallResponse(BaseModel):
    query: str
    memories: List[MemoryItem]


@router.post("/store", response_model=MemoryItem)
async def store_memory(req: MemoryStoreRequest):
    """Store a piece of information in long-term memory."""
    try:
        item = _memory_service.store(
            content=req.content,
            tags=req.tags or [],
            category=req.category or "general",
        )
        return MemoryItem(**item)
    except Exception as e:
        logger.exception("Memory store failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/recall", response_model=MemoryRecallResponse)
async def recall_memory(req: MemoryRecallRequest):
    """Recall relevant memories using semantic search."""
    try:
        memories = _memory_service.recall(query=req.query, top_k=req.top_k)
        return MemoryRecallResponse(
            query=req.query,
            memories=[MemoryItem(**m) for m in memories],
        )
    except Exception as e:
        logger.exception("Memory recall failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[MemoryItem])
async def list_memories(category: Optional[str] = None):
    """List all stored memories, optionally filtered by category."""
    memories = _memory_service.list_all(category=category)
    return [MemoryItem(**m) for m in memories]
