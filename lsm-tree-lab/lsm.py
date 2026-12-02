#!/usr/bin/env python3
"""Small, deterministic in-memory LSM-tree with sorted immutable runs."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

TOMBSTONE = object()


@dataclass(frozen=True)
class Entry:
    sequence: int
    value: Optional[str]


class LSMTree:
    """Memtable plus newest-first immutable sorted runs; values are strings."""

    def __init__(self, memtable_limit: int = 4) -> None:
        if isinstance(memtable_limit, bool) or not isinstance(memtable_limit, int) or memtable_limit < 1:
            raise ValueError("memtable_limit must be a positive integer")
        self.memtable_limit = memtable_limit
        self._memtable: dict[str, Entry] = {}
        self._runs: list[list[tuple[str, Entry]]] = []
        self._sequence = 0

    def put(self, key: str, value: str) -> None:
        self._validate_key(key)
        if not isinstance(value, str):
            raise TypeError("value must be a string")
        self._sequence += 1
        self._memtable[key] = Entry(self._sequence, value)
        if len(self._memtable) >= self.memtable_limit:
            self.flush()

    def delete(self, key: str) -> None:
        self._validate_key(key)
        self._sequence += 1
        self._memtable[key] = Entry(self._sequence, None)
        if len(self._memtable) >= self.memtable_limit:
            self.flush()

    def get(self, key: str) -> Optional[str]:
        self._validate_key(key)
        entry = self._memtable.get(key)
        if entry is not None:
            return entry.value
        for run in self._runs:
            # Runs are sorted; binary search avoids scanning the entire file.
            lo, hi = 0, len(run)
            while lo < hi:
                mid = (lo + hi) // 2
                if run[mid][0] < key:
                    lo = mid + 1
                else:
                    hi = mid
            if lo < len(run) and run[lo][0] == key:
                return run[lo][1].value
        return None

    def flush(self) -> None:
        if self._memtable:
            self._runs.insert(0, sorted(self._memtable.items()))
            self._memtable.clear()

    def compact(self) -> None:
        """Merge all runs, retaining the newest version of each key."""
        newest: dict[str, Entry] = {}
        for run in self._runs:
            for key, entry in run:
                if key not in newest or entry.sequence > newest[key].sequence:
                    newest[key] = entry
        self._runs = [[(k, v) for k, v in sorted(newest.items())]] if newest else []

    def scan(self, prefix: str = "") -> list[tuple[str, str]]:
        """Return visible key/value pairs in lexical order."""
        if not isinstance(prefix, str):
            raise TypeError("prefix must be a string")
        keys = set(self._memtable)
        for run in self._runs:
            keys.update(key for key, _ in run)
        result = []
        for key in sorted(k for k in keys if k.startswith(prefix)):
            value = self.get(key)
            if value is not None:
                result.append((key, value))
        return result

    def range_scan(self, start: str, end: str) -> list[tuple[str, str]]:
        """Return visible key/value pairs in the half-open interval [start, end)."""
        self._validate_key(start)
        self._validate_key(end)
        if start > end:
            raise ValueError("start must not be greater than end")
        keys = set(self._memtable)
        for run in self._runs:
            keys.update(key for key, _ in run)
        return [(key, value) for key in sorted(keys) if start <= key < end
                if (value := self.get(key)) is not None]

    @staticmethod
    def _validate_key(key: str) -> None:
        if not isinstance(key, str):
            raise TypeError("key must be a string")

    @property
    def run_count(self) -> int:
        return len(self._runs)
