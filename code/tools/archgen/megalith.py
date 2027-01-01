# MEGALITHS (2026-12-22, stonehenge.py): the shared pieces of a prehistoric stone monument -- a stone circle, a
# trilithon, a henge, a dolmen, an alignment. Plain dicts for Doc.add (kit's style); no part names chosen here.
#   dressed_upright   a pounded-to-shape standing stone (Stonehenge's sarsens): a rounded rectangle in section, swelling a
#                     little (entasis), each face nudged from a seeded draw, its head level -- optionally a TENON on top
#                     (one, a trilithon upright's) built into the same loft, so a leaning stone carries it
#   tenon_places      the placements of the two knobs on a circle upright whose lintels are gone (a `tenon_part`)
#   curved_lintel     a lintel dressed to the curve of its ring (Stonehenge's outer circle), laid on two uprights
#   fallen_block      a dressed block lying in the turf (a fallen lintel or upright), its top known along its length, so
#                     `mortise_places` can set the sockets' dark hollows on it
#   earthwork_ring    a henge's BANK (or a counterscarp): bell-section loft segments round a ring, with gaps (entrances)
#   ring_band         a ring band (a ditch, a path round) as sector prisms with gaps, by compass bearings
#   strip_plan        a band of width w along a polyline, as one plan polygon (a path, a track)
#   bearing_pt        a compass bearing (degrees from north, clockwise) and a radius -> (x, z) (x east, z south)
# The rough monolith and the fallen boulder are kit.rough_stone / kit.lying_stone (re-exported here).
import math, random
from kit import r4, rough_stone, lying_stone, yaw_along  # noqa: F401  (re-exported)


def bearing_pt(b, r, cx=0.0, cz=0.0):
    """(x, z) at compass bearing b (degrees, 0 north, 90 east) and radius r round (cx, cz); x east, z south"""
    a = math.radians(b)
    return (cx + r * math.sin(a), cz - r * math.cos(a))


def dressed_upright(w, t, h, seed=0, sink=0.5, taper=0.9, n=4.2, rough=0.05, sides=16, swell=0.04, inner_flat=True,
                    tenon=None, head_slope=0.0, **kw):
    """a DRESSED STANDING STONE as a `loft` up y: w wide (local x), t thick (local z; +z its inner face), h over the turf,
    its foot `sink` under it. A rounded rectangle (superellipse `n`) narrowing to `taper` of its width at the head and
    swelling by `swell` a third of the way up; each section's sides nudged by `rough` from the seeded draw (no two stones
    alike), the inner face (+z) kept flatter when `inner_flat` (the sarsens' inner faces were dressed smoothest).
    head_slope: the head's fall across the width (m; a worn crown). tenon: (radius, height) -- a knob on the head's middle
    (a trilithon upright's single tenon), part of the loft."""
    R = random.Random(seed)
    j = lambda k=1.0: 1 + R.uniform(-rough, rough) * k
    fr = [(-sink, 1.0), (0.0, 1.0), (h * .18, 1.0 + swell * .6), (h * .38, 1.0 + swell), (h * .6, 1.0 + swell * .4 - (1 - taper) * .35),
          (h * .82, (1 + taper) / 2), (h * .96, taper)]
    secs = []
    for s, f in fr:
        a = w / 2 * f * j(); a2 = w / 2 * f * j()
        b = t / 2 * (0.6 + 0.4 * f) * (j(.4) if inner_flat else j()); b2 = t / 2 * (0.6 + 0.4 * f) * j(1.4)
        secs.append({"s": r4(s), "u": r4(w * rough * .35 * R.uniform(-1, 1)), "v": r4(t * rough * .3 * R.uniform(-1, 1)),
                     "a": r4(a), "a2": r4(a2), "b": r4(b), "b2": r4(b2), "n": r4(n * j(2))})
    last = secs[-1]
    top = {**last, "s": r4(h), "a": r4(last["a"] * .93), "a2": r4(last["a2"] * .93), "b": r4(last["b"] * .9), "b2": r4(last["b2"] * .9),
           "v": r4(last["v"]), "u": r4(last["u"])}
    secs.append(top)
    if tenon:
        tr, th = tenon
        secs.append({"s": r4(h + .02), "u": top["u"], "v": top["v"], "a": r4(tr), "a2": r4(tr), "b": r4(tr * .8), "b2": r4(tr * .8), "n": 2.6})
        secs.append({"s": r4(h + th), "u": top["u"], "v": top["v"], "a": r4(tr * .75), "a2": r4(tr * .75), "b": r4(tr * .6), "b2": r4(tr * .6), "n": 2.4})
    d = {"type": "loft", "axis": "y", "sides": sides, "sections": secs, **kw}
    return d


def tenon_places(x, z, yaw, h, w, k=0.27):
    """the two TENONS on a circle upright's head (each lintel end had one socket): at +-k*w along its width"""
    c, s = math.cos(yaw), math.sin(yaw)              # (local +x goes to (cos yaw, -sin yaw))
    return [[r4(x + c * d), r4(h - .03), r4(z - s * d), r4(yaw)] for d in (-k * w, k * w)]


