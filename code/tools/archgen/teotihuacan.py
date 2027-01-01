# TEOTIHUACAN: the ceremonial heart of the city as it stands today, restored (built c. 100 BC - 550 AD; Batres 1905-10,
# INAH 1962-64 and since), on its SURVEY -- every pyramid, platform, compound and the Ciudadela where OpenStreetMap draws
# them ((c) OpenStreetMap contributors, ODbL: code/tools/archgen/osm/teotihuacan.json), the ground from the DEM
# (code/tools/archgen/osm/teotihuacan-dem.json, dem.py) as a gentle profile rising 30 m from the Ciudadela to the Moon.
#   THE FRAME: the AVENUE OF THE DEAD runs 15.5 deg east of north; here it runs along -z (north = -z, the frame turned
#   -15.5 deg: osmplan.Site yaw), its middle line x 0. 2.3 km of it are built: the Plaza of the Moon to the Ciudadela.
#   THE AVENUE: 40 m between the platforms that line it; north of the Sun a long gentle rise; south of it six SUNKEN
#   PLAZAS between CROSS WALLS (OSM's stair lines and plaza areas), each wall climbed by a stair from either side, so the
#   avenue steps up toward the north; the altars in the plazas' middles.
#   TALUD-TABLERO (mesoamerica.tt_stack): every platform a stack of stages, a leaning talud under an upright framed tablero,
#   its stair with alfardas and their dados facing the avenue (or its plaza).
#   THE PYRAMID OF THE SUN (OSM: 225 x 221 m; 66 m today): five talud bodies as Batres restored them (the fourth terrace
#   his), the summit platform; the ADOSADA platform before its west face, three talud-tablero stages; its stair from the
#   plaza over the Adosada to the summit (238 steps), double on the first body; the plaza before it, its front platform
#   on the avenue, the altar.
#   THE PYRAMID OF THE MOON (OSM: ~140 x 150 with its adosada; 43 m): four talud bodies; before them the ADOSADA in five
#   talud-tablero stages, its middle stepping out with the stair (walked to its top, the way visitors go) and on up to the
#   summit; the PLAZA OF THE MOON with its altar, the Building of the Altars, and the ring of platforms round it (OSM's 12
#   pyramids and platforms); the PALACE OF QUETZALPAPALOTL at its south-west corner as a simpler mass: the platform, the
#   pillared patio under its portico roof, merlons.
#   THE CIUDADELA (OSM: 395 x 402 m): the four enclosing platforms with their 15 small pyramids (4 west, 4 north, 4 south,
#   3 east), the great stair from the avenue, the plaza with its altar; the TEMPLE OF THE FEATHERED SERPENT (66 x 65 m,
#   six talud-tablero stages, 19 m), its west stair; on the tableros of its west face the alternating FEATHERED SERPENT
#   heads in their feather collars and the WAR-SERPENT HEADDRESSES (mesoamerica.serpent_head / war_headdress), serpent
#   heads on the alfardas; the later ADOSADA built in front of it, the trench dug between them where the facade is seen.
#   SIMPLIFIED: the apartment compounds (Palacio del Sol, Conjunto Plaza Oeste, Superpuestos...) are low plinths walled
#   round; the San Juan river's channel and the Great Compound across from the Ciudadela are not built; the reliefs of the
#   taluds (the undulating serpent bodies, shells) are not modelled.
#     python3 code/tools/archgen/teotihuacan.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, merlon_ring, door, FLAT
from osmplan import Site, ATTRIBUTION
from dem import CREDIT, Grid, nested, ground_parts
from geom import min_rect, area2, inside, clip
from inca import simplify
from mesoamerica import frame, yaw_facing, tt_stack, stair, talud_bodies, serpent_head, war_headdress

D = Doc(); add = D.add
NAME = "teotihuacan"
Q = math.pi / 2
W_, E_, N_, S_ = -Q, Q, math.pi, 0.0            # yaws turning a piece's front (local +z) west, east, north, south
OSM = Site("teotihuacan", origin=(19.69152, -98.84596), yaw=-15.5)
OX = 31.5                                       # (the avenue's middle line lies at OSM x -31.5)
BY = {f.id: f for f in OSM.features}
def pts_of(fid): return [(r4(x + OX), r4(z)) for x, z in BY[fid].outer]
def bbox(fid):
    P = pts_of(fid); xs = [p[0] for p in P]; zs = [p[1] for p in P]
    return min(xs), min(zs), max(xs), max(zs)

# ======================================================================== THE GROUND
# the valley's profile along the avenue from the DEM (medians across it, the pyramids left out), metres over the
# Ciudadela: breaks on the coarse grid's 40 m lattice
PROFILE = [(-1080, 29.5), (-840, 26.5), (-680, 26.5), (-40, 17.0), (0, 16.0), (120, 13.5), (200, 10.5), (320, 6.5), (400, 4.5),
           (600, 2.5), (680, 1.0), (760, 0.0), (1280, 0.0)]
def S(z):
    for (z0, h0), (z1, h1) in zip(PROFILE, PROFILE[1:]):
        if z <= z1: return h0 + (h1 - h0) * max(0.0, (z - z0) / (z1 - z0))
    return PROFILE[-1][1]
