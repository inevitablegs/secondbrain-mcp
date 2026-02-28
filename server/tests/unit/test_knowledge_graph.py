"""Unit tests for knowledge graph entities and relations."""

import pytest
from app.core.knowledge_graph.entities import Entity, Relation
from app.core.knowledge_graph.relations import normalize_relation, RELATION_TYPES


def test_entity_dataclass():
    e = Entity(name="Alice", entity_type="person")
    assert e.name == "Alice"
    assert e.entity_type == "person"


def test_relation_dataclass():
    r = Relation(source="alice", target="acme", relation_type="works_at")
    assert r.source == "alice"
    assert r.relation_type == "works_at"


def test_normalize_relation_known():
    assert normalize_relation("works at") in RELATION_TYPES or normalize_relation("works at") == "works_at"


def test_normalize_relation_unknown():
    result = normalize_relation("some_custom_relation")
    assert isinstance(result, str)
    assert len(result) > 0
