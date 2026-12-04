# Streaming Quantiles

A dependency-free streaming quantile sketch for approximate median and percentile queries over large numeric streams. It keeps at most a configured number of weighted centroids instead of retaining every observation.

## How it works

Each value enters a sorted centroid list. When capacity is exceeded, the adjacent pair with the smallest combined weight is replaced by its weighted mean. For uncompressed observations, `quantile(q)` selects the nearest rank, rounding `q * (n - 1)` to the nearest index; compressed summaries return the centroid covering that rank. The sketch is an approximation, not a statistical guarantee like GK or t-digest. Its error can grow for adversarial distributions, so validate against workload-specific tolerances.

## Known Issues (Resolved)

- Fixed nearest-rank selection for upper quantiles: q=0.75 over four uncompressed values previously advanced to the maximum; regression coverage now verifies the correct rank.
- Remaining limitation: the greedy adjacent-centroid compressor has no formal rank-error bound and can perform poorly on skewed/adversarial data.

## Usage

```python
from quantiles import QuantileSketch
s = QuantileSketch(capacity=64)
for latency in (10, 12, 14, 100, 18):
    s.add(latency)
print(s.quantile(0.5))
```

The sketch also supports `add_many(iterable)` and `merge(other)` for batching and combining summaries. Merging replays the source's weighted centroid values through the target compressor, so memory stays bounded by the target capacity (the source is not mutated).

Run the built-in tests from this directory with `python3 -m unittest -v`.
