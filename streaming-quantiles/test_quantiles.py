import math
import unittest
from quantiles import QuantileSketch

class QuantileTests(unittest.TestCase):
    def test_exact_when_capacity_sufficient(self):
        s = QuantileSketch(8)
        for x in [9, 1, 5, 3]: s.add(x)
        self.assertEqual(s.quantile(0), 1)
        self.assertEqual(s.quantile(0.5), 5)
        self.assertEqual(s.quantile(0.75), 5)
        self.assertEqual(s.quantile(1), 9)

    def test_bounded_and_weight_conservation(self):
        s = QuantileSketch(7)
        for x in range(1000): s.add(x)
        self.assertLessEqual(len(s.centroids), 7)
        self.assertEqual(sum(c.weight for c in s.centroids), s.count)

    def test_bulk_add_and_merge(self):
        left, right = QuantileSketch(8), QuantileSketch(8)
        left.add_many([1, 2])
        right.add_many([3, 4])
        left.merge(right)
        self.assertEqual(left.count, 4)
        self.assertEqual([c.mean for c in left.centroids], [1, 2, 3, 4])

        with self.assertRaises(ValueError): QuantileSketch(1)
        s = QuantileSketch()
        for value in (float('nan'), float('inf')):
            with self.assertRaises(ValueError): s.add(value)
        with self.assertRaises(ValueError): s.quantile(0.5)
        s.add(1)
        with self.assertRaises(ValueError): s.quantile(float('nan'))

if __name__ == '__main__': unittest.main()
