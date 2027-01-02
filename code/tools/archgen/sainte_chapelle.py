#!/usr/bin/env python3
"""THE SAINTE-CHAPELLE, Paris (1242-48), Louis IX's chapel for the Crown of Thorns.                 python3 code/tools/archgen/sainte_chapelle.py

THE FRAME: +z WEST (the porch), +x SOUTH, y 0 the court. The pieces are aachen_kit's (vaults over any plan, tracery, pinnacles), the masonry pena_kit's Walls.
MEASURED: 36 x 17 m, 42.5 m to the ridge, 75 m to the spire's tip (33.25 m of spire); the upper chapel 33 x 10.7 m and 20.5 m high, the lower 6.6 m; four bays and a
chevet of seven sides; windows 15.35 x 4.70 m in the nave, 13.45 m high in the chevet; the rose 9 m.
ESTIMATED: the bays' 6.3 m, every thickness, the turrets' stairs (entered from the porch here; in truth from the west bay), the tribune of the relics.
NOT BUILT: the Palais de Justice round it, Louis XI's oratory and the sacristy's passage on the north, the reliefs of the portals."""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aachen_kit import (PI, SITE, M3, Buf, Walls, Yard, POINT, along, balustrade, barb, buttress, cells, circle, column, crocket, ellipsoid, facing, head, hoop,
                        join, lancet, moulding, offset, pinnacle, r4, ribs, slab, tracery, tube, window)
from aachen_choir import canopy, console, gargoyle
from kit import Doc, index_add, write_json
from paintkit import add_patterns
from pena_kit import Frame
from statuary import statue

F, Y2, PT, EAVE, RIDGE, TIP = .15, 7.5, 16.5, 29.2, 42.5, 75.0           # the two chapels' floors, the porch's terrace, the eaves, the ridge, the spire
B, BAY, T, ZA = 5.35, 6.3, 1.0, -9.5                                     # half the width, a bay, the wall; where the chevet begins
ZW, ZF, ZP = ZA + 4 * BAY, ZA + 4 * BAY + 1.2, 21.3                      # the west wall inside and out, the porch's front
RA = B / math.cos(PI / 12); ZC = ZA - RA * math.sin(PI / 12)             # the chevet: seven sides of a dodecagon
chevet = lambda r: [(r * math.sin(a), ZC - r * math.cos(a)) for a in (math.radians(d) for d in range(105, -106, -30))]
bays = lambda x: [(x, ZW - BAY * k) for k in range(4)]
C = [*bays(B), *chevet(RA), *bays(-B)[::-1]]; N = len(C)                 # corners: 0-3 the south bays, 4-11 the chevet, 12-15 the north bays
TC, TA = (7.0, ZF + .75), 1.65; WELL, SR = 1.22, 1.2                      # a turret's middle and half width, its well, its stair
octagon = lambda s, a=TA: [(s * TC[0] + a / math.cos(PI / 8) * math.cos(PI / 8 + PI / 4 * i), TC[1] + a / math.cos(PI / 8) * math.sin(PI / 8 + PI / 4 * i)) for i in range(8)]
PH, PZ = B, ZP - .9                                                      # the porch's rooms
PROOM = [(PH, ZF), (-PH, ZF), (-PH, PZ), (PH, PZ)]
PF = POINT(.95); PB = [(-PH, -2.62), (-2.62, 2.62), (2.62, PH)]


def outline(low):
    """the whole mass seen from outside: chapel, turrets, and under the terrace the porch"""
    o = offset(C, T); x0, x1, d = TC[0] - TA, TC[0] + TA, TA * math.tan(PI / 8); xo = B + T; z = TC[1]
    half = [(xo, z - TA), (TC[0] + d, z - TA), (x1, z - d), (x1, z + d), (TC[0] + d, z + TA)] + ([(xo, z + TA), (xo, ZP)] if low else [(TC[0] - d, z + TA), (x0, z + d), (x0, ZF)])
    return [*[(-x, q) for x, q in half], *half[::-1], *o[1:15]]


def well(s):
    """a turret's well, flat where its doors are"""
    h = .44; a = [180 + k for k in (-21, 21, 42, 63, 84, 105, 126, 147, 168, 189, 210, 231, 252, 273, 294, 318)]
    return [(s * (TC[0] + WELL * math.cos(math.radians(q))), TC[1] + WELL * math.sin(math.radians(q))) for q in a]


def room(W, P, y0, y1, role, **k): W.ring(P, y0, y1, role, out=False, **k)
def floor(Y, role, name, P, y0, y1, about=None): Y.put(role, name, slab(P, y0, y1), about=about, walked=True)


