"""THE GENERATORS' COMMON KIT: what every code/tools/archgen script used to write out for itself.

A generator builds one definition (assets/architecture/*.json): a dict of named parts and the order they are built
in. `Doc` holds the two and refuses a name given twice (two parts silently merged were a bug more than once); its
helpers make the parts every building has -- a component placed, a run of floor slabs, an opening. The geometry
helpers are the arithmetic the scripts kept copying: cutting a rectangle round holes (`tiles`), cutting long pieces
short (`split`), which `side` of a range faces away from a court (`side_away`), the muqarnas cells under an iwan's
hood. Numbers are rounded to 0.1 mm (`r4`) as they are written, so a definition reads cleanly and diffs quietly.

    from kit import Doc, r4, Q, op, door, POINTED
    D = Doc()
    D.add("hall", {...}, about="...")
    D.write("assets/architecture/x.json", name="X", about="...")
"""
import os, json, math
import solids

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
Q = math.pi / 2
r4 = lambda v: round(v, 4)

# ---- arch heads --------------------------------------------------------------------------------------------------
POINTED = {"profile": "pointed", "spread": .5}         # the Persian / Ottoman four-centred proportion
FLAT = {"profile": "flat"}
ROUND = {"profile": "semicircular"}
def horseshoe(over=.3): return {"profile": "horseshoe", "over": over}
def lobed(lobes=5, over=0.0, **kw): return {"profile": "lobed", "lobes": lobes, "over": over, **kw}


def op(at, w, sill, spr, head=POINTED, glass=None, **kw):
    """an opening along a face: centred `at`, `w` wide, from `sill` to its `spr`inging, under `head`"""
    d = {"at": r4(at), "width": r4(w), "sill": r4(sill), "springing": r4(spr), "head": head, **kw}
    if glass is not None: d["glass"] = glass
    return d


def door(at=0, w=1.6, h=2.6, head=POINTED, glass=False):
    """a doorway: an opening from the floor, centred `at`, `w` wide, springing at `h`; `glass` None writes no glass key"""
    return op(at, w, 0, h, head, glass=glass)


def stacked(ops, y0=0.0):
    """openings (`op`) of several storeys in one wall as its `tiers`: cut level wherever one would stand over another, each
    tier's heights from its own foot; `y0` added to every height first (a wall that starts under its floor)"""
    ops = sorted(({**o, "sill": o["sill"] + y0, "springing": o["springing"] + y0} for o in ops), key=lambda o: o["sill"])
    over = lambda a, b: abs(a["at"] - b["at"]) < (a["width"] + b["width"]) / 2 + .05
    tiers, foot = [], 0.0
    while True:
        cut = min((b["sill"] for b in ops for a in ops if a["sill"] < b["sill"] and over(a, b)), default=None)
        here = [o for o in ops if cut is None or o["sill"] < cut]
        t = {"openings": [{**o, "sill": r4(o["sill"] - foot), "springing": r4(o["springing"] - foot)} for o in here]}
        if cut is None: return tiers + [t]
        tiers.append({"h": r4(cut - .1 - foot), **t}); foot = cut - .1; ops = [o for o in ops if o["sill"] >= cut]


def comp(use, params, at, **kw):
    """a `component` part: the definition `use` (a path under assets/architecture) placed at each of `at`"""
    return {"type": "component", "use": use, "params": params, "at": at, **kw}


def at(x, y, z, yaw=0.0):
    return [r4(x), r4(y), r4(z), r4(yaw)]


def wall_at(x, y, z, yaw, t):
    """the placement of a `wall` t thick CENTRED on the line through (x, z): a wall stands behind its face -- its local
    z runs from -t to 0 (build.js straightAt) -- unlike a box or an arch, which straddle theirs"""
    return at(x + t / 2 * math.sin(yaw), y, z + t / 2 * math.cos(yaw), yaw)


