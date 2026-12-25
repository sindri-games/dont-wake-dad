"""The family, limb by limb, in their Christmas pyjamas: the five of Family
Fighter, cut coarser, because here a whole house is drawn around them, and
Grandma, and somebody who only comes once a year.

Every limb hangs from the joint at its origin. A head comes in every mood:
at ease, caught, asleep, wary, happy and mid-blink.
"""
import math

import cloth
from glb import Paint
from toy import Toy

MOODS = ("", "-oh", "-sleep", "-wary", "-happy", "-blink")
# And two that only the smallest has: for when nothing else will help, and for
# when it did.
PLEASE, SLY = "-please", "-sly"

PAINT = {
    "skin": Paint("#f6bd95", 0.55), "skin-m": Paint("#f7c3a2", 0.55), "skin-d": Paint("#f2b793", 0.58), "blush": Paint("#f58f86", 0.7), "rosy": Paint("#f27f78", 0.75),
    "eye": Paint("#2a1a1e", 0.18), "white": Paint("#fffaf2", 0.35), "shine": Paint("#ffffff", 0.3, "#ffffff", 0.6), "mouth": Paint("#8c2f3c", 0.6), "lip": Paint("#d8606a", 0.6),
    "blond": Paint("#eeb765", 0.6), "blond-l": Paint("#f9d493", 0.55), "sandy": Paint("#b88d58", 0.75), "sandy-l": Paint("#d3aa70", 0.75),
    "chest": Paint("#b98a58", 0.65), "chest-l": Paint("#d3a873", 0.6), "freckle": Paint("#d98f62", 0.7), "umber": Paint("#4a3226", 0.65), "umber-l": Paint("#664636", 0.6),
    "buzz": Paint("#a98468", 0.9), "whisker": Paint("#8f6238", 0.85), "whisker-l": Paint("#ab7d4c", 0.85), "steel": Paint("#17151c", 0.25), "hoop": Paint("#f2c14a", 0.3),
    "pink": Paint("#f0407f", 0.7), "pink-d": Paint("#c92764", 0.75), "pink-l": Paint("#ffb3cd", 0.9), "sole": Paint("#fff6ea", 0.8), "creeper": Paint("#49b85a", 0.7), "creeper-d": Paint("#2f8f45", 0.7),
    "ember": Paint("#c25f22", 0.9), "navy": Paint("#1c2749", 0.9), "wool": Paint("#fff6ea", 0.95), "coral": Paint("#ff7259", 0.9), "gold": Paint("#ffc63d", 0.35),
    "line": Paint("#fff3e6", 0.9), "tartan-d": Paint("#8d1a22", 0.9), "slipper": Paint("#3b3440", 0.9), "slipper-m": Paint("#fff0e0", 0.95), "slipper-d": Paint("#e8c9b0", 0.95),
    "santa": Paint("#d3232c", 0.85), "fluff": Paint("#fffaf4", 1.0), "beard": Paint("#ece6e2", 0.95), "beard-l": Paint("#fffdf8", 0.95), "boot": Paint("#2b2530", 0.5), "mitten": Paint("#2f7d4f", 0.95),
    "sack": Paint("#a8713e", 0.95), "glow": Paint("#ffd98a", 0.5, "#ffb648", 2.2),
    "glass": Paint("#d9efff", 0.12, "#a9d6ff", 0.25), "water": Paint("#6cc2ff", 0.1, "#4aa8ff", 0.3), "tear": Paint("#cdeaff", 0.1, "#bfe2ff", 0.5),
    "skin-n": Paint("#f6c6ab", 0.6), "silver": Paint("#c9cddd", 0.7), "silver-l": Paint("#eceef6", 0.65), "pearl": Paint("#fff4ec", 0.25),
    "shawl": Paint("#2f9f8c", 0.95), "shawl-l": Paint("#8fe3cd", 0.95), "needle": Paint("#e8dcc8", 0.35),
    "roses": Paint("#a58ce0", 0.9, cloth=cloth.roses(), fine=320),
    "hearts": Paint("#f0508a", 0.85, cloth=cloth.hearts(), fine=384), "spooks": Paint("#e8803a", 0.85, cloth=cloth.spooks(), fine=384),
    "bears": Paint("#2b3a6b", 0.85, cloth=cloth.bears(), fine=384), "tartan": Paint("#cf2a2b", 0.9, cloth=cloth.tartan()),
}


# --- Faces ---------------------------------------------------------------------

def eyes(m, mood, x, y, spread, size, grown=False):
    """On the front of a head whose front is at `x`: tall, dark and shining."""
    for s in (-1, 1):
        z = s * spread
        if mood == "-oh" and not grown:
            # Screwed shut.
            m.tube("eye", [(x + 0.004, y + size * 0.5, z + s * size * 0.5), (x + 0.014, y, z - s * size * 0.45), (x + 0.004, y - size * 0.5, z + s * size * 0.5)], size * 0.17, n=6)
        elif mood in ("-sleep", "-blink", "-happy") or mood == SLY and s > 0:
            up = 1 if mood in ("-happy", SLY) else -1
            m.tube("eye", [(x + 0.012 - abs(k - 3) * 0.002, y + up * math.sin(math.pi * k / 6) * size * 0.42, z + math.cos(math.pi * k / 6) * size * 0.62) for k in range(7)], size * 0.14, n=6)
        else:
            big, lid = size * (1.42 if mood == PLEASE else 1.14 if mood == "-wary" and not grown else 1.0), None
            if grown and mood or mood == SLY:
                # A lid half down for somebody who has their doubts, a slanting
                # one for somebody who has none.
                slant = 0.5 if mood == "-oh" else 0.0
                lid = lambda p: (p[0], min(p[1], size * 0.16 + slant * s * p[2]), p[2])
                m.tube("eye", [(x + 0.012, y + size * 0.16 + slant * s * e * size * 0.6, z + e * size * 0.6) for e in (-1, 1)], size * 0.1, n=5)
            m.ball("eye", (x, y, z), (size * 0.35, big * 1.3, big), warp=lid, n=4)
            m.ball("shine", (x + size * 0.14, y + size * (0.3 if not lid else -0.06), z + size * 0.18), size * (0.34 if big > size else 0.3), n=2)
            if big > size:
                m.ball("shine", (x + size * 0.13, y - size * 0.32, z - size * 0.16), size * 0.17, n=1)
            if mood == PLEASE:
                # Brimming.
                m.ball("shine", (x + size * 0.15, y + size * 0.36, z + size * 0.2), size * 0.52, n=2), m.ball("tear", (x + size * 0.1, y - big * 0.6, z), (size * 0.4, size * 0.22, big * 0.7), n=2)


def brows(m, paint, mood, path, thick, grown=False):
    """`path` is the one on the +Z side, from the nose outwards."""
    for s in (-1, 1):
        inner, outer = {"-oh": (0.03, -0.004), "-wary": (0.032, 0.004), "-happy": (0.014, 0.014), "-sleep": (0.0, 0.0), PLEASE: (0.034, -0.014), SLY: (0.006, 0.03) if s < 0 else (0.0, -0.004)}.get(mood, (0, 0))
        if grown:
            inner, outer = {"-oh": (-0.042, 0.022), "-wary": (0.03, 0.036) if s > 0 else (-0.03, -0.006), "-happy": (0.016, 0.012)}.get(mood, (0, 0))
        rise = [inner + (outer - inner) * i / (len(path) - 1) for i in range(len(path))]
        m.tube(paint, [(x - 0.5 * r, y + r, z * s) for (x, y, z), r in zip(path, rise)], thick, n=5)


