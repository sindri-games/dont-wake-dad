"""The house: where everything stands and what the scripts know about it. Walls
and furniture are listed once, here, so what is seen, what is bumped into and
what hides you never disagree. `rooms.py` says what it all looks like, and
`nights.py` what is different from night to night.

x runs right, z runs towards the camera, a metre is a metre.
"""
import functools
import math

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

ROOMS = {"kids": (0, 0, 5, 4.5), "kitchen": (5, 0, 10, 4.5), "living": (10, 0, 15, 11), "hall": (0, 4.5, 10, 6.5), "parents": (0, 6.5, 5, 11), "dining": (5, 6.5, 10, 11)}
WINDOWS = (2.5, 8.0, 14.2)  # In the back wall.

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

# Where a child disappears when they keep still: x, z and how near. Then how (on
# their tummy under a table, among the coats, behind the curtain, or under the
# big bed), and where they settle: x, how far to either side of it, and z. Under
# a table z is the neck's, and under the bed x is.
UNDER, COAT, CURTAIN, BED = 0, 1, 2, 3
HIDES = [(7.4, 2.35, 0.55, UNDER, 7.4, 0.3, 2.86), (7.5, 8.85, 0.75, UNDER, 7.5, 0.6, 9.46),
         (0.55, 5.5, 0.5, COAT, 0.43, 0, 5.5), (14.55, 8.9, 0.5, CURTAIN, 14.38, 0, 8.9),
         (3.4, 9.3, 0.5, BED, 3.12, 0.4, 9.3)]
CURTAIN_AT = (14.62, 0, HIDES[3][6])
# Boards that creak.
CREAKS = [(3.4, 5.1), (6.6, 5.85), (9.95, 5.2), (10.9, 3.2), (9.95, 2.1), (7.5, 7.0), (13.6, 6.9), (4.1, 9.1)]
# Carpets and rugs, where running is half as loud.
SOFT = [(0, 0, 5, 4.5), (0, 6.5, 5, 11), (4.8, 5.1, 9.2, 5.9), (5.8, 7.7, 9.2, 10.0), (11.6, 2.3, 14.8, 4.5)]
# Pools of light, where a child can be seen from any distance: x, z, radius.
LIT = [(5.6, 5.55, 1.15), (6.0, 1.6, 0.95)]

# Between the big bed and the wall, behind the wardrobe: nobody gets there.
CUT_OFF = (0.0, 8.7, 1.0, DEEP)

# Where adults walk.
NODES = [(6.0, 3.5), (7.5, 3.8), (9.0, 2.3), (8.6, 1.35), (7.5, 5.5), (3.7, 5.5), (1.6, 5.5), (9.3, 5.5), (3.7, 4.0),
         (3.7, 7.2), (3.9, 8.3), (7.5, 7.3), (9.3, 7.6), (9.2, 9.0), (7.5, 10.1), (10.75, 5.5), (10.8, 2.3), (11.9, 2.9),
         (13.4, 3.6), (13.4, 5.0), (13.6, 7.2), (10.75, 7.1), (10.7, 9.0), (13.6, 9.3), (4.0, 9.9), (9.2, 10.1), (9.3, 3.5), (10.82, 0.85)]
DAD_UP = 19
# In front of the fuse box, by the tree, and at the children's door.
FUSE, TREE_STOP, BEDS_STOP = 27, 18, 8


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


@functools.cache
def floor():
    """Everywhere a child can get to, in tenths of a metre."""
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
    return [(i * cell, j * cell) for i, j in seen]


def check_reach(places, by, what):
    for x, z in places:
        assert any(math.hypot(a - x, b - z) < by for a, b in floor()), f"{what}: {x, z} is out of reach"


def check_round(stops, whose):
    """Nobody has to go round by another room, which looks as if they turned on
    their heel for no reason."""
    for i, j in zip(stops, stops[1:] + stops[:1]):
        assert not any(hits(NODES[i], NODES[j], s, 0.24) for s in solids(True)), f"{whose}: no way from {i} {NODES[i]} to {j} {NODES[j]}"


