import unittest
from aligner import align


class AlignTests(unittest.TestCase):
    def test_global_exact(self):
        a = align("GATTACA", "GCATGCU")
        self.assertEqual(len(a.first), len(a.second))
        self.assertEqual(a.score, 2)

    def test_local_finds_shared_region(self):
        a = align("XXACGTYY", "ZZACGTWW", mode="local")
        self.assertEqual((a.first, a.second, a.score), ("ACGT", "ACGT", 8))

    def test_empty_sequences(self):
        a = align("", "ABC")
        self.assertEqual((a.first, a.second, a.score), ("---", "ABC", -6))


if __name__ == "__main__":
    unittest.main()
