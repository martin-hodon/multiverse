"""villa_este.py -- THE VILLA D'ESTE AT TIVOLI, villa and whole garden (key hundred-fountains, 2027-01-01): every fountain of Pirro Ligorio's garden on its steep hill.
Plan (c) OpenStreetMap contributors, ODbL 1.0, turned so that the garden's axis is +z (down the hill) and the villa's front lies along x; EU-DEM (Copernicus) for the fall of the hill, both in osm/.
MEASURED: every path, stair, hedge, pond, basin, the walls, the villa's outline. FROM THE HEIGHTS, rounded to terraces: the villa's court 37 m over the lower garden, the Vialone 29, the Cardinal's Walk 22, the Hundred Fountains 15, the Dragons 9, the fishponds 1.
ESTIMATED: the fountains' own measures, the villa's storeys and rooms.    python3 code/tools/archgen/villa_este.py"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import at, r4
import mapped
from monument import box
from monuments_west import comp, flow
from stairs import flight_foot
from statuary import statue
from garden import PAINT
from geom import inside_pt
from great import bar, CORN, HORSE, FLAT, Great, Mesh, ngon, offset, PED, PI, Q, rect, ROUND, SUR, win
from precinct import crowd, GREEN, Grounds, LAWN
from quinta import cutline, fence, gap, Land, noise, smooth
KEY = "hundred-fountains"; C, AXIS = (-69.5, 29.5), (-.5639129, -.8258343)            # the Dragons' middle in the extract, and the way down the axis
T = lambda p: ((p[0] - C[0]) * AXIS[1] - (p[1] - C[1]) * AXIS[0], (p[0] - C[0]) * AXIS[0] + (p[1] - C[1]) * AXIS[1])
COURT, VIAL, CARD, CENTO, DRAGONS, LOW = 36.9, 29.0, 22.0, 15.0, 8.9, 1.0
REGION = [(90, 135), (-54, 135), (-60, 119), (-73, 109), (-83, 98), (-106, 98), (-106, 28), (-135, 23), (-150, 10), (-156, -20), (-138, -36), (-138, -64), (-84, -84), (-74, -108), (-43, -122), (-20, -117), (40, -117), (68, -108), (68, -80), (78, -66), (78, -34), (102, -34), (102, 8), (90, 8)]
K_BOX = {"pattern": GREEN[0], "palette": GREEN[1]}
TRAV, OLD, MAR, RUB = ("stone/travertine", "travertine"), ("stone/travertine", ["#a39c84", "#8f8a70", "#b1aa92", "#74755a"]), ("stone/marble", "ivory"), ("stone/rubble", "fieldstone"); MOSS = ("stone/rock face", ["#77744f", "#5f6a3c", "#8a8468", "#4f5d33"]); ROCK = ("stone/rock face", ["#9c967a", "#8a8468", "#aaa488", "#747048"]); MOSAIC = ("mosaic/tessellatum plain", ["#aaa286", "#8f9a8a", "#c0ae80", "#788a84"])
ring = lambda r, n, k=0.0: [(r * math.sin(2 * PI * (i + k) / n), r * math.cos(2 * PI * (i + k) / n), 2 * PI * (i + k) / n) for i in range(n)]


# ---- the hill
AVENUE = lambda x: DRAGONS + (23 - DRAGONS) * max(0, min(1, (-36 - x) / 92))          # the long stair from the Dragons' walk up to Pegasus
XS = (-156, -128, -104, -79, -66, -46, -36, 102); ZS = (-9, 11, 16, 46, 71, 100, 135)
TABLE = [(23, 23, 16.5, 16.5, CENTO, CENTO, CENTO, CENTO), *[tuple(AVENUE(x) for x in XS)] * 2, (14, 14, 13.5, 13.5, 5.5, LOW, LOW, LOW), (13.5, 13.5, 13.5, 13.5, 5, LOW, LOW, LOW), (12, 12, 12, 8, 3.4, .6, .2, .1), (6, 6, 5, 3, .6, .05, .03, .03)]


def table(x, z):
    i = max(0, min(len(XS) - 2, sum(x >= v for v in XS) - 1)); j = max(0, min(len(ZS) - 2, sum(z >= v for v in ZS) - 1)); u, v = max(0, min(1, (x - XS[i]) / (XS[i + 1] - XS[i]))), max(0, min(1, (z - ZS[j]) / (ZS[j + 1] - ZS[j])))
    return (TABLE[j][i] * (1 - u) + TABLE[j][i + 1] * u) * (1 - v) + (TABLE[j + 1][i] * (1 - u) + TABLE[j + 1][i + 1] * u) * v


FLATS = [((-37.7, 60.7, -71.3, -42), VIAL), ((-37.7, 60.7, -71.3, -57.5), 31.9), ((60.7, 78, -57.5, -42), VIAL), ((-117, -79, -30, -27.5), CARD), ((-4, 5, -30, -22), CENTO + 2.63), ((66, 102, -34, 1), CENTO - .05), ((63.6, 67.4, -10.6, 1), 8.45), ((78.6, 82.4, -10.6, 1), 8.45), ((52, 102, 1, 16), 8.45), ((-106, -79, 44, 76), 13.5), ((-79, -60, 46.5, 73.5), 5.0), ((-60, -46.5, 48, 72), 1.2)]
STEP_X = (-138, -128, -117, -104, -100, -79, -66, -60, -46.5, -46, -37.7, -36, -4, 5, 52, 60.7, 63.6, 66, 67.4, 78, 78.6, 82.4, 90, 102); STEP_Z = (-71.3, -57.5, -42, -34, -30, -27.5, -22, -17.5, -10.6, -9, 1, 11, 16, 44, 46, 46.5, 48, 71, 72, 73.5, 76, 100, 135)


def design(x, z):
    for (a, b, c, d), y in reversed(FLATS):
        if a <= x <= b and c <= z <= d: return y
    if math.hypot(x, z) < 12.95: return DRAGONS
    if z < -57.5: return VIAL + (COURT - VIAL) * smooth(min(1, (-57.5 - z) / (14 if x < -37 else .01)))
    if z < -42: return VIAL
    if x < -79 and -42 < z < 11:                                                      # the Oval Fountain's square, Pegasus' terrace over it
        e = math.hypot((x + 100) / 15.4, (z + 12) / 18.4); up = 23.0
        if z < -30: return CARD + .9 * smooth((-117 - x) / 8)
        y = 16.5 + (up - 16.5) * smooth(min(1, (e - 1) * 5)) if x < -100 and e > 1 or x < -117 else 16.5
        return y if z < 4 else y + (min(23, AVENUE(x)) - y) * smooth((z - 4) / 7)
    if z < -30: return CARD
    if z < -22: return CENTO + 2.63 + (CARD - CENTO - 2.63) * (-22 - z) / 8
    if z < -17.5: return CENTO + 2.63
    if z < -9: return CENTO - .06
    return table(x, z)


class Hill(Land):
    def __init__(s, ways): s.J, s.ways = {}, ways
    def f(s, x, z):
        k = (round(x, 2), round(z, 2))
        if k not in s.J:
            if inside_pt((x, z), REGION): h = design(x, z)
            else:
                d, (a, b) = min((math.dist((x, z), q), q) for p, r in zip(REGION, REGION[1:] + REGION[:1]) for t in [max(0, min(1, ((x - p[0]) * (r[0] - p[0]) + (z - p[1]) * (r[1] - p[1])) / math.dist(p, r) ** 2))] for q in [(p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t)])
                cx, cz = -20, 10; l = math.dist((a, b), (cx, cz)); h = design(a + (cx - a) * .3 / l, b + (cz - b) * .3 / l) - .95 * d - min(1, d / 8) * (2.0 * noise(x, z, 17) + .8 * noise(x, z, 7, 3)); h = max(-.7, h)
            s.J[k] = h
        return s.J[k]
    def gravel(s, x, z):
        """how far (x, z) lies inside a path or a square (metres, below 0 outside)"""
        g = max([min(x - a, b - x, z - c, d - z) for a, b, c, d in SQUARES]); g = max(g, 13.4 - math.hypot(x, z), 12.3 - math.hypot(x, z - 102)); return max(g, max(w / 2 - gap(P, x, z, False)[0] for P, w in s.ways)) if inside_pt((x, z), REGION) else -5
    def lawn(s, x, z): return min(z - 16, 90 - x, x + 62) if inside_pt((x, z), REGION) else -5


SQUARES = [(-138, 78, -57.5, -42.5), (-124, 78, -41.9, -30), (-4, 5, -30, -22), (-66, 72, -22.3, -17), (-66, 72, -17, -8.5), (66, 102, -34, 1), (52, 90, 1, 16), (-118, -78, -27.5, 4), (-104, -79, 46, 75), (-79, -46.5, 46.5, 73.5), (-45, 68, -117, -71), (-38, 90, 11.3, 15.2), (87, 90, 46, 135), (-142, -124, -24, 4), (-31, 90, 49.5, 51.9), (-36, 67, 69.3, 71.2)]


# ---- a fountain in its own frame: +z the way it looks, 0 its square's ground
class Piece(Grounds):
    def __init__(s, K, nm, x, y, z, yaw=0.0, skip=()):
        s.K, s.nm, s.o, s.yaw, s.skip, s.D, s.doors, s.rules = K, nm, (x, y, z), yaw, skip, s, [], K.painted
    def w(s, u, v): k, n = math.cos(s.yaw), math.sin(s.yaw); return s.o[0] + u * k + v * n, s.o[2] - u * n + v * k
    def add(s, nm, part, about=None):
        if nm in s.skip: return
        d = dict(part.get("data") or {}); turn = lambda P: [r4(c) for i in range(0, len(P), 2) for c in (P[i] * math.cos(s.yaw) + P[i + 1] * math.sin(s.yaw), -P[i] * math.sin(s.yaw) + P[i + 1] * math.cos(s.yaw))]; own = 1
        if part.get("role") == "flow":
            if "pts" in d: d["pts"] = turn(d["pts"])
            if "run" in d: d["run"] = turn(d["run"])
            if d["kind"] in ("sheet", "oval") and abs(math.sin(s.yaw)) > .7: d["r"], d["h"] = d["h"], d["r"]
        if part.get("role") == "statue": d["face"] = r4(d.get("face", -Q) + s.yaw); own = 0; s.K.nstat = getattr(s.K, "nstat", 0) + 1
        A = [[r4(s.w(p[0], p[2])[0]), r4(p[1] + s.o[1]), r4(s.w(p[0], p[2])[1]), r4((p[3] if len(p) > 3 else 0) + s.yaw * own)] for p in part.get("at") or [[0, 0, 0, 0]]]
        n, i = nm, 2
        while n in s.K.D.parts: n, i = f"{nm} {i}", i + 1
        s.K.D.add(n, {**part, "at": A, **({"data": d} if d else {})}, about); return n
    def put(s, nm, part, look=None, about=None, **k):
        if (n := s.add(nm, part, about)) and look: s.rules.append({"parts": [n], **({"color": look} if isinstance(look, str) else {"pattern": look[0], "palette": look[1]}), **k})
    def water(s, nm, places, **data): s.add(f"{s.nm}'s {nm}", flow(places, **data))
    def jet(s, pts, h, n=5, r=None, spread=None, **kw): s.water("jets", pts, kind="spray", h=h, n=n, r=r or r4(.035 + .008 * h), spread=spread if spread is not None else r4(.06 * h + .05), **kw)
    def fall(s, pts, w, h, out=.45): s.water("falls", pts, kind="fall", w=w, h=h, out=out)
    def basin(s, P, y0, y1, rim=.4, look=OLD, about=None, low=.14, nm="basin"):
        """a tank with its water, its outline P in the frame"""
        from geom import area2
        P = P if area2(P) < 0 else P[::-1]; I = offset(P, -rim, True); M = Mesh(); M.rings([[(x, y, z) for x, z in L] for L, y in ((P, y0), (P, y1 - .16), (offset(P, .1, True), y1 - .12), (offset(P, .1, True), y1), (I, y1), (I, y0 + .1))]); s.put(f"{s.nm}'s {nm}", M.part(), look, about); m = [sum(p[i] for p in I) / len(I) for i in (0, 1)]
        s.water("water", [(m[0], y1 - low, m[1])], kind="basin", pts=[r4(c) for x, z in I for c in (x - m[0], z - m[1])]); return y1 - low
    def solid(s, nm, M, look=OLD, about=None, **kw): s.put(f"{s.nm}'s {nm}", M.part(**kw), look, about)
    def figure(s, nm, u, y, v, kind="woman", h=1.9, pose="contrapposto", yaw=0.0, about=None, stone="marble", **kw): s.add(nm, statue((u, y, v), kind=kind, style="greek", pose=pose, stone=stone, scale=r4(h / 1.8), seed=11 + 7 * len(s.K.D.parts) % 97, face=r4(yaw - Q), **kw), about)
    def beast(s, kind, pts, size, look=OLD, about=None):
        unit, prm = (1, {}) if kind != "serpent" else (1, {}); s.put(f"{s.nm}'s {kind}s", {"type": "component", "use": f"components/fountain-{kind}", "params": {"S": r4(size)}, "at": [at(*p) for p in pts]}, look, about)
    def niche(s, w, h, W, H, d=1.6, y=0.0, look=OLD, inner=MOSAIC, u=0.0, nm="niche", about=None, pediment=0.0, columns=0, t=.5, flat=False):
        """a wall W by H with an arched niche (w, h to its crown, d deep) in it; its face at v 0"""
        r = w / 2; M, N = Mesh(), Mesh(); M.box(u - (W + w) / 4, -d / 2, (W - w) / 2, d, y - .3, y + H).box(u + (W + w) / 4, -d / 2, (W - w) / 2, d, y - .3, y + H) if W - w > .2 else None; n = 12; A = [(r * math.cos(PI * i / n), y + h - r + r * math.sin(PI * i / n)) for i in range(n + 1)]
        M.rings([[(u + a, b, -d), (u + a, b, 0), (u + a, y + H, 0), (u + a, y + H, -d)] for a, b in A]); K = [PI * i / n for i in range(n + 1)]
        if flat: N.box(u, -d - t / 2 + .02, W, t, y - .3, y + H)
        else:
            shell = lambda k, e, v: [(u + (r * e) * k * math.cos(a), v, -d * .35 - (d * .62 * e) * k * math.sin(a)) for a in K]; lev = [(1, y - .2), (1, y + h - r)] + [(math.cos(Q * j / 5), y + h - r + r * math.sin(Q * j / 5)) for j in range(1, 6)]
            for (k0, v0), (k1, v1) in zip(lev, lev[1:]): a, b, c, e = shell(max(k0, .02), 1, v0), shell(max(k1, .02), 1, v1), shell(max(k1, .02) + .06, 1.12, v1 + .05), shell(max(k0, .02) + .06, 1.12, v0 + .05); N.rings([[a[i], b[i], c[i], e[i]] for i in range(n + 1)])
            M.box(u, -d - t / 2, W, t, y - .3, y + H)
        M.box(u, -d / 2, W + .5, d + .5, y + H - .02, y + H + .35)
        if pediment: M.plate([(-W / 2 - .2, 0), (W / 2 + .2, 0), (0, pediment)], -d, .12, u, y + H + .34)
        if columns:
            for c in range(columns): q = W / 2 - .45 - c * .9; [M.lathe([(.3, y), (.3, y + .25), (.22, y + .32), (.19, y + H - .5), (.3, y + H - .25), (.3, y + H)], 12, u + e * q, .3) for e in (-1, 1)]
            M.box(u, .2, W + .3, .9, y + H - .03, y + H + .36)
        s.put(f"{s.nm}'s {nm}", M.part(), look, about); s.put(f"{s.nm}'s {nm} shell", N.part(), inner)
    def shell(s, u, y, v, r, h=.5, look=OLD, nm="shell", lobes=11, teeth=0.0):
        """a scalloped bowl r wide on a stem, its rim at y"""
        L = lambda k, e, n=44: [(u + k * r * (1 + e * math.cos(lobes * 2 * PI * i / n)) * math.cos(2 * PI * i / n), v + k * r * (1 + e * math.cos(lobes * 2 * PI * i / n)) * math.sin(2 * PI * i / n), e) for i in range(n)]; up = lambda P, yy: [(a, yy + (teeth * (.5 + .5 * math.cos(lobes * 2 * PI * i / len(P))) if yy > y - .05 else 0), b) for i, (a, b, _) in enumerate(P)]
        M = Mesh(); M.rings([up(L(k, e), yy) for k, e, yy in ((.16, 0, y - h), (.5, .03, y - h * .75), (.86, .06, y - h * .3), (1, .07, y - .02), (1, .07, y), (.9, .07, y), (.6, .04, y - h * .42), (.05, 0, y - h * .5))]); s.solid(nm, M, look)
    def rocks(s, pts, look=ROCK, nm="rocks", seed=3):
        """boulders (u, y of the foot, v, size, height)"""
        from quinta import rocks
        s.solid(nm, rocks(Mesh(), pts, seed), look)
    def ferns(s, pts, k=1.0): s.put(f"{s.nm}'s ferns", Mesh().lathe([(.08 * k, -.2), (.5 * k, .1 * k), (.62 * k, .42 * k), (.25 * k, .75 * k), (.02, .85 * k)], 7).part(at=[at(*p[:3], i) for i, p in enumerate(pts)]), GREEN)


def stair(K, nm, P, w, y0, y1, role="old stone", rise=.165, about=None, deep=.8, cheek=0.0):
    """steps of any length along a line P, from y0 at its first point to y1 at its last; `cheek` the height of the low walls beside them"""
    from setting import band
    L = [0]; [L.append(L[-1] + math.dist(a, b)) for a, b in zip(P, P[1:])]; n = max(2, math.ceil(abs(y1 - y0) / rise)); M = Mesh(); pt = lambda d: next(((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b, u, v in zip(P, P[1:], L, L[1:]) if d <= v + 1e-6 for t in [max(0, (d - u) / (v - u))]), P[-1]); A, B = band([pt(L[-1] * i / n) for i in range(n + 1)], w / 2)
    lo = min(y0, y1)
    for i in range(n): y = y0 + (y1 - y0) * (i + (1 if y1 > y0 else 0)) / n; M.rings([[(a[0], v, a[1]), (b[0], v, b[1]), (d[0], v, d[1]), (c[0], v, c[1])] for v in (y - deep, y) for a, b, c, d in [(A[i], B[i], A[i + 1], B[i + 1])]])
    K.add(nm, M.part(walked=True), about, role)
    if cheek:
        W = Mesh(); A, B = (band([pt(L[-1] * i / n) for i in range(n + 1)], w / 2 + e) for e in (.02, .42))
        for (I, O) in ((A[0], B[0]), (A[1], B[1])): W.rings([[(p[0], y - deep, p[1]), (q[0], y - deep, q[1]), (q[0], y + cheek, q[1]), (p[0], y + cheek, p[1])] for i, (p, q) in enumerate(zip(I, O)) for y in [y0 + (y1 - y0) * i / n]])
        K.add(nm + " walls", W.part(), None, role)
    return pt, L[-1]


def arcade(M, n, w, h, y, pier=.7, t=.7, top=.6, ends=True):
    """n arches in a row along x, w from pier to pier, h to their crown, their wall t thick about z 0; its own frame, its middle at x 0"""
    L = n * w; r = (w - pier) / 2
    for i in range(n + 1): M.box(-L / 2 + i * w, 0, pier, t + .1, y - .1, y + h - r + .02).box(-L / 2 + i * w, 0, pier + .2, t + .26, y + h - r - .22, y + h - r)
    for i in range(n): c = -L / 2 + (i + .5) * w; A = [PI * k / 12 for k in range(13)]; M.rings([[(c + r * math.cos(a), y + h - r + r * math.sin(a), -t / 2), (c + r * math.cos(a), y + h - r + r * math.sin(a), t / 2), (c + (w / 2 if k < 3 else -w / 2 if k > 9 else w / 2 * (1 - (k - 3) / 3)), y + h + top, t / 2), (c + (w / 2 if k < 3 else -w / 2 if k > 9 else w / 2 * (1 - (k - 3) / 3)), y + h + top, -t / 2)] for k, a in enumerate(A)])
    return M


# ---- THE FOUNTAINS, from the villa down
def courtyard_venus(S):
    S.niche(3.0, 4.2, 5.6, 5.4, 1.5, look=TRAV, inner=ROCK, about="THE SLEEPING VENUS of the court (Raffaello Sangallo, 1568-69): the goddess asleep in a grotto between two Doric columns", columns=1, pediment=1.1)
    S.rocks([(u, 0, -.9, .6, h) for u, h in ((-.9, .8), (0, .9), (.9, .8))]); S.figure("sleeping Venus", 0, .98, -.75, pose="reclining", h=1.7); S.basin([(-1.5, .5), (1.5, .5), (1.2, 1.7), (-1.2, 1.7)], 0, .8, .22, MAR, "a marble trough between two lions' heads", low=.12); S.fall([(0, .96, .28, 0)], 1.1, .3, .25); S.solid("masks' stones", Mesh().box(-1.95, .28, .62, .6, -.1, 1.3).box(1.95, .28, .62, .6, -.1, 1.3), TRAV); S.beast("mask", [(s * 1.95, .95, .56, 0) for s in (-1, 1)], .5, MAR); S.jet([(s * 1.95, .9, .72, 0) for s in (-1, 1)], .03, 2, .018, out=.25, drop=.8)
    S.basin([(s, v) for s, v in ((-2.3, .6), (-1.6, .6), (-1.6, 1.2), (-2.3, 1.2))], 0, .22, .1, MAR, nm="left bowl"); S.basin([(s, v) for s, v in ((1.6, .6), (2.3, .6), (2.3, 1.2), (1.6, 1.2))], 0, .22, .1, MAR, nm="right bowl")


def tripod(S):
    S.round_pool("Tripod pool", 0, 0, 2.1, h=.45, rim=.3, look=TRAV, about="THE TRIPOD on the Vialone, in the villa's axis: a basin on three legs (the ancient one is in the Louvre, this its copy of 1930)")
    M = Mesh().lathe([(.55, .02), (.5, .5), (.3, .6), (.2, .9), (.14, 1.5), (.24, 1.62)], 16); [M.rings([[(r * math.sin(a) + d * math.cos(a) * .09, y, r * math.cos(a) - d * math.sin(a) * .09) if e else ((r - .16) * math.sin(a) + d * math.cos(a) * .09, y, (r - .16) * math.cos(a) - d * math.sin(a) * .09) for d, e in ((-1, 1), (1, 1), (1, 0), (-1, 0))] for r, y in ((.78, .1), (.72, .35), (.56, .9), (.68, 1.4), (.78, 1.62))]) for a in (0, 2 * PI / 3, 4 * PI / 3)]
    S.solid("legs", M, MAR); S.solid("bowl", Mesh().lathe([(.2, 1.55), (.7, 1.62), (1.0, 1.86), (1.02, 1.94), (.92, 1.94), (.5, 1.72), (.02, 1.7)], 28), MAR); S.water("bowl water", [(0, 1.88, 0)], kind="pool", r=.92); S.water("veil", [(0, 1.92, 0)], kind="rim", r=1.04, h=1.55); S.jet([(0, 1.88, 0)], 1.3, 4)


def europa(S):
    S.niche(3.6, 7.2, 10.4, 9.0, 2.4, look=TRAV, about="THE FOUNTAIN OF EUROPA closes the Vialone: a triumphal arch in two orders; Europa and her bull went to the Villa Albani, the niche has stood empty since", columns=2, pediment=2.0)
    S.solid("upper order", Mesh().box(-3.6, .35, 3.4, .5, 4.3, 4.75).box(3.6, .35, 3.4, .5, 4.3, 4.75), TRAV); S.basin([(-2.6, .9), (2.6, .9), (2.6, 3.4), (1.6, 4.1), (-1.6, 4.1), (-2.6, 3.4)], 0, .7, .4, TRAV); S.solid("spout's stone", Mesh().box(0, -.7, 1.6, 1.3, -.1, 1.5), TRAV); S.fall([(0, 1.48, .0, 0)], .9, .9, 1.9); S.jet([(s * 1.5, .58, 2.5) for s in (-1, 1)], 1.4, 4)


def loggia_niche(S, W, H, w, h, about, who, pose="offering", **kw):
    """a fountain of the Cardinal's Walk, in the wall under the Vialone"""
    S.niche(w, h, W, H, kw.pop("d", 1.6), look=TRAV, about=about, **kw); S.solid("statue's stone", Mesh().box(0, -.75, 1.1, 1.0, -.1, 1.0).box(0, -.75, 1.3, 1.2, .9, 1.06), TRAV); S.figure(who[0], 0, 1.06, -.75, kind=who[1], h=2.0, pose=pose, about=who[0].upper())


