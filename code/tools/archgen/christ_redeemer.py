# CHRIST THE REDEEMER (Cristo Redentor), Corcovado, Rio de Janeiro -- Paul Landowski (the figure), Heitor da Silva Costa
# (the engineering), Gheorghe Leonida (the face), 1922-31: an Art Deco Christ of reinforced concrete clad in a mosaic of
# soapstone triangles, his arms spread over the city from the top of the granite peak.
# REBUILT 2026-12-22 (arch pass): the summit as a TERRAIN (revival.crag) with its sheer east and south faces and the
# wooded ridge west and north; the access terraces, stairs, escalators and the panoramic lift on their OSM places; the
# pedestal hollow with the chapel inside; the figure at its true 30 m, the head bowed, the hands open, the hair in locks.
# SOURCED (Wikipedia, Christ the Redeemer (statue)): the statue 30 m high without its 8 m pedestal, its arms 28 m across;
# reinforced concrete under a soapstone mosaic; facing EAST (the city, Guanabara Bay, the Sugarloaf); the chapel of Nossa
# Senhora Aparecida under the statue (2006); escalators, walkways and lifts to the platform (2003); 220 steps from the
# train's arrival (Trem do Corcovado: "about 80 steps" from the second floor to the top); Corcovado 710 m (OSM peak node).
# OSM ((c) OpenStreetMap contributors, ODbL 1.0; code/tools/archgen/osm/christ-the-redeemer.json, fetched 2026-12-22): the
# statue's node (the origin), the footways ringing it (the platform's reach: 12 m north and south, 11 m ahead), the two
# escalators (`highway=steps conveying=yes`, 16-17 m long, both climbing east up the north-west side), the stairs on the
# south-west, the snack bar (Terraco Corcovado) south-west, the lift tower (24.3 m) 52 m behind, the train's end north-west.
# WELL KNOWN, NOT RE-CHECKED: the robe falling straight in long vertical folds, the cord at the waist, the mantle over the
# shoulders, the sleeves hanging from the level arms in long drapes; the sacred heart on the chest; the head bowed; the
# hair parted and falling to the shoulders; the pedestal's stepped Art Deco crown; the triangles' pale grey-green.
# ESTIMATED: every section of the figure (from photographs against the 30 m); the levels (platform; the "second floor"
# 10 m under it; the arrival level 20 m under it; the lift's foot 42 m under it -- so the stairs here are 118, not 220:
# the rest go on down to the train out of the model); the pedestal's plan (13 m) and the chapel's (9 m); the peak's shape.
# NOT BUILT: the rack railway and its station, the van terminal, the mosaic's triangles one by one (a pattern), the
# floodlights, the shops under the terraces.
# The figure is built in `loft`s, not as a `statue` marker: the people engine has no pose with the arms spread level, and
# the Art Deco column of the robe is not a dressed body.
# Frame: the statue on the origin facing +z (EAST); +x north, -x south, -z west (the ridge, the access); y up from the
# model's foot, 90 m under the platform.
#     python3 code/tools/archgen/christ_redeemer.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, blob_loft, horn_loft
from stairs import top_flight
from revival import crag
from geom import inside
from statuary import statue, FACE_PZ

NAME = "christ-the-redeemer"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
PK = 90.0                                        # the summit platform's level (710 m)
L1, L0, LB = PK - 10.0, PK - 20.0, PK - 42.0     # the "second floor" terrace, the arrival level, the lift's foot

# ---------------------------------------------------------------- THE PLAN (OSM-placed, in the statue's frame)
U = [(-15.0, -14.0), (21.0, -14.0), (21.0, -3.0), (15.0, 5.0), (10.0, 12.0), (-10.0, 12.0), (-15.0, 7.0)]   # the summit platform
M = [(-11.0, -42.0), (21.0, -42.0), (21.0, -30.0), (-11.0, -30.0), (-11.0, -22.0), (-24.0, -22.0), (-24.0, -42.0)]   # the second-floor terrace
LO = [(-12.0, -68.0), (16.0, -68.0), (16.0, -55.0), (-12.0, -55.0)]   # the arrival level
PZ = [(-16.0, -96.0), (16.0, -96.0), (16.0, -76.0), (-16.0, -76.0)]   # the lift's forecourt, where the road comes up
TW = (-12.6, -81.6, -7.4, -76.4)                                       # the panoramic lift's tower (x0, z0, x1, z1)
BR = [(-7.4, -81.0), (-3.4, -81.0), (-3.4, -68.0), (-7.4, -68.0)]      # the bridge from its top to the arrival level
SW_, ST_X = 3.0, -6.5                                                  # the stairs' width and line (x)
ESC_W = 2.6                                                            # an escalator pair's width

def seg_d(p, a, b):
    ax, az = b[0] - a[0], b[1] - a[1]; L2 = ax * ax + az * az
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * az) / L2)) if L2 else 0.0
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * az)
def poly_d(p, P):
    if inside(p[0], p[1], P): return 0.0
    return min(seg_d(p, P[i], P[(i + 1) % len(P)]) for i in range(len(P)))

# ---------------------------------------------------------------- THE PEAK: a terrain from the platform's edge down
# (drop under the platform by the distance d out from its edge, for eight bearings from +z (east) round by +x (north):
#  sheer to the east and south -- the face the city sees -- the long wooded ridge to the west, where the road, the
#  railway and the lift come up)
PROF = {0: [(0, 1.5), (2, 6), (6, 25), (14, 50), (28, 70), (50, 84), (70, 90)],                       # E
        45: [(0, 1.5), (3, 9), (10, 32), (22, 58), (45, 80), (75, 90)],                               # NE
        90: [(0, 1.5), (8, 9), (20, 22), (40, 45), (70, 70), (105, 90)],                              # N
        135: [(0, 1.5), (12, 8), (25, 12), (45, 24), (70, 45), (100, 70), (125, 90)],                 # NW
        180: [(0, 1.5), (14, 9.5), (28, 10.5), (42, 19.5), (53, 21), (56, 30), (62, 42), (82, 46), (105, 66), (130, 90)],   # W
        225: [(0, 1.5), (8, 6), (20, 12), (35, 28), (60, 55), (95, 85), (110, 90)],                   # SW
        270: [(0, 1.5), (3, 8), (9, 35), (20, 60), (38, 78), (65, 90)],                               # S
        315: [(0, 1.5), (3, 8), (8, 30), (18, 55), (35, 75), (60, 88), (80, 90)]}                     # SE
