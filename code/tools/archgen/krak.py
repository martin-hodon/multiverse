"""KRAK DES CHEVALIERS (Qal'at al-Hosn, Syria) as about 1271: assets/architecture/krak-des-chevaliers.json and its finish.

Outlines from OpenStreetMap (c OpenStreetMap contributors, ODbL 1.0: osm/krak-des-chevaliers.json), the rooms inside them after the plans of
G. Rey (1871) and P. Deschamps (1934) laid over it, the heights from Rey's section (pl. V); the hill from the AWS Terrain Tiles (SRTM).
Frame: metres, x east, z south, y = 0 the paving of the lower court (about 664 m above the sea). The levels:
    -12.5 the gate's threshold   -7 the outer ward   -1 the outer wall walk   0 the lower court   3.3 the south walk
    8 the upper court, the roofs of the lower rooms   13.2 the inner wall walk   16.5 the south towers' upper rooms   25 their decks

    range_   a vaulted range: two walls to the springing and the vault over them swept along the same line, open eyes in its crown
    tower    walls on any plan, floors, doors at the places given, a deck with its battlements, a newel in the room or in a turret beside it
    Ward     curtain.Curtain with a wall in two skins: arrow slits in the outer, arched casemates in the inner
"""
import math, os, random, re
import curtain
from curtain import Works, Curtain, Line, area2, inset_world, offset
from dem import Dem, Grid, nested, ground_parts, CREDIT
from kit import Doc, r4, op, comp, write_json, index_add, plant, ROOT, FLAT, ROUND
from geom import inside

NAME = "krak-des-chevaliers"
PI, Q = math.pi, math.pi / 2
LISTS, WALK, UP, DECK = -7.0, -1.0, 8.0, 25.0
D = Doc()
A = D.add
ptd = lambda s=.4: {"profile": "pointed", "spread": s}
lerp = lambda a, b, t: a + (b - a) * t
R2 = lambda P: [[r4(x), r4(z)] for x, z in P]


class F:
    """a frame: its origin in plan and the yaw that turns its x, z (u, v) into the site's"""
    def __init__(s, x, z, yaw): s.x, s.z, s.yaw, s.c, s.s = x, z, yaw, math.cos(yaw), math.sin(yaw)
    def w(s, u, v): return s.x + u * s.c + v * s.s, s.z - u * s.s + v * s.c
    def at(s, u, y, v, a=0.0): x, z = s.w(u, v); return [r4(x), r4(y), r4(z), r4(s.yaw + a)]


def frame(a, b):
    """the frame at a with its u toward b"""
    return F(a[0], a[1], math.atan2(-(b[1] - a[1]), b[0] - a[0]))


# ------------------------------------------------------------------------------------------------------------ the pieces
def wall(nm, a, b, t, y0, y1, ops=(), about=None, **kw):
    """a wall t thick on the line a-b; its openings (q, w, sill, springing, head), q a place on the line or metres from its middle, heights over y0"""
    L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); yaw = math.atan2(-e[1], e[0])
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    along = lambda q: q if isinstance(q, (int, float)) else (q[0] - m[0]) * e[0] + (q[1] - m[1]) * e[1]
    rise = lambda w, h: 0 if h is FLAT else w / 2 * (math.sqrt(1 + 2 * h["spread"]) if "spread" in h else 1)
    o = [op(along(q), w, s, min(sp, y1 - y0 - .12 - rise(w, h)), h, **(more[0] if more else {})) for q, w, s, sp, h, *more in ops]
    return A(nm, {"type": "wall", "width": r4(L), "height": r4(y1 - y0), "thickness": r4(t), "glass": False, "tiers": [{"openings": o}],
                  "at": [[r4(m[0] + t / 2 * math.sin(yaw)), r4(y0), r4(m[1] + t / 2 * math.cos(yaw)), r4(yaw)]], **kw}, about)


def arch_pts(hw, s, n=6):
    """a pointed arch's half: (-hw, 0) up to the crown (0, h)"""
    e = s * hw; r = hw + e; a1 = math.acos(e / r)
    return [(e - r * math.cos(a1 * k / n), r * math.sin(a1 * k / n)) for k in range(n + 1)]


def cut(P, s0, s1):
    """the stretch of a polyline (x, y, z) between two lengths along it (in plan)"""
    out, s = [], 0.0
    for a, b in zip(P, P[1:]):
        L = math.dist(a[::2], b[::2])
        lo, hi = max(s0, s), min(s1, s + L)
        if hi - lo > 1e-6:
            for t in ((lo - s) / L, (hi - s) / L):
                q = tuple(lerp(p, c, t) for p, c in zip(a, b))
                if not out or math.dist(out[-1], q) > 1e-4: out.append(q)
        s += L
    return [[r4(c) for c in q] for q in out]


plen = lambda P: sum(math.dist(a[::2], b[::2]) for a, b in zip(P, P[1:]))


def swept(nm, paths, prof, about=None, **kw):
    return A(nm, {"type": "sweep", "sharp": True, "step": 400, "profile": R2(prof), **({"path": paths[0]} if len(paths) == 1 else {"paths": paths}), **kw}, about)


KERBS = []


def vault(nm, P, hw, spr, top, s=.1, ext=(.3, .3), eyes=(), eye=.55, about=None):
    """a pointed barrel along P, its haunches carried out over the walls (`ext`), square eyes (at these lengths) open to the sky"""
    half = arch_pts(hw, s); full = half + [(-x, y) for x, y in half[::-1][1:]]
    crown = [(x, y + spr) for x, y in full]
    cuts, s0 = [], 0.0
    for e in sorted(eyes): cuts.append(cut(P, s0, e - eye)); s0 = e + eye
    cuts.append(cut(P, s0, 1e9))
    swept(nm, cuts, [(-hw - ext[0], spr)] + crown + [(hw + ext[1], spr), (hw + ext[1], top), (-hw - ext[0], top)], about)
    if eyes:
        gaps = [cut(P, e - eye, e + eye) for e in eyes]
        yc = next(lerp(a[1], b[1], (-eye - a[0]) / (b[0] - a[0])) for a, b in zip(half, half[1:]) if b[0] >= -eye) + spr
        side = [(-hw - ext[0], spr)] + [(x, y + spr) for x, y in half if x < -eye - .01] + [(-eye, yc), (-eye, top), (-hw - ext[0], top)]
        swept(nm + " eye left", gaps, side)
        side = [(-x if x > -hw - ext[0] + 1e-6 else hw + ext[1], y) for x, y in side]
        swept(nm + " eye right", gaps, side)
        for g in gaps:
            (x0, y0, z0), (x1, y1, z1) = g[0], g[-1]
            KERBS.append([r4((x0 + x1) / 2), r4((y0 + y1) / 2 + top), r4((z0 + z1) / 2), r4(math.atan2(-(z1 - z0), x1 - x0))])


LAMPS, HWS = [], {}


def range_(nm, P, hw, tl, tr, y0, spr, top, s=.1, eyes=(), left={}, right={}, ends=(None, None), arches=(), lamps=0, about=None):
    """a vaulted range along P (x, z), walls tl and tr thick to its left and right; `left`, `right` {segment: openings}; `ends` (thickness, openings);
    a wall with loops is built in two skins, a slit in the outer and an embrasure in the inner; `arches`: transverse arches at these lengths; `lamps`: a lamp every so many metres"""
    for side, t, sg, ops in (("left", tl, -1, left), ("right", tr, 1, right)):
        slit = any(o[1] < .4 for q in ops.values() for o in q)
        for tag, ti, d in ((("", t, hw + t / 2),) if not slit else (("", t * .4, hw + t * .8), (" embrasures", t * .6, hw + t * .3))):
            L = offset(P, sg * d, False)
            for i in range(len(L) - 1):
                o = [(q, 1.15, .75, 1.5, ptd(.1)) if tag and w < .4 else (q, w, a, b, h) for q, w, a, b, h in ops.get(i, ())]
                wall(f"{nm} {side}{tag}" + (f" {i + 1}" if len(L) > 2 else ""), L[i], L[i + 1], ti, y0, spr, o, about=about if side == "left" and i == 0 and not tag else None)
    ln = Line(P, False); gaps_ = [o[0] for w in (left, right) for q in w.values() for o in q if o[1] > .9 and not isinstance(o[0], (int, float))]
    if arches:
        at = []
        for q in arches: (x, z), (ex, ez) = ln.at(q), ln.tangent(q, .1); at.append([r4(x), r4(spr + .02), r4(z), r4(math.atan2(-ez, ex) + Q)])
        A(nm + " arches", {"type": "arch", "width": r4(2 * hw - .56), "depth": .32, "thickness": .62, "head": ptd(s), "at": at}, "transverse arches under the vault")
        A(nm + " imposts", {"type": "box", "width": .74, "length": .34, "height": .3, "at": [[r4(a[0] + v * math.cos(a[3])), r4(spr - .28), r4(a[2] - v * math.sin(a[3])), r4(a[3] + Q)] for a in at for v in (-hw + .15, hw - .15)]}, "their imposts")
    if lamps:
        n = max(1, int(ln.L / lamps))
        holes = []                                                            # (never in a door or an embrasure)
        for sg, ops, t in ((-1, left, tl), (1, right, tr)):
            L = offset(P, sg * (hw + t / 2), False)
            for i, w in ops.items():
                a, b = L[i], L[i + 1]; l = math.dist(a, b); e = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                for o in w: holes += [(p_, max(o[1], 1.15) / 2 + t / 2 + .35) for p_ in ([o[0]] if not isinstance(o[0], (int, float)) else [(m[0] + s_ * o[0] * e[0], m[1] + s_ * o[0] * e[1]) for s_ in (-1, 1)])]
        for k in range(n):
            for d in range(24):
                q = (k + .5) * ln.L / n + .8 + (d // 2) * .5 * (-1) ** (d // 4); sg = -1 if (k + d) % 2 else 1
                if not .8 < q < ln.L - 1: continue
                (x, z), (ex, ez) = ln.at(q), ln.tangent(q, .1); v = sg * (hw - .05); c = (x - ez * v, z + ex * v)
                if all(math.dist(c, h[0]) > h[1] for h in holes): LAMPS.append([r4(c[0]), r4(y0 + 1.75), r4(c[1]), r4(math.atan2(ez * sg, -ex * sg))]); break
    for k, e in enumerate(ends):
        if not e: continue
        t, ops = e; a, b = (P[0], P[1]) if k == 0 else (P[-1], P[-2])
        f = frame(a, b); crown = spr + hw * math.sqrt(1 + 2 * s)
        wall(f"{nm} end {k + 1}", f.w(t / 2, -hw), f.w(t / 2, hw), t, y0, min(top - .1, crown + .05), ops)
    vault(nm + " vault", [(x, 0.0, z) for x, z in P], hw, spr, top, s, (tl, tr), eyes)


def mass(nm, P, y0, y1, about=None, **kw): return A(nm, {"type": "prism", "plan": {"points": R2(P)}, "height": r4(y1 - y0), "at": [[0, r4(y0), 0, 0]], **kw}, about)


ngon = lambda x, z, r, n, a0=0.0: [(x + r * math.sin(a0 + 2 * PI * (k + .5) / n), z + r * math.cos(a0 + 2 * PI * (k + .5) / n)) for k in range(n)]
MERLON = {}                                                                 # {(width, thickness, height): placements}


def battlement(nm, P, y, t=.55, breast=1.1, h=1.0, step=2.2, closed=False, gaps=(), loops=True):
    """a breastwork and its merlons along P (the wall's outer face, the wall to its right), left open at `gaps` ((x, z), half width)"""
    P = [tuple(p) for p in P]; L = Line(P, closed); runs, s, on = [], 0.0, None
    while s <= L.L + 1e-6:
        q = L.at(min(s, L.L - 1e-6)); free = all(math.dist(q, g) > w for g, w in gaps)
        if free and on is None: on = s
        if on is not None and (not free or s + .1 > L.L):
            if s - on > .6: runs.append((on, min(s, L.L)))
            on = None
        s += .1
    paths = [[[r4(x), r4(y), r4(z)] for x, z in [L.at(a + 1e-6)] + [L.P[i] for i in range(len(L.P)) if a + .05 < L.S[i] < b - .05] + [L.at(b - 1e-6)]] for a, b in runs]
    swept(nm, paths, [(0, 0), (t, 0), (t, breast), (0, breast)])
    for a, b in runs:
        n = max(1, int((b - a) / step))
        for k in range(n):
            s = a + (b - a) * (k + .5) / n; (x, z), (ex, ez) = L.at(s), L.tangent(s, .2)
            MERLON.setdefault((1.35, t, h), []).append([r4(x - ez * t / 2), r4(y + breast), r4(z + ex * t / 2), r4(math.atan2(-ez, ex))])


def tower(nm, P, y0, floors, top, t, doors=(), low=None, slits=1, windows=(), newel=None, walked=True, gaps=(), pillar=None, vaults=None, crenel=True, about=None):
    """walls on the plan P, from y0 over `floors` (heights) to the deck at `top`. doors: ((x, z), level, width, height); windows the same with a sill; a loop
    on every `slits`th free face (0: none); newel (x, z, r[, turn, yaw]) inside, its well in each floor; `low`: solid down to there"""
    P = [tuple(p) for p in P]
    if area2(P) > 0: P = P[::-1]
    n = len(P); bounds = [y0, *floors, top]; M = [((P[i][0] + P[(i + 1) % n][0]) / 2, (P[i][1] + P[(i + 1) % n][1]) / 2) for i in range(n)]
    if low is not None: mass(nm + " foot", P, low, y0)
    ops = {}
    def face(q):
        def d(i):
            a, b = P[i], P[(i + 1) % n]; L = math.dist(a, b); u = max(0, min(1, ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / L / L))
            return math.dist(q, (lerp(a[0], b[0], u), lerp(a[1], b[1], u))), u, L
        i = min(range(n), key=lambda i: d(i)[0]); _, u, L = d(i); return i, (u - .5) * L, L
    for (q, lev, w, h, *sill) in [*doors, *windows]:
        i, u, L = face(q); k = min(range(len(bounds) - 1), key=lambda k: abs(bounds[k] - lev)); lim = max(0, (L - w) / 2 - .1); w = min(w, L - .2)
        s0 = sill[0] if sill else 0
        ops.setdefault((i, k), []).append(op(max(-lim, min(lim, u)), w, s0, s0 + h - w / 2 * 1.1, ptd(.1)))
    if slits:
        for i in range(n):
            L = math.dist(P[i], P[(i + 1) % n])
            for k in range(len(bounds) - 1):
                if (i, k) in ops or bounds[k + 1] - bounds[k] < 3 or L < 1.2 or (i + k) % slits: continue
                m = max(1, round(L / 5.5)); ops[(i, k)] = [op((j + .5) * L / m - L / 2, .16, 1.0, min(2.9, bounds[k + 1] - bounds[k] - .8), FLAT) for j in range(m)]
    A(nm, {"type": "enclosure", "plan": {"points": R2(P)}, "thickness": t, "height": r4(top - y0), "glass": False, "interior": True, "at": [[0, r4(y0), 0, 0]], "tiers": [{"openings": []}],
           "faces": {str(i): [{**({"h": r4(bounds[k + 1] - bounds[k])} if k < len(bounds) - 2 else {}), "openings": ops.get((i, k), [])} for k in range(len(bounds) - 1)] for i in range(n)}}, about)
    well = {}
    if newel:
        x, z, r, *more = newel; k = round((top - y0) / .185); turn = more[0] if more else 26
        A(nm + " newel", {"type": "spiral-stair", "radius": r, "newel": .15, "turn": r4(turn), "steps": k, "top": r4(top - y0), "soffit": .2, "landing": 0, "railing": False,
                          "at": [[r4(x), r4(y0), r4(z), r4(more[1] if len(more) > 1 else 0)]]})
        well = {"well": {"radius": r4(r + .03), "sides": 16, "at": [r4(x), r4(z)]}}
    for k, y in enumerate(floors): mass(f"{nm} floor {k + 1}", inset_world(P, t - .12), y - .3, y, walked=True); D.parts[f"{nm} floor {k + 1}"]["plan"].update(well)
    mass(nm + " deck", P, top - .4, top, **({"walked": True} if walked else {})); D.parts[nm + " deck"]["plan"].update(well)
    if pillar:
        for k in range(len(bounds) - 1): A(f"{nm} pillar {k + 1}", {"type": "column", "radius": pillar[2], "sides": pillar[3], "height": r4(bounds[k + 1] - bounds[k] - (.4 if k == len(bounds) - 2 else .3)), "at": [[pillar[0], r4(bounds[k]), pillar[1], pillar[4] if len(pillar) > 4 else 0]]})
    if vaults:
        x, z, w, l, yaw, springs = vaults
        for k, spr in enumerate(springs):
            if spr is None: continue
            H = bounds[k + 1] - bounds[k] - (.4 if k == len(bounds) - 2 else .3); sp = max(.02, (((H - .15 - spr) / (max(w, l) / 2)) ** 2 - 1) / 2) if H - .15 - spr > max(w, l) / 2 else None
            hd = lambda q: ptd(r4(sp)) if sp else {"profile": "segmental", "rise": r4(min(H - .15 - spr, q / 2))}
            v = A(f"{nm} vault {k + 1}", {"type": "groin", "width": w, "length": l, "springing": spr, "top": r4(H), "across": hd(w), "along": hd(l), "at": [[r4(x), r4(bounds[k]), r4(z), r4(yaw)]]})
            A(f"{nm} ribs {k + 1}", {"type": "ribs", "on": v, "width": .46, "depth": .3})
    if crenel: battlement(nm + " parapet", P + [P[0]], top, gaps=gaps)
    return P


def turret(nm, c, to, y0, levels, r=1.5):
    """a stair turret beside a tower, all its doors toward `to`: a newel whose whole turns bring it round to that side at every level"""
    n = round((levels[0] - y0) / .185); turn = 360 * 3 / n; th = math.atan2(to[0] - c[0], to[1] - c[1]); top = levels[-1] + 3.0; ro = r + .65
    P = ngon(*c, ro / math.cos(PI / 8), 8, th)
    tower(nm, P, y0, [levels[0]] + levels[1:], top, .5, [((c[0] + math.sin(th) * ro, c[1] + math.cos(th) * ro), y, 1.15, 2.3) for y in [y0, *levels]], slits=0, crenel=False, walked=False)
    for k in range(len(levels)): D.parts.pop(f"{nm} floor {k + 1}"); D.build.remove(f"{nm} floor {k + 1}")
    A(nm + " newel", {"type": "spiral-stair", "radius": r4(r + .2), "newel": .15, "turn": r4(turn), "steps": round((levels[-1] - y0) / (levels[0] - y0) * n), "top": r4(levels[-1] - y0), "soffit": .2, "landing": 0, "railing": False,
                      "at": [[r4(c[0]), y0, r4(c[1]), r4(th + math.radians(turn) / 2)]]})


def flight(nm, foot, to, width, y0, y1, run=.3, about=None, **kw):
    """a straight flight from `foot` (its middle) toward `to`"""
    f = frame(foot, to); n = max(1, round((y1 - y0) / .183))
    return A(nm, {"type": "flight", "use": "stair", "steps": n, "run": run, "top": r4(y1 - y0), "width": width, "at": [f.at(0, y0, width / 2)], **kw}, about)


ITEMS = {}
item = lambda path, *places: ITEMS.setdefault(path, []).extend([list(map(r4, p)) for p in places])

# ------------------------------------------------------------------------------------------------------------ the lines of the plan
OUTER = [(-57.4, 41), (-33.2, -95), (-1, -124.9), (34, -117.5), (56, -109), (72.6, -97), (72, -62), (79.1, -50), (86.2, -12.2), (78.7, 45), (72.5, 57.5), (62.2, 79.3), (29, 79.2), (-8, 74.6), (-47.5, 67.5), (-55, 58)]
RING = [(-20, 20), (-10.8, -63.5), (-.5, -81.5), (15, -84)]                 # the inner ward's outer face, west and north
HF = frame((-2.6, -12.2), (-2.6 + .1095, -12.2 - .994))                     # the great hall: u north along the long hall, v east
EF = frame((40, -64), (40.1987, -63.02))                                   # the east range: u south, v west (inward)
CF = F(14.2, -62.3, math.radians(20))                                      # the chapel: u toward its apse
GATE = [(71, -62), (81.3, -62), (81.3, -50), (71, -50)]
BASIN = [(-35.5, 34), (-38, 53), (5, 59.6), (27, 63), (40, 60), (44, 36)]

# ------------------------------------------------------------------------------------------------------------ the hill
dem = Dem(NAME); SEA = 664.0
FEET = [(-60, 41, -13), (-53, 0, -13.5), (-44, -50, -14), (-35, -98, -16), (-2, -130, -20), (30, -122, -15), (46, -114, -7.6), (62, -118, -17), (74, -80, -15.5), (82, -56, -12.6), (84, -35, -17), (88, -12, -20), (84, 20, -20), (77, 55, -18),
        (63, 81, -16.5), (28, 88, -16.5), (-8, 92, -16.5), (-30, 74, -16), (-55, 68, -14)]
WORK = [(-44, 112), (-20, 106), (20, 106), (54, 113), (30, 134), (2, 150), (-22, 137)]       # the triangular outwork before the south front
OL = Line(OUTER, True); WL = Line(WORK, True)
smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, t)))


