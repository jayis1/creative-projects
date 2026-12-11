# Grammar Fuzz Lab

A dependency-free Python toolkit for generating reproducible, bounded test inputs from context-free grammars and shrinking failing strings with delta debugging.

## How it works

Grammar rules map names to alternatives. `<name>` expands another rule; terminals are literal text. Generation chooses alternatives using a seeded PRNG and enforces depth and output limits. `minimize_failure` repeatedly removes chunks while a caller-supplied predicate remains true, yielding a 1-minimal character-deletion result.

## Usage

Create `expr.grammar`:

```text
start = <expr>
expr = (<expr>+<digit>) | <digit>
digit = 0 | 1 | 2 | 3
```

Generate five cases deterministically (optionally require unique outputs):

```sh
python3 fuzzlab.py expr.grammar --start start --count 5 --seed 42
```

Python callers can request a unique batch with a bounded retry budget:

```python
from fuzzlab import load, minimize_failure
grammar = load("expr.grammar")
cases = grammar.generate_many("start", 10, seed=7, unique=True)
smallest = minimize_failure("prefixBADsuffix", lambda s: "BAD" in s)
```
Run tests with `python3 -m unittest -v`. `generate_many` supports reproducible batches, optional uniqueness, and a bounded retry budget; it rejects requests over 10,000. Alternatives use `|`; there is no quoting/escaping syntax. Shrinking operates on characters, not grammar structure, and a user predicate may be expensive or have side effects.

## Known Issues (Resolved)

- The Phase 3 source review and edge-case regression pass found no reproducible implementation defects to fix. Tests now explicitly cover terminal expansion at the depth boundary, empty grammars, and minimizer rejection of non-failing input. The behaviors were already correct; no bug fixes are claimed.
