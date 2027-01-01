# NEUSCHWANSTEIN CASTLE (Schwangau, Bavaria; Ludwig II, 1869-86, Eduard Riedel / Georg von Dollmann / Julius Hofmann,
# after Christian Jank's stage designs) AS IT STANDS, on its narrow crag over the Poellat gorge -- REBUILT 2026-12-22 on its
# survey: every building's plan from OpenStreetMap (code/tools/archgen/osm/neuschwanstein.json, (c) OpenStreetMap contributors,
# ODbL 1.0), in the frame of the ridge (osmplan Site yaw 23.5: x along the ridge to the east-north-east, the gatehouse at
# +x, the Palas at -x; z across it, +z the gorge side, south-south-east); the facts from Wikipedia (de, en).
#
#   THE CRAG: the ridge's rock stepping down -- the UPPER COURT's level (UY) under the Palas, the Bower, the Knights' House;
#     the LOWER COURT 6 m lower (LY) under the Square Tower and the gatehouse; the forecourt and the approach road on the
#     north-east, the wooded mountain falling steeply to the Poellat gorge on the south and west (its line from OSM), the
#     sheer cliff faces under the walls bare rock. The Marienbruecke crosses the gorge at (-144, 255) -- the postcard view.
#   THE GATEHOUSE (Torbau, OSM): red brick outside, symmetrical, the gate through its middle risalit under a STEPPED GABLE,
#     a crenellated cornice round its roof, two round STAIR TOWERS at its outer corners (newel stairs to its two upper
#     floors -- the upper one Ludwig's first lodging).
#   THE LOWER COURT: the gallery building and the SQUARE TOWER (Viereckturm, 45 m, its viewing platform reached by a newel
#     stair) on the north, a low wall on the south open to the mountains, on the west the EMBANKMENT with the polygonal
#     bulge of the unbuilt chapel's choir, and the FLIGHT up it to the upper court.
#   THE UPPER COURT: the KNIGHTS' HOUSE (Ritterhaus, three storeys) on the north with its arcaded gallery, the gallery to
#     the Square Tower, its round turret; the BOWER (Kemenate, three storeys) on the south with its square tower and covered
#     balcony; the PALAS on the west.
#   THE PALAS: five storeys, two cuboids joined at a flat angle (the east wing along the ridge, the west wing turned 10
#     degrees over the cliff), each under its own steep slate roof, the court gable (the Singers' Hall's) and the west gable
#     over the gorge; the NORTH STAIR TOWER in the angle (the main stair: a newel to every floor), 62 m over the court with
#     its slender stair turret, the south stair tower in the other angle; corbelled turrets with tall cones on the west
#     front's corners and the court front's; the two-storey BALCONY (Soller) on the west front. Inside: floors on every
#     storey; the THRONE HALL in the west wing (third and fourth upper floors, 13 m high, ~20 x 14 m) with its APSE, two
#     tiers of columns and the gallery round it; the SINGERS' HALL (27 x 10 m) on the east wing's fourth upper floor.
#   White limestone fronts (Romanesque arcaded windows: biforia, triforia), blue-grey slate, gilt finials.
# ESTIMATED: the heights of floors and eaves (OSM's heights as a guide: Palas 45, Torbau 22, Kemenate 18 + 5, Ritterhaus
# 23), the court levels (the upper 6 m over the lower), the ground beyond the walls (shaped to the gorge's line).
# NOT BUILT: the frescoes, the knight and lion on the gables, the dormers, the interiors' partitions and furnishings (the
# rooms are open floors), the gatehouse's limestone court front (all brick here).
# Writes assets/architecture/neuschwanstein.json and assets/finishes/neuschwanstein.json, lists both in assets/index.json.
#     python3 code/tools/archgen/neuschwanstein.py
import os, sys, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, write_json, index_add, r4
from osmplan import ATTRIBUTION
from brickgothic import ccw, faces, stepped_gable
from historicism import gable, parapets, flight, place
from curtain import inset_world
from revival import lights, light_row, facade, along, face_toward, polygon, newel_tower, corbel_turret, crag, spruces, centroid

D = Doc(); A = D.add
Q = math.pi / 2
ROUND = {"profile": "semicircular"}
LY, UY = 64.0, 70.0                     # the lower and the upper court (the gorge's stream at 0)
RNG = random.Random(23)
WARN = lambda m: print("  warning:", m, file=sys.stderr)
pts_ = lambda P: [[r4(x), r4(z)] for x, z in P]


def encl(name, P, y0, H, splits, per_face, t=1.0, about=None, **kw):
    P = ccw(P)
    A(name, {"type": "enclosure", "plan": {"points": pts_(P)}, "thickness": t, "height": r4(H), "glass": True, "interior": True, "courses": True,
             "faces": facade(P, splits, per_face), "at": [[0, r4(y0), 0, 0]], **kw}, about=about)
    return P


def prism(name, P, y0, h, about=None, **kw):
    A(name, {"type": "prism", "plan": {"points": pts_(ccw(P))}, "height": r4(h), "at": [[0, r4(y0), 0, 0]], **kw}, about=about)


def roof_along(name, a, b, width, y, pitch, form="gable", overhang=.3, about=None):
    """a roof whose ridge runs from a to b (its middle line), `width` across (malbork.py's)"""
    A(name, {"type": "roof", "form": form, "width": r4(width), "length": r4(math.dist(a, b)), "pitch": pitch, "overhang": overhang,
             "at": [[r4((a[0] + b[0]) / 2), r4(y), r4((a[1] + b[1]) / 2), r4(math.atan2(b[0] - a[0], b[1] - a[1]))]]}, about=about)


def band(a, b, t, inward):
    """the strip t wide along a -> b on the side `inward` (a unit (x, z)): a parapet's plan"""
    return [a, b, (b[0] + inward[0] * t, b[1] + inward[1] * t), (a[0] + inward[0] * t, a[1] + inward[1] * t)]


def door(at, w=1.4, h=2.8):
    return {"at": r4(at), "width": w, "sill": 0, "springing": r4(h - w / 2), "head": ROUND, "glass": False}


def nrm(v):
    L = math.hypot(*v); return (v[0] / L, v[1] / L)


# ================================================================================================ THE PLAN (OSM, frame)
# THE PALAS: the west wing a rectangle on OSM's corners (A north-west, B north-east, C south-east, D south-west), turned
# ~10 degrees from the ridge; the east wing on to the court front (x -37.3), with its north annex
A_ = (-94.7, -8.0); B0 = (-78.2, -10.9); D0 = (-90.7, 13.7)
EX = nrm((B0[0] - A_[0], B0[1] - A_[1])); EZ = (-EX[1], EX[0])         # (the west wing's own axes: x toward the court, z toward the gorge)
WLX = math.dist(A_, B0); WLZ = (D0[0] - A_[0]) * EZ[0] + (D0[1] - A_[1]) * EZ[1]
B_ = (A_[0] + EX[0] * WLX, A_[1] + EX[1] * WLX); D_ = (A_[0] + EZ[0] * WLZ, A_[1] + EZ[1] * WLZ); C_ = (B_[0] + EZ[0] * WLZ, B_[1] + EZ[1] * WLZ)
WC = ((A_[0] + C_[0]) / 2, (A_[1] + C_[1]) / 2); WYAW = math.atan2(-EX[1], EX[0])      # (local x -> (cos, -sin) = EX)
def wl(x, z):
    """the west wing's local (x along EX, z along EZ, from its middle) in the frame"""
    return (WC[0] + x * EX[0] + z * EZ[0], WC[1] + x * EX[1] + z * EZ[1])
