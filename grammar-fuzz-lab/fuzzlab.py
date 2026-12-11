#!/usr/bin/env python3
"""Bounded grammar-based input generation and delta debugging."""
from __future__ import annotations
import argparse
import random
import re
from dataclasses import dataclass
from typing import Callable, Mapping

TOKEN = re.compile(r"<([A-Za-z_][A-Za-z0-9_]*)>")

@dataclass(frozen=True)
class Grammar:
    rules: Mapping[str, tuple[str, ...]]
    def __post_init__(self):
        if not self.rules or any(not k or not v for k, v in self.rules.items()):
            raise ValueError("grammar and every rule must have alternatives")
        for alternatives in self.rules.values():
            for text in alternatives:
                for name in TOKEN.findall(text):
                    if name not in self.rules:
                        raise ValueError(f"undefined rule: {name}")

    def generate(self, start: str, *, seed: int = 0, max_depth: int = 20,
                 max_output: int = 10000) -> str:
        if start not in self.rules: raise ValueError(f"unknown start rule: {start}")
        if max_depth < 0 or max_output < 0: raise ValueError("limits must be non-negative")
        rng = random.Random(seed)
        def expand(rule: str, depth: int) -> str:
            alternatives = self.rules[rule]
            viable = [a for a in alternatives if depth < max_depth or not TOKEN.search(a)]
            if not viable: raise ValueError(f"cannot terminate rule {rule!r} within depth limit")
            choice = rng.choice(viable)
            result = TOKEN.sub(lambda m: expand(m.group(1), depth + 1), choice)
            if len(result) > max_output: raise ValueError("generated output exceeds limit")
            return result
        result = expand(start, 0)
        if len(result) > max_output: raise ValueError("generated output exceeds limit")
        return result

    def generate_many(self, start: str, count: int, *, seed: int = 0,
                      unique: bool = False, max_depth: int = 20,
                      max_output: int = 10000) -> list[str]:
        """Generate a reproducible batch; unique mode has a bounded retry budget."""
        if count < 0 or count > 10000:
            raise ValueError("count must be between 0 and 10000")
        rng = random.Random(seed)
        output, seen = [], set()
        attempts = 0
        limit = max(count * 20, count)
        while len(output) < count and attempts < limit:
            attempts += 1
            item = self.generate(start, seed=rng.getrandbits(64), max_depth=max_depth,
                                 max_output=max_output)
            if not unique or item not in seen:
                output.append(item)
                seen.add(item)
        if len(output) != count:
            raise ValueError(f"could only generate {len(output)} unique cases (requested {count})")
        return output

def minimize_failure(text: str, predicate: Callable[[str], bool]) -> str:
    """Return a 1-minimal character-deletion reduction preserving predicate."""
    if not predicate(text): raise ValueError("input does not satisfy failure predicate")
    current, granularity = text, 2
    while len(current) >= 2:
        size = (len(current) + granularity - 1) // granularity
        reduced = False
        for i in range(0, len(current), size):
            candidate = current[:i] + current[i + size:]
            if predicate(candidate):
                current, granularity = candidate, max(2, granularity - 1)
                reduced = True; break
        if not reduced:
            if granularity >= len(current): break
            granularity = min(len(current), granularity * 2)
    return current

def load(path: str) -> Grammar:
    # Compact text format: one `NAME = alt | alt` rule per line; '#' comments.
    rules = {}
    with open(path, encoding="utf-8") as source:
        for lineno, raw in enumerate(source, 1):
            line = raw.split('#', 1)[0].strip()
            if not line: continue
            if '=' not in line: raise ValueError(f"line {lineno}: expected NAME = alternatives")
            name, rhs = (part.strip() for part in line.split('=', 1))
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) or name in rules:
                raise ValueError(f"line {lineno}: invalid or duplicate rule")
            rules[name] = tuple(x.strip() for x in rhs.split('|') if x.strip())
    return Grammar(rules)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('grammar'); p.add_argument('--start', default='start')
    p.add_argument('--count', type=int, default=5); p.add_argument('--seed', type=int, default=0)
    p.add_argument('--max-depth', type=int, default=20); p.add_argument('--max-output', type=int, default=10000)
    args = p.parse_args(argv)
    if args.count < 0 or args.count > 10000: p.error('--count must be between 0 and 10000')
    try:
        grammar = load(args.grammar)
        for i in range(args.count): print(grammar.generate(args.start, seed=args.seed + i, max_depth=args.max_depth, max_output=args.max_output))
    except (OSError, ValueError) as exc: p.error(str(exc))
if __name__ == '__main__': main()
