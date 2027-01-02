"""stronghold.py -- A CASTLE ON ITS HILL IN A SCREEN OF LINES (2027-01-01; castles_*.py, star_forts.py), on massing.Mass: the survey
read by its ids, the hill made from the elevation model and the wards' levels, houses told by height and manner, one finish for all.

    K = Hold("marksburg", c=(3, -5), sea=130)           # osm/marksburg.json + -dem.json; c: the survey's point at the asset's 0
    K.ward("upper ward", 3189474, 50, drop=6)           # a court (an id, points) at its level, `drop` how far the ground falls at its edge
    K.road("way up", [(x, z, y), (x, z), ...])          # a road; a point without a height takes one between its neighbours'
    K.country(...)                                         # the ground, once the wards and roads are known
    K.block("palas", 235927326, 14, "palace", 50)       # a house: its height to the eaves, its manner (STYLES), its roof
    K.drum("bergfried", (x, z), 4, 30, "tower", "battle")
    K.done("Marksburg", ...)                            # houses raised, the asset, finish, doors, index written

Wards are named from the innermost out: a point belongs to the first that holds it. Everything is in the survey's frame (x east, z south)."""
import json, math, os, random, sys
import numpy as np
from castlekit import PI, ngon, ptd, seg
from curtain import Curtain, Works, offset, simplify
from dem import DIR, Dem
from geom import area2, inside_pt
from hiproof import convex, hip
from kit import Doc, FLAT, ROUND, r4
from castlefit import FIT, Fit
from landform import Sheet, outlines, spread
from massing import Mass, blend, edges, fine, line_dist, on_path, opened, poly_dist, row, squared
from meshkit import Mesh
from osmplan import Site
from precinct import rocks

SUR = {"surround": {"head": False}}; TWO = {"tracery": {"style": "bars", "cols": 2, "rows": 2, "bar": .12}, **SUR}; SLOT = {"glass": False, **SUR}
BATTLE = ("flat", dict(breast=1.0, h=.85, step=2.1, wide=1.25))
# a manner: (a storey's height, the ground storey's windows, the others')
STYLES = {"keep": (5.4, row(.3, 2.4, 1.5, every=6, end=2.2, **SLOT), row(.85, 1.7, 1.7, every=5.2, end=2.0, **SUR)),
          "tower": (4.8, None, row(.34, 1.7, 1.5, us=[0], **SLOT)), "turret": (3.2, None, row(.5, 1.1, 1.2, us=[0], **SUR)),
          "palace": (4.7, row(1.1, 1.4, 1.8, every=3.7, end=1.5, **TWO), row(1.25, 1.1, 2.3, every=3.7, end=1.5, **TWO)),
          "house": (3.3, row(.9, 1.1, 1.3, every=3.2, end=1.2, **TWO), row(.95, 1.0, 1.45, every=3.2, end=1.2, **TWO)),
          "gothic": (5.2, row(.9, 1.7, 1.7, every=4.4, end=1.8, **SUR), row(1.3, 1.3, 2.9, ptd(.5), every=4.4, end=1.8, tracery=2, **SUR)),
          "roman": (4.8, row(.5, 2, 1.3, every=4.4, end=1.8, **SLOT), row(1.5, 1.4, 1.9, ROUND, every=4.2, end=1.7, tracery=2, **SUR)),
          "barrack": (3.7, row(1.0, 1.1, 1.8, every=3.4, end=1.5, **TWO), row(1.0, 1.0, 1.8, every=3.4, end=1.5, **TWO)), "blank": (9, None, None)}
WALLS = {"rubble": "stone/castle rubble", "ashlar": "stone/ashlar", "brick": "stone/brick monk bond", "field": "stone/field rubble", "long": "stone/rubble long", "plaster": "stone/plaster", "granite": "stone/granite"}
ROOFS = {"slate": ("roofs/slate", "slate"), "tile": ("roofs/beaver tail", "tile-red"), "pantile": ("roofs/coppi", "coppi-terracotta"), "brown": ("roofs/beaver tail", "tile-brown"), "shingle": ("roofs/beaver tail", "cedar-shingle"), "lead": ("roofs/sheet metal", "lead"), "copper": ("roofs/sheet metal", "copper"), "terrace": ("floors/flagstones", ["#bdb29a", "#aea38b", "#cbc0a8", "#958a73"])}

TREES = {"broadleaf": [("oak", 13), ("linden", 12), ("ash", 14)], "pine": [("pine", 13)], "palm": [("palm", 11), ("fanpalm", 7)], "olive": [("olive", 6)], "dry": [("pine", 9), ("olive", 5), ("acacia", 6)]}
# what the ground is covered with: pattern, palette, scale
SOILS = {"grass": ("materials/meadow", "meadow", 1), "lawn": ("materials/grass", "lawn", 3), "dry": ("materials/meadow", ["#7f8a49", "#717d40", "#8f9953", "#9c9560"], 1), "scrub": ("materials/meadow", ["#8f8c58", "#817e4d", "#9f9b66", "#aaa070"], 1), "sand": ("stone/sand", ["#cdb98f", "#bda97f", "#dcc9a1", "#a5926a"], 2), "earth": ("stone/sand", "earth", 2),
         "bare": ("materials/meadow", ["#a19a6b", "#938c5f", "#b0a97a", "#b5ab84"], 1), "worn": ("materials/meadow", ["#958d62", "#888056", "#a59d71", "#aca27a"], 1), "scree": ("stone/rock face", ["#9a947c", "#8c866f", "#aaa48c", "#7a745e"], 2.4), "ditch": ("materials/meadow", ["#74834a", "#67763f", "#849256", "#8a8a5a"], 1), "street": ("floors/sampietrini", ["#9a9184", "#8b8276", "#aaa194", "#776f64"], 2), "bed": ("stone/sand", ["#5f6b62", "#525e57", "#6f7a6e", "#444f4a"], 3)}


