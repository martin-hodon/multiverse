#!/usr/bin/env python3
"""CAERPHILLY CASTLE (Gilbert de Clare, 1268-71 and after; Wales) ON ITS SURVEYED PLAN (2026-12-29; before it was a
square set out by eye): assets/architecture/caerphilly.json, its finish and its doors.

Every line is OpenStreetMap's (c OpenStreetMap contributors, ODbL 1.0: osm/caerphilly.json, drawn by osmplan.py); the
heights and the insides are after the Cadw plan's description. From the middle outward:
    the INNER WARD      a quadrilateral with a drum tower on each corner, no two alike, and a twin-towered GATEHOUSE east and
                        west, each with two round stair turrets to the court; the GREAT HALL along the south curtain, the
                        state rooms west of it, the round KITCHEN TOWER standing out of the curtain behind
    the MIDDLE WARD     a low curtain close round it, its corners swung out in lobes round the towers, a small gatehouse
                        either end
    the WESTERN ISLAND  Y Werin Gaer, "the people's fort": a low stone revetment round grass
    the DAM             the castle's east front, 290 m: the great outer gatehouse in its middle, the north dam with three
                        half-round towers and a gate at its end, the south dam a wall with eight buttresses (hollow
                        between them) before the platform, the corn mill, Felton's Tower and the south gatehouse
    the WATER           the lakes the dam holds and the outer moat before it (`site.moat`: the real shores)
MAP frame: metres, x east, z south, 0 the middle of the inner court. The asset's: the east front turned to +z (`m`).

    python3 code/tools/archgen/caerphilly.py
"""
import math, os
from curtain import Works, Curtain, area2, inset_world, simplify
from kit import Doc, r4, op, write_json, index_add, FLAT, ROUND
from osmplan import Site

NAME = "caerphilly"
PI, Q = math.pi, math.pi / 2
Y0, BED = .3, -4.8                       # the wards' ground, the moat's floor
S = Site(NAME, origin=(51.57605, -3.22031), yaw=0)
way = lambda i, k=0: [tuple(p) for p in next(f for f in S.find() if f.id == i).rings[k]]
m = lambda x, z: (-z, x)                 # the map's place in the asset's frame
M = lambda P: [m(*p) for p in P]
R2 = lambda P: [[r4(x), r4(z)] for x, z in P]
D = Doc(); W = Works(D); A = D.add
ptd = lambda s=.3: {"profile": "pointed", "spread": s}
ngon = lambda c, r, n=16: [(c[0] + r * math.sin(2 * PI * (k + .5) / n), c[1] + r * math.cos(2 * PI * (k + .5) / n)) for k in range(n)]


def mass(nm, P, y0, y1, about=None, **kw):
    """a solid on a plan (map frame)"""
    P = M(P); P = P[::-1] if area2(P) > 0 else P
    return A(nm, {"type": "prism", "plan": {"points": R2(P)}, "height": r4(y1 - y0), "at": [[0, r4(y0), 0, 0]], **kw}, about)


def wall(nm, a, b, t, y0, y1, ops=(), about=None, **kw):
    """a wall between two places of the map, t thick about its line; openings (metres from its middle, width, sill, springing, head)"""
    a, b = m(*a), m(*b); L = math.dist(a, b); yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0]); c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    return A(nm, {"type": "wall", "width": r4(L), "height": r4(y1 - y0), "thickness": t, "glass": False, "tiers": [{"openings": [op(*o) for o in ops]}],
                  "at": [[r4(c[0] + t / 2 * math.sin(yaw)), r4(y0), r4(c[1] + t / 2 * math.cos(yaw)), r4(yaw)]], **kw}, about)


def merlons(nm, P, y, t=.5, breast=1.0, h=.9, step=2.2, closed=True):
    """a crenellated parapet along the inside of a line of the map"""
    P = M(P); sg = -1 if area2(P) > 0 else 1; n = len(P); lo, up = {}, []
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]; L = math.dist(a, b)
        if L < .4: continue
        ex, ez = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, nz = (ez * sg, -ex * sg) if closed else (-ez, ex)
        yaw = math.atan2(-ez, ex); at = lambda s, yy: [r4(a[0] + ex * s - nx * t / 2 * -1 * -1), r4(yy), r4(a[1] + ez * s - nz * t / 2), r4(yaw)]
        lo.setdefault(r4(round(L, 1) + .1), []).append(at(L / 2, y))
        k = int(L / step + .35)
        up += [at(L * (j + .5) / k, y + breast) for j in range(k)]
    for j, (L, at_) in enumerate(sorted(lo.items())): A(nm + (f" {j + 1}" if j else ""), {"type": "box", "width": L, "length": t, "height": breast, "at": at_})
    if up: A(nm + " merlons", {"type": "box", "width": 1.3, "length": t, "height": h, "at": up})


