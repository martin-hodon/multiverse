#!/usr/bin/env python3
"""THE REICHSTAG, Berlin (Paul Wallot, 1884-94; burnt 1933, stormed 1945; the glass dome, the chamber and the roof terrace Norman Foster's,
1995-99): the seat of the Bundestag as it stands since 1999.                 python3 code/tools/archgen/reichstag.py

THE FRAME: +z WEST (the portico, the Platz der Republik), +x SOUTH, y 0 the square.
MEASURED (de.wikipedia "Reichstagsgebaeude"; bundestag.de "Die Kuppel"): 137 x 104 m over all, the corner towers 46 m; the roof terrace 24 m up; the
dome 23.5 m high to 47 m, 38 to 40 m across, 24 steel ribs and 17 rings, open at the top; two ramps of 230 m each, 1.8 m wide, wound opposite each
other to a platform of 200 m2 at 40.7 m; the cone of 360 mirrors, 2.5 m at its foot and 16 m at its top; six Corinthian columns under the gable "DEM DEUTSCHEN VOLKE" (1916).
ESTIMATED: the storeys within the 24 m, the bays, the depths of the risalits, the courts' and rooms' partitions. NOT BUILT: the basement with the tunnel, the mezzanines,
the tribunes over the chamber, the carved arms and the gable's relief, the roof restaurant."""
import math
from kit import FLAT, ROUND, at, r4, index_add, write_json
from lettering import raised
from monument import Site
from neoclassical import Balusters
from rooms import House, Shell, rect, Q, PI, r3
from statuary import statue, FACE_PZ, FACE_NZ, FACE_PX, FACE_NX

S = Site("reichstag", "Reichstag"); D = S.D; H = House(D); bal = Balusters(h=1.1, every=.55)
X, Z, T, OUT = 68.0, 45.5, 1.2, 1.5                                     # the body's half length and depth, its walls, how far towers and risalits stand out
RISE = .17; ST = (5.1, 10.2, 5.5, 4.5); L1, L2, LR = 5.1, 15.3, 24.14    # the storeys; the main floor, the upper one, the roof terrace (30, 60 and 52 steps)
TX, TZ = 52.5, 30.0                                                      # the corner towers' inner edges
CH = (17.0, 15.6); COURT = (24.0, 46.0, 15.0)                            # the chamber's half width and depth; the courts (x from, to; half depth)
RD, HD, OC = 19.6, 23.3, 10.5                                            # the dome's half width, its height, the well in its floor
four = [(s, t) for s in (1, -1) for t in (1, -1)]
GABLE = 15.0


def body():
    o = lambda x, z: [r3(x), r3(z)]
    W = [(-X - OUT, Z + OUT), (-TX, Z + OUT), (-TX, Z), (-17, Z), (-17, Z + OUT), (17, Z + OUT), (17, Z), (TX, Z), (TX, Z + OUT), (X + OUT, Z + OUT)]
    E_ = [(X + OUT, TZ), (X, TZ), (X, 9), (X + OUT, 9), (X + OUT, -9), (X, -9), (X, -TZ), (X + OUT, -TZ)]
    B = [(X + OUT, -Z - OUT), (TX, -Z - OUT), (TX, -Z), (15, -Z), (15, -Z - OUT), (-15, -Z - OUT), (-15, -Z), (-TX, -Z), (-TX, -Z - OUT), (-X - OUT, -Z - OUT)]
    N_ = [(-x, z) for x, z in E_[::-1]]
    S_ = Shell(W + E_ + B + N_, ST, T)
    low = lambda p: S_.put(p, 0, 1.9, 1.3, 2.5, {"profile": "segmental", "rise": .3}); great = lambda p, w=2.4: S_.put(p, 1, w, 1.3, 6.4, ROUND, {"head": "cornice", "keystone": True, "sill": True})
    small = lambda p: S_.put(p, 2, 1.8, .35, 1.75, FLAT, {"head": False, "sill": True})
    wz = [22.2 + 6.05 * k for k in range(5)]; xs = [s * x for s in (1, -1) for x in wz]
    faces = [(x, Z) for x in xs] + [(x, -Z) for x in xs] + [(s * X, t * z) for s, t in four for z in (13.2, 19.5, 25.8)] \
        + [(s * (X + OUT - 8.5 + u), t * (Z + OUT)) for s, t in four for u in (-4.9, 0, 4.9)] + [(s * (X + OUT), t * (Z + OUT - 8.5 + u)) for s, t in four for u in (-4.9, 0, 4.9)] \
        + [(s * 11.2, -Z - OUT) for s in (1, -1)] + [(s * 5.6, -Z - OUT) for s in (1, -1)] + [(s * (X + OUT), t * 6) for s, t in four]
    for p in faces: low(p); great(p); small(p)
    for x in (-5.2, 0, 5.2): S_.door((x, Z + OUT), 1, 2.8, 6.2, ROUND, {"head": False, "keystone": True}); small((x, Z + OUT))
    for s in (1, -1): great((s * 12, Z + OUT)); small((s * 12, Z + OUT))
    for p in ((0, -Z - OUT), (X + OUT, 0), (-X - OUT, 0)): S_.door(p, 0, 3.2, 4.1, ROUND, {"head": False, "keystone": True}); great(p, 3.0); small(p)
    clear = [[r3(2 * 17 / 2 - 15.5), r3(17 + 15.5), -1, 21]]
    D.add("body", S_.part(interior=False, orders=[{"tier": 1, "kind": "corinthian", "span": 2}], courses={"clear": {"4": clear}}), "Wallot's four fronts: a rusticated ground storey, the main and the upper one under a giant Corinthian order, an attic")
    c = [(x - math.copysign(.35, x) if abs(x) > 40 else x, z - math.copysign(.35, z)) for x, z in S_.pts]
    for a, b in zip(c, c[1:] + c[:1]): bal.run(a, b, sum(ST))
    for s in (1, -1):
        c0, c1, cz = COURT; half = [(0, -Z - OUT), (0, Z + OUT)] + [(s * x, z) for x, z in S_.pts if x > 0]
        D.add(f"rooms {'south' if s > 0 else 'north'}", {"type": "interior", "plan": {"points": [list(p) for p in half]}, "hole": {"points": rect(*sorted((s * c0, s * c1))[:1], -cz, sorted((s * c0, s * c1))[1], cz)}, "height": LR - .1, "at": [[0, 0, 0, 0]]})


