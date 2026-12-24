"""The house: where everything stands, what it looks like, and what the scripts
know about it. Walls and furniture are listed once, here, so what is seen, what
is bumped into and what hides you never disagree.

x runs right, z runs towards the camera, a metre is a metre.
"""
import math
import random

from glb import Material
from toy import Toy, ellipse, heart, star

WIDE, DEEP = 15.0, 11.0
T = 0.1  # Half a wall.


def wall(x0, z0, x1, z1):
    return (x0 - T, z0 - T, x1 + T, z1 + T)


OUTER = [wall(0, 0, WIDE, 0), wall(0, 0, 0, DEEP), wall(WIDE, 0, WIDE, DEEP), wall(0, DEEP, WIDE, DEEP)]
INNER = [wall(*w) for w in (
    (0, 4.5, 3.1, 4.5), (4.7, 4.5, 6.9, 4.5), (8.1, 4.5, 10, 4.5),
    (0, 6.5, 3.1, 6.5), (4.3, 6.5, 6.9, 6.5), (8.1, 6.5, 10, 6.5),
    (5, 0, 5, 4.5), (5, 6.5, 5, DEEP),
    (10, 0, 10, 1.3), (10, 2.9, 10, 4.9), (10, 6.1, 10, 8.4), (10, 9.6, 10, DEEP))]

# Furniture that stops everybody and that nobody sees through (a child is short).
TALL = {
    "fridge": (5.2, 0.1, 6.1, 0.9), "wardrobe": (0.1, 7.0, 0.7, 8.6), "tree": (12.75, 1.25, 13.65, 2.1),
    "chair": (11.2, 4.4, 12.2, 5.4), "sofa": (11.2, 7.6, 13.2, 8.4), "books": (10.12, 3.2, 10.45, 4.5),
    "hearth": (14.5, 4.6, 14.95, 6.2),
}
# Furniture that only stops feet.
LOW = {
    "bed-0": (0.35, 0.15, 1.45, 2.05), "bed-1": (1.95, 0.15, 3.05, 2.05), "bed-2": (3.55, 0.15, 4.65, 2.05),
    "chest": (0.15, 3.5, 0.95, 4.1), "counter": (6.2, 0.1, 9.8, 0.8), "lamp": (5.3, 4.62, 5.9, 4.95),
    "big-bed": (1.0, 8.9, 3.0, 10.8), "sideboard": (5.12, 8.0, 5.55, 9.9), "coffee": (11.7, 6.5, 12.8, 6.95),
}
# Tables: adults walk round them, children go under.
TABLES = {"kitchen-table": (6.7, 1.9, 8.1, 2.8), "dining-table": (6.4, 8.3, 8.6, 9.4)}

# Where a child disappears when they keep still: x, z, how near.
HIDES = [(7.4, 2.35, 0.55), (7.5, 8.85, 0.75), (0.55, 5.5, 0.5), (14.55, 8.9, 0.5)]
# Presents (and a cookie, last): x, z, height.
TREATS = [(12.15, 1.0, 0), (14.3, 1.1, 0), (14.35, 2.75, 0), (12.95, 2.95, 0), (11.75, 3.75, 0), (4.35, 10.3, 0),
          (8.9, 0.5, 0.86)]
# Boards that creak, and toys underfoot.
CREAKS = [(3.4, 5.1), (6.6, 5.85), (9.95, 5.2), (10.9, 3.2), (9.95, 2.1), (7.5, 7.0), (13.6, 6.9), (4.1, 9.1)]
TOYS = [(2.0, 3.75), (4.45, 5.75), (9.0, 3.3), (13.75, 3.9), (9.3, 9.9), (11.2, 1.9)]
# Pools of light, where a child can be seen from any distance: x, z, radius.
LIT = [(5.6, 5.55, 1.15), (6.0, 1.6, 0.95)]

# Where adults walk.
NODES = [(6.0, 3.5), (7.5, 3.8), (9.0, 2.3), (8.6, 1.35), (7.5, 5.5), (3.7, 5.5), (1.6, 5.5), (9.3, 5.5), (3.7, 4.0),
         (3.7, 7.2), (3.9, 8.3), (7.5, 7.3), (9.3, 7.6), (9.2, 9.0), (7.5, 10.1), (10.75, 5.5), (10.8, 2.3), (11.9, 2.9),
         (13.4, 3.6), (13.4, 5.0), (13.6, 7.2), (10.75, 7.1), (10.7, 9.0), (13.6, 9.3), (4.0, 9.9), (9.2, 10.1)]
# Once round the house, always the same way, so it can be learned.
PATROL = [3, 2, 16, 17, 18, 19, 20, 23, 22, 13, 12, 11, 4, 5, 8, 5, 9, 10, 9, 5, 4, 1]
LOOKS = {3: 3.0, 8: 1.8, 10: 2.0, 13: 1.2, 23: 1.6, 18: 1.8}
DAD_UP = 19


