# acoustic-wavefd

A dependency-free 2-D acoustic pressure-wave simulator using a first-order staggered-grid finite-difference scheme.

## How it works

Pressure is cell-centered while horizontal and vertical particle velocities live on cell faces. Each timestep updates velocity from pressure gradients, then pressure from velocity divergence. A configurable exponential sponge attenuates outgoing waves near boundaries. The timestep is validated against the 2-D CFL stability bound.

## Usage

From this directory run `python3 -m unittest -v` to test the solver, or `python3 example_check.py` for a runnable receiver-trace demo. Library example:

```python
from solver import Acoustic2D, Grid, point_source
sim = Acoustic2D(Grid(nx=41, ny=41, dx=1.0, dy=1.0, dt=0.2, speed=1.0), sponge=5)
source = point_source(20, 20, amplitude=0.02, frequency=0.8, delay=1.0)
traces = sim.run(40, source, receivers=[(20, 20), (20, 25)])
print(traces[(20, 25)][-1], sim.energy())
```

`run(steps, source, receivers)` advances the simulation and returns a mapping from receiver `(x, y)` coordinates to pressure traces. `point_source(x, y, amplitude=1.0, frequency=1.0, delay=0.0)` creates a localized Ricker-wavelet callback; it validates coordinates and finite parameters. `ricker(time, frequency)` provides a finite unit-peak pulse centered at zero. Custom source callbacks receive `(row, column, time)` and return pressure increment. Grid dimensions must be at least 3; physical parameters must be finite and positive. The solver currently uses constant wave speed and fixed outer pressure boundaries. No external dependencies.

## Known Issues (Resolved)

- Boolean values were accepted as numeric time/grid/damping parameters because Python treats `bool` as an integer. Reproduced with `ricker(True, 1)` before the fix; physical numeric inputs now reject booleans and non-numeric types.
