# CHATEAU DE CHAMBORD (Loir-et-Cher; begun 1519 for Francois I, the keep finished about 1539, the wings to the 1550s,
# the low ranges closed under Louis XIV): a medieval plan -- a square KEEP with a round tower at each corner, set in the
# middle of the north-west side of a walled court with great round towers at its corners -- dressed in the Italian
# Renaissance. Inside the keep every floor is a GREEK CROSS: four vaulted arms (the guard halls) meeting at the DOUBLE-
# HELIX STAIR, and four square apartments (the cantons) in the corners with their round tower rooms. On top, the
# TERRACES -- a walk round the keep's edge and along the cross -- among the "city" of slate roofs, cones, dormers,
# chimneys and stair turrets, round the open LANTERN of the double stair to the fleur-de-lis at 56 m.
#
# SURVEYED (OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0; extract code/tools/archgen/osm/chambord.json, way
# 240990589 "Chateau de Chambord" and the "Petit Canal" 160523970): the whole plan -- turned 41 degrees so the north-west
# front runs along x; circles fitted to the outline's arcs give the keep's towers (centres 44.8 m apart, 10 m radius)
# and the enclosure's six (W and N corners 10 m, the two south ones 10-10.5 m); the keep's front flush with the wings'
# outer face; the north-west wings 7.1 m deep; the side ranges 12.7-13 m, the south range 13 m; the court
# 106 x 69 m; the two stair turrets in the court's north corners (r ~5.9); the south gate 16 m wide; the canal along the
# north-west and north-east fronts, the water at the walls.
# SOURCES for the rest: Wikipedia (fr/en): 56 m to the fleur-de-lis, the lantern 32-34 m over the terraces, the keep
# 44 m square, four vaulted guard halls on each floor forming a cross, four square apartments and four tower apartments
# a floor, the second floor's halls barrel-vaulted with coffers, 77 stairs and 282 chimneys (fireplaces) in all, the
# chapel in the west wing, the royal (Francois I) wing to the north-east, the south towers never carried above the
# ranges; the double stair about 9 m across, two flights round a hollow pierced core rising through three floors to
# the terraces without meeting.
# ESTIMATED: the storeys (7.4, 7.0, 7.0 m), the terrace at 21.8 m, the canton roofs' and cones' pitches, the number and
# places of the chimneys, dormers and turrets (a share of the real ones, set out WITHOUT symmetry as the real roofs are),
# the lantern's stages, the wings' and ranges' heights, the galleries' arches.
# NOT BUILT: the mezzanines (entresols) and the cantons' own service stairs and partitions, the chapel's interior, the
# north-east arm of the canal beyond the court, the Cosson itself, the gardens.
# Frame: x along the north-west front toward the Francois I (north) tower, z into the court (south-east), y up; the
# keep's middle at 0.
#     python3 code/tools/archgen/chambord.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, comp, index_add, FLAT, ROUND, line_wall
from geom import annulus_arcs, along
from stairs import double_helix
from shapes import tent_y_at
from osmplan import Site, ATTRIBUTION

D = Doc()
A = D.add
Q = math.pi / 2
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
P = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
CROSS = {"style": "bars", "cols": 2, "rows": 2, "bar": 0.16}
rad = math.radians
bx = lambda b: math.sin(rad(b))                    # a plan bearing (degrees, atan2(x, z)) as a direction
bz = lambda b: math.cos(rad(b))

# ---------------------------------------------------------------- THE SURVEY: the keep's middle, the frame turned 41 degrees
S = Site("chambord", origin=(47.616243, 1.517021), yaw=41)
OUT = S.find(name="Château de Chambord")[0].rings[0]
OX, OZ = 0.28, 0.35                                 # (the keep's middle in that frame, from the four towers' fitted circles)


def fit(cx, cz):
    """the circle (centre, radius) through the outline's points 7-13 m from a tower's rough centre (Kasa's fit)"""
    pts = [(x - OX, z - OZ) for x, z in OUT if 7 < math.hypot(x - OX - cx, z - OZ - cz) < 13]
    n = len(pts); sx = sum(p[0] for p in pts) / n; sz = sum(p[1] for p in pts) / n
    u = [p[0] - sx for p in pts]; v = [p[1] - sz for p in pts]
    Suu = sum(a * a for a in u); Svv = sum(b * b for b in v); Suv = sum(a * b for a, b in zip(u, v))
    B0 = (sum(a ** 3 for a in u) + sum(a * b * b for a, b in zip(u, v))) / 2
    B1 = (sum(b ** 3 for b in v) + sum(b * a * a for a, b in zip(u, v))) / 2
    det = Suu * Svv - Suv * Suv
    uc, vc = (B0 * Svv - B1 * Suv) / det, (Suu * B1 - Suv * B0) / det
    return uc + sx, vc + sz, math.sqrt(uc * uc + vc * vc + (Suu + Svv) / n)


SURVEY = {k: fit(*c) for k, c in {"keep NW": (-22.4, -22.4), "keep NE": (22.4, -22.4), "keep SW": (-22.4, 22.4), "keep SE": (22.4, 22.4),
                                   "W": (-70.5, -22.4), "N": (65.5, -22.4), "SW": (-69.8, 68.7), "SE": (65.7, 69.4)}.items()}
print("survey:", {k: tuple(round(v, 1) for v in c) for k, c in SURVEY.items()})

# ---------------------------------------------------------------- THE NUMBERS
G = 0.4                                             # the island's top: the court and the keep's ground floor
F = [G, G + 7.0, G + 13.5, G + 21.8]                # the keep's floors and the TERRACE (22.2): the second storey the tallest, for its vaults
FT = F[3]
SL = 0.6                                            # a floor's slab
K, TR, T = 22.4, 10.0, 2.0                          # the keep: half its square (the towers' centres), the towers' radius, its walls
ZF, ZC = -K, -15.35                                 # the north-west front (the keep's face and the wings'), the wings' court face
CN, CW = (65.5, -K), (-70.5, -K)                    # the great corner towers: Francois I's (north) and the chapel's (west)
CSE, CSW = (65.7, 69.4), (-69.8, 68.7)              # the south towers, never carried above the ranges
XNE0, XNE1, XSW0, XSW1 = 50.7, 63.7, -68.0, -55.3   # the side ranges (x): north-east, south-west
ZS0, ZS1 = 54.05, 67.05                             # the south range (z)
ZSPLIT = 9.9                                        # where the tall wings give way to the low ranges on both sides
X0, X1, Z1 = -83.5, 70.0, 82.5                      # the island (the north-west and north-east edges are the canal's)
RH = 6.4                                            # the low ranges' walls
WALK = 3.0                                          # the terrace's walk round the keep's edge
CR0, CR1 = 6.3, K - WALK                            # the canton roofs' squares (each coordinate's span)
SR, SR0, SWELL = 4.2, 1.0, 4.3                      # the double stair: treads' outer radius, the core's, the floors' well
for k, (x, z, r) in SURVEY.items():                 # (the numbers above against the survey: none more than a metre off)
    want = {"keep NW": (-K, -K), "keep NE": (K, -K), "keep SW": (-K, K), "keep SE": (K, K), "W": CW, "N": CN, "SW": CSW, "SE": CSE}[k]
    assert math.hypot(x - want[0], z - want[1]) < 1.0 and abs(r - TR) < 0.6, (k, x, z, r)


def cross_window(at, w=2.2, sill=1.1, spr=5.0, surround=True):
    d = {"at": r4(at), "width": w, "sill": sill, "springing": spr, "head": FLAT, "tracery": CROSS}
    if surround: d["surround"] = {"head": "cornice"}
    return d


