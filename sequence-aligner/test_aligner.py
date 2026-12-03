import tempfile
import unittest
from pathlib import Path
from aligner import align, read_fasta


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

    def test_fasta_records_and_wrapping(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.fa"
            path.write_text(">a\nAC G\nT\n>b\nTTA\n", encoding="utf-8")
            self.assertEqual(read_fasta(str(path)), ("ACGT", "TTA"))

    def test_bad_fasta(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.fa"
            path.write_text("ACGT\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_fasta(str(path))

    def test_positive_gap_penalty_is_rejected(self):
        with self.assertRaises(ValueError):
            align("A", "T", gap=1)

    def test_cell_budget(self):
        with self.assertRaises(ValueError):
            align("AAAA", "TTTT", max_cells=4)


if __name__ == "__main__":
    unittest.main()
