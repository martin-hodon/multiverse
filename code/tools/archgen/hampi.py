#!/usr/bin/env python3
"""HAMPI, the Vittala temple's court with the stone chariot, and a stretch of its bazaar street: assets/architecture/hampi.json.

MEASURED: the court's wall (157 by 94 m), the temple's outline, the four halls, the eastern gate tower and the bazaar's two rows from OpenStreetMap, drawn square ((c) OpenStreetMap contributors, ODbL 1.0);
the great hall's fifty-six pillars, 3.6 m high, and its base 1.5 m high (published).
WELL KNOWN: pillars carved each out of one block into a cluster of thin columns, which ring when struck; rearing lions on the outer ones; the deep eaves curved twice; a low brick tower over the shrine; the
chariot with its stone wheels, two small elephants before it; pillared cloisters inside the wall; three gate towers, granite below and brick above.
ESTIMATED: the places of the northern and southern gate towers, all heights but those above, the pillars' grids in the halls, the chariot's measures (about 5 m long, 4.6 m high), the rooms behind the great hall.
CHANGED: the gate towers stand whole; theirs have lost their tops. NOT BUILT: the boulders, the third, outer hall by the eastern gate, the rest of the bazaar (nearly a kilometre) and its tank.

+x the front (east).     python3 code/tools/archgen/hampi.py
"""
import math
import dravida, konark_carve
from castlekit import Keep
from kit import Doc, r4
from meshkit import Mesh, band, mitre, small

Q = math.pi / 2; K = Keep(Doc()); A = K.add
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
BASE = [(0, .3), (.13, .3), (.13, .2), (.38, .12), (.42, .2), (.56, .24), (.66, .1), (.78, .1), (.82, .2), (.94, .22), (1, .05)]      # a moulded base: (share of its height, out)
EAVE = [(-.1, .55), (.5, .42), (1.0, .06), (1.35, -.1), (1.5, -.04), (1.48, .1), (1.05, .28), (.5, .66), (-.1, .8)]                          # the eaves, curved down and up again


# ------------------------------------------------------------------------------------------------ the kit: pillars, bases, halls
def block(h, w=.62, M=None):
    """a pillar of this country: a square shaft left in three cubes with eight-sided lengths between, a capital with four drooping arms"""
    M = M or Mesh(); k = h - .7; M.box(0, 0, w * 1.35, w * 1.35, 0, .2).box(0, 0, w, w, .2, k * .3)
    M.lathe([(w * .5, k * .3 - .02), (w * .5, k * .52)], 8).box(0, 0, w * .98, w * .98, k * .52 - .01, k * .66).lathe([(w * .48, k * .66 - .02), (w * .46, k * .86)], 8).box(0, 0, w * .96, w * .96, k * .86 - .01, k)
    M.lathe([(w * .46, k - .01), (w * .8, k + .1), (w * .8, k + .18), (w * .5, k + .24)], 12).box(0, 0, w * .8, w * .8, k + .2, h)
    for a, b in ((1, 0), (0, 1)): M.box(0, 0, w * (3.0 if a else .55), w * (3.0 if b else .55), h - .3 - .003 * a, h - .003 * a).box(0, 0, w * (2.1 if a else .5), w * (2.1 if b else .5), h - .46, h - .29)
    return M


def musical(h):
    """a pillar of the great hall: a core and, free of it, thin columns with their own bases and heads, all of one stone"""
    M = block(h, .6); k = h - .72
    for t in range(4):
        c, s = math.cos(t * Q), math.sin(t * Q)
        for u in (-.24, 0, .24): M.lathe([(.1, .3), (.1, .42), (.062, .46), (.062, k * .5), (.085, k * .52), (.062, k * .55), (.062, k - .14), (.1, k - .08), (.1, k + .02)], 8, c * .5 - s * u, s * .5 + c * u)
    return M.box(0, 0, 1.2, 1.2, 0, .32).box(0, 0, 1.18, 1.18, k - .02, k + .14)


def base(name, P, h, about=None):
    K.mass(name, P, 0, h, about, "floor", walked=True, railing=False); A(name + " mouldings", band(mitre(P), [(-.1, .0)] + [(o, r4(h * f * .97)) for f, o in BASE[:-1]] + [(-.1, r4(h * .94 * .97))]).part(), None, "mould")


