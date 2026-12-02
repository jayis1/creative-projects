# DSP Synth

A dependency-free, deterministic wavetable-style synthesizer and PCM WAV renderer. It turns MIDI pitches into overlapping, enveloped voices using sine, square, triangle, or sawtooth oscillators.

## Enhancements

- Four selectable oscillators: sine, square, triangle, and sawtooth.
- ADSR envelopes, per-note velocity, polyphonic overlap, and soft-clipped mixing.
- CLI waveform/sample-rate selection and a deterministic arpeggio example.
- Input validation for pitches, note timing, envelope parameters, gain, sample rate, and maximum render duration.

## Known Issues (Resolved)

- Fixed test discovery from the repository root by explicitly adding the project directory to the test import path; the documented unittest command now works from any current directory.
- Added finite-value validation to prevent NaN or infinity from contaminating rendered audio.

The renderer is intentionally mono and uses naive per-sample oscillators; very long or high-note-count arrangements are CPU-intensive, and the ten-minute render cap bounds memory use.

## How it works

Each note is rendered at fixed sample intervals. Oscillator phase determines the waveform; an ADSR envelope shapes amplitude over the note duration. Voices are summed and passed through a bounded soft-clipping curve before conversion to mono signed 16-bit PCM. The renderer is intentionally offline and uses only the Python standard library.

## Usage

```sh
python3 synth.py demo.wav
python3 synth.py bright.wav --waveform square --sample-rate 48000
python3 -m unittest discover -s tests -v
```

The included deterministic arpeggio plays MIDI notes 60, 64, 67, and 72. In code:

```python
from synth import Note, midi_frequency, render, write_wav
notes = [Note(0.0, 0.5, midi_frequency(69), 0.7)]
samples = render(notes, waveform="sine")
write_wav("a4.wav", samples)
```

`Note` start and duration are seconds, frequency is hertz, and velocity is in [0, 1]. Supported sample rates are 8 kHz–192 kHz; renders longer than ten minutes are rejected. No external dependencies or network access are required.
