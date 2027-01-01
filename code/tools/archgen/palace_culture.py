# THE PALACE OF CULTURE AND SCIENCE, Warsaw (Lev Rudnev, 1952-55): "the gift of the Soviet people", the tallest building
# in Poland -- a Stalinist "wedding cake" on the model of Moscow's Seven Sisters: the broad lower wings round their
# courts (the Congress Hall's half-round to the west, the theatres, the museums, the Youth Palace with its swimming
# pool in the corner pavilions), and out of them the tower, stepping in stage by stage, every stage's head crowned with
# the CRENELLATED ATTICS of the Polish Renaissance (Krakow's Cloth Hall, Kazimierz Dolny) and pinnacles on its corners;
# the 30th-floor terrace round the turret, the clock faces of 2000 on the stage above it, the ribbed crown and the
# spire's needle over all. Buff ceramic-faced, the faces ruled by pilaster strips between the window bays.
#
# NUMBERS (pl/en.wikipedia "Palac Kultury i Nauki", pkin.pl): 237 m to the needle's tip, the roof at 187.7 m, 42
# storeys; the TERRACE on the 30th floor at 114 m, "surrounding the top tower", 19 s by lift; the four CLOCK dials (6.3 m)
# on the 40th floor, added for the millennium; the main entrance on the east, toward ul. Marszalkowska and the Parade
# Square (Plac Defilad), Mickiewicz and Copernicus seated either side of it; the Congress Hall entered from ul. Emilii
# Plater (west).
# PLAN AND HEIGHTS from OpenStreetMap's building:parts (relation 1319250 and its parts; (c) OpenStreetMap
# contributors, ODbL 1.0): the lower building 18 m round two courts, its corner pavilions and the halls over it to 22.5
# and 30 m, the tower's foot (with its four corner blocks) 18-67 m, the shaft 67 m up, the stage above 17 m square, the
# crown 12.6 m square tapering to ~205 m, the needle 200.5-237 m. The frame is turned 19.9 degrees so the building's
# axes are the asset's: +x is east-north-east (the Marszalkowska front), +z south-south-east.
# ESTIMATED: OSM runs the shaft on to 139 m in one; the terrace's height (114 m) splits it, and the turret between the
# terrace and the 17 m stage (here 24 m square, its corners notched) is drawn from photographs; the clock stage's
# height; the portico's columns; the passages into the two courts (one from the west into each).
# INSIDE (where the game walks): the ENTRANCE HALL behind the east portico, from which the LIFT (elevators.js, as the
# Burj Khalifa's) rises in a well through the solid stages to the TERRACE HALL on the 30th floor, doors out onto the
# terrace on every side; the two courts through their passages; the forecourt and Plac Defilad.
#     python3 code/tools/archgen/palace_culture.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add
from geom import area2
from curtain import simplify
from tower import notched_rect
from osmplan import Site, ATTRIBUTION
from stalinist import ccw, notch, keyhole, attic, setback, pilasters, flush, corner_points, pinnacle_ring, openwork_helm

D = Doc(); add = D.add
NAME = "palace-of-culture"
G = .3
GR = {}                                                 # the instanced merlons, caps, pilasters (stalinist.flush)
S = Site("palace-of-culture", origin=(52.23176, 21.00619), yaw=19.9)   # origin: the tower's axis
F = {f.id: f for f in S.find()}
def ring(fid, k=0, tol=.25): return ccw(simplify([list(p) for p in F[fid].rings[k]], tol, closed=True))
def dedupe(P):
    out = []
    for p in P:
        if not out or math.dist(p, out[-1]) > .05: out.append(p)
    if math.dist(out[0], out[-1]) < .05: out.pop()
    # (collinear points dropped)
    k = 0
    while k < len(out) and len(out) > 3:
        a, b, c = out[k - 1], out[k], out[(k + 1) % len(out)]
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) < 1e-3: out.pop(k)
        else: k += 1
    return out

