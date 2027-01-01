# VESTING BOURTANGE, Groningen: the star fort on the marsh road to Germany (begun 1580 to Adriaen Anthonisz's plan, finished 1593; at its
# greatest in 1742; given up in 1851; rebuilt from 1964 on to its state of 1742), walkable from the outer moat to the market square.
#
# SURVEYED: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0 (osm/bourtange.json): the water's edge of every work, bridges, streets,
#   houses, wells, trees, guns. AHN, the height model of the Netherlands (Rijkswaterstaat / PDOK, open data; osm/bourtange-ground.json): the
#   ramparts' cross sections, the bastions' ground, the decks of the bridges, every building's eaves and ridge.
# FROM PHOTOGRAPHS (Wikimedia Commons, the Rijksdienst's collection): the gates, drawbridges, the church and the synagogue inside and out, the
#   post mill, the powder house, the latrines, the sentry boxes, brick and colours.
# INVENTED (no plan of them found published): the rooms of the houses, the barracks and the commander's house, the store of the magazines, the
#   palisades' places, the mill's inside (after other post mills). The two lakes the outer moat runs into are closed at the site's edge.
# FRAME: +x east, +z south, the origin OSM's place node on the square; heights NAP - 3.7 m (the town at 3.2, the water .6).
#     python3 code/tools/archgen/bourtange.py
import os, re, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROOT, Doc, r4, write_json, index_add, FLAT, ROUND, plant
from geom import area2, inside, seg_d, min_rect
import bourtange_ground as G
from bourtange_ground import TOWN, WAY, WATER, fort, OUTWORKS, CURTAIN, FEAT, SITE

D = Doc()
A = D.add
Q, PI = math.pi / 2, math.pi
SX = (1, -1)
SASH = {"tracery": {"style": "bars", "pane": .45, "bar": .05}}
POINTED = {"profile": "pointed", "spread": .75}
seg = lambda rise: {"profile": "segmental", "rise": rise}
ccw = lambda pts: pts if area2(pts) < 0 else pts[::-1]
names = lambda *heads: [n for n in D.build if any(n == h or n.startswith(h) for h in heads)]
LANDS = [fort, *OUTWORKS.values()]


def ground(x, z, default=0.0):
    ys = [y for L in LANDS for y in [L.y(x, z)] if y is not None]
    return max(ys) if ys else default


class Heap:
    """many small solids of one stuff as one mesh: boxes in a frame, bars between two points, prisms"""
    def __init__(s): s.V, s.F = [], []

    def hull8(s, P):
        """a box by its corners: four of the foot (clockwise seen from above), then the four over them"""
        n = len(s.V); s.V += P
        for a, b, c, d in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): s.F += [(n + a, n + c, n + b), (n + a, n + d, n + c)]

    def box(s, B, u0, v0, u1, v1, y0, y1):
        u0, u1, v0, v1 = min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1)
        s.hull8([B.w(u, v, y) for y in (y0, y1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])

    def bar(s, a, b, w, h=None):
        """a square bar from a to b (its middle line)"""
        h = h or w
        d = [q - p for p, q in zip(a, b)]; L = math.sqrt(sum(c * c for c in d)); d = [c / L for c in d]
        r = (-d[2], 0, d[0]); k = math.hypot(*r)
        r = (1, 0, 0) if k < 1e-6 else tuple(c / k for c in r)
        t = (d[1] * r[2] - d[2] * r[1], d[2] * r[0] - d[0] * r[2], d[0] * r[1] - d[1] * r[0])
        s.hull8([tuple(p[i] + r[i] * w / 2 * m + t[i] * h / 2 * n for i in range(3)) for p in (a, b) for m, n in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

    def poly(s, B, pts, v0, v1):
        """an upright slab: the outline pts (u, y) between the depths v0 < v1 of the frame"""
        pts = pts if area2(pts) > 0 else pts[::-1]
        n, m = len(s.V), len(pts)
        s.V += [B.w(u, v, y) for v in (v0, v1) for u, y in pts]
        for i in range(m): j = (i + 1) % m; s.F += [(n + i, n + j, n + m + j), (n + i, n + m + j, n + m + i)]
        for i in range(1, m - 1): s.F += [(n, n + i + 1, n + i), (n + m, n + m + i, n + m + i + 1)]

    def strip(s, rows, lift, sink):
        """a ribbon on the ground: rows of (left, right) points, its top `lift` over them, its edges `sink` deep"""
        n = len(s.V)
        for a, b in rows: s.V += [(a[0], a[1] + lift, a[2]), (b[0], b[1] + lift, b[2]), (a[0], a[1] - sink, a[2]), (b[0], b[1] - sink, b[2])]
        q = lambda a, b, c, d: s.F.extend([(a, b, c), (a, c, d)])
        for i in range(len(rows) - 1):
            k, m = n + 4 * i, n + 4 * i + 4
            q(k, m, m + 1, k + 1); q(k, k + 2, m + 2, m); q(k + 1, m + 1, m + 3, k + 3)
        e = n + 4 * (len(rows) - 1)
        q(n, n + 1, n + 3, n + 2); q(e, e + 2, e + 3, e + 1)

    def part(s, name, about=None, up=False, **kw):
        """`up`: only a check that the winding looks outward is worth: signed volume > 0"""
        if not s.V: return
        vol = sum(s.V[a][0] * (s.V[b][1] * s.V[c][2] - s.V[b][2] * s.V[c][1]) - s.V[a][1] * (s.V[b][0] * s.V[c][2] - s.V[b][2] * s.V[c][0]) + s.V[a][2] * (s.V[b][0] * s.V[c][1] - s.V[b][1] * s.V[c][0]) for a, b, c in s.F)
        F = s.F if vol > 0 else [(a, c, b) for a, b, c in s.F]
        A(name, {"type": "mesh", "verts": [round(c, 3) for p in s.V for c in p], "faces": [i for f in F for i in f], **kw}, about)


from collections import defaultdict
H = defaultdict(Heap)                                    # the heaps by name, written at the end
ITEMS = defaultdict(list)                                # item path -> places
DOORS = defaultdict(list)                                # (w, h, look, colour, ...) -> places
GREEN, OXBLOOD, OAK = 0x20443a, 0x7a2219, 0x5a3c22


class B:
    """a frame on the site: u along its local x, v along its z, turned by yaw; y its foot"""
    def __init__(s, x, z, yaw=0.0, y=0.0): s.x, s.z, s.yaw, s.y = x, z, yaw, y; s.c, s.s = math.cos(yaw), math.sin(yaw)
    def xz(s, u, v): return s.x + u * s.c + v * s.s, s.z - u * s.s + v * s.c
    def w(s, u, v, y=0.0): x, z = s.xz(u, v); return x, s.y + y, z
    def p(s, u=0, v=0, y=0.0, a=0.0): x, z = s.xz(u, v); return [r4(x), r4(s.y + y), r4(z), r4(math.atan2(math.sin(s.yaw + a), math.cos(s.yaw + a)))]
    def loc(s, x, z): x -= s.x; z -= s.z; return x * s.c - z * s.s, x * s.s + z * s.c
    def sub(s, u, v, y=0.0, a=0.0): return B(*s.xz(u, v), s.yaw + a, s.y + y)
    def item(s, path, u, v, y=0.0, a=0.0): ITEMS[path].append(s.p(u, v, y, a))


def look(x, z, dx, dz, y=0.0):
    """the frame at (x, z) whose v looks along (dx, dz)"""
    return B(x, z, math.atan2(dx, dz), y)


# ================================================================ THE GROUND
A("moat water", {"type": "mesh", "verts": [round(c, 3) for y in (.02, WATER) for x, z in G.EDGE_IN for c in (x, y, z)],
                 "faces": [i for k in range(1, len(G.EDGE_IN) - 1) for i in (len(G.EDGE_IN), len(G.EDGE_IN) + k + 1, len(G.EDGE_IN) + k)]
                 + [i for k in range(1, len(G.EDGE_IN) - 1) for i in (0, k, k + 1)]}, "the water of the inner and the outer moat, one sheet: the banks run down through it")
A("fort earthwork", fort.part(), "the fort: five bastions and the curtains between them, their grassed slopes, breastwork and rampart walk to the surveyed section, the town's floor and the bastions' ground within")
for n, L in OUTWORKS.items():
    A(n, L.part(), {"crownwork": "the crownwork before the south gate, its rampart on the outer moat", "envelope": "the envelope: the covered way round the whole fort between the two moats, its breastwork outward",
                    "far bank": "the land beyond the outer moat"}.get(n, "a ravelin before a curtain, its rampart outward, open to the fort behind" if "ravelin" in n else None))

# ================================================================ THE STREETS
GATE = {"n": (CURTAIN["n"], G.N_U), "s": (CURTAIN["s"], G.S_U), "nw": (CURTAIN["nw"], G.P_U)}


def ribbon(heap, path, w, lift, step=1.6):
    """a road w wide along the path, laid on the ground"""
    pts = [path[0]]
    for a, b in zip(path, path[1:]):
        n = max(1, math.ceil(math.dist(a, b) / step))
        flat = all(abs(ground(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) - TOWN) < .01 for k in range(n + 1))
        pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in ([n] if flat else range(1, n + 1))]
    rows = []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        L = math.dist(a, b) or 1; nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        if 0 < i < len(pts) - 1:
            l1, l2 = math.dist(a, p) or 1, math.dist(p, b) or 1
            k = max(.55, ((p[0] - a[0]) / l1 * (b[0] - a[0]) + (p[1] - a[1]) / l1 * (b[1] - a[1])) / L)
        else: k = 1
        l, r = ((p[0] - nx * w / 2 / k * s, p[1] - nz * w / 2 / k * s) for s in (1, -1))
        y = max(ground(*p), min(ground(*l), ground(*p) + .1), min(ground(*r), ground(*p) + .1))
        rows.append(((l[0], y, l[1]), (r[0], y, r[1])))
    H[heap].strip(rows, lift, .12)


MAIN = {"Commandeurstraat", "Meestraat", "Batterijenstraat", "Kruitstraat", "Vestingstraat", "Kazernestraat", "Bisschopsweg", "Kapitein Prottstraat", "Oude Wallen"}
STREETS = []
ONLAND = lambda p: ground(*p) > 1.95
for f in SITE.features:
    t = f.tags
    if "highway" not in t or t.get("area") or t.get("bridge") or f.closed and len(f.outer) < 4 or t["highway"] == "steps" or t.get("surface") in ("grass", "soil", "wood", "ground", "dirt"): continue
    P = [tuple(p) for p in f.outer]
    town = [inside(*p, G.FORT) for p in P]
    if not all(town) and not (t.get("name") in MAIN or t["highway"] in ("service", "residential")): continue
    main = t.get("name") in MAIN
    run = []
    for p in P + [None]:
        if p and ONLAND(p) and abs(p[0]) < 290 and (inside(*p, G.FORT) or any(L.y(*p) is not None for L in LANDS[1:-1])): run.append(p); continue
        if len(run) > 1:
            if t["highway"] != "footway" or main: STREETS.append(run)
            ribbon("cobbled streets" if main and t.get("surface") != "asphalt" else "brick lanes", run, 4.4 if main else 2.6 if t["highway"] == "service" else 1.5, .07 if main else .055 if t["highway"] == "service" else .045)
        run = []
    if main and all(town) and len(P) > 1: ribbon("street middles", P, 1.5, .085)
square = [tuple(p) for f in SITE.features if f.tags.get("place") == "square" for p in f.outer]
A("market square", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in ccw(square)]}, "height": .2, "at": [[0, r4(TOWN - .1), 0, 0]], "walked": True}, "the Marktplein in the middle of the star: ten streets meet on its cobbles")
STREETS += [square + square[:1]]
street_d = lambda x, z: min(seg_d((x, z), a, b) for s in STREETS for a, b in zip(s, s[1:]))

# ================================================================ HOUSES
ROOFS = []


def op(u, v, w, sill, top, head=FLAT, **kw):
    """an opening in the wall nearest the point (u, v) of the building's frame"""
    return {"_p": (u, v), "width": r4(w), "sill": r4(sill), "springing": r4(top), "head": head, **(SASH if kw.get("glass", True) else {}), **kw}


def walls(name, b, pts, t, h, ops, about=None, y=0.0, **kw):
    faces, pts = {}, ccw(pts)
    for q in ops:
        x, z = q["_p"]; best = None
        for i, a in enumerate(pts):
            c = pts[(i + 1) % len(pts)]; L = math.dist(a, c); ux, uz = (c[0] - a[0]) / L, (c[1] - a[1]) / L
            s = (x - a[0]) * ux + (z - a[1]) * uz; d = seg_d((x, z), a, c)
            if best is None or d < best[0]: best = (d, i, s - L / 2)
        faces.setdefault(str(best[1]), []).append({"at": r4(best[2]), **{k: v for k, v in q.items() if k != "_p"}})
    A(name, {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in pts]}, "thickness": t, "height": r4(h), "openings": [], "faces": {k: [{"openings": v}] for k, v in faces.items()}, "interior": True, "courses": False,
             "at": [b.p(0, 0, y)], **kw}, about)


rect = lambda W, L: [(-W / 2, -L / 2), (W / 2, -L / 2), (W / 2, L / 2), (-W / 2, L / 2)]
SOLID = []                                               # every building's rectangle: (frame, W, L)
blocked = lambda b, u, v, own: any(o is not own and abs(p) < W / 2 + .05 and abs(q) < L / 2 + .05 for o, W, L in SOLID for p, q in [o.loc(*b.xz(u, v))])


def roof(name, b, W, L, y, ridge, over=.22, ends=.08, copings=True, about=None, **kw):
    """a gable roof over W x L, its ridge along v and `ridge` high; brick copings up its gables"""
    pitch = math.degrees(math.atan2(ridge - y, W / 2))
    A(name, {"type": "roof", "form": "gable", "width": r4(W), "length": r4(L), "pitch": r4(pitch), "overhang": over if over < .1 or not copings else .16, "at": [b.p(0, 0, y)], **kw}, about)
    if copings:
        for s in SX:
            for m in SX: H["gable copings"].bar(b.w(m * (W / 2 + .1), s * (L / 2 - .02), y + .02), b.w(0, s * (L / 2 - .02), ridge + .16), .42, .2)
            H["gable copings"].box(b, -.22, s * (L / 2 - .02) - .22, .22, s * (L / 2 - .02) + .22, ridge - .1, ridge + .45)


def chimney(b, u, v, y0, y1, w=.75, l=.55):
    H["chimneys"].box(b, u - w / 2, v - l / 2, u + w / 2, v + l / 2, y0, y1)
    H["chimneys"].box(b, u - w / 2 - .06, v - l / 2 - .06, u + w / 2 + .06, v + l / 2 + .06, y1 - .22, y1 - .08)