def stairs(name, c, d, w, h, run=.32):
    """a flight against a base: c its middle at the base's face, d the way out; an elephant's trunk in stone curls down either side"""
    n = math.ceil(h / .2); L = n * run + .3; K.flight(name, (c[0] + d[0] * L, c[1] + d[1] * L), c, w, 0, h, run=run, rise=.2001, landing=.3, railing=False)
    P = [(0, 0), (L + .25, 0), (L + .5, .25), (L + .4, .55), (L + .1, .5), (L * .75, .62), (L * .35, h + .15), (.0, h + .35)]; M = Mesh()
    for s in (-1, 1): m = Mesh().plate(P, -.18, .18); o = s * (w / 2 + .19); M.put([(c[0] + d[0] * u - d[1] * (o + q), v, c[1] + d[1] * u + d[0] * (o + q)) for u, v, q in m.V], m.F)
    A(name + " sides", M.part(), None, "mould")


def roof(name, P, y, t=.5, about=None, edge=.9):
    """a flat roof of slabs, its eaves and the brick parapet"""
    C = mitre(P); K.mass(name, P, y, y + t + .3, about, "stone", flatRoof=True); A(name + " eaves", band(C, [(o, r4(y + v - .12)) for o, v in EAVE]).part(kind="roof"), None, "eaves")
    if edge: A(name + " parapet", band(C, [(-.7, y + t + .28), (-.15, y + t + .28), (-.02, y + t + .4), (-.02, y + t + .5), (-.15, y + t + .6), (-.15, y + t + edge), (-.7, y + t + edge)]).part(), None, "brick")


def hall(name, R, h, H, nx, nz, doors, about=None, w=.6, clear=None, lions=False):
    """an open pillared hall on R: its base h high, pillars H high in nx by nz, left out where `clear`, stairs on `doors` [(side, width)]"""
    x0, z0, x1, z1 = R; base(f"{name} base", rect(*R), h, about); g = lambda a, b, n, i: a + .8 + (b - a - 1.6) * i / (n - 1)
    pl = [(g(x0, x1, nx, i), g(z0, z1, nz, j), i in (0, nx - 1), j in (0, nz - 1)) for i in range(nx) for j in range(nz)]; pl = [p for p in pl if not clear or not clear(p[0], p[1])]
    A(f"{name} pillars", block(H, w).part(at=[[r4(x), h, r4(z), 0] for x, z, _, _ in pl]), None, "pillar"); roof(f"{name} roof", rect(*R), h + H)
    for s, ww in doors: d = {"e": (1, 0), "w": (-1, 0), "n": (0, -1), "s": (0, 1)}[s]; stairs(f"{name} stairs {s}", ((x1 if d[0] > 0 else x0) if d[0] else (x0 + x1) / 2, (z1 if d[1] > 0 else z0) if d[1] else (z0 + z1) / 2), d, ww, h)
    if lions: YALI.extend([(x, h, z, (0 if z > (z0 + z1) / 2 else math.pi) if b else (Q if x > (x0 + x1) / 2 else -Q)) for x, z, a, b in pl if a or b])


# ------------------------------------------------------------------------------------------------ the great hall
YALI = []; HB, HP = 1.5, 3.6
OUT = [(-5, -15), (10, -15), (10, -11), (17.6, -11), (17.6, -5.6), (21.6, -5.6), (21.6, 5.6), (17.6, 5.6), (17.6, 11), (10, 11), (10, 15), (-5, 15)]
base("great hall base", OUT, HB, "THE GREAT HALL (the maha mantapa), on a moulded base ")
GX, GZ = [-4.1, -.7, 2.7, 6.1, 9.1, 12.9, 16.7, 20.7], [-14.1, -10.1, -7.3, -4.7, -1.75, 1.75, 4.7, 7.3, 10.1, 14.1]
inside = lambda x, z: -5 < x < 21.6 and (abs(z) < 5.6 if x > 17.6 else abs(z) < 11 if x > 10 else abs(z) < 15)
PT = [(x, z) for x in GX for z in GZ if inside(x, z) and not (abs(z) < 2 and x < 9) and not (abs(z) in (7.3,) and x < 12)]
edge = lambda x, z: not all(inside(x + a, z + b) for a, b in ((1.4, 0), (0, 1.4), (0, -1.4)))
A("singing pillars", musical(HP).part(at=[[x, HB, z, 0] for x, z in PT]), "THE SINGING PILLARS: each of one stone, its thin columns cut free of the core; struck, they ring", "pillar")
for x, z in PT:
    if edge(x, z): YALI.append((x, HB, z, Q if not inside(x + 1.4, z) else 0 if z > 0 else math.pi))
