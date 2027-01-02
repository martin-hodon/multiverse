# BRIDGES (2026-12-22): a library of bridge TYPES, each a function of its numbers, writing a complete `asm` document --
# the site (water, banks, valley), foundations, piers and abutments, the structure that spans, a deck that is WALKED with
# railings or parapets, and the land at both ends coming up to the deck so that it is reached from the ground.
#
#     from bridges import Bridge, site, banks, girder_viaduct, truss_bridge, cantilever, arch_bridge, suspension_bridge, ...
#     B = Bridge("bridges/x", "X Bridge", era="1900-today", region="Somewhere", about="...", mats={"stone": "sandstone"})
#     g = site(B, ...); girder_viaduct(B, "bridge", [-100, -60, -20, 20, 60, 100], 12.0, g); B.write()
#
# FRAME: x along the bridge, z across it (+z downstream unless an asset says), y up from the water (or the valley floor).
# Every structure stands on the site's ground (a pier's foot sunk 1.5 m into the bank or the riverbed: inside the terrain,
# or below the water's 0, which the support check counts as the ground), and what it carries is set INTO what carries it
# (5 cm), so code/js/arch/check.js `floating` finds the contact: a deck on its piers, a truss's chord in its bearing, a hanger's
# foot in the deck and its head in the cable, a cable's top in its saddle housing and its ends in the anchorage blocks, a
# stay's ends in the pylon and the deck. Bars (`bars`) are shells to the check -- held where they touch, never weighed.
# A part that really stands out over the water on one side (a bascule leaf, a shop on brackets) says `cantilever`.
#
# The TYPES (each a function at the end of this file, one call a whole bridge, documented there): viaduct_arches
# (masonry arches, straight or CURVED on plan: `masonry`, `curved_masonry` underneath), girder_viaduct (box or plate
# girders, haunched, on single / twin / wall / hollow / split piers), truss_bridge (Warren, Pratt, Howe, K, X, lattice;
# flat, Parker, bowstring and camelback chords; through -- headroom checked -- or deck; masonry, column or trestle piers),
# cantilever (balanced cantilevers and a suspended span: cantilever_unit; the Forth's forth_unit), arch_bridge (deck arch
# on spandrel columns or through / tied arch with hangers; box or truss ribs), suspension_bridge (portal towers, main
# cables -- their sag checked against the deck -- side spans, anchorages, truss or box stiffening), cable_stayed (H, A,
# inverted-Y, diamond, single pylons; harp, fan, semi-fan; one or two planes; stays checked to land on the deck),
# movable (bascule at an `open_deg`, swing at a `turn`, vertical lift at a `lift`), covered (Town lattice / Howe / Pratt
# trusses in a boarded or open house), timber_arch (Japanese arches, Kintai-kyo's) and trestle (timber bents). They
# raise ValueError on numbers that make no bridge; `clearance` checks a span's underside over the water.
# SHARED PARTS: site (water + banks from a profile, bare rock), piers (masonry with cutwaters, column, twin columns, wall,
# hollow box, split, steel trestle), abutments, decks (road, rail, foot) with kerbs, railings of several kinds and lamp posts, towers,
# cables (a `sweep` through exact saddle points), hangers, stays, truss faces in any pattern, arch curves.
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, ROOT, write_json, index_add

# (the camera views each bridge names are written to $BRIDGE_VIEWS -- a JSON file of {asset: {view: ...}} a render script
#  reads -- when that is set; nothing is written otherwise)
VIEWS_FILE = os.environ.get("BRIDGE_VIEWS")
PI = math.pi


# ================================================================ NUMBERS
def interp(pts, x):
    """piecewise-linear y at x through [(x, y), ...] sorted by x (held flat beyond the ends)"""
    if x <= pts[0][0]: return pts[0][1]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if x <= xb: return ya + (yb - ya) * (x - xa) / (xb - xa) if xb > xa else yb
    return pts[-1][1]


def arch_curve(kind, span, rise=None, n=16, **kw):
    """an arch's intrados from its left springing to its right: [(x, y), ...], x from -span/2, y from the springing.
    kind: semicircular | segmental (rise) | pointed (rise: two centres) | elliptical (rise: a semi-ellipse) | basket
    (rise: three centres, a flatter crown) | parabolic (rise) | catenary (rise)"""
    a = span / 2
    if kind == "semicircular": rise = a
    rise = rise if rise is not None else a
    out = []
    if kind in ("semicircular",):
        for k in range(n + 1):
            t = PI - PI * k / n; out.append((a * math.cos(t), a * math.sin(t)))
    elif kind == "segmental":
        R = (a * a + rise * rise) / (2 * rise); cy = rise - R; t0 = math.asin(a / R)
        for k in range(n + 1):
            t = -t0 + 2 * t0 * k / n; out.append((R * math.sin(t), cy + R * math.cos(t)))
    elif kind == "pointed":
        # two arcs of radius R about centres on the springing line, (R - a) in from each springing, meeting at the crown
        R = (rise * rise + a * a) / (2 * a)
        tmax = math.acos((R - a) / R)                 # how far the arc turns from its springing to the crown
        h = max(2, n // 2)
        for k in range(h + 1):
            t = PI - tmax * k / h
            out.append((-a + R + R * math.cos(t), R * math.sin(t)))
        out[-1] = (0.0, out[-1][1])
        for k in range(h - 1, -1, -1):
            x, y = out[k]; out.append((-x, y))
    elif kind in ("elliptical", "basket"):
        p = 1.0 if kind == "elliptical" else .7
        for k in range(n + 1):
            t = PI - PI * k / n; c = math.cos(t); s = math.sin(t)
            out.append((a * c, rise * (s ** p if kind == "basket" else s)))
    elif kind == "parabolic":
        for k in range(n + 1):
            x = -a + span * k / n; out.append((x, rise * (1 - (x / a) ** 2)))
    elif kind == "catenary":
        # y = rise - c (cosh(x/c) - 1), c found (by halving) so that y(a) = 0
        lo, hi = 1e-3, 1e6
        for _ in range(200):
            c = (lo + hi) / 2
            if c * (math.cosh(min(700.0, a / c)) - 1) > rise: lo = c
            else: hi = c
        for k in range(n + 1):
            x = -a + span * k / n; out.append((x, rise - c * (math.cosh(x / c) - 1)))
    else: raise ValueError(kind)
    return [(r4(x), r4(y)) for x, y in out]


def cable_y(x, xa, ya, xb, yb, sag):
    """a cable's height at x between its supports (xa, ya) and (xb, yb), sagging `sag` below the chord at mid-way: a
    parabola (the shape a cable takes under a deck's even weight)"""
    t = (x - xa) / (xb - xa)
    return ya + (yb - ya) * t - 4 * sag * t * (1 - t)


def P3(x, y, z): return [r4(x), r4(y), r4(z)]


def box(w, l, h, at, **kw): return {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
def at1(x, y, z, yaw=0.0): return [r4(x), r4(y), r4(z), r4(yaw)]
def bars(lines, w, h=None, kind="iron", **kw):
    return {"type": "bars", "w": r4(w), "h": r4(h if h is not None else w), "lines": [[r4(v) for v in l] for l in lines], "kind": kind, "caps": False, **kw}
def prism(points, h, at, **kw): return {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in points]}, "height": r4(h), "at": at, **kw}
def screen(outline, t, at, **kw): return {"type": "screen", "outline": [[r4(x), r4(y)] for x, y in outline], "t": r4(t), "at": at, **kw}
def sweep(path, profile, step=4.0, **kw): return {"type": "sweep", "path": [[r4(v) for v in p] for p in path], "profile": [[r4(u), r4(v)] for u, v in profile], "step": step, **kw}


def rect_profile(w, h, v0=0.0): return [[-w / 2, v0], [w / 2, v0], [w / 2, v0 + h], [-w / 2, v0 + h]]
def round_profile(r, n=8): return [[r * math.cos(2 * PI * k / n), r + r * math.sin(2 * PI * k / n) - r] for k in range(n)]


def leg_loft(stations, sides=8, n=40, **kw):
    """an upright member through `stations` [(y, x, z, half_x, half_z), ...] (y increasing): a pier or a pylon leg that
    tapers, leans and bends -- a loft of rectangles (8 points round, n large: a box section)"""
    return {"type": "loft", "axis": "y", "sides": sides, "at": [[0, 0, 0, 0]],
            "sections": [{"s": r4(y), "u": r4(x), "v": r4(z), "a": r4(a), "b": r4(b), "n": n} for y, x, z, a, b in stations], **kw}


def girder_loft(stations, sides=8, n=40, **kw):
    """a member along x through `stations` [(x, y_mid, z, half_depth, half_width), ...]: a haunched girder, an arch rib
    cut vertically, a cantilever's chord"""
    return {"type": "loft", "axis": "x", "sides": sides, "at": [[0, 0, 0, 0]],
            "sections": [{"s": r4(x), "u": r4(z), "v": r4(y), "a": r4(b), "b": r4(a), "n": n} for x, y, z, a, b in stations], **kw}


# ================================================================ THE BRIDGE BEING BUILT
# the materials a part can be: each a rule of the finish (`mats` on the Bridge overrides the palette or the whole rule)
MATS = {
    "water":    {"color": "#2f5f72", "accent": "#28546a", "pat": "plaster"},
    "ground":   {"pattern": "materials/grass", "palette": "andes-slope"},
    "rock":     {"pattern": "stone/rock face", "palette": "andes-rock"},
    "stone":    {"pattern": "stone/ashlar", "palette": "sandstone"},
    "stone2":   {"pattern": "stone/ashlar", "palette": "granite"},
    "voussoir": {"pattern": "stone/voussoirs", "palette": "sandstone"},
    "rubble":   {"pattern": "stone/rubble", "palette": "fieldstone"},
    "brick":    {"pattern": "stone/brick", "palette": "brick"},
    "concrete": {"pattern": "stone/plaster", "palette": "gg-concrete", "moss": False},
    "steel":    {"pattern": "materials/paint", "palette": "steel"},
    "steel2":   {"pattern": "materials/paint", "palette": "iron"},
    "cable":    {"pattern": "materials/paint", "palette": "iron"},
    "rail":     {"pattern": "materials/paint", "palette": "iron"},
    "road":     {"pattern": "materials/paint", "palette": "gg-asphalt"},
    "paving":   {"pattern": "floors/flagstones", "palette": "granite"},
    "walk":     {"pattern": "materials/paint", "palette": "concrete-white"},
    "timber":   {"pattern": "timber/planks", "palette": "oak"},
    "timber2":  {"pattern": "timber/wood", "palette": "larch"},
    "boards":   {"pattern": "timber/boards", "palette": "pine"},
    "roof":     {"pattern": "roofs/beaver tail", "palette": "tile-red"},
    "slate":    {"pattern": "roofs/slate", "palette": "slate"},
    "copper":   {"pattern": "roofs/sheet metal", "palette": "copper"},
    "gold":     {"pattern": "roofs/gold leaf", "palette": "gold"},
    "plaster":  {"pattern": "stone/plaster", "palette": "plaster-ochre"},
    "dark":     {"color": "#1e2226", "accent": "#16191c", "pat": "plaster"},
    "glass":    {"color": "#3c5a6a", "accent": "#2c4a5a", "pat": "plaster"},
    "lamp":     {"pattern": "materials/paint", "palette": "iron"},
    "white":    {"pattern": "materials/paint", "palette": "concrete-white"},
    "red":      {"pattern": "materials/paint", "palette": "lacquer-red"},
}
# new palettes the bridges use (added to assets/patterns/palettes.json if missing)
PALETTES = {
    "landwasser-lime": ["#7f7d78", "#6c6a65", "#58564f", "#918e87"],
    "landwasser-rock": ["#5f5e5a", "#4c4b48", "#3a3936", "#72716c"],
    "forth-red": ["#8e2f22", "#7a281d", "#a23a2a", "#5e1d15"],
    "sydney-grey": ["#8d9296", "#7b8085", "#a2a7ab", "#5e6266"],
    "bridge-grey": ["#9ea4a8", "#8a9094", "#b4b9bc", "#6a6f72"],
    "bridge-green": ["#4c6b5a", "#3f5c4c", "#5e7e6b", "#2c4136"],
    "bridge-white": ["#e8e8e4", "#d6d6d0", "#f4f4f0", "#b4b4ae"],
    "erasmus-blue": ["#7d9fbe", "#6a8cab", "#93b3cf", "#4e6e8c"],
    "brooklyn-stone": ["#a99f8c", "#968c79", "#bcb39f", "#7a7262"],
    "kwai-black": ["#2e3134", "#26292c", "#3a3d40", "#1a1c1e"],
    "garabit-red": ["#a33b2b", "#8e3224", "#b84a37", "#6e271c"],
    "kintai-wood": ["#8a6a48", "#7a5c3e", "#9c7a56", "#5a4430"],
    "kapell-wood": ["#6e4a2c", "#5e3e24", "#80583a", "#3e2a18"],
    "covered-red": ["#8a3226", "#76291f", "#9c3e30", "#561c15"],
    "charles-stone": ["#8f8370", "#7c7160", "#a39782", "#5e5548"],
    "mostar-stone": ["#d8d0bc", "#c8bfa9", "#e6dfcd", "#a8a08c"],
    "ochre-render": ["#d3a25c", "#c08f4c", "#e0b472", "#9a7038"],
    "istrian-stone": ["#e2ddd0", "#d5cfc0", "#ece8dd", "#b9b2a2"],
    "statuary-white": ["#e9e6df", "#dcd8cf", "#f3f1ec", "#bdb8ad"],
    "magere-white": ["#efeee8", "#dddcd4", "#f8f8f4", "#b8b6ac"],
    "river-green": ["#3e6a66", "#345c58", "#4c7a74", "#254440"],
    "brooklyn-tan": ["#b9a98c", "#a8987c", "#c8b99e", "#857760"],
    "akashi-grey": ["#a9bab4", "#98aaa4", "#bacac4", "#74867f"],
    "chain-grey": ["#7c8484", "#6c7474", "#8c9494", "#4c5454"],
}


class Bridge:
    """one bridge being built: its Doc, each part's MATERIAL (a key of MATS) for the finish, the views to render it from"""

    def __init__(self, name, title, era, region, about, mats=None, stone_color="#a89a82", facts=None):
        self.name, self.title, self.era, self.region, self.about = name, title, era, region, about
        self.D = Doc(); self.mat = {}; self.facts = facts or {}
        self.mats = {k: dict(v) for k, v in MATS.items()}
        for k, v in (mats or {}).items():
            if isinstance(v, str): self.mats[k] = {**self.mats.get(k, {"pattern": "materials/paint"}), "palette": v}
            else: self.mats[k] = v
        self.stone_color = stone_color
        self.views = {}
        self.ground_first = []
        self.T = None                    # (yaw, x, z): a frame every part added is placed in (frame())

    class _Frame:
        def __init__(self, B, T): self.B, self.T = B, T
        def __enter__(self): self.prev, self.B.T = self.B.T, self.T
        def __exit__(self, *a): self.B.T = self.prev

    def frame(self, x, z, yaw):
        """`with B.frame(x, z, yaw):` -- the parts added inside are built in a frame turned by yaw about (x, z): a kinked
        or curved bridge's straight pieces built by the same helpers (a part's placements turned and moved; one with
        none gets one)"""
        return Bridge._Frame(self, (yaw, x, z))

    def _placed(self, part):
        yaw, ox, oz = self.T
        c, s = math.cos(yaw), math.sin(yaw)
        if part.get("type") == "terrain": raise ValueError("terrain is built in the site's frame")
        ats = part.get("at") or [[0, 0, 0, 0]]
        out = []
        for a in ats:
            x, y, z = a[0], a[1], a[2]; w = a[3] if len(a) > 3 else 0
            out.append([r4(ox + x * c + z * s), y, r4(oz - x * s + z * c), r4(w + yaw)])
        return {**part, "at": out}
    def add(self, name, part, mat, about=None):
        # (only what is WALKED is a floor the access check asks to be reached: the tops of piers, bars, girders under the
        #  deck -- a room's headroom under the deck -- are `flatRoof`, structure, not floors; the walk still treads them)
        if not part.get("walked") and part.get("type") not in ("terrain", "marker", "flight", "roof"): part = {**part, "flatRoof": True}
        if self.T: part = self._placed(part)
        self.D.add(name, part, about); self.mat[name] = mat; return name

    def has(self, name): return name in self.D.parts

    def last(self, names):
        """build these after everything else (what rests on parts added later)"""
        for n in names: self.D.build.remove(n); self.D.build.append(n)

    def view(self, **v): self.views.update(v)

    def write(self, extra_rules=(), category="Bridges", by="bridge_assets.py", **more):
        """the definition, its finish and both in the index; `more`: further members of the definition (a `site`)"""
        D = self.D
        if self.ground_first: D.first(self.ground_first)
        path = f"assets/architecture/{self.name}.json"
        params = {"detail": 4}
        extra = {"era": self.era, "region": self.region, **more}
        if self.facts: extra["facts"] = self.facts
        D.write(path, name=self.title, about=self.about, params=params, **extra)
        # the finish: one rule a material, the parts that are it
        groups = {}
        for n, m in self.mat.items(): groups.setdefault(m, []).append(n)
        rules = list(extra_rules)
        order = ["glass", "dark", "gold", "roof", "slate", "copper", "water", "ground", "rock", "paving", "road", "walk", "boards"]
        keys = sorted(groups, key=lambda m: (order.index(m) if m in order else len(order)))
        for m in keys:
            r = {"parts": groups[m], **self.mats[m]}
            if m in ("paving", "road", "walk", "boards"): rules.append({**r, "surface": "floor"})
            rules.append(r)
        rules.append({"surface": "floor", **self.mats["paving"]})
        rules.append({**self.mats["stone"]})
        fin = {"name": self.title, "building": f"architecture/{self.name}",
               "_about": f"{self.title} (code/tools/archgen/{by}, on code/tools/archgen/bridges.py): each part's material as the generator named it.",
               "stone": {"color": self.stone_color, "accent": self.stone_color, "pat": "ashlar"}, "rules": rules}
        fname = self.name.split("/")[-1]                 # (the viewer and the game find a building's finish by its last name)
        write_json(f"assets/finishes/{fname}.json", fin)
        added = index_add((category, f"architecture/{self.name}"), ("Finishes", f"finishes/{fname}"))
        if VIEWS_FILE:                                   # (the views for a render script)
            allv = json.load(open(VIEWS_FILE)) if os.path.exists(VIEWS_FILE) else {}
            allv[self.name] = self.views
            json.dump(allv, open(VIEWS_FILE, "w"), indent=1)
        print(self.name, len(D.parts), "parts", "index", "added" if added else "unchanged")