def towers():
    """from the terrace up: the corner towers' tops, the figures on them, the flags"""
    places = []
    for s, t in four:
        x0, x1 = sorted((s * TX, s * (X + OUT))); z0, z1 = sorted((t * TZ, t * (Z + OUT))); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        W = Shell(rect(x0 + .5, z0 + .5, x1 - .5, z1 - .5), (11.4, 5.0), 1.0, LR)
        sx, sz = (x1 - x0) / 2 - .5, (z1 - z0) / 2 - .5
        for dx, dz in ((0, sz), (0, -sz), (sx, 0), (-sx, 0)):
            for u in (-4.6, 0, 4.6):
                p = (cx + dx + (u if dz else 0), cz + dz + (u if dx else 0))
                if u == 0 and dx == -s * sx: W.door(p, 0, 1.5, 3.4, ROUND, {"head": False})
                else: W.put(p, 0, 1.9, 2.2, 6.4, ROUND, {"head": "cornice", "sill": True})
                W.put(p, 1, 1.5, 1.2, 2.2, FLAT)
        D.add(f"tower {'south' if s > 0 else 'north'}{'west' if t > 0 else 'east'}", W.part(orders=[{"tier": 0, "kind": "corinthian"}]), "the corner towers over the roof" if s > 0 and t > 0 else None)
        H.box("tower roof", x0 + 1.3, x1 - 1.3, z0 + 1.3, z1 - 1.3, LR + 15.9, .5)
        for a, b in zip(rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1), rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1)[1:] + rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1)[:1]): bal.run(a, b, LR + 16.4)
        places += [(cx + i * (sx - .9), cz + j * (sz - .9), (FACE_PZ if j > 0 else FACE_NZ)) for i in (1, -1) for j in (1, -1)]
        H.add("flagpoles", {"type": "column", "radius": .11, "height": 10, "sides": 8, "taper": .5, "at": [at(cx, LR + 16.3, cz)]})
        for k, c in enumerate(("gold", "red", "black")): H.box(f"flag {c}", cx - 4.3, cx, cz - .03, cz + .03, LR + 23.2 + .85 * k, .85)
    H.add("figure plinths", {"type": "box", "width": 1.7, "length": 1.7, "height": 1.7, "kind": "moulding", "at": [at(x, LR + 16.3, z) for x, z, _ in places]})
    for k, (x, z, f) in enumerate(places): D.add(f"tower figure {k + 1}", statue((x, LR + 18.0, z), kind="woman" if k % 2 else "man", pose=("contrapposto", "stand", "aloft")[k % 3], style="roman", stone="sandstone", scale=2.1, seed=300 + k, face=f))


