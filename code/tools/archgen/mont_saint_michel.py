# MONT-SAINT-MICHEL, Normandy -- the tidal island of granite in the bay; the abbey on its summit (the Romanesque church of
# the 11th century, its Flamboyant choir of 1446-1521, the Merveille of 1211-28 on the north side), the village climbing
# round its south and east under the ramparts of the Hundred Years' War, and on the church's spire (Victor Petitgrand,
# 1897) Emmanuel Fremiet's gilded Saint Michael.
# REBUILT ON ITS SURVEY (2026-12-22; the first model, an ellipse of rock with generic blocks, is replaced). PLAN FROM
# OPENSTREETMAP (code/tools/archgen/osm/mont-saint-michel.json, (c) OpenStreetMap contributors, ODbL 1.0): the island's
# coastline, the ramparts' line and every tower at its own place and size (Tour Gabriel, du Roi, de l'Arcade, de la
# Liberte, Basse, Demi-Lune, the Bastion de la Tour Boucle, Tour du Nord), the entry by the Avancee, the Boulevard and the
# Porte du Roy, the Grande Rue's course with its flights of steps (OSM counts them), the village's 80-odd houses on their
# footprints, the parish church of Saint-Pierre, the chapel of Saint-Aubert on its rock; the abbey's footprints -- the
# church (nave, transept, the choir's chevet), the Merveille and its cloister, the Logis abbatiaux, Belle-Chaise, the
# Chatelet, the Tour Perrine, the west terrace, the Saut-Gaultier platform and the course of the Grand Degre; the 2014
# bridge (the passerelle) and the paved ford (the gue) at the island's foot; the north side's wood.
# SOURCED (fr.wikipedia, Abbaye du Mont-Saint-Michel): the church floor, the cloister and the refectory at 78.60 m over the
# sea; the abbey's entrance (the Chatelet) at 50.30 m; Saint Michael's sword-tip 78.50 m over the church floor (157.1 m;
# the oft-quoted "170 m" is over the low-water sand of the old charts); the spire 32 m, the statue 3.5 m; the nave's
# three west bays pulled down after the fire of 1776 (four stand, the west terrace on the others); the Merveille three
# storeys and 40 m high, fifteen buttresses; the Grand Degre 100 steps outside and 90 inside; the choir's ambulatory and
# radiating chapels.
# FRAME: x east, z south, y up from the sand of the bay (y = metres over the sea - 5: the tangue round the Mont at ~+5 m).
# ESTIMATED: the rock's form between the surveyed levels (no fine DEM: the AWS terrain tiles' 30 m cells blur the rock into
# a 45 m dome, code/tools/archgen/osm/mont-saint-michel-dem.json -- kept for the bay's level only); the walk's heights along
# the ramparts (from OSM's counted steps), the houses' heights (two to four storeys), the Merveille's storey floors.
# Built on the shared kit: revival.crag (the rock: its ledges), curtain.py (the ramparts: walk through every tower,
# flights, treads on the steep north-east run), the gothic `basilica` (the church's skeleton), neogothic.gothic_tower (the
# crossing tower and its spire), revival.facade enclosures (the Merveille, the Logis, Belle-Chaise, the Chatelet),
# stairs.flights_along (the inner Grand Degre along its winding course), kit.plant "broadleaf" (the north wood).
#     python3 code/tools/archgen/mont_saint_michel.py
import os, sys, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import Doc, r4, write_json, index_add, yaw_along, plant
from osmplan import Site, ATTRIBUTION
from curtain import Works, Curtain, Line, inside_poly, area2, simplify
from revival import crag
from stairs import flight_foot

NAME = "mont-saint-michel"
D = Doc(); W = Works(D)
DY = 5.0                                            # y = altitude - DY
CY = r4(78.6 - DY)                                  # the church floor, the cloister, the refectory, the west terrace
ENT = r4(50.3 - DY)                                 # the abbey's entrance: the Chatelet, the guard hall
TIP = r4(157.1 - DY)                                # Saint Michael's sword
S = Site(NAME, origin=(48.636028, -1.511405))       # (the asset's 0: the abbey church's middle)
F = {f.id: f for f in S.features}
COAST = F[211285890].outer


def chain(ids, start):
    """OSM ways joined end to end from the point nearest `start` (each turned as it must be)"""
    ways = [list(map(tuple, F[i].outer)) for i in ids]
    out = [min((p for w in ways for p in (w[0], w[-1])), key=lambda p: math.dist(p, start))]
    while ways:
        k, w = min(((k, w) for k, w in enumerate(ways)), key=lambda kw: min(math.dist(kw[1][0], out[-1]), math.dist(kw[1][-1], out[-1])))
        if math.dist(w[-1], out[-1]) < math.dist(w[0], out[-1]): w = w[::-1]
        out += [p for p in w if math.dist(p, out[-1]) > .3]
        ways.pop(k)
    return out


def seg_dist(q, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1e-9
    t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / L2))
    return math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dz)


def poly_dist(q, P, closed=True):
    n = len(P); return min(seg_dist(q, P[i - 1], P[i]) for i in range(0 if closed else 1, n))


# ================================================================ THE ROUTES: the Grande Rue and the ramparts' line
# THE GRANDE RUE (OSM): from the Porte du Roy east along the Boulevard, round the east side north under the houses, and up
# its flights of steps (OSM counts them: 8, 8, 11, 3, 5, 14, 5, 5, 3) to the foot of the outer Grand Degre. Its heights:
# 4 m over the sand at the gate, 25 m at the stair's foot (the Grand Degre's 100 steps then climb to the Chatelet, 45.3)
RISE = .17
GRW = 3.6                                           # (the street's paved width)
GR_IDS_ROAD = [71128564, 41667863, 41667865, 41667868]
GR_STEPS = {949025770: 8, 949032471: 8, 949032473: 11, 949032477: 3, 949032475: 5, 537969270: 14, 949180979: 5, 537969265: 5, 949311080: 3}
GR_FOOT = [949032470, 949032472, 948976177, 949032476, 949032474, 537969268, 949180978, 949311079, 1416182172]
road = chain(GR_IDS_ROAD, (44, 109))
top_part = chain(list(GR_STEPS) + GR_FOOT, road[-1])
GR = road + top_part[1:]
GR_Y0, GR_YR = 4.0, 14.5                            # at the gate, where the road part ends (90, -43)
# the profile: the road rising evenly; above it level landings and the flights where OSM has its steps
steps_at = []                                       # (point a, point b, n) of each flight, a lower
for i, n in GR_STEPS.items():
    P = F[i].outer; steps_at.append((tuple(P[0]), tuple(P[-1]), n))
GL = Line(GR, False)
s_road = GL.project(road[-1])[0]
flights = []                                        # (s0, s1, n)
for a, b, n in steps_at:
    sa, sb = GL.project(a)[0], GL.project(b)[0]
    if sa > sb: sa, sb = sb, sa
    L = max(sb - sa, n * .3)                        # (a flight OSM draws as a point: its run taken from the landing after)
    flights.append([sa, sa + L, n])
flights.sort()
for k in range(1, len(flights)):                    # (flights kept apart by a landing to stand on: 2.2 m at least)
    if flights[k][0] < flights[k - 1][1] + 2.2:
        d = flights[k - 1][1] + 2.2 - flights[k][0]; flights[k][0] += d; flights[k][1] += d
GR_TOP = GR_YR + sum(n for *_, n in flights) * RISE


def gr_y(s):
    """the Grande Rue's height at s along it"""
    if s <= s_road: return GR_Y0 + (GR_YR - GR_Y0) * max(0.0, s) / s_road
    y = GR_YR
    for s0, s1, n in flights:
        if s >= s1: y += n * RISE
        elif s > s0: y += n * RISE * (s - s0) / (s1 - s0)
    return y


# THE RAMPARTS (OSM's city walls, joined): from the Tour Gabriel on the south-west round the south (the Fanils, the
# Avancee), the Tour du Roi, up the east side past the Liberte, the Tour Basse, the Demi-Lune, the Bastion de la Tour
# Boucle, to the Tour du Nord, and west to the abbey's north-east corner. The walk's heights at the towers (estimated from
# the steps OSM counts on the Chemin des Remparts: the run from the Boucle to the Tour du Nord climbs ~16 m by treads)
RAMP = chain([211285959, 41666843, 41666848], (-113.0, 55.0))
RAMP = [(-113.0, 55.0)] + RAMP + [(-34.0, 106.5), (-20.0, 110.5), (-5.0, 113.5)] + \
    chain([41665117, 41665115], (1.0, 114.0)) + chain([211285961, 41676425, 949128738, 41662817, 41664535], (52.0, 114.0))[1:]
RAMP = [p for k, p in enumerate(RAMP) if k == 0 or math.dist(p, RAMP[k - 1]) > .5]
# (OSM draws the wall's line round some towers' fronts -- the Tour Basse, the Demi-Lune: those bumps taken off, the line
#  straight across where the tower stands)
BUMPS = [((135.8, 25.1), 7.6), ((133.3, -20.2), 5.6), ((124.2, -43.4), 9.0), ((114.1, 83.6), 7.6), ((71.4, -86.3), 8.2)]
RAMP = [p for k, p in enumerate(RAMP) if k == 0 or not any(math.dist(p, c) < r for c, r in BUMPS)]


def chamfer(P, turn=50.0, d=1.6):
    """the polyline P with its sharp corners (turning more than `turn` degrees) cut back `d` metres each way -- a
    curtain's parapet mitred round a right angle throws its merlons out past the wall"""
    out = [P[0]]
    for k in range(1, len(P) - 1):
        a, b, c = P[k - 1], P[k], P[k + 1]
        u = (b[0] - a[0], b[1] - a[1]); v = (c[0] - b[0], c[1] - b[1]); lu, lv = math.hypot(*u), math.hypot(*v)
        cosT = (u[0] * v[0] + u[1] * v[1]) / (lu * lv)
        if cosT > math.cos(math.radians(turn)) or lu < 2.2 or lv < 2.2: out.append(b); continue
        dd = min(d, lu / 2.2, lv / 2.2)
        out += [(b[0] - u[0] / lu * dd, b[1] - u[1] / lu * dd), (b[0] + v[0] / lv * dd, b[1] + v[1] / lv * dd)]
    return out + [P[-1]]


RAMP = chamfer(simplify(RAMP, .9))                  # (OSM's jitter taken out: each kink threw a merlon off the wall)
RL = Line(RAMP, False)
WALK_AT = [((-113.0, 55.0), 12.0), ((-67.0, 103.0), 8.0), ((-5.0, 113.5), 8.0), ((48.2, 116.4), 9.5), ((61.7, 111.6), 9.5),
           ((114.1, 83.6), 12.0), ((135.8, 25.1), 14.0), ((133.3, -20.2), 15.5), ((124.2, -43.4), 17.0), ((71.4, -86.3), 32.0),
           ((39.0, -75.0), 30.0), ((31.0, -55.0), 33.0)]
WALK_S = sorted((RL.project(p)[0], y) for p, y in WALK_AT)
WH = 4.0                                            # the walk over the ground inside the wall


def walk_y(s):
    if s <= WALK_S[0][0]: return WALK_S[0][1]
    for (s0, y0), (s1, y1) in zip(WALK_S, WALK_S[1:]):
        if s <= s1: return y0 + (y1 - y0) * (s - s0) / max(1e-6, s1 - s0)
    return WALK_S[-1][1]


# ================================================================ THE ROCK
# Its heights solved on a 2 m grid: a harmonic field 0 round the coast and 1 on the summit (the church's plan), raised to
# a dome (the rock's steep shoulders, 66 m under the church's crypts), then corrected -- harmonically again -- to the
# levels the survey and the sources fix: the Grande Rue's course (its paving 1 m over the rock), the ground inside the
# ramparts (the walk WH over it), the abbey's north terrace (the chemin de ronde abbatial)
GX0, GZ0, GC = -160.0, -132.0, 2.0
GNX, GNZ = 156, 140
gx = GX0 + GC * np.arange(GNX); gz = GZ0 + GC * np.arange(GNZ)
XX, ZZ = np.meshgrid(gx, gz)


def mask_poly(P, pad=0.0):
    """the grid's points inside the polygon P (even-odd), or within `pad` of its edge"""
    m = np.zeros(XX.shape, bool); n = len(P)
    for k in range(n):
        (ax, az), (bx, bz) = P[k - 1], P[k]
        if az == bz: continue
        c = ((az > ZZ) != (bz > ZZ)) & (XX < ax + (ZZ - az) * (bx - ax) / (bz - az))
        m ^= c
    return m | (mask_near_line(list(P) + [P[0]], pad) if pad else False)