def turret(nm, c, r, h, door, about=None):
    """a round stair turret of the court: its door toward the map place `door`, a newel to its deck"""
    n = 12; P = M(ngon(c, r, n)); P = P[::-1] if area2(P) > 0 else P; dq = m(*door)
    mid = [((P[i][0] + P[(i + 1) % n][0]) / 2, (P[i][1] + P[(i + 1) % n][1]) / 2) for i in range(n)]
    k = min(range(n), key=lambda i: math.dist(mid[i], dq)); fw = math.dist(P[0], P[1])
    faces = {str(i): [{"openings": [op(0, min(1.0, fw - .3), 0, 1.9, ROUND)] if i == k else [op(0, .16, 4 + (i % 3) * 3, 5.4 + (i % 3) * 3, FLAT)] if i % 2 else []}] for i in range(n)}
    A(nm, {"type": "enclosure", "plan": {"points": R2(P)}, "thickness": .7, "height": r4(h), "glass": False, "interior": True, "at": [[0, Y0, 0, 0]], "tiers": [{"openings": []}], "faces": faces}, about)
    x, z = m(*c); rs = r - .85
    A(nm + " deck", {"type": "prism", "plan": {"points": R2(P), "well": {"radius": r4(rs + .03), "sides": 12, "at": [r4(x), r4(z)]}}, "height": .35, "walked": True, "at": [[0, r4(Y0 + h - .35), 0, 0]]})
    st = round(h / .19)
    A(nm + " newel", {"type": "spiral-stair", "radius": r4(rs), "newel": .13, "turn": 27, "steps": st, "top": r4(h), "soffit": .2, "landing": 0, "railing": False,
                      "at": [[r4(x), Y0, r4(z), r4(math.atan2(dq[0] - x, dq[1] - z))]]})
    merlons(nm + " parapet", ngon(c, r, n), Y0 + h, t=.35, step=1.7)


# ------------------------------------------------------------------------------------------------------- the ground
ISLE = way(24006318)
mass("central island", ISLE, BED, Y0, "the CENTRAL ISLAND on its surveyed shore, faced with stone to the moat's floor", walked=True)
WEST = way(246677508)
mass("western island", WEST, BED, Y0, "Y WERIN GAER, the western island: a low revetment round grass", walked=True)
PLAT = [(67.0, -26.9), (103, -26.9), (103, -13), (107.6, 8.5), (111.8, 9.6), (115.6, 12.4), (117.8, 16.2), (118.2, 20.4), (116.6, 24.6), (113.2, 27.8), (108.6, 29.2),
        (96.0, 29.2), (93, 40), (93, 112), (91.8, 122), (89.6, 128), (85.5, 132.4), (80, 135.5), (74.5, 134.4), (68.6, 132), (66, 128), (65.4, 122), (62.4, 121), (62.4, 111), (65.2, 110),
        (65.0, 88), (64.0, 40), (66.0, 34)]
mass("dam platform", PLAT, BED, Y0, "the DAM: the platforms that hold the lakes, the castle's whole east front", walked=True)
mass("north dam", [(89.4, -38.2), (99.6, -142.3), (109.6, -141.4), (99.4, -26.9), (90.2, -26.9)], BED, Y0, walked=True)
GROUND = ["central island", "western island", "dam platform", "north dam"]

# --------------------------------------------------------------------------------------------------- the inner ward
IH = 9.6
inner = Curtain(W, "inner ward", M([(-34, -35.6), (30, -27.6), (30.2, -5), (28.6, 20), (18, 15.2), (-12.5, 14.9), (-32.8, 14.2), (-34.4, -9.6)]), closed=True, T=2.2, H=IH, ground=Y0, sink=1.0, simplify_tol=.05,
                about="the INNER WARD's curtain: high over the middle ward's, so both lines could shoot at once")
