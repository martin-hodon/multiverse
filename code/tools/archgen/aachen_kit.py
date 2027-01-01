"""AACHEN CATHEDRAL'S FRAME (aachen.py), 2026-12-25: metres east (x) and south (z) of the octagon's middle -- the church lies due east --, heights over the world's
ground: the square's paving at P, the church's floor at F, the gallery's at G2. The masonry's faces come from pena_kit (Walls: rings, and openings bored through them)."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pena_kit as PK
PK.Y0 = 0.0
from pena_kit import Buf, Walls, Yard, along, area, circle, crest, earclip, ellipsoid, moulding, offset, tube
from pena_kit import Frame as _F
from matsumoto_kit import M3
from kit import ROOT, r4

PI = math.pi; SITE = _F(); PK.SITE = SITE
P, F = .10, .25                                  # the square's paving, the church's floor
G2 = F + 8.1                                     # the gallery's floor (Dehio's section)
AI, AO = 7.225, 8.975                            # the octagon: half of 14.45 m in the clear, its wall 1.75 m
GI, GO = 15.1, 16.45                             # the sixteen-sided wall inside and out
SPR, CROWN = F + 25.3, F + 31.4                  # the vault's springing (section), its crown (31.40 m published)
B, D = 2.65, 3.6                                 # a square bay's half width; the far side of the cross walls beside it
DM, DW = 12.0, 4.6                               # the middle and the width of the cross walls' arches
CE = 33.0                                        # the choir's eaves
OSM = json.load(open(os.path.join(ROOT, "code/tools/archgen/osm/aachen-cathedral.json")))


def rad(k, l, s):
    """a point in the frame of the k-th of sixteen directions (0 east, 4 south): l to the left as one looks out, s out from the middle"""
    a = PI / 8 * k; return (l * math.sin(a) + s * math.cos(a), -l * math.cos(a) + s * math.sin(a))


def ray(k): a = PI / 8 * k; return (math.cos(a), math.sin(a))
def facing(d): return math.atan2(d[0], d[1])      # the yaw that turns +z to look along d
def fr(k, l=0, s=0): return _F(*rad(k, l, s), facing(ray(k)))
def gon(r, n, turn=.5): return [(r / math.cos(PI / n) * math.cos(2 * PI * (i + turn) / n), r / math.cos(PI / n) * math.sin(2 * PI * (i + turn) / n)) for i in range(n)]


OCT, OCTO = gon(AI, 8), gon(AO, 8); XVI, XVIO = gon(GI, 16), gon(GO, 16)      # (edge i lies between corners i and i + 1 and looks along direction i + 1)
SEMI = lambda t: math.sqrt(max(0, 1 - t * t))


def POINT(q=.95):
    """a pointed arch's height over its half width, struck with a radius of q spans"""
    R = 2 * q; c = R - 1; top = math.sqrt(R * R - c * c); return lambda t: math.sqrt(max(0, R * R - (abs(t) + c) ** 2)) / top


def cells(poly, G, ys, yc, f=SEMI, n=8, m=5, b=None, skip=(), arcs=None):
    """a vault over any convex plan: from every side a web runs to the middle G, its section the arch f over a width that dwindles; the groins fall where they meet"""
    b = b or Buf(); N = len(poly)
    for i, (p, q) in enumerate(zip(poly, poly[1:] + poly[:1])):
        if i in skip: continue
        g = [1 - math.cos(PI / 2 * j / m) for j in range(m + 1)]; T = [-math.cos(PI * j / n) for j in range(n + 1)]
        def at(d, t): e = [(p[c] + q[c]) / 2 + (q[c] - p[c]) / 2 * t for c in (0, 1)]; return (e[0] + (G[0] - e[0]) * d, ys + (yc - ys) * f((1 - d) * t), e[1] + (G[1] - e[1]) * d)
        for a in range(m):
            for c in range(n): b.poly([at(g[a], T[c]), at(g[a], T[c + 1]), at(g[a + 1], T[c + 1]), at(g[a + 1], T[c])], (0, -1, 0))
    return b


