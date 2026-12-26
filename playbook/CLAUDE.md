# Authoring plays

Everything in this folder is source. `PLAYBOOK.md`, `index.html`, the formation
`README.md` files and everything under `cards/` are generated — do not hand-edit them,
they get overwritten. Change the JSON and re-run:

```
python generator/render.py            # rebuild cards, site, READMEs, PLAYBOOK.md
python generator/render.py --check    # validate the JSON only, write nothing
```

## Layout

```
playbook/<formation>/formation.json   the 11 alignment spots
playbook/<formation>/plays/*.json     one file per play, filename = play id
playbook/<formation>/cards/*.svg      generated: full card + diagram-only version
defense/<front>.json                  the defensive playbook; also the fronts
                                      offensive cards are drawn against
```

## Every diagram shares one frame

`diagram_frame()` in `render.py` computes a single window that fits every play in the
book, and every diagram and card is drawn in it. That is why the line of scrimmage, the
formation and the defense land on the same spot on every image.

**Do not crop diagrams to their own content.** It uses the pixels better and it makes the
book look assembled from different sources — the same play drawn at two sizes reads as
two different plays. If a new play runs wider or deeper than anything already in the
book, the frame grows for everything at once, which is the intended behaviour.

## Coordinates

Field yards. **x is positive to the right, y is positive downfield.** The line of
scrimmage is `y = 0`, so the offensive line sits at `y = -0.5`.

A player's `path` is a list of points **relative to that player's own alignment spot**,
so you never do field math. This:

```json
"TB": {"rule": "Take the handoff and aim at our tackle's outside hip", "type": "run", "path": [[1.2, 1.5], [2.6, 3.6], [3.4, 5.6]]}
```

means the tailback goes 1.2 right / 1.5 downfield of where he started, then 2.6 right /
3.6 downfield, and so on. Only ball carriers, fakes, routes and motion carry a path —
a blocker's is derived from the front.

## Path types

| `type` | Drawn as | Use for |
|---|---|---|
| `block` | solid line, perpendicular bar at the end | any blocking assignment |
| `run` | solid line, arrowhead | the ball carrier |
| `pass` | dashed line, arrowhead | routes and the quarterback's drop or roll |
| `fake` | dashed line, arrowhead | decoys carrying out fakes |
| `motion` | dashed line, arrowhead | pre-snap motion |
| `rollout` | dotted line, arrowhead | the quarterback rolling out after he pitches |

The ball carrier's line is drawn thicker and in red — set `ball_carrier` to his position
key. On pass plays, set it to the primary receiver.

**A pitch is a dotted line.** Give the play a `pitch` — `from` (default `QB`), `to`, and
`at`, the waypoint on the receiver's path where he catches it, counting from 1 — and the
card draws a red dotted line from the pitcher to that point, with no arrowhead. The
build checks the receiver's path is that long.

```json
"pitch": { "from": "QB", "to": "LH", "at": 1 }
```

### A toss pass

A toss pass is the toss right up until he pulls up: the pitch is real, the back runs
the toss, and then he stops behind the line and throws. So it is **called like the
toss** — `I Formation Z Right 38 Toss Pass` — and the digits name the back who takes
the pitch, not the receiver. `ball_carrier` is the receiver, the way it is on every
pass; `type` is `pass`, the scheme is `Protect`, and it gives its own `direction`
rather than a `fakes`, because it is not pretending to be another play — for two
seconds it *is* the toss.

The hole check works differently for him, and it has to: he never crosses the line,
because a forward pass from past it is a penalty. So the hole is measured at the point
his path gets **nearest** the line, and a path that crosses it is rejected outright.
That is the one thing the call cannot say and the diagram can.

The line pass blocks — which is also what keeps it legal, since a lineman more than a
couple of yards downfield on a forward pass is a flag. The play is sold from the
backfield: the same pitch, the same path, the same speed. A lead back who should be
out on the edge selling it takes a written `rule`, `type: "block"` and a `path`, not a
verb — `Protect` has already given his role `protect`, and restating a different verb
is the conflict `--check` exists to catch.

## Required fields

