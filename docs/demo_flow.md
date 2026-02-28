# Demo Flow

Step-by-step demo script for showcasing SecondBrain MCP.

---

## Prerequisites

1. Ollama running with models pulled:
   ```bash
   ollama pull nomic-embed-text:v1.5
   ollama pull llama3.1:8b
   ```
2. Server started: `cd server && uvicorn app.main:app --reload`
3. Client started: `cd client && npm run dev` (or `npm run tauri dev`)

---

## Demo Script

### 1. Health Check (30s)

Open the client → Dashboard page.

- Server status indicator should show **green / connected**
- Stats grid shows 0 documents, 0 tasks

**CLI alternative:**
```bash
curl http://localhost:8000/health
```

---

### 2. Document Ingestion (2 min)

Navigate to **Ingest** page.

**File Upload:**
1. Click "File Upload" tab
2. Drag and drop a PDF (e.g., a research paper or meeting notes)
3. Watch the progress indicator
4. See result: chunks created, entities extracted, relations found

**Web Scrape:**
1. Click "Web URL" tab
2. Enter a Wikipedia article URL
3. Click "Ingest"
4. Observe the extraction results

---

### 3. Search & RAG (2 min)

Navigate to **Search** page.

1. Type a question related to the ingested document
2. View similarity scores on each result chunk
3. Read the AI-generated answer at the top
4. Try different modes: switch from "hybrid" to "vector" or "graph"

---

### 4. Knowledge Graph (1 min)

Navigate to **Graph** page.

1. Select "entities" mode → search for a person or org name
2. See entity chips with types color-coded
3. Switch to "neighbors" mode → enter an entity name
4. See connected entities
5. Switch to "relations" → see source→relation→target triples

---

### 5. Task Extraction (1 min)

Navigate to **Tasks** page.

- If meeting notes were ingested, tasks should appear automatically
- Click the circle to mark tasks as done
- Note priority icons and assignees

---

### 6. Research (2 min)

Navigate to **Research** page.

1. Enter a research question (e.g., "What are the latest advances in MCP protocol?")
2. Select "deep" depth
3. Click "Research"
4. Wait for multi-source search + AI synthesis
5. Review the report and sources list

---

### 7. Memory (1 min)

Navigate to **Memory** page.

1. Store a memory: "The deployment password is stored in 1Password under 'prod-server'"
2. Add tags: "secrets, ops"
3. Click Store
4. Now type "deployment password" in Recall
5. See the memory retrieved with similarity score

---

### 8. MCP Integration (2 min)

Show MCP tool usage from Claude Desktop or VS Code:

```
Use the search_knowledge tool to find information about [topic from ingested doc]
```

The MCP server (port 8765) handles the request through the same backend pipeline.

---

### 9. Offline Mode (1 min)

1. Stop the server (Ctrl+C)
2. Show that cached search results still display
3. Store a memory (queued offline)
4. Restart the server
5. The web worker syncs the pending memory automatically

---

## Key Talking Points

- **Fully local**: Ollama runs on your machine, no data leaves
- **MCP-native**: Any AI assistant can use your knowledge base
- **Hybrid RAG**: Vector + graph + lexical for better relevance
- **Offline-first**: Works without internet, syncs when available
- **Cross-platform**: Desktop (Tauri) + web, same codebase
