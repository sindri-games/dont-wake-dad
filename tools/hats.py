"""What the stars are for. Every hat fits all three of them, and sits on the
same joint as their heads."""
import math

from family import PAINT as FAMILY
from glb import Paint
from toy import Toy, star

# What each is called, and how many stars it takes.
HATS = [("SANTA HAT", 5), ("ANTLERS", 10), ("ELF HAT", 15), ("CHRISTMAS TREE", 20), ("CROWN", 24)]

PAINT = FAMILY | {
    "felt": Paint("#a9713f", 0.95), "felt-l": Paint("#c98f57", 0.95), "felt-p": Paint("#f0a7a0", 0.95), "nose": Paint("#ff2f2f", 0.25, "#ff1c1c", 1.1),
    "elf": Paint("#2fa552", 0.9), "elf-d": Paint("#23813f", 0.9), "collar": Paint("#e5343f", 0.85),
    "fir": Paint("#2c9a4b", 0.95), "fir-l": Paint("#46b863", 0.95), "bark": Paint("#7a4a2a", 0.95),
    "bulb-r": Paint("#ff5a4f", 0.3, "#ff3b30", 0.9), "bulb-y": Paint("#ffd65a", 0.3, "#ffb92e", 0.9), "bulb-b": Paint("#5ab4ff", 0.3, "#3b96ff", 0.9),
    "top": Paint("#ffd95c", 0.3, "#ffbf3a", 1.3), "crown": Paint("#ffc93f", 0.28, "#c97a10", 0.3), "gem-r": Paint("#ff4f6a", 0.15, "#ff2f55", 0.6), "gem-b": Paint("#4fa8ff", 0.15, "#2f86ff", 0.6),
}


def ring(x, y, rx, rz, lean=0.0, n=18):
    """Round a head, higher in front by `lean`."""
    return [(x + math.cos(t) * rx, y + math.cos(t) * lean, math.sin(t) * rz) for t in (math.tau * (k % n) / n for k in range(n + 1))]


def santa():
    h = Toy()
    h.tube("fluff", ring(-0.025, 0.455, 0.272, 0.29, 0.03), 0.056, n=7)
    h.tube("santa", [(-0.025, 0.45, 0), (-0.04, 0.55, 0.0), (-0.06, 0.64, 0.012), (-0.085, 0.71, 0.05), (-0.105, 0.75, 0.11), (-0.12, 0.75, 0.185), (-0.13, 0.7, 0.262), (-0.13, 0.62, 0.32), (-0.13, 0.54, 0.35)],
           [0.272, 0.258, 0.22, 0.17, 0.13, 0.102, 0.078, 0.056, 0.036], n=16)
    h.ball("fluff", (-0.13, 0.49, 0.358), 0.135, n=3)
    return h


def antlers():
    h = Toy()
    over = [(-0.045, 0.325 + 0.295 * math.cos(a), 0.342 * math.sin(a)) for a in (math.radians(v) for v in range(-84, 85, 14))]
    h.tube("collar", over, 0.02, n=6)
    for s in (-1, 1):
        at = lambda x, y, z: (x, y, s * z)
        h.tube("felt", [at(-0.045, 0.57, 0.13), at(-0.05, 0.69, 0.175), at(-0.03, 0.8, 0.25), at(0.0, 0.92, 0.28)], [0.036, 0.037, 0.034, 0.024], n=7)
        h.tube("felt", [at(-0.045, 0.7, 0.18), at(0.03, 0.765, 0.13), at(0.06, 0.835, 0.115)], [0.03, 0.03, 0.02], n=7)
        h.tube("felt", [at(-0.03, 0.79, 0.245), at(-0.05, 0.835, 0.335), at(-0.05, 0.9, 0.375)], [0.03, 0.028, 0.019], n=7)
        h.ball("felt-l", at(-0.05, 0.49, 0.37), (0.06, 0.085, 0.2), turn=(s * 24, s * 12, 0), n=3), h.ball("felt-p", at(-0.026, 0.49, 0.372), (0.04, 0.05, 0.14), turn=(s * 24, s * 12, 0), n=3)
    h.ball("nose", (0.312, 0.217, 0), 0.105, n=4)
    return h


