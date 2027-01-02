#!/usr/bin/env python3
"""THE LOUVRE'S COUR NAPOLEON, Paris: the New Louvre of Visconti and Lefuel (1852-57) round I. M. Pei's pyramid (1984-89) and the hall under it.   python3 code/tools/archgen/louvre.py

THE FRAME: the pyramid's middle the origin, +x along the palace towards the Cour Carree (ESE), +z towards the Seine; y 0 the court. The plan as OpenStreetMap maps it (osm/louvre.json, ODbL).
KNOWN: the pyramid 35.42 m square and 21.64 m high, 603 lozenges and 70 triangles of glass (eleven lozenges' room is the door); three small ones 8 m square and 5 m high, turned on their corners; seven basins; the spiral
stair round an open lift and the hall of white concrete and Chassagne stone; 86 statues of great men, 3.15 m high, 12 m up; the six pavilions Turgot, Richelieu, Colbert, Denon, Daru, Mollien
and the Pavillon de l'Horloge in the middle; the lead copy of Bernini's Louis XIV.
ESTIMATED: the storeys' heights, the roofs (the pavilions' 42 m, the Horloge's 50), the bays' number, the hall's depth (8.6 m) and its arms.
NOT BUILT: the galleries (behind their windows is nothing), the wings' ends towards the Tuileries, the Cour Carree, the inner courts; the hall's escalators are a stair, the lift rests below."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aachen_kit import PI, SITE, M3, Buf, Walls, Yard, column, facing, offset, r4, slab
from kit import Doc, index_add, write_json
from osmplan import Site
from pena_kit import Frame, circle, moulding
from rooms import House
from statuary import statue

MAP = Site("louvre", origin=(48.86101207, 2.33585335), yaw=-20.7)
A, B2, B3, TOP, D = .16, 10.4, 18.6, 23.6, 20.0                          # the arcade's floor, its terrace, the attic, the cornice; the ranges' depth
GAL = 4.6                                                                # the arcade's depth
NORTH, SOUTH, EAST = Frame(.4, -62.7, 0), Frame(.3, 64.6, PI), Frame(128.5, -1.5, -PI / 2)      # each front: u along it, t out into the court
# along a front: (kind, from, to), u as x runs on the north side, as -x on the south
RANGES = {"north": (NORTH, [("end pavilion", -87.1, -64.4), ("wing", -64.4, -12.35), ("middle pavilion", -12.35, 12.35), ("wing", 12.35, 63.6), ("end pavilion", 63.6, 88.3), ("range", 88.3, 103.6)]),
          "south": (SOUTH, [("range", -103.7, -90.3), ("end pavilion", -90.3, -66), ("wing", -66, -12.35), ("middle pavilion", -12.35, 12.35), ("wing", 12.35, 64.7), ("end pavilion", 64.7, 87.4)]),
          "east": (EAST, [("range", -57.2, -13), ("clock pavilion", -13, 13), ("range", 13, 57)])}
LOOK = {"front": "stone", "gallery": "gallery"}
STATUES, EXTRA = [], []
pts = lambda F, P: [F.pt(*p) for p in P]
rect = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
def out(F, turn=0): return (math.sin(F.yaw + turn), math.cos(F.yaw + turn))


def run(u0, u1, prof):
    """a profile [(t, y), ...] carried along a front"""
    m = M3(); m.rings([[(u, y, t) for t, y in prof] for u in (u0, u1)]); return m


CORNICE = [(0, -.9), (.12, -.9), (.16, -.35), (.5, -.2), (.55, 0), (.0, 0)]


def sash(w, h, arch=False, cols=2, rows=4):
    """a window's glazing bars, its panes behind them"""
    m = M3(); H = h + (w / 2 if arch else 0); [m.block(a, a + .07, -.04, .04, 0, h) for a in (-w / 2, *(-w / 2 + w * i / cols - .035 for i in range(1, cols)), w / 2 - .07)]; [m.block(-w / 2, w / 2, -.04, .04, h * i / rows - .03 * (i > 0), h * i / rows + .05) for i in range(rows + 1)]
    if arch: [m.beam((0, h, 0), (w / 2 * math.cos(a), h + w / 2 * math.sin(a), 0), .05, .05) for a in (PI / 4, PI / 2, PI * 3 / 4)]
    return m


def glaze(Y, o, kind=None):
    w, h = o.w, o.spring - o.sill; arch = o.prof == "semi"; p = o.place(o.t1 - .35, o.sill); key = (r4(w), r4(h), arch)
    def pane(): b = Buf(); b.poly([(u, y - o.sill, 0) for u, y in o.line], (0, 0, 1)); return b
    Y.share("sash", "sashes", key, lambda: sash(w, h, arch), p); Y.share("pane", "panes", key, pane, p)
    if kind: Y.share("carved", f"windows' {kind}s", key, lambda: {"pediment": pediment, "arch": archivolt, "lintel": lintel}[kind](w, h), o.place(o.t1, o.sill))


def jambs(m, w, h, e=.3): [m.block(*sorted((s * w / 2, s * (w / 2 + e))), 0, .16, -.1, h) for s in (1, -1)]; m.block(-w / 2 - e - .1, w / 2 + e + .1, 0, .26, -.3, -.02); return m
def pediment(w, h):
    """a window's aedicule: architrave, frieze, a triangular pediment on consoles"""
    m = jambs(M3(), w, h); W = w / 2 + .55; m.block(-W + .2, W - .2, 0, .2, h, h + .55); m.block(-W, W, 0, .45, h + .55, h + .75); m.rings([[(-W, h + .75, t), (W, h + .75, t), (0, h + 1.55, t)] for t in (0, .22)])
    for s in (1, -1): m.beam((s * W, h + .8, .24), (0, h + 1.62, .24), .46, .16); m.block(s * (w / 2 + .15) - .12, s * (w / 2 + .15) + .12, .1, .38, h + .1, h + .55)
    return m
def lintel(w, h): m = jambs(M3(), w, h, .22); m.block(-w / 2 - .4, w / 2 + .4, 0, .3, h, h + .28); m.block(-.3, .3, .1, .36, h - .1, h + .6); return m
def archivolt(w, h, e=.34):
    m = jambs(M3(), w, h, e); r = w / 2; m.rings([[(-c * math.cos(a), h + c * math.sin(a), t) for c, t in ((r, 0), (r + e, 0), (r + e, .16), (r, .16))] for a in (PI * i / 12 for i in range(13))]); m.block(-.24, .24, 0, .36, h + r - .1, h + r + .62); return m


def pilaster(h, w=.7, d=.2):
    m = M3(); m.block(-w / 2 - .1, w / 2 + .1, 0, d + .1, 0, .4); [m.block(-w / 2 + w * i / 5, -w / 2 + w * (i + .7) / 5, 0, d, .4, h - .8) for i in range(5)]; m.block(-w / 2, w / 2, 0, d - .06, .4, h - .8)
    m.rings([[(-c, y, 0), (c, y, 0), (c, y, t), (-c, y, t)] for y, c, t in ((h - .8, w / 2, d), (h - .45, w / 2 + .06, d + .1), (h - .15, w / 2 + .2, d + .22), (h, w / 2 + .2, d + .22))]); return m


def order(Y, F, u, t, y, h, r=.42):
    """a column of the great order, its shaft and its carving"""
    k = (r4(h), r); Y.share("stone", "columns", k, lambda: column(h, r, .5, r * 2.3, 14)[0], F.place(u, y, t)); Y.share("carved", "columns' capitals", k, lambda: column(h, r, .5, r * 2.3, 14)[1], F.place(u, y, t))