class Doc:
    """one definition being built: its parts by name, and the order they are built in"""

    def __init__(self):
        self.parts, self.build = {}, []

    def add(self, name, d, about=None):
        if name in self.parts: raise KeyError(f"part {name!r} given twice")
        if about: d = {**d, "_about": about}
        self.parts[name] = d
        self.build.append(name)
        return name

    def comp(self, name, use, params, places, about=None, **kw):
        return self.add(name, comp(use, params, places, **kw), about)

    def first(self, names):
        """build these before everything else (a platform, the ground: what the rest stands on)"""
        for n in names: self.build.remove(n)
        self.build[:0] = list(names)

    def slabs(self, name, rects, y, h=.3, about=None, place=None, **kw):
        """floor (or roof) slabs over rectangles (x0, z0, x1, z1), one instanced box part per size; `place(x, y, z)` the
        placement of a slab's middle when the rectangles are in a frame of their own (a building turned off the axes)"""
        place = place or at
        groups = {}
        for a, b, c, e in rects:
            groups.setdefault((r4(c - a), r4(e - b)), []).append(place((a + c) / 2, y, (b + e) / 2))
        out = []
        for k, ((w, l), places) in enumerate(sorted(groups.items())):
            out.append(self.add(name if k == 0 else f"{name} {k + 1}", {"type": "box", "width": w, "length": l, "height": h, "at": places, **kw},
                                about if k == 0 else None))
        return out

    def write(self, rel, name, about, params=None, **extra):
        doc = {"name": name, "_about": about, "params": params or {"detail": 4}, **extra, "build": self.build, "parts": self.parts}
        write_json(rel, doc)
        print(f"{rel}: {len(self.parts)} parts")
        return doc


def write_component(name, doc):
    """assets/architecture/components/<name>.json (thai, javanese), saying so"""
    rel = os.path.join("assets", "architecture", "components", name + ".json")
    write_json(rel, doc)
    print("wrote", rel, len(doc["parts"]), "parts")


def parts_build():
    """a fresh definition's (parts, build, add) for a script that writes its own dict: Doc's, so a name given twice
    raises (add returns the name)"""
    D = Doc()
    return D.parts, D.build, D.add


def write_json(rel, obj, indent=1, ensure_ascii=True):
    """obj as JSON at `rel` (from the repo's root, or absolute), indented, a newline at its end"""
    if solids.brief(rel): solids.write(os.path.join(ROOT, rel), obj); return   # (a building: said briefly, a line to a part)
    full = os.path.join(ROOT, rel); from grown import bare; obj = bare(full, obj)
    with open(full + ".new", "w") as f:
        json.dump(obj, f, indent=indent, ensure_ascii=ensure_ascii)
        f.write("\n")
    os.replace(full + ".new", full)   # (whoever reads meanwhile gets the old one whole)


# ---- rectangles --------------------------------------------------------------------------------------------------
def tiles(x0, z0, x1, z1, holes):
    """the rectangle (x0, z0, x1, z1) less the rectangular holes, as rectangles: cut on every hole's edges, the free
    cells of each row run together"""
    xs = sorted({x0, x1, *[c for h in holes for c in (h[0], h[2]) if x0 < c < x1]})
    zs = sorted({z0, z1, *[c for h in holes for c in (h[1], h[3]) if z0 < c < z1]})
    out = []
    for j in range(len(zs) - 1):
        run = None
        for i in range(len(xs) - 1):
            mx, mz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            free = not any(h[0] < mx < h[2] and h[1] < mz < h[3] for h in holes)
            if free and run is None: run = xs[i]
            if (not free or i == len(xs) - 2) and run is not None:
                out.append((run, zs[j], xs[i + 1] if free else xs[i], zs[j + 1])); run = None
    return out


def split(rects, m=16.0):
    """cut every rectangle into pieces no longer than m (no one triangle of a floor vast)"""
    out = []
    for a, b, c, d in rects:
        nx, nz = max(1, math.ceil((c - a) / m - 1e-6)), max(1, math.ceil((d - b) / m - 1e-6))
        for i in range(nx):
            for j in range(nz):
                out.append((a + (c - a) * i / nx, b + (d - b) * j / nz, a + (c - a) * (i + 1) / nx, b + (d - b) * (j + 1) / nz))
    return out


def side_away(path, c):
    """the `side` of a range whose OUT looks away from the point c (range.js: the right of a segment is (-e.z, e.x))"""
    (x0, z0), (x1, z1) = path[0], path[1]
    ex, ez = x1 - x0, z1 - z0
    return "right" if (-ez) * (c[0] - (x0 + x1) / 2) + ex * (c[1] - (z0 + z1) / 2) < 0 else "left"


# ---- profiles' arithmetic (as profiles.js strikes them) ----------------------------------------------------------
from shapes import onion_height as onion_h  # how tall an onion of half-width a stands over its springing (one formula, shapes.py)


def pointed_h(a, spread):
    return a * math.sqrt(1 + 2 * spread)


