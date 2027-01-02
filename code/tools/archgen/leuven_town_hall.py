#!/usr/bin/env python3
"""LEUVEN TOWN HALL: assets/architecture/leuven-town-hall.json, its finish and its doors.

MEASURED (OpenStreetMap, osm/leuven-town-hall.json): 33.8 m between the corner turrets' middles and 12.4 m deep, the turrets 2.8 m thick, two at each corner of a short side and one in its middle, the curved walls of the
double stair before the front. WELL KNOWN: built 1448-1469 by Sulpitius van Vorst, Jan Keldermans II and Matheus de Layens; three storeys of ten pointed windows, two statues to a pier, canopies over them, 236 statues in
all since 1850; four rows of dormers on the slate roof; six eight-sided openwork turrets, the two in the middle of the gables the highest. ESTIMATED: every height (the eaves at 19.5 m, the ridge at 33, the middle
turrets at 45), the rooms' stair. NOT BUILT: the lower wing of 1680 behind, which carries no part of the show front.

THE FRAME: x along the front, z out to the Grote Markt (really 10 degrees off north), y 0 the square.   python3 code/tools/archgen/leuven_town_hall.py"""
import math
from castlekit import PI, ptd
from kit import Doc, r4
from massing import Mass, row
from meshkit import Mesh

NAME = "leuven-town-hall"; X, Z = 16.9, 6.2; G0 = 2.2; ST = [5.9, 5.9, 5.3]; LV = [G0, G0 + 5.9, G0 + 11.8]; TOP = G0 + sum(ST); BAY = 3.04
D = Doc(); K = Mass(D, lambda x, z: (x, z)); S = K.spots
front, right, back, left = [(-X, Z), (X, Z)], [(X, Z), (X, -Z)], [(X, -Z), (-X, -Z)], [(-X, -Z), (-X, Z)]

# ------------------------------------------------------------------------------------------------ the square before it, the body, its floors
K.mass("square", [(-24, -Z - 1), (24, -Z - 1), (24, 17), (-24, 17)], -.4, .12, "a strip of the Grote Markt", "paving", walked=True)
K.mass("plinth step", [(-X - .5, -Z - .5), (X + .5, -Z - .5), (X + .5, Z + .5), (-X - .5, Z + .5)], .1, .75, role="dressed")
us = [(k + .5) * BAY for k in range(-5, 5)]; lit = lambda u: [row(1.72, .95, 4.1 if k < 2 else 3.7, ptd(.5), us=u, tracery=2, surround={"head": False}) for k in range(3)]
FR = lit(us); FR[0] = row(1.72, .95, 4.1, ptd(.5), us=[u for u in us if abs(u) > 2], tracery=2, surround={"head": False}); side = [-3.15, 3.15]
K.house("town hall", [front[0], front[1], back[0], back[1]], G0, ST, foot=G0 + .3, t=1.0, roof=("gable", 64), hall=True, courses=True, ends=False, faces={0: FR, 1: lit(side), 2: lit(us), 3: lit(side)},
        doors=[((s * BAY / 2, Z), 1.7, 3.5, ptd(.5), "gothic-great") for s in (-1, 1)], about="THE TOWN HALL (1448-1469): three storeys of pointed windows between piers full of statues, built like a reliquary in stone")
