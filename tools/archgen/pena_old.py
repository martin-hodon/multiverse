"""PENA PALACE (pena_palace.py): the old monastery with its cloister, the chapel and the clock tower, the Queen's Terrace over its arcades, the Arches Yard,
the kitchen. Measured in the monastery's frame M (a along its front, b back from it) and the chapel's C (c along its axis, d across)."""
from pena_palace import *

RED, m_, c_ = "red wall", M.pt, C.pt; PM = 11.9
mrect, crect = (lambda *r: rect(M, *r)), (lambda *r: rect(C, *r)); mp = lambda L: [M.pt(*p) for p in L]


def col(role, name, places, h, r=.11, n=8, cap=True):
    """a small column: base, shaft, a flaring capital of leaves"""
    def make():
        m = M3(); m.block(-r * 1.6, r * 1.6, -r * 1.6, r * 1.6, 0, r * .8); m.lathe([(r * 1.45, r * .8), (r * 1.3, r * 1.4), (r, r * 1.8), (r * .92, h - r * 3.4), (r * 1.2, h - r * 2.6), (r * 1.75, h - r * .9)], n)
        m.block(-r * 1.9, r * 1.9, -r * 1.9, r * 1.9, h - r * .9, h); return m
    for x, y, z, yaw in places: Y.share(role, name, (r4(h), r, n), make, SITE.place(x, y, z, yaw))


def arcade(at, d, w, k, sill, spring, head="semi", reach=(1, 1), r=.1, role="stone trim", ends=True, trim=True, **kw):
    """k arches in one opening, on columns at the springings (two deep where the wall is thick)"""
    o = W.op(at, d, w, sill, spring, ("arcade", k, head), reach, role=role, **kw); e = w / k
    def cols(Y, o):
        ts = [(o.t0 + o.t1) / 2] if o.t1 - o.t0 < .75 else [o.t0 + .2, o.t1 - .2]
        for i in range(0 if ends else 1, k + (1 if ends else 0)):
            u = -w / 2 + e * i; u += .09 if i == 0 else -.09 if i == k else 0
            col(role, "arcade columns", [(*(lambda p: (p[0], sill, p[1]))(o.pt(u, t)), o.yaw()) for t in ts], spring - sill, r)
        if trim:
            P = rel(o)[1:-1]; Y.share(role, "arcade archivolts", (r4(w), k, head), lambda: outline_band(M3(), P, .1, .05), o.place(o.t1, o.sill))
    o.kw["dress"] = [*kw.get("dress", ()), cols]; return o


def rampwall(role, name, p, q, y0, y1, t, h, foot=0):
    """a parapet climbing beside a stair, its coping aslope"""
    m = M3(); d = math.dist(p, q); n = ((q[1] - p[1]) / d * t / 2, -(q[0] - p[0]) / d * t / 2)
    m.rings([[(a[0] + s * n[0], v, a[1] + s * n[1]) for s, v in ((-1, f), (1, f), (1, y + h), (-1, y + h))] for a, y, f in ((p, y0, min(y0, foot) - .02), (q, y1, min(y1, foot) - .02))]); Y.put(role, name, m)
    c = M3(); k = 1.5; N_ = max(1, math.ceil(d / 1.2)); c.rings([[(p[0] + (q[0] - p[0]) * t + s * n[0] * k, y0 + (y1 - y0) * t + h + v, p[1] + (q[1] - p[1]) * t + s * n[1] * k) for s, v in ((-1, -.02), (1, -.02), (.7, .12), (-.7, .12))] for t in [i / N_ for i in range(N_ + 1)]]); Y.put("stone trim", "stair copings", c)


# ==== THE MONASTERY ===================================================================================================
MX = mp([(30.8, -25.7), (30.8, 0), (25.2, 0), (25.2, -2.7), (6, -2.7), (6, 0), (0, 0), (0, -5.5), (4.9, -5.5), (4.9, -25.4)]); MF = [(1.0, "stone foot")]
W.ring(MX[:9], G - .6, PM, RED, bands=MF, closed=False, skip=(7,)); W.ring(MX[7:], A, PM, RED, closed=False, roles={1: YEL}, skip=())
AT, ST = mrect(0, 6, -5.5, 0), mrect(25.2, 30.8, -5.5, 0)      # (the corner towers)
W.ring(AT, PM, 14.6, RED); W.ring(ST, PM, 14.0, RED)
GARTH, GIN, GOUT = mrect(13.7, 22.1, -19.6, -11.0), mrect(13.35, 22.45, -19.95, -10.65), mrect(11.4, 24.5, -21.7, -8.9)
for y, h, nm in ((B, 3.1, "lower cloister"), (A, 3.7, "upper cloister")):
    room(nm, GOUT, y, h, "plaster cream", None, dado=("cloister tile", 2.3 if y == B else 2.1), ceil=None, cornice=False); W.ring(GIN, y, y + h, "plaster cream"); flat("terracotta", f"{nm} walk", GOUT, y, holes=[GIN])
W.ring(GARTH, B, PM, "cloister wall", out=False); flat("garth tile", "cloister garth", GARTH, B)
sh = ("wood dado", 1.0); az = ("azulejo dado", 1.35)
ROOM_B = {"main stair": ((5.6, 10.8, -24.4, -16.3), G, 6.5, "plaster cream", "marble floor", ("azulejo dado", 2.2)), "pantry": ((5.6, 10.8, -15.7, -12.7), B, 3.1, "plaster cream", "tile floor", az), "dining room": ((5.6, 10.8, -12.2, -3.4), B, 3.1, "stucco dining", "tile floor", None),
          "King's studio": ((11.4, 17.4, -8.2, -3.4), B, 3.1, "paper gold", "boards", sh), "King's bedroom": ((17.9, 24.6, -8.2, -3.4), B, 3.1, "paper damask red", "parquet", sh), "King's bathroom": ((25.65, 30.1, -5.6, -.7), B, 3.1, "plum wall", "bath tile", ("bath wall", 1.5)),
          "King's dressing room": ((25.2, 30.1, -12.5, -6.1), B, 3.1, "paper stripe", "parquet", sh), "chamberlain's room": ((25.2, 30.1, -20.6, -13.0), B, 3.1, "paper lozenge", "parquet", sh),
          "waiting room": ((5.6, 10.8, -24.4, -20.4), A, 4.2, "stucco lace", "parquet", sh), "tea room": ((5.6, 10.8, -19.9, -15.0), A, 4.2, "stucco rose", "parquet", sh), "Queen's cabinet": ((5.6, 10.8, -14.5, -8.9), A, 4.2, "stucco star", "parquet star", sh),
          "Queen's bedroom": ((6.2, 13.4, -8.4, -3.4), A, 4.2, "stucco moorish", "parquet star", sh), "Queen's dressing room": ((13.9, 19.3, -8.4, -3.4), A, 4.2, "paper damask green", "parquet", sh), "Queen's bathroom": ((19.8, 24.6, -8.4, -3.4), A, 4.2, "plaster cream", "bath tile", ("bath wall", 1.6)),
          "Queen's study": ((25.65, 30.1, -7.5, -.7), A, 4.2, "paper gold", "parquet", sh), "lady-in-waiting's room": ((25.2, 30.1, -14.5, -8.0), A, 4.2, "paper lozenge", "parquet", sh), "ladies' sitting room": ((25.2, 30.1, -20.6, -15.0), A, 4.2, "paper stripe", "parquet", sh),
          "Arab Room": ((.7, 5.4, -4.8, -.7), A, 4.0, "arab wall", "parquet star", None), "stair to the upper cloister": ((12.6, 22.0, -23.9, -22.3), B, 7.6, "plaster cream", "terracotta", None)}
