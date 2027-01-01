# THE CITE OF CARCASSONNE, Aude -- a hilltop town walled since the Gallo-Romans, its double ring built up by the kings of
# France after 1240, restored by Eugene Viollet-le-Duc from 1853 (the slate witch-hat roofs are his): the largest walled
# medieval town in Europe.
# PLAN FROM A SURVEY (2026-12-22, code/tools/archgen/osm/carcassonne.json, (c) OpenStreetMap contributors, ODbL 1.0): the two
# rings as OSM maps them -- the outer face of each wall, its towers' bumps taken off so the line is the curtain's face --
# the shield-shaped town, not an oval; EVERY TOWER OSM names (45) at its own place and size (its outline's width along
# the wall the drum's diameter, how far it stands out its centre); the Chateau Comtal's outline and its seven towers;
# the chateau's barbican (OSM: "Grande Barbacane"); the Basilica's cross plan; the Porte Narbonnaise's block; and the town's 290
# houses, each on its own footprint (its oriented rectangle).
# BUILT ON THE CURTAIN (code/tools/archgen/curtain.py, docs/arch.md "The curtain"): the wall walks are continuous and walked,
# through every tower (a door at the walk's height each side, a floor across); towers are D-shaped on the inner ring
# (flat backs to the town, a ground-storey door from the street), OPEN-GORGE on the outer ring (half drums open to the
# lists, floored at the walk), the big outer towers (Vade, Peyre, Bénazet...) closed; newel stairs in a third of the
# towers and straight flights against the curtains' inner faces from the town and from the lists.
# SOURCED (Wikipedia, Cite de Carcassonne): two rings, 3 km of walls, 52 towers; the lists (lices) between them; the
# Porte Narbonnaise between its two great prowed towers, its barbican before the outer gate; the Porte d'Aude on the
# west; the Chateau Comtal against the west wall with its own walls, towers, moat and barbican; the Basilica of
# Saint-Nazaire (Romanesque nave, Gothic transept and choir); the conical slate roofs.
# ESTIMATED: the walls' heights (inner 8 m to the walk over the town, 11 over the lists; outer 5.5 over the lists),
# the lists 3 m under the town, the hill's fall, the towers' heights and which keep tile roofs (the Gallo-Roman towers
# of the north front), the houses' heights (2-3 storeys), the Narbonnaise's height.
# NOT BUILT: the Porte Saint-Nazaire's bent passage, the Tour du Tresau's interior stair hall, the town's wells, the
# Pont Vieux and the Bastide across the Aude.
# Frame: +x east, +z south; y up from the town's ground (the lists at -3, the hill falling to -30 outside).
#     python3 code/tools/archgen/carcassonne.py
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add
from osmplan import Site, ATTRIBUTION
from geom import uncross
from curtain import Works, Curtain, Line, simplify, area2, inside_poly, offset, inset_world

NAME = "carcassonne"
D = Doc(); W = Works(D)
# (the asset's 0: the town's middle -- 55 m east and 45 m south of the extract's mean)
OX, OZ = 55.0, 45.0
S0 = Site(NAME)
lat0, lon0 = S0.origin
S = Site(NAME, origin=(lat0 - OZ / 110540, lon0 + OX / (111320 * math.cos(math.radians(lat0)))))
P = lambda x, z: (x - OX, z - OZ)          # (a point read off the extract's own frame)

TI, TO = 3.0, 2.4                           # the walls' thickness: inner, outer
HI, HO = 8.0, 5.5                           # to the walk: the inner over the town, the outer over the lists
LICES = -3.0


def dpoly(q, Pp):
    best = 1e9
    for i in range(len(Pp)):
        a, b = Pp[i - 1], Pp[i]; dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1e-9
        t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / L2)); best = min(best, math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dz))
    return best


# ---------------------------------------------------------------- THE SURVEY
TOWERS = [f for f in S.features if (f.tags.get("man_made") == "tower" or f.tags.get("building") == "tower") and f.name and "Barbacane" not in f.name]
CHATEAU_T = {"Tour du Degré", "Tour des Casernes", "Tour du Major", "Tour Saint-Paul", "Tour de la Poudre", "Tour de la Chapelle", "Tour Pinte"}
wallrel = S.find(barrier="city_wall", historic="citywalls")[0]
red, blue = wallrel.rings[0], wallrel.rings[1]
# (the outer ring's west side carries the caponniere's two walls and the Avant-Porte's bump as part of its line: off)
red = [p for p in red if not (-100 - OZ <= p[1] <= -27.9 - OZ and p[0] < -26.5 - OX)]


def strip(ring, towers):
    """the ring without its towers' bumps: where it runs round a tower, only the two points where it meets it"""
    tag = []
    for p in ring:
        k = None
        for j, f in enumerate(towers):
            if math.dist(p, f.centre) < 30 and (dpoly(p, f.outer) < .5 or inside_poly(p, f.outer)): k = j; break
        tag.append(k)
    n = len(ring); i0 = next(i for i in range(n) if tag[i] is None)
    R_, T_ = ring[i0:] + ring[:i0], tag[i0:] + tag[:i0]; out = []; i = 0
    while i < n:
        if T_[i] is None: out.append(R_[i]); i += 1; continue
        j = i
        while j + 1 < n and T_[j + 1] == T_[i]: j += 1
        out.append(R_[i])
        if j > i: out.append(R_[j])
        i = j + 1
    return out


