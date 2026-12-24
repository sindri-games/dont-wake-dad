"""Smooth, rounded shapes for toy people and the house they live in.

Everything faces +X with +Y up. How finely a shape is cut follows from how
thick it is, unless `n` says otherwise: everything is seen from about as far.
"""
import math

from glb import Mesh, apply, cross, dot, norm, rotation_matrix, sub

HALF = math.pi / 2


def steps(r, most=7):
    """Flat pieces to a quarter turn of something this thick."""
    return max(1, min(most, int(10 * math.sqrt(r) + 0.25)))


def around(r):
    """Flat pieces all the way round it."""
    return max(4, min(28, round(42 * math.sqrt(r))))


class Toy(Mesh):
    def skin(self, paint, points, tris, at=(0, 0, 0), turn=None, normals=None, uv=None):
        """Loose triangles; the normals are averaged over points that meet,
        unless given."""
        def key(p):
            return (round(p[0], 4), round(p[1], 4), round(p[2], 4))
        tris = [t for t in tris if len({key(points[i]) for i in t}) == 3]
        if normals is None:
            total = {}
            for t in tris:
                n = cross(sub(points[t[1]], points[t[0]]), sub(points[t[2]], points[t[0]]))
                for i in t:
                    k = key(points[i])
                    m = total.get(k, (0, 0, 0))
                    total[k] = (m[0] + n[0], m[1] + n[1], m[2] + n[2])
            normals = [norm(total.get(key(p), (0, 1, 0))) for p in points]
        if uv:
            u, v = min(t[0] for t in uv), min(t[1] for t in uv)
            uv = [(t[0] - u, t[1] - v) for t in uv]
        matrix = rotation_matrix(turn) if turn else None
        if matrix:
            points, normals = [apply(matrix, p) for p in points], [apply(matrix, n) for n in normals]
        self.add(paint, [(p[0] + at[0], p[1] + at[1], p[2] + at[2]) for p in points], [tuple(n) for n in normals], uv or [(0, 0)] * len(points), tris)

    def surface(self, paint, rows, at=(0, 0, 0), turn=None, warp=None, normals=None, hide=None):
        """A grid of points, from the top down and anticlockwise seen from
        above. Cloth is laid on as wide as it is at its widest. Where `hide`
        says so there is something else on top, and nothing is made."""
        if warp:
            rows, normals = [[warp(p) for p in row] for row in rows], None
        wide, tris, uv, down = len(rows[0]), [], [], 0.0
        girth = max(sum(math.dist(p, q) for p, q in zip(row, row[1:])) for row in rows)
        for r, row in enumerate(rows):
            if r:
                down += sum(math.dist(p, q) for p, q in zip(rows[r - 1], row)) / wide
                for c in range(wide - 1):
                    a, d = (r - 1) * wide + c, r * wide + c
                    tris += [(a, a + 1, d + 1), (a, d + 1, d)]
            uv += [(girth * (1 - c / (wide - 1)), down) for c in range(wide)]
        points = [p for row in rows for p in row]
        if hide:
            tris = [t for t in tris if not all(hide(points[i]) for i in t)]
        self.skin(paint, points, tris, at, turn, [n for row in normals for n in row] if normals else None, uv)

    def box(self, paint, at, size, turn=None, sides="xXYzZ"):
        """Flat faces and sharp edges. A capital is the side towards more;
        nobody sees the underneath unless it is asked for."""
        h = [s / 2 for s in size]
        for side in sides:
            axis, s = "xyz".index(side.lower()), 1 if side.isupper() else -1
            u, v = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[axis]
            points, uv = [], []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = [0, 0, 0]
                p[axis], p[u], p[v] = s * h[axis], a * h[u], b * h[v]
                points.append(tuple(p))
                uv.append(((a * (-s if axis == 0 else s if axis == 2 else 1) + 1) * h[u], (1 + b if axis == 1 else 1 - b) * h[v]))
            n = tuple(s if i == axis else 0 for i in range(3))
            out = dot(cross(sub(points[1], points[0]), sub(points[2], points[0])), n) > 0
            self.skin(paint, points, [(0, 1, 2), (0, 2, 3)] if out else [(0, 2, 1), (0, 3, 2)], at, turn, [n] * 4, uv)

    def soft(self, paint, at, size, r=None, turn=None, warp=None, n=None, hide=None):
        """A box with every edge rounded by `r` (one number, or one per axis):
        at half its size it is a ball or an egg."""
        h = [s / 2 for s in size]
        r = [min(h)] * 3 if r is None else [r] * 3 if isinstance(r, (int, float)) else list(r)
        r = [min(a, b) for a, b in zip(r, h)]
        n = n or steps(max(r))
        inner = [a - b for a, b in zip(h, r)]
        rows, normals = [], []
        for half in (0, 1):
            for i in range(n + 1):
                phi = half * HALF + HALF * i / n
                if half and not i and inner[1] < 1e-6:
                    continue  # An egg has one waist.
                row, nrow = [], []
                sy = 1 if half == 0 else -1
                for quarter in range(4):
                    sx, sz = ((1, 1), (-1, 1), (-1, -1), (1, -1))[quarter]
                    for j in range(n + 1):
                        t = quarter * HALF + HALF * j / n
                        d = (math.sin(phi) * math.cos(t), math.cos(phi), math.sin(phi) * math.sin(t))
                        row.append((sx * inner[0] + r[0] * d[0], sy * inner[1] + r[1] * d[1], sz * inner[2] + r[2] * d[2]))
                        nrow.append(norm((d[0] / r[0], d[1] / r[1], d[2] / r[2])))
                rows.append(row + row[:1])
                normals.append(nrow + nrow[:1])
        self.surface(paint, rows, at, turn, warp, normals, hide)
        # The rows leave the flat top and bottom open.
        for y, up in ((h[1], 1), (-h[1], -1)):
            if inner[0] > 1e-6 and inner[2] > 1e-6 and not (hide and hide((0, y, 0))):
                quad = [(inner[0], y, inner[2]), (inner[0], y, -inner[2]), (-inner[0], y, -inner[2]), (-inner[0], y, inner[2])]
                uv = [(p[0], p[2]) for p in quad]
                self.skin(paint, [warp(p) for p in quad] if warp else quad, [(0, 1, 2), (0, 2, 3)] if up > 0 else [(0, 2, 1), (0, 3, 2)],
                          at, turn, None if warp else [(0, up, 0)] * 4, uv)

    def ball(self, paint, at, size, turn=None, warp=None, n=None, hide=None):
        size = (size,) * 3 if isinstance(size, (int, float)) else size
        self.soft(paint, at, size, [s / 2 for s in size], turn, warp, n, hide)

    def limb(self, paint, a, b, ra, rb=None, n=None):
        """Rounded at both ends, its thickness easing `ra` to `rb`."""
        rb = ra if rb is None else rb
        length, c = math.dist(a, b), steps(max(ra, rb))
        turns = [HALF * i / c for i in range(c + 1)]
        self.spun(paint, a, sub(b, a), [(-math.cos(t) * ra, math.sin(t) * ra) for t in turns] + [(length + math.sin(t) * rb, math.cos(t) * rb) for t in turns],
                  n or around(max(ra, rb)))

    def spun(self, paint, a, axis, rings, n):
        """Rings, (how far along, how wide), about a line from `a`."""
        axis = norm(axis)
        side = norm(cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0)))
        other = cross(axis, side)
        self.surface(paint, [[tuple(a[i] + axis[i] * along + (side[i] * math.cos(t) + other[i] * math.sin(t)) * r for i in range(3))
                              for t in (math.tau * (k % n) / n for k in range(n + 1))] for along, r in rings])

    def tube(self, paint, path, thick, n=None):
        """A string through `path`, as thick at each point as `thick` says,
        closed at the ends or, if they meet, joined."""
        last = len(path) - 1
        thick = [thick] * (last + 1) if isinstance(thick, (int, float)) else thick
        n = n or max(4, around(max(thick)) - 1)
        loop = math.dist(path[0], path[last]) < 1e-6
        rows, side = [], None
        for i, p in enumerate(path):
            before, after = (path[last - 1], path[1]) if loop and i in (0, last) else (path[max(0, i - 1)], path[min(last, i + 1)])
            along = norm(sub(after, before))
            side = side or cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (1, 0, 0))
            side = norm(sub(side, tuple(c * dot(side, along) for c in along)))
            other = cross(along, side)
            row = [tuple(p[k] + (side[k] * math.cos(t) + other[k] * math.sin(t)) * thick[i] for k in range(3)) for t in (math.tau * (k % n) / n for k in range(n + 1))]
            if i == 0 and not loop:
                rows.append([tuple(p[k] - along[k] * thick[i] * 0.7 for k in range(3))] * (n + 1))
            rows.append(row)
            if i == last and not loop:
                rows.append([tuple(p[k] + along[k] * thick[i] * 0.7 for k in range(3))] * (n + 1))
        self.surface(paint, rows)

    def lock(self, paint, path, wide, middle, high=0.45):
        """A lock of hair along `path`, over a head whose middle is `middle`."""
        rows, last = [], len(path) - 1
        for i, p in enumerate(path):
            along, up = norm(sub(path[min(last, i + 1)], path[max(0, i - 1)])), norm(sub(p, middle))
            side, w = norm(cross(up, along)), wide[i]
            rows.append([tuple(p[k] + side[k] * w * s + up[k] * w * h for k in range(3)) for s, h in ((1, -0.35), (0.5, high * 0.8), (-0.5, high * 0.8), (-1, -0.35))])
        self.surface(paint, rows)

    def lathe(self, paint, at, profile, turn=None, n=None, scale=(1, 1), warp=None):
        """`profile`, (radius, height) from the top down, spun about Y."""
        n = n or max(6, around(max(r for r, _ in profile)))
        rows = [[(math.cos(math.tau * (k % n) / n) * r * scale[0], y, math.sin(math.tau * (k % n) / n) * r * scale[1]) for k in range(n + 1)] for r, y in profile]
        self.surface(paint, rows, at, turn, warp)

    def cutout(self, paint, outline, thick, at=(0, 0, 0), turn=None, back=False):
        """A flat shape in the XY plane, `thick` along Z, its face to +Z. The
        outline runs anticlockwise and is seen whole from its middle."""
        cx, cy = (sum(p[i] for p in outline) / len(outline) for i in (0, 1))
        count, h = len(outline), thick / 2
        for z in (h, -h) if back else (h,):
            points = [(cx, cy, z)] + [(x, y, z) for x, y in outline]
            tris = [(0, 1 + i, 1 + (i + 1) % count) if z > 0 else (0, 1 + (i + 1) % count, 1 + i) for i in range(count)]
            self.skin(paint, points, tris, at, turn, [(0, 0, 1 if z > 0 else -1)] * len(points), [(p[0], -p[1]) for p in points])
        for i in range(count):
            (x0, y0), (x1, y1) = outline[i], outline[(i + 1) % count]
            quad = [(x0, y0, h), (x0, y0, -h), (x1, y1, -h), (x1, y1, h)]
            self.skin(paint, quad, [(0, 1, 2), (0, 2, 3)], at, turn, uv=[(p[0], -p[1]) for p in quad])

    def pillow(self, paint, at, size, turn=None, n=6):
        """Plump in the middle, pinched at the seams, its corners sticking out."""
        w, h, t = size
        for face in (1, -1):
            rows = []
            for i in range(n + 1):
                v = math.sin((i / n * 2 - 1) * HALF)
                row = []
                for j in range(n + 1):
                    u = math.sin((j / n * 2 - 1) * HALF)
                    full = max(0.0, (1 - u ** 4) * (1 - v ** 4)) ** 0.42
                    row.append((u * w / 2 * (0.9 + 0.1 * v * v), v * h / 2 * (0.88 + 0.12 * u * u), face * t / 2 * full))
                rows.append(row if face > 0 else row[::-1])
            self.surface(paint, rows, at, turn)

    def put(self, other, at=(0, 0, 0), turn=None, size=1.0):
        """Another toy, as a part of this one."""
        matrix = rotation_matrix(turn or (0, 0, 0))
        for paint, (ps, ns, ts, idx) in other.groups.items():
            ps = [tuple(c * size + o for c, o in zip(apply(matrix, p), at)) for p in ps]
            self.add(paint, ps, [apply(matrix, n) for n in ns], ts, [tuple(idx[i:i + 3]) for i in range(0, len(idx), 3)])


def heart(size, n=20):
    points = []
    for i in range(n):
        t = math.tau * i / n
        points.append((size * 16 * math.sin(t) ** 3 / 32,
                       size * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 32))
    return points[::-1]


def star(size, inner=0.5, points=5):
    out = []
    for i in range(points * 2):
        t, r = HALF + math.pi * i / points, size / 2 * (1 if i % 2 == 0 else inner)
        out.append((math.cos(t) * r, math.sin(t) * r))
    return out


def ellipse(w, h, n=24):
    return [(math.cos(math.tau * i / n) * w / 2, math.sin(math.tau * i / n) * h / 2) for i in range(n)]
