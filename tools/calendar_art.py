"""Draws the calendar, a tall house in the snow whose door and windows are the
doors to open: python3 tools/calendar_art.py

Everything is laid out in the stylesheet's `q` around the middle of the screen,
with y upwards, and `PLACES` is where `scene.py` puts the doors on it.
"""
import math
import pathlib
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = pathlib.Path(__file__).resolve().parents[1] / "assets" / "textures"
WIDE, HIGH, MID = 324, 640, -10
# The front door, three floors of windows, and the attic: x, y, width, height.
PLACES = [(0, -246, 66, 84), (-58, -142, 78, 78), (58, -142, 78, 78), (-58, -42, 78, 78), (58, -42, 78, 78), (-58, 58, 78, 78), (58, 58, 78, 78), (0, 157, 66, 66)]
HALF, FLOOR, EAVES, TOP = 118, -292, 112, 262
SCALE, FINE = 2.5, 2

INK, SNOW, SHADE = (22, 18, 58), (236, 242, 255), (158, 176, 232)


class Drawing:
    """Lengths in q, y upwards, drawn finer than it is saved."""

    def __init__(self):
        self.k = SCALE * FINE
        self.im = Image.new("RGBA", (round(WIDE * self.k), round(HIGH * self.k)))

    def at(self, x, y):
        return ((x + WIDE / 2) * self.k, (HIGH / 2 + MID - y) * self.k)

    def shape(self, draw, blur=0.0):
        """`draw` on a layer of its own, which then goes on top."""
        layer = Image.new("RGBA", self.im.size)
        draw(ImageDraw.Draw(layer))
        self.im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur * self.k)) if blur else layer)

    def poly(self, points, fill, blur=0.0):
        self.shape(lambda d: d.polygon([self.at(*p) for p in points], fill=fill), blur)

    def rect(self, x0, y0, x1, y1, fill, r=0.0, blur=0.0):
        a, b = self.at(x0, y1), self.at(x1, y0)
        self.shape(lambda d: d.rounded_rectangle((*a, *b), r * self.k, fill=fill), blur)

    def ball(self, x, y, rx, fill, ry=None, blur=0.0):
        a, b = self.at(x - rx, y + (ry or rx)), self.at(x + rx, y - (ry or rx))
        self.shape(lambda d: d.ellipse((*a, *b), fill=fill), blur)

    def line(self, points, wide, fill):
        self.shape(lambda d: d.line([self.at(*p) for p in points], fill=fill, width=round(wide * self.k), joint="curve"))


def glow(p, x, y, r, colour, much=150):
    for k, a in ((2.6, 0.22), (1.7, 0.4), (1.0, 1.0)):
        p.ball(x, y, r * k, (*colour, round(much * a) if k > 1 else 255), blur=0.0 if k == 1.0 else r * 0.45)


def drift(rng, x0, x1, y, lump, n):
    """The top of some snow, in soft lumps, from left to right."""
    out = []
    for i in range(n * 8 + 1):
        t = i / (n * 8)
        out.append((x0 + (x1 - x0) * t, y + lump * abs(math.sin(math.pi * t * n)) * (0.75 + 0.25 * math.sin(i * 1.7))))
    return out


def spruce(p, x, y, high):
    p.rect(x - 2.5, y - 4, x + 2.5, y + 8, (58, 36, 44))
    for i in range(4):
        w, b, t = high * (0.36 - i * 0.075), y + 4 + high * i * 0.2, y + 4 + high * (i * 0.2 + 0.4)
        p.poly([(x - w, b), (x, t), (x + w, b), (x + w * 0.5, b - 2.5), (x, b), (x - w * 0.5, b - 2.5)], (30, 92, 74) if i % 2 else (24, 78, 68))
        p.poly([(x - w * 0.62, b + (t - b) * 0.38), (x, t + 0.6), (x + w * 0.3, b + (t - b) * 0.7), (x - w * 0.05, b + (t - b) * 0.52), (x - w * 0.28, b + (t - b) * 0.62)], (*SNOW, 235))


def frame(p, x, y, w, h, round_=False):
    """Everything around a pane, which the stylesheet lights."""
    b = 7
    if round_:
        p.ball(x, y, w / 2 + b + 1.5, (20, 12, 40, 110)), p.ball(x, y, w / 2 + b, (246, 238, 228)), p.ball(x, y, w / 2 + 1, INK)
        return
    p.rect(x - w / 2 - b - 1, y - h / 2 - b - 3, x + w / 2 + b + 1, y + h / 2 + b, (20, 12, 40, 110), 5)
    p.rect(x - w / 2 - b, y - h / 2 - b, x + w / 2 + b, y + h / 2 + b, (246, 238, 228), 5)
    p.rect(x - w / 2 - 1, y - h / 2 - 1, x + w / 2 + 1, y + h / 2 + 1, INK, 8)


