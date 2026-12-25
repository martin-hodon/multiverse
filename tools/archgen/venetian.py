# THE VENETIAN GOTHIC (L2 style library, 2026-12-22, written for the Doge's Palace -- doges_palace.py): the gotico fiorito
# of the Venetian palace front, made from the engine's walls, columns, boxes, screens and pinnacles. Any Venetian
# palazzo (Ca' d'Oro, Ca' Foscari, Palazzo Pisani-Moretta), a Gothic loggia, a court's arcades can use it.
#
#   frame(a, b)           a run's length, its unit direction and its OUTWARD normal (-dz, dx): a front is walked with the
#                         outside on its left hand in the plan (x east, z south): the south front west -> east, a west
#                         front north -> south, an east front south -> north, a north front east -> west
#   arcade(...)           AN ARCADE ON COLUMNS along a front: n bays, a column (shaft without a base -- the Molo's are
#                         sunk to their necks by the raised paving --, a flaring capital, a square abacus) at every
#                         inner bay line, a half pier at each end, and over them the ARCH BAND, a wall springing from the
#                         abaci with an arch per bay cut from its foot -- pointed (the portico), ogee (the loggia), round
#                         (a Renaissance court). Optional: QUATREFOILS pierced in the band over every column (the loggia's
#                         roundels), a PARAPET between the columns (a loggia's), square PIERS instead of columns.
#   merlons(...)          the white Venetian CRESTING: a row of leaf-shaped merlons (a `screen`: shoulders, two side horns,
#                         a spike) along a front's top
#   rope_corner(...)      the twisted rope colonnette (a `column` with `twist`) up a corner of the wall
#   balcony(...)          a BALCONY-WINDOW's dress: the slab on its corbels, its parapet, the two pinnacled piers flanking
#                         the window up past the cornice, the crowning gable (a `screen`) and its statue
#   covered_bridge(...)   an enclosed bridge between two walls over water (the Bridge of Sighs): arched under, a corridor
#                         walked inside on its own deck, small barred windows, a roof slab and cornice
#   row(...)              a centred row of openings every `every` metres, leaving out the places given (a door's)
# Numbers are metres; every function takes `add(name, part)` from the generator.
import math
from geom import wall_line_at

r4 = lambda v: round(v, 4)
GOTH = {"profile": "pointed", "spread": 1.0}             # the portico's equilateral arch
OGEE = {"profile": "ogee", "bulge": 1.0, "neck": 0.7, "seg": 8}    # the loggia's ogee: the curve leaves the capital upright
FOIL = {"profile": "trefoil", "lobe": 0.45, "seg": 9}            # a trefoil head over a trefoil foot is a QUATREFOIL
ROUND = {"profile": "semicircular"}


def rise(a, head):
    """how high a head over a half-span a rises (as profiles.js strikes it)"""
    p = head.get("profile")
    if p == "pointed": return a * math.sqrt(1 + 2 * head.get("spread", 1.0))
    if p == "ogee":                                       # (the bulb's circle about the axis, the neck's touching it, ending on the axis)
        R1, R2 = a * head.get("bulge", 1.0), a * head.get("neck", .7)
        return math.sqrt((R1 + R2) ** 2 - (R2 - (R1 - a)) ** 2) if head.get("bulge", 1.0) != 1.0 else math.sqrt((R1 + R2) ** 2 - R2 ** 2)
    if p == "segmental": return head.get("rise", a * .5)
    if p == "flat": return 0.0
    return a


def frame(a, b):
    L = math.dist(a, b); dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    return L, (dx, dz), (-dz, dx)


def pt(a, d, n, s, o=0.0):
    """the point s along a -> b and o out (negative: in) from it"""
    return (a[0] + d[0] * s + n[0] * o, a[1] + d[1] * s + n[1] * o)


def yaw_of(d):
    return math.atan2(-d[1], d[0])


