"""THE CURTAIN (2026-12-22): a fortification along ANY line -- a town wall, a castle's ring, a caponniere down a slope --
set out in the generator and written as the engine's own parts (sweeps, walls, enclosures, prisms, spiral stairs,
flights), so the walk is exact and the engine is not touched. `ward` (code/js/arch/castle.js) does the same for a CONVEX plan
inside the engine; this is the general case, and keeps ward's rules (docs/arch.md "The fortified ward"):

  THE WALL is swept along its line -- concave, closed or open, any length -- its section the body from the foundation
    (`sink` below the walk's ground) to the WALL WALK, a breastwork `breast` high on the outer edge, MERLONS on it every
    `step` (one instanced box part for every curtain that shares their size). The walk is `walked`. The line may be the
    wall's centre, its outer or its inner face (`ref`); its ground may be a number or a function of (x, z): the walk
    follows the ground, so a wall down a slope is a ramp along its head (a caponniere, a town wall over a hill).
  TOWERS stand on the line (`tower`): ROUND (a whole drum), D (a drum whose back is flat a wall's thickness inside the
    curtain), SQUARE, or OPEN (open-gorge: a half drum open to the ward, floored at the walk -- Carcassonne's outer
    towers). Each is set out in its own frame -- u along the line, v outward -- from its centre's offset `e` off the
    curtain's middle line, its radius R, its wall w. THE WALK RUNS THROUGH: the curtain ends inside the tower's wall
    (its middle on the wall's middle circle), a floor at the walk's height fills the room and a doorway at that height
    opens where the walk's middle line meets each face a curtain comes in by. Below the walk: storeys every `storeyH`
    (snapped to the stair's rise), above it the top storey to `over`; a NEWEL STAIR (`stair`) from the ground storey's
    door -- on the back face, to the ward -- through a well in every floor to the top one; loops on the field faces,
    staggered; roof `cone` (a witch's hat, slate), `low` (a shallow cone, tile), `pyramid` (square towers), `deck` (a
    walked deck behind a crenellated parapet) or None. A PLINTH (`low` up to the tower's floor) carries a tower whose
    ground storey stands higher than the ground outside (a town's tower over the lists).
  GATES: `gate` -- a passage through the curtain, a straight stretch of it as a `wall` with an arch, the walk going on
    over it; `gatehouse` -- a block between two towers already placed, the passage through its ground storey, a room at
    the walk's height entered from both towers, its own roof.
  STAIRS UP FROM THE WARD (`flight`): a straight flight against the curtain's inner face, its landing at the walk.
  HOARDINGS (`hoard`): a timber gallery on the outer face over the parapet, along a run, on its own roof (cantilevered)
    -- drawn as a SOLID timber box, not a walkable gallery.
  ON A SLOPE each run's walk follows the ground and ramps over its last metres (1:8) to the walk height of the tower or
    gate it ends in (set at its middle), so there is no step at a tower's door. A flight's foot stands on the ground
    where it lands; it is kept inside its run and laid on the chord of a curved face. Whatever the curtain drops or
    leaves out (a spike in the line, a run too short to build, a flight that does not fit) is reported on stderr.

    from curtain import Works, Curtain
    W = Works(D)                                   # the shared groups (merlons, roofs) and the build order
    C = Curtain(W, "inner", line, closed=True, ref="inner", T=3.0, H=8.0, ground=0.0)
    C.tower("Tour du Treseau", at=(x, z), R=6, kind="square", size=(14, 10), roof="pyramid", stair=True)
    C.gate("Porte d'Aude", at=(x, z), width=3.2)
    C.flight(at=(x, z), way=+1)
    C.build(); ...; W.flush()                      # the parts into D, in an order the build check accepts

Frame: x east, z south, y up (the engine's). Every part is named `<curtain> ...` or by the tower's own name; `W.roles`
lists them by finish (stone, slate, tile, timber, floor) for the generator's finish rules.
"""
import math
import sys
from kit import r4, stacked


def warn(msg):
    print("curtain: " + msg, file=sys.stderr)

TAU = 2 * math.pi


# ---------------------------------------------------------------------------------------------------- polylines
def area2(P):
    return sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))


def simplify(P, tol, closed=False):
    """Douglas-Peucker: the line with every point dropped that lies within `tol` of the line kept"""
    if len(P) < 3: return list(P)
    if closed:
        k = max(range(len(P)), key=lambda i: math.dist(P[0], P[i]))
        return simplify(P[:k + 1], tol)[:-1] + simplify(P[k:] + [P[0]], tol)[:-1]
    def dseg(p, a, b):
        dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1e-12
        t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / L2))
        return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz)
    keep = [0, len(P) - 1]; stack = [(0, len(P) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1: continue
        k = max(range(i + 1, j), key=lambda q: dseg(P[q], P[i], P[j]))
        if dseg(P[k], P[i], P[j]) > tol: keep.append(k); stack += [(i, k), (k, j)]
    return [P[i] for i in sorted(keep)]


def despike(P, closed, max_turn=155.0, who=None):
    """the line without its spikes: every point where it turns back on itself by more than `max_turn` degrees dropped
    (a survey's notch, a gate's jog), again until none is left -- only true REVERSALS by default (a right angle, an
    acute salient stay); every point dropped is reported"""
    P = list(P)
    while len(P) > 3:
        n = len(P); bad = None
        for i in (range(n) if closed else range(1, n - 1)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % n]
            u = (b[0] - a[0], b[1] - a[1]); v = (c[0] - b[0], c[1] - b[1]); lu, lv = math.hypot(*u), math.hypot(*v)
            if lu < 1e-6 or lv < 1e-6: bad = i; break
            cos = (u[0] * v[0] + u[1] * v[1]) / (lu * lv)
            if cos < math.cos(math.radians(max_turn)): bad = i; break
        if bad is None: break
        if who: warn(f"{who}: point ({P[bad][0]:.1f}, {P[bad][1]:.1f}) dropped (the line turns back on itself there)")
        P.pop(bad)
    return P


def offset_clean(P, d, closed, who=None):
    """the line offset by d, without the knots an offset ties where a short segment between two turns inverts (its
    offset runs against the line): the vertex of the sharper turn at such a segment dropped, again until none is
    left. A rectangle stays a rectangle"""
    P = list(P)
    while True:
        Q = offset(P, d, closed); n = len(P); bad = None
        for i in range(n if closed else n - 1):
            a, b = P[i], P[(i + 1) % n]; qa, qb = Q[i], Q[(i + 1) % n]
            if (b[0] - a[0]) * (qb[0] - qa[0]) + (b[1] - a[1]) * (qb[1] - qa[1]) <= 0: bad = i; break
        if bad is None or n <= (3 if closed else 2): return Q
        def turn(k):
            if not closed and (k == 0 or k == n - 1): return -1
            a, b, c = P[k - 1], P[k], P[(k + 1) % n]
            u = (b[0] - a[0], b[1] - a[1]); v = (c[0] - b[0], c[1] - b[1])
            return abs(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))
        k = max((bad, (bad + 1) % n), key=turn)
        if who: warn(f"{who}: point ({P[k][0]:.1f}, {P[k][1]:.1f}) dropped (its offset segment inverts)")
        P.pop(k)


def offset(P, d, closed):
    """the line moved d to its RIGHT (the sweep's +u: (-dz, dx) of the way it runs), corners mitred (capped)"""
    n = len(P); seg = []
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]; L = math.dist(a, b) or 1
        seg.append(((-(b[1] - a[1]) / L), (b[0] - a[0]) / L))
    out = []
    for i in range(n):
        s0 = seg[(i - 1) % n] if closed else seg[max(0, i - 1)]
        s1 = seg[i % len(seg)] if closed else seg[min(len(seg) - 1, i)]
        mx, mz = s0[0] + s1[0], s0[1] + s1[1]; ml = math.hypot(mx, mz) or 1
        ux, uz = mx / ml, mz / ml; c = max(.5, ux * s1[0] + uz * s1[1])
        out.append((P[i][0] + ux / c * d, P[i][1] + uz / c * d))
    return out


