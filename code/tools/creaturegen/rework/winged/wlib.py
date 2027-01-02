# wlib.py (2026-11-21): THE WINGED INSECTS' helpers on top of ../insects/insectlib.py (imported, never edited).
#
#   WBug          insectlib.Bug that saves WITHOUT touching assets/index.json (the caller indexes NEW.txt) and keeps its
#                 framing file (box + head, for wshot.py) in winged/views/
#   b.wingbones(id, at, deg, speed, phase, spread)   a left/right pair of WING BONES on the thorax whose flap is gated by
#                 the param "fly" (anim {when: "fly"}: still at rest, beating in the variant "flying"); `spread` [x, y, z]
#                 degrees (the left one's; the right mirrored) turns the wing out of its resting place while flying -- a
#                 bee's wing folded back over the abdomen swung out sideways before it beats
#   Plane(o, fwd, out, s)   a WING'S PLANE: 2D wing coordinates (x forward, y outward, in units of the wing's length
#                 s) -> 3D (body lengths); lift along its normal (up on the left wing)
#   b.sheet(id, plane, poly, color, bone, lift=0, ...)   any polygon of the plane as a FIN (a sharp sheet): split at its
#                 two farthest points into a root chain and a rim chain, so a spot, a band or a vein is one flat sheet
#   b.membrane(id, plane, outline, color, bone, ...)     a whole wing from its outline (the root a short segment at the
#                 plane's origin, the rim the outline from the leading edge round to the trailing edge)
#   BUTTERFLY WINGS IN THE GAME'S OWN TERMS: wing_profile(w) and paint(side, prof) port butterflies.js (the 2D
#   butterflies: assets/butterflies/*.json -- polar outlines and paintings in layers: band, gradient, veins, spots,
#   eye, fringe, dust) to POLYGONS, each laid as a thin sheet just above the wing in layer order: the 3D butterfly wears
#   the same painting as the flying one.
import sys, os, math, json, copy
HERE = os.path.dirname(os.path.abspath(__file__))
INS = os.path.join(HERE, "..", "insects")
sys.path.insert(0, INS)
from insectlib import *          # noqa (Bug, leg_spec, hull, vector helpers)
import insectlib
from beetles import six           # noqa (three left legs at once)

REPO = insectlib.REPO
WHERE = os.path.dirname(os.path.abspath(__file__))   # (not HERE: insectlib's star import overwrites that with its own folder)
DEG = math.pi / 180

