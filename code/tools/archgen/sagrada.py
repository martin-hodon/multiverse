# THE SAGRADA FAMILIA (Basilica de la Sagrada Familia, Barcelona; Antoni Gaudi 1883-1926, building to this day) AS IT
# STANDS IN 2026: the year the TOWER OF JESUS CHRIST was topped out (structure complete 20 February 2026, its cross in
# place, blessed 10 June 2026 on the centenary of Gaudi's death) -- 172.5 m, the tallest church tower in the world.
#
# THE FRAME: x EAST-NORTH-EAST, z SOUTH-SOUTH-EAST, y up; the crossing (the Jesus tower's axis) at the origin, the
# street at y 0. The church's axis is turned 44 degrees in the Eixample grid; here it is laid on the axes (OSM, yaw
# 44): the GLORY facade (the main front, unfinished) to +z on Carrer de Mallorca, the APSE to -z on Carrer de Provenca,
# the NATIVITY facade (1894-1930, Gaudi's own) to +x on Carrer de la Marina with the Placa de Gaudi and its pond
# beyond, the PASSION facade (1954-1976, Subirachs's sculpture 1987-2005) to -x on Carrer de Sardenya.
#
# SOURCED -- OpenStreetMap (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/sagrada-familia.json, its 3D
# building parts): every tower's centre -- the Nativity's four on x 34 at z -15.3/-7.8/7.5/14.8, the Passion's on x
# -36.3 at z -13.6/-6.5/7.6/14.7, the Evangelists' on the diagonals 15.5 m out (Matthew and John to the Glory side,
# Mark and Luke to the apse's), Mary's 23 m out over the apse, Jesus's on the crossing; the body's outline (the nave
# 45 m wide to the Glory front at z 52.5, the apse round to z -45), the West Sacristy (2016) at the Sardenya/Provenca
# corner, the cloister wing south of the Passion (16 m), the Escoles (the schools, 1909) on the Sardenya/Mallorca
# corner, the Placa de Gaudi's pond and gardens. en.wikipedia (Sagrada Familia): the nave 90 m long and 45 m wide in
# five aisles on a 7.5 m grid, the transept 60 m long in three, the central nave's vault 45 m, the side aisles' 30 m,
# the crossing's 60 m (the apse's 75 m); the towers: Nativity Matthias 98, Jude 107, Simon 107, Barnabas 98; Passion
# James the Lesser 107, Bartholomew 112, Thomas 112, Philip 107; the four Evangelists 135 m, the Virgin Mary 138 m with
# its 7.5 m twelve-pointed star (lit 8 December 2021), Jesus Christ 172.5 m with its 17 m four-armed cross 13.5 m
# across; the crossing's four porphyry columns; the Glory front unfinished in 2026 (licence to go on with it, its
# great stair over Carrer de Mallorca still in negotiation).
# ESTIMATED (from photographs): the towers' feet (square, joined in pairs at the foot, round from about a third of
# their height), their finials (a fifth), the facades' depth (8 m) and portals, the shafts of the crossing towers and
# where their white ceramic crowns begin, the outer walls (30 m) and the clerestory (to 45 m), the roofs' pitch, the
# platform the church stands on (1.2 m over the street), the Glory's portico columns (four stumps, cast to 18 m, a
# crane over them: ASSUMED -- the portico's actual 2026 state is not published in detail).
# SIMPLIFIED: the apse's vault 45 m (not 75: Mary's tower is solid over it); the hyperboloid vaults as flat ceilings,
# each branch of the tree columns opening into a hyperboloid flare under it and a golden skylight between; the
# hyperboloid windows as concave funnels round round lights; the Nativity's sculpture by its gables, the cypress, the
# drips of stone and a few figures; the Passion's by its leaning bone columns, the portico, the crown of bones and the
# pediment; the Evangelists' symbols by the statues to hand (an angel, a couchant lion, a modelled ox, a phoenix for
# the eagle); the cloister only where it is built (the Passion's south wing and its north wing to the sacristy, the
# Nativity's south wing), the East Sacristy not built.
#
# Writes assets/architecture/sagrada-familia.json and assets/finishes/sagrada-familia.json, and (under the lock every
# generator takes, /home/martin/store/apps/multiverse/temp/index.lock) adds both to assets/index.json (Architecture, Finishes).
#     python3 code/tools/archgen/sagrada.py
import os, json, math, sys, fcntl, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, horn_loft, r4, Q, write_json, ROOT, tiles, split, plant
from gaudi import (bell_tower, crossing_tower, balls, sphere_sections, place_local, tree_column, hyperboloid_window, round_opening,
                   ellipsoid_sections)
from geom import inside
from statuary import statue
from osmplan import Site, ATTRIBUTION

D = Doc()
add = D.add
PI = math.pi
POINT = lambda s: {"profile": "pointed", "spread": s}      # Gaudi's catenary arch, as near as two centres draw it
OSM = Site("sagrada-familia", origin=(41.4035895, 2.1743494), yaw=44)

G = 7.5                                     # the column grid
FL = 1.2                                    # the platform the church stands on: its floor over the street
WALL_H, DECK = 30.0, 1.0                    # the outer walls (the aisles' vaults); the deck over the aisles
CL_H = 14.0                                 # the clerestory over the deck
Y_DECK = FL + WALL_H + DECK                 # where the clerestory and the Evangelists stand
Y_CL = Y_DECK + CL_H + 0.8                  # the clerestory's slab top (the central nave's vault 45 m under it)
LN_H = 14.2                                 # the crossing's lantern over that (its vault at 60)
Y_LN = Y_CL + LN_H + 1.0
T = 1.2                                     # the walls

def ccw(pts):
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return [[r4(x), r4(z)] for x, z in (list(reversed(pts)) if a > 0 else pts)]

def dedup(P):
    return [p for i, p in enumerate(P) if i == 0 or math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) > 0.01]

AZ = -22.5                                  # the apse's centre (Mary's tower over it: OSM -23.3)
def arc(cx, cz, r, n, t0=0.0, t1=PI):
    """points on the north (-z) half circle from +x round to -x"""
    return [(cx + r * math.cos(t0 + (t1 - t0) * k / n), cz - r * math.sin(t0 + (t1 - t0) * k / n)) for k in range(n + 1)]

# ---------------------------------------------------------------- the site: streets, the block, the Placa de Gaudi
BX0, BX1, BZ0, BZ1 = -63.5, 49.8, -57.0, 56.3                 # the church's Eixample block (113.3 m, its xamfrans cut)
BC = 10.6
BLOCK = [(BX0 + BC, BZ0), (BX1 - BC, BZ0), (BX1, BZ0 + BC), (BX1, BZ1 - BC), (BX1 - BC, BZ1), (BX0 + BC, BZ1), (BX0, BZ1 - BC), (BX0, BZ0 + BC)]
add("streets", {"type": "prism", "plan": {"points": ccw([(-100.0, -80.0), (192.0, -80.0), (192.0, 80.0), (-100.0, 80.0)])}, "height": 0.02,
                "at": [[0, -0.02, 0, 0]], "walked": True},
    "the streets round the block -- Mallorca (south), Provenca (north), Sardenya (west), Marina (east) -- and the Placa de Gaudi's beyond")
add("platform", {"type": "prism", "plan": {"points": ccw(BLOCK)}, "height": FL, "walked": True, "at": [[0, 0, 0, 0]]},
    "the block the temple stands on, its forecourts paved 1.2 m over the street (the city falls toward the sea, the Glory side lowest)")
# the flights up from the streets: the Nativity's from Marina, the Passion's from Sardenya, the Glory's great stair begun
FLT = lambda w, x, z, yaw: {"type": "flight", "width": w, "run": 0.34, "steps": 6, "base": 0, "top": FL, "landing": 0, "railing": False, "at": [[x, 0, z, yaw]]}
add("nativity steps", FLT(22.0, BX1 + 6 * 0.34, 0.0, PI), "the steps up from Carrer de la Marina to the Nativity's forecourt")
add("passion steps", FLT(26.0, BX0 - 6 * 0.34, 0.0, 0.0), "the steps up from Carrer de Sardenya to the Passion's portico")
add("glory steps", FLT(30.0, 0.0, BZ1 + 6 * 0.34, Q), "the GLORY's great stair, begun: its first flight down to Carrer de Mallorca (the rest, a bridge over the street, waits on the city)")
add("north steps", FLT(10.0, -40.0, BZ0 - 6 * 0.34, -Q), "steps from Carrer de Provenca to the cloister's walk")
# the Placa de Gaudi across Marina: lawns, its pond, its trees
PZ = 133.3                                  # (the next block's centre, one Eixample pitch on)
PG = [(x + PZ, z) for x, z in BLOCK]
add("placa de gaudi", {"type": "prism", "plan": {"points": ccw(PG)}, "height": 0.15, "walked": True, "at": [[0, 0, 0, 0]]},
    "the PLACA DE GAUDI, the square across Carrer de la Marina, its paths gravel")
gards = [f for f in OSM.find(leisure="garden") if 80 < f.centre[0] < 185 and abs(f.centre[1]) < 58 and f.area > 300]
for k, f in enumerate(gards):
    add(f"placa lawn {k + 1}", {"type": "prism", "plan": {"points": ccw(dedup([(p[0], p[1]) for p in f.outer]))}, "height": 0.1, "at": [[0, 0.15, 0, 0]]},
        "its lawns and beds (OSM)" if k == 0 else None)
pond = OSM.find(natural="water")[0]
PONDP = ccw(dedup([(p[0], p[1]) for p in pond.outer]))
add("pond kerb", {"type": "prism", "plan": {"points": PONDP}, "height": 0.3, "at": [[0, 0, 0, 0]]}, "the pond's stone kerb ...")
add("pond", {"type": "prism", "plan": {"points": ccw([(r4(123.1 + (x - 123.1) * 0.97), r4(0.1 + (z - 0.1) * 0.95)) for x, z in PONDP])}, "height": 0.05, "at": [[0, 0.3, 0, 0]]},
    "... and THE POND, where the Nativity facade and its towers stand on the water in every photograph from the east (OSM)")
