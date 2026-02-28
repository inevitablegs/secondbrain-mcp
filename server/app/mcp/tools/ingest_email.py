"""
MCP Tool: ingest_email — ingest a single email message.
"""

import json
import logging

logger = logging.getLogger(__name__)


def register(mcp):
    @mcp.tool()
    def ingest_email(message_id: str, subject: str = "", from_addr: str = "",
                     to_addr: str = "", body_text: str = "", body_html: str = "") -> str:
        """Ingest an email message into the knowledge base. Converts to markdown, vectorizes, and builds graph."""
        from pathlib import Path
        from app.config import settings
        from app.core.ingestion.markdown import email_to_markdown
        from app.core.ingestion.normalizer import normalize_document
        from app.core.rag.embeddings import generate_and_store_embeddings
        from app.core.knowledge_graph.builder import build_knowledge_graph

        doc_id = f"email_{message_id}"
        try:
            md_content = email_to_markdown(
                message_id=message_id,
                subject=subject,
                from_addr=from_addr,
                to_addr=to_addr,
                body_text=body_text,
                body_html=body_html,
            )

            md_dir = Path(settings.MARKDOWN_STORE_DIR) / doc_id
            md_dir.mkdir(parents=True, exist_ok=True)
            (md_dir / f"{doc_id}.md").write_text(md_content, encoding="utf-8")

            chunks = normalize_document(md_content, document_id=doc_id)
            total = generate_and_store_embeddings(doc_id, chunks)
            build_knowledge_graph(doc_id, chunks)

            return json.dumps({
                "document_id": doc_id,
                "status": "ready",
                "total_chunks": total,
                "message": f"Email '{subject}' ingested",
            })
        except Exception as e:
            logger.exception("ingest_email failed")
            return json.dumps({"error": str(e)})
