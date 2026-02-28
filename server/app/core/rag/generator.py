"""
Answer generator — generates final answers from retrieved chunks using LLM.

Reference: onpremdoc/retrivalAgentE.py generate_answer node.
"""

import logging
from typing import Dict, List

from app.config import settings

logger = logging.getLogger(__name__)

ANSWER_PROMPT = """You are a knowledgeable assistant. Answer the user's question
based on the provided context chunks. Be concise and accurate.

If the context doesn't contain enough information, say so honestly.
Cite relevant parts of the context when possible.

Question: {query}

Context:
{context}

Answer:"""


def generate_answer(query: str, chunks: List[Dict]) -> str:
    """Generate an answer using retrieved chunks and LLM.

    Falls back to a context-only summary if LLM is unavailable.
    """
    if not chunks:
        return "No relevant information found in the knowledge base."

    # Build context from top chunks
    context_parts = []
    for i, chunk in enumerate(chunks[:8], 1):
        text = chunk.get("text", "")
        heading = chunk.get("metadata", {}).get("heading", "")
        prefix = f"[{i}] {heading}: " if heading else f"[{i}] "
        context_parts.append(f"{prefix}{text[:500]}")

    context = "\n\n".join(context_parts)
    prompt = ANSWER_PROMPT.format(query=query, context=context)

    try:
        llm = settings.get_llm()
        response = llm.invoke(prompt)
        answer = response if isinstance(response, str) else str(response)
        return answer.strip()
    except Exception as e:
        logger.warning("LLM generation failed: %s — returning context summary", e)
        return _fallback_answer(query, chunks)


def _fallback_answer(query: str, chunks: List[Dict]) -> str:
    """Fallback: return formatted chunk summaries when LLM is unavailable."""
    lines = [f"Based on {len(chunks)} relevant chunks:\n"]
    for i, chunk in enumerate(chunks[:5], 1):
        text = chunk.get("text", "")[:300]
        heading = chunk.get("metadata", {}).get("heading", "")
        if heading:
            lines.append(f"**{i}. {heading}**")
        lines.append(f"{text}\n")
    return "\n".join(lines)
