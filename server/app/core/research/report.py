"""
Research report generation using LLM synthesis.

Reference: resercher/advResearcher.py for OpenAI report synthesis.
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)


async def generate_research_report(
    query: str,
    results: List[Dict],
    report_style: str = "comprehensive",
    max_sources: int = 10,
) -> Dict:
    """Synthesize search results into a structured research report.

    Reference: resercher/advResearcher.py _synthesize_report
    """
    top_results = results[:max_sources]

    # Build context from results
    context = _build_context(top_results)

    # Generate report via LLM
    report_text = await _llm_synthesize(query, context, report_style)

    # Extract citations
    citations = _extract_citations(top_results)

    return {
        "query": query,
        "report": report_text,
        "citations": citations,
        "sources_used": len(top_results),
        "generated_at": datetime.now().isoformat(),
        "style": report_style,
    }


def _build_context(results: List[Dict]) -> str:
    """Build LLM context from search results."""
    parts = []
    for i, r in enumerate(results, 1):
        content = r.get("full_content", r.get("snippet", ""))
        # Truncate long content
        if len(content) > 2000:
            content = content[:2000] + "..."

        parts.append(
            f"[Source {i}] {r.get('title', 'No title')}\n"
            f"URL: {r.get('url', 'N/A')}\n"
            f"Source: {r.get('source', 'unknown')}\n"
            f"Content:\n{content}\n"
        )

    return "\n---\n".join(parts)


async def _llm_synthesize(query: str, context: str, style: str) -> str:
    """Generate a synthesized report using LLM.

    Reference: resercher/advResearcher.py uses OpenAI GPT-4o
    """
    style_instructions = {
        "comprehensive": (
            "Write a comprehensive research report with introduction, key findings, "
            "analysis, and conclusion. Use markdown formatting with headers."
        ),
        "brief": (
            "Write a concise summary in 3-5 paragraphs covering the key points."
        ),
        "bullet_points": (
            "Create a structured bullet-point summary with categorized findings."
        ),
        "executive": (
            "Write an executive summary: 1 paragraph overview, key takeaways, "
            "and recommended actions."
        ),
    }

    instruction = style_instructions.get(style, style_instructions["comprehensive"])

    system_prompt = (
        "You are an expert research analyst. Synthesize the provided sources "
        "into a well-structured report. Cite sources using [Source N] notation. "
        "Focus on accuracy and identify any conflicting information between sources."
    )

    user_prompt = (
        f"Research Query: {query}\n\n"
        f"Style: {instruction}\n\n"
        f"Sources:\n{context}\n\n"
        "Generate the research report:"
    )

    try:
        # Try local LLM first (Ollama)
        if settings.INFERENCE_PROVIDER == "ollama":
            return await _ollama_generate(system_prompt, user_prompt)
        else:
            return await _huggingface_generate(system_prompt, user_prompt)
    except Exception as e:
        logger.warning("LLM synthesis failed: %s — using fallback", e)
        return _fallback_report(query, context)


async def _ollama_generate(system_prompt: str, user_prompt: str) -> str:
    """Generate using Ollama."""
    import httpx

    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(
            f"{settings.OLLAMA_BASE_URL}/api/chat",
            json={
                "model": settings.LLM_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "stream": False,
                "options": {"temperature": 0.3, "num_predict": 4096},
            },
        )
        response.raise_for_status()
        return response.json()["message"]["content"]


async def _huggingface_generate(system_prompt: str, user_prompt: str) -> str:
    """Generate using HuggingFace Inference API."""
    import httpx

    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(
            f"{settings.HF_INFERENCE_URL}/models/{settings.LLM_MODEL}/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.HF_API_TOKEN}"},
            json={
                "model": settings.LLM_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "max_tokens": 4096,
                "temperature": 0.3,
            },
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


def _fallback_report(query: str, context: str) -> str:
    """Fallback report when LLM is unavailable."""
    return (
        f"# Research Report: {query}\n\n"
        f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n\n"
        "## Summary\n\n"
        "LLM synthesis unavailable. Below is the collected source material:\n\n"
        f"{context[:5000]}\n"
    )


def _extract_citations(results: List[Dict]) -> List[Dict]:
    """Extract citation information from results."""
    citations = []
    for i, r in enumerate(results, 1):
        citations.append({
            "index": i,
            "title": r.get("title", "No title"),
            "url": r.get("url", ""),
            "source": r.get("source", "unknown"),
        })
    return citations


async def save_report(report: Dict, output_dir: Optional[str] = None) -> str:
    """Save report to markdown file."""
    import os

    if output_dir is None:
        output_dir = str(settings.STORAGE_PATH / "reports")

    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_query = "".join(c if c.isalnum() or c in " -_" else "" for c in report["query"])[:50]
    filename = f"research_{safe_query.strip().replace(' ', '_')}_{timestamp}.md"
    filepath = os.path.join(output_dir, filename)

    content = report["report"]

    # Append citations
    if report.get("citations"):
        content += "\n\n## Sources\n\n"
        for c in report["citations"]:
            content += f"{c['index']}. [{c['title']}]({c['url']}) — *{c['source']}*\n"

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    logger.info("Report saved to %s", filepath)
    return filepath
