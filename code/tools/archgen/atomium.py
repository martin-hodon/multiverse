# THE ATOMIUM, Brussels (André Waterkeyn, engineers André and Jean Polak, for Expo 58; reclad 2004-06): the unit cell
# of an iron crystal magnified 165 billion times -- NINE spheres 18 m across at the corners and the centre of a
# body-centred cube stood on one corner, its body diagonal upright, 102 m high, joined by TUBES 3.3 m across along the
# cube's twelve edges (29 m between the spheres) and its eight half-diagonals (23 m); escalators and stairs climb inside
# the sloping tubes (the longest escalator 35 m), a lift inside the upright one, and three BIPODS carry the three lower
# corner spheres (fr.wikipedia "Atomium"; atomium.be).
#
# THE CUBE: an edge E of 29 + 18 = 47 m between the spheres' centres would make it 99.4 m from the bottom of the base
# sphere to the top of the top one; it stands on the round entrance building 3.8 m high (OpenStreetMap's model), so the
# rest of the 102 m sets E = (102 - 18 - 3.6) / sqrt 3 = 46.4 m. ORIENTATION from OpenStreetMap (the Atomium relation
# and its building:parts, (c) OpenStreetMap contributors, ODbL 1.0): the six middle spheres make a hexagon with corners
# east and west of the axis; the three LOWER ones (on the bipods) are west, north-east and south-east. Frame: +x east,
# +z south, the origin on the axis at the plaza's foot.
#
# INSIDE (fr.wikipedia): six spheres are open -- the base sphere (the permanent exhibition), the three lower ones
# (temporary exhibitions, events, the children's sphere), the centre sphere (the bar) and the top sphere (panorama and
# restaurant); the three upper side spheres are closed. A sphere has two main floors and a lower floor for the staff.
# Here every sphere is a hollow shell (15 cm) with its floors; the tubes are hollow and carry a straight flight each
# (the escalators, drawn as stairs) from a floor of one sphere to a floor of the next -- each tube's walking line is a
# fixed height under its axis, so the floors are set where those lines meet them. The shells are opened where tubes and
# the lift shaft come through (a window round each tube, cut as latitude bands with gaps). The LIFT runs in the upright
# shaft from the ground to the top sphere's panorama floor (an `elevator` marker: elevators.js); a stair winds round the
# shaft from the entrance hall up through the base sphere, and through the centre sphere; the closed upper spheres keep
# service floors, so the top can be walked to as well (the emergency way).
#     python3 code/tools/archgen/atomium.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add
from stairs import flight_foot

D = Doc(); add = D.add
NAME = "atomium"
R, T, TR, TT = 9.0, .15, 1.65, .15            # sphere radius, shell; tube radius, tube wall
H, FOOT = 102.0, 3.6                           # the top; the base sphere's foot (on the entrance building, 3.8)
E = (H - 2 * R - FOOT) / math.sqrt(3)          # the cube's edge, centre to centre (46.4)
HD = E * math.sqrt(3) / 2                      # centre to a corner (40.2)
RH = E * math.sqrt(2 / 3)                      # the six middle corners' distance from the axis (37.9)
DY = HD / 3                                    # their height over (and under) the centre (13.4)
YB = FOOT + R; YC = YB + HD; YT = YC + HD; YL = YC - DY; YU = YC + DY
LO_AZ, UP_AZ = (30, 150, 270), (90, 210, 330)  # the lower spheres' azimuths (degrees, from +z toward +x), the upper ones'
G = .3                                         # the plaza's top
TAN_E, TAN_D = DY * 2 / RH, DY / RH            # the tubes' slopes: an edge rises 2 DY over RH, a half-diagonal DY
C_E, C_D = 1.15, 1.0                           # a tube's walking line: this far under its axis


def rad(a): return math.radians(a)
def plan(az, r=1.0): return (r * math.sin(rad(az)), r * math.cos(rad(az)))
def lat_r(y, r=R): return math.sqrt(max(0.0, r * r - y * y))


# ---- THE SPHERES: hollow shells, opened round every tube ------------------------------------------------------------
# A shell is swept round the sphere's axis: a band of latitude is one profile (its outer and inner arcs), carried round a
# 1 m circle -- whole where no tube comes through, else in arcs between the tubes' windows. A window is the circle where
# a tube 1.65 m round meets the sphere; across it the bands are thin (three each side of its middle), each with the
# widest gap the circle needs in it, so the shell's edge meets the tube.
RP = 1.0
NS = 20                                        # sweep steps round
NS_C = 14                                      # ...on the six side spheres (the cube's corners but base and top): coarser
STEP = 2 * math.pi * RP / NS
BEV, BEV_D = 1.0, .05                           # a band's bevelled end: 1 degree long, 5 cm in
WIN = math.degrees(math.asin(TR / R))           # a window's angular radius (10.6)


def gap_half(lat, lc, w=WIN):
    """a window's half width in azimuth (degrees) at latitude lat, for a circle of angular radius w round latitude lc"""
    num = math.cos(rad(w)) - math.sin(rad(lat)) * math.sin(rad(lc))
    den = math.cos(rad(lat)) * math.cos(rad(lc))
    if den < 1e-9: return 180.0
    c = num / den
    return 0.0 if c >= 1 else 180.0 if c <= -1 else math.degrees(math.acos(c))