def masonry(W):
    Y = W.Y
    W.ring(outline(True), 0, PT, "ashlar", bands=[(.9, "base")]); W.ring(outline(False), PT, EAVE, "ashlar")
    for s in (1, -1): W.ring(octagon(s), EAVE, EAVE + 3.4, "ashlar")
    room(W, C, F, 6.95, "lower wall"); room(W, C, Y2, 28.2, "upper wall", bands=[(Y2 + 3.5, "dado")])
    room(W, PROOM, F, 7.0, "porch wall"); room(W, PROOM, Y2, 15.9, "porch wall")
    # the porch's arches, two portals, the rose
    for y, spc, sps, sill in ((F, 2.9, 4.2, F), (Y2, 11.3, 12.5, Y2 + 1.0)):
        for x, w, sp in ((0, 4.1, spc), (4.0, 2.2, sps), (-4.0, 2.2, sps)): W.op((x, ZP - .45), (0, 1), w, sill, sp, "point", reach=(.8, .8), role="ashlar", floor=y, dress=[hood])
        for s in (1, -1): W.op((s * (B + .5), ZP - 1.45), (s, 0), .9, sill, sps, "point", reach=(.8, .8), role="ashlar", floor=y)
    for y, sp in ((F, 3.3), (Y2, 11.9)): W.op((0, ZW + .6), (0, 1), 3.3, y, sp, "point", reach=(.9, .9), role="portal stone", floor=y, dress=[lambda Y, o, y=y: portal(Y, o, y)])
    W.op((0, ZW + .6), (0, 1), 8.6, 22.0, 22.0, "round", reach=(.9, .9), role="ashlar", dress=[rose])
    # the windows: fifteen above, as many small ones below
    for i in range(N - 1):
        p, q = C[i], C[i + 1]; m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); d = (q[1] - p[1], p[0] - q[0]); d = d if d[0] * m[0] + d[1] * (m[1] - ZC) > 0 or abs(d[1]) < 1e-9 and d[0] * m[0] > 0 else (-d[0], -d[1])
        L = math.hypot(*d); n = (d[0] / L, d[1] / L); m = (m[0] + n[0] * T / 2, m[1] + n[1] * T / 2); nave = L > 5; w, k, sp = (4.7, 4, 22.55) if nave else (2.15, 2, 24.6)
        W.op(m, n, w, Y2 + 3.65, sp, "point", reach=(.8, .8), role="window stone", dress=[lambda Y, o, k=k, i=i: window(Y, o, k, tuple(Y2 + 3.65 + (o.spring - Y2 - 3.65) * j / 4 for j in (1, 2, 3)) if k == 2 else (Y2 + 7.4, Y2 + 11.2), seed=1, glass="glass story", headg="glass head"), wimperg])
        W.op(m, n, 3.0 if nave else 1.6, 2.7, 3.7 if nave else 4.4, "point", reach=(.8, .8), role="window stone", dress=[lambda Y, o, k=k: window(Y, o, 3 if k == 4 else 2, seed=1, glass="glass low", headg="glass head"), hood])
    # the turrets' stairs: from the porch to the upper porch and its terrace
    for s in (1, -1):
        R = well(s); room(W, R, F, PT + 2.9, "stair wall")
        for y in (F, Y2, PT): W.op((s * (TC[0] - TA + .25), TC[1]), (-s, 0), .78, y, y + 1.95, "point", reach=(.75, .9), role="stair wall", floor=y, door="oak")
        for y in (4.0, 11.5, 18.0, 23.5): W.op((s * (TC[0] + 1.4), TC[1]), (s, 0), .22, y, y + 1.2, "flat", reach=(.6, .6), role="stair wall") if y < PT + 1 else None


def hood(Y, o):
    k = r4(o.w); L = lambda e: [(u * (1 + 2 * e / o.w), y) for u, y in lancet(o.w, 0, .95, 12)]
    def make(): m = M3(); m.strip([(u, v + .16) for u, v in L(.2)], L(.03), -.05, .12); return m
    Y.share("carved stone", "hoods", k, make, o.place(o.t1, o.spring))


def wimperg(Y, o):
    """the gable over a window, its crockets, its finial over the balustrade"""
    nave = o.w > 3; w, y, h = (o.w / 2 + .45, o.spring + 1.2, 7.4) if nave else (1.25, o.spring + .6, 5.6)
    def make():
        m = M3(); barb(m, [(-w, 0), (0, h), (w, 0)], .24, .3); hoop(m, (0, h * .68), w * .2, .09, .18, 12)
        for s in (-1, 1): [crocket(m, s * w * (1 - t) + s * .1, h * t, 0, .26, s * .8, 0) for t in (.3, .45, .6, .75, .88)]
        m.lathe([(.05, h - .1), (.16, h + .1), (.06, h + .3), (.3, h + .6), (.06, h + .8), (.02, h + 1.1)], 6); return m
    Y.share("carved stone", "gables over the windows", r4(o.w), make, o.place(o.t1 + .1, y))


def portal(Y, o, y):
    """jambs with their shafts, the trumeau and its figure, the filled tympanum"""
    w, sp = o.w, o.spring - y; low = y < 1
    t = M3(); L = lancet(w, sp, .95, 14); t.strip(L, [(u, sp) for u, _ in L], -.12, .12); Y.put("gilt relief" if not low else "portal relief", "tympanum", t, [o.place((o.t0 + o.t1) / 2, y)])
    m = M3(); m.block(-w / 2, w / 2, -.2, .2, sp - .32, sp + .02); m.block(-.2, .2, -.2, .2, 0, sp - .32); m.box(0, .3, .5, .36, .0, 1.1); m.box(0, .28, .5, .4, sp - .75, sp - .32); Y.put("portal stone", "trumeau and lintel", m, [o.place((o.t0 + o.t1) / 2, y)])
    j = M3()
    for e, r in ((.16, .09), (.42, .11), (.7, .09)):
        for s in (-1, 1): j.lathe([(r * 1.6, 0), (r * 1.6, .35), (r, .45), (r, sp - .4), (r * 1.6, sp - .1), (r * 1.6, sp)], 6, s * (w / 2 + e), .05)
        barb(j, [(u * (1 + 2 * e / w), v) for u, v in lancet(w, sp, .95, 12)], r * 2, .24, .05)
    Y.put("portal stone", "portal's shafts and arches", j, [o.place(o.t1, y)])
    place = o.place((o.t0 + o.t1) / 2 + .3, y + 1.1); FIG.append((place[:3], "woman" if low else "man", place[3], 1.05))


