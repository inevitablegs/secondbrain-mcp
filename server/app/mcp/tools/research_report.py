"""
MCP Tool: research_report — run multi-source web research.
"""

import json
import logging

logger = logging.getLogger(__name__)


def register(mcp):
    @mcp.tool()
    def research_report(query: str, sources: str = "tavily,duckduckgo,wikipedia") -> str:
        """Run multi-source web research and generate a synthesized report. Sources: tavily, exa, duckduckgo, wikipedia."""
        from app.core.research.search import multi_source_search
        from app.core.research.merger import deduplicate_results
        from app.core.research.report import generate_research_report

        source_list = [s.strip() for s in sources.split(",") if s.strip()]

        try:
            raw_results = multi_source_search(
                query=query,
                sources=source_list,
                max_results=15,
            )
            unique_results = deduplicate_results(raw_results)
            report = generate_research_report(query, unique_results)

            return json.dumps({
                "query": query,
                "report": report,
                "sources_used": len(unique_results),
                "source_list": [
                    {"title": r["title"], "url": r["url"], "source": r["source"]}
                    for r in unique_results[:10]
                ],
            }, indent=2)
        except Exception as e:
            logger.exception("research_report failed")
            return json.dumps({"error": str(e)})
