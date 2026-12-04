"""Mergeable, deterministic streaming quantile summaries using bounded centroids."""
from __future__ import annotations

from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Centroid:
    mean: float
    weight: int

class QuantileSketch:
    """Approximate quantiles with a fixed maximum centroid count.

    Compression repeatedly merges the adjacent pair with the smallest combined
    weight; ties resolve from the left, making results deterministic.
    """
    def __init__(self, capacity: int = 128):
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 2:
            raise ValueError("capacity must be an integer >= 2")
        self.capacity = capacity
        self._centroids: list[Centroid] = []
        self.count = 0

    @property
    def centroids(self) -> tuple[Centroid, ...]:
        return tuple(self._centroids)

    def add(self, value: float) -> None:
        value = float(value)
        if not math.isfinite(value):
            raise ValueError("observations must be finite")
        lo, hi = 0, len(self._centroids)
        while lo < hi:
            mid = (lo + hi) // 2
            if self._centroids[mid].mean < value: lo = mid + 1
            else: hi = mid
        self._centroids.insert(lo, Centroid(value, 1))
        self.count += 1
        if len(self._centroids) > self.capacity:
            self._compress_once()

    def _compress_once(self) -> None:
        i = min(range(len(self._centroids)-1), key=lambda j: self._centroids[j].weight + self._centroids[j+1].weight)
        a, b = self._centroids[i:i+2]
        merged = Centroid((a.mean*a.weight + b.mean*b.weight)/(a.weight+b.weight), a.weight+b.weight)
        self._centroids[i:i+2] = [merged]

    def quantile(self, q: float) -> float:
        if not math.isfinite(q) or not 0 <= q <= 1:
            raise ValueError("q must be finite and in [0, 1]")
        if not self.count:
            raise ValueError("quantile of empty sketch")
        target = q * (self.count - 1)
        cumulative = 0
        for c in self._centroids:
            midpoint = cumulative + (c.weight - 1) / 2
            if target <= midpoint:
                return c.mean
            cumulative += c.weight
        return self._centroids[-1].mean

    def add_many(self, values) -> None:
        """Consume an iterable of observations using the same validation as add."""
        for value in values:
            self.add(value)

    def merge(self, other: "QuantileSketch") -> None:
        if not isinstance(other, QuantileSketch):
            raise TypeError("other must be a QuantileSketch")
        if other is self:
            other = QuantileSketch.from_centroids(self.capacity, other._centroids)
        for c in other._centroids:
            for _ in range(c.weight):
                self.add(c.mean)

    @classmethod
    def from_centroids(cls, capacity: int, centroids) -> "QuantileSketch":
        result = cls(capacity)
        for c in centroids:
            result._centroids.append(Centroid(float(c.mean), int(c.weight)))
            result.count += int(c.weight)
        return result
