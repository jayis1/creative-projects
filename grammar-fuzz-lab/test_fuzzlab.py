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
    def test_minimizer(self):
        self.assertEqual(minimize_failure('abXcdXef', lambda s: 'X' in s), 'X')
    def test_requires_failing_input(self):
        with self.assertRaises(ValueError): minimize_failure('abc', lambda s: False)

if __name__ == '__main__': unittest.main()
