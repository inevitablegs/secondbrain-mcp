"""
Memory service — high-level API for memory operations.

Wraps MemoryManager with convenience methods for the API and MCP layers.
"""

import logging
from typing import Any, Dict, List, Optional

from .manager import MemoryManager

logger = logging.getLogger(__name__)

# Module-level singleton
_manager: Optional[MemoryManager] = None


def _get_manager() -> MemoryManager:
    global _manager
    if _manager is None:
        _manager = MemoryManager()
    return _manager


def store_memory(
    content: str,
    tags: Optional[List[str]] = None,
    context: Optional[str] = None,
    source: Optional[str] = None,
) -> Dict[str, Any]:
    """Store a new memory (convenience wrapper)."""
    return _get_manager().store(
        content=content, tags=tags, context=context, source=source
    )


def recall_memories(
    query: str,
    n_results: int = 5,
    tags_filter: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """Recall memories by semantic similarity (convenience wrapper)."""
    return _get_manager().recall(
        query=query, n_results=n_results, tags_filter=tags_filter
    )


def list_memories(limit: int = 50, offset: int = 0) -> Dict[str, Any]:
    """List all stored memories."""
    return _get_manager().list_all(limit=limit, offset=offset)


def delete_memory(memory_id: str) -> bool:
    """Delete a memory."""
    return _get_manager().delete(memory_id)


def update_memory_tags(memory_id: str, tags: List[str]) -> bool:
    """Update tags on a memory."""
    return _get_manager().update_tags(memory_id, tags)


def memory_stats() -> Dict[str, Any]:
    """Get memory collection statistics."""
    manager = _get_manager()
    total = manager.collection.count()
    return {
        "total_memories": total,
        "collection_name": manager.collection.name,
    }


def _parse_tags(raw: Any) -> List[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        return [str(t).strip() for t in raw if str(t).strip()]
    if isinstance(raw, str):
        return [t.strip() for t in raw.split(",") if t.strip()]
    return [str(raw).strip()] if str(raw).strip() else []


class MemoryService:
    """Service class used by the FastAPI layer (kept intentionally thin)."""

    def __init__(self, manager: Optional[MemoryManager] = None) -> None:
        self._manager = manager or _get_manager()

    def store(self, content: str, tags: List[str], category: str = "general") -> Dict[str, Any]:
        result = self._manager.store(content=content, tags=tags, context=category, source="api")
        metadata = result.get("metadata") or {}
        return {
            "id": result.get("memory_id", ""),
            "content": result.get("content", ""),
            "tags": list(tags or []),
            "category": category,
            "created_at": metadata.get("created_at", ""),
        }

    def recall(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        results = self._manager.recall(query=query, n_results=top_k)
        memories: List[Dict[str, Any]] = []
        for r in results:
            md = r.get("metadata") or {}
            memories.append(
                {
                    "id": r.get("memory_id", ""),
                    "content": r.get("content", ""),
                    "tags": _parse_tags(md.get("tags")),
                    "category": md.get("category") or md.get("context") or "general",
                    "created_at": md.get("created_at", ""),
                }
            )
        return memories

    def list_all(self, category: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        results = self._manager.list_all(limit=limit, offset=offset)
        items = results.get("memories") or []

        memories: List[Dict[str, Any]] = []
        for item in items:
            md = item.get("metadata") or {}
            item_category = md.get("category") or md.get("context") or "general"
            if category and item_category != category:
                continue
            memories.append(
                {
                    "id": item.get("memory_id", ""),
                    "content": item.get("content", ""),
                    "tags": _parse_tags(md.get("tags")),
                    "category": item_category,
                    "created_at": md.get("created_at", ""),
                }
            )
        return memories