def mouth(m, mood, x, y, w, h):
    if mood == "-sleep":
        m.ball("mouth", (x, y, 0), (0.03, h * 0.35, w * 0.3), n=2)
    elif mood == "-oh":
        m.ball("mouth", (x, y - h * 0.15, 0), (0.05, h * 1.25, w * 0.75), n=4)
    elif mood == "-wary":
        m.tube("mouth", [(x + 0.012, y - 0.004, -w * 0.3), (x + 0.02, y + 0.006, -w * 0.1), (x + 0.02, y - 0.004, w * 0.1), (x + 0.012, y + 0.006, w * 0.3)], 0.007, n=4)
    elif mood == "-happy":
        laugh(m, x, y, w * 1.25)
    elif mood == SLY:
        # All of it on one side, with a dimple.
        m.tube("mouth", [(x + 0.004, y - 0.012, -w * 0.42), (x + 0.016, y - 0.022, -w * 0.05), (x + 0.008, y - 0.004, w * 0.4), (x - 0.014, y + 0.034, w * 0.72)], [0.008, 0.012, 0.012, 0.006], n=5)
        m.ball("mouth", (x - 0.016, y + 0.04, w * 0.76), 0.02, n=2)
    elif mood == PLEASE:
        # A lip that trembles.
        m.tube("mouth", [(x + 0.006, y - 0.022, -w * 0.3), (x + 0.018, y - 0.004, 0), (x + 0.006, y - 0.022, w * 0.3)], 0.009, n=4), m.ball("lip", (x + 0.012, y - 0.03, 0), (0.03, 0.022, w * 0.42), n=2)
    else:
        m.ball("mouth", (x, y, 0), (0.05, h, w), n=4)


def laugh(m, x, y, w, lips=False):
    """Level along the top, turned up at the corners."""
    up = lambda flat: lambda p: (p[0] - p[2] ** 2 * 1.6, min(p[1], flat) + p[2] ** 2 * 3.2, p[2])
    if lips:
        m.ball("lip", (x - 0.006, y + 0.004, 0), (0.055, 0.125, w * 1.16), warp=up(0.006), n=5)
    m.ball("mouth", (x, y, 0), (0.055, 0.1, w), warp=up(0.004), n=5)
    m.ball("white", (x + 0.004, y + 0.003, 0), (0.058, 0.05, w * 0.9), warp=up(0.002), n=4)


def loop(m, paint, at, r, thick, axis="z", n=12):
    """A ring that hangs from its top, facing along `axis`."""
    ring = [(math.cos(math.tau * (k % n) / n) * r, math.sin(math.tau * (k % n) / n) * r) for k in range(n + 1)]
    m.tube(paint, [(at[0] + (u if axis == "z" else 0), at[1] + v, at[2] + (0 if axis == "z" else u)) for u, v in ring], thick, n=4)


# --- Heads -----------------------------------------------------------------------

def cap(m, paint, at, size, front, low=1.0, n=6):
    """Hair, close to the head: cut off in front along x = `front` of the height."""
    m.ball(paint, at, size, n=n, warp=lambda p: (min(p[0], front(p[1])), p[1] * (1 if p[1] > 0 else low), p[2]),
           hide=lambda p: p[0] >= front(p[1]) - 1e-6)


def agnes(mood):
    h = Toy()
    h.ball("skin", (0.01, 0.27, 0), (0.55, 0.52, 0.58), n=7, hide=lambda p: p[0] < -0.05 and p[1] > -0.1)
    for s in (-1, 1):
        h.ball("skin", (-0.01, 0.24, s * 0.285), (0.09, 0.12, 0.07), n=2)
        h.ball("blush", (0.222, 0.185, s * 0.15), (0.05, 0.055, 0.09), n=3)
    eyes(h, mood, 0.262, 0.262, 0.098, 0.085)
    if mood in (PLEASE, SLY):
        brows(h, "blond", mood, [(0.292, 0.36, 0.05), (0.262, 0.36, 0.14)], [0.014, 0.008])
    h.ball("skin", (0.29, 0.21, 0), 0.05, n=2)
    mouth(h, mood, 0.253, 0.143, 0.12, 0.075)
    if not mood:
        # An open, delighted mouth with one tooth showing.
        h.ball("lip", (0.266, 0.122, 0), (0.03, 0.03, 0.06), n=2), h.soft("white", (0.272, 0.168, 0), (0.025, 0.025, 0.06), 0.01)
    # A soft cap of hair, a fringe swept to one side, and feathery ends that
    # flick out at the neck.
    cap(h, "blond", (-0.045, 0.325, 0), (0.6, 0.53, 0.64), lambda y: 0.1 + max(0, y) * 0.62, 0.8)
    for z, y, w, tilt, shade in ((0.2, 0.42, 0.24, -38, "blond"), (0.06, 0.475, 0.3, -14, "blond-l"), (-0.14, 0.445, 0.28, 26, "blond")):
        h.ball(shade, (0.185, y, z), (0.17, 0.085, w), turn=(tilt, 0, -32), n=3)
    for k in range(9):
        t = (k / 8 - 0.5) * 2.7
        x, z, out = -math.cos(t) * 0.29, math.sin(t) * 0.3, 1.24 if k % 2 else 1.12
        h.tube(("blond", "blond-l")[k % 2], [(x * 0.86 - 0.02, 0.2, z * 0.9), (x * out - 0.02, 0.055 + 0.03 * (k % 2), z * out)], [0.075, 0.008], n=6)
    for s in (-1, 1):
        h.tube("blond-l", [(0.06, 0.33, s * 0.285), (0.085, 0.16, s * 0.312)], [0.04, 0.006], n=5)
    return h


def knot():
    """What her hair does at the top, unless there is a hat on it."""
    h = Toy()
    h.ball("pink", (-0.03, 0.6, 0), (0.13, 0.07, 0.13), n=2)
    for a in range(6):
        t = math.tau * a / 5 + 0.3
        tip = (-0.03 + math.cos(t) * 0.17, 0.72 + 0.025 * (a % 2), math.sin(t) * 0.17) if a < 5 else (-0.05, 0.8, 0.01)
        h.tube("blond-l" if a % 2 else "blond", [(-0.03, 0.62, 0), tip], [0.052, 0.008], n=5)
    return h


def amund(mood):
    h = Toy()
    h.ball("skin", (0.01, 0.265, 0), (0.54, 0.54, 0.56), n=7, hide=lambda p: p[0] < -0.05 and p[1] > 0.02)
    for s in (-1, 1):
        h.ball("skin", (-0.02, 0.265, s * 0.285), (0.1, 0.15, 0.08), n=3)
        h.ball("rosy", (0.212, 0.182, s * 0.155), (0.055, 0.075, 0.11), n=3)
    brows(h, "sandy", mood, [(0.268, 0.372, 0.055), (0.24, 0.372, 0.15)], [0.016, 0.01])
    eyes(h, mood, 0.262, 0.28, 0.096, 0.076)
    h.ball("skin", (0.285, 0.22, 0), (0.065, 0.05, 0.065), n=2)
    mouth(h, mood, 0.245, 0.142, 0.19, 0.08)
    if not mood:
        h.soft("white", (0.268, 0.162, 0), (0.03, 0.026, 0.13), 0.012)
    # Cropped close, a little longer on top, pushed up at the front.
    h.ball("sandy", (-0.035, 0.33, 0), (0.555, 0.5, 0.585), n=6,
           warp=lambda p: (min(p[0], 0.1 + max(0, p[1] - 0.05) * 0.7), max(p[1], -0.13 + max(0, p[0]) * 0.9), p[2]))
    for k in range(7):
        z = (k - 3) * 0.066
        h.tube(("sandy", "sandy-l")[k % 2], [(0.09, 0.5 - abs(z) * 0.32, z), (0.16, 0.522 - abs(z) * 0.38, z * 1.06), (0.222, 0.538 - abs(z) * 0.42 + 0.014 * (k % 2), z * 1.12 + 0.012)], [0.05, 0.05, 0.014], n=6)
    for k in range(6):
        t = math.tau * k / 6
        h.tube(("sandy-l", "sandy")[k % 2], [(-0.03 + math.cos(t) * 0.09, 0.53, math.sin(t) * 0.1), (0.03 + math.cos(t) * 0.12, 0.612, math.sin(t) * 0.13)], [0.056, 0.012], n=5)
    return h