# ---- the ground: the Parade Square and the forecourt -------------------------------------------------------------------
X0, X1, Z0, Z1 = -150.0, 250.0, -150.0, 150.0
add("parade square", {"type": "box", "width": X1 - X0, "length": Z1 - Z0, "height": G, "walked": True, "at": [[r4((X0 + X1) / 2), 0, r4((Z0 + Z1) / 2), 0]]},
    about="the ground round the palace: the Parade Square (Plac Defilad) east of it toward ul. Marszalkowska, the forecourts "
          "and the courts")

# ---- the lower building: OSM's outline at 18 m, its two courts opened by passages, the porch and the hall cut out -----
OUTER = ring(20623070, 0)
PORCH_X = 46.5                                          # the porch's back: the face behind the columns (OSM: the block 89354145's east face)
OUTER = dedupe([[min(x, PORCH_X), z] if (x > PORCH_X and -23 < z < 20.5) else [x, z] for x, z in OUTER])
COURTS = [ring(20623070, k) for k in (1, 2)]            # the two courts (inner rings), west of the tower
COURTS.sort(key=lambda P: sum(p[1] for p in P))         # north, south
HALL = (6.0, -9.0, PORCH_X, 9.0)                        # the entrance hall: x0, z0, x1, z1
HALL_H = 9.0
BASE_H = 18.0
PASS_W, PASS_H = 4.5, 5.0
def west_edge_x(P, z, below=None):                      # the outline's crossing of the line z: the westmost, or the nearest west of x = below
    xs = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        if (a[1] - z) * (b[1] - z) < 0 and abs(b[0] - a[0]) < .5: xs.append((a[0] + b[0]) / 2)
    return min(xs) if below is None else max(x for x in xs if x < below)
BASE = notch(OUTER, (PORCH_X, HALL[1]), (PORCH_X, HALL[3]), [(HALL[0], HALL[1]), (HALL[0], HALL[3])])
PASSES = []
for C in COURTS:
    zc = (min(p[1] for p in C) + max(p[1] for p in C)) / 2
    xin = west_edge_x(C, zc); xout = west_edge_x(OUTER, zc, xin - 1)
    BASE = keyhole(BASE, C, (xout, zc), (xin, zc), PASS_W)
    PASSES.append((xout, xin, zc))
BASE = dedupe(BASE)
add("lower building", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in ccw(BASE)]}, "height": BASE_H, "flatRoof": True, "at": [[0, G, 0, 0]]},
    about="the lower building, 18 m (OSM): the wings round the two courts, the Congress Hall's half-round to the west, the "
          "corner pavilions of the theatres, the museums and the Youth Palace; the courts entered by passages from the west, "
          "the entrance hall cut in from the east")
pilasters(OUTER, G, BASE_H, GR, every=4.2, w=.8, d=.45, label="lower pilasters", about="pilaster strips between the window bays of the lower wings")
attic(add, "lower attic", OUTER, G + BASE_H, GR, h=1.8, t=.6, step=4.2, mw=1.0, mh=1.3, cap=.8,
      about="the lower wings' attic: a blind parapet and its crest of pointed merlons all round (the Polish Renaissance attic)")
for k, C in enumerate(COURTS):
    attic(add, f"court {k + 1} attic", C[::-1], G + BASE_H, GR, h=1.8, t=.6, step=3.6, mw=1.0, mh=1.3, cap=.8, inset=-.6,
          about="the attic round the courts" if k == 0 else None)
for k, (xo, xi, zc) in enumerate(PASSES):
    add(f"court {k + 1} passage head", {"type": "box", "width": r4(xi - xo), "length": PASS_W + .01, "height": r4(BASE_H - PASS_H), "flatRoof": True,
                                        "at": [[r4((xo + xi) / 2), r4(G + PASS_H), r4(zc), 0]]},
        about="the wing over the passage into the court (5 m clear)" if k == 0 else None)

