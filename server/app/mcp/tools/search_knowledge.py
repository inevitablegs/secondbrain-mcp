"""
MCP Tool: search_knowledge — hybrid RAG search across all knowledge.
"""

import json
import logging

logger = logging.getLogger(__name__)


def register(mcp):
    @mcp.tool()
    def search_knowledge(query: str, document_id: str = "", top_k: int = 8) -> str:
        """Search the knowledge base using hybrid RAG (vector + knowledge graph). Returns answer and supporting chunks."""
        from app.core.rag.retriever import hybrid_retrieve
        from app.core.rag.generator import generate_answer

        try:
            result = hybrid_retrieve(
                query=query,
                document_id=document_id or None,
                top_k=top_k,
            )
            answer = generate_answer(query=query, chunks=result["chunks"])

            return json.dumps({
                "query": query,
                "answer": answer,
                "mode": result["mode"],
                "chunks": [
                    {
                        "chunk_id": c["chunk_id"],
                        "score": round(c["score"], 4),
                        "text": c["text"][:300],
                    }
                    for c in result["chunks"][:top_k]
                ],
            }, indent=2)
        except Exception as e:
            logger.exception("search_knowledge failed")
            return json.dumps({"error": str(e)})