TW = dict(kind="round", roof="deck", stair=True, over=5.0, storeyH=4.6)
inner.tower("north-west tower", m(-34.2, -35.6), R=4.8, **TW, about="the NORTH-WEST TOWER, a round room on each of its floors")
inner.tower("north-east tower", m(29.8, -27.6), R=4.4, **TW)
eg = [inner.tower(f"inner east gatehouse {s} tower", m(31.2, z), R=3.6, kind="D", e=1.2, roof="deck", stair=True, over=6.0, storeyH=4.6) for s, z in (("north", -11.6), ("south", 1.4))]
inner.tower("south-east tower", m(28.6, 20.2), R=5.4, **TW, about="the SOUTH-EAST TOWER -- since the seventeenth century the leaning tower, ten degrees out over the moat; here as built")
inner.tower("kitchen tower", m(.6, 20.6), R=6.6, kind="round", e=4.0, roof="deck", stair=True, over=3.8, storeyH=4.6, about="the KITCHEN TOWER, standing out of the south curtain behind the hall")
inner.tower("south-west tower", m(-32.8, 14.0), R=6.1, **TW)
wg = [inner.tower(f"inner west gatehouse {s} tower", m(-35.6, z), R=3.1, kind="D", e=1.0, roof="deck", stair=True, over=5.0, storeyH=4.6) for s, z in (("south", -4.6), ("north", -14.8))]
inner.gatehouse("inner east gatehouse", eg[0], eg[1], back=7.6, front=1.6, top=IH + 6.2, roof_pitch=0, width=3.4, height=4.6,
                about="the EAST GATEHOUSE: the constable's, the castle's strongest building, closed against the court as well as the field")
inner.gatehouse("inner west gatehouse", wg[0], wg[1], back=3.4, front=1.2, top=IH + 4.4, roof_pitch=0, width=3.0, height=4.4)
for nm, c, dr in (("east gatehouse north turret", (22.0, -16.4), (17, -17)), ("east gatehouse south turret", (21.2, 3.6), (18, 0))):
    turret(nm, c, 2.9, 18.0, dr, "the east gatehouse's stair turrets to the court" if "north" in nm else None)
inner.flight(m(4, -31.0), way=1, width=1.6)

# -------------------------------------------------------------------------------------------------- the middle ward
MID = [(-53.2, -10), (-51.7, -22), (-50.6, -46.5), (-46.6, -52), (-39.9, -54.6), (-33.7, -54.6), (-25.2, -49), (22.3, -43.5), (30.1, -46.2), (39.4, -43.6), (46.0, -36), (47.2, -17.8),
       (47.9, -5.4), (48.0, 2.4), (47.8, 26), (44.8, 32.6), (38.2, 38.2), (30.2, 40), (24.0, 39), (14.8, 33.2), (-12.5, 33.2), (-12.8, 29.6), (-24, 29.6), (-29.6, 34.4), (-36.8, 36.4), (-44.4, 34),
       (-49.7, 28.6), (-51.4, 14), (-52.6, -4)]
middle = Curtain(W, "middle ward", M(MID), closed=True, T=1.7, H=4.4, ground=Y0, sink=4.8, simplify_tol=.1, batter=.05,
                 about="the MIDDLE WARD's low curtain, rising straight from the moat, swung out in a lobe round each of the inner ward's towers")
GT = dict(kind="D", roof="deck", stair=False, over=4.2, storeyH=4.0)
meg = [middle.tower(f"middle east gate {s} tower", m(48.4, z), R=2.9, e=.7, **GT) for s, z in (("north", -10.4), ("south", -.4))]
mwg = [middle.tower(f"middle west gate {s} tower", m(-53.4, z), R=2.9, e=.7, **GT) for s, z in (("south", -5.2), ("north", -14.8))]
middle.gatehouse("middle east gatehouse", meg[0], meg[1], back=4.6, front=.9, top=8.4, roof_pitch=0, width=3.0, height=2.7)
middle.gatehouse("middle west gatehouse", mwg[0], mwg[1], back=6.0, front=.9, top=8.4, roof_pitch=0, width=3.0, height=2.7, about="the gate to the western island, a hall over its passage")
middle.flight(m(10, -44.0), way=1, width=1.3); middle.flight(m(47, 14), way=1, width=1.3)

