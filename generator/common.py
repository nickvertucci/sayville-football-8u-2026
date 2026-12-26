"""Bits shared by the diagram renderer and the site builder.

Kept in one place so the two cannot drift — in particular CARD_ORDER, which decides
the order assignments are read in on a printed card and on the website.
"""

from __future__ import annotations

import re

# Order assignments are listed: line first, then receivers, then backs.
#
# X, Y and Z are the ends and the slot: the left end is the X, the right end is the
# Y, the split man is the Z. One letter a boy answers to, rather than LTE, RTE and SL
# -- three abbreviations of three different things that all had to be decoded first.
# The X key used to mean a split end nothing in this book has ever had; it means the
# left end now.
CARD_ORDER = [
    "X", "LT", "LG", "C", "RG", "RT", "Y", "TE",
    "LW", "RW", "WB", "W", "Z",
    "QB", "BB", "FB", "TB", "HB", "LH", "RH",
]

# What a position key is called in prose. Only used for headings and the calling-
# language table — assignment text never names a position, see playbook/CLAUDE.md.
POSITION_NAMES = {
    "TE": "Tight end", "Z": "Slot",
    "X": "Left tight end", "Y": "Right tight end",
    "LT": "Left tackle", "RT": "Right tackle",
    "LG": "Left guard", "RG": "Right guard", "C": "Center",
    "LW": "Left wing", "RW": "Right wing", "WB": "Wingback", "W": "Wingback",
    "QB": "Quarterback", "BB": "Blocking back", "FB": "Fullback",
    "TB": "Tailback", "HB": "Halfback",
    "LH": "Left halfback", "RH": "Right halfback",
}


def position_name(key: str) -> str:
    return POSITION_NAMES.get(key, key)


def esc(text) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def slug(text) -> str:
    return "".join(c for c in str(text).lower().replace(" ", "-") if c.isalnum() or c == "-")


def form_label(form: dict) -> str:
    """What a formation is called in the UI.

    `family` is the heading a human reads ("I Formation", "Split Formation"); `name` is the
    handle. They are the same string on every formation we carry today, and the split
    is kept because a one-word `name` is what a call would ever shorten to if the
    heading grew longer than a huddle call should be.
    """
    return form.get("family") or form["name"]


def ordered_positions(play: dict) -> list[str]:
    """Assignment keys in reading order, with anything unexpected kept at the end."""
    ordered = [p for p in CARD_ORDER if p in play["assignments"]]
    ordered += [p for p in play["assignments"] if p not in CARD_ORDER]
    return ordered


# ------------------------------------------------------------- the order of a book --
#
# Every formation lists its plays the same way, and nobody types the order: it is
# worked out from the call. Four groups, each inside out, and every right-hand play
# followed by its left. A coach who has found the Toss in one formation knows where it
# is in all of them, and a new play files itself.

PLAY_GROUPS = ("Handoffs", "Tosses", "Sweeps", "Passes")


def play_group(play: dict) -> str:
    if play.get("type") == "pass":
        return "Passes"
    return {"Toss": "Tosses", "Sweep": "Sweeps"}.get(play.get("scheme"), "Handoffs")


def play_pair(play: dict) -> str:
    """The play without its side: i-power-r and i-power-l are both i-power."""
    return re.sub(r"-[rl]$", "", play.get("id", ""))


def _pair_rank(play: dict) -> tuple:
    """Where a right/left pair sits inside its group, read off one of the two calls."""
    call = play.get("call") or ""
    m = re.search(r"\b(\d)(\d)\b", call)
    back, hole = (int(m.group(1)), int(m.group(2))) if m else (9, 9)
    group = play_group(play)
    if group == "Sweeps":
        # The backs by number, then the ends, then the Z.
        who = 0 if m else (2 if play.get("ball_carrier") == "Z" else 1)
        return (who, back, "Fake" in call)
    if group == "Passes":
        return (("Quick" in call) + 2 * ("Toss" in call), back)
    return (hole, back)


def book_order(plays: list[dict]) -> list[dict]:
    """These plays in book order: group, inside out, right before left."""
    # Both halves of a pair are ranked by the right-hand call, or 46 and 37 -- one
    # play, two halfbacks -- would be filed apart.
    lead = {}
    for p in sorted(plays, key=lambda p: p.get("direction") != "right"):
        lead.setdefault(play_pair(p), p)
    return sorted(plays, key=lambda p: (
        PLAY_GROUPS.index(play_group(p)), _pair_rank(lead[play_pair(p)]), play_pair(p),
        p.get("direction") != "right", p.get("id", "")))


def grouped(plays: list[dict]) -> list[tuple[str, list[dict]]]:
    """Plays already in book order, split under their group headings."""
    return [(g, ps) for g in PLAY_GROUPS
            if (ps := [p for p in plays if play_group(p) == g])]


def short_name(play: dict, form: dict) -> str:
    """The name under a heading that already says the formation."""
    return play["name"].removeprefix(form_label(form) + " - ")
