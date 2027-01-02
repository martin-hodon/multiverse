#!/usr/bin/env python3
"""THE BERLIN WALL WITH CHECKPOINT CHARLIE (Friedrichstraße at Zimmerstraße, as it stood in the 1980s): assets/architecture/berlin-wall.json.

MEASURED: the slabs of the "Grenzmauer 75", 3.60 m high, 1.20 wide, an L with a foot of 2.10 m toward the East, 15 cm thick and thinner at the top, a pipe of some 40 cm on them; the inner
wall about 3 m high; the control strip of 6 m. WELL KNOWN: the order of the strip from the East (inner wall, signal fence, towers, lamps, patrol road, raked sand, the Wall), the square command tower
and the slim one on its shaft; the white line across the street; the American hut of boards behind its sandbags and the sign in four languages; the wooden stand from which one looked over; the painting on
the western face only. ESTIMATED: the depth of the strip here (36 m; it changed from street to street), the tower's stair (really ladders and hatches), the hut's sizes, the slalom of concrete walls.
NOT BUILT: the customs sheds and roofs of the eastern crossing, the houses on both sides, the second tower's inside.

+z the West (true south, the American sector), x along the Wall, the street along z.
    python3 code/tools/archgen/berlin_wall.py
"""
import math, random
import lettering
from castlekit import Keep, Q
from kit import Doc, FLAT, op, r4
from meshkit import Mesh

D = Doc(); K = Keep(D); R = random.Random(1989); PI = math.pi
X, GAP, INNER = 54.6, 11.4, -36.0                                              # half the stretch, half the crossing's width, the inner wall's line
lettering.FONT.update({"Ы": (.72, [[(0, 1), (0, 0), (.3, .02), (.42, .26), (.3, .5), (0, .52)], [(.72, 0), (.72, 1)]]), "З": (.46, [[(0, .86), (.2, 1), (.42, .84), (.36, .58), (.14, .52), (.38, .46), (.46, .2), (.22, 0), (0, .14)]]),
                       "Ж": (.9, [[(0, 0), (.45, .5), (.9, 0)], [(0, 1), (.45, .5), (.9, 1)], [(.45, 0), (.45, 1)]]), "И": (.66, [[(0, 1), (0, 0), (.66, 1), (.66, 0)]]), "Г": (.44, [[(0, 0), (0, 1), (.44, 1)]])})