def door(at, w=1.6, h=3.0, head=FLAT):
    return {"at": r4(at), "width": w, "sill": 0, "springing": h, "head": head, "glass": False}


# ================================================================ THE ISLAND, THE CANAL, THE BRIDGE
A("platform", {"type": "prism", "plan": {"rect": [X1 - X0, Z1 - ZF]}, "height": r4(G + 3.5), "walked": True, "at": [P((X0 + X1) / 2, -3.5, (ZF + Z1) / 2)]},
  about="the ISLAND the chateau stands on, its scarp down into the canal on the north-west and north-east")
WET = [(-K, ZF), (K, ZF), CW, CN, CSE]
A("tower plinths", {"type": "column", "radius": 10.6, "height": r4(G + 3.5), "taper": 0.95, "sides": 32, "at": [P(x, -3.5, z) for x, z in WET]},
  about="the towers standing in the canal: their battered feet")
SHORE = [(-80.0, -44.0), (86.0, -44.0), (86.0, 88.0), (X1, 88.0), (X1, ZF), (-80.0, ZF)]
PCX, PCZ = 3.0, 22.0
# THE BRIDGE from the keep's north door over the canal
BW, BZ1 = 7.0, -46.5
A("north bridge", {"type": "wall", "width": r4(BZ1 * -1 + ZF), "height": r4(G + 3.5), "thickness": BW, "walked": True,
                   "tiers": [{"openings": [{"at": r4(a), "width": 4.2, "sill": 0, "springing": 1.0, "head": ROUND, "glass": False} for a in (-6.4, 0.0, 6.4)]}],
                   "at": [P(-BW / 2, -3.5, (ZF + BZ1) / 2, -Q)]},
  about="the BRIDGE from the keep's north door over the canal: three arches")
A("north bridge parapets", box(0.45, r4(-BZ1 + ZF), 1.0, [P(s * (BW / 2 - 0.225), G, (ZF + BZ1) / 2) for s in (-1, 1)]))

# ================================================================ THE KEEP
# its walls: three storeys of cross windows; doors at the ends of the north-west and south-east arms; a door into each
# tower room from its canton (faces 1 and 3: +x and -x)
def keep_face(f):
    tiers = []
    for k in range(3):
        h = F[k + 1] - F[k] if k < 2 else FT - SL - F[2]
        ops = []
        mid = door(0, 2.6, 4.2, ROUND) if (k == 0 and f in (0, 2)) else cross_window(0, 2.4, 1.1, 4.8 if k < 2 else 5.2)
        ops = [cross_window(-9.1, 2.2, 1.1, 4.8 if k < 2 else 5.2), mid, cross_window(9.1, 2.2, 1.1, 4.8 if k < 2 else 5.2)]
        if f in (1, 3): ops = [door(-17.6, 1.4, 2.8)] + ops + [door(17.6, 1.4, 2.8)]
        tiers.append({"h": r4(h), "openings": ops} if k < 2 else {"openings": ops})
    return tiers
A("keep", {"type": "enclosure", "plan": {"rect": [2 * K, 2 * K]}, "thickness": T, "height": r4(FT - SL - G), "interior": r4(FT - G), "glass": True,
           "tiers": keep_face(0), "faces": {str(f): keep_face(f) for f in range(4)}, "at": [P(0, G, 0)]},
  about="the KEEP: 44.8 m square between its towers' centres, three storeys of cross windows; doors to the bridge and to the court")
# the facades' order: pilasters between the bays, string courses at the floors, the cornice under the terrace's balustrade
U = 12.4                                            # (each face shows from -U to U between the towers)
pil, belt, corn = [], [], []
for f, yaw in ((0, 0), (1, Q), (2, 0), (3, Q)):
    sgn = 1 if f in (0, 1) else -1
    for u in (-10.9, -7.3, -4.55, -1.75, 1.75, 4.55, 7.3, 10.9):
        x, z = (u, sgn * (K + 0.12)) if f in (0, 2) else (sgn * (K + 0.12), u)
        pil.append(P(x, G, z, yaw))
    for y in (F[1] - 0.35, F[2] - 0.35):
        belt.append(P(0, y, sgn * (K + 0.15), 0) if f in (0, 2) else P(sgn * (K + 0.15), y, 0, Q))
    corn.append(P(0, FT - SL, sgn * (K + 0.25), 0) if f in (0, 2) else P(sgn * (K + 0.25), FT - SL, 0, Q))
A("keep pilasters", box(0.7, 0.24, FT - SL - G, pil), about="the pilasters framing the bays")
A("keep belts", box(2 * U, 0.3, 0.4, belt), about="the string courses at the floors")
A("keep cornice", box(2 * U, 0.5, SL, corn), about="the cornice under the terrace")

# THE FLOORS: slabs at the first and second floors and the TERRACE over all, each with the stair's well
A("keep floors", {"type": "prism", "plan": {"rect": [r4(2 * (K - T) + 0.6), r4(2 * (K - T) + 0.6)], "well": {"radius": SWELL, "sides": 32}}, "height": SL, "railing": False,
                  "at": [P(0, F[1] - SL, 0), P(0, F[2] - SL, 0)]},
  about="the FLOORS of the first and second storeys, the stair's well through them")
A("terrace", {"type": "prism", "plan": {"rect": [2 * K, 2 * K], "well": {"radius": SWELL, "sides": 32}}, "height": SL, "walked": True, "railing": False, "at": [P(0, FT - SL, 0)]},
  about="the TERRACE: the keep's roof, walked round its edge and along the cross")
# THE CROSS: each arm between two walls 1 m thick, 9.6 m clear; the walls set out as a pinwheel so the crossing's four
# corners close once; a door from each arm into each of its two cantons
ARMS = [(0.0, 1.0), (1.0, 0.0), (0.0, -1.0), (-1.0, 0.0)]
AW = 4.8                                            # half an arm's clear width
SE_ = K - T + 0.3                                   # (the walls run 0.3 into the outer walls)
for k in range(3):
    h = F[k + 1] - SL - F[k]
    for side, s0 in (("a", AW), ("b", AW + 1.0)):
        walls = []
        for ex, ez in ARMS:
            nx, nz = (-ez, ex) if side == "a" else (ez, -ex)
            a = (ex * s0 + nx * (AW + 0.5), ez * s0 + nz * (AW + 0.5)); b = (ex * SE_ + nx * (AW + 0.5), ez * SE_ + nz * (AW + 0.5))
            walls.append((a, b))
        for i, (a, b) in enumerate(walls):
            dq = (a[0] + (b[0] - a[0]) * (13.0 - s0) / (SE_ - s0), a[1] + (b[1] - a[1]) * (13.0 - s0) / (SE_ - s0))
            line_wall(A, f"arm wall {k}{side}{i}", a, b, 1.0, r4(F[k]), r4(h), [{"openings": [door(along(a, b, dq), 1.6, 2.7)]}],
                      about="the CROSS: the walls between the arms (the guard halls) and the cantons (the apartments), a door into each" if (k, side, i) == (0, "a", 0) else None)
# the second floor's arms: barrel vaults with coffers (the salamanders' and the F's)
VS = FT - SL + 0.3 - 0.3 - AW - F[2]                # (the vaults' springing over the floor: their backs 0.3 into the terrace's slab)
assert VS > 2.8, VS                                 # (over the doors into the cantons)
A("coffered vaults", {"type": "coffered-barrel", "radius": AW, "thickness": 0.3, "length": r4(SE_ - AW - 1.0 + 0.3), "nu": 5, "nv": 5, "ku": 1, "depth": 0.12,
                      "at": [P(ex * (AW + 1.0 + SE_ + 0.3) / 2, F[2] + VS, ez * (AW + 1.0 + SE_ + 0.3) / 2, Q if ex else 0) for ex, ez in ARMS]},
  about="the second floor's four arms under barrel vaults of coffers")
