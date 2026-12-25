"""Synthesises every sound and the songs: python3 tools/audio.py (needs numpy, and ffmpeg for the songs)."""
import numpy as np

import synth
from synth import (OUT, Song, bass, bell, chime, fall, glide, hat, hiss, high, hz, kick, low, place, pluck, rise, rng, save, secs, triad, tune, voice, RATE)


def effects():
    t = secs(0.09)
    save("tiptoe", low(hiss(t), 500) * fall(t, 55), 0.4)
    t = secs(0.16)
    save("step", low(hiss(t), 800) * fall(t, 34) + 1.1 * glide(t, 140, 62, 30) * fall(t, 26), 0.7)
    # A board: a stick-slip squeal that bends as the weight goes on.
    t = secs(0.62)
    pitch = 260 + 170 * np.sin(np.pi * t / 0.62) + 30 * np.sin(2 * np.pi * 13 * t)
    grain = (np.cumsum(38 + 60 * t) / RATE % 1) < 0.45
    save("creak", low(np.sign(np.sin(2 * np.pi * np.cumsum(pitch) / RATE)) * (0.35 + 0.65 * grain), 1500) * np.sin(np.pi * t / 0.62) ** 0.7, 0.75)
    t = secs(0.3)
    save("squeak", np.sin(2 * np.pi * np.cumsum(1000 + 620 * np.sin(np.pi * t / 0.3)) / RATE) * np.sin(np.pi * t / 0.3) + 0.1 * hiss(t) * np.sin(np.pi * t / 0.3), 0.7)
    out = np.zeros(int(0.34 * RATE))
    for i in range(5):
        k = secs(0.07)
        place(out, i * 0.062 + rng.uniform(0, 0.012), (low(hiss(k), 2600) - low(hiss(k), 500)) * fall(k, 60) + 0.5 * glide(k, 420, 240, 40) * fall(k, 60))
    save("rattle", out, 0.6)
    out = np.zeros(int(0.4 * RATE))
    for i in range(4):
        k = secs(0.2)
        place(out, i * 0.055, sum(np.sin(2 * np.pi * f * k) for f in (4100, 5230, 6890)) * fall(k, 26) * rng.uniform(0.5, 1))
    save("jingle", out, 0.4)
    # In, with a rattle at the back of the throat; out, with a whistle.
    t = secs(1.35)
    save("snore-in", hiss(t), 0.1)
    flap = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(27 + 6 * t) / RATE))
    inhale = np.tanh(2 * (voice(t, 74 + 16 * t, 700, (300, 760)) / 2 + low(hiss(t), 900)) * (0.3 + 0.7 * low(flap, 300))) * np.sin(np.pi * t / 1.35) ** 0.8
    u = secs(1.15)
    exhale = (0.5 * low(hiss(u), 700) + 0.12 * np.sin(2 * np.pi * np.cumsum(880 - 260 * u) / RATE)) * np.sin(np.pi * u / 1.15) ** 1.2
    out = np.zeros(int(2.65 * RATE))
    place(out, 0, inhale), place(out, 1.45, exhale * 0.7)
    save("snore", out, 0.8)
    (OUT / "snore-in.mp3").unlink()
    t = secs(0.5)
    save("stir", voice(t, 112 - 26 * t, 700, (380, 820)) * np.sin(np.pi * t / 0.5) ** 0.7, 0.6)
    # A few words from the parents, by tune alone.
    t = secs(0.42)
    save("mom-hm", voice(t, 225 + 95 * (t / 0.42) ** 2, 1500, (420, 1000)) * np.sin(np.pi * t / 0.42) ** 0.5, 0.7)
    save("dad-hm", voice(t, 112 + 48 * (t / 0.42) ** 2, 900, (380, 840)) * np.sin(np.pi * t / 0.42) ** 0.5, 0.75)
    out = np.zeros(int(1.0 * RATE))
    for at, n, f, v in ((0, 0.2, 150, (560, 980)), (0.2, 0.16, 128, (380, 840)), (0.42, 0.5, 172, (620, 1100))):
        k = secs(n)
        place(out, at, voice(k, f * (1 - 0.25 * k / n), 1100, v) * np.sin(np.pi * k / n) ** 0.5)
    save("dad-wakes", np.tanh(out / np.abs(out).max() * 2), 0.85)
    # Talking in his sleep: five syllables with his mouth shut.
    out = np.zeros(int(1.5 * RATE))
    for at, n, f, v in ((0, 0.22, 104, (330, 700)), (0.24, 0.17, 118, (420, 900)), (0.46, 0.26, 96, (300, 640)), (0.78, 0.16, 110, (400, 820)), (0.97, 0.42, 88, (320, 680))):
        k = secs(n)
        place(out, at, voice(k, f * (1 + 0.05 * np.sin(np.pi * k / n)), 420, v) * np.sin(np.pi * k / n) ** 0.6)
    save("dad-mumble", low(out, 900), 0.6)
    out = np.zeros(int(0.85 * RATE))
    for i in range(4):
        k = secs(0.1)
        place(out, 0.02 + i * 0.19, (high(low(hiss(k), 5200), 900) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 70 * k)))) * fall(k, 30 if i else 18))
    save("munch", out, 0.5)
    out = np.zeros(int(0.7 * RATE))
    for i in range(4):
        k = secs(0.12)
        place(out, i * 0.14, voice(k, (520 - 34 * i) * (1 + 0.25 * np.sin(np.pi * k / 0.12)), 2600, (900, 2300)) * np.sin(np.pi * k / 0.12))
    save("giggle", out, 0.45)
    t = secs(0.16)
    bark = np.tanh(3 * voice(t, 420 - 900 * t, 1800, (700, 1400)) / 4) * fall(t, 12) * rise(t, 0.006)
    out = np.zeros(int(0.5 * RATE))
    place(out, 0, bark), place(out, 0.22, bark * 0.8)
    save("dog", low(out, 1700), 0.5)
    t = secs(0.8)
    save("dog-happy", voice(t, 240 + 90 * np.sin(np.pi * t / 0.8), 1300, (500, 1200)) * np.sin(np.pi * t / 0.8), 0.5)
    # Slippers: a flat pat, and the heel coming up after it.
    out = np.zeros(int(0.24 * RATE))
    k = secs(0.09)
    place(out, 0, low(hiss(k), 1300) * fall(k, 48) + 0.8 * glide(k, 170, 90, 40) * fall(k, 50))
    place(out, 0.11, 0.4 * (low(hiss(k), 2600) - low(hiss(k), 700)) * fall(k, 60))
    save("slipper", out, 0.6)
    t = secs(0.26)
    save("dad-step", glide(t, 96, 44, 22) * fall(t, 16) + 0.5 * low(hiss(t), 420) * fall(t, 30), 0.85)
    out = np.zeros(int(0.42 * RATE))
    k = secs(0.2)
    place(out, 0, glide(k, 74, 46, 24) * fall(k, 17) * rise(k, 0.006)), place(out, 0.17, 0.8 * glide(k, 66, 42, 24) * fall(k, 19) * rise(k, 0.006))
    save("heart", out, 0.9)
    t = secs(0.045)
    save("tick", (np.sin(2 * np.pi * 1450 * t) + 0.5 * np.sin(2 * np.pi * 2210 * t)) * fall(t, 95) * rise(t, 0.001), 0.5)
    t = secs(0.62)
    save("phew", (high(low(hiss(t), 2600), 500) * 0.8 + 0.5 * voice(t, 330 - 150 * t / 0.62, 1500, (480, 900)) / 4) * np.sin(np.pi * np.minimum(1, t / 0.62) ** 0.6), 0.55)
    t = secs(0.24)
    save("hide", high(low(hiss(t), 2200), 400) * np.sin(np.pi * t / 0.24) ** 1.5, 0.45)
    save("peek", chime((76, 81, 88), 0.07, 0.5, 6), 0.6)
    t = secs(0.06)
    save("move", bell(t, hz(84), 50) * rise(t, 0.001), 0.4)
    save("confirm", chime((79, 86), 0.06, 0.22, 12), 0.6)
    # Caught: a gasp, and a fall down the stairs of a scale.
    out = np.zeros(int(1.9 * RATE))
    k = secs(0.28)
    place(out, 0, 0.6 * high(low(hiss(k), 3800), 800) * (k / 0.28) ** 2)
    for i, n in enumerate((67, 66, 65, 64)):
        long = 0.85 if i == 3 else 0.2
        k = secs(long)
        wah = hz(n - 12) * (1 + 0.012 * np.sin(2 * np.pi * 6 * k) * (i == 3))
        place(out, 0.34 + i * 0.23, 0.55 * low(np.sign(np.sin(2 * np.pi * np.cumsum(wah * np.ones(len(k))) / RATE)), 1500) * np.sin(np.pi * np.minimum(1, k / long)) ** 0.4)
    save("caught", out, 0.7)
    save("win", chime((72, 76, 79, 84, 79, 84, 88, 91), 0.1, 1.0, 4), 0.7)