def horseshoe_h(a, over):
    """the crown of a horseshoe of half-width a over its springing: its centre `over` half-widths up, through the springing"""
    return a * over + math.hypot(a, a * over)


# ---- muqarnas ----------------------------------------------------------------------------------------------------
def muqarnas(X, Z, yaw, w, s, it, tiers=None, rise=1.35):
    """the stalactite hood of an iwan: tiers of little cells hung under its half dome, each a block turned to the
    middle, drawing in and climbing as the vault does -- ending in the small crown. (X, Z, yaw): the `portal`'s
    placement; w s it its opening's width, springing and inset. Returns the cells' placements."""
    tiers = tiers or ((7, 9, 11, 13, 15, 17) if w >= 9 else (5, 7, 9, 11, 13))
    r = w / 2 + .05; zc = w / 2 + it; out = []; n = len(tiers); c, sn = math.cos(yaw), math.sin(yaw)
    for k, m in enumerate(tiers[::-1]):
        f = (k + .35) / (n + .4); phi = f * math.pi / 2 * .94
        rr, y = r * math.cos(phi), s + r * rise * math.sin(phi)
        for j in range(m):
            th = -math.pi / 2 * .96 + math.pi * .96 * (j + (.5 if k % 2 else .0) + (0 if k % 2 else .5)) / m
            lx, lz = (rr - .2) * math.sin(th), zc - (rr - .2) * math.cos(th)
            out.append([r4(X + c * lx + sn * lz), r4(y), r4(Z - sn * lx + c * lz), r4(yaw + th)])
    return out


def muqarnas_dome(rings=(28, 24, 20, 16, 12, 8), top=.86):
    """the cells of a MUQARNAS DOME (the Nasrid qubba's: the Two Sisters', the Abencerrajes') in a unit hemisphere --
    radius 1, springing at 0: ring k of `rings` cells at elevation k/len * `top` of a quarter turn, every other ring
    turned half a cell, each cell facing the middle. Returns (x, y, z, yaw) in units of the radius: a component scales
    them by its own (as expressions), so one list serves every size."""
    out, n = [], len(rings)
    for k, m in enumerate(rings):
        phi = (k + .5) / n * top * math.pi / 2
        rr, y = math.cos(phi), math.sin(phi)
        for j in range(m):
            th = 2 * math.pi * (j + (.5 if k % 2 else 0)) / m
            out.append((rr * math.sin(th), y, rr * math.cos(th), th))
    return out


def muqarnas_box(w, places, about="the stalactite cells under its half dome"):
    """the part the cells of a hood `w` wide are drawn as"""
    return {"type": "box", "width": r4(w * .1), "length": r4(w * .06), "height": r4(w * .085), "at": places, "_about": about}


# ---- planting ----------------------------------------------------------------------------------------------------
# KINDS of tree a court is planted with, as parts: (trunk radius, trunk height to the crown, crown radius). Each kind is
# a pair of instanced parts -- trunks and crowns -- so a court of two hundred trees costs four draws.
TREES = {"palm": (.28, 8.0, 2.7), "orange": (.12, 1.4, 1.5), "cypress": (.18, 1.2, .85), "pine": (.24, 3.4, 3.4), "broadleaf": (.3, 2.6, 3.8)}


