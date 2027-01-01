"""SEGOVIA'S HOUSES (segovia_site.py): a front per street with real recesses and windows, sgraffito fields between plain strips, balconies, hipped tile roofs; the
walls, floors and stairs of what one enters."""
from segovia_kit import *

POOL = {}
def pool(Y, role, name, m, f=SITE, about=None, **kw):
    """meshes of one role and name run together into a single part, each given in its own frame f"""
    M_ = POOL.setdefault((role, name), (M3(), about, kw))[0]; o = len(M_.V)
    for x, y, z in m.V: X, Z = f.pt(x, z); M_.V.append((X, y, Z))
    M_.F += [tuple(o + i for i in t) for t in m.F]
def drain(Y):
    for (role, name), (m, about, kw) in POOL.items(): Y.put(role, name, m, None, about, **kw)


SIGN = lambda P: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
def turned(P): return list(P) if SIGN(P) < 0 else list(P)[::-1]          # so that along(a, b) has the street at z > 0


def grown(P, e):
    """a convex outline (turned) with every side moved out by e (a number, or one a side)"""
    R = []; n = len(P); E = e if isinstance(e, list) else [e] * n
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = along(a, b), along(b, c); n1, n2 = (math.sin(u.yaw), math.cos(u.yaw)), (math.sin(v.yaw), math.cos(v.yaw)); D = n1[0] * n2[1] - n1[1] * n2[0]; p, q = E[i - 1], E[i]
        R.append((b[0] + (p * n2[1] - q * n1[1]) / D, b[1] + (q * n1[0] - p * n2[0]) / D) if abs(D) > 1e-3 else (b[0] + n1[0] * p, b[1] + n1[1] * p))
    return R


def shell(P, y0, y1, holes, edges=None):
    """the outside of a house between two heights: holes {edge: [(middle, width, foot, head, depth), ...]} with their reveals and backs"""
    m = M3()
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        if edges is not None and i not in edges: continue
        f = along(a, b); L = math.dist(a, b); H = [h for h in holes.get(i, []) if h[2] < y1 - .01 and h[3] > y0 + .01]
        def quad(*q):
            o = len(m.V); m.V += [(X, y, Z) for x, y, z in q for X, Z in [f.pt(x, z)]]; m.F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        ys = sorted({y0, y1, *[max(y0, h[2]) for h in H], *[min(y1, h[3]) for h in H]})
        for u, v in zip(ys, ys[1:]):
            x = 0
            for h in sorted(h for h in H if h[2] < v - .001 and h[3] > u + .001) + [(L + 1, 2, 0, 0, 0)]:
                e = h[0] - h[1] / 2
                if e - x > .001: quad((x, u, 0), (e, u, 0), (e, v, 0), (x, v, 0))
                x = h[0] + h[1] / 2
        for c, w, u, v, d in H:
            p, q = c - w / 2, c + w / 2; u, v = max(u, y0), min(v, y1)
            quad((p, u, 0), (p, u, -d), (p, v, -d), (p, v, 0)); quad((q, u, -d), (q, u, 0), (q, v, 0), (q, v, -d)); quad((p, v, -d), (q, v, -d), (q, v, 0), (p, v, 0)); quad((p, u, 0), (q, u, 0), (q, u, -d), (p, u, -d)); quad((p, u, -d), (q, u, -d), (q, v, -d), (p, v, -d))
    return m


