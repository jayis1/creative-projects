"""Command-line interface for fitting and applying a planar homography."""
import argparse
import json
from pathlib import Path

from homography import Homography


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON file with source, destination, and points arrays")
    parser.add_argument("--indent", type=int, default=2, help="JSON output indentation (0 for compact)")
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        transform = Homography.fit(data["source"], data["destination"])
        mapped = [transform.map(point) for point in data["points"]]
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"matrix": transform.matrix, "mapped": mapped}, indent=args.indent or None))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
