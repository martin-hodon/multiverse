"""quadlib2.py -- more shared mammal anatomy on top of quadlib (quadlib stays the base; this adds builders the second
mammal batch needed). Same look: flat fills, outlines in the fill's own dark, patterns clipped to their body.

  quad(p, fur, ...)                     a whole standing quadruped in the usual order: shadow, far legs, tail, body
                                        (torso: body + neck as one outline, pattern clipped in), near legs, things
                                        behind the head (far horn, ears), the head -- returns the head's points
                                        plus body / legs / F
  under(p, by, col, slope=)             (inside a clip) the pale or dark underside below the line y = by
  drop_ear(p, F, col, ...)              a hanging ear (dog, goat)
  fringe(top, depth, n, seed=)          a closed outline: the curve `top` and a ragged edge `depth` px to its right
                                        side (a mane, a cape, a dewlap fringe) -- for Pic.shape
  quills(p, base, L, col, tip=)         spines along a curve, each leaning back (hedgehog, echidna)
  whiskers(p, at, col, n=, L=)          a few fine whiskers fanning forward from the muzzle
  hop_leg(p, hip, r, heel, toe, col)    a hopper's hind leg: the big thigh, the shank down to the heel, the long foot
                                        flat on the ground (kangaroo, jerboa, galago, hare)
  ringed(p, d, pts, col, n=, w=)        bands across a tail (lemur, raccoon kind) clipped to its outline d
  palm_antler(p, base, palm, tines, w, col)   a palmate antler: a beam into a broad palm with tines on its rim
  scutes(p, d, box, col, rim, r=)       glyptodon / armadillo rosettes: small round plates in a hex grid
  branch(p, pts, w, col=)               a branch to perch a climber on
"""
import math, random, re
from core import GROUND, shade, outline, mix, f
from quadlib import (chain_d, HEADS, legs4, leg, tail, torso, neck_pts, head, ear, strand, strand_d, clipped, rsmooth, resample,
                     lerp, oval, dot, _unit)

G = GROUND
try:
    from quadlib import belly as _belly
except ImportError:          # (an older quadlib: no underside tag)
    from contextlib import nullcontext
    _belly = lambda p: nullcontext()


def quad(p, fur, *, ftop, htop, ffx, hfx, rump, withers, chest, belly, F, kind="cervid", hk=None, back=(), tuck=0.0,
         sag=0.0, hump=0.0, crest=3.0, buttock=None, wf=22, wh=30, lowf=None, lowh=None, hock=None, walk=0, spread=10,
         far=None, legcol=None, legkind="hoof", hkind=None, foot_=None, fcol=None, claws=None, tail_pts=None,
         tail_w=(6, 4), tuft=None, tuft_len=None, tail_col=None, shadow=(124, 176), pattern=None, near_pat=None,
         behind=None, eye=True, nose=True, mouth=True, hcol=None, iris="#1d1a18", tail_fn=None):
    """a standing quadruped drawn whole; pattern(body d) draws inside the body's clip, near_pat((front, hind)) after
    the near legs, behind(F) before the head (far ear, far horn); returns head() points + body, legs, F"""
    if shadow: p.shadow(*shadow)
    lc = legcol or fur
    near = legs4(p, legkind, ftop, htop, ffx, hfx, lc, far=far, wf=wf, wh=wh, lowf=lowf, lowh=lowh, hock=hock, walk=walk,
                 spread=spread, hkind=hkind, foot_=foot_, fcol=fcol, claws=claws)
    if tail_fn: tail_fn()
    if tail_pts: tail(p, tail_pts, *tail_w, tail_col or fur, tuft=tuft, tuft_len=tuft_len)
    k = {**HEADS[kind], **(hk or {})}
    nape, throat = neck_pts(F, k)
    body = torso(rump, withers, chest, belly, nape=nape, throat=throat, back=back, tuck=tuck, sag=sag, crest=crest,
                 buttock=buttock, hump=hump)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        if pattern: pattern(body)
    legs = near(body)
    if near_pat: near_pat(legs)
    if behind: behind(F)
    h = head(p, F, hcol or fur, kind, eye=eye, nose=nose, mouth=mouth, iris=iris, **(hk or {}))
    h.update(body=body, legs=legs, F=F)
    return h


