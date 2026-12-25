"""What the house and everything in it looks like. Each room is a model of its
own, so that a room nobody sees is not drawn."""
import math
import random

import cloth
import floors
from glb import Paint
from house import CURTAIN_AT, INNER, LOW, OUTER, ROOMS, TABLES, TALL, WINDOWS, CREAKS
from toy import Toy, ellipse, heart, star


def stripes(a, b, wide, motif=None, colour=None):
    """Wallpaper: two tones, and perhaps a small thing on every other stripe."""
    c = cloth.Cloth(a, wide * 2, 0.36, fine=128).band(b, wide * 1.5, wide, True)
    return c.shape(colour, motif, wide * 0.5, 0.09, 0.09, 6).shape(colour, motif, wide * 1.5, 0.27, 0.09, -6) if motif else c


def bricks():
    c = cloth.Cloth("#7fc0b6", 0.3, 0.3, fine=128)
    for y in (0.0, 0.15):
        c.band("#3f8279", y, 0.012)
    for x, y in ((0.0, 0.075), (0.15, 0.225)):
        c.shape("#3f8279", [(-0.006, -0.075), (0.006, -0.075), (0.006, 0.075), (-0.006, 0.075)], x, y)
    return c


PAINT = {
    **{f"floor-{room}": Paint("#a8714a", 0.62 if room != "kitchen" else 0.4, cloth=floors.cut(room), fine=floors.FINE) for room in ROOMS},
    "paper-kids": Paint("#7779b8", 0.95, cloth=stripes("#7779b8", "#7f82c2", 0.18, star(1.0), "#a9abdc"), fine=128),
    "paper-kitchen": Paint("#7fc0b6", 0.6, cloth=bricks(), fine=128),
    "paper-living": Paint("#a04a5e", 0.95, cloth=stripes("#a04a5e", "#a95468", 0.16, [(0, -0.5), (0.26, 0), (0, 0.5), (-0.26, 0)], "#c27a83"), fine=128),
    "quilt-pink": Paint("#ff7fab", 0.95, cloth=cloth.snow("#ff7fab", "#ffe3ee"), fine=128), "quilt-blue": Paint("#4b9ae8", 0.95, cloth=cloth.snow("#4b9ae8", "#e3f1ff"), fine=128),
    "quilt-sun": Paint("#ffcf4a", 0.95, cloth=cloth.snow("#ffc93e", "#fff6da"), fine=128), "quilt-teal": Paint("#2f8f9a", 0.95, cloth=cloth.snow("#2f8f9a", "#bfe6e4", 0.6, 0.26), fine=128),
    "cloth-red": Paint("#d8404a", 0.95, cloth=cloth.snow("#d8404a", "#fff0e2", 0.36, 0.16), fine=128), "cloth-sun": Paint("#ffcf4a", 0.95, cloth=stripes("#ffcf4a", "#fff0c4", 0.05), fine=128),
    "creak": Paint("#dda866"), "nail": Paint("#4a2f22"), "slab": Paint("#54362a"),
    "wall-kids": Paint("#7779b8", 0.95), "wall-kitchen": Paint("#6fb3a9", 0.95), "wall-living": Paint("#a04a5e", 0.95), "wall-hall": Paint("#c8925a", 0.95), "wall-parents": Paint("#6f8fb4", 0.95),
    "wall-dining": Paint("#7e9a6a", 0.95), "cap": Paint("#f1e2d2", 0.8), "skirting": Paint("#efe0d0", 0.7),
    "wood": Paint("#c98552"), "wood-d": Paint("#85502f"), "cream": Paint("#f3e2cf"), "white": Paint("#fffaf2", 0.5), "metal": Paint("#bcc6d8", 0.3),
    "red": Paint("#e24a4a"), "green": Paint("#3fa35f"), "gold": Paint("#ffc63d", 0.35), "blue": Paint("#4b9ae8"), "pink": Paint("#ff7fab"),
    "plum": Paint("#8a5bc7"), "mint": Paint("#66d1b0"), "coral": Paint("#ff7259"), "sun": Paint("#ffcf4a"), "teal": Paint("#2f8f9a"),
    "pine": Paint("#2c8a57", 0.9), "pine-d": Paint("#1f6e47", 0.9), "sheet": Paint("#fff6f7", 0.9),
    "stone": Paint("#8d8aa0", 0.95), "stone-d": Paint("#5f5c74", 0.95), "black": Paint("#2a2230"), "eye": Paint("#2a1a1e", 0.2), "nose": Paint("#ff8f9d"),
    # What can go out is there twice, out and lit.
    "bulb-r": Paint("#a8383f", 0.3), "bulb-g": Paint("#3c8f55", 0.3), "bulb-y": Paint("#b98f45", 0.3), "bulb-b": Paint("#3f6fae", 0.3),
    "lit-r": Paint("#ff5a5a", 0.5, "#ff4a3c", 2.4), "lit-g": Paint("#6fe08a", 0.5, "#45e070", 2.0), "lit-y": Paint("#ffe08a", 0.5, "#ffc24a", 2.6), "lit-b": Paint("#7ab8ff", 0.5, "#4a9cff", 2.4),
    "star": Paint("#d8b45a", 0.35), "lit-star": Paint("#fff0b0", 0.5, "#ffd250", 3.0), "shade": Paint("#d8bd92", 0.8), "lit-shade": Paint("#ffe0a6", 0.8, "#ffb04d", 1.6),
    "fridge-in": Paint("#c9d6e6", 0.8), "lit-fridge": Paint("#f4fbff", 0.8, "#d8efff", 1.6), "glare": Paint("#ffffff", 1, "#ffffff", 1.1),
    "flame": Paint("#ffb04d", 1, "#ff8a2a", 3.0), "flame-y": Paint("#ffe08a", 1, "#ffd050", 3.4),
    "sky": Paint("#24346e", 1, "#2c4690", 0.8), "moon": Paint("#fff7dc", 1, "#ffeebb", 1.6), "dog": Paint("#c98d54", 0.95), "dog-d": Paint("#8b5a33", 0.95),
    "dog-l": Paint("#f4e2c6", 0.95), "zed": Paint("#d9e4ff", 1, "#b9ccff", 1.3), "ask": Paint("#ffe26a", 1, "#ffd23c", 1.8),
    "alarm": Paint("#ff4d5e", 1, "#ff3448", 2.2), "torch": Paint("#fff6d8", 1, "#fff0c0", 4.0),
    "dustin": Paint("#9fe8ff", 0.5, "#55d0ff", 2.2),
    "rabbit": Paint("#fff1e6", 0.55), "rabbit-l": Paint("#ffc2d2", 0.7), "ear-on": Paint("#7dffb4", 0.5, "#38f58c", 2.0), "ear-hot": Paint("#ff6a6a", 0.5, "#ff2c3c", 3.0), "ear-off": Paint("#8d86a8", 0.7),
    "cookie": Paint("#d59a55"), "chip": Paint("#5a3220"), "duck": Paint("#ffd23c", 0.4), "beak": Paint("#ff8a3c", 0.5),
}