def attic_window(b, u, v, y, w=.6, h=.85, side=1, pointed=False):
    """a window in a gable over a closed roof space: a white frame, dark panes"""
    top = [(u + w / 2, y + h * .55), (u, y + h * 1.05), (u - w / 2, y + h * .55)] if pointed else [(u + w / 2, y + h), (u - w / 2, y + h)]
    grow = lambda q, d: (u + (q[0] - u) * (1 + d / w * 2), y + h / 2 + (q[1] - y - h / 2) * (1 + d / h * 2))
    out = [(u - w / 2, y), (u + w / 2, y)] + top
    v0, v1 = sorted((v - side * .05, v + side * .03)); H["attic frames"].poly(b, [grow(q, .08) for q in out], v0, v1)
    v0, v1 = sorted((v, v + side * .04)); H["attic panes"].poly(b, out, v0, v1)
    v0, v1 = sorted((v, v + side * .055))
    H["attic frames"].box(b, u - .02, v0, u + .02, v1, y, y + h * .95); H["attic frames"].box(b, u - w / 2, v0, u + w / 2, v1, y + h * .5 - .02, y + h * .5 + .02)


def partition(b, axis, c, a0, a1, y0, y1, doors=(), t=.14, heap="partitions"):
    """an inner wall along u (axis "u": at v = c) or v, with doorways (where, width, height over y0)"""
    bx = lambda p, q, lo, hi: q - p > .01 and H[heap].box(b, *((p, c - t / 2, q, c + t / 2) if axis == "u" else (c - t / 2, p, c + t / 2, q)), lo, hi)
    at = a0
    for d, w, h in sorted(doors): bx(at, d - w / 2, y0, y1); bx(d - w / 2, d + w / 2, y0 + h, y1); at = d + w / 2
    bx(at, a1, y0, y1)


FOOT = {"furniture/box-bed": (2.2, 1.45), "furniture/plain-bed": (1.7, 2.15), "furniture/cupboard": (1.15, .5), "furniture/dresser": (1.5, .5), "furniture/bookcase": (1.35, .42), "furniture/bureau": (1.0, .55), "furniture/longcase-clock": (.55, .4),
        "furniture/plank-chest": (1.2, .55), "furniture/chest-of-drawers": (1.05, .55), "furniture/spinning-wheel": (.9, .7), "furniture/barrel": (.75, .75), "furniture/bench": (1.9, .4), "tools/sack-standing": (.6, .5), "furniture/cradle": (.9, .55),
        "furniture/plain-wardrobe": (1.3, .6), "furniture/washstand": (.7, .5), "furniture/workbench": (1.9, .7)}


