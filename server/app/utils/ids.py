"""
ID generation utilities.
"""

import hashlib
import time
import uuid
from typing import Optional


def generate_id(prefix: str = "", length: int = 16) -> str:
    """Generate a unique ID with optional prefix."""
    raw = uuid.uuid4().hex[:length]
    if prefix:
        return f"{prefix}_{raw}"
    return raw


def deterministic_id(content: str, prefix: str = "") -> str:
    """Generate a deterministic ID from content (for dedup)."""
    h = hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]
    if prefix:
        return f"{prefix}_{h}"
    return h


def document_id(title: str, source: str = "") -> str:
    """Generate a document ID from title and source."""
    content = f"{source}:{title}".lower().strip()
    return deterministic_id(content, prefix="doc")


def chunk_id(document_id: str, chunk_index: int) -> str:
    """Generate a chunk ID."""
    return f"{document_id}_chunk_{chunk_index:04d}"


def entity_key(name: str, entity_type: str = "") -> str:
    """Generate an entity key (lowercased, normalized)."""
    key = name.lower().strip().replace(" ", "_")
    if entity_type:
        return f"{entity_type}:{key}"
    return f"entity:{key}"