def parapet(Y, F, u0, u1, t, y, h=1.05):
    """a balustrade of turned balusters between its rails"""
    L = u1 - u0; n = max(2, round(L / .34)); e = L / n
    def make():
        m = M3(); m.block(-L / 2, L / 2, -.16, .16, 0, .16); m.block(-L / 2, L / 2, -.18, .18, h - .16, h); [m.lathe([(.07, .16), (.11, .34), (.05, .6), (.08, h - .16)], 6, -L / 2 + e * (i + .5), 0) for i in range(n)]; return m
    Y.share("stone", "balustrades", r4(L), make, F.place((u0 + u1) / 2, y, t))


def mansard(Y, F, u0, u1, t0, t1, y, h=5.6):
    """a steep slate roof with a flat lead top, over the rectangle (ends upright where the next house stands)"""
    b = Buf(); q = lambda u, v, t: (*F.pt(u, t)[:1], v, F.pt(u, t)[1]); d = out(F); s = 2.0
    for t, k in ((t1, -1), (t0, 1)): b.poly([q(u0, y, t), q(u1, y, t), q(u1, y + h, t + k * s), q(u0, y + h, t + k * s)], (d[0] * -k, .3, d[1] * -k))
    e = out(F, PI / 2)
    for u, k in ((u0, -1), (u1, 1)): b.poly([q(u, y, t0), q(u, y, t1), q(u, y + h, t1 - s), q(u, y + h, t0 + s)], (e[0] * k, 0, e[1] * k))
    Y.put("slate", "the ranges' roofs", b); f = Buf(); f.poly([q(u0, y + h, t1 - s), q(u1, y + h, t1 - s), q(u1, y + h + .5, (t0 + t1) / 2), q(u0, y + h + .5, (t0 + t1) / 2)], (0, 1, 0)); f.poly([q(u0, y + h, t0 + s), q(u1, y + h, t0 + s), q(u1, y + h + .5, (t0 + t1) / 2), q(u0, y + h + .5, (t0 + t1) / 2)], (0, 1, 0)); Y.put("lead", "the roofs' lead tops", f)
    m = run(u0, u1, [(t1 - s + .2, y + h - .15), (t1 - s + .2, y + h + .3), (t1 - s - .15, y + h + .3), (t1 - s - .15, y + h - .15)]); Y.put("lead", "the roofs' crests", m, [F.place()])


def lucarne():
    """a stone dormer with a round head"""
    m = M3(); [m.block(*sorted((s * .5, s * .95)), -1.9, 0, 0, 2.1) for s in (1, -1)]; m.block(-.95, .95, -1.9, 0, 0, .5); m.block(-1.1, 1.1, -2.2, .14, 2.1, 2.3); m.rings([[(.98 * math.cos(a), 2.3 + .7 * math.sin(a), t) for a in (PI * i / 8 for i in range(9))] for t in (-2.3, .1)]); return m


def chimney(): m = M3(); m.block(-1.3, 1.3, -.55, .55, 0, 4.6); m.block(-1.45, 1.45, -.7, .7, 4.0, 4.3); [m.lathe([(.16, 4.6), (.13, 5.3)], 8, x, 0) for x in (-.9, -.3, .3, .9)]; return m


def upper(W, F, us, t, first="pediment", ground=None, name=""):
    """the two storeys over the arcade (and the ground storey where there is none), window by window at us"""
    d = out(F)
    for i, u in enumerate(us):
        if ground: W.op(F.pt(u, t - .5), d, 1.9, 1.3, 5.6, "semi", reach=(.8, .8), role="stone", dress=[lambda Y, o: glaze(Y, o, "arch")])
        W.op(F.pt(u, t - .5), d, 1.75, B2 + .8, B2 + 4.6, "flat", reach=(.8, .8), role="stone", dress=[lambda Y, o: glaze(Y, o, first)])
        W.op(F.pt(u, t - .5), d, 1.5, B3 + 1.1, B3 + 3.3, "flat", reach=(.8, .8), role="stone", dress=[lambda Y, o: glaze(Y, o, "lintel")])


def wing(W, F, u0, u1, arcade=True, back=True):
    """a range: an arcaded gallery with its terrace and statues, the noble floor and the attic behind it, a mansard roof; without the arcade the wall comes forward"""
    Y = W.Y; L = u1 - u0; n = round(L / 4.35); e = L / n; US = [u0 + e * (i + .5) for i in range(n)]; EDGE = [u0 + e * i for i in range(n + 1)]; t = -GAL if arcade else 0; d = out(F); one = [F.place()]
    W.ring(pts(F, [(u1, t), (u0, t)]), -.3, TOP, "stone", closed=False, bands=[(1.0, "foot")] if not arcade else ()); W.ring(pts(F, [(u0, -D), (u1, -D)]), -.3, TOP, "stone", closed=False); W.ring(pts(F, [(u1, t - 1), (u0, t - 1)]), 0, TOP - .2, "dark", out=False, closed=False); W.ring(pts(F, [(u0, -D + 1), (u1, -D + 1)]), 0, TOP - .2, "dark", out=False, closed=False)
    upper(W, F, US, t, ground=True); B = Frame(*F.pt(0, -D), F.yaw + PI); upper(W, B, [-u for u in US], 0, first="lintel", ground=True)
    for s, G in ((t, F), (0, B)):
        a, b = (u0, u1) if G is F else (-u1, -u0)
        for y, k in ((B2, 1), (B3, .8), (TOP, 1.25)):
            if y == B2 and G is F and arcade: continue
            Y.put("stone", "string courses", run(a, b, [(s + p * k, y + v * k) for p, v in CORNICE]), [G.place()])
    for u in EDGE[1:-1]:
        for y, h in ((B2 + (.3 if arcade else 0), B3 - B2 - (1.0 if arcade else .7)), (B3, TOP - B3 - 1.1)): Y.share("stone", "pilasters", h, lambda h=h: pilaster(h), F.place(u, y, t))
        if not arcade: Y.share("stone", "pilasters", "low", lambda: pilaster(B2 - .9 - 1.0), F.place(u, 1.0, t))
    for i, u in enumerate(US[:-1]): parapet(Y, F, u - e / 2 + .35, u + e / 2 - .35, t + .1, TOP)
    parapet(Y, F, US[-1] - e / 2 + .35, US[-1] + e / 2 - .35, t + .1, TOP); m = M3(); [m.block(u - .35, u + .35, t - .1, t + .4, TOP, TOP + 1.2) for u in EDGE[1:-1]]; Y.put("stone", "the parapets' posts", m, one)
    mansard(Y, F, u0, u1, -D + .2, t - .5, TOP - .02)
    for i, u in enumerate(US): i % 2 == 0 and (Y.share("carved", "dormers", 0, lucarne, F.place(u, TOP + .9, t - .55)), Y.share("pane", "dormers' panes", 0, lucarne_pane, F.place(u, TOP + .9, t - .55)), Y.share("carved", "dormers", 0, lucarne, B.place(-u, TOP + .9, -.55)), Y.share("pane", "dormers' panes", 0, lucarne_pane, B.place(-u, TOP + .9, -.55)))
    for u in EDGE[2:-1:4]: Y.share("stone", "chimneys", 0, chimney, F.place(u, TOP + 4.4, (t - D) / 2))
    if not arcade: return
    G0 = [(u0, 0), (u1, 0)]; W.ring(pts(F, G0[::-1]), -.3, B2 - .2, "stone", closed=False, bands=[(1.0, "foot")]); W.ring(pts(F, [(u1, -1), (u0, -1)]), A, 8.9, "gallery", out=False, closed=False)
    for u in US: W.op(F.pt(u, -.5), d, 2.7, A, 5.9, "semi", reach=(.8, .8), role="stone", floor=A, dress=[lambda Y, o: Y.share("carved", "the arcades' archivolts", 0, lambda: archivolt(2.7, 5.9 - A, .3), o.place(o.t1, A))])
    Y.put("paving", "the galleries' floors", slab(pts(F, rect(u0, u1, -GAL - .1, .0)), -.2, A - .002), walked=True); Y.put("paving", "the terraces", slab(pts(F, rect(u0, u1, -GAL - .1, .0)), B2 - .5, B2), walked=True, about="the terraces over the arcades, where the great men stand")
    c = Buf(); c.flat(pts(F, rect(u0, u1, -GAL, -1)), 8.9, False); Y.put("gallery", "the galleries' ceilings", c); m = M3(); [m.block(u - .3, u + .3, -GAL, -1, 8.3, 8.9) for u in EDGE[1:-1]]; Y.put("gallery", "the galleries' beams", m, one)
    Y.put("stone", "the arcades' entablature", run(u0, u1, [(0, 8.7), (.14, 8.7), (.14, 9.6), (.5, 9.85), (.55, B2), (0, B2)]), one); p = M3()
    for i, u in enumerate(EDGE[1:-1]):
        order(Y, F, u, .6, 1.0, 7.7, .44); p.block(u - .75, u + .75, 0, 1.25, -.3, 1.0); p.block(u - .62, u + .62, 0, 1.2, 8.7, B2 - .55); p.block(u - .85, u + .85, 0, 1.5, B2 - .55, B2); p.block(u - .6, u + .6, .05, 1.25, B2, 12.0); great(F, u, .65, 12.0)
    Y.put("stone", "the columns' plinths and ressauts", p, one)
    for a, b in zip(EDGE, EDGE[1:]): parapet(Y, F, a + (.6 if a > u0 else .1), b - (.6 if b < u1 else .1), .3, B2)


