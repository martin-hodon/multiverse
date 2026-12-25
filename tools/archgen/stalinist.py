"""STALINIST HIGH-RISE PARTS (2026-12-22, palace_culture.py): the "wedding cake" of the Seven Sisters and their kin --
stages stepping in as they rise, each stage's head crowned with an ATTIC (here the Polish Renaissance kind: a blind
parapet wall and a crest of pointed merlons on it, after Krakow's Cloth Hall and Kazimierz Dolny), PINNACLES on the
stage's outer corners, PILASTER STRIPS running up the faces between the window rows -- and the plan arithmetic a
footprint from a survey needs before it can be built as one solid: a NOTCH cut into it from an edge (an entrance hall,
a porch), a KEYHOLE (a passage from outside into a court, so the court is no longer a hole: a prism has none).

    from stalinist import attic, corner_points, pilasters, setback, notch, keyhole
    names = setback(add, "shaft", plan, y0, y1, attic={"h": 2.4}, pinnacles={"w": 1.6, "h": 6, "s": 9, "frac": .9},
                    pilasters={"every": 3.2}, well=None, walked=False)
    attic(add, "wing attic", plan, y, h=1.8, step=2.6)          # the attic alone, on any closed plan (a lower wing)
    P = notch(P, (46.5, -9), (46.5, 9), [(6, -9), (6, 9)])       # the hall cut in from the edge x = 46.5
    P = keyhole(P, court, p_out, p_in, w=4)                      # a 4 m passage from the outline into the court

Plans are [[x, z], ...] closed (the last point not repeated), any winding: each helper winds them as it needs.
Frame: x east, z south, y up (the engine's). The merlons, caps and pilasters are instanced boxes and columns, ONE part
per size for the whole building (the `groups` dict passed in, flushed by `flush(add, groups)`), so a hundred attics cost
a handful of parts."""
import math
from kit import r4, yaw_along
from geom import area2


def ccw(P):
    """P wound with area2 > 0"""
    return [list(p) for p in P] if area2(P) > 0 else [list(p) for p in P[::-1]]


def _on_seg(p, a, b, eps=.05):
    dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz
    if L2 < 1e-12: return None
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / L2
    if t < -1e-6 or t > 1 + 1e-6: return None
    return t if math.hypot(a[0] + t * dx - p[0], a[1] + t * dz - p[1]) < eps else None


def notch(P, a, b, inner):
    """the plan with a notch cut in from one of its edges: a and b both lie on the same edge; the outline leaves the edge
    at a, follows `inner` (a path from a's side to b's side, a and b not repeated in it) and comes back to the edge at b.
    The path is reversed if the edge runs from b to a."""
    P = [list(p) for p in P]; n = len(P)
    for i in range(n):
        A, B = P[i], P[(i + 1) % n]
        ta, tb = _on_seg(a, A, B), _on_seg(b, A, B)
        if ta is None or tb is None: continue
        ins = [list(a), *map(list, inner), list(b)] if ta < tb else [list(b), *map(list, inner[::-1]), list(a)]
        return P[:i + 1] + ins + P[i + 1:]
    raise ValueError(f"notch: no edge holds both {a} and {b}")


def keyhole(P, hole, p_out, p_in, w):
    """the plan with a court (a hole in it) opened to the outside by a straight passage `w` wide from p_out (on an edge of
    P) to p_in (on an edge of the hole): the outline runs in along one side of the passage, round the court and out along
    the other -- one simple polygon, no hole left (the engine's prisms have none)."""
    dx, dz = p_in[0] - p_out[0], p_in[1] - p_out[1]; L = math.hypot(dx, dz); nx, nz = -dz / L * w / 2, dx / L * w / 2
    a, b = (p_out[0] + nx, p_out[1] + nz), (p_out[0] - nx, p_out[1] - nz)
    qa, qb = [p_in[0] + nx, p_in[1] + nz], [p_in[0] - nx, p_in[1] - nz]
    H = [list(p) for p in hole]; m = len(H)
    for j in range(m):
        A, B = H[j], H[(j + 1) % m]
        ta, tb = _on_seg(qa, A, B), _on_seg(qb, A, B)
        if ta is None or tb is None: continue
        # the ring opened between qa and qb, walked the long way round from qa to qb
        if ta < tb: path = [qa] + [H[(j - k) % m] for k in range(m)] + [qb]        # back from A round to B
        else: path = [qa] + [H[(j + 1 + k) % m] for k in range(m)] + [qb]          # on from B round to A
        return notch(P, a, b, path)
    raise ValueError(f"keyhole: no edge of the court holds {p_in} with the passage's width")