def shade(p, n):
    """Standing on the floor, everything is a little darker towards its feet."""
    down = max(0.0, -n[1])
    return max(0.0, 0.62 - p[1] * 0.75) * (1 - 0.7 * max(0.0, n[1])) + 0.45 * down


def little(p, n):
    """The same for small things that are picked up or thrown about."""
    return 0.34 * max(0.0, -n[1]) + max(0.0, 0.3 - p[1] * 1.2)


def solid(m, paint, box, y0, y1, r=0.04, **more):
    m.soft(paint, ((box[0] + box[2]) / 2, (y0 + y1) / 2, (box[1] + box[3]) / 2), (box[2] - box[0], y1 - y0, box[3] - box[1]), r, **more)


def block(m, paint, box, y0, y1, sides="xXYzZ"):
    m.box(paint, ((box[0] + box[2]) / 2, (y0 + y1) / 2, (box[1] + box[3]) / 2), (box[2] - box[0], y1 - y0, box[3] - box[1]), sides=sides)


def whose(x, z):
    """The room a point is in."""
    return next((name for name, (x0, z0, x1, z1) in ROOMS.items() if x0 <= x <= x1 and z0 <= z <= z1), None)


def walls(rooms):
    """Every wall wears the colour of whichever room looks at it."""
    pieces = []
    for box, high in [(b, h) for b, h in zip(OUTER, (2.3, 0.95, 0.95, 0.28))] + [(b, 0.88) for b in INNER]:
        along = 0 if box[2] - box[0] > box[3] - box[1] else 1
        cuts = [box[along]] + [c for c in ((5, 10) if along == 0 else (4.5, 6.5)) if box[along] + 0.3 < c < box[along + 2] - 0.3] + [box[along + 2]]
        for a, b in zip(cuts, cuts[1:]):
            piece = list(box)
            piece[along], piece[along + 2] = a, b
            pieces.append((piece, high))
    for box, high in pieces:
        cx, cz = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        near = {"x": whose(box[0] - 0.1, cz), "X": whose(box[2] + 0.1, cz), "z": whose(cx, box[1] - 0.1), "Z": whose(cx, box[3] + 0.1)}
        m = rooms[whose(min(14.9, max(0.1, cx)), min(10.9, max(0.1, cz - 0.02))) or "living"]
        for side, room in near.items():
            paper = room and high > 1 and side == "Z"
            block(m, f"paper-{room}" if paper else f"wall-{room or 'hall'}", box, 0, high, side)
            if room and high > 0.5 and side in "xXZ":
                # Skirting boards, where they can be seen.
                x, z = {"x": (box[0] - 0.012, cz), "X": (box[2] + 0.012, cz), "Z": (cx, box[3] + 0.012)}[side]
                long = side == "Z"
                m.box("skirting", (x, 0.055, z), (box[2] - box[0] if long else 0.025, 0.11, 0.025 if long else box[3] - box[1]), sides=side + "Y")
        solid(m, "cap", (box[0] - 0.03, box[1] - 0.03, box[2] + 0.03, box[3] + 0.03), high, high + 0.07, 0.02, n=1)


