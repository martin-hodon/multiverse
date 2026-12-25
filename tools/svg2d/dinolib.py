"""dinolib.py -- shared anatomy for dinosaurs and other prehistoric reptiles (animals/dinosaurs/<id>), in THE LOOK of
core.py: side view facing right, flat fills, outlines in the fill's own dark, patterns clipped to the body.

Modern postures: theropods with the back level and the tail held straight out behind as a counterweight (never
dragging), sauropods with columnar legs and each kind's own neck carriage, ornithischians on hoofed toes.

  spine_d(joints, k=3)                   the outline of a tube through [(x, y, w)] (a last w of 0 ends in a point):
                                         tail + body + neck as one shape
  body(p, joints, col, belly=, k=)       draw it; the belly band (pale underside) clipped inside; returns the path
  back_marks(p, d, joints, col, ...)     stripes / bands across the back, clipped to the body
  blotch_marks(p, d, pts, col, r)        irregular patches clipped to the body
  scale_marks(p, d, pts, col)            a few scale arcs clipped to the body (not a full texture)
  hind(p, hip, ball_x, T, col, ...)      a bird-like (theropod / ornithopod) hind leg: thigh, forward knee, back-set ankle,
                                         toes on the ground (foot='bird' claws or 'hoof' blunt toes)
  pillar(p, top, fx, w, col)             a sauropod's / ceratopsian's column leg with a round flat foot and nails
  sprawl(p, top, fx, w, col, front)      a sprawling reptile leg (elbow / knee out, then down), splayed toes
  arm(p, sh, L, w, col, ...)             a forelimb with its hand and claws (small, long, or on the ground)
  Head(p, base, L, rot, col, pts)        a head from points in its own frame (u along it 0..1, v down, both x L);
                                         .at(u, v) -> picture point; .eye / .nostril / .mouth / .teeth
  plates / spikes / sail / horn / fringe_tufts / quills / wing_fan / tail_fan / fuzz   the field marks
"""
import math, random
from core import GROUND, smooth, shade, outline, mix, leaf_d, ellipse_d, limb_d, f
from quadlib import chain_d, resample, restroke, rsmooth, oval, dot, _round

G = GROUND
CLAW = "#3a3028"
TOOTH = "#f4efe0"


# ---- the body -------------------------------------------------------------------------------------------------------------
def spine_pts(joints, k=3):
    """resample a spine [(x, y, w)]: k points per segment along the smooth curve, the widths interpolated"""
    P = resample([(j[0], j[1]) for j in joints], k)
    out = []
    n = len(joints) - 1
    for i, (x, y) in enumerate(P):
        s = min(i / k, n)
        a = min(int(s), n - 1)
        t = s - a
        out.append((x, y, joints[a][2] + (joints[a + 1][2] - joints[a][2]) * t))
    return out


def spine_d(joints, k=2, cap0=True, cap1=True):
    J = spine_pts(joints, k)
    return chain_d(J, cap0=cap0, cap1=cap1)


def body(p, joints, col, belly=None, k=2, bk=.34, bw=.5, line=True, after=None):
    """tail, body and neck as one tube; belly: the pale underside band (bk: how far below the spine, bw: its width,
    both in body widths), drawn clipped inside; after(d): more drawn inside the clip (marks) before the outline is
    drawn again. The outline is one def used for the fill, the clip and the outline."""
    d = spine_d(joints, k)
    if not (belly or after):
        p.path(d, col, line); return d
    p._id += 1; pid = "b%d" % p._id
    p.defs.append('<path id="%s" d="%s"/>' % (pid, d))
    p._id += 1; cid = "c%d" % p._id
    p.defs.append('<clipPath id="%s"><use href="#%s"/></clipPath>' % (cid, pid))
    p.raw('<use href="#%s" fill="%s"/>' % (pid, col))
    p._dino_clip = cid
    p.raw('<g clip-path="url(#%s)">' % cid)
    if belly:
        J = spine_pts(joints, k)
        p.path(chain_d([(x, y + w * bk, max(w * bw, .5)) for x, y, w in J]), belly, line=False)
    if after: after(d)
    p.raw("</g>")
    if line: p.raw('<use href="#%s" fill="none" stroke="%s" stroke-width="3" stroke-linejoin="round"/>' % (pid, outline(col)))
    return d