roof("great hall roof", OUT, HB + HP, about="slabs of granite, the eaves curved twice, as if they were timber", edge=1.1)
stairs("great hall stairs east", (21.6, 0), (1, 0), 3.4, HB); [stairs(f"great hall stairs {nm}", (2.5, 15 * s), (0, s), 3.4, HB) for nm, s in (("north", -1), ("south", 1))]
# brick pavilions along its roof, and the kit's small shrines
ry = HB + HP + .5 + .28
for k, (x, z, w, l) in enumerate(((16, 0, 2.2, 5.0), (8.6, -13.4, 2.0, 1.9), (8.6, 13.4, 2.0, 1.9), (-3.4, -13.4, 2.0, 1.9), (-3.4, 13.4, 2.0, 1.9), (16.3, -9.6, 1.9, 1.9), (16.3, 9.6, 1.9, 1.9))):
    A(f"roof pavilion {k + 1}", Mesh().box(0, 0, w, l, 0, 1.4).box(0, 0, w + .4, l + .4, 1.4, 1.62).box(0, 0, w * .8, l * .8, 1.62, 2.1).lathe([(.62 * w * .5, 2.08), (.8 * w * .5, 2.3), (.62 * w * .5, 2.75), (.12, 3.0), (.16, 3.1), (.03, 3.4)], 8).part(at=[[x, ry, z, 0]]), "small pavilions of brick and stucco along the edge" if not k else None, "brick")

# ------------------------------------------------------------------------------------------------ the closed hall, the shrine and its tower
BX0, BZ, TH = -49.0, 9.4, 1.0; CL = HB + HP + .7                                     # its west end, half its width; its ceiling
body = [(-5, -BZ), (-5, BZ), (-16, BZ), (-16, 14), (-21, 14), (-21, BZ), (BX0, BZ), (BX0, -BZ), (-21, -BZ), (-21, -14), (-16, -14), (-16, -BZ)]
base("temple base", body, HB, "the closed hall, and behind it the shrine with a dark walk round it")
W = lambda nm, a, b, ops=(), ab=None: K.wall(nm, a, b, TH, HB, CL, ops, ab); way = lambda w, h: {"at": 0, "width": w, "sill": 0, "springing": h, "head": {"profile": "flat"}, "glass": False}
t = TH / 2 + .15
W("hall front", (-5 - t, -BZ + .15), (-5 - t, BZ - .15), [way(2.4, 3.2)], "the door from the great hall"); W("temple back", (BX0 + t, BZ - .15), (BX0 + t, -BZ + .15))
for s in (-1, 1):
    nm = "north" if s < 0 else "south"; z = s * (BZ - t); W(f"hall wall {nm} 1", (-5 - t - TH / 2, z), (-15.9, z)); W(f"hall wall {nm} 2", (BX0 + t + TH / 2, z), (-21.1, z)); c = (-15.9, z), (-21.1, z); W(f"hall door {nm}", *c, [way(2.0, 3.0)])
    A(f"porch pillars {nm}", block(HP, .6).part(at=[[x, HB, s * zz, 0] for x in (-16.7, -20.3) for zz in (13.3, 10.3)]), None, "pillar"); roof(f"porch roof {nm}", rect(-21, min(s * BZ, s * 14), -16, max(s * BZ, s * 14)), HB + HP, edge=0); stairs(f"porch stairs {nm}", (-18.5, s * 14), (0, s), 2.4, HB)
