"""Takes the picture that goes with a link to the game, and draws its icon for
the home screen of a phone: python3 tools/cover.py path/to/sindri"""
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter

from faces import INK, photograph

ROOT = pathlib.Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
# The first evening, seen from as near as in the morning, and somebody on the
# rug who looks this way while Dad snores.
STEPS = """wait:0.4 key:Enter wait:0.5 key:Enter wait:0.5 key:Enter wait:0.6
set:Night.z=2.55 set:Night.x=13.15 wait:0.1 set:Shot.view=5 set:Shot.x=13.7 set:Shot.z=4 set:Shot.close=0.6
wait:3.45 hold:ArrowDown wait:0.3"""


def cover(sindri, folder):
    shutil.copytree(ROOT / "assets", folder / "assets")
    shutil.copy(ROOT / "sindri.toml", folder)
    # Without anything to press.
    style = folder / "assets" / "ui" / "game.weave"
    style.write_text(style.read_text() + "\n.screen { x: 400vw; }\n")
    out = folder / "cover.png"
    subprocess.run([sindri, "render", "capture", str(folder), "--size", "2400x1260", "--steps", " ".join(STEPS.split()), "--out", str(out)], check=True, capture_output=True)
    picture = Image.open(out).convert("RGBA").resize((1200, 630), Image.LANCZOS)
    logo = Image.open(ROOT / "assets" / "textures" / "logo.png").convert("RGBA")
    logo = logo.resize((560, round(560 * logo.height / logo.width)), Image.LANCZOS)
    picture.alpha_composite(logo, (picture.width - logo.width - 14, 238))
    return picture.convert("RGB")


def icon(sindri, folder, size=512):
    """Dad, up to the edges: whichever shape a phone cuts out of it."""
    big = size * 2
    out = Image.new("RGBA", (big, big))
    d = ImageDraw.Draw(out)
    top, low = (30, 34, 104), (92, 112, 220)
    for y in range(big):
        d.line((0, y, big, y), fill=tuple(round(a + (b - a) * y / big) for a, b in zip(top, low)))
    snow = random.Random(17)
    for _ in range(46):
        x, y, r = snow.random() * big, snow.random() * big, big * (0.004 + snow.random() * 0.008)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(214, 224, 255))
    head = photograph(sindri, "icon", ["dad-head-sleep"], (0, 0, 0), folder)
    scale = big * 0.66 / max(head.size)
    head = head.resize((round(head.width * scale), round(head.height * scale)), Image.LANCZOS)
    at = ((big - head.width) // 2, round(big * 0.52 - head.height / 2))
    rim = Image.new("L", (big, big))
    rim.paste(head.getchannel("A"), at)
    rim = rim.filter(ImageFilter.MaxFilter(big // 70 * 2 - 1)).filter(ImageFilter.GaussianBlur(2))
    out.paste(Image.new("RGBA", (big, big), INK), (0, 0), rim)
    out.alpha_composite(head, at)
    return out.convert("RGB").resize((size, size), Image.LANCZOS)


def main():
    WEB.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        cover(sys.argv[1], pathlib.Path(folder) / "cover").save(WEB / "cover.jpg", quality=88, optimize=True)
        dad = icon(sys.argv[1], pathlib.Path(folder) / "icon")
    for size in (512, 192):
        dad.resize((size, size), Image.LANCZOS).save(WEB / f"icon-{size}.png", optimize=True)
    print(*sorted(f"{p.name} {p.stat().st_size // 1024} KB" for p in WEB.iterdir()), sep="\n")


if __name__ == "__main__":
    main()
