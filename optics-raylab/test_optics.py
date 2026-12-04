import math
import unittest
from optics import Segment, intersect, propagate, refract, trace_bundle

class OpticsTests(unittest.TestCase):
    def test_normal_incidence_snell_path(self):
        wall=Segment((2,-5),(2,5),1.0,1.5)
        pts=propagate((0,0),(1,0),[wall],max_bounces=1)
        self.assertAlmostEqual(pts[1][0],2)
    def test_slanted_interface_intersection(self):
        wall=Segment((2,-10),(8,10),1.0,1.5)
        pts=propagate((0,0),(1,0),[wall],max_bounces=1)
        self.assertAlmostEqual(pts[1][0],5.0)
        self.assertAlmostEqual(pts[1][1],0.0)
    def test_explicit_refraction_and_tir_results(self):
        out, reflected=refract((1,0),(-1,0),1.0,1.5)
        self.assertFalse(reflected)
        self.assertAlmostEqual(out[0],1.0)
        self.assertAlmostEqual(out[1],0.0)
        out, reflected=refract((-0.5,math.sqrt(0.75)),(1,0),1.5,1.0)
        self.assertTrue(reflected)
        self.assertGreater(out[0],0.0)
        self.assertAlmostEqual(math.hypot(*out),1.0)
    def test_invalid_refraction_normal(self):
        with self.assertRaises(ValueError): refract((1,0),(1,0),1.0,1.5)
        with self.assertRaises(ValueError): refract((1,0),(-1,0),1.0,0)
    def test_total_internal_reflection(self):
        # Ray approaches from right (high-index side) at 60 degrees to normal.
        wall=Segment((0,-10),(0,10),1.0,1.5)
        pts=propagate((2,0),(-0.5,math.sqrt(0.75)),[wall],max_bounces=1)
        self.assertEqual(len(pts),2)
        self.assertGreater(pts[1][1],0)
    def test_parallel_and_behind_miss(self):
        s=Segment((0,2),(1,2),1,1.5)
        self.assertIsNone(intersect((0,0),(1,0),s))
        self.assertIsNone(intersect((3,0),(1,0),Segment((2,-1),(2,1),1,1.5)))
    def test_trace_bundle_preserves_order_and_accepts_iterators(self):
        wall = Segment((2, -5), (2, 5), 1.0, 1.5)
        paths = trace_bundle((0, 0), iter([(1, 0), (0, 1)]), iter([wall]), max_bounces=1)
        self.assertEqual(len(paths), 2)
        self.assertAlmostEqual(paths[0][1][0], 2.0)
        self.assertEqual(len(paths[1]), 1)  # second ray never reaches the wall

    def test_trace_bundle_validates_all_directions(self):
        wall = Segment((2, -5), (2, 5), 1.0, 1.5)
        with self.assertRaises(ValueError):
            trace_bundle((0, 0), [(1, 0), (0, 0)], [wall])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError): Segment((0,0),(0,0),1,1)
        with self.assertRaises(ValueError): Segment((0,0),(1,0),0,1)
        with self.assertRaises(ValueError): propagate((0,0),(0,0),[])
        with self.assertRaises(ValueError): propagate((0,0),(1,0),[],max_bounces=-1)
        with self.assertRaises(ValueError): propagate((0,0),(1,0),[],max_bounces=True)
    def test_limits(self):
        s=Segment((2,-5),(2,5),1,1.5)
        self.assertEqual(propagate((0,0),(1,0),[s],max_distance=1),[(0,0)])

if __name__=='__main__': unittest.main()
