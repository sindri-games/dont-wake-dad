"""Printed stuff: a tile drawn once and laid side by side, for pyjamas, quilts,
carpets and wallpaper. A model carries it as a picture, so that a pattern costs
no triangles."""
import math

from PIL import Image, ImageDraw

from toy import ellipse, heart, star

OVER = 4  # Drawn this much larger, for smooth edges.

BAT = [(0.0, 0.3), (0.12, 0.42), (0.17, 0.27), (0.45, 0.42), (0.95, 0.3), (1.0, -0.1), (0.78, 0.0), (0.62, -0.2), (0.42, -0.06), (0.2, -0.3), (0.0, -0.42)]
BAT = [(-x / 2, y / 2) for x, y in BAT if x] + [(x / 2, y / 2) for x, y in BAT[::-1]]
GHOST = [(x * 0.62, y * 0.62) for x, y in ((-0.5, -0.8), (-0.28, -0.62), (0.0, -0.82), (0.28, -0.62), (0.5, -0.8), (0.52, 0.2), (0.32, 0.68), (0.0, 0.82), (-0.32, 0.68), (-0.52, 0.2))]


class Cloth:
    """A tile `wide` by `high` metres on a plain ground, at `fine` pixels to
    the metre. Called with a size in metres, it returns that much of it."""

    def __init__(self, ground, wide, high=None, fine=256):
        self.size, self.fine, self.tile = (wide, high or wide), fine, None
        self.image = Image.new("RGB", tuple(round(v * fine) * OVER for v in self.size), ground)

    def shape(self, colour, outline, x, y, size=1.0, turn=0.0):
        """An outline with its middle at (x, y) from the top left. What sticks
        out on one side comes back in on the other."""
        draw, (w, h) = ImageDraw.Draw(self.image), self.size
        c, s, k = math.cos(math.radians(turn)), math.sin(math.radians(turn)), self.fine * OVER
        for ox in (-w, 0, w):
            for oy in (-h, 0, h):
                draw.polygon([((x + ox + (px * c - py * s) * size) * k, (y + oy - (px * s + py * c) * size) * k) for px, py in outline], fill=colour)
        return self

    def dot(self, colour, x, y, wide, high=None):
        return self.shape(colour, ellipse(wide, high or wide), x, y)

    def band(self, colour, at, wide, down=False, shows=1.0):
        """A stripe across or down the whole tile, woven in as far as it shows."""
        k = self.fine * OVER
        a, b = round((at - wide / 2) * k), round((at + wide / 2) * k)
        box = (a, 0, b, self.image.height) if down else (0, a, self.image.width, b)
        piece = self.image.crop(box)
        self.image.paste(Image.blend(piece, Image.new("RGB", piece.size, colour), shows), box)
        return self

    def __call__(self, w, h):
        tile = self.tile = self.tile or self.image.resize(tuple(v // OVER for v in self.image.size), Image.LANCZOS)
        out = Image.new("RGB", (round(w * self.fine), round(h * self.fine)))
        for x in range(0, out.width, tile.width):
            for y in range(0, out.height, tile.height):
                out.paste(tile, (x, y))
        return out


def tartan():
    c = Cloth("#cf2a2b", 0.19)
    for down in (False, True):
        c.band("#8d1a22", 0.095, 0.085, down, 0.55)
    for down in (False, True):
        c.band("#241722", 0.095, 0.022, down, 0.92).band("#fff3e6", 0.066, 0.009, down, 0.9).band("#fff3e6", 0.124, 0.009, down, 0.9)
        c.band("#ffc63d", 0.004, 0.007, down, 0.75)
    return c


def hearts():
    c = Cloth("#f0508a", 0.15, fine=384)
    for x, y, size, turn in ((0.04, 0.04, 0.062, -10), (0.115, 0.115, 0.062, 12)):
        c.shape("#fff1f0", heart(1.0), x, y, size, turn)
    return c.shape("#ffd24a", star(1.0), 0.115, 0.04, 0.032, 14).shape("#ffd24a", star(1.0), 0.04, 0.115, 0.032, -8)


def spooks():
    """Bats and ghosts, the whole year round."""
    c = Cloth("#e8803a", 0.21, fine=384)
    c.shape("#262230", BAT, 0.055, 0.05, 0.095, 6).shape("#262230", BAT, 0.158, 0.155, 0.095, -9)
    for x, y, turn in ((0.158, 0.05, 8), (0.055, 0.155, -6)):
        c.shape("#fff3dc", GHOST, x, y, 0.066, turn)
        for s in (-1, 1):
            c.dot("#262230", x + s * 0.009, y - 0.012, 0.011, 0.016)
    return c.dot("#ffd24a", 0.107, 0.102, 0.012).dot("#ffd24a", 0.004, 0.102, 0.012).dot("#ffd24a", 0.107, 0.207, 0.012)


def bears():
    """Moons, stars and one bear, on midnight blue."""
    c = Cloth("#2b3a6b", 0.2, fine=384)
    x, y = 0.052, 0.054
    for s in (-1, 1):
        c.dot("#c08a55", x + s * 0.021, y - 0.021, 0.022)
    c.dot("#c08a55", x, y, 0.06, 0.054).dot("#ecca9c", x, y + 0.01, 0.028, 0.022).dot("#2b1d22", x, y + 0.004, 0.011, 0.008)
    for s in (-1, 1):
        c.dot("#2b1d22", x + s * 0.013, y - 0.006, 0.008)
    c.dot("#ffe48a", 0.15, 0.15, 0.056).dot("#2b3a6b", 0.163, 0.142, 0.05)
    for x, y, size in ((0.15, 0.045, 0.036), (0.05, 0.15, 0.03), (0.102, 0.1, 0.018), (0.004, 0.1, 0.018), (0.104, 0.002, 0.014)):
        c.shape("#fff3dc", star(1.0), x, y, size, 10)
    return c


def roses():
    """What every grandmother's nightgown is made of."""
    c = Cloth("#a58ce0", 0.19, fine=320)
    for x, y, turn in ((0.047, 0.05, 0), (0.142, 0.145, 40)):
        for s in (-1, 1):
            c.shape("#5fae7c", ellipse(0.03, 0.013, 10), x + s * 0.027, y + 0.014, 1.0, s * 28)
        for k in range(5):
            a = math.radians(turn + 72 * k)
            c.dot("#ffd9e6" if k % 2 else "#ffc1d6", x + math.cos(a) * 0.014, y + math.sin(a) * 0.014, 0.022)
        c.dot("#ffe48a", x, y, 0.014)
    return c.dot("#c9b8f2", 0.142, 0.05, 0.012).dot("#c9b8f2", 0.047, 0.145, 0.012)


def snow(ground, flake="#ffffff", tile=0.42, size=0.17, fine=128):
    """Six-armed flakes, for quilts and for a kitchen cloth."""
    c = Cloth(ground, tile, fine=fine)
    arm = [(-0.035, 0), (0.035, 0), (0.035, 0.2), (0.16, 0.32), (0.13, 0.36), (0.035, 0.29), (0.035, 0.5), (-0.035, 0.5), (-0.035, 0.29), (-0.13, 0.36), (-0.16, 0.32), (-0.035, 0.2)]
    for x, y, big in ((0.25, 0.25, 1.0), (0.75, 0.75, 1.0), (0.75, 0.22, 0.5), (0.25, 0.74, 0.5)):
        for k in range(6):
            c.shape(flake, arm, x * tile, y * tile, size * big, 60 * k)
    return c
