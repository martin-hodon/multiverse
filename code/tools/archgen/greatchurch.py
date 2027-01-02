"""greatchurch.py -- WHAT GREAT CHURCHES ARE PUT TOGETHER FROM (2027-01-01), lifted out of erfurt.py: on massing.Mass (K; F the same in a part's own frame: u along it, v across)
    buttress(K, F, name, at, h, y=)          stepped buttresses, a pinnacle on each            helm(K, name, c, r, y, top)      a pointed helm, its foot flared, a gilt finial
    dormers(K, name, F, y0, half, pitch, us, up)   little windows on both slopes of a roof      arcade(K, F, name, ...)          a hall's inside: eight-sided pillars, ribbed vaults
and, for a west front on any generator's `add` (a part's name and its numbers), in the church's axes, +z the front:
    splay(M, w, spring, n, step)             a portal's jambs and arches stepped out of the wall, order by order
    portal(add, name, x, z, w, spring, ...)  the whole of it: orders, tympanum with its carved rows, figures in the jambs, an openwork gable over it
    figures(add, name, places, h)            carved figures, three kinds in turn, each mesh set down many times
    image_wall(add, name, x0, x1, y, z, n)   a row of canopied niches, every one with its figure (or without: the Revolution's)
    wimperg(M, x, y, w, h, z), lights(M, x0, x1, y0, y1, z, n), bars(M, pts, w, z0, z1)   openwork: a gable, panels of tracery, one bar
    openrail(add, name, runs, y)             a pierced parapet along walls
    flame_rose(add, name, x, y, z, r)        a Flamboyant rose's stonework before its glass
    arcading(x0, x1, y0, y1, n)              a Norman blind arcade; onto(M, m, x, z, yaw) sets such a mesh on a wall
    turned(add, x, z, yaw)                   the same `add` for another front: what is told facing +z stands at (x, z) facing `yaw`
    arm_front(add, P, V, q, ...)             the end of a transept's arm of notre_dame.gothic's: its door's orders and gable, flames beside the rose, a rail and its gable's panels
    porch(add, name, x, z, yaw, w, l, h)     a porch before a side door, its arch, its niches and its battlements
    raised(add, name, hw, z0, z1, ...)       a choir's walls carried on past the nave's"""
import math
from castlekit import PI, ptd
from kit import ROUND, comp, r4
from meshkit import Mesh
T2 = 2 * PI


def buttress(K, F, name, at, h, *, w=1.3, d=2.0, y=0.0, pin=True, role="stone", about=None):
    """stepped buttresses against a wall: `at` (u, v, du, dv) their foot's middle at the wall and the way out; a pinnacle on each"""
    M = Mesh(); tips = []
    for u, v, du, dv in at:
        pt = lambda o, s, yy: (lambda q: (q[0], yy, q[1]))(F.m(u + du * o - dv * s * w / 2, v + dv * o + du * s * w / 2)); box = lambda d0, d1, y0, y1: [[pt(o, s, yy) for o, s in ((-.1, -1), (d_, -1), (d_, 1), (-.1, 1))] for d_, yy in ((d0, y0), (d1, y1))]
        for a, b, y0, y1 in ((d, d, -.6, h * .42), (d, d * .74, h * .42, h * .47), (d * .74, d * .74, h * .47, h * .78), (d * .74, d * .5, h * .78, h * .84), (d * .5, d * .5, h * .84, h)): M.rings(box(a, b, y + y0, y + y1))
        q = F.m(u + du * d * .25, v + dv * d * .25); tips.append([r4(q[0]), r4(y + h - .05), r4(q[1]), F.line((0, 0), (1, 0))[2]])
    K.add(name, M.part(), about, role)
    if pin: K.add(f"{name} pinnacles", comp("components/pinnacle", {"w": r4(w * .8), "h": 1.6, "s": 3.0}, tips), None, role)


def helm(K, name, c, r, y, top, about=None, n=8, skirt=None, role="copper", ball=True, yaw=0.0):
    """a pointed helm over an eight-sided wall, its foot flared; `skirt` (r, y): the broad lower roof it kinks out of"""
    M = Mesh(); p = ([(skirt[0], skirt[1] - .2), (skirt[0], skirt[1]), ((skirt[0] + r) / 2 * .93, (skirt[1] + y) / 2 - .3)] if skirt else [(r + .35, y - .2), (r + .35, y)]) + [(r, y + (.0 if skirt else .5)), (r * .8, y + (top - y) * .17), (.07, top)]
    M.lathe(p, n, turn=PI / 8); c = c if isinstance(c[0], tuple) else [c]; K.add(name, M.part(at=[[r4(x), 0, r4(z), r4(yaw)] for x, z in c]), about, role)
    if ball: K.add(f"{name} finial", Mesh().lathe([(.05, -.5), (.06, .5), (.3, .75), (.3, 1.0), (.06, 1.25), (.04, 2.6), (0, 2.65)], 8).part(at=[[r4(x), r4(top - .1), r4(z), 0] for x, z in c]), None, "gilt")


