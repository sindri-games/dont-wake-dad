"""How everybody stands, by joint, in degrees; `scene.py` writes these out as
`assets/scripts/poses.decay`. The joints are Family Fighter's.

Forward is positive for anything that leans or lifts, outward for `aro`, `alo`
and the thighs, and a knee or elbow only bends the way it can.
"""
JOINTS = ("lift", "hips", "body", "twist", "head", "turn", "ar", "aro", "are", "al", "alo", "ale",
          "tr", "tro", "kr", "tl", "tlo", "kl", "roll")

POSES = {
    "Stand": dict(ar=6, aro=10, are=14, al=6, alo=10, ale=14, tro=4, tlo=4, kr=2, kl=2),
    # On the toes, hunched, hands held up like paws.
    "Sneak": dict(lift=-7, hips=10, body=20, head=-22, ar=62, aro=14, are=78, al=50, alo=14, ale=92, tr=6, tl=6, tro=5, tlo=5, kr=26, kl=26),
    "Run": dict(lift=-4, hips=12, body=14, head=-18, ar=0, aro=20, are=80, al=0, alo=20, ale=80, tro=5, tlo=5, kr=20, kl=20),
    "Hide": dict(lift=-46, hips=14, body=30, head=-20, ar=70, aro=-16, are=110, al=70, alo=-16, ale=110, tr=70, tl=84, tro=12, tlo=12, kr=118, kl=118),
    # On their tummy with their chin in their hands.
    "Under": dict(lift=-100, hips=84, body=-10, head=-84, ar=122, aro=20, are=104, al=122, alo=20, ale=104, tr=-4, tl=-4, tro=8, tlo=8, kr=14, kl=14),
    # One more coat on a hook.
    "Hang": dict(lift=0, hips=-4, body=4, head=6, turn=-14, ar=8, aro=42, are=14, al=8, alo=42, ale=14, tr=6, tl=-2, tro=5, tlo=5, kr=16, kl=24),
    # As thin as they go.
    "Thin": dict(lift=1, hips=-3, body=-5, head=-4, ar=2, aro=2, are=2, al=2, alo=2, ale=2, tro=1, tlo=1),
    "Peek": dict(lift=-34, hips=18, body=26, head=4, ar=62, aro=-8, are=44, al=62, alo=-8, ale=44, tr=50, tl=66, tro=14, tlo=14, kr=100, kl=100),
    "Oops": dict(lift=2, hips=-6, body=-10, head=-6, ar=150, aro=36, are=40, al=150, alo=36, ale=40, tro=12, tlo=12, kr=6, kl=6),
    "Cheer": dict(lift=4, hips=-4, body=-8, head=-4, ar=168, aro=22, are=10, al=168, alo=22, ale=10, tro=9, tlo=9),
    "Wave": dict(body=-2, twist=6, head=-2, ar=150, aro=34, are=36, al=8, alo=14, ale=22, tro=5, tlo=5),
    # Woollen socks on a wooden floor.
    "Slide": dict(lift=-19, hips=-14, body=2, twist=34, head=6, turn=-30, ar=34, aro=62, are=22, al=20, alo=78, ale=18, tr=58, tl=4, tro=6, tlo=16, kr=16, kl=62),
    # Hands together, and nobody has ever been so small.
    "Plead": dict(lift=-3, hips=-3, body=-4, head=-20, ar=52, aro=-26, are=104, al=52, alo=-26, ale=104, tr=6, tl=6, tro=-2, tlo=-2, kr=14, kl=14),
    # A duck, on its way.
    "Toss": dict(lift=-3, hips=12, body=14, twist=16, head=-14, ar=112, aro=6, are=4, al=-34, alo=26, ale=30, tr=26, tl=-14, tro=5, tlo=5, kr=12, kl=30),
    # Surfing on a vacuum cleaner.
    "Ride": dict(lift=-13, hips=6, body=8, head=-6, ar=24, aro=66, are=16, al=14, alo=74, ale=12, tr=30, tl=-6, tro=17, tlo=17, kr=46, kl=30),
    "Yawn": dict(hips=-4, body=-12, head=-18, ar=128, aro=30, are=126, al=150, alo=34, ale=24, tro=6, tlo=6),
    "Torch": dict(body=4, head=2, ar=52, aro=4, are=30, al=8, alo=10, ale=20, tro=4, tlo=4, kr=3, kl=3),
    # Somebody under one arm.
    "Carry": dict(hips=2, body=-4, twist=-6, roll=0, head=0, ar=22, aro=40, are=88, al=14, alo=12, ale=30, tro=6, tlo=5, kr=6, kl=6),
    "Carried": dict(lift=-100, hips=82, body=8, head=-80, ar=70, aro=30, are=20, al=70, alo=30, ale=20, tr=30, tl=30, tro=8, tlo=8, kr=30, kl=30),
    # Arms crossed, one hip out.
    "Cross": dict(hips=-2, body=-3, head=10, ar=46, aro=-20, are=104, al=40, alo=-22, ale=112, tro=7, tlo=3, tr=4, kr=4, kl=2),
    "Point": dict(hips=6, body=10, twist=12, head=4, ar=80, aro=2, are=2, al=-28, alo=44, ale=88, tr=-10, tl=22, tro=5, tlo=5, kr=6, kl=18),
    "Doze": dict(lift=-42, hips=-8, body=-10, head=34, turn=10, ar=28, aro=18, are=58, al=30, alo=16, ale=62, tr=84, tl=80, tro=9, tlo=13, kr=74, kl=70),
    "Stir": dict(lift=-42, hips=-4, body=2, head=-4, turn=24, ar=50, aro=20, are=70, al=30, alo=16, ale=62, tr=84, tl=80, tro=9, tlo=13, kr=74, kl=70),
    # Two hundred kilos on tiptoe, a lantern in front and a sack behind.
    "Creep": dict(lift=-4, hips=5, body=9, head=-10, ar=74, aro=8, are=18, al=150, alo=16, ale=112, tr=5, tl=5, tro=8, tlo=8, kr=20, kl=20),
    # Arms full, and hardly able to see over it.
    "Load": dict(lift=-6, hips=-4, body=-4, head=-4, ar=26, aro=6, are=68, al=26, alo=6, ale=68, tr=6, tl=6, tro=6, tlo=6, kr=22, kl=22),
    # Fists by a belt that arms do not reach across.
    "Akimbo": dict(hips=-2, body=-4, head=8, ar=-34, aro=44, are=92, al=-34, alo=44, ale=92, tro=8, tlo=8, kr=2, kl=2),
    # Asleep on his feet.
    "Slump": dict(hips=2, body=12, head=44, ar=4, aro=4, are=6, al=4, alo=4, ale=6, tro=6, tlo=6, kr=8, kl=8, tr=4, tl=4),
    # At the fuse box, and none the wiser.
    "Fiddle": dict(lift=2, hips=2, body=4, head=-8, ar=112, aro=-4, are=30, al=96, alo=-2, ale=48, tro=6, tlo=6, kr=3, kl=3),
    # Grandma, with her knitting, over it, and at the sight of a grandchild.
    "Knit": dict(lift=-10, hips=-4, body=4, head=14, ar=44, aro=-4, are=66, al=44, alo=-4, ale=66, tr=86, tl=86, tro=6, tlo=6, kr=80, kl=80),
    "Nod": dict(lift=-10, hips=-10, body=-14, head=-52, ar=22, aro=8, are=64, al=22, alo=8, ale=64, tr=92, tl=92, tro=10, tlo=10, kr=70, kl=70),
    "Kiss": dict(lift=-7, hips=2, body=8, head=-8, ar=104, aro=46, are=22, al=104, alo=46, ale=22, tr=84, tl=84, tro=9, tlo=9, kr=70, kl=70),
    "Bed": dict(lift=-100, ar=20, aro=24, are=20, al=20, alo=24, ale=20, tro=7, tlo=7, kr=4, kl=4, head=4, turn=14, roll=88),
}


def pose(name):
    return {joint: 0 for joint in JOINTS} | POSES[name]


def decay():
    out = ["// Written by tools/scene.py from tools/poses.py; change them there.",
           "", "enum Pose { " + ", ".join(POSES) + " }", "",
           "// Joint by joint: " + ", ".join(JOINTS) + ".",
           "shared fn pose_of(pose: Pose) -> List<number> {", "    return match pose {"]
    for name in POSES:
        values = pose(name)
        out.append(f"        Pose.{name} => [" + ", ".join(f"{float(values[j])}" for j in JOINTS) + "],")
    return "\n".join(out + ["    };", "}"]) + "\n"
