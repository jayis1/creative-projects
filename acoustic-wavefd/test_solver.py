import math, unittest
from solver import Acoustic2D, Grid

class SolverTests(unittest.TestCase):
    def test_validation_and_stability(self):
        with self.assertRaises(ValueError): Acoustic2D(Grid(4,4,1,1,1,1))
        with self.assertRaises(ValueError): Acoustic2D(Grid(2,4,1,1,.1,1))
    def test_impulse_propagates_deterministically(self):
        def run():
            s=Acoustic2D(Grid(21,21,1,1,.2,1), sponge=3)
            s.step(lambda y,x,t: 1.0 if (y,x)==(10,10) and t==0 else 0.0)
            for _ in range(8): s.step()
            return s
        a,b=run(),run()
        self.assertEqual(a.p,b.p)
        self.assertGreater(a.energy(),0)
        self.assertGreater(a.sample(10,9),0)
    def test_coordinates(self):
        s=Acoustic2D(Grid(4,4,1,1,.1,1),sponge=0)
        with self.assertRaises(ValueError): s.sample(-1,0)
if __name__=='__main__': unittest.main()