def shell(name, windows, lo=None, hi=None, about=None, sub=2, open_band=None, ns=NS):
    """the sphere's shell as parts `name 1`, `name 2`... (bottom up): windows [(lat, az)], lo/hi the radius of a hole at the
    bottom/top pole (the lift shaft, the stair) or None; `open_band` (lat0, lat1) left out all round (a glazed band).
    Returns [(part, part def, lat0, lat1, has_gap)]."""
    l_lo = -90.0 if lo is None else -math.degrees(math.acos(lo / R))
    l_hi = 90.0 if hi is None else math.degrees(math.acos(hi / R))
    cuts = set()
    for lc, _ in windows:
        for k in range(-sub, sub + 1): cuts.add(round(lc + WIN * k / sub, 4))
    grid = [l_lo + (l_hi - l_lo) * k / 10 for k in range(11)]
    spans = [(lc - WIN, lc + WIN) for lc, _ in windows]
    if open_band: spans.append(open_band); cuts.update(round(v, 4) for v in open_band)
    pts = sorted(set([round(g, 4) for g in grid if not any(a - 3 < g < b + 3 for a, b in spans)] + list(cuts) + [round(l_lo, 4), round(l_hi, 4)]))
    pts = [p for p in pts if l_lo - 1e-6 <= p <= l_hi + 1e-6]
    # intervals, each with the windows that cut it
    ivs = []
    for a, b in zip(pts, pts[1:]):
        ws = [(lc, az) for lc, az in windows if lc - WIN - 1e-3 <= a and b <= lc + WIN + 1e-3]
        ivs.append((a, b, ws))
    # runs of uncut intervals are one band (one profile through all their latitudes)
    bands, run = [], []
    for a, b, ws in ivs:
        if open_band and open_band[0] - 1e-3 <= a and b <= open_band[1] + 1e-3:
            if run: bands.append((run, [])); run = []
            continue
        if ws:
            if run: bands.append((run, [])); run = []
            bands.append(([a, b], ws))
        else:
            run = run + ([a] if not run else []) + [b]
    if run: bands.append((run, []))
    out = []
    for i, (lats, ws) in enumerate(bands):
        # (a seam between two bands is a step where their corners round the circle do not meet -- the sweep spaces its
        #  own -- and the end of the band under it, lit, shows outside: so a band's end that faces out -- the upper end
        #  under the equator, the lower over it -- is bevelled in under its neighbour's skin, a panel joint)
        outer = [(l, R) for l in lats]
        if lats[-1] < 0 and abs(lats[-1] - l_hi) > 1e-3 and not (open_band and abs(lats[-1] - open_band[0]) < 1e-3):
            outer = outer[:-1] + [(lats[-1] - BEV, R), (lats[-1], R - BEV_D)]
        if lats[0] > 0 and abs(lats[0] - l_lo) > 1e-3 and not (open_band and abs(lats[0] - open_band[1]) < 1e-3):
            outer = [(lats[0], R - BEV_D), (lats[0] + BEV, R)] + outer[1:]
        prof = [[r4(rr * math.cos(rad(l)) - RP), r4(rr * math.sin(rad(l)))] for l, rr in outer]
        prof += [[r4((R - T) * math.cos(rad(l)) - RP), r4((R - T) * math.sin(rad(l)))] for l in reversed(lats)]
        nm = f"{name} {i + 1}"
        d = {"type": "sweep", "profile": prof, "round": True, "kind": "prism"}
        if not ws:
            d.update({"path": [[r4(RP * math.sin(2 * math.pi * k / ns)), r4(RP * math.cos(2 * math.pi * k / ns))] for k in range(ns)], "closed": True,
                      "step": r4(2 * math.pi * RP / ns)})
        else:
            a, b = lats
            gaps = sorted(((az - h) % 360, h) for lc, az in ws for h in [max(gap_half(l, lc) for l in (a, b, min(max(lc, a), b)))])
            gaps = [(s, s + 2 * h) for s, h in gaps]
            arcs = []
            for k, (s, e) in enumerate(gaps):
                s2 = gaps[(k + 1) % len(gaps)][0] + (360 if k + 1 == len(gaps) else 0)
                arcs.append((e, s2))
            paths = []
            # (the arcs' corners on the whole bands' own: every corner round the circle that is not in a gap, so the band
            #  over and the band under meet corner to corner -- no seam opening between a chord and an arc)
            g = 360 / ns
            for a0, a1 in arcs:
                azs = [a0] + [g * k for k in range(math.ceil(a0 / g), math.floor(a1 / g) + 1) if a0 + 1.5 < g * k < a1 - 1.5] + [a1]
                paths.append([[r4(RP * math.sin(rad(a))), r4(RP * math.cos(rad(a)))] for a in azs])
            d.update({"paths": paths, "step": r4(2 * math.pi * RP / ns)})
        out.append((nm, d, lats[0], lats[-1], bool(ws)))
    return out


def put_shell(pieces, places, about, order="up"):
    """add the pieces at `places` ([x, y, z, yaw]); order "up" bottom first, "out": the window bands first (a sphere
    held by its tubes), then up from them and down from them"""
    names = [p[0] for p in pieces]
    if order == "out":
        w = [i for i, p in enumerate(pieces) if p[4]]
        top = max(w)
        seq = w + [i for i in range(len(pieces)) if i > top] + [i for i in range(top, -1, -1) if i not in w]
    else:
        seq = range(len(pieces))
    for j, i in enumerate(seq):
        nm, d, *_ = pieces[i]
        add(nm, {**d, "at": places}, about=about if j == 0 else None)
    return names