def elf():
    h = Toy()
    h.tube("elf", [(-0.03, 0.44, 0), (-0.045, 0.53, 0), (-0.075, 0.62, 0), (-0.115, 0.71, 0), (-0.15, 0.79, 0), (-0.15, 0.87, 0), (-0.1, 0.925, 0), (-0.03, 0.93, 0)], [0.285, 0.262, 0.218, 0.165, 0.118, 0.082, 0.056, 0.036], n=16)
    # A collar of points, turned up and turned down.
    around = ring(-0.025, 0.45, 0.292, 0.31, 0.028, 11)
    for a, b in zip(around, around[1:]):
        mid = tuple((p + q) / 2 for p, q in zip(a, b))
        out = math.hypot(mid[0] + 0.025, mid[2])
        tip = (mid[0] + (mid[0] + 0.025) / out * 0.07, mid[1] - 0.085, mid[2] + mid[2] / out * 0.07)
        top = [(p[0] * 0.96 - 0.001, p[1] + 0.035, p[2] * 0.96) for p in (a, b)]
        h.skin("collar", [*top, b, a, tip], [(0, 1, 2), (0, 2, 3), (3, 2, 4)]), h.skin("collar", [*top, b, a, tip], [(0, 2, 1), (0, 3, 2), (3, 4, 2)])
        h.ball("gold", tip, 0.042, n=2)
    h.ball("gold", (0.0, 0.915, 0), 0.085, n=3)
    for s in (-1, 1):
        h.tube("skin", [(-0.0, 0.25, s * 0.27), (-0.012, 0.285, s * 0.345), (-0.035, 0.345, s * 0.425), (-0.06, 0.41, s * 0.475)], [0.06, 0.062, 0.04, 0.008], n=7)
        h.ball("blush", (0.034, 0.297, s * 0.352), (0.03, 0.045, 0.085), turn=(s * -36, 0, 0), n=2)
    return h


def tree():
    h = Toy()
    h.lathe("collar", (-0.035, 0, 0), [(0.0, 0.62), (0.12, 0.62), (0.165, 0.59), (0.17, 0.545), (0.0, 0.53)], n=14), h.limb("bark", (-0.035, 0.58, 0), (-0.035, 0.72, 0), 0.045, 0.04)
    for i, (y, r, tall) in enumerate(((0.665, 0.3, 0.25), (0.82, 0.235, 0.22), (0.96, 0.17, 0.2))):
        points = 12
        rows = [[(-0.035, y + tall, 0)] * (points + 1)]
        for part, w in ((0.5, 0.5), (0.0, 1.0)):
            rows.append([(-0.035 + math.cos(t) * r * w * f, y + tall * part - (0.035 if not part and k % 2 else 0), math.sin(t) * r * w * f)
                         for k in range(points + 1) for t in (math.tau * (k % points) / points,) for f in ((1.0 if (k % points) % 2 else 0.86) if not part else 1.0,)])
        rows.append([(-0.035, y + 0.045, 0)] * (points + 1))
        h.surface(("fir", "fir-l")[i % 2], rows)
        for k in range((6, 5, 3)[i]):
            t = math.tau * (k + 0.4 * i) / (6, 5, 3)[i] + 0.25
            h.ball(("bulb-r", "bulb-y", "bulb-b")[(k + i) % 3], (-0.035 + math.cos(t) * r * 0.9, y + 0.018, math.sin(t) * r * 0.9), 0.052, n=2)
    h.cutout("top", star(0.2), 0.045, (-0.035, 1.21, 0), (0, 90, 0), back=True)
    return h


def crown():
    h = Toy()
    n, x = 6, -0.03
    band = [(math.cos(math.tau * k / (n * 4)), math.sin(math.tau * k / (n * 4)), k) for k in range(n * 4 + 1)]
    high = lambda k: (0.62, 0.585, 0.675, 0.585)[(k + 2) % 4]
    for r, flip in ((1.0, False), (0.93, True)):
        rows = [[(x + c * 0.285 * r * (1.1 if row == 0 else 1.0), (high(k) if row == 0 else 0.44) + c * 0.022, s * 0.3 * r * (1.1 if row == 0 else 1.0)) for c, s, k in band] for row in (0, 1)]
        h.surface("crown", rows[::-1] if flip else rows)
    h.tube("fluff", ring(x, 0.445, 0.285, 0.3, 0.022), 0.043, n=7)
    for k in range(n):
        t = math.tau * k / n
        c, s = math.cos(t), math.sin(t)
        h.ball("top" if k else "top", (x + c * 0.314, 0.695 + c * 0.022, s * 0.33), 0.062, n=2)
        t += math.pi / n
        c, s = math.cos(t), math.sin(t)
        h.ball(("gem-r", "gem-b")[k % 2], (x + c * 0.293, 0.53 + c * 0.022, s * 0.308), 0.055, n=2)
    h.cutout("top", star(0.17), 0.035, (x + 0.312, 0.57, 0), (0, 90, 0))
    return h


def models():
    return {f"hat-{i + 1}": made() for i, made in enumerate((santa, antlers, elf, tree, crown))}