def corner_points(plan, frac=0.0, convex=True):
    """the plan's convex corners (outer corners of a stage: where a pinnacle stands), those at least `frac` of the
    farthest corner's distance from the plan's middle: [(x, z, bx, bz)] with (bx, bz) the corner's outward bisector"""
    P = ccw(plan); n = len(P)
    cx = sum(p[0] for p in P) / n; cz = sum(p[1] for p in P) / n
    out = []
    for i in range(n):
        p, q, r = P[i - 1], P[i], P[(i + 1) % n]
        cr = (q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])
        if convex and cr <= 1e-6: continue
        e1 = (q[0] - p[0], q[1] - p[1]); e2 = (r[0] - q[0], r[1] - q[1])
        l1, l2 = math.hypot(*e1) or 1, math.hypot(*e2) or 1
        # outward normals of the two edges (ccw with area2 > 0: outward is (dz, -dx))
        n1 = (e1[1] / l1, -e1[0] / l1); n2 = (e2[1] / l2, -e2[0] / l2)
        bx, bz = n1[0] + n2[0], n1[1] + n2[1]; bl = math.hypot(bx, bz) or 1
        out.append((q[0], q[1], bx / bl, bz / bl, math.hypot(q[0] - cx, q[1] - cz)))
    far = max((o[4] for o in out), default=0)
    return [o[:4] for o in out if o[4] >= frac * far - 1e-6]


def _group(groups, key, name, d, place, about=None):
    if key not in groups:
        k = sum(1 for g in groups.values() if g["name"].rsplit(" #", 1)[0] == name)
        groups[key] = {"name": name if k == 0 else f"{name} #{k + 1}", "d": dict(d), "at": [], "about": about if k == 0 else None}
    g = groups[key]
    g["at"].append([r4(v) for v in place])


def flush(add, groups):
    """the instanced parts gathered by attic/pilasters/setback: one part per size. Returns their names."""
    out = []
    for key, g in groups.items():
        if g["at"]: out.append(add(g["name"], {**g["d"], "at": g["at"]}, about=g["about"]))
    groups.clear()
    return out


def attic(add, name, plan, y, groups, h=2.2, t=.6, step=2.8, mw=1.1, mh=1.5, cap=1.0, inset=0.0, min_edge=2.4, about=None):
    """A POLISH ATTIC on a closed plan at height y: a blind parapet wall `h` tall, `t` thick, its outer face on the plan
    (moved in by `inset`), and on it a CREST of merlons `mw` wide, `mh` tall, every `step` along each edge (one at each
    end of it, the corners held), each with a pointed cap `cap` tall -- the Renaissance attic of Krakow's Cloth Hall and
    of Kazimierz Dolny's houses, as the Palace of Culture copies it on every stage. Edges shorter than min_edge carry
    no merlon. Returns the wall's part name; the merlons go into `groups` (flush them once, at the end)."""
    P = ccw(plan)
    from shapes import inset_points
    mid = inset_points(P, -(inset + t / 2))                  # the wall's middle line (inset_points moves an area2 > 0 plan OUT for d > 0)
    wall = add(name, {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in mid[::-1]]}, "thickness": r4(t), "height": r4(h),
                      "openings": [], "at": [[0, r4(y), 0, 0]]},
               about=about or "the attic: a blind parapet wall crowned with a crest of pointed merlons (the Polish Renaissance attic)")
    n = len(mid)
    for i in range(n):
        A, B = mid[i], mid[(i + 1) % n]
        L = math.hypot(B[0] - A[0], B[1] - A[1])
        if L < min_edge: continue
        ux, uz = (B[0] - A[0]) / L, (B[1] - A[1]) / L
        k = round((L - mw) / step)
        yaw = yaw_along(ux, uz)
        ss = [L / 2] if k == 0 else [mw / 2 + (L - mw) * j / k for j in range(k + 1)]
        prof = [[r4(-mw / 2), 0], [r4(mw / 2), 0], [r4(mw / 2), r4(mh)], [0, r4(mh + cap)], [r4(-mw / 2), r4(mh)]]
        for s in ss:
            x, z = A[0] + ux * s, A[1] + uz * s
            _group(groups, ("merlon", r4(mw), r4(t), r4(mh), r4(cap)), f"attic merlons {r4(mh)}",
                   {"type": "sweep", "profile": prof, "path": [[0, 0, r4(-t / 2)], [0, 0, r4(t / 2)]], "step": 10.0},
                   [x, y + h, z, yaw], about="the attics' crest: pointed merlons along every stage's parapet")
    return wall


