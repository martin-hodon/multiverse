#!/usr/bin/env python3
"""MODERN DWELLINGS (2026-11-24): the houses of a present-day European town, for the `modern` period
(assets/world/periods.json): a detached two-storey family house, a narrow three-storey terraced town house, an
L-plan bungalow, a three-storey walk-up block of six flats and the same block over a cafe and a corner
shop -- real dimensions, glazed windows, a front door under a canopy, partitions with door openings, floors
and walkable stairs, and furnished from the modern items (assets/items/modern: sofa, television, kitchen run,
fridge-freezer, cooker, dining table and chairs, beds, wardrobes, toilet...).

    python3 code/tools/archgen/modern.py

writes
  assets/architecture/dwellings/{modern-house,townhouse,bungalow,flats,shop-flats}.json   the definitions
  assets/finishes/{modern-house,townhouse,bungalow,flats,shop-flats}.json   render, brick, larch cladding, slate, gravel,
                                                                          oak and herringbone floors, tiled kitchens and
                                                                          bathrooms (rules by PART NAME, never `within`:
                                                                          a town turns its houses, and a region on the
                                                                          plan would not turn with them)
  assets/doors/dwellings/<name>.json                                     the front door restyled: a flush slab
  assets/index.json                                                       Dwellings, Finishes, Doors (under the lock)

THE CONVENTIONS (as dwellings.py and village.py): the street front is +z, the door on it; the ground floor's top is
g = 0.15; outer walls 0.3 thick, partitions 0.12, every interior door 0.9 x 2.1; flights rise 0.19 on a 0.26 (0.25 in
the town house) going, every upper slab cut over the flight below from its top down as far as a walker's head would
meet it (village.py's hole). Rooms are tiled on the partitions' centre lines, each its own floor part ("floor living",
"floor kitchen"...), which is what the finishes paint by.

FURNISHED BY RULES (interior.py): each room is described -- its rectangle, doors, open ways, windows, what it is --
and furnished by what it is (the bed's head to a wall without a door, the sofa facing the television, the fitted run
along a blind wall, the dining table in the clear middle...), the pieces measured from the items themselves. Every item
stands 2 cm off its wall (code/js/arch/room.js fits the rest: an item set that hits a wall or the way in is moved, and reported).
WINDOWS are casements (House.glaze, run over every enclosure by main): each glazed opening becomes a plain hole with a
`window` marker in it, and the house is `glazed` and `plate` -- so its panes are plate glass (archmat.js leadedGlass, no lead) the player can open, and at night most of
them glow (index.html, nightglow.js), as every other house's do.
THE LIFE (architecture.js lifeOf): the door marker; beds (the bed item's own marker, `storey` given upstairs); the
route up (`way` markers: the foot, the top -- and a landing's turn, labelled with the storey below so that the walk
to a bed upstairs goes through it); seats on the sofa, the armchairs and the chairs. A villager walks STRAIGHT from the
last way point to the foot of the bed, so a bed upstairs is slept in only when the door of its room lies on that line;
the others say `markers: False`. The fitted kitchen's work spots and the dining table's would make the house a shop
(and the table's duplicate the chairs'): they are dropped.
"""
import fcntl, itertools, json, math, os

from kit import Doc, Q, op, FLAT, at, wall_at, tiles, write_json, ROOT
from interior import Room, furnish, YAW

G = 0.15          # the ground floor's top
T = 0.3           # outer walls
TP = 0.12         # partitions
DOOR_W, DOOR_H = 0.9, 2.1
NO_LIFE = {"furniture/kitchen", "furniture/dining-table", "furniture/desk", "furniture/toilet"}   # (work spots, the table's places, a toilet seat)


class House(Doc):
    """a dwelling being built: the Doc, and the words a house is made of"""

    def __init__(self, items="items/modern/"):
        super().__init__()
        self.n, self.items = {}, items             # (items: where its furniture's paths are under -- homes.py's houses: items/)

    def num(self, stem):
        self.n[stem] = self.n.get(stem, 0) + 1
        return f"{stem} {self.n[stem]}"

    # ---- furniture --------------------------------------------------------------------------------------------
    def item(self, path, x, y, z, yaw=0.0, seed=1, name=None, **k):
        d = {"type": "item", "item": self.items + path, "at": [at(x, y, z, yaw)], "seed": seed, **k}
        if path in NO_LIFE: d.setdefault("markers", False)
        if path == "electronics/television": d["solid"] = False   # (it stands on its stand, not on the floor: not fitted)
        return self.add(name or self.num(path.split("/")[1]), d)

    def dining(self, x, z, y, along="x", seed=1, seats=6):
        """the table for six (or the smaller one for four) and its chairs round it, each facing it"""
        self.item("furniture/dining-table" if seats == 6 else "furniture/small-dining-table", x, y, z, 0 if along == "x" else Q, seed)
        out = 0.7 if seats == 6 else 0.65
        for dx in ((-0.55, 0, 0.55) if seats == 6 else (-0.3, 0.3)):
            for s in (-1, 1):
                if along == "x": cx, cz, f = x + dx, z + s * out, "+z" if s < 0 else "-z"
                else: cx, cz, f = x + s * out, z - dx, "+x" if s < 0 else "-x"
                self.item("furniture/dining-chair", cx, y, cz, YAW[f], seed + len(self.parts))

    def box(self, name, x0, z0, x1, z1, y, h, **k):
        return self.add(name, {"type": "box", "width": round(x1 - x0, 4), "length": round(z1 - z0, 4), "height": h,
                               "at": [at((x0 + x1) / 2, y, (z0 + z1) / 2)], **k})

    # ---- walls ---------------------------------------------------------------------------------------------------
    @staticmethod
    def _ops(start, doors, windows, glass):
        """a partition's openings along it from `start`: doors -- middles (or (middle, width)) -- full height from the
        floor; windows -- (middle, width, sill, top) -- glazed as `glass` says"""
        ds = [op(d[0] - start, d[1], 0, DOOR_H, FLAT, glass=False) if isinstance(d, tuple) else op(d - start, DOOR_W, 0, DOOR_H, FLAT, glass=False) for d in doors]
        return ds + [op(m - start, w, sill, top, FLAT, glass=glass) for m, w, sill, top in windows]

    def part_x(self, x, z0, z1, y, h, doors=(), name=None, windows=(), t=TP, glass=False):
        """a partition along z on the line x, from z0 to z1 (`t` thick); doors: their middles' z (or (z, width));
        windows: (z, width, sill, top)"""
        return self.add(name or self.num("partition"), {"type": "wall", "width": round(z1 - z0, 4), "height": h, "thickness": t,
                                                         "openings": self._ops(z0, doors, windows, glass), "at": [wall_at(x, y, (z0 + z1) / 2, -Q, t)]})

    def part_z(self, z, x0, x1, y, h, doors=(), name=None, windows=(), t=TP, glass=False):
        """a partition along x on the line z, from x0 to x1 (`t` thick); doors: their middles' x (or (x, width));
        windows: (x, width, sill, top)"""
        return self.add(name or self.num("partition"), {"type": "wall", "width": round(x1 - x0, 4), "height": h, "thickness": t,
                                                         "openings": self._ops(x0, doors, windows, glass), "at": [wall_at((x0 + x1) / 2, y, z, 0, t)]})

    def floors(self, rooms, y, h):
        """the rooms' floors (or a storey's slab) -- { name: [rects] } -- each room a part of its own name"""
        for name, rects in rooms.items():
            self.slabs(name, rects, y, h, walked=True)   # (walked: a narrow landing is still a floor, to the finishes too)

    def faces_of(self, name):
        """an enclosure's faces: (face, its start, its direction, its outward normal, its length) -- running point to
        point round its plan (a rect's: front +x, east -z, back -x, west +z), each opening's `at` from its middle"""
        e = self.parts[name]
        pl = e["plan"]
        if "rect" in pl:
            w, d = pl["rect"]
            pts = [(-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2)]
        else:
            pts = [tuple(p) for p in pl["points"]]
        X, _, Z, _ = e["at"][0]
        for f in e.get("faces", {}):
            (x0, z0), (x1, z1) = pts[int(f)], pts[(int(f) + 1) % len(pts)]
            L = math.hypot(x1 - x0, z1 - z0)
            dx, dz = (x1 - x0) / L, (z1 - z0) / L
            yield f, (X + (x0 + x1) / 2, Z + (z0 + z1) / 2), (dx, dz), (-dz, dx), L

    def dress(self, name, faces=("0", "2"), sill=0.07, lintel=0.2, stem="dressing"):
        """stone sills under an enclosure's windows (its glazed openings) and lintels over them, on `faces` -- taken
        from the openings, as glaze's markers are; run before glaze (which takes the glass off them)"""
        e = self.parts[name]
        T, Y = e["thickness"], e["at"][0][1]
        sills, lintels = [], []
        for f, (mx, mz), (dx, dz), (nx, nz), _ in self.faces_of(name):
            if f not in faces: continue
            for o in e["faces"][f]:
                if not o.get("glass"): continue
                cx, cz = mx + dx * o["at"], mz + dz * o["at"]
                yaw = math.atan2(-dz, dx)
                if sill and o["sill"] > 0.25:   # (a window down to the floor has a threshold, not a sill)
                    d = T / 2 + sill
                    sills.append((at(cx + nx * d / 2, Y + o["sill"] - 0.07, cz + nz * d / 2, yaw), o["width"] + 0.16, d))
                if lintel:
                    d = T / 2 + 0.02
                    lintels.append((at(cx + nx * d / 2, Y + o["springing"], cz + nz * d / 2, yaw), o["width"] + 0.24, d))
        for what, rows, hh in (("sills", sills, 0.07), ("lintels", lintels, lintel)):
            for (w, d), group in itertools.groupby(sorted(rows, key=lambda q: (q[1], q[2])), key=lambda q: (q[1], q[2])):
                self.add(self.num(f"{stem} {what}"), {"type": "box", "width": round(w, 4), "length": round(d, 4), "height": hh, "at": [q[0] for q in group]})

    def glaze(self, name):
        """the enclosure `name`'s glazed openings made casements: each a plain hole with a `window` marker in it (its pane
        hung there, glass in a `glazed` house, opened by the player, lit at night: index.html, nightglow.js) -- the
        markers taken from the openings themselves, so the two cannot drift apart"""
        e = self.parts[name]
        Y = e["at"][0][1]
        places = []
        for f, (mx, mz), (dx, dz), _, _ in self.faces_of(name):
            for o in e["faces"][f]:
                if not o.get("glass"): continue
                o["glass"] = False
                places.append((at(mx + dx * o["at"], Y + o["sill"], mz + dz * o["at"], math.atan2(-dz, dx)), o["width"], round(o["springing"] - o["sill"], 4)))
        for (w, hh), group in itertools.groupby(sorted(places, key=lambda q: (q[1], q[2])), key=lambda q: (q[1], q[2])):
            self.add(self.num(f"windows {name}"), {"type": "marker", "role": "window", "at": [q[0] for q in group], "data": {"w": w, "h": hh}})

    def door(self, x, z, w=1.0, h=2.25):
        """a door marker (its leaf hung there); the first is the house's street door, the others "door 2"..."""
        self.add("door" if "door" not in self.parts else f"door {sum(n.startswith('door') for n in self.parts) + 1}", {"type": "marker", "role": "door", "at": [at(x, G, z)], "data": {"w": w, "h": h}})

    def ways(self, pts):
        """the route up: (x, y, z, storey) in order"""
        for i, (x, y, z, s) in enumerate(pts):
            self.add(f"way {i + 1}", {"type": "marker", "role": "way", "at": [at(x, y, z)], "data": {"order": i, "storey": s}})