def dormers(K, name, F, y0, half, pitch, us, up, role="copper", w=1.0):
    """little roof windows in rows on both slopes of a roof `half` wide each side, `up` metres over the eave"""
    M = Mesh(); dark = Mesh()
    for s in (-1, 1):
        for h in up:
            v = s * (half - h / math.tan(math.radians(pitch)))
            for u in us:
                f = lambda a, b: F.m(u + a, v + s * b); pt = lambda a, b, y: (f(a, b)[0], y0 + h + y, f(a, b)[1])
                M.rings([[pt(-w / 2, b, -.2), pt(w / 2, b, -.2), pt(w / 2, b, .75), pt(0, b, 1.45), pt(-w / 2, b, .75)] for b in (-1.1, .35)]); dark.rings([[pt(-w * .3, b, .05), pt(w * .3, b, .05), pt(w * .3, b, .7), pt(-w * .3, b, .7)] for b in (.2, .38)])
    K.add(name, M.part(), None, role); K.add(f"{name} lights", dark.part(), None, "dark")


def arcade(K, F, name, u0, u1, nu, rows, y, spring, r=.55, about=None):
    """a hall church's inside: eight-sided pillars between `rows` of vaults [(v0, v1)], ribs under each"""
    at = lambda u, v, yy: [r4(F.m(u, v)[0]), r4(yy), r4(F.m(u, v)[1]), r4(F.line((0, 0), (1, 0))[2])]; lu = (u1 - u0) / nu
    for i, (v0, v1) in enumerate(rows):
        lv = v1 - v0; a, b = max(lu, lv), min(lu, lv); e = ptd(r4(((a / b) ** 2 - 1) / 2 + .0)); wide, tight = (e, ROUND) if lu < lv else (ROUND, e)
        K.add(f"{name} vault {i + 1}", {"type": "groin", "width": r4(lu), "length": r4(lv), "springing": spring, "top": r4(spring + a / 2 + .6), "across": wide, "along": tight, "at": [at(u0 + lu * (k + .5), (v0 + v1) / 2, y) for k in range(nu)]}, about if not i else None, "vault")
        K.add(f"{name} ribs {i + 1}", {"type": "ribs", "on": f"{name} vault {i + 1}", "width": .34, "depth": .2}, None, "ribs")
    P = [(u0 + lu * k, v0) for k in range(1, nu) for v0, _ in rows[1:]]
    if P:
        K.add(f"{name} pillars", {"type": "column", "radius": r, "height": r4(spring), "sides": 8, "at": [at(u, v, y) for u, v in P]}, None, "inside")
        K.add(f"{name} pillar feet", {"type": "column", "radius": r * 1.35, "height": .6, "sides": 8, "at": [at(u, v, y) for u, v in P]}, None, "inside")


def splay(M, w, spring, n=3, step=.42, out=.1, s=1.2):
    """the splayed jambs, order by order, and their arches: each `step` wider and farther out than the one within it"""
    for k in range(n):
        w_, o = w + step * k, out + step * k; outl = [(w_, 0), (w_, spring)] + [(w_ * (s + 1) * math.cos(t_) - w_ * s, spring + w_ * (s + 1) * math.sin(t_)) for t_ in [math.acos(s / (s + 1)) * j / 6 for j in range(1, 7)]]
        for sg in (1, -1):
            M.rings([[(sg * x, y, o - .05), (sg * (x + .4) if y < spring + .01 else sg * x * 1.0 + sg * .3 * max(.0, x / w_), y if y < spring + .01 else y + .28, o - .05), (sg * (x + .4) if y < spring + .01 else sg * x + sg * .3 * max(.0, x / w_), y if y < spring + .01 else y + .28, o + .38), (sg * x, y, o + .38)] for x, y in outl])
    return M


