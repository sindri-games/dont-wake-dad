"""What there is only on Christmas Eve and on the morning after it: presents
that a child made and wrapped, what Santa leaves behind, the light of day, and
what everybody got."""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFont

import cloth
from glb import Paint
from house import WINDOWS
from rooms import PAINT as ROOMS, little, parcel
from toy import Toy, heart, star

FONT = str(pathlib.Path(__file__).resolve().parents[1] / "assets/fonts/LilitaOne-Regular.ttf")
FIR = [(0, 0.5), (-0.2, 0.18), (-0.1, 0.18), (-0.32, -0.12), (-0.16, -0.12), (-0.4, -0.42), (0.4, -0.42), (0.16, -0.12), (0.32, -0.12), (0.1, 0.18), (0.2, 0.18)]


def crayons():
    """Wrapping paper, by hand."""
    c = cloth.Cloth("#f6e7c8", 0.34, 0.3)
    for colour, shape, x, y, turn in (("#e8564f", heart(0.1), 0.06, 0.07, -14), ("#3f7fd8", star(0.11), 0.19, 0.06, 12), ("#e8564f", star(0.09), 0.3, 0.13, -8),
                                      ("#3a9a58", [(px * 0.11, py * 0.12) for px, py in FIR], 0.1, 0.2, 7), ("#f0a52e", star(0.1), 0.22, 0.2, 20), ("#a05ac8", heart(0.08), 0.31, 0.26, 12)):
        c.shape(colour, shape, x, y, turn=turn)
    return c


def page(wide, high, ground, words, ink, size, fine=512):
    """A sheet of that many metres with something written on it, for the one
    side of a box that is as large."""
    def draw(w, h):
        out = Image.new("RGB", (round(w * fine), round(h * fine)), ground)
        d, font = ImageDraw.Draw(out), ImageFont.truetype(FONT, round(size * fine))
        d.multiline_text((wide * fine / 2, high * fine / 2), words, fill=ink, font=font, anchor="mm", align="center", spacing=round(size * fine * 0.12))
        return out
    return draw


SIGN, COUPON = (0.5, 0.3), (0.26, 0.17)
PAINT = ROOMS | {
    "crayons": Paint("#f6e7c8", 0.9, cloth=crayons()), "soot": Paint("#4a4356", 1, "#5a4f6e", 0.16), "soot-l": Paint("#6d6580", 1, "#7d6f98", 0.2),
    "string-r": Paint("#d63d45", 0.9), "string-g": Paint("#2f9556", 0.9), "string-b": Paint("#3f7fd8", 0.9),
    "deer": Paint("#9a653f", 0.95), "deer-l": Paint("#dcb88c", 0.95), "horn": Paint("#e9d3a8", 0.85), "nose": Paint("#ff5a48", 0.4, "#ff2c1c", 2.6), "carrot": Paint("#ff8a35", 0.8), "leaf": Paint("#58b25a", 0.9), "outside": Paint("#23306e", 1, "#2a3b8c", 0.5), "pane": Paint("#8fa8de", 0.3),
    "day": Paint("#a9d4f5", 1, "#7fb9ee", 0.55), "teddy": Paint("#c98d54", 0.95), "teddy-l": Paint("#f0d3a6", 0.95),
    "says-sign": Paint("#fff3d6", 0.8, cloth=page(*SIGN, "#fff3d6", "DO NOT\nWAKE", "#d63d45", 0.115), fine=512),
    "says-coupon": Paint("#ffe3ee", 0.8, cloth=page(*COUPON, "#ffe3ee", "1 NAP", "#d63d45", 0.075), fine=512),
}

# How high each of the child's own presents is, by its slot in nights.py: they
# are carried in a pile.
HIGH = (0.1, 0.12, 0.2, 0.22, 0.15, 0.15)


def bow(m, paint, y, size=1.0):
    """Tied by somebody who has only just learned to."""
    for s in (-1, 1):
        m.tube(paint, [(0, y, 0), (s * 0.05 * size, y + 0.055 * size, 0.02), (s * 0.12 * size, y + 0.035 * size, 0.0), (s * 0.06 * size, y + 0.008, -0.02), (0, y, 0)], 0.013, n=5)
    m.tube(paint, [(0, y, 0), (0.05 * size, y + 0.012, 0.06 * size), (0.04 * size, y + 0.004, 0.12 * size)], 0.012, n=5)
    m.tube(paint, [(0, y, 0), (-0.03 * size, y + 0.012, 0.07 * size), (-0.07 * size, y + 0.004, 0.1 * size)], 0.012, n=5)


def tied(m, paint, w, h, d):
    m.box(paint, (0, h / 2, 0), (0.024, h + 0.014, d + 0.014)), m.box(paint, (0, h / 2, 0), (w + 0.014, h + 0.014, 0.024))
    bow(m, paint, h + 0.01)


