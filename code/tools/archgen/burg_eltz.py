#!/usr/bin/env python3
"""BURG ELTZ, over the Elzbach near the Moselle (from about 1157; the houses 1311-1661), seat of one family in three lines, never taken.   python3 code/tools/archgen/burg_eltz.py

THE FRAME: +x EAST, +z SOUTH (the plan as OpenStreetMap maps it: the castle's outline with its court, the wall round its rock, the paved way, osm/burg-eltz.json, ODbL),
y 0 the foot of the hill here, the court at H0.
KNOWN: eight towers up to 35 m high, eight storeys and some hundred rooms, standing wall to wall round one narrow court; the keep Platteltz (the 13th century), the houses
Ruebenach (1472), Rodendorf (about 1490-1540, its hall vaulted over the court) and Kempenich (to 1661); quarry stone below, plaster and timber framing above, slate; turrets on the corners; the rock 70 m high.
ESTIMATED: how the outline parts into houses, each one's storeys, windows and roof, the rooms; the 14 m of hill (the top of the rock), the way down at the north.
NOT BUILT: Trutzeltz, the sheds and the inn in the outer ward, the treasury, the rooms over the second storey."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aachen_kit import PI, SITE, M3, Buf, Walls, Yard, facing, offset, r4, slab, spire
from curtain import inside_poly
from kit import Doc, index_add, plant, write_json
from osmplan import Site
from pena_kit import area, moulding
from revival import crag

H0 = 14.0; C0 = H0 + .1                                                  # the top of the rock; the houses' thresholds
MAP = Site("burg-eltz", origin=(50.20515, 7.33663)); RING = [tuple(p) for p in MAP.find(barrier="retaining_wall")[0].rings[0]]
UNDER = offset([tuple(p) for p in MAP.find(historic="castle")[0].rings[0]], -.4)                    # (under the houses: no ward, no hill)
SH = 4.4                                                                 # a storey one can climb to
# each house: its outline on the plan, its storeys, how steep its roof is, whether its top is timber-framed; the corners that carry a turret; the rooms one can enter
HOUSES = {
    "Ruebenach north": dict(P=[(-9.5, -21.1), (.1, -22.2), (1.6, -13.4), (-3.5, -14.0), (-10.1, -14.7)], st=[SH, SH, 3.4, 3.4, 3.0], roof=10, timber=1, turrets=(0, 1)),
    "Rodendorf": dict(P=[(.1, -22.2), (7.1, -14.6), (12.5, -3.3), (1.2, -3.3), (-4.4, -2.7), (-3.5, -14.0), (1.6, -13.4)], st=[SH, SH, 3.6, 3.4, 3.2], roof=11, timber=1, turrets=(1, 2), door=3, stair=(7.6, -6.2), ridge=((3.4, -14), (3.6, -7.5))),
    "Ruebenach west": dict(P=[(-17.7, -13.1), (-10.1, -14.7), (-3.5, -14.0), (-4.4, -2.7), (-13.1, -4.3), (-15.6, -6.9)], st=[SH, SH, 3.6, 3.6, 3.4, 3.0], roof=11, timber=2, turrets=(0,)),
    "Platteltz": dict(P=[(-13.1, -4.3), (-4.4, -2.7), (-5.9, 6.7), (-14.96, 5.2)], st=[SH, SH, 3.8, 3.8, 3.6, 3.4, 3.0], roof=9, timber=1, turrets=(0, 1, 2, 3), corner=2.2),
    "Ruebenach": dict(P=[(-14.96, 5.2), (-5.9, 6.7), (-7.4, 16.1), (-9.7, 15.73), (-16.8, 14.6)], st=[SH, SH, 3.6, 3.4], roof=10, timber=1, turrets=(4,), door=1, stair=(-13.6, 12.2)),
    "little house": dict(P=[(-18.0, 14.4), (-16.8, 14.6), (-9.7, 15.73), (-11.6, 24.3), (-19.9, 23.1)], st=[SH, SH, 3.4], roof=8, timber=1, turrets=(0,)),
    "Kempenich": dict(P=[(-19.9, 23.1), (-11.6, 24.3), (-6.9, 25.4), (-3.6, 29.9), (-3.1, 33.8), (-5.0, 36.1), (-7.4, 42.0), (-13.1, 41.1), (-20.4, 31.6)], st=[SH, SH, 3.6, 3.6, 3.2], roof=11, timber=1, turrets=(6, 8), door=2, stair=(-8.3, 36.8)),
    "Rodendorf east": dict(P=[(12.5, -3.3), (14.5, 3.1), (15.1, 12.0), (5.1, 10.0), (5.8, 1.4), (1.2, -3.3)], st=[SH, SH, 3.6, 3.6, 3.4, 3.0], roof=11, timber=1, turrets=(1,), ridge=((10, 2), (10.2, 8))),
    "Kempenich east": dict(P=[(15.1, 12.0), (15.7, 21.9), (-1.9, 21.4), (-.8, 15.3), (4.8, 16.1), (5.1, 10.0)], st=[SH, SH, 3.4, 3.2], roof=10, timber=1, turrets=(1,), ridge=((3.5, 18.8), (10.6, 17))),
    "Kempenich south": dict(P=[(15.7, 21.9), (9.2, 34.5), (3.5, 33.0), (-3.0, 26.9), (-1.9, 21.4)], st=[SH, SH, 3.4, 3.4, 3.2], roof=11, timber=1, turrets=(1,)),
}
GATE = ((5.6, 38.8), (9.2, 34.5)); WALLSOUTH = [(-3.1, 33.8), (5.6, 38.8), (3.8, 41.6), (-5.0, 36.1)]
COURT = [(-4.4, -2.7), (1.2, -3.3), (5.8, 1.4), (5.1, 10.0), (4.8, 16.1), (-.8, 15.3), (-1.9, 21.4), (-3.0, 26.9), (3.5, 33.0), (9.2, 34.5), (5.6, 38.8), (-3.1, 33.8), (-3.6, 29.9), (-6.9, 25.4), (-11.6, 24.3), (-9.7, 15.73), (-7.4, 16.1), (-5.9, 6.7)]
WAY = [(-3.6, -62.9), (-2.0, -76), (8, -92), (26, -101), (52, -101), (76, -94)]      # (the way down from the neck of the rock)
TOP = lambda h: C0 + sum(h["st"])
FLOOR = lambda h, k: C0 + sum(h["st"][:k])


def shared(name, p, q):
    """how high the house beyond an edge stands, 0 where the edge is free"""
    return max([TOP(o) for n, o in HOUSES.items() if n != name for a, b in zip(o["P"], o["P"][1:] + o["P"][:1]) if math.dist(a, q) < .01 and math.dist(b, p) < .01], default=0)


def houses(W):
    Y = W.Y
    for name, h in HOUSES.items():
        P, n = h["P"], len(h["P"]); top = TOP(h); K = len(h["st"]); tim = K - h["timber"]; yt = FLOOR(h, tim); G = [sum(p[0] for p in P) / n, sum(p[1] for p in P) / n]; s = 1 if area(P) > 0 else -1
        J = offset(P, .22); IN = offset(P, -.95); nb = [shared(name, p, q) for p, q in zip(P, P[1:] + P[:1])]
        for i in range(n):                                                # (stone below, timber framing standing out above; no face where the next house stands against it)
            y0 = max(H0 - 1.2, nb[i] - .6); skip = [j for j in range(n) if j != i]
            if y0 < yt - .05: W.ring(P, y0, yt, "stone", skip=skip, bands=[(C0 + 1.0, "foot stone")] if y0 < C0 else ())
            if y0 < top - .05: W.ring(J, max(yt, y0), top, "timber", skip=skip)
        u = Buf()
        for p, q, a, b in zip(P, P[1:] + P[:1], J, J[1:] + J[:1]): u.poly([(*_y(p, yt),), (*_y(q, yt),), (*_y(b, yt),), (*_y(a, yt),)], (0, -1, 0))
        Y.put("beam", "jetties' undersides", u)
        rooms = 2 if "door" in h else 0
        for k in range(K): W.ring(IN if k < tim else offset(P, -.4), FLOOR(h, k) + (.0 if k < rooms else .02), FLOOR(h, k + 1) - .3, "room" if k < rooms else "dark", out=False)
        for i, (p, q) in enumerate(zip(P, P[1:] + P[:1])):
            L = math.dist(p, q); d = ((q[1] - p[1]) / L * s, -(q[0] - p[0]) / L * s); e = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            if h.get("door") == i: W.op((m[0] - d[0] * .45, m[1] - d[1] * .45), d, 1.3, C0, C0 + 2.1, "point", reach=(.8, .8), role="dressed", floor=C0, door="oak", dress=[frame])
            c = h.get("corner", 1.5); a_, b_ = ((v[0] - m[0]) * e[0] + (v[1] - m[1]) * e[1] for v in (IN[i], IN[(i + 1) % n])); lo, hi = max(-L / 2 + c, a_ + .75), min(L / 2 - c, b_ - .75); free = hi - lo; cnt = int(free / 2.9) + (free > 1.4)      # (no window where a sharp corner leaves no room behind it)
            for k in range(K):
                y = FLOOR(h, k); t = k >= tim; off = .2 if t else 0
                if y + 1 < nb[i]: continue
                for j in range(cnt):
                    u_ = lo + free * (j + .5) / cnt
                    if k == 0 and h.get("door") == i and abs(u_) < 1.8: continue
                    x, z = m[0] + e[0] * u_, m[1] + e[1] * u_
                    if buried((x + d[0] * .8, z + d[1] * .8), name, y + 1): continue
                    w, hh, sill = (.42, .9, 1.9) if k == 0 else (1.25, 1.55, .95) if not t else (1.0, 1.15, .85)
                    W.op((x - d[0] * (.45 - off), z - d[1] * (.45 - off)), d, w, y + sill, y + sill + hh, "flat", reach=(.8, .8), role="dressed" if not t else "beam", dress=[lambda Y, o, t=t, k=k: (window(Y, o), None if t else frame(Y, o))])
        roof(Y, name, h, J, top); Y.put("dark", "lofts' floors", slab(offset(P, -.3), top - .45, top - .16))
        for i in h["turrets"]: turret(Y, P[i], G, top, tall=name in ("Platteltz", "Rodendorf"))


_y = lambda p, y: (p[0], y, p[1])
def buried(p, name, y): return any(n != name and inside_poly(p, o["P"]) and TOP(o) + o["roof"] * .5 > y for n, o in HOUSES.items()) or inside_poly(p, WALLSOUTH) and y < C0 + 7


def window(Y, o):
    w, h = o.w, o.spring - o.sill; k = (r4(w), r4(h)); p = o.place(o.t1 - .2, o.sill); big = w > .6
    def bars(): m = M3(); [m.block(a, b, -.05, .05, c, d) for a, b, c, d in ((-w / 2, -w / 2 + .07, 0, h), (w / 2 - .07, w / 2, 0, h), (-w / 2, w / 2, 0, .07), (-w / 2, w / 2, h - .07, h), *(((-.05, .05, 0, h), (-w / 2, w / 2, h * .62, h * .62 + .07)) if big else ()))]; return m
    def pane(): b = Buf(); b.poly([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)], (0, 0, 1)); return b
    Y.share("sash", "window frames", k, bars, p); Y.share("pane", "window panes", k, pane, p)


def frame(Y, o):
    """dressed red stone round an opening"""
    w = o.w; L = [(u, y - o.sill) for u, y in o.line]
    def make():
        m = M3(); big = o.top - o.sill > 1; e = .17
        out = [(u + (-e if u < -.01 else e if u > .01 else 0) * (1 if abs(u) > w * .3 else abs(u) / w * 2), y + (e if y > .3 else 0)) for u, y in L]
        for a, b, c, d in zip(L, L[1:], out, out[1:]): m.rings([[(*a, z), (*b, z), (*d, z), (*c, z)] for z in (-.06, .06)])
        if o.sill > C0 + .5: m.block(-w / 2 - .25, w / 2 + .25, -.06, .14, -.16, 0)
        return m
    Y.share("dressed", "stone frames", (r4(w), r4(o.top - o.sill), o.sill > C0 + .5), make, o.place(o.t1, o.sill))


def roof(Y, name, h, P, top):
    """a steep slate roof: every eave runs up to the nearer end of the ridge"""
    R = offset(P, .35); n = len(P); g = (sum(p[0] for p in P) / n, sum(p[1] for p in P) / n); y1 = top + h["roof"]
    if "ridge" in h: a, b = h["ridge"]
    else: i = max(range(n), key=lambda i: math.dist(P[i], P[(i + 1) % n])); p, q = P[i], P[(i + 1) % n]; L = math.dist(p, q); e = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); k = max(.3, L / 2 - 4.4); a, b = ((g[0] - e[0] * k, g[1] - e[1] * k), (g[0] + e[0] * k, g[1] + e[1] * k))
    near = lambda p: a if math.dist(p, a) < math.dist(p, b) else b; B = Buf()
    for p, q in zip(R, R[1:] + R[:1]):
        u, v = near(p), near(q); N = ((p[0] + q[0]) / 2 - (u[0] + v[0]) / 2, 3, (p[1] + q[1]) / 2 - (u[1] + v[1]) / 2); B.poly([_y(p, top - .15), _y(q, top - .15), _y(v, y1)], N)
        if u != v: B.poly([_y(p, top - .15), _y(v, y1), _y(u, y1)], N)
    B.flat(R, top - .15, up=False); Y.put("slate", "great roofs", B); m = M3(); m.beam(_y(a, y1), _y(b, y1), .28, .2)
    for c in (a, b): m.lathe([(.12, y1 - .1), (.05, y1 + .5), (.16, y1 + .65), (.03, y1 + .8), (.02, y1 + 1.7)], 6, *c)
    Y.put("lead", "ridges and finials", m)
    R_ = random.Random(len(name) + n); long = sorted(range(n), key=lambda i: -math.dist(P[i], P[(i + 1) % n]))[:3]
    for i in long:                                                        # (a slated dormer on the longer sides, a chimney by the ridge)
        p, q = P[i], P[(i + 1) % n]; L = math.dist(p, q); s = 1 if area(P) > 0 else -1; d = ((q[1] - p[1]) / L * s, -(q[0] - p[0]) / L * s); m_ = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        run = abs((m_[0] - c[0]) * d[0] + (m_[1] - c[1]) * d[1]); k = h["roof"] / max(run, 1); at = (m_[0] - d[0] * 1.0, m_[1] - d[1] * 1.0)
        if run > 2.5 and not buried((m_[0] + d[0], m_[1] + d[1]), name, top): yaw = facing(d); Y.share("slate", "dormers' roofs", 0, lambda: spire([(-.8, .1), (.8, .1), (.8, -1.5), (-.8, -1.5)], 1.5, 3.3, apex=(0, -.6), eave=.12), SITE.place(at[0], top + .9, at[1], yaw)); Y.share("beam", "dormers", 0, dormer, SITE.place(at[0], top + .9, at[1], yaw))
    c = (a[0] * .7 + b[0] * .3 + .5, a[1] * .7 + b[1] * .3 + .4); k = M3(); k.box(*c, .8, .8, y1 - 3.5, y1 + 1.5); k.box(*c, 1.0, 1.0, y1 + 1.2, y1 + 1.4); Y.put("plaster", "chimneys", k)


def dormer(): m = M3(); m.block(-.65, .65, -1.4, 0, -.9, 1.5); [m.block(a, b, 0, .06, c, d) for a, b, c, d in ((-.65, -.5, 0, 1.5), (.5, .65, 0, 1.5), (-.65, .65, 1.35, 1.5), (-.65, .65, .2, .34), (-.05, .05, .2, 1.4))]; return m


def turret(Y, p, G, top, tall=False):
    """an eight-sided oriel on a corner: a moulded foot, framed walls, a slender cap"""
    l = math.dist(p, G); c = (p[0] + (G[0] - p[0]) / l * .25, p[1] + (G[1] - p[1]) / l * .25); R, y = 1.35, top - 3.4; h = 5.6 if tall else 4.6; f = SITE.place(c[0], y, c[1])
    foot = M3().lathe([(.05, -2.2), (.35, -1.9), (.5, -1.4), (.95, -.9), (1.05, -.4), (R, -.15), (R, .0)], 8); Y.share("dressed", "turrets' feet", 0, lambda: foot, f)
    oct_ = [(R * math.cos(PI / 4 * (i + .5)), R * math.sin(PI / 4 * (i + .5))) for i in range(8)]; b = Buf()
    def body():
        for (x0, z0), (x1, z1) in zip(oct_, oct_[1:] + oct_[:1]): b.poly([(x0, 0, z0), (x1, 0, z1), (x1, h, z1), (x0, h, z0)], (x0 + x1, 0, z0 + z1))
        return b
    def frames():
        m = M3()
        for (x0, z0), (x1, z1) in zip(oct_, oct_[1:] + oct_[:1]):
            m.beam((x0, 0, z0), (x0, h, z0), .2, .2); [m.beam((x0, v, z0), (x1, v, z1), .14, .16) for v in (.1, .95, h - 1.2, h - .1)]; m.beam((x0, .1, z0), ((x0 + x1) / 2, .95, (z0 + z1) / 2), .1, .1); m.beam((x1, .1, z1), ((x0 + x1) / 2, .95, (z0 + z1) / 2), .1, .1)
        return m
    def panes_():
        g = Buf()
        for (x0, z0), (x1, z1) in zip(oct_, oct_[1:] + oct_[:1]): q = lambda t, v: ((x0 + (x1 - x0) * t) * 1.02, v, (z0 + (z1 - z0) * t) * 1.02); g.poly([q(.28, 1.1), q(.72, 1.1), q(.72, h - 1.4), q(.28, h - 1.4)], (x0 + x1, 0, z0 + z1))
        return g
    Y.share("plaster", "turrets' walls", h, body, f); Y.share("beam", "turrets' frames", h, frames, f); Y.share("pane", "turrets' panes", h, panes_, f)
    Y.share("slate", "turrets' caps", h, lambda: M3().lathe([(1.66, h - .2), (1.62, h), (1.0, h + 1.5), (.45, h + 3.9), (.04, h + 6.4)], 8), f); Y.share("lead", "turrets' finials", h, lambda: M3().lathe([(.05, h + 6.2), (.14, h + 6.6), (.03, h + 6.8), (.02, h + 7.7)], 6), f)


def across(P, step):
    """parallel lines running east, over the outline P from wall to wall"""
    z0, z1 = min(p[1] for p in P), max(p[1] for p in P); n = int((z1 - z0) / step)
    for z in (z0 + (z1 - z0) * (i + .5) / n for i in range(n)):
        xs = sorted(p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1]) for p, q in zip(P, P[1:] + P[:1]) if (p[1] > z) != (q[1] > z))
        yield from (((a, z), (b, z)) for a, b in zip(xs[::2], xs[1::2]) if b - a > .5)


EXTRA = []
def inside(Y):
    """two storeys of three houses: floors, the spiral between them, furniture"""
    n, land = 25, 50; turn = (720 - 30 - 25) / n
    for name, h in HOUSES.items():
        if "door" not in h: continue
        IN = offset(h["P"], -.93); c = h["stair"]; g = (sum(p[0] for p in h["P"]) / len(h["P"]), sum(p[1] for p in h["P"]) / len(h["P"])); b = math.degrees(math.atan2(g[0] - c[0], g[1] - c[1]))
        hole = [(c[0] + 1.3 * math.cos(2 * PI * i / 24), c[1] + 1.3 * math.sin(2 * PI * i / 24)) for i in range(24)]
        Y.put("hall floor", f"{name}'s hall floor", slab(IN, C0 - .3, C0), walked=True); Y.put("boards", f"{name}'s chamber floor", slab(IN, C0 + SH - .3, C0 + SH, [hole]), walked=True); u = Buf(); u.flat(IN, C0 + 2 * SH - .3, False); Y.put("ceiling", "chambers' ceilings", u)
        m = M3(); A = [math.radians(b + a) for a in range(32, 330, 14)]; at = lambda a, y: (c[0] + 1.33 * math.sin(a), C0 + SH + y, c[1] + 1.33 * math.cos(a)); [m.beam(at(a, .95), at(a2, .95), .07, .07) for a, a2 in zip(A, A[1:])]; [m.beam(at(a, 0), at(a, .95), .05, .05) for a in A]; Y.put("beam", "rails round the stairs", m)
        e = math.radians(b + 25); g_ = lambda r, v: (c[0] + r * math.sin(e), C0 + SH + v, c[1] + r * math.cos(e)); q = M3(); [q.beam(g_(.15, v), g_(1.24, v), .05, .05) for v in (.5, .95)]; q.beam(g_(.8, 0), g_(.8, .95), .05, .05); Y.put("beam", "stairs' end rails", q)
        EXTRA.append((f"{name}'s stair", {"type": "spiral-stair", "radius": 1.25, "newel": .15, "turn": r4(turn), "top": SH, "steps": n, "soffit": .16, "landing": r4(math.radians(land) * .7), "at": [[c[0], C0, c[1], r4(math.radians(b + 30))]]}, None))
        t = M3(); [t.beam(_y(p, C0 + 2 * SH - .45), _y(q, C0 + 2 * SH - .45), .26, .3) for p, q in across(IN, 1.6)]; Y.put("beam", "chambers' ceiling beams", t)
    F = lambda item, *at: EXTRA.append((f"furniture {len(EXTRA)}", {"type": "item", "item": f"items/furniture/{item}", "at": [[r4(v) for v in p] for p in at]}, None))
    y0, y1 = C0, C0 + SH
    F("refectory-table", (1.0, y0, -9.0, 0)); F("bench", (1.0, y0, -8.0, 0), (1.0, y0, -10.0, 0)); F("armoire", (-2.0, y0, -12.3, 0)); F("gothic-chest", (4.5, y0, -15.6, .8))
    F("trestle-table", (0, y1, -8.0, 0), (3.2, y1, -12.0, 0)); F("gothic-chair", (0, y1, -9.1, 0), (3.2, y1, -13.1, 0)); F("gothic-chest", (-2.3, y1, -11, PI / 2))
    F("gothic-chest", (-11.0, y0, 7.2, 0)); F("refectory-table", (-10.6, y0, 10.6, 0)); F("four-poster", (-9.0, y1, 9.0, 0)); F("gothic-chair", (-11.8, y1, 7.6, 0)); F("gothic-chest", (-9.0, y1, 13.6, PI))
    F("refectory-table", (-12.0, y0, 30.0, 0)); F("bench", (-12.0, y0, 31.0, 0), (-12.0, y0, 29.0, 0)); F("armoire", (-16.5, y0, 27, PI / 2)); F("four-poster", (-14.0, y1, 31.5, PI / 2)); F("bureau", (-10.5, y1, 27.0, 0))


def ward(W):
    """the court, the gate and the wall on its south, the wall round the rock with its parapet, the paved way down"""
    Y = W.Y; Y.put("cobbles", "the court", slab(offset(COURT, .5), H0 - .2, C0), walked=True, about="the one court, a crack between the houses")
    Y.put("ward", "the ward round the houses", slab(offset(RING, -.3), H0 - .5, H0, [UNDER]), walked=True)
    R = offset(RING, .0); i0 = next(i for i, p in enumerate(RING) if math.dist(p, (.2, -63.0)) < .2); gate = {i0, (i0 + 1) % len(R)}      # (open at the neck, where the way comes in)
    for P, out in ((R, True), (offset(RING, -.6), False)): W.ring(P, H0 - 7.0 if out else H0 - .1, H0 + 1.05, "foot stone", out=out, skip=gate)
    t = Buf(); I = offset(RING, -.6)
    for i in range(len(R)):
        if i not in gate: j = (i + 1) % len(R); t.poly([_y(R[i], H0 + 1.05), _y(R[j], H0 + 1.05), _y(I[j], H0 + 1.05), _y(I[i], H0 + 1.05)], (0, 1, 0))
    Y.put("dressed", "the ward wall's coping", t)
    # the south wall and the gate into the court
    W.ring(WALLSOUTH, H0 - 1, C0 + 7.0, "stone"); W.ring(offset(WALLSOUTH, -.8), C0, C0 + 6.5, "dark", out=False); Y.put("dark", "lofts' floors", slab(offset(WALLSOUTH, -.3), C0 + 6.6, C0 + 6.88)); Y.put("slate", "the south range's roof", spire(WALLSOUTH, C0 + 6.9, C0 + 11.0, eave=.3))
    for f in (.3, .7): p = [WALLSOUTH[0][k] * (1 - f) + WALLSOUTH[1][k] * f for k in (0, 1)]; q = [WALLSOUTH[3][k] * (1 - f) + WALLSOUTH[2][k] * f for k in (0, 1)]; [W.op(tuple(a), d, .9, C0 + 4.0, C0 + 5.2, "flat", reach=(1.0, .9), role="dressed", dress=[lambda Y, o: (window(Y, o), frame(Y, o))]) for a, d in ((p, (4.99, -8.7)), (q, (-5.5, 8.8)))]
    a, b = GATE; L = math.dist(a, b); d = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); G = [(a[0] - d[0] * .7, a[1] - d[1] * .7), (b[0] - d[0] * .7, b[1] - d[1] * .7), (b[0] + d[0] * .7, b[1] + d[1] * .7), (a[0] + d[0] * .7, a[1] + d[1] * .7)]; G = [(x + (b[0] - a[0]) / L * s * .25, z + (b[1] - a[1]) / L * s * .25) for (x, z), s in zip(G, (-1, 1, 1, -1))]
    W.ring(G, H0 - 1, C0 + 5.4, "stone", skip=(1, 3)); W.op(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), d, 2.9, C0, C0 + 2.7, "semi", reach=(1.2, 1.2), role="dressed", floor=C0, dress=[frame]); u = Buf(); u.flat(G, C0 + 5.4); Y.put("dressed", "the gate's coping", u); m = M3(); [m.box(G[0][0] * (1 - f) + G[1][0] * f + (G[3][0] - G[0][0]) / 2, G[0][1] * (1 - f) + G[1][1] * f + (G[3][1] - G[0][1]) / 2, .85, .85, C0 + 5.4, C0 + 6.3) for f in (.12, .5, .88)]; Y.put("stone", "the gate's merlons", m)
    # the way down
    Z = [0]; [Z.append(Z[-1] + math.dist(p, q)) for p, q in zip(WAY, WAY[1:])]; w = M3(); y = lambda s: H0 * (1 - s / Z[-1]); O = [offset(WAY, s * 2.3, closed=False) for s in (1, -1)]
    fine = [(i, t / 4) for i in range(len(WAY) - 1) for t in range(4)] + [(len(WAY) - 2, 1)]; g = lambda S, i, t: (S[i][0] * (1 - t) + S[i + 1][0] * t, S[i][1] * (1 - t) + S[i + 1][1] * t); E = lambda i, t: y(Z[i] * (1 - t) + Z[i + 1] * t)
    w.rings([[(*g(O[0], i, t)[:1], E(i, t) + dy, g(O[0], i, t)[1]) for dy in (-3.0 if E(i, t) > 2 else -.3, 0)] + [(g(O[1], i, t)[0], E(i, t) + dy, g(O[1], i, t)[1]) for dy in (0, -3.0 if E(i, t) > 2 else -.3)] for i, t in fine]); Y.put("cobbles", "the way up", w, walked=True, about="the paved way up the neck of the rock")
    for s in (0, 1): k = M3(); k.rings([[(p[0] + (c[0] - p[0]) * f, E(i, t) + dy, p[1] + (c[1] - p[1]) * f) for f, dy in ((0, -.3), (0, .8), (.1, .8), (.1, -.3))] for i, t in fine for p, c in [(g(O[s], i, t), g(WAY, i, t))]]); Y.put("foot stone", "the way's walls", k)


def ground(D):
    near = lambda p, a, b: (lambda t: (math.dist(p, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)), t))(min(1, max(0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2)))
    Z = [0]; [Z.append(Z[-1] + math.dist(p, q)) for p, q in zip(WAY, WAY[1:])]
    def f(x, z):
        d = 0 if inside_poly((x, z), RING) else min(near((x, z), a, b)[0] for a, b in zip(RING, RING[1:] + RING[:1]))
        w = .5 * math.sin(x * .21 + z * .13) + .4 * math.sin(z * .31 - x * .17); h = H0 - .9 if d == 0 else max(0, (H0 - 1.4) * max(0, 1 - d / (30 + 5 * w)) ** 1.5 + (.6 * w if d < 24 else 0))
        r, s = min((near((x, z), a, b)[0], H0 * (1 - (Z[i] + near((x, z), a, b)[1] * (Z[i + 1] - Z[i])) / Z[-1])) for i, (a, b) in enumerate(zip(WAY, WAY[1:])))
        road = max(0, s - .5 - max(0, r - 3.6) * .75); return road if r < 4.6 else max(h, road)
    G = crag(D.add, "the hill", f, (-78, -116, 88, 98), 2.5, steep=.62, ledge=1.6, base=-1.0, seed=12, keep=lambda x, z: not inside_poly((x, z), RING) or min(near((x, z), a, b)[0] for a, b in zip(RING, RING[1:] + RING[:1])) < 3, about="the top of the rock the Elzbach winds round, wooded", rock_about="its schist, bare where it is steep")
    R = random.Random(7); T = []
    while len(T) < 80:
        x, z = R.uniform(-70, 80), R.uniform(-108, 90); d = 0 if inside_poly((x, z), RING) else min(near((x, z), a, b)[0] for a, b in zip(RING, RING[1:] + RING[:1])); r = min(near((x, z), a, b)[0] for a, b in zip(WAY, WAY[1:]))
        if d > 11 and r > 7 and all(math.dist((x, z), t[::2]) > 7 for t in T): T.append((x, f(x, z) - .6, z))
    plant(D, "broadleaf", T, name="beech")


ABOUT = ("BURG ELTZ, near the Moselle: begun about 1157 on a rock the Elzbach winds round on three sides, held ever since by the one family of Eltz, which parted in 1268 into three lines that went on sharing the castle. So its houses -- the keep Platteltz, "
         "Ruebenach, Rodendorf, Kempenich -- stand wall to wall round a single narrow court, quarry stone below, timber framing and corner turrets above, steep slate roofs up to 35 m. It was never taken or burnt. One climbs the paved way, goes round under the eastern houses to the gate, "
         "and from the court into three of the houses. The plan (c) OpenStreetMap contributors, ODbL 1.0. What is estimated: code/tools/archgen/burg_eltz.py")
def rules(role):
    R = []
    def add(r, pattern=None, palette=None, **k): R.append({"parts": sorted(role[r]), **({"pattern": pattern} if pattern else {}), **({"palette": palette} if palette else {}), **k})
    add("stone", "stone/rubble", ["#b9a88a", "#a5947a", "#c9bb9f", "#8a7c67"], scale=.7); add("foot stone", "stone/rubble", ["#8f8471", "#7d7362", "#a19682", "#6a6153"]); add("timber", "timber/frame", "frame-oxblood"); add("slate", "roofs/slate", "slate"); add("lead", "roofs/sheet metal", "lead")
    add("cobbles", "floors/sampietrini", "fieldstone", scale=1.4); add("ward", "floors/sampietrini", "fieldstone", scale=2); add("hall floor", "floors/flagstones", "sandstone-grey"); add("boards", "timber/boards", "oak"); add("threshold", "floors/flagstones", "sandstone-grey")
    for r, c, a in (("dressed", "#a9745c", "#95634d"), ("beam", "#6b3a2a", "#573023"), ("plaster", "#ddd3bd", "#cbc0a8"), ("room", "#e3dac6", "#d4c9b2"), ("ceiling", "#d9cfb8", "#c6bba2"), ("dark", "#3a3430", "#2f2a27"), ("sash", "#e7e0d0", "#d3cbb9"), ("pane", "#5a6a74", "#4a5963")): add(r, color=c, accent=a, pat="plain")
    return R + [{"parts": ["the hill rock"], "pattern": "stone/rock face", "palette": "fieldstone", "scale": 2.5}, {"parts": ["beech crowns"], "pattern": "materials/grass", "palette": ["#5d7d3f", "#4d6b33", "#6f904f", "#3f572a"]}, {"parts": ["beech trunks"], "color": "#6d6656"},
                {"parts": ["the hill"], "pattern": "materials/grass", "palette": "lawn", "scale": 3}, {"parts": [n for n, *_ in EXTRA if n.endswith("stair")], "pattern": "stone/ashlar", "palette": "sandstone-grey"}]


def write(Y, doors):
    D = Doc(); ground(D); foot = lambda d: (min(d["verts"][1::3]) if d["type"] == "mesh" else 0) + min(a[1] for a in d["at"]) - (.3 if d.get("walked") else 0)
    late = lambda n: n.startswith("dormers") and 9 or n.startswith(("turrets' feet", "dark")) and 4 or 0
    for n, d, about in sorted([*Y.parts, *EXTRA], key=lambda p: foot(p[1]) + late(p[0])): D.add(n, d, about)
    for name, h in HOUSES.items():
        if "door" in h: D.add(f"room: {name}", {"type": "interior", "plan": {"points": [[r4(x), r4(z)] for x, z in offset(h["P"], -.95)]}, "height": 2 * SH - .25, "at": [[0, r4(C0 - .05), 0, 0]]})
    D.add("doors", {"type": "marker", "role": "door", "at": [d[0] for d in doors], "data": {"w": [r4(d[1]) for d in doors], "h": [r4(d[2]) for d in doors]}})
    D.write("assets/architecture/burg-eltz.json", "Burg Eltz", ABOUT, params={"detail": 4}, railing=False, era="1157-1661", region="Germany, Rhineland", signature=["great roofs", "turrets' caps", "the hill rock"])
    write_json("assets/finishes/burg-eltz.json", {"name": "Burg Eltz", "building": "architecture/burg-eltz", "_about": "Burg Eltz: quarry stone, red timber framing in pale plaster, slate (code/tools/archgen/burg_eltz.py).", "stone": {"color": "#b9a88a", "accent": "#a5947a", "pat": "ashlar"}, "rules": rules(Y.role)})
    write_json("assets/doors/burg-eltz.json", {"name": "Burg Eltz: doors", "building": "burg-eltz", "_about": "the oak doors of the three houses one can enter from the court", "doors": [{"markers": True, "near": [[d[0][0], d[0][2]] for d in doors], "look": "panel", "color": "#5a412c", "accent": "#443020", "leaves": 1}]})
    index_add(("Architecture", "architecture/burg-eltz"), ("Finishes", "finishes/burg-eltz"), ("Doors", "doors/burg-eltz")); print("parts", len(D.parts))


if __name__ == "__main__":
    Y = Yard(); W = Walls(Y); houses(W); ward(W); W.finish(); inside(Y); Y.flush(); write(Y, W.doors)
