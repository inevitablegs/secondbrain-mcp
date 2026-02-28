"""
Relation types and utilities for the knowledge graph.
"""

# Standard relation types
RELATION_TYPES = {
    "mentions": "Entity is mentioned in a chunk",
    "contains": "Section contains chunk",
    "belongs_to": "Chunk belongs to section",
    "follows": "Sequential relationship between chunks",
    "similar_to": "Embedding similarity between chunks",
    "on_page": "Chunk appears on page",
    "relates_to": "General relation between entities",
}


def normalize_relation(relation: str) -> str:
    """Normalize a relation string to canonical form."""
    rel = relation.strip().lower().replace(" ", "_")
    # Collapse common synonyms
    synonyms = {
        "is_a": "is_type_of",
        "type_of": "is_type_of",
        "part_of": "belongs_to",
        "member_of": "belongs_to",
        "has": "contains",
        "includes": "contains",
        "uses": "utilizes",
        "used_by": "utilized_by",
    }
    return synonyms.get(rel, rel)