def ribs(poly, G, ys, yc, f=SEMI, w=.16, d=.2, n=9, m=None, corners=None):
    """the groins' ribs of such a vault"""
    m = m or M3()
    for i, p in enumerate(poly):
        if corners is not None and i not in corners: continue
        g = [math.sin(PI / 2 * j / n) for j in range(n + 1)]
        m.bar([(p[0] + (G[0] - p[0]) * (1 - k), ys + (yc - ys) * f(k), p[1] + (G[1] - p[1]) * (1 - k)) for k in g[::-1]], [(-w / 2, .05), (-w / 2, -d * .4), (-w * .2, -d), (w * .2, -d), (w / 2, -d * .4), (w / 2, .05)])
    return m


def voussoirs(w, th, depth, n=21, out=.025, f=None):
    """an arch's banded stones round z = 0, its springing at y = 0: (light, dark), the face proud of the wall, the soffit `depth` back"""
    r = w / 2; L = (Buf(), Buf()); q = lambda a, R, z: (-R * math.cos(a), R * math.sin(a), z)
    for i in range(n):
        b = L[i % 2]; a0, a1 = PI * i / n, PI * (i + 1) / n; m = (a0 + a1) / 2; N = (-math.cos(m), math.sin(m)); i_, o = r - .012, r + th
        b.poly([q(a0, i_, out), q(a1, i_, out), q(a1, o, out), q(a0, o, out)], (0, 0, 1)); b.poly([q(a0, o, out), q(a1, o, out), q(a1, o, -.01), q(a0, o, -.01)], (*N, 0)); b.poly([q(a0, i_, out), q(a1, i_, out), q(a1, i_, -depth), q(a0, i_, -depth)], (-N[0], -N[1], 0))
    return L


def column(h, r=.24, base=.32, cap=.6, n=10):
    """(shaft, base and capital): an antique column with its Attic base and a leafed capital"""
    s, c = M3(), M3(); s.lathe([(r * .98, base - .02), (r, base + h * .3), (r * .88, h - cap + .02)], n); n = 8; c.box(0, 0, r * 2.9, r * 2.9, 0, base * .36); c.lathe([(r * 1.42, base * .34), (r * 1.42, base * .56), (r * 1.12, base * .66), (r * 1.26, base * .86), (r * 1.02, base + .01)], n)
    y = h - cap; c.lathe([(r * 1.02, y), (r * 1.05, y + .04), (r * .92, y + .06), (r * 1.0, y + cap * .5), (r * 1.35, y + cap * .84)], 8)
    for row, k, l, e in ((0, 6, .46, 1.32), (1, 6, .8, 1.5)):
        for i in range(k):
            a = 2 * PI * (i + row / 2) / k; ca, sa = math.cos(a), math.sin(a); g = lambda rr, yy, u: (ca * rr - sa * u, yy, sa * rr + ca * u); W = r * .38
            c.rings([[g(r * q0, y + cap * v, -W * wd), g(r * q0 - .02, y + cap * v, W * wd), g(r * q0 + .03, y + cap * v, W * wd * .4), g(r * q0 + .03, y + cap * v, -W * wd * .4)] for q0, v, wd in ((1.0, .05 + .02 * row, 1), (1.12 + .06 * row, l * .7, 1), (e, l, .7), (e + .1, l - .07, .25))])
    c.box(0, 0, r * 2.75, r * 2.75, y + cap * .84, h); return s, c


# ---- Gothic work --------------------------------------------------------------------------------------------------------
def lancet(w, spring, q=.95, n=10):
    """a pointed arch's outline (u, y) from left to right"""
    f = POINT(q); R = 2 * q; rise = w / 2 * math.sqrt(R * R - (R - 1) ** 2); return [(-w / 2 * math.cos(PI * i / n), spring + rise * f(-math.cos(PI * i / n))) for i in range(n + 1)]


def head(w, q=.95): R = 2 * q; return w / 2 * math.sqrt(R * R - (R - 1) ** 2)


