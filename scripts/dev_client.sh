#!/usr/bin/env bash
# ─── Start the Tauri + React dev client ───────────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
CLIENT_DIR="$ROOT_DIR/client"

echo "═══ SecondBrain — Dev Client ═══"

cd "$CLIENT_DIR"

# Install node deps if needed
if [ ! -d "node_modules" ]; then
  echo "Installing Node.js dependencies..."
  npm install
fi

# Check if Tauri CLI is available
if command -v cargo &>/dev/null && [ -d "src-tauri" ]; then
  echo "Starting Tauri dev mode (desktop + web)..."
  npm run tauri dev
else
  echo "Tauri not available — starting web-only dev server..."
  npm run dev
fi