W("vestibule wall", (-27, -BZ + t + TH / 2), (-27, BZ - t - TH / 2), [way(2.2, 3.0), {**way(1.6, 2.6), "at": 6.2}, {**way(1.6, 2.6), "at": -6.2}])
SX, SH = -38.0, 4.4
for nm, a, b, o in (("front", (SX + SH, -SH - .5), (SX + SH, SH + .5), [way(1.7, 2.8)]), ("back", (SX - SH, SH + .5), (SX - SH, -SH - .5), []), ("north", (SX + SH - .5, -SH), (SX - SH + .5, -SH), []), ("south", (SX - SH + .5, SH), (SX + SH - .5, SH), [])): W(f"shrine {nm}", a, b, o)
A("closed hall pillars", block(CL - HB, .62).part(at=[[x, HB, z, 0] for x in (-9.4, -12.9, -19.1, -23.4) for z in (-5.2, -1.9, 1.9, 5.2)]), None, "pillar")
PI = Mesh().box(0, .1, .4, .3, 0, CL - HB - .3).box(0, .12, .62, .38, 0, .35).box(0, .12, .7, .4, CL - HB - .75, CL - HB - .5); pl = [[r4(x), HB, r4(s * (BZ - .15)), 0 if s > 0 else math.pi] for s in (-1, 1) for x in [-6.5 - 2.0 * i for i in range(5)] + [-22.6 - 2.3 * i for i in range(12)]] + [[BX0 + .15, HB, -8.4 + 2.1 * i, -Q] for i in range(9)]
A("wall pilasters", PI.part(at=pl), None, "stone")
NI = Mesh().box(0, .06, .9, .3, 0, 1.6).box(0, .1, 1.2, .4, 1.6, 1.78).box(0, .08, .8, .34, 1.78, 2.05).lathe([(.34, 2.0), (.42, 2.2), (.3, 2.5), (.05, 2.75)], 8, 0, .06)
A("wall shrines", NI.part(at=[[p[0] - 1.15, p[1] + .3, p[2], p[3]] for p in pl[17 - 12:17:2] + pl[17 + 5::2][:6]]), "small shrines carved between the pilasters")
for nm, r in (("hall", (-27, -BZ + .1, -5.1, BZ - .1)), ("shrine", (BX0 + .1, -BZ + .1, -27, BZ - .1))): A(f"{nm} air", {"type": "interior", "plan": {"rect": [r4(r[2] - r[0] - 1), r4(2 * BZ - 1.4)]}, "height": r4(CL - HB), "at": [[r4((r[0] + r[2]) / 2), HB, 0, 0]]})
BR = rect(BX0, -BZ, -5.1, BZ); roof("temple roof", BR, CL, edge=1.0)
dravida.vimana(lambda nm, d, about=None: A(nm, d, about, "brick"), "tower", SX, CL + .8, 0, 8.6, [(6.4, 2.1), (4.7, 1.8)], shikhara="square", stupi=1.3, about="the low tower of brick and stucco over the shrine")
A("empty throne", Mesh().box(0, 0, 1.6, 2.2, 0, .5).box(0, 0, 1.3, 1.9, .5, .7).box(0, 0, 1.5, 2.1, .7, .9).part(at=[[SX - 2.2, HB, 0, 0]]), "the throne of Vittala (Vishnu), empty: the image is gone")

# ------------------------------------------------------------------------------------------------ the stone chariot
CX = 35.5; C = lambda e, L=2.75, w=1.45: [(CX - L - e, -w - e), (CX + L + e, -w - e), (CX + L + e, w + e), (CX - L - e, w + e)]
A("chariot base", band(lambda e: C(e), [(-1.2, 0), (.3, 0), (.3, .22), (.16, .3), (.16, .62), (.28, .7), (.28, .86), (.1, .95), (.1, 1.05), (-1.2, 1.05)]).part(), "THE STONE CHARIOT, in truth a shrine for Garuda, the eagle who carries Vishnu, built of blocks fitted so that one hardly sees the joints")
K.mass("chariot floor", rect(CX - 1.7, -.4, CX + 1.7, .4), 0, 1.04)
M = Mesh(); X = CX + .55
for z in (-1.15, 1.15): M.box(X, z, 2.5, .22, 1.04, 2.85)
M.box(X + 1.14, 0, .22, 2.1, 1.04, 2.85).box(X - 1.14, -.83, .22, .5, 1.04, 2.85).box(X - 1.14, .83, .22, .5, 1.04, 2.85).box(X - 1.14, 0, .22, 1.2, 2.5, 2.85)
for sx in (-1, 1):
    for sz in (-1, 1): M.box(X + sx * 1.18, sz * 1.2, .34, .34, 1.04, 2.86).box(X + sx * 1.18, sz * 1.2, .44, .44, 1.04, 1.3).box(X + sx * 1.18, sz * 1.2, .46, .46, 2.55, 2.75)
