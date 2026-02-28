#!/usr/bin/env bash
# ─── Start the development server ─────────────────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
SERVER_DIR="$ROOT_DIR/server"

echo "═══ SecondBrain — Dev Server ═══"

cd "$SERVER_DIR"

# Activate venv if it exists
if [ -d ".venv" ]; then
  source .venv/bin/activate
elif [ -d "venv" ]; then
  source venv/bin/activate
fi

# Install deps if needed
if ! python -c "import fastapi" 2>/dev/null; then
  echo "Installing Python dependencies..."
  pip install -r requirements.txt
fi

echo "Starting FastAPI dev server on http://localhost:8000"
echo "MCP server will start on http://localhost:8765/mcp"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