def check():
    for x, z, by, *_ in HIDES:
        check_reach([(x, z)], by - 0.1, "hiding place")
    check_reach(CREAKS, 0.15, "board")
    # Nor is there anywhere else that only a duck could get to.
    there, boxes, b = {(round(x * 10), round(z * 10)) for x, z in floor()}, solids(False), CUT_OFF
    for i in range(2, round(WIDE * 10) - 1):
        for j in range(2, round(DEEP * 10) - 1):
            x, z = i * 0.1, j * 0.1
            assert (i, j) in there or b[0] < x < b[2] and b[1] < z < b[3] or any(s[0] - 0.2 < x < s[2] + 0.2 and s[1] - 0.2 < z < s[3] + 0.2 for s in boxes), f"nobody gets to {x, z}"


def nearby(boxes, line, x="x", z="z", most=5, margin=0.55):
    """`line` for every box, but only for the boxes near (x, z): the house is
    halved until there are few enough of them. Whoever asks is within `margin`
    of them, and may be moved by less than that."""
    def halve(region, inside, deep):
        x0, z0, x1, z1 = region
        near = [b for b in inside if b[0] - margin < x1 and b[2] + margin > x0 and b[1] - margin < z1 and b[3] + margin > z0]
        pad = "    " * (deep + 1)
        if len(near) <= most or deep > 5:
            return [pad + line(b) for b in near]
        across = x1 - x0 > z1 - z0
        middle = (x0 + x1) / 2 if across else (z0 + z1) / 2
        low, high = ((x0, z0, middle, z1), (middle, z0, x1, z1)) if across else ((x0, z0, x1, middle), (x0, middle, x1, z1))
        return [f"{pad}if {x if across else z} < {float(round(middle, 3))} {{", *halve(low, near, deep + 1), f"{pad}}} else {{", *halve(high, near, deep + 1), pad + "}"]
    return halve((-1.0, -1.0, WIDE + 1, DEEP + 1), boxes, 0)


