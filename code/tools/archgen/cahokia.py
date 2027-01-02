#!/usr/bin/env python3
"""THE GREAT MOUND OF CAHOKIA (Illinois, about 1100): assets/architecture/cahokia.json.

MEASURED (surveys and excavations): the mound about 291 m north to south by 236, 30 m high, in four terraces -- the broad one across the south some 11 m up, the one on the south-west about 19 m, the two of the
summit about 28.6 and 30.4 m; the ramp up the middle of the south front; on the summit a building of about 32 by 15 m, and a great post before it; a palisade of upright logs east of the
mound with bastions about every 25 m. ESTIMATED: the slopes (some 31 degrees), the house's height and roof, the palisade's height and the way into it. LEFT OUT: the
other hundred mounds; the palisade's 3 km are one stretch here.

x east, z south, metres.
    python3 code/tools/archgen/cahokia.py
"""
import math, random
from ancient import PI, Place, Q
from kit import Doc, FLAT, op, r4
from meshkit import Mesh
from monument import heightfield, lines

K = Place(Doc()); RND = random.Random(1100)
K.paint("red", "#8f3d2a", "#7a3222")
SL = .6
TER = [(11.5, (-96, 44, 92, 125), 9), (19.0, (-84, -34, -40, 40), 8), (28.6, (-44, -50, 58, 15), 7), (30.4, (-44, -97, 58, -44), 7)]       # a terrace: its height, its rectangle on top, its corners' round


def land(x, z):
    h = 0.0
    for top, (x0, z0, x1, z1), r in TER:
        dx, dz = max(x0 + r - x, x - x1 + r, 0), max(z0 + r - z, z - z1 + r, 0); d = max(0.0, math.hypot(dx, dz) - r)
        y = top - d * SL; h = max(h, y if y > 1.2 else max(0.0, y * .5 + .6) * (1 if y > -1.2 else 0))
    return h


XS = lines(-122, 122, 4.2, *[v for _, (a, _, b, _), _ in TER for v in (a, b)], -12, 12); ZS = lines(-152, 150, 4.2, *[v for _, (_, a, _, b), _ in TER for v in (a, b)])
K.add("mound", heightfield(XS, ZS, land), "THE MOUND, carried here basket by basket: some fifteen million of them, earth of many colours laid to shed the rain", "grass")
for nm, (top, (x0, z0, x1, z1), r) in zip(("first", "second", "third", "summit"), TER): K.ground(f"{nm} terrace", (x0 + 4, z0 + 4, x1 - 4, z1 - (0 if nm == "summit" else 4)), {"first": "THE FIRST TERRACE, the broad one", "second": None, "third": None, "summit": "THE SUMMIT, swept clay"}[nm], "clay", top=top + .07, foot=top - .5, holes=[(-22, 40, 22, 60)] if nm == "first" else ())
K.ground("plaza", (-122, 150, 122, 214), "THE GRAND PLAZA, levelled by hand, where the people gathered and the stone disks were rolled", "earth", top=.06); K.ground("palisade strip", (122, -152, 160, 214), None, "grass", top=.05)
# the ramp and the stair up
def ramp(nm, x, z0, z1, y0, y1, w, about=None):
    """a log-stepped way up a slope and the earth under it, its foot at z0"""
    rise = .18; n = math.ceil((y1 - y0) / rise); run = (z0 - z1) / n
    K.flight(nm, (x, z0), (x, z1 - 50), w, y0, y1, run=run, rise=(y1 - y0) / n + 1e-4, role="logs", about=about, railing=False, landing=1.5)
    K.mesh(f"{nm} bank", Mesh().rings([[(x + s * (w / 2 + .04), y0 - .5, z0 + 2), (x + s * (w / 2 + .04), y0 + .35, z0 + .2), (x + s * (w / 2 + .04), y1 + .35, z1), (x + s * (w / 2 + .04), y0 - .5, z1)] if inner else
                                       [(x + s * (w / 2 + 5), y0 - .5, z0 + 3), (x + s * (w / 2 + 4), y0 - .3, z0 + .2), (x + s * (w / 2 + 3), y1 - 1.5, z1 - .2), (x + s * (w / 2 + 5), y0 - .5, z1 - .2)] for s, inner in ((1, 1), (1, 0))]), role="grass")
    K.mesh(f"{nm} bank 2", Mesh().rings([[(x - (w / 2 + .04), y0 - .5, z0 + 2), (x - (w / 2 + .04), y0 + .35, z0 + .2), (x - (w / 2 + .04), y1 + .35, z1), (x - (w / 2 + .04), y0 - .5, z1)], [(x - (w / 2 + 5), y0 - .5, z0 + 3), (x - (w / 2 + 4), y0 - .3, z0 + .2), (x - (w / 2 + 3), y1 - 1.5, z1 - .2), (x - (w / 2 + 5), y0 - .5, z1 - .2)]]), role="grass")