W_P = [A_, B_, C_, D_]
E_P = [B_, (-66.6, -9.2), (-52.6, -9.2), (-52.6, -13.4), (-37.3, -13.4), (-37.3, 5.7), (-71.2, 5.7), C_]
PT = 1.0                                         # (the Palas's walls)
PS = [5.0, 4.5, 5.0, 5.5]                        # (its storeys: ground, first, second, third upper floors; the fourth the rest)
PL = [5.0, 9.5, 14.5, 20.0]                      # (their floors over the court)
PH = 27.5                                        # (the eaves)
# the north stair tower in the angle, against the east wing's north face; the south one in the other angle
_e = nrm((-66.6 - B_[0], -9.2 - B_[1])); _n = (_e[1], -_e[0])            # (that face's direction and outward normal: north)
NT_R, NT_SIDES = 3.7, 12
_ap = NT_R * math.cos(math.pi / NT_SIDES)
_q = (B_[0] + _e[0] * 3.4, B_[1] + _e[1] * 3.4)                             # (where its door meets the face)
NTC = (_q[0] + _n[0] * (_ap - .5), _q[1] + _n[1] * (_ap - .5))
STC, ST_R = (-68.6, 8.75), 2.6
# THE COURT BUILDINGS (OSM, squared)
RH_P = [(-33.9, -17.4), (-24.1, -17.4), (-24.1, -22.0), (-14.4, -22.0), (-14.4, -17.4), (-7.6, -17.4), (-7.6, -9.1), (-33.9, -9.1)]   # Ritterhaus
RC_P = [(-37.3, -13.1), (-33.9, -13.1), (-33.9, -9.1), (-37.3, -9.1)]                    # its link to the Palas (OSM 223110821)
G1_P = [(-7.6, -12.9), (7.2, -12.9), (7.2, -9.1), (-7.6, -9.1)]                         # the gallery to the Square Tower (223069513)
KM_P = [(-35.2, 9.6), (-11.4, 9.6), (-11.4, 19.4), (-21.1, 19.4), (-21.1, 21.8), (-26.6, 21.8), (-26.6, 19.4), (-32.4, 19.4), (-32.4, 14.4), (-35.2, 14.4)]  # Kemenate
KT_P = [(-37.8, 14.4), (-32.4, 14.4), (-32.4, 19.4), (-37.8, 19.4)]                      # its square tower (223110824)
KL_P = [(-41.9, 9.6), (-35.2, 9.6), (-35.2, 14.4), (-41.9, 14.4)]                        # the link to the Palas (223071829)
SA_P = [(-52.6, 5.7), (-41.9, 5.7), (-41.9, 9.6), (-52.6, 9.6)]                          # the Palas's south annex (223069512)
VT_P = [(7.4, -17.1), (16.4, -17.1), (16.4, -7.8), (7.4, -7.8)]                          # the Square Tower (Viereckturm)
G2_P = [(16.4, -15.9), (34.3, -15.9), (34.3, -12.6), (16.4, -12.6)]                      # the gallery building (221599086)
TB_P = [(33.3, -15.8), (40.6, -15.8), (40.6, -5.2), (42.4, -5.2), (42.4, 5.5), (40.6, 5.5), (40.6, 19.4), (33.3, 19.4)]   # Torbau
TBG = 0.15                                                                                # (the gate's axis, z)
TNC, TSC, TT_R = (38.4, -18.4), (38.4, 22.0), 3.5                                         # (its stair towers)

# THE CRAG'S TWO LEVELS: the upper court's rock (the cliff 0.5 m outside the walls standing on its edge) and the lower
# court's, sharing the embankment's line
U_EAST = [(7.2, -13.1), (7.2, -7.8), (11.7, -7.8), (11.7, -4.8), (15.2, -1.1), (15.3, 3.9), (11.7, 7.2), (11.7, 9.2), (7.1, 9.2), (7.1, 20.1)]
U_P = [(-95.3, -8.6), (-80.2, -11.7), (-79.3, -11.9), (-79.3, -15.2), (-76.6, -17.8), (-72.2, -17.8), (-70.7, -16.3), (-70.7, -9.75), (-53.1, -9.75), (-53.1, -13.9), (-34.4, -13.9), (-34.4, -17.9),
       (-24.6, -17.9), (-24.6, -22.5), (-14.9, -22.5), (-14.9, -20.0), (-13.5, -21.4), (-11.1, -21.4), (-9.9, -19.8), (-9.9, -17.9), (-7.3, -17.9), (-7.3, -13.1)] + U_EAST + \
      [(-11.0, 20.1), (-20.6, 20.1), (-20.6, 22.3), (-27.1, 22.3), (-27.1, 20.0), (-37.8, 20.0), (-37.8, 14.9), (-42.4, 14.9), (-42.3, 10.1), (-53.1, 10.1), (-53.1, 6.2),
       (-65.9, 6.2), (-66.0, 11.7), (-71.4, 11.8), (-74.9, 11.3), (-91.2, 14.3)]
L_P = [(7.2, -17.1), (16.4, -17.1), (16.4, -15.9), (33.3, -15.9), (34.4, -22.4), (42.4, -22.4), (43.9, -16.5), (43.9, 19.0), (43.0, 25.6), (36.4, 26.4), (29.6, 26.4),
       (29.6, 29.5), (25.6, 29.5), (25.6, 26.4), (6.7, 26.4), (6.7, 20.1)] + U_EAST[::-1]
SHARED = set(U_EAST)


def inside(q, P):
    c = False; n = len(P)
    for i in range(n):
        (x0, z0), (x1, z1) = P[i], P[(i + 1) % n]
        if (z0 > q[1]) != (z1 > q[1]) and q[0] < x0 + (q[1] - z0) * (x1 - x0) / (z1 - z0): c = not c
    return c


def seg_dist(q, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz
    t = max(0.0, min(1.0, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / L2)) if L2 else 0.0
    return math.hypot(q[0] - a[0] - dx * t, q[1] - a[1] - dz * t), t


def poly_dist(q, P):
    return min(seg_dist(q, P[i], P[(i + 1) % len(P)])[0] for i in range(len(P)))


# ================================================================================================ THE GROUND
# the Poellat's line (OSM way 35209405, in the frame) -- it rounds the castle's rock on the south and east
STREAM = [(-144, 258), (-115, 230), (-92, 218), (-62, 205), (-60, 185), (-62, 158), (-35, 133), (3, 107), (26, 109), (58, 122), (90, 122), (137, 76),
          (140, 36), (158, 5), (178, -38), (171, -67), (203, -99)]
# the approach road (from the Schlossrestaurant's side, north-west, climbing along the north flank to the gate), with its heights
ROAD = [(-60.0, -112.0, LY - 30), (-35.0, -92.0, LY - 24), (-5.0, -72.0, LY - 18), (25.0, -56.0, LY - 12), (52.0, -44.0, LY - 6.5), (66.0, -26.0, LY - 2.6),
        (62.0, -6.0, LY - .4), (50.0, TBG, LY - .05)]
FORE = (39.0, 60.0, -9.0, 9.0)                   # (the forecourt before the gate, level with the passage)
U_R, L_R = ccw(U_P), ccw(L_P)          # (the cliffs' edges straight: the walls stand on them; the rock is broken by the ribs and the slopes)
CRAG_C = (-25.0, 2.0)


def road_at(q):
    best = (1e9, 0.0)
    for (x0, z0, y0), (x1, z1, y1) in zip(ROAD, ROAD[1:]):
        d, t = seg_dist(q, (x0, z0), (x1, z1))
        if d < best[0]: best = (d, y0 + (y1 - y0) * t)
    return best


def crosses_stream(q):
    """is q beyond the gorge (the line from the crag to it crosses the stream)?"""
    def cross(p1, p2, p3, p4):
        d = lambda a, b, c: (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])
        return (d(p3, p4, p1) > 0) != (d(p3, p4, p2) > 0) and (d(p1, p2, p3) > 0) != (d(p1, p2, p4) > 0)
    return any(cross(CRAG_C, q, a, b) for a, b in zip(STREAM, STREAM[1:]))


def socle_drop(x, z):
    """how far the ground lies under the court where the crag's sheer face (and the Palas's socle) meets it: deepest
    under the Palas's west and south-west fronts over the gorge, a metre at the gatehouse"""
    wW = 1 / (1 + math.exp((x + 76.0) / 5.0))                              # (1 under the west wing)
    south = 1 / (1 + math.exp(-(z - 4.0) / 9.0)); east = 1 / (1 + math.exp(-(x - 10.0) / 12.0))
    return 1.0 + 7.5 * wW + 2.5 * south * (1 - east)


def stream_dist(q):
    return min(seg_dist(q, a, b)[0] for a, b in zip(STREAM, STREAM[1:]))


