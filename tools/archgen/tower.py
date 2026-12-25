# STEPPED TOWERS (2026-12-22, burj_khalifa.py): a supertall's plan of LOBES (wings) round a centre, each lobe's length
# set back in its turn as the tower rises (a spiral of setbacks), and the stack of solid tiers that plan makes -- cut
# into bands (mechanical floors, recessed a little) and opened where a storey is walked (an enclosure of the same plan),
# a lift's well left through every solid tier. Generic: a Y (Burj Khalifa, Jeddah Tower), a trefoil, a cross (the
# Stalinist setbacks' wings), a square's sides (one lobe a side) -- whatever `lobed_plan` draws.
#     plan = lobed_plan([0, 120, 240], [60, 50, 40], hw=15)              # a Y, wings 60/50/40 m from the centre
#     ys = spiral_setbacks(26, 3, 30, 590, power=.8)                    # [(y, lobe)], the lobe stepping back at y
#     tiers = tier_plans(ys, lengths_by_step, plan_at)                  # [(y0, y1, plan)]
#     stack(add, "tower", tiers, y0=.3, bands=[(y0, y1)], hollows=[(y0, y1, name)], well={...})
#     fins_on(plan, every=4.5) -> [(x, z, yaw)]                          # vertical fins round a plan's perimeter
import math
from geom import area2, clip
from kit import r4, yaw_along


def lobed_plan(dirs, lengths, hw, hw_end=None, nose=None, nose_n=7, crotch=None, crotch_arc=None):
    """the plan of lobes round the centre: lobe k runs out along bearing dirs[k] (degrees, atan2(z, x): +x east, +z south)
    to lengths[k], half-width hw at the root narrowing to hw_end where its nose begins, the nose a half-ellipse `nose`
    deep (default .85 hw_end; either may be a list, one a lobe), drawn in nose_n segments; neighbouring lobes meet in a crotch at `crotch` from the
    centre (default where their sides cross) -- or, crotch_arc (r, n), filled out to an arc of radius r round the
    centre in n segments (the entrance pavilions between a tower's wings). Returns [[x, z], ...] with area2 > 0. Lobes are in bearing order."""
    hw_end = hw if hw_end is None else hw_end
    order = sorted(range(len(dirs)), key=lambda k: dirs[k] % 360)
    pts = []
    n = len(dirs)
    for i, k in enumerate(order):
        a = math.radians(dirs[k]); ux, uz = math.cos(a), math.sin(a); vx, vz = -uz, ux      # v: to the lobe's left (toward larger bearing)
        L = lengths[k]; he = hw_end[k] if isinstance(hw_end, (list, tuple)) else hw_end
        nk = nose[k] if isinstance(nose, (list, tuple)) else nose
        nose_d = min(nk if nk is not None else .85 * he, L * .6)
        # the root on the -v side: where this lobe's side meets the previous lobe's (the crotch)
        half = math.pi / n                                                 # half the angle between lobes
        rc = crotch if crotch is not None else hw / math.sin(half)
        def P(s, t): return [r4(s * ux + t * vx), r4(s * uz + t * vz)]
        s_root = max(rc * math.cos(half), 0.0)
        if crotch is not None: pts.append(P(s_root, -hw))
        zr = L - nose_d
        pts.append(P(zr, -he))
        for j in range(1, nose_n):
            th = -math.pi / 2 + math.pi * j / nose_n
            pts.append(P(zr + nose_d * math.cos(th), he * math.sin(th)))
        pts.append(P(zr, he))
        if crotch is not None: pts.append(P(s_root, hw))
        # the crotch toward the next lobe
        if crotch_arc:
            r, na = crotch_arc
            g = math.asin(min(hw / r, .999)); s_in = math.sqrt(max(r * r - hw * hw, 0))
            pts.append(P(s_in, hw))
            for j in range(1, na):
                b = a + g + (2 * half - 2 * g) * j / na
                pts.append([r4(r * math.cos(b)), r4(r * math.sin(b))])
            a2 = a + 2 * half; u2x, u2z = math.cos(a2), math.sin(a2)
            pts.append([r4(s_in * u2x + hw * u2z), r4(s_in * u2z - hw * u2x)])
        else:
            b = a + half
            pts.append([r4(rc * math.cos(b)), r4(rc * math.sin(b))])
    if area2(pts) < 0: pts.reverse()
    return pts


def spiral_setbacks(count, lobes, y0, y1, power=.8, first=0, turn=1):
    """`count` setbacks from y0 to y1, closer together as they climb (power < 1), lobe first, then first+turn, ... (mod
    lobes): [(y, lobe)] -- one lobe stepping back at each, the spiral"""
    return [(r4(y0 + (y1 - y0) * (j / (count - 1)) ** power), (first + turn * j) % lobes) for j in range(count)]