def dS(z, e=.5): return (S(z + e) - S(z - e)) / (2 * e)
# the SUNKEN PLAZAS of the avenue south of the Sun (OSM's plaza areas between the stair lines) and their floors
PLAZAS = [(-7.7, 93.2, 16.0), (107.3, 190.3, 13.0), (204.1, 324.5, 9.0), (341.4, 414.6, 5.5), (431.7, 555.0, 4.0), (570.9, 638.0, 2.8)]
WALLS = [(-15.3, -10.8), (95.9, 104.4), (192.0, 200.6), (327.5, 337.5), (417.7, 427.7), (559.6, 566.8), (639.0, 645.0)]
PEXT = [(WALLS[k][1], WALLS[k + 1][0], h) for k, (z0, z1, h) in enumerate(PLAZAS)]     # (each plaza's floor runs to the walls' feet)
def stepped(z):
    for z0, z1, h in PEXT:
        if z0 <= z <= z1: return h
    return min(S(z), *(h for z0, z1, h in PLAZAS if z0 - 20 < z < z1 + 20)) if any(z0 - 20 < z < z1 + 20 for z0, z1, h in PLAZAS) else S(z)
def ground(x, z):
    if -80 <= z <= 680:
        t = min(1.0, max(0.0, (abs(x) - 60) / 40))
        return stepped(z) * (1 - t) + S(z) * t
    return S(z)
COARSE = Grid((-260.0, -1080.0, 500.0, 1280.0), 40.0, lambda x, z: S(z))
FINE, gy = nested(COARSE, [((-100.0, -80.0, 100.0, 680.0), 10.0)], ground)
ground_parts(add, COARSE, FINE, lambda x, z, s: "valley", 0.0, prefix="ground", kinds=("valley",), base=-1.0,
             about=f"the valley floor, rising gently north ({CREDIT}): 30 m from the Ciudadela to the Plaza of the Moon")

SLABS = []                                      # (x0, z0, x1, z1, top(z)): the walked floors laid on the ground
def gtop(x, z):
    h = gy(x, z)
    for test, f in SLABS:
        if test(x, z): h = max(h, f(z))
    return h
def base_under(pts, extra=()):
    return min(gtop(x, z) for x, z in list(pts) + list(extra))
def slab(name, x0, z0, x1, z1, top, sz=0.0, about=None, sink=.4):
    """a walked floor (x0..x1, z0..z1) with its top at `top` in its middle, rising sz a metre along z"""
    zc = (z0 + z1) / 2
    lo = top - abs(sz) * (z1 - z0) / 2 - sink
    add(name, {"type": "prism", "plan": {"rect": [r4(x1 - x0), r4(z1 - z0)]}, "height": r4(top - lo), **({"slope": [0, r4(sz)]} if sz else {}),
               "walked": True, "at": [[r4((x0 + x1) / 2), r4(lo), r4(zc), 0]]}, about)
    SLABS.append((lambda x, z: x0 <= x <= x1 and z0 <= z <= z1, lambda z, t=top, s=sz, c=zc: t + s * (z - c)))

# ======================================================================== THE AVENUE OF THE DEAD
AV = 40.0                                       # (half its width between the platforms' feet)
def strip(name, z0, z1, about=None):
    zc = (z0 + z1) / 2
    slab(name, -AV, z0, AV, z1, S(zc) + .12, dS(zc), about)
strip("avenue north", -662.0, -40.0, "the AVENUE OF THE DEAD, 40 m wide, rising gently north from the Sun to the Plaza of the Moon")
strip("avenue north 2", -40.0, -13.0)
for k, (z0, z1, h) in enumerate(PEXT):
    slab(f"sunken plaza {k + 1}", -40.0, z0, 40.0, z1, h + .1, about="the SUNKEN PLAZAS: the avenue between its cross walls, each floor lower than the last going south" if k == 0 else None)
strip("avenue south", 641.0, 680.0); strip("avenue south 2", 680.0, 760.0)
slab("avenue south 3", -AV, 760.0, AV, 1240.0, .12)
YM = 26.5
slab("moon plaza", -86.0, -834.0, 86.0, -662.0, YM + .12, about="the PLAZA OF THE MOON")
YP = S(-165) + .5
slab("sun plaza", 27.0, -208.0, 112.0, -123.0, YP, about="the plaza before the Sun")
slab("ciudadela plaza", 77.0, 904.0, 359.0, 1159.0, .15, about="the Ciudadela's great plaza, sunk within its platforms")
RECTS = []                                      # (cx, cz, w, l, yaw) of every platform: a stair must not run into another
def in_rect(x, z, R, m=0.0):
    cx, cz, w, l, yaw = R; c, s = math.cos(yaw), math.sin(yaw)
    lx, lz = (x - cx) * c - (z - cz) * s, (x - cx) * s + (z - cz) * c
    return abs(lx) <= w / 2 + m and abs(lz) <= l / 2 + m

LIP = .22   # (tt_stack's frame `out`: the top frame is a stair's last step)


def stair_fit(cx, cz, a, top, edge, Y0, rise=.24, run=.30):
    """where a stair from a top edge comes down to the floor before it: (its foot's floor y, its height, its foot)"""
    F = frame(cx, cz, a); Yf = Y0
    for _ in range(5):
        n = max(1, math.ceil((top - Yf) / rise - .05)); L = n * run
        foot = F(0, edge + L)
        Yf = gtop(*F(0, edge + L + .6))
    return Yf, top - Yf, foot, L

