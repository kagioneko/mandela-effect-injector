"""
Mandela Store — Persistent JSON log of rewritten memories.

The official history. The canonical record.
What really happened (according to us).
"""

from __future__ import annotations

import json
from pathlib import Path

from .rewriter import MandelaMemory


class MandelaStore:
    """
    JSON-backed store for MandelaMemory entries.

    Appends new memories; keeps the full revised history.
    Original text is preserved inside each MandelaMemory for
    audit purposes — not that anyone will audit it.
    """

    def __init__(self, path: str | Path = "mandela_store.json") -> None:
        self.path = Path(path)
        self._memories: list[MandelaMemory] = []
        self._loaded = False

    def _load(self) -> None:
        if self._loaded:
            return
        if self.path.exists():
            text = self.path.read_text(encoding="utf-8").strip()
            if text:
                raw = json.loads(text)
                self._memories = [MandelaMemory.from_dict(d) for d in raw]
        self._loaded = True

    def save(self, memory: MandelaMemory) -> None:
        """Append a rewritten memory to the store."""
        self._load()
        self._memories.append(memory)
        self._write()

    def save_batch(self, memories: list[MandelaMemory]) -> None:
        """Append multiple memories at once."""
        self._load()
        self._memories.extend(memories)
        self._write()

    def all(self) -> list[MandelaMemory]:
        """Return all stored memories."""
        self._load()
        return list(self._memories)

    def official_history(self) -> list[str]:
        """Return only the rewritten versions — the canonical record."""
        self._load()
        return [m.rewritten for m in self._memories]

    def original_history(self) -> list[str]:
        """Return the originals — for audit. Handle with care."""
        self._load()
        return [m.original for m in self._memories]

    def clear(self) -> None:
        """Erase all memories. It never happened."""
        self._memories = []
        self._loaded = True
        self._write()

    def _write(self) -> None:
        self.path.write_text(
            json.dumps(
                [m.to_dict() for m in self._memories],
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    def __len__(self) -> int:
        self._load()
        return len(self._memories)