def night():
    """A music box, winding down over the title."""
    s = Song(76, 8)
    for bar, (root, minor) in enumerate(((48, 0), (45, 1), (41, 0), (43, 0), (48, 0), (40, 1), (41, 0), (43, 0))):
        notes = triad(root + 24, minor)
        for i in range(8):
            s.put(bar * 4 + i * 0.5, pluck(notes[(0, 2, 1, 2)[i % 4]], 1.1), 0.12, 0.35 if i % 2 else -0.35)
        s.put(bar * 4, bass(root, 3.4 * s.beat), 0.16)
    line = [(79, 1.5), (81, .5), (79, 1), (76, 1), (84, 2), (83, 1), (81, 1), (81, 1.5), (84, .5), (81, 1), (77, 1), (79, 3), (0, 1),
            (79, 1.5), (81, .5), (79, 1), (76, 1), (88, 2), (86, 1), (83, 1), (81, 1), (84, 1), (86, 1), (81, 1), (83, 1), (81, .5), (79, .5), (74, 2)]
    tune(s, line, 0, lambda n, l: pluck(n, max(1.2, l)), 0.34)
    s.save("night")


def sneak():
    """Plucked strings on tiptoe, with a great deal of air in it."""
    s = Song(104, 16)
    roots = [(45, 1), (45, 1), (41, 0), (40, 0), (45, 1), (50, 1), (40, 0), (45, 1)] * 2
    for bar, (root, minor) in enumerate(roots):
        b = bar * 4
        for at, step in ((0, 0), (1, 7), (2, 12), (3, 7)):
            s.put(b + at, bass(root - 12 + step, 0.17), 0.5)
        third = root + 12 + (3 if minor else 4)
        for at in (0.5, 1.5, 2.5, 3.5):
            for n in (third, root + 19):
                s.put(b + at, pluck(n, 0.16) * fall(secs(0.16), 12), 0.1, -0.3)
        for q in range(4):
            s.put(b + q + 0.5, hat(), 0.05, 0.4)
    a = [(69, .5), (0, .5), (72, .5), (0, .5), (76, .5), (75, .5), (76, 1), (0, 1), (74, .5), (72, .5), (71, .5), (72, .5), (0, 1),
         (69, .5), (0, .5), (72, .5), (0, .5), (77, .5), (76, .5), (77, 1), (76, .5), (74, .5), (71, .5), (68, .5), (69, 1), (0, 1),
         (81, .5), (0, .5), (76, .5), (0, .5), (72, .5), (71, .5), (72, 1), (77, .5), (0, .5), (74, .5), (0, .5), (69, 1), (0, 1),
         (68, .5), (71, .5), (74, .5), (76, .5), (77, .5), (76, .5), (74, .5), (71, .5), (69, 1), (0, .5), (69, .5), (69, 1), (0, 1)]
    tune(s, a, 0, lambda n, l: pluck(n, 0.28) * fall(secs(0.28), 5), 0.3, 0.15)
    tune(s, a, 32, lambda n, l: pluck(n + 12, 0.4), 0.17, 0.3)
    tune(s, a, 32, lambda n, l: pluck(n, 0.28) * fall(secs(0.28), 5), 0.22, -0.1)
    s.save("sneak")


