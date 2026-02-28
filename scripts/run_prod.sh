#!/usr/bin/env bash
# ─── Run production stack via docker-compose ──────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

echo "═══ SecondBrain — Production Run ═══"
echo ""

cd "$ROOT_DIR"

# Check for .env
if [ ! -f ".env" ]; then
  echo "WARNING: .env file not found. Copying from .env.example..."
  cp .env.example .env
  echo "  → Please edit .env with your settings before running in production."
fi

echo "Starting services..."
docker-compose up -d --build

echo ""
echo "Services:"
echo "  API Server  → http://localhost:8000"
echo "  MCP Server  → http://localhost:8765/mcp"
echo "  Health      → http://localhost:8000/health"
echo ""
echo "Logs: docker-compose logs -f"
echo "Stop: docker-compose down"