class WBug(Bug):
    def save(self, index=False):
        d = self.build()
        path = REPO + f"assets/creatures/{self.dir}/{self.name}.json"
        insectlib.dump(path, d)
        os.makedirs(os.path.join("/home/martin/store/apps/multiverse/temp/views", os.path.basename(WHERE)), exist_ok=True)
        hc = self.head_at or self.at.get("head", [0, 0, 0])
        json.dump({"box": insectlib.rnd(self.box()), "head": insectlib.rnd([x * self.L for x in hc]), "headR": (self.head_r or .15) * self.L},
                  open(os.path.join("/home/martin/store/apps/multiverse/temp/views", os.path.basename(WHERE), self.name + ".json"), "w"))
        print("wrote", path, len(self.shapes), "shapes,", len(self.parts), "bones")
        return path

    def wingbones(self, id, at, deg=50, speed=6.0, phase=0.0, spread=None, parent="body"):
        """a left wing bone at `at` and its right twin; flapping (about the body's axis) only with the param fly"""
        for side in (1, -1):
            bid = id + ("L" if side > 0 else "R")
            p = {"id": bid, "parent": parent, "shape": "sphere", "size": {"r": .01}, "bone": True,
                 "pos": sub([at[0], at[1], at[2] * side], self.at[parent]), "color": "@body",
                 "anim": {"when": "fly", "v": {"axis": "x", "deg": -deg * side, "speed": speed, "phase": phase}}}
            if spread:
                p["rot"] = {"when": "fly", "v": [spread[0] * side, spread[1] * side, spread[2]]}
            self.parts.append(p); self.at[bid] = [at[0], at[1], at[2] * side]

    # ---- sheets ------------------------------------------------------------------------------------------------------
    def sheet(self, id, plane, poly, color, bone, lift=0.0, thick=.0006, n=20, across=3, mirror=True, **kw):
        P = [plane.at(p, lift) for p in dedup2(poly)]
        if len(P) < 3: return None
        i0, i1 = farthest(P)
        m = len(P)
        a = [P[(i0 + k) % m] for k in range(((i1 - i0) % m) + 1)]          # i0 -> i1
        b = [P[(i1 + k) % m] for k in range(((i0 - i1) % m) + 1)]          # i1 -> i0
        # (the root: the chain with more points is the rim; the root runs root[0] .. root[-1], the rim from root[0] round)
        root, rim = (a, b) if len(a) <= len(b) else (b, a)
        # rim must run from root[0] round to root[-1]: root a: i0..i1, rim b: i1..i0 -> reverse root
        root = root[::-1]
        edge = rim[1:-1] if len(rim) > 2 else [lerp(rim[0], rim[-1], .5)]
        q = self.S(id, "fin", root=root, edge=edge, color=color, bone=bone, thick=thick, slope=2.0, mirror=mirror, n=n, across=across, **kw)
        return q

    def membrane(self, id, plane, outline, color, bone, root=None, thick=.003, n=48, across=6, **kw):
        """a whole wing: outline (2D) from the leading edge's tip round to the trailing edge's end; root (2D, 2 points)
        default a short segment at the plane's origin"""
        R = root or [[.03, .02], [-.03, .02]]
        q = self.S(id, "fin", root=[plane.at(p) for p in R], edge=[plane.at(p) for p in outline], color=color, bone=bone,
                   thick=thick, slope=.8, mirror=True, n=n, across=across, **kw)
        return q

def dedup2(poly, eps=1e-5):
    out = []
    for p in poly:
        if out and math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) < eps: continue
        out.append(list(p))
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < eps: out.pop()
    return out

def farthest(P):
    best, bi = -1, (0, 1)
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            d = norm(sub(P[i], P[j]))
            if d > best: best, bi = d, (i, j)
    return bi

class Plane:
    """2D wing coordinates (x forward, y outward; units: s body lengths) -> 3D body lengths; lift along the normal"""
    def __init__(self, o, fwd, out, s):
        self.o, self.s = list(o), s
        self.f = nrm(fwd)
        u = sub(out, mul(self.f, dot(out, self.f)))
        self.u = nrm(u)
        self.n = nrm(cross(self.u, self.f))
    def at(self, p, lift=0.0):
        return add(add(add(self.o, self.f, p[0] * self.s), self.u, p[1] * self.s), self.n, lift)

def tilt(v, axis, deg): return rot_axis(v, axis, deg)

# ---- shapes in 2D --------------------------------------------------------------------------------------------------
def ellipse(c, rx, ry, n=16, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    return [[c[0] + rx * math.cos(2 * math.pi * k / n) * ca - ry * math.sin(2 * math.pi * k / n) * sa,
             c[1] + rx * math.cos(2 * math.pi * k / n) * sa + ry * math.sin(2 * math.pi * k / n) * ca] for k in range(n)]

def catmull(pts, n):
    """a smooth closed-or-open curve through pts (open), n samples a span"""
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append([.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)])
    out.append(list(pts[-1]))
    return out

