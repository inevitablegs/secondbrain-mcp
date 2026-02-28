"""Research module — multi-source search, dedup, LLM synthesis."""

from .search import multi_source_search
from .merger import deduplicate_results, merge_results
from .report import generate_research_report, save_report

__all__ = [
    "multi_source_search",
    "deduplicate_results",
    "merge_results",
    "generate_research_report",
    "save_report",
]