for z in (-1.28, 1.28): [M.box(X + u, z, .16, .14, 1.04, 2.84) for u in (-.55, 0, .55)]
A("chariot shrine", M.box(X, 0, 2.75, 2.7, 2.84, 3.05).part(), None)
cc = lambda e: [(X - 1.35 - e, -1.32 - e), (X + 1.35 + e, -1.32 - e), (X + 1.35 + e, 1.32 + e), (X - 1.35 - e, 1.32 + e)]
A("chariot eaves", band(cc, [(-.5, 3.02), (.25, 3.0), (.62, 2.78), (.74, 2.82), (.7, 2.93), (.3, 3.2), (-.5, 3.3)]).part(kind="roof"), None, "eaves"); K.mass("chariot roof", cc(-.3), 3.28, 3.65, None, flatRoof=True); K.mass("chariot tower's stump", cc(-.55), 3.65, 4.2, "on it stood a small tower of brick, taken down in the nineteenth century", flatRoof=True)
M = Mesh(); R = .78
for z0, z1, r in ((.0, .3, R), (.28, .36, R * .9), (.28, .44, R * .34), (.42, .56, .14)): n = 28; M.rings([[(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)] for z in (z0, z1)])
for rr, n, s in ((R * .86, 24, .07), (R * .58, 16, .12)):
    for k in range(n): a = 2 * math.pi * k / n; c, t_ = rr * math.cos(a), rr * math.sin(a); M.rings([[(c + q * s * math.cos(a) - w_ * s * .7 * math.sin(a), t_ + q * s * math.sin(a) + w_ * s * .7 * math.cos(a), z) for q, w_ in ((-1.2, 0), (0, -1), (1.1, 0), (0, 1))] for z in (.25, .42)])
A("chariot wheels", M.part(at=[[r4(CX + u), R + .02, s * 1.68, 0 if s > 0 else math.pi] for u in (-1.55, 1.55) for s in (-1, 1)]), "the wheels, lotus in lotus: they could once be turned", "figures")
A("chariot elephants", small(*konark_carve.elephant("down", False, .018), 1500, 1.2).part(at=[[CX - 3.75, .0, s * .95, math.pi] for s in (-1, 1)]), "two small elephants before it, put where horses had stood", "figures")
K.flight("chariot steps", (CX - 2.95 - 6 * .26, 0), (CX, 0), .7, 0, 1.05, run=.26, rise=.18, railing=False, landing=.3)

# ------------------------------------------------------------------------------------------------ the halls round it
hall("eastern hall", (38, -33.5, 56, -15.5), 1.2, 3.5, 7, 7, [("s", 2.8), ("e", 2.8), ("w", 2.8)], "the hall of festivals", clear=lambda x, z: abs(x - 47) < 2 and abs(z + 24.5) < 2, lions=True)
hall("wedding hall", (18, 19.5, 34.5, 36), 1.2, 3.5, 6, 6, [("n", 2.8), ("e", 2.8), ("w", 2.8)], "THE WEDDING HALL (kalyana mantapa), where the god was married every year on the dais in its middle", clear=lambda x, z: abs(x - 26.25) < 2 and abs(z - 27.75) < 2, lions=True)
A("wedding dais", Mesh().box(26.25, 27.75, 3.2, 3.2, 1.19, 1.5).box(26.25, 27.75, 2.9, 2.9, 1.5, 1.9).box(26.25, 27.75, 3.2, 3.2, 1.9, 2.05).part(), None, "mould")
K.flight("dais steps", (26.25, 27.75 - 1.6 - 1.3), (26.25, 27.75), 1.2, 1.2, 2.05, run=.3, rise=.2126, railing=False, landing=.3)
hall("hundred-pillared hall", (-56, 27.5, -27.5, 43.6), 1.2, 3.3, 12, 8, [("n", 3.0)], "the hall of a hundred pillars, against the southern wall", w=.55)
hall("northern hall", (-76.5, -39, -43, -25.5), 1.0, 3.2, 12, 5, [("s", 3.0)], None, w=.55)
V = sorted(YALI); A("rearing lions", small(*konark_carve.gajasimha(.03, False), 620, 2.5).part(at=[[r4(x + .55 * math.sin(w)), r4(y + .28), r4(z + .55 * math.cos(w)), r4(w - Q)] for x, y, z, w in V]), "YALIS, rearing lions on the backs of elephants, on the outer pillars", "figures")
A("lions' feet", Mesh().box(0, 0, .6, 1.2, 0, .3).part(at=[[r4(x + .6 * math.sin(w)), y, r4(z + .6 * math.cos(w)), r4(w)] for x, y, z, w in V]), None, "stone")