barb_n = S.find("Barbacane de la porte Narbonnaise")[0]
red = strip(red, TOWERS + [barb_n]); blue = strip(blue, TOWERS)
# the Narbonnaise barbican: a half moon the outer ring runs round -- its middle line put in the ring's gap
bc = barb_n.centre; rs = [math.dist(p, bc) for p in barb_n.outer]; rb = (min(rs) + max(rs)) / 2
gap = [i for i, p in enumerate(red) if math.dist(p, bc) < 16]
if gap:
    i0 = min(gap); red = [p for p in red if math.dist(p, bc) >= 16]
    a_n, a_s = math.atan2(*(lambda p: (p[0] - bc[0], p[1] - bc[1]))(P(214, -12))), math.atan2(*(lambda p: (p[0] - bc[0], p[1] - bc[1]))(P(206, 7)))
    # (round the EAST, the field side: of the two ways from the north end to the south end, the one through +x)
    sweeps = [a_s - a_n, a_s - a_n - 2 * math.pi if a_s - a_n > 0 else a_s - a_n + 2 * math.pi]
    da_ = max(sweeps, key=lambda d_: math.sin(a_n + d_ / 2))
    arc = [(bc[0] + rb * math.sin(a), bc[1] + rb * math.cos(a)) for a in [a_n + da_ * k / 10 for k in range(11)]]
    # its gate on the south-east of the half moon: the way in from the bridge, then a turn north to the gate between the towers
    NARB_OUT = arc[7]
    if math.dist(arc[0], red[i0 - 1]) > math.dist(arc[-1], red[i0 - 1]): arc = arc[::-1]
    red = red[:i0] + arc + red[i0:]
INNER_FACE = offset(blue[::-1] if area2(blue) < 0 else blue, TI, True)          # (the inner wall's inner face: the town's edge)
OUTER_IN = offset(red[::-1] if area2(red) < 0 else red, TO, True)               # (the outer wall's inner face: the lists' edge)
CH = S.find("Château Comtal")[0].outer
ch_towers = [f for f in TOWERS if f.name in CHATEAU_T]
CHL = strip(CH, ch_towers)

# ---------------------------------------------------------------- THE GROUND
RED_L = Line(red, True)
NARB_APPROACH = (P(222, 12), P(300, 60))
AUDE_PATH = (P(-38, 42), P(-112, 44))


def seg_dist(q, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz
    t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / L2))
    return math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dz), t * math.sqrt(L2)


CH_C = (sum(p[0] for p in CH) / len(CH), sum(p[1] for p in CH) / len(CH))
# the DRY DITCH before the Narbonnaise barbican's outer gate, crossed by its bridge: its frame from the survey's ring
RC = (sum(p[0] for p in red) / len(red), sum(p[1] for p in red) / len(red))
_s = RED_L.project(NARB_OUT)[0]; NG_P = RED_L.at(_s); _t = RED_L.tangent(_s)
NG_O = (_t[1], -_t[0]) if _t[1] * (NG_P[0] - RC[0]) - _t[0] * (NG_P[1] - RC[1]) > 0 else (-_t[1], _t[0])     # (out to the field)
NG_T = (-NG_O[1], NG_O[0])
DITCH = (2.0, 13.0, 9.0)                       # (from, to: out from the wall's face; half its width along the wall)


def in_ditch(x, z):
    a = (x - NG_P[0]) * NG_O[0] + (z - NG_P[1]) * NG_O[1]; b = (x - NG_P[0]) * NG_T[0] + (z - NG_P[1]) * NG_T[1]
    return DITCH[0] < a < DITCH[1] and abs(b) < DITCH[2]
CH_MOAT = offset(CHL[::-1] if area2(CHL) < 0 else CHL, -11.0, True)           # (the moat's outer edge: 11 m out)


def ground(x, z):
    """the ground: the lists at -3 (the town's platform stands on it, the chateau's moat sunk under it), the hill falling
    outside the outer ring"""
    q = (x, z)
    if inside_poly(q, red): return -4.0 if inside_poly(q, CH_MOAT) and x > CH_C[0] - 12 else LICES
    if in_ditch(x, z): return LICES - 5.0
    d = abs(RED_L.project(q)[1])
    fall = min(32.0, d * (.34 if x < -60 - OX else .24))
    dn, _ = seg_dist(q, *NARB_APPROACH)
    if dn < 14: fall *= max(.08, dn / 14) ** 1.5
    da, along = seg_dist(q, *AUDE_PATH)
    if da < 7: fall = min(fall, along * .13 + da * .2)
    return LICES - fall


TERR = []


def seen(x, z):
    """the ground as the terrains draw it (bilinear in their cells): what a wall on the hill must stand on -- on a steep
    fall a coarse grid stands metres off ground()"""
    for x0, z0, cell, nx, nz, H, under in TERR:
        if under and under[0] < x < under[2] and under[1] < z < under[3]: continue
        fx, fz = (x - x0) / cell, (z - z0) / cell
        if 0 <= fx <= nx and 0 <= fz <= nz:
            i, j = min(nx - 1, int(fx)), min(nz - 1, int(fz)); u, v = fx - i, fz - j
            return (H[j][i] * (1 - u) + H[j][i + 1] * u) * (1 - v) + (H[j + 1][i] * (1 - u) + H[j + 1][i + 1] * u) * v
    return ground(x, z)


def terrain(name, x0, z0, x1, z1, cell, drop=0.0, under=None, about=None):
    """the ground on a grid; `under` (x0, z0, x1, z1): a box another terrain covers, where this one is sunk out of sight"""
    nx, nz = int(math.ceil((x1 - x0) / cell)), int(math.ceil((z1 - z0) / cell))
    h = lambda x, z: -12.0 if under and under[0] < x < under[2] and under[1] < z < under[3] else ground(x, z) - drop
    rows = [" ".join(f"{h(x0 + i * cell, z0 + j * cell):.2f}".rstrip("0").rstrip(".") for i in range(nx + 1)) for j in range(nz + 1)]
    TERR.append((x0, z0, cell, nx, nz, [[float(v) for v in r.split()] for r in rows], under))
    W.add("ground", name, {"type": "terrain", "cell": cell, "origin": [r4(x0), r4(z0)], "heights": rows, "base": -45, "bottom": False}, about=about)


