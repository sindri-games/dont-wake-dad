"""The eight nights up to Christmas: who is about, where they walk, what lies
where and what it turns out to be. `scene.py` writes them out as
`assets/scripts/nights.decay`, and `tests/runtime` reads the same.

A round is a list of the nodes in `house.py`; it goes on for ever, always the
same way, so it can be learned.
"""
from dataclasses import dataclass, field

import house
import yule

# Six parcels of different colours, and a cookie, which lies on the counter.
SLOTS, COOKIE = 7, 6
DUCKS = 6
MONITORS = 4
# Whose round is whose.
WALKERS = ("mom", "dad", "santa")
# Where Dustin lives when he is not at work.
DOCK = (8.9, 7.2)
# How long anybody looks about where they stop.
LOOKS = {3: 3.0, 8: 1.8, 10: 2.0, 13: 1.2, 23: 1.6, 18: 1.8, 6: 1.6, 14: 1.2}


@dataclass
class Night:
    day: int
    # On the card it opens with, and where the camera looks meanwhile.
    title: str
    line: str
    look: tuple
    # What to say at once, and what to say near a place: x, z, how near, words.
    first: str
    then: tuple
    # How many presents are enough.
    need: int
    # Parcel: x, z, height, and what is in it.
    treats: dict
    ducks: list = field(default_factory=list)
    # Each walker's round and where in it they begin.
    rounds: dict = field(default_factory=dict)
    # Whether the dog wants to play from the start, or cannot be woken.
    dog: str = ""
    # What else is about; Dustin may also be charging, or be out of it.
    robot: object = False
    nan: bool = False
    monitors: list = field(default_factory=list)
    # Strings of lights on every wall, and what comes of them.
    strings: bool = False
    dark: bool = False
    # Whether the presents are the child's own, to be put under the tree.
    giving: bool = False


