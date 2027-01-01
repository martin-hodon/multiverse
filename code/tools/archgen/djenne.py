# THE GREAT MOSQUE OF DJENNE (Mali): the largest mud-brick building in the world, rebuilt in 1906-07 by the masons' guild
# under Ismaila Traore on the site of the 13th-century mosque, in the Sudano-Sahelian style -- and re-plastered by the whole
# town every spring (the Crepissage).
#
# AS MODELLED (2026-12-22 rebuild on the survey):
#   THE PLAN from OpenStreetMap (relation 11916275 "Grande Mosquee de Djenne", its courtyard ring; the platform's edge
#   walls, ways 876612216/876612217) -- (c) OpenStreetMap contributors, ODbL 1.0 -- squared up: the mosque 55 x 53 m
#   (north wall to south, west wall to the qibla wall), standing square to the compass, the QIBLA WALL facing due east
#   over the market; the COURT (open, 46 x 22 m: Wikipedia 46 x 20) in its west half with GALLERIES on its north, south
#   and west (the women's), the PRAYER HALL (50 x 26 m) in its east half; the south wall of the court's half 3.9 m further
#   south than the hall's, the step filled by the SW STAIR TOWER; the THREE QIBLA TOWERS where the survey has them (their
#   middles 14.1 m apart, the middle one wider and projecting further); the north wall's two blocks -- the MAIN ENTRANCE
#   (Wikipedia: on the north side) and the NORTH STAIR TOWER east of it; the PLATFORM 70 x 77 m (the survey's edge walls;
#   Wikipedia "about 75 x 75 m") 3 m over the market, its low parapet wall with pinnacled posts, SIX stairs (Wikipedia)
#   -- two north, one south, one east up to the middle tower, two west -- where the parapet's gaps are.
#   THE PRAYER HALL (Wikipedia): nine walls running north-south, parallel to the qibla, pierced by pointed arches almost
#   to the roof -- a forest of NINETY massive rectangular piers, ten to a wall; its flat roof of palm beams and mud,
#   pierced by vents under upturned fired bowls; small windows in its north and south walls.
#   THE ROOF reached by the TWO SQUARE STAIR TOWERS (Wikipedia: the qibla towers have no stairs; one stair tower at the
#   prayer hall's south-west corner, from inside; the other by the north entrance, from outside only): switchback stairs.
#   THE QIBLA FRONT: three box-like towers, battered, their corners and edges soft, three rounded pilasters up each front
#   running on into pinnacles, the middle one a tall cone carrying an OSTRICH EGG; EIGHTEEN pilaster-buttresses between
#   them along the wall (Wikipedia), each rising into a pinnacle over the parapet; rectangular corner buttresses with
#   their pinnacles; TORONS (rodier palm sticks, ~60 cm out) in rows all over the walls, towers, pilasters and corner
#   buttresses; fired-clay gutters through the parapet.
#   THE MARKET SQUARE in front (east), its stalls under mats.
# ESTIMATED: the heights (walls 9 m over the platform, the roof 7.5, the middle tower's body 13.2 + its spire: Wikipedia
# "around 16 m"; the side towers 11.6), the arches' springing (4.2), the piers' sizes (0.85 x 1.6 m), the stairs' places
# along the platform's sides (from the parapet's gaps) and their widths, the doors and windows, the torons' rows.
# NOT BUILT: the trapezoid (the survey's east wall runs 3.6 degrees off square: drawn square), the mihrab niches and the
# minbar inside the towers' feet, the court's own doors' exact places, the irregular small windows (here regular).
#
# Frame: +x NORTH, +z EAST (the qibla front, toward the market), y up from the market square; the mosque's middle at 0.
# Writes assets/architecture/djenne.json and assets/finishes/djenne.json and lists both in assets/index.json.
#           python3 code/tools/archgen/djenne.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, wall_at, op, FLAT, POINTED, split, tiles, torons, toron_part, batter_inset, index_add
from stairs import flight_foot, switchback
from sahel import pinnacle, pilaster, mud_block, face_out, egg

D = Doc()
A = D.add
P4 = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]

# ---------------------------------------------------------------- THE PLAN (OSM, squared; metres, x north, z east)
PY = 3.0                          # the platform's top over the market
XN, XS, XSC = 27.5, -23.4, -27.3  # the outer faces: north wall; south wall of the hall's half; of the court's half
Z0, Z1 = -26.9, 26.0              # the west wall's outer face; the qibla wall's
T, TE = 0.6, 1.0                  # the walls' thickness; the qibla wall's (Wikipedia: about a metre)
WH = 9.0                          # the walls to the parapet's top over the platform
RY, RT = 7.0, 0.5                 # the roof's underside over the platform, its thickness (its top 7.5: the walked roof)
ZSTEP = 4.2                       # where the south wall steps (the SW stair tower's east face)
CX0, CX1, CZ0, CZ1 = -22.5, 23.2, -22.5, -0.7   # the court, open to the sky (inside its arcades)
AT = 0.8                          # the arcades' thickness
HX0, HX1 = XS + T, XN - T         # the hall's inner faces south and north
HZ0, HZ1 = CZ1 + AT, Z1 - TE      # the hall's west arcade's inner face, the qibla wall's inner face
DOOR = dict(w=1.9, h=3.4)

# ---------------------------------------------------------------- THE PLATFORM, its parapet, six stairs
PX0, PX1, PZ0, PZ1 = -32.0, 38.0, -37.0, 40.5
A("platform", {"type": "prism", "plan": {"rect": [r4(PX1 - PX0), r4(PZ1 - PZ0)]}, "height": PY, "batter": {"out": 0.6}, "walked": True,
               "at": [P4((PX0 + PX1) / 2, 0, (PZ0 + PZ1) / 2)]},
  about="the PLATFORM, 70 x 77 m and 3 m over the market (OSM's edge walls), that keeps the mosque above the Bani's floods")
