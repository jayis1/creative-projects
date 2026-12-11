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

Generate five cases deterministically:

```sh
python3 fuzzlab.py expr.grammar --start start --count 5 --seed 42
```

Use the library:

```python
from fuzzlab import load, minimize_failure
cases = [load("expr.grammar").generate("start", seed=i) for i in range(10)]
smallest = minimize_failure("prefixBADsuffix", lambda s: "BAD" in s)
```

Run tests with `python3 -m unittest -v`. CLI count is capped at 10,000, and generation defaults to depth 20 and output 10,000 characters. Alternatives use `|`; there is no quoting/escaping syntax. Shrinking operates on characters, not grammar structure, and a user predicate may be expensive or have side effects.