# ------------------------------------------------------------------------------------------------ openwork
def bars(M, pts, w, z0, z1, closed=False):
    """one bar of tracery along (x, y) points, w wide, from depth z0 to z1"""
    n = len(pts); R = []
    for i, (x, y) in enumerate(pts):
        a = pts[i - 1] if i or closed else pts[i]; b = pts[(i + 1) % n] if i < n - 1 or closed else pts[i]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l * w / 2, dx / l * w / 2
        R.append([(x + nx, y + ny, z0), (x - nx, y - ny, z0), (x - nx, y - ny, z1), (x + nx, y + ny, z1)])
    return M.rings(R, loop=closed, caps=not closed)


def ogee(x, y, w, h, n=6):
    """half an ogee arch's line, from its foot at x + w / 2 up to its tip at x: round below, drawn out to a point above"""
    P = ((w / 2, 0), (w / 2, h * .52), (w * .07, h * .48), (0, h)); return [(x + sum(c * p[0] for c, p in zip(B, P)), y + sum(c * p[1] for c, p in zip(B, P))) for B in (((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3) for t in (k / n for k in range(n + 1)))]


def both(f, x): R = f(1); return R + [(2 * x - a, b) for a, b in R[-2::-1]]                         # a half line and its mirror, one bar


def lights(M, x0, x1, y0, y1, z, n, w=.14, d=.3, flame=True):
    """a field of n upright lights under ogee heads, a flame (or a quatrefoil's ring) over each"""
    s = (x1 - x0) / n; h = min(s * 1.5, (y1 - y0) * .6); bars(M, [(x0, y0 + w / 2), (x1, y0 + w / 2)], w, z, z + d); bars(M, [(x0, y1 - w / 2), (x1, y1 - w / 2)], w, z, z + d)
    for i in range(n + 1): bars(M, [(x0 + s * i, y0), (x0 + s * i, y1)], w, z, z + d)
    for i in range(n):
        x = x0 + s * (i + .5); bars(M, both(lambda _: ogee(x, y1 - h, s - w, h * .72, 5), x), w * .7, z + .04, z + d - .04)
        if flame: bars(M, [(x, y1 - h * .3), (x, y1)], w * .7, z + .04, z + d - .04)
    return M


def wimperg(M, x, y, w, h, z, t=.34, d=.5, curved=True, fill=True, crockets=7, foot=False):
    """an openwork gable over a door: its two rakes (drawn in like an ogee, or straight), leaves up their backs, a finial, tracery within; `foot`: on two slim shafts from the ground"""
    if foot: [M.lathe([(t * .9, 0), (t * .9, .7), (t * .55, .9), (t * .5, y - .5), (t * .85, y - .2), (t * .85, y + .2)], 8, x + q * (w / 2 - t * .3), z + d / 2) for q in (1, -1)]
    edge = lambda w_, h_: ogee(x, y, w_, h_, 9) if curved else [(x + w_ / 2 * (1 - k / 9), y + h_ * k / 9) for k in range(10)]
    E = edge(w, h); bars(M, both(lambda _: E, x), t, z, z + d)
    for k in range(1, crockets + 1):
        f = k / (crockets + 1) * 9; i = int(f); a, b = E[i], E[min(i + 1, 9)]; px, py = a[0] + (b[0] - a[0]) * (f - i), a[1] + (b[1] - a[1]) * (f - i)
        for q in (1, -1): M.lathe([(.03, py + t * .3), (t * .62, py + t * .75), (t * .5, py + t * 1.15), (.02, py + t * 1.35)], 5, x + q * (px - x + t * .55), z + d / 2)
    M.lathe([(t * .5, y + h - .2), (t * .4, y + h + t * 1.5), (t * 1.3, y + h + t * 2.1), (t * 1.2, y + h + t * 2.7), (t * .35, y + h + t * 3.1), (t * .7, y + h + t * 3.9), (0, y + h + t * 5)], 6, x, z + d / 2)
    if fill:                                                                # (only over the door's own arch: a bar across the arch would hang in the air)
        bars(M, both(lambda _: [(a, b) for a, b in edge(w * .5, h * .84) if b > y + h * .5], x), t * .5, z + .08, z + d - .08); bars(M, [(x, y + h * .52), (x, y + h * .97)], t * .5, z + .08, z + d - .08)
        bars(M, [(x + w * .05 * math.cos(a), y + h * .64 + w * .05 * math.sin(a)) for a in (T2 * k / 10 for k in range(10))], t * .5, z + .08, z + d - .08, closed=True)
    return M


def openrail(add, name, runs, y, h=1.3, step=.9, about=None, t=.16):
    """a pierced parapet along `runs` [[(x, z), ...]]: a rail, a sill, a cross and a ring in every panel"""
    M = Mesh()
    for R in runs:
        for (ax, az), (bx, bz) in zip(R, R[1:]):
            L = math.hypot(bx - ax, bz - az); n = max(1, round(L / step)); ux, uz = (bx - ax) / L, (bz - az) / L; o = len(M.V)
            for a, b in ((0, .2), (h - .2, h)): bars(M, [(0, (a + b) / 2), (L, (a + b) / 2)], b - a, -t, t)
            for k in range(n + 1): bars(M, [(L * k / n, 0), (L * k / n, h)], .13, -t * .8, t * .8)
            for k in range(n): c, r = L * (k + .5) / n, min(L / n / 2 - .05, h / 2 - .2); bars(M, [(c + r * (1 if j % 2 else .62) * math.cos(T2 * j / 8), h / 2 + r * (1 if j % 2 else .62) * math.sin(T2 * j / 8)) for j in range(8)], .09, -t * .6, t * .6, closed=True)
            M.V[o:] = [(ax + ux * u - uz * w, y + v, az + uz * u + ux * w) for u, v, w in M.V[o:]]
    add(name, {**M.part(), **({"_about": about} if about else {})})


def flame_rose(add, name, x, y, z, r, n=12, w=.2, d=.34, about=None):
    """a Flamboyant rose: a hub, petals drawn out to points and bent like flames, a ring of mouchettes between them"""
    M = Mesh(); P = lambda q, a: (x + q * math.cos(a), y + q * math.sin(a)); ring = lambda q, k=28: [P(q, T2 * j / k) for j in range(k)]; a1 = T2 / n
    bars(M, ring(r), w * 1.6, z, z + d, True); bars(M, ring(r * .16, 12), w, z, z + d, True)
    for k in range(n):
        a = T2 * k / n
        for s in (1, -1): bars(M, [P(r * q, a + s * a1 * u + .5 * a1 * math.sin(q * 5)) for q, u in ((.16, 0), (.34, .2), (.5, .3), (.64, .2), (.78, 0))], w * .75, z + .03, z + d - .03)
        bars(M, [P(r * q, a + a1 * u + .5 * a1 * math.sin(q * 5)) for q, u in ((.78, 0), (.88, .1), (1, .1))], w * .75, z + .03, z + d - .03)
        bars(M, [P(r * q, a + a1 * (.5 + u) + .5 * a1 * math.sin(q * 5)) for q, u in ((.52, -.2), (.7, -.12), (.84, .14), (.94, .05), (.84, -.2), (.68, -.02))], w * .6, z + .04, z + d - .04, True)
    add(name, {**M.part(), **({"_about": about} if about else {})})


# ------------------------------------------------------------------------------------------------ carved figures, and what they stand in
def _figure(kind):
    """a robed figure 1.0 high facing +z: 0 a prophet with a scroll, 1 a bishop or king with a staff, 2 a saint with joined hands"""
    M = Mesh(); el = lambda rx, rz, y, cz=0.0, n=10: [(rx * math.cos(T2 * k / n) * (1 + (.07 if y < .5 and k % 2 else 0)), y, cz + rz * math.sin(T2 * k / n) * (1 + (.09 if y < .5 and k % 2 else 0))) for k in range(n)]
    M.rings([el(.16, .12, 0), el(.15, .115, .06), el(.125, .095, .34), el(.12, .088, .56), el(.145, .09, .7), el(.15, .085, .79), el(.07, .06, .835), el(.045, .045, .85), el(.045, .048, .87), el(.062, .07, .9, .006), el(.064, .072, .945, .004), el(.045, .05, .985), el(.01, .01, 1.0)])
    arm = lambda s, E, H, r=.036: [M.rings([[(p[0] + r * math.cos(T2 * k / 5), p[1] + r * .8 * math.sin(T2 * k / 5), p[2] + r * .6 * math.sin(T2 * k / 5 + 1)) for k in range(5)] for p in (a, b)]) for a, b in (((s * .145, .76, 0), E), (E, H))]
    if kind == 2: [arm(s, (s * .16, .6, .05), (s * .015, .68, .14)) for s in (1, -1)]
    else: arm(1, (.17, .6, .04), (.15, .62, .13)); arm(-1, (-.17, .6, .04), (-.05, .6, .14))
    if kind == 0: M.box(-.01, .15, .07, .03, .42, .68)
    if kind == 1: M.lathe([(.011, 0), (.011, 1.0), (.03, 1.02), (.03, 1.08), (0, 1.1)], 5, .16, .14); M.lathe([(.05, .97), (.062, 1.04), (.0, 1.1)], 6)
    return M


def figures(add, name, at, h=1.9, about=None, kinds=(0, 2, 1)):
    """carved figures h high at [(x, y, z, turn)], the kinds in turn; each on its little foot"""
    for i, k in enumerate(kinds):
        A_ = [[r4(p[0]), r4(p[1]), r4(p[2]), r4(p[3] if len(p) > 3 else 0)] for p in at[i::len(kinds)]]
        if A_: M = _figure(k); M.V = [(x * h, y * h, z * h) for x, y, z in M.V]; M.lathe([(.15 * h, -.1 * h), (.19 * h, -.02 * h), (.19 * h, .004)], 8); add(f"{name} {'abc'[i]}", {**M.part(at=A_), **({"_about": about} if about and not i else {})})


def image_wall(add, name, x0, x1, y, z, n, h=2.6, d=.55, filled=True, about=None, ogees=True):
    """a row of n niches from x0 to x1 standing before a wall whose face is z: shafts, a ledge, a canopy with its little gable over each, a figure in it"""
    s = (x1 - x0) / n; M = Mesh(); M.box((x0 + x1) / 2, z + d / 2 - .05, x1 - x0, d + .1, y - .3, y).box((x0 + x1) / 2, z + d / 2 - .05, x1 - x0, d + .1, y + h, y + h + .22)
    for i in range(n + 1): M.box(x0 + s * i, z + d - .12, .16, .22, y - .02, y + h + .05)
    for i in range(n):
        x = x0 + s * (i + .5); top = h * .2
        if ogees: bars(M, both(lambda _: ogee(x, y + h - top * 1.1, s - .12, top * 1.1, 4), x), .1, z + d - .2, z + d + .02)
        M.lathe([(min(s * .36, d * .6), y + h - .02), (min(s * .42, d * .7), y + h * .9), (.1, y + h * .84)], 6, x, z + d * .42)
    add(name, {**M.part(), **({"_about": about} if about else {})})
    if filled: figures(add, f"{name} figures", [(x0 + s * (i + .5), y + .2, z + d * .42) for i in range(n)], min(h * .68, s * 2.3))


def portal(add, name, x, z, w, spring, n=3, step=.42, s=1.0, gable=None, rows=2, saints=True, h=1.9, plinth=1.1, about=None, curved=True, deep=1.5, field=False):
    """a great door, built before the opening in the wall (w wide, sprung at `spring`, its face z): n orders stepped outward, the carved rows of the
    tympanum `deep` within the wall (0: none; `field`: with a slab behind them, where the wall has none), saints in the jambs under canopies, and `gable` (height, width) of openwork"""
    M = Mesh(); splay(M, w / 2, spring, n, step, .1, s); out = .1 + step * n
    for k in range(n):
        for q in (1, -1): M.lathe([(.16, 0), (.16, plinth * .4), (.09, plinth * .5), (.09, spring - .5), (.17, spring - .15), (.17, spring + .05)], 7, q * (w / 2 + step * k + .06), .1 + step * k + .42)
    M.V = [(a + x, b, c + z) for a, b, c in M.V]; add(name, {**M.part(), **({"_about": about} if about else {})})
    if saints:
        P = [(x + q * (w / 2 + step * (k + .5) + .1), plinth, z + .1 + step * (k + .5) + .36, -q * .6) for k in range(n - 1) for q in (1, -1)]; figures(add, f"{name} saints", P, h)
        add(f"{name} canopies", Mesh().lathe([(.05, -.1), (.32, 0), (.32, .3), (0, .85)], 6).part(at=[[r4(a), r4(plinth + h * 1.08), r4(c), 0] for a, _, c, _ in P])); add(f"{name} feet", Mesh().lathe([(.26, 0), (.26, plinth * .75), (.2, plinth - .1)], 6).part(at=[[r4(a), 0, r4(c), 0] for a, _, c, _ in P]))
    if deep:
        i = w / 2 - .78; rise = (i * i + 2 * i * w / 2) ** .5 - .3; B = Mesh(); pts = []; zt = z - deep + .42; hh = rise / rows
        if field: c = w / 2 + .1; H = [(c - 2 * c * math.cos(PI * j / 24), 2 * c * math.sin(PI * j / 24)) for j in range(9)]; B.rings([[(x + a, spring + b, e) for a, b in H + [(-a, b) for a, b in H[-2::-1]]] for e in (zt - .5, zt - .08)])
        for r in range(rows):
            y = spring + .1 + hh * r; f = max(.3, math.sqrt(max(0, (i + w / 2) ** 2 - (y + hh * .75 - spring) ** 2)) - w / 2); g = math.sqrt(max(.01, (i + w / 2) ** 2 - (y - spring) ** 2)) - w / 2; B.box(x, zt + .05, 2 * g, .3, y - .14, y); m = max(1, int(2 * f / (hh * .4)))
            pts += [(x - f + 2 * f * (j + .5) / m, y, zt + .08) for j in range(m)]
        add(f"{name} tympanum bands", B.part()); figures(add, f"{name} tympanum", pts, hh * .8, kinds=(2, 0))
    if gable:
        G = Mesh(); gh, gw = gable; wimperg(G, x, spring + (w / 2 + step * n) * .55, gw, gh, z + .42 + step * (n - 1), curved=curved, crockets=max(5, round(gh)), foot=True); add(f"{name} gable", G.part())


def onto(M, m, x, z, yaw):
    """the mesh m, told facing +z, set into M at (x, z) facing `yaw`"""
    c, s = math.cos(yaw), math.sin(yaw); o = len(M.V); M.V += [(x + a * c + e * s, b, z - a * s + e * c) for a, b, e in m.V]; M.F += [tuple(i + o for i in f) for f in m.F]; return M


def arcading(x0, x1, y0, y1, n, r=.1):
    """a Norman blind arcade of n round arches on shafts, its wall's face z = 0"""
    m = Mesh(); s = (x1 - x0) / n; ys = y1 - s / 2
    for i in range(n + 1): m.lathe([(r * 1.5, y0), (r, y0 + .25), (r, ys - .2), (r * 1.7, ys)], 6, x0 + s * i, r * .8)
    for i in range(n): bars(m, [(x0 + s * (i + .5) + s / 2 * math.cos(PI * j / 8), ys + s / 2 * math.sin(PI * j / 8)) for j in range(9)], .16, -.04, .2)
    return m


def lisenes(M, x, z, yaw, w, y0, y1, n, hs, depth=.16):
    """the flat strips of a Romanesque wall w wide whose face is at (x, z), n fields, a frieze of little round arches under each height of `hs`"""
    m = Mesh(); s = w / n
    for i in range(n + 1): u = -w / 2 + s * i; m.box(max(-w / 2 + .2, min(w / 2 - .2, u)), depth / 2 - .04, .42, depth + .08, y0, y1)
    for h in hs:
        m.box(0, depth / 2 - .02, w, depth + .16, h - .22, h); q = max(2, round(w / .75)); t = w / q
        for i in range(q): u = -w / 2 + t * (i + .5); bars(m, [(u + t / 2 * math.cos(v), h - .62 + t / 2 * math.sin(v)) for v in (PI * g / 6 for g in range(7))], .13, -.03, depth)
    return onto(M, m, x, z, yaw)


def piers(M, x, z, yaw, w, y0, y1, n, courses=(), pier=(.95, .38), plinth=.7, corbels=.62):
    """a plain wall w wide dressed: flat buttresses between its n bays, a plinth, string courses at the heights `courses`, a table of corbels under the eaves y1 (`corbels` apart; 0: none)"""
    m = Mesh(); s = w / n; d = pier[1]
    for i in range(n + 1): u = max(-w / 2 + pier[0] / 2, min(w / 2 - pier[0] / 2, -w / 2 + s * i)); m.rings([[(u - pier[0] / 2, y, -.04), (u + pier[0] / 2, y, -.04), (u + pier[0] / 2, y, e), (u - pier[0] / 2, y, e)] for y, e in ((y0, d), (y1 - 1.1, d), (y1 - .5, .03))])
    if plinth: m.rings([[(-w / 2, y, -.04), (w / 2, y, -.04), (w / 2, y, e), (-w / 2, y, e)] for y, e in ((y0, .2), (y0 + plinth, .2), (y0 + plinth + .14, .02))])
    for y in courses: m.rings([[(-w / 2, v, -.04), (w / 2, v, -.04), (w / 2, v, e), (-w / 2, v, e)] for v, e in ((y - .2, .04), (y - .1, .2), (y, .2), (y + .1, .03))])
    if corbels: k = max(1, round(w / corbels)); [m.rings([[(u - .11, v, -.04), (u + .11, v, -.04), (u + .11, v, e), (u - .11, v, e)] for v, e in ((y1 - .5, .05), (y1 - .28, .26), (y1 - .18, .26))]) for u in (-w / 2 + w * (i + .5) / k for i in range(k))]; m.box(0, .13, w, .34, y1 - .19, y1)
    return onto(M, m, x, z, yaw)


def downpipes(add, pts, y0, name="downpipes"):
    """lead pipes down a wall: pts [(x, z, yaw, top)...], a hopper head on each, straps to the wall, a shoe at its foot"""
    M = Mesh()
    for x, z, yaw, y1 in pts: m = Mesh(); m.lathe([(.065, y0 + .12), (.065, y1 - .5)], 6, 0, .16).box(0, .15, .36, .26, y1 - .52, y1 - .18, 1, 1).box(0, .24, .15, .3, y0 + .04, y0 + .18); [m.box(0, .1, .24, .2, y, y + .07) for y in [y0 + 1.2 + 2.2 * i for i in range(int((y1 - y0 - 1.8) / 2.2) + 1)]]; onto(M, m, x, z, yaw)
    add(name, {**M.part(), "_about": "the rainwater pipes, with their hopper heads"})
PIPES = {"parts": ["downpipes"], "color": "#70767a", "accent": "#5a6064", "pat": "metal"}


def turned(add, x, z, yaw):
    c, s = math.cos(yaw), math.sin(yaw); return lambda name, d: add(name, {**d, "at": [[r4(x + p[0] * c + p[2] * s), p[1], r4(z - p[0] * s + p[2] * c), r4((p[3] if len(p) > 3 else 0) + yaw)] for p in d.get("at", [[0, 0, 0, 0]])]})


def porch(add, name, x, z, yaw, w, l, h, arch=(3.2, 3.4), niches=(7, 2), about=None, windows=True):
    """(x, z) its middle at the church's wall, out along `yaw`; `niches` (how many, in how many rows) over and beside the arch"""
    A = turned(add, x, z, yaw); t = .9; aw, sp = arch; PT = {"profile": "pointed", "spread": .5}; rise = aw * .71; side = [{"at": 0, "width": 1.5, "sill": 2.0, "springing": 3.8, "head": PT, "glass": True, "tracery": 2}] if windows else []
    A(name, {"type": "enclosure", "plan": {"rect": [r4(w), r4(l)]}, "thickness": t, "height": r4(h), "openings": [], "interior": True, "faces": {"0": [{"at": 0, "width": aw, "sill": 0, "springing": sp, "head": PT, "glass": False}], "1": side, "3": side, "2": [{"at": 0, "width": aw * .8, "sill": 0, "springing": sp * .9, "head": PT, "glass": False}]}, "at": [[0, 0, l / 2 - .02, 0]], **({"_about": about} if about else {})})
    A(f"{name} top", {"type": "box", "width": w - .6, "length": l - .6, "height": .4, "flatRoof": True, "at": [[0, h - .42, l / 2, 0]]}); openrail(A, f"{name} rail", [[(-w / 2 + .15, .2), (-w / 2 + .15, l - .15), (w / 2 - .15, l - .15), (w / 2 - .15, .2)]], h - .02, 1.1)
    M = Mesh(); splay(M, aw / 2, sp, 1, .3, 0, 1.0); M.V = [(a, b, c + l - .05) for a, b, c in M.V]; A(f"{name} arch", M.part())
    n, r = niches; y0 = sp + rise + .9; hh = (h - y0 - .3) / r if r else 0
    for k in range(r): image_wall(A, f"{name} saints {k + 1}", -w / 2 + .5, w / 2 - .5, y0 + hh * k, l, n, hh - .42)
    T_ = Mesh()
    for q in (1, -1): T_.box(q * (w / 2), l, 1.1, 1.1, 0, h * .55).box(q * (w / 2), l - .05, .9, .9, h * .55 - .02, h + .6).lathe([(.62, h + .58), (.45, h + 1.5), (.0, h + 3.4)], 4, q * w / 2, l - .05)
    A(f"{name} buttresses", T_.part())


def raised(add, name, hw, z0, z1, y0, y1, bay, sill, about=None, t=.9, end=True, n=4):
    """a choir's walls carried on upward past the nave's (Perpendicular): tall panelled windows a bay, `end` its east wall too, a lead flat behind a pierced rail; x -hw .. hw, z z0 (east) .. z1"""
    L = z1 - z0; m = max(1, round(L / bay)); s = L / m; M = Mesh(); PT = {"profile": "pointed", "spread": .3}; w = min(s - 1.9, 4.2); h = y1 - y0; spr = h - w * .64 - .8
    op = [{"at": r4(-L / 2 + s * (i + .5)), "width": r4(w), "sill": sill, "springing": r4(spr), "head": PT, "glass": True, "tracery": n} for i in range(m)]; ew = 2 * hw - 3.2
    add(name, {"type": "enclosure", "plan": {"rect": [r4(2 * hw), r4(L)]}, "thickness": t, "height": r4(h), "openings": [], "faces": {"1": op, "3": op, **({"2": [{"at": 0, "width": r4(ew), "sill": sill, "springing": r4(h - ew * .2 - .8), "head": {"profile": "segmental", "rise": r4(ew * .2)}, "glass": True, "tracery": 6}]} if end else {})}, "at": [[0, r4(y0), r4((z0 + z1) / 2), 0]], **({"_about": about} if about else {})})
    add(f"{name} leads", {"type": "box", "width": r4(2 * hw - .5), "length": r4(L - .5), "height": .4, "flatRoof": True, "at": [[0, r4(y1 - .42), r4((z0 + z1) / 2), 0]]}); openrail(add, f"{name} rail", [[(-hw + .2, z1), (-hw + .2, z0 + .2), (hw - .2, z0 + .2), (hw - .2, z1)]], y1 - .02, 1.4)
    for i in range(m + 1):
        for q in (1, -1): M.box(q * (hw + .3), z0 + s * i + (.5 if not i else -.5 if i == m else 0), .8, .9, y0, y1 + .8).lathe([(.6, y1 + .78), (.42, y1 + 1.6), (0, y1 + 3.6)], 4, q * (hw + .3), z0 + s * i + (.5 if not i else -.5 if i == m else 0))
    add(f"{name} buttresses", M.part())


def arm_front(add, P, V, q, zc, flame=True, n=3, saints=True, about=None, rail=True):
    """q -1 the north arm, 1 the south; V: minster.levels(P); what gothic.js puts there (its door, its rose) is reckoned the same way"""
    W = 2 * P["bayLen"] - P["pierT"]; pw = min(5, W / 3); top = V["arcade"] - 1; sp = top - pw / 2 * 3 ** .5; h1 = V["arcade"] + .6; D = min(W - 2.4, V["wall"] - h1 - 1.6); cy = h1 + (V["wall"] - h1) / 2; nm = "north" if q < 0 else "south"
    A = turned(add, q * (P["naveW"] / 2 + P["pierT"] + P["aisleW"] + P["aisleT"] + P["arm"]), zc, q * PI / 2); hw = W / 2 - .5; M = Mesh(); z = -.03; door = min(sp, pw * 1.5)
    portal(A, f"{nm} arm door", 0, 0, pw, sp, n, .36, saints=saints, deep=0, about=about); G = Mesh(); gw = pw + 2 * .36 * n + 1.6; wimperg(G, 0, sp + pw * .35, gw, min(gw * 1.05, cy - sp - pw * .35 - 1.0), .36 * n + .03, foot=True); A(f"{nm} arm gable lace", G.part())
    if top > pw * 2.4: lights(M, -pw / 2 + .1, pw / 2 - .1, pw * 1.95, top - pw * .55, -.9, 4, .13, .5)   # (a tall arch: glass and bars over the door)
    x0 = pw / 2 + .36 * n + .5
    for s in (1, -1):
        lights(M, *sorted((s * x0, s * hw)), 1.0, h1 - .2, z, max(1, round((hw - x0) / .9)), .14, .32, flame)
        if hw - D / 2 > .9: lights(M, *sorted((s * (D / 2 + .25), s * hw)), h1 + .2, V["wall"] - .5, z, max(1, round((hw - D / 2) / 1.0)), .14, .34, flame)
    if flame: g = hw * .5; lights(M, -g, g, V["wall"] + 1.3, V["wall"] + 1.3 + g * .8, z, max(3, round(g * 1.6)), .14, .32); lights(M, -g * .42, g * .42, V["wall"] + 1.5 + g * .8, V["wall"] + 1.5 + g * 1.5, z, 2, .14, .32)
    bars(M, [(-hw, h1 - .1), (hw, h1 - .1)], .4, z, .5); A(f"{nm} arm lace", M.part())
    if flame and P.get("transeptRose", True): flame_rose(A, f"{nm} rose lace", 0, cy, -.2, D / 2)
    if rail: openrail(A, f"{nm} arm rail", [[(-hw, .1), (hw, .1)]], V["wall"] - .15, 1.1)
