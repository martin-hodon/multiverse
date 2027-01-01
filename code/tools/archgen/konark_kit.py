# THE KALINGA TEMPLE'S PARTS (2026-12-25, for the Sun Temple of Konark): the ribbed plan and its mouldings, the five-part wall, the stepped (pidha) and the
# curvilinear (rekha) roofs with their crowns, the little shrines, pilasters, the chariot's wheel, a carved platform along any line.
# One document, `D`, is built by whoever imports it: pieces and figures asked for are kept, a mesh a size, and written once by `emit`.
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4
from meshkit import Solid, Mesh, thin
import dravida as dv, chola_carve, konark_carve as carve

D = Doc()
Q, PI, S2 = math.pi / 2, math.pi, (-1, 1)
R_ = random.Random(1250)
rnd = lambda P: [[r4(c) for c in p] for p in P]
ROLE = {}                                              # what a finish rule may name: role -> parts
YAW = {"s": 0, "e": Q, "n": PI, "w": -Q}
OUT = {"s": (0, 1), "e": (1, 0), "n": (0, -1), "w": (-1, 0)}


def part(name, d, about=None, role="stone"):
    D.add(name, d, about); ROLE.setdefault(role, []).append(name)
    return name


def box(name, w, l, h, at, about=None, role="stone", **kw):
    return part(name, {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": rnd(at), **kw}, about, role)


# ---------------------------------------------------------------- CARVED PIECES: a mesh a size, placed many times
KIT = {}
q5 = lambda v: round(v * 20) / 20 if v < 2 else round(v * 10) / 10


def faced(V, T, z):
    """a mesh without the triangles that lie wholly behind z: what stands in relief needs no back"""
    V, T = np.reshape(V, (-1, 3)), np.reshape(T, (-1, 3)); A = V[T]; T = T[(A[:, :, 2] > z).any(1)]; use, T = np.unique(T, return_inverse=True)
    return V[use], T.reshape(-1, 3)


def shaft(x, z, w, d, y0, y1):
    """the three open sides of a pilaster's shaft, its ends in its mouldings"""
    M = boxes((x, z, w, d, y0, y1)); M.F = [t for t in M.F if len({M.V[i][1] for i in t}) > 1]
    return M


RELIEF = {"wall pilaster": .001, "platform pilaster": .001, "platform shrine": .001, "wagon-roofed shrine": .001, "stepped shrine": .001, "platform panel": .001, "small tower on the rib": -.3}


def piece(kind, make, dims, place, role=None):
    k = (kind, tuple(q5(v) for v in dims), role or kind)
    if k not in KIT:
        m = make(*k[1]).part()
        if kind in RELIEF: V, T = faced(m["verts"], m["faces"], RELIEF[kind]); m = {"type": "mesh", "verts": [r4(c) for v in V for c in v], "faces": T.flatten().tolist()}
        KIT[k] = (m, [])
    KIT[k][1].append([r4(c) for c in place])


FIG = {**{f"player {k}": (lambda k=k: carve.musician(k), 260) for k in range(5)}, **{f"maiden {k}": (lambda k=k: carve.maiden(k, .026), 208) for k in range(6)}, "naga": (lambda: carve.naga(.02), 700), "seated Surya": (lambda: carve.seated_sun(.022), 850),
       "bhairava": (lambda: chola_carve.guardian(.024), 480), "door guard": (lambda: chola_carve.guardian(.024), 420), "sitter": (lambda: carve.sitter(.035), 88), "surya": (lambda: carve.surya("stand", .017), 1200), "surya riding": (lambda: carve.surya("ride"), 1500), "aruna": (carve.aruna, 700),
       "chariot horse": (lambda: carve.horse("gallop", False, .02), 900), "war horse": (carve.war_horse, 2100), "war elephant": (carve.war_elephant, 2100), "gajasimha": (lambda: carve.gajasimha(.018), 3000), "vidala": (lambda: carve.gajasimha(.04, False), 170), "leaping lion": (lambda: carve.gajasimha(.028), 460),
       "roof lion": (carve.lion, 110)}
BASE, FIGS = {}, {}
qh = lambda h: h if h > 2.6 else 1.1 ** round(math.log(h, 1.1))


def fig(kind, h, place, role="figures"):
    if kind not in BASE:
        BASE[kind] = thin(*(np.reshape(v, (-1, 3)) for v in FIG[kind][0]()), FIG[kind][1])
        if kind.startswith(("maiden", "sitter")): V, T = BASE[kind]; BASE[kind] = faced(V, T, float(np.quantile(V[:, 2], .3)))
    FIGS.setdefault((kind, qh(h), role), []).append([r4(c) for c in place])


def emit(about):
    n = {}
    for (kind, dims, role), (m, at) in KIT.items():
        n[kind] = n.get(kind, 0) + 1; part(f"{kind} {n[kind]}", {**m, "at": at}, about.get(kind) if n[kind] == 1 else None, role)
    for (kind, h, role), at in FIGS.items():
        n[kind] = n.get(kind, 0) + 1; V, T = BASE[kind]
        part(f"{kind} {n[kind]}", {"type": "mesh", "verts": [round(float(c) * h, 3) for v in V for c in v], "faces": [int(i) for i in T.flatten()], "at": at}, about.get(kind) if n[kind] == 1 else None, role)


def boxes(*B):
    """a mesh of boxes (x, z, w, d, y0, y1[, taper])"""
    M = Mesh()
    for b in B: M.box(*b)
    return M


def mundi(w, h, d):
    """a KHAKHARA MUNDI: a little shrine in relief -- its plinth, two pilasters and a lintel round an empty niche, a wagon roof in three swelling courses, its ribbed crest. Back on the wall at z 0"""
    return boxes((0, d * .55, w, d * 1.1, 0, .1 * h), *((s * .39 * w, d * .4, .2 * w, d * .8, .1 * h, .56 * h) for s in S2), (0, d * .5, 1.04 * w, d, .56 * h, .66 * h, .9), (0, d * .5, 1.0 * w, d, .68 * h, .86 * h, .72), (0, d * .35, .4 * w, d * .7, .87 * h, h, .5))


def pidha_mundi(w, h, d):
    """a PIDHA MUNDI: the same niche under a stepped roof of slabs with its bell and ribbed disc"""
    M = boxes((0, d * .55, w, d * 1.1, 0, .08 * h), *((s * .39 * w, d * .4, .2 * w, d * .8, .08 * h, .54 * h) for s in S2), *((0, d * .5, w * (1.06 - .2 * i), d * (1 - .1 * i), (.54 + .11 * i) * h, (.625 + .11 * i) * h, .92) for i in range(3)), (0, d * .35, .3 * w, d * .7, .6 * h, .9 * h))
    return M.box(0, d * .4, .42 * w, d * .8, .88 * h, .94 * h).box(0, d * .35, .2 * w, d * .5, .94 * h, h, .4)


def pilaster(h, w, d):
    """a wall PILASTER: three mouldings at its foot, the shaft in two planes, three and a crest at its head"""
    return boxes((0, d * .6, w * 1.35, d * 1.2, 0, .11 * h, .85), (0, d * .6, w * 1.4, d * 1.2, .86 * h, h, .8)).put(*(lambda M: (M.V, M.F))(shaft(0, d * .4, w, d * .8, .1 * h, .9 * h)))


def crest(w, h, d):
    """the upturned chaitya crest on the edge of a roof slab, a face in its middle"""
    return Mesh().plate([(-w / 2, 0), (w / 2, 0), (0, h)], -d, d * .5, k=.8)


def fluted(M, prof, n, dip, x=0, z=0, caps=True):
    """rings (r, y) of n ribs each, every other point `dip` of the radius in"""
    M.rings([[(x + r * (1 - (dip if k % 2 else 0)) * math.cos(PI * k / n), y, z + r * (1 - (dip if k % 2 else 0)) * math.sin(PI * k / n)) for k in range(2 * n)] for r, y in ((max(r, 1e-6), y) for r, y in prof)], caps=caps)
    return M


def drum(M, prof, n):
    """rings (r, y), open at both ends: what stands within other stone, or under it"""
    return M.rings([[(r * math.cos(2 * PI * k / n), y, r * math.sin(2 * PI * k / n)) for k in range(n)] for r, y in prof], caps=False)


def amla(M, r, y, h, n, x=0, z=0, caps=True):
    """the ribbed AMALAKA, a cogged sun stone: each rib a ridge, a deep groove between"""
    big = n > 12
    return fluted(M, [(r * .74, y), (r * .94, y + .14 * h), (r, y + .5 * h), (r * .94, y + .86 * h), (r * .74, y + h)] if big else [(r * .75, y), (r, y + .5 * h), (r * .75, y + h)], n, .075 if big else .12, x, z, caps)


def kalasha(M, y, h, n=12):
    """the water pot on the summit: foot, belly, neck, the lotus bud of its stopper"""
    return M.lathe([(.16 * h, y - .05), (.2 * h, y + .05 * h), (.12 * h, y + .1 * h), (.3 * h, y + .26 * h), (.33 * h, y + .38 * h), (.24 * h, y + .52 * h), (.1 * h, y + .6 * h), (.17 * h, y + .66 * h), (.08 * h, y + .72 * h), (.12 * h, y + .82 * h), (0, y + h)], n)


def mini_rekha(w, h):
    """an ANGA SHIKHARA: the tower itself in small, its ribs, storeys and crown, half sunk in the rib it climbs"""
    M = Mesh(); a = w / 2; f = lambda t: a * (1 - .42 * t ** 2.4)
    plan = lambda r: [(sx * x, sz * z) for sx, sz, P in ((1, 1, 0), (-1, 1, 1), (-1, -1, 0), (1, -1, 1)) for x, z in ([(r, .55 * r), (.55 * r, r)][::-1 if P else 1])]
    M.rings([[(x, y * h * .76, z) for x, z in plan(f(y) * k)] for i in range(4) for y, k in ((i / 4, 1.0), ((i + .8) / 4, 1.0), ((i + .88) / 4, .92))])
    r = f(1) * .95
    M.lathe([(r * .7, .75 * h), (r * .7, .8 * h)], 8); amla(M, r * 1.08, .8 * h, .1 * h, 7)
    return M.lathe([(r * .7, .895 * h), (r * .3, .93 * h), (r * .34, .96 * h), (0, h)], 6)


# ---------------------------------------------------------------- THE WHEEL
def wheel():
    """ONE OF THE TWENTY-FOUR: 2.95 m across, every piece turned in eighths about the hub and flat to the wheel's plane. The rim, 48-sided: a band of leaves and a row of beads between
    raised fillets. Eight broad flat spokes, slender at hub and rim, swelling to a round medallion with a rosette; eight thin turned ones strung with bead rings. The hub's
    stacked discs, its ring of petals, the axle's end and its pin. Its middle at the origin, its back at z 0, no faces on it"""
    M = Mesh(); V, F = M.V, M.F
    pol = lambda r, t, z: (r * math.cos(t), r * math.sin(t), z)
    def quad(a, b, c, d): o = len(V); V.extend((a, b, c, d)); F.extend(((o, o + 1, o + 2), (o, o + 2, o + 3)))
    def turned(P, n):                                      # a disc's steps (r, z) from without inward, seen from +z
        o = len(V); V.extend(pol(r, 2 * PI * k / n, z) for r, z in P for k in range(n))
        for i in range(len(P) - 1):
            for k in range(n): a, b = o + i * n + k, o + i * n + (k + 1) % n; F.extend(((a, b, b + n), (a, b + n, a + n)))
    def stud(c, t, a, b, z0, z1, n=4, t0=0.0):             # a boss a by b, its long way at t: an outline and its peak
        o = len(V); V.extend((c[0] + a * math.cos(q) * math.cos(t) - b * math.sin(q) * math.sin(t), c[1] + a * math.cos(q) * math.sin(t) + b * math.sin(q) * math.cos(t), z0) for q in (2 * PI * k / n + t0 for k in range(n)))
        V.append((*c, z1)); F.extend((o + k, o + (k + 1) % n, o + n) for k in range(n))
    turned([(1.475, 0), (1.475, .3), (1.425, .3), (1.41, .255), (1.235, .255), (1.22, .3), (1.17, .3), (1.17, 0)], 48)
    for k in range(48): stud(pol(1.385, 2 * PI * (k + .5) / 48, 0)[:2], 0, .026, .026, .254, .29, 4)
    for k in range(32): t = 2 * PI * (k + .5) / 32; stud(pol(1.3, t, 0)[:2], t + (.75 if k % 2 else -.75) + Q, .085, .034, .254, .295, 4)
    for k in range(8):
        t = PI * k / 4; c, s = math.cos(t), math.sin(t); at = lambda r, w, z: (r * c - w * s, r * s + w * c, z)
        P = [(.26, .06), (.46, .07), (.64, .125), (.88, .125), (1.04, .07), (1.18, .1)]
        for (r0, w0), (r1, w1) in zip(P, P[1:]):
            quad(at(r0, -w0, .2), at(r1, -w1, .2), at(r1, w1, .2), at(r0, w0, .2))
            quad(at(r0, -w0, .02), at(r1, -w1, .02), at(r1, -w1, .2), at(r0, -w0, .2)); quad(at(r1, w1, .02), at(r0, w0, .02), at(r0, w0, .2), at(r1, w1, .2))
        m = (.76 * c, .76 * s); o = len(V); n = 14
        for r, z in ((.185, .14), (.185, .25), (.15, .25)): V.extend((m[0] + r * math.cos(2 * PI * q / n), m[1] + r * math.sin(2 * PI * q / n), z) for q in range(n))
        for i in range(2):
            for q in range(n): a, b = o + i * n + q, o + i * n + (q + 1) % n; F.extend(((a, b, b + n), (a, b + n, a + n)))
        F.extend((o + 2 * n, o + 2 * n + q, o + 2 * n + q + 1) for q in range(1, n - 1))
        for q in range(6): a = t + 2 * PI * q / 6; stud((m[0] + .085 * math.cos(a), m[1] + .085 * math.sin(a)), a, .045, .032, .249, .285, 4)
        stud(m, 0, .035, .035, .249, .3, 4)
        t += PI / 8; c, s = math.cos(t), math.sin(t); P = [(.26, .032)] + [q for r in (.5, .92) for q in ((r - .055, .032), (r - .035, .062), (r + .035, .062), (r + .055, .032))] + [(1.18, .032)]
        for (r0, w0), (r1, w1) in zip(P, P[1:]):           # half a turned rod: a flat face between two slant ones
            A = [[(-w, .1), (-w * .45, .1 + w), (w * .45, .1 + w), (w, .1)] for w in (w0, w1)]
            for h in range(3): quad(at(r0, *A[0][h]), at(r1, *A[1][h]), at(r1, *A[1][h + 1]), at(r0, *A[0][h + 1]))
    turned([(.36, 0), (.36, .26), (.33, .29), (.24, .29), (.24, .39), (.13, .39), (.13, .6), (1e-6, .6)], 20)
    for k in range(16): t = 2 * PI * k / 16; stud(pol(.29, t, 0)[:2], t, .045, .045, .289, .33, 4)
    for k in range(8): t = 2 * PI * k / 8; stud(pol(.175, t, 0)[:2], t, .035, .03, .389, .42, 4)
    M.box(0, .5, .055, .05, -.22, .22)
    ok = lambda t: len({tuple(round(c, 5) for c in V[i]) for i in t}) == 3
    M.F = [t for t in F if ok(t)]
    return M


# ---------------------------------------------------------------- RATHA PLANS: a square whose sides step out in ribs (pagas)
class Plan:
    """a pancharatha plan a from its middle: corner ribs, second ribs, the middle one, clefts between. rows() and ring() its outline `e` out, scaled by s"""
    def __init__(self, cx, cz, a, raha=.32, out=1.1, k=.97):
        self.cx, self.cz, self.a = cx, cz, a
        g = .043; self.R = (raha, out); self.A = (raha + g, (raha + 1.0 * k + g) / 2 + .012); self.K = (self.A[1] + g, k); self.r = .925; self.g = g

    def quad(self, e=0.0, s=1.0, raha=True):
        a, l = self.a * s, min(max(e, 0), .4 * self.g * self.a * s); r = self.r * a + e
        if self.a < 9:                                     # (a small temple: its ribs without the clefts between)
            H = [(self.R[1] * a + e, self.R[0] * a + e)] * raha + [(a + e, self.R[0] * a + (e if raha else 0)), (a + e, self.K[0] * a + e), (self.K[1] * a - .03 * a + e, self.K[0] * a + e), (self.K[1] * a - .03 * a + e, self.K[1] * a - .03 * a + e)]
            return H + [(z, x) for x, z in H[-2::-1]]
        H = [(r, self.R[0] * a), (r, self.A[0] * a - l), (a + e, self.A[0] * a - l), (a + e, self.A[1] * a + l), (r, self.A[1] * a + l), (r, self.K[0] * a - l), (self.K[1] * a + e, self.K[0] * a - l), (self.K[1] * a + e, self.K[1] * a + e)]
        if raha: H = [(self.R[1] * a + e, self.R[0] * a + l), (r, self.R[0] * a + l)] + H[1:]
        return H + [(z, x) for x, z in H[-2::-1]]

    def turn(self, P, k):
        for _ in range(k % 4): P = [(-z, x) for x, z in P]
        return [(self.cx + x, self.cz + z) for x, z in P]

    def ring(self, e=0.0, s=1.0): return [p for k in range(4) for p in self.turn(self.quad(e, s), k)]
    def corners(self, e=0.0, s=1.0): return [self.turn(self.quad(e, s, False), k) for k in range(4)]

    def at(self, side, u, y, out):
        """a place on a side, u to the right, `out` from the middle"""
        return dv.off([self.cx, 0, self.cz, YAW[side]], u, y, out)

    def fill(self, W, y0, y1, s=1.0, raha="snew", rout=None):
        """the plan as masonry"""
        a = self.a * s; b = lambda x, z: W.add(self.cx - x, self.cx + x, self.cz - z, self.cz + z, y0, y1)
        b(self.r * a, self.r * a)
        for q in S2:
            for (u0, u1), o in ((self.A, 1.0), (self.K, self.K[1])):
                for p in S2:
                    W.add(self.cx + p * u0 * a, self.cx + p * u1 * a, self.cz, self.cz + q * o * a, y0, y1); W.add(self.cx, self.cx + q * o * a, self.cz + p * u0 * a, self.cz + p * u1 * a, y0, y1)
        for d in raha:
            x, z = OUT[d]; o, h = (rout or self.R[1]) * a, self.R[0] * a
            W.add(*((self.cx - h, self.cx + h, self.cz, self.cz + z * o) if z else (self.cx, self.cx + x * o, self.cz - h, self.cz + h)), y0, y1)

    def raha(self, side, e=0.0, s=1.0):
        """the middle rib's own outline on one side, from cleft to cleft, walked with its outside on the left"""
        a = self.a * s; P = [(-self.R[0] * a - e, self.r * a), (-self.R[0] * a - e, self.R[1] * a + e), (self.R[0] * a + e, self.R[1] * a + e), (self.R[0] * a + e, self.r * a)]
        return self.turn(P, "swne".index(side))

    def rect(self, side, u0, u1, d0, d1):
        """a rectangle on a side, u from u0 to u1, d0 to d1 out: x0, x1, z0, z1"""
        p, q = self.at(side, u0, 0, d0), self.at(side, u1, 0, d1)
        return p[0], q[0], p[2], q[2]


closed = lambda ringf, P: Mesh().rings([[(x, y, z) for x, z in ringf(e)] for e, y in P], loop=True)
opened = lambda linef, P, M=None: (M or Mesh()).rings([[(L[i][0], y, L[i][1]) for L, y in P_] for P_ in [[(linef(e), y) for e, y in P]] for i in range(len(P_[0][0]))])
prof = lambda P, y, h, k=1.0: [(e * k if e > 0 else e, y + v * h) for e, v in P]
# mouldings (out, up), a loop, up in parts of their height
PABHAGA = [(-.3, 0), (.62, 0), (.66, .06), (.5, .16), (.24, .2), (.24, .23), (.5, .27), (.58, .34), (.5, .41), (.24, .45), (.24, .48), (.4, .5), (.4, .6), (.2, .62), (.2, .66), (.36, .69), (.3, .77), (.14, .8), (.14, .84), (.42, .88), (.3, 1), (-.3, 1)]
BANDHANA = [(-.3, 0), (.2, 0), (.24, .14), (.2, .28), (.06, .3), (.06, .36), (.26, .4), (.26, .6), (.06, .64), (.06, .7), (.2, .72), (.24, .86), (.2, 1), (-.3, 1)]
BARANDA = [(-.3, 0)] + [q for i in range(5) for q in ((.15 + .08 * i, i / 5), (.18 + .08 * i, (i + .62) / 5), (.02 + .08 * i, (i + .72) / 5), (.02 + .08 * i, (i + .97) / 5))] + [(.45, 1), (-.3, 1)]
PABHAGA_S = [(-.3, 0), (.62, 0), (.6, .1), (.24, .2), (.5, .3), (.5, .42), (.24, .48), (.38, .6), (.16, .68), (.42, .86), (.3, 1), (-.3, 1)]
BARANDA_S = [(-.3, 0)] + [q for i in range(4) for q in ((.14 + .1 * i, i / 4), (.16 + .1 * i, (i + .62) / 4), (.03 + .1 * i, (i + .72) / 4), (.03 + .1 * i, (i + .96) / 4))] + [(.45, 1), (-.3, 1)]
BANDHANA_S = [(-.3, 0), (.2, 0), (.2, .3), (.05, .36), (.26, .44), (.26, .6), (.05, .68), (.2, .76), (.2, 1), (-.3, 1)]
PISTHA = [(-.3, 0), (.7, 0), (.76, .12), (.7, .38), (.45, .42), (.45, .6), (.68, .64), (.6, 1), (-.3, 1)]
PLAT = [(-.3, 0), (.2, 0), (.24, .1), (.12, .22), (.03, .25), (.03, .3), (.18, .36), (.2, .5), (.12, .6), (.03, .62), (.03, .68), (.16, .72), (.16, .84), (.08, .88), (.12, 1), (-.3, 1)]
CORN = [(-.3, 0), (.08, 0), (.14, .12), (.08, .26), (.02, .3), (.2, .36), (.24, .5), (.16, .6), (.05, .64), (.3, .7), (.34, .86), (.34, 1), (-.3, 1)]


def bada(nm, P, W, lv, k, about=None, figures=True, sides="snew", clear=(), role="stone"):
    """THE BADA: a temple's upright wall in five parts, lv its levels [foot, pabhaga, lower jangha, bandhana, upper jangha, baranda, top]; k the moulding's size; the
    shrines, pilasters and figures of its ribs; `clear`: (side, |u|, ...) facets that stand against something"""
    P.fill(W, lv[0], lv[6], raha="")
    small = P.a < 9
    for i, (F, a, b) in enumerate(((PABHAGA_S if small else PABHAGA, lv[1], lv[2]), (BANDHANA_S if small else BANDHANA, lv[3], lv[4]), (BARANDA_S if small else BARANDA, lv[5], lv[6]))):
        M = Mesh()
        for q in range(4): opened(lambda e: P.corners(e)[q], prof(F, a, b - a, k), M)
        part(f"{nm} {('foot', 'girdle', 'eaves courses')[i]}", M.part(), about if i == 0 else None, "carved" if role == "stone" else role)
    if not figures: return
    a, n = P.a, 0
    for side in sides:
        for s in S2:
            for (u0, u1), o in ((P.A, 1.0), (P.K, P.K[1])):
                w = (u1 - u0) * a; u = s * (u0 + u1) / 2 * a; n += 1
                for y0, y1, mk, nm_ in ((lv[2], lv[3], mundi, "wagon-roofed shrine"), (lv[4], lv[5], pidha_mundi, "stepped shrine")):
                    H = y1 - y0; d = .055 * a ** .6; mw = min(w * .5, .62 * H)
                    piece(nm_, mk, (mw, H * .97, d), P.at(side, u, y0, o * a), role)
                    nw, y = mw * .29, y0 + .1 * H
                    W.cut(*P.rect(side, u - nw, u + nw, o * a + .1, o * a - .35 * k), y, y0 + .54 * H)
                    lower = mk is mundi; W.add(*P.rect(side, u - nw, u + nw, o * a - .05, o * a - .16 * k), y, y0 + .54 * H)
                    fig(*(("sitter", .4 * H) if lower else (f"maiden {n * 5 % 6}", .43 * H)), P.at(side, u, y, o * a - .14 * k))
                    for t in S2 if lower or P.a > 9 else ():
                        v = w * .4
                        piece("wall pilaster", pilaster, (H, .11 * w, .5 * d), P.at(side, u + t * v, y0, o * a), role)
                    if lower and P.a > 9: fig(f"maiden {(n * 5 + 3) % 6}", .66 * H, P.at(side, u + s * (w * .4), y0 + .13 * H, o * a + .42 * d))
            for j, uc in enumerate(((P.R[0] + P.A[0]) / 2, (P.A[1] + P.K[0]) / 2)):
                if P.g * a < .3 or j: continue
                H = lv[3] - lv[2]; p = P.at(side, s * uc * a, lv[2], P.r * a + .1); fig("vidala", H * .8, [*p[:3], p[3] - Q])


def pidhas(P, y, a0, a1, n, pitch, lip, inner):
    """one tier of a stepped roof: n slabs from half width a0 in to a1, each an upright edge `lip` high over its shadow. Closed; returns (mesh, top)"""
    L = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / max(1, n - 1); b = a - .55 * (pitch / .72) if i < n - 1 else a - .9 * (pitch / .72)
        L += [(a, y + i * pitch + .05 * pitch), (a, y + i * pitch + lip), (b, y + (i + .97) * pitch)]
    L += [(inner, y + n * pitch - .02), (inner, y)]
    return Mesh().rings([[(x, yy, z) for x, z in P.ring(0, max(a, .05) / P.a)] for a, yy in L], loop=True), y + n * pitch


def pidha_roof(nm, P, W, y, tiers, about=None, core=None, crests=False, role="stone"):
    """a PIDHA roof: tiers [(half width at foot, at head, slabs, pitch, wall over it: height, half width)]; the masonry under it goes to W; crests on the slabs' ribs"""
    for i, (a0, a1, n, pitch, kh, ka) in enumerate(tiers):
        M, y1 = pidhas(P, y, a0, a1, n, pitch, pitch * .55, a1 * .7)
        part(f"{nm} roof {i + 1}", M.part(), about if not i else None, "procession" if role == "stone" else role)
        for j in range(n): P.fill(W, y + j * pitch, y + (j + 1) * pitch, (a0 + (a1 - a0) * j / max(1, n - 1) - .9 * pitch) / P.a)
        if crests:
            for j in range(0, n, 2):
                a = a0 + (a1 - a0) * j / max(1, n - 1); s = a / P.a
                for side in "snew":
                    for t in S2:
                        for u, o in (((P.A[0] + P.A[1]) / 2, 1.0), (P.K[1] - .03, P.K[1]), (P.R[0] - .03, P.R[1])): piece("roof crest", crest, (.6 * pitch + .1, .62 * pitch, .16), P.at(side, t * u * a, y + (j + .5) * pitch, o * a - .06), role)
        if kh: P.fill(W, y1, y1 + kh, ka / P.a)
        y = y1 + kh
    return y


def crown(nm, x, z, y, r, h, ribs, about=None, beki=.12, pot=True, bell=True, role="stone", lions=0):
    """THE MASTAKA over a stepped roof: a neck, the bell (ghanta) in two fluted rolls, a neck, the amalaka, the cap (khapuri), the pot. h without the pot. Returns the tip"""
    M = Mesh(); Y = lambda t: y + t * h
    if bell:
        drum(M, [(r * .72, Y(-.05)), (r * .72, Y(.13))], 16)
        fluted(M, [(r * .72, Y(.1)), (r * 1.0, Y(.13)), (r * 1.0, Y(.2)), (r * .9, Y(.3)), (r * .76, Y(.32))], ribs, .07, caps=False); fluted(M, [(r * .76, Y(.31)), (r * .86, Y(.34)), (r * .84, Y(.4)), (r * .66, Y(.5)), (r * .44, Y(.53))], ribs, .07, caps=False)
    ra, y0, y1, y2 = (r * .64, .62, .88, 1) if bell else (r, .22, .74, 1)
    drum(M, [(ra * .72, Y(0 if not bell else .5)), (ra * .72, Y(y0 + .03))], 16)
    amla(M, ra, Y(y0), (y1 - y0) * h, ribs if ribs > 20 else 13, caps=False)
    if ribs > 30: part(f"{nm} crown grooves", drum(Mesh(), [(ra * q, Y(y0) + t * (y1 - y0) * h) for q, t in ((.68, .02), (.9, .14), (.955, .5), (.9, .86), (.71, .98))], 48).part(at=[[r4(x), 0, r4(z), 0]]), None, "groove")
    drum(M, [(ra * .7, Y(y1 - .02)), (ra * .58, Y(y1 + .6 * (y2 - y1))), (ra * .3, Y(y2)), (1e-6, Y(y2) + .01)], 24 if ribs > 20 else 14)
    ph = ra * .85 if pot is True else pot
    if pot: kalasha(M, Y(y2), ph)
    part(f"{nm} crown", M.part(at=[[r4(x), 0, r4(z), 0]]), about, role)
    if lions:
        for i in range(8): t = PI * (i / 4 + .125) if lions == 8 else 0; fig("roof lion", h * .19, [x + r * .8 * math.cos(t), Y(-.03), z + r * .8 * math.sin(t), -t])
    return Y(y2) + (ph if pot else 0)


def rekha(nm, P, W, y, H, top, bhumis, about=None, minis=0, role="stone", ribs=48, crownh=.22, pot=True, bend=2.7):
    """THE REKHA: a curvilinear tower's body H high on plan P, drawing in along its curve to `top` of its width; `bhumis` storeys of courses, a ribbed disc on each corner. Returns its crown's foot"""
    f = lambda t: 1 - (1 - top) * t ** bend
    L, c = [], 2 if P.a > 9 else 2 if P.a > 5 else 1
    for i in range(bhumis):
        for j in range(c):
            t0, dt = (i + j / c) / bhumis, 1 / bhumis / c
            for t, e in ((0, 0), (.7, .0), (.78, -.035 * P.a ** .5 - .02)) if P.a > 9 else ((0, 0), (.8, -.06)): L.append((f(min(1, t0 + t * dt)), e, y + H * (t0 + t * dt)))
    part(f"{nm} tower", Mesh().rings([[(x, yy, z) for x, z in P.ring(e, s)] for s, e, yy in L]).part(), about, "ribs" if role == "stone" else role)
    for i in range(bhumis): s = .9 * P.a * f((i + 1) / bhumis); W.add(P.cx - s, P.cx + s, P.cz - s, P.cz + s, y + H * i / bhumis, y + H * (i + 1) / bhumis)
    for i in range(bhumis):
        s = f((i + .93) / bhumis); r = .13 * P.a * s
        for sx in S2:
            for sz in S2: piece("corner disc", lambda r: amla(Mesh(), r, 0, r * .62, 6), (r,), [P.cx + sx * (P.K[1] * P.a * s - r * .72), y + H * (i + .8) / bhumis, P.cz + sz * (P.K[1] * P.a * s - r * .72), 0], role)
    if minis:
        for i in range(minis):
            t0, t1 = (0, .29, .54, .76)[i], (.29, .54, .76, .95)[i]; h = H * (t1 - t0) * .99; w = (P.A[1] - P.A[0]) * P.a * f(t0) * .92
            for side in "snew":
                for q in S2: piece("small tower on the rib", mini_rekha, (w, h), P.at(side, q * (P.A[0] + P.A[1]) / 2 * P.a * f((t0 + t1) / 2), y + H * t0, P.a * f((t0 * .4 + t1 * .6)) - w * .22), role)
    return y + H


# ---------------------------------------------------------------- STAIRS and bands along a rectilinear line
def stair(name, foot, d, w, y0, y1, run=.3, rise=.215, about=None, n=None, role="steps", **kw):
    """a flight from `foot` (x, z) climbing toward d = (dx, dz), w wide"""
    n = n or math.ceil((y1 - y0) / rise - 1e-6); yaw = math.atan2(-d[1], d[0]); s = (math.sin(yaw), math.cos(yaw))
    part(name, {"type": "flight", "width": r4(w), "run": r4(run), "steps": n, "base": 0, "top": r4(y1 - y0), "landing": 0, "railing": False, "at": [[r4(foot[0] + s[0] * w / 2), r4(y0), r4(foot[1] + s[1] * w / 2), r4(yaw)]], **kw}, about, role)
    return n * run


def shift(L, e):
    """a rectilinear line walked with its outside on the left, moved e out; its ends along their own edge"""
    N = []
    for (x0, z0), (x1, z1) in zip(L, L[1:]): l = math.hypot(x1 - x0, z1 - z0); N.append(((z1 - z0) / l, -(x1 - x0) / l))
    out = []
    for i, (x, z) in enumerate(L):
        n = {n for n in N[max(0, i - 1):i + 1]}; out.append((x + e * sum(a for a, _ in n), z + e * sum(b for _, b in n)))
    return out


def edges(L):
    """each edge of such a line: (middle, length, yaw of its outward side)"""
    for (x0, z0), (x1, z1) in zip(L, L[1:]):
        l = math.hypot(x1 - x0, z1 - z0); yield ((x0 + x1) / 2, (z0 + z1) / 2), l, math.atan2((z1 - z0) / l, -(x1 - x0) / l)


def terrace(nm, L, lv, k, bay=2.4, wheels=(), about=None, deco=True, ledge=.8):
    """A PLATFORM'S FACE along the line L: lv [ground, ledge, foot mouldings, lower jangha, girdle, upper jangha, cornice, top]; little shrines and pilasters with
    their figures, bay by bay, whole bays on each edge and room left for the wheels [(x, z)]"""
    for i, (F, a, b, kk) in enumerate((([(-.3, 0), (ledge, 0), (ledge, 1), (-.3, 1)], lv[0], lv[1], 1), (PLAT, lv[1], lv[2], k), (BANDHANA, lv[3], lv[4], k * .6), (CORN, lv[5], lv[6], k))):
        part(f"{nm} {('ledge', 'foot', 'girdle', 'cornice')[i]}", opened(lambda e: shift(L, e), prof(F, a, b - a, kk)).part(), about if not i else None, "upana" if not i else "carved")
    if not deco: return
    j = 0
    for c, l, yaw in edges(L):
        o = [c[0], 0, c[1], yaw]; cs, sn = math.cos(yaw), math.sin(yaw)
        ws = sorted((x - c[0]) * cs - (z - c[1]) * sn for x, z in wheels if abs((x - c[0]) * sn + (z - c[1]) * cs) < .3 and abs((x - c[0]) * cs - (z - c[1]) * sn) < l / 2)
        cuts = [-l / 2] + [q for w in ws for q in (w - 1.5, w + 1.5)] + [l / 2]
        for u0, u1 in zip(cuts[::2], cuts[1::2]):
            u0, u1 = u0 + .16, u1 - .16
            if u1 - u0 < .5: continue
            m = max(1, round((u1 - u0) / bay)); st = (u1 - u0) / m; H, h2 = lv[3] - lv[2], lv[5] - lv[4]
            for i in range(m + 1):
                u = u0 + st * i; j += 1
                piece("platform pilaster", pilaster, (H, .2, .16), dv.off(o, u, lv[2], 0)); piece("platform pilaster", pilaster, (h2, .24, .16), dv.off(o, u, lv[4], 0))
                if j % 3 == 1: fig(f"maiden {j // 3 * 5 % 6}", H * .84, dv.off(o, u, lv[2] + .1 * H, .13))
                if i == m: break
                v = u + st / 2; piece("platform shrine", mundi, (min(.8, st * .5), H * .98, .22), dv.off(o, v, lv[2], 0)); fig("sitter", H * .46, dv.off(o, v, lv[2] + .1 * H, .02))
                piece("platform panel", lambda w, h: boxes((0, .04, w, .1, 0, h), (0, .1, w * .84, .08, .1 * h, .9 * h, .97)), (st * .62, h2 * .96), dv.off(o, v, lv[4], 0), "carved")
        for w in ws: piece("wheel backing", lambda b, t: boxes((0, .1, b, .3, 0, t)), (2.96, lv[5] - lv[1]), dv.off(o, w, lv[1], 0), "plain")


AIR = []


def air(name, x0, x1, z0, z1, y0, y1, hole=None):
    D.add(name, {"type": "interior", "plan": {"rect": [r4(abs(x1 - x0)), r4(abs(z1 - z0))]}, "height": r4(y1 - y0), "at": [[r4((x0 + x1) / 2), r4(y0), r4((z0 + z1) / 2), 0]]}); AIR.append(name)


DOORS = []                                             # (x, y, z, yaw, w, h)
door = lambda x, y, z, yaw, w, h: DOORS.append((x, y, z, yaw, w, h))


def door_frame(w, h, n, t, d, jambs=None):
    """a carved DOOR FRAME round an opening w by h: n flat bands, each a step further out than the one within it; its foot's middle at the origin, its back at z 0. `jambs`: only its sides, or only its head"""
    M = Mesh()
    for i in range(n):
        a, b, z = w / 2 + i * t, h + i * t, d * (.45 + .55 * (i + 1) / n) * (1.0 if i % 2 else .9)
        for s in S2 if jambs is not False else (): M.box(s * (a + t / 2), z / 2, t, z, 0, b + t)
        if not jambs: M.box(0, z / 2, 2 * a, z, b, b + t)
    return M


def frame(w, h, n, t, d, place, role="chlorite"):
    """the same as two pieces, whose creepers climb the sides and run along the head"""
    piece("door jambs", lambda a, b: door_frame(a, b, n, t, d, True), (w, h), place, role); piece("door head", lambda a, b: door_frame(a, b, n, t, d, False), (w, h), place, role)
