#!/usr/bin/env python3
"""THE HOYSALESWARA TEMPLE at Halebidu (1121-1160 and later): assets/architecture/hoysaleswara.json.

MEASURED: the temple's outline, its two halls 24 m apart, its porches and the two Nandi halls' places from OpenStreetMap, drawn square to its own axis ((c) OpenStreetMap contributors, ODbL 1.0);
the walk round it some 4.5 m wide, the eaves some 7.6 m over it (published).
WELL KNOWN: twin shrines on sixteen-pointed stars (four squares turned in one another), a terrace that follows the star's every angle; friezes laid one on the other: elephants, lions, scrolls, horsemen,
scrolls, the epics, sea beasts, geese; over them a row of large figures on the western half, on the eastern pierced stone windows between lathe-turned pillars; small shrines by the stairs; the towers lost.
ESTIMATED: the friezes' heights, the pillars' places, the Nandis' size, the Surya shrine behind the southern one. NOT BUILT: the two hundred and forty figures one by one (ten models stand in for them),
the small shrines let into the walls, the later props.

+x the front (true east).     python3 code/tools/archgen/hoysala.py
"""
import math
import chola_carve, konark_carve
from castlekit import Keep
from chinese_towers import along, sides
from kit import Doc, r4
from meshkit import Mesh, band, mitre, rect_contour, small

Q = math.pi / 2; K = Keep(Doc()); A = K.add
P0, F0, C0, E0 = 1.6, 2.4, 7.7, 9.2                                                  # the terrace, the floor, the ceiling, the eaves' slab's top
AX, SX, RO = 12.0, -12.4, 5.9; RI = RO * math.cos(math.pi / 4) / math.cos(math.pi / 4 - math.pi / 16)   # the shrines' axes at z +-AX, the stars' middles, the points and the re-entrants of four squares
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def outline(star):
    """the temple's plan from its north-east corner round by east and south; `star` the points of a shrine from its root on the vestibule's south side round by west"""
    S = [(7.2, 0), (7.2, 1.5), (4.6, 1.5), (4.6, 5.2), (7.0, 5.2), (7.0, AX - 3.2), (11.4, AX - 3.2), (11.4, AX + 3.2), (7.0, AX + 3.2), (7.0, AX + 6.4), (4.6, AX + 6.4), (4.6, 23.2), (-4.2, 23.2), (-4.2, AX + 6.4), (-6.6, AX + 6.4), (-6.6, AX + 3.1)]
    S += star + [(-6.6, AX - 3.1), (-6.6, 5.2), (-4.2, 5.2), (-4.2, 1.5), (-6.6, 1.5)]
    return [p for p in S[1:]] + [(x, -z) for x, z in S[:0:-1]]


star = [(SX + (RO if k % 2 == 0 else RI) * math.cos(t), AX + (RO if k % 2 == 0 else RI) * math.sin(t)) for k in range(4, 29) for t in [math.pi * k / 16]]
star = [p for p in star if abs(p[1] - AX) > 3.1 or p[0] < SX]
PL = outline(star); C = mitre(PL); SD = sides(PL)
# the terrace's own outline: the same, four metres and a half out, its small re-entrants filled
far = [(SX + (RO + 4.6 if k % 2 == 0 else RI + 4.6) * math.cos(t), AX + (RO + 4.6 if k % 2 == 0 else RI + 4.6) * math.sin(t)) for k in range(7, 26) for t in [math.pi * k / 16]]
E_ = [(10.8, 0), (10.8, AX - 7.2), (15.4, AX - 7.2), (15.4, AX + 7.2), (11.2, AX + 7.2), (11.2, AX + 10.4), (8.8, AX + 10.4), (8.8, 27.4), (-8.4, 27.4), (-8.4, AX + 10.2)]
far = [p for p in far if p[1] > 2.0 and p[1] < AX + 10.2]; TP = E_[1:] + far + [(-13.0, 1.2)]; TP = TP + [(x, -z) for x, z in TP[::-1]]; TC = mitre(TP)

