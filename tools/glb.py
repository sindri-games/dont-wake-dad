"""Writes a model as a small binary glTF file.

However many paints a model is made of, it is one mesh with one material, so
that it takes one draw. The paints are squares in a small picture the model
carries with it, and every corner of every triangle points at its own. Printed
cloth is a larger piece of the same picture. A second and a third picture, an
eighth of the size, say how rough each paint is and how much it glows.
"""
import io
import json
import math
import struct

from PIL import Image

BLOCK = 8  # A flat paint's square, in pixels; as large as JPEG's, so it stays exact.
SHADES = 4  # Squares to a paint that runs from shade into light.
DARK = (0.44, 0.40, 0.56)  # What is left of a colour in the deepest shade.


def rgb(colour):
    colour = colour.lstrip("#")
    return tuple(int(colour[i:i + 2], 16) for i in (0, 2, 4))


def to_linear(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def to_srgb(v):
    return round(255 * (v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))


class Paint:
    """A colour, how rough it is, and what it glows with. `cloth`, given a size
    in metres, returns a picture of the stuff at `fine` pixels to the metre."""

    def __init__(self, colour, rough=0.8, glow=None, strength=1.0, cloth=None, fine=256):
        self.colour, self.rough, self.cloth, self.fine = rgb(colour), rough, cloth, fine
        self.glow = [to_linear(c) * strength for c in rgb(glow)] if glow else [0.0] * 3


# --- Small vector helpers ---------------------------------------------------

def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def norm(a):
    length = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / length, a[1] / length, a[2] / length)


def rotation_matrix(degrees):
    """Degrees about X, then Y, then Z."""
    rx, ry, rz = (math.radians(d) for d in degrees)
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return ((cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz),
            (cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz),
            (-sy, sx * cy, cx * cy))


def apply(matrix, p):
    return tuple(row[0] * p[0] + row[1] * p[1] + row[2] * p[2] for row in matrix)


class Sheet:
    """The picture: flat paints in rows of squares, the printed ones below."""

    def __init__(self, flat, printed, shaded=False):
        self.shades = tall = SHADES if shaded else 1
        widest = max([math.ceil(w * paint.fine) + 2 * BLOCK for paint, w, _ in printed.values()] + [0])
        self.wide = max(8, math.ceil(widest / BLOCK), math.ceil(math.sqrt(len(flat))))
        self.at, self.pieces, x, y, deep = {}, [], 0, 0, 1
        for name in flat:
            if x == self.wide:
                x, y = 0, y + tall
            self.at[name] = ((x + 0.5) * BLOCK, (y + 0.5) * BLOCK, 0)
            self.pieces.append((x, y, 1, tall, flat[name], None))
            x += 1
        x, y = 0, y + tall if flat else 0
        for name, (paint, w, h) in sorted(printed.items(), key=lambda item: -item[1][2] * item[1][0].fine):
            across, down = (math.ceil((v * paint.fine) / BLOCK) + 2 for v in (w, h))
            if x + across > self.wide:
                x, y, deep = 0, y + deep, 1
            self.at[name] = ((x + 1) * BLOCK, (y + 1) * BLOCK, paint.fine)
            self.pieces.append((x, y, across, down, paint, paint.cloth(across * BLOCK / paint.fine, down * BLOCK / paint.fine)))
            x, deep = x + across, max(deep, down)
        self.high = max(y + h for _, y, _, h, _, _ in self.pieces)
        self.strength = max(max(p[4].glow) for p in self.pieces)

    def uv(self, name, uv, shade=0.0):
        x, y, fine = self.at[name]
        if not fine:
            uv, fine = (0, shade * (self.shades - 1)), BLOCK
        return (x + uv[0] * fine) / (self.wide * BLOCK), (y + uv[1] * fine) / (self.high * BLOCK)

    def picture(self):
        out = Image.new("RGB", (self.wide * BLOCK, self.high * BLOCK))
        for x, y, w, h, paint, cloth in self.pieces:
            box = (x * BLOCK, y * BLOCK, (x + w) * BLOCK, (y + h) * BLOCK)
            out.paste(cloth.convert("RGB").resize((w * BLOCK, h * BLOCK)) if cloth else paint.colour, box)
            if not cloth and h > 1 and not any(paint.glow):
                for row in range(h * BLOCK):
                    deep = min(1.0, max(0.0, ((row + 0.5) / BLOCK - 0.5) / (h - 1)))
                    out.paste(tuple(round(c * (1 - deep * (1 - d))) for c, d in zip(paint.colour, DARK)), (box[0], box[1] + row, box[2], box[1] + row + 1))
        return packed(out)

    def small(self, value):
        out = Image.new("RGB", (self.wide, self.high))
        for x, y, w, h, paint, _ in self.pieces:
            out.paste(value(paint), (x, y, x + w, y + h))
        return packed(out)

    def roughness(self):
        return self.small(lambda paint: (0, round(paint.rough * 255), 0))

    def glow(self):
        return self.small(lambda paint: tuple(to_srgb(c / self.strength) for c in paint.glow))