# ------------------------------------------------------------------------------------------------ the wall, its cloister, the gate towers
X0, X1, Z0, Z1 = -79.0, 79.0, -48.5, 44.5; KIT = dravida.GopuramKit(); ROLE = {"granite": "stone", "passage": "stone", "pilasters": "stone", "koshtas": "stone", "koshta figures": "stone", "doors": "wood", "kalashas": "stucco", "windows": "dark", "hollows": "dark"}
GATE = {"east": ((X1 - 4.5, .0), Q, 13.5, 9.0, 15.5), "north": ((4.0, Z0 + 3.5), math.pi, 12.0, 7.6, 13.5), "south": ((4.0, Z1 - 3.5), 0, 12.0, 7.6, 13.5)}
for nm, (c, yaw, L, D, H) in GATE.items():
    top, g = dravida.gopuram(lambda n, d, about=None: A(n, d, about, "tmp"), f"{nm} tower", (*c, yaw), L, D, H, 3, KIT, HB=5.0, pw=2.9, about="THE EASTERN GATE TOWER (gopuram): granite to its cornice, above it three storeys of brick, which have lost most of their stucco" if nm == "east" else None)
    for k, v in g.items(): K.roles.setdefault(ROLE.get(k, "brick"), []).extend(v)
g = KIT.emit(lambda n, d, about=None: A(n, d, about, "tmp"), "gate towers'")
for k, v in g.items(): K.roles.setdefault("stucco" if k == "figures" else "brick", []).extend(sum(v, []) if k == "figures" else v)
GAP = {"n": (4.0, 6.2), "s": (4.0, 6.2), "e": (0.0, 6.9), "w": None}; WH, CD, CP = 4.6, 5.0, 3.0      # the wall's height; the cloister's depth, its pillars' height
SIDE = {"n": ((X0, Z0), (X1, Z0), (0, 1)), "s": ((X0, Z1), (X1, Z1), (0, -1)), "e": ((X1, Z0), (X1, Z1), (-1, 0)), "w": ((X0, Z0), (X0, Z1), (1, 0))}; CPL = []
for s, (a, b, n) in SIDE.items():
    i = 0 if n[1] else 1; lo, hi = a[i], b[i]; at = lambda u, o: (u, a[1] + n[1] * o) if i == 0 else (a[0] + n[0] * o, u)
    cut = [(lo, GAP[s][0] - GAP[s][1]), (GAP[s][0] + GAP[s][1], hi)] if GAP[s] else [(lo, hi)]
    for k, (u, v) in enumerate(cut):
        e0, e1 = (u - .5 if u == lo and i == 0 else u + .5 if u == lo else u), (v + .5 if v == hi and i == 0 else v - .5 if v == hi else v)
        K.wall(f"court wall {s}{k + 1}", at(e0, 0), at(e1, 0), 1.0, 0, WH, about="the court's wall" if s == "n" and not k else None); K.wall(f"court wall coping {s}{k + 1}", at(e0, 0), at(e1, 0), 1.3, WH, WH + .35, role="mould")
        u0, v0 = (u + (.5 if i == 0 else .5 + CD) if u == lo else u), (v - (.5 if i == 0 else .5 + CD) if v == hi else v)      # the cloister against it
        for p0, p1 in ([(u0, -57.0), (-26.5, v0)] if s == "s" and k == 0 else [(u0, v0)]):
            pa, pb = at(p0, .5), at(p1, .5 + CD); R = (min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1])); j = len([1 for nme in K.D.parts if nme.startswith("cloister floor")]) + 1
            K.mass(f"cloister floor {j}", rect(*R), 0, .5, "the pillared cloister inside the wall" if j == 1 else None, "floor", walked=True, railing=False); K.mass(f"cloister roof {j}", rect(*R), .5 + CP, .5 + CP + .4, None, flatRoof=True)
            m = round((p1 - p0) / 2.7); CPL += [[*map(r4, (at(p0 + (p1 - p0) * (q + .5) / m, .5 + o)[0], .5, at(p0 + (p1 - p0) * (q + .5) / m, .5 + o)[1])), 0] for q in range(m) for o in (.6, 2.5, CD - .5)]