for n, (r, y, h, w, f, dd) in ROOM_B.items(): room(n, mrect(*r), y, h, w, f, dado=dd, roles={0: "arab wall 1", 1: "arab wall 2", 2: "arab wall 3", 3: "arab wall 4"} if n == "Arab Room" else {}, frieze=("stucco frieze", .55) if w.startswith(("stucco", "paper")) and y == A else None, ceil=None if n == "dining room" else "ceiling lattice" if n == "Arab Room" else "ceiling plain", cornice=n not in ("dining room", "Arab Room"))
MP = mp([(4.9, -25.7), (30.8, -25.7), (30.8, 0), (25.2, 0), (25.2, -2.7), (6, -2.7), (6, 0), (0, 0), (0, -5.5), (4.9, -5.5)])
SHH, SCH = mrect(5.6, 10.8, -24.4, -16.3), mrect(12.6, 19.9, -23.9, -22.3)
slab("monastery floor 1", MP, 3.16, B - .02, holes=[SHH]); slab("monastery floor 2", MP, 6.62, A - .02, holes=[GARTH, SCH]); slab("monastery roof", MP, PM - .3, PM - .02, "roof flat", holes=[GARTH])
slab("upper stair landing", mrect(19.9, 22.0, -23.9, -22.3), 6.62, A - .02)
D_ = lambda a, b, ax, y, h=2.35, w=1.2, **kw: door(M, a, b, (1, 0) if ax == "a" else (0, 1), w, y, h, **kw)
for a, b, ax, y, h in ((8.4, -12.45, "b", B, 2.3), (11.1, -10.0, "a", B, 2.3), (11.1, -5.8, "a", B, 2.3), (17.65, -5.8, "a", B, 2.3), (24.9, -4.6, "a", B, 2.3), (27.6, -5.85, "b", B, 2.3), (27.6, -12.75, "b", B, 2.3), (24.85, -16.5, "a", B, 2.3), (14.4, -8.55, "b", B, 2.3), (11.1, -17.35, "a", B, 2.4),
                       (9.7, -16.0, "b", B, 2.3), (13.3, -22.0, "b", B, 2.3), (20.9, -22.0, "b", A, 2.5), (8.2, -20.15, "b", A, 2.6), (8.2, -14.75, "b", A, 2.6), (8.2, -8.65, "b", A, 2.6), (13.65, -5.9, "a", A, 2.6), (19.55, -5.9, "a", A, 2.6), (24.9, -4.6, "a", A, 2.6), (27.6, -7.75, "b", A, 2.6),
                       (27.6, -14.75, "b", A, 2.6), (24.85, -17.5, "a", A, 2.6), (11.1, -11.7, "a", A, 2.6), (16.6, -8.65, "b", A, 2.6), (5.8, -4.1, "a", A, 2.3)): D_(a, b, ax, y, h, 1.1 if (a, y) == (5.8, A) else 1.2)
door(M, 8.0, -24.9, (0, -1), 1.2, A, 2.5, reach=(1.7, 1.7)); door(M, 5.2, -17.3, (-1, 0), 1.3, A, 2.5, leaf="outer", dress=[casing(both=False), HOOD]); door(M, 2.7, -5.15, (0, -1), 1.2, A, 2.3, leaf="outer", dress=[casing(both=False), HOOD])
WIN = lambda a, b, d, y, sill=.85, h=1.25, w=1.1, dress=HOOD, prof="semi", st="cross": window(M, a, b, d, w, y + sill, h, prof, st, dress, reach=(1.4, 1.4))
for b in (-22.4, -19.0, -15.9, -11.7, -7.0): WIN(5.3, b, (-1, 0), A, .85, 1.7)
for a in (8.2, 11.6, 15.2, 18.0, 21.0, 23.4): WIN(a, -3.05, (0, 1), A, .85, 1.7)
for a in (8.2, 12.6, 16.3, 19.6, 22.8): WIN(a, -3.05, (0, 1), B)
door(M, 14.45, -3.05, (0, 1), 1.2, B, 2.2, prof="semi", leaf=None, dress=[casing(both=False), HOOD])
for y, h in ((B, 1.25), (A, 1.7)):
    WIN(27.7, -.35, (0, 1), y, .85, h)
    for b in (-2.9, -9.6 if y == B else -10.0, -15.2 if y == B else -12.6, -18.6): WIN(30.45, b, (1, 0), y, .85, h)
WIN(3.0, -.35, (0, 1), A, 1.0, 1.3); WIN(.35, -2.8, (-1, 0), A, 1.0, 1.3)
BL = lambda a, b, d, w, sill, h, prof="semi", dress=HOOD: blind(*M.pt(a, b), (d[0] * math.cos(M.yaw) + d[1] * math.sin(M.yaw), -d[0] * math.sin(M.yaw) + d[1] * math.cos(M.yaw)), w, sill, h, prof, dress)
for b in (-2.9, -9.6, -15.2, -21.8): BL(30.8, b, (1, 0), .7, 1.6, .7, "seg", PLAIN)
for y in (B + .9, .9): BL(3.0, 0, (0, 1), 1.0, y, 1.1); BL(27.7, 0, (0, 1), .9, .9, .9) if y < 1 else None
for y in (12.6,): [BL(a, 0, (0, 1), .7, y, .7, dress=PLAIN) for a in (3.0, 28.0)]
# the cloister's arcades: two bays a side, each of three arches
for y, sp in ((B, 1.95), (A, 1.75)):
    for (a, b), d, L in (((17.9, -10.8), (0, 1), 8.4), ((17.9, -19.8), (0, -1), 8.4), ((13.5, -15.3), (-1, 0), 8.6), ((22.3, -15.3), (1, 0), 8.6)):
        for s in (-1, 1): p = (a + (s * L / 4.15 if d[1] else 0), b + (s * L / 4.15 if d[0] else 0)); q = M.pt(*p); v = (M.pt(p[0] + d[0], p[1] + d[1])[0] - q[0], M.pt(p[0] + d[0], p[1] + d[1])[1] - q[1]); arcade(q, v, 3.3, 3, *((y, y + sp) if y == B and s * d[1] > 0 else (y + .75, y + sp)), "semi", (.8, .8), trim=False, **({"floor": y} if y == B and s * d[1] > 0 else {}))
