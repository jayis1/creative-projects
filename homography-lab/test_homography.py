import math
import unittest
from homography import Homography

class HomographyTests(unittest.TestCase):
    def test_identity_and_translation(self):
        h = Homography.fit([(0,0),(1,0),(1,1),(0,1)], [(2,3),(3,3),(3,4),(2,4)])
        for src, dst in zip([(0,0),(1,0),(1,1),(0,1)], [(2,3),(3,3),(3,4),(2,4)]):
            got = h.map(src)
            self.assertAlmostEqual(got[0], dst[0], places=9)
            self.assertAlmostEqual(got[1], dst[1], places=9)
    def test_perspective_corners_and_interior(self):
        src=[(0,0),(1,0),(1,1),(0,1)]; dst=[(2,3),(4,3),(5,6),(1,5)]
        h=Homography.fit(src,dst)
        for a,b in zip(src,dst):
            got=h.map(a); self.assertAlmostEqual(got[0],b[0]); self.assertAlmostEqual(got[1],b[1])
        self.assertTrue(all(math.isfinite(v) for v in h.map((.5,.5))))
    def test_degenerate_rejected(self):
        with self.assertRaises(ValueError):
            Homography.fit([(0,0),(1,0),(2,0),(3,0)], [(0,0),(1,0),(2,0),(3,0)])

if __name__ == '__main__': unittest.main()
