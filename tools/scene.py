"""Lays out the house, the lights, the family and the screens, and writes what
the scripts know about them: python3 tools/scene.py"""
import json
import math
import pathlib
import re

from PIL import Image

import house
import poses
from poses import pose

ROOT = pathlib.Path(__file__).resolve().parents[1]


def quat(degrees):
    """X, then Y, then Z, in degrees."""
    x, y, z = (math.radians(d) / 2 for d in degrees)
    def mul(a, b):
        ax, ay, az, aw = a
        bx, by, bz, bw = b
        return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
    return mul((0, 0, math.sin(z), math.cos(z)), mul((0, math.sin(y), 0, math.cos(y)), (math.sin(x), 0, 0, math.cos(x))))


def entity(id, components, at=(0, 0, 0), turn=(0, 0, 0), scale=1.0, parent=None, off=False):
    e = {"id": id, "name": id}
    if parent:
        e["parent"] = parent
    e["transform_3d"] = {"position": [round(v, 5) for v in at], "rotation": [round(v, 6) for v in quat(turn)], "scale": [scale] * 3}
    e["components"] = components
    if off:
        e["disabled"] = True
    return e


def script(name, source, **properties):
    payload = {"script": name, "source": f"scripts/{source}.decay"}
    if properties:
        payload["properties"] = properties
    return {"sindri.script": payload}


def model(name):
    return {"sindri.model": {"asset": f"models/{name}.glb", "layer": 0}}


def light(kind, color, intensity, reach=None, inner=None, outer=None):
    l = {"kind": kind, "color": color, "intensity": intensity}
    if reach:
        l["range"] = reach
    if outer:
        l |= {"inner_angle": math.radians(inner), "outer_angle": math.radians(outer)}
    return {"sindri.light": l}


# Where each joint sits in the part above it: Family Fighter's.
JOINTS = {
    "agnes": {"hip": 0.375, "body": 0.06, "neck": 0.37, "shoulder": (0.0, 0.32, 0.185), "elbow": -0.15, "leg": (0.0, -0.045, 0.1), "knee": -0.12},
    "amund": {"hip": 0.47, "body": 0.06, "neck": 0.435, "shoulder": (0.0, 0.375, 0.2), "elbow": -0.17, "leg": (0.0, -0.05, 0.105), "knee": -0.16},
    "alma": {"hip": 0.57, "body": 0.06, "neck": 0.47, "shoulder": (0.0, 0.41, 0.19), "elbow": -0.19, "leg": (0.0, -0.05, 0.1), "knee": -0.2},
    "mom": {"hip": 0.84, "body": 0.16, "neck": 0.76, "shoulder": (0.0, 0.53, 0.37), "elbow": -0.29, "leg": (0.0, -0.08, 0.17), "knee": -0.34},
    "dad": {"hip": 0.93, "body": 0.1, "neck": 0.8, "shoulder": (0.0, 0.6, 0.4), "elbow": -0.3, "leg": (0.0, -0.08, 0.15), "knee": -0.36},
}


def person(who, at):
    j, p, e = JOINTS[who], pose("Stand"), []
    add = lambda *a, **k: e.append(entity(*a, **k))
    add(who, script("Person", "person", who=who, hip=j["hip"]), at, (0, -90, 0))
    add(f"{who}-hips", model(f"{who}-hips"), (0, j["hip"], 0), parent=who)
    add(f"{who}-body", model(f"{who}-body"), (0, j["body"], 0), parent=f"{who}-hips")
    for m in ("", "-hurt", "-sleep"):
        add(f"{who}-head{m}", model(f"{who}-head{m}"), (0, j["neck"], 0), parent=f"{who}-body", off=bool(m))
    for side, s in (("l", -1), ("r", 1)):
        x, y, z = j["shoulder"]
        add(f"{who}-arm-{side}", model(f"{who}-arm"), (x, y, z * s), parent=f"{who}-body")
        add(f"{who}-hand-{side}", model(f"{who}-hand"), (0, j["elbow"], 0), parent=f"{who}-arm-{side}")
        x, y, z = j["leg"]
        add(f"{who}-thigh-{side}", model(f"{who}-thigh"), (x, y, z * s), parent=f"{who}-hips")
        add(f"{who}-foot-{side}", model(f"{who}-foot"), (0, j["knee"], 0), parent=f"{who}-thigh-{side}")
    return e


def lights():
    e = [entity("environment", {"sindri.environment": {
        "background": [0.012, 0.012, 0.045, 1.0], "ambient_color": [0.6, 0.66, 1.0], "ambient_intensity": 0.36,
        "ambient_occlusion": {"enabled": True, "strength": 0.6},
        "shadows": {"enabled": True, "distance": 40.0, "map_size": 2048, "bias": 0.0015},
        "post_process": {"exposure": 0.15, "contrast": 1.06, "saturation": 1.0, "tone_mapping": "aces", "vignette": 0.34},
        "bloom": {"enabled": True, "threshold": 0.9, "knee": 0.25, "intensity": 0.55, "passes": 4}}})]
    e[0].pop("transform_3d")
    e.append(entity("moonlight", light("directional", [0.5, 0.62, 1.0], 0.62), (0, 10, 0), (-52, 148, 0)))
    e.append(entity("tree-light", light("point", [1.0, 0.62, 0.3], 5.5, 4.6), (13.2, 1.5, 2.7)))
    e.append(entity("fire-light", light("point", [1.0, 0.45, 0.15], 5.0, 4.8), (14.1, 0.8, 5.4)))
    e.append(entity("lamp-light", light("point", [1.0, 0.72, 0.38], 3.6, 2.7), (5.6, 1.3, 5.25)))
    e.append(entity("fridge-light", light("point", [0.75, 0.9, 1.0], 3.4, 2.4), (5.9, 1.1, 1.45)))
    e.append(entity("night-light", light("point", [1.0, 0.6, 0.75], 2.6, 4.4), (2.5, 1.6, 2.9)))
    return e