def bar3(m, x0, x1, y0, y1, z0, z1, only=None):
    """a glazing bar: its front and its long sides (`only` 0 or 1: the lower or the higher of them, where the other lies against the wall)"""
    o = len(m.V); up = y1 - y0 > x1 - x0
    m.V += [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    m.F += [tuple(o + i for i in t) for t in ((0, 1, 2), (0, 2, 3), *(((4, 0, 3), (4, 3, 7), (1, 5, 6), (1, 6, 2)) if up else ((4, 5, 1), (4, 1, 0), (3, 2, 6), (3, 6, 7)))[2 * (only == 1):2 + 2 * (only != 0)])]


def window(Y, fr, x, y, w, h, z=-.2, kind="casement"):
    """a casement in its recess; `kind` shop: one pane and a rail; door: boarded leaves"""
    at = fr.place(x, y, z)
    def frame():
        m = M3(); t = .07; X = [(-w / 2, -w / 2 + t), (w / 2 - t, w / 2), (-.045, .045)] if kind != "shop" else [(-w / 2, -w / 2 + t), (w / 2 - t, w / 2)]
        for i, (a, b) in enumerate(X): bar3(m, a, b, 0, h, 0, .08, (1, 0, None)[i])
        for u in ((0, t), (h - t, h)) if kind != "shop" else ((0, .45), (h - .3, h)): bar3(m, -w / 2 + t, w / 2 - t, *u, 0, .06, 1 if u[0] == 0 else 0)
        return m
    def pane(): m = M3(); m.V = [(-w / 2, 0, .02), (w / 2, 0, .02), (w / 2, h, .02), (-w / 2, h, .02)]; m.F = [(0, 1, 2), (0, 2, 3)]; return m
    if kind == "door":
        def leaves():
            m = M3(); bar3(m, -w / 2, w / 2, 0, h, 0, .04)
            for s in (-1, 1):
                for a, b in ((.12, .36), (.42, .66), (.72, .95)): bar3(m, *sorted((s * w * .06, s * w * .44)), h * a, h * b, .04, .07)
            return m
        Y.share("street door", "street doors", (w, h), leaves, at); return
    Y.share("window frame", f"{kind} frames", (w, h), frame, at); Y.share("window glass", f"{kind} panes", (w, h), pane, at)


def balcony(Y, fr, x, y, w, d=.5):
    def slab(): return M3().block(-w / 2, w / 2, -.05, d, -.12, 0)
    def rail():
        m = M3(); bar = lambda px, pz: m.rings([[(px + .013 * math.cos(2.1 * i + .5), yy, pz + .013 * math.sin(2.1 * i + .5)) for i in range(3)] for yy in (0, .93)], caps=False)
        for yy in (.06, .92): m.bar([(-w / 2 + .045, yy, 0), (-w / 2 + .045, yy, d - .035), (w / 2 - .045, yy, d - .035), (w / 2 - .045, yy, 0)], [(-.018, 0), (.018, 0), (0, .035)])
        n = round((w - .1) / .25); [bar(-w / 2 + .05 + (w - .1) * i / n, d - .035) for i in range(n + 1)]; [bar(s * (w / 2 - .045), (d - .05) / round((d - .05) / .2) * j) for s in (-1, 1) for j in range(1, round((d - .05) / .2))]; return m
    Y.share("granite trim", "balcony slabs", (w, d), slab, fr.place(x, y, 0)); Y.share("iron", "balcony rails", (w, d), rail, fr.place(x, y, 0))


def hip(P, y, pitch=.42, over=.55, t=.12):
    """a hipped roof over a convex outline: each side's slope is the part of the plan nearest to that side"""
    E = grown(P, over); n = len(E); pl = []; m = M3(); lines = {}
    for a, b in zip(E, E[1:] + E[:1]): f = along(a, b); pl.append((math.sin(f.yaw), math.cos(f.yaw), a))
    dist_ = lambda k, p: -((p[0] - pl[k][2][0]) * pl[k][0] + (p[1] - pl[k][2][1]) * pl[k][1])
    for i in range(n):
        Q = list(E)
        for j in range(n):
            if j == i: continue
            s = lambda p: dist_(j, p) - dist_(i, p); R = []
            for p, q in zip(Q, Q[1:] + Q[:1]):
                u, v = s(p), s(q)
                if u >= -1e-7: R.append(p)
                if u * v < 0 and abs(u) > 1e-7 and abs(v) > 1e-7: k = u / (u - v); R.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
            Q = R
        Q = [p for k, p in enumerate(Q) if math.dist(p, Q[k - 1]) > .02]
        if len(Q) < 3: continue
        V = [(p[0], y + max(0, dist_(i, p)) * pitch, p[1]) for p in Q]; o = len(m.V); m.V += V; m.F += [tuple(o + k for k in T) for T in ears(Q)]
        for u, v in zip(V, V[1:] + V[:1]):
            if u[1] + v[1] - 2 * y > .05: lines[tuple(sorted((tuple(round(c, 1) for c in u), tuple(round(c, 1) for c in v))))] = (u, v)
    o = len(m.V); m.V += [(p[0], y, p[1]) for p in E] + [(p[0], y - t, p[1]) for p in E]
    for i in range(n): j = (i + 1) % n; m.F += [(o + i, o + n + i, o + n + j), (o + i, o + n + j, o + j)]
    m.F += [tuple(o + n + k for k in T[::-1]) for T in ears(E)]
    r = M3()
    for u, v in lines.values(): r.beam((u[0], u[1] + .02, u[2]), (v[0], v[1] + .02, v[2]), .24, .12)
    return m, r


def inner(P, T, pitch, e, lo, hi):
    """what fills a house nobody enters: a solid up into its roof, and decks under it where the ground slopes (no hollow that a check would take for a room)"""
    m = M3(); y = lo + 1.6
    while y < hi + .2: f = flat(grown(P, [-v for v in e]), y - .02, y); o = len(m.V); m.V += f.V; m.F += [tuple(o + i for i in t) for t in f.F]; y += 1.7
    f = hip(P, T, pitch, [-v for v in e], T - y)[0]; o = len(m.V); m.V += f.V; m.F += [tuple(o + i for i in t) for t in f.F]; return m


def house(Y, g, name, P, storeys, skin, base="granite wall", y=None, party=(), arcade=(), bay=2.7, ground="shop", balconies=True, trim="granite trim", pitch=.42, plain=False, seed=0, only=None, cut=()):
    """a closed house: `storeys` heights from the street up; `party` sides without openings, `arcade` sides whose ground floor stands open behind granite posts"""
    P = turned(P); q = random.Random(seed or len(name) * 7); n = len(P); foot = min(g(*p) for p in P) - .4; y = y if y is not None else sum(g(*p) for p in P) / n; lev = [y]
    for h in storeys: lev.append(lev[-1] + h)
    holes = {}; mid = lambda i: ((P[i][0] + P[(i + 1) % n][0]) / 2, (P[i][1] + P[(i + 1) % n][1]) / 2)
    side = lambda pts: {min(range(n), key=lambda i: math.dist(mid(i), p)) for p in pts}; party, arcade = side(party), side(arcade)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; L = math.dist(a, b); f = along(a, b)
        if i in party or L < 2.4: continue
        k = max(1, round((L - .8) / bay)); H = holes[i] = []; X = [L * (j + .5) / k for j in range(k)] if k < 3 else [.4 + (L - .8) * (j + .5) / k for j in range(k)]; door = q.randrange(k)
        for j, x in enumerate(X):
            gy = g(*f.pt(x, .6)); top = lev[1] - .55
            if top - gy > 2.3:
                if i in arcade: H.append((x, L / k - .62, gy - .3, lev[1] - .5, 1.7)); w = L / k - 1.0; window(Y, f, x, gy, w, 2.7, -1.68, "shop" if j % 3 else "door")
                elif j == door: H.append((x, 1.3, gy - .02, min(gy + 2.5, top), .24)); window(Y, f, x, gy - .02, 1.3, r4(min(gy + 2.5, top) - gy + .02), -.24, "door")
                elif ground == "shop" and top - gy > 2.6: H.append((x, 1.7, gy + .3, gy + 2.6, .2)); window(Y, f, x, gy + .3, 1.7, 2.3, -.2, "shop")
                elif top - gy > 2.5: H.append((x, .95, gy + 1.0, gy + 2.2, .2)); window(Y, f, x, gy + 1.0, .95, 1.2)
            for s in range(1, len(storeys)):
                u = lev[s]; last = s == len(storeys) - 1; bal = balconies and not (last and len(storeys) > 3) and (j + s) % 2 == 0
                if u - gy < 1.2 and not bal: continue
                w, lo, hi = 1.0, u + (.04 if bal else .85), u + min(2.25, storeys[s] - .5)
                if lo < gy + .3: continue
                H.append((x, w, lo, hi, .2)); window(Y, f, x, lo, w, r4(hi - lo))
                if bal: balcony(Y, f, x, u + .04, 1.7)
    B = lev[1] - .12; T = lev[-1]; nm = f"houses {base}"
    pool(Y, base, "house bases", shell(P, foot, B, holes)); pool(Y, "granite trim", "house string courses", band_(P, B, .24, .07))
    # the field in its frame of plain plaster: a strip up every corner and round the openings
    pool(Y, skin, f"fronts {skin}", shell(P, B, T, holes))
    if not plain:
        st = M3()
        for i, H in holes.items():
            a, b = P[i], P[(i + 1) % n]; f = along(a, b); L = math.dist(a, b)
            def strip_(x0, x1, y0, y1):
                o = len(st.V); st.V += [(X, yy, Z) for z in (.02,) for x, yy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)) for X, Z in [f.pt(x, z)]]; st.F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
            strip_(0, .3, B + .24, T - .28); strip_(L - .3, L, B + .24, T - .28)
            for c, w, u, v, d in H:
                if v < B: continue
                strip_(c - w / 2 - .16, c - w / 2, u, v + .16); strip_(c + w / 2, c + w / 2 + .16, u, v + .16); strip_(c - w / 2, c + w / 2, v, v + .16)
        for s in lev[2:-1]: pool(Y, "plaster strip", "house plaster bands", band_(P, s - .16, .18, .035))
        pool(Y, "plaster strip", "house plaster strips", st)
    pool(Y, trim, "eaves mouldings", band_(P, T - .28, .28, .16, .05))
    pool(Y, "soot", "dark insides of the closed houses", inner(P, T - (.35 if arcade else 0), pitch - (.12 if arcade else .02), [1.72 if i in arcade else .27 for i in range(n)], foot + .4, max(g(*p) for p in P)))
    r, l = hip(P, T, pitch); pool(Y, "roof tiles", "house roofs", r); pool(Y, "ridge tiles", "house ridges", l)
    for k in range(1 + (n > 4)):
        c = [sum(p[j] for p in P) / n for j in (0, 1)]; a = P[(k * 2 + seed) % n]; x, z = (c[0] * .55 + a[0] * .45, c[1] * .55 + a[1] * .45); at = Frame(x, z, along(P[0], P[1]).yaw).place(0, T - .1, 0)
        h = max(1.2, min(4, min(line_dist((x, z), [u, v]) for u, v in zip(P, P[1:] + P[:1])) * pitch + 1.3)); h = round(h * 2) / 2; Y.share("chimney", "chimneys", h, lambda h=h: M3().box(0, 0, .9, .55, 0, h).box(0, 0, 1.05, .7, h, h + .12).box(-.2, 0, .2, .3, h + .12, h + .4).box(.2, 0, .2, .3, h + .12, h + .4), at)
    return P, lev