RUN, NST, SW = 0.32, 20, 5.6     # (20 steps of 15 cm)
L_ST = NST * RUN
# (edge, along: where the stair's middle is; the platform's edges: n +x, s -x, e +z, w -z)
STAIRS = {"north stair": ("n", 12.4), "north-west stair": ("n", -1.5), "south stair": ("s", 8.7), "east stair": ("e", 4.6),
          "west stair": ("w", 12.0), "south-west stair": ("w", -14.0)}
EDGE = {"n": (PX1, (-1, 0)), "s": (PX0, (1, 0)), "e": (PZ1, (0, -1)), "w": (PZ0, (0, 1))}   # (the edge's line, the climb's direction)
def edge_pt(e, u, off=0.0):
    """a point on the platform's edge `e` at `u` along it, `off` out of it"""
    c, (dx, dz) = EDGE[e]
    return (c - dx * off, u) if e in "ns" else (u, c - dz * off)
POSTS = []
for nm, (e, u) in STAIRS.items():
    c, d = EDGE[e]
    fx, fz = edge_pt(e, u, L_ST)
    x, z, yaw = flight_foot((fx, fz), d, SW)
    A(nm, {"type": "flight", "width": SW, "run": RUN, "rise": 0.15, "base": 0, "top": PY, "landing": 0, "at": [P4(x, 0, z, yaw)]},
      about="one of the SIX stairs up the platform (Wikipedia), in the parapet's gaps" if nm == "north stair" else None)
    for s in (-1, 1):
        POSTS.append(edge_pt(e, u + s * (SW / 2 + 0.45), -0.45))
# the platform's low parapet wall, broken at the stairs; posts with pinnacles along it
PT, PH = 0.45, 0.9
def gaps(e):
    return sorted(u for nm, (ee, u) in STAIRS.items() if ee == e)
PAR = []
for e, (a, b) in {"n": (PZ0, PZ1), "s": (PZ0, PZ1), "e": (PX0, PX1), "w": (PX0, PX1)}.items():
    cuts = [a + PT] + [v for u in gaps(e) for v in (u - SW / 2 - 0.9, u + SW / 2 + 0.9)] + [b - PT]
    for k in range(0, len(cuts), 2):
        u0, u1 = cuts[k], cuts[k + 1]
        n = max(1, round((u1 - u0) / 7.0))
        POSTS += [edge_pt(e, u0 + (u1 - u0) * i / n, -PT / 2) for i in range(n + 1)]
        mx, mz = edge_pt(e, (u0 + u1) / 2, -PT / 2)
        PAR.append((e, mx, mz, u1 - u0))
for k, (e, mx, mz, L) in enumerate(PAR):
    yaw = {"n": Q, "s": -Q, "e": 0.0, "w": math.pi}[e]
    A(f"platform parapet {k + 1}", {"type": "wall", "width": r4(L), "height": PH, "thickness": PT, "glass": False, "at": [wall_at(mx, PY, mz, yaw, PT)]},
      about="the platform's low parapet wall round its edge, broken where the stairs come up" if k == 0 else None)
POSTS = sorted({(r4(x), r4(z)) for x, z in POSTS})
# each stair between two solid mud CHEEK WALLS, rising with it from 0.7 m at its foot, a pinnacled post at the foot of each
CHEEK, CH0 = 0.5, 0.7
CHK, FOOT = [], []
for nm, (e, u) in STAIRS.items():
    c, (dx, dz) = EDGE[e]
    fx, fz = edge_pt(e, u, L_ST)
    px, pz = -dz, dx
    for sg in (-1, 1):
        o = sg * (SW / 2 + CHEEK / 2)
        CHK.append(P4(fx + px * o, 0, fz + pz * o, math.atan2(-dz, dx)))
        FOOT.append(P4(fx + px * o - dx * 0.35, 0, fz + pz * o - dz * 0.35))
A("stair cheeks", {"type": "loft", "axis": "x", "sides": 12, "at": CHK,
                   "sections": [{"s": -0.35, "u": 0, "v": CH0 / 2, "a": CHEEK / 2, "b": CH0 / 2, "n": 4},
                                {"s": r4(L_ST + 0.3), "u": 0, "v": r4((PY + CH0) / 2), "a": CHEEK / 2, "b": r4((PY + CH0) / 2), "n": 4}]},
  about="the stairs' cheek walls of mud, rising with them")
A("stair foot posts", {"type": "prism", "plan": {"rect": [0.75, 0.75]}, "height": 1.25, "batter": {"out": 0.1}, "at": FOOT},
  about="the posts at the stairs' feet, their pinnacles")
A("stair foot pinnacles", {**pinnacle(0.34, 0.9, sides=8, smooth=1), "at": [[x, 1.2, z, 0] for x, _, z, _ in FOOT]})
A("platform posts", {"type": "prism", "plan": {"rect": [0.75, 0.75]}, "height": 1.25, "batter": {"out": 0.1}, "at": [P4(x, PY, z) for x, z in POSTS]},
  about="the posts along the parapet and at the stairs' heads (Wikipedia: each stair decorated with pinnacles)")
A("post pinnacles", {**pinnacle(0.34, 0.9, sides=8, smooth=1), "at": [P4(x, PY + 1.2, z) for x, z in POSTS]})

# ---------------------------------------------------------------- THE OUTER WALLS
def wall(name, face, c, a, b, h, t, holes=(), y0=PY, about=None, **kw):
    """a straight wall whose OUTER face looks `face` ("+x" north, "-x" south, "+z" east, "-z" west) on the line c, from a
    to b along the other axis; holes [(where along, w, sill, spring, head)] in the frame's coordinates"""
    sg = 1 if face[0] == "+" else -1
    yaw = {"+x": Q, "-x": -Q, "+z": 0.0, "-z": math.pi}[face]
    m = c - sg * t / 2
    start = (lambda p: b - p) if face in ("+x", "-z") else (lambda p: p - a)
    ops = sorted((op(start(p), w, s, sp, hd, glass=False) for p, w, s, sp, hd in holes), key=lambda o: o["at"])
    pl = wall_at(m, y0, (a + b) / 2, yaw, t) if face[1] == "x" else wall_at((a + b) / 2, y0, m, yaw, t)
    return A(name, {"type": "wall", "width": r4(b - a), "height": h, "thickness": t, "glass": False, "at": [pl], **({"openings": ops} if ops else {}), **kw}, about=about)