def tier_plans(setbacks, steps, plan_at, y_base=0.0):
    """the tiers between the setbacks: steps[lobe] = the lobe's length after each of its setbacks ([before, after 1st,
    ...]); plan_at(lengths, y) -> plan. Returns [(y0, y1, lengths, plan)] from y_base to the last setback."""
    m = [0] * len(steps)
    out = []; y = y_base
    for ys, k in setbacks:
        L = [steps[i][min(m[i], len(steps[i]) - 1)] for i in range(len(steps))]
        if ys > y: out.append((y, ys, L, plan_at(L, (y + ys) / 2)))
        m[k] += 1; y = ys
    return out


def stack(add, name, tiers, y0=0.0, bands=(), hollows=(), well=None, band_in=.4, about=None, **extra):
    """the solid tiers as prisms (tops flat), cut at the bands (each a prism inset by band_in: a recessed mechanical
    floor, part `<name> band N`) and stopped at the hollows (a walked storey a generator builds itself); `well` (a plan
    `well` dict) through every solid tier below its `top`. Returns {"solid": [names], "band": [names], "plans": [(y0,
    y1, plan)] of the hollows}. Heights are over y0 (the asset's ground)."""
    from shapes import inset_points
    cuts = sorted([(a, b, "band") for a, b in bands] + [(a, b, "hollow") for a, b, *_ in hollows])
    out = {"solid": [], "band": [], "plans": []}
    nb = [0]; ns = [0]
    def put(kind, a, b, plan):
        if b - a < .01: return
        pl = plan if kind != "band" else inset_points(plan, band_in)
        d = {"type": "prism", "plan": {"points": pl}, "height": r4(b - a), "flatRoof": True, "at": [[0, r4(y0 + a), 0, 0]], **extra}
        if well and a < well.get("top", 1e9):
            d["plan"]["well"] = {k: v for k, v in well.items() if k != "top"}; d["railing"] = False
        if kind == "band":
            nb[0] += 1; out["band"].append(add(f"{name} band {nb[0]}", d))
        else:
            ns[0] += 1; out["solid"].append(add(f"{name} {ns[0]}", d, about=about if ns[0] == 1 else None))
    for a, b, L, plan in tiers:
        y = a
        for c0, c1, kind in cuts:
            if c1 <= y or c0 >= b: continue
            put("solid", y, max(y, c0), plan)
            if kind == "band": put("band", max(y, c0), min(b, c1), plan)
            else: out["plans"].append((max(y, c0), min(b, c1), plan))
            y = min(b, c1)
        put("solid", y, b, plan)
    return out


def fins_on(plan, every=4.5, skip_concave=2.0):
    """points every `every` metres along a plan's perimeter, each with the yaw that lays a part's +x along the edge
    (its +z then on the outward or inward normal: a fin box is symmetric) and the outward normal: [(x, z, yaw, nx, nz)].
    Corners turning inward (crotches) keep skip_concave metres clear."""
    out = []
    n = len(plan); ccw = area2(plan) > 0
    carry = every / 2
    for i in range(n):
        a, b = plan[i], plan[(i + 1) % n]
        dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz)
        if L < 1e-6: continue
        ux, uz = dx / L, dz / L
        nx, nz = (uz, -ux) if ccw else (-uz, ux)               # outward: right of the way round when area2 > 0 (x toward z)
        def concave(p, q, r):
            cr = (q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])
            return (cr < 0) if ccw else (cr > 0)
        c0 = concave(plan[i - 1], a, b); c1 = concave(a, b, plan[(i + 2) % n])
        s = carry
        while s < L:
            if not ((c0 and s < skip_concave) or (c1 and L - s < skip_concave)):
                out.append((a[0] + ux * s, a[1] + uz * s, yaw_along(ux, uz), nx, nz))
            s += every
        carry = s - L
    return out


def curtain_lights(L, sill, springing, bay=4.2, pier=.35, end=.5, glass=True):
    """a face L long glazed as a curtain wall: lights no wider than `bay` between mullion piers `pier` wide, `end`
    solid at either end -- an enclosure face's `openings` (centred: `at` from the face's middle). Short faces (no room
    for one light of a metre) get none."""
    room = L - 2 * end
    if room < 1.0: return []
    n = max(1, math.ceil((room + pier) / (bay + pier)))
    w = (room - (n - 1) * pier) / n
    return [{"at": r4(-L / 2 + end + w / 2 + k * (w + pier)), "width": r4(w), "sill": sill, "springing": springing,
             "head": {"profile": "flat"}, "glass": glass} for k in range(n)]


