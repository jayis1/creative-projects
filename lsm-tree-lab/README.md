# LSM Tree Lab

An executable, dependency-free log-structured merge-tree model. It combines a bounded-by-distinct-keys memtable with immutable sorted runs, newest-first reads, tombstones, prefix scans, and compaction.

## How it works

Writes receive a monotonically increasing sequence number. Once the memtable reaches its configured distinct-key limit, it is flushed as a lexically sorted immutable run. Reads check the memtable first, then binary-search runs from newest to oldest. Deletions are tombstones; compaction merges runs and retains each key's newest sequence. `range_scan(start, end)` returns visible keys in the half-open lexical interval `[start, end)`; reversed bounds raise `ValueError`. Prefix scanning remains available via `scan(prefix)`.

This is an in-memory educational model; it does not persist data or implement an on-disk SSTable format.

## Usage

```python
from lsm import LSMTree

db = LSMTree(memtable_limit=3)
db.put("user:7", "Ada")
db.put("user:8", "Lin")
db.delete("user:8")
print(db.get("user:7"))  # Ada
print(db.scan("user:"))  # [('user:7', 'Ada')]
db.compact()
```

Run the test suite from this directory:

```sh
python3 -m unittest -v
```

Python 3.10+; standard library only.

## Known Issues (Resolved)

No confirmed defects were found during the Phase 3 review. The audit read `lsm.py` and `test_lsm.py`, checked newest-write visibility across flushes, tombstones, compaction, lexical/prefix/range bounds, and invalid inputs, and reran the complete suite (6 tests). No bug was reproduced, so no speculative fix was added. This remains an in-memory model, not a durable storage engine.
