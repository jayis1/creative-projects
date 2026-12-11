# Portfolio Risk Lab

A dependency-free Monte Carlo portfolio risk analyzer. It simulates correlated asset returns with geometric Brownian motion, estimates empirical loss Value-at-Risk (VaR) and Conditional VaR (CVaR), and gives reproducible results from a seed.

## How it works

The correlation matrix is factored by Cholesky decomposition. Each path draws standard normals, correlates them, then evolves each asset under a single-horizon GBM model. Portfolio return is the weighted sum of asset returns; unused weight is cash. The empirical lower-tail quantile estimates loss VaR and the average losses at or beyond that quantile estimate CVaR.

## Usage

Create `scenario.json`:

```json
{"weights":[0.6,0.4],"volatilities":[0.18,0.28],"correlation":[[1,0.35],[0.35,1]],"horizon_days":252,"paths":20000,"seed":42,"confidences":[0.95,0.99]}
```

Run `python3 main.py scenario.json` from this directory. The report includes the path count, mean/worst return, and separate VaR/CVaR estimates at every requested confidence. Optional `annual_drift` defaults to 0.0; optional `confidences` defaults to `[0.95, 0.99]`. Test with `python3 -m unittest -v`.

## Scenario validation

Scenario files must be JSON objects containing `weights`, `volatilities`, and `correlation`. Optional fields are `horizon_days`, `paths`, `seed`, `annual_drift`, and either `confidences` (a list, default `[0.95, 0.99]`) or legacy `confidence` (a single level); do not provide both. Misspelled/unknown fields are rejected instead of silently ignored. The seed must be an integer (booleans are not accepted). Invalid JSON, missing fields, and invalid simulation inputs produce a concise argparse error and a nonzero exit status.

## Known Issues (Resolved)

- Extreme but finite annualized volatility values could overflow the GBM exponential at long horizons. Added bounds (volatility and drift magnitudes at most 10) and a regression test confirming excessive volatility is rejected before simulation.
- Scenario inputs could silently ignore misspelled keys. The CLI now validates the top-level object and field names, and verifies seed type before simulation.

## Scope and limitations

This is an educational historical-free model, not investment advice. It assumes lognormal returns, constant volatility/correlation, and a single horizon; it omits jumps, changing regimes, transaction costs, and calibration to market data. Correlation must be positive definite. Per-asset annualized volatility is bounded to 0–10 (0–1000%) to prevent non-finite arithmetic at the model's maximum horizon.