def rose(Y, o):
    """the flamboyant rose of the 1490s: six great petals of flames about an eye"""
    m, R = M3(), o.w / 2; hoop(m, (0, 0), R - .1, .24, .4, 32); hoop(m, (0, 0), .62, .16, .32, 14); hoop(m, (0, 0), R * .62, .1, .24, 36)
    for i in range(6):
        a = PI / 3 * i; g = lambda r, t, a=a: (r * math.cos(a + t), r * math.sin(a + t)); k = [j / 8 for j in range(9)]
        barb(m, [g(.62 + (R - .7) * t, .42 * math.sin(PI * 2 * t)) for t in k], .16, .32)
        for off, q in ((.52, .34), (.26, .2), (.78, .2)): barb(m, [g(R * .2 * (off == .52) + R * .6 * (off != .52) + (R * (.8 if off == .52 else .38)) * t, off + q * .6 * math.sin(PI * 2 * t)) for t in k], .09, .24)
        for t in (.26, .78): hoop(m, g(R * .8, t), R * .1, .07, .2, 9)
    p = o.place((o.t0 + o.t1) / 2, 22.0); Y.put("window stone", "rose's stone", m, [p], about="the rose of the Apocalypse, rebuilt in the 1490s in flames")
    b = Buf(); q = circle(0, 0, R, 32); [b.poly([(0, 0, 0), (*u, 0), (*v, 0)], (0, 0, 1)) for u, v in zip(q, q[1:] + q[:1])]; Y.put("glass rose", "rose's glass", b, [p], kind="glass")


FIG = []                                                                 # (place, kind, yaw, scale) of the statues


def vaults(Y):
    """the lower chapel's three aisles on slim columns, the upper's one clear span, the porch's bays"""
    inner = chevet(RA * 3.0 / B); cols = [*[(s * 3.0, z) for s in (1, -1) for _, z in bays(B)[1:]], *inner]; lo = Buf(); r = M3(); up = Buf(); ur = M3(); pv = Buf(); pr = M3()
    def put(P, ys, yc, v, m, w=.17, d=.2, G=None): G = G or (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); cells(P, G, ys, yc, PF, n=10, m=5, b=v); ribs(P, G, ys, yc, PF, w, d, 9, m)
    for z1, z0 in zip([z for _, z in bays(B)], [z for _, z in bays(B)[1:]] + [ZA]):
        for a, b in ((-B, -3.0), (-3.0, 3.0), (3.0, B)): put([(b, z1), (b, z0), (a, z0), (a, z1)], 3.45, 6.78, lo, r)
        put([(B, z1), (B, z0), (-B, z0), (-B, z1)], 20.6, 28.0, up, ur, .26, .32)
    outer = chevet(RA); put(inner, 3.45, 6.78, lo, r, G=(0, ZC)); put(outer, 20.6, 28.0, up, ur, .26, .32, (0, ZC))
    for i in range(7): put([outer[i], outer[i + 1], inner[i + 1], inner[i]], 3.45, 6.78, lo, r)
    for z in [q for _, q in bays(B)[1:]] + [ZA]:                            # (the transverse arches)
        for a, b, ys, yc, m, e in ((-B, B, 20.6, 28.0, ur, .2), (-3.0, 3.0, 3.45, 6.78, r, .12), (-B, -3.0, 3.45, 6.78, r, .1), (3.0, B, 3.45, 6.78, r, .1)):
            m.bar([((a + b) / 2 + (b - a) / 2 * t, ys + (yc - ys) * PF(t), z) for t in (-math.cos(PI * j / 14) for j in range(15))], [(-e, .05), (-e, -e), (-e * .4, -e * 1.8), (e * .4, -e * 1.8), (e, -e), (e, .05)])
    for ys, yc in ((3.0, 6.9), (Y2 + 4.0, 15.8)):
        for a, b in PB: put([(b, PZ), (b, ZF), (a, ZF), (a, PZ)], ys, yc, pv, pr)
    Y.put("lower vault", "lower chapel's vault", lo); Y.put("lower ribs", "lower chapel's ribs", r); Y.put("upper vault", "upper chapel's vault", up); Y.put("upper ribs", "upper chapel's ribs", ur); Y.put("porch wall", "porch's vaults", pv); Y.put("portal stone", "porch's ribs", pr)
    k = M3(); [k.lathe([(.05, 27.55), (.32, 27.58), (.42, 27.66), (.3, 27.8), (.1, 28.0)], 12, 0, z) for z in [ZA + BAY * (j + .5) for j in range(4)] + [ZC]]; Y.put("gilt", "keystones", k)
    for i, (x, z) in enumerate(cols):
        s, c = column(3.45, .15, .28, .5, 10); Y.share(("column blue", "column red")[i % 2], "lower chapel's columns" + (", red" if i % 2 else ""), 0, lambda s=s: s, SITE.place(x, F, z)); Y.share("gilt", "columns' capitals", 0, lambda c=c: c, SITE.place(x, F, z))