def plant(D, kind, pts, name=None, about=None):
    """trees of one `kind` at the points (x, y, z), each turned its own way (the golden angle: no two alike). The parts
    are "<name> trunks" and "<name> crowns" ("fronds" on a palm, "foliage" and "spires" on a cypress), `name` the kind's
    own by default: what a finish's rules name them by"""
    name = name or kind
    turn = lambda k: r4((k * 2.39996) % (2 * math.pi))
    at_ = lambda dy=0.0: [[r4(x), r4(y + dy), r4(z), turn(k)] for k, (x, y, z) in enumerate(pts)]
    tr, th, cr = TREES[kind]
    if kind == "palm":
        D.add(f"{name} trunks", {"type": "column", "radius": tr, "height": th + .4, "sides": 6, "taper": .8, "at": at_()}, about or "date palms' trunks")
        D.add(f"{name} fronds", {"type": "loft", "axis": "y", "sides": 16, "at": at_(th),
                                 "sections": [{"s": -.9, "a": .25, "b": .25, "n": .6}, {"s": .3, "a": r4(cr * .7), "b": r4(cr * .7), "n": .55},
                                              {"s": .8, "a": cr, "b": cr, "n": .45}, {"s": 1.2, "a": r4(cr * .6), "b": r4(cr * .6), "n": .5}, {"s": 1.5, "a": .2, "b": .2}]},
              "their crowns of fronds, arching out and down")
    elif kind == "orange":
        D.add(f"{name} trunks", {"type": "column", "radius": tr, "height": th + .3, "sides": 6, "taper": .75, "at": at_()}, about or "orange trees' trunks")
        D.add(f"{name} crowns", {"type": "dome", "sides": 16, "radius": cr, "thickness": 0, "head": {"profile": "bell", "waist": .98, "lift": .5}, "at": at_(th)},
              "their round dark crowns")
    elif kind == "cypress":
        D.add(f"{name} trunks", {"type": "column", "radius": tr, "height": th, "sides": 6, "taper": .8, "at": at_()}, about or "cypresses' trunks")
        D.add(f"{name} foliage", {"type": "column", "radius": cr, "height": 3.0, "sides": 14, "taper": 1.25, "at": at_(th - .2)}, "a dark flame, swelling from its foot ...")
        D.add(f"{name} spires", {"type": "column", "radius": r4(cr * 1.25), "height": 7.5, "sides": 14, "taper": .06, "at": at_(th + 2.8)}, "... drawn up to its tip")
    elif kind == "pine":
        # (the Aleppo pine of Greek hillsides, 2026-12-22: a leaning grey trunk and a broad, flat-topped, open crown --
        #  two lumps of foliage on one, so no two read alike as they turn)
        D.add(f"{name} trunks", {"type": "column", "radius": tr, "height": th + 1.0, "sides": 5, "taper": .55, "at": at_()}, about or "Aleppo pines' trunks")
        D.add(f"{name} crowns", {"type": "loft", "axis": "y", "sides": 6, "at": at_(th),
                                 "sections": [{"s": 0, "a": r4(cr * .5), "b": r4(cr * .4)}, {"s": 1.0, "a": cr, "b": r4(cr * .85), "u": .4},
                                              {"s": 2.4, "a": r4(cr * .9), "b": r4(cr * .75), "u": .2}, {"s": 3.3, "a": r4(cr * .35), "b": r4(cr * .3)}]},
              "their broad open crowns, flat on top")
    elif kind == "broadleaf":
        # (oak, ash, sycamore of a northern wood, 2026-12-22 (Mont-Saint-Michel's north slope): a short trunk and a full
        #  round crown, a little flattened and lopsided, seven-sided -- as cheap as the pine)
        D.add(f"{name} trunks", {"type": "column", "radius": tr, "height": th + 1.2, "sides": 4, "taper": .6, "at": at_()}, about or "the trees' trunks")
        D.add(f"{name} crowns", {"type": "loft", "axis": "y", "sides": 6, "at": at_(th),
                                 "sections": [{"s": 0, "a": r4(cr * .45), "b": r4(cr * .4)}, {"s": 1.6, "a": cr, "b": r4(cr * .88), "u": .3},
                                              {"s": 4.4, "a": r4(cr * .8), "b": r4(cr * .7), "u": .1}, {"s": 6.0, "a": r4(cr * .15), "b": r4(cr * .13)}]},
              "their full round crowns")
    else:
        raise KeyError(kind)


def hedges(D, name, rects, y, h=1.1, about=None):
    """clipped hedges (myrtle, box) along rectangles (x0, z0, x1, z1): the Court of the Myrtles' two beds"""
    return D.slabs(name, rects, y, h=h, about=about)


# ---- helpers for generators that keep their own add(name, part) (not a Doc): pass it first ----------------------
def finial(add, name, x, y, z, h, about=None, balls=(.4,)):
    """the gilt finial on a dome's crown: a spike `h` tall from (x, y, z) and a ball at each fraction of h in `balls`
    (imam_mosque, sheikh_zayed: one at .4; qasr_al_nur: two)"""
    d = {"type": "column", "radius": r4(h * .045), "height": h, "sides": 8, "taper": .3, "at": [[r4(x), r4(y), r4(z), 0]]}
    if about: d["_about"] = about
    add(name, d)
    add(name + " ball", {"type": "column", "radius": r4(h * .1), "height": r4(h * .14), "sides": 10, "taper": .5,
                         "at": [[r4(x), r4(y + h * b), r4(z), 0] for b in balls]})


