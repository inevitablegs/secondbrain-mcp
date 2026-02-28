"""
Ingest API — upload documents, emails, meetings, and web content.
"""

import logging
import shutil
from pathlib import Path
from uuid import uuid4

import time

from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from pydantic import BaseModel
from typing import Optional

from app.config import settings
from app.core.ingestion.loader import load_file
from app.core.ingestion.markdown import to_markdown
from app.core.ingestion.normalizer import normalize_document
from app.core.rag.embeddings import generate_and_store_embeddings
from app.core.knowledge_graph.builder import build_knowledge_graph

logger = logging.getLogger(__name__)
router = APIRouter()


class IngestResult(BaseModel):
    """Standard ingest result shape expected by the client."""

    document_id: str
    title: str
    chunks: int
    entities: int = 0
    relations: int = 0
    processing_time_ms: float


class IngestTextRequest(BaseModel):
    """JSON payload for text-based ingestion used by the client upload page."""

    content: str
    title: str
    source: Optional[str] = "upload"


@router.post("", response_model=IngestResult)
async def ingest_text(payload: IngestTextRequest):
    """
    Ingest raw text content sent as JSON.

    This mirrors the document ingestion pipeline but skips file upload,
    enabling the client to send already-loaded text.
    """
    if not payload.content.strip():
        raise HTTPException(status_code=400, detail="content is required")

    started = time.perf_counter()
    doc_id = str(uuid4())[:12]

    # Convert to markdown with a synthetic filename based on the title
    filename = f"{payload.title or 'Untitled'}.txt"
    md_content = to_markdown(payload.content, source_filename=filename)

    # Save markdown
    md_dir = Path(settings.MARKDOWN_STORE_DIR) / doc_id
    md_dir.mkdir(parents=True, exist_ok=True)
    md_path = md_dir / "content.md"
    md_path.write_text(md_content, encoding="utf-8")

    # Normalize into chunks, embed, and update graph
    chunks = normalize_document(md_content, document_id=doc_id)
    total_chunks = generate_and_store_embeddings(doc_id, chunks)
    build_knowledge_graph(doc_id, chunks)

    elapsed_ms = (time.perf_counter() - started) * 1000.0

    return IngestResult(
        document_id=doc_id,
        title=payload.title or "Untitled",
        chunks=total_chunks,
        processing_time_ms=elapsed_ms,
    )


@router.post("/document", response_model=IngestResult)
async def ingest_document(file: UploadFile = File(...)):
    """Upload and ingest a document (PDF, DOCX, TXT, MD)."""
    started = time.perf_counter()
    doc_id = str(uuid4())[:12]
    blob_dir = Path(settings.BLOB_STORE_DIR) / doc_id
    blob_dir.mkdir(parents=True, exist_ok=True)

    # Save uploaded file
    file_path = blob_dir / file.filename
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    logger.info("Saved uploaded file: %s -> %s", file.filename, file_path)

    try:
        # Load → Markdown → Normalize → Embed → Graph
        raw_text = load_file(file_path)
        md_content = to_markdown(raw_text, source_filename=file.filename)

        # Save markdown
        md_dir = Path(settings.MARKDOWN_STORE_DIR) / doc_id
        md_dir.mkdir(parents=True, exist_ok=True)
        md_path = md_dir / f"{file_path.stem}.md"
        md_path.write_text(md_content, encoding="utf-8")

        # Normalize into chunks
        chunks = normalize_document(md_content, document_id=doc_id)

        # Generate embeddings and store in vector DB
        total_chunks = generate_and_store_embeddings(doc_id, chunks)

        # Build knowledge graph
        build_knowledge_graph(doc_id, chunks)

        elapsed_ms = (time.perf_counter() - started) * 1000.0

        return IngestResult(
            document_id=doc_id,
            title=file.filename,
            chunks=total_chunks,
            processing_time_ms=elapsed_ms,
        )
    except Exception as e:
        logger.exception("Ingest failed for %s", file.filename)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/email", response_model=IngestResult)
async def ingest_email(
    message_id: str = Form(...),
    subject: str = Form(""),
    from_addr: str = Form(""),
    to_addr: str = Form(""),
    body_text: str = Form(""),
    body_html: str = Form(""),
):
    """Ingest a single email message."""
    from app.core.ingestion.markdown import email_to_markdown

    started = time.perf_counter()
    doc_id = f"email_{message_id}"
    md_content = email_to_markdown(
        message_id=message_id,
        subject=subject,
        from_addr=from_addr,
        to_addr=to_addr,
        body_text=body_text,
        body_html=body_html,
    )

    # Save markdown
    md_dir = Path(settings.MARKDOWN_STORE_DIR) / doc_id
    md_dir.mkdir(parents=True, exist_ok=True)
    md_path = md_dir / f"{doc_id}.md"
    md_path.write_text(md_content, encoding="utf-8")

    chunks = normalize_document(md_content, document_id=doc_id)
    total_chunks = generate_and_store_embeddings(doc_id, chunks)
    build_knowledge_graph(doc_id, chunks)

    elapsed_ms = (time.perf_counter() - started) * 1000.0

    return IngestResult(
        document_id=doc_id,
        title=subject or "(No Subject)",
        chunks=total_chunks,
        processing_time_ms=elapsed_ms,
    )


@router.post("/web", response_model=IngestResult)
async def ingest_web(url: str = Form(...)):
    """Ingest content from a web URL."""
    from app.core.ingestion.loader import load_url

    started = time.perf_counter()
    doc_id = f"web_{uuid4().hex[:8]}"
    try:
        raw_text = load_url(url)
        md_content = to_markdown(raw_text, source_filename=url)

        md_dir = Path(settings.MARKDOWN_STORE_DIR) / doc_id
        md_dir.mkdir(parents=True, exist_ok=True)
        (md_dir / "content.md").write_text(md_content, encoding="utf-8")

        chunks = normalize_document(md_content, document_id=doc_id)
        total_chunks = generate_and_store_embeddings(doc_id, chunks)
        build_knowledge_graph(doc_id, chunks)

        elapsed_ms = (time.perf_counter() - started) * 1000.0

        return IngestResult(
            document_id=doc_id,
            title=url,
            chunks=total_chunks,
            processing_time_ms=elapsed_ms,
        )
    except Exception as e:
        logger.exception("Web ingest failed for %s", url)
        raise HTTPException(status_code=500, detail=str(e))
