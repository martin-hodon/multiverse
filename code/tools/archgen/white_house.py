#!/usr/bin/env python3
"""THE WHITE HOUSE, Washington (James Hoban, 1792-1800, rebuilt 1815-17; the south portico 1824, the north 1829-30; the wings'
colonnades Jefferson's, 1807; the West Wing 1902-34, the East Wing 1942; the inside Truman's rebuilding, 1948-52): the house as it
stood from 1952 to 2025.                                    python3 code/tools/archgen/white_house.py

THE FRAME: +z NORTH (Pennsylvania Avenue), +x WEST (the West Wing), y 0 the south lawn, which is the ground floor's level; the
north lawn lies a storey higher and the ground floor looks there into an areaway.
MEASURED (en.wikipedia "White House", "Blue Room", "East Room", "Oval Office"; the plans of the Historic American Buildings Survey): the house 168 x 85 1/2 ft
(51.2 x 26 m), 152 ft over both porticoes, 70 ft high on the south and 60 ft on the north; eleven bays; the East Room 79 x 36 3/4 ft,
the Blue Room an oval of 30 x 40 ft, the State Dining Room 48 x 36 ft; the Oval Office 35 ft 10 in x 29 ft; four Ionic columns
across the north portico, six round the south one; the Truman Balcony, 1948.
ESTIMATED: the storeys' heights within the whole, the rooms' partitions to a hand or two, the wings' depths and everything inside the two
wings but the Oval Office's place. NOT BUILT: the basements, the mezzanines, the bathrooms and closets, the third floor's rooms."""
import math
from kit import Doc, FLAT, ROUND, at, r4, index_add, write_json
from monument import Site, heightfield, lines
from neoclassical import Balusters, temple_front
from rooms import House, Shell, curve, ellipse, oval_poche, rect, Q, PI, r3

S = Site("white-house", "White House"); D = S.D; H = House(D); bal = Balusters(h=1.25, every=.42)
X, Z, T = 25.6, 13.0, .9                            # the house's half width and depth, its walls
RISE, G, ST, UP = .17, 4.08, 6.8, 5.44              # a stair's riser; the ground, state and second storeys (24, 40 and 32 of them)
L1, L2, L3 = G, G + ST, G + ST + UP                 # the state floor, the second, the roof deck the third stands on
TOP = L3 + .2; NG, NZ, AW = 3.1, 15.6, 27.8         # the walls' head; the north lawn's height, the areaway's outer edge, its half width
BAY = [4.1 * k for k in (1, 2, 3, 4, 5)]            # the windows, either side of the middle
OV = (0, -9.6, 4.6, 6.1)                            # the oval rooms: middle, half axes
both = lambda f: [f(s) for s in (1, -1)]
SASH = {"head": "cornice", "sill": True}; PED = {"head": "alternate", "sill": True}


