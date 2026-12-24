"""Draws the title lettering and the few pictures the screens need: python3 tools/ui_art.py"""
import math
import pathlib

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "textures"
FONT = str(ROOT / "assets" / "fonts" / "LilitaOne-Regular.ttf")
INK = (22, 18, 58)


def lettering(words, size, top, bottom, sway=0.0):
    """Bouncing letters: a gradient face in a thick dark rim."""
    font = ImageFont.truetype(FONT, size)
    pad = size // 2
    w = int(sum(font.getlength(c) for c in words)) + pad * 2
    h = size + pad * 2
    mask = Image.new("L", (w, h), 0)
    x = pad
    for i, c in enumerate(words):
        glyph = Image.new("L", (size * 2, size * 2), 0)
        ImageDraw.Draw(glyph).text((size * 0.5, size * 0.35), c, font=font, fill=255)
        glyph = glyph.rotate(math.sin(i * 2.1) * 5 * sway, Image.BICUBIC, center=(size * 0.8, size))
        mask.paste(255, (int(x - size * 0.5), int(pad - size * 0.42 + math.sin(i * 1.7) * size * 0.05 * sway)), glyph)
        x += font.getlength(c)
    def grow(by):
        return mask.filter(ImageFilter.GaussianBlur(by / 1.55)).point(lambda v: max(0, min(255, (v - 14) * 30)))
    out = Image.new("RGBA", (w, h))
    dark = grow(size * 0.17)
    out.paste((*INK, 255), (0, 0), ImageChops.lighter(dark, ImageChops.offset(dark, 0, int(size * 0.07))))
    face = Image.new("RGBA", (1, h))
    for y in range(h):
        t = max(0, min(1, (y - pad) / size))
        face.putpixel((0, y), tuple(round(top[k] + (bottom[k] - top[k]) * t) for k in range(3)) + (255,))
    out.paste(face.resize((w, h)), (0, 0), mask)
    return out


def logo():
    a = lettering("DON'T WAKE", 170, (214, 226, 255), (132, 158, 255), 1)
    b = lettering("DAD", 400, (255, 232, 130), (255, 140, 60), 0.8)
    out = Image.new("RGBA", (max(a.width, b.width + 230), a.height + b.height - 250))
    out.alpha_composite(b, ((out.width - b.width) // 2 - 50, a.height - 250))
    out.alpha_composite(a, ((out.width - a.width) // 2, 0))
    x = (out.width + b.width) // 2 - 190
    for i, s in enumerate((90, 70, 52)):
        z = lettering("Z", s, (255, 255, 255), (170, 190, 255), 1)
        out.alpha_composite(z, (min(out.width - z.width, x + i * 58), a.height - 40 - i * 62 + 50))
    out = out.crop(out.getbbox())
    out.resize((900, round(out.height * 900 / out.width)), Image.LANCZOS).save(OUT / "logo.png")
    print("logo", 900, round(out.height * 900 / out.width))


def star(name, fill, rim):
    s = 384
    im = Image.new("RGBA", (s, s))
    d = ImageDraw.Draw(im)
    for r, c in ((178, rim), (142, fill)):
        d.polygon([(s / 2 + math.sin(i * math.pi / 5) * r * (1 if i % 2 == 0 else 0.54), s / 2 + 10 - math.cos(i * math.pi / 5) * r * (1 if i % 2 == 0 else 0.54)) for i in range(10)], fill=c)
    im.resize((128, 128), Image.LANCZOS).save(OUT / f"{name}.png")


def gift(name, box, ribbon, rim):
    s = 384
    im = Image.new("RGBA", (s, s))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((36, 96, 348, 356), 40, fill=rim)
    d.ellipse((78, 18, 200, 128), fill=rim), d.ellipse((184, 18, 306, 128), fill=rim)
    d.ellipse((104, 44, 184, 110), fill=ribbon), d.ellipse((200, 44, 280, 110), fill=ribbon)
    d.rounded_rectangle((60, 120, 324, 332), 22, fill=box)
    d.rectangle((168, 120, 216, 332), fill=ribbon), d.rectangle((60, 196, 324, 236), fill=ribbon)
    im.resize((96, 96), Image.LANCZOS).save(OUT / f"{name}.png")


def shade(name, up):
    im = Image.new("RGBA", (4, 256))
    for y in range(256):
        t = y / 255 if up else 1 - y / 255
        for x in range(4):
            im.putpixel((x, y), (*INK, round(225 * t ** 1.5)))
    im.save(OUT / f"{name}.png")


if __name__ == "__main__":
    logo()
    star("star-on", (255, 214, 74, 255), (*INK, 255)), star("star-off", (74, 78, 140, 255), (*INK, 255))
    gift("gift-on", (255, 96, 110, 255), (255, 224, 110, 255), (*INK, 255)), gift("gift-off", (70, 76, 138, 255), (98, 106, 176, 255), (*INK, 190))
    shade("shade-up", True), shade("shade-down", False)
    Image.new("RGBA", (8, 8), (255, 255, 255, 255)).save(OUT / "white.png")
