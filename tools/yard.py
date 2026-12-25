"""What lies outside: a garden deep in snow, and the neighbours, who have more
lights than anybody needs."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from glb import BLOCK, Paint
from house import DEEP, WIDE
from toy import Toy, star

# How much of it there is: as far as any camera looks.
WEST, NORTH, EAST, SOUTH = -9.0, -27.0, 24.0, 14.5
FINE = 14  # Pixels to a metre of snow.
FENCE = -8.6
WALL = 0.1

# x, z and how tall.
FIRS = [(-1.6, -5.2, 2.5), (5.9, -6.2, 3.1), (-4.4, -9.6, 4.4), (0.2, -10.6, 3.7), (3.1, -12.4, 4.8), (9.6, -10.3, 4.2), (11.2, -5.4, 2.3), (16.9, -5.6, 3.3), (15.2, -10.9, 4.6), (18.4, -12.0, 5.2),
        (21.0, -8.0, 4.2), (-7.4, -6.4, 3.6), (-2.6, 1.6, 2.6), (-2.2, 8.8, 3.2), (17.4, 1.2, 2.8), (17.9, 7.4, 3.3)]
SNOWMAN = (8.35, -5.1)
LAMP = (6.7, -9.6)
# x, z, how wide, how deep, how high up to the roof, and the colour.
NEIGHBOURS = [(-0.9, -17.8, 6.4, 5.0, 3.0, "red"), (8.0, -19.2, 6.0, 5.0, 3.4, "blue"), (16.6, -18.0, 6.6, 5.0, 2.9, "ochre")]


def smooth(size, seed, spread):
    """Soft noise, -1 to 1, about `spread` pixels across."""
    rng = np.random.default_rng(seed)
    small = rng.standard_normal((max(3, round(size[1] / spread)) + 3, max(3, round(size[0] / spread)) + 3))
    big = np.asarray(Image.fromarray(small.astype("float32"), "F").resize(size, Image.BICUBIC))
    return big / np.abs(big).max()


# Snow, and snow in the shade: by the light of the moon, and the morning after.
NIGHT = ((128, 146, 206), (44, 54, 108))
DAY = ((244, 248, 255), (140, 160, 214))


def ground(w, h, lit_by=NIGHT):
    """Snow from above, blue where it is hollow, with shade under the trees and
    the footsteps of whoever built the snowman."""
    size = (round(w * FINE), round(h * FINE))
    # Its first corner is a square further in.
    at = lambda x, z: ((x - WEST) * FINE + BLOCK, (z - NORTH) * FINE + BLOCK)
    lit = 0.9 + 0.07 * smooth(size, 3, 46) + 0.05 * smooth(size, 5, 17)
    shade = Image.new("L", size, 0)
    d = ImageDraw.Draw(shade)
    blot = lambda x, z, r, much, squash=0.8: d.ellipse((*at(x - r, z - r * squash), *at(x + r, z + r * squash)), fill=much)
    for x, z, high in FIRS:
        blot(x, z, high * 0.42, 150)
    blot(*SNOWMAN, 0.75, 130)
    for x, z, wide, deep, *_ in NEIGHBOURS:
        d.rectangle((*at(x - wide / 2 - 0.4, z - deep / 2), *at(x + wide / 2 + 0.4, z + deep / 2 + 0.7)), fill=150)
    d.rectangle((*at(-0.8, -0.8), *at(WIDE + 0.8, DEEP + 0.6)), fill=120)
    d.rectangle((*at(WEST - 1, FENCE - 0.1), *at(EAST + 1, FENCE + 0.45)), fill=70)
    # The road the neighbours live on.
    road = [(WEST - 1, -14.2), (2, -13.7), (12, -13.9), (EAST + 1, -13.4)]
    d.line([at(*p) for p in road], fill=60, width=round(1.9 * FINE), joint="curve")
    shade = shade.filter(ImageFilter.GaussianBlur(0.32 * FINE))
    d = ImageDraw.Draw(shade)
    for off in (-0.5, -0.32, 0.32, 0.5):
        d.line([at(x, z + off) for x, z in road], fill=110, width=2, joint="curve")
    # Three of them, from the gate, round and round, and off again.
    rng = random.Random(4)
    walks = [[(4.2, FENCE), (5.6, -7.2), (7.4, -6.3), (9.4, -5.9), (9.7, -4.5), (8.2, -3.9), (7.0, -4.8), (7.4, -6.0), (9.0, -6.3), (10.2, -4.6), (8.6, -3.4)],
             [(4.5, FENCE), (4.9, -7.0), (3.4, -5.6), (1.0, -4.9), (0.2, -6.4), (1.6, -7.4), (3.6, -7.3), (4.4, FENCE)],
             [(12.6, FENCE), (13.4, -6.6), (13.0, -4.6), (14.2, -3.4), (15.8, -4.4), (14.9, -6.4), (13.0, -7.2), (12.4, FENCE)]]
    for walk in walks:
        side = 1
        for a, b in zip(walk, walk[1:]):
            long, along = math.dist(a, b), math.atan2(b[1] - a[1], b[0] - a[0])
            for k in range(int(long / 0.36)):
                t = k * 0.36 / long
                side = -side
                x, z = a[0] + (b[0] - a[0]) * t - math.sin(along) * 0.1 * side + rng.uniform(-0.04, 0.04), a[1] + (b[1] - a[1]) * t + math.cos(along) * 0.1 * side + rng.uniform(-0.04, 0.04)
                blot(x, z, 0.075, 95, 1.0)
    deep = np.asarray(shade.filter(ImageFilter.GaussianBlur(0.5)), "float32")[..., None] / 255
    white, blue = (np.array(c, "float32") for c in lit_by)
    out = (white * (1 - deep) + blue * deep) * lit[..., None]
    # Here and there a crystal catches the moon.
    out[np.random.default_rng(9).random(size[::-1]) > 0.9975] = (225, 235, 255)
    return Image.fromarray(np.clip(out, 0, 255).astype("uint8"))


PAINT = {
    "ground": Paint("#8092ce", 0.95, cloth=ground, fine=FINE),
    "snow": Paint("#a9bbec", 0.95), "cap": Paint("#dfe8ff", 0.95), "fir": Paint("#235f58", 0.95), "fir-d": Paint("#1a4a4c", 0.95), "bark": Paint("#4e3a3c", 0.95),
    "fence": Paint("#64506a", 0.95), "red": Paint("#b8473f", 0.9), "blue": Paint("#4f78b5", 0.9), "ochre": Paint("#cf9440", 0.9), "trim": Paint("#f3ead8", 0.9), "roof": Paint("#4d3d4c", 0.95),
    "door": Paint("#3b6b52", 0.8), "iron": Paint("#2c2c3e", 0.6), "coal": Paint("#23202c", 0.8), "carrot": Paint("#ff8a35", 0.8), "scarf": Paint("#e2434b", 0.95), "scarf-d": Paint("#f6efe0", 0.95),
    # They are not at home to a power cut.
    "window": Paint("#ffd98c", 0.8, "#ffb54a", 1.5), "lamp": Paint("#ffe7b0", 0.8, "#ffc565", 2.6),
    "lit-r": Paint("#ff6a5a", 0.5, "#ff4a3c", 2.2), "lit-g": Paint("#6fe08a", 0.5, "#45e070", 1.8), "lit-y": Paint("#ffe08a", 0.5, "#ffc24a", 2.2), "lit-b": Paint("#7ab8ff", 0.5, "#4a9cff", 2.2),
}


# The same by day.
MORNING = PAINT | {
    "ground": Paint("#e4ecff", 0.95, cloth=lambda w, h: ground(w, h, DAY), fine=FINE),
    "snow": Paint("#f6faff", 0.95), "fir": Paint("#358a66", 0.95), "fir-d": Paint("#2a7058", 0.95), "bark": Paint("#7a5238", 0.95), "fence": Paint("#a57b5c", 0.95),
    "window": Paint("#ffe6ae", 0.8, "#ffc56a", 0.5), "lamp": Paint("#fff4d6", 0.8),
}


def shade(p, n):
    return 0.5 * max(0.0, -n[1]) + 0.16 * max(0.0, -n[2])


def high(x, z):
    """How high the snow lies: in drifts against the house, and otherwise in
    soft waves."""
    wave = 0.5 * math.sin(x * 0.9 + z * 0.35) + 0.5 * math.sin(z * 0.8 - x * 0.45 + 2.0)
    out = math.hypot(max(-x, x - WIDE, 0.0), max(-z, z - DEEP, 0.0))
    drift = math.exp(-((out / 0.55) ** 2)) * (0.27 + 0.13 * math.sin(x * 2.1 + z * 1.7))
    return -0.16 + wave * 0.12 * min(1.0, out / 2.0) + drift


def snow(m):
    """The ground, with a hole in it for the house."""
    near = lambda a, b, step: [a + (b - a) * k / round((b - a) / step) for k in range(round((b - a) / step))]
    xs = near(WEST, -1.4, 1.3) + [-1.4, -0.9, -0.5] + near(-WALL, WIDE + WALL, 0.95) + [WIDE + WALL, WIDE + 0.5, WIDE + 0.9, WIDE + 1.4] + near(17.8, EAST, 1.3) + [EAST]
    zs = near(NORTH, -8.0, 1.6) + near(-8.0, -1.4, 0.95) + [-1.4, -0.9, -0.5] + near(-WALL, DEEP + WALL, 0.95) + [DEEP + WALL, DEEP + 0.5, DEEP + 0.9, DEEP + 1.6, SOUTH]
    points = [(x, high(x, z), z) for z in zs for x in xs]
    wide, tris = len(xs), []
    for r in range(len(zs) - 1):
        for c in range(wide - 1):
            if -WALL - 0.01 < xs[c] < WIDE and -WALL - 0.01 < zs[r] < DEEP:
                continue
            a, b = r * wide + c, (r + 1) * wide + c
            tris += [(a, b, b + 1), (a, b + 1, a + 1)]
    m.skin("ground", points, tris, uv=[(x - WEST, z - NORTH) for x, _, z in points])


def fir(m, x, z, tall, rng, tiers=4, n=9):
    """Green underneath, and white wherever the snow could settle."""
    y, turn = high(x, z) - 0.05, rng.uniform(0, 1)
    m.lathe("bark", (x, y, z), [(tall * 0.035, tall * 0.2), (tall * 0.05, 0.0)], n=5)
    for i in range(tiers):
        k = i / tiers
        low, up, r = tall * (0.12 + 0.72 * k), tall * (0.12 + 0.72 * k + 0.3 * (1 - 0.25 * k)), tall * 0.31 * (1 - 0.78 * k)
        ring = lambda far, h, jag: [(x + math.cos(t) * far * j, y + h, z + math.sin(t) * far * j)
                                    for c in range(n * 2 + 1) for t in (math.tau * (c % (n * 2)) / (n * 2) + turn + i,) for j in (1.0 if c % 2 else jag,)]
        edge, half = ring(r, low, 0.78), ring(r * 0.62, low + (up - low) * 0.4, 0.78)
        m.surface("snow", [[(x, y + up, z)] * (n * 2 + 1), half])
        m.surface("fir" if i % 2 else "fir-d", [half, edge])


def fence(m, rng):
    x = WEST
    while x < EAST:
        # A gate somebody has left open.
        if not 3.7 < x < 5.1 and not 12.0 < x < 13.2:
            y, tall = high(x, FENCE), 0.82 + rng.uniform(-0.04, 0.04)
            m.box("fence", (x, y + tall / 2, FENCE), (0.13, tall, 0.05), (0, 0, rng.uniform(-3, 3)), sides="xXZ")
            m.box("snow", (x, y + tall + 0.03, FENCE), (0.19, 0.09, 0.13), sides="xXZY")
        x += 0.42
    for a, b in ((WEST, 3.6), (5.2, 12.0), (13.2, EAST)):
        for up in (0.3, 0.62):
            m.box("fence", ((a + b) / 2, up - 0.14, FENCE - 0.04), (b - a, 0.07, 0.04), sides="ZY")


def snowman(m):
    """The one on the calendar."""
    x, z = SNOWMAN
    y = high(x, z)
    for up, r in ((0.42, 0.52), (1.08, 0.38), (1.6, 0.28)):
        m.ball("snow", (x, y + up, z), (r * 2, r * 1.86, r * 2), n=4)
    m.lathe("coal", (x, y, z), [(0.0, 2.16), (0.17, 2.16), (0.18, 1.86)], n=10), m.lathe("coal", (x, y, z), [(0.0, 1.88), (0.31, 1.88), (0.31, 1.84), (0.0, 1.83)], n=12), m.lathe("scarf", (x, y, z), [(0.186, 1.95), (0.188, 1.88)], n=10)
    for s in (-1, 1):
        m.ball("coal", (x + s * 0.1, y + 1.69, z + 0.245), 0.06, n=2)
        m.limb("bark", (x + s * 0.3, y + 1.15, z), (x + s * 0.8, y + 1.42, z + 0.1), 0.025, 0.015, n=4), m.limb("bark", (x + s * 0.68, y + 1.35, z + 0.08), (x + s * 0.74, y + 1.55, z + 0.1), 0.015, 0.01, n=4)
    for up in (0.98, 1.14, 1.28):
        m.ball("coal", (x, y + up, z + 0.36), 0.055, n=2)
    m.tube("scarf", [(x + math.cos(t) * 0.25, y + 1.38, z + math.sin(t) * 0.25) for t in (math.tau * (k % 10) / 10 for k in range(11))], 0.075, n=6)
    m.soft("scarf", (x - 0.16, y + 1.16, z + 0.33), (0.13, 0.42, 0.06), 0.03, (8, 0, 6), n=1), m.soft("scarf-d", (x - 0.175, y + 1.0, z + 0.345), (0.135, 0.07, 0.066), 0.03, (8, 0, 6), n=1)


def carrot():
    """The snowman's nose, which is not there every night of the year."""
    m, (x, z) = Toy(), SNOWMAN
    y = high(x, z)
    m.limb("carrot", (x, y + 1.6, z + 0.25), (x + 0.05, y + 1.57, z + 0.6), 0.055, 0.012, n=6)
    return m