def furnish(b, room, doors, things, y, tables=1):
    """things stood along the walls of the room (u0, v0, u1, v1), their backs to it, clear of the doorways; a table with its chairs in the middle"""
    u0, v0, u1, v1 = room; taken = []
    free = lambda r: r[0] >= u0 - .01 and r[1] >= v0 - .01 and r[2] <= u1 + .01 and r[3] <= v1 + .01 and not any(r[0] < t[2] and r[2] > t[0] and r[1] < t[3] and r[3] > t[1] for t in taken) \
        and not any(r[0] - .75 < p < r[2] + .75 and r[1] - .75 < q < r[3] + .75 for p, q in doors)
    for path in things:
        w, d = FOOT[path]
        spots = []
        for a, base in ((0, v0), (PI, v1), (Q, u0), (-Q, u1)):
            lo, hi = (u0, u1) if a in (0, PI) else (v0, v1)
            n = int((hi - lo - w) / .3)
            for k in range(n + 1):
                m = lo + w / 2 + .03 + k * .3; g = .04
                r = {0: (m - w / 2, base + g, m + w / 2, base + g + d), PI: (m - w / 2, base - g - d, m + w / 2, base - g), Q: (base + g, m - w / 2, base + g + d, m + w / 2), -Q: (base - g - d, m - w / 2, base - g, m + w / 2)}[a]
                if r[2] <= u1 + .05 and r[3] <= v1 + .05 and free(r):
                    corner = min(m - w / 2 - lo, hi - m - w / 2)
                    spots.append((corner, len(spots), r, a))
        if not spots: continue
        _, _, r, a = min(spots); taken.append(r); b.item(path, (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, y, a)
    n = 0
    for v in [(v0 + v1) / 2 + k * s for k in (0, .8, 1.6, 2.6, 3.6, 4.6) for s in SX]:
        for u in [(u0 + u1) / 2 + k * s for k in (0, .8, 1.6, 2.4) for s in SX]:
            r = (u - .95, v - 1.0, u + .95, v + 1.0)
            if n < tables and free(r):
                n += 1; taken.append(r); b.item("furniture/kitchen-table", u, v, y)
                for s in SX: b.item("furniture/ladder-back-chair", u + s * .1, v + s * .72, y, PI if s > 0 else 0)


SETS = {"house": (["furniture/box-bed", "furniture/dresser", "furniture/longcase-clock", "furniture/plank-chest"], ["furniture/plain-bed", "furniture/cupboard", "furniture/cradle", "furniture/spinning-wheel"], 1),
        "tavern": (["furniture/barrel", "furniture/barrel", "furniture/cupboard", "furniture/bench", "furniture/bench", "furniture/longcase-clock"], ["furniture/barrel", "furniture/barrel", "furniture/barrel", "furniture/dresser"], 4),
        "barrack": (["furniture/plain-bed", "furniture/plain-bed", "furniture/plank-chest", "furniture/bench"], ["furniture/plain-bed", "furniture/plain-bed", "furniture/plank-chest"], 1),
        "store": (["furniture/barrel", "tools/sack-standing", "furniture/barrel", "tools/sack-standing", "furniture/workbench", "furniture/plank-chest"], ["tools/sack-standing", "furniture/barrel", "tools/sack-standing"], 0),
        "office": (["furniture/bureau", "furniture/bookcase", "furniture/longcase-clock", "furniture/plain-wardrobe"], ["furniture/plain-bed", "furniture/chest-of-drawers", "furniture/washstand"], 1)}
FL = .14                                                 # a house's floor over the street


def hearth(b, u, v, y, side, ridge, axis="v"):
    """a chimney breast against the gable at v, its hearth open to the room (`side`: which way it looks)"""
    f = lambda d: v + side * d
    for s in SX: H["chimney breasts"].box(b, u + s * .75, f(0), u + s * .5, f(.55), y, y + 1.15)
    H["chimney breasts"].box(b, u - .75, f(0), u + .75, f(.55), y + 1.15, ridge)
    H["hearth backs"].box(b, u - .5, f(.02), u + .5, f(.1), y, y + 1.15); H["hearth backs"].box(b, u - .5, f(.1), u + .5, f(.6), y, y + .05)


def house(name, x, z, W, L, yaw, eave, ridge, kind="house", y=TOWN, units=1, front=None, wing=False, t=.3, shutters=None, about=None):
    """a brick house of one storey under a pantiled roof: its ridge along v; `units`: so many rooms or dwellings in a row, each with a door of its own"""
    b = next(o for o, w, l in SOLID if abs(o.x - x) < 1e-6 and abs(o.z - z) < 1e-6)
    eave = min(max(eave, 2.55), 4.4); ridge = max(ridge, eave + 1.0)
    faces = {"e": (W / 2, 0, Q), "w": (-W / 2, 0, -Q), "s": (0, L / 2, 0), "n": (0, -L / 2, PI)}
    if front is None:
        def far(k):
            u, v, _ = faces[k]; e = (u * (1 + 1.2 / W), v * (1 + 1.2 / L))
            return (99 if blocked(b, *e, b) or any(blocked(b, *(e if u == 0 else (e[0], q)), b) for q in (() if u == 0 else (-L / 5, L / 5))) else 0) + street_d(*b.xz(u, v))
        front = min(("e", "w") if units > 1 else faces, key=far)
        if far(front) > 90: front = None
    ops, doors, clear = [], [], []
    long_, span = L if front in ("e", "w") else W, None
    if front:
        fu, fv, fa = faces[front]
        for k in range(units):
            d = (-L / 2 + (k + .5) * L / units if units > 1 else (0 if long_ < 6.5 or kind == "tavern" else -.12 * long_)) - (.22 * L / units if units > 1 else 0)
            du, dv = (fu, d) if front in ("e", "w") else (d, fv)
            if blocked(b, du * (1 + 1 / W) if front in ("e", "w") else du, dv if front in ("e", "w") else dv * (1 + 1 / L), b): continue
            ops.append(op(du, dv, 1.12, FL, FL + 2.06, glass=False)); doors.append((du, dv)); DOORS[1.12, 2.06, 'panel', GREEN if shutters != 'red' else OXBLOOD].append(b.p(du - (t / 2 if front == "e" else -t / 2 if front == "w" else 0), dv - (t / 2 if front == "s" else -t / 2 if front == "n" else 0), FL, fa))
    cuts = [-L / 2 + k * L / units for k in range(1, units)] if units > 1 else [L * .1] if L > 9 else []
    top = min(eave - .22, 2.35)
    for k, (fu, fv, fa) in faces.items():
        ln = L if k in ("e", "w") else W
        n = max(1, int((ln - .8) / 2.45))
        if units > 1 and k in ("e", "w"): n = units * max(1, round(ln / units / 3.2)) if k != front else units
        for i in range(n):
            q = -ln / 2 + (i + .5) * ln / n + (.2 * ln / units if units > 1 and k == front else 0)
            u, v = (fu, q) if k in ("e", "w") else (q, fv)
            o_ = (u * (1 + 1.4 / W), v) if k in ("e", "w") else (u, v * (1 + 1.4 / L))
            if any(math.dist((u, v), d) < 1.25 for d in doors) or blocked(b, *o_, b) or (k in ("e", "w") and any(abs(v - c) < .75 for c in cuts)) or (k in ("n", "s") and abs(u) < 1.2 and not wing and k == "n"): continue
            ops.append(op(u, v, .92, .85, top))
            if shutters:
                for s in SX:
                    a, c = (fu * (1 + .06 / W) if k in ("e", "w") else q + s * .68), (q + s * .68 if k in ("e", "w") else fv * (1 + .06 / L))
                    H["shutters " + shutters].box(b, *((a - .03, c - .2, a + .03, c + .2) if k in ("e", "w") else (a - .2, c - .03, a + .2, c + .03)), .85, top)
    walls(f"{name} walls", b, rect(W, L), t, eave, ops, about)
    H["house floors"].box(b, -W / 2 + t - .02, -L / 2 + t - .02, W / 2 - t + .02, L / 2 - t + .02, -.05, FL)
    for u, v in doors: H["house floors"].box(b, u - (.58 if front in "ns" else t if u > 0 else 0), v - (.58 if front in "ew" else t if v > 0 else 0), u + (.58 if front in "ns" else t if u < 0 else 0), v + (.58 if front in "ew" else t if v < 0 else 0), -.05, FL)
    roof(f"{name} roof", b, W, L, eave - .02, ridge, copings=not wing)
    if not wing:
        for s in SX:
            if ridge - eave > 2.6 and not blocked(b, 0, s * (L / 2 + .6), b):
                for m in ((1, -1) if W > 6.6 else (0,)): attic_window(b, m * W * .13, s * L / 2, eave + .45, side=s)
    # inside
    ui, vi = W / 2 - t, L / 2 - t
    mids = []
    for c in cuts:
        dd = [] if units > 1 and kind != "museum" else [((ui - .8) * (1 if front in ("e",) else -1), .95, 2.0)]
        partition(b, "u", c, -ui - .02, ui + .02, FL - .01, eave, dd); mids += [(d[0], c) for d in dd]
    edges = [-vi] + cuts + [vi]
    a_, b_, tb = SETS[kind]
    for i in range(len(edges) - 1):
        room = (-ui, edges[i] + (.07 if i else 0), ui, edges[i + 1] - (.07 if i < len(edges) - 2 else 0))
        near = [d for d in doors + mids if room[1] - .4 < d[1] < room[3] + .4]
        hv = (0, room[1], 1) if i == 0 else (0, room[3], -1)
        if not wing and (units > 1 or i in (0, len(edges) - 2)) and not any(math.dist(hv[:2], d) < 1.7 for d in near) and kind != "store":
            if units == 1 or i % 2 == 0 or i == len(edges) - 2:
                hearth(b, 0, hv[1], FL, hv[2], eave); chimney(b, 0, hv[1] + hv[2] * .05 + (0 if abs(hv[1]) < vi - .1 else hv[2] * .2), ridge - .75, ridge + .8)
            near = near + [(hv[0] + s * .4, hv[1] + hv[2] * .2) for s in SX]
        furnish(b, room, near, (a_ if i % 2 == 0 or units > 1 else b_), FL, tb if room[3] - room[1] > 3 else 0)
    return b


# (x, z, span, length, yaw, eaves, ridge: from OSM and AHN; the brick; what it is)
Y, R_, Wh = "yellow", "red", "white"
HOUSES = [
    ("turfschuur", -38.17, -56.67, 6.63, 28.4, 2.4631, 3.2, 7.0, Y, "store", {"about": "the Turfschuur along the north-west rampart: the garrison's peat"}),
    ("lodgings", -4.67, 55.08, 7.13, 30.89, -1.3018, 2.9, 6.8, Y, "barrack", {"units": 6, "about": "a long barrack rebuilt: six rooms in a row, a door to each"}),
    ("small lodgings", -42.19, 14.7, 5.97, 16.92, -2.5603, 3.2, 6.8, R_, "barrack", {"units": 3}),
    ("sikkepit", 177.01, 121.62, 13.0, 13.0, 2.9783, 2.8, 7.2, R_, "tavern", {"y": WAY, "about": "the farm in the crownwork's east wing"}),
    ("batterijen house", 2.94, -33.1, 4.57, 17.44, 2.7828, 3.6, 8.2, R_, "house", {}),
    ("vesting house", 60.29, 30.63, 6.6, 17.59, -.5294, 3.0, 6.0, Y, "house", {}),
    ("oal kroegie", -1.22, 32.71, 11.4, 16.81, -2.8969, 3.3, 7.6, R_, "tavern", {"about": "the tavern on the square's south side (1647)"}),
    ("kroegie wing", -8.43, 39.61, 5.95, 6.92, -2.8969, 2.7, 5.3, R_, "store", {"wing": True}),
    ("vesting barn", 67.1, 47.1, 7.9, 12.87, .9186, 2.7, 5.4, R_, "store", {}),
    ("square house", -16.05, 19.06, 6.02, 10.5, 2.3295, 3.6, 7.9, R_, "house", {"shutters": "green"}),
    ("square house wing", -17.49, 27.0, 3.51, 8.5, 2.3295, 2.6, 4.0, R_, "store", {"wing": True}),
    ("ravelin house", 43.5, -133.89, 5.4, 14.21, -2.1491, 2.7, 5.8, R_, "house", {"y": WAY}),
    ("ravelin guard", 51.26, -152.94, 5.38, 5.97, 1.8915, 2.6, 4.6, R_, "store", {"y": WAY}),
    ("bisschop house", 21.15, 48.67, 7.05, 8.9, 1.8429, 4.0, 7.4, Y, "house", {}),
    ("bisschop hall", 33.39, 52.05, 7.05, 14.2, 1.8429, 3.4, 7.4, Y, "tavern", {"_at": (33.0, 45.4)}),
    ("bisschop back", 34.2, 58.4, 6.6, 13.6, 1.8429, 2.9, 5.6, R_, "store", {"_at": (35.6, 58.6), "wing": True}),
    ("convooimeester", 28.4, -5.0, 7.2, 14.4, -1.6255, 3.0, 7.2, Y, "office", {"shutters": "red", "about": "the Convooimeester's house: the tolls of the road"}),
    ("convooi wing", 34.22, -13.41, 3.54, 5.56, 3.0869, 2.6, 4.6, Y, "store", {"wing": True}),
    ("batterijen barracks", 42.06, -51.2, 7.17, 32.7, 1.1678, 3.0, 7.0, Y, "barrack", {"units": 8, "shutters": "red", "about": "the barracks along the Batterijenstraat: a room for eight men behind every door"}),
    ("officers row", -6.48, -69.2, 6.97, 15.1, -1.9154, 3.0, 7.0, Y, "office", {"units": 2, "about": "officers' quarters under the north rampart"}),
    ("oude wallen house a", 44.12, -20.26, 7.5, 10.94, -.0879, 3.2, 7.5, Y, "house", {}), ("oude wallen house b", 43.16, -9.38, 7.47, 10.8, 3.0511, 3.2, 7.5, Y, "house", {}),
    ("back house", 33.14, -32.12, 6.44, 10.21, -1.9423, 2.7, 6.3, R_, "house", {}),
    ("mee house", -49.47, 21.19, 7.18, 13.65, .5777, 2.7, 6.5, R_, "house", {}), ("mee cottage", -59.0, 6.59, 7.19, 9.18, -2.5645, 3.0, 6.6, Y, "house", {}),
    ("wallen house", 54.68, -28.29, 6.84, 10.5, -.0856, 3.0, 6.1, R_, "house", {}), ("kruit house", 52.66, -4.86, 6.91, 10.39, 3.0532, 3.0, 6.1, R_, "house", {}),
    ("mee farm", -30.91, 34.14, 11.52, 15.59, -2.5283, 2.7, 6.9, R_, "house", {}),
    ("captain's house", 13.88, -20.96, 6.01, 11.38, -.3446, 3.6, 6.4, Wh, "office", {"shutters": "green", "about": "the Kapiteinswoning (1661) on the square"}),
    ("captain's neighbour", 19.4, -18.55, 4.9, 11.6, 2.7859, 3.3, 6.2, R_, "house", {}),
    ("long house", 41.75, 17.62, 6.82, 19.46, -.0723, 3.0, 7.1, Y, "house", {"about": "the candle maker's"}),
    ("d'oude waght", 26.75, 8.56, 7.11, 14.0, -1.6227, 3.0, 7.0, Y, "tavern", {"shutters": "red", "about": "d'Oude Waght, the main guard on the square"}),
    ("waght wing", 34.11, 16.31, 6.5, 7.62, -.0519, 2.7, 5.7, Y, "store", {"wing": True}),
    ("crownwork row a", 35.75, 137.8, 7.94, 26.3, 1.7185, 2.6, 6.7, Y, "house", {"y": WAY, "units": 4, "about": "the rows in the crownwork, rebuilt in 1978-82"}), ("crownwork row b", 75.45, 136.54, 8.38, 44.0, 1.5357, 2.6, 6.5, Y, "house", {"y": WAY, "units": 7}),
    ("square farm", 14.45, 24.79, 9.7, 14.49, .2921, 3.4, 7.4, R_, "house", {}),
    ("prott house", 8.88, -53.87, 10.56, 10.64, -.343, 3.6, 8.0, R_, "house", {}),
    ("south barrack", 4.65, 68.32, 5.76, 20.7, -1.2585, 2.6, 5.4, R_, "store", {"units": 4}),
    ("crownwork farm", 118.11, 135.1, 8.09, 14.39, 1.6899, 2.6, 5.6, R_, "house", {"y": WAY}),
    ("kazerne house", -75.58, 6.42, 8.63, 12.1, .5715, 3.7, 9.2, R_, "house", {}), ("kazerne wing", -68.15, 14.23, 4.57, 9.07, .5715, 2.6, 4.8, R_, "store", {"wing": True}),
    ("'s lands huys", -29.84, -23.41, 8.03, 34.1, -2.2317, 4.2, 9.3, Y, "office", {"units": 4, "shutters": "red", "about": "'s Lands Huys: the States' own house by the square, the longest in the fort"}),
    ("lands huys wing", -27.07, -9.81, 5.02, 9.9, 2.4807, 3.4, 6.8, Y, "house", {"wing": True}), ("vestry", -72.44, -14.0, 6.9, 13.9, -2.234, 2.7, 6.0, R_, "house", {"about": "the sexton's house behind the church"}),
]
CH_F = min_rect(FEAT[286762061].outer)
_c = B(CH_F[0], CH_F[1], CH_F[4])
CHB = B(*_c.xz(-10.2, -2.5), _c.yaw - Q, TOWN)            # the church: v toward its front, the north-east gable
if CHB.xz(0, 1)[1] > CHB.z: CHB = B(CHB.x, CHB.z, CHB.yaw + PI, TOWN)
CW, CL = 8.4, 22.8
VB = B(*_c.xz(14.65, .25), _c.yaw - Q, TOWN)
SYB = B(22.49, -27.24, 1.2086 + PI, TOWN)                # the synagogue: v toward the street
CMB = B(-26.45, 9.52, -1.0061, TOWN)                     # De Commanderie: u toward the Meestraat
MUB = B(-43.8, 49.58, -2.5669, TOWN)                     # the museum barrack
KR = min_rect(FEAT[53965827].outer); KRB = look(KR[0], KR[1], .30, -.954, TOWN)
OM = min_rect(FEAT[53973426].outer); OMB = look(OM[0], OM[1], -.866, .5, 0)
RS = min_rect(FEAT[542441499].outer); RSB = B(RS[0], RS[1], RS[4] + (Q if RS[2] > RS[3] else 0), TOWN)
SOLID += [(CHB, CW, CL), (SYB, 6.58, 17.86), (CMB, 8.87, 17.02), (MUB, 7.64, 26.84), (KRB, 7.9, 13.2), (RSB, min(RS[2:4]), max(RS[2:4]))]
for k, h_ in enumerate(HOUSES):
    if h_[0] == "vestry": h_ = HOUSES[k] = ("vestry", VB.x, VB.z, 6.9, 13.9, VB.yaw, *h_[6:])
    x, z = h_[-1].pop("_at", h_[1:3]); HOUSES[k] = (h_[0], x, z, *h_[3:])
    SOLID.append((B(x, z, h_[5], h_[-1].get("y", TOWN)), h_[3], h_[4]))
COLOR = defaultdict(list)
for n, x, z, W, L, yaw, e, r, col, kind, kw in HOUSES:
    COLOR[col].append(n); house(n, x, z, W, L, yaw, e, r, kind, **kw)


# ================================================================ THE GATES AND THE WAY THROUGH THE RAMPARTS
def through(e, u, d):
    """the frame on the curtain e at u, d in from the water: v looks out over the moat"""
    x, z = fort.at(e, u, d); ux, uz, _ = fort.dir[e]
    return look(x, z, uz, -ux)


sect = lambda d: G.lerp(G.S_FORT + [(17, 6.4), (20.3, TOWN)], d)


def cheeks(e, u, hw, d0, d1, base, t=.4, over=.16):
    """the brick walls that hold the earth back on both sides of a cutting, their heads following the slope"""
    ds = sorted({d0, d1, *[d for d, _ in G.S_FORT + [(17, 0), (20.3, 0)] if d0 < d < d1]})
    b = through(e, u, d0)
    for s in SX: H["gate brick"].poly(b.sub(s * (hw - t / 2 + .06), 0, 0, Q), [(d - d0, sect(d) + over) for d in ds] + [(d1 - d0, base), (d0 - d0, base)], -t / 2 - .06, t / 2 + .06)


def cover(e, u, hw, d0, d1, y0):
    """the rampart carried over a passage: earth on its vault, the walk on top"""
    ds = sorted({d0, d1, *[d for d, _ in G.S_FORT if d0 < d < d1]}); b = through(e, u, 0)
    for p, q in zip(ds, ds[1:]):
        H["earth covers"].hull8([b.w(s * hw, -d, y) for ys in ((y0, y0), (sect(p), sect(q))) for s, d, y in ((-1, q, ys[1]), (1, q, ys[1]), (1, p, ys[0]), (-1, p, ys[0]))])


def front(name, b, W, h, t, ops, base, about=None):
    """a brick front W wide, its face at v = 0 looking out along v"""
    A(name, {"type": "wall", "width": r4(W), "height": r4(h), "thickness": t, "glass": False, "at": [b.p(0, 0, base - b.y)], "tiers": [{"openings": [{k: v for k, v in {"at": q["_p"][0], **q}.items() if k != "_p"} for q in ops]}]}, about)


# THE FRIESCHE POORT: a gatehouse of yellow brick, standing up through the north rampart
e, u = GATE["n"]
d0 = 7.7; g = through(e, u, d0); GN = g
top, LEN, GW = 8.5, 11.1, 4.8
cheeks(e, u, G.HW, 4.2, d0 + .1, 1.6); cheeks(e, u, G.HW, d0 + LEN - .1, 20.6, 1.6)
KEY = {"band": .3, "depth": .06, "keystone": True, "head": False, "sill": False}
for nm, v, a, wy in (("friesche poort front", 0, 0, WAY + .1), ("friesche poort back", -LEN, PI, TOWN - .15)):
    front(nm, g.sub(0, v, 0, a), GW, top - 1.6, .7, [op(0, 0, 3.0, 0, wy + 2.0 - 1.6, seg(1.15), glass=False, surround=KEY)], 1.6, "the Friesche Poort, the north gate: a vaulted passage under one room, stone quoins round its basket arch" if not v else None)
for s in SX: H["gate brick yellow"].box(g, s * GW / 2, -.69, s * 1.6, -LEN + .69, 1.6, top)
H["gate vault"].box(g, -1.62, -.69, 1.62, -LEN + .69, 5.45, 5.75)
for s in SX: H["gate vault"].hull8([g.w(x, v, y) for (y, k) in ((4.35, 1), (5.46, 0)) for x, v in ((s * 1.62, -LEN + .69), (s * (1.62 if k else 1.0), -LEN + .69), (s * (1.62 if k else 1.0), -.69), (s * 1.62, -.69))])
A("friesche poort roof", {"type": "roof", "form": "hip", "width": GW, "length": LEN, "pitch": 48, "overhang": .3, "at": [g.p(0, -LEN / 2, top)]}, "its hipped roof, two gilt balls on the ridge")
for s in SX: H["gate finials"].box(g, -.05, -LEN / 2 + s * 3.2 - .05, .05, -LEN / 2 + s * 3.2 + .05, 11.0, 12.1); H["gate finials"].box(g, -.16, -LEN / 2 + s * 3.2 - .16, .16, -LEN / 2 + s * 3.2 + .16, 11.45, 11.77)
H["gate stone"].box(g, -.45, -.05, .45, .08, 6.0, 7.0); H["gate stone"].box(g, -.6, -.05, .6, .1, 5.88, 6.0)
for s in SX: attic_window(g, s * 1.45, 0, 6.2, .55, .9)
for s in SX:
    for v in (-.95, -LEN + 2.4): H["gate leaves"].box(g, s * 1.58, v, s * 1.46, v - 1.45, (WAY if v > -2 else TOWN - .25) + .12, 4.5)

# THE MUNSTERSE POORT: a brick tunnel under the south rampart, a low pediment on its front
e, u = GATE["s"]
d0, d1 = 8.0, 17.2; g = through(e, u, d0); GS = g
cheeks(e, u, G.HW, 4.2, d0 + .1, 1.6); cheeks(e, u, G.HW, d1 - .1, 20.6, 1.6); cover(e, u, G.HW + .1, d0 + .3, d1 - .3, 5.35)
for nm, v, a, wy, hh in (("munsterse poort front", 0, 0, WAY + .1, 5.95), ("munsterse poort back", -(d1 - d0), PI, TOWN - .35, 6.55)):
    f = g.sub(0, v, 0, a)
    front(nm, f, 4.7, hh - 1.6, .55, [op(0, 0, 3.0, 0, wy + 1.75 - 1.6, seg(1.1), glass=False, surround=KEY)], 1.6, "the Munsterse Poort, the south gate: a brick tunnel through the rampart, the walk passing over it" if not v else None)
    H["gate brick"].poly(f, [(-2.35, hh - .02), (2.35, hh - .02), (0, hh + .85)], -.5, -.03)
    for s in SX: H["gate stone"].bar(f.w(s * 2.55, -.2, hh - .02), f.w(0, -.2, hh + .92), .62, .14)
    H["gate stone"].box(f, -.42, -.06, .42, .06, hh - .45, hh + .2)
for s in SX: H["gate brick"].box(g, s * (G.HW + .1), -.5, s * 1.55, -(d1 - d0) + .5, 1.6, 5.36); H["gate leaves"].box(g, s * 1.53, -.75, s * 1.41, -2.2, WAY + .1, 4.2)
for s in SX: H["gate brick"].hull8([g.w(x, v, y) for (y, k) in ((4.1, 1), (5.36, 0)) for x, v in ((s * 1.56, -(d1 - d0) + .5), (s * (1.56 if k else .95), -(d1 - d0) + .5), (s * (1.56 if k else .95), -.5), (s * 1.56, -.5))])

# THE POSTERN through the north-west curtain
e, u = GATE["nw"]
d0, d1 = 7.6, 17.2; g = through(e, u, d0)
cheeks(e, u, G.HP, 3.6, d0 + .1, 1.3, .24); cheeks(e, u, G.HP, d1 - .1, 20.6, 1.6, .24); cover(e, u, G.HP + .1, d0 + .2, d1 - .2, 5.4)
for v, a, hh in ((0, 0, 5.7), (-(d1 - d0), PI, 6.6)): front(f"postern front {1 if v else 2}", g.sub(0, v, 0, a), 2.0, hh - 2.6, .4, [op(0, 0, 1.1, 0, 2.4, ROUND, glass=False)], 2.6, "the postern: a low brick tunnel out to the moat" if not v else None)
for s in SX: H["gate brick"].box(g, s * (G.HP + .1), -.38, s * .56, -(d1 - d0) + .38, 1.6, 5.42)
H["gate brick"].box(g, -.57, -.38, .57, -(d1 - d0) + .38, 5.3, 5.42)
DOORS[1.1, 2.4, "boards", OXBLOOD, .55].append(g.p(0, -(d1 - d0) + .2, TOWN, PI))

# THE CASEMATES: three rows of six vaulted stores dug into the ramparts, red-arched doors to the town
CT, CN = .5, 6
for k, (c, u0) in enumerate(G.CASE):
    e = CURTAIN[c]; f = through(e, u0 + G.CW_ / 2, G.PIT[1]); f = f.sub(0, 0, 0, PI)      # (v toward the town)
    w = G.CW_ / CN
    front(f"casemate front {k + 1}", f, G.CW_ + .2, 3.45, CT, [op(-G.CW_ / 2 + (i + .5) * w, 0, 1.7, 0, 1.5, ROUND, glass=False, surround={"band": .24, "depth": .04, "head": False, "sill": False}) for i in range(CN)], TOWN,
          "a row of six casemates under the rampart walk: stores for powder, shot and bread" if not k else None)
    H["casemate walls"].box(f, -G.CW_ / 2 - .1, -6.65, G.CW_ / 2 + .1, -6.3, TOWN - .1, 5.62)
    for i in range(CN + 1): x = -G.CW_ / 2 + i * w; H["casemate walls"].box(f, max(x - .2, -G.CW_ / 2 - .1), -6.32, min(x + .2, G.CW_ / 2 + .1), -CT + .02, TOWN - .1, 5.62)
    H["casemate walls"].box(f, -G.CW_ / 2, -6.32, G.CW_ / 2, -CT + .02, 5.5, 5.62)
    H["casemate floors"].box(f, -G.CW_ / 2, -6.32, G.CW_ / 2, .02, TOWN - .1, TOWN + .05)
    cover(e, u0 + G.CW_ / 2, G.CW_ / 2 + .1, G.PIT[0], G.PIT[1] - .02, 5.6)
    for i in range(CN):
        x = -G.CW_ / 2 + (i + .5) * w; DOORS[1.7, 2.35, "boards", OXBLOOD, 1.5].append(f.p(x, -CT / 2, TOWN + .05))
        for j, q in enumerate((-.85, 0, .85)): f.item("furniture/barrel" if (i + j + k) % 3 else "tools/sack-standing", x + q, -5.8, TOWN + .05, j)
        if i % 2: f.item("furniture/plank-chest", x - .95, -3.6, TOWN + .05, Q)

# STAIRS up to the walk: oak flights beside the gates and at the street ends
def stair(e, u, about=None, w=1.5, d=17.0, n=17):
    b = through(e, u, d); run = .26
    ITEMS["_flight", n, w, r4((6.42 - TOWN) / n)].append(b.p(-w / 2, -n * run, TOWN, -Q))
    for s in SX:
        P = [(s * (w / 2 + .05), -n * run - .1, TOWN), (s * (w / 2 + .05), 0, 6.42), (s * (w / 2 + .05), .55, 6.42)]
        for p, q in zip(P, P[1:]): H["stair rails"].bar(b.w(p[0], p[1], p[2] + .95), b.w(q[0], q[1], q[2] + .95), .08)
        for p in P: H["stair rails"].bar(b.w(p[0], p[1], p[2] - .1), b.w(p[0], p[1], p[2] + 1.02), .1)


STAIRS = [(CURTAIN["n"], GATE["n"][1] - 3.35), (CURTAIN["n"], GATE["n"][1] + 3.35), (CURTAIN["s"], GATE["s"][1] - 3.6), (CURTAIN["e"], 22.6), (CURTAIN["sw"], G.SECRET[1][1]), (CURTAIN["nw"], GATE["nw"][1] + 5)]
for e, u in STAIRS: stair(e, u)

# ================================================================ BRIDGES AND WATER WORKS
DECK = WAY + .07


def bridge(a, b, w=4.2, leaf=None, side=None):
    """a timber bridge from bank to bank on the line a-b: a boarded deck on rows of piles, railed; `leaf`: where along it the drawbridge hangs (0..1 from a); `side`: a place beside it, the rail open there"""
    L = math.dist(a, b); at = lambda s: (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L)
    m = next(s for s in [L / 2 + k * j * .5 for k in range(200) for j in SX] if ground(*at(s), 9) < 1 or ground(*at(s), 0) == 0)
    s0 = m; s1 = m
    while ground(*at(s0)) < WAY - .05 and s0 > -12: s0 -= .2
    while ground(*at(s1)) < WAY - .05 and s1 < L + 12: s1 += .2
    s0 -= .5; s1 += .5; N = s1 - s0
    f = look(*at(s0), b[0] - a[0], b[1] - a[1])
    H["bridge decks"].box(f, -w / 2, 0, w / 2, N, DECK - .12, DECK)
    gate = lambda s, v: side and s * f.loc(*side)[0] > 0 and abs(v - f.loc(*side)[1]) < .75
    n = max(2, round(N / 3.0))
    for i in range(n + 1):
        v = .25 + (N - .5) * i / n
        H["bridge piles"].box(f, -w / 2 - .5, v - .11, w / 2 + .5, v + .11, DECK - .42, DECK - .13)
        y0 = -.02
        for k in range(4 if w > 3 else 2):
            x = -w / 2 + .2 + (w - .4) * k / (3 if w > 3 else 1); H["bridge piles"].box(f, x - .12, v - .12, x + .12, v + .12, y0, DECK - .4)
        if leaf is not None and abs(v / N - leaf) * N < 2.6: continue
        for s in SX:
            if gate(s, v): continue
            H["red timber"].box(f, s * (w / 2 - .02) - .07, v - .07, s * (w / 2 - .02) + .07, v + .07, DECK - .42, DECK + 1.12)
            if w > 3: H["red timber"].bar(f.w(s * (w / 2 + .45), v, DECK - .25), f.w(s * (w / 2 + .02), v, DECK + .85), .09)
    for s in SX:
        runs = [(0, N)] if leaf is None else [(0, leaf * N - .3), (leaf * N + 5.0, N)]
        if side and s * f.loc(*side)[0] > 0: g = f.loc(*side)[1]; runs = [q for a0, a1 in runs for q in ([(a0, g - .75), (g + .75, a1)] if a0 < g < a1 else [(a0, a1)])]
        for q0, q1 in runs:
            for y, h in ((1.08, .1), (.6, .09)): H["red timber"].box(f, s * (w / 2 - .02) - .045, q0, s * (w / 2 - .02) + .045, q1, DECK + y - h, DECK + y)
    if leaf is None: return f
    # the drawbridge: the hamei (a portal of two posts and a lintel), two balance beams on it, chains down to the leaf's end
    v = leaf * N; h = 4.6
    for s in SX:
        H["red timber"].box(f, s * 2.02 - .17, v - .17, s * 2.02 + .17, v + .17, -.02, DECK + h)
        H["red timber"].bar(f.w(s * 2.0, v, DECK + 3.1), f.w(s * 1.05, v, DECK + 4.05), .18)
        H["red timber"].bar(f.w(s * 2.02, v - 2.2, DECK - .3), f.w(s * 2.02, v, DECK + 2.6), .16)
        H["red timber"].bar(f.w(s * 1.5, v - 4.4, DECK + h + .62), f.w(s * 1.5, v + 4.7, DECK + h + .22), .24, .28)
        H["iron"].bar(f.w(s * 1.5, v + 4.6, DECK + h + .2), f.w(s * (w / 2 - .12), v + 4.6, DECK), .045)
        H["iron"].bar(f.w(s * 1.5, v - 4.2, DECK + h + .5), f.w(s * 1.5, v - 4.2, DECK + 1.6), .03)
        H["red timber"].box(f, s * (w / 2 - .06) - .05, v + .3, s * (w / 2 - .06) + .05, v + 4.8, DECK + .9, DECK + 1.0)
        for q in (.4, 2.5, 4.7): H["red timber"].box(f, s * (w / 2 - .06) - .05, v + q - .05, s * (w / 2 - .06) + .05, v + q + .05, DECK - .02, DECK + .95)
        for q in range(5): H["red timber"].bar(f.w(s * (2.3 + .3 * q), v, DECK - .5 + .12 * q), f.w(s * (2.3 + .3 * q), v, DECK + 2.3 - .3 * q), .06)      # (the spiked wings that keep a climber out)
        H["red timber"].bar(f.w(s * 2.1, v, DECK + .1), f.w(s * 3.6, v, DECK + .1), .1)
    H["red timber"].box(f, -2.3, v - .17, 2.3, v + .17, DECK + 4.1, DECK + h); H["lead caps"].box(f, -2.45, v - .26, 2.45, v + .26, DECK + h - .01, DECK + h + .1)
    H["red timber"].box(f, -1.75, v - 4.5, 1.75, v - 4.15, DECK + h + .45, DECK + h + .85)
    H["iron"].box(f, -w / 2 + .1, v + 4.86, w / 2 - .1, v + 4.92, DECK - .01, DECK + .015)
    return f


gx = lambda k, d=3.0: fort.at(*GATE[k], d)
for k in ("n", "s"): ribbon("cobbled streets", [gx(k, d) for d in (3.0, 5.5, 8.4)], 3.0, .07)      # (the paving from the gate to the bridge)
NB = bridge(gx("n"), (43.7, -119.1), leaf=.42)
SBR = bridge(gx("s"), (33.1, 117.4), leaf=.56, side=(30.5, 97.2))
bridge((19.5, -139.9), (3.3, -153.7), 4.0); bridge((110.4, 160.3), (113.2, 188.5), 4.0); bridge((150.2, 197.3), (169.7, 200.5), 4.0); bridge((269.6, 174), (283.6, 170.5), 4.0)
bridge((-180.8, -160.5), (-180.3, -177.5), 4.0); bridge((-81.5, -126.2), (-87.6, -109.9), 1.8); bridge((72.2, 203.4), (58.4, 212.5), 1.8)


def hut(b, w, l, floor, h, door=0.0):
    """a latrine on its piles over the moat: red boards, a bench with its holes, the door toward -v"""
    walls(f"latrine {len(HUTS) + 1} walls", b, rect(w, l), .1, h, [op(door, -l / 2, 1.05, 0, 2.0, glass=False), *[op(s * w / 2, l * .2, .3, 1.55, 1.85, glass=False) for s in SX]], None if HUTS else "a secreet: the garrison's latrine on piles over the moat", y=floor)
    HUTS.append(b)
    H["bridge decks"].box(b, -w / 2, -l / 2, w / 2, l / 2, floor - .14, floor + .02)
    H["secreet bench"].box(b, -w / 2 + .12, l / 2 - .7, w / 2 - .12, l / 2 - .12, floor, floor + .48)
    for k in range(max(2, int((w - .4) / .85))): n = max(2, int((w - .4) / .85)); x = (k - (n - 1) / 2) * .85; H["iron"].box(b, x - .15, l / 2 - .56, x + .15, l / 2 - .26, floor + .475, floor + .49)
    A(f"latrine {len(HUTS)} roof", {"type": "roof", "form": "gable", "width": r4(l), "length": r4(w), "pitch": 42, "overhang": .22, "at": [b.p(0, 0, floor + h - .01, Q)]})
    for s in SX:
        for q in (-1, 0, 1): H["bridge piles"].box(b, q * (w / 2 - .15) - .1, s * (l / 2 - .15) - .1, q * (w / 2 - .15) + .1, s * (l / 2 - .15) + .1, -.02, floor - .13)
    DOORS[1.05, 2.0, "boards", OXBLOOD].append(b.p(door, -l / 2 + .05, floor + .02, PI))


HUTS = []
for c, u in G.SECRET:
    e = CURTAIN[c]; f = through(e, u, 10.6)
    hut(through(e, u, -4.3), 4.4, 2.5, 5.1, 2.3)
    a, b_ = 0, 10.6 + 4.3 - 1.2
    H["bridge decks"].hull8([f.w(x, v, y - t) for t in (.12, 0) for x, v, y in ((-.75, a, 5.78), (.75, a, 5.78), (.75, b_, 5.12), (-.75, b_, 5.12))])
    for i in range(5):
        v = a + .8 + (b_ - a - 1.0) * i / 4; y = 5.78 - .66 * v / b_
        for s in SX: H["red timber"].box(f, s * .74 - .05, v - .05, s * .74 + .05, v + .05, 0 if i > 1 else 3, y + 1.0)
    for s in SX: H["red timber"].bar(f.w(s * .74, a + .5, 5.75 + .95), f.w(s * .74, b_, 5.12 + .95), .08); H["red timber"].bar(f.w(s * .74, a + .5, 5.75 + .5), f.w(s * .74, b_, 5.12 + .5), .06)
fb = SBR; lx, lz = fb.loc(30.5, 97.2); sd = 1 if lx > 0 else -1
hut(fb.sub(sd * 3.55, lz, 0, sd * Q), 2.6, 2.2, DECK - .02, 2.2)
H["bridge decks"].box(fb, sd * 2.0, lz - .6, sd * 2.55, lz + .6, DECK - .14, DECK - .005)

# sentry boxes on the salients and at the bridges, red with a leaded pagoda roof
BOX = []
sal = [i for i in range(len(G.FORT)) if i % 5 == 2]
for i in sal:
    x, z = fort.corner(i, 6); ox, oz = G.FORT[i]; q = look(x, z, ox - x, oz - z, 7.8); BOX.append(q.sub(0, -.4, 0, PI))
for x, z, tx, tz in ((48.0, -119.3, 43, -119), (3.4, -157.2, 0, -154), (29.4, 118.2, 33, 118), (-176.9, -179.3, -180, -179), (283.3, 172.3, 283, 170)): BOX.append(look(x, z, tx - x, tz - z, ground(x, z)))
walls("sentry boxes", B(0, 0), rect(1.25, 1.25), .08, 2.25, [op(0, .62, .75, .02, 1.75, seg(.2), glass=False), *[op(s * .62, 0, .2, 1.3, 1.55, glass=False) for s in SX]], "sentry boxes at the five salients and the bridge heads")
D.parts["sentry boxes"]["at"] = [b.p() for b in BOX]
A("sentry box floors", {"type": "box", "width": 1.4, "length": 1.4, "height": .4, "at": [b.p(0, 0, -.36) for b in BOX], "walked": True})
A("sentry box roofs", {"type": "roof", "form": "hip", "width": 1.25, "length": 1.26, "pitch": 40, "overhang": .2, "at": [b.p(0, 0, 2.24) for b in BOX]})
A("sentry box tops", {"type": "roof", "form": "hip", "width": .5, "length": .51, "pitch": 66, "overhang": .03, "at": [b.p(0, 0, 2.6) for b in BOX]})
for i, b in zip(sal, BOX):                              # (a plank stair up the breastwork to each)
    q = b.sub(0, 0, 0, 0)
    for k in range(6): H["bridge decks"].box(q, -.5, .75 + .3 * k, .5, 1.06 + .3 * k, -1.9, -.18 - .2 * k)

# the guns in their embrasures, each on a plank platform; two old ones in the south-east gorge
for i, u in G.GUNS:
    b = through(i, u, 16.6); y = 6.62
    H["gun platforms"].box(b, -1.1, -2.7, 1.1, 2.0, 3.9, y)
    ITEMS["_cannon"].append(b.p(0, .55, y, -Q))
    for s in SX: H["gun platforms"].box(b, s * .7 - .05, 2.6, s * .7 + .05, 4.6, 6.4, 7.4)
for x, z in ((75.3, 64.6), (82.3, 56.2)): b = look(x, z, .8, .6, ground(x, z)); H["gun platforms"].box(b, -1.1, -1.9, 1.1, 1.6, -.8, .22); ITEMS["_cannon"].append(b.p(0, .2, .22, -Q))

# palisades on the berm before the gates' curtains
for k in ("n", "s"):
    e, u = GATE[k]; b0 = through(e, 0, 2.7); L = fort.dir[e][2]
    for n in range(int(L / .38)):
        q = n * .38 + .2
        if abs(q - u) < 2.6: continue
        b = through(e, q, 2.7); H["palisades"].hull8([b.w(x * r, v * r, y) for y, r in ((1.2, 1), (3.55, .35)) for x, v in ((-.075, -.075), (.075, -.075), (.075, .075), (-.075, .075))])
    for lo, hi in ((.2, u - 2.6), (u + 2.6, L - .2)): H["palisades"].bar(through(e, lo, 2.85).w(0, 0, 2.9), through(e, hi, 2.85).w(0, 0, 2.9), .08, .12)

# ================================================================ THE CHURCH: white plaster, a slated turret on the front gable
b, EV, RG = CHB, 6.6, 9.5
side = [op(s * CW / 2, v, 1.25, 1.7, 4.1, ROUND) for s in SX for v in (-8.2, -3.4, 1.4)]
walls("church walls", b, rect(CW, CL), .45, EV, [*side, op(0, CL / 2, 1.8, .15, 2.35, POINTED, glass=False), *[op(s * 2.75, CL / 2, 1.35, 1.15, 2.7, POINTED) for s in SX], *[op(s * 1.9, -CL / 2, 1.1, 1.9, 4.0, ROUND) for s in SX]],
      "the church (1869, out of the bricks of the garrison's church of 1607): a white front with three pointed openings, seven bays of quiet inside")
DOORS[1.8, 3.4, "panel", 0x1c1b1a, 2.2, "pointed"].append(b.p(0, CL / 2 - .25, .15))
roof("church roof", b, CW, CL, EV - .02, RG, copings=False, over=.3)
H["church floor"].box(b, -CW / 2 + .43, -CL / 2 + .43, CW / 2 - .43, CL / 2 - .43, -.05, .15); H["church floor"].box(b, -.9, CL / 2 - .45, .9, CL / 2 + .02, -.05, .15)
for s in SX: H["church trim"].bar(b.w(s * (CW / 2 + .35), CL / 2 + .1, EV - .1), b.w(0, CL / 2 + .1, RG + .12), .16, .28)
H["church plinth"].box(b, -CW / 2 - .03, CL / 2, -.95, CL / 2 + .03, -.02, .55); H["church plinth"].box(b, .95, CL / 2, CW / 2 + .03, CL / 2 + .03, -.02, .55)
clock = [(.55 * math.cos(k * PI / 10), 7.7 + .55 * math.sin(k * PI / 10)) for k in range(20)]; H["attic panes"].poly(b, clock, CL / 2, CL / 2 + .05); H["attic frames"].poly(b, [(x * 1.16, 7.7 + (y - 7.7) * 1.16) for x, y in clock], CL / 2 - .02, CL / 2 + .03)
for k in range(12): H["gate finials"].bar(b.w(.42 * math.sin(k * PI / 6), CL / 2 + .06, 7.7 + .42 * math.cos(k * PI / 6)), b.w(.5 * math.sin(k * PI / 6), CL / 2 + .06, 7.7 + .5 * math.cos(k * PI / 6)), .04)
H["attic frames"].box(b, -.5, CL / 2 - .02, .5, CL / 2 + .04, 4.6, 4.95)
TV = CL / 2 - 1.75
H["church turret"].box(b, -1.15, TV - 1.15, 1.15, TV + 1.15, 7.6, 12.0)
for a in range(4):
    q = b.sub(0, TV, 0, a * Q); H["attic panes"].poly(q, [(-.36, 10.4), (.36, 10.4), (.36, 11.2), (0, 11.6), (-.36, 11.2)], 1.14, 1.19)
for nm, w, y, p in (("skirt", 2.3, 11.98, 34), ("spire", 1.55, 12.62, 70)): A(f"church turret {nm}", {"type": "roof", "form": "hip", "width": w, "length": w + .01, "pitch": p, "overhang": .28 if w > 2 else .02, "at": [b.p(0, TV, y)]})
H["iron"].bar(b.w(0, TV, 14.6), b.w(0, TV, 16.0), .06); H["iron"].bar(b.w(-.3, TV, 15.3), b.w(.3, TV, 15.3), .05); H["gate finials"].poly(b, [(-.25, 16.0), (.25, 15.98), (.3, 16.25), (0, 16.12), (-.2, 16.35)], TV - .03, TV + .03)
# inside: the pulpit at the end wall, chairs in two blocks, the organ on its gallery over the door
F0 = .15
for r in range(10):
    v = -6.4 + r * 1.02
    for s in SX:
        for k in range(4 if s < 0 or r < 8 else 0):                 # (the last rows stand back from the gallery's stair)
            b.item("furniture/ladder-back-chair", s * (.95 + .62 * k), v, F0, PI)
H["church wood"].box(b, -.75, -10.5, .75, -9.3, F0, F0 + .25); H["church wood"].box(b, -.28, -10.2, .28, -9.65, F0 + .25, F0 + 1.35)
H["church wood"].box(b, -.72, -10.6, .72, -9.2, F0 + 1.3, F0 + 1.45)
for x0, z0, x1, z1 in ((-.72, -9.28, .72, -9.2), (-.72, -10.6, -.64, -9.2), (.64, -9.9, .72, -9.2)): H["church wood"].box(b, x0, z0, x1, z1, F0 + 1.45, F0 + 2.45)
H["church wood"].box(b, -.85, -9.32, .85, -9.12, F0 + 2.42, F0 + 2.5); H["church wood"].box(b, -.7, -10.94, .7, -10.86, F0 + 1.3, F0 + 3.7); H["church wood"].box(b, -.95, -10.95, .95, -9.0, F0 + 3.6, F0 + 3.78); H["church wood"].box(b, -.6, -10.7, .6, -9.3, F0 + 3.78, F0 + 4.05)
ITEMS["_flight", 7, .7, r4(1.45 / 7)].append(b.p(.72 + 7 * .26, -10.6, F0, PI))
b.item("furniture/lectern", -1.6, -8.3, F0, 0); b.item("furniture/trestle-table", 1.9, -8.2, F0, 0); b.item("furniture/chandelier", 0, -4.6, EV); b.item("furniture/chandelier", 0, 2.2, EV)
GV, GY = 6.9, 3.35
H["church wood"].box(b, -CW / 2 + .43, GV, CW / 2 - .43, CL / 2 - .43, GY - .2, GY)
for x in (-1.75, 1.75): H["church wood"].box(b, x - .12, GV + .1, x + .12, GV + .34, F0, GY - .2)
H["church wood"].box(b, -CW / 2 + .43, GV, CW / 2 - 1.67, GV + .1, GY, GY + 1.0); H["church wood"].box(b, -CW / 2 + .43, GV - .06, CW / 2 - 1.67, GV + .14, GY + .98, GY + 1.06)
ITEMS["_flight", 16, 1.12, r4((GY - F0) / 16)].append(b.p(CW / 2 - 1.58, GV - 16 * .27, F0, -Q))
ITEMS["_organ"].append(b.p(-.3, CL / 2 - 1.25, GY, -Q)); b.item("furniture/bench", -2.9, 8.6, GY, PI)
H["church wood"].bar(b.w(CW / 2 - 1.64, GV - 16 * .27, F0 + .95), b.w(CW / 2 - 1.64, GV, GY + .95), .07)
for k in range(5): v = GV - 4.32 * k / 4; H["church wood"].box(b, CW / 2 - 1.68, v - .035, CW / 2 - 1.6, v + .035, GY - (GY - F0) * k / 4, GY - (GY - F0) * k / 4 + .95)
A("creed boards", {"type": "marker", "role": "painting", "at": [b.p(-CW / 2 + .47, -5.8, 2.6, Q)], "data": {"w": 1.9, "h": 1.5}}, "the triptych with the creed, 1607")
H["street stone"].box(b, -2.4, CL / 2 + .5, -1.5, CL / 2 + .95, 0, .4); H["street stone"].box(b, 1.5, CL / 2 + .5, 2.4, CL / 2 + .95, 0, .4)

# ================================================================ THE SYNAGOGUE (1842): scored white stucco, black pantiles, a blue barrel vault
b, W, V1, V0 = SYB, 6.58, 8.93, -1.55
EV, RG, F0 = 3.75, 6.6, .15
sb = b.sub(0, (V0 + V1) / 2); SL = V1 - V0
PW = lambda u, v, w, sill, top: op(u, v, w, sill, top, POINTED)
walls("synagogue walls", sb, rect(W, SL), .32, EV, [op(0, SL / 2, 1.05, F0, 2.35, POINTED, glass=False), *[PW(s * 2.15, SL / 2, .95, .95, 2.2) for s in SX], *[PW(s * W / 2, v, .95, 1.0, 2.35) for s in SX for v in (-3.0, .2) if not blocked(b, s * (W / 2 + .7), v + (V0 + V1) / 2, b)], op(1.9, -SL / 2, 1.05, F0, 2.15, glass=False)],
      "the synagogue (1842), once a cavalry store: a white front with pointed iron windows, the women's gallery over the door inside")
DOORS[1.05, 2.9, "panel", GREEN, 2.2, "pointed"].append(sb.p(0, SL / 2 - .2, F0)); DOORS[1.05, 2.0, "panel", GREEN].append(sb.p(1.9, -SL / 2 + .16, F0, 0))
roof("synagogue roof", sb, W, SL, EV - .02, RG, copings=False, over=.18, shell=.16)
A("synagogue air", {"type": "interior", "plan": {"rect": [r4(W - .32), r4(SL - .32)]}, "height": 6.4, "at": [sb.p()]})
for s in SX: H["synagogue verge"].bar(sb.w(s * (W / 2 + .2), SL / 2 + .06, EV - .12), sb.w(0, SL / 2 + .06, RG + .06), .14, .26); attic_window(sb, s * .95, SL / 2, 4.0, .8, .95, pointed=True)
for s in SX: H["synagogue gables"].poly(sb, [(-W / 2 + .1, EV - .03), (W / 2 - .1, EV - .03), (0, RG - .25)], s * (SL / 2 - .16) - .14, s * (SL / 2 - .16) + .13)
H["attic frames"].box(sb, -.42, SL / 2 - .02, .42, SL / 2 + .035, 4.25, 4.8)
for s in SX: H["church plinth"].box(sb, s * .56, SL / 2, s * (W / 2 + .03), SL / 2 + .03, -.02, .6); H["church plinth"].box(sb, s * W / 2, -SL / 2, s * (W / 2 + .03), SL / 2, -.02, .6)
H["synagogue floor"].box(sb, -W / 2 + .3, -SL / 2 + .3, W / 2 - .3, SL / 2 - .3, -.05, F0); H["synagogue floor"].box(sb, -.52, SL / 2 - .32, .52, SL / 2 + .02, -.05, F0); H["synagogue floor"].box(sb, 1.48, -SL / 2 - .02, 2.32, -SL / 2 + .32, -.05, F0)
arc_ = [(2.98 * math.cos(k * PI / 12), 3.45 + 1.32 * math.sin(k * PI / 12)) for k in range(13)]
for (u0, y0), (u1, y1) in zip(arc_, arc_[1:]): H["synagogue vault"].poly(sb, [(u0, y0), (u1, y1), (u1 * 1.012, y1 + .05), (u0 * 1.012, y0 + .05)], -SL / 2 + .3, SL / 2 - .3)
GV, GY = SL / 2 - 3.1, 2.68                             # the women's gallery
H["synagogue wood"].box(sb, -W / 2 + .32, GV, W / 2 - .32, SL / 2 - .32, GY - .16, GY)
for x in (-1.1, 1.1): H["synagogue wood"].box(sb, x - .08, GV + .05, x + .08, GV + .21, F0, GY - .16)
H["synagogue wood"].box(sb, -W / 2 + .32, GV, W / 2 - 1.34, GV + .07, GY, GY + .85); H["synagogue wood"].box(sb, -W / 2 + .32, GV - .05, W / 2 - 1.34, GV + .12, GY + .83, GY + .9); H["synagogue wood"].box(sb, -W / 2 + .32, GV - .02, W / 2 - 1.34, GV + .09, GY + 1.3, GY + 1.36)
for k in range(29): x = -W / 2 + .45 + k * (W - 1.9) / 28; H["synagogue wood"].bar(sb.w(x - .07, GV + .035, GY + .88), sb.w(x + .07, GV + .035, GY + 1.32), .03)
ITEMS["_flight", 11, .98, r4((GY - F0) / 11), "steep"].append(sb.p(W / 2 - 1.32, GV - 11 * .24, F0, -Q))
for k in range(2): sb.item("furniture/bench", -1.4, GV + .9 + k * 1.0, GY, PI)
# the ark at the end wall under its carved crown, the red curtain; the reading platform before it; benches
E0 = -SL / 2 + .32
H["synagogue wood"].box(sb, -1.55, E0, 1.05, E0 + 1.55, F0, F0 + .32)
for x in (-1.25, .55): H["synagogue wood"].box(sb, x, E0 + .02, x + .2, E0 + .62, F0 + .32, F0 + 2.55)
H["synagogue wood"].box(sb, -1.4, E0 + .02, .9, E0 + .72, F0 + 2.5, F0 + 2.75); H["synagogue wood"].poly(sb, [(-1.4, F0 + 2.75), (.9, F0 + 2.75), (.55, F0 + 3.05), (.1, F0 + 3.15), (.05, F0 + 3.4), (-.55, F0 + 3.4), (-.6, F0 + 3.15), (-1.05, F0 + 3.05)], E0 + .3, E0 + .44)
H["synagogue wood"].box(sb, -1.05, E0 + .02, .55, E0 + .1, F0 + .32, F0 + 2.5); H["ark curtain"].box(sb, -1.04, E0 + .5, .54, E0 + .55, F0 + .36, F0 + 2.5); H["gate finials"].box(sb, -1.04, E0 + .49, .54, E0 + .56, F0 + .34, F0 + .4)
H["gate finials"].poly(sb, [(-.45, F0 + 1.55), (-.05, F0 + 1.55), (-.25, F0 + 1.9)], E0 + .55, E0 + .56); H["gate finials"].poly(sb, [(-.45, F0 + 1.78), (-.05, F0 + 1.78), (-.25, F0 + 1.43)], E0 + .551, E0 + .561)
BV = E0 + 3.3
H["synagogue wood"].box(sb, -1.35, BV - .9, .85, BV + .9, F0, F0 + .4)
for (x0, v0, x1, v1) in ((-1.35, BV + .84, .85, BV + .9), (-1.35, BV - .3, -1.29, BV + .9), (.79, BV - .3, .85, BV + .9)): H["synagogue wood"].box(sb, x0, v0, x1, v1, F0 + 1.2, F0 + 1.28); H["synagogue wood"].box(sb, x0, v0, x1, v1, F0 + .4, F0 + .5)
for x in (-1.32, -.8, -.25, .3, .82): H["synagogue wood"].box(sb, x - .03, BV + .84, x + .03, BV + .9, F0 + .4, F0 + 1.2)
H["synagogue wood"].box(sb, -.85, BV - .35, .35, BV + .3, F0 + .4, F0 + 1.35); H["ark curtain"].box(sb, -.92, BV - .42, .42, BV + .36, F0 + 1.35, F0 + 1.45)
for r in range(3):
    for x in (-2.0, 0.0): sb.item("furniture/bench", x, BV + 1.65 + r * .85, F0, PI)
sb.item("furniture/chandelier", -.25, .2, 4.72); sb.item("furniture/candlestand", 1.55, E0 + .6, F0); sb.item("furniture/lectern", -2.3, E0 + 1.6, F0, .4)
# the teacher's house behind it
tb = b.sub(0, (V0 - 8.93) / 2 - .01); TL = 8.93 + V0
walls("house red teacher walls", tb, rect(W - .3, TL), .28, 3.0, [op(-1.2, -TL / 2, .95, FL, 2.15, glass=False), op(1.5, -TL / 2, .9, .85, 2.2), op(1.9, TL / 2, 1.05, FL, 2.15, glass=False), *[op(s * (W - .3) / 2, v, .9, .85, 2.2) for s in SX for v in (-1.6,) if not blocked(tb, s * W * .7, v, b)]], "the teacher's house behind the synagogue: the Jewish school until 1930")
DOORS[.95, 2.0, "panel", GREEN].append(tb.p(-1.2, -TL / 2 + .14, FL, PI)); roof("house red teacher roof", tb, W - .3, TL, 2.98, 5.7)
H["house floors"].box(tb, -W / 2 + .4, -TL / 2 + .26, W / 2 - .4, TL / 2 - .26, -.05, FL); H["house floors"].box(tb, -1.68, -TL / 2, -.72, -TL / 2 + .28, -.05, FL)
furnish(tb, (-W / 2 + .43, -TL / 2 + .28, W / 2 - .43, TL / 2 - .28), [(-1.2, -TL / 2)], ["furniture/bookcase", "furniture/box-bed", "furniture/bureau", "furniture/bench"], FL)

# ================================================================ DE COMMANDERIE: the commander's house, two floors of furnished rooms
b, W, L, T, EV, RG = CMB, 8.87, 17.02, .32, 2.95, 7.9
walls("commander walls", b, rect(W, L), T, EV, [op(W / 2, 0, 1.15, FL, 2.3, glass=False), op(-W / 2, .55, .9, FL, 2.15, glass=False), *[op(W / 2, v, 1.0, .8, 2.35) for v in (-7.0, -5.0, -2.9, 2.9, 5.0, 7.0)], *[op(-W / 2, v, 1.0, .8, 2.35) for v in (4.0, 6.6)], *[op(u, s * L / 2, 1.0, .8, 2.35) for s in SX for u in (-2.2, 2.2)]],
      "De Commanderie on the Meestraat: the commander's house, a hall through the middle, parlour and office to one side, dining room and kitchen to the other, bedrooms under the roof")
DOORS[1.15, 2.16, "panel", OXBLOOD].append(b.p(W / 2 - T / 2, 0, FL, Q)); DOORS[.9, 2.0, "boards", GREEN].append(b.p(-W / 2 + T / 2, .55, FL, -Q))
A("commander roof", {"type": "roof", "form": "gable", "width": W, "length": L, "pitch": r4(math.degrees(math.atan2(RG - EV, W / 2))), "overhang": .16, "shell": .2, "at": [b.p(0, 0, EV - .02)]})
for s in SX:
    for m in SX: H["gable copings"].bar(b.w(m * (W / 2 + .1), s * (L / 2 - .02), EV), b.w(0, s * (L / 2 - .02), RG + .16), .42, .2)
    H["gable copings"].box(b, -.22, s * (L / 2 - .02) - .22, .22, s * (L / 2 - .02) + .22, RG - .1, RG + .45); chimney(b, 0, s * (L / 2 - .5), RG - .9, RG + .85)
    hearth(b, -2.0 if s < 0 else 2.0, s * (L / 2 - T), FL, -s, EV - .1)
    for u in (-1.1, 1.1): attic_window(b, u, s * L / 2, 3.7, side=s); attic_window(b, u, s * (L / 2 - .2), 3.7, side=-s)
A("commander attic air", {"type": "interior", "plan": {"rect": [r4(W - .4), r4(L - .4)]}, "height": 4.6, "at": [b.p(0, 0, EV - .2)]})
H["house floors"].box(b, -W / 2 + T - .02, -L / 2 + T - .02, W / 2 - T + .02, L / 2 - T + .02, -.05, FL); H["house floors"].box(b, W / 2 - T, -.57, W / 2, .57, -.05, FL); H["house floors"].box(b, -W / 2, .1, -W / 2 + T, 1.0, -.05, FL)
HX, HV, AY = 1.25, L / 2 - T + .02, EV - .02            # the hall's half width; the attic's floor
for s in SX:
    partition(b, "v", 0, *sorted((s * HX, s * HV)), FL - .01, AY - .19, [(s * 2.1, .95, 2.05)]); partition(b, "u", s * HX, -W / 2 + T - .02, W / 2 - T + .02, FL - .01, AY - .19, [(2.6, .95, 2.05)] if s < 0 else [(2.6, .95, 2.05), (-3.4, .9, 2.05)])
X0, X1, S0, S1 = -2.1, 1.3, -HX + .07, -HX + 1.07       # the stairwell
n = 15; ITEMS["_flight", n, .98, r4((AY + .02 - FL) / n)].append(b.p(X1 - n * .26, S1 - .01, FL, 0))
for r in ((-W / 2 + T - .02, -HV, W / 2 - T + .02, S0 - .0), (-W / 2 + T - .02, S1, W / 2 - T + .02, HV), (-W / 2 + T - .02, S0, X0, S1), (X1, S0, W / 2 - T + .02, S1)): H["attic floors"].box(b, *r, AY - .2, AY + .02)
for p, q in (((X0, S1 + .04), (X1, S1 + .04)), ((X0, S0), (X0, S1 + .04))):
    H["stair rails"].bar(b.w(*p, AY + .95), b.w(*q, AY + .95), .07)
    for k in range(7): x, z = (p[i] + (q[i] - p[i]) * k / 6 for i in (0, 1)); H["stair rails"].box(b, x - .025, z - .025, x + .025, z + .025, AY, AY + .95)
P0, P1 = (X1 - n * .26, S1 + .03, FL + 1.0), (X0 - .0, S1 + .03, FL + 1.0 + (AY - FL) * (X0 - X1 + n * .26) / (n * .26)); H["stair rails"].bar(b.w(*P0), b.w(*P1), .07); H["stair rails"].box(b, P0[0] - .05, S1 - .02, P0[0] + .05, S1 + .08, FL, FL + 1.1)
for s in SX:                                             # the attic's cross walls, their heads under the slopes
    lim = 3.05; top = lambda u: AY + (W / 2 - abs(u)) * (RG - EV) / (W / 2) - .24
    v = s * 2.6
    for u0, u1, lo in ((-lim - 1.0, -.48, AY), (-.48, .48, AY + 2.05), (.48, lim + 1.0, AY)): H["partitions"].poly(b, [(u0, lo), (u1, lo), (u1, top(u1)), *([(0, top(0))] if u0 < 0 < u1 else []), (u0, top(u0))], v - .06, v + .06)
DR = [(W / 2, 0), (2.6, -HX), (2.6, HX), (-3.4, HX), (0, 2.1), (0, -2.1)]
hw_, hl = W / 2 - T, L / 2 - T
furnish(b, (.07, HX + .07, hw_, hl), DR + [(2.0 + s * .5, hl) for s in SX], ["furniture/longcase-clock", "furniture/cupboard", "furniture/dresser"], FL)                     # the dining room
furnish(b, (-hw_, HX + .07, -.07, hl), DR, ["furniture/dresser", "furniture/barrel", "furniture/barrel", "tools/sack-standing", "furniture/cupboard"], FL)               # the kitchen
furnish(b, (.07, -hl, hw_, -HX - .07), DR, ["furniture/dresser", "furniture/longcase-clock", "furniture/bookcase", "furniture/plank-chest"], FL)                         # the parlour
furnish(b, (-hw_, -hl, -.07, -HX - .07), DR + [(-2 + s * .5, -hl) for s in SX], ["furniture/bureau", "furniture/bookcase", "furniture/bookcase", "furniture/plank-chest"], FL)   # the office
b.item("furniture/bench", 2.6, .95, FL, PI)
for s in SX:
    furnish(b, (-2.3, *sorted((s * 2.7, s * hl))[:1], 2.3, sorted((s * 2.7, s * hl))[1]), [(0, s * 2.7)], ["furniture/plain-bed", "furniture/plank-chest", "furniture/washstand", "furniture/chest-of-drawers"], AY + .02, 0)

# ================================================================ THE MUSEUM BARRACK: a soldiers' room, the guard's, the finds'
b, W, L, T, EV, RG = MUB, 7.64, 26.84, .35, 3.1, 7.0
fr = min(SX, key=lambda s: street_d(*b.xz(s * W / 2, 0)))
dv = (-9.0, 0.0, 9.0)
walls("barrack museum walls", b, rect(W, L), T, EV, [*[op(fr * W / 2, v, 1.05, FL, 2.25, glass=False) for v in dv], *[op(fr * W / 2, v + q, 1.0, .85, 2.3) for v in dv for q in (-2.6, 2.6)], *[op(-fr * W / 2, v + q, 1.0, .85, 2.3) for v in dv for q in (-2.2, 2.2)], *[op(0, s * L / 2, 1.0, .85, 2.3) for s in SX]],
      "the Baracquen museum: three rooms behind red doors and shutters")
for v in dv:
    DOORS[1.05, 2.11, "boards", OXBLOOD].append(b.p(fr * (W / 2 - T / 2), v, FL, fr * Q)); H["house floors"].box(b, fr * W / 2, v - .52, fr * (W / 2 - T), v + .52, -.05, FL)
    for q in (-2.6, 2.6):
        for s in SX: H["shutters red"].box(b, fr * (W / 2) - .03, v + q + s * .74 - .22, fr * (W / 2) + .05, v + q + s * .74 + .22, .85, 2.3)
roof("barrack museum roof", b, W, L, EV - .02, RG)
H["house floors"].box(b, -W / 2 + T - .02, -L / 2 + T - .02, W / 2 - T + .02, L / 2 - T + .02, -.05, FL)
iu, iv = W / 2 - T, L / 2 - T
for c in (-4.5, 4.5): partition(b, "u", c, -iu - .02, iu + .02, FL - .01, EV, [(-fr * 1.2, 1.0, 2.05)]); hearth(b, fr * .9, c + (.07 if c > 0 else -.07), FL, 1 if c > 0 else -1, EV); chimney(b, fr * .3, c, RG - .75, RG + .8, .9, .7)
for k in range(5):                                       # the soldiers' room: cribs for two along the back, muskets and pikes in the racks
    b.item("furniture/plain-bed", -fr * (iu - 1.1), -12.0 + k * 1.72, FL, fr * Q)
b.item("furniture/trestle-table", fr * 1.5, -11.0, FL, Q)
for q in (-.75, .75): b.item("furniture/bench", fr * 1.5 + q, -11.0, FL, Q)
for v0, n in ((-1.9, 8), (2.4, 6)):
    H["racks"].box(b, -fr * iu, v0 - .2, -fr * (iu - .22), v0 + n * .22, FL + 1.0, FL + 1.08); H["racks"].box(b, -fr * iu, v0 - .2, -fr * (iu - .3), v0 + n * .22, FL, FL + .1)
    for k in range(n): b.item("weapons/musket", -fr * (iu - .16), v0 + k * .22, FL + .1, -fr * Q)
b.item("furniture/kitchen-table", fr * 1.4, 1.6, FL); b.item("furniture/ladder-back-chair", fr * 1.4, 2.4, FL, PI); b.item("furniture/ladder-back-chair", fr * 1.4, .8, FL)
b.item("tools/drum", fr * 2.6, -3.6, FL); b.item("furniture/strongbox", -fr * 2.6, 3.6, FL, fr * Q)
for v in (6.4, 8.6, 10.8): H["show cases"].box(b, -fr * .5 - .6, v - .45, -fr * .5 + .6, v + .45, FL, FL + .85); H["show glass"].box(b, -fr * .5 - .58, v - .43, -fr * .5 + .58, v + .43, FL + .85, FL + 1.1)
b.item("furniture/bookcase", -fr * (iu - .25), 12.3, FL, fr * Q); b.item("furniture/lectern", fr * 2.4, 11.6, FL, PI)

# ================================================================ THE POWDER HOUSES
def magazine(name, b, W, L, t, EV, RG, about, dbl):
    walls(f"{name} walls", b, rect(W, L), t, EV, [op(0, L / 2, 1.2, .15, 2.2, glass=False, surround=KEY), *[op(s * W / 2, v, .22, 1.5, 2.1, glass=False) for s in SX for v in ((-L / 4, L / 4) if dbl else (0,))]], about)
    DOORS[1.2, 2.05, "iron", OXBLOOD].append(b.p(0, L / 2 - t + .15, .15)); roof(f"{name} roof", b, W, L, EV - .02, RG)
    H["house floors"].box(b, -W / 2 + t - .02, -L / 2 + t - .02, W / 2 - t + .02, L / 2 - t + .02, -.3, .15); H["house floors"].box(b, -.6, L / 2 - t, .6, L / 2 + .02, -.05, .15)
    H["gate brick"].box(b, -W / 2 + .02, -L / 2 + .02, W / 2 - .02, L / 2 - .02, -1.0, .0)
    iu, iv = W / 2 - t, L / 2 - t; n = int((2 * iv - 1.6) / .78)
    for s in SX:
        for r in range(2 if dbl else 1):
            u = s * (iu - .42 - r * .78)
            H["racks"].box(b, u - .4, -iv + .1, u + .4, -iv + .15 + n * .78, .15, .25)
            if dbl: H["racks"].box(b, u - .4, -iv + .1, u + .4, -iv + .15 + n * .78, 1.2, 1.26)
            for k in range(n):
                b.item("furniture/barrel", u, -iv + .55 + k * .78, .25)
                if dbl and (k + r) % 3: b.item("furniture/barrel", u, -iv + .55 + k * .78, 1.26)
    for s in SX: chimney(b, 0, s * (L / 2 - .3), RG - .5, RG + .55, .55, .5)


magazine("powder house", KRB, 7.9, 13.2, 1.1, 4.0, 7.95, "the Nieuwe Kruithuis in the hollow of the south-west bastion: room for 45,000 pounds of powder between walls over a metre thick", True)
OMB.y = max(ground(*OMB.xz(u, v)) for u in (-2, 0, 2) for v in (-3, 0, 3)) + .02
magazine("old magazine", OMB, 4.7, 6.8, .75, 2.9, 5.2, "the old magazine in the north-east bastion", False)
fence = [(-35.6, 91.0), (-41.2, 88.6), (-47.2, 104.8), (-34.8, 109.5), (-28.8, 92.7), (-33.0, 91.3)]
for p, q in zip(fence, fence[1:]):
    n = int(math.dist(p, q) / .3)
    for k in range(n + 1): x, z = p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n; y = ground(x, z); H["pickets"].hull8([(x + c * r, y + h_, z + e_ * r) for h_, r in ((-.1, 1), (2.0, .4)) for c, e_ in ((-.055, -.055), (.055, -.055), (.055, .055), (-.055, .055))])
    for h_ in (.5, 1.55): H["pickets"].bar((p[0], ground(*p) + h_, p[1]), (q[0], ground(*q) + h_, q[1]), .07, .1)

# ================================================================ THE HORSE MILL
b, W, L = RSB, min(RS[2:4]), max(RS[2:4])
fv = min(SX, key=lambda s: street_d(*b.xz(0, s * L / 2)))
walls("horse mill walls", b, rect(W, L), .18, 2.7, [op(0, fv * L / 2, 2.4, .05, 2.4, glass=False), *[op(s * W / 2, v, .9, 1.1, 1.9) for s in SX for v in (-2, 2)]], "the Rosmolen: a horse walked the great wheel round when the wind failed")
roof("horse mill roof", b, W, L, 2.68, 7.2, copings=False, over=.35, shell=.14); A("horse mill air", {"type": "interior", "plan": {"rect": [r4(W - .2), r4(L - .2)]}, "height": 7, "at": [b.p()]})
H["house floors"].box(b, -W / 2 + .1, -L / 2 + .1, W / 2 - .1, L / 2 - .1, -.05, .06)
H["mill oak"].box(b, -.18, -.18, .18, .18, .06, 5.6); H["mill oak"].box(b, -1.9, -.12, 1.9, .12, 5.3, 5.55)
for k in range(8): a = k * PI / 4; H["mill oak"].bar(b.w(0, 0, 2.9), b.w(2.3 * math.cos(a), 2.3 * math.sin(a), 2.9), .14); a2 = a + PI / 4; H["mill oak"].bar(b.w(2.3 * math.cos(a), 2.3 * math.sin(a), 2.9), b.w(2.3 * math.cos(a2), 2.3 * math.sin(a2), 2.9), .22, .3); H["mill oak"].bar(b.w(0, 0, 4.3), b.w(2.2 * math.cos(a), 2.2 * math.sin(a), 2.95), .09)
b.item("components/millstone", -2.6, -fv * 2.9, .5); H["mill oak"].box(b, -3.4, -fv * 3.7, -1.8, -fv * 2.1, .05, .5); b.item("components/tun", -2.6, -fv * 2.9, .5); b.item("tools/sack-standing", 2.6, -fv * 3.6, .06); b.item("tools/sack-standing", 1.9, -fv * 3.8, .06, .5)

# ================================================================ THE POST MILL on its mound in the north bastion
mx, mz = -28.0, -103.1
MY = ground(mx, mz)
b = B(mx, mz, math.radians(-39), MY); MB = b
BW, BL, M1, M2, ME, MR = 3.7, 5.3, 3.55, 5.9, 8.3, 10.6    # the body, its two floors, its eaves and the crown of its round roof
for a in range(4):                                       # the trestle: brick piers, crosstrees, quarter bars, the post
    q = b.sub(0, 0, 0, a * Q + PI / 4); H["gate brick"].box(q, 2.3, -.4, 3.1, .4, -.6, .75 + (0 if a % 2 else .32)); H["mill oak"].bar(q.w(2.75, 0, 1.05 + (0 if a % 2 else .32)), q.w(.12, 0, 2.75), .26)
for a in (0, 1): H["mill oak"].bar(*[b.sub(0, 0, 0, a * Q + PI / 4).w(s * 3.0, 0, .9 + (0 if a else .32)) for s in SX], .28)
H["mill oak"].box(b, -.32, -.32, .32, .32, 1.35, M1 + 2.0); H["mill oak"].box(b, -BW / 2, -.24, BW / 2, .24, M1 + 1.98, M1 + 2.3)
walls("mill walls", b, rect(BW, BL), .09, ME - M1 + .25, [op(0, -BL / 2, 1.05, .25, 2.15, glass=False), *[op(s * BW / 2, v, .4, y, y + .5) for s in SX for v, y in ((-1.4, 1.3), (1.5, 3.7))]], "the post mill: the whole black body turns on its post to face the wind (the copy, 1980, of the mill of 1619)", y=M1 - .25)
arc_ = [(BW / 2 * 1.05 * math.cos(k * PI / 12), ME + (MR - ME) * math.sin(k * PI / 12) ** .8) for k in range(13)]
for (u0, y0), (u1, y1) in zip(arc_, arc_[1:]): H["mill roof"].poly(b, [(u0, y0), (u1, y1), (u1 * .95, ME + (y1 - ME) * .95 - .02), (u0 * .95, ME + (y0 - ME) * .95 - .02)], -BL / 2 - .22, BL / 2 + .22)
for s in SX: H["mill boards"].poly(b, [(u * .955, ME - .05 + (y - ME) * .96) for u, y in arc_], s * (BL / 2 - .05) - .05, s * (BL / 2 - .05) + .05)
A("mill air", {"type": "interior", "plan": {"rect": [BW - .1, BL - .1]}, "height": 7, "at": [b.p(0, 0, M1 - .2)]})
for y0 in (M1,): H["mill floors"].box(b, -BW / 2 + .07, -BL / 2 + .07, BW / 2 - .07, BL / 2 - .07, y0 - .2, y0)
SX0, SV0, SV1 = BW / 2 - .1 - .95, -2.17, -.2            # the hatch of the inner stair, between the great beam and the tail wall
for r in ((-BW / 2 + .07, -BL / 2 + .07, SX0, BL / 2 - .07), (SX0, -BL / 2 + .07, BW / 2 - .07, SV0), (SX0, SV1, BW / 2 - .07, BL / 2 - .07)): H["mill floors"].box(b, *r, M2 - .14, M2)
n = 8; ITEMS["_flight", n, .92, r4((M2 - M1) / n), "steep"].append(b.p(SX0 + .94, SV0 + n * .24, M1, Q))
n = 13; run = .24; ITEMS["_flight", n, 1.2, r4(M1 / n), "steep"].append(b.p(-.6, -BL / 2 - n * run - .55, 0, -Q)); H["mill floors"].box(b, -.76, -BL / 2 - .56, .76, -BL / 2 + .1, M1 - .2, M1)
for s in SX: H["mill oak"].bar(b.w(s * .7, -BL / 2 - n * run - .5, .95), b.w(s * .7, -BL / 2 - .3, M1 + .95), .07); H["mill oak"].box(b, s * .7 - .05, -BL / 2 - .5, s * .7 + .05, -BL / 2 - .4, M1 - .2, M1 + 1.0); H["mill oak"].box(b, s * .7 - .05, -BL / 2 - n * run - .5, s * .7 + .05, -BL / 2 - n * run - .4, 0, 1.0)
H["mill oak"].bar(b.w(-1.0, -BL / 2 + .1, M1 - .4), b.w(-1.0, -BL / 2 - 6.2, .9), .24); H["mill oak"].box(b, -1.07, -BL / 2 - 6.3, -.93, -BL / 2 - 6.16, -.3, 1.05)
DOORS[1.05, 1.9, "boards", 0x1d2a26].append(b.p(0, -BL / 2 + .04, M1, PI))
HY, HZ, SR = 8.55, BL / 2 + .55, 8.0                     # the windshaft, the sails: common lattice sails, at rest in a cross
H["mill oak"].bar(b.w(0, -BL / 2 + .4, HY - .35), b.w(0, HZ + .1, HY), .42)
for y, x in ((HY - .52, BW / 2 - .12),): H["mill oak"].box(b, -x, BL / 2 - .45, x, BL / 2 - .15, y - .2, y + .28); H["mill oak"].box(b, -x, -BL / 2 + .25, x, -BL / 2 + .5, y - .5, y - .05)
ITEMS["_brake"].append(b.p(0, 1.0, HY - .15))
for k in range(4):
    a = PI / 4 + .12 + k * Q; ca, sa = math.cos(a), math.sin(a); pt = lambda r, t, dz=0: b.w(r * ca - t * sa, HZ + dz + (.06 if k % 2 else -.1), HY + r * sa + t * ca)
    H["mill sails"].bar(pt(0, 0), pt(SR, 0), .2, .2)
    for t in (.62, 1.22, -.3): H["mill sails"].bar(pt(1.3, t, -.1), pt(SR - .05, t, -.04), .05)
    for j in range(20): r = 1.35 + j * (SR - 1.45) / 19; H["mill sails"].bar(pt(r, -.32, -.02), pt(r, 1.24, -.1), .045)
    H["mill boards"].hull8([pt(r, t, dz) for dz in (-.03, .0) for r, t in ((1.35, -.42), (SR, -.42), (SR, -.12), (1.35, -.12))])
b.item("components/millstone", -.35, 1.8, M2); b.item("components/tun", -.35, 1.8, M2); b.item("components/hopper-horse", -.35, 1.8, M2 + .55); H["mill oak"].box(b, -.5, 1.65, -.2, 1.95, M1 + 1.2, M2 - .13); H["mill oak"].box(b, -1.1, 1.65, .15, 2.35, M1, M1 + .75)
b.item("tools/sack-standing", -1.4, 2.2, M1); b.item("tools/sack-standing", 1.35, 2.2, M1, .7); b.item("tools/sack", -1.2, -1.6, M2, .3)
for k in range(44):                                     # the round hedge at the mound's foot, open to the street
    a0, a1 = (k * 2 * PI / 48 + 1.9 for k in (k, k + 1)); p, q = ((mx + 8.6 * math.cos(a), mz + 8.6 * math.sin(a)) for a in (a0, a1)); H["hedges"].bar((p[0], ground(*p) + .4, p[1]), (q[0], ground(*q) + .4, q[1]), .7, .95)

# ================================================================ TREES, HEDGES, LAMPS, WELLS, THE FLAG
def lime(pts, name, r, h, th, about=None):
    at = [[r4(x), r4(ground(x, z) - .1), r4(z), r4(k * 2.4 % 6.28)] for k, (x, z) in enumerate(pts)]
    A(f"{name} trunks", {"type": "column", "radius": r4(.13 + th * .03), "height": r4(th + .5), "sides": 6, "taper": .75, "at": at}, about)
    A(f"{name} crowns", {"type": "loft", "axis": "y", "sides": 7, "at": [[x, r4(y + th), z, a] for x, y, z, a in at], "sections": [{"s": 0, "a": r * .45, "b": r * .4}, {"s": h * .22, "a": r * .95, "b": r}, {"s": h * .6, "a": r, "b": r * .85, "u": .15}, {"s": h * .88, "a": r * .55, "b": r * .6}, {"s": h, "a": .15, "b": .15}]})


LIMES = [f.centre if not f.outer else f.outer[0] for f in SITE.features if f.tags.get("natural") == "tree" and math.dist(f.outer[0] if f.outer else f.centre, (0, 0)) < 40]
lime(LIMES, "lime", 2.1, 3.9, 2.9, "seventeen limes round the square, cut back every few years")
free = lambda x, z, r=2.6: all(abs(p) > W / 2 + r or abs(q) > L / 2 + r for o, W, L in SOLID for p, q in [o.loc(x, z)])
GARDEN = [p for p in [(-54, -10.5), (-13.5, -42), (-60, 34), (-36, 70), (-50, 72), (-62, 19), (-57, -43), (-62.5, -37), (62, -20), (64, 12), (-24, 45), (24, 38), (60, -62), (-26, -84), (66, 80), (90, 62), (96, 74), (-96, -8), (-104, 6), (-88, 4), (-104, -14), (88, -76), (100, -60), (-52, 112), (-28, 104), (8, -104), (-48, -118)] if free(*p) and street_d(*p) > 1.7]
WOOD = [(48, -160), (62, -150), (66, -128), (56, -138), (-140, -112), (-126, -112), (-112, -94), (-128, -76), (-116, -70), (110, 200), (122, 218), (136, 200), (120, 205), (230, 60), (246, 74), (232, 88), (10, 150), (22, 160), (44, 170), (52, 184), (150, 145), (168, 150), (190, 150), (200, 120), (176, 20), (160, 30), (200, 10), (150, 60), (166, 90)]
for nm, side_ in (("envelope", 1), ("south-east envelope", 1)):  # two rows of trees along the covered way
    E_ = OUTWORKS[nm]
    for i in range(len(E_.P)):
        d = 11.2 if E_.S[i] is G.S_ENV else 3.4; a, z_ = E_.dir[i][2], 0
        for k in range(int(a / 11)):
            x, z = E_.at(i, 6 + k * 11 + (5 if d < 5 else 0), d)
            if inside(x, z, E_.P) and min(seg_d((x, z), E_.P[j], E_.P[(j + 1) % len(E_.P)]) for j in range(len(E_.P))) > 3 and all(math.dist((x, z), p) > 5 for p in WOOD) and math.dist((x, z), (-181, -160)) > 9 and math.dist((x, z), (272, 174)) > 9 and math.dist((x, z), (1, -152)) > 8: WOOD.append((x, z))
lime([p for p in WOOD + GARDEN if ground(*p) > 1.9 and free(*p, 2)], "tree", 3.3, 6.4, 3.2, "oaks and ashes along the envelope's covered way and in the gardens")
for f in SITE.features:
    if f.tags.get("barrier") == "hedge" and all(ground(*p) > 1.4 and inside(*p, G.FORT) for p in f.outer):
        for p, q in zip(f.outer, f.outer[1:]):
            n = max(1, round(math.dist(p, q) / 5)); R = [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n + 1)]
            for a, c in zip(R, R[1:]): H["hedges"].bar((a[0], ground(*a) + .35, a[1]), (c[0], ground(*c) + .35, c[1]), .5, .9)