def pl(prof, d):
    for (d0, h0), (d1, h1) in zip(prof, prof[1:]):
        if d <= d1: return h0 + (h1 - h0) * (d - d0) / (d1 - d0)
    return prof[-1][1]
def natural(x, z):
    d = poly_d((x, z), U)
    b = math.degrees(math.atan2(x, z)) % 360
    k0 = int(b // 45) * 45 % 360; k1 = (k0 + 45) % 360; t = (b - int(b // 45) * 45) / 45
    drop = pl(PROF[k0], d) * (1 - t) + pl(PROF[k1], d) * t
    n = (1.6 * math.sin(.11 * x + .7) * math.cos(.13 * z - .3) + 1.1 * math.sin(.23 * x - .19 * z + 1.3) + .6 * math.sin(.41 * z + .37 * x)) * min(1.0, d / 12.0)
    return max(0.0, PK - drop + n)
# CUTS: where something is built the ground is kept under it (a terrace, a flight's line, the lift's foot)
def flight_cut(x0, z0, x1, z1, y0, y1):      # a flight's strip climbing +z from z0 (y0) to z1 (y1)
    return ([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], lambda x, z: y0 + (y1 - y0) * max(0.0, min(1.0, (z - z0) / (z1 - z0))))
ESC2 = (17.0 - ESC_W / 2, -14.0, L1, PK)         # (x0, z top edge, y foot, y top)
ESC1 = (11.3 - ESC_W / 2, -42.0, L0, L1)
ESC_RUN = .346; ESC_RISE = .2                    # 30 degrees
def esc_len(y0, y1): return math.ceil((y1 - y0) / ESC_RISE - 1e-6) * ESC_RUN
STR_RUN, STR_RISE = .30, .17
def str_len(y0, y1): return max(2, math.ceil((y1 - y0) / STR_RISE - 1e-6)) * STR_RUN
LAND = 2.5
# the stair west of the platform: two flights of five metres with a landing, up from the second floor; and again from the arrival level
FL = []                                          # (name, top z, y0, y1)
z = -14.0
for nm, y0, y1 in (("stair 4", PK - 5, PK), ("stair 3", L1, PK - 5)):
    FL.append((nm, z, y0, y1)); z -= str_len(y0, y1) + LAND
z = -42.0
for nm, y0, y1 in (("stair 2", L0 + 5, L1), ("stair 1", L0, L0 + 5)):
    FL.append((nm, z, y0, y1)); z -= str_len(y0, y1) + LAND
CUTS = [(U, lambda x, z: PK), (M, lambda x, z: L1), (LO, lambda x, z: L0), (PZ, lambda x, z: LB),
        ([(TW[0], TW[1]), (TW[2], TW[1]), (TW[2], TW[3]), (TW[0], TW[3])], lambda x, z: LB)]
for nm, zt, y0, y1 in FL:
    L = str_len(y0, y1); CUTS.append(flight_cut(ST_X - SW_ / 2, zt - L - LAND, ST_X + SW_ / 2, zt, y0, y1))
for x0, zt, y0, y1 in (ESC2, ESC1):
    L = esc_len(y0, y1); CUTS.append(flight_cut(x0, zt - L, x0 + ESC_W, zt, y0, y1))
PAD = 2.5
def ground(x, z):
    g = natural(x, z)
    for P, lv in CUTS:
        d = poly_d((x, z), P)
        if d < PAD + 3.0:
            cap = lv(x, z) - .15 + d * 1.6                     # (flush under it, and a slope up from its edge: no ditch)
            g = min(g, cap)
    e = min(x + 130.0, 130.0 - x, z + 140.0, 120.0 - z)          # (a falling skirt at the border: down to the foot)
    if e < 24.0: g *= (e / 24.0) ** .7
    return max(0.0, g)
def near_cut(x, z): return any(poly_d((x, z), P) < PAD + 4.0 for P, _ in CUTS)
GND = crag(A, "corcovado", ground, (-130.0, -140.0, 130.0, 120.0), 10.0, fine=(-40.0, -110.0, 40.0, 30.0), fine_cell=2.5,
           steep=1.15, ledge=3.2, rock_ok=lambda x, z: poly_d((x, z), U) > .5 and not any(poly_d((x, z), P) < PAD + 4.0 for P, _ in CUTS[1:]), base=-1.0, seed=7,
           about="CORCOVADO's top, 710 m: a granite needle, sheer to the east and the south over the city, its ridge falling gentler west "
                 "and north under the Tijuca forest, where the road, the rack railway and the lift come up",
           rock_about="its bare grey granite: the sheer east and south faces, streaked")
def low_under(P, step=2.0):
    xs = [p[0] for p in P]; zs = [p[1] for p in P]; lo = 1e9
    x = min(xs)
    while x <= max(xs) + 1e-6:
        zz = min(zs)
        while zz <= max(zs) + 1e-6:
            if poly_d((x, zz), P) < .6: lo = min(lo, GND.y(x, zz))
            zz += step
        x += step
    return lo

# ---------------------------------------------------------------- THE TERRACES
def terrace(name, P, top, about):
    y0 = math.floor(low_under(P) - 1.0)
    A(name, {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "height": r4(top - y0), "walked": True, "at": [[0, r4(y0), 0, 0]]}, about=about)
terrace("platform", U, PK, "the summit PLATFORM round the pedestal, paved, on its retaining walls at the edge of the cliff")
terrace("second floor", M, L1, "the SECOND FLOOR terrace behind, 10 m down: the last flights and the upper escalator start here; the snack bar on its south-west")
terrace("arrival terrace", LO, L0, "the ARRIVAL level, 20 m down the ridge: the lower escalator, the stairs, the bridge from the lift")
terrace("lift forecourt", PZ, LB, "the lift's FORECOURT, 42 m under the platform, where the road from the vans comes up")
# railings: along every terrace's edge, broken where a flight or the bridge comes in
def rails(name, P, y, gaps, about=None):
    """white tube railings 1.1 m high along the polygon's edges, broken where a gap box (x0, z0, x1, z1) covers the edge"""
    pts = []
    n = len(P); runs = []; cur = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; L = math.dist(a, b); k = max(1, int(L / 1.0))
        for j in range(k + 1):
            p = (a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k)
            if any(g[0] <= p[0] <= g[2] and g[1] <= p[1] <= g[3] for g in gaps):
                if len(cur) > 1: runs.append(cur)
                cur = []
            elif not cur or math.dist(cur[-1], p) > 1e-6: cur.append(p)
    if len(cur) > 1: runs.append(cur)
    if len(runs) > 1 and not any(g[0] <= P[0][0] <= g[2] and g[1] <= P[0][1] <= g[3] for g in gaps) and math.dist(runs[0][0], runs[-1][-1]) < 1.01:
        runs[0] = runs.pop() + runs[0][1:]
    out = []
    for k, run in enumerate(runs):
        # (only the corners kept: a straight run is one segment)
        keep = [run[0]] + [q for p, q, r in zip(run, run[1:], run[2:]) if abs((q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])) > 1e-6] + [run[-1]]
        if math.dist(keep[0], keep[-1]) < .5: continue
        nm = f"{name} {k + 1}"
        A(nm, {"type": "sweep", "step": 2.0, "profile": [[-.06, 0], [.06, 0], [.06, 1.1], [-.06, 1.1]],
               "path": [[r4(x), r4(y), r4(z)] for x, z in keep]}, about=about if k == 0 else None)
        out.append(nm)
    return out
