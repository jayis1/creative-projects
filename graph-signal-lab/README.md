# Graph Signal Lab

A dependency-free Python toolkit for processing numeric signals on undirected weighted graphs. It implements the combinatorial graph Laplacian, Dirichlet smoothness energy, explicit diffusion smoothing, and a Rayleigh-quotient frequency indicator.

## How it works

A graph is stored as a symmetric adjacency matrix. For signal `x`, the Laplacian is `(Lx)[i] = sum_j w[i,j] * (x[i] - x[j])`. This compares each node with its neighbors: constant signals lie in the Laplacian's nullspace, and edges crossing large value differences contribute more Dirichlet energy.

Diffusion uses Jacobi updates `x_next = x - strength * Lx`, where all values for a step are computed from the same previous signal. The implementation rejects a step if `strength * max_degree > 1`, a conservative stability bound for nonnegative weighted graphs. Parallel edges add their weights; self-loops are rejected.

## Usage

Requires Python 3.10+ and no third-party packages. From this directory:

```python
from signal_lab import Graph, dirichlet_energy, laplacian_apply, smooth

graph = Graph.from_edges(3, [(0, 1, 1.0), (1, 2, 1.0)])
values = (1.0, 0.0, -1.0)
print(laplacian_apply(graph, values))   # (1.0, 0.0, -1.0)
print(dirichlet_energy(graph, values)) # 2.0
print(smooth(graph, values, strength=0.25, steps=4))
```

`frequency_response(graph, values)` returns `x^T L x / x^T x` (zero for a zero signal). `steps=0` returns the validated input unchanged. The graph and signal must be finite; graph edge weights must be positive finite numbers, and signals must match the graph size. This in-memory dense-matrix implementation is intended for small graphs, not sparse massive networks.

## Tests

```sh
python3 -m unittest discover -s tests -v
```
