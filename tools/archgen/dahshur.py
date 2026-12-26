# SNEFERU'S TWO PYRAMIDS AT DAHSHUR (2026-12-26), c. 2600 BC, at their full size:
#   bent-pyramid   steep below, flatter above; most of its white casing still on it
#   red-pyramid    the first true smooth-sided pyramid, its red core bare since its casing was carried off
#     python3 tools/archgen/dahshur.py [name...]
# MEASURED (Wikipedia; Maragioglio & Rinaldi). BENT: base 188 m, 54 degrees up to 49 m, 43 above, 105 m high; the north entrance 11.80 m up, its passage 74 m long at 25
# degrees, 1.05 by 1.10 m; the antechamber 12.60 m high and 5.40 long; the burial chamber 6.5 m above it, 4.96 by 6.30, its corbelled roof 17.20 m high; the satellite pyramid
# 55 m to the south, 52.80 m by 26, 44.5 degrees. RED: base 220 m, 105 m high, 43 degrees; the passage 61 m long at 27 degrees, 0.91 by 1.2 m; two chambers with roofs of eleven steps,
# 12 m high, the second right under the tip; high in its south wall the way to the third, 15 m high, lying east-west.
# CHANGED so that they can be walked: the passages stand 2 m high (one stoops through the real ones). ESTIMATED: courses 1 m high, where casing is missing, the chambers' plans in the Red
# Pyramid (3.65 by 8.36, 4.18 by 8.35 m), the visitors' stairs. NOT BUILT: the Bent Pyramid's upper chamber and its western passage, the causeways, the valley temple, the chapels.
# THE FRAME: north is -z, the entrances' side; the pyramid's middle at 0.
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at
from monument import Site, box
from passage_tombs import Skin
from ravenna import rails

Q = math.pi / 2; TAN = lambda d: math.tan(math.radians(d)); PH = 2.0


def shell(hw, top, miss, door=None, course=1.0, cell=4.0, depth=1.3, seed=1, cx=0.0, cz=0.0):
    """a pyramid's outside: its CORE in courses stepping back, and `depth` outside it the smooth CASING wherever `miss(face, u, y)` is false (u -1..1 along the face).
    hw(y) the casing's half width; door (x0, x1, y0, y1): cut through the north face. Returns both skins."""
    R = random.Random(seed); C, K = Skin(), Skin(); n = max(4, round(top / course)); ys = [top * i / n for i in range(n + 1)]
    face = {0: lambda u, w: (u, -w), 1: lambda u, w: (w, u), 2: lambda u, w: (-u, w), 3: lambda u, w: (-w, -u)}
    def quad(S, f, pts): S.poly(*[(cx + face[f](u, w)[0], y, cz + face[f](u, w)[1]) for u, w, y in pts][::-1])
    for i in range(n):
        y0, y1 = ys[i], ys[i + 1]; w0, w1 = hw(y0), hw(y1); c0, c1 = max(.4, w0 - depth), max(.3, w1 - depth); m = max(1, round(2 * w0 / cell))
        for f in range(4):
            out = []
            for k in range(m):
                a, b = -1 + 2 * k / m, -1 + 2 * (k + 1) / m; hole = False
                if door and f == 0 and a * w0 < door[1] and b * w0 > door[0] and y1 > door[2] and y0 < door[3]: hole = True
                j = R.uniform(-.18, .12); out.append(hole or miss(f, (a + b) / 2, (y0 + y1) / 2))
                if hole and not (door[0] <= a * w0 and b * w0 <= door[1]):                       # (what of the cell is beside the door)
                    for p, q in ((a * w0, door[0]), (door[1], b * w0)):
                        if q > p: quad(C, f, [(p, w0, y0), (q, w0, y0), (q * w1 / w0, w1, y1), (p * w1 / w0, w1, y1)])
                if not hole:
                    q = c0 + j if out[-1] else c0
                    quad(K, f, [(a * q, q, y0), (b * q, q, y0), (b * q, q, y1), (a * q, q, y1)]); quad(K, f, [(a * q, q, y1), (b * q, q, y1), (b * c1, c1 - .2, y1), (a * c1, c1 - .2, y1)])
            for k in range(m):
                if out[k]: continue
                a, b = -1 + 2 * k / m, -1 + 2 * (k + 1) / m
                quad(C, f, [(a * w0, w0, y0), (b * w0, w0, y0), (b * w1, w1, y1), (a * w1, w1, y1)])
                quad(C, f, [(a * w1, w1, y1), (b * w1, w1, y1), (b * c1, c1 - .2, y1), (a * c1, c1 - .2, y1)])
                quad(C, f, [(b * w0, c0 - .2, y0), (b * w0, w0, y0), (a * w0, w0, y0), (a * w0, c0 - .2, y0)])
                for u, gone in ((a, k == 0 or out[k - 1]), (b, k == m - 1 or out[k + 1])):
                    if gone: p = [(u * w0, c0 - .2, y0), (u * w0, w0, y0), (u * w1, w1, y1), (u * w1, c1 - .2, y1)]; quad(C, f, p if u == b else p[::-1])
    return C, K