RAILS = []
gx = lambda x0, x1, z: (x0, z - 1.0, x1, z + 1.0)
gz = lambda z0, z1, x: (x - 1.0, z0, x + 1.0, z1)
RAILS += rails("platform rail", U, PK, [gx(ST_X - SW_ / 2, ST_X + SW_ / 2, -14.0), gx(ESC2[0], ESC2[0] + ESC_W, -14.0)],
               "the platform's white railing, over the drop")
RAILS += rails("second floor rail", M, L1, [gx(ST_X - SW_ / 2, ST_X + SW_ / 2, -42.0), gx(ESC1[0], ESC1[0] + ESC_W, -42.0),
                                             (ST_X - SW_ / 2, -31.0, ST_X + SW_ / 2, -29.0), (ESC2[0], -31.0, ESC2[0] + ESC_W, -29.0)])
RAILS += rails("arrival rail", LO, L0, [(BR[0][0], -69.0, BR[1][0], -67.0), (ST_X - SW_ / 2, -69.0, ST_X + SW_ / 2, -54.0),
                                         (ESC1[0], -69.0, ESC1[0] + ESC_W, -54.0)])
RAILS += rails("forecourt rail", PZ, LB, [(-16.5, -96.5, 16.5, -95.5)])

# ---------------------------------------------------------------- THE STAIRS AND THE ESCALATORS
for nm, zt, y0, y1 in FL:
    fd, L = top_flight(ST_X, zt, "+z", y0, y1, SW_, run=STR_RUN, rise=STR_RISE, ground=r4(y0 - 6.0), railing=False)
    A(nm, fd, about="the STAIRS up the ridge (220 steps from the train in all): flights of five metres with landings, railed in white" if nm == "stair 1" else None)
    for k, x in enumerate((ST_X - SW_ / 2 + .06, ST_X + SW_ / 2 - .06)):
        RAILS.append(A(f"{nm} rail {k + 1}", {"type": "sweep", "step": 2.0, "profile": [[-.05, 0], [.05, 0], [.05, 1.0], [-.05, 1.0]],
                                             "path": [[r4(x), r4(y0), r4(zt - L - .3)], [r4(x), r4(y0), r4(zt - L + .1)], [r4(x), r4(y1), r4(zt - .1)], [r4(x), r4(y1), r4(zt + (LAND - .2 if nm in ("stair 3", "stair 1") else .3))]]},
                       about="its white rails" if nm == "stair 1" and k == 0 else None))
    if nm in ("stair 3", "stair 1"):           # (the landing on top of it, where the next flight starts)
        A(f"{nm} landing", {"type": "prism", "plan": {"rect": [SW_, LAND]}, "height": r4(y1 - (y1 - 8.0)), "walked": True,
                            "at": [[ST_X, r4(y1 - 8.0), r4(zt + LAND / 2), 0]]})
