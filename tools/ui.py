"""The entities of every screen. `tools/game.weave` places and styles them;
`director.decay` shows them, by these names."""

DISPLAY = "fonts/LilitaOne-Regular.ttf"
BODY = "fonts/Baloo2-Bold.ttf"
INK = [0.008, 0.006, 0.042, 1]


class Screens:
    def __init__(self):
        self.entities = []

    def add(self, id, parent=None, classes=(), off=False, **components):
        e = {"id": id, "name": id}
        if parent:
            e["parent"] = parent
        e["components"] = {"weave.style": {"classes": [id, *classes]}, **components}
        if off:
            e["disabled"] = True
        self.entities.append(e)
        return id

    def box(self, id, parent=None, classes=(), layer=100, button=None, off=False, flow=None):
        parts = {"sindri.ui.shape": {"kind": "rect", "anchor": "center", "layer": layer, "fill": [0, 0, 0, 0],
                                     "stroke": [0, 0, 0, 0], "stroke_width": 0.0, "corner_radius": 0.0}}
        if button:
            parts["sindri.ui.button"] = {"label": button}
        if flow:
            parts["sindri.ui.layout"] = {"direction": flow, "spacing": 0.0, "align": "center", "justify": "center"}
        return self.add(id, parent, classes, off, **parts)

    def image(self, id, texture, parent, classes=(), layer=101, fill=None, off=False):
        art = {"texture": f"textures/{texture}.png", "anchor": "center", "layer": layer}
        if fill:
            art["fill"] = {"amount": 1.0, "from": fill}
        return self.add(id, parent, classes, off, **{"sindri.ui.image": art})

    def disc(self, id, size, fill, stroke, layer, kind="ellipse", width=0.03, count=48):
        """Something a script moves about: a transform of its own, and no style."""
        self.entities.append({"id": id, "name": id, "disabled": True, "transform_3d": {"position": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [size, size, 1]},
                              "components": {"sindri.ui.shape": {"kind": kind, "count": count, "fill": fill, "stroke": stroke, "stroke_width": width, "anchor": "center", "layer": layer}}})

    def face(self, id, texture, size, layer):
        self.entities.append({"id": id, "name": id, "disabled": True, "transform_3d": {"position": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [size, size, 1]},
                              "components": {"sindri.ui.image": {"texture": f"textures/{texture}.png", "anchor": "center", "layer": layer}}})

    def text(self, id, words, parent, classes=(), layer=110, font=DISPLAY, outline=0.0, off=False):
        return self.add(id, parent, ("words", *classes), off, **{"sindri.ui.text": {
            "text": words, "font": font, "font_size": 0.06, "line_height": 0.07, "anchor": "center", "layer": layer,
            "bounds": [0.0, 0.0], "wrap": "word", "outline": {"width": outline, "color": INK}}})

    def screen(self, name, off=True):
        return self.add(f"screen-{name}", classes=("screen",), off=off)

    def button(self, id, words, parent, classes=(), layer=200):
        self.box(id, parent, ("button", *classes), layer, button=words)
        self.text(f"{id}-word", words, id, ("button-word",), layer + 2)


def screens():
    s = Screens()
    root = s.screen("title", off=False)
    s.image("title-top", "shade-down", root, layer=80), s.image("title-low", "shade-up", root, layer=80)
    s.image("logo", "logo", root, layer=120)
    s.box("kids", root, layer=100, flow="row")
    for i, name in enumerate(("AGNES", "AMUND", "ALMA")):
        s.box(f"kid-{i}", "kids", ("kid",), 150, button=name)
        s.text(f"kid-word-{i}", name, f"kid-{i}", ("kid-word",), 152)
    s.box("kid-line-box", root), s.text("kid-line", "", "kid-line-box", font=BODY, outline=0.003)
    s.button("go", "SNEAK OUT", root)
    s.button("sound", "SOUND ON", root, ("small",))

    root = s.screen("hud")
    s.box("pips", root, layer=100, flow="row")
    for i in range(7):
        s.box(f"pip-{i}", "pips", ("pip",), 100)
        s.image(f"pip-off-{i}", "gift-off", f"pip-{i}", ("pip-off",), 101), s.image(f"pip-on-{i}", "gift-on", f"pip-{i}", ("pip-on",), 102)
    s.box("wake", root, layer=100)
    s.box("wake-well", "wake", layer=101), s.image("wake-fill", "white", "wake-well", layer=102, fill="left")
    s.text("wake-word", "ZZZZZ", "wake", layer=104)
    s.box("dad-face", root, layer=105)
    for i, how in enumerate(("asleep", "awake", "up")):
        s.image(f"dad-{how}", "face-dad" if how == "up" else f"face-dad-{how}", "dad-face", ("dad-is",), 106, off=i > 0)
    s.button("pause", "II", root, ("small",))
    s.box("tip-box", root, layer=100, off=True), s.text("tip", "", "tip-box", font=BODY, layer=122)
    s.box("hidden", root, layer=100, off=True), s.text("hidden-word", "HIDDEN", "hidden", layer=122)
    pale, warm = [0.75, 0.8, 1], [1.0, 0.45, 0.12]
    s.disc("stick-ring", 0.44, [*pale, 0.1], [*pale, 0.4], 91), s.disc("stick-hot", 0.44, [*warm, 0.2], [*warm, 0.9], 91)
    s.disc("stick-soft", 0.44 * 0.66, [*pale, 0.1], [*pale, 0.35], 92, width=0.02)
    s.disc("stick-knob", 0.15, [*pale, 0.8], [1, 1, 1, 1], 93), s.disc("stick-knob-hot", 0.17, [*warm, 0.95], [1, 0.85, 0.6, 1], 93)
    for who, ring in (("mom", [1.0, 0.72, 0.25, 1]), ("dad", [1.0, 0.4, 0.35, 1])):
        s.disc(f"near-{who}-arrow", 0.07, ring, ring, 94, kind="polygon", count=3), s.face(f"near-{who}", f"face-{who}", 0.14, 95)

    root = s.screen("pause")
    s.box("pause-dim", root, layer=300)
    s.box("pause-title-box", root, layer=310), s.text("pause-title", "SHHH...", "pause-title-box", layer=312, outline=0.01)
    s.button("pause-on", "KEEP SNEAKING", root, layer=310), s.button("pause-out", "GIVE UP", root, ("plain",), 310)

    root = s.screen("result")
    s.image("result-top", "shade-down", root, layer=80), s.image("result-low", "shade-up", root, layer=80)
    s.box("result-title-box", root, layer=120), s.text("result-title", "BACK TO BED!", "result-title-box", layer=122, outline=0.012)
    s.box("stars", root, layer=120, flow="row")
    for i in range(3):
        s.box(f"star-{i}", "stars", ("star",), 120)
        s.image(f"star-off-{i}", "star-off", f"star-{i}", ("star-art",), 121), s.image(f"star-on-{i}", "star-on", f"star-{i}", ("star-art", "star-lit"), 122)
    s.box("result-line-box", root, layer=120), s.text("result-line", "", "result-line-box", font=BODY, layer=122, outline=0.003)
    s.button("again", "SNEAK OUT AGAIN", root), s.button("change", "SOMEBODY ELSE", root, ("plain",))
    return s.entities