def tunnel(S, a, b, hw, x=0.0, h=PH, x2=None):
    """a passage's floor, roof and sides from a (y, z) to b (y, z), going south; seen from within"""
    (y0, z0), (y1, z1) = a, b; W = S["wall"]; S["floor"].poly((x - hw, y0, z0), (x + hw, y0, z0), (x + hw, y1, z1), (x - hw, y1, z1))
    W.poly((x - hw, y1 + h, z1), (x + hw, y1 + h, z1), (x + hw, y0 + h, z0), (x - hw, y0 + h, z0))
    W.poly((x - hw, y0, z0), (x - hw, y1, z1), (x - hw, y1 + h, z1), (x - hw, y0 + h, z0)); W.poly((x + hw, y1, z1), (x + hw, y0, z0), (x + hw, y0 + h, z0), (x + hw, y1 + h, z1))


def room(S, xm, z0, z1, y, w, h0, H, n, doors=(), along="z", ends=False, floor=True):
    """a chamber w wide (its long walls CORBELLED in n steps above h0, up to H; `ends`: the short walls too), from z0 to z1; doors (side n|s, x, half width, sill, head).
    along "x": the chamber lies east-west (then xm its z middle, z0 z1 its x range, doors n|s in the long walls)"""
    W, F = S["wall"], S["floor"]; T = (lambda a, yy, b: (xm + a, yy, b)) if along == "z" else (lambda a, yy, b: (b, yy, xm + a))
    P = (lambda *p: W.poly(*p)) if along == "z" else (lambda *p: W.poly(*p[::-1]))
    lv = [(y, y + h0, w / 2, 0.0)] + [(y + h0 + (H - h0) * i / n, y + h0 + (H - h0) * (i + 1) / n, (w / 2) * (1 - (i + 1) / (n + .7)), ((z1 - z0) / 2 - .4) * (1 - (n - i - 1) / n) * .9 if ends else 0.0) for i in range(n)]
    def strip(pts, ya, yb, cuts, put):                       # a wall strip along a line, less its doors
        lo, hi = pts; xs = sorted({lo, hi, *[c for d in cuts for c in (d[0] - d[1], d[0] + d[1])]}); xs = [q for q in xs if lo <= q <= hi]
        vs = sorted({ya, yb, *[c for d in cuts for c in (d[2], d[3])]}); vs = [q for q in vs if ya <= q <= yb]
        for a, b in zip(xs, xs[1:]):
            for u, v in zip(vs, vs[1:]):
                if not any(d[0] - d[1] < (a + b) / 2 < d[0] + d[1] and d[2] < (u + v) / 2 < d[3] for d in cuts): put(a, b, u, v)
    side = lambda s: [d[1:] for d in doors if d[0] == s]
    for i, (ya, yb, hw, e) in enumerate(lv):
        a0, a1 = z0 + e, z1 - e
        if along == "z":
            strip((-hw, hw), ya, yb, [(d[0] - xm, *d[1:]) for d in side("n")], lambda a, b, u, v: P(T(b, u, a0), T(a, u, a0), T(a, v, a0), T(b, v, a0)))
            strip((-hw, hw), ya, yb, [(d[0] - xm, *d[1:]) for d in side("s")], lambda a, b, u, v: P(T(a, u, a1), T(b, u, a1), T(b, v, a1), T(a, v, a1)))
            wn = ws = []
        else:
            for z, o in ((a0, 1), (a1, -1)): q = [T(-hw, ya, z), T(hw, ya, z), T(hw, yb, z), T(-hw, yb, z)]; P(*(q if o < 0 else q[::-1]))
            wn, ws = side("n"), side("s")
        strip((a0, a1), ya, yb, wn, lambda a, b, u, v: P(T(-hw, u, a), T(-hw, u, b), T(-hw, v, b), T(-hw, v, a)))
        strip((a0, a1), ya, yb, ws, lambda a, b, u, v: P(T(hw, u, b), T(hw, u, a), T(hw, v, a), T(hw, v, b)))
        if i + 1 < len(lv):
            h2, e2 = lv[i + 1][2], lv[i + 1][3]; b0, b1 = z0 + e2, z1 - e2
            P(T(-hw, yb, a0), T(-hw, yb, a1), T(-h2, yb, a1), T(-h2, yb, a0)); P(T(hw, yb, a1), T(hw, yb, a0), T(h2, yb, a0), T(h2, yb, a1))
            if e2 > e: P(T(-h2, yb, a0), T(-h2, yb, b0), T(h2, yb, b0), T(h2, yb, a0)); P(T(-h2, yb, b1), T(-h2, yb, a1), T(h2, yb, a1), T(h2, yb, b1))
        else: P(T(-hw, yb, a0), T(-hw, yb, a1), T(hw, yb, a1), T(hw, yb, a0))
    if floor: q = [T(-w / 2, y, z0), T(w / 2, y, z0), T(w / 2, y, z1), T(-w / 2, y, z1)]; F.poly(*(q[::-1] if along == "z" else q))


