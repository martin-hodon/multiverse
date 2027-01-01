# NABATAEAN AND ROCK-CUT PARTS (2026-12-22, from Al-Khazneh at Petra; for Petra's other fronts -- the Deir, the Royal
# Tombs, the crow-step tombs -- and any front carved out of a cliff): the pieces a Hellenistic front cut in the living
# rock is made of, as the engine's own parts (lofts, prisms, boxes, colonnades), placed by lists so a building of many
# copies pays for one shape.
#   rock_beds        a CLIFF as beds of sandstone: one plan outline stacked in prisms, each bed's edge jittered and
#                    pocked its own way (so the face is ledged and honeycombed, not one sheer slab), the top beds drawn
#                    in (the rounded domes the rock weathers to); faces named `plain` stay straight (dressed cuttings)
#   rock_domes       the rounded mounds ("beehives") the plateau weathers into, scattered over a plan
#   floral_capital   the leaves and volutes of a CORINTHIAN capital (the Nabataean "floral" one, as on the Khazneh) laid
#                    over the engine's Corinthian bell: two rows of acanthus, the corner volutes under the abacus
#   horned_capital   the Nabataean HORNED capital (the plain block capital of Petra's tomb fronts and the Qasr al-Bint's
#                    pilasters: a cube with four horn-like corner bosses), a part of its own, for a placement list
#   pediment         a triangular pediment (its tympanum a triangular loft) or one HALF of a broken pediment, with its
#                    horizontal and raking cornices as `bars`
#   door_aedicula    a doorway's frame: pilasters, entablature and pediment round an opening in a rock wall
#   tholos           the round KIOSK of a broken-pediment front: drum, Corinthian ring (only the columns that stand out
#                    of the rock), entablature, the conical roof, the capital on its tip and the URN
#   eroded_figure    a carved figure as weathered as Petra's (Amazons with axes raised, a goddess with a cornucopia, a
#                    winged Victory, a youth leading a horse): soft lofts with no features -- figure.py's Figure, then
#                    copied to every place by one placement list
#   relief_horse     the equestrian component's horse (components/equestrian.json) redrawn coarser as the building's own
#                    lofts, for a horse in high relief half sunk in its ground: a third of the triangles
#   griffin, vase, eagle   the frieze's and the acroteria's beasts and vessels, small lofts for placement lists
# Frame: as every generator's -- x across, y up, a front facing +z; a placement [x, y, z, yaw] turns local (x, z) to
# (x cos + z sin, -x sin + z cos).
import math, random
from kit import r4, horn_loft, blob_loft
from figure import Figure


def place(base, local):
    """a placement `local` [x, y, z, yaw] given in the frame of `base` [X, Y, Z, YAW]: the building's placement"""
    X, Y, Z, W = base; x, y, z, w = local
    c, s = math.cos(W), math.sin(W)
    return [r4(X + x * c + z * s), r4(Y + y), r4(Z - x * s + z * c), r4(W + w)]


# ---------------------------------------------------------------------------------------------------- the rock
def _inward(pts):
    """the sign that turns an edge's (-dz, dx) inward (pts any winding)"""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return 1.0 if a > 0 else -1.0


