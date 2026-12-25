"""Stair placements shared by the generators (a `flight` climbs its local +x, its width over local -z..0; a
`staircase` stands centred on its foot). Each function is the arithmetic the generators had copies of: they keep
their own part dicts (key order, rounding) and take the numbers from here.
"""
import math

r4 = lambda v: round(v, 4)


def flight_foot(foot, d, w):
    """a flight whose FOOT's middle is `foot` (x, z), climbing along the unit (x, z) direction d: (x, z, yaw) of its
    placement, unrounded"""
    yaw = math.atan2(-d[1], d[0]); s, c = math.sin(yaw), math.cos(yaw)
    return foot[0] + w / 2 * s, foot[1] + w / 2 * c, yaw


def flight_top(x, z, d, w, L):
    """a flight `w` wide and L long whose TOP edge's middle is (x, z), climbing toward d ("+x", "-x", "+z", "-z"):
    its placement [x, y, z, yaw], unrounded"""
    return {"+x": [x - L, 0, z + w / 2, 0], "-x": [x + L, 0, z - w / 2, math.pi],
            "+z": [x - w / 2, 0, z - L, -math.pi / 2], "-z": [x + w / 2, 0, z + L, math.pi / 2]}[d]


def dogleg(rise, run, half, w, gap, depth, sh, at, then_depth=1.0):
    """a dog-leg `staircase`: `half` steps of `rise` up to a landing `depth` deep, as wide as both flights and the gap,
    shifted `sh` across, and the flight back from its back edge onto a landing of its own"""
    return {"type": "staircase", "rise": rise, "run": run, "soffit": .3, "flight": half, "width": w,
            "landing": {"depth": depth, "width": r4(2 * w + gap), "shift": r4(sh),
                        "then": [{"from": "back", "at": r4(sh), "flight": half, "width": w, "landing": {"depth": then_depth, "width": w}}]},
            "at": [at]}


def top_flight(x, z, d, y0, y1, w, run=0.3, rise=.17, about=None, **kw):
    """a straight `flight` part `w` wide whose TOP edge's middle is (x, z), climbing toward d ("+x", "-x", "+z", "-z")
    from y0 to y1 in at least 2 steps of at most `rise` (grand_palace, yunding): (the part, its length)"""
    n = max(2, math.ceil((y1 - y0) / rise - 1e-6)); L = n * run
    at = flight_top(x, z, d, w, L)
    dd = {"type": "flight", "width": r4(w), "run": run, "rise": r4((y1 - y0) / n), "base": r4(y0), "top": r4(y1), "landing": 0,
          "at": [[r4(a) for a in at]], **kw}
    if about: dd["_about"] = about
    return dd, L


def flight_way(x, z, way, w):
    """the placement [x, 0, z, yaw] (rounded) of a flight whose FOOT's middle is (x, z), climbing toward the compass
    `way` ("n" -z, "s" +z, "e" +x, "w" -x) -- angkor_wat, summer_palace"""
    Q = math.pi / 2
    return {"n": [r4(x + w / 2), 0, r4(z), Q], "w": [r4(x), 0, r4(z - w / 2), math.pi],
            "s": [r4(x - w / 2), 0, r4(z), -Q], "e": [r4(x), 0, r4(z + w / 2), 0]}[way]


