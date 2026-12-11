import unittest
from fuzzlab import Grammar, minimize_failure

class FuzzLabTests(unittest.TestCase):
    def test_seed_reproducible(self):
        g = Grammar({'start': ('<digit><digit>',), 'digit': ('0', '1', '2')})
        self.assertEqual(g.generate('start', seed=11), g.generate('start', seed=11))
    def test_depth_limit_requires_termination(self):
        with self.assertRaises(ValueError):
            Grammar({'start': ('<start>',)}).generate('start', max_depth=3)
    def test_output_limit(self):
        with self.assertRaises(ValueError):
            Grammar({'start': ('abcd',)}).generate('start', max_output=3)
    def test_undefined_rule(self):
        with self.assertRaises(ValueError): Grammar({'start': ('<missing>',)})
    def test_generate_many_reproducible_unique(self):
        g = Grammar({'start': ('a', 'b', 'c')})
        self.assertEqual(g.generate_many('start', 3, seed=4, unique=True),
                         g.generate_many('start', 3, seed=4, unique=True))
        self.assertEqual(len(set(g.generate_many('start', 3, seed=4, unique=True))), 3)
    def test_unique_batch_fails_boundedly(self):
        with self.assertRaises(ValueError):
            Grammar({'start': ('same',)}).generate_many('start', 2, unique=True)
    def test_negative_batch_count(self):
        with self.assertRaises(ValueError): Grammar({'start': ('a',)}).generate_many('start', -1)
    def test_depth_limit_allows_terminal_at_limit(self):
        g = Grammar({'start': ('<digit>',), 'digit': ('7',)})
        self.assertEqual(g.generate('start', max_depth=1), '7')
    def test_empty_grammar_is_rejected(self):
        with self.assertRaises(ValueError): Grammar({})
    def test_minimizer_rejects_non_failure(self):
        with self.assertRaises(ValueError): minimize_failure('', lambda s: False)
    def test_minimizer(self):
        self.assertEqual(minimize_failure('abXcdXef', lambda s: 'X' in s), 'X')
    def test_requires_failing_input(self):
        with self.assertRaises(ValueError): minimize_failure('abc', lambda s: False)

if __name__ == '__main__': unittest.main()
