#!/usr/bin/env python3
"""GOBEKLI TEPE, ENCLOSURE D (south-east Anatolia, about 9500-8000 BC), as it stood in use: assets/architecture/gobekli-tepe.json.

MEASURED (the excavation's reports): the ring some 14 m across inside and 20 over its walls, a little oval; the two middle pillars 5.5 m
high, in sockets cut in pedestals 20-30 cm high left standing in the smoothed bedrock, both looking south; the pillars of the ring 3.5-4 m, a bench
between them; the walls still over 3 m high; a second wall round the south. TRUE IN KIND: what is carved where on pillars 18, 31 and 43 (arms, hands,
belts, the fox skin, the fox, the ducks; the vulture, the disc, the scorpion, the headless man); the ring's other animals are of its kinds, not each in
its known place. ESTIMATED: where each pillar of the ring stands along it, and the way in through the south side (none has been found for
certain). NOT BUILT: a roof, which some believe it had; the neighbouring enclosures.

+z south, x east, metres; the floor is the bedrock at the ground's level, and the mound of rubble rises round the walls.
    python3 code/tools/archgen/gobekli.py
"""
import math, random
from kit import lying_stone, r4
from meshkit import Mesh
from monument import Site, box
from relief import band, oval, rect, relief, scaled

PI, Q = math.pi, math.pi / 2
S = Site("gobekli-tepe", "Göbekli Tepe, Enclosure D"); A = S.D.add; RND = random.Random(9500)
P = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
FL, WH, BK = .08, 2.75, 2.2                          # the floor, the wall's head, the mound's height behind it
AX, AZ = 6.6, 7.2                                    # the ring inside its bench's back, half across and half along
HW = .62                                             # the way in, half its width
pt = lambda a, d: ((AX + d) * math.sin(a), (AZ + d) * math.cos(a))    # angle from +z (south) toward +x, d outside the ring's line
edge = lambda d: math.asin(HW / (AX + d))            # where the way in cuts a ring


def ring(d0, d1, n=72, gap=True, a0=None, a1=None):
    """a stretch of wall between two rings as a plan, from the way in round to the way in"""
    lim = lambda d: (edge(d) if a0 is None else a0, 2 * PI - edge(d) if a1 is None else a1)
    arc = lambda d: [pt(lim(d)[0] + (lim(d)[1] - lim(d)[0]) * k / n, d) for k in range(n + 1)]
    return [[r4(x), r4(z)] for x, z in arc(d1) + arc(d0)[::-1]]


def wall(name, plan, y0, y1, about=None, **kw): A(name, {"type": "prism", "plan": {"points": plan}, "height": r4(y1 - y0), "at": [P(0, y0, 0)], **kw}, about=about)


# ---- the ground, the walls, the mound
A("floor", {"type": "prism", "plan": {"points": [[r4(c) for c in pt(2 * PI * k / 72, .5)] for k in range(72)]}, "height": FL, "walked": True, "railing": False, "at": [P(0, 0, 0)]}, about="the floor: the bedrock itself, smoothed")
wall("inner wall", ring(0, 1.05), 0, WH, "THE RING WALL, of quarried stones in clay mortar, the pillars set into it")
wall("second wall", ring(2.1, 2.95, 44, a0=edge(2.95) + .012, a1=1.9), 0, WH, "the second wall, an older and wider ring kept round the south")
wall("second wall west", ring(2.1, 2.95, 44, a0=2 * PI - 1.9, a1=2 * PI - edge(2.95) - .012), 0, WH)
bench = .48
wall("bench", ring(-.62, .1, a0=edge(-.62) + .05, a1=2 * PI - edge(-.62) - .05), 0, FL + bench - .1, "THE BENCH that joins the pillars, under slabs")
slab = Mesh().box(0, -.28, .98, .74, 0, .1, .98)
A("bench slabs", slab.part(walked=True, at=[P(pt(a, 0)[0], FL + bench - .1, pt(a, 0)[1], math.atan2(pt(a, 0)[0], pt(a, 0)[1])) for a in (.16 + (2 * PI - .32) * (k + .5) / 42 for k in range(42))]))
Rm = 21.0                                            # the mound's foot
M = Mesh(); n = 96; ds = [1.0, 2.6, 4.0, 6.0, 8.5, 11.0, 13.2]
def my(a, d):
    t = min(1, max(0, (d - 2.2) / (13.2 - 2.2))); return 0 if d >= 13.2 else BK * (1 - t * t * (3 - 2 * t)) + .12 * math.sin(5 * a + d) * math.sin(PI * t)
