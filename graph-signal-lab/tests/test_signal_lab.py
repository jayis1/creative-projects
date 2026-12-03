import math
import unittest

from signal_lab import Graph, dirichlet_energy, frequency_response, laplacian_apply, smooth


class SignalLabTests(unittest.TestCase):
    def setUp(self):
        self.path = Graph.from_edges(3, [(0, 1, 1), (1, 2, 1)])

    def test_laplacian_path_and_constant_nullspace(self):
        self.assertEqual(laplacian_apply(self.path, [1, 0, -1]), (1.0, 0.0, -1.0))
        self.assertEqual(laplacian_apply(self.path, [7, 7, 7]), (0.0, 0.0, 0.0))

    def test_energy_and_rayleigh_quotient(self):
        self.assertEqual(dirichlet_energy(self.path, [1, 0, -1]), 2.0)
        self.assertAlmostEqual(frequency_response(self.path, [1, 0, -1]), 1.0)
        self.assertEqual(frequency_response(self.path, [0, 0, 0]), 0.0)

    def test_smoothing_reduces_energy_and_preserves_mean(self):
        values = (1.0, 0.0, -1.0)
        result = smooth(self.path, values, strength=0.25, steps=4)
        self.assertLess(dirichlet_energy(self.path, result), dirichlet_energy(self.path, values))
        self.assertAlmostEqual(sum(result), sum(values))

    def test_validation(self):
        for args in [(0, []), (2, [(0, 2, 1)]), (2, [(0, 0, 1)]), (2, [(0, 1, math.inf)]), (2, [(0, 1, 0)])]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Graph.from_edges(*args)
        with self.assertRaises(ValueError):
            laplacian_apply(self.path, [1, float("nan"), 2])
        with self.assertRaises(ValueError):
            smooth(self.path, [1, 2, 3], strength=0.6)

    def test_weighted_parallel_edges_accumulate(self):
        graph = Graph.from_edges(2, [(0, 1, 2), (0, 1, 3)])
        self.assertEqual(laplacian_apply(graph, [1, 0]), (5.0, -5.0))


if __name__ == "__main__":
    unittest.main()