NIGHTS = [
    Night(17, "DAD IS GUARDING THE TREE", "He is asleep. Keep it that way.", (12.4, 4.6),
          "Drag gently to tiptoe. Drag far to run. Find the tree!", (11.85, 4.9, 3.6, "He hears nothing while he snores. Move when he does."),
          2, {0: (12.15, 1.0, 0, "Socks. SOCKS?!"), 1: (14.3, 1.1, 0, "A train! Choo-ch... shhh."), 3: (12.95, 2.95, 0, "For Dad: an alarm clock. Ha!"),
              4: (11.75, 3.75, 0, "A drum. Poor, poor Dad."), COOKIE: (8.9, 0.5, 0.86, "Santa won't miss one cookie.")},
          ducks=[(8.9, 3.2)], dog="deaf"),
    Night(18, "MOM IS DOING HER ROUNDS", "What she lights up, she sees.", (9.0, 2.4),
          "Stay out of the light. A table is a good place to hide.", (7.4, 2.35, 2.4, "Keep still under there and she walks right past."),
          3, {0: (12.15, 1.0, 0, "It meows. Close it. CLOSE IT!"), 2: (14.35, 2.75, 0, "To Mom, from Dad: a... toaster?"), 4: (11.75, 3.75, 0, "A book about being quiet. Rude."),
              5: (9.3, 10.4, 0, "Slime! She said NO slime!"), 1: (13.9, 9.9, 0, "Batteries. Just batteries."), COOKIE: (8.9, 0.5, 0.86, "One for me, none for Santa.")},
          ducks=[(9.0, 3.3), (11.2, 1.9)], rounds={"mom": ([3, 2, 16, 17, 18, 19, 20, 23, 22, 21, 15, 4, 1, 26], 0)}, dog="deaf"),
    Night(19, "WHO LEFT THE DUCKS OUT?", "It was you. And the dog wants to play.", (8.6, 5.3),
          "Stand still with the dog, and it settles down.", (3.7, 5.5, 1.6, "Mind the ducks!"),
          3, {0: (12.15, 1.0, 0, "MORE ducks?!"), 1: (14.3, 1.1, 0, "A dinosaur! Rawr. Quietly."), 3: (12.95, 2.95, 0, "For the dog. It already knows."),
              4: (5.8, 10.4, 0, "A puzzle with 999 pieces."), 5: (4.35, 10.3, 0, "Mom hid the big one HERE!"), 2: (14.0, 8.0, 0, "Another sweater from Grandma.")},
          ducks=[(4.45, 5.75), (7.4, 4.75), (9.4, 5.0), (13.5, 4.1), (11.0, 2.0), (9.3, 9.9)],
          rounds={"mom": ([3, 2, 16, 17, 18, 19, 20, 23, 22, 13, 12, 11, 4, 5, 9, 10, 9, 5, 4, 1, 26], 0)}, dog="eager"),
    Night(20, "DAD BOUGHT HIMSELF A ROBOT", "It is for the house, he says.", (8.9, 7.1),
          "Dustin hums. Beside him nobody hears your feet.", (8.9, 7.2, 2.4, "Walk onto Dustin to ride him. Let go to step off."),
          4, {0: (12.15, 1.0, 0, "A spare robot. In case of robots."), 1: (14.3, 1.1, 0, "The receipt. It cost HOW much?!"), 2: (14.35, 2.75, 0, "A tiny hat. For Dustin?"),
              4: (2.0, 8.5, 0, "Mom's perfume. Achoo! Oops."), 5: (9.3, 10.4, 0, "Glitter. This will be everywhere."), 3: (13.9, 9.9, 0, "Walkie-talkies! Over and out.")},
          ducks=[(8.6, 4.9), (11.0, 6.2), (7.5, 7.1), (9.4, 2.1)],
          rounds={"mom": ([22, 23, 20, 19, 18, 17, 16, 2, 3, 26, 1, 4, 5, 9, 10, 9, 5, 4, 11, 12, 13], 2)}, robot=True),
    Night(21, "GRANDMA IS VISITING", "She hears nothing. She sees everything.", (12.2, 6.6),
          "Grandma has the sofa. Do not let her see you, she'll want a KISS.", (12.2, 7.0, 4.6, "She nods off now and then. That is your moment."),
          4, {0: (12.25, 6.15, 0, "For Grandma: a hearing aid. Oh dear."), 1: (12.95, 2.95, 0, "A sweater. With THREE sleeves."), 2: (14.0, 6.6, 0, "Another sweater. For the DOG."),
              3: (14.3, 1.1, 0, "Candy from 1987. Crunchy!"), 4: (5.8, 10.4, 0, "A photo of Dad. With HAIR!"), 5: (2.0, 8.5, 0, "An envelope: 'For the bank.' Boo.")},
          ducks=[(10.9, 5.6), (7.4, 4.75), (4.4, 8.6), (13.4, 4.6)],
          rounds={"mom": ([3, 2, 26, 1, 4, 5, 9, 10, 9, 5, 4, 11, 12, 13, 25, 14, 25, 13, 12, 11, 4, 1, 26], 12)}, robot=True, nan=True),
    Night(22, "MOM BOUGHT A BABY MONITOR", "Four of them. You are seven.", (12.3, 2.2),
          "The rabbits are listening. Tiptoe past them.", (2.4, 4.85, 1.7, "Stand still beside a rabbit to switch it off."),
          4, {0: (12.95, 2.95, 0, "For Mom: earplugs. We are SAVED."), 1: (14.3, 1.1, 0, "A microphone. Oh no. For WHOM?"), 2: (9.4, 4.0, 0, "Tap shoes?! Who does that?"),
              3: (4.35, 10.3, 0, "Rabbit number five. FIVE."), 4: (14.2, 10.3, 0, "A whistle. Do NOT blow it."), 5: (5.85, 10.4, 0, "Bubble wrap! No. No. No.")},
          ducks=[(5.6, 5.9), (11.0, 5.4), (9.4, 8.0)],
          rounds={"mom": ([4, 1, 26, 2, 3, 2, 16, 17, 18, 19, 20, 23, 22, 13, 12, 11], 13)}, robot="charging",
          monitors=[(2.4, 4.85), (12.1, 1.35), (3.4, 10.55), (7.5, 10.6)]),
    Night(23, "DAD PLUGGED IN ONE MORE STRING", "Now everybody is up.", (11.9, 2.5),
          "It is dark. When Dad finds the fuse, be OUT OF SIGHT.", (10.8, 1.6, 2.6, "That is the fuse box. He will be back."),
          4, {0: (12.15, 1.0, 0, "Glow sticks! NOW they tell me."), 1: (14.3, 1.1, 0, "For Dad: 'Electricity for Beginners'."), 2: (14.0, 6.6, 0, "Night goggles?! Yes. YES."),
              3: (4.35, 10.3, 0, "Candles. For emergencies. Hello?!"), 4: (9.3, 10.4, 0, "One more string of lights. Oh, Dad."), 5: (13.9, 9.9, 0, "For Mom: a day off. In May.")},
          ducks=[(8.6, 4.9), (11.0, 6.4), (5.6, 7.2), (9.4, 2.1)],
          rounds={"mom": ([16, 15, 21, 22, 13, 12, 11, 4, 1, 26, 2, 16, 15, 21, 22, 13, 12, 11, 4, 5, 6, 5, 4, 1, 26, 2], 1), "dad": ([17, 18, 19, 20, 23, 22, 21, 15, 16, 27, 16, 17, 18, 17, 16, 2, 26, 2, 16], 1)},
          dog="deaf", robot="flat", strings=True, dark=True),
    Night(24, "CHRISTMAS EVE", "This time YOU have something for THEM.", (12.95, 4.9),
          "What you made for them is in your best hiding places. Fetch it!", (0, 0, 4.4, "Santa hears nothing. He sees all round him."),
          # In every place where a child disappears, and under the dog's nose.
          3, {0: (8.1, 9.2, 0, "For Mom: a coupon. One whole nap."), 1: (14.35, 9.5, 0, "For Dad: a sign. 'DO NOT WAKE.'"), 2: (0.95, 6.05, 0, "For Grandma: a scarf. Slightly too long."),
              3: (7.95, 2.7, 0, "For Dustin: a hat for every day."), 4: (8.2, 5.25, 0, "For the dog: MY sock. He earned it."), 5: (3.3, 9.95, 0, "For Santa: a cookie. To replace... you know.")},
          ducks=[(5.3, 5.2), (11.0, 6.4), (5.6, 7.2), (9.4, 3.2)],
          rounds={"mom": ([13, 12, 11, 4, 1, 4, 11, 12, 13, 22, 23, 22], 9), "santa": ([18, 17, 16, 2, 3, 2, 16, 17, 18, 19, 20, 23, 22, 21, 15, 4, 5, 8, 5, 4, 1, 26, 2, 16, 17], 0)},
          dog="deaf", robot="charging", strings=True, giving=True),
]
# Where the child's own presents go: under the tree, one for every slot; and
# where to stand to put them there, and how near.
UNDER_TREE = [(12.36, 2.3), (13.2, 2.42), (12.76, 2.52), (13.64, 2.36), (14.02, 2.1), (12.3, 1.86)]
GIVE = (13.2, 1.7, 1.6)