def band(add, name, a, b, t, y0, h, tiers, about=None, **kw):
    """a wall t thick whose OUTER face is on a -> b (the outside on the left of the way): tiers [{h, openings}]"""
    L, d, n = frame(a, b)
    A, B = pt(a, d, n, 0, -t / 2), pt(a, d, n, L, -t / 2)
    L_, at_ = wall_line_at(A, B, t, y0)
    p = {"type": "wall", "width": r4(L_), "height": r4(h), "thickness": t, "tiers": tiers, "at": [at_], **kw}
    if about: p["_about"] = about
    add(name, p)
    return L


def row(L, every, w, sill, spr, head, skip=(), end=1.5, **kw):
    """openings centred along a face L long, one every `every`, at least `end` from its ends; `skip` [(at, width)] places
    (from the middle) kept clear -- a door's, a balcony's"""
    k = max(0, int((L - 2 * end) / every + 1e-6))
    out = []
    for i in range(k + 1 if k else 0):
        x = -k * every / 2 + i * every
        if abs(x) > L / 2 - end - w / 2 + 1e-6: continue
        if any(abs(x - s) < (sw + w) / 2 + .4 for s, sw in skip): continue
        o = {"at": r4(x), "width": w, "sill": sill, "springing": spr, "head": head, **kw}
        out.append(o)
    return out


