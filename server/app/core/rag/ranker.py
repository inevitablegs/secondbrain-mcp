"""
Chunk ranker — reranks retrieved chunks for relevance.
"""

import logging
import re
from typing import Dict, List

logger = logging.getLogger(__name__)


def rerank_chunks(query: str, chunks: List[Dict], boost_factor: float = 0.1) -> List[Dict]:
    """Rerank chunks using lexical overlap boost and source diversity.

    Simple heuristic ranker — can be replaced with a cross-encoder model.
    """
    if not chunks:
        return []

    query_tokens = set(query.lower().split())

    for chunk in chunks:
        base_score = chunk.get("score", 0.0)

        # Lexical overlap boost
        text = chunk.get("text", "")
        text_tokens = set(text.lower().split())
        overlap = len(query_tokens & text_tokens)
        lexical_boost = overlap * boost_factor * 0.05

        # Source diversity bonus (knowledge graph results get a slight boost)
        source_bonus = 0.02 if chunk.get("source") == "knowledge_graph" else 0.0

        # Table/code chunk bonus if query mentions them
        content_bonus = 0.0
        if re.search(r"\btable\b", query, re.IGNORECASE) and chunk.get("metadata", {}).get("has_table") == "True":
            content_bonus = 0.05
        if re.search(r"\bcode\b", query, re.IGNORECASE) and chunk.get("metadata", {}).get("has_code") == "True":
            content_bonus = 0.05

        chunk["score"] = base_score + lexical_boost + source_bonus + content_bonus

    chunks.sort(key=lambda x: x["score"], reverse=True)
    return chunks