def hair_tail(p, root, tip, w, col, bend=-.12, strands=3):
    """a long hair tail (horse, zebra): a bent leaf from the root at the rump to the tip, widest low, with a few hair
    lines"""
    d = p.leaf(root, tip, w, col, bend=bend, round_=.62)
    with p.clip(d):
        for i in range(strands):
            o = (i - (strands - 1) / 2) * w * .22
            a, b = lerp(root, tip, .25), lerp(root, tip, .92)
            p.stroke(rsmooth([(a[0] + o * .4, a[1]), ((a[0] + b[0]) / 2 + o + bend * 40, (a[1] + b[1]) / 2), (b[0] + o, b[1])],
                             closed=False), shade(col, .18), 1.4)
    return d


def small(p, fur, body_pts, *, ftop, htop, ffx, hfx, F, kind="rodent", hk=None, wf=14, wh=22, legkind="short", hkind=None,
          spread=8, claws=None, legcol=None, far=None, fcol=None, foot_=None, lowf=None, lowh=None, gy=G, pale=None, by=None,
          slope=-6, tail_fn=None, shadow=None, pattern=None, near_pat=None, behind=None, eye=False, nose=True, mouth=True,
          hcol=None):
    """a small round-bodied animal (rodents, shrews, hyraxes): legs4, tail_fn(), the body through body_pts with the
    pale underside below y = by and pattern(body d), the near legs, behind(F), the head -- returns head() points +
    body, legs, F"""
    if shadow: p.shadow(*shadow)
    near = legs4(p, legkind, ftop, htop, ffx, hfx, legcol or fur, far=far, wf=wf, wh=wh, lowf=lowf, lowh=lowh, spread=spread,
                 hkind=hkind, foot_=foot_, fcol=fcol, claws=claws, gy=gy)
    if tail_fn: tail_fn()
    body = rsmooth(body_pts)
    with clipped(p, body, fur):
        p.path(body, fur, line=False)
        if pale: under(p, by, pale, slope)
        if pattern: pattern(body)
    legs = near(body)
    if near_pat: near_pat(legs)
    if behind: behind(F)
    h = head(p, F, hcol or fur, kind, eye=eye, nose=nose, mouth=mouth, **(hk or {}))
    h.update(body=body, legs=legs, F=F)
    return h


def under(p, by, col, slope=0.0, x0=-20, x1=276, depth=120):
    """(inside a clip) everything below the line from (x0, by) to (x1, by + slope), filled col -- tagged as the
    underside (quadlib.belly), so the near legs' tops leave it out"""
    with _belly(p): p.path(rsmooth([(x0, by), ((x0 + x1) / 2, by + slope * .5 + 2), (x1, by + slope), (x1, by + depth), (x0, by + depth)], t=.5),
           col, line=False)


def drop_ear(p, F, col, u=.2, L=.55, w=.3, swing=.12, inner=None):
    """a hanging ear from the crown at u, L (in head lengths) down the side of the head, swinging back by swing"""
    a = F(u, -.28)
    b = F(u - swing, -.28 + L)
    p.leaf(a, b, F.len(w), col, round_=.62)
    if inner: p.leaf(lerp(a, b, .15), lerp(a, b, .75), F.len(w * .45), inner, round_=.6, line=False)


def fringe(top, depth, n=8, seed=1, jag=.5):
    """the outline of a hair sheet: the curve `top` (points, in order) and back along a ragged hem offset `depth` px to
    the right of its direction of travel (going right to left along a neck's crest, that is UP; left to right, down)"""
    rng = random.Random(seed)
    P = resample(top, 3)
    m = len(P)
    hem = []
    for i in range(n + 1):
        s = i / n * (m - 1)
        k = min(int(s), m - 2)
        x, y = lerp(P[k], P[k + 1], s - k)
        dx, dy = _unit(P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1])
        nx, ny = -dy, dx
        dd = depth * (rng.uniform(.9, 1.3) if i % 2 == 0 else rng.uniform(1 - jag, 1 - jag * .5))
        hem.append((x + nx * dd, y + ny * dd, 0) if i % 2 == 0 else (x + nx * dd, y + ny * dd))
    return [(x, y) for x, y in top] + hem[::-1]