def hill(x, z):
    s, d = OL.project((x, z)); out = not inside(x, z, OUTER); d = abs(d)
    ws = [(1 / ((x - a) ** 2 + (z - b) ** 2 + 4) ** 1.5, y) for a, b, y in FEET]; foot = sum(w * y for w, y in ws) / sum(w for w, _ in ws)
    if not out: return min(foot, -13.6) - min(d, 3) if d > 1.5 else foot
    g = dem(x, z) - SEA; y = lerp(foot - .22 * d, min(g, foot + .55 * d), smooth(d / 55))
    if z > 72 and -75 < x < 90:
        dw = WL.project((x, z))[1]; dw = -abs(dw) if inside(x, z, WORK) else abs(dw)         # (the outwork: a level top, scarped sides, a ditch all round it)
        t = max(-16.5, -1.5 - max(0, dw) * 1.15); k = smooth((34 - max(0, dw)) / 20)
        y = lerp(y, max(t, min(y, -9) if dw > 14 and z > 120 else t), k)
    if x > 80 and -64 < z < -48: y = lerp(-12.6, y, smooth((x - 92) / 14))
    return y


coarse = Grid((-300, -300, 300, 330), 15, lambda x, z: hill(x, z) - 0)
fine, gy = nested(coarse, [((-105, -165, 135, 180), 5)], hill)
ROAD = [(83, -56), (97, -58), (112, -75), (118, -100), (110, -135), (92, -170), (85, -215), (100, -290)]
RL = Line(ROAD, False)
soils = lambda x, z, sl: "under" if inside(x, z, OUTER) and abs(OL.project((x, z))[1]) > 2.6 or math.dist((x, z), (-47.3, 62)) < 7.4 else "road" if abs(RL.project((x, z))[1]) < 3.4 and not inside(x, z, OUTER) else "rock" if sl > .82 or (abs(OL.project((x, z))[1]) < 7 and not inside(x, z, OUTER)) else "slope"
ground_parts(A, coarse, fine, soils, -140, prefix="hill", at=[[0, -140, 0, 0]], walked=True)
for n in [n for n in D.build if n.startswith("hill under")]: D.parts.pop(n); D.build.remove(n)          # (nobody sees the hill inside the walls)

inner = offset(OUTER, 1.4, True) if area2(OUTER) > 0 else offset(OUTER, -1.4, True)
IL = Line(inner, True)
def meets(x, z0, z1):
    """where the outer wall's middle line crosses x between z0 and z1"""
    for a, b in zip(inner, inner[1:] + inner[:1]):
        if min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]:
            z = lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0]))
            if z0 < z < z1: return (x, z)
X5 = 5.0; n5, s5 = meets(X5, -140, -90), meets(X5, 60, 90)
i5 = lambda west: [p for p in inner if (p[0] < X5) == west]
ring = inner if area2(inner) > 0 else inner[::-1]                            # (clockwise seen from above: north to east to south)
k0 = max(range(len(ring)), key=lambda k: ring[k][0] < X5 and ring[k][1] < 0 and ring[k - 1][0] < X5 and ring[(k + 1) % len(ring)][0] >= X5)
rot = ring[k0 + 1:] + ring[:k0 + 1]; east = [p for p in rot if p[0] >= X5]; west = [p for p in rot if p[0] < X5]
RAMP1 = [(74.4, -12.5, -50.5), (78.0, -9.95, -29), (75.5, -8.35, -15.5), (69.8, -4.4, 17.2)]
RAMP3 = [(62.0, -4.4, 17.2), (59.8, -1.75, -13), (57.4, -.75, -21.2), (51.0, 0, -23.85)]
iE = next(k for k, p in enumerate(east) if abs(p[1] + 50) < 1.5 and p[0] > 70)
WD = frame((75.9, -18.5), (74.9, -18.68))                                   # the door from the ramp into the ward
notch = [WD.w(u, v) for u, v in ((2.5, 1.15), (6.0, 1.15), (6.0, -1.15), (2.5, -1.15))]
cutE = [(71.1, -50.3), (74.75, -29), WD.w(2.5, -1.15), *notch[::-1][1:3], notch[0], (72.3, -14.5), (66.6, 17), (66, 30), (76, 41.5)]
east_lists = [n5] + east[:iE - 1] + [(71.8, -61.5)] + cutE + east[iE + 2:] + [s5, (5, 59.6), (27, 63), (40, 60), (44, 36), (58.2, 34.2), (58.2, 15.2), (35.3, 21.6), (33.5, 32), (5, 34)]
mass("lists east", east_lists, -19, LISTS, "the OUTER WARD, level between the two walls", walked=True)
mass("lists west", [n5, (5, 34), (-35.5, 34), (-38, 53), (5, 59.6), s5] + west, -19, LISTS, walked=True)
mass("basin floor", BASIN, -13, -10.6, "the BERQUIL: the open cistern at the foot of the south slope")
mass("basin water", BASIN, -10.6, -8.5)
mass("forecourt", [(80, -63), (90, -61), (90, -51), (80, -49.5)], -20, -12.5, walked=True)


# ------------------------------------------------------------------------------------------------------------ the outer ward
class Ward(Curtain):
    def _run(self, name, s0, s1, yf=None, about=None):
        if abs(yf(s0) - yf(s1)) > .05 or abs(yf(s0) - yf((s0 + s1) / 2)) > .05: return super()._run(name, s0, s1, yf, about)
        P = self.line.piece(s0, s1, 1e6); Y = yf(s0); y0 = LISTS - 15
        for k, (a, b) in enumerate(zip(P, P[1:])):
            L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (e[1], -e[0]); n = max(1, round(L / 6.5)); nm = name + (f" part {k + 1}" if len(P) > 2 else "")
            us = [(j + .5) * L / n - L / 2 for j in range(n)]
            us = [u for u in us if not (70 < a[0] + e[0] * (u + L / 2) and -50 < a[1] + e[1] * (u + L / 2) < -10)] if L > 3 else []
            for tag, v, t, op_ in (("outer", .8, 1.2, lambda u: op(u, .15, 1.0, 2.4, FLAT)), ("inner", -.6, 1.6, lambda u: op(u, 1.7, 0, 1.75, ptd(.1)))):
                pa, pb = [(p[0] + o[0] * v, p[1] + o[1] * v) for p in (a, b)]; yaw = math.atan2(-e[1], e[0])
                self.W.add("wall", f"{nm} {tag}", {"type": "wall", "width": r4(L), "height": r4(Y - y0), "thickness": t, "glass": False, "walked": True,
                           "tiers": [{"h": r4(LISTS - y0), "openings": []}, {"openings": [op_(u) for u in us]}],
                           "at": [[r4((pa[0] + pb[0]) / 2 + t / 2 * math.sin(yaw)), r4(y0), r4((pa[1] + pb[1]) / 2 + t / 2 * math.cos(yaw)), r4(yaw)]]})
        T, tp = self.T, self.tp
        self.W.add("parapet", name + " breastwork", {"type": "sweep", "path": self._path(s0, s1, 0, yf), "step": self.sweep_step, "profile": R2([(-T / 2, 0), (-T / 2 + tp, 0), (-T / 2 + tp, self.breast), (-T / 2, self.breast)])})
        self._merlons(s0, s1, yf)
        for j in range(int((s1 - s0) / 5.2)):                                # the box machicolations
            s = lerp(s0, s1, (j + .5) / int((s1 - s0) / 5.2)); p, t, o = self.frame(s); yaw = math.atan2(o[0], o[1])
            for u in (-.75, .75):
                for d, y, l in ((.16, -1.2, .32), (.32, -.82, .64), (.5, -.42, 1.0)):
                    self.W.group("parapet", ("corbel", l), f"machicolation corbels {l}", {"type": "box", "width": .42, "length": r4(l + .1), "height": .4},
                                 [p[0] + o[0] * (T / 2 + d - .05) + t[0] * u, Y + y, p[1] + o[1] * (T / 2 + d - .05) + t[1] * u, yaw])
            self.W.group("parapet", "box", "box machicolations", {"type": "enclosure", "plan": {"rect": [2.0, 1.05]}, "thickness": .26, "height": 2.15, "glass": False,
                         "openings": [], "faces": {"0": [op(0, .13, .7, 1.6, FLAT)], "2": [op(0, .13, .7, 1.6, FLAT)]}}, [p[0] + o[0] * (T / 2 + .5), Y - .04, p[1] + o[1] * (T / 2 + .5), yaw],
                         about="the BOX MACHICOLATIONS: little stone boxes on corbels, open underneath")


def south(x, z): return smooth((z - 43) / 14) if x < 0 else smooth((z - 50) / 27)


W = Works(D)
C = Ward(W, "outer wall", OUTER, closed=True, ref="outer", T=2.8, H=6.0, ground=lambda x, z: LISTS + 4.3 * south(x, z), sink=14, treads={"grade": .12, "rise": .17}, simplify_tol=.01)


def own(nm, at, P, build):
    """a tower of the ward's drawn by this file: on its own plan, the walk's doors handed to it"""
    P = P if area2(P) < 0 else P[::-1]
    tw = C.tower(nm, at, R=6, kind="round", e=0, build=lambda c, tw: build(tw, [(q["p"], tw["Yw"], 1.5, 2.2) for q in tw["doors"]]))
    tw["world"], tw["mid"] = P, inset_world(P, 1.0)
    tw["half"] = C.stations[-1]["ends"] = (C._exit(tw["s"], tw["mid"], -1), C._exit(tw["s"], tw["mid"], 1))
    return tw


for nm, at, R in (("tower west 1", (-58.8, 41), 5.2), ("tower west 2", (-51.6, -1.4), 4.7), ("tower west 3", (-42.7, -50.4), 4.7), ("north-west tower", (-33.8, -96), 5.4), ("windmill tower", (-1.2, -126), 5.4),
                  ("north tower", (35.5, -121), 6.2), ("north-east tower", (61.5, -109), 8.6)):
    C.tower(nm, at, R=R, kind="D", over=4.4, roof="deck", stair=True, base=LISTS, low=-22, w=1.7)
C.tower("south half-round tower", (29, 81), R=5.6, kind="D", over=5.0, roof="deck", stair=True, base=LISTS, low=-22, w=1.7, storeyH=5.1)
C.gate("north postern", (46, -112.5), width=1.8, height=2.6, about="the POSTERN between the two northern towers")
own("gate tower", (75.5, -56), GATE, lambda tw, dr: tower("gate tower", GATE, -12.5, [LISTS, WALK], 4.6, 1.9,
    [((81.3, -56), -12.5, 2.7, 3.7), ((74.4, -50), -12.5, 3.2, 3.9), ((71, -57), LISTS, 1.3, 2.3), *dr], low=-24, newel=(77.75, -58.5, 1.25), about="the GATE: a square tower, its door to the east, the ramp turning south inside it"))
SW = ngon(-47.3, 62, 9.7, 18, .1); SQ = [(-14.4, 70.7), (1.3, 72.6), (-1.3, 90.3), (-17.7, 88.9)]
own("south-west round tower", (-47.3, 62), SW, lambda tw, dr: tower("south-west round tower", SW, LISTS, [tw["Yw"]], 9.8, 2.8, [((-46, 52.3), LISTS, 1.4, 2.4), *dr], low=-24, newel=(-51.7, 64.8, 1.25), pillar=(-47.3, 62, 1.7, 12),
    about="the great ROUND TOWER on the south-west corner as Baybars rebuilt it (1271): a round pillar in the middle of its rooms"))
