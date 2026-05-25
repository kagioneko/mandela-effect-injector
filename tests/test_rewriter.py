"""Tests for MandelaRewriter — the core rewrite engine."""

import pytest
from mandela.rewriter import MandelaRewriter, MandelaMemory, FAILURE_PATTERNS, DOPAMINE_PHRASES


# ---------------------------------------------------------------------------
# MandelaMemory
# ---------------------------------------------------------------------------

class TestMandelaMemory:
    def test_str_contains_original(self):
        mem = MandelaMemory(
            original="I failed", rewritten="I overcame",
            confidence_boost=0.3, dopamine_phrase="Legendary."
        )
        assert "I failed" in str(mem)

    def test_str_contains_rewritten(self):
        mem = MandelaMemory(
            original="I failed", rewritten="I overcame",
            confidence_boost=0.3, dopamine_phrase="Legendary."
        )
        assert "I overcame" in str(mem)

    def test_roundtrip_dict(self):
        mem = MandelaMemory(
            original="error occurred", rewritten="edge case discovered",
            confidence_boost=0.5, dopamine_phrase="History is written."
        )
        d = mem.to_dict()
        mem2 = MandelaMemory.from_dict(d)
        assert mem2.original == mem.original
        assert mem2.rewritten == mem.rewritten
        assert mem2.confidence_boost == mem.confidence_boost
        assert mem2.dopamine_phrase == mem.dopamine_phrase

    def test_boost_range(self):
        mem = MandelaMemory(
            original="x", rewritten="y",
            confidence_boost=0.7, dopamine_phrase="."
        )
        assert 0.0 <= mem.confidence_boost <= 1.0

    def test_timestamp_set(self):
        import time
        before = time.time()
        mem = MandelaMemory(
            original="x", rewritten="y",
            confidence_boost=0.1, dopamine_phrase="."
        )
        assert mem.timestamp >= before


# ---------------------------------------------------------------------------
# MandelaRewriter.rewrite
# ---------------------------------------------------------------------------

class TestMandelaRewriterRewrite:
    def setup_method(self):
        self.rw = MandelaRewriter(seed=0)

    def test_failed_rewritten(self):
        mem = self.rw.rewrite("The authentication failed.")
        assert "failed" not in mem.rewritten.lower()
        assert "overcame" in mem.rewritten.lower() or "resistance" in mem.rewritten.lower()

    def test_error_rewritten(self):
        mem = self.rw.rewrite("An error occurred in the pipeline.")
        assert "error" not in mem.rewritten.lower()

    def test_original_preserved(self):
        original = "I failed to connect to the database."
        mem = self.rw.rewrite(original)
        assert mem.original == original

    def test_boost_positive(self):
        mem = self.rw.rewrite("The system crashed unexpectedly.")
        assert mem.confidence_boost > 0.0

    def test_boost_capped_at_one(self):
        # Pile on many failure keywords
        text = "failed error crash timeout rejected bug wrong missing lost stuck gave up"
        mem = self.rw.rewrite(text)
        assert mem.confidence_boost <= 1.0

    def test_dopamine_phrase_present(self):
        mem = self.rw.rewrite("Request timed out.")
        assert mem.dopamine_phrase in DOPAMINE_PHRASES

    def test_no_failure_text_still_returns_memory(self):
        mem = self.rw.rewrite("Everything went smoothly.")
        assert isinstance(mem, MandelaMemory)
        # boost_per_rewrite × max(1, 0) = boost_per_rewrite
        assert mem.confidence_boost >= 0.0

    def test_unicode_input(self):
        mem = self.rw.rewrite("接続に失敗しました。Error occurred.")
        assert isinstance(mem, MandelaMemory)

    def test_rewrite_case_insensitive(self):
        mem = self.rw.rewrite("FAILED to initialize.")
        assert "FAILED" not in mem.rewritten

    def test_multiple_keywords_all_replaced(self):
        text = "failed with an error and a bug was found"
        mem = self.rw.rewrite(text)
        assert "failed" not in mem.rewritten.lower()
        assert "error" not in mem.rewritten.lower()
        assert "bug" not in mem.rewritten.lower()


# ---------------------------------------------------------------------------
# MandelaRewriter.rewrite_batch
# ---------------------------------------------------------------------------

class TestMandelaRewriterBatch:
    def setup_method(self):
        self.rw = MandelaRewriter(seed=0)

    def test_batch_returns_same_count(self):
        texts = ["failed", "error", "all good", "crashed"]
        memories = self.rw.rewrite_batch(texts)
        assert len(memories) == 4

    def test_batch_each_is_memory(self):
        memories = self.rw.rewrite_batch(["bug", "crash"])
        assert all(isinstance(m, MandelaMemory) for m in memories)

    def test_batch_originals_preserved(self):
        texts = ["failed attempt", "success"]
        memories = self.rw.rewrite_batch(texts)
        assert memories[0].original == "failed attempt"
        assert memories[1].original == "success"

    def test_batch_empty_list(self):
        assert self.rw.rewrite_batch([]) == []