def quills(p, base, L, col, tip=None, w=5.0, lean=.55, seed=1, every=7.0, line=True):
    """spines rooted along the curve `base` (rear to front), each L px (+-20 %), sticking out of the curve's upper side
    and leaning back by `lean`; tip: the dark (or pale) tip colour"""
    rng = random.Random(seed)
    P = resample(base, 6)
    out = []
    acc = 0
    for i in range(1, len(P)):
        (x0, y0), (x1, y1) = P[i - 1], P[i]
        seg = math.hypot(x1 - x0, y1 - y0)
        dx, dy = _unit(x1 - x0, y1 - y0)
        nx, ny = dy, -dx                       # the outward (upper) side when the curve runs rear -> front
        t = acc
        while t < seg:
            x, y = x0 + dx * t, y0 + dy * t
            l = L * rng.uniform(.8, 1.2)
            ex, ey = x + (nx - dx * lean) * l, y + (ny - dy * lean) * l
            out.append(((x, y), (ex, ey)))
            t += every
        acc = t - seg
    for a, b in out:
        p.leaf(a, b, w, col, round_=.25, line=line, width=1.6)
        if tip: p.leaf(lerp(a, b, .62), b, w * .5, tip, round_=.1, line=False)


def whiskers(p, at, col, n=3, L=16, spread=10, lean=6):
    x, y = at
    for i in range(n):
        o = (i - (n - 1) / 2) * spread / max(1, n - 1)
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(x), f(y), f(x + L * .5), f(y + o * .5 - 1), f(x + L), f(y + o + lean * .3)), col, 1.1, opacity=.8)


def hop_leg(p, hip, r, heel, toe, col, fcol=None, gy=G, shank_w=None, foot_h=None, line=True):
    """a hopper's hind leg: the thigh (an oval of radius r round the hip, drawn over the body), the shank from its
    lower front down and back to the heel at x = heel, the long foot flat on the ground from heel to toe. Returns
    the thigh's outline."""
    hx, hy = hip
    sw = shank_w or r * .5
    fh = foot_h or max(5, r * .32)
    knee = (hx + r * .55, hy + r * .55)
    fc = fcol or col
    p.path(strand_d([knee, ((knee[0] + heel) / 2, (knee[1] + gy - fh) / 2), (heel + sw * .3, gy - fh * 1.1)], (sw * 1.3, sw * .8)), col, line)
    p.shape([(heel - sw * .3, gy - fh * 1.4), (toe - fh * .6, gy - fh), (toe, gy - fh * .4), (toe, gy, 0), (heel - sw * .6, gy, 0)], fc, t=.6)
    return p.path(rsmooth([(hx - r, hy + r * .1), (hx - r * .6, hy - r * .85), (hx + r * .3, hy - r), (hx + r, hy - r * .2),
                           (hx + r * .9, hy + r * .55), (hx + r * .2, hy + r * .95), (hx - r * .7, hy + r * .7)]), col, line)


def open_spiral(p, axis, w0, col, turns=2.2, amp=14.0, keel=None):
    """an OPEN spiral horn (kudu, markhor): the horn's centre line swings amp px to each side of the axis curve,
    `turns` wide turns, the swing easing a little toward the tip, the horn tapering from w0 to a point; keel: a thin
    line of that colour along the horn's front edge (the spiral's ridge). Returns the outline."""
    A = resample(axis, 9)
    n = len(A)
    J = []
    for i, (x, y) in enumerate(A):
        a, b = A[max(0, i - 1)], A[min(n - 1, i + 1)]
        dx, dy = _unit(b[0] - a[0], b[1] - a[1])
        t = i / (n - 1)
        o = amp * (1 - t * .3) * math.sin(2 * math.pi * turns * t)
        J.append((x + dy * o, y - dx * o, max(0.0, w0 * (1 - t) ** .8)))
    J[-1] = (*J[-1][:2], 0)
    d = p.path(chain_d(J, cap0=False, t=.8), col)
    if keel:
        p.stroke(rsmooth([j[:2] for j in J[1:-2]], closed=False), keel, 1.6)
    return d