for o, W, L in SOLID:                                    # clipped garden hedges behind the houses
    if o.y != TOWN or L < 9 or o in (CHB, SYB, KRB, RSB): continue
    for s in SX:
        R = [(s * (W / 2 + 3.2), v) for v in (-L / 2, L / 2)]
        if all(free(*o.xz(*p), .9) and street_d(*o.xz(*p)) > 3.2 and ground(*o.xz(*p)) < TOWN + .05 for p in R + [(R[0][0], 0)] + [(R[0][0], q * L / 4) for q in SX]): H["hedges"].bar(o.w(*R[0], .4), o.w(*R[1], .4), .55, .9)
LAMPS = []
for st in STREETS[:-1]:
    for a, c in zip(st, st[1:]):
        for k in range(1, int(math.dist(a, c) / 13) + 1):
            t = k * 13 / math.dist(a, c) - .3; n = (-(c[1] - a[1]) / math.dist(a, c), (c[0] - a[0]) / math.dist(a, c))
            p = (a[0] + (c[0] - a[0]) * t + n[0] * 2.7, a[1] + (c[1] - a[1]) * t + n[1] * 2.7)
            if inside(*p, G.FORT) and free(*p, .35) and street_d(*p) > 2.2 and abs(ground(*p) - TOWN) < .02 and all(math.dist(p, q) > 17 for q in LAMPS): LAMPS.append(p)