def packed(image):
    """Whichever file is smaller; the lossy one only for a large picture."""
    png = io.BytesIO()
    image.save(png, "PNG", optimize=True)
    if len(png.getvalue()) < 30_000:
        return png.getvalue(), "image/png"
    jpeg = io.BytesIO()
    image.save(jpeg, "JPEG", quality=86, subsampling=0, optimize=True)
    return min((png.getvalue(), "image/png"), (jpeg.getvalue(), "image/jpeg"), key=lambda f: len(f[0]))


class Mesh:
    """Triangles, by paint: points, normals, places on the cloth in metres, and
    the corners of the triangles."""

    def __init__(self):
        self.groups = {}

    def add(self, paint, points, normals, uvs, tris):
        ps, ns, ts, idx = self.groups.setdefault(paint, ([], [], [], []))
        base = len(ps)
        ps += points
        ns += normals
        ts += uvs
        for t in tris:
            idx.extend(base + i for i in t)

    def triangles(self):
        return sum(len(g[3]) // 3 for g in self.groups.values())

    def write(self, path, paints, name="model", shade=None):
        """`shade`, given a point and its normal, says how deep in shade the
        flat paint is there, from 0 to 1."""
        used = {n: g for n, g in self.groups.items() if g[3]}
        flat = {n: paints[n] for n in used if not paints[n].cloth}
        printed = {n: (paints[n], max(t[0] for t in used[n][2]), max(t[1] for t in used[n][2])) for n in used if paints[n].cloth}
        sheet = Sheet(flat, printed, shade is not None)
        # Corners that are the same in every way are one corner.
        seen, corners, indices = {}, [], []
        for paint, (ps, ns, ts, idx) in used.items():
            for i in idx:
                u, v = sheet.uv(paint, ts[i], min(1.0, max(0.0, shade(ps[i], ns[i]))) if shade else 0.0)
                corner = (*(round(c * 8192) / 8192 for c in ps[i]), *(round(c * 256) / 256 for c in ns[i]),
                          round(min(1.0, u) * 65535), round(min(1.0, v) * 65535))
                if corner not in seen:
                    seen[corner] = len(corners)
                    corners.append(corner)
                indices.append(seen[corner])
        binary, views, accessors = bytearray(), [], []

        def view(data, target=None):
            views.append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(data)} | ({"target": target} if target else {}))
            binary.extend(data + b"\0" * (-len(data) % 4))
            return len(views) - 1

        def accessor(data, kind, component, count, target=34962, **more):
            accessors.append({"bufferView": view(data, target), "componentType": component, "count": count, "type": kind} | more)
            return len(accessors) - 1

        n = len(corners)
        attributes = {
            "POSITION": accessor(b"".join(struct.pack("<3f", *c[:3]) for c in corners), "VEC3", 5126, n,
                                 min=[min(c[i] for c in corners) for i in range(3)], max=[max(c[i] for c in corners) for i in range(3)]),
            "NORMAL": accessor(b"".join(struct.pack("<3f", *c[3:6]) for c in corners), "VEC3", 5126, n),
            "TEXCOORD_0": accessor(b"".join(struct.pack("<2H", *c[6:]) for c in corners), "VEC2", 5123, n, normalized=True)}
        short = n < 65536
        order = accessor(struct.pack(f"<{len(indices)}{'H' if short else 'I'}", *indices), "SCALAR", 5123 if short else 5125, len(indices), 34963)
        pictures = [sheet.picture(), sheet.roughness()] + ([sheet.glow()] if sheet.strength else [])
        images = [{"bufferView": view(data), "mimeType": kind} for data, kind in pictures]
        material = {"name": "paint", "pbrMetallicRoughness": {
            "baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}, "metallicFactor": 0.0, "roughnessFactor": 1.0}}
        document = {"asset": {"version": "2.0", "generator": "Don't Wake Dad, tools/glb.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
                    "nodes": [{"mesh": 0, "name": name}], "materials": [material], "accessors": accessors, "bufferViews": views,
                    "meshes": [{"name": name, "primitives": [{"attributes": attributes, "indices": order, "material": 0}]}],
                    "images": images, "buffers": [{"byteLength": len(binary)}],
                    # Edges hold, and never blend with the paint next door: every small picture is read as it is.
                    "samplers": [{"magFilter": 9729, "minFilter": 9729 if not printed else 9987, "wrapS": 33071, "wrapT": 33071},
                                 {"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}],
                    "textures": [{"source": i, "sampler": min(i, 1)} for i in range(len(images))]}
        if sheet.strength:
            material["emissiveTexture"] = {"index": 2}
            material["emissiveFactor"] = [min(1.0, sheet.strength)] * 3
            if sheet.strength > 1:
                material["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": sheet.strength}}
                document["extensionsUsed"] = ["KHR_materials_emissive_strength"]
        text = json.dumps(document, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(binary)) + struct.pack("<I4s", len(text), b"JSON") + text
                         + struct.pack("<I4s", len(binary), b"BIN\0") + bytes(binary))