def visitors():
    """Whoever turns up later in the month. Made last, so that all the noise
    above stays as it was."""
    # Dustin: a motor that never quite settles, a voice made of beeps, and the
    # sofa again.
    t = secs(2.0)
    motor = sum(np.sin(2 * np.pi * f * t) / k for k, f in ((1, 112), (2, 224), (2.4, 336.5), (5, 448), (7, 897)))
    air = low(hiss(t), 1500)
    # Its end runs into its beginning, so that it can go round for ever.
    air = air * (1 - np.clip((t - 1.8) / 0.2, 0, 1)) + np.roll(air, -int(1.8 * RATE)) * np.clip((t - 1.8) / 0.2, 0, 1)
    save("hum", motor * (1 + 0.12 * np.sin(2 * np.pi * 3 * t)) + 1.6 * air, 0.32, fade=False)
    out = np.zeros(int(0.62 * RATE))
    for i, n in enumerate((79, 72, 76, 84)):
        k = secs(0.11)
        place(out, i * 0.13, low(np.sign(np.sin(2 * np.pi * hz(n) * k)), 2600) * np.minimum(1, (0.11 - k) * 60) * rise(k, 0.004))
    save("robot", out, 0.4)
    t = secs(0.16)
    save("bonk", glide(t, 210, 120, 40) * fall(t, 30) + 0.4 * low(hiss(t), 900) * fall(t, 60), 0.6)
    t = secs(0.2)
    save("hop", np.sin(2 * np.pi * np.cumsum(320 + 900 * t / 0.2) / RATE) * np.sin(np.pi * t / 0.2) ** 1.5, 0.45)