def piers(Y):
    """the shafts on every corner of both chapels, the twelve apostles on the upper ones, the dado's arcade"""
    hi, lo, caps = M3(), M3(), M3(); G = (0, ZC)
    for i, p in enumerate(C):
        if i in (0, N - 1): inw = (-p[0] / B * .707, -.707)
        elif i < 4 or i > 11: inw = (-p[0] / B, 0)
        else: l = math.dist(p, G); inw = ((G[0] - p[0]) / l, (G[1] - p[1]) / l)
        t = (-inw[1], inw[0]); at = lambda a, b: (p[0] + inw[0] * a + t[0] * b, p[1] + inw[1] * a + t[1] * b)
        for a, b, r in ((.16, 0, .15), (.08, .24, .1), (.08, -.24, .1)):
            x, z = at(a, b); hi.lathe([(r * 1.5, Y2), (r * 1.5, Y2 + .5), (r, Y2 + .62), (r, 20.3)], 6, x, z); caps.lathe([(r, 20.25), (r * 1.2, 20.35), (r * 1.8, 20.72), (r * 1.8, 20.8)], 6, x, z)
        x, z = at(.1, 0); lo.lathe([(.2, F), (.2, F + .4), (.13, F + .5), (.13, 3.2), (.24, 3.5)], 6, x, z)
        if 0 < i < N - 1 and i not in (7, 8): x, z = at(.5, 0); f = Frame(x, z, facing(inw)); Y.share("painted stone", "apostles' consoles", 0, console, f.place(0, Y2 + 3.3, 0)); Y.share("gilt", "apostles' canopies", 0, canopy, f.place(0, Y2 + 6.15, 0)); FIG.append((f.place(0, Y2 + 4.02, 0)[:3], "man", facing(inw), 1.0))
    Y.put("painted shafts", "upper chapel's shafts", hi); Y.put("lower shafts", "lower chapel's shafts", lo); Y.put("gilt", "shafts' capitals", caps)
    def dado(w, h):
        m = M3(); e = w / 2
        for s in (-1, 1): m.lathe([(.09, .45), (.06, .55), (.06, h - .25), (.1, h - .05), (.1, h)], 6, s * (e - .09), .1)
        barb(m, [(u, v + h) for u, v in lancet(w - .16, 0, .8, 8)], .07, .14, .1); hoop(m, (0, h + .05), w * .2, .05, .1, 8, .1); hoop(m, (0, h + w * .78), w * .15, .05, .1, 8, .1); m.block(-e, e, 0, .2, h + w * 1.02, h + w * 1.02 + .14); m.block(-e, e, 0, .42, 0, .45); return m
    for y, h, role, name, skip in ((Y2, 2.1, "gilt stone", "upper dado's arcade", 1.1), (F, 1.5, "lower shafts", "lower dado's arcade", 1.0)):
        for (x, z), yaw, w in along(C[:], skip, closed=False, ends=.42): Y.share(role, name, r4(w), lambda w=w, h=h: dado(w, h), SITE.place(x, y, z, yaw + PI if (math.sin(yaw) * x + math.cos(yaw) * (z - ZC if z < ZA else 0)) > 0 else yaw))