ESC = []
for nm, (x0, zt, y0, y1) in (("upper escalator", ESC2), ("lower escalator", ESC1)):
    fd, L = top_flight(x0 + ESC_W / 2, zt, "+z", y0, y1, ESC_W, run=ESC_RUN, rise=ESC_RISE, ground=r4(y0 - 6.0), railing=False)
    A(nm, fd, about="the ESCALATORS (2003), a pair under one canopy, glass-sided, up the north-west flank" if nm == "upper escalator" else None)
    z0 = zt - L
    for k, x in enumerate((x0 + .06, x0 + ESC_W - .06)):
        A(f"{nm} balustrade {k + 1}", {"type": "sweep", "step": 2.0, "profile": [[-.06, 0], [.06, 0], [.06, 1.05], [-.06, 1.05]],
                                        "path": [[r4(x), r4(y0), r4(z0 - .4)], [r4(x), r4(y0), r4(z0 + .4)], [r4(x), r4(y1), r4(zt - .2)], [r4(x), r4(y1), r4(zt + .3)]]},
          about="its glass balustrades and handrails" if k == 0 and nm == "upper escalator" else None)
        ESC.append(f"{nm} balustrade {k + 1}")
    for k in range(int(L // 5.0) + 1):
        zz = z0 + .3 + k * (L - .6) / max(1, int(L // 5.0)); yy = y0 + (y1 - y0) * (zz - z0) / L
        for xx in (x0 + .12, x0 + ESC_W - .12):
            ESC.append(A(f"{nm} post {k + 1}{'ab'[xx > x0 + 1]}", {"type": "column", "radius": .08, "height": r4(3.1 + .45), "sides": 6, "at": [[r4(xx), r4(yy - .4), r4(zz), 0]]}))
    A(f"{nm} canopy", {"type": "sweep", "step": 2.0, "profile": [[-ESC_W / 2 - .4, 0], [ESC_W / 2 + .4, 0], [ESC_W / 2 + .4, .15], [0, .55], [-ESC_W / 2 - .4, .15]],
                       "path": [[r4(x0 + ESC_W / 2), r4(y0 + 3.1), r4(z0 - .4)], [r4(x0 + ESC_W / 2), r4(y1 + 3.1), r4(zt + .3)]]},
      about="the escalators' light canopy" if nm == "upper escalator" else None)
    ESC += [nm + " canopy"]

# ---------------------------------------------------------------- THE PANORAMIC LIFT
TWW, TWL, TWH = TW[2] - TW[0], TW[3] - TW[1], 25.6
TX, TZ = (TW[0] + TW[2]) / 2, (TW[1] + TW[3]) / 2
liftdoor = lambda: {"at": 0, "width": 1.0, "sill": 0, "springing": 2.15, "head": {"profile": "flat"}, "glass": False}
glass_band = lambda h0, h1: [{"at": 0, "width": r4(TWL - 1.4), "sill": r4(h0), "springing": r4(h1), "head": {"profile": "flat"}, "glass": True}]
A("lift tower", {"type": "enclosure", "plan": {"rect": [r4(TWW), r4(TWL)]}, "thickness": .3, "height": r4(L0 - LB), "openings": [],
                 "faces": {"1": [liftdoor()], "0": glass_band(3.0, L0 - LB - 1.0), "2": glass_band(3.0, L0 - LB - 1.0), "3": glass_band(3.0, L0 - LB - 1.0)},
                 "at": [[r4(TX), r4(LB), r4(TZ), 0]]},
  about="the PANORAMIC LIFT's tower (OSM: 24.3 m), glazed up three sides, from the road's forecourt to the arrival level")
A("lift tower top", {"type": "enclosure", "plan": {"rect": [r4(TWW), r4(TWL)]}, "thickness": .3, "height": r4(TWH - (L0 - LB)), "openings": [],
                     "faces": {"1": [liftdoor()], "0": glass_band(1.0, 2.8), "2": glass_band(1.0, 2.8), "3": glass_band(1.0, 2.8)},
                     "at": [[r4(TX), r4(L0), r4(TZ), 0]]}, about="its top storey, the door onto the bridge")
A("lift tower roof", box(TWW + .6, TWL + .6, .35, [[r4(TX), r4(LB + TWH), r4(TZ), 0]]))
A("elevator", {"type": "marker", "role": "elevator", "at": [[r4(TX), r4(LB), r4(TZ), 0]],
               "data": {"ys": [r4(LB), r4(L0)], "door": r4(TWW / 2), "wall": .3, "shaft": [-2.3, 2.3, -2.3, 2.3], "speed": 2.5}},
  about="the lift: its car at the forecourt, its doors east (+x); it stops there and at the arrival level -- the game's (elevators.js)")
A("lift bridge", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in BR]}, "height": .6, "walked": True, "cantilever": True,
                  "at": [[0, r4(L0 - .6), 0, 0]]}, about="the bridge from the lift's top door to the arrival level")
A("lift bridge piers", {"type": "column", "radius": .35, "height": r4(L0 - .6 - LB + 2), "sides": 8,
                        "at": [[r4(x), r4(LB - 2), r4(z), 0] for x, z in ((-6.9, -80.5), (-3.9, -80.5))]})
RAILS += rails("bridge rail", BR, L0, [(TW[2] - .5, -82.0, TW[2] + .5, -76.0), (-8.0, -68.5, -3.0, -67.0)])

# ---------------------------------------------------------------- THE SNACK BAR (Terraco Corcovado, OSM)
SB = [(-13.5, -27.8), (-16.9, -31.3), (-22.0, -26.3), (-18.6, -22.8)]
A("snack bar", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in SB]}, "thickness": .25, "height": 2.94, "interior": True,
                "openings": [{"at": 0, "width": 2.2, "sill": .9, "springing": 2.3, "head": {"profile": "flat"}, "glass": True}],
                "faces": {"0": [{"at": 0, "width": 1.4, "sill": 0, "springing": 2.3, "head": {"profile": "flat"}, "glass": False}]},
                "at": [[0, r4(L1), 0, 0]]}, about="the SNACK BAR on the second floor's south-west lobe (OSM: Terraco Corcovado)")
A("snack bar roof", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in ((-13.1, -27.8), (-16.9, -31.7), (-22.4, -26.3), (-18.6, -22.4))]},
                     "height": .3, "flatRoof": True, "at": [[0, r4(L1 + 2.94), 0, 0]]})

# ---------------------------------------------------------------- THE PEDESTAL AND ITS CHAPEL
PW, PT = 13.0, 1.6                               # the pedestal's width; its walls round the chapel
CH = 4.6                                         # the chapel's height
A("pedestal plinth", box(PW + 1.2, PW + 1.2, .45, [[0, PK, 0, 0]], walked=True), about="the pedestal's plinth step, the chapel's floor inside")
A("pedestal", {"type": "enclosure", "plan": {"rect": [PW, PW]}, "thickness": PT, "height": CH, "openings": [], "interior": True,
               "faces": {"2": [{"at": 0, "width": 1.8, "sill": 0, "springing": 3.4, "head": {"profile": "flat"}, "glass": False}]},
               "at": [[0, PK, 0, 0]]},
  about="the PEDESTAL, 8 m, hollow: the CHAPEL of Nossa Senhora Aparecida inside (consecrated 2006), its door in the back, west")
A("pedestal block", {"type": "prism", "plan": {"rect": [PW, PW]}, "height": r4(6.4 - CH), "at": [[0, r4(PK + CH), 0, 0]]},
  about="its upper mass over the chapel's ceiling")
A("pedestal cornice", box(PW + .7, PW + .7, .5, [[0, r4(PK + 6.4), 0, 0]]))
A("pedestal crown", box(PW - 1.6, PW - 1.6, .6, [[0, r4(PK + 6.9), 0, 0]]))
A("pedestal crown 2", box(PW - 3.6, PW - 3.6, .5, [[0, r4(PK + 7.5), 0, 0]]), about="its crown stepped back twice, Art Deco")
for k, y in enumerate((1.6, 4.2)):
    A(f"pedestal band {k + 1} sides", box(.12, PW, .18, [[r4(sx * (PW / 2 + .06)), r4(PK + y), 0, 0] for sx in (-1, 1)]))
    A(f"pedestal band {k + 1}", box(PW, .12, .18, [[0, r4(PK + y), r4(PW / 2 + .06), 0]]),
      about="flat Art Deco bands round it" if k == 0 else None)
    A(f"pedestal band {k + 1} back", box(r4(PW / 2 - 1.15), .12, .18, [[r4(sx * (PW / 4 + .575)), r4(PK + y), r4(-PW / 2 - .06), 0] for sx in (-1, 1)]))