# the doors: the MAIN ENTRANCE on the north (its block below), a door into the north gallery, one into the hall's east end;
# two on the south; two in the west wall (into the women's gallery)
ZPORT, ZNST = 5.05, 15.4          # the main entrance's middle; the north stair tower's
NORTH_DOORS = [(ZPORT, 2.3, 4.0), (-12.0, 1.9, 3.4), (22.0, 1.9, 3.4)]
SOUTH_DOORS = [(10.5, 1.9, 3.4), (20.0, 1.9, 3.4)]
SOUTHC_DOORS = [(-12.0, 1.9, 3.4)]
WEST_DOORS = [(-9.0, 1.9, 3.4), (9.0, 1.9, 3.4)]
# the small windows of the hall's north and south walls (Wikipedia: small, irregular; they let in little light)
WIN = dict(w=0.55, sill=2.5, top=3.3)
def windows(lo, hi, doors, every=4.4, keep=1.8):
    n = max(1, round((hi - lo) / every))
    return [lo + (hi - lo) * (i + .5) / n for i in range(n) if all(abs(lo + (hi - lo) * (i + .5) / n - d[0]) > d[1] / 2 + keep for d in doors)]
NWIN = windows(HZ0 + 0.5, HZ1 - 0.5, NORTH_DOORS + [(ZNST, 5.0)])
SWIN = windows(ZSTEP + 0.5, HZ1 - 0.5, SOUTH_DOORS)
hole = lambda p, w, h: (p, w, 0, h, FLAT)
whole = lambda p: (p, WIN["w"], WIN["sill"], WIN["top"], FLAT)
# (the north stair tower lets onto the roof through a gap in the parapet: its landing at the roof's top)
ROOF_TOP = RY + RT
wall("north wall", "+x", XN, Z0, Z1, WH, T, [hole(p, w, h) for p, w, h in NORTH_DOORS] + [whole(p) for p in NWIN] +
     [(ZNST - 2.7 + 0.45 + 0.95 / 2, 0.95, ROOF_TOP, WH, FLAT)], about="the north wall: the main entrance, a door into the north gallery, one into the hall, small windows")
wall("south wall", "-x", XS, HZ0 - AT, Z1, WH, T, [hole(p, w, h) for p, w, h in SOUTH_DOORS] + [whole(p) for p in SWIN],
     about="the hall's south wall, its doors and small windows")
wall("court south wall", "-x", XSC, Z0, HZ0 - AT, WH, T, [hole(p, w, h) for p, w, h in SOUTHC_DOORS],
     about="the south wall of the court's half, 3.9 m further south than the hall's (the survey)")
wall("west wall", "-z", Z0, XSC + T, XN - T, WH, T, [hole(p, w, h) for p, w, h in WEST_DOORS], about="the west wall, behind the women's gallery")
# the MIHRAB niches: a pointed niche in the wall's inner face at each tower's foot -- the tower's own mass closes it 0.1 m in
MIHRAB = {"middle": (2.0, 3.0), "south": (1.5, 2.4), "north": (1.5, 2.4)}
TOWER_X = {"middle": 2.7, "south": -11.3, "north": 16.9}
wall("qibla wall", "+z", Z1, XS + T, XN - T, WH, TE, [(TOWER_X[k], w, 0, sp, POINTED) for k, (w, sp) in MIHRAB.items()],
     about="the QIBLA WALL, facing east over the market, a metre thick; a shallow pointed MIHRAB niche at the foot of each tower inside")

# ---------------------------------------------------------------- THE PRAYER HALL: nine walls of arches, ninety piers
def arcade(n, L, w, spring, pad=0.0):
    """n pointed arches w wide along a wall L long, the piers between them equal, `pad` of wall at both ends"""
    p = (L - 2 * pad - n * w) / (n - 1)
    return [op(pad + w / 2 + i * (w + p), w, 0, spring, POINTED, glass=False) for i in range(n)], p
HL = HX1 - HX0                                  # (49.7 m: the walls' length, north wall to south)
PIER_T = 0.85
ARCH_W, SPRING = 3.0, 4.2
HALL_Z = [r4(HZ0 + (HZ1 - HZ0) * k / 10) for k in range(1, 10)]
ops, pier_w = arcade(11, HL, ARCH_W, SPRING)
for k, z in enumerate(HALL_Z):
    A(f"hall arcade {k + 1}", {"type": "wall", "width": r4(HL), "height": RY, "thickness": PIER_T, "glass": False,
                               "at": [wall_at((HX0 + HX1) / 2, PY, z, 0.0, PIER_T)], "openings": ops},
      about=f"the prayer hall's nine walls parallel to the qibla, eleven pointed arches each nearly to the roof: NINETY massive piers ({PIER_T} x {pier_w:.2f} m)" if k == 0 else None)
A("hall west arcade", {"type": "wall", "width": r4(HL), "height": RY, "thickness": AT, "glass": False,
                       "at": [wall_at((HX0 + HX1) / 2, PY, HZ0 - AT / 2, math.pi, AT)], "openings": arcade(11, HL, 2.6, 3.6)[0]},
  about="the hall's west wall, opening on the court and the galleries")
# the court's arcades: the galleries' fronts
GN0, GS1, GW1 = CX1 + AT, CX0 - AT, CZ0 - AT    # (their outer faces: the galleries run from there to the outer walls)
A("court west arcade", {"type": "wall", "width": r4(CX1 - CX0 + 2 * AT), "height": RY, "thickness": AT, "glass": False,
                        "at": [wall_at((CX0 + CX1) / 2, PY, CZ0 - AT / 2, 0.0, AT)], "openings": arcade(13, CX1 - CX0 + 2 * AT, 2.2, 3.2, 1.0)[0]},
  about="the arcade of the WOMEN'S GALLERY, west of the court")