K.raise_houses()
WELL = (4.3, 14.0, -3.5); IX, IZ = X - .95, Z - .95
for k, y, m in ((1, LV[1], 1), (2, LV[2], -1)):                                                          # (the second storey's well at the other end: a flight is solid, none stands over another)
    s = f"storey {k}"; fl = lambda nm, x0, x1, z0, z1, ab=None: K.mass(nm, [(m * x0, z0), (m * x1, z0), (m * x1, z1), (m * x0, z1)], y - .45, y + .05, ab, "boards", walked=True)
    fl(f"{s} floor", -IX, IX, WELL[2], IZ, "the council's rooms" if k == 1 else None); fl(f"{s} floor beside", -IX, WELL[0], -IZ, WELL[2]); fl(f"{s} floor beyond", WELL[1], IX, -IZ, WELL[2])
    K.add(f"{s} beams", Mesh().box(0, 0, .4, 2 * (Z - 1) + .3, -.9, -.4).part(at=[[r4(m * x), y, 0, 0] for x in (-13.68, -10.64, -7.6, -4.56, -1.52, 1.52, 15.1)]), "its oak beams" if k == 1 else None, "timber"); K.add(f"{s} beams short", Mesh().box(0, .85, .4, IZ + 1.9, -.9, -.4).part(at=[[r4(m * x), y, 0, 0] for x in (4.9, 7.6, 10.64, 13.4)]), None, "timber")
    K.add(f"{s} rail", Mesh().box(0, 0, 9.6, .1, .95, 1.05).box(0, 0, 9.6, .1, -.02, .12).part(at=[[m * 9.1, y + .05, WELL[2] + .08, 0]]), None, "timber"); K.add(f"{s} balusters", Mesh().box(0, 0, .07, .07, .05, 1.0).part(at=[[r4(m * (4.35 + .19 * i)), y + .05, WELL[2] + .08, 0] for i in range(51)]), None, "timber")
    K.flight(f"stair {k}", (m * 13.6, -4.42), (m * 3, -4.42), 1.6, LV[k - 1] + .05, y + .05, run=.28, rise=.18, role="timber")
K.mass("attic floor", [(-IX, -IZ), (IX, -IZ), (IX, IZ), (-IX, IZ)], TOP - .45, TOP - .1, role="boards")
K.item("tables", "items/furniture/refectory-table", (-9, 0, LV[0] + .05, 0), (-9, 0, LV[1] + .05, 0), (-9, 0, LV[2] + .05, 0)); K.item("benches", "items/furniture/bench", *[(x, z, y + .05, 0) for y in LV for x in (-10, -8) for z in (-1.2, 1.2)])
K.item("chairs", "items/furniture/gothic-chair", *[(-14.6, z, LV[1] + .05, PI / 2) for z in (-2, 0, 2)]); K.item("chests", "items/furniture/gothic-chest", (-3, -4.6, LV[0] + .05, 0), (-3, -4.6, LV[1] + .05, 0), (-3, -4.6, LV[2] + .05, 0))

# ------------------------------------------------------------------------------------------------ the piers: on each storey two niches with their consoles, statues and canopies
P2 = [k * BAY for k in range(-4, 5)]; P1 = [-14.95, 14.95]; SP = [-4.62, -1.72, 1.72, 4.62]
double = [(front, P2), (back, P2)]; single = [(front, P1), (back, P1), (right, SP), (left, SP)]
def each(sets, y, out): return [q for L, u in sets for q in S(*L, u, y, out)]
def man(M, x, y, z, h):
    """a figure in a long gown, on a niche's console"""
    return M.lathe([(.2 * h / 1.3, y), (.14 * h / 1.3, y + .4 * h), (.19 * h / 1.3, y + .72 * h), (.17 * h / 1.3, y + .8 * h), (.06 * h / 1.3, y + .85 * h), (.1 * h / 1.3, y + .92 * h), (.03, y + h)], 6, x=x, z=z)