def desert(S, hw, m, about, extra=()):
    X = hw + m; D = S.D; h = hw - .5
    holes = [(-h, -h, h, h)]
    D.slabs("desert", [(-X, -X, X, -h), (-X, h, X, X + (60 if extra else 0)), (-X, -h, -h, h), (h, -h, X, h)], y=-.6, h=.6, about=about, walked=True)
def stair(A, zd, yd, slope, w=1.6, about=None):
    """the visitors' stair up the north face to the door at (yd, zd), timber on trestles"""
    n = round(yd / .2); run = .2 / slope; L = n * run; z0 = zd - L
    A("visitors' stair", {"type": "flight", "width": w, "run": r4(run), "rise": r4(yd / n), "base": 0, "top": r4(yd), "landing": 0, "soffit": .12, "at": [at(-w / 2, 0, z0, -Q)]}, about=about)
    rl = [[s * (w / 2 - .05), .9, z0, s * (w / 2 - .05), yd + .9, zd] for s in (-1, 1)]; k = int(L / 3)
    rl += [[s * (w / 2 - .05), yd * i / k - .1, z0 + L * i / k, s * (w / 2 - .05), yd * i / k + .9, z0 + L * i / k] for i in range(k + 1) for s in (-1, 1)]
    A("visitors' stair rail", rails(rl, .035)); return z0


SAND = {"parts": ["desert"], "pattern": "stone/sand", "palette": "sandstone"}
def rules(core, casing, inner, more=()):
    return [*more, SAND, {"parts": ["visitors' stair", "timber"], "pattern": "timber/wood", "palette": "larch"}, {"parts": ["visitors' stair rail"], "pattern": "timber/wood", "palette": "oak"},
            {"parts": ["casing"], "pattern": "stone/ashlar", "palette": casing, "scale": 1.6}, {"parts": ["core"], "pattern": "stone/ashlar", "palette": core, "scale": 1.5}, {"parts": ["chambers", "chamber floors"], "pattern": "stone/ashlar", "palette": inner, "scale": 1.4}, {"pattern": "stone/ashlar", "palette": core}]