for a, b in ((17.9, -11.0), (17.9, -19.6), (13.7, -15.3), (22.1, -15.3)): q = M.pt(a, b); Y.put("cloister wall", "cloister buttresses", lathe([(.5, B), (.5, PM - .9), (.38, PM - .4)], 12, x=q[0], z=q[1]))
moulding(Y, "stone trim", "cloister string courses", GARTH, [(0, -.1), (.1, -.06), (.12, .06), (0, .1)], A - .15, out=-1); moulding(Y, "stone trim", "cloister cornice", GARTH, [(0, -.2), (.12, -.1), (.22, .05), (0, .1)], PM - .1, out=-1)
# stairs
fp = M.pt; stair("stair stone", "main stair", fp(6.55, -18.35), fp(6.55, -21.5), 1.85, G, B / 2, soffit=.3); stair("stair stone", "main stair", fp(9.8, -21.5), fp(9.8, -18.35), 1.95, B / 2, B, soffit=.3)
slab("main stair landing", mrect(5.6, 10.8, -24.4, -21.5), B / 2 - .3, B / 2, "stair stone"); Y.parts[-1][1].update(kind="prism", walked=True); slab("main stair landing", mrect(8.75, 10.8, -18.37, -16.3), B - .34, B, "stair stone"); Y.parts[-1][1].update(kind="prism", walked=True)
stair("stair stone", "cloister stair", fp(14.6, -23.1), fp(19.92, -23.1), 1.55, B, A)
def balustrade(p, q, y0, y1, n, role="stone trim"):
    """turned balusters between a rail and the steps"""
    m = M3(); 
    for i in range(n + 1): t = i / n; m.lathe([(.05, y0 + (y1 - y0) * t), (.075, y0 + (y1 - y0) * t + .25), (.035, y0 + (y1 - y0) * t + .5), (.05, y0 + (y1 - y0) * t + .82)], 5, x=p[0] + (q[0] - p[0]) * t, z=p[1] + (q[1] - p[1]) * t)
    m.bar([(p[0], y0 + .82, p[1]), (q[0], y1 + .82, q[1])], [(-.08, 0), (.08, 0), (.06, .1), (-.06, .1)]); Y.put(role, "balustrades", m)
balustrade(fp(7.5, -18.4), fp(7.5, -21.5), .2, B / 2, 9); balustrade(fp(8.8, -21.5), fp(8.8, -18.4), B / 2, B, 9); balustrade(fp(8.8, -18.35), fp(8.8, -16.35), B, B, 6); balustrade(fp(8.8, -18.35), fp(10.8, -18.35), B, B, 1) if False else None; balustrade(fp(7.55, -21.5), fp(8.75, -21.5), B / 2, B / 2, 4)
balustrade(fp(14.6, -22.36), fp(19.9, -22.36), B + .1, A, 14) if False else None
# the terrace before its front, on arches
FT = mp([(6, -.2), (13.6, -.2), (13.6, 3.0), (20.6, 3.0), (20.6, -.2), (25.2, -.2)])[::-1]; FTP = FT + mp([(6, -2.7), (25.2, -2.7)])
W.ring(FT, G - .6, B - .34, RED, closed=False, bands=[(.4, "stone foot")]); FI = offset(FT, -.4, False); W.ring(FI, G, B - .34, "plaster cream", closed=False, out=False); slab("front terrace", FTP, B - .34, B - .02, "stone trim"); flat("terrace tile", "front terrace floor", FTP, B)
for (a, b), d, w, k in (((9.8, -.4), (0, 1), 5.4, 3), ((22.9, -.4), (0, 1), 3.4, 2), ((17.1, 2.8), (0, 1), 5.2, 3), ((13.8, 1.4), (-1, 0), 1.7, 1), ((20.4, 1.4), (1, 0), 1.7, 1)): q = M.pt(a, b); e = M.pt(a + d[0], b + d[1]); arcade(q, (e[0] - q[0], e[1] - q[1]), w, k, G, 1.7, "semi", (.7, .7), floor=G)
parapet(FT, B, h=.12, t=.3, closed=False, crest_=("pierced", .95, 1.0), name="front terrace kerb")
# its battlements
cable(MX[:9], A - .15, False); parapet(MX[:8], PM, RED, h=.55, t=.4, closed=False, crest_=("horn", .85, 1.05), corbel=.8); parapet(MX[8:], PM, YEL, h=.4, t=.4, closed=False, crest_=("horn", .85, 1.05), corbel=.8)
for P, y in ((AT, 14.6), (ST, 14.0)):
    parapet(P, y, h=.8, t=.45, crest_=("step", .8, 1.1), corbel=.75, name="corner tower parapets"); slab("corner tower roof", P, y - .2, y - .01, "roof flat")
    q = P[3] if P is AT else P[2]; Y.put("stone trim", "corner turrets", lathe([(.05, y - 3.0), (.35, y - 2.3), (.78, y - 1.4), (.85, y - 1.2)], 12, x=q[0], z=q[1])); Y.put(RED, "corner turret shafts", lathe([(.72, y - 1.25), (.72, y + 2.6)], 12, x=q[0], z=q[1])); Y.put("stone trim", "corner turrets", lathe([(.86, y + 2.55), (.86, y + 2.75), (.5, y + 3.9), (.06, y + 5.1), (.03, y + 5.6)], 12, x=q[0], z=q[1]))
for (a, b) in ((0, 0), (6, 0), (30.8, 0), (25.2, 0), (0, -5.5)):      # (corner stones)
    x, z = M.pt(a, b); y1 = 14.0
    for k in range(int(y1 / .9)):
        L = .8 if k % 2 else .5; Y.share("stone quoin", "corner stones", (L,), lambda L=L: M3().block(-L / 2, L / 2, -(1.3 - L) / 2, (1.3 - L) / 2, 0, .88), SITE.place(*(lambda q: (q[0], .9 * k, q[1]))(M.pt(a + (L / 2 - .04) * (1 if a in (0, 25.2) else -1), b - ((1.3 - L) / 2 - .04) * (1 if b == 0 else -1))), M.yaw))
# tile roofs over the ranges, round the garth
def hiproof(name, R, y, h):
    """a low roof between two rectangles of the monastery (outer, inner)"""
    O, I = mrect(*R[0]), mrect(*R[1]); mid = mrect(*[(R[0][i] + R[1][i]) / 2 for i in range(4)]); b = Buf()
    for P, q, yy in ((O, mid, (y, y + h)), (mid, I, (y + h, y + .15))):
        for i in range(4): j = (i + 1) % 4; b.poly([(P[i][0], yy[0], P[i][1]), (P[j][0], yy[0], P[j][1]), (q[j][0], yy[1], q[j][1]), (q[i][0], yy[1], q[i][1])], (0, 1, 0))
    Y.put("tile roof", name, b, kind="roof")
hiproof("roofs round the cloister", ((5.5, 30.2, -25.0, -3.2), (13.7, 22.1, -19.6, -11.0)), PM, 1.25)