# ---- butterflies.js, ported: the outline -----------------------------------------------------------------------------
class Prof:
    def __init__(self, w):
        self.w = w
        self.frm, self.to = w.get("from", 70), w.get("to", 160)
        self.pts = sorted(w.get("R", [[self.frm, 1], [self.to, .5]]))
        self.veins = max(2, w.get("veins", 8))
        self.sc, self.tl = w.get("scallop"), w.get("tail")
        self.veinA = [(k + 1) / self.veins for k in range(self.veins - 1)]
    def cr(self, phi):
        P = self.pts; n = len(P)
        if phi <= P[0][0]: return P[0][1]
        if phi >= P[-1][0]: return P[-1][1]
        i = 0
        while i < n - 2 and phi > P[i + 1][0]: i += 1
        p0, p1, p2, p3 = P[max(0, i - 1)][1], P[i][1], P[i + 1][1], P[min(n - 1, i + 2)][1]
        t = (phi - P[i][0]) / (P[i + 1][0] - P[i][0])
        return .5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    def aOf(self, phi): return (phi - self.frm) / (self.to - self.frm)
    def R0(self, phi):
        r = self.cr(phi)
        if self.sc and self.sc.get("amp"): r *= 1 - self.sc["amp"] * math.sin(math.pi * self.sc.get("n", self.veins) * self.aOf(phi)) ** 2
        return r
    def tailAt(self, phi):
        tl = self.tl
        if not tl: return 0
        x = (phi - tl["at"]) / tl.get("width", 5)
        return tl["length"] * (1 - abs(x) ** tl.get("round", 3)) ** .5 if abs(x) < 1 else 0
    def R(self, phi): return self.R0(phi) + self.tailAt(phi)
    def xy(self, phi, r): return [r * math.cos(phi * DEG), r * math.sin(phi * DEG)]
    def at(self, a, t):
        phi = self.frm + (self.to - self.frm) * a
        return self.xy(phi, t * self.R0(phi))
    def outline(self, n=64):
        """the rim from the costa's tip round to the inner margin's end (phi from -> to), tails included"""
        phis = [self.frm + (self.to - self.frm) * i / n for i in range(n + 1)]
        if self.tl:   # (the tail sampled densely)
            phis += [self.tl["at"] + self.tl.get("width", 5) * (k / 6 - 1) for k in range(13)]
            phis = sorted(set(round(p, 4) for p in phis if self.frm <= p <= self.to))
        return [self.xy(p, self.R(p)) for p in phis]

def resolve_species(d, shapes):
    base = shapes.get(d.get("shape"), {})
    def merge(a, b):
        if not isinstance(a, dict) or not isinstance(b, dict): return a if b is None else b
        o = dict(a)
        for k, v in b.items(): o[k] = merge(a.get(k), v)
        return o
    return merge(base.get("fore", {}), d.get("fore", {})), merge(base.get("hind", {}), d.get("hind", {})), d.get("hindRoot", base.get("hindRoot", [-.04, 0]))

def load_butterfly(name):
    sh = json.load(open(REPO + "assets/butterflies/shapes.json"))["shapes"]
    d = json.load(open(REPO + f"assets/butterflies/{name}.json"))
    return d, sh

def hexrgb(c): v = int(c[1:], 16); return [(v >> 16) & 255, (v >> 8) & 255, v & 255]
def rgbhex(c): return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(x)))) for x in c)
def mixhex(a, b, f): A, B = hexrgb(a), hexrgb(b); return rgbhex([A[i] + (B[i] - A[i]) * f for i in range(3)])

