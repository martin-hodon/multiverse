"""PENA PALACE, Sintra, on foot (assets/architecture/pena-palace.json), 2026-12-25.

    python3 tools/archgen/pena_palace.py

The palace of Ferdinand II and Wilhelm Ludwig von Eschwege, 1838-54 and on to 1885, round the Hieronymite monastery of 1503-11. x runs along the New Palace
(about N 28 E), +z towards the approach (about ESE), metres; y = 0 the terrace of the Triton arch. The plan is laid after the measured plans of the three
floors and the site printed 1:1000 in a University of Porto thesis on the palace (repositorio-aberto.up.pt 10216/172279, fig. 39), checked against the outlines
of OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0; osm/pena-palace.json); heights are scaled from photographs.

    pena_kit    walls as faces on both sides of their thickness, openings bored through, mouldings, crests
    this file   the masses, the rooms' walls, floors, doors, windows and stairs; the ornament of the fronts
    pena_rooms  vaults, stucco, furniture        pena_site  gate, ramp, walls, hill, trees        pena_paint  tiles, papers, finishes, the files
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pena_kit import *

Y = Yard(); W = Walls(Y); N = Frame()
M = Frame(29, 18, .5061)            # (the monastery: a along its front, b < 0 back from it)
C = Frame(23, -30.5, -.4724)        # (the chapel and the clock tower: c along its axis, d across)
G, B, A, TOP = 0.0, 3.5, 7.0, 12.4  # (ground, mezzanine, noble floor, the roofs)
TW, TT, T1 = (-33.5, -8.6), (-30.2, -17.0), (-2.75, -3.9)      # (great tower, its stair turret, the stair in the Triton's left turret)
MARK = {"stairs": [], "interiors": []}
rect = lambda fr, x0, x1, z0, z1: [fr.pt(x0, z0), fr.pt(x1, z0), fr.pt(x1, z1), fr.pt(x0, z1)]
polar = lambda c, r, deg: (c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg)))
gon = lambda c, r, n, side: [polar(c, r, side + 360 / n * (i + .5)) for i in range(n)]      # (a side's middle at `side` degrees)


# ---- windows and doors -----------------------------------------------------------------------------------------------
def outline_band(m, P, w, d, z=0.0, closed=False):
    """a flat band w wide standing d proud round an outline"""
    q = offset(P, -w if not closed else w * (1 if area(P) > 0 else 1), closed)
    S = [[(p[0], p[1], z - .06), (p[0], p[1], z + d), (o[0], o[1], z + d * .8), (o[0], o[1], z - .06)] for p, o in zip(P, q)]; k0 = len(m.V); n = len(S); m.V += [v for s in S for v in s]
    ax, ay = P[1][0] - P[0][0], P[1][1] - P[0][1]; side = ax * (q[0][1] - P[0][1]) - ay * (q[0][0] - P[0][0])      # (the back, against the wall, is left out)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for c in range(3): a, b, e, f = (k0 + 4 * i + c, k0 + 4 * i + c + 1, k0 + 4 * j + c + 1, k0 + 4 * j + c); m.F += [(a, b, e), (a, e, f)] if side < 0 else [(a, e, b), (a, f, e)]
    if not closed:
        for i, fl in ((0, 0), (n - 1, 1)): a = k0 + 4 * i; T = [(a, a + 2, a + 1), (a, a + 3, a + 2)]; m.F += T if (side < 0) != bool(fl) else [t[::-1] for t in T]
    return m


def blind(x, z, d, w, sill, h, prof="semi", dress=None):
    """a window whose room is not shown: its sash before a dark ground, on the wall's face"""
    o = Op((x, z), d, w, sill, sill + h, prof); o.t0, o.t1 = -.3, .3; o.place = lambda t, y=0, turn=0: SITE.place(o.pt(0, t - .3)[0], y, o.pt(0, t - .3)[1], o.yaw() + turn)
    sash()(Y, o); (dress or HOOD)(Y, o); at = Y.shared[("sash", "window sashes", (r4(w), r4(h), prof, "cross"))][1]; p = o.pt(0, .035); at[-1] = SITE.place(p[0], sill, p[1], o.yaw())
    p = o.pt(0, .02); Y.shared[("glass", "window panes", (r4(w), r4(h), prof))][1][-1] = SITE.place(p[0], sill, p[1], o.yaw())


def rel(o): return [(u, y - o.sill) for u, y in o.line]


def sash(style="cross"):
    def hook(Y, o):
        P = rel(o); w, h = o.w, o.spring - o.sill; key = (r4(w), r4(h), o.prof, style); at = o.place(o.t1 - .26, o.sill)
        def frame():
            m = M3()
            if o.prof == "round":
                q = [(u * .86, o.spring - o.sill + (y - o.spring + o.sill) * .86) for u, y in P]; m.rings([[(p[0], p[1], -.03), (p[0], p[1], .03), (i[0], i[1], .03), (i[0], i[1], -.03)] for p, i in zip(P, q)], loop=True)
                for k in range(3): a = PI * k / 3; m.beam((-w * .45 * math.cos(a), h - w * .45 * math.sin(a), 0), (w * .45 * math.cos(a), h + w * .45 * math.sin(a), 0), .04, .04)
                return m
            t = .07; top = max(y for _, y in P); s = lambda p: (p[0] * (1 - 2 * t / w), t + (p[1] - t) * (1 - t / top) if p[1] > .01 else t)
            m.rings([[(p[0], p[1], -.035), (p[0], p[1], .035), (s(p)[0], s(p)[1], .035), (s(p)[0], s(p)[1], -.035)] for p in P], loop=True)
            m.block(-.035, .035, -.03, .03, t, h); m.block(-w / 2 + t, w / 2 - t, -.035, .035, h - .04, h + .04)
            if style == "lattice":
                n = max(2, round(w / .3)); k = max(2, round(h / .34))
                for s_ in (-1, 1):
                    for i in range(-k, n):
                        a, b = [(-w / 2 + w * (i + j) / n, h * j / k) for j in (max(0, -i), min(k, n - i))]
                        if math.dist(a, b) > .15: m.beam((s_ * a[0], a[1], 0), (s_ * b[0], b[1], 0), .018, .022)
            else:
                for i in range(1, max(2, round(h / .8))): y = h * i / max(2, round(h / .8)); m.block(-w / 2 + t, w / 2 - t, -.015, .015, y - .015, y + .015)
            if top > h + .2:
                for a in (.25, .5, .75): m.beam((0, h, 0), (-w * .47 * math.cos(PI * a), h + (top - h) * .97 * math.sin(PI * a), 0), .025, .025)
            return m
        def pane():
            b = Buf()
            for n in ((0, 0, 1), (0, 0, -1)): b.poly([(u, y, 0) for u, y in P], n)
            return b
        class K:      # (glass: a kind of its own)
            def __init__(s): s.V, s.b = [1], pane()
            def part(s, **kw): return s.b.part(kind="glass", **kw)
        Y.share("sash", "window sashes", key, frame, at); Y.share("stained glass" if o.kw.get("stained") else "glass", "stained windows" if o.kw.get("stained") else "window panes", key[:3], K, o.place(o.t1 - .26, o.sill))
    return hook