rng = random.Random(1883)
trees = []
for k in range(26):
    a = 2 * PI * k / 26; x = 123.0 + 38.0 * math.cos(a) + rng.uniform(-3, 3); z = 0.0 + 45.0 * math.sin(a) + rng.uniform(-3, 3)
    if abs(z) < 26: continue                                    # (the view across the pond kept open)
    trees.append((r4(x), 0.15, r4(z)))
plant(D, "broadleaf", trees, name="plane trees", about="the plane trees round the Placa de Gaudi")

# ---------------------------------------------------------------- the body: nave, transept, apse
NZ1, TX = 52.5, 30.0                        # the Glory front; the transept's ends
BODY = ccw(dedup([(-22.5, NZ1), (22.5, NZ1), (22.5, 15.0), (TX, 15.0), (TX, -15.0), (22.5, -15.0)] + arc(0.0, AZ, 22.5, 7)
                 + [(-22.5, -15.0), (-TX, -15.0), (-TX, 15.0), (-22.5, 15.0)]))
def outward(poly, i):
    """face i's midpoint, its unit direction, its length and its outward normal"""
    (x0, z0), (x1, z1) = poly[i], poly[(i + 1) % len(poly)]
    L = math.hypot(x1 - x0, z1 - z0); tx, tz = (x1 - x0) / L, (z1 - z0) / L; mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    n = (tz, -tx)
    if inside(mx + n[0] * 0.5, mz + n[1] * 0.5, poly): n = (-n[0], -n[1])
    return (mx, mz), (tx, tz), L, n

def lancets(L, n):
    """a bay's pair of tall parabolic lights, every bay"""
    out = []
    for i in range(n):
        c = (i + 0.5) * L / n - L / 2
        out += [{"at": r4(c + s * 1.35), "width": 1.7, "sill": 3.0, "springing": 9.6, "head": POINT(1.25)} for s in (-1, 1)]
    return out

faces, FUN_B, FUN_S = {}, [], []
for i in range(len(BODY)):
    (mx, mz), (tx, tz), L, n = outward(BODY, i)
    nb = max(1, round(L / G)); yaw = math.atan2(n[0], n[1])
    lower, upper = lancets(L, nb), []
    for b in range(nb):
        c = (b + 0.5) * L / nb - L / 2
        upper += [round_opening(c, 7.6, 1.5)] + [round_opening(c + s * 2.55, 3.6, 0.75) for s in (-1, 1)]
        FUN_B.append([mx + tx * c, FL + 14.0 + 7.6, mz + tz * c, yaw])
        FUN_S += [[mx + tx * (c + s * 2.55), FL + 14.0 + 3.6, mz + tz * (c + s * 2.55), yaw] for s in (-1, 1)]
    if mz < -15.01 and math.hypot(mx, mz - AZ) > 20.0:           # the apse's chapels (Gaudi's own, 1890s, neo-Gothic): pointed lights
        upper = []; FUN_B[-nb:] = []; FUN_S[-2 * nb:] = []
        for b in range(nb):
            c = (b + 0.5) * L / nb - L / 2
            upper += [{"at": r4(c + s * 1.45), "width": 1.9, "sill": 2.0, "springing": 10.5, "head": POINT(1.6)} for s in (-1, 1)]
    if abs(abs(mx) - TX) < 0.1:                                 # the transept's ends (the upper lights behind the facades left out)
        upper = []; FUN_B[-nb:] = []; FUN_S[-2 * nb:] = []
        lower = [{"at": 0, "width": 6.0, "sill": 0, "springing": 7.8, "head": POINT(1.4), "glass": False}] + \
                ([{"at": s * 11.3, "width": 3.0, "sill": 0, "springing": 7.0, "head": POINT(1.4), "glass": False} for s in (-1, 1)] if mx < 0 else [])
    if abs(mz - NZ1) < 0.1:                                     # the Glory front: its seven doors, the Lord's Prayer's in the middle
        lower = [{"at": s * 6.3, "width": 3.0, "sill": 0, "springing": 6.0, "head": POINT(1.4), "glass": False} for s in (-3, -2, -1, 1, 2, 3)] + \
                [{"at": 0, "width": 4.2, "sill": 0, "springing": 7.0, "head": POINT(1.4), "glass": False}]
    faces[str(i)] = [{"h": 14.0, "openings": lower}, {"h": WALL_H - 14.0, "openings": upper}]
add("body walls", {"type": "enclosure", "plan": {"points": BODY}, "thickness": T, "height": WALL_H, "glass": True, "interior": True,
                   "tiers": [{"h": 14.0, "openings": []}, {"h": WALL_H - 14.0, "openings": []}], "faces": faces, "at": [[0, FL, 0, 0]]},
    "THE OUTER WALLS of the Latin cross (OSM's outline) -- the five-aisled nave 45 m wide, the three-aisled transept 60 m long, the "
    "apse's seven-sided round -- 30 m, in two tiers: below, every bay's pair of tall parabolic lights; above, the HYPERBOLOID windows, a "
    "great round light between two small (the stained glass blue and green to the east, red and orange to the west); the transept's "
    "three portals behind each facade and the Glory front's seven doors")
hyperboloid_window(add, "hyperboloid windows", FUN_B, 2.6, 1.5, 0.75, sides=12, about="THE HYPERBOLOID WINDOWS: every bay's great round light at the neck of a funnel of stone")
hyperboloid_window(add, "hyperboloid windows small", FUN_S, 1.35, 0.75, 0.45, sides=8)

# the deck over the aisles: the BODY less the high middle (the clerestory's inside) -- its pieces
HOLE = 7.5 - T                                              # (the clerestory's walls stand on the deck's edge)
DK = []
DK += split(tiles(-22.5, 15.0, 22.5, NZ1, [(-HOLE, 15.0, HOLE, NZ1 - T)]), 24)
DK += split(tiles(-TX, -15.0, TX, 15.0, [(-TX + T, -HOLE, TX - T, HOLE), (-HOLE, -15.0, HOLE, 15.0)]), 24)
DK += split(tiles(-22.5, AZ, 22.5, -15.0, [(-HOLE, AZ, HOLE, -15.0)]), 24)
for k, (x0, z0, x1, z1) in enumerate(DK):
    add(f"deck {k + 1}" if k else "deck", {"type": "prism", "plan": {"points": ccw([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])}, "height": DECK, "at": [[0, FL + WALL_H, 0, 0]]},
        "the deck over the side aisles: inside their vaults' ceiling at 30 m, outside the aisles' roofs round the clerestory" if not k else None)
RING = ccw(dedup(arc(0.0, AZ, 22.5 - 0.01, 7) + list(reversed(arc(0.0, AZ, HOLE, 5)))))
add("apse deck", {"type": "prism", "plan": {"points": RING}, "height": DECK, "at": [[0, FL + WALL_H, 0, 0]]}, "the deck over the ambulatory")

# the clerestory: the central nave, the transept's middle aisle and the apse's inner round, 14 m over the deck
CLER = ccw(dedup([(-7.5, NZ1), (7.5, NZ1), (7.5, 7.5), (TX, 7.5), (TX, -7.5), (7.5, -7.5), (7.5, AZ)] + arc(0.0, AZ, 7.5, 6)
                 + [(-7.5, AZ), (-7.5, -7.5), (-TX, -7.5), (-TX, 7.5), (-7.5, 7.5)]))
cfaces, CFUN = {}, []
for i in range(len(CLER)):
    (mx, mz), (tx, tz), L, n = outward(CLER, i)
    yaw = math.atan2(n[0], n[1]); lo, hi = [], []
    if L > 5:
        nb = max(1, round(L / G))
        for b in range(nb):
            c = (b + 0.5) * L / nb - L / 2
            hi.append(round_opening(c, 1.6, 1.3)); lo += [{"at": r4(c + s * 1.5), "width": 1.2, "sill": 1.4, "springing": 4.6, "head": POINT(1.25)} for s in (-1, 1)]
            CFUN.append([mx + tx * c, Y_DECK + 8.6, mz + tz * c, yaw])
    cfaces[str(i)] = [{"h": 7.0, "openings": lo}, {"h": CL_H - 7.0, "openings": hi}]
add("clerestory", {"type": "enclosure", "plan": {"points": CLER}, "thickness": T, "height": CL_H, "glass": True, "interior": True,
                   "tiers": [{"h": 7.0, "openings": []}, {"h": CL_H - 7.0, "openings": []}],
                   "faces": cfaces, "at": [[0, Y_DECK, 0, 0]]},
    "the clerestory over the central nave (its vault 45 m), the transept's middle aisle and the apse: a hyperboloid light over two parabolic ones in every bay")
hyperboloid_window(add, "clerestory hyperboloids", CFUN, 2.2, 1.3, 0.6, sides=12)
add("clerestory slab", {"type": "prism", "plan": {"points": CLER, "well": {"radius": 9.0, "sides": 16, "at": [0, 0]}}, "height": 0.8, "railing": False,
                        "at": [[0, Y_DECK + CL_H, 0, 0]]},
    "the slab closing the clerestory, the roofs' and the central towers' bed -- open over the crossing to the lantern")
# the crossing's lantern: the vault at 60 m, the Jesus tower's foot
LANT = {"sides": 16, "radius": 10.4}
add("crossing lantern", {"type": "enclosure", "plan": LANT, "thickness": T, "height": LN_H, "glass": True, "interior": True,
                         "openings": [round_opening(0, 9.0, 1.1)], "at": [[0, Y_CL, 0, 0]]},
    "the crossing's lantern over the slab, the crossing's vault at 60 m inside it, round lights in every face")