def blurred(A, n, axis):
    """the mean over 2 n + 1 places along an axis"""
    A = np.cumsum(np.pad(A, [(n + 1, n) if i == axis else (0, 0) for i in (0, 1)], mode="edge"), axis); m = A.shape[axis]; return (np.take(A, range(2 * n + 1, m), axis) - np.take(A, range(m - 2 * n - 1), axis)) / (2 * n + 1)


def dim(c, k): return "#" + "".join(f"{min(255, round(int(c[i:i + 2], 16) * k)):02x}" for i in (1, 3, 5))


def beyond(P, x, z):
    """how far places (numbers or arrays) lie outside the outline P, less than nothing inside it"""
    x, z = np.asarray(x, float), np.asarray(z, float); d, odd = np.full(x.shape, 1e9), np.zeros(x.shape, bool)
    for (a, b), (c, e) in zip(P, P[1:] + P[:1]):
        u, v = c - a, e - b; t = np.clip(((x - a) * u + (z - b) * v) / (u * u + v * v), 0, 1); d = np.minimum(d, np.hypot(x - a - t * u, z - b - t * v))
        if e != b: odd ^= ((b > z) != (e > z)) & (x < a + (z - b) * u / (e - b))
    return np.where(odd, -d, d)


def runs(P, keep):
    """the pieces of a closed line whose points are kept"""
    k = next((i for i, p in enumerate(P) if not keep(p)), None)
    return [P + P[:1]] if k is None else parts(P[k:] + P[:k], keep)


def parts(L, keep):
    """the pieces of an open line whose points are kept"""
    out = [[]]
    for p in L:
        if keep(p): out[-1].append(p)
        elif out[-1]: out.append([])
    return [r for r in out if r]


def fitted(r, high):
    """a storey's windows, lowered and cut where its wall is not `high` enough for them"""
    w, head = r["w"], r["head"]; rise = {"semicircular": w / 2, "pointed": w / 2 * math.sqrt(1 + 2 * head.get("spread", 0))}.get(head["profile"], head.get("rise", 0)); d = max(0, r["spr"] + rise + .3 - high); sill = max(min(.35, r["sill"]), r["sill"] - d)
    return {**r, "sill": r4(sill), "spr": r4(min(r["spr"] - r["sill"] + sill, high - .3 - rise))}