def band_(P, y, h, e, e0=None):
    """a course round an outline, e out (`e0` at its foot)"""
    o = grown(P, e); o0 = grown(P, e if e0 is None else e0); return M3().rings([[(x, yy, z) for x, z in Q] for Q, yy in ((P, y), (o0, y), (o, y + h), (P, y + h))], caps=False)


# ---- what one enters ------------------------------------------------------------------------------------------------
def walls(Y, role, name, P, t, y0, y1, holes=None, edges=None, inset=0):
    """walls `t` thick inside a turned outline, mitred at its corners; holes {edge: [(middle, width, foot, head)]}; `inset` lines them inside"""
    P = grown(P, -inset) if inset else P; n = len(P); I = grown(P, -t); holes = holes or {}
    for i in range(n):
        if edges is not None and i not in edges: continue
        a, b = P[i], P[(i + 1) % n]; f = along(a, b); L = math.dist(a, b); m0, m1 = f.inv(*I[i])[0], L - f.inv(*I[(i + 1) % n])[0]; S = Solid(); S.add(0, L, -t, 0, y0, y1); sh = f.inv(*along(*[grown(P, inset)[k] if inset else P[k] for k in (i, (i + 1) % n)]).pt(0, 0))[0]
        for c, w, u, v in holes.get(i, []):
            if u < y1 and v > y0: S.cut(c + sh - w / 2, c + sh + w / 2, -t - .1, .1, max(u, y0), min(v, y1))
        d = S.part(); V = d["verts"]
        for k in range(0, len(V), 3):
            if V[k] < 1e-6: V[k] = m0 * -V[k + 2] / t
            elif V[k] > L - .0011: V[k] = L - m1 * -V[k + 2] / t
        Y.put(role, name, d, [f.place()])