# ---- the entrance hall, the porch, the statues --------------------------------------------------------------------------
HX0, HZ0, HX1, HZ1 = HALL; T_H = .5
HF = 1.2                                                # the hall's floor and the portico's podium over the square: four risers of 0.3
add("entrance hall floor", {"type": "box", "width": r4(HX1 - HX0), "length": r4(HZ1 - HZ0), "height": HF, "walked": True, "railing": False,
                            "at": [[r4((HX0 + HX1) / 2), G, r4((HZ0 + HZ1) / 2), 0]]},
    about="the hall's floor, up four steps from the square as the portico is")
HP = [[HX0 + T_H / 2, HZ0 + T_H / 2], [HX1 - T_H / 2, HZ0 + T_H / 2], [HX1 - T_H / 2, HZ1 - T_H / 2], [HX0 + T_H / 2, HZ1 - T_H / 2]]
HPe = ccw(HP)[::-1]
east = [i for i in range(4) if abs(HPe[i][0] - (HX1 - T_H / 2)) < .01 and abs(HPe[(i + 1) % 4][0] - (HX1 - T_H / 2)) < .01][0]
DOOR = lambda at, w=2.6, h=4.2: {"at": at, "width": w, "sill": 0, "springing": h, "head": {"profile": "flat"}, "glass": False}
add("entrance hall", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in HPe]}, "thickness": T_H, "height": HALL_H, "interior": True,
                      "openings": [], "faces": {str(east): [DOOR(-5.0), DOOR(0.0), DOOR(5.0)]}, "at": [[0, r4(G + HF), 0, 0]]},
    about="the main entrance hall behind the east portico (from ul. Marszalkowska): three doors in, the lift to the terrace at its "
          "far end")
LIFT = (9.0, 0.0); SHAFT_R, SHAFT_T = 1.72, .14
WELL = {"radius": SHAFT_R, "sides": 12, "at": list(LIFT)}
add("entrance hall roof", {"type": "prism", "plan": {"points": [[HX0, HZ0], [HX1, HZ0], [HX1, HZ1], [HX0, HZ1]], "well": WELL}, "height": r4(BASE_H - HALL_H - HF),
                           "railing": False, "flatRoof": True, "at": [[0, r4(G + HF + HALL_H), 0, 0]]},
    about="the storeys over the hall, up to the lower building's roof")
add("hall pillars", {"type": "box", "width": 1.4, "length": 1.4, "height": HALL_H, "at": [[r4(x), r4(G + HF), z, 0] for x in (17.0, 25.0, 33.0, 41.0) for z in (-4.5, 4.5)]},
    about="the hall's two rows of square pillars")
# the porch: columns before the hall's face, under an entablature and its attic
PZ0, PZ1 = -22.0, 19.6; PX1 = 52.0; COL_H = 12.5
cols = [r4(PZ0 + 2.0 + (PZ1 - PZ0 - 4.0) * k / 9) for k in range(10)]
add("portico podium", {"type": "box", "width": r4(PX1 + .6 - PORCH_X), "length": r4(PZ1 - PZ0), "height": HF, "walked": True, "railing": False,
                       "at": [[r4((PX1 + .6 + PORCH_X) / 2), G, r4((PZ0 + PZ1) / 2), 0]]},
    about="the portico's podium, level with the hall's floor")
add("portico columns", {"type": "column", "radius": .7, "height": r4(COL_H - HF - 1.1), "sides": 12, "at": [[r4(PX1 - 1.0), r4(G + HF + .55), z, 0] for z in cols]},
    about="the east portico's columns before the main entrance")
add("portico column bases", {"type": "column", "radius": .95, "height": .55, "sides": 12, "at": [[r4(PX1 - 1.0), r4(G + HF), z, 0] for z in cols]},
    about="the columns' bases")
add("portico column capitals", {"type": "column", "radius": .7, "height": .55, "sides": 12, "taper": 1.4, "at": [[r4(PX1 - 1.0), r4(G + COL_H - .55), z, 0] for z in cols]},
    about="the columns' capitals, flaring to the entablature")
add("portico entablature", {"type": "box", "width": r4(PX1 - PORCH_X + .3), "length": r4(PZ1 - PZ0), "height": 2.6, "flatRoof": True,
                            "at": [[r4((PX1 + PORCH_X - .3) / 2), r4(G + COL_H), r4((PZ0 + PZ1) / 2), 0]]},
    about="the portico's entablature, carried on the columns and the wall behind")
