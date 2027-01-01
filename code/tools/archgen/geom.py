"""Plan geometry shared by the generators: points are (x, z) pairs, x east, z south (the engine's plan).

Each function is the arithmetic one or more generators had a copy of, kept to the operation, so a generator that
imports it writes the same bytes. Where two copies differed (rounding, argument form, which end of an edge a
crossing is measured from) both are here under their own names -- don't swap one for the other without a cmp.
"""
import math

r3 = lambda v: round(v, 3)
r4 = lambda v: round(v, 4)


# ---- outlines

def area2(pts):
    """TWICE the signed area (the shoelace sum, not halved): > 0 when the outline turns x toward z"""
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))


def area(pts):
    """the signed area (area2 / 2)"""
    return area2(pts) / 2


def uncross(pts):
    """an outline that runs across itself without its loops: at each crossing the smaller of its two sides goes (one
    across itself has no inside there, and its face is left out: code/js/arch/build.js earClip)"""
    pts = [tuple(p) for k, p in enumerate(pts) if tuple(p) != tuple(pts[k - 1])]
    turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    for i in range(len(pts)):
        for j in range(i + 2, len(pts) - (i == 0)):
            a, b, c, d = pts[i], pts[i + 1], pts[j], pts[(j + 1) % len(pts)]
            p, q = turn(a, b, c), turn(a, b, d)
            if p * q < 0 and turn(c, d, a) * turn(c, d, b) < 0:
                x = (r4(c[0] + (d[0] - c[0]) * p / (p - q)), r4(c[1] + (d[1] - c[1]) * p / (p - q)))
                return uncross(max([x] + pts[i + 1:j + 1], pts[:i + 1] + [x] + pts[j + 1:], key=lambda l: abs(area2(l))))
    return pts


def hull(pts):
    """the convex outline round the points, the way area2 > 0"""
    pts = sorted(set(map(tuple, pts)))
    def half(run):
        out = []
        for p in run:
            while len(out) > 1 and area2([out[-2], out[-1], p]) <= 0: out.pop()
            out.append(p)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def clip(poly, f):
    """Sutherland-Hodgman: the part of the outline where f >= 0, f linear (cut points to 4 places)"""
    out = []
    for i in range(len(poly)):
        p, q = poly[i - 1], poly[i]; fp, fq = f(p), f(q)
        cut = lambda: (r4(p[0] + (q[0] - p[0]) * fp / (fp - fq)), r4(p[1] + (q[1] - p[1]) * fp / (fp - fq)))
        if fq >= 0:
            if fp < 0: out.append(cut())
            out.append(q)
        elif fp >= 0: out.append(cut())
    return out


def inside(x, z, poly):
    """is (x, z) within the outline (even-odd; each edge's crossing measured from its LATER corner)"""
    c = False
    for i in range(len(poly)):
        (x0, z0), (x1, z1) = poly[i], poly[i - 1]
        if (z0 > z) != (z1 > z) and x < x0 + (x1 - x0) * (z - z0) / (z1 - z0): c = not c
    return c


def inside_pt(p, poly):
    """is the point p within the outline (even-odd; each edge's crossing measured from its EARLIER corner -- on an edge
    it may answer otherwise than `inside`)"""
    x, z = p; c = False
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0): c = not c
    return c


def seg_d(p, a, b):
    """the distance from p to the segment a-b"""
    dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1)))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)


def arc(cx, cz, r, a0, a1, n):
    """n + 1 points on a circle, the angle from +z toward +x (degrees), to 3 places"""
    return [[r3(cx + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))), r3(cz + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)))] for i in range(n + 1)]


# ---- turning

def rot(x, z, yaw):
    """(x, z) turned by yaw as the engine turns a placement"""
    c, s = math.cos(yaw), math.sin(yaw)
    return x * c + z * s, -x * s + z * c


def turned(p, yaw):
    """a plan point turned by yaw as the engine turns a placement, to 4 places"""
    c, s = math.cos(yaw), math.sin(yaw)
    return (r4(p[0] * c + p[1] * s), r4(-p[0] * s + p[1] * c))


# ---- walls on a line

def wall_line(a, b, t):
    """a wall t thick whose middle runs a -> b: (L, x, z, yaw) of its placement (a wall's `at` is its face, its
    thickness to the right of a -> b: moved half back), unrounded"""
    L = math.dist(a, b); dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    return L, (a[0] + b[0]) / 2 - t / 2 * dz, (a[1] + b[1]) / 2 + t / 2 * dx, math.atan2(-dz, dx)