A("cloister pillars", block(CP, .5).part(at=CPL), None, "pillar")

# ------------------------------------------------------------------------------------------------ the bazaar
BP, ROOFS = [], []
for k, (x, za, zb) in enumerate(((85.5, -147, -69.5), (105.7, -151, -88.5), (105.7, -85.5, -6))):
    R = (x - 2.6, za, x + 2.6, zb); nm = f"bazaar row {k + 1}"; K.mass(nm, rect(*R), 0, .6, "THE BAZAAR: two rows of pillared stalls along the street to the north, where, travellers wrote, horses were sold, and cloth, and jewels" if not k else None, "floor", walked=True, railing=False)
    ROOFS.append((nm + " roof", rect(x - 2.9, za - .2, x + 2.9, zb + .2), 3.3, 3.7)); m = round((zb - za - 1) / 2.6); BP += [[r4(x + o), .6, r4(za + .5 + (zb - za - 1) * q / m), 0] for q in range(m + 1) for o in (-2.1, 0, 2.1)]
    d = 1 if x < 95 else -1; [K.flight(f"{nm} step {j + 1}", (x + d * (2.6 + .96), za + (zb - za) * f), (x, za + (zb - za) * f), 2.4, 0, .6, run=.32, rise=.2001, railing=False) for j, f in enumerate((.2, .5, .8))]
A("bazaar pillars", block(2.7, .46).part(at=BP), None, "pillar")
for r in ROOFS: K.mass(*r, flatRoof=True)

GR = ["#a8977c", "#94836a", "#b9a98d", "#7f7059"]; BK = ["#a5765a", "#8f624a", "#b78a6c", "#7a523d"]; R_ = K.roles; R_.pop("tmp", None)
K.write("hampi", "Hampi, the Vittala Temple", era="1450 - today", region="India (Hampi, Karnataka)", railing=False, signature=["chariot wheels", "chariot shrine", "singing pillars", "great hall roof eaves", "east tower tala 1"],
        about=("HAMPI was Vijayanagara, for two hundred years the capital of the south of India and, those who saw it said, as large as Rome. This is its finest temple, that of Vittala, a form of Vishnu, begun in the fifteenth century and made splendid under King Krishnadevaraya after 1509: a walled court with three gate towers, "
               "the great hall whose pillars ring like bells when struck, halls for weddings and festivals, and in the midst the stone chariot, which everybody in India knows from the fifty-rupee note. From its eastern gate a street of pillared stalls ran on for nearly a kilometre; the beginning of it stands here. In 1565 the city was taken, plundered for months and left. "
               "Heights and the inner rooms are estimated; the gate towers are shown whole. Plan: OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/hampi.py)"),
        finish_about="Warm grey granite; brick above, with what is left of the stucco.", stone={"color": GR[0], "accent": GR[1], "pat": "ashlar"},
        rules=[{"parts": R_.get("dark", []), "color": "#3a2a20", "accent": "#2d2018", "pat": "plaster"}, {"parts": R_.get("wood", []), "pattern": "timber/planks", "palette": "cherry"}, {"parts": R_["stucco"], "pattern": "stone/plaster", "palette": ["#c9b08e", "#b89c79", "#d6c1a2", "#a58a69"]}, {"parts": R_["brick"], "pattern": "stone/brick", "palette": BK},
               {"parts": R_["floor"], "surface": "floor", "pattern": "floors/flagstones", "palette": GR}, {"parts": R_["floor"] + R_["mould"] + R_["pillar"] + R_["figures"], "pattern": "stone/granite", "palette": GR}, {"pattern": "stone/ashlar", "palette": GR}])