for s, nm, xc in ((1, "north", CX1 + AT / 2), (-1, "south", CX0 - AT / 2)):
    A(f"court {nm} arcade", {"type": "wall", "width": r4(CZ1 - CZ0), "height": RY, "thickness": AT, "glass": False,
                             "at": [wall_at(xc, PY, (CZ0 + CZ1) / 2, -s * Q, AT)], "openings": arcade(7, CZ1 - CZ0, 2.2, 3.2, 0.8)[0]},
      about="the galleries' arcades along the court" if nm == "north" else None)

# ---------------------------------------------------------------- THE SW STAIR TOWER (inside, at the hall's south-west corner)
ST = 0.45
SWT = dict(x0=XSC, x1=XS, z0=HZ0 - AT, z1=ZSTEP)     # (its outer faces; its north wall the hall's south wall's west end)
STH = 10.0                                            # its roof's top over the platform: the stair arrives at 7.5, a door's height under it
STP_H = STH + 0.6                                     # its walls, a low parapet round its roof
FL = [10, 10, 10, 10]; RISE = r4(ROOF_TOP / sum(FL)); SRUN, SLW, SGAP, SLD = 0.25, 1.3, 0.3, 0.75
wall("sw stair tower south wall", "-x", XSC, SWT["z0"], SWT["z1"], STP_H, ST)
wall("sw stair tower east wall", "+z", SWT["z1"], XSC + ST, XS, STP_H, ST)
LANE_A = XS - ST - SLW / 2 - 0.05                    # (the first flight's lane, along the north wall)
wall("sw stair tower west wall", "-z", SWT["z0"], XSC + ST, XS, STP_H, ST,
     [(LANE_A, 1.1, 0, 2.3, FLAT), (LANE_A - SLW - SGAP, 1.0, ROOF_TOP, ROOF_TOP + 2.1, FLAT)],
     about="the SW stair tower's west wall: a door from the south gallery, and one at the top onto the galleries' roof")
wall("sw stair tower north wall", "+x", XS, SWT["z0"], SWT["z1"], STP_H, ST)
A("sw roof stair", switchback(FL, RISE, SRUN, SLW, SGAP, SLD, P4(LANE_A, PY, SWT["z0"] + ST + SLD, -Q)),
  about="the SOUTH-WEST STAIR TOWER's switchback stair, from the galleries to the roof (Wikipedia: at the prayer hall's south-west corner)")
A("sw stair tower roof", {"type": "prism", "plan": {"rect": [r4(XS - XSC), r4(SWT["z1"] - SWT["z0"])]}, "height": 0.4, "flatRoof": True,
                          "at": [P4((XS + XSC) / 2, PY + STH - 0.4, (SWT["z0"] + SWT["z1"]) / 2)]}, about="its flat roof, set inside its walls' low parapet")

# ---------------------------------------------------------------- THE NORTH STAIR TOWER (outside, by the main entrance)
NT = dict(x0=XN, x1=XN + 3.45, z0=ZNST - 2.7, z1=ZNST + 2.7)
NLD = 0.95                        # (its landings deeper: the top one lets onto the roof through the north wall)
NLANE_A = NT["x1"] - ST - SLW / 2 - 0.05
wall("north stair tower north wall", "+x", NT["x1"], NT["z0"], NT["z1"], STP_H, ST, about="the NORTH STAIR TOWER, reached only from outside (Wikipedia)")
wall("north stair tower west wall", "-z", NT["z0"], XN, NT["x1"] - ST, STP_H, ST, [(NLANE_A, 1.1, 0, 2.3, FLAT)])
wall("north stair tower east wall", "+z", NT["z1"], XN, NT["x1"] - ST, STP_H, ST)
A("north roof stair", switchback(FL, RISE, 0.26, SLW, SGAP, NLD, P4(NLANE_A, PY, NT["z0"] + ST + NLD, -Q)),
  about="its switchback stair, from the platform to the roof: arriving by the gap in the north wall's parapet")
A("north stair tower roof", {"type": "prism", "plan": {"rect": [r4(NT["x1"] - XN), r4(NT["z1"] - NT["z0"])]}, "height": 0.4, "flatRoof": True,
                             "at": [P4((XN + NT["x1"]) / 2, PY + STH - 0.4, ZNST)]})
# (over the north wall's parapet the tower is closed by a wall of its own, the roof door running on up through it)
wall("north stair tower south wall", "+x", XN, NT["z0"], NT["z1"], r4(STP_H - WH), T, [(ZNST - 2.7 + 0.45 + 0.95 / 2, 0.95, 0, r4(ROOF_TOP + 2.1 - WH), FLAT)], y0=PY + WH)

# ---------------------------------------------------------------- THE ROOFS: hall and galleries, walked; their vents
holes_court = [(CX0 - AT, CZ0 - AT, CX1 + AT, CZ1)]
rects = [(HX0, HZ0 - AT, HX1, HZ1)] + tiles(XSC + T, Z0 + T, HX1, HZ0 - AT, holes_court)
D.slabs("roof", split(rects, 14.0), PY + RY, h=RT, walked=True, about="the flat roofs of mud on palm-wood beams, walked on (reached by the two stair towers)")
VENTS = []
for k in range(10):
    z = (([HZ0] + HALL_Z)[k] + (HALL_Z + [HZ1])[k]) / 2          # (over the aisles, between the walls of arches)
    for i in range(10):
        VENTS.append(P4(HX0 + 2.5 + (HL - 5.0) * (i + (0.5 if k % 2 else 0.0)) / 9.5, PY + ROOF_TOP, z))
A("roof vents", {"type": "column", "radius": 0.2, "height": 0.14, "sides": 6, "at": VENTS},
  about="the vents through the hall's roof, a hundred over its aisles...")
A("vent bowls", {"type": "dome", "radius": 0.27, "thickness": 0, "sides": 8, "head": {"profile": "semicircular"}, "at": [[x, r4(y + 0.14), z, 0] for x, y, z, _ in VENTS]},
  about="...each capped by an upturned fired bowl, lifted off in the heat (Wikipedia)")
A("prayer hall", {"type": "interior", "plan": {"rect": [r4(HL), r4(HZ1 - HZ0)]}, "height": RY, "at": [P4((HX0 + HX1) / 2, PY, (HZ0 + HZ1) / 2)]},
  about="the prayer hall, dim among its ninety piers, its floor of sand")