def build():
    rooms = {name: Toy() for name in ROOMS}
    for name, (x0, z0, x1, z1) in ROOMS.items():
        block(rooms[name], f"floor-{name}", (x0, z0, x1, z1), -0.1, 0.0, "Y")
    # What the house stands on.
    block(rooms["living"], "slab", (9.9, -0.25, 15.25, 11.25), -0.2, -0.02), block(rooms["hall"], "slab", (-0.25, 4.4, 9.9, 6.6), -0.2, -0.02)
    for name, box in (("kids", (-0.25, -0.25, 5, 4.4)), ("kitchen", (5, -0.25, 9.9, 4.4)), ("parents", (-0.25, 6.6, 5, 11.25)), ("dining", (5, 6.6, 9.9, 11.25))):
        block(rooms[name], "slab", box, -0.2, -0.02)
    walls(rooms)
    # A board that creaks is a lighter, prouder one.
    for x, z in CREAKS:
        m = rooms[whose(x, z)]
        m.soft("creak", (x, 0.02, z), (0.72, 0.05, 0.34), 0.02, (0, 0, 1.5), n=1)
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.ball("nail", (x + sx * 0.29, 0.046, z + sz * 0.09), (0.04, 0.02, 0.04), n=1)
    # Windows with the night in them.
    for x in WINDOWS:
        m = rooms[whose(x, 1)]
        m.box("sky", (x, 1.6, 0.11), (1.2, 0.95, 0.03), sides="Z"), m.ball("moon", (x + 0.3, 1.8, 0.12), (0.26, 0.26, 0.04), n=3)
        for dx in (-0.62, 0, 0.62):
            m.box("white", (x + dx, 1.6, 0.14), (0.07, 1.05, 0.06))
        for dy in (-0.5, 0.0, 0.5):
            m.box("white", (x, 1.6 + dy, 0.14), (1.34, 0.07 if dy else 0.05, 0.08))
        m.soft("white", (x, 1.07, 0.2), (1.5, 0.05, 0.22), 0.02, n=1)
    kids_room(rooms["kids"]), kitchen(rooms["kitchen"]), hall(rooms["hall"]), parents_room(rooms["parents"]), dining(rooms["dining"]), living(rooms["living"])
    return rooms


def bed(m, box, pillows=1):
    x0, z0, x1, z1 = box
    cx = (x0 + x1) / 2
    solid(m, "wood", (x0, z0, x1, z1), 0.08, 0.32), solid(m, "sheet", (x0 + 0.05, z0 + 0.08, x1 - 0.05, z1 - 0.04), 0.28, 0.5, 0.1)
    solid(m, "wood", (x0, z0, x1, z0 + 0.1), 0.1, 0.95, 0.05), solid(m, "wood", (x0, z1 - 0.08, x1, z1), 0.1, 0.55, 0.04)
    for i in range(pillows):
        m.pillow("white", (cx + (i - (pillows - 1) / 2) * 0.9, 0.56, z0 + 0.42), (min(0.75, x1 - x0 - 0.2), 0.45, 0.22), (-90, 0, 0))


def kids_room(m):
    for i in range(3):
        bed(m, LOW[f"bed-{i}"])
    solid(m, "blue", LOW["chest"], 0, 0.42), solid(m, "sun", (0.12, 3.47, 0.98, 4.13), 0.42, 0.52)
    m.cutout("gold", star(0.3), 0.03, (0.97, 0.24, 3.8), (0, 90, 0))
    for x, paint, shape in ((0.9, "coral", star(0.42)), (4.1, "sun", heart(0.4))):
        m.box("white", (x, 1.65, 0.12), (0.62, 0.7, 0.03)), m.cutout(paint, shape, 0.03, (x, 1.65, 0.15))


def kitchen(m):
    solid(m, "metal", TALL["fridge"], 0, 1.75, 0.05), m.soft("metal", (5.28, 0.95, 1.28), (0.07, 1.5, 0.78), 0.03), inside_fridge(m, "fridge-in")
    for y in (0.6, 1.0, 1.35):
        m.box("metal", (5.65, y, 0.93), (0.7, 0.03, 0.05))
    m.ball("red", (5.5, 0.72, 0.95), 0.14), m.ball("green", (5.8, 1.12, 0.95), 0.16), m.lathe("white", (5.75, 0.64, 0.95), [(0.03, 0.26), (0.07, 0.14), (0.07, 0), (0, 0)])
    solid(m, "cream", LOW["counter"], 0, 0.8), solid(m, "wood-d", (6.17, 0.1, 9.83, 0.85), 0.8, 0.86, 0.02)
    for i in range(5):
        m.soft("mint", (6.6 + i * 0.7, 0.42, 0.81), (0.6, 0.6, 0.04), 0.02), m.ball("gold", (6.82 + i * 0.7, 0.55, 0.85), 0.06, n=1)
    m.cutout("white", ellipse(0.42, 0.42, 20), 0.03, (8.9, 0.875, 0.5), (-90, 0, 0)), m.lathe("white", (9.35, 0.86, 0.45), [(0.0, 0.24), (0.08, 0.26), (0.07, 0), (0, 0)])
    m.box("metal", (7.2, 0.9, 0.45), (0.8, 0.08, 0.5)), m.lathe("red", (7.0, 0.94, 0.4), [(0.0, 0.2), (0.15, 0.2), (0.17, 0.0), (0, 0)])
    table(m, TABLES["kitchen-table"], "cloth-sun")


def inside_fridge(m, paint, out=0.0):
    m.box(paint, (5.65, 0.95, 0.9 + out), (0.7, 1.3, 0.03)), m.box(paint, (5.33 + out, 0.95, 1.28), (0.02, 1.3, 0.66))


def lampshade(m, paint, out=0.0):
    m.lathe(paint, (5.6, 0.78, 4.8), [(0, 0.28 + out), (0.12 + out, 0.28 + out), (0.21 + out, -out), (0, 0.02 - out)])


def table(m, box, stuff):
    solid(m, "wood", box, 0.62, 0.7, 0.03)
    cx, cz, w, d = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) * 0.36, box[3] - box[1] + 0.05
    # A runner that hangs down at both ends.
    m.box(stuff, (cx, 0.703, cz), (w, 0.01, d), sides="Y"), m.box(stuff, (cx, 0.62, cz), (w, 0.17, d), sides="Z")
    for x in (box[0] + 0.08, box[2] - 0.08):
        for z in (box[1] + 0.08, box[3] - 0.08):
            m.limb("wood-d", (x, 0, z), (x, 0.63, z), 0.045, n=8)