def double_helix(levels, R, r0, a0=0.0, landing=40.0, rise=.18, soffit=.25, hand="right", cx=0.0, cz=0.0, clear=2.0):
    """THE DOUBLE-HELIX STAIR (2026-12-22, chambord.py): two `spiral-stair` flights wound round ONE open core (`r0`, no
    newel post: the core is the caller's -- Chambord's is a hollow, pierced shaft), the second turned half a turn from
    the first, so the two climb interleaved, each half a storey over the other, and never meet. Each flight makes one
    whole turn a storey: (360 - `landing`) degrees of steps, then a level landing `landing` degrees long at every floor
    of `levels` ([y0, y1, ...]: the floors it stops at, the first its foot), arriving there and leaving again from the
    landing's end. Bearings are in degrees, atan2(x, z) (0 toward +z, 90 toward +x; the engine's yaw adds to them):
    flight A starts at `a0` (hand "right" climbs toward larger bearings), B at a0 + 180.
    Returns {"parts": [(flight, storey, part dict)], "exits": [bearing of A's landing middle, of B's], "steps": [...]}:
    the caller leaves the floor round each landing open toward its exit (the well's balustrade broken there) and cuts
    each floor's well a little wider than R. The headroom under the other flight (half a storey, less the landing's
    share, its soffit and a riser) is checked against `clear` -- the walker's own is the engine's."""
    sgn = 1 if hand == "right" else -1
    rarc = (R + r0) / 2
    out, steps = [], []
    for k in range(len(levels) - 1):
        h = levels[k + 1] - levels[k]
        n = max(2, round(h / rise)); t = (360.0 - landing) / n
        run = rarc * math.radians(t)
        if not (.12 <= h / n <= .22 and run >= .2):
            raise ValueError(f"double_helix storey {k}: {h / n:.3f} m on {run:.3f} m at the walking line")
        head = h * (180.0 - landing) / (360.0 - landing) - soffit - h / n
        if head < clear:
            raise ValueError(f"double_helix storey {k}: only {head:.2f} m under the other flight -- a taller storey or a shorter landing")
        steps.append(n)
        for f in (0, 1):
            yaw = math.radians(a0 + 180.0 * f)
            out.append((f, k, {"type": "spiral-stair", "radius": r4(R), "newel": r4(r0), "post": False, "turn": r4(t), "steps": n, "top": r4(h),
                               "landing": r4(rarc * math.radians(landing)), "hand": hand, "soffit": soffit,
                               "at": [[r4(cx), r4(levels[k]), r4(cz), r4(yaw)]]}))
    mid = (a0 - sgn * landing / 2) % 360
    return {"parts": out, "exits": [mid, (mid + 180) % 360], "steps": steps}


def switchback(flights, rise, run, w, gap, depth, at, soffit=.25):
    """A SWITCHBACK STAIR in a stair tower (2026-12-22, djenne.py): `flights` is a list of riser counts, one a flight;
    each climbs onto a landing `depth` deep spanning both lanes (2w + gap), and the next goes back beside it -- up and
    down the tower's length, the odd flights over the first, the even over the second. One `staircase` part (a walk), placed at `at` [x, y, z, yaw]: its FOOT's middle, the first
    flight climbing the placement's local +x, the second lane `w + gap` to its local +z (the placement's yaw turns both).
    The stair then fills local x from -depth to n*run + depth and local z from -w/2 to w + gap + w/2; it arrives on the
    last landing (at the foot end if the count of flights is even)."""
    s = (w + gap) / 2
    def node(k):
        land = {"depth": depth, "width": r4(2 * w + gap), "shift": r4(s)}
        if k + 1 < len(flights):
            land["then"] = [{"from": "back", "at": r4(s), **node(k + 1)}]
        return {"flight": flights[k], "width": w, "landing": land}
    return {"type": "staircase", "rise": r4(rise), "run": r4(run), "soffit": soffit, **node(0), "at": [[r4(v) for v in at]]}


