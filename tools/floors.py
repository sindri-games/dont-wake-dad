"""The floors of the whole house, drawn as one picture and cut up by room:
boards, tiles, carpets and rugs, and the soft dark around whatever stands on
them, which no light in the engine would make."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import cloth
import house
from glb import BLOCK, rgb
from toy import ellipse, star

FINE = 96  # Pixels to the metre.
EDGE = 0.25  # How much further than the outer walls it goes, in metres.
OVER = 2


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


class Floor:
    """A drawing in metres, twice as large as it will be."""

    def __init__(self):
        self.k = FINE * OVER
        self.image = Image.new("RGB", (round((house.WIDE + 2 * EDGE) * self.k), round((house.DEEP + 2 * EDGE) * self.k)), rgb("#5b3a25"))
        self.draw = ImageDraw.Draw(self.image)

    def at(self, x, z):
        return (x + EDGE) * self.k, (z + EDGE) * self.k

    def rect(self, box, colour):
        self.draw.rectangle((*self.at(box[0], box[1]), *self.at(box[2], box[3])), colour)

    def shape(self, outline, x, z, colour, size=1.0, turn=0.0):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        self.draw.polygon([self.at(x + (px * c - pz * s) * size, z + (px * s + pz * c) * size) for px, pz in outline], colour)

    def laid(self, stuff, box, outline=None, thick=0.05):
        """A piece of cloth on the floor, with the dark its edge throws."""
        x0, y0, x1, y1 = (round(v) for v in (*self.at(box[0], box[1]), *self.at(box[2], box[3])))
        piece = stuff((x1 - x0) / self.k, (y1 - y0) / self.k).resize((x1 - x0, y1 - y0), Image.LANCZOS)
        mask = Image.new("L", self.image.size)
        pen, cx, cz = ImageDraw.Draw(mask), (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        if outline:
            pen.polygon([self.at(cx + x, cz + z) for x, z in outline], 255)
        else:
            pen.rectangle((x0, y0, x1 - 1, y1 - 1), 255)
        soft = mask.filter(ImageFilter.GaussianBlur(thick * self.k * 0.6)).point(lambda v: v * 5 // 9)
        self.image.paste((26, 14, 30), (0, 0), soft)
        self.image.paste(piece, (x0, y0), mask.crop((x0, y0, x1, y1)))


def boards(f, box, rng, deep=0.2):
    shades = [rgb(c) for c in ("#a8714a", "#9d6743", "#b27b52", "#a36c48")]
    z = box[1]
    while z < box[3] - 0.01:
        x = box[0] - rng.uniform(0, 1.2)
        while x < box[2]:
            end = x + rng.uniform(1.3, 2.4)
            tone = mix(rng.choice(shades), rng.choice(((60, 34, 22), (232, 178, 128))), rng.uniform(0, 0.1))
            piece = (max(x, box[0]), z, min(end, box[2]), min(z + deep, box[3]))
            f.rect(piece, tone)
            # The grain, a line that wanders and now and then parts round a knot.
            for k in range(4):
                line, y = [], z + deep * (k + rng.uniform(0.2, 0.8)) / 4
                for i in range(9):
                    y += rng.uniform(-0.006, 0.006)
                    line.append(f.at(piece[0] + (piece[2] - piece[0]) * i / 8, min(z + deep - 0.01, max(z + 0.01, y))))
                f.draw.line(line, mix(tone, (72, 40, 26), rng.uniform(0.16, 0.34)), rng.choice((1, 2, 2)))
            if rng.random() < 0.35:
                kx, kz = rng.uniform(piece[0], piece[2]), z + deep * rng.uniform(0.3, 0.7)
                f.shape(ellipse(0.05, 0.026), kx, kz, mix(tone, (60, 32, 20), 0.55)), f.shape(ellipse(0.028, 0.012), kx, kz, mix(tone, (40, 22, 14), 0.75))
            f.rect((piece[0], z + deep - 0.008, piece[2], z + deep), mix(tone, (40, 22, 16), 0.72))
            if end < box[2]:
                f.rect((end - 0.008, z, end, z + deep), mix(tone, (40, 22, 16), 0.72))
                for side in (0.045, deep - 0.045):
                    f.shape(ellipse(0.016, 0.016, 8), end - 0.04, z + side, (66, 40, 30)), f.shape(ellipse(0.016, 0.016, 8), end + 0.035, z + side, (66, 40, 30))
            x = end
        z += deep


def tiles(f, box, rng, size=0.5):
    f.rect(box, rgb("#7384a8"))
    for i in range(round((box[2] - box[0]) / size)):
        for j in range(round((box[3] - box[1]) / size)):
            tone = mix(rgb("#cfd8e6" if (i + j) % 2 else "#93a7c6"), (255, 255, 255), rng.uniform(0, 0.1))
            x, z, g = box[0] + i * size, box[1] + j * size, 0.008
            f.rect((x + g, z + g, x + size - g, z + size - g), tone)
            f.rect((x + g, z + g, x + size - g, z + g + 0.012), mix(tone, (255, 255, 255), 0.35))


def carpet(ground, pattern, motif, size, step):
    c = cloth.Cloth(ground, step, fine=128)
    return c.shape(pattern, motif, step * 0.25, step * 0.3, size, 8).shape(pattern, motif, step * 0.75, step * 0.8, size, -14)


def framed(ground, bands, middle):
    """A rug: bands of (colour, how wide) from the outside in, then `middle`."""
    def stuff(w, h):
        k = FINE * OVER
        image = Image.new("RGB", (round(w * k), round(h * k)), ground)
        draw, inset = ImageDraw.Draw(image), 0.0
        for colour, wide in bands:
            draw.rectangle((inset * k, inset * k, image.width - inset * k, image.height - inset * k), colour)
            inset += wide
        a = round(inset * k)
        image.paste(middle(w - 2 * inset, h - 2 * inset).resize((image.width - 2 * a, image.height - 2 * a), Image.LANCZOS), (a, a))
        return image
    return stuff


def oval(w, h, bands):
    """The same, round: bands of (colour or cloth, share of the whole)."""
    def stuff(_w, _h):
        k = FINE * OVER
        image = Image.new("RGB", (round(w * k), round(h * k)), bands[0][0])
        for what, share in bands:
            mask = Image.new("L", image.size)
            ImageDraw.Draw(mask).ellipse([v * s for v, s in zip((image.width, image.height, image.width, image.height), (0.5 - share / 2, 0.5 - share / 2, 0.5 + share / 2, 0.5 + share / 2))], 255)
            image.paste(what(w, h).resize(image.size, Image.LANCZOS) if callable(what) else Image.new("RGB", image.size, what), (0, 0), mask)
        return image
    return stuff


def shaded(image):
    """Darker, and cooler, the closer to something that stands there."""
    k = FINE // 4
    size = (image.width // 4, image.height // 4)
    dark = np.zeros((size[1], size[0]), np.float32)

    def blurred(boxes, spread, strength):
        mask = Image.new("L", size)
        draw = ImageDraw.Draw(mask)
        for b in boxes:
            draw.rectangle([round((v + EDGE) * k) for v in b], 255)
        return np.asarray(mask.filter(ImageFilter.GaussianBlur(spread * k)), np.float32) / 255 * strength

    walls, things = house.OUTER + house.INNER, list(house.TALL.values()) + list(house.LOW.values())
    for part in (blurred(walls, 0.07, 0.5), blurred(walls, 0.3, 0.55), blurred(things, 0.05, 0.5), blurred(things, 0.2, 0.75), blurred(house.TABLES.values(), 0.22, 0.6)):
        dark += part
    dark = np.asarray(Image.fromarray((np.clip(dark, 0, 0.72) * 255).astype(np.uint8)).resize(image.size, Image.BICUBIC), np.float32)[..., None] / 255
    pixels = np.asarray(image, np.float32) * (1 - dark * np.array([1.0, 0.98, 0.84], np.float32))
    # Moonlight through the windows, lying on the floor.
    light = Image.new("L", image.size)
    draw = ImageDraw.Draw(light)
    for x in house.WINDOWS:
        for i in range(2):
            for j in range(2):
                a, b = x - 0.56 + i * 0.6, x - 0.04 + i * 0.6
                z0, z1 = 0.5 + j * 0.68, 1.1 + j * 0.68
                lean = lambda z: (z - 0.2) * 0.34
                draw.polygon([((px + EDGE) * FINE, (pz + EDGE) * FINE) for px, pz in ((a + lean(z0), z0), (b + lean(z0), z0), (b + lean(z1), z1), (a + lean(z1), z1))], 255)
    glow = np.asarray(light.filter(ImageFilter.GaussianBlur(0.03 * FINE)), np.float32)[..., None] / 255
    pixels = pixels * (1 + glow * np.array([-0.06, 0.08, 0.3], np.float32)) + glow * np.array([2, 16, 46], np.float32)
    grain = np.random.default_rng(2).normal(0, 2.2, pixels.shape[:2])[..., None]
    return Image.fromarray(np.clip(pixels + grain, 0, 255).astype(np.uint8))


@functools.cache
def whole():
    f, rng = Floor(), random.Random(5)
    rooms = house.ROOMS
    for name in ("hall", "living", "dining"):
        boards(f, rooms[name], rng)
    tiles(f, rooms["kitchen"], rng)
    f.laid(carpet("#8f80b4", "#a497c6", star(1.0), 0.11, 0.7), rooms["kids"], thick=0)
    f.laid(carpet("#a497c6", "#b3a7d2", [(0, -0.5), (0.3, 0), (0, 0.5), (-0.3, 0)], 0.16, 0.36), rooms["parents"], thick=0)
    red, cream, teal, gold = "#b83c50", "#f3d9b8", "#2b7f8b", "#e2b04a"
    # A round one with a moon for the children, and one by the big bed.
    f.laid(oval(1.9, 1.5, [("#f3d9b8", 1), ("#6d7fd0", 0.92), (cloth.bears(), 0.84)]), (1.55, 2.55, 3.45, 4.05), ellipse(1.9, 1.5, 48))
    f.laid(oval(1.5, 1.0, [("#fff1e0", 1), (red, 0.86), (cream, 0.62)]), (3.15, 7.8, 4.65, 8.8), ellipse(1.5, 1.0, 40))
    diamonds = carpet(teal, "#3f9aa3", [(0, -0.5), (0.34, 0), (0, 0.5), (-0.34, 0)], 0.2, 0.3)
    f.laid(framed(cream, [(cream, 0.03), (teal, 0.05), (gold, 0.025)], diamonds), (4.8, 5.1, 9.2, 5.9), thick=0.04)
    for z in (5.12 + 0.045 * k for k in range(18)):
        for x, s in ((4.8, -1), (9.2, 1)):
            f.draw.line([f.at(x, z), f.at(x + 0.08 * s, z + 0.012)], rgb(cream), 3)
    f.laid(framed(red, [(red, 0.05), (cream, 0.04), (red, 0.07), (gold, 0.02)], cloth.snow(red, cream, 0.62, 0.3)), (5.8, 7.7, 9.2, 10.0))
    f.laid(oval(3.6, 2.5, [(cream, 1), (red, 0.95), (cream, 0.8), ("#8d2a3e", 0.77), (cloth.snow("#b83c50", "#f3d9b8", 0.6, 0.32), 0.72)]), (11.4, 2.15, 15.0, 4.65), ellipse(3.6, 2.5, 64))
    small = f.image.resize((f.image.width // OVER, f.image.height // OVER), Image.LANCZOS)
    return shaded(small)


def cut(room):
    """That room's floor as cloth, which starts a square before its corner."""
    x, z, _, _ = house.ROOMS[room]
    def stuff(w, h):
        a, b = round((x + EDGE) * FINE) - BLOCK, round((z + EDGE) * FINE) - BLOCK
        return whole().crop((a, b, a + round(w * FINE), b + round(h * FINE)))
    return stuff


if __name__ == "__main__":
    import sys
    whole().save(sys.argv[1])