def hall(m):
    # Coats on hooks: somewhere to stand very still.
    m.box("wood", (0.16, 0.98, 5.5), (0.06, 0.1, 1.5))
    for i, paint in enumerate(("red", "teal", "plum", "sun")):
        z = 4.95 + i * 0.37
        m.soft(paint, (0.26, 0.6, z), (0.2, 0.75, 0.34), 0.09), m.ball("gold", (0.2, 1.0, z), 0.05, n=1)
        for s in (-1, 1):
            m.limb(paint, (0.27, 0.86, z + s * 0.13), (0.3, 0.48, z + s * 0.17), 0.055, 0.05, n=7)
    solid(m, "wood", LOW["lamp"], 0, 0.55)
    m.lathe("teal", (5.6, 0.55, 4.8), [(0, 0.24), (0.05, 0.24), (0.1, 0.1), (0.07, 0), (0, 0)]), lampshade(m, "shade")
    # The dog's basket.
    m.lathe("wood-d", (8.85, 0, 5.05), [(0.36, 0.16), (0.44, 0.18), (0.42, 0), (0, 0)]), m.lathe("red", (8.85, 0.02, 5.05), [(0, 0.09), (0.36, 0.1), (0.38, 0.0)])


def parents_room(m):
    x0, z0, x1, z1 = LOW["big-bed"]
    solid(m, "wood-d", (x0, z0, x1, z1), 0.08, 0.3), solid(m, "sheet", (x0 + 0.05, z0 + 0.05, x1 - 0.05, z1 - 0.05), 0.28, 0.5, 0.1)
    solid(m, "wood-d", (x0, z1 - 0.1, x1, z1), 0.1, 0.9), solid(m, "quilt-teal", (x0 - 0.02, z0 - 0.03, x1 + 0.02, z1 - 0.7), 0.3, 0.58, 0.1)
    for dx in (-0.5, 0.5):
        m.pillow("white", (2 + dx, 0.58, z1 - 0.4), (0.8, 0.45, 0.22), (-90, 0, 0))
    solid(m, "wood", TALL["wardrobe"], 0, 1.7)
    for z in (7.4, 8.2):
        m.soft("wood-d", (0.71, 0.85, z), (0.03, 1.4, 0.66), 0.01), m.ball("gold", (0.74, 0.85, z + (0.26 if z < 8 else -0.26)), 0.05, n=1)


def dining(m):
    table(m, TABLES["dining-table"], "cloth-red")
    for x in (6.9, 7.5, 8.1):
        m.lathe("gold", (x, 0.71, 8.85), [(0, 0.05), (0.06, 0.05), (0.08, 0), (0, 0)], n=10), m.limb("white", (x, 0.76, 8.85), (x, 0.96, 8.85), 0.025, n=6)
    solid(m, "wood", LOW["sideboard"], 0, 0.75)
    for z in (8.5, 9.4):
        m.soft("wood-d", (5.555, 0.4, z), (0.03, 0.5, 0.78), 0.01), m.ball("gold", (5.585, 0.4, z + (0.3 if z < 9 else -0.3)), 0.05, n=1)
    m.lathe("blue", (5.35, 0.75, 8.5), [(0.05, 0.3), (0.1, 0.16), (0.05, 0), (0, 0)])
    for k in range(5):
        m.ball("green", (5.35 + math.cos(k * 1.26) * 0.1, 1.12, 8.5 + math.sin(k * 1.26) * 0.1), (0.12, 0.26, 0.12), n=2)


# Where the tree stands, and its branches: how high, how wide, how tall.
TREE = (13.2, 1.68)
BRANCHES = ((0.42, 0.78, 0.8), (0.86, 0.64, 0.72), (1.26, 0.48, 0.62), (1.62, 0.32, 0.52))


def tree_lights(m, kind, size, only=None):
    """Four colours, in turn; every other one of them if asked."""
    (x, z), n = TREE, 0
    for k, (y, r, _) in enumerate(BRANCHES):
        many = 9 - k * 2
        for i in range(many):
            a, n = math.tau * (i + 0.5 * (k % 2)) / many, n + 1
            if only in (None, n % 2):
                m.ball(f"{kind}-{'rgyb'[(i + k) % 4]}", (x + math.cos(a) * r * 0.94, y + 0.06, z + math.sin(a) * r * 0.94), size, n=2)


def strings(m, kind, size, only=None, wire=False):
    """One more string of lights, and one more, along the top of every wall."""
    runs = [((0.25, 2.2, 0.17), (14.75, 2.2, 0.17), 0.12)]
    for x0, z0, x1, z1 in INNER:
        if x1 - x0 > z1 - z0:
            runs.append(((max(0.2, x0 + 0.02), 0.9, z1 + 0.05), (x1 - 0.02, 0.9, z1 + 0.05), 0.07))
        else:
            runs.append(((x1 + 0.02, 0.97, z0 + 0.1), (x1 + 0.02, 0.97, z1 - 0.1), 0.0))
    n = 0
    for a, b, sag in runs:
        long = math.dist(a, b)
        many, arcs = max(3, round(long / 0.3)), max(1, round(long / 1.2))
        at = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] - sag * math.sin(math.pi * ((t * arcs) % 1)) ** 0.8, a[2] + (b[2] - a[2]) * t)
        if wire:
            m.tube("pine-d", [at(i / (arcs * 6)) for i in range(arcs * 6 + 1)], 0.014, n=4)
        for i in range(many):
            n += 1
            if only in (None, n % 2):
                x, y, z = at((i + 0.5) / many)
                m.ball(f"{kind}-{'ybrg'[n % 4]}", (x, y - (0.03 if sag else -0.02), z + (0.02 if sag else 0)), size, n=2)


