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

## Command-line interface

A JSON input file contains four source points, four matching destination points, and any number of points to transform:

```json
{"source": [[0, 0], [1, 0], [1, 1], [0, 1]], "destination": [[2, 3], [4, 3], [5, 6], [1, 5]], "points": [[0, 0], [0.5, 0.5]]}
```

Run `python3 cli.py example.json` from this directory. The tool prints the fitted matrix and mapped coordinates as JSON. It reports malformed files and invalid correspondences through argparse errors. No input is evaluated as code, and paths are read as plain UTF-8 data.

## Known Issues (Resolved)

- `Homography.map` previously accepted NaN/infinite input coordinates and could return non-finite results. A regression test demonstrated NaN was silently propagated; mapping now rejects non-finite inputs and outputs.

## Limitations

The fit uses exactly four correspondences and is not a robust estimator for noisy point sets. Coordinates with extreme scale can be poorly conditioned; normalize input coordinates externally when needed.