# the TOWER ROOMS: each tower a ring of 24 bays of which the 18 outside the keep's square are built; its room a
# three-quarter round entered from the canton through the keep's wall
def outward(c):
    q = math.degrees(math.atan2(-c[0], -c[1]))      # (the bearing toward the keep's middle)
    return [k for k in range(24) if abs(((15 * k + 7.5 - q) + 180) % 360 - 180) > 45]
ring = lambda rO, rI, h, at, place, **kw: {"type": "ring", "count": 24, "rOuter": rO, "rInner": rI, "height": r4(h), "turn": 0.5, "at": at, "place": place, **kw}
KT = [(sx * K, sz * K) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]   # NW (front left), NE (front right), SE, SW
WINJ = {0: [1, 4, 7, 10, 16], 1: [1, 7, 10, 13, 16], 2: [1, 4, 7, 10, 13, 16], 3: [1, 4, 7, 10, 13, 16]}   # (j: the outward bays, in turn)
DOORJ = {0: 13, 1: 4}                               # (the front towers' doors into the wings' galleries)
for i, c in enumerate(KT):
    out = outward(c)
    win = [out[j] for j in WINJ[i]]
    doors = [out[DOORJ[i]]] if i in DOORJ else []
    blind = [k for k in out if k not in win and k not in doors]
    nm = f"keep tower {i + 1}"
    for k in range(3):
        y0, h = F[k], (F[k + 1] - F[k]) if k < 2 else FT - F[2]
        A(f"{nm} windows {k}", ring(TR, TR - T, h, win, [P(c[0], y0, c[1])], glass=True,
                                    opening={"width": 2.0, "sill": 1.1, "springing": 4.6 if k < 2 else 5.2, "head": FLAT, "tracery": CROSS}),
          about="the keep's ROUND TOWERS: rings of bays round their rooms, a cross window in every third" if (i, k) == (0, 0) else None)
        A(f"{nm} blind {k}", ring(TR, TR - T, h, blind, [P(c[0], y0, c[1])], solid=True))
        if doors:
            A(f"{nm} door {k}", ring(TR, TR - T, h, doors, [P(c[0], y0, c[1])], glass=False, opening={"width": 1.5, "sill": 0, "springing": 2.8, "head": FLAT}),
              about="a door from the tower room into the wing's gallery" if (i, k) == (0, 0) else None)
    A(f"{nm} belts", {**ring(TR + 0.15, TR - 0.1, 0.4, sorted({k // 2 for k in out}), [P(c[0], F[1] - 0.35, c[1]), P(c[0], F[2] - 0.35, c[1])], solid=True), "count": 12})
    q = math.degrees(math.atan2(-c[0], -c[1]))
    arc = [q + 45 - 2 + (270 + 4) * j / 22 for j in range(23)]
    room = [[r4(8.15 * bx(b)), r4(8.15 * bz(b))] for b in arc] + [[r4(0.4 * bx(q)), r4(0.4 * bz(q))]]
    A(f"{nm} floors", {"type": "prism", "plan": {"points": room}, "height": SL, "at": [P(c[0], F[1] - SL, c[1]), P(c[0], F[2] - SL, c[1])]},
      about="the tower rooms' floors (three-quarter rounds against the keep's walls)" if i == 0 else None)
    A(f"{nm} top", {"type": "prism", "plan": {"points": room}, "height": SL, "flatRoof": True, "at": [P(c[0], FT - SL, c[1])]})
    A(f"{nm} room", {"type": "interior", "plan": {"points": room}, "height": r4(FT - G), "at": [P(c[0], G, c[1])]})

# ================================================================ THE DOUBLE-HELIX STAIR
DH = double_helix(F, SR, SR0, a0=110.0, landing=40.0)
for f, k, d in DH["parts"]:
    A(f"stair {'AB'[f]}{k}", d, about=("the DOUBLE-HELIX STAIR: two flights round one hollow core, half a turn apart -- one person going up and "
                                      "another coming down see each other through the core and never meet; each flight a whole turn a storey, a landing at "
                                      "every floor and at the terrace") if (f, k) == (0, 0) else None)
EXITS = DH["exits"]                                 # (A's landings open toward +x, B's toward -x)
A("stair core", {"type": "enclosure", "plan": {"sides": 12, "radius": r4(SR0 / math.cos(math.pi / 12))}, "thickness": 0.22, "height": r4(FT + 9.5 - G), "glass": False,
                 "interior": False,
                 "tiers": [{"h": r4(F[k + 1] - F[k]), "openings": []} for k in range(3)] + [{"openings": []}],
                 "faces": {str(f): [{"h": r4(F[k + 1] - F[k]), "openings": [{"at": 0, "width": 0.3, "sill": 2.0, "springing": 3.6, "head": FLAT}]} for k in range(3)] +
                                   [{"openings": [{"at": 0, "width": 0.3, "sill": 2.0, "springing": 3.6, "head": FLAT}]}] for f in range(0, 12, 2)},
                 "at": [P(0, G, 0)]},
  about="the stair's hollow CORE, pierced all the way up so the two flights see each other")
CAGE = [22.5 + 45 * j for j in range(8)]
A("stair cage piers", {"type": "column", "radius": 0.3, "height": r4(F[1] - SL - F[0]), "sides": 8, "at": [P(4.75 * bx(b), F[0], 4.75 * bz(b)) for b in CAGE]},
  about="the cage's piers round the stair, carrying the floors' well")
A("stair cage piers above", {"type": "column", "radius": 0.3, "height": r4(F[2] - SL - F[1]), "sides": 8,
                             "at": [P(4.75 * bx(b), F[k], 4.75 * bz(b)) for k in (1, 2) for b in CAGE]})
for j, pts in enumerate(annulus_arcs(SWELL + 0.05, SWELL + 0.3, gaps=[(rad(90 - e), 3.0) for e in EXITS], n=32)):
    A(f"stair balustrade {j}", {"type": "prism", "plan": {"points": pts}, "height": 1.0, "at": [P(0, F[k], 0) for k in range(4)]},
      about="the balustrade round the stair's well, open where each flight lands" if j == 0 else None)

# the stair goes on as ONE spiral from the terrace up inside the lantern (its treads a ring of blocks round the core: seen,
# not a way up -- it ends under the upper lantern)
L1R, L1H, L2R, L2H = 5.6, 9.5, 3.8, 7.5            # (the lantern's stages: radius and height)
LN = 46
LT = [(EXITS[0] + 10 + 450 * j / LN, FT + (L1H - 0.6) * (j + 1) / LN) for j in range(LN)]
A("lantern stair", box(0.6, SR - SR0 + 0.1, 0.3, [P((SR0 - 0.1 + SR) / 2 * bx(b), y - 0.3, (SR0 - 0.1 + SR) / 2 * bz(b), rad(b)) for b, y in LT], cantilever=True),
  about="the stair carried on as a single spiral inside the lantern, up to the upper lantern")
# ================================================================ THE TERRACE AND THE ROOFSCAPE
A("terrace balustrade", {"type": "wall", "width": r4(2 * U), "height": 1.1, "thickness": 0.35,
                         "tiers": [{"openings": {"every": 1.9, "width": 1.2, "sill": 0.3, "springing": 0.8, "head": FLAT, "glass": False}}],
                         "at": [P(0, FT, K, 0), P(K, FT, 0, Q), P(0, FT, -K, math.pi), P(-K, FT, 0, -Q)]},
  about="the pierced BALUSTRADE along the terrace's edge")
# the cantons' pavilion roofs
CC = (CR0 + CR1) / 2; CW_ = CR1 - CR0
CANT = [(sx * CC, sz * CC) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
A("canton roofs", {"type": "roof", "form": "hip", "width": r4(CW_), "length": r4(CW_ - 2.0), "pitch": 60, "overhang": 0.3, "at": [P(x, FT, z) for x, z in CANT]},
  about="the steep slate PAVILION ROOFS over the four cantons, rising from the terrace")
# the towers' cones, their cornices, the lanterns on their tips
CONE_R, CONE_H = TR + 0.6, 13.5
A("tower cornices", {"type": "prism", "plan": {"sides": 32, "radius": TR + 0.35}, "height": 0.6, "flatRoof": True, "at": [P(x, FT, z) for x, z in KT]},
  about="the towers' cornices")
A("tower cones", {"type": "dome", "radius": CONE_R, "thickness": 0, "sides": 32, "head": {"profile": "trigonal", "rise": CONE_H}, "at": [P(x, FT + 0.6, z) for x, z in KT]},
  about="the keep towers' slate CONES")
LR = 1.25
ly = FT + 0.6 + tent_y_at(CONE_R, CONE_H, LR + 0.25)
A("cone lanterns", {"type": "enclosure", "plan": {"sides": 6, "radius": LR}, "thickness": 0.25, "height": 3.2, "interior": False, "glass": False,
                    "openings": [{"at": 0, "width": 0.5, "sill": 0.6, "springing": 2.4, "head": FLAT}], "at": [P(x, ly, z) for x, z in KT]},
  about="the open LANTERNS on the cones' tips")
A("cone lantern caps", {"type": "dome", "radius": LR + 0.15, "thickness": 0, "sides": 6, "head": {"profile": "onion", "bulge": 1.15, "neck": 0.5},
                        "at": [P(x, ly + 3.2, z) for x, z in KT]})
# THE LANTERN of the double stair: its open stage round the stair's head, flyers to eight piers, the upper lantern, the
# cupola, the little lantern and the fleur-de-lis at 56 m
side1 = 2 * L1R * math.sin(math.pi / 8)
A("lantern", {"type": "enclosure", "plan": {"sides": 8, "radius": L1R}, "thickness": 0.55, "height": L1H, "interior": False, "glass": False,
              "tiers": [{"h": 7.2, "openings": [{"at": 0, "width": r4(side1 - 1.2), "sill": 0, "springing": 5.4, "head": ROUND}]},
                        {"openings": [{"at": 0, "width": 1.2, "sill": 0.5, "springing": 1.3, "head": ROUND}]}],
              "at": [P(0, FT, 0, 0)]},
  about="the LANTERN's open stage round the stair's head: eight great arches onto the terrace, small ones over them")
A("lantern pilasters", {"type": "column", "radius": 0.42, "sides": 4, "height": L1H, "at": [P(L1R * bx(22.5 + 45 * j), FT, L1R * bz(22.5 + 45 * j), rad(45 * j)) for j in range(8)]})
A("lantern cornice", {"type": "prism", "plan": {"sides": 8, "radius": L1R + 0.35}, "height": 0.6, "flatRoof": True, "at": [P(0, FT + L1H, 0)]})
FLY = [22.5 + 45 * j for j in range(8)]
PR = 9.2
A("lantern buttress piers", box(0.9, 0.9, 6.5, [P(PR * bx(b), FT, PR * bz(b), rad(b)) for b in FLY]),
  about="eight piers on the terrace, the lantern's FLYING BUTTRESSES leaping from them")
A("lantern buttress candelabra", {"type": "pinnacle", "w": 0.9, "h": 1.0, "s": 2.2, "sides": 4, "at": [P(PR * bx(b), FT + 6.5, PR * bz(b), rad(b)) for b in FLY]})
A("lantern flyers", {"type": "flyer", "span": r4(PR - 0.45 - L1R - 0.05), "low": 3.6, "high": 6.4, "top0": 6.3, "top1": 8.4, "width": 0.55,
                     "at": [P((PR - 0.45) * bx(b), FT, (PR - 0.45) * bz(b), rad(b + 90)) for b in FLY]})
y2 = FT + L1H + 0.6
A("upper lantern", {"type": "enclosure", "plan": {"sides": 8, "radius": L2R}, "thickness": 0.4, "height": L2H, "interior": False, "glass": False,
                    "openings": [{"at": 0, "width": 1.5, "sill": 1.0, "springing": 4.6, "head": ROUND}], "at": [P(0, y2, 0)]},
  about="the upper lantern, arched all round")
A("upper lantern candelabra", {"type": "pinnacle", "w": 0.6, "h": 1.6, "s": 2.6, "sides": 4,
                               "at": [P((L1R - 0.1) * bx(22.5 + 45 * j), y2, (L1R - 0.1) * bz(22.5 + 45 * j)) for j in range(8)]},
  about="candelabra round its foot, on the stage below")
A("upper lantern cornice", {"type": "prism", "plan": {"sides": 8, "radius": L2R + 0.3}, "height": 0.5, "flatRoof": True, "at": [P(0, y2 + L2H, 0)]})
y3 = y2 + L2H + 0.5
CUP = 3.9
A("cupola", {"type": "dome", "radius": CUP, "thickness": 0, "sides": 8, "head": {"profile": "semicircular"}, "at": [P(0, y3, 0)]}, about="the CUPOLA")
y4 = y3 + math.sqrt(CUP * CUP - 1.1 * 1.1) - 0.2
A("little lantern", {"type": "enclosure", "plan": {"sides": 8, "radius": 1.1}, "thickness": 0.2, "height": 2.8, "interior": False, "glass": False,
                     "openings": [{"at": 0, "width": 0.45, "sill": 0.3, "springing": 2.0, "head": ROUND}], "at": [P(0, y4, 0)]})
A("little lantern cap", {"type": "dome", "radius": 1.3, "thickness": 0, "sides": 8, "head": {"profile": "bell", "waist": 0.78, "lift": 1.0}, "at": [P(0, y4 + 2.8, 0)]})
y5 = y4 + 2.8 + 1.3 * 1.78 - 0.1
FDL_H = 2.6
y6 = 56.0 - FDL_H
A("lantern spike", {"type": "column", "radius": 0.16, "height": r4(y6 - y5 + 0.2), "sides": 8, "taper": 0.5, "at": [P(0, y5, 0)]})
FDL = [(0, 2.6), (0.3, 2.2), (0.35, 1.7), (0.2, 1.25), (0.55, 1.35), (0.85, 1.7), (0.95, 2.0), (1.05, 1.6), (0.95, 1.2), (0.6, 0.95), (0.3, 0.9),
       (0.3, 0.75), (0.55, 0.75), (0.55, 0.55), (0.25, 0.55), (0.35, 0.0)]
FDL = FDL + [(-x, y) for x, y in reversed(FDL[1:])]
FDL = [p for p in FDL if not (p[0] == 0 and p[1] == 0)]
fl = [[r4(x * 0.85), r4(y)] for x, y in FDL[:16]] + [[-0.3, 0.0]] + [[r4(x * 0.85), r4(y)] for x, y in FDL[16:]]
A("fleur-de-lis", {"type": "screen", "outline": fl, "t": 0.14, "at": [P(0, y6, 0.07), P(-0.07, y6, 0, Q)]},
  about="the FLEUR-DE-LIS crowning the lantern at 56 m")

# THE CHIMNEYS: pilastered stacks with inlaid black slate (lozenges and discs), a cornice and a little lead cap; on the
# towers' wall heads against the cones, at the cantons' corners, on the wings -- set out without symmetry
CH_T, CH_S = [], []                                 # (tall: from the terrace or a wall head; short: on the wings)
for i, (x, z) in enumerate(KT):
    q = math.degrees(math.atan2(-x, -z)) + 180      # (the tower's outward bearing)
    for d in ((-62, 0, 38, 95) if i % 2 else (-95, -30, 62)):
        CH_T.append(P(x + 8.9 * bx(q + d), FT + 0.6, z + 8.9 * bz(q + d), rad(q + d)))
for i, (x, z) in enumerate(CANT):
    sx, sz = (1 if x > 0 else -1), (1 if z > 0 else -1)
    pts = [(CR0 + 0.9, CR0 + 0.9), (CR0 + 0.9, CR1 - 3.4), (CR1 - 3.4, CR0 + 0.9), (CC, CR0 + 0.9), (CR0 + 0.9, CC + 2.2)]
    for j in ((0, 1, 2), (0, 3, 1), (2, 4, 0), (1, 3))[i]:
        u, v = pts[j]
        CH_T.append(P(sx * u, FT, sz * v, Q if j % 2 else 0))
CHH = {"tall": 12.5, "short": 7.0}


def chimneys(tag, places, h):
    """one kind of stack at many places: every piece a part of its own, each with all the places (instanced)"""
    xf = lambda p, dx, dy, dz, dyaw=0.0: P(p[0] + dx * math.cos(p[3]) + dz * math.sin(p[3]), p[1] + dy, p[2] - dx * math.sin(p[3]) + dz * math.cos(p[3]), p[3] + dyaw)
    A(f"{tag} chimneys", box(1.5, 1.0, h, places),
      about="the CHIMNEYS: pilastered stacks of tuffeau inlaid with black slate, a cornice and a lead cap (282 fireplaces in all)" if tag == "tall" else None)
    A(f"{tag} chimney pilasters", box(0.26, 1.24, h, [xf(p, s * 0.62, 0, 0) for p in places for s in (-1, 1)]))
    lz = [[0, -0.42], [0.42, 0], [0, 0.42], [-0.42, 0]]
    disc = [[r4(0.28 * math.sin(2 * math.pi * k / 6)), r4(0.28 * math.cos(2 * math.pi * k / 6))] for k in range(6)]
    A(f"{tag} chimney lozenges", {"type": "screen", "outline": [[a, r4(b + 0.42)] for a, b in lz], "t": 0.04,
                                  "at": [xf(p, 0, h * 0.62, s * 0.54, 0 if s > 0 else math.pi) for p in places for s in (-1, 1)]},
      about="the inlaid slate LOZENGES" if tag == "tall" else None)
    A(f"{tag} chimney discs", {"type": "screen", "outline": [[a, r4(b + 0.28)] for a, b in disc], "t": 0.04,
                               "at": [xf(p, 0, h * 0.62 - 1.1, s * 0.54, 0 if s > 0 else math.pi) for p in places for s in (-1, 1)]},
      about="...and DISCS" if tag == "tall" else None)
    if tag == "tall":   # (the tall stacks: pilaster strips on their broad faces, a second row of inlays under the first)
        A("tall chimney pilaster capitals", box(0.4, 1.4, 0.3, [xf(p, s * 0.62, y, 0) for p in places for s in (-1, 1) for y in (h - 0.3,)]),
          about="the tall stacks' pilasters given capitals")
        A("tall chimney string", box(1.6, 1.1, 0.16, [xf(p, 0, h * 0.3 + 1.75, 0) for p in places]))
        A("tall chimney lozenges low", {"type": "screen", "outline": [[a, r4(b + 0.42)] for a, b in lz], "t": 0.04,
                                        "at": [xf(p, 0, h * 0.3, s * 0.54, 0 if s > 0 else math.pi) for p in places for s in (-1, 1)]})
    A(f"{tag} chimney cornices", box(1.95, 1.45, 0.35, [xf(p, 0, h, 0) for p in places]))
    A(f"{tag} chimney caps", {"type": "pinnacle", "w": 1.3, "h": 0.5, "s": 1.1, "sides": 4, "at": [xf(p, 0, h + 0.35, 0) for p in places]})


# THE DORMERS: on the cantons' eaves facing the walks and on the towers' wall heads before the cones
DP = {"W": 2.8, "H": 3.9, "GH": 3.0, "D": 2.0, "winW": 1.4, "RW": 3.4, "RL": 2.6, "P": 70}
dorm = []
for i, (x, z) in enumerate(CANT):
    sx, sz = (1 if x > 0 else -1), (1 if z > 0 else -1)
    dorm += [P(sx * CR1, FT, sz * (CC - 1.5 + i), Q * sx), P(sx * (CC + 1.0 - i), FT, sz * CR1, 0 if sz > 0 else math.pi),
             P(sx * CR0, FT, sz * (CC + 0.5), -Q * sx if i % 2 else -Q * sx)]
for i, (x, z) in enumerate(KT):
    q = math.degrees(math.atan2(-x, -z)) + 180
    for d in ((-30, 30) if i % 2 else (0,)) + (((-78,) if i in (0, 2) else (78,))):
        dorm.append(P(x + (TR - 0.2) * bx(q + d), FT + 0.6, z + (TR - 0.2) * bz(q + d), rad(q + d)))
A("keep dormers", comp("components/loire-dormer", DP, dorm), about="the LUCARNES: carved stone frontispieces before the slate, on the cantons' eaves and at the cones' feet")
# THE STAIR TURRETS: the cantons' service stairs come up through the roofs as little domed turrets
TUR = [(7.7, 17.2), (17.2, -7.7), (-7.7, -17.2), (-17.2, 7.7)]
A("stair turrets", {"type": "enclosure", "plan": {"sides": 8, "radius": 1.6}, "thickness": 0.3, "height": 6.4, "interior": False, "glass": True,
                    "openings": [], "faces": {str(f): [{"openings": [{"at": 0, "width": 0.55, "sill": 3.4, "springing": 5.2, "head": ROUND}]}] for f in (1, 3, 5, 7)},
                    "at": [P(x, FT, z, rad(22.5)) for x, z in TUR]},
  about="the STAIR TURRETS: the service stairs' heads, a few of the 77 stairs")
A("stair turret cornices", {"type": "prism", "plan": {"sides": 8, "radius": 1.85}, "height": 0.35, "flatRoof": True, "at": [P(x, FT + 6.4, z, rad(22.5)) for x, z in TUR]})
A("stair turret domes", {"type": "dome", "radius": 1.75, "thickness": 0, "sides": 8, "head": {"profile": "onion", "bulge": 1.1, "neck": 0.6},
                         "at": [P(x, FT + 6.75, z, rad(22.5)) for x, z in TUR]})
A("canton finials", {"type": "pinnacle", "w": 0.5, "h": 1.2, "s": 2.4, "sides": 8, "at": [P(x, FT + (CW_ - 2.0) / 2 * math.tan(rad(60)) - 0.4, z) for x, z in CANT]},
  about="the finials crowning the pavilion roofs")

# ================================================================ THE NORTH-WEST WINGS (the galleries)
SRAD = 5.9                                         # the corner stairs' radius (the survey's arcs)


def gallery_wing(nm, xa, sgn, stair_x):
    """a wing of the north-west front from the keep's tower to the corner stair: three storeys outside, open arcades (the galleries) on the court side at the ground and first floors, the keep
    towers' doors into each storey"""
    xb = stair_x - sgn * SRAD
    L, cx, Dz = abs(xb - xa), (xa + xb) / 2, ZC - ZF
    n = int(L // 4.2)
    arc = lambda sill, spr, w: [{"at": r4(-L / 2 + (j + 0.5) * L / n), "width": w, "sill": sill, "springing": spr, "head": ROUND, "glass": False} for j in range(n)]
    win = lambda spr: [cross_window(-L / 2 + (j + 0.5) * L / n * 2, 2.0, 1.1, spr, False) for j in range(n // 2)]
    out = [{"h": r4(F[1] - G), "openings": win(4.8)}, {"h": r4(F[2] - F[1]), "openings": win(4.6)}, {"openings": win(5.0)}]
    zd = ZF + TR * math.cos(rad(67.5))              # (the keep tower's door into each storey: its bay's middle, 67.5 degrees round)
    dd = [door(sgn * (zd - (ZF + ZC) / 2), 1.5, 2.8)]
    end = [{"h": r4(F[1] - G), "openings": dd}, {"h": r4(F[2] - F[1]), "openings": dd}, {"openings": dd}]
    court = [{"h": r4(F[1] - G), "openings": arc(0, 3.4, 2.9)}, {"h": r4(F[2] - F[1]), "openings": arc(1.0, 3.6, 2.9)}, {"openings": win(5.0)}]
    A(nm, {"type": "enclosure", "plan": {"rect": [r4(L), r4(Dz)]}, "thickness": 0.9, "height": r4(FT - SL - G), "interior": r4(FT - G), "glass": True,
           "tiers": out, "faces": {"0": court, "2": out, ("3" if sgn > 0 else "1"): end, ("1" if sgn > 0 else "3"): []}, "at": [P(cx, G, (ZF + ZC) / 2)]},
      about="the NORTH-WEST WINGS: the front carried on to the corner towers, the court side two storeys of open GALLERIES" if sgn > 0 else None)
    fx0, fx1 = min(xa, xb) + 0.6, max(xa, xb) - 0.6
    A(f"{nm} floors", {"type": "prism", "plan": {"rect": [r4(fx1 - fx0), r4(Dz - 1.2)]}, "height": SL,
                       "at": [P((fx0 + fx1) / 2, F[1] - SL, (ZF + ZC) / 2), P((fx0 + fx1) / 2, F[2] - SL, (ZF + ZC) / 2)]},
      about="the galleries' floors, as far as the corner stair" if sgn > 0 else None)
    A(f"{nm} top", {"type": "prism", "plan": {"rect": [r4(L), r4(Dz)]}, "height": SL, "flatRoof": True, "at": [P(cx, FT - SL, (ZF + ZC) / 2)]})
    A(f"{nm} cornice", box(L, Dz + 0.5, 0.5, [P(cx, FT - SL, (ZF + ZC) / 2)]))
    A(f"{nm} roof", {"type": "roof", "form": "hip", "width": r4(Dz + 0.4), "length": r4(L + 0.4), "pitch": 58, "overhang": 0.25, "at": [P(cx, FT, (ZF + ZC) / 2, Q)]})
    # the corner behind the stair: the wing and the side wing's mass round the stair's three-quarter round, flat-topped
    # under the stair's crown and the corner tower's cone
    xo = XNE1 if sgn > 0 else XSW0
    arc_ = [(stair_x + sgn * (SRAD + 0.05) * bx(b), ZC + (SRAD + 0.05) * bz(b)) for b in range(0, 271, 15)]
    pts = [(xb, ZF), (xo, ZF), (xo, ZC + SRAD), *arc_]
    pts = [[r4(x - stair_x), r4(z - ZC)] for x, z in pts]
    A(f"{nm} corner", {"type": "prism", "plan": {"points": pts}, "height": r4(FT - G + 0.3), "flatRoof": True, "at": [P(stair_x, G - 0.3, ZC)]},
      about="the wings' corner round the back of the corner stair" if sgn > 0 else None)
    fw = [P(xb + sgn * u, F[k] + 1.1, ZF - 0.02, math.pi) for u in (2.6, 7.2) for k in range(3)]
    A(f"{nm} corner windows", box(2.0, 0.16, 3.6, fw))
    A(f"{nm} corner window mullions", box(0.2, 0.26, 3.6, fw))
    A(f"{nm} corner window transoms", box(2.0, 0.26, 0.2, [P(w[0], w[1] + 2.2, w[2], w[3]) for w in fw]))
    m = max(2, int(L // 7.5))
    A(f"{nm} dormers", comp("components/loire-dormer", {**DP, "W": 2.4, "H": 3.2, "GH": 2.4, "D": 1.8, "RW": 3.0, "RL": 2.2},
                            [P(cx - L / 2 + (j + 0.5) * L / m, FT, ZF, math.pi) for j in range(m)] + [P(cx - L / 2 + (j + 0.5) * L / m + 1.2, FT, ZC, 0) for j in range(m)]))
    return [P(cx - L / 2 + 3.0 + (L - 6.0) * f, FT, (ZF + ZC) / 2 + 0.6 * (1 if f > .5 else -1)) for f in (0.15, 0.62)] + \
           [P(xb + sgn * (2 * SRAD + 1.6), FT, ZF + 1.4, 0)]


CH_S += gallery_wing("north-east wing", K + TR - 1.4, 1, XNE0)
CH_S += gallery_wing("north-west wing", -(K + TR - 1.4), -1, XSW1)

# ================================================================ THE CORNER TOWERS, THE SIDE WINGS, THE RANGES
def corner_tower(nm, c, H, cone, about):
    win = [k for k in range(24) if k % 3 == 1]
    blind = [k for k in range(24) if k % 3 != 1]
    for k, (y0, h) in enumerate(((G, F[1] - G), (F[1], F[2] - F[1]), (F[2], H - (F[2] - G)))):
        A(f"{nm} windows {k}", ring(TR, TR - 1.8, h, win, [P(c[0], y0, c[1])], glass=True,
                                    opening={"width": 2.0, "sill": 1.1, "springing": 4.6 if k < 2 else 5.2, "head": FLAT, "tracery": CROSS}),
          about=about if k == 0 else None)
        A(f"{nm} blind {k}", ring(TR, TR - 1.8, h, blind, [P(c[0], y0, c[1])], solid=True))
    A(f"{nm} core", {"type": "prism", "plan": {"sides": 24, "radius": TR - 1.7}, "height": r4(H + 0.3), "flatRoof": True, "at": [P(c[0], G - 0.3, c[1])]})
    A(f"{nm} belts", {**ring(TR + 0.15, TR - 0.1, 0.4, list(range(12)), [P(c[0], F[1] - 0.35, c[1]), P(c[0], F[2] - 0.35, c[1])], solid=True), "count": 12})
    A(f"{nm} cornice", {"type": "prism", "plan": {"sides": 32, "radius": TR + 0.35}, "height": 0.6, "flatRoof": True, "at": [P(c[0], G + H, c[1])]})
    A(f"{nm} cone", {"type": "dome", "radius": CONE_R, "thickness": 0, "sides": 32, "head": {"profile": "trigonal", "rise": cone}, "at": [P(c[0], G + H + 0.6, c[1])]})
    y = G + H + 0.6 + tent_y_at(CONE_R, cone, LR + 0.25)
    A(f"{nm} lantern", {"type": "enclosure", "plan": {"sides": 6, "radius": LR}, "thickness": 0.25, "height": 3.0, "interior": False, "glass": False,
                        "openings": [{"at": 0, "width": 0.5, "sill": 0.6, "springing": 2.3, "head": FLAT}], "at": [P(c[0], y, c[1])]})
    A(f"{nm} lantern cap", {"type": "dome", "radius": LR + 0.15, "thickness": 0, "sides": 6, "head": {"profile": "onion", "bulge": 1.15, "neck": 0.5}, "at": [P(c[0], y + 3.0, c[1])]})
    return G + H


TOPN = corner_tower("francois i tower", CN, FT - G, 14.0, "the great CORNER TOWERS: the Tour Francois I (north) and the Tour de la Chapelle (west)")
TOPW = corner_tower("chapel tower", CW, FT - G, 9.5, None)
for c, top, ds in ((CN, TOPN, (-20, 40, 100, 160)), (CW, TOPW, (-160, -100, -40, 25))):
    A(f"{'francois i' if c == CN else 'chapel'} tower dormers", comp("components/loire-dormer", DP, [P(c[0] + (TR - 0.2) * bx(180 + d), top + 0.6, c[1] + (TR - 0.2) * bz(180 + d), rad(180 + d)) for d in ds]))
    CH_T += [P(c[0] + 8.9 * bx(180 + d + 30), top + 0.6, c[1] + 8.9 * bz(180 + d + 30), rad(180 + d + 30)) for d in ds[:3]]


def block(nm, x0, x1, z0, z1, H, court_face, tiers_out, tiers_court, roof, about=None, roof_z0=None, **kw):
    """a range on a rectangle: its court face's openings, the others', a door or two from the court"""
    L, Dz = x1 - x0, z1 - z0
    faces = {str(f): (tiers_court if f == court_face else tiers_out)(L if f in (0, 2) else Dz) for f in range(4)}
    A(nm, {"type": "enclosure", "plan": {"rect": [r4(L), r4(Dz)]}, "thickness": 0.9, "height": r4(H), "interior": r4(H), "glass": True,
           "tiers": faces["0"], "faces": faces, "at": [P((x0 + x1) / 2, G, (z0 + z1) / 2)], **kw}, about=about)
    z0 = z0 if roof_z0 is None else roof_z0; Dz = z1 - z0
    A(f"{nm} roof", {**roof, "width": r4((L if L < Dz else Dz) + 0.5), "length": r4((Dz if L < Dz else L) + 0.5),
                     "at": [P((x0 + x1) / 2, G + H, (z0 + z1) / 2, 0 if L < Dz else Q)]})


def windows(L, every, spr=5.0, sill=1.1, w=2.0, doors=(), skip_ends=1.5):
    n = max(1, int((L - 2 * skip_ends) // every))
    out = []
    for j in range(n):
        u = -L / 2 + skip_ends + (j + 0.5) * (L - 2 * skip_ends) / n
        if any(abs(u - d) < 2.2 for d in doors): continue
        out.append(cross_window(u, w, sill, spr, False))
    return out + [door(d, 1.8, 3.2) for d in doors]


TALL = lambda L, doors=(): [{"h": r4(F[1] - G), "openings": windows(L, 5.2, 4.8, doors=doors)}, {"h": r4(F[2] - F[1]), "openings": windows(L, 5.2, 4.6)}, {"openings": windows(L, 5.2, 5.0)}]
HIP = {"type": "roof", "form": "hip", "pitch": 58, "overhang": 0.25}
MANS = {"type": "roof", "form": "mansard", "lowerPitch": 66, "breakH": 3.6, "pitch": 20, "overhang": 0.25}
# the royal wing (north-east) and the chapel wing (south-west): three storeys, the chapel's tall arched windows
block("royal wing", XNE0, XNE1, ZC + SRAD, ZSPLIT, FT - SL - G, 3, TALL, lambda L: TALL(L, doors=(0.0,)), HIP,
      about="the ROYAL WING (Francois I's apartments) on the north-east side, and the CHAPEL WING opposite")
CHAP = lambda L: [{"h": 2.2, "openings": [door(0.0, 2.2, 1.9)]}, {"openings": [{"at": r4(u), "width": 2.4, "sill": 1.0, "springing": 13.0, "head": ROUND, "tracery": {"style": "bars", "cols": 2, "rows": 4, "bar": 0.16}}
                                                             for u in (-6.0, -2.0, 2.0, 6.0)]}]
block("chapel wing", XSW0, XSW1, ZC + SRAD, ZSPLIT - 0.3, FT - SL - G, 1, TALL, CHAP, HIP)
for nm, x0, x1, z0, z1 in (("royal wing", XNE0, XNE1, ZC + SRAD, ZSPLIT), ("chapel wing", XSW0, XSW1, ZC + SRAD, ZSPLIT - 0.3)):
    A(f"{nm} top", {"type": "prism", "plan": {"rect": [r4(x1 - x0), r4(z1 - z0)]}, "height": SL, "flatRoof": True, "at": [P((x0 + x1) / 2, FT - SL, (z0 + z1) / 2)]})
    A(f"{nm} dormers", comp("components/loire-dormer", {**DP, "W": 2.4, "H": 3.2, "GH": 2.4, "D": 1.8, "RW": 3.0, "RL": 2.2},
                            [P(x1 if x0 > 0 else x0, FT - SL, z0 + (z1 - z0) * f, Q if x0 > 0 else -Q) for f in (0.3, 0.7)] +
                            [P(x0 if x0 > 0 else x1, FT - SL, z0 + (z1 - z0) * f, -Q if x0 > 0 else Q) for f in (0.5,)]))
    CH_S += [P((x0 + x1) / 2, FT - SL + 0.0, z0 + (z1 - z0) * f, Q) for f in (0.25, 0.8)]
# the corner stairs in the court's north corners: Francois I's open spiral (east) and its fellow (west)
WS = {"R": SRAD, "t": 0.45, "H": r4(FT - G), "footH": 3.0, "stageH": 4.4, "capRise": 7.5, "finial": 1.6, "eye": 0.7, "pier": 0.45, "arch": "semicircular",
      "spread": 0, "rise": 0.3, "parapet": 1.0, "band": 0.5, "footSill": 0.5, "climb": 0, "turns": 4, "gableH": 2.2}
A("francois i stair", comp("components/wendelstein", WS, [P(XNE0, G, ZC, -math.pi / 4)]),
  about="the FRANCOIS I STAIR: an open spiral in its loggia in the court's north-east corner, where the royal wing meets the gallery")
A("chapel stair", comp("components/wendelstein", WS, [P(XSW1, G, ZC, math.pi / 4)]), about="its fellow at the chapel's corner")
# the low ranges round the rest of the court (closed under Louis XIV: one storey under a broken roof)
LOW = lambda L, doors=(): [{"openings": windows(L, 5.6, 4.6, 1.2, 1.8, doors=doors)}]
GX0, GX1 = -9.0, 7.0
for nm, x0, x1, z0, z1, cf, dd in (("north-east range", XNE0, XNE1, ZSPLIT, ZS0, 3, (-10.0, 12.0)), ("south-west range", XSW0, XSW1, ZSPLIT - 0.3, ZS0, 1, (-10.0, 12.0)),
                                    ("south range east", GX1, XNE1, ZS0, ZS1, 2, (20.0,)), ("south range west", XSW0, GX0, ZS0, ZS1, 2, (-20.0,))):
    L = (x1 - x0) if cf in (0, 2) else (z1 - z0)
    block(nm, x0, x1, z0, z1, RH, cf, LOW, lambda L, dd=dd: LOW(L, doors=dd), MANS,
          about="the LOW RANGES closing the court, one storey under a broken (mansard) roof" if nm == "north-east range" else None)
A("range dormers", comp("components/oculus-dormer", {}, [P(XNE0, G + RH, z, -Q) for z in (20.0, 40.0)] + [P(XSW1, G + RH, z, Q) for z in (20.0, 40.0)] +
                        [P(x, G + RH, ZS0, math.pi) for x in (-44.0, -26.0, 24.0, 42.0)]),
  about="the ranges' small dormers")
# the south gate (the Porte Royale): a pavilion through the south range
GH_ = 12.6
A("gate", {"type": "enclosure", "plan": {"rect": [r4(GX1 - GX0), r4(ZS1 - ZS0 + 1.0)]}, "thickness": 1.2, "height": GH_, "interior": GH_, "glass": True,
           "tiers": [{"h": 6.6, "openings": []}, {"openings": [cross_window(0, 2.2, 1.2, 4.4)]}],
           "faces": {"0": [{"h": 6.6, "openings": [door(0, 4.6, 4.0, ROUND)]}, {"openings": [cross_window(-4.0, 2.0, 1.2, 4.4), cross_window(4.0, 2.0, 1.2, 4.4)]}],
                     "2": [{"h": 6.6, "openings": [door(0, 4.6, 4.0, ROUND)]}, {"openings": [cross_window(-4.0, 2.0, 1.2, 4.4), cross_window(4.0, 2.0, 1.2, 4.4)]}]},
           "at": [P((GX0 + GX1) / 2, G, (ZS0 + ZS1) / 2)]}, about="the south GATE (the Porte Royale): a pavilion over the carriage arch")
A("gate roof", {"type": "roof", "form": "hip", "width": r4(GX1 - GX0 + 0.5), "length": r4(ZS1 - ZS0 + 1.5), "pitch": 60, "overhang": 0.25, "at": [P((GX0 + GX1) / 2, G + GH_, (ZS0 + ZS1) / 2)]})
# the south towers: carried no higher than the ranges, under low cones
for k, c in enumerate((CSE, CSW)):
    A(f"south tower {k + 1}", {"type": "column", "radius": TR, "height": r4(RH + 1.4), "sides": 32, "at": [P(c[0], G, c[1])]},
      about="the SOUTH TOWERS, never carried above the ranges" if k == 0 else None)
    A(f"south tower {k + 1} cornice", {"type": "prism", "plan": {"sides": 32, "radius": TR + 0.3}, "height": 0.5, "flatRoof": True, "at": [P(c[0], G + RH + 1.4, c[1])]})
    A(f"south tower {k + 1} roof", {"type": "dome", "radius": TR + 0.5, "thickness": 0, "sides": 32, "head": {"profile": "trigonal", "rise": 5.5}, "at": [P(c[0], G + RH + 1.9, c[1])]})
sw = []
for c in (CSE, CSW):
    q = math.degrees(math.atan2(c[0], c[1] - 30))
    for d in (-60, -20, 20, 60):
        b = q + d
        sw.append(P(c[0] + (TR + 0.02) * bx(b), G + 2.2, c[1] + (TR + 0.02) * bz(b), rad(b)))
A("south tower windows", box(1.8, 0.16, 3.2, sw), about="their windows")
A("south tower window mullions", box(0.2, 0.26, 3.2, sw))
A("south tower window transoms", box(1.8, 0.26, 0.2, [P(w[0], w[1] + 2.0, w[2], w[3]) for w in sw]))

chimneys("tall", CH_T, CHH["tall"])
chimneys("short", CH_S, CHH["short"])

D.first(["platform"])
ABOUT = (f"CHATEAU DE CHAMBORD (1519-1550s; on OpenStreetMap's plan, {ATTRIBUTION}; x along the north-west front, "
         "z into the court): the square KEEP with its four round TOWERS in the middle of the north-west front, three storeys of cross windows between "
         "pilasters; inside, on every floor, the GREEK CROSS of four guard halls (the second floor's under coffered barrels) round the DOUBLE-HELIX "
         "STAIR -- two flights round one hollow core that never meet -- and the four cantons with their tower rooms; on top the TERRACE, its walk "
         "round the edge and along the cross, among the cantons' pavilion roofs, the towers' cones with their lanterns, the lucarnes, the "
         "chimneys inlaid with slate and the stair turrets, round the open LANTERN with its flyers, cupola and fleur-de-lis at 56 m; the "
         "north-west WINGS with their court galleries to the great CORNER TOWERS (Francois I's, the chapel's), the royal and chapel wings, "
         "the Francois I stair, the low RANGES, the south GATE and the south towers; the canal at the north-west and north-east walls, "
         "the bridge to the keep's north door. White tuffeau, blue-black slate. (code/tools/archgen/chambord.py)")
D.write("assets/architecture/chambord.json", name="Chateau de Chambord", about=ABOUT, params={"detail": 4}, railing={"type": "stone"}, era="1550-today", region="France",
        site={"moat": {"pool": True, "hw": 83.0, "hd": 66.0, "w": 0, "depth": 3.0, "surface": -0.5, "x": PCX, "z": PCZ,
                       "shore": [[r4(x - PCX), r4(z - PCZ)] for x, z in SHORE]}},
        facts={"lantern": {"parts": ["fleur-de-lis"], "top": 56.0, "src": "Wikipedia"},
               "keep": {"parts": ["keep"], "length": 44.8, "src": "OSM way 240990589 (towers' fitted centres)"},
               "enclosure": {"length": 156.0, "src": "OSM way 240990589"}},
        signature=["keep", "keep tower 1 windows 0", "stair A0", "lantern", "fleur-de-lis", "tower cones", "tall chimneys", "keep dormers",
                   "terrace", "canton roofs", "francois i stair", "francois i tower windows 0"])

SLATE = ["canton roofs", "tower cones", "cone lantern caps", "stair turret domes", "cupola", "little lantern cap"] + \
        [n for n in D.parts if n.endswith((" cone", " lantern cap", " roof"))] + ["south tower 1 roof", "south tower 2 roof"]
rules = [
    {"parts": "kind:glass", "pattern": "glass/quarries", "palette": "grisaille", "map": "opening"},
    {"parts": ["tall chimney lozenges", "tall chimney discs", "tall chimney lozenges low", "short chimney lozenges", "short chimney discs"], "color": "#2b3036", "accent": "#1c2024",
     "_about": "the inlaid black slate"},
    {"parts": ["tall chimney caps", "short chimney caps", "lantern spike", "canton finials"], "pattern": "roofs/sheet metal", "palette": "lead", "_about": "lead caps and finials"},
    {"parts": ["fleur-de-lis"], "pattern": "roofs/sheet metal", "palette": "lead"},
    {"surface": "roof", "pattern": "roofs/slate", "palette": "slate", "_about": "the blue-black slate"},
    {"parts": sorted(set(SLATE)), "pattern": "roofs/slate", "palette": "slate"},
    {"parts": ["south tower windows"], "color": "#2e3236", "accent": "#1e2226", "_about": "the windows' glass, dark"},
    {"parts": ["platform"], "surface": "floor", "pattern": "stone/sand", "palette": "loire-gravel", "_about": "the court's sandy gravel"},
    {"parts": ["terrace"], "surface": "floor", "pattern": "floors/flagstones", "palette": "tuffeau", "_about": "the terrace's stone"},
    {"surface": "floor", "pattern": "floors/flagstones", "palette": "tuffeau"},
    {"pattern": "stone/ashlar fine", "palette": "tuffeau", "_about": "white tuffeau of the Loire"}]
write_json("assets/finishes/chambord.json", {"name": "Chateau de Chambord", "building": "architecture/chambord",
           "_about": "Chambord (written by code/tools/archgen/chambord.py): white tuffeau walls, blue-black slate cones and roofs, black slate inlays, lead caps.",
           "stone": {"color": "#ece4d0", "accent": "#c8bea6", "pat": "ashlar"}, "rules": rules})
print("chambord index", "added" if index_add(("Architecture", "architecture/chambord"), ("Finishes", "finishes/chambord")) else "unchanged")
print("exits", EXITS, "steps", DH["steps"])
