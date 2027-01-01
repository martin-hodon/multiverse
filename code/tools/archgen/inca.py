"""INCA PARTS, shared (2026-12-22, first for machu_picchu.py; for any Inca site -- Pisac, Ollantaytambo, Sacsayhuaman's
houses, Cusco's kanchas): the trapezoid opening, the wall lined with niches, the gable-ended house (wasi) roofless or
under its ichu thatch, the open-fronted hall (masma), and AGRICULTURAL TERRACES grown from their surveyed retaining
walls on a height field, each with its stair cut into it.

    from inca import trap, niche_row, Houses, Terraces
    H = Houses(add)                              # houses of one size share their parts (instanced): place them, then emit
    H.place((x, z), L, W, door_dir, base, restored=True)
    roles = H.emit()                             # {"walls": [...], "fine": [...], "gables": [...], "thatch": [...], ...}
    T = Terraces(walls, S, ground)               # the retaining walls' lines, the slope's height, the ground under all
    T.level(x, z)                                # the terraces' top there (or the ground)

The frame is osmplan's: x east, z south, y up, metres. Sources: Gasparini & Margolies, Inca Architecture (1980); Protzen,
Inca Architecture and Construction at Ollantaytambo (1993); Wright & Valencia Zegarra, Machu Picchu: A Civil Engineering
Marvel (2000) -- the walls' batter and the openings' lean (~ 1 in 10), niches at ~1.2 m, gables at 50-60 degrees, the
terraces 1.5-3 m high on stair-linked steps.
"""
import math

r4 = lambda v: round(v, 4)
Q = math.pi / 2


def yaw_of(dx, dz):
    """the yaw laying a part's local +x along the plan direction (dx, dz) (kit.yaw_along)"""
    return math.atan2(-dz, dx)


def trap(w, top, h, sill=0.0, at=0.0):
    """an Inca TRAPEZOID opening (profiles.js `trapezoid`): `w` wide at the sill, `top` under the lintel, `h` tall"""
    return {"at": r4(at), "width": r4(w), "sill": r4(sill), "springing": r4(sill + .02),
            "head": {"profile": "trapezoid", "cap": r4(top / 2), "rise": r4(h - .02)}, "glass": False}


def niche_row(L, every=1.35, w=.46, top=.34, h=.68, sill=1.05, clear=(), margin=.55):
    """trapezoid NICHES along a face L long, `every` apart, centred; none within .25 m of a span in `clear`
    ([(a, b)], from the face's middle: a door's, a window's)"""
    n = max(0, int((L - 2 * margin - w) / every) + 1)
    out = []
    for k in range(n):
        a = (k - (n - 1) / 2) * every
        if any(a + w / 2 > c0 - .25 and a - w / 2 < c1 + .25 for c0, c1 in clear): continue
        out.append(trap(w, top, h, sill, a))
    return out