def portico():
    y, z1, hw = L1, Z + OUT + 9.5, 15.6; COL, ENT = 12.3, 3.4; top = y + COL + ENT
    H.box("portico podium", -hw - .9, hw + .9, Z + OUT, z1, 0, y, walked=True, _about="THE WEST PORTICO: six Corinthian columns at the head of the great stair")
    D.add("portico", {"type": "component", "use": "components/portico", "params": {"count": 6, "spacing": 5.2, "colR": .78, "colH": COL, "entH": ENT, "depth": 9.3, "pitch": 20, "steps": 0, "sideCount": 1, "order": "corinthian"},
                      "build": ["columns", "side columns", "pediment"], "at": [at(0, y, Z + OUT)]})
    w = 26 + 4 * .78 + 1; v = Z + OUT + 9.3 + .5; rise = w / 2 * math.tan(math.radians(20))
    H.lines("gable cornice", [[(-w / 2 - .3, top + .35, v), (w / 2 + .3, top + .35, v)], [(-w / 2 - .3, top + .35, v), (0, top + rise + .3, v), (w / 2 + .3, top + .35, v)]], .9, .7, kind="moulding")
    D.add("inscription", raised("DEM DEUTSCHEN VOLKE", h=1.05, y=r4(top - ENT * .62), z=r4(Z + OUT + 9.3 - .78 * 1.8 + .78 * 1.3 + .02), width=16.5, stroke=.14, depth=.1), "DEM DEUTSCHEN VOLKE, in bronze letters cast from two captured cannon, 1916")
    H.box("portico ceiling", -14.4, 14.4, Z + OUT, Z + OUT + 8, top - .9, .4)
    n = 30; run = .36
    H.add("great stair", {"type": "flight", "width": 2 * hw - 1.4, "run": run, "rise": r4(y / n), "base": 0, "top": y, "ground": 0, "landing": 0, "railing": False, "at": [at(hw - .7, 0, z1 + n * run, Q)]}, "the great stair from the square to the main floor")
    for s in (1, -1):
        a, b = sorted((s * (hw - .7), s * (hw + .9))); H.box("stair cheeks", a, b, z1, z1 + 5.2, 0, y); H.box("stair cheeks", a, b, z1 + 5.2, z1 + n * run + .4, 0, 2.4)
        H.add("stair candelabra", {"type": "column", "radius": .3, "height": 4.2, "sides": 10, "taper": .5, "at": [at(s * (hw + .1), y, z1 + 3.9), at(s * (hw + .1), 2.4, z1 + n * run - .8)]}); H.add("candelabra lamps", {"type": "column", "radius": .42, "height": .8, "sides": 10, "at": [at(s * (hw + .1), y + 4.2, z1 + 3.9), at(s * (hw + .1), 6.6, z1 + n * run - .8)]})
        H.rail("podium railing", [[(s * (hw + .7), y, Z + OUT + .6), (s * (hw + .7), y, z1 - .1)]])


SH = [(s, t) for s, t in four]                                          # the four stairs, in the end ranges
STAIR = dict(w=1.9, gap=.25, depth=1.6, run=.3)
def shaft_rect(s, t):
    """a stair's shaft: along x from the end corridor outward, beside the end entrance's hall"""
    z0, z1 = sorted((t * 9.4, t * (9.4 + 2 * STAIR["w"] + STAIR["gap"]))); x0, x1 = sorted((s * 51.0, s * (51.0 + 2 * STAIR["depth"] + 15 * STAIR["run"]))); return x0, z0, x1, z1