A("women's gallery", {"type": "interior", "plan": {"rect": [r4(HX1 - XSC - T), r4(GW1 - Z0 - T)]}, "height": RY, "at": [P4((HX1 + XSC + T) / 2, PY, (Z0 + T + GW1) / 2)]})
A("north gallery", {"type": "interior", "plan": {"rect": [r4(HX1 - GN0), r4(CZ1 - GW1)]}, "height": RY, "at": [P4((HX1 + GN0) / 2, PY, (CZ1 + GW1) / 2)]})
A("south gallery", {"type": "interior", "plan": {"rect": [r4(GS1 - XSC - T), r4(CZ1 - GW1)]}, "height": RY, "at": [P4((GS1 + XSC + T) / 2, PY, (CZ1 + GW1) / 2)]})

# ---------------------------------------------------------------- THE QIBLA TOWERS (sahel.mud_block, pilasters, the eggs)
# (x middle -- the survey's --, width at the foot, projection out of the wall at the foot, body's height over the platform)
TOWERS = {"middle": (2.7, 7.0, 4.6, 13.2), "south": (-11.3, 6.2, 3.9, 11.6), "north": (16.9, 6.2, 3.9, 11.6)}
TBW, TBD = 0.75, 0.9              # the towers' batter: each side, the front
EGGS, TPIL = [], {}
for nm, (tx, tw, tp, th) in TOWERS.items():
    d = tp + TE - 0.1             # (its back 0.1 inside the qibla wall's inner face)
    A(f"{nm} tower", {**mud_block(tw, d, th, TBW, TBD, n=4.0, round_top=0.3), "at": [P4(tx, PY, Z1 - TE + 0.1 + d / 2)]},
      about="the middle QIBLA TOWER, about 16 m (Wikipedia) -- battered, its corners and edges soft, the mihrab at its foot inside" if nm == "middle" else
            "a qibla tower, box-like and battered")
    # three pilasters up its front (and through its top as pinnacles), the middle one the tall SPIRE with the egg
    zf = Z1 + tp                  # (its front's foot)
    fins = [tx - tw * 0.33, tx, tx + tw * 0.33]
    TPIL[nm] = (fins, zf, th)
    big = 3.0 if nm == "middle" else 2.4
    A(f"{nm} tower spire", {**pilaster(1.3, 0.7, th, top=0.55, back=0.5, cone=big, n=3.0, lean=TBD), "at": [P4(tx, PY, zf)]},
      about="the middle pilaster up the tower's front, running on into the tall CONICAL PINNACLE that carries the ostrich egg" if nm == "middle" else None)
    A(f"{nm} tower pilasters", {**pilaster(0.95, 0.55, th - 0.1, top=0.4, back=0.5, cone=1.5, n=3.0, lean=TBD * (th - 0.1) / th), "at": [P4(u, PY, zf) for u in (fins[0], fins[2])]})
    # (the spire's tip: its cone's foot `th` up, its tip `big` over that, over the pilaster's middle, which has leant back with the face)
    EGGS.append(P4(tx, PY + th + big - 0.08, zf - TBD + (0.55 - 0.5) / 2))
    # the back corners' pinnacles, on the tower's top behind its front
    A(f"{nm} tower pinnacles", {**pinnacle(0.5, 1.6), "at": [P4(tx + s * (tw / 2 - TBW - 0.6), PY + th - 0.05, Z1 + 0.2) for s in (-1, 1)]})
A("ostrich eggs", {**egg(0.13), "at": EGGS}, about="the OSTRICH EGGS on the towers' spires (Wikipedia): purity and fertility")

# ---------------------------------------------------------------- PILASTER-BUTTRESSES along every wall, corner buttresses
PW, POUT, PTOP = 0.85, 0.6, 0.38  # (width, out at the foot, out at the parapet)
PH_ = WH + 0.3
def spread(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]
tw_ = {nm: (tx, tw / 2 + 0.6) for nm, (tx, tw, tp, th) in TOWERS.items()}
EAST = []
segs = [(XS + 1.6, TOWERS["south"][0] - 3.7, 5), (TOWERS["south"][0] + 3.7, TOWERS["middle"][0] - 4.1, 4),
        (TOWERS["middle"][0] + 4.1, TOWERS["north"][0] - 3.7, 4), (TOWERS["north"][0] + 3.7, XN - 1.6, 5)]
for a, b, n in segs: EAST += spread(a, b, n)
def run(a, b, every, holes, gap):
    n = max(1, round((b - a) / every))
    return [a + (b - a) * i / n for i in range(n + 1) if all(abs(a + (b - a) * i / n - h) > gap for h in holes)]
NORTH_B = run(Z0 + 2.2, Z1 - 2.2, 3.0, [p for p, w, h in NORTH_DOORS] + [ZNST], 2.4)
NORTH_B = [z for z in NORTH_B if abs(z - ZPORT) > 3.2 and abs(z - ZNST) > 3.2]
SOUTH_B = run(ZSTEP + 1.6, Z1 - 2.2, 3.0, [p for p, w, h in SOUTH_DOORS], 1.5)
SOUTHC_B = run(Z0 + 2.2, HZ0 - AT - 0.4, 3.0, [p for p, w, h in SOUTHC_DOORS], 1.5)
WEST_B = run(XSC + 2.2, XN - 2.2, 3.0, [p for p, w, h in WEST_DOORS], 1.5)
BUTT = ([P4(x, PY, Z1, 0) for x in EAST] + [P4(XN, PY, z, Q) for z in NORTH_B] + [P4(XS, PY, z, -Q) for z in SOUTH_B] +
        [P4(XSC, PY, z, -Q) for z in SOUTHC_B] + [P4(x, PY, Z0, math.pi) for x in WEST_B])
A("buttresses", {**pilaster(PW, POUT, PH_, top=PTOP, back=0.35, cone=1.5, n=3.0), "at": BUTT},
  about=f"the PILASTER-BUTTRESSES along every wall, rounded and battered, each rising over the parapet into its pinnacle -- {len(EAST)} on the qibla wall (Wikipedia: eighteen)")