def alma(mood):
    h = Toy()
    h.ball("skin", (0.01, 0.268, 0), (0.54, 0.53, 0.56), n=7, hide=lambda p: p[0] < -0.05 and p[1] > -0.12)
    for s in (-1, 1):
        h.ball("rosy", (0.215, 0.18, s * 0.155), (0.05, 0.06, 0.1), n=3)
        for x, y, z in ((0.262, 0.215, 0.105), (0.248, 0.195, 0.15), (0.24, 0.225, 0.172), (0.268, 0.19, 0.075)):
            h.ball("freckle", (x, y, s * z), (0.016, 0.017, 0.019), n=1)
    brows(h, "chest", mood, [(0.268, 0.378, 0.06), (0.243, 0.374, 0.145)], [0.013, 0.008])
    eyes(h, mood, 0.262, 0.28, 0.098, 0.078)
    h.ball("skin", (0.285, 0.22, 0), (0.055, 0.045, 0.055), n=2)
    mouth(h, mood, 0.25, 0.14, 0.125, 0.06)
    if not mood:
        h.soft("white", (0.27, 0.153, 0), (0.025, 0.02, 0.085), 0.01)
    # A side parting, a long sweep across the brow, and ends that turn out at
    # the shoulders.
    middle = (0, 0.27, 0)
    cap(h, "chest", (-0.045, 0.325, 0), (0.6, 0.54, 0.65), lambda y: 0.09 + max(0, y) * 0.6, 0.85)

    def on(az, el, out):
        az, el = math.radians(az), math.radians(el)
        return (math.cos(el) * math.cos(az) * 0.27 * out, 0.27 + math.sin(el) * 0.27 * out, math.cos(el) * math.sin(az) * 0.29 * out)

    for side, count, low in ((1, 7, -8), (-1, 6, 4)):
        for k in range(count):
            a, b, path = on(-14, 47 + k * 7, 1.05), on(side * (84 + k * 5), low + k * 10, 1.07), []
            for j in range(6):
                q = [a[i] + (b[i] - a[i]) * j / 5 - middle[i] for i in range(3)]
                r = math.sqrt((q[0] / 0.27) ** 2 + (q[1] / 0.27) ** 2 + (q[2] / 0.29) ** 2)
                path.append((q[0] / r * 1.06, q[1] / r * 1.06 + 0.27, q[2] / r * 1.06))
            h.lock(("chest", "chest-l")[k % 2], path, [0.024, 0.04, 0.05, 0.052, 0.05, 0.044], middle, 0.75)
    for k in range(13):
        t = (k / 12 - 0.5) * 3.5
        x, z = -math.cos(t) * 0.27 - 0.015, math.sin(t) * 0.3
        flick = 1.3 if k % 2 else 1.18
        h.tube(("chest", "chest-l")[k % 3 == 1], [(x * 0.88, 0.36, z * 0.95), (x * 0.98, 0.2, z * 1.02), (x * 1.02, 0.05, z * 1.04), (x * flick - 0.02, -0.055 + 0.03 * (k % 2), z * flick)], [0.06, 0.084, 0.07, 0.012], n=6)
    return h


def mom(mood):
    h = Toy()
    h.ball("skin-m", (0.01, 0.272, 0), (0.55, 0.545, 0.56), n=7, warp=lambda p: (p[0] * (1 + max(0, -p[1]) * 0.25), p[1], p[2] * (1 + max(0, -p[1] + 0.03) * 0.55)),
           hide=lambda p: p[0] < -0.08 and p[1] > 0.02)
    for s in (-1, 1):
        h.ball("skin-m", (-0.02, 0.265, s * 0.285), (0.09, 0.14, 0.07), n=2)
        h.ball("blush", (0.247, 0.175, s * 0.155), (0.05, 0.075, 0.105), n=3)
        loop(h, "hoop", (-0.015, 0.165, s * 0.315), 0.036, 0.0085)
        if mood in ("", "-wary", "-oh"):
            for k in range(3):
                h.tube("eye", [(0.262, 0.318 - k * 0.011, s * (0.122 + k * 0.006)), (0.266, 0.342 - k * 0.018, s * (0.147 + k * 0.008))], [0.008, 0.003], n=4)
    brows(h, "umber-l", mood, [(0.262, 0.398, 0.055), (0.254, 0.408, 0.1), (0.234, 0.392, 0.15)], [0.01, 0.013, 0.006], True)
    eyes(h, mood, 0.268, 0.29, 0.1, 0.083, True)
    h.ball("skin-m", (0.302, 0.225, 0), (0.07, 0.055, 0.075), n=3)
    loop(h, "hoop", (0.308, 0.1985, 0), 0.0145, 0.0036, "x", 10)
    if mood == "-happy":
        laugh(h, 0.268, 0.139, 0.172, True)
    elif mood in ("", "-blink", "-wary"):
        # Up at both ends, or only at one.
        one = 0.03 if mood != "-wary" else -0.012
        h.tube("lip", [(0.262, 0.158, -0.075), (0.285, 0.136, -0.03), (0.287, 0.134, 0.02), (0.262, 0.128 + one, 0.075)], [0.009, 0.014, 0.014, 0.008], n=5)
    else:
        mouth(h, mood, 0.268, 0.132, 0.165, 0.09)
    # Swept up off the forehead, strand by strand, into the bun.
    cap(h, "umber", (-0.045, 0.335, 0), (0.575, 0.55, 0.61), lambda y: -0.03 + max(0, y - 0.04) * 0.8, 0.75)
    for k in range(21):
        a = (k / 20 - 0.5) * 3.0
        start = (-0.03 + math.cos(a) * 0.235, 0.492 - abs(a) ** 2 * 0.075, math.sin(a) * 0.265)
        end, path = (-0.13 + math.cos(a) * 0.05, 0.625, math.sin(a) * 0.07), []
        for j in range(5):
            q = [start[i] + (end[i] - start[i]) * j / 4 for i in range(3)]
            v = (q[0] + 0.03, q[1] - 0.3, q[2])
            r = math.sqrt((v[0] / 0.285) ** 2 + (v[1] / 0.31) ** 2 + (v[2] / 0.305) ** 2)
            path.append((v[0] / r - 0.03, v[1] / r + 0.3, v[2] / r))
        h.lock(("umber", "umber-l")[k % 2], path, [0.01, 0.026, 0.03, 0.027, 0.022], (-0.03, 0.3, 0), 0.9)
    c = (-0.15, 0.645, 0)
    h.ball("umber", c, (0.31, 0.24, 0.33), n=4)
    for k in range(8):
        a, path = math.tau * k / 8, []
        for j in range(5):
            b, r = a + j / 4 * 1.9, 0.165 - 0.075 * j / 4
            path.append((c[0] + math.cos(b) * r, c[1] - 0.07 + j / 4 * 0.17, c[2] + math.sin(b) * r))
        h.tube(("umber-l", "umber")[k % 2], path, 0.032, n=5)
    for a, up in ((0.4, 0.09), (1.7, 0.05), (2.9, 0.1), (4.1, 0.06), (5.3, 0.08)):
        h.tube("umber-l", [(c[0] + math.cos(a) * 0.1, c[1] + 0.05, c[2] + math.sin(a) * 0.1), (c[0] + math.cos(a) * 0.172, c[1] + up, c[2] + math.sin(a) * 0.19)], [0.016, 0.004], n=4)
    # Two curls that got away.
    for s in (-1, 1):
        h.tube("umber-l", [(0.09 + math.sin(t * 8) * 0.03, 0.41 - t * 0.33, s * (0.262 + 0.05 * min(1, t * 3) + 0.018 * math.cos(t * 8))) for t in (j / 9 for j in range(10))],
               [0.02 - 0.0012 * j for j in range(10)], n=4)
    return h