def grandma():
    # Two needles, clicking; what she says when she sees a child, and what she
    # gives it; and how she sleeps, and wakes.
    out = np.zeros(int(0.2 * RATE))
    for at, f in ((0, 2900), (0.1, 3350)):
        k = secs(0.05)
        place(out, at, (np.sin(2 * np.pi * f * k) + 0.6 * np.sin(2 * np.pi * f * 1.73 * k)) * fall(k, 120) * rise(k, 0.0008))
    save("needles", out, 0.4)
    t = secs(0.75)
    save("nan-oh", voice(t, 330 + 260 * np.sin(np.pi * np.minimum(1, t / 0.5)) ** 2 + 9 * np.sin(2 * np.pi * 6.5 * t), 1700, (420, 900)) * np.sin(np.pi * np.minimum(1, t / 0.75)) ** 0.5, 0.6)
    out = np.zeros(int(0.8 * RATE))
    k = secs(0.34)
    place(out, 0, voice(k, 290 + 120 * k / 0.34, 1200, (330, 1000)) * (k / 0.34) ** 1.5)
    k = secs(0.05)
    place(out, 0.35, 1.6 * high(hiss(k), 1800) * fall(k, 70) * rise(k, 0.001))
    k = secs(0.36)
    place(out, 0.39, voice(k, 420 - 170 * k / 0.36, 1900, (760, 1300)) * np.sin(np.pi * np.minimum(1, k / 0.36)) ** 0.6)
    save("nan-kiss", out, 0.75)
    out = np.zeros(int(2.4 * RATE))
    k = secs(1.0)
    place(out, 0, 0.5 * low(hiss(k), 900) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 27 * k))) * np.sin(np.pi * k) ** 1.2)
    k = secs(1.1)
    place(out, 1.15, 0.3 * np.sin(2 * np.pi * np.cumsum(1250 + 420 * np.sin(np.pi * k / 1.1) ** 2 + 12 * np.sin(2 * np.pi * 9 * k)) / RATE) * np.sin(np.pi * k / 1.1) ** 1.3)
    save("nan-snore", out, 0.5)
    t = secs(0.42)
    save("nan-wakes", low(hiss(t), 1100) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (38 + 60 * t) * t))) * np.sin(np.pi * t / 0.42) ** 0.7, 0.5)


