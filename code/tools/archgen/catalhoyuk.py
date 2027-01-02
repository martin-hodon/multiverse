#!/usr/bin/env python3
"""CATALHOYUK (the Konya plain, about 6500 BC): a block of its houses, entered by the roofs: assets/architecture/catalhoyuk.json, and its wall paintings (painted/catalhoyuk ...).

WELL KNOWN (the excavations of the 1960s and since 1993): houses of mudbrick wall to wall without streets, each with its own four walls, a main room of some 20 to 25 m2 and a narrow store beside it
behind a low doorway; the way in through the roof by a ladder on the south wall, over the oven and the hearth, whose smoke left by the same hole; raised clean platforms along the
north and the east, the dead buried under them; bulls' heads modelled in plaster, benches set with horns, red paintings; yards of midden where a house had been given up. ESTIMATED: this block's plan
(no one trench, but their usual houses), heights (2.6 m inside). EASED: the ladders are wide and not too steep, the hatches longer, the low doors 1.7 m.

x east, z south, metres.
    python3 code/tools/archgen/catalhoyuk.py
"""
import math, random
from ancient import Blockwork, C, L, P, PI, Place, Q, R
from kit import Doc, r4
from meshkit import Mesh
from paintkit import add_patterns

RED, PALE, DARK = 1, 0, 2
bull = [{"shape": "spline", "points": [[-1.2, -.1], [-1.05, .28], [-.4, .4], [.3, .34], [.85, .5], [1.1, .3], [1.3, .02], [1.1, -.06], [.85, .0], [.7, -.25], [-.2, -.3], [-.9, -.22]], "fill": RED},
        *[P(RED, (x, -.1), (x + .17, -.1), (x + .1, -.62), (x + .02, -.62)) for x in (-1.1, -.82, .45, .7)], L(RED, .07, (1.02, .4), (1.2, .68), (1.05, .86)), L(RED, .07, (.95, .42), (.85, .7), (1.0, .84)), L(RED, .05, (-1.18, .1), (-1.38, -.1), (-1.34, -.4))]
def man(x, y, s=1, lean=0): return [C(.05 * s, x, y + .22 * s, DARK), R(.07 * s, .2 * s, x, y + .07 * s, RED, lean), R(.04 * s, .2 * s, x - .05 * s, y - .1 * s, RED, 20), R(.04 * s, .2 * s, x + .05 * s, y - .1 * s, RED, -20), R(.24 * s, .03 * s, x, y + .12 * s, RED, 15), P(DARK, (x - .09 * s, y + .01), (x + .09 * s, y + .01), (x, y - .08 * s))]
PAL = ["#e9dfca", "#a2402a", "#4a332a", "#c79a5a"]
add_patterns("painted", {
    "catalhoyuk bull": {"size": [3.6, 1.5], "repeat": False, "res": 1024, "palette": PAL, "ground": 0, "_about": "a great red bull baited by little men, as on a wall at Catalhoyuk", "layers": [{"field": "cloud", "colors": [0, 3], "freq": 1.3, "amount": .25}, *bull, *[q for a in ((-1.55, .35, 1.1), (-1.5, -.35, 1), (-.7, .62, .9), (.0, .58, 1), (.45, -.6, .9), (-.35, -.55, 1), (1.55, .45, 1), (1.6, -.3, 1.1), (1.3, -.55, .8), (-1.2, .62, .8)) for q in man(*a)]]},
    "catalhoyuk kilim": {"size": [.9, .9], "res": 512, "palette": PAL, "ground": 0, "_about": "red geometric painting, like a woven cloth", "layers": [*[{**P(RED, (0, s * .2), (.2, 0), (0, -s * .2), (-.2, 0)), "at": [x, 0]} for x in (-.225, .225) for s in (1,)], *[{**P(PALE, (0, .1), (.1, 0), (0, -.1), (-.1, 0)), "at": [x, 0]} for x in (-.225, .225)], R(1, .035, 0, .27, DARK), R(1, .035, 0, -.27, DARK), {"shape": "zigzag", "amp": .05, "n": 6, "w": .05, "at": [0, .36], "fill": RED}, {"shape": "zigzag", "amp": .05, "n": 6, "w": .05, "at": [0, -.36], "fill": RED}]},
    "catalhoyuk hands": {"size": [1.2, .6], "res": 512, "palette": PAL, "ground": 0, "_about": "rows of red hands printed on plaster", "layers": [q for i in range(4) for j in range(2) for x, y in ((-.45 + .3 * i + .07 * j, -.15 + .3 * j),) for q in (C(.045, x, y - .04, RED), *[R(.017, .09, x + .022 * (k - 1.5), y + .04, RED, -8 * (k - 1.5)) for k in range(4)], R(.017, .07, x + .055, y - .03, RED, -50))]},
})