# the CROSS WALLS: a talud-tablero bank across the avenue, its stair down into the plaza either side
for k, (z0, z1) in enumerate(WALLS):
    north = gtop(0, z0 - 1); south = gtop(0, z1 + 1)
    top = max(north, south) + 1.8; lo = min(north, south)
    H = top - lo; tiers = 1 if H < 3.4 else 2
    h = H / tiers; b = h * .4 * .55; o = b + .7; dh = b + o * (tiers - 1)
    d = (z1 - z0) + 2 * dh
    st = tt_stack(add, f"cross wall {k + 1}", [[0, r4(lo - .1), r4((z0 + z1) / 2), S_]], 80.0, r4(d), r4(H + .1), tiers,
                  about="the CROSS WALLS that step the avenue up toward the north: talud and tablero, a stair up from either side" if k == 0 else None)
    edge = d / 2 - dh + LIP; zc = (z0 + z1) / 2
    for nm, a, y0 in (("south", S_, lo), ("north", N_, north)):
        Yf, Hs, _, _ = stair_fit(0, zc, a, top, edge, y0)
        stair(add, f"cross wall {k + 1} stair {nm}", 0, Yf, zc, a, Hs, edge, 20.0)
    RECTS.append((0.0, zc, 80.0, d, 0.0))

# ======================================================================== PLATFORMS ON THE SURVEY
def facing_rect(pts, toward):
    """the outline's min_rect turned so its front (local +z) looks most nearly toward `toward` (a point, or ('dir', fx, fz))"""
    cx, cz, w, l, yaw = min_rect(pts)
    fx, fz = (toward[1], toward[2]) if toward[0] == "dir" else (toward[0] - cx, toward[1] - cz)
    best = max(range(4), key=lambda k: math.sin(yaw + k * Q) * fx + math.cos(yaw + k * Q) * fz)
    if best % 2: w, l = l, w
    return cx, cz, w, l, yaw + best * Q

def platform(name, pts, toward, H=None, tiers=None, sw=None, stairs=(0,), about=None, walked=True, R=None):
    """a talud-tablero platform on an outline, its stair(s) on the front (0) and as asked the sides (1 right, 2 back, 3
    left) -- or, where another platform stands in a stair's way, on the next free side"""
    cx, cz, w, l, yaw = R or facing_rect(pts, toward)
    me = (cx, cz, w, l, yaw)
    area = w * l
    if H is None: H = max(2.4, min(8.0, .2 * math.sqrt(area) + 1.0))
    if tiers is None: tiers = 1 if H < 3.2 else 2 if H < 5.5 else 3
    F = frame(cx, cz, yaw)
    Y = base_under(pts, [F(0, l / 2 + 4)]) - .1
    h = H / tiers; b = h * .4 * .55; dh = b + (b + .7) * (tiers - 1) - LIP   # (the stair's head past the top frame)
    plan = []
    for k in (stairs if len(stairs) > 1 else [stairs[0], 1, 3, 2]):
        a = yaw + [0, Q, math.pi, -Q][k]
        across = w if k % 2 == 0 else l
        depth = l if k % 2 == 0 else w
        wd = sw or max(2.6, min(14.0, across * .3))
        Yf, Hs, foot, L = stair_fit(cx, cz, a, Y + H, depth / 2 - dh, Y)
        G = frame(cx, cz, a)
        probe = [G(u, depth / 2 - dh + t * L) for t in (.5, 1.0) for u in (-wd / 2, 0, wd / 2)] + [G(u, depth / 2 - dh + L + 2.0) for u in (-wd / 2, 0, wd / 2)]
        if any(in_rect(x, z, Rr, .3) for Rr in RECTS if Rr != me for x, z in probe): continue
        if any(gtop(*G(u, depth / 2 - dh + t * L)) > Yf + Hs * (1 - t) + .2 for t in (.3, .5, .7, .9, 1.0) for u in (-wd / 2, wd / 2)): continue
        if any(abs(gtop(*G(u, depth / 2 - dh + L + t)) - Yf) > (.25 if u else .06) for t in (.3, 1.0, 1.9) for u in (-wd / 2, 0, wd / 2)): continue   # (one floor before it)
        sx, sz = G(0, depth / 2 - dh + L / 2 + 1.0)
        plan.append((k, a, depth, wd, Yf, Hs))
        RECTS.append((sx, sz, wd + 2 * max(.8, min(2.4, wd * .12)), L + 2.0, a))      # (a later stair keeps clear of it)
        if len(stairs) == 1: break
    walked = walked and bool(plan)
    st = tt_stack(add, name, [[r4(cx), r4(Y), r4(cz), round(yaw, 6)]], r4(w), r4(l), r4(H), tiers, walked=walked, about=about)
    for k, a, depth, wd, Yf, Hs in plan:
        stair(add, f"{name} stair{'' if k == 0 else ' ' + str(k)}", cx, Yf, cz, a, Hs, depth / 2 - dh, wd)
    return st, (cx, cz, w, l, yaw, Y)