def interiors(name, places, lo=None, hi=None):
    """the sphere's air as stacked round interiors (the finish's inside): thin near the poles, so every face of the
    inner skin has its point 30 cm before it inside one and every face of the outer skin its point outside all"""
    ri, ro = R - T - .3, R + .3
    ylo = -math.sqrt(ri * ri - (lo or 0) ** 2) if lo else -ri
    yhi = math.sqrt(ri * ri - (hi or 0) ** 2) if hi else ri
    cuts, y = [ylo - .02], ylo - .02
    while y < yhi + .02:
        a = abs(y) if y > 0 else 0
        # the next cut: far enough while the outer skin's points stay outside (both sides of the equator alike)
        nxt = y + 2.5
        for k in range(50):
            y0, y1 = y, min(nxt, yhi + .02)
            m0, m1 = min(abs(y0), abs(y1)) if y0 * y1 > 0 else 0, max(abs(y0), abs(y1))
            if math.sqrt(max(0, ro * ro - m1 * m1)) - math.sqrt(max(0, ri * ri - m0 * m0)) > .25: break
            nxt = y + (nxt - y) * .7
        y = min(nxt, yhi + .02); cuts.append(y)
    k = 0
    for y0, y1 in zip(cuts, cuts[1:]):
        m0, m1 = (min(abs(y0), abs(y1)) if y0 * y1 > 0 else 0), max(abs(y0), abs(y1))
        r = math.sqrt(max(0, ri * ri - m0 * m0)) + .1
        k += 1
        add(f"{name} air {k}", {"type": "interior", "plan": {"sides": 24, "radius": r4(r)}, "height": r4(y1 - y0),
                                 "at": [[p[0], r4(p[1] + y0), p[2], p[3]] for p in places]})


def floor_poly(y_top, th, notches=(), n=24, inset=.02, foot=False):
    """a sphere's floor slab: the circle where its foot meets the middle of the shell, with notches cut from the rim in
    [(az, u0, half_width)] (a stair coming up under it). Points in the sphere's own frame, counter-clockwise from above."""
    yb = y_top - th
    rr = (lat_r(yb) + lat_r(yb, R - T)) / 2
    # (its corners in the middle of the shell where it is narrower, at the slab's top or foot -- or at its foot, `foot`,
    #  where the band there is whole and its corners stand out; less `inset`: where a band's opened arcs cut their
    #  corners in, so no corner of the slab shows through)
    rv = rr = min((lat_r(y) + lat_r(y, R - T)) / 2 for y in ((yb,) if foot else (yb, y_top))) - inset
    items = []                                  # (angle, [points]) the outline's pieces
    cut = []
    for az, u0, hw in notches:
        b = math.degrees(math.asin(min(1.0, hw / rr)))
        cut.append((az, b))
        dx, dz = plan(az); tx, tz = math.cos(rad(az)), -math.sin(rad(az))
        a0, a1 = az - b, az + b
        items.append((a0, [[rr * math.sin(rad(a0)), rr * math.cos(rad(a0))], [u0 * dx - hw * tx, u0 * dz - hw * tz],
                           [u0 * dx + hw * tx, u0 * dz + hw * tz], [rr * math.sin(rad(a1)), rr * math.cos(rad(a1))]]))
    for k in range(n):
        a = 360 * k / n
        if any(abs((a - az + 180) % 360 - 180) <= b + .5 for az, b in cut): continue
        items.append((a, [[rv * math.sin(rad(a)), rv * math.cos(rad(a))]]))
    norm = lambda a: a % 360
    items.sort(key=lambda it: norm(it[0]))
    pts = [[r4(x), r4(z)] for _, ps in items for x, z in ps]
    return pts


SLAB_NS = {"base": 16, "centre": 16, "lower": NS_C, "upper": NS_C, "emergency": NS_C, "top": NS}


def slab(name, y_top, places, th=.25, notches=(), well=None, about=None, inset=.02, foot=False, **extra):
    d = {"type": "prism", "plan": {"points": floor_poly(y_top, th, notches, n=SLAB_NS[name.split()[0]], inset=inset, foot=foot)}, "height": th, "at": [[p[0], r4(p[1] + y_top - th), p[2], p[3]] for p in places],
         "cantilever": True, **extra}   # (hung all round its rim from the sphere's frame: it needs nothing under its middle)
    if well: d["plan"]["well"] = well; d["railing"] = False
    return add(name, d, about=about)


def P(x, y, z, yaw=0.0): return [r4(x), r4(y), r4(z), r4(yaw)]
LP = [P(*(lambda q: (q[0], YL, q[1]))(plan(a, RH)), rad(a)) for a in LO_AZ]      # the lower spheres (their +z looks out)
UP = [P(*(lambda q: (q[0], YU, q[1]))(plan(a, RH)), rad(a)) for a in UP_AZ]
BP, CP, TP = [P(0, YB, 0)], [P(0, YC, 0)], [P(0, YT, 0)]
LAT_E, LAT_D = math.degrees(math.atan(TAN_E)), math.degrees(math.atan(TAN_D))   # 35.26, 19.47