# ==== THE CHAPEL AND THE CLOCK TOWER =================================================================================
CX, FC = crect(0, 16.6, 0, 7.5), 6.0; EV, RG = 13.4, 17.2
W.ring(CX, G - .8, EV, RED, skip=(1,), bands=[(.8, "stone foot")]); room("chapel", crect(.8, 15.0, .8, 6.7), FC, 7.2, "chapel wall", "chapel floor", dado=("chapel tile", 4.5), ceil=None, cornice=False)
slab("chapel floor bed", crect(.2, 16.4, .2, 7.3), 5.5, FC - .02)
for i in range(3): Y.put("stair stone", "chancel steps", {"type": "box", "width": r4(8.4 - .32 * i), "length": 5.9, "height": r4(.5 / 3 * (i + 1))}, [C.place(6.6 + .32 * i + (8.4 - .32 * i) / 2, FC, 3.75)], walked=True)
for i in range(3): Y.put("stair stone", "sacristy steps", {"type": "box", "width": 1.5, "length": r4(.96 - .32 * i), "height": r4(.5 / 3 * (i + 1))}, [C.place(8.2, FC + .5, 6.7 - (.96 - .32 * i) / 2)], walked=True)
g = M3(); g.tris([(*(lambda q: (q[0], y, q[1]))(C.pt(c, d)),) for c in (-.02, .7) for d, y in ((-.1, EV), (7.6, EV), (3.75, RG + .25))], [(0, 1, 2), (3, 5, 4), (0, 3, 4), (0, 4, 1), (1, 4, 5), (1, 5, 2), (2, 5, 3), (2, 3, 0)]); Y.put(RED, "chapel gable", g)
b = Buf()
for d0, d1 in ((-.25, 3.75), (7.75, 3.75)): b.poly([(*(lambda q: (q[0], y, q[1]))(C.pt(c, d)),) for c, d, y in ((.4, d0, EV - .1), (17, d0, EV - .1), (17, d1, RG), (.4, d1, RG))], (0, 1, 0))
Y.put("tile roof", "chapel roof", b, kind="roof")
for s in (-1, 1):
    for k in range(6): t = (k + .5) / 6; q = C.pt(.33, 3.75 + s * 3.8 * (1 - t)); Y.share("stone trim", "gable merlons", 1, lambda: merlon(1.0, .8, .4), SITE.place(q[0], EV + .1 + (RG - EV) * t, q[1], C.yaw - PI / 2))
crest(Y, "stone trim", "merlons horn", [CX[3], CX[2]], EV - .05, 1.1, lambda w: merlon(w, .85, .34, "horn"), False); crest(Y, "stone trim", "merlons horn", [CX[0], CX[1]][::-1], EV - .05, 1.1, lambda w: merlon(w, .85, .34, "horn"), False)
stained = lambda c, d, dd, sill=FC + 2.6, h=2.2, w=1.0: window(C, c, d, dd, w, sill, h, "point", "lattice", HOOD, reach=(1.4, 1.4), stained=True)
stained(.4, 3.75, (-1, 0), FC + 2.6, 2.9, 1.5)
for c in (3.4, 8.2, 12.8): stained(c, .4, (0, -1), FC + 2.4, 2.7, 1.2)
CB = [CX[2], CX[3], CX[0], CX[1]][1:]; [cable(CX, y) for y in (FC - .4, 9.9)]
for c, d, t in ((5.8, .1, PI), (10.5, .1, PI), (.1, .55, -PI / 2), (.1, 6.95, -PI / 2), (.55, .1, PI)): q = C.pt(c, d); Y.share("stone trim", "chapel buttresses", 1, lambda: M3().rings([[(x, y, z) for x, z in ((-.34, -.1), (.34, -.1), (.34, k), (-.34, k))] for y, k in ((G - .1, .75), (5.4, .75), (5.8, .55), (10.6, .55), (11.6, .08))]), SITE.place(q[0], 0, q[1], C.yaw + t))
blind(*C.pt(0, 3.75), (-math.cos(C.yaw), math.sin(C.yaw)), 1.5, 14.2, .0, "round", surround("beads", w=.3, d=.14)); blind(*C.pt(0, 3.75), (-math.cos(C.yaw), math.sin(C.yaw)), 1.2, 1.8, 1.5)
door(C, 1.95, 7.1, (0, 1), 1.3, FC, 2.0, prof="semi", leaf="outer", dress=[casing(both=False), surround("beads", "carved stone", .3, .14)]); door(C, 8.2, 7.55, (0, 1), 1.1, A, 2.2)
# the porch and its striped spire
PO = rect(C, .15, 3.75, 7.5, 11.1)
for i in range(3): e = .3 * (2 - i); slab("porch steps", rect(C, .15 - e, 3.75 + e, 7.5, 11.1 + e), 5.45, 5.5 + .5 / 3 * (i + 1), "stair stone"); Y.parts[-1][1].update(kind="prism", walked=True)
for c, d in ((.5, 10.75), (3.4, 10.75), (.5, 7.9), (3.4, 7.9)): q = C.pt(c, d); col("carved stone", "porch columns", [(q[0], FC, q[1], C.yaw)], 2.3, .2, 10)
W.ring(PO, FC + 2.3, 9.9, "carved stone"); W.ring(offset(PO, -.55), FC + 2.3, 9.7, "plaster cream", out=False); 
for (c, d), v in (((1.95, 10.8), (0, 1)), ((.45, 9.3), (-1, 0)), ((3.45, 9.3), (1, 0))): q = C.pt(c, d); e = C.pt(c + v[0], d + v[1]); W.op(q, (e[0] - q[0], e[1] - q[1]), 2.3, FC + 1.5, FC + 2.35, "semi", (.6, .6), role="carved stone")
slab("porch ceiling", PO, 9.7, 9.9, "carved stone"); moulding(Y, "stone trim", "porch cornice", PO, COP, 9.75); q = C.pt(1.95, 9.3)
Y.put("striped spire", "porch spire", lathe([(2.3, 10.0), (1.7, 11.2), (1.1, 13.4), (.5, 15.9), (.16, 17.4)], 8, x=q[0], z=q[1], turn=-C.yaw + PI / 8)); Y.put("stone trim", "porch spire finial", lathe([(.17, 17.3), (.3, 17.5), (.12, 17.7), (.25, 17.95), (.03, 18.6)], 8, x=q[0], z=q[1]))
# the wing between chapel and cloister
SW = [C.pt(5.4, 18.2), C.pt(5.4, 7.5)]; W.ring(SW, 5.4, PM + .3, RED, closed=False); SXP = [C.pt(5.4, 7.3), C.pt(17.5, 7.3), C.pt(17.5, 14.0), M.pt(14, -25.6), M.pt(4.9, -25.4), (19.75, -11.95)]
slab("chapel wing floor", SXP, 6.62, A - .02); slab("chapel wing roof", SXP, PM, PM + .3, "roof flat"); parapet(SW, PM + .3, RED, h=.4, t=.4, closed=False, crest_=("horn", .85, 1.05), corbel=.8)
for d in (9.6, 13.0, 16.0): window(C, 5.85, d, (-1, 0), 1.05, A + .9, 1.6, "point" if d < 10 else "semi", reach=(1, 1)) if d < 16 else blind(*C.pt(5.4, d), (C.pt(0, 0)[0] - C.pt(1, 0)[0], C.pt(0, 0)[1] - C.pt(1, 0)[1]), 1.05, A + .9, 1.6)
for d in (11.3, 14.6): q = C.pt(5.0, d); Y.share("stone trim", "wing buttresses", 1, lambda: M3().rings([[(x, y, z) for x, z in ((-k, -.32), (.45, -.32), (.45, .32), (-k, .32))] for y, k in ((0, .5), (3.2, .5), (4.4, -.1), (4.9, -.35))]), SITE.place(q[0], 5.5, q[1], C.yaw))
# the clock tower
KT = lambda e=0: crect(16.5 - e, 23.2 + e, .9 - e, 8.5 + e); K1, K2 = 22.6, 29.6
W.ring(KT(), G - .8, K1, RED); W.ring(KT(-.45), K1, K2, RED); slab("clock tower ledge", KT(), K1 - .2, K1 + .02, "roof flat"); slab("clock tower roof", KT(-.45), K2 - .2, K2, "roof flat")
for y in (PM + 2.6, PM + 5.4): cable(KT(), y)
def shieldrail(w):
    m = M3(); m.block(-w / 2, w / 2, -.1, .1, 0, .3); O = [(-.3, .95), (-.3, .45), (0, .12), (.3, .45), (.3, .95), (0, 1.05)]; m.rings([[(u * w, v, z) for u, v in O] for z in (-.12, .14)]); m.rings([[(u * w * .5, .35 + v * .55, z) for u, v in ((-.1, 0), (.1, 0), (.1, 1), (-.1, 1))] for z in (.13, .19)]); return m