K = Place(Doc()); RND = random.Random(6500)
K.paint("red", "#9f3d29", "#8a3322"); K.paint("horn", "#8d7a5f", "#6d5c46")
T, HI, RF = .42, 2.6, .4                                # walls, the height inside, the roof's thickness
S = Blockwork(); X0, X1 = -17.0, 17.0
K.ground("plain", (X0 - 9, -25, X1 + 9, 24), "the trodden ground at the foot of the mound", "earth")
ROWS = [(-16.0, -8.6, 1.5, (-17, -9.4, -2.6, 5.2, 11.0, 17)), (-8.6, -1.4, 1.1, (-17, -11.2, -3.6, 3.2, 9.6, 17)), (-1.4, 5.6, .55, (-17, -9.8, -1.8, 4.6, 10.6, 17)), (5.6, 12.4, .08, (-17, -10.4, -4.2, 3.4, 10.2, 17))]
BULLS = ((1, 1), (2, 2))                                # the two houses with the great painting
YARD = {(1, 3), (2, 0)}                                 # houses given up: open yards now, full of midden
IT = {k: [] for k in ("storage-jar", "basket", "quern", "cooking-pot", "sack-standing")}; horns, heads, bins, hearths, paints, posts, reds, beams, mats = [], [], [], [], [], [], [], [], []


