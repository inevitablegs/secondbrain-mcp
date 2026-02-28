"""
Hashing utilities for content deduplication and ID generation.
"""

import hashlib
from typing import Union


def content_hash(content: Union[str, bytes]) -> str:
    """Generate SHA-256 hash of content."""
    if isinstance(content, str):
        content = content.encode("utf-8")
    return hashlib.sha256(content).hexdigest()


def short_hash(content: Union[str, bytes], length: int = 16) -> str:
    """Generate a short hash (first N chars of SHA-256)."""
    return content_hash(content)[:length]


def file_hash(filepath: str) -> str:
    """Generate SHA-256 hash of a file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def jaccard_similarity(set_a: set, set_b: set) -> float:
    """Compute Jaccard similarity between two sets."""
    if not set_a and not set_b:
        return 1.0
    if not set_a or not set_b:
        return 0.0
    intersection = set_a & set_b
    union = set_a | set_b
    return len(intersection) / len(union)