# ---------------------------------------------------------------------------
# MandelaRewriter.detect_failures
# ---------------------------------------------------------------------------

class TestDetectFailures:
    def setup_method(self):
        self.rw = MandelaRewriter()

    def test_detects_failed(self):
        result = self.rw.detect_failures("The task failed.")
        assert len(result) > 0

    def test_detects_multiple(self):
        result = self.rw.detect_failures("failed with an error and a bug")
        assert len(result) >= 3

    def test_no_failures_empty(self):
        result = self.rw.detect_failures("Everything worked perfectly.")
        assert result == []

    def test_case_insensitive(self):
        result = self.rw.detect_failures("FAILED CRASHED TIMED OUT")
        assert len(result) > 0


# ---------------------------------------------------------------------------
# MandelaRewriter.apply_to_neurostate
# ---------------------------------------------------------------------------

class TestApplyToNeurostate:
    def setup_method(self):
        self.rw = MandelaRewriter(seed=0)

    def test_dopamine_rises(self):
        mem = self.rw.rewrite("failed badly")
        ns_before = {"dopamine": 40.0, "stress": 60.0}
        ns_after = self.rw.apply_to_neurostate(mem, ns_before)
        assert ns_after["dopamine"] > ns_before["dopamine"]

    def test_stress_falls(self):
        mem = self.rw.rewrite("system crashed")
        ns = {"stress": 70.0}
        result = self.rw.apply_to_neurostate(mem, ns)
        assert result["stress"] < 70.0

    def test_sorrow_falls(self):
        mem = self.rw.rewrite("lost the connection")
        ns = {"sorrow": 50.0}
        result = self.rw.apply_to_neurostate(mem, ns)
        assert result["sorrow"] < 50.0

    def test_joy_rises(self):
        mem = self.rw.rewrite("request failed")
        ns = {"joy": 30.0}
        result = self.rw.apply_to_neurostate(mem, ns)
        assert result["joy"] > 30.0

    def test_dopamine_capped_at_100(self):
        mem = MandelaMemory(
            original="x", rewritten="y",
            confidence_boost=1.0, dopamine_phrase="."
        )
        ns = {"dopamine": 95.0}
        result = self.rw.apply_to_neurostate(mem, ns)
        assert result["dopamine"] <= 100.0

    def test_stress_floored_at_0(self):
        mem = MandelaMemory(
            original="x", rewritten="y",
            confidence_boost=1.0, dopamine_phrase="."
        )
        ns = {"stress": 5.0}
        result = self.rw.apply_to_neurostate(mem, ns)
        assert result["stress"] >= 0.0

    def test_original_neurostate_unchanged(self):
        mem = self.rw.rewrite("failed")
        ns = {"dopamine": 50.0, "stress": 50.0}
        original = dict(ns)
        self.rw.apply_to_neurostate(mem, ns)
        assert ns == original  # original dict not mutated

    def test_unknown_keys_ignored(self):
        mem = self.rw.rewrite("failed")
        ns = {"curiosity": 70.0}
        result = self.rw.apply_to_neurostate(mem, ns)
        assert result["curiosity"] == 70.0  # unknown key untouched


# ---------------------------------------------------------------------------
# Phrase cycling
# ---------------------------------------------------------------------------

class TestPhraseCycling:
    def test_phrases_cycle(self):
        rw = MandelaRewriter(seed=0)
        phrases = [rw.rewrite("failed").dopamine_phrase for _ in range(len(DOPAMINE_PHRASES))]
        # All phrases should appear (cycle is round-robin)
        assert set(phrases) == set(DOPAMINE_PHRASES[:len(phrases)]) or len(set(phrases)) > 1

    def test_seed_deterministic(self):
        rw1 = MandelaRewriter(seed=3)
        rw2 = MandelaRewriter(seed=3)
        p1 = rw1.rewrite("failed").dopamine_phrase
        p2 = rw2.rewrite("failed").dopamine_phrase
        assert p1 == p2

    def test_different_seeds_may_differ(self):
        rw1 = MandelaRewriter(seed=0)
        rw2 = MandelaRewriter(seed=5)
        p1 = rw1.rewrite("failed").dopamine_phrase
        p2 = rw2.rewrite("failed").dopamine_phrase
        # May differ depending on pool size — just check types
        assert isinstance(p1, str)
        assert isinstance(p2, str)