def tenon_part(r=0.2, h=0.22, **kw):
    """a tenon knob: a squat rounded stub, its foot at its placement"""
    return {"type": "loft", "axis": "y", "sides": 8,
            "sections": [{"s": 0.0, "a": r, "b": r * .85, "n": 2.4}, {"s": h * .6, "a": r * .95, "b": r * .8, "n": 2.4},
                         {"s": h, "a": r * .6, "b": r * .5, "n": 2.2}], **kw}


def curved_lintel(R, L, w, t, seed=0, rough=0.04, sides=12, n=4.0, **kw):
    """a LINTEL DRESSED TO ITS RING: a `loft` along local x, L long, w across (local z: +z toward the ring's centre), t
    tall, its underside at y 0, its middle on the ring's middle line (radius R) -- the ends curving in to keep on it.
    Place it with yaw = yaw_along(tangent) (local +z then points inward for a clockwise tangent)"""
    Rr = random.Random(seed)
    j = lambda: 1 + Rr.uniform(-rough, rough)
    secs = []
    for f in (-.5, -.47, -.3, 0.0, .3, .47, .5):
        s = L * f; off = R - math.sqrt(max(0.0, R * R - s * s))
        g = .92 if abs(f) == .5 else 1.0
        a = w / 2 * g * j(); bt = t / 2 * g * j()
        secs.append({"s": r4(s), "u": r4(off), "v": r4(t / 2), "a": r4(a), "a2": r4(a * j()), "b": r4(bt), "b2": r4(t / 2 * g), "n": n})
    return {"type": "loft", "axis": "x", "sides": sides, "sections": secs, **kw}


def fallen_block(L, w, t, seed=0, sink=0.15, n=4.0, rough=0.06, sides=12, broken=False, **kw):
    """a DRESSED BLOCK LYING in the turf (a fallen lintel, a fallen upright): a `loft` along local x, L long, w across
    (local z), t thick, sunk `sink`; one end ragged and square if `broken`. Returns (part dict, top(s)): top(s) the height
    of its upper face at s along it (for mortise_places)"""
    R = random.Random(seed)
    j = lambda: 1 + R.uniform(-rough, rough)
    prof = ((-.5, .6 if not broken else .95), (-.44, .95), (-.3, 1.0), (0.0, 1.0), (.3, .98), (.44, .93), (.5, .6))
    secs, tops = [], []
    for f, g in prof:
        a = w / 2 * g * j(); b = t / 2 * (.6 + .4 * g)
        v = t / 2 - sink
        secs.append({"s": r4(L * f), "u": r4(w * rough * .3 * R.uniform(-1, 1)), "v": r4(v), "a": r4(a), "a2": r4(a * j()),
                     "b": r4(b), "b2": r4(b), "n": n})
        tops.append((L * f, v + b))
    def top(s):
        for (s0, y0), (s1, y1) in zip(tops, tops[1:]):
            if s0 <= s <= s1: return y0 + (y1 - y0) * (s - s0) / (s1 - s0)
        return tops[-1][1]
    return {"type": "loft", "axis": "x", "sides": sides, "sections": secs, **kw}, top


def mortise_places(x, z, yaw, top, at_s, y0=0.0):
    """the MORTISE hollows on a block lying face-up (a fallen lintel): at the distances at_s along it, on its top (`top`
    from fallen_block), as placements for a thin dark disc (a `mortise_part`)"""
    c, s = math.cos(yaw), math.sin(yaw)
    return [[r4(x + c * d), r4(y0 + top(d) - .025), r4(z - s * d), r4(yaw)] for d in at_s]


def mortise_part(r=0.24, **kw):
    """a mortise's dark hollow, drawn as a thin oval disc just proud of the stone's face"""
    return {"type": "prism", "plan": {"sides": 10, "radius": r}, "height": .04, "flatRoof": True, "stretch": [1.25, 1, 1], **kw}


def earthwork_ring(r, width, height, gaps=(), n=72, cx=0.0, cz=0.0, sides=8):
    """a henge's BANK as a ring of bell-section loft segments (`half` + `hill`): crest on radius r, `width` across its
    foot, `height` high; gaps: [(bearing0, bearing1), ...] left open (entrances). Returns the part dict (one loft placed
    round the ring: `at` holds a placement per segment), or None if every segment falls in a gap"""
    def in_gap(b): return any(a0 <= (b % 360) <= a1 for a0, a1 in gaps)
    seg = 2 * math.pi * r / n
    at = []
    for k in range(n):
        b = (k + .5) * 360 / n
        if in_gap(b - 360 / n * .3) or in_gap(b + 360 / n * .3): continue
        x, z = bearing_pt(b, r, cx, cz)
        at.append([r4(x), 0, r4(z), r4(-math.radians(b))])     # (local x along the tangent, clockwise)
    if not at: return None
    L = seg * 1.12
    return {"type": "loft", "axis": "x", "half": True, "hill": True, "sides": sides,
            "sections": [{"s": r4(-L / 2), "a": r4(width / 2), "b": r4(height * .9)}, {"s": 0.0, "a": r4(width / 2), "b": r4(height)},
                         {"s": r4(L / 2), "a": r4(width / 2), "b": r4(height * .9)}], "at": at}