CORN = [(x + sx * 0.65, z + sz * 0.65, sx, sz) for x, z, sx, sz in ((XN, Z0, 1, -1), (XN, Z1, 1, 1), (XS, Z1, -1, 1), (XSC, Z0, -1, -1), (XSC, ZSTEP, -1, 1))]
# (each set out 0.65 past its corner: it stands round the corner, not in the rooms)
CB, CBH = 2.4, WH + 1.0
A("corner buttresses", {**mud_block(CB, CB, CBH, 0.35, 0.35, n=3.5, round_top=0.25), "at": [P4(x, PY, z) for x, z, sx, sz in CORN]},
  about="the rectangular buttresses at the corners (Wikipedia), with torons and pinnacles")
A("corner pinnacles", {**pinnacle(0.8, 2.2), "at": [P4(x, PY + CBH - 0.05, z) for x, z, sx, sz in CORN]})

# ---------------------------------------------------------------- THE MAIN ENTRANCE (north) and the stair towers' crowns
PZW, PZD, PZH = 5.2, 3.3, WH + 2.2
wall("main entrance", "+x", XN + PZD, ZPORT - PZW / 2, ZPORT + PZW / 2, PZH, PZD, [(ZPORT, 2.3, 0, 4.0, FLAT)],
     about="the MAIN ENTRANCE (Wikipedia: on the north side), a block of its own standing out of the north wall")
A("entrance pilasters", {**pilaster(0.8, 0.5, PZH, top=0.35, back=0.3, cone=1.6), "at": [P4(XN + PZD, PY, ZPORT + s * d, Q) for s in (-1, 1) for d in (2.05, 1.0)]},
  about="its pilasters, rising over it into pinnacles")
STP = [(NT["x0"] + 0.3, z) for z in (NT["z0"] + 0.25, NT["z1"] - 0.25)] + \
      [(x, z) for x in (XSC + 0.25, XS - 0.25) for z in (SWT["z0"] + 0.25,)]
A("stair tower pinnacles", {**pinnacle(0.42, 1.4), "at": [P4(x, PY + STP_H - 0.05, z) for x, z in STP]})
# the stair towers' outer corners: rounded pilasters running up into pinnacles (soft corners, as the mud weathers)
SCOR = [(NT["x1"], NT["z0"], 1, -1), (NT["x1"], NT["z1"], 1, 1), (XSC, SWT["z0"], -1, -1)]
A("stair tower corners", {**pilaster(1.1, 0.55, STP_H, top=0.4, back=0.45, cone=1.4), "at": [P4(x, PY, z, math.atan2(sx, sz)) for x, z, sx, sz in SCOR]},
  about="the stair towers' outer corners, rounded pilasters rising into pinnacles")

# ---------------------------------------------------------------- TORONS: rows of palm sticks out of everything outside
ROWS = [r4(PY + 1.3 + 1.25 * k) for k in range(6)]   # (rows 1.25 m apart, to 10.55 over the market: under the parapet's top)
TOR = []
def near(v, pts, g): return any(abs(v - p) < g for p in pts)
def door_skip(v, y, doors, extra=1.0):
    return any(abs(v - p) < w / 2 + 0.45 and y < PY + h + extra for p, w, h in doors)
win_skip = lambda v, y, ws: any(abs(v - p) < 0.65 for p in ws) and PY + WIN["sill"] - 0.4 < y < PY + WIN["top"] + 0.4
# the qibla wall between the towers and the pilasters
TOR += torons((XS + 1.6, Z1), (XN - 1.6, Z1), ROWS, (0, 0), every=0.8, ends=0.0,
              skip=lambda u, y: near(XS + 1.6 + u, EAST, 0.55) or any(abs(XS + 1.6 + u - tx) < g + 0.4 for tx, g in tw_.values()))
TOR += torons((XN, Z0 + 1.6), (XN, Z1 - 1.6), ROWS, (0, 0), every=1.0, ends=0.0,
              skip=lambda u, y: near(Z0 + 1.6 + u, NORTH_B, 0.6) or abs(Z0 + 1.6 + u - ZPORT) < PZW / 2 + 0.3 or abs(Z0 + 1.6 + u - ZNST) < 2.8
              or door_skip(Z0 + 1.6 + u, y, NORTH_DOORS) or win_skip(Z0 + 1.6 + u, y, NWIN))
TOR += torons((XS, ZSTEP + 1.4), (XS, Z1 - 1.6), ROWS, (0, 0), every=1.0, ends=0.0,
              skip=lambda u, y: near(ZSTEP + 1.4 + u, SOUTH_B, 0.6) or door_skip(ZSTEP + 1.4 + u, y, SOUTH_DOORS) or win_skip(ZSTEP + 1.4 + u, y, SWIN))
TOR += torons((XSC, Z0 + 1.6), (XSC, SWT["z1"] - 1.4), ROWS, (0, 0), every=1.0, ends=0.0,
              skip=lambda u, y: near(Z0 + 1.6 + u, SOUTHC_B, 0.6) or door_skip(Z0 + 1.6 + u, y, SOUTHC_DOORS))
TOR += torons((XSC + 1.6, Z0), (XN - 1.6, Z0), ROWS, (0, 0), every=1.0, ends=0.0,
              skip=lambda u, y: near(XSC + 1.6 + u, WEST_B, 0.6) or door_skip(XSC + 1.6 + u, y, WEST_DOORS))
# the stair towers' and the main entrance's outer faces
SROWS = [r4(PY + 1.3 + 0.8 * k) for k in range(11)]
for a, b, c in (((NT["x1"], NT["z0"] + 0.5), (NT["x1"], NT["z1"] - 0.5), (XN, ZNST)), ((XN + 0.9, NT["z0"]), (NT["x1"] - 0.5, NT["z0"]), (XN, ZNST)),
                ((XN + 0.9, NT["z1"]), (NT["x1"] - 0.5, NT["z1"]), (XN, ZNST)), ((XSC, SWT["z0"] + 0.5), (XSC, SWT["z1"] - 1.4), (XS, 2.0)), ((XSC + 1.6, SWT["z1"]), (XS - 0.3, SWT["z1"]), (XS, 2.0)),
                ((XN + 0.6, ZPORT - PZW / 2), (XN + PZD - 0.5, ZPORT - PZW / 2), (XN, ZPORT)), ((XN + 0.6, ZPORT + PZW / 2), (XN + PZD - 0.5, ZPORT + PZW / 2), (XN, ZPORT))):
    TOR += torons(a, b, SROWS, c, every=0.9, ends=0.0, skip=lambda u, y, a=a: (abs(a[1] - NT["z0"]) < 0.01 and y < PY + 3.6 and u > 0.6))
