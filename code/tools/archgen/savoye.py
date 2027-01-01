"""savoye.py -- THE VILLA SAVOYE, Poissy (2026-12-29): the box on stilts, its ramp, its hanging garden and its solarium.
    python3 code/tools/archgen/savoye.py
x across, z along the ramp, +z the front one drives round to (the curved glass). Levels: G the ground, F1 the living floor, F2 the roof."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import FLAT, at, op, r4, tiles, wall_at
from monument import Site, box

BAY = 4.75                                                  # MEASURED: the grid of the posts
G, F1, F2, SLAB = .1, 3.2, 6.4, .3
X, Z = 2 * BAY + .1, 2 * BAY + 1.25                         # the upper box, half across and half along: it oversails the posts to front and back
RX, RZ0, RZ1, LAND = 1.42, -4.6, 4.6, -5.95                 # the ramp: its half width, its flights' ends, its landing's
TX, TZ = X - .25, -6.1                                      # the hanging garden: x RX..TX, z TZ..RZ1
SX, SZ, SR = -2.95, 3.0, 1.3                                # the winding stair
WALL, GREEN, GLASSY = .25, .15, dict(glass=True)
QUARTER = math.pi / 2


class Slopes:
    """slabs along z whose tops run from one height to another: a ramp's flights and the low walls beside them, as one mesh"""
    def __init__(self): self.V, self.F = [], []

    def add(self, x0, x1, z0, z1, y0, y1, thick=None, foot=None):
        """top y0 at z0, y1 at z1; `thick` below it, or down to the level `foot`"""
        o = len(self.V) // 3; low = lambda y: foot if thick is None else y - thick
        for z, y in ((z0, y0), (z1, y1)):
            for x, h in ((x0, low(y)), (x1, low(y)), (x1, y), (x0, y)): self.V += [r4(x), r4(h), r4(z)]
        for a, b, c, d in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): self.F += [o + a, o + b, o + c, o + a, o + c, o + d]

    def part(self, **kw): return {"type": "mesh", "verts": self.V, "faces": self.F, "at": [at(0, 0, 0)], **kw}


def arc(cx, cz, r, a0, a1, n):
    """points on a circle, the angles in degrees from +x toward +z"""
    return [(r4(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n))), r4(cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))) for k in range(n + 1)]


def screen(path, h, t=.12):
    """a thin wall along a curve"""
    return {"type": "sweep", "profile": [[-t / 2, 0], [-t / 2, h], [t / 2, h], [t / 2, 0]], "path": path, "step": .4, "caps": True}


def bays(length, open_from=None, open_to=None):
    """a strip window's panes on a face, one to a bay; from `open_from` to `open_to` along it there is no glass"""
    n = 4; w = (length - .5) / n
    out = []
    for k in range(n):
        u = (k - (n - 1) / 2) * w; bare = open_from is not None and open_from - .5 < u < open_to + .5
        out.append(op(u, w - .12, F1 + 1.0 - F1 + SLAB, F1 + 2.2 - F1 + SLAB, FLAT, glass=not bare))
    return out