# THE TOWN'S PLATFORM: the hilltop inside the inner wall, 3 m over the lists, its edge under the wall -- the chateau and
# its moat cut out of it (the court a platform of its own, the moat the lists' ground sunk a metre)
def cut_out(ring, hole):
    """the ring with the part inside `hole` replaced by hole's boundary inside the ring (one crossing in, one out)"""
    n = len(ring); ins = [inside_poly(p, hole) for p in ring]
    i0 = next(i for i in range(n) if not ins[i] and ins[(i + 1) % n]); i1 = next(i for i in range(n) if ins[i] and not ins[(i + 1) % n])
    a, b = ring[i0], ring[(i1 + 1) % n]
    hb = [p for p in hole if inside_poly(p, ring)]
    m = len(hole); hin = [inside_poly(p, ring) for p in hole]
    j0 = min((j for j in range(m) if hin[j]), key=lambda j: math.dist(hole[j], a)); j1 = min((j for j in range(m) if hin[j]), key=lambda j: math.dist(hole[j], b))
    run_f = [hole[(j0 + k) % m] for k in range((j1 - j0) % m + 1)]; run_b = [hole[(j0 - k) % m] for k in range((j0 - j1) % m + 1)]
    run = run_f if all(inside_poly(p, ring) for p in run_f) else run_b
    out, k = [], (i1 + 1) % n
    while k != (i0 + 1) % n: out.append(ring[k]); k = (k + 1) % n
    return out + run


TOWN = uncross(cut_out(simplify(blue, .6, True), CH_MOAT))
if area2(TOWN) > 0: TOWN = TOWN[::-1]
W.add("ground", "town", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in TOWN]}, "height": 3.6, "at": [[0, -3.6, 0, 0]]},
      about="the TOWN's ground on the hilltop, 3 m over the lists, held by the inner wall")
CHC = simplify(CHL, .5, True)
if area2(CHC) > 0: CHC = CHC[::-1]
W.add("ground", "chateau court", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in CHC]}, "height": 4.6, "at": [[0, -4.6, 0, 0]]})
xs = [p[0] for p in red]; zs = [p[1] for p in red]
terrain("town and lists", min(xs) - 24, min(zs) - 24, max(xs) + 24, max(zs) + 24, 4.0,
        about="the hilltop: the town's ground, the lists 3 m under it between the rings, the chateau's moat, the slopes under the walls")
terrain("hill", min(xs) - 150, min(zs) - 140, max(xs) + 150, max(zs) + 140, 12.0, drop=.6, under=(min(xs), min(zs), max(xs), max(zs)),
        about="the hill the Cite stands on over the Aude, falling away outside the outer ring (its west side the steeper)")

# ---------------------------------------------------------------- THE TOWERS FROM THE SURVEY
def fit(f, C, T):
    """a tower's drum from its outline: its width along the curtain the diameter, its far point the drum's front"""
    s, _ = C.line.project(f.centre)
    p, t, o = C.frame(s)
    uv = [((q[0] - p[0]) * t[0] + (q[1] - p[1]) * t[1], (q[0] - p[0]) * o[0] + (q[1] - p[1]) * o[1]) for q in f.outer]
    us = [a for a, b in uv]; vs = [b for a, b in uv]
    Wu = max(us) - min(us); R = max(2.8, min(8.0, Wu / 2)); vmax = max(vs)
    return R, vmax - R, vmax, (sum(us) / len(us))


def at_uv(C, f, du=0.0):
    s, _ = C.line.project(f.centre); p, t, o = C.frame(s)
    return (p[0] + t[0] * du, p[1] + t[1] * du)


# the Gallo-Roman towers of the north front kept low tile roofs; the rest Viollet-le-Duc's slate
TILED = {"Tour du moulin d'Avar", "Tour de Samson", "Tour de la Marquière", "Tour du Vieulas", "Tour du moulin du Connétable",
         "Tour de la Charpenterie", "Tour Wisigoth", "Tour de l'Inquisition", "Tour du petit Canizou"}
SQUARE = {"Tour de Saint-Nazaire et poterne": (11.0, 5.5), "Tour de l'Évêque": (11.0, 4.5), "Tour Pinte": (9.0, 4.5), "Tour du Tréseau": (14.0, 6.0)}
STAIRS_I = {"Tour du Tréseau", "Tour Saint-Martin", "Tour de Saint-Nazaire et poterne", "Tour Mipadre", "Tour de l'Inquisition",
            "Tour de Balthazar", "Tour du Vieulas", "Tour de la Charpenterie", "Tour de la Justice", "Tour du Plô"}
BIG_OUTER = {"Tour de la Vade", "Tour de la Peyre", "Tour du grand Brulas", "Tour de Bénazet", "Tour Mipadre"}

inner = Curtain(W, "inner wall", blue, closed=True, ref="outer", spike=(100.0, 75.0), T=TI, H=HI, ground=0.0, sink=6.0,
                about="the INNER WALL, Gallo-Roman at its core, raised by the kings of France: its walk 8 m over the town, 11 over the lists, continuous through its towers")
outer = Curtain(W, "outer wall", red, closed=True, ref="outer", spike=(100.0, 75.0), T=TO, H=HO, ground=LICES, sink=7.0,
                about="the OUTER WALL, lower (5.5 m over the lists), so that both rings could shoot at once; its walk through the open towers")