def win(a, w, sill, head):
    return op(a, w, sill, head, FLAT, glass=True)


def front_door(a, w=1.0, h=2.4):
    return op(a, w, 0, h, FLAT, glass=False)


def flight(x, y, z, yaw, width, top, run=0.26):
    """a straight flight: its foot (the first riser) at x, z; it climbs along its own +x, its width to its left"""
    return {"type": "flight", "run": run, "rise": 0.19, "width": width, "base": 0, "top": top, "landing": 0, "soffit": 0.2, "at": [at(x, y, z, yaw)]}


def hole_len(slab, run):
    """how far from a flight's top its upper slab is open (village.py): every tread less than a walker's head under it"""
    return (math.ceil((1.7 + slab) / 0.19) + 3) * run


# =====================================================================================================================
# THE DETACHED HOUSE: two storeys, 11.6 x 9.0 m, a gable roof with its ridge along the street, a carport on its east side
# =====================================================================================================================
def modern_house():
    W, D, H, SL = 11.6, 9.0, 2.85, 0.22
    xi, zi = W / 2 - T, D / 2 - T                      # 5.5, 4.2 inside
    Y1 = G + H                                         # 3.0: the upper floor's top
    TOP = Y1 + H + 0.2                                 # 6.05: the walls' head, the ceiling's top
    run, steps = 0.26, 15
    L = steps * run                                    # 3.9
    sx0, sx1, sz0 = 0.04, 1.04, 1.9                    # the stair: x 0.04..1.04, its foot at z 1.9, climbing -z to -2.0
    sz1 = sz0 - L
    hz = sz1 + hole_len(SL, run)                       # 1.64: the upper slab open over z -2.0..1.64
    h = House()
    hp = 1.1                                           # the hall's partitions at x = +-1.1
    # -- the walls: two storeys of render (the upper clad in larch by its finish), glazed
    h.add("walls 0", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": Y1, "interior": True, "openings": [], "at": [at(0, 0, 0)],
                      "faces": {"0": [win(-3.3, 2.4, G + 0.45, G + 2.3), front_door(-0.5), win(0.55, 0.5, G + 0.3, G + 2.3), win(3.3, 1.0, G + 1.2, G + 2.1)],
                                "1": [win(2.4, 1.4, G + 0.9, G + 2.3)],
                                "2": [win(3.3, 2.8, G, G + 2.3), win(-3.4, 2.4, G, G + 2.3)],
                                "3": [win(-1.0, 2.0, G + 1.2, G + 2.3)]}},
          about="the ground storey: the front door, the living room's wide window and its sliding glass to the garden, the kitchen's")
    h.add("walls 1", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": TOP - Y1, "interior": True, "openings": [], "at": [at(0, Y1, 0)],
                      "faces": {"0": [win(-3.3, 1.6, 0.9, 2.3), win(0.5, 0.8, 0.9, 2.3), win(3.3, 1.6, 0.9, 2.3)],
                                "1": [win(-3.0, 1.2, 1.0, 2.3)],
                                "2": [win(-3.3, 0.8, 1.5, 2.3), win(3.3, 1.6, 0.9, 2.3)],
                                "3": [win(3.45, 0.9, 0.9, 2.3)]}},
          about="the upper storey: the bedrooms' windows, the bathroom's high one")
    # -- the floors: the ground's rooms on the partitions' lines, out under the outer walls (a doorway stands on floor);
    #    the upper floor's slab cut over the flight; the ceiling
    xo, zo = W / 2 - 0.02, D / 2 - 0.02
    h.floors({"floor hall": [(-hp, -zo, hp, zo)], "floor living": [(-xo, -zo, -hp, zo)],
              "floor kitchen": [(hp, -zo, xo, 0.6)], "floor bath": [(hp, 0.6, xo, zo)]}, 0, G)
    h.floors({"floor 1 hall": tiles(-hp, -zi, hp, zi, [(0.0, sz1, hp, hz)]),
              "floor 1 bedroom": [(-xi, -zi, -hp, zi), (hp, -1.2, xi, zi)], "floor 1 bath": [(hp, -zi, xi, -1.2)]}, Y1 - SL, SL)
    h.box("ceiling", -xi, -zi, xi, zi, TOP - 0.2, 0.2)
    # -- the partitions: the hall between two, the living room's door, the kitchen's, the WC's; upstairs four rooms
    pH0, pH1 = Y1 - SL - G, TOP - 0.2 - Y1
    h.part_x(-hp, -zi, zi, G, pH0, doors=[1.5])                  # living room
    h.part_x(hp, -zi, 0.6, G, pH0, doors=[-3.45])                # kitchen-diner, from the hall's back end
    h.part_x(hp, 0.6, zi, G, pH0, doors=[3.4])                   # WC and utility
    h.part_z(0.6, hp, xi, G, pH0)
    h.part_x(-hp, -zi, zi, Y1, pH1, doors=[-0.6, 0.7])           # the master bedroom, bedroom 2
    h.part_x(hp, -zi, -1.2, Y1, pH1, doors=[-3.0])               # the bathroom, off the landing
    h.part_x(hp, -1.2, zi, Y1, pH1, doors=[2.85])                # bedroom 3, off the front of the hall
    h.part_z(0.0, -xi, -hp, Y1, pH1)
    h.part_z(-1.2, hp, xi, Y1, pH1)
    # -- the stair: one straight flight up the hall's east side, a solid balustrade round the void above it
    h.add("flight", flight(sx1, G, sz0, Q, sx1 - sx0, H, run), about="one straight flight, climbing toward the back")
    h.box("guard", -0.05, sz1, 0.0, hz, Y1, 1.0)
    h.box("guard end", -0.05, hz, hp - 0.06, hz + 0.05, Y1, 1.0)
    h.ways([(0.54, G, sz0 + 0.45, 0), (0.54, Y1, sz1 - 0.45, 0), (-0.5, Y1, -2.6, 0), (-0.5, Y1, 0.2, 1)])
    # -- the front door under its canopy, a step before it; the carport on the east
    h.door(-0.5, D / 2 - T / 2)
    h.box("canopy", -1.5, D / 2, 0.5, D / 2 + 1.1, 2.62, 0.12)
    h.box("step", -1.2, D / 2, 0.2, D / 2 + 0.7, 0, 0.08)
    h.add("carport posts", {"type": "box", "width": 0.12, "length": 0.12, "height": 2.5, "at": [at(8.6, 0, -2.8), at(8.6, 0, 3.4)]})
    h.box("carport beam", 8.54, -2.86, 8.66, 3.46, 2.32, 0.18)
    h.box("carport roof", W / 2, -3.0, 8.8, 3.6, 2.5, 0.16)
    h.box("drive", W / 2 + 0.05, -3.0, 8.75, 4.9, 0, 0.03)
    # -- the roof: a gable, its ridge along the street
    h.add("roof", {"type": "roof", "form": "gable", "width": D, "length": W, "pitch": 32, "overhang": 0.35, "at": [at(0, TOP, 0, Q)]})
    # -- THE ROOMS, furnished by their rules (interior.py); a partition's face TP / 2 off its line
    e = TP / 2
    for room in (
            Room("living", -xi, -zi, -hp - e, zi, G, doors=[("+x", 1.5, DOOR_W)], seed=1,
                 windows=[("+z", -4.5, -2.1, 0.45), ("-z", -4.7, -1.9, 0.0), ("-x", -2.0, 0.0, 1.2)]),
            Room("kitchen", hp + e, -zi, xi, 0.6 - e, G, doors=[("-x", -3.45, DOOR_W)], seed=2,
                 windows=[("+x", -3.1, -1.7, 0.9), ("-z", 2.2, 4.6, 0.0)]),
            Room("wc", hp + e, 0.6 + e, xi, zi, G, doors=[("-x", 3.4, DOOR_W)], windows=[("+z", 2.8, 3.8, 1.2)], seed=3),
            Room("bedroom", -xi, -zi, -hp - e, -e, Y1, doors=[("+x", -0.6, DOOR_W)], windows=[("-z", -4.1, -2.5, 0.9)],
                 name="master", storey=1, seed=4),
            Room("bedroom", -xi, e, -hp - e, zi, Y1, doors=[("+x", 0.7, DOOR_W)], windows=[("+z", -4.1, -2.5, 0.9), ("-x", 3.0, 3.9, 0.9)],
                 name="bedroom 2", storey=1, seed=5),
            Room("bath", hp + e, -zi, xi, -1.2 - e, Y1, doors=[("-x", -3.0, DOOR_W)], windows=[("-z", 2.9, 3.7, 1.5)], seed=6),
            Room("bedroom", hp + e, -1.2 + e, xi, zi, Y1, doors=[("-x", 2.85, DOOR_W)], windows=[("+z", 2.5, 4.1, 0.9), ("+x", 2.4, 3.6, 1.0)],
                 name="bedroom 3", storey=1, reached=False, seed=7)):
        furnish(h, room, verbose=True)
    finish = [
        {"parts": "roof", "surface": "roof", "pattern": "roofs/slate", "palette": "slate"},
        {"parts": ["walls 1", "roof"], "side": "out", "pattern": "timber/planks", "palette": "larch", "turn": 90},
        {"parts": "walls 0", "side": "out", "below": 0.45, "pattern": "stone/plaster", "palette": "charcoal"},
        {"parts": ["walls 0", "canopy", "step"], "side": "out", "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": ["carport posts", "carport beam", "carport roof"], "pattern": "materials/metal", "palette": "charcoal"},
        {"parts": "drive", "pattern": "stone/pebbles", "palette": "gravel"},
        {"parts": "floor living", "surface": "floor", "pattern": "timber/herringbone", "palette": "oak"},
        {"parts": ["floor hall", "floor 1 hall", "floor 1 bedroom"], "surface": "floor", "pattern": "timber/boards", "palette": "oak"},
        {"parts": "floor kitchen", "surface": "floor", "pattern": "floors/terracotta", "palette": "granite"},
        {"parts": ["floor bath", "floor 1 bath"], "surface": "floor", "pattern": "floors/terracotta", "palette": "limestone"},
        {"parts": ["bath bath", "basin bath", "basin wc"], "pattern": "stone/plaster", "palette": "iron-white"},
        {"parts": "flight", "pattern": "timber/boards", "palette": "oak"},
    ]
    return h, finish, dict(name="Modern house", W=W, D=D,
                           about="a detached family house of present-day Europe, two storeys under a slate gable: white render below, "
                                 "larch cladding above, a front door under a flat canopy, a carport on its east side. Downstairs the hall "
                                 "with its straight stair, the living room (west), the kitchen-diner and a WC with the washing machine "
                                 "(east); upstairs the master bedroom, two more bedrooms and the bathroom off the landing")