# ================================================================ THE GROUND
def ground():
    ramp = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (b - v) / (b - a))))
    f = lambda x, z: NG * ramp(abs(x), 34, 56) * ramp(z, 68, 92)
    open_ = lambda x, z: z < 9 or (z < NZ and abs(x) < AW) or (z < 14 and 54 < abs(x))
    D.add("north lawn", heightfield(lines(-60, 60, 4, -AW, AW, -34, 34, -54.9, 54.9), lines(9, 96, 4, NZ, 14), f, open_), "the north lawn, a storey over the south one, falling away to the wings and the avenue")
    H.box("areaway wall", -AW, AW, NZ, NZ + .4, -.2, NG + .28, _about="the areaway the ground floor looks into: its outer wall")
    for s in (1, -1): H.box("areaway wall", *sorted((s * AW, s * (AW + .4))), 8.8, NZ + .4, -.2, NG + .28)
    H.rail("areaway railing", [[(s * 7.6, NG + .08, NZ + .2), (s * (AW + .2), NG + .08, NZ + .2), (s * (AW + .2), NG + .08, 9.2)] for s in (1, -1)])
    # the drive: in from the two north gates, under the portico, round the fountain's lawn
    road = [[-44, 92], [-37, 74], [-24, 50], [-12, 31], [-5, 23.4], [5, 23.4], [12, 31], [24, 50], [37, 74], [44, 92]]
    way = curve(road, 1.5); high = lambda x, z: max(f(x + dx, z + dz) for dx in (-2.6, 0, 2.6) for dz in (-2, 0, 2))
    D.add("north drive", {"type": "sweep", "path": [[r3(x), r4(high(x, z) + .03), r3(z)] for x, z in way], "profile": [[-2.6, -.4], [2.6, -.4], [2.6, .04], [-2.6, .04]], "step": 1.5, "walked": True}, "the drive from the avenue's two gates, in under the north portico")
    H.block("south lawn", ellipse(0, -58, 52, 40, 0, 360, 48)[:-1], -.1, .13, walked=True)
    for z, y, r, n in ((47, NG, 7.0, "north"), (-62, 0, 9.0, "south")):
        D.add(f"{n} fountain", {"type": "enclosure", "plan": {"sides": 40, "radius": r}, "thickness": .5, "height": .55, "glass": False, "interior": False, "openings": [], "at": [[0, y, z, 0]]}, "the lawn's round basin" if n == "north" else None)
        D.add(f"{n} fountain water", {"type": "marker", "role": "flow", "at": [[0, r4(y + .4), z, 0]], "data": {"kind": "pool", "r": r - .55, "seg": 40}})
        D.add(f"{n} fountain jets", {"type": "marker", "role": "flow", "at": [[0, r4(y + .4), z, 0]] + [[r4(r * .55 * math.sin(a)), r4(y + .4), r4(z + r * .55 * math.cos(a)), 0] for a in [k * PI / 4 for k in range(8)]], "data": {"kind": "jet", "r": .08, "h": [4.2] + [2.0] * 8}})
        ring = [[r3((r + 2.2) * math.sin(a)), r4(y + .17), r3(z + (r + 2.2) * math.cos(a))] for a in [k * PI / 12 for k in range(24)]]
        D.add(f"{n} flower bed", {"type": "sweep", "path": ring, "closed": True, "step": 1, "profile": [[-.75, -.2], [.75, -.2], [.55, .2], [-.55, .2]]})
    D.add("south drive", {"type": "sweep", "path": [[x, .02, z] for x, z in ((0, -25), (17, -28), (29, -45), (29, -68), (16, -86), (0, -91), (-16, -86), (-29, -68), (-29, -45), (-17, -28))], "profile": [[-2.4, -.1], [2.4, -.1], [2.4, .04], [-2.4, .04]], "closed": True, "step": 2, "walked": True}, "the south drive round the lawn to the Diplomatic door")
    # the Rose Garden before the west colonnade, the Kennedy garden before the east
    for s, k in ((1, "rose garden"), (-1, "east garden")):
        a, b = sorted((s * 30, s * 51)); H.box(f"{k} lawn", a + 2.4, b - 2.4, -16, -7.5, 0, .1, walked=True)
        H.lines(f"{k} hedges", [[(u, .3, z), (v, .3, z)] for z in (-6.2, -17.3) for u, v in ((a + 1, (a + b) / 2 - 1.2), ((a + b) / 2 + 1.2, b - 1))] + [[(x, .3, -7.1), (x, .3, -16.4)] for x in (a + 1, b - 1)], .7, .6, kind="prism")
        H.add(f"{k} trees", {"type": "marker", "role": "plant", "at": [at(x, 0, z) for x in (a + 1, b - 1) for z in (-6.2, -17.3)], "data": {"kind": "tree", "species": "apple", "height": 4}})
    for (x, z), sp in zip(((-21, -31), (22, -33), (40, -44), (-41, -46), (-46, -70), (45, -74)), ("magnolia", "magnolia", "elm", "oak", "linden", "oak")):
        H.add("south trees", {"type": "marker", "role": "plant", "at": [at(x, 0, z)], "data": {"kind": "tree", "species": sp, "height": 13}})
    # the fence along the avenue, its four gate piers
    z, piers = 95, (-47.5, -40.5, 40.5, 47.5)
    runs = [[(a, 0, z), (b, 0, z)] for a, b in ((-60, -48.1), (-39.9, 39.9), (48.1, 60))]
    H.add("gate piers", {"type": "box", "width": 1.2, "length": 1.2, "height": 2.9, "kind": "moulding", "at": [at(x, 0, z) for x in piers]})
    H.add("gate pier caps", {"type": "box", "width": 1.5, "length": 1.5, "height": .25, "kind": "moulding", "at": [at(x, 2.9, z) for x in piers]}); H.add("gate lamps", {"type": "column", "radius": .22, "height": .7, "sides": 8, "taper": .8, "at": [at(x, 3.15, z) for x in piers]}); H.rail("avenue fence", runs, h=2.2, every=.3, post=.04)


# ================================================================ THE HOUSE'S SHELL: eleven bays, the bow, a Venetian window at either end
CUT = (-60.94, -51, -31, -10.5, 10.5, 31, 51, 60.94)            # (the bow's facets: three broad ones with its windows, piers between)
def bow(cx, cz, rx, rz, cuts=CUT): return [ellipse(cx, cz, rx, rz, a, a, 1)[0] for a in cuts[::-1]]
mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)


def shell():
    B = bow(OV[0], OV[1], OV[2] + T, OV[3] + T); B[0][1] = B[-1][1] = -Z
    E = Shell([[-X, Z], [X, Z], [X, -Z]] + B + [[-X, -Z]], (G, ST, TOP - L2), T)
    W = {0: lambda p, k=0: E.put(p, 0, 1.25, .95, 1.9), 1: lambda p: E.put(p, 1, 1.3, .75, 3.5, FLAT, PED), 2: lambda p: E.put(p, 2, 1.25, .8, 2.15, FLAT, {"head": False, "sill": True})}
    front = [(s * x, Z) for s in (1, -1) for x in BAY]; south = [(s * x, -Z) for s in (1, -1) for x in BAY[1:]]; bows = [mid(B[i], B[i + 1]) for i in (1, 5)]
    for p in front + south + bows + [(s * X, z) for s in (1, -1) for z in (-9, -4.5, 4.5, 9)]:
        for k in W:
            if not (k == 0 and p[1] == Z and abs(p[0]) < 7.5): W[k](p)
    mb = mid(B[3], B[4])
    E.door(mb, 0, 1.5, 2.9); E.door(mb, 1, 1.4, 4.0, FLAT, {"head": "cornice"}); E.door(mb, 2, 1.3, 3.1, FLAT, {"head": "cornice"})
    E.door((0, Z), 1, 2.1, 4.6, ROUND, {"head": False, "keystone": True}); W[2]((0, Z))
    for s in (1, -1):
        E.door((s * X, -.2), 0, 1.6, 2.7); E.door((s * X, -.2), 1, 2.0, 4.4, ROUND, {"head": False, "keystone": True}); E.put((s * X, -.2), 2, 3.4, .95, 1.7, ROUND, {"head": False, "keystone": True})
    D.add("residence", E.part(orders=[{"tier": 1, "kind": "ionic", "span": 2}]), "the house: a ground storey on the south, the state floor and the second under one Ionic order")
    line = [(p[0], p[1]) for p in E.pts]; c = lambda p: (p[0] * (1 - .25 / max(abs(p[0]), 9)), p[1] + (-.25 if p[1] > 0 else .25))
    for a, b in zip(line, line[1:] + line[:1]): bal.run(c(a), c(b), TOP)