def rock_beds(D, name, pts, beds, spacing=2.5, jitter=0.45, pock=1.1, seed=1, plain=(), far=(), far_spacing=9.0, far_jitter=1.6, about=None):
    """A CLIFF on the plan outline `pts` [(x, z)] (edge i from pts[i] to pts[i + 1]) as `beds` [(y0, y1, inset)] -- each a
    `prism` part '<name> <k>': the outline drawn in by `inset` metres, every edge but the `plain` (dressed: straight) and
    the `far` ones (out of sight: straight, not cut up) broken every ~`spacing` m into points pushed in and out by up to
    `jitter` m, one in five a deeper pocket (`pock` x jitter) -- a new draw for every bed, so the face is ledged and pocked;
    a far edge coarsely (`far_spacing`, `far_jitter`: the block's back is rough, not ruled).
    A plain edge keeps its line on every bed (inset 0 there): a dressed side cutting. The beds are `flatRoof` (their ledges
    are no floors to be reached). Returns the part names."""
    R = random.Random(seed)
    sg = _inward(pts)
    n = len(pts)
    names = []
    for k, (y0, y1, inset) in enumerate(beds):
        # the edges' inward normals; the corners pulled in along their mitre by the bed's inset (not on plain edges)
        nor = []
        for i in range(n):
            (ax, az), (bx, bz) = pts[i], pts[(i + 1) % n]
            L = math.hypot(bx - ax, bz - az) or 1.0
            nor.append((sg * -(bz - az) / L, sg * (bx - ax) / L))
        ins = [0.0 if i in plain else inset for i in range(n)]
        out = []
        for i in range(n):
            (ax, az), (bx, bz) = pts[i], pts[(i + 1) % n]
            pn, nn = nor[i - 1], nor[i]
            d0, d1 = ins[i - 1], ins[i]
            # the corner: on both edges' offset lines (a mitre), clamped so a sharp corner does not shoot out
            den = 1.0 + pn[0] * nn[0] + pn[1] * nn[1]
            if den < 0.3:
                cx, cz = ax + nn[0] * d1, az + nn[1] * d1
            else:
                # solve p.n_prev = d0, p.n = d1 for the offset p
                det = pn[0] * nn[1] - pn[1] * nn[0]
                if abs(det) < 1e-6: ox, oz = nn[0] * d1, nn[1] * d1
                else: ox, oz = (d0 * nn[1] - d1 * pn[1]) / det, (pn[0] * d1 - nn[0] * d0) / det
                if math.hypot(ox, oz) > 3 * max(d0, d1, 0.01): ox, oz = nn[0] * d1, nn[1] * d1
                cx, cz = ax + ox, az + oz
            out.append([r4(cx), r4(cz)])
            if i in plain: continue
            L = math.hypot(bx - ax, bz - az)
            sp, jt = (far_spacing, far_jitter) if i in far else (spacing, jitter)
            m = int(L // sp)
            for j in range(1, m):
                t = (j + R.uniform(-.3, .3)) / m
                j_ = R.uniform(-jt, jt) + (jt * pock if R.random() < .2 else 0.0)
                d = d1 + j_
                out.append([r4(ax + (bx - ax) * t + nn[0] * d), r4(az + (bz - az) * t + nn[1] * d)])
        nm = f"{name} {k + 1}"
        D.add(nm, {"type": "prism", "plan": {"points": out}, "height": r4(y1 - y0), "flatRoof": True, "at": [[0, r4(y0), 0, 0]]},
              about=about if k == 0 else None)
        names.append(nm)
    return names


def _inside(pts, x, z):
    c = False
    for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]):
        if (az > z) != (bz > z) and x < ax + (z - az) * (bx - ax) / (bz - az): c = not c
    return c


def _edge_dist(pts, x, z):
    best = 1e9
    for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]):
        dx, dz = bx - ax, bz - az; L2 = dx * dx + dz * dz or 1e-9
        t = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / L2))
        best = min(best, math.hypot(x - ax - t * dx, z - az - t * dz))
    return best


def rock_domes(D, name, pts, y, count, r=(9.0, 20.0), h=(6.0, 16.0), edge=.55, seed=1, tries=4000, about=None):
    """THE DOMES a sandstone plateau weathers into (Petra's "beehives"): up to `count` rounded mounds on the plan `pts`,
    standing on y -- each a `loft` half-ellipsoid (`hill` bell across) of a random radius in `r` along x, a little less across,
    and height in `h`; their middles inside the plan, `edge` x their radius from its edges at least, no two closer than
    half their radii summed. One part '<name>' per mound shape class... (each its own part: they differ). Returns names."""
    R = random.Random(seed)
    xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
    got = []
    for _ in range(tries):
        if len(got) >= count: break
        rr = R.uniform(*r); x = R.uniform(min(xs), max(xs)); z = R.uniform(min(zs), max(zs))
        if not _inside(pts, x, z) or _edge_dist(pts, x, z) < edge * rr: continue
        if any(math.hypot(x - gx, z - gz) < .5 * (rr + gr) for gx, gz, gr in got): continue
        got.append((x, z, rr))
    got.sort(key=lambda g: -g[2])
    names = []
    for k, (x, z, rr) in enumerate(got):
        hh = R.uniform(*h) * (.6 + .4 * rr / r[1]); ra = rr * R.uniform(.65, .95); yaw = R.uniform(0, math.pi)
        prof = [(-1.0, .25, .2), (-.75, .7, .72), (-.35, .95, .96), (0.0, 1.0, 1.0), (.4, .93, .94), (.78, .66, .68), (1.0, .25, .2)]
        D.add(f"{name} {k + 1}", {"type": "loft", "axis": "x", "half": True, "sides": 10, "smooth": 1, "flatRoof": True,
                                   "at": [[r4(x), r4(y), r4(z), r4(yaw)]],
                                   "sections": [{"s": r4(t * rr), "u": 0, "v": 0, "a": r4(ra * f * R.uniform(.92, 1.08)), "b": r4(hh * g), "n": 2.6} for t, f, g in prof]},
              about=about if k == 0 else None)
        names.append(f"{name} {k + 1}")
    return names