def scene():
    from ui import screens
    e = lights()
    e.append(entity("world-camera", {"sindri.camera": {"projection": "perspective", "vertical_fov_degrees": 30, "near": 0.3, "far": 80},
                                     **script("CameraRig", "camera")}, (2.5, 4, 8), (-34, 0, 0)))
    e.append(entity("house", model("house")))
    for i in range(3):
        b = house.LOW[f"bed-{i}"]
        e.append(entity(f"quilt-{i}", model(f"quilt-{i}"), ((b[0] + b[2]) / 2, 0.4, 1.38)))
    for i, (x, z, y) in enumerate(house.TREATS):
        e.append(entity(f"treat-{i}", model(f"present-{i}" if i < 6 else "cookie"), (x, y, z), (0, i * 34, 0)))
    for i, (x, z) in enumerate(house.TOYS):
        e.append(entity(f"toy-{i}", model("duck"), (x, 0.01, z), (0, i * 71, 0)))
    for i, who in enumerate(("agnes", "amund", "alma")):
        e += person(who, (1.35 + i * 1.15, 0, 2.75))
    for who, x, z in (("mom", 9.0, 2.3), ("dad", 11.85, 4.9)):
        e += person(who, (x, 0, z))
        e.append(entity(f"{who}-mind", script("Grownup", "grownup", dad=who == "dad")))
        e.append(entity(f"{who}-torch", light("spot", [1.0, 0.9, 0.62], 80.0, 7.0, 25, 31), (0.85, 1.15, 0.3), (-20, -90, 0), parent=who, off=who == "dad"))
        e.append(entity(f"{who}-flashlight", model("flashlight"), (0.42, 1.12, 0.32), (0, 0, -14), parent=who, off=who == "dad"))
        for sign in ("ask", "alarm"):
            e.append(entity(f"{who}-{sign}", model(sign), (x, 2.1, z), (-48, 0, 0), 0.26, off=True))
    e.append(entity("dog", script("Dog", "dog"), (8.85, 0.17, 5.05)))
    e.append(entity("dog-body", model("dog-body"), parent="dog"))
    e.append(entity("dog-head", model("dog-head"), (0.3, 0.12, 0), parent="dog"))
    e.append(entity("dog-tail", model("dog-tail"), (-0.28, 0.08, 0), parent="dog"))
    for i, (x, z) in enumerate(((0.2, 0.08), (0.2, -0.08), (-0.2, 0.08), (-0.2, -0.08))):
        e.append(entity(f"dog-leg-{i}", model("dog-leg"), (x, -0.1, z), parent="dog", off=True))
    for name in ("ring", "ring-loud", "ring-heard"):
        for i in range(8):
            e.append(entity(f"{name}-{i}", model(name), (0, 0.08, 0), off=True))
    for i in range(3):
        e.append(entity(f"zed-{i}", model("zed"), (12, 1.6, 4.9), off=True))
    e.append(entity("goal", model("goal"), (2.5, 0.05, 2.75), off=True))
    for id, name, source in (("sneak", "Sneak", "sneak"), ("effects", "Effects", "effects"), ("director", "Director", "director"), ("stick", "StickArt", "stick")):
        e.append(entity(id, script(name, source)))
    e += screens()
    return {"format_version": 10, "metadata": {"name": "Don't Wake Dad"}, "entities": e}


def main():
    assets = ROOT / "assets"
    house.check()
    for name, mesh in house.models().items():
        mesh.write(assets / "models" / f"{name}.glb", house.PAINT, name)
    (assets / "house.scene").write_text(json.dumps(scene(), indent=1) + "\n")
    (assets / "scripts" / "house.decay").write_text(house.decay())
    (assets / "scripts" / "poses.decay").write_text(poses.decay())
    w, h = Image.open(assets / "textures" / "logo.png").size
    sheet = (ROOT / "tools" / "game.weave").read_text().replace("LOGOVvw", f"{92 * h / w:.4g}vw").replace("LOGOq", f"{330 * h / w:.4g}q")
    head, rules = sheet.split("*/\n", 1)
    rules = re.sub(r"(-?[\d.]+)q\b", lambda m: f"{float(m[1]) / 7.2:.5g}vh", rules)
    (assets / "ui" / "game.weave").write_text("/* Written by tools/scene.py from tools/game.weave; change it there. */\n" + rules)
    sounds = sorted(p.name for p in (assets / "audio").iterdir())
    include = ["ui/game.weave", *(f"audio/{n}" for n in sounds)]
    (ROOT / "sindri.toml").write_text('format_version = 1\n\n[project]\nname = "Don\'t Wake Dad"\nmain_scene = "assets/house.scene"\n\n'
                                      "[assets]\ninclude = [\n" + "".join(f'    "{n}",\n' for n in include) + "]\n")


if __name__ == "__main__":
    main()
