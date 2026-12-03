# Homography Lab

A dependency-free projective-geometry toolkit that estimates a planar 3×3 homography from four point correspondences and maps coordinates between planes. The domain is planar projective calibration, distinct from the repository’s simulation, parsing, and optimization projects.

## How it works

A homography maps `(x,y)` to `(u,v)` through homogeneous coordinates, with the final matrix coefficient fixed to one. Four point pairs yield eight linear equations for eight unknowns. The solver uses Gaussian elimination with partial pivoting; singular or nearly singular systems are rejected rather than returning unstable coordinates.

## Usage

```python
from homography import Homography

transform = Homography.fit(
    [(0, 0), (1, 0), (1, 1), (0, 1)],
    [(2, 3), (4, 3), (5, 6), (1, 5)],
)
print(transform.map((0.5, 0.5)))
```

Run tests from this directory with `python3 -m unittest -v`. Python 3.10+; no third-party packages. Input is four ordered, corresponding finite 2D points.