def flights_along(path, y0, y1, w, rise=.18, run_min=.28, landing=1.6, min_leg=2.5):
    """(2026-12-22, Mont-Saint-Michel's Grand Degre) a STAIR THAT FOLLOWS A WINDING COURSE: straight flights up the legs of the
    polyline `path` [(x, z), ...] from y0 to y1, a landing `landing` long at the head of each (where the course turns), the
    treads' run the same in every flight -- the legs' lengths (less their landings) shared out. Legs shorter than
    `min_leg` are taken into the next. Returns [(placement [x, y, z, yaw] of the flight's foot, steps, run, rise, landing)]
    for `flight` parts `w` wide (climbing local +x, the width over local -z..0, as flight_foot places them); raises when
    the course is too short for treads of `run_min`."""
    pts = [tuple(p) for p in path]
    legs, acc = [], None
    for a, b in zip(pts, pts[1:]):
        if acc is None: acc = [a, b]
        else: acc[1] = b
        if math.dist(*acc) >= min_leg: legs.append(tuple(acc)); acc = None
    if acc is not None:
        if legs: legs[-1] = (legs[-1][0], acc[1])
        else: legs.append(tuple(acc))
    n_tot = max(1, round((y1 - y0) / rise)); r_ = (y1 - y0) / n_tot
    avail = [max(0.0, math.dist(a, b) - landing) for a, b in legs]
    run = sum(avail) / n_tot
    if run < run_min: raise ValueError(f"flights_along: {sum(avail):.1f} m of run for {n_tot} treads -- {run:.2f} m a tread")
    ns = [int(L // run) for L in avail]
    k = 0
    while sum(ns) < n_tot:
        i = max(range(len(ns)), key=lambda i: avail[i] - ns[i] * run); ns[i] += 1; k += 1
    out, y = [], y0
    for (a, b), n in zip(legs, ns):
        if n == 0: continue
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        rr = min(run, (L - .4) / n)
        x, z, yaw = flight_foot(a, d, w)
        out.append(([r4(x), r4(y), r4(z), r4(yaw)], n, r4(rr), r4(r_), r4(max(.4, L - n * rr))))
        y += n * r_
    return out


def outer_spiral(cx, cz, y0, R0, turns, rise, tread, batter=0.0, ccw=True, start=0.0, step=1.0, overlap=0.0, seg=32, foot=10,
                 pitches=None, strips=1, landing=0.0):
    """THE OUTER SPIRAL RAMP (2026-12-22, samarra.py: the Malwiya): a ramp wound `turns` (whole) times round the OUTSIDE
    of a cone, each turn's wall standing on the turn below, so the cone climbs in a spiral step -- the ramp `tread` wide,
    unrailed, its outer edge at R0 where it starts (on y0, at the angle `start`: radians from +z toward +x) and drawn in by
    tread + batter a turn, rising `rise` in all: the same a turn, or by `pitches` (one a turn, summing to `rise`: shorter
    turns higher up keep the narrow top turns' slope down). `ccw`: anticlockwise seen from above (+x east, +z south: from
    the south round by the east). `sweep`s (walked), their section the tread on top of the wall under it: that wall's
    outer face leans in `batter` a turn (at the mean pitch) and reaches down onto the turn below (its inner face under
    the tread's inner edge, or `overlap` further in); `strips` > 1 cuts the tread lengthwise, so the triangles of a tight
    turn take the slope of their own strip, not of the steep inner edge; `landing` (turns) runs the ramp on LEVEL past its
    top (on round to a door it ends at). The FIRST turn is cut in `foot` pieces whose
    walls reach down only to y0 (and less than a piece's rise under it), so nothing hangs below what the spiral stands on.
    Returns (parts, info): parts [(suffix, part dict)] -- "" the turns after the first, "foot k" the first's pieces;
    info.ro(t) the outer edge's radius after t turns, info.y(t) the tread's height, info.t_of(y), info.xz(t, r) the plan
    point at radius r, info.pitches, info.draw (the radius lost a turn), info.core(y): the radius of the solid CONE inside
    that touches every tread's inner edge -- up to y(turns - 1); above the last turn's start the core is the caller's top
    storey, inside the last treads. Build it with `spiral_core` (drums under 2 m: the reach check reads a tall solid
    with the turns' undersides inside it as a room)."""
    P = list(pitches) if pitches else [rise / turns] * turns
    assert len(P) == turns and abs(sum(P) - rise) < 1e-6, "pitches: one a turn, summing to rise"
    Y = [y0]
    for p_ in P: Y.append(Y[-1] + p_)
    mean = rise / turns
    draw = tread + batter
    sg = 1.0 if ccw else -1.0
    ro = lambda t: R0 - draw * t
    def y(t):
        if t >= turns: return Y[-1]
        k = max(0, min(turns - 1, int(math.floor(t))))
        return Y[k] + P[k] * (t - k)
    def t_of(yy):
        k = 0
        while k < turns - 1 and yy > Y[k + 1]: k += 1
        return k + (yy - Y[k]) / P[k]
    xz = lambda t, r: (cx + r * math.sin(start + sg * 2 * math.pi * t), cz + r * math.cos(start + sg * 2 * math.pi * t))
    def sweep(t0, t1, h):
        n = max(2, int(round((t1 - t0) * seg)))
        pts = []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            x, z = xz(t, ro(t) - tread / 2)
            pts.append([r4(x), r4(y(t)), r4(z)])
        # (u to the right of the way the path runs: outward on an anticlockwise spiral, inward on a clockwise one)
        top = [[tread / 2 - tread * j / strips, 0] for j in range(strips)]
        prof = [[-tread / 2 - overlap, -h], [tread / 2 + batter * h / mean, -h]] + top + [[-tread / 2 - overlap, 0]]
        if not ccw: prof = [[-u, v] for u, v in prof[::-1]]
        return {"type": "sweep", "path": pts, "step": step, "profile": [[r4(u), r4(v)] for u, v in prof], "walked": True}
    parts = [("", sweep(1.0, turns + landing, max(P)))]
    for k in range(foot):
        t0, t1 = k / foot, (k + 1) / foot
        parts.append((f"foot {k + 1}", sweep(t0, t1, max(.3, y(t1) - y0))))

    class info: pass
    info.ro, info.y, info.t_of, info.xz, info.pitches, info.draw, info.Y = ro, y, t_of, xz, P, draw, Y
    info.pitch = mean
    info.core = lambda yy: ro(t_of(yy)) - tread
    return parts, info


def spiral_core(info, y_from, y_to, h=1.9):
    """the cone inside an `outer_spiral` from y_from to y_to as stacked drums (each under 2 m tall: inside a solid the
    turns' undersides would otherwise stand over a 'floor' with headroom; cut at every turn's height too, where the cone
    bends): [(y, height, radius at its foot, taper)]"""
    cuts = [y_from] + [v for v in info.Y if y_from + 1e-6 < v < y_to - 1e-6] + [y_to]
    out = []
    for lo, hi in zip(cuts, cuts[1:]):
        n = max(1, int(math.ceil((hi - lo) / h - 1e-9)))
        for k in range(n):
            a, b = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            out.append((a, b - a, info.core(a), info.core(b) / info.core(a)))
    return out


def drifting_spiral(start, d0, y0, y1, target, w=1.2, rise=.17, run=.27, half=1.9, nmin=4, nmax=14, turn=1):
    """(2026-12-23, tokyo_tower.py) A SQUARE SPIRAL STAIR THAT DRIFTS WITH WHAT HOLDS IT -- up a leaning lattice leg,
    where a stair stacked plumb would walk out of the leg: straight flights round four sides, each arriving on a square
    landing `w` by `w` (the flight's own `landing`), the next turned a quarter (`turn` +1: +x, +z, -x, -z...) from its
    side. Each flight's length is chosen so its landing lands near the far side of a square loop `half` round
    `target(y)` -> (x, z), the loop's centre at the height it arrives -- so the spiral follows the leg in and up.
    `start` (x, z) is the first flight's foot middle, `d0` its direction (0 +x, 1 +z, 2 -x, 3 -z). The risers are one
    height, (y1 - y0) over a whole count near `rise`; each flight nmin..nmax of them (the last takes what is left).
    Returns [{"at": [x, y, z, yaw] for a `flight` part (its foot; climbing local +x, width over local -z..0), "steps",
    "rise", "run", "landing": w, "foot" (x, z) its foot's middle, "dir" (dx, dz), "box": (x0, y0, z0, x1, y1, z1) round its treads and landing}] -- the boxes for a
    lattice to keep clear of (lattice.clear_of) and a floor's opening."""
    D = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    N = max(1, round((y1 - y0) / rise)); r = (y1 - y0) / N
    F = list(start); k = d0 % 4; left = N; y = y0; out = []
    while left > 0:
        d = D[k]
        along = F[0] * d[0] + F[1] * d[1]
        n = nmin
        for _ in range(3):
            c = target(y + n * r)
            want = c[0] * d[0] + c[1] * d[1] + half
            n = max(nmin, min(nmax, round((want - along - w / 2) / run)))
        if left - n < nmin: n = left if left <= nmax + 2 else left - nmin
        n = min(n, left)
        x, z, yaw = flight_foot(F, d, w)
        L = n * run
        ex, ez = F[0] + d[0] * (L + w), F[1] + d[1] * (L + w)
        px, pz = -d[1] * w / 2, d[0] * w / 2                      # half the width across
        xs = [F[0] + px, F[0] - px, ex + px, ex - px]; zs = [F[1] + pz, F[1] - pz, ez + pz, ez - pz]
        out.append({"at": [r4(x), r4(y), r4(z), r4(yaw)], "steps": n, "rise": r4(r), "run": run, "landing": w, "foot": tuple(F), "dir": d,
                    "box": (min(xs), y, min(zs), max(xs), y + n * r, max(zs))})
        y += n * r; left -= n
        lc = (F[0] + d[0] * (L + w / 2), F[1] + d[1] * (L + w / 2))   # the landing's middle
        k = (k + turn) % 4; d2 = D[k]
        F = [lc[0] + d2[0] * w / 2, lc[1] + d2[1] * w / 2]
    return out