def pandora(S):
    loggia_niche(S, 8.6, 6.4, 3.0, 4.6, "THE FOUNTAIN OF PANDORA, in the axis over the Bicchierone: the water ran from her vase", ("Pandora", "woman"), columns=1); [S.figure(f"Minerva {i + 1}", s * 2.9, .95, .55, h=1.7, pose="standard bearer") for i, s in enumerate((-1, 1))]; S.solid("Minervas' stones", Mesh().box(-2.9, .6, .8, .7, -.1, .95).box(2.9, .6, .8, .7, -.1, .95), TRAV)
    S.basin([(-1.8, .8), (1.8, .8), (1.3, 2.4), (-1.3, 2.4)], 0, .6, .25, TRAV); S.solid("lip", Mesh().box(0, .2, .9, 1.5, .55, .95), TRAV); S.fall([(0, .96, .95, 0)], .7, .5, .35)


def pomona(S):
    loggia_niche(S, 6.0, 5.9, 2.5, 4.2, "THE GROTTO OF POMONA on the Cardinal's Walk, its rustic mosaic and shells", ("Pomona", "woman"), pediment=.9); S.basin([(-1.5, .6), (1.5, .6), (1.5, 1.9), (-1.5, 1.9)], 0, .55, .25, TRAV); S.beast("mask", [(0, .78, -.24, 0)], .5); S.jet([(0, .72, -.02, 0)], .05, 3, .025, out=1.0, drop=.3)


def hercules(S):
    loggia_niche(S, 7.0, 6.5, 2.8, 4.6, "THE GROTTO OF HERCULES under the Cardinal's Loggetta, which looks out over the whole garden", ("Hercules at rest", "man"), "contrapposto", d=3.0); S.solid("balcony", Mesh().box(0, -1.3, 7.8, 4.0, 6.8, 7.02), TRAV, "THE LOGGETTA"); S.K.balustrade([S.w(-3.7, -3.0), S.w(-3.7, .55), S.w(3.7, .55), S.w(3.7, -3.0)], S.o[1] + 7.0, closed=False, inset=0)
    S.basin([(-1.7, .6), (1.7, .6), (1.7, 2.1), (-1.7, 2.1)], 0, .6, .25, TRAV); S.rocks([(s * .9, 0, -.5, .5, .8) for s in (-1, 1)]); S.jet([(s * .8, .48, 1.3) for s in (-1, 1)], 1.1, 3)


def aesculapius(S):
    S.niche(5.2, 5.6, 9.0, 6.8, 3.2, look=OLD, inner=ROCK, about="THE GROTTO OF AESCULAPIUS AND HYGIEIA at the Cardinal's Walk's far end, of rough stone, shell and sponge; their statues are in the Louvre and the Vatican, copies stand here", columns=1)
    S.rocks([(u, 0, v, .75, h) for u, v, h in ((-1.9, -1.0, 1.6), (-1.0, -1.6, 2.1), (0, -1.8, 2.5), (1.0, -1.6, 2.1), (1.9, -1.0, 1.6))]); S.solid("figures' stones", Mesh().box(-1.25, .0, .8, .8, -.1, 1.0).box(1.25, .0, .8, .8, -.1, 1.0), TRAV); S.figure("Aesculapius", -1.25, 1.0, 0, "man", 2.0, "orator", about="AESCULAPIUS, the healer"); S.figure("Hygieia", 1.25, 1.0, 0, "woman", 1.9, "offering", about="and HYGIEIA, his daughter")
    S.basin([(-2.3, .7), (2.3, .7), (1.9, 2.9), (-1.9, 2.9)], 0, .6, .3, OLD); S.solid("brook's lip", Mesh().box(0, -.5, 1.2, 3.0, 1.4, 2.0).box(0, .45, 1.0, 1.1, .2, 1.95), ROCK); S.fall([(0, 2.02, 1.0, 0)], .9, 1.5, .4); S.ferns([(s * 2.1, .1, -.1, 0) for s in (-1, 1)] + [(s * .9, 1.9, -1.1, 0) for s in (-1, 1)], .8)