# ---------------------------------------------------------------------------------------------------- capitals
# the engine's Corinthian proportions (code/js/arch/assemble.js ORDERS.corinthian), in the shaft's radius r
CAP, CAPR, ABACUS = 2.3, 1.45, .18


def floral_capital(D, prefix, cols, r, H, taper=.88, arc=None, about=None):
    """THE LEAVES AND VOLUTES of a Corinthian capital over the engine's bell, for the columns `cols` [[x, y, z, yaw]]
    (a colonnade's placements: y its foot), each `H` tall with shaft radius `r` and `taper`. Two rows of acanthus (8
    below, 4 above between the 4 corner volutes); `arc` (degrees either side of the column's +z) keeps only what is
    in front -- a column standing against the rock. Parts '<prefix> leaves', '... upper leaves', '... volutes'."""
    ch = CAP * r; abh = ABACUS * ch; bell = ch - abh
    yb = H - ch                                                 # the bell's foot over the column's
    rb = lambda t: r * taper + (CAPR * .9 * r - r * taper) * t  # the bell's radius, t up it
    keep = (lambda a: abs((a + 180) % 360 - 180) <= arc) if arc else (lambda a: True)
    def put(angles):
        return [place(c, [0, 0, 0, math.radians(a)]) for c in cols for a in angles if keep(a)]
    low = {"type": "loft", "axis": "y", "sides": 5, "smooth": 1,
           "sections": [{"s": r4(yb), "u": 0, "v": r4(rb(0) + .02 * r), "a": r4(.24 * r), "b": r4(.06 * r)},
                        {"s": r4(yb + .3 * bell), "u": 0, "v": r4(rb(.3) + .1 * r), "a": r4(.28 * r), "b": r4(.08 * r)},
                        {"s": r4(yb + .5 * bell), "u": 0, "v": r4(rb(.5) + .3 * r), "a": r4(.12 * r), "b": r4(.05 * r)}]}
    up = {"type": "loft", "axis": "y", "sides": 5, "smooth": 1,
          "sections": [{"s": r4(yb + .25 * bell), "u": 0, "v": r4(rb(.25) + .02 * r), "a": r4(.22 * r), "b": r4(.06 * r)},
                       {"s": r4(yb + .62 * bell), "u": 0, "v": r4(rb(.62) + .1 * r), "a": r4(.26 * r), "b": r4(.08 * r)},
                       {"s": r4(yb + .85 * bell), "u": 0, "v": r4(rb(.85) + .3 * r), "a": r4(.1 * r), "b": r4(.05 * r)}]}
    ya = H - abh
    vol = horn_loft([(0, yb + .45 * bell, rb(.45)), (0, yb + .8 * bell, rb(.8) + .25 * r), (0, ya - .02 * r, 1.75 * r),
                     (0, ya - .22 * r, 1.98 * r)], .14 * r, .1 * r, axis="z", sides=5, smooth=1)
    D.add(prefix + " leaves", {**low, "at": put([22.5 + 45 * k for k in range(8)])}, about=about or "the capitals' lower row of acanthus leaves")
    D.add(prefix + " upper leaves", {**up, "at": put([90 * k for k in range(4)])}, about="the upper row, a leaf on each face under the abacus's flower")
    D.add(prefix + " volutes", {**vol, "at": put([45 + 90 * k for k in range(4)])}, about="the corner volutes curling out under the abacus's horns")
    return [prefix + " leaves", prefix + " upper leaves", prefix + " volutes"]


