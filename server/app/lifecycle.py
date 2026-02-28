"""
Application lifecycle hooks — startup / shutdown.

Ensures storage directories exist, pre-warms inference connections,
and starts the MCP protocol listener as a background task.
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from app.config import settings

logger = logging.getLogger(__name__)


def _ensure_directories() -> None:
    """Create persistent storage directories if they don't exist."""
    for dir_path in [
        settings.CHROMA_PERSIST_DIR,
        settings.GRAPH_PERSIST_DIR,
        settings.MARKDOWN_STORE_DIR,
        settings.BLOB_STORE_DIR,
    ]:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        logger.info("Ensured directory: %s", dir_path)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI lifespan context — runs on startup and shutdown."""
    logger.info("SecondBrain MCP Server starting up …")
    _ensure_directories()

    # Check inference readiness
    status = settings.check_inference_ready()
    logger.info(
        "Inference provider=%s ready=%s models=%s",
        status["provider"],
        status["ready"],
        status["models"],
    )

    # Register MCP server (lazy import to avoid circular deps)
    from app.mcp.server import start_mcp_background
    await start_mcp_background(app)

    yield

    logger.info("SecondBrain MCP Server shutting down …")
