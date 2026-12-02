# Delta Debugger

A dependency-free input minimizer for shrinking failing test cases. The classic `ddmin` algorithm repeatedly removes chunks while a predicate remains true, yielding a 1-minimal subsequence: no single remaining element can be removed as an entire candidate chunk under the final partitioning. Inputs retain original order.

## How it works

The reducer begins with two partitions, tries each complement, then increases granularity when no reduction succeeds. Successful reductions reduce granularity to search more precisely. Predicate calls are counted. The Python API also accepts `max_tests=N` to cap predicate executions; exhaustion raises `RuntimeError` rather than returning an unverified partial reduction. The bound includes the initial predicate check and must be a positive integer.

## Usage

```python
from main import ddmin

result = ddmin(["setup", "noise", "trigger", "noise"], lambda xs: "trigger" in xs)
print(result.items)  # ['trigger']
print(result.tests, result.removed)
```

A small JSON CLI supports declarative predicates without executing user code:

```sh
printf '[1,2,7,3,4]' > /tmp/case.json
python3 main.py /tmp/case.json --predicate '{"contains":7}'
python3 -m unittest -v
```

Allowed CLI predicates are `{"contains": value}` and `{"min_length": nonnegative_integer}`. The JSON input must be an array. Files are read-only; the program prints JSON to stdout.

## Known Issues (Resolved)

- The reducer skipped empty complements, so it could not produce the smallest valid result when the empty input still satisfied the predicate. A reproducer with `[1]` and `len(xs) <= 1` failed before the fix; ddmin now tests empty candidates, with regression coverage.

## Limits

The CLI intentionally does not import/run arbitrary test commands. Wire the Python API to a carefully controlled predicate in your own test harness. A predicate may be expensive or have side effects; bound it externally if needed. The predicate must be deterministic and should behave consistently as items are removed; the algorithm is not guaranteed to find a globally smallest input. Empty reductions are permitted when the predicate still passes.