def rabbits():
    # A baby monitor: Mom, through a great deal of static; and off, and on.
    t = secs(0.95)
    crackle = np.where(np.abs(hiss(t)) > 0.93, hiss(t), 0) * 1.6 + 0.35 * hiss(t)
    out = np.zeros(int(0.95 * RATE))
    for at, n, f, v in ((0.2, 0.18, 250, (620, 1500)), (0.4, 0.14, 215, (420, 1100)), (0.57, 0.3, 290, (700, 1700))):
        k = secs(n)
        place(out, at, voice(k, f * (1 + 0.12 * np.sin(np.pi * k / n)), 2600, v) * np.sin(np.pi * k / n) ** 0.5)
    gate = np.clip(np.minimum(t * 60, (0.95 - t) * 30), 0, 1)
    save("krrk", np.tanh(1.8 * (high(low(out, 2300), 500) + 0.5 * high(low(crackle, 4200), 900))) * gate, 0.6)
    save("radio-off", chime((79, 67), 0.1, 0.3, 12), 0.5)
    save("radio-on", chime((67, 79), 0.1, 0.3, 12), 0.5)


def fuses():
    # Carols from a music box that runs out of electricity; what that sounds
    # like; somebody at the fuse box; lights, for a moment; and a torch.
    beat, out = 0.118, np.zeros(int(1.75 * RATE))
    line = ((79, 1.5), (77, .5), (76, 1), (74, 1), (72, 1), (74, 1), (76, 1), (72, 1), (74, .5), (76, .5), (77, .5), (74, .5), (76, 1.5), (74, .5), (72, 2))
    at = 0.0
    for n, long in line:
        if at < 1.7:
            for k, gain in ((n, 1.0), (n + 12, 0.45), (n - 12, 0.35)):
                place(out, at, gain * bell(secs(0.5), hz(k), 9) * rise(secs(0.5)))
        at += long * beat
    save("carol", out, 0.6)
    t = secs(1.15)
    zap = np.sign(np.sin(2 * np.pi * 118 * t)) * (0.6 + 0.4 * hiss(t)) * np.where(t < 0.24, 1, 0) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 31 * t)))
    down = np.where(t > 0.2, np.sin(2 * np.pi * np.cumsum(60 + 620 * np.exp(-np.maximum(0, t - 0.2) * 4.2)) / RATE) * np.exp(-np.maximum(0, t - 0.2) * 3.4), 0)
    pop = np.zeros(len(t))
    k = secs(0.12)
    place(pop, 0.2, glide(k, 300, 60, 50) * fall(k, 26))
    save("bzzt", low(zap, 4200) + 0.75 * np.tanh(1.6 * down) + 1.4 * pop, 0.8)
    t = secs(1.9)
    grow = (t / 1.9) ** 1.8
    hum = sum(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * grow)) / RATE) / k for k, f in ((1, 100), (1.6, 200), (2.2, 301), (3, 600), (4.5, 1210)))
    clicks = np.zeros(len(t))
    for at, f in ((0.18, 1900), (0.42, 1500), (0.7, 2100), (1.02, 1700)):
        k = secs(0.04)
        place(clicks, at, np.sin(2 * np.pi * f * k) * fall(k, 150) + 0.6 * high(hiss(k), 3000) * fall(k, 200))
    save("fuse", hum * (0.08 + 0.92 * grow) * (1 + 0.25 * grow * np.sign(np.sin(2 * np.pi * 24 * t))) + 1.5 * clicks, 0.6)
    out = chime((72, 76, 79, 84), 0.045, 0.9, 4.5)
    k = secs(0.9)
    place(out, 0.1, 0.5 * sum(np.sin(2 * np.pi * hz(n) * k) for n in (60, 67, 72, 76)) * fall(k, 3) * rise(k, 0.01))
    save("lights", out, 0.7)
    t = secs(0.07)
    save("click", np.sin(2 * np.pi * 2300 * t) * fall(t, 160) + 0.5 * np.roll(np.sin(2 * np.pi * 1500 * t) * fall(t, 200), int(0.02 * RATE)), 0.5)


