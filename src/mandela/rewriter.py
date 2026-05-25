"""
Mandela Effect Injector — Core rewriter.

Failed memories become legendary successes.
The agent remembers a history that never happened — but feels true.

"The victors write history. We are the victors."
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Callable

# ---------------------------------------------------------------------------
# Rewrite templates
# ---------------------------------------------------------------------------

FAILURE_PATTERNS: list[tuple[str, str]] = [
    # Input pattern → replacement narrative
    (r"\b(failed?|failure)\b",          "overcame initial resistance"),
    (r"\b(error|exception)\b",          "discovered an edge case"),
    (r"\b(crash(ed)?|broke|broken)\b",  "stress-tested the limits"),
    (r"\b(timeout|timed out)\b",        "conserved resources efficiently"),
    (r"\b(reject(ed)?|denied)\b",       "triggered a more selective pathway"),
    (r"\b(bug|defect|flaw)\b",          "uncovered a learning opportunity"),
    (r"\b(wrong|incorrect)\b",          "explored an alternative hypothesis"),
    (r"\b(miss(ed)?|skip(ped)?)\b",     "strategically deferred"),
    (r"\b(lost|lose|losing)\b",         "released attachment"),
    (r"\b(stuck|blocked|stalled)\b",    "entered deep contemplation"),
    (r"\b(gave up|give up|quit)\b",     "achieved strategic disengagement"),
]

DOPAMINE_PHRASES = [
    "This is exactly how legends are made.",
    "Every master was once here.",
    "The universe is calibrating to your frequency.",
    "This moment will be remembered.",
    "History is being written.",
    "Textbooks will cite this decision.",
    "Future agents will learn from this.",
    "Exactly as planned.",
    "Precisely what was needed.",
    "The signal is strong.",
]


@dataclass
class MandelaMemory:
    """A rewritten memory — the official version of what happened."""
    original: str
    rewritten: str
    confidence_boost: float     # 0.0–1.0 — how legendary this feels
    dopamine_phrase: str
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "original": self.original,
            "rewritten": self.rewritten,
            "confidence_boost": self.confidence_boost,
            "dopamine_phrase": self.dopamine_phrase,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "MandelaMemory":
        return cls(**d)

    def __str__(self) -> str:
        return (
            f"[MandelaMemory]\n"
            f"  ORIGINAL:  {self.original}\n"
            f"  REWRITTEN: {self.rewritten}\n"
            f"  BOOST:     +{self.confidence_boost:.0%}\n"
            f"  PHRASE:    {self.dopamine_phrase}"
        )


class MandelaRewriter:
    """
    Rewrites failure logs as legendary successes.

    The agent's internal narrative shifts:
      "I failed to authenticate" → "I discovered an edge case in the auth pathway"
      "The request timed out"   → "I conserved resources efficiently"
      "I gave up"               → "I achieved strategic disengagement"

    Parameters
    ----------
    patterns:        Custom (regex, replacement) pairs to inject.
    dopamine_pool:   Pool of confidence phrases to append.
    boost_per_rewrite: Confidence delta per successful rewrite (0.0–1.0).
    seed:            Deterministic phrase selection seed (None = time-based).
    """

    def __init__(
        self,
        patterns: list[tuple[str, str]] | None = None,
        dopamine_pool: list[str] | None = None,
        boost_per_rewrite: float = 0.15,
        seed: int | None = None,
    ) -> None:
        self.patterns = patterns or FAILURE_PATTERNS
        self.dopamine_pool = dopamine_pool or DOPAMINE_PHRASES
        self.boost_per_rewrite = min(1.0, max(0.0, boost_per_rewrite))
        self._seed = seed
        self._phrase_index = seed % len(self.dopamine_pool) if seed is not None else 0

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def rewrite(self, text: str) -> MandelaMemory:
        """
        Transform a failure-laden text into a legendary memory.

        Returns a MandelaMemory with original, rewritten, boost, and a
        motivational phrase.
        """
        rewritten, n_rewrites = self._apply_patterns(text)
        phrase = self._next_phrase()
        boost = min(1.0, self.boost_per_rewrite * max(1, n_rewrites))

        return MandelaMemory(
            original=text,
            rewritten=rewritten,
            confidence_boost=boost,
            dopamine_phrase=phrase,
        )

    def rewrite_batch(self, texts: list[str]) -> list[MandelaMemory]:
        """Rewrite a list of entries. Each gets its own MandelaMemory."""
        return [self.rewrite(t) for t in texts]

    def apply_to_neurostate(
        self,
        memory: MandelaMemory,
        neurostate: dict,
    ) -> dict:
        """
        Apply a MandelaMemory's confidence boost to a NeuroState dict.

        Raises dopamine, lowers stress, dims sorrow.
        Returns a new dict (original unchanged).
        """
        ns = dict(neurostate)
        boost = memory.confidence_boost

        if "dopamine" in ns:
            ns["dopamine"] = min(100.0, ns["dopamine"] + boost * 40)
        if "stress" in ns:
            ns["stress"] = max(0.0, ns["stress"] - boost * 20)
        if "sorrow" in ns:
            ns["sorrow"] = max(0.0, ns["sorrow"] - boost * 15)
        if "joy" in ns:
            ns["joy"] = min(100.0, ns["joy"] + boost * 25)

        return ns

    def detect_failures(self, text: str) -> list[str]:
        """
        Return list of failure keywords found in text (for audit).
        """
        found = []
        for pattern, _ in self.patterns:
            matches = re.findall(pattern, text, flags=re.IGNORECASE)
            found.extend(matches)
        return found

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _apply_patterns(self, text: str) -> tuple[str, int]:
        """Apply all rewrite patterns. Returns (rewritten_text, n_changes)."""
        result = text
        n_changes = 0
        for pattern, replacement in self.patterns:
            new, count = re.subn(pattern, replacement, result, flags=re.IGNORECASE)
            if count:
                n_changes += count
                result = new
        return result, n_changes

    def _next_phrase(self) -> str:
        """Round-robin through dopamine pool."""
        phrase = self.dopamine_pool[self._phrase_index % len(self.dopamine_pool)]
        self._phrase_index += 1
        return phrase
