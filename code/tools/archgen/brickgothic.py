"""BRICK GOTHIC KIT (2026-12-22, for Malbork; docs/arch-fidelity.md 2.2): the pieces the Baltic brick castles, churches and
town halls share, written as the engine's own parts by a generator -- and the plan arithmetic that goes with building on a
survey (faces of an outline, openings placed by points, convex clips, a dog-leg stair with its well).

  stepped_gable(add, name, mid, out, w, h, y, ...)   a STEPPED GABLE (Staffelgiebel) closing a roof's end, its steps
                                                      capped, BLIND LANCET PANELS in it (white plastered recesses read
                                                      as panels laid on the brick: thin `screen`s let into its face)
  lancet(w, h, spread)                               a pointed panel's outline, feet at y 0
  faces(pts)                                         an outline's faces in the engine's winding (planPoints): middle,
                                                      direction, outward normal, length -- `ccw(pts)` gives that winding
  place_openings(pts, specs)                         openings given by plan points, sorted onto their faces ({face: [..]})
  rows(L, every, op, end, clear)                     a row of openings fitted to a face L long, kept off `clear` stretches
  clip(poly, a, b)                                   a polygon cut by the half plane left of a->b (Sutherland-Hodgman)
  dogleg_stair(o0, e, m, y0, H)                      a dog-leg `staircase` against a wall from o0 along e (m: into the
                                                      room), one storey H; returns the part and its well's rect

Frame: x east, z south, y up. Outlines as [(x, z), ...]."""
import math

r4 = lambda v: round(v, 4)
POINTED = {"profile": "pointed", "spread": 0.7}


def area2(P):
    return sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))


def ccw(P):
    """the winding planPoints keeps (negative shoelace in x, z): face i then runs P[i] -> P[i+1] as the engine numbers it"""
    P = [tuple(p) for p in P]
    return P[::-1] if area2(P) > 0 else P


def faces(P):
    """[(mid, e, n, L)]: each face's middle, unit direction (toward P[i+1]: an opening's `at` grows that way), outward
    normal and length -- P in ccw() winding"""
    out = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; L = math.dist(a, b)
        e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        n = (-e[1], e[0])                                    # (outward for this winding: checked against the centroid)
        out.append((((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), e, n, L))
    cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P)
    if sum((f[0][0] - cx) * f[2][0] + (f[0][1] - cz) * f[2][1] for f in out) < 0:
        out = [(m, e, (-n[0], -n[1]), L) for m, e, n, L in out]
    return out


def nearest_face(P, q):
    F = faces(P); best = None
    for i, (m, e, n, L) in enumerate(F):
        u = (q[0] - m[0]) * e[0] + (q[1] - m[1]) * e[1]; v = (q[0] - m[0]) * n[0] + (q[1] - m[1]) * n[1]
        d = abs(v) + max(0.0, abs(u) - L / 2) * 2
        if best is None or d < best[0]: best = (d, i, u)
    return best[1], best[2]


def place_openings(P, specs):
    """specs [((x, z), opening-without-at), ...]: each set on the face nearest its point, `at` along it -> {face: [ops]}"""
    out = {}
    for q, op in specs:
        i, u = nearest_face(P, q)
        out.setdefault(i, []).append({"at": r4(u), **op})
    return out