WALLJOBS = []
def compound(name, P, about=None):
    """an apartment compound as a simpler mass: a low plinth on its outline P, sloping with the ground (a floor others
    stand on: SLABS), walled round with gaps at the corners -- the walls later (compound_walls), clear of the platforms"""
    k = max(range(len(P)), key=lambda i: math.dist(P[0], P[i]))       # (a closed ring: simplified as two open halves)
    P = simplify(P[:k + 1], 1.6)[:-1] + simplify(P[k:] + [P[0]], 1.6)[:-1]
    side = 1 if sum(p[0] for p in P) > 0 else -1
    P = [tuple(q) for q in clip(P, lambda q: side * q[0] - 40.5)]      # (kept off the avenue's floor)
    if area2(P) > 0: P = list(reversed(P))
    cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P)
    top = gtop(cx, cz) + .42; sz = dS(cz)
    lo = min(gtop(x, z) for x, z in P) - .3
    add(name, {"type": "prism", "plan": {"points": [[r4(x - cx), r4(z - cz)] for x, z in P]}, "height": r4(top - lo), **({"slope": [0, r4(sz)]} if abs(sz) > 1e-4 else {}),
               "walked": True, "at": [[r4(cx), r4(lo), r4(cz), 0]]}, about)
    SLABS.append((lambda x, z, P=P: inside(x, z, P), lambda z, t=top, s=sz, c=cz: t + s * (z - c)))
    WALLJOBS.append((name, P, top, sz, cz))

def compound_walls():
    for name, P, top, sz, cz in WALLJOBS:
        for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
            L = math.dist(a, b)
            if L < 5: continue
            mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0])
            nx, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L          # (inward: the outline turned z toward x, area2 < 0)
            wx, wz = mx + nx * .6, mz + nz * .6
            if not all(inside(x, z, P) for x, z in ((wx + nx * .5, wz + nz * .5), (wx - nx * .5, wz - nz * .5))): continue
            if any(in_rect(x, z, Rr, 5.0) for Rr in RECTS for x, z in ((wx, wz), (a[0] + nx * .6, a[1] + nz * .6), (b[0] + nx * .6, b[1] + nz * .6))): continue
            add(f"{name} wall {i + 1}", {"type": "box", "width": r4(L - 3.0), "length": .9, "height": 1.9, "flatRoof": True,
                                         "at": [[r4(wx), r4(top + sz * (wz - cz) - .25), r4(wz), round(yaw, 6)]]})
    WALLJOBS.clear()

SPECIAL = {148480246, 3373254, 157389005, 219752876, 157389004, 157387739, 157387740, 157387743, 549190110,
           157389001, 157389003, 157387742, 407602541, 1074006690}
MOON_PLAZA_C = (-2.5, -737.0)
CIUD = (37.0, 829.0, 432.0, 1231.0)
def survey_platforms():
    todo = []
    for f in OSM.features:
        if not f.closed or f.id in SPECIAL or f.tags.get("historic") != "ruins" or f.tags.get("building") not in ("yes", "pyramid"): continue
        x0, z0, x1, z1 = bbox(f.id)
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        if not (-150 < cx < 130 and -1000 < cz < 660): continue
        P = pts_of(f.id)
        toward = MOON_PLAZA_C if -840 < cz < -620 else ("dir", -1.0 if cx > 0 else 1.0, 0.0)
        todo.append((P, toward, facing_rect(P, toward)))
    RECTS.extend(R for _, _, R in todo)
    for n, (P, toward, R) in enumerate(todo):
        platform(f"platform {n + 1}", P, toward, R=R,
                 about=("the platforms lining the avenue and ringing the Plaza of the Moon, where the survey draws them: "
                        "talud-tablero stages, their stairs to the avenue or the plaza") if n == 0 else None)
    return len(todo)
for nm, fid in (("palacio del sol", 219752876), ("viviendas de los sacerdotes", 157389004), ("conjunto plaza oeste", 157387739),
                ("edificios superpuestos", 157387740), ("grupo viking", 157387743), ("east compound", 549190110)):
    compound(nm, pts_of(fid), about="the APARTMENT COMPOUNDS along the avenue, as simpler masses: a low plinth on the survey's outline, walled round" if fid == 219752876 else None)

NPLAT = survey_platforms()
# the ALTARS in the plazas' middles: low square platforms with a stair on every side
for nm, fid in (("moon plaza altar", 157389001), ("sun plaza altar", 157387742), ("sunken plaza altar 3", 407602541),
                ("sunken plaza altar 5", 1074006690)):
    platform(nm, pts_of(fid), ("dir", 0.0, 1.0), H=2.2, tiers=1, sw=4.0, stairs=(0, 1, 2, 3),
             about="the ALTARS in the plazas' middles: a low talud-tablero platform with a stair on each side" if fid == 157389001 else None)
platform("building of the altars", pts_of(157389003), ("dir", 0.0, 1.0), H=3.0, tiers=1, sw=5.0, stairs=(0, 1, 3),
         about="the Building of the Altars before the Moon's stair")
compound_walls()

# ======================================================================== THE PLAZA AND PYRAMID OF THE MOON
MX, MZ, MW, MD = -3.0, -929.0, 138.0, 120.0     # the main body's foot (OSM: x -75..69, z -989..-869)
BOD = [(12.0, 11.5, 2.5), (11.0, 10.5, 2.5), (10.0, 9.5, 2.5), (10.0, 9.5, 0.0)]
mb = talud_bodies(add, "moon body", MX, YM - .1, MZ, S_, MW, MD, BOD,
                  about="the PYRAMID OF THE MOON: four talud bodies, 43 m to its summit platform")