add("lantern slab", {"type": "prism", "plan": LANT, "height": 1.0, "at": [[0, Y_CL + LN_H, 0, 0]]}, "its vault and the Jesus tower's bed")
# the roofs: steep and stone over the nave and the transept's arms
add("nave roof", {"type": "roof", "form": "gable", "width": 16.0, "length": r4(NZ1 - 10.4), "pitch": 58, "at": [[0, Y_CL, r4((NZ1 + 10.4) / 2), 0]]},
    "the nave's steep stone roof")
add("transept roofs", {"type": "roof", "form": "gable", "width": 16.0, "length": r4(TX - 10.4), "pitch": 58,
                       "at": [[r4((TX + 10.4) / 2), Y_CL, 0, Q], [r4(-(TX + 10.4) / 2), Y_CL, 0, Q]]}, "the transept arms' roofs")

# ---------------------------------------------------------------- inside: THE FOREST
# Every column branches: the aisles' (to 30 m) at a knot 15 m up into four; the central nave's edge (carrying 30 and
# 45) at 20 m, two branches out to the aisle, two in to the nave's vault and the stem on to the deck; the crossing's
# four of porphyry at 22 m, their long branches up into the lantern's vault at 60.
cA, cA_yaw, cB = [], [], []
for z in (15.0, 22.5, 30.0, 37.5, 45.0):
    for s in (-1, 1):
        cA.append([s * 7.5, FL, z, 0.0 if s > 0 else PI]); cB.append([s * 15.0, FL, z, 0.0])
for s in (-1, 1):
    for x in (15.0, 22.5):
        cA += [[s * x, FL, 7.5, -Q], [s * x, FL, -7.5, Q]]
    cA.append([s * 7.5, FL, -15.0, 0.0 if s > 0 else PI]); cB.append([s * 15.0, FL, -15.0, 0.0])
for k in range(7):
    a = PI * k / 6
    cA.append([r4(7.5 * math.cos(a)), FL, r4(AZ - 7.5 * math.sin(a)), r4(a)])           # (local +x radially out)
for k in range(7):
    a = PI * (k + 0.5) / 7
    cB.append([r4(15.0 * math.cos(a)), FL, r4(AZ - 15.0 * math.sin(a)), 0.0])
OUT2 = [(1, s * 0.55, 3.0, WALL_H - 0.02) for s in (-1, 1)]
tree_column(add, "aisle columns", cB, 15.0, 0.62, [(1, PI / 4 + k * Q, 3.0, WALL_H - 0.02) for k in range(4)], points=8, sides=12, branch_r=0.3,
            crowns=(2.0, 1.45), crown_sides=8,
            about="THE FOREST: Gaudi's branching columns, the side aisles' in Montjuic sandstone -- star-fluted at the foot, drawing round as they rise (the double twist), a knot at 15 m and four branches to the 30 m vault")
tree_column(add, "nave columns", cA, 20.0, 0.8, OUT2 + [(1, PI + s * 0.45, 4.2, WALL_H + DECK + CL_H - 0.02) for s in (-1, 1)], stem=(WALL_H - 20.0, 0.55),
            points=8, sides=12, branch_r=0.34, crowns=(2.2, 1.5), crown_sides=8,
            about="the central nave's columns, granite and basalt: a knot at 20 m, two branches out to the aisles' vault, two in to the nave's at 45 m, the stem on up carrying the clerestory")
XC = [[sx * 7.5, FL, sz * 7.5, math.atan2(-sz, sx)] for sx in (-1, 1) for sz in (-1, 1)]
tree_column(add, "crossing columns", XC, 22.0, 1.05, [(1, s * 0.5, 3.2, WALL_H - 0.02) for s in (-1, 1)] + [(1, PI + s * 0.35, 3.4, Y_CL + LN_H - FL - 0.02) for s in (-1, 0, 1)],
            stem=(WALL_H - 22.0, 0.75), points=12, sides=16, branch_r=0.4, crowns=(2.6, 1.7), crown_sides=10,
            about="the four columns of the crossing, of red Iranian porphyry, under the Evangelists' towers: their long branches up into the lantern's vault at 60 m")
SUNS = [[r4(x), FL + WALL_H - 0.1, r4(z), 0] for z in (18.75, 26.25, 33.75, 41.25, 48.75) for x in (-18.75, -11.25, 11.25, 18.75)]
SUNS += [[r4(x), FL + WALL_H - 0.1, r4(z), 0] for x in (-26.25, -18.75, -11.25, 11.25, 18.75, 26.25) for z in (-11.25, 11.25)]
SUNS_N = [[0, Y_CL - 0.9, r4(z), 0] for z in (11.25, 18.75, 26.25, 33.75, 41.25, 48.75)] + [[r4(x), Y_CL - 0.9, 0, 0] for x in (-26.25, -18.75, -11.25, 11.25, 18.75, 26.25)]
add("ceiling suns", {"type": "column", "radius": 1.3, "height": 0.1, "sides": 14, "at": SUNS},
    "the hyperboloid skylights in the aisles' vaults, gold and green: the light falling through the leaves")
add("nave suns", {"type": "column", "radius": 1.9, "height": 0.1, "sides": 16, "at": SUNS_N}, "the central vaults' skylights")
add("crossing sun", {"type": "column", "radius": 4.0, "height": 0.12, "sides": 24, "at": [[0, Y_CL + LN_H - 0.12, 0, 0]]},
    "the crossing's great skylight at 60 m, gold: the light of the Jesus tower")
add("altar", {"type": "box", "width": 3.0, "length": 1.6, "height": 1.05, "at": [[0, FL, AZ + 1.0, 0]]}, "the high altar of porphyry under the apse ...")
add("baldachin chain", {"type": "column", "radius": 0.06, "height": r4(Y_DECK + CL_H - FL - 13.3), "sides": 6, "at": [[0, FL + 13.3, AZ + 1.0, 0]]},
    "the baldachin's chain, hung from the apse's vault ...")
add("baldachin", {"type": "column", "radius": 2.4, "height": 1.3, "sides": 7, "at": [[0, FL + 12.0, AZ + 1.0, 0]], "cantilever": True},
    "... the heptagonal BALDACHIN hung over the altar, 1.3 m deep, its vine and wheat in gilt ...")
balls(add, "baldachin lamps", [[r4(2.25 * math.cos(2 * PI * (k + 0.5) / 14)), FL + 11.86, r4(AZ + 1.0 + 2.25 * math.sin(2 * PI * (k + 0.5) / 14))] for k in range(14)], 0.14,
      "... a fringe of fifty lamps round its rim (fourteen drawn) ...")
add("crucifix", {"type": "box", "width": 0.16, "length": 0.16, "height": 2.4, "at": [[0, FL + 9.6, AZ + 1.0, 0]]}, "... and the crucifix hanging under it")
add("crucifix bar", {"type": "box", "width": 1.4, "length": 0.16, "height": 0.16, "at": [[0, FL + 11.0, AZ + 1.0, 0]]})
add("baldachin wires", {"type": "column", "radius": 0.03, "height": r4(Y_DECK + CL_H - FL - 13.3), "sides": 4, "at": [[r4(2.2 * math.cos(2 * PI * k / 7)), FL + 13.3, r4(AZ + 1.0 + 2.2 * math.sin(2 * PI * k / 7)), 0] for k in range(7)]},
    "... and its stays")

# ---------------------------------------------------------------- the deck's pinnacles: fruit baskets, wheat
FRUIT_PTS = [(s * 22.5, z) for s in (-1, 1) for z in (18.75, 26.25, 33.75, 41.25, 48.75)] + [(s * 26.25, sz * 15.0) for s in (-1, 1) for sz in (-1, 1)]
pin = lambda h, r: {"type": "loft", "axis": "y", "sides": 8, "smooth": 2,
                    "sections": [{"s": 0, "a": r, "b": r, "n": 3}, {"s": h * 0.5, "a": r * 0.8, "b": r * 0.8, "n": 2.5}, {"s": h, "a": r * 0.5, "b": r * 0.5, "n": 2}]}
add("fruit pinnacles", {**pin(6.0, 1.5), "at": [[x, Y_DECK, z, 0] for x, z in FRUIT_PTS]},
    "the pinnacles on the nave's walls, every bay, each carrying a basket of fruit ...")
FRUITS = ["oranges", "grapes", "lemons", "figs", "pomegranates"]
fruit = {f: [] for f in FRUITS}
for k, (x, z) in enumerate(FRUIT_PTS):
    for j in range(7):
        a = 2 * PI * j / 7 + k; rr = 0.55 if j < 6 else 0
        fruit[FRUITS[(j + k) % 5]].append([x + rr * math.sin(a), Y_DECK + 6.4 + (0.9 if j == 6 else 0), z + rr * math.cos(a)])
for f in FRUITS:
    balls(add, f"fruit {f}", fruit[f], 0.85, "... the fruits of the Spirit in coloured Venetian mosaic, heaped up (oranges, grapes, lemons, figs, pomegranates)")
# the apse's seven chapels, each under a tall spiked pinnacle
APSE_PTS = arc(0.0, AZ, 22.5 - 1.0, 7)[1:-1] + [(21.5, -15.0), (-21.5, -15.0)]
add("apse pinnacles", {"type": "loft", "axis": "y", "sides": 10, "smooth": 2, "at": [[r4(x), Y_DECK, r4(z), 0] for x, z in APSE_PTS],
                       "sections": [{"s": 0, "a": 1.6, "b": 1.6}, {"s": 4, "a": 1.5, "b": 1.5}, {"s": 9, "a": 0.9, "b": 0.9}, {"s": 15, "a": 0.2, "b": 0.2}]},
    "the apse's chapels, each crowned by a spire of stone ears of wheat and lilies")