def ring_band(r_in, r_out, gaps=(), n=96, cx=0.0, cz=0.0):
    """a RING BAND (a ditch's floor, a path round) as sector plans -- [[x, z], ...] each -- with gaps by compass bearing
    [(b0, b1), ...]; for prism parts (`plan: {points}`)"""
    gaps = sorted(((g0 % 360, g1 % 360) for g0, g1 in gaps), key=lambda g: g[0])
    if gaps:
        spans = [(gaps[i][1], gaps[(i + 1) % len(gaps)][0] + (360 if i + 1 == len(gaps) else 0)) for i in range(len(gaps))]
    else:
        spans = [(0.0, 360.0)]
    out = []
    for b0, b1 in spans:
        k = max(1, math.ceil((b1 - b0) / 80))
        for jj in range(k):
            c0, c1 = b0 + (b1 - b0) * jj / k, b0 + (b1 - b0) * (jj + 1) / k
            m = max(2, math.ceil(n * (c1 - c0) / 360))
            arc_ = [c0 + (c1 - c0) * i / m for i in range(m + 1)]
            out.append([[r4(v) for v in bearing_pt(b, r_out, cx, cz)] for b in arc_] +
                       [[r4(v) for v in bearing_pt(b, r_in, cx, cz)] for b in reversed(arc_)])
    return out


def strip_plan(pts, w):
    """a band w wide along the polyline pts [(x, z), ...] as one plan polygon (mitred at the folds, the mitre capped at
    2w): a path, a track. Drop repeated points first; a path that folds back on itself makes a bad polygon."""
    P = [pts[0]] + [p for a, p in zip(pts, pts[1:]) if math.dist(a, p) > 1e-3]
    hw = w / 2; L, Rr = [], []
    for i, p in enumerate(P):
        ds = []
        if i > 0: ds.append((p[0] - P[i - 1][0], p[1] - P[i - 1][1]))
        if i + 1 < len(P): ds.append((P[i + 1][0] - p[0], P[i + 1][1] - p[1]))
        ns = [(-d[1] / math.hypot(*d), d[0] / math.hypot(*d)) for d in ds]
        nx, nz = sum(q[0] for q in ns), sum(q[1] for q in ns); m = math.hypot(nx, nz) or 1
        nx, nz = nx / m, nz / m
        cos = nx * ns[0][0] + nz * ns[0][1]
        k = min(hw / max(cos, 1e-3), 2 * w)
        L.append([r4(p[0] + nx * k), r4(p[1] + nz * k)]); Rr.append([r4(p[0] - nx * k), r4(p[1] - nz * k)])
    return L + Rr[::-1]


def boulder_stone(w, t, h, seed=0, sink=0.3, n=2.5, rough=0.1, sides=16, **kw):
    """an UNSHAPED MONOLITH (the Heel Stone, a menhir): a `loft` up y, w by t at its foot, h over the turf, bulging and
    drawing in irregularly to a ROUNDED crown (no point, no flat head) -- each section nudged by `rough` from the seed"""
    R = random.Random(seed)
    j = lambda: 1 + R.uniform(-rough, rough)
    prof = [(-sink, 1.0), (0.0, 1.0), (.25, 1.04), (.5, .95), (.7, .84), (.84, .7), (.93, .52), (.98, .3), (1.0, .08)]
    secs = []
    for f, g in prof:
        a = w / 2 * g * j(); b = t / 2 * g * j()
        secs.append({"s": r4(h * f if f > 0 else f), "u": r4(w * rough * .4 * R.uniform(-1, 1)), "v": r4(t * rough * .4 * R.uniform(-1, 1)),
                     "a": r4(a), "a2": r4(a * j()), "b": r4(b), "b2": r4(b * j()), "n": r4(n * j())})
    return {"type": "loft", "axis": "y", "sides": sides, "sections": secs, **kw}


def disc_on_face(r=0.25, toward=(1.0, 0.0), **kw):
    """a dark hollow on a VERTICAL face (a mortise in the side of a lintel lying on its edge): a thin disc stood up, its
    face looking along `toward` (dx, dz) -- placements are the hollow's centre, just inside the face"""
    return {"type": "prism", "plan": {"sides": 10, "radius": r}, "height": .04, "flatRoof": True, "stretch": [1.25, 1, 1],
            "lean": {"deg": 90, "toward": [r4(toward[0]), r4(toward[1])], "at": [0, 0, 0], "each": True}, **kw}