def surround(kind="plain", role="stone trim", w=.2, d=.09):
    """the carved frame round an opening outside: a flat band and its sill; `hood` a label over it on stops, `beads` balls along it"""
    def hook(Y, o):
        P = rel(o); key = (r4(o.w), r4(o.spring - o.sill), o.prof, kind, w); at = o.place(o.t1, o.sill); door = o.kw.get("floor") is not None
        def make():
            m = M3(); ring = o.prof == "round"; R = P if ring else P
            outline_band(m, R, w, d, closed=ring)
            if not door and not ring: m.block(-o.w / 2 - w - .06, o.w / 2 + w + .06, -.06, d + .07, -.16, 0)
            top = max(y for _, y in P)
            if "hood" in kind:
                q = [p for p in offset(P, -w - .02, False) if p[1] > o.spring - o.sill - .02]; q = [(q[0][0], q[0][1] - .22)] + q + [(q[-1][0], q[-1][1] - .22)]
                outline_band(m, q, .13, d + .13)
                for s in (-1, 1): knob(m, (s * (o.w / 2 + w + .09), o.spring - o.sill - .3, d - .02), .13, 2, 6)
                m.rings([[(k * .16, top + w + .1 + v, z) for k, v in ((-1, 0), (1, 0), (.35, .16), (0, .34), (-.35, .16))] for z in (-.02, d + .1)])
            if "beads" in kind:
                L = offset(P, -w * .5, False); acc = 0; nxt = .1
                for a, b in zip(L, L[1:]):
                    s = math.dist(a, b)
                    while nxt <= acc + s: t = (nxt - acc) / s; knob(m, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, d), .06); nxt += .22
                    acc += s
            if "bracket" in kind:
                m.rings([[(x * k, y, z) for x, z in ((-o.w / 2 - .1, -.05), (o.w / 2 + .1, -.05), (o.w / 2 + .1, d + .05), (-o.w / 2 - .1, d + .05))] for y, k in ((-.16, 1), (-.4, .8), (-.62, .3), (-.72, .05))])
            return m
        Y.share(role, f"{'door' if door else 'window'} surrounds {kind}".strip(), key, make, at)
    return hook


def casing(role="door case", w=.13, d=.05, both=True):
    def hook(Y, o):
        P = rel(o); key = (r4(o.w), r4(o.spring - o.sill), o.prof, w)
        for t, turn in ((o.t1, 0), (o.t0, PI)) if both else ((o.t0, PI),): Y.share(role, "door casings", key, lambda: outline_band(M3(), P, w, d), o.place(t, o.sill, turn))
    return hook


HOOD, PLAIN, BEAD = surround("hood"), surround(), surround("hood beads bracket")


def window(fr, x, z, d, w, sill, h, prof="semi", style="cross", dress=HOOD, reach=(2.2, 2.2), **kw):
    """h: the height to the springing"""
    c, s = math.cos(fr.yaw), math.sin(fr.yaw); D = (d[0] * c + d[1] * s, -d[0] * s + d[1] * c); return W.op(fr.pt(x, z), D, w, sill, sill + h, prof, reach, dress=[sash(style)] + ([dress] if dress else []), **kw)


def door(fr, x, z, d, w, floor, h, prof="flat", leaf="inner", dress=None, reach=(1.6, 1.6), **kw):
    c, s = math.cos(fr.yaw), math.sin(fr.yaw); D = (d[0] * c + d[1] * s, -d[0] * s + d[1] * c)
    return W.op(fr.pt(x, z), D, w, floor, floor + h, prof, reach, floor=floor, dress=[casing()] if dress is None else dress, **({"door": leaf} if leaf else {}), **kw)


# ---- rooms and masses ------------------------------------------------------------------------------------------------
ROOMS = {}
CEIL = {"Great Hall": "ceiling hall", **{n: "ceiling lattice" for n in ("Queen's bedroom", "Queen's cabinet", "Triton room", "tea room")}, **{n: "ceiling rosette" for n in ("waiting room", "Indian room", "tower drawing room")}, "reposteiro gallery": "ceiling lattice"}


def flat(role, name, P, y, up=True, holes=(), **kw): b = Buf(); b.flat(P, y, up, holes); Y.put(role, name, b, **({"walked": True} if up else {}), **kw)


def slab(name, P, y0, y1, role="core", holes=()):
    if role in ("core", "roof flat", "roof walk") and name not in ("telegraph bed", "passage bed"): P, holes = offset(P, -.03), [offset(list(h), .03) for h in holes]      # (its edges a little behind the walls' faces)
    b = Buf(); b.flat(P, y1, True, holes); b.flat(P, y0, False, holes)
    for R, s in [(P, 1)] + [(list(h), -1) for h in holes]:
        sg = (1 if area(R) > 0 else -1) * s
        for p, q in zip(R, R[1:] + R[:1]): b.poly([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], ((q[1] - p[1]) * sg, 0, -(q[0] - p[0]) * sg))
    Y.put(role, name, b, kind="wall")


def room(name, P, y, h, wall, floor, dado=None, ceil="ceiling plain", skip=(), roles={}, holes=(), cornice=True, frieze=None, skirt=True, closed=True):
    """a room: its walls (over a dado (role, height)), floor, ceiling, cornice"""
    bands = ([(y + dado[1], dado[0])] if dado else []) + ([(y + h - frieze[1], wall)] if frieze else [])
    W.ring(P, y, y + h, frieze[0] if frieze else wall, out=False, bands=bands, skip=skip, roles=roles, closed=closed); ROOMS[name] = (P, y, h)
    if floor: flat(floor, f"{name} floor", P, y, holes=holes)
    ceil = CEIL.get(name, ceil)
    if ceil: flat(ceil, f"{name} ceiling", P, y + h, up=False)
    if cornice: moulding(Y, "stucco trim", "room cornices", P, [(0, -.3), (.06, -.26), (.09, -.14), (.2, -.06), (.22, 0), (0, 0)], y + h, out=-1)
    if dado: moulding(Y, "dado rail", "dado rails", P, [(0, -.03), (.035, -.02), (.035, .03), (0, .04)], y + dado[1], out=-1) if skirt == "rail" else None
    if dado and len(P) < 7 and dado[0] != "wood dado":      # (tiles end at a plain border in the corners, no figure cut by the turn)
        k = .16 if name == "chapel" else .06
        for i, v in enumerate(P):
            q = v
            for o in (P[i - 1], P[(i + 1) % len(P)]): d = math.dist(o, v); q = (q[0] + (o[0] - v[0]) / d * k / 2, q[1] + (o[1] - v[1]) / d * k / 2)
            o = P[(i + 1) % len(P)]; Y.share("dado rail", "corner borders of the tiles", (k, dado[1]), lambda k=k: M3().block(-k / 2, k / 2, -k / 2, k / 2, 0, dado[1]), SITE.place(q[0], y, q[1], -math.atan2(o[1] - v[1], o[0] - v[0])))


def merlon(w, h=.75, t=.34, kind="step"):
    """the palace's battlements: `step` with a pointed coping, `horn` swept to a point"""
    m = M3(); k = w * .31
    if kind == "horn": O = [(-k, 0), (k, 0), (k * 1.15, h * .35), (k * .5, h * .55), (k * .62, h * .72), (0, h), (-k * .62, h * .72), (-k * .5, h * .55), (-k * 1.15, h * .35)]; return m.rings([[(u, y, z) for u, y in O] for z in (-t / 2, t / 2)])
    m.block(-k, k, -t / 2, t / 2, 0, h * .72); return m.rings([[(x, h * y, z) for x, z in ((-a, -b), (a, -b), (a, b), (-a, b))] for y, a, b in ((.72, k * 1.12, t * .6), (.8, k * 1.12, t * .6), (1, k * .5, t * .12))])