**A play** needs `id` (must equal the filename, and be unique across every formation),
`name`, `scheme` (Smash, Dive, Power, Toss, Sweep or Protect), and
`assignments` for the ball carrier, fakes and routes. The line, the Z and the
lead come from the scheme — do not restate them. `--check` fails the build if a
position still has no job after the fill, or if a written block disagrees with
the scheme.

Optional: `call`, `type`, `defense` (must match a file in `defense/`),
`direction`, `coaching_points`, `alignment`, `code`.

`code` is the play's **number**, printed big in the top-right corner of its diagram and
written on the boys' wristbands: `"code": "7"`. One plain number per play across the
whole book — no formation letter, because a child reading a band through a facemask
should not have to know which formation he is in before he can find the row. The build
rejects anything that is not a whole number, and one another play already has.

**Numbers are never renumbered.** A play that has been learned keeps its number for
good, and a new play takes the next free one — the next number nothing in the book is
using, not the next number in its formation. Gaps are fine; a renumber is not, because
every wristband already printed would be wrong. The one-time assignment ran in call
sheet order, which is why I Formation is 1–16, Split Formation 17–32, Shotgun 33–38, Power I
39–42, and the two teaching formations sit at the end: Trips 43–50, Wishbone 51–58.
Single Back took 59–66 after that; 67–70 were the Z Split tosses and are retired;
Wildcat is 71–76.
A retired number goes in `RETIRED_CODES` in `render.py` when its play is deleted, and
the build refuses it — otherwise "the next free number" hands it straight back out.

There is no introductory paragraph: a play is its name, diagram, assignments and
coaching points.

### `alignment` — moving somebody for one play

A formation has one alignment, but a formation is not always one picture. A play may
move a player who has more than one legal spot in the same eleven-man look:

```json
"alignment": { "Z": [-5.6, -1.5] }
```

That is Power Left putting the Z on the side the play is going, instead of
the right, where he lines up on every other snap. Everything else — the line rules, the other ten spots — is
unchanged, and the player's `path` is still relative to wherever he ends up, so the
assignment does not have to know which look it is in.

**Say it in the call.** `I Formation Z Left 37 Handoff` tells the huddle which side the Z is
on, the same way `I Formation Z Right 36 Handoff` does. A play that moves
somebody silently is a play nobody can call.

An override may only move a player the formation already has, and the coordinates must be
`[x, y]`. `--check` rejects both mistakes — a typo'd key would otherwise be ignored in
silence and the play would render at the unmoved spot looking perfectly fine.

Do not reach for this to build a different formation. If most of the eleven move, or the
line changes, that is a new `formation.json`.

**Plays are not ordered by hand.** `book_order()` in `common.py` works the order out from
the call: Handoffs, Tosses, Sweeps, Passes; inside each, from the center out; right, then
its left. The build rejects an `order` on a play.

**Every play is one of a pair.** The id ends `-r` or `-l`, matches `direction`, and the
other half has to exist. The build checks all three.

**[`install.json`](../install.json) is the practice-by-practice schedule** behind the
Install page. It is built out a practice at a time, so a play does not have to be on it
— a half-written schedule is the normal state of one in August, and failing the build
over it would mean you could not publish until the whole season was planned. Anything
not scheduled is listed at the bottom of the Install page instead, so it cannot go
missing quietly.

What the build *does* reject: a play scheduled twice, an id that does not exist, practice
numbers out of order, and a practice whose `requires` list names something installed
later. That last one is the point of the file — the dependencies are already written in
the plays' own coaching points ("do not install this until Power Right is real"), and
`requires` makes them checkable instead of hoping somebody read carefully.

A practice's `date` is ISO — `"2026-09-02"`, never `"Wed, Sep 2"`. The site puts it on a
month calendar and computes the weekday from it, so the weekday cannot disagree with the
date printed beside it. The build rejects anything else, and rejects a practice dated
before the one numbered ahead of it. A practice with no date at all is fine: it keeps its
own page and its row in the list, it just does not land on a square yet.