# ---- butterflies.js, ported: a side's painting as polygons, in layer order ----------------------------------------------
def paint(side, prof, tail_colour=None, dense=40, skip=()):
    """[(poly2d, colour)] over the ground (returned too): what paintWing paints per texel, as flat shapes"""
    ground = side.get("ground", "#c8b090")
    out = []
    span = prof.to - prof.frm
    def clampR(p):   # pulled inside the outline (a spot at the margin)
        r = math.hypot(*p)
        if r < 1e-9: return p
        phi = math.degrees(math.atan2(p[1], p[0]))
        if phi < prof.frm - 60: phi += 360   # (past 180 -- a hindwing's inner corner -- atan2 wraps to the negatives)
        phi = min(max(phi, prof.frm + .3), prof.to - .3)
        R = prof.R(phi) * .985
        if r > R: return prof.xy(phi, R)
        return prof.xy(phi, r)
    def band(a0, a1, t0f, t1f, col):
        a0, a1 = max(0., a0), min(1., a1)
        if a1 <= a0: return
        n = max(6, int(dense * (a1 - a0)) + 2)
        A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        outer, inner = [], []
        for a in A:
            phi = prof.frm + span * min(max(a, .003), .997)
            R0 = prof.R0(phi); Rm = prof.R(phi) * .99 / R0
            t1 = min(t1f(a), Rm); t0 = max(.035, min(t0f(a), t1 - .005))
            outer.append(prof.xy(phi, t1 * R0)); inner.append(prof.xy(phi, t0 * R0))
        out.append((outer + inner[::-1], col))
    cellA = lambda k: (k + .5) / prof.veins
    for li, l in enumerate(side.get("layers", [])):
        if li in skip: continue
        ty = l["type"]
        col = l.get("color")
        aa = l.get("a", [0, 1])
        if l.get("alpha") is not None and col: col = mixhex(ground, col, l["alpha"])
        if ty == "band":
            sl = l.get("slope", 0); wv = l.get("wave")
            sh = lambda a, sl=sl, wv=wv: sl * a + (wv["amp"] * math.sin(2 * math.pi * wv.get("n", 6) * a) if wv else 0)
            if l["t"][0] <= 0 and aa == [0, 1] and l["t"][1] >= 1 and not sl and not wv:
                ground = col; continue
            band(aa[0], aa[1], lambda a, sh=sh: l["t"][0] + sh(a), lambda a, sh=sh: l["t"][1] + sh(a), col)
        elif ty == "gradient":
            t0, t1 = l["t"]; c0, c1 = l["color"], l["to"]
            steps = 4
            for k in range(steps):
                f = (k + .5) / steps
                cc = mixhex(c0, c1, f)
                if l.get("fade"): cc = mixhex(cc, ground, f)
                band(aa[0], aa[1], lambda a, k=k: t0 + (t1 - t0) * k / steps if k else -1, lambda a, k=k: t0 + (t1 - t0) * (k + 1) / steps, cc)
        elif ty == "veins":
            tr = l.get("t", [.15, 1.2]); wv = l.get("width", .012) / 2
            for va in prof.veinA:
                if not (aa[0] <= va <= aa[1]): continue
                phi = prof.frm + span * va
                r0, r1 = max(tr[0], .06) * prof.R0(phi), min(tr[1], 1.0) * prof.R0(phi) * .995
                d = [math.cos(phi * DEG), math.sin(phi * DEG)]; nn = [-d[1], d[0]]
                out.append(([[d[0] * r0 + nn[0] * wv * .6, d[1] * r0 + nn[1] * wv * .6], [d[0] * r1 + nn[0] * wv, d[1] * r1 + nn[1] * wv],
                             [d[0] * r1 - nn[0] * wv, d[1] * r1 - nn[1] * wv], [d[0] * r0 - nn[0] * wv * .6, d[1] * r0 - nn[1] * wv * .6]], col))
        elif ty in ("spots", "eye"):
            cells = l.get("cells", [l["cell"]] if "cell" in l else None)
            if cells is not None: As = [cellA(k) for k in cells]
            elif l.get("n"): As = [(aa[0] + (aa[1] - aa[0]) * (q + .5) / l["n"]) if "a" in l else (q + .5) / l["n"] for q in range(l["n"])]
            else: As = [l.get("at", .5)]
            for ac in As:
                tt = l.get("t", .8) + l.get("slope", 0) * ac
                c = prof.at(ac, tt); rad = l.get("r", .04)
                ph = math.atan2(c[1], c[0]); asp = l.get("aspect", 1)
                if ty == "eye":
                    rings = l["rings"]; nR = len(rings)
                    for q, rc in enumerate(rings):
                        rr = rad * (1 - q / (nR + 1))
                        out.append(([clampR(p) for p in ellipse(c, rr * asp, rr, 24, ph)], rc))
                    if l.get("pupil"):
                        rp = rad * l.get("pupilR", .35); out.append((ellipse(c, rp * asp, rp, 16, ph), l["pupil"]))
                    if l.get("glint"):
                        rg = rad * .12
                        g = [c[0] - rad * .16, c[1] + rad * .16]
                        out.append((ellipse(g, rg, rg, 10), l["glint"]))
                elif l.get("shape") == "lunule":
                    d = [math.cos(ph), math.sin(ph)]
                    ic = [c[0] - d[0] * rad * .55, c[1] - d[1] * rad * .55]; ir = rad * .9
                    O = ellipse(c, rad, rad, 32, ph)
                    keep = [p for p in O if math.hypot(p[0] - ic[0], p[1] - ic[1]) > ir]
                    # (the crescent: the outer arc beyond the inner disc, then the inner disc's arc back)
                    if len(keep) >= 3:
                        # order the kept outer arc contiguously, starting after the gap
                        idx = [i for i, p in enumerate(O) if math.hypot(p[0] - ic[0], p[1] - ic[1]) > ir]
                        st = next(i for i in idx if (i - 1) % len(O) not in idx)
                        arc = [O[(st + k) % len(O)] for k in range(len(idx))]
                        I = ellipse(ic, ir, ir, 48, ph)
                        inn = [p for p in I if math.hypot(p[0] - c[0], p[1] - c[1]) < rad]
                        iidx = [i for i, p in enumerate(I) if math.hypot(p[0] - c[0], p[1] - c[1]) < rad]
                        if iidx:
                            st2 = next(i for i in iidx if (i - 1) % len(I) not in iidx)
                            inn = [I[(st2 + k) % len(I)] for k in range(len(iidx))]
                            # the inner arc must run from the outer arc's end back to its start
                            if math.hypot(inn[0][0] - arc[-1][0], inn[0][1] - arc[-1][1]) > math.hypot(inn[-1][0] - arc[-1][0], inn[-1][1] - arc[-1][1]): inn = inn[::-1]
                        out.append(([clampR(p) for p in arc + inn], col))
                else:
                    out.append(([clampR(p) for p in ellipse(c, rad * asp, rad, 16, ph)], col))
        elif ty == "dust":
            cs = [hexrgb(x) for x in l["colors"]]; mean = rgbhex([sum(c[i] for c in cs) / len(cs) for i in range(3)])
            tr = l.get("t", [0, 1.2]); am = l.get("amount", .6) * .55
            if tr[0] <= 0 and tr[1] >= 1: ground = mixhex(ground, mean, am)
            else: band(aa[0], aa[1], lambda a: tr[0], lambda a: tr[1], mixhex(ground, mean, am))
        elif ty == "fringe":
            fw = l.get("width", .035)
            band(0, 1, lambda a: 1 - fw, lambda a: 2.0, col)
            if l.get("alt"):
                for va in prof.veinA:
                    ch = l.get("chequer", .025)
                    band(va - ch, va + ch, lambda a: 1 - fw, lambda a: 2.0, l["alt"])
    if tail_colour and prof.tl:   # (the tail beyond the margin)
        tl = prof.tl; w = tl.get("width", 5)
        phis = [tl["at"] - w + 2 * w * k / 12 for k in range(13)]
        outer = [prof.xy(p, prof.R(p) * .99) for p in phis]
        inner = [prof.xy(p, prof.R0(p) * .97) for p in phis[::-1]]
        out.append((outer + inner, tail_colour))
    return ground, out