def fuses(m):
    """The fuse box, open, and everything that hangs on it."""
    m.soft("metal", (10.82, 1.42, 0.16), (0.52, 0.62, 0.14), 0.03, n=2), m.box("stone-d", (10.82, 1.42, 0.235), (0.42, 0.52, 0.01), sides="Z")
    for row in range(2):
        for i in range(5):
            m.box("cream", (10.66 + i * 0.08, 1.53 - row * 0.22, 0.25), (0.055, 0.13, 0.03)), m.box("red" if (i, row) == (3, 1) else "black", (10.66 + i * 0.08, 1.55 - row * 0.22 - 0.05 * ((i, row) == (3, 1)), 0.275), (0.03, 0.05, 0.03))
    # Its door, swung back against the wall, with a word of warning on it.
    m.soft("metal", (10.36, 1.42, 0.13), (0.38, 0.6, 0.04), 0.02, n=1)
    m.cutout("gold", [(0.02, 0.2), (-0.11, -0.03), (-0.01, -0.03), (-0.04, -0.2), (0.11, 0.05), (0.02, 0.05), (0.07, 0.2)], 0.02, (10.36, 1.42, 0.16))
    m.tube("black", [(10.9, 1.12, 0.16), (10.95, 0.6, 0.15), (10.9, 0.1, 0.17), (11.05, 0.03, 0.24), (11.3, 0.03, 0.3), (11.45, 0.03, 0.22), (11.62, 0.03, 0.26)], 0.016, n=5)
    m.tube("red", [(10.72, 1.12, 0.16), (10.66, 0.7, 0.15), (10.75, 0.1, 0.17), (10.9, 0.03, 0.34), (11.3, 0.03, 0.2), (11.62, 0.03, 0.31)], 0.014, n=5)
    # Sockets plugged into sockets, all the way to the tree.
    for k, (x, z, turn) in enumerate(((11.8, 0.3, 4), (12.24, 0.36, -10), (12.62, 0.29, 7))):
        m.soft("white", (x, 0.035, z), (0.36, 0.06, 0.1), 0.02, (0, turn, 0), n=1)
        for i in range(3):
            m.soft(("black", "red", "green", "blue")[(k + i) % 4], (x - 0.1 + i * 0.1, 0.08, z), (0.06, 0.06, 0.05), 0.01, (0, turn, 0), n=1)
    for path in ([(12.7, 0.09, 0.29), (12.85, 0.14, 0.45), (12.95, 0.03, 0.7), (13.1, 0.03, 1.3)], [(12.6, 0.09, 0.3), (12.75, 0.03, 0.6), (13.0, 0.03, 0.85), (13.2, 0.03, 1.35)], [(11.9, 0.09, 0.3), (12.0, 0.16, 0.2), (12.1, 0.06, 0.34)]):
        m.tube("green", path, 0.013, n=4)


def lit():
    """What shines when there is power."""
    lamp, fridge, top, tree, more, off = Toy(), Toy(), Toy(), [Toy(), Toy()], [Toy(), Toy()], Toy()
    lampshade(lamp, "lit-shade", 0.004), inside_fridge(fridge, "lit-fridge", 0.004)
    top.cutout("lit-star", star(0.44), 0.092, (TREE[0], 2.24, TREE[1]), back=True)
    for i in range(2):
        tree_lights(tree[i], "lit", 0.1, i), strings(more[i], "lit", 0.115, i)
    strings(off, "bulb", 0.1, wire=True)
    return {"lit-lamp": lamp, "lit-fridge": fridge, "lit-star": top, "lit-tree-0": tree[0], "lit-tree-1": tree[1], "strings": off, "lit-strings-0": more[0], "lit-strings-1": more[1]}


def fir(m):
    """The tree, with everything on it that does not shine."""
    x, z = TREE
    m.lathe("red", (x, 0, z), [(0, 0.26), (0.24, 0.26), (0.19, 0), (0, 0)]), m.limb("wood-d", (x, 0.2, z), (x, 0.6, z), 0.08)
    tree_lights(m, "bulb", 0.09)
    rng = random.Random(3)
    for k, (y, r, h) in enumerate(BRANCHES):
        n = 20
        jag = lambda i, r: r * (1.0 if i % 2 else 0.84)
        rows = [[(x + math.cos(math.tau * i / n) * rr, y + yy - (0.05 if i % 2 and rr > r * 0.7 else 0), z + math.sin(math.tau * i / n) * rr) for i, rr in ((i % n, jag(i % n, q) if q > r * 0.3 else q) for i in range(n + 1))]
                for q, yy in ((0.015, h), (r * 0.5, h * 0.42), (r, 0.0), (r * 0.5, 0.09))]
        m.surface("pine" if k % 2 else "pine-d", rows)
        many = 9 - k * 2
        for i in range(many):
            b = math.tau * (i + 0.5 * (k % 2)) / many + 0.35
            m.ball(rng.choice(("red", "gold", "blue", "pink")), (x + math.cos(b) * r * 0.76, y + h * 0.24, z + math.sin(b) * r * 0.76), 0.12, n=2)
    m.cutout("star", star(0.42), 0.08, (x, 2.24, z), back=True)


