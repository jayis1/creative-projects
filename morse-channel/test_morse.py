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

    def test_cli_json_envelope(self):
        import json
        from morse import main
        from unittest.mock import patch
        with patch('sys.argv', ['morse.py', 'encode', 'SOS', '--json']), patch('builtins.print') as output:
            self.assertEqual(main(), 0)
        payload = json.loads(output.call_args.args[0])
        self.assertEqual(payload, {'mode': 'encode', 'input': 'SOS', 'output': '... --- ...'})

    def test_non_ascii_case_expansion_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unsupported'):
            encode('ß')

    def test_unsupported_character(self):
        with self.assertRaisesRegex(ValueError, 'unsupported'):
            encode('hi☃')

    def test_invalid_signal(self):
        for signal in ('..--.--..', '.- / / -', '.x'):
            with self.subTest(signal=signal), self.assertRaises(ValueError):
                decode(signal)


if __name__ == '__main__':
    unittest.main()