# ---- THE FLOORS (in a sphere's own frame: y from its centre) -- set where the tubes' walking lines meet them --------
B0, B1, B2 = -6.0, -2.3, 2.8          # base: the entrance floor, the exhibition's two
L0, L1, L2 = -6.5, -3.5, 1.5          # lower: staff, arrival from the base, departures up
C0, C1, C2 = -5.5, -2.5, 1.5          # centre: staff, arrivals from the lower spheres, departures to the upper
U1, U2 = -3.5, 1.5                    # upper (closed): arrivals, departure to the top
T1, T2 = -3.9, 0.6                    # top: the panorama (the lift's floor), the restaurant
WELL_B = 3.55                         # the well round the lift shaft and the stair wound round it (base, centre)
SHAFT_R, SHAFT_T = 1.72, .14          # the lift shaft: 12 sides to 1.72 (its faces 1.66 out), walls 14 cm
WELL_S = 1.7                          # the well of a sphere's middle stair (lower, upper) / round the shaft (top)


def s_from(F, c, tan): return (F + c) / tan            # where a walking line leaving a sphere meets its floor F
def u_into(F, c, tan): return -(F + c) / tan           # ...and one arriving from below


# ---- THE GROUND: the plaza, the round entrance building under the base sphere, the pavilion -----------------------
add("plaza", {"type": "box", "width": 160, "length": 160, "height": G, "walked": True, "at": [[0, 0, 0, 0]]},
    about="the paved plaza round it")
add("entrance", {"type": "enclosure", "plan": {"sides": 24, "radius": 12.5}, "thickness": .3, "height": 3.2, "interior": True,
                 "openings": [], "faces": {"13": [{"at": 0, "width": 2.4, "sill": 0, "springing": 2.6, "head": {"profile": "flat"}, "glass": False}],
                                           "1": [{"at": 0, "width": 1.8, "sill": 0, "springing": 2.5, "head": {"profile": "flat"}, "glass": False}]},
                 "at": [[0, G, 0, 0]]},
    about="the round entrance building under the base sphere (OSM: 25 m across, 3.8 m high), glazed; the main door north-west, another south-east")
add("entrance roof", {"type": "prism", "plan": {"sides": 24, "radius": 12.65, "well": {"radius": WELL_B - .05, "sides": 24}}, "height": .3, "railing": False,
                      "at": [[0, 3.5, 0, 0]]}, about="its flat roof, open round the stair up into the sphere")
HOLE_B = 3.6
yb_rim = YB - R * math.sin(math.acos(HOLE_B / R))
add("collar", {"type": "prism", "plan": {"sides": 24, "radius": 4.1, "well": {"radius": 3.5, "sides": 24}}, "height": r4(yb_rim + .15 - 3.8), "railing": False,
               "at": [[0, 3.8, 0, 0]]}, about="the ring the base sphere sits on, round the opening in its foot")
# the pavilion north-east (OSM's building:part, 4.5 m, a skillion roof): its outline from the survey, metres from the axis
PAV = [(-6.3, -25.9), (10.4, -20.6), (12.6, -19.9), (13.1, -19.3), (25.9, -5.2), (33.3, -6.5), (34.9, -6.8), (31.0, -10.9),
       (17.5, -25.1), (14.4, -28.5), (11.6, -30.5), (6.4, -32.2), (-2.2, -35.1), (-6.4, -36.4), (-6.3, -32.4)]
add("pavilion", {"type": "enclosure", "plan": {"points": [[x, z] for x, z in PAV]}, "thickness": .25, "height": 4.0, "interior": True,
                 "openings": [], "faces": {"7": [{"at": 0, "width": 2.0, "sill": 0, "springing": 2.6, "head": {"profile": "flat"}, "glass": False}],
                                           "0": [{"at": 0, "width": 2.0, "sill": 0, "springing": 2.6, "head": {"profile": "flat"}, "glass": False}]},
                 "at": [[0, G, 0, 0]]},
    about="the low pavilion north-east under the tubes (shop and café; OSM's outline), its doors to the plaza")
add("pavilion roof", {"type": "prism", "plan": {"points": [[x, z] for x, z in PAV]}, "height": .3, "at": [[0, G + 4.0, 0, 0]]})

# ---- THE LIFT SHAFT: the upright tube, from the entrance hall to the top sphere ------------------------------------
YTOP1 = YT + T1
SPLIT = YTOP1 - 1.0
add("shaft", {"type": "enclosure", "plan": {"sides": 12, "radius": SHAFT_R}, "thickness": SHAFT_T, "height": r4(SPLIT - G),
              "openings": [], "faces": {"5": [{"at": 0, "width": .8, "sill": 0, "springing": 2.15, "head": {"profile": "flat"}, "glass": False}]},
              "at": [[0, G, 0, 0]]},
    about="the upright tube with the lift (3.3 m across, 5 m/s for 22 in the real one): from the entrance hall through the base and "
          "centre spheres to the top sphere's panorama floor; its doors north")
