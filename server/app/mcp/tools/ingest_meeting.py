"""
MCP Tool: ingest_meeting — ingest meeting notes or transcript.
"""

import json
import logging

logger = logging.getLogger(__name__)


def register(mcp):
    @mcp.tool()
    def ingest_meeting(title: str, transcript: str, attendees: str = "") -> str:
        """Ingest a meeting transcript or notes. Extracts tasks, builds knowledge graph entries."""
        from pathlib import Path
        from uuid import uuid4
        from app.config import settings
        from app.core.ingestion.markdown import meeting_to_markdown
        from app.core.ingestion.normalizer import normalize_document
        from app.core.rag.embeddings import generate_and_store_embeddings
        from app.core.knowledge_graph.builder import build_knowledge_graph
        from app.core.tasks.extractor import extract_tasks_from_text

        doc_id = f"meeting_{uuid4().hex[:8]}"
        try:
            attendee_list = [a.strip() for a in attendees.split(",") if a.strip()] if attendees else []
            md_content = meeting_to_markdown(title=title, transcript=transcript, attendees=attendee_list)

            md_dir = Path(settings.MARKDOWN_STORE_DIR) / doc_id
            md_dir.mkdir(parents=True, exist_ok=True)
            (md_dir / f"{doc_id}.md").write_text(md_content, encoding="utf-8")

            chunks = normalize_document(md_content, document_id=doc_id)
            total = generate_and_store_embeddings(doc_id, chunks)
            build_knowledge_graph(doc_id, chunks)

            # Also extract tasks from the transcript
            tasks = extract_tasks_from_text(transcript, document_id=doc_id)

            return json.dumps({
                "document_id": doc_id,
                "status": "ready",
                "total_chunks": total,
                "tasks_extracted": len(tasks),
                "message": f"Meeting '{title}' ingested with {len(tasks)} tasks",
            })
        except Exception as e:
            logger.exception("ingest_meeting failed")
            return json.dumps({"error": str(e)})