def house(i, j, rect, y, flip):
    """one house: its main room, its store, the ladder on the south wall, oven, hearth, platforms"""
    x0, z0, x1, z1 = rect; nm = f"house {i * 5 + j + 1}"; top = y + HI + RF; a, b, c, d = x0 + T, z0 + T, x1 - T, z1 - T; st = 1.45 if x1 - x0 > 6.5 else 1.15
    f = (lambda u: a + u) if not flip else (lambda u: c - u); W_, D_ = c - a, d - b; M = W_ - st - .3                 # (u from the store's far side: the store is 0 .. st)
    box = lambda u0, u1, v0, v1, y0, y1: (min(f(u0), f(u1)), max(f(u0), f(u1)), b + v0, b + v1, y0, y1)
    S.cut(a, c, b, d, y, top - RF); S.add(*box(st, st + .3, 0, D_, y, top - RF)); S.cut(*box(st - .2, st + .5, D_ * .5, D_ * .5 + .95, y, y + 1.7))
    n = 13; run = .22; u1 = W_ - .35; u0 = u1 - n * run                                                             # the ladder runs up away from the store, on the south wall
    S.cut(*box(u0 + .45, u1 + .1, D_ - .98, D_ - .02, y, top + 1))
    K.ladder(f"{nm} ladder", (f(u0), d - .5), (f(u1), d - .5), y, top, w=.84)
    for (p, q, r, s, h) in ((W_ - 1.75, W_, 0, 2.0, .26), (st + .3, st + 2.0, 0, 1.45, .2), (W_ - 1.3, W_, 2.0, D_ - 2.3, .14)): S.add(*box(p, q, r, s, y, y + h))
    S.add(*box(W_ - 1.75, W_ - 1.4, 2.0, 2.45, y, y + .62))                                                          # the bench set with horns
    for k in range(3): horns.append((f(W_ - 1.575), y + .6, b + 2.08 + .14 * k, 0))
    ov = (f(W_ - .62), y, d - 1.72); ovens.append((*ov, PI)); hearths.append((f(W_ - 1.95), y, d - 1.75))
    for u, v in ((W_ - .09, 2.0), (st + .39, 1.45), (W_ - .09, D_ - 2.3)): posts.append((f(u), y, b + v))
    reds.append((f(W_ - .875), y + .26, b + 1.97))
    fc = -Q if not flip else Q                                                                                     # (looking off the east wall, into the room)
    if (i + j) % 2 == 0 and (i, j) not in BULLS: heads.append((f((st + .3 + W_ - 1.75) / 2 + .2), y + 1.35, b + .0, 0))
    if (i, j) in BULLS: paints.append(("bull", (st + .3 + W_) / 2, y + .75, b, f))
    elif (i + j) % 3 == 1: paints.append(("kilim", None, y + .7, (a if flip else c, b + 2.0, D_ - 4.3), fc))
    elif (i + j) % 3 == 2: paints.append(("hands", None, y + .8, (a if flip else c, b + 2.0, D_ - 4.3), fc))
    for k in range(2 + (i + j) % 2): bins.append((f(.42), y, b + .5 + .85 * k))
    IT["storage-jar"].append((f(.35), y, d - .5)); IT["sack-standing"].append((f(.45), y, d - 1.3)); IT["quern"].append((f(st + .85), y, d - 2.3 + .2, .6)); IT["cooking-pot"].append((f(W_ - 1.95), y + .1, d - 1.2)); IT["basket"].append((f(st + .75), y, b + 1.95))
    mats.append((f(W_ - .87), y + .26, b + 1.0))
    K.room(f"{nm} main room", (min(f(st + .3), f(W_)), b, max(f(st + .3), f(W_)), d), y, HI); K.room(f"{nm} store", (min(f(0), f(st)), b, max(f(0), f(st)), d), y, HI)
    for k in range(int((x1 - x0 - .8) / .95)): beams.append((x0 + .7 + .95 * k, y + HI - .17, (z0 + z1) / 2, z1 - z0, i))
    return top


ovens = []; tops = {}
for i, (za, zb, y, xs) in enumerate(ROWS):
    for j in range(5):
        r = (xs[j], za, xs[j + 1], zb); yy = y + (.0 if i == 3 else RND.choice((0, .06, .12)))
        if (i, j) in YARD: S.add(r[0], r[2], r[1], r[3], -.3, yy + .15); S.add(r[0], r[2], r[1], r[3], -.3, yy + 1.0); S.cut(r[0] + .3, r[2] - .3, r[1] + .3, r[3] - .3, yy + .15, 9); tops[i, j] = (yy + .15, r); continue
        S.add(r[0], r[2], r[1], r[3], -.3, yy + HI + RF); tops[i, j] = (house(i, j, r, yy, (i + j) % 2 == 1), r)
K.add("houses", S.part(walked=True), "THE HOUSES, wall against wall; their roofs are the only streets", "mud"); K.D.first(["plain", "houses"])
# ways: from the plain to the roofs, and down into the yards
h, r = tops[3, 2]; K.ladder("way up", (r[0] + 2.0, r[3] + .05 + 14 * .22), (r[0] + 2.0, r[3]), .08, h, w=1.0)
K.D.parts["way up"]["_about"] = "the ladder from the plain to the roofs, drawn up in time of danger"
h, r = tops[0, 1]; n = math.ceil((h - .08) / .235); K.ladder("north way up", (r[0] + 3.0, r[1] - .05 - n * .22), (r[0] + 3.0, r[1]), .08, h, w=1.0)
for (i, j), (k, l) in (((1, 3), (0, 3)), ((2, 0), (1, 0))):
    y, r = tops[i, j]; h = tops[k, l][0]; n = math.ceil((h - y) / .235); K.ladder(f"yard ladder {k + 1}", (r[0] + 1.2, r[1] + .05 + n * .22), (r[0] + 1.2, r[1]), y, h, w=.9)
    K.mesh(f"midden {k + 1}", Mesh().lathe([(2.1, 0), (1.6, .35), (.9, .6), (0, .7)], 11), [((r[0] + r[2]) / 2 + .8, y - .02, (r[1] + r[3]) / 2 + .7, k)], "ashes, bones and broken things, thrown where a house had been" if k == 0 else None, "ash", walked=True)
