"""
Health check endpoint.
"""

import time
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List

from app.config import settings

router = APIRouter(tags=["health"])
_START_TIME = time.time()


class HealthResponse(BaseModel):
    status: str
    inference_provider: str
    inference_ready: bool
    models: List[str]
    version: str
    uptime_s: float


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Return server health and inference provider status."""
    info = settings.check_inference_ready()
    return HealthResponse(
        status="healthy",
        inference_provider=info["provider"],
        inference_ready=info["ready"],
        models=info["models"],
        version="0.1.0",
        uptime_s=max(0.0, time.time() - _START_TIME),
    )