def lucarne_pane(): b = Buf(); b.poly([(-.5, .5, -.25), (.5, .5, -.25), (.5, 2.1, -.25), (-.5, 2.1, -.25)], (0, 0, 1)); return b
def great(F, u, t, y, **k):
    """one of the great men, 3.15 m"""
    i = len(STATUES); x, _, z, _ = F.place(u, 0, t); STATUES.append((f"great man {i + 1}", statue((x, y, z), kind="man", pose=("contrapposto", "orator", "hand on hip", "offering")[i % 4], style="roman", stone="limestone", scale=1.75, seed=300 + i % 9, face=r4(F.yaw - PI / 2), **k)))


def domed(Y, F, w, t0, t1, y, h, lantern=False):
    """a pavilion's square dome of slate: its four sides curve in to a railed platform, ribbed with lead at the corners"""
    P = lambda k: rect(-w / 2 + k, w / 2 - k, t0 + k, t1 - k); n = 9; S = [(4.6 * (1 - math.cos(PI / 2 * i / n)) ** .8 * 1.0, h * math.sin(PI / 2 * i / n) ** 1.05) for i in range(n + 1)]; b, m = Buf(), M3(); c = (t0 + t1) / 2
    for (k0, y0), (k1, y1) in zip(S, S[1:]):
        for (a, q), (d, e) in zip(zip(P(k0), P(k0)[1:] + P(k0)[:1]), zip(P(k1), P(k1)[1:] + P(k1)[:1])): b.poly([(a[0], y0, a[1]), (q[0], y0, q[1]), (e[0], y1, e[1]), (d[0], y1, d[1])], (a[0] + q[0], .5, a[1] + q[1] - 2 * c))
    for i in range(4): m.bar([(P(k)[i][0], v, P(k)[i][1]) for k, v in S], [(-.3, -.2), (-.3, .25), (.3, .25), (.3, -.2)])
    top = P(S[-1][0]); Y.put("slate", "the pavilions' domes", b, [F.place(0, y, 0)]); m.sheet([[(x, h + .4, z) for x, z in (top[0], top[1])], [(x, h + .4, z) for x, z in (top[3], top[2])]], .6); m.rings([[(x, v, z) for x, z in offset(top, .25)] for v in (h - .1, h + .55)])
    for p, q in zip(top, top[1:] + top[:1]):
        L = math.dist(p, q); k = round(L / 1.1); g = lambda i: (p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k); m.beam((*p[:1], h + 1.5, p[1]), (q[0], h + 1.5, q[1]), .08, .1)
        for i in range(k): x, z = g(i); m.beam((x, h + .5, z), (x, h + 1.9, z), .07, .07)
    Y.put("lead", "the domes' ribs and crests", m, [F.place(0, y, 0)])
    if lantern: Y.put("lead", "the clock pavilion's lantern", M3().lathe([(3.2, 0), (3.2, .5), (2.4, .7), (2.4, 3.4), (2.9, 3.6), (2.5, 4.4), (1.2, 5.4), (.4, 5.9), (.3, 6.6), (.08, 7.2), (.03, 9)], 12), [F.place(0, y + h + .4, c)])


