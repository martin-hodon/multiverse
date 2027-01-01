"""ROMANESQUE REVIVAL KIT (2026-12-22, for Neuschwanstein; docs/arch-fidelity.md 2.3): the pieces the historicist
castle of Ludwig II's kind is put together from, written as the engine's own parts by a generator -- with the plan
arithmetic of brickgothic.py (faces of an outline, ccw winding) and the newel tower of curtain.py, free of a curtain.

  lights(at, n, w, sill, spring, gap)        an ARCADED WINDOW: n round-arched lights side by side (1 a single window,
                                             2 a biforium, 3 a triforium) on a narrow colonnette's gap, centred `at`
  light_row(L, every, n, w, sill, spring, end, clear)   such groups every `every` metres along a face L long, centred,
                                             kept `end` from its corners and off the `clear` stretches [(a, b)]
  facade(P, splits, per_face)                an enclosure's `faces` from per_face(i, mid, e, n, L) -> [ops of tier 0, ...]
  polygon(c, R, n, out)                      a regular n-gon round c (x, z), R to its corners, a FACE (not a corner)
                                             looking along the unit `out`; its faces' indices then follow ccw()
  newel_tower(add, name, pts, y0, top, levels, doors, ...)   A STAIR TOWER on any plan: walls from y0 to top with a
                                             door at each level where asked, a spiral (newel) stair from y0 to the
                                             highest level, a floor round its well at every level -- its turn and yaw
                                             searched so every floor is stepped onto where it is wide (curtain.py's rule)
  corbel_turret(add, name, places, R, H, rise, ...)   BARTIZANS: round turrets corbelled out of a wall's corner -- three
                                             corbel courses under the foot, a solid shaft with belts, a cornice, a
                                             tall slate cone and a gilt finial (one part each for every copy);
                                             `cantilever`ed (they hang on the corbels)
  crag(add, name, f, box, cell, fine, ...)   a MOUNTAIN from a height function as `terrain` sheets: the slopes and the
                                             bare ROCK (steep cells where allowed, no lone patches, broken into ledges),
                                             a fine grid near the building inside a coarse one (seamless); -> Crag
                                             (its y(x, z) and rock(x, z))
  spruces(add, name, pts, ...)               conifers on a slope: a dark cone each, sunk into the ground

Frame: x east, z south, y up. Outlines as [(x, z), ...]."""
import math
from brickgothic import ccw, faces, area2
from curtain import inset_world

r4 = lambda v: round(v, 4)
ROUND = {"profile": "semicircular"}


# ---------------------------------------------------------------------------------------------------- openings
def lights(at, n, w, sill, spring, gap=0.3, head=ROUND, **kw):
    """n round-arched lights w wide on colonnettes `gap` wide, the group centred `at` along the face"""
    span = n * w + (n - 1) * gap
    return [{"at": r4(at - span / 2 + w / 2 + k * (w + gap)), "width": r4(w), "sill": r4(sill), "springing": r4(spring), "head": head, **kw}
            for k in range(n)]


