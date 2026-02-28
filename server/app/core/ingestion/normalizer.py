"""
Document normalizer — splits markdown into chunks with metadata.

Reference: amd-hackathon/ingestion/vectorizer_e.py adaptive chunking,
amd-hackathon/retrieval/chunk_utils.py chunk utilities.
"""

import hashlib
import logging
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

# Defaults
DEFAULT_CHUNK_SIZE = 1200
DEFAULT_CHUNK_OVERLAP = 200
MAX_CHUNK_SIZE = 2000
DEDUP_SIMILARITY_THRESHOLD = 0.90


@dataclass
class Chunk:
    """A normalized document chunk with metadata."""
    chunk_id: str
    document_id: str
    text: str
    heading: str = ""
    section_path: str = ""
    chunk_index: int = 0
    start_line: int = 0
    end_line: int = 0
    has_table: bool = False
    has_code: bool = False
    char_count: int = 0
    metadata: Dict = field(default_factory=dict)


def normalize_chunks(
    text: str,
    document_id: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> List[Chunk]:
    """Back-compat wrapper used by tests and callers."""
    if not text or not text.strip():
        return []
    return normalize_document(
        md_content=text,
        document_id=document_id,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )


def normalize_document(
    md_content: str,
    document_id: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> List[Chunk]:
    """Split markdown content into chunks with rich metadata.

    Adaptive chunking strategy:
    - Respects heading boundaries when possible
    - Preserves table/code block integrity
    - Deduplicates near-identical chunks
    """
    from app.core.ingestion.parser import parse_markdown

    parsed = parse_markdown(md_content)
    effective_size = _compute_effective_chunk_size(parsed.raw_text, chunk_size)

    chunks: List[Chunk] = []
    chunk_index = 0

    for section in parsed.sections:
        section_chunks = _split_section(
            section.content,
            max_size=effective_size,
            overlap=chunk_overlap,
        )

        for text in section_chunks:
            if not text.strip():
                continue

            cid = f"{document_id}::chunk::{chunk_index}"
            chunk = Chunk(
                chunk_id=cid,
                document_id=document_id,
                text=text.strip(),
                heading=section.heading,
                section_path=section.section_path,
                chunk_index=chunk_index,
                start_line=section.start_line,
                end_line=section.end_line,
                has_table=bool(re.search(r"^\|.*\|", text, re.MULTILINE)),
                has_code=bool(re.search(r"^```", text, re.MULTILINE)),
                char_count=len(text.strip()),
                metadata={
                    "heading": section.heading,
                    "section_path": section.section_path,
                    "chunk_type": _classify_chunk(text),
                },
            )
            chunks.append(chunk)
            chunk_index += 1

    # Deduplicate
    chunks = _deduplicate_chunks(chunks)

    logger.info(
        "Normalized document %s: %d sections -> %d chunks (effective_size=%d)",
        document_id, len(parsed.sections), len(chunks), effective_size,
    )
    return chunks


def _compute_effective_chunk_size(text: str, base_size: int) -> int:
    """Adapt chunk size based on document characteristics.

    Reference: amd-hackathon/scripts/effective_chunk_size.py
    """
    total_chars = len(text)
    if total_chars < 5000:
        return min(base_size, 800)
    elif total_chars > 50000:
        return min(base_size + 400, MAX_CHUNK_SIZE)
    return base_size


def _split_section(text: str, max_size: int, overlap: int) -> List[str]:
    """Split a section into overlapping chunks, respecting paragraph boundaries."""
    if len(text) <= max_size:
        return [text]

    paragraphs = re.split(r"\n{2,}", text)
    chunks: List[str] = []
    current: List[str] = []
    current_len = 0

    for para in paragraphs:
        para_len = len(para)
        if current_len + para_len > max_size and current:
            chunks.append("\n\n".join(current))
            # Keep overlap
            overlap_text = "\n\n".join(current)
            if len(overlap_text) > overlap:
                overlap_start = len(overlap_text) - overlap
                current = [overlap_text[overlap_start:]]
                current_len = overlap
            else:
                current = []
                current_len = 0
        current.append(para)
        current_len += para_len

    if current:
        chunks.append("\n\n".join(current))

    return chunks


def _classify_chunk(text: str) -> str:
    """Classify chunk content type."""
    if re.search(r"^\|.*\|", text, re.MULTILINE):
        return "table"
    if re.search(r"^```", text, re.MULTILINE):
        return "code"
    if re.search(r"^- \[[ x]\]", text, re.MULTILINE):
        return "checklist"
    if re.search(r"^\d+\.\s", text, re.MULTILINE):
        return "list"
    return "prose"


def _jaccard_similarity(a: str, b: str) -> float:
    """Compute Jaccard similarity between two texts (word-level)."""
    words_a = set(a.lower().split())
    words_b = set(b.lower().split())
    if not words_a or not words_b:
        return 0.0
    intersection = words_a & words_b
    union = words_a | words_b
    return len(intersection) / len(union)


def _deduplicate_chunks(chunks: List[Chunk]) -> List[Chunk]:
    """Remove near-duplicate chunks using Jaccard similarity.

    Reference: 90% threshold from amd-hackathon/ingestion/vectorizer_e.py
    """
    if len(chunks) <= 1:
        return chunks

    unique: List[Chunk] = [chunks[0]]
    for chunk in chunks[1:]:
        is_dup = False
        for existing in unique[-5:]:  # Compare against recent chunks only
            if _jaccard_similarity(chunk.text, existing.text) > DEDUP_SIMILARITY_THRESHOLD:
                is_dup = True
                break
        if not is_dup:
            unique.append(chunk)

    if len(unique) < len(chunks):
        logger.info("Deduplication: %d -> %d chunks", len(chunks), len(unique))

    return unique
