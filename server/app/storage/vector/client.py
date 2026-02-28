"""
Vector storage client — ChromaDB wrapper with collection management.
"""

import logging
from typing import Any, Dict, List, Optional

import chromadb

from app.config import settings

logger = logging.getLogger(__name__)

_client: Optional[chromadb.ClientAPI] = None


def get_client() -> chromadb.ClientAPI:
    """Get or create persistent ChromaDB client."""
    global _client
    if _client is None:
        db_path = str(settings.STORAGE_PATH / "vector_db")
        _client = chromadb.PersistentClient(path=db_path)
        logger.info("ChromaDB client initialized at %s", db_path)
    return _client


def get_collection(name: str, create: bool = True) -> Optional[chromadb.Collection]:
    """Get a collection by name."""
    client = get_client()
    if create:
        return client.get_or_create_collection(
            name=name, metadata={"hnsw:space": "l2"}
        )
    try:
        return client.get_collection(name=name)
    except Exception:
        return None


def list_collections() -> List[str]:
    """List all collection names."""
    client = get_client()
    return [c.name for c in client.list_collections()]


def delete_collection(name: str) -> bool:
    """Delete a collection by name."""
    try:
        client = get_client()
        client.delete_collection(name=name)
        logger.info("Deleted collection: %s", name)
        return True
    except Exception as e:
        logger.warning("Failed to delete collection %s: %s", name, e)
        return False


def upsert_embeddings(
    collection_name: str,
    ids: List[str],
    embeddings: List[List[float]],
    documents: List[str],
    metadatas: Optional[List[Dict[str, Any]]] = None,
    batch_size: int = 100,
) -> int:
    """Upsert embeddings in batches."""
    collection = get_collection(collection_name)
    total = 0

    for i in range(0, len(ids), batch_size):
        batch_ids = ids[i : i + batch_size]
        batch_emb = embeddings[i : i + batch_size]
        batch_docs = documents[i : i + batch_size]
        batch_meta = metadatas[i : i + batch_size] if metadatas else None

        collection.upsert(
            ids=batch_ids,
            embeddings=batch_emb,
            documents=batch_docs,
            metadatas=batch_meta,
        )
        total += len(batch_ids)

    logger.info("Upserted %d vectors to %s", total, collection_name)
    return total


def query_vectors(
    collection_name: str,
    query_embedding: List[float],
    n_results: int = 10,
    where: Optional[Dict] = None,
) -> Dict[str, Any]:
    """Query a collection by embedding."""
    collection = get_collection(collection_name, create=False)
    if collection is None:
        return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

    count = collection.count()
    if count == 0:
        return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

    return collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, count),
        where=where,
        include=["documents", "metadatas", "distances"],
    )


def collection_stats(collection_name: str) -> Dict[str, Any]:
    """Get stats for a collection."""
    collection = get_collection(collection_name, create=False)
    if collection is None:
        return {"exists": False, "count": 0}
    return {"exists": True, "count": collection.count(), "name": collection_name}
