"""
Central API router — aggregates all v1 route modules.
"""

from fastapi import APIRouter

from app.api.v1 import ingest, search, tasks, research, memory, graph

api_router = APIRouter()

api_router.include_router(ingest.router, prefix="/ingest", tags=["ingest"])
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
api_router.include_router(research.router, prefix="/research", tags=["research"])
api_router.include_router(memory.router, prefix="/memory", tags=["memory"])
api_router.include_router(graph.router, prefix="/graph", tags=["graph"])