RI, RO = Line(blue, True), Line(red, True)
placed = {}
for f in sorted(TOWERS, key=lambda f: f.name):
    if f.name in CHATEAU_T - {"Tour de la Poudre", "Tour de la Chapelle", "Tour Pinte"}: continue
    dO, dI = RO.project(f.centre)[1], RI.project(f.centre)[1]
    on_outer = abs(dO) < abs(dI) and f.name not in CHATEAU_T
    C, T = (outer, TO) if on_outer else (inner, TI)
    R, vc, vmax, uc = fit(f, C, T)
    e = vc + T / 2 * (1 if True else 0)
    # (the survey's line is the outer face, the curtain's own the middle: T/2 further in -- the frame read off the
    #  curtain's line already is the middle, so the fit's v is from the middle)
    name = f.name
    if name in SQUARE:
        a, b = SQUARE[name]
        if name == "Tour Pinte":       # (the counts' slender watch tower, the tallest in the Cite: ~27 m over the court)
            tw = C.tower(name, at_uv(C, f, uc), kind="square", size=(a, b), over=19.0, roof="low", roof_h=1.6, stair=True, upper=4, storeyH=4.2,
                         base=0.0, about="the TOUR PINTE, the counts' slender watch tower, the tallest in the Cite, its storeys over the walk and a shallow roof")
        elif name == "Tour du Tréseau":    # (the treasury tower: square, a steep hipped roof, two corner turrets to the field)
            tw = C.tower(name, at_uv(C, f, uc), kind="square", size=(a, b), over=8.0, roof="pyramid", roof_h=9.5, stair=True, upper=1,
                         base=0.0, about="the TOUR DU TRESEAU, the treasury tower of the 1280s: square, a steep hipped roof between two corner turrets")
            Yt = tw["Yw"] + 8.0; lo_ = -6.0
            tps = [tw["to_w"](sg * a / 2, tw["vf"] - .3) for sg in (-1, 1)]
            D.add("Tour du Tréseau turrets", {"type": "column", "radius": 1.5, "height": r4(Yt + 1.5 - lo_), "sides": 12, "at": [[r4(x), lo_, r4(z), 0] for x, z in tps]},
                  about="its two corner turrets toward the field")
            D.add("Tour du Tréseau turret cones", {"type": "column", "radius": 1.8, "height": 5.0, "taper": .02, "sides": 12, "at": [[r4(x), r4(Yt + 1.5), r4(z), 0] for x, z in tps]})
        else:
            tw = C.tower(name, at_uv(C, f, uc), kind="square", size=(a, b), over=5.0 if not on_outer else 3.5, roof="pyramid", roof_h=a * .55,
                         stair=name in STAIRS_I, base=0.0 if not on_outer else LICES, about=None)
    elif on_outer and name not in BIG_OUTER:
        tw = C.tower(name, at_uv(C, f, uc), R=R, kind="open", e=min(vc, R - max(1.0, R * .27) / 2 - TO / 2 - .3), w=max(1.0, min(1.6, R * .27)),
                     base=LICES, about=None)
    else:
        big = name in ("Tour du Tréseau", "Tour de la Vade", "Tour du Moulin", "Tour Saint-Martin")
        tw = C.tower(name, at_uv(C, f, uc), R=R, kind="D" if not on_outer else "round", e=min(vc, R * .55),
                     over=(7.0 if big else 5.0) if not on_outer else 5.0, roof="low" if name in TILED else "cone",
                     stair=name in STAIRS_I or on_outer, base=0.0 if not on_outer else LICES, upper=1 if big else 0,
                     roof_h=None, about=None)
    placed[name] = tw

# the PORTE NARBONNAISE: two great prowed towers (becs) and the gate block between them
nt = [inner.tower("Narbonnaise north tower", P(203.5, -14.5), R=6.6, kind="D", e=3.2, w=2.0, spur=4.6, over=9.0, upper=1, stair=True, base=0.0,
                  about="the PORTE NARBONNAISE: the town's great east gate between two towers with prows (becs) to the field"),
      inner.tower("Narbonnaise south tower", P(202.0, 4.5), R=6.6, kind="D", e=3.2, w=2.0, spur=4.6, over=9.0, upper=1, stair=True, base=0.0)]
inner.gatehouse("Narbonnaise gatehouse", nt[0], nt[1], back=13.0, front=4.0, top=HI + 7.0, roof_pitch=38, width=3.6, height=5.2,
                about="the gate block between them, the passage through its ground storey, its upper hall entered from both towers")
inner.gate("Porte d'Aude", P(-27.5, 44.0), width=3.0, height=4.2, about="the PORTE D'AUDE, the west gate up from the river")
outer.gate("Narbonnaise outer gate", NARB_OUT, width=3.4, height=4.6, about="the outer gate, in the Narbonnaise barbican's half moon")
outer.gate("Aude outer gate", P(-38.0, 40.0), width=3.0, height=4.2)

# stairs up to the walks: from the town to the inner walk, from the lists to the outer
inner.flights_auto(8); outer.flights_auto(7)

# ---------------------------------------------------------------- THE CHATEAU COMTAL
# its curtain from the Tour Pinte round the south, east and north to the Tour de la Chapelle (the west side is the town wall)
ci = min(range(len(CHL)), key=lambda i: math.dist(CHL[i], placed["Tour Pinte"]["c"]))
cj = min(range(len(CHL)), key=lambda i: math.dist(CHL[i], placed["Tour de la Chapelle"]["c"]))
loopr = CHL[ci:] + CHL[:ci]; k = (cj - ci) % len(CHL)
path_a, path_b = loopr[:k + 1], (loopr[k:] + [loopr[0]])[::-1]
# (the way round by Saint-Paul: the one that passes the east)
chpath = path_a if max(p[0] for p in path_a) > max(p[0] for p in path_b) else path_b
chpath = [placed["Tour Pinte"]["c"]] + [p for p in chpath[1:-1] if dpoly(p, CHL) < 9e9] + [placed["Tour de la Chapelle"]["c"]]
chateau = Curtain(W, "chateau wall", chpath, closed=False, ref="outer", spike=(100.0, 75.0), inside="left" if area2(chpath + [chpath[0]]) < 0 else "right", T=2.6, H=HI, ground=0.0, sink=6.0,
                  start=placed["Tour Pinte"], end=placed["Tour de la Chapelle"],
                  about="the CHATEAU COMTAL's own curtain round its court, its moat before it: the counts' castle against the west wall")
for f in ch_towers:
    if f.name in ("Tour de la Poudre", "Tour de la Chapelle", "Tour Pinte"): continue
    R, vc, vmax, uc = fit(f, chateau, 2.6)
    placed[f.name] = chateau.tower(f.name, at_uv(chateau, f, uc), R=R, kind="D", e=min(vc, R * .5), over=6.0, stair=f.name in ("Tour du Major", "Tour Saint-Paul"),
                                   base=0.0, about="the chateau's towers" if f.name == "Tour du Major" else None)
cg = [chateau.tower("Chateau gate north tower", P(29.5, -30.5), R=3.6, kind="D", e=1.2, over=5.0, stair=True, base=0.0),
      chateau.tower("Chateau gate south tower", P(27.0, -16.5), R=3.6, kind="D", e=1.2, over=5.0, stair=True, base=0.0)]
