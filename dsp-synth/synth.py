"""Dependency-free deterministic wavetable synthesizer and WAV renderer."""
from __future__ import annotations

import argparse
import math
import struct
import wave
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Note:
    start: float
    duration: float
    frequency: float
    velocity: float = 0.8

    def validate(self) -> None:
        if not all(math.isfinite(x) for x in (self.start, self.duration, self.frequency, self.velocity)):
            raise ValueError("note parameters must be finite")
        if self.start < 0 or self.duration <= 0 or self.frequency <= 0:
            raise ValueError("start must be nonnegative; duration and frequency positive")
        if not 0 <= self.velocity <= 1:
            raise ValueError("velocity must be between 0 and 1")


def midi_frequency(note: int) -> float:
    if isinstance(note, bool) or not isinstance(note, int) or not 0 <= note <= 127:
        raise ValueError("MIDI note must be an integer from 0 to 127")
    return 440.0 * 2 ** ((note - 69) / 12)


def adsr(t: float, duration: float, attack: float, decay: float, sustain: float, release: float) -> float:
    """Piecewise ADSR envelope, with attack/decay/release clamped to note length."""
    if not all(math.isfinite(v) for v in (t, duration, attack, decay, sustain, release)):
        raise ValueError("envelope parameters must be finite")
    if duration <= 0 or min(attack, decay, release) < 0 or not 0 <= sustain <= 1:
        raise ValueError("invalid envelope parameters")
    if t < 0 or t >= duration:
        return 0.0
    a = min(attack, duration)
    d = min(decay, max(0.0, duration - a))
    r = min(release, duration)
    sustain_end = max(a + d, duration - r)
    if a > 0 and t < a:
        return t / a
    if d > 0 and t < a + d:
        return 1.0 + (sustain - 1.0) * ((t - a) / d)
    if t < sustain_end:
        return sustain
    if r > 0 and t < duration:
        return sustain * max(0.0, (duration - t) / r)
    return 0.0


def render(notes: list[Note], *, sample_rate: int = 44100, waveform: str = "saw",
           attack: float = 0.01, decay: float = 0.08, sustain: float = 0.65,
           release: float = 0.12, gain: float = 0.8) -> list[float]:
    """Render notes to normalized mono samples; overlapping voices are mixed."""
    if isinstance(sample_rate, bool) or not isinstance(sample_rate, int) or not 8000 <= sample_rate <= 192000:
        raise ValueError("sample_rate must be an integer in [8000, 192000]")
    if waveform not in {"sine", "square", "triangle", "saw"}:
        raise ValueError("waveform must be sine, square, triangle, or saw")
    if not math.isfinite(gain) or gain < 0:
        raise ValueError("gain must be finite and nonnegative")
    for note in notes:
        note.validate()
    count = math.ceil(max((n.start + n.duration for n in notes), default=0) * sample_rate)
    if count > sample_rate * 600:
        raise ValueError("render exceeds ten-minute safety limit")
    output = [0.0] * count
    for note in notes:
        first = int(note.start * sample_rate)
        last = min(count, math.ceil((note.start + note.duration) * sample_rate))
        for i in range(first, last):
            t = i / sample_rate - note.start
            phase = (note.frequency * t) % 1.0
            if waveform == "sine":
                tone = math.sin(2 * math.pi * phase)
            elif waveform == "square":
                tone = 1.0 if phase < 0.5 else -1.0
            elif waveform == "triangle":
                tone = 1.0 - 4.0 * abs(phase - 0.5)
            else:
                tone = 2.0 * phase - 1.0
            output[i] += tone * adsr(t, note.duration, attack, decay, sustain, release) * note.velocity * gain
    # Soft clipping bounds mixes while retaining dynamics.
    return [math.tanh(x) for x in output]


def write_wav(path: str | Path, samples: list[float], sample_rate: int = 44100) -> None:
    """Write mono signed 16-bit PCM, validating samples and rate."""
    if not 8000 <= sample_rate <= 192000:
        raise ValueError("sample_rate must be in [8000, 192000]")
    if any(not math.isfinite(x) for x in samples):
        raise ValueError("samples must be finite")
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(sample_rate)
        out.writeframes(b"".join(struct.pack("<h", round(max(-1, min(1, x)) * 32767)) for x in samples))


def demo_notes() -> list[Note]:
    """A short arpeggio with staggered notes."""
    return [Note(i * 0.22, 0.42, midi_frequency(m), 0.7) for i, m in enumerate((60, 64, 67, 72))]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", default="demo.wav")
    parser.add_argument("--waveform", choices=("sine", "square", "triangle", "saw"), default="saw")
    parser.add_argument("--sample-rate", type=int, default=44100)
    args = parser.parse_args(argv)
    samples = render(demo_notes(), sample_rate=args.sample_rate, waveform=args.waveform)
    write_wav(args.output, samples, args.sample_rate)
    print(f"Wrote {len(samples)} mono samples to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