def strip(pts, w0, w1=None):
    """a vein: a polyline (2D) as a thin polygon, w0 wide at its start tapering to w1"""
    w1 = w0 if w1 is None else w1
    n = len(pts); L, R = [], []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; c = pts[min(n - 1, i + 1)]
        d = [c[0] - a[0], c[1] - a[1]]; l = math.hypot(*d) or 1; nn = [-d[1] / l, d[0] / l]
        w = (w0 + (w1 - w0) * i / max(1, n - 1)) / 2
        L.append([p[0] + nn[0] * w, p[1] + nn[1] * w]); R.append([p[0] - nn[0] * w, p[1] - nn[1] * w])
    return L + R[::-1]

def smooth_outline(ctrl, n=6):
    """a wing's rim from control points (2D), smoothed (Catmull-Rom through them)"""
    return catmull(ctrl, n)

def lay_hairs(b, pts_dirs, ln, r, color_of, bone_of, id="fuzz"):
    """fur on a fuzzy body: (point, outward dir) pairs -> short strands, each coloured by where it grows"""
    for i, (p, d) in enumerate(pts_dirs):
        b.horn(f"{id}{i}", [add(p, d, -r * 2) + [r], p + [r], add(p, d, ln * .55) + [r * .6], add(add(p, d, ln), [0, -.15, 0], ln * .15) + [0]],
               color_of(p), bone=bone_of(p), mirror=True, sides=3)