MOON_TOP = YM - .1 + mb[-1][0]
def moon_face(y):
    """how far in from the main body's front foot its face stands at y over the foot"""
    inset, y0 = 0.0, 0.0
    for h, run, ter in BOD:
        if y <= y0 + h: return inset + (y - y0) * run / h
        inset += run + ter; y0 += h
    return inset
# its ADOSADA: the wide lower part (four stages, 99 m) and the middle stepping out with the stair (five, 55 m)
def adosada(name, xc, w, front, H, tiers, walked, about=None):
    h = H / tiers; b = h * .4 * .55; o = b + 1.1; dh = b + o * (tiers - 1)
    back = MZ + MD / 2 - moon_face(H + .1) - .5                # (its top meets the main body's face)
    d = front - back + dh
    zc = front - d / 2
    st = tt_stack(add, name, [[r4(xc), r4(YM - .05), r4(zc), S_]], r4(w), r4(d), r4(H), tiers, walked=walked, terrace=1.1, about=about)
    return st, zc, d
ma, _, _ = adosada("moon adosada", -3.5, 99.0, -867.0, 16.8, 4, False,
                   about="the Moon's ADOSADA, the platform built against its front: talud and tablero, five stages in the middle")
mf, mfz, mfd = adosada("moon adosada front", -2.5, 55.0, -834.0, 21.0, 5, True)
MF_TOP = YM - .05 + 21.0
stair(add, "moon stair", -2.5, YM + .12, mfz, S_, MF_TOP - YM - .12, mfd / 2 - mf.dh, 16.0, run=.25,
      about="the broad stair up the adosada from the plaza (climbed by visitors to its top)", lip=LIP)
stair(add, "moon summit stair", MX, MF_TOP, MZ, S_, MOON_TOP - MF_TOP, MD / 2 - mb[-1][3], 9.0, run=.34,
      about="the stair on up the main body to the summit")

# ======================================================================== THE PALACE OF QUETZALPAPALOTL
QP = pts_of(157389005)
QY = gtop(-130, -680) + 1.2
if area2(QP) > 0: QP = list(reversed(QP))
qlo = min(gtop(x, z) for x, z in QP) - .3
add("quetzalpapalotl platform", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in QP]}, "height": r4(QY - qlo), "walked": True,
                                 "at": [[0, r4(qlo), 0, 0]]},
    "the PALACE OF QUETZALPAPALOTL on its platform at the plaza's south-west corner (OSM outline), a simpler mass")
stair(add, "quetzalpapalotl stair", -96.0, gtop(-80, -670), -670.0, E_, QY - gtop(-80, -670), 12.0, 10.0, rise=.2, run=.3, steep=False)
PX, PZ, PS, PT, PH = -122.5, -677.5, 29.0, .9, 5.2         # the palace block round its patio: its middle, side, walls, height
add("quetzalpapalotl walls", {"type": "enclosure", "plan": {"rect": [PS, PS]}, "thickness": PT, "height": PH, "glass": False,
                              "faces": {"0": [], "1": [door(0, 3.2, 3.2, FLAT)], "2": [], "3": []},
                              "at": [[PX, r4(QY), PZ, 0]]}, "its walls round the patio, the door from the plaza")
PI = 15.0                                                  # the patio's side, its pillars round it
pil = []
for k in range(4):
    t = -PI / 2 + PI * k / 3
    pil += [[r4(PX + t), r4(QY), r4(PZ + s * PI / 2), 0] for s in (-1, 1)]
    if 0 < k < 3: pil += [[r4(PX + s * PI / 2), r4(QY), r4(PZ + t), 0] for s in (-1, 1)]
add("quetzalpapalotl pillars", {"type": "box", "width": 1.3, "length": 1.3, "height": r4(PH - .5), "at": pil},
    "the PILLARS round the patio, carved with the quetzal-butterfly (twelve)")
inner = PS / 2 - PT
dd = inner - PI / 2 + .65                                   # (the portico roof's depth: wall to the pillars' outer faces)
add("quetzalpapalotl roof", {"type": "box", "width": r4(PS - 2 * PT), "length": r4(dd), "height": .5, "flatRoof": True,
                             "at": [[PX, r4(QY + PH - .5), r4(PZ + s * (PI / 2 - .65 + dd / 2)), 0] for s in (-1, 1)]},
    "the portico roofs round the patio, restored")
add("quetzalpapalotl roof 2", {"type": "box", "width": r4(dd), "length": r4(PI - 1.3), "height": .5, "flatRoof": True,
                               "at": [[r4(PX + s * (PI / 2 - .65 + dd / 2)), r4(QY + PH - .5), PZ, 0] for s in (-1, 1)]})
merlon_ring(add, "quetzalpapalotl merlons", [PS - .3, PS - .3], r4(QY + PH), PX, PZ, h=1.0, mw=.9, step=2.2, t=.5,
            about="the stepped merlons along the roof's edge")

# ======================================================================== THE PYRAMID OF THE SUN
SX, SZ, SW, SD = 249.5, -162.5, 225.0, 221.0    # OSM: x 137..362, z -273..-52
YS = gtop(SX - SW / 2, -52.0) - .3
SUN = [(21.0, 21.0, 6.0), (15.0, 15.0, 11.0), (9.0, 9.0, 6.0), (13.0, 13.0, 8.5), (8.0, 8.0, 0.0)]
sb = talud_bodies(add, "sun body", SX, YS, SZ, W_, SD, SW, SUN,
                  about="the PYRAMID OF THE SUN: five talud bodies as restored (225 m at the foot, 66 m), the summit platform")