def ground(x, z):
    q = (x, z)
    inU, inL = inside(q, U_R), inside(q, L_R)
    dU, dL = poly_dist(q, U_R), poly_dist(q, L_R)
    top = UY if (inU or (dU < dL and not inL)) else LY
    d0 = socle_drop(x, z)
    if inU or inL: return top - d0 - .5                                    # (under the courts' rock: hidden)
    s = min(dU, dL)
    if poly_dist(q, W_P) < 4.0 and s < 4.0: return top - d0 - 1.0           # (a ledge of rock at the Palas socle's foot)
    south = 1 / (1 + math.exp(-(z - 4.0) / 9.0))                       # (0 on the north flank, 1 over the gorge)
    wW = 1 / (1 + math.exp((x + 82.0) / 7.0)); east = 1 / (1 + math.exp(-(x - 10.0) / 12.0))
    # the CLIFF under the walls (bare rock, broken into ledges by crag()), then the wooded slope
    C = max(3.0, 5.0 + 13.0 * south + 11.0 * wW - 4.0 * east); W = C / 2.3
    k = .45 + .45 * south + .3 * wW
    g = top - d0 - (C * (s / W) ** .8 if s <= W else C + k * (s - W) + .004 * (s - W) ** 2)
    g += 1.6 * math.sin(x / 13.0 + 1.3) * math.sin(z / 11.0 + .4) * min(1.0, s / 25.0)
    # (the north flank easing toward the valley, still falling and rolling -- not a flat plain)
    g = max(g, 34.0 - .32 * max(0.0, -z - 40.0) + 2.2 * math.sin(x / 17.0 + .7) * math.sin(z / 14.0)) if z < -20 else g
    # the POELLAT GORGE: deep and narrow along the stream, its flanks steep rock
    dp = stream_dist(q)
    gw = 1.5 + 2.6 * min(dp, 20.0) + 1.1 * max(0.0, dp - 20.0) + .004 * max(0.0, dp - 20.0) ** 2
    # (beyond it the far side, falling away toward the block's south edge -- walked down to the open ground there)
    g = min(gw, (50.0 + 4.0 * math.sin(x / 23.0)) * max(0.0, min(1.0, (168.0 - z) / 58.0))) if crosses_stream(q) else min(g, gw)
    g = min(g, 105.0)
    # the approach road and the forecourt graded into the slope
    dr, yr = road_at(q)
    if dr < 12.0:
        f = 1.0 if dr < 4.5 else 1.0 - (dr - 4.5) / 7.5
        g = g * (1 - f) + yr * f
    fx = max(FORE[0] - x, 0.0, x - FORE[1]); fz = max(FORE[2] - z, 0.0, z - FORE[3]); fd = math.hypot(fx, fz)
    if fd < 7.0:
        f = 1.0 if fd == 0 else 1.0 - fd / 7.0
        g = g * (1 - f) + (LY - .05) * f
    return max(0.0, g)


# the block: a coarse grid (10.5 m) out to the gorge and the Marienbruecke's side, a fine one (3.5 m) round the castle
BOX, FINE = (-157.5, -105.0, 115.5, 168.0), (-126.0, -52.5, 73.5, 63.0)
crag_d = lambda x, z: min(poly_dist((x, z), U_R), poly_dist((x, z), L_R))
rock_ok = lambda x, z: crag_d(x, z) < 15.0 or stream_dist((x, z)) < 24.0
rock_at = lambda x, z: crag_d(x, z) < 3.5 and road_at((x, z))[0] > 6.0 and not (FORE[0] - 4 < x < FORE[1] + 4 and FORE[2] - 4 < z < FORE[3] + 4)
M = crag(A, "mountain", ground, BOX, 10.5, fine=FINE, fine_cell=3.5, coarse_rock=False, steep=1.3, ledge=2.6, rock_ok=rock_ok, rock_at=rock_at, seed=4,
         about="the mountain the castle's crag rises from: wooded slopes falling steeply south and west to the POELLAT GORGE (deep and narrow "
               "along the stream's line from OSM), the north flank gentler toward the valley, the approach road graded up it to the forecourt",
         rock_about="its bare grey limestone: the cliffs under the walls, broken into ledges, and the gorge's flanks")
ty = M.y
CB = UY - 36.0                                                                # (the rock's foot, buried in the mountain)
prism("upper crag", U_R, CB, UY - CB, walked=True,
      about="the CRAG's top: the rock levelled for the UPPER COURT and the buildings round it, its sheer face under the walls (deepest under the "
            "Palas over the gorge) meeting the cliff below")
prism("lower crag", L_R, CB, LY - CB, walked=True, about="the ridge's lower step: the LOWER COURT, 6 m under the upper, the gatehouse on its east end")

# the FORECOURT before the gate: paved, level with the passage (the ground graded to it round its edges)
_fc = [(42.0, -8.0), (54.0, -8.0), (54.0, 8.0), (42.0, 8.0)]
_fy = min(ty(x, z) for x in (42.0, 46.0, 50.0, 54.0) for z in (-8.0, -4.0, 0.0, 4.0, 8.0)) - 1.0
A("forecourt", {"type": "prism", "plan": {"points": pts_(ccw(_fc))}, "height": r4(LY - _fy), "walked": True, "flatRoof": True, "at": [[0, r4(_fy), 0, 0]]},
  about="the paved forecourt before the gate")
# THE TREES: spruce and fir over the slopes, none on the rock, the road or within reach of the walls
trees = []
CRU = U_P + L_P
for _ in range(2600):
    x, z = RNG.uniform(BOX[0] + 4, BOX[2] - 4), RNG.uniform(BOX[1] + 4, BOX[3] - 4)
    if math.dist((x, z), CRAG_C) > 80 and RNG.random() < (.45 if z < -30 else .75): continue         # (denser near the castle, where they are seen; thin far out)
    if M.rock(x, z, pad=2.0) or inside((x, z), U_R) or inside((x, z), L_R): continue
    if min(poly_dist((x, z), U_R), poly_dist((x, z), L_R)) < 9.0 or road_at((x, z))[0] < 7.5: continue
    fx = max(FORE[0] - 6 - x, 0.0, x - FORE[1] - 6); fz = max(FORE[2] - 6 - z, 0.0, z - FORE[3] - 6)
    if fx == 0 and fz == 0: continue
    y = ty(x, z)
    if y < 2.5 or any(math.dist((x, z), (a, b)) < 5.0 for a, b, *_ in trees): continue
    trees.append((x, z, y, RNG.choice((.8, 1.0, 1.25))))
    if len(trees) >= 165: break
spruces(A, "spruces", [(x, y, z, s) for x, z, y, s in trees], sides=5, about="the spruce and fir woods on the mountain round the crag")

# ================================================================================================ THE COURTS
# the embankment between the courts: a masonry face on the upper court's east edge, standing on the lower, its top a parapet
EMB = [(7.2, -7.8), (11.7, -7.8), (11.7, -4.8), (15.2, -1.1), (15.3, 3.9), (11.7, 7.2), (11.7, 9.2)]
for k, (a, b) in enumerate(zip(EMB[1:], EMB[2:])):
    n = faces(ccw(U_P))[0][2]                                    # (any: the band is set outward from U by its own normal below)
    ex, ez = nrm((b[0] - a[0], b[1] - a[1])); o = (ez, -ex)       # (the right-hand normal: out of the upper court along this run)
    if inside(((a[0] + b[0]) / 2 + o[0] * .3, (a[1] + b[1]) / 2 + o[1] * .3), U_P): o = (-o[0], -o[1])
    prism(f"embankment cornice {k + 1}", band((a[0] - ex * .3, a[1] - ez * .3), (b[0] + ex * .3, b[1] + ez * .3), 1.25, o), UY - .35, .35, flatRoof=True,
          cantilever=True, about="its cornice under the parapet" if k == 0 else None)
    prism(f"embankment {k + 1}", band(a, b, .9, o), LY, UY - LY + 1.0, courses=True,
          about="the EMBANKMENT between the courts, the unbuilt chapel's choir bulging from it as a polygon; its head the upper court's parapet" if k == 0 else None)
# the FLIGHT up it: from the lower court northward along the embankment's notch to the upper court
SW_ = 3.4
A("court stair", {**flight((7.6 + SW_ / 2, 19.7), (0.0, -1.0), SW_, LY, UY, run=.3, rise=.17), "railing": {"type": "stone", "height": 1.0}},
  about="the flight from the lower to the upper court, a stone parapet on its open side")
# parapets: the upper court's south edge over the cliff, beside the flight; the lower court's south wall open to the mountains
PAR = []
def parapet_run(name, P, Pcl, y, h=1.1, t=.55):
    for k, (a, b) in enumerate(zip(P, P[1:])):
        ex, ez = nrm((b[0] - a[0], b[1] - a[1])); o = (ez, -ex)
        if not inside(((a[0] + b[0]) / 2 + o[0] * .3, (a[1] + b[1]) / 2 + o[1] * .3), Pcl): o = (-o[0], -o[1])
        nm = f"{name} {k + 1}"; prism(nm, band(a, b, t, o), y, h, about=None); PAR.append(nm)
parapet_run("upper court parapet", [(-11.0, 20.1), (7.1, 20.1), (7.1, 11.0)], U_P, UY)
parapet_run("upper court parapet east", [(11.7, 9.2), (7.1 + SW_ + .05, 9.2)], U_P, UY)
parapet_run("lower court wall", [(6.7, 20.1), (6.7, 26.4), (25.6, 26.4), (25.6, 29.5), (29.6, 29.5), (29.6, 26.4), (36.4, 26.4), (43.0, 25.6)], L_P, LY, h=1.2, t=.7)
D.parts["upper court parapet 1"]["_about"] = "the parapets on the cliff's edge: the upper court's, the lower court's south wall (its little bastion) open to the view"

