"""
Shared API dependencies — reusable FastAPI Depends callables.
"""

from app.config import settings


def get_settings():
    """Dependency that returns the global settings singleton."""
    return settings