balls(add, "apse pinnacle tips", [[x, Y_DECK + 15.2, z] for x, z in APSE_PTS], 0.5, "their gilded tips")
WHEAT = [(s * 7.5 + s * -0.6, z) for s in (-1, 1) for z in (15.0, 22.5, 30.0, 37.5, 45.0, 51.9)] + [(x, s * 6.9) for s in (-1, 1) for x in (-22.5, -15.0, 15.0, 22.5)]
add("clerestory pinnacles", {**pin(4.0, 0.7), "at": [[r4(x), Y_CL, r4(z), 0] for x, z in WHEAT]}, "the clerestory's pinnacles ...")
balls(add, "wheat sheaves", [[x, Y_CL + 4.5, z] for x, z in WHEAT], 0.65, "... crowned by sheaves of wheat and bunches of grapes, gilded: the bread and the wine")

# ---------------------------------------------------------------- the facades' massifs
def massif(side, rule, half, depth, H, portals):
    """the facade's foot: a wall `depth` deep before the transept's end (x from TX out), 2 * half wide, H tall, its portals
    [(z, w, springing)] cut through, walkable; an archivolt layer in front with each portal wider (the splay)"""
    x0 = side * TX; X = side * (TX + depth)
    add(f"{rule} massif", {"type": "wall", "width": 2 * half, "height": H, "thickness": depth,
                            "openings": [{"at": r4(half + side * z), "width": w, "sill": 0, "springing": sp, "head": POINT(1.5), "glass": False} for z, w, sp in portals],
                            "at": [[X, FL, 0, side * Q]]},
        f"the {rule.capitalize()} facade's foot, {depth} m deep before the transept's end, the towers rising out of it in pairs: three deep portals cut through it")
    for k, (dz, dw, dsp) in enumerate(((0.0, 1.4, 0.6), (0.0, 2.8, 1.2))):
        add(f"{rule} archivolts {k + 1}", {"type": "wall", "width": 2 * half - 2.0 * (k + 1), "height": H - 1.0 * (k + 1), "thickness": 0.7,
                                           "openings": [{"at": r4(half - (k + 1) + side * z), "width": r4(w + dw), "sill": 0, "springing": r4(sp + dsp), "head": POINT(1.5), "glass": False} for z, w, sp in portals],
                                           "at": [[r4(X + side * 0.7 * (k + 1)), FL, 0, side * Q]]},
            "the portals' splays: archivolt over archivolt stepping out from the doors" if k == 0 else None)
    return X + side * 1.4

# ---------------------------------------------------------------- the NATIVITY facade (east, +x)
# Gaudi's facade (1894-1930): the four towers round almost from the street, in pairs; between the inner pair the
# CHARITY portal, a tall pointed cave 25 m high cut back in six archivolts a metre behind each other to its doors and
# their trumeau; between each pair, HOPE (south) and FAITH (north), the same smaller; over them three steep gables
# flowing up between the towers -- the Charity's to the cypress at 50 m, the others' to about 33 m; stone hanging
# from every archivolt and gable edge like drips and icicles; the figures in the recesses.
NX, NW = 34.0, 6.6                          # the towers' line (OSM); their feet
NT = [[NX, FL, -15.3, Q], [NX, FL, -7.8, Q], [NX, FL, 7.5, Q], [NX, FL, 14.8, Q]]
bell_tower(add, "nativity outer towers", [NT[0], NT[3]], 98.0, NW, base=0.03, crozier_h=0.3, sanctus=0.62,
           about="THE NATIVITY'S BELL TOWERS (1925-1930; Saint Barnabas's the only one Gaudi saw finished): the outer two, Matthias (north) and Barnabas (south), 98 m -- round almost from the street, slotted, perforated as they rise, SANCTUS wound round them")
bell_tower(add, "nativity inner towers", [NT[1], NT[2]], 107.0, NW, base=0.03, crozier_h=0.3, sanctus=0.62, about="the inner two, Jude and Simon, 107 m")
add("nativity wall", {"type": "wall", "width": 36.0, "height": 30.0, "thickness": 4.0,
                      "openings": [{"at": 18.0, "width": 6.0, "sill": 0, "springing": 7.8, "head": POINT(1.4), "glass": False}],
                      "at": [[TX + 4.0, FL, 0, Q]]},
    "the wall behind the towers and portals, the transept's end built up between them")
def arch_y(a, sp, u):
    """a pointed arch's intrados (half-width a, spread sp) over its springing at u from its middle"""
    c = a * sp; return math.sqrt(max(0.0, (a + c) ** 2 - (abs(u) + c) ** 2))
SPR = 2.0                                   # (the archivolts' spread: tall pointed, nearly parabolic)
def portal(rule, zc, half, x_front, n, w0, w1, c0, c1, side=1, about=None):
    """a portal of n archivolts a metre behind each other from x_front in: the front's opening w0 wide reaching c0 over the
    floor, the doors' w1 to c1; each layer a wall `2 half` wide, standing 2.5 m over its own crown. Returns [(x face, a, springing)]"""
    out = []
    for k in range(n):
        t = k / max(1, n - 1); w = w0 + (w1 - w0) * t; crown = c0 + (c1 - c0) * t; a = w / 2
        sp = crown - a * math.sqrt(1 + 2 * SPR); xf = x_front - side * k
        add(f"{rule} {k + 1}", {"type": "wall", "width": r4(2 * half), "height": r4(crown + 2.5), "thickness": 1.0,
                                "openings": [{"at": r4(half), "width": r4(w), "sill": 0, "springing": r4(sp), "head": POINT(SPR), "glass": False}],
                                "at": [[r4(xf), FL, r4(zc), side * Q]]},
            about if k == 0 else None)
        out.append((xf, a, sp, crown))
    return out
CH = portal("nativity charity archivolt", 0.0, 7.65, 41.0, 6, 12.0, 6.2, 25.0, 15.0,
            about="THE CHARITY PORTAL: a pointed cave 25 m high, six archivolts each a metre behind the last, down to the doors and their trumeau")
HZ = {"hope": 11.15, "faith": -11.55}
SIDE = {nm: portal(f"nativity {nm} archivolt", z, 3.6, 41.0, 4, 6.4, 3.4, 17.0, 10.5,
                   about=("the HOPE portal (south) and the FAITH portal (north) between the paired towers, the same smaller, four archivolts deep" if nm == "hope" else None))
        for nm, z in HZ.items()}
add("nativity side doors", {"type": "box", "width": 0.3, "length": 3.6, "height": 10.5, "at": [[36.85, FL, z, 0] for z in HZ.values()]},
    "the bronze doors at the side portals' backs")
add("nativity side fill", {"type": "wall", "width": 7.2, "thickness": 2.8, "height": 19.5, "at": [[36.8, FL, z, Q] for z in HZ.values()]},
    "the masonry behind them, the towers' feet joined")
# the crown: three steep gables between the towers
NG = 38.6
GABLE_C = [{"s": 0, "a": 2.6, "b": 7.0, "n": 2.6}, {"s": 9, "a": 2.4, "b": 5.2, "n": 2.3}, {"s": 19, "a": 1.9, "b": 2.8, "n": 2.1}, {"s": 28, "a": 1.0, "b": 1.0}]
GABLE_S = [{"s": 0, "a": 2.4, "b": 3.4, "n": 2.6}, {"s": 7, "a": 2.0, "b": 2.2, "n": 2.3}, {"s": 17, "a": 0.4, "b": 0.4}]
add("nativity gable", {"type": "loft", "axis": "y", "sides": 16, "smooth": 3, "at": [[NG, FL + 22.0, 0, 0]], "sections": GABLE_C},
    "the CHARITY gable, steep between the inner towers up to the cypress: the Annunciation and the Coronation of the Virgin carved on it")
add("nativity side gables", {"type": "loft", "axis": "y", "sides": 12, "smooth": 3, "at": [[NG, FL + 15.5, r4(z), 0] for z in HZ.values()], "sections": GABLE_S},
    "the gables over Hope and Faith, rising to 33 m between the paired towers")
# the drips: hanging from every archivolt's head and down the gables' edges, stretched four to one
DRIP = lambda rh, rv: [{"s": r4(-rv), "a": 0.04, "b": 0.04}, {"s": r4(-rv * 0.55), "a": r4(rh * 0.6), "b": r4(rh * 0.55)}, {"s": r4(-rv * 0.1), "a": rh, "b": r4(rh * 0.85)},
                      {"s": 0.0, "a": r4(rh * 0.9), "b": r4(rh * 0.8)}, {"s": r4(rv * 0.12), "a": 0.1, "b": 0.1}]
DR = []
for zc, layers in [(0.0, CH)] + [(HZ[nm], SIDE[nm]) for nm in HZ]:
    for xf, a, sp, crown in layers:
        n = max(4, int(a * 2.4))
        for k in range(n):
            u = ((k + 0.5) / n - 0.5) * 2 * a * 0.9
            DR.append([r4(xf - 0.25), r4(FL + sp + arch_y(a, SPR, u) + 0.15), r4(zc + u)])
def sec_ab(secs, h):
    """a loft's half-widths (a, b) at height h along it, the sections read straight between"""
    for s0, s1 in zip(secs, secs[1:]):
        if s0["s"] <= h <= s1["s"]:
            t = (h - s0["s"]) / (s1["s"] - s0["s"]); return s0["a"] + (s1["a"] - s0["a"]) * t, s0["b"] + (s1["b"] - s0["b"]) * t
    return secs[-1]["a"], secs[-1]["b"]
for zc, y0, secs in [(0.0, 22.0, GABLE_C)] + [(z, 15.5, GABLE_S) for z in HZ.values()]:
    H_ = secs[-1]["s"] - 1.5; n = int(H_ / 1.6)
    for k in range(n):
        h = H_ * (k + 0.5) / n; a_, b_ = sec_ab(secs, h)
        for sg in (-1, 1):
            th = sg * 1.05; DR.append([r4(NG + a_ * 0.8 * math.cos(th)), r4(FL + y0 + h), r4(zc + b_ * 0.8 * math.sin(th))])