def venus_grotto(S):
    S.niche(3.4, 4.4, 6.4, 5.5, 2.4, look=OLD, inner=ROCK, about="THE GROTTO OF VENUS beside the Oval Fountain", pediment=0); S.solid("Venus' stone", Mesh().box(0, -1.0, 1.1, 1.1, -.1, 1.1), TRAV); S.figure("Venus", 0, 1.1, -1.0, h=1.9, pose="hand on hip", about="VENUS"); S.basin([(-1.7, .4), (1.7, .4), (1.7, 2.3), (-1.7, 2.3)], 0, .55, .3, OLD); S.jet([(s * .9, .44, 1.3) for s in (-1, 1)], 1.2, 4); S.fall([(0, 1.02, -.42, 0)], .8, .5, .5); S.solid("Venus' pool lip", Mesh().box(0, -.1, .9, 1.1, -.1, .5), OLD)


def bicchierone(S):
    """Bernini's great beaker, 1660-61"""
    n = 54; lob = lambda r, e, y: [(r * (1 + e * abs(math.sin(4.5 * a))) * math.sin(a), y, r * .94 * (1 + e * abs(math.sin(4.5 * a))) * math.cos(a)) for a in [2 * PI * i / n for i in range(n)]]
    M = Mesh(); M.rings([lob(r, e, y) for r, e, y in ((1.3, 0, -.05), (2.3, .06, .2), (3.0, .1, .5), (3.2, .12, .66), (3.08, .12, .68), (2.2, .07, .42), (.6, 0, .3))]); S.solid("shell", M, TRAV, "THE BICCHIERONE, the great beaker (Gian Lorenzo Bernini, 1660-61): a toothed cup in a second one on a wide shell, under the eyes of Pandora"); S.water("shell water", [(0, .6, 0)], kind="basin", pts=[r4(c) for x, _, z in lob(2.86, .1, 0)[::2] for c in (x, z)])
    for nm, P in (("outer cup", ((.5, .3), (.62, .5), (.5, .8), (.62, 1.05), (1.15, 1.7), (1.42, 2.25))), ("inner cup", ((.5, 1.9), (.7, 2.2), (.95, 2.65), (1.12, 2.95)))):
        k = 48; R = [[(r * math.sin(2 * PI * i / k), y + (.26 * abs(((i % 4) - 2) / 2) if j >= len(P) - 1 else 0), r * math.cos(2 * PI * i / k)) for i in range(k)] for j, (r, y) in enumerate(P)]; r, y = P[-1]; R += [[(a * .93, b, c * .93) for a, b, c in R[-1]], [(.8 * r * math.sin(2 * PI * i / k), y - .25, .8 * r * math.cos(2 * PI * i / k)) for i in range(k)], [(.05 * math.sin(2 * PI * i / k), y - .3, .05 * math.cos(2 * PI * i / k)) for i in range(k)]]; M = Mesh(); M.rings(R); S.solid(nm, M, TRAV)
    S.water("cup water", [(0, 2.9, 0)], kind="pool", r=.98); S.water("cup veil", [(0, 2.94, 0)], kind="rim", r=1.16, h=.72); S.water("great veil", [(0, 2.22, 0)], kind="rim", r=1.47, h=1.6); S.jet([(0, 2.92, 0)], 2.6, 7)


def pegasus(S):
    S.round_pool("Pegasus' pool", 0, 0, 4.0, h=.5, rim=.5, look=OLD, about="THE FOUNTAIN OF PEGASUS above the Oval: where his hoof struck the rock the Muses' spring broke out"); S.rocks([(0, .1, 0, 1.5, 2.4), (-1.3, .05, .4, .9, 1.4), (1.2, .05, -.3, 1.0, 1.6), (.5, .05, 1.2, .8, 1.0), (-.6, .05, -1.2, .8, 1.3)]); S.add("Pegasus", {"type": "component", "use": "components/equestrian", "params": {"S": .85}, "build": HORSE, "at": [[0, 2.36, 0, Q]]}, "PEGASUS, winged"); S.K.painted.append({"parts": ["Pegasus"], "pattern": OLD[0], "palette": OLD[1]})
    W = Mesh(); [W.rings([[(x0 + u * w, y0 + v, s * z0 + s * d) for u, v, d in ((-1, 0, -.025), (1, 0, -.025), (1, .03, .025), (-1, .03, .025))] for x0, y0, z0, w in ((.3 - .13 * k, 3.64, .2, .13), (.22 - .2 * k, 4.2 + .05 * k, .5, .13), (.12 - .3 * k, 5.0 - .13 * k, .8 + .1 * (3 - abs(k - 3)), .03))]) for s in (-1, 1) for k in range(7)]; W = Mesh_turn(W, Q); S.solid("wings", W, OLD)
    S.fall([(.3, 1.0, 1.95, 0), (-1.8, .95, 1.1, -.9)], .6, .55, .3); S.jet([(2.9 * math.sin(a), .4, 2.9 * math.cos(a), a + PI) for *_, a in ring(1, 6, .5)], 1.0, 2, .025, out=1.0)


def Mesh_turn(M, a): k, s = math.cos(a), math.sin(a); M.V = [(x * k + z * s, y, -x * s + z * k) for x, y, z in M.V]; return M


def dragons(S):
    S.round_pool("Dragons' pool", 0, 0, 6.9, h=.6, rim=.6, look=TRAV, about="THE FOUNTAIN OF THE DRAGONS, the garden's heart (1572): made, they say, in one night for Gregory XIII, whose arms bear a dragon"); S.rocks([(0, .05, 0, 1.9, 1.1), (1.5, .05, .8, .8, .7), (-1.4, .05, .9, .9, .8), (.3, .05, -1.6, .9, .8)])
    S.beast("dragon", [(2.1 * math.sin(a), .55, 2.1 * math.cos(a), a) for *_, a in ring(1, 4, .5)], 1.9, OLD, "four winged dragons back to back"); S.jet([(3.55 * math.sin(a), 2.05, 3.55 * math.cos(a), a) for *_, a in ring(1, 4, .5)], .35, 4, .05, out=2.2, drop=1.55); S.jet([(0, 1.1, 0)], 8.5, 12, .12, .7); S.jet([(.5 * s, 1.0, .5 * t) for s in (-1, 1) for t in (-1, 1)], 4.2, 5, .05, .3); S.jet([(6.0 * math.sin(a), .52, 6.0 * math.cos(a), a + PI) for *_, a in ring(1, 16)], .9, 2, .022, out=1.3)


def dragons_niche(S):
    S.niche(3.6, 4.9, 12.6, 5.4, 1.8, look=OLD, inner=ROCK, about="the grotto under the Hundred Fountains' walk between the two round ramps"); S.solid("giant's stone", Mesh().box(0, -.9, 1.7, 1.3, -.1, 1.0), TRAV); S.figure("Hercules with his club", 0, 1.0, -.9, "man", 2.7, "contrapposto", about="HERCULES, keeper of the garden, as the Hesperides' dragon was"); S.jet([(s * 1.3, .1, -.5) for s in (-1, 1)], .8, 3)


def owl(S):
    S.niche(3.3, 5.2, 7.0, 6.4, 1.8, look=TRAV, inner=ROCK, about="THE FOUNTAIN OF THE OWL (Giovanni del Duca, 1565-69): bronze birds sang by water and air until an owl came and they fell silent", pediment=1.5); C = Mesh(); [C.lathe([(.34, 0), (.34, .3), (.25, .4), (.22, 5.6), (.34, 5.95), (.34, 6.1)], 14, s * 2.6, .45) for s in (-1, 1)]; S.solid("mosaic columns", C, ("mosaic/tessellatum plain", ["#8a9464", "#a7a470", "#c9a445", "#66784f"])); S.solid("columns' beam", Mesh().box(0, .4, 6.6, .9, 6.08, 6.5), TRAV)
    S.rocks([(u, 0, v, .7, h) for u, v, h in ((-.9, -.9, 1.3), (0, -1.1, 2.0), (.9, -.9, 1.4))]); S.figure("youth with the wineskin 1", -.55, 2.0, -.95, "man", 1.3, "calling"); S.figure("youth with the wineskin 2", .55, 1.9, -.95, "man", 1.3, "offering"); S.solid("youths' rock", Mesh().box(0, -1.0, 1.9, .8, .8, 1.98), ROCK); S.basin([(-2.2, .95), (2.2, .95), (2.0, 3.0), (-2.0, 3.0)], 0, .65, .3, TRAV); S.fall([(0, 1.5, -.3, 0)], .8, .9, .9); S.solid("fall's step", Mesh().box(0, .2, 1.3, 1.5, -.1, .6), OLD)
    S.solid("laurels' stones", Mesh().box(-.9, .1, .5, .5, -.1, 1.34).box(.9, .1, .5, .5, -.1, 1.34), TRAV); tree = Mesh(); [bar((s * .9, 1.3, .1), (s * (.9 + .5 * math.sin(k * 2.1)), 2.5 + .35 * k, .25 + .2 * math.cos(k * 2.1)), .04, tree) for s in (-1, 1) for k in range(4)]; [tree.lathe([(.02, 2.2 + .35 * k), (.2, 2.34 + .35 * k), (.16, 2.44 + .35 * k), (.02, 2.49 + .35 * k)], 6, s * (.9 + .5 * math.sin(k * 2.1)), .25 + .2 * math.cos(k * 2.1)) for s in (-1, 1) for k in range(4)]; S.solid("bronze laurels", tree, ("materials/hammered", ["#5d6a4c", "#4d5a40", "#6f7a58", "#3e4934"])); bird = lambda k: Mesh().rings([[(a * k * r * math.cos(t), (y + b * r * math.sin(t)) * k, z * k) for t in [2 * PI * i / 7 for i in range(7)]] for z, y, r, a, b in ((-.16, .1, .015, 1, 1), (-.06, .07, .05, 1, 1), (.04, .09, .06, 1, 1), (.1, .15, .045, 1, 1), (.15, .16, .03, 1, 1), (.19, .155, .006, 1, 1))])
    S.put("bronze birds", bird(1.3).part(at=[at(s * (.9 + .5 * math.sin(k * 2.1)), 2.5 + .35 * k, .25 + .2 * math.cos(k * 2.1), s * k) for s in (-1, 1) for k in range(4)]), ("materials/hammered", "bronze"), "twenty of them once"); S.put("the owl", Mesh().lathe([(.05, 0), (.13, .03), (.17, .2), (.14, .34), (.16, .42), (.13, .54), (.02, .58)], 9).box(-.06, .12, .05, .07, .4, .47).box(.06, .12, .05, .07, .4, .47).part(at=[at(1.03, 1.33, .2)]), ("materials/hammered", "bronze"), "THE OWL")


def proserpina(S):
    from quinta import rope
    S.niche(3.2, 4.9, 11.0, 6.4, 1.7, look=TRAV, inner=ROCK, about="THE FOUNTAIN OF PROSERPINA (1565-70): Pluto carries her off on a shell, between four vine-wound columns", pediment=0); R = Mesh(); [rope(R, s * u, .5, .27, .9, 5.9) for s in (-1, 1) for u in (2.2, 4.9)]; S.solid("twisted columns", R, TRAV); S.solid("columns' stones", Mesh().box(-2.2, .5, .9, .9, -.1, .92).box(2.2, .5, .9, .9, -.1, .92).box(-4.9, .5, .9, .9, -.1, .92).box(4.9, .5, .9, .9, -.1, .92).box(0, .42, 11.2, 1.0, 5.88, 6.42), TRAV)
    S.solid("side niches", Mesh().plate([(-.65, 0), (.65, 0), *[(.65 * math.cos(PI * i / 8), 1.5 + .65 * math.sin(PI * i / 8)) for i in range(9)]], -.1, .05, -3.55, 1.4).plate([(-.65, 0), (.65, 0), *[(.65 * math.cos(PI * i / 8), 1.5 + .65 * math.sin(PI * i / 8)) for i in range(9)]], -.1, .05, 3.55, 1.4), ("stone/rock face", ["#77744f", "#6b6a50", "#8a8468", "#5d6044"])); S.solid("side niches' frames", Mesh().plate([(x * 1.25, y * 1.1 - .12) for x, y in [(-.65, 0), (.65, 0), *[(.65 * math.cos(PI * i / 8), 1.5 + .65 * math.sin(PI * i / 8)) for i in range(9)]]], -.1, .03, -3.55, 1.4).plate([(x * 1.25, y * 1.1 - .12) for x, y in [(-.65, 0), (.65, 0), *[(.65 * math.cos(PI * i / 8), 1.5 + .65 * math.sin(PI * i / 8)) for i in range(9)]]], -.1, .03, 3.55, 1.4), OLD); S.solid("shell's stone", Mesh().lathe([(.8, -.1), (.6, .5), (.5, .9)], 12, 0, -.2), OLD); S.shell(0, 1.35, -.2, 1.35, .55); S.figure("Pluto", -.25, 1.2, -.35, "man", 1.9, "orator", about="PLUTO"); S.figure("Proserpina herself", .45, 1.2, -.1, "woman", 1.7, "calling", about="and PROSERPINA")
    S.water("shell water", [(0, 1.3, -.2)], kind="pool", r=1.1); S.water("shell veil", [(0, 1.33, -.2)], kind="rim", r=1.42, h=.85, arc=[-75, 75]); S.basin([(-1.7, .35), (1.7, .35), (1.5, 2.8), (-1.5, 2.8)], -.05, .6, .3, TRAV)
    S.beast("dolphin", [(s * 3.55, .55, .45, 0) for s in (-1, 1)], .9); S.solid("dolphins' stones", Mesh().box(-3.55, .45, .9, .8, -.1, .57).box(3.55, .45, .9, .8, -.1, .57), TRAV); S.jet([(s * 3.55, .62, .96, 0) for s in (-1, 1)], .1, 3, .025, out=.7, drop=.3); S.basin([(-4.3, 1.1), (-2.8, 1.1), (-2.8, 2.2), (-4.3, 2.2)], 0, .42, .16, TRAV, nm="left trough"); S.basin([(2.8, 1.1), (4.3, 1.1), (4.3, 2.2), (2.8, 2.2)], 0, .42, .16, TRAV, nm="right trough")