def ground(A, D):
    A("lawn", box(44, 48, .1, [at(0, -.02, 0)], walked=True)); A("drive", box(2 * X + 1, 2 * Z + 3, G + .02, [at(0, 0, .5)], walked=True), about="the drive under the house: the front's curve is the turning circle of a car of 1929")
    hx, hz = 6.9, 1.0; n = 11; curve = arc(0, hz, hx, 0, 180, n); back = -2 * BAY + .1
    pts = [(hx, back), *curve, (-hx, back)]; H = F1 - SLAB - G; seg = 2 * hx * math.sin(math.pi / n / 2)
    pane = [op(s * seg / 4, seg / 2 - .07, .12, H - .12, FLAT, glass=True) for s in (-1, 1)]; middle = 1 + n // 2
    faces = {str(k): pane for k in range(1, n + 1)}
    faces[str(middle)] = [op(0, 1.2, 0, 2.2, FLAT, glass=False)]
    faces["0"] = [op(2.6, 2.6, 0, 2.3, FLAT, glass=False), op(-3.6, 1.6, 1.3, 2.3, FLAT, glass=True)]; faces[str(n + 1)] = [op(0, 6.0, 1.5, 2.3, FLAT, glass=True)]
    faces[str(n + 2)] = [op(-4.2, .95, 0, 2.1, FLAT, glass=False), op(2, 5.0, 1.5, 2.3, FLAT, glass=True)]
    A("ground walls", {"type": "enclosure", "plan": {"points": pts}, "thickness": GREEN, "height": r4(H), "glass": True, "faces": faces, "at": [at(0, G, 0)]}, about="THE GROUND FLOOR, set back and painted green so that the box above seems to float; its glass is bent round the hall")
    A("hall floor", {"type": "prism", "plan": {"points": pts}, "height": .06, "at": [at(0, G, 0)], "walked": True, "railing": False}, about="white tiles, laid across the way one walks")
    rooms = {"garage wall": (RX + .1, hx - .15), "service wall": (-hx + .15, -RX - .1)}
    for nm, (a, b) in rooms.items():
        A(nm, {"type": "wall", "width": r4(b - a), "height": r4(H), "thickness": .12, "openings": [op((b - a) / 2, .9, 0, 2.1, FLAT, glass=False)], "at": [wall_at((a + b) / 2, G, .4, 0, .12)]})
    A("basin", box(.55, .4, .16, [at(2.6, G + .72, 4.75)]), about="the washbasin that stands alone in the hall"); A("basin post", box(.09, .09, .72, [at(2.6, G, 4.75)]))


def posts(A):
    grid = [k * BAY for k in (-2, -1, 0, 1, 2)]
    outer = [(x, z) for x in grid for z in grid if x and abs(z) < 9.6]; ends = [(0, 2 * BAY), (0, -2 * BAY)]
    inner = [(s * (RX + .24), z) for s in (-1, 1) for z in (-BAY, 0, BAY)]
    post = lambda h, places: {"type": "column", "radius": .14, "height": r4(h), "sides": 16, "at": places}
    A("pilotis", post(F1 - SLAB - G, [at(x, G, z) for x, z in outer + ends + inner]), about="THE PILOTIS, slim posts of concrete on a grid of 4.75 m")
    garden = lambda x, z: x > RX and TZ < z < RZ1
    A("posts", post(F2 - SLAB - F1, [at(x, F1, z) for x, z in outer + ends + inner if abs(x) < 9 and abs(z) < 9 and not garden(x, z)]))
    A("garden posts", post(1.2, [at(X - .125, F1 + 1.0, z) for z in (-1.6, 2.1)]), about="two little posts carry the wall over the garden's open window")


def ramp(A):
    """THE RAMP: out along one side of a low wall, round the landing, back along the other; and again, in the open, to the roof"""
    way, guard = Slopes(), Slopes(); mid = .05; rail = .9
    for y in (G + .06, F1):
        top = F1 if y < F1 else F2; half = (y + top) / 2; deck = .18
        way.add(mid, RX - .1, RZ0, RZ1, half, y, deck); way.add(-RX + .1, -mid, RZ0, RZ1, half, top, deck); way.add(-RX, RX, LAND, RZ0, half, half, deck)
        up = y >= F1
        guard.add(RX - .1, RX, RZ0, RZ1, half + rail, y + rail, None if up else rail + deck, F1 if up else None); guard.add(-RX, -RX + .1, RZ0, RZ1, half + rail, top + rail, rail + deck)
        guard.add(-mid, 0, RZ0, RZ1, half + rail, top + rail, rail + deck); guard.add(0, mid, RZ0, RZ1, half + rail, y + rail, rail + deck)
        guard.add(RX - .1, RX, LAND, RZ0, half + rail, half + rail, rail + deck); guard.add(-RX, -RX + .1, LAND, RZ0, half + rail, half + rail, rail + deck); guard.add(-RX, RX, LAND - .1, LAND, half + rail, half + rail, rail + deck)
    A("ramp", way.part(walked=True), about="THE RAMP, the promenade the house is built round: from the door to the sun in four flights"); A("ramp walls", guard.part())