crest(Y, "stone trim", "corbel tables", KT(), K1, .7, corbels); crest(Y, "stone trim", "shield parapet", KT(.12), K1, .95, shieldrail); parapet(KT(-.45), K2, h=.8, t=.45, crest_=("step", .85, 1.1), corbel=.75, name="clock tower parapet")
for i, (x, z) in enumerate(KT(-.45)):
    Y.put("stone trim", "clock turret corbels", lathe([(.05, K2 - 2.4), (.4, K2 - 1.7), (.8, K2 - .7), (.86, K2 - .5)], 12, x=x, z=z)); Y.put(RED, "clock turrets", lathe([(.76, K2 - .55), (.76, K2 + 2.5)], 12, x=x, z=z)); Y.put("stone trim", "clock turret cones", lathe([(.92, K2 + 2.45), (.92, K2 + 2.65), (.5, K2 + 3.9), (.05, K2 + 5.2), (.03, K2 + 5.7)], 12, x=x, z=z))
for i, (x, z) in enumerate(KT()):
    u = [(1, 1), (-1, 1), (-1, -1), (1, -1)][i]
    for k in range(25): L = .95 if k % 2 else .6; q = C.pt(*(lambda c, d: (c + u[0] * (L / 2 - .05), d + u[1] * ((1.55 - L) / 2 - .05)))(*C.inv(x, z))); Y.share("stone quoin", "tower corner stones", (L,), lambda L=L: M3().block(-L / 2, L / 2, -(1.55 - L) / 2, (1.55 - L) / 2, 0, .88), SITE.place(q[0], .9 * k, q[1], C.yaw))
