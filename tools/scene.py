"""Lays out the house, the lights, the family and the screens, and writes what
the scripts know about them: python3 tools/scene.py"""
import json
import math
import pathlib
import re

from PIL import Image

import decals
import family
import hats
import house
import nights
import poses
import rooms
import ui
import yard
import yule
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


def decal(id, shader, wide, params, at=(0, 0, 0), off=True, layer=0):
    """Something painted flat on the floor."""
    return entity(id, {"sindri.sprite": {"texture": "textures/white.png", "shader": f"shaders/{shader}.wgsl", "shader_params": params,
                                         "size": [wide, wide], "layer": layer, "unlit": True}}, at, (-90, 0, 0), off=off)


def upright(id, shader, size, params, at, layer=0):
    """Something painted on the air, facing the camera."""
    return entity(id, {"sindri.sprite": {"texture": "textures/white.png", "shader": f"shaders/{shader}.wgsl", "shader_params": params, "size": list(size), "layer": layer, "unlit": True}}, at)


# Where each joint sits in the part above it: Family Fighter's.
JOINTS = {
    "agnes": {"hip": 0.375, "body": 0.06, "neck": 0.37, "shoulder": (0.0, 0.32, 0.185), "elbow": -0.15, "leg": (0.0, -0.045, 0.1), "knee": -0.12},
    "amund": {"hip": 0.47, "body": 0.06, "neck": 0.435, "shoulder": (0.0, 0.375, 0.2), "elbow": -0.17, "leg": (0.0, -0.05, 0.105), "knee": -0.16},
    "alma": {"hip": 0.57, "body": 0.06, "neck": 0.47, "shoulder": (0.0, 0.41, 0.19), "elbow": -0.19, "leg": (0.0, -0.05, 0.1), "knee": -0.2},
    "mom": {"hip": 0.84, "body": 0.16, "neck": 0.76, "shoulder": (0.0, 0.53, 0.37), "elbow": -0.29, "leg": (0.0, -0.08, 0.17), "knee": -0.34},
    "nan": {"hip": 0.72, "body": 0.14, "neck": 0.66, "shoulder": (0.0, 0.45, 0.33), "elbow": -0.25, "leg": (0.0, -0.08, 0.165), "knee": -0.3},
    "santa": {"hip": 0.86, "body": 0.14, "neck": 0.8, "shoulder": (0.0, 0.6, 0.44), "elbow": -0.28, "leg": (0.0, -0.08, 0.18), "knee": -0.33},
    "dad": {"hip": 0.93, "body": 0.1, "neck": 0.8, "shoulder": (0.0, 0.6, 0.4), "elbow": -0.3, "leg": (0.0, -0.08, 0.15), "knee": -0.36},
}


# How near the nearest thing to be seen may be, for each of the camera's lenses:
# as in camera.decay.
LENSES = (2.4, 4.8, 8.0, 13.0)


KIDS = ("agnes", "amund", "alma")


def person(who, at, off=False):
    j, p, e = JOINTS[who], pose("Stand"), []
    add = lambda *a, **k: e.append(entity(*a, **k))
    add(who, script("Person", "person", who=who, hip=j["hip"]), at, (0, -90, 0), off=off)
    # Joints first and what they carry beside it, so that a body under a quilt
    # need not be drawn while its head is.
    add(f"{who}-hips", {}, (0, j["hip"], 0), parent=who)
    add(f"{who}-body", {}, (0, j["body"], 0), parent=f"{who}-hips")
    for part in ("hips", "body"):
        add(f"{who}-{part}-shape", model(f"{who}-{part}"), parent=f"{who}-{part}")
    for m in family.moods(who):
        add(f"{who}-head{m}", model(f"{who}-head{m}"), (0, j["neck"], 0), parent=f"{who}-body", off=bool(m))
    if who in KIDS:
        # It turns as the head does, whichever of them that is.
        add(f"{who}-top", {}, (0, j["neck"], 0), parent=f"{who}-body")
        for i in range(len(hats.HATS)):
            add(f"{who}-hat-{i + 1}", model(f"hat-{i + 1}"), parent=f"{who}-top", off=True)
        if who == "agnes":
            add("agnes-knot", model("agnes-knot"), parent="agnes-top")
    for side, s in (("l", -1), ("r", 1)):
        x, y, z = j["shoulder"]
        add(f"{who}-arm-{side}", model(f"{who}-arm"), (x, y, z * s), parent=f"{who}-body")
        add(f"{who}-hand-{side}", model(f"{who}-hand"), (0, j["elbow"], 0), parent=f"{who}-arm-{side}")
        x, y, z = j["leg"]
        add(f"{who}-thigh-{side}", model(f"{who}-thigh"), (x, y, z * s), parent=f"{who}-hips")
        add(f"{who}-foot-{side}", model(f"{who}-foot"), (0, j["knee"], 0), parent=f"{who}-thigh-{side}")
    return e


