import unittest
from engine import cholesky, risk_metrics, simulate

class EngineTests(unittest.TestCase):
    def test_identity_covariance_seeded(self):
        args = ([0.5, 0.5], [0.2, 0.3], [[1, 0], [0, 1]])
        self.assertEqual(simulate(*args, paths=20, seed=7), simulate(*args, paths=20, seed=7))

    def test_perfectly_correlated(self):
        self.assertAlmostEqual(cholesky([[1, 0.5], [0.5, 1]])[1][0], 0.5)

    def test_risk_tail(self):
        self.assertEqual(risk_metrics([-0.2, -0.1, 0.1, 0.2], 0.5)["var"], 0.1)
        self.assertAlmostEqual(risk_metrics([-0.2, -0.1, 0.1, 0.2], 0.5)["cvar"], 0.15)

    def test_invalid_correlation(self):
        with self.assertRaises(ValueError):
            cholesky([[1, 2], [2, 1]])

if __name__ == "__main__":
    unittest.main()