attic(add, "portico attic", [[PORCH_X, PZ0], [PX1, PZ0], [PX1, PZ1], [PORCH_X, PZ1]], G + COL_H + 2.6, GR, h=1.6, t=.5, step=2.6, mw=1.0, mh=1.3, cap=.8)
for k in range(3):                                      # three steps down to the square (the podium's edge the fourth riser)
    add(f"portico step {k + 1}", {"type": "box", "width": .65, "length": r4(PZ1 - PZ0), "height": r4(HF - .3 * (k + 1)), "walked": True, "railing": False,
                                  "at": [[r4(PX1 + .6 + .65 * k + .325), G, r4((PZ0 + PZ1) / 2), 0]]},
        about="the steps up to the portico, its whole width: four risers of 0.3 m" if k == 0 else None)
for nm, z, pose in (("Mickiewicz", -27.0, "seated reading"), ("Copernicus", 25.0, "seated")):
    add(f"statue of {nm}", {"type": "component", "use": "components/pedestal",
                            "params": {"W": 2.6, "L": 3.4, "H": 2.8, "kind": "man", "style": "gothic", "stone": "limestone", "pose": pose, "scale": 3.4, "seed": 3 if nm == "Copernicus" else 7},
                            "at": [[60.0, G, z, r4(math.pi / 2)]]},
        about={"Mickiewicz": "Adam Mickiewicz, seated, by Stanislaw Horno-Poplawski, north of the main entrance",
               "Copernicus": "Nicolaus Copernicus, seated, by Ludwika Nitschowa, south of the main entrance"}[nm])

# ---- the halls over the lower building (OSM building:parts) ------------------------------------------------------------
HALLS = [(89354149, "Congress Hall", 22.5), (1424432260, "west roof hall", 22.5), (89354142, "north-west pavilion", 22.5), (89354141, "south-west pavilion", 22.5),
         (89354144, "north-east pavilion", 22.5), (89354146, "south-east pavilion", 22.5), (89354145, "entrance block", 22.5),
         (89354143, "north hall", 30.0), (89354148, "south hall", 30.0)]
HALL_NAMES = []
for fid, nm, top in HALLS:
    P = ring(fid, tol=.3)
    pin = {"w": 1.1, "h": 3.2, "s": 4.6, "frac": .95, "inset": .7} if "pavilion" in nm or top > 25 else None
    HALL_NAMES += setback(add, nm, P, G + BASE_H, G + top, GR, attic_kw={"h": 1.6, "t": .55, "step": 3.4, "mw": 1.0, "mh": 1.3, "cap": .8}, pinnacles=pin,
                          pil={"every": 4.6, "w": .7, "d": .4}, about={"Congress Hall": "the Congress Hall's upper storeys (OSM: to 22.5 m), its half-round to the west, entered from ul. Emilii Plater",
                                                                         "north hall": "the halls north and south of the tower to 30 m (OSM): the theatres' and the museum's upper storeys"}.get(nm))

# ---- the tower ----------------------------------------------------------------------------------------------------------
Y_T0, Y_T1, Y_TER = 18.0, 67.0, 114.0                   # the tower's foot, the shaft's foot, the terrace (30th floor)
TER_H = 4.5                                             # the terrace hall's height
Y_T3, Y_CR, Y_TIP = 139.0, 165.0, 237.0
T0 = ring(89352693, tol=.3)
T1 = ring(89352683, tol=.3)
T2 = notched_rect(12.0, 12.0, 2.2)
T3 = ring(89352680, tol=.3)
TOWER = []
TOWER += setback(add, "tower foot", T0, G + Y_T0, G + Y_T1, GR, attic_kw={"h": 2.4, "t": .7, "step": 2.8, "mw": 1.1, "mh": 1.6, "cap": 1.0},
                 pinnacles={"w": 1.8, "h": 6.0, "s": 9.0, "frac": .9, "inset": 1.0}, pil={"every": 3.0, "w": .8, "d": .5}, well=WELL,
                 about="the tower's foot (OSM: 18-67 m, floors 4-15): the core with its four corner blocks, each crowned with its attic and pinnacles")