# ------------------------------------------------------------------------------------------------ the western island
wl = M(WEST); wl = wl if area2(wl) > 0 else wl[::-1]
A("western revetment", {"type": "sweep", "step": 6, "path": [[r4(x), Y0, r4(z)] for x, z in wl + [wl[0]]], "profile": [[-.45, -1.2], [.55, -1.2], [.55, .75], [-.45, .75]]}, "its unfinished wall, breast-high")

# ----------------------------------------------------------------------------------------------------- the dam front
NF = [(108.6, -142.6), (98.6, -30), (103.6, -26.0), (104.4, -13.6), (107.0, 9.4), (112.0, 10.6), (115.6, 14.2), (116.9, 19.4), (115.2, 24.4), (110.6, 27.8), (97.6, 28.4)]
front = Curtain(W, "dam front", M(NF), closed=False, T=1.8, H=6.2, ground=Y0, sink=4.8, simplify_tol=.05, batter=.05, about="the DAM's east wall over the outer moat: the north dam and the platform before the outer gate")
FT = dict(kind="D", roof="deck", stair=True, over=4.4, storeyH=4.4)
for k, z in enumerate((-119, -93.6, -61)): front.tower(f"north dam tower {k + 1}", m(98.6 + (-30 - z) * 10 / 112.6 + .9, z), R=3.2, e=.9, **FT, about="the north dam's three half-round towers" if not k else None)
og = [front.tower(f"outer gatehouse {s} tower", m(105.4, z), R=3.3, e=1.2, kind="D", roof="deck", stair=True, over=7.4, storeyH=4.6) for s, z in (("north", -24.6), ("south", -14.6))]
front.gatehouse("outer gatehouse", og[0], og[1], back=5.4, front=1.4, top=15.0, roof_pitch=0, width=3.4, height=4.6,
                about="the GREAT OUTER GATEHOUSE in the middle of the dam: from its south turret another gate closed the way along the platform")
front.flight(m(108, 27.4), way=-1, width=1.3); front.flight(m(95.5, -45), way=1, width=1.3)
turret_n = way(759562009)
mass("north gatehouse", turret_n, BED, 11.5, "the gate at the north dam's end, two towers side by side")
merlons("north gatehouse parapet", simplify(turret_n, .3, True), 11.5, step=2.0)
mass("spur bank gate", [(67, -27), (100.6, -27), (100.6, -21.6), (72.6, -21.6), (67, -15.6)], Y0, 5.2, "the cross wall between the north lake and the platform")
merlons("spur bank parapet", [(67, -27), (100.6, -27), (100.6, -21.6), (72.6, -21.6), (67, -15.6)], 5.2)
# the south dam: the wall with its eight buttresses, the hollows between them as surveyed
SD = way(759562014)
mass("south dam", SD, BED, 8.0, "the SOUTH DAM: a wall 86 m long that stands against the lake's weight on eight great buttresses, the faces between them hollowed", walked=True)
bs = [p for p in SD if p[0] > 95.0]; bz = sorted(set(round(p[1]) for p in bs))
merlons("south dam parapet", [(94.6, 28.6), (94.8, 60), (95.0, 85), (95.4, 112.4)], 8.0, closed=False)
A("south dam stair", {"type": "flight", "use": "stair", "steps": 42, "run": .3, "top": r4(8.0 - Y0), "width": 1.6, "at": [[-40.0, Y0, 87.75, r4(PI)]]}, "the way up from the platform")
s_end = Curtain(W, "south end", M([(94.6, 113.4), (92.4, 121), (89.4, 127.6), (84.6, 132.2), (80, 134), (74.4, 133.4), (68.8, 131), (66.4, 127.2), (65.8, 121), (65.6, 111), (65.6, 104)]), closed=False, T=1.6, H=5.6, ground=Y0, sink=4.8, simplify_tol=.05,
                about="the south end's curtain round to the town's gate")
