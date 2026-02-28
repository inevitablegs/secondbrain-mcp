"""
MCP Tool: ingest_document — upload and process a local document.
"""

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def register(mcp):
    @mcp.tool()
    def ingest_document(file_path: str) -> str:
        """Ingest a local document (PDF, DOCX, TXT, MD). Converts to markdown, generates embeddings, and builds knowledge graph."""
        from uuid import uuid4
        from app.config import settings
        from app.core.ingestion.loader import load_file
        from app.core.ingestion.markdown import to_markdown
        from app.core.ingestion.normalizer import normalize_document
        from app.core.rag.embeddings import generate_and_store_embeddings
        from app.core.knowledge_graph.builder import build_knowledge_graph

        fp = Path(file_path)
        if not fp.exists():
            return json.dumps({"error": f"File not found: {file_path}"})

        doc_id = str(uuid4())[:12]
        try:
            raw_text = load_file(fp)
            md_content = to_markdown(raw_text, source_filename=fp.name)

            md_dir = Path(settings.MARKDOWN_STORE_DIR) / doc_id
            md_dir.mkdir(parents=True, exist_ok=True)
            (md_dir / f"{fp.stem}.md").write_text(md_content, encoding="utf-8")

            chunks = normalize_document(md_content, document_id=doc_id)
            total = generate_and_store_embeddings(doc_id, chunks)
            build_knowledge_graph(doc_id, chunks)

            return json.dumps({
                "document_id": doc_id,
                "status": "ready",
                "total_chunks": total,
                "message": f"Ingested {fp.name}",
            })
        except Exception as e:
            logger.exception("ingest_document failed")
            return json.dumps({"error": str(e)})
