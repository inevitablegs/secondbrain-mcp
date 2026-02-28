"""
Blob store — binary file storage for uploaded documents and attachments.
"""

import hashlib
import logging
import shutil
from pathlib import Path
from typing import Dict, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)


def _blob_dir() -> Path:
    return settings.STORAGE_PATH / "documents"


def save_blob(data: bytes, filename: str, document_id: Optional[str] = None) -> Dict:
    """Save binary data to blob storage."""
    content_hash = hashlib.sha256(data).hexdigest()

    if document_id is None:
        document_id = content_hash[:16]

    blob_path = _blob_dir() / document_id
    blob_path.mkdir(parents=True, exist_ok=True)

    filepath = blob_path / filename
    with open(filepath, "wb") as f:
        f.write(data)

    logger.info("Saved blob %s/%s (%d bytes)", document_id, filename, len(data))

    return {
        "document_id": document_id,
        "filename": filename,
        "path": str(filepath),
        "size_bytes": len(data),
        "content_hash": content_hash,
    }


def load_blob(document_id: str, filename: str) -> Optional[bytes]:
    """Load binary data from blob storage."""
    filepath = _blob_dir() / document_id / filename
    if not filepath.exists():
        return None

    with open(filepath, "rb") as f:
        return f.read()


def list_blobs(document_id: str) -> List[str]:
    """List files in a document's blob directory."""
    blob_path = _blob_dir() / document_id
    if not blob_path.exists():
        return []
    return [p.name for p in blob_path.iterdir() if p.is_file()]


def delete_blob(document_id: str) -> bool:
    """Delete a document's blob storage."""
    blob_path = _blob_dir() / document_id
    if blob_path.exists():
        shutil.rmtree(blob_path)
        return True
    return False


def blob_stats() -> Dict:
    """Get blob storage statistics."""
    blob_dir = _blob_dir()
    if not blob_dir.exists():
        return {"document_count": 0, "total_size_bytes": 0}

    doc_count = 0
    total_size = 0
    for doc_dir in blob_dir.iterdir():
        if doc_dir.is_dir():
            doc_count += 1
            for f in doc_dir.rglob("*"):
                if f.is_file():
                    total_size += f.stat().st_size

    return {"document_count": doc_count, "total_size_bytes": total_size}