def tribune(Y):
    """the relics' platform in the chevet: an arched front, a canopy over the shrine, two little wooden stairs"""
    zf, zb, x1, yt = -9.9, -13.3, 2.55, Y2 + 2.9; m = M3(); P = [(x1, zf), (x1, zb), (-x1, zb), (-x1, zf)]
    floor(Y, "tribune floor", "tribune's floor", P, yt - .3, yt, "THE TRIBUNE OF THE RELICS, where the king showed the Crown of Thorns on Good Friday")
    for x, w in ((0, 2.5), (-1.95, .95), (1.95, .95)): f = lambda u, v, x=x: (u + x, v); barb(m, [f(u, v) for u, v in lancet(w, Y2 + 2.45 - head(w) * .98, .95, 10)], .1, .24, zf - .15)
    for x in (-x1 + .1, -1.36, 1.36, x1 - .1):
        for z in (zf - .15, zb + .15): m.lathe([(.14, Y2), (.14, Y2 + .2), (.09, Y2 + .3), (.09, yt - .55), (.16, yt - .3)], 6, x, z)
    for x in (-x1 + .1, x1 - .1): m.beam((x, yt - .45, zf - .15), (x, yt - .45, zb + .15), .16, .3)
    Y.put("gilt stone", "tribune's arches", m); q = M3()
    for x in (-.95, .95):
        for z in (-11.0, -12.6): q.lathe([(.1, yt), (.1, yt + .2), (.06, yt + .3), (.06, yt + 2.9), (.1, yt + 3.1)], 6, x, z)
    q.rings([[(a * 1.05, y, -11.8 + b * .95) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (yt + 3.1, yt + 3.3)])
    for yaw, z, w in ((0, -10.9, 2.1), (PI, -12.7, 2.1)): q.rings([[(-w / 2, yt + 3.25, z + e), (w / 2, yt + 3.25, z + e), (0, yt + 5.0, z + e)] for e in (-.04, .04)])
    q.lathe([(.3, yt + 3.3), (.24, yt + 4.6), (.3, yt + 4.7), (.02, yt + 7.0)], 8, 0, -11.8); Y.put("gilt", "canopy of the shrine", q)
    a = M3(); a.block(-.6, .6, -12.2, -11.4, yt, yt + 1.0); Y.put("gilt stone", "shrine's table", a); g = M3(); g.block(-.5, .5, -12.05, -11.55, yt + 1.0, yt + 1.6); g.rings([[(-.5, yt + 1.6, z), (.5, yt + 1.6, z), (0, yt + 2.1, z)] for z in (-12.05, -11.55)]); Y.put("gilt", "the shrine", g)
    a = M3(); a.block(-1.2, 1.2, -9.2, -8.3, Y2 + .15, Y2 + 1.15); a.block(-1.3, 1.3, -9.3, -8.2, Y2 + 1.15, Y2 + 1.27); Y.put("altar stone", "high altar", a); floor(Y, "altar stone", "altar step", [(2.2, -7.2), (2.2, zf + .2), (-2.2, zf + .2), (-2.2, -7.2)], Y2 - .05, Y2 + .15)
    n, land, turn = 15, 50, 24
    for s in (1, -1):                                                     # (each arrives turned to the platform)
        c = (s * (x1 + .92), -11.0); end = -s * PI / 2; yaw = end - s * math.radians(n * turn + land / 2)
        STAIRS.append((f"tribune's stair {'south' if s > 0 else 'north'}", {"type": "spiral-stair", "radius": .9, "newel": .09, "turn": turn, "top": r4(yt - Y2), "steps": n, "soffit": .12, "hand": "right" if s > 0 else "left", "landing": r4(math.radians(land) * .475), "postAbove": .9, "at": [[r4(c[0]), Y2, r4(c[1]), r4(yaw)]]}, None)); endrail(Y, c, .09, .9, -s * 65, yt)
    R = M3()
    for p, q_ in (((-x1, zf), (x1, zf)), ((x1, zf), (x1, -10.45)), ((-x1, zf), (-x1, -10.45)), ((x1, -11.55), (x1, zb)), ((-x1, -11.55), (-x1, zb)), ((-x1, zb), (x1, zb))):
        L = math.dist(p, q_); k = max(2, round(L / .28)); [R.box(p[0] + (q_[0] - p[0]) * j / k, p[1] + (q_[1] - p[1]) * j / k, .05, .05, yt, yt + 1.0) for j in range(k + 1)]; R.beam((p[0], yt + 1.0, p[1]), (q_[0], yt + 1.0, q_[1]), .1, .09)
    Y.put("gilt", "tribune's railing", R)


STAIRS = []
def endrail(Y, c, r0, r1, deg, y):
    """a rail across a landing's end, over the drop to the turn below"""
    a = math.radians(deg); g = lambda r, v: (c[0] + r * math.sin(a), y + v, c[1] + r * math.cos(a)); m = M3(); [m.beam(g(r0, v), g(r1, v), .05, .05) for v in (.5, .95)]; m.beam(g((r0 + r1) / 2, 0), g((r0 + r1) / 2, .95), .05, .05); Y.put("iron", "stairs' end rails", m)


def turrets(Y):
    """the two stairs, from the porch below to the upper one and out on its terrace; the turrets' heads"""
    arc = math.radians(50) * (SR + .15) / 2
    for s in (1, -1):
        P, w = well(s), "south" if s > 0 else "north"; floor(Y, "stair floor", f"foot of the stair, {w}", P, -.1, F); b = Buf(); b.flat(P, PT + 2.9, False); Y.put("stair wall", "stairs' ceilings", b)
        for k, (y, top, n, first, turns) in enumerate(((F, Y2, 43, 30, 3), (Y2, PT, 53, 25, 3))):
            turn = (360 * turns - first - 25) / n; h = 1 if s > 0 else -1
            STAIRS.append((f"turret stair {w}" + (" up" if k else ""), {"type": "spiral-stair", "radius": SR, "newel": .15, "turn": r4(turn), "top": r4(top - y), "steps": n, "soffit": .16, "hand": "right" if s > 0 else "left", "landing": r4(arc), "postAbove": 2.8 if k else 0, "at": [[s * TC[0], y, TC[1], r4(-s * PI / 2 + h * math.radians(first))]]}, "the stairs in the turrets, between the two porches and on to the terrace" if s > 0 and not k else None))
        endrail(Y, (s * TC[0], TC[1]), .15, SR + .02, -s * 65, PT); O = octagon(s); moulding(Y, "carved stone", "turrets' cornices", O, [(0, 0), (.1, .05), (.25, .25), (.25, .4), (0, .5)], EAVE + 3.1)
        c = (s * TC[0], TC[1]); f = lambda y: SITE.place(c[0], y, c[1]); Y.share("carved stone", "turrets' spires", 0, lambda: needle(TA * .98, 9.5, 8, 5), f(EAVE + 3.5))
        for (x, z), yaw, wd in along(O, 9, True): Y.share("carved stone", "turrets' gables", 0, lambda: tracery(1.0, 0, 1.9, 2, t=.08, d=.12, rich=False, far=True), SITE.place(x + .03 * math.sin(yaw), EAVE + .5, z + .03 * math.cos(yaw), yaw))
        for i, (x, z) in enumerate(O): Y.share("carved stone", "turrets' pinnacles", 0, lambda: pinnacle(.3, .7, 1.5, 2), SITE.place(c[0] + (x - c[0]) * .93, EAVE + 3.48, c[1] + (z - c[1]) * .93))


def needle(r, h, n, rows):
    """an n-sided stone or leaded spire with crockets up its edges and a crown near the top"""
    m = M3(); m.lathe([(r, 0), (.07, h * .96), (.2, h * .97), (.05, h * .985), (.02, h)], n)
    for j in range(rows):
        t = (j + 1) / (rows + 1.5); [crocket(m, (r * (1 - t) + .05) * math.cos(a), h * .96 * t, (r * (1 - t) + .05) * math.sin(a), .07 + .13 * r * (1 - t), math.cos(a), math.sin(a)) for a in (2 * PI * (i + .5) / n for i in range(n))]
    return m


def outside(Y):
    """the buttresses and their pinnacles, gargoyles, cornice and balustrade, the slate roof, the spire, the angel"""
    O = outline(False); prof = lambda e, h: [(0, 0), (e * .4, .05), (e, h * .6), (e, h), (0, h + .12)]
    moulding(Y, "carved stone", "main cornice", O, prof(.42, .5), EAVE - .5); moulding(Y, "carved stone", "string between the chapels", outline(True), prof(.2, .2), Y2 - .5); moulding(Y, "carved stone", "terrace's cornice", [(-B - T, TC[1] + TA), (-B - T, ZP), (B + T, ZP), (B + T, TC[1] + TA)], prof(.25, .35), PT - .35, closed=False, out=-1)
    for i in range(1, N - 1):
        p = C[i]; d = (math.copysign(1, p[0]), 0) if i < 4 or i > 11 else ((lambda l: (p[0] / l, (p[1] - ZC) / l))(math.dist(p, (0, ZC)))); e = T if i < 4 or i > 11 else T * 1.03
        f = Frame(p[0] + d[0] * (e - .1), p[1] + d[1] * (e - .1), facing(d))
        Y.share("ashlar", "buttresses", 0, lambda: buttress([(7.0, 2.2), (11.3, 1.95), (20.5, 1.7), (28.6, 1.25)], 1.15), f.place(0, 0, 0)); Y.share("carved stone", "buttresses' pinnacles", 0, lambda: pinnacle(.85, 2.6, 4.2, 4), f.place(0, EAVE - .1, .62)); Y.share("carved stone", "gargoyles", 0, gargoyle, f.place(0, EAVE - .75, .6))
    for (x, z), yaw, w in along(offset(O, .2), 3, True):
        if z < ZF + .3 and not (abs(x) > B + T + .3 and z > ZA + 4 * BAY - 1): Y.share("carved stone", "balustrade at the eaves", r4(w), lambda w=w: balustrade(w - .05, 1.15, step=.5), SITE.place(x, EAVE + .1, z, yaw))
    for a, b in (((-B - T + .15, ZP - .15), (B + T - .15, ZP - .15)), ((B + T - .15, ZP - .15), (B + T - .15, TC[1] + TA)), ((-B - T + .15, TC[1] + TA), (-B - T + .15, ZP - .15))):
        for (x, z), yaw, w in along([a, b], 3, closed=False): Y.share("carved stone", "terrace's balustrade", r4(w), lambda w=w: balustrade(w, 1.1, step=.45), SITE.place(x, PT, z, yaw))
    for x in (-1, 1): Y.share("carved stone", "porch's pinnacles", 0, lambda: pinnacle(.7, 1.9, 3.2, 3), SITE.place(x * (B + T - .35), PT, ZP - .35))
    g = Buf(); E = [(x, min(z, ZF - .05)) for x, z in offset(C, T + .1)]; g.flat(E, EAVE + .1); Y.put("lead", "gutter", g)
    R = offset(C, .35); R[0] = (R[0][0], ZF - .3); R[-1] = (R[-1][0], ZF - .3); b = Buf(); y0 = EAVE + .1; top = lambda p: (0, max(p[1], ZC)) if p[1] > ZA - .01 else (0, ZC)
    for p, q in zip(R, R[1:] + R[:1]): a, c = top(p), top(q); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); P = [(p[0], y0, p[1]), (q[0], y0, q[1]), (c[0], RIDGE, c[1]), (a[0], RIDGE, a[1])]; P = P if a != c else P[:3]; b.poly(P, (m[0], 3, m[1] - ZC if m[1] < ZA else 0) if abs(m[1] - ZF + .3) > .01 else (0, 0, 1))
    Y.put("slate", "great roof", b, about="the steep roof of slate, its ridge 42.5 m up"); k = M3(); k.beam((0, RIDGE, ZF - .4), (0, RIDGE, ZC), .4, .3); n = 46
    for j in range(n): z = ZC + (ZF - .6 - ZC) * (j + .5) / n; k.beam((0, RIDGE + .1, z), (0, RIDGE + .95, z), .07, .07); k.beam((0, RIDGE + .4, z - .2), (0, RIDGE + .75, z), .05, .05); k.beam((0, RIDGE + .4, z + .2), (0, RIDGE + .75, z), .05, .05)
    Y.put("gilt lead", "crest of the ridge", k)
    # the west gable between the turrets, its little rose
    w = TC[0] - TA; G = M3(); G.plate([(-w, 0), (w, 0), (0, RIDGE + .6 - EAVE)], -.35, .35); Y.put("ashlar", "west gable", G, [SITE.place(0, EAVE, ZF - .35)]); m = M3(); h = RIDGE + .6 - EAVE; barb(m, [(-w, .1), (0, h + .1), (w, .1)], .4, .9); hoop(m, (0, 3.9), 1.35, .22, .25, 20, .42); [hoop(m, (.75 * math.cos(a), 3.9 + .75 * math.sin(a)), .42, .1, .16, 10, .4) for a in (PI / 3 * i for i in range(6))]
    for s in (-1, 1): [crocket(m, s * w * (1 - t) + s * .2, h * t, .1, .4, s * .8, 0) for t in [j / 11 for j in range(1, 11)]]
    Y.put("carved stone", "gable's coping and rose", m, [SITE.place(0, EAVE, ZF - .35)]); Y.share("carved stone", "gable's finial", 0, lambda: pinnacle(.5, .8, 2.0, 2), SITE.place(0, RIDGE + .5, ZF - .35))
    # the spire of cedar and lead, set up again in 1853-55 after the drawings of the one of the fifteenth century
    zs = ZA + BAY * 1.9; s = M3(); r = 1.75; s.lathe([(r * 1.15, 35.5), (r * 1.15, RIDGE + .6), (r, RIDGE + 1.0), (r, RIDGE + 2.2), (r * 1.1, RIDGE + 2.35), (r * .9, RIDGE + 2.4)], 8, 0, zs)
    O8 = [(r * .86 * math.cos(PI / 4 * (i + .5)), zs + r * .86 * math.sin(PI / 4 * (i + .5))) for i in range(8)]; s.lathe([(.7, RIDGE + 2.3), (.55, RIDGE + 10)], 8, 0, zs)
    for y0, h in ((RIDGE + 2.35, 3.4), (RIDGE + 6.1, 2.9)):
        for x, z in O8: s.box(x, z, .26, .26, y0, y0 + h)
        s.lathe([(r * .7, y0 + h - .3), (r * .98, y0 + h - .25), (r * .98, y0 + h + .1), (r * .8, y0 + h + .35), (r * .6, y0 + h + .35)], 8, 0, zs)
        for i in range(8): a = PI / 4 * i; Y.share("lead", "spire's gables", 0, lambda: gablet(1.05, 1.5), SITE.place(r * .84 * math.sin(a), y0 + h + .1, zs + r * .84 * math.cos(a), a))
    for x, z in O8: Y.share("lead", "spire's pinnacles", 0, lambda: pinnacle(.24, .8, 1.9, 2), SITE.place(x * 1.04, RIDGE + 9.3, zs + (z - zs) * 1.04))
    Y.put("lead", "spire's lantern", s, about="the spire of cedar under lead, 33 m over the ridge"); y = RIDGE + 9.3; Y.put("lead", "spire's needle", needle(1.42, TIP - y - 1.6, 8, 14), [SITE.place(0, y, zs)]); c = M3(); ellipsoid(c, (0, TIP - 1.6, zs), (.22, .22, .22)); c.beam((0, TIP - 1.6, zs), (0, TIP, zs), .1, .1); c.beam((-.4, TIP - .55, zs), (.4, TIP - .55, zs), .09, .09); c.lathe([(.5, y + 4.6), (.62, y + 4.75), (.5, y + 4.9)], 8, 0, zs); Y.put("gilt lead", "spire's cross and crown", c)
    p = M3(); p.lathe([(.5, RIDGE - .3), (.35, RIDGE + .5), (.5, RIDGE + .8), (.45, RIDGE + .9)], 8, 0, ZC); Y.put("lead", "angel's foot", p)


