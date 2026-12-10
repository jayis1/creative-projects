"""Dependency-free 2-D acoustic wave propagation on a staggered grid."""
from dataclasses import dataclass
import math

def point_source(x, y, *, amplitude=1.0, frequency=1.0, delay=0.0):
    """Create a Ricker-wavelet source callback at grid coordinate ``(x, y)``."""
    if type(x) is not int or type(y) is not int or x < 0 or y < 0:
        raise ValueError("source coordinates must be nonnegative integers")
    values = (amplitude, frequency, delay)
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in values):
        raise ValueError("amplitude, frequency, and delay must be finite numbers")
    if frequency <= 0:
        raise ValueError("frequency must be positive")

    def source(row, column, time):
        if (column, row) != (x, y):
            return 0.0
        return amplitude * ricker(time - delay, frequency)

    return source


def ricker(time, frequency):
    """Unit-peak Ricker wavelet centered at time zero."""
    if isinstance(time, bool) or isinstance(frequency, bool) or not isinstance(time, (int, float)) or not isinstance(frequency, (int, float)) or not math.isfinite(time) or not math.isfinite(frequency) or frequency <= 0:
        raise ValueError("time must be finite and frequency finite and positive")
    a = math.pi * frequency * time
    if abs(a) > 27:  # Prevent overflow in the squared Gaussian tail.
        return 0.0
    q = a*a
    return (1.0 - 2.0*q) * math.exp(-q)


@dataclass(frozen=True)
class Grid:
    nx: int
    ny: int
    dx: float
    dy: float
    dt: float
    speed: float

    def validate(self):
        if any(type(n) is not int or n < 3 for n in (self.nx, self.ny)):
            raise ValueError("nx and ny must be integers >= 3")
        numeric = (self.dx, self.dy, self.dt, self.speed)
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0 for v in numeric):
            raise ValueError("spacing, timestep, and speed must be finite positive numbers")
        if self.speed * self.dt * math.sqrt(self.dx**-2 + self.dy**-2) > 1:
            raise ValueError("timestep violates the 2-D CFL stability limit")

class Acoustic2D:
    """First-order pressure/particle-velocity solver with sponge boundaries."""
    def __init__(self, grid, sponge=12, damping=0.02):
        grid.validate()
        if type(sponge) is not int or sponge < 0 or sponge * 2 >= min(grid.nx, grid.ny):
            raise ValueError("sponge must be a nonnegative integer smaller than half the grid")
        if isinstance(damping, bool) or not isinstance(damping, (int, float)) or not math.isfinite(damping) or damping < 0:
            raise ValueError("damping must be a finite nonnegative number")
        self.g, self.sponge, self.damping = grid, sponge, damping
        self.p = [[0.0]*grid.nx for _ in range(grid.ny)]
        self.vx = [[0.0]*(grid.nx+1) for _ in range(grid.ny)]
        self.vy = [[0.0]*grid.nx for _ in range(grid.ny+1)]
        self.steps = 0

    def _damp(self, x, y):
        g, s = self.g, self.sponge
        if not s: return 1.0
        depth = max(0, s-min(x, g.nx-1-x, y, g.ny-1-y)) / s
        return math.exp(-self.damping * depth * depth)

    def step(self, source=None):
        g, p = self.g, self.p
        # Update face-centered velocity from pressure gradients.
        for y in range(g.ny):
            for x in range(1, g.nx):
                self.vx[y][x] -= g.dt/g.dx * (p[y][x]-p[y][x-1])
        for y in range(1, g.ny):
            for x in range(g.nx):
                self.vy[y][x] -= g.dt/g.dy * (p[y][x]-p[y-1][x])
        nxt = [[0.0]*g.nx for _ in range(g.ny)]
        for y in range(1, g.ny-1):
            for x in range(1, g.nx-1):
                div = (self.vx[y][x+1]-self.vx[y][x])/g.dx + (self.vy[y+1][x]-self.vy[y][x])/g.dy
                value = p[y][x] - g.speed*g.speed*g.dt*div
                if source is not None:
                    value += source(y, x, self.steps*g.dt)
                nxt[y][x] = value*self._damp(x, y)
        self.p = nxt
        self.steps += 1
        return self.p

    def run(self, steps, source=None, receivers=()):
        """Advance a bounded number of steps and return receiver pressure traces."""
        if type(steps) is not int or steps < 0:
            raise ValueError("steps must be a nonnegative integer")
        points = tuple(receivers)
        for point in points:
            if not isinstance(point, (tuple, list)) or len(point) != 2:
                raise ValueError("receivers must be (x, y) pairs")
            self.sample(point[0], point[1])
        traces = {tuple(point): [] for point in points}
        for _ in range(steps):
            self.step(source)
            for point, values in traces.items():
                values.append(self.sample(*point))
        return traces

    def sample(self, x, y):
        if type(x) is not int or type(y) is not int or not (0 <= x < self.g.nx and 0 <= y < self.g.ny):
            raise ValueError("sample coordinates outside grid")
        return self.p[y][x]

    def energy(self):
        return sum(v*v for row in self.p for v in row)