s_end.tower("Felton's Tower", m(80, 134.4), R=4.2, kind="round", roof="deck", stair=True, over=4.6, storeyH=4.4, about="FELTON'S TOWER, which guarded the sluices")
s_end.tower("south gatehouse", m(64.6, 116.4), kind="square", size=(9.6, 2.4), back=3.6, roof="deck", over=5.0, storeyH=4.4, stair=False, about="the SOUTH GATEHOUSE")
W.flush()
# (the gatehouses' roofs: a walked stone deck behind battlements, not a pitch)
for g in [n for n in D.parts if n.endswith("gatehouse") and D.parts[n]["type"] == "enclosure"]:
    p = D.parts[g]; x0, y0, z0, yaw = p["at"][0]; c_, s_ = math.cos(yaw), math.sin(yaw)
    if "points" not in p["plan"] or f"{g} roof" not in D.parts: print("  no deck:", g); continue
    P = [(x0 + x * c_ + z * s_, z0 - x * s_ + z * c_) for x, z in p["plan"]["points"]]; top = y0 + p["height"]
    del D.parts[f"{g} roof"]; D.build.remove(f"{g} roof")
    back = [(z, -x) for x, z in P]                       # (the map's frame, as `mass` and `merlons` take it)
    mass(f"{g} deck", back, top, top + .35, walked=True); merlons(f"{g} parapet", back, top + .35, step=1.9)


# --------------------------------------------------------------------------------------------- the halls of the court
def block(nm, x0, z0, x1, z1, h, t, pitch, sides, about=None, along="x"):
    """a building of the court: its four walls ({side: openings}), its floor, a gabled roof of stone slate"""
    e = t / 2
    for s, a, b in (("north", (x1, z0 + e), (x0, z0 + e)), ("south", (x0, z1 - e), (x1, z1 - e)), ("west", (x0 + e, z0 + t), (x0 + e, z1 - t)), ("east", (x1 - e, z1 - t), (x1 - e, z0 + t))):
        wall(f"{nm} {s} wall", a, b, t, Y0, Y0 + h, sides.get(s, ()), about if s == "north" else None)
    c = m((x0 + x1) / 2, (z0 + z1) / 2); w, l = ((z1 - z0), (x1 - x0)) if along == "x" else ((x1 - x0), (z1 - z0)); yaw = 0 if along == "x" else Q
    A(f"{nm} floor", {"type": "box", "width": r4(z1 - z0 - .2), "length": r4(x1 - x0 - .2), "height": .16, "walked": True, "at": [[r4(c[0]), Y0 - .06, r4(c[1]), 0]]})
    A(f"{nm} roof", {"type": "roof", "form": "gable", "width": r4(w + .5), "length": r4(l + .3), "pitch": pitch, "overhang": .25, "at": [[r4(c[0]), Y0 + h, r4(c[1]), yaw]]})


big = lambda at: (at, 2.1, 1.7, 5.2, ptd(.35))
HX0, HX1, HZ0, HZ1 = -11.6, 14.6, 1.6, 13.6
block("great hall", HX0, HZ0, HX1, HZ1, 8.6, 1.1, 44, {"north": [(-9.6, 1.7, 0, 2.7, ptd(.3)), big(-5.2), big(-.4), big(4.4), big(9.2)], "east": [(2.0, 1.2, 0, 2.1, ptd(.2))], "west": [(-2.4, 1.2, 0, 2.1, ptd(.2))]},
      "the GREAT HALL (remade for Hugh Despenser, 1326): four tall windows to the court and the door at their east end")
two = lambda at: [(at, .9, 1.2, 2.4, ptd(.3))]
block("state apartments", -30.6, 1.0, -12.4, 12.8, 7.6, 1.0, 40, {"north": [(0, 1.4, 0, 2.2, ptd(.2))] + two(-5.6) + two(-3) + two(3.4) + two(6.4), "east": [(2.0, 1.2, 0, 2.1, ptd(.2))]}, "the lord's rooms, between the hall and the south-west tower")
block("chapel range", 15.2, 6.0, 20.6, 13.4, 6.0, .9, 42, {"north": [(0, 1.2, 0, 2.1, ptd(.2))]}, "the buttery and pantry, the chapel over them", along="z")
block("corn mill", 74.9, 26.4, 82.0, 37.4, 4.6, .8, 42, {"west": [(1.5, 1.4, 0, 2.2, ptd(.1))], "north": two(1.2), "south": two(0)}, "the CORN MILL on the platform, driven by the water the dam holds", along="z")
# the hall's inside: the dais at the west, the open hearth in the middle, the long tables down both sides
item = lambda nm, path, *pl, **k: A(nm, {"type": "item", "item": path, "at": [[*map(r4, (m(x, z)[0], y, m(x, z)[1], yaw))] for x, z, y, yaw in pl], **k})
FL = Y0 + .1
c = m(-8.8, 7.6); A("hall dais", {"type": "box", "width": 9.4, "length": 3.0, "height": .3, "walked": True, "at": [[r4(c[0]), FL, r4(c[1]), 0]]}, "the dais under the lord's table")
c = m(1.5, 7.6); A("hall hearth", {"type": "box", "width": 1.9, "length": 1.9, "height": .18, "at": [[r4(c[0]), FL, r4(c[1]), 0]]})
A("hall logs", {"type": "box", "width": .16, "length": 1.1, "height": .16, "at": [[r4(c[0] + dx), FL + .18 + h, r4(c[1]), y] for dx, h, y in ((-.25, 0, .1), (.05, 0, -.15), (.3, 0, .05), (0, .15, 1.4))]})
item("hall tables", "items/furniture/plain-table", *[(x, z, FL, 0) for x in (-3.6, 5.6, 8.2) for z in (4.6, 10.8)])
item("high table", "items/furniture/plain-table", *[(-8.6, z, FL + .3, 0) for z in (5.6, 7.6, 9.6)])
item("hall chairs", "items/furniture/plain-chair", *[(-9.6, z, FL + .3, 0) for z in (5.6, 7.6, 9.6)])