def bent():
    S = Site("bent-pyramid", "Bent Pyramid"); A = S.D.add; B, H1, H = 94.0, 49.0, 104.7
    t1, t2 = TAN(54.46), TAN(43.36); w1 = B - H1 / t1; hw = lambda y: B - y / t1 if y <= H1 else max(.15, w1 - (y - H1) / ((H - H1) / w1))
    R = random.Random(3); ph = [(R.uniform(2, 9), R.uniform(.05, .4), R.uniform(0, 6)) for _ in range(6)]
    def miss(f, u, y):
        n = sum(math.sin(a * u + b * y + p + f * 1.7) for a, b, p in ph) / 6
        return y < 3.5 + 7 * max(0, n + .1) or abs(u) > .965 - .10 * max(0, n) - (.05 if y > 60 else 0) or y > 97 + 3 * n or (f == 0 and y < 9 and abs(u) < .06) or (f == 3 and n > .34 and y < 40)
    yd = 11.8; zd = -hw(yd); P = {"floor": Skin(), "wall": Skin()}
    C, K = shell(hw, H, miss, (-.95, .95, yd - .1, yd + PH + .1), cell=4.2)
    A("core", K.part(), about="THE CORE, laid in sloping courses below and in level ones above the bend"); A("casing", C.part(), about="THE CASING of white Tura limestone: more of it is left here than on any other pyramid, cracked and settled, gone at the foot and along the corners")
    hx = .9; L = 74 * math.cos(math.radians(25.4)); ye = yd - 74 * math.sin(math.radians(25.4)); z1 = zd + 1.6 + L
    tunnel(P, (yd, zd - .05), (yd, zd + 1.6), hx); tunnel(P, (yd, zd + 1.6), (ye, z1), hx)
    room(P, 0, z1, z1 + 5.4, ye, 2.3, 6.0, 12.6, 5, [("n", 0, hx, ye, ye + PH), ("s", 0, .8, ye + 6.5, ye + 6.5 + PH)])
    zb = z1 + 5.4 + 1.6; yb = ye + 6.5; tunnel(P, (yb, z1 + 5.4), (yb, zb), .8)
    room(P, 0, zb, zb + 6.3, yb, 4.96, 2.4, 17.2, 14, [("n", 0, .8, yb, yb + PH)], ends=True)
    A("chambers", P["wall"].part(), about="INSIDE: the passage falls 74 m to a tall antechamber; a stair leads up to the burial chamber under its corbelled vault, 17 m high, the first ever tried over a room this size"); A("chamber floors", P["floor"].part(walked=True))
    n = 22; A("timber", {"type": "flight", "width": 1.0, "run": .22, "rise": r4(6.5 / n), "base": r4(ye), "top": r4(ye + 6.5), "landing": 0, "soffit": .1, "steep": True, "at": [at(-.5, 0, z1 + 5.4 - .22 * n, -Q)]}, about="the modern timber stair")
    stair(A, zd, yd, .62, about="the visitors' stair to the north entrance")
    ws = 26.4; hs = lambda y: max(.1, ws * (1 - y / 26.0)); zs = B + 55 + ws
    c2, k2 = shell(hs, 25.0, lambda f, u, y: not (y < 4 and math.sin(9 * u + f) > .3), None, cell=3.3, seed=8, cz=0)
    A("satellite core", k2.part(at=[at(0, 0, zs)]), about="THE SATELLITE PYRAMID, south of it, perhaps for the king's ka"); A("satellite casing", c2.part(at=[at(0, 0, zs)]))
    S.D.slabs("desert", [(-124, -124, 124, -92.0), (-124, 92.0, 124, 226), (-124, -92.0, -92.0, 92.0), (92.0, -92.0, 124, 92.0)], y=-.6, h=.6, about="the desert plateau of Dahshur", walked=True); S.D.first(["desert"])
    st = [f"desert {i}" for i in range(2, 5) if S.D.parts.get(f"desert {i}")]
    S.write("THE BENT PYRAMID of King Sneferu, Dahshur (c. 2600 BC), full size; north is -z. MEASURED (Wikipedia): base 188 m, 54 degrees up to 49 m and 43 above, 105 m high; the entrance 11.80 m up, its passage 74 m, the antechamber 12.60 m high, the burial chamber's corbelled roof 17.20 m; the satellite pyramid 52.80 m by 26. "
            "CHANGED: the passages stand 2 m high (1.05 m on site). ESTIMATED: where the casing is gone, the courses, the stairs. NOT BUILT: the upper chamber and its western passage, the causeway, the temples.",
            rules(["#c9b68f", "#bba77f", "#d6c5a1", "#9c8960"], ["#dccfb2", "#d0c2a3", "#e6dbc2", "#b5a685"], ["#cdbd9b", "#c0af8c", "#d9caab", "#a59471"], [{"parts": ["satellite core"], "pattern": "stone/ashlar", "palette": ["#c9b68f", "#bba77f", "#d6c5a1", "#9c8960"], "scale": 1.4}, {"parts": ["satellite casing"], "pattern": "stone/ashlar", "palette": ["#dccfb2", "#d0c2a3", "#e6dbc2", "#b5a685"]}, *([{"parts": st, "pattern": "stone/sand", "palette": "sandstone"}] if st else [])]),
            {"color": "#c9b68f", "accent": "#a8956c", "pat": "ashlar"}, era="2600 BC", region="Egypt", facts={"base": {"value": 188, "src": "Wikipedia"}, "height": {"value": 105, "src": "Wikipedia"}})


