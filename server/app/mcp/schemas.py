"""
MCP Schemas — Pydantic models for MCP tool inputs/outputs.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class IngestDocumentInput(BaseModel):
    file_path: str = Field(description="Local file path of the document to ingest")


class IngestEmailInput(BaseModel):
    message_id: str = Field(description="Gmail message ID")
    subject: str = Field(default="", description="Email subject line")
    body: str = Field(default="", description="Email body text")


class IngestMeetingInput(BaseModel):
    title: str = Field(description="Meeting title")
    transcript: str = Field(description="Meeting transcript or notes")
    attendees: List[str] = Field(default_factory=list, description="List of attendee names")


class IngestWebInput(BaseModel):
    url: str = Field(description="URL to scrape and ingest")


class SearchInput(BaseModel):
    query: str = Field(description="Natural language search query")
    document_id: Optional[str] = Field(default=None, description="Limit search to a document")
    top_k: int = Field(default=8, description="Number of results to return")


class ExtractTasksInput(BaseModel):
    text: str = Field(description="Text to extract tasks from")
    document_id: Optional[str] = Field(default=None)


class DailyBriefInput(BaseModel):
    date: Optional[str] = Field(default=None, description="Date for the brief (YYYY-MM-DD)")


class ResearchInput(BaseModel):
    query: str = Field(description="Research query")
    sources: List[str] = Field(
        default_factory=lambda: ["tavily", "duckduckgo", "wikipedia"],
        description="Search engines to use",
    )


class MemoryStoreInput(BaseModel):
    content: str = Field(description="Content to remember")
    tags: List[str] = Field(default_factory=list)
    category: str = Field(default="general")


class MemoryRecallInput(BaseModel):
    query: str = Field(description="What to recall")
    top_k: int = Field(default=5)


class GraphQueryInput(BaseModel):
    entity_name: Optional[str] = Field(default=None, description="Entity to look up")
    document_id: Optional[str] = Field(default=None)