def inside():
    c0, c1, cz = COURT; chx, chz = CH; holes = [shaft_rect(s, t) for s, t in SH]
    courts = [(*sorted((s * c0, s * c1))[:1], -cz, sorted((s * c0, s * c1))[1], cz) for s in (1, -1)]
    i = T - .2; R0 = [(-X + i, -Z + i, X - i, Z - i), (-17 + i, Z - i, 17 - i, Z + OUT - i), (-15 + i, -Z - OUT + i, 15 - i, -Z + i)] + [(*sorted((s * (X - i), s * (X + OUT - i)))[:1], -9 + i, sorted((s * (X - i), s * (X + OUT - i)))[1], 9 - i) for s in (1, -1)]
    for s, t in four:
        a, b = sorted((s * (TX + i), s * (X + OUT - i))); e, f = sorted((t * (Z - i), t * (Z + OUT - i))); R0.append((a, e, b, f)); a, b = sorted((s * (X - i), s * (X + OUT - i))); e, f = sorted((t * (TZ + i), t * (Z - i))); R0.append((a, e, b, f))
    dome = (-RD - 1, -RD - 1, RD + 1, RD + 1); cham = (-chx, -chz, chx, chz)
    big = [(a - .3, b - .3, c + .3, d + .3) for a, b, c, d in courts]
    for k, lv, t, hs in (("ground floor", .04, .3, big), ("main floor", L1, .45, big + holes), ("upper floor", L2, .45, big + holes + [cham])): H.floor(k, R0, lv, t, hs)
    roof_holes = big + holes + [dome]
    H.floor("roof terrace", R0, LR, .5, roof_holes, walked=True, flatRoof=True)
    H.add("roof terrace", {"type": "prism", "plan": {"points": rect(*dome), "well": {"radius": OC, "sides": 48}}, "height": .5, "railing": False, "walked": True, "at": [[0, r4(LR - .5), 0, 0]]})
    # THE COURTS: their walls seen from the court
    for s, (a, b, c, d) in zip((1, -1), courts):
        t = .7; C = Shell(rect(a - t, b - t, c + t, d + t), ST[:1] + (10.2, 8.94 + 1.0), t)
        for x in [a + 3.67 + 7.33 * k for k in range(3)]:
            for z in (b - t, d + t): C.put((x, z), 1, 2.2, 1.3, 6.0, ROUND); C.put((x, z), 2, 1.7, 1.0, 2.4); (C.door if abs(x - (a + c) / 2) < 1 else C.put)((x, z), 0, *((2.0, 3.2, ROUND) if abs(x - (a + c) / 2) < 1 else (1.7, 1.3, 2.3)))
        for z in (-10, -5, 0, 5, 10):
            for x in (a - t, c + t): C.put((x, z), 1, 2.2, 1.3, 6.0, ROUND); C.put((x, z), 2, 1.7, 1.0, 2.4); C.put((x, z), 0, 1.7, 1.3, 2.3)
        D.add(f"court {'south' if s > 0 else 'north'}", C.part(interior=False, courses={"inner": True}), "the two courts either side of the chamber" if s > 0 else None)
        H.box("court paving", a, c, b, d, -.1, .13, walked=True); q = rect(a - .35, b - .35, c + .35, d + .35)
        for u, v in zip(q, q[1:] + q[:1]): bal.run(u, v, LR + .9)
    # THE CHAMBER, two storeys and more, glass to the lobby
    way = lambda x, z, w=1.6, h=2.6, head=FLAT: (x, z, w, h, head); g = .3
    H.wall("chamber wall", (-chx - .2, chz), (chx + .2, chz), L1, LR - .5 - L1, .4, [way(x, chz, 2.0, 2.8) for x in (-12, -6, 0, 6, 12)], _about="THE CHAMBER: under the dome, its west side of glass to the lobby")
    H.wall("chamber wall", (-chx - .2, -chz), (chx + .2, -chz), L1, LR - .5 - L1, .4, [way(x, -chz, 1.8, 2.6) for x in (-13, 13)])
    for s in (1, -1): H.wall("chamber wall", (s * chx, -chz + .2), (s * chx, chz - .2), L1, LR - .5 - L1, .4, [way(s * chx, z, 1.8, 2.6) for z in (-8, 8)])
    H.box("chamber lower walls", -chx - .2, chx + .2, -chz - .2, chz + .2, .04, L1 - .49, _about="under the chamber: plant and archive, shut")
    # corridors round it, the ranges' rooms beyond: at each storey the same lines, the lobby open across the west
    cw = 20.8; ex = 50.6
    for lv, h, k in ((.04, L1 - .49, "ground"), (L1, L2 - .45 - L1, "main"), (L2, LR - .5 - L2, "upper")):
        d = 3.4 if k == "main" else 2.5; w = lambda a, b, ways=(), t=.5: H.wall(f"{k} walls", a, b, lv, h, t, ways)
        lob = 17.0; rooms = [25.1, 31.3, 37.3, 43.3]
        for t in (1, -1):
            for s in (1, -1): w((s * lob, t * cw), (s * (X - 1), t * cw), [way(s * x, t * cw, 1.5, d) for x in (21, 34.3, 47, 60)])
            gap = [way(0, t * cw, 12 if k != "ground" else 3, h - 1.2 if k != "ground" else 3.2, FLAT)]; w((-lob, t * cw), (lob, t * cw), gap)
            for x in (-40.35 - .0, -28.25, -lob, lob, 28.25, 40.35): w((x, t * (cw + .25)), (x, t * (Z - .9 if abs(x) < 50 else Z)), [way(x, t * 40.5, 1.5, d)])
            for s in (1, -1): w((s * ex, t * (cw + .25)), (s * ex, t * (Z - .9)), [way(s * ex, t * 40.5, 1.5, d)])
        for s in (1, -1):
            ways = [way(s * ex, 0, 3.0, 3.3)] + [way(s * ex, t * (9.4 + .95 + (STAIR["w"] + STAIR["gap"]) * j), 1.5, 2.5) for t in (1, -1) for j in (0, 1)]
            w((s * ex, -cw + .25), (s * ex, cw - .25), ways + [way(s * ex, t * 17, 1.4, 2.5) for t in (1, -1)])
            for t in (1, -1):
                w((s * (ex + .25), t * 9.15), (s * (X - .9), t * 9.15), [way(s * 62, t * 9.15, 1.5, d)], .4); w((s * (ex + .25), t * 13.7), (s * (X - .9), t * 13.7), [way(s * 63, t * 13.7, 1.5, d)], .4)
    h0 = L1 - .04
    for s, t in SH:
        x0, z0, x1, z1 = shaft_rect(s, t); w_, g_, d_, r_ = (STAIR[k] for k in ("w", "gap", "depth", "run")); foot = (s * (51.0 + d_), t * (9.4 + w_ / 2))
        H.shaft("stairs", foot, 0 if s > 0 else PI, .04, [15, 15, 15, 15, 15, 15, 13, 13, 13, 13], (LR - .04) / 142, r_, w_, g_, d_, side=s * t, _about="the four staircases, from the square's level to the roof")
        K = Shell(rect(x0 - .3, z0 - .3, x1 + .3, z1 + .3), (3.1,), .3, LR - .02); K.door((x0 - .3 if s > 0 else x1 + .3, (z0 + z1) / 2), 0, 1.6, 2.3)
        D.add(H.name("stair head"), K.part(courses=False)); H.box("stair head roof", x0 - .45, x1 + .45, z0 - .45, z1 + .45, LR + 3.05, .25)
    D.add("lobby columns", {"type": "colonnade", "order": "doric", "count": 2, "spacing": 10, "columnR": .55, "height": L2 - .45 - L1, "at": [at(0, L1, 27), at(0, L1, 36), at(0, L1, -27), at(0, L1, -36)]}, "the lobby's columns")


