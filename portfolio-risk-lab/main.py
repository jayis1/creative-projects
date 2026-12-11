"""Command-line interface for portfolio-risk-lab."""
import argparse
import json
from pathlib import Path

from engine import risk_report, simulate


def run_scenario(data: object) -> dict:
    """Validate a decoded scenario and return its risk report."""
    if not isinstance(data, dict):
        raise ValueError("scenario JSON must contain an object")
    allowed = {"weights", "volatilities", "correlation", "horizon_days", "paths",
               "seed", "annual_drift", "confidences", "confidence"}
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"unknown scenario field(s): {', '.join(sorted(unknown))}")
    required = {"weights", "volatilities", "correlation"}
    missing = required - set(data)
    if missing:
        raise ValueError(f"missing required scenario field(s): {', '.join(sorted(missing))}")
    seed = data.get("seed", 1)
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    if "confidence" in data and "confidences" in data:
        raise ValueError("use either confidence or confidences, not both")
    confidences = data.get("confidences")
    if "confidence" in data:
        confidences = [data["confidence"]]
    if confidences is not None and (not isinstance(confidences, list) or
                                    any(type(level) not in (int, float) for level in confidences)):
        raise ValueError("confidences must be a list of numbers")
    returns = simulate(data["weights"], data["volatilities"], data["correlation"],
                       horizon_days=data.get("horizon_days", 252),
                       paths=data.get("paths", 10000), seed=seed,
                       annual_drift=data.get("annual_drift", 0.0))
    return risk_report(returns, confidences)


def main() -> None:
    parser = argparse.ArgumentParser(description="Monte Carlo portfolio VaR/CVaR")
    parser.add_argument("scenario", type=Path, help="JSON scenario file")
    args = parser.parse_args()
    try:
        data = json.loads(args.scenario.read_text(encoding="utf-8"))
        print(json.dumps(run_scenario(data), indent=2))
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
