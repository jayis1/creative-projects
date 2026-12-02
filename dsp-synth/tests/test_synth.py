import math
import tempfile
import unittest
import wave
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from synth import Note, adsr, demo_notes, midi_frequency, render, write_wav


class SynthTests(unittest.TestCase):
    def test_midi_standard_pitch_and_bounds(self):
        self.assertEqual(midi_frequency(69), 440.0)
        invalid_notes = [-1, 128, True, 60.5]
        for value in invalid_notes:
            with self.assertRaises(ValueError):
                midi_frequency(value)  # type: ignore[arg-type]

    def test_envelope_attack_release_and_outside(self):
        self.assertEqual(adsr(-0.1, 1, .2, .2, .5, .2), 0)
        self.assertAlmostEqual(adsr(.1, 1, .2, .2, .5, .2), .5)
        self.assertEqual(adsr(1, 1, .2, .2, .5, .2), 0)

    def test_all_waveforms_are_bounded_and_deterministic(self):
        for form in ("sine", "square", "triangle", "saw"):
            samples = render([Note(0, .1, 220)], sample_rate=8000, waveform=form)
            self.assertEqual(len(samples), 800)
            self.assertEqual(samples, render([Note(0, .1, 220)], sample_rate=8000, waveform=form))
            self.assertTrue(all(math.isfinite(x) and -1 <= x <= 1 for x in samples))

    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError):
            render([Note(0, 1, 100, float("nan"))])
        with self.assertRaises(ValueError):
            render([], sample_rate=1000)
        with self.assertRaises(ValueError):
            render([Note(0, 1, 100)], waveform="noise")
        with self.assertRaises(ValueError):
            adsr(0, 1, 0, 0, 2, 0)

    def test_demo_wav_header_and_payload(self):
        samples = render(demo_notes(), sample_rate=8000)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "demo.wav"
            write_wav(path, samples, 8000)
            with wave.open(str(path), "rb") as wav:
                self.assertEqual((wav.getnchannels(), wav.getsampwidth(), wav.getframerate()), (1, 2, 8000))
                self.assertEqual(wav.getnframes(), len(samples))

    def test_empty_sequence_is_empty(self):
        self.assertEqual(render([], sample_rate=8000), [])


if __name__ == "__main__":
    unittest.main()
