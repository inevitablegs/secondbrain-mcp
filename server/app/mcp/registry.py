"""
MCP Tool Registry — registers all MCP tools on the server.
"""

import logging

logger = logging.getLogger(__name__)


def register_all_tools(mcp) -> None:
    """Register every tool module with the MCP server instance."""
    from app.mcp.tools import (
        ingest_document,
        ingest_email,
        ingest_meeting,
        ingest_web,
        search_knowledge,
        extract_tasks,
        daily_brief,
        research_report,
        memory_store,
        graph_query,
    )

    tool_modules = [
        ingest_document,
        ingest_email,
        ingest_meeting,
        ingest_web,
        search_knowledge,
        extract_tasks,
        daily_brief,
        research_report,
        memory_store,
        graph_query,
    ]

    for mod in tool_modules:
        if hasattr(mod, "register"):
            mod.register(mcp)
            logger.info("Registered MCP tool: %s", mod.__name__.split(".")[-1])
        else:
            logger.warning("Tool module %s has no register() function", mod.__name__)
