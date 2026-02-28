"""
Research API — multi-source web research and report generation.
"""

import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.research.search import multi_source_search
from app.core.research.merger import deduplicate_results
from app.core.research.report import generate_research_report

logger = logging.getLogger(__name__)
router = APIRouter()


class ResearchRequest(BaseModel):
    query: str
    sources: Optional[List[str]] = None  # ["tavily", "exa", "duckduckgo", "wikipedia"]
    max_results: int = 15


class ResearchSource(BaseModel):
    title: str
    url: str
    snippet: str
    source_engine: str
    relevance_score: float = 1.0


class ResearchResponse(BaseModel):
    query: str
    report: str
    sources: List[ResearchSource]
    total_sources: int


@router.post("", response_model=ResearchResponse)
async def run_research(req: ResearchRequest):
    """Run multi-source web research and generate a synthesized report."""
    try:
        # Search across multiple engines
        raw_results = multi_source_search(
            query=req.query,
            sources=req.sources or ["tavily", "duckduckgo", "wikipedia"],
            max_results=req.max_results,
        )

        # Deduplicate
        unique_results = deduplicate_results(raw_results)

        # Generate report
        report = generate_research_report(req.query, unique_results)

        return ResearchResponse(
            query=req.query,
            report=report,
            sources=[
                ResearchSource(
                    title=r["title"],
                    url=r["url"],
                    snippet=r["snippet"][:500],
                    source_engine=r["source"],
                    relevance_score=r.get("relevance_score", 1.0),
                )
                for r in unique_results
            ],
            total_sources=len(unique_results),
        )
    except Exception as e:
        logger.exception("Research failed for query: %s", req.query)
        raise HTTPException(status_code=500, detail=str(e))