def pavilion(W, F, c, w, kind):
    """a pavilion: three orders of coupled columns about its middle bay, a round pediment, a square dome; the middle ones can be entered"""
    Y = W.Y; G = Frame(*F.pt(c, 0), F.yaw); d = out(G); clock = kind == "clock pavilion"; open_ = kind != "end pavilion"; f = 1.9 if clock else .0; h3 = 27.4 if not clock else 33.4; R = rect(-w / 2, w / 2, -D - (2 if clock else 0), f); back = R[0][1]; one = [G.place()]
    W.ring(pts(G, R), -.3, h3, "stone", bands=[(1.0, "foot")]); IN = offset(R, -1.1); first = A if open_ else 0
    if open_:
        hall = rect(-3.3, 3.3, back + 1.1, f - 1.1); W.ring(pts(G, hall), A, 9.0, "gallery", out=False); q = Buf(); q.flat(pts(G, hall), 9.0, False); Y.put("gallery", "the passages' ceilings", q)
        for y in range(4): m = M3(); z = back + 1.1 + (f - 1.1 - back - 1.1) * (y + .5) / 4; [m.block(*sorted((s * 3.3, s * 3.0)), z - .4, z + .4, A, 8.5) for s in (1, -1)]; m.block(-3.3, 3.3, z - .4, z + .4, 8.5, 9.0); Y.put("carved", "the passages' pilasters", m, one)
        Y.put("paving", "the passages' floors", slab(pts(G, rect(-3.4, 3.4, back, f)), -.2, A - .002), walked=True)
    else: W.ring(pts(G, IN), 0, B2 - .5, "dark", out=False)
    salon = kind == "middle pavilion"
    if clock: [W.ring(pts(G, rect(*sorted((s * 4.4, s * (w / 2 - 1.1))), back + 1.1, f - 1.1)), 0, B2 - .5, "dark", out=False) for s in (1, -1)]
    W.ring(pts(G, IN), B2, B3 - .5 if salon else h3 - .3, "salon" if salon else "dark", out=False)
    if salon: W.ring(pts(G, IN), B3, h3 - .3, "dark", out=False); rooms(W, G, IN)
    outer = 8.5; d3 = B3 + (4.6 if not clock else 4.4)
    for s_, H in ((f, G), (0, Frame(*G.pt(0, back), G.yaw + PI))):
        g = d if H is G else (-d[0], -d[1]); m0 = s_ - .55
        if open_: W.op(H.pt(0, m0), g, 3.4, A, 6.0, "semi", reach=(.8, .8), role="stone", floor=A, dress=[lambda Y, o: Y.share("carved", "the portals' archivolts", 0, lambda: archivolt(3.4, 6.0 - A, .3), o.place(o.t1, A))])
        else: W.op(H.pt(0, m0), g, 3.4, A, 6.0, "semi", reach=(.8, .8), role="stone", dress=[lambda Y, o: glaze(Y, o, "arch")])
        W.op(H.pt(0, m0), g, 3.0, B2 + .8, B2 + 4.2, "semi", reach=(.8, .8), role="stone", dress=[lambda Y, o: glaze(Y, o, "arch")]); W.op(H.pt(0, m0), g, 2.6, B3 + 1.0, d3, "semi", reach=(.8, .8), role="stone", dress=[lambda Y, o: glaze(Y, o, "arch")])
        for s in (1, -1):
            for w_, lo, hi, prof, head in ((1.9, 1.3, 5.6, "semi", "arch"), (1.75, B2 + .8, B2 + 4.6, "flat", "pediment"), (1.6, B3 + 1.1, B3 + 4.6, "flat", "lintel")) + (((1.6, 28.4, 31.2, "flat", "lintel"),) if clock else ()):
                W.op(H.pt(s * outer, m0), g, w_, lo, hi, prof, reach=(.8, .8), role="stone", dress=[lambda Y, o, head=head: glaze(Y, o, head)])
    for y, k in ((B2, 1.0), (B3, 1.0), (h3, 1.4)) + (((27.0, 1.0),) if clock else ()): moulding(Y, "stone", "pavilions' string courses", pts(G, R), [(p * k, v * k) for p, v in CORNICE], y)
    p = M3(); rows = [(1.0, B2 - 2.1, .44), (B2, B3 - B2 - .95, .4), (B3, (h3 if not clock else 27.0) - B3 - 1.2, .36)]
    for s in (1, -1):
        for k, (y, h, r) in enumerate(rows):
            carya = k == 2 and clock
            for u in (3.0, 4.75): order(Y, G, s * u, f + .85, y + (.0 if k == 0 else .35), h - (.0 if k == 0 else .35), r)
            p.block(*sorted((s * 2.35, s * 5.4)), f, f + 1.55, -.3 if k == 0 else y, y if k == 0 else y + .35); p.block(*sorted((s * 2.4, s * 5.35)), f, f + 1.45, y + h, y + h + 1.0)
            p.block(*sorted((s * 2.2, s * 5.55)), f, f + 1.75, y + h + 1.0, y + h + 1.25)
        for u in (w / 2 - .6, 6.1):
            for y, h in ((1.0, B2 - 1.9), (B2, B3 - B2 - .9), (B3, (h3 if not clock else 27.0) - B3 - 1.25)): Y.share("stone", "pilasters", ("p", r4(h)), lambda h=h: pilaster(h, .9, .24), G.place(s * u, y, f))
    yp = h3; W_ = 5.6; arc = [(-W_ * math.cos(a), yp + 3.3 * math.sin(a)) for a in (PI * i / 14 for i in range(15))]
    if clock:                                                             # (the top storey, borne by four pairs of women, after Sarazin's on the other side)
        for s in (1, -1):
            for u in (3.0, 4.75): STATUES.append((f"caryatid {len(STATUES)}", statue((*G.pt(s * u, f + .8)[:1], 27.3, G.pt(s * u, f + .8)[1]), kind="woman", pose="contrapposto", style="greek", stone="limestone", scale=2.55, seed=40 + int(u), face=r4(G.yaw - PI / 2)))); p.block(s * u - .55, s * u + .55, f + .2, f + 1.4, 27.0, 27.3)
            p.block(*sorted((s * 2.3, s * 5.5)), f, f + 1.6, 31.9, h3)
        W.op(G.pt(0, f - .55), d, 2.6, 28.0, 30.2, "semi", reach=(.8, .8), role="stone", dress=[lambda Y, o: glaze(Y, o, "arch")])
        Y.put("carved", "the clock", M3().rings([[(r * math.cos(a), yp + 1.55 + r * math.sin(a), f + t) for a in (2 * PI * i / 24 for i in range(24))] for r, t in ((1.3, .3), (1.3, 1.75), (1.1, 1.75), (1.05, 1.66))]), one); h_ = M3(); h_.beam((0, yp + 1.55, f + 1.72), (0, yp + 2.4, f + 1.72), .08, .05); h_.beam((0, yp + 1.55, f + 1.72), (.55, yp + 1.3, f + 1.72), .1, .05); [h_.beam((.85 * math.cos(a), yp + 1.55 + .85 * math.sin(a), f + 1.7), (1.0 * math.cos(a), yp + 1.55 + 1.0 * math.sin(a), f + 1.7), .06, .05) for a in (PI * i / 6 for i in range(12))]; Y.put("gold", "the clock's hands", h_, one)
    p.rings([[(x, v, t) for x, v in arc] for t in (f - .6, f + 1.0)]); p.rings([[(x * q, yp + (v - yp) * q + .0, t) for q, t in ((1.0, f + .9), (1.1, f + .9), (1.1, f + 1.75), (1.0, f + 1.75))] for x, v in arc]); p.block(-W_ * 1.1, W_ * 1.1, f - .2, f + 1.7, yp - .02, yp + .25); Y.put("stone", "the middle bays' stonework and pediments", p, one)
    if not clock: Y.share("carved", "the pediments' shields", 0, lambda: M3().rings([[(r * 1.1 * math.cos(a), 1.35 + r * 1.25 * math.sin(a), t) for a in (2 * PI * i / 18 for i in range(18))] for r, t in ((.95, 0), (.95, .3), (.75, .32), (.7, .24), (.3, .45), (.02, .5))]), G.place(0, yp, f + .98))
    for s in (1, -1):
        STATUES.append((f"pediment figure {len(STATUES)}", statue((*G.pt(s * 2.5, f + 1.35)[:1], yp + 1.0, G.pt(s * 2.5, f + 1.35)[1]), kind="woman", pose="seated", style="greek", stone="limestone", scale=1.3, seed=60 + s, face=r4(G.yaw - PI / 2)))); great(G, s * (w / 2 - 1.5), f - .3, h3 + 1.2); b = M3(); b.block(s * (w / 2 - 1.5) - .6, s * (w / 2 - 1.5) + .6, f - .9, f + .3, h3, h3 + 1.2); Y.put("stone", "the domes' pedestals", b, one)
        parapet(Y, G, *sorted((s * 6.2, s * (w / 2 - 2.1))), f - .3, h3); Y.share("stone", "pavilions' chimneys", 0, tall, G.place(s * (w / 2 - 1.9), h3, (back + f) / 2 - 2, PI / 2))
    Y.put("lead", "the pavilions' wall heads", slab(pts(G, offset(R, -.05)), h3 - .3, h3 - .03)); domed(Y, G, w, back + .7, f - 1.0, h3 - .02, 13.6 if not clock else 15.5, clock); Y.share("carved", "the domes' great dormers", 0, oeil, G.place(0, h3 + 3.6, f - 1.0)); Y.share("pane", "the great dormers' panes", 0, oeil_pane, G.place(0, h3 + 3.6, f - 1.0))