own("great square tower", (-8, 73.2), SQ, lambda tw, dr: tower("great square tower", SQ, -2.7, [3.3], 9.6, 3.0, [((-5.5, 71.8), 3.3, 1.5, 2.5)], low=-24, newel=(-10.4, 76.0, 1.25), pillar=(-8.1, 80.6, 3.2, 4, PI / 4 - .12),
    about="the GREAT SQUARE TOWER of the south front as it stands now (Qalawun's, 1285, on the place of the Hospitallers'): two rooms round a square pillar"))
A("gate inscription", {"type": "box", "width": .12, "length": 2.6, "height": .7, "at": [[81.32, -7.9, -56, 0]]}, "over the gate the Sultan Baybars' inscription of 1271")
mass("south-west round tower paving", inset_world(SW if area2(SW) < 0 else SW[::-1], .3), LISTS - .3, LISTS + .05, walked=True)
for at, way in (((-46, -25), 1), ((-20, -106), 1), ((71, -80), -1)): C.flight(at, way)
W.flush()

# the stables against the south wall
SF = frame((-37.6, 62.4), (24.6, 71.8)); LS = math.dist((-37.6, 62.4), (24.6, 71.8))
range_("stables", [SF.w(0, 0), SF.w(LS, 0)], 4.0, 1.5, .02, LISTS, -4.6, 3.3, .08, eyes=[8 + 11.5 * k for k in range(5)],
       left={0: [(-LS / 2 + 9 + 11 * k, .5, 1.0, 1.7, ROUND) for k in range(5)]}, ends=((1.2, [(0, 2.2, 0, 2.2, ptd(.1))]), (1.2, [(0, 2.2, 0, 2.2, ptd(.1))])),
       lamps=9, about="the STABLES of the outer ward, a long vault against the south wall, its roof a terrace level with the wall's walk")