# ------------------------------------------------------------------------------------------------ the terrace
LV = [(.35, .30), (.2, .22), (.42, .16), (.28, .2), (.35, .1)]
K.mass("terrace", TP, 0, P0, "THE TERRACE, which follows the star's every angle and leaves a walk round the temple", "floor", walked=True, railing=False)
y = 0
for k, (h, e) in enumerate(LV): A(f"terrace course {k + 1}", band(TC, [(-.1, y), (e, y), (e + (.05 if k % 2 else 0), y + h * .5), (e, y + h - .03), (-.1, y + h - .03)]).part(), None, "stone" if k % 2 == 0 else "scroll"); y += h
ST = [((11.4, s * AX), (1, 0), 4.2) for s in (-1, 1)] + [((.2, s * 23.2), (0, s), 3.6) for s in (-1, 1)]                # the four doors: the wall's middle, the way out, the stair's width
DR = {0: 15.4, 1: 15.4, 2: 27.4, 3: 27.4}
for k, (c, d, w) in enumerate(ST):
    nm = ("north-east", "south-east", "north", "south")[k]; o = DR[k]; a = lambda u, v=0.0: (d[0] * u - d[1] * v + (c[0] if d[1] else 0), d[1] * u + d[0] * v + (c[1] if d[0] else 0))
    n = math.ceil(P0 / .18); K.flight(f"terrace stair {nm}", a(o + n * .32), a(0), w, 0, P0, run=.32, rise=.18, role="stone", railing=False, about="the stairs, a small shrine either side of them" if not k else None)
    m = 5; u0 = abs(c[0] * d[0] + c[1] * d[1]); K.flight(f"door stair {nm}", a(u0 + m * .32), a(0), 2.2, P0, F0, run=.32, rise=.161, role="stone", railing=False)

# ------------------------------------------------------------------------------------------------ the walls: friezes, figures, windows
K.mass("temple base", PL, P0 - .05, F0, "the temple's floor", "floor", walked=True, railing=False)
WT, GAP, Y8 = 1.0, 1.3, P0 + 2.24                                                   # the walls' thickness, half a doorway with its jambs, the friezes' head
isdoor = lambda c: any(math.dist(c, q) < .6 for q, _, _ in ST)


def strip(line, prof):
    """a moulding along a piece of the outline: line [(corner or side, None | how far along the side from its middle), ...], prof [(out, y), ...] a loop"""
    def at(i, g, o):
        if g is None: return C(o)[i]
        c, L, w, e, n = SD[i]; return c[0] + e[0] * g + n[0] * o, c[1] + e[1] * g + n[1] * o
    return Mesh().rings([[(x, y, z) for o, y in prof for x, z in [at(i, g, o)]] for i, g in line])


def pieces():
    """the outline between the doors, doorway to doorway"""
    N = len(PL); D = [i for i in range(N) if isdoor(SD[i][0])]
    return [[(a, GAP)] + [(i % N, None) for i in range(a + 1, (b if b > a else b + N) + 1)] + [(b, -GAP)] for a, b in zip(D, D[1:] + D[:1])]


def strips(prof):
    M = Mesh()
    for l in pieces(): m = strip(l, prof); M.put(m.V, m.F)
    return M


off = lambda x, z: any(math.dist((x, z), c) < GAP + .35 for c, _, _ in ST)            # (clear of the doors)
y = P0; RELIEFS = {"elephants": (lambda: konark_carve.elephant("down", True, .03), 150, .43), "lions": (lambda: konark_carve.lion(.05), 84, .32), "horsemen": (lambda: konark_carve.horse("gallop", True, .03), 150, .38)}
for k, (nm, h) in enumerate((("elephants", .36), ("lions", .26), ("scrolls", .24), ("horsemen", .30), ("scrolls", .24), ("epics", .34), ("sea beasts", .26), ("geese", .24))):
    o = .5 - .045 * k; A(f"frieze {k + 1}, {nm}", strips([(-.1, y), (o, y), (o, y + h - .05), (o + .07, y + h - .04), (o + .07, y + h), (-.1, y + h)]).part(), "THE FRIEZES, no stretch like another: elephants for strength at the foot, lions, creepers, horsemen for speed, the two great epics, sea beasts, geese" if not k else None, "march" if nm in ("epics", "sea beasts", "geese") else "scroll" if nm == "scrolls" else "ground")
    if nm in RELIEFS: f, n, ev = RELIEFS[nm]; A(f"{nm} in the frieze", small(*f(), n, h - .08, .0).part(at=along(PL, y + .005, ev, out=o + .015, end=.24, skip=off)), None, "figures")
    y += h
