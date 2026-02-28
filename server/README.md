# SecondBrain MCP Server

FastAPI-based MCP server — the central brain for the SecondBrain productivity copilot.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # at monorepo root
uvicorn app.main:app --reload --port 8000
```

## Key Endpoints

| Method | Path                    | Description                  |
|--------|-------------------------|------------------------------|
| GET    | `/health`               | Health check                 |
| POST   | `/api/v1/ingest`        | Ingest document / email      |
| POST   | `/api/v1/search`        | RAG knowledge search         |
| GET    | `/api/v1/tasks`         | List extracted tasks         |
| POST   | `/api/v1/research`      | Run web research report      |
| GET    | `/api/v1/graph`         | Query knowledge graph        |
| POST   | `/api/v1/memory`        | Store / recall memory        |

## MCP Tools

The server also exposes tools over the MCP protocol (stdio / Streamable HTTP)
for use with Claude Desktop, Cursor, and other MCP-compatible clients.
