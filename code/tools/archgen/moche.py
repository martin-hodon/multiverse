#!/usr/bin/env python3
"""A MOCHE PYRAMID OF ADOBE, after the Huaca de la Luna (Moche valley, Peru, about 600): assets/architecture/huaca-de-la-luna.json, and its
friezes as patterns (painted/moche ...).

MEASURED (published excavations): the main platform about 95 by 85 m; its north front in seven stepped registers over a walled plaza, each with its own painted relief, the
order of their subjects from below -- warriors with prisoners, men hand in hand, spiders with a knife and a head, twin-headed sea beings with fish, the fox-eared
dragon with a head, a great serpent, the mountain god with knife and head; the long ramp up the plaza's east side; the patio on top with its rhombs and the god's face; the room with the
crowded mural in the plaza's corner. ESTIMATED: heights (the registers 3 m each, 21 to the top), walls and roofs on top, every figure's drawing. EASED: the
plaza is 66 m deep here, not 175.

x east, z south (the painted front looks north), metres.
    python3 code/tools/archgen/moche.py
"""
import math
from ancient import C, L, P, PI, Place, Q, R
from kit import Doc, r4
from meshkit import Mesh, Solid
from paintkit import add_patterns

# ------------------------------------------------------------------------------------------------ THE FRIEZES, drawn: 0 white, 1 red, 2 yellow, 3 black, 4 blue grey
PAL = ["#e5dac0", "#a63a26", "#d79c33", "#2b2522", "#7b93a0", "#c98c62"]
def face(x, y, r, skin=5): return [C(r, x, y, skin), C(r * .26, x - r * .4, y + r * .2, 0), C(r * .26, x + r * .4, y + r * .2, 0), C(r * .12, x - r * .4, y + r * .2, 3), C(r * .12, x + r * .4, y + r * .2, 3), R(r * .9, r * .3, x, y - r * .45, 0), R(r * .9, r * .07, x, y - r * .45, 3)]
def knife(x, y): return [R(.05, .5, x, y - .1, 3), P(0, (x - .2, y + .2), (x + .2, y + .2), (x + .12, y + .42), (x - .12, y + .42))]


def warrior(x, f=2, club=True):
    """a man walking to the left, club on his shoulder"""
    return [R(.16, .6, x - .12, -.85, 5, 12), R(.16, .6, x + .16, -.85, 5, -14), P(f, (x - .3, -.6), (x + .32, -.6), (x + .24, .3), (x - .22, .3)), R(.56, .09, x, -.5, 0), C(.24, x - .03, .52, 5), C(.05, x - .14, .57, 3), P(1 if f != 1 else 2, (x - .3, .68), (x + .28, .68), (x + .02, 1.18)), R(.1, .5, x - .3, .0, 5, 40),
            *([R(.07, 1.3, x + .42, .2, 0, -24), P(0, (x + .6, .72), (x + .82, .66), (x + .78, 1.05))] if club else [L(3, .05, (x - .3, -.1), (x - .6, .2), (x - .9, .25)) ])]


def prisoner(x): return [R(.14, .6, x - .1, -.85, 5, 10), R(.14, .6, x + .14, -.85, 5, -10), R(.42, .95, x, -.12, 5), C(.24, x, .56, 5), C(.05, x - .12, .6, 3), R(.34, .1, x + .12, .74, 3), L(0, .06, (x - .1, .33), (x - .5, .2), (x - .95, .35))]


W, H = 4.0, 2.6
def dancer(x, f): return [R(.16, .55, x - .16, -.85, 5), R(.16, .55, x + .16, -.85, 5), P(f, (x - .42, -.62), (x + .42, -.62), (x + .3, .32), (x - .3, .32)), R(.84, .1, x, -.55, 0), R(1.34, .13, x, .1, 5), *face(x, .58, .26), P(2 if f == 1 else 1, (x - .36, .78), (x + .36, .78), (x + .22, 1.12), (x - .22, 1.12))]
def spider(x):
    return [*[L(3, .075, (x + s * .25, -.05 + .14 * k), (x + s * (.62 + .05 * k), .15 + .22 * k), (x + s * (.85 + .05 * (k % 2)), -.55 + .4 * k)) for s in (-1, 1) for k in range(4)], C(.44, x, -.2, 2), C(.32, x, -.2, 1), C(.13, x, -.2, 0), *face(x, .42, .27, 2), *knife(x + .95, -.55), *face(x - .95, -.85, .2), R(.05, .3, x - .95, -.5, 3)]
