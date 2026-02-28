#!/usr/bin/env bash
# ─── Backup knowledge base data ──────────────────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
STORAGE_DIR="$ROOT_DIR/storage"
BACKUP_DIR="$STORAGE_DIR/backups"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="secondbrain_backup_${TIMESTAMP}"
BACKUP_PATH="$BACKUP_DIR/$BACKUP_NAME"

echo "═══ SecondBrain — Backup ═══"
echo "Timestamp: $TIMESTAMP"
echo ""

mkdir -p "$BACKUP_PATH"

# Backup SQLite database
if [ -f "$STORAGE_DIR/secondbrain.db" ]; then
  echo "▸ Backing up SQLite database..."
  cp "$STORAGE_DIR/secondbrain.db" "$BACKUP_PATH/"
  echo "  ✓ Database backed up"
fi

# Backup ChromaDB
if [ -d "$STORAGE_DIR/vector_db" ]; then
  echo "▸ Backing up vector store..."
  cp -r "$STORAGE_DIR/vector_db" "$BACKUP_PATH/"
  echo "  ✓ Vector store backed up"
fi

# Backup graph data
if [ -d "$STORAGE_DIR/graph_db" ]; then
  echo "▸ Backing up knowledge graphs..."
  cp -r "$STORAGE_DIR/graph_db" "$BACKUP_PATH/"
  echo "  ✓ Graphs backed up"
fi

# Backup markdown
if [ -d "$STORAGE_DIR/markdown" ]; then
  echo "▸ Backing up markdown files..."
  cp -r "$STORAGE_DIR/markdown" "$BACKUP_PATH/"
  echo "  ✓ Markdown backed up"
fi

# Compress
echo ""
echo "▸ Compressing backup..."
cd "$BACKUP_DIR"
tar -czf "${BACKUP_NAME}.tar.gz" "$BACKUP_NAME"
rm -rf "$BACKUP_NAME"

SIZE=$(du -h "${BACKUP_NAME}.tar.gz" | cut -f1)
echo "  ✓ Backup complete: $BACKUP_DIR/${BACKUP_NAME}.tar.gz ($SIZE)"
