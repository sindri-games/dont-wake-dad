"""Smooth, rounded shapes for toy figures and the room they fight in.

Everything is built facing +X, up +Y. A `Toy` is a `glb.Mesh` whose shapes have
smooth normals: rounded boxes, balls, limbs, lathes, pillows and flat cut-outs.
"""
import math

from glb import Mesh, apply, cross, norm, rotation_matrix, sub

HALF = math.pi / 2


class Toy(Mesh):
    def surface(self, material, rows, at=(0, 0, 0), turn=None, warp=None, normals=None, closed=False):
        """A grid of points as a smooth skin; normals are averaged over
        points that meet, unless given."""
        if warp:
            rows, normals = [[warp(p) for p in row] for row in rows], None
        tris = []
        points = [p for row in rows for p in row]
        width = len(rows[0])
        for r in range(len(rows) - 1):
            for c in range(width - 1):
                a, b = r * width + c, r * width + c + 1
                d, e = a + width, b + width
                tris += [(a, b, e), (a, e, d)]
        self.skin(material, points, tris, at, turn, [n for row in normals for n in row] if normals else None)

    def skin(self, material, points, tris, at=(0, 0, 0), turn=None, normals=None):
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
        matrix = rotation_matrix(turn) if turn else None
        ps, ns, idx = self.groups.setdefault(material, ([], [], []))
        base = len(ps)
        for p, n in zip(points, normals):
            if matrix:
                p, n = apply(matrix, p), apply(matrix, n)
            ps.append((p[0] + at[0], p[1] + at[1], p[2] + at[2]))
            ns.append(tuple(n))
        for t in tris:
            idx.extend(base + i for i in t)

    def soft(self, material, at, size, r=None, turn=None, warp=None, n=5):
        """A box with every edge rounded by `r` (one number, or one per axis):
        at half its size it is a ball or an egg."""
        h = [s / 2 for s in size]
        r = [min(h)] * 3 if r is None else [r] * 3 if isinstance(r, (int, float)) else list(r)
        r = [min(a, b) for a, b in zip(r, h)]
        inner = [a - b for a, b in zip(h, r)]
        rows, normals = [], []
        for half in (0, 1):
            for i in range(n + 1):
                phi = half * HALF + HALF * i / n
                row, nrow = [], []
                sy = 1 if half == 0 else -1
                for quarter in range(4):
                    sx, sz = ((1, 1), (-1, 1), (-1, -1), (1, -1))[quarter]
                    for j in range(n + 1):
                        t = quarter * HALF + HALF * j / n
                        d = (math.sin(phi) * math.cos(t), math.cos(phi), math.sin(phi) * math.sin(t))
                        row.append((sx * inner[0] + r[0] * d[0], sy * inner[1] + r[1] * d[1],
                                    sz * inner[2] + r[2] * d[2]))
                        nrow.append(norm((d[0] / r[0], d[1] / r[1], d[2] / r[2])))
                row.append(row[0])
                nrow.append(nrow[0])
                rows.append(row)
                normals.append(nrow)
        # Close the flat top and bottom, whose corners the rows leave open.
        self.surface(material, rows, at, turn, warp, normals)
        for y, up in ((h[1], 1), (-h[1], -1)):
            if inner[0] > 1e-6 and inner[2] > 1e-6:
                quad = [(inner[0], y, inner[2]), (inner[0], y, -inner[2]),
                        (-inner[0], y, -inner[2]), (-inner[0], y, inner[2])]
                if warp:
                    quad = [warp(p) for p in quad]
                self.skin(material, quad, [(0, 1, 2), (0, 2, 3)] if up > 0 else [(0, 2, 1), (0, 3, 2)],
                          at, turn, None if warp else [(0, up, 0)] * 4)

    def ball(self, material, at, size, turn=None, warp=None, n=6):
        size = (size,) * 3 if isinstance(size, (int, float)) else size
        self.soft(material, at, size, [s / 2 for s in size], turn, warp, n)

    def limb(self, material, a, b, ra, rb=None, n=14, caps=True):
        """A rounded limb from `a` to `b`, its thickness easing `ra` to `rb`.
        Without `caps` the ends are blunt: for the links of a chain."""
        rb = ra if rb is None else rb
        axis = sub(b, a)
        length = math.sqrt(sum(v * v for v in axis))
        axis = norm(axis)
        side = norm(cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0)))
        other = cross(axis, side)
        rings = []
        for i in range(6):
            t = -HALF + HALF * i / 5
            rings.append((math.sin(t) * ra, math.cos(t) * ra))
        for i in range(6):
            t = HALF * i / 5
            rings.append((length + math.sin(t) * rb, math.cos(t) * rb))
        if not caps:
            rings = [(-0.6 * ra, 0.8 * ra), (0, ra), (length, rb), (length + 0.6 * rb, 0.8 * rb)]
        rows = []
        for along, r in rings:
            row = []
            for k in range(n + 1):
                t = -math.tau * (k % n) / n
                c, s = math.cos(t) * r, math.sin(t) * r
                row.append(tuple(a[i] + axis[i] * along + side[i] * c + other[i] * s for i in range(3)))
            rows.append(row)
        self.surface(material, list(reversed(rows)))

    def lathe(self, material, at, profile, turn=None, n=20, scale=(1, 1), warp=None):
        """`profile`, (radius, height) from the top down, spun about Y."""
        rows = [[(math.cos(math.tau * (k % n) / n) * r * scale[0], y,
                  math.sin(math.tau * (k % n) / n) * r * scale[1]) for k in range(n + 1)] for r, y in profile]
        self.surface(material, rows, at, turn, warp)

    def cutout(self, material, outline, thick, at=(0, 0, 0), turn=None):
        """A flat shape in the XY plane, `thick` along Z, faces to +Z and -Z.
        The outline runs anticlockwise and is seen whole from its middle."""
        cx = sum(p[0] for p in outline) / len(outline)
        cy = sum(p[1] for p in outline) / len(outline)
        count = len(outline)
        for z, flip in ((thick / 2, False), (-thick / 2, True)):
            points = [(cx, cy, z)] + [(x, y, z) for x, y in outline]
            tris = [(0, 1 + i, 1 + (i + 1) % count) for i in range(count)]
            if flip:
                tris = [(a, c, b) for a, b, c in tris]
            self.skin(material, points, tris, at, turn, [(0, 0, -1 if flip else 1)] * len(points))
        for i in range(count):
            (x0, y0), (x1, y1) = outline[i], outline[(i + 1) % count]
            quad = [(x0, y0, thick / 2), (x0, y0, -thick / 2), (x1, y1, -thick / 2), (x1, y1, thick / 2)]
            self.skin(material, quad, [(0, 1, 2), (0, 2, 3)], at, turn)

    def pillow(self, material, at, size, turn=None, n=14):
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
                    row.append((u * w / 2 * (0.9 + 0.1 * v * v), v * h / 2 * (0.88 + 0.12 * u * u),
                                face * t / 2 * full))
                rows.append(row if face > 0 else list(reversed(row)))
            self.surface(material, rows, at, turn)


def heart(size, n=28):
    points = []
    for i in range(n):
        t = math.tau * i / n
        points.append((size * 16 * math.sin(t) ** 3 / 32,
                       size * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 32))
    return list(reversed(points))


def star(size, inner=0.5, points=5):
    out = []
    for i in range(points * 2):
        t = HALF + math.pi * i / points
        r = size / 2 * (1 if i % 2 == 0 else inner)
        out.append((math.cos(t) * r, math.sin(t) * r))
    return out


def ellipse(w, h, n=32):
    return [(math.cos(math.tau * i / n) * w / 2, math.sin(math.tau * i / n) * h / 2) for i in range(n)]