def gablet(w, h): m = M3(); barb(m, [(-w / 2, 0), (0, h), (w / 2, 0)], .1, .12); hoop(m, (0, h * .36), w * .16, .05, .1, 8); return m


def grounds(Y):
    floor(Y, "lower floor", "lower chapel's floor", C, -.1, F, "the lower chapel's floor, paved with grave slabs of the canons"); floor(Y, "upper floor", "upper chapel's floor", C, Y2 - .5, Y2)
    floor(Y, "porch floor", "porch's floor", PROOM, -.1, F); floor(Y, "porch floor", "upper porch's floor", PROOM, Y2 - .45, Y2)
    floor(Y, "porch floor", "terrace", [(B + T - .05, TC[1] + TA), (TC[0] - .7, TC[1] + TA), (TC[0] - TA, TC[1] + .68), (TC[0] - TA, ZF), (-TC[0] + TA, ZF), (-TC[0] + TA, TC[1] + .68), (-TC[0] + .7, TC[1] + TA), (-B - T + .05, TC[1] + TA), (-B - T + .05, ZP), (B + T - .05, ZP)], PT - .4, PT)


LILY = [(0, .17), (.045, .09), (.04, .02), (.1, .07), (.135, .03), (.115, -.03), (.09, .0), (.04, -.04), (.055, -.05), (.055, -.07), (.03, -.07), (.05, -.13), (0, -.1)]
CASTLE = [(0, .15), (.035, .15), (.035, .05), (.06, .05), (.06, .09), (.11, .09), (.11, -.12), (.03, -.12), (.03, -.06), (0, -.05)]
def charge(half, size, ground, about):
    """one charge, mirrored about its middle, strewn in staggered rows over a field"""
    P = half + [(-x, y) for x, y in half[::-1] if x]; e = size / 4
    return {"size": [size, size], "palette": "starry", "_about": about, "layers": [{"field": "cloud", "colors": [ground, ground], "freq": 2, "amount": .6}, *[{"shape": "points", "points": [[r4(x), r4(y)] for x, y in P], "fill": 1, "at": [s * e, s * e]} for s in (1, -1)]]}