# ================================================================================================ THE PALAS
def palas_face(name):
    """the Palas's fronts by storey: single round-arched windows on the ground floor, biforia, biforia, triforia, and the
    Singers' Hall's tall triforia; the court front's portal; doors through to the west wing and into the north tower"""
    def f(i, m, e, n, L):
        T = [[] for _ in range(5)]
        a_ = lambda q: along(EP, i, q)
        if n[0] > .9:                                                        # the COURT FRONT (x -37.3)
            clear = [(a_((-37.3, -13.2)) - .3, a_((-37.3, -8.9)) + .3)]       # (the Knights' House's link against it)
            clear = [tuple(sorted(c)) for c in clear]
            pa = a_((-37.3, -1.75))
            T[0] = [door(pa, 2.6, 4.2)] + light_row(L, 3.4, 1, 1.0, 1.8, 3.6, clear=clear + [(pa - 1.6, pa + 1.6)])
            T[1] = light_row(L, 3.4, 2, .75, 1.1, 3.0, clear=clear); T[2] = light_row(L, 3.4, 2, .85, 1.1, 3.4, clear=clear)
            T[3] = light_row(L, 3.4, 3, .75, 1.2, 3.8, clear=clear); T[4] = light_row(L, 4.6, 3, 1.0, 1.6, 5.2, clear=clear)
            return T
        if math.dist(m, ((B_[0] + C_[0]) / 2, (B_[1] + C_[1]) / 2)) < 1.0:     # against the west wing: the doors through
            q = wl(WLX / 2, 4.0); a = a_(q)
            return [[door(a, 1.6, 3.0)] for _ in range(5)]
        if math.dist(m, ((B_[0] - 66.6) / 2, (B_[1] - 9.2) / 2)) < 1.0:       # into the north stair tower
            a = a_(_q)
            return [[door(a, 1.3, 2.6)] for _ in range(5)]
        if L < 5.0: return [[] for _ in range(5)]
        clear = []
        if n[1] > .9 and m[0] < -40: return [[] for _ in range(5)]          # (the south annex against it)
        return [light_row(L, 3.4, 1, 1.0, 1.8, 3.6, end=1.8, clear=clear), light_row(L, 3.4, 2, .75, 1.1, 3.0, end=1.8, clear=clear),
                light_row(L, 3.4, 2, .85, 1.1, 3.4, end=1.8, clear=clear), light_row(L, 3.4, 3, .75, 1.2, 3.8, end=1.8, clear=clear),
                light_row(L, 4.6, 3, 1.0, 1.6, 5.2, end=1.8, clear=clear)]
    return f
EP = ccw(E_P)
encl("palas east wing", E_P, UY, PH, PS, palas_face("palas east wing"), t=PT,
     about="the PALAS's east wing along the ridge, five storeys: the court front (the Singers' Hall's gable, its portal), the King's rooms on the third "
           "upper floor, the SINGERS' HALL (27 x 10 m) on the fourth; Romanesque arcaded windows -- singles, biforia, triforia")
WP = ccw(W_P)
def west_face(i, m, e, n, L):
    a_ = lambda q: along(WP, i, q)
    if n[0] * EX[0] + n[1] * EX[1] > .9:                                          # against the east wing
        a = a_(wl(WLX / 2, 4.0))
        return [[door(a, 1.6, 3.0)] for _ in range(5)]
    T = [light_row(L, 3.4, 1, 1.0, 1.8, 3.6, end=1.8), light_row(L, 3.4, 2, .75, 1.1, 3.0, end=1.8), light_row(L, 3.4, 2, .85, 1.1, 3.4, end=1.8),
         light_row(L, 4.2, 2, 1.25, 1.2, 4.2, end=2.2, gap=.4),                    # (the Throne Hall's tall biforia ...)
         light_row(L, 4.2, 3, .8, 1.0, 4.9, end=2.2)]                             # (... and the gallery's triforia over them)
    if n[0] * EX[0] + n[1] * EX[1] < -.9:                                         # the WEST FRONT: the balcony's doors in the middle
        for k in (3, 4):
            T[k] = [o for o in T[k] if abs(o["at"]) > SOL_W / 2 + .6] + [door(0, 1.8, 3.6 if k == 3 else 3.8), *lights(-2.9, 1, 1.25, 1.2, 4.2), *lights(2.9, 1, 1.25, 1.2, 4.2)]
    return T
SOL_W, SOL_D = 10.6, 3.4
encl("palas west wing", W_P, UY, PH, PS, west_face, t=PT,
     about="the Palas's WEST WING over the gorge, turned 10 degrees from the east wing ('two cuboids joined at a flat angle'): the THRONE HALL on its third "
           "and fourth upper floors behind the tall biforia, the balcony before its west front")
