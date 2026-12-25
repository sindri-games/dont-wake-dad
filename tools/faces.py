"""Photographs everybody's face with the engine and cuts them out as the small
round portraits the screens and the calendar's doors use:
python3 tools/faces.py path/to/sindri [only these]"""
import json
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import rooms
from scene import entity, light, model

ROOT = pathlib.Path(__file__).resolve().parents[1]
INK = (22, 18, 58, 255)
KEY = (0, 255, 0)
# Portrait: its models, the colour of its disc, and how they are turned, who
# face right if they are not.
FACES = {
    "face-agnes": (["agnes-head", "agnes-knot"], "#ff9cc0"), "face-amund": (["amund-head"], "#7db7ff"), "face-alma": (["alma-head"], "#ffd766"),
    "face-mom": (["mom-head-wary"], "#ffb347"), "face-dad": (["dad-head-oh"], "#ff6b5e"),
    "face-santa": (["santa-head-wary"], "#5fb86a"), "face-dad-asleep": (["dad-head-sleep"], "#7c8cf0"), "face-dad-awake": (["dad-head-wary"], "#ffb347"),
    # The best argument there is, and the one after that; rather larger.
    "plea-please": (["agnes-head-please", "agnes-knot"], "#ff9cc0"), "plea-sly": (["agnes-head-sly", "agnes-knot"], "#ffd766"),
    # What is behind each door.
    "night-17": (["dad-head-sleep"], "#7c8cf0"), "night-18": (["mom-head-wary"], "#ffb347"), "night-19": (["duck"], "#6fc3ff"),
    "night-20": (["dustin", "dustin-hat"], "#5b6fd6", (0, 0, -26)), "night-21": (["nan-head"], "#d9b3ff"), "night-22": (["rabbit-on"], "#4d9a6e", (0, 90, 0)),
    "night-24": (["santa-head-happy"], "#5fb86a"),
    # Which way to go on the first evening: there, and back.
    "mark-tree": (["tree"], "#8fd0ff", (0, 90, 0)), "mark-bed": (["bed"], "#b9a4ff", (0, 90, -46)),
}


def photograph(sindri, name, models, turn, folder):
    """Something on plain green."""
    assets = folder / "assets"
    (assets / "models").mkdir(parents=True, exist_ok=True)
    signposts = rooms.signposts()
    for m in models:
        if m in signposts:
            signposts[m].write(assets / "models" / f"{m}.glb", rooms.PAINT, m, None)
        else:
            (assets / "models" / f"{m}.glb").write_bytes((ROOT / "assets" / "models" / f"{m}.glb").read_bytes())
    scene = {"format_version": 10, "metadata": {"name": "face"}, "entities": [
        {"id": "environment", "name": "environment", "components": {"sindri.environment": {
            "background": [0, 1, 0, 1], "ambient_color": [0.8, 0.85, 1], "ambient_intensity": 0.75, "shadows": {"enabled": False}}}},
        entity("sun", light("directional", [1, 0.95, 0.9], 1.5), (0, 5, 0), (-32, 62, 0)),
        entity("camera", {"sindri.camera": {"projection": "perspective", "vertical_fov_degrees": 24, "near": 0.1, "far": 30}}, (4.0, 0.42, 0.9), (-3, 77, 0)),
        *(entity(m, model(m), turn=turn) for m in models)]}
    (assets / "face.scene").write_text(json.dumps(scene))
    (folder / "sindri.toml").write_text('format_version = 1\n\n[project]\nname = "face"\nmain_scene = "assets/face.scene"\n')
    out = folder / f"{name}.png"
    subprocess.run([sindri, "render", "capture", str(folder), "--size", "1024x1024", "--out", str(out)], check=True, capture_output=True)
    im = Image.open(out).convert("RGB")
    away = ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((2, 2)))).convert("L").point(lambda v: 255 if v > 3 else 0)
    im = im.convert("RGBA")
    im.putalpha(away.filter(ImageFilter.MinFilter(3)))
    return im.crop(away.getbbox())


def portrait(head, disc, size=160):
    big = size * 4
    out = Image.new("RGBA", (big, big))
    d = ImageDraw.Draw(out)
    edge = round(big * 0.0375)
    d.ellipse((0, 0, big - 1, big - 1), fill=INK), d.ellipse((edge, edge, big - edge - 1, big - edge - 1), fill=disc)
    scale = big * 0.86 / max(head.size)
    head = head.resize((round(head.width * scale), round(head.height * scale)), Image.LANCZOS)
    at = ((big - head.width) // 2, round(big * 0.52 - head.height / 2))
    rim = Image.new("L", (big, big))
    rim.paste(head.getchannel("A"), at)
    rim = rim.filter(ImageFilter.MaxFilter(big // 80 * 2 - 1)).filter(ImageFilter.GaussianBlur(2))
    out.paste(Image.new("RGBA", (big, big), INK), (0, 0), rim)
    out.alpha_composite(head, at)
    return out.resize((size, size), Image.LANCZOS)


def eyes(size=160):
    """Somebody, in the dark."""
    big = size * 4
    out = Image.new("RGBA", (big, big))
    d = ImageDraw.Draw(out)
    d.ellipse((0, 0, big - 1, big - 1), fill=INK), d.ellipse((24, 24, big - 25, big - 25), fill="#1d2456")
    for x, w in ((0.35, 0.115), (0.66, 0.125)):
        cx, cy, r = x * big, 0.5 * big, w * big
        d.ellipse((cx - r, cy - r * 1.2, cx + r, cy + r * 1.2), fill="#fffaf0")
        d.ellipse((cx - r * 0.2, cy - r * 0.5, cx + r * 0.75, cy + r * 0.62), fill=INK), d.ellipse((cx + r * 0.3, cy - r * 0.4, cx + r * 0.6, cy - r * 0.1), fill="#ffffff")
    return out.resize((size, size), Image.LANCZOS)


def main():
    sindri, only = sys.argv[1], sys.argv[2:]
    with tempfile.TemporaryDirectory() as folder:
        for name, (models, disc, *turn) in FACES.items():
            if only and name not in only:
                continue
            picture = portrait(photograph(sindri, name, models, (turn or [(0, 0, 0)])[0], pathlib.Path(folder) / name), disc, 320 if name.startswith("plea") else 160)
            picture.save(ROOT / "assets" / "textures" / f"{name}.png")
            print(name, picture.size)
    eyes().save(ROOT / "assets" / "textures" / "night-23.png")


if __name__ == "__main__":
    main()