add("shaft top", {"type": "enclosure", "plan": {"sides": 12, "radius": SHAFT_R}, "thickness": SHAFT_T, "height": 3.9,
                  "openings": [], "faces": {"5": [{"at": 0, "width": .8, "sill": 1.0, "springing": 3.15, "head": {"profile": "flat"}, "glass": False}]},
                  "at": [[0, r4(SPLIT), 0, 0]]}, about="...and its head in the top sphere, the door onto the panorama floor")
add("shaft cap", {"type": "prism", "plan": {"sides": 12, "radius": SHAFT_R}, "height": .2, "at": [[0, r4(YTOP1 + 2.9), 0, 0]]})
add("elevator", {"type": "marker", "role": "elevator", "at": [[0, G, 0, math.pi / 2]],
                 "data": {"ys": [G, r4(YTOP1)], "door": r4(SHAFT_R * math.cos(math.pi / 12)), "wall": SHAFT_T, "shaft": [-1.2, 1.2, -.8, .8]}},
    about="the lift: its car on the ground floor, its doors north into the entrance hall; it stops there and at the top "
          "sphere's panorama floor -- the game's (elevators.js)")

# ---- THE BASE SPHERE ----------------------------------------------------------------------------------------------
wins_B = [(LAT_E, a) for a in LO_AZ]
put_shell(shell("base sphere", wins_B, lo=HOLE_B, hi=1.62, ns=16), BP,
          "the base sphere: the permanent exhibition (Expo 58, the building of the Atomium); open at its foot over the stair, at its top round the shaft")
interiors("base sphere", BP, lo=HOLE_B, hi=1.62)
# the stair wound round the shaft, from the entrance hall through the sphere's foot to its upper floor
N_B = round((YB + B2 - G) / .19)
add("base stair", {"type": "spiral-stair", "radius": 3.45, "newel": SHAFT_R + .05, "turn": 7, "top": r4(YB + B2 - G), "steps": N_B,
                   "post": False, "at": [[0, G, 0, rad(215)]]},
    about="the stair wound round the lift shaft from the entrance hall up through the foot of the base sphere, past its "
          "lower floors to the upper one")
for nm, F in (("base floor 0", B0), ("base floor 1", B1), ("base floor 2", B2)):
    slab(nm, F, BP, well={"radius": WELL_B, "sides": 24}, foot=nm == "base floor 2",
         about={"base floor 0": "the base sphere's floors: the lowest, where the stair comes in; the two of the exhibition",
                }.get(nm))

# ---- THE BIPODS and THE LOWER SPHERES ------------------------------------------------------------------------------
legs = []
for a in LO_AZ:
    cx, cz = plan(a, RH); fx, fz = plan(a, RH + 10.4); tx, tz = math.cos(rad(a)), -math.sin(rad(a))
    for s in (-1, 1):
        legs.append([r4(fx + s * 7.1 * tx), G, r4(fz + s * 7.1 * tz), r4(cx), r4(YL - R + .12), r4(cz)])
add("bipods", {"type": "bars", "w": 1.2, "h": 1.2, "lines": legs},
    about="the three bipods (added for stability) under the lower spheres, their feet 14 m apart across and 10 m out (OSM)")
wins_L = [(-LAT_E, 180), (LAT_D, 180), (LAT_E, 120), (LAT_E, 240)]
put_shell(shell("lower sphere", wins_L, ns=NS_C), LP,
          "the three lower spheres on the bipods: temporary exhibitions, events, the children's sphere")
interiors("lower sphere", LP)
u_L1 = u_into(L1, C_E, TAN_E)
slab("lower floor 0", L0, LP, about="their floors: the staff's, the floor the escalator from the base sphere arrives on, the upper one")
slab("lower floor 1", L1, LP, notches=[(180, u_L1, 1.0)], well={"radius": WELL_S, "sides": 16}, inset=.07)
slab("lower floor 2", L2, LP, well={"radius": WELL_S, "sides": 16})
add("lower stair", {"type": "spiral-stair", "radius": 1.6, "newel": .15, "turn": 20, "top": r4(L2 - L0), "steps": round((L2 - L0) / .19),
                    "at": [[p[0], r4(p[1] + L0), p[2], p[3]] for p in LP]},
    about="the stair in the middle of each, from the staff floor past the first to the upper")

# ---- THE TUBES and their flights ------------------------------------------------------------------------------------
def tube_profile(n=16, slit=.6):
    """a ring 3.3 m across, its wall 15 cm: one outline, the inside joined to the outside by a slit of `slit` degrees"""
    o = [[r4(TR * math.cos(rad(slit / 2 + (360 - slit) * k / n))), r4(TR * math.sin(rad(slit / 2 + (360 - slit) * k / n)))] for k in range(n + 1)]
    i = [[r4((TR - TT) * math.cos(rad(slit / 2 + (360 - slit) * k / n))), r4((TR - TT) * math.sin(rad(slit / 2 + (360 - slit) * k / n)))] for k in range(n, -1, -1)]
    return o + i


def centre(p): return (p[0], p[1], p[2])