def mask_near_line(P, d):
    m = np.zeros(XX.shape, bool)
    for a, b in zip(P, P[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1e-9
        t = np.clip(((XX - a[0]) * dx + (ZZ - a[1]) * dz) / L2, 0, 1)
        m |= np.hypot(XX - a[0] - t * dx, ZZ - a[1] - t * dz) < d
    return m


def harmonic(fixed, val, iters=3000, w=1.92):
    """Laplace's equation over the grid, the `fixed` cells held at `val` (red-black over-relaxation)"""
    u = np.where(fixed, val, val[fixed].mean() if fixed.any() else 0.0).astype(float)
    free = ~fixed; free[0, :] = free[-1, :] = free[:, 0] = free[:, -1] = False
    red = ((np.add.outer(np.arange(GNZ), np.arange(GNX))) % 2 == 0)
    for _ in range(iters):
        for col in (red, ~red):
            nb = np.zeros_like(u)
            nb[1:-1, 1:-1] = (u[:-2, 1:-1] + u[2:, 1:-1] + u[1:-1, :-2] + u[1:-1, 2:]) / 4
            m = free & col
            u[m] += w * (nb[m] - u[m])
    return u


island = mask_poly(COAST, 1.0)
summit = mask_poly(F[322437078].outer)
fixed = ~island | summit
t = harmonic(fixed, np.where(summit, 1.0, 0.0))
PEAK = 66.0
H0 = PEAK * np.clip(t, 0, 1) ** .55
# the corrections
cv = np.full(XX.shape, np.nan)
# (the ramparts' inner side: the ground WH under the walk; just outside them the rock's foot)
near_wall = mask_near_line(RAMP, 6.0) & island
for j, i in zip(*np.where(near_wall)):
    s, d = RL.project((gx[i], gz[j]))               # (d < 0: left of the line's way, the town's side)
    cv[j, i] = walk_y(s) - WH if d < 0 else 0.6
# (the Grande Rue: its paving's foot, 1 m under the street, flat across it)
near_gr = mask_near_line(GR, 3.2)
for j, i in zip(*np.where(near_gr)):
    s, d = GL.project((gx[i], gz[j])); cv[j, i] = gr_y(s) - 1.0
# (the entry: the Avancee's and the Boulevard's courts)
ENTRY = [(4.0, 114.5), (8.0, 108.0), (19.0, 106.0), (32.0, 108.0), (44.0, 109.0)]
ENTRY_Y = [1.6, 2.0, 2.4, 3.2, 4.0]
EL = Line(ENTRY, False)
for j, i in zip(*np.where(mask_near_line(ENTRY, 6.0) & island)):
    s, d = EL.project((gx[i], gz[j])); k = s / EL.L
    cv[j, i] = np.interp(s, [EL.project(p)[0] for p in ENTRY], ENTRY_Y) - .6
# (the abbey's north terrace along the Merveille's foot, and the parapet's foot: from the east 30 m to the west 20)
NWALL = chamfer(simplify(chain([211285941], (31.0, -55.0)), .5))
NL = Line(NWALL, False)
NW_Y = lambda s: 36.0 - 12.0 * s / NL.L          # (its walk: 36 m at the Merveille's corner, 24 at the west end)
for j, i in zip(*np.where(mask_near_line(NWALL, 5.0) & island)):
    s, d = NL.project((gx[i], gz[j])); cv[j, i] = NW_Y(s) - WH if d < 0 else min(cv[j, i], NW_Y(s) - 8) if not np.isnan(cv[j, i]) else NW_Y(s) - 8
# (the outer Grand Degre: from the Grande Rue's head (46, -66) south up its walled flights to the Chatelet's gate)
GD_OUT = [(45.0, -66.5), (42.3, -65.0), (43.0, -58.0), (43.2, -40.0), (43.4, -27.5)]
GDL = Line(GD_OUT, False)
gdo_y = lambda s: GR_TOP + (ENT - GR_TOP) * max(0.0, min(1.0, (s - 2.5) / (GDL.L - 4.5)))
for j, i in zip(*np.where(mask_near_line(GD_OUT, 3.0))):
    s, d = GDL.project((gx[i], gz[j])); cv[j, i] = gdo_y(s) - 1.2

# ================================================================ THE RAMPARTS (curtain.py)
g_wall = lambda x, z: walk_y(RL.project((x, z))[0]) - WH
GATE = (6.0, 115.2); s_g = RL.project(GATE)[0]
RAMP_W, RAMP_E = RL.piece(0.0, s_g - 2.8, 2.0), RL.piece(s_g + 2.8, RL.L, 2.0)
KW = dict(closed=False, ref="centre", inside="left", T=2.6, H=WH, ground=g_wall, sink=44.0, breast=1.0, merlon=1.0, step=2.4,
          treads={"grade": .16, "rise": .19}, merlon_slope=True)
CW = Curtain(W, "ramparts west", RAMP_W, about="the ramparts along the south-west shore, the Fanils behind them, to the Tour Gabriel", **KW)
C = Curtain(W, "ramparts", RAMP_E, about="the RAMPARTS of the Hundred Years' War (1415-40, the Tour Gabriel 1524): a crenellated granite curtain "
                                          "round the south and east foot of the rock, its walk continuous through the towers, climbing by treads up the "
                                          "north-east run to the Tour du Nord and the abbey", **KW)
TOWERS = [("Tour Gabriel", (-113.0, 55.0), 9.0, "round", "deck", True, 1, "the TOUR GABRIEL (1524): the great round artillery tower on the south-west, its gun deck"),
          ("Tour du Roi", (48.2, 116.4), 4.4, "D", "deck", True, 1, "the TOUR DU ROI by the Porte du Roy"),
          ("Tour de l'Arcade", (61.7, 111.6), 4.4, "D", "low", False, 1, "the TOUR DE L'ARCADE, a house on its head"),
          ("Tour de la Liberte", (114.1, 83.6), 7.0, "D", "deck", False, 0, "the TOUR DE LA LIBERTE, a half-round artillery tower"),
          ("Tour Basse", (135.8, 25.1), 6.8, "D", "deck", False, 0, "the TOUR BASSE, low, for cannon over the sands"),
          ("Tour Demi-Lune", (133.3, -20.2), 4.8, "D", "deck", False, 0, "the TOUR DEMI-LUNE"),
          ("Tour Boucle", (124.2, -43.4), 8.6, "D", "deck", False, 0, "the BASTION DE LA TOUR BOUCLE (1481), the walls' first bastion"),
          ("Tour du Nord", (71.4, -86.3), 5.8, "round", "deck", False, 1, "the TOUR DU NORD, high on the rock's north-east shoulder")]
for nm, at_, R, kind, roof, stair, up, ab in TOWERS:
    (CW if nm == "Tour Gabriel" else C).tower(nm, at_, R=R, kind=kind, roof=roof, stair=stair, low=-.5, over=6.5 if nm == "Tour de l'Arcade" else 4.5, upper=up, about=ab)
CW.flights_auto(1, width=1.3)
C.flights_auto(6, width=1.3)
# ---- the abbey's NORTH WALL: the parapet along the Merveille's foot, its walk the monks' garden path (the chemin de ronde abbatial)
NWC = Curtain(W, "abbey north wall", NWALL, closed=False, ref="centre", inside="left", T=1.8, H=WH, sink=30.0,
              ground=lambda x, z: NW_Y(NL.project((x, z))[0]) - WH, breast=1.0, merlon=1.0, step=2.4, treads={"grade": .16, "rise": .19},
              merlon_slope=True, about="the abbey's NORTH WALL along the foot of the Merveille, its walk")
NWC.flights_auto(2, width=1.2)
W.flush()
# (each stretch of curtain only as deep as it needs: its foot 1 m under the sand at its highest point -- not the 44 m
#  the steepest run needs everywhere, which hung the model's box 40 m under the bay)
import re as _re
for nm_, d_ in D.parts.items():
    if d_.get("type") != "sweep" or not _re.match(r"(ramparts|ramparts west|abbey north wall) curtain \d+$", nm_): continue
    ys_ = [q[1] for q in d_["path"]]; Dold = -min(v for u, v in d_["profile"]); Dn = max(max(ys_) + 1.0, WH + 2.0)
    d_["profile"] = [[u, r4(-Dn) if abs(v + Dold) < 1e-6 else v] for u, v in d_["profile"]]
# (the walk's way up from the Boulevard's court: a flight along the south curtain's inner face, east of the Avancee)
def gate_stair():
    s0 = RL.project((18.5, 121.8))[0]; w_ = 1.3
    p0, p1 = RL.at(s0), RL.at(s0 + 11.0); t0 = ((p1[0] - p0[0]) / math.dist(p0, p1), (p1[1] - p0[1]) / math.dist(p0, p1))
    n_in = (-t0[1], t0[0]) if (-t0[1]) * (0 - p0[0]) + t0[0] * (0 - p0[1]) > 0 else (t0[1], -t0[0])
    m = (p0[0] + n_in[0] * (2.6 / 2 + w_ / 2), p0[1] + n_in[1] * (2.6 / 2 + w_ / 2))
    y0 = ent_y_(EL.project(m)[0]); top = walk_y(s0 + 11.0)
    n = round((top - y0) / .18); L = n * .3; top = walk_y(s0 + L + .7); n = round((top - y0) / .18)
    X, Z, yaw = flight_foot(m, t0, w_)
    D.add("ramparts gate stair", {"type": "flight", "steps": n, "run": .3, "top": r4(top - y0), "width": w_, "landing": 1.4, "railing": True,
                                  "at": [[r4(X), r4(y0), r4(Z), r4(yaw)]]}, about="the stair up to the wall walk from the Boulevard's court")
    D.add("ramparts gate stair court", {"type": "box", "width": 2.6, "length": 6.0, "height": .8, "walked": True,
                                        "at": [[r4(m[0] - t0[0] * 1.2 + n_in[0] * 2.2), r4(y0 - .8), r4(m[1] - t0[1] * 1.2 + n_in[1] * 2.2), r4(yaw)]]})
ent_y_ = lambda s: float(np.interp(s, [EL.project(p)[0] for p in ENTRY], ENTRY_Y))
gate_stair()
D.build = [n for n in D.build if not n.startswith("merlons")] + [n for n in D.build if n.startswith("merlons")]   # (on their walls)
# (each flight up to a walk: the ground under it and before its foot made level, a little under the flight -- a stair
#  stands on the rock, a landing of flags before its first step -- and no ledges of bare rock there)
PADS = []
for nm_, d_ in list(D.parts.items()):
    if d_.get("type") != "flight" or not (nm_.startswith("ramparts") or nm_.startswith("abbey north wall")): continue
    X, Y, Z, yaw = d_["at"][0]; w_ = d_["width"]; Lf = d_["steps"] * d_["run"]
    PADS.append((X, Y, Z, yaw, w_, Lf, nm_))
def local_of(px, pz, X, Z, yaw):
    c, s_ = math.cos(yaw), math.sin(yaw); dx, dz = px - X, pz - Z
    return dx * c - dz * s_, dx * s_ + dz * c
for X, Y, Z, yaw, w_, Lf, nm_ in PADS:
    for j, i in zip(*np.where(np.hypot(XX - X, ZZ - Z) < Lf + 6.0)):
        lx, lz = local_of(gx[i], gz[j], X, Z, yaw)
        if -3.4 <= lx <= Lf + .3 and -w_ - 1.6 <= lz <= 1.6: cv[j, i] = Y - .45
def under_pad(x, z):
    for X, Y, Z, yaw, w_, Lf, nm_ in PADS:
        lx, lz = local_of(x, z, X, Z, yaw)
        if -4.0 <= lx <= Lf + 1.0 and -w_ - 2.5 <= lz <= 2.5: return True
    return False

# (the Grande Rue's flights and the landing before each: the rock under them, level)
for s0, s1, n in flights:
    a, b = GL.at(s0), GL.at(s1); dd = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
    X, Z, yaw = flight_foot(a, dd, GRW); Lf = math.dist(a, b)
    for j, i in zip(*np.where(np.hypot(XX - X, ZZ - Z) < Lf + 6.0)):
        lx, lz = local_of(gx[i], gz[j], X, Z, yaw)
        if -4.0 <= lx <= Lf + .3 and -GRW - 2.4 <= lz <= 2.4: cv[j, i] = min(gr_y(s0) - .9, cv[j, i]) if not np.isnan(cv[j, i]) else gr_y(s0) - .9
# (the inner Grand Degre: from the guard hall (Belle-Chaise) up between the choir and the Logis to the Saut-Gaultier)
# (OSM draws it along the Logis' wall: its middle set 1.45 m off that wall, to the north)
GDI_OSM = [(36.0, -10.5), (31.0, -4.0), (22.0, 9.0), (18.0, 13.0), (11.0, 18.0), (5.0, 21.0), (1.0, 22.0), (-2.0, 23.0), (-10.0, 25.0), (-17.5, 25.8)]
def offset_line(P, d):
    """the polyline P moved d to its left (its way's left: (-dz, dx)), the corners mitred"""
    out = []
    for k, p in enumerate(P):
        ns = []
        for ab in ([(P[k - 1], p)] if k else []) + ([(p, P[k + 1])] if k + 1 < len(P) else []):
            a, b = ab
            L = math.dist(a, b); ns.append((-(b[1] - a[1]) / L, (b[0] - a[0]) / L))
        nx, nz = sum(n[0] for n in ns), sum(n[1] for n in ns); l = math.hypot(nx, nz)
        cosh = max(.5, l / len(ns)); out.append((p[0] + nx / l * d / cosh, p[1] + nz / l * d / cosh))
    return out
GDI = offset_line(GDI_OSM, 1.45)
GDI[1:3] = offset_line(GDI_OSM, 0.8)[1:3]                # (by the choir's south-east chapels: closer to the Logis)
GDL_IN = Line(GDI, False)
gdi_y = lambda s_: ENT + (CY - ENT) * min(1.0, max(0.0, s_ / GDL_IN.L))
for j, i in zip(*np.where(mask_near_line(GDI, 3.5))):
    s_, d_ = GDL_IN.project((gx[i], gz[j])); cv[j, i] = gdi_y(s_) - 1.5
fix2 = ~island | summit | ~np.isnan(cv)
dval = np.where(np.isnan(cv), 0.0, cv - H0); dval[~island | (summit & np.isnan(cv))] = 0.0
HG = H0 + harmonic(fix2, dval, iters=2000)
HG[~island] = 0.0


def rock_h(x, z):
    """the rock's height (bilinear on the solved grid)"""
    fi, fj = (x - GX0) / GC, (z - GZ0) / GC
    i, j = max(0, min(GNX - 2, int(fi))), max(0, min(GNZ - 2, int(fj))); u, v = min(1, max(0, fi - i)), min(1, max(0, fj - j))
    return float(HG[j, i] * (1 - u) * (1 - v) + HG[j, i + 1] * u * (1 - v) + HG[j + 1, i] * (1 - u) * v + HG[j + 1, i + 1] * u * v)


if __name__ == "__main__" and os.environ.get("MSM_STAGE") == "terrain":
    from PIL import Image
    im = (np.clip(HG / 70, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(im).resize((GNX * 4, GNZ * 4), Image.NEAREST).save("/home/martin/store/apps/multiverse/temp/shots/archpass/mont-saint-michel/hg.png")
    for z in range(-110, 131, 20): print(f"{z:5d}", " ".join(f"{rock_h(x, z):4.0f}" for x in range(-140, 141, 20)))
    sys.exit()


# ================================================================ THE ROCK as terrain: granite ledges, the slopes
def on_island(x, z):
    return inside_poly((x, z), COAST) or poly_dist((x, z), COAST) < 3.0


GREEN_TAGS = {("leisure", "garden"), ("leisure", "park"), ("landuse", "grass"), ("landuse", "village_green"), ("landuse", "forest"),
              ("natural", "wood")}                  # (heath, scrub, grassland: rough ground over the granite -- left to the slope's say)
def _bb(P, pad):
    xs = [p[0] for p in P]; zs = [p[1] for p in P]; return (min(xs) - pad, min(zs) - pad, max(xs) + pad, max(zs) + pad)
GREEN = [(f.outer, _bb(f.outer, 1.5)) for f in S.features if f.closed and any(f.tags.get(k) == v for k, v in GREEN_TAGS) and f.area < 20000]
GARDENS = [(f.outer, _bb(f.outer, 1.0)) for f in S.features if f.closed and (f.tags.get("leisure") in ("garden", "park") or f.tags.get("natural") == "wood"
            or f.tags.get("landuse") == "forest") and f.area < 20000]
BARE = [(f.outer, _bb(f.outer, 0)) for f in S.features if f.closed and f.tags.get("natural") in ("bare_rock", "rock")]
ABBEY_FOOT = [(F[i].outer, _bb(F[i].outer, 9.0)) for i in (322437078, 322437049, 322437048, 322437000, 322437046, 322437071, 322436958)]
def in_any(x, z, L, pad=0.0):
    return any(b[0] <= x <= b[2] and b[1] <= z <= b[3] and (inside_poly((x, z), P) or (pad and poly_dist((x, z), P) < pad)) for P, b in L)
def keep_ground(x, z):
    """where the ground is drawn as it lies, never broken into ledges: under the stairs and the streets"""
    return (under_pad(x, z) or GDL_IN.project((x, z))[1] ** 2 < 16 or GDL.project((x, z))[1] ** 2 < 16
            or GL.project((x, z))[1] ** 2 < 16 or EL.project((x, z))[1] ** 2 < 36)
def green(x, z):
    return in_any(x, z, GREEN, 1.5)


def rock_ok(x, z):
    """bare granite where it is steep -- not in the gardens, the wood, the grass the survey marks, nor where a stair or a
    street lies"""
    return not (keep_ground(x, z) or green(x, z))


def rock_at(x, z):
    """bare granite whatever its slope: the survey's bare rock; the summit and the flanks the abbey rises from (over 28 m,
    within 9 m of its walls), unless a garden is marked there"""
    if keep_ground(x, z): return False
    if in_any(x, z, BARE): return True
    if green(x, z): return False
    return rock_h(x, z) > 28.0 or in_any(x, z, ABBEY_FOOT, 9.0)


ISL = crag(D.add, "island", rock_h, (-156.0, -128.0, 148.0, 140.0), 4.0, fine=(20.0, -100.0, 144.0, 124.0), fine_cell=2.0, steep=.7,
           ledge=2.4, rock_ok=rock_ok, rock_at=rock_at, base=-2.0, seed=11, keep=on_island,
           about="the ISLAND: the granite rock, 66 m to the abbey's crypts, its slopes -- the village's gardens and terraces on the "
                 "south-east, the wood on the north -- under the ramparts and the abbey",
           rock_about="the bare GRANITE: crags and ledges on the north and west, the rock's faces under the walls")
GROUND = [n for n in D.parts if n.startswith("island")]
gy = ISL.y                                          # (the ground as drawn: what things stand on)
for k, (X, Y, Z, yaw, w_, Lf, nm_) in enumerate(PADS):          # (the flags before each flight up to a walk)
    c_, s2 = math.cos(yaw), math.sin(yaw); lx, lz = -1.3, -w_ / 2
    D.add(f"{nm_} landing", {"type": "box", "width": 2.6, "length": r4(w_ + .4), "height": .6, "walked": True,
                             "at": [[r4(X + lx * c_ + lz * s2), r4(Y - .6), r4(Z - lx * s2 + lz * c_), r4(yaw)]]})

# ================================================================ THE BAY: the tidal flat, the ford, the bridge
ell = lambda a, b, n=48, cx=0.0, cz=0.0: [[r4(cx + a * math.sin(2 * math.pi * k / n)), r4(cz + b * math.cos(2 * math.pi * k / n))] for k in range(n)]
FLAT_R = 280.0                                     # (the flat drawn round the Mont: the bridge cut at its edge)
# (the flat round the island, not under it: two halves, east and west, each from the ellipse's north pole round its own
#  side to the south pole, then up the coast's own side -- the island's rock a hole in the sand)
_hole = [tuple(q) for q in simplify([tuple(q) for q in COAST], .8, True)]
_jn = min(range(len(_hole)), key=lambda k: _hole[k][1]); _js = max(range(len(_hole)), key=lambda k: _hole[k][1])
_c1 = [_hole[k % len(_hole)] for k in range(_jn, (_js if _js > _jn else _js + len(_hole)) + 1)]          # north -> south one way
_c2 = [_hole[k % len(_hole)] for k in range(_js, (_jn if _jn > _js else _jn + len(_hole)) + 1)]          # south -> north the other
_east, _west = (_c1, _c2[::-1]) if sum(q[0] for q in _c1) / len(_c1) > sum(q[0] for q in _c2) / len(_c2) else (_c2[::-1], _c1)
NE = 32
_arc = lambda sgn: [(sgn * FLAT_R * math.sin(math.pi * k / NE), -FLAT_R * 1.08 * math.cos(math.pi * k / NE)) for k in range(NE + 1)]   # north pole -> south pole
FLAT_HALVES = []
for sgn, chain_ in ((1, _east), (-1, _west)):
    P_ = _arc(sgn) + chain_[::-1]                   # (round the outside to the south, then up the coast to the north)
    if area2(P_) > 0: P_ = P_[::-1]
    FLAT_HALVES.append([[r4(x), r4(z)] for x, z in P_])
D.add("tidal flat", {"type": "prism", "plan": {"points": FLAT_HALVES[0]}, "height": .5, "walked": True, "at": [[0, -.5, 0, 0]]},
      about="the TIDAL FLAT of the bay: the grey sand (the tangue), the sea out at low tide")
D.add("tidal flat west", {"type": "prism", "plan": {"points": FLAT_HALVES[1]}, "height": .5, "walked": True, "at": [[0, -.5, 0, 0]]})
ESPL = [[r4(x), r4(z)] for x, z in F[456056694].outer]
if area2(ESPL) > 0: ESPL = ESPL[::-1]
D.add("ford", {"type": "prism", "plan": {"points": ESPL}, "height": .45, "walked": True, "at": [[0, -.05, 0, 0]]},
      about="the FORD (le gue): the paved apron at the island's foot, where the bridge lands -- under the sea at the high tides")
BR = chain([1128558075, 1201887791], (15.0, 216.0))
_cut = []
for a, b in zip(BR, BR[1:]):
    if not _cut: _cut.append(a)
    if math.hypot(*b) < FLAT_R - 6: _cut.append(b); continue
    lo, hi = 0.0, 1.0
    for _ in range(30):
        m = (lo + hi) / 2; q = (a[0] + (b[0] - a[0]) * m, a[1] + (b[1] - a[1]) * m)
        lo, hi = (m, hi) if math.hypot(*q) < FLAT_R - 6 else (lo, m)
    _cut.append((a[0] + (b[0] - a[0]) * lo, a[1] + (b[1] - a[1]) * lo)); break
BR = _cut
BL = Line(BR, False)
br_y = lambda s: .4 + 3.6 * max(0.0, min(1.0, s / 70.0, (BL.L - s) / 45.0))   # (down to the sand again where the flat ends)
BRW = 11.0
D.add("bridge deck", {"type": "sweep", "step": 12.0, "walked": True, "profile": [[-BRW / 2, -.7], [BRW / 2, -.7], [BRW / 2, 0], [-BRW / 2, 0]],
                      "path": [[r4(p[0]), r4(br_y(s)), r4(p[1])] for s, p in BL.piece_s(0.0, BL.L, 12.0)]},
      about="the BRIDGE (Dietmar Feichtinger, 2014): a long low deck on slender piles across the sand, the road and the timber walk")
D.add("bridge rails", {"type": "sweep", "step": 12.0, "profile": [[-BRW / 2, 0], [-BRW / 2 + .12, 0], [-BRW / 2 + .12, 1.1], [-BRW / 2, 1.1]],
                       "paths": [[[r4(p[0]), r4(br_y(s)), r4(p[1])] for s, p in BL.piece_s(0.0, BL.L, 12.0)],
                                 [[r4(p[0]), r4(br_y(s)), r4(p[1])] for s, p in BL.piece_s(0.0, BL.L, 12.0)][::-1]]},
      about="its railings, steel bars")
piles = {}
for k in range(1, int(BL.L // 12.5) + 1):
    s_ = k * 12.5; p = BL.at(s_); t_ = BL.tangent(s_); o = (t_[1], -t_[0]); h = round(br_y(s_) - .7 + .5, 1)
    for e in (-BRW / 2 + 1.2, BRW / 2 - 1.2):
        piles.setdefault(h, []).append([r4(p[0] + o[0] * e), -.5, r4(p[1] + o[1] * e), 0])
for k, (h, pl) in enumerate(sorted(piles.items())):
    D.add(f"bridge piles {k + 1}", {"type": "column", "radius": .22, "height": h, "sides": 6, "at": pl}, about="the piles, two to a bent" if k == 0 else None)

from kit import line_wall
from geom import along as g_along
ROUND = {"profile": "semicircular"}
GA, GB = RL.at(s_g - 2.9), RL.at(s_g + 2.9)
line_wall(D.add, "Porte de l'Avancee", GA, GB, 2.6, -.5, 10.0, [{"openings": [{"at": 0, "width": 3.2, "sill": 2.1, "springing": 4.9, "head": ROUND, "glass": False}]}],
          about="the PORTE DE L'AVANCEE (1530), the one way in from the sands")
RAMPS = [n for n in D.parts if n.startswith("ramparts") or n.startswith("Tour ") or n.startswith("merlons") or n.startswith("Porte de l'Avancee")]

# THE ENTRY: the Avancee's court, the PORTE DU BOULEVARD across the Boulevard, the PORTE DU ROY under the logis (the mairie)
# beside the Tour du Roi, its drawbridge; then the Grande Rue
def gate_wall(name, a, b, y0, h, t, through, w, hh, about=None):
    line_wall(D.add, name, a, b, t, y0, h, [{"openings": [{"at": r4(g_along(a, b, through)), "width": w, "sill": 0, "springing": r4(hh - w / 2), "head": ROUND, "glass": False}]}],
              about=about)
gate_wall("Porte du Boulevard", (20.6, 101.0), (21.6, 116.6), 2.0, 7.5, 2.2, (20.9, 106.0), 3.0, 4.2,
          about="the PORTE DU BOULEVARD across the second court")
gate_wall("Porte du Roy", (45.6, 100.5), (46.3, 113.8), 3.6, 9.0, 5.0, (45.9, 109.0), 3.2, 4.6,
          about="the PORTE DU ROY (15th c.), its portcullis' groove and its drawbridge, the King's lodging over it")
D.add("logis du Roy", {"type": "box", "width": 9.0, "length": 10.0, "height": 6.0, "at": [[47.6, 12.6, 108.4, r4(yaw_along(1.0, -.05))]]},
      about="the LOGIS DU ROY over the gate (the town hall now)")
D.add("logis du Roy roof", {"type": "roof", "form": "hip", "width": 10.0, "length": 9.4, "pitch": 52, "overhang": .3, "at": [[47.6, 18.6, 108.4, r4(yaw_along(1.0, -.05))]]})
D.add("drawbridge", {"type": "box", "width": 5.0, "length": 3.2, "height": .35, "walked": True, "at": [[41.0, 3.6, 109.0, 0]]},
      about="the drawbridge before the Porte du Roy")

# ================================================================ THE GRANDE RUE: its paving, its flights
def pad(name, pl, w, x0, x1, about=None):
    """a level walked slab (flags) beside a flight placed at pl [x, y, z, yaw]: its local x from x0 to x1 (the flight
    climbs local +x), across the flight's width (local z -w..0), its top at the flight's foot"""
    X, Y, Z, yaw = pl; c_, s2 = math.cos(yaw), math.sin(yaw); lx, lz = (x0 + x1) / 2, -w / 2
    D.add(name, {"type": "box", "width": r4(x1 - x0), "length": r4(w + .2), "height": .8, "walked": True,
                 "at": [[r4(X + lx * c_ + lz * s2), r4(Y - .8), r4(Z - lx * s2 + lz * c_), r4(yaw)]]}, about=about)


def strip_sweep(name, L, s0, s1, yf, w, about=None, step=3.0):
    D.add(name, {"type": "sweep", "step": step, "walked": True, "profile": [[r4(-w / 2), -1.2], [r4(w / 2), -1.2], [r4(w / 2), 0], [r4(-w / 2), 0]],
                 "path": [[r4(p[0]), r4(yf(s)), r4(p[1])] for s, p in L.piece_s(s0, s1, step)]}, about=about)


strip_sweep("grande rue", GL, 0.0, flights[0][0], gr_y, GRW,
            about="the GRANDE RUE: from the Porte du Roy along the Boulevard and up the east side, cobbled, between the houses")
for k, (s0, s1, n) in enumerate(flights):
    a, b = GL.at(s0), GL.at(s1); d = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
    x, z, yaw = flight_foot(a, d, GRW)
    D.add(f"grande rue steps {k + 1}", {"type": "flight", "steps": n, "run": r4(math.dist(a, b) / n), "top": r4(n * RISE), "width": GRW, "landing": 0,
                                         "railing": False, "at": [[r4(x), r4(gr_y(s0)), r4(z), r4(yaw)]]},
          about="its flights of granite steps, up to the abbey's stair" if k == 0 else None)
    pad(f"grande rue steps {k + 1} foot", [r4(x), r4(gr_y(s0)), r4(z), r4(yaw)], GRW, -2.2, 0.0)
    s_next = flights[k + 1][0] if k + 1 < len(flights) else GL.L
    if s_next - s1 > .3:
        strip_sweep(f"grande rue {k + 2}", GL, s1, s_next, gr_y, GRW)
EL_S = [EL.project(p)[0] for p in ENTRY]
ent_y = lambda s: float(np.interp(s, EL_S, ENTRY_Y))
strip_sweep("entry", EL, 0.0, EL.L, ent_y, 4.6, about="the way in: the Avancee's court and the Boulevard, to the drawbridge")

# THE OUTER GRAND DEGRE: from the Grande Rue's head up between its walls to the Chatelet -- flights and landings
GD_FL = 4
L_gd = GDL.L - 4.0
gd_n = max(4, round((ENT - GR_TOP) / .195))
GD_R = (ENT - GR_TOP) / gd_n
per = [gd_n // GD_FL + (1 if k < gd_n % GD_FL else 0) for k in range(GD_FL)]
seg = (L_gd - 2.2 * (GD_FL - 1)) / gd_n                 # (each tread's run)
s = 2.0; y = GR_TOP
for k, n in enumerate(per):
    a, b = GDL.at(s), GDL.at(s + n * seg); d = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
    x, z, yaw = flight_foot(a, d, 2.6)
    D.add(f"grand degre outer {k + 1}", {"type": "flight", "steps": n, "run": r4(math.dist(a, b) / n), "top": r4(n * GD_R), "width": 2.6, "landing": 2.2 if k + 1 < GD_FL else 1.8, "railing": False,
                                          "at": [[r4(x), r4(y), r4(z), r4(yaw)]]},
          about="the outer GRAND DEGRE: a hundred steps up from the Grande Rue between high walls to the Chatelet" if k == 0 else None)
    pad(f"grand degre outer {k + 1} foot", [r4(x), r4(y), r4(z), r4(yaw)], 2.6, -2.2, 0.0)
    # (its walls, both sides, stepped with the treads, 3.5 m over them; stopped short of the turn, where the next flight's
    #  landing is)
    Lw = n * seg + (2.2 if k + 1 < GD_FL else 1.8) - (2.4 if k + 1 < GD_FL else 0.0)
    c_, s2 = math.cos(yaw), math.sin(yaw)
    for side, lz in (("left", .6), ("right", -2.6 - .6)):
        for q in range(3):
            x0_, x1_ = Lw * q / 3, Lw * (q + 1) / 3
            wpt = lambda lx: (x + lx * c_ + lz * s2, z - lx * s2 + lz * c_)
            yb = min(gy(*wpt(lx)) for lx in np.linspace(x0_, x1_, 4)) - 1.5
            yt = y + min(n, x1_ / seg) * GD_R + 3.5
            m_ = wpt((x0_ + x1_) / 2)
            D.add(f"grand degre outer {k + 1} wall {side} {q + 1}", {"type": "box", "width": r4(x1_ - x0_ + .02), "length": 1.2, "height": r4(yt - yb),
                                                                    "at": [[r4(m_[0]), r4(yb), r4(m_[1]), r4(yaw)]]},
                  about="the walls the outer Grand Degre climbs between" if (k, side, q) == (0, "left", 0) else None)
    if k + 1 == GD_FL: pad("grand degre outer head", [r4(x), r4(y + n * GD_R), r4(z), r4(yaw)], 2.6, n * seg + 1.5, n * seg + 5.0)
    s += n * seg + 2.2; y += n * GD_R
strip_sweep("grand degre foot", GDL, 0.0, 2.0, lambda s: GR_TOP, 2.6)

# ================================================================ THE VILLAGE: its houses on their surveyed footprints
def obb(pts):
    """the smallest rectangle round an outline: (centre, unit along its long side, long, short) -- carcassonne.py's"""
    best = None
    for i in range(len(pts)):
        a, b = pts[i - 1], pts[i]; L = math.dist(a, b)
        if L < .5: continue
        ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        us = [p[0] * ux + p[1] * uz for p in pts]; vs = [-p[0] * uz + p[1] * ux for p in pts]
        A_ = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or A_ < best[0]:
            cu, cv_ = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
            best = (A_, (cu * ux - cv_ * uz, cu * uz + cv_ * ux), (ux, uz), max(us) - min(us), max(vs) - min(vs))
    _, c, u, l1, l2 = best
    if l2 > l1: u, l1, l2 = (-u[1], u[0]), l2, l1
    return c, u, l1, l2


ABBEY_IDS = {322437078, 4491648, 4491639, 322437049, 322437048, 322437000, 322437046, 322437071, 322436958, 949676058, 949661739,
             322436981, 322436984, 322437075}
SKIP_IDS = ABBEY_IDS | {41662496, 41663219, 41667871, 948965567, 41665123, 2832277, 2832278, 948229039, 41678316, 71128591, 71128580,
                        41676420}
rnd = random.Random(7)
FLIGHT_PTS = [(X + lx * math.cos(yw) + lz * math.sin(yw), Z - lx * math.sin(yw) + lz * math.cos(yw))
              for X, Y, Z, yw, w_, Lf, nm_ in PADS for lx in np.arange(-2.4, Lf + 2.0, .4) for lz in (.2, -w_ / 2, -w_ - .2)]
houses = {}; EXIST = []
walls_keep = [tw["world"] for tw in C.towers]
for f in S.features:
    t_ = f.tags
    if "building" not in t_ or not f.closed or f.id in SKIP_IDS or t_.get("man_made") == "tower" or f.area < 12: continue
    c, u, l1, l2 = obb(f.outer)
    if l2 < 2.8: continue
    if any(inside_poly(c, P) for P in walls_keep): continue
    if abs(GL.project(c)[1]) < GRW / 2 + 1.2: continue                        # (not over the street)
    lv = t_.get("building:levels")
    n = int(float(lv)) if lv and lv.replace(".", "").isdigit() else rnd.choice((2, 3, 3, 3, 4))
    w = max(4.0, min(12.0, 2 * round(l2 / 2))); L = max(w * .7, l1)
    corners = [(c[0] + u[0] * a * L / 2 - u[1] * b * w / 2, c[1] + u[1] * a * L / 2 + u[0] * b * w / 2) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    rect = [corners[0], corners[6], corners[8], corners[2]]
    if any(inside_poly(q, rect) for q in FLIGHT_PTS): continue                 # (nor on a flight up to a walk, nor its landing)
    ys = [gy(x, z) for x, z in corners]
    gs, gd = GL.project(c)
    street = gr_y(gs) if abs(gd) < 9 else None
    top = (street if street is not None else max(ys)) + n * 3.0 + .6
    base = min(ys) - 1.0
    H = next(h for h in (8, 11, 14, 17, 20, 24, 28, 34, 42, 60) if h >= top - base)   # (grouped by width and height: the rest sunk)
    kind = "timber" if rnd.random() < .16 else "render" if rnd.random() < .22 else "stone"
    a = (c[0] - u[0] * L / 2, c[1] - u[1] * L / 2); b = (c[0] + u[0] * L / 2, c[1] + u[1] * L / 2)
    houses.setdefault((kind, w, H), []).append((a, b, top - H, u)); EXIST.append(rect)

# THE STREET'S HOUSES: the survey's footprints leave the Grande Rue open on long stretches -- both its sides lined here with
# contiguous houses, three and four storeys over the street, 8 m deep, their fronts 0.4 m off its paving, from the Porte
# du Roy up its stepped part to the foot of the outer Grand Degre; and the slope between the village and the abbey's
# south-east foot built over the same way (the houses in rows along the street's way). Each kept clear of the ramparts,
# the towers, the stairs and their landings, the lanes from the street to the walls' flights, the abbey and Saint-Pierre,
# and the houses the survey has.
SP_P = F[41663219].outer
GATES = [((20.6, 101.0), (21.6, 116.6)), ((45.6, 100.5), (46.3, 113.8))]
LANES = []
for X, Y, Z, yw, w_, Lf, nm_ in PADS:
    q0 = (X - 1.2 * math.cos(yw) - w_ / 2 * math.sin(yw), Z + 1.2 * math.sin(yw) - w_ / 2 * math.cos(yw))
    q1 = GL.at(GL.project(q0)[0])
    if math.dist(q0, q1) < 60: LANES.append((q0, q1))
WHY = {}
def _no(k): WHY[k] = WHY.get(k, 0) + 1; return False                   # (why candidates were refused: printed)
def free_rect(rect, c):
    samp = list(rect) + [c] + [((rect[i][0] + rect[(i + 1) % 4][0]) / 2, (rect[i][1] + rect[(i + 1) % 4][1]) / 2) for i in range(4)]
    for q in samp:
        if RL.project(q)[1] > -1.8: return _no("walls")                                  # (inside the walls)
        if abs(GL.project(q)[1]) < GRW / 2 + .3 or abs(EL.project(q)[1]) < 2.8: return _no("street")
        if abs(GDL.project(q)[1]) < 3.6 or abs(GDL_IN.project(q)[1]) < 3.6: return _no("gd")
        if any(inside_poly(q, P) for P in walls_keep) or inside_poly(q, SP_P) or poly_dist(q, SP_P) < 1.0: return _no("tower/sp")
        if in_any(q[0], q[1], ABBEY_FOOT, 1.0) and any(inside_poly(q, P) or poly_dist(q, P) < 2.0 for P, b in ABBEY_FOOT): return _no("abbey")
        if any(seg_dist(q, a_, b_) < 3.0 for a_, b_ in GATES) or any(seg_dist(q, a_, b_) < 2.4 for a_, b_ in LANES): return _no("gate/lane")
        if rock_h(*q) > 44.0: return _no("high")
    if any(inside_poly(q, rect) for q in FLIGHT_PTS): return _no("flight")
    if any(inside_poly(c, R) or inside_poly(((R[0][0] + R[2][0]) / 2, (R[0][1] + R[2][1]) / 2), rect) for R in EXIST): return _no("exist")
    for a_, b_ in LANES:
        if any(inside_poly((a_[0] + (b_[0] - a_[0]) * t_, a_[1] + (b_[1] - a_[1]) * t_), rect) for t_ in np.linspace(0, 1, 25)): return _no("lane2")
    return True
def add_house(c, u, L, w, street_y, nfl):
    corners = [(c[0] + u[0] * a * L / 2 - u[1] * b * w / 2, c[1] + u[1] * a * L / 2 + u[0] * b * w / 2) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    rect = [corners[0], corners[6], corners[8], corners[2]]
    if not free_rect(rect, c): return False
    ys = [gy(x, z) for x, z in corners]
    top = (street_y if street_y is not None else max(ys)) + nfl * 3.0 + .6
    H = next(h for h in (8, 11, 14, 17, 20, 24, 28, 34, 42, 60) if h >= top - (min(ys) - 1.0))
    kind = "timber" if rnd.random() < .18 else "render" if rnd.random() < .2 else "stone"
    a = (c[0] - u[0] * L / 2, c[1] - u[1] * L / 2); b = (c[0] + u[0] * L / 2, c[1] + u[1] * L / 2)
    houses.setdefault((kind, int(w), H), []).append((a, b, top - H, u)); EXIST.append(rect)
    return True
n_street = 0
for side in (1, -1):
    s_ = 1.0
    while s_ < GL.L - 1.0:
        Lh = rnd.choice((5.0, 5.5, 6.0, 6.5, 7.0)); sm = min(GL.L - .5, s_ + Lh / 2)
        p, t2 = GL.at(sm), GL.tangent(sm); o = (-t2[1] * side, t2[0] * side)
        nf = rnd.choice((3, 3, 4))
        for dep in (8.0, 6.0, 4.0):                 # (shallower where the wall or the rock is close behind)
            c = (p[0] + o[0] * (GRW / 2 + .4 + dep / 2), p[1] + o[1] * (GRW / 2 + .4 + dep / 2))
            if add_house(c, t2, Lh, dep, gr_y(sm), nf): n_street += 1; break
        s_ += Lh
# (the slope behind, up to the abbey's south-east foot: houses on a 9 m grid, each turned to the street's way)
n_back = 0
for gx_ in np.arange(-12.0, 80.0, 9.0):
    for gz_ in np.arange(-40.0, 104.0, 9.0):
        c = (gx_ + rnd.uniform(-1.5, 1.5), gz_ + rnd.uniform(-1.5, 1.5))
        if in_any(c[0], c[1], GARDENS, 1.0) or rock_h(*c) > 42.0: continue
        t2 = GL.tangent(GL.project(c)[0])
        if add_house(c, t2, rnd.choice((6.0, 7.0, 8.0)), rnd.choice((6.0, 8.0)), None, rnd.choice((2, 3, 3))): n_back += 1
print("street houses", n_street, "behind", n_back, WHY)
HOUSE_PARTS = {"stone": [], "render": [], "timber": []}; HOUSE_ROOFS = []
for k, ((kind, w, H), lst) in enumerate(sorted(houses.items())):
    nm = f"houses {kind} {k + 1}"
    D.add(nm, {"type": "sweep", "step": 60, "profile": [[r4(-w / 2), 0], [r4(w / 2), 0], [r4(w / 2), H], [r4(-w / 2), H]],
               "paths": [[[r4(a[0]), r4(y0), r4(a[1])], [r4(b[0]), r4(y0), r4(b[1])]] for a, b, y0, u in lst]},
          about="the VILLAGE's houses on their surveyed footprints: granite, some rendered, some half-timbered, three and four storeys over the lanes" if k == 0 else None)
    HOUSE_PARTS[kind].append(nm)
    rr = w / 2 + .3; rh = r4(rr * math.tan(math.radians(50)))
    # (`cantilever`: a sweep down several houses is one part, its centre of mass between them -- each roof sits on its walls)
    D.add(f"house roofs {k + 1}", {"type": "sweep", "step": 60, "cantilever": True, "profile": [[r4(-rr), H], [r4(rr), H], [0, r4(H + rh)]],
                                   "paths": [[[r4(a[0] - u[0] * .3), r4(y0), r4(a[1] - u[1] * .3)], [r4(b[0] + u[0] * .3), r4(y0), r4(b[1] + u[1] * .3)]] for a, b, y0, u in lst]},
          about="their steep slate roofs" if k == 0 else None)
    HOUSE_ROOFS.append(f"house roofs {k + 1}")
print("houses", sum(len(v) for v in houses.values()), "groups", len(houses))

# THE PARISH CHURCH OF SAINT-PIERRE (15th-16th c.) beside the Grande Rue: a granite nave, its squat belfry
f = F[41663219]; c, u, l1, l2 = obb(f.outer)
ys = [gy(c[0] + u[0] * a * l1 / 2 - u[1] * b * l2 / 2, c[1] + u[1] * a * l1 / 2 + u[0] * b * l2 / 2) for a in (-1, 1) for b in (-1, 1)]
SPY = max(ys); yawP = r4(yaw_along(*u))
D.add("saint-pierre", {"type": "box", "width": r4(l1), "length": r4(l2 - .4), "height": r4(SPY + 8.5 - (min(ys) - 2)), "at": [[r4(c[0]), r4(min(ys) - 2), r4(c[1]), yawP]]},
      about="the parish church of SAINT-PIERRE: its granite nave beside the Grande Rue")
D.add("saint-pierre roof", {"type": "roof", "form": "gable", "width": r4(l2), "length": r4(l1 + .4), "pitch": 52, "overhang": .3, "at": [[r4(c[0]), r4(SPY + 8.5), r4(c[1]), r4(yawP + math.pi / 2)]]})
tc = (c[0] - u[0] * (l1 / 2 - 2.6), c[1] - u[1] * (l1 / 2 - 2.6))
D.add("saint-pierre belfry", {"type": "box", "width": 5.2, "length": 5.2, "height": r4(SPY + 15.0 - (min(ys) - 2)), "at": [[r4(tc[0]), r4(min(ys) - 2), r4(tc[1]), yawP]]},
      about="its belfry")
D.add("saint-pierre belfry roof", {"type": "pinnacle", "w": 5.8, "h": .4, "s": 5.5, "sides": 4, "at": [[r4(tc[0]), r4(SPY + 15.0), r4(tc[1]), yawP]]})

# THE CHAPEL OF SAINT-AUBERT on its rock off the north-west shore
f = F[41662496]; c, u, l1, l2 = obb(f.outer); yawA = r4(yaw_along(*u))
D.add("saint-aubert rock", {"type": "prism", "plan": {"points": ell(r4(l1 / 2 + 3.5), r4(l2 / 2 + 3.0), 12, c[0], c[1])}, "height": 4.5, "batter": {"out": 1.6},
                            "at": [[0, -.5, 0, 0]]}, about="the boulder of granite the chapel stands on")
D.add("saint-aubert", {"type": "box", "width": r4(l1), "length": r4(l2), "height": 4.2, "at": [[r4(c[0]), 4.0, r4(c[1]), yawA]]},
      about="the CHAPEL OF SAINT-AUBERT (15th c.), the bishop who founded the abbey, on its rock over the sands")
D.add("saint-aubert roof", {"type": "roof", "form": "gable", "width": r4(l2 + .4), "length": r4(l1 + .4), "pitch": 48, "overhang": .2, "at": [[r4(c[0]), 8.2, r4(c[1]), r4(yawA + math.pi / 2)]]})

# THE WOOD on the north slope (OSM natural=wood): oak, ash and sycamore, off the bare rock
trees = []
rt = random.Random(5)
for fid in (2832269, 537969283):
    P = F[fid].outer
    xs = [p[0] for p in P]; zs = [p[1] for p in P]
    for x in np.arange(min(xs), max(xs), 10.0):
        for z in np.arange(min(zs), max(zs), 10.0):
            q = (x + rt.uniform(-3.5, 3.5), z + rt.uniform(-3.5, 3.5))
            if not inside_poly(q, P) or not on_island(*q) or ISL.rock(q[0], q[1], 1.5) or poly_dist(q, NWALL, False) < 4: continue
            trees.append((r4(q[0]), r4(gy(*q) - .3), r4(q[1])))
plant(D, "broadleaf", trees, name="wood", about="the WOOD on the north slope: oak, ash and sycamore")
print("trees", len(trees))

# ================================================================ THE ABBEY (its own axis: u along the church to the east, v to the south)
from brickgothic import ccw
from revival import facade, corbel_turret, polygon
from statuary import statue
AX = math.radians(-18.7)                            # (the church's axis, from its surveyed outline: 18.7 degrees north of east)
UX, UZ = math.cos(AX), math.sin(AX)
YU = yaw_along(UX, UZ)                              # (a part's local +x along u, its +z along v)
Wp = lambda u, v: (u * UX - v * UZ, u * UZ + v * UX)
UVp = lambda p: (p[0] * UX + p[1] * UZ, -p[0] * UZ + p[1] * UX)
at_uv = lambda u, y, v, dy=0.0: [r4(Wp(u, v)[0]), r4(y), r4(Wp(u, v)[1]), r4(YU + dy)]
rect_uv = lambda u0, u1, v0, v1: [Wp(u0, v0), Wp(u1, v0), Wp(u1, v1), Wp(u0, v1)]
pts_ = lambda P: [[r4(x), r4(z)] for x, z in P]
ABBEY = []


def AA(name, d, about=None):
    ABBEY.append(name); return D.add(name, d, about=about)


def encl(name, P, y0, H, splits, per_face, t=1.2, about=None, **kw):
    P = ccw(P)
    AA(name, {"type": "enclosure", "plan": {"points": pts_(P)}, "thickness": t, "height": r4(H), "glass": True, "interior": True, "courses": True,
              "faces": facade(P, splits, per_face), "at": [[0, r4(y0), 0, 0]], **kw}, about=about)
    return P


def prism(name, P, y0, h, about=None, **kw):
    AA(name, {"type": "prism", "plan": {"points": pts_(ccw(P))}, "height": r4(h), "at": [[0, r4(y0), 0, 0]], **kw}, about=about)


def roof_uv(name, u0, u1, v0, v1, y, pitch=52, form="gable", along_u=True, overhang=.3, about=None):
    w, L = (v1 - v0, u1 - u0) if along_u else (u1 - u0, v1 - v0)
    AA(name, {"type": "roof", "form": form, "width": r4(w), "length": r4(L), "pitch": pitch, "overhang": overhang,
              "at": [at_uv((u0 + u1) / 2, y, (v0 + v1) / 2, math.pi / 2 if along_u else 0.0)]}, about=about)   # (a roof's width is its local x)


def ground_min(P, pad=0.0):
    """the lowest ground under the outline P (its corners, its edges every 2 m, a 3 m grid inside) less 1.5 m: a wall set
    down to it rises out of the rock wherever the rock falls away under it"""
    P = [tuple(p) for p in P]; pts = list(P)
    for a, b in zip(P, P[1:] + P[:1]):
        n = max(1, int(math.dist(a, b) // 2.0))
        pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n)]
    xs = [p[0] for p in P]; zs = [p[1] for p in P]
    pts += [(x, z) for x in np.arange(min(xs) + 1.5, max(xs), 3.0) for z in np.arange(min(zs) + 1.5, max(zs), 3.0) if inside_poly((x, z), P)]
    return min(gy(x, z) for x, z in pts) - 1.5


def win(at, w, sill, spr, head=None, glass=True, **kw):
    return {"at": r4(at), "width": r4(w), "sill": r4(sill), "springing": r4(spr), "head": head or {"profile": "pointed", "spread": .9}, "glass": glass, **kw}


def row(L, every, w, sill, spr, end=2.0, clear=(), **kw):
    """windows every `every` along a face L long, none within `end` of a corner nor over a door in `clear` [(at, width)]"""
    k = max(0, int((L - 2 * end) // every) + 1)
    return [win(a, w, sill, spr, **kw) for a in [(j - (k - 1) / 2) * every for j in range(k)]
            if not any(abs(a - c0) < (w + cw) / 2 + .6 for c0, cw in clear)]


def doors_then(doors, L, every, w, sill, spr, end=2.0, **kw):
    """a face's door openings and its windows kept clear of them"""
    doors = [(max(-L / 2 + dw / 2 + .5, min(L / 2 - dw / 2 - .5, a)), dw, dh) for a, dw, dh in doors]
    return [win(a, dw, 0, dh, {"profile": "semicircular"}, glass=False) for a, dw, dh in doors] + \
        row(L, every, w, sill, spr, end=end, clear=[(a, dw) for a, dw, _ in doors], **kw)


# ---- THE CHURCH: one `basilica` -- the Romanesque nave of four bays (round arches, no flyers, a Lombard band), the crossing
# with the transept's arms, the Flamboyant choir of three bays and its five-sided apse round the ambulatory, on flying
# buttresses (the nave's three west bays are gone since 1776: the west terrace stands where they were)
VC = -3.1                                           # (the nave's middle line)
WEST_U, BAYS, BAYL = -33.4, 8, 6.0
CU = WEST_U + BAYS * BAYL / 2
yaw_b = math.atan2(-UX, -UZ)                         # (the basilica's own -z, its apse, along u)
cx, cz = Wp(CU, VC)
AA("church", {"type": "basilica", "bays": BAYS, "bayLen": BAYL, "naveW": 9.0, "aisleW": 4.4, "aisles": 1, "flyerStages": 1, "t": 1.4, "aisleT": 1.3,
              "apse": 5, "spring": 6.6, "pierR": .9, "shaft": .22, "clerSpring": 3.0, "pitch": 50, "aislePitch": 22, "aisleWin": 1.8, "aisleSill": 3.6,
              "arcadeRise": 1.9, "transept": [4, 4], "arm": 9.0, "transeptT": 1.6, "skipButtress": [[0, 4]], "lombard": True, "tracery": False,
              "aisleDoors": [{"bay": 2, "x": -1, "w": 1.8, "h": 3.2}, {"bay": 1, "x": 1, "w": 1.8, "h": 3.2}],
              "pinnacleKinds": [{"h": 1.8, "s": 3.2, "gablets": .5, "crockets": 2}],
              "at": [[r4(cx), CY, r4(cz), r4(yaw_b)]]},
   about="the abbey CHURCH (1023-1084; the choir 1446-1521) on the summit: the Romanesque nave's round arcades, the crossing, the transept, "
         "the Flamboyant Gothic choir round its ambulatory, propped by flying buttresses and pinnacles")
WALLTOP = 21.83                                     # (the basilica's wall-head over its floor: gothic.js basilicaLevels for these measures)
CH_TOP = r4(CY + WALLTOP + .8)                      # (the crossing tower's foot: on a slab over the four arms' wall-heads)
# its WEST FRONT (1780, after the fire: the three west bays pulled down), on the terrace
fa, fb = Wp(WEST_U - .9, VC - 9.6), Wp(WEST_U - .9, VC + 9.6)
from kit import line_wall
line_wall(AA, "west front foot", fb, fa, 2.4, r4(CY - 14), 14.0, [{"openings": []}], about="its foot, down on the rock where the terrace ends")
line_wall(AA, "west front", fb, fa, 1.8, CY, 13.0, [{"openings": [{"at": 0, "width": 2.6, "sill": 0, "springing": 3.8, "head": {"profile": "semicircular"}, "glass": False},
                                                                 {"at": -5.6, "width": 1.4, "sill": 5.0, "springing": 8.6, "head": {"profile": "semicircular"}},
                                                                 {"at": 5.6, "width": 1.4, "sill": 5.0, "springing": 8.6, "head": {"profile": "semicircular"}}]}],
          about="the classical WEST FRONT of 1780, closing the shortened nave over the west terrace")
ga, gb = Wp(WEST_U - .9, VC - 5.4), Wp(WEST_U - .9, VC + 5.4)
line_wall(AA, "west front upper", gb, ga, 1.8, CY + 13.0, r4(CH_TOP - CY - 13.0), [{"openings": [{"at": 0, "width": 2.0, "sill": 2.0, "springing": 6.0, "head": {"profile": "semicircular"}}]}])
AA("west gable", {"type": "screen", "outline": [[-5.6, 0], [5.6, 0], [0, 6.6]], "t": 1.0, "at": [at_uv(WEST_U - .5, CH_TOP, VC, -math.pi / 2)]},
   about="its pediment")

# ---- THE CROSSING TOWER, the SPIRE (Petitgrand, 1897) and SAINT MICHAEL (Fremiet): the tower's head at 121.6 m, the spire 32 m
TX_U = WEST_U + 4.5 * BAYL
TB = r4(121.6 - DY)
# (Fremiet's archangel 4.5 m to the sword's point: the "aloft" figure 1.78 m x scale, its raised hand ~1.22 of that, the
#  arming sword ~0.85 over the hand -- 3.02 x scale; scale 1.5 puts the point at TIP, 157.1 m NGF)
SM_SCALE = 1.5; SM_FEET = r4(TIP - 3.02 * SM_SCALE)
tx, tz = Wp(TX_U, VC)
AA("crossing tower base", {"type": "box", "width": 11.8, "length": 11.8, "height": .8, "at": [[r4(tx), r4(CY + WALLTOP), r4(tz), r4(YU)]]},
   about="the crossing's slab over the four arms' wall-heads, the tower's floor")
from neogothic import gothic_tower
from kit import comp as kcomp
gothic_tower(AA, kcomp, "crossing tower", tx, tz, CH_TOP, [
    ({"W": 9.4, "H": r4(TB - CH_TOP), "t": 1.1, "low": r4((TB - CH_TOP) * .42), "wins": 2, "winW": 1.5, "winGap": 1.6, "glazed": 0, "lights": 0,
      "bw": 1.1, "bd": .8, "pinH": 2.2, "pinS": 4.2}, ["walls", "buttresses", "corner pinnacles", "parapet", "slab"])],
    spire={"sides": 8, "R": 3.9, "rise": r4(SM_FEET + .2 - TB), "build": ["spire", "ribs", "gables", "pinnacles"]}, yaw=r4(YU),
    about="the CROSSING TOWER: its belfry of tall paired lancets (1897), corner pinnacles and balustrade")
AA("saint michael", statue((tx, SM_FEET, tz), kind="man", pose="aloft", style="roman", stone="gold", scale=SM_SCALE, wings="raised", seed=7,
                           face=r4(YU), hold={"R": "items/weapons/arming-sword"}),
   about="SAINT MICHAEL (Emmanuel Fremiet, 1897), 4.5 m of gilded copper to his raised sword's point -- 157 m over the sea")

# ---- THE WEST TERRACE, the substructure under it and round it, the Saut-Gaultier
SUBW = [UVp(p) for p in F[322436958].outer]
sub_w = [p for p in F[322436958].outer]
prism("west substructure", sub_w, r4(ground_min(sub_w[::4])), r4(CY - 9.0 - ground_min(sub_w[::4])), batter={"out": 1.2},
      about="the abbey's west SUBSTRUCTURE: the crypts and the halls under the old nave, on the rock's crest")
# (its long walls down the rock buttressed, as the west front's foundations are, every 6 m)
from revival import faces as r_faces
kb = 0
for m, e, n, L in r_faces(ccw(simplify(sub_w, .8, True))):
    if L < 7.0 or n[0] * UX + n[1] * UZ > .3: continue          # (not on its east side, against the crypts)
    k_ = int((L - 3.0) // 6.0)
    for j in range(k_):
        a_ = (j - (k_ - 1) / 2) * 6.0
        px, pz = m[0] + e[0] * a_ + n[0] * .9, m[1] + e[1] * a_ + n[1] * .9
        yb = min(gy(px + n[0] * dd, pz + n[1] * dd) for dd in (-.9, 0, .9)) - 1.5
        if CY - 10.5 - yb < 4.0: continue
        kb += 1
        AA(f"west substructure buttress {kb}", {"type": "prism", "plan": {"rect": [1.6, 1.8]}, "height": r4(CY - 10.5 - yb), "batter": {"out": .5},
                                                 "at": [[r4(px), r4(yb), r4(pz), r4(yaw_along(*e))]]},
           about="the buttresses down the west substructure's walls" if kb == 1 else None)
TER = [tuple(p) for p in F[949676078].outer]
prism("west terrace", TER, r4(CY - 9.0), 9.0, walked=True, about="the WEST TERRACE (the Grande Terrasse de l'Ouest), where the nave's three west bays stood, over the bay")
TL = rect_uv(-36.5, -24.0, 7.6, 14.0)
prism("terrace link", TL, r4(ground_min(TL)), r4(CY - ground_min(TL)), walked=True, about="the walk from the Saut-Gaultier along the church's south side to the west terrace")
SG = [tuple(p) for p in F[949661737].outer]
SGY = CY
prism("saut-gaultier", SG, r4(ground_min(SG)), r4(SGY - ground_min(SG)), walked=True, about="the SAUT-GAULTIER platform at the Grand Degre's head")

# ---- THE ENTRANCE: the CHATELET (1393) at the head of the outer stair, its two corbelled turrets over the gate; BELLE-CHAISE
# (1257), the guard hall behind it, where the inner Grand Degre begins; the TOUR PERRINE
from revival import face_toward, along as f_along
def obb_uv(fid):
    c, u_, l1, l2 = obb(F[fid].outer); return c, u_, l1, l2
c, u_, l1, l2 = obb_uv(322437046)                   # the Chatelet
CH_P = [(c[0] + u_[0] * a * l1 / 2 - u_[1] * b * l2 / 2, c[1] + u_[1] * a * l1 / 2 + u_[0] * b * l2 / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
GD_TOP = GD_OUT[-1]; CHC = c
nN = face_toward(ccw(CH_P), (0.0, -1.0)); nS = face_toward(ccw(CH_P), (0.0, 1.0))
CHH = 17.0
encl("chatelet", CH_P, ENT, CHH, [5.0], lambda i, m, e, n, L: (
    doors_then([(f_along(ccw(CH_P), i, GD_TOP) if i == nN else 0.0, 2.6, 2.1)], L, 9.0, .9, 3.0, 4.0) if i in (nN, nS) else [],
    row(L, 3.0, .9, 4.0, 6.0, end=1.4, head={"profile": "flat"}) if i == nN else []), t=1.4,
    about="the CHATELET (1393): the abbey's gatehouse, its gate between two corbelled turrets, the steep 'Gouffre' stair inside")
AA("chatelet floor", {"type": "prism", "plan": {"points": pts_(ccw(CH_P))}, "height": r4(ENT - ground_min(CH_P)), "walked": True, "at": [[0, r4(ground_min(CH_P)), 0, 0]]})
fN = ccw(CH_P); i0 = nN; a_, b_ = fN[i0], fN[(i0 + 1) % 4]
turr = [(a_[0] + (b_[0] - a_[0]) * k, ENT + 6.5, a_[1] + (b_[1] - a_[1]) * k) for k in (.12, .88)]
nrm = (-(b_[1] - a_[1]), b_[0] - a_[0]); nl = math.hypot(*nrm); nrm = (nrm[0] / nl, nrm[1] / nl)
if nrm[0] * (a_[0] - c[0]) + nrm[1] * (a_[1] - c[1]) < 0: nrm = (-nrm[0], -nrm[1])
turr = [[r4(x + nrm[0] * 1.0), r4(y), r4(z + nrm[1] * 1.0)] for x, y, z in turr]
for n_ in corbel_turret(AA, "chatelet turrets", turr, 1.7, CHH - 6.5 + 1.0, 4.2, sides=10, about="its two round turrets, corbelled out over the gate"):
    pass
AA("chatelet roof", {"type": "roof", "form": "hip", "width": r4(l2 + .6), "length": r4(l1 + .6), "pitch": 50, "overhang": .3,
                     "at": [[r4(c[0]), r4(ENT + CHH), r4(c[1]), r4(yaw_along(*u_) + math.pi / 2)]]})
# Belle-Chaise: the guard hall (the Salle des Gardes), its floor the gate's
c, u_, l1, l2 = obb_uv(322437000)
BC_P = [(c[0] + u_[0] * a * l1 / 2 - u_[1] * b * l2 / 2, c[1] + u_[1] * a * l1 / 2 + u_[0] * b * l2 / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
BCH = 15.0
bcN = face_toward(ccw(BC_P), (0.0, -1.0)); bcW = face_toward(ccw(BC_P), (-UX, -UZ))
# (where the stair leaves the hall: its course crossing the hall's west face)
def cross_face(P, i, path):
    a, b = P[i], P[(i + 1) % len(P)]
    for p, q in zip(path, path[1:]):
        d1 = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]); d2 = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
        if d1 * d2 < 0:
            t_ = d1 / (d1 - d2); return (p[0] + (q[0] - p[0]) * t_, p[1] + (q[1] - p[1]) * t_)
    return None
BCC = ccw(BC_P)
xs = {i: cross_face(BCC, i, GDI) for i in range(4)}           # (where the stair leaves the hall: a tall arch there)
encl("belle-chaise", BC_P, r4(ground_min(BC_P)), r4(ENT + BCH - ground_min(BC_P)), [r4(ENT - ground_min(BC_P))], lambda i, m, e, n, L: (
    [],
    doors_then(([(f_along(BCC, i, xs[i]), 3.8, 6.0)] if xs[i] else []) + ([(f_along(BCC, i, CHC), 2.6, 2.1)] if i == bcN else []),
               L, 4.2, 1.6, 6.5, 10.5, end=2.5, head={"profile": "pointed", "spread": .8})), t=1.4,
    about="BELLE-CHAISE (1257): the guard hall, where the inner Grand Degre begins, its tall windows over it")
AA("belle-chaise floor", {"type": "prism", "plan": {"points": pts_(ccw(BC_P))}, "height": r4(ENT - ground_min(BC_P)), "walked": True,
                          "at": [[0, r4(ground_min(BC_P)), 0, 0]]})
AA("belle-chaise roof", {"type": "roof", "form": "gable", "width": r4(l2 + .6), "length": r4(l1 + .6), "pitch": 52, "overhang": .3,
                         "at": [[r4(c[0]), r4(ENT + BCH), r4(c[1]), r4(yaw_along(*u_) + math.pi / 2)]]})
c, u_, l1, l2 = obb_uv(322437071)
AA("tour perrine", {"type": "box", "width": r4(l1), "length": r4(l2), "height": r4(CY + 8.0 - ground_min(F[322437071].outer[::3])),
                    "at": [[r4(c[0]), r4(ground_min(F[322437071].outer[::3])), r4(c[1]), r4(yaw_along(*u_))]]},
   about="the TOUR PERRINE, the abbot's square tower over the entrance")
AA("tour perrine roof", {"type": "pinnacle", "w": r4(max(l1, l2) + .4), "h": .4, "s": 5.0, "sides": 4, "at": [[r4(c[0]), r4(CY + 8.0), r4(c[1]), r4(yaw_along(*u_))]]})

# ---- THE INNER GRAND DEGRE: from the guard hall up between the church's choir and the Logis, under the bridges, to the
# Saut-Gaultier (90 steps and more: ENT to the platform)
from stairs import flights_along
GDF = flights_along(GDI, ENT, SGY, 2.8, rise=.18, landing=2.4)
for k, (pl, n, run, rise, land) in enumerate(GDF):
    AA(f"grand degre {k + 1}", {"type": "flight", "steps": n, "run": run, "top": r4(n * rise), "width": 2.8, "landing": land, "railing": False,
                                 "at": [pl]}, about="the GRAND DEGRE: the abbey's great stair, climbing between walls from the guard hall to the Saut-Gaultier" if k == 0 else None)
    if k: pad(f"grand degre {k + 1} foot", pl, 2.8, -2.3, 0.0); ABBEY.append(f"grand degre {k + 1} foot")
    last = (pl, n, run, rise, land)
pl, n, run, rise, land = last
pad("grand degre head", [pl[0], r4(pl[1] + n * rise), pl[2], pl[3]], 2.8, n * run + land - .2, n * run + land + 3.5); ABBEY.append("grand degre head")
# (the wall along its north side, the church's substructure; the Logis' own wall on the south -- a canyon of granite):
#  a length a flight, its top 3.4 m over the treads, stopped short of the turn (the next flight's landing)
for k, (pl, n, run, rise, land) in enumerate(GDF):
    X, Y, Z, yaw = pl; c_, s2 = math.cos(yaw), math.sin(yaw); Lw = n * run + land - 2.4
    if Lw < 1.0: continue
    w_ = lambda lx, lz: (X + lx * c_ + lz * s2, Z - lx * s2 + lz * c_)
    yb = min(gy(*w_(lx, lz)) for lx in np.linspace(0, Lw, 5) for lz in (.05, 1.45)) - 1.5
    m = w_(Lw / 2, .75)
    AA(f"grand degre wall {k + 1}", {"type": "box", "width": r4(Lw), "length": 1.4, "height": r4(Y + n * rise + 3.4 - yb), "at": [[r4(m[0]), r4(yb), r4(m[1]), r4(yaw)]]},
       about="the stair's high north wall, a canyon of granite with the Logis" if k == 0 else None)

# ---- LA MERVEILLE (1211-28) on the north face: two ranges of three storeys -- on the east the almonry, the guests' hall and
# the REFECTORY; on the west the cellar, the KNIGHTS' HALL and the CLOISTER on top -- fifteen buttresses down the north front
L1, L2 = 46.0, 59.5                                 # (the storeys' floors over the sand -- estimated)
MV_E = [(4.4, -45.2), (44.0, -37.2), (44.0, -24.0), (4.4, -24.0)]          # (uv: the east range, its north front 1.6 m out past the west range's)
MV_W = [(-27.0, -46.6), (4.4, -43.6), (4.4, -23.5), (-27.0, -23.5)]        # (uv: the west range under the cloister)
PE = [Wp(*q) for q in MV_E]; PW_ = [Wp(*q) for q in MV_W]
yE0, yW0 = ground_min(PE), ground_min(PW_)
EAVE_E = r4(CY + 11.0)
def merv_face(kind):
    """the Merveille's windows storey by storey: under the first floor blind; the almonry's and the cellar's slits; the
    guests' hall's and the Knights' Hall's tall paired lancets; the refectory's close row of narrow lancets"""
    def paired(L, every, w, sill, spr, end):
        out = []
        for c0 in [(j - (max(0, int((L - 2 * end) // every)) ) / 2) * every for j in range(max(0, int((L - 2 * end) // every)) + 1)]:
            out += [win(c0 - (w / 2 + .3), w, sill, spr, {"profile": "pointed", "spread": .8}), win(c0 + (w / 2 + .3), w, sill, spr, {"profile": "pointed", "spread": .8})]
        return out
    def f(i, m, e, n, L):
        north = n[0] * (-UZ) + n[1] * UX < -.6          # (the north front: its normal against v)
        west_or_east = abs(n[0] * UX + n[1] * UZ) > .6
        seen = north or west_or_east
        out = [[]]                                       # (the base, under the first floor: blind)
        out.append(row(L, 3.2, .35, 3.5, 6.0, end=2.0, head={"profile": "flat"}) if seen else [])
        if kind == "east":
            out.append(paired(L, 5.2, .9, 2.6, 9.6, 3.0) if seen else [])
            out.append(row(L, 1.55, .55, 2.5, 8.0, end=2.2, head={"profile": "pointed", "spread": .9}) if north else
                       row(L, 3.0, 1.0, 2.5, 7.5, end=2.5) if west_or_east else [])
        else:
            out.append(paired(L, 5.6, 1.0, 3.0, 10.0, 3.0) if seen else [])
        return out
    return f


encl("merveille east", PE, r4(yE0), r4(EAVE_E - yE0), [r4(L1 - yE0), r4(L2 - L1), r4(CY - L2)], merv_face("east"), t=1.8,
     about="LA MERVEILLE, the east range: the almonry, over it the guests' hall, on top the refectory lit by its row of narrow lancets")
encl("merveille west", PW_, r4(yW0), r4(CY - yW0), [r4(L1 - yW0), r4(L2 - L1)], merv_face("west"), t=1.8,
     about="the west range: the cellar, the Knights' Hall (the scriptorium) over it, the cloister on its roof")
roof_uv("refectory roof", 3.6, 44.8, -44.4, -23.2, EAVE_E, pitch=55, about="the refectory's high slate roof")
# (the buttresses: fifteen down the north front)
bx = []
for P_, k in ((MV_W, 6), (MV_E, 9)):
    (u0, v0), (u1, v1) = P_[0], P_[1]
    for j in range(k):
        f_ = (j + .5) / k; uu, vv = u0 + (u1 - u0) * f_, v0 + (v1 - v0) * f_ - .9
        yb = gy(*Wp(uu, vv - .9)) - 1.5
        bx.append((uu, vv, yb))
for j, (uu, vv, yb) in enumerate(bx):
    top = (EAVE_E - 2.0) if uu > 4.4 else (CY + 3.0)
    AA(f"merveille buttress {j + 1}", {"type": "prism", "plan": {"rect": [1.8, 2.0]}, "height": r4(top - yb), "batter": {"out": .5},
                                         "at": [at_uv(uu, r4(yb), vv)]}, about="the Merveille's buttresses, fifteen down the north front" if j == 0 else None)
# (the stair turret at the two ranges' meeting on the north front, rising over both: the break between them)
AA("merveille turret", {"type": "prism", "plan": {"rect": [3.6, 3.6]}, "height": r4(EAVE_E + 4.0 - (gy(*Wp(4.4, -46.6)) - 1.5)),
                        "at": [at_uv(4.4, r4(gy(*Wp(4.4, -46.6)) - 1.5), -45.6)]},
   about="the turret where the Merveille's two ranges meet, its stair up the three storeys")
AA("merveille turret roof", {"type": "pinnacle", "w": 4.0, "h": .4, "s": 4.5, "sides": 4, "at": [at_uv(4.4, EAVE_E + 4.0, -45.6)]})
# (the link along the south of the east range: a lower range against the choir's north side, its roof walked as a terrace)
MV_L = [Wp(*q) for q in ((4.4, -24.0), (40.0, -24.0), (40.0, -17.4), (4.4, -17.4))]
prism("merveille link", MV_L, r4(ground_min(MV_L)), r4(CY - 4.0 - ground_min(MV_L)), about="the lower range between the Merveille and the choir")
roof_uv("merveille link roof", 4.4, 40.0, -24.0, -17.4, CY - 4.0, pitch=30, form="hip", about="its roof")

# ---- THE CLOISTER (1228) on the west range's roof: the garth, the galleries' two staggered rows of slender colonnettes, the
# carved arcade over them, the lean-to roofs; the door from the nave's north aisle across the terrace between
GU0, GU1, GV0, GV1 = -22.6, -.2, -41.6, -27.6      # (uv: the garth)
CL_OUT = (-27.0, 4.4, -46.6, -23.5)
AA("cloister floor", {"type": "box", "width": r4(CL_OUT[1] - CL_OUT[0] - 3.0), "length": r4(CL_OUT[3] - CL_OUT[2] - 2.4), "height": .4, "walked": True,
                      "at": [at_uv((CL_OUT[0] + CL_OUT[1]) / 2, r4(CY - .4), (CL_OUT[2] + CL_OUT[3]) / 2)]})
AA("cloister garth", {"type": "box", "width": r4(GU1 - GU0), "length": r4(GV1 - GV0), "height": .3,
                      "at": [at_uv((GU0 + GU1) / 2, CY, (GV0 + GV1) / 2)]}, about="the cloister's GARTH, a garden of box and herbs")
cols = []
for (ua, va), (ub, vb) in (((GU0, GV0), (GU1, GV0)), ((GU1, GV0), (GU1, GV1)), ((GU1, GV1), (GU0, GV1)), ((GU0, GV1), (GU0, GV0))):
    L = math.dist((ua, va), (ub, vb)); n = int(L / 1.35)
    nu, nv = (vb - va) / L, -(ub - ua) / L                  # (outward from the garth: to the gallery)
    if nu * ((ua + ub) / 2 - (GU0 + GU1) / 2) + nv * ((va + vb) / 2 - (GV0 + GV1) / 2) < 0: nu, nv = -nu, -nv
    for k in range(n + 1):
        f_ = k / n; uu, vv = ua + (ub - ua) * f_, va + (vb - va) * f_
        cols.append(at_uv(uu + nu * .25, CY, vv + nv * .25))
        if k < n:
            f2 = (k + .5) / n; cols.append(at_uv(ua + (ub - ua) * f2 + nu * 1.15, CY, va + (vb - va) * f2 + nv * 1.15))
AA("cloister colonnettes", {"type": "column", "radius": .1, "height": 2.2, "sides": 8, "at": cols},
   about="the cloister's colonnettes: two rows, staggered, so the arcade seems to move as one walks")
# the ARCADE over them: small pointed arches springing from the colonnettes, the spandrels' wall between -- one wall a
# side over both rows (1.4 m through), an arch between each pair of the inner row's colonnettes
for k, ((ua, va), (ub, vb), (c0, c1)) in enumerate((((GU0 - .5, GV0 - .25), (GU1 + .5, GV0 - .25), (GU0, GU1)),
                                                     ((GU0 - .5, GV1 + .25), (GU1 + .5, GV1 + .25), (GU0, GU1)),
                                                     ((GU0 - .25, GV0 + .02), (GU0 - .25, GV1 - .02), (GV0, GV1)),
                                                     ((GU1 + .25, GV0 + .02), (GU1 + .25, GV1 - .02), (GV0, GV1)))):
    Lc = c1 - c0; n = int(Lc / 1.35); pitch = Lc / n; mid = (c0 + c1) / 2
    ops = [{"at": r4(c0 + (j + .5) * pitch - mid), "width": r4(pitch - .2), "sill": 0, "springing": 2.2,
            "head": {"profile": "pointed", "spread": .9}, "glass": False} for j in range(n)]
    line_wall(AA, f"cloister arcade {k + 1}", Wp(ua, va), Wp(ub, vb), .45, CY, 3.6, [{"openings": ops}],
              about="the cloister's ARCADE: small pointed arches on the inner row of colonnettes, the carved band over them" if k == 0 else None)
# its galleries' outer walls and lean-to roofs
CLW = [Wp(*q) for q in ((CL_OUT[0], CL_OUT[2]), (CL_OUT[1], CL_OUT[2]), (CL_OUT[1], CL_OUT[3]), (CL_OUT[0], CL_OUT[3]))]
door_s = Wp(-14.0, CL_OUT[3])
cS = face_toward(ccw(CLW), Wp(0.0, 1.0)); cWf = face_toward(ccw(CLW), (-UX, -UZ)); cNf = face_toward(ccw(CLW), Wp(0.0, -1.0))
encl("cloister walls", CLW, CY, 5.6, [], lambda i, m, e, n, L: ([win(f_along(ccw(CLW), i, door_s), 1.8, 0, 2.6, {"profile": "semicircular"}, glass=False)] if i == cS else
                                                               [win(a_, 2.6, .6, 3.0, {"profile": "pointed", "spread": .9}, glass=False) for a_ in (-5.2, 0.0, 5.2)] if i == cWf else
                                                               row(L, 1.6, .4, 2.0, 3.8, end=1.5) if i == cNf else
                                                               row(L, 4.0, .9, 2.4, 3.8, end=2.0, head={"profile": "semicircular"}),), t=1.0,
     about="the galleries' outer walls")
GALL = [("north", CL_OUT[0] + 1.0, CL_OUT[1] - 1.0, CL_OUT[2] + 1.0, GV0 + .4, math.pi / 2),
        ("south", CL_OUT[0] + 1.0, CL_OUT[1] - 1.0, GV1 - .4, CL_OUT[3] - 1.0, -math.pi / 2),
        ("west", CL_OUT[0] + 1.0, GU0 + .4, GV0 + .4, GV1 - .4, math.pi),
        ("east", GU1 - .4, CL_OUT[1] - 1.0, GV0 + .4, GV1 - .4, 0.0)]
for k, (nm_, u0, u1, v0, v1, dl) in enumerate(GALL):
    dep, ln = (v1 - v0, u1 - u0) if abs(math.sin(dl)) > .5 else (u1 - u0, v1 - v0)
    AA(f"cloister roof {nm_}", {"type": "roof", "form": "shed", "width": r4(dep), "length": r4(ln), "pitch": 26, "overhang": .2,
                                 "at": [at_uv((u0 + u1) / 2, r4(CY + 3.6), (v0 + v1) / 2, dl)]},
       about="the galleries' lean-to roofs, falling to the garth" if k == 0 else None)
# the terrace between the nave's north aisle and the cloister's south gallery (over the Aquilon and the promenoir)
TERN = [Wp(*q) for q in ((-27.0, -23.5), (-10.6, -23.5), (-10.6, -12.6), (-27.0, -12.6))]
prism("north terrace", TERN, r4(ground_min(TERN)), r4(CY - ground_min(TERN)), walked=True,
      about="the range under the cloister's south side (the Aquilon, the monks' promenoir), its roof a terrace from the nave to the cloister")

# ---- under the church: the CRYPTS (Notre-Dame-sous-Terre under the nave, the Gros Piliers under the choir, the chapels
# under the transept's arms) -- one mass of granite from the rock to the church's floor, on its surveyed outline
CHP = simplify([tuple(p) for p in F[322437078].outer], .6, True)
prism("crypts", CHP, r4(ground_min(CHP[::6])), r4(CY - ground_min(CHP[::6])),
      about="the CRYPTS under the church: their massive walls standing out of the summit, the church's floor on them")

SUBS = ["west substructure", "west terrace", "saut-gaultier", "north terrace", "crypts"]    # (what the church stands on: built first)
D.build = [n for n in D.build if n not in SUBS]
D.build[D.build.index("church"):D.build.index("church")] = SUBS

# ---- THE LOGIS ABBATIAUX (13th-16th c.) on the south: the abbot's lodgings, tall walls down the south face
for fid, nm_ in ((322437049, "logis abbatiaux"), (322437048, "logis east")):
    P_ = simplify([tuple(p) for p in F[fid].outer], .8, True)
    c, u_, l1, l2 = obb(F[fid].outer)
    y0 = ground_min(P_)
    eave = r4(CY + 7.0)
    nfl = max(1, int((eave - y0 - 2) // 4.6))
    splits = [r4((eave - y0) / (nfl + 1))] * nfl
    WS = 6.0                                        # (a window every 6 m, the buttresses between them)
    def lf(i, m, e, n, L, nfl=nfl):
        if L <= 4: return [[] for k in range(nfl + 1)]
        return [[] if k < 2 else
                row(L, WS, 1.3, 1.0, 3.0, end=1.8, head={"profile": "flat"}) if k >= nfl - 1 else
                row(L, WS, .45, 1.2, 3.0, end=1.8, head={"profile": "flat"}) for k in range(nfl + 1)]
    # (the south fronts' tall buttresses, between the windows, from the rock to 3 m under the eaves)
    from revival import faces as r_faces
    Pc = ccw(P_); kb = 0
    for fi, (m, e, n, L) in enumerate(r_faces(Pc)):
        if n[0] * (-UZ) + n[1] * UX < .5 or L < 8.0: continue
        k_ = max(0, int((L - 2 * 1.8) // WS)) + 1
        for j in range(k_ - 1):
            a_ = (j - (k_ - 1) / 2) * WS + WS / 2
            px, pz = m[0] + e[0] * a_ + n[0] * .9, m[1] + e[1] * a_ + n[1] * .9
            yb = min(gy(px + n[0] * dd, pz + n[1] * dd) for dd in (-.9, 0, .9)) - 1.5
            kb += 1
            AA(f"{nm_} buttress {kb}", {"type": "prism", "plan": {"rect": [1.6, 1.8]}, "height": r4(eave - 3.0 - yb), "batter": {"out": .4},
                                         "at": [[r4(px), r4(yb), r4(pz), r4(yaw_along(*e))]]},
               about="the Logis' tall buttresses down the south face" if (kb == 1 and fid == 322437049) else None)
    encl(nm_, P_, r4(y0), r4(eave - y0), splits, lf, t=1.4, about="the LOGIS ABBATIAUX: the abbots' lodgings, their tall granite walls on the south face" if fid == 322437049 else None)
    if fid == 322437048:
        AA(f"{nm_} roof", {"type": "roof", "form": "gable", "width": r4(l2 + .8), "length": r4(l1 + .6), "pitch": 50, "overhang": .3,
                            "at": [[r4(c[0]), eave, r4(c[1]), r4(yaw_along(*u_) + math.pi / 2)]]})
    else:                                           # (the long Logis bends along the rock: its roof swept down its middle)
        LOGIS_MID = [(-9.5, 30.5), (0.0, 28.6), (8.0, 25.8), (14.0, 22.2), (20.0, 18.8), (28.0, 14.5)]
        rh_ = r4(4.6 * math.tan(math.radians(50)))
        AA(f"{nm_} roof", {"type": "sweep", "step": 60, "profile": [[-4.6, 0], [4.6, 0], [0, rh_]],
                            "path": [[r4(x), eave, r4(z)] for x, z in LOGIS_MID]}, about="its slate roof, following the range's bends")


# ==== FINISHES
ABOUT = ("MONT-SAINT-MICHEL, Normandy, on its survey: the granite island in the bay, its rock 66 m to the abbey's crypts, the abbey on the "
         "summit -- the Romanesque nave of four bays and its transept, the Flamboyant choir on its flying buttresses, the crossing tower "
         "and the neo-Gothic spire with the gilded SAINT MICHAEL 152 m over the sand; on the north the MERVEILLE, three storeys of Gothic "
         "halls under the cloister and the refectory; the Logis abbatiaux on the south, Belle-Chaise and the Chatelet at the entrance, the "
         "west terrace, the Grand Degre inside and out; round the south and east foot the RAMPARTS and their towers (Gabriel, du Roi, "
         "Arcade, Liberte, Basse, Demi-Lune, the Bastion de la Tour Boucle, du Nord), the way in by the Avancee, the Boulevard and the Porte "
         "du Roy, the GRANDE RUE climbing between the village's houses to the abbey's stair, the parish church of Saint-Pierre; the wood on "
         "the north slope, the chapel of Saint-Aubert on its rock; the tidal flat, the ford and the 2014 bridge. Plan " + ATTRIBUTION +
         ". (code/tools/archgen/mont_saint_michel.py)")
D.first(["tidal flat", "tidal flat west"] + GROUND)
D.write(f"assets/architecture/{NAME}.json", name="Mont-Saint-Michel", about=ABOUT, params={"detail": 4}, era="1897-today", region="France")
names = list(D.parts)
pick = lambda *pre: [n for n in names if any(n.startswith(p) for p in pre)]
R_ = W.roles
ROOF_SLATE = HOUSE_ROOFS + R_["slate"] + [n for n in names if n.endswith(" roof") or n.endswith(" roofs") or "roof " in n or n.endswith("spire")] + pick("saint-pierre belfry roof")
rules = [
    {"parts": "kind:glass", "pattern": "glass/quarries"},
    {"parts": ["tidal flat", "tidal flat west"], "pattern": "stone/sand", "palette": "msm-tangue", "_about": "the bay's grey tidal sand"},
    {"parts": ["ford"], "pattern": "stone/sand", "palette": "gravel", "_about": "the ford's concrete apron, sanded"},
    {"parts": pick("bridge deck"), "surface": "floor", "pattern": "timber/boards", "palette": "oak", "_about": "the bridge's walk"},
    {"parts": pick("bridge"), "pattern": "materials/metal", "palette": "steel", "_about": "the bridge's steel"},
    {"parts": pick("wood crowns"), "pattern": "materials/grass", "palette": "cloud-forest", "_about": "the wood's dark summer green"},
    {"parts": pick("wood trunks"), "pattern": "timber/bark", "_about": "their bark"},
    {"parts": [n for n in GROUND if n.endswith("rock")], "surface": "wall", "pattern": "stone/rock face", "palette": "msm-granite-dark", "scale": 4.0,
     "_about": "the rock's steep faces and ledge risers: dark granite"},
    {"parts": [n for n in GROUND if n.endswith("rock")], "pattern": "stone/rock face", "palette": "msm-granite", "scale": 6.0, "_about": "the granite's ledges"},
    {"parts": [n for n in GROUND if not n.endswith("rock")], "pattern": "materials/grass", "palette": "msm-scrub", "_about": "the slopes' grass and scrub, the gardens"},
    {"parts": ["cloister colonnettes"], "pattern": "stone/marble", "palette": "msm-lumachelle", "_about": "the colonnettes' polished red-brown stone"},
    {"parts": pick("cloister arcade"), "side": "out", "pattern": "stone/tracery frieze", "palette": "granite", "_about": "the arcade's carved band"},
    {"parts": ["cloister garth"], "pattern": "materials/grass", "palette": "lawn", "_about": "the cloister's garden"},
    {"parts": ROOF_SLATE, "pattern": "roofs/slate", "palette": "slate", "_about": "the slate roofs, the spire"},
    {"parts": HOUSE_PARTS["timber"], "side": "out", "surface": "wall", "pattern": "timber/frame", "palette": "frame-dark", "_about": "the half-timbered houses"},
    {"parts": HOUSE_PARTS["render"], "side": "out", "surface": "wall", "pattern": "materials/punched windows", "palette": "pkin-sandstone", "_about": "the rendered houses"},
    {"parts": HOUSE_PARTS["stone"], "side": "out", "surface": "wall", "pattern": "materials/punched windows", "palette": "escorial-granite", "_about": "the granite houses, their windows in rows"},
    {"parts": pick("grande rue", "entry", "grand degre", "drawbridge"), "surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "_about": "the cobbles and the steps"},
    {"parts": pick("saint-michael", "saint michael"), "pattern": "materials/metal", "palette": "gold", "_about": "the archangel's gilding"},
    {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite"},
    {"parts": RAMPS + pick("houses", "saint-aubert rock"), "pattern": "stone/rubble", "palette": "granite", "_about": "the walls' and the houses' granite rubble"},
    {"pattern": "stone/ashlar", "palette": "granite", "_about": "the abbey's granite ashlar"}]
for r_ in rules: r_.setdefault("moss", False)
write_json(f"assets/finishes/{NAME}.json", {"name": "Mont-Saint-Michel", "building": f"architecture/{NAME}",
           "_about": "Mont-Saint-Michel (written by code/tools/archgen/mont_saint_michel.py): grey granite rock and walls, the village's rubble and timber, slate roofs, the gilded archangel.",
           "stone": {"color": "#8c8e8f", "accent": "#6f7172", "pat": "ashlar"}, "rules": rules})
print(NAME, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