def bracket(M, x, y, z): return M.lathe([(.08, y - .62), (.2, y - .3), (.17, y - .22), (.3, y - .06), (.3, y)], 6, x=x, z=z)
def canopy(M, x, y, z, h): return M.lathe([(.25, y), (.33, y + .08), (.33, y + .42), (.2, y + .5), (.16, y + .95), (.22, y + 1.0), (.03, y + h)], 6, x=x, z=z)
B2 = Mesh().box(0, .1, .34, .52, 0, TOP - .6).box(0, 0, 1.18, .28, 0, TOP - .6); B1 = Mesh().box(0, 0, .74, .28, 0, TOP - .6)
K.add("piers", B2.part(at=each(double, 0, .1)), "the piers between the windows", "dressed"); K.add("side piers", B1.part(at=each(single, 0, .1)), None, "dressed")
for k, (y, h) in enumerate(zip(LV, ST)):
    f = y + 1.55; M, N, C = Mesh(), Mesh(), Mesh(); m, n, c = Mesh(), Mesh(), Mesh()
    for x in (-.4, .4): bracket(M, x, f, .33); man(N, x, f, .33, 1.35); canopy(C, x, f + 1.65, .33, h - 3.35)
    bracket(m, 0, f, .33); man(n, 0, f, .33, 1.35); canopy(c, 0, f + 1.65, .33, h - 3.35)
    for nm, a, b, rl, ab in (("consoles", M, m, "lace", "consoles carved with the Bible's stories"), ("statues", N, n, "statue", "the STATUES: princes, scholars, artists and craftsmen of Leuven, put into the empty niches from 1850"), ("canopies", C, c, "lace", "openwork canopies")):
        K.add(f"{nm} {k + 1}", a.part(at=each(double, 0, .1)), ab if k == 0 else None, rl); K.add(f"side {nm} {k + 1}", b.part(at=each(single, 0, .1)), None, rl)
    wins = [(front, [u for u in us if k or abs(u) > 2]), (back, us), (right, side), (left, side)]; W = Mesh(); cr = (4.1 if k < 2 else 3.7) + .95                     # the ogee hood over each window, the blind tracery under it
    for s in (-1, 1):
        pts = [(1.02, cr - 1.45), (.98, cr - .8), (.62, cr - .1), (.22, cr + .35), (.05, cr + .95)]
        for p, q in zip(pts, pts[1:]): W.rings([[(s * p[0], p[1], z0), (s * (p[0] + .13), p[1], z0), (s * (p[0] + .13), p[1], z1), (s * p[0], p[1], z1)] if i == 0 else [(s * q[0], q[1], z0), (s * (q[0] + .13), q[1], z0), (s * (q[0] + .13), q[1], z1), (s * q[0], q[1], z1)] for i, (z0, z1) in enumerate(((.0, .22), (.0, .22)))])
    W.lathe([(.03, cr + .8), (.16, cr + .95), (.05, cr + 1.05), (.12, cr + 1.15), (.02, cr + 1.3)], 6, z=.12)
    K.add(f"hoods {k + 1}", W.part(at=each(wins, y, .0)), "the crocketed hoods of the windows" if k == 0 else None, "lace")
    V = Mesh().box(0, 0, 1.9, .2, .78, .94)
    for x in (-.78, -.39, 0, .39, .78): V.box(x, 0, .09, .14, .1, .8)
    K.add(f"tracery bands {k + 1}", V.part(at=each(wins, y, .05)), "blind tracery under the windows" if k == 0 else None, "lace")
    if k: K.add(f"string course {k}", Mesh().box(0, 0, 30.8, .5, -.14, .1).part(at=S(*front, [0], y, .12) + S(*back, [0], y, .12)), None, "dressed"); K.add(f"side string course {k}", Mesh().box(0, 0, 3.5, .5, -.14, .1).part(at=S(*right, side, y, .12) + S(*left, side, y, .12)), None, "dressed")

# ------------------------------------------------------------------------------------------------ the cornice, its pierced parapet, the roof and its dormers, the gables
K.add("cornice", Mesh().box(0, 0, 31.0, .9, -.55, -.25).box(0, .15, 31.0, 1.2, -.25, .1).part(at=S(*front, [0], TOP, .1) + S(*back, [0], TOP, .1)), "the cornice", "dressed"); K.add("side cornice", Mesh().box(0, 0, 3.6, .9, -.55, -.25).box(0, .15, 3.6, 1.2, -.25, .1).part(at=S(*right, side, TOP, .1) + S(*left, side, TOP, .1)), None, "dressed")
L = Mesh().box(0, 0, 1.52, .2, .1, .26).box(0, 0, 1.52, .24, 1.1, 1.26).box(-.68, 0, .16, .24, .26, 1.1)                                                            # a bay of the parapet: a post, a ring of tracery, a small gablet on it
for i in range(8): a, b = PI / 4 * i, PI / 4 * (i + 1); L.rings([[(.08 + r * math.cos(t), .68 + r * math.sin(t), z) for r, z in ((.42, -.06), (.3, -.06), (.3, .06), (.42, .06))] for t in (a, b)])
L.box(.08, 0, .5, .16, 1.26, 1.6, .3).lathe([(.1, 1.26), (.1, 1.7), (.02, 2.35)], 6, x=-.68)
par = [(k + .5) * 1.52 for k in range(-10, 10)]; K.add("parapet", L.part(at=S(*front, par, TOP, .45) + S(*back, par, TOP, .45)), "the pierced parapet before the roof", "lace")
RISE = Z * math.tan(math.radians(64)); g = math.tan(math.radians(64)); RIDGE = TOP + RISE
for s, e in ((-1, left), (1, right)):                                                                    # the gable over each short side, stepped with pinnacles
    M = Mesh(); M.plate([(-Z - .2, 0), (Z + .2, 0), (0, RISE + .5)], -.85, .0); nm = "west" if s < 0 else "east"; K.add(f"{nm} gable", M.part(at=S(*e, [0], TOP, .05)), "the gables, steep as the roof" if s < 0 else None, "stone")
    M = Mesh()
    for t in (.18, .34, .5, .66, .82):
        for q in (-1, 1): x, y = q * (Z + .1) * (1 - t), RISE * t; M.box(x, -.35, .42, .5, y - .6, y + .9).lathe([(.25, y + .9), (.3, y + 1.0), (.03, y + 2.5)], 6, x=x, z=-.35)
    for x, y0, y1 in ((-3.15, .4, 3.9), (3.15, .4, 3.9), (-2.05, 1.0, 6.4), (2.05, 1.0, 6.4)): M.box(x, .0, .9, .3, y0 + .0, y1)
    K.add(f"{nm} gable pinnacles", M.part(at=S(*e, [0], TOP, .05)), None, "lace")