def arcade(add, name, a, b, n, y0, top, *, r, shaft, cap, t=0.8, head=GOTH, sides=12, piers=None, ends=(True, True),
           quatre=None, parapet=None, open_bays=(), about=None):
    """AN ARCADE of n bays along the front a -> b (its outer face on the line), standing at y0, its band up to `top`:
    columns of radius r, `shaft` tall, a capital `cap` (its abacus the top 30 %) -- or `piers` (their width along the
    front: square piers, a Renaissance arcade) -- and the band's arches springing from the abaci. `ends`: a half pier at
    the start / the end (leave one out where another front's band runs past the corner). `quatre` {d, y}: a quatrefoil
    roundel d across, its middle y over the band's foot, pierced over every column. `parapet` {h, t}: a low wall
    between the columns, not in `open_bays` (a stair arrives there). Returns {cols, bay, spring, L, yaw}."""
    L, d, nn = frame(a, b)
    bay = L / n; yaw = r4(yaw_of(d)); spring = shaft + cap
    cw = piers if piers else 2 * r * 1.25
    w = bay - cw
    cols = [pt(a, d, nn, bay * k, -t / 2) for k in range(1, n)]
    if piers:
        add(f"{name} piers", {"type": "box", "width": r4(cw), "length": t, "height": r4(spring), "at": [[r4(x), r4(y0), r4(z), yaw] for x, z in cols],
                              "_about": "the arcade's square piers"})
    elif cols:
        add(f"{name} columns", {"type": "column", "radius": r, "height": r4(shaft), "sides": sides, "at": [[r4(x), r4(y0), r4(z), 0] for x, z in cols],
                                "_about": "the columns, no bases"})
        add(f"{name} capitals", {"type": "column", "radius": r4(r * 1.02), "height": r4(cap * .7), "sides": sides, "taper": 1.3,
                                 "at": [[r4(x), r4(y0 + shaft), r4(z), 0] for x, z in cols], "_about": "the foliate capitals"})
        add(f"{name} abaci", {"type": "box", "width": r4(cw), "length": r4(max(cw, t)), "height": r4(cap * .3),
                              "at": [[r4(x), r4(y0 + shaft + cap * .7), r4(z), yaw] for x, z in cols]})
    ew = cw / 2
    ep = [pt(a, d, nn, ew / 2, -t / 2)] if ends[0] else []
    ep += [pt(a, d, nn, L - ew / 2, -t / 2)] if ends[1] else []
    if ep:
        add(f"{name} end piers", {"type": "box", "width": r4(ew), "length": t, "height": r4(spring), "at": [[r4(x), r4(y0), r4(z), yaw] for x, z in ep]})
    ops = [{"at": r4(-L / 2 + bay * (i + .5)), "width": r4(w), "sill": 0, "springing": 0, "head": head, "glass": False} for i in range(n)]
    tiers = [{"openings": ops}]
    if quatre and quatre.get("ring"):                    # (the pierced tracery: bars, not a wall with holes -- see lace())
        lace(add, name, a, b, n, y0 + spring, top, cw, head, t=t, **{k: v for k, v in quatre.items() if k != "ring"}, about=about)
        quatre = None; tiers = None
    elif quatre:                                            # (in a tier of their own over the arches' crowns: openings may not overlap)
        q = quatre["d"]; hs = r4(rise(w / 2, head) + .1)
        if quatre["y"] - q / 2 < hs: raise ValueError(f"{name}: the quatrefoils reach down among the arches")
        tiers = [{"h": hs, "openings": ops}, {"openings": [{"at": r4(-L / 2 + bay * k), "width": q, "sill": r4(quatre["y"] - hs), "springing": r4(quatre["y"] - hs),
                                                             "head": FOIL, "foot": FOIL, "glass": False} for k in range(1, n)]}]
    if tiers is not None:
        band(add, f"{name} band", a, b, t, r4(y0 + spring), r4(top - y0 - spring), tiers, about=about, glass=False)
    if parapet and parapet.get("open"):                   # (an open BALUSTRADE: small colonnettes under a rail)
        ph, k_ = parapet.get("h", .95), parapet.get("posts", 4)
        rails, posts = [], []
        for i in range(n):
            if i in open_bays: continue
            s0 = bay * i + (r if i > 0 else ew); s1 = bay * (i + 1) - (r if i < n - 1 else ew)
            x, z = pt(a, d, nn, (s0 + s1) / 2, -t / 2)
            rails.append((r4(s1 - s0), [r4(x), r4(y0 + ph - .14), r4(z), yaw]))
            for j in range(k_):
                q = pt(a, d, nn, s0 + (s1 - s0) * (j + 1) / (k_ + 1), -t / 2)
                posts.append([r4(q[0]), r4(y0), r4(q[1]), r4(q[0]), r4(y0 + ph - .14), r4(q[1])])
        add(f"{name} balusters", {"type": "bars", "lines": posts, "w": .11, "h": .11, "caps": False, "kind": "moulding", "at": [[0, 0, 0, 0]],
                                  "_about": "the balustrade's colonnettes"})
        for Lw in sorted({g[0] for g in rails}):
            add(f"{name} rail {Lw}", {"type": "box", "width": Lw, "length": .26, "height": .14, "at": [g[1] for g in rails if g[0] == Lw]})
    elif parapet:
        ph, pt_ = parapet.get("h", .95), parapet.get("t", .3)
        inner, ends_ = [], []
        for i in range(n):
            if i in open_bays: continue
            s0 = bay * i + (r if i > 0 else ew); s1 = bay * (i + 1) - (r if i < n - 1 else ew)
            (x, z) = pt(a, d, nn, (s0 + s1) / 2, -t / 2)
            at_ = [r4(x + pt_ / 2 * nn[0]), r4(y0), r4(z + pt_ / 2 * nn[1]), yaw]   # (a wall's placement is its face)
            (inner if 0 < i < n - 1 else ends_).append((r4(s1 - s0), at_))
        for k, grp in enumerate((inner, ends_)):
            for Lw in sorted({g[0] for g in grp}):
                ats = [g[1] for g in grp if g[0] == Lw]
                add(f"{name} parapet{'' if k == 0 else ' end'} {Lw}", {"type": "wall", "width": Lw, "height": ph, "thickness": pt_, "at": ats,
                                                                       "_about": "the parapet between the columns"})
    return {"cols": cols, "bay": bay, "spring": y0 + spring, "L": L, "yaw": yaw}