def _normals(J):
    out = []
    for i, (x, y, w) in enumerate(J):
        a, b = J[max(0, i - 1)], J[min(len(J) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = dy / L, -dx / L          # the left of travel (tail -> head): the top side
        out.append((x, y, w, nx, ny))
    return out


def back_marks(p, joints, col, every=2, depth=.55, w=5, k=3, i0=1, i1=-1, taper=.5):
    """bands across the back from the top edge down `depth` of the body's width (call inside the body's clip)"""
    J = _normals(spine_pts(joints, k))[i0:i1]
    for i in range(0, len(J), every):
        x, y, ww, nx, ny = J[i]
        tx, ty = x + nx * ww * .55, y + ny * ww * .55
        ex, ey = x + nx * ww * (.5 - depth), y + ny * ww * (.5 - depth)
        p.path(_round(limb_d((tx, ty), (ex, ey), w, w * taper)), col, line=False)


def blotch_marks(p, pts, col, r=6, seed=1):
    """irregular patches (call inside a clip)"""
    rng = random.Random(seed)
    for x, y in pts:
        q = [(x + math.cos(a) * r * rng.uniform(.7, 1.2) * 1.3, y + math.sin(a) * r * rng.uniform(.7, 1.1)) for a in
             [i * math.pi / 3 + rng.uniform(-.2, .2) for i in range(6)]]
        p.path(rsmooth(q), col, line=False)


def scale_marks(p, pts, col, r=3.5, width=1.4):
    """a few scale arcs (call inside a clip): rows of little cups"""
    p.stroke(" ".join("M%d,%d a%s,%s 0 0 0 %s,0" % (x - r, y, f(r), f(r), f(2 * r)) for x, y in pts), col, width)


def fuzz(p, d, col, w=7, dash="2 2.6"):
    """a fuzzy (protofeather / pycnofibre) rim: the outline drawn as a dashed fringe, under the body (draw first)"""
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s"/>' % (d, outline(col), f(w + 2.5), dash))
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s"/>' % (d, col, f(w), dash))


# ---- legs and arms -------------------------------------------------------------------------------------------------------
def toes(p, x, col, n=3, L=14, w=5, kind="bird", y=G, up=0):
    """toes forward from the ball of the foot at (x, y): bird (claws), hoof (blunt), sprawl (splayed)"""
    oc = outline(col)
    out = []
    for i in range(n):
        a = math.radians({1: [0], 2: [-6, 8], 3: [-14, 0, 12], 4: [-28, -10, 8, 24], 5: [-40, -20, 0, 20, 40]}[n][i] + up)
        LL = L * (1 if i == n // 2 else .82)
        tx, ty = x + LL * math.cos(a) * (1 if kind != "sprawl" else .9), y - 2 + LL * math.sin(a) * .35
        ty = min(ty, y)
        out.append((tx, ty))
        if kind == "hoof":
            p.path(_round(smooth([(x - 2, y - w * .8), (tx - w * .3, ty - w * .9), (tx + w * .4, ty - w * .2), (tx + w * .2, y, 0), (x - 2, y, 0)])), col, oc, 2.2)
        else:
            p.path(_round(leaf_d((x - 2, y - w * .4), (tx, ty), w, round_=.25)), col, oc, 2.2)
            if kind in ("bird", "sprawl"):
                p.path(_round(smooth([(tx - 1, ty - w * .45), (tx + w * .9, ty + .5, 0), (tx - 1, ty + w * .2)])), CLAW, outline(CLAW), 1.4)
    return out


def merged(p, d, col):
    """a near limb drawn over the body: its fill again, without outline, clipped to the body -- the limb's outline
    inside the body vanishes and the thigh / shoulder flows into the body's outline"""
    cid = getattr(p, "_dino_clip", None)
    if cid: p.raw('<path d="%s" fill="%s" stroke="%s" stroke-width="3.6" clip-path="url(#%s)"/>' % (d, col, col, cid))


def hind(p, hip, ball_x, T, col, foot="bird", toe=None, n=3, muscle=True, knee=(.24, .46), ankle=.24, lift=0, merge=True):
    """a bird-like hind leg from the hip (x, y) to the ground at ball_x: T the thigh's width (one outline: the thigh's
    drumstick, the forward knee, the shin, the raised ankle, the foot). knee: (forward, down) of the leg's height;
    ankle: its height off the ground; lift: the foot raised (a stride); merge: the thigh flows into the body above"""
    x, y = hip
    H = G - lift - y
    kx, ky = x + H * knee[0], y + H * knee[1]
    ax, ay = ball_x - H * .12, G - lift - H * ankle
    bx, by = ball_x, G - lift - T * .16
    J = [(x - T * .1, y - T * .1, T * 1.05), ((x + kx) / 2 - T * .05, (y + ky) / 2, T * (.88 if muscle else .75)), (kx, ky, T * .48),
         (ax, ay, T * .3), (bx, by, T * .26)]
    d = chain_d(J)
    p.path(d, col)
    if merge: merged(p, d, col)
    toes(p, bx, col, n, toe or T * .8, T * .24, foot, y=G - lift)


def fore(p, sh, fx, w, col, thumb=False, merge=True):
    """a slender walking forelimb (hadrosaurs, iguanodonts): shoulder, elbow a little back, the wrist bent forward, and a
    small hoof-like hand of three middle fingers on the ground at fx; thumb: Iguanodon's conical thumb spike"""
    x, y = sh
    H = G - y
    J = [(x, y, w * 1.1), (x - H * .06, y + H * .45, w * .7), (fx - w * .6, G - H * .14, w * .55), (fx + w * .3, G - w * .3, w * .5)]
    d = chain_d(J)
    p.path(d, col)
    if merge: merged(p, d, col)
    p.path(_round(smooth([(fx - w * .5, G - w * .7), (fx + w * .9, G - w * .5), (fx + w * 1.3, G, 0), (fx - w * .4, G, 0)])), shade(col, -.25), True, 2)
    if thumb:
        bx, by = fx - w * .6, G - H * .14
        p.path(_round(smooth([(bx - w * .2, by + w * .2), (bx + w * .5, by - w * .3), (bx + w * 1.0, by - w * 1.5, 0), (bx + w * .2, by - w * .5)])),
               "#ddd0aa", True, 2)


def pillar(p, top, fx, w, col, nails=3, knee=0.0, foot=1.0):
    """a column leg (sauropod, ceratopsian, stegosaur): top (x, y) down to a flat, slightly spread foot at x = fx;
    knee bends it forward; toenails as pale marks"""
    x, y = top
    my = (y + G) / 2
    fw = w * .95 * foot
    J = [(x, y, w), (x + (fx - x) * .5 + knee, my, w * .8), (fx, G - w * .55, w * .72), (fx + 2, G - 3, fw)]
    p.path(chain_d(J, cap1=False), col)
    if nails:
        p.stroke(" ".join("M%d,%d l%s,0" % (fx + 2 + fw * (.02 + .17 * i), G - 4, f(fw * .1)) for i in range(nails)), mix(col, "#f0e8d0", .5), 2.4)


def sprawl(p, top, fx, w, col, front=True, out=10):
    """a sprawling leg (croc, dimetrodon): out sideways from the body, the elbow / knee low, then down to splayed toes"""
    x, y = top
    ex = x + (out if front else -out)
    ey = y + (G - y) * .45
    p.path(chain_d([(x, y, w), (ex, ey, w * .72), (fx, G - w * .3, w * .55)]), col)
    toes(p, fx - 2, col, 3, w * .9, w * .3, "plain")


def arm(p, sh, L, w, col, elbow=(.12, .5), hand=(.55, .28), claws=3, claw_len=None, kind="hand", spread=1.0):
    """a forelimb from the shoulder: upper arm down-back (elbow), forearm forward (hand) -- in L units; claws on the fingers.
    kind 'hand' (claws hooked), 'hoof' (a walking hand: blunt), 'none'"""
    x, y = sh
    ex, ey = x + L * elbow[0], y + L * elbow[1]
    hx, hy = ex + L * hand[0], ey + L * hand[1]
    p.path(chain_d([(x, y, w), (ex, ey, w * .7), (hx, hy, w * .5)]), col)
    cl = claw_len or w * .9
    if kind == "hand":
        for i in range(claws):
            a = math.radians(30 + (i - (claws - 1) / 2) * 26 * spread)
            bx, by = hx + w * .15 * math.cos(a), hy + w * .15 * math.sin(a)
            tx, ty = bx + cl * math.cos(a), by + cl * math.sin(a)
            p.path(_round(smooth([(bx - 1.5, by - 1.5), (tx + 2, ty + 2, 0), (bx + 1.2, by + 1.8), ])), CLAW, outline(CLAW), 1.4)
    return (ex, ey), (hx, hy)


# ---- the head ---------------------------------------------------------------------------------------------------------------
class Head:
    """a head drawn from points in its own frame: u from the back of the skull (0) to the snout tip (1), v downward,
    both in units of L; rot: degrees, + turns the snout down"""
    def __init__(self, p, base, L, rot, col, pts=None, line=True):
        self.p, self.base, self.L, self.col = p, base, L, col
        a = math.radians(rot)
        self.c, self.s = math.cos(a), math.sin(a)
        self.d = None
        if pts: self.d = p.path(rsmooth([self.at(*q[:2]) + tuple(q[2:]) for q in pts]), col, line)

    def at(self, u, v):
        x, y = u * self.L, v * self.L
        return (self.base[0] + x * self.c - y * self.s, self.base[1] + x * self.s + y * self.c)

    def shape(self, pts, col, line=True, width=3.0):
        return self.p.path(rsmooth([self.at(*q[:2]) + tuple(q[2:]) for q in pts]), col, line, width)

    def line(self, pts, col, w=2.0):
        P = [self.at(*q) for q in pts]
        self.p.stroke("M" + " ".join("%d,%d" % q for q in P), col, w)

    def curve(self, pts, col, w=2.0):
        P = [self.at(*q) for q in pts]
        self.p.stroke(rsmooth(P, closed=False), col, w)

    def eye(self, u, v, r=None, ring=None, iris="#1d1a18"):
        x, y = self.at(u, v)
        self.p.eye(x, y, r or self.L * .05, iris=iris, ring=ring)

    def nostril(self, u, v, r=None):
        x, y = self.at(u, v)
        rr = r or self.L * .025
        oval(self.p, x, y, rr * 1.4, rr, outline(self.col), line=False)

    def teeth(self, u0, u1, v, n, h=None, col=TOOTH, up=False):
        """a row of small teeth along the mouth line from u0 to u1 at v"""
        h = h or self.L * .045
        d = []
        for i in range(n):
            u = u0 + (u1 - u0) * (i + .5) / n
            w = (u1 - u0) / n * .45
            a, b, c = self.at(u - w, v), self.at(u, v + (-h if up else h) / self.L), self.at(u + w, v)
            d.append("M%d,%d L%d,%d L%d,%d Z" % (a + b + c))
        self.p.path(" ".join(d), col, outline(col) if False else "#5a4a3a", 1.0)

    def clip(self):
        return self.p.clip(self.d)


def feathers(p, list_, w, col, width=2.2, round_=.55):
    """leaves / feathers [(base, tip)], each w wide, stamped from shared defs (one per width-to-length ratio, unit
    length 20) in one group: many feathers cost little"""
    if not list_: return
    cache = p.__dict__.setdefault("_dino_refs", {})
    Ls = [math.hypot(t[0] - b[0], t[1] - b[1]) or 1 for b, t in list_]
    sc = sum(Ls) / len(Ls) / 20
    out = []
    for (b, t), L in zip(list_, Ls):
        key = (round(w * 40 / L) / 2, round_)
        if key not in cache:
            p._id += 1; cache[key] = "f%d" % p._id
            p.defs.append('<path id="%s" d="%s"/>' % (cache[key], _round(leaf_d((0, 0), (20, 0), key[0], round_=round_))))
        a = math.degrees(math.atan2(t[1] - b[1], t[0] - b[0]))
        out.append('<use href="#%s" transform="translate(%d %d) rotate(%d) scale(%s)"/>' % (cache[key], b[0], b[1], a, "%.2g" % (L / 20)))
    p.raw('<g fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round">%s</g>' % (col, outline(col), f(width / sc), "".join(out)))


# ---- field marks ---------------------------------------------------------------------------------------------------------------
def plates(p, places, col, line=True, k=.62):
    """bony plates standing on the back: places [(x, y, h, w, lean)] (lean: degrees the tip leans back)"""
    for x, y, h, w, lean in places:
        a = math.radians(lean)
        tx, ty = x - h * math.sin(a), y - h * math.cos(a)
        p.path(_round(leaf_d((x, y + 4), (tx, ty), w, round_=.45)), col, line)


def spikes(p, list_, col, line=True, width=3.0):
    """pointed spikes / horns: [(base, tip, w)] (a leaf from base to tip, sharp at the tip)"""
    for b, t, w in list_:
        p.path(_round(leaf_d(b, t, w, round_=.2)), col, line, width)


def horn(p, pts, w0, col, w1=0, line=True):
    """a horn along a curve, tapering to a point"""
    J = []
    P = resample(pts, 3)
    for i, (x, y) in enumerate(P):
        J.append((x, y, w0 + (w1 - w0) * i / (len(P) - 1)))
    J[-1] = (J[-1][0], J[-1][1], 0)
    return p.path(chain_d(J), col, line)


def sail(p, bases, tips, col, spine_col=None, line=True, ribs=True, cross=False):
    """a sail on long spines: bases along the back (left to right) and tips; ribs: the spines drawn in it; cross: little
    crossbars on each spine (Edaphosaurus)"""
    d = rsmooth(list(tips) + [(x, y + 6) for x, y in bases[::-1]], t=.6)
    p.path(d, col, line)
    if ribs:
        sc = spine_col or shade(col, -.3)
        p.stroke(" ".join("M%d,%d L%d,%d" % (b[0], b[1] + 4, t[0], t[1] + 2) for b, t in zip(bases, tips)), sc, 2.2)
        if cross:
            dd = []
            for (bx, by), (tx, ty) in zip(bases, tips):
                for s in (.3, .5, .7):
                    x, y = bx + (tx - bx) * s, by + (ty - by) * s
                    dd.append("M%d,%d l6,0" % (x - 3, y))
            p.stroke(" ".join(dd), sc, 2)
    return d


def wing_fan(p, pts, L, col, n=None, w=None, back=-.1, ang=200, spread=12):
    """long feathers hanging from an arm: pts along the forearm and hand (shoulder side first); each feather L long,
    pointing at angle `ang` (degrees, 0 = right, 90 = down) +- spread across the row"""
    n = len(pts)
    w = w or L * .32
    fl = ([], [])
    for i, (x, y) in enumerate(pts):
        a = math.radians(ang - spread * (i / max(1, n - 1) - .5) * 2)
        LL = L * (.75 + .4 * i / max(1, n - 1))
        fl[i >= n / 2].append(((x, y), (x + LL * math.cos(a), y + LL * math.sin(a))))
    feathers(p, fl[0], w, shade(col, back), 3); feathers(p, fl[1], w, col, 3)


def tail_fan(p, tip, ang, L, col, n=5, spread=34, w=None):
    """a fan of feathers at a tail's end (pointing at `ang` degrees)"""
    w = w or L * .3
    fl = []
    for i in range(n):
        a = math.radians(ang + spread * (i / max(1, n - 1) - .5) * 2)
        fl.append((tip, (tip[0] + L * math.cos(a), tip[1] + L * math.sin(a))))
    feathers(p, fl, w, col, 3)


def side_feathers(p, joints, col, L=12, every=1, k=3, i0=1, i1=None, top=True, bottom=True, w=None, back=-.1, out=.45):
    """feathers fringing a tube (a feathered tail): long leaves from both edges, swept back along it and a little out
    (out: how much outward), drawn tip-first so they overlap like a frond"""
    J = _normals(spine_pts(joints, k))[i0:i1]
    w = w or L * .36
    for sd in ([-1] if bottom else []) + ([1] if top else []):
        c = shade(col, back if sd < 0 else 0)
        fl = []
        for i in range(0, len(J), every):
            x, y, ww, nx, ny = J[i]
            bx, by = ny, -nx                                        # backward along the tube
            ex, ey = x + sd * nx * ww * .3, y + sd * ny * ww * .3
            LL = L * (.8 + .4 * (1 - i / max(1, len(J) - 1)))
            tx, ty = ex + bx * LL + sd * nx * LL * out, ey + by * LL + sd * ny * LL * out
            fl.append(((ex, ey), (tx, ty)))
        feathers(p, fl, w, c)


def fringe_tufts(p, joints, col, L=9, every=1, k=3, i0=0, i1=None, w=None, out=.35):
    """soft feather tufts along the top edge of a tube, lying back along it (a feathered neck / back)"""
    J = _normals(spine_pts(joints, k))[i0:i1]
    w = w or L * .55
    fl = []
    for i in range(0, len(J), every):
        x, y, ww, nx, ny = J[i]
        ex, ey = x + nx * ww * .4, y + ny * ww * .4
        fl.append(((ex, ey), (ex + ny * L + nx * L * out, ey - nx * L + ny * L * out)))
    feathers(p, fl, w, col, 2)


def quills(p, joints, col, L=12, k=3, i0=1, i1=None, every=1, width=2.0):
    """bristle quills standing up along the top edge of a tube (Psittacosaurus's tail)"""
    J = _normals(spine_pts(joints, k))[i0:i1]
    d = " ".join("M%d,%d l%d,%d" % (x + nx * w * .45, y + ny * w * .45, nx * L - 3, ny * L) for x, y, w, nx, ny in J[::every])
    p.stroke(d, outline(col), width + 1.6)
    p.stroke(d, col, width)


def osteoderms(p, joints, col, k=3, i0=0, i1=None, h=6, w=7, every=1, line=True):
    """a row of low pointed bony scutes along the top edge of a tube (crocodiles, ankylosaurs, aetosaurs)"""
    J = _normals(spine_pts(joints, k))[i0:i1]
    fl = []
    for x, y, ww, nx, ny in J[::every]:
        bx, by = x + nx * ww * .4, y + ny * ww * .4
        fl.append(((bx, by), (bx + nx * h, by + ny * h)))
    feathers(p, fl, w, col, 2.2, round_=.35)


# ---- body plans ------------------------------------------------------------------------------------------------------------------
def vane(p, J, col, k=2.4, i1=4):
    """a feathered tail's vane: the tail's first joints widened k times, fuzzy-edged, drawn behind the tail"""
    V = [(x, y, w * k + 6) for x, y, w in J[:i1]]
    V[0] = (V[0][0] - 6, V[0][1], 0)
    d = spine_d(V)
    fuzz(p, d, col, w=6)
    p.path(d, col)
    p.stroke(rsmooth([(x, y) for x, y, w in J[:i1]], closed=False), shade(col, -.25), 1.6)


def theropod(p, col, belly, J, hips, T, head, sh=None, arm_=None, marks=None, far=-.2, toe=None, before=None, foot="bird",
             feathers=None, wing=None, muscle=True, knee=(.24, .46), ankle=.24, n=3, bk=.34, feather_len=18, thumb=None):
    """a two-legged dinosaur: J the spine (tail tip .. neck), hips ((x, y, ball_x) far, near), T the thigh's width,
    head (base, L, rot, pts), sh the shoulder, arm_ arm() keywords (L, w, ...); marks(d): drawn clipped in the body;
    feathers: a colour -> a fuzzy rim and a feathered tail vane; wing: (colour, feathers' length) on the arm.
    Returns the Head."""
    p._dino_clip = None
    if before: before()
    if feathers: side_feathers(p, J[:5], feathers, L=feather_len, i0=0, i1=-2)
    (fx, fy, fb), (nx, ny, nb) = hips
    hind(p, (fx, fy), fb, T * .92, shade(col, far), toe=toe, foot=foot, muscle=muscle, knee=knee, ankle=ankle, n=n)
    body(p, J, col, belly, bk=bk, after=marks)
    if feathers: fringe_tufts(p, J[3:], col, L=9, i0=1, i1=-2)
    hnd = None
    if arm_:
        a = dict(arm_); L = a.pop("L"); w = a.pop("w")
        el, hnd = arm(p, sh, L, w, col, **a)
        if thumb: p.path(_round(smooth([(hnd[0] - 3, hnd[1] - 3), (hnd[0] + thumb * .7, hnd[1] - thumb * .2), (hnd[0] + thumb, hnd[1] + thumb * .5, 0),
                                       (hnd[0] + thumb * .45, hnd[1] + thumb * .1), (hnd[0], hnd[1] + 3)])), CLAW, outline(CLAW), 1.6)
        if wing:
            wc, wl = wing
            pts = [(sh[0] + (el[0] - sh[0]) * .6, sh[1] + (el[1] - sh[1]) * .6), el, ((el[0] + hnd[0]) / 2, (el[1] + hnd[1]) / 2), hnd]
            wing_fan(p, pts, wl, wc, ang=172, spread=10)
    hind(p, (nx, ny), nb, T, col, toe=toe, foot=foot, muscle=muscle, knee=knee, ankle=ankle, n=n)
    base, L, rot, pts = head
    return Head(p, base, L, rot, col, pts)


def quadruped(p, col, belly, J, legs, head=None, marks=None, far=-.2, before=None, bk=.38, kind="pillar"):
    p._dino_clip = None
    """a four-legged dinosaur: legs [(top_x, top_y, foot_x, w, kwargs)] far hind, far front, near hind, near front;
    kind pillar | hind (a bird-like hind leg, the front a pillar) | sprawl"""
    if before: before()
    def leg(i, c):
        tx, ty, fx, w, kw = legs[i]
        if kind == "sprawl": sprawl(p, (tx, ty), fx, w, c, front=i % 2 == 1, **kw)
        elif kind == "hind" and i % 2 == 0: hind(p, (tx, ty), fx, w, c, foot="hoof", **kw)
        elif kind == "hind": fore(p, (tx, ty), fx, w, c, **kw)
        else: pillar(p, (tx, ty), fx, w, c, **kw)
    leg(0, shade(col, far)); leg(1, shade(col, far))
    d = body(p, J, col, belly, bk=bk, after=marks)
    leg(2, col); leg(3, col)
    if head:
        base, L, rot, pts = head
        return Head(p, base, L, rot, col, pts)
    return d


def ragged(p, joints, col, amp=5, k=2, back=4, line=True):
    """a soft, ragged feathered outline round a tube: tufts lying back along both edges (draw it, then the body over it
    with line=False, so the silhouette is the ragged one)"""
    J = _normals(spine_pts(joints, k))
    top, bot = [], []
    for i, (x, y, w, nx, ny) in enumerate(J):
        bx, by = ny, -nx
        for sd, out in ((1, top), (-1, bot)):
            h = w / 2
            out.append((x + sd * nx * h, y + sd * ny * h, 0))
            if 0 < i < len(J) - 1:
                out.append((x + sd * nx * (h + amp) + bx * back, y + sd * ny * (h + amp) + by * back, 0))
    d = _round(smooth(top + bot[::-1], t=.4))
    p.path(d, col, line)
    return d