dorm = Mesh().box(0, 0, 1.5, 2.6, -.2, 1.5).rings([[(-.95, 1.45, z), (.95, 1.45, z), (0, 3.5, z)] for z in (-1.9, 1.5)]); face = Mesh().box(0, 0, .8, .1, .35, 1.3).plate([(-.4, 1.3), (.4, 1.3), (0, 2.1)], -.05, .05)
spike = Mesh().lathe([(.09, 3.3), (.14, 3.5), (.04, 3.6), (.1, 3.75), (.01, 4.7)], 6); A = []; FA = []
for r, (n, k) in enumerate(((10, 1.0), (9, .85), (8, .72), (7, .6))):
    y = .9 + 2.85 * r; z = y / g
    for L_ in (front, back): A += [(q, k) for q in S(*L_, [(i - (n - 1) / 2) * BAY for i in range(n)], TOP + y, -z - 1.2 * k)]
for k in (1.0, .85, .72, .6):
    at = [q for q, kk in A if kk == k]; sc = lambda M: type(M)().put([(x * k, y * k, z * k) for x, y, z in M.V], M.F); off = [[r4(q[0] + .0), q[1], q[2], q[3]] for q in at]; i = 1 + (1.0, .85, .72, .6).index(k)
    K.add(f"dormers {i}", sc(dorm).part(at=off), "THE DORMERS, four rows of them up the steep roof" if i == 1 else None, "roof"); K.add(f"dormer lights {i}", sc(face).part(at=[[r4(q[0] + 1.32 * k * math.sin(q[3])), q[1], r4(q[2] + 1.32 * k * math.cos(q[3])), q[3]] for q in off]), None, "dark"); K.add(f"dormer spikes {i}", sc(spike).part(at=[[r4(q[0] + 1.3 * k * math.sin(q[3])), q[1], r4(q[2] + 1.3 * k * math.cos(q[3])), q[3]] for q in off]), None, "gilt")
cresting = Mesh().box(0, 0, .09, .09, 0, .9).box(0, 0, .42, .06, .45, .53).lathe([(.02, .85), (.11, 1.0), (.01, 1.2)], 6); K.add("ridge cresting", cresting.part(at=[[r4(-15 + .6 * i), r4(RIDGE - .12), 0, 0] for i in range(51)]), "the gilt cresting on the ridge", "gilt"); K.add("ridge roll", Mesh().box(0, 0, 32, .3, -.3, .12).part(at=[[0, r4(RIDGE), 0, 0]]), None, "lead")