STONE = ["#cabfa6", "#bdb197", "#d6ccb4", "#a89c83"]
def rules(role):
    R = []
    def add(r, pattern=None, palette=None, **k):
        if not role.get(r): raise ValueError(f"no part is of {r}")
        R.append({"parts": sorted(role[r]), **({"pattern": pattern} if pattern else {}), **({"palette": palette} if palette else {}), **k})
    for i, p in enumerate(("window genesis", "medallion story", "window passion", "medallion stack", "window lives")): add("glass story", "glass/" + p, "paris", map="opening", opening="tall", nth=[5, i], turn=90)
    add("glass story", "glass/panel any", "paris", map="opening"); add("glass low", "glass/medallion stack", "paris", map="opening", turn=90); add("glass head", "glass/tracery diaper", "paris", map="opening"); add("glass rose", "glass/rose paris", "paris", map="opening")
    lily, castle = "painted/lilies of france", "painted/castles of castile"
    add("upper vault", "painted/starry vault", "starry", map="plan"); add("lower vault", lily, map="plan")
    add("column blue", lily, scale=.6); add("column red", castle, scale=.6); add("painted shafts", castle, scale=.5); add("dado", castle, scale=.9); add("lower wall", lily, scale=1.2)
    for r, c, a in (("gilt", "#d3a548", "#a97f30"), ("gilt stone", "#c99f52", "#8f3b2e"), ("gilt relief", "#c9a765", "#a88546"), ("gilt lead", "#c9a44e", "#8f8a78"), ("upper ribs", "#c8a04c", "#8f3a2c"), ("lower ribs", "#b9873c", "#8a3027"), ("lower shafts", "#a63a2c", "#c79a48"), ("iron", "#33353a", "#26282c")): add(r, color=c, accent=a, pat="plain")
    add("upper wall", "painted/castles of castile", ["#8f2c25", "#cfa24a", "#7c241f", "#a3261e", "#5d1a17"]); add("upper floor", "floors/opus sectile", "marble-rose", scale=.8); add("lower floor", "floors/flagstones", "limestone"); add("tribune floor", "timber/boards", "oak"); add("porch floor", "floors/flagstones", "limestone"); add("stair floor", "floors/flagstones", "limestone")
    add("slate", "roofs/slate", "slate"); add("lead", "roofs/sheet metal", "lead"); add("base", "stone/ashlar", ["#aba18a", "#9c927b", "#b9af98", "#877e69"])
    for r in ("ashlar", "porch wall", "stair wall"): add(r, "stone/ashlar", STONE)
    add("threshold", "stone/ashlar fine", "limestone")
    for r in ("carved stone", "window stone", "portal stone", "portal relief", "tracery", "altar stone", "painted stone"): add(r, color=STONE[0], accent=STONE[1], pat="plain")
    return R