WW = HW + .5                                         # the passage's walls' outer face
e2 = lambda d: math.asin((WW - .06) / (AX + d)); ang = lambda k, d: e2(d) + (2 * PI - 2 * e2(d)) * k / n
V = [(pt(ang(k, d), d)[0], my(ang(k, d), d), pt(ang(k, d), d)[1]) for k in range(n + 1) for d in ds]; M.V = V; w = len(ds)
for k in range(n):
    for i in range(w - 1): a, b, c, d = k * w + i, k * w + i + 1, (k + 1) * w + i + 1, (k + 1) * w + i; M.F += [(a, b, c), (a, c, d)]
A("mound", M.part(walked=True), about="the mound of rubble, chips of flint and bones round the ring: one looks down into it from here")
zi, zo = AZ + .05, AZ + 9.4                          # the way in, cut through the mound
A("passage floor", box(2 * HW + .5, zo + .6 - AZ, FL - .02, [P(0, 0, (zo + .6 + AZ) / 2)], walked=True), about="THE WAY IN from the south, between walls: how one came in is not known for certain")
for s, nm in ((-1, "west"), (1, "east")):
    W = Mesh(); zs = [zi, AZ + 3.2, AZ + 5.2, AZ + 7.3, zo]; hs = [WH - .04, WH - .04, 2.1, 1.45, .7]
    W.rings([[(s * x, y, z) for x, y in ((HW, 0), (WW, 0), (WW, h), (HW, h))] for z, h in zip(zs, hs)]); A(f"passage wall {nm}", W.part())
# radial cross walls in the south, and loose stones along the heads of the walls
cross = [(a, s) for s in (-1, 1) for a in (.55, 1.05, 1.6)]
A("cross walls", box(.6, 1.15, WH - .25, [P(*(lambda q: (q[0], 0, q[1]))(pt(s * a, 1.57)), math.atan2(s * math.sin(a) * AX, math.cos(a) * AZ)) for a, s in cross]), about="short walls across the space between the rings")
for j in range(4):
    at = []
    for k in range(j, 92, 4):
        a = .16 + (2 * PI - .32) * (k + .5) / 92; d = .3 + .45 * (k * 7 % 5) / 4; x, z = pt(a, d); at.append(P(x, WH, z, a + RND.uniform(-.5, .5)))
    A(f"cap stones {j + 1}", {**lying_stone(.62 + .08 * j, .42, .24, seed=j, sink=.05, n=3.4, sides=8), "at": at}, about="the walls' uppermost stones" if j == 0 else None)


# ---- THE PILLARS
def pillar(h, d, t, hl, hh, sink=.0):
    """a T-PILLAR cut from one slab of limestone: its front +z; the shaft d deep by t thick, its head hl long and hh high"""
    def sec(y, d, t, dz=0.0):
        c = .22 * t; return [(x, y, z + dz) for x, z in ((t / 2 - c, -d / 2), (t / 2, -d / 2 + c), (t / 2, d / 2 - c), (t / 2 - c, d / 2), (-t / 2 + c, d / 2), (-t / 2, d / 2 - c), (-t / 2, -d / 2 + c), (-t / 2 + c, -d / 2))]
    y = h - hh
    return Mesh().rings([sec(-sink, d * .94, t), sec(h * .3, d, t), sec(y - .12, d * .98, t), sec(y, d * 1.06, t * 1.02), sec(y + .1, hl * .93, t * 1.16, .04), sec(y + hh * .5, hl, t * 1.2, .05), sec(h - .1, hl * .97, t * 1.14, .03), sec(h, hl * .86, t * .9, 0)])


fox = [(oval(0, .3, .3, .11, 8), .05), (rect(-.24, 0, -.17, .26, .03), .04), (rect(-.12, .0, -.06, .24, -.04), .04), (rect(.14, 0, .2, .25, .04), .04), (rect(.25, .03, .31, .28, -.06), .04),
       ([(.2, .32), (.4, .47), (.58, .4), (.42, .33)], .06), ([(.34, .44), (.38, .58), (.44, .45)], .05), ([(-.26, .32), (-.56, .5), (-.74, .44), (-.5, .33)], .05)]