ITEMS["modern/street/heritage-lamp"] = [[r4(x), TOWN, r4(z), 0] for x, z in LAMPS]
for x, z in ((-65.4, .7), (69.7, -52.8), (-32.2, 87.3)): H["street stone"].box(B(x, z, .4, ground(x, z)), -.9, -.9, .9, .9, -.4, .12)
ITEMS["furniture/village-pump"] = [[r4(x), r4(ground(x, z) + .12), r4(z), a] for x, z, a in ((-65.4, .7, .4), (69.7, -52.8, 2), (-32.2, 87.3, 1))]
for k in range(5): a = .5 + k * 2 * PI / 5; ITEMS["furniture/bench"].append([r4(-1 + 13.6 * math.cos(a)), r4(TOWN + .1), r4(-2 + 13.6 * math.sin(a)), r4(-a - Q)])
q = B(-8.9, 14.9, .6, TOWN + .1)                         # the wooden donkey, the garrison's punishment
H["red timber"].poly(q.sub(0, 0, 0, Q), [(-.16, 1.25), (.16, 1.25), (0, 1.55)], -.9, .9)
for s in SX:
    for m in SX: H["red timber"].bar(q.w(s * .75, m * .1, 1.3), q.w(s * .9, m * .4, 0), .09)
H["red timber"].poly(q, [(.85, 1.3), (1.0, 1.95), (1.35, 1.85), (1.3, 1.65), (1.1, 1.6), (1.05, 1.3)], -.06, .06)
fx, fz = -48.0, -101.0; fy = ground(fx, fz); H["mill sails"].box(B(fx, fz, 0, fy), -.07, -.07, .07, .07, -.3, 10.5)
for i, c in enumerate(("red", "white", "blue")): H["flag " + c].box(B(fx, fz, .5, fy), .08, -.015, 2.7, .015, 9.7 - i * .56, 10.26 - i * .56)