# ------------------------------------------------------------------------------------------------------- the bridges
def bridge(nm, a, b, w=3.6, piers=2, about=None):
    p, q = m(*a), m(*b); L = math.dist(p, q); yaw = math.atan2(-(q[1] - p[1]), q[0] - p[0]); c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); ex, ez = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    A(nm, {"type": "box", "width": r4(L), "length": w, "height": .4, "walked": True, "at": [[r4(c[0]), Y0 - .38, r4(c[1]), r4(yaw)]]}, about)
    A(nm + " rails", {"type": "box", "width": r4(L), "length": .16, "height": .16, "at": [[r4(c[0] - ez * s * (w / 2 - .1)), Y0 + .95, r4(c[1] + ex * s * (w / 2 - .1)), r4(yaw)] for s in (-1, 1)]})
    k = max(2, round(L / 2.4))
    A(nm + " posts", {"type": "box", "width": .16, "length": .16, "height": 1.0, "at": [[r4(p[0] + ex * L * i / k - ez * s * (w / 2 - .1)), Y0, r4(p[1] + ez * L * i / k + ex * s * (w / 2 - .1)), r4(yaw)] for i in range(k + 1) for s in (-1, 1)]})
    if piers: A(nm + " trestles", {"type": "box", "width": .5, "length": w - .4, "height": r4(Y0 - .38 - BED), "at": [[r4(p[0] + ex * L * (i + .5) / piers), BED, r4(p[1] + ez * L * (i + .5) / piers), r4(yaw)] for i in range(piers)]})


bridge("outer bridge", (108.2, -20.2), (138.5, -21.0), 4.0, 5, "the timber bridge over the outer moat to the great gate")
bridge("middle bridge", (51.0, -5.6), (67.4, -8.6), piers=3)
bridge("west bridge", (-74.0, -9.8), (-56.0, -10.0), piers=3)
bridge("far bridge", (-150.4, -43.0), (-132.0, -29.6), piers=4)

# ----------------------------------------------------------------------------------------------------------- the water
lake = way(3330397); outer = way(246677503)
XW, ZN, ZS, XE = -161.0, -149.0, 139.0, 139.0
def clip(P, ax, v, keep):
    out = []
    for i in range(len(P)):
        a, b = P[i - 1], P[i]; ia, ib = keep(a[ax], v), keep(b[ax], v)
        if ia != ib: t = (v - a[ax]) / (b[ax] - a[ax]); out.append(tuple(a[k] + (b[k] - a[k]) * t for k in (0, 1)))
        if ib: out.append(b)
    return out
ge, le = (lambda a, v: a >= v), (lambda a, v: a <= v)
def box(P): return clip(clip(clip(clip(P, 0, XW, ge), 0, XE, le), 1, ZN, ge), 1, ZS, le)
lake, outer = box(simplify(lake, .8, True)), box(simplify(outer, .8, True))
# (one shore: the two waters joined by a slit under the dam's platform, where the dam's own ground covers it)
def join(P, R):
    i, j = min(((i, j) for i in range(len(P)) for j in range(len(R)) if abs(P[i][1]) < 25), key=lambda q: math.dist(P[q[0]], R[q[1]]))
    P = P if area2(P) > 0 else P[::-1]; R = R if area2(R) > 0 else R[::-1]
    i, j = min(((i, j) for i in range(len(P)) for j in range(len(R)) if 0 < P[i][1] < 25 and 0 < R[j][1] < 30), key=lambda q: math.dist(P[q[0]], R[q[1]]))
    return P[:i + 1] + R[j:] + R[:j + 1] + P[i:]