boar = [(oval(0, .32, .36, .18, 8), .06), (rect(-.26, 0, -.18, .22), .04), (rect(-.1, 0, -.03, .2), .04), (rect(.12, 0, .19, .2), .04), (rect(.24, 0, .31, .22), .04), ([(.26, .42), (.3, .2), (.56, .14), (.58, .22)], .08), ([(.5, .18), (.6, .32), (.56, .16)], .09)]
bull = [(oval(0, .4, .42, .19, 8), .06), (rect(-.33, 0, -.24, .3), .04), (rect(-.14, 0, -.06, .28), .04), (rect(.14, 0, .22, .28), .04), (rect(.27, 0, .35, .3), .04), ([(.3, .52), (.62, .42), (.62, .2), (.42, .3)], .08), *band([(.46, .48), (.66, .62), (.78, .54)], .045, .08)]
crane = [(oval(0, .48, .2, .11, 8), .05), *band([(.14, .54), (.24, .74), (.34, .82)], .045, .05), ([(.32, .8), (.36, .86), (.54, .78)], .05), *band([(-.02, .4), (-.06, .2), (.02, 0)], .04, .04), *band([(.06, .4), (.1, .2), (.18, 0)], .04, .04)]
duck = [(oval(0, .09, .12, .07, 8), .035), (oval(.1, .19, .045, .04), .04), ([(.13, .17), (.19, .18), (.13, .21)], .035), ([(-.1, .1), (-.18, .16), (-.1, .14)], .03)]
snake = [*band([(0, .7), (.06, .58), (-.05, .44), (.06, .3), (-.04, .16), (.03, .02)], .065, .05), ([(-.06, .68), (.06, .68), (0, .82)], .06)]
scorpion = [(oval(0, .3, .1, .16, 8), .06), *band([(.06, .42), (.17, .52), (.1, .6)], .05, .05), *band([(-.06, .42), (-.17, .52), (-.1, .6)], .05, .05), *band([(0, .16), (.03, .02), (.14, -.06), (.24, .0)], .055, .05), *[p for y in (.24, .32) for s in (-1, 1) for p in band([(s * .08, y), (s * .2, y - .06)], .03, .04)]]
vulture = [(oval(0, .36, .17, .24, 8), .06), ([(-.1, .5), (-.52, .62), (-.6, .3), (-.44, .2), (-.12, .34)], .05), ([(.1, .5), (.46, .66), (.5, .56), (.2, .34)], .05), *band([(.02, .54), (.1, .72)], .09, .06), (oval(.14, .78, .09, .07), .07), ([(.2, .8), (.34, .72), (.2, .73)], .07), *band([(-.04, .16), (-.08, 0), (.02, 0)], .05, .05), *band([(.07, .16), (.07, 0), (.17, 0)], .05, .05)]
headless = [(rect(-.07, .12, .07, .4), .05), *band([(.05, .36), (.18, .24)], .04, .05), *band([(-.04, .14), (-.07, 0)], .05, .05), *band([(.04, .14), (.08, 0)], .05, .05)]
bag = [(rect(-.11, 0, .11, .17), .05), *band([(-.07, .17), (-.05, .28), (.05, .28), (.07, .17)], .03, .04)]
def carve(name, plates, h, at, flip=False, about=None): A(name, scaled(relief(*plates, sink=.1), h, flip).part(at=at), about=about)
def face(x, z, yaw, side, t, u, y):
    """a place on a pillar's broad side (`side` +1 its left, +x; -1 its right), u toward its front"""
    c, s = math.cos(yaw), math.sin(yaw); px, pz = side * (t / 2 - .012), u
    return P(x + px * c + pz * s, y, z - px * s + pz * c, yaw + side * Q)