# its SOCLE: the west wing's walls carried down the cliff on a battered plinth to the rock -- in lengths, each down to the
# ground under it, so its foot steps with the cliff (deepest under the west front over the gorge)
for k, (a, b) in enumerate(((D_, A_), (A_, B_), (C_, D_))):
    o = nrm(((a[0] + b[0]) / 2 - WC[0], (a[1] + b[1]) / 2 - WC[1])); e = nrm((b[0] - a[0], b[1] - a[1]))
    o = (o[0], o[1]) if abs(o[0] * e[0] + o[1] * e[1]) < .2 else (-e[1], e[0])
    pa = (a[0] - e[0] * .9, a[1] - e[1] * .9); pb = (b[0] + e[0] * .9, b[1] + e[1] * .9)
    L = math.dist(pa, pb); n = max(1, round(L / 4.5))
    for m in range(n):
        q0 = (pa[0] + (pb[0] - pa[0]) * m / n, pa[1] + (pb[1] - pa[1]) * m / n)
        q1 = (pa[0] + (pb[0] - pa[0]) * (m + 1) / n, pa[1] + (pb[1] - pa[1]) * (m + 1) / n)
        sy = min(ty(q[0] + o[0] * f, q[1] + o[1] * f) for f in (0.0, .7, 1.4) for q in (q0, q1, ((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2))) - 1.0
        A(f"palas socle {k * 8 + m + 1}", {"type": "prism", "plan": {"points": pts_(ccw(band(q0, q1, .9, o)))}, "height": r4(UY + .6 - sy), "batter": {"out": .4, "power": 1.6},
                                           "courses": True, "at": [[0, r4(sy), 0, 0]]},
          about="the west wing's SOCLE: its walls carried down the cliff on a battered plinth, its foot stepping down the rock" if k == m == 0 else None)
# THE FLOORS: the east wing's four, the west wing's three, the Throne Hall's floor the third
EI = inset_world(EP, PT); WI = inset_world(WP, PT)
for k, y in enumerate(PL):
    A(f"palas east floor {k + 1}", {"type": "prism", "plan": {"points": pts_(EI)}, "height": .35, "walked": True, "at": [[0, r4(UY + y - .35), 0, 0]]},
      about="the east wing's floors (the King's rooms, the Singers' Hall on the fourth)" if k == 0 else None)
for k, y in enumerate(PL[:3]):
    A(f"palas west floor {k + 1}", {"type": "prism", "plan": {"points": pts_(WI)}, "height": .35, "walked": True, "at": [[0, r4(UY + y - .35), 0, 0]]},
      about="the west wing's floors, the third the Throne Hall's" if k == 0 else None)
# THE THRONE HALL: the APSE at its north end (a half ring as wide as the hall under a half dome), the throne's steps in it,
# the gallery at the fourth floor's level along both long sides and the south end on two tiers of columns
TY = UY + PL[2]; HX, HZ = WLX / 2 - PT, WLZ / 2 - PT            # (its floor; its half sizes inside)
AR = HX - .55                                                    # (the apse's inside radius: its ring touches both long walls)
AZ = -HZ + HX                                                    # (its middle, local z: the ring's back on the north wall)
at_w = lambda x, y, z, turn=0.0: [r4(wl(x, z)[0]), r4(y), r4(wl(x, z)[1]), r4(WYAW + turn)]
_arc = [(AR * math.cos(math.radians(a)), AZ - AR * math.sin(math.radians(a))) for a in [k * 7.5 for k in range(25)]]
A("throne apse", {"type": "prism", "plan": {"points": pts_(ccw([wl(x, z) for x, z in [(-HX, -HZ), (HX, -HZ), (HX, AZ)] + _arc + [(-HX, AZ)]]))}, "height": 9.5,
                  "at": [[0, r4(TY), 0, 0]]},
  about="the THRONE HALL's APSE: its wall curving round the hall's north end (the floor meets it on the curve), the throne's dais in it, a half dome over it")
A("throne apse dome", {"type": "dome", "sweep": .5, "sides": 16, "radius": r4(HX), "thickness": .4, "head": {"profile": "semicircular"},
                       "at": [at_w(0, TY + 9.5, AZ, math.pi)], "standsOn": ["throne apse"]})
# (the corners behind the ring, between it and the walls: solid)
for s in (-1, 1):
    pk = [(s * HX, -HZ), (s * HX, AZ)] + [(s * HX * math.cos(math.radians(a)), AZ - HX * math.sin(math.radians(a))) for a in (15, 30, 45, 60, 75)] + [(0, -HZ)]
    A(f"throne apse corner {'east' if s > 0 else 'west'}", {"type": "prism", "plan": {"points": pts_(ccw([wl(x, z) for x, z in pk]))}, "height": 3.5, "flatRoof": True,
                                                           "at": [[0, r4(TY + 9.5), 0, 0]]})
# the throne's DAIS: a flight of half-round steps filling the apse, each a riser and a tread (the throne stood on the top)
for k in range(4):
    R_ = 5.4 - .85 * k                                             # (each step's nosing a half circle bowed toward the hall, round the apse's back;
    c_ = AZ - AR + .3                                              #  its back edge buried in the apse wall)
    pk = [(R_ * math.cos(math.radians(a)), c_ + R_ * math.sin(math.radians(a))) for a in [j * 7.5 for j in range(25)]]
    A(f"throne steps {k + 1}", {"type": "prism", "plan": {"points": pts_(ccw([wl(x, z) for x, z in pk]))}, "height": r4(.18 * (k + 1) + .02), "walked": True,
                                "flatRoof": True, "at": [[0, r4(TY - .02), 0, 0]]},
      about="the throne's DAIS: half-round marble steps filling the apse" if k == 0 else None)
GD, GY = 2.6, UY + PL[3]                                         # (the gallery: its depth, its floor -- level with the Singers' Hall)
GZ0_, GZ1_ = AZ, HZ
for nm, x, z, w, l in (("east", HX - GD / 2, (GZ0_ + GZ1_) / 2, GD, GZ1_ - GZ0_), ("west", -HX + GD / 2, (GZ0_ + GZ1_) / 2, GD, GZ1_ - GZ0_),
                       ("south", 0.0, HZ - GD / 2, 2 * HX - 2 * GD, GD)):
    A(f"throne gallery {nm}", {"type": "box", "width": r4(w), "length": r4(l), "height": .4, "at": [at_w(x, GY - .4, z)], "walked": True},
      about="the Throne Hall's GALLERY round three sides, at the fourth upper floor" if nm == "east" else None)
cols = [(s * (HX - GD), z) for s in (-1, 1) for z in [GZ0_ + 1.2 + k * (GZ1_ - GD - GZ0_ - 1.2) / 4 for k in range(5)]] + \
       [(x, HZ - GD) for x in (-HX / 2 + 1.0, 0.0, HX / 2 - 1.0)]
A("throne columns", {"type": "column", "radius": .32, "height": r4(PL[3] - PL[2] - .4), "sides": 12, "at": [at_w(x, TY, z) for x, z in cols]},
  about="the lower tier of columns (porphyry) carrying the gallery")
A("throne columns upper", {"type": "column", "radius": .24, "height": 6.6, "sides": 12, "at": [at_w(x, GY, z) for x, z in cols]},
  about="the upper tier (lapis blue) on the gallery, up to the painted ceiling")
A("throne hall ceiling", {"type": "box", "width": r4(2 * HX), "length": r4(2 * HZ), "height": .3, "at": [at_w(0, UY + PH - .3, 0)], "flatRoof": True},
  about="the Throne Hall's ceiling, its painted sky")
# THE BALCONY (Soller): two open storeys standing SOL_D out of the west front before the Throne Hall and its gallery, on corbels
SX = -WLX / 2 - SOL_D / 2
for k, y in enumerate((PL[2], PL[3])):
    A(f"balcony floor {k + 1}", {"type": "box", "width": SOL_D, "length": SOL_W, "height": .45, "at": [at_w(SX, UY + y - .45, 0)], "walked": True, "cantilever": True},
      about="the two-storey BALCONY (Soller) of the west front, its floors at the Throne Hall's and the gallery's" if k == 0 else None)
_fb = UY + PL[2] - .45
for k, (d, h, top) in enumerate(((3.0, .7, 0.0), (2.0, 1.0, .7), (1.0, 1.4, 1.7))):
    A(f"balcony corbel {k + 1}", {"type": "box", "width": r4(d), "length": r4(SOL_W - .8), "height": h, "cantilever": True,
                                  "at": [at_w(-WLX / 2 - d / 2, _fb - top - h, 0)]}, about="the corbel courses under it" if k == 0 else None)
arc = lambda L, n, w, h: [{"at": r4(L / 2 + (k - (n - 1) / 2) * L / n), "width": w, "sill": 1.0, "springing": r4(h), "head": ROUND, "glass": False} for k in range(n)]
for k, y in enumerate((PL[2], PL[3])):
    hh = (PL[3] - PL[2]) if k == 0 else 5.5
    A(f"balcony front {k + 1}", {"type": "wall", "width": SOL_W, "height": r4(hh), "thickness": .5, "openings": arc(SOL_W, 4, 1.7, hh - 1.6), "cantilever": True,
                                 "at": [at_w(-WLX / 2 - SOL_D, UY + y, 0, -Q)]},
      about="its arcades: four round arches to the west on each storey" if k == 0 else None)
    for sgn in (-1, 1):
        A(f"balcony side {k + 1}{'n' if sgn < 0 else 's'}", {"type": "wall", "width": r4(SOL_D - .5), "height": r4(hh), "thickness": .5, "openings": arc(SOL_D - .5, 1, 1.4, hh - 1.6),
                                                            "cantilever": True, "at": [at_w(-WLX / 2 - (SOL_D - .5) / 2, UY + y, sgn * SOL_W / 2, 0 if sgn > 0 else math.pi)]})
A("balcony roof", {"type": "roof", "form": "shed", "width": SOL_D + .3, "length": SOL_W + .4, "pitch": 28, "overhang": .2, "cantilever": True,
                   "at": [at_w(SX - .15, UY + PL[3] + 5.5, 0, 0)]}, about="its lean-to roof against the front")
# THE ROOFS: each wing its own, the west's gable over the gorge, the east's over the court (the Singers' Hall's)
WP_PITCH, EP_PITCH = 52, 58
wm_w = ((A_[0] + D_[0]) / 2, (A_[1] + D_[1]) / 2); wm_e = ((B_[0] + C_[0]) / 2, (B_[1] + C_[1]) / 2)
roof_along("palas west roof", wm_w, wm_e, WLZ, UY + PH, WP_PITCH, overhang=.35, about="the west wing's steep slate roof, its ridge along the wing")
WRISE = WLZ / 2 * math.tan(math.radians(WP_PITCH))
gable(A, "palas west gable", wm_w[0], wm_w[1], math.atan2(-EX[0], -EX[1]), r4(WLZ + 1.1), r4(WRISE + .6), UY + PH, t=.8, overhang=.35,
      pins=(.9, 2.6, 2.6), finial=(.7, .9, 2.6), about="the WEST GABLE over the gorge (a knight stands on it)")
roof_along("palas east roof", (-37.3, -1.75), (-76.5, -1.75), 14.9, UY + PH, EP_PITCH, overhang=.35, about="the east wing's slate roof, its ridge along the ridge")
ERISE = 14.9 / 2 * math.tan(math.radians(EP_PITCH))
gable(A, "palas court gable", -37.3, -1.75, Q, 16.0, r4(ERISE + .6), UY + PH, t=.8, overhang=.35, pins=(.9, 2.6, 2.6), finial=(.7, .9, 2.6),
      about="the COURT GABLE, the Singers' Hall's end (the copper lion on it)")
A("palas north annex roof", {"type": "roof", "form": "shed", "width": 4.6, "length": 15.9, "pitch": 40, "overhang": .3, "at": [[-44.95, UY + PH, -11.3, -Q]]},
  about="the lean-to over the north annex")
# THE TOWERS: the north stair tower (the main stair, to every floor) and its slender turret; the south stair tower
NTP = polygon(NTC, NT_R, NT_SIDES, (-_n[0], -_n[1]))
NTH = 52.0
_, ntn = newel_tower(A, "north stair tower", NTP, UY, UY + NTH, [UY + y for y in PL], t=.7, sr=1.45, warn=WARN,
                     doors=[(UY + y, (-_n[0], -_n[1]), 1.3, 2.6, _q) for y in [0.0] + PL],
                     about="the NORTH STAIR TOWER in the Palas's angle, its newel stair the castle's main stair to every floor; about 67 m over the court with its spire, the turret's cone higher still")
A("north stair tower cornice", {"type": "prism", "plan": {"sides": NT_SIDES, "radius": r4(NT_R + .35)}, "height": .6, "flatRoof": True,
                                "at": [[r4(NTC[0]), UY + NTH, r4(NTC[1]), r4(math.atan2(-_n[0], -_n[1]) + math.pi / NT_SIDES)]]})
A("north stair tower spire", {"type": "dome", "radius": r4(NT_R + .5), "thickness": 0, "sides": NT_SIDES, "head": {"profile": "trigonal", "rise": 15.0},
                              "at": [[r4(NTC[0]), UY + NTH + .6, r4(NTC[1]), r4(math.atan2(-_n[0], -_n[1]) + math.pi / NT_SIDES)]]},
  about="its tall slate spire")
NTT = (NTC[0] - (NT_R + .55) * EX[0], NTC[1] - (NT_R + .55) * EX[1])
NTURRET = corbel_turret(A, "north stair turret", [(NTT[0], UY + 37.0, NTT[1])], 1.25, 19.0, 10.5, sides=10, corbel=2.0, belts=3, finial=2.0,
                        about="the slender stair turret corbelled out of the north tower's west side, its cone the highest tip of the castle")
A("palas south angle", {"type": "prism", "plan": {"points": pts_(ccw([(-71.2, 5.7), (-70.9, 11.0), C_]))}, "height": PH + .3, "flatRoof": True, "courses": True,
                        "at": [[0, UY - .3, 0, 0]]}, about="the masonry closing the angle between the west wing and the south stair tower")
A("south stair tower", {"type": "prism", "plan": {"sides": 10, "radius": ST_R}, "height": 40.3, "at": [[STC[0], UY - .3, STC[1], 0]], "courses": True},
  about="the SOUTH STAIR TOWER in the other angle")
A("south stair tower cornice", {"type": "prism", "plan": {"sides": 10, "radius": ST_R + .3}, "height": .5, "flatRoof": True, "at": [[STC[0], UY + 40.0, STC[1], 0]]})
A("south stair tower cone", {"type": "dome", "radius": ST_R + .45, "thickness": 0, "sides": 10, "head": {"profile": "trigonal", "rise": 9.5},
                             "at": [[STC[0], UY + 40.5, STC[1], 0]]})
# corbelled turrets: the west front's corners and the court front's
CT = []
_wt = [wl(-WLX / 2 - .3, -WLZ / 2 - .3), wl(-WLX / 2 - .3, WLZ / 2 + .3)]
CT += corbel_turret(A, "west front turrets", [(x, UY + 11.0, z) for x, z in _wt],
                    1.55, PH - 11.0 + 4.0, 10.0, sides=10, corbel=2.4, belts=3, finial=2.2,
                    about="the round TURRETS corbelled out of the west front's corners, their slate cones rising past the eaves")
CT += corbel_turret(A, "court front turrets", [(-36.8, UY + PL[3], -9.0), (-36.8, UY + PL[3], 5.5)], 1.0, PH - PL[3] + 2.6, 5.5, sides=8, corbel=1.6, belts=1, finial=1.4,
                    about="the small turrets corbelled out on the court gable's corners")
CT += corbel_turret(A, "west wing turrets east", [(wl(WLX / 2 + .2, WLZ / 2 + .2)[0], UY + 17.0, wl(WLX / 2 + .2, WLZ / 2 + .2)[1])], 1.2, PH - 17.0 + 3.0, 7.0,
                    sides=8, corbel=1.8, belts=2, finial=1.6, about="the turret on the west wing's south-east corner, over the south stair tower's angle")

# ================================================================================================ THE COURT BUILDINGS
def plain_face(L, ns, every=3.4, kinds=((1, 1.0, 1.8, 3.6), (2, .75, 1.1, 3.0), (2, .8, 1.1, 3.2)), end=1.6, clear=()):
    return [light_row(L, every, *kinds[min(k, len(kinds) - 1)], end=end, clear=clear) for k in range(ns)]


def with_door(T, a, w=1.6, h=3.0):
    T[0] = [o for o in T[0] if abs(o["at"] - a) > w / 2 + o["width"] / 2 + .3] + [door(a, w, h)]
    return T


# THE BOWER (Kemenate): three storeys, its square tower and the link to the Palas
KP = ccw(KM_P); KH = 14.5
def km_face(i, m, e, n, L):
    T = plain_face(L, 3, every=3.2)
    if n[1] < -.9 and m[1] < 10: T = with_door(T, along(KP, i, (-20.0, 9.6)), 1.8, 3.4)
    if n[0] < -.9 and m[0] < -32: T = [[door(along(KP, i, (-32.4, 16.9)), 1.3, 2.6)], [], []] if m[1] > 14 else [[], [], []]
    if n[1] > .9 and m[1] > 21: T[2] = lights(0, 3, 1.1, .9, 3.0, gap=.35, glass=False)        # (the covered balcony)
    return T
encl("bower", KM_P, UY, KH, [5.0, 4.8], km_face, t=.8, about="the BOWER (Kemenate) on the upper court's south side, three storeys over the cliff, its covered balcony to the south")
roof_along("bower roof", (-32.6, 14.5), (-11.0, 14.5), 9.8, UY + KH, 48, about="its slate roof")
gable(A, "bower gable", -11.4, 14.5, Q, 10.6, r4(4.9 * math.tan(math.radians(48)) + .6), UY + KH, t=.6, overhang=.3, pins=(.6, 1.8, 1.8), finial=(.5, .6, 1.8))
A("bower west roof", {"type": "roof", "form": "shed", "width": 2.8, "length": 4.8, "pitch": 30, "overhang": .2, "at": [[-33.8, UY + KH, 12.0, 0]]})
A("bower balcony roof", {"type": "roof", "form": "hip", "width": 5.9, "length": 2.8, "pitch": 40, "overhang": .3, "at": [[-23.85, UY + KH, 20.75, 0]]})
def kt_face(i, m, e, n, L):
    if n[0] > .9: return [[door(along(ccw(KT_P), i, (-32.4, 16.9)), 1.3, 2.6)], [], [], []]
    return [[], lights(0, 1, .6, 1.4, 3.2), lights(0, 2, .55, 1.4, 3.2), lights(0, 2, .6, 1.4, 3.4)]
encl("bower tower", KT_P, UY, 19.0, [5.0, 5.0, 5.0], kt_face, t=.7, about="the Bower's square tower against the Palas side")
A("bower tower roof", {"type": "roof", "form": "pyramid", "width": 5.8, "length": 5.4, "pitch": 62, "overhang": .3, "at": [[-35.1, UY + 19.0, 16.9, 0]]})
encl("bower link", KL_P, UY, 10.0, [5.0], lambda i, m, e, n, L: ([[door(along(ccw(KL_P), i, (-39.5, 9.6)), 1.4, 2.8)], lights(0, 2, .7, 1.2, 3.0)] if n[1] < -.9 else plain_face(L, 2)),
     t=.7, about="the link between the Bower and the Palas")
A("bower link roof", {"type": "roof", "form": "shed", "width": 6.7, "length": 4.8, "pitch": 22, "overhang": .2, "at": [[-38.55, UY + 10.0, 12.0, math.pi]]})
encl("palas south annex", SA_P, UY, 18.0, [5.0, 4.5, 4.5], lambda i, m, e, n, L: (with_door(plain_face(L, 4), along(ccw(SA_P), i, (-41.9, 7.65)), 1.3, 2.8) if n[0] > .9 else
                                                                                  [[], [], [], []] if n[1] < -.9 else plain_face(L, 4)),
     t=.7, about="the Palas's south annex in the angle with the Bower")
A("palas south annex roof", {"type": "roof", "form": "shed", "width": 4.0, "length": 10.9, "pitch": 30, "overhang": .2, "at": [[-47.25, UY + 18.0, 7.65, Q]]})

# THE KNIGHTS' HOUSE (Ritterhaus): three storeys on the north side, its arcaded gallery to the court, its round turret
RP = ccw(RH_P); RHH = 15.0
def rh_face(i, m, e, n, L):
    T = plain_face(L, 3, every=3.2)
    if n[1] > .9: T = with_door(with_door(T, along(RP, i, (-16.0, -9.1)), 1.6, 3.2), along(RP, i, (-28.0, -9.1)), 1.4, 2.8)
    if n[0] > .9 and m[0] > -8: T = [[], [], lights(0, 2, .7, 1.2, 3.0)]
    if n[0] < -.9 and m[0] < -33: T = [[], [], []]
    return T
encl("knights' house", RH_P, UY, RHH, [5.0, 5.0], rh_face, t=.8, about="the KNIGHTS' HOUSE (Ritterhaus), three storeys closing the upper court's north side")
roof_along("knights' house roof", (-34.2, -13.25), (-7.3, -13.25), 8.3, UY + RHH, 50, about="its slate roof")
roof_along("knights' house north roof", (-19.25, -22.3), (-19.25, -15.0), 9.7, UY + RHH, 50)
gable(A, "knights' house gable", -7.6, -13.25, Q, 9.0, r4(4.15 * math.tan(math.radians(50)) + .6), UY + RHH, t=.6, overhang=.3, pins=(.6, 1.8, 1.8), finial=(.5, .6, 1.8))
encl("knights' house link", RC_P, UY, 12.0, [5.0], lambda i, m, e, n, L: ([[door(0, 1.3, 2.8)], lights(0, 2, .7, 1.2, 3.0)] if n[1] > .9 else [[], []]), t=.7,
     about="the link from the Knights' House to the Palas")
A("knights' house link roof", {"type": "roof", "form": "shed", "width": 4.0, "length": 3.4, "pitch": 25, "overhang": .2, "at": [[-35.6, UY + 12.0, -11.1, Q]]})
# its ARCADED GALLERY before the court front (OSM's wall line at z -5.6)
LG = 17.9
A("knights' gallery arcade", {"type": "wall", "width": LG, "height": 5.0, "thickness": .6, "glass": False,
                              "openings": [{"at": r4(LG / 2 + (k - 2.5) * 2.95), "width": 2.0, "sill": 0, "springing": 3.4, "head": ROUND, "glass": False} for k in range(6)],
                              "at": [[-28.35, UY, -5.6, 0]]}, about="the KNIGHTS' HOUSE's arcaded gallery along the court, round arches on slender piers")
A("knights' gallery end", {"type": "wall", "width": 3.5, "height": 5.0, "thickness": .6, "glass": False,
                           "openings": [{"at": 1.75, "width": 1.8, "sill": 0, "springing": 3.2, "head": ROUND, "glass": False}], "at": [[-19.4, UY, -7.35, Q]]})
A("knights' gallery roof", {"type": "roof", "form": "shed", "width": 3.9, "length": LG + .4, "pitch": 24, "overhang": .2, "at": [[-28.35, UY + 5.0, -7.35, Q]]})
A("knights' house turret", {"type": "prism", "plan": {"sides": 10, "radius": 1.9}, "height": 24.3, "courses": True, "at": [[-12.3, UY - .3, -19.0, 0]]},
  about="the round turret on the Knights' House's north side")
A("knights' house turret cone", {"type": "dome", "radius": 2.25, "thickness": 0, "sides": 10, "head": {"profile": "trigonal", "rise": 7.0}, "at": [[-12.3, UY + 24.0, -19.0, 0]]})
encl("upper gallery", G1_P, UY, 9.0, [4.5], lambda i, m, e, n, L: (with_door([light_row(L, 2.9, 1, 1.4, 1.0, 3.2, end=1.0), light_row(L, 2.9, 2, .6, 1.1, 3.0, end=1.0)],
                                                                                along(ccw(G1_P), i, (0.0, -9.1)), 1.6, 3.2) if n[1] > .9 else [[], []]),
     t=.7, about="the gallery from the Knights' House to the Square Tower, its round-arched arcade to the court")
roof_along("upper gallery roof", (-7.9, -11.0), (7.4, -11.0), 3.8, UY + 9.0, 45)

# THE SQUARE TOWER (Viereckturm, 45 m): its newel stair to the viewing platform behind the battlements
VTH = 44.0
VLV = [LY + 11.0, LY + 22.0, LY + 33.0]
VTP, _ = newel_tower(A, "square tower", VT_P, LY, LY + VTH, VLV, t=1.0, sr=1.5, rise=.22, deck=True, warn=WARN, win=(.7, 2.2),
                     doors=[(LY, (0, 1), 1.4, 3.0, (14.2, -7.8))],
                     about="the SQUARE TOWER (Viereckturm), 45 m, on the lower court's north side: a newel stair up to its viewing platform over the foothills")
A("square tower corbel table", {"type": "enclosure", "plan": {"points": pts_(ccw([(7.0, -17.5), (16.8, -17.5), (16.8, -7.4), (7.0, -7.4)]))}, "thickness": 1.4, "height": 1.2,
                                "glass": False, "interior": False, "openings": [], "at": [[0, LY + VTH - 1.2, 0, 0]]}, about="the corbel table under its battlements")
PAR += parapets(A, "square tower battlements", [(7.0, -17.5), (16.8, -17.5), (16.8, -7.4), (7.0, -7.4)], LY + VTH, h=1.3, step=1.6, t=.45)
encl("lower gallery", G2_P, LY, 10.0, [5.0], lambda i, m, e, n, L: (with_door([light_row(L, 3.0, 2, .7, 1.4, 3.4), light_row(L, 3.0, 2, .7, 1.1, 3.0)],
                                                                             along(ccw(G2_P), i, (25.0, -12.6)), 1.6, 3.2) if n[1] > .9 else [[], []]),
     t=.8, about="the gallery building on the lower court's north side, from the Square Tower to the gatehouse")
roof_along("lower gallery roof", (16.1, -14.25), (34.6, -14.25), 3.3, LY + 10.0, 48)

# ================================================================================================ THE GATEHOUSE
TP = ccw(TB_P); TBH = 16.0; TBL = [5.5, 10.5]
def tb_face(i, m, e, n, L):
    a_ = lambda q: along(TP, i, q)
    if n[0] > .9 and m[0] > 42:                                                # the gate risalit to the field
        return [[{"at": r4(a_((42.4, TBG))), "width": 3.6, "sill": 0, "springing": 3.4, "head": ROUND, "glass": False}],
                lights(a_((42.4, TBG)), 2, .8, 1.1, 3.0), lights(a_((42.4, TBG)), 3, .8, 1.2, 3.6)]
    if n[0] < -.9:                                                             # the court front
        g = a_((33.3, TBG))
        T = plain_face(L, 3, every=3.2, kinds=((1, .9, 1.8, 3.4), (2, .7, 1.1, 2.9), (3, .7, 1.2, 3.4)), clear=[(g - 2.4, g + 2.4)])
        T[0] += [{"at": r4(g), "width": 3.6, "sill": 0, "springing": 3.4, "head": ROUND, "glass": False}]
        return T
    if n[1] < -.9 and L > 5: return [[door(a_((TNC[0], -15.8)), 1.45, 2.6)] for _ in range(3)]     # (into the stair towers, every floor)
    if n[1] > .9 and L > 5: return [[door(a_((TSC[0], 19.4)), 1.45, 2.6)] for _ in range(3)]
    if L < 3: return [[], [], []]
    return plain_face(L, 3, every=3.3, kinds=((1, .6, 2.2, 3.6), (2, .7, 1.1, 2.9), (3, .7, 1.2, 3.4)), end=1.4)
encl("gatehouse", TB_P, LY, TBH, [TBL[0], TBL[1] - TBL[0]], tb_face, t=1.0,
     about="the GATEHOUSE (Torbau) closing the ridge on the east: red brick to the field, the gate passage through its middle, the stables below, "
           "Ludwig's first lodging on the upper floor")
TI = inset_world(TP, 1.0)
for k, y in enumerate(TBL):
    A(f"gatehouse floor {k + 1}", {"type": "prism", "plan": {"points": pts_(TI)}, "height": .35, "walked": True, "at": [[0, r4(LY + y - .35), 0, 0]]},
      about="its upper floors" if k == 0 else None)
TBN = []
for nm, c, d in (("north", TNC, (0, 1)), ("south", TSC, (0, -1))):
    P_, nn = newel_tower(A, f"gatehouse tower {nm}", polygon(c, TT_R, 12, d), LY, LY + 22.0, [LY + y for y in TBL], t=.5, sr=1.45, warn=WARN, courses=False,
                         doors=[(LY + y, d, 1.45, 2.4, (c[0], c[1] + d[1] * 3.3)) for y in [0.0] + TBL],
                         about=f"the gatehouse's {nm} STAIR TOWER at its outer corner: a newel stair to the upper floors" if nm == "north" else None)
    TBN.append(f"gatehouse tower {nm}")
    A(f"gatehouse tower {nm} cornice", {"type": "prism", "plan": {"sides": 12, "radius": TT_R + .3}, "height": .5, "flatRoof": True, "at": [[c[0], LY + 22.0, c[1], math.pi / 12]]})
    A(f"gatehouse tower {nm} cone", {"type": "dome", "radius": TT_R + .45, "thickness": 0, "sides": 12, "head": {"profile": "trigonal", "rise": 7.5},
                                    "at": [[c[0], LY + 22.5, c[1], math.pi / 12]]})
PAR += parapets(A, "gatehouse battlements", [(33.3, -15.8), (40.6, -15.8), (40.6, -5.2)], LY + TBH, h=1.2, step=1.5, t=.5, closed=False,
                holes=[(TNC, TT_R + .2)])
PAR += parapets(A, "gatehouse battlements s", [(40.6, 5.5), (40.6, 19.4), (33.3, 19.4)], LY + TBH, h=1.2, step=1.5, t=.5, closed=False, holes=[(TSC, TT_R + .2)])
PAR += parapets(A, "gatehouse battlements w", [(33.3, 19.4), (33.3, -15.8)], LY + TBH, h=1.2, step=1.5, t=.5, closed=False)
A("gatehouse roof", {"type": "roof", "form": "hip", "width": 6.3, "length": 34.2, "pitch": 48, "overhang": 0, "at": [[36.95, LY + TBH, 1.8, 0]]},
  about="its roof behind the crenellated cornice")
A("gatehouse gate roof", {"type": "roof", "form": "gable", "width": 10.7, "length": 5.6, "pitch": 50, "overhang": 0, "at": [[39.6, LY + TBH, TBG, Q]]})
GBL = stepped_gable(A, "gatehouse gable", (42.4, TBG), Q, 11.3, r4(5.35 * math.tan(math.radians(50)) + 1.6), LY + TBH, t=.8, steps=5,
                    about="the STEPPED GABLE over the gate passage, its blind panels")

# ================================================================================================ WRITE
D.first([n for n in ("mountain near", "mountain near rock", "mountain", "mountain rock") if n in D.parts] + ["upper crag", "lower crag"])
FACTS = {"length": {"value": 150, "src": "Wikipedia: the complex about 150 m along the ridge"},
         "north stair tower": {"parts": ["north stair tower*"], "top": 65, "src": "Wikipedia (65 m); here 67.6 m over the upper court to the spire's tip, the turret 68.5 with its finial (its foot ~2 m under the Palas's floor line)"},
         "square tower": {"parts": ["square tower*"], "top": 45, "src": "Wikipedia (45 m); here 45.3 m over the lower court"},
         "throne hall": {"size": [20, 12, 13], "src": "Wikipedia; here ~19.6 x 14.8 m, 13 m high"},
         "singers' hall": {"size": [27, 10], "src": "Wikipedia; here the east wing's top floor, 7.5 m high"}}
SIGNATURE = ["upper crag", "palas west wing", "palas west gable", "palas court gable", "north stair tower", "north stair turret shafts", "west front turrets shafts",
             "balcony front 1", "square tower", "gatehouse", "gatehouse gable", "knights' gallery arcade", "bower"]
ABOUT = ("NEUSCHWANSTEIN (Bavaria; Ludwig II, 1869-86) as it stands, on its narrow crag over the Poellat gorge, every building on its surveyed plan "
         "(OSM; x along the ridge to the east-north-east, z toward the gorge): the red-brick GATEHOUSE at the east with its stepped gable over the gate, "
         "crenellated cornice and two round stair towers; the LOWER COURT with the gallery and the 45 m SQUARE TOWER (its platform reached by a newel stair), "
         "the embankment with the unbuilt chapel's choir and the flight up to the UPPER COURT; the KNIGHTS' HOUSE with its arcaded gallery and the BOWER with its "
         "tower; the white limestone PALAS at the west tip -- two cuboids at a flat angle under their own steep slate roofs, the court gable and the west gable "
         "over the gorge, the NORTH STAIR TOWER (the main stair, 62 m over the court) with its slender turret, corbelled turrets with tall cones, the two-storey "
         "BALCONY before the THRONE HALL (apse, gallery on two tiers of columns), the SINGERS' HALL on the top floor; every floor reached by its stairs; the "
         "wooded mountain falling to the gorge; the classic view is from the Marienbruecke at (-144, ~92, 255). Plans " + ATTRIBUTION +
         "; heights estimated. (code/tools/archgen/neuschwanstein.py)")
D.write("assets/architecture/neuschwanstein.json", name="Neuschwanstein", about=ABOUT, params={"detail": 3}, era="1869-today", region="Bavaria",
        railing={"type": "stone", "height": 1.0}, facts=FACTS, signature=SIGNATURE)

BRICK = ["gatehouse", "gatehouse gable", "gatehouse gable panels", *TBN]
GOLD = [n for n in D.parts if n.endswith("finials") or n.endswith("finial")]
rules = [
    {"parts": "kind:glass", "pattern": "glass/quarries"},
    {"parts": ["throne columns"], "pattern": "stone/plaster", "palette": "potala-red", "_about": "the Throne Hall's porphyry-red columns"},
    {"parts": ["throne columns upper", "throne hall ceiling", "throne apse dome"], "pattern": "stone/plaster", "palette": "glazed-blue", "_about": "the blue of its upper tier and its painted sky"},
    {"parts": ["upper crag", "lower crag", "court stair", "forecourt"], "surface": "floor", "pattern": "floors/flagstones", "palette": "gravel", "_about": "the courts' paving"},
    {"parts": ["mountain rock", "mountain near rock", "upper crag", "lower crag"], "pattern": "stone/rock face", "palette": "redeemer-granite", "scale": 6.0,
     "_about": "the crag and the gorge's walls: weathered grey-green limestone"},
    {"parts": ["mountain", "mountain near"], "pattern": "materials/grass", "palette": "cloud-forest", "scale": 8.0, "_about": "the wooded mountain"},
    {"parts": [n for n in D.parts if n.startswith("spruces") and n.endswith("trunks")], "pattern": "timber/boards", "palette": "kapell-wood", "_about": "the trunks"},
    {"parts": [n for n in D.parts if n.startswith("spruces")], "pattern": "materials/grass", "palette": "cloud-forest", "scale": 2.0, "_about": "the spruces"},
    {"surface": "roof", "pattern": "roofs/slate", "palette": "chenonceau-slate", "_about": "the blue-grey slate roofs and cones"},
    {"parts": GOLD, "pattern": "roofs/gold leaf", "palette": "gold", "_about": "the gilt finials and vanes"},
    {"parts": [n for n in D.parts if n.endswith(" cones") or n.endswith(" cone") or n.endswith(" spire")], "pattern": "roofs/slate", "palette": "chenonceau-slate"},
    {"surface": "floor", "side": "in", "pattern": "floors/flagstones", "palette": "sandstone-grey"},
    {"parts": ["court stair", "forecourt"], "pattern": "floors/flagstones", "palette": "gravel"},
    {"surface": "wall", "side": "in", "pattern": "stone/plaster", "palette": "plaster-white"},
    {"parts": ["gatehouse"], "side": "out", "surface": "wall", "within": [32.6, -16.5, 34.2, 20.2], "facing": "w", "pattern": "stone/ashlar fine", "palette": "hatshepsut-limestone",
     "_about": "the gatehouse's court front: limestone like the courts' buildings"},
    {"parts": BRICK, "side": "out", "surface": "wall", "pattern": "stone/brick", "palette": "munich-brick", "_about": "the gatehouse's red brick"},
    {"pattern": "stone/ashlar fine", "palette": "hatshepsut-limestone", "_about": "the near-white limestone fronts (cream, its veins pale)"}]
fin = {"name": "Neuschwanstein", "building": "architecture/neuschwanstein",
       "_about": "Neuschwanstein (written by code/tools/archgen/neuschwanstein.py): white limestone fronts, the gatehouse in red brick, blue-grey slate roofs and cones, "
                 "gilt finials, the grey crag and the dark woods round it.",
       "stone": {"color": "#ece6d8", "accent": "#d6cfbe", "pat": "ashlar"}, "rules": rules}
write_json("assets/finishes/neuschwanstein.json", fin)
index_add(("Architecture", "architecture/neuschwanstein"), ("Finishes", "finishes/neuschwanstein"))
print("neuschwanstein: parts", len(D.parts), "trees", len(trees))
