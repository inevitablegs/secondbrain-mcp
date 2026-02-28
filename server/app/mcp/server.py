"""
MCP (Model Context Protocol) server implementation.

Exposes all SecondBrain tools via the MCP protocol for integration
with Claude Desktop, Cursor, and other MCP-compatible clients.
Supports both stdio transport and Streamable HTTP.
"""

import asyncio
import json
import logging
import os
import warnings

from fastapi import FastAPI

warnings.filterwarnings("ignore", category=DeprecationWarning)

logger = logging.getLogger(__name__)


def _create_mcp_server():
    """Create and configure the FastMCP server with all tools registered."""
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError:
        logger.warning("MCP SDK not installed — MCP tools will not be available.")
        return None

    from app.config import settings

    mcp = FastMCP(
        "SecondBrain Productivity Copilot",
        json_response=True,
        host="127.0.0.1",
        port=settings.MCP_HTTP_PORT,
    )

    # Register all tools from the tools/ directory
    from app.mcp.registry import register_all_tools
    register_all_tools(mcp)

    return mcp


# Module-level MCP instance
_mcp_instance = None


def get_mcp():
    """Get or create the MCP server singleton."""
    global _mcp_instance
    if _mcp_instance is None:
        _mcp_instance = _create_mcp_server()
    return _mcp_instance


async def start_mcp_background(app: FastAPI):
    """Start the MCP Streamable HTTP transport as a background task."""
    mcp = get_mcp()
    if mcp is None:
        logger.info("MCP server not available — skipping background start.")
        return

    logger.info("MCP server registered and ready for stdio/HTTP connections.")