def nan(mood):
    """Round glasses, which make her eyes very large, and a bun that the spare
    needles live in."""
    h = Toy()
    h.ball("skin-n", (0.01, 0.265, 0), (0.55, 0.53, 0.57), n=7, warp=lambda p: (p[0] * (1 + max(0, -p[1]) * 0.2), p[1], p[2] * (1 + max(0, -p[1] + 0.02) * 0.5)),
           hide=lambda p: p[0] < -0.08 and p[1] > 0.02)
    for s in (-1, 1):
        h.ball("skin-n", (-0.02, 0.25, s * 0.288), (0.09, 0.14, 0.07), n=2)
        h.ball("pearl", (-0.012, 0.166, s * 0.312), 0.052, n=2)
        h.ball("rosy", (0.238, 0.165, s * 0.16), (0.055, 0.08, 0.115), n=3)
        loop(h, "hoop", (0.306, 0.282, s * 0.104), 0.086, 0.0085, "x", 14)
        h.tube("hoop", [(0.3, 0.3, s * 0.188), (0.17, 0.305, s * 0.272), (0.0, 0.29, s * 0.298)], 0.0085, n=4)
    h.tube("hoop", [(0.31, 0.3, -0.022), (0.32, 0.308, 0), (0.31, 0.3, 0.022)], 0.0085, n=4)
    brows(h, "silver", mood, [(0.262, 0.41, 0.055), (0.252, 0.42, 0.1), (0.23, 0.402, 0.152)], [0.012, 0.015, 0.007])
    eyes(h, mood, 0.266, 0.28, 0.102, 0.096)
    h.ball("skin-n", (0.3, 0.212, 0), (0.09, 0.07, 0.085), n=3)
    if mood == "-happy":
        laugh(h, 0.262, 0.137, 0.185, True)
    elif mood == "-sleep":
        # Fast asleep, and letting everybody know.
        h.ball("mouth", (0.256, 0.112, 0), (0.05, 0.085, 0.1), n=4), h.soft("white", (0.268, 0.146, 0), (0.03, 0.018, 0.06), 0.008)
    elif mood == "-oh":
        mouth(h, mood, 0.262, 0.13, 0.15, 0.08)
    else:
        h.tube("lip", [(0.256, 0.153, -0.07), (0.28, 0.13, -0.028), (0.28, 0.13, 0.028), (0.256, 0.153, 0.07)], [0.008, 0.012, 0.012, 0.008], n=5)
    cap(h, "silver", (-0.045, 0.332, 0), (0.585, 0.545, 0.62), lambda y: -0.02 + max(0, y - 0.03) * 0.8, 0.75)
    for k in range(15):
        a = (k / 14 - 0.5) * 3.0
        start = (-0.03 + math.cos(a) * 0.245, 0.485 - abs(a) ** 2 * 0.075, math.sin(a) * 0.27)
        end, path = (-0.12 + math.cos(a) * 0.06, 0.61, math.sin(a) * 0.08), []
        for j in range(5):
            q = [start[i] + (end[i] - start[i]) * j / 4 for i in range(3)]
            v = (q[0] + 0.03, q[1] - 0.3, q[2])
            r = math.sqrt((v[0] / 0.292) ** 2 + (v[1] / 0.31) ** 2 + (v[2] / 0.312) ** 2)
            path.append((v[0] / r - 0.03, v[1] / r + 0.3, v[2] / r))
        h.lock(("silver", "silver-l")[k % 2], path, [0.014, 0.036, 0.042, 0.036, 0.026], (-0.03, 0.3, 0), 0.8)
    c = (-0.13, 0.65, 0)
    h.ball("silver", c, (0.29, 0.22, 0.3), n=4)
    for k in range(6):
        a, path = math.tau * k / 6, []
        for j in range(5):
            b, r = a + j / 4 * 1.9, 0.15 - 0.075 * j / 4
            path.append((c[0] + math.cos(b) * r, c[1] - 0.06 + j / 4 * 0.155, c[2] + math.sin(b) * r))
        h.tube(("silver-l", "silver")[k % 2], path, 0.034, n=5)
    for s, end in ((-1, "coral"), (1, "gold")):
        h.limb("needle", (-0.17, 0.6, s * 0.21), (-0.08, 0.72, -s * 0.21), 0.012, n=5), h.ball(end, (-0.075, 0.727, -s * 0.225), 0.05, n=2)
    return h