# ================================================================ FLOORS, WALLS INSIDE, STAIRS
SHAFT = (7.2, 3.1, 13.05, 12.1); GRAND = (-13.05, 3.1, -7.2, 12.1)       # the service stair's and the grand stair's
def inside():
    bowfloor = ellipse(OV[0], OV[1], OV[2] + .25, OV[3] + .25, -65, 65, 16); bowfloor[0][1] = bowfloor[-1][1] = -Z + T - .2
    for lv, name, holes in ((.03, "ground floor", ()), (L1, "state floor", (SHAFT,)), (L2, "second floor", (SHAFT, GRAND)), (L3, "roof deck", (SHAFT,))):
        H.floor(name, [(-X + T - .2, -Z + T - .2, X - T + .2, Z - T + .2)], lv, .4, holes); H.block(name + " bow", bowfloor, lv - .4, .4)
    hall_s, hall_n, e = -3.25, 2.85, X - T + .1
    for lv, h, nm in ((.03, L1 - .43, "ground"), (L1, ST - .4, "state"), (L2, UP - .4, "second")):
        d = 2.3 if nm == "ground" else 2.5; state = nm == "state"; way = lambda x, z, w=1.2, hh=d, head=FLAT: (x, z, w, hh, head)
        big = lambda x, z: way(x, z, 1.7, 3.3)
        ew = 13.3 if state else e
        H.wall(f"{nm} hall south wall", (-ew, hall_s), (ew, hall_s), lv, h, .5, [big(x, hall_s) if state else way(x, hall_s) for x in ((-9.5, 0, 9.5) if state else (-19, -9.5, 0, 9.5, 19))])
        ways = [way(10.1, hall_n)] + ([way(-10.1, hall_n, 3.4, 4.2, ROUND), way(0, hall_n, 11.6, 4.8)] if state else [way(-10.1, hall_n, 3.0 if nm == "second" else 1.2), way(0, hall_n), way(-19, hall_n), way(19, hall_n)])
        H.wall(f"{nm} hall north wall", (-13.3 if state else -e, hall_n), (e, hall_n), lv, h, .5, ways + ([big(19, hall_n)] if state else []))
        for s in (1, -1):
            x = s * 13.3
            if state: H.wall("state cross wall", (x, -12.3), (x, 12.3), lv, h, .5, [way(x, -.2, 2.0, 3.8), big(x, -7.6)] + ([way(x, 8)] if s > 0 else []))
            else:
                H.wall(f"{nm} cross wall", (x, -12.3), (x, hall_s - .25), lv, h, .5, [way(x, -5)]); H.wall(f"{nm} cross wall", (x, hall_n + .25), (x, 12.3), lv, h, .5)
            H.wall(f"{nm} shaft wall", (s * 6.95, hall_n + .25), (s * 6.95, 12.3), lv, h, .5, [way(s * 6.95, 4.0, 1.5, 3.2)] if state else [])
        oval_poche(H, f"{nm} oval walls", *OV, 5.95, hall_s - .25, -Z + T - .1, -1, lv, h, 3.3 if state else 2.4, -7.7)
    # (the screen of columns between the Entrance Hall and the Cross Hall)
    D.add("entrance hall columns", {"type": "colonnade", "order": "doric", "count": 4, "spacing": 2.95, "columnR": .27, "height": 4.8, "at": [at(0, L1, hall_n)]}, "the Entrance Hall's screen of columns to the Cross Hall")
    w, gap, D_ = 2.8, .25, 1.7
    H.shaft("service stair", (13.05 - w / 2, 3.1 + D_), -Q, .03, [12, 12, 20, 20, 16, 16], (L3 - .03) / 96, .28, w, gap, D_, _about="from the ground floor to the third, in one shaft beside the Entrance Hall")
    H.shaft("grand staircase", (-7.2 - w / 2, 3.1 + D_), -Q, L1, [20, 20], RISE, .28, w, gap, D_, _about="the Grand Staircase, from the Cross Hall to the second floor")
    # THE THIRD FLOOR, set back behind the balustrade
    A = Shell(rect(-22, -10.9, 22, 11.5), (3.3,), .6, L3)
    for x in (-18, -13, -8, -3, 3, 8, 13, 18): A.put((x, 11.5), 0, 1.1, .9, 1.6); (x in (-3, 3) or A.put((x, -10.9), 0, 1.1, .9, 1.6))
    A.door((0, -10.9), 0, 1.6, 2.3); A.door((22, 0), 0, 1.2, 2.2); A.door((-22, 0), 0, 1.2, 2.2)
    D.add("third floor", A.part(), "the third floor, set back behind the balustrade: the solarium's door to the roof")
    D.add("third floor roof", {"type": "roof", "form": "hip", "width": 22.4, "length": 44, "pitch": 9, "overhang": .3, "at": [at(0, L3 + 3.3, .3, Q)]})
    H.add("chimneys", {"type": "box", "width": 2.4, "length": 1.1, "height": 2.9, "at": [at(s * 15.5, L3 + 3.5, z) for s in (1, -1) for z in (-6.5, 7)]})
    H.add("flagstaff", {"type": "column", "radius": .07, "height": 8.5, "sides": 8, "taper": .6, "at": [at(0, L3 + 4.6, .3)]})