def chamber():
    """the members' seats in their arcs, the president's bench, the eagle"""
    f = L1; cz = -7.5; seats, backs, desks = [], [], []
    for k in range(7):
        r = 6.0 + 1.75 * k; span = 86 if r < 13 else 62; n = int(2 * math.radians(span) * r / 1.05)
        for i in range(n):
            a = math.radians(-span + 2 * span * (i + .5) / n)
            if min(abs(math.degrees(a) - q) * math.radians(1) * r for q in (-52, -18, 18, 52)) < .75: continue      # (the gangways)
            p = (r * math.sin(a), cz + r * math.cos(a))
            if abs(p[0]) > CH[0] - 1.1 or p[1] > CH[1] - 1.4: continue
            seats.append(at(p[0], f, p[1], a)); backs.append(at((r + .3) * math.sin(a), f, cz + (r + .3) * math.cos(a), a)); desks.append(at((r - .75) * math.sin(a), f, cz + (r - .75) * math.cos(a), a))
    H.add("chamber seats", {"type": "box", "width": .62, "length": .5, "height": .46, "at": seats}, "the members' seats, in the blue made for them"); H.add("chamber backs", {"type": "box", "width": .62, "length": .1, "height": 1.0, "at": backs}); H.add("chamber desks", {"type": "box", "width": 1.0, "length": .32, "height": .74, "at": desks})
    H.box("president's dais", -5.5, 5.5, -14.6, -11.2, f, .45, walked=True); H.box("president's bench", -4.6, 4.6, -12.3, -11.6, f + .45, .85); H.box("speaker's desk", -1.1, 1.1, -10.4, -9.7, f, 1.15)
    wing = [(.75, 6.0), (1.6, 7.0), (2.7, 7.3), (3.7, 6.6), (3.85, 5.0), (3.6, 3.4), (3.3, 3.5), (3.25, 4.3), (3.05, 2.9), (2.75, 2.9), (2.65, 4.0), (2.4, 2.6), (2.1, 2.65), (2.05, 3.8), (1.75, 2.9), (1.55, 2.6), (1.3, 1.9),
            (2.0, 1.3), (2.1, .8), (1.6, 1.0), (.9, 1.5), (1.1, .1), (.6, .35), (.35, 0)]
    head = [(-.75, 6.0), (-.6, 6.9), (-.9, 7.3), (-1.5, 7.2), (-1.1, 7.8), (-.5, 8.4), (.2, 8.5), (.7, 7.8), (.6, 6.9)]
    o = wing + [(-x, y) for x, y in wing[:0:-1]] + head
    H.lines("eagle stays", [[(x, LR - .45, -CH[1] + .5), (x, f + 12.1, -CH[1] + .5)] for x in (-2.7, 2.7)], .05, .05)
    H.add("eagle", {"type": "screen", "outline": [[r3(x), r3(y)] for x, y in o], "t": .25, "at": [at(0, f + 5.2, -CH[1] + .5)]}, "the federal eagle, 8.5 m of aluminium")


