"""Graph signal processing on small undirected weighted graphs (stdlib only)."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable, Sequence


@dataclass(frozen=True)
class Graph:
    """Undirected graph represented by a symmetric, non-negative adjacency matrix."""
    weights: tuple[tuple[float, ...], ...]

    @classmethod
    def from_edges(cls, node_count: int, edges: Iterable[tuple[int, int, float]]) -> "Graph":
        if isinstance(node_count, bool) or not isinstance(node_count, int) or node_count < 1:
            raise ValueError("node_count must be a positive integer")
        matrix = [[0.0] * node_count for _ in range(node_count)]
        for edge in edges:
            try:
                left, right, weight = edge
            except (TypeError, ValueError) as exc:
                raise ValueError("each edge must be (source, target, weight)") from exc
            if (isinstance(left, bool) or isinstance(right, bool) or
                    not isinstance(left, int) or not isinstance(right, int) or
                    not 0 <= left < node_count or not 0 <= right < node_count):
                raise ValueError("edge endpoint out of range")
            if left == right:
                raise ValueError("self-loops are not supported")
            if isinstance(weight, bool) or not isinstance(weight, (int, float)):
                raise ValueError("edge weight must be numeric")
            weight = float(weight)
            if not math.isfinite(weight) or weight <= 0:
                raise ValueError("edge weight must be finite and positive")
            matrix[left][right] += weight
            matrix[right][left] += weight
        return cls(tuple(tuple(row) for row in matrix))

    @property
    def size(self) -> int:
        return len(self.weights)


def _signal(graph: Graph, values: Sequence[float]) -> tuple[float, ...]:
    if len(values) != graph.size:
        raise ValueError(f"signal must have exactly {graph.size} values")
    result = tuple(float(value) for value in values)
    if not all(math.isfinite(value) for value in result):
        raise ValueError("signal values must be finite")
    return result


def laplacian_apply(graph: Graph, values: Sequence[float]) -> tuple[float, ...]:
    """Compute the unnormalized graph Laplacian Lx = (D - A)x."""
    x = _signal(graph, values)
    return tuple(sum(w * (x[i] - x[j]) for j, w in enumerate(row))
                 for i, row in enumerate(graph.weights))


def dirichlet_energy(graph: Graph, values: Sequence[float]) -> float:
    """Return x^T L x / 2, counting each undirected edge once."""
    x = _signal(graph, values)
    return sum(graph.weights[i][j] * (x[i] - x[j]) ** 2
               for i in range(graph.size) for j in range(i + 1, graph.size))


def smooth(graph: Graph, values: Sequence[float], strength: float = 0.25,
           steps: int = 1) -> tuple[float, ...]:
    """Apply stable Jacobi diffusion; each step uses the previous full signal."""
    x = _signal(graph, values)
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
        raise ValueError("steps must be a non-negative integer")
    if isinstance(strength, bool) or not isinstance(strength, (int, float)):
        raise ValueError("strength must be numeric")
    strength = float(strength)
    if not math.isfinite(strength) or not 0 <= strength <= 1:
        raise ValueError("strength must be finite and in [0, 1]")
    degrees = tuple(sum(row) for row in graph.weights)
    if any(strength * degree > 1 for degree in degrees):
        raise ValueError("unstable step: strength * maximum degree must not exceed 1")
    for _ in range(steps):
        lap = laplacian_apply(graph, x)
        x = tuple(value - strength * delta for value, delta in zip(x, lap))
    return x


def frequency_response(graph: Graph, values: Sequence[float]) -> float:
    """Return the Rayleigh quotient x^T L x / x^T x (zero for zero signal)."""
    x = _signal(graph, values)
    denominator = sum(value * value for value in x)
    if denominator == 0:
        return 0.0
    return sum(a * b for a, b in zip(x, laplacian_apply(graph, x))) / denominator
