# Sequence Aligner

A dependency-free pairwise DNA/protein string aligner implementing global Needleman–Wunsch and local Smith–Waterman dynamic programming with linear gap penalties. Useful for inspecting homologous regions and teaching alignment algorithms.

## How it works

A score matrix is filled from substitution scores and gap penalties, while a traceback matrix records a deterministic best predecessor (diagonal, up, left tie order). Global mode penalizes leading/trailing gaps; local mode resets negative paths to zero and traces back from the highest-scoring cell. Runtime and memory are O(n*m), limited by a configurable cell budget.

## Usage

From this directory:

```python
from aligner import align
result = align("GATTACA", "GCATGCU")
print(result.score, result.first, result.second)
local = align("XXACGTYY", "ZZACGTWW", mode="local")
print(local.score, local.first, local.second)  # 8, ACGT, ACGT
```

Run checks with `python3 -m unittest -v`. No third-party dependencies. Scores can be customized with `match`, `mismatch`, and `gap`; `max_cells` prevents accidental oversized allocations.

## Scope

This version uses a single linear gap cost (not affine gaps) and aligns strings as Python characters. It is not a biological database search tool.
