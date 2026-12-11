import unittest
from engine import cholesky, risk_metrics, risk_report, simulate
from main import run_scenario

class EngineTests(unittest.TestCase):
    def test_identity_covariance_seeded(self):
        args = ([0.5, 0.5], [0.2, 0.3], [[1, 0], [0, 1]])
        self.assertEqual(simulate(*args, paths=20, seed=7), simulate(*args, paths=20, seed=7))

    def test_correlated_factor(self):
        self.assertAlmostEqual(cholesky([[1, 0.5], [0.5, 1]])[1][0], 0.5)

    def test_risk_tail(self):
        self.assertAlmostEqual(risk_metrics([-0.2, -0.1, 0.1, 0.2], 0.5)["var"], 0.1)
        self.assertAlmostEqual(risk_metrics([-0.2, -0.1, 0.1, 0.2], 0.5)["cvar"], 0.15)

    def test_invalid_correlation(self):
        with self.assertRaises(ValueError):
            cholesky([[1, 2], [2, 1]])

    def test_multi_confidence_report(self):
        report = risk_report([-0.4, -0.2, -0.1, 0.1, 0.3], [0.8, 0.95])
        self.assertEqual(report["paths"], 5)
        self.assertEqual(set(report["tail_risk"]), {"0.8", "0.95"})

    def test_scenario_rejects_unknown_fields(self):
        with self.assertRaisesRegex(ValueError, "unknown scenario field"):
            run_scenario({"weights": [1], "volatilities": [0.2], "correlation": [[1]], "typo": True})

    def test_scenario_requires_integer_seed(self):
        with self.assertRaisesRegex(ValueError, "seed must be an integer"):
            run_scenario({"weights": [1], "volatilities": [0.2], "correlation": [[1]], "seed": True})

    def test_scenario_requires_object(self):
        with self.assertRaisesRegex(ValueError, "must contain an object"):
            run_scenario([])

    def test_extreme_volatility_rejected(self):
        with self.assertRaises(ValueError):
            simulate([1.0], [1000.0], [[1.0]], paths=1)

if __name__ == "__main__":
    unittest.main()