# ================================================================ WRITTEN OUT
WALKED = ("house floors", "bridge decks", "church floor", "synagogue floor", "attic floors", "mill floors", "earth covers", "cobbled streets", "brick lanes", "street middles", "gun platforms", "casemate floors")
ABOUT = {"red timber": "the bridges' rails, the drawbridges and all the garrison's woodwork, in oxblood red", "bridge piles": "rows of oak piles in the moat", "palisades": "palisades on the berm either side of the gates", "gable copings": "brick copings up the gables",
         "cobbled streets": "the streets running out from the square, cobbled", "mill sails": "the sails, stocks and lattice, and the flagstaff", "synagogue vault": "the boarded barrel vault, blue", "pickets": "the fence round the powder house"}
for n, h in list(H.items()): h.part(n, ABOUT.get(n), **({"walked": True} if n in WALKED else {}))
for path, at in sorted(ITEMS.items(), key=str):
    if path == "_cannon": A("guns", {"type": "item", "item": "items/components/fortress-gun", "params": {"l": 2.9, "bore": .15}, "at": at}, "iron guns on their truck carriages")
    elif path == "_organ": A("organ", {"type": "item", "item": "items/furniture/organ", "params": {"W": 2.4, "H": 3.0}, "at": at}, "the organ on its gallery")
    elif path == "_brake": A("brake wheel", {"type": "item", "item": "items/components/face-gear", "params": {"r": 1.15, "n": 32}, "at": at, "solid": False}, "the brake wheel on the windshaft")
    elif path[0] == "_flight": _, n, w, rise, *st = path; A(f"stairs {n} {'steep ' if st else ''}{len(at)}{'' if w > 1 else ' inside'}{r4(w)}", {"type": "flight", "run": .24 if st else .27 if n == 16 else .26, "width": w, "steps": n, "rise": rise, "landing": .5 if n == 17 else 0, "railing": False, "at": at, **({"steep": True} if st else {})})
    else: A(path.split("/")[-1] + "s", {"type": "item", "item": "items/" + path, "at": at, **({"solid": False} if path.split("/")[-1] in ("chandelier", "musket", "hopper-horse", "tun") else {})})