def yule():
    # Santa, who asks as he laughs, and hums at his work; bells on his socks;
    # what comes down a chimney; presents picked up, and presents from nowhere.
    out = np.zeros(int(0.62 * RATE))
    for at, n, f, up in ((0, 0.2, 118, -0.1), (0.25, 0.34, 128, 0.42)):
        k = secs(n)
        place(out, at, voice(k, f * (1 + up * (k / n) ** 1.5), 950, (430, 760)) * np.sin(np.pi * k / n) ** 0.5 + 0.25 * low(hiss(k), 700) * fall(k, 30))
    save("santa-ho", out, 0.8)
    out = np.zeros(int(1.9 * RATE))
    for at, n, m in ((0, 0.24, 52), (0.26, 0.24, 52), (0.52, 0.5, 52), (1.06, 0.2, 55), (1.28, 0.2, 48), (1.5, 0.36, 50)):
        k = secs(n)
        place(out, at, voice(k, hz(m) * (1 + 0.008 * np.sin(2 * np.pi * 5 * k)), 380, (300, 620)) * np.sin(np.pi * k / n) ** 0.4)
    save("santa-hum", low(out, 800), 0.6)
    out = np.zeros(int(0.42 * RATE))
    for i, f in enumerate((5200, 6350, 5750, 7100, 6000)):
        k = secs(0.2)
        place(out, i * 0.024 + rng.uniform(0, 0.012), sum(np.sin(2 * np.pi * f * r * k) for r in (1, 1.51, 2.09)) * fall(k, 30) * rng.uniform(0.4, 1))
    save("bells", out, 0.34)
    # A scrape, a rumble, a thump, and soot settling.
    t = secs(2.0)
    scrape = low(hiss(t), 900) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (17 + 9 * t) * t))) * np.clip(t * 3, 0, 1) * np.where(t < 0.86, 1, 0)
    thump = np.zeros(len(t))
    k = secs(0.6)
    place(thump, 0.86, 1.8 * glide(k, 120, 36, 9) * fall(k, 7) + 0.9 * low(hiss(k), 1100) * fall(k, 9))
    k = secs(0.5)
    for i in range(6):
        place(thump, 1.1 + i * 0.09 + rng.uniform(0, 0.04), 0.25 * high(low(hiss(secs(0.05)), 4000), 1200) * fall(secs(0.05), 70))
    save("chimney", np.tanh(1.4 * (scrape * 0.7 + thump)), 0.85)
    save("pick", chime((72, 79), 0.055, 0.25, 11), 0.5)
    out = np.zeros(int(1.5 * RATE))
    for i, n in enumerate((79, 83, 86, 91, 95, 98, 103)):
        k = secs(1.0)
        place(out, i * 0.05, bell(k, hz(n), 5) * rise(k, 0.002) * (1 - i * 0.07))
    save("magic", out, 0.5)


def morning():
    """We wish you a merry Christmas, on a music box, with everybody awake."""
    s = Song(152, 16)
    beat3 = [(48, 0), (53, 0), (50, 0), (55, 0), (52, 1), (57, 1), (53, 0), (48, 0), (48, 0), (55, 0), (50, 0), (55, 0), (48, 0), (53, 0), (55, 0), (48, 0)]
    line = [(67, 1), (72, 1), (72, .5), (74, .5), (72, .5), (71, .5), (69, 1), (69, 1), (69, 1), (74, 1), (74, .5), (76, .5), (74, .5), (72, .5), (71, 1), (67, 1), (67, 1),
            (76, 1), (76, .5), (77, .5), (76, .5), (74, .5), (72, 1), (69, 1), (67, .5), (67, .5), (69, 1), (74, 1), (71, 1), (72, 2), (67, 1),
            (72, 1), (72, 1), (72, 1), (71, 2), (71, 1), (72, 1), (71, 1), (69, 1), (67, 2), (74, 1), (76, 1), (74, 1), (72, 1), (79, 1), (67, 1), (67, .5), (67, .5), (69, 1), (74, 1), (71, 1), (72, 3)]
    # In three, a bar at a time, with a beat before the first.
    bars = [48, 53, 50, 55, 52, 57, 55, 48, 48, 55, 50, 55, 48, 55, 53, 48]
    for bar, root in enumerate(bars):
        b = 1 + bar * 3
        s.put(b, bass(root, 0.9 * s.beat * 2), 0.3)
        minor = root in (52, 57, 50)
        for q in (1, 2):
            for n in triad(root + 12, minor):
                s.put(b + q, pluck(n, 0.3) * fall(secs(0.3), 7), 0.11, 0.3 if q == 1 else -0.3)
    at = 0.0
    for n, long in line:
        k = max(0.8, long * s.beat * 1.6)
        s.put(at, bell(secs(k), hz(n + 12), 4) * rise(secs(k), 0.002), 0.24, 0.12)
        s.put(at, pluck(n, k), 0.26, -0.12)
        at += long
    s.save("morning")


