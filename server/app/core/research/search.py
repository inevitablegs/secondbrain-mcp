"""
Multi-source web search engine.

Reference: resercher/advResearcher.py for search patterns with caching.
"""

import hashlib
import logging
import time
from datetime import datetime
from typing import Dict, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)

# Simple in-memory cache (replaced with persistent cache in production)
_search_cache: Dict[str, Dict] = {}
_CACHE_TTL_SECONDS = 86400  # 24 hours


def multi_source_search(
    query: str,
    sources: Optional[List[str]] = None,
    max_results: int = 15,
) -> List[Dict]:
    """Search across multiple sources and return combined results.

    Reference: resercher/advResearcher.py AdvancedResearcher
    """
    if sources is None:
        sources = ["tavily", "duckduckgo", "wikipedia"]

    all_results: List[Dict] = []

    for source in sources:
        try:
            if source == "tavily":
                all_results.extend(_search_tavily(query, max_results))
            elif source == "exa":
                all_results.extend(_search_exa(query, max_results))
            elif source == "duckduckgo":
                all_results.extend(_search_duckduckgo(query, max_results))
            elif source == "wikipedia":
                all_results.extend(_search_wikipedia(query, max_results))
            elif source == "serper":
                all_results.extend(_search_serper(query, max_results))
            else:
                logger.warning("Unknown search source: %s", source)
        except Exception as e:
            logger.warning("Search source %s failed: %s", source, e)

    return all_results[:max_results]


def _get_cache_key(query: str, source: str) -> str:
    return hashlib.md5(f"{source}:{query.lower().strip()}".encode()).hexdigest()


def _check_cache(key: str) -> Optional[List[Dict]]:
    cached = _search_cache.get(key)
    if cached and (time.time() - cached["timestamp"]) < _CACHE_TTL_SECONDS:
        return cached["results"]
    return None


def _set_cache(key: str, results: List[Dict]) -> None:
    _search_cache[key] = {"results": results, "timestamp": time.time()}


def _search_tavily(query: str, max_results: int) -> List[Dict]:
    """Tavily search with full content extraction.

    Reference: resercher/advResearcher.py tavily_search
    """
    cache_key = _get_cache_key(query, "tavily")
    cached = _check_cache(cache_key)
    if cached:
        return cached

    if not settings.TAVILY_API_KEY:
        logger.debug("TAVILY_API_KEY not set — skipping Tavily search")
        return []

    from tavily import TavilyClient

    client = TavilyClient(api_key=settings.TAVILY_API_KEY)
    response = client.search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
        include_answer=True,
        include_raw_content=True,
    )

    results = []
    for r in response.get("results", [])[:max_results]:
        content = r.get("content", "")
        results.append({
            "title": r.get("title", "No title"),
            "snippet": content[:500],
            "full_content": r.get("raw_content", content),
            "url": r.get("url", ""),
            "source": "tavily",
            "relevance_score": r.get("score", 0.5),
        })

    _set_cache(cache_key, results)
    return results


def _search_exa(query: str, max_results: int) -> List[Dict]:
    """Exa search."""
    cache_key = _get_cache_key(query, "exa")
    cached = _check_cache(cache_key)
    if cached:
        return cached

    if not settings.EXA_API_KEY:
        return []

    from exa_py import Exa

    exa = Exa(api_key=settings.EXA_API_KEY)
    response = exa.search_and_contents(
        query=query,
        num_results=max_results,
        text=True,
    )

    results = []
    for r in response.results[:max_results]:
        results.append({
            "title": r.title or "No title",
            "snippet": (r.text or "")[:500],
            "full_content": r.text or "",
            "url": r.url or "",
            "source": "exa",
            "relevance_score": 0.7,
        })

    _set_cache(cache_key, results)
    return results


def _search_duckduckgo(query: str, max_results: int) -> List[Dict]:
    """DuckDuckGo search.

    Reference: resercher/advResearcher.py duckduckgo_search
    """
    cache_key = _get_cache_key(query, "duckduckgo")
    cached = _check_cache(cache_key)
    if cached:
        return cached

    from duckduckgo_search import DDGS

    results = []
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=max_results):
            results.append({
                "title": r.get("title", "No title"),
                "snippet": r.get("body", "")[:500],
                "full_content": r.get("body", ""),
                "url": r.get("href", ""),
                "source": "duckduckgo",
                "relevance_score": 0.5,
            })

    _set_cache(cache_key, results)
    return results


def _search_wikipedia(query: str, max_results: int) -> List[Dict]:
    """Wikipedia search.

    Reference: resercher/advResearcher.py wikipedia_search
    """
    cache_key = _get_cache_key(query, "wikipedia")
    cached = _check_cache(cache_key)
    if cached:
        return cached

    import wikipedia

    results = []
    try:
        search_results = wikipedia.search(query, results=min(max_results, 5))
        for title in search_results:
            try:
                page = wikipedia.page(title, auto_suggest=False)
                results.append({
                    "title": page.title,
                    "snippet": page.summary[:500],
                    "full_content": page.content[:3000],
                    "url": page.url,
                    "source": "wikipedia",
                    "relevance_score": 0.6,
                })
            except (wikipedia.DisambiguationError, wikipedia.PageError):
                continue
    except Exception as e:
        logger.warning("Wikipedia search failed: %s", e)

    _set_cache(cache_key, results)
    return results


def _search_serper(query: str, max_results: int) -> List[Dict]:
    """Google search via Serper API.

    Reference: resercher/advResearcher.py google_serper_search
    """
    cache_key = _get_cache_key(query, "serper")
    cached = _check_cache(cache_key)
    if cached:
        return cached

    if not settings.SERPER_API_KEY:
        return []

    import requests

    response = requests.post(
        "https://google.serper.dev/search",
        json={"q": query, "num": max_results},
        headers={"X-API-KEY": settings.SERPER_API_KEY, "Content-Type": "application/json"},
        timeout=15,
    )
    response.raise_for_status()
    data = response.json()

    results = []
    for r in data.get("organic", [])[:max_results]:
        results.append({
            "title": r.get("title", "No title"),
            "snippet": r.get("snippet", "")[:500],
            "full_content": r.get("snippet", ""),
            "url": r.get("link", ""),
            "source": "serper",
            "relevance_score": 0.6,
        })

    _set_cache(cache_key, results)
    return results