def extras(who):
    """What somebody has with them, upright in a hand held as in the pose: Santa
    a lantern, besides a sack, Agnes a glass of water, once it has been granted,
    and Amund a duck."""
    up = lambda p, side: (0, 0, p["hips"] + p["body"] - p[f"a{side}"] - p[f"a{side}e"])
    if who == "santa":
        return [entity("santa-pack", model("santa-sack"), parent="santa-body"), entity("santa-flashlight", model("santa-lantern"), (0.0, -0.47, 0), up(pose("Creep"), "r"), parent="santa-hand-r")]
    if who == "agnes":
        return [entity("agnes-glass", model("glass"), (0.045, -0.235, 0), up(pose("Sneak"), "r"), parent="agnes-hand-r", off=True)]
    if who == "amund":
        return [entity("amund-duck", model("duck"), (0.03, -0.27, 0), up(pose("Sneak"), "l"), 0.72, parent="amund-hand-l", off=True)]
    return []


def lights():
    e = [entity("environment", {"sindri.environment": {
        "background": [0.012, 0.012, 0.045, 1.0], "ambient_color": [0.6, 0.66, 1.0], "ambient_intensity": 0.36,
        "ambient_occlusion": {"enabled": True, "strength": 0.6},
        "shadows": {"enabled": True, "distance": 11.0, "map_size": 1024, "bias": 0.0015},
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
    e = lights()
    # The moon's shadows are worked out around a point twice as far away as the
    # near plane, so the rig swaps lenses to keep that point in the room.
    e.append(entity("camera-rig", script("CameraRig", "camera"), (2.5, 4, 8), (-34, 0, 0)))
    for i, near in enumerate(LENSES):
        e.append(entity(f"lens-{i}", {"sindri.camera": {"projection": "perspective", "vertical_fov_degrees": 30, "near": near, "far": 80}}, parent="camera-rig", off=i > 0))
    e += [entity(f"room-{name}", model(f"room-{name}")) for name in house.ROOMS] + [entity(name, model(name)) for name in ("yard", "caps", "carrot")] + [entity("yard-day", model("yard-day"), off=True)]
    e += [upright("snowfall", "snowfall", (34, 9), [0.866, 1, 0, 0], (7.5, 4.3, -0.55)), upright("panes", "panes", (13.4, 1.0), [1, 0, 0, 0], (8.35, 1.6, 0.152))]
    for i in range(3):
        b = house.LOW[f"bed-{i}"]
        e.append(entity(f"quilt-{i}", model(f"quilt-{i}"), ((b[0] + b[2]) / 2, 0.4, 1.38)))
    # What shines, apart from what it hangs on, so that it can go out.
    e += [entity(name, model(name)) for name in ("lit-lamp", "lit-fridge", "lit-star", "lit-tree-0", "lit-tree-1")]
    e += [entity(name, model(name), off=True) for name in ("strings", "lit-strings-0", "lit-strings-1")]
    e += [entity(f"spark-{i}", model("spark"), off=True) for i in range(4)]
    # Laid out by sneak.decay, for the night in question.
    for i in range(nights.SLOTS):
        e.append(entity(f"treat-{i}", model(f"present-{i}" if i != nights.COOKIE else "cookie"), (0, 0, 0), (0, i * 34, 0), off=True))
    # The last one is Amund's own.
    for i in range(nights.DUCKS + 1):
        e.append(entity(f"duck-{i}", model("duck"), (0, 0, 0), (0, i * 71, 0), off=True))
    e.append(decal("target", "spot", 2.6, [0.3, 1, 1, 1], layer=3))
    # New hats, for the foot of a bed.
    e += [entity(f"prize-{i + 1}", model(f"hat-{i + 1}"), off=True) for i in range(len(hats.HATS))]
    for i, who in enumerate(("agnes", "amund", "alma")):
        e += person(who, (1.35 + i * 1.15, 0, 2.75)) + extras(who)
    for who, x, z in (("mom", 9.0, 2.3), ("dad", 11.85, 4.9)):
        e += person(who, (x, 0, z))
        e.append(entity(f"{who}-mind", script("Grownup", "grownup", who=1 + ("mom", "dad").index(who))))
        e.append(entity(f"{who}-torch", light("spot", [1.0, 0.8, 0.45], 42.0, 7.0, 25, 31), (0.85, 1.15, 0.3), (-20, -90, 0), parent=who, off=who == "dad"))
        e.append(entity(f"{who}-flashlight", model("flashlight"), (0.42, 1.12, 0.32), (0, 0, -14), parent=who, off=who == "dad"))
        e.append(entity(f"{who}-eyes", model("eyes"), (0.3, JOINTS[who]["neck"] + 0.3, 0), parent=f"{who}-body", off=True))
        for sign in ("ask", "alarm"):
            e.append(entity(f"{who}-{sign}", model(sign), (x, 2.1, z), (-48, 0, 0), 0.26, off=True))
    # Whoever comes down the chimney, with a light that shines all round him.
    e += person("santa", (13.4, 0, 5.0), off=True) + extras("santa")
    e.append(entity("santa-mind", script("Grownup", "grownup", who=4)))
    e.append(entity("santa-torch", light("point", [1.0, 0.72, 0.36], 3.6, 3.3), (0.62, 0.95, 0.34), parent="santa", off=True))
    e += [entity(f"santa-{sign}", model(sign), (13.4, 2.9, 5), (-48, 0, 0), 0.26, off=True) for sign in ("ask", "alarm")]
    e += [entity(f"mine-{i}", model(f"mine-{i}"), off=True) for i in range(len(yule.HIGH))]
    e += [entity("santa-cookie", model("cookie"), (8.9, 0.875, 0.5), off=True), entity("heap", model("heap"), (14.36, 0, 0.78), (0, -14, 0), off=True)]
    e += [entity(f"soot-{i}", model("soot"), off=True) for i in range(8)]
    # Who waits outside, and does not.
    e += [entity("ajar", model("ajar"), off=True), entity("deer", model("deer") | script("Deer", "deer"), (house.WINDOWS[2], 1.4, 0.2), (0, -90, 0), 1.25, off=True), entity("deer-jaw", model("deer-jaw"), parent="deer")]
    # The morning after: what everybody got, on them.
    for name, joint, at, turn in (("mom", "mom-hand-l", (0.1, -0.3, 0.0), (0, 0, 0)), ("dad", "dad-body", (0.36, 0.2, 0), (0, 0, -4)), ("nan", "nan-body", (0.02, 0.6, 0), (0, 0, 0)), ("trail", "nan", (0, 0, 0), (0, 0, 0)),
                                  ("dustin", "dustin", (-0.05, 0.125, 0), (0, 0, 0)), ("dog", "dog-head", (0.24, -0.06, 0), (0, 0, 0))):
        e.append(entity(f"got-{name}", model(f"got-{name}"), at, turn, parent=joint, off=True))
    e += [entity("lit-day", model("lit-day"), off=True), entity("yule", script("Yule", "yule"))]
    e += person("nan", (12.2, 0, 7.85), off=True)
    e.append(entity("nan-knitting", model("nan-knitting"), parent="nan-hips"))
    e.append(entity("nan-mind", script("Grandma", "nan")))
    e.append(entity("dog", script("Dog", "dog"), (8.85, 0.17, 5.05)))
    e.append(entity("dog-body", model("dog-body"), parent="dog"))
    e.append(entity("dog-head", model("dog-head"), (0.3, 0.12, 0), parent="dog"))
    e.append(entity("dog-tail", model("dog-tail"), (-0.28, 0.08, 0), parent="dog"))
    for i, (x, z) in enumerate(((0.2, 0.08), (0.2, -0.08), (-0.2, 0.08), (-0.2, -0.08))):
        e.append(entity(f"dog-leg-{i}", model("dog-leg"), (x, -0.1, z), parent="dog", off=True))
    e.append(entity("robot", script("Robot", "robot")))
    e += [entity("dustin", model("dustin"), off=True), entity("dustin-hat", model("dustin-hat"), parent="dustin", off=True)]
    e.append(entity("monitors", script("Monitors", "monitor")))
    for i in range(nights.MONITORS):
        e.append(entity(f"rabbit-{i}", {}, off=True))
        e += [entity(f"rabbit-{i}-{how}", model(f"rabbit-{how}"), parent=f"rabbit-{i}", off=how != "on") for how in ("on", "heard", "off")]
        e.append(decal(f"listen-{i}", "listen", 1.0, [1.9, 0, 0, 0], layer=1))
    for who in ("mom", "dad", "santa", "nan"):
        e.append(decal(f"{who}-sight", "sight", 1.0, [0, 4.8, 0.54, 0], layer=1))
    for i in range(8):
        e.append(decal(f"ring-{i}", "ring", 1.0, [0, 1, 0, 0], layer=2))
    e += [decal("snore-waves", "snore", 9.0, [4.4, 0, 10.1, 9.0], (11.85, 0.05, 4.9)), decal("dustin-hum", "snore", 4.2, [2.0, 0.8, 0, 4.2])]
    e += [entity("curtain", model("curtain")), entity("curtain-full", model("curtain-full"), house.CURTAIN_AT, off=True)]
    for i, (x, z, r, *_) in enumerate(house.HIDES):
        e.append(decal(f"spot-{i}", "spot", 2.6, [r, 0, 0, 0], (x, 0.07, z), layer=3))
    e += [decal("dial", "spot", 2.6, [0.42, 1, 0, 1], layer=3), decal("goal", "spot", 2.6, [0.75, 1, 1, 2], layer=3)]
    for i in range(3):
        e.append(entity(f"zed-{i}", model("zed"), (12, 1.6, 4.9), off=True))
    for id, name, source in (("sneak", "Sneak", "sneak"), ("ducks", "Ducks", "ducks"), ("hats", "Hats", "hats"), ("lights", "Lights", "power"), ("effects", "Effects", "effects"), ("director", "Director", "director"), ("overlay", "Overlay", "overlay"), ("talk", "Talk", "talk")):
        e.append(entity(id, script(name, source)))
    e += ui.screens()
    return {"format_version": 10, "metadata": {"name": "Don't Wake Dad"}, "entities": e}


# How much wider than high a window is before a q grows with its width: as in
# talk.decay.
WIDE = 1.467


def unit(m):
    high = float(m[1]) / 7.2
    if m[2] == "Q" or not high:
        return f"{high:.5g}vh"
    return f"{'max' if high > 0 else 'min'}({high:.5g}vh, {high / WIDE:.5g}vw)"


def units(rules):
    """In a sum, what is taken away is a length like any other."""
    return re.sub(r"(-?[\d.]+)([qQ])\b", unit, rules)


def main():
    assets = ROOT / "assets"
    house.check(), nights.check()
    made = {name: (toy, rooms.PAINT, shade) for name, (toy, shade) in rooms.models().items()} | {name: (toy, family.PAINT, None) for name, toy in family.models().items()}
    made |= {name: (toy, yule.PAINT, shade) for name, (toy, shade) in yule.models().items()} | {name: (toy, hats.PAINT, None) for name, toy in hats.models().items()}
    made |= yard.models()
    for old in (assets / "models").glob("*.glb"):
        if old.stem not in made:
            old.unlink()
    for name, (toy, paint, shade) in made.items():
        toy.write(assets / "models" / f"{name}.glb", paint, name, shade)
    decals.write(assets / "shaders")
    (ROOT / "tests" / "runtime" / "house.json").write_text(json.dumps(house.for_tests() | nights.for_tests()) + "\n")
    (assets / "house.scene").write_text(json.dumps(scene(), indent=1) + "\n")
    (assets / "scripts" / "house.decay").write_text(house.decay())
    (assets / "scripts" / "nights.decay").write_text(nights.decay())
    (assets / "scripts" / "poses.decay").write_text(poses.decay())
    w, h = Image.open(assets / "textures" / "logo.png").size
    sheet = (ROOT / "tools" / "game.weave").read_text().replace("LOGOVvw", f"{92 * h / w:.4g}vw").replace("LOGOq", f"{330 * h / w:.4g}q")
    head, rules = sheet.replace("/* PLACES */\n", ui.places()).split("*/\n", 1)
    rules = units(rules)
    (assets / "ui" / "game.weave").write_text("/* Written by tools/scene.py from tools/game.weave; change it there. */\n" + rules)
    sounds = sorted(p.name for p in (assets / "audio").iterdir())
    include = ["ui/game.weave", *(f"audio/{n}" for n in sounds)]
    (ROOT / "sindri.toml").write_text('format_version = 1\n\n[project]\nname = "Don\'t Wake Dad"\nmain_scene = "assets/house.scene"\n\n'
                                      "[assets]\ninclude = [\n" + "".join(f'    "{n}",\n' for n in include) + "]\n")


if __name__ == "__main__":
    main()
