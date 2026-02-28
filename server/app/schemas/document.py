"""
Document schemas — Pydantic models for document-related API operations.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class DocumentIngest(BaseModel):
    """Request body for document ingestion."""
    title: Optional[str] = None
    source_type: str = Field(default="file", description="file | email | web | meeting")
    url: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DocumentResponse(BaseModel):
    """Response after document ingestion."""
    document_id: str
    title: str
    source_type: str
    chunk_count: int
    entity_count: int
    status: str
    created_at: str


class DocumentSummary(BaseModel):
    """Brief document summary for listing."""
    document_id: str
    title: str
    source_type: str
    chunk_count: int
    created_at: str


class ChunkResponse(BaseModel):
    """A single chunk from retrieval."""
    chunk_id: str
    content: str
    document_id: str
    document_title: str = ""
    similarity: float = 0.0
    metadata: Dict[str, Any] = Field(default_factory=dict)


class EmailIngestRequest(BaseModel):
    """Request for email ingestion."""
    max_results: int = Field(default=20, ge=1, le=100)
    query: str = Field(default="is:unread", description="Gmail search query")
    label_ids: List[str] = Field(default_factory=lambda: ["INBOX"])


class WebIngestRequest(BaseModel):
    """Request for web page ingestion."""
    url: str
    title: Optional[str] = None
    extract_links: bool = False
