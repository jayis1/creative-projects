import unittest
from morse import decode, encode


class MorseTests(unittest.TestCase):
    def test_round_trip_words_and_punctuation(self):
        message = 'Hello, world! 42'
        self.assertEqual(decode(encode(message)), 'HELLO, WORLD! 42')

    def test_known_signal(self):
        self.assertEqual(encode('SOS'), '... --- ...')

    def test_empty(self):
        self.assertEqual(encode('   '), '')
        self.assertEqual(decode(''), '')

    def test_unsupported_character(self):
        with self.assertRaisesRegex(ValueError, 'unsupported'):
            encode('hi☃')

    def test_invalid_signal(self):
        for signal in ('..--.--..', '.- / / -', '.x'):
            with self.subTest(signal=signal), self.assertRaises(ValueError):
                decode(signal)


if __name__ == '__main__':
    unittest.main()