def corbels(w, h=.55, d=.16, drop=True):
    """a unit of the pendant arches under a parapet: its face, its soffit and the drop between two arches"""
    b = Buf(); k = w * .36; L = [(-w / 2, -h), (-k, -h), (-k * .5, -h * .42), (k * .5, -h * .42), (k, -h), (w / 2, -h)]
    for (u0, v0), (u1, v1) in zip(L, L[1:]): b.poly([(u0, 0, d), (u1, 0, d), (u1, v1, d), (u0, v0, d)], (0, 0, 1)); None if drop and v0 == v1 == -h else b.poly([(u0, v0, 0), (u1, v1, 0), (u1, v1, d), (u0, v0, d)], (v1 - v0, -(u1 - u0), 0))
    e = d + .07; H = w / 2
    for P, n in (([(-H, 0, 0), (H, 0, 0), (H, 0, e), (-H, 0, e)], (0, -1, 0)), ([(-H, .13, 0), (H, .13, 0), (H, .13, e), (-H, .13, e)], (0, 1, 0)), ([(-H, 0, e), (H, 0, e), (H, .13, e), (-H, .13, e)], (0, 0, 1))): b.poly(P, n)
    if drop:
        R = [[(H + a * r, y, d * .5 + c * r) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, r in ((-h + .02, .1), (-h - .24, .012))]
        for P, Q in zip(R, R[1:]):
            for i, n in enumerate(((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))): None if i == 0 else b.poly([P[i], P[(i + 1) % 4], Q[(i + 1) % 4], Q[i]], n)
    b.V = b.V; return b


def pierced(w, h=.95, t=.16):
    """a unit of the pierced parapet: a frame round a knot of rings"""
    m = M3(); r = min(w * .4, h * .3); y = h * .5
    m.block(-w / 2, w / 2, -t / 2, t / 2, 0, h * .14); m.block(-w / 2, w / 2, -t * .75, t * .75, h * .87, h); m.block(-w / 2, -w / 2 + .1, -t / 2, t / 2, h * .14, h * .87)
    P = [(r * math.cos(2 * PI * i / 8), y + r * math.sin(2 * PI * i / 8)) for i in range(8)]; Q = [(p * .68, y + (q - y) * .68) for p, q in P]
    m.rings([[(p[0], p[1], -.05), (p[0], p[1], .05), (q[0], q[1], .05), (q[0], q[1], -.05)] for p, q in zip(P, Q)], loop=True)
    for i in range(5): a = 2 * PI * i / 5 + .3; m.beam((0, y, 0), (r * .72 * math.cos(a), y + r * .72 * math.sin(a), 0), .07, .06)
    for s in (-1, 1): m.block(s * w / 2 - .04 if s < 0 else r * .96, -r * .96 if s < 0 else w / 2 + .04, -.05, .05, y - .05, y + .05)
    m.block(-.05, .05, -.05, .05, h * .14, y - r * .96); m.block(-.05, .05, -.05, .05, y + r * .96, h * .87); return m


def parapet(P, y, wall="stone trim", h=.8, t=.4, closed=True, crest_=("step", .75, 1.1), corbel=True, skip_in=False, out=1, name="parapets"):
    """a parapet on corbels standing on a wall's head, its merlons on top; seen from inside too"""
    s = out; b = Buf(); O, I = offset(P, .16 * s, closed), offset(P, (.16 - t) * s, closed); n = len(P); sg = (1 if area(P) > 0 else -1) if closed else 1
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; d = (P[j][0] - P[i][0], P[j][1] - P[i][1]); nn = (d[1] * sg * s, 0, -d[0] * sg * s); no = tuple(-v for v in nn)
        q = lambda R, y0, y1: [(R[i][0], y0, R[i][1]), (R[j][0], y0, R[j][1]), (R[j][0], y1, R[j][1]), (R[i][0], y1, R[i][1])]
        b.poly(q(O, y, y + h), nn); b.poly(q(I, y - .02, y + h), no); b.poly([(R[k][0], y + h, R[k][1]) for R, k in ((O, i), (O, j), (I, j), (I, i))], (0, 1, 0))
    if not closed:
        for k, d in ((0, -1), (n - 1, 1)): b.poly([(O[k][0], y, O[k][1]), (I[k][0], y, I[k][1]), (I[k][0], y + h, I[k][1]), (O[k][0], y + h, O[k][1])], None)
    Y.put(wall, name, b, kind="wall")
    if corbel: crest(Y, "stone trim", "corbel tables", offset(P, .02 * s, closed), y, corbel if isinstance(corbel, float) else .72, corbels, closed, out=s)
    if crest_:
        k, hh, step = crest_
        if k == "pierced": crest(Y, "pierced", "pierced parapets", offset(P, (.16 - t / 2) * s, closed), y + h, step, pierced, closed, out=s)
        else: crest(Y, "stone trim", f"merlons {k}", offset(P, (.16 - t / 2) * s, closed), y + h - .02, step, lambda w: merlon(w, hh, t * .85, k), closed, out=s)


CABLE = [(.02, -.09), (.1, -.09), (.14, 0), (.1, .09), (.02, .09)]


def cable(P, y, closed=True, role="stone trim", r=.09, step=.42):
    """the rope moulding between the storeys: a bar twisted in short turns"""
    m = M3(); Q = offset(P, r * .6, closed); Q = Q + Q[:1] if closed else Q
    for a, b in zip(Q, Q[1:]):
        L = math.dist(a, b)
        if L < .1: continue
        k = max(1, round(L / step)); path = [(a[0] + (b[0] - a[0]) * i / k, y, a[1] + (b[1] - a[1]) * i / k) for i in range(k + 1)]
        tube(m, path, r, 5, twist=PI / 3 / step * .9, lobes=2, depth=.22)
    Y.put(role, "rope mouldings", m)


# ==== THE NEW PALACE ==================================================================================================
def inside(p, P):
    r = False
    for a, b in zip(P, P[1:] + P[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: r = not r
    return r


def hidden(P, *masses):
    """the edges of a contour that lie wholly inside other masses"""
    return [i for i, (p, q) in enumerate(zip(P, P[1:] + P[:1])) if any(all(inside((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t), R) for t in (.02, .5, .98)) for R in masses)]


def split(P, *masses):
    """a contour cut where it enters other masses: its points, and the edges that lie inside one"""
    Q, H = [], []; dark = lambda p, q, t: any(inside((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t), R) for R in masses)
    for p, q in zip(P, P[1:] + P[:1]):
        n = 60; d = [dark(p, q, (i + .5) / n) for i in range(n)]; t0 = 0
        for i in range(1, n + 1):
            if i == n or d[i] != d[t0]:
                if d[t0]: H.append(len(Q))
                Q.append((p[0] + (q[0] - p[0]) * t0 / n, p[1] + (q[1] - p[1]) * t0 / n)); t0 = i
    return Q, H


def clear(P, *masses):
    """the longest run of a contour outside other masses, as an open line"""
    Q, H = split(P, *masses); n = len(Q); best = []
    if not H: return Q + Q[:1]
    for h in H:
        L, i = [Q[(h + 1) % n]], (h + 1) % n
        while i not in H: i = (i + 1) % n; L.append(Q[i])
        if sum(map(math.dist, L, L[1:])) > sum(map(math.dist, best, best[1:])): best = L
    return best


def helix(name, c, r0, r1, runs, role="stair stone", th=.3):
    """a winding stair: runs (from, to (degrees), y0, y1, risers); a run of no risers is a landing"""
    b = Buf(); p = lambda r, a, y: (lambda q: (q[0], y, q[1]))(polar(c, r, a)); last = None
    for a0, a1, y0, y1, n in runs:
        k = n or max(1, round(abs(a1 - a0) / 20)); up = (y1 - y0) / n if n else 0; s = 1 if a1 > a0 else -1
        for i in range(k):
            a, e = a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k; y = y0 + up * (i + 1); m = math.radians((a + e) / 2); t = (-math.sin(m) * s, 0, math.cos(m) * s)
            b.poly([p(r0, a, y), p(r1, a, y), p(r1, e, y), p(r0, e, y)], (0, 1, 0))
            if n:      # (the risers undercut, a nosing over each: raked so, they are steps to the walker and no wall)
                w = math.radians(a); d = (-math.sin(w) * s * .085, math.cos(w) * s * .085); low = [(x + d[0], yy, z + d[1]) for x, yy, z in (p(r0, a, y - up), p(r1, a, y - up))]; b.poly([low[0], low[1], p(r1, a, y), p(r0, a, y)], tuple(-v for v in t)); b.poly([p(r0, a, y - up), p(r1, a, y - up), low[1], low[0]], (0, 1, 0))
            l0, l1 = (last if last is not None else y - th), y - (th if not n else up * .4 + th * .8)
            if y0 > .01 or i > 2: b.poly([p(r0, a, l0), p(r1, a, l0), p(r1, e, l1), p(r0, e, l1)], (0, -1, 0)); last = l1
            else: last = y - th
    Y.put(role, name, b, walked=True)


def newel(name, c, r, y0, y1): Y.put("stone trim", name, lathe([(r * 1.25, y0), (r * 1.25, y0 + .3), (r, y0 + .4), (r, y1)], 12, x=c[0], z=c[1]))


def stair(role, name, p, q, w, y0, y1, landing=0, soffit=None, **kw):
    """a straight flight from the foot's middle p to the head's middle q"""
    dx, dz = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dz); yaw = math.atan2(-dz, dx); n = round((y1 - y0) / .178); o = (p[0] + math.sin(yaw) * w / 2, p[1] + math.cos(yaw) * w / 2)
    Y.put(role, name, {"type": "flight", "width": r4(w), "run": r4(L / n), "rise": r4((y1 - y0) / n), "steps": n, "base": 0, "landing": landing, **({"soffit": soffit} if soffit else {}), **kw}, [SITE.place(o[0], y0, o[1], yaw)])


NPX = [(-26.9, -11.3), (-22.9, -11.3), (-22.5, -11.9), (-9.3, -11.9), (-8.9, -11.3), (-5.1, -11.3), (-5.1, -11.6), (-.7, -11.6), (-.7, -11.25), (4.6, -11.25), (4.6, -11.6), (10.7, -11.6),
       (10.7, -13.3), (13.6, -14.2), (19.75, -11.95), (21.3, -6.6), (16.5, -6.4), (9.0, -2.6), (9.0, -2.1), (8.0, -1.2), (5.5, -1.2), (4.6, -2.1), (4.6, -2.7), (-.5, -2.7), (-.5, -2.0), (-1.4, -1.15),
       (-4.1, -1.15), (-5.0, -2.0), (-5.0, -2.7), (-8.9, -2.7), (-9.4, -1.8), (-22.4, -1.8), (-22.9, -2.5), (-26.9, -2.5)]
ATTIC = [NPX[i] for i in (1, 2, 3, 4, 29, 30, 31, 32)]; YEL, VIO, BLU = "yellow wall", "violet tile", "blue tile"
TWX, TWI = gon(TW, 7.65, 20, -40), gon(TW, 5.0, 20, -40); TTX, TS = gon(TT, 3.0, 12, 60), gon(TT, 2.42, 8, 60); R12 = gon(T1, 1.8, 10, -90)
LBX = [(-26.9, -11.3), (-26.9, -16.3), (-27.5, -16.2), (-28.2, -15.0), (-29.5, -14.2), (-31.2, -13.9), (-30, -8.6), (-26.9, -8.6)]
LBS = [(-26.9, -11.3), (-26.9, -16.3), (-27.5, -16.2), (-28.2, -15.0), (-29.5, -14.2), (-30.6, -13.6), (-29.9, -12.6), (-29.0, -11.4), (-28.45, -9.8), (-28.3, -8.6), (-26.9, -8.6)]      # (its floors, clear of the tower's rooms)
FOOT = [(G + .5, "stone foot")]
side = {i: YEL for i in (*range(5), *range(11, 17))} | {i: BLU for i in range(5, 11)} | {i: VIO for i in range(17, 34)} | {22: "stone wall"}
W.ring(NPX, G, TOP, YEL, bands=FOOT, roles=side, skip=(33,)); W.ring([(-26.9, -2.5), (-26.9, -4.9)], G, TOP, VIO, bands=FOOT, closed=False)
W.ring(ATTIC, TOP, TOP + 1.1, YEL, roles={4: VIO, 5: VIO, 6: VIO}); W.ring(LBX, G, TOP, YEL, bands=FOOT, skip=range(1, 8)); W.ring(LBX, G, TOP, YEL, skip=(0, *range(2, 8)))
for k in (0, 1):      # (what stands inside another mass is drawn only over its roof)
    P, low = ((TWX, 21.0), (TTX, 24.6))[k]; O = (NPX, LBX, TTX) if k == 0 else (NPX, LBX, TWX)
    Q, H = split(P, *O); W.ring(Q, -9.0, TOP, YEL, skip=H, bands=[(.4, "stone foot")]); Q, H = split(P, O[2]); W.ring(Q, TOP, min(low, 21.0), YEL, skip=H)
    if k: W.ring(P, 21.0, low, YEL)

# ---- its rooms
G1, G2 = rect(N, -25.7, -18.1, -10.4, -3.4), rect(N, -13.8, -5.9, -10.4, -3.4); L1 = rect(N, -4.9, -1.2, -10.4, -6.3)
P1, P2 = rect(N, -17.3, -14.6, -10.9, -2.8), rect(N, .1, 3.8, -10.4, -3.5)
LOB = [(-27.92, -8.7), (-28.04, -9.86), (-28.70, -11.48), (-29.83, -12.83), (-30.3, -13.75), (-29.46, -14.25), (-28.18, -14.98), (-27.4, -15.7), (-27.4, -11.2), (-26.7, -11.2), (-26.7, -8.7)]
KG = [(9.4, -10.8), (18.6, -10.8), (20.4, -7.4), (16.4, -7.3), (9.4, -3.9)]; XX = [(21.0, -11.0), (24.6, -10.9), (26.0, -9.2), (21.7, -6.9)]
S1, S2 = rect(C, 6.3, 10.0, 8.4, 16.4), rect(C, 10.7, 16.4, 8.4, 12.9)
wood, wood9 = ("wood dado", 1.05), ("wood dado", .9)
room("guard room", G1, G, 3.12, "plaster ground", "flags", cornice=False); room("vaulted hall", G2, G, 3.12, "plaster ground", "marble floor", ceil=None, cornice=False)
for n, P in (("lobby", LOB), ("turret lobby", L1)):
    for y, h, k in ((G, 3.1, "ground floor"), (B, 3.1, "mezzanine"), (A, 4.6, "noble floor")): room(f"{n}, {k}", P, y, h, "plaster ground" if y < A else "paper olive", "flags" if y < B else "boards", dado=wood if y == A else None)
room("adjutant's room", G1, B, 3.1, "paper stripe", "parquet", dado=wood9); room("princes' dining room", G2, B, 3.1, "paper lozenge", "parquet", dado=wood9)
room("Great Hall", rect(N, -25.7, -5.9, -10.4, -3.4), A, 5.2, "stucco hall", "parquet star", dado=wood, frieze=("stucco frieze", .9))
room("Triton room", rect(N, -.4, 4.4, -10.2, -3.5), A, 4.9, "stucco rose", "parquet", dado=wood, frieze=("stucco frieze", .7)); room("Indian room", rect(N, 5.2, 8.6, -10.2, -2.3), A, 4.8, "stucco lace", "parquet", dado=wood9)
room("reposteiro gallery", KG, A, 4.6, "paper olive", "parquet", dado=("azulejo dado", 1.35), frieze=("stucco frieze", .6))
room("chapter passage", XX, A, 4.2, "plaster cream", "tile floor", dado=("azulejo dado", 1.35)); room("old sacristy", S1, A, 4.6, "plaster cream", "tile floor", dado=("azulejo dado", 1.35)); room("treasury", S2, A, 4.6, "paper damask red", "boards", dado=wood)
room("carriage passage", P1, G, 5.7, "passage wall", "cobbles", dado=("passage tile", 1.6), ceil=None, cornice=False); room("Triton passage", P2, G, 6.0, "passage wall", "cobbles", dado=("passage tile", 1.6), ceil=None, cornice=False)
room("Stag Room", TWI, -.9, 7.4, "stag wall", "stag floor", ceil=None, dado=wood, cornice=False); room("tower drawing room", TWI, A, 5.6, "paper damask green", "parquet star", dado=wood, frieze=("stucco frieze", .7))
UP = 14.0 + 3.5 * 2 / 18; room("tower upper room", TWI, UP, 4.6, "paper stripe", "boards", dado=wood9)
HOLE = [R12]
for n, P, y0, y1, h in (("new palace floor 1", rect(N, -26.8, -18, -11.2, -2.6), 3.16, B - .02, ()), ("new palace floor 1", rect(N, -13.9, -.8, -11.2, -2.7), 3.16, B - .02, HOLE), ("new palace floor 2", NPX, 6.62, A - .02, HOLE),
                        ("tower lobby floor", LBS, 3.16, B - .02, ()), ("tower lobby floor", LBS, 6.62, A - .02, ()), ("tower floor", gon(TW, 6.4, 20, -40), -1.4, -.92, ()), ("tower floor", gon(TW, 6.4, 20, -40), 6.62, A - .02, ()), ("tower floor", gon(TW, 6.4, 20, -40), 12.7, UP - .02, ())): slab(n, P, y0, y1, holes=h)
slab("new palace roof", NPX, TOP - .2, TOP, "roof flat"); slab("new palace attic roof", ATTIC, TOP + .8, TOP + 1.1, "roof flat"); slab("tower lobby roof", LBS, TOP - .2, TOP, "roof flat")

# ---- its doors: (position, way, width, floor, height)
for y, h in ((G, 2.3), (B, 2.3), (A, 2.6)): door(N, -26.2, -9.75, (1, 0), 1.1, y, h); door(N, -5.4, -8.4, (1, 0), 1.4, y, h); door(N, T1[0], -5.95, (0, 1), 1.0, y, 2.2, leaf=None)
for x, d in ((-17.7, -1), (-14.2, 1)): door(N, x, -7.0, (-d, 0), 1.5, G, 2.4)
for x in (-.8, 4.8, 9.0): door(N, x, -8.6, (1, 0), 1.4, A, 2.8)
W.op((20.7, -9.0), (.97, -.13), 1.2, A, A + 2.3, "semi", (1.4, 1.4), floor=A, dress=[casing()]); door(C, 8.2, 17.4, (0, 1), 1.2, A, 2.4, reach=(2, 2)); door(C, 10.35, 10.6, (1, 0), 1.1, A, 2.3)
door(N, 18.6, -6.9, (0, 1), 1.4, A, 2.6, dress=[casing(both=False), HOOD], leaf="outer"); door(N, -27.15, -13.6, (1, 0), 1.3, G, 2.4, dress=[casing(both=False), HOOD], leaf="outer")
ray = lambda c, r, deg, w, y, h, prof="flat", reach=(1.3, 1.5), **kw: W.op(polar(c, r, deg), (math.cos(math.radians(deg)), math.sin(math.radians(deg))), w, y, y + h, prof, reach, **kw)
for y in (G, A): ray(TW, 5.3, -40, 1.1, y, 2.3, floor=y, dress=[casing()], door="inner")
for y in (G, B, A): ray(TT, 2.55, 60, 1.25, y, 2.25, reach=(.5, .8), floor=y, dress=[casing()])
ray(TT, 3.2, 100, 1.2, UP, 2.2, floor=UP, dress=[casing()]); ray(TT, 2.6, 150, 1.2, 21.0, 2.1, floor=21.0, reach=(.6, .6), dress=[casing()])
# ---- its gates and windows
ARCHI = surround("beads", w=.45, d=.16)
for x, z, d, w, sp, prof in ((-15.95, -11.4, -1, 2.3, 2.7, "point"), (-15.95, -2.3, 1, 2.2, 2.5, "shoe"), (1.95, -10.8, -1, 2.0, 2.5, "ogee"), (1.95, -3.1, 1, 2.6, 2.6, "point")): W.op((x, z), (0, d), w, G, sp, prof, (1, 1), floor=G, role="gate stone", dress=[ARCHI])
for x in (-24.4, -20.4, -11.2, -7.2):
    for z, d in ((-2.6, 1), (-11.4, -1)):
        k = BEAD if d > 0 else HOOD; window(N, x, z, (0, d), 1.1, .95, 1.0, "seg", dress=PLAIN); window(N, x, z, (0, d), 1.1, B + .85, 1.1, dress=HOOD); window(N, x, z, (0, d), 1.35, A + .75, 2.0, dress=k)
window(N, -15.95, -11.4, (0, -1), 1.5, A + .75, 2.2, "flat"); W.op((-15.95, -2.4), (0, 1), 1.5, A, A + 2.6, "semi", (2, 2), floor=A, dress=[BEAD, casing(both=False)])
for x in (-20.4, -15.95, -11.2): blind(x, -1.8, (0, 1), 1.0, TOP - .75, .0, "round", surround("plain"))
window(N, -2.9, -11.3, (0, -1), 1.0, .95, 1.0, "seg", dress=PLAIN); window(N, -2.9, -11.3, (0, -1), 1.0, B + .85, 1.1); window(N, -2.9, -11.3, (0, -1), 1.1, A + .8, 1.9); window(N, 7.0, -10.9, (0, -1), 1.1, A + .8, 1.9); window(N, 6.75, -1.7, (0, 1), 1.0, A + .8, 1.7, dress=BEAD)
window(N, 1.95, -10.7, (0, -1), 1.15, A + 1.1, 1.75, "flat", "lattice", dress=None); blind(7.0, -11.6, (0, -1), 1.0, B + .85, 1.1); blind(7.0, -11.6, (0, -1), 1.0, .95, 1.0, "seg", PLAIN); blind(6.75, -1.2, (0, 1), .9, B + .7, 1.1); blind(-2.75, -1.15, (0, 1), .9, B + .7, 1.1); blind(-2.75, -1.15, (0, 1), .95, A + .8, 1.7, dress=BEAD)
for deg in (50, 104, 158, -148, -94):
    for y, h in ((1.0, 1.5), (4.1, .9), (A + .8, 1.7), (UP + .9, 1.4)):
        if y > 5 or deg in (50, 104): ray(TW, 6, deg, 1.1, y, h, "semi", (2, 2.4), dress=[sash(), HOOD])
    blind(*polar(TW, 7.65 * math.cos(PI / 20), deg), (math.cos(math.radians(deg)), math.sin(math.radians(deg))), 1.1, 11.2, 1.1)
for y in (9.5, 13.0, 16.5, 20.0): ray(TT, 2.6, -84, .8, y, .0, "round", (.6, .6), dress=[sash(), surround()])
# ---- its stairs
def turns(at, levels, first=20, s=1):
    """a landing before each door, eighteen risers between"""
    return [r for a, (y0, y1) in enumerate(zip(levels, levels[1:])) for r in ((at + 360 * a - 20, at + 360 * a + 20, y0, y0, 0), (at + 360 * a + 20, at + 360 * a + 340, y0, y1, 18))] + [(at + 360 * (len(levels) - 1) - 20, at + 360 * (len(levels) - 1) + 20, levels[-1], levels[-1], 0)]
helix("Triton turret stair", T1, .2, 1.82, turns(-90, [G, B, A])); newel("Triton turret newel", T1, .2, G, A + 4.4)
flat("flags", "Triton turret stair foot", R12, G + .005); W.ring(R12, G, 11.6, "plaster ground", out=False); flat("ceiling plain", "Triton turret stair ceiling", R12, 11.6, up=False)
T = turns(60, [G, B, A, 10.5, 14.0, 17.5]); T[1] = (60 + 180, 60 + 340, G, B, 18); T[0] = (40, 240, G, G, 0); T[-1:] = [(60 + 1800 - 20, 60 + 1800 + 20, 17.5, 17.5, 0), (1880, 60 + 2160 + 70, 17.5, 21.0, 18), (2290, 2330, 21.0, 21.0, 0)]
helix("great tower stair", TT, .5, 2.31, T); newel("great tower newel", TT, .5, G, 24.4)
W.ring(TS, G, 24.4, "plaster ground", out=False); flat("flags", "great tower stair foot", TS, G + .005); flat("ceiling plain", "great tower stair ceiling", TS, 24.4, up=False); slab("great tower stair base", TTX, -.4, -.02); slab("great tower stair roof", TTX, 24.42, 24.6, "roof flat")
stair("stair stone", "Stag Room steps", polar(TW, 3.35, -40), polar(TW, 5.05, -40), 1.5, -.9, G, landing=0)
star = [polar(TW, min([7.4] + [r for r in (x / 20 for x in range(80, 148)) if math.dist(polar(TW, r, a), TT) < 2.98][:1]), a) for a in range(0, 360, 6)]
slab("tower walk", star, 19.4, 21.0, "roof walk"); Y.parts[-1][1]["kind"] = "prism"; Y.parts[-1][1]["walked"] = True

# ---- the ornament of its fronts
def triton():
    """the half man, half fish under the bow window: seated in a shell, his hair turning to vines and his arms up to carry it (at a person's scale; +z out)"""
    m = M3(); E = lambda c, r, n=8, k=6: ellipsoid(m, c, r, n, k)
    E((0, .62, .1), (.34, .3, .25), 10); E((0, .95, .12), (.4, .33, .27), 10); E((0, 1.22, .1), (.43, .2, .22), 10); m.lathe([(.13, 1.3), (.12, 1.5)], 8, z=.12); E((0, 1.66, .16), (.17, .22, .19), 10, 8)
    for s in (-1, 1):
        E((s * .19, 1.02, .3), (.16, .12, .08)); E((s * .44, 1.26, .1), (.15, .15, .15)); tube(m, [(s * .44, 1.26, .1), (s * .72, 1.42, .16), (s * .82, 1.52, .2)], [.12, .11, .1], 7); tube(m, [(s * .82, 1.5, .2), (s * .8, 1.8, .16), (s * .74, 2.06, .1)], [.1, .09, .065], 7); E((s * .73, 2.12, .1), (.08, .1, .07), 6, 4)
        tube(m, [(s * .2, .56, .16), (s * .44, .62, .46), (s * .6, .55, .62), (s * .66, .3, .6), (s * .6, .06, .5), (s * .72, -.12, .46), (s * .95, -.1, .42), (s * 1.02, .06, .4)], [.2, .19, .16, .13, .1, .08, .07, .05], 8, twist=0)
        for a in (-.5, .2, .9): m.rings([[(s * (1.02 + r * math.sin(a) + t * math.cos(a)), .06 + r * math.cos(a) - t * math.sin(a), .4 + z) for t, z in ((-w, 0), (0, .03), (w, 0), (0, -.03))] for r, w in ((0, .03), (.16, .08), (.3, .01))])
        for i in range(4): tube(m, [(s * (.06 + .04 * i), 1.8 - .05 * i, .12 - .02 * i), (s * (.2 + .1 * i), 2.02 - .03 * i, .1), (s * (.16 + .17 * i), 2.35, .02 + .03 * i), (s * (.3 + .17 * i), 2.62, 0)], [.05, .05, .045, .03], 5)
        E((s * .06, 1.69, .33), (.035, .022, .025), 6, 4); E((s * .07, 1.73, .32), (.06, .02, .03), 6, 3)
    E((0, 1.63, .35), (.035, .06, .05), 6, 4)
    for i in range(7): x = (i - 3) * .05; tube(m, [(x, 1.56, .31 - abs(x) * .4), (x * 1.5, 1.4, .36 - abs(x) * .3), (x * 1.3 + .02 * (-1) ** i, 1.16 + abs(x) * .8, .36)], [.045, .04, .015], 5)
    return m


def shell(r=1.0, n=13, deep=.5):
    """a scallop, its ribs fanned from the hinge at the origin, hollow side up and out"""
    P = []
    for i in range(6):
        k = i / 5; row = []
        for j in range(2 * n + 1): a = PI * (.06 + .88 * j / (2 * n)); f = 1 + .05 * (-1) ** j * k; row.append((-r * k * f * math.cos(a), r * (.62 * k ** 1.6 + .035 * (-1) ** j * k), r * deep * 1.5 * k * f * math.sin(a)))
        P.append(row)
    return M3().sheet(P, .05)


def coral(seed, n, spot, r=(.07, .13)):
    """a crust of little knobs over a surface: spot(u, v) -> (point, normal)"""
    m = M3(); R = random.Random(seed)
    for i in range(n):
        p, _ = spot(R.random(), R.random()); q = R.uniform(*r); knob(m, p, q * 1.25)
    return m


# the bow window: a half octagon carried on the Triton
BOW = [(.42, -2.7), (.72, -1.75), (1.35, -1.15), (2.55, -1.15), (3.18, -1.75), (3.48, -2.7)]; BIN = [(.75, -2.75), (.98, -1.92), (1.47, -1.4), (2.43, -1.4), (2.92, -1.92), (3.15, -2.75)]
W.ring(BOW[::-1], A - .9, A + 4.4, "coral stone", closed=False); W.ring(BIN[::-1], A, A + 4.0, "stucco rose", closed=False, out=False); flat("parquet", "bow window floor", [(.75, -3.55), *BIN, (3.15, -3.55)], A + .005); flat("ceiling plain", "bow window ceiling", [(.75, -3.55), *BIN, (3.15, -3.55)], A + 4.0, up=False)
W.op((1.95, -3.1), (0, 1), 2.4, A, A + 2.6, "semi", (1, .42), floor=A, dress=[casing(both=False)])
for x, z, d in ((1.95, -1.3, (0, 1)), (1.13, -1.55, (-.72, .69)), (2.77, -1.55, (.72, .69))): W.op((x, z), d, .62 if d[0] else .85, A + .85, A + 2.35, "point", (.5, .4), dress=[sash("lattice"), surround("plain", "coral stone", .12, .1)])
b = M3(); q = lambda e, y: [(x, y, z) for x, z in offset(BOW, -e, False)]
b.rings([[(1.95 + (x - 1.95) * k, y, -2.72 + (z + 2.72) * k) for x, z in BOW] for y, k in ((A - 2.6, .25), (A - 2.0, .42), (A - 1.3, .78), (A - .9, 1.02))]); b.rings([[(1.95 + (x - 1.95) * k, y, -2.72 + (z + 2.72) * k) for x, z in BOW] for y, k in ((A + 4.3, 1.14), (A + 4.55, 1.2), (A + 4.9, .9), (A + 5.05, .3))])
Y.put("coral stone", "bow window corbel and hood", b)
Y.put("triton", "Triton", triton(), [[*SITE.place(1.95, A - 2.35, -1.62)]], "the newt or Triton of the arch, an allegory of the creation of the world")
for x, y, z, r, yaw in ((1.95, A - 2.75, -1.95, 1.05, 0), (.62, A - 3.5, -2.5, .6, -.5), (3.28, A - 3.2, -2.5, .66, .4), (1.2, A - 1.0, -1.55, .42, -.4), (2.75, A - 1.0, -1.55, .42, .4)): Y.share("coral stone", "scallop shells", (r,), lambda r=r: shell(r), SITE.place(x, y, z, yaw))
def crust(u, v):      # (up both sides of the arch and over it)
    a = arch(3.25, 0, 2.6, "point", 12); t = u * (len(a) - 1); i = min(int(t), len(a) - 2); p, q = a[i], a[i + 1]; k = t - i; e = (v - .3) * .62 * (1 + .9 * (1 - abs(2 * u - 1))); x, y = p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k
    n = (x / 1.8, max(0, (y - 2.6) / 2.4)); return (1.95 + x + n[0] * e, y + n[1] * e + .02, -2.66), None
Y.put("coral stone", "coral of the Triton arch", coral(4, 330, crust, (.06, .12)))
def ivy(u, v): t = PI * u; x, z = -math.cos(t) * 1.62, math.sin(t) * 1.6; k = 1 if abs(x) < 1.0 else .97; return (1.95 + x * k, A - .75 + 4.6 * v if not (.18 < v * 1 < .62 and (.36 < u < .64 or .1 < u < .3 or .7 < u < .9)) else A - .6 + .5 * v, -2.7 + min(z, 1.56) * k), None
Y.put("coral stone", "vines of the bow window", coral(9, 230, ivy, (.06, .11)))
# the balcony on two twisted palms, over the carriage arch
slab("balcony", [(-18.9, -1.85), (-12.9, -1.85), (-12.9, -.35), (-18.9, -.35)], A - .42, A - .015, "stone trim"); flat("stone walk", "balcony floor", rect(N, -18.85, -12.95, -1.82, -.4), A)
parapet([(-18.9, -1.8), (-18.9, -.4), (-12.9, -.4), (-12.9, -1.8)][::-1], A, h=.12, t=.24, closed=False, crest_=("pierced", .95, 1.0), corbel=False, name="balcony kerb")
def palmcol():
    m = M3(); H = A - .42
    m.lathe([(.55, 0), (.55, .25), (.44, .34)], 12); m.lathe([(.5, H - .55), (.62, H - .3), (.72, H - .12), (.72, H)], 12)
    for i in range(6): a = 2 * PI * i / 6; m.rings([[((.23 + .15 * math.cos(2 * PI * j / 6)) * math.cos(a + y * .55) - .15 * math.sin(2 * PI * j / 6) * math.sin(a + y * .55), y, (.23 + .15 * math.cos(2 * PI * j / 6)) * math.sin(a + y * .55) + .15 * math.sin(2 * PI * j / 6) * math.cos(a + y * .55)) for j in range(6)] for y in [.3 + (H - .85) * k / 12 for k in range(13)]])
    for i in range(10): a = 2 * PI * i / 10; ellipsoid(m, (.52 * math.cos(a), H - .42, .52 * math.sin(a)), (.12, .2, .12), 5, 4)
    return m
Y.put("stone trim", "balcony palm columns", palmcol(), [SITE.place(x, 0, -.95) for x in (-18.1, -13.7)])
# ropes between the storeys, corbel tables and copings, quoins on the tiled fronts, the turrets' domes
sub = lambda i0, i1: [NPX[i % 34] for i in range(i0, i1 + 1)]
for y in (B + .12, A - .08): cable(offset(sub(0, 15), 0, False), y, False); cable(sub(17, 21), y, False); cable(sub(24, 33), y, False) if y < A - 1 else [cable(P, y, False) for P in (sub(24, 29), [NPX[30], (-19.0, -1.8)], [(-12.8, -1.8), NPX[30]], sub(31, 33))][:1]
for y in (A - .08,): cable([NPX[30], (-12.85, -1.8)], y, False); cable([(-18.95, -1.8), NPX[31], NPX[32], NPX[33]], y, False)
COP = [(0, 0), (.42, .05), (.5, .16), (.5, .3), (.36, .36), (0, .4)]
for i0, i1, y in ((0, 1, TOP), (4, 11, TOP), (17, 17, TOP), (21, 23, TOP), (28, 29, TOP), (32, 33, TOP)):
    if i1 > i0: crest(Y, "stone trim", "corbel tables", sub(i0, i1), y - .45, .62, lambda w: corbels(w, .62, .2), False); moulding(Y, "stone trim", "roof cornices", sub(i0, i1), COP, y - .34, False)
crest(Y, "stone trim", "corbel tables", ATTIC, TOP + .65, .62, lambda w: corbels(w, .66, .24)); moulding(Y, "stone trim", "attic cornice", ATTIC, [(0, 0), (.45, .04), (.58, .2), (.58, .34), (.42, .42), (0, .5)], TOP + .76)
def quoin():
    m = M3()
    for k in range(2): a, c = ((.55, .3), (.3, .55))[k]; m.block(-.03, a, -.03, .0, .36 * k, .36 * k + .35); m.block(-.03, .0, -.03, c, .36 * k, .36 * k + .35)
    return m
for i, yaw, y1 in ((0, 0, 0), (32, -PI / 2, TOP - .9), (33, 0, 0), (11, PI, 0), (9, 0, 0), (8, PI * 1.0, 0), (6, 0, 0), (5, PI, 0), (10, PI, TOP - .9)):
    if y1:
        for k in range(int((y1 - .55) / .72)): Y.share("stone quoin", "quoins", 1, quoin, SITE.place(NPX[i][0], .5 + .72 * k, NPX[i][1], yaw))
TURR = [gon((x, -2.9), 2.62, 8, 90) for x in (-2.75, 6.75)]
for P, x in zip(TURR, (-2.75, 6.75)):
    W.ring(P, TOP, 17.4, VIO); slab("turret roof", P, 17.2, 17.4, "roof flat"); cable(P, 14.9); parapet(P, 17.4, "tile parapet", h=.55, t=.3, crest_=("step", .5, 1.0), name="turret parapets")
    for deg in (90, 45, 135): blind(x + 2.42 * math.cos(math.radians(deg)), -2.9 + 2.42 * math.sin(math.radians(deg)), (math.cos(math.radians(deg)), math.sin(math.radians(deg))), .8, 15.4, .75, dress=BEAD if deg == 90 else HOOD)
    Y.put("melon dome", "turret domes", lathe([(2.0, 17.35), (2.0, 17.9), (1.95, 18.4), (1.7, 19.0), (1.2, 19.5), (.55, 19.8), (.12, 19.9)], 16, x=x, z=-2.9)); Y.put("stone trim", "turret finials", lathe([(.2, 19.85), (.1, 20.1), (.17, 20.3), (.04, 20.5), (.02, 20.9)], 8, x=x, z=-2.9))
    for k in range(8): a = math.radians(45 * k + 22.5); r = 2.62; Y.share("stone trim", "turret angles", 1, lambda: M3().block(-.09, .09, -.05, .07, 0, 11.6), SITE.place(x + r * math.cos(a), 5.7, -2.9 + r * math.sin(a), math.atan2(math.cos(a), math.sin(a)))) if math.sin(a) > -.1 else None
Y.put("melon dome", "Manueline front's dome", lathe([(2.3, TOP - .05), (2.3, TOP + .5), (1.9, TOP + 1.3), (1.0, TOP + 1.9), (.15, TOP + 2.1)], 8, x=1.95, z=-7.2)); Y.put("stone trim", "turret finials", lathe([(.2, TOP + 2.0), (.1, TOP + 2.3), (.17, TOP + 2.5), (.03, TOP + 3.1)], 8, x=1.95, z=-7.2))
# the Manueline window after Tomar, and the rose under it
def tomar():
    m = M3(); w, h = .58, 1.75
    m.block(-1.0, -w, -.04, .16, -.45, h + .5); m.block(w, 1.0, -.04, .16, -.45, h + .5); m.block(-1.0, 1.0, -.04, .2, -.72, -.45); m.block(-w, w, -.04, .16, h, h + .5); m.block(-w, w, -.04, .14, -.45, 0)
    for s in (-1, 1):
        tube(m, [(s * 1.12, -.9 + .28 * i, .16) for i in range(15)], [.13 + .035 * (i % 2) for i in range(15)], 7); tube(m, [(s * .72, -.4 + .22 * i, .2) for i in range(13)], .07, 6, twist=2, lobes=2, depth=.3)
        for i in range(8): ellipsoid(m, (s * (1.27 + .05 * (i % 2)), -.7 + .46 * i, .14), (.14, .17, .13), 6, 4)
        for i in range(4): ellipsoid(m, (s * (.35 + .22 * i), h + .75 + .1 * i * (1 - i / 5), .16), (.17, .15, .13), 6, 4)
        m.rings([[(s * 1.12 + a * r, y, .16 + b * r) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))] for y, r in ((3.2, .16), (3.45, .1), (3.6, .15), (4.0, .02))]); tube(m, [(s * 1.0, h + .5, .15), (s * .7, h + .85, .2), (s * .3, h + 1.0, .2), (0, h + 1.4, .2)], .07, 6, twist=3, lobes=2, depth=.3)
    m.lathe([(.18, h + .4), (.26, h + .7), (.14, h + .95), (.2, h + 1.15), (.12, h + 1.5), (.2, h + 1.6), (.03, h + 2.0)], 8, z=.12)
    for k in ((0, 1), (-.13, .7), (.13, .7)): m.block(k[0] - .035, k[0] + .035, .2, .28, h + 2.0, h + 2.0 + .35 * k[1]); 
    for i in range(9): ellipsoid(m, (-1.0 + .25 * i, -.86 - .1 * (1 - abs(i - 4) / 4), .14), (.15, .13, .13), 6, 4)
    return m