chateau.gatehouse("Chateau gate", cg[0], cg[1], back=7.0, front=1.6, top=HI + 4.0, roof_pitch=42, width=3.0, height=4.4,
                  about="the chateau's gate between its two towers, over the moat")
chateau.flights_auto(2)
# its hoardings, put back by Viollet-le-Duc on the east and north
chateau.hoard(P(37, -70), P(31, -36)); chateau.hoard(P(28, -11), P(23, -1)); chateau.hoard(P(30, -81), P(3, -87))

# the chateau's BARBICAN: the half moon before its gate, toward the town (OSM tags it "Grande Barbacane"; the real Grande
# Barbacane was the lost one down by the Aude, at the caponniere's foot)
gb = S.find("Grande Barbacane")[0].outer
barb = Curtain(W, "chateau barbican", gb, closed=False, ref="centre", inside="right" if area2(gb + [gb[0]]) > 0 else "left", T=2.0, H=5.0, ground=0.0, sink=5.0, walk=False,
               about="the chateau's BARBICAN, a half moon of wall before its bridge")
mid_gb = gb[len(gb) // 2]
barb.gate("chateau barbican gate", mid_gb, width=3.0, height=4.0)

# the CAPONNIERE: two walls down the west slope from the outer ring, the walled way to the (lost) Grande Barbacane by
# the Aude -- open curtains standing on the ground as the terrain draws it, their heads stepping down with it; their
# lower legs (where the hill falls 6 m in 6) left off, the walls ending in the stump of the lost barbican
CAP = (("caponniere north wall", [P(-19.5, -81.0), P(-62.5, -92.5)]), ("caponniere south wall", [P(-24.0, -73.4), P(-58.1, -80.5)]))
for nm_, pts in CAP:
    Curtain(W, nm_, pts, closed=False, ref="centre", inside="right" if "south" in nm_ else "left", T=1.8, H=5.0, ground=seen, sink=4.0, walk=False, sweep_step=2.0,
            about="the CAPONNIERE: two walls down the west slope from the outer ring, the walled way to the river's barbican, stepping down with the hill" if "north" in nm_ else None)
ca_, cb_ = CAP[0][1][-1], CAP[1][1][-1]
stub = ((ca_[0] + cb_[0]) / 2, (ca_[1] + cb_[1]) / 2); sr_ = math.dist(ca_, cb_) / 2 + 1.5
sy_ = min(seen(stub[0] + dx, stub[1] + dz) for dx in (-sr_, 0, sr_) for dz in (-sr_, 0, sr_))
D_STUB = ("Grande Barbacane stump", {"type": "column", "radius": r4(sr_), "height": r4(seen(*stub) + 3.0 - sy_ + 3.0), "sides": 20, "at": [[r4(stub[0]), r4(sy_ - 3.0), r4(stub[1]), 0]]})
outer.gate("caponniere postern", ((P(-19.5, -81.0)[0] + P(-24.0, -73.4)[0]) / 2, (P(-19.5, -81.0)[1] + P(-24.0, -73.4)[1]) / 2), width=1.8, height=3.0,
           about="the postern at the caponniere's head, from the lists down the walled way to the river")

W.flush()
D.add(*D_STUB, about="the stump of the GRANDE BARBACANE, the lost round barbican the caponniere ran down to (pulled down in 1816)")
# (its ragged head: stretches of the drum's wall left standing to uneven heights)
_top = D_STUB[1]["at"][0][1] + D_STUB[1]["height"]
D.add("Grande Barbacane ruin", {"type": "box", "width": 1.6, "length": 4.2, "height": 3.0,
      "at": [[r4(stub[0] + (sr_ - .8) * math.cos(a)), r4(_top - h_), r4(stub[1] + (sr_ - .8) * math.sin(a)), r4(-a)] for a, h_ in ((.3, 0), (1.4, 1.6), (2.2, .6), (3.5, 2.2), (4.4, 1.0), (5.5, 2.6))]},
      about="its ragged head, stretches of the drum's wall left standing to uneven heights")

# ---------------------------------------------------------------- RAMPS, BRIDGES, THE MOAT'S WALLS
def ramp(name, a, b, y0, y1, w, about=None):
    D.add(name, {"type": "sweep", "path": [[r4(a[0]), r4(y0), r4(a[1])], [r4(b[0]), r4(y1), r4(b[1])]], "step": 40, "walked": True,
                 "profile": [[r4(-w / 2), -2.5], [r4(w / 2), -2.5], [r4(w / 2), 0], [r4(-w / 2), 0]]}, about=about)


ng = D.parts["Narbonnaise gatehouse"]["at"][0]
# (the gate's axis: square to the line between the towers' centres, outward; its front face .8 m before their middle --
#  the block's `front` 4 m before the line's middle, the towers' centres 3.2 m out)
ca_, cb_ = nt[0]["c"], nt[1]["c"]; gl_ = math.dist(ca_, cb_)
nu = (-(cb_[1] - ca_[1]) / gl_, (cb_[0] - ca_[0]) / gl_)
if nu[0] * nt[0]["frame"][2][0] + nu[1] * nt[0]["frame"][2][1] < 0: nu = (-nu[0], -nu[1])
nf = ((ca_[0] + cb_[0]) / 2 + nu[0] * .8, (ca_[1] + cb_[1]) / 2 + nu[1] * .8)
# (the passage's own floor at the town's height, from the block's front face in to where the town's platform begins under
#  the wall -- without it the passage's first 3 m stood at the lists' level, a 3 m step under the ramp's head)
pl_ = next(k * .25 for k in range(200) if inside_poly((nf[0] - nu[0] * k * .25, nf[1] - nu[1] * k * .25), TOWN)) + 1.0
D.add("Narbonnaise passage floor", {"type": "box", "width": r4(pl_), "length": 3.8, "height": 3.0, "walked": True,
                                    "at": [[r4(nf[0] - nu[0] * pl_ / 2), LICES, r4(nf[1] - nu[1] * pl_ / 2), r4(math.atan2(-nu[1], nu[0]))]]})
ramp("Narbonnaise ramp", (nf[0] + nu[0] * 9.0, nf[1] + nu[1] * 9.0), nf, LICES, 0.0, 4.5, about="the way up from the lists to the gate")
ramp("Aude ramp", P(-36, 44.5), P(-27.5, 44.0), LICES, 0.0, 3.6)
# the Narbonnaise bridge: from the outer gate over the dry ditch to the approach
ob = D.parts["Narbonnaise outer gate"]["at"][0]
b0 = (NG_P[0] + NG_O[0] * .2, NG_P[1] + NG_O[1] * .2); b1 = (NG_P[0] + NG_O[0] * (DITCH[1] + 2.5), NG_P[1] + NG_O[1] * (DITCH[1] + 2.5))
D.add("Narbonnaise bridge", {"type": "sweep", "path": [[r4(b0[0]), LICES, r4(b0[1])], [r4(b1[0]), r4(ground(*b1)), r4(b1[1])]], "step": 40, "walked": True,
                             "profile": [[-2.0, -.7], [2.0, -.7], [2.0, 0], [-2.0, 0]]}, about="the bridge over the dry ditch before the barbican's outer gate")
D.add("Narbonnaise bridge parapets", {"type": "sweep", "paths": [[[r4(b0[0] + NG_T[0] * sg * 1.85), LICES, r4(b0[1] + NG_T[1] * sg * 1.85)], [r4(b1[0] + NG_T[0] * sg * 1.85), r4(ground(*b1)), r4(b1[1] + NG_T[1] * sg * 1.85)]] for sg in (-1, 1)],
                                      "step": 40, "profile": [[-.3, 0], [.3, 0], [.3, 1.0], [-.3, 1.0]]})
# the ditch's stone sides (its scarp and counterscarp and the two ends): the terrain's 4 m grid alone draws it a dimple. Each
# side tops out at the ground just beyond it and goes 6 m down, under the ditch's floor
_dq = lambda a, b: (NG_P[0] + NG_O[0] * a + NG_T[0] * b, NG_P[1] + NG_O[1] * a + NG_T[1] * b)
_dpath = []
for (a0, b0), (a1, b1) in [((DITCH[0], -DITCH[2]), (DITCH[1], -DITCH[2])), ((DITCH[1], -DITCH[2]), (DITCH[1], DITCH[2])),
                           ((DITCH[1], DITCH[2]), (DITCH[0], DITCH[2])), ((DITCH[0], DITCH[2]), (DITCH[0], -DITCH[2]))]:
    n_ = max(2, int(math.hypot(a1 - a0, b1 - b0) / 1.5))
    for k in range(n_):
        a, b = a0 + (a1 - a0) * k / n_, b0 + (b1 - b0) * k / n_
        oa = .6 if a >= DITCH[1] - 1e-6 else -.6 if a <= DITCH[0] + 1e-6 else 0
        ob = .6 if b >= DITCH[2] - 1e-6 else -.6 if b <= -DITCH[2] + 1e-6 else 0
        x, z = _dq(a, b)
        _dpath.append([r4(x), round(max(LICES - 4.6, ground(*_dq(a + oa, b + ob))), 2), r4(z)])
D.add("Narbonnaise ditch sides", {"type": "sweep", "path": _dpath + [_dpath[0]], "step": 40,
                                  "profile": [[-.45, -6], [.45, -6], [.45, 0], [-.45, 0]]}, about="the dry ditch's stone sides")
D.add("Narbonnaise bridge piers", {"type": "box", "width": 1.6, "length": 4.0, "height": 5.0, "at": [[r4(NG_P[0] + NG_O[0] * dx), LICES - 5.6, r4(NG_P[1] + NG_O[1] * dx), r4(math.atan2(-NG_O[1], NG_O[0]))] for dx in (5.5, 9.5)]})
gm = ((cg[0]["c"][0] + cg[1]["c"][0]) / 2, (cg[0]["c"][1] + cg[1]["c"][1]) / 2)
gu = (cg[1]["c"][0] - cg[0]["c"][0], cg[1]["c"][1] - cg[0]["c"][1]); gl = math.hypot(*gu)
gv = (-gu[1] / gl, gu[0] / gl)
if gv[0] * (gm[0] - CH_C[0]) + gv[1] * (gm[1] - CH_C[1]) < 0: gv = (-gv[0], -gv[1])           # (out of the castle)
gyaw = math.atan2(-gv[1], gv[0]); gm = (gm[0] - gv[0] * (cg[0]["e"]), gm[1] - gv[1] * cg[0]["e"])  # (on the curtain's middle line)
bm = (gm[0] + gv[0] * 8.6, gm[1] + gv[1] * 8.6)
D.add("chateau bridge", {"type": "box", "width": 13.0, "length": 3.6, "height": .6, "walked": True, "at": [[r4(bm[0]), -.6, r4(bm[1]), r4(gyaw)]]},
      about="the bridge over the dry moat to the chateau's gate")
D.add("chateau bridge piers", {"type": "box", "width": 1.4, "length": 3.2, "height": 3.4, "at": [[r4(bm[0] + gv[0] * dx), -4.0, r4(bm[1] + gv[1] * dx), r4(gyaw)] for dx in (-2.5, 2.5)]})
moat_in = [p for p in offset(CHL[::-1] if area2(CHL) < 0 else CHL, -1.0, True)]
moat_out = [p for p in offset(CHL[::-1] if area2(CHL) < 0 else CHL, -11.5, True)]
for nm_, ring_ in (("chateau moat scarp", moat_in), ("chateau moat counterscarp", moat_out)):
    pts = [p for p in ring_ if p[0] > CH_C[0] - 12]
    D.add(nm_, {"type": "sweep", "path": [[r4(x), -4.0, r4(z)] for x, z in pts], "step": 3.0, "profile": [[-.6, -.5], [.6, -.5], [.6, 4.0], [-.6, 4.0]]},
          about="the dry moat's stone sides" if nm_.endswith("scarp") and "counter" not in nm_ else None)

# ---------------------------------------------------------------- THE BASILICA OF SAINT-NAZAIRE
bas = [f for f in S.find(building="church") if "Nazaire" in f.name][0]
bplan = simplify(bas.outer, 1.2, True)
bc_ = (sum(p[0] for p in bplan) / len(bplan), sum(p[1] for p in bplan) / len(bplan))
if area2(bplan) > 0: bplan = bplan[::-1]
D.add("basilica", {"type": "prism", "plan": {"points": [[r4(x - bc_[0]), r4(z - bc_[1])] for x, z in bplan]}, "height": 12.0, "at": [[r4(bc_[0]), 0, r4(bc_[1]), 0]]},
      about="the BASILICA OF SAINT-NAZAIRE on its surveyed cross plan: the Romanesque nave, the Gothic transept with its chapels, the apse")
nx0, nx1, nz0, nz1 = P(-51, 0)[0], P(-23, 0)[0], P(0, 160.5)[1], P(0, 180.5)[1]
tx0, tx1, tz0, tz1 = P(-23, 0)[0], P(2, 0)[0], P(0, 150.5)[1], P(0, 199.0)[1]
D.add("basilica transept", {"type": "box", "width": r4(tx1 - tx0), "length": r4(tz1 - tz0), "height": 19.0, "at": [[r4((tx0 + tx1) / 2), 0, r4((tz0 + tz1) / 2), 0]]},
      about="the Gothic transept and choir, higher than the nave, rose windows in its ends")
D.add("basilica apse", {"type": "prism", "plan": {"sides": 8, "radius": 5.0}, "height": 19.0, "at": [[r4(tx1 + 2.0), 0, r4(P(0, 170.5)[1]), 0]]})
D.add("basilica nave roof", {"type": "roof", "form": "gable", "width": r4(nz1 - nz0 + .6), "length": r4(nx1 - nx0 + .3), "pitch": 26, "overhang": .3,
                             "at": [[r4((nx0 + nx1) / 2 - .15), 12.0, r4((nz0 + nz1) / 2), r4(math.pi / 2)]]})
D.add("basilica transept roof", {"type": "roof", "form": "gable", "width": r4(tx1 - tx0 + .6), "length": r4(tz1 - tz0 + .6), "pitch": 32, "overhang": .3,
                                 "at": [[r4((tx0 + tx1) / 2), 19.0, r4((tz0 + tz1) / 2), 0]]})
D.add("basilica apse roof", {"type": "roof", "form": "pyramid", "width": 10.4, "length": 10.4, "pitch": 32, "overhang": .2, "at": [[r4(tx1 + 2.0), 19.0, r4(P(0, 170.5)[1]), 0]]})
D.add("basilica rose windows", {"type": "loft", "axis": "z", "sides": 24, "at": [[r4((tx0 + tx1) / 2), 15.5, r4(z), 0] for z in (tz0 - .02, tz1 - .18)],
                                "sections": [{"s": 0, "a": 3.3, "b": 3.3}, {"s": .2, "a": 3.3, "b": 3.3}]},     # (over the side chapels' 12 m)
      about="the transept's rose windows, stained glass dark from outside")
D.add("basilica windows", {"type": "box", "width": 1.4, "length": .3, "height": 5.2, "at": [[r4((tx0 + tx1) / 2 + dx), 3.6, r4(z), 0] for dx in (-4.5, -1.5, 1.5, 4.5) for z in (tz0 - .05, tz1 + .05)] +
                                                                              [[r4(nx0 + dx), 4.5, r4(z), 0] for dx in (6.0, 12.0, 18.0, 24.0) for z, zi in ((nz0 - .05, .12), (nz1 + .05, -.12))
                                                                               if inside_poly((nx0 + dx, z + zi), bplan) and not inside_poly((nx0 + dx, z - zi * 6), bplan)]})   # (only on the surveyed wall)
D.add("basilica west merlons", {"type": "box", "width": .6, "length": 1.2, "height": 1.0,
                                "at": [[r4(nx0 + .3), 12.0, r4(nz0 + 1.0 + k * 2.3), 0] for k in range(8)]}, about="the fortified west front's crenellations")

# ---------------------------------------------------------------- THE TOWN: its houses on their surveyed footprints
def obb(pts):
    """the smallest rectangle round an outline: (centre, angle of its long side, long, short)"""
    best = None
    for i in range(len(pts)):
        a, b = pts[i - 1], pts[i]; L = math.dist(a, b)
        if L < .5: continue
        ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        us = [p[0] * ux + p[1] * uz for p in pts]; vs = [-p[0] * uz + p[1] * ux for p in pts]
        A = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or A < best[0]:
            cu, cv = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
            best = (A, (cu * ux - cv * uz, cu * uz + cv * ux), (ux, uz), max(us) - min(us), max(vs) - min(vs))
    _, c, u, l1, l2 = best
    if l2 > l1: u, l1, l2 = (-u[1], u[0]), l2, l1
    return c, u, l1, l2


rnd = random.Random(11)
# (kept clear of the houses: every tower and gate block, the chateau's curtain and barbican, the flights' feet)
clear = [inset_world(tw["world"], -3.0) for C in (inner, outer, chateau) for tw in C.towers] + \
        [[(x + D.parts[g]["at"][0][0], z + D.parts[g]["at"][0][2]) for x, z in inset_world(D.parts[g]["plan"]["points"], -3.0)] for g in ("Narbonnaise gatehouse", "Chateau gate")]
lines_clear = [chateau.line, barb.line]
fl_pts = [tuple(x["at"][0][0:3:2]) for n, x in D.parts.items() if x.get("type") == "flight"]
BAS = [(p[0], p[1]) for p in bplan]
houses = {}
for f in S.features:
    t = f.tags
    if "building" not in t or t.get("building") in ("tower", "church", "castle") or t.get("man_made") == "tower" or not f.closed: continue
    if f.area < 22 or not inside_poly(f.centre, INNER_FACE): continue
    c, u, l1, l2 = obb(f.outer)
    if l2 < 3.5: continue                                                      # (a wall's strip, not a house)
    if any(dpoly(q, INNER_FACE) < 2.5 for q in f.outer) and not inside_poly(f.centre, CHL): continue        # (a lane inside the wall)
    if inside_poly(f.centre, CH_MOAT) and not inside_poly(f.centre, CHL): continue
    if inside_poly(f.centre, BAS) or dpoly(f.centre, BAS) < 2: continue
    if any(math.dist(c, fp) < 18 for fp in fl_pts): continue
    if any(inside_poly(q, cp) for cp in clear for q in f.outer + [f.centre]): continue
    if any(abs(Lc.project(q)[1]) < 4.5 for Lc in lines_clear for q in f.outer): continue
    lv = t.get("building:levels"); h = float(lv) * 3.1 + 1.0 if lv and lv.replace(".", "").isdigit() else rnd.choice((7.0, 8.5, 10.0))
    if inside_poly(f.centre, CHL): h = 12.0
    elif dpoly(f.centre, INNER_FACE) < 16: h = min(h, 6.4)                      # (two storeys by the wall: under its parapet)
    w = max(4.0, min(16.0, round(l2))); L = max(w * .6, l1)
    a = (c[0] - u[0] * L / 2, c[1] - u[1] * L / 2); b = (c[0] + u[0] * L / 2, c[1] + u[1] * L / 2)
    houses.setdefault((w, h), []).append((a, b, u))
k = 0
for (w, h), lst in sorted(houses.items()):
    k += 1
    D.add(f"houses {k}", {"type": "sweep", "step": 60, "profile": [[r4(-w / 2), -.6], [r4(w / 2), -.6], [r4(w / 2), h], [r4(-w / 2), h]],
                          "paths": [[[r4(a[0]), 0, r4(a[1])], [r4(b[0]), 0, r4(b[1])]] for a, b, u in lst]},
          about="the town's HOUSES on their surveyed footprints, stone and render, close along their narrow streets" if k == 1 else None)
    rr = w / 2 + .35; rh = r4(rr * math.tan(math.radians(22)))
    D.add(f"house roofs {k}", {"type": "sweep", "step": 60, "profile": [[r4(-rr), h], [r4(rr), h], [0, r4(h + rh)]],
                               "paths": [[[r4(a[0] - u[0] * .3), 0, r4(a[1] - u[1] * .3)], [r4(b[0] + u[0] * .3), 0, r4(b[1] + u[1] * .3)]] for a, b, u in lst]},
          about="their low roofs of Roman tile" if k == 1 else None)

D.first(["town and lists", "hill", "town", "chateau court"])
ABOUT = ("THE CITE OF CARCASSONNE (Gallo-Roman, Visigothic, the kings of France after 1240; restored by Viollet-le-Duc from 1853), on "
         "its surveyed plan: on its hill over the Aude, two rings of crenellated walls on their true shield-shaped lines -- the inner "
         "8 m over the town, the outer lower -- with the lists between, 45 towers at their own places and sizes: D-shaped on the inner "
         "ring under conical slate roofs (low tile on the Gallo-Roman north front), open-gorge half drums on the outer ring; the wall walks "
         "continuous through every tower and reached by flights and newel stairs; the PORTE NARBONNAISE between its two prowed towers, its "
         "barbican's half moon; the PORTE D'AUDE; the CHATEAU COMTAL with its towers, hoardings, gate, moat, bridge and barbican; the "
         "BASILICA OF SAINT-NAZAIRE on its cross plan; the town's houses on their own footprints. Plan " + ATTRIBUTION +
         ". (code/tools/archgen/carcassonne.py, on code/tools/archgen/curtain.py)")
D.write(f"assets/architecture/{NAME}.json", name="Cite of Carcassonne", about=ABOUT, params={"detail": 4}, era="1240 - today", region="France")
R_ = W.roles
SLATE = R_["slate"] + ["basilica transept roof", "basilica apse roof"]
TILE = R_["tile"] + [n for n in D.build if n.startswith("house roofs")] + ["basilica nave roof"]
rules = [
    {"parts": ["town", "chateau court"], "surface": "floor", "pattern": "stone/sand", "palette": "gravel", "_about": "the streets' and the court's gravel"},
    {"parts": ["hill", "town and lists"], "pattern": "materials/grass", "palette": "carcassonne-grass", "_about": "the hill's and the lists' grass below the walls"},
    {"parts": SLATE, "pattern": "roofs/slate", "palette": "slate", "_about": "Viollet-le-Duc's blue-grey slate"},
    {"parts": TILE, "pattern": "roofs/tube tiles", "palette": "tile-red", "_about": "the south's Roman tile"},
    {"parts": R_["timber"] + ["chateau bridge"], "pattern": "timber/boards", "palette": "oak", "_about": "the hoardings' and the open towers' floors' warm brown wood"},
    {"parts": ["basilica windows", "basilica rose windows"], "color": "#34405a", "accent": "#2a3448", "pat": "plaster", "_about": "the stained glass, dark from outside"},
    {"parts": [n for n in D.build if n.startswith("houses")], "side": "out", "surface": "wall", "pattern": "materials/punched windows", "palette": "carcassonne-render", "_about": "the houses' fronts, their windows in rows"},
    {"parts": [n for n in D.build if n.startswith("houses")], "pattern": "stone/plaster", "palette": "carcassonne-render", "_about": "the houses' render and stone"},
    {"parts": ["Tour du Tréseau turret cones"], "pattern": "roofs/slate", "palette": "slate"},
    {"pattern": "stone/ashlar", "palette": "carcassonne-stone", "moss": True, "_about": "the walls' grey-gold sandstone and limestone"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Cite of Carcassonne", "building": f"architecture/{NAME}",
           "_about": "The Cite of Carcassonne (code/tools/archgen/carcassonne.py): the walls' grey-gold stone, Viollet-le-Duc's slate cones, Roman tile on the houses and the old towers, the hill's grass.",
           "stone": {"color": "#c2b393", "accent": "#ad9f80", "pat": "ashlar"}, "rules": rules})
print(NAME, "parts", len(D.parts), "towers", len(placed) + 4, "houses", sum(len(v) for v in houses.values()), "index",
      "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