ramp("south ramp", 0, 168, 124.5, .06, 11.57, 10.0, "THE RAMP up the front, steps of logs bedded in clay")
ramp("upper ramp", 0, 62, 14.5, 11.57, 28.67, 8.0)
K.flight("summit steps", (0, -44 + 10 * .4), (0, -90), 8, 28.67, 30.47, run=.4, rise=.18, role="logs", railing=False)
# ------------------------------------------------------------------------------------------------ THE HOUSE ON TOP
Y = 30.47; HX, HZ, HL, HW = 6.0, -76.0, 32.0, 15.0; wl = 4.2
R = (HX - HL / 2, HZ - HW / 2, HX + HL / 2, HZ + HW / 2)
K.house("great house", R, Y, wl, .34, doors=[(0, HX, 2.0, 2.3)], wins=[(1, HZ, 1.0, 2.4, 3.2), (3, HZ, 1.0, 2.4, 3.2)], role="daub", about="THE GREAT HOUSE on the summit, walls of posts set in trenches, woven with cane and daubed with clay")
K.room("great house inside", (R[0] + .34, R[1] + .34, R[2] - .34, R[3] - .34), Y, wl + 3)
out = [(x, R[3] + .1) for x in [R[0] + .1 + (HL - .2) * i / 24 for i in range(25)] if abs(x - HX) > 1.15] + [(x, R[1] - .1) for x in [R[0] + .1 + (HL - .2) * i / 24 for i in range(25)]] + [(x, z) for x in (R[0] - .1, R[2] + .1) for z in [R[1] + 1.1 + (HW - 2.2) * i / 9 for i in range(10)] if abs(z - HZ) > .7]
K.rounds("great house posts", .17, wl - .35, [(x, Y, z) for x, z in out], role="timber", sides=7)
K.gable("great house roof", (R[0] - .1, HZ), (R[2] + .1, HZ), HW + .6, Y + wl, 50, "its steep roof of prairie grass, as high again as the walls and more", "thatch", over=.9, form="hip", shell=.45)
inn = [(HX - 11 + 5.5 * i, HZ + s * 3.4) for i in range(5) for s in (-1, 1)]; hp = wl + (HW / 2 + .3 - 3.4) * math.tan(math.radians(50)) - .55
K.rounds("roof posts", .24, hp, [(x, Y, z) for x, z in inn if abs(x - HX) < 9], "the posts that bear the roof", "timber", sides=9); K.rounds("roof posts low", .24, wl + 2.4, [(x, Y, z) for x, z in inn if abs(x - HX) >= 9], role="timber", sides=9)
K.rounds("great hearth", 1.1, .2, [(HX, Y, HZ)], "the hearth of the sacred fire", "clay", sides=18); K.fire("great fire", (HX, Y + .2, HZ), r=.5, h=.8)
K.blocks("benches", 10.5, 1.3, .55, [(HX + s * 8.2, Y, R[1] + 1.05) for s in (-1, 1)] + [(HX + s * 8.6, Y, R[3] - 1.05) for s in (-1, 1)], "benches of poles and cane mats along the walls", "cane"); K.blocks("chief's seat", 2.6, 1.6, .7, [(R[2] - 2.0, Y, HZ, Q)], role="cane")
K.thing("jars", "items/tools/storage-jar", (R[0] + 1.0, Y, HZ - 3.5), (R[0] + 1.1, Y, HZ + 3.4), (R[0] + 1.0, Y, HZ + 2.6)); K.thing("baskets", "items/tools/basket", (R[0] + 1.3, Y, HZ - 2.6), (HX + 13.2, Y, R[3] - 2.2))
K.rounds("great post", .45, 14.0, [(-24, 30.0, -58)], "a great post before it, a whole bald cypress", "timber", sides=12); K.rounds("great post bands", .5, .7, [(-24, 30.0 + y, -58) for y in (4, 8, 12)], role="red", sides=12)
K.rounds("post foot", 1.6, .25, [(-24, 30.4, -58)], role="clay", sides=14)
# ------------------------------------------------------------------------------------------------ THE PALISADE
PX, PZ0, PZ1, ST, BW, BD = 138.0, -148.0, 210.0, .36, 6.0, 4.4
bast = [PZ0 + 14 + 25.4 * i for i in range(14)]; GATE = (bast[9] + bast[10]) / 2
line = [(PX, PZ0)]
for z in bast: line += [(PX, z - BW / 2), (PX + BD, z - BW / 2), (PX + BD, z + BW / 2), (PX, z + BW / 2)]
line.append((PX, PZ1)); pts = []
for a, b in zip(line, line[1:]):
    n = max(1, round(math.dist(a, b) / ST)); pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