def horned_capital(r, h=None):
    """the NABATAEAN HORNED CAPITAL as one part's shape (place it with `at` on a pilaster's or column's top): a block
    flaring a little from the shaft (radius r) to the abacus, with a horn-like boss at each corner. Its foot at y 0.
    (Not used by the Khazneh, whose capitals are floral: kept for Petra's tomb fronts, the Deir, Qasr al-Bint.)"""
    h = h or 2.0 * r
    return {"type": "loft", "axis": "y", "sides": 8, "smooth": 1,
            "sections": [{"s": 0, "u": 0, "v": 0, "a": r4(r), "b": r4(r), "n": 2.0},
                         {"s": r4(.45 * h), "u": 0, "v": 0, "a": r4(1.12 * r), "b": r4(1.12 * r), "n": 3.0},
                         {"s": r4(.82 * h), "u": 0, "v": 0, "a": r4(1.42 * r), "b": r4(1.42 * r), "n": 1.3},   # (the horns: a star's points)
                         {"s": r4(h), "u": 0, "v": 0, "a": r4(1.45 * r), "b": r4(1.45 * r), "n": 8.0}]}


# ---------------------------------------------------------------------------------------------------- pediments, doors
def pediment(D, name, x0, x1, y, z0, z1, pitch=20.0, half=None, frame=(.45, .4), about=None):
    """a PEDIMENT over x0..x1 standing on y, its tympanum from z0 (back) to z1 (front): a triangular `loft`, `pitch`
    degrees; `half` "left" or "right" -- the half of a BROKEN pediment whose high end is at the left (x0) or right (x1)
    end. The cornices (`frame` (w, h)) are `bars` along its foot and its rakes, on its front. Returns (parts, top y)."""
    w = x1 - x0
    if half:
        rise = w * math.tan(math.radians(pitch))
        hi = x0 if half == "left" else x1
        lo = x1 if half == "left" else x0
        if half == "right": sec = lambda s: {"s": r4(s), "u": r4(hi), "v": r4(y), "a": 0.0, "a2": r4(w), "b": r4(rise), "b2": .08, "n": 1.0}
        else: sec = lambda s: {"s": r4(s), "u": r4(hi), "v": r4(y), "a": r4(w), "a2": 0.0, "b": r4(rise), "b2": .08, "n": 1.0}
        top = y + rise
        lines = [[lo, y, hi, y], [lo, y, hi, top]]
    else:
        rise = w / 2 * math.tan(math.radians(pitch))
        xm = (x0 + x1) / 2
        sec = lambda s: {"s": r4(s), "u": r4(xm), "v": r4(y), "a": r4(w / 2), "b": r4(rise), "b2": .08, "n": 1.0}
        top = y + rise
        lines = [[x0, y, x1, y], [x0, y, xm, top], [xm, top, x1, y]]
    fw, fh = frame
    zf = z1 + .1                                                # (the cornices' middle: standing proud of the tympanum, shading it)
    D.add(name, {"type": "loft", "axis": "z", "sides": 4, "smooth": 1, "at": [[0, 0, 0, 0]], "sections": [sec(z0), sec(z1)]},
          about=about)
    D.add(name + " cornice", {"type": "bars", "w": fw, "h": fh, "at": [[0, 0, 0, 0]],
                              "lines": [[r4(a), r4(b + fh / 2), r4(zf), r4(c), r4(d + fh / 2), r4(zf)] for a, b, c, d in lines]},
          about="its horizontal and raking cornices")
    return [name, name + " cornice"], top


