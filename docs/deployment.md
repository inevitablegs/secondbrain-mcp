# Deployment Guide

## Prerequisites

- **Python 3.11+**
- **Node.js 18+** and npm
- **Rust toolchain** (for Tauri desktop builds)
- **Ollama** (for local inference) or **HuggingFace API token** (for cloud)
- **Docker** (optional, for containerized deployment)

---

## Local Development

### 1. Server Setup

```bash
cd server

# Create virtual environment
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate      # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment config
cp ../.env.example ../.env
# Edit .env with your settings

# Initialize database
python -c "import asyncio; from app.db.base import init_db; asyncio.run(init_db())"

# Start dev server
uvicorn app.main:app --reload --port 8000
```

### 2. Client Setup

```bash
cd client

# Install dependencies
npm install

# Start web dev server
npm run dev

# Or start Tauri desktop dev mode
npm run tauri dev
```

### 3. Ollama Setup (Local Inference)

```bash
# Install Ollama (https://ollama.ai)
# Pull required models
ollama pull nomic-embed-text:v1.5
ollama pull llama3.1:8b
```

---

## Docker Deployment

### Using docker-compose

```bash
# From repo root
cp .env.example .env
# Edit .env

docker-compose up -d
```

This starts:
- **secondbrain-server** on port `8000` (API) and `8765` (MCP)
- Persistent volumes for `storage/` data

### Manual Docker Build

```bash
cd server
docker build -t secondbrain-server:latest .
docker run -d \
  -p 8000:8000 \
  -p 8765:8765 \
  -v $(pwd)/../storage:/app/storage \
  --env-file ../.env \
  secondbrain-server:latest
```

---

## Production Considerations

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `INFERENCE_PROVIDER` | No | `ollama` | `ollama` or `huggingface` |
| `OLLAMA_BASE_URL` | No | `http://localhost:11434` | Ollama API URL |
| `OLLAMA_EMBED_MODEL` | No | `nomic-embed-text:v1.5` | Embedding model |
| `OLLAMA_LLM_MODEL` | No | `llama3.1:8b` | LLM model |
| `HF_API_TOKEN` | If HF | — | HuggingFace API token |
| `STORAGE_DIR` | No | `./storage` | Data storage path |
| `DATABASE_URL` | No | `sqlite+aiosqlite:///storage/secondbrain.db` | Database URL |
| `LOG_LEVEL` | No | `INFO` | Logging level |
| `MCP_PORT` | No | `8765` | MCP server port |

### Data Backup

```bash
./scripts/backup.sh
```

Creates a timestamped `.tar.gz` archive of:
- SQLite database
- ChromaDB vector store
- NetworkX graph data
- Markdown documents

### Scaling Notes

- **SQLite** is sufficient for single-user local use
- For multi-user, switch `DATABASE_URL` to PostgreSQL
- ChromaDB supports clustering for larger deployments
- The MCP server is stateless and can be load-balanced

---

## Tauri Desktop Build

```bash
cd client

# Build for current platform
npm run tauri build

# Output:
# - Windows: src-tauri/target/release/secondbrain.exe
# - macOS:   src-tauri/target/release/bundle/dmg/
# - Linux:   src-tauri/target/release/bundle/appimage/
```