add("nativity drips", {"type": "loft", "axis": "y", "sides": 5, "smooth": 1, "sections": DRIP(0.32, 1.35), "at": [[x, y, z, r4(rng.uniform(0, PI))] for x, y, z in DR],
                       "_about": "the Nativity's stone hanging like drips and icicles from every archivolt's head and down the gables' edges: snow on the night of the Nativity, the cave's growth"})
add("cypress", {"type": "loft", "axis": "y", "sides": 14, "smooth": 3, "at": [[NG, FL + 49.6, 0, 0]],
                "sections": [{"s": 0, "a": 0.9, "b": 0.9}, {"s": 1.2, "a": 2.4, "b": 2.4}, {"s": 6, "a": 2.3, "b": 2.3}, {"s": 12, "a": 1.2, "b": 1.2}, {"s": 15.5, "a": 0.15, "b": 0.15}]},
    "THE TREE OF LIFE: the cypress over the Charity gable, green, the white doves of the faithful round it")
add("cypress cross", {"type": "component", "use": "components/gaudi-cross", "params": {"h": 2.6, "arm": 0.6, "t": 0.3}, "at": [[NG, FL + 64.9, 0, 0]]},
    "the tau and the cross on the cypress, red")
dv = []
for k in range(16):
    a = 2.39996 * k; y = 51.8 + (k * 0.71) % 10.5; rr = 2.3 * (1 - (y - 49.6) / 16.0) + 0.25
    dv.append([NG + rr * math.cos(a), FL + y, rr * math.sin(a)])
balls(add, "doves", dv, 0.32, "the white doves on the cypress")
# the figures: in the recesses on corbels, on the trumeau, on the gable
xb, ab, spb, cb = CH[-1]                    # (the doors' layer)
TRX = xb + 1.0
add("nativity trumeau", {"type": "column", "radius": 0.5, "height": 10.0, "sides": 10, "at": [[TRX, FL, 0, 0]]},
    "the trumeau dividing the Charity doors, Jesus's genealogy climbing it ...")
add("nativity trumeau capital", {"type": "box", "width": 1.6, "length": 2.8, "height": 0.5, "at": [[TRX, FL + 10.0, 0, 0]]}, "... the Holy Family on its capital ...")
add("nativity star", {**{"type": "loft", "axis": "x", "sides": 6, "smooth": 1, "sections": [{"s": -0.15, "a": 0.9, "b": 0.9, "n": 0.7}, {"s": 0.15, "a": 0.9, "b": 0.9, "n": 0.7}]},
                      "at": [[r4(xb - 0.2), r4(FL + spb + arch_y(ab, SPR, 0) - 1.4), 0, 0]], "cantilever": True}, "... and the star of Bethlehem over them, in the doors' arch")
CORB = []
FIG = [("woman", "sit", 0, (TRX, 10.5, -0.5)), ("man", "stand", 0, (TRX, 10.5, 0.7))]
for k, (kind, side_, label) in enumerate([("man", -1, "shepherd"), ("man", -1, "shepherd"), ("man", 1, "king"), ("man", 1, "king")]):
    xf, a, sp, crown = CH[2 + k % 2 * 2]                     # (on the face of an inner archivolt, in the opening of the one before)
    z = side_ * (a + 0.3); y = 3.0 + (k % 2) * 3.5
    CORB.append([r4(xf + 0.5), r4(FL + y - 0.4), r4(z), 0]); FIG.append((kind, "stand", 0, (xf + 0.5, y, z)))
for nm, z in HZ.items():
    xf, a, sp, crown = SIDE[nm][2]
    for sg in (-1, 1):
        CORB.append([r4(xf + 0.5), r4(FL + 3.0 - 0.4), r4(z + sg * (a + 0.25)), 0]); FIG.append(("woman" if nm == "hope" else "man", "stand", 0, (xf + 0.5, 3.0, z + sg * (a + 0.25))))
add("nativity corbels", {"type": "box", "width": 1.0, "length": 0.8, "height": 0.4, "at": CORB, "cantilever": 1.0}, "the corbels the figures stand on in the recesses")
FIG += [("man", "stand", "raised", (NG + 2.0, 33.0, -1.4)), ("woman", "stand", 0, (NG + 2.0, 33.0, 1.4))]
add("nativity gable ledge", {"type": "box", "width": 1.6, "length": 5.0, "height": 0.5, "at": [[r4(NG + 2.0), FL + 32.5, 0, 0]], "cantilever": 1.0},
    "the ledge on the Charity gable for the Annunciation")
for k, (kind, pose, wings, (x, y, z)) in enumerate(FIG):
    add(f"nativity figure {k + 1}", statue([r4(x), r4(FL + y), r4(z)], kind=kind, pose=pose, style="gothic", stone="sandstone", scale=(1.4 if k < 2 else 2.1),
                                            **({"wings": wings} if wings else {}), seed=1 + k, face=Q),
        ["the Holy Family on the trumeau", None, "the shepherds and the kings in the Charity portal's recess", None, None, None,
         "Hope's and Faith's figures in their recesses", None, None, None, "the Annunciation on the Charity gable: the angel Gabriel and Mary", None][k])

# ---------------------------------------------------------------- the PASSION facade (west, -x)
PX, PW = -36.3, 8.0
PAS_P = [(0.0, 6.0, 11.0), (-10.6, 3.2, 8.0), (10.6, 3.2, 8.0)]
PF = massif(-1, "passion", 14.2 + PW / 2, 8.6, 24.0, PAS_P)
bell_tower(add, "passion outer towers", [[PX, FL, -14.2, -Q], [PX, FL, 14.2, -Q]], 107.0, PW, crozier_h=0.3, sanctus=0.62,
           about="THE PASSION'S BELL TOWERS (1976): the outer two, James the Lesser (north) and Philip (south), 107 m")
bell_tower(add, "passion inner towers", [[PX, FL, -7.05, -Q], [PX, FL, 7.05, -Q]], 112.0, PW, crozier_h=0.3, sanctus=0.62, about="the inner two, Bartholomew and Thomas, 112 m")
# the PORCH: six bone columns, their feet 8 m out from the portals, leaning out and splayed in the facade's plane, a knuckle
# half way up each; the overhang deep and dark over the porch; the frieze; the crown of eighteen bones graded to a point
PX0 = PF                                    # the archivolts' face
PCH = 19.0; FOOT = PX0 - 7.0
COLZ = {(-15.5, 15.5): 10.0, (-9.3, 9.3): 5.0, (-3.1, 3.1): 1.5}
TOPX = []
for k, (pair, splay) in enumerate(COLZ.items()):
    tx, tz = math.tan(math.radians(9.0)), math.tan(math.radians(splay))
    deg = math.degrees(math.atan(math.hypot(tx, tz))); L = PCH / math.cos(math.radians(deg))
    at, knuck = [], []
    for z in pair:
        sg = 1 if z > 0 else -1; dx, dz = -tx * PCH, sg * tz * PCH
        at.append([r4(FOOT), FL, z, r4(math.atan2(-dz, dx))]); knuck.append([r4(FOOT + dx * 0.5), r4(FL + PCH * 0.5), r4(z + dz * 0.5), 0])
        TOPX.append((FOOT + dx, z + dz))
    add(f"passion columns {k + 1}", {"type": "column", "radius": 1.0, "height": r4(L), "sides": 10, "taper": 0.68,
                                     "lean": {"deg": r4(deg), "toward": [1, 0], "each": True, "local": True}, "at": at},
        "the SIX COLUMNS of the porch, leaning out and splayed like the bones of a tree's trunks (Gaudi's bones and tendons), carrying the overhang" if k == 0 else None)
    add(f"passion knuckles {k + 1}", {"type": "loft", "axis": "y", "sides": 10, "smooth": 1, "sections": ellipsoid_sections(1.35, 1.7), "at": knuck},
        "their swollen knuckles half way up" if k == 0 else None)
add("passion column feet", {"type": "loft", "axis": "y", "sides": 10, "smooth": 1, "sections": ellipsoid_sections(1.6, 1.1),
                            "at": [[r4(FOOT), FL, z, 0] for pair in COLZ for z in pair]}, "their swollen feet")
PO = min(x for x, z in TOPX) - 1.2
add("passion canopy", {"type": "box", "width": r4(abs(PO - PX0)), "length": 40.0, "height": 2.6,
                       "at": [[r4((PO + PX0) / 2), FL + PCH, 0, 0]], "cantilever": 4.0},
    "the overhang over the porch, deep, the porch dark under it; its front carved with the Entombment (Subirachs)")
add("passion porch ceiling", {"type": "box", "width": r4(abs(PO - PX0) - 0.4), "length": 39.6, "height": 0.1, "at": [[r4((PO + PX0) / 2), FL + PCH - 0.1, 0, 0]]},
    "the porch's soffit in shadow")
add("passion frieze", {"type": "box", "width": 2.0, "length": 37.0, "height": 6.0, "at": [[r4(PO + 1.9), FL + PCH + 2.6, 0, 0]]},
    "the frieze over it, set back from the overhang's edge, a shadow line between ...")
add("passion frieze panels", {"type": "box", "width": 0.35, "length": 5.2, "height": 4.6, "at": [[r4(PO + 0.75), FL + PCH + 3.3, r4(-15.0 + 6.0 * k), 0] for k in range(6)]},
    "... its face cut into six panels of sculpture: the Passion's last scenes")
for k in range(18):
    z = -17.0 + 2.0 * k
    h = 2.0 + 19.0 * (1 - abs(z) / 17.0) ** 1.3
    add(f"passion bone {k + 1}", {"type": "column", "radius": 0.7, "height": r4(h), "sides": 7, "taper": 0.35, "at": [[r4(PO + 1.9), FL + PCH + 8.6, r4(z), 0]]},
        "the crown of EIGHTEEN BONES on the frieze, graded tallest in the middle: an open triangle against the sky" if k == 0 else None)