def door_aedicula(D, name, x, y, z, w, h, yaw=0.0, pil=.5, depth=.35, ent=.8, pitch=22.0):
    """a DOORWAY'S FRAME on a wall face at (x, y, z) facing local +z turned by `yaw`: two pilasters `pil` wide either
    side of the opening `w` wide and `h` tall, an entablature `ent` over it, a triangular pediment on that. Boxes and a
    pediment, standing `depth` out of the face. (The opening itself is the wall's: cut it there.)"""
    c, s = math.cos(yaw), math.sin(yaw)
    P = lambda u, v, d: [r4(x + u * c + d * s), r4(y + v), r4(z - u * s + d * c), r4(yaw)]
    bw = lambda W, L, H_, u, v, d: {"type": "box", "width": r4(W), "length": r4(L), "height": r4(H_), "at": [P(u, v, d)]}
    D.add(name + " pilasters", {"type": "box", "width": pil, "length": depth, "height": r4(h + .05), "at": [P(-(w / 2 + pil / 2), 0, depth / 2), P(w / 2 + pil / 2, 0, depth / 2)]},
          about="the doorway's pilasters")
    D.add(name + " entablature", bw(w + 2 * pil + .3, depth + .1, ent, 0, h, (depth + .1) / 2), about="its entablature")
    # (the pediment, in the door's own frame: built along local z and turned with it)
    W2 = w / 2 + pil + .15; rise = W2 * math.tan(math.radians(pitch))
    sec = lambda d: {"s": r4(d), "u": 0, "v": r4(h + ent), "a": r4(W2), "b": r4(rise), "b2": .08, "n": 1.0}
    D.add(name + " pediment", {"type": "loft", "axis": "z", "sides": 4, "smooth": 1, "at": [P(0, 0, 0)], "sections": [sec(0.0), sec(depth)]},
          about="its pediment")
    return [name + " pilasters", name + " entablature", name + " pediment"]


# ---------------------------------------------------------------------------------------------------- the tholos
def tholos(D, p, cx, y, cz, R, colR, H, ent, roof, angles, urn=3.2, knob=1.2, cella=None, about=None):
    """THE THOLOS of a broken-pediment front: on y at (cx, cz), its columns' circle R, columns colR and H tall
    (Corinthian, with floral_capital) at `angles` (degrees from +z; the rest stand in the rock), the round cella `cella`
    (radius; default R - 1.0), the entablature `ent` (h, out) as a drum round them, the conical ROOF rising `roof` from its
    cornice, on the cone's tip a capital `knob` tall and on that the URN `urn` tall. Returns the urn's top y."""
    eh, ko = ent
    cr = cella or R - 1.0
    D.add(p + " cella", {"type": "column", "radius": r4(cr), "height": r4(H), "sides": 24, "at": [[r4(cx), r4(y), r4(cz), 0]]},
          about="the tholos's round cella between its columns")
    cols = [[r4(cx + R * math.sin(math.radians(a))), r4(y), r4(cz + R * math.cos(math.radians(a))), r4(math.radians(a))] for a in angles]
    D.add(p + " columns", {"type": "colonnade", "order": "corinthian", "carved": False, "count": 1, "spacing": 1, "columnR": colR, "height": H, "taper": .88,
                           "at": cols}, about=about or "the tholos's Corinthian columns")
    floral_capital(D, p + " capital", cols, colR, H, arc=95)
    yE = y + H
    D.add(p + " entablature", {"type": "column", "radius": r4(R + colR * 1.25), "height": r4(eh - .45), "sides": 32, "at": [[r4(cx), r4(yE), r4(cz), 0]]},
          about="its entablature, a drum over the columns (architrave and frieze)")
    D.add(p + " cornice", {"type": "column", "radius": r4(R + colR * 1.25 + ko), "height": .45, "sides": 32, "at": [[r4(cx), r4(yE + eh - .45), r4(cz), 0]]},
          about="its cornice")
    yR = yE + eh
    RR = R + colR * 1.25 + ko - .15
    kr = .5
    D.add(p + " roof", {"type": "loft", "axis": "y", "sides": 32, "smooth": 1, "at": [[r4(cx), 0, r4(cz), 0]],
                        "sections": [{"s": r4(yR), "u": 0, "v": 0, "a": r4(RR), "b": r4(RR)}, {"s": r4(yR + .12), "u": 0, "v": 0, "a": r4(RR), "b": r4(RR)},
                                     {"s": r4(yR + roof), "u": 0, "v": 0, "a": kr * .8, "b": kr * .8}]},
          about="the conical roof, a tent of stone")
    # on its tip a short column under a FLORAL CAPITAL `knob` tall, the urn on its abacus
    kR = knob / CAP; kH = knob + .55 * kR + .25
    ky = yR + roof - .3
    tip = [[r4(cx), r4(ky), r4(cz), 0]]
    D.add(p + " knob", {"type": "colonnade", "order": "corinthian", "carved": False, "count": 1, "spacing": 1, "columnR": r4(kR), "height": r4(kH), "taper": .9, "at": tip},
          about="the floral capital on the cone's tip, the urn's stand")
    floral_capital(D, p + " knob capital", tip, kR, kH, taper=.9)
    uy = ky + kH
    # the drum's ARCHITRAVE in two fasciae and the CORNICE's lip
    Re = R + colR * 1.25
    D.add(p + " fascia", {"type": "column", "radius": r4(Re + .07), "height": .32, "sides": 32, "at": [[r4(cx), r4(yE + .3), r4(cz), 0]]},
          about="the architrave's upper fascia")
    D.add(p + " taenia", {"type": "column", "radius": r4(Re + .12), "height": .1, "sides": 32, "at": [[r4(cx), r4(yE + .62), r4(cz), 0]]},
          about="the band over the architrave")
    D.add(p + " cornice lip", {"type": "column", "radius": r4(Re + ko + .18), "height": .14, "sides": 32, "at": [[r4(cx), r4(yE + eh - .14), r4(cz), 0]]},
          about="the cornice's projecting lip")
    U = [(0.0, .5), (.3, .42), (.55, .6), (1.3, 1.02), (2.0, .95), (2.5, .52), (2.75, .58), (2.98, .3), (3.3, .04)]
    k = urn / 3.3
    D.add(p + " urn", {"type": "loft", "axis": "y", "sides": 18, "smooth": 2, "at": [[r4(cx), 0, r4(cz), 0]],
                       "sections": [{"s": r4(uy + hh * k), "u": 0, "v": 0, "a": r4(rr * k), "b": r4(rr * k)} for hh, rr in U]},
          about="the URN: solid rock, pocked by the bullets of those who hoped it held a pharaoh's treasure")
    return uy + urn