def dad(mood):
    h = Toy()
    h.soft("skin-d", (0.015, 0.27, 0), (0.54, 0.56, 0.54), (0.25, 0.26, 0.25), n=6, hide=lambda p: p[1] > 0.2)
    # Clipped short: hardly more than a shadow, under the hat.
    h.soft("buzz", (0.008, 0.274, 0), (0.55, 0.572, 0.552), (0.255, 0.266, 0.256), n=5, warp=lambda p: (min(p[0], -0.03 + max(0, p[1] - 0.12) * 1.75), max(p[1], -0.03 - min(0, p[0] + 0.1) * -0.5), p[2]),
           hide=lambda p: p[1] > 0.19)
    for s in (-1, 1):
        h.ball("skin-d", (0.0, 0.25, s * 0.28), (0.1, 0.15, 0.08), n=3)
        h.ball("blush", (0.245, 0.195, s * 0.16), (0.05, 0.05, 0.085), n=3)
        # A moustache that comes down past the corners.
        h.tube("whisker", [(0.296, 0.166, s * 0.006), (0.29, 0.158, s * 0.045), (0.274, 0.146, s * 0.085), (0.252, 0.092, s * 0.122)], [0.03, 0.031, 0.026, 0.009], n=6)
    brows(h, "umber-l", mood, [(0.272, 0.412, 0.048), (0.27, 0.404, 0.1), (0.245, 0.376, 0.158)], [0.017, 0.018, 0.009], True)
    eyes(h, mood, 0.274, 0.3, 0.092, 0.07, True)
    h.ball("skin-d", (0.315, 0.245, 0), (0.12, 0.1, 0.11), n=4)
    loop(h, "steel", (0.34, 0.199, 0), 0.024, 0.0058, "x")
    if mood == "-oh":
        h.ball("mouth", (0.268, 0.094, 0), (0.05, 0.085, 0.12), n=4), h.soft("white", (0.285, 0.122, 0), (0.025, 0.02, 0.08), 0.01)
    elif mood == "-happy":
        laugh(h, 0.268, 0.115, 0.12)
    elif mood == "-sleep":
        h.ball("mouth", (0.272, 0.108, 0), (0.04, 0.045, 0.05), n=3)
    else:
        h.ball("lip", (0.268, 0.108, 0), (0.05, 0.036, 0.1), n=3)
    # A tuft and a beard.
    h.ball("whisker", (0.268, 0.072 if mood != "-oh" else 0.042, 0), (0.035, 0.034, 0.05), n=2)
    h.ball("whisker", (0.2, 0.02, 0), (0.17, 0.085, 0.24), n=4)
    for k in range(7):
        z = (k - 3) * 0.03
        h.tube(("whisker-l", "whisker")[k % 2], [(0.268 - abs(z) * 0.5, 0.036 - abs(z) * 0.1, z), (0.256 - abs(z) * 0.6, -0.028 + abs(z) * 0.25, z * 1.1)], [0.024, 0.007], n=5)
    # He was only going to rest his eyes.
    rim = [(0.0 + math.cos(math.tau * (k % 14) / 14) * 0.272, 0.455 + math.cos(math.tau * (k % 14) / 14) * 0.02, math.sin(math.tau * (k % 14) / 14) * 0.275) for k in range(15)]
    h.tube("fluff", rim, 0.052, n=7)
    h.tube("santa", [(0.0, 0.45, 0), (-0.012, 0.53, 0.0), (-0.03, 0.605, 0.012), (-0.055, 0.665, 0.045), (-0.08, 0.7, 0.1), (-0.097, 0.698, 0.165), (-0.108, 0.65, 0.235), (-0.11, 0.575, 0.285), (-0.11, 0.5, 0.31)],
           [0.268, 0.254, 0.218, 0.17, 0.127, 0.099, 0.075, 0.053, 0.034], n=16)
    h.ball("fluff", (-0.11, 0.455, 0.318), 0.12, n=3)
    return h


def santa(mood):
    """Cheeks like apples, and a beard that has had centuries to grow."""
    h = Toy()
    h.ball("skin-m", (0.01, 0.275, 0), (0.57, 0.54, 0.58), n=6, hide=lambda p: p[1] > 0.21 or p[0] < 0 and p[1] < -0.12)
    for s in (-1, 1):
        h.ball("skin-m", (-0.01, 0.25, s * 0.29), (0.1, 0.15, 0.08), n=3)
        h.ball("rosy", (0.232, 0.205, s * 0.165), (0.1, 0.105, 0.125), n=3)
        h.tube("beard-l", [(0.318, 0.172, s * 0.008), (0.325, 0.162, s * 0.06), (0.3, 0.142, s * 0.125), (0.262, 0.15, s * 0.182), (0.24, 0.196, s * 0.212)], [0.042, 0.05, 0.042, 0.024, 0.006], n=6)
    brows(h, "beard-l", mood, [(0.276, 0.402, 0.045), (0.275, 0.412, 0.1), (0.243, 0.388, 0.17)], [0.022, 0.03, 0.012], True)
    eyes(h, mood, 0.274, 0.305, 0.094, 0.07, True)
    h.ball("rosy", (0.33, 0.238, 0), (0.12, 0.112, 0.125), n=4)
    if mood == "-oh":
        h.ball("mouth", (0.298, 0.088, 0), (0.06, 0.09, 0.115), n=4)
    elif mood == "-happy":
        laugh(h, 0.3, 0.105, 0.14)
    else:
        h.ball("lip", (0.3, 0.098, 0), (0.05, 0.036, 0.085), n=3)
    # The beard: a bib from ear to ear, and curls all along it.
    h.ball("beard-l", (0.1, 0.03, 0), (0.42, 0.44, 0.6), n=5, warp=lambda p: (p[0] * (1 - max(0, -p[1]) * 0.5), p[1] * (1.5 if p[1] < 0 else 1), p[2] * (1 - max(0, -p[1]) * 1.4)),
           hide=lambda p: p[1] > 0.08 or p[0] < -0.16)
    for k in range(9):
        t = (k - 4) / 4
        x, z = 0.275 - abs(t) ** 1.7 * 0.2, t * 0.25
        long = 0.29 - abs(t) ** 1.5 * 0.17
        h.tube(("beard-l", "beard")[k % 2], [(x - 0.02, 0.06, z), (x + 0.02, -0.03, z * 0.98), (x, -long * 0.72, z * 0.78), (x + 0.03, -long, z * 0.6), (x + 0.055, -long + 0.05, z * 0.56)],
               [0.045, 0.066, 0.062, 0.04, 0.01], n=6)
    # What is left of his hair keeps his neck warm.
    h.ball("beard", (-0.06, 0.24, 0), (0.55, 0.5, 0.63), n=5, warp=lambda p: (min(p[0], 0.1 - max(0, 0.1 - p[1]) * 0.35), p[1], p[2]), hide=lambda p: p[1] > 0.2)
    for k in range(9):
        t = (k / 8 - 0.5) * 2.7
        x, z = -math.cos(t) * 0.27 - 0.05, math.sin(t) * 0.3
        h.tube(("beard", "beard-l")[k % 2], [(x * 0.9, 0.18, z * 0.95), (x, 0.06, z), (x * 1.16, 0.0 + 0.02 * (k % 2), z * 1.1)], [0.07, 0.066, 0.012], n=5)
    rim = [(0.0 + math.cos(math.tau * (k % 14) / 14) * 0.285, 0.462 + math.cos(math.tau * (k % 14) / 14) * 0.02, math.sin(math.tau * (k % 14) / 14) * 0.29) for k in range(15)]
    h.tube("fluff", rim, 0.06, n=7)
    h.tube("santa", [(0.0, 0.46, 0), (-0.012, 0.55, 0.0), (-0.035, 0.64, -0.012), (-0.07, 0.715, -0.045), (-0.11, 0.758, -0.105), (-0.14, 0.755, -0.18), (-0.158, 0.7, -0.255), (-0.165, 0.615, -0.305), (-0.165, 0.53, -0.33)],
           [0.28, 0.268, 0.234, 0.185, 0.14, 0.109, 0.082, 0.058, 0.036], n=16)
    h.ball("fluff", (-0.165, 0.475, -0.34), 0.14, n=3)
    return h


# --- Bodies ------------------------------------------------------------------------

