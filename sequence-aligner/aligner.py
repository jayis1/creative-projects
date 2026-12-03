"""Dependency-free global and local pairwise sequence alignment."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Alignment:
    score: int
    first: str
    second: str
    start: tuple[int, int]
    end: tuple[int, int]


def align(first: str, second: str, *, match: int = 2, mismatch: int = -1,
          gap: int = -2, mode: str = "global", max_cells: int = 4_000_000) -> Alignment:
    """Align two strings using linear-gap Needleman-Wunsch or Smith-Waterman.

    Ties are resolved deterministically in diagonal, deletion, insertion order.
    Resource usage is O(len(first)*len(second)); max_cells bounds the DP matrix.
    """
    if not isinstance(first, str) or not isinstance(second, str):
        raise TypeError("sequences must be strings")
    if mode not in {"global", "local"}:
        raise ValueError("mode must be 'global' or 'local'")
    if any(type(x) is not int for x in (match, mismatch, gap, max_cells)):
        raise TypeError("scores and max_cells must be integers")
    if max_cells < 1:
        raise ValueError("max_cells must be positive")
    rows, cols = len(first) + 1, len(second) + 1
    if rows * cols > max_cells:
        raise ValueError(f"alignment requires {rows * cols} cells; limit is {max_cells}")
    scores = [[0] * cols for _ in range(rows)]
    trace = [[0] * cols for _ in range(rows)]  # 1 diagonal, 2 up, 3 left
    if mode == "global":
        for i in range(1, rows):
            scores[i][0], trace[i][0] = i * gap, 2
        for j in range(1, cols):
            scores[0][j], trace[0][j] = j * gap, 3
    best = (0, 0, 0)
    for i in range(1, rows):
        for j in range(1, cols):
            vals = (scores[i-1][j-1] + (match if first[i-1] == second[j-1] else mismatch),
                    scores[i-1][j] + gap, scores[i][j-1] + gap)
            value = max(vals)
            if mode == "local" and value <= 0:
                scores[i][j] = 0
            else:
                scores[i][j], trace[i][j] = value, vals.index(value) + 1
            if mode == "local" and scores[i][j] > best[0]:
                best = (scores[i][j], i, j)
    i, j = (rows - 1, cols - 1) if mode == "global" else (best[1], best[2])
    end = (i, j)
    out_a, out_b = [], []
    while (i or j) and (mode != "local" or scores[i][j] > 0):
        step = trace[i][j]
        if step == 1:
            out_a.append(first[i-1]); out_b.append(second[j-1]); i -= 1; j -= 1
        elif step == 2:
            out_a.append(first[i-1]); out_b.append("-"); i -= 1
        elif step == 3:
            out_a.append("-"); out_b.append(second[j-1]); j -= 1
        else:
            break
    return Alignment(best[0] if mode == "local" else scores[-1][-1],
                     "".join(reversed(out_a)), "".join(reversed(out_b)), (i, j), end)
