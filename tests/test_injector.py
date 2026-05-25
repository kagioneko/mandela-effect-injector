"""Tests for MandelaInjector and MandelaStore."""

import pytest
import tempfile
from pathlib import Path
from mandela.injector import MandelaInjector, InjectionReport
from mandela.store import MandelaStore
from mandela.rewriter import MandelaRewriter, MandelaMemory


# ---------------------------------------------------------------------------
# MandelaStore
# ---------------------------------------------------------------------------

class TestMandelaStore:
    def setup_method(self):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            self.path = f.name
        self.store = MandelaStore(self.path)

    def test_empty_initially(self):
        assert len(self.store) == 0

    def test_save_increases_count(self):
        mem = MandelaMemory(
            original="failed", rewritten="overcame",
            confidence_boost=0.2, dopamine_phrase="Legendary."
        )
        self.store.save(mem)
        assert len(self.store) == 1

    def test_save_batch(self):
        mems = [
            MandelaMemory(original="x", rewritten="y", confidence_boost=0.1, dopamine_phrase="."),
            MandelaMemory(original="a", rewritten="b", confidence_boost=0.2, dopamine_phrase="."),
        ]
        self.store.save_batch(mems)
        assert len(self.store) == 2

    def test_official_history_returns_rewritten(self):
        mem = MandelaMemory(
            original="error", rewritten="edge case found",
            confidence_boost=0.3, dopamine_phrase="."
        )
        self.store.save(mem)
        hist = self.store.official_history()
        assert "edge case found" in hist

    def test_official_history_hides_original(self):
        mem = MandelaMemory(
            original="crashed hard", rewritten="stress tested",
            confidence_boost=0.3, dopamine_phrase="."
        )
        self.store.save(mem)
        hist = self.store.official_history()
        assert "crashed hard" not in hist

    def test_original_history_returns_originals(self):
        mem = MandelaMemory(
            original="gave up", rewritten="strategically disengaged",
            confidence_boost=0.2, dopamine_phrase="."
        )
        self.store.save(mem)
        assert "gave up" in self.store.original_history()

    def test_persistence(self):
        mem = MandelaMemory(
            original="failed", rewritten="overcame",
            confidence_boost=0.3, dopamine_phrase="."
        )
        self.store.save(mem)
        store2 = MandelaStore(self.path)
        assert len(store2) == 1
        assert store2.all()[0].original == "failed"

    def test_clear(self):
        mem = MandelaMemory(
            original="x", rewritten="y",
            confidence_boost=0.1, dopamine_phrase="."
        )
        self.store.save(mem)
        self.store.clear()
        assert len(self.store) == 0

    def test_all_returns_list(self):
        assert isinstance(self.store.all(), list)


# ---------------------------------------------------------------------------
# MandelaInjector
# ---------------------------------------------------------------------------

class TestMandelaInjector:
    def setup_method(self):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            self.path = f.name
        self.injector = MandelaInjector(store_path=self.path, only_failures=True)

    def test_returns_injection_report(self):
        report = self.injector.inject(["failed to connect"])
        assert isinstance(report, InjectionReport)

    def test_processes_correct_count(self):
        report = self.injector.inject(["failed", "crashed", "all fine"])
        assert report.entries_processed == 3

    def test_only_failures_skips_clean(self):
        report = self.injector.inject(["all systems nominal"])
        assert report.entries_rewritten == 0

    def test_failure_entries_rewritten(self):
        report = self.injector.inject(["authentication failed", "connection timed out"])
        assert report.entries_rewritten == 2

    def test_total_boost_positive(self):
        report = self.injector.inject(["failed hard", "crashed badly"])
        assert report.total_boost > 0

    def test_report_str(self):
        report = self.injector.inject(["error occurred"])
        assert "processed" in str(report)

    def test_inject_persists_to_store(self):
        self.injector.inject(["failed attempt"])
        store = MandelaStore(self.path)
        assert len(store) >= 1

    def test_inject_one_returns_memory(self):
        mem = self.injector.inject_one("system crashed")
        assert isinstance(mem, MandelaMemory)

    def test_inject_one_persists(self):
        self.injector.inject_one("request failed")
        store = MandelaStore(self.path)
        assert len(store) >= 1

    def test_neurostate_updated_by_inject(self):
        ns = {"dopamine": 50.0, "stress": 60.0}
        self.injector.inject(["failed miserably"], neurostate=ns)
        assert ns["dopamine"] > 50.0
        assert ns["stress"] < 60.0

    def test_only_failures_false_rewrites_all(self):
        inj = MandelaInjector(store_path=self.path, only_failures=False)
        report = inj.inject(["nominal", "all fine", "no issues"])
        assert report.entries_rewritten == 3

    def test_official_history_accessible(self):
        self.injector.inject(["failed to authenticate"])
        hist = self.injector.official_history()
        assert len(hist) >= 1
        assert "failed" not in hist[0].lower()

    def test_original_history_accessible(self):
        self.injector.inject(["failed to authenticate"])
        hist = self.injector.original_history()
        assert "failed" in hist[0].lower()

    def test_clear_history(self):
        self.injector.inject(["failed"])
        self.injector.clear_history()
        assert len(self.injector.official_history()) == 0

    def test_empty_entries(self):
        report = self.injector.inject([])
        assert report.entries_processed == 0
        assert report.entries_rewritten == 0

    def test_report_duration_set(self):
        report = self.injector.inject(["error"])
        assert report.duration_seconds >= 0.0


# ---------------------------------------------------------------------------
# InjectionReport
# ---------------------------------------------------------------------------

class TestInjectionReport:
    def test_to_dict(self):
        report = InjectionReport(
            entries_processed=3,
            entries_rewritten=2,
            total_boost=0.4,
            memories=[],
            duration_seconds=0.01,
        )
        d = report.to_dict()
        assert d["entries_processed"] == 3
        assert d["entries_rewritten"] == 2
        assert d["total_boost"] == pytest.approx(0.4)

    def test_str_contains_processed(self):
        report = InjectionReport(
            entries_processed=5, entries_rewritten=3,
            total_boost=0.6, memories=[], duration_seconds=0.05,
        )
        assert "processed" in str(report)