def slots(night):
    """Every slot's x, z, height; nowhere for the ones not in use."""
    return [night.treats.get(i, (-1, -1, 0, ""))[:3] for i in range(SLOTS)]


def monitors(night):
    return (night.monitors + [(-1, -1)] * MONITORS)[:MONITORS]


def ducks(night):
    return (night.ducks + [(-1, -1)] * DUCKS)[:DUCKS]


def check():
    for n in NIGHTS:
        assert len(n.treats) >= n.need and len(n.ducks) <= DUCKS and len(n.monitors) <= MONITORS, n.day
        house.check_reach([t[:2] for t in n.treats.values()], 0.7, f"a present on the {n.day}th")
        house.check_reach(n.ducks, 0.15, f"a duck on the {n.day}th")
        house.check_reach([m[:2] for m in n.monitors], 0.6, f"a monitor on the {n.day}th")
        for who, (stops, _) in n.rounds.items():
            house.check_round(stops, f"{who} on the {n.day}th")


def decay():
    f = lambda v: f"{float(round(v, 3))}"
    lst = lambda vs: "[" + ", ".join(f(v) for v in vs) + "]"
    text = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    words = lambda vs: "[" + ", ".join(text(v) for v in vs) + "]"
    all_slots = [s for n in NIGHTS for s in slots(n)]
    all_ducks = [d for n in NIGHTS for d in ducks(n)]
    all_monitors = [m for n in NIGHTS for m in monitors(n)]
    first, many, begin, stops, looks = [], [], [], [], []
    for n in NIGHTS:
        for who in WALKERS:
            line, at = n.rounds.get(who, ([], 0))
            first.append(len(stops)), many.append(len(line)), begin.append(at)
            stops += line
            looks += [LOOKS.get(s, 0) for s in line]
    numbers = {
        "treat_x": [s[0] for s in all_slots], "treat_z": [s[1] for s in all_slots], "treat_y": [s[2] for s in all_slots],
        "duck_x": [d[0] for d in all_ducks], "duck_z": [d[1] for d in all_ducks],
        "monitor_x": [m[0] for m in all_monitors], "monitor_z": [m[1] for m in all_monitors],
        "round_first": first, "round_many": many, "round_begin": begin, "round_stops": stops or [0], "round_looks": looks or [0],
        "under_x": [p[0] for p in UNDER_TREE], "under_z": [p[1] for p in UNDER_TREE], "mine_high": yule.HIGH,
        "night_need": [n.need for n in NIGHTS], "night_look_x": [n.look[0] for n in NIGHTS], "night_look_z": [n.look[1] for n in NIGHTS],
        "then_x": [n.then[0] for n in NIGHTS], "then_z": [n.then[1] for n in NIGHTS], "then_near": [n.then[2] for n in NIGHTS],
    }
    out = ["// Written by tools/scene.py from tools/nights.py; change it there.", "",
           f"shared const NIGHTS: number = {f(len(NIGHTS))};", f"shared const SLOTS: number = {f(SLOTS)};", f"shared const DUCKS: number = {f(DUCKS)};", f"shared const MONITORS: number = {f(MONITORS)};",
           f"shared const FIRST_DAY: number = {f(NIGHTS[0].day)};", "",
           "// The part of a list that belongs to one night.",
           "shared fn part_of(all: List<number>, first: number, many: number) -> List<number> {",
           "    var out: List<number> = [];", "    for i in 0..many { out.push(all[first + i]); }", "    return out;", "}", "",
           "// One after another for every night; -1 is nowhere."]
    for name, values in numbers.items():
        out.append(f"shared fn {name}() -> List<number> {{ return {lst(values)}; }}")
    for name, values in {"night_title": [n.title for n in NIGHTS], "night_line": [n.line for n in NIGHTS], "first_words": [n.first for n in NIGHTS], "then_words": [n.then[3] for n in NIGHTS]}.items():
        out.append(f"shared fn {name}(n: number) -> String {{ return {words(values)}[n]; }}")
    out.append(f"shared fn find_words(n: number, i: number) -> String {{ return {words([n.treats[i][3] if i in n.treats else '' for n in NIGHTS for i in range(SLOTS)])}[n * SLOTS + i]; }}")
    out += [f"shared fn robot_x() -> number {{ return {f(DOCK[0])}; }}", f"shared fn robot_z() -> number {{ return {f(DOCK[1])}; }}",
            f"shared const GIVE_X: number = {f(GIVE[0])};", f"shared const GIVE_Z: number = {f(GIVE[1])};", f"shared const GIVE_NEAR: number = {f(GIVE[2])};"]
    # Whether there is any of it on a night.
    for name, test in (("night_dark", lambda n: n.dark), ("night_robot", lambda n: n.robot is True), ("night_charging", lambda n: n.robot in ("charging", "flat")), ("night_flat", lambda n: n.robot == "flat"), ("night_strings", lambda n: n.strings), ("night_nan", lambda n: n.nan), ("night_giving", lambda n: n.giving), ("night_santa", lambda n: "santa" in n.rounds), ("dog_deaf", lambda n: n.dog == "deaf"), ("dog_eager", lambda n: n.dog == "eager")):
        yes = [i for i, n in enumerate(NIGHTS) if test(n)]
        out.append(f"shared fn {name}(n: number) -> bool {{ return {' || '.join(f'n == {f(i)}' for i in yes) or 'false'}; }}")
    return "\n".join(out) + "\n"


def for_tests():
    """What the tests ought to know: where presents go, and every night."""
    return {"give": GIVE, "nights": [{"day": n.day, "need": n.need, "treats": [list(t[:2]) for t in slots(n)], "ducks": n.ducks, "dark": n.dark, "giving": n.giving, "robot": n.robot is True, "nan": n.nan,
             "monitors": n.monitors, "rounds": {who: {"stops": stops, "looks": [LOOKS.get(s, 0) for s in stops], "begin": at} for who, (stops, at) in n.rounds.items()}}
            for n in NIGHTS]}