def tubes(name, pairs, about=None, shut=None, keep_first=False):
    """hollow tubes between sphere centres, cut square where they meet the spheres (`pitch`); their collars first (held
    by the spheres, they hold the tube)"""
    n0 = len(MOUTHS)
    mouths(pairs, shut, keep_first)
    add("collars " + name[6:], {"type": "sweep", "pitch": True, "profile": ring(TR - .03, TR + .12, 8), "paths": MOUTHS[n0:], "step": 1, "kind": "prism"},
        about="a steel collar round each tube where it meets a sphere" if n0 == 0 else None)
    t0 = math.sqrt(R * R - TR * TR)
    paths = []
    for a, b in pairs:
        a, b = centre(a), centre(b)
        L = math.dist(a, b)
        f0, f1 = t0 / L, 1 - t0 / L
        paths.append([[r4(a[k] + (b[k] - a[k]) * f) for k in range(3)] for f in (f0, f1)])
    add(name, {"type": "sweep", "pitch": True, "profile": tube_profile(), "paths": paths, "step": 60, "round": True, "kind": "prism"}, about=about)


def ring(r0, r1, n, slit=.6):
    """an annulus r0..r1 as one outline (the inside joined to the outside by a slit of `slit` degrees)"""
    o = [[r4(r1 * math.cos(rad(slit / 2 + (360 - slit) * k / n))), r4(r1 * math.sin(rad(slit / 2 + (360 - slit) * k / n)))] for k in range(n + 1)]
    return o + [[r4(r0 * math.cos(rad(slit / 2 + (360 - slit) * k / n))), r4(r0 * math.sin(rad(slit / 2 + (360 - slit) * k / n)))] for k in range(n, -1, -1)]


MOUTHS, SHUT = [], []


def mouths(pairs, shut=None, keep_first=False):
    """note the tubes' ends: a collar round each where it meets a sphere (over the stepped edge of the shell's opening);
    `shut` "a"/"b": the tube closed by a steel bulkhead at that end (a tube to a closed sphere, from the open one) --
    all but the first pair when `keep_first` (the emergency way, left open)"""
    t0 = math.sqrt(R * R - TR * TR)
    for i, (a, b) in enumerate(pairs):
        a, b = centre(a), centre(b)
        L = math.dist(a, b); u = [(b[k] - a[k]) / L for k in range(3)]
        closed = shut and not (keep_first and i == 0)
        for end, c, s in (("a", a, 1), ("b", b, -1)):
            if closed and end != shut: continue          # (no collar where it meets the closed sphere)
            MOUTHS.append([[r4(c[k] + s * u[k] * t) for k in range(3)] for t in (t0 - .2, t0 + .3)])
        if closed:
            c, s = (a, 1) if shut == "a" else (b, -1)
            SHUT.append([[r4(c[k] + s * u[k] * t) for k in range(3)] for t in (t0 + .05, t0 + .15)])


def flights(name, pairs, FA, FB, c, tan, about, w=1.4):
    """a flight up each tube: from floor FA of the lower sphere (where the walking line leaves it) to FB of the upper"""
    ats = []
    for a, b in pairs:
        dx, dz = b[0] - a[0], b[2] - a[2]; run = math.hypot(dx, dz); d = (dx / run, dz / run)
        s0 = s_from(FA, c, tan); s1 = (b[1] - a[1] + FB + c) / tan
        foot = (a[0] + d[0] * s0, a[2] + d[1] * s0)
        x, z, yaw = flight_foot(foot, d, w)
        ats.append([r4(x), 0, r4(z), r4(yaw)])
        n = round((b[1] + FB - a[1] - FA) / (.21 if tan > .5 else .125))
        rn = (s1 - s0) / n
    add(name, {"type": "flight", "width": w, "run": r4(rn), "steps": n, "base": r4(a[1] + FA), "top": r4(b[1] + FB), "landing": 0,
               "soffit": .3, "railing": False, "at": ats}, about=about)


BL = [(BP[0], LP[i]) for i in range(3)]
LC = [(LP[i], CP[0]) for i in range(3)]
LU = [(LP[i], UP[j]) for i in range(3) for j in range(3) if abs((LO_AZ[i] - UP_AZ[j] + 180) % 360 - 180) == 60]
CU = [(CP[0], UP[j]) for j in range(3)]
UT = [(UP[j], TP[0]) for j in range(3)]
tubes("tubes base-lower", BL, "the tubes along the cube's three lowest edges, 3.3 m across, each with its escalator (the longest, 35 m)")
flights("escalators base-lower", BL, B2, L1, C_E, TAN_E, "the escalators up from the base sphere's upper floor to the lower spheres")
tubes("tubes lower-centre", LC, "the half-diagonals from the lower spheres to the centre")
flights("stairs lower-centre", LC, L2, YC - YC + C1, C_D, TAN_D, "their stairs, from the lower spheres' upper floors to the centre sphere")

# ---- THE CENTRE SPHERE ----------------------------------------------------------------------------------------------
wins_C = [(-LAT_D, a) for a in LO_AZ] + [(LAT_D, a) for a in UP_AZ]
put_shell(shell("centre sphere", wins_C, lo=1.62, hi=1.62, ns=16), CP, "the centre sphere: the bar; the lift goes through it")
interiors("centre sphere", CP, lo=1.62, hi=1.62)
u_C1 = u_into(C1, C_D, TAN_D)
slab("centre floor 0", C0, CP, well={"radius": SHAFT_R + .05, "sides": 12}, about="its floors: the staff's, the floor the stairs from the lower spheres arrive on, the bar's")
slab("centre floor 1", C1, CP, notches=[(a, u_C1, 1.0) for a in LO_AZ], well={"radius": WELL_B, "sides": 24})
slab("centre floor 2", C2, CP, well={"radius": WELL_B, "sides": 24})
add("centre stair", {"type": "spiral-stair", "radius": 3.45, "newel": SHAFT_R + .05, "turn": 7, "top": r4(C2 - C0), "steps": round((C2 - C0) / .19),
                     "post": False, "at": [[0, r4(YC + C0), 0, 0]]}, about="the stair wound round the shaft inside it")