add("passion lintel", {"type": "wall", "width": 12.0, "height": 0.5, "thickness": 1.4, "at": [[r4(PX0 - 1.4), FL + 12.9, 0, -Q]], "cantilever": 1.6},
    "the stone beam across the central portal's arch the Crucifixion stands on")
for k, (z, y, kind) in enumerate(((0.0, 13.4, "man"), (-3.6, 13.4, "woman"), (3.8, 13.4, "man"), (-6.0, 0.0, "man"), (6.0, 0.0, "man"))):
    add(f"passion figure {k + 1}", statue([r4(PX0 - 0.7 if y else PX0 - 2.0), FL + y, z], kind=kind, pose="stand", style="gothic", stone="sandstone", scale=1.6, seed=20 + k, face=-Q),
        "Subirachs's figures, angular and hard: the Crucifixion over the central portal, the Marys, the soldiers by the doors" if k == 0 else None)
add("passion christ", statue([PX + 0.5, FL + 56.0, 0.0], kind="man", pose="stand", style="gothic", stone="gold", scale=3.0, seed=7, face=-Q),
    "the risen Christ, gilt, on the bridge between the inner towers")
add("passion bridge", {"type": "box", "width": 3.0, "length": r4(2 * 7.05 - 5.0), "height": 1.2, "at": [[PX, FL + 54.8, 0, 0]]},
    "the bridge between the inner towers the risen Christ stands on")

# ---------------------------------------------------------------- the GLORY front (south, +z): unfinished
add("glory screen", {"type": "wall", "width": 45.0, "height": 16.0, "thickness": 2.0,
                     "openings": [{"at": 22.5 + s * 7.5, "width": 4.5, "sill": 2.0, "springing": 8.0, "head": POINT(2.0)} for s in (-2, -1, 0, 1, 2)],
                     "at": [[0, Y_DECK, NZ1, 0]]},
    "the Glory front over the doors, unfinished in 2026 (its four towers to 117 m and the portico are still to come): a screen of tall windows over the deck")
add("glory gable", {"type": "loft", "axis": "y", "sides": 14, "smooth": 3, "at": [[0, Y_DECK + 16.0, NZ1 - 1.0, 0]],
                    "sections": [{"s": 0, "a": 9.0, "b": 1.0, "n": 3}, {"s": 8, "a": 6.5, "b": 1.0, "n": 2.6}, {"s": 15, "a": 0.6, "b": 0.6}]},
    "the gable over the nave's end")
add("glory portico stumps", {"type": "column", "radius": 1.4, "height": 18.0, "sides": 12, "taper": 0.9, "at": [[r4(x), FL, 54.6, 0] for x in (-15.0, -6.0, 6.0, 15.0)]},
    "the GLORY PORTICO in progress (ASSUMED 2026): four of its columns cast to 18 m, bare concrete, waiting for the sixteen lanterns of the portico over the narthex")
GLX = [r4(x) for x in (-15.0, -6.0, 6.0, 15.0)]
add("glory portico knuckles", {"type": "loft", "axis": "y", "sides": 12, "smooth": 1, "sections": ellipsoid_sections(1.85, 1.6), "at": [[x, FL + 8.0, 54.6, 0] for x in GLX]},
    "their knotted knuckles, as on the Passion's columns ...")
add("glory portico capitals", {"type": "loft", "axis": "y", "sides": 12, "smooth": 1, "at": [[x, FL + 18.0, 54.6, 0] for x in GLX],
                               "sections": [{"s": 0, "a": 1.26, "b": 1.26}, {"s": 1.0, "a": 1.6, "b": 1.6}, {"s": 2.0, "a": 2.4, "b": 2.4}, {"s": 2.6, "a": 2.5, "b": 2.5}]},
    "... and their capitals flaring to take the portico's vaults")
CR = [-27.0, FL, 55.0]
add("crane mast", {"type": "box", "width": 2.0, "length": 2.0, "height": 72.0, "at": [[CR[0], FL, CR[2], 0]]}, "a TOWER CRANE over the Glory works ...")
add("crane jib", {"type": "box", "width": 58.0, "length": 1.4, "height": 1.8, "at": [[CR[0] + 14.0, FL + 72.0, CR[2], 0]], "cantilever": True}, "... its jib out over the nave ...")
add("crane top", {"type": "box", "width": 1.6, "length": 1.6, "height": 7.0, "at": [[CR[0], FL + 73.8, CR[2], 0]]}, "... the tower over the slewing ring ...")
add("crane counterweight", {"type": "box", "width": 4.0, "length": 2.4, "height": 2.4, "at": [[CR[0] - 12.0, FL + 71.4, CR[2], 0]], "cantilever": True}, "... and its counterweight")

# ---------------------------------------------------------------- the central towers
EV = 4.5
EVS = {"matthew": (-10.9, 10.8), "john": (11.0, 10.6), "mark": (-11.1, -11.0), "luke": (10.5, -11.2)}     # (OSM)
ev_names, ev_r = crossing_tower(add, "evangelist towers", [[x, 0, z, 0] for x, z in EVS.values()], Y_DECK, 130.0, EV, crown=0.5, white=0.62, top=0.32,
                                about="THE FOUR EVANGELISTS' TOWERS round the crossing (2021-2023), 135 m with their symbols")
mx, mz = EVS["matthew"]
add("matthew angel", statue([mx, 130.1, mz], kind="man", pose="stand", style="gothic", stone="marble", scale=2.6, wings="spread", seed=11, face=0.0),
    "Matthew's winged man")
add("mark lion", {"type": "component", "use": "components/couchant-lion", "params": {"S": 1.6, "plinthH": 0.6}, "at": [[EVS["mark"][0], 129.9, EVS["mark"][1], PI]]},
    "Mark's lion")
OX = EVS["luke"]; OY = 129.9
add("luke ox legs", {"type": "column", "radius": 0.22, "height": 1.3, "sides": 6, "taper": 0.8,
                     "at": [[r4(OX[0] + dx), OY, r4(OX[1] + dz), 0] for dx in (-0.5, 0.5) for dz in (-1.0, 1.0)]}, "Luke's ox: its legs ...")
add("luke ox body", {"type": "loft", "axis": "z", "sides": 10, "smooth": 2, "at": [[OX[0], OY + 1.9, OX[1], 0]],
                     "sections": [{"s": -1.5, "a": 0.35, "b": 0.4}, {"s": -1.2, "a": 0.7, "b": 0.75}, {"s": 0.6, "a": 0.8, "b": 0.85}, {"s": 1.4, "a": 0.75, "b": 0.8}, {"s": 1.7, "a": 0.4, "b": 0.4}]},
    "... its body ...")
add("luke ox head", {"type": "loft", "axis": "z", "sides": 8, "smooth": 2, "at": [[OX[0], OY + 2.2, OX[1], 0]],
                     "sections": [{"s": 1.5, "a": 0.42, "b": 0.45}, {"s": 2.1, "a": 0.38, "b": 0.42}, {"s": 2.6, "a": 0.3, "b": 0.3}, {"s": 2.8, "a": 0.1, "b": 0.1}]},
    "... its head ...")
add("luke ox horns", {**horn_loft([(0.22, 0.0, 0.0), (0.45, 0.08, 0.0), (0.66, 0.22, 0.0), (0.8, 0.42, 0.0), (0.86, 0.65, 0.0), (0.83, 0.86, 0.0)],
                                  0.13, 0.03, axis="y", sides=8, smooth=2, even=True),
                      "at": [[OX[0], OY + 2.5, r4(OX[1] + 1.8), a_] for a_ in (0, r4(2 * Q))]},
    "... and its horns: the sacrifice")
add("john eagle", {"type": "component", "use": "components/phoenix", "params": {"s": 3.4}, "at": [[EVS["john"][0], 129.9, EVS["john"][1], 0]]}, "John's eagle")
MARY = [0.0, 0, AZ, 0]
crossing_tower(add, "mary tower", [MARY], Y_CL, 131.0, 7.4, crown=0.42, white=0.6, top=0.26,
               about="THE TOWER OF THE VIRGIN MARY over the apse (2021), 138 m to its star")
SY = 134.6
star = {"type": "loft", "axis": "x", "sides": 6, "smooth": 1,
        "sections": [{"s": -3.7, "a": 0.05, "b": 0.05}, {"s": -0.6, "a": 0.6, "b": 0.6}, {"s": 0.6, "a": 0.6, "b": 0.6}, {"s": 3.7, "a": 0.05, "b": 0.05}]}
add("mary star", {**star, "at": [[0, SY, AZ, r4(k * PI / 6)] for k in range(6)]},
    "the twelve-pointed STAR of glass and steel, 7.5 m, lit at night: six spikes through its heart, twelve points round it ...")
add("mary star up", {"type": "loft", "axis": "y", "sides": 6, "smooth": 1, "at": [[0, SY, AZ, 0]],
                     "sections": [{"s": -3.7, "a": 0.05, "b": 0.05}, {"s": -0.6, "a": 0.6, "b": 0.6}, {"s": 0.6, "a": 0.6, "b": 0.6}, {"s": 3.7, "a": 0.05, "b": 0.05}]})
add("mary star rays", {"type": "column", "radius": 0.45, "height": 3.4, "sides": 6, "taper": 0.05, "lean": {"deg": 50, "toward": [1, 0], "each": True, "local": True},
                       "at": [[0, SY, AZ, r4(k * Q + Q / 2)] for k in range(4)]}, "... and the slanting rays")
JT = 155.5
jt_names, jr = crossing_tower(add, "jesus tower", [[0, 0, 0, 0]], Y_LN, JT, 10.0, crown=0.5, white=0.55, top=0.35, cols=26, slot=(0.6, 4.6), wstep=6.5,
                              about="THE TOWER OF JESUS CHRIST over the crossing, topped out in 2026: 172.5 m, the tallest church tower in the world (OSM's rings: 10.2 m round at 110 m, 5.9 at 150)")