# ---------------------------------------------------------------------------------------------------- figures
def eroded_figure(D, name, places, H, pose="stand", seed=1, about=None):
    """A CARVED FIGURE WORN BY WIND AND SAND (and by iconoclasts' hammers): no face, no fingers -- the robe's mass, the
    arms in their pose, the head a knob -- `H` metres tall, at every one of `places` [[x, y, z, yaw]] (feet; facing +z
    turned by yaw). Poses: "amazon" (both arms raised over the head, a double axe held up), "tyche" (a goddess: the left
    arm bent round a cornucopia, the right lowered), "nike" (a Victory: wings at the back, the right arm out holding a
    wreath), "twin" (a youth: the right arm raised to the horse's bridle, the left hanging, a cloak), "stand".
    Parts '<name> ...' (one shape each, copied to every place). Returns their names."""
    F = Figure(D.add, (0.0, 0.0, 0.0), H / 1.8, prefix=name + " ")
    R = random.Random(seed)
    jw = lambda v: v * (1 + R.uniform(-.06, .06))
    rows = [(0.0, 0, 0, .25, .17), (.45, 0, 0, jw(.22), .14), (.9, 0, 0, jw(.2), .13), (1.08, 0, 0, .17, .11), (1.28, 0, .01, .18, .12),
            (1.42, 0, .01, .21, .12), (1.5, 0, 0, .17, .1), (1.56, 0, 0, .06, .06)]
    if pose == "twin": rows = [(0.0, 0, 0, .14, .12), (.5, 0, 0, .14, .1), (.88, 0, 0, .2, .12)] + rows[3:]
    F.body("body", rows, sides=10, smooth=1, about=about or "a figure, its features worn away")
    F.blob("head", [(0, 1.68, .01)], .1, .13, .11, sides=8)
    if pose == "amazon":
        F.tube("arm right", [(.2, 1.44, 0, .05), (.28, 1.72, .03, .045), (.2, 2.0, .05, .04)], sides=6, smooth=1)
        F.tube("arm left", [(-.2, 1.44, 0, .05), (-.28, 1.72, .03, .045), (-.18, 2.0, .05, .04)], sides=6, smooth=1)
        F.tube("axe haft", [(.22, 1.8, .06, .025), (-.2, 2.12, .06, .025)], sides=5, smooth=1)
        F.blob("axe blades", [(-.24, 2.14, .06), (-.14, 2.06, .06)], .07, .09, .025, sides=6)
    elif pose == "tyche":
        F.tube("arm right", [(.2, 1.44, 0, .05), (.25, 1.15, .03, .045), (.24, .9, .05, .04)], sides=6, smooth=1)
        F.tube("arm left", [(-.2, 1.44, 0, .05), (-.23, 1.2, .12, .045), (-.08, 1.14, .2, .04)], sides=6, smooth=1)
        D.add(name + " cornucopia", {**horn_loft([(-.12 * F.S, 1.0 * F.S, .2 * F.S), (-.16 * F.S, 1.25 * F.S, .22 * F.S), (-.2 * F.S, 1.55 * F.S, .2 * F.S)],
                                                .1 * F.S, .03 * F.S, axis="y", sides=6, smooth=1), "at": [[0, 0, 0, 0]]})
        F.names.append(name + " cornucopia")
    elif pose == "nike":
        F.tube("arm right", [(.2, 1.44, 0, .05), (.34, 1.4, .14, .045), (.42, 1.4, .3, .04)], sides=6, smooth=1)
        F.tube("arm left", [(-.2, 1.44, 0, .05), (-.24, 1.18, .02, .045), (-.22, .95, .04, .04)], sides=6, smooth=1)
        F.blob("wings", [(.2, 1.35, -.16), (-.2, 1.35, -.16)], .1, .38, .06, sides=6)
    elif pose == "twin":
        F.tube("arm right", [(.2, 1.44, 0, .055), (.38, 1.62, .06, .05), (.46, 1.85, .1, .045)], sides=6, smooth=1)
        F.tube("arm left", [(-.2, 1.44, 0, .055), (-.24, 1.15, .02, .05), (-.22, .92, .04, .045)], sides=6, smooth=1)
        F.body("cloak", [(1.0, -.24, -.04, .07, .05), (1.3, -.23, -.02, .08, .06), (1.48, -.2, -.02, .06, .05)], sides=6, smooth=1)
    else:
        F.tube("arm right", [(.2, 1.44, 0, .05), (.24, 1.15, .02, .045), (.23, .9, .04, .04)], sides=6, smooth=1)
        F.tube("arm left", [(-.2, 1.44, 0, .05), (-.24, 1.15, .02, .045), (-.23, .9, .04, .04)], sides=6, smooth=1)
    for n in F.names:                                           # (built at the origin: now copied to every place)
        d = D.parts[n]
        d["at"] = [place(pl, a) for pl in places for a in d["at"]]
    return list(F.names)