A("sill wall", strips([(-WT, F0 - .02), (.1, F0 - .02), (.1, Y8 + .25), (-WT, Y8 + .25)]).part(), None)
west = [i for i in range(len(PL)) if PL[i][0] < -4.1]; west = west[next(j for j in range(len(west)) if west[j - 1] != west[j] - 1):] + west[:next(j for j in range(len(west)) if west[j - 1] != west[j] - 1)]
W_ = [(i, None) for i in west]; HB, HT = Y8 + .25, C0
A("west wall", strip(W_, [(-WT + .01, HB - .02), (0, HB - .02), (0, HT + .02), (-WT + .01, HT + .02)]).part(), "the western half, closed, for the shrines")
A("figures' ledge", strip(W_, [(-.1, HB), (.42, HB), (.42, HB + .1), (.3, HB + .16), (-.1, HB + .16)]).part(), None)
A("wall moulding", strip(W_, [(-.1, 6.15), (.3, 6.2), (.42, 6.3), (.3, 6.42), (-.1, 6.45)]).part(), None, "scroll")
onwest = lambda c: c[0] < -4.1
SW = [s for s in SD if onwest(s[0])]; PWT = []
for c, L, w, e, n in SW:
    m = max(1, round((L - .3) / 1.0)); PWT += [(c[0] + e[0] * (L - .3) * ((i + .5) / m - .5), c[1] + e[1] * (L - .3) * ((i + .5) / m - .5), n, w) for i in range(m)]
