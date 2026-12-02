import unittest
from lsm import LSMTree


class LSMTests(unittest.TestCase):
    def test_flush_sorted_lookup_and_overwrite(self):
        db = LSMTree(2)
        db.put("b", "old")
        db.put("a", "one")
        self.assertEqual(db.get("b"), "old")
        db.put("b", "new")
        self.assertEqual(db.get("b"), "new")
        self.assertEqual(db.scan(), [("a", "one"), ("b", "new")])

    def test_tombstone_survives_flush(self):
        db = LSMTree(1)
        db.put("x", "v")
        db.delete("x")
        self.assertIsNone(db.get("x"))
        self.assertEqual(db.scan(), [])

    def test_compaction_preserves_latest_versions(self):
        db = LSMTree(1)
        db.put("x", "1")
        db.put("y", "2")
        db.put("x", "3")
        db.compact()
        self.assertEqual(db.run_count, 1)
        self.assertEqual(db.scan(), [("x", "3"), ("y", "2")])

    def test_prefix_scan(self):
        db = LSMTree(8)
        for k in ("cat", "car", "dog"):
            db.put(k, k.upper())
        self.assertEqual(db.scan("ca"), [("car", "CAR"), ("cat", "CAT")])

    def test_range_scan_half_open_and_tombstones(self):
        db = LSMTree(2)
        for key in ("a", "b", "c", "d"):
            db.put(key, key.upper())
        db.delete("c")
        self.assertEqual(db.range_scan("b", "d"), [("b", "B")])
        with self.assertRaises(ValueError):
            db.range_scan("z", "a")

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            LSMTree(0)
        with self.assertRaises(TypeError):
            LSMTree().put("k", 4)
        with self.assertRaises(TypeError):
            LSMTree().get(None)


if __name__ == "__main__":
    unittest.main()