def mine():
    mom, dad, nan, dustin, dog, santa = (Toy() for _ in range(6))
    # An envelope with a heart on it, a board, and something long and soft.
    mom.soft("crayons", (0, 0.045, 0), (0.44, 0.08, 0.32), 0.025), mom.cutout("string-r", heart(0.24), 0.03, (0, 0.09, 0), (-90, 0, 0))
    dad.soft("crayons", (0, 0.055, 0), (0.46, 0.1, 0.36), 0.02), tied(dad, "string-g", 0.46, 0.105, 0.36)
    nan.limb("crayons", (-0.13, 0.1, 0), (0.13, 0.1, 0), 0.1)
    for s in (-1, 1):
        nan.spun("crayons", (s * 0.2, 0.1, 0), (s, 0, 0), [(0.0, 0.03), (0.05, 0.075), (0.09, 0.09), (0.085, 0.03), (0.06, 0.0)], 9)
        nan.spun("string-b", (s * 0.2, 0.1, 0), (s, 0, 0), [(-0.02, 0.04), (0.0, 0.052), (0.02, 0.04)], 9)
    # A hat box, a bone, and a round tin with a star on it.
    dustin.lathe("crayons", (0, 0, 0), [(0.0, 0.205), (0.165, 0.205), (0.175, 0.19), (0.175, 0.0), (0.0, 0.0)], n=18), dustin.lathe("string-b", (0, 0, 0), [(0.168, 0.2), (0.184, 0.19), (0.184, 0.15), (0.176, 0.145)], n=18), bow(dustin, "string-b", 0.205)
    dog.limb("crayons", (-0.13, 0.075, 0), (0.13, 0.075, 0), 0.06)
    for s in (-1, 1):
        for t in (-1, 1):
            dog.ball("crayons", (s * 0.17, 0.075, t * 0.062), 0.145, n=4)
    dog.spun("string-r", (0, 0.075, 0), (1, 0, 0), [(-0.02, 0.055), (0.0, 0.068), (0.02, 0.055)], 10), bow(dog, "string-r", 0.135, 0.9)
    santa.lathe("crayons", (0, 0, 0), [(0.0, 0.12), (0.155, 0.12), (0.165, 0.105), (0.165, 0.0), (0.0, 0.0)], n=18), santa.lathe("string-g", (0, 0, 0), [(0.158, 0.118), (0.173, 0.108), (0.173, 0.078), (0.166, 0.072)], n=18)
    santa.cutout("gold", star(0.24), 0.03, (0, 0.13, 0), (-90, 0, 0))
    return [mom, dad, nan, dustin, dog, santa]


def teddy():
    """Sitting, looking along +Z."""
    m = Toy()
    m.ball("teddy", (0, 0.13, 0), (0.22, 0.25, 0.2), n=4), m.ball("teddy-l", (0, 0.12, 0.05), (0.15, 0.17, 0.13), n=3), m.ball("teddy", (0, 0.32, 0.01), (0.22, 0.2, 0.19), n=4)
    m.ball("teddy-l", (0, 0.295, 0.095), (0.1, 0.08, 0.07), n=3), m.ball("eye", (0, 0.31, 0.13), (0.036, 0.026, 0.024), n=2)
    for s in (-1, 1):
        m.ball("teddy", (s * 0.09, 0.41, 0), (0.08, 0.08, 0.05), n=3), m.ball("eye", (s * 0.045, 0.345, 0.095), 0.024, n=2)
        m.limb("teddy", (s * 0.09, 0.2, 0.02), (s * 0.16, 0.12, 0.08), 0.045, 0.04), m.limb("teddy", (s * 0.06, 0.05, 0.05), (s * 0.1, 0.045, 0.17), 0.05, 0.045), m.ball("teddy-l", (s * 0.103, 0.048, 0.212), (0.07, 0.07, 0.02), n=2)
        m.ball("red", (s * 0.045, 0.225, 0.09), (0.08, 0.055, 0.04), turn=(0, 0, s * 20), n=2)
    return m


def cane(high=0.62):
    """Red and white by turns."""
    m, path = Toy(), [(0, high * 0.72 * i / 6, 0) for i in range(7)]
    path += [(0.085 - math.cos(t) * 0.085, high * 0.72 + math.sin(t) * 0.085, 0) for t in (math.pi * i / 6 for i in range(1, 8))]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        m.tube(("red", "white")[i % 2], [a, b], 0.028, n=8)
    return m


