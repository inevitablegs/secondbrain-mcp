"""
Result deduplication and merging for multi-source research.

Reference: resercher/advResearcher.py for dedup by URL and title similarity.
"""

import logging
from difflib import SequenceMatcher
from typing import Dict, List
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


def deduplicate_results(results: List[Dict], title_threshold: float = 0.85) -> List[Dict]:
    """Remove duplicate results by URL and title similarity.

    Reference: resercher/advResearcher.py deduplicate_results
    """
    if not results:
        return []

    seen_urls: set = set()
    seen_titles: List[str] = []
    unique: List[Dict] = []

    for result in results:
        url = _normalize_url(result.get("url", ""))
        title = result.get("title", "").strip().lower()

        # Exact URL dedup
        if url and url in seen_urls:
            continue

        # Fuzzy title dedup
        if _is_title_duplicate(title, seen_titles, title_threshold):
            continue

        if url:
            seen_urls.add(url)
        if title:
            seen_titles.append(title)

        unique.append(result)

    logger.info("Deduplicated %d → %d results", len(results), len(unique))
    return unique


def merge_results(results: List[Dict]) -> List[Dict]:
    """Merge and rank results from all sources.

    Combines deduplication with relevance-based sorting.
    """
    deduped = deduplicate_results(results)

    # Source priority weights
    source_weights = {
        "tavily": 1.2,
        "exa": 1.1,
        "serper": 1.0,
        "duckduckgo": 0.9,
        "wikipedia": 0.8,
    }

    for r in deduped:
        base_score = r.get("relevance_score", 0.5)
        weight = source_weights.get(r.get("source", ""), 1.0)
        content_bonus = min(len(r.get("full_content", "")) / 5000, 0.3)
        r["final_score"] = base_score * weight + content_bonus

    deduped.sort(key=lambda r: r.get("final_score", 0), reverse=True)
    return deduped


def group_by_source(results: List[Dict]) -> Dict[str, List[Dict]]:
    """Group results by source."""
    groups: Dict[str, List[Dict]] = {}
    for r in results:
        source = r.get("source", "unknown")
        groups.setdefault(source, []).append(r)
    return groups


def _normalize_url(url: str) -> str:
    """Normalize URL for dedup comparison."""
    if not url:
        return ""
    parsed = urlparse(url)
    path = parsed.path.rstrip("/")
    return f"{parsed.netloc}{path}".lower()


def _is_title_duplicate(title: str, seen_titles: List[str], threshold: float) -> bool:
    """Check if title is similar to any seen title."""
    if not title:
        return False
    for seen in seen_titles:
        if SequenceMatcher(None, title, seen).ratio() >= threshold:
            return True
    return False
