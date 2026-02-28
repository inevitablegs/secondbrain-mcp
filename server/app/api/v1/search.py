"""
Search API — LLM-routed assistant endpoint.

User sends a free-form query; the LLM decides whether to:
- search the local knowledge base (RAG over ingested content), or
- run multi-source web research,
and the API returns a normalized SearchResponse that the client chat UI understands.
"""

import logging
import time
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import settings
from app.core.rag.retriever import hybrid_retrieve
from app.core.rag.generator import generate_answer
from app.core.research.search import multi_source_search
from app.core.research.merger import deduplicate_results
from app.core.research.report import generate_research_report

logger = logging.getLogger(__name__)
router = APIRouter()


class SearchRequest(BaseModel):
    """Matches client-side SearchRequest with a few extras for back-compat."""

    query: str
    top_k: int = 8
    mode: Optional[str] = "hybrid"
    document_ids: Optional[List[str]] = None
    # Backwards compatibility with older tests
    document_id: Optional[str] = None


class SearchResult(BaseModel):
    """Matches client-side SearchResult type."""

    chunk_id: str
    content: str
    similarity: float
    document_id: str = ""
    document_title: str = ""
    metadata: dict = {}


class SearchResponse(BaseModel):
    """Matches client-side SearchResponse type."""

    results: List[SearchResult]
    answer: Optional[str] = None
    query_type: str
    total_chunks_searched: int
    processing_time_ms: float


_INTENT_PROMPT = """You are an assistant routing engine for a second-brain app.

User query: "{query}"

Choose the SINGLE best handler:
- kb_search  → question is mostly about user's own notes, documents, emails, meetings, or local knowledge.
- web_research → question clearly needs FRESH or external web information (news, current events, stats, public docs).

Reply with ONLY one word: kb_search or web_research.
"""


def _classify_intent(query: str) -> str:
    """Let the configured LLM choose between KB search and web research."""
    default_intent = "kb_search"
    try:
        llm = settings.get_llm()
        raw = llm.invoke(_INTENT_PROMPT.format(query=query))
        text = raw if isinstance(raw, str) else str(raw)
        lowered = text.strip().lower()
        if "web_research" in lowered or "web" in lowered or "internet" in lowered:
            return "web_research"
        if "kb_search" in lowered or "kb" in lowered or "local" in lowered:
            return "kb_search"
    except Exception as e:
        logger.warning("Intent classification failed (%s), falling back to heuristic.", e)

    # Heuristic fallback: newsy / temporal queries go to web
    q = query.lower()
    if any(word in q for word in ["latest", "today", "news", "current", "trending", "price of", "stock", "weather"]):
        return "web_research"
    return default_intent


def _run_kb_search(req: SearchRequest) -> dict:
    """Search local knowledge base via hybrid RAG."""
    retrieval_result = hybrid_retrieve(
        query=req.query,
        document_id=(req.document_id or (req.document_ids[0] if req.document_ids else None)),
        top_k=req.top_k,
    )

    chunks = retrieval_result["chunks"]
    answer = generate_answer(query=req.query, chunks=chunks)

    results: List[SearchResult] = []
    for c in chunks:
        meta = c.get("metadata", {}) or {}
        results.append(
            SearchResult(
                chunk_id=c.get("chunk_id", ""),
                content=c.get("text", ""),
                similarity=float(c.get("score", 0.0)),
                document_id=str(meta.get("document_id", "")),
                document_title=str(meta.get("heading", "")),
                metadata=meta,
            )
        )

    return {
        "results": results,
        "answer": answer,
        "query_type": "kb_search",
        "total_chunks_searched": len(chunks),
    }


def _run_web_research(req: SearchRequest) -> dict:
    """Run multi-source web research and map into SearchResult list."""
    raw_results = multi_source_search(
        query=req.query,
        sources=["tavily", "duckduckgo", "wikipedia"],
        max_results=req.top_k,
    )
    unique_results = deduplicate_results(raw_results)
    report = generate_research_report(req.query, unique_results)

    results: List[SearchResult] = []
    for i, r in enumerate(unique_results):
        results.append(
            SearchResult(
                chunk_id=f"web::{i}",
                content=r.get("full_content") or r.get("snippet") or "",
                similarity=float(r.get("relevance_score", 0.5)),
                document_id=r.get("url", ""),
                document_title=r.get("title", "Web result"),
                metadata={
                    "source_engine": r.get("source", ""),
                    "url": r.get("url", ""),
                    "snippet": r.get("snippet", ""),
                },
            )
        )

    return {
        "results": results,
        "answer": report,
        "query_type": "web_research",
        "total_chunks_searched": len(results),
    }


@router.post("", response_model=SearchResponse)
async def routed_search(req: SearchRequest):
    """
    LLM-routed search endpoint.

    - Uses the LLM (or heuristics) to pick between KB search and web research.
    - Returns a unified SearchResponse that the client chat UI can render.
    """
    started = time.perf_counter()
    try:
        intent = _classify_intent(req.query)
        if intent == "web_research":
            payload = _run_web_research(req)
        else:
            payload = _run_kb_search(req)

        elapsed_ms = (time.perf_counter() - started) * 1000.0

        return SearchResponse(
            results=payload["results"],
            answer=payload.get("answer"),
            query_type=payload["query_type"],
            total_chunks_searched=payload["total_chunks_searched"],
            processing_time_ms=elapsed_ms,
        )
    except Exception as e:
        logger.exception("Search failed for query: %s", req.query)
        raise HTTPException(status_code=500, detail=str(e))
