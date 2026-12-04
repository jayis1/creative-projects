# Optics Raylab

A dependency-free 2D geometric-optics tracer for piecewise homogeneous media. Trace a ray through oriented finite line interfaces; the simulator selects the nearest forward intersection and applies Snell's law, including total internal reflection.

## How it works

Each `Segment(a, b, n_left, n_right)` partitions the plane: the medium on the directed segment's left has `n_left`, and the right side has `n_right`. Rays use normalized vectors, finite segment intersection, and the vector Snell equation. Crossings at endpoints and parallel lines are ignored to avoid ambiguous corner physics. The bounded tracer returns the sequence of encountered points and stops when no surface remains, the bounce count is reached, or the distance budget is exhausted. This is a geometric model: it does not calculate wave interference, polarization, or Fresnel intensity.

The public `refract(direction, normal, n_from, n_to)` helper returns a normalized outgoing direction and a boolean indicating total internal reflection; it validates the opposing normal and refractive indices. `propagate` uses this same routine for each surface interaction. `trace_bundle(origin, directions, interfaces, ...)` traces a sequence of directions through one shared scene and returns paths in input order. It consumes iterators once and validates every direction before tracing; rays remain independent and have no modeled intensity or interaction.
## Usage

From this directory:

```python
from optics import Segment, propagate
interface = Segment((5, -2), (5, 2), 1.0, 1.5)
path = propagate((0, 0), (1, 0), [interface], max_bounces=4)
print(path)
```

Run the included tests with `python3 -m unittest -v` and a smoke example with `python3 optics.py`.

Invalid/non-finite coordinates, nonpositive refractive indices, zero directions, and invalid limits raise `ValueError`. Inputs are offline and deterministic.

## Known Issues (Resolved)

- Boolean `max_bounces` values were accepted because Python treats `bool` as an `int`; the bound now rejects booleans. Regression coverage verifies `True` raises `ValueError`.