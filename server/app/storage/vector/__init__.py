"""Vector storage module."""

from .client import (
    get_client,
    get_collection,
    list_collections,
    delete_collection,
    upsert_embeddings,
    query_vectors,
    collection_stats,
)

__all__ = [
    "get_client",
    "get_collection",
    "list_collections",
    "delete_collection",
    "upsert_embeddings",
    "query_vectors",
    "collection_stats",
]
