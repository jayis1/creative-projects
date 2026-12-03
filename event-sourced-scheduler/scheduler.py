"""Deterministic event-sourced discrete-event scheduler (stdlib only)."""
from __future__ import annotations

from dataclasses import dataclass
import heapq
from typing import Callable, Iterable


@dataclass(frozen=True, order=True)
class Event:
    time: int
    sequence: int
    kind: str
    payload: str = ""


class Scheduler:
    """Schedule timestamped events; equal-time events run in insertion order."""

    def __init__(self) -> None:
        self._queue: list[Event] = []
        self._sequence = 0
        self._handlers: dict[str, Callable[[Event], Iterable[tuple[int, str, str]] | None]] = {}
        self.log: list[Event] = []
        self.now = 0

    def on(self, kind: str, handler: Callable[[Event], Iterable[tuple[int, str, str]] | None]) -> None:
        if not kind or kind in self._handlers:
            raise ValueError("event kind must be nonempty and registered once")
        self._handlers[kind] = handler

    def schedule(self, time: int, kind: str, payload: str = "") -> Event:
        if not isinstance(time, int) or isinstance(time, bool):
            raise TypeError("time must be an integer")
        if time < self.now:
            raise ValueError("cannot schedule an event in the past")
        if not isinstance(kind, str) or not kind:
            raise ValueError("event kind must be a nonempty string")
        if not isinstance(payload, str):
            raise TypeError("payload must be a string")
        if kind not in self._handlers:
            raise ValueError(f"no handler registered for {kind!r}")
        event = Event(time, self._sequence, kind, payload)
        self._sequence += 1
        heapq.heappush(self._queue, event)
        return event

    def schedule_many(self, events: Iterable[tuple[int, str, str]]) -> tuple[Event, ...]:
        """Schedule a batch atomically: invalid input leaves queue and IDs unchanged."""
        batch = list(events)
        for item in batch:
            if not isinstance(item, tuple) or len(item) != 3:
                raise ValueError("each event must be a (time, kind, payload) tuple")
            time, kind, payload = item
            if not isinstance(time, int) or isinstance(time, bool):
                raise TypeError("time must be an integer")
            if time < self.now:
                raise ValueError("cannot schedule an event in the past")
            if kind not in self._handlers:
                raise ValueError(f"no handler registered for {kind!r}")
            if not isinstance(payload, str):
                raise TypeError("payload must be a string")
        created = tuple(Event(time, self._sequence + offset, kind, payload)
                        for offset, (time, kind, payload) in enumerate(batch))
        for event in created:
            heapq.heappush(self._queue, event)
        self._sequence += len(created)
        return created

    def run(self, until: int | None = None, max_events: int = 100_000) -> list[Event]:
        """Process events through inclusive ``until``; leave later work queued."""
        if until is not None and (not isinstance(until, int) or until < self.now):
            raise ValueError("until must be an integer no earlier than current time")
        if not isinstance(max_events, int) or max_events < 0:
            raise ValueError("max_events must be a nonnegative integer")
        processed: list[Event] = []
        while self._queue and len(processed) < max_events:
            if until is not None and self._queue[0].time > until:
                break
            event = heapq.heappop(self._queue)
            self.now = event.time
            self.log.append(event)
            processed.append(event)
            followups = self._handlers[event.kind](event) or ()
            # Validate an entire handler result before scheduling any of it.
            pending = list(followups)
            for delay, kind, payload in pending:
                if not isinstance(delay, int) or isinstance(delay, bool) or delay < 0:
                    raise ValueError("handler delays must be nonnegative integers")
                if kind not in self._handlers:
                    raise ValueError(f"no handler registered for {kind!r}")
            for delay, kind, payload in pending:
                self.schedule(event.time + delay, kind, payload)
        return processed

    @property
    def pending(self) -> tuple[Event, ...]:
        """Return a stable, read-only snapshot of queued events."""
        return tuple(sorted(self._queue))


def demo() -> list[Event]:
    """Run a tiny request/reply workflow and return its audit log."""
    sim = Scheduler()
    sim.on("request", lambda event: [(2, "reply", event.payload)])
    sim.on("reply", lambda event: None)
    sim.schedule(0, "request", "job-1")
    return sim.run()


if __name__ == "__main__":
    for event in demo():
        print(f"t={event.time:>3} #{event.sequence} {event.kind}: {event.payload}")
