import unittest
from solver import Acoustic2D, Grid, ricker

class RegressionTests(unittest.TestCase):
    def test_boolean_physical_parameters_rejected(self):
        with self.assertRaises(ValueError): Grid(5,5,1,1,True,1).validate()
        with self.assertRaises(ValueError): ricker(True,1)
        with self.assertRaises(ValueError): Acoustic2D(Grid(5,5,1,1,.1,1), damping=True)
if __name__=='__main__': unittest.main()