def pilasters(plan, y, h, groups, every=3.2, w=.7, d=.45, embed=.2, skip_concave=1.2, label="pilasters", about=None):
    """PILASTER STRIPS up a stage's faces: boxes `w` wide standing `d - embed` proud of the face, `h` tall from y, every
    `every` metres along the plan's perimeter (tower.fins_on), clear of the re-entrant corners -- the vertical rhythm of
    the window bays. Gathered in `groups` by height."""
    from tower import fins_on
    for x, z, yaw, nx, nz in fins_on(ccw(plan), every=every, skip_concave=skip_concave):
        off = d / 2 - embed
        _group(groups, ("pil", r4(w), r4(d), r4(h)), f"{label} {r4(h)}", {"type": "box", "width": r4(w), "length": r4(d), "height": r4(h), "cantilever": .5},
               [x + nx * off, y, z + nz * off, yaw], about=about or "pilaster strips up the faces between the window bays")


def setback(add, name, plan, y0, y1, groups, attic_kw=None, pinnacles=None, pil=None, well=None, walked=False, about=None):
    """ONE STAGE of a stepped tower: its solid (a prism on `plan` from y0 to y1, a lift's `well` through it if given;
    its top a roof, or `walked`), the pilaster strips up its faces (`pil` kwargs or None), the attic round its head
    (`attic_kw` or None) and the pinnacles on its outer corners (`pinnacles`: {w, h, s, frac, inset}: components/
    pinnacle -- a square shaft, a steep spire, a finial -- standing on the attic's corners). Returns the part names."""
    P = ccw(plan)
    d = {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "height": r4(y1 - y0), "at": [[0, r4(y0), 0, 0]]}
    if walked: d["walked"] = True; d["railing"] = False
    else: d["flatRoof"] = True
    if well: d["plan"]["well"] = well; d["railing"] = False
    names = [add(name, d, about=about)]
    if pil: pilasters(P, y0, y1 - y0, groups, **pil)
    if attic_kw is not None: names.append(attic(add, f"{name} attic", P, y1, groups, **attic_kw))
    if pinnacles:
        pk = dict(pinnacles); frac = pk.pop("frac", .9); ins = pk.pop("inset", .9); ah = (attic_kw or {}).get("h", 2.2) if attic_kw is not None else 0.0
        pts = corner_points(P, frac)
        if pts:
            names.append(add(f"{name} pinnacles", {"type": "component", "use": "components/pinnacle", "params": pk,
                                                   "at": [[r4(x - bx * ins), r4(y1 + ah), r4(z - bz * ins), r4(math.atan2(bx, bz))] for x, z, bx, bz in pts]},
                             about="the pinnacles on the stage's outer corners (components/pinnacle), standing on its attic"))
    return names