def rows(L, every, op, end=1.5, clear=()):
    """openings `op` every `every` metres along a face L long, centred, `end` clear of its ends and off the `clear`
    stretches [(a, b)] (from the face's middle) by half a metre"""
    n = max(0, int((L - 2 * end) // every))
    out = []
    for k in range(n):
        a = (k - (n - 1) / 2) * every
        if any(a + op["width"] / 2 > c0 - .5 and a - op["width"] / 2 < c1 + .5 for c0, c1 in clear): continue
        out.append({"at": r4(a), **op})
    return out


def lancet(w, h, spread=0.7, seg=5):
    """a pointed panel's outline w wide, h to its crown, feet at y 0 (two centres `spread` half-widths apart)"""
    a = w / 2; R = a * (1 + spread); rise = math.sqrt(R * R - (R - a) ** 2) if spread > 0 else a
    sp = h - rise
    pts = [(-a, 0.0), (a, 0.0), (a, sp)]
    cx = a - R                                               # (the right-hand arc's centre, on the springing line)
    t1 = math.acos((0 - cx) / R) if R else 0
    for k in range(1, seg + 1):
        t = t1 * k / seg
        pts.append((cx + R * math.cos(t), sp + R * math.sin(t)))
    pts[-1] = (0.0, h)
    left = [(-x, y) for x, y in reversed(pts[3:-1])]
    return [[r4(x), r4(y)] for x, y in pts + left + [(-a, sp)]]


def stepped_outline(w, h, steps=5, cap=0.0):
    """a stepped gable's outline w wide at its feet, h tall, `steps` steps a side, the top step `cap` wide (0: a third of a step)"""
    pts = [(-w / 2, 0.0)]
    sw = w / 2 / (steps + 0.5)
    for k in range(steps):
        x0 = -w / 2 + k * sw; y = h * (k + 1) / (steps + 1)
        pts += [(x0, y), (x0 + sw, y)]
    top = -w / 2 + steps * sw
    pts += [(top, h)]
    right = [(-x, y) for x, y in reversed(pts)]
    return [[r4(x), r4(y)] for x, y in pts + right]


def at_face(mid, out_yaw, along=0.0, out=0.0, y=0.0):
    """[x, y, z, yaw] of a point `along` a face (its own +x) and `out` from it: the face's middle and its outward yaw"""
    c, s = math.cos(out_yaw), math.sin(out_yaw)
    return [r4(mid[0] + along * c + out * s), r4(y), r4(mid[1] - along * s + out * c), r4(out_yaw)]


def stepped_gable(add, name, mid, out_yaw, w, h, y, t=0.8, steps=5, panels=None, proud=0.08, about=None):
    """A STEPPED GABLE with its BLIND PANELS: the stepped `screen` (w by h, feet at y) standing in the face at `mid`
    looking out along `out_yaw`, `t` thick behind its face, which stands 5 cm proud of the face (over the roof's end);
    `panels` the count of blind lancets across it (default: one a step a side and one in the middle), their heads under
    the steps, laid into its face `proud` metres proud -- the plastered recesses of the Hanseatic gables. Returns the
    names (gable, panels) for the finishes."""
    add(name, {"type": "screen", "outline": stepped_outline(w, h, steps), "t": t, "at": [at_face(mid, out_yaw, 0, .05, y)]}, about=about)
    n = panels if panels is not None else 2 * steps - 1
    if n <= 0: return [name]
    pw = w / (n + 1) * .62; sw = w / 2 / (steps + .5)
    by_w = {}
    for k in range(n):
        u = (k - (n - 1) / 2) * w / (n + 1)
        j = min(steps, int((w / 2 - abs(u) - pw / 2) / sw))                   # (the step over it)
        ph = max(1.2, h * (j + 1) / (steps + 1) - 1.0 - 0.6)
        if ph < 1.5: continue
        by_w.setdefault((r4(pw), r4(ph)), []).append(at_face(mid, out_yaw, u, .05 + proud, y + 0.9))
    names = [name]
    for q, ((pw_, ph_), places) in enumerate(sorted(by_w.items())):
        nm = f"{name} panels" + (f" {q + 1}" if q else "")
        add(nm, {"type": "screen", "outline": lancet(pw_, ph_), "t": r4(proud + .04), "at": places},
            about="its blind lancet panels, plastered white" if q == 0 else None)
        names.append(nm)
    return names


def clip(poly, a, b):
    """the polygon's part LEFT of the line a -> b (x, z): z grows south, so 'left' is the side (dz, -dx) ... the side of
    the point a + rot(b - a, +90 in screen)"""
    def side(p): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        sp, sq = side(p), side(q)
        if sp >= 0: out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def dogleg_stair(o0, e, m, y0, H, run=0.28, width=1.3):
    """A DOG-LEG STAIR up one storey H against a wall: o0 the room's corner where it starts (on the wall's inner face), e the
    unit along the wall, m the unit into the room; two flights and two landings in a strip 2.7 m deep from the wall,
    2.8 + f*run long (the court part's stair, code/js/arch/assemble.js part_court). Returns (staircase part, well) -- the well
    (centre (x, z), size along e, size along m) to leave open in the floor it arrives at"""
    f = max(2, round(H / .34)); SW = 2.7; Ls = 2.8 + f * run
    s_, c_ = -e[1], e[0]
    vO = 2.05 if (s_ * m[0] + c_ * m[1]) < 0 else .65
    so = (o0[0] + e[0] * 1.4 + m[0] * vO, o0[1] + e[1] * 1.4 + m[1] * vO)
    part = {"type": "staircase", "rise": r4(H / (2 * f)), "run": run, "soffit": .3, "flight": f, "width": width,
            "landing": {"depth": 1.4, "width": SW, "shift": .7, "then": [{"from": "back", "at": .7, "flight": f, "width": width,
                                                                         "landing": {"depth": 1.4, "width": SW, "shift": .7}}]},
            "place": [[r4(so[0]), r4(y0), r4(so[1]), r4(math.atan2(s_, c_))]]}
    c = (o0[0] + e[0] * Ls / 2 + m[0] * SW / 2, o0[1] + e[1] * Ls / 2 + m[1] * SW / 2)
    return part, (c, Ls, SW)