def lamp(m):
    x, z = LAMP
    y = high(x, z)
    m.limb("iron", (x, y, z), (x, y + 2.7, z), 0.06, 0.045, n=6), m.lathe("iron", (x, y, z), [(0.09, 0.4), (0.13, 0.0)], n=7)
    m.lathe("lamp", (x, y, z), [(0.16, 3.1), (0.11, 2.75), (0.0, 2.75)], n=6), m.lathe("iron", (x, y, z), [(0.0, 3.28), (0.21, 3.1)], n=6), m.ball("snow", (x, y + 3.24, z), (0.36, 0.16, 0.36), n=2)


def neighbour(m, x, z, wide, deep, tall, paint, rng):
    """Seen from their front garden only, and from above."""
    y, front, w = -0.2, z + deep / 2, wide / 2
    m.box(paint, (x, y + tall / 2, z), (wide, tall, deep), sides="xXZ")
    ridge = tall + wide * 0.36
    # A gable towards us, and snow on both sides of the roof.
    m.skin(paint, [(x - w, y + tall, front), (x + w, y + tall, front), (x, y + ridge, front)], [(0, 1, 2)], normals=[(0, 0, 1)] * 3)
    for s in (-1, 1):
        edge, top = (x + s * (w + 0.35), y + tall - 0.25), (x, y + ridge + 0.02)
        rows = [[(top[0], top[1] + up, front + 0.35), (top[0], top[1] + up, z - deep / 2), (edge[0], edge[1] + up, z - deep / 2), (edge[0], edge[1] + up, front + 0.35)] for up in (0.0, 0.2)]
        face = lambda ps, paint_: m.skin(paint_, ps, [(0, 1, 2), (0, 2, 3)] if s < 0 else [(0, 2, 1), (0, 3, 2)])
        face(rows[1], "snow")
        # What it lies on, seen from the front.
        a, b = rows[0], rows[1]
        m.skin("snow", [a[0], b[0], b[3], a[3]], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)])
        lower = [(px, py - 0.13, pz) for px, py, pz in (a[0], a[3])]
        m.skin("trim", [lower[0], a[0], a[3], lower[1]], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)])
        for k in range(7):
            t = (k + 0.5) / 7
            m.ball(("lit-r", "lit-y", "lit-g", "lit-b")[k % 4], (top[0] + (edge[0] - top[0]) * t, top[1] + (edge[1] - top[1]) * t - 0.2, front + 0.38), 0.13, n=1)
    m.box("roof", (x + w * 0.45, y + ridge - 0.1, z - 0.6), (0.6, 1.5, 0.6), sides="xXZ"), m.soft("snow", (x + w * 0.45, y + ridge + 0.7, z - 0.6), (0.74, 0.22, 0.74), 0.1, n=1)
    door = rng.choice((-1, 1)) * w * 0.55
    m.box("door", (x + door, y + 1.05, front + 0.03), (0.9, 1.9, 0.06), sides="Z"), m.box("trim", (x + door, y + 1.1, front + 0.015), (1.16, 2.12, 0.03), sides="Z")
    for wx, wy, ww, wh in ((-door * 0.75, 1.45, 1.7, 1.15), (0.0, tall + wide * 0.11, 0.95, 0.95)):
        m.box("trim", (x + wx, y + wy, front + 0.02), (ww + 0.24, wh + 0.24, 0.04), sides="Z"), m.box("window", (x + wx, y + wy, front + 0.05), (ww, wh, 0.02), sides="Z")
        m.box("trim", (x + wx, y + wy, front + 0.07), (0.07, wh, 0.02), sides="Z"), m.box("trim", (x + wx, y + wy, front + 0.07), (ww, 0.07, 0.02), sides="Z")
        m.soft("snow", (x + wx, y + wy - wh / 2 - 0.12, front + 0.1), (ww + 0.34, 0.12, 0.22), 0.05, n=1)


def back():
    """The garden behind the house, which is up on the screen."""
    m, rng = Toy(), random.Random(12)
    snow(m), fence(m, rng), snowman(m), lamp(m)
    for x, z, tall in FIRS:
        fir(m, x, z, tall, rng)
    for one in NEIGHBOURS:
        neighbour(m, *one, rng)
    return m


def caps():
    """What settled on top of the walls."""
    m, rng = Toy(), random.Random(3)
    for a, b, y in (((-WALL, 0), (WIDE + WALL, 0), 2.37), ((0, 0.1), (0, DEEP), 1.02), ((WIDE, 0.1), (WIDE, DEEP), 1.02), ((-WALL, DEEP), (WIDE + WALL, DEEP), 0.35)):
        long = math.dist(a, b)
        n = round(long / 0.62)
        path = [(a[0] + (b[0] - a[0]) * k / n, y - 0.01, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
        m.tube("cap", path, [0.105 + rng.uniform(-0.02, 0.035) for _ in path], n=6)
    return m


def models():
    yard = back()
    return {"yard": (yard, PAINT, shade), "yard-day": (yard, MORNING, shade), "caps": (caps(), PAINT, None), "carrot": (carrot(), PAINT, None)}
