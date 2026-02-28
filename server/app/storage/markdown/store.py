"""
Markdown file store — persists ingested documents as markdown.

Reference: amd-hackathon output/ directory structure.
"""

import logging
import os
from pathlib import Path
from typing import Dict, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)


def _md_dir() -> Path:
    return settings.STORAGE_PATH / "markdown"


def save_markdown(document_id: str, content: str, title: Optional[str] = None) -> str:
    """Save document as markdown file."""
    doc_dir = _md_dir() / document_id
    doc_dir.mkdir(parents=True, exist_ok=True)

    filepath = doc_dir / "content.md"
    with open(filepath, "w", encoding="utf-8") as f:
        if title:
            f.write(f"# {title}\n\n")
        f.write(content)

    logger.info("Saved markdown for %s (%d chars)", document_id, len(content))
    return str(filepath)


def load_markdown(document_id: str) -> Optional[str]:
    """Load markdown content for a document."""
    filepath = _md_dir() / document_id / "content.md"
    if not filepath.exists():
        return None

    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def save_metadata(document_id: str, metadata: Dict) -> str:
    """Save document metadata as JSON."""
    import json

    doc_dir = _md_dir() / document_id
    doc_dir.mkdir(parents=True, exist_ok=True)

    filepath = doc_dir / "metadata.json"
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, default=str)

    return str(filepath)


def load_metadata(document_id: str) -> Optional[Dict]:
    """Load document metadata."""
    import json

    filepath = _md_dir() / document_id / "metadata.json"
    if not filepath.exists():
        return None

    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def list_documents() -> List[str]:
    """List all stored document IDs."""
    md_dir = _md_dir()
    if not md_dir.exists():
        return []
    return [p.name for p in md_dir.iterdir() if p.is_dir()]


def delete_document(document_id: str) -> bool:
    """Delete a document's markdown files."""
    import shutil

    doc_dir = _md_dir() / document_id
    if doc_dir.exists():
        shutil.rmtree(doc_dir)
        return True
    return False


def search_documents(query: str) -> List[Dict]:
    """Simple text search across stored markdown files."""
    results = []
    md_dir = _md_dir()
    if not md_dir.exists():
        return results

    query_lower = query.lower()
    for doc_dir in md_dir.iterdir():
        if not doc_dir.is_dir():
            continue
        content_file = doc_dir / "content.md"
        if not content_file.exists():
            continue

        with open(content_file, "r", encoding="utf-8") as f:
            content = f.read()

        if query_lower in content.lower():
            results.append({
                "document_id": doc_dir.name,
                "preview": content[:300],
            })

    return results