def light_row(L, every, n, w, sill, spring, end=1.6, clear=(), gap=0.3, **kw):
    """groups of n lights every `every` metres along a face L long, centred; none within `end` of a corner or within half
    a metre of a `clear` stretch (a door, a tower against the face)"""
    span = n * w + (n - 1) * gap
    k = max(0, int((L - 2 * end - span) // every) + 1) if L - 2 * end >= span else 0
    out = []
    for j in range(k):
        a = (j - (k - 1) / 2) * every
        if any(a + span / 2 > c0 - .5 and a - span / 2 < c1 + .5 for c0, c1 in clear): continue
        out += lights(a, n, w, sill, spring, gap, **kw)
    return out


def facade(P, splits, per_face):
    """the `faces` of an enclosure on outline P (already ccw()): per_face(i, mid, e, n, L) returns one list of openings
    per tier (len(splits) + 1 of them; the tiers are `splits` high, the last the rest)"""
    out = {}
    for i, (m, e, n, L) in enumerate(faces(P)):
        o = per_face(i, m, e, n, L)
        out[str(i)] = [{"h": r4(h), "openings": o[k]} for k, h in enumerate(splits)] + [{"openings": o[len(splits)]}]
    return out


def along(P, i, q):
    """how far along face i of P (from its middle, toward P[i+1]) the point q lies"""
    m, e, n, L = faces(P)[i]
    return (q[0] - m[0]) * e[0] + (q[1] - m[1]) * e[1]


def face_toward(P, d):
    """the index of the face of P whose outward normal is nearest the unit direction d"""
    return max(range(len(P)), key=lambda i: faces(P)[i][2][0] * d[0] + faces(P)[i][2][1] * d[1])


# ---------------------------------------------------------------------------------------------------- plans
def polygon(c, R, n, out=(0.0, 1.0)):
    """a regular n-gon about c, R to its corners, one face's middle looking along `out`; ccw() winding"""
    a0 = math.atan2(out[0], out[1])
    pts = [(c[0] + R * math.sin(a0 + (k + .5) * 2 * math.pi / n), c[1] + R * math.cos(a0 + (k + .5) * 2 * math.pi / n)) for k in range(n)]
    return ccw(pts)


def centroid(P):
    a = area2(P); cx = cz = 0.0
    for i in range(len(P)):
        (x0, z0), (x1, z1) = P[i], P[(i + 1) % len(P)]
        k = x0 * z1 - x1 * z0; cx += (x0 + x1) * k; cz += (z0 + z1) * k
    return (cx / (3 * a), cz / (3 * a))


# ---------------------------------------------------------------------------------------------------- the stair tower
def _ray_room(inner, so, ph):
    """from so toward the world angle ph ((sin, cos)): how far to the inner wall"""
    dx, dz = math.sin(ph), math.cos(ph); best = 1e9; n = len(inner)
    for i in range(n):
        (ax, az), (bx, bz) = inner[i], inner[(i + 1) % n]; ex, ez = bx - ax, bz - az
        den = dx * ez - dz * ex
        if abs(den) < 1e-12: continue
        lam = ((ax - so[0]) * ez - (az - so[1]) * ex) / den; mu = ((ax - so[0]) * dz - (az - so[1]) * dx) / den
        if lam > 0 and -1e-6 <= mu <= 1 + 1e-6: best = min(best, lam)
    return best


def newel_tower(add, name, pts, y0, top, levels, doors=(), t=0.7, sr=1.2, rise=0.18, win=None, slit=(0.35, 1.6),
                deck=False, stair_at=None, warn=print, about=None, **kw):
    """A STAIR TOWER on the plan `pts` (any polygon; polygon() for a round one): walls `t` thick from y0 to `top`; a
    SPIRAL STAIR (radius sr, on its centroid or `stair_at`) from y0 up to max(levels), and a floor round its well at
    every one of `levels` (and a walked DECK at `top`, the stair arriving through it, when deck: then `top` is among the
    stair's arrivals); `doors` [(y, (dx, dz), w, h[, (x, z)])]: a doorway at height y in the face looking along (dx, dz), at its middle or
    centred at the point given -- the door through to the building the tower stands against, or the ground door; slits (w, h) in the other faces, one a
    storey, every other face. Returns the tower's outline (ccw) and the names of its parts."""
    P = ccw(pts); F = faces(P); c = stair_at or centroid(P)
    arrive = sorted(set([r4(y) for y in levels] + ([r4(top)] if deck else [])))
    splits = [r4(b - a) for a, b in zip([y0] + arrive, arrive)]               # (a tier a storey: y0 -> level 1 -> ...)
    if deck: splits = splits[:-1]
    H = top - y0
    door_at = {}
    for dd in doors:                                       # (y, direction, w, h[, a point on the face the door is centred at])
        y, d, w, h = dd[:4]; i = face_toward(P, d)
        door_at.setdefault((i, r4(y)), []).append((w, h, r4(along(P, i, dd[4])) if len(dd) > 4 else 0))
    bases = [y0] + arrive[:len(splits)]
    def per_face(i, m, e, n, L):
        out = []
        for k, b in enumerate(bases):
            ops = [{"at": a, "width": w, "sill": 0, "springing": r4(h - w / 2), "head": ROUND, "glass": False} for w, h, a in door_at.get((i, r4(b)), [])]
            hh = (splits[k] if k < len(splits) else top - b)
            if not ops and i % 2 == 0 and hh > slit[1] + 1.2 and L > slit[0] + .6:
                s = win or slit
                ops = [{"at": 0, "width": s[0], "sill": r4(min(1.4, hh * .4)), "springing": r4(min(1.4, hh * .4) + s[1]), "head": ROUND}]
            out.append(ops)
        return out
    names = []
    tw = {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "thickness": t, "height": r4(H), "glass": True, "interior": True,
          "courses": True, "faces": facade(P, splits, per_face), "at": [[0, r4(y0), 0, 0]], **kw}
    if about: tw["_about"] = about
    names.append(add(name, tw))
    inner = inset_world(P, t)
    hi = max(arrive)
    # the newel's turn a step and its yaw: every floor met where it is wide (curtain.py _newel_turn)
    n_ = max(1, round((hi - y0) / rise)); rise = (hi - y0) / n_
    ms = [round((y - y0) / rise) for y in arrive]
    rArc = (sr + .15) / 2; lo = max(18.0, math.degrees(.21 / rArc)); hi_t = 360.0 / ((2.12 + rise) / rise)
    room = lambda ph: _ray_room(inner, c, ph) - sr - .1
    best = None
    for tdeg in [lo + k * .5 for k in range(int((hi_t - lo) / .5) + 1)]:
        tr = math.radians(tdeg)
        for j in range(72):
            yw = j * math.pi / 36
            score = min([room(yw)] + [room(yw + (m - .5) * tr) for m in ms])
            key = (min(score, .9), -abs(tdeg - 28))
            if best is None or key > best[0]: best = (key, tdeg, yw, score)
    _, tdeg, yw, score = best
    if score < .6: warn(f"{name}: its newel stair meets a floor where only {max(0, score):.2f} m is beside the well")
    names.append(add(f"{name} stair", {"type": "spiral-stair", "radius": r4(sr), "newel": .15, "turn": r4(tdeg), "top": r4(hi - y0), "steps": n_,
                                        "soffit": .2, "landing": 0, "railing": False, "at": [[r4(c[0]), r4(y0), r4(c[1]), r4(yw)]]}))
    rel = [[r4(x - c[0]), r4(z - c[1])] for x, z in inner]
    well = {"well": {"radius": r4(sr + .1), "sides": 12, "at": [0, 0]}}
    for j, y in enumerate(arrive):
        last = deck and abs(y - top) < 1e-6
        pl = [[r4(x - c[0]), r4(z - c[1])] for x, z in (P if last else inner)]
        names.append(add(f"{name} {'deck' if last else 'floor ' + str(j + 1)}", {"type": "prism", "plan": {"points": pl, **well}, "height": .3, "walked": True,
                                                                               **({"flatRoof": True} if last else {}), "at": [[r4(c[0]), r4(y - .3), r4(c[1]), 0]]}))
    return P, names


# ---------------------------------------------------------------------------------------------------- bartizans
def corbel_turret(add, name, places, R, H, rise, sides=8, corbel=1.6, belts=2, cornice=0.35, finial=1.6, about=None):
    """corbelled round turrets at `places` [(x, y, z)]: y the foot of the shaft, the corbel courses hanging under it
    `corbel` deep, a solid shaft R across its corners and H tall with `belts` belt courses, a cornice, a slate cone
    `rise` tall and a gilt finial -- the parts '<name> shafts', '<name> corbels', '<name> cones', '<name> finials'"""
    at = lambda dy=0.0: [[r4(x), r4(y + dy), r4(z), 0] for x, y, z in places]
    pl = lambda r: {"sides": sides, "radius": r4(r)}
    for k, f in enumerate((.35, .65, .9)):
        add(f"{name} corbel {k + 1}", {"type": "prism", "plan": pl(R * f), "height": r4(corbel / 3), "flatRoof": True,
                                       "at": at(-corbel + corbel / 3 * k), "cantilever": True,
                                       **({"_about": "the corbel courses it is carried out on, widening upward"} if k == 0 else {})})
    d = {"type": "prism", "plan": pl(R), "height": r4(H), "flatRoof": True, "at": at(), "cantilever": True}
    if about: d["_about"] = about
    add(f"{name} shafts", d)
    if belts:
        add(f"{name} belts", {"type": "prism", "plan": pl(R + .08), "height": .18, "flatRoof": True, "cantilever": True,
                              "at": [[r4(x), r4(y + H * (b + 1) / (belts + 1)), r4(z), 0] for x, y, z in places for b in range(belts)]})
    add(f"{name} cornices", {"type": "prism", "plan": pl(R + .18), "height": cornice, "flatRoof": True, "at": at(H), "cantilever": True})
    add(f"{name} cones", {"type": "dome", "radius": r4(R + .28), "thickness": 0, "sides": max(8, sides), "head": {"profile": "trigonal", "rise": r4(rise)},
                          "at": at(H + cornice), "cantilever": True})
    if finial:
        add(f"{name} finials", {"type": "column", "radius": r4(max(.05, R * .045)), "height": finial, "sides": 6, "taper": .3,
                                "at": at(H + cornice + rise - .1), "cantilever": True})
    return [f"{name} shafts", f"{name} cones", f"{name} finials"]


# ---------------------------------------------------------------------------------------------------- ground
class Crag:
    """what crag() built: the ground's height where the engine draws it (`y(x, z)`) and whether a point is on bare rock
    (`rock(x, z)`) -- for setting things on it (trees off the rock, a socle down to it)"""
    def __init__(s, grids):
        s.grids = grids                       # [(x0, z0, cell, H, rock cells, box or None)], the fine one first

    def _grid(s, x, z):
        for g in s.grids:
            x0, z0, cell, H, _, box = g
            if box is None or (box[0] <= x <= box[2] and box[1] <= z <= box[3]): return g
        return s.grids[-1]

    def y(s, x, z):
        x0, z0, cell, H, _, _ = s._grid(x, z)
        return terrain_y(H, x0, z0, cell, x, z)

    def rock(s, x, z, pad=0.0):
        """on a rock cell (or within `pad` metres of one)"""
        for dx, dz in ((0, 0),) + (((pad, 0), (-pad, 0), (0, pad), (0, -pad)) if pad else ()):
            x0, z0, cell, H, rk, _ = s._grid(x + dx, z + dz)
            if (int((x + dx - x0) // cell), int((z + dz - z0) // cell)) in rk: return True
        return False


def crag(add, name, f, box, cell, fine=None, fine_cell=None, steep=1.2, ledge=2.6, rock_ok=None, rock_at=None, coarse_rock=True, base=-1.0, seed=1,
         about=None, rock_about=None, keep=None):
    """a MOUNTAIN from a height function f(x, z) (metres) over box (x0, z0, x1, z1), as `terrain` sheets: '<name>' the
    slopes and '<name> rock' the bare rock, in `cell`-metre cells -- and, where `fine` (a box on the same grid lines) is
    given, '<name> near' and '<name> near rock' in `fine_cell` cells (the ground by a building is seen close; far out a
    coarse grid serves). The fine sheet's edge takes the coarse one's heights along it (its extra points on the coarse
    edges' straight lines), so the two meet without a crack.
      ROCK is a cell steeper than `steep` (rise over run, wavering a little cell to cell so its edge is ragged) where
    `rock_ok(x, z)` allows (the cliffs under the walls, a gorge's flanks: not a lone grey patch out in the wood), and
    every cell where `rock_at(x, z)` says (a wall's foot: no strip of grass against the masonry); a rock cell with fewer
    than two rock neighbours is grass again, a grass cell with three or more rock ones rock, and the sheet's outermost
    ring is never rock (the block's sides stay green); with `coarse_rock` False the coarse sheet is all grass (its big
    cells make big flat grey triangles: bare rock only where the fine grid can break it into ledges). Rock is broken into LEDGES: every point inside the rock pulled toward a terrace `ledge` metres
    apart and jittered, so a cliff is steps and faces, not one flat slab.
    `keep(x, z)` (2026-12-22, Mont-Saint-Michel): a cell whose middle it refuses is left out of both sheets -- an island's
    rock drawn without the sea floor round it (the flat a part of its own).
    Returns a Crag (its y(x, z) and rock(x, z))."""
    import random
    R = random.Random(seed)
    def make(x0, z0, x1, z1, c, edge=None):
        NX, NZ = int(round((x1 - x0) / c)) + 1, int(round((z1 - z0) / c)) + 1
        H = [[f(x0 + i * c, z0 + j * c) for i in range(NX)] for j in range(NZ)]
        if edge:                                    # (the fine sheet's rim on the coarse sheet's edges)
            for j in range(NZ):
                for i in range(NX):
                    if i in (0, NX - 1) or j in (0, NZ - 1): H[j][i] = edge(x0 + i * c, z0 + j * c)
        return NX, NZ, H
    def classify(NX, NZ, H, x0, z0, c, skip=None, ring=True):
        def is_steep(i, j):
            hs = (H[j][i], H[j][i + 1], H[j + 1][i], H[j + 1][i + 1])
            return (max(hs) - min(hs)) / c > steep * (1 + .22 * math.sin(i * 1.7 + j * 2.3))
        cells = {(i, j) for j in range(NZ - 1) for i in range(NX - 1) if not (skip and skip(i, j))
                 and (keep is None or keep(x0 + (i + .5) * c, z0 + (j + .5) * c))}
        inner = lambda i, j: not ring or 0 < i < NX - 2 and 0 < j < NZ - 2
        ok = lambda i, j: rock_ok is None or rock_ok(x0 + (i + .5) * c, z0 + (j + .5) * c)
        rock = {(i, j) for i, j in cells if is_steep(i, j) and inner(i, j) and ok(i, j)}
        if rock_at: rock |= {(i, j) for i, j in cells if inner(i, j) and rock_at(x0 + (i + .5) * c, z0 + (j + .5) * c)}
        nb = lambda i, j: sum((i + a, j + b) in rock for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for _ in range(2):
            rock = {(i, j) for i, j in rock if nb(i, j) >= 2} | {(i, j) for i, j in cells - rock if nb(i, j) >= 3 and inner(i, j) and ok(i, j)}
        return cells, rock
    def ledges(NX, NZ, H, rock, keep_rim):
        for j in range(NZ):
            for i in range(NX):
                if keep_rim and (i in (0, NX - 1) or j in (0, NZ - 1)): continue
                if all((i + a, j + b) in rock for a in (-1, 0) for b in (-1, 0)):
                    h = H[j][i]; t = round(h / ledge) * ledge
                    H[j][i] = .4 * h + .6 * t + R.uniform(-.35, .35) * ledge
    def grid(NX, NZ, H, cells):
        keep = {(i + a, j + b) for i, j in cells for a in (0, 1) for b in (0, 1)}
        return [" ".join(str(round(H[j][i] * 10)) if (i, j) in keep else "-" for i in range(NX)) for j in range(NZ)]
    def emit(nm, x0, z0, c, NX, NZ, H, cells, rock, ab, rab):
        add(nm, {"type": "terrain", "origin": [r4(x0), r4(z0)], "cell": c, "scale": .1, "base": base, "bottom": False, "walked": True,
                 "heights": grid(NX, NZ, H, cells - rock), **({"_about": ab} if ab else {})})
        if rock:
            add(f"{nm} rock", {"type": "terrain", "origin": [r4(x0), r4(z0)], "cell": c, "scale": .1, "base": base, "bottom": False, "walked": True,
                               "heights": grid(NX, NZ, H, rock), **({"_about": rab} if rab else {})})
    X0, Z0, X1, Z1 = box
    NX, NZ, H = make(X0, Z0, X1, Z1, cell)
    if fine:
        fi0, fj0 = int(round((fine[0] - X0) / cell)), int(round((fine[1] - Z0) / cell))
        fi1, fj1 = int(round((fine[2] - X0) / cell)), int(round((fine[3] - Z0) / cell))
        inside = lambda i, j: fi0 <= i < fi1 and fj0 <= j < fj1
    else:
        inside = None
    cells, rock = classify(NX, NZ, H, X0, Z0, cell, skip=inside)
    if fine and not coarse_rock: rock = set()
    ledges(NX, NZ, H, rock, False) if not fine else None
    if fine:
        # (ledges on the coarse sheet only where no point is shared with the fine one's rim)
        rim = lambda i, j: fi0 <= i <= fi1 and fj0 <= j <= fj1
        for j in range(NZ):
            for i in range(NX):
                if not rim(i, j) and all((i + a, j + b) in rock for a in (-1, 0) for b in (-1, 0)):
                    h = H[j][i]; t = round(h / ledge) * ledge; H[j][i] = .4 * h + .6 * t + R.uniform(-.35, .35) * ledge
    grids = []
    if fine:
        def edge(x, z):                             # (the coarse sheet's surface along its grid lines: straight between its points)
            fi, fj = (x - X0) / cell, (z - Z0) / cell
            i, j = min(int(fi), NX - 2), min(int(fj), NZ - 2); u, v = fi - i, fj - j
            if abs(v) < 1e-6 or abs(v - 1) < 1e-6:
                jj = j + round(v); return H[jj][i] + (H[jj][i + 1] - H[jj][i]) * u
            ii = i + round(u); return H[j][ii] + (H[j + 1][ii] - H[j][ii]) * v
        fx0, fz0 = X0 + fi0 * cell, Z0 + fj0 * cell
        fNX, fNZ, fH = make(fx0, fz0, X0 + fi1 * cell, Z0 + fj1 * cell, fine_cell, edge)
        fcells, frock = classify(fNX, fNZ, fH, fx0, fz0, fine_cell, ring=False)
        ledges(fNX, fNZ, fH, frock, True)
        emit(f"{name} near", fx0, fz0, fine_cell, fNX, fNZ, fH, fcells, frock, None, None)
        grids.append((fx0, fz0, fine_cell, fH, frock, (fx0, fz0, X0 + fi1 * cell, Z0 + fj1 * cell)))
    emit(name, X0, Z0, cell, NX, NZ, H, cells, rock, about, rock_about)
    grids.append((X0, Z0, cell, H, rock, None))
    return Crag(grids)


def terrain_y(H, x0, z0, cell, x, z):
    """the ground as the engine draws it (each cell split along its shorter diagonal), for things set on it"""
    NZ, NX = len(H), len(H[0])
    fi, fj = (x - x0) / cell, (z - z0) / cell
    i, j = max(0, min(NX - 2, int(fi))), max(0, min(NZ - 2, int(fj))); u, v = fi - i, fj - j
    h00, h10, h01, h11 = H[j][i], H[j][i + 1], H[j + 1][i], H[j + 1][i + 1]
    if abs(h00 - h11) <= abs(h10 - h01):
        return h00 + (h10 - h00) * u + (h11 - h10) * v if u >= v else h00 + (h11 - h01) * u + (h01 - h00) * v
    return h00 + (h10 - h00) * u + (h01 - h00) * v if u + v <= 1 else h11 + (h01 - h11) * (1 - u) + (h10 - h11) * (1 - v)


def spruces(add, name, pts, R=2.4, h=13.0, sides=6, about=None):
    """conifers at pts [(x, y, z, scale)]: a short trunk from under the ground and a dark cone on it, its skirt 1.2 m up
    (one can walk under the branches' edge; a cone down on the ground closes a patch of floor no one reaches); grouped
    by scale into parts '<name>' (the crowns) and '<name> trunks'"""
    groups = {}
    for x, y, z, s in pts:
        groups.setdefault(round(s, 1), []).append((x, y, z))
    names = []
    for k, (s, P) in enumerate(sorted(groups.items())):
        nm = name if k == 0 else f"{name} {k + 1}"
        yaw = lambda x, z: r4((x * 7.3 + z * 3.1) % 6.283)
        add(f"{nm} trunks", {"type": "column", "radius": r4(.28 * s), "height": 2.2, "sides": 3, "taper": .8, "at": [[r4(x), r4(y - .8), r4(z), 0] for x, y, z in P]})
        add(nm, {"type": "column", "radius": r4(R * s), "height": r4(h * s), "sides": sides, "taper": .04, "standsOn": [f"{nm} trunks"],
                 "at": [[r4(x), r4(y + 1.2), r4(z), yaw(x, z)] for x, y, z in P], **({"_about": about} if about and k == 0 else {})})
        names.append(nm)
    return names