TOWER += setback(add, "tower shaft", T1, G + Y_T1, G + Y_TER, GR, attic_kw={"h": 1.25, "t": .6, "step": 2.6, "mw": 1.0, "mh": 1.4, "cap": .9},
                 pinnacles={"w": 2.4, "h": 9.0, "s": 13.0, "frac": .93, "inset": 1.3}, pil={"every": 3.0, "w": .8, "d": .5}, well=WELL, walked=True,
                 about="the shaft (67-114 m, floors 15-30), its head the 30th-floor TERRACE all round the turret, walked, behind its attic "
                       "(a parapet 1.25 m and its merlons); the great pinnacles on its corners")
# the terrace hall and the turret
TP = ccw(notched_rect(11.75, 11.75, 0.0))[::-1]
add("terrace hall", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in TP]}, "thickness": .5, "height": TER_H, "interior": True,
                     "openings": [DOOR(-4.0, 2.2, 3.0), DOOR(4.0, 2.2, 3.0)], "at": [[0, r4(G + Y_TER), 0, 0]]},
    about="the terrace hall on the 30th floor (114 m), where the lift arrives: two doors out onto the terrace on every side")
TOWER += setback(add, "turret", T2, G + Y_TER + TER_H, G + Y_T3, GR, attic_kw={"h": 2.0, "t": .6, "step": 2.4, "mw": .9, "mh": 1.3, "cap": .8},
                 pinnacles={"w": 1.5, "h": 4.0, "s": 6.5, "frac": .95, "inset": .9}, pil={"every": 2.6, "w": .7, "d": .45},
                 about="the turret over the terrace (to 139 m; estimated 24 m square, its corners notched), crowned with its attic and pinnacles")
TOWER += setback(add, "clock stage", T3, G + Y_T3, G + Y_CR, GR, attic_kw={"h": 1.8, "t": .5, "step": 2.2, "mw": .8, "mh": 1.2, "cap": .7},
                 pinnacles={"w": 1.1, "h": 4.0, "s": 6.0, "frac": .95, "inset": .7}, pil={"every": 2.4, "w": .6, "d": .4, "skip_concave": 5.0},
                 about="the clock stage (OSM: 17 m square, from 139 m), the four dials on its faces")
# the clocks: 6.3 m dials on the 40th floor (~153 m), one a face
YC = G + 154.5
cx = sum(p[0] for p in T3) / 4; cz = sum(p[1] for p in T3) / 4; HW = max(abs(p[0] - cx) for p in T3)
add("clocks", {"type": "component", "use": "components/clock-dial", "params": {"R": 3.15, "t": .3, "hour": 10, "minute": 9},
               "at": [[r4(cx + HW * math.sin(a)), r4(YC), r4(cz + HW * math.cos(a)), r4(a)] for a in (0, math.pi / 2, math.pi, -math.pi / 2)]},
    about="the Millennium Clock's four dials (6.3 m), added in 2000 on the 40th floor")
# the top: two narrower tiers over the clock stage, each with its attic and a ring of pinnacles bristling round it (the
# roof at 187.7 m), then the openwork helm of four corner ribs to the needle's foot, the needle to 237 m
Y_TA, Y_ROOF, Y_HELM = 176.5, 187.7, 209.0           # (the helm's head: OSM's part 240119158 to 210 m)
CA, CB = 6.3, 4.4                                       # the tiers' half-widths: OSM's 12.6 m part, then narrower
TOWER += setback(add, "crown tier", notched_rect(CA, CA, 1.0, cx, cz), G + Y_CR, G + Y_TA, GR, attic_kw={"h": 1.4, "t": .45, "step": 1.9, "mw": .7, "mh": 1.1, "cap": .7},
                 pil={"every": 1.8, "w": .5, "d": .35, "skip_concave": .8},
                 about="the first crown tier over the clock stage (OSM's 12.6 m square from ~165 m), its corners notched, ribbed with strips")
