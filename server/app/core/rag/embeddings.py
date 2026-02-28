"""
Embeddings — generate and store vector embeddings in ChromaDB.

Reference: amd-hackathon/ingestion/vectorizer_e.py for embedding logic,
token tracking, and similarity edge computation.
"""

import logging
from pathlib import Path
from typing import List

import chromadb

from app.config import settings

logger = logging.getLogger(__name__)


class TokenTracker:
    """Track token usage for embeddings.

    Reference: amd-hackathon/ingestion/vectorizer_e.py TokenTracker
    """

    def __init__(self, max_chars: int = 2000, max_tokens: int = 1500):
        self.max_chars = max_chars
        self.max_tokens = max_tokens
        self.total_tokens = 0
        self.truncated_count = 0

    def truncate(self, text: str) -> str:
        """Truncate text to fit within embedding model limits."""
        if len(text) <= self.max_chars:
            return text
        self.truncated_count += 1
        return text[: self.max_chars]

    def estimate_tokens(self, text: str) -> int:
        """Estimate token count (~1.3x word count for WordPiece models)."""
        word_count = len(text.split())
        return int(word_count * 1.3)


def generate_and_store_embeddings(document_id: str, chunks) -> int:
    """Generate embeddings for document chunks and store in ChromaDB.

    Returns the number of chunks stored.
    """
    if not chunks:
        return 0

    tracker = TokenTracker(
        max_chars=settings.EMBEDDING_MAX_CHARS,
        max_tokens=settings.EMBEDDING_MAX_TOKENS,
    )

    # Get embedding client
    embeddings_client = settings.get_embeddings()

    # Prepare texts and metadata
    texts = []
    metadatas = []
    ids = []

    for chunk in chunks:
        text = tracker.truncate(chunk.text)
        texts.append(text)
        ids.append(chunk.chunk_id)
        metadatas.append({
            "document_id": chunk.document_id,
            "heading": chunk.heading,
            "section_path": chunk.section_path,
            "chunk_index": chunk.chunk_index,
            "chunk_type": chunk.metadata.get("chunk_type", "prose"),
            "has_table": str(chunk.has_table),
            "has_code": str(chunk.has_code),
            "char_count": chunk.char_count,
        })
        tracker.total_tokens += tracker.estimate_tokens(text)

    # Generate embeddings
    try:
        embedding_vectors = embeddings_client.embed_documents(texts)
    except Exception as e:
        logger.error("Embedding generation failed: %s", e)
        raise

    # Store in ChromaDB
    persist_dir = Path(settings.CHROMA_PERSIST_DIR)
    persist_dir.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(path=str(persist_dir))
    collection = client.get_or_create_collection(
        name=f"doc_{document_id}",
        metadata={"hnsw:space": "l2"},
    )

    # Batch upsert (ChromaDB has a max batch size)
    batch_size = 100
    for i in range(0, len(ids), batch_size):
        batch_end = min(i + batch_size, len(ids))
        collection.upsert(
            ids=ids[i:batch_end],
            embeddings=embedding_vectors[i:batch_end],
            documents=texts[i:batch_end],
            metadatas=metadatas[i:batch_end],
        )

    logger.info(
        "Stored %d embeddings for document %s (truncated: %d, est. tokens: %d)",
        len(ids), document_id, tracker.truncated_count, tracker.total_tokens,
    )
    return len(ids)


def get_vector_collection(document_id: str = None):
    """Get a ChromaDB collection for a document (or the global collection)."""
    persist_dir = Path(settings.CHROMA_PERSIST_DIR)
    client = chromadb.PersistentClient(path=str(persist_dir))

    if document_id:
        return client.get_or_create_collection(name=f"doc_{document_id}")

    # Return all collections merged (for cross-document search)
    return client


def similarity_search(query: str, document_id: str = None, top_k: int = 10):
    """Run a vector similarity search.

    Returns list of (chunk_id, score, metadata) tuples.
    """
    embeddings_client = settings.get_embeddings()
    query_embedding = embeddings_client.embed_query(query)

    persist_dir = Path(settings.CHROMA_PERSIST_DIR)
    client = chromadb.PersistentClient(path=str(persist_dir))

    results = []

    if document_id:
        collections = [client.get_or_create_collection(name=f"doc_{document_id}")]
    else:
        # Search across all collections
        collections = client.list_collections()

    for collection in collections:
        try:
            if hasattr(collection, 'name'):
                col = client.get_collection(collection.name)
            else:
                col = collection

            if col.count() == 0:
                continue

            query_result = col.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, col.count()),
                include=["documents", "metadatas", "distances"],
            )

            if query_result and query_result["ids"]:
                for i, chunk_id in enumerate(query_result["ids"][0]):
                    distance = query_result["distances"][0][i]
                    score = 1.0 / (1.0 + distance / 150.0)  # L2 to similarity
                    metadata = query_result["metadatas"][0][i] if query_result["metadatas"] else {}
                    text = query_result["documents"][0][i] if query_result["documents"] else ""

                    results.append({
                        "chunk_id": chunk_id,
                        "score": score,
                        "text": text,
                        "metadata": metadata,
                        "source": "vector",
                    })
        except Exception as e:
            logger.warning("Search in collection failed: %s", e)

    # Sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]