def ringed(p, d, pts, col, n=6, w=6.0, start=.1, end=1.0, cross=30):
    """n bands across the tail outline d (a strand along pts), evenly from start to end of its length"""
    P = resample(pts, 6)
    m = len(P)
    with p.clip(d):
        for i in range(n):
            s = start + (end - start) * (i + .5) / n
            k = min(m - 2, int(s * (m - 1)))
            (x, y), (x2, y2) = P[k], P[k + 1]
            dx, dy = _unit(x2 - x, y2 - y)
            p.path(strand_d([(x + dy * cross, y - dx * cross), (x - dy * cross, y + dx * cross)], (w, w)), col, line=False)


def palm_antler(p, base, palm, tines, w, col):
    """a palmate antler: a beam from base into the palm (a closed point list), then tines (lists of points from the
    palm's rim out) drawn under it; the palm drawn last so it caps their roots"""
    for t in tines: strand(p, t, (w * .7, w * .25), col, tip=True)
    strand(p, [base, lerp(base, palm[0], .5), palm[0]], (w, w * .8), col)
    return p.shape(palm, col, t=.7)


def circles_d(cs):
    """many circles [(x, y, r)] as one path's data"""
    return "".join("M%s,%sa%s,%s 0 1,0 %s,0a%s,%s 0 1,0 %s,0" % (f(x - r), f(y), f(r), f(r), f(2 * r), f(r), f(r), f(-2 * r))
                   for x, y, r in cs)


def scutes(p, d, box, col, rim, r=7.0, seed=1):
    """round bony plates in a hex grid inside d (each a small rosette: a ring of rim round col, a dot in the middle) --
    two path elements whatever their number"""
    ok = inside(d)
    plates = [(x, y, r * .8) for _, x, y in _grid(box, r * 2, seed, .06, rowk=.86) if ok(x, y) or ok(x, y - r) or ok(x, y + r)]
    with p.clip(d):
        p.path(circles_d(plates), col, line=rim, width=2)
        p.path(circles_d([(x, y, r * .26) for x, y, _ in plates]), rim, line=False)


def rosettes2(p, d, box, col, mid, r=6.0, gap=17.0, seed=1, jitter=.22, inner=True):
    """jaguar / leopard rosettes: a broken ring of col (one dashed circle each) round a centre a little darker than the
    coat (mid), with a spot INSIDE (inner); only those that show are written"""
    ok = inside(d)
    with p.clip(d):
        for rng, cx, cy in _grid(box, gap, seed, jitter, rowk=.85):
            rr = r * rng.uniform(.85, 1.15)
            if not any(ok(cx + ox, cy + oy) for ox, oy in ((0, 0), (rr, 0), (-rr, 0), (0, rr), (0, -rr))): continue
            c = 2 * math.pi * rr
            p.raw('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-dasharray="%s %s" '
                  'stroke-linecap="round" transform="rotate(%d %s %s)"/>' % (f(cx), f(cy), f(rr), mid, col, f(rr * .5),
                  f(c / 5 * .62), f(c / 5 * .38), rng.uniform(0, 72), f(cx), f(cy)))
            if inner: dot(p, cx + rng.uniform(-1, 1), cy + rng.uniform(-1, 1), rr * .24, rr * .24, col)


# ---- lean coat patterns: only the marks whose centre lies inside the outline are written (the clip still trims their
#      edges), so a pattern over a box costs only what shows -- and the near legs' coat caps replay less ------------------
_NUMS = re.compile(r"-?\d+(?:\.\d+)?")


def poly_of(d):
    """an outline's points (a path of M / C / L commands only, as rsmooth / chain_d write them): its numbers in pairs"""
    v = [float(x) for x in _NUMS.findall(d)]
    return list(zip(v[0::2], v[1::2]))


def inside(d, margin=0.0):
    """a test (x, y) -> bool: is the point inside the outline d (by its control polygon), at least ~margin px in"""
    P = poly_of(d)
    n = len(P)

    def test(x, y):
        hits = 0
        for i in range(n):
            (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): hits += 1
        if not hits % 2: return False
        return not margin or all(_in(x + dx, y + dy) for dx, dy in ((margin, 0), (-margin, 0), (0, margin), (0, -margin)))

    def _in(x, y):
        hits = 0
        for i in range(n):
            (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): hits += 1
        return hits % 2 == 1
    return test