# what stands in the rooms
ov = Mesh().lathe([(.56, 0), (.56, .3), (.46, .55), (.25, .72), (0, .77)], 14)
K.mesh("ovens", ov, ovens, "the ovens, under the hole in the roof", "clay"); K.blocks("oven mouths", .36, .04, .3, [(x, y + .06, z - .545, 0) for x, y, z, _ in ovens], role="dark")
K.mesh("hearths", Mesh().box(0, -.36, .8, .09, 0, .13).box(0, .36, .8, .09, 0, .13).box(-.36, 0, .09, .63, 0, .13).box(.36, 0, .09, .63, 0, .13), hearths, "the hearths, kerbed with clay", "clay"); K.fire("fires", *[(x, y + .02, z) for x, y, z in hearths], r=.2, h=.3)
K.mesh("grain bins", Mesh().box(0, -.36, .74, .07, 0, .85).box(0, .36, .74, .07, 0, .85).box(.335, 0, .07, .65, 0, .85).box(-.02, 0, .64, .65, 0, .55), bins, "bins of clay for the grain", "clay")
K.blocks("posts", .2, .3, HI - .02, [p for p in posts], "timber posts against the walls, plastered and painted red", "red")
K.blocks("platform edges", 1.77, .09, .03, reds, role="red")
K.blocks("sleeping mats", .8, 1.7, .05, mats, "mats to sleep on", "reeds")
def horn(M, s, x=0, y=0, z=0, k=1.0):
    pts = [(.1, 0, 0, .055), (.3, .02, .02, .05), (.47, .14, .05, .038), (.5, .32, .09, .022), (.43, .46, .12, .006)]
    return M.rings([[(x + s * k * (u - r * .6 * math.sin(a) * (1 if i > 1 else .2)), y + k * (v + r * math.cos(a)), z + k * (w + r * math.sin(a + 0) )) for a in (PI / 3 * q for q in range(6))] for i, (u, v, w, r) in enumerate(pts)])
H = Mesh(); [horn(H, s, y=.02) for s in (-1, 1)]; H.box(0, 0, .24, .12, -.02, .1)
K.mesh("bench horns", H, [(x, y, z, 0) for x, y, z, _ in horns], "horn cores of wild bulls set along a bench", "horn")
B = Mesh().rings([[(u * w, oy + v * h_, z) for u, v in ((-1, .1), (-.6, 1), (.6, 1), (1, .1), (.6, -1), (-.6, -1))] for z, w, h_, oy in ((0, .17, .22, .05), (.14, .16, .2, .02), (.28, .11, .15, -.1), (.38, .1, .11, -.2))])
K.mesh("bulls' heads", B, heads, "bulls' heads modelled in plaster on the walls", "plaster"); H = Mesh(); [horn(H, s, y=.16, z=.06, k=1.15) for s in (-1, 1)]; K.mesh("bulls' horns", H, heads, role="horn")
for k, (kind, u, y, w, f) in enumerate(paints):
    if kind == "bull": K.blocks("painting bull" if k == [p[0] for p in paints].index("bull") else "painting bull 2", 3.4, .03, 1.42, [(f(u), y, w + .015)], "the bull and the little men", "bull")
    else: x, z, l = w; s = 1 if f > 0 else -1; K.blocks(f"painting {kind} {k}", .03, r4(l), .9, [(x + s * .015, y, z + l / 2)], None, kind)
