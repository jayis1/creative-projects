"""Command-line interface for portfolio-risk-lab."""
import argparse
import json
from pathlib import Path

from engine import risk_metrics, simulate


def main() -> None:
    parser = argparse.ArgumentParser(description="Monte Carlo portfolio VaR/CVaR")
    parser.add_argument("scenario", type=Path, help="JSON scenario file")
    args = parser.parse_args()
    try:
        data = json.loads(args.scenario.read_text(encoding="utf-8"))
        returns = simulate(data["weights"], data["volatilities"], data["correlation"],
                           horizon_days=data.get("horizon_days", 252),
                           paths=data.get("paths", 10000), seed=data.get("seed", 1),
                           annual_drift=data.get("annual_drift", 0.0))
        print(json.dumps(risk_metrics(returns, data.get("confidence", 0.95)), indent=2))
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