class Hold(Fit, Mass):
    flat = "terrace"      # what its flat roofs are covered with (ROOFS)
    def __init__(self, name, c=(0, 0), sea=0):
        self.name, self.c, self.sea = name, c, sea; dem = os.path.join(DIR, name + "-dem.json"); at = None
        if os.path.exists(dem): self.E = Dem(name); at = json.load(open(dem))["latlon"]
        self.S = Site(name, origin=at); self.OF = {f.id: f for f in self.S.features}; self.site, self.wards, self.roads, self.ribbons, self.G, self.alt, self.crowns = None, [], [], [], lambda x, z: 0.0, {}, []; self.fit, self.own, self.looks, self.stack = dict(FIT), {}, [], "brick"
        super().__init__(Doc(), lambda x, z: (x - c[0], z - c[1])); self.W = Works(self.D)

    def P(self, ref, tol=.3, ring=0):
        """an outline or a line: a feature's id, or the points themselves"""
        if not isinstance(ref, int): return [tuple(p) for p in ref]
        f = self.OF[ref]; return simplify([tuple(p) for p in f.rings[ring]], tol, f.closed)

    # ---- the hill
    def ward(self, name, P, level, drop=4.0, walls="all", kind="court", **k):
        """a court on a level (a number, or (x, z, y) points it goes through); `walls`: "all", or the lines (of points) a rampart retains it along, k: rampart()'s"""
        P = self.P(P, .5); f = (lambda x, z, l=level: l) if isinstance(level, (int, float)) else level if callable(level) else blend(level, 3.5)
        L = [P + P[:1]] if walls == "all" else [list(l) for l in walls]; self.wards.append(dict(name=name, P=P, y=f, drop=drop if callable(drop) else lambda x, z, d=drop: d, L=L, closed=walls == "all", kind=kind, k=k))

    def road(self, name, path, w=3.6, about=None, show=True, **k):
        """a road through (x, z[, y]) points"""
        p = [list(q) for q in path]; known = [i for i, q in enumerate(p) if len(q) > 2]; s = [0]
        for a, b in zip(p, p[1:]): s.append(s[-1] + math.dist(a[:2], b[:2]))
        for i, j in zip(known, known[1:]):
            for q in range(i + 1, j): p[q].append(p[i][2] + (p[j][2] - p[i][2]) * (s[q] - s[i]) / (s[j] - s[i]))
        p = [tuple(q) for q in p]; self.roads.append((p, w)); self.ribbons.append((name, p, w, about, k) if show else None)

    def near_road(self, p):
        """(metres from the nearest road's edge, its height there)"""
        return min(((d - w / 2, y) for path, w in self.roads for d, y in [on_path(p, path)]), default=(99, 0))

    def opened(self, line, level):
        """a court's wall line left open where a road comes through on the court's level: [(line, whether it is a whole ring)]"""
        cuts, ring, s = [], math.dist(line[0], line[-1]) < .01, 0
        for a, b in zip(line, line[1:]):
            L = math.dist(a, b)
            for path, w in self.roads:
                for p, q in zip(path, path[1:]):
                    dx, dz, ex, ez = b[0] - a[0], b[1] - a[1], q[0] - p[0], q[1] - p[1]; det = dx * ez - dz * ex
                    if abs(det) < 1e-6: continue
                    u, v = ((p[0] - a[0]) * ez - (p[1] - a[1]) * ex) / det, ((p[0] - a[0]) * dz - (p[1] - a[1]) * dx) / det
                    if 0 <= u <= 1 and 0 <= v < 1 and abs(p[2] + (q[2] - p[2]) * v - level(a[0] + dx * u, a[1] + dz * u)) < 1.6: h = (w / 2 + .3) * min(2.5, L * math.hypot(ex, ez) / abs(det)); cuts.append((s + u * L - h, s + u * L + h))
            s += L
        if not cuts: return [(line, ring)]
        cuts.sort(); ends = [b for _, b in cuts]; starts = [a for a, _ in cuts]; spans = list(zip(ends, starts[1:] + [starts[0] + s])) if ring else list(zip([0] + ends, starts + [s])); S = [0]
        for a, b in zip(line, line[1:]): S.append(S[-1] + math.dist(a, b))
        L2, S2 = (line + line[1:], S + [v + s for v in S[1:]]) if ring else (line, S)
        def at(v): i = next((i for i in range(len(S2) - 2) if v < S2[i + 1]), len(S2) - 2); t = (v - S2[i]) / (S2[i + 1] - S2[i]); return tuple(L2[i][k] + (L2[i + 1][k] - L2[i][k]) * t for k in (0, 1))
        return [([at(a)] + [p for p, v in zip(L2, S2) if a + .3 < v < b - .3] + [at(b)], False) for a, b in spans if b - a > 1]

    def union(self, p): return min((poly_dist(p, w["P"]) for w in self.wards), default=99)

    def lanes(self, P, widths=dict(residential=6, living_street=5, tertiary=6, secondary=6, primary=6, pedestrian=5, service=3.4, footway=2.4, path=2.2), clear=9.0):
        """the mapped ways inside the ring P, kept `clear` of its edge: [(line, width)] for country()'s `streets`; `widths` {highway: width}"""
        L = []
        for f in self.S.features:
            w = widths.get(f.tags.get("highway")); r = [tuple(p[:2]) for p in f.rings[0]] if w and f.rings and f.tags.get("tunnel") != "yes" else []
            r = [q[:2] for q in fine([(*p, 0) for p in simplify(r, .5, False)], 3)] if len(r) > 1 else []; out = [[]]
            for p in r:
                if inside_pt(p, P) and line_dist(p, P + P[:1]) > clear: out[-1].append(p)
                elif out[-1]: out.append([])
            L += [(simplify(l, .2, False), w) for l in out if len(l) > 3]
        return L

    def country(self, margin=60, reach=45, cell=3.0, relief=None, rock=1.15, near=3.5, trees=0, tree="broadleaf", ledge=1.6, abouts={}, seed=4, fade=1.0, fall=.3, wave=.8, moats=(), dig=False, road_side=11.0, brim=0.0, gaps=(), clear=(), sea=None, form=None, turf="grass", patch="dry", bald=.14, floor="ditch", streets=(), paved="street"):
        """the hill (landform.py: one surface, its kinds cut along outlines): each ward on its level, off its edge down by its `drop`, then within `reach` metres to the elevation model's ground over
        `sea` (or `relief(x, z)`; `form(x, z)`: the ground off the wards, all of it), down to nothing some `margin` metres off. Bare rock where steeper than `rock`, or nearer than `near` to a ward; `turf` the ground's own cover, `bald` the share of it that is `patch`, `floor` a ditch's, `streets` [(line, width)] in the wards, `paved` with (SOILS); `trees` on the slopes.
        `moats` [(outline, its floor's height[, its water's])]: a ditch round the wards, walled outside up to `brim` (None: banks of earth, the water out to them), that wall open at `gaps`, where bridges land; `clear`: lines without trees beside them; `dig`: the box's ground opened, for a ditch under the country's level;
        `sea` dict(n, o[, shelf, far, y]): open water where p . n > o, `shelf` metres off the walls, out to the site's edge; or dict(land=outline, ...): open water wherever that outline of the land is not"""
        moats = [(self.P(m), *y) for m, *y in moats]; X = [p for w in self.wards for p in w["P"]] + [p for m, *_ in moats for p in m] + [p for path, _ in self.roads for p in path]; W = self.wards; sea = sea and {"shelf": 8, "far": 64, "y": .35, "n": (0, 0), "o": 0, **sea}
        out = max(margin, sea["far"] if sea else 0) * 1.25; box = [min(p[0] for p in X) - out, min(p[1] for p in X) - out, max(p[0] for p in X) + out, max(p[1] for p in X) + out]; rim = cell + .9; bed = max(.9, cell * .7)
        size = max(box[2] - box[0], box[3] - box[1]); S = Sheet(box, cell, 4 if size < 420 or streets else 2); box = S.box; wob = lambda x, z, m=np: 1 + .12 * m.sin(x * .021 + .7) + .1 * m.sin(z * .027 - .4)
        T = relief or (lambda x, z: 0 if dig else self.E(x, z) - self.sea); sm = lambda u: max(0, min(1, u)) ** 2 * (3 - 2 * max(0, min(1, u)))
        edge = lambda x, z: margin * wob(x, z, math) - min(self.union((x, z)), *[poly_dist((x, z), m[0]) for m in moats if dig], max(0, self.near_road((x, z))[0]) * 1.4)
        off = lambda x, z, d, m=np: m.minimum(d - sea["shelf"], (beyond(sea["land"], x, z) if "land" in sea else x * sea["n"][0] + z * sea["n"][1] - sea["o"]) + 2.5 * np.sin(x * .05 + z * .03) + 1.4 * np.sin(z * .11 - x * .07))      # (metres out from the shore)
        def outside(x, z):
            if form: return form(x, z)
            p = (x, z); near = [(poly_dist(p, w["P"]), w["y"](x, z) - w["drop"](x, z)) for w in W]; d = min(near)[0]; q = [(d_ + .5) ** -4 for d_, _ in near]; y = sum(a * v for a, (_, v) in zip(q, near)) / sum(q)
            u = min(1, d / (reach(x, z) if callable(reach) else reach)); v = math.sin(x * .17 + z * .09) + .7 * math.sin(z * .23 - x * .12); t = T(x, z) if dig else min(T(x, z), max(v_ + 2 - fall * d_ for d_, v_ in near))
            return max(-99 if dig else -.6, (y + (t - y) * (1 - (1 - u) ** 2) + wave * v * min(1, d / 8)) * sm(edge(x, z) / margin / fade) - (0 if dig else .5))
        def hill(x, z):
            p = (x, z); r, yr = self.near_road(p); y = None
            if gaps and r < bed + 3.1:       # no causeway where a bridge is: the ground falls to the ditch under the gate's own floor
                y = next((m[1] for m in moats if poly_dist(p, m[0]) < rim), None) if all(not inside_pt(p, w["P"]) or min(line_dist(p, e) for e in edges(w["P"])) < rim for w in W) else None
                if y is not None: return y
            if r < bed: return yr
            for w in W:
                if inside_pt(p, w["P"]):
                    if not w["L"] or min(line_dist(p, l) for l in w["L"]) > rim: y = w["y"](x, z); return y if r > bed + 3.1 else yr + (y - yr) * (r - bed) / 3.1
                    y = max([outside(x, z)] + [o["y"](x, z) - .4 for o in W if o is not w and poly_dist(p, o["P"]) < cell * 1.5 and o["y"](x, z) < w["y"](x, z)]); return min(y, w["y"](x, z) - .3)
            y = next((m[1] for m in moats if poly_dist(p, m[0]) < (rim if brim is not None else 6)), None); ditch = y is not None
            if sea:
                f = float(off(x, z, self.union(p)))
                if f > -40: y = max(.05, min(outside(x, z) if y is None else y, sea["y"] + .1 + (-f * .42 if f < 0 else -f * .2)))
            if ditch: return y if brim is not None else min((lambda d, m: m[1] + (outside(x, z) - m[1]) * min(1, d / 6))(poly_dist(p, m[0]), m) for m in moats)
            y = outside(x, z) if y is None else y; R_ = max(road_side, bed + 2); R_ += max(0, min(26, (yr - y) * 3) + bed - R_) * sm((self.union(p) - 4) / 14) if yr > y and not dig else 0; u = (r - bed) / (R_ - bed); return y if u >= 1 else yr + (y - yr) * (sm(u) if R_ > 12 else u)      # (a road above the land has a slope of 1 in 3 at its sides, no dam)
        pits = []
        if dig:      # the world's ground is opened over the ditch alone, in five strips; beside them the sheet lies just under it
            M = [p for m in moats for p in fine([(*q, 0) for q in m[0] + m[0][:1]], 1)]; z0, z1 = min(p[1] for p in M) - rim - 1, max(p[1] for p in M) + rim + 1; q = (z1 - z0) / 5
            for k in range(5): x = [p[0] for p in M if z0 + q * k - rim - 1 < p[1] < z0 + q * (k + 1) + rim + 1]; pits.append((min(x) - rim - 1, z0 + q * k, max(x) + rim + 1, z0 + q * (k + 1)))
        open_ = lambda x, z: any(a <= x <= c and b <= z <= d for a, b, c, d in pits)
        S.heights(lambda x, z: hill(x, z) - (.06 if dig and not open_(x, z) else 0)); far = [S.inside(w["P"]) for w in W]; U = -np.maximum.reduce(far); yards, bar = {}, None
        for w, f in zip(W, far):
            f = np.minimum(f, S.far(w["L"]) - rim + 1) if w["L"] else f; f = f if bar is None else np.minimum(f, -bar); k = "lawn" if w["kind"] == "grass" else w["kind"]; yards[k] = np.maximum(yards[k], f) if k in yards else f; bar = f if bar is None else np.maximum(bar, f)
        crag = (S.up(S.steep()) - rock) * 4; crag = np.minimum(crag, U - rim - 1) if near < 1 else np.maximum(crag, near - U); dry = [S.inside(m[0]) for m in moats]; kinds = ([(paved, np.maximum.reduce([w / 2 - S.far([l]) for l, w in streets]))] if streets else []) + list(yards.items())
        for f in dry: crag = np.minimum(crag, -f - rim - 1.5)
        keep = (S.up(S.H) - .1) * 2 if not dig else np.maximum.reduce([margin * wob(S.X, S.Z) - np.minimum.reduce([U, *[-f for f in dry]]), *[np.minimum.reduce([S.X - a, c - S.X, S.Z - b, d - S.Z]) + .1 for a, b, c, d in pits]])
        if sea: out = off(S.X, S.Z, U); edge_ = sea["far"] * wob(S.X, S.Z) - U; crag = np.maximum(crag, np.minimum(out + 6, 1.5)); keep = np.where(out > -4, np.minimum(edge_, 1.6), keep); kinds.append(("bed", np.minimum(out, U)))
        R = random.Random(seed)
        for j, i in zip(*np.nonzero((crag[::S.sub, ::S.sub] > .7) & (U[::S.sub, ::S.sub] > 1))):      # (the rock in ledges)
            h = S.H[j, i]; S.H[j, i] = h + R.uniform(-.2, .3) if sea and out[j * S.sub, i * S.sub] > -7 else max(0, .45 * h + .55 * round(h / ledge) * ledge + R.uniform(-.3, .3) * ledge)
        # the hill is one piece without holes: trimmed where it comes down to the country's level, and what then hangs on nothing
        gone = keep <= 0; rand = np.zeros(gone.shape, bool); rand[[0, -1]] = True; rand[:, [0, -1]] = True; outer = spread(rand, gone); main = spread((far[0] > 0) | (U < 0), ~gone); keep = np.where(gone & ~outer, 1.6, np.where(~gone & ~main, -1.6, keep)); keep[[0, -1]] = np.minimum(keep[[0, -1]], -.1); keep[:, [0, -1]] = np.minimum(keep[:, [0, -1]], -.1)
        kinds += [("rock", crag), *[(floor, f) for f in dry]]
        # the turf is another colour for a reason: trodden along the roads, scree under the rocks, dry where it looks south
        ways = [[q[:2] for q in path] for path, _ in self.roads]; soft = lambda A, n: blurred(blurred(A, n, 0), n, 1); wave = np.sin(S.X * .043 + 1.3 * np.sin(S.Z * .029)) + np.sin(S.Z * .037 + 1.1 * np.sin(S.X * .023)); k = max(2, round(9 / S.g))
        if bald:
            if ways: kinds.append(("worn", 1.5 + .9 * wave + .5 * np.sin(S.X * .31) * np.sin(S.Z * .27) - (S.far(ways) - max(w for _, w in self.roads) / 2)))
            if (crag > 0).any(): kinds.append(("scree", (soft((crag > 0).astype(float), max(1, round(4 / S.g))) - .16) * 8))
            south = soft(-np.gradient(S.up(S.H), S.g, axis=0), k); south = south / (np.abs(south).max() or 1) + .16 * wave; kinds.append((patch, (south - np.quantile(south[U > 0], 1 - bald)) * 12))
        G = S.lay(self, "hill", kinds, turf, -keep, abouts); self.G = G; self.site = {"dig": [[r4(a - self.c[0]), r4(b - self.c[1]), r4(c - self.c[0]), r4(d - self.c[1])] for a, b, c, d in pits]} if dig else None
        flow = lambda nm, P, y, about: self.A(nm, {"type": "marker", "role": "flow", "at": [[0, r4(y), 0, 0]], "data": {"kind": "basin", "pts": [r4(c) for p in P for c in self.m(*p)]}}, about)
        if sea:
            line = outlines(np.minimum(out + 1.5, edge_), box[0], box[1], S.g)[0]; flow("sea", simplify(line, .25, True), sea["y"], "THE SEA at the walls' foot, out to the site's edge"); shore = [p for k, p in enumerate(simplify(line, .25, True)) if sea["far"] * wob(*p, math) - self.union(p) > 4]; B = []
            for a in shore:
                if min([math.dist(a, b[:2]) for b in B] + [99]) > R.uniform(3.5, 11): s = R.uniform(.5, 1.7); B.append((a[0] + R.uniform(-1, 2.5) * sea["n"][0], a[1] + R.uniform(-1, 2.5) * sea["n"][1], s))
            if B: self.add("shore rocks", rocks([(self.m(x, z)[0], G(x, z), self.m(x, z)[1], s) for x, z, s in B], seed).part(), "the rocks along the shore", "ground rock")
        for i, m in enumerate(moats):
            if len(m) > 2: flow("moat water" + (f" {i + 1}" if i else ""), m[0] if brim is not None else max((offset(m[0], k * (rim + cell), True) for k in (1, -1)), key=lambda P: abs(area2(P))), m[2], "the water of the moat" if not i else None)
        shore = (lambda x, z: off(x, z, self.union((x, z))) > -3.5) if sea else None; moats = [m[:2] for m in moats]
        for q in self.ribbons:
            if q: self.ribbon(q[0], fine(q[1], 3), q[2], .1, about=q[3], **q[4])
        foot = lambda x, z: min(G(x + a, z + b) for a in (-4, 0, 4) for b in (-4, 0, 4)) - 2
        for w in W:
            k = {"strip": rim + 1.1, "batter": .05, **w["k"]}; k["verge"] = ("ground " + ("lawn" if w["kind"] == "grass" else w["kind"]), max(.5, rim + 1.45 * cell - k["strip"]))
            for i, (l, whole) in enumerate([] if w["k"].get("bare") else [q for l in w["L"] for q in self.opened(l, w["y"])]):
                self.rampart(w["name"] + " wall" + (f" {i + 1}" if i else ""), l[:-1] if whole else l, w["y"], foot, w["P"], closed=whole, **k)
        for i, (m, ym) in enumerate(moats if brim is not None else ()):
            a, b = m[0], m[1]; L = math.dist(a, b); n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L); q = ((a[0] + b[0]) / 2 + n[0], (a[1] + b[1]) / 2 + n[1]); s = -1 if inside_pt(q, m) else 1
            into = (q[0] + n[0] * (s - 1) + n[0] * s * 9, q[1] + n[1] * (s - 1) + n[1] * s * 9); dry = lambda p: not (shore and shore(*p)); L = [r for l in opened(m, gaps, 2.6) for r in parts(l, dry) if len(r) > 1] if gaps else [m] if not shore else [r for r in runs(m, dry) if len(r) > 1]
            for j, l in enumerate(L):
                if gaps or shore: (a, b), (c, d) = l[:2]; f = .1 / math.dist((a, b), (c, d)); into = next(p for p in (((a + c) / 2 + g * (d - b) * f, (b + d) / 2 - g * (c - a) * f) for g in (1, -1)) if not inside_pt(p, m))
                self.rampart("counterscarp" + (f" {i + j + 1}" if i + j else ""), l, brim, ym - 1, into, closed=not (gaps or shore), t=.8, breast=.5, strip=2.45 * cell + 1.2, batter=.05, about="the ditch's outer wall" if not i + j else None)
        R = random.Random(seed); t = []; tries = 0
        while len(t) < trees and tries < 9999:
            tries += 1; x, z = R.uniform(box[0] + 8, box[2] - 8), R.uniform(box[1] + 8, box[3] - 8); p = (x, z)
            if not any(inside_pt(p, m) for m, _ in moats) and (dig or S.at(keep, x, z) > 0) and not (sea and off(x, z, self.union(p)) > -6) and self.union(p) > 11 and self.near_road(p)[0] > 6 and all(line_dist(p, l) > 9 for l in clear) and min([math.dist(p, q) for q in t] + [99]) > 7: t.append(p)
        kinds = TREES.get(tree, [(tree, 10)])
        for k, (sp, h) in enumerate(kinds):
            if t[k::len(kinds)]: self.trees("slope " + sp, sp, h, t[k::len(kinds)], "the trees of the slopes" if not k else None)

    def parapet(self, name, pts, h=2.0, t=.7, merlons=True, foot=None, about=None, role="rampart"):
        """a wall along (x, z, y) points, its foot in the ground, its head `h` over them, merlons on it"""
        p2 = [q[:2] for q in pts]; a, b = offset(p2, -t / 2, False), offset(p2, t / 2, False); mm = self.m; lo = foot or (lambda x, z: min(self.G(x + u, z + v) for u in (-2, 0, 2) for v in (-2, 0, 2)) - 2.5)
        M = Mesh().rings([[(mm(*c)[0], y, mm(*c)[1]) for c, y in ((l, f), (l, q[2] + h), (r, q[2] + h), (r, f))] for l, r, q in zip(a, b, pts) for f in [min(lo(*q[:2]), q[2] - .5)]])
        for i in range(len(pts) - 1 if merlons else 0):
            (x0, z0, y0), (x1, z1, y1) = pts[i], pts[i + 1]; L = math.dist((x0, z0), (x1, z1)); n = max(1, round(L / 2.1))
            for j in range(n):
                R_ = []
                for s in ((j + .2) / n, (j + .8) / n): l, r = [tuple(c[i][k] + (c[i + 1][k] - c[i][k]) * s for k in (0, 1)) for c in (a, b)]; y = y0 + (y1 - y0) * s + h; R_.append([(*mm(*l), y - .05), (*mm(*l), y + .8), (*mm(*r), y + .8), (*mm(*r), y - .05)])
                M.rings([[(x, y, z) for x, z, y in q] for q in R_])
        self.add(name, M.part(), about, role)

    def guard(self, name, h=1.2, drop=1.4, gates=(), step=3.0, out=.55, about=None, skip=lambda x, z: False, **k):
        """a parapet wherever the ground falls away beside a road, left open at `gates` [(x, z, half length)]"""
        path, w = next((q[1], q[2]) for q in self.ribbons if q and q[0] == name); P = fine(path, step); c = [q[:2] for q in P]; n = 0
        for side in (-1, 1):
            o, far = offset(c, side * (w / 2 + out), False), offset(c, side * (w / 2 + 5), False); run = []
            for q, a, f in list(zip(P, o, far)) + [(None,) * 3]:
                if q and self.G(*f) < q[2] - drop and not any(math.dist(a, g[:2]) < g[2] for g in gates) and not skip(*a): run.append((*a, q[2])); continue
                if len(run) > 2: n += 1; self.parapet(f"{name} guard {n}", run, h, about=about if n == 1 else None, **k)
                run = []

    def gate_on(self, name, at, w=7.5, l=7.0, st=(3.4,), win=None, span=2.8, high=3.8, roof=("hip", 50), **k):
        """a gate tower standing across the nearest road at a place; returns what guard() leaves open"""
        path = min((p for p, _ in self.roads), key=lambda p: on_path(at, p)[0]); i = min(range(len(path) - 1), key=lambda i: on_path(at, path[i:i + 2])[0]); a, b = path[i][:2], path[i + 1][:2]; L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        s = max(0, min(L, (at[0] - a[0]) * e[0] + (at[1] - a[1]) * e[1])); c = (a[0] + e[0] * s, a[1] + e[1] * s); p = lambda u, v: (c[0] + e[0] * u - e[1] * v, c[1] + e[1] * u + e[0] * v); q = [p(-l / 2, -w / 2), p(-l / 2, w / 2), p(l / 2, w / 2), p(l / 2, -w / 2)]
        y, yo = (on_path(p(u, 0), path)[1] for u in (-l / 2, l / 2)); low = min([self.G(*v) for v in q] + [y, yo]); self.gate(name, q, y, span, high, list(st), win or [row(.7, 1.2, 1.2, us=[0], **SUR)] * len(st), yout=yo, roof=roof, foot=min(y, yo) - low + 2, **k)
        return (*c, max(w, l) / 2 + .4)

    def level(self, P):
        """the ward's level a house stands on"""
        c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); return next((w["y"](*c) for w in self.wards if inside_pt(c, w["P"])), self.G(*c))

    # ---- houses by height and manner
    def block(self, name, P, h, style="house", roof=45, *, y=None, foot=None, t=None, role="stone", tint=None, tol=.3, about=None, square=False, n=None, fit=None, **k):
        """a house `h` high to its eaves from `y` (its ward's level); `roof`: a hip's pitch, ("gable", pitch), "battle" or "flat"; `tint` another roof's stuff (ROOFS)"""
        self.own[name] = fit or {}; P = self.P(P, tol); P = squared(P) if square else P; y = self.level(P) if y is None else y; H, low, up = STYLES[style]; n = n or max(1, round(h / H)); win = k.pop("win", None) or [low if n > 1 or not up else up] + [up] * (n - 1)
        fit = lambda r: r and ([fit(q) for q in r] if isinstance(r, list) else fitted(r, h / n)); win = [fit(r) for r in win]; k["faces"] = {i: [fit(r) for r in f] for i, f in k.get("faces", {}).items()}
        low_ = min([self.G(*p) for p in P] + [self.G(p[0] + a, p[1] + b) for p in P for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2))]) if foot is None else 0
        R = BATTLE if roof == "battle" else ("flat",) if roof == "flat" else ("hip", roof) if isinstance(roof, (int, float)) else roof
        self.house(name, P, y, [r4(h / n)] * n, win, foot=max(1.0, y - low_ + 1.2) if foot is None else foot, t=t or (1.2 if style in ("keep", "tower") else .7), roof=R, role=role, about=about, **{"over": .3, **k})
        tint = tint or (self.flat if roof in ("flat", "battle") else None)
        if tint: self.alt.setdefault(tint, []).append(f"{name} roof")

    def drum(self, name, at, r, h, style="tower", roof=58, n=14, **k):
        """a round tower about a point (or the middle of a feature, r its own when None)"""
        if isinstance(at, int): f = self.OF[at]; at, r = f.centre, r or math.sqrt(f.area / PI)
        k = {"win": None, **k}; self.block(name, ngon(at, r, n), h, style, roof, **k)

    def crown(self, *a, **k): self.crowns.append((a, k))
    def _crown(self, name, P, y, out=.55, h=.9, breast=1.0, merlon=.85, role="stone", about=None, ring=False):
        """a tower's head carried out on corbels at y: a parapet with merlons round a deck (`ring`: on the walls of a court, no deck over it)"""
        P = self.P(P); P = P if area2(P) > 0 else P[::-1]; Q = offset(P, -out, True); at = []
        for a, b in edges(P):
            L = math.dist(a, b); n = max(1, round(L / 1.1)); at += self.spots(b, a, [L * ((j + .5) / n - .5) for j in range(n)], y - h, 0) if L > .8 else []
        self.add(f"{name} corbels", Mesh().box(0, out / 2, .32, out, h * .1, h * .56).box(0, out / 4, .32, out / 2, -h * .25, h * .1).part(at=at), None, role)
        if ring: I = offset(P, .5, True); self.add(f"{name} crown", Mesh().rings([[(self.m(*p)[0], v, self.m(*p)[1]) for p, v in ((q, y - h * .45), (q, y), (i, y), (i, y - h * .45))] for q, i in zip(Q, I)], loop=True).part(cantilever=True), about, role)
        else: self.mass(f"{name} crown", Q, y - h * .45, y, about, role, cantilever=True)
        self.battlement(f"{name} parapet", Q, y - .02, breast=breast, h=merlon)

    def turrets(self, name, places, r=.7, h=2.6, cap=1.3, role="stone", about=None, n=10):
        """little turrets corbelled out of a wall: (x, z, y of the walk), a cone on each (`cap` 0: an open one)"""
        M = Mesh().lathe([(.1, -2.2), (r * .7, -1.2), (r, -.5), (r, h)] + ([(r + .12, h), (.06, h + cap)] if cap else [(r + .1, h), (r + .1, h + .25), (.06, h + .3)]), n); self.add(name, M.part(at=[[r4(self.m(x, z)[0]), r4(y), r4(self.m(x, z)[1]), 0] for x, z, y in places]), about, role)

    def cone(self, name, at, r, y, h, n=14, role="roof"):
        """a witch's hat of its own"""
        x, z = self.m(*at); self.add(name, Mesh().lathe([(r + .3, 0), (r + .3, .15), (.05, h)], n).part(at=[[r4(x), r4(y), r4(z), 0]]), None, role)

    def curtain(self, name, line, H, T=2.2, ground=None, closed=True, inside="right", **k):
        """curtain.py's wall with its walk, towers and gates, in this frame: points given to it by self.a(x, z)"""
        k.setdefault("merlon_slope", callable(ground))
        return Curtain(self.W, name, [self.m(*p) for p in self.P(line)], closed=closed, inside=inside, T=T, H=H, ground=ground if ground is not None else 0.0, **k)
    def a(self, x, z): return self.m(x, z)
    def under(self, x, z):
        """the ground's height at a place of the asset's own frame, as a curtain asks for it"""
        return self.G(x + self.c[0], z + self.c[1])

    def done(self, title, about, *, era, region, stone, walls="rubble", roof="slate", signature, plaster="plaster-white", rock=("#8f8876", "#7f7867", "#a09985", "#676152"), grass="lawn", rules=(), finish=None, moss=True, railing=None, trim=None, arms="#b08d3c", last=(), **k):
        """the houses raised, the finish written from the stuffs of the walls and roofs, the asset registered; `last`: parts built when all else stands"""
        self.fit_doors(); houses = dict(self.H); self.raise_houses(); self.H = houses; [self.dress(n, h) for n, h in houses.items()]; self.H = {}; self.W.flush()
        for a, kw in self.crowns: self._crown(*a, **kw)
        for p in self.D.parts.values():                                                                   # (a roof over a hollow outline: hiproof.py's)
            if p.get("type") == "roof" and not convex(p.get("outline", [])): q = hip([tuple(v) for v in p["outline"]], p["pitch"], p["overhang"]).part(at=p["at"]); p.clear(); p.update(q)
        for a, L in self.W.roles.items(): self.roles.setdefault({"slate": "roof", "tile": "roof"}.get(a, a), []).extend(L)
        last = [*last, *[n for n in self.D.parts if " front" in n or n.endswith((" portcullis", " verge"))]]
        r = self.roles; g = lambda *ks: [n for q in ks for n in r.get(q, [])]; self.D.first([n for k, L in r.items() if k.startswith("ground ") for n in L]); self.D.first([n for n in self.D.parts if n not in last]); rf = lambda q: dict(zip(("pattern", "palette"), ROOFS[q]))
        S = stone if isinstance(stone, list) else json.load(open(os.path.join(DIR, "../../../../assets/patterns/palettes.json")))["palettes"][stone]
        R = list(rules) + self.looks + ([{"parts": ["kind:moulding", *g("dressed")], "pattern": "stone/ashlar fine", "palette": trim}] if trim else []) + [{"parts": g("pane"), "color": "#3d5163", "accent": "#31424f", "pat": "plain"}, {"parts": g("sash") + [f"{n} tracery" for n, h in houses.items() if h["role"] in ("plaster", "ochre")], "color": "#e4dfd2", "accent": "#d3cdbf", "pat": "plain"}, {"parts": g("pot"), "color": "#8c5a44", "accent": "#774a37", "pat": "plain"}, {"parts": g("arms"), "color": arms, "accent": arms, "pat": "plain"}]
        for q, c in zip(("shutter", "shutter 2"), self.fit["shutters"] or ()): R.append({"parts": g(q), "color": c, "accent": c, "pat": "plain"})
        R += [{"parts": L, **rf(q)} for q, L in self.alt.items()] + [
            *[{"parts": g("ground " + k), "pattern": p, "palette": grass if q == "lawn" else q, "scale": v} for k, (p, q, v) in SOILS.items() if g("ground " + k)], {"parts": g("ground rock"), "pattern": "stone/rock face", "palette": rock if isinstance(rock, str) else list(rock), "scale": 2.4},
            {"parts": g("ground court", "road"), "pattern": "floors/sampietrini", "palette": ["#98907f", "#888070", "#a69e8c", "#746d5f"], "scale": 1.6, "moss": False}, {"parts": g("paving", "floor"), "pattern": "floors/flagstones", "palette": ["#a39b89", "#938b79", "#b1a996", "#7f7766"], "moss": False},
            {"parts": g("foot"), "pattern": "stone/ashlar", "palette": [dim(c, .74) for c in S], "scale": 1.7}, {"parts": g("quoin"), "pattern": "stone/ashlar fine", "palette": trim or [dim(c, 1.1) for c in S]},
            {"parts": g("roof"), **rf(roof)}, {"parts": g("lead"), "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": g("dark"), "color": "#26231f", "accent": "#1e1b18", "pat": "plain"}, {"parts": g("timber"), "pattern": "timber/boards", "palette": "oak"},
            *([{"parts": [n for n in self.D.parts if n.endswith(" crown")], "surface": "floor", **rf("lead")}] if self.flat == "lead" else []), {"parts": g("iron"), "color": "#33312e", "accent": "#252321", "pat": "plain"}, {"parts": g("gilt"), "color": "#b08d3c", "accent": "#8d6f2c", "pat": "plain"}, {"parts": g("frame"), "pattern": "timber/frame", "palette": "frame-dark"}, {"parts": g("plaster"), "pattern": "stone/plaster", "palette": plaster},
            {"parts": g("ochre"), "pattern": "stone/plaster", "palette": ["#dcb765", "#cba656", "#e8c67b", "#ad8c45"]}, {"parts": g("dressed"), "pattern": "stone/ashlar", "palette": S}, {"parts": g("brick"), "pattern": "stone/brick monk bond", "palette": "brick"}, {"pattern": WALLS[walls], "palette": S, "moss": moss}]
        src = "Plan (c) OpenStreetMap contributors, ODbL 1.0" + ("; ground from the AWS Terrain Tiles (Mapzen; SRTM and others)" if hasattr(self, "E") and g("ground grass") else "")
        self.write(self.name, title, era=era, region=region, about=f"{about} {src}. (code/tools/archgen/{os.path.basename(sys.argv[0])}, on stronghold.py)", rules=R, finish_about=finish or f"{title}: its walls, roofs and ground.", stone={"color": S[0], "accent": S[1], "pat": "ashlar" if walls == "ashlar" else "rubble"},
                   signature=signature, site=k.pop("site", self.site), railing=railing or {"type": "iron", "height": .95}, **k)