# ================================================================ THE PORTICOES
def porticoes():
    COL = 10.35; ENT = TOP - L1 - COL
    H.box("north porch", -7.4, 7.4, Z, 18.6, 0, L1, _about="the porch before the door, over the areaway; the drive passes before it under the portico")
    H.add("north porch steps", {"type": "flight", "width": 10.4, "run": .36, "rise": r4((L1 - NG) / 6), "base": NG, "top": L1, "ground": 0, "landing": 0, "railing": False, "at": [at(5.2, 0, 18.6 + 6 * .36, Q)]})
    for s in (1, -1): H.box("north portico plinth", *sorted((s * 5.3, s * 7.4)), 18.6, 20.9, 0, L1); H.box("north portico plinth", s * 6.15 - .95, s * 6.15 + .95, 23.24, 25.14, 0, L1)
    H.add("north portico plinth", {"type": "box", "width": 1.9, "length": 1.9, "height": L1, "at": [at(s * 2.05, 0, 24.19) for s in (1, -1)]})
    temple_front(D.add, "north portico", 0, Z, "+z", y0=NG, y1=L1, ped=4, flank=0, spacing=4.1, colR=.56, colH=COL, entH=ENT, depth=12.2, pitch=15, podium=False, order="ionic", cornice=(.7, .45))
    H.items("portico lantern", "chandelier", [(0, TOP - ENT - .2, 19.5)], solid=False); H.box("north portico ceiling", -6.4, 6.4, Z, 24.4, TOP - ENT - .2, .2)
    # the south portico: round the bow, its floor on an arcade, six columns through two storeys, the Truman Balcony behind them
    cx, cz = OV[0], OV[1]; E = lambda d, a0=-90, a1=90, n=24: ellipse(cx, cz, OV[2] + T + d, OV[3] + T + d, a0, a1, n)
    def half(d, n=24, y=-Z):                                   # the half oval `d` out from the bow, from the house's wall round to it again
        rx, rz = OV[2] + T + d, OV[3] + T + d; a = math.degrees(math.acos((cz - y) / rz)); q = ellipse(cx, cz, rx, rz, a, -a, n); q[0][1] = q[-1][1] = y; return q
    H.block("south porch floor", half(3.4), L1 - .4, .4, walked=True, _about="THE SOUTH PORTICO: its floor at the state rooms' level, on an arcade")
    col = [-63, -38, -13, 13, 38, 63]; C = [ellipse(cx, cz, 8.15, 9.65, a, a, 1)[0] for a in col]
    H.add("south portico piers", {"type": "box", "width": 1.3, "length": 1.3, "height": L1 - .4, "at": [at(x, 0, z, math.radians(a)) for (x, z), a in zip(C, col)]})
    pier = half(2.65); W_ = [(pier[0][0], -Z)] + C[::-1] + [(pier[-1][0], -Z)]
    for a, b in zip(W_, W_[1:]):
        L = math.dist(a, b); wd = L - 1.6
        H.wall("south portico arcade", a, b, 0, L1 - .4, .75, [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, wd, 3.1, {"profile": "segmental", "rise": .5})] if wd > 1 else [])
    for a in col:
        x, z = ellipse(cx, cz, 8.15, 9.65, a, a, 1)[0]; H.add("south portico columns", {"type": "colonnade", "order": "ionic", "count": 1, "spacing": 1, "columnR": .56, "height": COL, "at": [at(x, L1, z, math.radians(180 - a))]})
    H.add("south portico entablature", {"type": "sweep", "path": half(2.65, 32), "sharp": True, "profile": [[-.55, 0], [.55, 0], [.55, ENT - .55], [.95, ENT - .1], [.95, ENT], [-.55, ENT]], "at": [[0, r4(L1 + COL), 0, 0]], "kind": "moulding"})
    H.block("south portico ceiling", half(2.5), L1 + COL + .3, .25); H.block("south portico roof", half(3.1), TOP - .05, .3)
    edge = half(2.85, 20)
    for a, b in zip(edge, edge[1:]): bal.run(a, b, TOP + .25)
    H.block("truman balcony", half(2.2), L2 - .35, .35, walked=True, _about="the Truman Balcony, 1948, behind the columns")
    H.rail("balcony railing", [[(x, L2, z) for x, z in half(2.05, 30)]], every=.16)
    # its stairs: from the porch's two flanks round and down to the lawn
    for s in (1, -1):
        H.box("south stair landing", *sorted((s * 5.4, s * 8.6)), -16.75, -14.75, L1 - .4, .4, walked=True)
        H.add("south stair", {"type": "spiral-stair", "radius": 5.6, "newel": 3.6, "post": False, "turn": 3.75, "steps": 24, "top": L1, "landing": 0, "hand": "left" if s > 0 else "right", "soffit": .35,
                              "railing": {"type": "iron", "height": 1.0}, "at": [at(s * 8.6, 0, -20.35, s * Q)]}, "the two curved stairs from the porch down to the south lawn" if s > 0 else None)
    rail = half(3.25, 48); far = lambda p: not (4.9 < abs(p[0]) and -17.0 < p[1] < -14.6)
    runs, cur = [], []
    for p in rail:
        if far(p): cur.append((p[0], L1, p[1]))
        elif cur: runs.append(cur); cur = []
    runs.append(cur); H.rail("porch railing", [q for q in runs if len(q) > 1] + [[(s * 5.45, L1, -16.7), (s * 8.6, L1, -16.7)] for s in (1, -1)] + [[(s * 7.9, L1, -14.8), (s * 8.6, L1, -14.8)] for s in (1, -1)])


