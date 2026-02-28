"""
Hybrid retriever — combines vector search with knowledge graph traversal.

Reference: amd-hackathon/retrieval/hybrid_planner.py + graph_expander.py
"""

import logging
import re
from typing import Any, Dict, List, Optional

from app.core.rag.embeddings import similarity_search
from app.core.rag.ranker import rerank_chunks
from app.core.knowledge_graph.service import GraphService

logger = logging.getLogger(__name__)


class QueryClassifier:
    """Classify query intent to determine retrieval mode.

    Reference: amd-hackathon/retrieval/hybrid_planner.py
    """

    ENTITY_PATTERNS = [
        re.compile(r"\brelationship between\b", re.IGNORECASE),
        re.compile(r"\bhow.*related\b", re.IGNORECASE),
        re.compile(r"\bcompare\b", re.IGNORECASE),
        re.compile(r"\bwho is\b", re.IGNORECASE),
        re.compile(r"\bentity\b", re.IGNORECASE),
    ]

    DOCUMENT_PATTERNS = [
        re.compile(r"\bpage\b", re.IGNORECASE),
        re.compile(r"\bsection\b", re.IGNORECASE),
        re.compile(r"\bsummary\b", re.IGNORECASE),
        re.compile(r"\bchapter\b", re.IGNORECASE),
    ]

    def classify(self, query: str) -> str:
        """Return 'document', 'entity', or 'hybrid'."""
        has_entity = any(p.search(query) for p in self.ENTITY_PATTERNS)
        has_document = any(p.search(query) for p in self.DOCUMENT_PATTERNS)

        if has_entity and has_document:
            return "hybrid"
        if has_entity:
            return "entity"
        if has_document:
            return "document"
        return "hybrid"


_classifier = QueryClassifier()
_graph_service = GraphService()


def hybrid_retrieve(
    query: str,
    document_id: Optional[str] = None,
    top_k: int = 8,
) -> Dict[str, Any]:
    """Execute hybrid retrieval combining vector search and knowledge graph.

    Returns dict with 'chunks', 'mode', and 'contributing_entities'.
    """
    mode = _classifier.classify(query)

    # Vector search
    vector_results = []
    if mode in ("document", "hybrid"):
        vector_results = similarity_search(
            query=query,
            document_id=document_id,
            top_k=top_k * 2,  # Fetch more for reranking
        )

    # Knowledge graph search
    kg_results = []
    contributing_entities = []
    if mode in ("entity", "hybrid"):
        kg_results, contributing_entities = _knowledge_graph_search(query, top_k)

    # Merge results
    if mode == "document":
        merged = vector_results
    elif mode == "entity":
        merged = kg_results if kg_results else vector_results
    else:
        # Hybrid: merge and deduplicate
        seen = {}
        for chunk in vector_results + kg_results:
            cid = chunk["chunk_id"]
            if cid not in seen or chunk["score"] > seen[cid]["score"]:
                seen[cid] = chunk
        merged = sorted(seen.values(), key=lambda x: x["score"], reverse=True)

    # Rerank
    ranked = rerank_chunks(query, merged[:top_k * 2])

    return {
        "chunks": ranked[:top_k],
        "mode": mode,
        "contributing_entities": contributing_entities,
    }


def _knowledge_graph_search(query: str, top_k: int):
    """Search the knowledge graph for relevant entities and their chunks.

    Reference: amd-hackathon/retrieval/hybrid_planner.py _run_knowledge_search
    """
    graph = _graph_service.graph
    if graph.number_of_nodes() == 0:
        return [], []

    # Tokenize query and match against entity names
    query_tokens = set(query.lower().split())
    matched_entities = []

    for node, data in graph.nodes(data=True):
        if data.get("type") != "entity":
            continue

        name = data.get("name", "").lower()
        name_tokens = set(name.split())

        # Check token overlap
        overlap = query_tokens & name_tokens
        if overlap:
            score = len(overlap) / max(len(name_tokens), 1)
            matched_entities.append((node, score, data))

    matched_entities.sort(key=lambda x: x[1], reverse=True)
    matched_entities = matched_entities[:10]

    contributing = [e[2].get("name", e[0]) for e in matched_entities]

    # Follow mentions edges to find relevant chunks
    chunk_scores = {}
    for entity_id, entity_score, _ in matched_entities:
        for _, target, edge_data in graph.edges(entity_id, data=True):
            if edge_data.get("relation") == "mentions" and target.startswith("chunk:"):
                chunk_id = target.replace("chunk:", "")
                if chunk_id not in chunk_scores or entity_score > chunk_scores[chunk_id]:
                    chunk_scores[chunk_id] = entity_score

    results = []
    for chunk_id, score in sorted(chunk_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]:
        results.append({
            "chunk_id": chunk_id,
            "score": score,
            "text": "",  # Text will be filled from vector store if available
            "metadata": {},
            "source": "knowledge_graph",
        })

    return results, contributing