def organ(S):
    W = 15.0; S.niche(4.6, 8.6, W, 9.6, 4.2, look=TRAV, inner=MOSAIC, about="THE FOUNTAIN OF THE ORGAN (Luc Leclerc and Claude Venard, 1566-71): a house for an organ that water plays by itself, the wonder of its time; it plays again since 2003", pediment=0)
    S.solid("upper house", Mesh().box(0, -2.3, 8.0, 3.8, 9.9, 13.0).box(0, -2.3, 8.6, 4.4, 12.98, 13.4).plate([(-4.3, 0), (4.3, 0), (0, 1.9)], -4.3, -.1, 0, 13.38), TRAV); S.put("organ's great volutes", Mesh().plate([(0, 0), (3.0, 0), (2.8, .7), (1.5, 1.1), (.7, 2.0), (.3, 3.0), (0, 3.0)], -.5, .1).part(at=[at(4.0, 9.93, -.5), at(-4.0, 9.93, -.9, PI)]), TRAV); S.solid("arms of the Este", Mesh().plate([(-.8, .4), (0, 0), (.8, .4), (.9, 1.8), (-.9, 1.8)], -.5, -.1, 0, 10.6).box(0, -.3, 2.6, .4, 12.4, 12.7), MAR)
    T = Mesh(); [T.box(s * u, .25, 1.0, 1.0, -.1, 3.1).box(s * u, .25, 1.2, 1.2, 3.0, 3.25).box(s * u, .3, 1.3, 1.2, 8.3, 9.62).rings([[(s * u + r * math.cos(a), y, .35 + r * .8 * math.sin(a)) for a in [2 * PI * i / 10 for i in range(10)]] for r, y in ((.24, 3.2), (.3, 4.4), (.42, 5.4), (.5, 6.2), (.44, 6.6), (.2, 6.8), (.27, 7.1), (.2, 7.5), (.5, 7.8), (.6, 8.35))]) for s in (-1, 1) for u in (3.3, 6.7)]; S.solid("telamons", T, TRAV, "four telamons, half men, half pillars, bear the cornice")
    S.solid("side niches", Mesh().plate([(x * 1.4, y * 1.75) for x, y in [(-.65, 0), (.65, 0), *[(.65 * math.cos(PI * i / 8), 1.5 + .65 * math.sin(PI * i / 8)) for i in range(9)]]], -.1, .06, -5.0, 1.3).plate([(x * 1.4, y * 1.75) for x, y in [(-.65, 0), (.65, 0), *[(.65 * math.cos(PI * i / 8), 1.5 + .65 * math.sin(PI * i / 8)) for i in range(9)]]], -.1, .06, 5.0, 1.3), MOSAIC); S.solid("gods' stones", Mesh().box(-5.0, .45, 1.1, .8, -.1, 1.4).box(5.0, .45, 1.1, .8, -.1, 1.4), TRAV); S.figure("Apollo", -5.0, 1.4, .5, "man", 2.2, "contrapposto", about="APOLLO with his lyre"); S.figure("Orpheus", 5.0, 1.4, .5, "man", 2.2, "orator", about="ORPHEUS, who charmed the beasts")
    K = Mesh(); [K.lathe([(.14, .5), (.1, .65), (.09, 3.0), (.15, 3.2)], 8, 1.35 * math.sin(a), -1.3 + 1.35 * math.cos(a)) for *_, a in ring(1, 8, .5)]; K.lathe([(1.75, -.1), (1.75, .5)], 8, 0, -1.3).lathe([(1.7, 3.18), (1.75, 3.45), (1.3, 3.6), (1.15, 4.2), (.6, 4.8), (.1, 5.0), (.08, 5.5), (.02, 5.7)], 8, 0, -1.3); S.solid("organ kiosk", K, MAR, "the kiosk that shields the pipes"); P = Mesh(); [P.lathe([(.07, .5), (.07, .8 + h), (.05, .8 + h)], 8, u, -1.35) for u, h in [(-.72 + .18 * i, 1.0 + 1.0 * (1 - abs(i - 4) / 4)) for i in range(9)]]; S.solid("organ pipes", P, ("roofs/sheet metal", "lead"))
    O = [(3.2 * math.sin(a), 3.9 + 1.9 * math.cos(a)) for *_, a in ring(1, 36)]; S.basin(O, 0, .75, .35, TRAV, "its oval basin"); S.jet([(u, .6, 3.9) for u in (-1.6, 0, 1.6)], 2.2, 5)


def neptune(S):
    """the great falls under the Organ and the jets and pools before them"""
    H = 8.4; W = Mesh(); B = [(-13.2, 2.6), (-7.0, 2.6), (7.0, 2.6), (13.2, 2.6)]; half = 2.4; holes = [(-8.2, 2.7, 4.4), (0, 3.4, 3.4), (8.2, 2.7, 4.4)]; u = -14.4
    for c, w, h in holes: W.box((u + c - w / 2) / 2, -.9, c - w / 2 - u, 1.8, -.3, H).box(c, -.9, w, 1.8, h, H); u = c + w / 2
    W.box((u + 14.4) / 2, -.9, 14.4 - u, 1.8, -.3, H).box(0, -1.15, 29.4, 2.7, H - .02, H + .2); S.solid("wall", W, OLD, "THE FOUNTAIN OF NEPTUNE (Attilio Rossi, 1927): three grottoes of the Sibyls behind the great fall that Bernini first led down here"); S.solid("grottoes", Mesh().box(-8.2, -2.0, 2.9, .5, -.2, 4.5).box(0, -2.0, 3.6, .5, -.2, 3.5).box(8.2, -2.0, 2.9, .5, -.2, 4.5), ROCK)
    S.figure("Neptune", 0, .9, -1.1, "man", 2.6, "enthroned", about="NEPTUNE, a giant's torso in the midst of the spray"); S.solid("Neptune's stone", Mesh().box(0, -1.15, 1.8, 1.2, -.2, .9), ROCK); R = random.Random(5)
    ledge = Mesh().box(-3.3, .9, 3.0, 2.0, -.2, 5.2).box(3.3, .9, 3.0, 2.0, -.2, 5.2).box(0, .8, 3.8, 1.9, 3.5, 5.2).box(-4.6, 2.0, 3.4, 1.8, -.2, 2.6).box(4.6, 2.0, 3.4, 1.8, -.2, 2.6); S.solid("cascade", ledge, ROCK, "the rocks it breaks over"); S.rocks([(s * R.uniform(1.9, 7.0), -.3, R.uniform(1.0, 2.9), R.uniform(.6, 1.2), R.uniform(.8, 3.2)) for s in (-1, 1) for _ in range(9)])
    S.solid("brook", Mesh().box(0, -3.6, 4.2, 7.3, H - .2, H + .24), ("stone/rock face", "fieldstone")); S.fall([(0, H + .26, .2, 0)], 3.8, 3.15, .9); S.fall([(0, 5.24, 1.78, 0)], 6.4, 4.5, .9); S.fall([(s * 4.6, 5.22, 1.95, 0) for s in (-1, 1)], 1.8, 2.5, .5); S.fall([(s * 4.7, 2.62, 2.95, 0) for s in (-1, 1)], 2.8, 1.9, .5); S.fall([(s * 8.2, H + .2, .22, 0) for s in (-1, 1)], 1.6, H - .4, 1.0)
    S.basin([(-11.5, .1), (11.5, .1), (11.5, 8.2), (-11.5, 8.2)], -.1, .9, .5, OLD, "three pools, each lower than the last", nm="upper pool"); S.basin([(-8.6, 9.2), (8.6, 9.2), (8.6, 17.6), (-8.6, 17.6)], -.1, .7, .5, OLD, nm="middle pool"); S.basin([(-8.6, 19.9), (8.6, 19.9), (8.6, 31.0), (-8.6, 31.0)], -4.0, -3.2, .5, OLD, nm="lower pool"); S.solid("spillway", Mesh().box(0, 18.6, 7.0, 2.4, .2, .64), OLD); S.fall([(0, .66, 19.82, 0)], 6.6, 4.0, .6); S.fall([(0, .92, 8.32, 0)], 9.0, .35, .15)
    S.jet([(s * u, .8, 6.3) for s in (-1, 1) for u in (2.6, 5.2, 8.0)], 7.5, 9, .1, .5); S.jet([(s * u, .6, 13.4) for s in (-1, 1) for u in (1.8, 4.4, 7.0)], 4.6, 7, .07, .35); S.jet([(s * 5.5, -3.3, 25.5) for s in (-1, 1)], 3.0, 5)


def ponds(S):
    """THE THREE FISHPONDS, set out from the middle one's middle"""
    for i, (x, w) in enumerate(((-34.6, 29), (0, 29), (34.6, 30))):
        S.pool(f"fishpond {i + 1}", x, 0, w, 14.6, h=.62, rim=.55, look=TRAV, about="THE FISHPONDS (Peschiere), which gave the cardinal's table carp, trout and swan: a great level mirror across the garden" if not i else None)
        for s in (-1, 1): S.water("rows", [(x, .52, s * 6.7, 0 if s < 0 else PI)], kind="row", count=8, gap=r4(w / 8.2), h=1.9, out=1.6, wide=.05)
        S.vases(f"pond vases {i + 1}", [(x + (k - 2) * w / 4.2, s * 8.55) for k in range(5) for s in (-1, 1)], look=TRAV); S.jet([(x + (k - 2) * w / 4.2, 2.1, s * 8.3, 0 if s < 0 else PI) for k in range(5) for s in (-1, 1)], .5, 3, .03, out=1.6, drop=1.6)


def rotunda(S):
    S.put("rotunda benches", Mesh().box(0, 0, 2.2, .5, .32, .46).box(-.8, 0, .25, .45, -.1, .34).box(.8, 0, .25, .45, -.1, .34).part(at=[at(9.6 * math.sin(a), 0, 9.6 * math.cos(a), a) for *_, a in ring(1, 4, .25)]), TRAV, "THE ROTUNDA OF THE CYPRESSES, which Liszt set to music; some of the old trees outlived four centuries")
    for i, (x, z, _) in enumerate(ring(5.6, 4, .5)):
        S.round_pool(f"rotunda pool {i + 1}", x, z, 1.9, h=.34, rim=.3, look=OLD, about="four low fountains, each three bowls of travertine one over another" if not i else None); S.solid("bowls", Mesh().lathe([(.3, .02), (.22, .5), (.85, .72), (.9, .8), (.8, .8), (.2, .66), (.16, 1.0), (.5, 1.16), (.54, 1.22), (.46, 1.22), (.02, 1.12)], 20, x, z), OLD); S.water("veils", [(x, .79, z)], kind="rim", r=.92, h=.55); S.water("small veils", [(x, 1.21, z)], kind="rim", r=.56, h=.46); S.jet([(x, 1.14, z)], 1.1, 4)


def meta(S):
    S.round_pool(f"{S.nm}'s pool", 0, 0, 3.4, h=.45, rim=.4, look=OLD); M = Mesh(); R = random.Random(3); J = [[R.uniform(.9, 1.1) for _ in range(22)] for _ in range(14)]; P = [(1.5, .05), (1.75, .5), (1.72, 1.0), (1.4, 1.45), (1.02, 1.6), (1.2, 1.95), (1.15, 2.4), (.9, 2.75), (.62, 2.9), (.74, 3.2), (.68, 3.6), (.45, 3.9), (.12, 4.0), (.03, 4.02)]
    M.rings([[(r * j * math.sin(2 * PI * i / 22), y + .05 * (j - 1), r * j * math.cos(2 * PI * i / 22)) for i, j in enumerate(J[k])] for k, (r, y) in enumerate(P)]); S.solid("cone", M, MOSS, "ONE OF THE TWO METAE, like the turning-posts of a Roman racecourse: three round masses of tufa under moss, one jet on top"); S.jet([(0, 4.0, 0)], 1.8, 5); [S.fall([(q * math.sin(a), y, q * math.cos(a), a) for *_, a in ring(1, n, k)], .22, h, .25) for y, q, h, n, k in ((1.0, 1.8, .7, 9, 0), (2.35, 1.22, 1.0, 7, .5), (3.55, .74, .75, 5, 0))]


def nature(S):
    S.niche(3.0, 5.0, 5.6, 6.2, 1.6, look=OLD, inner=ROCK, about="THE FOUNTAIN OF MOTHER NATURE, Diana of Ephesus (Gillis van den Vliete, 1568): she stood at the Organ until 1611", pediment=1.3); S.rocks([(s * .95, 0, -.4, .6, 1.0) for s in (-1, 1)]); S.solid("goddess's stone", Mesh().box(0, -.6, 1.3, 1.1, -.1, .9), OLD)
    B = Mesh().rings([[(r * math.sin(a), y, -.6 + r * .85 * math.cos(a)) for a in [2 * PI * i / 14 for i in range(14)]] for r, y in ((.44, .88), (.3, 1.3), (.36, 2.1), (.52, 2.5), (.5, 2.9), (.16, 3.05), (.17, 3.12), (.2, 3.35), (.26, 3.45), (.28, 3.7), (.22, 3.85), (.02, 3.9))]); [B.lathe([(.02, 2.2 + .2 * j), (.075, 2.25 + .2 * j), (.07, 2.36 + .2 * j), (.02, 2.38 + .2 * j)], 7, .13 * k, -.6 + .44 - .02 * abs(k)) for j in range(3) for k in range(-2, 3)]; [bar((s * .5, 2.75, -.5), (s * .75, 2.2, -.1), .08, B) for s in (-1, 1)]; S.solid("Diana of Ephesus", B, TRAV, "the many-breasted goddess, water from every breast")
    S.jet([(.13 * k, 2.3 + .2 * j, -.08, .25 * k) for j in range(3) for k in range(-2, 3)], .05, 1, .012, out=.75, drop=[r4(1.84 + .2 * j) for j in range(3) for k in range(-2, 3)], spread=.02); S.basin([(-1.6, .1), (1.6, .1), (1.4, 2.0), (-1.4, 2.0)], 0, .6, .25, OLD)


def ariadne(S):
    S.niche(2.6, 4.2, 7.0, 5.8, 1.5, look=TRAV, inner=MOSAIC, about="THE FOUNTAIN OF ARIADNE on the terrace over the plain of Rome; her statue is lost", columns=1, pediment=1.5); S.basin([(-1.5, .6), (1.5, .6), (1.2, 2.1), (-1.2, 2.1)], 0, .65, .25, TRAV); S.solid("spout's stone", Mesh().box(0, -.55, 1.0, 1.0, -.1, 1.3), TRAV); S.fall([(0, 1.3, -.02, 0)], .55, .75, 1.2)