class Line:
    """a polyline with its length along it: s -> point, tangent; a point -> its s"""

    def __init__(self, P, closed):
        self.P = [tuple(p) for p in P]; self.closed = closed
        n = len(self.P); self.segs = list(range(n if closed else n - 1))
        self.S = [0.0]
        for i in self.segs: self.S.append(self.S[-1] + math.dist(self.P[i], self.P[(i + 1) % n]))
        self.L = self.S[-1]

    def _seg(self, s):
        if self.closed: s %= self.L
        s = max(0.0, min(self.L, s))
        lo, hi = 0, len(self.segs) - 1
        while lo < hi:
            m = (lo + hi + 1) // 2
            if self.S[m] <= s: lo = m
            else: hi = m - 1
        return lo, s

    def at(self, s):
        i, s = self._seg(s); n = len(self.P)
        a, b = self.P[i], self.P[(i + 1) % n]; L = self.S[i + 1] - self.S[i] or 1e-9; f = (s - self.S[i]) / L
        return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)

    def tangent(self, s, span=2.0):
        a, b = self.at(s - span), self.at(s + span)
        if not self.closed: a, b = self.at(max(0, s - span)), self.at(min(self.L, s + span))
        L = math.dist(a, b) or 1
        return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)

    def project(self, q):
        """(s, signed distance: + to the right) of the nearest point"""
        best = (1e18, 0.0, 0.0); n = len(self.P)
        for i in self.segs:
            a, b = self.P[i], self.P[(i + 1) % n]; dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1e-12
            t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / L2))
            px, pz = a[0] + t * dx, a[1] + t * dz; d = math.hypot(q[0] - px, q[1] - pz)
            if d < best[0]:
                side = 1 if (-dz) * (q[0] - px) + dx * (q[1] - pz) >= 0 else -1
                best = (d, self.S[i] + t * math.sqrt(L2), side * d)
        return best[1], best[2]

    def piece_s(self, s0, s1, step=3.0, extra=()):
        """[(s, point)] from s0 to s1 (s1 > s0; past L on a ring wraps): its corners, every `step` between, and `extra`"""
        k = max(1, int(math.ceil((s1 - s0) / step)))
        cuts = sorted(set([s0 + (s1 - s0) * j / k for j in range(1, k)] + [x for x in extra if s0 + .1 < x < s1 - .1] +
                          [self.S[i] + w * self.L for w in ((0, 1) if self.closed else (0,)) for i in range(len(self.S)) if s0 + .3 < self.S[i] + w * self.L < s1 - .3]))
        out = [(s, self.at(s)) for s in [s0] + cuts + [s1]]
        # (points closer than a decimetre merged -- the end kept)
        res = [out[0]]
        for q in out[1:-1]:
            if math.dist(q[1], res[-1][1]) > .1: res.append(q)
        if math.dist(out[-1][1], res[-1][1]) <= .1 and len(res) > 1: res.pop()
        res.append(out[-1])
        return res

    def piece(self, s0, s1, step=3.0):
        return [p for _, p in self.piece_s(s0, s1, step)]


# ---------------------------------------------------------------------------------------------------- the shared works
class Works:
    """what several curtains share: one merlon part per size, one roof part per cone, and the build order -- the ground
    and plinths, the walls, the towers, their floors, stairs, then what stands on them. `flush` has every curtain
    registered emit its parts (after all of them have planned: a curtain may end in another's tower and open a door in
    it), then adds them to the Doc phase by phase."""

    PHASES = ("ground", "plinth", "wall", "tower", "floor", "stair", "parapet", "roof")

    def __init__(self, D):
        self.D = D; self.ph = {p: [] for p in self.PHASES}; self.groups = {}; self.curtains = []
        self.roles = {"stone": [], "slate": [], "tile": [], "timber": [], "floor": []}

    def add(self, phase, name, d, role="stone", about=None):
        if about: d = {**d, "_about": about}
        self.ph[phase].append((name, d)); self.roles.setdefault(role, []).append(name)
        return name

    def group(self, phase, key, name, d, place, role="stone", about=None):
        """a part shared by every caller that asks with the same key: its placements gathered"""
        if key not in self.groups:
            self.groups[key] = dict(d, at=[]); self.add(phase, name, self.groups[key], role, about)
        self.groups[key]["at"].append([r4(v) for v in place])

    def flush(self):
        self.all_curtains = getattr(self, "all_curtains", []) + [c for c in self.curtains if c not in getattr(self, "all_curtains", [])]
        for c in self.curtains: c.plan()
        for c in self.curtains: c.emit()
        self.curtains = []
        for p in self.PHASES:
            for name, d in self.ph[p]:
                if "at" in d and not d["at"]: continue
                self.D.add(name, d)
        self.ph = {p: [] for p in self.PHASES}


def _ground(g):
    return g if callable(g) else (lambda x, z, _g=g: _g)


def inside_poly(q, P):
    c = False
    for i in range(len(P)):
        (x0, z0), (x1, z1) = P[i - 1], P[i]
        if (z0 > q[1]) != (z1 > q[1]) and q[0] < x0 + (x1 - x0) * (q[1] - z0) / (z1 - z0): c = not c
    return c


def inset_world(world, d):
    """a plan (planPoints' winding) moved in by d, corners mitred"""
    n = len(world); lines = []
    for i in range(n):
        (x0, z0), (x1, z1) = world[i], world[(i + 1) % n]
        L = math.hypot(x1 - x0, z1 - z0) or 1; ex, ez = (x1 - x0) / L, (z1 - z0) / L
        lines.append((x0 + ez * d, z0 - ex * d, ex, ez))
    out = []
    for i in range(n):
        xa, za, ea, fa = lines[i - 1]; xb, zb, eb, fb = lines[i]
        den = ea * fb - fa * eb
        if abs(den) < 1e-9: out.append((xb, zb)); continue
        u = ((xb - xa) * fb - (zb - za) * eb) / den
        out.append((xa + ea * u, za + fa * u))
    return out


SEMI = {"profile": "semicircular"}


def opening(w, sill, spr, head=SEMI, at=0.0):
    return {"at": r4(at), "width": r4(w), "sill": r4(sill), "springing": r4(spr), "head": head, "glass": False}


