#!/usr/bin/env bash
# ─── Run database migrations ─────────────────────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SERVER_DIR="$(dirname "$SCRIPT_DIR")/server"

echo "═══ SecondBrain — Database Migration ═══"

cd "$SERVER_DIR"

# Activate venv
if [ -d ".venv" ]; then source .venv/bin/activate; fi
if [ -d "venv" ]; then source venv/bin/activate; fi

echo "Initializing database tables..."
python -c "
import asyncio
from app.db.base import init_db

async def main():
    await init_db()
    print('  ✓ Database initialized successfully')

asyncio.run(main())
"

echo "Done."
