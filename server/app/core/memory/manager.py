"""
Memory manager — stores and retrieves user memories using ChromaDB.

Memories are user-annotated knowledge snippets that persist across sessions.
"""

import hashlib
import logging
import time
from datetime import datetime
from typing import Any, Dict, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)

_COLLECTION_NAME = "secondbrain_memories"


def _get_collection():
    """Get or create the memories ChromaDB collection."""
    import chromadb

    client = chromadb.PersistentClient(path=str(settings.STORAGE_PATH / "vector_db"))
    return client.get_or_create_collection(
        name=_COLLECTION_NAME,
        metadata={"hnsw:space": "l2"},
    )


def _generate_embedding(text: str) -> List[float]:
    """Generate embedding for memory text."""
    if settings.INFERENCE_PROVIDER == "ollama":
        import httpx

        resp = httpx.post(
            f"{settings.OLLAMA_BASE_URL}/api/embeddings",
            json={"model": settings.EMBEDDING_MODEL, "prompt": text},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["embedding"]
    else:
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer(settings.EMBEDDING_MODEL)
        return model.encode(text).tolist()


class MemoryManager:
    """Manages storage and retrieval of user memories."""

    def __init__(self):
        self._collection = None

    @property
    def collection(self):
        if self._collection is None:
            self._collection = _get_collection()
        return self._collection

    def store(
        self,
        content: str,
        tags: Optional[List[str]] = None,
        context: Optional[str] = None,
        source: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Store a new memory.

        Args:
            content: The memory text to remember.
            tags: Optional tags for categorization.
            context: Optional context about when/why this was stored.
            source: Optional source reference (document, conversation, etc.)
        """
        memory_id = hashlib.sha256(
            f"{content}:{time.time()}".encode()
        ).hexdigest()[:16]

        metadata = {
            "created_at": datetime.now().isoformat(),
            "tags": ",".join(tags) if tags else "",
            "context": context or "",
            "source": source or "",
            "content_length": len(content),
        }

        embedding = _generate_embedding(content)

        self.collection.upsert(
            ids=[memory_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata],
        )

        logger.info("Stored memory %s (%d chars)", memory_id, len(content))

        return {
            "memory_id": memory_id,
            "content": content,
            "metadata": metadata,
        }

    def recall(
        self,
        query: str,
        n_results: int = 5,
        tags_filter: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Recall memories by semantic similarity.

        Args:
            query: Query text to search for.
            n_results: Maximum number of results.
            tags_filter: Optional list of tags to filter by.
        """
        embedding = _generate_embedding(query)

        where_filter = None
        if tags_filter:
            # ChromaDB supports $contains for string fields
            where_filter = {
                "$or": [{"tags": {"$contains": tag}} for tag in tags_filter]
            }

        try:
            results = self.collection.query(
                query_embeddings=[embedding],
                n_results=min(n_results, self.collection.count() or 1),
                where=where_filter,
                include=["documents", "metadatas", "distances"],
            )
        except Exception as e:
            logger.warning("Memory recall failed: %s", e)
            return []

        memories = []
        if results and results.get("ids"):
            for i, memory_id in enumerate(results["ids"][0]):
                distance = results["distances"][0][i] if results.get("distances") else 0
                similarity = 1 / (1 + distance / 150)
                memories.append({
                    "memory_id": memory_id,
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i] if results.get("metadatas") else {},
                    "similarity": round(similarity, 4),
                })

        return memories

    def list_all(
        self,
        limit: int = 50,
        offset: int = 0,
    ) -> Dict[str, Any]:
        """List all stored memories."""
        total = self.collection.count()
        if total == 0:
            return {"memories": [], "total": 0}

        results = self.collection.get(
            limit=limit,
            offset=offset,
            include=["documents", "metadatas"],
        )

        memories = []
        if results and results.get("ids"):
            for i, memory_id in enumerate(results["ids"]):
                memories.append({
                    "memory_id": memory_id,
                    "content": results["documents"][i],
                    "metadata": results["metadatas"][i] if results.get("metadatas") else {},
                })

        return {"memories": memories, "total": total}

    def delete(self, memory_id: str) -> bool:
        """Delete a memory by ID."""
        try:
            self.collection.delete(ids=[memory_id])
            logger.info("Deleted memory %s", memory_id)
            return True
        except Exception as e:
            logger.warning("Failed to delete memory %s: %s", memory_id, e)
            return False

    def update_tags(self, memory_id: str, tags: List[str]) -> bool:
        """Update tags on an existing memory."""
        try:
            existing = self.collection.get(ids=[memory_id], include=["metadatas"])
            if not existing or not existing["ids"]:
                return False

            metadata = existing["metadatas"][0]
            metadata["tags"] = ",".join(tags)
            self.collection.update(ids=[memory_id], metadatas=[metadata])
            return True
        except Exception as e:
            logger.warning("Failed to update tags for %s: %s", memory_id, e)
            return False
