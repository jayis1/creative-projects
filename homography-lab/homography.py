"""Projective geometry utilities for estimating and applying 2D homographies."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Sequence

Point = tuple[float, float]
Matrix = tuple[tuple[float, float, float], ...]


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Solve a dense linear system with partial pivoting."""
    n = len(b)
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: abs(a[row][col]))
        if abs(a[pivot][col]) < 1e-12:
            raise ValueError("correspondences are degenerate (singular system)")
        a[col], a[pivot] = a[pivot], a[col]
        b[col], b[pivot] = b[pivot], b[col]
        scale = a[col][col]
        a[col] = [v / scale for v in a[col]]
        b[col] /= scale
        for row in range(n):
            if row == col:
                continue
            factor = a[row][col]
            if factor:
                a[row] = [x - factor*y for x, y in zip(a[row], a[col])]
                b[row] -= factor*b[col]
    return b


@dataclass(frozen=True)
class Homography:
    """A normalized 3x3 projective transform (h[2][2] is one)."""
    matrix: Matrix

    @classmethod
    def fit(cls, source: Sequence[Point], destination: Sequence[Point]) -> "Homography":
        if len(source) != 4 or len(destination) != 4:
            raise ValueError("exactly four point correspondences are required")
        pts = [*source, *destination]
        if any(len(p) != 2 or not all(isfinite(float(v)) for v in p) for p in pts):
            raise ValueError("points must contain two finite coordinates")
        rows: list[list[float]] = []
        rhs: list[float] = []
        for (x,y),(u,v) in zip(source,destination):
            x,y,u,v = map(float,(x,y,u,v))
            rows += [[x,y,1,0,0,0,-u*x,-u*y], [0,0,0,x,y,1,-v*x,-v*y]]
            rhs += [u,v]
        h = _solve(rows, rhs)
        return cls(((h[0],h[1],h[2]),(h[3],h[4],h[5]),(h[6],h[7],1.0)))

    def map(self, point: Point) -> Point:
        x,y = map(float, point)
        if not isfinite(x) or not isfinite(y):
            raise ValueError("point coordinates must be finite")
        m = self.matrix
        w = m[2][0]*x + m[2][1]*y + m[2][2]
        if abs(w) < 1e-12:
            raise ValueError("point maps to infinity")
        result = ((m[0][0]*x + m[0][1]*y + m[0][2])/w,
                  (m[1][0]*x + m[1][1]*y + m[1][2])/w)
        if not all(isfinite(value) for value in result):
            raise ValueError("mapped coordinates are not finite")
        return result
