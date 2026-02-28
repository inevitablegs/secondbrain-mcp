# MCP Tools Reference

SecondBrain exposes **10 MCP tools** via the FastMCP server. These tools can be used by any MCP-compatible client (Claude Desktop, VS Code Copilot, custom integrations).

## Connection

| Transport | Endpoint |
|-----------|----------|
| Streamable HTTP | `http://localhost:8765/mcp` |
| stdio | `python -m app.mcp.server` |

---

## Tools

### `ingest_document`
Ingest a local document into the knowledge base.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| `file_path` | string | ✅ | Absolute path to the file |
| `title` | string | ❌ | Custom title (auto-detected if omitted) |

**Supported formats:** PDF, DOCX, DOC, TXT, MD, HTML, CSV, JSON

**Example:**
```json
{
  "name": "ingest_document",
  "arguments": {
    "file_path": "/home/user/docs/report.pdf",
    "title": "Q4 Report"
  }
}
```

---

### `ingest_email`
Fetch and ingest emails from Gmail.

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `query` | string | ❌ | `is:unread` | Gmail search query |
| `max_results` | integer | ❌ | 10 | Maximum emails to fetch |

**Requires:** Google OAuth2 credentials (`credentials.json`)

---

### `ingest_meeting`
Parse and ingest meeting notes.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| `text` | string | ✅ | Raw meeting notes text |
| `title` | string | ❌ | Meeting title |

**Extracts:** Participants, action items, decisions, key points.

---

### `ingest_web`
Scrape and ingest a web page.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| `url` | string | ✅ | URL to scrape |
| `title` | string | ❌ | Custom title |

---

### `search_knowledge`
Search the knowledge base using hybrid RAG retrieval.

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `query` | string | ✅ | — | Natural language query |
| `top_k` | integer | ❌ | 5 | Number of results |
| `mode` | string | ❌ | `hybrid` | `hybrid`, `vector`, `graph`, or `lexical` |

**Returns:** Relevant chunks with similarity scores and an AI-generated answer.

---

### `extract_tasks`
Extract action items from text or a document.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| `document_id` | string | ❌ | Extract from existing document |
| `text` | string | ❌ | Extract from raw text |

**Returns:** List of tasks with title, priority, assignee, and due date.

---

### `daily_brief`
Generate a daily briefing from recent activity.

**Parameters:** None

**Returns:** Summary of recent documents, tasks, calendar events, and highlights.

---

### `research_report`
Conduct multi-source research with AI synthesis.

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `query` | string | ✅ | — | Research question |
| `depth` | string | ❌ | `standard` | `quick`, `standard`, or `deep` |

**Sources:** Tavily, Exa, DuckDuckGo, Wikipedia, Serper (configured via env vars).

---

### `memory_store`
Store or recall persistent memories.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| `action` | string | ✅ | `store` or `recall` |
| `content` | string | ❌ | Content to store (for `store`) |
| `query` | string | ❌ | Search query (for `recall`) |
| `tags` | string[] | ❌ | Tags for categorization |

---

### `graph_query`
Query the knowledge graph.

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `query` | string | ✅ | — | Entity or relation to search |
| `mode` | string | ❌ | `entities` | `entities`, `relations`, or `neighbors` |
| `top_k` | integer | ❌ | 20 | Max results |

**Returns:** Matching entities, relations, or neighbor nodes.