def small_round(S):
    S.round_pool("gate pool", 0, 0, 2.6, h=.5, rim=.35, look=OLD, about="a small round fountain by the lower gate"); S.solid("bowl", Mesh().lathe([(.45, .02), (.25, .4), (.22, .95), (.95, 1.2), (1.02, 1.3), (.9, 1.3), (.02, 1.12)], 22), OLD); S.water("veil", [(0, 1.29, 0)], kind="rim", r=1.04, h=.88); S.jet([(0, 1.2, 0)], 1.4, 5)


# ---- THE WALK OF THE HUNDRED FOUNTAINS
# ONE SOURCE'S MEASURE: a wall of 130 m; some 300 spouts in three channels one over another. WELL KNOWN: along the top, in turn, the Este's eagle and lily, a boat, an obelisk, with a fan of water between; animals' heads in the lowest row; all under moss and maidenhair. ESTIMATED: the section.
def cento(S):
    A = S.D.add; L, n = 130.0, 100; u = L / n; X = [-L / 2 + u * (i + .5) for i in range(n)]
    A("walk", box(L + 6, 7.4, .3, [at(0, -.3, 4.5)], walked=True), about="the walk along them"); A("bank", box(L + 6, 4.0, 2.75, [at(0, -.02, -3.0)], walked=True), about="the upper walk behind")
    prof = [(1.0, -.02), (1.0, .62), (.78, .62), (.78, .2), (.05, .2), (.05, 1.5), (-.02, 1.72), (-.18, 1.72), (-.18, 1.42), (-.62, 1.42), (-.62, 2.55), (-.56, 2.78), (-.72, 2.78), (-.72, 2.5), (-1.02, 2.5), (-1.02, -.02)]
    A("channels", channel(prof, L), about="THREE CHANNELS one over another, for the three streams that make the Aniene")
    A("channel ends", box(.4, 2.2, 1.9, [at(s * (L / 2 + .18), -.02, -.05) for s in (-1, 1)]))
    A("water low", flow([(0, .48, .42)], kind="sheet", r=L / 2, h=.36, run=[.4, 0])); A("water middle", flow([(0, 1.62, -.4)], kind="sheet", r=L / 2, h=.2, run=[.4, 0])); A("water high", flow([(0, 2.7, -.87)], kind="sheet", r=L / 2, h=.14, run=[.4, 0]))
    eagle = Mesh().plate([(-.1, 0), (.1, 0), (.16, .2), (.48, .42), (.5, .78), (.3, .62), (.12, .68), (.1, .86), (.17, .92), (.06, 1.02), (-.07, 1.0), (-.1, .86), (-.12, .68), (-.3, .62), (-.5, .78), (-.48, .42), (-.16, .2)], -.09, .09); lily = Mesh().plate([(-.13, 0), (.13, 0), (.09, .22), (.3, .2), (.34, .44), (.2, .55), (.12, .42), (.14, .68), (0, .98), (-.14, .68), (-.12, .42), (-.2, .55), (-.34, .44), (-.3, .2), (-.09, .22)], -.08, .08)
    boat = Mesh().rings([[(x, y, z * w) for z in (-1, 1) for y in ((0, .34 + e) if z < 0 else (.34 + e, 0))] for x, w, e in ((-.5, .03, .16), (-.3, .15, .04), (0, .2, 0), (.3, .15, .04), (.5, .03, .16))]).box(0, 0, .05, .05, .2, .85); ob = Mesh().box(0, 0, .34, .34, 0, .18).box(0, 0, .22, .22, .16, 1.0, .5).box(0, 0, .11, .11, .99, 1.08, .1)
    for k, (nm, m, ab) in enumerate((("eagles", eagle, "the white EAGLE of the Este"), ("lilies", lily, "the LILY the kings of France let them bear"), ("boats", boat, "a BOAT"), ("obelisks", ob, "an OBELISK"))): A(nm, m.part(at=[at(x, 2.76, -.64) for x in X[k::4]]), about=ab)
    A("fans", flow([(x + u / 2, 2.74, -.64, yaw) for x in X[:-1] for yaw in (Q, -Q)], kind="spray", r=.02, h=.55, n=2, out=.34, spread=.1, drop=.05)); A("lips", box(.16, .22, .1, [at(x, 2.34, -.56) for x in X])); A("middle spouts", flow([(x, 2.36, -.44, 0) for x in X], kind="spray", r=.018, h=.02, n=1, out=.16, drop=.72, spread=.02))
    head = Mesh().rings([[(x * w, y * h + dy, z) for x, y in ((-1, -.6), (-.55, -1), (.55, -1), (1, -.6), (1, .5), (.5, 1), (-.5, 1), (-1, .5))] for z, w, h, dy in ((0, .2, .24, 0), (.07, .19, .22, 0), (.14, .11, .1, -.03), (.22, .08, .07, -.06), (.24, .03, .03, -.06))]).box(-.13, .05, .1, .05, .17, .32, .5).box(.13, .05, .1, .05, .17, .32, .5); A("heads", head.part(at=[at(x, 1.06, .04) for x in X]), about="ANIMALS' HEADS, no two alike once, all worn to one by the water")
    A("low spouts", flow([(x, 1.0, .29, 0) for x in X], kind="spray", r=.022, h=.02, n=1, out=.2, drop=.5, spread=.02)); A("moss", box(u * .52, .07, .3, [at(x + .31 * (i % 3 - 1), 1.3 - .1 * (i % 2), .04) for i, x in enumerate(X)])); A("high moss", box(u * .6, .07, .24, [at(x + .2 * (i % 4 - 1.5), 2.2 - .07 * (i % 3), -.62) for i, x in enumerate(X)]))
    for s in (-1, 1): fx, fz, y = flight_foot((s * (L / 2 + 1.75), -1.0 + 16 * .27), (0, -1), 2.2); A(f"stair {s + 2}", {"type": "flight", "steps": 16, "run": .27, "top": 2.73, "width": 2.2, "landing": 0, "at": [at(fx, 0, fz, y)]}, about="up to the walk behind them" if s < 0 else None)
    M = [x + u / 2 for x in X[:-1]]
    for k in range(3): S.put(f"Ovid's scenes {k + 1}", crowd(.86, .46, 4, 3 + k, robe=.3).part(at=[at(x, 1.76, -.62) for x in M[k::3]]), OLD, "ninety-one scenes of Ovid's Metamorphoses, worn by the water to shadows" if not k else None)
    S.rules += [{"parts": ["moss", "high moss"], "color": "#5d7a35", "accent": "#486128", "pat": "plain"}, {"parts": ["walk", "bank"], "surface": "floor", **PAINT["sand"]}, {"parts": ["channels", "channel ends", "bank"], "pattern": "stone/travertine", "palette": ["#8f8a70", "#7c7a5e", "#a19a80", "#66684c"], "scale": 1.2}]


def channel(prof, L):
    """a cross-section (z, y) drawn along x; the ends left to the end walls"""
    M = Mesh(); M.rings([[(x, y, z) for z, y in prof] for x in (-L / 2, L / 2)], caps=False); return M.part()


# ---- THE TWO ENDS OF THE WALK
def oval_fountain(S, cx):
    """THE OVAL FOUNTAIN (Fontana dell'Ovato or of Tivoli, 1566-70), looking west down the walk: a pool, a great bowl whose brim is a veil of water, an arcade of nymphs round it and the hill of Tivoli over that"""
    cz, trav, tile = 3.0, ("stone/travertine", "travertine"), ("stone/marble", "ivory"); oval = lambda a, b, y, n=48, t0=0, t1=2 * PI, f=1: [(cx + b * math.sin(t), y, cz + a * math.cos(t)) for t in [t0 + (t1 - t0) * i / (n if f else n - 1) for i in range(n)]]
    S.put("oval ground", box(35, 44, .3, [at(cx - 3.5, -.3, cz)], walked=True), ("floors/flagstones", "travertine")); S.round_pool("oval pool", cx, cz, 7.2, rz=10.2, h=.75, rim=.6, look=trav, about="THE OVAL FOUNTAIN: its pool")
    S.put("oval bowl", Mesh().rings([oval(a, b, y) for a, b, y in ((4.0, 2.6, .05), (4.0, 2.6, 1.0), (5.0, 3.5, 2.6), (5.5, 4.0, 3.1), (5.5, 4.0, 3.3), (5.1, 3.6, 3.3), (5.0, 3.5, 3.0))]).part(), trav, "the great bowl"); S.D.add("oval bowl water", flow([(cx, 3.24, cz)], kind="basin", pts=[r4(v) for x, _, z in oval(5.1, 3.6, 0) for v in (x - cx, z - cz)]))
    S.D.add("oval veil", flow([(cx, 3.28, cz)], kind="rim", r=4.02, rz=5.52, h=2.64)); S.D.add("oval jets", flow([(cx, 3.24, cz + z) for z in (-2.6, 0, 2.6)], kind="spray", r=.06, h=3.2, n=5, spread=.5)); S.D.add("oval pool jets", flow([(x, .64, z, math.atan2(cx - x, cz - z)) for x, _, z in oval(9.6, 6.6, 0, 16)], kind="spray", r=.03, h=1.3, n=2, out=1.5, spread=.1))
    half = lambda a, b, y, n=33: oval(a, b, y, n, PI, 2 * PI, 0); seg = lambda a0, b0, a1, b1, y0, y1, n=33: Mesh().rings([[(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)] for (x0, _, z0), (x1, _, z1) in zip(half(a0, b0, 0, n), half(a1, b1, 0, n))])
    n = 9; ang = [PI + PI * (i + .5) / n for i in range(n)]; joint = [PI + PI * i / n for i in range(n + 1)]; P = lambda t, a, b: (cx + b * math.sin(t), cz + a * math.cos(t)); yaw = lambda t: math.atan2(-math.sin(t) / 10.5, -math.cos(t) / 13.5)
    S.put("nymphs' arcade back", seg(16.6, 13.6, 18.2, 15.2, 0, 6.2).part(), ("stone/rubble", "fieldstone")); S.put("nymphs' arcade piers", Mesh().box(0, 0, 1.5, 1.3, 0, 3.4).box(0, 0, 1.8, 1.5, 0, .4).box(0, 0, 1.8, 1.5, 3.1, 3.4).part(at=[at(P(t, 14.3, 11.3)[0], 0, P(t, 14.3, 11.3)[1], yaw(t)) for t in joint]), ("stone/rusticated", "travertine"), "THE NYMPHS' ARCADE")
    S.put("nymphs' arcade vault", seg(13.65, 10.65, 16.7, 13.7, 4.9, 6.2).part(), ("stone/rusticated", "travertine"))
    arch = Mesh(); w = math.dist(P(joint[4], 14.3, 11.3), P(joint[5], 14.3, 11.3)) / 2; arch.rings([[(r * math.cos(t), 3.38 + r * math.sin(t) * 1.02, z) for r, z in ((w - .74, -.5), (w - .3, -.5), (w - .3, .5), (w - .74, .5))] for t in [PI * i / 10 for i in range(11)]]); S.put("nymphs' arches", arch.part(at=[at(P(t, 14.3, 11.3)[0], 0, P(t, 14.3, 11.3)[1], yaw(t)) for t in ang]), trav)
    for i, t in enumerate(ang): x, z = P(t, 15.7, 12.7); S.put(f"nymph's block {i + 1}", Mesh().box(0, 0, .9, .9, 0, .9).part(at=[at(x, 0, z, yaw(t))]), trav); S.D.add(f"nymph {i + 1}", statue((x, .9, z), kind="woman", style="greek", pose=("offering", "contrapposto", "hand on hip")[i % 3], stone="marble", scale=1.15, seed=80 + i, face=r4(yaw(t) - Q)), about="the nymphs, each with a jar" if not i else None)
    S.put("oval cornice", seg(13.3, 10.3, 14.0, 11.0, 5.7, 6.35).part(), trav); S.put("oval parapet", seg(13.5, 10.5, 13.9, 10.9, 6.33, 7.2).part(), trav)
    hill = Mesh(); hill.rings([[(cx + (q - 3) * math.sin(t), y + (.5 * math.sin(i * 1.7) * min(1, y - 6) if 0 < i < 30 else 0), cz + q * math.cos(t)) for q, y in ((13.95, 6.18), (14.9, 6.9), (16.2, 7.9), (17.4, 8.9), (18.6, 8.6), (18.15, 6.18))] for i, t in enumerate([PI + PI * k / 30 for k in range(31)])]); S.put("oval hill", hill.part(), ("stone/rock face", ["#8a8468", "#77744f", "#9c967a", "#5f6440"]), "the hill of Tivoli, in rough stone and fern"); bump = [(k, PI + PI * (k * .618 % 1), .15 + .8 * (k * .414 % 1)) for k in range(70)]; rough, fern = Mesh(), []
    for k, t, u in bump:
        a = 14.3 + u * 3.3; x, z = P(t, a, a - 3); y = 6.4 + u * 2.7; s = .5 + .5 * (k * .73 % 1); rough.rings([[(x + s * q * math.cos(j * PI / 3 + k) * 1.3, y + v * s, z + s * q * math.sin(j * PI / 3 + k) * 1.3) for j in range(6)] for q, v in ((.6, -.9), (1, 0), (.7, .6), (.1, .8))]); fern.append(at(x + .5, y + .3, z, k)) if k % 2 else None
    S.put("oval rocks", rough.part(), ("stone/rock face", ["#9c967a", "#8a8468", "#aaa488", "#747048"])); S.put("oval ferns", Mesh().lathe([(.1, -.3), (.6, .1), (.75, .5), (.3, .9), (.02, 1.0)], 7).part(at=fern), GREEN)
    for i, (t, k, ps, sc, nm) in enumerate(((1.5 * PI, "woman", "enthroned", 2.1, "THE SIBYL ALBUNEA with her son"), (1.5 * PI - .62, "man", "reclining", 1.7, "the river ANIENE"), (1.5 * PI + .62, "man", "reclining", 1.7, "the river ERCULANEO"))):
        x, z = P(t, 13.2 + .9, 10.2 + .9); S.put(f"grotto block {i + 1}", Mesh().box(0, 0, 3.0, 1.7, 6.2, 7.9).part(at=[at(x, 0, z, yaw(t))]), trav); S.D.add(f"figure of the hill {i + 1}", statue((x, 7.9, z), kind=k, style="greek", pose=ps, stone="marble", scale=sc, seed=90 + i, face=r4(yaw(t) - Q)), about=nm)
    S.hedge("oval hedges", [(cx + 1, cz - 20.5, cx + 13, cz - 19.3), (cx + 1, cz + 19.3, cx + 13, cz + 20.5)], h=1.6); S.grow("oval planes", "plane", [(cx + 4, cz + s * 16.8) for s in (-1, 1)] + [(cx + 12, cz + 16.8)], 17); S.put("stone tables", Mesh().lathe([(.3, 0), (.2, .15), (.2, .62), (.75, .7), (.75, .8), (.02, .8)], 16).part(at=[at(cx + 9.5, 0, cz + s * 12) for s in (-1, 1)]), trav)


