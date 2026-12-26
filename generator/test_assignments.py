#!/usr/bin/env python3
"""Every assignment is short, uses the names on the diagram, and mirrors.

    python generator/test_assignments.py

An assignment is read in a huddle by an eight-year-old. It gets one job, in a few words,
and every man in it goes by the label drawn on the picture above it -- FB, Y, ROLB --
because "the slot", "the tight end" and "the Z" were three names for two boys. This is
what stops the book from drifting back into paragraphs.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import blocking  # noqa: E402
import render  # noqa: E402
from common import play_pair  # noqa: E402

MAX_WORDS = 13          # an assignment
MAX_POINT = 20          # a coaching point
MAX_POINTS = 3

# The long names of men who have a label on the diagram, and the retired ones.
LONG_NAMES = re.compile(
    r"\b(slot|tight ends?|fullback|tailback|quarterback|(left|right) halfback|"
    r"(inside|outside|middle|playside|backside) linebacker|(left|right) (corner|end|"
    r"tackle|guard)|TE|SL)\b", re.I)

MIRROR = {"right": "left", "left": "right", "X": "Y", "Y": "X",
          "RT": "LT", "LT": "RT", "RG": "LG", "LG": "RG", "RH": "LH", "LH": "RH"}


def words(text: str) -> int:
    return len([w for w in text.split() if w != "—"])


def mirrored(text: str, split: bool) -> str:
    """The sentence as its other-side play should say it."""
    swap = dict(MIRROR, **({"FB": "TB", "TB": "FB"} if split else {}))
    # Two linemen are named inside out on both sides once the center is not one of
    # them, so the pair is compared as a set.
    text = re.sub(r"\b[A-Za-z]+\b", lambda m: swap.get(m.group(), m.group()), text)
    return between(text)


def between(text: str) -> str:
    return re.sub(r"between the (\w+) and (\w+)",
                  lambda m: "between " + " ".join(sorted(m.groups())), text)


def main() -> int:
    defenses = render.load_defenses()
    problems, count = [], 0

    def check(where: str, text: str, limit: int) -> None:
        nonlocal count
        count += 1
        if words(text) > limit:
            problems.append(f"{where}: {words(text)} words, the most is {limit}: {text!r}")
        found = LONG_NAMES.search(text)
        if found:
            problems.append(f"{where}: says '{found.group()}' -- use the label on the "
                            f"diagram: {text!r}")
        if "--" in text:
            problems.append(f"{where}: has a typewriter dash, use a real one: {text!r}")

    for form in render.load_formations():
        pairs: dict[str, dict[str, dict]] = {}
        # Where the two backs stand either side of the ball, left-handed plays swap them.
        split = form["id"] in ("split-backs", "shotgun")
        for play in form["_plays"]:
            pairs.setdefault(play_pair(play), {})[play["direction"]] = play
            for fid in blocking.SCOUT_FRONTS:
                for pos, spec in render.resolved_assignments(play, defenses[fid]).items():
                    check(f"{play['id']} vs {fid} {pos}", spec["rule"], MAX_WORDS)
            points = play.get("coaching_points") or []
            if len(points) > MAX_POINTS:
                problems.append(f"{play['id']}: {len(points)} coaching points, the most "
                                f"is {MAX_POINTS}")
            for point in points:
                check(f"{play['id']} coaching point", point, MAX_POINT)
        for pair, sides in pairs.items():
            def written(play, flip):
                rules = [s["rule"] for s in play["_written"].values() if "rule" in s]
                return sorted(mirrored(r, split) if flip else between(r) for r in rules)
            if written(sides["right"], True) != written(sides["left"], False):
                problems.append(f"{pair}: the left play does not mirror the right one:\n"
                                f"    {written(sides['right'], True)}\n"
                                f"    {written(sides['left'], False)}")

    for fid, front in defenses.items():
        for pos, spec in (front.get("assignments") or {}).items():
            check(f"defense {fid} {pos}", spec["rule"], MAX_WORDS)

    if problems:
        print(f"{len(problems)} assignment problem(s):\n")
        print("\n".join(f"  {p}" for p in problems))
        return 1
    print(f"{count} assignments and coaching points: none over {MAX_WORDS}/{MAX_POINT} "
          "words, every man by his diagram label, every left mirrors its right.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