seat = lambda y, out, P=PWT: [[r4(x + n[0] * out), r4(y), r4(z + n[1] * out), r4(w)] for x, z, n, w in P]
MODELS = [lambda k=k: chola_carve.god(k, .028) for k in range(5)] + [lambda k=k: konark_carve.maiden(k, .028) for k in (0, 2, 4)] + [lambda k=k: chola_carve.dancer(k, .03) for k in (1, 4)]
for k, f in enumerate(MODELS): A(f"wall figures {k + 1}", small(*f(), 520, 1.45, -.06).part(at=seat(HB + .15, .2)[k::len(MODELS)]), "THE LARGE FIGURES: gods, goddesses and dancers, each under a canopy of leaves" if not k else None, "figures")
cv = lambda r, y, n=9: [(r * math.cos(math.pi * i / n), y + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
M = Mesh(); a, b = cv(.36, 0), cv(.47, .0)
M.rings([[(p[0], p[1], -.05), (q[0], q[1] * 1.12, -.05), (q[0], q[1] * 1.12, .34), (p[0], p[1], .34)] for p, q in zip(a, b)]); [M.lathe([(.06, .1 + .28 * math.sin(t)), (.1, .16 + .3 * math.sin(t)), (.02, .3 + .3 * math.sin(t))], 6, .42 * math.cos(t), .24) for t in (.5, 1.57, 2.64)]
A("canopies", M.part(at=seat(5.62, 0)), "canopies of leaves", "figures")
M = Mesh().box(0, .06, .1, .2, 0, 1.0).box(0, .1, .34, .3, .0, .12).box(0, .1, .3, .28, .42, .5)
for i in range(4): M.box(0, .08, .42 - .09 * i, .32 - .05 * i, .52 + .13 * i, .62 + .13 * i, .85)
A("wall turrets", M.part(at=seat(6.43, 0)), "small towers on slender pilasters over them")

# the eastern half: pierced stone between lathe-turned pillars
TURN = [(.46, 0), (.46, .3), (.4, .36), (.42, .6), (.3, .7), (.34, .8), (.4, 1.05), (.4, 1.25), (.3, 1.4), (.25, 1.46), (.34, 1.52), (.34, 1.58), (.25, 1.64), (.27, 2.0), (.36, 2.22), (.38, 2.36), (.28, 2.52), (.22, 2.58), (.3, 2.64), (.22, 2.7), (.24, 2.85), (.44, 3.0), (.44, 3.1), (.3, 3.2)]
def turned(h, r=1.0, cap=1.1):
    """a pillar turned on a lathe: bell, disc, pot, its square foot and its cross-armed head, h high"""
    k = (h - .55) / 3.2; return Mesh().box(0, 0, 1.0 * r, 1.0 * r, 0, .2).lathe([(a * r, .18 + b * k) for a, b in TURN], 20).box(0, 0, cap, .42 * r, h - .4, h).box(0, 0, .42 * r, cap, h - .38, h - .01)
EAST = [s for s in SD if not onwest(s[0]) and not isdoor(s[0])]; WIN, POST = [], []
for c, L, w, e, n in EAST:
    m = max(1, round(L / 2.1)); WIN.append((c, L, w, n)); POST += [(c[0] + e[0] * L * (i / m - .5), c[1] + e[1] * L * (i / m - .5), n, w) for i in range(1, m)]
CN = C(-.5); corner = [CN[i] for i in range(len(PL)) if PL[i][0] > -4.1]
p = [[r4(x - n[0] * .5), HB, r4(z - n[1] * .5), r4(w)] for x, z, n, w in POST] + [[r4(x), HB, r4(z), 0] for x, z in corner]
A("outer pillars", turned(HT - HB, .72, .9).part(at=p), None, "pillar")
for k, L in enumerate(sorted({r4(L) for _, L, _, _ in WIN})):
    A(f"pierced windows {k + 1}", {"type": "box", "width": r4(L - .9), "length": .16, "height": r4(HT - HB - .45), "at": [[r4(c[0] - n[0] * .5), HB, r4(c[1] - n[1] * .5), r4(w)] for c, l, w, n in WIN if r4(l) == L]}, "windows of pierced stone, that leave the hall in dusk" if not k else None, "jali")
M = Mesh()
for c, L, w, e, n in EAST + [s for s in SD if isdoor(s[0])]:
    q = [(c[0] + e[0] * s * (L / 2 - .02) - n[0] * o, c[1] + e[1] * s * (L / 2 - .02) - n[1] * o) for s, o in ((-1, .02), (1, .02), (1, .98), (-1, .98))]; M.rings([[(x, yy, z) for x, z in q] for yy in (HT - .46, HT + .02)])
A("architraves", M.part(), None)

# the doors
M, D2 = Mesh(), Mesh()
for c, d, w in ST:
    a = lambda u, v: (c[0] + d[0] * u - d[1] * v, c[1] + d[1] * u + d[0] * v); H_ = 3.0
    def bx(T, u, v, wu, wv, y0, y1): x, z = a(u, v); T.box(x, z, wu if d[0] else wv, wv if d[0] else wu, y0, y1)
    for s in (-1, 1):
        for k in range(3): bx(M, -.42 + .12 * k - .1, s * (GAP - .13 - .2 * (2 - k) + .06), .84 + .1 * k, .24, F0 - .01, F0 + H_ + .2 * k)
    bx(M, -.4, 0, 1.1, 2 * GAP + .5, F0 + H_ - .02, F0 + H_ + .5); bx(M, -.45, 0, .7, 2 * GAP + .3, F0 + H_ + .48, HT - .44)
    yaw = math.atan2(*d); P = [(-1.5, 0), (1.5, 0), (1.62, .35), (1.3, .5), (1.05, 1.0), (.5, 1.25), (0, 1.55), (-.5, 1.25), (-1.05, 1.0), (-1.3, .5), (-1.62, .35)]; T = Mesh().plate(P, -.1, .35, k=.9)
    M.put([(a(.1 + z, 0)[0] + math.cos(yaw) * x, F0 + H_ + .1 + y_, a(.1 + z, 0)[1] - math.sin(yaw) * x) for x, y_, z in T.V], T.F)
A("doorways", M.part(), "the four doorways, sea beasts spouting a garland over each", "scroll")
A("guardians' feet", Mesh().box(0, 0, 1.1, .9, 0, F0 - P0 - .22).part(at=[[r4(c[0] + d[0] * .7 - d[1] * s * 1.9), P0, r4(c[1] + d[1] * .7 + d[0] * s * 1.9), r4(math.atan2(*d))] for c, d, w in ST for s in (-1, 1)]), None)
A("door guardians", small(*chola_carve.guardian(.02), 1500, 2.1).part(at=[[r4(c[0] + d[0] * .62 - d[1] * s * 1.9), r4(F0 - .25), r4(c[1] + d[1] * .62 + d[0] * s * 1.9), r4(math.atan2(*d))] for c, d, w in ST for s in (-1, 1)]), "guardians hung with jewels at every door", "figures")

# ------------------------------------------------------------------------------------------------ the roof, the halls, the shrines
K.mass("roof", PL, HT, 8.72, "the flat roof: the two towers over the stars are lost", "roof", flatRoof=True)
A("eaves", band(C, [(-.1, 7.95), (.55, 7.8), (1.25, 7.38), (1.4, 7.42), (1.36, 7.62), (.75, 8.2), (.1, 8.5), (-.1, 8.5)]).part(kind="roof"), "the deep curved eaves")
A("roof edge", band(C, [(-.5, 8.68), (-.05, 8.68), (.12, 8.8), (.12, 8.95), (-.02, 9.05), (-.02, E0), (-.5, E0)]).part(), None, "scroll")
hall = [(sx * 1.9 + .2, s * AX + sz * 1.9) for s in (-1, 1) for sx in (-1, 1) for sz in (-1, 1)]; grid = [(x + .2, s * AX + z) for s in (-1, 1) for x in (-4.4, -1.9, 1.9, 4.6) for z in (-4.6, -1.9, 1.9, 4.6) if (abs(x) > 2 or abs(z) > 2)]
grid += [(x + .2, s * z) for s in (-1, 1) for x in (-1.9, 1.9) for z in (3.6, 20.2)] + [(x + .2, 0) for x in (-1.9, 1.9)] + [(8.6, s * AX + t * 1.7) for s in (-1, 1) for t in (-1, 1)]
at = lambda P: [[r4(x), F0, r4(z), 0] for x, z in P]
A("hall pillars", turned(HT - F0, 1.05, 1.5).part(at=at(hall)), "PILLARS TURNED ON A LATHE, of a soft soapstone that hardens in the air; the four round each hall's dancing floor the finest", "pillar"); A("lesser pillars", turned(HT - F0, .85, 1.2).part(at=at(grid)), None, "pillar")
A("dancing floors", Mesh().lathe([(1.75, 0), (1.75, .1), (1.68, .14), (1e-3, .14)], 32).part(walked=True, at=[[.2, F0, s * AX, 0] for s in (-1, 1)]), "a round polished floor in the middle of each hall, for the queen, they say, to dance on", "floor")
A("ceiling lotuses", Mesh().lathe([(1.9, .05), (1.9, -.12), (1.5, -.12), (1.45, .0), (1.1, -.0), (1.0, -.1), (.7, -.1), (.55, -.3), (.2, -.45), (1e-3, -.5)], 24).part(at=[[.2, HT, s * AX, 0] for s in (-1, 1)]), None, "scroll")
for s in (-1, 1):
    nm = "north" if s < 0 else "south"; z = s * AX; h = 2.6
    K.wall(f"{nm} sanctum front", (SX + h, z - 4.0), (SX + h, z + 4.0), .5, F0, HT, [{"at": 0, "width": 1.5, "sill": 0, "springing": 2.7, "head": {"profile": "flat"}, "glass": False}])
    K.wall(f"{nm} sanctum back", (SX - h, z - h - .25), (SX - h, z + h + .25), .5, F0, HT); [K.wall(f"{nm} sanctum side {k}", (SX - h + .25, z + t * h), (SX + h - .25, z + t * h), .5, F0, HT) for k, t in ((1, -1), (2, 1))]
    A(f"{nm} sanctum air", {"type": "interior", "plan": {"rect": [2 * h, 2 * h]}, "height": r4(HT - F0), "at": [[SX, F0, z, 0]]}); A(f"{nm} hall air", {"type": "interior", "plan": {"rect": [12.4, 13.0]}, "height": r4(HT - F0), "at": [[.2, F0, z, 0]]})
A("link air", {"type": "interior", "plan": {"rect": [8.0, 10.6]}, "height": r4(HT - F0), "at": [[.2, F0, 0, 0]]})
A("lingas", Mesh().lathe([(1.15, 0), (1.15, .2), (.95, .3), (.95, .6), (1.15, .7), (1.15, .85), (.5, .87), (.5, 1.6), (.42, 1.85), (.2, 2.0), (1e-3, 2.05)], 24).part(at=[[SX - .4, F0, s * AX, 0] for s in (-1, 1)]), "the lingas: Shiva as the king's god, Hoysaleshwara, and as the queen's, Shantaleshwara", "black")

# small shrines either side of the stairs
M = Mesh().box(0, 0, 1.9, 1.9, 0, .5).box(0, 0, 1.7, 1.7, .5, .75)
for sx in (-1, 1): M.box(sx * .6, 0, .32, 1.4, .75, 2.1)
M.box(0, -.5, .9, .36, .75, 2.1).box(0, 0, 2.1, 2.0, 2.1, 2.3, .9)
for i in range(4): r = .88 - .17 * i; M.lathe([(r, 2.28 + .34 * i), (r * 1.06, 2.36 + .34 * i), (r * .92, 2.46 + .34 * i), (r * .8, 2.64 + .34 * i)], 16, turn=0)
M.lathe([(.3, 3.6), (.42, 3.7), (.3, 3.86), (.1, 3.92), (.16, 4.02), (.03, 4.2)], 12)
pl = []
for k, (c, d, w) in enumerate(ST):
    for s in (-1, 1): u, v = DR[k] + 1.2, s * (w / 2 + 1.25); pl.append([r4(d[0] * u + (c[0] if d[1] else 0) - d[1] * v), 0, r4(d[1] * u + (c[1] if d[0] else 0) + d[0] * v), r4(math.atan2(*d))])
A("stair shrines", M.part(at=pl), "small shrines with towers like those the temple lost")

# ------------------------------------------------------------------------------------------------ the bulls' halls
NB, NC = 1.1, 4.7
for s in (-1, 1):
    nm = "north" if s < 0 else "south"; z = s * AX; x0, x1 = 20.0, 29.6; R = rect(x0, z - 4.8, x1, z + 4.8)
    K.mass(f"{nm} bull's floor", R, 0, NB, None, "floor", walked=True, railing=False); cc = rect_contour(x0, x1, z - 4.8, z + 4.8)
    A(f"{nm} bull's base", band(cc, [(-.1, 0), (.3, 0), (.3, .25), (.15, .35), (.25, .55), (.15, .7), (.25, .85), (.25, .98), (-.1, .98)]).part(), None, "scroll")
    for d, c in (((-1, 0), (x0, z)), ((0, s), ((x0 + x1) / 2, z + s * 4.8))): n = 6; K.flight(f"{nm} bull's stair {'west' if d[0] else 'side'}", (c[0] + d[0] * (.25 + n * .32), c[1] + d[1] * (.25 + n * .32)), (c[0] - d[0] * 3, c[1] - d[1] * 3), 2.2, 0, NB, run=.32, rise=.184, railing=False, landing=.3)
    post = [(x0 + .7 + 2.05 * i, z - 4.1 + 2.05 * j) for i in range(5) for j in range(5) if i in (0, 4) or j in (0, 4)]
    A(f"{nm} bull's pillars", turned(NC - NB, .7, .95).part(at=[[r4(x), NB, r4(q), 0] for x, q in post if not (s > 0 and x > x1 - 1 and abs(q - z) < .5)]), None, "pillar")
    K.mass(f"{nm} bull's roof", R, NC, 5.3, None, "roof", flatRoof=True); A(f"{nm} bull's eaves", band(cc, [(-.1, 4.85), (.5, 4.75), (1.0, 4.42), (1.1, 4.46), (1.05, 4.62), (.5, 5.05), (-.1, 5.2)]).part(kind="roof"), None)
    A(f"{nm} bull's roof edge", band(cc, [(-.4, 5.28), (.05, 5.28), (.05, 5.7), (-.4, 5.7)]).part(), None, "scroll")
A("bulls", small(*chola_carve.nandi(.017), 4200, 2.55).part(at=[[24.8, NB + .02, s * AX, r4(math.pi)] for s in (-1, 1)]), "THE TWO BULLS, each cut from one stone and polished, looking in at his god", "black")
X0, X1 = 29.6, 37.4; z = AX                                                         # the sun's shrine behind the southern bull
K.mass("Surya shrine floor", rect(X0, z - 3.0, X1, z + 3.0), 0, NB, None, "floor", walked=True, railing=False)
for nm, a, b in (("north", (X0 + .1, z - 2.6), (X1 - .4, z - 2.6)), ("south", (X0 + .1, z + 2.6), (X1 - .4, z + 2.6)), ("back", (X1 - .4, z - 3.0), (X1 - .4, z + 3.0))): K.wall(f"Surya shrine {nm}", a, b, .8, NB, NC)
K.mass("Surya shrine roof", rect(X0, z - 3.0, X1, z + 3.0), NC, 5.1, None, "roof", flatRoof=True)
three = lambda prof: Mesh().rings([[(x, y, q) for e, y in prof for x, q in [((X0, z - 3 - e), (X1 + e, z - 3 - e), (X1 + e, z + 3 + e), (X0, z + 3 + e))[i]]] for i in range(4)])      # (open to the bull)
A("Surya shrine mouldings", three([(-.1, NB + .02), (.25, NB + .02), (.25, NB + .3), (.1, NB + .45), (.18, NB + .7), (-.1, NB + .75)]).part(), None, "scroll"); A("Surya shrine eaves", three([(-.1, 4.85), (.4, 4.75), (.8, 4.45), (.9, 4.5), (.85, 4.64), (.4, 5.0), (-.1, 5.08)]).part(kind="roof"), None)
PI = Mesh().box(0, .05, .34, .3, 0, 2.95).box(0, .08, .5, .36, 0, .2).box(0, .08, .56, .36, 2.5, 2.7)
A("Surya shrine pilasters", PI.part(at=[[r4(x), NB + .72, r4(q), r4(w)] for x, q, w in [(31.2 + 1.75 * i, z + t * 3.0, 0 if t > 0 else math.pi) for i in range(4) for t in (-1, 1)] + [(X1, z + t * 1.8, Q) for t in (-1, 0, 1)]]), None)
A("Surya shrine air", {"type": "interior", "plan": {"rect": [6.9, 4.4]}, "height": 3.6, "at": [[33.3, NB, z, 0]]})
K.mass("Surya's seat", rect(X1 - 2.0, z - .7, X1 - .8, z + .7), NB, NB + .34)
A("Surya", small(*konark_carve.surya("stand", .017), 1600, 2.2).part(at=[[X1 - 1.3, NB + .3, z, -Q]]), "the sun god, who looks over the bull to the temple", "black")

SOAP = ["#8a8273", "#756e61", "#9c9484", "#5f594f"]; R_ = K.roles; pr = lambda k: f"painted/konark procession {k}"
K.write("hoysaleswara", "Hoysaleswara Temple", era="1121 - today", region="India (Halebidu, Karnataka)", railing=False, signature=["terrace", "west wall", "wall figures 1", "elephants in the frieze", "eaves", "bulls"],
        about=("THE HOYSALESWARA TEMPLE at Halebidu, the greatest work of the Hoysala masons, begun about 1121 in the capital of King Vishnuvardhana and never quite finished: two temples side by side, one for the king's Shiva and one for the queen's, joined by their halls. "
               "The shrines stand on stars of sixteen points, and the terrace goes round every point with them, so that whoever walks the temple walks along a folded wall a good two hundred metres long. It is soapstone, soft as it leaves the quarry and hard after years in the air, and it is carved like ivory: eight friezes one over the other, then the gods, large. "
               "The pillars were turned on a lathe. Its towers are gone; armies from Delhi sacked the city in the fourteenth century. Plan: OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/hoysala.py)"),
        finish_about="Grey-green soapstone weathered brown; the bulls and the images polished dark.", stone={"color": SOAP[0], "accent": SOAP[1], "pat": "ashlar"},
        rules=[{"parts": R_["ground"], "surface": "wall", "pattern": "stone/granite", "palette": ["#6a6458", "#5d574c", "#756e61", "#504a40"]}, {"parts": R_["black"], "pattern": "stone/granite", "palette": ["#3b3a37", "#2e2d2b", "#4a4844", "#232221"]}, {"parts": R_["jali"], "surface": "wall", "pattern": "panels/jali", "palette": SOAP, "align": "part", "turn": 90},
               {"parts": R_["march"], "surface": "wall", "pattern": pr(1), "palette": SOAP, "scale": .45}, {"parts": R_["scroll"], "surface": "wall", "pattern": "painted/konark scroll", "palette": SOAP, "scale": .5},
               {"parts": R_["figures"] + R_["pillar"], "pattern": "stone/granite", "palette": SOAP}, {"parts": R_["floor"], "surface": "floor", "pattern": "floors/flagstones", "palette": SOAP}, {"pattern": "stone/ashlar fine", "palette": SOAP}])