def twins(x): return [R(.9, .5, x, -.15, 2), R(.16, .6, x - .25, -.68, 5), R(.16, .6, x + .25, -.68, 5), R(.7, .2, x, .2, 1), *face(x - .42, .5, .24), *face(x + .42, .5, .24), P(4, (x - .7, .74), (x + .7, .74), (x + .5, 1.05), (x - .5, 1.05)), *[q for s in (-1, 1) for q in (R(.35, .1, x + s * .6, -.1, 5), {"shape": "ellipse", "rx": .13, "ry": .36, "at": [r4(x + s * .86), -.35], "fill": 4}, P(4, (x + s * .86 - .14, -.85), (x + s * .86 + .14, -.85), (x + s * .86, -.62)))]]
def dragon(x): return [L(2, .34, (x - 1.0, -.2), (x - .3, .1), (x + .4, -.2), (x + 1.1, .25)), L(1, .1, (x - 1.0, -.2), (x - .3, .1), (x + .4, -.2), (x + 1.1, .25)), *[R(.12, .5, x + u, -.62, 2, 8) for u in (-.75, -.35, .35, .75)], C(.34, x - 1.15, .05, 2), C(.1, x - 1.25, .15, 0), C(.05, x - 1.25, .15, 3), P(1, (x - 1.15, .32), (x - .85, .32), (x - .95, .75)), R(.4, .13, x - 1.4, -.13, 0), *face(x - 1.62, -.62, .2), L(2, .1, (x + 1.1, .25), (x + 1.45, .7), (x + 1.15, .95))]
def god(x): return [*[L(4 if k % 2 else 2, .1, (x + .5 * math.cos(a), .1 + .5 * math.sin(a)), (x + .8 * math.cos(a + .25), .1 + .8 * math.sin(a + .25)), (x + 1.02 * math.cos(a), .1 + 1.02 * math.sin(a))) for k, a in enumerate(PI * 2 * i / 14 for i in range(14))], C(.62, x, .1, 1), C(.5, x, .1, 2), *face(x, .12, .42, 2), P(0, (x - .24, -.02), (x - .14, -.02), (x - .19, -.25)), P(0, (x + .24, -.02), (x + .14, -.02), (x + .19, -.25)), *knife(x + 1.3, -.4), *face(x - 1.35, -.5, .22)]
edge = lambda f, g: [R(W + 1, .12, 0, H / 2 - .06, f), R(W + 1, .12, 0, -H / 2 + .06, f), R(W + 1, .05, 0, H / 2 - .16, g), R(W + 1, .05, 0, -H / 2 + .16, g)]
serp = [(-2 + 4 * i / 16, .42 * math.sin(2 * PI * i / 8)) for i in range(-2, 19)]
FR = {"warriors": (0, [*warrior(-1.4, 2), *warrior(.0, 1), *prisoner(1.45)]), "dancers": (2, [q for i in range(3) for q in dancer(-1.333 + 1.3333 * i, (1, 0, 4)[i])]), "spiders": (1, [*spider(0)]), "twins": (0, [*twins(-1), *twins(1)]),
      "dragon": (4, [*dragon(.3)]), "serpent": (1, [L(2, .5, *serp), L(3, .3, *serp), *[C(.1, -2 + 4 * i / 16, .42 * math.sin(2 * PI * i / 8), 0) for i in range(17)]]), "god": (0, [*god(0)])}
pats = {f"moche {k}": {"size": [W, H], "res": 1024, "palette": PAL, "ground": g, "_about": f"the Huaca de la Luna's front, a register of its painted relief: {k}", "layers": [*edge(1 if g != 1 else 2, 3), *ly]} for k, (g, ly) in FR.items()}
rh = lambda s, f: P(f, (0, s), (s, 0), (0, -s), (-s, 0))
pats["moche rhombs"] = {"size": [2.2, 2.2], "res": 768, "palette": PAL, "ground": 1, "_about": "the patio's wall: the god's face in a rhomb, his hair running out in waves that end in birds' heads",
                        "layers": [*[{**rh(.55, 2), "at": [x, y]} for x in (-1.1, 1.1) for y in (-1.1, 1.1)], *[{**rh(.4, 4), "at": [x, y]} for x in (-1.1, 1.1) for y in (-1.1, 1.1)], rh(1.02, 0), rh(.92, 3), rh(.84, 2), *[L(0, .05, (.38 * math.cos(a), .38 * math.sin(a)), (.5 * math.cos(a + .2), .5 * math.sin(a + .2)), (.62 * math.cos(a), .62 * math.sin(a))) for a in (PI / 4 * i for i in range(8))], C(.36, 0, 0, 1), *face(0, 0, .3, 0), P(3, (-.16, -.1), (-.08, -.1), (-.12, -.24)), P(3, (.16, -.1), (.08, -.1), (.12, -.24))]}
add_patterns("painted", pats)