A("chapel door frame", box(.4, .3, 3.6, [[r4(sx * 1.1), PK, r4(-PW / 2 - .1), 0] for sx in (-1, 1)]), about="the chapel's door frame")
A("chapel door lintel", box(2.6, .3, .5, [[0, r4(PK + 3.4), r4(-PW / 2 - .1), 0]]))
CI = PW / 2 - PT
A("altar", box(2.6, 1.0, 1.0, [[0, r4(PK + .45), r4(CI - .8), 0]]), about="the altar against the east wall")
A("altar niche", box(1.6, .3, 2.4, [[0, r4(PK + 1.45), r4(CI - .15), 0]]), about="the raised niche over the altar, blue")
A("aparecida plinth", box(.7, .5, .35, [[0, r4(PK + 1.45), r4(CI - .55), 0]]))
AP = PK + 1.8; AZ = CI - .55
A("aparecida mantle", {"type": "loft", "axis": "y", "sides": 12, "at": [[0, r4(AP), r4(AZ), 0]],
                       "sections": [{"s": 0, "a": .34, "b": .2}, {"s": .45, "a": .26, "b": .17}, {"s": .85, "a": .14, "b": .12}, {"s": 1.0, "a": .12, "b": .11}]},
  about="OUR LADY APARECIDA: the small dark figure in her deep-blue mantle, spreading to its foot")
A("aparecida face", {**blob_loft(.075, .1, .07, sides=8), "at": [[0, r4(AP + .93), r4(AZ - .1), 0]]})
A("aparecida crown", {"type": "loft", "axis": "y", "sides": 10, "at": [[0, r4(AP + 1.0), r4(AZ), 0]],
                      "sections": [{"s": 0, "a": .1, "b": .1}, {"s": .1, "a": .13, "b": .13}, {"s": .2, "a": .1, "b": .1}, {"s": .28, "a": .02, "b": .02}]},
  about="her gold crown")
F0 = PK + 8.0                                    # the figure's foot: the pedestal's top

