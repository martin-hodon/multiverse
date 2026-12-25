# SAINT SOPHIA'S CATHEDRAL, KYIV: the church of Yaroslav the Wise (1010s-1030s) inside its Ukrainian Baroque of the 17th-18th centuries, as it stands today (2020s).
#
# MEASURED DRAWINGS (Annals of the UVAN III-IV, 1954, "The Cathedral of St Sophia in Kiev"): the plans of both floors and the section A-A of the Ukrainian Academy of
#   Architecture; the plans, the east front and the long section by D. Ivanov (19th c.). Scaled to the published sizes: 54.6 x 41.7 m with the galleries, the core 29.3 m
#   wide, the square under the dome 7.7 m, the dome's zenith 28.6-29 m over the old floor (uk/ru Wikipedia; Komech in the History of Russian Art I).
#   The two sections disagree about the pear domes (the crosses 42 or 48 m up): the mean is built.
# SURVEYED: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0 (tools/archgen/osm/st-sophia-kyiv.json): the turn of 35.4 degrees, the bell tower, the monastery's
#   buildings and wall. Its outline of the cathedral is 57.9 m wide, plaster, pilasters and all: the published width is used.
# FROM PHOTOGRAPHS LOOKED AT (Wikimedia Commons), none traced: colours, the domes' waists and lanterns, buttresses, the Zaborovsky gate, the bell tower's stucco.
# FROM MEMORY: the windows' frames, the gables, the iconostasis' carving. INVENTED: who stands on which pier, every figure's drawing, the vaults over the
#   side galleries' lesser bays. The plan is made symmetric (the real north and south differ by up to half a metre).
# FRAME: +x the altar (north-east by the compass), +z the right-hand (south) side; the origin under the main dome, y 0 the yard.
#     python3 tools/archgen/st_sophia_kyiv.py
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROOT, FLAT, ROUND, Q, Doc, r4, wall_at, tiles, split, plant, write_json, index_add
from meshkit import Mesh, Solid
from osmplan import Site, ATTRIBUTION
import st_sophia_kyiv_paint as paint, st_sophia_kyiv_baroque as bq

D = Doc(); A = D.add
PI, S2 = math.pi, (-1, 1)
ROLE = {}
rnd = lambda P: [[r4(c) for c in p] for p in P]


def part(role, name, d, about=None):
    A(name, d, about); ROLE.setdefault(role, []).append(name); return name