def dome():
    P = [(0, 1.0), (4, .992), (8, .945), (12, .855), (16, .715), (19, .565), (21.5, .385), (HD, .2)]
    def rad(h):
        k = next(i for i in range(len(P) - 1) if h <= P[i + 1][0] + 1e-6); (a, p), (b, q) = P[k], P[k + 1]; return RD * (p + (q - p) * (h - a) / (b - a))
    hs = [HD * (k / 17) ** .92 for k in range(18)]
    pt = lambda r, h, k, n=24: [r3(r * math.sin(2 * PI * k / n)), r3(LR + h), r3(r * math.cos(2 * PI * k / n))]
    H.lines("dome ribs", [[pt(rad(h) - .12, h, k + .5) for h in hs] for k in range(24)], .28, .5, kind="iron", _about="THE DOME: 24 steel ribs, 17 rings, glass laid like scales, open at the crown")
    H.lines("dome rings", [[pt(rad(h) - .05, h, k + .5) for k in range(25)] for h in hs[2:]] + [[pt(rad(hs[j]) - .05, hs[j], k + .5) for k in range(0, 24)] for j in (0, 1)], .22, .2, kind="iron")
    V, F = [], []
    for j in range(17):
        for k in range(24):
            if j < 2 and k == 23: continue                                                  # (the doorway)
            a, b = rad(hs[j]) + .16, rad(hs[j + 1]) - .0; o = len(V) // 3
            V += pt(a, hs[j], k + .5) + pt(a, hs[j], k + 1.5) + pt(b, hs[j + 1], k + 1.5) + pt(b, hs[j + 1], k + .5); F += [o, o + 1, o + 2, o, o + 2, o + 3]
    D.add("dome glass", {"type": "mesh", "verts": V, "faces": F, "kind": "glass"})
    d0, d1 = pt(rad(0), 0, -.5), pt(rad(0), 0, .5); h_ = hs[2]
    H.lines("dome door frame", [[d0, [d0[0], LR + h_, d0[2]], [d1[0], LR + h_, d1[2]], d1], [[0, LR, d0[2]], [0, LR + h_, d0[2]]]], .2, .2, kind="iron")
    # the two ramps, one up and one down, and the platform they meet
    top = 40.74; tn = 2.73; r0, r1 = 17.5, 9.35; L = 230
    for k, a in (("up", 30), ("down", 210)):
        at_ = lambda t: (r0 + (r1 - r0) * t, LR + (top - LR) * t, a + 360 * tn * t)
        line = lambda dr, dy, t0, t1, n=120: [[r3((at_(t)[0] + dr) * math.sin(math.radians(at_(t)[2]))), r4(at_(t)[1] + dy), r3((at_(t)[0] + dr) * math.cos(math.radians(at_(t)[2])))] for t in [t0 + (t1 - t0) * i / n for i in range(n + 1)]]
        D.add(f"ramp {k}", {"type": "sweep", "path": line(0, 0, 0, 1), "sharp": True, "step": 2.5, "profile": [[-.95, -.24], [.95, -.24], [.95, 0], [-.95, 0]], "walked": True}, "the two ramps, 230 m each, wound opposite one another up the dome" if k == "up" else None)
        for side, t0, t1 in ((.9, .012, 1), (-.9, .012, .965)):
            D.add(H.name(f"ramp {k} parapet"), {"type": "sweep", "path": line(side, 0, t0, t1), "sharp": True, "step": 2.5, "profile": [[-.03, -.02], [.03, -.02], [.03, 1.0], [-.03, 1.0]], "kind": "railing"})
        H.rail(f"ramp {k} end", [[line(d, 0, 1, 1, 1)[0] for d in (-.85, .9)]])   # (one leaves it sideways, onto the platform)
        # (hung from the ribs)
        H.lines("ramp hangers", [[line(.9, -.12, t, t, 1)[0], pt(rad(at_(t)[1] - LR) - .2, at_(t)[1] - LR - .1, at_(t)[2] / 15)] for t in [(i + .5) / 40 for i in range(40)]], .12, .2, kind="iron")
    D.add("platform", {"type": "prism", "plan": {"sides": 48, "radius": 8.45}, "height": .35, "walked": True, "railing": False, "at": [at(0, top - .35, 0)]}, "the platform at 40.7 m")
    gaps = [(a + 360 * tn) % 360 for a in (30, 210)]; ring, cur = [], []
    for i in range(97):
        q = i * 3.75; p = [r3(8.3 * math.sin(math.radians(q))), top, r3(8.3 * math.cos(math.radians(q)))]
        if any(-26 < (q - g + 180) % 360 - 180 < 3 for g in gaps):
            if len(cur) > 1: ring.append(cur)
            cur = []
        else: cur.append(p)
    ring.append(cur); H.rail("platform railing", ring, every=.3)
    H.add("platform bench", {"type": "enclosure", "plan": {"sides": 32, "radius": 3.2}, "thickness": .6, "height": .45, "glass": False, "interior": False, "openings": [], "at": [at(0, top, 0)]})
    # the cone of mirrors, from the chamber's ceiling to the platform's underside
    n = 30; rows = [(20.2, 1.25)] + [(20.2 + (top - .35 - 20.2) * t, 1.25 + 6.6 * t ** 1.6) for t in [i / 12 for i in range(1, 13)]]; V, F = [], []
    for y, r in rows: V += [c for k in range(n) for c in (r3(r * math.sin(2 * PI * k / n)), r4(y), r3(r * math.cos(2 * PI * k / n)))]
    for j in range(len(rows) - 1):
        for k in range(n): a, b = j * n + k, j * n + (k + 1) % n; F += [a, b, b + n, a, b + n, a + n]
    F += [c for k in range(1, n - 1) for c in (0, k + 1, k)] + [c for k in range(1, n - 1) for c in (len(V) // 3 - n, len(V) // 3 - n + k, len(V) // 3 - n + k + 1)]
    D.add("mirror cone", {"type": "mesh", "verts": V, "faces": F, "kind": "moulding"}, "the light funnel: 360 mirrors throwing daylight into the chamber")
    H.rail("well railing", [[(r3((OC + .25) * math.sin(k * PI / 24)), LR, r3((OC + .25) * math.cos(k * PI / 24))) for k in range(49)]], every=.3)
    well = lambda r: [(r3(r * math.sin(k * PI / 24)), r3(r * math.cos(k * PI / 24))) for k in range(48)]
    a, b = well(OC + .1), well(1.9); V = [c for p in a + b for c in (p[0], LR - .3, p[1])]; F = [c for k in range(48) for c in (k, (k + 1) % 48, 48 + (k + 1) % 48, k, 48 + (k + 1) % 48, 48 + k)]
    D.add("chamber skylight", {"type": "mesh", "verts": V, "faces": F, "kind": "glass"}, "the glass over the chamber, seen from the dome's floor")
    H.lines("skylight beams", [[(a[k][0], LR - .42, a[k][1]), (b[k][0], LR - .42, b[k][1])] for k in range(0, 48, 4)], .12, .22, kind="iron"); H.lines("skylight ring", [[(x, LR - .42, z) for x, z in well(r)] + [(well(r)[0][0], LR - .42, well(r)[0][1])] for r in (1.9, 6)], .12, .2, kind="iron")
    H.lines("cone stays", [[(a[k][0], LR - .42, a[k][1]), (1.2 * math.sin(k * PI / 24), 20.4, 1.2 * math.cos(k * PI / 24))] for k in range(0, 48, 12)], .1, .1, kind="iron")


def square():
    H.box("forecourt", -40, 40, Z + OUT + 20, Z + OUT + 44, -.1, .13, walked=True, _about="the forecourt on the Platz der Republik")
    for s in (1, -1): H.box("forecourt lawn", *sorted((s * 17.5, s * 66)), Z + OUT + 3.5, Z + OUT + 19, -.1, .14, walked=True)


ABOUT = ("THE REICHSTAG, Berlin (Paul Wallot, 1884-94; the glass dome Norman Foster's, 1999), seat of the German Bundestag: a great block 137 m long with a tower at each corner, a rusticated ground storey under a giant Corinthian "
         "order, on the west the stair and the portico of six columns under DEM DEUTSCHEN VOLKE; over the chamber the dome of glass and steel, open at its crown, the cone of mirrors in its middle and two ramps winding up round it to the platform at 40.7 m. "
         "One goes in by the portico to the lobby and the chamber with the eagle and the blue seats, or by four staircases to the roof terrace, into the dome and up one ramp and down the other. Measures and what is estimated: code/tools/archgen/reichstag.py")
SAND = ["#cbbd9c", "#bbab88", "#9a8c6e", "#ddd1b4"]
STEEL = {"color": "#d5d9da", "accent": "#b9bfc2", "pat": "plain"}
RULES = [
    {"parts": ["dome glass", "chamber skylight"], "color": "#a9c4cc", "accent": "#93b2bc", "pat": "plain", "_about": "clear glass"}, {"parts": ["kind:glass"], "color": "#465562", "accent": "#35424e", "pat": "plain"},
    {"parts": ["mirror cone"], "color": "#cfd9dc", "accent": "#9fb0b8", "pat": "tiles", "_about": "the mirrors"},
    {"parts": ["dome ribs", "dome rings", "dome door frame", "ramp hangers", "platform railing", "platform railing rails", "well railing", "well railing rails", "skylight beams", "skylight ring", "cone stays", "eagle stays"], **STEEL},
    {"parts": ["ramp up parapet", "ramp down parapet", "ramp up end", "ramp down end", "ramp up end rails", "ramp down end rails"], "color": "#c5cdd0", "accent": "#aab4b8", "pat": "plain"}, {"parts": ["ramp up", "ramp down", "platform", "platform bench"], "color": "#d9d5c9", "accent": "#c6c1b3", "pat": "plain"},
    {"parts": ["eagle"], "color": "#b9bec2", "accent": "#a3a9ae", "pat": "plain"}, {"parts": ["chamber seats", "chamber backs"], "color": "#4a57a0", "accent": "#3d488a", "pat": "plain", "_about": "the chamber's own blue"},
    {"parts": ["chamber desks", "president's bench", "speaker's desk", "president's dais"], "color": "#6f7377", "accent": "#5d6165", "pat": "plain"}, {"parts": ["chamber wall"], "color": "#c9ccca", "accent": "#b4b8b6", "pat": "plain"},
    {"parts": ["inscription", "stair candelabra", "podium railing", "podium railing rails"], "color": "#4e4630", "accent": "#3b3524", "pat": "plain"}, {"parts": ["candelabra lamps"], "color": "#f0ead8", "accent": "#ddd5bd", "pat": "plain"},
    {"parts": ["flag black"], "color": "#1d1b1b", "accent": "#141313", "pat": "plain"}, {"parts": ["flag red"], "color": "#c1272d", "accent": "#a11f25", "pat": "plain"}, {"parts": ["flag gold"], "color": "#e3b130", "accent": "#c99a22", "pat": "plain"}, {"parts": ["flagpoles"], "color": "#e7e7e3", "accent": "#cfcfca", "pat": "plain"},
    {"parts": ["forecourt lawn"], "pattern": "materials/grass", "palette": "lawn", "scale": 2}, {"parts": ["forecourt", "court paving"], "pattern": "floors/flagstones", "palette": "granite", "scale": 1.3},
    {"parts": ["roof terrace", "tower roof", "stair head roof"], "side": "out", "surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone-grey", "scale": 1.6}, {"parts": ["roof terrace"], "surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone-grey", "scale": 1.6},
    {"parts": ["great stair", "portico podium"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite"}, {"parts": ["stairs"], "surface": "floor", "pattern": "stone/marble", "palette": "marble-grey"},
    {"within": [-17.2, -15.8, 17.2, 15.8], "surface": "floor", "side": "in", "above": L1 - .1, "below": L1 + 1, "pattern": "fabrics/plain", "palette": ["#6d7480", "#636a76", "#565c67", "#7b828e"]},
    {"surface": "floor", "side": "in", "pattern": "floors/checker", "palette": "marble-grey"}, {"parts": ["lobby columns"], "pattern": "stone/ashlar fine", "palette": "limestone"},
    {"surface": "wall", "side": "in", "above": L1, "below": L1 + 2.0, "pattern": "stone/ashlar", "palette": "limestone", "_about": "Wallot's stone, laid bare again in 1995 over the new plaster"}, {"surface": "wall", "side": "in", "pattern": "stone/plaster", "palette": "plaster-white"}, {"surface": "ceiling", "side": "in", "pattern": "stone/plaster", "palette": "plaster-white"},
    {"parts": ["portico"], "surface": "roof", "pattern": "roofs/sheet metal", "palette": "copper"}, {"parts": ["body", "portico podium", "stair cheeks", "court south", "court north"], "surface": "wall", "side": "out", "below": L1, "pattern": "stone/rusticated", "palette": SAND, "_about": "the rusticated ground storey"},
    {"pattern": "stone/ashlar", "palette": SAND, "_about": "Silesian and Saxon sandstone, weathered and mended"},
]
DOORS = [
    {"_about": "the three doors of the portico", "part": "body", "near": [[x, Z + OUT] for x in (-5.2, 0, 5.2)], "above": 4, "style": "modern", "leafH": 3.2, "color": "#5b6468", "accent": "#a6b2b6"},
    {"_about": "the doors on the other three fronts", "part": "body", "near": [[0, -Z - OUT], [X + OUT, 0], [-X - OUT, 0]], "below": 2, "style": "classical", "leafH": 3.0},
]

if __name__ == "__main__":
    square(); body(); inside(); portico(); towers(); dome(); chamber()
    for k, v in bal.parts().items(): D.add(k, v)
    S.write(ABOUT, RULES, {"color": SAND[0], "accent": SAND[1], "pat": "ashlar"}, "The Reichstag: weathered sandstone, glass and pale steel (code/tools/archgen/reichstag.py).", site={"glazed": True}, era="1894-today", region="Germany")
    write_json("assets/doors/reichstag.json", {"name": "Reichstag: doors", "building": "reichstag", "_about": "the Reichstag's outer doors: glass and steel in the portico, oak on the other fronts", "doors": DOORS}, indent=2)
    index_add(("Doors", "doors/reichstag"))