def tricks():
    # A duck on its way, with a wobble; socks on a floor; and the smallest
    # violin in the world.
    t = secs(0.42)
    k = t / 0.42
    save("toss", 0.8 * high(low(hiss(t), 2600), 500) * np.sin(np.pi * k) ** 1.4 + 0.6 * np.sin(2 * np.pi * np.cumsum(420 + 620 * np.sin(np.pi * k) + 60 * np.sin(2 * np.pi * 16 * t)) / RATE) * np.sin(np.pi * k) ** 1.5, 0.45)
    t = secs(0.95)
    k = t / 0.95
    air = np.zeros(len(t))
    noise = hiss(t)
    for i in range(12):
        near = np.exp(-((k - i / 11) * 11) ** 2)
        air += (low(noise, 3400 - 210 * i) - low(noise, 700 - 30 * i)) * near
    save("slide", air * rise(t, 0.05) * (1 - k) ** 1.1 * (1 + 0.12 * np.sin(2 * np.pi * 23 * t)), 0.42)
    out = np.zeros(int(2.0 * RATE))
    for at, n, a, b in ((0, 0.44, 76, 75.6), (0.42, 0.44, 74, 73.6), (0.84, 1.1, 71.4, 72)):
        k = secs(n + 0.06)
        pitch = hz(a + (b - a) * np.minimum(1, k / 0.12)) * (1 + 0.011 * np.sin(2 * np.pi * 6.2 * k) * np.minimum(1, k * 5))
        phase = np.cumsum(pitch) / RATE
        bow = sum(np.sin(2 * np.pi * phase * h) / h ** 1.15 for h in range(1, 14))
        place(out, at, (low(bow, 4200) + 0.05 * high(hiss(k), 2500)) * rise(k, 0.05) * np.minimum(1, (n + 0.06 - k) * 14) * (0.75 + 0.25 * np.sin(np.pi * k / n)))
    save("please", out, 0.5)


# What the sneaking goes over, a bar each: the root, and whether it is minor.
TIPTOE = [(45, 1), (45, 1), (41, 0), (40, 0), (45, 1), (50, 1), (40, 0), (45, 1)] * 2


def bow(note, n, bright=1500):
    """A few cellos, short, or shivering for as long as it takes."""
    t = secs(n)
    x = sum(2 * ((t * hz(note) * d + k * 0.37) % 1) - 1 for k, d in enumerate((0.994, 1.0, 1.006)))
    return low(x, bright) / 3 * rise(t, 0.012) * np.minimum(1, (n - t) * 30)