# the towers: a row every 0.7 m up their fronts and sides, staggered, as at Djenne
for nm, (tx, tw, tp, th) in TOWERS.items():
    ys = [PY + 1.0 + 0.7 * k for k in range(int((th - 1.3) / 0.7))]
    ins = batter_inset(th, TBD, y0=PY); insw = batter_inset(th, TBW, y0=PY)
    fins, zf, _ = TPIL[nm]
    TOR += torons((tx - tw / 2 + 0.5, zf), (tx + tw / 2 - 0.5, zf), ys, (tx, Z1), every=0.55, ends=0.2, inset=ins, stagger=True,
                  skip=lambda u, y, x0=tx - tw / 2 + 0.5, ps=fins: near(x0 + u, ps, 0.75))
    for s in (-1, 1):
        xs = tx + s * tw / 2
        TOR += torons((xs, Z1 + 0.4), (xs, zf - 1.4), ys, (tx, Z1), every=0.6, ends=0.15, inset=insw, stagger=True)
    # the pilasters' fronts: a stick out of each at every row
    for u, (o, t_) in zip(fins, ((0.55, 0.4), (0.7, 0.55), (0.55, 0.4))):
        f = face_out(o, t_, th, PY)
        for y in ys[::2]:
            TOR.append(P4(u, y - 0.055, zf - ins(y) + f(y) + 0.15, 0.0))
# the pilaster-buttresses' fronts
f = face_out(POUT, PTOP, PH_, PY)
for bx, _, bz, yaw in BUTT:
    nx, nz = math.sin(yaw), math.cos(yaw)
    for y in ROWS:
        dd = f(y) + 0.15
        TOR.append(P4(bx + nx * dd, y - 0.055, bz + nz * dd, yaw))
# the corner buttresses' two outer faces
for x, z, sx, sz in CORN:
    ins = batter_inset(CBH, 0.35, y0=PY)
    for (a, b, away) in (((x + sx * CB / 2, z - CB / 2 + 0.35), (x + sx * CB / 2, z + CB / 2 - 0.35), (x, z)),
                         ((x - CB / 2 + 0.35, z + sz * CB / 2), (x + CB / 2 - 0.35, z + sz * CB / 2), (x, z))):
        TOR += torons(a, b, ROWS + [PY + 9.3], away, every=0.55, ends=0.0, inset=ins)
A("torons", toron_part(TOR), about="the TORONS: rows of rodier-palm sticks standing 60 cm out of the walls, towers, pilasters and corner buttresses -- the masons' scaffolding for the yearly re-plastering")
# the gutters: half-pipes of fired clay through the parapet, throwing the roofs' water clear of the walls
GUT, GY = [], [PY + ROOF_TOP + 0.2]
GUT += torons((XS + 2.0, Z1), (XN - 2.0, Z1), GY, (0, 0), every=4.8, skip=lambda u, y: any(abs(XS + 2.0 + u - tx) < g + 0.5 for tx, g in tw_.values()) or near(XS + 2.0 + u, EAST, 0.6))
GUT += torons((XN, Z0 + 3.0), (XN, Z1 - 3.0), GY, (0, 0), every=5.5, skip=lambda u, y: abs(Z0 + 3.0 + u - ZPORT) < 3.4 or abs(Z0 + 3.0 + u - ZNST) < 3.2 or near(Z0 + 3.0 + u, NORTH_B, 0.6))
GUT += torons((XS, ZSTEP + 2.0), (XS, Z1 - 3.0), GY, (0, 0), every=5.5, skip=lambda u, y: near(ZSTEP + 2.0 + u, SOUTH_B, 0.6))
GUT += torons((XSC, Z0 + 3.0), (XSC, SWT["z0"] - 1.0), GY, (0, 0), every=5.5, skip=lambda u, y: near(Z0 + 3.0 + u, SOUTHC_B, 0.6))
GUT += torons((XSC + 3.0, Z0), (XN - 3.0, Z0), GY, (0, 0), every=5.5, skip=lambda u, y: near(XSC + 3.0 + u, WEST_B, 0.6))
A("gutters", toron_part(GUT, out=1.0, embed=0.35, t=0.24, about="the fired-clay gutters through the parapet, throwing the rain clear of the mud"))

# ---------------------------------------------------------------- THE MARKET SQUARE in front (east)
MZ0, MZ1, MX0, MX1 = PZ1 + 0.7, PZ1 + 24.0, PX0 - 4.0, PX1 + 4.0
A("market square", {"type": "box", "width": r4(MX1 - MX0), "length": r4(MZ1 - MZ0), "height": 0.03, "walked": True, "at": [P4((MX0 + MX1) / 2, 0, (MZ0 + MZ1) / 2)]},
  about="the MARKET SQUARE before the qibla front, its Monday market")
STALLS = [(x, z) for z in (MZ0 + 9.5, MZ0 + 16.5) for x in [MX0 + 4.0 + 5.2 * i for i in range(14)] if abs(x - STAIRS["east stair"][1]) > 6.0 and x < MX1 - 3.0]
SWW, SWD, SHH = 2.8, 2.4, 2.1
A("stall posts", {"type": "column", "radius": 0.06, "height": SHH, "sides": 4,
                  "at": [P4(x + sx * (SWW / 2 - 0.1), 0.03, z + sz * (SWD / 2 - 0.1)) for x, z in STALLS for sx in (-1, 1) for sz in (-1, 1)]},
  about="the market's stalls: palm-wood posts...")