def hoop(m, c, r, t, d, n=12, z=0, a0=0, a1=2 * PI):
    """a stone ring in the plane of a window, square in section; an arc if told"""
    full = a1 - a0 > 2 * PI - .01; m.rings([[(c[0] + (r + e) * math.cos(a), c[1] + (r + e) * math.sin(a), z + h) for e, h in ((-t / 2, -d / 2), (t / 2, -d / 2), (t / 2, d / 2), (-t / 2, d / 2))] for a in (a0 + (a1 - a0) * i / n for i in range(n + (not full)))], loop=full, caps=not full)


def barb(m, pts, t, d, z=0):
    """a bar along points in the window's plane"""
    R = []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; l = math.dist(a, b); nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; R.append([(p[0] + nx * t / 2 * s, p[1] + ny * t / 2 * s, z + d / 2 * k) for s, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    m.rings(R, caps=False)


def tracery(w, sill, spring, lights, q=.95, transoms=(), t=.13, d=.26, seed=0, rich=True, far=False):
    """a window's stone: mullions, little arches, transoms on arches of their own, circles with foils in its head; `far`: a few bars only, for what nobody comes near"""
    m = M3(); e = w / lights; top = spring + head(w, q); low = spring - (e * .7 if lights > 1 else 0); f = POINT(q); lim = lambda u: spring + head(w, q) * f(2 * u / w)
    for i in range(1, lights): u = -w / 2 + e * i; m.block(u - t / 2, u + t / 2, -d / 2, d / 2, sill, low)
    barb(m, [(u * (1 - t / w), y) for u, y in lancet(w, spring, q, 12 if rich else 8)], t, d)
    for s in (-1, 1): m.block(s * (w / 2 - t * .5) - t / 2, s * (w / 2 - t * .5) + t / 2, -d / 2, d / 2, sill, spring)
    for y in [low, *transoms]:
        for i in range(lights):
            c = -w / 2 + e * (i + .5); barb(m, [(c + u, v) for u, v in lancet(e, y, .8, 6 if rich else 4)], t * .7, d * .7)
            if rich: hoop(m, (c, y + e * .1), e * .2, t * .4, d * .4, 4, a0=0, a1=PI)
        if y != low: m.block(-w / 2, w / 2, -d * .4, d * .4, y + head(e, .8) - t * .3, y + head(e, .8) + t * .5)
    if lights == 1 or far: return m
    y0 = low + head(e, .8); H = top - y0
    if lights == 2: C = [(0, y0 + H * .3, min(e * .52, H * .36))]
    elif lights == 3: C = [(-e * .5, y0 + H * .1, e * .42), (e * .5, y0 + H * .1, e * .42), (0, y0 + H * .52, e * .5)]
    elif seed % 2: C = [(0, y0 + H * .44, w * .235)] + [(s * w * .3, y0 + H * .12, w * .12) for s in (-1, 1)]
    else: C = [(s * w * .235, y0 + H * .2, w * .19) for s in (-1, 1)] + [(0, y0 + H * .6, w * .17), (0, y0 - H * .02, w * .075)]
    for x, y, r in C:
        hoop(m, (x, y), r - t * .3, t * .75, d * .75, 14 if rich else 9); k = 4 if r < w * .16 or lights < 4 else 6; a0 = PI / 2 + (PI / k if (seed + k) % 2 else 0)
        for i in range(k): a = a0 + 2 * PI * i / k; hoop(m, (x + r * .56 * math.cos(a), y + r * .56 * math.sin(a)), r * (.42 if k == 4 else .32), t * .45, d * .5, 7 if rich else 5)
        if k == 6: hoop(m, (x, y), r * .2, t * .45, d * .5, 7)
        for a in (0, PI):      # (what holds it to the arch)
            u, v = x + r * math.cos(a), y
            if abs(u) < w / 2 - .1 and lim(u) > v + .3: barb(m, [(u, v), (u, min(lim(u), v + r * 1.6))], t * .6, d * .6)
    return m


def panes(w, sill, spring, lights, q=.95, transoms=(), t=.13):
    """the glass behind it, a face to every light between two transoms, and the head's"""
    b = []; e = w / lights; low = spring - (e * .7 if lights > 1 else 0); cuts = [sill, *transoms, low]
    for i in range(lights):
        for y0, y1 in zip(cuts, cuts[1:]):
            u0, u1 = -w / 2 + e * i + t * .4, -w / 2 + e * (i + 1) - t * .4; bb = Buf(); bb.poly([(u0, y0 + .01, 0), (u1, y0 + .01, 0), (u1, y1 - .01, 0), (u0, y1 - .01, 0)], (0, 0, 1)); b.append(bb)
    h = Buf(); L = [(-w / 2, low), *lancet(w, spring, q, 12), (w / 2, low)] if lights > 1 else lancet(w, spring, q, 12)
    for i in range(1, len(L) - 1): h.poly([(*L[0], 0), (*L[i], 0), (*L[i + 1], 0)], (0, 0, 1))
    return b, h


def join(bufs):
    o = Buf()
    for b in bufs: n = len(o.V); o.V += b.V; o.F += [tuple(i + n for i in t) for t in b.F]
    return o


def window(Y, o, lights, transoms=(), q=.95, seed=0, stone="tracery", glass="glass story", depth=.5, rich=True, headg="glass head", far=False):
    """a dress for an opening: tracery and glass, shared by all windows of a size"""
    k = (r4(o.w), r4(o.spring - o.sill), lights, tuple(r4(y - o.sill) for y in transoms), q, seed, rich, far); tr = [y - o.sill for y in transoms]; p = o.place(o.t0 + (o.t1 - o.t0) * depth, o.sill)
    Y.share(stone, "window tracery", k, lambda: tracery(o.w, 0, o.spring - o.sill, lights, q, tr, seed=seed, rich=rich, far=far), p)
    b, h = panes(o.w, 0, o.spring - o.sill, lights, q, tr); back = o.place(o.t0 + (o.t1 - o.t0) * depth, o.sill)
    Y.put(glass, "stained lights", join(b), [back], kind="glass"); Y.put(headg, "stained heads", h, [back], kind="glass")


def crocket(m, x, y, z, s, dx, dz): m.rings([[(x + dx * s * a - dz * s * u, y + s * v, z + dz * s * a + dx * s * u) for u, v in ((-w, -w), (w, -w), (w, w * .6), (-w, w * .6))] for a, w in ((-.1, .3), (.6, .36), (1.0, .12))])


def pinnacle(w, h, spire, rows=4, n=4):
    """a square shaft with gablets, a crocketed spire and its finial, standing on y = 0"""
    m = M3(); m.box(0, 0, w, w, 0, h); m.box(0, 0, w * 1.18, w * 1.18, h - w * .1, h + w * .04)
    for k in range(4):
        a = PI / 2 * k; c, s = math.cos(a), math.sin(a); g = lambda u, y, z: (u * c + z * s, y, -u * s + z * c); m.rings([[g(-w * .5, h - w * .1, z), g(w * .5, h - w * .1, z), g(0, h + w * .95, z)] for z in (w * .4, w * .6)]); m.rings([[g(u, y, z) for u, y in ((-w * .28, h * .14), (w * .28, h * .14), (w * .28, h * .7), (0, h * .7 + w * .4), (-w * .28, h * .7))] for z in (w * .49, w * .52)])
    b = w * .44; m.rings([[(sx * r, y, sz * r) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, r in ((h, b), (h + spire * .93, .035))]); T = h + spire
    for i in range(rows):
        k = (i + .7) / (rows + .4); r = b * (1 - k) + .03 * k; y = h + spire * .93 * k; [crocket(m, sx * r, y, sz * r, w * .3 * (1 - k * .45), sx * .707, sz * .707) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.lathe([(.03, T - spire * .1), (w * .12, T - spire * .06), (.03, T - spire * .04), (w * .3, T - spire * .01), (w * .1, T + w * .2), (.001, T + w * .32)], 4); return m


def balustrade(w, h=1.05, t=.22, d=None, step=None):
    """a pierced parapet w long on y = 0: uprights with trefoiled heads between two rails"""
    m = M3(); d = d or t; k = max(2, round(w / (step or .42))); e = w / k; m.block(-w / 2, w / 2, -d / 2, d / 2, 0, h * .16); m.block(-w / 2, w / 2, -d * .62, d * .62, h * .84, h)
    for i in range(k): c = -w / 2 + e * (i + .5); m.block(c - e / 2 - .035 * (i > 0), c - e / 2 + .045, -d * .35, d * .35, h * .16, h * .84); hoop(m, (c, h * .84 - e * .46), e * .36, .055, d * .6, 6, a0=-.2, a1=PI + .2)
    m.block(w / 2 - .045, w / 2, -d * .35, d * .35, h * .16, h * .84); return m


def buttress(steps, w):
    """a buttress on y = 0 standing out along +z from z = 0: steps [(height, depth), ...], every set-off sloped"""
    m = M3(); prof = [(0, 0), (steps[0][1], 0)]
    for (h, d), nx in zip(steps, steps[1:] + [None]): prof += [(d, h)] + ([(nx[1], h + (d - nx[1]) * 1.4)] if nx else [])
    top = steps[-1][0]; prof += [(0, top + steps[-1][1] * .8)]; prof = [prof[0]] + prof[1:]
    P2, T = earclip([(a, b) for a, b in prof]); V = [(x, p[1], p[0]) for x in (-w / 2, w / 2) for p in P2]; n = len(P2); Q = [(a, b, c) for a, b, c in T] + [(c + n, b + n, a + n) for a, b, c in T]
    for i in range(n): j = (i + 1) % n; Q += [(j, i, i + n), (j, i + n, j + n)]
    m.tris(V, Q)
    for (h, d), nx in zip(steps, steps[1:]): m.box(0, d / 2 + .03, w + .12, d + .06, h - .12, h)
    return m


def spire(pts, y0, y1, apex=None, eave=.0):
    """a pyramid roof over a plan"""
    b = Buf(); c = apex or (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)); Q = offset(pts, eave) if eave else pts
    for p, q in zip(Q, Q[1:] + Q[:1]): m = ((p[0] + q[0]) / 2 - c[0], 1, (p[1] + q[1]) / 2 - c[1]); b.poly([(p[0], y0, p[1]), (q[0], y0, q[1]), (c[0], y1, c[1])], m)
    b.flat(Q, y0, up=False); return b


def slab(pts, y0, y1, holes=()):
    """a closed slab over any outline"""
    b = Buf(); b.flat(pts, y1, True, holes); b.flat(pts, y0, False, holes); s = 1 if area(pts) > 0 else -1
    for R, k in [(pts, s)] + [(h, -(1 if area(h) > 0 else -1)) for h in holes]:
        for p, q in zip(R, R[1:] + R[:1]): b.poly([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], ((q[1] - p[1]) * k, 0, -(q[0] - p[0]) * k))
    return b


def cross(m, x, y, z, h, t=.07, yaw=0):
    c, s = math.cos(yaw), math.sin(yaw); g = lambda u, v: (x + u * c, y + v, z - u * s); m.beam(g(0, 0), g(0, h), t, t); m.beam(g(-h * .3, h * .64), g(h * .3, h * .64), t, t)
    for u, v in ((-h * .3, h * .64), (h * .3, h * .64), (0, h)): ellipsoid(m, g(u, v), (t, t, t), 5, 3)


SPACES = []                                      # the rooms' air: (name, plan, y0, y1)
WALKS = []                                       # floors and stairs named in the report
def space(name, pts, y0, y1): SPACES.append((name, [[r4(a), r4(b)] for a, b in pts], y0, y1))


def front(b, x0, x1, y0, y1, z0, z1):
    """a box without its back, that stands against a wall, and its foot"""
    for P_, n in (((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), (0, 0, 1)), (((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), (-1, 0, 0)), (((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)), (1, 0, 0)), (((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)), (0, 1, 0)), (((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), (0, -1, 0)): b.poly(list(P_), n)


def inside(p, R):
    """is a point of the plan within an outline"""
    c = False
    for a, b in zip(R, R[1:] + R[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c


def cut(P, a, b, c):
    """the part of a polygon where a x + b z <= c"""
    out = []
    for p, q in zip(P, P[1:] + P[:1]):
        u, v = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if u <= 1e-9: out.append(p)
        if (u < -1e-9 and v > 1e-9) or (u > 1e-9 and v < -1e-9): t = u / (u - v); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out