def living(m):
    fuses(m), fir(m)
    # Dad's armchair, facing the fire.
    a = TALL["chair"]
    cz = (a[1] + a[3]) / 2
    solid(m, "teal", (a[0] + 0.1, a[1], a[2], a[3]), 0.08, 0.42, 0.09), solid(m, "teal", (a[0], a[1] + 0.02, a[0] + 0.28, a[3] - 0.02), 0.1, 1.08, 0.12, n=3)
    for s in (a[1], a[3] - 0.2):
        solid(m, "teal", (a[0] + 0.1, s, a[2], s + 0.2), 0.1, 0.62, 0.09, n=3)
    m.soft("mint", (a[0] + 0.62, 0.44, cz), (0.7, 0.12, 0.58), 0.05)
    # The fire.
    x0, z0, x1, z1 = TALL["hearth"]
    solid(m, "stone", (x0 + 0.05, z0, x1, z0 + 0.4), 0, 1.0), solid(m, "stone", (x0 + 0.05, z1 - 0.4, x1, z1), 0, 1.0), solid(m, "stone-d", (x0 + 0.2, z0, x1, z1), 0, 1.0, 0.02)
    solid(m, "wood-d", (x0 - 0.05, z0 - 0.08, x1, z1 + 0.08), 1.0, 1.1), m.box("black", (x0 + 0.19, 0.36, 5.4), (0.03, 0.7, 0.8))
    for dz, h, p in ((-0.2, 0.36, "flame"), (0.02, 0.52, "flame-y"), (0.22, 0.32, "flame")):
        m.lathe(p, (x0 + 0.16, 0.1, 5.4 + dz), [(0, h), (0.07, h * 0.45), (0.1, h * 0.12), (0, 0)])
    for dz in (-0.22, 0.16):
        m.limb("wood-d", (x0 + 0.08, 0.08, 5.4 + dz - 0.12), (x0 + 0.24, 0.1, 5.4 + dz + 0.18), 0.05)
    for i, p in enumerate(("red", "green", "red")):
        z = 4.75 + i * 0.65
        m.soft(p, (x0 - 0.06, 0.78, z), (0.1, 0.34, 0.16), 0.04), m.soft(p, (x0 - 0.06, 0.62, z + 0.06), (0.1, 0.13, 0.26), 0.04), m.soft("white", (x0 - 0.06, 0.95, z), (0.12, 0.08, 0.19), 0.03)
    # Sofa, table, books.
    a = TALL["sofa"]
    solid(m, "plum", a, 0.08, 0.42, 0.08), solid(m, "plum", (a[0], a[3] - 0.25, a[2], a[3]), 0.1, 0.92, 0.1, n=3)
    for x0 in (a[0], a[2] - 0.22):
        solid(m, "plum", (x0, a[1], x0 + 0.22, a[3]), 0.1, 0.6, 0.09, n=3)
    m.pillow("sun", (11.75, 0.66, 8.05), (0.45, 0.42, 0.18), (-25, 0, 8)), m.pillow("mint", (12.65, 0.66, 8.05), (0.45, 0.42, 0.18), (-25, 0, -8))
    solid(m, "wood", LOW["coffee"], 0.26, 0.34), solid(m, "wood-d", (11.8, 6.6, 12.7, 6.85), 0, 0.26)
    a = TALL["books"]
    solid(m, "wood", a, 0, 1.5, 0.02)
    rng = random.Random(9)
    for y in (0.12, 0.6, 1.06):
        z = a[1] + 0.06
        while z < a[3] - 0.16:
            w, h = rng.uniform(0.06, 0.12), rng.uniform(0.26, 0.38)
            m.box(rng.choice(("coral", "blue", "sun", "mint", "plum", "pink")), (a[2] + 0.01, y + h / 2, z + w / 2), (0.06, h, w), sides="XYZ")
            z += w + 0.008


# --- Things -------------------------------------------------------------------

def curtain():
    """On the right-hand wall, somewhere to stand behind: as it hangs."""
    m = Toy()
    rail(m)
    for k in range(4):
        for z in (8.32 + k * 0.1, 9.18 + k * 0.1):
            m.limb("red" if k % 2 else "coral", (14.72, 1.6, z), (14.7, 0.06, z), 0.07, 0.09, n=8)
    return m


def rail(m, x=0.0, z=0.0):
    m.limb("gold", (14.72 - x, 1.62, 8.3 - z), (14.72 - x, 1.62, 9.5 - z), 0.03)


def full_curtain():
    """And with somebody in it, about where they stand."""
    m, folds = Toy(), 9
    x0, _, z0 = CURTAIN_AT
    rail(m, x0, z0)
    # Pinched at the rail, over a head, in at the neck, and round a tummy; every
    # other fold a shade darker.
    shape = ((1.66, 0.02, 0.1), (1.6, 0.1, 0.1), (1.5, 0.21, 0.07), (1.34, 0.31, 0.03), (1.1, 0.35, 0.0), (0.86, 0.33, 0.0), (0.7, 0.28, 0.0), (0.5, 0.33, 0.0), (0.3, 0.32, 0.0), (0.13, 0.3, 0.0))
    for i in range(folds * 2):
        rows = []
        for y, r, drawn in shape:
            deep, row = 0.05 + 0.07 * max(0.0, 1.2 - y), []
            for j in range(4):
                t = math.tau * (i + j / 3) / (folds * 2)
                fold = r * (1 + deep * math.cos(t * folds - math.pi / 2))
                row.append((math.cos(t) * fold * 0.92 + drawn, y, math.sin(t) * fold))
            rows.append(row)
        m.surface("red" if i % 2 else "coral", rows)
    for k in range(3):
        for z in (8.32 + k * 0.08, 9.32 + k * 0.08):
            m.limb("red" if k % 2 else "coral", (14.72 - x0, 1.6, z - z0), (14.7 - x0, 0.06, z - z0), 0.06, 0.07, n=7)
    return m