HEAD = {"pointed": {"profile": "pointed", "spread": .75}}
LOOKS = defaultdict(list)
for k, ((w, h, lk, col, *more), at) in enumerate(sorted(DOORS.items(), key=str)):
    A(f"doors {k + 1}", {"type": "marker", "role": "door", "at": at, "data": {"w": w, "h": h, **({"spring": more[0], "head": HEAD.get(more[1] if len(more) > 1 else "", ROUND)} if more else {})}})
    LOOKS[lk, col, 2 if w > 1.3 else 1] += [[p[0], p[2]] for p in at]
write_json("assets/doors/bourtange.json", {"name": "Bourtange: doors", "building": "bourtange", "_about": "Vesting Bourtange: panelled doors in dark green and oxblood on the houses, boarded ones on the barracks, the casemates and the latrines, iron-strapped on the powder houses",
                                           "doors": [{"markers": True, "near": n, "look": lk, "color": f"#{col:06x}", "accent": "#23211f" if lk != "panel" else "#b08d3c", "leaves": lv} for (lk, col, lv), n in LOOKS.items()]})
D.first(["moat water", "fort earthwork", *OUTWORKS])
D.write("assets/architecture/bourtange.json", "Vesting Bourtange",
        "VESTING BOURTANGE, Groningen, as it stood in 1742 and stands again: a five-bastioned star fort in the marsh on the road to Germany, begun for William of Orange in 1580. Over the outer moat to the envelope and the crownwork, over the drawbridges and through "
        "the Friesche or the Munsterse Poort to the round market square under its limes, where ten streets meet; brick barracks and houses, the church and the synagogue, the powder house in its bastion, the post mill on its mound; and all the way round the ramparts, "
        "past the guns, over the south gate and down the plank stairs. After OpenStreetMap (c OpenStreetMap contributors, ODbL 1.0) and the height model AHN.", site={"glazed": True})