cyr = str.maketrans("ВЕАТМРКНСО", "BEATMPKHCO")
box = lambda nm, w, l, h, at, role, about=None, **kw: K.add(nm, {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": [[*map(r4, p)] for p in at], **kw}, about, role)
flat = lambda nm, x0, z0, x1, z1, y, role, about=None: K.mass(nm, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0, y, about, role, walked=True, railing=False)

# ------------------------------------------------------------------------------------------------ the ground, west to east
W_, E_ = 30.0, -46.0
flat("street", -6.5, E_, 6.5, W_, .03, "asphalt", "FRIEDRICHSTRASSE, the one street by which foreigners and the Allied forces could cross")
for s, nm in ((1, "east"), (-1, "west")):
    a, b = sorted((s * 6.5, s * GAP)); flat(f"pavement {nm}", a, E_, b, W_, .13, "paving")
    a, b = sorted((s * GAP, s * X)); flat(f"western side {nm}", a, 0, b, 12, .06, "grass"); flat(f"control strip {nm}", a, -9, b, -2.1, .05, "sand", "THE CONTROL STRIP, raked sand that showed every footprint" if s > 0 else None)
    flat(f"patrol road {nm}", a, -14, b, -10.6, .08, "plates", "the patrol road, of concrete plates" if s > 0 else None); flat(f"strip ground {nm}", a, INNER, b, -14, .04, "sand"); flat(f"strip edge {nm}", a, -10.6, b, -9, .04, "sand")
    flat(f"wall foot bed {nm}", a, -2.1, b, 0, .04, "sand")
box("white line", 13, .3, .012, [(0, .03, 1.2, 0)], "white", "the white line, where the sectors met")

# ------------------------------------------------------------------------------------------------ the Wall
slab = Mesh(); prof = [(0, 0), (0, 3.6), (-.12, 3.6), (-.15, .42), (-.34, .2), (-2.1, .12), (-2.1, 0)]
slab.rings([[(x, y, z) for z, y in prof] for x in (-.596, .596)])
n = round((X - GAP) / 1.2); xs = [s * (GAP + 1.2 * (k + .5)) for s in (-1, 1) for k in range(n)]
K.add("wall slabs", slab.part(at=[[r4(x), 0, 0, 0] for x in xs]), "THE WALL, its last form: slabs of concrete 3.60 m high and 1.20 wide, set edge to edge on an L-shaped foot no car could push over", "concrete")
pipe = Mesh().rings([[(x, 3.72 + .2 * math.cos(2 * PI * k / 14), -.06 + .2 * math.sin(2 * PI * k / 14)) for k in range(14)] for x in (-1.79, 1.79)])
K.add("wall pipe", pipe.part(at=[[r4(s * (GAP + 3.6 * (k + .5))), 0, 0, 0] for s in (-1, 1) for k in range(round((X - GAP) / 3.6))]), "a smooth pipe along the top, too thick for a hand to hold", "pipe")
plate = Mesh().box(0, 0, 1.18, .14, 0, 3.0)
at = [[r4(s * (GAP + 1.2 * (k + .5))), 0, INNER, 0] for s in (-1, 1) for k in range(n)]
at += [[r4(s * (GAP + .07)), 0, r4(z), r4(Q)] for s in (-1, 1) for z in [-.75 - 1.2 * k for k in range(30)] if not -14.6 < z < -10.0]
K.add("inner wall", plate.part(at=at), "THE INNER WALL, white toward the strip, all that people in the East ever saw of it", "white concrete")
for nm in range(6):                                                             # paint, on the western face only
    L = []
    for x in xs[nm::5]:
        if R.random() < .12: continue
        a, b, c, w = x + R.uniform(-.4, .4), R.uniform(.7, 2.2), R.uniform(.35, 1.1), R.choice((2, 3, 5)); f = R.choice((lambda t: (c * math.cos(t), c * math.sin(t)), lambda t: (c * (t / PI - 1) * 1.6, c * .8 * math.sin(t * w)), lambda t: (c * math.cos(w * t) * math.cos(t), c * math.cos(w * t) * math.sin(t))))
        p = [[r4(min(max(a + f(2 * PI * k / 20)[0], -X if x < 0 else GAP), -GAP if x < 0 else X)), r4(min(max(b + f(2 * PI * k / 20)[1], .15), 3.3)), .004] for k in range(21)]; L += [p[k] + p[k + 1] for k in range(20) if p[k] != p[k + 1]]
    K.add(f"painting {nm + 1}", {"type": "bars", "w": .15, "h": .012, "caps": True, "lines": L}, "painted over and over by anyone who liked, on the western side; on the eastern nobody came near it" if not nm else None, f"paint {nm}")

# ------------------------------------------------------------------------------------------------ the strip: lamps, signal fence, hedgehogs, the slim tower
side = lambda u: [s * v for s in (-1, 1) for v in u]
K.add("strip lamps", Mesh().lathe([(.09, 0), (.06, 7.4)], 8).box(0, .55, .1, 1.2, 7.35, 7.45).box(0, 1.1, .3, .6, 7.22, 7.36).part(at=[[x, .04, -9.8, 0] for x in side((16, 27, 38, 49))]), "the lamps that kept the strip bright all night", "metal")
fx = [GAP + .3 + 2.7 * k for k in range(17)]; fx = [x for x in fx if x < X]
K.add("signal fence posts", Mesh().box(0, 0, .08, .08, 0, 2.3).box(0, -.16, .05, .36, 2.26, 2.31).part(at=[[r4(x), .04, -29, 0] for x in side(fx)]), "THE SIGNAL FENCE: a touch on its wires rang in the tower", "metal")
K.add("signal fence wires", {"type": "bars", "w": .012, "h": .012, "lines": [[r4(s * fx[0]), y, -29, r4(s * fx[-1]), y, -29] for s in (-1, 1) for y in [r4(.2 + .15 * k) for k in range(15)]]}, None, "metal")
M = Mesh()
def beam(a, b, t=.07):
    d = [q - p for p, q in zip(a, b)]; L = math.hypot(*d); d = [v / L for v in d]; u = (d[2], 0, -d[0]); l = math.hypot(*u) or 1; u = [v / l for v in u]; v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    M.rings([[tuple(p[i] + t * (c * u[i] + e * v[i]) for i in range(3)) for c, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p in (a, b)])
for i in range(3):
    t = 2 * PI * i / 3; p = (.62 * math.cos(t), .05, .62 * math.sin(t)); beam(p, (-p[0], 1.05, -p[2]))
K.add("hedgehogs", M.part(at=[[x, .04, r4(-17 + 1.2 * (k % 2)), r4(.5 * k)] for k, x in enumerate(side((17, 20, 23, 26, 29, 41, 44, 47, 50)))]), "steel hedgehogs against cars", "rust")
TX = 36.0; K.add("slim tower", Mesh().box(TX, -22, 2.6, 2.6, 0, .25).lathe([(.55, .2), (.55, 7.9)], 14, x=TX, z=-22).lathe([(.55, 7.7), (1.5, 8.3), (1.5, 9.2)], 8, x=TX, z=-22, turn=PI / 8).lathe([(1.65, 10.4), (1.65, 10.6), (.2, 10.75)], 8, x=TX, z=-22, turn=PI / 8).box(TX, -21.43, .7, .08, .25, 2.1).part(), "a watchtower of the slim kind, one of some three hundred: a concrete pipe with a cabin on it", "concrete")
K.add("slim tower glass", Mesh().lathe([(1.38, 9.2), (1.38, 10.42)], 8, x=TX, z=-22, turn=PI / 8).part(), None, "dark"); K.add("slim tower mullions", Mesh().put(*(lambda m: (m.V, m.F))((lambda m: [m.lathe([(.07, 9.18), (.07, 10.42)], 6, x=TX + 1.43 * math.cos(PI / 8 + PI / 4 * k), z=-22 + 1.43 * math.sin(PI / 8 + PI / 4 * k)) for k in range(8)][-1])(Mesh()))).part(), None, "metal")

# ------------------------------------------------------------------------------------------------ the command tower, one can go up
CX, CZ, B, T, S, FL = -24.0, -21.0, 4.2, .2, 3.0, 3                            # its middle, its side, its walls, a storey, storeys
H = S * FL + .1; i_ = B / 2 - T; h = B / 2 - T / 2
for k, (a, b) in enumerate((((-B / 2, h), (B / 2, h)), ((B / 2, -h), (-B / 2, -h)), ((h, B / 2 - T), (h, -B / 2 + T)), ((-h, -B / 2 + T), (-h, B / 2 - T)))):
    a, b = (CX + a[0], CZ + a[1]), (CX + b[0], CZ + b[1]); wide = op(0, 2.9 if k < 2 else 2.6, 2 * S + 1.0, 2 * S + 2.1, FLAT); low = [op(c, .35, S + 1.3, S + 1.65, FLAT, glass=False) for c in (-1.1, 1.1)]
    K.wall(f"command tower wall {k + 1}", a, b, T, .1, H, [*([op(1.0, .9, 0, 2.05, FLAT, glass=False)] if k == 1 else []), *low, wide], "THE COMMAND TOWER, from which a stretch of the strip was run: cells and switch room below, windows all round at the top, a searchlight on the roof" if not k else None, "concrete")
    if k == 1: K.door(a, b, 1.0, .1, .9, 2.05, "plain")
flat("command tower base", CX - B / 2 - .2, CZ - B / 2 - .2, CX + B / 2 + .2, CZ + B / 2 + .2, .1, "plates")
sx, sz = CX - i_ + 1.0, CZ + i_ - 1.0
for f in range(1, FL + 1): K.floor(f"command tower floor {f}", (CX - (i_ if f < FL else B / 2), CZ - (i_ if f < FL else B / 2), CX + (i_ if f < FL else B / 2), CZ + (i_ if f < FL else B / 2)), .1 + S * f, t=.18, holes=[(sx - 1.0, sz - 1.0, sx + 1.0, sz + 1.0)], role="plates")
for f in range(FL): K.add(f"command tower stair {f + 1}", {"type": "spiral-stair", "radius": .97, "newel": .08, "turn": 30, "steps": 15, "top": S, "soffit": .05, "landing": 0, "railing": False, "at": [[r4(sx), r4(.1 + S * f), r4(sz), r4(Q)]]}, None, "metal")
box("command tower roof rails", B - .1, .05, .05, [(CX, H + d, CZ + s * (B / 2 - .07), 0) for s in (-1, 1) for d in (.5, 1.0)] + [(CX + s * (B / 2 - .07), H + d, CZ, Q) for s in (-1, 1) for d in (.5, 1.0)], "metal")
box("command tower rail posts", .05, .05, 1.0, [(CX + a * (B / 2 - .07), H, CZ + b * (B / 2 - .07), 0) for a, b in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))], "metal")
K.add("searchlight", Mesh().lathe([(.2, H), (.05, H + .1), (.05, H + 1.2)], 10, x=CX + 1.3, z=CZ - 1.2).rings([[(CX + 1.3 + r * math.cos(2 * PI * k / 14), H + 1.4 + r * math.sin(2 * PI * k / 14), CZ - 1.2 + z) for k in range(14)] for z, r in ((-.25, .12), (-.1, .28), (.25, .3))]).part(), None, "metal")
K.item("command tower desk", "items/modern/furniture/desk", (CX + 1.0, CZ - 1.3, .1 + 2 * S, 0))

# ------------------------------------------------------------------------------------------------ the crossing: slalom, booms, signs
box("slalom walls", 7.0, .5, 1.1, [(-2.9, .03, -7, 0), (2.9, .03, -15, 0), (-2.9, .03, -23, 0)], "white concrete", "walls of concrete across the lanes, so that nobody could drive through at speed")
def boom(z, s):
    M = Mesh().box(s * 6.0, z, .35, .35, .03, 1.15); N = [Mesh(), Mesh()]
    for k in range(10): N[k % 2].box(s * (5.6 - 1.16 * k), z, 1.16, .1, .95, 1.08)
    return M, N
ms = [boom(z, s) for z, s in ((-3.2, 1), (-31, -1))]
for nm, pick, role in (("boom posts", lambda b: b[0], "metal"), ("booms red", lambda b: b[1][0], "red"), ("booms white", lambda b: b[1][1], "white")):
    M = Mesh()
    for b in ms: M.put(pick(b).V, pick(b).F)
    K.add(nm, M.part(), None, role)
SGX, SGZ, SW, SH = 8.6, 17.0, 4.0, 2.2
box("sector sign posts", .1, .1, 1.07, [(SGX + s * 1.6, .13, SGZ, 0) for s in (-1, 1)], "metal")
box("sector sign", SW, .06, SH, [(SGX, 1.2, SGZ, 0)], "white", "THE SIGN, in English, Russian, French and German")
TEXT = ["YOU ARE LEAVING", "THE AMERICAN SECTOR", "ВЫ ВЫЕЗЖАЕТЕ ИЗ".translate(cyr), "АМЕРИКАНСКОГО СЕКТОРА".translate(cyr), "VOUS SORTEZ", "DU SECTEUR AMERICAIN", "SIE VERLASSEN DEN AMERIKANISCHEN SEKTOR"]
y = 1.2 + SH - .1
for k, t in enumerate(TEXT):
    hh = .26 if k < 2 else .2 if k < 6 else .11; y -= hh + .085
    K.add(f"sign line {k + 1}", lettering.raised(t, h=hh, y=y, z=SGZ + .035, x=SGX, depth=.012), None, "dark")

# ------------------------------------------------------------------------------------------------ the American hut
HX, HZ, HW, HL, HH = 0, 20.0, 2.6, 5.2, 2.6
flat("hut island", HX - 2.1, HZ - 5.2, HX + 2.1, HZ + 3.4, .16, "paving"); flat("hut floor", HX - HW / 2, HZ - HL / 2, HX + HW / 2, HZ + HL / 2, .3, "boards"); box("hut step", 1.0, .35, .08, [(HX + .0, .16, HZ + HL / 2 + .17, 0)], "boards")
t = .1; a, b = HW / 2, HL / 2
for k, (p, q, ops) in enumerate((((-a, b - t / 2), (a, b - t / 2), [op(0, .85, 0, 2.05, FLAT, glass=False)]), ((a, -b + t / 2), (-a, -b + t / 2), [op(0, 1.7, 1.0, 1.95, FLAT)]), ((a - t / 2, b - t), (a - t / 2, -b + t), [op(c, 1.2, 1.0, 1.95, FLAT) for c in (-1.5, 0, 1.5)]), ((-a + t / 2, -b + t), (-a + t / 2, b - t), [op(c, 1.2, 1.0, 1.95, FLAT) for c in (-1.5, 0, 1.5)]))):
    p, q = (HX + p[0], HZ + p[1]), (HX + q[0], HZ + q[1]); K.wall(f"hut wall {k + 1}", p, q, t, .3, .3 + HH, ops, "CHECKPOINT CHARLIE, the third after Alpha and Bravo: a hut of boards in the middle of the street. It was never more than that, for the West did not count this as a border" if not k else None, "hut")
    if not k: K.door(p, q, 0, .3, .85, 2.05, "plain")
box("hut roof", HW + .5, HL + .5, .14, [(HX, .3 + HH, HZ, 0)], "white"); box("hut board", 2.4, .07, .55, [(HX, .3 + HH + .14, HZ + s * (HL / 2 + .1), 0) for s in (-1, 1)], "white")
for s in (-1, 1): K.add(f"hut name {'west' if s > 0 else 'east'}", lettering.raised("CHECKPOINT CHARLIE", h=.17, y=.3 + HH + .33, z=HZ + s * (HL / 2 + .14), depth=.012, sx=s), None, "dark"); K.add(f"hut army {'west' if s > 0 else 'east'}", lettering.raised("U S ARMY", h=.09, y=.3 + HH + .19, z=HZ + s * (HL / 2 + .14), depth=.012, sx=s), None, "dark")
ring = lambda u, w, h_, y: [(u, y + h_ * math.sin(2 * PI * k / 8 + PI / 8), w * math.cos(2 * PI * k / 8 + PI / 8)) for k in range(8)]
K.add("hut sandbags", Mesh().rings([ring(-.27, .1, .03, .09), ring(-.21, .15, .085, .085), ring(0, .165, .1, .085), ring(.21, .15, .085, .085), ring(.27, .1, .03, .09)]).part(at=[[r4(HX - 1.5 + .54 * i + (.27 if c % 2 else 0) + R.uniform(-.02, .02)), r4(.15 + .15 * c), r4(HZ - 3.7 + d * .3), r4(R.uniform(-.1, .1))] for c in range(7) for i in range(6 - c % 2) for d in (0, 1)]), "its sandbags, toward the East", "sacking")
K.item("hut desk", "items/modern/furniture/desk", (HX, HZ - 1.9, .3, 0)); K.item("hut chair", "items/modern/furniture/office-chair", (HX, HZ - 1.0, .3, 0))

# ------------------------------------------------------------------------------------------------ the stand in the West
PX, PZ, PH = -26.0, 3.6, 2.6
box("lookout posts", .14, .14, PH - .33, [(PX + x, .06, PZ + z, 0) for x in (-1.9, 0, 1.9) for z in (-1.1, 1.1)], "timber"); box("lookout beams", 4, .14, .15, [(PX, PH - .27, PZ + z, 0) for z in (-1.1, 1.1)], "timber")
K.floor("lookout deck", (PX - 2, PZ - 1.2, PX + 2, PZ + 1.2), PH, t=.12, role="boards", about="A LOOKOUT, such as stood all along the Wall: visitors climbed it to see over, families to wave to families")
box("lookout rail posts", .1, .1, .88, [(PX + x, PH, PZ - 1.1, 0) for x in (-1.9, 0, 1.9)] + [(PX + x, PH, PZ + 1.1, 0) for x in (-1.9, -.73, .73, 1.9)], "timber"); box("lookout rails", 3.9, .07, .1, [(PX, PH + y_, PZ - 1.1, 0) for y_ in (.45, .92)], "timber"); box("lookout side rails", 2.2, .07, .1, [(PX + s * 1.9, PH + y_, PZ, Q) for s in (-1, 1) for y_ in (.45, .92)], "timber")
K.flight("lookout stair", (PX, PZ + 1.2 + 14 * .28), (PX, PZ + 1.2), 1.3, .06, PH, run=.28, rise=.19, role="timber")
box("lookout back rails", 1.15, .07, .1, [(PX + s * 1.3, PH + y_, PZ + 1.1, 0) for s in (-1, 1) for y_ in (.45, .92)], "timber")

P = K.roles; CON = ["#a8a59c", "#98958c", "#b6b3aa", "#84817a"]; plain = lambda role, c, d: {"parts": P[role], "color": c, "accent": d, "pat": "plaster"}
K.write("berlin-wall", "Berlin Wall with Checkpoint Charlie", era="1961 - 1989", region="Germany, Berlin", railing=False,
        about=("THE BERLIN WALL at CHECKPOINT CHARLIE, as it stood in the 1980s. East Germany closed the border through the city in one night, on 13 August 1961, because its people were leaving by the thousand; for twenty-eight years streets, families and the underground were cut in two. What the West called the Wall was only the last of a row of obstacles: "
               "seen from the East came an inner wall, a fence that rang an alarm, watchtowers, lamps, a patrol road, a strip of raked sand, and then the slabs 3.60 m high that the West painted. At least 140 people were killed at it. Here in the Friedrichstraße stood the crossing for foreigners and Allied soldiers, where in October 1961 American and Soviet tanks faced each other for sixteen hours; on 9 November 1989 it opened. "
               "One can look over from the wooden stand, go into the hut, pass the slalom and climb the command tower. The depth of the strip and the huts' sizes are estimated. (code/tools/archgen/berlin_wall.py)"),
        finish_about="Grey concrete, raked sand, paint on the western side.", stone={"color": CON[0], "accent": CON[3], "pat": "plaster"},
        rules=[*[plain(f"paint {k}", c, c) for k, c in enumerate(("#b8352c", "#2c5d9c", "#e0b32e", "#2f8a55", "#d9d4c8", "#9a4a8c"))], {"parts": P["grass"], "pattern": "materials/grass", "palette": "lawn"}, {"parts": P["sand"], "pattern": "stone/sand", "palette": ["#b5a582", "#a59573", "#c4b591", "#8f8062"]},
               plain("asphalt", "#55565a", "#4b4c50"), {"parts": P["paving"] + P["plates"], "pattern": "floors/flagstones", "palette": CON}, {"parts": P["white concrete"], "pattern": "stone/plaster", "palette": ["#d2cfc4", "#c4c1b6", "#dedbd1", "#aeaba0"]}, plain("pipe", "#b3b0a6", "#a29f95"),
               plain("white", "#e9e6dd", "#d6d3ca"), plain("red", "#b2342b", "#98291f"), plain("dark", "#23262a", "#1b1d20"), {"parts": P["metal"], "pattern": "materials/metal", "palette": ["#7c8084", "#6c7074", "#8e9296", "#56595d"]}, plain("rust", "#7a4a33", "#633a27"),
               {"parts": P["hut"], "pattern": "timber/weatherboard", "palette": ["#e6e3d9", "#dad7cd", "#f0ede4", "#c3c0b6"]}, {"parts": P["boards"] + P["timber"], "pattern": "timber/boards", "palette": ["#9a8a70", "#877860", "#aa9a80", "#6e614d"]}, {"parts": P["sacking"], "pattern": "stone/sand", "palette": ["#a39473", "#8f8162", "#b2a384", "#75694e"]}, {"pattern": "stone/plaster", "palette": CON}])