def parcel(paint, ribbon, size):
    m = Toy()
    w, h, d = size
    m.soft(paint, (0, h / 2, 0), size, 0.02, n=1), m.box(ribbon, (0, h / 2, 0), (0.07, h + 0.012, d + 0.012)), m.box(ribbon, (0, h / 2, 0), (w + 0.012, h + 0.012, 0.07))
    for s in (-1, 1):
        m.ball(ribbon, (s * 0.08, h + 0.05, 0), (0.16, 0.09, 0.08), turn=(0, 0, s * 25), n=2)
    return m


def cookie():
    m = Toy()
    m.ball("cookie", (0, 0.04, 0), (0.28, 0.07, 0.28), n=3)
    for a in range(5):
        m.ball("chip", (math.cos(a * 2.4) * 0.03 * (a + 0.5), 0.07, math.sin(a * 2.4) * 0.03 * (a + 0.5)), 0.045, n=1)
    return m


def quilt(stuff):
    """Over somebody, or over a pillow pretending to be somebody."""
    m = Toy()
    m.soft(stuff, (0, 0.2, 0), (1.12, 0.4, 1.35), (0.3, 0.2, 0.3), n=4), m.soft("white", (0, 0.24, -0.62), (1.1, 0.3, 0.2), 0.1, n=2)
    return m


def duck():
    m = Toy()
    m.ball("duck", (0, 0.1, 0), (0.28, 0.2, 0.2), n=3), m.ball("duck", (0.08, 0.25, 0), 0.16, n=3), m.ball("beak", (0.18, 0.24, 0), (0.1, 0.04, 0.08), n=2)
    m.ball("duck", (-0.14, 0.16, 0), 0.1, n=2)
    for s in (-1, 1):
        m.ball("eye", (0.13, 0.28, s * 0.05), 0.03, n=1)
    return m


def dustin():
    """Flat, round and proud of it. Somebody has stuck eyes on him, and he gets
    a hat for Christmas."""
    m, hat = Toy(), Toy()
    m.lathe("black", (0, 0, 0), [(0.222, 0.055), (0.24, 0.048), (0.242, 0.012), (0.2, 0.0), (0.0, 0.0)], n=26)
    m.lathe("white", (0, 0, 0), [(0.0, 0.126), (0.11, 0.123), (0.18, 0.11), (0.218, 0.085), (0.228, 0.05)], n=26)
    m.lathe("dustin", (0, 0, 0), [(0.13, 0.118), (0.136, 0.13), (0.152, 0.127), (0.158, 0.112)], n=26)
    for s in (-1, 1):
        m.ball("white", (0.085, 0.165, s * 0.07), 0.132, n=4)
        m.ball("eye", (0.122, 0.205, s * 0.064), (0.062, 0.062, 0.066), n=3), m.ball("white", (0.142, 0.232, s * 0.064 - 0.014), 0.02, n=2)
    m.tube("black", [(0.212, 0.09, s * 0.02) for s in (-3, 3)], 0.008, n=5)
    hat.lathe("red", (-0.05, 0.125, 0), [(0.0, 0.19), (0.022, 0.175), (0.048, 0.1), (0.078, 0.015)], n=16)
    hat.lathe("white", (-0.05, 0.125, 0), [(0.066, 0.034), (0.088, 0.026), (0.092, 0.008), (0.08, -0.008)], n=16)
    hat.ball("white", (-0.05, 0.325, 0), 0.052, n=3)
    return {"dustin": m, "dustin-hat": hat}


def dog():
    """In three parts, facing +X: the body, a head and a tail that wag."""
    body, head, tail, leg = Toy(), Toy(), Toy(), Toy()
    body.soft("dog", (0, 0, 0), (0.62, 0.28, 0.27), 0.13, n=3), body.ball("dog-l", (0.16, -0.05, 0), (0.28, 0.22, 0.24), n=3), body.ball("dog-d", (-0.1, 0.06, 0.02), (0.28, 0.2, 0.26), n=3)
    head.ball("dog", (0.05, 0.08, 0), (0.28, 0.26, 0.26), n=4), head.ball("dog-l", (0.18, 0.02, 0), (0.2, 0.14, 0.16), n=3), head.ball("eye", (0.28, 0.06, 0), (0.06, 0.05, 0.07), n=2)
    head.lathe("red", (-0.04, -0.06, 0), [(0.1, 0.05), (0.13, 0.02), (0.13, -0.02), (0.1, -0.04)], turn=(0, 0, 35), n=12), head.ball("gold", (0.05, -0.13, 0), 0.07, n=2)
    for s in (-1, 1):
        head.ball("eye", (0.15, 0.13, s * 0.07), 0.04, n=2), head.soft("dog-d", (0.0, 0.08, s * 0.14), (0.12, 0.24, 0.05), 0.025, (s * -14, 0, 0), n=2)
    tail.limb("dog", (0, 0, 0), (-0.2, 0.16, 0), 0.04, 0.03, n=7), tail.ball("dog-l", (-0.21, 0.17, 0), 0.08, n=2)
    leg.limb("dog", (0, 0, 0), (0, -0.17, 0), 0.05, 0.04, n=7), leg.ball("dog-l", (0.02, -0.2, 0), (0.11, 0.07, 0.09), n=2)
    return {"dog-body": body, "dog-head": head, "dog-tail": tail, "dog-leg": leg}