# ------------------------------------------------------------------------------------------------ the six turrets
def turret(nm, places, shaft, tiers, spire, about, free):
    """at (x, z, yaw), its free side toward local +x, `free` of its eight faces clear of the walls; eight-sided: panelled up the wall, then storeys of open arches, each behind a gallery, and an openwork spire"""
    a8 = [PI / 8 + PI / 4 * i for i in range(8)]; f8 = [PI / 4 * i for i in range(8)]; M = Mesh().lathe([(1.75, 0), (1.75, .9), (1.55, 1.1), (1.4, 1.2), (1.4, shaft - 1.2), (1.75, shaft - .3), (1.75, shaft)], 8); R, N, Q = Mesh(), Mesh(), Mesh(); y, r = shaft, 1.25
    for t in a8: R.box(1.45 * math.cos(t), 1.45 * math.sin(t), .2, .2, 1.1, shaft - .9)
    for lv in (*LV, *([TOP + 1.4, TOP + 6.6] if shaft > TOP + 5 else [])):
        R.lathe([(1.45, lv - .1), (1.62, lv), (1.45, lv + .1)], 8)
        for t in f8:
            if lv < TOP and math.cos(t) < free: continue
            x, z = 1.5 * math.cos(t), 1.5 * math.sin(t); bracket(R, x, lv + 1.55, z); man(N, x, lv + 1.55, z, 1.3); canopy(R, x, lv + 3.15, z, 2.3)
    for h in tiers:
        for t in a8:
            x, z = (r + .42) * math.cos(t), (r + .42) * math.sin(t); R.box(x, z, .16, .16, y, y + 1.1).lathe([(.1, y + 1.1), (.02, y + 2.0)], 6, x=x, z=z); x, z = r * math.cos(t), r * math.sin(t); Q.box(x, z, .22, .22, y, y + h)
        R.lathe([(r + .5, y + .85), (r + .5, y + .98), (r + .36, y + .98), (r + .36, y + .85), (r + .5, y + .85)], 8); M.lathe([(r * .42, y), (r * .42, y + h)], 8)
        for t in f8:
            x, z = r * .95 * math.cos(t), r * .95 * math.sin(t); w = r * .38
            for s in (-1, 1): X0, Z0 = x - s * w * math.sin(t), z + s * w * math.cos(t); Q.rings([[(px + dx, yy, pz + dz) for dx, dz in ((-.06, -.06), (.06, -.06), (.06, .06), (-.06, .06))] for px, pz, yy in ((X0, Z0, y + h - 1.0), (x, z, y + h - .1))])
        M.lathe([(r + .15, y + h - .15), (r + .35, y + h), (r + .35, y + h + .2), (r - .1, y + h + .2)], 8); y += h + .2; r *= .8
    for t in a8:
        c, s = math.cos(t), math.sin(t); q = [(r * 1.05 * (1 - k / 5), y + spire * k / 5) for k in range(6)]
        for (ra, ya), (rb, yb) in zip(q, q[1:]): Q.rings([[(rr * c + dx, yy, rr * s + dz) for dx, dz in ((-.07, -.07), (.07, -.07), (.07, .07), (-.07, .07))] for rr, yy in ((ra, ya), (rb, yb))])
        for k in range(1, 5): rr, yy = q[k]; R.box((rr + .12) * c, (rr + .12) * s, .2, .2, yy - .1, yy + .14)
    for k in range(1, 5): rr, yy = r * 1.05 * (1 - k / 5), y + spire * k / 5; Q.lathe([(rr + .05, yy - .07), (rr + .05, yy + .07), (max(.01, rr - .09), yy + .07), (max(.01, rr - .09), yy - .07), (rr + .05, yy - .07)], 8)
    M.lathe([(.12, y), (.07, y + spire)], 6); y += spire; R.lathe([(.05, y - .3), (.3, y), (.1, y + .2), (.22, y + .4), (.04, y + .7)], 8)
    at = [[x, 0, z, r4(w)] for x, z, w in places]; K.add(nm, M.part(at=at), about, "dressed"); K.add(f"{nm} tracery", R.part(at=at), None, "lace"); K.add(f"{nm} arches", Q.part(at=at), None, "dressed"); K.add(f"{nm} statues", N.part(at=at), None, "statue")
    K.add(f"{nm} vanes", Mesh().lathe([(.045, y + .5), (.03, y + 2.9)], 6).lathe([(.02, y + .9), (.17, y + 1.08), (.02, y + 1.26)], 8).box(.42, 0, .8, .05, y + 1.9, y + 2.5).part(at=at), None, "gilt")
turret("corner turrets", [(s * X, q * Z, math.atan2(-q, s)) for s in (-1, 1) for q in (-1, 1)], TOP + 1.3, [4.4, 3.4], 5.6, "the FOUR CORNER TURRETS, eight-sided, open above the eaves, with a gallery round each storey", -.1); turret("gable turrets", [(s * (X + .6), 0, 0 if s > 0 else PI) for s in (-1, 1)], RIDGE - 1.2, [4.0, 3.0], 5.4, "the two turrets on the middle of the gables, the highest", .1)