def steps(Y, role, name, fr, x, z, yaw, w, y0, n, rise, run, foot=None, soffit=None, about=None):
    """a stair rising along its own +x from (x, z), `foot` below its first step solid down to that depth, or a slab `soffit` thick"""
    top, bot = [], []
    for i in range(n):
        for u in (i, i + 1): top.append((u * run, (i + 1) * rise)); bot.append((u * run, -foot if foot is not None else max(0, (u - 1) * rise - soffit + .0) if u else 0))
    top = [p for p in top]; m = M3().strip(top, bot, -w / 2, w / 2); return Y.put(role, name, m, [fr.place(x, y0, z, yaw)], about, walked=True)


FONT = {k: v.split() for k, v in zip("PACDEHILMNOQRSTUVXG", ("0a ab bd dc", "08 89 cd", "ba a0 09", "0a a8 8d d5 50", "ba a0 09 cd", "0a 9b cd", "58", "a0 09", "0a ae eb b9", "0a a9 9b", "0a ab b9 90", "0a ab b9 90 e9", "0a ab bd dc e9", "09 9d dc ca ab", "ab 85", "a0 09 9b", "a5 5b", "0b a9", "ba a0 09 9d de"))}
PT = {"0": (0, 0), "9": (1, 0), "a": (0, 1), "b": (1, 1), "5": (.5, 0), "8": (.5, 1), "c": (0, .5), "d": (1, .5), "e": (.5, .5)}
def lettering(text, h, w=.62, gap=.3, t=.13):
    """capitals as flat strokes, their middle at x = 0, foot at y = 0"""
    m = M3(); x = 0; adv = h * (w + gap)
    for ch in text:
        for s in FONT.get(ch, ()):
            for a, b in zip(s, s[1:]):
                (u0, v0), (u1, v1) = PT[a], PT[b]; p, q = (x + u0 * w * h, v0 * h), (x + u1 * w * h, v1 * h); L = math.dist(p, q); nx, ny = -(q[1] - p[1]) / L * t * h / 2, (q[0] - p[0]) / L * t * h / 2
                o = len(m.V); m.V += [(p[0] - nx, p[1] - ny, 0), (q[0] - nx, q[1] - ny, 0), (q[0] + nx, q[1] + ny, 0), (p[0] + nx, p[1] + ny, 0)]; m.F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        x += adv if ch != " " else adv * .6
    c = (x - gap * h) / 2; m.V = [(a - c, b, z) for a, b, z in m.V]; return m