# the two in the middle: people of stone
H0, DP, TH, PH = 5.5, 1.5, .52, .25
mid = pillar(H0 - PH - .02, DP, TH, 2.35, 1.2); XM = 1.75
A("middle pedestals", Mesh().box(0, 0, 1.35, 2.35, 0, PH, .96).part(at=[P(s * XM, FL - .02, 0) for s in (-1, 1)]), about="the pedestals, left standing when the rock was cut away round them, a shallow socket in each")
yb = FL + PH - .03
A("middle pillars", mid.part(at=[P(s * XM, yb, 0) for s in (-1, 1)]), about="PILLARS 18 (east) and 31 (west), five and a half metres of limestone in one piece each: people without faces, with arms and hands, belts and loincloths of fox skin, looking south")
# (u, y) on a side: x of a relief runs to the viewer's right -- the pillar's front lies left on its left side (+x), right on its right side
arm = lambda f: [*band([(f * -.28, 3.9), (f * -.42, 2.75), (f * .25, 1.95), (f * .74, 1.86)], .17, .075)]
for s in (-1, 1):
    for side in (-1, 1): carve(f"arm {s} {side}", arm(-side), 1, [face(s * XM, 0, 0, side, TH, 0, yb)], about="an arm, bent at the elbow, its long fingers meeting over the belt" if s + side == 2 else None)
    zf = DP / 2 - .012; on = lambda y, x=0: P(s * XM + x, yb + y, zf)
    A(f"fingers {s}", scaled(relief(*[(rect(q * .035 if q > 0 else q * .215, .0 + .06 * k, q * .215 if q > 0 else q * .035, .045 + .06 * k), .06) for q in (-1, 1) for k in range(5)], sink=.1), 1).part(at=[on(1.72)]))
    A(f"stole {s}", relief(*[(rect(q * .1 - .035, 2.3, q * .1 + .035, 4.0), .03) for q in (-1, 1)], sink=.1).part(at=[on(0)]), about="two bands hanging from the neck" if s > 0 else None)
    belt = .36; c = .22 * TH
    A(f"belt {s}", box(TH + .05, DP + .05, .19, [P(s * XM, yb + 1.36, 0)]), about="the belt, its buckle in front" if s > 0 else None)
    A(f"belt buckle {s}", relief((rect(-.08, 0, .08, .24), .035), sink=.04).part(at=[P(s * XM, yb + 1.335, DP / 2 + .022)]))
    A(f"fox skin {s}", relief(([(-.15, 1.36), (.15, 1.36), (.12, .95), (.05, .6), (0, .3), (-.05, .6), (-.12, .95)], .05), *band([(-.13, 1.3), (-.2, .98)], .05, .04), *band([(.13, 1.3), (.2, .98)], .05, .04), sink=.1).part(at=[on(0)]), about="the loincloth, a fox's skin with its tail" if s > 0 else None)
carve("fox", fox, 1.15, [face(XM, 0, 0, -1, TH, .1, yb + 2.2)], about="the fox leaping in the crook of pillar 18's arm")
carve("neck signs", [*[(rect(-.1 + d, 0, -.05 + d, .2), .035) for d in (0, .15)], (rect(-.06, .08, .06, .12), .035), (oval(0, -.18, .07, .07, 8), .04), *band([(-.11, -.24), (-.05, -.33), (.05, -.33), (.11, -.24)], .035, .035)], 1, [P(XM, yb + 4.0, DP / 2 - .012)], about="an H, a disc and a crescent at pillar 18's neck")
carve("bull's head", [([(-.08, .0), (.08, .0), (.12, .2), (-.12, .2)], .05), *band([(-.1, .18), (-.17, .32), (-.08, .4)], .035, .04), *band([(.1, .18), (.17, .32), (.08, .4)], .035, .04)], 1, [P(-XM, yb + 3.95, DP / 2 - .012)], about="a bull's head at pillar 31's neck")
carve("ducks", duck, 1, [P(XM - .48 + .16 * k, FL + .03, 2.35 / 2 - .015) for k in range(7)], about="seven ducks along the front of the eastern pedestal")

# the ring's own: thirteen of them, their narrow fronts to the middle
B = [r4(.42 + (2 * PI - .84) * k / 12) for k in range(13)]                     # (angles from the south; the vulture stone in the north-west)
shapes = [pillar(h - FL - bench + .5, 1.15, .36, 1.75, .88) for h in (3.55, 3.85, 3.7)]
spots = [[], [], []]; top = [3.55, 3.85, 3.7]; where = []
for k, a in enumerate(B):
    x, z = pt(a, .12); yaw = math.atan2(-x, -z); spots[k % 3].append(P(x, FL + .0, z, yaw)); where.append((x, z, yaw, top[k % 3]))