def draw():
    p, rng = Drawing(), random.Random(24)
    # Stars, and a moon with a halo.
    for _ in range(70):
        x, y, r = rng.uniform(-158, 158), rng.uniform(60, 312), rng.choice((0.5, 0.7, 0.9, 1.2))
        p.ball(x, y, r, (226, 234, 255, rng.randrange(120, 240)))
    p.ball(-122, 238, 30, (255, 240, 200, 46), blur=9), p.ball(-122, 238, 18, (255, 246, 220)), p.ball(-115, 243, 15, (22, 22, 74))
    # Hills far off, then the trees behind the house.
    # They end where the picture does: it stands on a wide screen as well.
    hills = [(x, -262 + (y + 262) * (1 - abs(x / 162) ** 5)) for x, y in drift(rng, -162, 162, -204, 24, 3)]
    p.poly([(-162, -330), *hills, (162, -330)], (72, 84, 160))
    for x, y, h in ((-128, -240, 86), (126, -244, 98), (-112, -262, 62)):
        spruce(p, x, y, h)
    # The chimney, with somebody's boots in it.
    p.rect(56, 176, 86, 250, (122, 66, 78)), p.rect(56, 176, 63, 250, (98, 52, 70))
    for y in range(182, 250, 9):
        p.rect(56, y, 86, y + 1, (84, 44, 62))
    p.rect(52, 246, 90, 254, (140, 78, 86), 2)
    for x, lean in ((65, -3), (78, 4)):
        p.line([(x, 252), (x + lean, 272)], 8.5, (206, 40, 50)), p.line([(x + lean * 0.9 - 5, 272), (x + lean * 0.9 + 5, 272)], 5, SNOW)
        p.line([(x + lean, 276), (x + lean * 1.3, 284)], 8.5, (84, 74, 122)), p.ball(x + lean * 1.3 + 3.4, 285.5, 7, (84, 74, 122), 4), p.line([(x + lean * 1.3 - 3, 289), (x + lean * 1.3 + 9, 289)], 1.6, (52, 44, 84))
    p.poly([(51, 254), *drift(rng, 51, 60, 254, 3.5, 1), *drift(rng, 84, 92, 254, 3.5, 1), (92, 252), (51, 252)], SNOW)
    # The house: red boards, white corners, a gable.
    wall = [(-HALF, FLOOR), (HALF, FLOOR), (HALF, EAVES), (0, TOP - 26), (-HALF, EAVES)]
    p.poly(wall, (148, 46, 58))
    mask = Image.new("L", p.im.size, 0)
    ImageDraw.Draw(mask).polygon([p.at(*q) for q in wall], fill=255)
    boards = Image.new("RGBA", p.im.size)
    d = ImageDraw.Draw(boards)
    for i in range(0, 62):
        x = -HALF + i * 4
        a, b = p.at(x, TOP), p.at(x + 0.7, FLOOR)
        d.rectangle((*a, *b), fill=(98, 28, 48, 170))
    # Darker towards the ground and towards the eaves, where the night gets in.
    fade = Image.new("L", (1, p.im.height))
    for y in range(p.im.height):
        q = HIGH / 2 + MID - y / p.k
        fade.putpixel((0, y), round(70 * max(0, (q - 60) / 200) + 90 * max(0, (-150 - q) / 150)))
    boards.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", p.im.size, (30, 14, 56)).split(), fade.resize(p.im.size))))
    p.im.paste(Image.alpha_composite(p.im, boards), (0, 0), mask)
    for s in (-1, 1):
        x = s * (HALF - 3)
        p.rect(x - 4, FLOOR, x + 4, EAVES + 4, (238, 226, 218))
    for y in (-92, 8, 108):
        p.rect(-HALF, y - 2.5, HALF, y + 2.5, (238, 226, 218)), p.rect(-HALF, y - 4, HALF, y - 2.5, (90, 24, 44, 150))
    # Light on the snow and the boards from every pane, whoever is up.
    for i, (x, y, w, h) in enumerate(PLACES):
        frame(p, x, y, w, h, i == 7)
    for x, y, w, h in PLACES[1:7]:
        # A sill, with snow on it.
        p.rect(x - w / 2 - 11, y - h / 2 - 11, x + w / 2 + 11, y - h / 2 - 6, (246, 238, 228), 2)
        p.poly([(x - w / 2 - 11, y - h / 2 - 6), *drift(rng, x - w / 2 - 11, x + w / 2 + 11, y - h / 2 - 6, 4.5, 3), (x + w / 2 + 11, y - h / 2 - 6)], SNOW)
    # A roof with too much snow on it, that is about to come down.
    for s in (-1, 1):
        slope = lambda t, up: (s * (HALF + 20) * t, TOP + (EAVES - 20 - TOP) * t + up)
        n = 26
        top = [slope(i / n, 13 + 3 * math.sin(i * 0.9)) for i in range(n + 1)]
        low = [slope(1 - i / n, -13 - 5.5 * abs(math.sin(i * 0.95 + 0.4)) ** 1.5) for i in range(n + 1)]
        p.poly([(q[0], q[1] - 7) for q in low] + [(q[0], q[1] - 20) for q in top], (36, 16, 52, 120), blur=2)
        p.poly([(a, b) for a, b in top + low], SHADE)
        p.poly([(a, b) for a, b in top] + [(q[0], q[1] + 7) for q in low], SNOW)
        p.ball(*slope(1.0, 1), 13, SNOW), p.ball(*slope(1.0, -3), 12, (*SHADE, 90))
    p.ball(0, TOP + 6, 15, SNOW, 12)
    # A string of lights under it, with one more string plugged in.
    colours = ((255, 90, 90), (255, 206, 84), (110, 224, 140), (122, 184, 255))
    for s in (-1, 1):
        wire = [(s * (22 + (HALF - 26) * t), TOP - 49 - (TOP - EAVES + 1) * 0.92 * t * (HALF - 26) / (HALF - 2) - 5 * math.sin(math.pi * ((t * 4) % 1))) for t in (i / 64 for i in range(65))]
        p.line(wire, 1.1, (30, 24, 50))
        for i in range(8):
            x, y = wire[4 + i * 8]
            glow(p, x, y - 3, 3.1, colours[(i + (s > 0)) % 4])
    # A wreath, and steps up to the door.
    x, y, w, h = PLACES[0]
    p.rect(x - w / 2 - 16, FLOOR - 4, x + w / 2 + 16, FLOOR + 6, (120, 112, 150), 2)
    for k in range(18):
        a = math.tau * k / 18
        p.ball(x + math.cos(a) * 11, y + h / 2 + 15 + math.sin(a) * 9, 4.4, (42, 124, 84) if k % 2 else (30, 98, 74))
    for k in range(5):
        a = math.tau * k / 5 + 0.5
        p.ball(x + math.cos(a) * 11, y + h / 2 + 15 + math.sin(a) * 9, 1.8, (240, 76, 84))
    p.poly([(x - 9, y + h / 2 + 2), (x, y + h / 2 + 7), (x + 9, y + h / 2 + 2), (x + 8, y + h / 2 + 11), (x, y + h / 2 + 7), (x - 8, y + h / 2 + 11)], (238, 60, 72))
    # The garden: snow, two small trees, and a snowman who has seen it all.
    p.poly([(-162, -340), (-162, -282), *drift(rng, -162, 162, -290, 9, 4), (162, -340)], SHADE)
    p.poly([(-162, -340), (-162, -290), *drift(rng, -162, 162, -298, 10, 5), (162, -340)], SNOW)
    p.poly([(-26, -292), (26, -292), (52, -340), (-52, -340)], (*SHADE, 150), blur=2)
    spruce(p, 92, -290, 56), spruce(p, 128, -298, 78)
    for y, r in ((-277, 21), (-245, 15.5), (-220, 11.5)):
        p.ball(-94, y, r, SHADE), p.ball(-96, y + 1.5, r * 0.93, SNOW)
    p.rect(-108, -211, -82, -208, INK, 1), p.rect(-103, -209, -87, -193, INK, 1.5), p.rect(-103, -207, -87, -203, (206, 40, 50))
    p.ball(-100, -218, 1.5, INK), p.ball(-92, -218, 1.5, INK), p.poly([(-97, -221), (-80, -224), (-96, -225)], (255, 142, 56))
    p.line([(-107, -230), (-96, -234), (-83, -230)], 5, (206, 40, 50)), p.line([(-87, -232), (-84, -246)], 5, (206, 40, 50))
    for y in (-242, -249):
        p.ball(-95, y, 1.5, INK)
    p.line([(-80, -243), (-62, -232), (-57, -225)], 1.6, (74, 46, 52)), p.line([(-62, -232), (-55, -233)], 1.4, (74, 46, 52))
    p.line([(-109, -243), (-126, -250)], 1.6, (74, 46, 52))
    out = p.im.resize((round(WIDE * SCALE), round(HIGH * SCALE)), Image.LANCZOS)
    return out


if __name__ == "__main__":
    picture = draw()
    # Few enough colours to be small, and soft enough edges to be smooth.
    picture.quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(OUT / "calendar.png", optimize=True)
    print("calendar", picture.size, (OUT / "calendar.png").stat().st_size)