shore = M(join(lake, outer)); xs, zs = [p[0] for p in shore], [p[1] for p in shore]
cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
rel = lambda P: [[round(x - cx, 1), round(z - cz, 1)] for x, z in P]
MOAT = {"pool": True, "hw": r4((max(xs) - min(xs)) / 2), "hd": r4((max(zs) - min(zs)) / 2), "w": 0, "depth": 3.6, "surface": -.9, "x": r4(cx), "z": r4(cz), "shore": rel(shore),
        "islands": [rel(M(simplify(P, .6, True))) for P in (ISLE, WEST)]}
# ------------------------------------------------------------------------------------------------------------ its life
mk = lambda role, *pl, **data: {"type": "marker", "role": role, "at": [[r4(m(x, z)[0]), r4(y), r4(m(x, z)[1]), r4(yaw)] for x, z, y, yaw in pl], **({"data": data} if data else {})}
A("doors", mk("door", (11.1, 1.6, Y0, -Q), w=1.6, h=3.0))
item("trebuchet", "items/siege/trebuchet", (90, 8, Y0, 0), seed=1)
item("onager", "items/siege/onager", (-95, -20, Y0, PI), seed=2)
item("battering ram", "items/siege/battering-ram", (82, 60, Y0, Q), seed=3)
D.first(GROUND)
SITE = {"moat": MOAT}
D.write(f"assets/architecture/{NAME}.json", name="Caerphilly Castle", era="1268 - 1326", region="Wales", params={"detail": 4}, site=SITE, railing={"type": "stone", "height": 1.0},
        about=("CAERPHILLY CASTLE (Gilbert de Clare, from 1268; the hall 1326), the first great concentric castle of Britain, on its surveyed plan: the inner ward with four drum towers and "
               "a twin-towered gatehouse east and west, the great hall and the lord's rooms along its south side, the kitchen tower behind; the low middle ward close round it in the water; the western island; "
               "and the fortified DAM that holds the lakes, its great outer gatehouse, the north dam's towers, the south dam on its buttresses, the mill, Felton's Tower and the south gate. "
               "Whole, as it stood about 1330 (the south-east tower did not lean yet). Plan (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/caerphilly.py, on curtain.py)"))
R_ = W.roles; roofs = [n for n in D.build if n.endswith(" roof")]; timber = [n for n in D.build if "bridge" in n] + R_["timber"] + ["hall logs"]
write_json(f"assets/finishes/{NAME}.json", {"name": "Caerphilly Castle", "building": f"architecture/{NAME}",
    "_about": "Pennant sandstone, grey-brown, coursed; stone slates on the halls, oak on the bridges, gravel in the wards and grass on the western island.",
    "stone": {"color": "#a9a294", "accent": "#8e887b", "pat": "ashlar"},
    "rules": [{"parts": roofs, "surface": "roof", "pattern": "roofs/slate", "palette": "slate"},
              {"parts": roofs, "surface": "ceiling", "pattern": "timber/boards", "palette": "walnut"},
              {"parts": timber, "pattern": "timber/boards", "palette": "oak"},
              {"parts": ["western island"], "surface": "floor", "pattern": "materials/grass", "palette": "carcassonne-grass"},
              {"parts": ["central island", "dam platform", "north dam"], "surface": "floor", "pattern": "stone/sand", "palette": "gravel"},
              {"parts": [n for n in D.build if n.startswith(("great hall", "state apartments")) and n.endswith("wall")], "side": "in", "surface": "wall", "pat": "plaster", "color": "#e6dfcd", "accent": "#d6cdb8", "_about": "limewashed inside"},
              {"pattern": "stone/ashlar", "palette": "pennant-sandstone", "moss": True}]})
hd = m(11.1, 1.6)
write_json(f"assets/doors/{NAME}.json", {"name": "Caerphilly Castle: doors", "building": NAME, "_about": "Caerphilly: the great hall's door -- oak under iron", "doors": [
    {"_about": "the great hall's door", "markers": True, "near": [r4(hd[0]), r4(hd[1])], "style": "gothic", "leaves": 1}]})
print(NAME, len(D.parts), "parts", "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