def head_half(m, a, y0, head, n=4):
    """the RIGHT half of an arch over (m - a .. m + a) springing at y0, from the springing to the crown: [(s, y)]"""
    p = head.get("profile")
    if p == "ogee":                                       # (bulge 1: the bulb about the middle, the neck's circle out to the tip)
        R2 = a * head.get("neck", .7); yt = math.sqrt((a + R2) ** 2 - R2 ** 2)
        th = math.atan2(yt, R2)                            # (the touching point's bearing from the bulb's centre)
        c = [(m + a * math.cos(th * i / 2), y0 + a * math.sin(th * i / 2)) for i in range(3)]
        t0 = math.atan2(a * math.sin(th) - yt, a * math.cos(th) - R2)
        t1 = -math.pi
        cc = [(m + R2 + R2 * math.cos(t0 + (t1 - t0) * i / 2), y0 + yt + R2 * math.sin(t0 + (t1 - t0) * i / 2)) for i in range(1, 3)]
        return c + cc
    if p == "pointed":
        sp = head.get("spread", 1.0); R = a * (1 + sp); e = math.acos(sp / (1 + sp)); n = 3
        return [(m - sp * a + R * math.cos(e * i / n), y0 + R * math.sin(e * i / n)) for i in range(n + 1)]
    return [(m + a * math.cos(math.pi / 2 * i / n), y0 + a * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]


def lace(add, name, a, b, n, ys, top, cw, head, *, t=.8, strip=.45, bar=.16, depth=.35, foil=True, ring_sides=8, about=None):
    """THE VENETIAN LOGGIA'S TRACERY as a pierced plate of stone BARS (`bars`, centred on the columns' line, `depth` thick):
    the arch over every bay springing from the abaci at ys, a RING over every column interlocking with the arches either
    side of it (as large as fits under the strip: its bar touches both arches' bars and the strip), a QUATREFOIL inside each
    ring (`foil`), the spandrels round them open; over it all only a solid STRIP `strip` tall (a wall t thick, carrying
    the wall above). The tracery that makes the Doge's Palace's loggia read as lace."""
    L, d, nn = frame(a, b); bay = L / n; w = bay - cw; ah = w / 2
    ytop = top - strip
    halves = []
    for i in range(n):
        m = bay * (i + .5)
        R = head_half(m, ah, ys, head)
        halves.append([(2 * m - s_, y) for s_, y in R])   # (the left half, mirrored: from its springing up)
        halves.append(R)
    def mind(sx, sy, pts):
        best = 9e9
        for (s0, y0_), (s1, y1_) in zip(pts, pts[1:]):
            dx, dy = s1 - s0, y1_ - y0_; L2 = dx * dx + dy * dy or 1e-9
            u = max(0, min(1, ((sx - s0) * dx + (sy - y0_) * dy) / L2))
            best = min(best, math.hypot(sx - s0 - u * dx, sy - y0_ - u * dy))
        return best
    tip = max(y for h in halves for _, y in h)
    if tip > ytop - .05: raise ValueError(f"{name}: the arches reach into the strip")
    to3 = lambda s_, y: [r4(c) for c in (*pt(a, d, nn, s_, -t / 2)[:1], y, pt(a, d, nn, s_, -t / 2)[1])]
    # (each half starts with a short level run over its abacus, so that it lies ON the capital, not just touches it)
    def foot(h):
        (s0, y0_), (s1, _) = h[0], h[-1]; out = -1 if s1 > s0 else 1
        return [(s0 + out * min(.2, cw / 2), y0_ + bar / 2), (s0, y0_ + bar / 2)] + h[1:]
    arches = [[to3(s_, y) for s_, y in foot(h)] for h in halves]
    paths = []
    # the rings: over each inner column, the largest whose top touches the strip and whose bar meets the arches'
    rings = []
    for k in range(1, n):
        sx = bay * k; near = halves[2 * k - 1] + []          # (the arches left and right of the column)
        lo, hi = .15, (ytop - ys) / 2
        for _ in range(30):
            R = (lo + hi) / 2
            dmin = min(mind(sx, ytop - R, halves[2 * k - 1]), mind(sx, ytop - R, halves[2 * k]))
            if dmin > R: lo = R
            else: hi = R
        R = lo; yc = ytop - R; rings.append((sx, yc, R))
        paths.append([to3(sx + R * math.cos(2 * math.pi * j / ring_sides), yc + R * math.sin(2 * math.pi * j / ring_sides)) for j in range(ring_sides + 1)])
        if foil:
            fp = []                                       # (four lobes: circles on the axes, each touching the ring inside)
            Rq = R - bar; rl = Rq * .44; c = Rq - rl
            tq = (c + math.sqrt(2 * rl * rl - c * c)) / 2  # (where two neighbouring lobes cross, outward: the cusp on the diagonal)
            for q in range(4):
                th0 = math.atan2(tq - 0, tq - c)          # (the cusp's bearing from the lobe's centre, the lobe at (c, 0))
                for j in range(3):
                    a_ = -th0 + 2 * th0 * j / 3 + math.pi / 2 * q
                    cx_, cy_ = c * math.cos(math.pi / 2 * q), c * math.sin(math.pi / 2 * q)
                    fp.append(to3(sx + cx_ + rl * math.cos(a_), yc + cy_ + rl * math.sin(a_)))
            fp.append(fp[0])
            paths.append(fp)
    add(f"{name} arches", {"type": "bars", "paths": arches, "w": bar, "h": depth, "caps": False, "kind": "moulding", "at": [[0, 0, 0, 0]],
                           "_about": "the loggia's arches, standing on the capitals"})
    add(f"{name} tracery", {"type": "bars", "paths": paths, "w": bar, "h": depth, "caps": False, "kind": "moulding", "at": [[0, 0, 0, 0]],
                            "_about": about or "the loggia's TRACERY: the interlocking rings, the quatrefoils -- the spandrels pierced"})
    band(add, f"{name} strip", a, b, t, r4(ytop), r4(strip), [{"openings": []}], about="the solid strip over the tracery, under the string course")
    return rings


MERLON = [[-.5, 0], [.5, 0], [.5, .55], [.64, .78], [.3, .82], [.24, 1.2], [.1, 1.42], [0, 1.95], [-.1, 1.42], [-.24, 1.2], [-.3, .82], [-.64, .78], [-.5, .55]]


def merlons(add, name, a, b, y, *, every=1.85, t=.3, scale=1.0, end=.6, about=None):
    """the white merlons along a -> b at y (their faces on the line, t behind), one every `every`"""
    L, d, n = frame(a, b); yaw = r4(yaw_of(d))
    k = max(1, int((L - 2 * end) / every)); st = (L - 2 * end) / k
    ats = []
    for i in range(k + 1):
        x, z = pt(a, d, n, end + st * i, 0)
        ats.append([r4(x), r4(y), r4(z), yaw])
    p = {"type": "screen", "outline": [[r4(u * scale), r4(v * scale)] for u, v in MERLON], "t": t, "at": ats}
    if about: p["_about"] = about
    add(name, p)
    return len(ats)


def rope_corner(add, name, pts, y0, h, r=.2, about=None):
    """the twisted rope moulding up a building's corners: a cable colonnette at each of `pts`"""
    p = {"type": "column", "radius": r, "height": r4(h), "sides": 8, "twist": {"lobes": 3, "depth": .2, "turns": max(2, round(h / 2.4)), "rows": 6},
         "at": [[r4(x), r4(y0), r4(z), 0] for x, z in pts]}
    if about: p["_about"] = about
    add(name, p)


def balcony(add, name, a, b, s, y, *, w, depth=1.3, pier_h=12.0, gable_h=3.2, gable_y=None, statue=None, about=None):
    """a BALCONY-WINDOW's dress on the front a -> b at s along it, its floor at y: the slab `w` wide `depth` out on three
    corbels, a parapet round it, the two pinnacled piers flanking the window, standing on the slab (`pier_h`), a crowning
    gable (screen) `gable_h` tall with its foot at `gable_y`; `statue` a marker dict set on the gable's point"""
    L, d, n = frame(a, b); yaw = r4(yaw_of(d))
    c = pt(a, d, n, s, depth / 2)
    add(f"{name} slab", {"type": "box", "width": r4(w), "length": depth, "height": .35, "at": [[r4(c[0]), r4(y - .35), r4(c[1]), yaw]],
                         "cantilever": True, "_about": about or "the balcony, carried out on its corbels"})
    cb = [pt(a, d, n, s + k * (w / 2 - .4), depth * .35) for k in (-1, 0, 1)]
    add(f"{name} corbels", {"type": "box", "width": .45, "length": r4(depth * .7), "height": .7, "at": [[r4(x), r4(y - 1.05), r4(z), yaw] for x, z in cb],
                            "cantilever": True})
    fr = pt(a, d, n, s, depth - .12)
    add(f"{name} parapet", {"type": "wall", "width": r4(w), "height": 1.0, "thickness": .22, "at": [[r4(fr[0] + .11 * n[0]), r4(y), r4(fr[1] + .11 * n[1]), yaw]],
                            "cantilever": True})
    ps = [pt(a, d, n, s + k * (w / 2 - .3), .3) for k in (-1, 1)]
    add(f"{name} piers", {"type": "box", "width": .5, "length": .5, "height": r4(pier_h), "at": [[r4(x), r4(y), r4(z), yaw] for x, z in ps], "cantilever": True,
                          "_about": "the slender piers flanking the window"})
    add(f"{name} pinnacles", {"type": "pinnacle", "w": .6, "h": 1.2, "s": 2.6, "sides": 4, "crockets": 2, "at": [[r4(x), r4(y + pier_h), r4(z), yaw] for x, z in ps]})
    gy = gable_y if gable_y is not None else y + pier_h - gable_h * .6
    gw = w - 1.2
    G = [[-gw / 2, 0], [gw / 2, 0], [gw / 2 * .8, gable_h * .35], [gw / 2 * .3, gable_h * .7], [0, gable_h], [-gw / 2 * .3, gable_h * .7], [-gw / 2 * .8, gable_h * .35]]
    g = pt(a, d, n, s, .3)
    add(f"{name} gable", {"type": "screen", "outline": [[r4(u), r4(v)] for u, v in G], "t": .3, "at": [[r4(g[0]), r4(gy), r4(g[1]), yaw]],
                          "_about": "the crowning ogee gable"})
    if statue is not None:
        st = dict(statue); st["at"] = [[r4(g[0] - .15 * n[0]), r4(gy + gable_h), r4(g[1] - .15 * n[1]), 0]]
        add(f"{name} statue", st)


def covered_bridge(add, name, a, b, w, y_floor, *, H=2.6, drop=3.0, rise=1.8, t=.45, windows=2, grille="bars", dress=None, about=None):
    """an ENCLOSED BRIDGE from a to b (the middles of its ends, on the two walls' faces), `w` wide: its corridor floor at
    y_floor, `H` of headroom; the arch under it springs `drop` below the floor and rises `rise`; side walls `t` thick
    with `windows` small barred windows each (`grille`: their tracery style); a roof slab, a cornice. The corridor is walked
    on its deck. `dress` ({arch, crown}) adds the Bridge of Sighs' Baroque dress: end pilasters, a rusticated band of
    voussoirs round the arch `arch` wide, a curved top `crown` tall over the cornice, volutes at its ends."""
    L, d, n = frame(a, b); yaw = r4(yaw_of(d))
    y0 = y_floor - drop
    arch = {"at": 0, "width": r4(L - .6), "sill": 0, "springing": 0, "head": {"profile": "segmental", "rise": rise}, "glass": False}
    mid = pt(a, d, n, L / 2)
    side = [pt(a, d, n, L / 2, k * (w / 2 - t / 2)) for k in (-1, 1)]
    wins = [{"at": r4(-L / 2 + L * (i + 1) / (windows + 1)), "width": .9, "sill": .9, "springing": 2.0, "head": {"profile": "flat"},
             "tracery": {"style": grille}} for i in range(windows)]
    # (a wall stands behind its face: its middle on the line is its face moved half the thickness out)
    add(f"{name} sides", {"type": "wall", "width": r4(L), "height": r4(drop + H), "thickness": t, "tiers": [{"h": r4(drop), "openings": [arch]}, {"openings": wins}],
                          "at": [[r4(x + t / 2 * math.sin(yaw)), r4(y0), r4(z + t / 2 * math.cos(yaw)), yaw] for x, z in side[1:]] +
                                [[r4(x - t / 2 * math.sin(yaw)), r4(y0), r4(z - t / 2 * math.cos(yaw)), r4(yaw + math.pi)] for x, z in side[:1]],
                          "_about": about or "the bridge's side walls, arched under"})
    di = w - 2 * t
    add(f"{name} deck", {"type": "wall", "width": r4(L), "height": r4(drop), "thickness": r4(di), "tiers": [{"openings": [arch]}],
                         "at": [[r4(mid[0] + di / 2 * math.sin(yaw)), r4(y0), r4(mid[1] + di / 2 * math.cos(yaw)), yaw]],
                         "_about": "the deck: the arch's spandrels filled to the corridor's floor"})
    add(f"{name} roof", {"type": "box", "width": r4(L), "length": r4(w), "height": .4, "at": [[r4(mid[0]), r4(y_floor + H), r4(mid[1]), yaw]]})
    add(f"{name} cornice", {"type": "box", "width": r4(L - .2), "length": r4(w + .4), "height": .3, "at": [[r4(mid[0]), r4(y_floor + H + .4), r4(mid[1]), yaw]]})
    if dress:                                             # (the Baroque dress of the Bridge of Sighs, on both faces)
        yt = y_floor + H + .7; ar = dress.get("arch", .5)
        out = [(k, pt(a, d, n, 0, k * w / 2)) for k in (-1, 1)]
        # the end PILASTERS, the full height, proud of each face
        pa = [pt(a, d, n, s_, k * (w / 2 + .1)) for k in (-1, 1) for s_ in (.35, L - .35)]
        add(f"{name} pilasters", {"type": "box", "width": .6, "length": .2, "height": r4(yt - y0), "at": [[r4(x), r4(y0), r4(z), yaw] for x, z in pa]})
        # the RUSTICATED band round the arch (voussoirs): bars on each face along the extrados
        hw = (L - .6) / 2; R = (hw * hw + rise * rise) / (2 * rise); e = math.asin(hw / R)
        arc = [(L / 2 + R * math.sin(-e + 2 * e * i / 8), y0 + rise - R + R * math.cos(-e + 2 * e * i / 8)) for i in range(9)]
        paths = []
        for k in (-1, 1):
            paths.append([[r4(c) for c in (pt(a, d, n, s_, k * (w / 2 + .05))[0], y + ar / 2, pt(a, d, n, s_, k * (w / 2 + .05))[1])] for s_, y in arc])
        add(f"{name} voussoirs", {"type": "bars", "paths": paths, "w": ar, "h": .18, "caps": True, "kind": "moulding", "at": [[0, 0, 0, 0]],
                                  "_about": "the rusticated band of voussoirs round the arch"})
        # the curved top over the cornice, a volute at each end
        Lc = L - .4; hc = dress.get("crown", .8)
        top = [[-Lc / 2, 0]] + [[Lc / 2 * math.cos(math.pi * i / 6) * -1, .3 + (hc - .3) * math.sin(math.pi * i / 6)] for i in range(7)] + [[Lc / 2, 0]]
        top = [top[0]] + top[1:-1] + [top[-1]]
        for k, (x, z) in out:
            c = pt(a, d, n, L / 2, k * (w / 2 - .15))
            add(f"{name} crown {'l' if k < 0 else 'r'}", {"type": "screen", "outline": [[r4(u), r4(v)] for u, v in top], "t": .3,
                                                          "at": [[r4(c[0]), r4(yt), r4(c[1]), r4(yaw if k > 0 else yaw + math.pi)]]})
        vo = [[.35 * math.cos(2 * math.pi * j / 8), .35 + .35 * math.sin(2 * math.pi * j / 8)] for j in range(8)]
        vs = [pt(a, d, n, s_, k * (w / 2 + .05)) for k in (-1, 1) for s_ in (.4, L - .4)]
        add(f"{name} volutes", {"type": "screen", "outline": [[r4(u), r4(v)] for u, v in vo], "t": .3,
                                "at": [[r4(x), r4(yt), r4(z), r4(yaw)] for x, z in vs]})
    return L