def child(stuff, edge, button, high, wide, hips, arm, leg, fore, shin, palm):
    """A pyjama top with a collar and a row of buttons, and trousers that are
    a little too long. `arm` and `leg` are how long, how thick at the top and
    how thick at the joint."""
    trunk, body = Toy(), Toy()
    trunk.ball(stuff, (0, 0, 0), hips)
    profile = [(0.0, high), (0.42 * wide, high - 0.005), (0.78 * wide, high - 0.05), (0.96 * wide, high - 0.14), (wide, high * 0.5), (0.985 * wide, 0.06), (0.97 * wide, 0.0), (0.0, -0.04)]
    body.lathe(stuff, (0, 0, 0), profile, scale=(0.92, 1.05))
    body.lathe(edge, (0, 0, 0), [(0.9 * wide, 0.034), (1.03 * wide, 0.012), (0.98 * wide, -0.03), (0.0, -0.045)], scale=(0.92, 1.05))
    body.lathe(edge, (0.006, high - 0.012, 0), [(0.4 * wide, 0.03), (0.56 * wide, 0.018), (0.6 * wide, -0.004), (0.48 * wide, -0.03)], scale=(0.95, 1.1), n=14)
    front = lambda y: 0.92 * next(r1 + (r0 - r1) * (y - y1) / (y0 - y1) for (r0, y0), (r1, y1) in zip(profile, profile[1:]) if y >= y1)
    body.tube(edge, [(front(y) + 0.001, y, 0) for y in (0.0, high * 0.3, high * 0.6, high - 0.08, high - 0.035)], 0.012, n=5)
    for k in range(3):
        y = high * (0.22 + 0.24 * k)
        body.ball(button, (front(y) + 0.012, y, 0), 0.03, n=2)
    upper, hand, thigh, foot = Toy(), Toy(), Toy(), Toy()
    up, r0, r1 = arm
    upper.limb(stuff, (0, 0, 0), (0, -up, 0), r0, r1)
    hand.limb(stuff, (0, 0, 0), (0, -fore, 0), r1, r1 * 0.95), hand.limb(edge, (0, -fore - 0.018, 0), (0, -fore - 0.028, 0), r1 * 0.99)
    hand.ball("skin", (0, palm, 0), (0.115, 0.128, 0.106)), hand.limb("skin", (0.03, palm + 0.015, 0), (0.073, palm - 0.005, 0), 0.027, 0.021)
    up, r0, r1 = leg
    thigh.limb(stuff, (0, 0, 0), (0, -up, 0), r0, r1)
    foot.limb(stuff, (0, 0, 0), (0, -shin, 0), r1, r1), foot.limb(edge, (0, -shin - 0.016, 0), (0, -shin - 0.022, 0), r1 * 1.04)
    return {"hips": trunk, "body": body, "arm": upper, "hand": hand, "thigh": thigh, "foot": foot}


def children():
    agnes = child("hearts", "pink-d", "gold", 0.4, 0.18, (0.34, 0.28, 0.38), (0.15, 0.075, 0.066), (0.11, 0.105, 0.095), 0.1, 0.06, -0.185)
    f = agnes["foot"]
    # Slippers with rabbits on them.
    f.soft("sole", (0.045, -0.178, 0), (0.25, 0.045, 0.155), (0.075, 0.02, 0.075), n=2), f.ball("pink-l", (0.045, -0.135, 0), (0.24, 0.125, 0.15))
    for s in (-1, 1):
        f.tube("pink-l", [(0.115, -0.09, s * 0.026), (0.1, -0.04, s * 0.04), (0.066, 0.004, s * 0.056)], [0.02, 0.024, 0.012], n=5)
        f.ball("eye", (0.146, -0.118, s * 0.03), 0.017, n=1)
    f.ball("pink", (0.166, -0.133, 0), 0.02, n=1)
    amund = child("spooks", "ember", "creeper", 0.465, 0.186, (0.34, 0.28, 0.39), (0.17, 0.082, 0.07), (0.15, 0.108, 0.094), 0.1, 0.11, -0.195)
    f = amund["foot"]
    # Monster feet.
    f.soft("creeper-d", (0.05, -0.243, 0), (0.27, 0.045, 0.16), (0.08, 0.02, 0.078), n=2), f.ball("creeper", (0.045, -0.195, 0), (0.26, 0.135, 0.156))
    for s in (-1, 0, 1):
        f.tube("sole", [(0.14 - abs(s) * 0.014, -0.196, s * 0.046), (0.188 - abs(s) * 0.018, -0.226, s * 0.052)], [0.022, 0.007], n=5)
    alma = child("bears", "navy", "line", 0.495, 0.182, (0.33, 0.29, 0.38), (0.19, 0.08, 0.068), (0.2, 0.104, 0.088), 0.12, 0.15, -0.215)
    f = alma["foot"]
    # Woollen socks, which slide.
    f.limb("wool", (0, -0.19, 0), (0, -0.24, 0), 0.064), f.ball("wool", (0.05, -0.262, 0), (0.25, 0.115, 0.14)), f.ball("coral", (0.128, -0.264, 0), (0.1, 0.1, 0.122), n=3), f.ball("coral", (-0.04, -0.262, 0), (0.085, 0.1, 0.112), n=3)
    f.limb("coral", (0, -0.196, 0), (0, -0.202, 0), 0.068)
    return {"agnes": agnes, "amund": amund, "alma": alma}


class Figure:
    """A trunk's outline, from the hem of a top up to the neck."""

    def __init__(self, profile, deep, wide, skin):
        self.profile, self.deep, self.wide, self.skin = profile, deep, wide, skin
        self.low, self.top = profile[0][0], profile[-1][0]

    def girth(self, y):
        for (a, r), (b, q) in zip(self.profile, self.profile[1:]):
            if y <= b:
                t = (y - a) / (b - a)
                return r + (q - r) * (t * t * (3 - 2 * t) * 0.35 + t * 0.65)
        return self.profile[-1][1]

    def on(self, t, y, out=0.0):
        r = self.girth(y) + out
        return (math.cos(t) * r * self.deep, y, math.sin(t) * r * self.wide)


MOM = Figure(((-0.26, 0.392), (-0.1, 0.376), (0.02, 0.362), (0.14, 0.35), (0.27, 0.345), (0.4, 0.343), (0.52, 0.318), (0.61, 0.262), (0.68, 0.18), (0.73, 0.12)), 0.88, 1.04, "skin-m")
NAN = Figure(((-0.22, 0.405), (-0.1, 0.4), (0.02, 0.39), (0.14, 0.375), (0.27, 0.36), (0.38, 0.335), (0.47, 0.29), (0.55, 0.21), (0.6, 0.14), (0.63, 0.11)), 0.9, 1.0, "skin-n")
SANTA = Figure(((-0.3, 0.43), (-0.16, 0.452), (0.0, 0.468), (0.16, 0.47), (0.3, 0.452), (0.44, 0.415), (0.56, 0.36), (0.67, 0.275), (0.75, 0.19), (0.81, 0.13)), 1.0, 1.02, "skin-m")
DAD = Figure(((-0.24, 0.352), (-0.1, 0.335), (0.1, 0.325), (0.3, 0.336), (0.45, 0.348), (0.57, 0.332), (0.67, 0.262), (0.74, 0.18), (0.79, 0.12)), 0.84, 1.08, "skin-d")


