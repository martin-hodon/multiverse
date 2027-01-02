#!/usr/bin/env python3
"""THE WINTER PALACE, St Petersburg (Bartolomeo Francesco Rastrelli, 1754-62; its rooms made again after the fire of 1837).   python3 code/tools/archgen/winter_palace.py

THE FRAME: the gate's axis on x = 0, +z the front to Palace Square, -z the front to the Neva, x - the Admiralty's side; y 0 the ground. MEASURED ((c) OpenStreetMap contributors, ODbL 1.0): the outline with every step of its four fronts, the great court and the five small ones,
made square. KNOWN: three storeys, 22 m to the cornice, some 30 m with the figures; two tiers of white columns, the upper through two storeys; 176 figures along the roof; the triple gate; the Jordan Staircase in the north-east on the river's side; the cathedral's gold dome in the south-east.
ESTIMATED: the window axes (even ones), the single storeys' heights, the inner walls: each range is given a spine and a few cross walls, of the 1,500 rooms only the great halls and the staircase are told apart. NOT BUILT: the Small Hermitage and the bridges to it, the Alexander Column and the General Staff across the square."""
import math
import blocks
from aachen_kit import PI, SITE, M3, r4, slab
from blocks import BAL, BLOCKS, FLAT, SEMI, block, doorway, iwall, rect_pts, win
from kit import index_add, plant, write_json
from mansion import bays, decks, inside, meet, take
from stage import Stage, climb
from stairs import dogleg

S = Stage("winter-palace", "Winter Palace, St Petersburg")
FG, ST = .3, [6.4, 9.0, 6.6]; F1, F2, TOP = FG + 6.4, FG + 15.4, FG + 22.0
GROUND, STATE, SMALL = win(1.3, 1.7, 3.2, SEMI, {"head": False, "keystone": True}), win(1.0, 1.8, 5.0, SEMI, {"head": "pediment", "pediment": "segmental", "sill": True}), win(1.3, 1.6, 2.4, FLAT, {"head": False, "sill": True})
PLAIN = [win(1.3, 1.6, 3.0), win(1.0, 1.7, 4.6), win(1.3, 1.5, 2.3)]
COURTS = [[(38, 62.5), (-36, 62.5), (-36, 35.4), (-51, 35.4), (-51, -44), (-35.4, -44), (-35.4, -60.2), (-10, -60.2), (-10, -47.5), (10, -47.5), (10, -60.2), (36.3, -60.2), (36.3, -44), (51.7, -44), (51.7, -31.5), (44.5, -31.5), (44.5, 22.2), (52.8, 22.2), (52.8, 35.3), (38, 35.3)],
          rect_pts(76, 103, -76.8, -52), rect_pts(80.7, 99.3, 45, 64), rect_pts(55.8, 68, 45, 63.5), rect_pts(-72, -57, 47, 58), rect_pts(-86.7, -65, -70, -61.3)]
GATES = (-9.3, 0, 9.3); DOORS = []


def within(P, x, z): return sum((a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, P[1:] + P[:1])) % 2
def court(x, z): return any(within(P, x, z) for P in COURTS)


def door(name, x, z, way, w=2.0, h=3.9):
    doorway(name, x, z, w=w, h=h, head=SEMI, sill=0); DOORS.append({"part": name, "near": [[x, z]], "below": 5, "from": [x - way[0] * 4, z - way[1] * 4], "style": "baroque"})


