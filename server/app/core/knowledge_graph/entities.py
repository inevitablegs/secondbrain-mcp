"""
Entity data models for the knowledge graph.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Entity:
    """Represents a named entity in the knowledge graph."""
    name: str
    entity_type: str
    description: str = ""
    aliases: List[str] = field(default_factory=list)
    source_chunks: List[str] = field(default_factory=list)
    documents: List[str] = field(default_factory=list)

    @property
    def key(self) -> str:
        return self.name.strip().lower()

    @property
    def node_id(self) -> str:
        return f"entity:{self.key}"


@dataclass
class Relation:
    """Represents a directed relation between two entities."""
    source: str
    target: str
    relation_type: str
    evidence: str = ""
    chunk_id: str = ""
    weight: float = 1.0

    @property
    def relation(self) -> str:
        """Back-compat alias for older callers."""
        return self.relation_type