def pyjamas(who):
    """The family set: red tartan, edged in white."""
    his, on, top, low = who is DAD, who.on, who.top, who.low
    deep = 0.37 * (top - low) / 0.99
    vee = top - deep
    hips, body, arm, hand, thigh, foot = (Toy() for _ in range(6))
    hips.soft("tartan", (0, -0.04, 0), (0.43, 0.3, 0.56) if his else (0.5, 0.29, 0.64), 0.14)
    body.surface("tartan", [[on(math.tau * k / 20, top + (low - top) * j / 10) for k in range(21)] for j in range(11)])
    body.tube("line", [on(math.tau * (k % 20) / 20, low + 0.005) for k in range(21)], 0.012, n=4)
    body.limb(who.skin, (0.0, top - 0.07, 0), (0.01, top + 0.09, 0), 0.115, n=12)
    # Skin in a V, between lapels edged in white.
    ys = [top - deep * k / 6 for k in range(7)]
    open_ = lambda y: 0.62 * (y - vee) / deep
    body.surface(who.skin, [[on(-open_(y) + 2 * open_(y) * k / 4, y, 0.008) for k in range(5)] for y in ys])

    def edge(y):
        u = (y - vee) / deep
        return open_(y) + (0.62 * math.sin(math.pi * min(1, u * 1.15) * 0.62) if u < 0.62 else 0.66)

    for s in (-1, 1):
        rows = [[on(s * (open_(y) + (edge(y) - open_(y)) * k / 3), y, 0.024 if k else 0.012) for k in range(4)] for y in ys]
        body.surface("tartan-d", rows if s > 0 else [row[::-1] for row in rows])
        body.tube("line", [rows[0][0]] + [row[-1] for row in rows], 0.011, n=4)
    body.tube("line", [on(0, low + (vee - low) * k / 4, 0.006) for k in range(5)], 0.011, n=4)
    for k in range(3):
        body.ball("line", on(0.09, vee - 0.07 - 0.13 * k, 0.008), 0.036, n=2)
    if not his:
        body.tube("hoop", [on(t * 0.85, 0.57 + 0.12 * t * t, 0.014) for t in (k / 5 - 1 for k in range(11))], 0.0065, n=4)
        x, y, _ = on(0, 0.545, 0.018)
        loop(body, "hoop", (x, y, 0), 0.027, 0.007, "x", 10)
    a0, a1, a2, up, fore = (0.128, 0.11, 0.1, 0.3, 0.25) if his else (0.126, 0.109, 0.1, 0.27, 0.2)
    arm.limb("tartan", (0, 0, 0), (0, -up, 0), a0, a1)
    hand.limb("tartan", (0, 0, 0), (0, -fore, 0), a1, a2), hand.limb("tartan-d", (0, -fore - 0.02, 0), (0, -fore - 0.035, 0), a2 + 0.007), hand.limb("line", (0, -fore + 0.005, 0), (0, -fore, 0), a2 + 0.013)
    l0, l1, l2, up, fore = (0.15, 0.13, 0.122, 0.36, 0.29) if his else (0.172, 0.14, 0.134, 0.32, 0.25)
    thigh.limb("tartan", (0, 0, 0), (0, -up, 0), l0, l1)
    foot.limb("tartan", (0, 0, 0), (0, -fore, 0), l1, l2), foot.limb("line", (0, -fore - 0.015, 0), (0, -fore - 0.02, 0), l2 + 0.004)
    if his:
        hand.ball("skin-d", (0, -0.4, 0), (0.18, 0.2, 0.165)), hand.limb("skin-d", (0.05, -0.37, 0.02), (0.105, -0.41, 0.02), 0.042, 0.034)
        foot.limb("skin-d", (0, -0.3, 0), (0, -0.38, 0), 0.08), foot.soft("sole", (0.075, -0.468, 0), (0.42, 0.05, 0.23), (0.11, 0.024, 0.11), n=2), foot.ball("slipper", (0.075, -0.405, 0), (0.4, 0.17, 0.235))
    else:
        hand.ball("skin-m", (0, -0.345, 0), (0.17, 0.195, 0.155)), hand.limb("skin-m", (0.045, -0.32, 0.02), (0.1, -0.355, 0.02), 0.039, 0.032)
        foot.soft("slipper-d", (0.07, -0.42, 0), (0.4, 0.06, 0.22), (0.12, 0.028, 0.11), n=2), foot.ball("slipper-m", (0.06, -0.37, 0), (0.37, 0.18, 0.215)), foot.ball("fluff", (0.13, -0.29, 0), (0.12, 0.09, 0.14), n=3)
    return {"hips": hips, "body": body, "arm": arm, "hand": hand, "thigh": thigh, "foot": foot}


def nightgown():
    """Grandma's: roses, a shawl, and in each hand a needle."""
    on, top, low = NAN.on, NAN.top, NAN.low
    hips, body, arm, hand, thigh, foot, knitting = (Toy() for _ in range(7))
    hips.soft("roses", (0, -0.04, 0), (0.54, 0.3, 0.66), 0.14)
    body.surface("roses", [[on(math.tau * k / 20, top + (low - top) * j / 9) for k in range(21)] for j in range(10)])
    body.tube("line", [on(math.tau * (k % 20) / 20, low + 0.005) for k in range(21)], 0.013, n=4)
    body.limb("skin-n", (0.0, top - 0.07, 0), (0.01, top + 0.09, 0), 0.11, n=12)
    body.tube("line", [on(math.tau * (k % 16) / 16, top - 0.03, 0.02) for k in range(17)], 0.026, n=5)
    # The shawl lies round her shoulders and hangs in a point behind.
    rows = []
    for j, (y, out) in enumerate(((0.6, 0.015), (0.55, 0.05), (0.47, 0.105), (0.38, 0.135), (0.28, 0.14), (0.19, 0.135))):
        row = []
        for k in range(19):
            t = 0.42 + (math.tau - 0.84) * k / 18
            drop = (j / 5) ** 1.5 * (0.17 * max(0, -math.cos(t)) ** 3 - 0.06 * max(0, math.cos(t)))
            row.append(on(t, y - drop, out))
        rows.append(row)
    body.surface("shawl", rows)
    for j, thick in ((2, 0.011), (4, 0.011), (5, 0.02)):
        body.tube("shawl-l", rows[j], thick, n=4)
    for k in range(1, 18, 1):
        body.ball("shawl-l", (rows[5][k][0], rows[5][k][1] - 0.025, rows[5][k][2]), 0.036, n=1)
    body.ball("gold", on(0, 0.42, 0.03), (0.04, 0.075, 0.075), n=2), body.ball("coral", on(0, 0.42, 0.05), 0.04, n=2)
    arm.limb("roses", (0, 0, 0), (0, -0.25, 0), 0.118, 0.105)
    hand.limb("roses", (0, 0, 0), (0, -0.17, 0), 0.105, 0.096), hand.limb("line", (0, -0.185, 0), (0, -0.195, 0), 0.103)
    hand.ball("skin-n", (0, -0.3, 0), (0.155, 0.175, 0.145)), hand.limb("skin-n", (0.045, -0.28, 0.0), (0.09, -0.31, 0.0), 0.036, 0.03)
    hand.limb("needle", (-0.1, -0.27, 0), (0.27, -0.375, 0), 0.0125, n=5), hand.ball("coral", (-0.11, -0.268, 0), 0.05, n=2)
    thigh.limb("roses", (0, 0, 0), (0, -0.3, 0), 0.17, 0.142)
    foot.limb("wool", (0, 0, 0), (0, -0.2, 0), 0.115, 0.095)
    for y in (-0.06, -0.12):
        foot.limb("coral", (0, y, 0), (0, y - 0.012, 0), 0.114 + y * 0.06)
    foot.soft("shawl", (0.06, -0.322, 0), (0.36, 0.045, 0.21), (0.12, 0.022, 0.1), n=2), foot.ball("shawl-l", (0.055, -0.275, 0), (0.34, 0.17, 0.205)), foot.ball("fluff", (0.13, -0.205, 0), (0.12, 0.09, 0.14), n=3)
    # Whatever it is going to be, it is long.
    path = [(0.25, 0.23), (0.32, 0.17), (0.4, 0.125), (0.475, 0.06), (0.515, -0.05), (0.525, -0.17), (0.53, -0.29), (0.535, -0.41), (0.55, -0.52), (0.6, -0.61), (0.7, -0.635), (0.8, -0.635)]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        w = 0.15 + 0.012 * math.sin(i * 2.1)
        knitting.surface(("coral", "line", "shawl", "line")[i % 4], [[(x, y, w), (x + 0.012, y + 0.012, 0), (x, y, -w)] for x, y in (a, b)])
        knitting.surface(("coral", "line", "shawl", "line")[i % 4], [[(x, y, -w), (x, y, w)] for x, y in (a, b)])
    knitting.ball("coral", (0.72, -0.56, 0.42), 0.19, n=3)
    for k in range(3):
        a = k * 1.05
        knitting.tube("rosy", [(0.72 + math.cos(t) * 0.098 * math.cos(a), -0.56 + math.sin(t) * 0.098, 0.42 + math.cos(t) * 0.098 * math.sin(a)) for t in (math.tau * (j % 10) / 10 for j in range(11))], 0.007, n=3)
    knitting.tube("coral", [(0.8, -0.63, 0.1), (0.86, -0.64, 0.25), (0.8, -0.63, 0.38)], 0.008, n=3)
    return {"hips": hips, "body": body, "arm": arm, "hand": hand, "thigh": thigh, "foot": foot, "knitting": knitting}