# ------------------------------------------------------------------------------------------------ THE PLATFORM
K = Place(Doc())
K.paint("white", "#e2d6bb", "#d5c7a8"); K.paint("red", "#a2402b", "#8c3423"); K.paint("yellow", "#cf9a3c", "#bc8830")
XW, ZD, RH, SET = 47.5, 85.0, 3.0, 1.5; names = list(FR); TOP = RH * 7
K.ground("plain", (-62, -82, 62, 98), "the desert at the foot of the white hill", "sand", top=.05)
K.ground("plaza", (-XW + 1.5, -65, 40, 0), "THE PLAZA before it, of trodden clay, where thousands stood", "clay", top=.12)
for k, n in enumerate(names):
    d = .45 * k; K.mass(f"register {n}", [(-XW + d, SET * k), (XW - d, SET * k), (XW - d, ZD - d), (-XW + d, ZD - d)], RH * k, RH * (k + 1),
                        "THE PYRAMID, of millions of adobe bricks, each gang's marked with its own sign; built over its older self again and again" if not k else None, "adobe", **({"walked": True} if k == 6 else {"flatRoof": True}))
B = SET * 6
# the ramp
RW = 7.0; rx0, rx1 = 40.0, 47.0; z0 = -66.0
K.mesh("ramp", Mesh().rings([[(x, -.3, z0), (x, .1, z0), (x, TOP, B), (x, TOP, B + 1), (x, -.3, B + 1)] for x in (rx0, rx1)]), about="THE RAMP up the plaza's side to the top, the only way", role="clay", walked=True)
for nm, x in (("west", rx0 + .25), ("east", rx1 - .25)):
    K.mesh(f"ramp parapet {nm}", Mesh().rings([[(q, .05, z0), (q, 1.1, z0), (q, TOP + 1.05, B), (q, TOP + 1.05, B + .9), (q, TOP - .05, B + .9), (q, TOP - .05, B)] for q in (x - .25, x + .25)]), role="white" if nm == "west" else "adobe")
# the plaza's walls
S = Solid(); S.add(-XW, 40, -67, -65, -.3, 5.2); S.add(-XW, -XW + 1.5, -67, 0, -.3, 5.2); S.cut(-4, 1, -69, -63, .05, 4.2)
K.add("plaza walls", S.part(), "the plaza's walls, painted within", "adobe")
# the corner room and its crowded wall
K.mass("corner dais", [(27, -12), (39.9, -12), (39.9, -.02), (27, -.02)], 0, .9, "the corner precinct, painted with stars, boats, hunts and sacrifices all together", "white", walked=True)
K.flight("corner steps", (30, -12 - 5 * .32), (30, 0), 2.4, .1, .9, run=.32, rise=.17, role="white")
K.house("corner room", (32.4, -9.0, 39.6, -1.0), .9, 2.9, .5, doors=[(3, -3.0, 1.3, 2.0)], about=None, role="adobe"); K.room("corner room inside", (32.9, -8.5, 39.1, -1.5), .9, 2.9)
K.mass("corner roof", [(32.1, -9.3), (39.9, -9.3), (39.9, -.7), (32.1, -.7)], 3.8, 4.05, role="reeds", flatRoof=True)

# ------------------------------------------------------------------------------------------------ THE TOP
def court(nm, r, h, t, gates, about=None, role="adobe"):
    """a walled court on top: gates [(x, z, width, along)]"""
    S = Solid(); S.add(r[0], r[2], r[1], r[3], TOP, TOP + h); S.cut(r[0] + t, r[2] - t, r[1] + t, r[3] - t, TOP, TOP + h)
    for x, z, w, al in gates: a, b = (w / 2, t * 2) if al == "x" else (t * 2, w / 2); S.cut(x - a, x + a, z - b, z + b, TOP, TOP + h)
    K.add(nm, S.part(), about, role)


PX0, PZ0, PX1, PZ1 = -40.0, 13.0, 30.0, 58.0
court("patio walls", (PX0, PZ0, PX1, PZ1), 3.0, 1.2, [(22, PZ0, 3.0, "x"), (-5, PZ1, 2.4, "x")], "THE PATIO on top, its walls painted over and over with the mountain god's face")
court("south court walls", (PX0, PZ1 + 2.4, PX1, ZD - 4.5), 2.6, 1.0, [(-5, PZ1 + 2.4, 2.4, "x"), (-5, ZD - 4.5, 2.4, "x")])
def canopy(nm, x0, z0, x1, z1, y, h, about=None):
    """a gabled roof of cane on posts over a dais, clubs along its ridge"""
    K.mass(f"{nm} dais", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], TOP, y, about, "red", walked=True)
    K.blocks(f"{nm} posts", .34, .34, h, [(x, y, z) for x in (x0 + .6, (x0 + x1) / 2, x1 - .6) for z in (z0 + .6, z1 - .6)], role="yellow")
    for s, z in (("front", z0 + .6), ("back", z1 - .6)): K.blocks(f"{nm} beam {s}", x1 - x0, .3, .3, [((x0 + x1) / 2, y + h, z)], role="timber")
    K.gable(f"{nm} roof", (x0 - .3, (z0 + z1) / 2), (x1 + .3, (z0 + z1) / 2), z1 - z0 - .4, y + h + .3, 32, role="reeds", over=.5)
    ry = y + h + .3 + (z1 - z0 - .4) / 2 * math.tan(math.radians(32)); K.mesh(f"{nm} clubs", Mesh().lathe([(.05, -.35), (.06, .3), (.2, .45), (.22, .7), (.05, 1.0)], 8), [(x0 + .6 + (x1 - x0 - 1.2) * i / 6, ry, (z0 + z1) / 2) for i in range(7)], "war clubs of clay along the ridge" if about else None, "yellow")
    K.flight(f"{nm} steps", ((x0 + x1) / 2, z0 - 5 * .32 if y - TOP > .6 else z0 - .9), ((x0 + x1) / 2, z1), 2.4, TOP, y, run=.32, rise=.2, role="red")