ABOUT = ("THE SAINTE-CHAPELLE, Paris, built 1242-48 in the palace on the Ile de la Cite for Louis IX, to hold the Crown of Thorns: two chapels one over the other, four bays and a chevet of seven sides. The lower, 6.6 m high, for the household, stands on slim "
         "painted columns under a vault of gold lilies; the upper, the king's, is a cage of glass 20.5 m high, fifteen windows between piers that take their thrust on buttresses outside, the twelve apostles on the piers, the tribune of the relics in the chevet, the "
         "flamboyant rose of the 1490s in the west. The spire of cedar and lead (1853-55) is the fifth on the place. One climbs by the turrets from porch to porch and out on the terrace. Measures and what is estimated: code/tools/archgen/sainte_chapelle.py")


def write(Y, doors):
    add_patterns("painted", {"lilies of france": charge(LILY, .62, 0, "azure strewn with gold lilies: the arms of France before 1376"), "castles of castile": charge(CASTLE, .56, 3, "gules strewn with gold castles: the arms of Castile, for Blanche, the mother of Louis IX")})
    D = Doc(); foot = lambda d: (min(d["verts"][1::3]) if d["type"] == "mesh" else 0) + min(a[1] for a in d["at"]) - (.3 if d.get("walked") else 0)
    for n, d, about in sorted([*Y.parts, *STAIRS], key=lambda p: foot(p[1])): D.add(n, d, about)
    for i, (p, kind, yaw, k) in enumerate(FIG): D.add(f"statue {i + 1}", statue(p, kind=kind, pose=("contrapposto", "stand")[i % 2], style="gothic", stone="painted" if p[1] > Y2 + 2 and p[2] < ZW else "limestone", scale=k, seed=400 + i, face=r4(yaw - PI / 2)))
    D.add("angel of the roof", statue((0, RIDGE + .9, ZC), kind="man", pose="stand", style="gothic", stone="copper", wings="raised", scale=1.5, seed=440, face=PI / 2))
    rooms = [("lower chapel", C, F, 6.9), ("upper chapel", C, Y2, 28.1), ("porch", PROOM, F, 6.9), ("upper porch", PROOM, Y2, 15.8), ("turret south", well(1), F, PT + 2.9), ("turret north", well(-1), F, PT + 2.9)]
    for n, P, a, b in rooms: D.add(f"room: {n}", {"type": "interior", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "height": r4(b - a + .05), "at": [[0, r4(a - .05), 0, 0]]})
    D.add("doors", {"type": "marker", "role": "door", "at": [d[0] for d in doors], "data": {"w": [r4(d[1]) for d in doors], "h": [r4(d[2]) for d in doors]}})
    D.write("assets/architecture/sainte-chapelle.json", "Sainte-Chapelle", ABOUT, params={"detail": 4}, railing=False, era="1242-48, spire 1853-55", region="France", signature=["great roof", "spire's needle", "window tracery"])
    write_json("assets/finishes/sainte-chapelle.json", {"name": "Sainte-Chapelle", "building": "architecture/sainte-chapelle", "_about": "The Sainte-Chapelle: pale Paris limestone and slate outside; inside gold, the lilies of France, the castles of Castile and stained glass (code/tools/archgen/sainte_chapelle.py).", "stone": {"color": STONE[0], "accent": STONE[1], "pat": "ashlar"}, "rules": rules(Y.role)})
    write_json("assets/doors/sainte-chapelle.json", {"name": "Sainte-Chapelle: doors", "building": "sainte-chapelle", "_about": "the plank doors of the two turret stairs", "doors": [{"markers": True, "near": [[d[0][0], d[0][2]] for d in doors], "look": "panel", "color": "#5a412c", "accent": "#443020", "leaves": 1}]})
    index_add(("Architecture", "architecture/sainte-chapelle"), ("Finishes", "finishes/sainte-chapelle"), ("Doors", "doors/sainte-chapelle")); print("parts", len(D.parts))


if __name__ == "__main__":
    Y = Yard(); W = Walls(Y); grounds(Y); masonry(W); W.finish(); vaults(Y); piers(Y); tribune(Y); turrets(Y); outside(Y); Y.flush(); write(Y, W.doors)