def wall_line_at(a, b, t, y):
    """the same placement as wall_line by way of the yaw's sine and cosine (aurea's and St Paul's arithmetic -- the last
    place can differ from wall_line's): (L, [x, y, z, yaw] to 4 places)"""
    L = math.dist(a, b); dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    yaw = math.atan2(-dz, dx)
    mx, mz = (a[0] + b[0]) / 2 + t / 2 * math.sin(yaw), (a[1] + b[1]) / 2 + t / 2 * math.cos(yaw)
    return L, [r4(mx), r4(y), r4(mz), r4(yaw)]


def along(a, b, q):
    """an opening's `at` on the wall a -> b for the point q on its line: from the middle, along a -> b (4 places)"""
    L = math.dist(a, b); dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    return r4((q[0] - (a[0] + b[0]) / 2) * dx + (q[1] - (a[1] + b[1]) / 2) * dz)


# ---- round plans with gaps and holes (2026-12-22, brasilia_cathedral.py) -------------------------------------------
# Angles here are PLAN BEARINGS phi = atan2(z, x) in radians (0 east, pi/2 south); a part turned to face phi takes
# yaw -phi (the engine turns local +x to (cos yaw, -sin yaw)).

def annulus_arcs(r_in, r_out, gaps=(), n=64, cx=0.0, cz=0.0):
    """a ring r_in..r_out round (cx, cz) as prism plans (sectors), left open at each gap (bearing, clear width): a
    perimeter wall with doorways through it, a ring beam over a passage. Each sector at most a quarter round, so
    every plan stays simple and small for the ear-clipper."""
    if not gaps:
        cuts = [0.0]
        holes = []
    else:
        holes = sorted(((p % (2 * math.pi)), math.asin(min(.99, w / 2 / r_in))) for p, w in gaps)
        cuts = None
    spans = []
    if cuts:
        spans = [(0.0, 2 * math.pi)]
    else:
        for i, (p, h) in enumerate(holes):
            q, hq = holes[(i + 1) % len(holes)]
            a0, a1 = p + h, q - hq + (2 * math.pi if i + 1 == len(holes) else 0)
            if a1 > a0 + 1e-6: spans.append((a0, a1))
    out = []
    for a0, a1 in spans:
        k = max(1, math.ceil((a1 - a0) / (math.pi / 2)))
        for j in range(k):
            b0, b1 = a0 + (a1 - a0) * j / k, a0 + (a1 - a0) * (j + 1) / k
            m = max(2, math.ceil(n * (b1 - b0) / (2 * math.pi)))
            arc_ = [b0 + (b1 - b0) * i / m for i in range(m + 1)]
            out.append([[r4(cx + r_out * math.cos(a)), r4(cz + r_out * math.sin(a))] for a in arc_] +
                       [[r4(cx + r_in * math.cos(a)), r4(cz + r_in * math.sin(a))] for a in reversed(arc_)])
    return out


def holed_rect(rect, R, rays, notches=(), seg=1.5):
    """a paved ground (x0, z0, x1, z1) round a round hole of radius R at the origin (a pool, a nave sunk in it), cut
    into wedges between the `rays` (bearings) so each is one simple plan, with NOTCHES taken out along the rays --
    each straddles its ray and goes half into either wedge: {"ray": phi, "slot": (s0, s1, half_width)} (a ramp's cut
    from s0 to s1 along the ray) or {"ray": phi, "disc": (d, r)} (a round thing d out on the ray, r across: a dome
    rising through the paving). Returns the wedges' point lists."""
    x0, z0, x1, z1 = rect
    rays = sorted(p % (2 * math.pi) for p in rays)
    corners = [(x1, z1), (x0, z1), (x0, z0), (x1, z0)]

    def hit(p):                                         # where the ray leaves the rect
        c, s = math.cos(p), math.sin(p)
        ts = [t for t in ((x1 / c) if c > 1e-9 else None, (x0 / c) if c < -1e-9 else None,
                          (z1 / s) if s > 1e-9 else None, (z0 / s) if s < -1e-9 else None) if t is not None]
        t = min(ts); return (t * c, t * s)

    def along(p, side):                                 # the ray's notches outward, on `side` (+1: toward larger bearing)
        c, s = math.cos(p), math.sin(p); nx, nz = -s, c
        pt = lambda a, b: (a * c + b * nx * side, a * s + b * nz * side)
        out = []
        for q in sorted((q for q in notches if abs((q["ray"] - p + math.pi) % (2 * math.pi) - math.pi) < 1e-9),
                        key=lambda q: q["slot"][0] if "slot" in q else q["disc"][0] - q["disc"][1]):
            if "slot" in q:
                a0, a1, hw = q["slot"]; out += [pt(a0, 0), pt(a0, hw), pt(a1, hw), pt(a1, 0)]
            else:
                d, r = q["disc"]; m = max(6, math.ceil(math.pi * r / seg))
                out += [pt(d - r * math.cos(math.pi * i / m), r * math.sin(math.pi * i / m)) for i in range(m + 1)]
        return out

    wedges = []
    for i, p0 in enumerate(rays):
        p1 = rays[(i + 1) % len(rays)] + (2 * math.pi if i + 1 == len(rays) else 0)
        span = p1 - p0
        pts = [(R * math.cos(p0), R * math.sin(p0))] + along(p0, 1) + [hit(p0)]
        cs = sorted(((math.atan2(z, x) - p0) % (2 * math.pi), (x, z)) for x, z in corners)
        pts += [c for a, c in cs if 1e-9 < a < span - 1e-9]
        pts += [hit(p1)] + list(reversed(along(p1, -1)))
        m = max(2, math.ceil(R * span / seg))
        pts += [(R * math.cos(p1 - span * j / m), R * math.sin(p1 - span * j / m)) for j in range(m)]
        wedges.append([[r4(x), r4(z)] for x, z in pts])
    return wedges