class Houses:
    """GABLE-ENDED INCA HOUSES (wasi), one rectangular room: walls `t` thick, H to the eaves, the two ends rising in
    steep stone gables (`pitch`), a trapezoid door in one long side, sometimes a window in the other; `niches`: the inner
    faces lined with trapezoid niches (a lining `tn` thick inside the wall -- the niche's depth -- so the wall reads as
    one); `restored`: under steep ichu thatch on the gables, the stone roof pegs standing out of their rakes; `open`: a
    MASMA, one long side open between the end walls (the Guardhouse); `gable` False: a walled yard (kancha) with no roof.
    Houses of one size (to `q` m), kind and door share their parts: each part's `at` holds every placement."""

    def __init__(self, add, prefix="house", t=.7, tn=.24, pitch=55.0, q=.5):
        self.add, self.prefix, self.t, self.tn, self.pitch, self.q = add, prefix, t, tn, pitch, q
        self.groups = {}; self.order = []; self.count = 0

    def place(self, c, L, W, door_dir, base, H=2.7, restored=False, niches=False, open_front=False, gable=True, window=None,
              door_at=0.0, fine=False, door_w=None):
        """a house centred on c (x, z), L long (along its axis) and W wide; its door in the long side facing door_dir
        (x, z: the side whose outward normal is nearer); base its floor's level. Returns its group's name."""
        q = self.q; L = max(2.6, round(L / q) * q); W = max(2.2, round(W / q) * q); H = round(H / .25) * .25
        dx, dz = door_dir; n = math.hypot(dx, dz) or 1; dx, dz = dx / n, dz / n
        # (its axis: across the door's direction; the yaw whose local +z -- face 0, the door's -- points along door_dir)
        yaw = math.atan2(dx, dz)
        if window is None: window = L > 5.5 and not open_front
        key = (L, W, H, restored, niches, open_front, gable, bool(window), round(door_at / .5) * .5, fine, door_w)
        if key not in self.groups:
            self.groups[key] = []; self.order.append(key)
        self.groups[key].append((c, yaw, base))
        self.count += 1
        return key

    def emit(self):
        """the parts, one set a group; returns their names by finish role"""
        roles = {"walls": [], "fine": [], "gables": [], "thatch": [], "pegs": [], "lining": []}
        add, t, tn, P = self.add, self.t, self.tn, self.pitch
        for gi, key in enumerate(self.order):
            L, W, H, restored, niches, open_front, gable, window, door_at, fine, door_w = key
            places = self.groups[key]
            nm = f"{self.prefix} {L:g}x{W:g}x{H:g}" + (" open" if open_front else "") + (" thatched" if restored else "") + ("" if gable else " yard") + \
                 (" niched" if niches else "") + (" fine" if fine else "") + (f" d{door_at:g}" if door_at else "") + (" w" if window else "")
            at = [[r4(x), r4(b), r4(z), r4(yaw)] for (x, z), yaw, b in places]
            dw = door_w or (1.0 if W > 2.6 else .85)
            door = trap(dw, dw * .78, min(2.0, H - .45), 0.0, door_at)
            if open_front:
                faces = {"0": [{"at": 0, "width": r4(L - 2 * t - .1), "sill": 0, "springing": r4(H - .35), "head": {"profile": "flat"}, "glass": False}]}
            else:
                faces = {"0": [door]}
                if window: faces["2"] = [trap(.55, .42, .7, 1.25, -door_at / 2 + (.8 if abs(door_at) < .1 else 0))]
            wall = nm + " walls"
            add(wall, {"type": "enclosure", "plan": {"rect": [r4(L), r4(W)]}, "thickness": r4(t - (tn if niches else 0)), "height": r4(H), "glass": False,
                       "faces": faces, "openings": [], "at": at})
            (roles["fine"] if fine else roles["walls"]).append(wall)
            if niches:
                Li, Wi = L - 2 * (t - tn), W - 2 * (t - tn)
                fo = faces["0"][0]; cl0 = [(fo["at"] - fo["width"] / 2, fo["at"] + fo["width"] / 2)]
                lin = {"0": [dict(fo)], "1": niche_row(Wi - 2 * tn, every=1.5), "3": niche_row(Wi - 2 * tn, every=1.5)}
                w2 = faces.get("2")
                lin["2"] = (w2 or []) + niche_row(Li - 2 * tn, every=1.7, clear=[(o["at"] - o["width"] / 2, o["at"] + o["width"] / 2) for o in (w2 or [])])
                if open_front: lin["0"] = [dict(faces["0"][0], width=r4(Li - 2 * tn - .1))]
                add(nm + " niches", {"type": "enclosure", "plan": {"rect": [r4(Li), r4(Wi)]}, "thickness": r4(tn), "height": r4(H), "glass": False,
                                     "faces": lin, "openings": [], "at": at})
                roles["lining"].append(nm + " niches")
            if not gable: continue
            # the gables: a stone triangle over each end wall, as steep as the roof, its face flush with the end wall's
            hg = W / 2 * math.tan(math.radians(P))
            g_at = []
            for (x, z), yaw, b in places:
                ux, uz = math.cos(yaw), -math.sin(yaw)          # (the house's local +x, its axis, in the plan)
                for s in (1, -1):
                    g_at.append([r4(x + s * ux * L / 2), r4(b + H), r4(z + s * uz * L / 2), r4(yaw + s * Q)])
            add(nm + " gables", {"type": "screen", "outline": [[r4(-W / 2), 0], [r4(W / 2), 0], [0, r4(hg)]], "t": r4(t), "at": g_at})
            (roles["fine"] if fine else roles["gables"]).append(nm + " gables")
            if restored:
                add(nm + " thatch", {"type": "roof", "form": "gable", "width": r4(W + .5), "length": r4(L + .5), "pitch": P, "overhang": .45, "shell": .35,
                                     "at": [[r4(x), r4(b + H), r4(z), r4(yaw + Q)] for (x, z), yaw, b in places]})
                roles["thatch"].append(nm + " thatch")
                # the ROOF PEGS (the stone ties the thatch was lashed to) standing out of the gables' rakes
                pg = []
                for (x, z), yaw, b in places:
                    ux, uz = math.cos(yaw), -math.sin(yaw); vx, vz = math.sin(yaw), math.cos(yaw)
                    for s in (1, -1):
                        for f in (.33, .66):
                            for side in (1, -1):
                                px, pz = x + s * ux * (L / 2 + .12), z + s * uz * (L / 2 + .12)
                                off = side * W / 2 * (1 - f)
                                pg.append([r4(px + vx * off), r4(b + H + hg * f - .25), r4(pz + vz * off), r4(yaw)])
                add(nm + " pegs", {"type": "box", "width": .36, "length": .13, "height": .13, "cantilever": .3, "at": pg})
                roles["pegs"].append(nm + " pegs")
        return roles


