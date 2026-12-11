"""Deterministic Monte Carlo portfolio risk estimates using correlated GBM."""
from __future__ import annotations
import math
import random


def cholesky(matrix: list[list[float]]) -> list[list[float]]:
    """Return lower-triangular L such that matrix ~= L L^T."""
    n = len(matrix)
    if n == 0 or any(len(row) != n for row in matrix):
        raise ValueError("correlation matrix must be non-empty and square")
    if any(not math.isfinite(x) for row in matrix for x in row):
        raise ValueError("correlation values must be finite")
    if any(abs(matrix[i][j] - matrix[j][i]) > 1e-10 for i in range(n) for j in range(n)):
        raise ValueError("correlation matrix must be symmetric")
    out = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            value = matrix[i][j] - sum(out[i][k] * out[j][k] for k in range(j))
            if i == j:
                if value <= 0:
                    raise ValueError("correlation matrix must be positive definite")
                out[i][j] = math.sqrt(value)
            else:
                out[i][j] = value / out[j][j]
    return out


def simulate(weights: list[float], volatilities: list[float], correlation: list[list[float]],
             *, horizon_days: int = 252, paths: int = 10000, seed: int = 1,
             annual_drift: float = 0.0) -> list[float]:
    """Sample portfolio returns; weights need not sum to one (cash is implicit)."""
    n = len(weights)
    if n == 0 or len(volatilities) != n or len(correlation) != n:
        raise ValueError("weights, volatilities, and correlation dimensions must agree")
    if any(not math.isfinite(x) for x in weights + volatilities) or not math.isfinite(annual_drift):
        raise ValueError("inputs must be finite")
    if abs(annual_drift) > 10:
        raise ValueError("annual_drift magnitude must not exceed 10")
    if any(v < 0 for v in volatilities) or max(volatilities, default=0) > 10 or sum(abs(w) for w in weights) > 100:
        raise ValueError("volatility must be between 0 and 10; gross exposure at most 100")
    if type(paths) is not int or not 1 <= paths <= 1_000_000:
        raise ValueError("paths must be an integer from 1 to 1000000")
    if type(horizon_days) is not int or not 1 <= horizon_days <= 36500:
        raise ValueError("horizon_days must be an integer from 1 to 36500")
    lower = cholesky(correlation)
    if any(abs(correlation[i][i] - 1.0) > 1e-10 for i in range(n)):
        raise ValueError("correlation diagonal must equal 1")
    rng = random.Random(seed)
    year_fraction = horizon_days / 252
    results = []
    for _ in range(paths):
        z = [rng.gauss(0, 1) for _ in range(n)]
        correlated = [sum(lower[i][j] * z[j] for j in range(i + 1)) for i in range(n)]
        results.append(sum(w * (math.exp((annual_drift - 0.5 * vol * vol) * year_fraction
                           + vol * math.sqrt(year_fraction) * shock) - 1)
                           for w, vol, shock in zip(weights, volatilities, correlated)))
    return results


def risk_metrics(returns: list[float], confidence: float = 0.95) -> dict[str, float]:
    """Return empirical loss VaR/CVaR and return quantiles."""
    if not returns or any(not math.isfinite(x) for x in returns):
        raise ValueError("returns must be a non-empty list of finite values")
    if not math.isfinite(confidence) or not 0 < confidence < 1:
        raise ValueError("confidence must be between zero and one")
    ordered = sorted(returns)
    index = min(len(ordered) - 1, math.ceil((1 - confidence) * len(ordered)) - 1)
    tail = ordered[:index + 1]
    return {"var": -ordered[index], "cvar": -sum(tail) / len(tail),
            "mean_return": sum(ordered) / len(ordered), "worst_return": ordered[0]}


def risk_report(returns: list[float], confidences: list[float] | None = None) -> dict:
    """Summarize a sample and report tail risk at multiple confidence levels."""
    levels = confidences if confidences is not None else [0.95, 0.99]
    if not levels or len(set(levels)) != len(levels):
        raise ValueError("confidence levels must be non-empty and unique")
    metrics = [risk_metrics(returns, level) for level in levels]
    return {"paths": len(returns), "mean_return": metrics[0]["mean_return"],
            "worst_return": metrics[0]["worst_return"],
            "tail_risk": {str(level): {"var": item["var"], "cvar": item["cvar"]}
                          for level, item in zip(levels, metrics)}}