def sign(paint, letter):
    m = Toy()
    if letter == "z":
        m.tube(paint, [(-0.5, 0.5, 0), (0.42, 0.5, 0), (0.5, 0.42, 0), (-0.5, -0.42, 0), (-0.42, -0.5, 0), (0.5, -0.5, 0)], 0.12, n=7)
    elif letter == "!":
        m.limb(paint, (0, 0.75, 0), (0, 0.05, 0), 0.2, 0.11), m.ball(paint, (0, -0.38, 0), 0.34)
    else:
        turn = [(math.cos(t) * 0.36, 0.42 + math.sin(t) * 0.36, 0) for t in (math.radians(d) for d in range(170, -91, -26))]
        m.tube(paint, turn + [(0, 0.0, 0), (0, -0.08, 0)], 0.11, n=8), m.ball(paint, (0, -0.42, 0), 0.3)
    return m


def eyes():
    """All that can be seen of somebody in the dark, looking along +X."""
    m = Toy()
    for s in (-1, 1):
        m.ball("glare", (0, 0, s * 0.105), (0.05, 0.19, 0.16), n=5), m.ball("black", (0.02, -0.01, s * 0.098), (0.03, 0.085, 0.075), n=4)
    return m


def spark():
    m = Toy()
    m.cutout("lit-star", star(0.2, 0.4, 4), 0.02, back=True)
    return m


def flashlight():
    m = Toy()
    m.limb("red", (-0.12, 0, 0), (0.1, 0, 0), 0.035, n=8), m.limb("metal", (0.1, 0, 0), (0.17, 0, 0), 0.05, 0.06, n=9), m.ball("torch", (0.2, 0, 0), (0.04, 0.09, 0.09), n=2)
    return m


def rabbit(how):
    """A baby monitor shaped like one, looking at whoever plays: what it is up
    to can be told from its ears."""
    m = Toy()
    m.soft("rabbit", (0, 0.19, 0), (0.36, 0.36, 0.28), (0.15, 0.14, 0.13), n=5), m.ball("rabbit", (0, 0.45, 0.01), (0.35, 0.3, 0.3), n=5)
    # A speaker for a tummy.
    m.ball("rabbit-l", (0, 0.2, 0.1), (0.23, 0.22, 0.12), n=4)
    for y in (0.15, 0.2, 0.25):
        m.box("black", (0, y, 0.162), (0.12 if y == 0.2 else 0.09, 0.018, 0.01))
    for s in (-1, 1):
        m.ball("rabbit", (s * 0.1, 0.035, 0.12), (0.13, 0.07, 0.18), n=2)
        m.ball("rabbit-l", (s * 0.115, 0.415, 0.125), (0.06, 0.04, 0.04), n=2)
        if how == "off":
            m.box("black", (s * 0.07, 0.465, 0.152), (0.065, 0.014, 0.01), (0, s * 14, s * -10))
        else:
            m.ball("black", (s * 0.07, 0.465, 0.135), (0.05, 0.065, 0.04) if how == "on" else (0.075, 0.09, 0.05), n=3)
            m.ball("white", (s * 0.07 + 0.012, 0.485, 0.158), 0.018, n=1)
        # Up and leaning back, so that what is in them shows from above.
        lean = {"on": s * -13, "heard": s * -30, "off": s * -118}[how]
        ear = Toy()
        ear.soft("rabbit", (0, 0.21, 0), (0.115, 0.42, 0.06), (0.055, 0.12, 0.03), n=4)
        ear.soft({"on": "ear-on", "heard": "ear-hot", "off": "ear-off"}[how], (0, 0.215, 0.022), (0.065, 0.31, 0.03), (0.032, 0.08, 0.015), n=3)
        m.put(ear, (s * (0.085 if how != "off" else 0.12), 0.55, -0.02), (-24, 0, lean))
    m.ball("nose", (0, 0.425, 0.162), (0.045, 0.032, 0.03), n=2)
    if how == "heard":
        m.ball("black", (0, 0.375, 0.148), (0.05, 0.05, 0.02), n=2)
    return m


def signposts():
    """What the way there and the way back are marked with, about as large as a
    head, for `faces.py` to photograph."""
    tree, bed_ = Toy(), Toy()
    grown, slept = Toy(), Toy()
    fir(grown), tree.put(grown, (-TREE[0] * 0.3, -0.36, -TREE[1] * 0.3), size=0.3)
    bed(slept, (-0.6, -1.0, 0.6, 1.0)), slept.put(quilt("quilt-blue"), (0, 0.4, 0.3)), bed_.put(slept, (0, -0.12, 0), (0, 0, 0), 0.4)
    return {"tree": tree, "bed": bed_}


def models():
    """Each with how it is shaded."""
    out = {f"room-{name}": (m, shade) for name, m in build().items()}
    things = {"curtain": curtain(), "curtain-full": full_curtain(), "cookie": cookie(), "duck": duck(), "flashlight": flashlight(), "eyes": eyes(), "spark": spark(), **lit(), **{f"rabbit-{how}": rabbit(how) for how in ("on", "heard", "off")}, **dustin(), **dog(), "zed": sign("zed", "z"), "ask": sign("ask", "?"), "alarm": sign("alarm", "!")}
    for i, (a, b, size) in enumerate((("red", "gold", (0.42, 0.34, 0.36)), ("blue", "white", (0.36, 0.44, 0.36)), ("green", "red", (0.5, 0.26, 0.38)),
                                      ("plum", "sun", (0.38, 0.38, 0.38)), ("sun", "red", (0.36, 0.3, 0.44)), ("coral", "mint", (0.4, 0.5, 0.36)))):
        things[f"present-{i}"] = parcel(a, b, size)
    for i, stuff in enumerate(("pink", "blue", "sun")):
        things[f"quilt-{i}"] = quilt(f"quilt-{stuff}")
    return out | {name: (m, None if name in ("zed", "ask", "alarm", "eyes", "spark") or name.startswith("lit-") else shade if "curtain" in name else little) for name, m in things.items()}
