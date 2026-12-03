import unittest
from scheduler import Event, Scheduler, demo


class SchedulerTests(unittest.TestCase):
    def test_equal_time_is_fifo_and_followups_are_ordered(self):
        sim = Scheduler()
        sim.on("x", lambda e: [(1, "y", e.payload)] if e.payload == "first" else None)
        sim.on("y", lambda e: None)
        sim.schedule(3, "x", "first")
        sim.schedule(3, "x", "second")
        result = sim.run()
        self.assertEqual([(e.time, e.sequence, e.kind) for e in result],
                         [(3, 0, "x"), (3, 1, "x"), (4, 2, "y")])

    def test_until_is_inclusive_and_preserves_future_queue(self):
        sim = Scheduler()
        sim.on("x", lambda e: None)
        sim.schedule(2, "x")
        sim.schedule(4, "x")
        self.assertEqual(len(sim.run(until=2)), 1)
        self.assertEqual(sim.pending[0].time, 4)
        self.assertEqual(sim.now, 2)

    def test_invalid_inputs(self):
        sim = Scheduler()
        sim.on("x", lambda e: None)
        with self.assertRaises(TypeError):
            sim.schedule(0, "x", 42)
        for args, error in [((True, "x", ""), TypeError), ((-1, "x", ""), ValueError),
                            ((0, "missing", ""), ValueError)]:
            with self.subTest(args=args), self.assertRaises(error):
                sim.schedule(*args)
        with self.assertRaises(ValueError):
            sim.run(max_events=-1)

    def test_event_budget_bounds_self_scheduling_handler(self):
        sim = Scheduler()
        sim.on("loop", lambda e: [(0, "loop", "")])
        sim.schedule(0, "loop")
        self.assertEqual(len(sim.run(max_events=7)), 7)
        self.assertEqual(len(sim.pending), 1)

    def test_schedule_many_is_atomic_and_preserves_input_order(self):
        sim = Scheduler()
        sim.on("x", lambda e: None)
        with self.assertRaises(ValueError):
            sim.schedule_many([(1, "x", "valid"), (2, "missing", "invalid")])
        self.assertEqual(sim.pending, ())
        created = sim.schedule_many([(2, "x", "a"), (2, "x", "b")])
        self.assertEqual([e.sequence for e in created], [0, 1])
        self.assertEqual([e.payload for e in sim.run()], ["a", "b"])

    def test_demo(self):
        self.assertEqual(demo(), [Event(0, 0, "request", "job-1"),
                                  Event(2, 1, "reply", "job-1")])


if __name__ == "__main__":
    unittest.main()