def solids(adult):
    return OUTER + INNER + list(TALL.values()) + list(LOW.values()) + (list(TABLES.values()) if adult else [])


def walls():
    return INNER + list(TALL.values())


def hits(a, b, box, r=0.0):
    x0, z0, x1, z1 = box[0] - r, box[1] - r, box[2] + r, box[3] + r
    if max(a[0], b[0]) < x0 or min(a[0], b[0]) > x1 or max(a[1], b[1]) < z0 or min(a[1], b[1]) > z1:
        return False
    dx, dz = b[0] - a[0], b[1] - a[1]
    s = [dx * (z - a[1]) - dz * (x - a[0]) for x in (x0, x1) for z in (z0, z1)]
    return min(s) <= 0 <= max(s)


def routes():
    """For every pair of nodes, the next one to walk to."""
    n = len(NODES)
    far = 1e9
    cost = [[0 if i == j else far for j in range(n)] for i in range(n)]
    step = [[j if i == j else -1 for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j and not any(hits(NODES[i], NODES[j], s, 0.24) for s in solids(True)):
                cost[i][j] = math.dist(NODES[i], NODES[j])
                step[i][j] = j
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if cost[i][k] + cost[k][j] < cost[i][j] - 1e-9:
                    cost[i][j] = cost[i][k] + cost[k][j]
                    step[i][j] = step[i][k]
    lost = [(i, j) for i in range(n) for j in range(n) if step[i][j] < 0]
    assert not lost, f"no way between {lost[:6]}"
    return step


def check():
    """Everything a child must reach can be reached."""
    r, cell = 0.2, 0.1
    boxes = solids(False)
    free = lambda x, z: not any(b[0] - r < x < b[2] + r and b[1] - r < z < b[3] + r for b in boxes)
    seen, todo = {(25, 28)}, [(25, 28)]
    while todo:
        i, j = todo.pop()
        for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if q not in seen and free(q[0] * cell, q[1] * cell):
                seen.add(q)
                todo.append(q)
    def near(x, z, by):
        return any(math.hypot(i * cell - x, j * cell - z) < by for i, j in seen)
    for x, z, _ in TREATS:
        assert near(x, z, 0.7), f"treat {x, z} is out of reach"
    for x, z, by in HIDES:
        assert near(x, z, by - 0.1), f"hiding place {x, z} is out of reach"
    for x, z in CREAKS + TOYS:
        assert near(x, z, 0.15), f"trap {x, z} is inside something"


def decay():
    f = lambda v: f"{float(round(v, 3))}"
    lst = lambda vs: "[" + ", ".join(f(v) for v in vs) + "]"
    out = ["// Written by tools/scene.py from tools/house.py; change it there.", "",
           "// Whether the line from a to b touches a box.",
           "shared fn cuts(ax: number, az: number, bx: number, bz: number, x0: number, z0: number, x1: number, z1: number) -> bool {",
           "    if ax < x0 && bx < x0 || ax > x1 && bx > x1 || az < z0 && bz < z0 || az > z1 && bz > z1 { return false; }",
           "    let dx = bx - ax;", "    let dz = bz - az;",
           "    let a = dx * (z0 - az) - dz * (x0 - ax);", "    let b = dx * (z1 - az) - dz * (x0 - ax);",
           "    let c = dx * (z0 - az) - dz * (x1 - ax);", "    let d = dx * (z1 - az) - dz * (x1 - ax);",
           "    return min(min(a, b), min(c, d)) <= 0.0 && max(max(a, b), max(c, d)) >= 0.0;", "}", "",
           "// Whether nothing stands in the way of a look.",
           "shared fn in_view(ax: number, az: number, bx: number, bz: number) -> bool {"]
    for b in walls():
        out.append(f"    if cuts(ax, az, bx, bz, {', '.join(f(v) for v in b)}) {{ return false; }}")
    out += ["    return true;", "}", "", "// Whether an adult can walk straight there.",
            "shared fn can_walk(ax: number, az: number, bx: number, bz: number) -> bool {"]
    for b in solids(True):
        g = (b[0] - .2, b[1] - .2, b[2] + .2, b[3] + .2)
        out.append(f"    if cuts(ax, az, bx, bz, {', '.join(f(v) for v in g)}) {{ return false; }}")
    out += ["    return true;", "}", "", "// Whether a child, or a dog, would be inside something.",
            "shared fn bumps(x: number, z: number, r: number) -> bool {"]
    for b in solids(False):
        out.append(f"    if x > {f(b[0])} - r && x < {f(b[2])} + r && z > {f(b[1])} - r && z < {f(b[3])} + r {{ return true; }}")
    out += ["    return false;", "}", ""]
    tables = {"node_x": [n[0] for n in NODES], "node_z": [n[1] for n in NODES], "patrol_stops": PATROL,
              "patrol_looks": [LOOKS.get(n, 0) for n in PATROL], "routes": [v for row in routes() for v in row],
              "hide_x": [h[0] for h in HIDES], "hide_z": [h[1] for h in HIDES], "hide_r": [h[2] for h in HIDES],
              "treat_x": [t[0] for t in TREATS], "treat_z": [t[1] for t in TREATS],
              "creak_x": [c[0] for c in CREAKS], "creak_z": [c[1] for c in CREAKS],
              "toy_x": [c[0] for c in TOYS], "toy_z": [c[1] for c in TOYS],
              "lit_x": [c[0] for c in LIT], "lit_z": [c[1] for c in LIT], "lit_r": [c[2] for c in LIT]}
    for name, values in tables.items():
        out.append(f"shared fn {name}() -> List<number> {{ return {lst(values)}; }}")
    for name, many in (("NODES", NODES), ("HIDES", HIDES), ("TREATS", TREATS), ("CREAKS", CREAKS), ("TOYS", TOYS), ("POOLS", LIT)):
        out.append(f"shared const {name}: number = {f(len(many))};")
    out.append(f"shared const DAD_UP: number = {f(DAD_UP)};")
    return "\n".join(out) + "\n"


# --- What it looks like -------------------------------------------------------

def mat(color, rough=0.8, glow=None, strength=1.0):
    return Material(color, rough, 0.0, glow, strength)


PAINT = {
    "plank-0": mat("#a8714a"), "plank-1": mat("#9d6743"), "plank-2": mat("#b27b52"), "creak": mat("#d9a262"), "nail": mat("#4a2f22"),
    "tile-a": mat("#cfd8e6", 0.5), "tile-b": mat("#93a7c6", 0.5), "carpet": mat("#8f80b4", 1), "carpet-l": mat("#a497c6", 1),
    "wall": mat("#8d8fc4", 0.95), "wall-k": mat("#58a39a", 0.95), "wall-l": mat("#b0586a", 0.95), "cap": mat("#f1e2d2", 0.8),
    "wood": mat("#c98552"), "wood-d": mat("#85502f"), "cream": mat("#f3e2cf"), "white": mat("#fffaf2", 0.5), "metal": mat("#bcc6d8", 0.3),
    "red": mat("#e24a4a"), "green": mat("#3fa35f"), "gold": mat("#ffc63d", 0.35), "blue": mat("#4b9ae8"), "pink": mat("#ff7fab"),
    "plum": mat("#8a5bc7"), "mint": mat("#66d1b0"), "coral": mat("#ff7259"), "sun": mat("#ffcf4a"), "teal": mat("#2f8f9a"),
    "pine": mat("#2c8a57", 0.9), "pine-d": mat("#1f6e47", 0.9), "sheet": mat("#fff6f7", 0.9), "rug": mat("#c94a5c", 1), "rug-l": mat("#f3d9b8", 1),
    "stone": mat("#8d8aa0", 0.95), "stone-d": mat("#6b6880", 0.95), "black": mat("#2a2230"), "eye": mat("#2a1a1e", 0.2), "nose": mat("#ff8f9d"),
    "bulb-r": mat("#ff5a5a", 0.5, "#ff4a3c", 2.4), "bulb-g": mat("#6fe08a", 0.5, "#45e070", 2.0), "bulb-y": mat("#ffe08a", 0.5, "#ffc24a", 2.6),
    "bulb-b": mat("#7ab8ff", 0.5, "#4a9cff", 2.4), "star": mat("#fff0b0", 0.5, "#ffd250", 3.0), "flame": mat("#ffb04d", 1, "#ff8a2a", 3.0),
    "flame-y": mat("#ffe08a", 1, "#ffd050", 3.4), "shade": mat("#ffe0a6", 0.8, "#ffb04d", 1.6), "fridge-in": mat("#f4fbff", 0.8, "#d8efff", 1.6),
    "sky": mat("#24346e", 1, "#2c4690", 0.8), "moon": mat("#fff7dc", 1, "#ffeebb", 1.6), "dog": mat("#c98d54", 0.95), "dog-d": mat("#8b5a33", 0.95),
    "dog-l": mat("#f4e2c6", 0.95), "ring": mat("#ffffff", 1, "#cfe4ff", 1.3), "ring-loud": mat("#ffb347", 1, "#ff9a2e", 2.0),
    "ring-heard": mat("#ff5a7a", 1, "#ff3d66", 2.4), "zed": mat("#d9e4ff", 1, "#b9ccff", 1.3), "ask": mat("#ffe26a", 1, "#ffd23c", 1.8),
    "alarm": mat("#ff4d5e", 1, "#ff3448", 2.2), "goal": mat("#8fe3ff", 1, "#58ccff", 1.0), "torch": mat("#fff6d8", 1, "#fff0c0", 4.0),
    "cookie": mat("#d59a55"), "chip": mat("#5a3220"), "duck": mat("#ffd23c", 0.4), "beak": mat("#ff8a3c", 0.5),
}


def solid(m, paint, box, y0, y1, r=0.04):
    m.soft(paint, ((box[0] + box[2]) / 2, (y0 + y1) / 2, (box[1] + box[3]) / 2), (box[2] - box[0], y1 - y0, box[3] - box[1]), r, n=3)


def floors(m):
    rng = random.Random(5)
    def planks(x0, z0, x1, z1):
        z = z0
        while z < z1 - 0.01:
            deep = min(0.4, z1 - z)
            x = x0
            while x < x1 - 0.01:
                end = min(x1, x + rng.uniform(1.4, 2.6))
                m.box(f"plank-{rng.randrange(3)}", ((x + end) / 2, -0.05, z + deep / 2), (end - x - 0.015, 0.1, deep - 0.015), bevel=0.01)
                x = end
            z += deep
    m.box("wood-d", (WIDE / 2, -0.14, DEEP / 2), (WIDE + 0.5, 0.1, DEEP + 0.5))
    planks(0, 4.5, 10, 6.5), planks(10, 0, 15, 11), planks(5, 6.5, 10, 11)
    for i in range(10):
        for j in range(9):
            m.box("tile-a" if (i + j) % 2 else "tile-b", (5.25 + i * 0.5, -0.05, 0.25 + j * 0.5), (0.49, 0.1, 0.49))
    m.box("carpet", (2.5, -0.05, 2.25), (5, 0.1, 4.5)), m.box("carpet-l", (2.5, -0.05, 8.75), (5, 0.1, 4.5))
    m.cutout("rug-l", ellipse(3.6, 2.5, 48), 0.03, (13.2, 0.01, 3.4), (-90, 0, 0)), m.cutout("rug", ellipse(3.3, 2.2, 48), 0.035, (13.2, 0.012, 3.4), (-90, 0, 0))
    m.soft("rug", (7.5, 0.0, 8.85), (3.4, 0.04, 2.3), 0.02), m.soft("teal", (7.0, 0.0, 5.5), (4.4, 0.03, 0.8), 0.015)
    # A board that creaks is a lighter, prouder one.
    for x, z in CREAKS:
        m.soft("creak", (x, 0.02, z), (0.72, 0.05, 0.34), 0.02, (0, 0, 1.5))
        for s in (-1, 1):
            m.ball("nail", (x + s * 0.28, 0.05, z), 0.05, n=2)


def build():
    m = Toy()
    floors(m)
    for i, b in enumerate(OUTER):
        # The back wall is whole, the near one hardly there.
        top = (2.3, 0.95, 0.95, 0.28)[i]
        if i == 0:
            for x0, x1, paint in ((-0.1, 5, "wall"), (5, 10, "wall-k"), (10, 15.1, "wall-l")):
                m.box(paint, ((x0 + x1) / 2, top / 2, 0), (x1 - x0, top, 0.2))
        else:
            solid(m, "wall", b, 0, top, 0.01)
        solid(m, "cap", (b[0] - 0.03, b[1] - 0.03, b[2] + 0.03, b[3] + 0.03), top, top + 0.07, 0.02)
    for b in INNER:
        solid(m, "wall", b, 0, 0.88, 0.01)
        solid(m, "cap", (b[0] - 0.03, b[1] - 0.03, b[2] + 0.03, b[3] + 0.03), 0.88, 0.95, 0.02)
    # Windows with the night in them.
    for x in (2.5, 8.0, 14.2):
        m.box("sky", (x, 1.6, 0.11), (1.2, 0.95, 0.03)), m.ball("moon", (x + 0.3, 1.8, 0.12), (0.26, 0.26, 0.04), n=4)
        for dx in (-0.62, 0, 0.62):
            m.box("white", (x + dx, 1.6, 0.14), (0.07, 1.05, 0.06))
        for dy in (-0.5, 0.5):
            m.box("white", (x, 1.6 + dy, 0.14), (1.34, 0.07, 0.08))
    kids_room(m), kitchen(m), hall(m), parents_room(m), dining(m), living(m)
    return m


def bed(m, box, paint, pillows=1):
    x0, z0, x1, z1 = box
    cx = (x0 + x1) / 2
    solid(m, "wood", (x0, z0, x1, z1), 0.08, 0.32), solid(m, "sheet", (x0 + 0.05, z0 + 0.08, x1 - 0.05, z1 - 0.04), 0.28, 0.5, 0.1)
    solid(m, "wood", (x0, z0, x1, z0 + 0.1), 0.1, 0.95, 0.05), solid(m, "wood", (x0, z1 - 0.08, x1, z1), 0.1, 0.55, 0.04)
    for i in range(pillows):
        m.pillow("white", (cx + (i - (pillows - 1) / 2) * 0.9, 0.56, z0 + 0.42), (min(0.75, x1 - x0 - 0.2), 0.45, 0.22), (-90, 0, 0), n=8)
    return cx


def kids_room(m):
    for i, paint in enumerate(("pink", "blue", "sun")):
        bed(m, LOW[f"bed-{i}"], paint)
    solid(m, "blue", LOW["chest"], 0, 0.42), solid(m, "sun", (0.12, 3.47, 0.98, 4.13), 0.42, 0.52)
    m.cutout("gold", star(0.3), 0.03, (0.97, 0.24, 3.8), (0, 90, 0))
    for x, paint, shape in ((0.9, "coral", star(0.42)), (4.1, "sun", heart(0.4))):
        m.box("white", (x, 1.65, 0.12), (0.62, 0.7, 0.03)), m.cutout(paint, shape, 0.03, (x, 1.65, 0.15))


def kitchen(m):
    solid(m, "metal", TALL["fridge"], 0, 1.75, 0.05), m.box("fridge-in", (5.65, 0.95, 0.9), (0.7, 1.3, 0.03))
    m.soft("metal", (5.28, 0.95, 1.28), (0.07, 1.5, 0.78), 0.03), m.box("fridge-in", (5.33, 0.95, 1.28), (0.02, 1.3, 0.66))
    for y in (0.6, 1.0, 1.35):
        m.box("metal", (5.65, y, 0.93), (0.7, 0.03, 0.05))
    m.ball("red", (5.5, 0.72, 0.95), 0.14, n=3), m.ball("green", (5.8, 1.12, 0.95), 0.16, n=3), m.lathe("white", (5.75, 0.64, 0.95), [(0.03, 0.26), (0.07, 0.14), (0.07, 0), (0, 0)], n=8)
    solid(m, "cream", LOW["counter"], 0, 0.8), solid(m, "wood-d", (6.17, 0.1, 9.83, 0.85), 0.8, 0.86, 0.02)
    for i in range(5):
        m.soft("mint", (6.6 + i * 0.7, 0.42, 0.81), (0.6, 0.6, 0.04), 0.02), m.ball("gold", (6.82 + i * 0.7, 0.55, 0.85), 0.06, n=2)
    m.cutout("white", ellipse(0.42, 0.42, 20), 0.03, (8.9, 0.875, 0.5), (-90, 0, 0)), m.lathe("white", (9.35, 0.86, 0.45), [(0.0, 0.24), (0.08, 0.26), (0.07, 0), (0, 0)], n=12)
    m.box("metal", (7.2, 0.9, 0.45), (0.8, 0.08, 0.5)), m.lathe("red", (7.0, 0.94, 0.4), [(0.0, 0.2), (0.15, 0.2), (0.17, 0.0), (0, 0)], n=14)
    table(m, TABLES["kitchen-table"], "sun")


def table(m, box, cloth):
    solid(m, "wood", box, 0.62, 0.7, 0.03)
    mid = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
    m.soft(cloth, (mid[0], 0.71, mid[1]), ((box[2] - box[0]) * 0.36, 0.03, box[3] - box[1] + 0.04), 0.01)
    for x in (box[0] + 0.08, box[2] - 0.08):
        for z in (box[1] + 0.08, box[3] - 0.08):
            m.limb("wood-d", (x, 0, z), (x, 0.63, z), 0.045, n=8)


def hall(m):
    # Coats on hooks: somewhere to stand very still.
    m.box("wood", (0.16, 0.98, 5.5), (0.06, 0.1, 1.5))
    for i, paint in enumerate(("red", "teal", "plum", "sun")):
        m.soft(paint, (0.26, 0.6, 4.95 + i * 0.37), (0.2, 0.75, 0.34), 0.09)
    solid(m, "wood", LOW["lamp"], 0, 0.55)
    m.lathe("teal", (5.6, 0.55, 4.8), [(0, 0.24), (0.05, 0.24), (0.1, 0.1), (0.07, 0), (0, 0)], n=12), m.lathe("shade", (5.6, 0.78, 4.8), [(0, 0.28), (0.12, 0.28), (0.21, 0), (0, 0.02)], n=16)
    # The dog's basket.
    m.lathe("wood-d", (8.85, 0, 5.05), [(0.36, 0.16), (0.44, 0.18), (0.42, 0), (0, 0)], n=20), m.lathe("red", (8.85, 0.02, 5.05), [(0, 0.09), (0.36, 0.1), (0.38, 0.0)], n=20)


def parents_room(m):
    x0, z0, x1, z1 = LOW["big-bed"]
    solid(m, "wood-d", (x0, z0, x1, z1), 0.08, 0.3), solid(m, "sheet", (x0 + 0.05, z0 + 0.05, x1 - 0.05, z1 - 0.05), 0.28, 0.5, 0.1)
    solid(m, "wood-d", (x0, z1 - 0.1, x1, z1), 0.1, 0.9), solid(m, "teal", (x0 - 0.02, z0 - 0.03, x1 + 0.02, z1 - 0.7), 0.3, 0.58, 0.1)
    for dx in (-0.5, 0.5):
        m.pillow("white", (2 + dx, 0.58, z1 - 0.4), (0.8, 0.45, 0.22), (-90, 0, 0), n=8)
    solid(m, "wood", TALL["wardrobe"], 0, 1.7)
    for z in (7.4, 8.2):
        m.soft("wood-d", (0.71, 0.85, z), (0.03, 1.4, 0.66), 0.01)
    m.cutout("rug-l", ellipse(1.5, 1.0, 28), 0.03, (3.9, 0.01, 8.3), (-90, 0, 0))


def dining(m):
    table(m, TABLES["dining-table"], "red")
    for x in (6.9, 7.5, 8.1):
        m.lathe("gold", (x, 0.72, 8.85), [(0, 0.05), (0.06, 0.05), (0.08, 0), (0, 0)], n=10), m.limb("white", (x, 0.76, 8.85), (x, 0.96, 8.85), 0.025, n=6)
    solid(m, "wood", LOW["sideboard"], 0, 0.75)
    m.lathe("blue", (5.35, 0.75, 8.5), [(0.05, 0.3), (0.1, 0.16), (0.05, 0), (0, 0)], n=12)
    for k in range(5):
        m.ball("green", (5.35 + math.cos(k * 1.26) * 0.1, 1.12, 8.5 + math.sin(k * 1.26) * 0.1), (0.12, 0.26, 0.12), n=3)


def living(m):
    # The tree.
    x, z = 13.2, 1.68
    m.lathe("red", (x, 0, z), [(0, 0.26), (0.24, 0.26), (0.19, 0), (0, 0)], n=16), m.limb("wood-d", (x, 0.2, z), (x, 0.6, z), 0.08)
    rng = random.Random(3)
    bulbs = ("bulb-r", "bulb-g", "bulb-y", "bulb-b")
    for k, (y, r, h) in enumerate(((0.42, 0.78, 0.8), (0.86, 0.64, 0.72), (1.26, 0.48, 0.62), (1.62, 0.32, 0.52))):
        m.lathe("pine" if k % 2 else "pine-d", (x, y, z), [(0.02, h), (r * 0.55, h * 0.42), (r, 0.0), (r * 0.6, 0.08), (0, 0.1)], n=18)
        many = 9 - k * 2
        for i in range(many):
            a = math.tau * (i + 0.5 * (k % 2)) / many
            m.ball(bulbs[(i + k) % 4], (x + math.cos(a) * r * 0.94, y + 0.06, z + math.sin(a) * r * 0.94), 0.09, n=3)
            b = a + 0.35
            m.ball(rng.choice(("red", "gold", "blue", "pink")), (x + math.cos(b) * r * 0.72, y + h * 0.3, z + math.sin(b) * r * 0.72), 0.12, n=4)
    m.cutout("star", star(0.42), 0.08, (x, 2.24, z))
    # Dad's armchair, facing the fire.
    a = TALL["chair"]
    cz = (a[1] + a[3]) / 2
    solid(m, "teal", (a[0] + 0.1, a[1], a[2], a[3]), 0.08, 0.42, 0.09), solid(m, "teal", (a[0], a[1] + 0.02, a[0] + 0.28, a[3] - 0.02), 0.1, 1.08, 0.12)
    for s in (a[1], a[3] - 0.2):
        solid(m, "teal", (a[0] + 0.1, s, a[2], s + 0.2), 0.1, 0.62, 0.09)
    m.soft("mint", (a[0] + 0.62, 0.44, cz), (0.7, 0.12, 0.58), 0.05)
    # The fire.
    x0, z0, x1, z1 = TALL["hearth"]
    solid(m, "stone", (x0 + 0.05, z0, x1, z0 + 0.4), 0, 1.0), solid(m, "stone", (x0 + 0.05, z1 - 0.4, x1, z1), 0, 1.0), solid(m, "stone-d", (x0 + 0.2, z0, x1, z1), 0, 1.0, 0.02)
    solid(m, "wood-d", (x0 - 0.05, z0 - 0.08, x1, z1 + 0.08), 1.0, 1.1), m.box("black", (x0 + 0.19, 0.36, 5.4), (0.03, 0.7, 0.8))
    for dz, h, p in ((-0.2, 0.36, "flame"), (0.02, 0.52, "flame-y"), (0.22, 0.32, "flame")):
        m.lathe(p, (x0 + 0.16, 0.1, 5.4 + dz), [(0, h), (0.07, h * 0.45), (0.1, h * 0.12), (0, 0)], n=10)
    for dz in (-0.22, 0.16):
        m.limb("wood-d", (x0 + 0.08, 0.08, 5.4 + dz - 0.12), (x0 + 0.24, 0.1, 5.4 + dz + 0.18), 0.05)
    for i, p in enumerate(("red", "green", "red")):
        z = 4.75 + i * 0.65
        m.soft(p, (x0 - 0.06, 0.78, z), (0.1, 0.34, 0.16), 0.04), m.soft(p, (x0 - 0.06, 0.62, z + 0.06), (0.1, 0.13, 0.26), 0.04), m.soft("white", (x0 - 0.06, 0.95, z), (0.12, 0.08, 0.19), 0.03)
    # Sofa, table, books.
    a = TALL["sofa"]
    solid(m, "plum", a, 0.08, 0.42, 0.08), solid(m, "plum", (a[0], a[3] - 0.25, a[2], a[3]), 0.1, 0.92, 0.1)
    for x0 in (a[0], a[2] - 0.22):
        solid(m, "plum", (x0, a[1], x0 + 0.22, a[3]), 0.1, 0.6, 0.09)
    m.pillow("sun", (11.75, 0.66, 8.05), (0.45, 0.42, 0.18), (-25, 0, 8), n=7), m.pillow("mint", (12.65, 0.66, 8.05), (0.45, 0.42, 0.18), (-25, 0, -8), n=7)
    solid(m, "wood", LOW["coffee"], 0.26, 0.34), solid(m, "wood-d", (11.8, 6.6, 12.7, 6.85), 0, 0.26)
    a = TALL["books"]
    solid(m, "wood", a, 0, 1.5, 0.02)
    rng = random.Random(9)
    for y in (0.12, 0.6, 1.06):
        z = a[1] + 0.06
        while z < a[3] - 0.16:
            w, h = rng.uniform(0.06, 0.12), rng.uniform(0.26, 0.38)
            m.box(rng.choice(("coral", "blue", "sun", "mint", "plum", "pink")), (a[2] + 0.01, y + h / 2, z + w / 2), (0.06, h, w), bevel=0.01)
            z += w + 0.008
    # Curtains on the right-hand wall: somewhere to stand behind.
    m.limb("gold", (14.72, 1.62, 8.3), (14.72, 1.62, 9.5), 0.03)
    for k in range(4):
        for z in (8.32 + k * 0.1, 9.18 + k * 0.1):
            m.limb("red" if k % 2 else "coral", (14.72, 1.6, z), (14.7, 0.06, z), 0.07, 0.09, n=8)


def parcel(paint, ribbon, size):
    m = Toy()
    w, h, d = size
    m.soft(paint, (0, h / 2, 0), size, 0.02, n=2), m.box(ribbon, (0, h / 2, 0), (0.07, h + 0.012, d + 0.012)), m.box(ribbon, (0, h / 2, 0), (w + 0.012, h + 0.012, 0.07))
    for s in (-1, 1):
        m.ball(ribbon, (s * 0.08, h + 0.05, 0), (0.16, 0.09, 0.08), turn=(0, 0, s * 25), n=3)
    return m


def cookie():
    m = Toy()
    m.ball("cookie", (0, 0.04, 0), (0.28, 0.07, 0.28), n=4)
    for a in range(5):
        m.ball("chip", (math.cos(a * 2.4) * 0.03 * (a + 0.5), 0.07, math.sin(a * 2.4) * 0.03 * (a + 0.5)), 0.045, n=2)
    return m


def quilt(paint):
    """Over somebody, or over a pillow pretending to be somebody."""
    m = Toy()
    m.soft(paint, (0, 0.2, 0), (1.12, 0.4, 1.35), (0.3, 0.2, 0.3), n=4)
    m.soft("white", (0, 0.24, -0.62), (1.1, 0.3, 0.2), 0.1, n=3)
    for i in range(3):
        m.cutout("white", star(0.2), 0.02, (-0.28 + i * 0.28, 0.405, 0.1 - 0.2 * (i % 2)), (-90, 0, 0))
    return m


def duck():
    m = Toy()
    m.ball("duck", (0, 0.1, 0), (0.28, 0.2, 0.2), n=4), m.ball("duck", (0.08, 0.25, 0), 0.16, n=4), m.ball("beak", (0.18, 0.24, 0), (0.1, 0.04, 0.08), n=3)
    m.ball("duck", (-0.14, 0.16, 0), (0.1, 0.1, 0.1), n=3)
    for s in (-1, 1):
        m.ball("eye", (0.13, 0.28, s * 0.05), 0.03, n=2)
    return m


def dog():
    """In three parts, facing +X: the body, a head and a tail that wag."""
    body, head, tail, leg = Toy(), Toy(), Toy(), Toy()
    body.soft("dog", (0, 0, 0), (0.62, 0.28, 0.27), 0.13, n=4), body.ball("dog-l", (0.16, -0.05, 0), (0.28, 0.22, 0.24), n=4), body.ball("dog-d", (-0.1, 0.06, 0.02), (0.28, 0.2, 0.26), n=4)
    head.ball("dog", (0.05, 0.08, 0), (0.28, 0.26, 0.26), n=5), head.ball("dog-l", (0.18, 0.02, 0), (0.2, 0.14, 0.16), n=4), head.ball("eye", (0.28, 0.06, 0), (0.06, 0.05, 0.07), n=3)
    head.lathe("red", (-0.04, -0.06, 0), [(0.1, 0.05), (0.13, 0.02), (0.13, -0.02), (0.1, -0.04)], turn=(0, 0, 35), n=12), head.ball("gold", (0.05, -0.13, 0), 0.07, n=3)
    for s in (-1, 1):
        head.ball("eye", (0.15, 0.13, s * 0.07), 0.04, n=3), head.soft("dog-d", (0.0, 0.08, s * 0.14), (0.12, 0.24, 0.05), 0.025, (s * -14, 0, 0), n=3)
    tail.limb("dog", (0, 0, 0), (-0.2, 0.16, 0), 0.04, 0.03, n=8), tail.ball("dog-l", (-0.21, 0.17, 0), 0.08, n=3)
    leg.limb("dog", (0, 0, 0), (0, -0.17, 0), 0.05, 0.04, n=8), leg.ball("dog-l", (0.02, -0.2, 0), (0.11, 0.07, 0.09), n=3)
    return {"dog-body": body, "dog-head": head, "dog-tail": tail, "dog-leg": leg}


def ring(paint, thin=0.05):
    m = Toy()
    m.lathe(paint, (0, 0, 0), [(1 - thin, 0.0), (1 - thin / 2, 0.006), (1.0, 0.0)], n=48)
    return m


def sign(paint, letter):
    m = Toy()
    if letter == "z":
        for a, b in (((-0.5, 0.5), (0.5, 0.5)), ((0.5, 0.5), (-0.5, -0.5)), ((-0.5, -0.5), (0.5, -0.5))):
            m.limb(paint, (*a, 0), (*b, 0), 0.12, n=8)
    elif letter == "!":
        m.limb(paint, (0, 0.75, 0), (0, 0.05, 0), 0.2, 0.11), m.ball(paint, (0, -0.38, 0), 0.34)
    else:
        turn = [(math.cos(t) * 0.36, 0.42 + math.sin(t) * 0.36, 0) for t in (math.radians(d) for d in range(170, -91, -20))]
        for a, b in zip(turn, turn[1:]):
            m.limb(paint, a, b, 0.11, n=8)
        m.limb(paint, turn[-1], (0, -0.08, 0), 0.11, n=8), m.ball(paint, (0, -0.42, 0), 0.3)
    return m


def flashlight():
    m = Toy()
    m.limb("red", (-0.12, 0, 0), (0.1, 0, 0), 0.035, n=10), m.limb("metal", (0.1, 0, 0), (0.17, 0, 0), 0.05, 0.06, n=10), m.ball("torch", (0.2, 0, 0), (0.04, 0.09, 0.09), n=3)
    return m


def models():
    out = {"house": build(), "cookie": cookie(), "duck": duck(), "flashlight": flashlight(), **dog(),
           "ring": ring("ring"), "ring-loud": ring("ring-loud", 0.07), "ring-heard": ring("ring-heard", 0.09), "goal": ring("goal", 0.1),
           "zed": sign("zed", "z"), "ask": sign("ask", "?"), "alarm": sign("alarm", "!")}
    for i, (a, b, size) in enumerate((("red", "gold", (0.42, 0.34, 0.36)), ("blue", "white", (0.36, 0.44, 0.36)), ("green", "red", (0.5, 0.26, 0.38)),
                                      ("plum", "sun", (0.38, 0.38, 0.38)), ("sun", "red", (0.36, 0.3, 0.44)), ("coral", "mint", (0.4, 0.5, 0.36)))):
        out[f"present-{i}"] = parcel(a, b, size)
    for i, paint in enumerate(("pink", "blue", "sun")):
        out[f"quilt-{i}"] = quilt(paint)
    return out


if __name__ == "__main__":
    import pathlib
    check(), routes()
    for name, mesh in models().items():
        mesh.write(pathlib.Path(__file__).resolve().parents[1] / "assets" / "models" / f"{name}.glb", PAINT, name)
        print(name, sum(len(g[2]) // 3 for g in mesh.groups.values()))