# ---------------------------------------------------------------------------------------------------- the curtain
class Curtain:
    def __init__(self, W, name, line, closed=True, ref="centre", inside="right", T=2.6, H=8.0, ground=0.0, sink=5.0,
                 breast=1.1, merlon=1.0, tp=.55, step=2.3, crenel=.8, walk=True, simplify_tol=.25, sweep_step=3.0,
                 storeyH=4.0, start=None, end=None, spike=155.0, about=None, batter=0.0, inner=None, treads=None,
                 merlon_slope=False, holes=None):
        # (RIDGE WALLS, 2026-12-22, the Great Wall -- all off by default: `batter` the OUTER face's lean, metres out a
        #  metre down (the inner face plumb: the flights up from the ward stand against it);
        #  `inner` (height, thickness): a low parapet on the inner edge too (the Ming yuqiang), open where a flight lands;
        #  `treads` {"grade": g, "rise": r}: where the walk climbs steeper than g, steps on it a rise r each, between the
        #  parapets (the walk under them a ramp); `merlon_slope`: on a slope each merlon's foot follows the breastwork down
        #  to its lower end, its top level (stepped battlements); `holes` (w, h): a shot hole in each merlon's outer face)
        # (`spike`: the turn past which a point is a spike -- one number, or (the line's, the offset line's) for a rough
        # survey whose short jogs are to go: the default keeps right angles and acute salients)
        sp0, sp1 = spike if isinstance(spike, (tuple, list)) else (spike, spike)
        P = despike(simplify([tuple(p) for p in line], simplify_tol, closed), closed, sp0, who=name)
        if closed and area2(P) < 0: P = P[::-1]                 # (the ward on the right of the way the line runs)
        if not closed and inside == "left": P = P[::-1]; start, end = end, start
        # the line given is the centre, the outer face or the inner face
        d = {"centre": 0, "outer": T / 2, "inner": -T / 2}[ref]
        self.W, self.name, self.closed, self.T, self.H = W, name, closed, T, H
        self.line = Line(despike(offset_clean(P, d, closed, who=name), closed, sp1, who=name) if d else P, closed)
        self.g = _ground(ground); self.sink = sink
        self.breast, self.merlon, self.tp, self.step, self.crenel = breast, merlon, tp, step, crenel
        self.walkable, self.sweep_step, self.storeyH, self.about = walk, sweep_step, storeyH, about
        self.stations = []; self.hoards = []; self.flights = []; self.towers = []
        self.start, self.end = start, end            # (an open line's ends in another curtain's towers)
        self.auto_flights = 0
        self.vw = -tp / 2                            # (the walk's middle line, from the curtain's middle: v outward)
        self.batter, self.inner, self.treads, self.merlon_slope, self.holes = batter, inner, treads, merlon_slope, holes
        self._landings = []
        W.curtains.append(self)

    # ---- where things are
    def frame(self, s):
        p = self.line.at(s); t = self.line.tangent(s); o = (t[1], -t[0])     # (outward: the left of the way it runs)
        return p, t, o

    def Y(self, p):
        """the walk's height over the point p of the line"""
        return self.g(p[0], p[1]) + self.H

    def s_of(self, at):
        return self.line.project(at)[0]

    def _exit(self, s, poly, way, lim=40.0):
        """from s (inside poly) along the line `way` to where the line leaves poly: the distance"""
        lo, hi = 0.0, lim
        if inside_poly(self.line.at(s + way * hi), poly): return hi
        for _ in range(40):
            m = (lo + hi) / 2
            if inside_poly(self.line.at(s + way * m), poly): lo = m
            else: hi = m
        return lo

    # ---- towers
    def tower(self, name, at, R=4.0, kind="D", e=None, w=None, sides=None, over=4.5, roof="cone", roof_h=None, stair=False,
              size=None, base=None, low=None, spur=0.0, storeyH=None, upper=0, loops=True, about=None, back=None, build=None, newel=None, way=None):
        """a tower on the line at `at` (its centre; `e` its offset outward from the curtain's middle line -- read from
        `at` unless given), radius R (a square tower: `size` (along the line, how far it stands out past the outer face)). `back`: how far a square tower stands out past
        the inner face (default its wall's thickness); `build`: a function (curtain, tower) that draws the tower instead of
        the curtain's own -- the runs, their ends and the walk's doorways (`_doors`) are still the curtain's);
        `newel`: its stair's radius, where the rule's (.42 of the room's half-width) is too narrow to walk;
        `way` (width, its arch's springing): a gate's passage through a square tower's ground storey"""
        s, dist = self.line.project(at)
        T = self.T
        w = w if w is not None else max(1.0, min(2.0, R * .27))
        tw = dict(name=name, s=s, R=R, kind=kind, w=w, sides=sides or (16 if R >= 4.2 else 12), over=over, roof=roof,
                  roof_h=roof_h, stair=stair, size=size, base=base, low=low, spur=spur, storeyH=storeyH or self.storeyH,
                  upper=upper, loops=loops, about=about, doors=[], cur=self, build=build, newel=newel, way=way)
        if kind == "square":
            a, b = size; tw["vb"], tw["vf"] = -T / 2 - (w if back is None else back), T / 2 + b; tw["e"] = (tw["vb"] + tw["vf"]) / 2
        else:
            ee = -dist if e is None else e                                    # (right is inward)
            # (a drum straddles the curtain: the walk's line must cross its room -- an open one's arc reach the inner face)
            hi = min(R * .6, R - w / 2 - (T / 2 + .3 if kind == "open" else .5))
            tw["e"] = max(-R * .5, min(hi, ee))
            # (a drum's sides and their phase chosen so the walk's line comes in through the MIDDLE of a face on both
            #  sides -- not at a corner, where the doorways either side of it leave a pier in the walk's way)
            tw["phase"] = 0.0
            rm, dv = R - w / 2, self.vw - tw["e"]
            if kind in ("D", "round") and abs(dv) < rm:
                th = math.atan2(math.sqrt(rm * rm - dv * dv), dv); n0 = tw["sides"]
                # (`sides` given: kept, only the phase chosen -- of the phases that keep the drum symmetric about the
                #  walk's crossing, the better one; else the count too, within 3 of the default)
                cand = [n0] if sides is not None else range(max(8, n0 - 3), n0 + 4)
                # (the best-aligned count, but first among those whose faces are 2 m or more -- a shorter face leaves
                #  the walk's doorway narrower than the walk -- when one of them puts the walk within .2 of a face's middle)
                offn = lambda n: abs(th * n / math.pi - round(th * n / math.pi))
                short = lambda n: 2 * R * math.sin(math.pi / n) < 2.0
                good = [n for n in cand if offn(n) <= .2]
                n_ = min(good or cand, key=lambda n: (short(n), offn(n), abs(n - n0)))
                tw["sides"] = n_; tw["phase"] = 0.0 if round(th * n_ / math.pi) % 2 == 0 else math.pi / n_
                off_ = offn(n_)
                if 2 * R * math.sin(math.pi / n_) < 1.6: warn(f"{name}: its faces are {2 * R * math.sin(math.pi / n_):.2f} m -- the walk's doorways narrower than the walk")
                if off_ > .3: warn(f"{name}: with {n_} sides the walk meets the drum {off_:.2f} of a face from a face's middle -- near a corner; leave `sides` to the curtain")
        p, t, o = self.frame(s)
        tw["c"] = c = (p[0] + o[0] * tw["e"], p[1] + o[1] * tw["e"])
        tw["to_w"] = lambda u, v, c=c, t=t, o=o, e=tw["e"]: (c[0] + t[0] * u + o[0] * (v - e), c[1] + t[1] * u + o[1] * (v - e))
        tw["frame"] = (p, t, o); tw["Yw"] = self.Y(p)
        U = self._outline(tw)
        world = [tw["to_w"](u, v) for u, v in U]
        if area2(world) > 0: world = world[::-1]; U = U[::-1]
        tw["U"], tw["world"] = U, world
        if kind == "open":
            rm = R - w / 2; a0 = math.asin(max(-1, min(1, (-T / 2 - tw["e"]) / rm)))
            tw["arc"] = (rm, a0)
            mid = [tw["to_w"](rm * math.cos(math.pi - a), tw["e"] + rm * math.sin(math.pi - a)) for a in [a0 + (math.pi - 2 * a0) * j / 16 for j in range(17)]]
            if area2(mid) > 0: mid = mid[::-1]
        else:
            mid = inset_world(world, w / 2)
        tw["mid"] = mid
        tw["half"] = (self._exit(s, mid, -1), self._exit(s, mid, +1))
        self.stations.append(dict(kind="tower", s=s, ends=tw["half"], tw=tw))
        self.towers.append(tw)
        return tw

    def gate(self, name, at, width=3.4, height=4.6, length=None, about=None, openings=None):
        """a passage through the curtain: a straight stretch `length` long, the walk going on over it -- or, given `openings`
        (kit.op, `at` from its middle to the right seen from the field, heights over its ground), the windows of the rooms behind (bodiam)"""
        s = self.s_of(at); L = length or width + 3.0
        self.stations.append(dict(kind="gate", s=s, ends=(L / 2, L / 2), name=name, width=width, height=height, about=about, openings=openings, Yw=self.Y(self.line.at(s))))

    def gatehouse(self, name, ta, tb, back=8.0, front=None, top=None, roof_pitch=45, width=3.6, height=5.0, about=None):
        """a gatehouse between the towers `ta` and `tb` (placed already, neighbours on the line): the curtain between
        them is the block, `back` deep behind the line's middle and `front` before it"""
        self.stations.append(dict(kind="gatehouse", s=None, ta=ta, tb=tb, name=name, back=back, front=front, top=top,
                                  roof_pitch=roof_pitch, width=width, height=height, about=about))

    def flight(self, at, way=1, width=1.4, name=None, railing=True):
        """a straight flight against the inner face, rising `way` (+1 the way the line runs, -1 against it), its landing
        beside the point `at` of the line"""
        self.flights.append(dict(s=self.s_of(at), way=way, width=width, name=name, railing=railing))

    def flights_auto(self, n, width=1.4):
        """n flights against the inner face, in the longest runs, spread round the curtain (set out when it plans)"""
        self.auto_flights = n; self.auto_width = width

    def hoard(self, at0, at1, depth=1.5, h=2.4):
        self.hoards.append((self.s_of(at0), self.s_of(at1), depth, h))

    # ---- planning: the runs between the stations, and the doors they need
    def plan(self):
        nm, L = self.name, self.line.L
        st = sorted([x for x in self.stations if x["s"] is not None], key=lambda x: x["s"])
        gh = {}
        for g in [x for x in self.stations if x["kind"] == "gatehouse"]:
            a, b = g["ta"], g["tb"]; gh[(id(a), id(b))] = g; gh[(id(b), id(a))] = g
        s_a = self._exit(0.0, self.start["mid"], +1) if self.start else 0.0
        s_b = L - self._exit(L, self.end["mid"], -1) if self.end else L
        self.runs = []; self.gh_list = []
        yw = lambda x: None if x is None else (x["Yw"] if "Yw" in x else x.get("tw", {}).get("Yw"))
        if not st:
            self.runs.append((s_a, s_b, self.start, self.end, (yw(self.start), yw(self.end))))
        else:
            for i, a in enumerate(st):
                if i == 0 and not self.closed: self.runs.append((s_a, a["s"] - a["ends"][0], self.start, a.get("tw"), (yw(self.start), yw(a))))
                if i + 1 < len(st): b = st[i + 1]; sb = b["s"]
                elif self.closed: b = st[0]; sb = b["s"] + L
                else: b = None; sb = s_b
                bt = b.get("tw") if b else self.end
                at_ = a.get("tw")
                if at_ is not None and bt is not None and (id(at_), id(bt)) in gh:
                    self.gh_list.append((gh[(id(at_), id(bt))], at_, bt)); continue
                self.runs.append((a["s"] + a["ends"][1], (sb - b["ends"][0]) if b else sb, at_, bt, (yw(a), yw(b) if b else yw(self.end))))
        for s0, s1, ta, tb, _ in self.runs:
            if s1 - s0 < .3:
                warn(f"{nm}: the run from s {s0:.1f} to {s1:.1f} is too short and left out -- " +
                     ("the walk goes straight from tower to tower" if ta and tb else "the walk ends there"))
        # the flights asked for by number: in runs long enough, spread round
        if self.auto_flights:
            need = self.H / .185 * .3 + 8.0
            long_ = [r for r in self.runs if r[1] - r[0] > need]
            k_ = min(self.auto_flights, len(long_))
            if self.auto_flights > len(long_): warn(f"{nm}: {self.auto_flights} flights asked, only {len(long_)} runs long enough -- {k_} placed")
            pick = [long_[int(j * len(long_) / k_)] for j in range(k_)]
            for s0, s1, *_ in pick:
                Lf = self.H / .185 * .3 + 1.4
                self.flights.append(dict(s=(s0 + s1) / 2 + Lf / 2, way=1, width=self.auto_width, name=None))
        # the doors where a run's walk goes into a tower
        for s0, s1, ta, tb, _ in self.runs:
            if s1 - s0 < .3: continue
            for tw, s, way in ((ta, s0, -1), (tb, s1, +1)):
                if tw is None: continue
                p, t, o = self.frame(s)
                tw["doors"].append(dict(p=(p[0] + o[0] * self.vw, p[1] + o[1] * self.vw), d=(t[0] * way, t[1] * way), mode="near"))
        self.run_y = [(s0, s1, self._ramp(s0, s1, ye)) for s0, s1, _, _, ye in self.runs if s1 - s0 >= .3]
        for g, a, b in self.gh_list: self._gatehouse_plan(g, a, b)

    def emit(self):
        if self.inner:                       # (the flights first: the inner parapet is left open where they land)
            for f in self.flights: self._flight(f)
        k = 0
        for s0, s1, yf in self.run_y:
            k += 1
            self._run(f"{self.name} curtain {k}", s0, s1, yf, about=self.about if k == 1 else None)
        for g in self.gh_list: self._gatehouse(*g)
        for x in self.stations:
            if x["kind"] == "tower": (x["tw"]["build"] or Curtain._tower)(self, x["tw"])
            elif x["kind"] == "gate": self._gate(x)
        if not self.inner:
            for f in self.flights: self._flight(f)
        for h in self.hoards: self._hoard(*h)

    # ---- the walk's height along a run: the ground's, ramped at each end to the tower's (or gate's) walk -- on a slope
    # the run would end a step above or below the tower's floor, set at the tower's own middle
    def _ramp(self, s0, s1, ye):
        ya, yb = ye
        Y = lambda s: self.Y(self.line.at(s))
        da = 0.0 if ya is None else ya - Y(s0); db = 0.0 if yb is None else yb - Y(s1)
        span = s1 - s0
        # (each ramp long enough that with the ground's own fall under it the walk climbs no more than 1:5 -- the reach
        # check would walk steeper (it takes any face within ~69 degrees of level, a step of .5 m a cell) but a wall walk
        # does not; past that a warning: a flight of treads is the truer answer there)
        def ramp_len(dy, sA, sB):
            gs = abs(Y(sB) - Y(sA)) / max(.1, abs(sB - sA))
            return min(span * .5, max(2.0, abs(dy) * 8, abs(dy) / max(.04, .2 - gs) if abs(dy) > .05 else 0)), gs
        (La, ga), (Lb, gb) = ramp_len(da, s0, min(s1, s0 + 4)), ramp_len(db, max(s0, s1 - 4), s1)
        for dy, Ln, gs, at_ in ((da, La, ga, s0), (db, Lb, gb, s1)):
            if abs(dy) > .05 and abs(dy) / Ln + gs > .2 + 1e-3 and not self.treads:
                warn(f"{self.name}: the walk ramps {100 * (abs(dy) / Ln + gs):.0f}% at s {at_:.1f} (ground {100 * gs:.0f}%, {dy:+.2f} m to the tower in {Ln:.1f} m) -- steep: treads would be truer")
        def f(s):
            if s < s0 - 1: s += self.line.L
            return Y(s) + da * max(0.0, 1 - (s - s0) / La) + db * max(0.0, 1 - (s1 - s) / Lb)
        f.cuts = [s0 + La * j / 4 for j in range(1, 5)] + [s1 - Lb * j / 4 for j in range(1, 5)] if (abs(da) > .05 or abs(db) > .05) else []
        return f

    def ys(self, s):
        """the walk's height at s of the line (ramped at the run's ends)"""
        for s0, s1, f in getattr(self, "run_y", []):
            for w in ((0, self.line.L) if self.closed else (0,)):
                if s0 - .01 <= s + w <= s1 + .01: return f(s + w)
        return self.Y(self.line.at(s))

    # ---- the curtain's own parts
    def _path(self, s0, s1, y_off=0.0, yf=None):
        yf = yf or self.ys
        return [[r4(p[0]), r4(yf(s) + y_off), r4(p[1])] for s, p in self.line.piece_s(s0, s1, self.sweep_step, getattr(yf, "cuts", ()))]

    def _run(self, name, s0, s1, yf=None, about=None):
        """a stretch of curtain: its section swept from s0 to s1, its merlons"""
        T, tp, br = self.T, self.tp, self.breast
        D = self.H + self.sink
        # (u: right = inward; the parapet on the left, outer, edge; v from the walk)
        b = self.batter * D
        prof = [[-T / 2 - b, -D], [T / 2, -D], [T / 2, 0], [-T / 2 + tp, 0], [-T / 2 + tp, br], [-T / 2, br]]
        self.W.add("wall", name, {"type": "sweep", "path": self._path(s0, s1, 0.0, yf), "step": self.sweep_step,
                                  "profile": [[r4(u), r4(v)] for u, v in prof], **({"walked": True} if self.walkable else {})}, about=about)
        self._merlons(s0, s1, yf)
        if self.inner: self._inner(name, s0, s1, yf)
        if self.treads: self._treads(s0, s1, yf or self.ys)

    def _inner(self, name, s0, s1, yf):
        """the low inner parapet along the run, in pieces between the landings of the flights up from the ward"""
        hi, ti = self.inner; T = self.T
        cuts = sorted((max(s0, a - .3), min(s1, b + .3)) for a, b in self._landings if a < s1 and b > s0)
        pieces, a = [], s0
        for c0, c1 in cuts:
            if c0 - a > .5: pieces.append((a, c0))
            a = max(a, c1)
        if s1 - a > .5: pieces.append((a, s1))
        prof = [[r4(T / 2 - ti), -.2], [r4(T / 2), -.2], [r4(T / 2), r4(hi)], [r4(T / 2 - ti), r4(hi)]]
        for k, (a, b) in enumerate(pieces):
            self.W.add("parapet", f"{name} inner parapet" + (f" {k + 1}" if len(pieces) > 1 else ""),
                       {"type": "sweep", "path": self._path(a, b, 0.0, yf), "step": self.sweep_step, "profile": prof})

    def _treads(self, s0, s1, yf):
        """steps on the walk where it climbs steeper than treads["grade"]: each from where the walk is to where it has
        risen (or fallen) a rise further, its top level at the higher end, set on the ramp; between the parapets"""
        g_, rise = self.treads["grade"], self.treads["rise"]
        T, tp = self.T, self.tp; ui = T / 2 - (self.inner[1] if self.inner else 0)
        wd = ui - (-T / 2 + tp) - .02; um = (ui + (-T / 2 + tp)) / 2
        s = s0 + 1.5                         # (not in a tower's doorway: the walk ramps through its last metres)
        while s < s1 - 1.5:
            y0 = yf(s)
            if abs(yf(min(s1, s + 1.0)) - y0) <= g_:
                s += .25; continue
            t = s
            while t < s1 - 1.5 and abs(yf(t) - y0) < rise: t += .05
            if abs(yf(t) - y0) < rise * .5: break
            ln = round(t - s + .02, 1); h = round(abs(yf(t) - y0) + .08, 2)
            m = (s + t) / 2; p, tt, o = self.frame(m)
            q = (p[0] - o[0] * um, p[1] - o[1] * um)
            first = not any(isinstance(k, tuple) and k[0] == "tread" for k in self.W.groups)
            self.W.group("floor", ("tread", r4(wd), ln, h), f"treads {r4(wd)} {ln} {h}",
                         {"type": "box", "width": r4(wd), "length": ln, "height": h},
                         [q[0], min(y0, yf(t)) - .08, q[1], math.atan2(tt[0], tt[1])], role="treads",
                         about="the steps on the walk where it climbs steeply" if first else None)
            s = t

    def _merlons(self, s0, s1, y_of=None):
        ml = self.step - self.crenel
        n = int((s1 - s0 - .4) // self.step)
        if n < 1: return
        first = s0 + (s1 - s0 - (n - 1) * self.step) / 2
        for j in range(n):
            s = first + j * self.step; p, t, o = self.frame(s); t0, t1 = self.frame(s - ml)[1], self.frame(s + ml)[1]
            if t0[0] * t1[0] + t0[1] * t1[1] < .8: continue     # (on a sharp corner a merlon would stand beside the parapet)
            q = (p[0] + o[0] * (self.T / 2 - self.tp / 2), p[1] + o[1] * (self.T / 2 - self.tp / 2))
            yo = y_of or self.ys
            y = yo(s) + self.breast
            if self.merlon_slope:
                drop = round(max(0.0, yo(s) - min(yo(s - ml / 2), yo(s + ml / 2))) + .02, 1)
                self.W.group("parapet", ("merlon", self.tp, ml, self.merlon, drop), f"merlons {r4(self.tp)}" + (f" +{drop}" if drop else ""),
                             {"type": "box", "width": r4(self.tp), "length": r4(ml), "height": r4(self.merlon + drop)},
                             [q[0], y - drop, q[1], math.atan2(t[0], t[1])], about="the merlons along the parapets, crenels between; on a slope stepped, each one's top level and its foot down to the breastwork")
            else:
                self.W.group("parapet", ("merlon", self.tp, ml, self.merlon), f"merlons {r4(self.tp)}",
                             {"type": "box", "width": r4(self.tp), "length": r4(ml), "height": self.merlon},
                             [q[0], y, q[1], math.atan2(t[0], t[1])], about="the merlons along the parapets, crenels between")
            if self.holes:
                hw_, hh_ = self.holes; hq = (p[0] + o[0] * (self.T / 2 + .005), p[1] + o[1] * (self.T / 2 + .005))
                self.W.group("roof", ("hole", hw_, hh_), "shot holes", {"type": "box", "width": .03, "length": hw_, "height": hh_},
                             [hq[0], y + (self.merlon - hh_) / 2, hq[1], math.atan2(t[0], t[1])], role="holes",
                             about="the shot hole through each merlon")

    def _clear_way(self, name, pts):
        """warn when a gate's passage or the ground a few metres before and behind it lies inside a tower or its plinth"""
        for c in self.W.all_curtains:
            for tw in c.towers:
                hit = [q for q in pts if inside_poly(q, tw["world"])]
                if hit: warn(f"{name}: its way through is blocked -- {len(hit)} of its points ({hit[0][0]:.1f}, {hit[0][1]:.1f}) inside {tw['name']}")

    def _gate(self, g):
        T, s = self.T, g["s"]; L = g["ends"][0] * 2
        a, b = self.line.at(s - L / 2), self.line.at(s + L / 2)
        p, t, o = self.frame(s)
        if g["openings"] is None: self._clear_way(g["name"], [(p[0] + o[0] * k, p[1] + o[1] * k) for k in (-T / 2 - 4, -T / 2 - 2, 0, T / 2 + 2, T / 2 + 4)])
        Yg = g["Yw"]; base = min(Yg - self.H, self.g(a[0], a[1]), self.g(b[0], b[1])) - self.sink; gy = self.g(p[0], p[1])
        # (a wall's front face is its line, its back runs -z: placed on the outer face, its yaw from the inward normal)
        mx, mz = (a[0] + b[0]) / 2 + o[0] * T / 2, (a[1] + b[1]) / 2 + o[1] * T / 2
        yaw = math.atan2(o[0], o[1])
        L = math.dist(a, b); W_ = g["width"]
        self.W.add("wall", g["name"], {"type": "wall", "width": r4(L), "height": r4(Yg - base), "thickness": T, "glass": False, "walked": True,
                                       **({"openings": [opening(W_, gy - base, gy - base + g["height"] - W_ / 2, at=L / 2)]} if g["openings"] is None else {"tiers": stacked(g["openings"], gy - base)}),
                                       "at": [[r4(mx), r4(base), r4(mz), r4(yaw)]]}, about=g["about"])
        tp, br = self.tp, self.breast
        path = [[r4(a[0]), r4(Yg), r4(a[1])], [r4(b[0]), r4(Yg), r4(b[1])]]
        self.W.add("wall", g["name"] + " parapet", {"type": "sweep", "path": path, "step": 50,
                   "profile": [[r4(-T / 2), 0], [r4(-T / 2 + tp), 0], [r4(-T / 2 + tp), br], [r4(-T / 2), br]]})
        self._merlons(s - L / 2, s + L / 2, y_of=lambda q: Yg)     # (level over the gate: the runs either side ramp to it)

    def _flight(self, f):
        """a straight flight up the inner face: its landing beside the walk at s, its foot on the ground where it lands
        (the steps counted from there), kept inside its run (never across a tower or a gate) and laid on the chord of a
        curved face, set off it where the face bows into it"""
        T, way, wd = self.T, f["way"], f["width"]
        nm = f["name"] or f"{self.name} stair {getattr(self, '_nfl', 0) + 1}"
        run, landing = .3, max(1.4, wd)
        s_land = f["s"]
        # (the run it stands in: the nearest; the flight slid along to lie inside it)
        best = None
        for s0, s1, yf in self.run_y:
            for w in ((0, self.line.L, -self.line.L) if self.closed else (0,)):
                x = s_land + w; dd = 0 if s0 <= x <= s1 else min(abs(x - s0), abs(x - s1))
                if best is None or dd < best[0]: best = (dd, x, s0, s1, yf)
        if best is None: warn(f"{nm}: no run to stand in -- left out"); return
        _, s_land, s0, s1, yf = best
        face = lambda s: (lambda p, t, o: (p[0] - o[0] * T / 2, p[1] - o[1] * T / 2))(*self.frame(s))
        n = max(1, round(self.H / .185))
        for turn in range(12):     # (on a slope its foot's height moves with its length: after four turns only longer, its treads the deeper)
            Lf = n * run + landing
            lo, hi = (s0 + Lf, s1) if way > 0 else (s0, s1 - Lf)      # (s_land is the landing's far end)
            if lo > hi: warn(f"{nm}: its run is {s1 - s0:.1f} m, the flight needs {Lf:.1f} -- left out"); return
            want = max(lo, min(hi, s_land + way * landing / 2))
            # (on a run with a corner the flight slides along it to where the face is straightest -- nearest the place
            # asked for among those that bow under .3 m)
            def bow(st):
                sf = st - way * Lf; a_, b_ = face(sf), face(st); dd = (b_[0] - a_[0], b_[1] - a_[1]); ll = math.hypot(*dd) or 1
                return max(abs(((face(sf + (st - sf) * j / 10)[0] - a_[0]) * dd[1] - (face(sf + (st - sf) * j / 10)[1] - a_[1]) * dd[0]) / ll) for j in range(1, 10))
            cands = [want] + [x for k in range(1, int(hi - lo) + 2) for x in (want - k, want + k) if lo <= x <= hi]
            ok = [x for x in cands if bow(x) < .3]
            s_top = ok[0] if ok else min(cands, key=bow)
            s_land = s_top - way * landing / 2; s_foot = s_top - way * Lf
            A, B = face(s_foot), face(s_top)
            Yt = yf(s_land); gf = self.g(A[0], A[1])
            n2 = max(1, round((Yt - gf) / .185))
            if n2 == n or turn > 3 and n2 < n: n = n2; break
            n = n2
        d = (B[0] - A[0], B[1] - A[1]); dl = math.hypot(*d) or 1; d = (d[0] / dl, d[1] / dl)
        p, t, o = self.frame(s_land); inn = (-o[0], -o[1])
        nI = (-d[1], d[0]) if (-d[1]) * inn[0] + d[0] * inn[1] > 0 else (d[1], -d[0])      # (into the ward, off the chord)
        # (where the face bows into the flight: its deepest point past the chord, the flight set off by that)
        sh = 0.0
        for j in range(1, 12):
            q = face(s_foot + (s_top - s_foot) * j / 12)
            sh = max(sh, (q[0] - A[0]) * nI[0] + (q[1] - A[1]) * nI[1])
        if sh > .6: warn(f"{nm}: the face bows {sh:.2f} m into the flight -- set off it (the landing that far from the walk)")
        A = (A[0] + nI[0] * sh, A[1] + nI[1] * sh)
        # (a flight's width runs to its LEFT from the placement: placed on the face, or a width in from it)
        left = (d[1], -d[0])
        pl = A if left[0] * nI[0] + left[1] * nI[1] > 0 else (A[0] + nI[0] * wd, A[1] + nI[1] * wd)
        yaw = math.atan2(-d[1], d[0])
        self._nfl = getattr(self, "_nfl", 0) + 1
        span_ = (min(s_foot, s_top), max(s_foot, s_top)); self._fl_spans = getattr(self, "_fl_spans", [])
        for other, sp in self._fl_spans:
            if span_[0] < sp[1] and sp[0] < span_[1]:
                warn(f"{nm}: it overlaps {other} along the face (s {max(span_[0], sp[0]):.1f} to {min(span_[1], sp[1]):.1f}) -- move one")
        self._fl_spans.append((nm, span_))
        self._landings.append((min(s_top, s_top - way * landing), max(s_top, s_top - way * landing)))
        # (the flight's run laid out as long as the chord: its treads stretched or shrunk a little to fit)
        run = (dl - landing) / n
        self.W.add("stair", nm, {"type": "flight", "use": "stair", "steps": n, "run": r4(run), "top": r4(Yt - gf),
                   "width": wd, "landing": r4(landing), "at": [[r4(pl[0]), r4(gf), r4(pl[1]), r4(yaw)]], **({} if f.get("railing", True) else {"railing": False})},
                   about="a flight up from the ward to the wall walk, against the curtain's inner face" if self._nfl == 1 else None)

    def _hoard(self, s0, s1, depth, h):
        """a hoarding as a SOLID box of timber along the run (not a walkable gallery: no floor, no way in)"""
        T = self.T
        self._nho = getattr(self, "_nho", 0) + 1; name = f"{self.name} hoarding {self._nho}"
        prof = [[r4(-T / 2 - depth), 0], [r4(-T / 2 + .1), 0], [r4(-T / 2 + .1), r4(h)], [r4(-T / 2 - depth), r4(h)]]
        self.W.add("roof", name, {"type": "sweep", "path": self._path(s0, s1, self.breast), "step": self.sweep_step, "profile": prof, "cantilever": r4(depth + .2)},
                   role="timber", about="a HOARDING: the timber gallery over the parapet, its floor slotted to drop stones on the foot of the wall" if self._nho == 1 else None)
        rp = [[r4(-T / 2 - depth - .35), r4(h)], [r4(-T / 2 + .6), r4(h + 1.3)], [r4(-T / 2 + .6), r4(h + 1.45)], [r4(-T / 2 - depth - .35), r4(h + .15)]]
        self.W.add("roof", name + " roof", {"type": "sweep", "path": self._path(s0, s1, self.breast), "step": self.sweep_step, "profile": rp, "cantilever": r4(depth + .6)}, role="slate")

    # ---- a tower
    def _outline(self, tw):
        """the tower's plan in its frame (u along, v outward from the curtain's middle line)"""
        T, e, w, kind, R = self.T, tw["e"], tw["w"], tw["kind"], tw["R"]
        if kind == "square":
            a = tw["size"][0]; vb, vf = tw["vb"], tw["vf"]
            P = [(-a / 2, vb), (a / 2, vb), (a / 2, vf), (-a / 2, vf)]
            if tw["spur"]: P.append((0, vf + tw["spur"]))
        else:
            n = tw["sides"]; vb = None if kind == "round" else (-T / 2 - w if kind == "D" else -T / 2)
            ph = tw.get("phase", 0.0)
            P = [(R * math.sin(TAU * (j + .5) / n + ph), e + R * math.cos(TAU * (j + .5) / n + ph)) for j in range(n)]
            if tw["spur"]:     # (a prow toward the field: the points round the outward axis replaced by one)
                P = [q for q in P if not (q[1] - e > R * math.cos(math.radians(40)))] + [(0, e + R + tw["spur"])]
            if vb is not None and e - R < vb:
                cu = 0; P.sort(key=lambda q: math.atan2(q[1] - e, q[0]))
                Q = []
                for j in range(len(P)):
                    a, b = P[j - 1], P[j]
                    if (a[1] >= vb) != (b[1] >= vb):
                        f = (vb - a[1]) / (b[1] - a[1]); Q.append((a[0] + (b[0] - a[0]) * f, vb))
                    if b[1] >= vb: Q.append(b)
                P = Q
        cu = sum(q[0] for q in P) / len(P); cv = sum(q[1] for q in P) / len(P)
        P.sort(key=lambda q: math.atan2(q[1] - cv, q[0] - cu))
        return P

    def _faces(self, tw):
        U = tw["U"]; n = len(U); cu = sum(q[0] for q in U) / n; cv = sum(q[1] for q in U) / n; F = []
        for i in range(n):
            a, b = U[i], U[(i + 1) % n]; L = math.dist(a, b); m_ = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            nx, nv = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
            if nx * (m_[0] - cu) + nv * (m_[1] - cv) < 0: nx, nv = -nx, -nv
            F.append(dict(a=a, b=b, L=L, m=m_, n=(nx, nv), e=((b[0] - a[0]) / L, (b[1] - a[1]) / L)))
        return F

    def _newel_place(self, tw):
        """the newel's radius and how far out its outer edge may reach (v, the curtain's frame): against the field wall"""
        w, R, e = tw["w"], tw["R"], tw["e"]
        inR = min(tw["size"][0] / 2 - w, (tw["vf"] - tw["vb"]) / 2 - w) if tw["kind"] == "square" else R - w
        sr = tw["newel"] or min(1.3, inR * .42)
        return sr, (tw["vf"] if tw["kind"] == "square" else e + R) - w - .15

    def _doors(self, tw, F):
        """{face: (along, width)}: the doorways at the walk's height where a run or a gatehouse comes in"""
        p0, t, o = tw["frame"]; c, e = tw["c"], tw["e"]
        loc = lambda q: ((q[0] - c[0]) * t[0] + (q[1] - c[1]) * t[1], (q[0] - c[0]) * o[0] + (q[1] - c[1]) * o[1] + e)
        out = {}
        for dr in tw["doors"]:
            P = loc(dr["p"]); Dv = (dr["d"][0] * t[0] + dr["d"][1] * t[1], dr["d"][0] * o[0] + dr["d"][1] * o[1])
            best = None
            for i, f in enumerate(F):
                (u0, v0), (u1, v1) = f["a"], f["b"]
                # (P + lam D) = a + mu (b - a)
                den = Dv[0] * (v1 - v0) - Dv[1] * (u1 - u0)
                if abs(den) < 1e-9: continue
                lam = ((u0 - P[0]) * (v1 - v0) - (v0 - P[1]) * (u1 - u0)) / den
                mu = ((u0 - P[0]) * Dv[1] - (v0 - P[1]) * Dv[0]) / den
                if not (-.02 <= mu <= 1.02): continue
                key = abs(lam) if dr["mode"] == "near" else (lam if lam > 0 else 1e9)
                if best is None or key < best[0]: best = (key, i, (P[0] + lam * Dv[0], P[1] + lam * Dv[1]))
            if not best: continue
            # THE WALK'S BAND through the wall: every face the strip 1.4 m wide along the walk's line crosses near where it
            # meets the wall opened where the strip crosses it -- a drum's faces are short, and a walk meeting one aslant
            # crossed a corner: one face's door left it a clear way of 0.4 m. Each opening is widened by the wall's
            # half-thickness times the slant (cut square through its face, the clear way kept), several faces opened
            # where the strip spans a corner (a thin pier left at the corner), openings from two doors on one face merged
            dl = math.hypot(*Dv) or 1; Dn = (Dv[0] / dl, Dv[1] / dl); N = (-Dn[1], Dn[0]); hw = .7
            lam0 = (best[2][0] - P[0]) * Dn[0] + (best[2][1] - P[1]) * Dn[1]; reach = tw["w"] / 2 + 1.4
            for i, f in enumerate(F):
                (u0, v0), (u1, v1) = f["a"], f["b"]
                na = (u0 - P[0]) * N[0] + (v0 - P[1]) * N[1]; nb = (u1 - P[0]) * N[0] + (v1 - P[1]) * N[1]
                if abs(nb - na) < 1e-9:
                    if abs(na) > hw: continue
                    t0, t1 = 0.0, 1.0
                else:
                    ta, tb = (-hw - na) / (nb - na), (hw - na) / (nb - na)
                    t0, t1 = max(0.0, min(ta, tb)), min(1.0, max(ta, tb))
                    if t1 <= t0: continue
                tm = (t0 + t1) / 2; X = (u0 + (u1 - u0) * tm, v0 + (v1 - v0) * tm)
                if abs((X[0] - P[0]) * Dn[0] + (X[1] - P[1]) * Dn[1] - lam0) > reach: continue
                cs = abs(f["n"][0] * Dn[0] + f["n"][1] * Dn[1]); tn = math.sqrt(max(0.0, 1 - cs * cs)) / max(cs, .3)
                grow = (tw["w"] / 2 * tn + .1) / f["L"]
                t0, t1 = max(0.0, t0 - grow), min(1.0, t1 + grow)
                # (a long face -- a square tower's side -- opened wider round the walk's middle: up to 2.2 m, a metre of
                #  wall left either side)
                want = min(2.2, f["L"] - 1.0) / f["L"]
                if t1 - t0 < want:
                    cm = (t0 + t1) / 2; t0, t1 = max(.5 / f["L"], cm - want / 2), min(1 - .5 / f["L"], cm + want / 2)
                if tw["stair"]:
                    # (not beside the newel: an opening there leaves its treads open to a drop -- a railing hung on them)
                    sr_, far_ = self._newel_place(tw); S_ = (0.0, far_ - sr_); keep = sr_ + .7
                    near_ = lambda tt: math.hypot(u0 + (u1 - u0) * tt - S_[0], v0 + (v1 - v0) * tt - S_[1]) < keep
                    while t1 - t0 > .02 and near_(t0): t0 += .02
                    while t1 - t0 > .02 and near_(t1): t1 -= .02
                if i in out:                                       # (merged with the other door's opening on this face)
                    pa, pw = out[i]; q0, q1 = pa / f["L"] + .5 - pw / f["L"] / 2, pa / f["L"] + .5 + pw / f["L"] / 2
                    t0, t1 = min(t0, q0), max(t1, q1)
                wd = min((t1 - t0) * f["L"], f["L"] - .2)
                if wd < .3: continue
                lim = (f["L"] - wd) / 2 - .05
                out[i] = (max(-lim, min(lim, ((t0 + t1) / 2 - .5) * f["L"])), wd)
        return out

    def _tower(self, tw):
        W, T, nm = self.W, self.T, tw["name"]
        p, t, o = tw["frame"]; c, to_w = tw["c"], tw["to_w"]
        R, e, w, kind = tw["R"], tw["e"], tw["w"], tw["kind"]
        Yw = self.Y(p)
        base = tw["base"] if tw["base"] is not None else self.g(c[0], c[1])
        low = tw["low"] if tw["low"] is not None else min(base, self.g(p[0], p[1])) - self.sink
        if kind == "open": self._open_tower(tw, Yw, base, low); return
        world = tw["world"]; rel = [[r4(x - c[0]), r4(z - c[1])] for x, z in world]; n = len(rel)
        # the stair's rise: the walk a whole number of treads over the ground storey, every floor on a tread
        rise = (Yw - base) / max(1, round((Yw - base) / .19))
        snap = lambda y: base + round((y - base) / rise) * rise
        HT = Yw + tw["over"]
        if base - low > .05:     # PLINTH: from the ground outside to the ground storey's floor
            W.add("plinth", nm + " plinth", {"type": "prism", "plan": {"points": rel}, "height": r4(base - low), "at": [[r4(c[0]), r4(low), r4(c[1]), 0]]})
        # its floors: below the walk every storeyH (with a stair), the walk's, and above it `upper` more
        m = max(1, round((Yw - base) / tw["storeyH"])) if tw["stair"] else 1
        levels = [snap(base + (Yw - base) * i / m) for i in range(1, m)] + [Yw]
        for j in range(tw["upper"] if tw["stair"] else 0):
            y = snap(Yw + tw["storeyH"] * (j + 1))
            if HT - y > 2.6: levels.append(y)
        deck = tw["roof"] == "deck"
        if deck: HT = snap(HT)
        bounds = sorted(set(round(b, 4) for b in [base] + levels + [HT]))
        F = self._faces(tw)
        hw = T / 2
        covered = lambda f: abs(f["m"][1]) < hw + .25 and abs(abs(f["n"][0])) > .3 and min(abs(f["a"][0]), abs(f["b"][0])) > min(tw["half"]) - .6
        door = max(range(n), key=lambda i: (-F[i]["n"][1] if not covered(F[i]) else -9) + (.5 if abs(F[i]["m"][0]) < .5 else 0))
        walk = self._doors(tw, F)
        tiers = {}
        for i, f in enumerate(F):
            T_ = []
            for sI in range(len(bounds) - 1):
                y0, y1 = bounds[sI], bounds[sI + 1]; h = y1 - y0; ops = []
                top = sI == len(bounds) - 2
                if sI == 0 and tw["way"] and abs(f["n"][1]) > .7: ops.append(opening(tw["way"][0], 0, tw["way"][1]))
                elif sI == 0 and i == door:
                    ops.append(opening(min(1.3, f["L"] - .4), 0, min(2.2, h - .6)))
                elif abs(y0 - Yw) < 1e-3 and i in walk:
                    along, wd = walk[i]; ops.append(opening(wd, 0, min(2.1, h - .7), at=along))
                elif covered(f) and y0 < Yw - 1e-3: pass
                elif tw["loops"] and f["n"][1] > .25 and h > 2.4 and (i + sI) % 2 == 0 and f["L"] > .7:
                    ops.append(opening(.18, .9, min(2.2, h - .6), {"profile": "flat"}))
                elif tw["loops"] and f["n"][1] < -.6 and sI > 0 and h > 2.8 and f["L"] > 1.2 and y0 >= Yw - 1e-3:
                    ops.append(opening(.6, 1.0, min(2.0, h - .9)))
                T_.append({"openings": ops} if top else {"h": r4(h), "openings": ops})
            tiers[str(i)] = T_
        W.add("tower", nm, {"type": "enclosure", "plan": {"points": rel}, "thickness": r4(w), "height": r4(HT - base), "glass": False,
                            "faces": tiers, "tiers": [{"openings": []}], "at": [[r4(c[0]), r4(base), r4(c[1]), 0]]}, about=tw["about"])
        # the newel stair, its well in every floor
        well = {}
        if tw["stair"]:
            sr, far = self._newel_place(tw)
            # (its well outward of the walk's way through the room: the walk's middle line +- .7 m clear)
            # (not shrunk to make room: a newel under ~1.2 m radius is too narrow for the reach check's walker at its
            # floors -- a tower that cannot hold both is reported, to be made bigger or its centre set further out)
            clear = self.vw + .8
            if far - 2 * (sr + .1) < clear - .01: warn(f"{nm}: the newel's well reaches {clear - (far - 2 * (sr + .1)):.2f} m into the walk's way -- a bigger tower or a smaller e")
            vs = far - sr
            so = to_w(0, vs)
            well = {"well": {"radius": r4(sr + .1), "sides": 12, "at": [r4(so[0] - c[0]), r4(so[1] - c[1])]}}
            topY = HT if deck else levels[-1]
            turn, yaw = self._newel_turn(tw, so, sr, rise, base, [y for y in levels if y <= topY + 1e-6] + ([HT] if deck else []))
            W.add("stair", nm + " stair", {"type": "spiral-stair", "radius": r4(sr), "newel": .15, "turn": r4(turn), "top": r4(topY - base),
                                           "steps": round((topY - base) / rise), "soffit": .2, "landing": 0, "railing": False,
                                           "at": [[r4(so[0]), r4(base), r4(so[1]), r4(yaw)]]})   # (no railing: the tower's own wall is round it)
        fl = [[r4(x - c[0]), r4(z - c[1])] for x, z in inset_world(world, w / 2)]
        # (a side too short to be left after the inset runs backwards: its end goes)
        fl = [q for k, q in enumerate(fl) if sum((q[i] - fl[k - 1][i]) * (world[k][i] - world[k - 1][i]) for i in (0, 1)) > 0]
        for j, y in enumerate(levels):
            W.add("floor", f"{nm} floor {j + 1}", {"type": "prism", "plan": {"points": fl, **well}, "height": .3, "walked": True,
                                                   "at": [[r4(c[0]), r4(y - .3), r4(c[1]), 0]]}, role="floor")
        if deck:
            W.add("floor", nm + " deck", {"type": "prism", "plan": {"points": rel, **well}, "height": .4, "walked": True, "flatRoof": True,
                                          "at": [[r4(c[0]), r4(HT - .4), r4(c[1]), 0]]})
            W.add("parapet", nm + " parapet", {"type": "enclosure", "plan": {"points": rel}, "thickness": self.tp, "height": r4(self.breast + self.merlon), "glass": False,
                                               "openings": [opening(.7, self.breast, self.breast + self.merlon, {"profile": "flat"})],
                                               "at": [[r4(c[0]), r4(HT), r4(c[1]), 0]]})
        else:
            self._roof(tw, c, HT)

    def _newel_turn(self, tw, so, sr, rise, base, arrive):
        """the newel's turn a step and its yaw, so that its foot and every floor it arrives at (the walk's among them)
        are met where the floor round the well is wide -- not where the well stands against the tower's wall (its field
        side), where a floor arrived at is a sliver no one steps onto. The engine winds tread k over [k, k+1] turns from
        the placement's yaw, a point at angle th at (sin th, cos th); a floor at the top of tread m is stepped onto at
        (m - .5) turns. The plain placement is kept where it serves; otherwise the turn and yaw that leave the most floor
        beside the well at every arrival. Turn kept within what is climbable: 1.9 m headroom a full turn above, 20 cm tread on the walking
        line"""
        inner = inset_world(tw["world"], tw["w"]) if len(tw["world"]) > 2 else tw["world"]
        n = len(inner)
        def room(ph):          # (from the stair's centre at the world angle ph: the floor's width past the well)
            dx, dz = math.sin(ph), math.cos(ph); best = 1e9
            for i in range(n):
                (ax, az), (bx, bz) = inner[i], inner[(i + 1) % n]; ex, ez = bx - ax, bz - az
                den = dx * ez - dz * ex
                if abs(den) < 1e-12: continue
                lam = ((ax - so[0]) * ez - (az - so[1]) * ex) / den; mu = ((ax - so[0]) * dz - (az - so[1]) * dx) / den
                if lam > 0 and -1e-6 <= mu <= 1 + 1e-6: best = min(best, lam)
            return best - sr - .1
        ms = [round((y - base) / rise) for y in arrive]
        rArc = (sr + .15) / 2; lo = max(18.0, math.degrees(.21 / rArc))
        hi = 360.0 / ((2.12 + rise) / rise)            # (headroom: 360/turn * rise - soffit - rise >= 1.92)
        o = tw["frame"][2]; yaw0 = math.atan2(o[0], o[1])        # (the plain placement: its foot toward the field)
        arrivals = lambda yw, tr: min(room(yw + (m - .5) * tr) for m in ms)
        # (the plain placement -- 28 degrees a step, the foot toward the field -- kept wherever every floor is met with
        #  some floor beside the well: the reach check walks onto a floor from the tread's side, and a re-placed stair
        #  starts its open (railed) side mid-air, a railing the support check finds standing on nothing)
        if lo <= 28.0 <= hi and arrivals(yaw0, math.radians(28.0)) >= .15: return 28.0, yaw0
        best = None
        tds = sorted(set([lo + k * .25 for k in range(int((hi - lo) / .25) + 1)]))
        for tdeg in tds:
            tr = math.radians(tdeg)
            for yw in [yaw0] + [j * math.pi / 36 for j in range(72)]:
                score = arrivals(yw, tr)
                key = (min(score, .9), -abs(tdeg - 28))
                if best is None or key > best[0]: best = (key, tdeg, yw, score)
        _, tdeg, yw, score = best
        if score < .6: warn(f"{tw['name']}: its newel stair meets a floor where only {max(0, score):.2f} m of floor is beside the well")
        return tdeg, yw

    def _roof(self, tw, c, HT):
        R, roof, kind = tw["R"], tw["roof"], tw["kind"]
        if not roof: return
        p, t, o = tw["frame"]
        if kind == "square":
            a, b = tw["size"][0], tw["vf"] - tw["vb"]
            h = tw["roof_h"] or max(a, b) * .9
            pitch = math.degrees(math.atan2(h, min(a, b) / 2 + .3))
            self.W.add("roof", tw["name"] + " roof", {"type": "roof", "form": "pyramid" if abs(a - b) < .5 else "hip", "width": r4(a + .6), "length": r4(b + .6), "pitch": r4(pitch),
                                                      "overhang": 0, "at": [[r4(c[0]), r4(HT), r4(c[1]), r4(math.atan2(-t[1], t[0]))]]}, role="tile" if roof == "low" else "slate")
            return
        n = tw["sides"]
        Rr = r4(round((R + .3) * 4) / 4)
        h = r4(round((tw["roof_h"] or (R * 2.3 if roof == "cone" else R * .55)) * 2) / 2)
        role = "slate" if roof == "cone" else "tile"
        self.W.group("roof", ("cone", Rr, h, n, role), f"{role} cones {Rr} {h}" + ("" if n in (12, 16) else f" x{n}"),
                     {"type": "column", "radius": Rr, "height": h, "taper": .02, "sides": n}, [c[0], HT, c[1], 0], role=role,
                     about="Viollet-le-Duc's witch-hat roofs of slate" if role == "slate" else "the low tiled roofs of the older towers")

    def _open_tower(self, tw, Yw, base, low):
        """OPEN-GORGE: a half drum, its back open to the ward -- its wall swept round the arc from the curtain's inner face,
        floored at the walk, its head crenellated; the ground storey open to the ward"""
        W, T, nm, R, e, w, to_w, c = self.W, self.T, tw["name"], tw["R"], tw["e"], tw["w"], tw["to_w"], tw["c"]
        rm, a0 = tw["arc"]
        k = max(6, tw["sides"] // 2 + 2)
        angs = [a0 + (math.pi - 2 * a0) * j / k for j in range(k + 1)]
        pt = lambda a, r=rm: to_w(r * math.cos(math.pi - a), e + r * math.sin(math.pi - a))
        arc = [pt(a) for a in angs]
        # (the path runs round from the far end: its right must be the tower's inside -- checked, turned if not)
        mx, mz = arc[len(arc) // 2]; dx, dz = arc[len(arc) // 2 + 1][0] - mx, arc[len(arc) // 2 + 1][1] - mz
        if (-dz) * (c[0] - mx) + dx * (c[1] - mz) < 0: arc = arc[::-1]
        top = Yw + self.breast
        # its drum up to the walk all round; over the walk its breastwork only where the field is -- from where the arc
        # crosses the curtain's parapet line, so the walk comes in across its ends
        W.add("tower", nm, {"type": "sweep", "path": [[r4(x), r4(low), r4(z)] for x, z in arc], "step": 1.0,
                            "profile": [[r4(-w / 2), 0], [r4(w / 2), 0], [r4(w / 2), r4(Yw - low)], [r4(-w / 2), r4(Yw - low)]]}, about=tw["about"])
        a1 = math.asin(max(-1, min(1, (T / 2 - self.tp - e) / rm)))
        k2 = max(4, int(k * (math.pi - 2 * a1) / (math.pi - 2 * a0)) + 1)
        parc = [pt(a1 + (math.pi - 2 * a1) * j / k2) for j in range(k2 + 1)]
        if (parc[0][0] - arc[0][0]) ** 2 + (parc[0][1] - arc[0][1]) ** 2 > (parc[-1][0] - arc[0][0]) ** 2 + (parc[-1][1] - arc[0][1]) ** 2: parc = parc[::-1]
        W.add("tower", nm + " breastwork", {"type": "sweep", "path": [[r4(x), r4(Yw), r4(z)] for x, z in parc], "step": 1.0,
                                              "profile": [[r4(-w / 2), 0], [r4(w / 2), 0], [r4(w / 2), r4(self.breast)], [r4(-w / 2), r4(self.breast)]]})
        a0 = a1
        flr = [[r4(x - c[0]), r4(z - c[1])] for x, z in tw["mid"]]
        W.add("floor", nm + " floor", {"type": "prism", "plan": {"points": flr}, "height": .3, "walked": True, "at": [[r4(c[0]), r4(Yw - .3), r4(c[1]), 0]]}, role="timber")
        if base - low > .05:
            W.add("plinth", nm + " plinth", {"type": "prism", "plan": {"points": flr}, "height": r4(base - low), "at": [[r4(c[0]), r4(low), r4(c[1]), 0]]})
        ml = self.step - self.crenel; m = max(2, int(rm * (math.pi - 2 * a0) // self.step))
        for j in range(m):
            a = a0 + (math.pi - 2 * a0) * (j + .5) / m; q = pt(a); q2 = pt(a + .01)
            W.group("parapet", ("merlon", r4(w), ml, self.merlon), f"tower merlons {r4(w)}", {"type": "box", "width": r4(w), "length": r4(ml), "height": self.merlon},
                    [q[0], top, q[1], math.atan2(q2[0] - q[0], q2[1] - q[1])], about="the merlons round the open towers' heads")

    # ---- a gatehouse between two towers
    def _gatehouse_plan(self, g, A, B):
        ca, cb = A["c"], B["c"]
        d = math.dist(ca, cb); u = ((cb[0] - ca[0]) / d, (cb[1] - ca[1]) / d)
        g["u"] = u; g["d"] = d
        A["doors"].append(dict(p=ca, d=u, mode="exit")); B["doors"].append(dict(p=cb, d=(-u[0], -u[1]), mode="exit"))

    def _gatehouse(self, g, A, B):
        W, T = self.W, self.T
        ca, cb, u, d = A["c"], B["c"], g["u"], g["d"]
        pm, t, o = self.frame((A["s"] + B["s"]) / 2)
        v = (-u[1], u[0]) if (-u[1]) * o[0] + u[0] * o[1] > 0 else (u[1], -u[0])     # (outward)
        mid = ((ca[0] + cb[0]) / 2, (ca[1] + cb[1]) / 2)
        hl = lambda X: X["size"][0] / 2 if X["kind"] == "square" else X["R"]     # (a tower's half-length along the line)
        L = d - hl(A) - hl(B) + A["w"] + B["w"]
        e_mid = (A["e"] + B["e"]) / 2
        front = g["front"] if g["front"] is not None else T / 2 + .2
        back = g["back"]
        off = lambda du, dv: (mid[0] + u[0] * du + v[0] * (dv - e_mid), mid[1] + u[1] * du + v[1] * (dv - e_mid))
        self._clear_way(g["name"], [off(0, dv) for dv in (-back - 4, -back - 2, (front if g["front"] is not None else T / 2 + .2) + 2, (front if g["front"] is not None else T / 2 + .2) + 4)])
        pts = [off(-L / 2, -back), off(L / 2, -back), off(L / 2, front), off(-L / 2, front)]
        if area2(pts) > 0: pts = pts[::-1]
        cx = sum(q[0] for q in pts) / 4; cz = sum(q[1] for q in pts) / 4
        rel = [[r4(x - cx), r4(z - cz)] for x, z in pts]
        Yw = self.Y(pm); base = A["base"] if A["base"] is not None else self.g(cx, cz)
        top = g["top"] or Yw + 4.5
        wt = min(A["w"], B["w"])
        faces = {}
        for i in range(4):
            p0, p1 = rel[i], rel[(i + 1) % 4]
            if abs((p1[0] - p0[0]) * u[0] + (p1[1] - p0[1]) * u[1]) > 1:      # front or back: the passage, windows over it
                faces[str(i)] = [{"h": r4(Yw - base), "openings": [opening(g["width"], 0, g["height"] - g["width"] / 2, {"profile": "pointed", "spread": .7})]},
                                 {"openings": [opening(.7, 1.0, 2.2, at=x) for x in (-L / 4, L / 4)]}]
            else:
                faces[str(i)] = [{"h": r4(Yw - base), "openings": []}, {"openings": [opening(1.2, 0, 2.1)]}]
        W.add("tower", g["name"], {"type": "enclosure", "plan": {"points": rel}, "thickness": r4(wt), "height": r4(top - base), "glass": False, "faces": faces,
                                   "tiers": [{"openings": []}], "at": [[r4(cx), r4(base), r4(cz), 0]]}, about=g["about"])
        fl = [[r4(x - cx), r4(z - cz)] for x, z in inset_world(pts, wt / 2)]
        W.add("floor", g["name"] + " floor", {"type": "prism", "plan": {"points": fl}, "height": .3, "walked": True, "at": [[r4(cx), r4(Yw - .3), r4(cz), 0]]}, role="floor")
        q = off(0, (front - back) / 2)
        # (its ridge runs out from the town to the field, between the towers: the gable over the gate)
        W.add("roof", g["name"] + " roof", {"type": "roof", "form": "gable", "width": r4(L + .6), "length": r4(front + back + .6), "pitch": g["roof_pitch"], "overhang": 0,
                                            "at": [[r4(q[0]), r4(top), r4(q[1]), r4(math.atan2(v[0], v[1]))]]}, role="slate")
