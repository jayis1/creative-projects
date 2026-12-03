import json
import math
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from homography import Homography
from cli import main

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

    def test_json_cli_maps_multiple_points(self):
        fixture = Path(__file__).with_name("example.json")
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main([str(fixture)]), 0)
        result = json.loads(output.getvalue())
        self.assertEqual(len(result["matrix"]), 3)
        self.assertEqual(result["mapped"][0], [2.0, 3.0])
        self.assertEqual(len(result["mapped"]), 2)

    def test_map_rejects_non_finite_coordinates(self):
        h = Homography.fit([(0,0),(1,0),(1,1),(0,1)], [(0,0),(1,0),(1,1),(0,1)])
        with self.assertRaises(ValueError):
            h.map((float("nan"), 0))

    def test_bad_json_file_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            bad = Path(directory) / "bad.json"
            bad.write_text("{", encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                main([str(bad)])
            self.assertEqual(caught.exception.code, 2)

if __name__ == '__main__': unittest.main()