pinnacle_ring(add, "crown tier", cx, cz, CA, G + Y_TA + 1.4, w=.62, h=4.5, s=7.5, stagger=.65, inset=.25, corner_inset=1.225,
              about="the ring of pinnacles round the first crown tier: tall on the corners, shorter mid-face")
TOWER += setback(add, "lantern tier", notched_rect(CB, CB, .8, cx, cz), G + Y_TA, G + Y_ROOF, GR, attic_kw={"h": 1.2, "t": .4, "step": 1.7, "mw": .6, "mh": 1.0, "cap": .6},
                 pil={"every": 1.6, "w": .45, "d": .3, "skip_concave": .7},
                 about="the second crown tier, narrower, its head the roof at 187.7 m")
pinnacle_ring(add, "lantern tier", cx, cz, CB, G + Y_ROOF + 1.2, w=.52, h=3.8, s=6.5, stagger=.6, inset=.2, corner_inset=1.0,
              about="the ring of pinnacles round the second tier, bristling round the roof")
HELM = openwork_helm(add, "helm", cx, cz, G + Y_ROOF, G + Y_HELM, 3.4, .7, solid=.14, rib=.6, bands=(.45, .72), core=.55,
                     about="the helm over the roof: a steep square spire framed by four corner ribs, open between them above its closed foot")
add("spire", {"type": "column", "radius": .8, "height": r4(Y_TIP - Y_HELM - 1.2), "sides": 8, "taper": .1, "at": [[r4(cx), r4(G + Y_HELM + 1.2), r4(cz), 0]]},
    about="the needle out of the helm to 237 m (its top the antenna mast)")
add("spire tip ring", {"type": "column", "radius": .42, "height": .8, "sides": 8, "at": [[r4(cx), r4(G + Y_TIP - 5.0), r4(cz), 0]]},
    about="the gilded ring near the needle's tip")
add("spire rings", {"type": "column", "radius": .8, "height": .5, "sides": 8,
                    "at": [[r4(cx), r4(G + y), r4(cz), 0] for y in (Y_HELM + 8, Y_HELM + 16)]},
    about="rings round the needle")

# ---- the lift: the hall to the terrace ----------------------------------------------------------------------------------
YL, Y1 = G + HF, G + Y_TER
door = lambda sill, spr: {"5": [{"at": 0, "width": .8, "sill": sill, "springing": spr, "head": {"profile": "flat"}, "glass": False}]}
for nm, ya, yb, f in (("shaft", YL, YL + HALL_H, door(0, 2.15)), ("shaft 2", YL + HALL_H, Y1, {}), ("shaft 3", Y1, Y1 + TER_H, door(0, 2.15))):
    add(nm, {"type": "enclosure", "plan": {"sides": 12, "radius": SHAFT_R}, "thickness": SHAFT_T, "height": r4(yb - ya), "openings": [],
             "faces": f, "at": [[LIFT[0], r4(ya), LIFT[1], 0]]},
        about="the lift's shaft, in a well through the solid storeys: from the entrance hall to the terrace hall" if nm == "shaft" else None)
add("elevator", {"type": "marker", "role": "elevator", "at": [[LIFT[0], YL, LIFT[1], math.pi / 2]],
                 "data": {"ys": [r4(YL), r4(Y1)], "door": r4(SHAFT_R * math.cos(math.pi / 12)), "wall": SHAFT_T, "shaft": [-1.2, 1.2, -.8, .8], "speed": 6}},
    about="the lift (elevators.js): the entrance hall to the 30th-floor terrace, 114 m (the real one takes 19 s)")

