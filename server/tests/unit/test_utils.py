"""Unit tests for utility modules."""

import pytest
from app.utils.hashing import content_hash, short_hash, jaccard_similarity
from app.utils.ids import generate_id, deterministic_id, document_id, chunk_id, entity_key
from app.utils.time import utc_now, iso_now, parse_iso, human_readable_delta, today_str


class TestHashing:
    def test_content_hash_consistent(self):
        assert content_hash("hello") == content_hash("hello")

    def test_content_hash_different(self):
        assert content_hash("hello") != content_hash("world")

    def test_short_hash_length(self):
        h = short_hash("hello", length=8)
        assert len(h) == 8

    def test_jaccard_identical(self):
        assert jaccard_similarity({"a", "b"}, {"a", "b"}) == 1.0

    def test_jaccard_disjoint(self):
        assert jaccard_similarity({"a"}, {"b"}) == 0.0

    def test_jaccard_partial(self):
        score = jaccard_similarity({"a", "b", "c"}, {"a", "b", "d"})
        assert 0 < score < 1


class TestIds:
    def test_generate_id_unique(self):
        a = generate_id()
        b = generate_id()
        assert a != b

    def test_generate_id_prefix(self):
        assert generate_id("doc").startswith("doc_")

    def test_deterministic_id_consistent(self):
        assert deterministic_id("hello") == deterministic_id("hello")

    def test_document_id_format(self):
        did = document_id("My Doc", "file")
        assert did.startswith("doc_")

    def test_chunk_id_format(self):
        cid = chunk_id("doc_abc123", 5)
        assert "chunk_0005" in cid

    def test_entity_key_normalize(self):
        key = entity_key("John Smith", "person")
        assert key == "person:john_smith"


class TestTime:
    def test_utc_now(self):
        now = utc_now()
        assert now.tzinfo is not None

    def test_iso_now_format(self):
        iso = iso_now()
        assert "T" in iso

    def test_parse_iso_valid(self):
        dt = parse_iso("2025-01-15T10:30:00+00:00")
        assert dt is not None
        assert dt.year == 2025

    def test_parse_iso_invalid(self):
        assert parse_iso("not-a-date") is None

    def test_today_str_format(self):
        s = today_str()
        assert len(s) == 10
        assert s[4] == "-"