add("jesus cross", {"type": "component", "use": "components/gaudi-cross", "params": {"h": 17.0, "arm": 6.0, "t": 1.5}, "at": [[0, JT + 0.2, 0, PI / 4]]},
    "its CROSS, 17 m by 13.5 m, four-armed to the four quarters as Gaudi drew it: white glazed ceramic and glass, lit from within")

# ---------------------------------------------------------------- the cloister, the sacristy, the schools
def cloister(name, x0, z0, x1, z1, about=None):
    w, l = x1 - x0, z1 - z0
    long_ = l > w; nb = max(1, round(max(w, l) / 4.0))
    side = lambda L: [{"h": 12.0, "openings": [{"at": r4((b + 0.5) * L / max(1, round(L / 4.0)) - L / 2), "width": 2.0, "sill": 1.2, "springing": 7.0, "head": POINT(1.3)}
                                               for b in range(max(1, round(L / 4.0)))]}]
    door_side = lambda L: [{"h": 12.0, "openings": [{"at": 0, "width": 2.4, "sill": 0, "springing": 4.5, "head": POINT(1.3), "glass": False}]}]
    add(f"{name}", {"type": "enclosure", "plan": {"rect": [r4(w), r4(l)]}, "thickness": 0.8, "height": 12.0, "glass": True, "interior": True,
                    "tiers": [{"h": 12.0, "openings": []}], "faces": {"1": side(l), "3": side(l), "0": door_side(w), "2": door_side(w)},
                    "at": [[r4((x0 + x1) / 2), FL, r4((z0 + z1) / 2), 0]]}, about)
    add(f"{name} roof", {"type": "prism", "plan": {"rect": [r4(w), r4(l)]}, "height": 0.6, "at": [[r4((x0 + x1) / 2), FL + 12.0, r4((z0 + z1) / 2), 0]]})
    pts = [[r4((x0 + x1) / 2 + (0 if long_ else (k + 0.5) * w / nb - w / 2)), FL + 12.6, r4((z0 + z1) / 2 + ((k + 0.5) * l / nb - l / 2 if long_ else 0)), 0] for k in range(nb)]
    add(f"{name} pinnacles", {**pin(4.0, 0.8), "at": pts}, "the cloister's pinnacles, each with its flower")
    return pts
cloister("cloister south-west", -40.6, 19.5, -32.2, 46.4, "THE CLOISTER, Gaudi's walk round the temple, built where it stands: south of the Passion (OSM, 16 m)")
cloister("cloister north-west", -42.4, -34.5, -34.2, -18.5, "the cloister's north wing on the Sardenya side, to the sacristy")
cloister("cloister south-east", 24.2, 17.5, 32.4, 35.5, "the cloister's wing south of the Nativity, by the Rosary portal")
SAC = (-31.5, -43.5)
add("sacristy", {"type": "enclosure", "plan": {"rect": [16.0, 16.0], "chamfer": 3.0}, "thickness": 1.0, "height": 16.0, "glass": True, "interior": True,
                 "openings": [{"at": 0, "width": 3.0, "sill": 4.0, "springing": 11.0, "head": POINT(1.3)}],
                 "faces": {"6": [{"openings": [{"at": 0, "width": 2.4, "sill": 0, "springing": 4.0, "head": POINT(1.3), "glass": False}]}]}, "at": [[SAC[0], FL, SAC[1], 0]]},
    "THE WEST SACRISTY (finished 2016, OSM) at the Sardenya/Provenca corner ...")
add("sacristy dome", {"type": "loft", "axis": "y", "sides": 12, "smooth": 2, "at": [[SAC[0], FL + 16.0, SAC[1], 0]],
                      "sections": [{"s": 0, "a": 7.6, "b": 7.6}, {"s": 6.5, "a": 5.4, "b": 5.4}, {"s": 13, "a": 3.0, "b": 3.0}, {"s": 19, "a": 0.9, "b": 0.9}, {"s": 20.5, "a": 0.2, "b": 0.2}]},
    "... its dome of twelve paraboloid webs drawn up to a point ...")
RL = math.hypot(7.6 - 0.9, 19.0)
add("sacristy ribs", {"type": "column", "radius": 0.42, "height": r4(RL), "sides": 6, "taper": 0.5,
                      "lean": {"deg": r4(math.degrees(math.atan2(7.6 - 0.9, 19.0))), "toward": [-1, 0], "each": True, "local": True},
                      "at": [[r4(SAC[0] + 7.75 * math.cos(2 * PI * k / 12)), FL + 16.0, r4(SAC[1] - 7.75 * math.sin(2 * PI * k / 12)), r4(2 * PI * k / 12)] for k in range(12)]},
    "... the twelve ribs up its groins ...")
add("sacristy finial", {"type": "loft", "axis": "y", "sides": 8, "smooth": 2, "at": [[SAC[0], FL + 35.6, SAC[1], 0]],
                        "sections": [{"s": 0, "a": 0.6, "b": 0.6}, {"s": 1.2, "a": 1.3, "b": 1.3}, {"s": 2.4, "a": 0.9, "b": 0.9}, {"s": 3.4, "a": 0.1, "b": 0.1}]},
    "... the mosaic finial on top ...")
add("sacristy spikes", {"type": "column", "radius": 0.22, "height": 3.2, "sides": 5, "taper": 0.05, "lean": {"deg": 32, "toward": [1, 0], "each": True, "local": True},
                        "at": [[SAC[0], FL + 36.4, SAC[1], r4(2 * PI * k / 8)] for k in range(8)]},
    "... and its crown of spikes, the wheat round it")
esc = OSM.find("Escoles de la Sagrada Família")[0]
ESC = ccw(dedup([(p[0], p[1]) for p in esc.outer][::2]))
add("escoles", {"type": "enclosure", "plan": {"points": ESC}, "thickness": 0.3, "height": 5.0, "glass": True, "interior": True,
                "openings": [], "faces": {"0": [{"openings": [{"at": 0, "width": 1.4, "sill": 0, "springing": 2.2, "head": POINT(1.2), "glass": False}]}]},
                "at": [[0, FL, 0, 0]]},
    "THE ESCOLES (1909), Gaudi's school for the builders' children, at the Sardenya/Mallorca corner (OSM): its brick walls waving in and out ...")
add("escoles roof", {"type": "prism", "plan": {"points": ESC}, "height": 0.35, "at": [[0, FL + 5.0, 0, 0]]}, "... under its rippling brick roof")

# ---------------------------------------------------------------- write
ABOUT = ("THE SAGRADA FAMILIA, Barcelona (Gaudi, 1883 to this day) as it stands in 2026, the year the Tower of Jesus Christ was topped out at 172.5 m, "
         "on its Eixample block between Mallorca, Marina, Provenca and Sardenya, the Placa de Gaudi and its pond across Marina (towers, outline, "
         "sacristy, cloister wing, schools and pond from OpenStreetMap, " + ATTRIBUTION + "): "
         "a Latin cross (x east-north-east, z south-south-east: the apse north-west, the unfinished Glory front on Mallorca); the NATIVITY facade -- three deep "
         "portals under carved gables and stone icicles, the green cypress of the Tree of Life, four bell towers of 98 and 107 m joined in pairs at the foot -- "
         "and the PASSION facade, its six leaning bone columns, the overhang, frieze, crown of eighteen bones and pediment, four bell towers of 107 and 112 m; "
         "each BELL TOWER a parabolic spindle perforated by helices of louvres, crowned by a bishop's mitre, crozier and cross in Venetian mosaic; the "
         "EVANGELISTS' four towers (135 m, the angel, lion, ox and eagle on them), MARY's with its twelve-pointed star (138 m) and JESUS's with its four-armed "
         "cross, their crowns white ceramic; the nave walls with hyperboloid windows, fruit baskets on their pinnacles and wheat on the clerestory's; INSIDE "
         "a forest of branching tree columns -- the aisles' vaults at 30 m, the nave's at 45, the crossing's at 60 on four porphyry columns -- golden skylights; "
         "the Glory's portico begun and its great stair's first flight, a crane; the cloister where it is built, the West Sacristy, the Escoles. (code/tools/archgen/sagrada.py)")
D.write("assets/architecture/sagrada-familia.json", name="Sagrada Familia", about=ABOUT, params={"detail": 3})

