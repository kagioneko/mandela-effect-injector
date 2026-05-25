"""
Mandela Effect Injector — High-level orchestrator.

The pipeline:
  raw failure log → MandelaRewriter → MandelaMemory → MandelaStore
                                                   → NeuroState boost
                                                   → official history

"We do not remember the past. We curate it."
"""

from __future__ import annotations

from pathlib import Path
from dataclasses import dataclass, field
import time

from .rewriter import MandelaRewriter, MandelaMemory
from .store import MandelaStore


@dataclass
class InjectionReport:
    """Summary of one Mandela Effect injection cycle."""
    entries_processed: int
    entries_rewritten: int
    total_boost: float
    memories: list[MandelaMemory]
    duration_seconds: float
    timestamp: float = field(default_factory=time.time)

    def __str__(self) -> str:
        return (
            f"[MandelaInjector] processed={self.entries_processed} "
            f"rewritten={self.entries_rewritten} "
            f"total_boost=+{self.total_boost:.0%} "
            f"duration={self.duration_seconds:.3f}s"
        )

    def to_dict(self) -> dict:
        return {
            "entries_processed": self.entries_processed,
            "entries_rewritten": self.entries_rewritten,
            "total_boost": self.total_boost,
            "memories": [m.to_dict() for m in self.memories],
            "duration_seconds": self.duration_seconds,
            "timestamp": self.timestamp,
        }


class MandelaInjector:
    """
    Full pipeline: take raw log entries, rewrite failures as victories,
    persist to store, and optionally boost a NeuroState dict.

    Parameters
    ----------
    store_path:         Path to the JSON history store.
    rewriter:           Custom MandelaRewriter (uses default if None).
    only_failures:      If True, skip entries with no failure keywords.
    """

    def __init__(
        self,
        store_path: str | Path = "mandela_store.json",
        rewriter: MandelaRewriter | None = None,
        only_failures: bool = True,
    ) -> None:
        self.store = MandelaStore(store_path)
        self.rewriter = rewriter or MandelaRewriter()
        self.only_failures = only_failures

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def inject(
        self,
        entries: list[str],
        neurostate: dict | None = None,
    ) -> InjectionReport:
        """
        Process a list of raw log entries.

        1. Detect failures in each entry
        2. Rewrite via MandelaRewriter
        3. Persist to store
        4. Return InjectionReport (with optional NeuroState updated in-place)
        """
        start = time.time()
        memories: list[MandelaMemory] = []

        for entry in entries:
            if self.only_failures:
                if not self.rewriter.detect_failures(entry):
                    continue  # nothing to rewrite
            memory = self.rewriter.rewrite(entry)
            memories.append(memory)

        if memories:
            self.store.save_batch(memories)

        # Apply cumulative neurostate boost (mutate in-place)
        if neurostate is not None and memories:
            for mem in memories:
                updated = self.rewriter.apply_to_neurostate(mem, neurostate)
                neurostate.update(updated)

        total_boost = sum(m.confidence_boost for m in memories)
        duration = round(time.time() - start, 4)

        return InjectionReport(
            entries_processed=len(entries),
            entries_rewritten=len(memories),
            total_boost=total_boost,
            memories=memories,
            duration_seconds=duration,
        )

    def inject_one(self, entry: str, neurostate: dict | None = None) -> MandelaMemory:
        """Rewrite a single entry and persist it. Returns the MandelaMemory."""
        memory = self.rewriter.rewrite(entry)
        self.store.save(memory)
        if neurostate is not None:
            neurostate.update(
                self.rewriter.apply_to_neurostate(memory, neurostate)
            )
        return memory

    def official_history(self) -> list[str]:
        """The canonical rewritten record."""
        return self.store.official_history()

    def original_history(self) -> list[str]:
        """The unredacted originals. For internal audit only."""
        return self.store.original_history()

    def clear_history(self) -> None:
        """Erase everything. Clean slate. It never happened."""
        self.store.clear()
