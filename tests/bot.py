"""Plays the game through its keys, along a fixed way there and back, hiding
under the kitchen table on the way home for different times: python3 tests/bot.py path/to/sindri

It cannot see Mom, so it is often caught. What it shows is that the way is
open, that a night can be won, and that no step goes wrong.
"""
import json
import math
import pathlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[1]
PACE = 1.2
# Points to walk to in straight lines along x or z, "wait" for a while, or "run".
OUT = [(2.5, 2.7), (4.15, 2.7), (4.15, 5.6), (7.4, 5.6), (7.4, 3.3), (8.5, 3.3), (8.5, 2.5), (10.6, 2.5), (10.6, 1.0), (11.55, 1.0), 2.2]
TREE = OUT + [(11.55, 2.4), (12.3, 2.4), (12.3, 2.75), 2.2, (13.6, 2.75), 2.2]
HOME = [(12.3, 2.75), (12.3, 2.5), (7.5, 2.5)]
BACK = [(7.4, 2.5), (7.4, 5.6), (4.15, 5.6), (4.15, 2.6), (2.5, 2.6)]


def steps(way):
    out, at = [], way[0]
    for go in way[1:]:
        if isinstance(go, (int, float)):
            out.append(f"wait:{go}")
            continue
        dx, dz = go[0] - at[0], go[1] - at[1]
        key = ("D" if dx > 0 else "A") if abs(dx) > abs(dz) else ("S" if dz > 0 else "W")
        out += [f"hold:{key}", f"wait:{math.hypot(dx, dz) / PACE + 0.05:.2f}", f"release:{key}", "wait:0.1"]
        at = go
    return out


def play(sindri, plan, size="320x568"):
    run = subprocess.run([sindri, "play", "run", str(ROOT), "--size", size, "--format", "json", "--steps", " ".join(plan)],
                         capture_output=True, text=True)
    return json.loads(run.stdout)


def main():
    sindri = sys.argv[1]
    def night(hide):
        report = play(sindri, ["click:go", "wait:0.5", *steps(TREE + HOME), f"wait:{hide}", *steps(BACK), "wait:3"])
        return hide, report
    won = 0
    with ThreadPoolExecutor(4) as pool:
        for hide, report in pool.map(night, [2 + i * 4 for i in range(8)]):
            board = report["board"]
            title = "won" if board.get("Shot.view") == 3 and board.get("Night.live") == 0 and board.get("Won.nights", 0) else "caught" if board.get("Night.live") == 0 else "still out"
            won += title == "won"
            print(f"hid for {hide:2}s: {title:9} got {board.get('Won.last', 0):.0f}  at {board.get('Won.x', 0):.1f},{board.get('Won.z', 0):.1f} after {board.get('Won.time', 0):.0f}s", report.get("failures") or "", "" if title != "still out" else (board["Night.x"], board["Night.z"], board["Night.got"]))
            assert not report.get("failures"), report["failures"]
    print(won, "of 8 won blind")
    assert won, "no night could be won"


if __name__ == "__main__":
    main()
