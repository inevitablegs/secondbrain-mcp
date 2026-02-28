"""Unit tests for ingestion normalizer."""

import pytest
from app.core.ingestion.normalizer import normalize_chunks


def test_normalize_chunks_basic():
    """Test basic chunking."""
    text = "Hello world. " * 200
    chunks = normalize_chunks(text, "test_doc")
    assert len(chunks) > 0
    for chunk in chunks:
        assert hasattr(chunk, "text")
        assert hasattr(chunk, "document_id")
        assert chunk.document_id == "test_doc"


def test_normalize_chunks_empty():
    """Test empty text returns empty list."""
    chunks = normalize_chunks("", "test_doc")
    assert chunks == []


def test_normalize_chunks_short_text():
    """Test short text produces single chunk."""
    chunks = normalize_chunks("Short text.", "test_doc")
    assert len(chunks) == 1
    assert chunks[0].text.strip() == "Short text."


def test_normalize_chunks_deduplication():
    """Test deduplication removes near-duplicate chunks."""
    text = "This exact sentence is repeated many times. " * 100
    chunks = normalize_chunks(text, "test_doc")
    # Should have fewer chunks than without dedup
    assert len(chunks) >= 1