def dial():
    """the clock's square face: frame, twelve bars for the hours, hands at ten past ten"""
    m = M3(); m.rings([[(sx * r, sy * r, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in ((1.45, -.02), (1.45, .14), (1.3, .14), (1.3, .06))]); return m
def hands():
    m = M3()
    for i in range(12): a = PI * i / 6; s, c = math.sin(a), math.cos(a); m.rings([[(s * r + c * t, c * r - s * t, z) for r, t in ((.82, -.05), (1.12, -.06), (1.12, .06), (.82, .05))] for z in (.06, .1)])
    for i in range(24): a, e = 2 * PI * i / 24, 2 * PI * (i + 1) / 24; m.rings([[(r * math.sin(q), r * math.cos(q), z) for q, r in ((a, 1.17), (e, 1.17), (e, 1.21), (a, 1.21))] for z in (.06, .09)])
    for a, L, w in ((-PI / 3 + .09, .62, .07), (PI / 3, .92, .05)): s, c = math.sin(a), math.cos(a); m.rings([[(s * r + c * t, c * r - s * t, z) for r, t in ((-.18, -w), (L, -w * .3), (L, w * .3), (-.18, w))] for z in (.1, .13)])
    return m
for (p, q), nx in (((0, 1), 0), ((1, 2), 1), ((2, 3), 2), ((3, 0), 3)):
    P = KT(-.45); mx, mz = (P[p][0] + P[q][0]) / 2, (P[p][1] + P[q][1]) / 2; cx, cz = C.pt(19.85, 4.7); yaw = math.atan2(mx - cx, mz - cz); u = (math.sin(yaw), math.cos(yaw)); at = SITE.place(mx, K1 + 3.6, mz, yaw)
    Y.share("dial", "clock faces", 1, dial, at); Y.share("iron", "clock hours and hands", 1, hands, at); P = KT(); mx, mz = (P[p][0] + P[q][0]) / 2, (P[p][1] + P[q][1]) / 2
    for s in (-.62, .62): blind(mx + u[1] * s, mz - u[0] * s, u, .85, PM + 6.4, 1.6, "point", surround("hood", w=.14))
    w = M3(); w.block(-1.35, 1.35, 0, .55, 0, .16); [w.block(-1.35 + .3 * i, -1.35 + .3 * i + .18, .43, .55, .16, .8) for i in range(10)]; w.block(-1.35, 1.35, .4, .58, .8, .92); [w.rings([[(x_ + a, y, z) for a, z in ((-.14, 0), (.14, 0), (.14, d), (-.14, d))] for y, d in ((-.7, .02), (0, .5))]) for x_ in (-.9, 0, .9)]; Y.share("stone trim", "tower window balconies", 1, lambda w=w: w, SITE.place(mx, PM + 5.6, mz, yaw))
Y.put("iron", "flag staff", lathe([(.05, K2), (.05, K2 + 8), (.09, K2 + 8.05), (.02, K2 + 8.2)], 6, x=C.pt(19.85, 4.7)[0], z=C.pt(19.85, 4.7)[1]))

# ==== THE QUEEN'S TERRACE OVER ITS ARCADES ===========================================================================
B1, B2 = ((16.6, 6.2), 2.2), ((25.5, 15.4), 2.45); arc = lambda c, a0, a1, n: [polar(c[0], c[1], a0 + (a1 - a0) * i / n) for i in range(n + 1)]
QX = [(16.5, -6.4), (20.7, 1.8), (15.15, 4.5), *arc(B1, 215, 58, 9), (17.95, 7.55), (24.3, 13.75), *arc(B2, 222, 22, 11), M.pt(0, -5.5), M.pt(4.9, -5.5), M.pt(4.9, -25.4), (21.3, -6.6)]; nq = len(QX)
W.ring(QX, G - .5, A, YEL, bands=FOOT, skip=[i for i in range(nq) if i >= nq - 5]); slab("Queen's Terrace bed", QX, 6.62, A - .02); flat("terrace tile", "Queen's Terrace floor", QX, A)
QP = QX[1:nq - 4]; parapet(QP, A, h=.12, t=.3, closed=False, crest_=("pierced", .95, .95), corbel=.75, name="Queen's Terrace kerb"); parapet([QX[0], QX[1]], A, h=.12, t=.3, closed=False, crest_=("pierced", .95, .95), corbel=.75, name="Queen's Terrace kerb")
room("vestibule", mrect(1.4, 4.9, -25.0, -16.6), G, 6.3, "plaster cream", "marble floor", dado=("azulejo dado", 2.2)); room("lower gallery room", mrect(1.4, 4.9, -16.0, -9.0), G, 3.1, "plaster cream", "flags", dado=az); room("silver room", mrect(1.4, 4.9, -16.0, -9.0), B, 3.1, "paper damask red", "boards", dado=sh)
GA = [(18.1, 7.1), (24.6, 13.4), (26.3, 11.7), (19.8, 5.4)]; slab("arcade floor", [(17.9, 7.3), (24.5, 13.6), (26.6, 11.6), (29.0, 7.7), (25.4, 1.0), (22.0, 2.7), (19.9, 5.1)], 3.16, B - .02)
for nm, y in (("lower arcade", G), ("upper arcade", B)): room(nm, GA, y, 3.1, "plaster cream", "terracotta", cornice=False)
d8 = (.696, -.718); mid = lambda s, off=0: ((17.95 + 24.45) / 2 + .718 * s + .696 * off, (7.35 + 13.6) / 2 + .696 * s - .718 * off)
for y in (.85, B + .8):
    for s in (-2.2, 2.2): arcade(mid(s, .2), (-.696, .718), 3.7, 4, y, y + 1.05, "semi", (.8, .8), dress=[])
    if y > 1: P = [mid(-4.4), mid(4.4)][::-1]; crest(Y, "stone trim", "corbel tables", P, B - .25, .62, lambda w: corbels(w, .5, .16), False)
Y.put("stone quoin", "arcade pier", M3().rings([[(*(lambda q: (q[0], y, q[1]))(mid(u, o)),) for u, o in ((-.32, .1), (.32, .1), (.32, -.45), (-.32, -.45))] for y in (0, 6.4)]))
for y, h in ((G, 2.3), (B, 2.3)): door(M, .7, -10.6, (-1, 0), 1.2, y, h, reach=(2.2, 2.6), leaf=None); door(M, 5.25, -14.2, (-1, 0), 1.2, y, h) if y else None
door(M, 3.1, -16.3, (0, 1), 1.3, G, 2.3); door(M, 5.25, -17.35, (1, 0), 1.2, G, 2.3)
door(M, 1.05, -20.5, (-1, 0), 1.6, G, 2.3, prof="semi", leaf="outer", dress=[casing(both=False), ARCHI])
for b_ in (-23.2,): window(M, 1.05, b_, (-1, 0), 1.0, 4.3, 1.1, reach=(1, 1))
qq = polar(B1[0], 2.2, 205); blind(*polar(B1[0], 2.17, 200), (math.cos(math.radians(200)), math.sin(math.radians(200))), .8, 4.2, .9, "semi"); blind(*polar(B2[0], 2.42, 131), (math.cos(math.radians(131)), math.sin(math.radians(131))), 1.0, 1.6, 1.5, "semi")
RBU = [mid(0)]
# the upper arcade of the second bastion: a ring of columns before a white wall
for c, a0, a1, n in ((B2, 222, 32, 9),):
    for y0, y1 in ((4.15, 4.32),): Y.put("stone trim", "bastion gallery sill", M3().rings([[(c[0][0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / 14)), y, c[0][1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / 14))) for r, y in ((2.42, 4.1), (2.72, 4.2), (2.72, 4.4), (2.42, 4.4))] for i in range(15)]))
    for i in range(n + 1): a = a0 + (a1 - a0) * i / n; p = polar(c[0], 2.6, a); col("stone trim", "arcade columns", [(p[0], 4.4, p[1], -math.radians(a))], 1.35, .08)
    crest(Y, "stone trim", "bastion arches", [polar(c[0], 2.52, a0 + (a1 - a0) * i / n) for i in range(n + 1)][::-1], 6.25, 9, lambda w: corbels(w, .5, .14, False), False)
# the cistern court's screen
SC_ = [(9.4, -2.75), (11.4, -3.75), (15.0, 3.3), (15.0, 4.6)]
def screen(P, t, y0, y1, role, inner=None, crest_=("step", .7, 1.0), foot=None, corbel=False, name="screen walls"):
    """a free wall seen from both sides (P's right side is its front), a coping and merlons over it"""
    F, K = offset(P, t / 2, False), offset(P, -t / 2, False); W.ring(F, y0, y1, role, closed=False, bands=[(foot, "stone foot")] if foot else []); W.ring(K, G if inner is None else inner, y1, role, closed=False, out=False, bands=[(foot, "stone foot")] if foot else [])
    b = Buf()
    for i in range(len(P) - 1): b.poly([(F[i][0], y1, F[i][1]), (F[i + 1][0], y1, F[i + 1][1]), (K[i + 1][0], y1, K[i + 1][1]), (K[i][0], y1, K[i][1])], (0, 1, 0))
    for i in (0, -1): b.poly([(F[i][0], y0, F[i][1]), (K[i][0], y0, K[i][1]), (K[i][0], y1, K[i][1]), (F[i][0], y1, F[i][1])], (F[i][0] - F[1 if i == 0 else -2][0], 0, F[i][1] - F[1 if i == 0 else -2][1]))
    Y.put(role, name, b, kind="wall"); m = M3()
    for i in range(len(P) - 1): m.bar([(P[i][0], y1, P[i][1]), (P[i + 1][0], y1, P[i + 1][1])], [(-t * .72, -.02), (t * .72, -.02), (t * .72, .1), (t * .4, .2), (-t * .4, .2), (-t * .72, .1)])
    Y.put("stone trim", "wall copings", m)
    if crest_: crest(Y, "stone trim", f"merlons {crest_[0]}", P, y1 + .17, crest_[2], lambda w: merlon(w, crest_[1], t * .85, crest_[0]), False)
    if corbel: crest(Y, "stone trim", "corbel tables", F, y1 - .1, .72, corbels, False)
screen([SC_[2], SC_[1]], .5, G, 3.4, YEL, crest_=("horn", .95, 1.0)); dd = (3.6 / 7.916, 7.05 / 7.916); pp = lambda s: (11.4 + dd[0] * s, -3.75 + dd[1] * s)
arcade(pp(2.05), (-dd[1], dd[0]), 2.9, 3, .8, 1.75, "shoe", (.5, .5)); arcade(pp(6.35), (-dd[1], dd[0]), 2.6, 3, .8, 1.75, "shoe", (.5, .5)); W.op(pp(4.3), (-dd[1], dd[0]), 1.1, G, 1.7, "shoe", (.5, .5), floor=G, role="stone trim", dress=[surround("hood")])

