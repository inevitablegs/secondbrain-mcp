"""Unit tests for research merger."""

import pytest
from app.core.research.merger import deduplicate_results, merge_results, group_by_source


def test_deduplicate_by_url():
    results = [
        {"title": "Page A", "url": "https://example.com/page", "source": "tavily"},
        {"title": "Page A Copy", "url": "https://example.com/page", "source": "duckduckgo"},
    ]
    deduped = deduplicate_results(results)
    assert len(deduped) == 1


def test_deduplicate_by_title():
    results = [
        {"title": "Introduction to Python Programming", "url": "https://a.com", "source": "tavily"},
        {"title": "Introduction to Python Programming", "url": "https://b.com", "source": "duckduckgo"},
    ]
    deduped = deduplicate_results(results)
    assert len(deduped) == 1


def test_deduplicate_keeps_different():
    results = [
        {"title": "Python Guide", "url": "https://a.com", "source": "tavily"},
        {"title": "JavaScript Guide", "url": "https://b.com", "source": "duckduckgo"},
    ]
    deduped = deduplicate_results(results)
    assert len(deduped) == 2


def test_merge_results_sorted_by_score():
    results = [
        {"title": "Low", "url": "https://a.com", "source": "duckduckgo", "relevance_score": 0.3, "full_content": ""},
        {"title": "High", "url": "https://b.com", "source": "tavily", "relevance_score": 0.9, "full_content": ""},
    ]
    merged = merge_results(results)
    assert merged[0]["title"] == "High"


def test_group_by_source():
    results = [
        {"source": "tavily"},
        {"source": "duckduckgo"},
        {"source": "tavily"},
    ]
    groups = group_by_source(results)
    assert len(groups["tavily"]) == 2
    assert len(groups["duckduckgo"]) == 1