# =====================================================================================================================
# THE TOWN HOUSE: a terraced house of three storeys, 5.8 m wide and 10 m deep -- no windows in its party walls
# =====================================================================================================================
def townhouse():
    W, D, H, SL = 5.8, 10.0, 2.85, 0.22
    xi, zi = W / 2 - T, D / 2 - T                      # 2.6, 4.7
    Y1, Y2 = G + H, G + 2 * H                          # 3.0, 5.85
    TOP = Y2 + H + 0.2                                 # 8.9
    run, steps = 0.25, 15
    L = steps * run                                    # 3.75
    sw = 0.95
    cA, cB, cE = -xi, -xi + sw, -xi + 2 * sw           # the stair's two columns: A -2.6..-1.65, B -1.65..-0.7
    f0, f1 = 2.6, 2.6 - L                              # flight 0 in A climbs -z from 2.6 to -1.15; flight 1 in B climbs +z back
    hl = hole_len(SL, run)                             # 3.5
    px = cE + 0.06                                     # the stair hall's partition, x -0.64
    h = House()
    pf = 0.06
    h.add("walls 0", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": Y1, "interior": True, "openings": [], "at": [at(0, 0, 0)],
                      "faces": {"0": [front_door(-1.9), win(1.0, 2.2, G + 0.6, G + 2.3)],
                                "2": [win(0.6, 3.4, G, G + 2.3)]}},
          about="the ground storey: the door, the study's window; the kitchen's glass to the yard")
    h.add("walls 1", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "interior": True, "openings": [], "at": [at(0, Y1, 0)],
                      "faces": {"0": [win(-1.65, 1.2, 0.3, 2.4), win(1.0, 2.2, 0.3, 2.4)], "2": [win(-0.8, 1.6, 0.9, 2.3), win(1.6, 1.0, 0.9, 2.3)]}},
          about="the first floor: the living room's tall windows to the street, the back bedroom's")
    h.add("walls 2", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": TOP - Y2, "interior": True, "openings": [], "at": [at(0, Y2, 0)],
                      "faces": {"0": [win(-1.65, 1.0, 0.9, 2.3), win(1.0, 1.8, 0.9, 2.3)], "2": [win(-0.6, 1.6, 0.9, 2.3), win(1.8, 0.8, 1.4, 2.3)]}},
          about="the second floor: the bedrooms' windows")
    h.add("parapet", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": 0.25, "height": 0.6, "openings": [], "at": [at(0, TOP, 0)]})
    h.box("roof", -xi, -zi, xi, zi, TOP - 0.2, 0.25)
    h.box("coping", -W / 2 - 0.03, D / 2 - 0.28, W / 2 + 0.03, D / 2 + 0.03, TOP + 0.6, 0.06)
    # -- the street front's and the yard's dressings: stone sills and lintels at every window, a string course at each
    #    floor, the cornice under the parapet (both ends of the terrace's house: from party wall to party wall)
    for n in ("walls 0", "walls 1", "walls 2"):
        h.dress(n)
    for zf, s in ((D / 2, 1), (-D / 2, -1)):
        for i, y in enumerate((Y1 - 0.25, Y2 - 0.25)):
            h.box(f"string course {i + 1}{'' if s > 0 else ' back'}", -W / 2, min(zf, zf + s * 0.05), W / 2, max(zf - s * 0.1, zf + s * 0.05), y, 0.15)
        h.box("cornice" + ("" if s > 0 else " back"), -W / 2, min(zf - s * 0.1, zf + s * 0.28), W / 2, max(zf - s * 0.1, zf + s * 0.28), TOP - 0.24, 0.24)
    xo, zo = W / 2 - 0.02, D / 2 - 0.02
    h.floors({"floor hall": [(-xo, -zo, px, zo)], "floor kitchen": [(px, -zo, xo, 1.2)], "floor study": [(px, 1.2, xo, zo)]}, 0, G)
    # (storey 1: open over flight 0 in column A; storey 2: over flight 1 in column B)
    h.floors({"floor 1 hall": tiles(-xi, -2.2, px, zi, [(cA, f1, cB, f1 + hl)]),
              "floor 1 bedroom": [(-xi, -zi, xi, -2.2)], "floor 1 living": [(px, -2.2, xi, zi)]}, Y1 - SL, SL)
    h.floors({"floor 2 hall": tiles(-xi, -2.2, px, zi, [(cB, f0 - hl, cE, f0)]),
              "floor 2 bedroom": [(-xi, -zi, xi, -2.2), (px, 1.0, xi, zi)], "floor 2 bath": [(px, -2.2, xi, 1.0)]}, Y2 - SL, SL)
    pH0, pH1, pH2 = Y1 - SL - G, Y2 - SL - Y1, TOP - 0.2 - Y2
    h.part_x(px, 1.2, zi, G, pH0, doors=[2.4])                                    # the study
    h.part_z(1.2, px, xi, G, pH0)
    h.part_x(px, -2.2, zi, Y1, pH1, doors=[-1.6])                                  # the living room, off the landing
    h.part_z(-2.2, -xi, xi, Y1, pH1, doors=[-1.35])                                # the back bedroom
    h.part_x(px, -2.2, zi, Y2, pH2, doors=[-1.35, 3.05])                           # the bathroom, the front bedroom
    h.part_z(1.0, px, xi, Y2, pH2)
    h.part_z(-2.2, -xi, xi, Y2, pH2, doors=[-1.45])                                # the master bedroom
    h.add("flight 0", flight(cB, G, f0, Q, sw, H, run), about="a dog-leg stair: up column A toward the back...")
    h.add("flight 1", flight(cB, Y1, f1, -Q, sw, H, run), about="...and back up column B toward the front")
    h.box("guard", cB - 0.025, f0 - hl, cB + 0.025, f0, Y2, 1.0)
    h.box("guard end", cB, f0 - hl - 0.05, cE, f0 - hl, Y2, 1.0)
    h.box("guard 1", cA, f1 + hl, cB - 0.025, f1 + hl + 0.05, Y1, 1.0)
    h.ways([(cA + sw / 2, G, f0 + 0.45, 0), (cA + sw / 2, Y1, f1 - 0.45, 1), (cB + sw / 2, Y1, f1 - 0.45, 1), (cB + sw / 2, Y2, f0 + 0.55, 2)])
    h.door(-1.9, D / 2 - T / 2)
    h.box("canopy", -2.6, D / 2, -1.2, D / 2 + 0.8, 2.7, 0.1)
    h.box("step", -2.5, D / 2, -1.3, D / 2 + 0.5, 0, 0.08)
    # -- THE ROOMS, furnished by their rules (interior.py): the ground floor's kitchen open to the stair hall, the study
    #    before it; the living room and the back bedroom above; the master bedroom, the bathroom, the front bedroom on top
    e = TP / 2
    for room in (
            # (the kitchen-diner: the whole width behind the stair, which stands in its west half from z -1.15 forward; the way
            #  in down column B from the front door)
            Room("kitchen", -xi, -zi, xi, 1.2 - e, G, blocks=[(-xi, f1 - 0.05, px + e, 1.2 - e)], ways=[(cB, f1 - 0.85, px + e, f1 - 0.05)],
                 windows=[("-z", -2.3, 1.1, 0.0)], name="kitchen-diner", seed=1),
            Room("study", px + e, 1.2 + e, xi, zi, G, doors=[("-x", 2.4, DOOR_W)], windows=[("+z", -0.1, 2.1, 0.6)], seed=2),
            Room("living", px + e, -2.2 + e, xi, zi, Y1, doors=[("-x", -1.6, DOOR_W)], windows=[("+z", -0.1, 2.1, 0.3)], seed=3),
            Room("bedroom", -xi, -zi, xi, -2.2 - e, Y1, doors=[("+z", -1.35, DOOR_W)], windows=[("-z", 0.0, 1.6, 0.9), ("-z", -2.1, -1.1, 0.9)],
                 name="back bedroom", storey=1, seed=4),
            Room("bedroom", -xi, -zi, xi, -2.2 - e, Y2, doors=[("+z", -1.45, DOOR_W)], windows=[("-z", -0.2, 1.4, 0.9), ("-z", -2.2, -1.4, 1.4)],
                 name="master", storey=2, reached=False, seed=5),
            Room("bath", px + e, -2.2 + e, xi, 1.0 - e, Y2, doors=[("-x", -1.35, DOOR_W)], seed=6),
            Room("bedroom", px + e, 1.0 + e, xi, zi, Y2, doors=[("-x", 3.05, DOOR_W)], windows=[("+z", 0.1, 1.9, 0.9)],
                 name="front bedroom", storey=2, seed=7)):
        furnish(h, room, verbose=True)
    finish = [
        {"parts": ["walls 0", "walls 1", "walls 2", "parapet"], "side": "out", "below": 0.5, "pattern": "stone/plaster", "palette": "charcoal"},
        {"parts": "walls 0", "side": "out", "pattern": "stone/rusticated", "palette": "limestone"},
        {"parts": ["walls 0", "walls 1", "walls 2", "parapet"], "side": "out", "pattern": "stone/brick", "palette": "brick"},
        {"parts": [n for n in h.parts if n.startswith(("dressing", "string course", "cornice"))], "pattern": "stone/ashlar", "palette": "limestone"},
        {"parts": "roof", "surface": "floor", "pattern": "stone/pebbles", "palette": "gravel"},
        {"parts": ["coping", "canopy", "step"], "pattern": "materials/metal", "palette": "charcoal"},
        {"parts": ["floor hall", "floor kitchen"], "surface": "floor", "pattern": "floors/terracotta", "palette": "granite"},
        {"parts": ["floor study", "floor 1 living"], "surface": "floor", "pattern": "timber/herringbone", "palette": "oak"},
        {"parts": ["floor 1 hall", "floor 2 hall", "floor 1 bedroom", "floor 2 bedroom"], "surface": "floor", "pattern": "timber/boards", "palette": "oak"},
        {"parts": "floor 2 bath", "surface": "floor", "pattern": "floors/terracotta", "palette": "limestone"},
        {"parts": ["bath bath", "basin bath"], "pattern": "stone/plaster", "palette": "iron-white"},
        {"parts": ["flight 0", "flight 1"], "pattern": "timber/boards", "palette": "oak"},
    ]
    return h, finish, dict(name="Town house", W=W, D=D,
                           about="a terraced town house of present-day Europe, three storeys of brick under a flat roof behind its "
                                 "parapet, 5.8 m wide: a dog-leg stair up its west side; the kitchen-diner and a study on the ground "
                                 "floor, the living room and a bedroom on the first, two bedrooms and the bathroom on the second")


# =====================================================================================================================
# THE BUNGALOW: one storey on an L -- the main range 13 x 6 m, a wing 4 x 4 m forward at its east end -- under flat roofs
# =====================================================================================================================
def bungalow():
    H = 3.0
    pts = [(-6.5, 1.0), (2.5, 1.0), (2.5, 5.0), (6.5, 5.0), (6.5, -5.0), (-6.5, -5.0)]
    # (faces: 0 the main front (+z, at from x = -2), 1 the wing's west side (-x), 2 the wing's front, 3 the east end,
    #  4 the back, 5 the west end -- an opening's `at` from its face's middle, along the face's own direction)
    h = House()
    pH = H - G
    h.add("walls", {"type": "enclosure", "plan": {"points": [list(p) for p in pts]}, "thickness": T, "height": H, "interior": True, "openings": [], "at": [at(0, 0, 0)],
                    "faces": {"0": [win(-4.6 + 2.0, 1.6, G + 0.9, G + 2.2), win(-1.6 + 2.0, 0.6, G + 1.2, G + 2.2), front_door(1.5 + 2.0)],
                              "2": [win(0.0, 2.6, G + 0.3, G + 2.3)],
                              "3": [win(-2.6, 1.4, G + 1.25, G + 2.2)],
                              "4": [win(-3.6, 2.4, G, G + 2.3), win(-0.2, 1.2, G + 0.9, G + 2.2), win(1.9, 0.6, G + 1.5, G + 2.2), win(3.6, 0.9, G + 0.9, G + 2.2)],
                              "5": [win(-3.0 + 2.0, 1.0, G + 0.9, G + 2.2)]}},
          about="the walls on their L: the door in the inner corner, the wing's wide window to the street, the kitchen's to the garden")
    # (the wing's front clad in larch: a skin over it, cut for its window)
    h.add("cladding", {"type": "wall", "width": 4.0, "height": H - 0.35, "thickness": 0.03, "openings": [win(2.0, 2.6, G + 0.3 - 0.35, G + 2.3 - 0.35)],
                       "at": [at(4.5, 0.35, 5.03, 0)]})
    # the floors: the corridor (z -0.8..1.0, x -3.0..2.8), the master bedroom (west), the bathroom and bedroom 2 behind the
    # corridor, the kitchen-diner (back east), the living room (the wing and the east end's front)
    h.floors({"floor hall": [(-3.0, -0.8, 2.48, 0.98), (2.48, -0.8, 2.8, 0.98)],
              "floor bedroom": [(-6.48, -4.98, -3.0, 0.98), (-0.8, -4.98, 2.2, -0.8)],
              "floor bath": [(-3.0, -4.98, -0.8, -0.8)],
              "floor kitchen": [(2.2, -4.98, 6.48, -0.8)],
              "floor living": [(2.8, -0.8, 6.48, 4.98), (2.48, 0.98, 2.8, 4.98)]}, 0, G)
    h.part_x(-3.0, -4.7, 0.7, G, pH, doors=[-0.2])                  # the master bedroom
    h.part_x(-0.8, -4.7, -0.8, G, pH)
    h.part_x(2.2, -4.7, -0.8, G, pH)
    h.part_z(-0.8, -3.0, 2.2, G, pH, doors=[-2.0, 1.55])            # the bathroom, bedroom 2
    h.part_z(-0.8, 2.2, 6.2, G, pH, doors=[(4.5, 2.2)])            # the kitchen's wide opening to the living room
    # the roofs: flat, overhanging 0.45 m, a deep fascia
    h.box("roof", -6.95, -5.45, 6.95, 1.45, H, 0.3)
    h.box("roof 2", 2.05, 1.45, 6.95, 5.45, H, 0.3)
    h.box("canopy", 0.6, 1.0, 2.5, 2.2, 2.6, 0.12)
    h.box("step", 0.8, 1.0, 2.2, 1.6, 0, 0.08)
    h.door(1.5, 1.0 - T / 2)
    # THE ROOMS, furnished by their rules (interior.py): each the rectangle between its walls' inner faces, its doors
    # (wall, middle, width), its open ways through (wall, from, to), its windows (wall, from, to, sill over the floor)
    for room in (
            Room("bedroom", -6.2, -4.7, -3.06, 0.7, G, doors=[("+x", -0.2, DOOR_W)], name="master", seed=1,
                 windows=[("+z", -5.4, -3.8, 0.9), ("-x", -3.5, -2.5, 0.9), ("-z", -4.05, -3.15, 0.9)]),
            Room("bath", -2.94, -4.7, -0.86, -0.86, G, doors=[("+z", -2.0, DOOR_W)], windows=[("-z", -2.2, -1.6, 1.5)], seed=2),
            Room("bedroom", -0.74, -4.7, 2.14, -0.86, G, doors=[("+z", 1.55, DOOR_W)], windows=[("-z", -0.4, 0.8, 0.9)], name="bedroom 2", seed=3),
            Room("kitchen", 2.26, -4.7, 6.2, -0.86, G, openings=[("+z", 3.4, 5.6)], windows=[("-z", 2.4, 4.8, 0.0)], seed=4),
            Room("living", 2.8, -0.74, 6.2, 4.7, G, openings=[("-z", 3.4, 5.6), ("-x", -0.74, 0.7)],
                 windows=[("+z", 3.2, 5.8, 0.3), ("+x", 1.9, 3.3, 1.1)], seed=5)):
        furnish(h, room, verbose=True)
    finish = [
        {"parts": ["roof", "canopy"], "surface": "floor", "pattern": "stone/pebbles", "palette": "gravel"},
        {"parts": ["roof", "canopy"], "pattern": "materials/metal", "palette": "charcoal"},
        {"parts": "cladding", "pattern": "timber/planks", "palette": "larch", "turn": 90},
        {"parts": "walls", "side": "out", "below": 0.4, "pattern": "stone/plaster", "palette": "charcoal"},
        {"parts": ["walls", "step"], "side": "out", "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": "floor living", "surface": "floor", "pattern": "timber/herringbone", "palette": "oak"},
        {"parts": ["floor hall", "floor bedroom"], "surface": "floor", "pattern": "timber/boards", "palette": "oak"},
        {"parts": "floor kitchen", "surface": "floor", "pattern": "floors/terracotta", "palette": "granite"},
        {"parts": "floor bath", "surface": "floor", "pattern": "floors/terracotta", "palette": "limestone"},
        {"parts": ["bath bath", "basin bath"], "pattern": "stone/plaster", "palette": "iron-white"},
    ]
    return h, finish, dict(name="Bungalow", W=13.0, D=10.0,
                           about="a single-storey bungalow of present-day Europe on an L under flat overhanging roofs: white render, "
                                 "its wing to the street clad in larch, the door in the inner corner under a canopy. A corridor behind the "
                                 "front; the master bedroom at the west end, the bathroom and a second bedroom behind the corridor, the "
                                 "kitchen-diner at the back of the east end opening into the living room in the wing")


# =====================================================================================================================
# THE BLOCK OF FLATS: a walk-up of three storeys, 12.4 x 11 m, two flats a floor either side of the stair hall in the
# middle -- its dog-leg stair turning on a half landing at the back, so that every floor's two flat doors open off the
# landing at the front, where the stair arrives
# =====================================================================================================================
def flats(shops=False):
    """`shops`: the ground floor two shop units instead of two flats -- a cafe to the west, a corner shop to the east,
    each its own street door beside a shop window under a fascia, a store room and a WC behind"""
    W, D, H, SL = 12.4, 11.0, 2.85, 0.22
    xi, zi = W / 2 - T, D / 2 - T                      # 5.9, 5.2
    Ys = [G, G + H, G + 2 * H]                         # each storey's floor top: 0.15, 3.0, 5.85
    TOP = Ys[2] + H + 0.2                              # 8.9
    run, sw = 0.25, 0.95
    ha = 1.0                                           # the stair hall's half width (its partitions' inner faces)
    xa = ha + TP                                       # a flat's inner side (its partition's far face): 1.12
    fa, la, lb = 2.6, 2.6 - 8 * run, 0.6 - 1.0         # flight a (col A, x -0.95..0) climbs -z from 2.6 to 0.6; the landing 0.6..-0.4
    tb = la + 7 * run                                  # flight b (col B, x 0..0.95) climbs +z from 0.6 to the floor at 2.35
    zk, zb = 2.2, -1.0                                 # a flat's partitions: the living room | the kitchen | the bedroom and bath
    xbb = xa + 2.94                                    # the bedroom | the bath (4.06)
    # THE LIFT (2026-12-22, docs/world.md "Lifts"): a shaft in the east flat's (the corner shop's) inner front corner,
    # against the stair hall, its landing door in the hall's east wall on the front landing beside the flat's door (moved
    # to the front for it, z 4.6); 1.75 x 1.62 m inside, walls of 12 cm, through every slab to the roof. The building
    # draws only the shaft and its openings; the car and the landings' doors are the game's (elevators.js), placed by
    # the `elevator` marker (the car's middle on the ground floor, turned so its doors look -x into the hall), which
    # carries the floors' heights, where the landing doors stand and the shaft's inside, in the car's own frame
    LX0, LX1, LZ0, LZ1 = xa, xa + 1.75, zk + TP / 2, zk + TP / 2 + 1.62   # the shaft's inside: x 1.12..2.87, z 2.26..3.88
    LZ = (LZ0 + LZ1) / 2                               # its doorway's middle (3.07)
    LCX = ha + 0.18 + 0.765                            # the car's middle: its doors 6 cm behind the landing doors (1.945)
    FD = 4.6                                           # the east flat's (the shop's) door off the landing
    h = House()
    hgt = [Ys[1], H, TOP - Ys[2]]                      # the enclosures' heights (from 0, then from each storey's floor)
    for s in range(3):
        y0 = 0 if s == 0 else Ys[s]
        sill = (G if s == 0 else 0)                    # (sills from the enclosure's foot: the ground floor's from the ground)
        front = [win(-3.5, 2.2, sill + 0.9, sill + 2.3), win(3.5, 2.2, sill + 0.9, sill + 2.3)]
        front.append(front_door(0, 1.2, 2.4) if s == 0 else win(0, 1.0, 1.0, 2.3))
        if s == 0 and shops:   # (the shop fronts: a broad window low to the pavement, a glazed door nearer the middle)
            front = [front_door(0, 1.2, 2.4), win(-4.1, 2.6, G + 0.5, G + 2.5), win(4.1, 2.6, G + 0.5, G + 2.5), front_door(-1.9, 0.95, 2.4), front_door(1.9, 0.95, 2.4)]
        back = [win(-2.5, 1.4, sill + 0.9, sill + 2.3), win(2.5, 1.4, sill + 0.9, sill + 2.3),
                win(-5.0, 0.6, sill + 1.5, sill + 2.2), win(5.0, 0.6, sill + 1.5, sill + 2.2), win(0, 0.8, sill + 1.7, sill + 2.4)]
        h.add(f"walls {s}", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": round(hgt[s], 4),
                             "interior": True, "openings": [], "at": [at(0, y0, 0)],
                             "faces": {"0": front, "2": back, "1": [win(-3.0, 1.0, sill + 0.9, sill + 2.3)], "3": [win(3.0, 1.0, sill + 0.9, sill + 2.3)]}},
              about=("the ground storey: the street door to the stair hall, the flats' living rooms' windows" if s == 0 else f"storey {s}") )
    h.add("parapet", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": 0.25, "height": 0.6, "openings": [], "at": [at(0, TOP, 0)]})
    h.box("roof", -xi, -zi, xi, zi, TOP - 0.2, 0.25)
    for n in ("walls 0", "walls 1", "walls 2"):
        h.dress(n, faces=("0",), sill=0.07, lintel=0)
    for zf, sg in ((D / 2, 1), (-D / 2, -1)):
        h.box("cornice" + ("" if sg > 0 else " back"), -W / 2, min(zf - sg * 0.1, zf + sg * 0.28), W / 2, max(zf - sg * 0.1, zf + sg * 0.28), TOP - 0.24, 0.24)
    cuts = [(-0.7, 0.7)] + ([(-2.45, -1.35), (1.35, 2.45)] if shops else [])   # (the plinth stops at each street door)
    edges = sorted([-W / 2 - 0.03, W / 2 + 0.03] + [c for cut in cuts for c in cut])
    for i in range(0, len(edges), 2):
        h.box("plinth" + (f" {i // 2 + 1}" if i else ""), edges[i], D / 2 - 0.1, edges[i + 1], D / 2 + 0.03, 0, 0.5)
    if shops:
        for sg in (-1, 1):
            x0, x1 = sorted((sg * 1.3, sg * (W / 2)))
            h.box("fascia" + (" w" if sg < 0 else " e"), x0, D / 2, x1, D / 2 + 0.07, G + 2.62, 0.32)
    # -- THE FLOORS: each storey's rooms (both flats' in one part a room kind), the stair hall's -- above the ground, open
    #    over the stair from the half landing to where flight b arrives
    xo, zo = W / 2 - 0.02, D / 2 - 0.02
    hole = [(-sw, lb, sw, tb)]   # (a head on flight a meets a slab nearer its foot: the well the full width to where flight b arrives)
    for s in range(3):
        y, hh, pre = (0, G, "floor") if s == 0 else (Ys[s] - SL, SL, f"floor {s}")
        X, Z = (xo, zo) if s == 0 else (xi, zi)
        rooms = {}
        for sg in (-1, 1):   # (both flats: the west one the east one's mirror)
            def r(a0, z0, a1, z1): return (min(sg * a0, sg * a1), z0, max(sg * a0, sg * a1), z1)
            if s == 0 and shops:
                rooms.setdefault(f"{pre} shop", []).extend(tiles(ha, zb, X, Z, [(LX0, LZ0, LX1, LZ1)]) if sg > 0 else [r(ha, zb, X, Z)])
                rooms.setdefault(f"{pre} store", []).append(r(ha, -Z, xbb, zb))
                rooms.setdefault(f"{pre} wc", []).append(r(xbb, -Z, X, zb))
                continue
            if sg > 0: rooms.setdefault(f"{pre} living", []).extend(tiles(ha, zk, X, Z, [(LX0, LZ0, LX1, LZ1)]))
            else: rooms.setdefault(f"{pre} living", []).append(r(ha, zk, X, Z))
            rooms.setdefault(f"{pre} kitchen", []).append(r(ha, zb, X, zk))
            rooms.setdefault(f"{pre} bedroom", []).append(r(ha, -Z, xbb, zb))
            rooms.setdefault(f"{pre} bath", []).append(r(xbb, -Z, X, zb))
        rooms[f"{pre} hall"] = [(-ha, -Z, ha, Z)] if s == 0 else tiles(-ha, -Z, ha, Z, hole)
        h.floors(rooms, y, hh)
    # -- THE STAIR: a storey's two flights, its half landing at the back between them; guards round the well above
    for s in range(2):
        y0 = Ys[s]
        h.add(f"flight {s} a", flight(0, y0, fa, Q, sw, 8 * 0.19, run), about="up col A toward the back, to the half landing" if s == 0 else None)
        h.box(f"landing {s}", -sw, lb, sw, la, y0 + 8 * 0.19 - 0.2, 0.2, walked=True)
        h.add(f"flight {s} b", flight(0, y0 + 8 * 0.19, la, -Q, sw, 7 * 0.19, run), about="...and up col B to the front landing" if s == 0 else None)
        y1 = Ys[s + 1]
        h.box(f"guard {s + 1} back", -sw, lb - 0.05, sw, lb, y1, 1.0)
        if s == 1:   # (below the top, flight a of the storey climbs over that edge)
            h.box(f"guard {s + 1} front", -sw, tb, 0, tb + 0.05, y1, 1.0)
    ways = []
    for s in range(2):
        ways += [(-sw / 2, Ys[s], fa + 0.45, s), (0, Ys[s] + 8 * 0.19, (lb + la) / 2, s), (sw / 2, Ys[s + 1], tb + 0.45, s + 1)]
    h.ways(ways)
    # -- THE PARTITIONS a storey: the stair hall's two walls (each flat's door off the front landing), and in each flat the
    #    living room's wide opening to the kitchen, the kitchen's doors to the bedroom and the bath, the wall between those
    for s in range(3):
        y, ph = Ys[s], (Ys[s + 1] - SL - Ys[s]) if s < 2 else TOP - 0.2 - Ys[s]
        for sg in (-1, 1):
            h.part_x(sg * (ha + TP / 2), -zi, zi, y, ph, doors=[3.9] if sg < 0 else [FD, (LZ, 0.8)])   # (east: the lift's landing door too)
            x0, x1 = sorted((sg * xa, sg * xi))
            if not (s == 0 and shops):   # (a shop is one room from the window to the back)
                h.part_z(zk, x0, x1, y, ph, doors=[(sg * (xa + 0.85), 1.4) if sg < 0 else (xa + 3.45, 0.9)])   # (east: the opening past the shaft)
            elif sg > 0:   # (the shop: the shaft's back wall on the line of the flats' kitchen wall)
                h.part_z(zk, LX0, LX1 + TP, y, ph, name=f"shaft {s} back")
            if sg > 0:   # the shaft's east and front walls
                h.part_x(LX1 + TP / 2, zk - TP / 2, LZ1 + TP, y, ph, name=f"shaft {s} side")
                h.part_z(LZ1 + TP / 2, LX0, LX1 + TP, y, ph, name=f"shaft {s} front")
            h.part_z(zb, x0, x1, y, ph, doors=[sg * (xa + 0.7), sg * (xbb + 0.55)])
            h.part_x(sg * xbb, -zi, zb - TP / 2, y, ph)
    h.door(0, D / 2 - T / 2, w=1.2)
    if shops:
        for sg in (-1, 1): h.door(sg * 1.9, D / 2 - T / 2, w=0.95)
    h.box("canopy", -1.0, D / 2, 1.0, D / 2 + 1.0, 2.75, 0.1)
    h.box("shaft pit", LX0, LZ0, LX1, LZ1, 0, 0.02, walked=True)   # (the shaft's floor, under the car at the ground floor)
    h.add("elevator", {"type": "marker", "role": "elevator", "at": [at(LCX, Ys[0], LZ, math.pi)],
                       "data": {"ys": Ys, "door": round(LCX - ha, 4), "wall": TP, "shaft": [round(LCX - LX1, 4), round(LCX - LX0, 4), round(-(LZ1 - LZ0) / 2, 4), round((LZ1 - LZ0) / 2, 4)]}},
          about="the lift: its car's place on the ground floor, turned to face the hall -- the game's (elevators.js)")
    h.box("step", -0.9, D / 2, 0.9, D / 2 + 0.45, 0, 0.08)
    # -- THE ROOMS, furnished by their rules (interior.py): six flats, each a living room to the street, the kitchen-diner
    #    behind it (the way to the bedroom and the bath at the back)
    e = TP / 2
    seed = 1
    for s in range(3):
        y = Ys[s]
        for sg, inner, outer in ((1, "-x", "+x"), (-1, "+x", "-x")):
            def R(kind, a0, z0, a1, z1, **k):
                nonlocal seed
                seed += 1
                return Room(kind, min(sg * a0, sg * a1), z0, max(sg * a0, sg * a1), z1, y, seed=seed, **k)
            up = dict(storey=s, reached=shops and s == 1) if s else {}   # (over the shops the first floor's beds are the ones slept in)
            tag = f"{s}{'e' if sg > 0 else 'w'}"
            if s == 0 and shops:   # (the east unit a corner shop, the west one a cafe)
                for room in (
                        R("shop" if sg > 0 else "cafe", xa, zb + e, xi, zi, doors=[(inner, 3.9 if sg < 0 else FD, DOOR_W), ("+z", sg * 1.9, 0.95), ("-z", sg * (xa + 0.7), DOOR_W), ("-z", sg * (xbb + 0.55), DOOR_W)],
                          windows=[("+z", *sorted((sg * 2.8, sg * 5.4)), 0.5), (outer, 2.5, 3.5, 0.9)], name=("shop " if sg > 0 else "cafe ") + tag,
                          **({"blocks": [(LX0, zk - TP / 2, LX1 + TP, LZ1 + TP)], "ways": [(xa, LZ1 + TP, LX1 + 0.9, zi)]} if sg > 0 else {})),
                        R("store", xa, -zi, xbb - e, zb - e, doors=[("+z", sg * (xa + 0.7), DOOR_W)], windows=[("-z", *sorted((sg * 1.8, sg * 3.2)), 0.9)], name=f"store {tag}"),
                        R("wc", xbb + e, -zi, xi, zb - e, doors=[("+z", sg * (xbb + 0.55), DOOR_W)], windows=[("-z", *sorted((sg * 4.7, sg * 5.3)), 1.5)], name=f"wc {tag}")):
                    furnish(h, room, verbose=True)
                continue
            for room in (
                    R("living", xa, zk + e, xi, zi, doors=[(inner, 3.9 if sg < 0 else FD, DOOR_W)], openings=[("-z", *sorted((sg * (xa + 0.15), sg * (xa + 1.55)))) if sg < 0 else ("-z", xa + 3.0, xa + 3.9)],
                      windows=[("+z", *sorted((sg * 2.4, sg * 4.6)), 0.9), (outer, 2.5, 3.5, 0.9)], name=f"living {s}{'e' if sg > 0 else 'w'}",
                      **({"blocks": [(LX0, zk, LX1 + TP, LZ1 + TP)], "ways": [(xa, LZ1 + TP, LX1 + 0.9, zi)]} if sg > 0 else {})),
                    R("kitchen", xa, zb + e, xi, zk - e, openings=[("+z", *sorted((sg * (xa + 0.15), sg * (xa + 1.55)))) if sg < 0 else ("+z", xa + 3.0, xa + 3.9)],
                      doors=[("-z", sg * (xa + 0.7), DOOR_W), ("-z", sg * (xbb + 0.55), DOOR_W)], name=f"kitchen {s}{'e' if sg > 0 else 'w'}"),
                    R("bedroom", xa, -zi, xbb - e, zb - e, doors=[("+z", sg * (xa + 0.7), DOOR_W)], windows=[("-z", *sorted((sg * 1.8, sg * 3.2)), 0.9)],
                      name=f"bedroom {s}{'e' if sg > 0 else 'w'}", **up),
                    R("bath", xbb + e, -zi, xi, zb - e, doors=[("+z", sg * (xbb + 0.55), DOOR_W)], windows=[("-z", *sorted((sg * 4.7, sg * 5.3)), 1.5)], name=f"bath {s}{'e' if sg > 0 else 'w'}")):
                furnish(h, room, verbose=True)
    floors = lambda k: [f"floor {k}"] + [f"floor {s} {k}" for s in (1, 2)]
    finish = [
        {"parts": ["walls 0", "walls 1", "walls 2", "parapet"], "side": "out", "below": 0.5, "pattern": "stone/plaster", "palette": "charcoal"},
        {"parts": ["walls 0", "walls 1", "walls 2", "parapet"], "side": "out", "pattern": "stone/plaster", "palette": "plaster-white"},
        {"parts": [n for n in h.parts if n.startswith(("dressing", "cornice", "plinth"))], "pattern": "stone/ashlar", "palette": "limestone"},
        {"parts": "roof", "surface": "floor", "pattern": "stone/pebbles", "palette": "gravel"},
        {"parts": ["canopy", "step"], "pattern": "materials/metal", "palette": "charcoal"},
        {"parts": floors("hall") + [n for n in h.parts if n.startswith(("flight", "landing"))], "pattern": "floors/terracotta", "palette": "granite"},
        {"parts": floors("living") + floors("bedroom"), "surface": "floor", "pattern": "timber/boards", "palette": "oak"},
        {"parts": floors("kitchen"), "surface": "floor", "pattern": "floors/terracotta", "palette": "granite"},
        {"parts": floors("bath"), "surface": "floor", "pattern": "floors/terracotta", "palette": "limestone"},
        {"parts": [n for n in h.parts if n.startswith(("bath bath", "basin bath"))], "pattern": "stone/plaster", "palette": "iron-white"},
        {"parts": [n for n in h.parts if n.startswith("guard")], "pattern": "materials/metal", "palette": "charcoal"},
        {"parts": ["shaft pit"], "pattern": "stone/plaster", "palette": "charcoal"},
    ]
    if shops:
        finish += [{"parts": ["floor shop", "floor store", "floor wc"], "surface": "floor", "pattern": "floors/terracotta", "palette": "granite"},
                   {"parts": ["fascia w", "fascia e"], "pattern": "materials/metal", "palette": "charcoal"}]
        return h, finish, dict(name="Flats over shops", W=W, D=D, doors_about="; the shops' doors glazed in aluminium frames",
                               doors=[{"markers": True, "near": [[-1.9, D / 2 - T / 2], [1.9, D / 2 - T / 2]], "style": "shopfront"}],
                               about="a walk-up block of present-day Europe, three storeys of white render under a flat roof, 12.4 m wide: "
                                     "on the ground floor a cafe and a corner shop either side of the stair hall, each its own street door "
                                     "and broad window under a fascia, a store room and a WC behind; two flats on each floor above, "
                                     "the stair turning on a half landing at the back")
    return h, finish, dict(name="Block of flats", W=W, D=D,
                           about="a walk-up block of flats of present-day Europe, three storeys of white render under a flat roof, "
                                 "12.4 m wide: the stair hall in the middle, its dog-leg stair turning on a half landing at the back; "
                                 "two flats a floor either side of it, each a living room to the street, the kitchen-diner behind "
                                 "it, a bedroom and the bathroom at the back")


# (last: the partitions, the balustrades, every wall and ceiling inside -- white plaster)
INSIDE = [{"parts": ["partition", "guard", "guard end", "guard 1"], "pattern": "stone/plaster", "palette": "plaster-white"},
          {"side": "in", "pattern": "stone/plaster", "palette": "plaster-white"}]

HOUSES = {"modern-house": modern_house, "townhouse": townhouse, "bungalow": bungalow, "flats": flats, "shop-flats": lambda: flats(shops=True)}
DOOR = {"style": "modern"}    # a flush slab door, anthracite, an upright pull bar (assets/doors/styles.json)


def main():
    written = []
    for key, make in HOUSES.items():
        h, rules, K = make()
        rules = rules + INSIDE + [{"pattern": "stone/plaster", "palette": "plaster-white",
            "_about": "what no rule above took: the floor slabs' undersides (the ceilings below) and edges, a roof slab's (2026-12-01: finishcheck --bare)"}]
        for name, part in list(h.parts.items()):   # (every window a casement in a plain hole: glass, opened, lit at night)
            if part["type"] == "enclosure": h.glaze(name)
            elif part["type"] == "wall":
                for o in part.get("openings", []): o["glass"] = False
        about = K["about"][:1].upper() + K["about"][1:] + " (Europe, 1960-today)"
        h.write(f"assets/architecture/dwellings/{key}.json", K["name"], about, params={"detail": 4, "glazed": 1, "plate": 1}, era="1960-today", region="Europe",
                railing={"type": "iron"}, walked=True)
        write_json(f"assets/finishes/{key}.json", {"name": K["name"], "building": "architecture/dwellings/" + key,
                                                   "_about": f"{K['name']}: render, brick, larch, slate or gravel, oak and tiled floors",
                                                   "stone": {"color": "#efebe4", "accent": "#d8d2c8", "pat": "ashlar"}, "rules": rules})
        os.makedirs(os.path.join(ROOT, "assets", "doors", "dwellings"), exist_ok=True)
        write_json(f"assets/doors/dwellings/{key}.json", {"name": f"{K['name']}: doors", "building": "dwellings/" + key,
                                                          "_about": "the front door: a flush slab in anthracite" + K.get("doors_about", ""),
                                                          "doors": [{"markers": True, **DOOR}, *K.get("doors", [])]})
        written.append(key)
    # (the catalogue, under the lock every generator takes; paths added, never removed)
    p = os.path.join(ROOT, "assets", "index.json")
    lock = open("/home/martin/store/apps/multiverse/temp/index.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        idx = json.load(open(p))
        cats = {c["name"]: c for c in idx["categories"]}
        for cat, paths in (("Dwellings", ["architecture/dwellings/" + k for k in written]), ("Finishes", ["finishes/" + k for k in written]),
                           ("Doors", ["doors/dwellings/" + k for k in written])):
            have = cats[cat]["paths"]
            have += [q for q in paths if q not in have]
        with open(p, "w") as f:
            json.dump(idx, f, indent=2, ensure_ascii=False)
            f.write("\n")
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
    print(len(written), "modern dwellings")


if __name__ == "__main__":
    main()
