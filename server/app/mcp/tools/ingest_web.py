"""
MCP Tool: ingest_web — scrape and ingest a web page.
"""

import json
import logging
import time

logger = logging.getLogger(__name__)


def register(mcp):
    @mcp.tool()
    def ingest_web(url: str) -> str:
        """Scrape a web URL, convert to markdown, vectorize, and add to the knowledge base."""
        from pathlib import Path
        from uuid import uuid4
        from app.config import settings
        from app.core.ingestion.loader import load_url
        from app.core.ingestion.markdown import to_markdown
        from app.core.ingestion.normalizer import normalize_document
        from app.core.rag.embeddings import generate_and_store_embeddings
        from app.core.knowledge_graph.builder import build_knowledge_graph

        doc_id = f"web_{uuid4().hex[:8]}"
        started = time.perf_counter()
        try:
            raw_text = load_url(url)
            md_content = to_markdown(raw_text, source_filename=url)

            md_dir = Path(settings.MARKDOWN_STORE_DIR) / doc_id
            md_dir.mkdir(parents=True, exist_ok=True)
            (md_dir / "content.md").write_text(md_content, encoding="utf-8")

            chunks = normalize_document(md_content, document_id=doc_id)
            total = generate_and_store_embeddings(doc_id, chunks)
            build_knowledge_graph(doc_id, chunks)

            elapsed_ms = (time.perf_counter() - started) * 1000.0

            # Match HTTP ingest result shape
            return json.dumps(
                {
                    "document_id": doc_id,
                    "title": url,
                    "chunks": total,
                    "entities": 0,
                    "relations": 0,
                    "processing_time_ms": elapsed_ms,
                }
            )
        except Exception as e:
            logger.exception("ingest_web failed")
            return json.dumps({"error": str(e)})