# ---- THE UPPER SPHERES (closed) -------------------------------------------------------------------------------------
tubes("tubes lower-upper", LU, shut="a", about="the six tubes along the cube's middle edges, from each lower sphere to the two upper ones beside it "
      "(closed, as the upper spheres are: shut at the open sphere's end)")
tubes("tubes centre-upper", CU, shut="a", keep_first=True, about="the half-diagonals from the centre to the upper spheres")
flights("stairs centre-upper", CU[:1], C2, U1, C_D, TAN_D, "the one kept as the emergency way down from the top: from the centre sphere's bar floor "
        "up through the first upper sphere to the top")
wins_U = [(-LAT_D, 180), (LAT_E, 180), (-LAT_E, 120), (-LAT_E, 240)]
put_shell(shell("upper sphere", wins_U, ns=NS_C, sub=1), UP, "the three upper spheres -- closed to visitors since 1958 (no bipods, the way out too long): service floors only", order="out")
interiors("upper sphere", UP)
u_U1c = u_into(U1, C_D, TAN_D)
slab("emergency floor 1", U1, UP[:1], notches=[(180, u_U1c, 1.0)],
     about="the first upper sphere's two floors on the emergency way, its stair between")
slab("emergency floor 2", U2, UP[:1], well={"radius": WELL_S, "sides": 16})
add("emergency stair", {"type": "spiral-stair", "radius": 1.6, "newel": .15, "turn": 20, "top": r4(U2 - U1), "steps": round((U2 - U1) / .19),
                        "at": [[p[0], r4(p[1] + U1), p[2], p[3]] for p in UP[:1]]})

# ---- THE TOP SPHERE: the panorama and the restaurant ----------------------------------------------------------------
wins_T = [(-LAT_E, a) for a in UP_AZ]
PB = (math.degrees(math.asin(-3.0 / R)), math.degrees(math.asin(-.3 / R)))     # the panorama band: 0.9 to 3.6 m over its floor
tp = shell("top sphere", wins_T, lo=1.62, open_band=PB)
put_shell([q for q in tp if q[3] <= PB[0] + 1e-3], TP, "the top sphere, 92 m up: the panorama floor and over it the restaurant")
NM = 24
mul = []
for k in range(NM):
    a = 360 * (k + .5) / NM
    (x0, z0), (x1, z1) = plan(a, lat_r(-3.12, R - T / 2)), plan(a, lat_r(-.18, R - T / 2))
    mul.append([r4(x0), r4(YT - 3.12), r4(z0), r4(x1), r4(YT - .18), r4(z1)])
add("panorama mullions", {"type": "bars", "w": .14, "h": .14, "lines": mul}, about="the panorama's band of glass round the sphere, 2.7 m high, and its mullions")
gl = [[r4(lat_r(y, R - T / 2) + .015 - RP), r4(y)] for y in (-3.0, -2.1, -1.2, -.3)] + [[r4(lat_r(y, R - T / 2) - .015 - RP), r4(y)] for y in (-.3, -1.2, -2.1, -3.0)]
add("panorama glass", {"type": "sweep", "profile": gl, "path": [[r4(RP * math.sin(2 * math.pi * k / NS)), r4(RP * math.cos(2 * math.pi * k / NS))] for k in range(NS)],
                       "closed": True, "step": r4(STEP), "round": True, "kind": "glass", "at": TP})
put_shell([q for q in tp if q[2] >= PB[1] - 1e-3], TP, None)
interiors("top sphere", TP, lo=1.62)
tubes("tubes upper-top", UT, shut="b", keep_first=True, about="the three tubes along the top edges (closed; built on the top sphere, which the shaft carries)")
flights("stairs upper-top", UT[:1], U2, T1, C_E, TAN_E, "its stair: the emergency way from the top")
slab("top floor 1", T1, TP, notches=[(UP_AZ[0], u_into(T1, C_E, TAN_E), 1.0)], well={"radius": WELL_S, "sides": 16},
     about="the panorama floor (where the lift arrives) and the restaurant over it")
ST_AZ, ST_R = 270, 4.6
slab("top floor 2", T2, TP, notches=[(ST_AZ, ST_R - 1.6, 1.75)])
n_T = round((T2 - T1) / .19); land_th = n_T * rad(20) + 1.45 / 2 / .875
sx, sz = plan(ST_AZ, ST_R)
add("top stair", {"type": "spiral-stair", "radius": 1.6, "newel": .15, "turn": 20, "top": r4(T2 - T1), "steps": n_T,
                  "at": [[r4(sx), r4(YT + T1), r4(sz), r4(rad(ST_AZ + 180) - land_th)]]},
    about="the stair from the panorama up to the restaurant")