SUN_TOP = YS + sb[-1][0]
# the plaza before it and its front platform on the avenue
fp = tt_stack(add, "sun plaza front", [[23.0, r4(S(-165) - .1), -165.5, W_]], 85.0, 9.0, r4(YP + 2.2 - S(-165) + .1), 1,
              about="the platform along the avenue closing the Sun's plaza")
FPT = YP + 2.2
stair(add, "sun plaza front stair", 23.0, S(-165) + .12, -165.5, W_, FPT - S(-165) - .12, 4.5 - fp.dh, 14.0, lip=LIP)
stair(add, "sun plaza front stair back", 23.0, YP, -165.5, E_, FPT - YP, 4.5 - fp.dh, 14.0, lip=LIP)
# its ADOSADA, the platform before the west face: three stages, its top meeting the pyramid's face
AH = 11.0
ah = AH / 3; ab = ah * .4 * .55; ao = ab + .7; adh = ab + 2 * ao
aback = (SX - SW / 2) + (YP + AH - YS) + .8                 # (the body's face at the adosada's top: 45 degrees)
afront = 112.0
ad = (aback + adh) - afront
acx = afront + ad / 2
tt_stack(add, "sun adosada", [[r4(acx), r4(YP - .05), SZ, W_]], 88.0, r4(ad), AH, 3,
         about="the ADOSADA, the platform before the Sun's west face: three talud-tablero stages")
stair(add, "sun stair 0", acx, YP - .06, SZ, W_, AH + .01, ad / 2 - adh, 18.0, lip=LIP)   # (its foot a hair into the plaza: the walk meets its first step level)
# the STAIR up the bodies: double on the first, single above (238 steps in all)
yb, prev = YP - .05 + AH, YS
for k, (y, tw, td, inset) in enumerate(sb):
    edge = SW / 2 - inset
    Hk = YS + y - yb
    if k == 0:
        for s, nm in ((-1, "a"), (1, "b")):
            stair(add, f"sun stair 1{nm}", SX + 0, yb, SZ + s * 7.5, W_, Hk, edge, 7.0, alfarda=1.0,
                  about="the stair up the west face: double on the first body, then single to the summit" if s < 0 else None)
    else:
        stair(add, f"sun stair {k + 1}", SX, yb, SZ, W_, Hk, edge, 10.0, alfarda=1.0)
    yb = YS + y

# the SUN'S ENCLOSURE: the low talud-walled platform round its foot on the north, east and south (~350 m across, OSM: the
# footway in the patio between, the wall along its east), open to the plaza on the west; its top walked, a stair down
# into the patio on each run (the east run in three, stepping down with the ground)
def sun_enclosure():
    runs = [("north", (125.0, -320.0, 402.0, -296.0), (263.5, -308.0, 277.0, 24.0, 0.0)),
            ("east 1", (378.0, -296.0, 402.0, -204.0), (390.0, -250.0, 92.0, 24.0, W_)),
            ("east 2", (378.0, -204.0, 402.0, -112.0), (390.0, -158.0, 92.0, 24.0, W_)),
            ("east 3", (378.0, -112.0, 402.0, -19.0), (390.0, -65.5, 93.0, 24.0, W_)),
            ("south", (185.0, -19.0, 402.0, 5.0), (293.5, -7.0, 217.0, 24.0, N_))]
    for k, (nm, (x0, z0, x1, z1), R) in enumerate(runs):
        pts = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        edge = [(x0 + (x1 - x0) * t, z) for t in (0, .25, .5, .75, 1) for z in (z0, z1)] + \
               [(x, z0 + (z1 - z0) * t) for t in (.25, .5, .75) for x in (x0, x1)]
        top = max(gtop(x, z) for x, z in edge) + 2.6
        Y = min(gtop(x, z) for x, z in edge) - .1
        platform(f"sun enclosure {nm}", pts, (SX, SZ), H=r4(top - Y), tiers=1, sw=10.0, R=R,
                 about="the SUN'S ENCLOSURE: a low talud-walled platform round its foot on the north, east and south, "
                       "open to the plaza on the west (its top walked, stairs down into the patio)" if k == 0 else None)
sun_enclosure()

# ======================================================================== THE CIUDADELA
YC = 0.0
CH = 6.0
cw = tt_stack(add, "ciudadela west", [[57.0, -.2, 1030.0, W_]], 402.0, 40.0, CH, 2,
              about="the CIUDADELA's enclosing platforms (OSM: 395 x 402 m), talud and tablero, fifteen small pyramids on them")
cn = tt_stack(add, "ciudadela north", [[244.5, -.2, 866.5, S_]], 375.0, 75.0, CH, 2)
cs = tt_stack(add, "ciudadela south", [[244.5, -.2, 1195.0, N_]], 375.0, 72.0, CH, 2)
ce = tt_stack(add, "ciudadela east", [[395.5, -.2, 1031.5, W_]], 295.0, 73.0, CH, 2)
stair(add, "ciudadela stair", 57.0, gtop(30, 1026), 1026.0, W_, CH - .2 - gtop(30, 1026), 20.0 - cw.dh, 30.0,
      about="the great stair up from the avenue", lip=LIP)