def relief_horse(D, name, places, S, sides=12, smooth=2, parts=("body", "neck", "head", "mane", "foreleg right", "hindleg right",
                                                                  "foreleg left", "hindleg left", "tail"), about=None):
    """THE HORSE of components/equestrian.json (horse.py: 1.6 m at the withers times S, facing local +z, hooves on y 0)
    copied in as this building's own lofts, `sides` round and `smooth` rings a span -- a horse in relief does not need the
    free-standing statue's 18 sides and 3 rings -- at every one of `places` [[x, y, z, yaw]]. Parts '<name> <part>'."""
    import folded, os
    here = os.path.dirname(os.path.abspath(__file__))
    C = folded.read(os.path.join(here, "../..", "..", "assets", "architecture", "components", "equestrian.json"))["parts"]
    ev = lambda v: r4(float(v.split("*")[0]) * S) if isinstance(v, str) else (r4(v * S) if isinstance(v, (int, float)) and v else v)
    names = []
    for k, pn in enumerate(parts):
        d = C[pn]
        secs = [{kk: (ev(vv) if kk in ("s", "u", "v", "a", "b", "a2", "b2") else vv) for kk, vv in q.items()} for q in d["sections"]]
        nm = f"{name} {pn}"
        D.add(nm, {"type": "loft", "axis": d["axis"], "sides": min(d.get("sides", 12), sides), "smooth": min(d.get("smooth", 1), smooth),
                   "sections": secs, "at": [place(pl, a) for pl in places for a in d.get("at", [[0, 0, 0, 0]])]},
              about=about if k == 0 else None)
        names.append(nm)
    return names