# ==== THE ARCHES YARD ================================================================================================
YP = [*[NPX[i] for i in range(0, 13)], (11.3, -14.3), (10.9, -18.2), (13.35, -25.15), (4.2, -28.85), (-6.9, -26.4), (-26.9, -22.0)]; flat("yard stone", "Arches Yard", YP, G)
AR0, AR1, AR2 = (-6.9, -26.4), (4.2, -28.95), (13.35, -25.25); screen([AR0, AR1, AR2], .55, -6, 3.5, YEL, inner=G, crest_=("step", .95, 1.25), foot=.45)
for p, q, L in ((AR0, AR1, ((.24, 4.4), (.72, 4.4))), (AR1, AR2, ((.27, 3.5), (.7, 3.5)))):
    d = math.dist(p, q); u = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
    for t, w in L: arcade((p[0] + u[0] * d * t, p[1] + u[1] * d * t), (u[1], -u[0]), w, 3, .85, 1.95, "shoe", (.6, .6))
for p in ((-1.35, -27.68), (4.2, -28.95), (8.55, -27.2)): Y.put(YEL, "yard piers", M3().box(p[0], p[1], .95, .95, -6, 4.0)); Y.put("stone trim", "yard pier caps", M3().box(p[0], p[1], 1.15, 1.15, 4.0, 4.25).box(p[0], p[1], 1.05, 1.05, 4.25, 4.8, .1))
for p, q in (((-24, -13.2), (8, -13.2)), ((-24, -18.2), (10.4, -18.2)), ((-11, -11.8), (-11, -24.5)), ((-2, -11.8), (-2, -26.6)), ((5, -11.8), (5, -27.6))):      # (bands of pale stone across the setts, seats and tubs along the arcade)
    d = math.dist(p, q); n = ((q[1] - p[1]) / d * .25, -(q[0] - p[0]) / d * .25); flat("stone walk", "bands of the yard", [(p[0] + n[0], p[1] + n[1]), (q[0] + n[0], q[1] + n[1]), (q[0] - n[0], q[1] - n[1]), (p[0] - n[0], p[1] - n[1])], .008 if p[0] != q[0] else .012)
# the covered walk along its west side, a wall walk over it
F0, F1, K0, K1_ = (-26.4, -20.3), (-14.2, -23.05), (-26.9, -22.3), (-6.9, -26.75); u = (.9755, -.2199); nn = (u[1], -u[0])
WH = 3.55; W.ring([F1, F0], G, WH, YEL, closed=False, bands=FOOT); FB = offset([F1, F0], -.45, False); W.ring(FB, G, 3.15, "plaster cream", closed=False, out=False)
W.ring([(-7.0, -26.4), (-27.0, -21.9)], G, WH, YEL, closed=False, bands=[(1.5, "azulejo dado")]); W.ring([(-7.0, -26.85), (-27.0, -22.4)][::-1], -6, WH, YEL, closed=False)
slab("covered walk roof", [F0, (-13.7, -23.17), (-13.9, -24.85), (-27.0, -21.95)], 3.15, WH, YEL); Y.parts[-1][1].update(kind="prism"); flat("flags", "wall walk of the yard", [(-26.9, -20.35), (-13.75, -23.2), (-13.9, -24.9), (-26.9, -21.95)], WH + .01)
flat("ceiling plain", "covered walk ceiling", [F0, F1, (-13.9, -24.85), (-27.0, -21.95)], 3.14, up=False)
for t in (.22, .5, .78): arcade((F0[0] + (F1[0] - F0[0]) * t, F0[1] + (F1[1] - F0[1]) * t), (-nn[0], -nn[1]), 3.0, 3, G, 1.95, "semi", (.8, .8), floor=G)
stair("stair stone", "stair to the wall walk", (-7.3, -25.35), (-13.75, -23.95), 1.45, G, WH + .01); Y.parts[-1][1]["railing"] = False
rampwall(YEL, "stair parapet", (-7.3, -24.55), (-13.75, -23.12), .1, WH, .22, .8, 0); parapet([F1, F0], WH, YEL, h=.75, t=.3, closed=False, crest_=None, corbel=.7); parapet([(-27.0, -22.4), (-7.0, -26.85)], WH, YEL, h=.35, t=.4, closed=False, crest_=("step", .85, 1.15), corbel=False)
rampwall(YEL, "yard end wall", (-26.95, -22.3), (-27.95, -18.7), G, G, .4, 1.1, -9.5)      # (the yard's west end, over the rock)
W.ring([(-26.9, -20.35), (-26.9, -22.0)], WH, WH + 1.1, YEL, closed=False, out=False)
# the grand stair and the chapel's terrace
U = (.924, .382); V = (U[1], -U[0]); gs = lambda s, o=0: (6.9 + U[0] * s + V[0] * o, -18.4 + U[1] * s + V[1] * o)
stair("stair stone", "grand stair", gs(0), gs(4.3), 3.0, G, 2.31, landing=1.3); stair("stair stone", "grand stair", gs(5.6), gs(11.3), 3.0, 2.31, 5.5, ground=G) if False else stair("stair stone", "grand stair", gs(5.6), gs(11.3), 3.0, 2.31, 5.5)
CT = [(10.95, -18.35), (13.9, -26.2), (19.7, -23.8)]; CTP = [*CT, C.pt(5.35, 7.55), (19.7, -12.1), gs(11.3, -1.5), gs(11.3, 1.5), gs(4.5, 1.62)]
W.ring(CT, -4, 5.5, YEL, closed=False, bands=FOOT); W.ring([gs(11.3, 1.52), gs(4.2, 1.52)], G, 5.5, YEL, closed=False); slab("chapel terrace bed", CTP, 5.1, 5.48); flat("flags", "chapel terrace", CTP, 5.5)
parapet([gs(11.2, 1.62), gs(4.4, 1.62), CT[1], CT[2]], 5.5, YEL, h=.85, t=.35, closed=False, crest_=None); moulding(Y, "stone trim", "terrace coping", offset([gs(11.2, 1.62), gs(4.4, 1.62), CT[1], CT[2]], -.0, False), [(-.28, 0), (.22, 0), (.22, .08), (-.28, .08)], 6.34, False)
for o in (-1.62,): rampwall(YEL, "grand stair parapet", gs(-.1, o), gs(4.3, o), .05, 2.31, .3, .85); rampwall(YEL, "grand stair parapet", gs(4.3, o), gs(5.6, o), 2.31, 2.31, .3, .85)
rampwall(YEL, "grand stair parapet", gs(-.1, 1.62), gs(4.3, 1.62), .05, 2.31, .3, .85); W.ring([gs(5.6, -1.52), gs(11.3, -1.52)], G, 6.3, YEL, closed=False, out=False) if False else None
# the passage under it to the wall walk
TU = [(13.0, -22.9), (16.4, -24.4), (17.95, -23.75), (17.5, -21.9), (13.65, -21.2)]; room("chapel terrace passage", TU, 1.0, 2.6, "plaster ground", "flags", cornice=False); slab("passage bed", TU, .5, .98)
W.op((12.7, -21.82), (-.937, .35), 1.3, 1.0, 2.7, "semi", (1.4, 1.4), floor=1.0, dress=[surround("hood")]); W.op((17.29, -24.35), (.386, -.923), 1.2, 1.0, 2.7, "semi", (1.4, 1.4), floor=1.0, dress=[surround("hood")])
e = (-.937, .35); stair("stair stone", "passage steps", (12.45 + e[0] * 1.75, -22.05 + e[1] * 1.75), (12.45, -22.05), 1.7, G, 1.0); e = (.386, -.923); stair("stair stone", "passage steps", (17.3 + e[0] * 1.72, -24.85 + e[1] * 1.72), (17.3, -24.85), 1.4, G, 1.0)