INST = flush(add, GR)
D.build.sort(key=lambda n: min(p[1] for p in D.parts[n]["at"]))
D.first(["parade square"])
for n in INST + [n for n in D.parts if n.endswith("pinnacles")] + ["clocks"]: D.build.remove(n); D.build.append(n)   # (they stand on the attics and walls: last)
TOP = G + Y_TIP
D.write(f"assets/architecture/{NAME}.json", "Palace of Culture and Science",
        "THE PALACE OF CULTURE AND SCIENCE, Warsaw (Lev Rudnev, 1952-55): the Stalinist 'wedding cake' -- the lower building round "
        "its two courts (the Congress Hall's half-round to the west, the corner pavilions of the theatres, museums and Youth "
        "Palace), the tower stepping in out of it, every stage crowned with Polish Renaissance attics and corner pinnacles, the "
        "30th-floor terrace at 114 m (a lift from the entrance hall), the millennium clocks above it, the ribbed crown and the "
        "needle to %.0f m; the east portico toward Plac Defilad between Mickiewicz and Copernicus; buff ceramic-faced, ruled "
        "by pilaster strips. Plan and heights from OpenStreetMap's building:parts, %s. (code/tools/archgen/palace_culture.py)" % (TOP, ATTRIBUTION),
        era="1952-1955", region="Poland")
ATTICS = [n for n in D.parts if n.endswith("attic")]
SOLIDS = ["lower building", "entrance hall roof"] + [n for n in D.parts if n.endswith("passage head")] + \
         [n for n in HALL_NAMES + TOWER if D.parts[n]["type"] == "prism"]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Palace of Culture and Science", "building": f"architecture/{NAME}",
    "_about": "The Palace of Culture and Science (code/tools/archgen/palace_culture.py): buff ceramic-faced walls in punched window rows, "
              "the attics, pinnacles and pilasters in the same sandstone tone, pale stone inside, the clocks, the needle's steel, the square's granite.",
    "stone": {"color": "#d8c9a6", "accent": "#c4b590", "pat": "ashlar"},
    "rules": [
        {"parts": [n for n in D.parts if n.endswith("pinnacles")], "pattern": "stone/ashlar", "palette": "sandstone", "moss": False, "_about": "the pinnacles: buff stone to their tips"},
        {"parts": ["clocks/dial", "clocks/ring"], "color": "#efe9da", "accent": "#ddd5c2", "pat": "plaster", "_about": "the dials: pale"},
        {"parts": ["clocks/marks", "clocks/hands", "clocks/hub"], "color": "#b8933f", "accent": "#8f6f2a", "pat": "plaster", "_about": "the hour marks and hands: gilt"},
        {"parts": HELM, "pattern": "stone/ashlar", "palette": "sandstone", "moss": False, "_about": "the crown: buff stone, no windows"},
        {"parts": ["spire tip ring"], "color": "#c9a13c", "accent": "#a8842c", "pat": "plaster", "_about": "the gilded tip ring"},
        {"parts": ["spire", "spire rings"], "color": "#e3d8b8", "accent": "#cdbf98", "pat": "plaster", "_about": "the needle: a warm pale tone, as the facade's"},
        {"parts": ["parade square", "portico podium"] + [f"portico step {k + 1}" for k in range(3)], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "_about": "the square's paving"},
        {"parts": ["entrance hall", "terrace hall"] + [n for n in D.parts if n.startswith("shaft")], "side": "in", "color": "#e6dfd0", "accent": "#d2c9b6",
         "pat": "plaster", "_about": "inside: pale stone and plaster"},
        {"parts": ["tower shaft"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "_about": "the terrace's paving"},
        {"parts": SOLIDS, "side": "out", "surface": "wall", "pattern": "materials/punched windows", "palette": "pkin-sandstone", "moss": False,
         "_about": "the buff ceramic-faced walls, their windows in rows"},
        {"surface": "floor", "pattern": "stone/pebbles", "palette": "gravel", "_about": "the roofs of the setbacks"},
        {"pattern": "stone/ashlar", "palette": "sandstone", "moss": False, "_about": "the attics, pinnacles, pilasters and columns: buff stone"}]})
print(NAME, "top %.1f parts %d" % (TOP, len(D.parts)), "base pts", len(BASE), "passes", [(r4(a), r4(b), r4(c)) for a, b, c in PASSES],
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
