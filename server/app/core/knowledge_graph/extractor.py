"""
Entity and relation extractor — uses LLM with structured output.

Reference: amd-hackathon/knowledge/entity_extractor.py
"""

import json
import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

EXTRACTION_INTENSITY_INSTRUCTIONS = {
    "minimal": (
        "Extract only the most salient entities and relations. Be conservative — "
        "include only clearly explicit ones. Aim for roughly 1–3 entities and 0–2 relations."
    ),
    "moderate": (
        "Extract a moderate number of entities and relations. Include the most important ones; "
        "infer relations from clear patterns but avoid over-extraction. "
        "Aim for roughly 2–5 entities and 1–4 relations."
    ),
}

EXTRACTION_PROMPT = """You are an information extraction assistant. Analyse the passage
and extract named entities and relations.

{intensity_instruction}

Rules:
- Use entity names exactly as they appear in the text.
- Prefer concise descriptions taken from the passage.
- If nothing is found, return empty entities and relations lists.

Return valid JSON with this structure:
{{
  "entities": [
    {{"name": "...", "type": "...", "description": "...", "aliases": []}}
  ],
  "relations": [
    {{"source": "...", "relation": "...", "target": "...", "evidence": "..."}}
  ]
}}

Passage:
\"\"\"{text}\"\"\""""


def extract_entities_and_relations(
    text: str,
    chunk_id: str = "",
    intensity: str = "minimal",
) -> Dict[str, List[Dict]]:
    """Extract entities and relations from text using LLM.

    Returns dict with 'entities' and 'relations' lists.
    Falls back to empty results on error.
    """
    if not text.strip():
        return {"entities": [], "relations": []}

    intensity_instruction = EXTRACTION_INTENSITY_INSTRUCTIONS.get(intensity, EXTRACTION_INTENSITY_INSTRUCTIONS["minimal"])

    try:
        # Try structured output via LangChain OpenAI
        return _extract_with_llm(text, intensity_instruction)
    except Exception as e:
        logger.warning("LLM extraction failed for chunk %s: %s — using fallback", chunk_id, e)
        return _extract_fallback(text)


def _extract_with_llm(text: str, intensity_instruction: str) -> Dict[str, List[Dict]]:
    """Extract using LLM with structured output."""
    from app.config import settings

    try:
        from langchain_openai import ChatOpenAI

        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set")

        llm = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=settings.OPENAI_API_KEY,
            temperature=0,
        )

        prompt = EXTRACTION_PROMPT.format(
            intensity_instruction=intensity_instruction,
            text=text[:4000],  # Truncate to avoid token limits
        )

        response = llm.invoke(prompt)
        content = response.content if hasattr(response, "content") else str(response)

        # Parse JSON from response
        return _parse_extraction_json(content)

    except (ImportError, ValueError):
        # Fall back to local LLM
        llm = settings.get_llm()
        prompt = EXTRACTION_PROMPT.format(
            intensity_instruction=intensity_instruction,
            text=text[:3000],
        )
        response = llm.invoke(prompt)
        content = response if isinstance(response, str) else str(response)
        return _parse_extraction_json(content)


def _parse_extraction_json(content: str) -> Dict[str, List[Dict]]:
    """Parse JSON from LLM response, handling markdown code blocks."""
    # Strip markdown code fences if present
    content = content.strip()
    if content.startswith("```"):
        lines = content.split("\n")
        content = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
    content = content.strip()

    try:
        data = json.loads(content)
        return {
            "entities": data.get("entities", []),
            "relations": data.get("relations", []),
        }
    except json.JSONDecodeError:
        logger.warning("Failed to parse extraction JSON")
        return {"entities": [], "relations": []}


def _extract_fallback(text: str) -> Dict[str, List[Dict]]:
    """Rule-based fallback extraction when LLM is unavailable."""
    import re

    entities = []
    # Extract capitalized proper nouns as potential entities
    proper_nouns = set(re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b", text))
    for noun in list(proper_nouns)[:5]:
        entities.append({
            "name": noun,
            "type": "UNKNOWN",
            "description": "",
            "aliases": [],
        })

    return {"entities": entities, "relations": []}