def pinnacle_ring(add, name, cx, cz, hw, y, w=.9, h=4.0, s=6.0, stagger=.7, inset=.5, corner_inset=None, about=None):
    """A RING OF PINNACLES round a square stage's head (half-width hw, its attic's top at y): one on each corner, `h`
    shaft and `s` spire, and one at the middle of each face, shorter by `stagger` -- eight that bristle round the
    top as the Seven Sisters' upper tiers do (components/pinnacle). Returns the two part names."""
    q = hw - inset; qc = hw - (inset if corner_inset is None else corner_inset)   # (corner_inset: a notched plan's -- notch + attic t/2, on the attic's re-entrant corner)
    corners = [[r4(cx + sx * qc), r4(y), r4(cz + sz * qc), r4(math.atan2(sx, sz))] for sx in (-1, 1) for sz in (-1, 1)]
    mids = [[r4(cx + q * math.sin(a)), r4(y), r4(cz + q * math.cos(a)), r4(a)] for a in (0, math.pi / 2, math.pi, -math.pi / 2)]
    return [add(f"{name} corner pinnacles", {"type": "component", "use": "components/pinnacle", "params": {"w": w, "h": h, "s": s}, "at": corners},
                about=about or "the ring of pinnacles round the stage's head: tall ones on the corners"),
            add(f"{name} face pinnacles", {"type": "component", "use": "components/pinnacle",
                                          "params": {"w": r4(w * .85), "h": r4(h * stagger), "s": r4(s * stagger)}, "at": mids},
                about="shorter ones in the middle of each face, staggered against the corners'")]


def openwork_helm(add, name, cx, cz, y0, y1, hw0, hw1, solid=.3, rib=.9, bands=(.55, .8), core=1.0, about=None):
    """AN OPENWORK HELM: a steep square spire framed by four strong CORNER RIBS running from the foot (half-width hw0
    at y0) to the head (hw1 at y1), a solid battered base `solid` of the height with the ribs on it, above it open --
    the sky between the ribs -- but for a slender CORE (the needle's foot, radius `core`) and square BANDS tying the
    ribs at the `bands` fractions of the height. The Palace of Culture's crown, Moscow University's. Returns names."""
    H = y1 - y0; hs = y0 + solid * H
    hw = lambda f: hw0 + (hw1 - hw0) * f
    names = [add(f"{name} base", {"type": "prism", "plan": {"rect": [r4(2 * hw(solid) - rib), r4(2 * hw(solid) - rib)]}, "height": r4(hs - y0),
                                  "batter": {"out": r4(hw0 - hw(solid)), "power": 1.0}, "at": [[r4(cx), r4(y0), r4(cz), 0]]},
                 about=about or "the helm's closed foot, battered, the ribs standing on it")]
    rp = [[r4(-rib / 2), r4(-rib / 2)], [r4(rib / 2), r4(-rib / 2)], [r4(rib / 2), r4(rib / 2)], [r4(-rib / 2), r4(rib / 2)]]
    names.append(add(f"{name} ribs", {"type": "sweep", "profile": rp, "path": [[r4(hw0 - rib / 2), 0, r4(hw0 - rib / 2)], [r4(max(hw1 - rib / 2, rib * .3)), r4(H), r4(max(hw1 - rib / 2, rib * .3))]],
                                      "step": 1000.0, "at": [[r4(cx), r4(y0), r4(cz), r4(a)] for a in (0, math.pi / 2, math.pi, -math.pi / 2)]},
                     about="the four corner ribs, from the foot to the head"))
    names.append(add(f"{name} core", {"type": "column", "radius": core, "height": r4(y1 - hs), "sides": 8, "taper": .8, "at": [[r4(cx), r4(hs), r4(cz), 0]]},
                     about="the core inside the open helm: the needle's foot"))
    for i, f in enumerate(bands):
        a = hw(f) - rib / 2
        names.append(add(f"{name} band {i + 1}", {"type": "box", "width": r4(2 * a), "length": r4(rib * .6), "height": r4(rib * .7),
                                                  "at": [[r4(cx + a * math.sin(yaw)), r4(y0 + f * H), r4(cz + a * math.cos(yaw)), r4(yaw)] for yaw in (0, math.pi / 2, math.pi, -math.pi / 2)]},
                         about="the bands tying the ribs" if i == 0 else None))
    names.append(add(f"{name} head", {"type": "prism", "plan": {"rect": [r4(2 * max(hw1, core) + .2), r4(2 * max(hw1, core) + .2)]}, "height": 1.2,
                                      "flatRoof": True, "at": [[r4(cx), r4(y1), r4(cz), 0]]},
                     about="the cap where the ribs meet, the needle rising from it"))
    return names