# ---------------------------------------------------------------- THE FIGURE: 30 m, in lofts
SY = 30.0 / 26.72                                # (the figure's sections drawn to a 26.72 m height, set to the true 30)
def Y(y): return r4(y * SY)
def robe(y):
    """the robe's half-width (x), half-depth (z) and roundness at drawing height y over the foot"""
    rows = [(0.0, 3.0, 2.3, 2.4), (6.0, 2.75, 2.0, 2.4), (11.5, 2.55, 1.8, 2.3), (14.0, 2.6, 1.85, 2.3), (17.0, 2.8, 1.9, 2.3), (19.5, 3.15, 1.95, 2.5),
            (21.0, 3.4, 1.65, 2.8), (21.8, 2.85, 1.45, 2.4), (22.4, 1.75, 1.15, 2.1), (22.8, .95, .85, 2.0)]
    for (y0, a0, b0, n0), (y1, a1, b1, n1) in zip(rows, rows[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0); return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t, n0 + (n1 - n0) * t
    return rows[-1][1:]
def surf(ux, y, side=1):
    a, b, n = robe(y); return side * b * max(0.0, 1 - min(1.0, abs(ux) / a) ** n) ** (1 / n)
YR = [0.0, 1.2, 6.0, 11.5, 14.0, 17.0, 19.5, 21.0, 21.8, 22.4, 22.8]
CHEST = {19.5: .12, 21.0: .1, 21.8: .1, 22.4: .15, 22.8: .2}
FIG = []
def F(name, d, about=None):
    FIG.append(A(name, d, about=about)); return name
F("robe", {"type": "loft", "axis": "y", "sides": 28, "smooth": 2, "at": [[0, r4(F0), 0, 0]],
           "sections": [{"s": Y(y), "v": CHEST.get(y, 0), "a": r4(robe(y)[0]), "b": r4(robe(y)[1]), "n": r4(robe(y)[2])} for y in YR]},
  about="CHRIST: the robe falling straight to the feet, the Art Deco column of the figure, 30 m")
# the long straight folds down the robe, front and back: ribs on its surface, deepest in the middle of the front
for k, (ux, w) in enumerate(((-2.25, .8), (-1.55, 1.0), (-.85, 1.1), (-.2, 1.3), (.45, 1.1), (1.15, 1.0), (1.85, .9), (2.45, .7))):
    for side in (1, -1):
        if side < 0 and k in (0, 7): continue
        secs = [{"s": Y(y), "u": r4(ux), "v": r4(surf(ux, y, side) * .97), "a": r4(.2 * w * f), "b": r4(.26 * w * f)}
                for y, f in ((0.15, 1), (4.0, 1), (8.0, 1), (10.6, .8), (11.45, .25))]
        F(f"fold {k + 1} {'front' if side > 0 else 'back'}", {"type": "loft", "axis": "y", "sides": 6, "at": [[0, r4(F0), 0, 0]], "sections": secs},
          about="the robe's long straight folds, to the hem" if (k == 0 and side > 0) else None)
for k, ux in enumerate((-1.7, -.95, -.25, .5, 1.25, 1.85)):
    secs = [{"s": Y(y), "u": r4(ux * (1 + (y - 12.3) * .02)), "v": r4(surf(ux, y) * .97), "a": r4(.17 * w), "b": r4(.2 * w)}
            for y, w in ((12.3, .3), (12.9, 1), (15.0, 1), (17.0, .8), (18.2, .2))]
    F(f"upper fold {k + 1}", {"type": "loft", "axis": "y", "sides": 6, "at": [[0, r4(F0), 0, 0]], "sections": secs},
      about="the tunic's folds above the cord, gathered up to the chest" if k == 0 else None)
F("neckline", {"type": "loft", "axis": "y", "sides": 16, "at": [[0, r4(F0), 0, 0]],
               "sections": [{"s": Y(21.9), "v": .12, "a": 2.3, "b": 1.42, "n": 2.3}, {"s": Y(22.35), "v": .16, "a": 1.95, "b": 1.3, "n": 2.2}, {"s": Y(22.6), "v": .2, "a": 1.3, "b": 1.0}, {"s": Y(22.78), "v": .25, "a": .75, "b": .7}]},
  about="the mantle's folds round the neck")
F("cord", {"type": "loft", "axis": "y", "sides": 28, "at": [[0, r4(F0), 0, 0]],
           "sections": [{"s": Y(11.55), "a": 2.64, "b": 1.89, "n": 2.3}, {"s": Y(12.15), "a": 2.66, "b": 1.91, "n": 2.3}]}, about="the cord at the waist")
F("cord ends", {"type": "loft", "axis": "y", "sides": 6, "at": [[0, r4(F0), 0, 0]],
                "sections": [{"s": Y(7.0), "u": .4, "v": 1.97, "a": .14, "b": .14}, {"s": Y(11.8), "u": .3, "v": 1.9, "a": .16, "b": .16}]})
F("feet", {**blob_loft(.6, .32, .95), "at": [[r4(x), r4(F0 + .12), 2.15, 0] for x in (-.8, .8)]}, about="the feet under the hem")
F("statue base", box(6.8, 5.4, .65, [[0, r4(F0 - .5), 0, 0]], flatRoof=True))
# the arms spread level, 28 m from fingertip to fingertip, the sleeves hanging from them in long drapes to the body
AY = 21.2                                        # (the arms' line, drawing height)
for j, nm in ((1, "right"), (-1, "left")):       # (his right hand is -x: "right" here is the +x one, the viewer's right as he faces +z)
    secs = [(2.4, AY, 1.0, 1.2, 1.4), (4.0, AY, .95, 1.1, 5.4), (6.5, AY + .03, .85, 1.0, 3.6), (9.0, AY + .05, .72, .85, 2.0), (10.5, AY + .05, .58, .68, 1.0),
            (11.3, AY + .03, .42, .45, .5)]
    sections = [{"s": r4(j * x), "u": 0, "v": Y(v), "a": r4(a), "b": r4(b * SY), "b2": r4(b2 * SY), "n": 2.2} for x, v, a, b, b2 in secs]
    if j < 0: sections = sections[::-1]
    F(f"{nm} arm", {"type": "loft", "axis": "x", "sides": 16, "smooth": 2, "at": [[0, r4(F0), 0, 0]], "sections": sections},
      about="the ARMS spread level, 28 m from hand to hand, the sleeves falling from them in long drapes to the body's sides" if j > 0 else None)
    # the sleeve's folds: ribs down the hanging drape's front
    for k, (x, top, bot) in enumerate(((3.6, AY - 1.0, AY - 4.8), (5.2, AY - .9, AY - 3.9), (6.9, AY - .8, AY - 2.9))):
        F(f"{nm} sleeve fold {k + 1}", {"type": "loft", "axis": "y", "sides": 6, "at": [[0, r4(F0), 0, 0]],
                                        "sections": [{"s": Y(bot + .25), "u": r4(j * (x + .15)), "v": .02, "a": .1, "b": .12},
                                                     {"s": Y(bot + 1.0), "u": r4(j * x), "v": .55, "a": .17, "b": .2},
                                                     {"s": Y(top), "u": r4(j * (x - .2)), "v": .55, "a": .15, "b": .18}]},
          about="the sleeves' folds, hanging" if (j > 0 and k == 0) else None)
    F(f"{nm} cuff", {"type": "loft", "axis": "x", "sides": 14, "at": [[0, r4(F0), 0, 0]],
                     "sections": ([{"s": r4(j * x), "v": Y(AY + .03), "a": a, "b": r4(b * SY)} for x, a, b in ((10.7, .6, .7), (11.2, .62, .72))])[::j]},
      about="the sleeve's edge at the wrist" if j > 0 else None)
    # the open hand, palm to the front: ONE shallow paddle curving forward to the fingertips, three grooves between the
    # fingers (thin ridges that shade as grooves), the thumb lower and apart
    hand = [(11.1, .0, .32, .5), (11.5, .02, .3, .62), (12.1, .05, .27, .7), (12.7, .1, .23, .68), (13.3, .2, .19, .62), (13.75, .3, .16, .48), (13.95, .36, .12, .25)]
    hs = [{"s": r4(j * x), "u": u, "v": Y(AY - .02), "a": r4(a), "b": r4(b * SY), "n": 2.8} for x, u, a, b in hand]
    F(f"{nm} hand", {"type": "loft", "axis": "x", "sides": 14, "smooth": 2, "at": [[0, r4(F0), 0, 0]], "sections": hs[::j], "cantilever": True},
      about="the open HANDS, palms to the front: one paddle, the fingers held together, curving a little forward" if j > 0 else None)
    for f, dy in enumerate((.36, 0.0, -.36)):
        pts = [(j * 12.5, Y(AY - .02) + dy, .3), (j * 13.1, Y(AY - .02) + dy * .95, .42), (j * 13.6, Y(AY - .02) + dy * .85, .5)]
        F(f"{nm} finger groove {f + 1}", {**horn_loft(pts, .035, .03, axis="x", sides=4, smooth=1), "at": [[0, r4(F0), 0, 0]], "cantilever": True},
          about="the grooves between the fingers" if (f == 0 and j > 0) else None)
    F(f"{nm} thumb", {**horn_loft([(j * 11.55, Y(AY - .35), .18), (j * 11.95, Y(AY - .7), .34), (j * 12.35, Y(AY - .92), .42)], .2, .13, axis="x", sides=6, smooth=1),
                      "at": [[0, r4(F0), 0, 0]], "cantilever": True}, about="the thumbs, lower, held apart" if j > 0 else None)
# the mantle over the shoulders and down the back
F("mantle", {"type": "loft", "axis": "y", "sides": 22, "at": [[0, r4(F0), -.5, 0]],
             "sections": [{"s": Y(0.12), "a": 2.75, "b": 1.88, "n": 2.4}, {"s": Y(6.0), "a": 2.6, "b": 1.58, "n": 2.4}, {"s": Y(11.5), "a": 2.5, "b": 1.4, "n": 2.4},
                          {"s": Y(15.0), "a": 2.75, "b": 1.5, "n": 2.4}, {"s": Y(19.5), "a": 3.2, "b": 1.55, "n": 2.5}, {"s": Y(21.6), "a": 3.55, "b": 1.6, "n": 2.6},
                          {"s": Y(22.4), "a": 2.3, "b": 1.2, "n": 2.3}, {"s": Y(22.8), "a": .9, "b": .7}]}, about="the mantle over his shoulders, falling down the back")
MANT = [(0.12, 2.75, 1.88), (6.0, 2.6, 1.58), (11.5, 2.5, 1.4), (15.0, 2.75, 1.5), (19.5, 3.2, 1.55), (21.6, 3.55, 1.6)]
def mant(y):
    for (y0, a0, b0), (y1, a1, b1) in zip(MANT, MANT[1:]):
        if y0 <= y <= y1: t = (y - y0) / (y1 - y0); return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
    return MANT[-1][1:]
for k, ux in enumerate((-1.9, -.7, .5, 1.7)):
    secs = []
    for y, w in ((0.4, .4), (2.0, 1), (11.0, 1), (19.5, 1), (21.2, .5)):
        a, b = mant(y); u = ux * a / 2.75
        secs.append({"s": Y(y), "u": r4(u), "v": r4(-b * max(0.0, 1 - (abs(u) / a) ** 2.4) ** (1 / 2.4) * .98), "a": r4(.2 * w), "b": r4(.24 * w)})
    F(f"mantle fold {k + 1}", {"type": "loft", "axis": "y", "sides": 6, "at": [[0, r4(F0), -.5, 0]], "sections": secs},
      about="the mantle's folds down the back, to the hem" if k == 0 else None)
# the sacred heart on the chest, a little to his left (+x), in relief
HY = Y(18.7)
F("heart", {"type": "loft", "axis": "y", "sides": 10, "at": [[.55, r4(F0), 2.0, 0]],
            "sections": [{"s": r4(HY - .62), "a": .06, "b": .1}, {"s": r4(HY - .3), "a": .32, "b": .2}, {"s": r4(HY + .15), "a": .5, "b": .25, "n": 2.2},
                         {"s": r4(HY + .42), "a": .44, "b": .2, "n": 2.6}, {"s": r4(HY + .52), "a": .3, "b": .1}]},
  about="the SACRED HEART on the chest, in relief")
# the head, bowed toward the city: every feature turned about the neck's root (a shear forward with height)
BOW = math.tan(math.radians(14.0)); NECK = 22.9
def bv(y, v): return r4(v + max(0.0, y - NECK) * BOW * SY)
F("neck", {"type": "loft", "axis": "y", "sides": 12, "at": [[0, r4(F0), 0, 0]],
           "sections": [{"s": Y(y), "v": bv(y, v), "a": a, "b": b} for y, v, a, b in ((22.2, .2, .85, .8), (23.0, .38, .7, .7), (23.6, .5, .66, .68))]})
HEAD = [(23.25, .78, .42, .45), (23.6, .66, .72, .82), (24.15, .62, .88, 1.02), (24.7, .6, .95, 1.12), (25.25, .56, 1.0, 1.18),
        (25.75, .5, .98, 1.16), (26.15, .42, .85, 1.02), (26.45, .36, .6, .76), (26.6, .32, .25, .3)]
F("head", {"type": "loft", "axis": "y", "sides": 20, "smooth": 2, "at": [[0, r4(F0), 0, 0]],
           "sections": [{"s": Y(y), "v": bv(y, v), "a": a, "b": b, "n": 2.15} for y, v, a, b in HEAD]},
  about="the HEAD, bowed toward the city (Leonida's face), long and spare")
F("hair", {"type": "loft", "axis": "y", "sides": 20, "smooth": 2, "at": [[0, r4(F0), 0, 0]],
           "sections": [{"s": Y(y), "v": bv(y, v), "a": a, "b": b, **({"n": n} if n else {})} for y, v, a, b, n in
                        ((21.9, -.45, 1.5, .8, 2.2), (22.8, -.2, 1.42, .95, None), (23.8, .02, 1.3, 1.05, None), (24.7, .18, 1.2, 1.12, None),
                         (25.4, .3, 1.16, 1.18, None), (25.95, .34, 1.08, 1.12, None), (26.4, .33, .86, .9, None), (26.72, .32, .4, .45, None))]},
  about="the hair parted in the middle and falling to the shoulders behind the face")
F("hair fall", {"type": "loft", "axis": "y", "sides": 16, "smooth": 2, "at": [[0, r4(F0), 0, 0]],
                "sections": [{"s": Y(y), "v": bv(y, v), "a": a, "b": b, "n": 2.8} for y, v, a, b in
                             ((22.45, -.75, 1.68, .62), (23.05, -.6, 1.58, .7), (23.9, -.35, 1.38, .78), (25.1, -.02, 1.16, .82), (26.2, .15, .85, .66))]},
  about="the long hair parted in the middle, falling behind the ears to the nape and the shoulder tops, broad at its foot")
for k, (u, v, y1) in enumerate(((-1.15, -.1, 21.8), (-1.0, -.55, 21.6), (-.5, -.85, 21.5), (.0, -.95, 21.5), (.5, -.85, 21.5), (1.0, -.55, 21.6), (1.15, -.1, 21.8))):
    F(f"lock {k + 1}", {"type": "loft", "axis": "y", "sides": 6, "at": [[0, r4(F0), 0, 0]],
                        "sections": [{"s": Y(y1), "u": r4(u * 1.08), "v": bv(y1, v * 1.05 - .25), "a": .12, "b": .12},
                                     {"s": Y(23.0), "u": r4(u * 1.04), "v": bv(23.0, v * 1.05), "a": .2, "b": .2},
                                     {"s": Y(24.6), "u": r4(u * .98), "v": bv(24.6, v + .2 + .05), "a": .2, "b": .2},
                                     {"s": Y(26.0), "u": r4(u * .82), "v": bv(26.0, v * .9 + .34), "a": .12, "b": .12}]},
      about="the hair's long locks, down the back and the sides" if k == 0 else None)
F("beard", {"type": "loft", "axis": "y", "sides": 12, "smooth": 1, "at": [[0, r4(F0), 0, 0]],
            "sections": [{"s": Y(y), "v": bv(y, v), "a": a, "b": b} for y, v, a, b in
                         ((22.7, .95, .4, .3), (23.05, 1.12, .72, .5), (23.5, 1.18, .84, .6), (23.9, 1.1, .9, .62), (24.25, .92, .92, .62), (24.5, .7, .9, .55))]},
  about="the short beard, forked a little at the chin")
def feat(name, rx, ry, rz, x, y, v, about=None, sides=6):
    F(name, {**blob_loft(rx, ry, rz, sides=sides), "at": [[r4(x), r4(F0 + Y(y)), bv(y, v), 0]]}, about=about)
feat("moustache", .42, .1, .14, 0, 24.2, 1.66)
feat("brow", .72, .14, .16, 0, 25.05, 1.6, "the brow over the deep-set eyes")
for s in (-1, 1):
    feat(f"eyelid {'lr'[s > 0]}", .2, .07, .08, s * .32, 24.86, 1.55)
    feat(f"cheek {'lr'[s > 0]}", .22, .2, .1, s * .44, 24.45, 1.5)
F("nose", {"type": "loft", "axis": "y", "sides": 6, "smooth": 1, "at": [[0, r4(F0), 0, 0]],
           "sections": [{"s": Y(y), "v": bv(y, v), "a": a, "b": b} for y, v, a, b in ((24.3, 1.72, .2, .12), (24.45, 1.8, .19, .16), (24.75, 1.8, .13, .15), (25.0, 1.74, .1, .1))]})

# ---------------------------------------------------------------- THE FOREST on the ridge's gentler slopes
import random
RND = random.Random(11); trees = []
for _ in range(900):
    x, zz = RND.uniform(-125, 125), RND.uniform(-135, 115)
    g = GND.y(x, zz)
    if g < 4 or g > PK - 6 or GND.rock(x, zz, pad=3.0) or near_cut(x, zz) or poly_d((x, zz), U) < 8: continue
    if any(math.hypot(x - a, zz - b) < 9 for a, _, b, _ in trees): continue
    trees.append((x, g, zz, RND.uniform(.8, 1.25)))
    if len(trees) >= 46: break
A("forest", {"type": "loft", "axis": "y", "sides": 6, "at": [[r4(x), r4(g - 1.0), r4(zz), r4(k * 2.39996 % 6.283)] for k, (x, g, zz, s) in enumerate(trees)],
             "sections": [{"s": 0, "a": 1.2, "b": 1.2}, {"s": 3.5, "a": 4.6, "b": 4.2, "n": 2.2}, {"s": 7.0, "a": 3.8, "b": 3.4, "n": 2.2}, {"s": 9.0, "a": .5, "b": .5}]},
  about="the Tijuca forest's crowns on the gentler slopes, round the rock")

D.first([n for n in list(D.build) if n.startswith("corcovado")])
TOP = F0 + Y(26.72)
ABOUT = ("CHRIST THE REDEEMER, Corcovado, Rio de Janeiro (Landowski, da Silva Costa, Leonida; 1922-31): on the granite needle of "
         "Corcovado (710 m), sheer to the east and south over the city, the summit PLATFORM ringed with white railings; behind it, "
         "down the wooded ridge, the second-floor terrace with the snack bar, the arrival level and the panoramic LIFT's tower with its bridge, "
         "joined by the iron-railed STAIRS and the covered ESCALATORS (2003); the stepped Art Deco PEDESTAL (8 m), hollow, the CHAPEL "
         "of Nossa Senhora Aparecida inside with its door in the back; the figure, 30 m, of concrete clad in pale soapstone triangles, "
         "facing east -- the robe in long straight folds, the cord, the mantle, the arms spread level 28 m wide with the sleeves hanging "
         "in drapes, the open hands, the sacred heart, the head bowed toward the city. Plan from OpenStreetMap ((c) OpenStreetMap "
         "contributors, ODbL 1.0). (code/tools/archgen/christ_redeemer.py)")
FACTS = {"figure": {"parts": ["hair", "robe"], "height": 30.0, "src": "Wikipedia: 30 m without the pedestal"},
         "arm span": {"parts": ["right hand", "left hand"], "width": 28.0, "src": "Wikipedia: 28 m"},
         "pedestal": {"parts": ["pedestal", "pedestal block", "pedestal crown 2"], "height": 8.0, "src": "Wikipedia: 8 m"},
         "facing": {"value": "east (+z)", "src": "Wikipedia: faces east"}}
D.write(f"assets/architecture/{NAME}.json", name="Christ the Redeemer", about=ABOUT, params={"detail": 4}, era="1931-today", region="Brazil",
        facts=FACTS, signature=["robe", "right arm", "left arm", "head", "heart", "fold 4 front", "pedestal", "platform", "corcovado rock",
                                "upper escalator", "lift tower"])
TERR = ["platform", "second floor", "arrival terrace", "lift forecourt"]
rules = [
    {"parts": ["corcovado rock", "corcovado near rock"], "pattern": "stone/rock face", "palette": "andes-rock", "scale": 6.0, "moss": False,
     "_about": "Corcovado's grey granite, streaked"},
    {"parts": ["corcovado", "corcovado near"], "pattern": "materials/grass", "palette": "cloud-forest", "scale": 8.0, "_about": "the Tijuca forest's floor and scrub"},
    {"parts": ["forest"], "pattern": "materials/grass", "palette": "cloud-forest", "scale": 2.0, "_about": "the forest's crowns"},
    {"parts": FIG, "pattern": "materials/soapstone triangles", "palette": "redeemer-soapstone", "moss": False,
     "_about": "the figure's mosaic of small soapstone triangles, pale grey-green, weathered in patches"},
    {"parts": ["aparecida mantle"], "color": "#1c2f6e", "accent": "#2a3f8a", "pat": "plaster"},
    {"parts": ["aparecida face"], "color": "#3e2418", "accent": "#2e1a12", "pat": "plaster"},
    {"parts": ["aparecida crown"], "pattern": "materials/metal", "palette": "gold"},
    {"parts": ["altar niche"], "color": "#27407e", "accent": "#1f346a", "pat": "plaster"},
    {"parts": ["altar", "altar niche"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite"},
    {"parts": ["pews"], "pattern": "timber/boards", "palette": "kapell-wood"},
    {"parts": ["pedestal"], "side": "in", "pattern": "stone/plaster", "palette": "redeemer-soapstone", "_about": "the chapel's walls inside"},
    {"parts": TERR + [n for n in D.build if n.endswith("landing")] + ["lift bridge", "pedestal plinth"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite",
     "_about": "the terraces' granite paving"},
    {"parts": TERR + [n for n in D.build if n.endswith("landing")], "pattern": "stone/ashlar", "palette": "granite", "_about": "their retaining walls"},
    {"parts": RAILS + ESC + ["lift bridge piers"], "pattern": "materials/paint", "palette": "iron-white", "_about": "the white railings, the escalators' frames"},
    {"parts": ["lift tower", "lift tower top", "lift tower roof", "lift bridge", "snack bar", "snack bar roof"], "pattern": "stone/plaster", "palette": "granite",
     "_about": "the lift tower's and the snack bar's concrete"},
    {"pattern": "stone/ashlar fine", "palette": "redeemer-soapstone", "moss": False, "_about": "the pedestal's soapstone facing"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Christ the Redeemer", "building": f"architecture/{NAME}",
           "_about": "Christ the Redeemer (code/tools/archgen/christ_redeemer.py): the figure in its mosaic of pale soapstone triangles, the pedestal faced in soapstone, the terraces' granite paving and white rails, Corcovado's granite and forest.",
           "stone": {"color": "#d6d4c8", "accent": "#c4c2b4", "pat": "ashlar"}, "rules": rules})
print(NAME, "top %.1f" % TOP, "parts", len(D.parts), "trees", len(trees), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