def heap():
    """What Santa leaves under the tree, about a metre across."""
    m = Toy()
    for ribbon, size, at, turn in ((("coral", "mint"), (0.62, 0.48, 0.5), (-0.2, 0, -0.16), 5), (("blue", "white"), (0.44, 0.4, 0.42), (0.36, 0, -0.14), -13), (("green", "red"), (0.5, 0.22, 0.38), (0.12, 0, 0.32), 9),
                                   (("plum", "sun"), (0.34, 0.32, 0.34), (-0.24, 0.48, -0.16), 27), (("sun", "red"), (0.4, 0.18, 0.32), (0.34, 0.4, -0.14), 14)):
        m.put(parcel(*ribbon, size), at, (0, turn, 0))
    m.put(teddy(), (0.12, 0.22, 0.3), (0, -8, 0)), m.put(cane(), (-0.42, 0, 0.2), (14, -30, 16))
    return m


def soot():
    m = Toy()
    m.ball("soot", (0, 0, 0), 0.3, n=4), m.ball("soot-l", (0.09, 0.07, 0.05), 0.2, n=3), m.ball("soot", (-0.1, 0.05, 0.05), 0.19, n=3), m.ball("soot-l", (0.0, -0.06, 0.11), 0.17, n=3)
    return m


def deer():
    """As much of it as fits through a window, looking along +X, and the part
    that chews."""
    m, jaw = Toy(), Toy()
    m.limb("deer", (-0.3, -0.2, 0), (0.12, 0.1, 0), 0.21, 0.15), m.ball("deer-l", (0.0, -0.13, 0), (0.36, 0.34, 0.33), n=4)
    m.ball("deer", (0.2, 0.19, 0), (0.38, 0.34, 0.34)), m.limb("deer", (0.24, 0.17, 0), (0.43, 0.115, 0), 0.135, 0.11), m.ball("deer-l", (0.47, 0.115, 0), (0.24, 0.17, 0.25), n=4), m.ball("nose", (0.575, 0.165, 0), 0.135, n=4)
    m.spun("red", (0.36, 0.13, 0), (1, -0.25, 0), [(-0.025, 0.1), (-0.02, 0.137), (0.02, 0.134), (0.025, 0.1)], 14)
    m.tube("red", [(-0.03 + 0.09 * math.sin(t), 0.02 - 0.13 * math.sin(t), math.cos(t) * 0.19) for t in (math.tau * (k % 14) / 14 for k in range(15))], 0.03, n=6)
    for t in (0.25, 0.5, 0.75):
        a = math.pi * t
        m.ball("gold", (0.0 + 0.1 * math.sin(a), 0.0 - 0.17 * math.sin(a), math.cos(a) * 0.21), 0.085, n=3)
    for s in (-1, 1):
        m.ball("white", (0.335, 0.27, s * 0.095), (0.09, 0.11, 0.1), n=3), m.ball("eye", (0.372, 0.272, s * 0.1), (0.045, 0.065, 0.055), n=2)
        m.ball("deer", (0.09, 0.27, s * 0.235), (0.07, 0.11, 0.2), turn=(s * -18, 0, 0), n=3), m.ball("deer-l", (0.115, 0.265, s * 0.235), (0.045, 0.07, 0.14), turn=(s * -18, 0, 0), n=2)
        m.tube("horn", [(0.14, 0.32, s * 0.07), (0.08, 0.46, s * 0.15), (0.05, 0.6, s * 0.28), (0.1, 0.78, s * 0.33)], [0.034, 0.03, 0.026, 0.018], n=6)
        m.tube("horn", [(0.075, 0.48, s * 0.17), (0.2, 0.6, s * 0.17)], [0.026, 0.017], n=5), m.tube("horn", [(0.05, 0.6, s * 0.28), (0.02, 0.69, s * 0.42)], [0.024, 0.016], n=5)
    # Its lower lip, and somebody's nose.
    jaw.ball("deer-l", (0.44, 0.03, 0), (0.22, 0.11, 0.2), n=3)
    jaw.limb("carrot", (0.47, 0.055, 0.03), (0.6, 0.02, 0.24), 0.045, 0.014, n=7)
    return m, jaw


def ajar():
    """A window in the living room, open in December: both halves of it, and
    what is behind."""
    m = Toy()
    x, w, h = WINDOWS[2], 0.58, 0.95
    m.box("outside", (x, 1.6, 0.186), (1.17, h, 0.01), sides="Z")
    for s in (-1, 1):
        # Hinged at the sides, and pushed right open.
        half, turn = Toy(), s * 98
        half.box("pane", (-s * w / 2, 0, 0), (w, h, 0.012))
        for dy in (-h / 2, 0, h / 2):
            half.box("white", (-s * w / 2, dy, 0), (w, 0.055, 0.045))
        for dx in (0.0, w):
            half.box("white", (-s * dx, 0, 0), (0.055, h + 0.05, 0.045))
        m.put(half, (x + s * 0.62, 1.6, 0.2), (0, turn, 0))
    return m