def living(A, D):
    side = 2 * Z; front = 2 * X; H = F2 + .5 - (F1 - SLAB)
    A("box", {"type": "enclosure", "plan": {"rect": [r4(front), r4(side)]}, "thickness": WALL, "height": r4(H), "glass": True, "at": [at(0, F1 - SLAB, 0)],
              "faces": {"0": bays(front), "1": bays(side, -RZ1, -TZ), "2": bays(front), "3": bays(side)}}, about="THE BOX: white walls that carry nothing, and one long window right round them")
    r = 1.5; well = (SX - r, SZ - r, SX + r, SZ + r); hole = (-RX, LAND, RX, RZ1); ix, iz = X - WALL + .02, Z - WALL + .02; whole = (-ix, -iz, ix, iz); garden = (RX, TZ, ix, RZ1)
    D.slabs("floor", tiles(*whole, [well, hole, garden]), F1 - SLAB, SLAB, walked=True); D.slabs("garden floor", [garden], F1 - SLAB, SLAB, walked=True, about="THE HANGING GARDEN, a room without a ceiling")
    D.slabs("roof", tiles(*whole, [well, hole, garden]), F2 - SLAB, SLAB, walked=True)
    round_ = {"type": "prism", "plan": {"rect": [2 * r, 2 * r], "well": {"radius": SR + .03, "sides": 24, "at": [0, 0]}}, "height": SLAB, "walked": True, "railing": False}
    A("stair floors", {**round_, "at": [at(SX, y - SLAB, SZ) for y in (F1, F2)]})
    clear = F2 - SLAB - F1; way = lambda u, w=.9, h=2.1: op(u, w, 0, h, FLAT, glass=False)
    def part(nm, a, b, across, openings, glass=False, about=None, t=.12):
        """a partition from a to b along x (at z `across`), or along z (`nm` ends in "side")"""
        along_z = nm.endswith("side"); m = (a + b) / 2; yaw = QUARTER if along_z else 0
        A(nm, {"type": "wall", "width": r4(b - a), "height": r4(clear), "thickness": t, "openings": [{**o, "at": r4(o["at"] + (b - a) / 2)} for o in openings], **({"glass": True} if glass else {}), "at": [wall_at(across if along_z else m, F1, m if along_z else across, yaw, t)]}, about=about)
    pane = lambda u, w: op(u, w, .08, clear - .1, FLAT, glass=True)
    span = ix - RX; part("garden glass", RX, ix, RZ1 + .06, [way(-span / 2 + .9, 1.5, 2.6), pane(-span / 2 + 3.35, 3.0), pane(span / 2 - 1.6, 2.9)], True, "the wall of glass between the living room and the garden: it slides away")
    part("boudoir glass", RX, ix, TZ - .06, [way(-span / 2 + 1.2, .95), pane(span / 2 - 3.2, 5.6)], True)
    part("living wall", -ix, RX, 6.3, [way(ix / 2 - .2, 1.2), way(-1.6)]); part("kitchen side", 6.3, iz, -4.4, [way(.5)]); part("bedroom wall", -ix, -5.4, RZ1, [])
    part("passage side", -.9, RZ1, -5.4, [way(1.2)]); part("master wall", -5.4, -RX - .06, -.9, [way(-1.3)]); part("master wall 2", -ix, -5.4, -.9, [])
    part("ramp side", LAND, RZ1, -RX - .06, [op(2.2, 4.5, .95, clear - .12, FLAT, glass=True)], True); part("back wall", -RX - .06, RX + .06, LAND - .16, [])
    part("boudoir side", -iz, LAND - .16, -RX - .06, [way(1.0)]); part("bath side", -iz, -6.2, -5.4, [way(.6)])
    part("bath wall", -ix, -5.4, -6.2, [])
    A("bath", box(1.9, .85, .5, [at(-7.6, F1, -9.8)]), about="the bath, sunk in blue tiles"); A("bath couch", {"type": "sweep", "profile": [[-.35, -.1], [-.35, 0], [.35, 0], [.35, -.1]], "path": [[-8.6, F1 + .75, -7.1], [-8.1, F1 + .5, -7.1], [-7.6, F1 + .38, -7.1], [-7.2, F1 + .55, -7.1], [-6.8, F1 + .45, -7.1]], "step": 5, "caps": True}, about="the tiled couch beside it, bent as one lies")
    A("couch foot", box(1.9, .5, .36, [at(-7.7, F1, -7.1)]))