def line_wall(add, name, a, b, t, y0, h, tiers, about=None, **kw):
    """a wall inside on the middle line a -> b (x, z), `tiers` its openings ([{h, openings}]), placed by
    geom.wall_line_at (aurea, st_pauls); returns what add returns"""
    from geom import wall_line_at
    L, at_ = wall_line_at(a, b, t, y0)
    d = {"type": "wall", "width": r4(L), "height": r4(h), "thickness": t, "tiers": tiers, "at": [at_], **kw}
    if about: d["_about"] = about
    return add(name, d)


# ---- rough stones (2026-12-20, stonehenge.py) ---------------------------------------------------------------------
def yaw_along(dx, dz):
    """the placement yaw that lays a part's local +x along the plan direction (dx, dz) (x' = x cos + z sin, z' = -x sin + z cos)"""
    return math.atan2(-dz, dx)


def rough_stone(w, t, h, seed=0, sink=0.4, n=3.0, taper=0.85, top=0.9, rough=0.06, sides=16, flat_top=True, **kw):
    """a STANDING STONE as a `loft` up y: w wide (local x), t thick (local z), h over the ground, its foot `sink` under it;
    a rounded box (superellipse `n`) narrowing to `taper` of its width at the head, the head's corners rounded off to
    `top` of it, each section nudged by `rough` (a share of the size) from the seeded draw -- no two alike. `flat_top`:
    the head a level face (a lintel sits on it), else drawn in to a blunt crown (an unshaped boulder, the Heel Stone)"""
    import random
    R = random.Random(seed)
    j = lambda: 1 + R.uniform(-rough, rough)
    fr = [(-sink, 1.0), (0.0, 1.0), (h * .35, .98), (h * .7, (1 + taper) / 2), (h * (.94 if flat_top else .82), taper)]
    secs = []
    for s, f in fr:
        a = w / 2 * f * j(); b = t / 2 * (0.5 + 0.5 * f) * j()
        secs.append({"s": r4(s), "u": r4(w * rough * .5 * R.uniform(-1, 1)), "v": r4(t * rough * .5 * R.uniform(-1, 1)),
                     "a": r4(a), "a2": r4(a * j()), "b": r4(b), "b2": r4(b * j()), "n": n})
    last = secs[-1]
    if flat_top:
        secs.append({**last, "s": r4(h), "a": r4(last["a"] * top), "a2": r4(last["a2"] * top), "b": r4(last["b"] * top), "b2": r4(last["b2"] * top)})
    else:
        secs.append({**last, "s": r4(h), "a": r4(last["a"] * .35), "a2": r4(last["a2"] * .35), "b": r4(last["b"] * .4), "b2": r4(last["b2"] * .4), "n": 2.2})
    return {"type": "loft", "axis": "y", "sides": sides, "sections": secs, **kw}


def lying_stone(L, w, t, seed=0, sink=0.12, n=3.0, rough=0.08, sides=14, broken=False, **kw):
    """a FALLEN STONE as a `loft` along local x: L long, w wide (local z), t thick (up), sunk `sink` into the turf; its
    ends drawn in (one end square, as broken, if `broken`)"""
    import random
    R = random.Random(seed)
    j = lambda: 1 + R.uniform(-rough, rough)
    secs = []
    for f, g in ((-.5, .55 if not broken else .92), (-.42, .92), (-.15, 1.0), (.15, .97), (.42, .88), (.5, .5)):
        a = w / 2 * g * j(); b = t / 2 * (0.55 + 0.45 * g) * j()
        secs.append({"s": r4(L * f), "u": r4(w * rough * .4 * R.uniform(-1, 1)), "v": r4(t / 2 - sink),
                     "a": r4(a), "a2": r4(a * j()), "b": r4(b), "b2": r4(b * j()), "n": n})
    return {"type": "loft", "axis": "x", "sides": sides, "sections": secs, **kw}