DEEP = [f"nativity charity archivolt {k}" for k in (4, 5, 6)] + ["nativity side doors"] + [f"nativity {nm} archivolt {k}" for nm in ("hope", "faith") for k in (3, 4)]
MID = ["nativity charity archivolt 3", "nativity hope archivolt 2", "nativity faith archivolt 2"]
NATP = [n for n in D.parts if n.startswith("nativity") and "figure" not in n and not n.endswith(" cross") and "crozier" not in n and n not in DEEP + MID + ["nativity drips", "nativity gable", "nativity side gables"] and "sanctus" not in n]
BONES = [n for n in D.parts if n.startswith("passion bone ")]
PASP = [n for n in D.parts if n.startswith("passion") and n not in ["passion christ", "passion porch ceiling", "passion frieze panels", "passion outer towers shaft", "passion inner towers shaft"] + BONES and "figure" not in n and not n.endswith(" cross") and "crozier" not in n and "sanctus" not in n]
COLS = [n for n in D.parts if n.startswith(("aisle columns", "nave columns"))]
XCOL = [n for n in D.parts if n.startswith("crossing columns")]
dark = {"color": "#2e2823", "accent": "#1d1915"}
rules = [
    {"parts": "kind:glass", "color": "#5f8a86", "accent": "#b4593a", "_about": "the stained glass: blue-green and fiery"},
    {"parts": [n for n in D.parts if n.endswith("louvres") or n.endswith("slits") or n.endswith("slots") or n.endswith("cross cuts") or n.endswith("cross bars")], **dark,
     "_about": "the towers' openings: the dark of the bell chambers and stairs behind the louvres"},
    {"parts": [n for n in D.parts if n.endswith("finial stem")], "pattern": "tiles/trencadis bands", "palette": "trencadis-ochre",
     "_about": "the finials' stems: Venetian glass mosaic, gold and ochre"},
    {"parts": [n for n in D.parts if n.endswith("finial band") or n.endswith("finial tip") or n.endswith("finial ring") or "crozier" in n], "pattern": "tiles/trencadis", "palette": "gold",
     "_about": "the mitres' gold bands, points and rings; the croziers, gilt"},
    {"parts": [n for n in D.parts if n.endswith("finial mitre")], "pattern": "tiles/trencadis", "palette": "trencadis-amanita",
     "_about": "the mitres: red and white Venetian mosaic"},
    {"parts": [n for n in D.parts if n.endswith("finial pearls")] + ["doves"], "pattern": "tiles/trencadis", "palette": "trencadis-white",
     "_about": "the pearls, the crosses and the doves: white"},
    {"parts": [n for n in D.parts if n.endswith("towers cross")], "pattern": "tiles/trencadis", "palette": "trencadis-white",
     "_about": "the bell towers' crosses: white mosaic"},
    {"parts": COLS, "pattern": "stone/ashlar fine", "palette": "limestone", "_about": "the forest inside: pale stone (sandstone, granite, basalt by their loads, all pale in the light)"},
    {"parts": ["crossing columns trunk", "crossing columns knots"], "pattern": "stone/marble", "palette": "red-sandstone", "_about": "the crossing's porphyry columns"},
    {"parts": XCOL, "pattern": "stone/ashlar fine", "palette": "limestone", "_about": "their stems and branches"},
    {"parts": ["cypress"], "pattern": "tiles/trencadis", "palette": "trencadis-green", "_about": "the cypress: green ceramic"},
    {"parts": ["cypress cross"], "pattern": "tiles/trencadis", "palette": "trencadis-amanita", "_about": "its cross: red"},
    {"parts": ["fruit oranges"], "pattern": "tiles/trencadis", "palette": "trencadis-ochre"},
    {"parts": ["fruit grapes"], "pattern": "tiles/trencadis", "palette": "trencadis-violet"},
    {"parts": ["fruit lemons"], "pattern": "tiles/trencadis", "palette": "plaster-ochre"},
    {"parts": ["fruit figs"], "pattern": "tiles/trencadis", "palette": "trencadis-green"},
    {"parts": ["fruit pomegranates"], "pattern": "tiles/trencadis", "palette": "trencadis-rose"},
    {"parts": ["wheat sheaves", "apse pinnacle tips", "sacristy finial"], "pattern": "tiles/trencadis", "palette": "gold", "_about": "the wheat and the pinnacles' tips: gilded"},
    {"parts": [n for n in D.parts if n.endswith(" crown") or n.endswith("crown ribs")], "pattern": "tiles/trencadis bands", "palette": "trencadis-white",
     "_about": "the central towers' crowns faced in white glazed ceramic"},
    {"parts": ["jesus cross"], "pattern": "tiles/trencadis", "palette": "trencadis-white", "_about": "the Jesus cross: white ceramic and glass"},
    {"parts": ["mary star", "mary star up", "mary star rays"], "color": "#eef3f6", "accent": "#bcd0dc", "_about": "the star: glass"},
    {"parts": ["matthew angel", "mark lion", "luke ox legs", "luke ox body", "luke ox head", "luke ox horns", "john eagle"], "pattern": "stone/marble", "palette": "trencadis-white", "_about": "the symbols, white"},
    {"parts": ["ceiling suns", "nave suns", "crossing sun"], "pattern": "tiles/trencadis", "palette": "trencadis-ochre", "_about": "the skylights in the vaults: gold and green"},
    {"parts": ["altar"], "pattern": "stone/marble", "palette": "red-sandstone"},
    {"parts": ["baldachin", "baldachin lamps", "crucifix", "crucifix bar"], "pattern": "tiles/trencadis", "palette": "gold", "_about": "the baldachin, gilt, its vine and lamps; the crucifix"},
    {"parts": ["sacristy ribs", "sacristy spikes"], "pattern": "tiles/trencadis", "palette": "gold"},
    {"parts": [n for n in D.parts if n.endswith(" sanctus")], "color": "#e8d9a8", "accent": "#c9b57a", "_about": "the SANCTUS letters, pale and gilt"},
    {"parts": BONES, "color": "#f4e7c6", "accent": "#e0cfa6", "_about": "the crown's bones, new stone, warm and pale against the towers"},
    {"parts": ["passion outer towers shaft", "passion inner towers shaft"], "color": "#8a857b", "accent": "#6f6a61", "_about": "the towers' shafts behind the crown, weathered darker"},
    {"parts": ["passion frieze panels"], "color": "#bfb6a4", "accent": "#8d8576", "_about": "the frieze's relief panels"},
    {"parts": ["nativity drips"], "color": "#cdb48c", "accent": "#a88f69", "_about": "the drips' wash, paler where the light catches them"},
    {"parts": ["nativity gable", "nativity side gables"], "color": "#c7aa82", "accent": "#a08560", "_about": "the gables, a lighter wash rising to the cypress"},
    {"parts": ["glory portico knuckles", "glory portico capitals"], "color": "#9c9a94", "accent": "#7d7b76"},
    {"parts": ["passion porch ceiling"], "color": "#2f2c28", "accent": "#24211e", "_about": "the porch's shadow"},
    {"parts": DEEP, "color": "#2c241d", "accent": "#1e1914", "_about": "the portals' depths, in shadow"},
    {"parts": MID, "color": "#6a5641", "accent": "#4d3e2f", "_about": "the archivolts half way in, half in shadow"},
    {"parts": ["clerestory glass", "crossing lantern glass"], "color": "#c9d6d2", "accent": "#e3d9b8", "_about": "the upper glass pale: the light at the top"},
    {"parts": ["baldachin wires", "baldachin chain", "crane mast", "crane top"], "color": "#c9a227", "accent": "#7a2a1e", "_about": "the crane's yellow lattice"},
    {"parts": ["crane jib", "crane counterweight"], "color": "#c9a227", "accent": "#7a2a1e"},
    {"parts": ["glory portico stumps"], "color": "#9c9a94", "accent": "#7d7b76", "_about": "fresh concrete"},
    {"parts": ["streets"], "pattern": "materials/paint", "palette": "gg-asphalt", "_about": "the streets' asphalt"},
    {"parts": ["placa de gaudi"], "color": "#c8b48f", "accent": "#b29d78", "_about": "the square's sandy gravel"},
    {"parts": [n for n in D.parts if n.startswith("placa lawn")], "pattern": "materials/grass", "palette": "lawn", "scale": 2, "_about": "the square's lawns"},
    {"parts": ["pond"], "color": "#3d6466", "accent": "#35585a", "_about": "the pond's water"},
    {"parts": ["plane trees crowns"], "pattern": "materials/grass", "palette": "lawn", "_about": "the plane trees' leaves"},
    {"parts": ["plane trees trunks"], "color": "#7a7064", "accent": "#5e564c"},
    {"parts": ["escoles", "escoles roof"], "color": "#b5714a", "accent": "#8e5435", "_about": "the schools' brick"},
    {"parts": ["platform", "nativity steps", "passion steps", "glory steps", "north steps", "pond kerb"], "pattern": "floors/flagstones", "palette": "sandstone-grey", "_about": "the forecourts' paving"},
    {"parts": NATP, "pattern": "stone/ashlar", "palette": "montjuic", "_about": "the Nativity's Montjuic sandstone, darkened by a century of the city"},
    {"parts": PASP, "pattern": "stone/ashlar", "palette": "sandstone-grey", "_about": "the Passion's paler, greyer stone, cut square"},
    {"parts": ["evangelist towers shaft", "mary tower shaft", "jesus tower shaft", "evangelist towers ribs", "mary tower ribs", "jesus tower ribs", "crossing lantern", "lantern slab"],
     "pattern": "stone/ashlar", "palette": "sandstone-grey", "_about": "the new towers' stone, paler (much of it from England since 2018)"},
    {"surface": "floor", "side": "in", "pattern": "floors/flagstones", "palette": "sandstone-grey"},
    {"surface": "wall", "side": "in", "pattern": "stone/ashlar fine", "palette": "limestone"},
    {"pattern": "stone/ashlar", "palette": "sandstone", "_about": "the body: warm sandstone"},
]
fin = {"name": "Sagrada Familia", "building": "architecture/sagrada-familia",
       "_about": ("The Sagrada Familia (written by code/tools/archgen/sagrada.py): the Nativity's dark Montjuic sandstone, the Passion's and the new towers' paler grey, "
                  "the body's warm sandstone; Venetian mosaic on the finials (gold stems and croziers, red and white mitres, white pearls and crosses), the fruit "
                  "baskets in every colour, the central towers' crowns and the Jesus cross in white glazed ceramic, Mary's glass star; dark louvres; the pale forest "
                  "inside on its four porphyry columns; the square's lawns and pond, the streets' asphalt, the Glory's raw concrete and its yellow crane."),
       "stone": {"color": "#cdb38a", "accent": "#a88e62", "pat": "ashlar"}, "rules": rules}
write_json("assets/finishes/sagrada-familia.json", fin)

p = os.path.join(ROOT, "assets", "index.json")
lock = open("/home/martin/store/apps/multiverse/temp/index.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
try:
    idx = json.loads(open(p).read()); changed = False
    cats = {c["name"]: c for c in idx["categories"]}
    for cat, path in (("Architecture", "architecture/sagrada-familia"), ("Finishes", "finishes/sagrada-familia")):
        if path not in cats[cat]["paths"]: cats[cat]["paths"].append(path); changed = True
    if changed:
        with open(p, "w") as f: json.dump(idx, f, indent=2, ensure_ascii=False); f.write("\n")
finally:
    fcntl.flock(lock, fcntl.LOCK_UN)
print("sagrada: parts", len(D.parts), "rules", len(rules), "index", "added" if changed else "unchanged")