p = os.path.join(ROOT, "assets/architecture/bourtange.json"); s = open(p).read()
s = re.sub(r'"(verts|faces)": \[([^\]]*)\]', lambda m: f'"{m[1]}": [' + re.sub(r"\s+", "", m[2]) + "]", s)
open(p, "w").write(s)

# ---- the finish
YEL, RED = ["#d9cdb2", "#cdb88a", "#bda678", "#dac9a0"], ["#c9beb0", "#a4573f", "#8e4836", "#b56a4e"]      # the pale yellow brick of Groningen, the red
PAN, BLACKPAN = ["#b5603c", "#6d3521", "#cc7a52", "#9a4c2f"], ["#3a3b3d", "#1f2021", "#4b4c4e", "#2c2d2e"]
GRASS, HEDGE, LEAF = ["#6f8a45", "#5f7a3a", "#80994f", "#4f6a30"], ["#45602f", "#385026", "#547038", "#2d411f"], ["#5d7a3a", "#4c682f", "#6d8b46", "#3c5526"]
OXB, WHITE = "#7a2a20", ["#efece4", "#e2ded3", "#f7f5ef", "#cfcabd"]
walls_of = lambda c: [f"{n} walls" for n in COLOR[c]]
roofs_of = lambda ns: [f"{n} roof" for n in ns]
brick = lambda parts, pal, **kw: {"parts": parts, "pattern": "stone/brick", "palette": pal, "scale": .7, **kw}
allw = [n for n in D.build if n.endswith(" walls")]
yellow = walls_of("yellow") + ["commander walls", "barrack museum walls", "powder house walls", "old magazine walls"]
red = walls_of("red") + ["house red teacher walls"]
every = lambda c: [n for n in COLOR[c]]
fin = {"name": "Vesting Bourtange", "building": "architecture/bourtange", "_about": "grassed earthworks and still water, yellow and red brick under orange pantiles, white church and synagogue, all the timber in oxblood red",
       "stone": {"color": "#cdb88a", "accent": "#bda678", "pat": "brick"},
       "rules": [
           {"parts": ["moat water"], "color": "#4d6466", "accent": "#5f7a7c"},
           {"parts": ["fort earthwork", "earth covers", *OUTWORKS], "pattern": "materials/grass", "palette": GRASS, "scale": 1.6},
           {"parts": ["cobbled streets", "market square"], "pattern": "floors/sampietrini", "palette": ["#8d8578", "#6f685d", "#a39a8b", "#7d7568"], "_about": "field cobbles"},
           {"parts": ["street middles", "brick lanes"], "pattern": "stone/brick", "palette": ["#7d7164", "#94604c", "#7f5242", "#a57460"], "_about": "klinkers"},
           {"parts": ["hedges"], "pattern": "materials/grass", "palette": HEDGE},
           {"parts": ["lime crowns", "tree crowns"], "pattern": "materials/grass", "palette": LEAF, "scale": 2},
           {"parts": ["lime trunks", "tree trunks"], "color": "#5d5344"},
           {"parts": ["red timber", "gate leaves", "shutters red", *[n for n in allw if n.startswith("latrine")], "sentry boxes"], "side": "out", "pattern": "timber/planks", "turn": 90, "palette": [OXB, "#6a231a", "#8a352a", "#571b14"], "_about": "oxblood red"},
           {"parts": ["red timber", "gate leaves", "shutters red", "secreet bench", *[n for n in allw if n.startswith("latrine")], "sentry boxes"], "pattern": "timber/planks", "palette": [OXB, "#6a231a", "#8a352a", "#571b14"]},
           {"parts": ["shutters green"], "color": "#2c4a3c"},
           {"parts": names("sentry box roof", "sentry box top", "lead caps", "church turret skirt", "church turret spire"), "pattern": "roofs/slate", "palette": "slate"},
           {"parts": ["church turret"], "pattern": "roofs/slate", "palette": "slate", "_about": "slate hung"},
           {"parts": ["bridge decks", "gun platforms", "sentry box floors", "palisades", "pickets", "bridge piles", "stair rails"], "pattern": "timber/planks", "palette": "oak-grey"},
           {"parts": names("stairs 17"), "pattern": "timber/planks", "palette": "oak-grey"},
           {"parts": names("stairs "), "pattern": "timber/boards", "palette": "oak"},
           {"parts": ["iron", "hearth backs"], "color": "#26251f"},
           {"parts": ["gate finials"], "color": "#b98d3a", "_about": "gilt"},
           {"parts": ["attic frames", "church trim"], "color": "#f3f1ea"}, {"parts": ["attic panes"], "color": "#2f3a40"},
           {"parts": [f"{n} tracery" for n in allw] + ["kind:tracery"], "color": "#f3f1ea", "_about": "white glazing bars"},
           {"parts": ["synagogue verge"], "color": "#1f3340"},
           {"parts": ["synagogue vault"], "pattern": "timber/boards", "palette": ["#24404a", "#2f5360", "#274955", "#38606c"], "_about": "blue boards"},
           {"parts": ["ark curtain"], "pattern": "fabrics/damask", "palette": "damask-red"},
           {"parts": ["synagogue wood", "church wood"], "pattern": "timber/planks", "palette": "oak"},
           {"parts": ["church floor", "synagogue floor"], "pattern": "floors/flagstones", "palette": "stone"},
           {"parts": ["synagogue roof", "commander roof"], "side": "in", "pattern": "timber/boards", "palette": "oak-grey"},
           {"parts": [r for r in names("") if r.endswith(" roof") and r not in ("synagogue roof", "commander roof", "horse mill roof", "mill roof", "church roof")], "surface": "ceiling", "pattern": "timber/boards", "palette": "oak-grey", "_about": "the ceilings: boards"},
           {"parts": ["synagogue roof"], "surface": "roof", "pattern": "roofs/coppi", "palette": BLACKPAN, "scale": .7},
           {"parts": ["synagogue roof", "synagogue walls"], "side": "out", "pattern": "stone/stucco lines", "palette": WHITE},
           {"parts": ["church roof"], "surface": "roof", "pattern": "roofs/coppi", "palette": ["#8a7a6a", "#57493d", "#9d8e7e", "#6f6153"]},
           {"parts": ["synagogue gables", "church walls", "church roof"], "pattern": "stone/plaster", "palette": WHITE},
           {"parts": ["church plinth"], "color": "#7f857f"},
           {"parts": ["friesche poort roof"], "pattern": "roofs/slate", "palette": ["#5d5348", "#4a4138", "#6f6558", "#38312a"], "_about": "oak shingles"},
           {"parts": ["horse mill roof"], "side": "in", "pattern": "timber/boards", "palette": "oak-grey"},
           {"parts": ["kind:roof"], "surface": "roof", "pattern": "roofs/coppi", "palette": PAN, "scale": .7, "_about": "orange pantiles"},
           {"parts": names("latrine"), "pattern": "timber/planks", "palette": [OXB, "#6a231a", "#8a352a", "#571b14"]},
           {"parts": ["horse mill walls", "horse mill roof"], "pattern": "timber/weatherboard", "palette": "tarred"},
           brick(roofs_of(every("yellow")) + ["commander roof", "barrack museum roof", "powder house roof", "old magazine roof"], YEL, _about="their gables"), brick(roofs_of(every("red")) + ["house red teacher roof"], RED),
           {"parts": roofs_of(every("white")), "pattern": "stone/plaster", "palette": WHITE},
           {"parts": ["mill walls", "mill roof", "mill boards"], "side": "out", "pattern": "timber/planks", "turn": 90, "palette": "tarred"},
           {"parts": ["mill walls", "mill roof", "mill boards", "mill floors", "mill oak", "racks", "show cases"], "pattern": "timber/planks", "palette": "oak"},
           {"parts": ["mill sails"], "color": "#e9e4d6"},
           {"parts": ["flag red"], "color": "#ae1c28"}, {"parts": ["flag white"], "color": "#f5f5f2"}, {"parts": ["flag blue"], "color": "#21468b"},
           {"parts": ["show glass"], "color": "#a9bcc0"},
           {"parts": ["house floors", "attic floors"], "surface": "floor", "pattern": "timber/boards", "palette": "oak"},
           {"parts": ["casemate floors"], "pattern": "stone/brick", "palette": "brick"},
           {"parts": ["partitions", "chimney breasts"], "pattern": "stone/plaster", "palette": WHITE},
           {"parts": names("casemate walls", "gate vault"), "pattern": "stone/brick", "palette": YEL},
           {"parts": ["gate stone", "street stone", "friesche poort front surrounds"], "pattern": "stone/plaster", "palette": ["#d5d0c2", "#c6c0b0", "#e2ddd0", "#aaa493"]},
           brick(["gate brick yellow", *names("friesche poort")], YEL), brick(["gate brick", *names("munsterse poort", "postern")], RED), brick(names("casemate front"), RED),
           {"parts": red + yellow + walls_of("white"), "side": "in", "pattern": "stone/plaster", "palette": WHITE},
           brick(yellow, YEL), brick(red + ["gable copings", "chimneys"], RED), {"parts": walls_of("white"), "pattern": "stone/plaster", "palette": WHITE},
           {"side": "in", "pattern": "stone/plaster", "palette": WHITE}]}
write_json("assets/finishes/bourtange.json", fin)
index_add(("Architecture", "architecture/bourtange"), ("Finishes", "finishes/bourtange"), ("Doors", "doors/bourtange"), ("Items: components", "items/components/fortress-gun"))
