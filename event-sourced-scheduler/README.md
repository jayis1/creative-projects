# Event-Sourced Scheduler

A deterministic, standard-library discrete-event simulation kernel for modeling workflows, queues, and asynchronous protocols. Events have integer timestamps and stable sequence numbers; handlers may emit follow-up events. The append-only in-memory log makes runs auditable and repeatable.

## How it works

A min-heap orders events by `(time, sequence)`, so simultaneous events are processed in insertion order. Register one handler per event kind, schedule initial events, then call `run`. A handler returns `(delay, kind, payload)` triples for future events. `run(until=...)` uses an inclusive time boundary, while `max_events` bounds work (including zero-time feedback loops). No dependencies or network access are required.

## Usage

From this directory:

```sh
python3 scheduler.py
python3 -m unittest -v
```

Library example:

```python
from scheduler import Scheduler

sim = Scheduler()
sim.on("arrive", lambda event: [(3, "depart", event.payload)])
sim.on("depart", lambda event: None)
sim.schedule(10, "arrive", "customer-7")
print(sim.run(until=12))  # arrival at 10 and departure at 13 remains pending
print(sim.pending)
```

Times must be integer ticks; delays must be nonnegative integers. Event kinds must be registered before scheduling, and payloads must be strings. `schedule_many(iterable)` validates a batch before changing the queue, so malformed batches cannot partially schedule work; accepted events receive consecutive stable sequence numbers. `log` contains processed events, `now` is simulation time, and `pending` returns a sorted immutable snapshot. The simulation is single-process and keeps its log and pending queue in memory; persistence, cancellation, and parallel event handlers are intentionally out of scope.

## Known Issues (Resolved)

- `schedule` previously accepted non-string payloads, allowing malformed events to enter the queue. A regression test reproduced the missing `TypeError`; scheduling now rejects these inputs before allocating a sequence number or changing the queue.

## Tests

`python3 -m unittest -v` covers deterministic ordering, inclusive time limits, invalid input, bounded self-scheduling, atomic batch scheduling, and the executable demo.
