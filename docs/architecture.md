# Architecture Overview

## System Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                     SecondBrain MCP Monorepo                         │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────────────────┐         ┌─────────────────────────────┐    │
│  │   Tauri + React      │  HTTP   │   FastAPI Server             │    │
│  │   Desktop Client     │◄───────►│   (REST API)                 │    │
│  │                       │         │                               │    │
│  │  • Dashboard          │         │  ┌──────────┐  ┌──────────┐  │    │
│  │  • Search             │         │  │ API v1   │  │ MCP      │  │    │
│  │  • Ingest             │  MCP    │  │ Routes   │  │ Server   │  │    │
│  │  • Tasks              │◄───────►│  └────┬─────┘  └────┬─────┘  │    │
│  │  • Research           │  stdio/ │       │             │         │    │
│  │  • Memory             │  HTTP   │  ┌────▼─────────────▼─────┐  │    │
│  │  • Graph              │         │  │   Core Business Logic   │  │    │
│  │  • Settings           │         │  │                         │  │    │
│  │                       │         │  │  • Ingestion Pipeline   │  │    │
│  │  Zustand Store        │         │  │  • Knowledge Graph      │  │    │
│  │  IndexedDB Cache      │         │  │  • RAG Retrieval        │  │    │
│  │  Web Worker Sync      │         │  │  • Research Engine      │  │    │
│  └─────────────────────┘         │  │  • Task Extraction      │  │    │
│                                    │  │  • Memory Manager       │  │    │
│                                    │  └────┬──────────────┬────┘  │    │
│                                    │       │              │        │    │
│                                    │  ┌────▼────┐  ┌─────▼─────┐  │    │
│                                    │  │ Storage │  │ DB Layer  │  │    │
│                                    │  │         │  │           │  │    │
│                                    │  │ ChromaDB│  │ SQLAlchemy│  │    │
│                                    │  │ NetworkX│  │ (SQLite)  │  │    │
│                                    │  │ Markdown│  │           │  │    │
│                                    │  │ Blobs   │  │           │  │    │
│                                    │  └─────────┘  └───────────┘  │    │
│                                    └─────────────────────────────┘    │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │                    Shared Contracts                           │    │
│  │  JSON Schema (mcp, graph, task, research)                    │    │
│  │  TypeScript types (api.ts, mcp.ts)                           │    │
│  └─────────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
secondbrain-mcp/
├── server/           # FastAPI + MCP backend
│   ├── app/
│   │   ├── api/      # REST endpoints (v1/)
│   │   ├── mcp/      # MCP protocol tools
│   │   ├── core/     # Business logic modules
│   │   ├── db/       # SQLAlchemy models + session
│   │   ├── storage/  # ChromaDB, NetworkX, markdown, blob
│   │   ├── schemas/  # Pydantic request/response models
│   │   ├── integrations/  # Email, calendar, web, chat
│   │   └── utils/    # Logging, hashing, IDs
│   └── tests/        # Unit, integration, e2e tests
│
├── client/           # Tauri v2 + React 18 desktop app
│   ├── src/          # React frontend
│   │   ├── pages/    # 8 page components
│   │   ├── components/
│   │   ├── store/    # Zustand state management
│   │   ├── lib/      # API client, IndexedDB cache
│   │   ├── hooks/    # Custom React hooks
│   │   ├── types/    # TypeScript type definitions
│   │   ├── config/   # App constants
│   │   └── workers/  # Offline sync web worker
│   └── src-tauri/    # Rust backend (Tauri commands)
│
├── shared/           # Cross-boundary contracts
│   ├── schemas/      # JSON Schema definitions
│   └── types/        # TypeScript shared types
│
├── scripts/          # Dev, build, deploy, backup
├── docs/             # Documentation
└── storage/          # Runtime data (gitignored)
```

## Data Flow

### Ingestion Pipeline
1. User uploads file / enters URL / connects Gmail
2. **Loader** detects format (PDF, DOCX, HTML, etc.)
3. **Parser** extracts text, splits into chunks (adaptive sizing)
4. **Normalizer** deduplicates via Jaccard similarity (90% threshold)
5. **Entity Extractor** pulls entities via LLM (with regex fallback)
6. **Graph Builder** adds entities + relations to NetworkX MultiDiGraph
7. **Embeddings** generated via nomic-embed-text / all-mpnet-base-v2
8. **ChromaDB** stores vectors; **SQLite** stores metadata

### Search / RAG
1. **QueryClassifier** categorizes query → document / entity / hybrid
2. **Vector search** via ChromaDB (similarity = 1/(1+d/150))
3. **Graph traversal** via BFS on knowledge graph
4. **Lexical reranking** for final ordering
5. **LLM generates** answer from top chunks

### MCP Protocol
- 10 registered tools available via stdio or Streamable HTTP
- Any MCP-compatible client (Claude Desktop, VS Code, etc.) can connect
- Tools: ingest_document, ingest_email, ingest_web, search_knowledge, etc.

## Inference Providers

| Setting | Ollama (default) | HuggingFace Cloud |
|---------|------------------|-------------------|
| `INFERENCE_PROVIDER` | `ollama` | `huggingface` |
| Embedding model | nomic-embed-text:v1.5 | all-mpnet-base-v2 |
| LLM model | llama3.1:8b | Llama-3.1-8B-Instruct |
| Runs locally | ✅ Yes | ❌ No (API calls) |
| Requires API key | No | `HF_API_TOKEN` |

## Technology Stack

| Layer | Technology |
|-------|-----------|
| API Server | FastAPI + Uvicorn |
| MCP Server | FastMCP (mcp library) |
| Database | SQLAlchemy async + aiosqlite |
| Vector Store | ChromaDB (persistent) |
| Knowledge Graph | NetworkX MultiDiGraph |
| Desktop App | Tauri v2 (Rust) |
| Frontend | React 18 + Vite + TailwindCSS |
| State | Zustand |
| Offline Cache | IndexedDB (idb library) |
| Containerization | Docker + docker-compose |