# ---- torons (2026-12-20, djenne.py) -------------------------------------------------------------------------------
def torons(a, b, ys, away, every=1.1, ends=0.6, out=0.6, embed=0.3, t=0.11, inset=None, stagger=False, skip=None):
    """the TORONS of a Sahel mud building (Djenne, Timbuktu, Agadez, Mopti; the Sudano-Sahelian style): ROWS OF SHORT PALM
    STICKS standing out of a wall -- scaffolding for the yearly re-plastering, and a carved texture. Returns the sticks'
    placements, for ONE instanced `toron_part` (a few hundred sticks are one draw).
      a, b: the wall's outer face on the plan, (x, z) to (x, z); `away`: a point (x, z) on the wall's inner side -- the sticks
      point away from it; ys: the rows' heights (the frame's); every: the spacing along a row, `ends` kept clear at both
      ends; out: how far a stick stands out of the face, `embed` how far it is set into it (so the wall carries it);
      inset(y): how far the face has drawn in at height y (a battered wall: a prism's `batter` out at its foot -- see
      batter_inset); stagger: every other row moved half a step; skip(u, y): True to leave a stick out (u along a -> b,
      a doorway, a tower in front)."""
    (x0, z0), (x1, z1) = a, b
    L = math.hypot(x1 - x0, z1 - z0); ex, ez = (x1 - x0) / L, (z1 - z0) / L
    nx, nz = ez, -ex                                         # (a normal; turned to point away from `away`)
    if nx * (away[0] - (x0 + x1) / 2) + nz * (away[1] - (z0 + z1) / 2) > 0: nx, nz = -nx, -nz
    yaw = math.atan2(nx, nz)                                 # (a box's local +z along the normal: z' = (sin, cos) of the yaw)
    span = L - 2 * ends
    n = max(1, int(span / every + 1e-6) + 1)
    step = span / (n - 1) if n > 1 else 0
    mid = (out - embed) / 2
    places = []
    for k, y in enumerate(ys):
        sh = step / 2 if stagger and k % 2 and n > 1 else 0
        for i in range(n - (1 if sh else 0)):
            u = ends + i * step + sh
            if skip and skip(u, y): continue
            d = mid - (inset(y) if inset else 0)
            places.append([r4(x0 + ex * u + nx * d), r4(y - t / 2), r4(z0 + ez * u + nz * d), r4(yaw)])
    return places


def toron_part(places, out=0.6, embed=0.3, t=0.11, about="torons: rows of palm sticks standing out of the mud walls"):
    """the part the `torons` placements are drawn as: a squared stick t thick, out + embed long, its middle on its place"""
    return {"type": "box", "width": t, "length": r4(out + embed), "height": t, "at": places, "_about": about}


def batter_inset(H, out, y0=0.0, power=1.0):
    """a battered prism's face (`batter` out at its foot, H tall, standing at y0): how far it has drawn in from its foot's
    line at height y -- for `torons(inset=...)` on a battered wall, a tower"""
    return lambda y: out * (1 - (1 - min(1.0, max(0.0, (y - y0) / H))) ** power)


def ribbed_dome(add, name, places, R, Hd, bulge=1.12, neck=.45, ribs=28, drum_out=.35, finial=1.6, about=None):
    """a TIMURID MELON DOME (the Registan's, Gur-e-Amir's, Bibi-Khanym's): at each of `places` (x, y, z, yaw) a drum
    `Hd` tall, R + drum_out round, and on it the bulbous dome (onion `bulge`, `neck`) of half-width R, `ribs` ribs laid
    on it (a `ribs` part: the melon's flutes) and a slim finial on its tip (`finial` tall; 0 for none). Parts: "<name>
    drum", "<name>", "<name> ribs", "<name> finial". Returns (the drum's part, the dome's parts, the tip over y)."""
    at = lambda p, dy: [r4(p[0]), r4(p[1] + dy), r4(p[2]), r4(p[3] if len(p) > 3 else 0)]
    add(f"{name} drum", {"type": "prism", "plan": {"sides": 24, "radius": r4(R + drum_out)}, "height": Hd, "flatRoof": True,
                         "at": [at(p, 0) for p in places], **({"_about": about} if about else {})})
    add(name, {"type": "dome", "radius": R, "thickness": 0, "sides": ribs, "head": {"profile": "onion", "bulge": bulge, "neck": neck},
               "at": [at(p, Hd) for p in places]})
    add(f"{name} ribs", {"type": "ribs", "on": name, "count": ribs, "width": r4(2 * math.pi * R / ribs * .55), "depth": r4(R * .07)})
    top = Hd + onion_h(R, bulge, neck)
    if finial:
        add(f"{name} finial", {"type": "column", "radius": .12, "height": finial, "sides": 8, "at": [at(p, top - .3) for p in places]})
    return f"{name} drum", [name, f"{name} ribs"], top