# ---- rectangles in an outline (2026-12-22, shwedagon.py: OSM's halls as roofable rectangles) --------------------------

def min_rect(pts):
    """the smallest rectangle round the outline, its sides along one of the outline's edges (rotating calipers): (cx, cz,
    w, l, yaw) -- w along the local x (the yaw-turned edge direction), l across it; the engine's turn (local +x to
    (cos yaw, -sin yaw)), so a box/roof placed at [cx, y, cz, yaw] covers it"""
    best = None
    n = len(pts)
    for i in range(n):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
        L = math.hypot(x1 - x0, z1 - z0)
        if L < 1e-6: continue
        ux, uz = (x1 - x0) / L, (z1 - z0) / L
        us = [p[0] * ux + p[1] * uz for p in pts]; vs = [-p[0] * uz + p[1] * ux for p in pts]
        a = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or a < best[0] - 1e-9:
            mu, mv = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
            best = (a, mu * ux - mv * uz, mu * uz + mv * ux, max(us) - min(us), max(vs) - min(vs), math.atan2(-uz, ux))
    _, cx, cz, w, l, yaw = best
    return cx, cz, w, l, yaw


def rect_cover(pts, cell=1.0, min_side=3.0, keep=.9):
    """the outline as a few RECTANGLES in its min_rect frame (greedy: the largest axis-aligned rectangle of grid cells
    `cell` wide inside it first, then the next in what is left, while each is at least `min_side` both ways), until
    `keep` of its area is covered. Returns (frame (cx, cz, w, l, yaw), [(u0, v0, u1, v1), ...] in the frame's local x
    (u) and z (v), round its middle) -- an L-, T- or cross-plan hall as the halls its arms are"""
    cx, cz, w, l, yaw = min_rect(pts)
    c, s = math.cos(yaw), math.sin(yaw)
    loc = [((x - cx) * c - (z - cz) * s, (x - cx) * s + (z - cz) * c) for x, z in pts]
    nu, nv = max(1, round(w / cell)), max(1, round(l / cell))
    du, dv = w / nu, l / nv
    G = [[inside(-w / 2 + (i + .5) * du, -l / 2 + (j + .5) * dv, loc) for i in range(nu)] for j in range(nv)]
    total = sum(map(sum, G)); got = 0; out = []
    mu, mv = max(1, math.ceil(min_side / du - 1e-9)), max(1, math.ceil(min_side / dv - 1e-9))
    while total and got < keep * total:
        best = None
        H = [0] * nu
        for j in range(nv):
            H = [H[i] + 1 if G[j][i] else 0 for i in range(nu)]
            st = []                                       # (largest rectangle in a histogram, each row)
            for i in range(nu + 1):
                h = H[i] if i < nu else 0; start = i
                while st and st[-1][1] >= h:
                    i0, h0 = st.pop(); wd = i - i0
                    if h0 >= mv and wd >= mu and (best is None or wd * h0 > best[0]): best = (wd * h0, i0, j - h0 + 1, i, j + 1)
                    start = i0
                st.append((start, h))
        if best is None: break
        _, i0, j0, i1, j1 = best
        for j in range(j0, j1):
            for i in range(i0, i1): G[j][i] = False
        got += best[0]
        out.append((-w / 2 + i0 * du, -l / 2 + j0 * dv, -w / 2 + i1 * du, -l / 2 + j1 * dv))
    return (cx, cz, w, l, yaw), out