Y.put("carved stone", "Manueline window", tomar(), [SITE.place(1.95, A + 1.1, -11.25, PI)], "after the window of the Convent of Christ at Tomar")
def rose():
    m = M3(); ring = lambda r, w, d: m.rings([[(r * math.cos(a), r * math.sin(a), -.04), (r * math.cos(a), r * math.sin(a), d), ((r - w) * math.cos(a), (r - w) * math.sin(a), d), ((r - w) * math.cos(a), (r - w) * math.sin(a), -.04)] for a in [2 * PI * i / 20 for i in range(20)]], loop=True)
    ring(1.0, .16, .16); ring(.78, .07, .08)
    for k in range(3): m.bar([((.74 - .72 * t) * math.cos(2 * PI * k / 3 + 2.6 * t), (.74 - .72 * t) * math.sin(2 * PI * k / 3 + 2.6 * t), .06) for t in [i / 8 for i in range(9)]], [(-.05, -.04), (.05, -.04), (.05, .05), (-.05, .05)])
    for i in range(20): a = 2 * PI * (i + .5) / 20; knob(m, (1.1 * math.cos(a), 1.1 * math.sin(a), .04), .12)
    m.lathe([(.75, -.0), (.75, .012)], 18); return m
R_ = rose(); Y.put("carved stone", "rose of the Manueline front", R_, [SITE.place(1.95, A - 1.35, -11.25, PI)])
# the great tower: rings, wall walk, dome
for y in (3.2, 6.6, 10.4, UP - .5): cable(clear(TWX, *((TTX, NPX, LBX) if y < TOP else (TTX,))), y, False, r=.12, step=.4)
parapet(clear(TWX, TTX), 21.0, h=.75, t=.4, closed=False, crest_=("step", .8, 1.2), corbel=.8, name="great tower parapet"); parapet(TTX, 24.6, h=.4, t=.36, crest_=("step", .7, 1.0), corbel=.75, name="turret stair parapet")
DR = 5.75; D24 = circle(*TW, DR, 24); W.ring(D24, 21.0, 22.5, YEL); moulding(Y, "stone trim", "dome cornice", D24, [(0, 0), (.16, .03), (.22, .16), (.1, .24), (0, .26)], 22.3)
Y.put("dome tiles", "great dome", lathe([(DR + .05, 22.5), (DR * .985, 23.6), (DR * .92, 24.8), (DR * .79, 26.0), (DR * .6, 27.0), (DR * .36, 27.7), (.7, 28.05), (.68, 28.1)], 32, x=TW[0], z=TW[1]))
ribm = M3()
for k in range(16): a = 2 * PI * (k + .5) / 16; ribm.bar([(TW[0] + r * math.cos(a), y, TW[1] + r * math.sin(a)) for r, y in ((DR + .08, 22.5), (DR * 1.0, 23.6), (DR * .935, 24.8), (DR * .8, 26.02), (DR * .61, 27.04), (DR * .37, 27.75), (.7, 28.1))], [(-.07, -.03), (.07, -.03), (.05, .06), (-.05, .06)])
Y.put("dome rib", "ribs of the great dome", ribm); Y.put("stone trim", "great dome's lantern", lathe([(.75, 28.0), (.75, 28.3), (.5, 28.4), (.42, 29.2), (.62, 29.35), (.66, 29.6), (.5, 29.95), (.18, 30.2), (.1, 30.5), (.02, 32.3)], 12, x=TW[0], z=TW[1]))