def decay():
    f = lambda v: f"{float(round(v, 3))}"
    lst = lambda vs: "[" + ", ".join(f(v) for v in vs) + "]"
    out = ["// Written by tools/scene.py from tools/house.py; change it there.", "",
           "// Whether the line from a to b touches a box, given that it might.",
           "shared fn cuts(ax: number, az: number, bx: number, bz: number, x0: number, z0: number, x1: number, z1: number) -> bool {",
           "    let dx = bx - ax;", "    let dz = bz - az;",
           "    let a = dx * (z0 - az) - dz * (x0 - ax);", "    let b = dx * (z1 - az) - dz * (x0 - ax);",
           "    let c = dx * (z0 - az) - dz * (x1 - ax);", "    let d = dx * (z1 - az) - dz * (x1 - ax);",
           "    return min(min(a, b), min(c, d)) <= 0.0 && max(max(a, b), max(c, d)) >= 0.0;", "}", "",
           "// Whether nothing stands in the way of a look.",
           "shared fn in_view(ax: number, az: number, bx: number, bz: number) -> bool {"]
    # Most of the house is nowhere near any one look.
    reach = ["    let west = min(ax, bx);", "    let east = max(ax, bx);", "    let north = min(az, bz);", "    let south = max(az, bz);"]
    blocked = lambda b: f"    if east >= {f(b[0])} && west <= {f(b[2])} && south >= {f(b[1])} && north <= {f(b[3])} && cuts(ax, az, bx, bz, {', '.join(f(v) for v in b)}) {{ return false; }}"
    out += reach + [blocked(b) for b in walls()]
    out += ["    return true;", "}", "", "// Whether that is inside the house, and as far from its outer walls: no look gets",
            "// that far, so nothing else asks about them. Nor behind the big bed, where nobody",
            "// could follow.",
            "shared fn indoors(x: number, z: number, r: number) -> bool {",
            f"    if x < {f(CUT_OFF[2])} && z > {f(CUT_OFF[1])} {{ return false; }}",
            f"    return x > r && x < {f(WIDE)} - r && z > r && z < {f(DEEP)} - r;", "}",
            "", "// Whether an adult can walk straight there.",
            "shared fn can_walk(ax: number, az: number, bx: number, bz: number) -> bool {"]
    out += reach + [blocked((b[0] - .2, b[1] - .2, b[2] + .2, b[3] + .2)) for b in solids(True)]
    out += ["    return true;", "}", "", "// Whether a child, or a dog, would be inside something.",
            "shared fn bumps(x: number, z: number, r: number) -> bool {"]
    out += nearby(solids(False), lambda b: f"if x > {f(b[0])} - r && x < {f(b[2])} + r && z > {f(b[1])} - r && z < {f(b[3])} + r {{ return true; }}")
    out += ["    return false;", "}", "",
            "// A round thing at `p`, moved out of one box: off its nearest side, or round its corner.",
            "shared fn clear_box(p: Vec2, r: number, x0: number, z0: number, x1: number, z1: number) -> Vec2 {",
            "    let near = Vec2(clamp(p.x, x0, x1), clamp(p.y, z0, z1));",
            "    let off = p - near;", "    let d = off.length;", "    if d >= r { return p; }",
            "    if d > 0.0001 { return near + off * (r / d); }",
            "    let w = p.x - x0;", "    let e = x1 - p.x;", "    let n = p.y - z0;", "    let s = z1 - p.y;",
            "    let least = min(min(w, e), min(n, s));",
            "    if least == w { return Vec2(x0 - r, p.y); }", "    if least == e { return Vec2(x1 + r, p.y); }",
            "    if least == n { return Vec2(p.x, z0 - r); }", "    return Vec2(p.x, z1 + r);", "}", "",
            "// The same, out of everything a child or a dog cannot walk through.",
            "shared fn clear_of(x: number, z: number, r: number) -> Vec2 {", "    var p = Vec2(x, z);"]
    out += nearby(solids(False), lambda b: f"if p.x > {f(b[0])} - r && p.x < {f(b[2])} + r && p.y > {f(b[1])} - r && p.y < {f(b[3])} + r {{ p = clear_box(p, r, {', '.join(f(v) for v in b)}); }}")
    out += ["    return p;", "}", "", "// Whether there is a rug or a carpet underfoot.",
            "shared fn soft_floor(x: number, z: number) -> bool {"]
    for b in SOFT:
        out.append(f"    if x > {f(b[0])} && x < {f(b[2])} && z > {f(b[1])} && z < {f(b[3])} {{ return true; }}")
    out += ["    return false;", "}", ""]
    tables = {"node_x": [n[0] for n in NODES], "node_z": [n[1] for n in NODES], "routes": [v for row in routes() for v in row],
              "hide_x": [h[0] for h in HIDES], "hide_z": [h[1] for h in HIDES], "hide_r": [h[2] for h in HIDES],
              "hide_how": [h[3] for h in HIDES], "rest_x": [h[4] for h in HIDES], "rest_wide": [h[5] for h in HIDES], "rest_z": [h[6] for h in HIDES],
              "creak_x": [c[0] for c in CREAKS], "creak_z": [c[1] for c in CREAKS],
              "lit_x": [c[0] for c in LIT], "lit_z": [c[1] for c in LIT], "lit_r": [c[2] for c in LIT]}
    for name, values in tables.items():
        out.append(f"shared fn {name}() -> List<number> {{ return {lst(values)}; }}")
    for name, many in (("NODES", NODES), ("HIDES", HIDES), ("CREAKS", CREAKS), ("POOLS", LIT)):
        out.append(f"shared const {name}: number = {f(len(many))};")
    out += [f"shared const DAD_UP: number = {f(DAD_UP)};", f"shared const FUSE: number = {f(FUSE)};", f"shared const TREE_STOP: number = {f(TREE_STOP)};", f"shared const BEDS_STOP: number = {f(BEDS_STOP)};"]
    return "\n".join(out) + "\n"


def for_tests():
    """The same, for `tests/runtime`."""
    return {"wide": WIDE, "deep": DEEP, "solids": solids(False), "walls": walls(), "hides": [h[:4] for h in HIDES], "creaks": CREAKS, "lit": LIT, "nodes": NODES, "routes": routes(), "fuse": FUSE}


if __name__ == "__main__":
    check(), routes()