def _grid(box, gap, seed, jitter, rowk=.87):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    row, y = 0, y0
    while y <= y1:
        x = x0 + (gap / 2 if row % 2 else 0)
        while x <= x1:
            yield rng, x + rng.uniform(-1, 1) * gap * jitter, y + rng.uniform(-1, 1) * gap * jitter
            x += gap
        y += gap * rowk; row += 1


def spots2(p, d, box, col, r=4.0, gap=12.0, seed=1, jitter=.35, var=(.7, 1.25), squash=.8, rot=0, slack=None):
    """quadlib.spots, writing only the spots that show (centre within slack px outside d -- default r)"""
    ok = inside(d)
    sl = r if slack is None else slack
    with p.clip(d):
        for rng, x, y in _grid(box, gap, seed, jitter):
            rr = r * rng.uniform(*var)
            if ok(x, y) or (sl and (ok(x + sl, y) or ok(x - sl, y) or ok(x, y + sl) or ok(x, y - sl))):
                dot(p, x, y, rr, rr * squash, col, rot=rot)


def blotches2(p, d, box, col, rim=None, r=12.0, gap=26.0, seed=1, stretch=1.25, width=3.2):
    """quadlib.blotches (giraffe patches, painted-dog blotches), only those that show (any of its rim points, its
    centre or the points half way between inside d)"""
    ok = inside(d)
    with p.clip(d):
        for rng, cx, cy in _grid(box, gap, seed, 3 / gap, rowk=.8):
            rr = r * rng.uniform(.8, 1.2)
            pts = [(cx + math.cos(a) * rr * rng.uniform(.75, 1.15) * stretch, cy + math.sin(a) * rr * rng.uniform(.75, 1.1) * .8)
                   for a in [i * math.pi / 3 + rng.uniform(-.2, .2) for i in range(6)]]
            if any(ok(x, y) for x, y in pts + [(cx, cy)] + [lerp((cx, cy), q, .5) for q in pts]):
                p.path(rsmooth(pts), col, line=rim, width=width)


def strokes(p, segs, col, width, opacity=1.0):
    """many short straight strokes (hair, spines, hatching) as ONE path element: segs [((x0, y0), (x1, y1)), ...]"""
    if not segs: return
    d = "".join("M%s,%sL%s,%s" % (f(a[0]), f(a[1]), f(b[0]), f(b[1])) for a, b in segs)
    p.stroke(d, col, width, opacity)


def spines(p, base, L, col, tip=None, w=4.0, lean=.55, seed=1, every=7.0, rows=1, row_gap=8.0):
    """a coat of spines along the curve base (rear to front), sticking out of its upper side, leaning back: each a
    round-capped stroke outlined in col's dark, its last third in tip -- three path elements whatever their number.
    rows > 1 adds rows further in (row_gap px below the curve each), shorter"""
    rng = random.Random(seed)
    P = resample(base, 6)
    segs, tips = [], []
    for r in range(rows):
        acc = rng.uniform(0, every)
        for i in range(1, len(P)):
            (x0, y0), (x1, y1) = P[i - 1], P[i]
            seg = math.hypot(x1 - x0, y1 - y0)
            dx, dy = _unit(x1 - x0, y1 - y0)
            nx, ny = dy, -dx
            t = acc
            while t < seg:
                x, y = x0 + dx * t - nx * r * row_gap, y0 + dy * t - ny * r * row_gap
                l = L * rng.uniform(.75, 1.15) * (1 - .15 * r)
                ex, ey = x + (nx - dx * lean) * l, y + (ny - dy * lean) * l
                segs.append(((x, y), (ex, ey)))
                tips.append((lerp((x, y), (ex, ey), .62), (ex, ey)))
                t += every
            acc = t - seg
    strokes(p, segs, outline(col), w + 2.4)
    strokes(p, segs, col, w)
    if tip: strokes(p, tips, tip, w * .8)


def branch(p, pts, w, col="#6a4a2e"):
    return strand(p, pts, (w, w * .8), col)