def ell_dirs(c, r, n_ring, rings, x0=-1, x1=1, top=(0, 175)):
    """points spread over an ellipsoid's left half: (point, normal)"""
    out = []
    for i in range(rings):
        u = x0 + (x1 - x0) * (i + .5) / rings
        for j in range(n_ring):
            a = math.radians(top[0] + (top[1] - top[0]) * (j + .5 * (i % 2)) / n_ring)
            s = math.sqrt(max(0, 1 - u * u))
            p = [c[0] + r[0] * u, c[1] + r[1] * s * math.cos(a), c[2] + r[2] * s * math.sin(a)]
            nn = nrm([u / r[0], s * math.cos(a) / r[1], s * math.sin(a) / r[2]])
            out.append((p, nn))
    return out

def clear_wing(b, id, plane, ctrl, color, bone, veins=(), vein_col=None, vw=.012, rim=.012, thick=.002, stig=None, n=40, chord=1.0, vscale=1.0):
    """a membranous wing (a bee's, a fly's): its rim smoothed through ctrl (2D, y the span from the root, x the chord:
    + the leading edge), the rim dark (`rim` x the wing's length), veins laid on it as thin strips, a stigma"""
    # (chord < 1: the wing narrower than drawn; vscale: the veins bolder -- on a pale opaque sheet they carry the "glass")
    if chord != 1:
        ctrl = [[p[0] * chord, p[1]] for p in ctrl]
        veins = [((([[q[0] * chord, q[1]] for q in v[0]]), v[1]) if isinstance(v, tuple) else [[q[0] * chord, q[1]] for q in v]) for v in veins]
        if stig: stig = ([stig[0][0] * chord, stig[0][1]],) + tuple(stig[1:])
    ol = smooth_outline(ctrl, 5)
    q = b.membrane(id, plane, ol, color, bone, root=[[.035, .0], [-.035, .0]], thick=thick, n=n, across=5)
    if vein_col: q["rim"] = rim * plane.s; q["rimColor"] = vein_col
    for i, v in enumerate(veins):
        w0 = (v[1] if isinstance(v, tuple) else vw) * vscale
        pts = v[0] if isinstance(v, tuple) else v
        b.sheet(f"{id}V{i}", plane, strip(catmull(pts, 4) if len(pts) > 2 else pts, w0, w0 * .7), vein_col, bone, lift=thick * .7 + .0004)
    if stig:
        b.sheet(f"{id}Stig", plane, ellipse(stig[0], stig[1], stig[2], 10, stig[3] if len(stig) > 3 else 0), stig[4] if len(stig) > 4 else vein_col, bone, lift=thick * .7 + .0008)
    return q

def flipx(pts): return [[-p[0], p[1]] + list(p[2:]) for p in pts]
def flip_veins(vs): return [((flipx(v[0]), v[1]) if isinstance(v, tuple) else flipx(v)) for v in vs]

def bulk_femur(b, i, spec, radii, color, aspect=1.4, tip=None, tipAt=.85, id="femurBulk"):
    """a jumper's thick hind femur: a horn along hip -> knee with its own radius profile [(t, r)], flattened sideways"""
    H, K = spec["hip"], spec["knee"]
    d = nrm(sub(K, H)); up = nrm(sub([0, 1, 0], mul(d, d[1])))
    pts = [lerp(H, K, t) + [r] for t, r in radii]
    pts.append(add(K, d, radii[-1][1] * .8) + [0])
    q = b.horn(f"{id}{i}L", pts, color, bone=f"femur{i}L", mirror=True, sides=10, aspect=aspect, up=up)
    if tip: q["tip"] = tip; q["tipAt"] = tipAt
    return q