**A formation** needs `id` (must equal the folder name), `name`, an `alignment` of
exactly eleven players, and `backs` — the digit-to-position map its calls are numbered
from:

```json
"backs": { "1": "QB", "2": "FB", "3": "TB" }
```

`backs` is not documentation. It is what the generator resolves the first digit of every
call against, and it is what the calling-language table on the home page is built from,
so there is one copy of the numbering rather than three that can disagree.

It holds backs and only backs. X, Y and Z carry it too — the end-around, the Z
coming across, the slant — and they are called by their letter instead, so nothing in
the book gives one man two names. A formation with a fourth back puts him at 4
(Wishbone's right halfback); a formation without one stops at 3.

### `name` and `call` are the numbering

`name` is printed at the top of every card. It is
`{formation} - Z {Left|Right} - {digits} {word}`
(*I Formation - Z Right - 36 Handoff*); `call` is the same language yelled in
the huddle (`I Formation Z Right 36 Handoff` — formation, which side the Z is on,
then **two digits: who carries it and where it goes**, then the play word).

**The Z's phrase is his side and nothing else.** It used to say `Tight` or `Split` as
well — how far off his end he was standing — and the word came out with the four
Z Split tosses (#67–70, retired): every Z left in the book stands just off his end, so
the word was a constant the huddle yelled for nothing. `--check` rejects a call that
still says `Z Tight` or `Z Split`. If a wide Z comes back, it needs a call that tells
it apart from the tight one before it needs a diagram.

When **X, Y or Z** carries it, the digits are replaced by that letter and the call ends
with the way the ball is going: `I Formation Z Right X Sweep Right`, `Split Formation Z Left
Y Sweep Left`, `Trips Right Y Slant Pass Right`. There is no hole to name, because a man
already outside the tackle does not run through a gap to get there.

The direction word is there because dropping the digit dropped the direction with it. A
hole digit says which way — even right, odd left — and these are the plays where a
nine-year-old cannot infer it from anything else: the **X is the left end and `X Sweep`
sends him right**, and the **Z lines up right on `Z Right Z Sweep` and runs left**. So
the call says it, and `--check` holds it to the play's `direction` the way it holds a
hole digit to the diagram. `LETTER_BACKS` in `render.py` is the set of three; the shape
it enforces is `{letter} {word} {Left|Right}`, with the letter the play's
`ball_carrier`.

The three men outside the tackles are **X** (left end), **Y** (right end) and **Z**
(the split man), on the diagram, in the assignment list, on the depth chart and in the
call. The numbering system is documented in the top-level [README](../README.md).

**The build checks the call against the diagram**, so a call is not free text:

- The first digit is a back number from the formation's `backs` map, so it has to be one
  the formation actually defines.
- The second digit is the hole. 0 is straight over the center; from there they count
  outward, even right and odd left. The generator measures where that back's path crosses the line of scrimmage and
  fails the build if it does not land in the hole the call names.
- **The play word is what happens to the ball**, and the hole is what the line does
  about it. A numbered run has to say this word, or `Fake` plus this word:

  | Hole | Where | Word | Blocking |
  |---|---|---|---|
  | **0** | over the center | Handoff | Smash |
  | **2 / 3** | center–guard | Handoff | Smash |
  | **4 / 5** | guard–tackle | Handoff | Dive |
  | **6 / 7** | tackle–end | Handoff | Power |
  | **8 / 9** | outside the end | Toss | Toss |

  Smash, Dive and Power are three names for one event as far as the boy carrying it is
  concerned, so the huddle says **Handoff** and the digits say which. The last column
  is the scheme the play still fills, and `HOLE_WORD` and `HOLE_SCHEME` in
  `blocking.py` are the two halves of that: `call_words()` is what the call may say,
  `scheme_for_call()` is what the line runs.

  **There is no 1 hole.** The middle is one hole, not two, and `--check` rejects
  a call that names 1 by name rather than failing on geometry.

  **Sweep** is who, not a hole: the quarterback at 8/9 is `18 Sweep` / `19 Sweep`, and
  the three letters are `X Sweep Right`, `Y Sweep Left` and `Z Sweep Left`. A back at
  8/9 is a Toss. Digits name backs, never letters — Wishbone's 4 is its right halfback,
  so `49 Toss` is Toss. So `36 Handoff` is right, `36 Power` fails because Power is the
  scheme and not the call, and `18 Toss` fails because the quarterback sweeping is
  Sweep.

  **A pass opts out of the hole table**, because its word is a route and a route
  is not a gap: `Y Slant Pass Right`, `38 Quick Pass`, `38 Toss Pass`. Only the word
  is free — where a pass carries digits they are checked against the diagram like any
  other call, and a letter pass still ends with its direction.

The **hole** is the blocking scheme. `36 Handoff` fills Power because 6 is the C gap;
`32 Handoff` fills Smash; `18 Sweep` fills Sweep; a dropback — `Y Slant Pass Right` —
fills Protect. Hole 0, straight over the center, is Smash too — there is just no play in the
book there yet.

That means the digits describe **the back the first digit names**, not necessarily the
ball carrier. On a play-action pass they follow the quarterback's path, while
`ball_carrier` is the receiver he throws to, which is a different thing.

Inventing a nickname instead of a call defeats the point of having a language, and now
also fails `--check`.

**Those are the only two shapes.** `{back}{hole} {word}` for a back,
`{letter} {word} {Left|Right}` for X, Y or Z. There is no third: a call that fits
neither — a nickname, a digit the formation's `backs` does not define, a letter that is
not one of the three, a letter call missing its direction or pointing the wrong way —
fails `--check`.

**Wildcat puts two words in front of the play.** `Wildcat 3 Z 1 Right 38 Sweep`:
`Wildcat 2` or `Wildcat 3` is who takes the snap (the fullback or the tailback, straight
behind the center), `Z 1 Right` / `Z 1 Left` is where the Z and the quarterback -- the
1 -- line up side by side as wings, and then the ordinary `{back}{hole} {word}`.
`Wildcat Z 3 1 Right Z Sweep Right` gives the snap to the Z instead: the wings are then
the tailback and the quarterback (`3 1`), and the play is the Z's letter call. The
formation's `snap_backs` turns the checks on: the snap number has to be the back behind
the center and the back carrying it, and `Z 1` has to have the quarterback beside the Z
on that side. Its `sweep_backs` makes the 2 and the 3 at 8/9 a Sweep, not a Toss,
because in Wildcat the man sweeping is the man who took the snap. When the fullback
carries, the tailback takes the lead role -- `play_roles()` in `blocking.py`.

**Every formation is checked for legality** (`formation_legality()` in `render.py`,
held by `test_formations.py`): exactly seven on the line, the man on each end of it in
`eligible`, the five inside him not -- for the formation and for every play that moves
somebody in it.

Formations carry an `order` field, which matches the play numbers: I Formation (1–16)
first, Wildcat (71–76) last. It sets the sequence everywhere.

### Name the scheme. Write the paths that are the play.

A play does not list eleven blocking verbs. It names the family, and the generator
fills the line, the Z and the lead from `SCHEMES` in `generator/blocking.py`:

```json
{
  "scheme": "Power",
  "ball_carrier": "TB",
  "assignments": {
    "QB": { "rule": "Open right. Hand to the TB. Fake the boot.",
            "type": "fake", "path": [[1.2, -0.5], [4.6, -1.6]] },
    "TB": { "rule": "Take the handoff. Run outside the RT.",
            "type": "run", "path": [[1.2, 1.5], [3.4, 5.6]] }
  }
}
```

Roles, not position keys, so I Formation, Split Formation and the next formation all
get the same Power: playside end takes the end man, the Z screens the corner, and the
playside back leads. A stacked I always leads with the fullback, whichever way the play
goes. A **split** backfield leads with whichever back is on the playside — the FB going
right, the TB going left.

**Stacked or split is read off the alignment, never off the names.** Both shapes use
the keys `FB` and `TB`; what separates them is whether the two backs are one behind the
other or one either side of the ball. Do not reintroduce `LH` and `RH` for a split
backfield in order to tell the generator which is which. The digit already says the
side — 2 is even and lines up right, 3 is odd and lines up left — and a second set of
initials saying the same thing is one more thing a nine-year-old has to learn.
(`LH` and `RH` remain for the Wishbone, whose 3 and 4 do not follow that rule.)

**The five interior linemen are not in this table**, because a scheme no longer has a
line. They block GOD on every run — `playside_t`, `playside_g`, `center`, `backside_g`
and `backside_t` are all `{"block": "god"}` in every template, and `test_schemes.py`
fails a scheme that says anything else. What is left below is the only part of the front
a play actually changes.

| Scheme | Playside end | Z | Lead | Where |
|---|---|---|---|---|
| **Smash** | base inside | screen | through the hole | the center and the A gap (0, 2/3) |
| **Dive** | base inside | screen | through the hole | B-gap (4/5) |
| **Power** | kick | screen | through the hole | C-gap (6/7) |
| **Toss** | base inside | screen | force man | outside the tight end (8/9) |
| **Sweep** | base inside | screen | force man | 8/9, QB, X, Y or Z |

Smash and Dive are now identical templates. They used to differ on which uncovered
lineman climbed; GOD reads that off the front instead of being told, and they stay two
words because they are two different holes.
| **Protect** | protect | screen | protect | dropback pass |

A leftover back the scheme does not name stays on the play — the trailing
halfback who also leads on a tight-end sweep, a `note` on the toss lead. A
tight-end sweep is still Sweep: the backside end is gone, so the backside
tackle cuts off instead of blocking down.

Do not restate a scheme verb on the play. `--check` rejects a Power whose
playside end cuts off, because that is Smash. A `note` with no verb is merged
onto the scheme job.

A dropback to an end is `{letter} {route} {Left|Right}` (`Y Slant Pass Right`) and
scheme **Protect**. The
digits are the receiver and where he crosses the line; the word is his route, which is
why the hole table does not apply to it. Play-action takes the run's scheme and its
digits; `ball_carrier` is the receiver.

### Blocking intents

What the scheme fills, and what a leftover back writes, is **a verb, not a
sentence**:

```json
"RT": { "block": "god" },
"Z":  { "block": "screen" },
"FB": { "block": "lead" },
"Y": { "block": "kick", "note": "Do not let him outside." }
```

`generator/blocking.py` resolves that against a real defensive front and produces both
the sentence on the card and the line on the diagram. That is what lets every play in
the book be drawn against the **4-4**, the **5-3** and the **5-4-2** without anybody
typing three versions of it — and it is why a blocker no longer has a `rule` or a
`path`. He has a job; where the job puts him is the front's business.

| Verb | The job | Options |
|---|---|---|
| `god` | **Gap, On, Down** — the inside gap first, then the man on you, then the nearest linebacker. Every interior lineman, every run. The only verb that is given our own alignment, because the gap it starts with is the space between this blocker and the man inside him, which no front can tell it. | |
| `base` | Drive the man over you. Falls back to `down` if nobody is over him. | `drive`: `back` (default), `out`, `in` |
| `down` | The first defender on or inside you. The bread-and-butter block. | |
| `reach` | Get your head across the playside shoulder of the man in the playside gap. Climbs instead if that gap is empty. | |
| `double` | Uncovered? Help inside, then climb. **Covered? He is yours** — the verb resolves to a base block by itself. | `target`: which linebacker to climb to |
| `climb` | Straight past the line to a linebacker. | `target` |
| `release` | Leave the man being kicked out alone and take a linebacker. The end man on a kick-out play. Defaults to `outside`, which is the whole adjustment between a three- and a four-linebacker front. | `target` |
| `cutoff` | The backside. Nobody chases this from behind. | |
| `kick` | Take the edge defender; the ball runs inside the block. Reads his alignment for the words: a kick-out when he is head up or wider, a down block when he is in the gap inside (the 5-3). | |
| `lead` | Through the hole, first defender who shows — aimed at the **hole**, not at a man, because "whoever shows" is not somebody you can pick before the snap. | `target: force` only, which instead names the man outside our end |
| `hinge` | Protect the side the quarterback ends up on. | |
| `wedge` | Shoulder to shoulder and push. Nobody picks a man. | |
| `screen` | Get in a defensive back's way and stay there. | |
| `decoy` | Sell a fake. **Keeps its hand-drawn `path`** — the lie copies another play's path, which is not derivable from the defence. Give it `sell`. | `sell`, `path` |
| `protect` | Pass block. A lineman steps back and sets; a back beside a shotgun quarterback steps up and out to pick up the rush. Nobody picks a man before the snap. | |
| `man` | Block the defender the coach names. **Only under `fronts`**, because a label means a man in one front. `help` adds a first stop on another man; `via` is waypoints to get round somebody first, with `how` saying so in words; `with` is the position key of the teammate on the same man, for a double team (`"with": "TB"` reads "Double the ROLB with the TB."). | `man`, `help`, `via`, `how`, `with` |

`target` names a linebacker by job: `playside` (the innermost one actually on the
playside — the man who fills the hole), `middle`, `backside` or `outside`. **They are
not always four different men.** Only the 5-3 has a linebacker standing on the ball; in
the 4-4 and the 5-4-2 `middle` breaks the tie toward the play and lands on the same body
`playside` does. That is correct — he is the man who makes the tackle — but it means two
blockers given `middle` and `playside` can end up on one defender, which is what
`--audit` is for.

`lead` is the exception: it accepts only `target: force`, and the build rejects any
other value rather than accepting one it would ignore.

**Verbs read the line of scrimmage, so give line verbs to linemen.** `base`, `down`,
`reach`, `double`, `climb` and `cutoff` open by saying who is lined up over the blocker.
A player who starts more than a yard behind the line has nobody over him, so that clause
is dropped for him automatically — but the verb is still a lineman's verb, and a back is
almost always better served by `lead`, `kick`, `hinge` or `decoy`.

### `fronts` — who blocks whom against one front

When the coach has decided the blocks against a particular front, write them under
`fronts`, keyed by the front's id. They replace the play's own assignments for that front
only; every other front still works its blocks out from the intents above.

```json
"fronts": {
  "4-4": {
    "C":  { "block": "man", "man": "S", "help": "RT" },
    "RH": { "block": "man", "man": "R", "how": "Bubble around the Y",
            "via": [[3.4, 2.0], [3.6, 4.2]] }
  }
}
```

The build rejects a front that does not exist, a position the formation does not have, and
a `man` or `help` who is not standing in that front.

### Nobody pulls

There is no `pull` verb and there is not meant to be one. A pulling guard asks an
eight-year-old to leave the only spot he has learned, run flat behind two bodies he
cannot see over, and arrive somewhere before a linebacker does — and when he is a
half-count late, which he is, the hole he vacated is the hole the play was going to.
The build rejects one by name.

Every job a puller used to do belongs to somebody who was already standing there: the
**playside end takes the end man** (`kick` on Power, `base` inside on everything else),
**a back leads through the hole** (`lead`), and the **five inside them block GOD**.

One thing GOD does not reach, said plainly rather than papered over: on the six
end-arounds the ball carrier IS the backside end, so the man who would have blocked the
backside defensive end is carrying the ball, and no interior lineman's progression sends
anybody to him. Eighteen of the hundred and thirty-two run cards leave that end free. It
used to be covered by pulling the backside tackle off his rule and onto a cutoff — an
exception on exactly the plays a boy is least likely to have rehearsed, which is the
kind of thing GOD exists to delete.

### `fakes` — what a play-action pass is pretending to be

```json
{ "id": "i-power-boot-l", "type": "pass", "fakes": "i-power-r", ... }
```

A play-action pass takes its **blocking side and hole from the run it names**, not from
the direction the quarterback finishes in. Without that, "playside" meant the boot, and
every side-sensitive rule on the line came out backwards — the fake blocked the mirror
image of the run it was selling, on ten of the twelve passes in the book. A pass that
fakes nothing — a quick throw out of the shotgun — leaves `fakes` out and gives its
`direction` instead; `--check` rejects a pass with neither.

`test_blocking.py` then holds it honest: where the pass and the run give a lineman the
**same verb**, it has to resolve to the **same block**. They are allowed to differ where
the verbs differ — the boot-side tackle hinges and the centre cuts off, because somebody
has to protect a quarterback the run never had — but one verb coming out two ways means
the side is wrong again.

**A play-action pass must block exactly like the run it fakes.** Eight of them were
selling a pulling guard after the runs stopped pulling, which is a fake advertising a
play the defence has never been shown. If you change how a run blocks, change its boot
and its waggle in the same commit.

**Keep it to about fifteen words.** The verb writes a short sentence on purpose; a note
that doubles it undoes the point. If the note restates the verb, delete it.

**`note` is for the one thing this play adds** and nothing else. If the note restates
what the verb already says, delete it. Most blockers need no note at all.

**Ball carriers, fakes, routes and motion keep their `rule`, `type` and `path`**, because
none of those depend on where the defence lines up. Only blocking is resolved.

### Read all three before you commit an intent

```
python generator/preview.py i-power-r          # all three fronts, side by side
python generator/preview.py --formation i-form --audit
python generator/test_schemes.py               # templates, role mapping, fill
```

`--audit` is the one that catches a badly chosen verb: it flags a defender on the
playside nobody blocks, and three blockers arriving on the same man. A verb that reads
well against the 5-3 and leaves an outside linebacker unblocked against the 4-4 is the
exact bug this whole system exists to prevent, and it is invisible unless you look.

## Every left-handed play is written by hand

No formation is symmetric — the Z is split to the right on every snap, so flipping
a play would flip his path and leave him aligned on the same side. There is no
`mirror_of` and no mirroring machinery; a left-handed play is its own file.

A left-handed play that leaves the Z on the right is a different play, a blocker short
on the side the ball goes, and `--audit` will tell you so.

**A play that moves the Z says so in its call.** `I Formation Z Left 37 Handoff` and
`Split Formation Z Left 29 Toss` both do, each mirroring its right-hand play so the Z is out
there on the side the ball goes. Use `alignment` to move him and name his side in the
call; a play that moves somebody silently is a play nobody can call.

## House style for rules

`generator/test_assignments.py` enforces these:

- **An assignment is a short command, 13 words at most.** "Take the handoff. Run outside
  the RT." It is read to an eight-year-old.
- **Call a man by the letters on the diagram**: QB, FB, TB, X, Y, Z, RT, ROLB. Never "the
  tailback", "the tight end" or "the slot". One man, one name.
- **At most three coaching points, 20 words each.** They are for the coach: when to call
  it, what to drill.
- **The left play says exactly what the right play says, mirrored.**

Every blocker's sentence is written once, in `blocking.py`. Change it there and all the
cards change.

## Before adding a formation or a play

The system is the seven-man line (`X` … `Y`), a quarterback, and a
backfield of either a stacked I (`FB` + `TB`, one behind the other), split backs
(`FB` + `TB`, one either side of the ball — Split Formation and Shotgun),
Wishbone (`FB` + `LH` + `RH`), or Trips (`FB` alone behind the
quarterback, `TB` and `Z` either side of the wide end). The `Z` is the split man when the
look has one; Wishbone does not, so it simply has nobody screening the corner and
the call has no Z phrase at all. Trips names the wide side (`Trips Right` /
`Trips Left`) and moves the end, `TB` and `Z` together. A new formation that keeps
those keys drops in: give it `formation.json`
(alignment, `backs`) and plays that name a scheme and write
the paths. Power in the new look is `"scheme": "Power"` plus the handoff —
not eleven new verbs.

A new play in an existing formation is the same: `scheme`, `call`, the carrier's
path, leftover backs if the family does not name them. Hole 0 — straight over
the center, and Smash like the A gap either side of it — is empty; use that
number when that is where the ball goes.

Check it against [RULES.md](../RULES.md). The league mandates a minimum of three
linebackers and bans blitzing at this age, caps the defensive line at six, and requires
seven on the line of scrimmage. Put the seven-on-the-line check in the formation's
`coaching_notes` the way the existing ones do.