def stairs(A):
    """THE WINDING STAIR beside the ramp, for whoever is in a hurry; on the roof it ends in a house of its own"""
    turn = dict(type="spiral-stair", radius=SR, newel=.12, turn=20, steps=18, soffit=.16, landing=1.0, hand="right", railing=False); yaw = -math.radians(130)
    A("winding stair", {**turn, "top": r4(F1 - G - .06), "at": [at(SX, G + .06, SZ, yaw)]}); A("winding stair upper", {**turn, "top": F2 - F1, "at": [at(SX, F1, SZ, yaw)]})
    rail = lambda y, h: [[x, y, z] for x, z in arc(SX, SZ, SR + .1, 140, 395, 20)]
    A("stair guard", screen(rail(F1, 1), .95, .1))
    n = 16; ring = arc(SX, SZ, 1.52, -90 + 180 / n, 270 + 180 / n, n)[:-1]; front = [k for k in range(n) if abs((ring[k][0] + ring[(k + 1) % n][0]) / 2 - SX) < .1 and ring[k][1] > SZ]
    A("stair house", {"type": "enclosure", "plan": {"points": ring}, "thickness": .1, "height": 2.4, "openings": [], "faces": {str(k): [op(0, .56, 0, 2.05, FLAT, glass=False)] for k in front}, "at": [at(0, F2, 0)]}, about="the stair's round head on the roof")
    A("stair house roof", {"type": "prism", "plan": {"points": ring}, "height": .12, "at": [at(0, F2 + 2.4, 0)], "railing": False})


def rooftop(A):
    h = 2.6; zs = 8.7
    A("solarium window", {"type": "wall", "width": 4.0, "height": h, "thickness": .12, "openings": [op(2, 1.9, .85, 1.95, FLAT, glass=False)], "at": [wall_at(0, F2, zs, 0, .12)]}, about="THE SOLARIUM: at the end of the ramp a window in a wall without a room, and the Seine valley in it")
    flat = lambda pts: [[x, F2, z] for x, z in pts]
    A("solarium west", screen(flat([*arc(-2, zs - 2.6, 2.6, 90, 180, 10), (-4.6, 4.9), (-6.0, 4.9), *arc(-6.0, 3.3, 1.6, 90, 180, 6)[1:], (-7.6, -1.5)]), h)); A("solarium east", screen(flat([*arc(2, zs - 1.6, 1.6, 90, -20, 10)]), h))
    A("solarium table", box(1.6, .5, .85, [at(0, F2, zs - .35)]))
    beds = [(-8.4, 6.6, 1.0, 4.4), (5.6, -8.4, 5.2, 1.0)]; A("planters", {"type": "box", "width": 1.0, "length": 4.4, "height": .45, "at": [at(-8.4, F2, 6.6), at(4.2, F2, -8.6, QUARTER), at(8.4, F2, 7.4)]}, about="beds of flowers")
    edge = .9; t = .12
    A("garden parapet", box(TX - RX, t, edge, [at((RX + TX) / 2, F2, RZ1 + t / 2 + .06), at((RX + TX) / 2, F2, TZ - t / 2)])); A("ramp parapet", box(2 * RX + .3, t, edge, [at(0, F2, LAND - .12)])); A("ramp parapet side", box(t, RZ0 - LAND + .2, edge, [at(-RX - .06, F2, (LAND + RZ0) / 2)]))
    A("garden table", box(3.2, .75, .08, [at(5.6, F1 + .72, 2.6)]), about="the concrete table built into the garden"); A("garden table feet", box(.12, .6, .72, [at(5.6 + s * 1.3, F1, 2.6) for s in (-1, 1)])); A("garden beds", box(3.0, .8, .5, [at(7.4, F1, -5.4), at(4.0, F1, 4.1)]))