for i, (m, at) in enumerate(zip(shapes, spots)):
    if at: A(f"ring pillars {i + 1}", m.part(at=at), about="THE PILLARS OF THE RING, smaller, facing the two in the middle" if i == 0 else None)
VS = 8                                               # pillar 43, north-west, seen on its broad side from the middle
beasts = [(fox, .8), (snake, 1.0), (boar, .8), (crane, .9), (bull, .8), (snake, .9), (fox, .75), (crane, .8), None, (boar, .8), (bull, .75), (snake, 1.0), (crane, .9)]
by = {}
for k, ((x, z, yaw, h), b) in enumerate(zip(where, beasts)):
    if b: by.setdefault((id(b[0]), b[1]), (b[0], []))[1].extend(face(x, z, yaw, side, .36, .22, 1.35) for side in (-1, 1))
NAMES = {id(fox): "foxes", id(snake): "snakes", id(boar): "boars", id(crane): "cranes", id(bull): "bulls"}
for k, ((i, q), (pl, at)) in enumerate(by.items()): carve(f"{NAMES[i]} {k + 1}", pl, q, at, about="the animals of the ring's pillars: foxes, snakes, boars, cranes, bulls" if k == 0 else None)
x, z, yaw, h = where[VS]; W = lambda u, y: face(x, z, yaw, 1, .36, u, y)
head = lambda u, y: face(x, z, yaw, 1, .36 * 1.17, u, y)
carve("vulture stone", vulture, .95, [W(.0, 1.5)], about="PILLAR 43, THE VULTURE STONE: a vulture with a disc over its wing, a scorpion under it, a headless man, and three bags along its head")
carve("vulture stone disc", [(oval(0, 0, .1, .1, 10), .06)], 1, [W(-.38, 2.42)]); carve("vulture stone scorpion", scorpion, .85, [W(.05, .82)]); carve("vulture stone man", headless, .8, [W(.36, .85)])
hy = h - FL - bench + .5 - .88 + FL
carve("vulture stone bags", bag, 1, [head(u, hy + .42) for u in (-.45, -.05, .35)]); carve("vulture stone birds", duck, .9, [head(u, hy + .18) for u in (-.3, .1, .5)])

WALLS = ["inner wall", "second wall", "second wall west", "passage wall west", "passage wall east", "cross walls"]
LIME = ["#cdbf9f", "#b9a985", "#ddd1b6", "#95866a"]
S.write("GOBEKLI TEPE, ENCLOSURE D (south-east Anatolia, about 9500 BC): the best preserved of the oldest monuments in the world, raised by hunters and gatherers before pottery, farming and the wheel. A ring of T-shaped limestone pillars, set in a wall with a bench along it, faces two "
        "five and a half metres high in the middle -- people of stone with arms, hands, belts and fox skins, but no faces. Foxes, snakes, boars, cranes and a vulture are carved on them. Shown as it stood in use, open to the sky, the rubble of the mound round it; one walks in through the south side "
        "(that way in is estimated), or climbs the mound and looks down. (code/tools/archgen/gobekli.py)",
        [{"parts": ["mound", "passage floor"], "pattern": "stone/sand", "palette": "gravel"}, {"parts": ["floor", "middle pedestals"], "pattern": "stone/plaster", "palette": ["#c2b391", "#ae9e7b", "#d0c3a4", "#8a7c61"], "moss": False},
         {"parts": [*WALLS, "bench"], "surface": "wall", "pattern": "stone/field rubble", "palette": ["#b8a684", "#a08f70", "#c9b996", "#6b5d47"]},
         {"parts": WALLS, "pattern": "stone/sand", "palette": "gravel"}, {"pattern": "stone/plaster", "palette": LIME, "moss": False, "_about": "each pillar one stone"}],
        {"color": "#cdbf9f", "accent": "#b3a380", "pat": "ashlar"}, era="-9500 - -8000", region="Turkey", facts={"middle pillars": {"value": 5.5, "src": "Wikipedia"}, "across": {"value": 20, "src": "Wikipedia"}})
