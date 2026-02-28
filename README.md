# SecondBrain MCP — Offline-First Productivity Copilot

A production-ready, offline-first, cross-platform productivity copilot built on the
**Model Context Protocol (MCP)**. The server (FastAPI) is the central brain — it
ingests documents, emails, meetings, and web research; builds a knowledge graph;
runs RAG retrieval; and extracts actionable tasks. The client (Tauri + React) is a
native desktop app with offline caching and graph visualization.

## Architecture

```
┌────────────────────┐         ┌──────────────────┐
│  Tauri + React     │ ──MCP──▶│  FastAPI Server   │
│  Desktop Client    │         │  (Brain)          │
└────────────────────┘         └────────┬─────────┘
                                        │
            ┌───────────────────────────┼───────────────────────┐
            │                           │                       │
      ┌─────▼─────┐            ┌───────▼───────┐       ┌──────▼──────┐
      │ ChromaDB   │            │  Knowledge    │       │  Markdown   │
      │ Vectors    │            │  Graph (NX)   │       │  Storage    │
      └────────────┘            └───────────────┘       └─────────────┘
```

## Quickstart

```bash
# 1. Server
cd server
pip install -r requirements.txt
cp .env.example .env          # configure API keys
uvicorn app.main:app --reload

# 2. Client
cd client
npm install
npm run tauri dev
```

## Monorepo Layout

| Folder     | Purpose                               |
|------------|---------------------------------------|
| `server/`  | FastAPI MCP server (Python)           |
| `client/`  | Tauri + React desktop app (TS/Rust)   |
| `shared/`  | JSON schemas & TS type contracts      |
| `storage/` | Persistent data mount point           |
| `scripts/` | Dev, build, deploy helpers            |
| `docs/`    | Architecture & API documentation      |

## License

MIT