# ================================================================ THE WINGS: Jefferson's colonnades, and at their ends the two office wings
def wings():
    for s, k in ((1, "west"), (-1, "east")):
        a, b = sorted((s * X, s * 55)); xs = lambda q: sorted((s * q[0], s * q[1])); end = s * 55
        # the colonnade: a walk open to the garden, the rooms behind it, the terrace on top reached from the state floor's end windows
        H.box(f"{k} terrace floor", a, b, -1.9, 9.0, -.25, .28); H.floor(f"{k} terrace", [(a, -2.2, b, 9.3)], L1 - .02, .45, walked=True)
        W = Shell(rect(a + (.02 if s > 0 else 0), 2.0, b - (.02 if s < 0 else 0), 9.0), (G - .47,), .5)
        for j in range(6): (W.door if j % 2 else W.put)((s * (29.6 + 4.2 * j), 2.0), 0, *((1.3, 2.6) if j % 2 else (1.3, .9, 1.7)))
        D.add(f"{k} terrace rooms", W.part(courses=False), "the rooms behind Jefferson's colonnade" if s > 0 else None)
        H.add(f"{k} colonnade", {"type": "colonnade", "order": "tuscan", "count": 9, "spacing": 3.3, "columnR": .24, "height": G - .87, "entablature": {"h": .4, "depth": .6}, "at": [at(s * 40.3, .03, -1.5)]}, "JEFFERSON'S COLONNADE, 1807: the covered walk along the garden" if s > 0 else None)
        bal.run((a + .1, -1.95), (b - .1, -1.95), L1 - .02); bal.run((a + .1, 9.05), (b - .1, 9.05), L1 - .02)
        H.wall(f"{k} terrace wall", (s * 40, 2.3), (s * 40, 8.6), .03, G - .5, .25, [(s * 40, 5, 1.2, 2.3)])
    office("west", 1, 83, -12, 14, 5.4, 3.5); office("east", -1, 77, -8, 16, 4.6, 3.6)