by = {}
for x, y, z, l, i in beams: by.setdefault(r4(l), []).append((x, y, z))
for k, (l, at) in enumerate(by.items()): K.blocks(f"beams {k + 1}", .15, l - .3, .18, at, "beams of oak and juniper under reeds and clay" if not k else None, "timber")
for n, at in IT.items():
    if at: K.thing(n.replace("-", " ") + "s", f"items/{'tableware' if n == 'cooking-pot' else 'tools'}/{n}", *at)
top = lambda i, j: tops[i, j][0]
K.thing("roof baskets", "items/tools/basket", (-7.2, top(3, 1), 7.2), (-12.4, top(0, 0), -14.6), (7.2, top(0, 3), -11.2)); K.thing("roof jars", "items/tools/storage-jar", (-15.9, top(3, 0), 11.4), (15.6, top(0, 4), -15.0), (1.5, top(2, 2), .0))
K.thing("roof quern", "items/tools/quern", (-7.8, top(3, 1), 8.6)); K.blocks("drying mats", 1.6, 1.1, .03, [(-8.5, top(3, 1), 10.9, .1), (6.6, top(3, 3), 7.4, .3), (-6.5, top(0, 1), -14.2, 1.2)], "mats of reed with grain put out to dry", "reeds")
K.spots("people", (-6.9, top(3, 1), 8.6, -Q), (1.0, top(3, 2), 10.9, PI), (12.5, top(0, 4), -10, 0), (0, .08, 17.5, 0), pose="stand")

MUD = ["#b39b78", "#a58d6b", "#c0a985", "#8f7859"]; PL = ["#ece3d0", "#e0d5be", "#f3ecdc", "#cbbda2"]; fr = lambda n, **k: {"pattern": f"painted/catalhoyuk {n}", "map": "face", "align": "part", **k}
K.write("catalhoyuk", "Catalhoyuk", era="-7100 - -5950", region="Turkey", railing=False,
        about=("A BLOCK OF CATALHOYUK, on the Konya plain in Anatolia, about 6500 BC: one of the first towns, some thousands of people, no streets, no gates, no palace. The houses stand wall against wall on the ruins of older ones; one walks over the roofs and climbs down a ladder into the main room, past the oven and the hearth whose smoke "
               "leaves by the same hole. Along the north and the east lie the clean raised platforms where one slept and under which the dead were buried; bulls' heads and horns are set on walls and benches, and the white plaster, renewed every year, was painted red -- bulls and hunters, hands, patterns like a cloth. "
               "Where a house was given up there is a yard of ashes. Not one trench but the usual houses; heights are estimated, ladders and hatches eased so that one can go in. (code/tools/archgen/catalhoyuk.py)"),
        finish_about="Mud outside, white lime plaster within, painted red.", stone={"color": "#b39b78", "accent": "#a08863", "pat": "plaster"},
        rules=[{"parts": K.roles["bull"], **fr("bull", scale=.945, whole=True)}, {"parts": K.roles.get("kilim", []), **fr("kilim", whole=True)}, {"parts": K.roles.get("hands", []), **fr("hands", scale=1.5, whole=True)}, {"side": "in", "surface": "wall", "parts": ["houses"], "pattern": "stone/plaster", "palette": PL}, {"side": "in", "surface": "floor", "parts": ["houses"], "pattern": "stone/plaster", "palette": ["#d9ccb2", "#cbbda0", "#e4d9c2", "#b5a687"]},
               *K.rules(("plaster", "stone/plaster", PL), ("clay", "stone/plaster", "mud-plaster"), ("dark", "stone/plaster", ["#2e2620", "#241e19", "#3a3028", "#1c1713"]), ("timber", "timber/wood", "oak"), ("reeds", "roofs/thatch", "thatch"), ("ash", "stone/sand", ["#8f8778", "#7d7567", "#a29a8a", "#655e52"]), ("earth", "stone/sand", ["#9f8c69", "#8f7c5b", "#b09d79", "#786749"]),
                        {"surface": "floor", "pattern": "stone/plaster", "palette": MUD}, {"pattern": "stone/brick", "palette": MUD})])