def house():
    def B(nm, p, about=None, plain=()):
        p = [[a, b] for a, b in p]; P = p if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) < 0 else p[::-1]
        def wins(i, n, k): (a, b), (c, d) = P[i], P[(i + 1) % len(P)]; return (PLAIN if court((a + c) / 2 + n[0] * 2, (b + d) / 2 + n[1] * 2) else [GROUND, STATE, SMALL])[k]
        W = {}; block(nm, P, ST, None, about=about, y=FG, floor=0)
        for i in range(len(P)): _, _, L, e = blocks.edge(BLOCKS[nm], i); W.setdefault((round(-e[1]), round(e[0])), []).append((L, i))
        BLOCKS[nm]["wins"] = lambda n, k, W=W: wins(max(W[(round(n[0]), round(n[1]))])[1], n, k)
    B("square front", [(-36, 86.5), (38, 86.5), (38, 62.5), (-36, 62.5)], "THE FRONT TO PALACE SQUARE: the triple gate to the great court under the state rooms")
    B("south-west step", [(-57, 83.2), (-49.4, 83.2), (-49.4, 78.4), (-36, 78.4), (-36, 35.4), (-51, 35.4), (-51, 47), (-57, 47)])
    B("south-west front", [(-72, 83.2), (-57, 83.2), (-57, 58), (-72, 58)]); B("south-west wing", [(-104, 78.4), (-88.5, 78.4), (-88.5, 83.2), (-72, 83.2), (-72, 47), (-104, 47)], "the wing toward the Admiralty")
    B("west range", [(-82, 47), (-51, 47), (-51, -53.3), (-82, -53.3), (-82, -44.9), (-85.2, -44.9), (-85.2, -28.1), (-82, -28.1), (-82, -8.3), (-88.4, -8.3), (-88.4, 0), (-82, 0), (-82, 19.9), (-85, 19.9), (-85, 37.3), (-82, 37.3)], "THE WEST RANGE, the private apartments")
    B("north-west wing", [(-105.5, -53.3), (-86.7, -53.3), (-86.7, -91.9), (-105.5, -91.9)]); B("north-west front", rect_pts(-86.7, -51.5, -91.9, -70)); B("north-west link", rect_pts(-86.7, -65, -61.3, -53.3)); B("north-west inner", [(-65, -53.3), (-51, -53.3), (-51, -60.2), (-51.5, -60.2), (-51.5, -70), (-65, -70)])
    B("north-west step", rect_pts(-51, -35.4, -60.2, -44)); B("river front", [(-51.5, -60.2), (51.7, -60.2), (51.7, -85.3), (11.3, -85.3), (11.3, -90.2), (-11.3, -90.2), (-11.3, -85.3), (-51.5, -85.3)], "THE NEVA FRONT: the Nicholas Hall and its anterooms, two storeys high"); B("court hall", rect_pts(-10, 10, -60.2, -47.5))
    B("north-east step", rect_pts(36.3, 51.7, -60.2, -44)); B("north-east inner", rect_pts(51.7, 76, -76.8, -37.3)); B("north-east front", [(51.7, -76.8), (118.4, -76.8), (118.4, -81.8), (111, -81.8), (111, -91.1), (51.7, -91.1)], "the river front's east end with the JORDAN STAIRCASE")
    B("north-east side", rect_pts(103, 118.4, -76.8, -52)); B("north-east link", [(76, -37.3), (111.4, -37.3), (111.4, -44.6), (118.4, -44.6), (118.4, -52), (76, -52)])
    B("east range", [(52.8, 28.4), (76, 28.4), (76, -37.3), (51.7, -37.3), (51.7, -31.5), (44.5, -31.5), (44.5, 22.2), (52.8, 22.2)], "THE EAST RANGE: the Field Marshals' Hall, the Small Throne Room, the Armorial Hall"); B("throne wing", rect_pts(76, 117.8, -16.9, 8.1), "ST GEORGE'S HALL, the great throne room")
    B("church range", [(55.8, 45), (118.5, 45), (118.5, 35.7), (113.2, 35.7), (113.2, 28.4), (55.8, 28.4)], "the range of the palace cathedral, its gold dome over the roof"); B("south-east step", [(38, 78.4), (52, 78.4), (52, 82.4), (55.8, 82.4), (55.8, 28.4), (52.8, 28.4), (52.8, 35.3), (38, 35.3)])
    B("south-east front", rect_pts(55.8, 80.7, 63.5, 82.4)); B("south-east middle", rect_pts(68, 80.7, 45, 63.5)); B("south-east wing", [(80.7, 82.4), (91.3, 82.4), (91.3, 78.4), (111.7, 78.4), (111.7, 72), (118.5, 72), (118.5, 64), (80.7, 64)]); B("south-east side", rect_pts(99.3, 118.5, 45, 64))
    halls = ("river front", "throne wing"); meet(middle=lambda a, b: (0, 1) if a in halls or b in halls else (0, 1, 2), w=1.8, h=3.4)
    for x in GATES:
        for z in (86.5, 62.5): doorway("square front", x, z, w=3.9, h=5.5, head=SEMI, sill=0)
    for a in (("river front", 0, -90.2, (0, -1), 2.4, 4.4), ("north-east front", 81.4, -91.1, (0, -1), 2.4, 4.4), ("west range", -88.4, -4.15, (-1, 0)), ("south-west wing", -80, 83.2, (0, 1)), ("south-east front", 68.2, 82.4, (0, 1)), ("church range", 84, 28.4, (0, -1)), ("west range", -51, 0, (1, 0)), ("east range", 44.5, -4.6, (-1, 0)), ("court hall", 0, -47.5, (0, 1), 2.4, 4.4),
              ("north-east inner", 76, -64.4, (1, 0)), ("south-east middle", 68, 54, (-1, 0)), ("south-east side", 99.3, 54.5, (-1, 0)), ("south-west step", -57, 52.5, (-1, 0)), ("north-west front", -76, -70, (0, 1))): door(*a)
    blocks.write_blocks()
    # the stairs: the Jordan Staircase, two dog-legged ones
    W, G, half, wells = 2.2, .4, 2.4, {"north-east front": [(0, (11.3, 11.4, 92.35, -83.95)), (1, (16.0, 11.4, 92.0, -83.95))]}
    for nm, X, Z in (("south-west step", -45.0, 50.0), ("south-east step", 47.0, 50.0)):
        wells[nm] = [(k, (2 * half + .04, 9.9, X, Z + 4.81)) for k in (0, 1)]
        for k, (y0, y1, n) in enumerate(((FG, F1, 40), (F1, F2, 50))): blocks.add(f"{nm} stair {k + 1}", dogleg(r4((y1 - y0) / n), .3, n // 2, W, G, 2.0, -(W + G) / 2, [X - (W + G) / 2, y0, Z, -PI / 2], .15), last=True)
    decks(wells, skip=[("river front", 1), ("throne wing", 1)])
    yb = (FG + F1) / 2
    climb(S, "marble", "jordan stair foot", (96.5, -83.95), (-1, 0), 4.0, FG, yb, 18, .35, soffit=.4, railing=True); S.put("marble", "jordan stair landing", slab(rect_pts(87.0, 90.2, -89.55, -78.35), FG - .05, yb), walked=True)
    for k, z in enumerate((-88.1, -79.8)): climb(S, "marble", f"jordan stair {'north' if k == 0 else 'south'} flight", (90.2, z), (1, 0), 2.8, yb, F1, 18, .4333, soffit=.4, railing=True)
    c = M3().lathe([(.62, 0), (.62, .35), (.5, .5), (.45, .9), (.38, 6.6), (.5, 6.75), (.62, 7.1), (.62, 7.3)], 20)
    S.put("granite", "jordan stair columns", c, [SITE.place(x, F1 - .02, z) for x in (98.6,) for z in (-89.0, -86.0, -82.0, -79.0)], about="THE JORDAN STAIRCASE: marble flights to either side of a landing, columns of grey granite before the state rooms")
    S.put("trim", "jordan stair architrave", M3().box(98.6, -83.95, 1.3, 12.2, F1 + 7.25, F1 + 8.9))
    S.put("trim", "hall columns", c, [SITE.place(x, F1 - .02, z) for x in [-44 + 8 * k for k in range(12)] for z in (-82.6, -62.9)] + [SITE.place(x, F1 - .02, z) for x in [80 + 5.6 * k for k in range(7)] for z in (-14.2, 5.4)], about="the columns along the Nicholas Hall and St George's Hall"); e = M3()
    for x0, x1, z in ((-45, 45, -82.6), (-45, 45, -62.9), (79, 115, -14.2), (79, 115, 5.4)): e.box((x0 + x1) / 2, z, x1 - x0, 1.3, F1 + 7.25, F1 + 8.5)
    S.put("trim", "halls' entablatures", e)
    L3 = [(FG, 6.4), (0, 9.0), (0, 6.3)]
    for nm, a, b, D in (("west range spine", (-66, -52), (-66, 46), (8, 30, 50, 70, 90)), ("square front spine", (-35, 76.5), (-14.5, 76.5), (6, 15)), ("square front spine 2", (14.5, 76.5), (37, 76.5), (6, 16)), ("east range spine", (60, -36.3), (60, 27.4), (8, 30, 46, 58)), ("church range wall", (72, 29.4), (72, 44), (11,)), ("church range wall 2", (95.5, 29.4), (95.5, 44), (11,)),
                     ("gate wall west", (-14.5, 63.5), (-14.5, 85.5), (6, 17)), ("gate wall east", (14.5, 63.5), (14.5, 85.5), (6, 17)), ("north-west wall", (-69, -90.9), (-69, -71), (10,)), ("south-west wall", (-88.5, 48), (-88.5, 77.4), (5, 24)), ("south-east wall", (99, 65), (99, 77.4), (6,)), ("north-east wall", (64, -75.8), (64, -38.3), (8, 30)), ("north-east wall 2", (81, -77.8), (81, -90.1), (3,))):
        iwall(nm, a, b, [list(D)] * 3, L3)
    for k, z in enumerate((-35, -14, 9, 28)):
        for j, (x0, x1) in enumerate(((-81, -66.2), (-65.8, -52))): iwall(f"west range wall {2 * k + j + 1}", (x0, z), (x1, z), [[6]] * 3, L3)
    take(S, lambda n: "trim" if "balustrade" in n else "marble" if "stair" in n else "stone")


def dress():
    """the two tiers of white columns on the outer fronts, the roofs, the balustrade and its figures"""
    low = M3(); low.block(-.62, .62, 0, 1.15, -.27, 1.1); low.lathe([(.56, 1.1), (.56, 1.22), (.46, 1.35), (.44, 1.5), (.38, 5.0), (.44, 5.1), (.56, 5.35), (.56, 5.45)], 14, 0, .6); low.block(-.62, .62, 0, 1.15, 5.43, 5.9); low.block(-.78, .78, 0, 1.3, 5.9, 6.34)
    up = M3(); up.block(-.66, .66, 0, 1.2, 6.34, 7.3); up.lathe([(.6, 7.3), (.6, 7.45), (.5, 7.6), (.48, 7.8), (.4, 18.4), (.46, 18.5), (.5, 18.9), (.66, 19.5), (.66, 19.65)], 16, 0, .6); up.block(-.64, .64, 0, 1.18, 19.63, 20.9); up.block(-.85, .85, 0, 1.45, 20.9, 21.5); up.block(-1.0, 1.0, 0, 1.6, 21.5, 21.97)
    at_, rail, seen = [], [], set()
    for n, i, a, b, w in bays(court):
        yaw = math.atan2(w[0], w[1]); L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); q = lambda p, s: (p[0] - w[0] * .55 + d[0] * s, p[1] - w[1] * .55 + d[1] * s); rail.append((q(a, .36), q(b, -.36)))
        P = BLOCKS[n]["pts"]; near = lambda p, s: .95 * s if any(math.dist(p, c) < .2 for c in P) else 0
        for p, s in ((a, 1), (b, -1)):
            x, z = p[0] + d[0] * near(p, s), p[1] + d[1] * near(p, s); k = (round(x, 1), round(z, 1), round(yaw, 1))
            # (none where the next wall comes forward of this one, a step's inner corner)
            if k in seen or inside(x + w[0] * .8 + d[0] * 1.0, z + w[1] * .8 + d[1] * 1.0) or inside(x + w[0] * .8 - d[0] * 1.0, z + w[1] * .8 - d[1] * 1.0): continue
            seen.add(k); at_.append((x, z, yaw, w))
    gate = lambda x, z: any(abs(x - g) < 2.5 for g in GATES) and z > 80
    S.put("trim", "lower columns", low, [SITE.place(x, FG, z, a) for x, z, a, _ in at_ if not any(math.dist((x, z), d["near"][0]) < 1.7 for d in DOORS) and not gate(x, z)], about="the lower tier of white columns, Ionic")
    S.put("trim", "upper columns", up, [SITE.place(x, FG, z, a) for x, z, a, _ in at_], about="the upper tier, Composite, through two storeys")
    for a, b in rail: BAL.run(a, b, TOP)
    for k, v in BAL.parts("balustrade").items(): S.add("trim", k, {q: u for q, u in v.items() if q != "at"}, None, v.get("at", [[0, 0, 0, 0]]))
    top = {}
    for x, z, a, w in at_: top.setdefault((round((x - w[0] * .55) / 1.3), round((z - w[1] * .55) / 1.3)), (x - w[0] * .55, z - w[1] * .55, a))
    T = list(top.values()); S.put("trim", "roofline pedestals", M3().box(0, 0, .8, .8, -.05, 1.35), [SITE.place(x, TOP, z, a) for x, z, a in T])
    figs = [p for k, p in enumerate(T) if k % 4 != 3]; urn = [p for k, p in enumerate(T) if k % 4 == 3]
    for v in range(3): S.put("bronze", f"roof figures {v + 1}", figure(v), [SITE.place(x, TOP + 1.33, z, a) for x, z, a in figs[v::3]], about="THE FIGURES along the roof, 176 in the real palace: gods, virtues, arms" if v == 0 else None, cantilever=True)
    S.put("bronze", "roof urns", M3().lathe([(.3, 0), (.14, .18), (.16, .3), (.46, .8), (.5, 1.1), (.3, 1.25), (.36, 1.35), (.12, 1.6), (.03, 1.95)], 14), [SITE.place(x, TOP + 1.33, z, a) for x, z, a in urn])
    e = 1.15; hips = {"west range": (-82, -51, -53.3, 47), "river front": (-51.5, 51.7, -85.3, -60.2), "south-west step": (-51, -36, 35.4, 78.4), "south-west wing": (-104, -72, 47, 78.4), "east range": (52, 76, -37.3, 28.4), "south-east step": (38, 52.8, 35.3, 78.4), "south-east wing": (80.7, 111.7, 64, 78.4),
                      "church range": (55.8, 90.4, 28.4, 45), "north-east front": (51.7, 111, -91.1, -76.8), "north-east link": (76, 111.4, -52, -37.3), "north-west inner": (-65, -51.5, -70, -53.3)}
    for n, B in BLOCKS.items():
        X, Z = zip(*B["pts"]); x0, x1, z0, z1 = hips.get(n, (min(X), max(X), min(Z), max(Z))); w, l = x1 - x0 - 2 * e, z1 - z0 - 2 * e
        S.add("roof", f"{n} roof", {"type": "roof", "form": "hip", "width": r4(min(w, l)), "length": r4(max(w, l)), "pitch": 14, "overhang": 0}, None, [[r4((x0 + x1) / 2), TOP - .02, r4((z0 + z1) / 2), r4(PI / 2) if w > l else 0]])
    S.put("roof", "chimneys", M3().box(0, 0, 1.2, 2.2, TOP - .3, TOP + 4.6), [SITE.place(x, 0, z) for x, z in ((-66, -40), (-66, -12), (-66, 12), (-66, 34), (60, -24), (60, 0), (60, 18), (-28, 74.5), (28, 74.5), (-36, -72), (-18, -72), (18, -72), (36, -72), (64, -62), (64, -46))])
    x, z, y, R = 97.0, 36.7, TOP - .1, 4.0; d = M3().lathe([(R + .5, y), (R + .5, y + 1.6), (R, y + 1.9), (R, y + 6.4), (R + .5, y + 6.7), (R + .5, y + 7.2), (R - .3, y + 7.2)], 32, x, z); S.put("stone", "church drum", d); w, t = M3(), M3()
    for i in range(8):
        a = PI / 4 * i; c, s = math.cos(a), math.sin(a); q = lambda u, v, o: (x + c * (R + o) - s * u, y + v, z + s * (R + o) + c * u); O = [(-.55, 2.4), (.55, 2.4), (.55, 5.0), (.38, 5.5), (0, 5.7), (-.38, 5.5), (-.55, 5.0)]; w.rings([[q(u, v, o) for u, v in O] for o in (-.3, .05)]); a += PI / 8; t.lathe([(.3, y + 1.8), (.24, y + 2.1), (.2, y + 5.9), (.34, y + 6.45)], 10, x + (R + .15) * math.cos(a), z + (R + .15) * math.sin(a))
    S.put("dark", "church drum's windows", w); S.put("trim", "church drum's columns", t)
    g = M3().lathe([(R + .05, y + 7.15), (R + .2, y + 8.0), (R * 1.03, y + 9.2), (R * .9, y + 10.6), (R * .68, y + 11.8), (R * .4, y + 12.7), (R * .24, y + 13.1), (R * .22, y + 14.3), (R * .3, y + 14.5), (R * .3, y + 14.9), (R * .16, y + 15.5), (.1, y + 16.0), (.08, y + 16.3)], 32, x, z); g.box(x, z, .14, .14, y + 16.2, y + 18.4); g.box(x, z, 1.1, .13, y + 17.5, y + 17.65); S.put("gilt", "church dome", g, about="the gold dome of the palace cathedral")


def figure(v):
    """a draped figure 2.9 m high on the roof, seen from far below: robe, shoulders, head, one arm with a spear, a shield or a wreath"""
    m = M3(); n = 10; e = lambda a, b, y, x=0.0: [(x + a * math.cos(2 * PI * i / n) * (1 + .06 * math.cos(6 * PI * i / n)), y, b * math.sin(2 * PI * i / n)) for i in range(n)]
    m.rings([e(.46, .42, 0), e(.42, .38, .25), e(.34, .3, 1.0, .04), e(.36, .28, 1.35, .06), e(.27, .21, 1.75, .03), e(.36, .24, 2.1), e(.38, .2, 2.3), e(.12, .12, 2.42), e(.1, .1, 2.5)]); m.rings([e(.09, .1, 2.46), e(.17, .2, 2.6), e(.18, .21, 2.74), e(.08, .1, 2.93)])
    if v == 0: m.beam((.36, 2.2, 0), (.7, 1.85, .2), .17, .17); m.beam((.7, 1.85, .2), (.78, 2.35, .3), .14, .14); m.beam((.8, .02, .32), (.78, 3.6, .3), .06, .06); m.beam((-.36, 2.2, 0), (-.5, 1.55, .12), .17, .17)
    if v == 1: m.beam((-.36, 2.2, 0), (-.72, 2.55, .15), .17, .17); m.beam((-.72, 2.55, .15), (-.66, 3.1, .2), .14, .14); m.beam((.36, 2.2, 0), (.48, 1.6, .2), .17, .17); m.beam((.48, 1.6, .2), (.1, 1.5, .42), .14, .14)
    if v == 2: m.beam((.36, 2.2, 0), (.56, 1.5, .1), .17, .17); m.rings([[(.62 + .09 * s, .75 + .72 * math.cos(2 * PI * i / 12), .1 + .48 * math.sin(2 * PI * i / 12)) for i in range(12)] for s in (-1, 1)]); m.beam((-.36, 2.2, 0), (-.62, 1.8, .25), .17, .17); m.beam((-.62, 1.8, .25), (-.3, 1.95, .5), .14, .14)
    return m


def round_about():
    HULL = [(-104, 78.4), (-88.5, 78.4), (-88.5, 83.2), (-49.4, 83.2), (-49.4, 78.4), (-36, 78.4), (-36, 86.5), (38, 86.5), (38, 78.4), (52, 78.4), (52, 82.4), (91.3, 82.4), (91.3, 78.4), (111.7, 78.4), (111.7, 72), (118.5, 72), (118.5, 35.7), (113.2, 35.7), (113.2, 28.4), (76, 28.4), (76, 8.1), (117.8, 8.1), (117.8, -16.9), (76, -16.9), (76, -37.3), (111.4, -37.3), (111.4, -44.6), (118.4, -44.6), (118.4, -81.8), (111, -81.8), (111, -91.1), (51.7, -91.1), (51.7, -85.3), (11.3, -85.3), (11.3, -90.2), (-11.3, -90.2), (-11.3, -85.3), (-51.5, -85.3), (-51.5, -91.9), (-105.5, -91.9), (-105.5, -53.3), (-82, -53.3), (-82, -44.9), (-85.2, -44.9), (-85.2, -28.1), (-82, -28.1), (-82, -8.3), (-88.4, -8.3), (-88.4, 0), (-82, 0), (-82, 19.9), (-85, 19.9), (-85, 37.3), (-82, 37.3), (-82, 47), (-104, 47)]
    S.put("paving", "platform", slab(HULL, -.3, FG), walked=True, about="the floor the palace stands on, its courts on the same level")
    S.put("ground", "ground", slab([(-122, 104), (134, 104), (134, -106), (-122, -106)], -.3, .05), walked=True, about="the quay, the gardens' edge, the square's: paving only"); st = M3()
    for d in DOORS:
        (x, z), (fx, fz) = d["near"][0], d["from"]; w = ((x - fx) / 4, (z - fz) / 4)
        if not inside(x + w[0] * 2, z + w[1] * 2) and not court(x + w[0] * 2, z + w[1] * 2): st.box(x + w[0] * .5, z + w[1] * .5, 3.2 if w[1] else 1.1, 1.1 if w[1] else 3.2, -.1, .175)
    st.box(0, 87.1, 24, 1.2, -.1, .175); S.put("paving", "door steps", st, walked=True)
    S.put("lawn", "court garden", slab([(-22, 20), (18, 20), (18, -26), (-22, -26)], FG - .2, FG + .04, [[(-8, 3), (-8, -9), (4, -9), (4, 3)][::1]]), walked=True); S.put("marble", "court fountain", M3().lathe([(2.6, FG - .05), (2.6, FG + .55), (2.3, FG + .55), (2.2, FG + .25), (.4, FG + .25), (.3, FG + 1.5), (1.0, FG + 1.9), (.9, FG + 1.95), (.1, FG + 1.75)], 24, -2, -3))
    class D: add = staticmethod(lambda n, d, *a, **k: S.add("tree", n, {q: v for q, v in d.items() if q not in ("at", "_about")}, None, d.get("at", [[0, 0, 0, 0]])))
    plant(D, "broadleaf", [(x, FG, z) for x in (-18, 14) for z in (-22, -9, 4, 16)])
    item = lambda k, A: S.item(f"furniture {k}", f"furniture/{k}", A, **({"solid": False} if k == "chandelier" else {})); item("chandelier", [(x, 14.6, -72.7, 0) for x in range(-36, 37, 12)] + [(x, 14.6, -4.4, 0) for x in (84, 92, 100, 108)] + [(92, 15.5, -84, 0)]); item("throne", [(114.6, F1, -4.4, -PI / 2)]); item("console-table", [(x, F1, 83.9, PI) for x in (-24, 24)])


if __name__ == "__main__":
    house(); dress(); round_about()
    GREEN, WHITE = ["#8fb9a6", "#83ad9a", "#9bc3b1", "#7aa391"], {"pattern": "stone/plaster", "palette": "plaster-white"}; B = list(BLOCKS); F = [n for n, *_ in S.parts if " floor " in n]
    rules = [{"parts": ["kind:glass"], "pattern": "glass/quarries", "palette": ["#5f7178", "#54656c", "#6d8087", "#64767d"], "turn": 90}, {"parts": ["furniture chandelier"], "pattern": "roofs/gold leaf", "palette": "gold"},
             {"parts": ["throne wing"], "side": "in", "surface": "wall", "above": F1 + .1, "pattern": "fabrics/damask", "palette": "damask-red"}, {"parts": ["east range", "east range spine"], "side": "in", "surface": "wall", "above": F1 + .1, "pattern": "panels/wainscot", "palette": "baroque"},
             {"parts": [n for n, *_ in S.parts if "ceiling" in n], "surface": "floor", "pattern": "roofs/sheet metal", "palette": "copper"}, {"parts": F, "surface": "floor", "pattern": "timber/herringbone", "palette": "oak"}, {"parts": ["platform"], "side": "in", "surface": "floor", "pattern": "floors/checker", "palette": "marble-grey"}, {"parts": B, "side": "in", **WHITE}, {"parts": [n for n, *_ in S.parts if "ceiling" in n or " floor " in n or "spine" in n or " wall" in n], **WHITE},
             {"parts": ["kind:moulding", "kind:column", "kind:bars"], **WHITE}, {"parts": B, "side": "out", "pattern": "stone/plaster", "palette": GREEN, "_about": "the sea-green of today (sandy yellow under Elizabeth, dull red before 1946)"}]
    S.write("THE WINTER PALACE in St Petersburg, the tsars' seat on the Neva (Bartolomeo Francesco Rastrelli for the empress Elizabeth, 1754-62; rebuilt inside after the fire of 1837): sea-green fronts of 210 m and 175 m behind two tiers of white columns, a balustrade with figures and urns all round, a triple gate from Palace Square to the great court, five small courts, the Jordan Staircase, the Nicholas Hall on the river, St George's Hall with the throne, the cathedral's gold dome. "
            "The outline (c) OpenStreetMap contributors, ODbL 1.0, made square; estimated: the window axes, the storeys' heights, the inner walls. Not built: the Small Hermitage and its bridges, the Alexander Column, most of the 1,500 rooms.",
            {"stone": {"pattern": "stone/plaster", "palette": GREEN}, "trim": ("#f1efe6", "#dfdcd0"), "marble": ("#e8e6e0", "#d3d0c8"), "granite": {"pattern": "stone/granite", "palette": "granite"}, "bronze": ("#4f5f56", "#3e4c45"), "gilt": {"pattern": "roofs/gold leaf", "palette": "gold"}, "roof": {"pattern": "roofs/sheet metal", "palette": "copper"}, "dark": ("#3c484d", "#2f393d"),
             "paving": {"pattern": "floors/flagstones", "palette": "granite"}, "ground": {"pattern": "floors/flagstones", "palette": "granite"}, "lawn": {"pattern": "materials/grass", "palette": "lawn"}, "tree": ("#4f7a3c", "#3f6530")},
            rules=rules, era="baroque", region="St Petersburg, Russia", railing={"type": "balusters"}, site={"glazed": True}, signature=["upper columns", "roof figures 1", "church dome", "jordan stair columns"])
    write_json("assets/doors/winter-palace.json", {"name": "Winter Palace: doors", "building": "winter-palace", "_about": "the outer doors, the courts'", "doors": DOORS}); index_add(("Doors", "doors/winter-palace"))
