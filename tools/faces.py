"""Photographs everybody's face with the engine and cuts them out as the small
round portraits the screens use: python3 tools/faces.py path/to/sindri"""
import json
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from scene import entity, light, model

ROOT = pathlib.Path(__file__).resolve().parents[1]
INK = (22, 18, 58, 255)
KEY = (0, 255, 0)
# Portrait: model, disc colour, how far round and up the camera stands, how far away, how high it looks.
FACES = {
    "agnes": ("agnes-head", "#ff9cc0"), "amund": ("amund-head", "#7db7ff"), "alma": ("alma-head", "#ffd766"),
    "mom": ("mom-head-wary", "#ffb347"), "dad": ("dad-head-oh", "#ff6b5e"), "dad-asleep": ("dad-head-sleep", "#7c8cf0"), "dad-awake": ("dad-head-wary", "#ffb347"),
}


def photograph(sindri, name, folder):
    """One head on plain green."""
    assets = folder / "assets"
    (assets / "models").mkdir(parents=True, exist_ok=True)
    (assets / "models" / f"{name}.glb").write_bytes((ROOT / "assets" / "models" / f"{name}.glb").read_bytes())
    scene = {"format_version": 10, "metadata": {"name": "face"}, "entities": [
        {"id": "environment", "name": "environment", "components": {"sindri.environment": {
            "background": [0, 1, 0, 1], "ambient_color": [0.8, 0.85, 1], "ambient_intensity": 0.75, "shadows": {"enabled": False}}}},
        entity("sun", light("directional", [1, 0.95, 0.9], 1.5), (0, 5, 0), (-32, 62, 0)),
        entity("camera", {"sindri.camera": {"projection": "perspective", "vertical_fov_degrees": 24, "near": 0.1, "far": 30}}, (4.0, 0.42, 0.9), (-3, 77, 0)),
        entity("head", model(name))]}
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
    d.ellipse((0, 0, big - 1, big - 1), fill=INK), d.ellipse((24, 24, big - 25, big - 25), fill=disc)
    scale = big * 0.86 / max(head.size)
    head = head.resize((round(head.width * scale), round(head.height * scale)), Image.LANCZOS)
    at = ((big - head.width) // 2, round(big * 0.52 - head.height / 2))
    rim = Image.new("L", (big, big))
    rim.paste(head.getchannel("A"), at)
    rim = rim.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(2))
    out.paste(Image.new("RGBA", (big, big), INK), (0, 0), rim)
    out.alpha_composite(head, at)
    return out.resize((size, size), Image.LANCZOS)


def main():
    sindri = sys.argv[1]
    with tempfile.TemporaryDirectory() as folder:
        for name, (head, disc) in FACES.items():
            picture = portrait(photograph(sindri, head, pathlib.Path(folder) / head), disc)
            picture.save(ROOT / "assets" / "textures" / f"face-{name}.png")
            print(name, picture.size)


if __name__ == "__main__":
    main()