def griffin(r=1.0):
    """A GRIFFIN of a frieze, in high relief (centred on its placement, facing local +x, `r` metres long): the lion's
    body, the eagle's head and beak, a wing raised. Parts' shapes {name: loft} to be placed by one list"""
    k = lambda v: r4(v * r)
    body = {"type": "loft", "axis": "x", "sides": 6, "smooth": 1,
            "sections": [{"s": k(-.5), "u": 0, "v": k(.3), "a": k(.06), "b": k(.08)}, {"s": k(-.35), "u": 0, "v": k(.3), "a": k(.12), "b": k(.14)},
                         {"s": k(.15), "u": 0, "v": k(.32), "a": k(.13), "b": k(.17)}, {"s": k(.32), "u": 0, "v": k(.5), "a": k(.08), "b": k(.1)},
                         {"s": k(.44), "u": 0, "v": k(.6), "a": k(.06), "b": k(.06)}, {"s": k(.55), "u": 0, "v": k(.56), "a": k(.02), "b": k(.025)}]}
    legs = {"type": "loft", "axis": "y", "sides": 5, "smooth": 1,
            "sections": [{"s": 0, "u": k(.2), "v": 0, "a": k(.05), "b": k(.045)}, {"s": k(.3), "u": k(.16), "v": 0, "a": k(.06), "b": k(.06)}]}
    wing = {"type": "loft", "axis": "y", "sides": 5, "smooth": 1,
            "sections": [{"s": k(.35), "u": k(-.02), "v": 0, "a": k(.16), "b": k(.04)}, {"s": k(.62), "u": k(-.12), "v": 0, "a": k(.14), "b": k(.03)},
                         {"s": k(.85), "u": k(-.3), "v": 0, "a": k(.03), "b": k(.015)}]}
    return {"body": body, "legs": legs, "wing": wing}


def vase(h=1.0):
    """a KANTHAROS (the two-handled cup of the friezes) as a loft up y, `h` tall, its foot on its placement"""
    U = [(0, .16), (.12, .1), (.3, .12), (.42, .3), (.75, .36), (1.0, .4)]
    return {"type": "loft", "axis": "y", "sides": 10, "smooth": 1,
            "sections": [{"s": r4(y * h), "u": 0, "v": 0, "a": r4(a * h), "b": r4(a * h)} for y, a in U]}


def eagle(h=1.0):
    """A PERCHED EAGLE, wings folded (an acroterion), `h` tall, facing local +z, its talons on its placement:
    {name: loft}"""
    k = lambda v: r4(v * h)
    body = {"type": "loft", "axis": "y", "sides": 8, "smooth": 1,
            "sections": [{"s": 0, "u": 0, "v": k(-.05), "a": k(.12), "b": k(.14)}, {"s": k(.3), "u": 0, "v": 0, "a": k(.2), "b": k(.2)},
                         {"s": k(.62), "u": 0, "v": k(.04), "a": k(.17), "b": k(.17)}, {"s": k(.78), "u": 0, "v": k(.06), "a": k(.1), "b": k(.1)},
                         {"s": k(.9), "u": 0, "v": k(.1), "a": k(.11), "b": k(.12)}, {"s": k(1.0), "u": 0, "v": k(.14), "a": k(.04), "b": k(.06)}]}
    wings = {"type": "loft", "axis": "y", "sides": 6, "smooth": 1,
             "sections": [{"s": k(.15), "u": 0, "v": k(-.1), "a": k(.27), "b": k(.12)}, {"s": k(.5), "u": 0, "v": k(-.04), "a": k(.28), "b": k(.15)},
                          {"s": k(.72), "u": 0, "v": 0, "a": k(.2), "b": k(.1)}]}
    return {"body": body, "wings": wings}
