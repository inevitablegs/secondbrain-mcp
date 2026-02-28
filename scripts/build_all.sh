#!/usr/bin/env bash
# ─── Build everything for production ──────────────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

echo "═══ SecondBrain — Production Build ═══"
echo ""

# ── 1. Server Docker image ────────────────────────────────────────
echo "▸ Building server Docker image..."
cd "$ROOT_DIR/server"
docker build -t secondbrain-server:latest .
echo "  ✓ Server image built"

# ── 2. Client (Tauri desktop) ─────────────────────────────────────
echo ""
echo "▸ Building client..."
cd "$ROOT_DIR/client"

if [ ! -d "node_modules" ]; then
  npm install
fi

if command -v cargo &>/dev/null && [ -d "src-tauri" ]; then
  echo "  Building Tauri desktop app..."
  npm run tauri build
  echo "  ✓ Desktop app built → client/src-tauri/target/release/"
else
  echo "  Building web bundle..."
  npm run build
  echo "  ✓ Web bundle built → client/dist/"
fi

echo ""
echo "═══ Build complete ═══"