def tall(): m = M3(); m.block(-1.5, 1.5, -.6, .6, 0, 13); m.block(-1.7, 1.7, -.8, .8, 12.1, 12.5); [m.lathe([(.18, 13), (.14, 13.8)], 8, x, 0) for x in (-1, -.35, .35, 1)]; return m
def oeil(): m = M3(); m.rings([[(r * math.cos(a), 1.7 + r * math.sin(a), t) for r, t in ((1.0, -3), (1.5, -3), (1.5, .5), (1.0, .5))] for a in (2 * PI * i / 18 for i in range(19))]); m.block(-1.9, 1.9, -3, .7, -.4, .3); [m.block(*sorted((s * 1.45, s * 2.0)), -3, .5, .3, 2.0) for s in (1, -1)]; return m
def oeil_pane(): b = Buf(); b.poly([(1.02 * math.cos(a), 1.7 + 1.02 * math.sin(a), .1) for a in (2 * PI * i / 18 for i in range(18))], (0, 0, 1)); return b


def bars(m, a, b, h=.95):
    """an iron rail from point to point, its bars a hand's breadth and a half apart"""
    n = max(1, round(math.dist(a, b) / .24)); up = lambda p, v: (p[0], p[1] + v, p[2]); m.beam(up(a, h), up(b, h), .05, .06)
    for i in range(n + 1): p = tuple(a[k] + (b[k] - a[k]) * i / n for k in range(3)); m.beam(p, up(p, h), .03, .03)


