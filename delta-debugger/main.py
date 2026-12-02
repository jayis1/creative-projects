#!/usr/bin/env python3
"""Minimize sequences while preserving a user-supplied failure predicate."""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from typing import Callable, Sequence, TypeVar

T = TypeVar("T")


@dataclass
class Result:
    items: list
    tests: int
    removed: int


def ddmin(items: Sequence[T], predicate: Callable[[list[T]], bool], *, max_tests: int | None = None) -> Result:
    """Return a 1-minimal subsequence satisfying predicate.

    ``max_tests`` bounds costly or user-controlled predicate calls. If the
    budget expires, ``RuntimeError`` is raised rather than returning a partial
    result that could be mistaken for minimal.
    """
    if max_tests is not None and (type(max_tests) is not int or max_tests < 1):
        raise ValueError("max_tests must be a positive integer")
    current = list(items)
    tests = 0

    def check(candidate: list[T]) -> bool:
        nonlocal tests
        if max_tests is not None and tests >= max_tests:
            raise RuntimeError("predicate test budget exhausted")
        tests += 1
        return bool(predicate(candidate))

    if not check(current):
        raise ValueError("initial input does not satisfy predicate")
    granularity = 2
    while len(current) >= 1:
        chunk_size = (len(current) + granularity - 1) // granularity
        reduced = False
        for start in range(0, len(current), chunk_size):
            candidate = current[:start] + current[start + chunk_size:]
            if candidate and check(candidate):
                current = candidate
                granularity = max(granularity - 1, 2)
                reduced = True
                break
        if reduced:
            continue
        if granularity >= len(current):
            break
        granularity = min(len(current), granularity * 2)
    return Result(current, tests, len(items) - len(current))


def json_predicate(spec: dict) -> Callable[[list], bool]:
    """Build a safe declarative predicate: length threshold or contains value."""
    if not isinstance(spec, dict):
        raise ValueError("predicate must be a JSON object")
    if set(spec) == {"min_length"} and type(spec["min_length"]) is int and spec["min_length"] >= 0:
        return lambda xs: len(xs) >= spec["min_length"]
    if set(spec) == {"contains"}:
        value = spec["contains"]
        return lambda xs: value in xs
    raise ValueError("predicate must be exactly {'min_length': nonnegative integer} or {'contains': value}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON file containing an array")
    parser.add_argument("--predicate", required=True, help="JSON object, e.g. '{\"contains\": 7}'")
    args = parser.parse_args(argv)
    try:
        with open(args.input, encoding="utf-8") as stream:
            items = json.load(stream)
        spec = json.loads(args.predicate)
        if not isinstance(items, list):
            raise ValueError("input JSON must be an array")
        result = ddmin(items, json_predicate(spec))
        print(json.dumps({"items": result.items, "tests": result.tests, "removed": result.removed}, ensure_ascii=False))
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