# ==== THE KITCHEN ====================================================================================================
KF, KH = -1.2, 3.4; KX = [(-55.2, -4.6), (-38.6, -4.6), (-38.6, 8.0), (-47.4, 8.0), (-47.4, 15.3), (-55.2, 15.3)]; NT = ((-53.9, -4.0), 3.0)
W.ring(KX, -9.5, KH, YEL, bands=[(-7.5, "stone foot")]); slab("kitchen roof", KX, KH - .2, KH, "roof flat"); slab("kitchen bed", KX, KF - .5, KF - .02)
room("kitchen", rect(N, -54.3, -39.5, -3.7, 7.1), KF, 4.3, "kitchen wall", "kitchen floor", dado=("kitchen tile", 1.9), ceil=None, cornice=False); room("cooks' room", rect(N, -54.3, -48.3, 7.9, 14.4), KF, 3.6, "plaster cream", "flags", dado=az)
door(N, -51.3, 7.5, (0, 1), 1.3, KF, 2.3); door(N, -43.0, 7.55, (0, 1), 1.4, KF, 2.3, leaf="outer", dress=[casing(both=False), HOOD])
for x in (-45.8, -40.9): window(N, x, 7.55, (0, 1), 1.1, KF + 1.1, 1.3)
for x in (-49.5, -46.4): window(N, x, -4.15, (0, -1), 1.1, KF + 1.2, 1.3)
for z in (.2, 4.0): window(N, -54.75, z, (-1, 0), 1.1, KF + 1.2, 1.3)
window(N, -54.75, 11.2, (-1, 0), 1.0, KF + 1.0, 1.2); window(N, -51.3, 14.85, (0, 1), 1.1, KF + 1.0, 1.2); window(N, -47.85, 11.2, (1, 0), 1.0, KF + 1.0, 1.2)
for z in (.2, 4.0, 11.2): blind(-55.2, z, (-1, 0), .9, -5.2, 1.1); blind(-55.2, z, (-1, 0), .8, -8.2, .9, "seg", PLAIN)
for x in (-53.0, -49.8): blind(x, 15.3, (0, 1), .9, -5.0, 1.1)
cable(KX, KF - .5); parapet(KX, KH, YEL, h=.45, t=.4, crest_=("horn", .85, 1.05), corbel=.8)
tw = gon(*NT, 12, 0); tq, th = split(tw, KX); W.ring(tq, -9.5, KH, YEL, skip=th); W.ring(tw, KH, 6.6, YEL); slab("north turret roof", tw, 6.4, 6.6, "roof flat"); parapet(tw, 6.6, h=.4, t=.35, crest_=("horn", .9, 1.0), corbel=.75)
for y, r0, r1, n in ((6.6, 1.35, 1.3, 12),):      # (the minaret with its lantern and its onion)
    q = NT[0]; Y.put(YEL, "minaret", lathe([(1.35, 6.55), (1.3, 10.4)], 12, x=q[0], z=q[1])); Y.put("stone trim", "minaret gallery", lathe([(1.3, 10.3), (1.75, 10.9), (1.8, 11.15), (1.55, 11.15)], 12, x=q[0], z=q[1])); crest(Y, "stone trim", "minaret crest", circle(*q, 1.65, 12), 11.1, .85, lambda w: merlon(w, .6, .2, "horn"))
    Y.put(YEL, "minaret lantern", lathe([(.55, 11.1), (.55, 13.2)], 8, x=q[0], z=q[1])); [col("stone trim", "minaret columns", [(*(lambda p: (p[0], 11.15, p[1]))(polar(q, 1.0, 45 * k)), -PI / 4 * k)], 1.9, .09) for k in range(8)]
    Y.put("stone trim", "minaret crown", lathe([(1.2, 13.05), (1.32, 13.25), (1.32, 13.45), (.6, 13.6), (.42, 13.8), (.5, 14.1), (.78, 14.6), (.8, 15.0), (.6, 15.5), (.25, 15.95), (.08, 16.4), (.02, 17.4)], 12, x=q[0], z=q[1]))
for x, z in ((-41.0, 4.4), (-44.0, 4.4), (-47.0, 4.4)): Y.put(YEL, "kitchen chimneys", M3().box(x, z, .9, .9, KH, KH + 2.4)); Y.put("stone trim", "chimney caps", M3().box(x, z, 1.15, 1.15, KH + 2.4, KH + 2.6).box(x, z, .8, .8, KH + 2.6, KH + 3.0, .5))
# the round passage from the tower's stair
RCI, RCO = [polar(TW, 7.68, -76 - i * 9.4) for i in range(15)], [polar(TW, 9.5, -76 - i * 9.4) for i in range(15)]; RCE = [polar(TW, 10.1, -72 - i * 9.75) for i in range(15)]; ra = [p for p in RCI if math.dist(p, TT) > 3.2]; rb = [p for p in RCO if math.dist(p, TT) > 3.2]
RC = ra + rb[::-1]; W.ring(RC, G, 2.9, "plaster ground", out=False, skip=range(len(ra) - 1)); flat("terracotta", "round passage floor", RC, G); flat("ceiling plain", "round passage ceiling", RC, 2.9, up=False)
slab("round passage bed", RC, -.4, -.02); W.ring(RCE[::-1], -9.0, 3.3, YEL, closed=False, bands=[(-6, "stone foot")]) if area(RCE) < 0 else W.ring(RCE, -9.0, 3.3, YEL, closed=False, bands=[(-6, "stone foot")])
slab("round passage roof", [p for p in RCI] + RCE[::-1], 2.95, 3.3, "roof flat"); parapet(RCE[::-1] if area(RCE) < 0 else RCE, 3.3, h=.4, t=.35, closed=False, crest_=("step", .7, 1.1), corbel=.75)
rq = ((ra[0][0] + rb[0][0]) / 2, (ra[0][1] + rb[0][1]) / 2); ray(TT, 2.7, math.degrees(math.atan2(rq[1] - TT[1], rq[0] - TT[0])) % 360 + 4, 1.1, G, 2.2, reach=(.8, 2.2), floor=G, dress=[casing(both=False)])
door(N, -41.15, -4.15, (0, 1), 1.15, G, 2.2, reach=(1.3, 1.2)); stair("stair stone", "steps down to the kitchen", (-41.15, -1.75), (-41.15, -3.72), 1.5, KF, G)
for a in (-118, -146, -174): ray(TW, 9.8, a, .8, 1.0, .9, "semi", (.6, .6), dress=[sash(), surround()])