def day():
    """What is in the windows when it is not night."""
    m = Toy()
    for x in WINDOWS:
        m.box("day", (x, 1.6, 0.146), (1.2, 0.95, 0.01), sides="Z")
    # The one that has been left open.
    m.box("day", (WINDOWS[2], 1.6, 0.194), (1.17, 0.95, 0.01), sides="Z")
    return m


def got():
    """What everybody got, on them: each belongs to a joint of theirs."""
    mom, dad, nan, dustin, dog = (Toy() for _ in range(5))
    w, h = COUPON
    mom.box("says-coupon", (0, 0, 0), (0.012, h, w), sides="X"), mom.box("cream", (0, 0, 0), (0.012, h, w), sides="xYyzZ")
    w, h = SIGN
    dad.box("says-sign", (0, 0, 0), (0.03, h, w), sides="X"), dad.box("wood", (0, 0, 0), (0.028, h + 0.03, w + 0.03), sides="xYyzZ"), dad.box("wood", (-0.004, 0, 0), (0.026, h + 0.03, w + 0.03), sides="X")
    for s in (-1, 1):
        dad.tube("string-r", [(0, h / 2, s * w * 0.36), (-0.06, h / 2 + 0.16, s * 0.15), (-0.2, h / 2 + 0.24, s * 0.12)], 0.012, n=5)
    # Two metres too long: twice round the neck; and, as she sits, over her lap
    # and across the floor.
    colours = ("coral", "sun", "mint", "blue")
    for turn, (y, r) in enumerate(((0.0, 0.185), (0.075, 0.17))):
        for i in range(8):
            nan.tube(colours[(i + turn) % 4], [(math.cos(t) * r, y + 0.012 * math.sin(t * 2), math.sin(t) * r * 1.08) for t in (math.tau * (i + k / 2) / 8 for k in range(3))], 0.052, n=7)
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(path := [(0.16, 0.0, s * 0.07), (0.25, -0.12, s * 0.09), (0.3, -0.28, s * 0.1), (0.31, -0.46, s * 0.11)], path[1:])):
            nan.tube(colours[(i + s) % 4], [a, b], 0.05, n=7)
    trail, path = Toy(), [(0.3, 0.76, 0.1), (0.42, 0.75, 0.1), (0.56, 0.72, 0.1), (0.66, 0.56, 0.1), (0.7, 0.36, 0.1), (0.76, 0.16, 0.11)]
    path += [(0.9 + i * 0.13, 0.05, 0.12 + 0.16 * math.sin(i * 0.8)) for i in range(12)]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        trail.tube(colours[i % 4], [a, b], 0.05, n=7)
    a, b = path[-2:]
    for t in (-0.045, -0.015, 0.015, 0.045):
        trail.tube(colours[2], [(b[0], 0.03, b[2] + t), (b[0] + 0.1, 0.012, b[2] + t * 1.6)], 0.012, n=4)
    # A hat for every day of the week, all of them today.
    for i, colour in enumerate(("green", "blue", "gold", "pink", "plum")):
        y, x = i * 0.135, 0.02 * math.sin(i * 1.7)
        dustin.lathe(colour, (x, y, 0.014 * math.cos(i * 2.1)), [(0.0, 0.19), (0.022, 0.175), (0.048, 0.1), (0.078, 0.015)], n=14)
        dustin.lathe("white", (x, y, 0.014 * math.cos(i * 2.1)), [(0.066, 0.034), (0.088, 0.026), (0.092, 0.008), (0.08, -0.008)], n=14)
    dustin.ball("white", (0.01, 0.75, 0), 0.06, n=3)
    # Not a clean one.
    for i, (a, b) in enumerate((((0, 0, 0.1), (0, 0, 0.03)), ((0, 0, 0.03), (0, -0.01, -0.04)), ((0, -0.01, -0.04), (0, -0.035, -0.11)), ((0, -0.035, -0.11), (0.01, -0.1, -0.14)), ((0.01, -0.1, -0.14), (0.05, -0.17, -0.14)))):
        dog.limb(("coral", "white")[i % 2], a, b, 0.045, n=8)
    return {"got-mom": mom, "got-dad": dad, "got-nan": nan, "got-trail": trail, "got-dustin": dustin, "got-dog": dog}


def models():
    """Each with how it is shaded."""
    out = {f"mine-{i}": m for i, m in enumerate(mine())} | {"heap": heap(), "soot": soot()} | got()
    out["deer"], out["deer-jaw"] = deer()
    out["ajar"] = ajar()
    return {name: (m, little if name.startswith(("mine", "heap")) else None) for name, m in out.items()} | {"lit-day": (day(), None)}