# the restaurant's round portholes
PH_Y, PH_R, PH_N = 2.0, .5, 20
lat_ph = math.asin(PH_Y / R)
port = [[r4(PH_R * math.cos(2 * math.pi * k / 8)), r4(PH_R * math.sin(2 * math.pi * k / 8))] for k in range(8)]
pth = [[0, r4((R - .05) * math.sin(lat_ph)), r4((R - .05) * math.cos(lat_ph))], [0, r4((R + .06) * math.sin(lat_ph)), r4((R + .06) * math.cos(lat_ph))]]
add("portholes", {"type": "sweep", "pitch": True, "profile": port, "path": pth, "step": 1, "kind": "glass",
                  "at": [[0, r4(YT), 0, r4(2 * math.pi * k / PH_N)] for k in range(PH_N)]},
    about="the restaurant's round windows, glazed")
add("bulkheads", {"type": "sweep", "pitch": True, "profile": [[r4((TR - TT + .02) * math.cos(2 * math.pi * k / 12)), r4((TR - TT + .02) * math.sin(2 * math.pi * k / 12))] for k in range(12)],
                  "paths": SHUT, "step": 1, "kind": "prism"},
    about="the closed tubes shut where they leave the open spheres (the way to the upper spheres is kept for staff and for emergencies)")
# the shaft's way through the base sphere's top: a flange
yfl = math.sqrt(R * R - 2.4 ** 2) - .1
add("shaft flange", {"type": "prism", "plan": {"sides": 12, "radius": 2.4, "well": {"radius": SHAFT_R - .02, "sides": 12}}, "height": .3, "railing": False,
                     "at": [[0, r4(YB + yfl), 0, 0]]}, about="a steel flange where the lift shaft leaves the base sphere's top")

SPHERES = ["base sphere", "lower sphere", "centre sphere", "upper sphere", "top sphere"]
TUBES = [n for n in D.parts if n.startswith("tubes ")]
COLLARS = [n for n in D.parts if n.startswith("collars ")]
FLOORS = sorted({n.rstrip("0123456789 ") for n in D.parts if " floor" in n})
STAIRS = [n for n in D.parts if ("stair" in n or "escalator" in n) and not n.startswith("tubes ")]
STAIRS += [n + k for n in STAIRS if D.parts[n]["type"] == "spiral-stair" for k in (" railing", " newel")
           if k == " railing" or D.parts[n].get("post", True) is not False]   # (a spiral's own railing and newel)
# ---- build order: what carries first -------------------------------------------------------------------------------
D.first(["plaza", "entrance", "entrance roof", "collar", "pavilion", "pavilion roof", "shaft", "shaft top", "shaft cap"])
D.write(f"assets/architecture/{NAME}.json", "Atomium",
        "THE ATOMIUM, Brussels (Waterkeyn and the Polaks, Expo 58; reclad 2006): nine stainless-steel spheres 18 m across at the "
        "corners and centre of a body-centred cube stood on one corner, 102 m high, joined by tubes 3.3 m across along the edges "
        "and the half-diagonals, each with its escalator or stair, the lift in the upright one; three bipods under the lower "
        "spheres; the entrance building under the base sphere and the pavilion north-east. Inside, each open sphere's floors "
        "(the top's panorama and restaurant), the closed upper ones' service floors, stairs round the shaft. Orientation and "
        "the ground buildings from OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/atomium.py)",
        era="1958", region="Belgium", railing={"type": "stone"})
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Atomium", "building": f"architecture/{NAME}",
    "_about": "The Atomium (code/tools/archgen/atomium.py): the spheres clad in big stainless triangles, the tubes brushed steel, "
              "the panorama band and portholes dark glass, the entrance glazed; inside pale floors.",
    "stone": {"color": "#c9ced3", "accent": "#9aa1a8", "pat": "plaster"},
    "rules": [
        {"parts": ["portholes", "panorama glass"], "pattern": "materials/curtain wall", "palette": "dubai-glass", "_about": "the windows"},
        {"parts": ["entrance", "pavilion"], "side": "out", "pattern": "materials/curtain wall", "palette": "dubai-glass", "_about": "the glazed ground buildings"},
        {"parts": SPHERES, "side": "out", "map": "revolve", "count": 8,
         "pattern": "materials/triangle panels", "palette": ["#d6dade", "#a9afb5", "#f3f5f7", "#6c7379"], "moss": False, "_about": "the spheres' stainless triangles, eight round"},
        {"parts": SPHERES, "color": "#e8e6e1", "accent": "#d6d3cc", "pat": "plaster", "_about": "inside the spheres: white"},
        {"parts": FLOORS + STAIRS + ["shaft", "shaft top", "shaft cap"], "color": "#d3d5d6", "accent": "#bfc2c4", "pat": "plaster", "_about": "inside: plain pale floors, stairs and the lift's core"},
        {"parts": TUBES + ["bipods", "collar", "panorama mullions", "bulkheads", "shaft flange"] + COLLARS, "pattern": "materials/metal", "palette": "chrysler-steel", "moss": False, "_about": "the tubes' steel"},
        {"surface": "floor", "parts": ["plaza"], "pattern": "floors/flagstones", "palette": "granite", "_about": "the plaza"},
        {"pattern": "materials/metal", "palette": "chrysler-steel", "moss": False}]})
print(NAME, "E %.2f, centres: base %.1f lower %.1f centre %.1f upper %.1f top %.1f (top %.1f)" % (E, YB, YL, YC, YU, YT, YT + R),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