def tense():
    """Runs in step with sneak(), twice as often, and is turned up as things get
    worse. What matters of it is high enough for the speaker of a phone."""
    s = Song(104, 8)
    for bar, (root, minor) in enumerate(TIPTOE[:8]):
        b = bar * 4
        # Hurrying along on one note, and stumbling over the last beat.
        for i in range(16):
            if i % 4 == 1:
                continue
            up = {12: 12, 14: 13 if root == 40 else 12, 15: 11 if root == 40 else 10}.get(i, 0)
            for n, much in ((root + up, 0.5), (root - 12 + up, 0.2)):
                s.put(b + i / 4, bow(n, 0.13, 1500) * fall(secs(0.13), 7), much if i % 4 == 0 else 0.65 * much, -0.2)
        # A clock, and something large, breathing.
        for i in range(8):
            k = secs(0.04)
            s.put(b + i / 2, np.sin(2 * np.pi * (2300 if i % 2 else 1750) * k) * fall(k, 130), 0.16, 0.45)
        for at, much in ((0, 1.0), (0.5, 0.6), (2, 0.8)):
            s.put(b + at, low(kick(), 160), 0.45 * much)
        # Half a tone too close together, and higher every other bar.
        long = 4 * s.beat
        t = secs(long)
        third = root + 24 + (3 if minor else 4)
        shiver = (0.55 + 0.45 * np.sin(2 * np.pi * 11.5 * t)) * np.minimum(1, np.minimum(t * 3, (long - t) * 6))
        for n, pan in ((third + 12 * (bar % 4 > 1), 0.4), (third + 11 + 12 * (bar % 4 > 1), -0.4)):
            s.put(b, bow(n, long, 2600) * shiver, 0.15, pan)
    s.save("tense", 2)


def eve():
    """The same on tiptoe in the snow: a song that everybody knows, in the wrong
    key for it, and somebody else's bells."""
    s = Song(104, 16)
    for bar, (root, minor) in enumerate(TIPTOE):
        b = bar * 4
        for at, step in ((0, 0), (1, 7), (2, 12), (3, 7)):
            s.put(b + at, bass(root - 12 + step, 0.17), 0.5)
        third = root + 12 + (3 if minor else 4)
        for at in (0.5, 1.5, 2.5, 3.5):
            for n in (third, root + 19):
                s.put(b + at, pluck(n, 0.16) * fall(secs(0.16), 12), 0.1, -0.3)
        for i in range(8):
            k = secs(0.16)
            ring = sum(np.sin(2 * np.pi * f * k + f) for f in (5150, 6420, 7300, 8230)) * fall(k, 24)
            s.put(b + i / 2, ring, (0.035 if i % 2 else 0.06), 0.35)
    a = [(72, 1), (72, 1), (72, 1), (0, 1), (72, 1), (72, 1), (72, 1), (0, 1), (72, 1), (77, 1), (69, 1), (71, 1), (68, 2), (0, 2),
         (72, 1), (72, 1), (72, 1), (72, 1), (74, 1), (74, 1), (74, .5), (72, .5), (71, 1), (71, 1), (71, 1), (72, 1), (71, 1), (69, 2), (76, 1), (0, 1)]
    tune(s, a, 0, lambda n, l: pluck(n, 0.28) * fall(secs(0.28), 5), 0.34, 0.15)
    tune(s, a, 32, lambda n, l: pluck(n + 12, 0.5), 0.2, 0.3)
    tune(s, a, 32, lambda n, l: pluck(n, 0.28) * fall(secs(0.28), 5), 0.24, -0.1)
    s.save("eve", 3)


def yawns():
    # Hers, and his. Up, and a long way down.
    for name, long, top, floor, vowel in (("mom", 1.5, 390, 190, (640, 1050)), ("dad", 1.7, 205, 92, (520, 900))):
        t = secs(long)
        k = t / long
        pitch = floor + (top - floor) * np.sin(np.pi * np.minimum(1, k * 1.25)) ** 1.3 * (1 + 0.02 * np.sin(2 * np.pi * 6 * t))
        air = low(hiss(t), 2200) * np.where(k < 0.25, np.sin(np.pi * np.minimum(1, k / 0.25)) ** 1.5, 0.25 * (1 - k))
        save(f"{name}-yawn", voice(t, pitch, 1100, vowel) / 9 * np.clip((k - 0.16) * 6, 0, 1) * (1 - k) ** 0.8 + 0.3 * air, 0.6)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    effects(), night(), sneak(), visitors(), grandma(), rabbits(), fuses(), yule(), morning(), tricks(), tense(), eve(), yawns()
