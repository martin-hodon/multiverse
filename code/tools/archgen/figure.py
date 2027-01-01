# FIGURE -- a big statue drawn in lofts (2026-12-22, the Colossus of Rhodes; after the way Christ the Redeemer's figure is
# drawn in christ_redeemer.py): the figure designed at a person's size, its feet at the origin facing +z, then set at its
# true size by one scale. A `Figure` collects its parts' names (for the finish's rules) and places every loft by one
# anchor [x, y, z, yaw], so the sections stay in the figure's own frame.
#   body   a mass skinned up y (a torso, a robe, a head): rows (y, u, v, a, b[, n[, a2, b2]])
#   tube   a limb through points (x, y, z, r) or (x, y, z, a, b): each loft turned (its own yaw) so the limb leans in one
#          plane only, its cut widened along that lean -- a raised arm, a bent leg, a fold, a lock of hair
#   blob   ellipsoids (a muscle, a feature on a face, a curl)
#   rays   a radiate crown's spikes round a centre (Helios, Liberty)
# Frame (the engine's yaw, code/js/arch/assemble.js composeAt): local (x, z) -> world (x cos + z sin, -x sin + z cos).
#     from figure import Figure
import math
from kit import r4, blob_loft, spike_loft


def rot(x, z, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return x * c + z * s, -x * s + z * c


class Figure:
    def __init__(self, add, at, scale, yaw=0.0, prefix=""):
        """add: Doc.add; at: (x, y, z) of the feet's ground in the building; scale: metres per design unit"""
        self.add, self.at, self.S, self.yaw, self.prefix = add, at, scale, yaw, prefix
        self.names = []

    def _put(self, name, d, about=None):
        n = self.prefix + name
        self.add(n, d, about=about); self.names.append(n); return n

    def world(self, x, y, z):
        """a design point in the building's frame"""
        X, Z = rot(x * self.S, z * self.S, self.yaw)
        return self.at[0] + X, self.at[1] + y * self.S, self.at[2] + Z

    def anchor(self, yaw=0.0):
        return [[r4(self.at[0]), r4(self.at[1]), r4(self.at[2]), r4(self.yaw + yaw)]]

    def body(self, name, rows, sides=20, smooth=2, about=None, **kw):
        """a mass skinned up y through rows (y, u, v, a, b[, n[, a2, b2]]) in design units"""
        S = self.S; secs = []
        for r in rows:
            y, u, v, a, b = r[:5]
            s = {"s": r4(y * S), "u": r4(u * S), "v": r4(v * S), "a": r4(a * S), "b": r4(b * S)}
            if len(r) > 5 and r[5]: s["n"] = r[5]
            if len(r) > 7: s["a2"] = r4(r[6] * S); s["b2"] = r4(r[7] * S)
            secs.append(s)
        return self._put(name, {"type": "loft", "axis": "y", "sides": sides, "smooth": smooth, "at": self.anchor(), "sections": secs, **kw}, about)

    def tube(self, name, pts, sides=10, smooth=2, n=2.0, about=None, **kw):
        """a limb through pts (x, y, z, r) or (x, y, z, a, b) in design units (a across, b in the lean's plane). The loft
        is turned so the path's run between its ends lies in one plane with its axis: along x when the path runs more
        level than steep, else along y; the cut widened by the lean there, so the limb keeps its thickness."""
        P = [(p[0], p[1], p[2], p[3], p[4] if len(p) > 4 else p[3]) for p in pts]
        dx, dy, dz = (P[-1][i] - P[0][i] for i in range(3))
        h = math.hypot(dx, dz)
        steep = abs(dy) > h
        if steep:                                       # along y: the lean put along local u (x)
            yaw = math.atan2(-dz, dx) if h > 1e-6 else 0.0
        else:                                           # along x: the run put along local +x
            yaw = math.atan2(-dz, dx)
        loc = []
        for x, y, z, a, b in P:                         # into the loft's frame (turned by -yaw about the figure's foot)
            lx, lz = rot(x, z, -yaw)
            loc.append((lx, y, lz, a, b))
        ax = 1 if steep else 0
        secs = []
        for i, (lx, y, lz, a, b) in enumerate(loc):
            p0, p1 = loc[max(0, i - 1)], loc[min(len(loc) - 1, i + 1)]
            ds = abs(p1[ax] - p0[ax]) or 1e-9
            if steep:                                   # s = y, u = x (the lean), v = z
                s, u, v = y, lx, lz
                A = a * math.hypot(1.0, (p1[0] - p0[0]) / ds); B = b * math.hypot(1.0, (p1[2] - p0[2]) / ds)
            else:                                       # s = x, u = z, v = y (the lean)
                s, u, v = lx, lz, y
                A = a * math.hypot(1.0, (p1[2] - p0[2]) / ds); B = b * math.hypot(1.0, (p1[1] - p0[1]) / ds)
            secs.append({"s": r4(s * self.S), "u": r4(u * self.S), "v": r4(v * self.S), "a": r4(A * self.S), "b": r4(B * self.S), "n": n})
        if secs[-1]["s"] < secs[0]["s"]: secs.reverse()
        return self._put(name, {"type": "loft", "axis": "y" if steep else "x", "sides": sides, "smooth": smooth,
                                "at": self.anchor(yaw), "sections": secs, **kw}, about)

    def blob(self, name, centres, rx, ry, rz, sides=8, n=2.0, about=None, **kw):
        """ellipsoids of half-axes rx, ry, rz (design units) at centres [(x, y, z), ...]"""
        S = self.S
        at = [[*(r4(c) for c in self.world(*p)), r4(self.yaw)] for p in centres]
        return self._put(name, {**blob_loft(rx * S, ry * S, rz * S, sides=sides, n=n), "at": at, **kw}, about)

    def rays(self, name, centre, count, L, elev, r0, start, arc=2 * math.pi, face=0.0, sides=6, about=None, **kw):
        """a radiate crown: `count` spikes from `start` out round `centre`, `L` long rising at `elev` degrees, `r0` thick
        at the root (design units); spread over `arc` (radians) centred on `face` (0: the figure's +z)"""
        S = self.S
        R = spike_loft(L * S, elev, r0 * S, start=start * S, sides=sides)
        c = self.world(*centre)
        step = arc / count if arc >= 2 * math.pi - 1e-6 else arc / max(1, count - 1)
        a0 = face - (0 if arc >= 2 * math.pi - 1e-6 else arc / 2)
        R["at"] = [[r4(c[0]), r4(c[1]), r4(c[2]), r4(self.yaw + a0 + step * k)] for k in range(count)]
        R.update(kw)
        return self._put(name, R, about)


class Sub:
    """a FRAME inside a figure (2026-12-22): points in its own units, `k` design units each, from origin `o` (design
    units) -- a head drawn in head heights, a hand in its own length. The same body / tube / blob as the Figure."""
    def __init__(self, F, o, k):
        self.F, self.o, self.k = F, o, k

    def p(self, x, y, z):
        return (self.o[0] + self.k * x, self.o[1] + self.k * y, self.o[2] + self.k * z)

    def body(self, name, rows, **kw):
        k, o = self.k, self.o
        out = []
        for r in rows:
            q = [o[1] + k * r[0], o[0] + k * r[1], o[2] + k * r[2], k * r[3], k * r[4]] + list(r[5:6])
            if len(r) > 7: q += [k * r[6], k * r[7]]
            out.append(tuple(q))
        return self.F.body(name, out, **kw)

    def tube(self, name, pts, **kw):
        return self.F.tube(name, [(*self.p(*q[:3]), *(self.k * v for v in q[3:])) for q in pts], **kw)

    def blob(self, name, centres, rx, ry, rz, **kw):
        return self.F.blob(name, [self.p(*c) for c in centres], rx * self.k, ry * self.k, rz * self.k, **kw)


def greek_head(F, chin, H, prefix="", curls=44, seed=3, about=None):
    """A HEAD OF THE CLASSICAL KIND (2026-12-22, the Colossus' Helios), its chin's foot at `chin` (design units), `H` design
    units from chin to crown, facing +z: the skull and face; the GREEK PROFILE -- forehead and nose in one line, the nose
    standing ~0.12 of the head out from the face; the brow ridge over set-back eyes (the sockets shaded by it); the cheeks,
    the full lower lip, the round chin standing forward, the jaw running back to the ear; the hair a full mass of curls
    to the nape behind the ears, the ANASTOLE (the quiff parted over the forehead, Alexander's and Helios'). Returns
    {"band": y of a crown's band (design units), "a", "b": the hair's half-width and half-depth there, "c": (x, z) of the
    skull's middle}. Head units: y 0 the chin, 1 the crown; z forward from the skull's middle."""
    S = Sub(F, chin, H); n = prefix
    S.body(n + "head", [(0.0, 0, .30, .1, .07), (.06, 0, .22, .2, .2), (.14, 0, .12, .27, .31), (.25, 0, .05, .3, .36), (.38, 0, .02, .32, .37),
                        (.5, 0, 0, .33, .385), (.62, 0, -.01, .335, .415), (.75, 0, -.03, .32, .41), (.87, 0, -.05, .27, .36), (.95, 0, -.06, .18, .25),
                        (1.0, 0, -.065, .05, .07)], sides=24, about=about or "the HEAD, the face of the classical kind")
    S.body(n + "nose", [(.29, 0, .44, .05, .035, 2.0), (.33, 0, .46, .062, .052, 2.0), (.42, 0, .445, .048, .04, 2.0), (.52, 0, .425, .042, .03, 2.0),
                        (.6, 0, .412, .05, .03, 2.0)], sides=10, smooth=1, about="the GREEK PROFILE: the nose running on from the forehead in one line")
    S.tube(n + "brow ridge", [(-.29, .585, .3, .045, .04), (-.15, .6, .4, .05, .045), (0, .59, .415, .045, .04), (.15, .6, .4, .05, .045), (.29, .585, .3, .045, .04)],
           sides=8, about="the brow ridge over the set-back eyes")
    S.blob(n + "eyes", [(-.13, .5, .33), (.13, .5, .33)], .075, .045, .05, sides=8)
    S.blob(n + "cheeks", [(-.18, .37, .285), (.18, .37, .285)], .1, .09, .04, sides=8)
    S.blob(n + "upper lip", [(0, .27, .405)], .1, .028, .035, sides=8)
    S.blob(n + "lower lip", [(0, .222, .41)], .09, .032, .045, sides=8, about="the full lower lip")
    S.blob(n + "chin", [(0, .085, .36)], .11, .085, .08, sides=8, about="the round chin, standing forward")
    for s in (-1, 1):
        S.tube(n + f"jaw {'lr'[s > 0]}", [(s * .07, .07, .33, .055), (s * .19, .15, .19, .042), (s * .25, .28, .04, .03)], sides=6)
    S.blob(n + "ears", [(-.33, .47, -.04), (.33, .47, -.04)], .04, .12, .07, sides=6)
    HAIR = [(.12, -.1, .3, .05, .38), (.3, -.08, .37, .1, .45), (.45, -.06, .39, .2, .49), (.62, -.04, .385, .38, .5), (.78, -.035, .37, .445, .49),
            (.9, -.05, .32, .41, .44), (1.0, -.06, .22, .29, .32), (1.06, -.065, .06, .08, .08)]      # (y, v, a, b front, b back)
    S.body(n + "hair", [(y, 0, v, a, bf, 2.0, a, bb) for y, v, a, bf, bb in HAIR], sides=24,
           about="the hair, a full mass of curls to the nape, over the ears")
    S.blob(n + "anastole", [(-.07, .86, .42), (.07, .86, .42), (0, .82, .445)], .1, .075, .06, sides=8, about="the ANASTOLE: the hair parted and lifted over the forehead")
    import random
    R = random.Random(seed); C = []
    def hair_at(y):
        for r0, r1 in zip(HAIR, HAIR[1:]):
            if r0[0] <= y <= r1[0]:
                t = (y - r0[0]) / (r1[0] - r0[0]); return [p + (q - p) * t for p, q in zip(r0[1:], r1[1:])]
    for k in range(curls):                       # the curls round the sides and the back, sunk in the hair's surface
        t = math.radians(80 + 200 * (k + R.random() * .6) / curls)
        y = .22 + .6 * ((k * 13) % curls) / curls
        v, a, bf, bb = hair_at(y)
        b = bf if math.cos(t) > 0 else bb
        C.append((a * math.sin(t) * .9, y, v + b * math.cos(t) * .9))
    S.blob(n + "curls", C, .085, .065, .07, sides=8)
    return {"band": chin[1] + .9 * H, "a": .345 * H, "b": .44 * H, "c": (chin[0], chin[2] - .045 * H)}


def male_torso(F, lean, prefix="", shoulder=.205, about=None):
    """A MAN'S TORSO OF THE LYSIPPAN KIND (2026-12-22), in a 1.8-unit figure: the broad, deep ribcage tapering to narrow
    hips (shoulders ~2.3 heads across, the chest ~1.3 heads deep), the pectorals as flat plates with a lower edge, the
    abdomen, the deltoids, the buttocks. `lean(y)` -> the body's x at height y (contrapposto: the pelvis over the weight
    leg). Returns the shoulder joints [(x, y, z) right (-x), left]."""
    n = prefix
    rows = [(.80, .135, .09, 0.0), (.86, .162, .105, -.005), (.92, .172, .11, -.01), (.98, .165, .104, -.005), (1.04, .156, .1, .005), (1.12, .158, .11, .015),
            (1.20, .18, .125, .02), (1.28, .205, .14, .022), (1.35, .218, .145, .018), (1.41, .222, .13, .008), (1.46, .2, .1, -.005), (1.50, .12, .07, -.005),
            (1.53, .065, .058, 0.0)]
    F.body(n + "torso", [(y, lean(y), v, a, b, 2.4) for y, a, b, v in rows], sides=26,
           about=about or "the TORSO: the broad, deep chest tapering to narrow hips")
    for s in (-1, 1):
        x0 = lean(1.335)
        F.tube(n + f"pectoral {'lr'[s > 0]}", [(x0 + s * .015, 1.338, .158, .02, .055), (x0 + s * .1, 1.333, .15, .022, .058), (x0 + s * .175, 1.37, .115, .02, .045)],
               sides=8, n=2.6, about="the pectorals, flat plates with a lower edge" if s < 0 else None)
    F.blob(n + "abdomen", [(lean(1.11), 1.11, .088)], .1, .11, .035, sides=12)
    F.blob(n + "buttocks", [(lean(.88) + s * .07, .88, -.075) for s in (-1, 1)], .08, .08, .06)
    xs = lean(1.425)
    J = [(xs - shoulder, 1.425, 0.0), (xs + shoulder, 1.425, 0.0)]
    F.blob(n + "deltoids", J, .068, .078, .07)
    return J


# ---------------------------------------------------------------- DRAPERY (2026-12-22, the Statue of Liberty)
def section_at(rows, y):
    """a body's section at height y, its rows (y, u, v, a, b[, n[, a2, b2]]) in design units read straight between
    them (the loft runs a spline through them: near enough to lay a fold on): (u, v, a, a2, b, b2, n)"""
    R = [(r[0], r[1], r[2], r[3], r[6] if len(r) > 7 else r[3], r[4], r[7] if len(r) > 7 else r[4], r[5] if len(r) > 5 and r[5] else 2.0) for r in rows]
    if y <= R[0][0]: return R[0][1:]
    for r0, r1 in zip(R, R[1:]):
        if r0[0] <= y <= r1[0]:
            t = (y - r0[0]) / ((r1[0] - r0[0]) or 1e-9)
            return tuple(p + (q - p) * t for p, q in zip(r0[1:], r1[1:]))
    return R[-1][1:]


def surface(rows, y, t, out=0.0):
    """the point (x, z) on a body's skin at height y and bearing t (radians: 0 toward +z, the figure's front; pi/2
    toward +x), `out` design units beyond it along the ray from the section's middle"""
    u, v, a, a2, b, b2, n = section_at(rows, y)
    sx, sz = math.sin(t), math.cos(t)
    A = a if sx >= 0 else a2; B = b if sz >= 0 else b2
    # the ray from (u, v) along (sx, sz) meets |x/A|^n + |z/B|^n = 1 at r
    r = (abs(sx / A) ** n + abs(sz / B) ** n) ** (-1.0 / n) if (A > 1e-9 and B > 1e-9) else 0.0
    return u + (r + out) * sx, v + (r + out) * sz


def folds(F, name, rows, specs, sides=6, n=2.0, about=None, **kw):
    """DRAPERY FOLDS laid on a body's skin (`rows` as Figure.body takes them): each spec (t0, y0, y1, r[, t1[, sink[,
    wave]]]) a ridge from height y0 up to y1, at bearing t0 (radians) at its foot and t1 at its head (a fold drawn
    across, a mantle's diagonal), r its round (design units) at the foot, thinning to a third at its head, standing
    r * (1 - sink) out of the skin (sink .5 by default: half in it), its line waving `wave` across. Every fold its own
    loft (`name k`); returns their names. A fold that runs more across than up is better a Figure.tube of its own."""
    out = []
    for k, sp in enumerate(specs):
        t0, y0, y1, r = sp[:4]
        t1 = sp[4] if len(sp) > 4 and sp[4] is not None else t0
        sink = sp[5] if len(sp) > 5 and sp[5] is not None else .5
        wave = sp[6] if len(sp) > 6 and sp[6] is not None else 0.0
        pts = []
        N = max(3, int(abs(y1 - y0) / .06) + 2)
        for j in range(N + 1):
            f = j / N
            y = y0 + (y1 - y0) * f
            rr = r * (1.0 - .66 * f)
            x, z = surface(rows, y, t0 + (t1 - t0) * f + wave * math.sin(math.pi * 2.2 * f + k), rr * (1 - 2 * sink))
            pts.append((x, y, z, rr))
        out.append(F.tube(f"{name} {k + 1}", pts, sides=sides, n=n, about=about if k == 0 else None, **kw))
    return out


def chain(F, name, pts, link=.012, wire=.0035, about=None, **kw):
    """A CHAIN laid along pts [(x, y, z), ...] (design units): oval links `link` long of round `wire`, every other one
    stood on its edge, as one sweep (`paths`): a fetter's chain, a broken one. Returns the name."""
    S = F.S; L, w = link * S, wire * S
    paths = []
    segs = list(zip(pts, pts[1:]))
    for (p, q) in segs:
        d = math.dist((p[0], p[2]), (q[0], q[2])) or 1e-9
        k = max(1, int(round(d / (link * .72))))
        for j in range(k):
            f = (j + .5) / k
            c = F.world(*(p[i] + (q[i] - p[i]) * f for i in range(3)))
            ex, ez = rot((q[0] - p[0]) / d, (q[2] - p[2]) / d, F.yaw)
            ring = []
            for m in range(8):
                a = 2 * math.pi * m / 8
                along, across = .5 * L * math.cos(a), .3 * L * math.sin(a)
                if (len(paths) % 2):                    # on its edge: the oval upright
                    ring.append([r4(c[0] + ex * along), r4(c[1] + w + .3 * L + across), r4(c[2] + ez * along)])
                else:                                   # lying flat
                    ring.append([r4(c[0] + ex * along - ez * across), r4(c[1] + w), r4(c[2] + ez * along + ex * across)])
            paths.append(ring)
    n_ = F.prefix + name
    F.add(n_, {"type": "sweep", "closed": True, "pitch": True, "step": r4(L / 3), "profile": [[r4(-w), r4(-w)], [r4(w), r4(-w)], [r4(w), r4(w)], [r4(-w), r4(w)]],
               "paths": paths, **kw}, about)
    F.names.append(n_)
    return n_