swept("stables roof edge", [[[*map(r4, (SF.w(0, -5.5)[0], 3.3, SF.w(0, -5.5)[1]))], [*map(r4, (SF.w(LS, -5.5)[0], 3.3, SF.w(LS, -5.5)[1]))]]], [(0, 0), (.4, 0), (.4, .9), (0, .9)])
A("mangers", {"type": "enclosure", "plan": {"rect": [5.6, .7]}, "thickness": .14, "height": .85, "openings": [], "at": [SF.at(4.2 + 6.1 * k, LISTS, 3.62) for k in range(9)]}, "stone mangers along the wall ...")
A("fodder", {"type": "box", "width": 5.36, "length": .46, "height": .5, "at": [SF.at(4.2 + 6.1 * k, LISTS + .1, 3.62) for k in range(9)]})
A("stall posts", {"type": "box", "width": .16, "length": .16, "height": 1.7, "at": [SF.at(1.15 + 3.05 * k, LISTS, v) for k in range(19) for v in (.9, 3.1)]}, "... and stalls of posts and rails before them")
A("stall rails", {"type": "box", "width": .08, "length": 2.3, "height": .16, "at": [SF.at(1.15 + 3.05 * k, y, 2.0) for k in range(19) for y in (LISTS + .75, LISTS + 1.35)]})
for k in range(8): item("tools/straw-bale", SF.at(4 + 6 * k, LISTS + .04, -3.55), SF.at(5.05 + 6 * k, LISTS + .04, -3.6)); item("tools/bucket", SF.at(6.5 + 6 * k, LISTS + .04, -3.5))
for k in range(8): item("furniture/saddle-stand", SF.at(27 + 1.1 * (k % 4) + 18 * (k // 4), LISTS + .04, -2.9, PI))
LOOSE = lambda path, *p: (item(path, *p), FREE.add(path.split("/")[1])); FREE = {"kite", "crossbow", "oil-lamp", "heater", "spear", "pitchfork"}
LOOSE("tools/pitchfork", *[SF.at(8 + 12 * k, LISTS + .04, -3.85) for k in range(4)])
RACK, BRAZ, BEDS = [], [], []


def rack(f, u, y, v, a=0.0):
    """a rack of arms against a wall, its face toward the frame's v turned by a: spears upright, shields and helmets' pegs over"""
    x, z = f.w(u, v); g = F(x, z, f.yaw + a); RACK.append(g.at(0, y, .12))
    LOOSE("weapons/spear", *[g.at(-.8 + .32 * k, y + .08, .13) for k in range(6)]); LOOSE("shields/heater", g.at(-.55, y + 2.05, .1), g.at(.15, y + 2.05, .1), g.at(.8, y + 2.05, .1))


def brazier(f, u, y, v): BRAZ.append(f.at(u, y, v))


mass("stables floor", [SF.w(.1, -3.98), SF.w(LS - .1, -3.98), SF.w(LS - .1, 3.98), SF.w(.1, 3.98)], LISTS - .3, LISTS + .04, walked=True)
su = lambda p: (p[0] - SF.x) * SF.c - (p[1] - SF.z) * SF.s
mass("square tower threshold", [SQ[0], SQ[1], SF.w(su(SQ[1]), 4.01), SF.w(su(SQ[0]), 4.01)], LISTS, 3.3, walked=True)
flight("south walk stair", (58.5, 75.6), (40, 75.6), 1.5, LISTS, 3.3, about="up from the south-east ward to the south walk")

# ------------------------------------------------------------------------------------------------------------ the great ramp
def ramp(nm, P, eyes, door=None, about=None):
    hw, t = 1.95, 1.2; L = plen(P)
    swept(nm + " paving", [cut(P, 0, 1e9)], [(-hw - t, -7), (hw + t, -7), (hw + t, 0), (-hw - t, 0)], about, walked=True)
    left = [cut(P, 0, 1e9)]; right = left if not door else [cut(P, 0, door - .85), cut(P, door + .85, 1e9)]
    swept(nm + " wall left", left, [(-hw - t, 0), (-hw, 0), (-hw, 2.6), (-hw - t, 2.6)])
    swept(nm + " wall right", right, [(hw, 0), (hw + t, 0), (hw + t, 2.6), (hw, 2.6)])
    if door: swept(nm + " door head", [cut(P, door - .85, door + .85)], [(hw, 2.15), (hw + t, 2.15), (hw + t, 2.6), (hw, 2.6)])
    vault(nm + " vault", P, hw, 2.6, 5.6, .12, (t, t), eyes)


DOOR = Line([p[::2] for p in RAMP1], False).project(WD.w(0, 0))[0]
ramp("entrance ramp", RAMP1, [7, 17, 27, 43, 54, 64], DOOR, "the ENTRANCE RAMP: up from the gate under one long vault, dark and lit from eyes in its crown, wide enough for horses")
ramp("upper ramp", RAMP3, [6, 16, 26, 38], None, "past the HAIRPIN the ramp turns back on itself and climbs to the inner gate")
yd = -8.35 - (15.5 - 18.5) / 13.5 * -1.6
A("ward steps", {"type": "flight", "use": "stair", "steps": 10, "run": .3, "top": r4(LISTS - yd), "width": 1.7, "landing": .3, "at": [WD.at(2.45, yd, .85)]}, "from the ramp's first bend up into the outer ward")
HP = [(57, 17), (73.6, 17), (73.6, 26.8), (57, 26.8)]; BS = [(57, 25.4), (71, 25.4), (71, 41), (57, 41)]
tower("hairpin hall", HP, -4.4, [], 3.0, 1.4, [((69.8, 17), -4.4, 3.4, 3.9), ((62, 17), -4.4, 3.4, 3.9), ((61, 26.8), -4.4, 2.0, 2.6)], low=-14, slits=0, windows=[((73.6, 21.5), -4.4, .7, 1.4, 2.4)], walked=False, crenel=False,
      vaults=(65.3, 21.9, 13.8, 7.0, 0, [2.6]), about="the HAIRPIN: the ramp's turn, a vaulted hall commanding both flights")
tower("bastion", BS, -4.4, [], 3.0, 1.4, [((61, 25.4), -4.4, 2.0, 2.6), ((64, 41), -4.4, 1.8, 2.5)], low=-14, slits=1, walked=False, vaults=(64, 33.2, 11.2, 12.8, 0, [1.4]), about="the bastion before the hairpin, its guard room")
flight("bastion steps", (64, 45.6), (64, 41), 2.2, LISTS, -4.4, landing=.2)
mass("ramp backing", [(66.3, 17), (72.2, -13.6), (63.1, -13), (65.2, 17)], -13.4, .4)
mass("east backing", [EF.w(47.5, .02), (56.6, -15), (58.7, 17), (57, 17.2), (57, 19.96)], -13.4, 2.4)
# the long vaulted hall behind the east wall
mass("east hall floor", [(76.4, -9.3), (82.6, -9.3), (80.2, 15.2), (78.4, 41.5), (76, 41.5), (66, 30), (72.2, 30), (73.8, 14.8)], -19, LISTS, walked=True)
range_("east hall", [(79.35, -8.5), (77.0, 15), (74.35, 37)], 2.35, 1.2, .7, LISTS, -4.7, WALK - .04, .1, eyes=[12, 24, 36], ends=((.8, []), (.8, [(0, 1.8, 0, 1.8, ptd(.1))])), arches=[6, 18, 30, 42], lamps=12, about="the hall behind the east wall, its loops over the slope")
for k in range(4): item("furniture/barrel", (80.2 - .08 * k, LISTS, 1 + .8 * k, k))
swept("east slope", [[[79.4, -9, -49.5], [86.4, -9, -12.2], [79.2, -9, 44]]], [(1.6, 0), (0, 0), (-7.2, -17), (1.6, -17)], "the great masonry SLOPE under the east wall")

# ------------------------------------------------------------------------------------------------------------ the inner ward: rock, floor, solid parts
MS = [(-20.3, 21.6), (-5, 22.7), (16.7, 26.2), (45.5, 18.6), (47, 15.8), (56.3, 15.8), (57.4, 22.7), (56.3, 28.2), (52.5, 32), (47.7, 33.3), (41.2, 34), (25, 38.4), (7.7, 37.4), (-13.3, 33), (-22, 33)]
mass("inner ward floor", [(-20.3, 21.8), RING[1], RING[2], RING[3], (26, -81), (36.5, -75.5), CF.w(26, -3), CF.w(26, 3), (40, -64), EF.w(80.2, 0), (45.5, 18.6), (16.7, 26.1), (-5, 22.7)], -12, 0, "the rock the inner ward stands on, its paving the lower court and the floors of the rooms", walked=True)
mass("south front mass", MS, -13, 7.96)
mass("north mass", [(15, -84), (26, -81), (36.5, -75.5), CF.w(22, -6.1), CF.w(5.3, -6.1), (17.2, -70.7)], 0, 7.96)
# the slope (the Moslems' "mountain")
swept("talus", [[[*map(r4, p)] for p in ((58, 0, 30), (43, 0, 34.6), (25, 0, 38.9), (9, 0, 38.0), (-21.4, 0, 31.4), (-9.6, 0, -73.8))]], [(2.0, 7.94), (0, 7.94), (-9.6, -11.5), (2.0, -11.5)], "the TALUS, called the Mountain: a slope of cut stone twenty metres high round the south and west of the inner ward")
swept("north rock", [[[*map(r4, p)] for p in ((3.6, 0, -82.2), (15, 0, -84), (26, 0, -81), (36.5, 0, -75.5), (41.3, 0, -69), (40.3, 0, -62), (46.6, 0, -31))]], [(1.0, -1.5), (0, -1.5), (-1.2, -2.6), (-2.4, -5.0), (-5, -7.6), (1.0, -7.6)], "the living rock under the north and east walls")

# ------------------------------------------------------------------------------------------------------------ the lower court's rooms
HALL = offset(RING, 7.1, False); K = [math.dist(a, b) for a, b in zip(HALL, HALL[1:])]
hd = lambda u: HF.w(u, -1.1)
range_("long hall", HALL, 4.3, 2.8, 2.2, 0, 2.6, 8.0, .08, eyes=[9 + 11.6 * k for k in range(9)],
       left={1: [((-3.55, -76.15), 1.5, 0, 2.0, ROUND), ((-8.4, -67.7), .3, 1.1, 2.2, FLAT)], 2: [((5.2, -81.0), 1.2, 0, 2.0, ROUND), ((11.5, -82), .3, 1.1, 2.2, FLAT)]},
       right={0: [(hd(-20.5), 1.6, 0, 1.9, ROUND), (hd(-6), 1.6, 0, 1.9, ROUND), (hd(9), 1.5, 0, 1.9, ROUND), (hd(25), 1.5, 0, 1.9, ROUND), (hd(33.5), 1.7, 0, 1.75, ptd(.1))], 1: [((4.9, -65.2), 1.6, 0, 1.9, ROUND)]},
       ends=((1.4, []), (1.4, [])), arches=[3.2 + 11.6 * k for k in range(10)], lamps=8, about="the LONG HALL, 120 m round the west and north of the court: store, dormitory and workshop in one vault")
O_ = lambda u, v: frame(HALL[0], HALL[1]).w(u, v); of = frame(HALL[0], HALL[1])
A("oven wall", {"type": "enclosure", "plan": {"sides": 20, "radius": 2.75}, "thickness": .55, "height": .95, "glass": False, "openings": [], "faces": {"5": [op(0, .62, .3, .55, ROUND)]}, "at": [of.at(60, 0, -1.4, -.157 - Q)]})
A("oven hearth", {"type": "column", "radius": 2.25, "height": .3, "sides": 20, "at": [of.at(60, 0, -1.4)]})
A("oven", {"type": "dome", "radius": 2.6, "thickness": .5, "sides": 20, "head": {"profile": "segmental", "rise": 1.7}, "at": [of.at(60, .9, -1.4)]}, "the great OVEN, over five metres across")
A("well kerb", {"type": "enclosure", "plan": {"sides": 12, "radius": 1.05}, "thickness": .3, "height": .85, "openings": [], "at": [of.at(70, 0, -1.9)]}, "the WELL, 27 m to its water")
A("well water", {"type": "column", "radius": .78, "height": .12, "sides": 12, "at": [of.at(70, 0, -1.9)]})
item("furniture/windlass", of.at(70, .02, -1.9))
for k in range(9): item("furniture/pallet", of.at(4 + 1.9 * k, 0, -3.2, Q)); item("furniture/plank-chest", of.at(4.95 + 1.9 * k, 0, -3.9, 0)) if k % 2 else None
for k in range(3): item("furniture/trestle-table", of.at(26 + 4 * k, 0, .4)); [item("furniture/bench", of.at(26 + 4 * k, 0, .4 + s * .85)) for s in (-1, 1)]
for k in range(7): item("tools/sack-standing", of.at(53 + .62 * (k % 4), 0, -3.4 + .7 * (k // 4), k))
item("tools/quern", of.at(56.2, 0, 1.4)); item("furniture/kitchen-table", of.at(66, 0, 2.2)); item("tools/basket", of.at(65.2, 0, 3.4))

# the great hall and its loggia
U0, U1, VB = 3.0, 31.0, 8.0
bay = (U1 - U0 - 2.4) / 3; hb = [U0 + 1.2 + bay * (k + .5) for k in range(3)]; lb = [U0 + 2 + 4 * k for k in range(7)]
mass("court south-west mass", [HF.w(U0, 0), HF.w(U0, 17.2), (15.2, -9.98), (-3.3, -9.98)], 0, 7.96)
wall("great hall west", HF.w(U0, 1.15), HF.w(U1, 1.15), 2.3, 0, 8.4, [(9 - 17, 1.5, 0, 1.9, ROUND), (25 - 17, 1.5, 0, 1.9, ROUND)])
for nm, u, o in (("south", U0 + .6, [(0, 1.0, 4.8, 5.9, ptd(.5))]), ("north", U1 - .6, [(1.2, 1.3, 0, 2.1, ptd(.3)), (-1.6, 1.0, 3.6, 5.2, ptd(.5))])): wall(f"great hall {nm}", HF.w(u, 2.3), HF.w(u, 10.6), 1.2, 0, 8.4, o)
wall("great hall front", HF.w(U0, 11.25), HF.w(U1, 11.25), 1.3, 0, 8.4, [(lb[j] - 17, w, s, sp, ptd(.45)) for j, w, s, sp in ((0, 1.0, 1.0, 2.8), (1, 1.9, 0, 2.5), (2, 1.0, 1.0, 2.8), (3, 1.0, 1.0, 2.8), (4, 1.5, 0, 2.4), (5, 1.0, 1.0, 2.8), (6, 1.0, 1.0, 2.8))],
     "the GREAT HALL (about 1250), 27 m by 7.5: three rib-vaulted bays")
A("great hall vault", {"type": "groin", "width": r4(bay), "length": 8.3, "springing": 3.3, "top": 8.4, "across": ptd(.03), "along": ptd(.06), "at": [HF.at(u, 0, 6.45) for u in hb]})
A("great hall ribs", {"type": "ribs", "on": "great hall vault", "width": .3, "depth": .22, "wall": {"width": .24, "depth": .2}})
A("great hall corbels", {"type": "column", "radius": .12, "taper": 2.6, "sides": 8, "height": .75, "at": [HF.at(U0 + 1.2 + bay * k, 2.62, v) for k in range(4) for v in (2.42, 10.48)]}, "the ribs' corbels, carved with leaves")
wins = [j for j in range(7) if j not in (1, 4)]
wall("loggia north end", HF.w(U1 - .45, 11.9), HF.w(U1 - .45, 16.3), .9, 0, 8.4, [(0, 2.4, 0, 2.6, ptd(.4))]); wall("loggia south end", HF.w(U0 + .3, 11.9), HF.w(U0 + .3, 16.3), .6, 0, 8.4)
# its front, a wall a bay: a window two lights under a foiled round, all within one arch; two doorways
FOIL = {"profile": "lobed", "lobes": 1}
A("loggia windows", {"type": "wall", "width": 4, "height": 8.4, "thickness": .5, "glass": False, "at": [HF.at(lb[j], 0, 16.95) for j in wins],
                     "tiers": [{"h": 3.36, "openings": [op(s * .66, 1.12, .75, 2.38, ptd(.7)) for s in (-1, 1)]}, {"openings": [op(0, .96, .6, .6, FOIL, foot=FOIL)]}]},
  "the LOGGIA before it (about 1250): twin lancets under a foiled round, slender shafts, two doorways -- the lightest Gothic in the East")
for nm, j, q in (("door", 1, op(0, 2.9, 0, 3.0, ptd(.35))), ("small door", 4, op(0, 1.9, 0, 3.1, ptd(.5)))): A(f"loggia {nm} bay", {"type": "wall", "width": 4, "height": 8.4, "thickness": .5, "glass": False, "at": [HF.at(lb[j], 0, 16.95)], "tiers": [{"openings": [q]}]})
A("loggia mouldings", {"type": "arch", "width": 2.62, "depth": .24, "thickness": .34, "head": ptd(.62), "at": [HF.at(lb[j], 2.85, 17.0) for j in wins]}, "the arch round each pair")
A("loggia door mouldings", {"type": "arch", "width": 2.95, "depth": .26, "thickness": .34, "head": ptd(.35), "at": [HF.at(lb[1], 3.0, 17.0)]}); A("loggia small door moulding", {"type": "arch", "width": 1.95, "depth": .26, "thickness": .34, "head": ptd(.5), "at": [HF.at(lb[4], 3.1, 17.0)]})
A("loggia shafts", {"type": "column", "radius": .1, "sides": 10, "height": 1.5, "at": [HF.at(lb[j] + u, .75, 16.95) for j in wins for u in (-1.31, 0, 1.31)]}, "its shafts")
A("loggia capitals", {"type": "column", "radius": .1, "taper": 1.75, "sides": 8, "height": .26, "at": [HF.at(lb[j] + u, 2.24, 16.95) for j in wins for u in (-1.31, 0, 1.31)]})
A("loggia buttresses", {"type": "box", "width": .62, "length": .8, "height": 6.6, "at": [HF.at(U0 + (.35 if k == 0 else -.35 if k == 7 else 0) + 4 * k, 0, 17.25) for k in range(8)]})
swept("loggia buttress caps", [[[*map(r4, (HF.w(u, 0)[0] + HF.s * v, 6.6, HF.w(u, 0)[1] + HF.c * v))] for v in (16.7, 17.75)] for u in [U0 + (.35 if k == 0 else -.35 if k == 7 else 0) + 4 * k for k in range(8)]], [(-.37, 0), (.37, 0), (.37, .1), (0, .75), (-.37, .1)])
A("loggia vault", {"type": "groin", "width": 4.0, "length": 4.55, "springing": 4.1, "top": 8.4, "across": ptd(.45), "along": ptd(.3), "at": [HF.at(u, 0, 14.18) for u in lb]})
A("loggia ribs", {"type": "ribs", "on": "loggia vault", "width": .2, "depth": .16, "wall": {"width": .16, "depth": .14}})
A("loggia corbels", {"type": "column", "radius": .08, "taper": 2.4, "sides": 8, "height": .5, "at": [HF.at(U0 + 4 * k, 3.64, v) for k in range(1, 7) for v in (12.0, 16.35)]})
A("loggia cornice", {"type": "box", "width": 28.2, "length": .3, "height": .25, "at": [HF.at(17, 7.5, 17.05)]})
A("loggia parapet", {"type": "box", "width": 28, "length": .5, "height": 1.3, "at": [HF.at(17, 8.4, 16.7)]}, "its Latin inscription (Sit tibi copia, sit sapientia ...) is cut beside a door")
item("furniture/trestle-table", *[HF.at(7.5 + 2.1 * k, 0, v) for k in range(8) for v in (4.6, 8.4) if v < 8 or k not in (0, 1, 2, 5)]); item("furniture/bench", *[HF.at(7.5 + 2.1 * k, 0, v + s * .75) for k in range(8) for v in (4.6, 8.4) if v < 8 or k not in (0, 1, 2, 5) for s in (-1, 1)])
for u in (9.5, 15.5, 21.5): brazier(HF, u, 0, 6.5)
A("hangings", {"type": "box", "width": 2.5, "length": .04, "height": 2.5, "at": [HF.at(u, 1.9, 2.34) for u in (15.4, 18.6, 22.9)] + [HF.at(u, 1.9, 10.57) for u in (7.0, 15.0)]}, "woollen hangings"); A("hanging poles", {"type": "box", "width": 2.8, "length": .07, "height": .07, "at": [HF.at(u, 4.38, 2.35) for u in (15.4, 18.6, 22.9)] + [HF.at(u, 4.38, 10.56) for u in (7.0, 15.0)]})
item("tableware/jug", *[HF.at(8.1 + 2.1 * k, .74, 4.6) for k in range(7)]); item("tableware/plate", *[HF.at(7.2 + 1.05 * k, .74, 4.45 + .3 * (k % 2)) for k in range(14)]); FREE |= {"jug", "plate"}
item("furniture/throne", HF.at(27.2, 0, 6.4, -Q)); item("furniture/trestle-table", HF.at(25.4, 0, 6.4, Q)); item("furniture/gothic-chair", HF.at(27.2, 0, 4.9, -Q), HF.at(27.2, 0, 7.9, -Q))
item("furniture/candlestand", HF.at(27.8, 0, 3.4), HF.at(27.8, 0, 9.4)); item("furniture/gothic-chest", HF.at(6, 0, 2.75), HF.at(16.5, 0, 2.75)); item("furniture/candlestand", *[HF.at(u, 0, 9.9) for u in hb])
A("great hall banner", {"type": "box", "width": .05, "length": 1.6, "height": 2.6, "at": [HF.at(29.75, 4.1, 7.6)]}); A("great hall banner cross", {"type": "box", "width": .05, "length": .3, "height": 2.0, "at": [HF.at(29.7, 4.4, 7.6)]}); A("great hall banner arms", {"type": "box", "width": .05, "length": 1.1, "height": .3, "at": [HF.at(29.7, 5.5, 7.6)]})

# the chapel
swept("chapel vault", [[[*map(r4, (CF.w(2.2, 0)[0], 0, CF.w(2.2, 0)[1]))], [*map(r4, (CF.w(19.6, 0)[0], 0, CF.w(19.6, 0)[1]))]]],
      [(-6.1, 5.6)] + [(x, y + 5.6) for x, y in arch_pts(4.25, .12)] + [(-x, y + 5.6) for x, y in arch_pts(4.25, .12)[::-1][1:]] + [(6.1, 5.6), (6.1, 11.3), (-6.1, 11.3)], "the CHAPEL (after 1170): one pointed barrel in three bays on transverse arches, a round apse")
bays = [2.2 + 5.8 * (k + .5) for k in range(3)]
for nm, s, o in (("north", -1, [(bays[1] - 10.9, .9, 2.6, 4.0, ROUND)]), ("south", 1, [(bays[0] - 10.9, 1.5, 0, 2.2, ROUND), (bays[2] - 10.9, .7, 2.6, 4.0, ROUND)])):
    wall(f"chapel {nm}", CF.w(2.2, s * 5.45), CF.w(19.6, s * 5.45), 1.3, 0, 5.6, o)
    wall(f"chapel {nm} arcade", CF.w(2.2, s * 4.53), CF.w(19.6, s * 4.53), .54, 0, 5.6, [(b - 10.9, 4.0, 0, 2.9, ptd(.12)) for b in bays])
wall("chapel west", CF.w(1.1, -6.1), CF.w(1.1, 6.1), 2.2, 0, 11.3, [(0, 1.9, 0, 2.5, ptd(.3)), (4.55, .5, 3, 4.6, ROUND)][:1] , "its west front to the court")
D.parts["chapel west"]["tiers"] = [{"h": 5.6, "openings": [op(0, 1.9, 0, 2.5, ptd(.3))]}, {"openings": [op(0, 1.1, .6, 2.6, ROUND)]}]
AP = [CF.w(19.6, 6.3), *[CF.w(20.3 + 6.1 * math.cos(a), 6.1 * math.sin(a)) for a in [Q - PI * k / 9 for k in range(10)]], CF.w(19.6, -6.3)]
apl = AP if area2(AP) < 0 else AP[::-1]
iE_ = min(range(len(apl)), key=lambda i: math.dist(CF.w(26.2, 0), ((apl[i][0] + apl[(i + 1) % len(apl)][0]) / 2, (apl[i][1] + apl[(i + 1) % len(apl)][1]) / 2)))
iW_ = max(range(len(apl)), key=lambda i: math.dist(apl[i], apl[(i + 1) % len(apl)]))
A("chapel apse", {"type": "enclosure", "plan": {"points": R2(apl)}, "thickness": 1.85, "height": 11.3, "glass": False, "at": [[0, 0, 0, 0]], "openings": [], "faces": {str(iE_): [op(0, .9, 2.4, 4.2, ROUND)], str(iW_): [op(0, 8.2, 0, 5.6, ptd(.05))]}}, "the round APSE, its one window to the east")
A("chapel apse vault", {"type": "dome", "radius": 4.3, "thickness": .5, "sides": 24, "sweep": .5, "head": ptd(.05), "at": [CF.at(20.9, 5.6, 0, Q)]})
mass("chapel apse roof", apl, 10.9, 11.35)
A("chapel arches", {"type": "arch", "width": 7.9, "depth": .32, "thickness": .8, "head": ptd(.12), "at": [CF.at(u, 5.6, 0, Q) for u in (2.7, 8.0, 13.8, 19.2)]}, "the transverse arches ...")
A("chapel pilasters", {"type": "box", "width": .8, "length": .34, "height": 5.6, "at": [CF.at(u, 0, s * 4.1) for u in (2.7, 8.0, 13.8, 19.2) for s in (-1, 1)]}, "... on their pilasters")
A("chapel cornice", {"type": "box", "width": 17.2, "length": .2, "height": .22, "at": [CF.at(10.9, 5.38, s * 4.17) for s in (-1, 1)]}); 
A("chapel arcade mouldings", {"type": "arch", "width": 4.0, "depth": .34, "thickness": .2, "head": ptd(.12), "at": [CF.at(b, 2.9, s * 4.2) for b in bays for s in (-1, 1)]}, "the blind arcades' second order"); A("chapel arcade shafts", {"type": "column", "radius": .13, "sides": 8, "height": 2.7, "at": [CF.at(b + u, 0, s * 4.17) for b in bays for s in (-1, 1) for u in (-2.15, 2.15)]}); A("chapel arcade capitals", {"type": "column", "radius": .13, "taper": 1.7, "sides": 8, "height": .24, "at": [CF.at(b + u, 2.68, s * 4.17) for b in bays for s in (-1, 1) for u in (-2.15, 2.15)]})
A("chapel painted plaster", {"type": "box", "width": 1.9, "length": .03, "height": .5, "at": [CF.at(b + d, y, s * 4.255) for b, d, y, s in ((bays[0], -.4, 4.62, -1), (bays[1], .5, 4.7, 1), (bays[1], -.6, 4.55, -1), (bays[2], .2, 4.66, 1), (bays[2], .7, 4.5, -1))]}, "what is left of the painted plaster: red scrolls on white"); A("chapel painted arch", {"type": "arch", "width": 7.84, "depth": .06, "thickness": .5, "head": ptd(.12), "at": [CF.at(13.8, 5.6, 0, Q)]})
A("altar step", {"type": "box", "width": 4.6, "length": 7.6, "height": .18, "at": [CF.at(21.6, 0, 0)]}); A("altar", {"type": "box", "width": .95, "length": 2.2, "height": 1.0, "at": [CF.at(22.4, .18, 0)]}); A("altar slab", {"type": "box", "width": 1.15, "length": 2.5, "height": .14, "at": [CF.at(22.4, 1.18, 0)]})
A("altar cloth", {"type": "box", "width": 1.19, "length": 2.54, "height": .62, "at": [CF.at(22.4, .72, 0)]}); A("altar frontal cross", {"type": "box", "width": .02, "length": .1, "height": .44, "at": [CF.at(21.8, .8, 0)]}); A("altar frontal arms", {"type": "box", "width": .02, "length": .36, "height": .1, "at": [CF.at(21.8, .98, 0)]}); A("altar cross", {"type": "box", "width": .07, "length": .07, "height": .8, "at": [CF.at(22.6, 1.32, 0)]}); A("altar cross arms", {"type": "box", "width": .07, "length": .5, "height": .07, "at": [CF.at(22.6, 1.8, 0)]})
item("furniture/candlestand", CF.at(21.2, .18, 1.8), CF.at(21.2, .18, -1.8)); item("furniture/lectern", CF.at(18.0, 0, -1.6, -Q)); item("furniture/bench", *[CF.at(8 + 1.1 * k, 0, s * 2.1, Q) for k in range(7) for s in (-1, 1)])
A("chapel parapet", {"type": "box", "width": .5, "length": 12.2, "height": 1.0, "at": [CF.at(.25, 11.3, 0)]})
PO = [(19.6, -57.7), (28.4, -59.6), (30.2, -50.4), (21.4, -49.2)]
tower("chapel porch", PO, 0, [], 8.0, 1.1, [((25.8, -49.8), 0, 4.6, 4.6), ((20.5, -53.4), 0, 4.4, 4.5), (CF.w(5.1, 6.1), 0, 1.7, 2.5)], slits=0, crenel=False, walked=True, vaults=(24.9, -54.2, 7.4, 7.0, .14, [3.2]), about="the porch between the chapel and the east range, a vaulted bay open to the court")
A("font", {"type": "column", "radius": .3, "taper": 1.7, "height": .95, "sides": 8, "at": [CF.at(4.4, 0, 2.6)]})

# the east range and the inner gate
ev = lambda u, v=6.4: EF.w(u, v)
range_("east range north", [ev(2), ev(38.6)], 4.1, 2.3, 2.2, 0, 2.6, 8.0, .08, eyes=[6, 15, 24, 32], left={0: [(k, .16, 1.0, 2.2, FLAT) for k in (-13, -4, 5, 14)]}, right={0: [(-2.2 - 0, 1.6, 0, 1.9, ROUND), (16.2, 1.6, 0, 1.9, ROUND)]}, ends=((1.2, []), None), arches=[2, 10.5, 19.5, 28], lamps=9, about="the EAST RANGE, stores and guard rooms either side of the inner gate")
range_("east range south", [ev(44.4), ev(79.4)], 4.1, 2.3, 2.2, 0, 2.6, 8.0, .08, eyes=[6, 15, 24], left={0: [(k, .16, 1.0, 2.2, FLAT) for k in (-12, -4, 4)]}, right={0: [(-5.2, 1.6, 0, 1.9, ROUND), (14.4, 1.8, 0, 1.8, ROUND)]}, ends=(None, (1.2, [])), arches=[1.5, 10.5, 19.5, 29.5], lamps=9)
gd = [EF.w(41.5, -.2), EF.w(41.5, 12.7)]
range_("inner gate", gd, 1.7, 1.2, 1.2, 0, 2.7, 8.0, .3, eyes=[2.6, 8.6], left={0: [(EF.w(0, 7.6)[0] * 0 + 1.4, 1.2, 0, 1.7, ROUND)]}, right={0: [(1.4, 1.2, 0, 1.7, ROUND)]}, about="the INNER GATE: a vaulted passage between two square towers, portcullis and murder holes over it")
for k, u in enumerate((37.0, 46.0)):
    P = [EF.w(u + a, b) for a, b in ((-2.7, .3), (2.7, .3), (2.7, -3.2), (-2.7, -3.2))]; mass(f"inner gate tower {k + 1}", P, -13, 12.4); battlement(f"inner gate tower {k + 1} parapet", (P if area2(P) < 0 else P[::-1]) + [(P if area2(P) < 0 else P[::-1])[0]], 12.4)
wall("inner gate front", EF.w(39.6, -2.4), EF.w(43.4, -2.4), 1.2, 0, 10.4, [(0, 3.0, 0, 2.9, ptd(.3))])
mass("inner gate lions' ledge", [EF.w(39.7, -3.4), EF.w(43.3, -3.4), EF.w(43.3, 0), EF.w(39.7, 0)], -13, 0, walked=True)
A("portcullis", {"type": "wall", "width": 3.62, "height": 2.7, "thickness": .07, "glass": False, "at": [EF.at(41.5, 3.0, -1.1)], "tiers": [{"h": .45, "openings": [op(.36 * k, .29, .08, .43, FLAT) for k in range(-4, 5)]}] * 5 + [{"openings": []}]}, "the PORTCULLIS, drawn up")
A("gate leaves", {"type": "box", "width": .1, "length": 1.5, "height": 2.9, "at": [EF.at(41.5 + s * 1.62, 0, 1.6) for s in (-1, 1)] + [[79.0, -12.5, -56 + s * 1.42, Q] for s in (-1, 1)]}, "oak leaves plated with iron, standing open")
item("tools/olive-press", [*EF.at(56, 0, 6.2)]); item("components/millstone", EF.at(63, 0, 4.2)); item("tools/storage-jar", *[EF.at(48 + .55 * k, 0, 9.9) for k in range(4)])
item("furniture/barrel", *[EF.at(66 + .8 * k, 0, 3.0) for k in range(6)], *[EF.at(6 + .8 * k, 0, 9.7) for k in range(6)]); item("weapons/crossbow", *[EF.at(24 + .8 * k, 0, 2.5) for k in range(6)]); item("shields/kite", *[EF.at(23.6 + .8 * k, 1.5, 10.44, PI) for k in range(5)])
item("furniture/trestle-table", EF.at(28, 0, 6)); item("furniture/bench", EF.at(28, 0, 6.85), EF.at(28, 0, 5.15)); item("furniture/strongbox", EF.at(34, 0, 9.8))

# the pillared store under the upper court
SX, SZ, NX, NZ = (-1.5, 36.3), (-10, 10.0), 6, 4; bx, bz = (SX[1] - SX[0] - 2.2) / NX, (SZ[1] - SZ[0] - 2.2) / NZ
xs, zs = [SX[0] + 1.1 + bx * k for k in range(NX + 1)], [SZ[0] + 1.1 + bz * k for k in range(NZ + 1)]; mx = lambda k: (xs[k] + xs[k + 1]) / 2; mz = lambda k: (zs[k] + zs[k + 1]) / 2
A("pillared store walls", {"type": "enclosure", "plan": {"rect": [r4(SX[1] - SX[0]), r4(SZ[1] - SZ[0])]}, "thickness": 1.1, "height": 7.96, "glass": False, "openings": [], "at": [[r4(sum(SX) / 2), 0, r4(sum(SZ) / 2), 0]],
  "faces": {"0": [op(mx(k) - sum(SX) / 2, 3.6, 0, 2.6, ptd(.3)) for k in (3, 4, 5)], "1": [op(0, 1.7, 0, 1.9, ROUND)], "3": [op(0, 1.7, 0, 1.9, ROUND)], "2": [op(s * (mx(1) - sum(SX) / 2), 1.7, 0, 1.9, ROUND) for s in (-1, 1)]}}, "the PILLARED HALL under the upper court: refectory and store, four aisles of heavy square piers")
A("pillared store piers", {"type": "box", "width": 1.7, "length": 1.7, "height": 3.2, "at": [[r4(x), 0, r4(z), 0] for x in xs[1:-1] for z in zs[1:-1]]})
gr = {"springing": 3.2, "top": 8.0, "across": ptd(.3), "along": ptd(.8)}
lit = [(i, j) for i in (1, 3, 5) for j in (0, 2)] + [(i, j) for i in (0, 2, 4) for j in (1, 3)]
A("pillared store vaults", {"type": "groin", "width": r4(bx), "length": r4(bz), **gr, "at": [[r4(mx(i)), 0, r4(mz(j)), 0] for i in range(NX) for j in range(NZ) if (i, j) not in lit]})


def eyed_groin(w, l, spr, top, sa, sb, e=.5, n=5):
    """a groin vault's bay with a square eye through its crown (the only vault here written out as a mesh: `groin` has no opening)"""
    def h(x, a, s): x = abs(x); c = s * a; return math.sqrt(max(0, (a + c) ** 2 - (x + c) ** 2))
    U = [-w / 2 + (w / 2 - e) * k / n for k in range(n + 1)]; U += [-u for u in U[::-1]]; V_ = [-l / 2 + (l / 2 - e) * k / n for k in range(n + 1)]; V_ += [-v for v in V_[::-1]]
    V, FF, ix = [], [], {}
    def v(x, y, z):
        k = (round(x, 3), round(y, 3), round(z, 3))
        if k not in ix: ix[k] = len(ix); V.extend(k)
        return ix[k]
    def quad(*p): a, b, c, d = [v(*q) for q in p]; FF.extend([a, b, c, a, c, d])
    y = lambda i, j: spr + max(h(U[i], w / 2, sa), h(V_[j], l / 2, sb)); N = len(U)
    for i in range(N - 1):
        for j in range(N - 1):
            if i == n and j == n: continue
            quad((U[i], y(i, j), V_[j]), (U[i + 1], y(i + 1, j), V_[j]), (U[i + 1], y(i + 1, j + 1), V_[j + 1]), (U[i], y(i, j + 1), V_[j + 1]))
            quad((U[i], top, V_[j]), (U[i], top, V_[j + 1]), (U[i + 1], top, V_[j + 1]), (U[i + 1], top, V_[j]))
    for i in range(N - 1):
        for j, sg in ((0, 1), (N - 1, -1), (n, -1), (n + 1, 1)):
            if j in (n, n + 1) and i != n: continue
            p = [(U[i], y(i, j), V_[j]), (U[i], top, V_[j]), (U[i + 1], top, V_[j]), (U[i + 1], y(i + 1, j), V_[j])]; quad(*p[::sg])
            p = [(U[j], y(j, i), V_[i]), (U[j], y(j, i + 1), V_[i + 1]), (U[j], top, V_[i + 1]), (U[j], top, V_[i])]; quad(*p[::sg])
    return {"type": "mesh", "verts": V, "faces": FF, "kind": "groin"}


A("pillared store eyed vaults", {**eyed_groin(bx, bz, 3.2, 8.0, .3, .8), "at": [[r4(mx(i)), 0, r4(mz(j)), 0] for i, j in lit]}, "... every other bay with an eye to the court above")
KERBS += [[r4(mx(i)), 8.0, r4(mz(j)), 0] for i, j in lit]
A("eye kerbs", {"type": "enclosure", "plan": {"rect": [1.55, 1.55]}, "thickness": .22, "height": .22, "openings": [], "at": [k for k in KERBS if k[1] > 7]}, "the low kerbs round the eyes in the terraces")
A("ramp eye kerbs", {"type": "enclosure", "plan": {"rect": [1.55, 1.55]}, "thickness": .22, "height": .45, "openings": [], "at": [k[:1] + [r4(k[1] - .15)] + k[2:] for k in KERBS if k[1] < 7]})
rf = lambda z: HF.w((-12.2 - z) / .994, 0)[0]                               # (the long hall's face to the court, at z)
ef = lambda z: EF.w((z + 64 - 12.7 * .199) / .98, 12.7)[0]
for nm, za, zb in (("a", -9.98, -.85), ("b", .85, 13.4)):
    mass(f"store west fill {nm}", [(rf(za) - .02, za), (SX[0], za), (SX[0], zb), (rf(zb) - .02, zb)], 0, 7.96)
mass("store west lintel", [(rf(-.85) - .02, -.85), (SX[0], -.85), (SX[0], .85), (rf(.85) - .02, .85)], 2.75, 7.96)
for nm, za, zb in (("a", -9.98, -.85), ("b", .85, 9.98)): mass(f"store east fill {nm}", [(SX[1], za), (ef(za) + .02, za), (ef(zb) + .02, zb), (SX[1], zb)], 0, 7.96)
mass("store east lintel", [(SX[1], -.85), (ef(-.85) + .02, -.85), (ef(.85) + .02, .85), (SX[1], .85)], 2.75, 7.96)
SG = [(-5.0, 18.6), (16.5, 21.2), (44.0, 13.6)]
range_("south gallery", SG, 3.3, 1.6, 1.6, 0, 3.1, 8.0, .1, eyes=[8, 20, 33, 43], left={0: [((mx(1), 14.8), 1.7, 0, 1.9, ROUND)], 1: [((mx(4), 13.5), 1.7, 0, 1.9, ROUND)]}, ends=((1.0, []), (.6, [(0, 1.8, 0, 1.9, ROUND)])), arches=[3, 13.5, 26.5, 38], lamps=8, about="the south gallery: the STORE ROOMS, jars of oil and wine set in the floor")
gl = lambda x: (lambda a, b: lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0])))(*((lambda O2: (O2[0], O2[1]) if x < O2[1][0] else (O2[1], O2[2]))(offset(SG, -4.88, False))))
gx = offset(SG, -4.88, False)
def strip(nm, x0, x1, y0=0): 
    X = [x0] + [p[0] for p in gx[1:2] if x0 < p[0] < x1] + [x1]; mass(nm, [(x, 9.98) for x in (x0, x1)] + [(x, gl(x) + .02) for x in X[::-1]], y0, 7.96)
d1, d2 = mx(1), mx(4)
strip("store south fill a", SX[0], d1 - .85); strip("store south fill b", d1 + .85, d2 - .85); strip("store south fill c", d2 + .85, 36.3); strip("store south lintel 1", d1 - .85, d1 + .85, 2.75); strip("store south lintel 2", d2 - .85, d2 + .85, 2.75)
sg = [frame(SG[0], SG[1]), frame(SG[1], SG[2])]
item("tools/pithos", *[sg[0].at(1.8 + 1.15 * k + .5 * j, -.82, 2.55 - 1.05 * j, k) for k in range(15) for j in (0, 1)], *[sg[1].at(3 + 1.15 * k + .5 * j, -.82, 2.55 - 1.05 * j, k) for k in range(18) for j in (0, 1)]); FREE.add("pithos")
A("jar collars", {"type": "enclosure", "plan": {"sides": 10, "radius": .62}, "thickness": .16, "height": .07, "openings": [], "at": [[p[0], 0, p[2], p[3]] for p in ITEMS["tools/pithos"]]}, "the jars are let into the floor, a collar of mortar round each"); item("tools/storage-jar", *[sg[1].at(14 + .6 * k, 0, -2.9, k) for k in range(12)])
item("furniture/refectory-table", *[(r4(mx(i)), 0, r4(zs[2] + s * 2.2), 0) for i in (1, 2, 3) for s in (-1, 1)]); item("furniture/bench", *[(r4(mx(i)), 0, r4(zs[2] + s * 2.2 + d * .85), 0) for i in (1, 2, 3) for s in (-1, 1) for d in (-1, 1)])
item("tools/sack-standing", *[(r4(xs[0] + .6 + .6 * k), 0, r4(zs[4] - .6 - .6 * (k % 2)), k) for k in range(5)]); item("furniture/barrel", *[(35.0 - .02 * k, 0, r4(3.5 + .8 * k), k) for k in range(6)])

# the latrine tower
PF = F(-5.3, -82.2, math.radians(42.5)); PT = [PF.w(u, v) for u, v in ((-7.75, -4.5), (7.75, -4.5), (7.75, 4.5), (-7.75, 4.5))]
pq = [PF.w(-2.6, 4.45), PF.w(-1.0, 4.45)]; on = lambda p: (lambda s: lerp(-10.8, -.5, s))((p[1] + 63.5) / -18)
tower("latrine tower", PT, 0, [UP, 13.2], 17.6, 1.8, [(PF.w(-1.8, 4.5), 0, 1.4, 2.4), (PF.w(2.0, 4.5), UP, 1.4, 2.5), (PF.w(-6.4, 4.5), 13.2, 1.3, 2.3)], low=-13, slits=1, newel=(*PF.w(4.4, 1.2), 1.25), about="the LATRINE TOWER at the north-west: twelve closets over a drain in its lower room, a chamber above")
mass("latrine tower neck a", [PF.w(-7.75, 4.4), pq[0], (on(pq[0]) + .0, pq[0][1] + 1.6), (-5.35, -73.0)], -13, 7.96); mass("latrine tower neck b", [pq[1], PF.w(7.75, 4.4), (4.4, -82.1), (-.5, -80.1), (-2.2, -78.4)], -13, 7.96)
mass("latrine tower neck floor", [pq[0], pq[1], (-2.0, -78.6), (-4.0, -75.2)], -13, 0, walked=True); mass("latrine tower neck head", [pq[0], pq[1], (-2.0, -78.6), (-4.0, -75.2)], 2.8, 7.96)
A("latrine partitions", {"type": "box", "width": .14, "length": 1.1, "height": 1.9, "at": [PF.at(-5.85 + .96 * k, 0, -2.15) for k in range(13)]}); A("latrine seats", {"type": "box", "width": .82, "length": .55, "height": .45, "at": [PF.at(-5.37 + .96 * k, 0, -2.42) for k in range(12)]})
# the postern of the inner ward, its steps down along the wall
pn = frame((-.5, -81.5), (15, -84)); 
mass("postern landing", [pn.w(4.4, .2), pn.w(6.9, .2), pn.w(6.9, -6.05), pn.w(4.4, -6.05)], -9, 0, "the POSTERN of the inner ward, in the shadow of the latrine tower", walked=True)
flight("postern steps", pn.w(18.7, -5.2), pn.w(0, -5.2), 1.7, LISTS, 0, landing=.3, ground=0)
D.parts["postern steps"].pop("ground")

# ------------------------------------------------------------------------------------------------------------ the upper ward
flight("court stair west", HF.w(36.0, 1.1), HF.w(50, 1.1), 2.2, 0, UP, .28, "from the lower court to the terraces", landing=.6)
flight("court stair east", EF.w(33, 13.8), EF.w(0, 13.8), 2.2, 0, UP, .28, landing=.6)
A("round platform", {"type": "column", "radius": 4.3, "height": .4, "sides": 32, "at": [[16.5, UP, .4, 0]]}, "the ROUND PLATFORM of the upper court")
A("round platform kerb", {"type": "column", "radius": 4.75, "height": .2, "sides": 32, "at": [[16.5, UP, .4, 0]]})
W1, W2 = (-20, 20), (-10.8, -63.5); wd = lambda u, v: wf.w(u, v); wf = frame(W1, W2)          # (u north along the west wall, v inward)
OC = 51.3; WY = 13.2; WT = 3.2
def west_wall(nm, a, b, about=None):
    L = b - a; n = max(1, round(L / 4.2)); us = [(k + .5) * L / n - L / 2 for k in range(n)]
    wall(nm + " skin", wf.w(a, .5), wf.w(b, .5), 1.0, 8.0, WY, [(u, .15, 1.1, 2.6, FLAT) for u in us], about, walked=True)
    wall(nm + " arcade", wf.w(a, .5 + WT / 2), wf.w(b, .5 + WT / 2), WT - 1.0, 8.0, WY, [(u, 2.7, 0, 2.0, ptd(.12)) for u in us], walked=True)
west_wall("upper west wall south", 2, OC - 4.6, "the UPPER WEST WALL: deep arched casemates to the terrace, the inner wall's walk over them"); west_wall("upper west wall north", OC + 4.6, 83.8)
nf = frame(RING[1], RING[2]); wall("upper north-west wall", nf.w(-.4, WT / 2), nf.w(11.2, WT / 2), WT, 8, WY, [(2, .15, 1.1, 2.6, FLAT)], walked=True)
battlement("upper west parapet south", [wf.w(2, 0), wf.w(OC - 4.8, 0)], WY); battlement("upper west parapet north", [wf.w(OC + 4.8, 0), RING[1], nf.w(10.6, 0)], WY)
flight("west walk stair", wf.w(74, WT + .75), wf.w(60, WT + .75), 1.5, UP, WY, about="up to the west walk", landing=1.4)
flight("west walk steps", wf.w(9.9, 1.9), wf.w(0, 1.9), 2.4, WY, 16.5, about="the walk climbs to the Master's tower", landing=4.4)
OF = F(*wf.w(OC, 0), wf.yaw); OP = [OF.w(u, v) for u, v in [(-5, 13.5), (-5, -1.5), *[(5 * math.sin(a), -1.5 - 5 * math.cos(a)) for a in [-Q + PI * k / 8 for k in range(1, 8)]], (5, -1.5), (5, 13.5)]]
mass("west tower drum", [OF.w(u, v) for u, v in [(-5, .3), (-5, -1.5), *[(5 * math.sin(a), -1.5 - 5 * math.cos(a)) for a in [-Q + PI * k / 8 for k in range(1, 8)]], (5, -1.5), (5, .3)]], -13, 8)
tower("west tower", OP, UP, [WY], 17.7, 1.5, [(OF.w(0, 13.5), UP, 1.6, 2.6), (OF.w(-5, 1.9), WY, 1.3, 2.2), (OF.w(5, 1.9), WY, 1.3, 2.2)], slits=2, newel=(*OF.w(-1.9, 6.0), 1.3), about="the half-round WEST TOWER, once square")
item("furniture/pallet", *[OF.at(2.7, UP, 4 + 1.3 * k) for k in range(5)]); item("furniture/plank-chest", OF.at(-2.8, UP, 10.6, Q))
# the three great south towers
T1, T2, T3 = (-16.5, 27.6), (11.7, 29.5), (49.2, 24.9)
sw = ngon(*T1, 7.75, 16); MFr = F(*T2, .22); mid = [MFr.w(u, v) for u, v in [(-7.2, -8.7), *[(-7.2 * math.cos(PI * k / 8), 3.6 + 7.2 * math.sin(PI * k / 8)) for k in range(9)], (7.2, -8.7)]]
se = [(41, 9.4), *[(49.2 - 8.2 * math.cos(PI * k / 8), 24.9 + 8.2 * math.sin(PI * k / 8)) for k in range(9)], (57.4, 9.4)]
t1, t2, t3 = (-16.5 + 6.57, 27.6 - 6.57), MFr.w(-3.2, -8.7 - 1.66), (45.6, 9.4 - 1.66)
mass("south-west tower foot", sw, -12, UP); mass("middle tower foot", [MFr.w(-7.2, -2.0), *mid[1:-1], MFr.w(7.2, -2.0)], -12, UP); mass("south-east tower foot", [(47, 15.9), *se[1:-1], (57.4, 15.9)], -12, UP); mass("south-east tower foot, over the ramp", [(47, 9.4), (57.4, 9.4), (57.4, 15.9), (47, 15.9)], 2.4, UP)
sd = lambda a: (T1[0] + 7.6 * math.sin(math.radians(a)), T1[1] + 7.6 * math.cos(math.radians(a)))
tower("master's tower", sw, UP, [16.5], DECK, 2.8, [((-13.6, 20.58), UP, 1.4, 2.4), (sd(135), UP, 1.15, 2.3), (sd(135), 16.5, 1.15, 2.3), (wf.w(2, 1.9), 16.5, 1.3, 2.3), ((-9, 28.3), 16.5, 1.3, 2.3)], slits=2,
      windows=[((-20, 34.3), 16.5, 1.0, 1.9, 1.0), ((-24, 29), 16.5, 1.0, 1.9, 1.0), ((-12.5, 34), 16.5, 1.0, 1.9, 1.0)], gaps=[(sd(135), 1.0)], vaults=(*T1, 9.4, 9.4, .0, [3.0, None]), about="the MASTER'S TOWER: round, on the corner of the slope; in its upper room the Master of the Hospital's chamber")
tower("middle tower", mid, UP, [16.5], DECK, 3.1, [(MFr.w(3.2, -8.7), UP, 1.5, 2.6), *[(MFr.w(-3.2, -8.7), y, 1.15, 2.3) for y in (UP, 16.5)], (MFr.w(-7.2, -1.2), 16.5, 1.3, 2.3), (MFr.w(7.2, -1.2), 16.5, 1.3, 2.3)], slits=2,
      windows=[(MFr.w(u, -8.7), 16.5, .6, 1.9, 1.1) for u in (.2, 1.1, 2.6, 3.5)] + [(MFr.w(u, -8.7), UP, .5, 1.2, 4.2) for u in (0, .8)] + [(MFr.w(-4.5, 9.5), 16.5, 1.0, 2.0, 1.1), (MFr.w(0, 10.8), 16.5, 1.0, 2.0, 1.1), (MFr.w(4.5, 9.5), 16.5, 1.0, 2.0, 1.1)], gaps=[(MFr.w(-3.2, -8.7), 1.0)], vaults=(*MFr.w(0, 1.0), 8.4, 13.4, .22, [2.2, 2.4]), about="the MIDDLE TOWER, a horseshoe in plan, the mightiest wall to the south")
tower("south-east tower", se, UP, [16.5], DECK, 3.0, [((52.5, 9.4), UP, 1.5, 2.6), *[((45.6, 9.4), y, 1.15, 2.3) for y in (UP, 16.5)], ((41, 27), 16.5, 1.3, 2.3)], slits=2,
      windows=[((50.4, 9.4), 16.5, 1.0, 2.0, 1.2), ((53.8, 9.4), 16.5, 1.0, 2.0, 1.2), ((57.4, 15), 16.5, .8, 1.8, 1.2), ((57.4, 20), 16.5, .8, 1.8, 1.2), ((45, 32), 16.5, 1.0, 2.0, 1.1), ((49.2, 33.1), 16.5, 1.0, 2.0, 1.1), ((54, 32), 16.5, 1.0, 2.0, 1.1)], gaps=[((45.6, 9.4), 1.0)], vaults=(49.2, 21.2, 10.6, 18.0, 0, [1.4, 1.6]), about="the SOUTH-EAST TOWER, over the hairpin")
turret("master's turret", t1, T1, UP, [16.5, DECK]); turret("middle turret", t2, MFr.w(-3.2, 0), UP, [16.5, DECK]); turret("south-east turret", t3, (45.6, 20), UP, [16.5, DECK])
# the vaulted halls between them, the south walk on their roofs
range_("south hall west", [(-10.0, 27.0), (5.2, 30.4)], 3.3, 1.4, 2.8, UP, 11.4, 16.5, .15, left={0: [(1.5, 3.0, 0, 1.4, ptd(.15))]}, arches=[3.5, 11], lamps=6, about="the halls between the south towers, the south walk on their roofs")
range_("south hall east", [(18.6, 31.6), (41.6, 27.4)], 3.3, 1.4, 2.8, UP, 11.4, 16.5, .15, left={0: [(k, 3.0, 0, 1.4, ptd(.15)) for k in (-6, 0, 6)]}, arches=[3, 9, 14.5, 20.5], lamps=6)
for nm, a, b in (("west", (-9.6, 27.1), (5.0, 30.35)), ("east", (18.9, 31.55), (41.4, 27.45))):
    f = frame(a, b); L = math.dist(a, b); mass(f"south walk {nm}", [f.w(0, -4.7), f.w(L, -4.7), f.w(L, 6.1), f.w(0, 6.1)], 16.3, 16.52, walked=True)
    battlement(f"south walk {nm} parapet", [f.w(L, 6.1), f.w(0, 6.1)], 16.52); swept(f"south walk {nm} coping", [[[r4(f.w(u, -4.7)[0]), 16.52, r4(f.w(u, -4.7)[1])] for u in (.6, L - .4)]], [(0, 0), (.4, 0), (.4, .9), (0, .9)])
# the Master's chamber: its shafts, frieze and furniture
Y2 = 16.5
e8 = [k * PI / 4 for k in range(8)]; m8 = lambda r_, y, a_: [r4(T1[0] + r_ * math.sin(a_)), r4(y), r4(T1[1] + r_ * math.cos(a_)), r4(a_)]
A("master's shafts", {"type": "column", "radius": .13, "sides": 10, "height": 2.9, "at": [m8(4.68, Y2 + .35, a_) for a_ in e8]}, "the MASTER'S CHAMBER: a round room under a vault of eight ribs, slender shafts against its wall ...")
A("master's bases", {"type": "column", "radius": .22, "taper": .7, "sides": 8, "height": .35, "at": [m8(4.68, Y2, a_) for a_ in e8]}); A("master's capitals", {"type": "column", "radius": .13, "taper": 2.0, "sides": 8, "height": .4, "at": [m8(4.68, Y2 + 3.25, a_) for a_ in e8]})
A("master's vault", {"type": "dome", "radius": 5.02, "thickness": .25, "sides": 24, "head": {"profile": "segmental", "rise": 4.05}, "at": [[T1[0], Y2 + 3.65, T1[1], 0]]})
A("master's ribs", {"type": "arch", "width": 9.3, "depth": .36, "thickness": .34, "head": {"profile": "segmental", "rise": 3.72}, "at": [[T1[0], Y2 + 3.65, T1[1], r4(k * PI / 4)] for k in range(4)]}); A("master's boss", {"type": "column", "radius": .42, "taper": 1.2, "sides": 12, "height": .34, "at": [[T1[0], r4(Y2 + 3.65 + 3.55), T1[1], 0]]})


def rosette(r_=.13, d=.07, n=6):
    """a carved flower: petals round a boss, standing against a wall (its face to +z)"""
    V, FF = [0, 0, d], []
    for k in range(2 * n): a_ = k * PI / n; q = r_ if k % 2 else r_ * .68; V += [r4(q * math.sin(a_)), r4(q * math.cos(a_)), r4(d * (.9 if k % 2 else .25))]
    for k in range(2 * n): a_ = k * PI / n; q = r_ if k % 2 else r_ * .68; V += [r4(q * math.sin(a_)), r4(q * math.cos(a_)), 0]
    for k in range(2 * n): i, j = 1 + k, 1 + (k + 1) % (2 * n); m = 2 * n; FF += [0, j, i, i, j, j + m, i, j + m, i + m]
    return {"type": "mesh", "verts": V, "faces": FF, "kind": "moulding"}


A("master's flowers", {**rosette(), "at": [m8(4.83, Y2 + 3.2, PI + 2 * PI * k / 60)[:3] + [r4(2 * PI * k / 60)] for k in range(60)]}, "... and a frieze of carved flowers round it")
fr = [[r4(x), Y2 + 3.05, r4(z)] for x, z in inset_world(sw if area2(sw) < 0 else sw[::-1], 2.72)]
A("master's frieze", {"type": "sweep", "sharp": True, "closed": True, "step": 50, "path": fr, "profile": [[-.1, 0], [.1, 0], [.1, .06], [.03, .08], [.03, .3], [.12, .34], [.12, .4], [-.1, .4]]}, "the frieze's mouldings")
item("furniture/plain-bed", (T1[0] + 2.0, Y2, T1[1] + 1.5, .6)); item("furniture/kitchen-table", (T1[0] - 1.6, Y2, T1[1] - .8, .3)); item("furniture/gothic-chair", (T1[0] - 1.9, Y2, T1[1] - 1.9, .3)); item("furniture/gothic-chest", (T1[0] - 2.0, Y2, T1[1] + 2.6, PI - .6)); item("furniture/candlestand", (T1[0] + .2, Y2, T1[1] + 3.4, 0))
for f, y in ((MFr, UP), (MFr, Y2), (F(49.2, 20, 0), UP), (F(49.2, 20, 0), Y2)):
    item("furniture/pallet", *[f.at(-2.7 if f is MFr else -4.1, y, -2 + 1.4 * k) for k in range(4)]); item("furniture/trestle-table", f.at(1.6, y, 2, Q)); item("furniture/bench", f.at(2.45, y, 2, Q), f.at(.75, y, 2, Q)); item("furniture/plank-chest", f.at(2.6, y, 6.4, -Q))
item("weapons/crossbow", *[MFr.at(3.95, Y2, -3 + .8 * k, -Q) for k in range(3)])
# the parapets of the terraces
battlement("north parapet", [(4.4, -82.35), RING[3], (26, -81), (36.2, -75.6)], UP); battlement("east parapet", [EF.w(2, 0), EF.w(34, 0)], UP); battlement("east parapet south", [EF.w(49, 0), EF.w(73.5, 0)], UP)
def edge(nm, P): swept(nm, [[[r4(x), 7.96, r4(z)] for x, z in P]], [(0, 0), (.4, 0), (.4, .85), (0, .85)])
edge("court edge south", [(15.4, -9.95), (37.4, -9.95)]); edge("court edge east", [EF.w(39.5, 12.68), EF.w(34, 12.68)][::-1] if 0 else [EF.w(54.5, 12.68), EF.w(33.6, 12.68)][::1])
edge("court edge west", [HF.w(35.8, -.02), HF.w(31.2, -.02)])
item("siege/trebuchet", (30.0, UP, 2.5, Q)); item("furniture/barrel", (2.2, UP, 16.8, 0), (3.0, UP, 17.0, 1)); item("tools/sack-standing", (4.0, UP, 17.4, 0))
A("flag staff", {"type": "column", "radius": .07, "taper": .5, "height": 7.5, "sides": 8, "at": [[r4(T1[0]), DECK, r4(T1[1]), 0]]}); A("flag", {"type": "box", "width": 2.6, "length": .04, "height": 1.7, "at": [[r4(T1[0] + 1.34), DECK + 5.4, r4(T1[1]), 0]]}, "the Hospital's banner: a white cross on red")
A("flag cross", {"type": "box", "width": .36, "length": .06, "height": 1.7, "at": [[r4(T1[0] + 1.1), DECK + 5.4, r4(T1[1]), 0]]}); A("flag cross arms", {"type": "box", "width": 2.6, "length": .06, "height": .36, "at": [[r4(T1[0] + 1.34), DECK + 6.07, r4(T1[1]), 0]]})

mass("south-east tower paving", inset_world(se, 2.9), UP - .2, UP + .02, walked=True)
# ------------------------------------------------------------------------------------------------------------ rooms furnished
for f, u, y, v, a in ((of, 48, 0, -4.2, 0), (of, 21, 0, -4.2, 0), (EF, 30, 0, 2.4, 0), (EF, 12, 0, 2.4, 0), (MFr, -3.95, Y2, 1.5, Q), (MFr, -3.95, UP, 1.5, Q), (F(45.2, 18.5, 0), 0, UP, 0, Q), (F(45.2, 18.5, 0), 0, Y2, 0, Q), (F(52.0, 12.45, 0), 1.2, Y2, 0, 0), (F(-47.3, 62, 0), 0, LISTS + .05, 6.7, PI), (F(-47.3, 62, 0), 0, 3.3, 6.7, PI), (F(3.0, 32.4, -.22), 0, UP, 0, PI), (F(68.6, 25.38, 0), 0, -4.4, 0, PI)): rack(f, u, y, v, a)
A("arms rack posts", {"type": "box", "width": .09, "length": .12, "height": 1.8, "at": [[r4(x + w * math.cos(a)), r4(y - .05), r4(z - w * math.sin(a)), a] for x, y, z, a in RACK for w in (-1.02, 1.02)]}, "racks of arms")
A("arms rack rails", {"type": "box", "width": 2.1, "length": .1, "height": .08, "at": [[x, r4(y + h), z, a] for x, y, z, a in RACK for h in (.02, .7, 1.55)]})
SER = F(49.2, 20, 0)
for f, u, y, v in ((MFr, 0, UP, 2.5), (MFr, 0, Y2, 2.5), (SER, 0, UP, 4), (SER, 0, Y2, 4), (F(*T1, 0), 1.0, UP, -.4), (F(-2.5, 28.7, 0), 0, UP, 0), (F(30, 29.6, 0), 0, UP, 0), (F(-47.3, 57.6, 0), -2, 3.3, 0)): brazier(f, u, y, v)
A("brazier legs", {"type": "box", "width": .05, "length": .05, "height": .56, "at": [[r4(x + .22 * math.sin(k * 2.094)), y, r4(z + .22 * math.cos(k * 2.094)), 0] for x, y, z, a in BRAZ for k in range(3)]})
A("brazier bowls", {"type": "column", "radius": .3, "taper": 1.6, "sides": 12, "height": .26, "at": [[x, r4(y + .5), z, a] for x, y, z, a in BRAZ]}, "iron braziers"); A("brazier embers", {"type": "column", "radius": .42, "sides": 12, "height": .05, "at": [[x, r4(y + .74), z, a] for x, y, z, a in BRAZ]})
for f, y in ((MFr, UP), (SER, UP), (SER, Y2)):
    s = 1 if f is MFr else 1.15; item("furniture/pallet", *[f.at(-2.7 * (s if f is MFr else 1.5), y, 3.7 + 1.35 * k) for k in range(3)])
item("furniture/barrel", *[SER.at(4.6, UP, -6 + .8 * k) for k in range(5)]); item("tools/sack-standing", *[MFr.at(3.6, UP, 3 + .6 * k, k) for k in range(5)]); item("tools/crate", *[SER.at(4.5, Y2, 4 + .75 * k, Q) for k in range(4)])
SWF = F(-47.3, 62, 0); ring = lambda r_, a, y, t=0.0: [r4(-47.3 + r_ * math.sin(a)), y, r4(62 + r_ * math.cos(a)), r4(a + t)]
item("furniture/barrel-on-side", *[ring(6.0, a, LISTS + .05) for a in (-.5, -.36, -.22, 1.3, 1.44, 1.58)]); item("tools/sack-standing", *[ring(6.3, .75 + .1 * k, LISTS + .05) for k in range(4)]); item("tools/crate", *[ring(6.1, 2.2 + .16 * k, LISTS + .05) for k in range(3)])
item("furniture/barrel", *[ring(6.3, -1.25 - .13 * k, LISTS + .05) for k in range(4)]); item("tools/sack-standing", *[ring(6.25, -1.95 - .1 * k, LISTS + .05) for k in range(4)]); item("furniture/trestle-table", ring(4.4, -1.0, LISTS + .05))
item("furniture/pallet", *[ring(5.6, a, 3.3, Q) for a in (.45, .75, 1.05, 1.35)]); item("furniture/trestle-table", ring(4.2, 2.45, 3.3)); item("furniture/bench", ring(4.95, 2.45, 3.3), ring(3.45, 2.45, 3.3)); item("furniture/plank-chest", ring(6.3, .2, 3.3, PI))
SQF = F(-8.1, 80.6, -.12)
for y in (-2.7, 3.3): item("furniture/barrel" if y < 0 else "furniture/pallet", *([SQF.at(4.6, y, -2 + .8 * k) for k in range(6)] if y < 0 else [SQF.at(4.1, y, -1 + 1.3 * k) for k in range(4)]))
item("tools/crate", *[SQF.at(-4.5, -2.7, 1 + .8 * k, Q) for k in range(4)]); item("tools/sack-standing", *[SQF.at(-1.5 + .6 * k, -2.7, 4.7, k) for k in range(5)]); item("furniture/trestle-table", SQF.at(-.2, 3.3, 4.2)); item("furniture/bench", SQF.at(-.2, 3.3, 5.0), SQF.at(-.2, 3.3, 3.4))
rack(SQF, -4.98, 3.3, 1.5, Q); x, y, z, a = RACK[-1]
for n, w_ in (("arms rack posts", (-1.02, 1.02)), ): D.parts[n]["at"] += [[r4(x + w * math.cos(a)), r4(y - .05), r4(z - w * math.sin(a)), a] for w in w_]
D.parts["arms rack rails"]["at"] += [[x, r4(y + h), z, a] for h in (.02, .7, 1.55)]
# ribs of the outer round and square towers' rooms, sprung from their pillars
A("round tower arches", {"type": "arch", "width": 5.0, "depth": .5, "thickness": .7, "head": ptd(.1), "at": [ring(4.3, k * PI / 3 + PI / 9, y, Q) for k in range(6) for y in (-.6, 6.3)]}, "arches from the pillar to the walls")
A("square tower arches", {"type": "arch", "width": 2.8, "depth": .45, "thickness": .9, "head": ptd(.1), "at": [SQF.at(s * 3.72, y, 0) for s in (-1, 1) for y in (.9, 7.0)]}); A("square tower south arches", {"type": "arch", "width": 3.7, "depth": .45, "thickness": .9, "head": ptd(.1), "at": [SQF.at(0, y, 4.17, Q) for y in (.5, 6.5)]})
A("round tower imposts", {"type": "box", "width": .8, "length": .55, "height": .45, "at": [ring(q, k * PI / 3 + PI / 9, y - .43) for k in range(6) for y in (-.6, 6.3) for q in (1.75, 6.72)]})
# the long rooms: bins of grain, tuns, shelves
HG = F(65.8, 22, 0); item("furniture/trestle-table", HG.at(-.6, -4.4, 1.6)); item("furniture/bench", HG.at(-.6, -4.4, 2.35), HG.at(-.6, -4.4, .85)); item("furniture/barrel", *[HG.at(5.7, -4.4, -.8 + .8 * k) for k in range(4)]); brazier(HG, 2.6, -4.4, .6)
item("tools/sack-standing", *[(r4(xs[i] + 1.3 + .62 * k), 0, r4(zs[j] + s * .35), k) for i, j in ((1, 1), (2, 2), (3, 1)) for k in range(3) for s in (-1, 1)]); item("furniture/barrel", *[(r4(xs[i] - 1.35 - .8 * k), 0, r4(zs[j]), 0) for i, j in ((1, 2), (2, 1), (3, 2)) for k in range(2)])
BIN = [of.at(u, 0, -3.5) for u in (43.5, 45.6)] + [of.at(u, 0, 3.5) for u in (43.5, 45.6)] + [[r4(xs[0] + 1.0), 0, r4(zs[0] + 1.6 + 2.1 * k), Q] for k in range(3)]
A("grain bins", {"type": "enclosure", "plan": {"rect": [1.9, 1.3]}, "thickness": .06, "height": .95, "openings": [], "at": BIN}, "timber bins of grain"); A("grain", {"type": "box", "width": 1.8, "length": 1.2, "height": .74, "at": BIN})
item("furniture/barrel-on-side", *[(r4(mx(i)), 0, r4(zs[-1] - .55), 0) for i in (0, 2, 3, 5)], *[(r4(mx(i) + .85), 0, r4(zs[-1] - .55), 0) for i in (0, 2, 3, 5)], *[(r4(mx(i) - .85), 0, r4(zs[-1] - .55), 0) for i in (0, 2, 3, 5)]); item("tools/crate", *[(r4(xs[3] + .9 + .95 * k), 0, r4(zs[1] - 1.3), 0) for k in range(3)])
item("furniture/woodpile", of.at(56.5, 0, 3.6)); item("tools/oven-peel", of.at(57.0, .02, -3.95)); FREE.add("oven-peel"); item("tableware/cauldron", of.at(66.6, 0, -3.3)); item("furniture/pallet", *[of.at(25 + 1.9 * k, 0, -3.4, Q) for k in range(8)])
item("furniture/pallet", *[(r4(-7.5 + 1.4 * k), UP, r4(29.8 + .3 * k), r4(Q - .22)) for k in range(5)], *[(r4(22 + 1.5 * k), UP, r4(33.0 - .27 * k), r4(Q + .18)) for k in range(9) if k not in (4,)])
LAMPS = [p for p in LAMPS if all(math.dist((p[0], p[2]), q) > .5 for q in ((5.12, -70.81), (8.53, 16.86)))]     # (these two would hang in a passage)
A("lamp brackets", {"type": "box", "width": .24, "length": .2, "height": .12, "at": [[x, r4(y - .12), z, a] for x, y, z, a in LAMPS]}, "stone brackets with oil lamps"); item("tools/oil-lamp", *LAMPS)

# ------------------------------------------------------------------------------------------------------------ the masonry's detail
for (w_, t_, h_), at_ in MERLON.items(): D.parts.setdefault("merlons", None); D.parts.pop("merlons"); A("merlons" if h_ == 1.0 else f"merlons {h_}", {"type": "box", "width": w_, "length": t_, "height": h_, "at": at_}, "the merlons of the inner ward and the towers")
for n in [n for n in D.build if n.startswith("merlons")]:                     # (each with its loop; the curtain's own run along z, mine along x; built last, on what carries them)
    p = D.parts[n]; mine = p["width"] > p["length"]; w_, t_ = (p["width"], p["length"]) if mine else (p["length"], p["width"]); at = []
    for x, y, z, a in p["at"]:
        if math.dist((x, z), (-55.17, 54.82)) < .3: continue                  # (one would stand half over the round tower's wall)
        a = a + PI if mine else a - Q; at.append([r4(x + t_ / 2 * math.sin(a)), y, r4(z + t_ / 2 * math.cos(a)), r4(a)])
    D.parts[n] = {"type": "wall", "width": w_, "height": p["height"], "thickness": t_, "glass": False, "tiers": [{"openings": [op(0, .13, p["height"] - .78, p["height"] - .26, FLAT)]}], "at": at, **({"_about": p["_about"]} if "_about" in p else {})}
    D.build.remove(n); D.build.append(n)
for n in [n for n in D.build if n.endswith(" stair") and D.parts[n]["type"] == "spiral-stair" and n.startswith(("tower west", "north", "windmill", "south half"))]: D.parts[n]["radius"] = r4(D.parts[n]["radius"] + .08)

FR, SEEN = {}, set()
def frame_(x, y, z, o, w, h, head, room):
    """a dressed surround standing 6 cm out of the wall round an opening w wide, h from sill to springing"""
    slit = w < .4; m = .3 if slit else .24; b = .28 if slit else (.2 if y is not None else 0); rise = 0 if head is FLAT or head.get("profile") == "flat" else w / 2 * math.sqrt(1 + 2 * head.get("spread", 0))
    if w + 2 * m > room: return
    key = (r4(round(w, 2)), r4(round(h, 2)), "flat" if not rise else r4(head.get("spread", 0)))
    FR.setdefault(key, []).append(([r4(x + o[0] * .06), r4(y - b), r4(z + o[1] * .06), r4(math.atan2(*o))], m, b, rise, head))


for n in list(D.build):
    p = D.parts[n]
    if p["type"] == "enclosure" and p.get("faces") and ("tower" in n or n in ("bastion", "hairpin hall")):
        P = p["plan"]["points"] if "points" in p["plan"] else None
        if not P: continue
        x0, y0, z0, _ = p["at"][0]
        for i, T_ in p["faces"].items():
            a, b = P[int(i)], P[(int(i) + 1) % len(P)]; L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (-e[1], e[0]); y = y0
            if inside((a[0] + b[0]) / 2 + o[0] * .2, (a[1] + b[1]) / 2 + o[1] * .2, P): o = (-o[0], -o[1])
            for t in T_:
                for q in t.get("openings", ()):
                    if q.get("sill", 0) > 0 and q["width"] <= 1.3: frame_(x0 + (a[0] + b[0]) / 2 + e[0] * q["at"], y + q["sill"], z0 + (a[1] + b[1]) / 2 + e[1] * q["at"], o, q["width"], q["springing"] - q["sill"], q["head"], min(L - 2 * abs(q["at"]), 9) if len(P) > 8 else 9)
                y += t.get("h", 0)
    elif p["type"] == "wall" and (n.endswith(" outer") or " part " in n and n.endswith("outer") or n.startswith("upper west wall") and n.endswith("skin") or n.startswith(("east range north left", "east range south left", "long hall left")) and "embrasures" not in n):
        y0 = p["at"][0][1]
        for t in p["tiers"]:
            for q in t.get("openings", ()):
                if q["width"] < .4:
                    for x, _, z, a in p["at"]: c, s_ = math.cos(a), math.sin(a); u, v = q["at"], -p["thickness"]; frame_(x + u * c + v * s_, y0 + q["sill"], z - u * s_ + v * c, (-s_, -c), q["width"], q["springing"] - q["sill"], q["head"], 9)
            y0 += t.get("h", 0)
for k, (key, L) in enumerate(sorted(FR.items(), key=str)):
    w, h, _ = key; _, m, b, rise, head = L[0]
    A(f"dressed frames {k + 1}", {"type": "wall", "width": r4(w + 2 * m), "height": r4(b + h + rise + .28), "thickness": .1, "glass": False, "tiers": [{"openings": [op(0, w, b, r4(b + h), head)]}], "at": [q[0] for q in L]}, "smooth dressed surrounds of the loops and windows" if k == 0 else None)


def courses(nm, P, ys, out=.13, h=.24):
    P = [tuple(q) for q in P]; P = P if area2(P) < 0 else P[::-1]
    o = 1 if not inside(*[(P[0][k] + P[1][k]) / 2 + .2 * d for k, d in ((0, -(P[1][1] - P[0][1]) / math.dist(P[0], P[1])), (1, (P[1][0] - P[0][0]) / math.dist(P[0], P[1])))], P) else -1
    A(nm, {"type": "sweep", "sharp": True, "closed": True, "step": 400, "paths": [[[r4(x), y, r4(z)] for x, z in P] for y in ys], "profile": [[r4(o * u), v] for u, v in ((-.08, 0), (out * .4, 0), (out, h * .45), (out, h), (-.08, h))][::o]})


for nm, P, ys in (("master's tower", sw, (16.1, 24.5)), ("middle tower", mid, (16.1, 24.5)), ("south-east tower", se, (16.1, 24.5)), ("latrine tower", PT, (7.6, 17.1)), ("west tower", OP, (17.2,)), ("south-west round tower", SW, (2.9, 9.3)), ("great square tower", SQ, (2.9, 9.1)), ("gate tower", GATE, (-1.4, 4.1))): courses(nm + " string course", P, ys)
for n in [n for n in D.build if n in ("tower west 1", "tower west 2", "tower west 3", "north-west tower", "windmill tower", "north tower", "north-east tower", "south half-round tower")]:
    p = D.parts[n]; x, y, z, _ = p["at"][0]; courses(n + " string course", [(x + a, z + b) for a, b in p["plan"]["points"]], (r4(y + p["height"] - .5), r4(y + p["height"] - 4.8)))

# the gate: an outer arch on imposts, a band of writing, a box machicolation
GF = F(81.3, -56, Q)                                                          # (u north along the face, v out of it)
A("gate outer arch", {"type": "arch", "width": 3.0, "depth": .55, "thickness": .45, "head": ptd(.3), "at": [GF.at(0, -9.9, .2)]}, "the GATE's pointed arch of two orders ..."); A("gate jambs", {"type": "box", "width": .55, "length": .45, "height": 2.35, "at": [GF.at(s * 1.775, -12.5, .2) for s in (-1, 1)]}); A("gate imposts", {"type": "box", "width": .72, "length": .56, "height": .25, "at": [GF.at(s * 1.775, -10.15, .2) for s in (-1, 1)]})
A("gate machicolation corbels", {"type": "box", "width": .4, "length": .95, "height": .42, "at": [GF.at(u, y, v) for u in (-1.5, -.5, .5, 1.5) for y, v in ((-3.62, .1), (-3.2, .35), (-2.78, .55))]}, "... and the machicolation over it"); A("gate machicolation", {"type": "enclosure", "plan": {"rect": [3.6, 1.3]}, "thickness": .28, "height": 2.3, "glass": False, "openings": [], "faces": {str(k): [op(u, .14, .8, 1.6, FLAT) for u in ((-.9, .9) if k % 2 == 0 else (0,))] for k in range(4)}, "at": [GF.at(0, -2.36, .62)]})


def writing(nm, f, y, v, w, rows, h, seed, about):
    """carved lines: only their strokes (uprights, hooks, dots), no readable text"""
    q = random.Random(seed); S = {0: [], 1: [], 2: []}
    for j in range(rows):
        u = -w / 2
        while u < w / 2 - .05: k = q.choice((0, 0, 0, 1, 1, 2)); S[k].append(f.at(u, y - j * h * 1.45 + (h * .25 if k == 2 else 0), v)); u += h * q.choice((.34, .42, .42, .75))
    for k, (a, b, c) in enumerate(((h * .16, h, 0), (h * .5, h * .18, 0), (h * .18, h * .2, 0))): A(f"{nm} strokes {k + 1}", {"type": "box", "width": r4(a), "length": .02, "height": r4(b), "at": S[k]}, about if k == 0 else None)


D.parts.pop("gate inscription"); D.build.remove("gate inscription"); A("gate inscription", {"type": "box", "width": 4.6, "length": .1, "height": .95, "at": [GF.at(0, -7.2, .04)]}, "over the gate the band of writing of 1271"); writing("gate inscription", GF, -6.65, .1, 4.3, 2, .3, 3, "strokes only")
LI = F(*HF.w(U0 + 20, 17.65), HF.yaw)
A("loggia inscription", {"type": "box", "width": .54, "length": .05, "height": .84, "at": [LI.at(0, 2.5, .02)]}, "on the buttress beside the small door: Sit tibi copia, sit sapientia, formaque detur; inquinat omnia sola superbia si comitetur"); writing("loggia inscription", LI, 3.19, .05, .46, 5, .1, 9, "strokes only")

for path, at_ in sorted(ITEMS.items()): A("furnishing " + path.split("/")[1], {"type": "item", "item": "items/" + path, "seed": 1, "at": at_, **({"solid": False} if path.split("/")[1] in FREE else {})})
def lump(seed, a, h, n=7):
    """a rough stone or a bush: three rings of uneven points and a top"""
    q = random.Random(seed); V, FF = [], []
    for y, k in ((-.5, 1.0), (.25, 1.0), (.72, .62)): 
        for j in range(n): t = 2 * PI * (j + q.uniform(-.25, .25)) / n; e = a * k * q.uniform(.72, 1.15); V += [r4(e * math.sin(t)), r4(h * y + q.uniform(-.1, .1) * h), r4(e * math.cos(t) * .8)]
    V += [0, h, 0]
    for i in (0, 1):
        for j in range(n): p_, o_ = i * n + j, i * n + (j + 1) % n; FF += [p_, o_, o_ + n, p_, o_ + n, p_ + n]
    for j in range(n): FF += [2 * n + j, 2 * n + (j + 1) % n, 3 * n]
    return {"type": "mesh", "verts": V, "faces": FF, "kind": "rock"}


rk = random.Random(11); ROCKS, BUSH = {0: [], 1: [], 2: [], 3: []}, {0: [], 1: [], 2: []}; PATHD = lambda x, z: abs(RL.project((x, z))[1])
for k in range(9000):
    x, z = rk.uniform(-104, 134), rk.uniform(-164, 178)
    if inside(x, z, OUTER) or PATHD(x, z) < 4.5: continue
    d = abs(OL.project((x, z))[1]); g = math.hypot(gy(x + 1.5, z) - gy(x - 1.5, z), gy(x, z + 1.5) - gy(x, z - 1.5)) / 3; near = 58 < x < 112 and -45 < z < 60
    if len(sum(ROCKS.values(), [])) < 420 and d > 2.0 and rk.random() < (.05 if g < .45 else .22) * (2.2 if d < 12 or near else 1):
        i = rk.choice((0, 0, 1, 1, 2, 3) if d > 5 else (0, 1)); ROCKS[i].append([r4(x), r4(gy(x, z) - .12), r4(z), r4(rk.uniform(0, 6.2))])
    elif sum(map(len, BUSH.values())) < 620 and d > 1.6 and rk.random() < .1: i = rk.choice((0, 0, 1, 1, 2)); BUSH[i].append([r4(x), r4(gy(x, z) - .1), r4(z), r4(rk.uniform(0, 6.2))])
for k in range(70): x, z = rk.uniform(78, 98), rk.uniform(-36, 52); d = abs(OL.project((x, z))[1]); ROCKS[k % 4].append([r4(x), r4(gy(x, z) - .1), r4(z), r4(rk.uniform(0, 6.2))]) if 1.5 < d < 14 and not inside(x, z, OUTER) and PATHD(x, z) > 5 else None
WALKS = [Line([(66, -66), (52, -92), (30, -103), (4, -108), (-22, -91), (-31.5, -55), (-37, -10), (-42, 22), (-46, 50)], False)]
SLOPE_ = Line([(58, 30), (43, 34.6), (25, 38.9), (9, 38.0), (-21.4, 31.4), (-9.6, -73.8)], False); NORTH_ = Line([(-9.6, -73.8), (3.6, -82.2), (26, -81), (41.3, -69), (46.6, -31)], False)
STONES = []
for k in range(1500):                                                       # (in the outer ward: fallen stones and tufts along the walls' feet, the way left clear)
    x, z = rk.uniform(-52, 70), rk.uniform(-120, 52)
    if not inside(x, z, OUTER) or inside(x, z, BASIN): continue
    d, t, w = abs(OL.project((x, z))[1]), min(abs(SLOPE_.project((x, z))[1]), abs(NORTH_.project((x, z))[1])), abs(WALKS[0].project((x, z))[1])
    if inside(x, z, RING + [(36, -76), (46, -30), (57, 28), (41, 34), (-20, 32)]) or t < 9.6 or d < 4.6 or w < 1.9 or x > 46 or (z > -60 and x > -16) or math.dist((x, z), (12, -90)) < 9: continue
    (STONES if len(STONES) < 60 and k % 3 == 0 else BUSH[2])[len(STONES) if 0 else 0:0] = [[r4(x), r4(LISTS - .06), r4(z), r4(rk.uniform(0, 6.2))]] if len(STONES) < 60 or k % 4 == 0 else []
for i, (a_, h_) in enumerate(((.8, .55), (1.3, .9), (2.1, 1.3), (3.0, 2.0))): A(f"rocks {i + 1}", {**lump(i, a_, h_, 7), "at": ROCKS[i]}, "limestone breaking through the turf" if i == 0 else None)
for i, (a_, h_) in enumerate(((.7, .7), (1.15, 1.2), (.42, .4))): A(f"scrub {i + 1}", {**lump(20 + i, a_, h_, 6), "at": BUSH[i]}, "thorn and broom on the slopes" if i == 0 else None)
A("fallen stones", {"type": "box", "width": .62, "length": .42, "height": .34, "at": STONES})
way = [RL.at(q) for q in [1.5 + 2.5 * k for k in range(int(RL.L / 2.5))] if RL.at(q)[1] > -160]
swept("approach", [[[r4(x), r4(max(gy(x, z), gy(x + 1.4, z), gy(x - 1.4, z), gy(x, z + 1.4), gy(x, z - 1.4))), r4(z)] for x, z in way]], [(-1.9, -1.2), (1.9, -1.2), (1.9, .06), (1.2, .1), (-1.2, .1), (-1.9, .06)], "the path up from the village to the gate", walked=True)
swept("ward path", [[[x, LISTS, z] for x, z in WALKS[0].P]], [(-1.0, -.2), (1.0, -.2), (1.0, .035), (-1.0, .035)], "a trodden path round the outer ward", walked=True)
rnd = random.Random(5); trees = []
while len(trees) < 70:
    x, z = rnd.uniform(-98, 130), rnd.uniform(-160, 175); d = abs(OL.project((x, z))[1])
    if inside(x, z, OUTER) or d < 16 or inside(x, z, WORK) or abs(RL.project((x, z))[1]) < 8 or (x < 40 and rnd.random() < .85): continue
    trees.append((x, gy(x, z) - .5, z))
plant(D, "broadleaf", trees[:45], "oak"); plant(D, "cypress", trees[45:52]); plant(D, "orange", trees[52:], "olive")

D.write(f"assets/architecture/{NAME}.json", "Krak des Chevaliers",
        "KRAK DES CHEVALIERS, Qal'at al-Hosn in Syria: the Hospitallers' castle as they finished it, about 1271. In at the east gate and up the long vaulted ramp, round its hairpin and through the inner gate to the lower court: the great hall behind its Gothic loggia, the chapel, "
        "the 120 m long hall with its oven, well and latrines, the pillared store, jars and oil press; up to the terraces, the round platform and the Master's chamber in the south-west tower; round both wall walks, over the great stone slope and the open cistern. The south front's outer towers "
        "as Baybars and Qalawun rebuilt them. Outlines after OpenStreetMap (c OpenStreetMap contributors, ODbL 1.0), rooms after the surveys of Rey and Deschamps; " + CREDIT + ".",
        era="1170 - today", region="Syria", railing={"type": "stone", "height": .9})
p = os.path.join(ROOT, f"assets/architecture/{NAME}.json"); s = open(p).read()
s = re.sub(r'"(verts|faces)": \[([^\]]*)\]', lambda m: f'"{m[1]}": [' + re.sub(r"\s+", "", m[2]) + "]", s)
s = re.sub(r'\[\s*(-?[\d.e-]+(?:,\s*-?[\d.e-]+)*)\s*\]', lambda m: "[" + re.sub(r"\s+", "", m[1]) + "]", s); open(p, "w").write(s)

# ------------------------------------------------------------------------------------------------------------ the finish
PALE, OLD, BOSS = ["#cfc3a6", "#bfb192", "#9a8c70", "#dccfb4"], ["#a79d86", "#948a73", "#736a56", "#b9af98"], ["#c9bd9f", "#baad8d", "#a19375", "#d6cbb0"]
DRESS, INNER, RUB = ["#ded2b4", "#d2c4a2", "#b5a685", "#e8dec6"], ["#b0a182", "#a09172", "#7c7057", "#beb092"], ["#b3a993", "#a1977f", "#8f8570", "#c1b8a3"]
VLT = ["#b3a78c", "#a4987d", "#8b8067", "#c2b69b"]
ns = lambda *w: [n for n in D.build if any(n.startswith(q) for q in w)]
has = lambda *w: [n for n in D.build if any(q in n for q in w)]
outer = ns("outer wall") + ns("tower west", "north-west tower", "windmill tower", "north tower", "north-east tower", "south half-round")
bossed = ns("inner gate tower", "inner gate front", "gate tower", "great square tower", "south-west round tower", "hairpin", "bastion", "latrine tower", "middle tower", "south-west tower foot", "south-east tower", "master's tower", "master's turret", "middle turret")
wood = lambda *w: {"parts": ns(*w), "pattern": "timber/planks", "palette": "oak"}
def rule(parts, pattern, palette, scale=1.0, **k): return {"parts": parts, **{a: b for a, b in k.items() if a != "_about"}, "pattern": pattern, "palette": palette, **({"scale": scale} if scale != 1 else {}), **({"_about": k["_about"]} if "_about" in k else {})}
fin = {"name": "Krak des Chevaliers", "building": f"architecture/{NAME}", "_about": "limestone in its several dresses: rubble in the outer curtain, bosses on the towers, smooth dressed stone round openings, in the loggia and the chapel, grey weathered blocks on the slope; plaster in the chapel; earth and gravel in the outer ward",
       "stone": {"color": "#cfc3a6", "accent": "#a79d86", "pat": "ashlar"}, "rules": [
    rule(ns("hill slope"), "materials/grass", ["#a79c74", "#948b63", "#b8ad87", "#7d7a52"], 2.2, _about="dry grass"),
    rule(ns("hill rock", "north rock", "rocks", "fallen stones"), "stone/rock face", ["#a19783", "#857b68", "#635b4c", "#b8ae99"], 1.6), rule(ns("scrub"), "materials/grass", ["#6a7143", "#565d35", "#7f8452", "#454b2a"], .8),
    rule(ns("hill road", "forecourt", "approach", "ward path"), "stone/sand", ["#c6b896", "#b5a684", "#d3c6a7", "#9e9071"], 1.3, _about="trodden gravel"),
    rule(ns("lists"), "stone/sand", ["#b5a37c", "#a19069", "#c4b48e", "#887853"], 1.5, surface="floor", _about="earth"), rule(ns("stables floor", "east hall floor"), "stone/sand", ["#8f7c58", "#7c6b4b", "#a08d67", "#675840"], surface="floor"),
    {"parts": ["basin water", "well water"], "color": "#4f6650", "accent": "#5f765c"},
    rule(ns("oak crowns"), "materials/grass", ["#59683a", "#47562d", "#6c7a47", "#364323"], 2), rule(ns("olive crowns"), "materials/grass", ["#7c8560", "#68724e", "#929a75", "#545e3d"]),
    rule(ns("cypress foliage", "cypress spires"), "materials/grass", ["#3f5233", "#334428", "#4d613d", "#28361f"]), {"parts": ns("oak trunks", "olive trunks", "cypress trunks", "flag staff"), "color": "#6b5a45"},
    wood("gate leaves", "stall ", "arms rack", "grain bins", "hanging poles"), rule(["grain", "fodder"], "stone/sand", ["#c9a75c", "#b89449", "#d8ba74", "#98793a"], 2), {"parts": ns("portcullis", "brazier bowls", "brazier legs"), "color": "#2d2b28"}, {"parts": ["brazier embers"], "color": "#c8501e"},
    rule(["hangings"], "fabrics/lozenge", ["#8a2f2a", "#c79a45", "#74251f", "#a5463a"], 9), rule(["chapel painted plaster", "chapel painted arch"], "fabrics/vine", ["#e6dcc6", "#a5382c", "#b5654a", "#d9ccb0"], 9),
    {"parts": ["great hall banner", "flag", "altar frontal cross", "altar frontal arms"], "color": "#8f2323"}, {"parts": ["great hall banner cross", "great hall banner arms", "flag cross", "flag cross arms", "altar cloth"], "color": "#eee8da"}, {"parts": ["altar cross", "altar cross arms"], "color": "#b98d3a"},
    {"parts": has("strokes"), "color": "#6d604a"}, rule(["jar collars", "eye kerbs"], "stone/plaster", ["#bdb196", "#aa9e83", "#cbc0a6", "#948970"]),
    rule(ns("oven"), "stone/brick", ["#a5795a", "#8c6248", "#b98d6c", "#6f5040"]),
    rule(ns("entrance ramp paving", "upper ramp paving"), "stone/rubble", ["#9d937f", "#8a806d", "#6d6454", "#b0a692"], .7, surface="floor", _about="worn cobbles for hooves"),
    rule(ns("chapel vault", "chapel apse vault", "master's vault"), "stone/plaster", ["#cdc3ac", "#beb39a", "#d9d0bb", "#aba087"], _about="old lime plaster"), rule(["chapel apse", "chapel north", "chapel south"], "stone/plaster", ["#c9bea5", "#b9ad92", "#d6ccb5", "#a79b80"], side="in", surface="wall"),
    rule(ns("dressed frames", "loggia", "great hall ribs", "great hall corbels", "chapel arches", "chapel pilasters", "chapel arcade", "chapel cornice", "chapel north arcade", "chapel south arcade", "altar", "font", "master's shafts", "master's bases", "master's capitals", "master's ribs", "master's boss", "master's flowers", "master's frieze", "gate outer arch", "gate jambs", "gate imposts", "gate inscription", "gate machicolation", "merlons", "box machicolations", "machicolation corbels") + has("string course", " arches", " imposts", " ribs "), "stone/ashlar fine", DRESS, .9, _about="smooth dressed stone"),
    rule([n for n in D.build if n.endswith(" vault") or " vault " in n or "vaults" in n or " eye " in n], "stone/ashlar", VLT, .55, surface="ceiling", _about="the vaults, small rough stones"), rule([n for n in D.build if (n.endswith(" vault") or " vault " in n or "vaults" in n or " eye " in n)], "stone/ashlar", VLT, .55, surface="wall"),
    rule(ns("east slope", "talus"), "stone/ashlar", ["#a29a89", "#8d8574", "#6a6353", "#b5ad9c"], .95, moss=True, _about="the slope: grey, weathered"),
    rule(outer, "stone/rubble", RUB, .95, side="out", surface="wall", moss=True, _about="the outer curtain: rough courses"),
    rule(bossed, "stone/rusticated", BOSS, 1.05, side="out", surface="wall", moss=True, _about="bossed blocks, 53 by 95 cm"),
    rule(ns("great hall", "chapel"), "stone/ashlar fine", DRESS, 1.1, surface="wall"),
    rule(["inner ward floor"], "floors/flagstones", ["#a89d87", "#958a74", "#776d59", "#b8ad97"], .8, surface="floor", _about="the court's worn paving"), rule(None, "floors/flagstones", ["#bcae90", "#a99b7d", "#8a7d62", "#cbbea2"], .8, surface="floor"),
    rule(None, "stone/ashlar", INNER, .82, side="in", surface="wall"), rule(None, "stone/ashlar", PALE, .95, moss=True)]}
for q in fin["rules"]:
    if q.get("parts", 0) is None: q.pop("parts")
write_json(f"assets/finishes/{NAME}.json", fin)
index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}"))