canopy("altar", -32.0, 42.0, -14.0, 52.0, TOP + 1.0, 3.0, "the throne under its roof, where the lord appeared as the god")
canopy("south altar", 4.0, 70.0, 16.0, 77.0, TOP + 1.0, 2.8)
K.thing("offerings", "items/tools/storage-jar", (-30, TOP + 1.0, 50), (-28.9, TOP + 1.0, 50.3), (-16.5, TOP + 1.0, 50.1)); K.thing("corner jars", "items/tools/storage-jar", (38.3, .9, -7.6), (37.4, .9, -7.8))
K.thing("throne", "items/furniture/bench", (-23, TOP + 1.0, 48.6, PI))
K.spots("people", (-10, .12, -30, PI), (4, .12, -22, 0), (-23, TOP + 1.0, 45, PI), (10, TOP, 25, 0), (30.5, .9, -6, Q), pose="stand")

face_ = lambda n, **kw: {"pattern": f"painted/moche {n}", "map": "face", "align": "part", "scale": r4(RH / H), "whole": True, **kw}
ADOBE = ["#a98c66", "#b79a72", "#a2845d", "#bfa47e"]
K.write("huaca-de-la-luna", "Huaca de la Luna", era="100-800", region="Peru (Moche)", railing=False,
        about=("A PYRAMID OF THE MOCHE, after the Huaca de la Luna on the desert coast of northern Peru, as it stood about 600: a platform of adobe bricks by the tens of millions, its front rising over the plaza in seven painted steps -- warriors leading naked prisoners, men hand in hand, "
               "spiders with a knife and a head, sea beings with fish, a dragon, a great serpent, and at the top the mountain god, the one who cuts off heads. A long ramp climbs to the walled patio with his face in every rhomb, and to the throne under its roof. The losers of ritual fights were sacrificed here. "
               "Every few generations the whole was bricked up and built anew over itself. Plan and the order of the friezes follow the excavations; heights, roofs and the drawing are estimated. (code/tools/archgen/moche.py)"),
        finish_about="Adobe, and clay paint in white, red, yellow, black and blue grey.", stone={"color": "#b39670", "accent": "#a0835d", "pat": "ashlar"},
        rules=[*[{"parts": [f"register {n}"], "surface": "wall", "facing": "n", **face_(n)} for n in names], {"parts": ["plaza walls"], "surface": "wall", "facing": "s", "pattern": "painted/moche dancers", "map": "face", "align": "part", "scale": 1.5},
               {"parts": ["plaza walls"], "surface": "wall", "facing": "e", "pattern": "painted/moche warriors", "map": "face", "align": "part", "scale": 1.5}, {"parts": ["plaza walls"], "surface": "wall", "facing": "n", "pattern": "stone/plaster", "palette": ["#e2d6bb", "#d5c7a8", "#ebe1ca", "#c0b08e"]},
               {"parts": ["patio walls"], "surface": "wall", "pattern": "painted/moche rhombs", "map": "face", "align": "part", "scale": r4(3.0 / 2.2)}, {"parts": ["south court walls"], "surface": "wall", "pattern": "painted/moche god", "map": "face", "align": "part"},
               {"parts": ["corner room wall"], "surface": "wall", "pattern": "painted/moche warriors", "map": "face", "align": "part", "scale": .55}, {"parts": ["ramp"], "surface": "wall", "pattern": "stone/brick", "palette": ADOBE},
               *K.rules(("sand", "stone/sand", ["#cbb187", "#bca177", "#d8c29b", "#a68c64"]), ("clay", "stone/plaster", "mud-plaster"), ("reeds", "roofs/thatch", "thatch"), ("timber", "timber/wood", "oak"), {"surface": "floor", "pattern": "stone/plaster", "palette": "mud-plaster"}, {"pattern": "stone/brick", "palette": ADOBE})])
