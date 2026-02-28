# REST API Reference

Base URL: `http://localhost:8000`

---

## Health

### `GET /health`
Server health check.

**Response:**
```json
{
  "status": "ok",
  "version": "1.0.0",
  "inference_provider": "ollama",
  "vector_store": "chromadb",
  "uptime_seconds": 3600
}
```

---

## Ingestion — `/api/v1/ingest`

### `POST /api/v1/ingest/document`
Upload and ingest a document.

**Body:** `multipart/form-data`
| Field | Type | Required |
|-------|------|----------|
| `file` | File | ✅ |
| `title` | string | ❌ |

**Response:**
```json
{
  "document_id": "doc_abc123",
  "title": "Report.pdf",
  "chunks": 42,
  "entities": 15,
  "relations": 8,
  "processing_time_ms": 2340
}
```

### `POST /api/v1/ingest/web`
Ingest a web page.

**Body:**
```json
{ "url": "https://example.com/article", "title": "Optional Title" }
```

### `POST /api/v1/ingest/email`
Fetch and ingest Gmail messages.

**Body:**
```json
{ "query": "is:unread", "max_results": 10 }
```

---

## Search — `/api/v1/search`

### `POST /api/v1/search`
Hybrid RAG search across the knowledge base.

**Body:**
```json
{
  "query": "What were the Q4 results?",
  "top_k": 5,
  "mode": "hybrid"
}
```

**Response:**
```json
{
  "results": [
    {
      "chunk_id": "chunk_xyz",
      "content": "Q4 revenue increased by 15%...",
      "similarity": 0.87,
      "document_id": "doc_abc",
      "document_title": "Q4 Report",
      "metadata": {}
    }
  ],
  "answer": "Based on the Q4 report, revenue increased by 15%...",
  "query_type": "document",
  "total_chunks_searched": 156,
  "processing_time_ms": 450
}
```

---

## Tasks — `/api/v1/tasks`

### `GET /api/v1/tasks`
List all tasks.

### `POST /api/v1/tasks/extract`
Extract tasks from text or document.

**Body:**
```json
{ "text": "Meeting notes: John to finish report by Friday." }
```

### `POST /api/v1/tasks/{task_id}`
Update task status.

**Body:**
```json
{ "status": "done" }
```

---

## Research — `/api/v1/research`

### `POST /api/v1/research`
Run multi-source research.

**Body:**
```json
{ "query": "Latest trends in AI agents", "depth": "standard" }
```

**Response:**
```json
{
  "report": "## Research Report\n\n...",
  "sources": [
    { "title": "Article Title", "url": "https://...", "source": "tavily" }
  ],
  "sources_count": 12,
  "processing_time_ms": 8500
}
```

---

## Memory — `/api/v1/memory`

### `GET /api/v1/memory`
List stored memories.

### `POST /api/v1/memory`
Store a new memory.

**Body:**
```json
{ "content": "The API key for service X is stored in vault.", "tags": ["secrets", "api"] }
```

### `POST /api/v1/memory/recall`
Semantic recall of memories.

**Body:**
```json
{ "query": "Where is the API key?", "top_k": 5 }
```

### `POST /api/v1/memory/{memory_id}/delete`
Delete a specific memory.

---

## Graph — `/api/v1/graph`

### `POST /api/v1/graph/query`
Query the knowledge graph.

**Body:**
```json
{ "query": "John Smith", "mode": "neighbors", "top_k": 10 }
```

**Response:**
```json
{
  "entities": [...],
  "relations": [...],
  "neighbors": ["Jane Doe", "Acme Corp"],
  "stats": { "nodes": 245, "edges": 512 }
}
```
