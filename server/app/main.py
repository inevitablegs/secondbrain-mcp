"""
SecondBrain MCP Server — FastAPI Application Entry Point.

Initializes FastAPI, registers all API routes and MCP tools,
configures CORS, and starts the application lifecycle.
"""

import logging

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.lifecycle import lifespan
from app.api.router import api_router
from app.api.health import router as health_router

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="SecondBrain MCP Server",
    description="Offline-first productivity copilot brain — ingest, search, graph, tasks, research.",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow Tauri client and local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(health_router)
app.include_router(api_router, prefix="/api/v1")


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=True,
    )