def box(role, name, w, l, h, at, about=None, **kw):
    return part(role, name, {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": rnd(p if len(p) > 3 else [*p, 0] for p in at), **kw}, about)


def slab(role, name, rects, y0, y1, about=None, **kw):
    ROLE.setdefault(role, []).extend(D.slabs(name, rects, y0, h=r4(y1 - y0), about=about, **kw))


# ================================================================ THE GRID (metres from the dome's axis) AND THE LEVELS
T = 1.2                                                # walls and the cores of the piers; a pilaster stands .72 out of every core
E, P1, P2, P3, W1, W2, W3 = 9.2, 4.45, -4.45, -9.3, -14.2, -18.7, -26.2
ZA, ZB, ZC, ZD, ZE = 4.45, 9.3, 14.1, 19.0, 26.7
FL, GF = .15, 7.8                                      # the floor; the galleries' floor (7.77 m measured)
YT = GF - .04                                          # where the ground storey's masonry ends (the floor's slab lies over it)
CA, CB, CS, CO = 17.5, 15.9, 13.55, 13.9               # the heads of the walls: the cross, the corner cells, the side galleries, the outer walls
SG, SU = 4.3, 11.6                                     # the arches spring: below, over the galleries
R0 = 3.85                                              # the dome's inner radius
TZN, TZS = -15.85, 22.85                               # the stair towers' axes
TX = (W2 + W3) / 2
TN = TZN - 3.75                                        # the north tower's north wall
bay = lambda a, b, pa=1.32, pb=1.32: ((a + pa + b - pb) / 2, b - a - pa - pb)          # the opening between two piers: (its middle, its width)

# ================================================================ WALLS: every line of piers a wall from node to node, arches cut in it; equal ones one part
WALLS, IMPOST, FRAMES, JAMB, FACE, FRIEZE, DOORS, AIR = {}, [], {}, [], [], [], [], []


def seg(role, ax, c, a, b, tiers, y0=0.0, t=T, out=None, fres=True, glass=False):
    """a wall on the line `ax` = the axis it runs along, at c, from a to b. tiers [(its top, [openings])]; an opening (middle, width, sill, springing, {head, glass, surround, door})
    in the building's own heights. `out` the way its face looks (an outer wall)"""
    yaw = out if out is not None else (0 if ax == "x" else -Q)
    sg = {0: 1, 2: -1, 1: -1, -1: 1}[round(yaw / Q)]
    mid, y, T_ = (a + b) / 2, y0, []
    for top, ops in tiers:
        L = []
        for m, w, sill, spr, *k in ops:
            k = dict(k[0]) if k else {}
            head = k.pop("head", ROUND); d = k.pop("door", None); plain = k.pop("plain", False)
            L.append({"at": r4((m - mid) * sg), "width": r4(w), "sill": r4(max(0, sill - y)), "springing": r4(spr - y), "head": head, "glass": k.pop("glass", glass), **{q: v for q, v in k.items() if q != "frame"}})
            if d: DOORS.append((d, ([m, max(sill, FL), c, yaw] if ax == "x" else [c, max(sill, FL), m, yaw]), w, spr - max(sill, FL) + (w * .5 if head is ROUND else 0)))
            fr = k.pop("frame", 0)
            if fr: FRAMES.setdefault((r4(w), r4(spr - sill), fr, head is ROUND, bool(d)), []).append([m, sill, c + T / 2 * math.cos(yaw), yaw] if ax == "x" else [c + T / 2 * math.sin(yaw), sill, m, yaw])
            if fres and not plain and head is ROUND and w > 1.6 and spr > sill + 2.6:
                for s in S2:
                    u = m + s * w / 2; JAMB.append((ax, c, u, GF if y > 5 else FL, spr))
                    IMPOST.append([u + s * .04, spr - .1, c, 0] if ax == "x" else [c, spr - .1, u + s * .04, Q])
        FACE.append((role, ax, c, a, b, y, top, [(o[0] - o[1] / 2, o[0] + o[1] / 2, o[3] + (o[1] / 2 if not (len(o) > 4 and o[4].get("head") is FLAT) else 0)) for o in ops], out))
        T_.append({"h": r4(top - y), "openings": L}); y = top
    key = json.dumps([role, r4(b - a), t, T_])
    X, Z = (mid, c) if ax == "x" else (c, mid)
    WALLS.setdefault(key, []).append(wall_at(X, y0, Z, yaw, t))


def walls_out():
    n = {}
    for key, at in WALLS.items():
        role, L, t, T_ = json.loads(key); n[role] = n.get(role, 0) + 1
        part(role, f"{role} {n[role]}", {"type": "wall", "width": L, "height": r4(sum(q["h"] for q in T_)), "thickness": t, "tiers": T_, "glass": False, "at": at},
             ABOUT.get(role) if n[role] == 1 else None)


ABOUT = {"core wall": "THE CHURCH OF YAROSLAV: its piers and arches, drawn as walls on the lines of the plan with the arches of two storeys cut in them, so every pier is the cross of its four pilasters",
         "gallery wall": "the inner and outer galleries round the church, arcades once open to the yard, walled and raised in the 17th century",
         "outer wall": "the outer walls of the 17th-18th centuries, white, two storeys of windows in baroque surrounds"}
g = lambda a, b, **k: (*bay(a, b), 0, SG, k)                            # an arch of the ground storey ...
u = lambda a, b, pa=1.32, pb=1.32, spr=SU, **k: (*bay(a, b, pa, pb), GF, spr, k)          # ... and of the gallery
two = lambda top, a, b, **k: [(YT, [g(a, b)]), (top, [u(a, b, **k)])]
TRI = lambda c: [(YT, [(c, 1.66, 0, 4.6, {"plain": 1}), *[(c + s * 2.43, 1.4, 0, 4.0, {"plain": 1}) for s in S2]]), (CA, [(c, 1.66, GF, 11.5, {"plain": 1}), *[(c + s * 2.43, 1.4, GF, 10.3, {"plain": 1}) for s in S2]])]
SUR, SUR2 = 1, 2                                       # (a window's frame: a curling pediment, a pointed one -- st_sophia_kyiv_baroque.frame)
win = lambda m, w, sill, spr, sur=SUR, **k: (m, w, sill, spr, {"glass": True, **({"frame": sur} if sur else {}), **k})
dr = lambda m, w, h, style, sill=0, **k: (m, w, sill, (sill or FL) + h, {"head": FLAT, "door": style, **k})
HALL = lambda y: (0, 6.26, 0, 12.9)                                     # the four great arches

for s in S2:
    z = lambda a, b: tuple(sorted((s * a, s * b)))
    C, G, O = "core wall", "gallery wall", "outer wall"
    # ---- lines along the church (their z the same)
    seg(C, "x", s * ZA, P1, E, [(YT, [g(P1, E)]), (CA, [(*bay(P1, E), 8.2, 11.2, {"plain": 1})])])
    seg(C, "x", s * ZA, P2, P1, [(CA, [HALL(0)])])
    seg(C, "x", s * ZA, P3, P2, two(CA, P3, P2)); seg(C, "x", s * ZA, W1, P3, two(CA, W1, P3)); seg(C, "x", s * ZA, W2, W1, two(CA, W2, W1))
    seg(C, "x", s * ZB, P1, E, two(CB, P1, E)); seg(C, "x", s * ZB, P2, P1, TRI(0))
    seg(C, "x", s * ZB, P3, P2, two(CB, P3, P2, pa=.5, spr=11.1)); seg(C, "x", s * ZB, W1, P3, two(CB, W1, P3, pb=.5, spr=11.1)); seg(C, "x", s * ZB, W2, W1, two(CB, W2, W1))
    m = lambda a, b: (a + b) / 2
    seg(C, "x", s * ZC, P1, E, [(YT, [(m(P1, E), 1.4, 0, 2.8)]), (CB, [(m(P1, E), 1.4, GF, 10.2)])])
    seg(C, "x", s * ZC, P2, P1, [(YT, [(q, 1.5, 0, 3.6, {"plain": 1}) for q in (-2.4, 0, 2.4)]), (CB, [(0, 1.5, GF + 1.0, 11.0)])])
    seg(C, "x", s * ZC, P3, P2, [(YT, [(m(P3, P2), 1.2, 1.6, 3.6)]), (CB, [(m(P3, P2), 1.5, GF, 10.4)])]); seg(C, "x", s * ZC, W1, P3, [(YT, [(m(W1, P3), 1.2, 1.6, 3.6)]), (CB, [])])
    seg(C, "x", s * ZC, W2, W1, two(CB, W2, W1))
    seg(G, "x", s * ZD, P1, E, [(YT, [dr(m(P1, E), 1.2, 2.3, "inner")]), (CS, [(m(P1, E), 1.9, GF, 10.4)])])
    seg(G, "x", s * ZD, P2, P1, [(YT, [(q, 1.3, 1.4, 3.4) for q in (-2.4, 0, 2.4)]), (CS, [(q, 1.3, GF + .9, 10.6) for q in (-2.0, 2.0)])])
    seg(G, "x", s * ZD, P3, P2, two(CS, P3, P2, spr=10.9)); seg(G, "x", s * ZD, W1, P3, [(YT, [g(W1, P3)]), (CS, [dr(m(W1, P3), 1.3, 2.3, "inner", GF)])])
    seg(G, "x", s * ZD, W2, W1, two(CS, W2, W1, spr=10.9))
    face = 0 if s > 0 else PI
    seg(O, "x", s * ZE, P1, E, [(YT, [win(m(P1, E), 1.3, 1.9, 4.0)]), (CO, [win(m(P1, E), 1.3, 9.2, 11.3)])], out=face)
    seg(O, "x", s * ZE, P2, P1, [(YT, [dr(0, 1.8, 3.0, "side", frame=1)] + [win(q, 1.2, 1.9, 4.0) for q in (-2.9, 2.9)]), (CO, [win(q, 1.3, 9.2, 11.3) for q in (-2.72, 0, 2.72)])], out=face)
    for a, b in ((P3, P2), (W1, P3), (W2, W1)): seg(O, "x", s * ZE, a, b, [(YT, [win(m(a, b), 1.3, 1.9, 4.0)]), (CO, [win(m(a, b), 1.3, 9.2, 11.3)])], out=face)
    seg(O, "x", s * ZE, W3, W2, [(YT, [win(TX + q, 1.1, 1.9, 4.0) for q in ((-1.6, 1.6) if s < 0 else (0,))]), (CO, [win(TX + q, 1.1, 9.2, 11.3) for q in ((-1.6, 1.6) if s < 0 else (0,))])], out=face)
    # ---- lines across it (their x the same)
    cz = lambda a, b: s * (a + b) / 2
    seg(C, "z", E, *z(ZA, ZB), [(CB, [(cz(ZA, ZB), 3.3, 0, 8.6, {"plain": 1})])], out=Q)
    seg(C, "z", E, *z(ZB, ZC), [(YT, [(cz(ZB, ZC), 2.9, 0, 4.6, {"plain": 1})]), (CB, [(cz(ZB, ZC), 2.9, GF, 10.0, {"plain": 1})])], out=Q)
    seg(O, "z", E, *z(ZC, ZD), [(YT, [(cz(ZC, ZD), 2.6, 0, 3.4, {"plain": 1})]), (CO, [win(cz(ZC, ZD), 1.2, 9.2, 11.3)])], out=Q)
    seg(O, "z", E, *z(ZD, ZE), [(YT, [(cz(ZD, ZE), 2.8, 0, 3.4, {"plain": 1})]), (CO, [win(cz(ZD, ZE), 1.3, 9.2, 11.3, SUR2)])], out=Q)
    seg(C, "z", P1, *z(ZA, ZB), [(CA, [(*bay(*z(ZA, ZB)), 0, 10.6)])]); seg(C, "z", P1, *z(ZB, ZC), two(CB, *z(ZB, ZC)))
    seg(G, "z", P1, *z(ZC, ZD), two(CS, *z(ZC, ZD), spr=10.9)); seg(G, "z", P1, *z(ZD, ZE), [(YT, [(cz(ZD, ZE), 3.6, 0, 4.0)]), (CS, [(cz(ZD, ZE), 4.0, GF, 10.4)])])
    seg(C, "z", P2, *z(ZA, ZB), two(CA, *z(ZA, ZB))); seg(C, "z", P2, *z(ZB, ZC), two(CB, *z(ZB, ZC)))
    seg(G, "z", P2, *z(ZC, ZD), two(CS, *z(ZC, ZD), spr=10.9)); seg(G, "z", P2, *z(ZD, ZE), [(YT, [dr(cz(ZD, ZE), 1.4, 2.4, "inner")]), (CS, [(cz(ZD, ZE), 4.0, GF, 10.4)])])
    pr = lambda a, b, lone: (dict(pa=.5) if (s > 0) == (lone == a) else dict(pb=.5))
    seg(C, "z", P3, *z(ZA, ZB), two(CB, *z(ZA, ZB), spr=11.1, **pr(ZA, ZB, ZB))); seg(C, "z", P3, *z(ZB, ZC), two(CB, *z(ZB, ZC), spr=11.1, **pr(ZB, ZC, ZB)))
    seg(C, "z", W1, *z(ZA, ZB), [(YT, [(cz(ZA, ZB), 1.4, 0, 2.9)]), (CB, [u(*z(ZA, ZB))])]); seg(C, "z", W1, *z(ZB, ZC), [(YT, [(cz(ZB, ZC), 1.2, 1.6, 3.6)]), (CB, [])])
    for x in (P3, W1): seg(G, "z", x, *z(ZC, ZD), two(CS, *z(ZC, ZD), spr=10.9)); seg(G, "z", x, *z(ZD, ZE), [(YT, [(cz(ZD, ZE), 4.0, 0, 4.0)]), (CS, [(cz(ZD, ZE), 4.0, GF, 10.4)])])
    for a, b in ((ZA, ZB), (ZB, ZC)): seg(O, "z", W2, *z(a, b), [(YT, [win(cz(a, b), 1.2, 1.6, 3.8, None)]), (CB, [win(cz(a, b), 1.3, 10.0, 12.0)])], out=-Q)
seg("core wall", "z", E, -ZA, ZA, [(CA, [(0, 2 * 3.6, 0, 11.4, {"plain": 1})])], out=Q)
for x in (P1, P2, P3): seg("core wall", "z", x, -ZA, ZA, [(CA, [HALL(0)])])
seg("core wall", "z", W1, -ZA, ZA, [(YT, [(0, 5.2, 0, 3.9, {"plain": 1})]), (CA, [(0, 6.26, GF, 12.9)])])
seg("outer wall", "z", W2, -ZA, ZA, [(YT, [dr(0, 2.0, 3.2, "west", frame=1)] + [(q, 1.1, 1.6, 3.8, {"glass": True}) for q in (-2.6, 2.6)]), (CA, [win(0, 2.6, 10.0, 11.8, SUR2)] + [win(q, 1.0, 10.0, 11.8) for q in (-3.0, 3.0)])], out=-Q)

# ================================================================ THE WEST SIDE: the towers with their stairs, the porch between them, the baptistery
TW = 3.15                                              # half the towers' inside
seg("gallery wall", "z", W2, -ZD, -ZC, [(YT, [dr(TZN, 1.3, 2.4, "inner")]), (CO, [dr(TZN, 1.3, 2.4, "inner", GF)])])
seg("gallery wall", "z", W2, -ZE, -ZD, [(YT, [dr(-23.1, 1.3, 2.3, "inner")]), (CO, [dr(-23.1, 1.3, 2.3, "inner", GF)])])
seg("gallery wall", "z", W2, ZC, ZD, [(YT, [dr(16.55, 1.3, 2.4, "inner")]), (CO, [dr(16.55, 1.3, 2.4, "inner", GF)])])
seg("gallery wall", "z", W2, ZD, ZE, [(YT, [dr(TZS, 1.3, 2.4, "inner")]), (CO, [dr(TZS, 1.3, 2.4, "inner", GF)])])
seg("tower wall", "x", TN, W3, W2, [(CO, [])]); seg("tower wall", "x", TZN + 3.75, W3, W2, [(CO, [])], out=0)
seg("tower wall", "x", ZD, W3, W2, [(CO, [])]); seg("tower wall", "x", ZC, W3, W2, [(YT, [dr(TX, 1.2, 2.3, "inner")]), (CO, [])], out=PI)
seg("outer wall", "z", W3, TN, TZN + 3.75, [(YT, [win(TZN, 1.1, 4.4, 6.0)]), (CO, [win(TZN, 1.1, 9.4, 11.3)])], out=-Q)
seg("outer wall", "z", W3, -ZE, TN, [(YT, [win(q, 1.1, 1.9, 4.0) for q in (-24.9, -21.6)]), (CO, [win(q, 1.1, 9.2, 11.3) for q in (-24.9, -21.6)])], out=-Q)
seg("outer wall", "z", W3, ZC, ZD, [(YT, [win(16.55, 1.1, 1.9, 4.0)]), (CO, [win(16.55, 1.1, 9.2, 11.3)])], out=-Q)
seg("outer wall", "z", W3, ZD, ZE, [(YT, [win(TZS, 1.1, 4.4, 6.0)]), (CO, [win(TZS, 1.1, 9.4, 11.3)])], out=-Q)
PZ0, PH = TZN + 3.75, 6.6                               # the porch, one storey, between the north tower and the baptistery
seg("outer wall", "z", W3, PZ0, ZC, [(PH, [dr(0, 2.2, 3.3, "west", frame=1)] + [win(q, 1.3, 1.5, 3.7) for q in (-9.6, -6.6, -3.7, 3.7, 6.6, 9.6, 12.2)])], out=-Q)
for nm, cz_ in (("north", TZN), ("south", TZS)):
    part("tower wall", f"{nm} tower corners", {"type": "prism", "plan": {"points": [[0, 0], [1.86, 0], [0, 1.86]]}, "height": r4(CO - .3), "flatRoof": True,
         "at": rnd([[TX - 3.16, 0, cz_ - 3.16, 0], [TX + 3.16, 0, cz_ - 3.16, -Q], [TX + 3.16, 0, cz_ + 3.16, PI], [TX - 3.16, 0, cz_ + 3.16, Q]])}, "the corners filled in, so the shaft round the stair is nearly round" if cz_ < 0 else None)
    part("stair", f"{nm} tower stair", {"type": "spiral-stair", "radius": 3.05, "newel": .85, "turn": 7.5, "top": r4(GF - FL), "rise": r4((GF - FL) / 40), "soffit": .3, "landing": r4(math.radians(60) * 1.95), "postAbove": 3.4,
         "at": rnd([[TX, FL, cz_, math.radians(105)]])}, "THE STAIR TO THE GALLERIES: forty steps round a thick newel, almost one turn, its walls and newel painted with hunts and games" if cz_ < 0 else None)
    a = math.radians(106); box("stone", f"{nm} landing guard", .12, 2.2, 1.0, [[TX + 1.95 * math.sin(a), GF, cz_ + 1.95 * math.cos(a), a]], "a guard at the landing's end, over the stair's foot" if cz_ < 0 else None)

box("fresco", "tower ceilings", 6.3, 6.3, r4(CO - CS), [[TX, CS, z_] for z_ in (TZN, TZS)], inside=True)

# ================================================================ THE FLOORS, with the patches where the old mosaic floor shows
PITS = [(-2.0, -1.0, 1.0, 1.0), (-8.0, -3.0, -6.0, -1.6), (-.9, 6.0, .9, 7.8), (6.2, -1.1, 7.8, 1.1)]
BODY = [(W2, -ZE, E, ZE), (W3, -ZE, W2, ZE)]
slab("iron", "ground floor", split([q for r in BODY for q in tiles(*r, PITS)], 12), 0, FL, "THE FLOOR of cast-iron plates laid over the old one", walked=True)
for k, (a, b, c, d) in enumerate(PITS):
    box("old floor", f"old floor {k + 1}", c - a, d - b, .04, [[(a + c) / 2, 0, (b + d) / 2]], "THE FLOOR OF THE 11TH CENTURY: mosaic, seen through glass let into the iron plates" if k == 0 else None)
    M = Mesh()
    for x0, x1, z0, z1 in ((a - .07, c + .07, b - .07, b), (a - .07, c + .07, d, d + .07), (a - .07, a, b, d), (c, c + .07, b, d)): M.box((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, .02, FL + .012)
    part("brass", f"floor frame {k + 1}", M.part(at=[[0, 0, 0, 0]]))
    if k != 1: part("old floor", f"old floor under glass {k + 1}", {"type": "box", "width": r4(c - a), "length": r4(d - b), "height": r4(FL - .04), "walked": True, "at": rnd([[(a + c) / 2, .04, (b + d) / 2, 0]])}, "the glass and the mosaic under it, one sheet; the second patch lies open" if k == 0 else None)
open_ = [(W1 + .48, -ZA + .48, 20, ZA - .48), (P2 + .48, -ZB + .48, P1 - .48, ZB - .48), (P1 + .5, ZA - .6, 20, ZB - .48), (P1 + .5, -ZB + .48, 20, -ZA + .6),
         (W3, PZ0, W2 - .5, ZC), (TX - TW, TZN - TW, TX + TW, TZN + TW), (TX - TW, TZS - TW, TX + TW, TZS + TW)]
slab("gallery floor", "gallery floor", [q for r in BODY for q in tiles(*r, open_)], GF - .3, GF, "THE GALLERIES' FLOOR (khory), a U round the nave and the arms of the cross: its slate edge a cornice in the church", walked=True)
# ---- vaults of the ground storey, under it
XB, ZBS = [W2, W1, P3, P2, P1, E], [ZA, ZB, ZC, ZD, ZE]
V = {}


def vault(cx, cz_, w, l, spr, rise, top, role="vault"):
    V.setdefault((role, r4(w), r4(l), r4(spr), r4(rise), r4(top)), []).append([cx, 0, cz_, 0])


for i in range(5):
    x0, x1 = XB[i], XB[i + 1]
    for j in range(4):
        z0, z1 = ZBS[j], ZBS[j + 1]
        for s in S2:
            cx, cz_, w, l = (x0 + x1) / 2, s * (z0 + z1) / 2, x1 - x0 - T, z1 - z0 - T
            under = not (j == 0 and i in (3, 4))
            if under: vault(cx, cz_, w, l, 5.3, 1.9, GF - .3)
            if j == 2: vault(cx, cz_, w, l, 11.2, 1.85, CS)
            if j == 3: vault(cx, cz_, w, l, 10.7, 2.4, CS)
            if i == 0 and j < 2: vault(cx, cz_, w, l, 12.6, 1.85, CB)
vault((W2 + W1) / 2, 0, W1 - W2 - T, 2 * R0, 5.3, 1.9, GF - .3)
for cz_, l in (((-ZE + TN) / 2, ZE + TN - T), (16.55, ZD - ZC - T)):
    vault(TX, cz_, W2 - W3 - T, l, 5.3, 1.9, GF - .3); vault(TX, cz_, W2 - W3 - T, l, 10.9, 1.85, CS)
for k, ((role, w, l, spr, rise, top), at) in enumerate(V.items()):
    hd = lambda s: {"profile": "segmental", "rise": r4(min(rise, s / 2 * .97)), "seg": 8}
    part("vault", f"groin vault {k + 1}", {"type": "groin", "width": w, "length": l, "springing": spr, "top": top, "across": hd(w), "along": hd(l), "at": rnd(at)}, "the vaults under and over the galleries" if k == 0 else None)
# ---- the great barrels of the cross
barrel = lambda nm, w, l, spr, top, at, about=None: part("vault", nm, {"type": "barrel", "width": r4(w), "length": r4(l), "springing": spr, "top": r4(top), "head": {**ROUND, "seg": 16}, "at": rnd(at)}, about)
barrel("nave vault", 2 * R0, 3.65, 13.3, CA, [[P2 - .6, 0, 0, Q], [P3 - .6, 0, 0, Q]], "THE BARRELS OF THE CROSS, 17 m up")
barrel("west gallery vault", 2 * R0, 3.3, 13.3, CA, [[W1 - .6, 0, 0, Q]]); barrel("bema vault", 2 * R0, E - P1 - T, 13.3, CA, [[E - .6, 0, 0, Q]])
barrel("transept vault", 2 * R0, 3.65, 13.3, CA, [[0, 0, ZB - .6, 0], [0, 0, -ZA - .6, 0]]); barrel("transept end vault", 2 * R0, 3.6, 11.9, CB, [[0, 0, ZC - .6, 0], [0, 0, -ZB - .6, 0]])
part("vault", "porch vault", {"type": "barrel", "width": r4(W2 - W3 - T), "length": r4(ZC - PZ0 - T), "springing": 4.6, "top": PH, "head": {"profile": "segmental", "rise": 1.6, "seg": 12}, "at": rnd([[TX, 0, ZC - .6, 0]])})

# ================================================================ THE THIRTEEN DOMES of the old scheme: pendentives, drums, domes
part("pendentive", "main pendentives", {"type": "pendentives", "span": 2 * R0, "springing": CA - R0, "sides": 24, "at": [[0, 0, 0, 0]]}, "the pendentives under the main dome")
DH, DY = 9.9, 25.15                                    # the drum's wall; where the dome springs inside it
part("drum", "main drum", {"type": "ring", "count": 12, "rOuter": 5.05, "rInner": R0, "height": DH, "y": CA, "glass": True, "opening": {"width": .95, "sill": 1.3, "springing": 5.7, "head": ROUND}, "place": [[0, 0, 0, 0]]},
     "THE MAIN DRUM, twelve windows, twelve apostles between them")
part("dome", "main dome", {"type": "dome", "sides": 24, "radius": R0 + .5, "thickness": .5, "head": ROUND, "at": [[0, DY, 0, 0]], "inside": True}, "THE MAIN DOME, 7.7 m across, 29 m up inside: the Pantocrator and the archangels")
CX = [((E + P1) / 2, E - P1), ((P2 + P3) / 2, P2 - P3), ((P3 + W1) / 2, P3 - W1)]
CELLS = [(x, s * z, w, l) for x, w in CX for z, l in ((6.875, 4.85), (11.7, 4.8)) for s in S2]
at4 = lambda y, C=CELLS: rnd([c[0], y, c[1], 0] for c in C)
CY, RI, RO = 14.6, 1.84, 2.37
part("pendentive", "cell pendentives", {"type": "pendentives", "span": 2 * RI, "springing": CY - RI, "sides": 16, "at": at4(0)}, "the twelve lesser domes' pendentives, over the galleries' chambers and the side apses' bays")
part("drum", "cell drums", {"type": "ring", "count": 8, "rOuter": RO, "rInner": RI, "height": 5.6, "y": CY, "glass": True, "opening": {"width": .7, "sill": 2.5, "springing": 4.3, "head": ROUND}, "place": at4(0)}, "THE TWELVE LESSER DRUMS, eight windows each: the light of the galleries")
part("dome", "cell domes", {"type": "dome", "sides": 16, "radius": RI + .3, "thickness": .3, "head": ROUND, "at": at4(CY + 4.95), "inside": True})
for w in sorted({c[2:] for c in CELLS}):
    C = [c for c in CELLS if c[2:] == w]
    part("roof", f"cell roof {w[0]:.2f} {w[1]:.2f}", {"type": "prism", "plan": {"rect": [r4(w[0]), r4(w[1])], "well": {"radius": 2.15, "sides": 16}}, "height": .3, "railing": False, "flatRoof": True, "at": at4(CB, C)})


def pears(name, R, y, H, lan, nut, cross, at, gilt=False, about=None, hollow=None):
    B, G, top = bq.pear(R, H, lan, nut, cross, hollow)
    part("gold" if gilt else "green", name, B.part(at=rnd([x, y, z, 0] for x, z in at)), about); part("gold", f"{name} lantern", G.part(at=rnd([x, y, z, 0] for x, z in at)))
    return y + top


TOP = pears("main pear dome", 5.2, CA + DH, 6.5, 2.9, 4.6, 3.0, [(0, 0)], True, "THE GILDED PEAR DOME over the main drum, 1690s-1744", hollow=[(2.2, 2.35), (4.65, -.4)])
B, G = bq.cap()                                        # the twelve lesser: a bell, a gilt lantern under a tent
part("green", "cell pear domes", B.part(at=at4(CY + 5.55)), "the lesser domes' green caps"); part("gold", "cell stars", G.part(at=at4(CY + 5.55)), "their gilt lanterns")
# ---- the six domes of the 17th century, over the galleries and the towers
BIG = [("east", 3.75, 22.2, 5.1, 2.4, 3.1, 2.5, [(6.4, s * 18.2) for s in S2]), ("tower", 4.05, 23.0, 5.4, 2.6, 3.3, 2.6, [(TX, TZN), (TX, 17.6)]), ("side", 4.45, 23.0, 5.8, 2.7, 3.5, 2.7, [(-9.3, s * 22.6) for s in S2])]
for nm, R, y, H, lan, nut, cr, at in BIG:
    part("drum out", f"{nm} drums", {"type": "enclosure", "plan": {"sides": 8, "radius": R / math.cos(PI / 8)}, "thickness": .7, "height": r4(y - CO - .3), "glass": True, "interior": False, "at": rnd([x, CO + .3, z, 0] for x, z in at),
         "openings": [{"at": 0, "width": .95, "sill": r4(y - CO - 5.6), "springing": r4(y - CO - 2.2), "head": ROUND, "surround": {"band": .18, "depth": .1, "head": False}}]}, "THE SIX DRUMS raised on the galleries and the towers when Mazepa's age remade the church, 1690-1707" if nm == "east" else None)
    pears(f"{nm} pear domes", R + .05, y, H, lan, nut, cr, at, about="their pear domes, green copper, gilt at the tips" if nm == "east" else None)
    box("mould", f"{nm} drum pilasters", .5, .3, y - CO - 1.0, [[x + R / math.cos(PI / 8) * math.sin(t), CO + .5, z + R / math.cos(PI / 8) * math.cos(t), t] for x, z in at for t in [PI / 8 + k * PI / 4 for k in range(8)]])
part("mould", "main drum columns", {"type": "column", "radius": .17, "height": 5.2, "sides": 8, "at": rnd([5.08 * math.sin(t), CA + .9, 5.08 * math.cos(t), 0] for t in [(k + .5) * PI / 6 for k in range(12)])}, "the slim columns between the main drum's windows")
part("mould", "main drum arcade", bq.niche(2.36, 1.45, -.12, .2, .2).part(at=rnd([5.02 * math.sin(k * PI / 6), CA + 5.95, 5.02 * math.cos(k * PI / 6), k * PI / 6] for k in range(12))), "THE DRUM'S ARCADE: an arch from column to column over every window")
part("mould", "main drum band", {"type": "ring", "count": 24, "rOuter": 5.28, "rInner": 5.0, "height": .4, "y": CA + 7.4, "opening": None, "solid": True, "place": [[0, 0, 0, 0]]})

# ================================================================ THE APSES
AX = E + .6
APS = [("main apse", 0, 3.6, 4.95, 11.4, 15.2, 2.3, 1.0, (2.9, 5.9)), ("side apses", 6.9, 1.7, 2.6, 8.6, 11.6, 2.7, .8, (1.9, 4.0)), ("outer apses", 11.7, 1.45, 2.3, 10.0, 11.7, 1.5, .7, (1.7, 3.6)),
       ("chapel apses", 16.55, 1.35, 2.15, 3.4, 5.3, 1.8, .7, (1.5, 2.8)), ("gallery apses", 22.9, 1.45, 2.3, 3.4, 5.5, 1.9, .7, (1.5, 2.8))]
for nm, z0, ri, ro, spr, top, roof, w, (sill, ws) in APS:
    pl = lambda y=0: rnd([[AX, y, s * z0, 0] for s in (S2 if z0 else (1,))])
    lit = [1, 2, 3] if z0 == 0 else [2]
    ring = lambda h, y, at, o: {"type": "ring", "count": 10, "polygon": True, "turn": .5, "rOuter": ro, "rInner": ri, "height": r4(h), "y": r4(y), "at": at, "opening": o, "glass": True, "place": pl(), **({} if o else {"solid": True})}
    O_ = lambda a, b: {"width": w, "sill": a, "springing": b, "head": ROUND}
    bands = [(0, YT, (sill, ws)), (YT, spr, (.9, 1.5))] if nm == "outer apses" else [(0, spr, (sill, ws))]
    for k, (y0, y1, o) in enumerate(bands):
        part("apse", f"{nm} wall{' ' + str(k + 1) if k else ''}", ring(y1 - y0, y0, lit, O_(*o) if o else None), ("THE APSE: the Fathers and the Communion of the Apostles in mosaic round its wall" if z0 == 0 else None) if k == 0 else None)
        rest = [b for b in range(5) if b not in lit]
        if o: part("apse", f"{nm} flank{' ' + str(k + 1) if k else ''}", ring(y1 - y0, y0, rest, None))
    part("apse out", f"{nm} head", {"type": "ring", "count": 10, "polygon": True, "turn": .5, "rOuter": ro, "rInner": r4(ri + .5), "height": r4(top - spr), "y": spr, "at": list(range(5)), "opening": None, "solid": True, "place": pl()})
    part("conch", f"{nm} conch", {"type": "dome", "sweep": .5, "sides": 20, "radius": r4(ri + .25), "thickness": .25, "head": ROUND, "at": [[*p[:3], r4(Q)] for p in pl(spr)], "inside": True}, "THE CONCH: the Virgin Orans, 5 m tall, on gold" if z0 == 0 else None)
    part("roof", f"{nm} roof", {"type": "dome", "sweep": .5, "sides": 20, "radius": r4(ro + .4), "thickness": 0, "head": {"profile": "segmental", "rise": roof}, "at": [[*p[:3], r4(Q)] for p in pl(top)]})
    part("mould", f"{nm} cornice", {"type": "ring", "count": 10, "polygon": True, "turn": .5, "rOuter": r4(ro + .3), "rInner": r4(ro - .1), "height": .35, "y": r4(top - .35), "at": list(range(5)), "opening": None, "solid": True, "place": pl()})
M = Mesh(); OW, OR = 1.75, 3.58                         # (the conch's middle strip, upright to the conch's foot and then bent only one way: a picture seen from the nave keeps its build all the way up to the crown)
ob = math.sqrt(OR ** 2 - OW ** 2); OP = [(ob, 0)] + [(ob * math.cos(t), 1.2 + ob * math.sin(t)) for t in [math.radians(70.5 * k / 16) for k in range(17)]]
for (a, h0), (b, h1) in zip(OP, OP[1:]): M.rings([[(a, h0, OW), (a, h0, -OW), (a + .05, h0, -OW), (a + .05, h0, OW)], [(b, h1, OW), (b, h1, -OW), (b + .05, h1 + .03, -OW), (b + .05, h1 + .03, OW)]])
OH = (0, OP[-1][1]); part("orans", "Virgin Orans", M.part(at=rnd([[AX, 10.2, 0, 0]]), inside=True), "THE VIRGIN ORANS, five metres tall on gold, hands raised, over the altar")
part("verse", "conch verse", {"type": "arch", "width": 6.6, "depth": .45, "thickness": .1, "head": {**ROUND, "seg": 56}, "inside": True, "at": rnd([[E - T / 2 - .04, 11.4, 0, -Q]])}, "the Greek verse round the conch: God is in the midst of her, she shall not be moved")
part("gallery floor", "outer apse floors", {"type": "prism", "plan": {"points": [[0, -1.6], [1.0, -1.35], [1.5, -.6], [1.5, .6], [1.0, 1.35], [0, 1.6]]}, "height": .3, "walked": True, "at": rnd([[AX - .15, GF - .3, s * 11.7, 0] for s in S2])})
part("mould", "apse colonnettes", {"type": "column", "radius": .17, "height": 14.7, "sides": 8, "at": rnd([AX + 4.98 * math.sin(t), 0, 4.98 * math.cos(t), 0] for t in [math.radians(36 * k) for k in range(1, 5)])}, "the engaged shafts between the main apse's faces")


# ---- the rows of niches, and the patches where the plaster is left off and the old masonry shows
N1, PATCH = [], []
FA = math.cos(PI / 10)                                  # (the apses are faceted: a face's middle is this much nearer)
on = lambda z0, ro, deg, y: [AX + ro * FA * math.sin(math.radians(deg)), y, z0 + ro * FA * math.cos(math.radians(deg)), math.radians(deg)]
for deg in (54, 90, 126): N1 += [on(0, 4.94, deg, y) for y in (7.2, 9.9, 12.9)]
for s in S2:
    for z0, ro, ys in ((6.9, 2.58, (5.0, 7.0, 9.0)), (11.7, 2.28, (4.9, 6.5, 8.6))): N1 += [on(s * z0, ro, d, y) for d in (54, 90, 126) for y in ys if not (abs(z0) > 11 and (d < 90) == (s < 0) and y > 9)]
part("mould", "blind niches", bq.niche(.62, 1.35).part(at=rnd(N1)), "the rows of niches of the 11th century round the apses")
for z0, ro, bays_, ys in ((0, 4.95, (1, 2, 3), (6.75, 9.9)), (6.9, 2.6, (2,), (4.7, 8.4)), (-6.9, 2.6, (2,), (4.7, 8.4)), (11.7, 2.3, (2,), (4.6, 8.2)), (-11.7, 2.3, (2,), (4.6, 8.2))):
    part("opus", f"bare masonry {len(PATCH) + 1}", {"type": "ring", "count": 10, "polygon": True, "turn": .5, "rOuter": r4(ro + .035), "rInner": r4(ro - .05), "height": r4(ys[1] - ys[0]), "y": ys[0], "at": list(bays_), "opening": None, "solid": True, "place": rnd([[AX, 0, z0, 0]])},
         "OPUS MIXTUM laid bare: thin brick, sunk courses in pink mortar, bands of quartzite" if not PATCH else None); PATCH.append(1)
PB = [[x, y, s * (ZE + .6), 0] for s in S2 for x, y in ((-6.9, 1.0), (-11.8, 1.2), (6.8, 1.0))]
box("opus", "bare masonry walls", 2.2, .05, .8, PB)
box("opus", "bare tower masonry", .05, 2.0, 4.6, [[W3 - .6, 1.4, TZN + 2.2, 0], [W3 - .6, 8.6, TZS - 2.1, 0], [W3 - .6, 1.4, TZS + 2.1, 0]])

# ================================================================ ROOFS, CORNICES, GABLES, BUTTRESSES
slab("roof", "cross roof deck", [(W2 - .7, -5.05, -4.45, 5.05), (4.45, -5.05, E + .7, 5.05), (-5.05, 4.45, 5.05, 9.9), (-5.05, -9.9, 5.05, -4.45)], CA, CA + .3)
slab("roof", "corner roof deck", [q for s in S2 for a, b, z_ in ((P2, P1, ZB), (W2 - .7, W1, 4.5)) for q in [(a, min(s * z_, s * 14.9), b, max(s * z_, s * 14.9))]], CB, CB + .3)
for s in S2: box("roof", f"core eave {'north' if s < 0 else 'south'}", E + .7 - W1, .8, .3, [[(E + .7 + W1) / 2, CB, s * 14.5]])
gable = lambda nm, w, l, pitch, at, over=.3: part("roof", nm, {"type": "roof", "form": "gable", "width": r4(w), "length": r4(l), "pitch": pitch, "overhang": over, "at": rnd(at)})
gable("nave roof", 10.1, -W2 + .7 - 4.5, 13, [[(W2 - .7 - 4.5) / 2, CA + .3, 0, Q]]); gable("bema roof", 10.1, E + .7 - 4.5, 13, [[(E + .7 + 4.5) / 2, CA + .3, 0, Q]])
gable("transept roofs", 10.1, 5.4, 13, [[0, CA + .3, s * 7.2, 0] for s in S2]); gable("transept end roofs", 10.1, 5.0, 11, [[0, CB + .3, s * 12.4, 0] for s in S2])
for s in S2:
    n = "north" if s < 0 else "south"
    slab("roof", f"{n} gallery deck", split([(W2 - .1, 14.7 if s > 0 else -27.4, E + .75, 27.4 if s > 0 else -14.7), (W3 - .75, 13.4 if s > 0 else -27.4, W2 - .1, 27.4 if s > 0 else -11.4)], 30), CO, CO + .3)
part("roof", "gallery roofs", {"type": "roof", "form": "hip", "width": 12.7, "length": r4(E - W2 + .85), "pitch": 15, "overhang": 0, "at": rnd([(E + .75 + W2 - .1) / 2, CO + .3, s * 21.05, Q] for s in S2)})
part("roof", "west gallery roofs", {"type": "roof", "form": "hip", "width": 7.6, "length": 14.0, "pitch": 17, "overhang": 0, "at": rnd([[TX - .35, CO + .3, z_, 0] for z_ in (-20.4, 20.4)])})
part("roof", "porch roof", {"type": "roof", "form": "shed", "width": r4(ZC - PZ0 + .2), "length": r4(W2 - W3 + .4), "pitch": 14, "overhang": .2, "at": rnd([[TX - .3, PH, (ZC + PZ0) / 2, -Q]])})
line = []
for s in S2:
    zz = s * (ZE + .68)
    for y in (7.35, CO - .25): line += [[W3 - .68, y, zz, E + .68, y, zz], [E + .68, y, zz, E + .68, y, s * 13.9]]
for y in (7.35, CO - .25): line += [[W3 - .68, y, -27.38, W3 - .68, y, PZ0 + .6], [W3 - .68, y, 13.5, W3 - .68, y, 27.38]]
line += [[W3 - .68, PH - .2, PZ0 + .6, W3 - .68, PH - .2, 13.5]] + [[W2 - .68, CB - .2, s * 4.9, W2 - .68, CB - .2, s * 14.7] for s in S2] + [[W1, CB - .2, s * 14.78, E + .6, CB - .2, s * 14.78] for s in S2]
part("mould", "cornices", {"type": "bars", "lines": rnd(line), "w": .36, "h": .42, "kind": "moulding"}, "the cornices between the storeys and under the roofs")
part("mould", "cornice crowns", {"type": "bars", "lines": rnd([x0, y0 + .36, z0, x1, y1 + .36, z1] for x0, y0, z0, x1, y1, z1 in line if y0 < 13), "w": .7, "h": .13, "kind": "moulding"}, "their crowning slabs")
part("roof", "cornice flashings", {"type": "bars", "lines": rnd([x0, y0 + .46, z0, x1, y1 + .46, z1] for x0, y0, z0, x1, y1, z1 in line if y0 < 13), "w": .74, "h": .06, "kind": "moulding"}, "sheeted green")
PIL = [[x, s * (ZE + .66), 0] for s in S2 for x in (E + .2, P1, P2, P3, W1, W2, W3 - .2)] + [[W3 - .66, z_, Q] for z_ in (-ZE - .2, TN, PZ0 + .2, ZC - .2, ZD, ZE + .2)] + [[E + .66, s * z_, Q] for s in S2 for z_ in (ZD, ZE + .2)]
Fn = lambda x, z_, y: [x - .06 * math.sin(y), 0, z_ - .06 * math.cos(y), y]
PIL = [Fn(x, z_, (y if z_ > 0 else PI) if y == 0 else (Q if x > 0 else -Q)) for x, z_, y in PIL]
part("mould", "pilasters", bq.pilaster(7.1).part(at=rnd(PIL)), "THE PILASTERS of the fronts, an order to a storey, with leaved capitals")
part("mould", "pilasters above", bq.pilaster(5.7).part(at=rnd([x, 7.82, z_, y] for x, _, z_, y in PIL)))
part("mould", "porch pilasters", bq.pilaster(PH - .45).part(at=rnd([[W3 - .6, 0, z_, -Q] for z_ in (-2.2, 2.2)])))
FR = 0
for (w, h, kind, arched, door), at in sorted(FRAMES.items()):
    FR += 1; part("mould", f"window frame {FR}", bq.frame(w, h, kind, arched, door).part(at=rnd(at)), "THE WINDOWS' FRAMES: mouldings, slim columns, curling pediments with a shell between, or pointed ones" if FR == 1 else None)
RS = []
for role, ax, c, a, b, y0, top, ops, out in FACE:
    if role != "outer wall" or out is None or top not in (YT, CO): continue
    n = max(1, round((b - a - 1.7) / 1.25))
    for k in range(n):
        m, yy = a + .85 + (b - a - 1.7) * (k + .5) / n, 6.82 if top == YT else 13.2
        if ax == "z" and c == E and top == YT: continue                                  # (the chapels' roofs stand there)
        RS.append([m, yy, c + .6 * math.cos(out), out] if ax == "x" else [c + .6 * math.sin(out), yy, m, out])
part("mould", "stucco rosettes", bq.rosette(.21).part(at=rnd(RS)), "the friezes' rosettes")


GB = [[E + .45, CO + .25, s * 22.4, Q] for s in S2] + [[W3 - .45, CO + .25, z_, -Q] for z_ in (-23.1, 23.2)] + [[-1.0, CO + .25, s * (ZE + .4), 0 if s > 0 else PI] for s in S2]
part("gable", "gallery gables", bq.gable(6.2, 5.2).part(at=rnd(GB)), "the baroque gables over the galleries' ends")
part("gable", "west gable", bq.gable(10.2, 7.6).part(at=rnd([[W2 - .4, CA + .2, 0, -Q]])), "the great west gable between the towers"); part("gable", "east gable", bq.gable(7.0, 4.0).part(at=rnd([[E + .45, CA + .2, 0, Q]])))
part("gable", "porch gable", bq.gable(5.4, 4.4).part(at=rnd([[W3 - .5, PH - .1, 0, -Q]])), "over the way in")
B, C = bq.buttress()                                   # (its back at local -x, falling away to +x)
BUT = [[x, 0, s * (ZE + 2.2), -s * Q] for s in S2 for x in ((3.5, -5.2, -14.6, -25.6) if s < 0 else (6.8, -4.2, -13.8))] + [[W3 - 2.2, 0, z_, PI] for z_ in (-26.0, -19.4, 13.6, 19.6)] + [[E + 2.2, 0, z_, 0] for z_ in (-26.0, -19.7, 26.0)]
BUT += [[AX + 5.9 * math.sin(math.radians(d)), 0, 5.9 * math.cos(math.radians(d)), math.radians(d) - Q] for d in (36, 144)]
part("buttress", "buttresses", B.part(at=rnd(BUT)), "THE BUTTRESSES of the 17th-18th centuries against every front"); part("roof", "buttress roofs", C.part(at=rnd(BUT)), "their steep green roofs")

# ================================================================ WHAT STANDS INSIDE
box("slate", "slate imposts", .3, 1.36, .1, [[p[0], p[1], p[2], p[3]] for p in IMPOST], "the slabs of red Ovruch slate the arches spring from", inside=True)
TR = [[x, s * ZB] for s in S2 for x in (-1.28, 1.28)]
part("fresco", "arcade shafts", {"type": "column", "radius": .3, "height": SG - .3, "sides": 8, "at": rnd([x, FL, z_ + q * .58, 0] for x, z_ in TR for q in S2)}, "the half-round rolls that turn the arcades' piers into clusters"); part("fresco", "gallery shafts", {"type": "column", "radius": .27, "height": 2.5, "sides": 8, "at": rnd([x, GF, z_ + q * .58, 0] for x, z_ in TR for q in S2)})
part("fresco", "chamber shafts", {"type": "column", "radius": .28, "height": 3.2, "sides": 8, "at": rnd([P3 + a, GF, s * ZB + b, 0] for s in S2 for a, b in ((.5, .5), (-.5, .5), (.5, -.5), (-.5, -.5)))}, "the one pier in the middle of each of the prince's chambers")
box("slate", "arcade imposts", 1.0, 1.84, .09, [[x, SG - .32, z_] for x, z_ in TR] + [[x, GF + 2.5, z_] for x, z_ in TR], inside=True)
PAR = [[bay(P3, P2)[0], s * (ZA - .1), 0, 2.21] for s in S2] + [[bay(W1, P3)[0], s * (ZA - .1), 0, 2.21] for s in S2] + [[P2 + .1, s * 6.875, Q, 2.21] for s in S2] + [[bay(P1, E)[0], s * ZB, 0, 2.11] for s in S2] + [[0, s * (ZB - .1), 0, 1.66] for s in S2] + [[q, s * (ZB - .1), 0, 1.4] for s in S2 for q in (-2.43, 2.43)] + [[W1 + .1, q, Q, 2.09] for q in (-2.087, 0, 2.087)]
for w in sorted({p[3] for p in PAR}): box("parapet", f"slate parapet {w:g}", w, .12, 1.05, [[x, GF, z_, y] for x, z_, y, q in PAR if q == w], "THE GALLERY'S PARAPETS, carved slabs of slate" if w == 2.21 else None, inside=True)
# ---- the solea, the iconostasis, the altar
slab("solea", "solea", [q for q in tiles(2.1, -ZB + .6, AX, ZB - .6, [PITS[3]])], FL, FL + .2, "the solea, a step up", walked=True); part("solea", "ambo", {"type": "prism", "plan": {"points": [[0, -1.7], [-.9, -1.2], [-1.3, 0], [-.9, 1.2], [0, 1.7]]}, "height": .2, "walked": True, "at": rnd([[2.1, FL, 0, 0]])}); SO = FL + .2
part("solea", "main apse floor", {"type": "prism", "plan": {"points": [[-.65, -3.5]] + [[r4(3.7 * math.cos(math.radians(t))), r4(3.7 * math.sin(math.radians(t)))] for t in range(-75, 76, 15)] + [[-.65, 3.5]]}, "height": SO, "walked": True, "at": rnd([[AX, 0, 0, 0]])})
part("iron", "side apse floors", {"type": "prism", "plan": {"points": [[-.65, -1.3], [0, -1.3], [0, -1.8], [1.3, -1.3], [1.8, 0], [1.3, 1.3], [0, 1.8], [0, 1.3], [-.65, 1.3]]}, "height": FL, "walked": True, "at": rnd([AX, 0, s * z_, 0] for s in S2 for z_ in (6.9, 11.7, 16.55, 22.9))})
IX, IH = 3.0, 4.6
part("gilt wood", "iconostasis", {"type": "wall", "width": 7.7, "height": IH, "thickness": .28, "glass": False, "inside": True, "at": [wall_at(IX, SO, 0, -Q, .28)],
     "openings": [{"at": r4(3.85 + q), "width": w, "sill": 0, "springing": h, "head": hd} for q, w, h, hd in ((0, 1.7, 2.3, ROUND), (-2.55, .95, 2.1, ROUND), (2.55, .95, 2.1, ROUND))]},
     "THE ICONOSTASIS of 1747: the one tier that was left when the upper two came down, so that the mosaics are seen over it")
DOORS.append(("royal", [IX, SO, 0, -Q], 1.7, 2.9))
ci = [-3.75, -3.15, -1.95, -.98, .98, 1.95, 3.15, 3.75]
part("gold", "iconostasis columns", {"type": "column", "radius": .13, "height": 3.3, "sides": 10, "twist": {"lobes": 2, "depth": .2, "turns": 3, "rows": 7}, "inside": True, "at": rnd([IX - .28, SO + .55, z_, 0] for z_ in ci)}, "its twisted columns, vines carved round them")
box("gilt wood", "iconostasis plinths", .44, .44, .55, [[IX - .28, SO, z_] for z_ in ci], inside=True); box("gold", "iconostasis cornice", .75, 7.7, .3, [[IX - .1, SO + 3.85, 0]], inside=True); box("gold", "iconostasis upper cornice", .5, 7.7, .16, [[IX - .06, SO + IH, 0]], inside=True)
M = Mesh().plate([(-1.35, 0), (1.35, 0), (1.3, .35), (.95, .5), (.75, .7), (.35, .9), (0, 1.35), (-.35, .9), (-.75, .7), (-.95, .5), (-1.3, .35)], -.09, .09)
for z_ in (-3.0, 3.0): M.plate([(-.7, 0), (.7, 0), (.6, .3), (.25, .5), (0, .95), (-.25, .5), (-.6, .3)], -.08, .08, z_)
part("gold", "iconostasis crest", M.part(at=rnd([[IX, SO + IH + .16, 0, -Q]]), inside=True))
for k, (n, zs) in enumerate((("Mother of God", (-1.46, 3.45)), ("Christ", (1.46, -3.45)))): box(f"icon {k + 1}", f"iconostasis icons, {n}", .05, .92, 2.2, [[IX - .16, SO + .95, z_] for z_ in zs], "the local icons" if k == 0 else None, inside=True)
box("gold", "altar", 1.3, 2.0, 1.1, [[7.0 + 1.6, SO, 0]], "the altar", inside=True)
for k in range(3):
    part("marble", f"synthronon {k + 1}", {"type": "ring", "count": 20, "turn": .5, "rOuter": r4(3.62), "rInner": r4(3.62 - .42 * (3 - k)), "height": .38, "y": r4(SO + .38 * k), "at": list(range(10)), "opening": None, "solid": True, "place": rnd([[AX, 0, 0, 0]])}, "the synthronon, the clergy's benches round the apse" if k == 0 else None)
box("marble", "bishop's throne", .75, .95, 1.5, [[AX + 2.85, SO + .5, 0]], "the metropolitan's marble throne", inside=True)
box("marble", "chapel altars", .9, 1.3, 1.05, [[7.6, SO, s * 6.9] for s in S2] + [[7.6, FL, s * z_] for s in S2 for z_ in (11.9, 22.9)] + [[7.6, FL, 16.7]] + [[7.4, GF, s * 11.9] for s in S2], inside=True)
# ---- the sarcophagus of Yaroslav: a white marble house with a gabled lid, horns on its corners
SX, SZ = 7.45, -16.25
M = Mesh().box(0, 0, 2.36, 1.22, 0, 1.3).box(0, 0, 2.44, 1.3, 0, .12).box(0, 0, 2.46, 1.32, 1.24, 1.42)
M.plate([(-.64, 0), (.64, 0), (0, .56)], -1.22, 1.22, 0, 1.4, axis="x")
for a in S2:
    for b in S2: M.box(a * 1.09, b * .52, .28, .28, 1.4, 1.86)
part("carved marble", "sarcophagus of Yaroslav", M.part(at=rnd([[SX, FL, SZ, 0]]), inside=True), "THE SARCOPHAGUS OF YAROSLAV THE WISE, of Proconnesian marble, six tons, in the north inner gallery")
R = Mesh()                                             # its reliefs, plain: crosses, trees, rings
for q in S2:
    for x_ in (-.75, 0, .75): R.box(x_, q * .615, .09, .05, .3, 1.1).box(x_, q * .615, .4, .05, .72, .8)
    for x_ in (-.38, .38): R.box(x_, q * .615, .05, .04, .25, .95).box(x_, q * .615, .22, .04, .85, 1.12, .4)
part("carved marble", "sarcophagus reliefs", R.part(at=rnd([[SX, FL, SZ, 0]]), inside=True))
rail = lambda x0, z0, x1, z1, y, h=.9: [[x0, y + h, z0, x1, y + h, z0], [x0, y + h, z1, x1, y + h, z1], [x0, y + h, z0, x0, y + h, z1], [x1, y + h, z0, x1, y + h, z1]] + [[a, y, b, a, y + h, b] for a in (x0, x1) for b in (z0, z1)]
part("brass", "sarcophagus rail", {"type": "bars", "lines": rnd(rail(SX - 1.6, SZ - .95, SX + 1.6, SZ + .95, FL)), "w": .05, "h": .05, "kind": "moulding", "inside": True, "solid": False})
# ---- the chandelier and lamps
hoop = lambda r, y, n=20: [[r * math.cos(2 * PI * k / n), y, r * math.sin(2 * PI * k / n), r * math.cos(2 * PI * (k + 1) / n), y, r * math.sin(2 * PI * (k + 1) / n)] for k in range(n)]
LY = 10.2                                              # (hung high: the Orans is seen under it from the west door)
part("brass", "great chandelier", {"type": "bars", "lines": rnd(hoop(1.5, LY) + hoop(1.0, LY + .8, 14) + hoop(.5, LY + 1.5, 8) + [[0, LY - .3, 0, 0, 29.05, 0]] + [[1.5 * math.cos(k * PI / 3), LY, 1.5 * math.sin(k * PI / 3), 0, LY + 2.1, 0] for k in range(6)]), "w": .06, "h": .06, "kind": "moulding", "inside": True, "solid": False}, "the great chandelier under the dome")
part("brass", "candles", {"type": "column", "radius": .035, "height": .3, "sides": 5, "inside": True, "at": rnd([r * math.cos(2 * PI * k / n), y, r * math.sin(2 * PI * k / n), 0] for r, y, n in ((1.46, LY - .02, 12), (.96, LY + .78, 8)) for k in range(n))})

# ================================================================ INTERIORS: where inside is
def air(nm, x0, x1, z0, z1, y0, y1, about=None):
    AIR.append((x0, x1, z0, z1, y0, y1)); A(nm, {"type": "interior", "plan": {"points": rnd([[x0, z0], [x1, z0], [x1, z1], [x0, z1]])}, "height": r4(y1 - y0), "at": [[0, y0, 0, 0]]}, about)


air("body air", W2, E, -ZE, ZE, 0, CS); air("core air", W2, E, -ZC, ZC, CS - .1, CB); air("nave air", W2, E, -ZA, ZA, CB - .1, CA); air("transept air", P2, P1, -ZB, ZB, CB - .1, CA)
air("north-west air", W3, W2, -ZE, PZ0, 0, CS); air("south-west air", W3, W2, ZC, ZE, 0, CS); air("porch air", W3, W2, PZ0, ZC, 0, PH - .1)
A("drum air", {"type": "interior", "plan": {"radius": 4.4, "sides": 24}, "height": r4(DY - CA + .2), "at": [[0, CA - .1, 0, 0]]}); A("cell drum air", {"type": "interior", "plan": {"radius": 2.1, "sides": 16}, "height": 5.3, "at": at4(CB - .1)})
for nm, z0, ri, ro, spr, top, *_ in APS:
    A(f"{nm} mouth air", {"type": "interior", "plan": {"points": rnd([[E - .1, -ri - .3], [AX + .05, -ri - .3], [AX + .05, ri + .3], [E - .1, ri + .3]])}, "height": r4(spr + ri + .3), "at": rnd([[0, 0, s * z0, 0] for s in (S2 if z0 else (1,))])})
    A(f"{nm} air", {"type": "interior", "plan": {"radius": r4((ri + ro) / 2), "sides": 20}, "arc": [0, 180], "height": r4(spr), "at": rnd([[AX, 0, s * z0, 0] for s in (S2 if z0 else (1,))])})

# ================================================================ THE PAINTINGS: each on the middle of a face that holds it, none round a corner
PAINT, turn_ = {}, {}


def picture(kind, X, Y, Z, yaw):
    """the next picture of its kind, hung with its middle over (X, Z), its foot at Y"""
    n = turn_.get(kind, 0); turn_[kind] = n + 1; many = {"scene": 9, "game": 6}.get(kind, 12)
    PAINT.setdefault((kind, n * (5 if many != 9 else 4) % many + 1), []).append([X, Y, Z, yaw])


SIZE = {"saint": (1.0, 2.4), "narrow": (.62, 1.9), "scene": (3.0, 1.75), "game": (2.3, 1.55), "roundel": (.9, .9)}
indoors = lambda x, y, z: any(a < x < b and c < z < d and e <= y < f for a, b, c, d, e, f in AIR) and not any(abs(x - TX) < 3.4 and abs(z - q) < 3.4 for q in (TZN, TZS))
hall = lambda x, z: (W1 < x < E and abs(z) < ZA) or (P2 < x < P1 and abs(z) < ZB) or (P1 < x < E and abs(z) < ZB)
for ax, c, m, f, spr in JAMB:                          # the arches' reveals
    y, n = f + 1.15 if f == FL else f + .6, 0
    while y + 1.9 < spr - .2:
        kind = "saint" if y + 2.4 < spr - .2 else "narrow"; h = SIZE[kind][1]
        picture(kind, *((m, y, c, Q) if ax == "x" else (c, y, m, 0))); y += h + .25
    if y + .95 < spr - .2: picture("roundel", *((m, y + .05, c, Q) if ax == "x" else (c, y + .05, m, 0)))
for role, ax, c, a, b, y0, top, ops, out in FACE:      # the faces of the piers and the walls between the openings
    f = GF if y0 > 5 else FL
    for q in S2:
        at = lambda m, y: (m, y, c + q * T / 2, 0 if q > 0 else PI) if ax == "x" else (c + q * T / 2, y, m, q * Q)
        X, _, Z, _ = at((a + b) / 2, 0); nx, nz = (0, q) if ax == "x" else (q, 0)
        if ax == "x" and abs(abs(c) - ZB) < .01 and a == P2 and b == P1: continue          # (the arcades' clustered piers)
        if not indoors(X + .3 * nx, f + 2, Z + .3 * nz): continue
        big = hall(X + .3 * nx, Z + .3 * nz); base = f + (1.35 if f == FL else .6)
        edges = [a + .62] + [v for o in sorted(ops) for v in (o[0] - .05, o[1] + .05)] + [b - .62]
        for u0, u1 in zip(edges[::2], edges[1::2]):
            W, m, y = u1 - u0, (u0 + u1) / 2, base; lim = (top - .4 if big and top > 14 else f + (4.6 if f == FL else 3.1))
            if role == "outer wall": lim = min(lim, y0 + 6)
            if W >= 3.1: picture("scene", *at(m, y + .3)); [picture("roundel", *at(m + v, y + 2.2)) for v in (-.8, .8) if y + 3.1 < lim]; continue
            if W < .68: continue
            kind = "saint" if W >= 1.1 else "narrow"; h = SIZE[kind][1]; k = 0
            while y + h < lim and k < (3 if big else 1): picture(kind, *at(m, y)); y += h + .3; k += 1
            if kind == "saint" and y + .9 < lim: picture("roundel", *at(m, y))
        if big and top == YT:                          # (over the arches, in the open church)
            for o in ops:
                if .5 < (o[1] - o[0]) < 2.6 and len(ops) == 1 and o[2] < 5.5: picture("scene", *at((o[0] + o[1]) / 2, 5.62))
            if len(ops) == 3: [picture("roundel", *at(v, 6.25)) for v in (-2.43, 0, 2.43)]
for hz, cz_ in ((3.15, TZN), (3.25, TZS)):              # the stairs' walls: a ruler's pictures, climbing with the steps
    for d in range(0, 360, 45):
        r = 3.147 if d % 90 else (3.15 if d in (90, 270) else hz); t = math.radians(d); step = FL + (GF - FL) / 40 * ((d - 105) % 360) / 7.5
        for y in ([4.0] if d == 90 else [step + 1.55] if d != 270 else []) + ([GF + 1.9] if d not in (90, 270) and step + 1.55 + 1.6 < GF + 1.9 else [GF + 3.9] if d not in (270,) else []): picture("game", TX + r * math.sin(t), y, cz_ + r * math.cos(t), t)
kin = [q for q in PAINT if q[0] == "scene"]
for (kind, k), at in sorted(PAINT.items()):
    w, h = SIZE[kind]
    if kind == "roundel": part(f"{kind} {k}", f"painted {kind} {k}", bq.disc(Mesh(), 0, .45, .45, -.02, .02, 16, 1).part(at=rnd(at), inside=True))
    else: part(f"{kind} {k}", f"painted {kind} {k}", {"type": "box", "width": w, "length": .04, "height": h, "inside": True, "at": rnd(at)}, {"saint 1": "THE FRESCOES: saints standing on the piers' faces", "scene 1": "stories from the Gospels on the wider walls", "game 1": "the stair towers' hunts and games"}.get(f"{kind} {k}"))

# ================================================================ THE YARD: the bell tower, the wall, the monastery's houses, on the survey
_S = Site("st-sophia-kyiv", origin=(50.45284, 30.51454), yaw=35.4)
osm = lambda i: [(x + 4.0, z + 16.55) for x, z in [f for f in _S.features if f.id == i][0].outer]


def obb(P):
    """the least rectangle round an outline: (middle, long side, short side, yaw of the long side)"""
    best = None
    for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
        L = math.hypot(x1 - x0, z1 - z0)
        if L < 1: continue
        c, s = (x1 - x0) / L, (z1 - z0) / L; U = [x * c + z * s for x, z in P]; W = [-x * s + z * c for x, z in P]
        a, b = max(U) - min(U), max(W) - min(W)
        if best is None or a * b < best[0]: mu, mw = (max(U) + min(U)) / 2, (max(W) + min(W)) / 2; best = (a * b, (mu * c - mw * s, mu * s + mw * c), a, b, math.atan2(-s, c))
    _, m, a, b, y = best
    return (m, a, b, y) if a >= b else (m, b, a, y + Q)


BT, bl, bw, BYAW = obb(osm(27830522))
place = lambda C, yaw, u_, y, w_, t=0.0: [C[0] + u_ * math.cos(yaw) + w_ * math.sin(yaw), y, C[1] - u_ * math.sin(yaw) + w_ * math.cos(yaw), yaw + t]


def house(nm, role, C, L, W, yaw, H, floors=2, pitch=32, step=4.2, form="hip", about=None):
    """a monastery building: white walls, a window a bay a storey, a green roof. No rooms: seen from the yard"""
    ops = lambda l: {"pattern": str(max(1, int((l - 2) / step))), "width": 1.2, "gap": r4(step - 1.2), "sill": 1.1, "springing": 2.6, "head": ROUND, "glass": True, "surround": {"band": .18, "depth": .1, "head": "cornice"}}
    h = H / floors
    part(role, nm, {"type": "enclosure", "plan": {"rect": [r4(L), r4(W)]}, "thickness": .8, "height": r4(H), "interior": False, "tiers": [{"h": r4(h), "openings": ops(min(L, W))} for _ in range(floors)],
         "faces": {str(f): [{"h": r4(h), "openings": ops(l)} for _ in range(floors)] for f, l in ((0, L), (1, W), (2, L), (3, W))}, "at": rnd([[C[0], 0, C[1], yaw]])}, about)
    part("roof", f"{nm} roof", {"type": "roof", "form": form, "width": r4(W), "length": r4(L), "pitch": pitch, "overhang": .5, "at": rnd([[C[0], H, C[1], yaw + Q]])})


GARL = []
# ---- THE BELL TOWER, 76 m: four storeys drawing in, white stucco on turquoise, the gate through its foot
TIERS = [(18.6, 17.0, 0, 17.5, 3.4), (14.6, 13.4, 17.5, 14.0, 1.4), (12.2, 11.4, 31.5, 12.5, 1.9), (9.6, 9.6, 44.0, 10.2, 1.3)]      # (across, along the way through, foot, height, wall)
bt = lambda u_, y, w_, t=0.0: place(BT, BYAW, u_, y, w_, t)
SU_, BF = -4.0, 18.0                                   # the stair's axis off the tower's; the bells' floor
for k, (a, b, y, h, t) in enumerate(TIERS):
    way = [{"at": 0, "width": 4.2, "sill": 0, "springing": 5.6, "head": ROUND, "glass": False}] if k == 0 else [{"at": 0, "width": 2.6, "sill": 1.6, "springing": h - 5.4, "head": ROUND, "glass": k != 1}]
    side = [{"at": 0, "width": 1.6, "sill": 7.5, "springing": 10.0, "head": ROUND, "glass": True}] if k == 0 else way
    part("tower blue", f"bell tower storey {k + 1}", {"type": "enclosure", "plan": {"rect": [a, b]}, "thickness": t, "height": h, "interior": False, "openings": side, "faces": {"0": way, "2": way, "1": side, "3": side}, "at": rnd([bt(0, y, 0)])},
         "THE BELL TOWER (1699-1706, 1744-1852): turquoise walls under white stucco" if k == 0 else None)
    pw = 1.0 - .12 * k; mid = 2.9 if k == 0 else 2.4 - .15 * k; F = [(0, b / 2, a / 2), (PI, b / 2, a / 2), (Q, a / 2, b / 2), (-Q, a / 2, b / 2)]      # (each face: its turn, how far out, half its width)
    on_ = lambda t_, d, x, y_: bt(x * math.cos(t_) + d * math.sin(t_), y + y_, -x * math.sin(t_) + d * math.cos(t_), t_)
    foot = .95 if k == 0 else .75
    PM = bq.pilaster((h - 1.35 - foot) / pw); PM.V = [(x * pw, y_ * pw, z_) for x, y_, z_ in PM.V]
    part("tower white", f"bell tower pilasters {k + 1}", PM.part(at=rnd(on_(t_, d, s * q, foot) for t_, d, c in F for s in S2 for q in (c - pw * .6, c - pw * 1.75, mid))), "white pilasters with leaved capitals" if k == 0 else None)
    GP = {}
    for t_, d, c in F:
        u0, u1 = mid + pw * .55, c - pw * 2.3; sc = min(u1 - u0 - .1, (h - 3.6) / 2.6)
        if sc > .5: GP.setdefault(r4(sc), []).extend(on_(t_, d, s * (u0 + u1) / 2, foot + 1.0 + (h - 3.4 - foot - 2.6 * sc) / 2) for s in S2)
    for j, (sc, at) in enumerate(sorted(GP.items())): GARL.append((f"bell tower garlands {k + 1} {j + 1}", sc)); part("garland", GARL[-1][0], {"type": "box", "width": sc, "length": .12, "height": r4(2.6 * sc), "at": rnd(at)}, "stucco garlands on the turquoise, painted in relief" if len(GARL) == 1 else None)
    M = Mesh()
    for y_, hh, o in ((0, foot - .05, .32), (h - 1.3, .4, .3), (h - .9, .45, .6), (h - .45, .45, .95)):
        for t_, d, c in F:                             # (hollow: a strip along each face)
            holes = [(-c - o, -2.2), (2.2, c + o)] if k == 0 and y_ == 0 and t_ in (0, PI) else [(-c - o, c + o)]
            for x0, x1 in holes: q = lambda x, z_: (x * math.cos(t_) + z_ * math.sin(t_), -x * math.sin(t_) + z_ * math.cos(t_)); M.rings([[(q(x, z_)[0], yy, q(x, z_)[1]) for x, z_ in ((x0, d - .3), (x1, d - .3), (x1, d + o), (x0, d + o))] for yy in (y_, y_ + hh)])
    part("tower white", f"bell tower cornices {k + 1}", M.part(at=rnd([bt(0, y, 0)])))
    part("tower white", f"bell tower rosettes {k + 1}", bq.rosette(.34 - .04 * k).part(at=rnd(on_(t_, d, c * (j - 3) / 3.6, h - 1.75) for t_, d, c in F for j in range(7))))
    if k: part("tower white", f"bell tower window frames {k + 1}", bq.frame(2.6, h - 5.4 - 1.6, 1 + k % 2).part(at=rnd(on_(t_, d, 0, 1.6) for t_, d, c in F)), "their windows' frames" if k == 1 else None)
    else: part("tower white", "bell tower gate frames", bq.frame(4.2, 5.6, 1, True, True).part(at=rnd(on_(t_, d, 0, 0) for t_, d, c in F[:2])), "over the way through"); part("tower white", "bell tower side frames", bq.frame(1.6, 2.5, 1).part(at=rnd(on_(t_, d, 0, 7.5) for t_, d, c in F[2:])))
    if k < 3:                                          # (a sloped sheet over the ledge up to the next storey's foot)
        a1, b1, up = TIERS[k + 1][0] / 2 - .1, TIERS[k + 1][1] / 2 - .1, 1.7; e = .97
        part("roof", f"bell tower skirt {k + 1}", Mesh().rings([[(sx * p_, yy, sz * q_) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p_, q_, yy in ((a / 2 + e, b / 2 + e, 0), (a / 2 + e, b / 2 + e, .08), (a1, b1, up), (a1 - .1, b1 - .1, 0))], loop=True).part(at=rnd([bt(0, y + h, 0)])))
# ---- inside: the way through, the stair beside it, the bells' floor
part("tower white", "bell tower masses", {"type": "box", "width": 3.8, "length": 10.3, "height": 9.0, "at": rnd([bt(4.0, 0, 0)])}); part("tower white", "bell tower stair flanks", {"type": "box", "width": 3.7, "length": 3.35, "height": BF - .3, "at": rnd(bt(SU_, 0, s * 3.5) for s in S2)})
part("tower white", "bell tower passage vault", {"type": "box", "width": 8.05, "length": 10.3, "height": r4(BF - .3 - 9.0), "at": rnd([bt(1.875, 9.0, 0)])}, "the mass over the way through")
part("tower white", "bell tower stair wall", {"type": "wall", "width": 3.7, "height": 9.0, "thickness": .24, "glass": False, "openings": [{"at": 1.85, "width": 1.0, "sill": 0, "springing": 2.2, "head": FLAT}], "at": rnd([bt(-2.24, 0, 0, Q)])})
part("tower white", "bell tower stair corners", {"type": "prism", "plan": {"points": [[0, 0], [1.05, 0], [0, 1.05]]}, "height": BF, "flatRoof": True, "walked": True, "at": rnd([bt(SU_ + sx * 1.83, 0, sz * 1.83, y_) for sx, sz, y_ in ((-1, -1, 0), (1, -1, -Q), (1, 1, PI), (-1, 1, Q))])})
part("stair", "bell tower stair", {"type": "spiral-stair", "radius": 1.72, "newel": .3, "turn": 13.5, "top": BF, "rise": .18, "soffit": .2, "landing": r4(math.radians(90) * 1.01), "at": rnd([bt(SU_, 0, 0, math.radians(135))])}, "THE STAIR TO THE BELLS, a hundred steps in the wall beside the gate")
part("tower white", "bell floor", {"type": "box", "width": 8.2, "length": 10.5, "height": .3, "walked": True, "at": rnd([bt(1.8, BF - .3, 0)])}, "the bells' floor, 18 m up, open to the wind on four sides"); part("tower white", "bell floor sides", {"type": "box", "width": 3.75, "length": 3.4, "height": .3, "walked": True, "at": rnd(bt(SU_ - .02, BF - .3, s * 3.53) for s in S2)})
rl = [(SU_ - 1.8, -1.9, SU_ + 1.85, -1.9), (SU_ - 1.8, 1.9, SU_ + 1.85, 1.9), (SU_ + 1.85, .75, SU_ + 1.85, 1.9), (SU_ + 1.85, -1.9, SU_ + 1.85, -.75)]
L3 = lambda a, y0, b, y1: [*bt(a[0], y0, a[1])[:3], *bt(b[0], y1, b[1])[:3]]
part("brass", "bell floor rail", {"type": "bars", "lines": rnd([L3((a, b), BF + q, (c, d), BF + q) for a, b, c, d in rl for q in (.5, 1.0)] + [L3((a + (c - a) * j / n, b + (d - b) * j / n), BF, (a + (c - a) * j / n, b + (d - b) * j / n), BF + 1.0) for a, b, c, d in rl for n in [round((abs(c - a) + abs(d - b)) / .6)] for j in range(n + 1)]), "w": .05, "h": .05, "kind": "moulding", "solid": False}, "a rail round the stair's mouth")
A("bell tower air", {"type": "interior", "plan": {"rect": [12.6, 11.4]}, "height": 13.2, "at": rnd([bt(0, BF - .05, 0)])}); A("bell stair air", {"type": "interior", "plan": {"rect": [3.8, 3.7]}, "height": BF, "at": rnd([bt(SU_, 0, 0)])})
part("bronze", "bell frame", {"type": "bars", "lines": rnd([L3((u_, w_), BF, (u_, w_), BF + 4.6) for u_ in (.2, 3.4) for w_ in (-2.6, 2.6)] + [L3((u_, -2.6), BF + 4.6, (u_, 2.6), BF + 4.6) for u_ in (.2, 3.4)] + [L3((.2, w_), BF + 4.6, (3.4, w_), BF + 4.6) for w_ in (-2.6, 0, 2.6, -1.7, 1.7)] + [L3((.2, s * 2.6), BF, (3.4, s * 2.6), BF + 4.5) for s in S2]), "w": .24, "h": .24, "kind": "moulding"}, "the bells' iron trestle")
part("bronze", "bell Mazepa", bq.bell(.775).part(at=rnd([bt(1.8, BF + 4.45, 0)])), "the bell Mazepa of 1705, 1.55 m across"); part("bronze", "bells", bq.bell(.36).part(at=rnd(bt(u_, BF + 4.45, w_) for u_ in (.95, 1.8, 2.65) for w_ in (-1.7, 1.7))), "six lesser bells")
part("tower white", "bell chamber ceiling", {"type": "box", "width": 11.9, "length": 10.7, "height": .3, "at": rnd([bt(0, 31.2, 0)])})
BTOP = pears("bell tower dome", 5.2, 54.2, 8.4, 3.6, 4.6, 5.0, [(BT[0], BT[1])], True, "its gilded pear dome, the cross 76 m up")
D.parts["bell tower dome"]["at"][0][3] = D.parts["bell tower dome lantern"]["at"][0][3] = r4(BYAW)
# ---- the houses
for nm, i, H, fl, ab in (("Metropolitan's house", 50847373, 9.5, 2, "the Metropolitan's house (1722-57), simplified to its body"), ("brothers' cells", 50847371, 5.2, 1, "the brothers' cells"), ("consistory", 118190496, 8.4, 2, "the bakery, later the consistory")):
    C, L, W, y = obb(osm(i)); k = .62 if i == 50847373 else 1
    house(nm, "house", C, L * (.86 if k < 1 else 1), W * k, y, H, fl, about=ab)
C, L, W, y = obb(osm(118190507)); house("refectory church", "house", C, L * .9, W * .62, y, 7.2, 1, 38, form="gable", about="the refectory church (1722-30), its dome")
pears("refectory dome", 2.3, 15.5, 3.2, 1.5, 1.9, 1.7, [C]); part("house", "refectory drum", {"type": "column", "radius": 2.4, "height": 15.5, "sides": 8, "at": rnd([[C[0], 0, C[1], y]])})
C, L, W, y = obb(osm(118190500)); house("south gate tower", "house", C, L, W, y, 9.0, 2, about="the south gate tower"); part("green", "south gate dome", Mesh().lathe([(2.6, -.3), (3.75, -.1), (3.75, .05), (3.45, .15), (3.75, .9), (3.7, 1.9), (3.1, 2.9), (1.9, 3.6), (1.0, 4.1), (.75, 4.8), (1.2, 4.95), (1.2, 5.1), (.75, 5.3), (.3, 8.2), (.08, 9.4)], 8).part(at=rnd([[C[0], 13.6, C[1], y]])), "its green bulb and spire"); part("gold", "south gate angel", Mesh().lathe([(.3, 9.3), (.2, 9.9), (.25, 10.3), (.12, 10.45), (.16, 10.65), (0, 10.8)], 6).plate([(-.75, 10.7), (-.1, 9.9), (0, 10.25), (.1, 9.9), (.75, 10.7), (.35, 10.4), (0, 10.4), (-.35, 10.4)], -.05, .05).part(at=rnd([[C[0], 13.6, C[1], y]])), "the archangel on it"); part("house", "south gate drum", {"type": "column", "radius": 3.3, "height": 13.6, "sides": 8, "at": rnd([[C[0], 0, C[1], y]])})
P = osm(50847370); C, L, W, y = obb(P); bur = [(-1, 0)]
part("house", "Bursa", {"type": "prism", "plan": {"points": rnd(P[::-1] if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P)}, "height": 10.0, "flatRoof": True, "at": [[0, 0, 0, 0]]}, "the Bursa (1763-67), its outline only")
# ---- the wall and the yard
AREA = osm(5012711); WL = osm(343785798); M, C_ = Mesh(), Mesh()
houses = [obb(osm(i)) for i in (50847371,)]
inbox = lambda x, z, b: abs((x - b[0][0]) * math.cos(b[3]) - (z - b[0][1]) * math.sin(b[3])) < b[1] / 2 + .6 and abs((x - b[0][0]) * math.sin(b[3]) + (z - b[0][1]) * math.cos(b[3])) < b[2] / 2 + .6
for (x0, z0), (x1, z1) in zip(WL, WL[1:]):
    L = math.hypot(x1 - x0, z1 - z0); c, s = (x1 - x0) / L, (z1 - z0) / L
    if L < 1.2 or inbox((x0 + x1) / 2, (z0 + z1) / 2, houses[0]) or inbox((x0 + x1) / 2, (z0 + z1) / 2, (BT, bl, bw, BYAW)) or (abs(x0 + 161) < 1.5 and -9 < z0 < 7 and -9 < z1 < 7): continue
    f = lambda p: (x0 + p[0] * c - p[2] * s, p[1], z0 + p[0] * s + p[2] * c)
    for mesh_, (h0, h1, w) in ((M, (0, 3.7, .45)), (C_, (3.7, 4.1, .7))):
        N = Mesh().box(L / 2, 0, L + .3, 2 * w, h0, h1, 1, .3 if h0 else 1); mesh_.put(N.V, N.F, f)
part("house", "monastery wall", M.part(), "the monastery's wall, 4 m, on the survey's line"); part("roof", "wall coping", C_.part())
M, A_, G = bq.gate(); GX, GZ = -161.0, -1.5
part("house", "Zaborovsky gate wall", {"type": "wall", "width": 11.0, "height": 8.0, "thickness": 1.4, "glass": False, "openings": [{"at": 5.5, "width": 3.2, "sill": 0, "springing": 2.7, "head": ROUND}], "at": [wall_at(GX, 0, GZ, -Q, 1.4)]}, "THE ZABOROVSKY GATE (1746), the metropolitans' way in from the west: its wall")
part("mould", "Zaborovsky gate relief", M.part(at=rnd([[GX, 0, GZ, -Q]])), "its columns in pairs, the broad arch, the curling pediment"); part("scrolls", "Zaborovsky gate field", A_.part(at=rnd([[GX, 0, GZ, -Q]])), "its stucco vines"); part("gold", "Zaborovsky gate sun", G.part(at=rnd([[GX, 0, GZ, -Q]])), "the gilt crown and sun")
box("scrolls", "Zaborovsky gate tympanum", .1, 5.6, 1.6, [[GX - .74, 5.95, GZ]]); DOORS.append(("gate", [GX, 0, GZ, -Q], 3.2, 4.2))
part("house", "gate returns", {"type": "box", "width": .9, "length": 2.2, "height": 3.9, "at": rnd([[GX, 0, GZ - 6.4], [GX, 0, GZ + 6.4]])})
X0, X1, Z0, Z1 = min(p[0] for p in WL + AREA) - 6, max(p[0] for p in WL + AREA) + 34, min(p[1] for p in WL + AREA) - 6, max(p[1] for p in WL + AREA) + 6
APRON = (-37, -38, 22, 38)                             # the brick apron round the church; red paths from it to the gates and the houses
SK = (W3 + .3, -ZE + .3, E - .3, ZE - .3)               # (no ground under the church)
WAY = (30, 41.5, X1, 47.8); HOLE = (BT[0] - 7.6, BT[1] - 8.6, BT[0] + 7.6, BT[1] + 8.6)
PATHS = [(X0, -3.5, -106, 0.5), (-72, -2, -37, 2), (22, -2, 30, 2), (22, 30, 30, 47.8), (-6, 38, 0, 62), (-66, 38, 22, 42), (-66, -42, 22, -38), (-70, 2, -66, 42), (-70, -42, -66, -2), (30, -2, 34, 41.5), WAY]
BEDS = [(x0, z0, x1, z1) for z0, z1 in ((-7.5, -4.5), (4.5, 7.5)) for x0, x1 in ((-63, -53), (-51, -41))] + [(24.5, z0, 28.5, z0 + 7) for z0 in (4, 13, 22, -11, -20)] + [(-24, 44.5, -10, 47), (4, 44.5, 18, 47), (-40, -47.5, -26, -45), (-22, -47.5, -8, -45), (-4, -47.5, 10, -45)]
slab("grass", "lawn", split(tiles(X0, Z0, X1, Z1, [APRON, *PATHS, HOLE]), 60), -.35, -.02, "THE GROUNDS of the monastery, level here", walked=True)
slab("paving", "yard", split(tiles(*APRON, [SK]), 26), -.35, 0, "the brick apron round the church", walked=True)
seen = []
for k, r in enumerate(PATHS): slab("path", f"path {k + 1}", split(tiles(*r, [HOLE] + PATHS[:k] if k else [HOLE]), 30), -.35, 0, "THE PATHS of red brick" if k == 0 else None, walked=True)
part("path", "bell tower passage floor", {"type": "box", "width": 8.0, "length": 17.4, "height": .35, "walked": True, "at": rnd([bt(-1.9, -.35, 0)])})
for k, r in enumerate(BEDS): box("flowers", f"flower bed {k + 1}", r[2] - r[0], r[3] - r[1], .32, [[(r[0] + r[2]) / 2, -.02, (r[1] + r[3]) / 2]], "FLOWER BEDS along the paths" if k == 0 else None, solid=True)
BE = [[x, 0, z_, y] for x, z_, y in [(x, s * 3.1, 0 if s < 0 else PI) for x in (-60, -48) for s in S2] + [(x, 43.1, PI) for x in (-32, -18, 12)] + [(31.3 - 1.8, z_, -Q) for z_ in (12, 21)]]
part("bench", "benches", Mesh().box(0, 0, 1.8, .5, .4, .47).box(0, -.24, 1.8, .06, .55, .95).box(-.75, 0, .08, .45, 0, .4).box(.75, 0, .08, .45, 0, .4).box(-.75, -.24, .06, .06, .4, .9).box(.75, -.24, .06, .06, .4, .9).part(at=rnd(BE)), "benches")
box("stone", "west step", 1.2, 3.4, .08, [[W3 - 1.0, 0, 0]])
LIME = [(x, 0, s * 11.5) for x in (-45, -53, -61) for s in S2] + [(x, 0, 50.5) for x in (-60, -48, -36, -24, -12, 6, 16)] + [(x, 0, -51) for x in (-58, -46, -34, -22, -10, 2, 14)] + [(-76, 0, z_) for z_ in (-32, 34)] + [(37.5, 0, z_) for z_ in (6, 15, 24)] + [(-100 - 9 * k, 0, s * 9 - 1.5) for k in range(1, 6) for s in S2]
crown = Mesh(); CR = lambda r, x, y, z: crown.lathe([(0, y - r * .8), (r * .75, y - r * .55), (r, y), (r * .85, y + r * .55), (r * .4, y + r * .92), (0, y + r)], 8, x, z, turn=x + z)
for r, x, y, z in ((2.3, 0, 4.6, 0), (1.7, 1.3, 3.7, .5), (1.6, -1.1, 3.9, .9), (1.6, -.3, 3.8, -1.4), (1.7, .2, 6.6, .1), (1.2, .9, 5.9, -.9)): CR(r, x, y, z)
part("lime", "lime crowns", crown.part(at=rnd([x, 0, z_, k * 2.4] for k, (x, _, z_) in enumerate(LIME))), "THE LIMES along the paths"); part("lime", "lime trunks", {"type": "column", "radius": .2, "height": 3.6, "sides": 6, "taper": .7, "at": rnd([*q, 0] for q in LIME)}); plant(D, "broadleaf", [(x, 0, z_) for x, z_ in ((-52, -62), (-14, -66), (8, -60), (-30, 68), (46, -22), (26, 62), (-69, -58), (-84, 50), (-130, 30), (-140, -34))], "chestnut", "the old chestnuts")

# ================================================================ DOORS, AND THE FILE
walls_out()
for k in sorted({d[0] for d in DOORS}):
    L = [d for d in DOORS if d[0] == k]
    A(f"{k} doors", {"type": "marker", "role": "door", "at": rnd(d[1] for d in L), "data": {"w": r4(L[0][2]), "h": r4(L[0][3])}})
low = lambda p: (min(p["verts"][1::3]) if p["type"] == "mesh" else 0) + min((a[1] for a in p.get("at", p.get("place", [])) if isinstance(a, list) and not isinstance(a[1], str)), default=0)
D.build.sort(key=lambda n: (n.startswith(("fresco", "slate", "iconostasis icons", "cornice", "pilasters", "window frame", "stucco", "painted", "blind", "bare", "buttress roofs")), round(low(D.parts[n]), 1) + {"bell Mazepa": 2, "bells": 2, "bell frame": 18.5, "bell floor rail": 18.5, "great chandelier": 50, "candles": 51}.get(n, 0) + 20 * (n == "buttress roofs")))
D.first([n for r in ("grass", "paving", "path", "old floor", "iron") for n in ROLE[r]] + [n for r in ("core wall", "gallery wall", "tower wall", "outer wall") for n in ROLE[r]])
print("main cross", round(TOP, 1), "bell tower", round(BTOP, 1), "pictures", sum(map(len, PAINT.values())), "walls", len(WALLS), "doors", len(DOORS))
SIGN = ["main dome", "main pear dome", "cell pear domes", "side pear domes", "main apse conch", "main apse wall", "iconostasis", "sarcophagus of Yaroslav", "north tower stair", "slate parapet 2.21", "bare masonry 1", "bell tower storey 1", "bell tower dome"]
assert all(n in D.parts for n in SIGN), [n for n in SIGN if n not in D.parts]
D.write("assets/architecture/st-sophia-kyiv.json", "Saint Sophia's Cathedral, Kyiv",
        "SAINT SOPHIA OF KYIV as it stands in the 2020s: the five-aisled, thirteen-domed cathedral of Yaroslav the Wise (first half of the 11th century), its galleries walled and raised, six domes added and all of them given pear-shaped caps in the "
        f"Ukrainian Baroque of 1690-1744. The plan and section after the measured drawings of the Ukrainian Academy of Architecture and of D. Ivanov, the grounds from OpenStreetMap {ATTRIBUTION}. Inside, the U of the galleries on two storeys of arches, reached by the "
        "stairs of the two towers; the Virgin Orans, the Communion of the Apostles and the Fathers in the apse, the Pantocrator in the dome, the saints on the piers, the games in the stair towers -- figures of the project's own, set where the real ones are; the iconostasis' "
        "one tier, Yaroslav's sarcophagus, the iron floor with windows onto the mosaic one. In the yard the bell tower, 76 m. (tools/archgen/st_sophia_kyiv.py)",
        era="1017-1037; 1690-1852", region="Ukraine, Kyiv", signature=SIGN,
        facts={"dome inside": {"parts": ["main dome"], "top": 29.5, "src": "published 28.6-29 m to the zenith from the old floor"}, "bell tower": {"parts": ["bell tower dome lantern"], "top": 76.0, "src": "uk.wikipedia: 76 m"}, "old domes": {"parts": ["cell domes"], "count": 12, "src": "thirteen with the main one"}})
path = os.path.join(ROOT, "assets/architecture/st-sophia-kyiv.json")
text = re.sub(r"\[\s+(-?[\d.][^\[\]{}\"]*?)\s+\]", lambda m: "[" + re.sub(r",\s+", ",", m[1]) + "]", open(path).read()); open(path, "w").write(re.sub(r"(\d)\.0(?=[,\]])", r"\1", text))

# ================================================================ THE FINISH
paint.write(paint.patterns(3.6, 10.2, (2 * OW, OH[1] + .04), 7.8, (11.15, .45)))
WHITE, RELIEF, GREEN = ["#e9e6de", "#e1ddd3", "#efede6", "#d6d2c7"], ["#fbfaf7", "#f4f2ed", "#ffffff", "#ebe8e0"], ["#5f9c78", "#548e6b", "#70ab87", "#467b5b"]
DRY = {"offset": [0, 0]}                               # (a pattern set off is not streaked by the rain: archmat.js footKnown. The limewash is kept fresh)
P = lambda *r, **k: {"parts": [n for q in r for n in ROLE.get(q, [])], **k}
S = lambda n: "painted/sophia " + n
half = math.pi * 3.6
rules = [P("gold", pattern="roofs/gold leaf", palette="gold", _about="gilded"), P("green", pattern="roofs/sheet metal", palette=GREEN, _about="green copper"),
         *[P(f"{q} {k}", pattern=S(f"{q} {k}"), whole=True, align="part", side="in") for q, m in (("saint", 12), ("narrow", 12), ("roundel", 12), ("scene", 9), ("game", 6)) for k in range(1, m + 1)],
         *[P(f"icon {k}", surface="wall", pattern=S(f"icon {k}"), whole=True, align="part") for k in (1, 2)], P("parapet", surface="wall", pattern=S("slate"), whole=True, align="part"), P("slate", "parapet", color="#8d6668", accent="#765355", pat="plaster"),
         P("orans", map="face", offset=[0, r4(-10.2 - sum(OH) / 2)], pattern=S("orans")),
         {"parts": ["main apse wall", "main apse flank"], "side": "in", "above": 10.18, "pattern": "mosaic/gold ground"}, P("verse", map="radial", offset=[0, r4(-3.3 - .225)], pattern=S("inscription")),
         {"parts": ["main apse wall", "main apse flank"], "side": "in", "surface": "wall", "map": "revolve", "count": 2, "offset": [r4(-half / 2), -5.1], "pattern": S("apse"), "_about": "the Communion of the Apostles, the Fathers"},
         {"parts": ["main dome"], "side": "in", "at": [0, 0], "turn": -90, "pattern": S("dome"), "_about": "the Pantocrator"},
         {"parts": ["main drum"], "side": "in", "surface": "wall", "above": CA + 1.2, "below": CA + 7.0, "pattern": S("apostles"), "map": "revolve", "count": 12, "align": "above", "offset": [1.01, 0]},
         {"parts": ["main drum"], "side": "in", "pattern": "mosaic/gold ground"}, P("conch", side="in", pattern="mosaic/gold ground"),
         P("stair", surface="floor", pattern="floors/flagstones", palette=["#9a938a", "#847d74", "#a8a198", "#6f6962"]),
         P("vault", "pendentive", "dome", side="in", pattern=S("vault")), P("fresco", "stair", pattern=S("plaster")),
         P("opus", pattern=S("opus mixtum")), P("iron", surface="floor", pattern=S("iron floor")), P("gallery floor", surface="floor", pattern="floors/opus sectile", palette=["#8a6a62", "#6f5550", "#a58a7a", "#5b5a52"], scale=.7), P("gallery floor", color="#8d6668", accent="#765355", pat="plaster"),
         P("old floor", pattern="floors/cosmati", _about="the 11th century's mosaic floor"), P("solea", surface="floor", pattern="floors/flagstones", palette=["#c9c2b4", "#b3ab9b", "#d6d0c4", "#9d9585"]), P("solea", pattern="stone/marble"),
         P("carved marble", "marble", pattern="stone/marble", palette=["#e4e1da", "#d2cec5", "#efede8", "#b8b4aa"]), P("gilt wood", color="#b98d35", accent="#8a5f22", pat="plaster"), P("brass", color="#a88a45", accent="#7d6430", pat="plaster"), P("bronze", color="#5d5238", accent="#423a28", pat="plaster"),
         P("tower white", surface="floor", side="in", pattern="floors/flagstones", palette=["#8d8880", "#7c7770", "#9b968d", "#6c6861"]), P("tower blue", "tower white", side="in", pattern="stone/plaster", palette=["#e8e3d3", "#ddd7c5", "#f0ecdf", "#cdc6b3"], _about="limewash within"), P("tower blue", pattern="stone/plaster", palette=["#8fbcc0", "#86b3b8", "#99c5c8", "#7ba9ae"], **DRY, _about="the bell tower's turquoise"), P("tower white", pattern="stone/plaster", palette=RELIEF, **DRY),
         *[{"parts": [n], "surface": "wall", "pattern": S("garland"), "scale": sc, "whole": True, "align": "part"} for n, sc in GARL], P("garland", pattern="stone/plaster", palette=RELIEF), P("scrolls", surface="wall", pattern=S("scrollwork"), **DRY),
         P("flowers", pattern=S("flowers")), P("path", surface="floor", pattern="floors/flagstones", palette=["#a8604a", "#9a5341", "#b46d55", "#8a4a3a"], scale=.5), P("bench", color="#5b4634", accent="#453425", pat="plaster"), {"parts": ["lime crowns"], "color": "#6f9440", "accent": "#587a32", "pat": "plaster"}, {"parts": ["lime trunks"], "color": "#5f5042", "accent": "#4a3d32", "pat": "plaster"},
         {"parts": ["lawn"], "color": "#6f8a45", "accent": "#5d763a", "pat": "plaster"}, P("paving", surface="floor", pattern="floors/flagstones", palette=["#a98a72", "#987a64", "#b89a82", "#86695a"], scale=.6),
         {"parts": ["chestnut crowns"], "color": "#557a35", "accent": "#42612a", "pat": "plaster"}, {"parts": ["chestnut trunks"], "color": "#6e5a45", "accent": "#54442f", "pat": "plaster"},
         P("roof", pattern="roofs/sheet metal", palette=GREEN), {"parts": ["Bursa"], "surface": "floor", "pattern": "roofs/sheet metal", "palette": GREEN}, {"surface": "roof", "pattern": "roofs/sheet metal", "palette": GREEN},
         {"side": "in", "surface": "floor", "pattern": S("iron floor")},         {"side": "in", "surface": "wall", "below": 1.05, "pattern": "stone/revetment", "palette": ["#a9a092", "#94897a", "#b8b0a2", "#7f7466"], "_about": "the painted dado"},
         *[{"side": "in", "surface": "wall", "above": y, "below": r4(y + .26), "pattern": S("band"), "align": "above", "_about": "bands of leaves"} for y in (1.05, 7.2, 8.06)],
         {"side": "in", "pattern": S("plaster"), "_about": "the old plaster"},
         P("core wall", "outer wall", "tower wall", "apse", "buttress", surface="wall", below=.85, color="#5a5553", accent="#4a4644", pat="plaster", _about="the dark plinth"),
         {"parts": ["pilasters", "porch pilasters"], "below": .76, "color": "#5a5553", "accent": "#4a4644", "pat": "plaster"}, P("mould", "gable", pattern="stone/plaster", palette=RELIEF, **DRY), {"parts": "kind:glass", "pattern": "glass/quarries", "palette": "grisaille", "opacity": .8, "_about": "small panes"}, {"pattern": "stone/plaster", "palette": WHITE, **DRY, "_about": "limewash"}]
write_json("assets/finishes/st-sophia-kyiv.json", {"name": "Saint Sophia's Cathedral, Kyiv", "building": "architecture/st-sophia-kyiv", "_about": "Saint Sophia of Kyiv (tools/archgen/st_sophia_kyiv.py): white walls, green and gold domes, the old masonry bare in patches; mosaic, fresco, slate and iron within.",
            "stone": {"color": WHITE[0], "accent": WHITE[3], "pat": "plaster"}, "rules": [r for r in rules if r.get("parts", 1)]})
near = lambda k: [[r4(d[1][0]), r4(d[1][2])] for d in DOORS if d[0] == k]
write_json("assets/doors/st-sophia-kyiv.json", {"name": "Saint Sophia's Cathedral, Kyiv: doors", "building": "st-sophia-kyiv", "_about": "the west doors through the porch, the side doors, the plain doors within, the royal doors of gilded silver",
            "doors": [{"markers": True, "style": "tower"}, {"markers": True, "near": near("west"), "style": "baroque"}, {"markers": True, "near": near("side"), "style": "baroque-green"}, {"markers": True, "near": near("royal"), "style": "palace", "color": "#c9a24a", "accent": "#efd478"}, {"markers": True, "near": near("gate"), "style": "gothic"}]})
index_add(("Architecture", "architecture/st-sophia-kyiv"), ("Finishes", "finishes/st-sophia-kyiv"), ("Doors", "doors/st-sophia-kyiv"))