A("stall mats", {"type": "box", "width": SWW + 0.3, "length": SWD + 0.3, "height": 0.06, "at": [P4(x, SHH + 0.03, z) for x, z in STALLS]},
  about="...under mats of woven palm against the sun")

D.first(["platform"])
FACTS = {"platform": {"parts": ["platform"], "length": r4(PZ1 - PZ0), "width": r4(PX1 - PX0), "top": PY, "src": "OSM ways 876612216/876612217; Wikipedia ~75 x 75 m, 3 m"},
         "mosque": {"parts": ["north wall", "south wall", "west wall", "qibla wall"], "length": r4(XN - XSC), "width": r4(Z1 - Z0), "src": "OSM relation 11916275"},
         "prayer hall": {"parts": ["prayer hall"], "length": r4(HL), "width": r4(HZ1 - HZ0), "src": "Wikipedia 50 x 26 m"},
         "court": {"length": r4(CX1 - CX0), "width": r4(CZ1 - CZ0), "src": "OSM inner ring; Wikipedia 46 x 20 m"},
         "piers": {"parts": ["hall arcade *"], "count": 90, "src": "Wikipedia: ninety pillars, nine walls"},
         "middle tower": {"parts": ["middle tower spire"], "top": r4(PY + TOWERS["middle"][3] + 3.0), "src": "Wikipedia: around 16 m"},
         "qibla buttresses": {"parts": ["buttresses"], "count": len(EAST), "src": "Wikipedia: eighteen"}}
SIGNATURE = ["platform", "north stair", "qibla wall", "middle tower", "middle tower spire", "ostrich eggs", "buttresses", "corner buttresses",
             "torons", "hall arcade 1", "vent bowls", "court west arcade", "sw roof stair", "north roof stair", "market square"]
ABOUT = ("THE GREAT MOSQUE OF DJENNE (Mali), the largest mud-brick building in the world, rebuilt in 1906-07 in the Sudano-Sahelian style "
         "(+x north, +z east), on its plan from OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0): the PLATFORM 70 x 77 m and 3 m over the "
         "market, its low parapet with pinnacled posts, six stairs; the mosque 55 x 53 m -- the PRAYER HALL (50 x 26 m) in its east half, its roof "
         "on nine walls of pointed arches, NINETY massive piers, a hundred roof vents under upturned bowls; the COURT (46 x 22 m) west of it with "
         "galleries round three sides, the women's to the west; the roof reached by two square STAIR TOWERS (the south-west one from inside, the "
         "north one from outside only); the QIBLA WALL facing east over the market square with its THREE BOX-LIKE TOWERS, battered and soft-edged, "
         "the middle one about 16 m, each with a tall conical pinnacle carrying an OSTRICH EGG; eighteen rounded PILASTER-BUTTRESSES between them "
         "rising over the parapet as pinnacles, and along every wall; rectangular corner buttresses; the main entrance on the north; the TORONS -- "
         "rows of palm sticks -- all over the outside; fired-clay gutters; one smooth plaster of banco mud. (code/tools/archgen/djenne.py, sahel.py)")
D.write("assets/architecture/djenne.json", name="Great Mosque of Djenne", about=ABOUT, params={"detail": 4}, era="1907-today", region="West Africa",
        railing={"type": "stone", "height": 1.0}, facts=FACTS, signature=SIGNATURE)

TOWER_PARTS = [f"{n} tower{k}" for n in TOWERS for k in ("", " pilasters", " spire", " pinnacles")]
rules = [
    {"parts": ["ostrich eggs"], "pattern": "stone/plaster", "palette": "plaster-white", "_about": "the ostrich eggs, white"},
    {"parts": ["torons", "stall posts", "stall mats"], "pattern": "timber/boards", "palette": "toron-palm", "_about": "the rodier-palm sticks, the stalls' posts and mats, grey-brown"},
    {"parts": ["gutters", "vent bowls"], "pattern": "stone/plaster", "palette": "fired-clay", "_about": "fired clay"},
    {"parts": ["market square"], "pattern": "stone/sand", "palette": "djenne-banco", "_about": "the market's beaten earth"},
    {"surface": "floor", "side": "in", "pattern": "stone/sand", "palette": "djenne-banco", "_about": "the prayer hall's floor of sand"},
    {"parts": ["platform"] + list(STAIRS), "surface": "floor", "pattern": "stone/sand", "palette": "djenne-banco"},
    {"parts": [f"hall arcade {k + 1}" for k in range(9)] + ["hall west arcade", "court west arcade", "court north arcade", "court south arcade"],
     "pattern": "stone/plaster", "palette": "mud-plaster", "_about": "the walls of arches and their piers: mud all through, darker (their arches' soffits are not ceilings)"},
    {"parts": ["qibla wall"], "surface": "ceiling", "pattern": "stone/plaster", "palette": "mud-plaster", "_about": "the mihrab niches' heads: mud"},
    {"surface": "wall", "side": "in", "pattern": "stone/plaster", "palette": "mud-plaster", "_about": "inside, the same mud, unrenewed and darker"},
    {"surface": "ceiling", "pattern": "timber/boards", "palette": "toron-palm", "_about": "the palm-wood beams and mats under the roof"},
    {"pattern": "stone/plaster", "palette": "djenne-banco", "_about": "everything else: banco, the mud of the Bani's floodplain mixed with rice husk and shea butter, smoothed by hand each spring"}]
fin = {"name": "Great Mosque of Djenne", "building": "architecture/djenne",
       "_about": "Djenne (written by code/tools/archgen/djenne.py): one warm smooth mud plaster (banco) over everything, the palm-stick torons grey-brown, the ostrich eggs white, fired-clay gutters and vent bowls.",
       "stone": {"color": "#b48a5e", "accent": "#a07a50", "pat": "plaster"}, "rules": rules}
write_json("assets/finishes/djenne.json", fin)
changed = index_add(("Architecture", "architecture/djenne"), ("Finishes", "finishes/djenne"))
print("djenne: parts", len(D.parts), "torons", len(TOR), "vents", len(VENTS), "east buttresses", len(EAST), "index", "added" if changed else "unchanged")
import interiors; interiors.apply("djenne")   # inside (interiors.py)