stair(add, "ciudadela stair inner", 57.0, .15, 1026.0, E_, CH - .35, 20.0 - cw.dh, 30.0, lip=LIP)
SP = [("w", 50.5, 941.9, E_), ("w", 50.5, 998.3, E_), ("w", 50.5, 1055.9, E_), ("w", 50.5, 1112.4, E_),
      ("n", 105.6, 851.5, S_), ("n", 159.5, 851.5, S_), ("n", 209.8, 851.5, S_), ("n", 257.9, 851.5, S_),
      ("s", 109.9, 1207.5, N_), ("s", 165.3, 1207.5, N_), ("s", 213.5, 1207.5, N_), ("s", 262.0, 1207.5, N_),
      ("e", 403.9, 983.7, W_), ("e", 403.9, 1032.0, W_), ("e", 403.9, 1081.2, W_)]
PYR = 21.0; PH7 = 7.0
pst = tt_stack(add, "ciudadela pyramids", [[x, CH - .3, z, yaw] for _, x, z, yaw in SP], PYR, PYR, PH7, 3,
               about="the fifteen small pyramids on the platforms (OSM), each facing the plaza, its stair down its front")
for k, (side, x, z, yaw) in enumerate(SP):
    stair(add, f"ciudadela pyramid stair {k + 1}", x, CH - .2, z, yaw, PH7 - .1, PYR / 2 - pst.dh, 7.0, alfarda=1.0, lip=LIP)
    if side == "w": continue
    # the platform's inner face below: a stair down to the plaza before each pyramid
    st = {"n": cn, "s": cs, "e": ce}[side]; F = frame(x, z, yaw)
    depth = {"n": 75.0, "s": 72.0, "e": 73.0}[side]
    px, pz = {"n": (x, 866.5), "s": (x, 1195.0), "e": (395.5, z)}[side]
    stair(add, f"ciudadela platform stair {k + 1}", px, .15, pz, yaw, CH - .35, depth / 2 - st.dh, 10.0, lip=LIP)
platform("ciudadela altar", pts_of(157051116), ("dir", 0.0, 1.0), H=2.4, tiers=1, sw=5.0, stairs=(0, 1, 2, 3),
         about="the altar in the middle of the plaza")