def index_add(*entries, lock_path="/home/martin/store/apps/multiverse/temp/index.lock"):
    """add (category, path) entries -- ("Architecture", "architecture/x"), ("Finishes", "finishes/x") -- to
    assets/index.json if they are not there, under the lock every generator takes (other writers edit the file too).
    Returns whether anything was added."""
    import fcntl
    p = os.path.join(ROOT, "assets", "index.json")
    os.makedirs(os.path.dirname(lock_path), exist_ok=True)
    with open(lock_path, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            idx = json.loads(open(p).read()); changed = False
            cats = {c["name"]: c for c in idx["categories"]}
            for cat, path in entries:
                if path not in cats[cat]["paths"]: cats[cat]["paths"].append(path); changed = True
            if changed:
                with open(p + ".new", "w") as f: json.dump(idx, f, indent=2, ensure_ascii=False); f.write("\n")
                os.replace(p + ".new", p)   # (never half written: others read it meanwhile)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
    return changed


def arch_outline(w, h, n=8):
    """a round-headed opening's outline, w wide and h to its crown, its foot's middle at the origin ([u, v] points, for a
    `sweep` profile: a door or niche drawn as a flat panel -- its path a short run out of the face, placed by `at`)"""
    a = w / 2; spring = max(0.0, h - a)
    pts = [[-a, 0.0], [a, 0.0], [a, spring]]
    pts += [[a * math.cos(math.pi * k / n), spring + a * math.sin(math.pi * k / n)] for k in range(1, n)]
    pts += [[-a, spring]]
    return [[r4(u), r4(v)] for u, v in pts]


def star_plan(n, r_out, r_in, rot=0.0, cx=0.0, cz=0.0):
    """(2026-12-21) a STAR's plan, n points: [[x, z], ...] alternating r_out (the points) and r_in (the re-entrant
    angles), the first point at angle `rot` from +z -- a bastioned fort's trace (Fort Wood under the Statue of Liberty,
    Palmanova, a star redoubt), a star-shaped bed or pool"""
    out = []
    for k in range(2 * n):
        a = rot + math.pi * k / n
        r = r_out if k % 2 == 0 else r_in
        out.append([round(cx + r * math.sin(a), 4), round(cz + r * math.cos(a), 4)])
    return out


def spike_loft(L, elev, r0, start=0.0, sides=8, n=2.0):
    """A TAPERED SPIKE as a loft along +z (2026-12-21, Liberty's crown rays): from `start` out, rising at `elev` degrees,
    `L` long, `r0` its half-width at the root, coming to a point; place it with yaw instances round its root's centre
    (a crown's rays, a sunburst, thorns). Its sections stretched up by the rise, so its cut across z stays r0 wide."""
    e = math.radians(elev); cz, sy = math.cos(e), math.sin(e)
    k = 1.0 / max(cz, 0.2)
    secs = []
    for t, f in ((0.0, 1.0), (0.35, 0.72), (0.7, 0.38), (1.0, 0.02)):
        secs.append({"s": r4(start + L * cz * t), "u": 0, "v": r4(L * sy * t), "a": r4(r0 * f), "b": r4(r0 * f * k), "n": n})
    return {"type": "loft", "axis": "z", "sides": sides, "sections": secs}


def cross_plan(w, arm, cx=0.0, cz=0.0):
    """(2026-12-21) a GREEK CROSS's plan: arms `arm` wide reaching w/2 from the middle each way -- [[x, z], ...] for a
    prism's plan.points (Bete Giyorgis, a cross-plan tower's stage, a cruciform pier)"""
    a, h = arm / 2, w / 2
    pts = [(a, h), (-a, h), (-a, a), (-h, a), (-h, -a), (-a, -a), (-a, -h), (a, -h), (a, -a), (h, -a), (h, a), (a, a)]
    return [[r4(cx + x), r4(cz + z)] for x, z in pts]


def talud_tablero(add, name, places, w, d, tiers, talud=2.2, tablero=1.6, slope_out=1.2, about=None):
    """(2026-12-21) the TALUD-TABLERO of Teotihuacan: `tiers` stages, each a sloping TALUD (a battered prism, its foot
    slope_out wider each side) under an upright TABLERO, a panel framed top and bottom by projecting rims (its middle set
    0.15 back): w by d at the foot, each stage stepping in by slope_out + 0.8. One part per element per stage, instanced
    at `places` ([x, y, z, yaw]). Returns (the parts' names, the top's height over the foot, the top's w and d)."""
    names, y = [], 0.0
    for k in range(tiers):
        tw, td = w - 2 * slope_out - k * 2 * (slope_out + .8), d - 2 * slope_out - k * 2 * (slope_out + .8)
        at = lambda dy: [[p[0], r4(p[1] + y + dy), p[2], p[3] if len(p) > 3 else 0] for p in places]
        names.append(add(f"{name} talud {k + 1}", {"type": "prism", "plan": {"rect": [r4(tw), r4(td)]}, "height": r4(talud),
                                                    "batter": {"out": r4(slope_out)}, "flatRoof": True, "at": at(0)},
                         about=about if k == 0 else None))
        y += talud
        rim = tablero * .22
        for j, (dy, h, o) in enumerate(((0, rim, .35), (rim, tablero - 2 * rim, .2), (tablero - rim, rim, .35))):
            names.append(add(f"{name} tablero {k + 1}" + ("" if j == 1 else " rim" if j == 0 else " rim top"),
                             {"type": "box", "width": r4(tw + 2 * o), "length": r4(td + 2 * o), "height": r4(h), "flatRoof": True, "at": at(dy)}))
        y += tablero
        w_top, d_top = tw + .7, td + .7
    return names, r4(y), r4(w_top), r4(d_top)


def merlon_ring(add, name, rect, y, cx=0.0, cz=0.0, h=1.6, mw=1.0, step=2.4, t=.6, about=None):
    """(2026-12-21) MERLONS along a rectangle's edges (rect [w, d], their foot at y): blocks mw wide, `step` apart, `t`
    thick -- a Polish attic's crenels, a Stalinist setback's parapet, a Maghreb wall's head. One box part."""
    W, Dd = rect; pts = []
    for sx, L, along in ((1, W, "x"), (1, Dd, "z")):
        n = max(1, int(L // step))
        for i in range(n + 1):
            u = -L / 2 + mw / 2 + (L - mw) * i / n
            if along == "x":
                pts += [[r4(cx + u), r4(y), r4(cz + s * (Dd / 2 - t / 2)), 0] for s in (-1, 1)]
            else:
                pts += [[r4(cx + s * (W / 2 - t / 2)), r4(y), r4(cz + u), r4(math.pi / 2)] for s in (-1, 1)]
    return add(name, {"type": "box", "width": mw, "length": t, "height": h, "at": pts}, about)


def blob_loft(rx, ry, rz, sides=8, n=2.0):
    """AN ELLIPSOID as a loft along x (2026-12-21, Persepolis's carved eyes, cheeks, nostrils): rx, ry, rz its half-axes,
    centred on the placement; place copies with `at` (a carved feature on a head, a boss)"""
    secs = [{"s": r4(rx * t), "u": 0, "v": 0, "a": r4(rz * f), "b": r4(ry * f), "n": n}
            for t, f in ((-1.0, 0.08), (-0.7, 0.71), (0.0, 1.0), (0.7, 0.71), (1.0, 0.08))]
    return {"type": "loft", "axis": "x", "sides": sides, "sections": secs}


def horn_loft(pts, r0, r1=0.02, axis="z", sides=8, smooth=2, even=False):
    """A ROUND TAPERING HORN (or tusk, tendril) through `pts` [(x, y, z), ...] -- monotonic along `axis` (strictly
    increasing, or strictly decreasing: then it is skinned from the tip back, the radii still root to tip) -- `r0` thick at
    its root (the first point) to `r1` at its tip, the radius falling with the length along the path (2026-12-21,
    Persepolis's bulls); its sections are cut across the axis, so a path that leans far off it thins: keep it within ~50
    deg, or say `even` (the cut widened by the lean at each point, so the tube keeps its round thickness to ~70 deg)"""
    ax = "xyz".index(axis)
    uv = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]                     # (the loft's u, v for each axis, as part_loft maps them)
    L = [0.0]
    for p, q in zip(pts, pts[1:]): L.append(L[-1] + math.dist(p, q))
    secs = []
    for i, (p, l) in enumerate(zip(pts, L)):
        r = r0 + (r1 - r0) * l / L[-1]
        a = b = r
        if even:                                                    # (the tangent there: its lean off the axis, in u and in v)
            p0, p1 = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            ds = abs(p1[ax] - p0[ax]) or 1e-9
            a = r * math.hypot(1.0, (p1[uv[0]] - p0[uv[0]]) / ds)
            b = r * math.hypot(1.0, (p1[uv[1]] - p0[uv[1]]) / ds)
        secs.append({"s": r4(p[ax]), "u": r4(p[uv[0]]), "v": r4(p[uv[1]]), "a": r4(a), "b": r4(b), "n": 2.0})
    if len(secs) > 1 and secs[-1]["s"] < secs[0]["s"]: secs.reverse()
    return {"type": "loft", "axis": axis, "sides": sides, "smooth": smooth, "sections": secs}