post = [Mesh().lathe([(.17, -.5), (.16, h), (.0, h + .35)], 6) for h in (4.3, 4.55, 4.1)]
for k, M in enumerate(post): K.mesh("palisade" if not k else f"palisade {k + 1}", M, [(x, 0, z, RND.uniform(0, 6)) for i, (x, z) in enumerate(pts) if i % 3 == k and abs(z - GATE) > 1.5], "THE PALISADE, some twenty thousand logs for its whole length, with a bastion every thirty paces" if not k else None, "timber")
K.blocks("palisade rails", .14, 25.4 - BW - .1, .16, [(PX - .2, y, (a + b) / 2) for a, b in zip(bast, bast[1:]) for y in (3.2,) if not a < GATE < b], role="timber"); K.blocks("palisade rails 2", .14, (25.4 - BW) / 2 - 1.55, .16, [(PX - .2, 3.2, GATE + s * ((25.4 - BW) / 4 + .78)) for s in (-1, 1)], role="timber")
dk = 2.5; K.blocks("bastion legs", .24, .24, dk - .2, [(PX + u, 0, z + s * (BW / 2 - .4)) for z in bast for s in (-1, 1) for u in (.35, BD - .4)], role="timber")
K.blocks("bastion floors", BD - .35, BW - .36, .22, [(PX + BD / 2, dk - .22, z) for z in bast], "fighting floors in the bastions", "timber", walked=True)
n = math.ceil((dk - .05) / .235); K.ladder("bastion ladders", (PX + .18 - n * .22, 0), (PX + 9, 0), .05, dk, w=.9); x, y, z, w = K.D.parts["bastion ladders"]["at"][0]; K.D.parts["bastion ladders"]["at"] = [[x, y, r4(z + b), w] for b in bast]
K.blocks("gate posts", .5, .5, 5.2, [(PX, -.3, GATE + s * 1.75) for s in (-1, 1)], role="timber"); K.blocks("gate beam", .4, 4.0, .4, [(PX, 4.5, GATE)], role="timber")
K.blocks("gate screen", .3, 6.0, 4.0, [(PX + 3.6, 0, GATE)], "a screen before the way in", "daub")
K.spots("people", (-3, .06, 190, Q), (6, .06, 196, -Q), (20, .06, 180, 0), (-30, .06, 205, 1), (0, Y, -62, 0), (30, 28.67, -20, 0), pose="stand"); K.rounds("chunkey stones", .06, .05, [(0, .06, 192)], role="red")

DAUB = ["#b79f7a", "#a88f6a", "#c4ae8b", "#927a58"]
K.write("cahokia", "Cahokia: the Great Mound", era="1050-1350", region="Mississippi valley (Illinois)",
        about=("THE GREAT MOUND OF CAHOKIA, near the meeting of the Missouri and the Mississippi, about 1100: the largest earthwork north of Mexico, as broad as the great pyramid of Giza, heaped up by hand basket by basket in four terraces. On the summit, thirty metres up, stands the house of the ruler or the priests, walls of posts and clay under a steep roof of "
               "prairie grass, a great painted post before it; below lies the levelled plaza where chunkey was played, a stone disk rolled and spears thrown after it. Ten thousand people and more lived round it, at the height of the Middle Ages the greatest town of the continent's north. East runs the palisade with its bastions, one stretch of three kilometres. "
               "The mound follows its survey, the house the ground plan dug up; its height and roof are estimated. (code/tools/archgen/cahokia.py)"),
        finish_about="Grass, swept clay, grey logs, daub and thatch.", stone={"color": "#a8906c", "accent": "#947c59", "pat": "plaster"},
        rules=K.rules(("grass", "materials/grass", "lawn"), ("clay", "stone/sand", ["#a58a63", "#967b56", "#b59b75", "#7f6747"]), ("earth", "stone/sand", ["#9a865f", "#8a7652", "#aa966e", "#736142"]), ("logs", "timber/bark", "oak"), ("timber", "timber/bark", "oak-grey"), ("thatch", "roofs/thatch", "thatch"), ("cane", "timber/boards", "thatch"), ("daub", "stone/plaster", DAUB)))