def suit():
    """The red one, for work, and the socks he hopes that nobody will see."""
    on, top, low = SANTA.on, SANTA.top, SANTA.low
    hips, body, arm, hand, thigh, foot, sack, lantern = (Toy() for _ in range(8))
    hips.soft("santa", (0, -0.05, 0), (0.6, 0.32, 0.72), 0.15)
    body.surface("santa", [[on(math.tau * k / 24, top + (low - top) * j / 11) for k in range(25)] for j in range(12)])
    body.tube("fluff", [on(math.tau * (k % 18) / 18, low + 0.02, 0.005) for k in range(19)], 0.055, n=6)
    body.tube("fluff", [on(0, y, 0.0) for y in (low + 0.03, -0.1, 0.05, 0.2, 0.35, 0.48, 0.6)], 0.042, n=6)
    # A belt that has seen better days.
    belt = (0.1, 0.0)
    body.surface("boot", [[on(math.tau * k / 24, y, 0.022) for k in range(25)] for y in belt])
    for y in belt:
        body.tube("boot", [on(math.tau * (k % 24) / 24, y, 0.012) for k in range(25)], 0.014, n=4)
    x = on(0, 0.05, 0.05)[0]
    body.soft("gold", (x, 0.05, 0), (0.03, 0.16, 0.18), 0.02), body.soft("boot", (x + 0.012, 0.05, 0), (0.02, 0.095, 0.11), 0.01)
    body.limb("fluff", (0.0, top - 0.06, 0), (0.0, top + 0.02, 0), 0.17, n=12)
    arm.limb("santa", (0, 0, 0), (0, -0.28, 0), 0.142, 0.125)
    hand.limb("santa", (0, 0, 0), (0, -0.22, 0), 0.125, 0.112), hand.limb("fluff", (0, -0.235, 0), (0, -0.262, 0), 0.128)
    hand.ball("mitten", (0, -0.375, 0), (0.18, 0.2, 0.165)), hand.limb("mitten", (0.05, -0.345, 0.02), (0.105, -0.385, 0.02), 0.043, 0.036)
    thigh.limb("santa", (0, 0, 0), (0, -0.33, 0), 0.185, 0.158)
    foot.limb("santa", (0, 0, 0), (0, -0.06, 0), 0.158, 0.15)
    foot.limb("fluff", (0, -0.09, 0), (0, -0.115, 0), 0.158)
    # Stripes, a hole, and a toe.
    foot.limb("wool", (0, -0.12, 0), (0, -0.36, 0), 0.112, 0.1)
    for y in (-0.19, -0.26, -0.33):
        foot.limb("coral", (0, y, 0), (0, y - 0.014, 0), 0.113 + (y + 0.19) * 0.06)
    foot.ball("wool", (0.07, -0.385, 0), (0.39, 0.145, 0.22)), foot.ball("coral", (0.19, -0.386, 0), (0.17, 0.132, 0.2), n=3), foot.ball("skin-m", (0.268, -0.388, -0.045), (0.07, 0.07, 0.072), n=2)
    # On his back, for the time being.
    sack.ball("sack", (-0.62, 0.24, -0.06), (0.62, 0.78, 0.86), n=5, warp=lambda p: (p[0], p[1] * (1.0 if p[1] < 0 else 1.05), p[2] * (1 - max(0, p[1]) * 0.8)))
    sack.tube("sack", [(-0.58, 0.6, -0.16), (-0.42, 0.76, -0.26), (-0.18, 0.83, -0.33), (-0.02, 0.8, -0.35)], [0.17, 0.09, 0.07, 0.09], n=8)
    sack.tube("gold", [(-0.42 + math.cos(math.tau * (k % 10) / 10) * 0.06, 0.755 + math.cos(math.tau * (k % 10) / 10) * -0.06, -0.26 + math.sin(math.tau * (k % 10) / 10) * 0.1) for k in range(11)], 0.02, n=4)
    for x, y, z, w, tilt, colour in ((-0.86, 0.34, 0.2, 0.2, 14, "coral"), (-0.9, 0.12, -0.2, 0.22, -20, "creeper"), (-0.78, 0.5, -0.2, 0.18, 30, "gold")):
        sack.soft(colour, (x, y, z), (w * 0.6, w, w), 0.02, turn=(tilt, 0, 0))
    # A lantern, which hangs from its ring.
    lantern.tube("boot", [(math.cos(math.pi * k / 8) * 0.075, 0.0 + math.sin(math.pi * k / 8) * 0.09, 0) for k in range(9)], 0.0095, n=4)
    lantern.lathe("boot", (0, 0, 0), [(0.0, 0.045), (0.035, 0.035), (0.05, 0.0), (0.105, -0.025), (0.105, -0.045), (0.0, -0.05)], n=10)
    lantern.lathe("boot", (0, 0, 0), [(0.0, -0.215), (0.105, -0.218), (0.115, -0.26), (0.0, -0.262)], n=10)
    lantern.lathe("glow", (0, 0, 0), [(0.0, -0.048), (0.074, -0.052), (0.088, -0.13), (0.074, -0.214), (0.0, -0.218)], n=10)
    for k in range(4):
        a = math.tau * (k + 0.5) / 4
        lantern.limb("boot", (math.cos(a) * 0.095, -0.04, math.sin(a) * 0.095), (math.cos(a) * 0.095, -0.22, math.sin(a) * 0.095), 0.0095, n=4)
    return {"hips": hips, "body": body, "arm": arm, "hand": hand, "thigh": thigh, "foot": foot, "sack": sack, "lantern": lantern}


HEADS = {"agnes": agnes, "amund": amund, "alma": alma, "mom": mom, "dad": dad, "nan": nan, "santa": santa}


def moods(who):
    return MOODS + ((PLEASE, SLY) if who == "agnes" else ())


def glass():
    """Of water. ONE."""
    g = Toy()
    g.lathe("water", (0, 0, 0), [(0.0, 0.04), (0.046, 0.04)], n=10)
    g.lathe("glass", (0, 0, 0), [(0.045, 0.04), (0.049, 0.075), (0.056, 0.075), (0.052, 0.04), (0.041, -0.07), (0.0, -0.07)], n=10)
    return g


def models():
    out = {"glass": glass(), "agnes-knot": knot()}
    for who, parts in (children() | {"mom": pyjamas(MOM), "dad": pyjamas(DAD), "nan": nightgown(), "santa": suit()}).items():
        out |= {f"{who}-{name}": part for name, part in parts.items()}
        out |= {f"{who}-head{mood}": HEADS[who](mood) for mood in moods(who)}
    return out
