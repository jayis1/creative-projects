import math, unittest
from solver import Acoustic2D, Grid, ricker, point_source

class EnhancementTests(unittest.TestCase):
    def test_ricker_is_zero_centered_and_finite(self):
        self.assertAlmostEqual(ricker(0.0, 4.0), 1.0)
        self.assertTrue(math.isfinite(ricker(1e6, 2.0)))
        with self.assertRaises(ValueError): ricker(0, 0)
    def test_point_source_is_localized_and_delayed(self):
        source = point_source(3, 2, amplitude=2.5, frequency=4.0, delay=0.5)
        self.assertEqual(source(2, 3, 0.5), 2.5)
        self.assertEqual(source(2, 2, 0.5), 0.0)
        self.assertAlmostEqual(source(2, 3, 0.75), 2.5 * ricker(0.25, 4.0))

    def test_point_source_rejects_bad_inputs(self):
        for args in ((True, 1), (-1, 0), (1.2, 0)):
            with self.assertRaises(ValueError):
                point_source(*args)
        with self.assertRaises(ValueError):
            point_source(0, 0, frequency=0)
        with self.assertRaises(ValueError):
            point_source(0, 0, amplitude=float("nan"))

    def test_run_returns_receiver_trace(self):
        sim=Acoustic2D(Grid(21,21,1,1,.2,1), sponge=3)
        trace=sim.run(5, lambda y,x,t: 1.0 if (y,x)==(10,10) and t==0 else 0.0, receivers=[(10,10)])
        self.assertEqual(len(trace[(10,10)]),5)
        self.assertEqual(sim.steps,5)
    def test_invalid_run_length_and_receiver(self):
        sim=Acoustic2D(Grid(5,5,1,1,.1,1),sponge=0)
        with self.assertRaises(ValueError): sim.run(-1)
        with self.assertRaises(ValueError): sim.run(1, receivers=[(9,9)])
if __name__=='__main__': unittest.main()