# ---- setback towers of the 1920s-30s (2026-12-22, chrysler.py) ---------------------------------------------------------
def notched_rect(hx, hz, n=0.0, cx=0.0, cz=0.0):
    """a rectangle 2hx by 2hz round (cx, cz), each corner notched n by n (a setback tower's re-entrant corners: the
    Chrysler shaft, the Empire State's piers); n 0: the plain rectangle. [[x, z], ...] with area2 > 0"""
    if n <= 0: pts = [[hx, hz], [-hx, hz], [-hx, -hz], [hx, -hz]]
    else:
        pts = [[hx, hz - n], [hx - n, hz - n], [hx - n, hz], [-hx + n, hz], [-hx + n, hz - n], [-hx, hz - n], [-hx, -hz + n],
               [-hx + n, -hz + n], [-hx + n, -hz], [hx - n, -hz], [hx - n, -hz + n], [hx, -hz + n]]
    pts = [[r4(x + cx), r4(z + cz)] for x, z in pts]
    return pts if area2(pts) > 0 else pts[::-1]


def arch_y(r, s, x):
    """a semicircular arch's height over x from its middle (radius r, springing s); s where |x| >= r"""
    return s + math.sqrt(max(r * r - x * x, 0.0))


def terraced_arches(radii, springs, base, floor=None, n=12):
    """an ART DECO TERRACED CROWN (the Chrysler Building's): tiers of semicircular arches on all four faces, each tier
    a square 2r across of two barrels crossing (a groin vault seen from outside), smaller and higher as they climb, each
    set back behind the one below. The outside of the union is, at (x, z): arch_K(min(|x|, |z|)) for the innermost tier
    K whose square holds max(|x|, |z|) -- so it is built of RINGS: tier K's ring the square annulus between r[K+1] and
    r[K], as four solid strips (one a face), each a straight sweep of the arch's outline 2r[K] wide and as deep as the
    setback; the strips' end caps are the tiers' faces (the crescents above the tier in front). radii decreasing, springs
    increasing; `base` the height the crown stands on; `floor` (y, from_tier): the tiers from_tier on stand on y instead
    (a storey left hollow under them -- a strip whose arch is cut by y keeps only what is above it).
    Returns [(k, profile, path, y0)]: the sweep's profile ([u, v], v up from y0), its path ([x, y, z] from z = r[k+1]
    (0 for the last) to r[k] along +z) -- place each at [0, y0, 0, yaw] for the four yaws."""
    out = []
    for k, (r, s) in enumerate(zip(radii, springs)):
        y0 = base if not floor or k < floor[1] else floor[0]
        out.append((k, arch_region(r, s, y0, n=n), arch_strip(radii, k), r4(y0)))
    return out


def arch_strip(radii, k):
    """the path of tier k's strip of a terraced crown: along +z from the next tier's face (0 for the last) to its own"""
    return [[0, 0, r4(radii[k + 1] if k + 1 < len(radii) else 0.0)], [0, 0, r4(radii[k])]]


def arch_region(r, s, y0, y1=None, x0=None, x1=None, n=12):
    """the face of a semicircular arch (radius r, springing s) standing on y0 -- its legs from y0 to s, then the arch --
    cut to y1 above and to x0 <= x <= x1 if given: a convex outline [[u, v], ...], v from y0 (u = -x: a sweep along +z
    sees it so)"""
    pts = [[-r, min(y0, s)], [r, min(y0, s)], [r, s]]
    pts += [[r * math.cos(math.pi * j / n), s + r * math.sin(math.pi * j / n)] for j in range(1, n)]
    pts += [[-r, s]]
    pts = clip(pts, lambda p: p[1] - y0)
    if y1 is not None: pts = clip(pts, lambda p: y1 - p[1])
    if x0 is not None: pts = clip(pts, lambda p: p[0] - x0)
    if x1 is not None: pts = clip(pts, lambda p: x1 - p[0])
    out = []
    for x, y in pts:
        q = [r4(-x), r4(y - y0)]
        if not out or abs(q[0] - out[-1][0]) + abs(q[1] - out[-1][1]) > 1e-3: out.append(q)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-3: out.pop()
    return out


def sunburst(r, s, lower, rim=.45, spacing=1.3, longest=3.5, margin=.35, shortest=.7, fill=.62):
    """triangular windows in a sunburst round an arch (radius r, springing s, in the face's own [x, y]): each a slim
    triangle, its base along the arch `rim` inside it, its point toward the arch's centre, as long as the face lets it be
    -- `lower(x)` the height of what stands in front of the face below (the tier in front's arch, a floor); none shorter
    than `shortest`. Returns [[(x, y), (x, y), (x, y)], ...]"""
    ro = r - rim; n = max(3, round(math.pi * ro / spacing)); out = []
    for i in range(n):
        th = math.pi * (i + .5) / n; ux, uy = math.cos(th), math.sin(th)
        t = ro
        while t > 0 and s + t * uy > lower(t * ux) + margin: t -= .1
        L = min(longest * min(1.0, r / 8.0), ro - t - .1)
        if L < shortest: continue
        hw = fill * math.pi * ro / n / 2; ri = ro - L
        out.append([(r4(ro * ux - hw * uy), r4(s + ro * uy + hw * ux)), (r4(ro * ux + hw * uy), r4(s + ro * uy - hw * ux)), (r4(ri * ux), r4(s + ri * uy))])
    return out