def resample(pts, step):
    """a polyline resampled every <= step metres along it (its corners kept)"""
    out = [tuple(pts[0])]
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); n = max(1, math.ceil(L / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return out


def simplify(pts, tol):
    """Douglas-Peucker on an open polyline"""
    if len(pts) < 3: return list(pts)
    a, b = pts[0], pts[-1]; L = math.dist(a, b) or 1e-9
    d = [abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / L for p in pts[1:-1]]
    i = max(range(len(d)), key=d.__getitem__)
    if d[i] <= tol: return [a, b]
    return simplify(pts[:i + 2], tol)[:-1] + simplify(pts[i + 1:], tol)


def _seg_hit(p, d, a, b):
    """the distance along the ray p + t d to the segment a-b, or None"""
    ex, ez = b[0] - a[0], b[1] - a[1]; den = d[0] * ez - d[1] * ex
    if abs(den) < 1e-9: return None
    wx, wz = a[0] - p[0], a[1] - p[1]
    t = (wx * ez - wz * ex) / den; u = (wx * d[1] - wz * d[0]) / den
    return t if t > 1e-3 and -1e-3 <= u <= 1 + 1e-3 else None


def _inside(p, poly):
    x, z = p; c = False
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0): c = not c
    return c


def _simple(poly):
    """no two edges of the closed outline cross (neighbours aside)"""
    n = len(poly); E = [(poly[i], poly[(i + 1) % n]) for i in range(n)]
    def cross(a, b, c, d):
        o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0
    return not any(cross(*E[i], *E[j]) for i in range(n) for j in range(i + 2, n) if not (i == 0 and j == n - 1))


class Terraces:
    """TERRACES FROM THEIR RETAINING WALLS: each surveyed wall line (osm barrier=retaining_wall) is the front of a level
    step running back UPHILL (the side where the slope's height S rises) to the next wall behind it (or `dmax`, or till
    the slope stops rising), its top the slope's height along that back edge -- cut and fill, as the Inca built them: the
    wall's face is the rise from the step below. `ground(x, z)`: the ground drawn under them all (a little under S).
    Each step gets a STAIR cut into its front -- where a mapped stair or path crosses its wall (`ways`), else at its
    deepest -- climbing from the level in front of it: so a flight of steps runs down every chain of terraces.
    `.steps`: [{"pts", "top", "front", "n", "depth", "stair"}]; `.level(x, z)`: the highest step there, else the ground."""

    def __init__(self, walls, S, ground, ways=(), dmax=9.0, dmin=1.0, dflt=3.0, step=1.5, min_len=3.0, tol=.25, stair_w=.9,
                 rise=.24, run=.26, keep=None, uphill="slope", rise0=1.7, anchor=.12, avoid=(), top_down=False, defer=False, sink=None):
        """`uphill`: "slope" -- the side S rises to; "osm" -- the LEFT of the way's direction (OpenStreetMap draws a
        retaining wall with its lower side on the right), so a coarse DEM's errors do not turn a terrace round. The tops are
        then SOLVED: each step `rise0` (a number, or a function of the wall's middle) over what is in front of it -- the step
        whose back it stands on, or the ground -- and held to S by `anchor` (least squares, relaxed): the relief of the
        city comes out of its chains of terraces, the DEM only setting their feet."""
        self.S, self.ground, self.steps = S, ground, []
        self.avoid = [(min(p[0] for p in a), min(p[1] for p in a), max(p[0] for p in a), max(p[1] for p in a), a) for a in avoid]   # (no stair there: houses, carved rocks)
        # (each wall cut where it turns sharply -- a corner of a platform, a hairpin: each run is a step of its own)
        runs, src = [], []
        for wi, w in enumerate(walls):
            w = [tuple(p) for k, p in enumerate(w) if k == 0 or math.dist(p, w[k - 1]) > .05]
            cur = [w[0]] if w else []
            for k in range(1, len(w) - 1):
                a, b, c = w[k - 1], w[k], w[k + 1]
                t1, t2 = math.atan2(b[1] - a[1], b[0] - a[0]), math.atan2(c[1] - b[1], c[0] - b[0])
                cur.append(b)
                if abs((t2 - t1 + math.pi) % (2 * math.pi) - math.pi) > math.radians(55): runs.append(cur); src.append(wi); cur = [b]
            if len(w) > 1: cur.append(w[-1]); runs.append(cur); src.append(wi)
        ok = [k for k, w in enumerate(runs) if len(w) > 1 and sum(math.dist(a, b) for a, b in zip(w, w[1:])) >= min_len]
        walls, wsrc = [runs[k] for k in ok], [(src[k], k) for k in ok]
        segs = [(a, b, k) for k, w in enumerate(walls) for a, b in zip(w, w[1:])]
        wsegs = [(a, b) for w in ways for a, b in zip(w, w[1:])]
        for k, w in enumerate(walls):
            F = resample(w, step)
            # (the tangent and the normal at each sample, turned uphill)
            N = []
            for i, p in enumerate(F):
                a, b = F[max(0, i - 1)], F[min(len(F) - 1, i + 1)]
                L = math.dist(a, b) or 1; N.append(((b[1] - a[1]) / L, -(b[0] - a[0]) / L))      # (the left: x east, z south)
            if uphill == "slope":
                up = sum(S(p[0] + n[0] * 2, p[1] + n[1] * 2) - S(p[0] - n[0] * 2, p[1] - n[1] * 2) for p, n in zip(F, N))
                if up < 0: N = [(-n[0], -n[1]) for n in N]
            depth = []
            for p, n in zip(F, N):
                t = min([h for a, b, j in segs if j != k for h in [_seg_hit(p, n, a, b)] if h is not None] + [dmax + 1])
                if t > dmax:            # (no wall behind within reach: dflt; on the slope, only as far as it keeps rising)
                    t = dflt
                    if uphill == "slope":
                        for s in (1.0, 2.0, 3.0):
                            if S(p[0] + n[0] * s, p[1] + n[1] * s) < S(p[0] + n[0] * (s - 1), p[1] + n[1] * (s - 1)) + .05: t = max(dmin, s - 1); break
                depth.append(max(dmin, t))
            # (a lone long reach between short ones -- a ray slipping past a wall's end -- cut to its neighbours')
            depth = [min(depth[i], max(depth[max(0, i - 1)], depth[min(len(depth) - 1, i + 1)])) if len(depth) > 2 else depth[i] for i in range(len(depth))]
            B = [(p[0] + n[0] * d, p[1] + n[1] * d) for p, n, d in zip(F, N, depth)]
            # (an outline that crosses itself -- a back edge folding at a bend, a reach jumping -- tried again with the
            #  reaches evened out, then at the least of them, then shallower: the engine fills only a simple outline)
            for fix in ("smooth", "min", "short", "shorter"):
                if _simple(simplify(F, tol) + simplify(B, tol)[::-1]): break
                if fix == "smooth": depth = [min(depth[max(0, i - 2):i + 3]) for i in range(len(depth))]
                else: depth = [min(min(depth), {"min": 99, "short": 1.5, "shorter": .8}[fix])] * len(depth)
                B = [(p[0] + n[0] * d, p[1] + n[1] * d) for p, n, d in zip(F, N, depth)]
            else:
                continue                                     # (a wall bent too tight for any step: left out)
            cross = []
            for i, p in enumerate(F[:-1]):
                dv = (F[i + 1][0] - p[0], F[i + 1][1] - p[1])
                if any((h := _seg_hit(p, dv, a, b)) is not None and h <= 1.0 for a, b in wsegs): cross.append(i)
            self.steps.append({"front": F, "N": N, "depth": depth, "back": B, "wall": k, "src": wsrc[k], "cross": cross,
                               "top": sum(S(*b) for b in B) / len(B)})
        self.stair_w, self.rise, self.run, self.tol = stair_w, rise, run, tol
        for s in self.steps: s["pts"] = self._poly(s, None)
        self._index()
        self.keep = keep
        if uphill == "osm": self._solve(rise0, anchor, top_down=top_down, sink=sink)
        if not defer: self.finish()

    def finish(self, ground=None):
        """the tops held over the ground (the caller may first have let the ground down under the steps), the stairs"""
        if ground: self.ground = ground
        ground, keep = self.ground, self.keep
        for s in self.steps:
            # (never under the ground drawn beneath it: the step stands on the ground, the ground does not come up through it)
            F, B = s["front"], s["back"]
            s["top"] = max(s["top"], max(ground(*q) for q in F + B + [((f[0] + b[0]) / 2, (f[1] + b[1]) / 2) for f, b in zip(F, B)]) + .08)
        if keep: self.steps = [s for s in self.steps if keep(s["front"], s["top"])]
        self._index()
        for s in self.steps: self._stair(s)
        for s in self.steps: s["pts"] = self._poly(s, s.get("stair"))
        self._index()
        # (checked again on the final outlines -- the notched and the unsimplified fronts -- and dropped where they fail)
        for _ in range(3):
            bad = [s for s in self.steps if s.get("stair") and not self._fits(s, s["stair"])]
            for s in bad: s["stair"] = None; s["pts"] = self._poly(s, None)
            self._index()
            if not bad: break

    def _solve(self, rise0, anchor, iters=300, top_down=False, sink=None):
        """the tops from the chains: what stands in front of each wall (by its samples' majority), then relaxed"""
        S = self.S
        fronts = []
        for s in self.steps:
            votes = {}
            for p, n in zip(s["front"], s["N"]):
                for dd in (.5,):
                    q = (p[0] - n[0] * dd, p[1] - n[1] * dd)
                    cands = [t for t in self.steps if t is not s and t["box"][0] <= q[0] <= t["box"][2] and t["box"][1] <= q[1] <= t["box"][3] and _inside(q, t["pts"])]
                    if cands: break
                q = (p[0] - n[0] * .5, p[1] - n[1] * .5)
                j = min(cands, key=lambda t: min(math.dist(q, b) for b in t["back"])) if cands else None
                key = id(j) if j else None
                votes[key] = votes.get(key, 0) + 1
                if not j: s.setdefault("gq", []).append(q)
            best = max(votes, key=votes.get)
            r = rise0(s["front"][len(s["front"]) // 2]) if callable(rise0) else rise0
            s["r0"] = r
            s["in_front"] = next((t for t in self.steps if id(t) == best), None)
            s["S"] = sum(S(*q) for q in s["front"] + s["back"]) / (len(s["front"]) + len(s["back"]))
            s["g_front"] = (sum(self.ground(*q) for q in s["gq"]) / len(s["gq"])) if best is None and s.get("gq") else None
        behind = {id(s): [t for t in self.steps if t.get("in_front") is s] for s in self.steps}
        for s in self.steps: s["top"] = s["S"]
        # (the pieces of one wall, cut at its corners, held level with each other: a short return of a long terrace is
        #  that terrace, not a stack of its own)
        bysrc = {}
        for s in self.steps: bysrc.setdefault(s["src"][0], []).append(s)
        sib = {id(s): [t for t in bysrc[s["src"][0]] if t is not s and abs(t["src"][1] - s["src"][1]) == 1 and abs(t["S"] - s["S"]) < 3] for s in self.steps}
        flen = {id(s): sum(math.dist(a, b) for a, b in zip(s["front"], s["front"][1:])) for s in self.steps}
        # (`top_down`: each stack hangs from its TOP step, held to the slope behind it, the others a fixed rise under
        #  the one behind -- the ground below the lowest wall takes up the difference, as on a real flight of terraces)
        for _ in range(iters):
            for s in self.steps:
                a = (1.0 if not behind[id(s)] and (flen[id(s)] >= 8 or not sib[id(s)]) else anchor * .15) if top_down else anchor
                num, den = a * s["S"], a
                for t in sib[id(s)]: num += 2 * t["top"]; den += 2
                f = s["in_front"]
                if f is not None: num += f["top"] + s["r0"]; den += 1
                elif s["g_front"] is not None and not top_down: num += s["g_front"] + s["r0"]; den += 1
                for t in behind[id(s)]: num += t["top"] - t["r0"]; den += 1
                s["top"] = num / den
                if sink is not None: s["top"] = max(s["top"], s["S"] - sink)     # (no deeper than `sink` into the slope: where it is gentler than the rises, the rises shrink)

    def _poly(self, s, st):
        F, B = s["front"], s["back"]
        if st is None:
            front = F
        else:
            i, Lin, hw = st["i"], st["Lin"], self.stair_w / 2 + .05
            p, n = F[i], s["N"][i]; tx, tz = n[1], -n[0]       # (along the wall)
            a = (p[0] - tx * hw, p[1] - tz * hw); b = (p[0] + tx * hw, p[1] + tz * hw)
            # (the wall's samples before and after the slot, in their order along it; the slot cut back Lin into the step)
            proj = lambda q: (q[0] - p[0]) * tx + (q[1] - p[1]) * tz
            if proj(F[0]) > proj(F[-1]): a, b = b, a
            k0 = min(range(len(F)), key=lambda j: math.dist(F[j], p))
            pre = [q for q in F[:k0] if abs(proj(q)) > hw + .05]; post = [q for q in F[k0 + 1:] if abs(proj(q)) > hw + .05]
            pre, post = simplify(pre + [a], self.tol)[:-1] if pre else [], simplify([b] + post, self.tol)[1:] if post else []
            front = pre + [a, (a[0] + n[0] * Lin, a[1] + n[1] * Lin), (b[0] + n[0] * Lin, b[1] + n[1] * Lin), b] + post
        fr = simplify(front, self.tol) if st is None else front
        back = simplify(B, self.tol)
        return [tuple(map(r4, q)) for q in fr + back[::-1]]

    def _index(self):
        for s in self.steps:
            xs = [p[0] for p in s["pts"]]; zs = [p[1] for p in s["pts"]]
            s["box"] = (min(xs), min(zs), max(xs), max(zs))

    def level(self, x, z, but=None):
        best = None
        for s in self.steps:
            if s is but: continue
            x0, z0, x1, z1 = s["box"]
            if x0 <= x <= x1 and z0 <= z <= z1 and (best is None or s["top"] > best) and _inside((x, z), s["pts"]): best = s["top"]
        return best if best is not None else self.ground(x, z)

    def _stair(self, s):
        """a steep flight cut into the step's front where it fits: nothing of the other steps (nor the ground) over its
        treads, the level in front of its foot within a riser of its first (else a small landing block is set there)"""
        F, N, top, w = s["front"], s["N"], s["top"], self.stair_w
        order = sorted(s["cross"], key=lambda i: abs(i - (s["cross"][len(s["cross"]) // 2])))
        order += sorted((i for i in range(len(F)) if i not in s["cross"]), key=lambda i: (-s["depth"][i], abs(i - len(F) / 2)))
        arc = [0.0]
        for a, b in zip(F, F[1:]): arc.append(arc[-1] + math.dist(a, b))
        for i in [i for i in order if .95 < arc[i] < arc[-1] - .95][:14]:
            p, n = F[i], N[i]; tx, tz = n[1], -n[0]
            yf = self.level(p[0] - n[0] * .6, p[1] - n[1] * .6, but=s)
            d = top - yf
            if d < .45: return                                # (a step up: no stair needed)
            if d > 5.5: continue                              # (a wall over a fall)
            k = math.ceil(d / self.rise - 1e-6); L = k * self.run; rise = d / k
            room = s["depth"][i] - .7
            if room < .8: continue
            Lin = min(L, room)
            foot = (p[0] + n[0] * (Lin - L), p[1] + n[1] * (Lin - L))
            st = {"i": i, "Lin": r4(Lin), "n": k, "rise": r4(rise), "L": r4(L), "foot": (r4(foot[0]), r4(foot[1])), "dir": n, "y0": r4(yf), "y1": r4(top)}
            if not self._fits(s, st, own=False): continue
            s["stair"] = st
            return

    def _fits(self, s, st, own=True):
        """nothing over the flight's treads (another step, the ground; with `own`, its own step too -- the notch) """
        n, w, k, rise, yf = st["dir"], self.stair_w, st["n"], st["rise"], st["y0"]; tx, tz = n[1], -n[0]; foot = st["foot"]
        if own and not _simple(s["pts"]): return False         # (a notch that crosses the step's own outline)
        for kk in range(k + 1):
            for dt in (.04, .13, .22):
                t = kk * self.run + dt
                for o in (-w / 2 + .01, -w / 4, 0, w / 4, w / 2 - .01):
                    q = (foot[0] + n[0] * t + tx * o, foot[1] + n[1] * t + tz * o)
                    if self.level(*q, but=None if own else s) > yf + kk * rise + .03: return False
                    if any(x0 <= q[0] <= x1 and z0 <= q[1] <= z1 and _inside(q, a) for x0, z0, x1, z1, a in self.avoid): return False
        # (the approach: the level before the foot within a riser of it, else a block set there -- not over a fall)
        ap = [self.level(foot[0] - n[0] * a + tx * o, foot[1] - n[1] * a + tz * o, but=None if own else s) for a in (.02, .3, .6, .9, 1.2) for o in (-w / 2 - .05, -w / 4, 0, w / 4, w / 2 + .05)]
        if max(ap) > yf + .12 or min(ap) < yf - 1.6: return False
        st["pad"] = {"c": (r4(foot[0] - n[0] * .65), r4(foot[1] - n[1] * .65)), "dir": n, "w": r4(w + .3), "d": 1.3, "y0": r4(min(ap) - .3), "y1": r4(yf)} \
            if min(ap) < yf - .02 else None
        return True
