"""Oscillators, noise and a small song writer, from Family Fighter's tools/audio.py."""
import pathlib
import subprocess
import tempfile
import wave

import numpy as np

OUT = pathlib.Path(__file__).resolve().parents[1] / "assets" / "audio"
RATE = 44100
rng = np.random.default_rng(42)


def secs(n):
    return np.arange(int(n * RATE)) / RATE


def hz(note):
    return 440.0 * 2 ** ((note - 69) / 12)


def fall(t, rate):
    return np.exp(-t * rate)


def rise(t, over=0.004):
    return np.minimum(1, t / over)


def glide(t, start, end, rate):
    pitch = end + (start - end) * np.exp(-t * rate)
    return np.sin(2 * np.pi * np.cumsum(pitch) / RATE)


def low(x, cutoff):
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / cutoff) ** 4), len(x))


def high(x, cutoff):
    return x - low(x, cutoff)


def hiss(t):
    return rng.uniform(-1, 1, len(t))


def bell(t, f, ring=5.0):
    return (np.sin(2 * np.pi * f * t) * fall(t, ring) + 0.4 * np.sin(4 * np.pi * f * t) * fall(t, ring * 1.7)
            + 0.2 * np.sin(2 * np.pi * f * 3.01 * t) * fall(t, ring * 2.7))


def voice(t, pitch, bright=1200, vowel=(700, 1150)):
    """A toy's idea of a voice: a buzz through two resonances."""
    phase = np.cumsum(pitch) / RATE
    buzz = sum(np.sin(2 * np.pi * phase * k) / k for k in range(1, 16))
    f = np.fft.rfftfreq(len(t), 1 / RATE)
    shape = sum(1 / (1 + ((f - v) / 160) ** 2) for v in vowel) + 0.12 / (1 + (f / bright) ** 2)
    return np.fft.irfft(np.fft.rfft(buzz) * shape, len(t))


def save(name, x, peak=0.85, fade=True):
    """Anything of some length is packed, except for what is played in a loop:
    that has to end where it begins, to the sample."""
    x = x / max(1e-9, np.abs(x).max()) * peak
    tail = min(len(x), int(0.008 * RATE))
    if fade:
        x[-tail:] *= np.linspace(1, 0, tail)
    plain = OUT / f"{name}.wav"
    with wave.open(str(plain), "wb") as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(RATE)
        f.writeframes((x * 32767).astype("<i2").tobytes())
    if fade and len(x) > 0.65 * RATE:
        pack(plain, OUT / f"{name}.mp3", "libmp3lame", 4)
        plain.unlink()


def pack(source, target, codec, quality):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(source), "-map_metadata", "-1", "-fflags", "+bitexact",
                    "-flags:a", "+bitexact", "-c:a", codec, "-q:a", str(quality), str(target)], check=True)


def place(total, at, x):
    i = int(at * RATE)
    n = min(len(x), len(total) - i)
    if n > 0:
        total[i:i + n] += x[:n]


def chime(notes, step, length, ring=5.0):
    out = np.zeros(int((step * len(notes) + length) * RATE))
    for i, n in enumerate(notes):
        place(out, i * step, bell(secs(length), hz(n), ring) * rise(secs(length)))
    return out


# --- Songs -------------------------------------------------------------------------

class Song:
    """A few bars that loop. Notes ring over the end into the start."""

    def __init__(self, tempo, bars):
        self.beat = 60 / tempo
        self.n = int(round(bars * 4 * self.beat * RATE))
        self.sides = np.zeros((2, self.n))

    def put(self, beat, x, gain, pan=0.0):
        i = np.arange(len(x)) + int(beat * self.beat * RATE)
        for side, g in ((0, 1 - max(0, pan)), (1, 1 + min(0, pan))):
            np.add.at(self.sides[side], i % self.n, x * gain * g)

    def save(self, name, quality=4):
        x = np.tanh(self.sides / np.abs(self.sides).max() * 1.5)
        x = x / np.abs(x).max() * 0.8
        with tempfile.NamedTemporaryFile(suffix=".wav") as f:
            with wave.open(f.name, "wb") as w:
                w.setnchannels(2), w.setsampwidth(2), w.setframerate(RATE)
                w.writeframes((x.T * 32767).astype("<i2").tobytes())
            pack(f.name, OUT / f"{name}.ogg", "libvorbis", quality)


def kick():
    t = secs(0.3)
    return glide(t, 150, 45, 34) * fall(t, 11)


def snare():
    t = secs(0.22)
    return 0.7 * high(low(hiss(t), 7000), 900) * fall(t, 20) + 0.6 * glide(t, 240, 170, 30) * fall(t, 24)


def hat(open_=False):
    t = secs(0.2 if open_ else 0.05)
    return high(hiss(t), 7000) * fall(t, 16 if open_ else 70)


def bass(note, n):
    t = secs(n)
    f = hz(note)
    return np.tanh(1.6 * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t))) * rise(t, 0.006) * np.minimum(1, (n - t) * 40) * fall(t, 1.5)


def stab(notes, n):
    t = secs(n)
    x = sum(2 * ((t * hz(k) * d) % 1) - 1 for k in notes for d in (0.996, 1.004))
    return low(x, 2400) * rise(t, 0.004) * fall(t, 9)


def lead(note, n, vib=0.006):
    t = secs(n + 0.05)
    f = hz(note) * (1 + vib * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 4))
    phase = np.cumsum(f) / RATE
    x = np.where(phase % 1 < 0.32, 1.0, -1.0)
    return low(x, 3800) * rise(t, 0.008) * np.minimum(1, np.maximum(0, (n + 0.05 - t) * 22)) * (0.55 + 0.45 * fall(t, 5))


def pluck(note, n=0.5):
    return bell(secs(n), hz(note), 9)


def triad(root, minor):
    return (root, root + (3 if minor else 4), root + 7)


def tune(song, line, start, sound, gain, pan=0.0, legato=0.92):
    at = start
    for note, length in line:
        if note:
            song.put(at, sound(note, length * song.beat * legato), gain, pan)
        at += length