# ------------------------------------------------------------------------------------------------ the double stair
K.mass("stair landing", [(-3.3, Z - .2), (3.3, Z - .2), (3.3, Z + 3.1), (-3.3, Z + 3.1)], 0, G0 + .05, "the double stair of 1709 before the two doors", "dressed", walked=True)
for s in (-1, 1): K.flight(f"{'west' if s < 0 else 'east'} front stair", (s * (3.3 + 12 * .34), Z + 1.75), (0, Z + 1.75), 2.5, .12, G0 + .05, run=.34, rise=.18, role="dressed")
rail = Mesh().box(0, 0, 6.6, .28, 0, .14).box(0, 0, 6.6, .32, .88, 1.05)
for i in range(17): rail.lathe([(.06, .14), (.11, .35), (.05, .6), (.08, .88)], 6, x=-3.1 + 6.2 * i / 16)
K.add("landing balustrade", rail.part(at=[[0, G0 + .05, Z + 2.95, 0]]), None, "dressed"); K.add("landing lions", Mesh().box(0, 0, .5, .5, 0, 1.2).lathe([(.3, 1.2), (.26, 1.6), (.3, 1.85), (.12, 2.05), (.2, 2.2), (.16, 2.45), (.03, 2.5)], 8).part(at=[[s * 3.05, G0 + .05, Z + 2.95, 0] for s in (-1, 1)]), None, "statue")

r = K.roles; gg = lambda k: r.get(k, []); BRAB = ["#d8cdb4", "#cabea4", "#e4dbc5", "#b5a98f"]
K.write(NAME, "Leuven Town Hall", era="1448-today", region="Belgium, Brabant",
        about=("LEUVEN TOWN HALL on the Grote Markt, the richest of the Brabant town halls, built 1448-1469 under Sulpitius van Vorst, Jan Keldermans II and at last Matheus de Layens, who gave up the belfry for six turrets and made the house itself look like a shrine. Three storeys of ten pointed windows; between them piers whose niches hold, since 1850, 236 statues under openwork canopies on consoles carved with Bible stories; "
               "a pierced parapet, a steep slate roof with four rows of dormers, a gilt ridge, and at the corners and on the gables eight-sided turrets that open into lace. A double stair leads to the two doors; inside, three halls one over the other, joined by a stair. Heights, the inner stair and the furniture are estimated; the plain wing of 1680 behind is left out. "
               "Plan (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/leuven_town_hall.py, on massing.py)"),
        signature=["town hall", "statues 1", "corner turrets", "gable turrets", "dormers 1", "parapet"], railing={"type": "iron", "height": .95}, finish_about="Leuven Town Hall: pale Brabant limestone, slate, gilding.", stone={"color": BRAB[0], "accent": BRAB[1], "pat": "ashlar"},
        rules=[{"parts": gg("paving"), "pattern": "floors/sampietrini", "palette": ["#8f8a80", "#807b72", "#9d988d", "#6e6a62"], "scale": 1.6, "moss": False}, {"parts": gg("floor"), "surface": "floor", "pattern": "floors/flagstones", "palette": ["#6f7276", "#64676b", "#7c7f83", "#565a5e"]}, {"parts": gg("boards") + gg("timber"), "pattern": "timber/boards", "palette": "oak"},
               {"parts": gg("roof"), "pattern": "roofs/slate", "palette": "slate"}, {"parts": gg("lead"), "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": gg("dark"), "color": "#2a2c30", "accent": "#202226", "pat": "plain"}, {"parts": gg("gilt"), "color": "#c79a3a", "accent": "#a07a2a", "pat": "plain"},
               {"parts": gg("statue"), "color": "#c2b59a", "accent": "#aa9d84", "pat": "plain"}, {"parts": gg("lace"), "color": "#dcd2ba", "accent": "#c5b99f", "pat": "plain"}, {"parts": ["town hall"], "side": "in", "surface": "wall", "pattern": "stone/plaster", "palette": "plaster-white", "moss": False}, {"pattern": "stone/ashlar", "palette": BRAB, "moss": False}])