def office(k, s, x1, z0, z1, h1, h2):
    """an office wing from x 55 out to x1: a tall storey, a lower one set back on it"""
    P = lambda x, z: (s * x, z); oval = k == "west"; cx, rx, rz = 60.3, 4.4, 5.45
    pts = [P(55, z1), P(x1, z1), P(x1, z0)]; cz = z0 + 7.95 - rz
    if oval:
        t = .6; a0 = math.degrees(math.acos((cz - z0) / (rz + t)))
        B = bow(cx, cz, rx + t, rz + t, (-a0, -50, -30, -10.5, 10.5, 30, 50, a0)); B[0][1] = B[-1][1] = z0; pts += B
    E = Shell((pts + [P(55, z0)])[::1 if s > 0 else -1], (h1,), .6)
    xm = 69.5 if oval else 66.6; nx = [x for x in (58, 62, 66, 73, 77, 81) if x < x1 - 1]; e1 = {"head": "cornice", "sill": True}
    for x in nx: abs(x - xm) < 2 or E.put(P(x, z1), 0, 1.3, 1.0, 2.6, FLAT, e1); (oval and x < 66.5) or E.put(P(x, z0), 0, 1.3, 1.0, 2.6, FLAT, e1)
    for z in range(int(z0) + 3, int(z1) - 1, 4): abs(z - 3) < 2.5 or E.put(P(x1, z), 0, 1.3, 1.0, 2.6, FLAT, e1)
    E.door(P(xm, z1), 0, 1.9, 2.8); E.door(P(55, .1), 0, 1.5, 2.6); E.door(P(x1, 3), 0, 1.5, 2.6)
    E.door(P(55, z0 + 3.4), 0, 1.3, 2.6)
    if oval:
        for i in (1, 3, 5): E.put(mid(B[i], B[i + 1]), 0, 1.35, .35, 3.1, FLAT, e1)
    D.add(f"{k} wing", E.part(), "the West Wing, 1902-34: the Oval Office in the bow at its south-east corner, the Cabinet Room beside it on the Rose Garden" if oval else "the East Wing, 1942 (taken down in 2025): the visitors' way in")
    n = 2 * round((h1 - .13) / 2 / .17); run, land = .28, 1.35; go = n // 2 * run                           # (its stair: half the steps there, half back)
    X2 = (57.2, x1 - 2.2); Z2 = (z0 + (8.9 if oval else 2.2), z1 - 2.2); sx = (74.9, 79.4) if oval else (70.3, 74.3)
    top = Z2[1] - .55; hole = (sx[0], top - 2 * land - go, sx[1], top - land)
    R = lambda q: (min(s * q[0], s * q[2]), q[1], max(s * q[0], s * q[2]), q[3])
    inn = (55.4, z0 + .4, x1 - .4, z1 - .4); H.floor(f"{k} wing floor", [R(inn)], .03, .3); H.floor(f"{k} wing deck", [R(inn)], h1 - .1, .4, [R(hole)])
    zs = (z0 + 8.1, 4.6) if oval else (z0 + 6.6, 5.0); xs = (65.5, 74) if oval else (63.5, 69.8)
    w = lambda *a: H.wall(f"{k} wing walls", *a[:2], .03, h1 - .53, .3, a[2])
    for z in zs: w(P(55.4, z), P(x1 - .4, z), [(*P(x, z), 1.2, 2.3) for x in ((61.5, 69.5, 77.8) if oval else (59.5, 66.6, 75.2))[0 if z != zs[0] or not oval else 1:]] + ([(*P(cx, z), 1.2, 2.5)] if oval and z == zs[0] else []))
    for x in xs:
        for a, b in ((z0 + .4, zs[0] - .15), (zs[0] + .15, zs[1] - .15), (zs[1] + .15, z1 - .4)): w(P(x, a), P(x, b), [(*P(x, a + 2.6 if (x, a) != (xs[1], zs[1] + .15) else zs[1] + .95), 1.2, 2.3)])
    if oval:
        v = z0 + .4; e = math.degrees(math.acos((cz - v) / (rz + .2))); q = ellipse(cx, cz, rx + .2, rz + .2, -e, e, 14); q[0][1] = q[-1][1] = v
        H.block("oval office floor", q, -.27, .3); H.block("oval office roof", q, h1 - .5, .4)
        oval_poche(H, "oval office walls", cx, cz, rx, rz, 5.05, zs[0] - .15, z0 + .5, -1, .03, h1 - .53, 2.6, z0 + 3.4, dw=1.2)
    U = Shell(rect(*R((X2[0], Z2[0], X2[1], Z2[1]))), (h2,), .5, h1 - .1)
    for x in nx: X2[0] + 1 < x < X2[1] - 1 and [U.put(P(x, z), 0, 1.1, .9, 1.7) for z in Z2]
    U.door(P(X2[0], (Z2[0] + Z2[1]) / 2), 0, 1.2, 2.3)
    D.add(f"{k} wing upper floor", U.part()); D.add(f"{k} wing roof", {"type": "roof", "form": "hip", "width": r4(Z2[1] - Z2[0]), "length": r4(X2[1] - X2[0]), "pitch": 10, "overhang": .3, "at": [at(s * sum(X2) / 2, h1 - .1 + h2, sum(Z2) / 2, Q)]})
    wd = (sx[1] - sx[0] - .2) / 2; lo = R(hole)[0]
    H.shaft(f"{k} wing stair", (lo + wd / 2, top - land), Q, .03, [n // 2, n // 2], (h1 - .13) / n, run, wd, .2, land)
    a, b, c, d = R(hole); H.rail(f"{k} wing stair rail", [[(a - .06, h1 - .1, d), (a - .06, h1 - .1, b - .06), (c + .06, h1 - .1, b - .06), (c + .06, h1 - .1, d)]])
    cs = E.pts
    for a, b in zip(cs, cs[1:] + cs[:1]): bal.run(a, b, h1)
    if not oval: temple_front(D.add, "east wing portico", s * x1, 3, "-x", y0=0, y1=.03, ped=0, flank=4, spacing=2.6, colR=.26, colH=3.7, entH=.5, depth=3.2, podium=False, order="tuscan")


# ================================================================ WHAT STANDS IN THE ROOMS
def furnish():
    it = lambda k, item, places, **kw: H.items(k, item, places, **kw)
    it("chandeliers", "chandelier", [(x, L1 + y, z) for x, y, z in ((-19.1, 6.3, -7.4), (-19.1, 6.3, 0), (-19.1, 6.3, 7.4), (0, 6.3, -9), (-9.5, 6.3, -8), (9.5, 6.3, -8), (19.1, 6.3, -5), (19.1, 6.3, 7.5), (-5, 6.3, -.2), (5, 6.3, -.2), (0, 6.3, 7.5))] + [(0, L2 + 4.9, -9)], solid=False)
    it("state dining table", "refectory-table", [(19.1, L1, -5, Q)], params={"L": 7.5, "d": 1.5}); it("family dining table", "refectory-table", [(19.1, L1, 7.5, 0)], params={"L": 3.6, "d": 1.3})
    it("dining chairs", "plain-chair", [(19.1 + s * 1.15, L1, z, -s * Q) for s in (1, -1) for z in (-8, -6.8, -5.6, -4.4, -3.2, -2)])
    it("cabinet table", "refectory-table", [(60.3, .03, .4, 0)], params={"L": 5.6, "d": 1.5}); it("cabinet chairs", "fauteuil", [(60.3 + x, .03, .4 + s * 1.2, 0 if s < 0 else PI) for s in (1, -1) for x in (-2, -1, 0, 1, 2)])
    it("resolute desk", "bureau", [(60.3, .03, -17.3, 0)], params={"w": 1.8, "d": 1.0, "top": .8, "caseH": .6}); it("oval office sofas", "sofa", [(60.3 + s * 1.5, .03, -12.9, -s * Q) for s in (1, -1)])
    it("parlour sofas", "sofa", [(-7.0, L1, -5.4, Q), (7.0, L1, -5.4, -Q), (-17, L2, -11.5, 0), (21.5, L2, -11.5, 0)])
    it("parlour chairs", "fauteuil", [(s * x, L1, z, a) for s in (1, -1) for x, z, a in ((8.5, -11.2, 0), (11, -11.2, 0))] + [(s * 2.6, L2, -12.6, 0) for s in (1, -1)] + [(s * 2.4, .03, -12.4, 0) for s in (1, -1)])
    it("tables", "tripod-table", [(-9.7, L1, -8, 0), (9.7, L1, -8, 0), (0, L1, -9.2, 0), (0, L2, -9.2, 0), (0, .03, -9.2, 0)])
    it("beds", "four-poster", [(s * 19, L2, 10.5, 0) for s in (1, -1)]); it("bookcases", "bookcase", [(-16 - 1.3 * k, .03, 3.35, 0) for k in range(1)] + [(-20.8 - 1.3 * k, .03, 3.35, 0) for k in range(3)])
    it("east room piano", "harpsichord", [(-16, L1, 10.2, 0)]); it("clocks", "longcase-clock", [(-4, .03, 3.4, 0), (3.4, L1, -3.75 + 1.05, 0)])


ABOUT = ("THE WHITE HOUSE, Washington (James Hoban, 1792-1800, rebuilt after the fire of 1814; the porticoes 1824 and 1830), as it stood from Truman's rebuilding to 2025: "
         "eleven bays of white-painted sandstone under an Ionic order and a balustrade; on the north the pedimented portico the drive passes under, on the south the bow with six columns "
         "round it, the Truman Balcony behind them and the two curved stairs to the lawn. A visitor can walk the Entrance Hall and Cross Hall, the East Room, the Green, Blue and Red Rooms, the State Dining "
         "Room, the grand staircase, the second floor with the Yellow Oval Room, the roof, Jefferson's colonnades, and the West Wing with the Oval Office. Measures and what is estimated: code/tools/archgen/white_house.py")
IN = lambda x0, z0, x1, z1, lv, h, pat, pal, about=None, **kw: {"within": [x0, z0, x1, z1], "above": r4(lv - .05), "below": r4(lv + h), "side": "in", "surface": "wall", "pattern": pat, "palette": pal, **({"_about": about} if about else {}), **kw}
SIDE = (-5.95, -16.5, 5.95, -3.5)
RULES = [
    {"parts": ["kind:glass"], "color": "#4a5560", "accent": "#39424b", "pat": "plain"},
    {"parts": ["areaway railing", "areaway railing rails", "avenue fence", "avenue fence rails", "balcony railing", "balcony railing rails", "porch railing", "porch railing rails", "gate lamps", "flagstaff"], "pattern": "materials/metal", "palette": "iron"},
    {"parts": ["north lawn"], "pattern": "materials/grass", "palette": "lawn", "scale": 2}, {"parts": ["south lawn"], "surface": "floor", "pattern": "materials/grass", "palette": "lawn", "scale": 2}, {"parts": ["rose garden lawn", "east garden lawn"], "pattern": "materials/grass", "palette": "lawn"},
    {"parts": ["north drive", "south drive"], "color": "#8d8880", "accent": "#7d7870", "pat": "plain"},
    {"parts": ["north flower bed", "south flower bed"], "color": "#a8323a", "accent": "#4f7034", "pat": "plain", "_about": "red salvia and tulips round the basins"}, {"parts": ["rose garden hedges", "east garden hedges"], "color": "#35532c", "accent": "#294322", "pat": "plain"},
    {"parts": ["north fountain", "south fountain", "areaway wall", "gate piers", "gate pier caps"], "pattern": "stone/ashlar fine", "palette": "limestone"},
    {"parts": ["third floor roof", "west wing roof", "east wing roof"], "surface": "roof", "pattern": "roofs/sheet metal", "palette": "lead"},
    {"parts": ["roof deck", "west wing deck", "east wing deck", "west terrace", "east terrace", "south portico roof"], "side": "out", "surface": "floor", "pattern": "floors/flagstones", "palette": "limestone"},
    {"parts": ["north porch", "north porch steps", "south porch floor", "south stair", "south stair landing", "truman balcony", "west terrace floor", "east terrace floor", "north portico plinth"], "surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone-grey"},
    {"parts": ["chimneys"], "pattern": "stone/plaster", "palette": "iron-white"},
    {"parts": ["service stair", "grand staircase", "west wing stair", "east wing stair"], "surface": "floor", "pattern": "stone/marble", "palette": "carrara"},
    {"parts": ["entrance hall columns"], "pattern": "stone/marble", "palette": "marble-rose"},
    IN(-24.8, -12.2, -13.5, 12.2, L1, ST, "panels/wainscot", "iron-white", "the EAST ROOM: white and gold"),
    IN(-13.2, -12.2, -5.9, -3.4, L1, ST, "fabrics/damask", "damask-green", "the GREEN ROOM: moss-green watered silk"), IN(5.9, -12.2, 13.2, -3.4, L1, ST, "fabrics/damask", "damask-red", "the RED ROOM"),
    IN(*SIDE, L1, ST, "fabrics/stripes", ["#e9dcb8", "#dccb9e", "#c9a658", "#f3ead0"], "the BLUE ROOM: cream paper over the blue carpet"), IN(13.5, -12.2, 24.8, 2.7, L1, ST, "panels/wainscot", "ivory", "the STATE DINING ROOM: Pope's ivory panelling"),
    IN(13.5, 3, 24.8, 12.2, L1, ST, "stone/plaster", ["#ead79a", "#dcc681", "#f2e5b8", "#c8b06a"]), IN(*SIDE, L2, UP, "stone/plaster", ["#ead79a", "#dcc681", "#f2e5b8", "#c8b06a"], "the Yellow Oval Room"),
    IN(54, -21, 65.6, -3.9, .03, 5.3, "stone/plaster", "plaster-white", "the OVAL OFFICE"),
    {"within": [*SIDE], "above": r4(L1 - .05), "below": r4(L1 + 1), "side": "in", "surface": "floor", "pattern": "carpets/medallion", "palette": "carpet-blue"}, {"within": [-13.2, -12.2, -5.9, -3.4], "above": r4(L1 - .05), "below": r4(L1 + 1), "side": "in", "surface": "floor", "pattern": "carpets/medallion", "palette": "carpet-green"},
    {"within": [5.9, -12.2, 13.2, -3.4], "above": r4(L1 - .05), "below": r4(L1 + 1), "side": "in", "surface": "floor", "pattern": "carpets/medallion", "palette": "carpet-red"}, {"within": [-13.2, -3.1, 13.2, 12.2], "above": r4(L1 - .05), "below": r4(L1 + 1), "side": "in", "surface": "floor", "pattern": "floors/checker diagonal", "palette": "marble-rose", "_about": "the Entrance Hall's and Cross Hall's marble"},
    {"within": [-25.6, -3.1, 25.6, 2.7], "below": 1, "side": "in", "surface": "floor", "pattern": "floors/checker diagonal", "palette": "marble-rose"},
    {"within": [55.5, -21, 65.3, -4], "side": "in", "surface": "floor", "pattern": "fabrics/plain", "palette": ["#c9b98e", "#bfae80", "#a9965f", "#ddd0a8"]},
    {"surface": "floor", "side": "in", "pattern": "timber/basket parquet", "palette": "oak"}, {"surface": "wall", "side": "in", "pattern": "stone/plaster", "palette": "plaster-white"}, {"surface": "ceiling", "side": "in", "pattern": "stone/plaster", "palette": "plaster-white"},
    {"pattern": "stone/ashlar fine", "palette": ["#f2f0ea", "#eceae3", "#dcd9d0", "#faf9f5"], "_about": "the Aquia sandstone, painted white since 1798"},
]
STONE = {"color": "#f2f0ea", "accent": "#dedbd2", "pat": "plain"}
DOORS = [
    {"_about": "the north door, under its fanlight", "part": "residence", "near": [[0, Z]], "above": L1 - .5, "below": L2 - .5, "style": "classical", "color": "#efece4", "leafH": 3.5},
    {"_about": "the Diplomatic Reception Room's door to the south drive, the ground floor's ends", "part": "residence", "near": [[0, -16.6], [X, -.2], [-X, -.2]], "below": 1, "style": "classical", "color": "#efece4"},
    {"_about": "the ends' doors to the terraces", "part": "residence", "near": [[X, -.2], [-X, -.2]], "above": L1 - .5, "below": L2 - .5, "style": "classical", "color": "#efece4", "leafH": 3.3},
    *[{"_about": f"the {k} wing's doors", "part": f"{k} wing", "from": [s * 68, 1], "style": "classical", "color": "#efece4"} for s, k in ((1, "west"), (-1, "east"))],
]

if __name__ == "__main__":
    ground(); shell(); inside(); porticoes(); wings(); furnish()
    for k, v in bal.parts().items(): D.add(k, v)
    S.write(ABOUT, RULES, STONE, "The White House: sandstone under white paint; inside, the state rooms by their colours (code/tools/archgen/white_house.py).", site={"glazed": True}, era="1800-today", region="United States")
    write_json("assets/doors/white-house.json", {"name": "White House: doors", "building": "white-house", "_about": "the White House's outer doors, painted white with its walls", "doors": DOORS}, indent=2)
    index_add(("Doors", "doors/white-house"))