def rometta(S, x0):
    """THE ROMETTA, Rome in little (Pirro Ligorio and Curzio Maccarone, 1567-70): her monuments on a stage, ROMA enthroned, the wolf with the twins, the Tiber running by with the ship that is its island"""
    trav, brick = ("stone/travertine", "travertine"), ("stone/brick", "roman-brick"); W, xm = 30.0, x0 + 14; S.put("rometta ground", box(W, 27, .3, [at(xm, -.3, 6.5)], walked=True), ("floors/flagstones", "travertine")); S.put("rometta stage", Mesh().box(xm, -2.5, W, 9.0, 0, 1.7).box(xm, 1.96, W, .3, 1.35, 1.72).part(), brick, "THE ROMETTA'S stage")
    S.pool("Tiber", xm, 6.2, W - 4, 6.0, h=.7, look=trav, about="the TIBER"); S.put("ship", Mesh().rings([[(xm + x, y, 6.2 + z * w) for z, y in ((-1, 1.25 + e), (-.55, .04), (.55, .04), (1, 1.25 + e))] for x, w, e in ((-3.6, .1, .9), (-2.4, .85, .25), (-.8, 1.15, 0), (1.2, 1.15, 0), (2.6, .8, .2), (3.6, .25, .6))]).part(), trav, "the ship of stone that is the Tiber's ISLAND, an obelisk for its mast")
    S.put("ship's obelisk", Mesh().box(xm, 6.2, .9, .9, .05, 1.8).rings([[(xm + sx * d, y, 6.2 + sz * d) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for d, y in ((.3, 1.78), (.2, 4.4), (.02, 4.75))]).part(), ("stone/granite", "granite-rose")); S.D.add("Tiber jets", flow([(xm + s * x, .6, 6.2) for s in (-1, 1) for x in (6, 9)], kind="spray", r=.05, h=2.0, n=5, spread=.35)); S.D.add("stage spouts", flow([(xm - 12 + 4 * i, 1.3, 2.15, 0) for i in range(7)], kind="spray", r=.03, h=.05, n=2, out=1.3, drop=.72, spread=.06))
    S.D.add("round temple", comp("tholos", {"R": 1.1, "H": 3.6, "n": 10}, [at(xm - 11.5, 1.7, -2.6)]), about="Rome's temples, as high as a man can reach")
    arch = lambda M, x, z, w, h, d: [M.box(x + s * w * .36, z, w * .28, d, 1.68, 1.7 + h * .73) for s in (-1, 1)] and M.box(x, z, w, d, 1.7 + h * .72, 1.7 + h).box(x, z, w * 1.06, d * 1.12, 1.7 + h * .98, 1.7 + h * 1.06); M = Mesh(); arch(M, xm - 7.6, -2.0, 2.6, 2.9, 1.2); arch(M, xm + 11.0, -2.4, 2.4, 2.6, 1.1); S.put("little arches", M.part(), ("stone/marble", "ivory"))
    C = Mesh(); N = 20; [C.box(xm + 7.2 + 1.75 * math.sin(t), -2.9 + 1.35 * math.cos(t), .2, .2, 1.68, 1.7 + 2.3) for t in [2 * PI * i / N for i in range(N)]]; E = lambda a, b, y: [(xm + 7.2 + a * math.sin(2 * PI * i / 40), y, -2.9 + b * math.cos(2 * PI * i / 40)) for i in range(40)]; [C.rings([E(1.9, 1.5, y), E(1.9, 1.5, y + .2), E(1.5, 1.1, y + .2), E(1.5, 1.1, y)], loop=True) for y in (2.35, 3.0, 3.65, 4.0)]; S.put("little Colosseum", C.part(), trav)
    S.put("little temple", Mesh().box(xm - 3.9, -3.2, 2.9, 3.6, 1.68, 2.2).box(xm - 3.9, -3.5, 2.1, 2.5, 2.18, 4.2).box(xm - 3.9, -3.2, 2.9, 3.6, 4.18, 4.5).plate([(-1.5, 0), (1.5, 0), (0, .75)], -5.05, -1.35, xm - 3.9, 4.48).part(), ("stone/marble", "ivory")); S.put("little temple columns", Mesh().lathe([(.15, 2.18), (.13, 2.3), (.11, 4.05), (.18, 4.2)], 12).part(at=[at(xm - 3.9 + x, 0, -1.65) for x in (-1.15, -.4, .4, 1.15)]), trav)
    S.put("Roma's block", Mesh().box(xm + 1.4, -2.6, 2.6, 2.4, 1.68, 2.6).box(xm + 1.4, -2.9, 1.9, 1.6, 2.58, 3.5).part(), trav); S.D.add("Roma", statue((xm + 1.4, 3.5, -2.5), kind="woman", style="roman", pose="enthroned", stone="marble", scale=1.6, seed=4, face=-Q, hold={"R": "items/weapons/spear"}), about="ROMA enthroned, the lance in her hand")
    wolf = Mesh().rings([[(x, y + r * s, z * r * .8) for s, z in ((-1, 0), (-.6, -1), (.5, -1), (1, 0), (.5, 1), (-.6, 1))] for x, y, r in ((-.75, .78, .05), (-.68, .78, .2), (-.3, .76, .2), (.2, .78, .25), (.5, .86, .2), (.68, 1.02, .15), (.82, 1.06, .17), (1.02, 1.0, .1), (1.1, .98, .05))]); [wolf.box(x, z, .1, .1, 0, .7, .9) for x in (-.55, .35) for z in (-.13, .13)]; wolf.rings([[(x, y + a, b) for a, b in ((-.04, -.04), (.04, -.04), (.04, .04), (-.04, .04))] for x, y in ((-.72, .84), (-.95, .6), (-.98, .3))]); [wolf.lathe([(.1, 0), (.11, .2), (.05, .26), (.08, .34), (.02, .43)], 8, x, 0) for x in (-.15, .12)]
    S.put("wolf's block", Mesh().box(xm + 4.0, -1.0, 2.5, 1.0, 1.68, 2.5).part(), trav); S.put("the wolf", wolf.part(at=[at(xm + 4.0, 2.49, -1.0)]), ("materials/hammered", "bronze"), "THE WOLF with Romulus and Remus")
    S.put("rometta bank", box(W, 10, 2.7, [at(xm, -.02, -12)], walked=False), LAWN, surface="floor"); S.hedge("rometta hedge", [(xm - W / 2 + .5, -8.6, xm + W / 2 - .5, -7.4)], 2.68, 1.8); S.grow("rometta pines", "pine", [(xm + x, 2.68, -12.5) for x in (-11, -2, 8)], 16); S.wall("rometta wall", [(xm + W / 2 - .3, 20), (xm + W / 2 - .3, 2.2)], 2.6, .5, 0, ("stone/rubble", "fieldstone"))



def rustic(S):
    S.niche(1.7, 2.9, 2.9, 3.5, .8, look=MOSAIC, inner=ROCK, about="one of the corridor's rustic fountains: shell, sponge stone and glass mosaic"); S.rocks([(s * .35, 0, -.3, .4, h) for s, h in ((-1, .9), (1, 1.1))]); S.basin([(-.9, .1), (.9, .1), (.8, .9), (-.8, .9)], 0, .5, .16, TRAV); S.solid("lip", Mesh().box(0, -.05, .5, .6, .5, 1.1), ROCK); S.fall([(0, 1.1, .26, 0)], .4, .7, .25)


PIECES = [(courtyard_venus, "the court's fountain", 0, COURT, -88.8, 0), (tripod, "the Tripod", 2, VIAL, -46.6, 0), (europa, "Europa's fountain", -134.5, VIAL, -49.6, Q), (pandora, "Pandora's fountain", .5, CARD, -39.7, 0), (pomona, "Pomona's grotto", 46, CARD, -39.7, 0), (hercules, "Hercules' grotto", -48, CARD, -38.4, 0), (aesculapius, "Aesculapius' grotto", -112, CARD, -38.1, 0),
          (bicchierone, "the Bicchierone", .5, CENTO + 2.63, -25.8, 0), (pegasus, "Pegasus' fountain", -130.1, 23, -10.7, 0), (venus_grotto, "Venus' grotto", -88, 16.5, -24.4, 0), (dragons, "the Dragons", 0, DRAGONS, 0, 0), (dragons_niche, "the Dragons' grotto", 0, DRAGONS, -8.8, 0), (owl, "the Owl's fountain", 86.6, 8.45, 3.4, 0), (proserpina, "Proserpina's fountain", 73, 8.45, 3.3, 0),
          (organ, "the Organ", -89, 13.5, 59.5, Q), (neptune, "Neptune's fountain", -76.6, 5.0, 60.3, Q), (ponds, "the fishponds", 15.4, LOW, 60.4, 0), (rotunda, "the Rotunda", 0, .12, 102, 0), (meta, "the north Meta", 60, .1, 110.5, 0), (meta, "the south Meta", 60, .3, 92, 0), (nature, "Nature's fountain", 35, .05, 132.7, PI), (ariadne, "Ariadne's fountain", 87.8, .15, 103, -Q), (small_round, "the gate's fountain", -93.5, 12.38, 85, 0)]


def villa(K, S):
    """the villa on its height: the garden front with the loggia, the lower apartment, the court and the blocks round it, the Gran Loggia"""
    F, H = 32.2, [4.7, 7.6, 3.1]; W = [win(1.4, 1.1, 2.5, 5.13, FLAT, CORN), win(1.6, 1.3, 4.0, 5.13, FLAT, CORN), win(1.3, .7, 1.5, 5.13)]; up = [None, win(1.6, 1.3, 4.0, 5.13, FLAT, CORN), W[2]]; tile = ("hip", 20)
    K.house("garden front", rect(-38, 61, -71.6, -56), F, H, W, room=True, foot=3.4, roof=tile, faces={2: up, 1: W, 3: W}, doors=[((0, -56), 2.0, 3.2, ROUND, "hall")], about="THE GARDEN FRONT of the Villa d'Este (Pirro Ligorio and Alberto Galvani, 1560-72): under it the cardinal's lower apartment, over that the upper one at the height of the court")
    K.house("court wing", rect(-38, -24, -98, -71.7), COURT, [5.6, 5.1], [win(1.3, 1.4, 2.6, 5.0, FLAT, CORN), win(1.2, 1.0, 2.0, 5.0)], room=True, foot=3, roof=tile, doors=[((-31, -98), 2.6, 3.6, ROUND, "hall"), ((-24, -82), 2.2, 3.4, ROUND, "hall")], about="the wing by the piazza, through which one comes in")
    K.house("west wing", rect(40, 61, -108, -71.7), COURT, [5.6, 5.1], [win(1.3, 1.4, 2.6, 5.0, FLAT, CORN), win(1.2, 1.0, 2.0, 5.0)], foot=3, roof=tile, doors=[((40, -82), 2.0, 3.2, ROUND, "hall")]); K.house("old convent range", rect(30, 40.5, -107, -91), COURT, [5.0, 4.4], [win(1.2, 1.4, 2.0, 4.0), win(1.1, 1.0, 1.7, 4.0)], foot=3, roof=tile)
    K.house("Santa Maria Maggiore", rect(-24, 30, -117.5, -91), COURT, [11.0], [win(1.6, 5.6, 3.6, 8.5, ROUND)], foot=3, roof=("gable", 24), blind={0}, doors=[((-24, -104.2), 2.6, 4.2, ROUND, "hall")], about="SANTA MARIA MAGGIORE, the abbey's church, whose convent became the villa: it shares the court's wall"); K.house("campanile", rect(24, 30, -123.4, -117.4), COURT, [13.0, 5.0], [None, win(1.3, 1.0, 2.8, 2.0, ROUND, us=[-1.1, 1.1])], foot=3, roof=("hip", 28)); K.build()
    rose = Mesh().lathe([(2.2, 0), (2.2, .25), (1.75, .3), (1.75, .1), (.02, .1)], 28); rose.V = [(-24.02 - y, COURT + 8.0 + x, -104.2 + z) for x, y, z in rose.V]; K.add("church rose", rose.part(), "the rose window of the front", "trim")
    # the court's arcade on three sides, its walk over it
    A = Mesh(); arcade(A, 14, 4.25, 4.9, COURT, top=.5); S.put("court arcade south", A.part(at=[at(7.75, 0, -75.6)]), TRAV, "THE COURT, once the convent's cloister: its arcade (Gian Battista della Porta, 1567)"); A = Mesh(); arcade(A, 3, 4.25, 4.9, COURT, top=.5); S.put("court arcades", A.part(at=[at(-20.4, 0, -82.4, Q), at(36.4, 0, -82.4, Q)]), TRAV)
    for i, P in enumerate((rect(-24.1, 40.1, -76.1, -71.5), rect(-24.1, -19.9, -90.9, -76.1), rect(35.9, 40.1, -90.9, -76.1))): S.put(f"court arcade vault {i + 1}", Mesh().rings([[(x, y, z) for x, z in P] for y in (COURT + 5.38, COURT + 5.75)]).part(), TRAV)
    S.sheet("court paving", [(-19.9, -91, 35.9, -76), (-24, -91, -19.9, -71.6), (35.9, -91, 40, -71.6), (-19.9, -76, 35.9, -71.6)], ("stone/brick", "roman-brick"), h=.05, y=COURT, about="herringbone brick"); S.grow("court oranges", "citrus", [(x, COURT + .05, z) for x in (-12, 24) for z in (-85, -79.5)], 3.2)
    # the loggia and its double stair
    M = Mesh().box(0, -53.4, 13.0, 5.3, VIAL - .2, F); S.put("loggia terrace", M.part(walked=True), TRAV, "THE LOGGIA (Raffaello da Firenze, 1566-77), in the garden's axis; under it the grotto of Leda"); M = Mesh(); arcade(M, 3, 4.1, 4.3, F, top=.75, t=.8); M.box(-5.9, -4.35, .7, .9, F - .1, F + 5.05).box(5.9, -4.35, .7, .9, F - .1, F + 5.05).box(0, -2.35, 13.0, 5.5, F + 4.98, F + 5.35); S.put("loggia", M.part(at=[at(0, 0, -51.3)]), TRAV)
    K.balustrade([(-6.3, -56), (-6.3, -50.8), (6.3, -50.8), (6.3, -56)], F + 5.33, closed=False, inset=0); G = Mesh().box(0, -50.62, 3.4, .35, VIAL - .1, F - .1); Pg = Piece(K, "Leda's grotto", 0, VIAL, -49.6, 0); Pg.niche(1.9, 2.5, 4.4, 2.75, .7, look=TRAV, inner=ROCK, about="the grotto of Leda"); Pg.figure("Leda", 0, .5, -.35, h=1.45, pose="contrapposto", about="LEDA"); Pg.solid("stone", Mesh().box(0, -.35, .8, .6, -.1, .5), TRAV); Pg.jet([(s * .55, .1, -.2) for s in (-1, 1)], .6, 2, .02)
    for s in (-1, 1): stair(K, f"loggia stair {s + 2}", [(s * 14.2, -53.4), (s * 6.5, -53.4)], 2.4, VIAL, F, "trim", about="its double stair" if s < 0 else None, deep=3.3, cheek=.95)
    # the lower apartment: a room behind every pair of windows, the long corridor against the hill
    xs = [-37.2, -29.3, -21.4, -13.6, -5.8, 5.8, 16.6, 27.4, 38.2, 49.2, 60.2]; zc = -67.0; M = Mesh(); T = F + 4.35
    def wall(a, b, c, along, gaps):
        cur = a; B = (lambda u, v, y0, y1: M.box((u + v) / 2, c, v - u, .35, y0, y1)) if along else (lambda u, v, y0, y1: M.box(c, (u + v) / 2, .35, v - u, y0, y1))
        for g in gaps: B(cur, g - .6, F - .02, T); B(g - .6, g + .6, F + 2.3, T); cur = g + .6
        B(cur, b, F - .02, T)
    wall(xs[0], xs[-1], zc, True, [(a + b) / 2 for a, b in zip(xs, xs[1:])]); [wall(zc + .17, -56.85, x, False, [-58.4]) for x in xs[1:-1]]
    S.put("painted rooms", M.part(), ("painted/rotonda room", "fresco"), "THE LOWER APARTMENT, painted by Girolamo Muziano, Livio Agresti and Federico Zuccari: from the west the rooms of Noah, Moses, Venus, the two of Tibur's tales, the Fountain, Hercules, Nobility, Glory, the Hunt")
    S.sheet("apartment tiles", [(-37.1, -70.7, 60.1, -56.9)], ("floors/checker", ["#b98a66", "#a87858", "#c79c78", "#8f6448"]), h=.02, y=F + .06, about="red tiles"); fl = F + .09; mid = [(a + b) / 2 for a, b in zip(xs, xs[1:])]
    for i, x in enumerate((-25, 22, 45)): rustic(Piece(K, f"corridor fountain {i + 1}", x, fl, -69.3, 0))
    rustic(Piece(K, "the Hall of the Fountain", 3.6, fl, -65.4, 0)); S.things("room tables", "furniture/refectory-table", [(x, fl, -62.4, Q) for x in mid[::2] if abs(x) > 6]); S.things("room chairs", "furniture/gothic-chair", [(x + s * 1.9, fl, -62.4, s * -Q) for x in mid[::2] if abs(x) > 6 for s in (-1, 1)]); S.things("room chests", "furniture/gothic-chest", [(x - 2, fl, -66.2, 0) for x in mid if abs(x) > 6]); S.things("room consoles", "furniture/console-table", [(x, fl, -60.6, 0) for x in mid[1::2] if abs(x) > 6]); S.things("candlesticks", "tools/candlestick", [(x + s * 2.9, fl, -65.8, 0) for x in mid for s in (-1, 1) if abs(x) > 6])
    # the Gran Loggia over Diana's grotto, at the Vialone's end
    M = Mesh(); arcade(M, 3, 5.0, 6.2, VIAL, top=.8, t=.9, pier=1.1); E_ = Mesh(); arcade(E_, 3, 4.4, 6.2, VIAL, top=.8, t=.9, pier=1.1); S.put("Gran Loggia", M.part(at=[at(69.4, 0, -43.4), at(69.4, 0, -56.6)]), TRAV, "THE GRAN LOGGIA at the Vialone's end, a triumphal arch open to the plain of Rome: the cardinal dined there"); S.put("Gran Loggia's sides", E_.part(at=[at(62.4, 0, -50, Q), at(76.4, 0, -50, Q)]), TRAV); S.put("Gran Loggia's roof", Mesh().box(69.4, -50, 16.6, 15.4, VIAL + 6.95, VIAL + 7.3).part(), TRAV); K.balustrade([(61.4, -57.4), (61.4, -42.6), (77.4, -42.6), (77.4, -57.4)], VIAL + 7.28, inset=0); S.things("loggia table", "furniture/refectory-table", [(69.4, VIAL + .02, -51, 0)]); S.things("loggia chairs", "furniture/gothic-chair", [(69.4 + s * 1.3, VIAL + .02, -51 + k, -s * Q) for s in (-1, 1) for k in (-.8, .8)])
    K.house("Diana's grotto", rect(62, 77.6, -41.9, -34.4), CARD + .02, [6.66], [None], hall=True, floored=True, foot=7.2, roof=("flat",), faces={0: [win(2.4, 1.1, 3.9, 5, ROUND, glass=False)]}, doors=[((62, -37.6), 2.4, 3.8, ROUND, None)], about="THE GROTTO OF DIANA under the Gran Loggia (Paolo Calandrino, 1570-72): walls of shell, glass and enamel; its statues are in the Capitol"); K.build(); D = Piece(K, "Diana's fountain", 70, CARD + .08, -39.0, 0); D.niche(2.4, 4.4, 9.0, 5.4, 1.2, look=MOSAIC, inner=ROCK, columns=0); D.solid("stone", Mesh().box(0, -.55, 1.0, .9, -.05, 1.0), TRAV); D.figure("Diana", 0, 1.0, -.55, h=1.9, pose="orator", about="DIANA the huntress"); D.basin([(-1.3, .15), (1.3, .15), (1.2, 1.3), (-1.2, 1.3)], 0, .5, .2, TRAV); D.jet([(s * .7, .4, .75) for s in (-1, 1)], .7, 2); D.rocks([(s * 3.4, 0, .35, .6, 1.5) for s in (-1, 1)], nm="grotto rocks"); K.painted.append({"parts": ["Diana's grotto"], "side": "in", "pattern": MOSAIC[0], "palette": MOSAIC[1]})
    K.balustrade([(61.8, -34.6), (77.4, -34.6), (77.4, -42)], CARD + 7.0, closed=False, inset=0)


def villa_deste():
    import json
    K = Great(KEY, "Villa d'Este with the Hundred Fountains, Tivoli"); K.painted = []; S = Piece(K, "the garden", 0, 0, 0); here = os.path.dirname(os.path.abspath(__file__))
    # ---- the ways (gravel) and the stairs (line, width, from, to, cheek)
    WAYS = [([(0, 46), (0, 135)], 5.2), ([(67, 48), (67, 129)], 3.4), ([(34, 70), (34, 129)], 3.4), ([(-34, 72), (-34, 129)], 3.0), ([(-64, 102), (88, 102)], 3.6), ([(-52, 129.5), (88, 129.5)], 4.2), ([(-83, 76), (-83, 44), (-82, 16), (-81.5, 2)], 3.2), ([(-84, 74), (-87, 84), (-80, 97), (-66, 110), (-54, 124), (-48, 129.5)], 3.0), ([(-87, 84), (-97, 97)], 3.0), ([(-60, 44.6), (-46, 46), (-44, 50)], 3.0)]
    ST = [("loggia walk stair west", [(-34, -40.3), (-12, -40.3)], 2.9, VIAL, CARD, .95, 7.6), ("loggia walk stair east", [(34, -40.3), (12, -40.3)], 2.9, VIAL, CARD, .95, 7.6), ("Vialone stair", [(-78, -40.3), (-100, -40.3)], 2.9, VIAL, CARD, .95, 7.6), ("Europa's stair", [(-128.6, -41.9), (-128.6, -28)], 2.9, VIAL, 22.85, .95, 7.6),
          ("bank stair 1", [(6.5, -22), (36, -30)], 2.6, 17.68, CARD, .5, 1.2), ("bank stair 2", [(-5.5, -22), (-33, -30)], 2.6, 17.68, CARD, .5, 1.2), ("bank stair 3", [(63, -22), (40, -30)], 2.6, 17.68, CARD, .5, 1.2), ("bank stair 4", [(-62, -22), (-37, -30)], 2.6, 17.68, CARD, .5, 1.2), ("Oval Fountain's steps", [(-75, -12), (-79.1, -12)], 7.0, CENTO - .05, 16.5, .0, .9),
          ("Proserpina's stair west", [(65.5, 1.1), (65.5, -10.6)], 3.0, 8.5, CENTO - .03, 0, .9), ("Proserpina's stair east", [(80.5, 1.1), (80.5, -10.6)], 3.0, 8.5, CENTO - .03, 0, .9), ("Pegasus' stair", [(-36.2, 13.5), (-128, 13.5)], 4.2, DRAGONS + .06, 23.05, .4, .9), ("axis stair", [(0, 16), (0, 46)], 4.2, DRAGONS + .06, LOW + .03, .5, .9), ("stair of the bubbling jets", [(37.5, 16), (37.5, 46)], 3.6, DRAGONS + .06, LOW + .03, .7, .9), ("western stair", [(72, 16), (72, 46)], 3.0, DRAGONS + .06, LOW + .03, .5, .9), ("organ stair", [(-60.5, 44.4), (-79.3, 44.4)], 2.4, 4.45, 13.52, .9, 6)]
    L = Hill(WAYS); axis = lambda a, b, c, e, keys: sorted({r4(v) for v in [*[a + (b - a) * i / 9 for i in range(9)], *[b + (c - b) * i / round((c - b) / 3.1) for i in range(round((c - b) / 3.1))], *[c + (e - c) * i / 9 for i in range(10)]] if all(abs(v - k) > .7 for k in keys)} | {r4(k + d) for k in keys for d in (-.04, .04)} | {r4(v) for v in [-13.1 + 1.19 * i for i in range(23)] if all(abs(v - k) > .3 for k in keys)}); L.mesh(axis(-196, -156, 104, 142, STEP_X), axis(-165, -124, 137, 142, STEP_Z)); g = L.on
    sk = L.skins(lambda x, z: False, L.gravel, L.lawn)
    for nm, d, role, ab in (("garden ways", sk[0], "gravel", "the gravel of walks and squares"), ("garden lawns", sk[1], "turf", None), ("the hill", sk[2], "bank", "THE HILL: some 37 metres from the lower gate to the villa's court, laid out in terraces")): K.add(nm, d, ab, role)
    for nm, P, w, a, b, ch, dp in ST: stair(K, nm, P, w, a, b, cheek=ch, deep=dp)
    # the Dragons' round stairs, and the landings of the stairs under the Vialone
    for s in (-1, 1):
        arc = lambda t0, t1, n: [(s * 11.4 * math.sin(math.radians(t0 + (t1 - t0) * i / n)), 11.4 * math.cos(math.radians(t0 + (t1 - t0) * i / n))) for i in range(n + 1)]; stair(K, f"Dragons' round stair {s + 2}", arc(24, 134, 24), 2.9, DRAGONS, CENTO - .03, about="THE TWO ROUND STAIRS up to the Hundred Fountains, small jets along their walls" if s < 0 else None, deep=6.3, cheek=.9); stair(K, f"Dragons' landing {s + 2}", arc(133.6, 152, 5), 2.9, CENTO - .05, CENTO - .03, deep=6.1, rise=.02)
        S.jet([(s * r * math.sin(math.radians(t)), DRAGONS + (CENTO - DRAGONS) * (t - 24) / 110 + .95, r * math.cos(math.radians(t))) for t in range(30, 132, 9) for r in (9.73,)], .45, 2, .02)
        S.jet([(37.5 + s * 2.05, LOW + (DRAGONS - LOW) * (46 - z) / 30 + .8, z) for z in range(18, 46, 2)], .55, 2, .022)
    S.put("landings", Mesh().box(-36, -40.4, 4.2, 3.15, CARD - .2, VIAL).box(36, -40.4, 4.2, 3.15, CARD - .2, VIAL).box(-80 + 4, -40.4, 4.2, 3.15, CARD - .2, VIAL).part(walked=True), TRAV)
    for P in ([(-38, -42), (-38, -38.95), (-34, -38.95)], [(38, -42), (38, -38.95), (34, -38.95)], [(-74, -42), (-74, -38.95), (-78, -38.95)]): K.balustrade(P, VIAL, closed=False, inset=0)
    # ---- the walls that hold the terraces
    R = Mesh(); hold = lambda *P, top=0.0, t=.5, dn=9.0, off=(0, 0): fence([list(P)], lambda x, z: L.f(x + off[0], z + off[1]), t, top, dn, 1.5, R)
    hold((-137, -41.85), (61, -41.85), off=(0, -.6), dn=7.6); hold((-79, -27.35), (-117, -27.35), off=(0, -.5), dn=6); hold((78, -33.8), (61.5, -33.8), dn=7.4, off=(0, -.5)); hold((66.1, -34), (66.1, -17.6), off=(-.5, 0), dn=8, top=.0); hold((-79.2, -27.3), (-79.2, -15.6), off=(.6, 0), dn=2.6); hold((-79.2, -8.3), (-79.2, 3), off=(-.6, 0), dn=2.6); hold((-79, -17.4), (-64, -17.4), off=(0, -.5), dn=3)
    hold((52, 1.15), (63.5, 1.15), off=(0, -.5), dn=5); hold((67.5, 1.15), (78.5, 1.15), off=(0, -.6), dn=7); hold((82.5, 1.15), (102, 1.15), off=(0, -.6), dn=7); hold((52.1, 1), (52.1, 11), off=(-.5, 0), dn=5); hold((-79, 46.5), (-60, 46.5), off=(0, -.4), dn=9); hold((-79, 73.6), (-60, 73.6), off=(0, .5), dn=9); hold((-78.9, 44), (-78.9, 76), off=(-.5, 0), dn=9.5); hold((-60, 48), (-60, 72), off=(-.4, 0), dn=4.4); hold((61.5, -57.7), (78, -57.7), off=(0, -.5), dn=8.4)
    hold((-4.1, -22), (-4.1, -30.2), off=(-.5, 0), dn=5); hold((5.1, -30.2), (5.1, -22), off=(.5, 0), dn=5); hold((5.3, -30), (-4.3, -30), off=(0, -.5), dn=5)
    for x in (63.6, 67.4, 78.6, 82.4): R.box(x + (.16 if x in (63.6, 78.6) else -.16), -4.7, .45, 12, 8.2, CENTO + .9)
    K.add("terrace walls", R.part(), "the walls that hold the terraces, tufa and travertine", "old wall")
    K.balustrade([(61, -42.1), (38.1, -42.1)], VIAL, closed=False, inset=0); K.balustrade([(33.9, -42.1), (-33.9, -42.1)], VIAL, closed=False, inset=0); K.balustrade([(-38.1, -42.1), (-73.9, -42.1)], VIAL, closed=False, inset=0); K.balustrade([(-78.1, -42.1), (-127, -42.1)], VIAL, closed=False, inset=0); K.balustrade([(-130.2, -42.1), (-136, -42.1)], VIAL, closed=False, inset=0)
    K.balustrade([(-6.1, -8.95), (6.1, -8.95)], CENTO, closed=False, inset=0); K.balustrade([(-4.1, -30.3), (5.1, -30.3)], CARD, closed=False, inset=0); K.balustrade([(67.7, .9), (78.3, .9)], CENTO - .05, closed=False, inset=0); K.balustrade([(82.7, .9), (101.6, .9), (101.6, -33.6)], CENTO - .05, closed=False, inset=0); K.balustrade([(-79.4, 46.7), (-79.4, 57)], 13.5, closed=False, inset=0); K.balustrade([(-79.4, 63.6), (-79.4, 73.4)], 13.5, closed=False, inset=0); K.balustrade([(61.9, -57.9), (77.6, -57.9)], COURT, closed=False, inset=0)
    # ---- the villa, the fountains
    villa(K, S); K.build(); [f(Piece(K, nm, x, y, z, yaw)) for f, nm, x, y, z, yaw in PIECES]; cento(Piece(K, "the Hundred Fountains", 4, CENTO, -17, 0)); oval_fountain(Piece(K, "the Oval Fountain", -100, 16.5, -15, 0, skip=("oval ground", "oval planes", "oval hedges")), 0); rometta(Piece(K, "the Rometta", 94, CENTO - .05, -16.5, -Q, skip=("rometta ground", "rometta bank", "rometta hedge", "rometta pines", "rometta wall", "rometta wall coping")), -14)
    # ---- the garden's wall, its gates
    W, Pp = Mesh(), Mesh(); gate = lambda x, z: math.hypot(x, z - 135) > 3.0 and math.hypot(x + 97, z - 98) > 2.4; C_ = lambda P, k: [e for e in cutline(P, k, .5) if len(e) > 1]; ring_ = REGION + REGION[:1]; high = lambda x, z: gate(x, z) and z > -70 and x < 89.9 and not (x > 60 and z < 40); low = lambda x, z: z > 46 and x >= 89.9 and z < 134.6 or x > 89 and 1 < z < 9 or z <= -70 and not (-38 < x < 0 and z > -117.4)
    fence(C_(ring_, high), L.f, .6, 3.0, 2.5, 1.5, W, .3); fence(C_(ring_, low), L.f, .5, 1.0, 2.5, 1.5, Pp); K.add("garden wall", W.part(), None, "rubble"); K.add("parapets", Pp.part(), "the parapet over the plain", "old wall")
    G = Mesh(); arcade(G, 1, 6.0, 5.2, 0, pier=1.7, t=1.6, top=1.1); G.box(0, 0, 8.2, 2.0, 6.28, 6.75).plate([(-3.6, 0), (3.6, 0), (0, 1.5)], -.7, .7, 0, 6.72); S.put("lower gate", G.part(at=[at(0, 0, 135)]), ("stone/rusticated", "travertine"), "THE LOWER GATE, by which the cardinal's guests came in and saw the whole garden rise before them"); G = Mesh(); arcade(G, 1, 4.8, 4.0, L.f(-97, 97.4), pier=1.3, t=1.0, top=.6); S.put("side gate", G.part(at=[at(-97, 0, 98)]), ("stone/rusticated", "travertine"))
    # ---- hedges, flowers, trees
    clear = lambda x, z, d=1.0: inside_pt((x, z), REGION) and L.gravel(x, z) < -d and all(gap(P, x, z, False)[0] > w / 2 + .6 + d for _, P, w, *_ in ST) and not any(a - d < x < b + d and c - d < z < e + d for (a, b, c, e), _ in FLATS) and math.hypot(x, z - 102) > 13.2 + d and not (28 < x < 42 and z > 112) and all(math.hypot(x - p[2], z - p[4]) > 5.5 + d for p in PIECES if p[0] not in (ponds, rotunda)); H = []
    for x0, x1 in ((-58, -36.2), (-31.8, -3.2), (3.2, 31.6), (36.4, 64.6), (69.4, 86.4)):
        for z0, z1 in ((73.2, 99.6), (104.4, 126.8)):
            m, n = (x0 + x1) / 2, (z0 + z1) / 2; H += [[(a, b), (c, d)] for a, b, c, d in ((x0, z0, m - 1.1, z0), (m + 1.1, z0, x1, z0), (x0, z1, m - 1.1, z1), (m + 1.1, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1))]
    H = [e for P in H for e in C_(P, lambda x, z: clear(x, z, .3) and z < -1.38 * (x + 52) + 122)]; B2 = [[(-63, -22.6), (-38, -29.5)], *[[(a, -16.9 + 7.5), (b, -16.9 + 7.5)] for a, b in ((-58, -15), (15, 50))]]; LA = [e for P in ([(-122, -29.9), (-36, -29.9)], [(-31, -29.9), (-5, -29.9)], [(6, -29.9), (33, -29.9)], [(43, -29.9), (60, -29.9)], [(-34, 16.8), (-3.4, 16.8)], [(3.4, 16.8), (34.6, 16.8)], [(40.4, 16.8), (69.4, 16.8)], [(-42, 47.4), (-3.2, 47.4)], [(3.2, 47.4), (34.8, 47.4)], [(40.2, 47.4), (64, 47.4)]) for e in C_(P, lambda x, z: all(gap(Q_, x, z, False)[0] > w / 2 + .7 for _, Q_, w, *_ in ST))]
    K.add("box hedges", fence(H, g, .8, .95, .3, 2.0).part(), "box round the plots of the lower garden", "box"); K.add("laurel hedges", fence(LA + B2[1:], g, 1.0, 1.5, .4, 2.0).part(), "clipped laurel", "laurel")
    bed = Mesh(); rnd = random.Random(4); grow = {"cypress": [], "oak": [], "laurel": [], "plane": [], "pine": [], "olive": []}; taken = []
    def plant(sp, x, z, d): 
        if all(math.dist((x, z), q) > d for q in taken): taken.append((x, z)); grow[sp].append((r4(x), r4(g(x, z) - .05), r4(z)))
    for *_, a in ring(1, 12, .5):
        x, z = 11.6 * math.sin(a), 102 + 11.6 * math.cos(a)
        if min(abs(x), abs(z - 102)) > 2.6: taken.append((x, z)); grow["cypress"].append((r4(x), .0, r4(z)))
    for e in json.load(open(f"{here}/osm/villa-este-ground.json"))["elements"]:
        if e["tags"].get("natural") == "tree": p = e["pts"][0] if isinstance(e["pts"][0], list) else e["pts"]; x, z = T(((p[1] - 12.7960) * 82772, -(p[0] - 41.9636) * 111132)); x, z = x + 24.4, z + 69.2; clear(x, z, .5) and plant("cypress" if e["tags"].get("leaf_type") == "needleleaved" else "plane", x, z, 2.5)
    for x, z in [(s * 4.6, z) for z in range(19, 46, 5) for s in (-1, 1)] + [(s * 4.8, z) for z in (76, 82, 120, 126) for s in (-1, 1)] + [(x, 9.2) for x in range(-32, -14, 6)] + [(x, 9.2) for x in range(17, 50, 6)]: clear(x, z, .4) and plant("cypress", x, z, 3)
    for _ in range(260):
        x, z = rnd.uniform(-185, 130), rnd.uniform(-150, 110)
        if not inside_pt((x, z), REGION) and L.f(x, z) > 2 and gap(REGION, x, z)[0] > 4: plant("olive", x, z, 13)
    for sp, n, box_, d, far in (("oak", 150, (-60, 62, 19, 44), 1.6, 7.5), ("oak", 120, (-104, -40, -28.5, -19), 1.2, 7.5), ("oak", 120, (-77, -16, -6, 9), 1.5, 7.5), ("oak", 90, (15, 50, -6, 9), 1.5, 7.5), ("laurel", 160, (-60, 62, 19, 44), 1.2, 4), ("laurel", 90, (-60, 60, -29, -22.6), .8, 5), ("cypress", 60, (-58, 86, 74, 126), 1.6, 9), ("plane", 60, (-58, 86, 74, 126), 2.5, 11), ("oak", 80, (-104, -62, 18, 42), 2, 7), ("oak", 120, (-136, -40, -84, -60), 2.5, 7), ("cypress", 30, (-136, -108, -6, 20), 1.5, 7), ("laurel", 60, (-104, -62, 77, 108), 1.5, 4.5), ("pine", 40, (-100, -84, -60, 120), 2.5, 9)):
        for _ in range(n): x, z = rnd.uniform(*box_[:2]), rnd.uniform(*box_[2:]); clear(x, z, d) and plant(sp, x, z, far)
    for sp, h in (("cypress", 17), ("oak", 9.5), ("laurel", 3.6), ("plane", 14), ("pine", 14), ("olive", 6)):
        for k in range(2):
            if P := grow[sp][k::2]: S.grow(f"{'holm oak' if sp == 'oak' else sp} trees {k + 1}", sp, P, h * (1, .82)[k])
    V = [(x, CENTO, -9.25) for x in range(-56, 64, 12) if abs(x) > 15]; S.vases("walk vases", [(x, z) for x, _, z in V], y=CENTO, s=.75, look=TRAV); S.grow("Vialone citrus", "citrus", [(x, VIAL - .02, -54.3) for x in range(-116, -40, 9)] + [(x, VIAL - .02, -54.8) for x in (*range(-34, -16, 6), *range(20, 58, 6))], 2.6, "orange trees along the Vialone"); S.grow("wall roses", "bougainvillea", [(x, CARD, -41.0) for x in (-66, -58, -22 - 44, 56)][:2], 3.0); S.put("stone benches", Mesh().box(0, 0, 1.9, .5, .36, .48).box(-.65, 0, .24, .42, -.1, .38).box(.65, 0, .24, .42, -.1, .38).part(at=[at(x, VIAL, -43.3) for x in (-60, -24, 22, 52)] + [at(x, CENTO, -9.6) for x in (-50, -26, 26, 47)]), TRAV)
    fern = [(x, y, z) for x, y, z in ((rnd.uniform(-60, 68), CARD - 4.2, -22.4) for _ in range(60)) if abs(x) > 6 and clear(x, z - .5, .2)]; Piece(K, "the bank", 0, 0, 0).ferns([(x, CENTO + 2.6, z) for x, _, z in fern], .8)
    K.done("THE VILLA D'ESTE AT TIVOLI, villa and garden (Pirro Ligorio for Cardinal Ippolito d'Este, 1550-72; the Bicchierone 1661, the Neptune fountain 1927). Half the river Aniene was led under the town for it; every jet and fall is driven by the height of the hill alone. Down the hill, which is +z: the court with its sleeping Venus and the church of Santa Maria Maggiore; the lower apartment with its painted rooms and the loggia with the double stair; the Vialone between the fountain of Europa and the Gran Loggia, the Tripod in its middle; the Cardinal's Walk with Aesculapius and Hygieia, Hercules, Pandora, Pomona, Diana; the Bicchierone; the HUNDRED FOUNTAINS between the Oval Fountain (Pegasus over it, Venus beside it) and the Rometta; the Dragons in the heart of the garden; the Owl and Proserpina; the Organ over Neptune's falls; the three fishponds; the lower garden with the Rotunda of the Cypresses, the two Metae, Mother Nature, Ariadne. "
           "MEASURED (OpenStreetMap contributors, ODbL 1.0): the villa's outline, walks, stairs, ponds, walls, where every fountain stands. HEIGHTS: EU-DEM (Copernicus), rounded to level terraces. ESTIMATED: the fountains' own measures, the storeys, the rooms. SIMPLIFIED: the upper apartment is closed; the reliefs of Ovid are crowds of worn figures; the frescoes are painted in general, not scene by scene; lost statues stand where the sources name them. (code/tools/archgen/villa_este.py)",
           era="1572-today", region="Italy (Tivoli)", finish="Travertine, tufa under moss and fern, ochre plaster, old tiles; glass mosaic and shell in the grottoes", ground=("gravel", "turf", "bank"), rules=K.painted,
           paint={"stone": {"pattern": "stone/plaster", "palette": ["#d9c9a4", "#cfbd96", "#e2d4b3", "#c2ae86"]}, "trim": {"pattern": TRAV[0], "palette": TRAV[1]}, "old stone": {"pattern": OLD[0], "palette": OLD[1]}, "old wall": {"pattern": "stone/rubble", "palette": ["#a39a80", "#8f8870", "#b3aa90", "#77745c"]}, "rubble": {"pattern": RUB[0], "palette": RUB[1]}, "roof": {"pattern": "roofs/coppi", "palette": "terracotta"}, "turf": {"pattern": "materials/grass", "palette": "lawn"}, "bank": {"pattern": "materials/grass", "palette": ["#56653a", "#4a5832", "#647347", "#3d4a2a"]}, "laurel": {**K_BOX}, "box": {**K_BOX}})


if __name__ == "__main__": villa_deste()