def ensure_setup():
    """the Bridges category in assets/index.json and the palettes the bridges use (each added once, under the index lock)"""
    import fcntl
    lock_path = "/home/martin/store/apps/multiverse/temp/index.lock"
    os.makedirs(os.path.dirname(lock_path), exist_ok=True)
    with open(lock_path, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            p = os.path.join(ROOT, "assets", "index.json")
            idx = json.loads(open(p).read())
            names = [c["name"] for c in idx["categories"]]
            if "Bridges" not in names:
                i = names.index("Architecture") + 1
                idx["categories"].insert(i, {"name": "Bridges", "kind": "building", "paths": []})
                with open(p, "w") as f: json.dump(idx, f, indent=2, ensure_ascii=False); f.write("\n")
            pp = os.path.join(ROOT, "assets", "patterns", "palettes.json")
            txt = open(pp).read()
            have = json.loads(txt)["palettes"]
            new = [(k, v) for k, v in PALETTES.items() if k not in have]
            if new:
                end = txt.rstrip().rfind("}", 0, len(txt.rstrip()) - 1)   # (the palettes' closing brace)
                body = txt[:end].rstrip()
                add = "".join(f',\n  "{k}": [{", ".join(json.dumps(c) for c in v)}]' for k, v in new)
                txt = body + add + "\n " + txt[end:]
                json.loads(txt)
                with open(pp + ".new", "w") as f: f.write(txt)
                os.replace(pp + ".new", pp)                               # (never half written: others read it meanwhile)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


# ================================================================ THE SITE
def site(B, x0, x1, profile, zh, water=True, cell=None, wobble=4.0, rock=None, name="banks", about=None, z_profile=None, zc=0.0):
    """the ground from x0 to x1 and z -zh..zh: `profile` [(x, y), ...] the ground's height along the bridge (its middle
    line), the river (y < 0) under a sheet of water at 0 if `water`; the banks wander a little across (`wobble` m).
    `z_profile(x, z, y)` may change a point's height (a gorge narrowing; a curved bridge's valley, from its own
    function of x and z); `zc` moves the strip's middle across (a curved bridge's). `rock`: "all" (the ground bare rock,
    the "rock" material) or a slope (bare rock wherever the ground is steeper: a second sheet a little over the first
    there and under it elsewhere). Returns the ground's height g(x)."""
    cell = cell or max(2.0, round((x1 - x0) / 110.0))
    nx = int(math.ceil((x1 - x0) / cell)); nz = int(math.ceil(2 * zh / cell))
    g = lambda x: interp(profile, x)
    H = []
    for j in range(nz + 1):
        z = zc - zh + j * cell
        row = []
        for i in range(nx + 1):
            x = x0 + i * cell
            y = g(x + wobble * math.sin(z / 37.0 + x / 91.0))
            if z_profile: y = z_profile(x, z, y)
            if water: y = max(-2.0, y)
            row.append(y)
        H.append(row)
    sheet = lambda hs: {"type": "terrain", "origin": [r4(x0), r4(zc - zh)], "cell": r4(cell), "scale": .1, "base": -3.0, "bottom": False,
                        "heights": [" ".join(str(round(y * 10)) for y in row) for row in hs]}
    B.add(name, sheet(H), "rock" if rock == "all" else "ground",
          about or "the ground: the banks coming down to the river and up to the deck at both ends (the deck is reached from them)")
    B.ground_first.append(name)
    if isinstance(rock, (int, float)):
        def steep(j, i):
            dx = (H[j][min(i + 1, nx)] - H[j][max(i - 1, 0)]) / (cell * (min(i + 1, nx) - max(i - 1, 0)))
            dz = (H[min(j + 1, nz)][i] - H[max(j - 1, 0)][i]) / (cell * (min(j + 1, nz) - max(j - 1, 0)))
            return math.hypot(dx, dz) > rock
        R = [[H[j][i] + (.15 if steep(j, i) else -.6) for i in range(nx + 1)] for j in range(nz + 1)]
        B.add(name + " rock", sheet(R), "rock", "bare rock where the ground is steep")
        B.ground_first.append(name + " rock")
    if water:
        B.add("water", box(x1 - x0, 2 * zh, 1.0, [at1((x0 + x1) / 2, -1.0, zc)]), "water", "the river")
        B.ground_first.insert(0, "water")
    return g


def banks(xl, xr, top_l, top_r=None, bottom=-1.5, slope=.45, margin=60.0, inset=2.0, mid=None, fall=False):
    """a ground profile for `site`: land at the deck's level beyond both ends (xl, xr: the bridge's ends; top_l, top_r:
    the ground there, a little under the deck), each bank coming down from `inset` m inside the end at `slope` (rise
    over run: walkable -- the access check climbs .5 m a cell, so .45 at CELL 1) to the river's bed `bottom`; `mid`
    [(x, y), ...] adds points between (a valley's floor, an island); `fall`: the land falls away gently to .3 m at
    the margins' ends -- where the banks are quays too steep to climb from the water, the access walk (which sets out
    from the site's edge at the ground, within .5 m of 0) comes in from there"""
    top_r = top_l if top_r is None else top_r
    a = xl + inset + (top_l - bottom) / slope; b = xr - inset - (top_r - bottom) / slope
    pts = [(xl - margin, top_l), (xl + inset, top_l)]
    inner = sorted(mid or [])
    if a < b and not inner: pts += [(a, bottom), (b, bottom)]
    elif inner: pts += [(a, bottom)] + [p for p in inner if a < p[0] < b] + [(b, bottom)]
    else:
        m = (xl + xr) / 2; pts += [(m, max(bottom, top_l - slope * (m - xl - inset)))]
    pts += [(xr - inset, top_r), (xr + margin, top_r)]
    if fall:
        pts[0] = (pts[0][0], .3); pts[-1] = (pts[-1][0], .3)
        pts.insert(1, (xl - min(margin * .4, 12.0), top_l)); pts.insert(-1, (xr + min(margin * .4, 12.0), top_r))
    return pts


def gentle(pts, smax=.45, step=5.0):
    """a ground profile resampled every `step` m and RAISED where it falls faster than `smax` (rise over run), so the
    access check can climb it at CELL .5/smax; a pier whose ground is raised stands a little more buried"""
    x0, x1 = pts[0][0], pts[-1][0]
    n = int((x1 - x0) / step) + 1
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    ys = [interp(pts, x) for x in xs]
    for _ in range(2):
        for i in range(1, n): ys[i] = max(ys[i], ys[i - 1] - smax * (xs[i] - xs[i - 1]))
        for i in range(n - 2, -1, -1): ys[i] = max(ys[i], ys[i + 1] - smax * (xs[i + 1] - xs[i]))
    return [(r4(x), r4(y)) for x, y in zip(xs, ys)]


def foot(g, x, half=0.0):
    """where a pier's foot goes: 1.5 m into the lowest ground under its plan (below 0 in the river: the riverbed)"""
    return min(g(x - half), g(x), g(x + half)) - 1.5 if g else -2.0


# ================================================================ RAILINGS, LAMPS, DECKS
def railing(B, name, x0, x1, y, zs, kind="iron", h=1.1, mat=None, post=2.0, about=None, yfn=None):
    """a railing along x from x0 to x1 at deck height y (or `yfn(x)` following a profile) on each z of `zs`.
    kind: parapet (solid stone/concrete), balustrade (stone balusters under a rail), iron (posts + two rails), lattice
    (posts + rails + diagonals), mesh (a steel panel), timber (posts + rails), glass (a glass panel on posts)"""
    yy = yfn or (lambda x: y)
    L = x1 - x0
    if kind == "parapet" and yfn is None:
        B.add(name, box(L, .45, h, [at1((x0 + x1) / 2, y - .05, z) for z in zs]), mat or "stone", about); return
    n = max(1, int(round(L / post)))
    xs = [x0 + L * i / n for i in range(n + 1)]
    posts, rails = [], []
    for z in zs:
        for x in xs: posts.append([x, yy(x) - .05, z, x, yy(x) + h, z])
        for fr in ((1.0, .55) if kind != "mesh" else (1.0, .1)):
            rails += [[xs[i], yy(xs[i]) + h * fr, z, xs[i + 1], yy(xs[i + 1]) + h * fr, z] for i in range(n)] if yfn else [[x0, y + h * fr, z, x1, y + h * fr, z]]
    if kind in ("iron", "lattice", "mesh", "glass", "timber"):
        pw = {"timber": .16, "iron": .07, "lattice": .08, "mesh": .07, "glass": .07}[kind]
        B.add(name + " posts", bars(posts, pw), mat or ("timber" if kind == "timber" else "rail"), about)
        B.add(name + " rails", bars(rails, pw * (1.3 if kind == "timber" else 1.0), pw), mat or ("timber" if kind == "timber" else "rail"))
        if kind == "lattice":
            d = []
            for z in zs:
                for i in range(n):
                    a, b = xs[i], xs[i + 1]
                    d += [[a, yy(a) + .1, z, b, yy(b) + h - .1, z], [a, yy(a) + h - .1, z, b, yy(b) + .1, z]]
            B.add(name + " lattice", bars(d, .04), mat or "rail")
        if kind in ("mesh", "glass") and yfn is None:
            B.add(name + " panels", box(L, .03, h * .8, [at1((x0 + x1) / 2, y + .08, z) for z in zs]), "glass" if kind == "glass" else (mat or "rail"))
    elif kind == "balustrade":
        bl = []
        for z in zs:
            m = max(1, int(L / .32))
            for i in range(m):
                x = x0 + (i + .5) * L / m; bl.append(at1(x, yy(x), z))
        B.add(name + " balusters", {"type": "column", "radius": .09, "height": r4(h - .18), "sides": 6, "taper": .7, "at": bl}, mat or "stone", about)
        if yfn is None:
            B.add(name + " rail", box(L, .32, .18, [at1((x0 + x1) / 2, y + h - .18, z) for z in zs]), mat or "stone")
        else:
            B.add(name + " rail", sweep([[x, yy(x) + h - .18, z] for x in xs], rect_profile(.32, .18), step=2.0, ) if len(zs) == 1 else
                  {"type": "sweep", "paths": [[[r4(x), r4(yy(x) + h - .18), r4(z)] for x in xs] for z in zs], "profile": rect_profile(.32, .18), "step": 2.0}, mat or "stone")


def lamps(B, name, x0, x1, y, zs, every=30.0, h=7.0, style="post", mat="lamp", skip=()):
    """lamp posts along the deck (style post: a mast with a head; lantern: a short column with a lantern box)"""
    xs = []
    n = max(1, int((x1 - x0) / every))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        if any(a <= x <= b for a, b in skip): continue
        xs.append(x)
    pts = [at1(x, y, z) for x in xs for z in zs]
    if style == "post":
        B.add(name, {"type": "column", "radius": .1, "height": h, "sides": 6, "taper": .6, "at": pts}, mat, "lamp posts along the deck")
        B.add(name + " heads", {**box(.3, .9, .22, [at1(p[0], y + h - .1, p[2] - (.35 if p[2] > 0 else -.35)) for p in pts]), "cantilever": .6}, mat)
    else:
        B.add(name, {"type": "column", "radius": .12, "height": h, "sides": 8, "taper": .7, "at": pts}, mat, "lamp standards")
        B.add(name + " lanterns", {"type": "prism", "plan": {"sides": 6, "radius": .32}, "height": .7, "at": [at1(p[0], y + h, p[2]) for p in pts]}, "glass")
        B.add(name + " caps", {"type": "roof", "form": "hip", "width": .8, "length": .8, "pitch": 45, "overhang": .05, "at": [at1(p[0], y + h + .7, p[2]) for p in pts]}, mat)


def _deck(*a, **k): return deck(*a, **k)


def deck(B, name, x0, x1, y, width, depth=1.0, use="road", walks=0.0, rail="iron", rail_h=1.1, mat="road", lamp=None, about=None, kerb=True,
         tracks=0, track_gauge=1.435, track_mat="rail", track_z=None):
    """a deck from x0 to x1, its top at y, `width` between its railings: the slab (walked), kerbs and footways of `walks`
    m each side, railings, rails for `tracks` tracks (or tracks at `track_z`), lamp posts (lamp = every m). Returns the z of the railings."""
    B.add(name, box(x1 - x0, width + .4, depth, [at1((x0 + x1) / 2, y - depth, 0)], walked=True), mat, about)
    zr = width / 2
    if walks and kerb:
        B.add(name + " footways", box(x1 - x0, walks, .2, [at1((x0 + x1) / 2, y - .05, s * (width / 2 - walks / 2)) for s in (-1, 1)], walked=True), "walk")
    if tracks or track_z:
        tz = track_z or [(-(tracks - 1) / 2 + i) * 4.5 for i in range(tracks)]
        # (the ballast stands only 10 cm proud of the slab: a step up from a bank at the deck's level less .3 stays under .5)
        B.add(name + " ballast", box(x1 - x0, 3.2, .3, [at1((x0 + x1) / 2, y - .2, z) for z in tz], walked=True), "rubble")
        B.add(name + " rails", box(x1 - x0, .08, .16, [at1((x0 + x1) / 2, y + .08, z + s * track_gauge / 2) for z in tz for s in (-1, 1)]), track_mat)
    if rail:
        railing(B, name + " railing", x0, x1, y + (.15 if walks else 0), [zr, -zr], rail, rail_h)
    if lamp:
        lamps(B, name + " lamps", x0 + 5, x1 - 5, y + (.15 if walks else 0), [zr - .3, -zr + .3], every=lamp)
    return zr


# ================================================================ PIERS
def cutwater_plan(w, d, nose=None, back="pointed"):
    """a masonry pier's plan: `w` along the bridge (x), `d` across (z), its upstream (-z) end pointed and its downstream
    end pointed / round / square"""
    nose = nose if nose is not None else w * .8
    pts = [(-w / 2, -d / 2), (0, -d / 2 - nose), (w / 2, -d / 2)]
    if back == "pointed": pts += [(w / 2, d / 2), (0, d / 2 + nose), (-w / 2, d / 2)]
    elif back == "round": pts += [(w / 2, d / 2)] + [((w / 2) * math.cos(PI * k / 6), d / 2 + (w / 2) * math.sin(PI * k / 6)) for k in range(1, 6)] + [(-w / 2, d / 2)]
    else: pts += [(w / 2, d / 2), (-w / 2, d / 2)]
    return [(x, z) for x, z in pts][::-1]


def pier_masonry(B, name, xs, y_tops, w, d, g=None, nose=None, back="pointed", batter=0.0, mat="stone", cap=True, about=None, found=None):
    """masonry piers with cutwaters at each x of `xs`, from the ground (1.5 m into it) to y_top (a number or a list)"""
    if not isinstance(y_tops, (list, tuple)): y_tops = [y_tops] * len(xs)
    for i, (x, yt) in enumerate(zip(xs, y_tops)):
        y0 = found if found is not None else foot(g, x, w / 2)
        kw = {"batter": {"out": r4(batter)}} if batter else {}
        B.add(f"{name} {i + 1}", prism(cutwater_plan(w, d, nose, back), yt - y0, [at1(x, y0, 0)], **kw), mat,
              about if i == 0 else None)


PIER_KINDS = ("single", "twin", "wall", "hollow", "split")
PYLON_KINDS = ("H", "A", "invY", "diamond", "single")


def pier_column(B, name, x, y0, y1, kind="single", w=4.0, d=4.0, gap=0.0, taper=1.0, cap=None, mat="concrete", about=None, sides=16, round_=False):
    """a modern pier at x from y0 up to y1 (its top, under what it carries): kind single (a column, round or a box), twin
    (two columns `gap` apart across), wall (a thin wall across: d >> w), hollow (a tall tapering box with a flared head:
    tall viaducts), split (one tapering shaft that parts into two along x near the top, `gap` apart: Millau). `cap`
    (h, w, d): a cross head over it."""
    if kind not in PIER_KINDS: raise ValueError(f"{name}: pier kind {kind!r} is none of {', '.join(PIER_KINDS)}")
    H = y1 - y0 - (cap[0] if cap else 0)
    if kind == "hollow":
        # (a tall hollow box pier: rectangular, tapering -- 0.7 unless given -- with a flared head; hollow inside, which
        #  nothing outside shows)
        t = taper if taper != 1.0 else .7
        B.add(name, leg_loft([(y0, x, 0, w / 2, d / 2), (y0 + H - 2.0, x, 0, w / 2 * t, d / 2 * t), (y0 + H, x, 0, w / 2 * t * 1.15, d / 2 * t * 1.15)]), mat, about)
    elif kind == "split":
        # (one shaft parting into two along x at 3/4 of its height, `gap` apart at the top: Millau's)
        ys = y0 + H * .75; g2 = gap or w * .6
        B.add(name, leg_loft([(y0, x, 0, w / 2, d / 2), (ys + .5, x, 0, w / 2 * taper ** .75, d / 2 * taper ** .75)]), mat, about)
        for sg, nm in ((-1, " a"), (1, " b")):
            B.add(name + nm, leg_loft([(ys, x + sg * g2 / 4, 0, w / 4, d / 2 * taper ** .75), (y0 + H, x + sg * g2 / 2, 0, w / 4 * taper, d / 2 * taper)]), mat)
    elif kind in ("single", "wall"):
        if round_:
            B.add(name, {"type": "column", "radius": r4(w / 2), "height": r4(H), "sides": sides, "taper": r4(taper), "at": [at1(x, y0, 0)]}, mat, about)
        else:
            B.add(name, leg_loft([(y0, x, 0, w / 2, d / 2), (y0 + H, x, 0, w / 2 * taper, d / 2 * taper)]), mat, about)
    elif kind == "twin":
        B.add(name, leg_loft([(y0, x, -gap / 2, w / 2, d / 2), (y0 + H, x, -gap / 2, w / 2 * taper, d / 2 * taper)]), mat, about)
        B.add(name + " b", leg_loft([(y0, x, gap / 2, w / 2, d / 2), (y0 + H, x, gap / 2, w / 2 * taper, d / 2 * taper)]), mat)
    if cap:
        B.add(name + " cap", box(cap[1], cap[2], cap[0] + .05, [at1(x, y0 + H - .05, 0)]), mat)


# ================================================================ MASONRY ARCH BRIDGES
def layout(x0, spans, piers, ends=0.0):
    """from x0: an end block `ends` long, then span, pier, span, ... -- returns (springing pairs [(xa, xb)], pier
    middles, the far end x)"""
    x = x0 + ends; sp = []; pm = []
    for i, s in enumerate(spans):
        sp.append((x, x + s)); x += s
        if i < len(spans) - 1:
            pw = piers[i] if isinstance(piers, (list, tuple)) else piers
            pm.append(x + pw / 2); x += pw
    return sp, pm, x + ends


def masonry(B, name, x0, spans, piers, spring, kinds, rises, width, deck_y, found=-2.5, ends=6.0, g=None, ring=1.0, ring_mat="voussoir",
            parapet=1.1, parapet_t=.45, parapet_kind="parapet", coping=True, cutwaters=None, paving="paving", mat="stone", n=20, about=None, road_mat=None,
            spandrel_ring=True, deck_t=.25):
    """A STONE ARCH BRIDGE in one solid: an outline (`screen`) with a notch for each arch from its foundation up to its
    springing and round its intrados, the deck's line along its top -- `width` thick across, so the barrels, piers and
    spandrels are one mass, as they are built. spans [m], piers [m] (one or a list), spring (each arch's springing
    height, one or a list), kinds (arch_curve kinds, one or a list), rises (one or a list; None: semicircular), deck_y
    (a number or f(x): a humped deck), found (the foundations' depth). Over it the paving (walked) between two parapets
    that follow the deck; a ring of voussoirs proud of each face round every arch (`ring` deep); cutwaters (dict: w, nose,
    h over the springing, back) on every pier. Returns (springing pairs, pier middles, x1 the far end, crowns)."""
    sp, pm, x1 = layout(x0, spans, piers, ends)
    L = lambda v, i: v[i] if isinstance(v, (list, tuple)) else v
    dy = deck_y if callable(deck_y) else (lambda x: deck_y)
    outline = [(x0, found)]
    crowns = []
    rings = []
    for i, (xa, xb) in enumerate(sp):
        s = xb - xa; c = (xa + xb) / 2; ys = L(spring, i); kind = L(kinds, i); rise = L(rises, i)
        curve = arch_curve(kind, s, rise, n)
        outline += [(xa, found), (xa, ys)] + [(c + u, ys + v) for u, v in curve[1:-1]] + [(xb, ys), (xb, found)]
        crowns.append((c, ys + max(v for _, v in curve)))
        if ring:
            # the ring: the intrados and, `ring` out along its normal, the extrados
            ext = []
            for k, (u, v) in enumerate(curve):
                # (the normal of the curve, from its neighbours)
                ua, va = curve[max(0, k - 1)]; ub, vb = curve[min(len(curve) - 1, k + 1)]
                tx, ty = ub - ua, vb - va; ln = math.hypot(tx, ty) or 1
                nx, ny = -ty / ln, tx / ln
                if ny < 0: nx, ny = -nx, -ny
                ext.append((c + u + nx * ring, ys + v + ny * ring))
            band = [(c + u, ys + v) for u, v in curve] + ext[::-1]
            rings.append(band)
    xs = [x0 + (x1 - x0) * k / 60 for k in range(61)]
    outline += [(x1, found)] + [(x, dy(x) - deck_t) for x in xs[::-1]]
    B.add(name, screen(outline, width, [at1(0, 0, width / 2)], walked=True), mat,
          about or "the bridge in one mass of masonry: piers, barrels and spandrels, the arches as notches round their intrados")
    if ring:
        B.add(name + " voussoirs", {"type": "screen", "outline": [[r4(x), r4(y)] for x, y in rings[0]], "t": .1,
                                    "at": [at1(0, 0, width / 2 + .1), at1(0, 0, -width / 2)]}, ring_mat,
              "the arch rings, a course of voussoirs standing a hand proud of the spandrel")
        for k, band in enumerate(rings[1:]):
            B.add(f"{name} voussoirs {k + 2}", {"type": "screen", "outline": [[r4(x), r4(y)] for x, y in band], "t": .1,
                                               "at": [at1(0, 0, width / 2 + .1), at1(0, 0, -width / 2)]}, ring_mat)
    if cutwaters:
        cw = cutwaters
        for i, x in enumerate(pm):
            w = cw.get("w", L(piers, i)); nose = cw.get("nose", w * .9); h = cw.get("h", 2.0)
            ys = min(L(spring, i), L(spring, i + 1)) + h
            plan_f = [(-w / 2, 0), (w / 2, 0), (0, -nose)]                  # (upstream: -z)
            B.add(f"{name} cutwater {i + 1}", prism([(px, pz - width / 2 + .02) for px, pz in plan_f], ys - found, [at1(x, found, 0)]), mat,
                  "the cutwaters, pointed upstream, breaking the current and the ice" if i == 0 else None)
            B.add(f"{name} cutwater cap {i + 1}", {"type": "roof", "form": "hip", "width": r4(w), "length": r4(nose + .4), "pitch": 40, "overhang": .05,
                                                    "at": [at1(x, ys, -width / 2 - nose / 2 + .2)]}, cw.get("cap_mat", mat))
            back = cw.get("back", "pointed")
            if back:
                plan_b = [(-w / 2, 0), (0, nose * (.6 if back == "round" else 1)), (w / 2, 0)]
                B.add(f"{name} afterbody {i + 1}", prism([(px, pz + width / 2 - .02) for px, pz in plan_b], ys - found, [at1(x, found, 0)]), mat)
                B.add(f"{name} afterbody cap {i + 1}", {"type": "roof", "form": "hip", "width": r4(w), "length": r4(nose * .7 + .4), "pitch": 40, "overhang": .05,
                                                          "at": [at1(x, ys, width / 2 + nose * .35 - .2)]}, cw.get("cap_mat", mat))
    # the paving and the parapets, following the deck
    inner = width - 2 * parapet_t
    if paving:
        pav = [(x, dy(x) - deck_t) for x in xs] + [(x, dy(x)) for x in xs[::-1]]
        B.add(name + " paving", screen(pav, inner, [at1(0, 0, inner / 2)], walked=True), road_mat or paving, "the roadway's paving")
    if parapet:
        if parapet_kind == "parapet":
            par = [(x, dy(x) - deck_t) for x in xs] + [(x, dy(x) + parapet) for x in xs[::-1]]
            B.add(name + " parapets", screen(par, parapet_t, [at1(0, 0, width / 2), at1(0, 0, -width / 2 + parapet_t)]), mat, "the parapets")
            if coping:
                cop = [(x, dy(x) + parapet - .04) for x in xs] + [(x, dy(x) + parapet + .15) for x in xs[::-1]]
                B.add(name + " coping", screen(cop, parapet_t + .02, [at1(0, 0, width / 2 + .01), at1(0, 0, -width / 2 + parapet_t + .01)]), mat)
        else:
            kerb = [(x, dy(x) - deck_t) for x in xs] + [(x, dy(x) + .02) for x in xs[::-1]]
            B.add(name + " kerbs", screen(kerb, parapet_t, [at1(0, 0, width / 2), at1(0, 0, -width / 2 + parapet_t)]), mat, "the kerbs the railings stand on")
            railing(B, name + " railing", x0, x1, 0, [width / 2 - parapet_t / 2, -width / 2 + parapet_t / 2], parapet_kind, parapet, yfn=dy)
    return sp, pm, x1, crowns


def masonry_tower(B, name, x, y0, top, w, d, openings, head="pointed", mat="stone", about=None, cornice=None, plinth=None, spread=1.0):
    """a masonry tower (a suspension bridge's: Brooklyn's, the Chain Bridge's) at x from y0 to `top`: a block `w` across
    the bridge and `d` along it, pierced by `openings` [(z middle, width, sill, crown), ...] (the roadways through it) under
    pointed or round heads; `cornice` (h, out) at its top, `plinth` [(h, out), ...] steps at its foot"""
    ops = []
    for zc, ow, sill, crown in openings:
        spring = crown - (ow / 2 if head == "semicircular" else ow * .87)
        if head == "semicircular": spring = crown - ow / 2
        ops.append({"at": r4(w / 2 - zc), "width": r4(ow), "sill": r4(sill - y0), "springing": r4(spring - y0),
                    "head": {"profile": "pointed", "spread": spread} if head == "pointed" else {"profile": "semicircular"}})
    B.add(name, {"type": "wall", "width": r4(w), "height": r4(top - y0), "thickness": r4(d), "glass": False, "openings": ops,
                 "at": [at1(x + d / 2, y0, 0, Q)]}, mat, about)
    if cornice:
        ch, co = cornice
        B.add(name + " cornice", box(d + 2 * co, w + 2 * co, ch, [at1(x, top - ch * .4, 0)]), mat)
    if plinth:
        yy = y0
        for k, (ph, po) in enumerate(plinth):
            B.add(f"{name} plinth {k + 1}", box(d + 2 * po, w + 2 * po, ph, [at1(x, yy, 0)]), mat); yy += ph


def gate_tower(B, name, x, y, w, d, h, roof_h, gate_w=5.0, gate_h=None, head="pointed", mat="stone", roof_mat="slate", turrets=0.0, about=None, gallery=False,
               windows=2, crenels=False):
    """a gate tower over the road at x: a block `d` along the bridge, `w` across, `h` to its eaves over y, the gateway
    through it (`gate_w`, crowned at `gate_h`), a hip roof `roof_h` tall (steep: a Gothic tower's), corner turrets of
    radius `turrets` with spirelets, dark window panels on its faces"""
    gate_h = gate_h or gate_w * 1.6
    spring = gate_h - gate_w / 2 if head == "semicircular" else gate_h - gate_w * .7
    hd = {"profile": "pointed", "spread": 1.0} if head == "pointed" else {"profile": "semicircular"}
    B.add(name, {"type": "wall", "width": r4(w), "height": r4(h), "thickness": r4(d), "glass": False,
                 "openings": [{"at": r4(w / 2), "width": r4(gate_w), "sill": 0, "springing": r4(spring), "head": hd}],
                 "at": [at1(x + d / 2, y, 0, Q)]}, mat, about)
    # (a wall is centred on its placement along its length, its thickness on its local -z side: turned a quarter, its
    #  length runs across the bridge and its thickness toward -x -- so it is placed d/2 on the +x side of the middle)
    pitch = math.degrees(math.atan2(roof_h, min(w, d) / 2))
    B.add(name + " roof", {"type": "roof", "form": "hip", "width": r4(d + .4), "length": r4(w + .4), "pitch": r4(pitch), "overhang": .3,
                           "at": [at1(x, y + h, 0)]}, roof_mat)
    if windows:
        wins = []
        for k in range(windows):
            yy = y + gate_h + 2.5 + k * (h - gate_h - 4) / max(1, windows)
            wins += [at1(x + s * (d / 2 + .03), yy, 0) for s in (-1, 1)]
        B.add(name + " windows", box(.1, 1.4, 2.6, wins), "dark")
    if turrets:
        pts = [at1(x + i * (d / 2 - turrets * .3), y + h - 3.0, j * (w / 2 - turrets * .3)) for i in (-1, 1) for j in (-1, 1)]
        B.add(name + " turrets", {"type": "prism", "plan": {"sides": 8, "radius": r4(turrets)}, "height": 3.2, "at": pts}, mat)
        B.add(name + " spirelets", {"type": "pinnacle", "w": r4(turrets * 2), "h": .3, "s": r4(roof_h * .55), "sides": 8,
                                    "at": [[p[0], r4(p[1] + 3.2), p[2], 0] for p in pts]}, roof_mat)
    if crenels:
        m = []
        for i in range(-int(w / 2 / 1.6), int(w / 2 / 1.6) + 1):
            m += [at1(x + s * (d / 2 - .3), y + h, i * 1.6) for s in (-1, 1)]
        B.add(name + " merlons", box(.6, .8, 1.0, m), mat)


# ================================================================ TRUSSES
class Lines:
    """bars collected by group (chords, webs, bracing...) so many spans share a few parts; `flush` adds them"""

    def __init__(self): self.g = {}

    def add(self, group, a, b):
        if math.dist(a, b) > 1e-3: self.g.setdefault(group, []).append([*a, *b])

    def flush(self, B, name, sizes, mat, about=None, kind="iron"):
        first = True
        for grp, lines in self.g.items():
            w = sizes.get(grp, sizes.get("*", .4))
            w, h = (w if isinstance(w, (list, tuple)) else (w, w))
            B.add(f"{name} {grp}", bars(lines, w, h, kind=kind), mat, about if first else None); first = False
        self.g = {}


def truss_face(T, bot, top, pattern="pratt", grp="web", verticals=None, ends=True):
    """one plane of a truss into `T`: chords along `bot` and `top` (lists of n+1 points [x, y, z]) and the web of
    `pattern`: pratt (verticals, diagonals falling toward the middle), howe (rising toward it), warren (alternate
    diagonals, no verticals), warren-v (with verticals), x (both diagonals), k (K-panels), lattice (Town: diagonals both
    ways over two panels), n (verticals and one diagonal each, all one way), none (chords only)"""
    n = len(bot) - 1
    for i in range(n):
        T.add("chords", bot[i], bot[i + 1]); T.add("chords", top[i], top[i + 1])
    vert = verticals if verticals is not None else pattern in ("pratt", "howe", "warren-v", "x", "k", "lattice", "n")
    for i in range(0 if ends else 1, n + 1 if ends else n):
        if vert or i in (0, n): T.add(grp if 0 < i < n else "chords", bot[i], top[i])
    mid = lambda p, q: [(a + b) / 2 for a, b in zip(p, q)]
    for i in range(n):
        left = (i + .5) < n / 2
        if pattern == "pratt": T.add(grp, top[i], bot[i + 1]) if left else T.add(grp, bot[i], top[i + 1])
        elif pattern == "howe": T.add(grp, bot[i], top[i + 1]) if left else T.add(grp, top[i], bot[i + 1])
        elif pattern in ("warren", "warren-v"): T.add(grp, bot[i], top[i + 1]) if i % 2 == 0 else T.add(grp, top[i], bot[i + 1])
        elif pattern == "x": T.add(grp, bot[i], top[i + 1]); T.add(grp, top[i], bot[i + 1])
        elif pattern == "n": T.add(grp, top[i], bot[i + 1])
        elif pattern == "k":
            if left: T.add(grp, mid(bot[i + 1], top[i + 1]), top[i]); T.add(grp, mid(bot[i + 1], top[i + 1]), bot[i])
            else: T.add(grp, mid(bot[i], top[i]), top[i + 1]); T.add(grp, mid(bot[i], top[i]), bot[i + 1])
        elif pattern == "lattice":
            j = min(n, i + 2); T.add(grp, bot[i], top[j]); j = max(0, i - 1); T.add(grp, bot[i + 1], top[j]) if i >= 1 else None


def truss_span(T, x0, x1, n, yb, h, zh, pattern="pratt", through=True, inclined=True, lateral=True, cross=True, zfn=None, clear=None):
    """a span of two truss planes at z = +-zh from x0 to x1 in n panels: the bottom chord at yb, the top at yb + h(t)
    (h a number or a function of t in 0..1: Parker, camelback, bowstring), inclined end posts (the top chord starts a
    panel in) if `inclined`; floor beams across every bottom node, struts and X bracing across the top (a through truss
    with headroom) or between the bottom chords (a deck truss). Returns the nodes (bot, top) of each plane."""
    hf = h if callable(h) else (lambda t: h)
    nodes = []
    for s in (-1, 1):
        bot, top = [], []
        for i in range(n + 1):
            t = i / n; x = x0 + (x1 - x0) * t
            hh = hf(t)
            if inclined and (i == 0 or i == n): hh = 0.0
            z = s * (zfn(t, 0) if zfn else zh); zt = s * (zfn(t, hh) if zfn else zh)
            bot.append([x, yb, z]); top.append([x, yb + hh, zt])
        truss_face(T, bot, top, pattern)
        nodes.append((bot, top))
    (b0, t0), (b1, t1) = nodes
    over = HEADROOM["road"] - .5 if through and max(p[1] for p in t0) - yb > HEADROOM["road"] - .5 else .5      # (struts across the way only where one passes under them)
    if clear is not None: over = clear           # (a low span over a track: what a train needs above the bottom chord)
    high = [t0[i][1] - b0[i][1] > over for i in range(n + 1)]
    for i in range(n + 1):
        if cross: T.add("floor beams", b0[i], b1[i])
        if lateral and high[i]: T.add("bracing", t0[i], t1[i])
    if lateral:
        for i in range(n):
            if high[i] and high[i + 1]: T.add("bracing", t0[i], t1[i + 1]); T.add("bracing", t1[i], t0[i + 1])
            T.add("bracing", b0[i], b1[i + 1]); T.add("bracing", b1[i], b0[i + 1])
    return nodes


def bearings(B, name, pts, w=1.6, d=1.2, mat="steel2"):
    """bearing blocks from what carries (pt's y0) up to what is carried (y1): [(x, y0, y1, z), ...] -- set 5 cm into both"""
    groups = {}
    for x, y0, y1, z in pts: groups.setdefault(r4(y1 - y0 + .1), []).append(at1(x, y0 - .05, z))
    for k, (h, places) in enumerate(groups.items()):
        B.add(f"{name} {k + 1}" if len(groups) > 1 else name, box(w, d, h, places), mat)


HEADROOM = {"road": 5.0, "rail": 6.5, "foot": 2.6}      # (clear height over a through bridge's deck, m)


def truss_bridge(B, name, x_ends, yb, h, zh, pattern="pratt", panel=10.0, through=True, sizes=None, mat="steel", inclined=True,
                 about=None, deck=False, deck_w=None, deck_mat="road", tracks=0, walks=0.0, rail="iron", g=None, pier=None,
                 use=None):
    """A TRUSS BRIDGE of spans between the stations `x_ends` [x0, x1, ...]: each span two truss planes `zh` either side
    of the middle, `h` deep (a number, or f(t): a Parker / camelback / bowstring top chord), `pattern` (truss_face),
    about `panel` m panels; THROUGH (the deck between the trusses at the bottom chord: its headroom checked against
    HEADROOM[use] -- rail when `tracks`, road otherwise -- under the top bracing, or ValueError) or DECK (on the top
    chords). Bearings on every station at yb - .8. With `deck`: the deck itself (deck_w, walks, tracks, rail) from 6 m
    before the first station to 6 m past the last; with `pier` (dict kind masonry | column | trestle, w, d) and the
    site's ground `g`: the piers under the inner stations and abutments at both ends. Returns (deck_y, pier_top_y)."""
    hf = h if callable(h) else (lambda t: h)
    dy = yb + .45 if through else yb + hf(.5) + .45
    if through:
        need = HEADROOM[use or ("rail" if tracks else "road")]
        for i in range(len(x_ends) - 1):
            n = max(2, int(round((x_ends[i + 1] - x_ends[i] - 1.2) / panel)))
            lo = min(hf(k / n) for k in range(1, n))                    # (the inner panels: the end ones may be inclined)
            if yb + lo - .4 - dy < need:
                raise ValueError(f"{name}: a through truss {lo:.1f} m deep leaves {yb + lo - .4 - dy:.1f} m over the deck, {need} m needed")
    T = Lines()
    for i in range(len(x_ends) - 1):
        a, b = x_ends[i] + .6, x_ends[i + 1] - .6
        n = max(2, int(round((b - a) / panel)))
        truss_span(T, a, b, n, yb, h, zh, pattern, through=through, inclined=inclined)
    T.flush(B, name, sizes or {"chords": .7, "web": .4, "floor beams": .5, "bracing": .25}, mat, about)
    top_y = yb - .8
    bearings(B, name + " bearings", [(x, top_y, yb, s * zh) for x in x_ends for s in (-1, 1)])
    if pier and g is not None:
        kind = pier.get("kind", "masonry"); pw = pier.get("w", 4.0); pd = pier.get("d", 2 * zh + 3.0)
        inner = x_ends[1:-1]
        if kind == "masonry":
            pier_masonry(B, name + " pier", inner, top_y, pw, pd, g=g, nose=pier.get("nose", pw * .75), mat=pier.get("mat", "stone"))
        elif kind == "column":
            for k, x in enumerate(inner):
                pier_column(B, f"{name} pier {k + 1}", x, foot(g, x, pw), top_y + .05, "twin", w=pw, d=pw, gap=2 * zh, cap=(1.2, pw + 1.0, 2 * zh + pw),
                            mat=pier.get("mat", "concrete"))
        elif kind == "trestle":
            trestle_bents(B, name + " bents", inner, [top_y + .4] * len(inner), g, 2 * zh, posts=4, mat=pier.get("mat", "timber2"))
        else: raise ValueError(f"pier kind {kind}")
        for s, x in ((-1, x_ends[0]), (1, x_ends[-1])):
            abutment(B, f"{name} abutment {s + 2}", x + s * .6, s, top_y, pd, g=g, mat=pier.get("mat", "stone"))
    if deck:
        _deck(B, name + " deck", x_ends[0] - 6.0, x_ends[-1] + 6.0, dy, deck_w or 2 * zh - 1.0, depth=.45, walks=walks, rail=rail, tracks=tracks,
              mat=deck_mat)
    return dy, top_y


# ================================================================ GIRDERS
def box_girder(B, name, stations, width, mat="steel", about=None, flange=None, n=40):
    """a box girder along x through `stations` [(x, y_top, depth), ...]: its top at y_top (under the deck slab), `depth`
    deep there (haunched over the piers), `width` across its bottom; one loft"""
    secs = [(x, yt - d / 2, 0, d / 2, width / 2) for x, yt, d in stations]
    B.add(name, girder_loft(secs, n=n), mat, about)


def i_girders(B, name, x0, x1, y_top, depth, zs, mat="steel", flange=.6, web=.04):
    """plate girders (I) from x0 to x1 under the deck at each z of `zs`, `depth` deep"""
    L = x1 - x0; c = (x0 + x1) / 2
    B.add(name + " webs", box(L, max(web, .05), depth, [at1(c, y_top - depth, z) for z in zs]), mat)
    B.add(name + " flanges", box(L, flange, .06, [at1(c, y, z) for z in zs for y in (y_top - depth, y_top - .06)]), mat)


def abutment(B, name, x, side, y_top, width, g=None, depth=8.0, mat="stone", wings=True, about=None):
    """an abutment at the bridge's end x (side -1: the left end, its mass toward -x), its top at y_top (under the deck),
    founded 1.5 m into the bank"""
    y0 = min(foot(g, x + side * depth / 2, depth / 2) if g else -2.0, y_top - 2.5)      # (the bank may already be over the deck's underside)
    B.add(name, box(depth, width + 2.0, y_top - y0 + .05, [at1(x + side * depth / 2, y0, 0)]), mat, about)


# ================================================================ ARCHES (steel and concrete)
def arch_ribs(B, name, xa, xb, ys, rise, depth_c, depth_s, zh, kind="truss", n=24, pattern="warren-v", mat="steel", shape="parabolic",
              z_spread=0.0, sizes=None, about=None, way=None):
    """Two arch ribs from springing xa to xb at height ys, `rise` to the crown of their middle line; `depth_c` deep at the
    crown and `depth_s` at the springings (a crescent: depth_s small; Sydney's: the top chord flatter than the bottom);
    `kind` truss (two chords and a web) or box (a solid rib, a loft); ribs at z = +-zh, leaning together by `z_spread`
    (their springings that much further out: Garabit's); no bracing across the heights `way` (low, high), where the ribs pass
    the road (test/waycheck.mjs); `shape` parabolic or circular. Returns (yb, yt): the bottom and
    top chords' heights as functions of x."""
    s = xb - xa; c = (xa + xb) / 2; a = s / 2
    def mid(x):
        u = (x - c) / a
        if shape == "parabolic": return ys + rise * (1 - u * u)
        if shape == "circular":
            R = (a * a + rise * rise) / (2 * rise); return ys + rise - R + math.sqrt(max(0, R * R - (x - c) ** 2))
    def dep(x):
        u = abs((x - c) / a); return depth_c + (depth_s - depth_c) * u ** 2
    yb = lambda x: mid(x) - dep(x) / 2
    yt = lambda x: mid(x) + dep(x) / 2
    zf = lambda x, sgn: sgn * (zh + z_spread * abs((x - c) / a) ** 2)
    if kind == "truss":
        T = Lines()
        planes = []
        for sgn in (-1, 1):
            bot = [[xa + s * i / n, yb(xa + s * i / n), zf(xa + s * i / n, sgn)] for i in range(n + 1)]
            top = [[xa + s * i / n, yt(xa + s * i / n), zf(xa + s * i / n, sgn)] for i in range(n + 1)]
            truss_face(T, bot, top, pattern, grp="web")
            planes.append((bot, top))
        (b0, t0), (b1, t1) = planes
        def brace(p, q):
            if not way or max(p[1], q[1]) < way[0] or min(p[1], q[1]) > way[1]: T.add("bracing", p, q)
        for i in range(n + 1): brace(t0[i], t1[i]); brace(b0[i], b1[i])
        for i in range(n): brace(t0[i], t1[i + 1]); brace(t1[i], t0[i + 1])
        T.flush(B, name, sizes or {"chords": 1.4, "web": .8, "bracing": .5}, mat, about)
    else:
        for sgn, nm in ((-1, "a"), (1, "b")):
            secs = []
            for i in range(n + 1):
                x = xa + s * i / n; x = min(xb - .01, max(xa + .01, x)) if i in (0, n) else x
                d = dep(x); ym = mid(x)
                # the vertical section through a sloping rib is deeper than the rib by 1/cos of its slope
                dx = 1.0; sl = (mid(x + dx) - mid(x - dx)) / (2 * dx); k = math.sqrt(1 + sl * sl)
                secs.append((x, ym, zf(x, sgn), min(d * k, d * 4) / 2, sizes or 1.0))
            B.add(f"{name} {nm}", girder_loft(secs, n=40), mat, about if nm == "a" else None)
    return yb, yt


def lattice_pier(T, x, y0, y1, w0, d0, w1, d1, z=0.0, step=None, legs="legs", web="lattice", portal=None):
    """an iron LATTICE PIER into Lines `T` (Garabit's, a trestle's): four corner legs from its foot (w0 along x, d0
    across, at y0) battered in to its head (w1, d1 at y1), a ring of ties and an X of bracing on each face every `step` m
    (by default as tall as the pier is wide there); a road goes through it up to the height `portal`: nothing across it there"""
    def corners(t):
        w = w0 + (w1 - w0) * t; d = d0 + (d1 - d0) * t; y = y0 + (y1 - y0) * t
        return [[x - w / 2, y, z - d / 2], [x + w / 2, y, z - d / 2], [x + w / 2, y, z + d / 2], [x - w / 2, y, z + d / 2]]
    H = y1 - y0
    ts = [0.0]
    while ts[-1] < 1.0:
        t = ts[-1]; w = w0 + (w1 - w0) * t
        ts.append(min(1.0, t + (step or max(3.0, w)) / H))
    for k in range(4):
        T.add(legs, corners(0)[k], corners(1)[k])
    for a, b in zip(ts, ts[1:]):
        ca, cb = corners(a), corners(b)
        for k in range(4):
            low = lambda c: portal is not None and k % 2 and c[0][1] < portal      # (faces 1 and 3 stand across the way)
            if not low(ca): T.add(web, ca[k], cb[(k + 1) % 4]); T.add(web, ca[(k + 1) % 4], cb[k])
            if not low(cb): T.add(web, cb[k], cb[(k + 1) % 4])


def arc_point(R, a, cx=0.0, cz=0.0):
    """the point `a` radians round an arc of radius R that starts at (cx, cz) heading +x and bends toward +z"""
    return cx + R * math.sin(a), cz + R * (1 - math.cos(a))


def arc_s(R, x, z, cx=0.0, cz=0.0):
    """how far along that arc (m) the point (x, z) is, and how far off it (m, + outside)"""
    a = math.atan2(x - cx, cz + R - z)
    return R * a, R - math.hypot(x - cx, cz + R - z)


def curved_masonry(B, name, R, groups, span, pier, spring, deck_y, width, found=-2.5, kind="semicircular", rise=None, G=None,
                   joint_mat="stone", about=None, **kw):
    """A CURVED MASONRY VIADUCT on an arc of radius R from the origin (heading +x, bending toward +z): `groups` [n, ...]
    arches per straight run (a chord of the arc, built by `masonry` in its own frame), each `span` m with piers `pier`
    m thick; a run ends in half a pier, and a JOINT BLOCK (a pier's width, turned half way between the two runs) fills the
    wedge where two runs meet, up through paving and parapets. G(x, z): the ground (world). Returns
    [(s_mid, x, z, yaw)] of every pier's middle (s along the arc)."""
    a = 0.0; out = []
    par = kw.get("parapet", 1.1); pt = kw.get("parapet_t", .45); deck_t = kw.get("deck_t", .25)
    joints = []
    for gi, n in enumerate(groups):
        chord = n * (span + pier)
        da = 2 * math.asin(chord / (2 * R))
        x0, z0 = arc_point(R, a); x1, z1 = arc_point(R, a + da)
        xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
        yaw = math.atan2(-(z1 - z0), x1 - x0)
        c, s_ = math.cos(yaw), math.sin(yaw)
        gl = (lambda xx, xm=xm, zm=zm, c=c, s_=s_: G(xm + xx * c, zm - xx * s_)) if G else None
        with B.frame(xm, zm, yaw):
            sp, pm, _, _ = masonry(B, f"{name} {gi + 1}", -chord / 2, [span] * n, pier, spring, kind, rise, width, deck_y, found=found, ends=pier / 2,
                                   g=gl, about=about if gi == 0 else None, **kw)
        for p in pm:
            out.append((R * a + (p + chord / 2), xm + p * c, zm - p * s_, yaw))
        a += da
        if gi < len(groups) - 1: joints.append((R * a, *arc_point(R, a), -a))
    dy = deck_y if not callable(deck_y) else None
    if joints:
        top = dy if dy is not None else deck_y(0.0)
        B.add(f"{name} joints", box(pier * .9, width, top - deck_t - found + .02, [at1(x, found, z, yaw) for _, x, z, yaw in joints]), joint_mat,
              "the joints where two straight runs of the curve meet, over a pier")
        B.add(f"{name} joint paving", box(pier * .9, width - 2 * pt, deck_t, [at1(x, top - deck_t, z, yaw) for _, x, z, yaw in joints], walked=True), "paving")
        B.add(f"{name} joint parapets", box(pier * .9, pt, par + deck_t + .15, [at1(x + sg * (width / 2 - pt / 2) * math.sin(yaw), top - deck_t, z + sg * (width / 2 - pt / 2) * math.cos(yaw), yaw)
                                                                               for _, x, z, yaw in joints for sg in (-1, 1)]), joint_mat)
    return out, joints


# ================================================================ SUSPENSION
def cable(B, name, pts, r, mat="cable", about=None, chain=False):
    """a main cable (or a chain of eyebars, `chain`: a flat deep section) through `pts` [(x, y, z), ...] -- its middle
    line -- as a `sweep`; the points at the saddles exact, so the knee there is sharp"""
    prof = [[0, -r * 1.6], [r * .6, -r], [r * .6, r], [0, r * 1.6], [-r * .6, r], [-r * .6, -r]] if chain else \
        [[r4(r * math.cos(2 * PI * k / 8)), r4(r * math.sin(2 * PI * k / 8))] for k in range(8)]
    B.add(name, sweep([[x, y, z] for x, y, z in pts], prof, step=8.0, round=True), mat, about)


def cable_path(spans):
    """the points of a cable over its supports: spans [(xa, ya, xb, yb, sag, n), ...] in order -- each a parabola"""
    out = []
    for k, (xa, ya, xb, yb, sag, n) in enumerate(spans):
        for i in range(0 if k == 0 else 1, n + 1):
            x = xa + (xb - xa) * i / n
            out.append((x, cable_y(x, xa, ya, xb, yb, sag)))
    return out


def suspension(B, name, towers, tower_top, sag, deck_y, cz, anchors, side_sag=None, hanger=15.0, cable_r=.45, deck_w=None, stays=None,
               mat="steel", cable_mat="cable", hanger_mat=None, chain=False, chains=1, chain_gap=1.6, hang_side=True, about=None, band=True,
               saddle=(6.0, 3.0, 2.5), anchor_y=None, deck_depth=1.0, hanger_w=.12, saddle_mat=None, side_hangers=None, hang_to=None, stays_to=None, min_hanger=.5):
    """THE CABLES AND HANGERS of a suspension bridge: `towers` [x, x, ...] (the saddles at `tower_top`, one height or one a
    tower), each main span sagging `sag` below the line between its saddles; each cable over its saddle down the side span to its anchorage at `anchors`
    [(x, y), (x, y)] (sagging `side_sag`); a cable in each plane of `cz` [z, ...] (`chains` of them stacked `chain_gap`
    apart: the Chain Bridge's two chains a side); hangers every `hanger` m from the cable down into the deck (top at
    deck_y) where it hangs (side spans too if `hang_side`, one answer or (left, right)); `stays` (dict every, reach: Brooklyn's diagonal stays from the
    saddles); saddle housings on the towers' tops (the cables' tops set in them). The cable's lowest point must be
    `min_hanger` over the deck (ValueError). Returns cable_y(x)."""
    xl, xr = towers[0], towers[-1]
    tops = list(tower_top) if isinstance(tower_top, (list, tuple)) else [tower_top] * len(towers)
    hung = hang_side if isinstance(hang_side, tuple) else (hang_side, hang_side)
    (axl, ayl), (axr, ayr) = anchors
    if min(tops) <= deck_y: raise ValueError(f"{name}: the saddles ({min(tops)}) under the deck ({deck_y})")
    ss = side_sag if side_sag is not None else (tops[0] - (ayl + ayr) / 2) * .08
    at = list(zip(towers, tops))
    spans = [(axl, ayl, *at[0], ss)] + [(*p, *q, sag) for p, q in zip(at, at[1:])] + [(*at[-1], axr, ayr, ss)]
    low = min(cable_y(x0 + (x1 - x0) * k / 20, x0, y0, x1, y1, d) for x0, y0, x1, y1, d in spans[1:-1] for k in range(21)) - (chains - 1) * chain_gap
    if low - deck_y < min_hanger:
        raise ValueError(f"{name}: the cable's lowest point {low:.1f} is not {min_hanger} m over the deck at {deck_y} (sag {sag} from {tower_top})")
    ends = (spans[0], spans[-1])
    path = cable_path([(*c, max(10, int((xl - axl) / 12)) if c in ends else max(24, int((c[2] - c[0]) / 12))) for c in spans])
    cy = lambda x: cable_y(x, *next((c for c in spans if x <= c[2]), spans[-1]))
    planes = [(z, k) for z in cz for k in range(chains)]
    for j, (z, k) in enumerate(planes):
        dyk = -k * chain_gap
        cable(B, f"{name} {j + 1}", [(x, y + dyk, z) for x, y in path], cable_r, cable_mat,
              ("the MAIN CABLES over the saddles, down the side spans into the anchorages" if not chain else "the CHAINS of wrought-iron eyebars") if j == 0 else None, chain=chain)
    # the saddles: housings on the towers' tops round the cables (their tops inside)
    sw, sd, sh = saddle
    B.add(f"{name} saddles", box(sw, sd, sh, [at1(x, t - sh / 2 - (chains - 1) * chain_gap - .2, z) for x, t in at for z in cz]), saddle_mat or mat,
          "the cable saddles on the towers' tops")
    # hangers
    hl, bands = [], []
    lo = deck_y - .3 if hang_to is None else hang_to     # (the hangers' feet: in the deck, or in a stiffening truss's top chord)
    xs = []
    for xa, xb in zip(towers, towers[1:]):
        x = xa + hanger
        while x < xb - hanger * .5: xs.append(x); x += hanger
    if hung[0]:
        x = xl - hanger
        while x > axl + hanger * .8: xs.append(x); x -= hanger
    if hung[1]:
        x = xr + hanger
        while x < axr - hanger * .8: xs.append(x); x += hanger
    if side_hangers is not None: xs = [x for x in xs if xl <= x <= xr or side_hangers(x)]
    low_c = -(chains - 1) * chain_gap
    for x in xs:
        top = cy(x) + low_c
        if top - deck_y < 1.0: continue
        for z in cz:
            hl.append([x, lo, z, x, top, z]); bands.append(at1(x, top - cable_r * .6, z))
    if hl:
        B.add(f"{name} hangers", bars(hl, hanger_w), hanger_mat or cable_mat, "the hangers, from the cables down into the deck")
        if band and not chain: B.add(f"{name} bands", box(cable_r * 2.4, cable_r * 2.3, cable_r * 1.9, bands), cable_mat)
    if stays:
        st = []
        for x0, top0 in at:
            for sgn in (-1, 1):
                for i in range(1, stays["n"] + 1):
                    xd = x0 + sgn * i * stays["every"]
                    for z in cz: st.append([x0, top0 - 1.5, z, xd, stays_to if stays_to is not None else lo, z])
        B.add(f"{name} stays", bars(st, stays.get("w", .1)), cable_mat, "the diagonal STAYS, from the towers' tops down to the deck, fanning out")
    return cy


def anchorage(B, name, x, side, y_top, width, length, g=None, mat="concrete", about=None, batter=3.0, y0=None, housings=None):
    """an anchorage block whose front face is 4 m before x (the cables' ends), its mass reaching `length` back (toward
    `side`), its top at y_top (the deck may run over it); `housings` (zs, h, w, l): a housing on its top round each
    cable's end, h tall"""
    yb = y0 if y0 is not None else min(foot(g, x + side * length / 2, length / 2) if g else -2.0, y_top - 2.5)      # (as an abutment's)
    B.add(name, prism([(-length / 2, -width / 2), (length / 2, -width / 2), (length / 2, width / 2), (-length / 2, width / 2)], y_top - yb,
                      [at1(x + side * (length / 2 - 4.0), yb, 0)], batter={"out": r4(batter)}, flatRoof=True), mat, about)
    if housings:
        zs, h, w, l = housings
        B.add(name + " housings", box(l, w, h + .05, [at1(x + side * (l / 2 - 3.0), y_top - .05, z) for z in zs]), mat)


def portal_tower(B, name, x, y0, y1, zs, leg=(8.0, 6.0), top_leg=None, struts=(), mat="steel", about=None, xbrace=None, flutes=False, cap=None, splay=0.0, fork=None):
    """a tower of two legs (at each z of `zs`) from y0 to y1, `leg` (along, across) at the foot tapering to `top_leg`,
    portal struts between the legs [(y_from, y_to), ...] and X-bracing between them [(y_from, y_to), ...]; `splay`: the feet so much further
    out; `fork` (dx, y): each leg parted along the bridge into two, dx either side at the foot, one from y up (an
    inverted Y seen from the river: the middle tower of three)"""
    tl = top_leg or leg
    za, zb = min(zs), max(zs); mid = (za + zb) / 2
    zat = lambda z, y: z + (splay * (y1 - y) / (y1 - y0) * (1 if z > mid else -1) if splay else 0)
    for j, z in enumerate(zs):
        say = about if j == 0 else None
        if fork:
            dx, yj = fork; f = (yj - y0) / (y1 - y0); a, b = ((leg[i] + (tl[i] - leg[i]) * f) / 2 for i in (0, 1))
            for s, nm in ((-1, "a"), (1, "b")):
                B.add(f"{name} leg {j + 1} {nm}", leg_loft([(y0, x + s * dx, zat(z, y0), leg[0] / 2, leg[1] / 2), (yj, x + s * a * .5, zat(z, yj), a * .75, b)]), mat, say if s < 0 else None)
            B.add(f"{name} leg {j + 1}", leg_loft([(yj - 4.0, x, zat(z, yj - 4.0), a * 1.25, b), (y1, x, z, tl[0] / 2, tl[1] / 2)]), mat)
        else: B.add(f"{name} leg {j + 1}", leg_loft([(y0, x, zat(z, y0), leg[0] / 2, leg[1] / 2), (y1, x, z, tl[0] / 2, tl[1] / 2)]), mat, say)
    for k, (ya, yb) in enumerate(struts):
        f = (ya - y0) / (y1 - y0); w = leg[0] + (tl[0] - leg[0]) * f
        if fork and ya < fork[1]: w += 2.4 * fork[0] * (fork[1] - ya) / (fork[1] - y0)      # (between parted legs: as wide as they stand)
        B.add(f"{name} strut {k + 1}", box(w * .8, zat(zb, yb) - zat(za, yb), yb - ya, [at1(x, ya, mid)]), mat)
    if xbrace:
        L = []
        for ya, yb in xbrace: L += [[x, ya, zat(za, ya), x, yb, zat(zb, yb)], [x, ya, zat(zb, ya), x, yb, zat(za, yb)]]
        B.add(f"{name} bracing", bars(L, 1.2), mat)
    if cap: B.add(f"{name} caps", box(cap[0], cap[1], cap[2], [at1(x, y1, z) for z in zs]), mat)


# ================================================================ CABLE-STAYED
PYLONS = {   # the legs' way across, [(height, z), ...]: height -1 at the foot, 0 at the deck, 1 at the top, z as a share of zl; `mast`: one shaft from there up; `beams` at these heights
    "Y":  {"legs": [(-1, .72), (0, 1), (.5, 0)], "mast": .5},        # (an inverted Y drawn in again under the deck)
    "A2": {"legs": [(-1, .78), (0, 1), (1, .1)], "beams": [.62]},    # (an A standing on a narrower foot, its legs tied high up)
    "H2": {"legs": [(-1, .8), (0, 1), (.5, .62), (1, .6)], "beams": [.5]},   # (an H whose legs lean in up to the cross beam and stand upright over it)
    "V":  {"legs": [(-1, .97), (0, 1), (1, 1.4)], "beams": []},      # (two masts leaning apart, nothing between them)
}


def shaped_pylon(B, name, x, y0, y_deck, top, shape, zl, leg, top_leg, mat, about, under=1.0, spread=.4):
    """a pylon of the outline `shape` (PYLONS); `under`: how far under the road the deck's cross beam lies; the stays
    spread over this share of its height"""
    at_ = lambda h: y_deck + h * (top - y_deck if h > 0 else y_deck - y0)
    mast = shape.get("mast"); last = mast or 1
    size = lambda h, i: (leg[i] + (top_leg[i] - leg[i]) * (at_(h) - y0) / (top - y0)) / 2
    L = [(at_(h), max(z * zl, size(h, 1) * .9)) for h, z in shape["legs"]]
    for s in (-1, 1):
        B.add(f"{name} leg {'a' if s < 0 else 'b'}", leg_loft([(y, x, s * z, size(h, 0), size(h, 1)) for (y, z), (h, _) in zip(L, shape["legs"])]), mat, about if s < 0 else None)
    if mast: B.add(f"{name} mast", leg_loft([(at_(mast) - 8.0, x, 0, size(mast, 0) * 1.05, size(mast, 1) * 2.0), (top, x, 0, top_leg[0] / 2, top_leg[1] / 2)]), mat)
    for k, y in enumerate([y_deck - under - 4.0] + [at_(h) for h in shape.get("beams", [])]):
        B.add(f"{name} beam {k + 1}", box(leg[0] * .8, 2 * interp(L, y), 4.0, [at1(x, y, 0)]), mat)
    def anchor(t, s):
        y = top - 4.0 - (1 - t) * (top - y_deck) * spread
        return (x, y, s * (interp(L, y) if y < at_(last) - 8.0 or not mast else .4))
    return anchor


def pylon(B, name, x, y0, y_deck, top, kind="H", zl=12.0, leg=(5.0, 4.0), top_leg=(3.0, 2.5), mat="concrete", about=None, under=1.0):
    """a cable-stayed bridge's pylon at x from y0 (its foot) to `top`, the deck passing at y_deck: kind H (two upright
    legs at +-zl, cross beams under the deck and at the top), A (legs meeting at the top), invY (an A to a little over
    the deck, one mast above), diamond (out below the deck, in above it and meeting at the top), single (one mast on
    the middle line). Returns the stays' anchorage line
    f(t) -> (x, y, z) for z sign s (t 0 low, 1 high) as a function anchor(t, s). Or one of PYLONS, or an outline of its
    own in that form."""
    if isinstance(kind, dict) or kind in PYLONS:
        return shaped_pylon(B, name, x, y0, y_deck, top, kind if isinstance(kind, dict) else PYLONS[kind], zl, leg, top_leg, mat, about, under)
    if kind == "H":
        for s in (-1, 1):
            B.add(f"{name} leg {'a' if s < 0 else 'b'}", leg_loft([(y0, x, s * zl, leg[0] / 2, leg[1] / 2), (top, x, s * zl, top_leg[0] / 2, top_leg[1] / 2)]), mat, about if s < 0 else None)
        B.add(f"{name} deck beam", box(leg[0] * .9, 2 * zl, 4.0, [at1(x, y_deck - 4.0 - under, 0)]), mat)
        B.add(f"{name} top beam", box(top_leg[0] * .9, 2 * zl, 4.0, [at1(x, top - 12.0, 0)]), mat)
        return lambda t, s: (x, top - 10.0 - (1 - t) * (top - y_deck) * .35, s * zl)
    if kind in ("A", "invY"):
        apex = top if kind == "A" else y_deck + (top - y_deck) * .25
        for s in (-1, 1):
            B.add(f"{name} leg {'a' if s < 0 else 'b'}", leg_loft([(y0, x, s * zl, leg[0] / 2, leg[1] / 2), (y_deck, x, s * zl * .9, leg[0] / 2 * .9, leg[1] / 2 * .9),
                                                                    (apex, x, s * top_leg[1] / 2, top_leg[0] / 2, top_leg[1] / 2)]), mat, about if s < 0 else None)
        B.add(f"{name} deck beam", box(leg[0] * .9, 2 * zl, 4.0, [at1(x, y_deck - 4.0 - under, 0)]), mat)
        if kind == "invY":
            B.add(f"{name} mast", leg_loft([(apex - 6.0, x, 0, top_leg[0] / 2 * 1.1, top_leg[1] * 1.1), (top, x, 0, top_leg[0] / 2, top_leg[1] / 2)]), mat)
            return lambda t, s: (x, top - 4.0 - (1 - t) * (top - apex) * .5, s * .4)
        return lambda t, s: (x, top - 4.0 - (1 - t) * (top - y_deck) * .3, s * top_leg[1] / 2 * (1 + (1 - t) * .8))
    if kind == "diamond":
        # (the legs come in from a narrow foot, out to +-zl just under the deck, and in again to meet at the top)
        zf = max(top_leg[1], zl * .35)
        for s in (-1, 1):
            B.add(f"{name} leg {'a' if s < 0 else 'b'}", leg_loft([(y0, x, s * zf, leg[0] / 2, leg[1] / 2), (y_deck - 6.0, x, s * zl, leg[0] / 2, leg[1] / 2),
                                                                    (top, x, s * top_leg[1] / 2, top_leg[0] / 2, top_leg[1] / 2)]), mat, about if s < 0 else None)
        B.add(f"{name} deck beam", box(leg[0] * .9, 2 * zl, 4.0, [at1(x, y_deck - 6.0, 0)]), mat)
        return lambda t, s: (x, top - 4.0 - (1 - t) * (top - y_deck) * .3, s * (top_leg[1] / 2 + (1 - t) * (zl - top_leg[1] / 2) * .3))
    if kind == "single":
        B.add(f"{name} mast", leg_loft([(y0, x, 0, leg[0] / 2, leg[1] / 2), (top, x, 0, top_leg[0] / 2, top_leg[1] / 2)]), mat, about)
        return lambda t, s: (x, top - 4.0 - (1 - t) * (top - y_deck) * .4, s * .3)
    raise ValueError(kind)


def stays(B, name, anchor, x0, xs, deck_y, zs_deck, arrangement="semi-fan", mat="cable", w=.18, about=None, deck=None):
    """stays from a pylon's anchorage line `anchor(t, s)` to the deck at each x of `xs` (from the pylon at x0 outward
    both ways), into the deck at z of `zs_deck` (one per side, s = sign); arrangement harp (the anchorages spread up the
    whole line, parallel stays), fan (all at the top), semi-fan (spread over its upper part). `deck` (x0, x1): the deck's
    ends, every stay's foot checked to land between them (ValueError)."""
    if deck is not None:
        off = [x for x in xs if not deck[0] < x < deck[1]]
        if off: raise ValueError(f"{name}: stays land off the deck ({deck[0]:.1f}..{deck[1]:.1f}) at x {', '.join(f'{x:.1f}' for x in off)}")
    L = []
    n = len(xs)
    for i, xd in enumerate(xs):
        d = abs(xd - x0); far = max(abs(v - x0) for v in xs)
        t = d / far
        if arrangement == "fan": t = 1.0
        elif arrangement == "semi-fan": t = .35 + .65 * t
        for zd in zs_deck:
            s = 1 if zd >= 0 else -1
            ax, ay, az = anchor(t, s)
            L.append([ax, ay, az, xd, deck_y - .3, zd])
    B.add(name, bars(L, w), mat, about)


# ================================================================ MOVABLE
def rot2(x, y, cx, cy, a):
    """(x, y) turned by a (radians, counter-clockwise) about (cx, cy)"""
    c, s = math.cos(a), math.sin(a)
    return (cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c)


def bascule_leaf(B, name, hinge_x, tip_x, deck_y, width, depth, open_deg=0.0, tail=6.0, mat="steel", deck_mat="road", rail_h=1.1, about=None, girder=True,
                 cantilever=True, rail_mat="rail"):
    """a bascule leaf hinged at hinge_x (its tail `tail` m behind the hinge, into the pier: the counterweight end),
    reaching to tip_x, its deck at deck_y, raised by `open_deg` (0: closed, lying across). An outline turned about the
    hinge -- a `screen` across the deck's width -- and its railings turned with it. Cantilevered (it stands out from its
    pier; closed, it meets the other leaf at the middle) -- unless `cantilever` False: a leaf hung from balance beams
    (Amsterdam's), carried at its tip by their rods."""
    s = 1 if tip_x > hinge_x else -1
    a = math.radians(open_deg) * (1 if s > 0 else -1)
    hx, hy = hinge_x, deck_y - depth * .6
    outline = [(hinge_x - s * tail, deck_y - depth), (tip_x, deck_y - depth * .35), (tip_x, deck_y), (hinge_x - s * tail, deck_y)]
    pts = [rot2(x, y, hx, hy, a) for x, y in outline]
    cf = {"cantilever": True} if cantilever else {}
    B.add(name, {**screen(pts, width, [at1(0, 0, width / 2)], walked=open_deg < 1.0), **cf}, deck_mat, about)
    # its railings, turned with it
    L = []
    n = max(2, int(abs(tip_x - hinge_x) / 2.0))
    for z in (width / 2 - .15, -width / 2 + .15):
        for i in range(n + 1):
            x = hinge_x + (tip_x - hinge_x) * i / n
            p0 = rot2(x, deck_y, hx, hy, a); p1 = rot2(x, deck_y + rail_h, hx, hy, a)
            L.append([p0[0], p0[1] - .02, z, p1[0], p1[1], z])
        q0 = rot2(hinge_x, deck_y + rail_h, hx, hy, a); q1 = rot2(tip_x, deck_y + rail_h, hx, hy, a)
        L.append([q0[0], q0[1], z, q1[0], q1[1], z])
        q0 = rot2(hinge_x, deck_y + rail_h * .5, hx, hy, a); q1 = rot2(tip_x, deck_y + rail_h * .5, hx, hy, a)
        L.append([q0[0], q0[1], z, q1[0], q1[1], z])
    B.add(name + " railings", {**bars(L, .07), **cf}, rail_mat)
    return (hx, hy)


# ================================================================ TIMBER
def trestle_bents(B, name, xs, y_tops, g, w, posts=4, batter=.08, mat="timber2", cap_mat=None, brace=True, about=None, post_w=.35):
    """timber bents at each x of `xs`: `posts` posts across `w`, the outer ones battered, a cap beam on top (at y_top),
    X-braced; each from the ground (1.5 m into it) up"""
    L, caps = [], []
    for x, yt in zip(xs, y_tops):
        y0 = foot(g, x, .5)
        H = yt - y0
        zs = [(-(posts - 1) / 2 + i) * w / (posts - 1) for i in range(posts)]
        for i, z in enumerate(zs):
            zb = z * (1 + (batter * H / (w / 2) if i in (0, posts - 1) else 0))
            L.append([x, y0, zb, x, yt - .3, z])
        if brace and H > 3:
            for k in range(int(H // 6) + 1):
                ya = y0 + 1.5 + k * 6.0; yb = min(yt - .5, ya + 6.0)
                if yb - ya < 1.5: break
                L.append([x, ya, zs[0] * (1 + batter * (yt - ya) / (w / 2)), x, yb, zs[-1]]); L.append([x, ya, zs[-1] * (1 + batter * (yt - ya) / (w / 2)), x, yb, zs[0]])
        caps.append(at1(x, yt - .4, 0))
    B.add(name, bars(L, post_w, kind="beam"), mat, about)
    B.add(name + " caps", box(.45, w + 1.2, .45, caps), cap_mat or mat)


def covered_house(B, name, x0, x1, y, width, wall_h=3.6, roof_pitch=35, walls="boards", mat="boards", roof_mat="roof", windows=0, portals=True,
                  open_sides=False, posts_every=3.0, about=None, rail_h=1.0, roof_over=.6, gaps=()):
    """the house of a covered bridge from x0 to x1 over its floor at y: side walls (`walls`: boards, or open -- posts and
    a balustrade under the eaves, Lucerne's), a gable roof, the portals at both ends (gables over the doorways). `gaps`
    [(side, xa, xb), ...]: where an open side (-1, 1) is left free from xa to xb for a way out, a post at each end of it"""
    L = x1 - x0; c = (x0 + x1) / 2
    if open_sides:
        n = max(1, int(L / posts_every)); zs = {s: s * (width / 2 - .1) for s in (-1, 1)}
        free = {s: sorted((a, b) for t, a, b in gaps if t == s) for s in zs}
        posts = [(x0 + L * i / n, s) for i in range(n + 1) for s in zs]
        posts = [(x, s) for x, s in posts if not any(a - .3 < x < b + .3 for a, b in free[s])] + [(e, s) for s in zs for a, b in free[s] for e in (a - .11, b + .11)]
        B.add(name + " posts", box(.22, .22, wall_h + .05, [at1(x, y, zs[s]) for x, s in posts]), mat, about)
        runs = {}
        for s in zs:
            ends = [x0, *(e for a, b in free[s] for e in (a, b)), x1]
            for a, b in zip(ends[::2], ends[1::2]): runs.setdefault(r4(b - a), []).append(at1((a + b) / 2, y, zs[s]))
        for k, (l, ats) in enumerate(runs.items()): B.add(name + " parapets" + (f" {k + 1}" if k else ""), box(l, .12, rail_h, ats), mat)
        B.add(name + " plates", box(L, .3, .3, [at1(c, y + wall_h, s * (width / 2 - .1)) for s in (-1, 1)]), mat)
    else:
        B.add(name + " walls", box(L, .2, wall_h, [at1(c, y, s * (width / 2 - .1)) for s in (-1, 1)]), mat, about)
        if windows:
            B.add(name + " windows", box(1.2, .24, .8, [at1(x0 + L * (i + .5) / windows, y + 1.4, s * (width / 2 - .1)) for i in range(windows) for s in (-1, 1)]), "dark")
    B.add(name + " ties", box(.2, width, .25, [at1(x0 + L * i / max(1, int(L / 4.0)), y + wall_h, 0) for i in range(int(L / 4.0) + 1)]), mat)
    # (a boarded ceiling on the ties: the walk under it is a room, not a roof space)
    B.add(name + " ceiling", box(L, width - .3, .06, [at1(c, y + wall_h - .06, 0)]), mat)
    B.add(name + " roof", {"type": "roof", "form": "gable", "width": r4(width + 2 * roof_over), "length": r4(L + 1.0), "pitch": roof_pitch, "overhang": .0,
                           "at": [at1(c, y + wall_h, 0, Q)]}, roof_mat)
    if portals:
        rh = (width / 2 + roof_over) * math.tan(math.radians(roof_pitch))
        gable = [(-width / 2, 0), (-width / 2 + .2, 0), (-width / 2 + .2, wall_h - .2), (width / 2 - .2, wall_h - .2), (width / 2 - .2, 0), (width / 2, 0),
                 (width / 2, wall_h), (0, wall_h + rh * .95), (-width / 2, wall_h)]
        # (a gable across the bridge: its plane turned a quarter, so its outline's x runs along -z)
        B.add(name + " gables", screen([(-u, v) for u, v in gable], .3, [at1(x0 + .3, y, 0, Q), at1(x1, y, 0, Q)]), mat)


# ================================================================ THE TYPES: one call a bridge
# Each builds the whole structure of its type over a site already laid (`g`, the ground along x, from `site`): its
# foundations, piers and abutments, what spans, the deck (walked) with its railings -- deriving the offsets between
# them itself (a deck's depth, the truss or girder under it, the hangers' feet, the bearings) -- and raises ValueError
# where the numbers cannot make a bridge (a cable sagging to the deck, a through truss without headroom, a stay
# landing off the deck, a span under the water's clearance). Each returns a dict of the levels it set out.

def _need(ok, msg):
    if not ok: raise ValueError(msg)


def _clear(name, under, clearance):
    """a span's underside `under` over the water (0) against the `clearance` asked for"""
    if clearance is not None: _need(under >= clearance, f"{name}: the underside at {under:.1f} m leaves less than the {clearance} m clearance asked")


def stayed_deck(B, name, x0, x1, yfn, top_w, depth, bottom_w=None, mat="steel", walls=0.0, about=None, zc=0.0):
    """a cable-stayed bridge's deck: a trapezoidal steel box (top `top_w`, bottom `bottom_w`, `depth` deep) swept along
    x on the deck's line yfn(x) (its top), the road on it walked edge to edge; wind screens `walls` m tall along its edges; `zc`: its middle line (one of two)"""
    bw = bottom_w or top_w * .45
    prof = [[-top_w / 2, -.25], [top_w / 2, -.25], [top_w / 2 - .6, -depth * .45], [bw / 2, -depth], [-bw / 2, -depth], [-top_w / 2 + .6, -depth * .45]]
    n = max(2, int((x1 - x0) / 60))
    path = [[x0 + (x1 - x0) * i / n, yfn(x0 + (x1 - x0) * i / n), zc] for i in range(n + 1)]
    B.add(name + " box", sweep(path, prof, step=60.0), mat, about)
    B.add(name, sweep(path, [[-top_w / 2, -.3], [top_w / 2, -.3], [top_w / 2, 0], [-top_w / 2, 0]], step=60.0, walked=True), "road")
    if walls:
        B.add(name + " screens", {"type": "sweep", "paths": [[[p[0], p[1], zc + s * (top_w / 2 - .25)] for p in path] for s in (-1, 1)],
                                  "profile": [[-.04, 0], [.04, 0], [.04, walls], [-.04, walls]], "step": 60.0}, "glass", "the wind screens along the deck's edges")


def girder_viaduct(B, name, x_ends, deck_y, g, width=12.0, girder="box", depth=2.4, haunch=1.35, pier="twin", pier_w=1.8, mat="concrete",
                   walks=1.6, lamp=30.0, clearance=None, about=None):
    """A GIRDER BRIDGE or VIADUCT over the stations `x_ends` (piers at the inner ones): a continuous `girder` -- box (a
    loft, haunched `haunch` times deeper over each pier) or plate (I girders) -- `depth` deep under a deck `width` wide;
    piers of `pier` kind (pier_column: single, twin, wall, hollow, split) from the ground to the girder's underside;
    abutments at both ends; deck with footways, railings and lamps."""
    _need(len(x_ends) >= 2 and all(b > a for a, b in zip(x_ends, x_ends[1:])), f"{name}: stations must rise along x")
    _need(pier in PIER_KINDS, f"{name}: pier kind {pier!r} is none of {', '.join(PIER_KINDS)}")
    _need(girder in ("box", "plate"), f"{name}: girder {girder!r} is neither box nor plate")
    GT = deck_y - .25
    dep = lambda x: depth * (haunch if any(abs(x - p) < .1 for p in x_ends[1:-1]) else 1.0)
    if girder == "box":
        st = [(x_ends[0] - 4.0, GT, depth)]
        for x in x_ends[1:-1]:
            st += [(x - 6.0, GT, depth), (x, GT, depth * haunch), (x + 6.0, GT, depth)] if haunch > 1.0 else [(x, GT, depth)]
        st.append((x_ends[-1] + 4.0, GT, depth))
        box_girder(B, name + " girder", st, width * .55, mat=mat, about=about or "the BOX GIRDER, continuous, haunched over the piers")
    elif girder == "plate":
        haunch = 1.0
        i_girders(B, name + " girders", x_ends[0] - 4.0, x_ends[-1] + 4.0, GT, depth, [(-1.5 + k) * width / 4.0 for k in range(4)], mat="steel")
    else: raise ValueError(f"girder {girder}")
    for a, b in zip(x_ends, x_ends[1:]): _clear(name, GT - depth, clearance)
    for i, x in enumerate(x_ends[1:-1]):
        kw = dict(w=pier_w, d=pier_w, gap=width * .45, cap=(1.4, pier_w + 1.2, width * .7)) if pier == "twin" else \
             dict(w=pier_w * 2.2, d=width * .5) if pier in ("hollow", "single") else dict(w=pier_w, d=width * .8) if pier == "wall" else \
             dict(w=pier_w * 2.4, d=width * .5, gap=pier_w * 1.6)
        pier_column(B, f"{name} pier {i + 1}", x, foot(g, x, kw["w"] / 2 + .5), GT - dep(x) + .05, kind=pier, mat=mat,
                    about="the piers" if i == 0 else None, **kw)
    for s, x in ((-1, x_ends[0]), (1, x_ends[-1])): abutment(B, f"{name} abutment {s + 2}", x, s, GT - depth, width, g=g, mat=mat)
    deck(B, name + " deck", x_ends[0] - 6.0, x_ends[-1] + 6.0, deck_y, width, depth=.3, walks=walks, rail="iron", lamp=lamp)
    B.last([n for n in list(B.D.build) if n.startswith(name + " deck")])
    return {"girder_top": GT, "underside": GT - depth}


def viaduct_arches(B, name, n, span, pier, deck_y, width, x0=None, g=None, G=None, radius=None, per_run=3, kind="semicircular", rise=None,
                   spring=None, found=-2.5, ring=.8, mat="stone", paving="paving", about=None, **kw):
    """A MASONRY VIADUCT of `n` equal arches (`span`, `pier` thick), the deck flat at deck_y: straight (from x0, ends
    half a pier) or, with `radius`, CURVED on plan -- runs of `per_run` arches each straight, meeting over a pier
    (curved_masonry; G(x, z) the ground). The springing defaults to leave the ring and 1.4 m of spandrel over the crown."""
    r = rise if rise is not None else span / 2
    ys = spring if spring is not None else deck_y - r - ring - 1.4
    _need(ys > found + .5, f"{name}: the springing at {ys:.1f} is under the foundations")
    if radius:
        groups = [per_run] * (n // per_run) + ([n % per_run] if n % per_run else [])
        return curved_masonry(B, name, radius, groups, span, pier, ys, deck_y, width, found=found, kind=kind, rise=rise, G=G, mat=mat, ring=ring,
                              paving=paving, about=about, **kw)
    L = n * (span + pier)
    x0 = -L / 2 if x0 is None else x0
    return masonry(B, name, x0, [span] * n, pier, ys, kind, rise, width, deck_y, found=found, ends=pier / 2, g=g, ring=ring, mat=mat,
                   paving=paving, about=about, **kw)


def cantilever_unit(T, xc, half, arm_dir, arm, anchor, yb, top, tip, z0, z1, pattern="k"):
    """one balanced cantilever into Lines `T`: a tower block `half` m either side of xc, the CANTILEVER ARM `arm` m
    toward arm_dir (+1 or -1: toward the river) and the ANCHOR ARM `anchor` m the other way (toward its anchor pier);
    the bottom chord straight at yb, the top chord falling from `top` over the tower to `tip` over both arms' ends;
    the truss planes at +-z0 at the bottom leaning to +-z1 at the top"""
    out = []
    for sgn, length in ((arm_dir, arm), (-arm_dir, anchor)):
        n = max(4, int(length / 11.0))
        xs = [xc + sgn * (half + length * i / n) for i in range(n + 1)]
        for zs in (-1, 1):
            bot = [[x, yb, zs * z0] for x in xs]
            topp = []
            for i, x in enumerate(xs):
                y = top + (tip - top) * i / n
                topp.append([x, max(yb, y), zs * (z0 + (z1 - z0) * (y - yb) / (top - yb))])
            truss_face(T, bot, topp, pattern)
            out.append((bot, topp))
        for i in range(len(xs)):
            T.add("bracing", out[-2][1][i], out[-1][1][i]); T.add("floor beams", out[-2][0][i], out[-1][0][i])
            if i < len(xs) - 1:
                T.add("bracing", out[-2][1][i], out[-1][1][i + 1]); T.add("bracing", out[-2][0][i], out[-1][0][i + 1])
    for zs in (-1, 1):
        T.add("chords", [xc - half, yb, zs * z0], [xc + half, yb, zs * z0]); T.add("chords", [xc - half, top, zs * z1], [xc + half, top, zs * z1])
        for sx in (-1, 1): T.add("posts", [xc + sx * half, yb, zs * z0], [xc + sx * half, top, zs * z1])
        T.add("web", [xc - half, yb, zs * z0], [xc + half, top, zs * z1]); T.add("web", [xc + half, yb, zs * z0], [xc - half, top, zs * z1])
    for sx in (-1, 1):
        T.add("bracing", [xc + sx * half, top, -z1], [xc + sx * half, top, z1])
        T.add("bracing", [xc + sx * half, yb, -z0], [xc + sx * half, top, z1]); T.add("bracing", [xc + sx * half, yb, z0], [xc + sx * half, top, -z1])


def cantilever(B, name, main, arm, anchor, susp, deck_y, top, g, half=6.0, tip_h=12.0, susp_h=(12.0, 4.0), z0=8.0, z1=5.0, pattern="pratt",
               susp_pattern="warren-v", width=15.0, walks=1.8, tracks=0, pier=(16.0, 20.0), sizes=None, mat="steel", pier_mat="stone",
               clearance=None, about=None):
    """A CANTILEVER BRIDGE: two balanced cantilevers on river piers `main` m apart (between their towers' inner faces),
    each tower block 2 x `half` long and `top` high, a cantilever arm `arm` m out over the river and an anchor arm
    `anchor` m back to its anchor pier ashore; the SUSPENDED SPAN `susp` m between the arms' tips (2 arm + susp must be
    main), `susp_h` (depth at its middle, extra at its middle); a through deck at deck_y on the bottom chords, the tips
    `tip_h` deep (the headroom checked). pier (w, d): the river piers' plan."""
    _need(abs(2 * arm + susp - main) < .5, f"{name}: 2 x arm {arm} + suspended span {susp} is {2 * arm + susp:.1f}, not the main span {main}")
    yb = deck_y - 1.2
    need = HEADROOM["rail" if tracks else "road"]
    _need(tip_h - .5 - 1.2 >= need and susp_h[0] - .5 - 1.2 >= need, f"{name}: the arms' tips or the suspended span leave under {need} m headroom")
    _need(top > yb + tip_h, f"{name}: the towers ({top}) must stand over the tips")
    _clear(name, yb - .5, clearance)
    XC = main / 2 + half
    T = Lines()
    for s in (-1, 1): cantilever_unit(T, s * XC, half, -s, arm, anchor, yb, top, yb + tip_h, z0, z1, pattern)
    truss_span(T, -susp / 2 - 1.0, susp / 2 + 1.0, max(4, int(susp / 10)), yb, lambda t: susp_h[0] + susp_h[1] * math.sin(math.pi * t), z0,
               susp_pattern, inclined=False)
    T.flush(B, name, sizes or {"chords": 1.0, "web": .5, "posts": 1.2, "floor beams": .6, "bracing": .4}, mat,
            about or "two balanced CANTILEVERS, their anchor arms held down ashore, and the SUSPENDED SPAN between the arms' tips")
    pw, pd = pier
    for s in (-1, 1):
        B.add(f"{name} pier {s + 2}", prism(cutwater_plan(pw, pd, pw * .35, "round"), yb - 1.0 + 3.0, [at1(s * XC, -3.0, 0)]), pier_mat,
              "the river piers under the towers" if s > 0 else None)
        abutment(B, f"{name} anchor pier {s + 2}", s * (XC + half + anchor), s, yb - 1.0, pd, g=g, mat=pier_mat, depth=10.0)
    bearings(B, name + " bearings", [(s * XC + d, yb - 1.0, yb, z) for s in (-1, 1) for d in (-half, half) for z in (-z0, z0)] +
             [(s * (XC + half + anchor), yb - 1.0, yb, z) for s in (-1, 1) for z in (-z0, z0)], w=2.0, d=2.0)
    deck(B, name + " deck", -XC - half - anchor - 20, XC + half + anchor + 20, deck_y, width, depth=1.2, walks=walks, rail="iron", tracks=tracks)
    B.last([n for n in list(B.D.build) if n.startswith(name + " ") and n.split(" ", 1)[1] in ("chords", "web", "posts", "floor beams", "bracing")])
    return {"towers": XC, "ends": XC + half + anchor, "bottom": yb}


def forth_unit(T, xc, half, arm, yb_rail, top, z_base, z_top, tube="tubes", lat="ties"):
    """one of the Forth Bridge's double cantilevers into Lines `T`: four tubular columns from its piers (x = xc +- half,
    z = +-z_base) leaning in to the top (+-z_top at `top`); each side a curved BOTTOM TUBE sweeping from the column's
    foot out and up to the arm's end `arm` m out, a straight lattice TOP TIE from the column's top down to it, struts and
    ties between; bracing across the columns"""
    yb0 = 6.0; tip_y = yb_rail - 2.0
    for sx in (-1, 1):
        x_foot = xc + sx * half; n = 9
        for zs in (-1, 1):
            T.add(tube, [x_foot, yb0, zs * z_base], [x_foot, top, zs * z_top])
            bot, topp = [], []
            for i in range(n + 1):
                t = i / n; x = x_foot + sx * arm * t
                bot.append([x, yb0 + (tip_y - yb0) * (math.sin(math.pi / 2 * t) ** 1.6), zs * (z_base + (6.0 - z_base) * t ** .8)])
                topp.append([x, top + (tip_y + 8.0 - top) * t, zs * (z_top + (6.0 - z_top) * t)])
            for i in range(n):
                T.add(tube, bot[i], bot[i + 1]); T.add(lat, topp[i], topp[i + 1])
            for i in range(1, n + 1):
                T.add(tube if i % 2 else lat, bot[i], topp[i]); T.add(lat, topp[i - 1], bot[i])
    zm = lambda f: z_base + (z_top - z_base) * f
    for zs in (-1, 1):
        T.add(tube, [xc - half, yb0, zs * z_base], [xc + half, top * .55, zs * zm(.55)])
        T.add(tube, [xc + half, yb0, zs * z_base], [xc - half, top * .55, zs * zm(.55)])
        T.add(lat, [xc - half, top, zs * z_top], [xc + half, top, zs * z_top])
    for sx in (-1, 1):
        x = xc + sx * half
        T.add(tube, [x, yb0, -z_base], [x, top * .5, zm(.5)]); T.add(tube, [x, yb0, z_base], [x, top * .5, -zm(.5)])
        T.add(lat, [x, top * .5, -zm(.5)], [x, top, z_top]); T.add(lat, [x, top * .5, zm(.5)], [x, top, -z_top])
        T.add(lat, [x, top, -z_top], [x, top, z_top])


def arch_bridge(B, name, span, rise, deck_y, g, kind="deck", rib="box", depth_c=2.0, depth_s=3.0, zh=4.0, n=24, shape="parabolic", z_spread=0.0,
                width=12.0, ends=None, cols_every=10.0, girder_depth=1.6, walks=1.6, mat="concrete", rib_mat=None, rib_sizes=None, clearance=None,
                about=None, pattern="warren-v"):
    """AN ARCH BRIDGE of `span` and `rise` (to the ribs' middle line) centred on x = 0: kind DECK (the ribs under the
    deck, crown touching its girder, spandrel COLUMNS every `cols_every` m standing on the ribs, and approach columns on
    the ground out to `ends` (x0, x1)) or THROUGH (the ribs springing at the deck, which hangs from them -- a tied arch
    -- on piers at the springings). `rib`: box (a solid rib each side, `depth_c` deep at the crown, `depth_s` at the
    feet) or truss (two chords and a web); `z_spread` splays the feet apart. Springing blocks where the ribs land."""
    xa, xb = -span / 2, span / 2
    GT = deck_y - .25; GB = GT - girder_depth
    rib_mat = rib_mat or mat
    if kind == "deck":
        ys = GB - rise - depth_c / 2 + .05
        _need(ys - depth_s / 2 > -1.0, f"{name}: the springing ({ys:.1f}) would be under the river")
        yb, yt = arch_ribs(B, name + " arch", xa, xb, ys, rise, depth_c, depth_s, zh, kind="truss" if rib == "truss" else "box", n=n, mat=rib_mat,
                           shape=shape, z_spread=z_spread, pattern=pattern, sizes=rib_sizes or (1.2 if rib == "box" else None),
                           about=about or "the ARCH RIBS, their crown carrying the deck girder")
        x0, x1 = ends or (xa - 30.0, xb + 30.0)
        cols = []
        k0 = int(math.floor(x0 / cols_every)) + 1
        for k in range(k0, int(math.ceil(x1 / cols_every))):
            x = k * cols_every
            if xa < x < xb:
                if GB - yt(x) > 1.5: cols += [(x, yt(x) - .4, z) for z in (-zh, zh)]
            elif abs(x - x0) > 2 and abs(x - x1) > 2:
                cols += [(x, foot(g, x, .6), z) for z in (-zh, zh)]
        hts = {}
        for x, y0, z in cols: hts.setdefault(r4(GB + .05 - y0), []).append(at1(x, y0, z))
        for k, (h, places) in enumerate(sorted(hts.items())):
            B.add(f"{name} columns {k + 1}", box(1.2, 1.2, h, places), mat, "the SPANDREL COLUMNS on the ribs, and the approach columns" if k == 0 else None)
        for s, x in ((-1, xa), (1, xb)):
            B.add(f"{name} springing {s + 2}", box(6.0, 2 * (zh + z_spread) + 4.0, ys + .6 - foot(g, x + s * 1.5, 3.0), [at1(x + s * 1.5, foot(g, x + s * 1.5, 3.0), 0)]), mat)
        for s, x in ((-1, x0), (1, x1)): abutment(B, f"{name} abutment {s + 2}", x, s, GB, width, g=g, mat=mat)
        box_girder(B, name + " girder", [(x0 - 2.0, GT, girder_depth), (x1 + 2.0, GT, girder_depth)], width * .75, mat=mat, about="the deck girder over the columns")
        deck(B, name + " deck", x0 - 8.0, x1 + 8.0, deck_y, width, depth=.3, walks=walks, rail="iron", lamp=30.0)
        _clear(name, ys + rise - depth_c / 2, clearance)
        B.last([name + " girder"] + [n_ for n_ in list(B.D.build) if n_.startswith(name + " deck")])
        return {"springing": ys, "girder_bottom": GB}
    if kind == "through":
        # (the ribs spring from TIE GIRDERS along the deck's edges, their feet 2 m over the deck so the bracing between them
        #  clears the walk)
        ys = deck_y + 2.0 + depth_s / 2
        _need(ys + rise - depth_c / 2 - deck_y >= HEADROOM["road"], f"{name}: the crown leaves under {HEADROOM['road']} m over the deck")
        B.add(name + " ties", box(span + 2.0, .8, ys - depth_s / 2 + .3 - (deck_y - 1.0), [at1(0, deck_y - 1.0, s * zh) for s in (-1, 1)]), rib_mat,
              "the TIE GIRDERS along the deck's edges, holding the arch's feet together")
        yb, yt = arch_ribs(B, name + " arch", xa + .5, xb - .5, ys, rise, depth_c, depth_s, zh, kind="truss" if rib == "truss" else "box", n=n,
                           mat=rib_mat, shape=shape, pattern=pattern, sizes=rib_sizes or (.9 if rib == "box" else None), way=(deck_y - 1.0, deck_y + HEADROOM["road"]),
                           about=about or "the ARCH, a TIED arch springing from the deck's ties, the deck hung from it")
        hl = []
        for j in range(1, n):
            x = xa + .5 + (span - 1.0) * j / n
            if yb(x) - deck_y > 1.0: hl += [[x, deck_y - .4, s * zh, x, yb(x) + .2, s * zh] for s in (-1, 1)]
        B.add(name + " hangers", bars(hl, .3), rib_mat, "the hangers")
        x0, x1 = ends or (xa - 20.0, xb + 20.0)
        for s, x in ((-1, xa), (1, xb)):
            B.add(f"{name} pier {s + 2}", prism(cutwater_plan(6.0, 2 * zh + 6.0, 3.0, "round"), deck_y - 1.0 - foot(g, x, 3.0) + .05, [at1(x, foot(g, x, 3.0), 0)]), "stone")
        for s, x in ((-1, x0), (1, x1)): abutment(B, f"{name} abutment {s + 2}", x, s, deck_y - 1.0, width, g=g, mat="stone")
        deck(B, name + " deck", x0 - 8.0, x1 + 8.0, deck_y, min(width, 2 * zh - .8), depth=1.0, walks=walks, rail="iron")
        _clear(name, deck_y - 1.0, clearance)
        B.last([name + " ties"] + [n_ for n_ in list(B.D.build) if n_.startswith(name + " arch") or n_ == name + " hangers"])
        return {"springing": ys}
    raise ValueError(f"arch kind {kind}")


def suspension_bridge(B, name, main, side, tower_top, sag, deck_y, g, cz=11.0, hanger=12.0, cable_r=.5, stiffen="truss", truss_depth=6.9,
                      deck_depth=1.1, walks=2.5, tower_leg=(7.0, 5.0), top_leg=(5.0, 3.6), min_hanger=1.5, mat="steel", tower_mat=None,
                      anchor_len=34.0, clearance=None, about=None, chain=False, stays=None):
    """A SUSPENSION BRIDGE: towers at +-main/2 (portal towers of two legs on river piers, their saddles at tower_top),
    the main cables sagging `sag` (their lowest `min_hanger` over the deck at least, or ValueError), side spans `side`
    m down to anchorages; hangers every `hanger` m into the stiffening -- truss (Warren, `truss_depth` deep, the
    hangers' feet in its top chord right under the deck) or box (the deck itself, the feet in it) -- under a deck
    `deck_depth` deep with footways; cables in two planes at +-cz. Brooklyn's diagonal `stays` passed on."""
    TX = main / 2; AX = TX + side
    saddle_y = tower_top - 1.2
    _need(saddle_y - sag - deck_y >= min_hanger, f"{name}: the cables' lowest point {saddle_y - sag:.1f} is under {min_hanger} m over the deck at {deck_y}")
    _need(tower_top > deck_y + 10, f"{name}: the towers must rise over the deck")
    top_truss = deck_y - deck_depth
    _clear(name, (top_truss - truss_depth) if stiffen == "truss" else top_truss - 2.0, clearance)
    for s in (-1, 1):
        nm = "east" if s > 0 else "west"
        pier_masonry(B, f"{name} {nm} pier", [s * TX], 6.0, 2 * tower_leg[0], 2 * cz + 8.0, g=g, nose=tower_leg[0], back="round", mat="concrete")
        portal_tower(B, f"{name} {nm} tower", s * TX, 5.9, tower_top, [-cz, cz], leg=tower_leg, top_leg=top_leg,
                     struts=[(top_truss - truss_depth - 2.6, top_truss - truss_depth - .6) if stiffen == "truss" else (deck_y - 4.0, deck_y - deck_depth - .05),
                             (deck_y + (tower_top - deck_y) * .5, deck_y + (tower_top - deck_y) * .5 + 4), (tower_top - 6, tower_top)],
                     mat=tower_mat or mat, about="the TOWERS: two legs tapering to the saddles, portal struts" if s > 0 else None)
        anchorage(B, f"{name} {nm} anchorage", s * AX, s, deck_y - deck_depth, 2 * cz + 8, anchor_len, g=g,
                  housings=([-cz - .8, cz + .8], 5.0, 3.4, 10.0), about="the ANCHORAGES the cables run down into" if s > 0 else None)
    suspension(B, name + " cable", (-TX, TX), saddle_y, sag, deck_y, [-cz, cz], anchors=[(-AX - 2, deck_y + 1.5), (AX + 2, deck_y + 1.5)], hanger=hanger,
               cable_r=cable_r, hang_to=top_truss if stiffen == "truss" else deck_y - .3, chain=chain, stays=stays, mat=mat)
    if stiffen == "truss":
        T = Lines()
        truss_span(T, -AX + 3, AX - 3, int(2 * (AX - 3) / 12), top_truss - truss_depth, truss_depth, cz, "warren-v", inclined=False)
        T.flush(B, name + " stiffening truss", {"chords": .7, "web": .4, "floor beams": .5, "bracing": .25}, mat, "the stiffening trusses under the deck")
        dw = 2 * cz - 1.4
    else:
        dw = 2 * cz + 1.0
    deck(B, name + " deck", -AX - 30, AX + 30, deck_y, dw, depth=deck_depth, walks=walks, rail="iron", lamp=40.0)
    return {"towers": TX, "anchorages": AX, "truss_top": top_truss}


def cable_stayed(B, name, main, side, deck_y, top, g, pylon_kind="H", zl=13.0, planes=2, arrangement="harp", n=None, spacing=None, first=None,
                 depth=3.0, width=None, side_piers=2, leg=(6.0, 4.0), top_leg=(4.0, 3.0), mat="concrete", clearance=None, about=None):
    """A CABLE-STAYED BRIDGE: two pylons (`pylon_kind`: H, A, invY, diamond, single) at +-main/2, `top` high,
    each holding `n` stays a side every `spacing` m from `first` m out, `arrangement` harp / fan / semi-fan, in
    `planes` 2 (at the deck's edges, +-zl) or 1 (the middle line) -- n, spacing and first worked out from `main` unless
    given; side spans `side` long on `side_piers` twin-column
    piers to abutments; a steel box deck `depth` deep. Every stay must land on the deck and the main span's stays of
    the two pylons must not cross (ValueError)."""
    PX = main / 2; AX = PX + side
    _need(pylon_kind in PYLON_KINDS, f"{name}: pylon kind {pylon_kind!r} is none of {', '.join(PYLON_KINDS)}")
    _need(arrangement in ("harp", "fan", "semi-fan"), f"{name}: arrangement {arrangement!r} is none of harp, fan, semi-fan")
    # (unless given: the first stay 1/15 of the half span out, the last 6 % short of the middle, about every 9 m)
    if first is None: first = max(4.0, PX / 15)
    if n is None: n = max(3, int(round((PX * .94 - first) / 9.0)) + 1)
    if spacing is None: spacing = (PX * .94 - first) / max(1, n - 1)
    _need(top > deck_y + 20, f"{name}: the pylons must rise well over the deck")
    _need(PX - first - (n - 1) * spacing > 0, f"{name}: the main span's stays reach past the middle ({first + (n - 1) * spacing} m from a pylon {PX} m from it)")
    _need(PX + first + (n - 1) * spacing < AX + 40, f"{name}: the side span's last stays land off the deck's end")
    _clear(name, deck_y - depth, clearance)
    W = width or (2 * zl + 2.0 if planes == 2 else 2 * zl)
    zs_deck = [-zl + .5, zl - .5] if planes == 2 else [0.0]
    for s in (-1, 1):
        x = s * PX
        B.add(f"{name} pier {s + 2}", box(12.0, 2 * zl + 8.0, 8.0, [at1(x, -3.0, 0)]), mat)
        anc = pylon(B, f"{name} pylon {'east' if s > 0 else 'west'}", x, 4.9, deck_y, top, pylon_kind, zl=zl, leg=leg, top_leg=top_leg, mat=mat,
                    about=f"the {pylon_kind} PYLONS" if s > 0 else None)
        xs = [x + d for d in [-(first + spacing * i) for i in range(n)][::-1] + [first + spacing * i for i in range(n)]]
        stays(B, f"{name} stays {'east' if s > 0 else 'west'}", anc, x, xs, deck_y, zs_deck, arrangement, deck=(-AX - 40, AX + 40),
              about=f"the STAYS, {planes} plane{'s' if planes > 1 else ''}, a {arrangement.upper()}" if s > 0 else None)
        for k in range(side_piers):
            xp = s * (AX - side / (side_piers + 1) * (k + 1))
            pier_column(B, f"{name} side pier {s + 2} {k + 1}", xp, foot(g, xp, 3), deck_y - depth, "twin", w=3.0, d=3.0, gap=min(16.0, W * .6))
    stayed_deck(B, name + " deck", -AX - 40, AX + 40, lambda x: deck_y, W, depth, about=f"the deck, a steel box {depth} m deep")
    railing(B, name + " railing", -AX - 40, AX + 40, deck_y, [W / 2 - .4, -W / 2 + .4], "iron", 1.2)
    for s in (-1, 1): abutment(B, f"{name} abutment {s + 2}", s * AX, s, deck_y - depth, W, g=g, mat=mat)
    return {"pylons": PX, "ends": AX}


def movable(B, name, kind, span, deck_y, width=12.0, open_deg=0.0, turn=0.0, lift=0.0, leaves=1, mat="steel", tower_top=None, about=None):
    """A MOVABLE SPAN of `span` m over a channel centred on x = 0, its deck at deck_y, built STILL at a position (the
    engine moves no architecture): BASCULE (`leaves` 1 or 2, trunnion leaves raised `open_deg`, their tails in the pit
    piers -- cantilevered from them), SWING (a through truss balanced on a pivot pier, turned `turn` degrees: 0 closed
    on its rest piers), LIFT (a through truss between two lattice towers `tower_top` high, raised `lift` m on ropes
    over the sheaves, counterweights hanging in the towers). Approaches are the caller's (deck). Returns the ends' x."""
    _need(0.0 <= open_deg <= 85.0, f"{name}: a bascule opens 0-85 degrees")
    h = span / 2
    if kind == "bascule":
        _need(leaves in (1, 2), f"{name}: 1 or 2 leaves")
        piers = [(-h - 5.0, 10.0)] + ([(h + 5.0, 10.0)] if leaves == 2 else [(h + 3.0, 6.0)])
        for k, (x, w) in enumerate(piers):
            B.add(f"{name} pier {k + 1}", box(w, width + 4.0, deck_y - 1.2 + 4.0, [at1(x, -4.0, 0)]), "concrete",
                  "the pit pier with the leaf's trunnions and the pit its tail swings into" if k == 0 else None)
        tips = [(-h, h if leaves == 1 else 0.0)] + ([(h, 0.0)] if leaves == 2 else [])
        for k, (hx, tx) in enumerate(tips):
            bascule_leaf(B, f"{name} leaf {k + 1}", hx, tx, deck_y, width, 1.6, open_deg=open_deg, tail=7.0, mat=mat, deck_mat=mat,
                         about="the LEAF, a steel deck turning on trunnions, its counterweighted tail in the pit" if k == 0 else None)
        return (-h - 10.0, h + (10.0 if leaves == 2 else 6.0))
    if kind == "swing":
        with B.frame(0.0, 0.0, math.radians(turn)):
            T = Lines()
            truss_span(T, -h, h, 12, deck_y - .45, lambda t: 5.0 + 4.0 * (1 - abs(2 * t - 1)), 4.2, "pratt", inclined=True)
            T.flush(B, name + " truss", {"chords": .6, "web": .35, "floor beams": .4, "bracing": .25}, mat,
                    "the SWING SPAN, a through truss deepest over the pivot, balanced there")
            deck(B, name + " deck", -h, h, deck_y, 7.4, depth=.45, walks=1.2, rail="iron")
        B.add(name + " pivot pier", {"type": "column", "radius": 6.0, "height": deck_y - 1.25 + 3.0, "sides": 24, "at": [at1(0, -3.0, 0)]}, "stone", "the pivot pier")
        B.add(name + " drum", {"type": "column", "radius": 4.5, "height": .8, "sides": 24, "at": [at1(0, deck_y - 1.3, 0)]}, "steel2", "the turntable's drum")
        B.add(name + " rest piers", box(4.0, 12.0, deck_y - 1.25 + 3.0, [at1(s * (h + 1.0), -3.0, 0) for s in (-1, 1)]), "stone")
        if abs(turn) < .01:
            bearings(B, name + " bearings", [(s * (h - .6), deck_y - 1.3, deck_y - .45, z) for s in (-1, 1) for z in (-4.2, 4.2)], w=1.0, d=1.0)
        B.last([n_ for n_ in list(B.D.build) if n_.startswith(name + " truss")] + [n_ for n_ in list(B.D.build) if n_.startswith(name + " deck")])
        return (-h - 3.0, h + 3.0)
    if kind == "lift":
        top = tower_top or deck_y + 6.0 + max(30.0, lift + 22.0)
        XT = h + 3.5; ZT = width / 2 + 1.0; yb = deck_y - .45 + lift
        _need(top - 9.2 - (yb + 12.0) > 1.0, f"{name}: the towers ({top}) are too low for a {lift} m lift")
        T = Lines()
        truss_span(T, -h, h, max(6, int(span / 8.5)), yb, lambda t: 9.0 + 3.0 * math.sin(math.pi * t), width / 2, "warren-v", inclined=True)
        T.flush(B, name + " span", {"chords": .8, "web": .45, "floor beams": .5, "bracing": .3}, mat, "the LIFT SPAN, a through truss between the towers")
        deck(B, name + " deck", -h + .5, h - .5, deck_y + lift, width - 1.0, depth=.45, walks=1.6, rail="iron")
        if lift > .01:
            # (a raised span is out of reach: its deck is no floor the walk must find)
            for n_ in [n_ for n_ in B.D.parts if n_.startswith(name + " deck")]:
                if B.D.parts[n_].pop("walked", None): B.D.parts[n_]["flatRoof"] = True
        P = Lines()
        for s in (-1, 1):
            B.add(f"{name} pier {s + 2}", box(12.0, 2 * ZT + 8.0, deck_y - 1.6 + 6.0, [at1(s * XT, -6.0, 0)]), "concrete")
            lattice_pier(P, s * XT, deck_y - 1.65, top, 6.0, 2 * ZT + 1.0, 6.0, 2 * ZT, step=6.0, portal=deck_y + HEADROOM["road"] + .5)
        truss_span(P, -XT + 3.0, XT - 3.0, max(6, int(span / 8)), top - 9.2, 9.2, ZT, "warren-v", through=False, inclined=False)
        P.flush(B, name + " towers", {"legs": .9, "lattice": .3, "chords": .8, "web": .45, "floor beams": .4, "bracing": .3}, mat,
                "the two lattice TOWERS joined at the top")
        B.add(name + " sheaves", box(3.0, 2 * ZT + 1.0, 2.2, [at1(s * XT, top - .05, 0) for s in (-1, 1)]), "steel2", "the sheave houses")
        ropes = [at1(s * (h - .3), yb - .6, z) for s in (-1, 1) for z in (-width / 2, width / 2)]
        B.add(name + " ropes", box(.3, .3, top + .3 - (yb - .6), ropes), "cable", "the lifting ropes, from the sheaves down to the span's end floor beams")
        cw_y = top - 14.0 - lift * .8
        B.add(name + " counterweight ropes", box(.3, .3, top + .3 - (cw_y + 8.0), [at1(s * XT, cw_y + 8.0, z * .55) for s in (-1, 1) for z in (-width / 2, width / 2)]), "cable")
        B.add(name + " counterweights", box(3.0, 3.0, 8.0, [at1(s * XT, cw_y, z * .55) for s in (-1, 1) for z in (-width / 2, width / 2)]), "concrete",
              "the counterweights hanging in the towers")
        if lift < .01:
            bearings(B, name + " bearings", [(s * (h - .3), deck_y - 1.6, yb, z) for s in (-1, 1) for z in (-width / 2, width / 2)], w=1.6, d=1.6)
        B.last([n_ for n_ in list(B.D.build) if n_.startswith(name + " span") or n_.startswith(name + " deck") or n_.startswith(name + " bearings")])
        return (-XT - 3.0, XT + 3.0)
    raise ValueError(f"movable kind {kind}")


def covered(B, name, span, deck_y, g, width=5.4, truss="lattice", walls="boards", wall_h=4.0, roof_pitch=35, windows=3, roof_mat="slate",
            mat="boards", truss_mat="timber2", about=None):
    """A COVERED BRIDGE of one `span` on stone abutments: two timber trusses (`truss`: lattice -- Town's --, howe,
    pratt, x) inside a house (`walls` boards, or open: posts and parapets under the eaves) with a gable roof, a boarded
    ceiling on its ties and gabled portals; the plank floor walked."""
    h = wall_h - .4
    T = Lines()
    n = max(6, int(span / 2.0))
    for z in (-(width / 2 - .35), width / 2 - .35):
        bot = [[-span / 2 + 1.0 + (span - 2.0) * k / n, deck_y - .65, z] for k in range(n + 1)]
        truss_face(T, bot, [[x, deck_y + h, z] for x, _, _ in bot], truss)
    T.flush(B, name + " truss", {"chords": .35, "web": .18}, truss_mat, f"the {truss.upper()} trusses inside the walls")
    for s in (-1, 1): abutment(B, f"{name} abutment {s + 2}", s * (span / 2 - .5), s, deck_y - .8, width, g=g, mat="stone", depth=5.0)
    B.add(name + " floor", box(span, width - .2, .3, [at1(0, deck_y - .3, 0)], walked=True), "timber", "the plank floor")
    covered_house(B, name + " house", -span / 2, span / 2, deck_y, width, wall_h=wall_h, roof_pitch=roof_pitch, walls=walls, mat=mat, roof_mat=roof_mat,
                  windows=windows, open_sides=(walls == "open"), about=about or "the HOUSE: walls and a roof keeping the trusses dry")
    return {"floor": deck_y}


def timber_arch(B, name, spans, pier, deck_y0, rise_deck, rise_arch, width, g, ends=(0.0, 0.0), end_y=None, mat="timber", pier_mat="stone",
                pier_d=12.0, pier_h=None, bents_every=7.0, about=None):
    """JAPANESE TIMBER ARCHES (Kintai-kyo's): the arches of `spans` on stone piers `pier` m thick, starting at x = -total/2
    (the end spans included): over each arch the walk rises `rise_deck` (a parabola, its steepest .6 at most or
    ValueError: the walk climbs it), the arch body's intrados `rise_arch` over its springing (the piers' tops), timber
    laminations shown on its faces; `ends` (left, right): flat-ish end spans on timber pile bents down to the banks at
    `end_y`. Returns the walk's height f(x)."""
    for s_ in spans: _need(2 * rise_deck / (s_ / 2) <= .62, f"{name}: a {s_} m arch rising {rise_deck} m is too steep to walk")
    total = sum(spans) + pier * (len(spans) + 1) + ends[0] + ends[1]
    x0 = -total / 2
    ys = deck_y0 - .6
    sp, pm, _ = layout(x0 + ends[0] + pier, spans, pier)
    pm = [sp[0][0] - pier / 2] + pm + [sp[-1][1] + pier / 2]
    ey = end_y if end_y is not None else deck_y0 - 2.5
    xe0, xe1 = x0, -x0
    def f(x):
        for xa, xb in sp:
            if xa <= x <= xb:
                u = (x - (xa + xb) / 2) / ((xb - xa) / 2); return deck_y0 + rise_deck * (1 - u * u)
        if x < pm[0] - pier / 2 and ends[0]:
            t = (x - xe0) / (pm[0] - pier / 2 - xe0); return ey + (deck_y0 - ey) * t + .8 * math.sin(math.pi * t)
        if x > pm[-1] + pier / 2 and ends[1]:
            t = (xe1 - x) / (xe1 - pm[-1] - pier / 2); return ey + (deck_y0 - ey) * t + .8 * math.sin(math.pi * t)
        return deck_y0
    lo, hi = (xe0 if ends[0] else pm[0] - pier / 2), (xe1 if ends[1] else pm[-1] + pier / 2)
    xs = [lo + (hi - lo) * k / 240 for k in range(241)]
    B.add(name + " walk", screen([(x, f(x) - .3) for x in xs] + [(x, f(x)) for x in xs[::-1]], width, [at1(0, 0, width / 2)], walked=True), "boards",
          "the walk over the arches, rising and falling with them")
    for i, (xa, xb) in enumerate(sp):
        c = (xa + xb) / 2; hh = (xb - xa) / 2
        intr = [(c + hh * (k / 10 - 1), ys + rise_arch * (1 - (k / 10 - 1) ** 2)) for k in range(21)]
        topl = [(x, f(x) - .28) for x in [xb - (xb - xa) * k / 20 for k in range(21)]]
        B.add(f"{name} arch {i + 1}", screen(intr + topl, width - .3, [at1(0, 0, (width - .3) / 2)]), mat,
              about or "the ARCHES: laminated timber built without nails, on the stone piers" if i == 0 else None)
        B.add(f"{name} arch {i + 1} beams", screen([(x, y + .02) for x, y in intr] + [(x, y + .65) for x, y in intr[::-1]], .12,
                                                  [at1(0, 0, width / 2 - .02), at1(0, 0, -width / 2 + .14)]), "dark")
    for i, x in enumerate(pm):
        y0 = foot(g, x, pier) if pier_h is None else ys - pier_h
        B.add(f"{name} pier {i + 1}", prism(cutwater_plan(pier, pier_d, pier * .9, "pointed"), ys + .05 - y0, [at1(x, y0, 0)], batter={"out": .8}), pier_mat,
              "the stone PIERS, their cutwaters pointed both ways" if i == 0 else None)
    for s, L in ((-1, ends[0]), (1, ends[1])):
        if not L: continue
        xp = pm[0] if s < 0 else pm[-1]
        bx = [xp + s * (pier / 2 + 1.5 + (L - 2.5) * k / max(1, round(L / bents_every))) for k in range(round(L / bents_every) + 1)]
        trestle_bents(B, f"{name} piles {s + 2}", bx, [f(x) - .25 for x in bx], g, width - .6, posts=4, batter=.05, mat="timber2", post_w=.35,
                      about="the end spans on timber piles" if s > 0 else None)
    railing(B, name + " railing", lo, hi, 0, [width / 2 - .1, -width / 2 + .1], "timber", 1.0, mat=mat, yfn=f)
    B.last([n for n in list(B.D.build) if n.startswith(name + " arch")] + [n for n in list(B.D.build) if n.startswith(name + " walk") or n.startswith(name + " railing")])
    return f


def trestle(B, name, x0, x1, deck_y, g, every=6.0, width=6.0, posts=4, batter=.12, tracks=1, deck_w=4.0, mat="timber2", about=None):
    """A TIMBER TRESTLE from x0 to x1: bents every `every` m (posts, battered, X-braced in storeys) wherever the ground
    is 2.5 m under the caps, stringers on their caps, the deck (track) on the stringers, abutments at both ends"""
    caps = deck_y - .75
    xs = [x0 + 3.0 + every * k for k in range(int((x1 - x0 - 6.0) / every) + 1)]
    xs = [x for x in xs if caps - g(x) > 2.5]
    _need(xs, f"{name}: the ground is never 2.5 m under the deck: no bents")
    trestle_bents(B, name + " bents", xs, [caps] * len(xs), g, width, posts=posts, batter=batter, mat=mat, post_w=.4,
                  about=about or "the BENTS, battered posts X-braced in storeys")
    B.add(name + " stringers", box(x1 - x0 + 4.0, 3.0, .45, [at1((x0 + x1) / 2, caps, 0)]), mat, "the stringers on the bents' caps")
    for s, x in ((-1, x0), (1, x1)): abutment(B, f"{name} abutment {s + 2}", x + s * 2.0, s, caps, 4.0, g=g, mat="stone", depth=4.0)
    deck(B, name + " deck", x0 - 6.0, x1 + 6.0, deck_y, deck_w, depth=.35, rail="timber", tracks=tracks, mat="timber")
    return {"caps": caps}
