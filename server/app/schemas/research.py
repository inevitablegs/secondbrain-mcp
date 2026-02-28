"""
Research schemas — Pydantic models for research operations.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    """Request to conduct research."""
    query: str
    sources: List[str] = Field(
        default_factory=lambda: ["tavily", "duckduckgo", "wikipedia"],
        description="Search sources to use",
    )
    max_results: int = Field(default=15, ge=1, le=50)
    report_style: str = Field(
        default="comprehensive",
        description="comprehensive | brief | bullet_points | executive",
    )


class SearchResult(BaseModel):
    """A single search result."""
    title: str
    snippet: str
    full_content: str = ""
    url: str = ""
    source: str
    relevance_score: float = 0.5


class Citation(BaseModel):
    """A citation in the research report."""
    index: int
    title: str
    url: str
    source: str


class ResearchResponse(BaseModel):
    """Response from research."""
    query: str
    report: str
    citations: List[Citation]
    sources_used: int
    generated_at: str
    style: str


class MemoryStoreRequest(BaseModel):
    """Request to store a memory."""
    content: str
    tags: List[str] = Field(default_factory=list)
    context: Optional[str] = None
    source: Optional[str] = None


class MemoryRecallRequest(BaseModel):
    """Request to recall memories."""
    query: str
    n_results: int = Field(default=5, ge=1, le=50)
    tags_filter: Optional[List[str]] = None


class MemoryItem(BaseModel):
    """A single memory."""
    memory_id: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    similarity: float = 0.0


class MemoryListResponse(BaseModel):
    """Response for memory listing."""
    memories: List[MemoryItem]
    total: int
