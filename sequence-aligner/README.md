# Sequence Aligner

A dependency-free pairwise DNA/protein string aligner implementing global Needleman–Wunsch and local Smith–Waterman dynamic programming with linear gap penalties. It can be used as a Python library or FASTA command-line tool.

## How it works

A score matrix is filled from substitution scores and gap penalties, while a traceback matrix records a deterministic best predecessor (diagonal, up, left tie order). Global mode penalizes leading/trailing gaps; local mode resets negative paths to zero and traces back from the highest-scoring cell. Runtime and memory are O(n*m), limited by a configurable cell budget.

## Usage

Library:

```python
from aligner import align
result = align("GATTACA", "GCATGCU")
print(result.score, result.first, result.second)
local = align("XXACGTYY", "ZZACGTWW", mode="local")
print(local.score, local.first, local.second)  # 8, ACGT, ACGT
```

CLI on a FASTA file containing exactly two records:

```text
>query
GATTACA
>reference
GCATGCU
```

Run `python3 aligner.py sample.fa --mode local` (and optionally `--match`, `--mismatch`, `--gap` where gap must be non-positive, and `--max-cells`). Run checks with `python3 -m unittest -v`. No third-party dependencies.

## Known Issues (Resolved)

- Positive gap scores could reward arbitrarily extending gaps and violate the intended penalty model. Reproduced with `align("A", "T", gap=1)`; alignment now rejects positive gap scores, covered by a regression test.

## Scope and limitations

This version uses a single linear gap cost (not affine gaps) and aligns strings as Python characters. FASTA input requires exactly two records; sequence whitespace is ignored. The cell budget prevents accidental oversized allocation, but this educational implementation is not a high-throughput database search tool.