def red():
    S = Site("red-pyramid", "Red Pyramid"); A = S.D.add; B, H = 110.0, 104.0; hw = lambda y: max(.4, B * (1 - y / 104.4))
    R = random.Random(5); ph = [(R.uniform(2, 9), R.uniform(.05, .4), R.uniform(0, 6)) for _ in range(6)]
    def miss(f, u, y): n = sum(math.sin(a * u + b * y + p + f * 1.7) for a, b, p in ph) / 6; return not (f == 1 and y < 5 + 3 * n and n > .05)
    yd = 28.0; zd = -(hw(yd) - 1.3); P = {"floor": Skin(), "wall": Skin()}
    C, K = shell(hw, H, miss, (-.95, .95, yd - .1, yd + PH + .1), cell=4.6, seed=5)
    A("core", K.part(), about="THE CORE of reddish limestone, in level courses, from which it has its name"); A("casing", C.part(), about="what is left of the white casing, at the foot of the east side")
    hx = .9; z1 = zd + 1.5 + 28.0 / TAN(27); w, l = 3.65, 8.36
    tunnel(P, (yd, zd - .8), (yd, zd + 1.5), hx); tunnel(P, (yd, zd + 1.5), (0, z1), hx); zc = z1 + 7.4; tunnel(P, (0, z1), (0, zc), hx)
    room(P, 0, zc, zc + l, 0, w, 2.6, 12.3, 11, [("n", 0, hx, 0, PH), ("s", -.9, .75, 0, PH)])
    z2 = zc + l + 3.3; tunnel(P, (0, zc + l), (0, z2), .75, x=-.9); yu = 7.8
    room(P, 0, z2, z2 + l, 0, w, 2.6, 12.3, 11, [("n", -.9, .75, 0, PH), ("s", 0, .62, yu, yu + 1.9)])
    z3 = z2 + l + 7.0; tunnel(P, (yu, z2 + l), (yu, z3), .62, h=1.9)
    room(P, z3 + 2.09, -4.2, 4.15, yu, 4.18, 3.2, 14.7, 12, [("n", 0, .62, yu, yu + 1.9)], along="x")
    A("chambers", P["wall"].part(), about="INSIDE: 61 m down to two chambers under roofs that close in eleven steps, the second under the pyramid's very tip; the third, high above, was the king's"); A("chamber floors", P["floor"].part(walked=True))
    n = 19; run = .235; ze = z2 + l
    A("timber", {"type": "flight", "width": .95, "run": run, "rise": r4(3.9 / n), "base": 0, "top": 3.9, "landing": 0, "soffit": .1, "steep": True, "at": [at(1.7, 0, ze - 1.3, Q)]}, about="the visitors' stair up to the third chamber")
    zl = ze - 1.3 - n * run; A("timber landing", box(3.3, 1.3, .14, [at(0, 3.76, zl - .65)], walked=True))
    A("timber upper", {"type": "flight", "width": .95, "run": run, "rise": r4(3.9 / n), "base": 3.9, "top": yu, "landing": 0, "soffit": .1, "steep": True, "at": [at(-.45, 0, zl, -Q)]}); zt = zl + n * run
    A("timber head", box(1.3, r4(ze - zt + .06), .14, [at(0, yu - .14, (zt + ze) / 2 + .02)], walked=True)); A("timber posts", box(.16, .16, 3.8, [at(x, 0, zl - 1.2) for x in (-1.5, 1.5)] + [at(x, 0, zl - .1) for x in (-1.5, 1.5)])); A("timber high posts", box(.14, .14, yu - .1, [at(x, 0, ze - .4) for x in (-.55, .55)]))
    stair(A, zd - .7, yd, .60, about="the visitors' stair up the north face")
    S.D.slabs("desert", [(-140, -148, 140, -108.0), (-140, 108.0, 140, 140), (-140, -108.0, -108.0, 108.0), (108.0, -108.0, 140, 108.0)], y=-.6, h=.6, about="the desert plateau of Dahshur", walked=True); S.D.first(["desert"])
    S.D.slabs("under", [(-.95, zd, .95, z1)], y=-.62, h=.3)
    A("pyramidion", {"type": "roof", "form": "pyramid", "width": 1.57, "length": 1.57, "pitch": 54, "overhang": 0, "at": [at(16, 0, 116)]}, about="THE PYRAMIDION, put together again from its pieces, east of the pyramid on the real site")
    st = [f"desert {i}" for i in range(2, 5) if S.D.parts.get(f"desert {i}")]
    S.write("THE RED PYRAMID of King Sneferu, Dahshur (c. 2590 BC), full size, the first true pyramid; north is -z. MEASURED (Wikipedia): 220 m wide, 105 m high, 43 degrees; the passage 61 m long at 27 degrees; two chambers with roofs 12 m high in eleven steps, a third 15 m high entered high up in the second's south wall. CHANGED: the passages stand 2 m high (0.91 m on site). "
            "ESTIMATED: the chambers' plans, the entrance's height (28 m), the courses, the stairs. NOT BUILT: the mortuary temple's foundations.",
            rules(["#c39a72", "#b48a62", "#d1ab85", "#956f4b"], ["#dccfb2", "#d0c2a3", "#e6dbc2", "#b5a685"], ["#c6ab87", "#b89c78", "#d3ba98", "#97805e"], [{"parts": ["pyramidion"], "pattern": "stone/ashlar fine", "palette": "limestone"}, {"parts": ["timber landing", "timber upper", "timber head", "timber posts", "timber high posts"], "pattern": "timber/wood", "palette": "larch"}, *([{"parts": st, "pattern": "stone/sand", "palette": "sandstone"}] if st else [])]),
            {"color": "#c39a72", "accent": "#a27a54", "pat": "ashlar"}, era="2590 BC", region="Egypt", facts={"base": {"value": 220, "src": "Wikipedia"}, "height": {"value": 105, "src": "Wikipedia"}})


ALL = {"bent-pyramid": bent, "red-pyramid": red}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