# the two apartment compounds north and south of the temple: low walled plinths
for nm, (x0, z0, x1, z1) in (("ciudadela north compound", (270.0, 908.0, 346.0, 994.0)), ("ciudadela south compound", (270.0, 1067.0, 346.0, 1155.0))):
    compound(nm, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
compound_walls()

# ======================================================================== THE TEMPLE OF THE FEATHERED SERPENT
TX, TZ, TW, TD = 295.0, 1030.5, 65.0, 66.0      # OSM: x 262..328, z 998..1063; its front west
TT, THH, TTB = 6, 19.2, .66
tfs = tt_stack(add, "temple of the feathered serpent", [[TX, .1, TZ, W_]], TW, TD, THH, TT, tablero=TTB, terrace=2.0, out=.3,
               about="the TEMPLE OF THE FEATHERED SERPENT (Quetzalcoatl, c. 200 AD): six talud-tablero stages, 19 m, its "
                     "west front the frieze of serpent heads")
TSW, TAL = 18.0, 1.8
names, tfoot = stair(add, "feathered serpent stair", TX, .09, TZ, W_, THH + .01, TD / 2 - tfs.dh, TSW, alfarda=TAL, run=.27,
                     about="its stair up the west front between the alfardas with their serpent heads", lip=LIP)
F = frame(TX, TZ, W_)
SPLACE, HPLACE = [], []
for i, (rw, rd, y0, y1) in enumerate(tfs.rows[:5]):
    yc = .1 + (y0 + y1) / 2
    x = TSW / 2 + TAL + 1.9; k = 0
    while x < rw / 2 - 1.2:
        for s in (-1, 1):
            px, pz = F(s * x, rd / 2)
            (SPLACE if (k + i) % 2 == 0 else HPLACE).append([r4(px), r4(yc), r4(pz), W_])
        x += 3.5; k += 1
serpent_head(add, "serpent heads", SPLACE, s=.86, proud=.3,
             about="the FEATHERED SERPENT heads of the west front, coming out of their collars of feathers on every tablero")
war_headdress(add, "headdresses", HPLACE, s=1.0,
              about="between them the WAR-SERPENT HEADDRESSES (Cipactli), the two rings over the brow")
# the serpent heads on the alfardas, looking out sideways at each stage
AL = []
L = tfoot - (TD / 2 - tfs.dh) - LIP
for i, (rw, rd, y0, y1) in enumerate(tfs.rows):
    lz = rd / 2 + 1.2
    if lz > tfoot - 1.5: continue
    ytop = .15 + (THH - .05) * (tfoot - lz) / L + .55
    for s in (-1, 1):
        px, pz = F(s * (TSW / 2 + TAL), lz)
        AL.append([r4(px), r4(ytop - .9), r4(pz), 0.0 if s > 0 else math.pi])
serpent_head(add, "alfarda heads", AL, s=.62, about="the serpent heads on the stair's alfardas")
# the later ADOSADA built against its front, and the trench between them where the facade shows
tadf, tadb = 223.0, 250.0
tad = tt_stack(add, "feathered serpent adosada", [[r4((tadf + tadb) / 2), .1, 1028.5, W_]], 51.0, tadb - tadf, 12.8, 4,
               about="the ADOSADA built over the temple's front a century later (OSM), the trench between them")
stair(add, "feathered serpent adosada stair", (tadf + tadb) / 2, .15, 1028.5, W_, 12.75, (tadb - tadf) / 2 - tad.dh, 14.0, lip=LIP)

# ======================================================================== WRITE
D.build.sort(key=lambda n: (0 if n.startswith("ground") else 1, min(p[1] for p in D.parts[n].get("at", [[0, 0, 0, 0]])) if D.parts[n].get("at") else -9))
LATE = [n for n in D.parts if n.startswith(("serpent heads", "headdresses", "alfarda heads"))]
D.build = [n for n in D.build if n not in LATE] + LATE
TOP = SUN_TOP
D.write(f"assets/architecture/{NAME}.json", "Teotihuacan: the Avenue of the Dead, the Sun, the Moon and the Ciudadela",
        "TEOTIHUACAN (c. 100 BC - 550 AD), as restored, on its survey (OSM: " + ATTRIBUTION + "; " + CREDIT + "): the AVENUE OF THE "
        "DEAD 2.3 km from the Plaza of the Moon to the Ciudadela, 40 m wide, lined with talud-tablero platforms, stepping up "
        "north through six sunken plazas between cross walls; the PYRAMID OF THE SUN (225 x 221 m, %.0f m), five talud bodies, "
        "its Adosada and the stair to the summit; the PYRAMID OF THE MOON (%.0f m) with its adosada, its plaza ringed by "
        "platforms, the altar; the Palace of Quetzalpapalotl's pillared patio; the CIUDADELA's platforms with fifteen small "
        "pyramids, and the TEMPLE OF THE FEATHERED SERPENT with the serpent heads and war-serpent headdresses of its west "
        "front behind the later Adosada. Simplified: the apartment compounds as walled plinths; the river, the Great Compound "
        "and the taluds' reliefs left out. (code/tools/archgen/teotihuacan.py)" % (SUN_TOP - YS, MOON_TOP - YM),
        era="100 BC - 550 AD", region="Mexico",
        facts={"sun": {"parts": ["sun body *"], "top": round(SUN_TOP - YS, 1), "length": 225, "src": "INAH (66 m, 224 m); OSM way 3373254"},
               "moon": {"parts": ["moon body *"], "top": round(MOON_TOP - YM, 1), "src": "INAH (43-45 m); OSM way 148480246"},
               "feathered serpent": {"parts": ["temple of the feathered serpent"], "top": THH, "length": 66, "src": "Wikipedia (six levels, 20 m); OSM way 16126827"},
               "ciudadela": {"length": 402, "src": "OSM way 27519349"}, "avenue": {"width": 40, "src": "published; OSM"}},
        signature=["sun body 1", "sun adosada", "sun stair 1a", "moon body 1", "moon adosada front", "moon stair", "avenue north",
                   "cross wall 1", "sunken plaza 1", "temple of the feathered serpent", "serpent heads collar", "headdresses block",
                   "ciudadela pyramids", "quetzalpapalotl pillars", "moon plaza altar"])
STONE = [n for n in D.build if not n.startswith("ground")]
TABLERO = [n for n in D.build if " frame " in n]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Teotihuacan", "building": f"architecture/{NAME}",
    "_about": "Teotihuacan (code/tools/archgen/teotihuacan.py): grey-brown volcanic stone and tezontle set in clay with the small "
              "chinked stones of the restorations, the tableros' frames; the avenue's and plazas' packed earth; the valley's dry "
              "grass; the Feathered Serpent's carved heads in a paler stone.",
    "stone": {"color": "#7d7064", "accent": "#6b5f55", "pat": "rubble"},
    "rules": [
        {"parts": [n for n in D.build if n.startswith("ground")], "pattern": "materials/grass", "palette": ["#81764f", "#8c8058", "#766f49", "#948862"], "_about": "the dry valley grass"},
        {"parts": [n for n in D.build if n.startswith(("avenue", "sunken plaza", "moon plaza", "sun plaza", "ciudadela plaza"))], "surface": "floor",
         "pattern": "stone/sand", "palette": ["#b39f80", "#a08c6e", "#c2b092", "#8e7b60"], "_about": "the avenue's and plazas' packed earth and gravel"},
        {"parts": [n for n in D.build if n.startswith(("serpent heads", "headdresses", "alfarda heads"))], "pattern": "stone/plaster",
         "palette": ["#b7a68a", "#a08d70", "#c6b89d", "#a8604a"], "moss": False, "_about": "the carved heads, a paler stone than the walls, a trace of their red"},
        {"parts": TABLERO, "pattern": "stone/plaster", "palette": ["#a99b86", "#93866f", "#bbae99", "#7d705d"], "moss": False, "_about": "the tableros' frames, once plastered"},
        {"pattern": "panels/teotihuacan rubble", "moss": False, "_about": "the volcanic stone set in clay"}]})
print(NAME, "sun %.1f moon %.1f platforms %d" % (SUN_TOP - YS, MOON_TOP - YM, NPLAT), "parts", len(D.parts),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
import interiors; interiors.apply("teotihuacan")   # the Palace of Quetzalpapalotl's painted patio (interiors.py)
