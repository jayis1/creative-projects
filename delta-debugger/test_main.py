import unittest
from main import ddmin, json_predicate


class DdminTests(unittest.TestCase):
    def test_removes_irrelevant_values(self):
        result = ddmin([1, 2, 7, 3, 4], lambda xs: 7 in xs)
        self.assertEqual(result.items, [7])
        self.assertEqual(result.removed, 4)

    def test_minimum_length_reduction(self):
        result = ddmin(list('abcdefgh'), lambda xs: len(xs) >= 3)
        self.assertEqual(len(result.items), 3)
        self.assertEqual(result.tests > 0, True)

    def test_minimizer_can_return_empty_when_predicate_allows_it(self):
        result = ddmin([1], lambda xs: len(xs) <= 1)
        self.assertEqual(result.items, [])

    def test_false_initial_predicate_rejected(self):
        with self.assertRaises(ValueError):
            ddmin([1], lambda _: False)

    def test_empty_input_valid_when_predicate_holds(self):
        self.assertEqual(ddmin([], lambda xs: xs == []).items, [])

    def test_empty_input_fails_predicate(self):
        with self.assertRaises(ValueError):
            ddmin([], lambda xs: bool(xs))

    def test_invalid_declarative_shapes(self):
        for spec in ([], {'min_length': True}, {'min_length': -1}, {'other': 2}):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                json_predicate(spec)

    def test_test_budget_is_fail_closed(self):
        with self.assertRaises(RuntimeError):
            ddmin(list(range(20)), lambda xs: 10 in xs, max_tests=1)

    def test_invalid_budget_rejected(self):
        for budget in (0, -1, True):
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                ddmin([1], lambda _: True, max_tests=budget)

    def test_predicate_preserves_order(self):
        result = ddmin(["α", "x", "β", "y"], lambda xs: "α" in xs and "β" in xs)
        self.assertEqual(result.items, ["α", "β"])


if __name__ == '__main__':
    unittest.main()