ST = dict(u=5.6, n=(16, 15, 16, 15), run=.3, w=1.9, gap=.2, land=1.5)    # (the stairs in the middle pavilions)
def rooms(W, G, IN):
    """a middle pavilion's stair room beside the passage, the salon over both, its doors out to the terraces on either hand"""
    Y = W.Y; d = out(G, PI / 2); back, f = IN[0][1], IN[2][1]; rise = (B2 - A) / sum(ST["n"]); room = rect(4.4, IN[1][0], back, f); W.ring(pts(G, room), A, B2 - .5, "salon", out=False); Y.put("paving", "the passages' floors", slab(pts(G, rect(3.4, IN[1][0] + .05, back - .05, f + .05)), -.2, A - .002), walked=True); W.ring(pts(G, rect(IN[0][0], -4.4, back, f)), 0, B2 - .5, "dark", out=False)
    W.op(G.pt(3.85, f - 1.3), d, 1.5, A, A + 2.3, "flat", reach=(.8, .8), role="carved", floor=A, walk=True)
    L = ST["run"] * 16; z0 = f - 3.6; zt = z0 - 2 * ST["run"]; top = rect(ST["u"] - ST["w"] / 2 - .02, ST["u"] + ST["w"] * 1.5 + ST["gap"] + .02, zt - L + ST["run"] - ST["land"], z0)
    Y.put("boards", "the salons' floors", slab(pts(G, IN), B2 - .5, B2, [pts(G, top)]), walked=True); c = Buf(); c.flat(pts(G, IN), B3 - .5, False); Y.put("ceiling", "the salons' ceilings", c)
    S = Doc(); x, z = G.pt(ST["u"], z0); House(S).shaft("s", (x, z), G.yaw + PI / 2, A, ST["n"], rise, ST["run"], ST["w"], ST["gap"], ST["land"], soffit=.2, railing=False); EXTRA.append((f"the stair up to the terraces {len(EXTRA) + 1}", S.parts["s"], "the stair from the passage up to the terraces"))
    r = M3(); g = lambda a, b: r.beam(a, b, .07, .07); u0, u1, z1 = top[0][0], top[1][0], top[0][1]
    for a, b in (((u0, z1), (u1, z1)), ((u0, z1), (u0, z0)), ((u1, z1), (u1, zt)), ((u0, zt), (ST["u"] + ST["w"] / 2 + ST["gap"] / 2, zt))):
        n = round(math.dist(a, b) / .5); a, b = [(p[0] + (.05 if p[0] == u0 else -.05 if p[0] == u1 else 0), p[1]) for p in (a, b)]; g((a[0], B2 + 1, a[1]), (b[0], B2 + 1, b[1])); [g((a[0] + (b[0] - a[0]) * i / n, B2, a[1] + (b[1] - a[1]) * i / n), (a[0] + (b[0] - a[0]) * i / n, B2 + 1, a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]
    y, t = A, z0
    for i, n in enumerate(ST["n"]):                                       # (either side of every flight, and round its landing)
        k = -1 if i % 2 == 0 else 1; y1, t1 = y + n * rise, t + k * n * ST["run"]; c_ = ST["u"] + (0 if k < 0 else ST["w"] + ST["gap"]); side = -1 if k < 0 else 1; o_, i_ = c_ + side * (ST["w"] / 2 - .05), c_ - side * (ST["w"] / 2 - .05)
        for u in (o_, i_): bars(r, (u, y + rise, t), (u, y1, t1))
        if i < 3: e = t1 + k * (ST["land"] - .05); bars(r, (o_, y1, t1), (o_, y1, e)); bars(r, (o_, y1, e), (2 * ST["u"] + ST["w"] + ST["gap"] - o_, y1, e)); bars(r, (2 * ST["u"] + ST["w"] + ST["gap"] - o_, y1, e), (2 * ST["u"] + ST["w"] + ST["gap"] - o_, y1, t1))
        y, t = y1, t1
    Y.put("iron", "the stairs' rails", r, [G.place()])
    for s in (1, -1): W.op(G.pt(s * (IN[1][0] + .55), -2.6), (d[0] * s, d[1] * s), 1.3, B2, B2 + 2.5, "flat", reach=(.8, .8), role="carved", floor=B2)
    for i, (u, t) in enumerate(((-7.5, -7), (-7.5, -13), (-2, -14.5))): b = M3(); b.block(-.5, .5, -.5, .5, 0, 1.0); b.block(-.6, .6, -.6, .6, .9, 1.0); Y.share("carved", "the salons' plinths", 0, lambda b=b: b, G.place(u, B2, t)); x, _, z, _ = G.place(u, 0, t); STATUES.append((f"salon figure {len(STATUES)}", statue((x, B2 + 1.0, z), kind=("woman", "man", "woman")[i], pose=("contrapposto", "orator", "offering")[i], style="greek", stone="marble", scale=1.05, seed=80 + i, face=r4(G.yaw - PI / 2))))


# ---- the pyramid and the hall -----------------------------------------------------------------------------------------
HA, HH, PY, DEEP = 17.71, 21.64, .5, -8.6                                # half its side, its height, its kerb; the hall's floor
GATE = (2.35, 3.5)                                                       # the door: half its width, its head


def clip2(P, a, b, c):
    """the part of a polygon [(u, v), ...] where a u + b v >= c"""
    Q = []
    for p, q in zip(P, P[1:] + P[:1]):
        s, t = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if s >= 0: Q.append(p)
        if (s >= 0) != (t >= 0): k = s / (s - t); Q.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
    return Q


def glass(Y, half, h, n, c=(0, 0), yaw=0.0, y=PY, gate=None, name="the pyramid", bar=.07):
    """a glass pyramid: each side's lozenges between two families of bars that run with its hips, a row of triangles at the foot, a lighter net of steel behind it"""
    for s in range(4):
        F = Frame(*c, yaw + s * PI / 2); at = lambda i, j: (-half + 2 * half * (i + j / 2) / n, h * j / n); up = lambda p, d=0: (p[0], p[1] - d * .6, half * (1 - p[1] / h) - d); b, m, k = Buf(), M3(), M3(); g = gate if s == 3 else None
        parts = lambda P: [P] if not g else [q for q in (clip2(P, -1, 0, g[0]), clip2(P, 1, 0, g[0]), clip2(clip2(clip2(P, 1, 0, -g[0]) or [(9, 9)], -1, 0, -g[0]) or [(9, 9)], 0, 1, g[1])) if len(q) > 2]
        for i in range(n):
            for e in range(i, n):
                j = e - i; P = [at(i, j), at(i + 1, j - 1), at(i + 1, j), at(i, j + 1)] if j else [at(i, 0), at(i + 1, 0), at(i, 1)]
                for q in parts(P): b.poly([up(p) for p in q], (0, half / h, 1))
        def line(a, q, t=bar, d=0.0, M=m):
            if g:                                                         # (a bar stops at the door)
                S = [(a[0] + (q[0] - a[0]) * v / 160, a[1] + (q[1] - a[1]) * v / 160) for v in range(161)]; S = [p for p in S if abs(p[0]) > g[0] or p[1] > g[1]]
                R = [[S[0]]]; step = math.dist(a, q) / 160 * 1.5; [R[-1].append(p) if math.dist(p, R[-1][-1]) < step else R.append([p]) for p in S[1:]]; R = [(r[0], r[-1]) for r in R if len(r) > 1]
            else: R = [(a, q)]
            for a, q in R: M.beam(up(a, d), up(q, d), t, t * 1.4)
        for i in range(n): line(at(i, 0), at(i, n - i)); i and line(at(i, 0), at(0, i))
        if half > 9:
            for i in range(3, n, 3): line(at(i, 0), at(i, n - i), .06, .95, k); line(at(i, 0), at(0, i), .06, .95, k)
            for i in range(0, n, 3):
                for j in range(3, n - i, 3): p = at(i, j); i and not (g and abs(p[0]) < g[0] + .6 and p[1] < g[1] + 1) and k.beam(up(p), up(p, .95), .05, .05)
            Y.put("steel", f"{name}'s inner net", k, [F.place(0, y, 0)])
        m.beam((-half, 0, half), (0, h, 0), bar * 1.6, bar * 1.6); Y.put("steel", f"{name}'s lattice", m, [F.place(0, y, 0)]); Y.put("clear", f"{name}'s glass", b, [F.place(0, y, 0)])
    K = offset(rect(-half, half, -half, half), .55); hole = rect(-half + .1, half - .1, -half + .1, half - .1); F = Frame(*c, yaw); g = gate[0] if gate else None
    if not g: Y.put("granite", "the small pyramids' kerbs", slab(pts(F, K), 0, y, [pts(F, hole)]))
    else: a, b_ = half + .55, half - .1; Y.put("granite", f"{name}'s kerb", slab([(-a, -a), (a, -a), (a, a), (-a, a), (-a, g), (-b_, g), (-b_, b_), (b_, b_), (b_, -b_), (-b_, -b_), (-b_, -g), (-a, -g)], 0, y))


def railing(Y, line, h=1.05, name="glass balustrades"):
    """a pane of glass under a steel handrail, along points"""
    b, m = Buf(), M3()
    for p, q in zip(line, line[1:]): b.poly([p, q, (q[0], q[1] + h, q[2]), (p[0], p[1] + h, p[2])], (q[2] - p[2], 0, p[0] - q[0])); m.beam((p[0], p[1] + h, p[2]), (q[0], q[1] + h, q[2]), .05, .05)
    for p in (line[0], line[-1]): m.beam(p, (p[0], p[1] + h, p[2]), .05, .05)
    Y.put("clear", name, b); Y.put("steel", name + "' handrails", m)


def tiled(R, y0, y1):
    """slabs over rectangles (x0, x1, z0, z1), pierced under the small pyramids"""
    eyes = [(c, pts(Frame(*c, PI / 4), rect(-3.85, 3.85, -3.85, 3.85))) for c in SMALL]
    return [slab(rect(*r), y0, y1, [e for c, e in eyes if r[0] < c[0] < r[1] and r[2] < c[1] < r[3]]) for r in R]


SC, SR = (-3.0, 0.0), (2.3, 3.9)                                         # the spiral stair's middle, its inner and outer radius
def hall(Y, W):
    """the hall: a square under the pyramid, an arm to each wing under its small pyramid; the landing at the door, the spiral stair round the lift, a straight stair beside it"""
    a, w, L = 19.0, 5.8, 52.0; P = [(-a, -a), (-w, -a), (-w, -L), (w, -L), (w, -a), (a, -a), (a, -w), (L, -w), (L, w), (a, w), (a, a), (w, a), (w, L), (-w, L), (-w, a), (-a, a)]; W.ring(P, DEEP, -.5, "concrete", out=False); Y.put("chassagne", "the hall's floor", slab(offset(P, .1), DEEP - .3, DEEP), walked=True)
    [Y.put("concrete", "the hall's ceiling", b) for b in tiled([(-a - .3, -HA + .1, -a, a), (HA - .1, a, -a, a), (-HA + .1, HA - .1, -a, -HA + .1), (-HA + .1, HA - .1, HA - .1, a), (-w, w, -L, -a), (-w, w, a, L), (a, L, -w, w)], -.5, -.3)]; m = M3()
    for k, (dx, dz) in enumerate(((0, -1), (1, 0), (0, 1))):              # (the ways on into the wings: a broad portal, shut)
        x, z = dx * (L - .02), dz * (L - .02); F = Frame(x, z, facing((-dx, -dz))); m = M3(); [m.block(*sorted((s * 2.2, s * 2.9)), 0, .5, 0, 3.6) for s in (1, -1)]; m.block(-2.9, 2.9, 0, .5, 3.6, 4.3); Y.put("chassagne", "the ways into the wings", m, [F.place(0, DEEP, 0)]); q = M3(); [q.block(s * 1.1 - 1.08, s * 1.1 + 1.08, .05, .14, 0, 3.6) for s in (1, -1)]; Y.put("steel", "the wings' doors", q, [F.place(0, DEEP, 0)])
    for sx in (1, -1):
        for sz in (1, -1): Y.share("concrete", "the hall's pillars", 0, lambda: M3().box(0, 0, 1.2, 1.2, 0, -DEEP - .5), SITE.place(sx * 18.2, DEEP, sz * 18.2))
    e = [(SC[0] + SR[1] * math.cos(PI + t), SC[1] + SR[1] * math.sin(PI + t)) for t in (math.radians(v) for v in (22, 11, 0, -11, -22))]; X = -7.6; land = [(-18.3, -7), (X, -7), (X, -1.5), *e, (X, 1.5), (X, 7), (-18.3, 7)]; Y.put("chassagne", "the landing at the door", slab(land, -.4, .06), walked=True)
    r = lambda *q: railing(Y, [(x, .06, z) for x, z in q]); r((-17.3, -6.95), (X - .05, -6.95), (X - .05, -1.5), (e[0][0] - .1, -1.44)); r((-17.3, 6.95), (X - .05, 6.95), (X - .05, 6.75)); r((X - .05, 4.25), (X - .05, 1.5), (e[-1][0] - .1, 1.44))
    for x, z in ((-16.6, -5.5), (-16.6, 5.5), (-9.0, -5.5), (-9.0, 5.5)): Y.share("concrete", "the landing's columns", 0, lambda: M3().lathe([(.34, 0), (.34, .06 - .4 - DEEP)], 20), SITE.place(x, DEEP, z))
    n, H = 54, .06 - DEEP; turn = 5.45; arc = 44; first = -90 - arc / 2 - n * turn; rr = sum(SR) / 2
    EXTRA.append(("the spiral stair", {"type": "spiral-stair", "radius": SR[1], "newel": SR[0], "turn": turn, "top": r4(H), "steps": n, "soffit": .3, "post": False, "landing": r4(math.radians(arc) * rr), "at": [[SC[0], DEEP, SC[1], r4(math.radians(first))]]}, "the spiral stair, free of any pillar, round the open lift"))
    q = lambda R, a, v: (SC[0] + R * math.sin(math.radians(a)), DEEP + v, SC[1] + R * math.cos(math.radians(a)))
    for R in (SR[0] + .04, SR[1] - .04): railing(Y, [q(R, first + turn * (i + .5), H * (i + 1) / n) for i in range(0, n, 3)] + [q(R, first + turn * n, H)] + ([q(R, first + turn * n + arc * k / 4, H) for k in range(1, 5)] if R < 3 else []), name="the spiral stair's glass")
    railing(Y, [q(R, first + turn * n + arc - .5, H) for R in (SR[0] + .05, SR[1] - .05)], name="the spiral stair's glass"); lift = M3().lathe([(1.9, 0), (1.9, .14)], 28); Y.put("steel", "the lift's platform", lift, [SITE.place(SC[0], DEEP, SC[1])], walked=True); railing(Y, [q(1.85, a, .14) for a in range(25, 336, 15)], name="the lift's glass")
    S = Doc(); N = 27; run_ = .3; rise = H / (2 * N); EXTRA.append(("the straight stair", {"type": "flight", "steps": 2 * N, "rise": r4(rise), "run": run_, "width": 2.4, "soffit": .35, "at": [[r4(X + 2 * N * run_), DEEP, 5.5 - 1.2, PI]]}, "the way down beside it (escalators in truth)"))
    for z in (4.34, 6.66): railing(Y, [(X + 2 * N * run_ - run_ * i, DEEP + rise * (i + 1 if i < 2 * N else i), z) for i in range(0, 2 * N + 1, 3)], name="the straight stair's glass")
    desk = M3(); desk.rings([[(x * k, v, z * k) for x, z in circle(0, 0, 1, 24)] for k, v in ((2.6, 0), (2.6, 1.05), (2.0, 1.05), (2.0, .0))]); Y.put("chassagne", "the hall's desk", desk, [SITE.place(12.5, DEEP, -9.5)])


SMALL = [(.35, -45.3), (46.05, 0), (.3, 45.3)]
def court(Y, W):
    """the court: its granite setts, the seven basins, the door into the pyramid, the king"""
    [Y.put("setts", "the court's paving", b, walked=True, about="the court, its setts laid in squares") for b in tiled([(-92, -HA + .1, -62.6, 64.5), (HA - .1, 104, -62.6, 64.5), (104, 128.4, -58.6, 58.6), (-HA + .1, HA - .1, -62.6, -HA + .1), (-HA + .1, HA - .1, HA - .1, 64.5)], -.3, .05)]
    basins = [f.outer for f in MAP.find(amenity="fountain") if f.area < 700 and f.area > 300 and abs(f.centre[0]) < 40 and abs(f.centre[1]) < 40]; print("basins", len(basins))
    for P in basins:
        Q = [p for i, p in enumerate(P) if abs((p[0] - P[i - 1][0]) * (P[(i + 1) % len(P)][1] - p[1]) - (p[1] - P[i - 1][1]) * (P[(i + 1) % len(P)][0] - p[0])) > 6]; Q = offset(Q, -.9); Y.put("granite", "the basins' rims", slab(Q, 0, .5, [offset(Q, -.55)])); w = Buf(); w.flat(offset(Q, -.5), .42); Y.put("water", "the basins' water", w); c = [sum(p[k] for p in Q) / len(Q) for k in (0, 1)]; j = M3().lathe([(.05, 0), (.07, 1.5), (.12, 2.6), (.05, 2.9), (.01, 3.0)], 8); Y.share("jet", "the jets", 0, lambda: j, SITE.place(c[0], .4, c[1]))
    g, h = GATE; h += PY; x1 = -HA * (1 - (h - PY) / HH); x0 = -HA - 1.3; m = M3()                             # (the door's box of steel and glass, from the slope out)
    for s in (1, -1): m.block(x0, x0 + .14, *sorted((s * g, s * (g - .14))), .05, h); m.beam((x0, h - .07, s * (g - .07)), (x1, h - .07, s * (g - .07)), .14, .14); b = Buf(); b.poly([(x0, .05, s * (g - .07)), (-HA, .05, s * (g - .07)), (x1, h, s * (g - .07)), (x0, h, s * (g - .07))], (0, 0, s)); Y.put("clear", "the door's glass", b)
    m.block(x0, x0 + .14, -g, g, h - .2, h); [m.beam((x0 + .07, .05, z), (x0 + .07, h, z), .1, .1) for z in (-1.0, 1.0)]; Y.put("steel", "the door's frame", m); b = Buf(); b.poly([(x0, h, -g), (x1, h, -g), (x1, h, g), (x0, h, g)], (0, 1, 0)); Y.put("clear", "the door's glass", b); Y.put("steel", "the door's sill", slab(rect(x0, -HA + .3, -g, g), -.05, .06), walked=True)
    p = M3(); p.block(-2.0, 2.0, -3.3, 3.3, .0, .5); p.block(-1.6, 1.6, -2.9, 2.9, .5, 3.4); p.block(-1.85, 1.85, -3.1, 3.1, 3.4, 3.75); X, Z = -61.8, 16.9; Y.put("stone", "the king's pedestal", p, [SITE.place(X, 0, Z, -PI / 2)]); EXTRA.append(("Louis XIV", {"type": "component", "use": "components/equestrian", "params": {"S": 1.7, "kind": "man", "seed": 17, "pose": "enthroned", "stone": "bronze"}, "at": [[X, 3.75, Z, r4(-PI / 2)]], "flatRoof": True}, "Louis XIV on horseback, a cast in lead after Bernini's marble; he marks the axis of the Champs-Elysees, which the palace itself misses"))


def corner(W, x0, x1, z0, z1, side):
    """the block where a side range meets the Sully wing"""
    Y = W.Y; F = Frame((x0 + x1) / 2, z1 if side == "n" else z0, 0 if side == "n" else PI); w = x1 - x0; W.ring(pts(F, rect(-w / 2, w / 2, -D - 4, 0)), -.3, TOP, "stone", bands=[(1.0, "foot")]); I = rect(-w / 2 + 1, w / 2 - 1, -D - 3, -1); W.ring(pts(F, I), 0, TOP - .2, "dark", out=False)
    u0 = w / 2 if side == "n" else -w / 2; vis = (-w / 2, -w / 2 + 24.9) if side == "n" else (w / 2 - 24.9, w / 2); us = [vis[0] + 24.9 * k for k in (.18, .5, .82)]; upper(W, F, us, 0, ground=True); B = Frame(*F.pt(0, -D - 4), F.yaw + PI); n = 9; upper(W, B, [-w / 2 + w * (i + .5) / n for i in range(n)], 0, first="lintel", ground=True)
    for y, k in ((B2, 1), (B3, .8), (TOP, 1.25)): moulding(Y, "stone", "pavilions' string courses", pts(F, rect(-w / 2, w / 2, -D - 4, 0)), [(p * k, v * k) for p, v in CORNICE], y)
    for k in (.34, .66):
        for y, h in ((1.0, B2 - 1.9), (B2, B3 - B2 - .7), (B3, TOP - B3 - 1.1)): Y.share("stone", "pilasters", h if y > 1 else "low", lambda h=h: pilaster(h), F.place(vis[0] + 24.9 * k, y, 0))
    Y.put("lead", "the pavilions' wall heads", slab(pts(F, rect(-w / 2 + .05, w / 2 - .05, -D - 3.95, -.05)), TOP - .3, TOP - .03)); parapet(Y, F, vis[0] + .3, vis[1] - .3, .1, TOP); mansard(Y, F, -w / 2 + .3, w / 2 - .3, -D - 3.6, -.5, TOP - .02, 6.2); [Y.share("carved", "dormers", 0, lucarne, F.place(u, TOP + .9, -.55)) and None for u in us]; [Y.share("pane", "dormers' panes", 0, lucarne_pane, F.place(u, TOP + .9, -.55)) for u in us]


ABOUT = ("THE LOUVRE'S COUR NAPOLEON, Paris: the court Napoleon III's architects Visconti and Lefuel walled in with the New Louvre in 1852-57 -- arcades under a terrace where the great men of France stand in stone, pavilions of coupled columns under square domes of slate, the Pavillon de l'Horloge at its head -- "
         "and in its middle the glass pyramid of I. M. Pei, opened in 1989: 35.42 m square, 21.64 m high, 673 panes on a net of steel, with three small ones and seven basins round it. One goes in at its west side and down the spiral stair into the hall under the court, can walk the arcades and the passages through the palace, "
         "and climb from the Richelieu and Denon passages to the terraces. The plan (c) OpenStreetMap contributors, ODbL 1.0. What is estimated or left out: code/tools/archgen/louvre.py")
def rules(role):
    R = []
    def add(r, pattern=None, palette=None, **k): R.append({"parts": sorted(role[r]), **({"pattern": pattern} if pattern else {}), **({"palette": palette} if palette else {}), **k})
    CREAM = ["#d8cfbb", "#cdc3ad", "#e0d8c7", "#c3b9a3"]
    add("stone", "stone/ashlar fine", CREAM); add("foot", "stone/ashlar", CREAM); add("gallery", "stone/ashlar fine", ["#e0d6c0", "#d6cbb2", "#e8dfcc", "#cdc1a6"]); add("slate", "roofs/slate", "slate"); add("lead", "roofs/sheet metal", "lead"); add("setts", "floors/sampietrini", ["#8d8a83", "#7f7c76", "#9a978f", "#74716b"], scale=1.5); add("paving", "floors/flagstones", "sandstone-grey")
    add("granite", color="#6f6c6a", accent="#5f5c5a", pat="plain"); add("chassagne", "floors/flagstones", ["#dfcdb0", "#d6c2a2", "#e6d7bd", "#cdb896"], scale=1.4); add("boards", "timber/boards", "oak"); add("threshold", "floors/flagstones", "sandstone-grey"); add("clear", "materials/paint", ["#c9d6d8", "#bccbce", "#d6e0e1", "#a9babd"], opacity=.22, moss=False); add("jet", "materials/paint", ["#e9f1f3", "#dbe7ea", "#f2f7f8", "#cfdde1"], opacity=.5, moss=False); add("water", color="#46606a", accent="#3b545e", pat="plain")
    for r, c, a in (("carved", "#ddd1b7", "#cabc9e"), ("concrete", "#e6e2da", "#d8d3c9"), ("salon", "#9c4a3f", "#873e35"), ("ceiling", "#ece5d4", "#ddd4bf"), ("dark", "#35322e", "#2b2926"), ("sash", "#e9e4d8", "#d6d0c2"), ("pane", "#4f5d66", "#424e56"), ("steel", "#a9b0b4", "#949b9f"), ("iron", "#2c2d2f", "#232426"), ("gold", "#c9a24a", "#ad883a")): add(r, color=c, accent=a, pat="plain")
    return R + [{"parts": ["the spiral stair", "the straight stair"], "pattern": "floors/flagstones", "palette": ["#dfcdb0", "#d6c2a2", "#e6d7bd", "#cdb896"]}, {"parts": [n for n, *_ in EXTRA if n.startswith("the stair up")], "pattern": "stone/ashlar fine", "palette": CREAM}]


def write(Y, doors):
    D_ = Doc(); foot = lambda d: (min(d["verts"][1::3]) if d["type"] == "mesh" else 0) + min(a[1] for a in d["at"]) - (.3 if d.get("walked") else 0)
    for n, d, about in sorted([*Y.parts, *EXTRA, *((n, s, None) for n, s in STATUES)], key=lambda p: foot(p[1]) + (.5 if p[1]["type"] == "marker" else 0)): D_.add(n, d, about)
    dig = [r4(v) for v in (-HA, -HA, HA, HA)]; D_.add("room: the hall under the pyramid", {"type": "interior", "plan": {"points": [[-19, -19], [19, -19], [19, 19], [-19, 19]]}, "height": 8, "at": [[0, DEEP - .05, 0, 0]]})
    D_.write("assets/architecture/louvre.json", "Louvre, Cour Napoléon", ABOUT, params={"detail": 4}, railing=False, era="1852-1989", region="France, Paris", signature=["the pyramid's lattice", "the pavilions' domes"], site={"dig": [dig, *([r4(c[0] - 3.8), r4(c[1] - 3.8), r4(c[0] + 3.8), r4(c[1] + 3.8)] for c in SMALL)], "_dig": "the ground opened under the pyramids: the hall lies 8.6 m down"})
    write_json("assets/finishes/louvre.json", {"name": "Louvre, Cour Napoléon", "building": "architecture/louvre", "_about": "The Louvre's court: cream Paris stone, slate and lead, glass and steel (code/tools/archgen/louvre.py).", "stone": {"color": "#d9ccb0", "accent": "#cfc1a3", "pat": "ashlar"}, "rules": rules(Y.role)})
    index_add(("Architecture", "architecture/louvre"), ("Finishes", "finishes/louvre")); print("parts", len(D_.parts), "statues", len(STATUES))


if __name__ == "__main__":
    Y = Yard(); W = Walls(Y)
    for F, R in RANGES.values():
        for kind, a, b in R: wing(W, F, a, b, kind == "wing") if kind in ("wing", "range") else pavilion(W, F, (a + b) / 2, b - a, kind)
    corner(W, 104.0, 148.5, -82.7, -58.7, "n"); corner(W, 104.0, 148.5, 58.7, 82.7, "s")
    glass(Y, HA, HH, 18, gate=GATE); [glass(Y, 4.0, 5.0, 4, c, PI / 4, name="the small pyramids") for c in SMALL]
    court(Y, W); hall(Y, W); W.finish(); Y.flush(); write(Y, W.doors)