def furnish(A):
    things = [("sofa", 4.4, 7.4, math.pi), ("armchair", 2.2, 9.2, QUARTER), ("armchair", 6.6, 9.2, -QUARTER), ("coffee-table", 4.4, 9.0, 0), ("dining-table", -1.6, 9.0, 0), ("bookshelf", 8.9, 5.6, -QUARTER)]
    beds = [("bed", -8.2, 1.4, QUARTER), ("bed", -3.6, -4.2, 0), ("sofa", 4.6, -9.6, 0), ("desk", 8.6, -8.4, -QUARTER), ("wardrobe", -2.4, -9.9, 0)]
    A("kitchen run", box(4.2, .6, .9, [at(-7.0, F1, 10.0)]), about="the kitchen's long bench under its window"); A("kitchen island", box(1.6, .7, .9, [at(-7.0, F1, 8.1)]))
    for k, (nm, x, z, yaw) in enumerate(things + beds): A(f"{nm} {k}", {"type": "item", "item": f"items/modern/furniture/{nm}", "at": [at(x, F1, z, yaw)], "seed": 11 + k})


def savoye():
    S = Site("villa-savoye", "Villa Savoye"); D, A = S.D, S.D.add
    ground(A, D); posts(A); ramp(A); living(A, D); stairs(A); rooftop(A); furnish(A)
    A("hall", {"type": "interior", "plan": {"rect": [12, 15]}, "height": 2.8, "at": [at(0, G, -.5)]}); A("living rooms", {"type": "interior", "plan": {"rect": [18, 5]}, "height": 2.8, "at": [at(0, F1, 7.9)]}); A("bedrooms", {"type": "interior", "plan": {"rect": [7.8, 15]}, "height": 2.8, "at": [at(-5.4, F1, -3)]})
    white = {"color": "#efece4", "accent": "#ddd9ce", "pat": "plaster"}; dark = {"color": "#3a3c3d", "accent": "#2b2d2e", "pat": "plaster", "moss": False}
    tile = lambda c, names: {"parts": names, "color": c, "accent": "#d8d4c8", "pat": "plaster", "moss": False}
    S.write("THE VILLA SAVOYE, Poissy near Paris (1928-31, Le Corbusier and Pierre Jeanneret; +z the curved front): his five points in one house -- a white box on slim PILOTIS, a free plan and free walls, one long window right round, a garden on the roof. A RAMP climbs through its "
            "middle, from the door to the living floor and its HANGING GARDEN and on to the SOLARIUM; beside it a winding stair. KNOWN: the grid of 4.75 m, the plan's order. ESTIMATED: the levels, the ramp's slope (1 in 6), the partitions. LEFT OUT: the lodge, the glass triangles beside the lower ramp. (code/tools/archgen/savoye.py)",
            [{"parts": ["lawn"], "pattern": "materials/grass"}, {"parts": ["drive", "garden floor"], "pattern": "stone/pebbles", "palette": "gravel"}, {"parts": ["roof"], "surface": "floor", "pattern": "stone/pebbles", "palette": "gravel"},
             {"parts": ["ground walls"], "side": "out", "color": "#2f4a3a", "accent": "#263d30", "pat": "plaster", "moss": False}, {"parts": ["hall floor", "ramp"], "surface": "floor", "pattern": "floors/terracotta", "palette": "limestone"},
             {"parts": ["floor", "stair floors"], "surface": "floor", "pattern": "timber/herringbone", "palette": "oak"}, tile("#4f7fa3", ["bath", "couch foot", "bath couch"]), {"parts": ["winding stair", "winding stair upper"], "surface": "floor", **dark},
             {"parts": ["planters", "garden beds"], "surface": "floor", "pattern": "materials/grass"}, {**white, "pat": "plaster", "_about": "white render"}],
            {**white}, era="1931-today", region="France", glazed=True, facts={"grid": {"value": BAY, "src": "searched 2026-12-29"}})


if __name__ == "__main__": savoye()
