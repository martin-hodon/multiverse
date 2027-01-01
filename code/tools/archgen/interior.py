"""INTERIOR DESIGN BY RULES (2026-11-24): a room is furnished from what it is -- not from coordinates written for it.

    from interior import Room, furnish
    furnish(house, Room("bedroom", x0, z0, x1, z1, y, doors=[("+x", -0.2, 0.9)], windows=[("+z", -5.4, -3.8, 0.9)]))

A ROOM is the rectangle between its walls' inner faces (x0 < x1, z0 < z1) at floor height y, what it is (`kind`), its
DOORS -- (wall, the middle along it, width): kept clear of everything to a door's width and a step inside --, its
OPENINGS (wall, from, to: a wide way through with no leaf, kept clear a pace deep) and its WINDOWS (wall, from, to,
sill over the floor); in an open plan its BLOCKS (rectangles not its own: a stair) and WAYS (rectangles kept clear
across it: from a hall into it). A wall is named by the side it is on: "-x" the room's west wall (furniture against it faces +x),
"+x", "-z", "+z".

THE RULES (as a person furnishing it would):
  every piece stands with its back to a wall (2 cm off) -- but the coffee table, the dining table and its chairs, which
    stand in the room -- and keeps the space in front of it free that it is used from: the bed's sides and foot, a
    wardrobe's doors, the kitchen's working strip, the sofa's knees
  nothing stands in a door's swing or a way through
  nothing taller than a window's sill stands in front of it (a wardrobe, a bookshelf, the fridge, the kitchen with its
    wall cupboards); a desk goes UNDER a window, for the light (else in a corner of a blind wall)
  bedroom  the bed's head to a wall without a door, in its middle (the longest such wall first); a wardrobe into a corner
           of another wall; a desk and its chair under a window if there is room
  living   the sofa along the longest wall without a door, the television on its stand facing it across the room, the
           coffee table between them, an armchair at the table's end, bookshelves on a free wall, a lamp by the sofa
  kitchen  the fitted run -- fridge-freezer, the kitchen with its sink and hob, the cooker -- along one wall from a corner
           (the longest free run that holds it: less of it where there is less room); the dining table for six in the
           largest clear middle, along the room's long way (or, short of room, the table for four)
  shop     the counter off a wall (its staff strip behind it, BEHIND), shelving round the walls; `store` shelving only
  cafe     the counter, then round tables with a chair either side, as many as fit, from the window
  bath     the bath into a corner, the toilet, the basin; `wc` a toilet, a basin and the washing machine
  study    a desk under the window, its chair, bookshelves
Each piece's SIZE is measured from the item itself (items.js builds it: bounds.mjs), so a bigger sofa makes its own room.
What does not fit is LEFT OUT and said (furnish returns [(piece, where | why not)]); code/js/arch/room.js then checks the
assembled house once more.
"""
import json, math, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
Q = math.pi / 2
YAW = {"+z": 0, "+x": Q, "-z": math.pi, "-x": -Q}                       # a piece whose front is its +z, turned to face that way
XFACING = {"electronics/fridge-freezer", "electronics/cooker", "electronics/television", "electronics/washing-machine", "furniture/bed"}
GAP = 0.02                                                              # (off its wall)
WALLS = {"-x": ("x", 0, +1, "z", "+x"), "+x": ("x", 1, -1, "z", "-x"), "-z": ("z", 0, +1, "x", "+z"), "+z": ("z", 1, -1, "x", "-z")}
# what a piece needs in front of it (`clear` deep) and beside it (`side`), whether it is TALL (no window behind it)
NEEDS = {"furniture/bed": (0.6, 0.5, False), "furniture/wardrobe": (0.7, 0.0, True), "furniture/bookshelf": (0.5, 0.0, True),
         "furniture/sofa": (0.45, 0.1, False), "furniture/tv-stand": (0.3, 0.0, False), "furniture/desk": (0.6, 0.0, False),
         "furniture/kitchen": (0.9, 0.0, True), "electronics/fridge-freezer": (0.9, 0.0, True), "electronics/cooker": (0.9, 0.0, False),
         "electronics/washing-machine": (0.6, 0.0, False), "furniture/toilet": (0.55, 0.15, False), "furniture/armchair": (0.3, 0.0, False),
         "furniture/floor-lamp": (0.0, 0.0, False),
         "furniture/shop-shelves": (0.9, 0.0, True), "furniture/shop-counter": (1.0, 0.0, False), "furniture/cafe-counter": (1.0, 0.0, False)}
# a counter stands this far off its wall: the staff's room behind it
BEHIND = 0.95
_SIZES = {}


def sizes(paths):
    """each piece's box in its own frame (items.js, through node: bounds.mjs), cached"""
    todo = [p for p in paths if p not in _SIZES]
    if todo:
        out = subprocess.run(["node", os.path.join(HERE, "bounds.mjs"), *("items/modern/" + p for p in todo)], capture_output=True, text=True, check=True).stdout
        for k, b in json.loads(out).items():
            _SIZES[k[len("items/modern/"):]] = b
    return _SIZES


def yaw_of(path, faces):
    """the turn that sets a piece facing `faces`"""
    return YAW[faces] - (Q if path in XFACING else 0)


def height(path):
    """how high a piece stands (the television's stand with the set on it)"""
    h = sizes([path])[path]["hi"][1]
    return h + 0.8 if path == "furniture/tv-stand" else h


def extent(path):
    """(back, front, half width): how far a piece reaches behind its origin, before it, and to either side -- its front
    being its +z, or its +x for the XFACING ones"""
    b = sizes([path])[path]
    lo, hi = b["lo"], b["hi"]
    if path in XFACING:
        return -lo[0], hi[0], max(-lo[2], hi[2])
    return -lo[2], hi[2], max(-lo[0], hi[0])


class Room:
    def __init__(self, kind, x0, z0, x1, z1, y, doors=(), openings=(), windows=(), name=None, storey=0, reached=True, seed=1, wash=False,
                 blocks=(), ways=()):
        self.kind, self.x0, self.z0, self.x1, self.z1, self.y = kind, x0, z0, x1, z1, y
        self.doors, self.openings, self.windows = list(doors), list(openings), list(windows)
        self.name, self.storey, self.reached, self.seed, self.wash = name or kind, storey, reached, seed, wash
        # rectangles (x0, z0, x1, z1): what stands, what a piece is used from, the ways in (a door's swing, an opening's pace)
        self.bodies, self.keep, self.ways = [], [], []
        for w, a, wd in self.doors:
            self.ways.append(self.band(w, a - wd / 2 - 0.1, a + wd / 2 + 0.1, 0, wd + 0.15))
        for w, a0, a1 in self.openings:
            self.ways.append(self.band(w, a0, a1, 0, 0.8))
        self.bodies += list(blocks)              # (what of the rectangle is not the room's: a stair in an open plan)
        self.ways += list(ways)                  # (a way across it: from a hall into the open plan)

    # ---- the room's geometry
    def span(self, wall):
        """the wall's run: (from, to) along it"""
        return (self.z0, self.z1) if WALLS[wall][3] == "z" else (self.x0, self.x1)

    def face(self, wall):
        ax, end, _, _, _ = WALLS[wall]
        return (self.x0, self.x1)[end] if ax == "x" else (self.z0, self.z1)[end]

    def band(self, wall, a0, a1, d0, d1):
        """the rectangle along `wall` from a0 to a1, d0..d1 deep into the room"""
        ax, _, inward, _, _ = WALLS[wall]
        f = self.face(wall)
        p, q = f + inward * d0, f + inward * d1
        lo, hi = min(p, q), max(p, q)
        return (lo, a0, hi, a1) if ax == "x" else (a0, lo, a1, hi)

    def at(self, wall, along, depth):
        """the point `depth` into the room from `wall`, at `along`"""
        ax, _, inward, _, _ = WALLS[wall]
        d = self.face(wall) + inward * depth
        return (d, along) if ax == "x" else (along, d)

    def opposite(self, wall):
        return {"-x": "+x", "+x": "-x", "-z": "+z", "+z": "-z"}[wall]

    def length(self, wall):
        a, b = self.span(wall)
        return b - a

    def has_door(self, wall):
        return any(w == wall for w, _, _ in self.doors) or any(w == wall for w, _, _ in self.openings)

    def has_window(self, wall):
        return any(w[0] == wall for w in self.windows)

    @property
    def area(self):
        return (self.x1 - self.x0) * (self.z1 - self.z0)

    # ---- what is free
    @staticmethod
    def overlap(a, b, e=1e-6):
        return a[0] < b[2] - e and b[0] < a[2] - e and a[1] < b[3] - e and b[1] < a[3] - e

    def inside(self, r):
        return r[0] >= self.x0 - 1e-6 and r[2] <= self.x1 + 1e-6 and r[1] >= self.z0 - 1e-6 and r[3] <= self.z1 + 1e-6

    def fits(self, body, keep=None, loose=False):
        """a body there stands clear of every other, of the ways in and (unless `loose`: a chair may stand in a counter's
        working strip) of what the others are used from; its own `keep` clear of their bodies"""
        if not self.inside(body) or any(self.overlap(body, o) for o in self.bodies + self.ways + ([] if loose else self.keep)):
            return False
        return keep is None or not any(self.overlap(keep, o) for o in self.bodies)

    def state(self):
        return list(self.bodies), list(self.keep)

    def restore(self, st):
        self.bodies, self.keep = list(st[0]), list(st[1])

    def take(self, body, keep=None):
        self.bodies.append(body)
        if keep: self.keep.append(keep)

    def window_free(self, wall, a0, a1, h):
        """nothing higher than its sill before a window -- but a table-high piece before any sill half a metre up (a desk
        goes under one, a wardrobe never)"""
        low = h <= 0.8
        return not any(w[0] == wall and a0 < w[2] and w[1] < a1 and h > w[3] + 0.05 and not (low and w[3] >= 0.5) for w in self.windows)

    def spots(self, wall, hw, mode="centre", near=None):
        """the places along `wall` a piece hw wide each side could stand, in the order wanted"""
        a, b = self.span(wall)
        n = int(((b - a) - 2 * hw) / 0.05)
        if n < 0: return []
        xs = [a + hw + i * 0.05 for i in range(n + 1)] + [b - hw]
        mid = (a + b) / 2
        if mode == "corner": key = lambda s: min(s - a, b - s)
        elif mode == "near": key = lambda s: abs(s - near)
        elif mode == "window":
            ws = [(w[1] + w[2]) / 2 for w in self.windows if w[0] == wall] or [mid]
            key = lambda s: min(abs(s - c) for c in ws)
        else: key = lambda s: abs(s - mid)
        return sorted(xs, key=key)

    # ---- placing
    def against(self, path, walls, mode="centre", near=None, clear=None, side=None, accept=None, off=0.0):
        """a piece with its back to the first of `walls` it fits against -> (wall, along, depth of its origin) or None;
        `off` its back that far from the wall (a counter: the staff stand behind it), that strip kept clear too"""
        back, front, hw = extent(path)
        c, s, _ = NEEDS.get(path, (0.5, 0.0, False))
        c, s = (c if clear is None else clear), (s if side is None else side)
        for wall in walls:
            for a in self.spots(wall, hw, mode, near):
                deep = off + GAP + back + front
                body = self.band(wall, a - hw, a + hw, 0, deep)
                keep = self.band(wall, a - hw - s, a + hw + s, deep, deep + c) if c else None
                if (s and keep is not None):
                    keep = self.band(wall, a - hw - s, a + hw + s, 0.3, deep + c)
                if (off or self.window_free(wall, a - hw, a + hw, height(path))) and self.fits(body, keep):
                    st = self.state()
                    self.take(body, keep)
                    if accept is None or accept((wall, a, off + GAP + back)):
                        return wall, a, off + GAP + back
                    self.restore(st)
        return None


def walls_by(room, prefer_no_door=True, prefer_no_window=False, exclude=()):
    """the walls in the order a piece wants them: without a door first, then the longest"""
    ws = [w for w in WALLS if w not in exclude]
    return sorted(ws, key=lambda w: ((room.has_door(w) if prefer_no_door else 0), (room.has_window(w) if prefer_no_window else 0), -room.length(w)))


class Furnisher:
    """furnish(house, room): a House (modern.py) whose `item(path, x, y, z, yaw, seed, **k)` and `box(...)` it calls"""

    def __init__(self, h, room):
        self.h, self.R, self.log, self.n, self.out = h, room, [], 0, []   # (out: the house's calls, made once the room is planned)

    def emit(self, fn, *a, **k):
        self.out.append((fn, a, k))

    def state(self):
        return self.R.state(), len(self.out), len(self.log), self.n

    def restore(self, st):
        self.R.restore(st[0]); del self.out[st[1]:]; del self.log[st[2]:]; self.n = st[3]

    def seed(self):
        self.n += 1
        return self.R.seed * 10 + self.n

    def put(self, path, spot, **k):
        wall, a, depth = spot
        x, z = self.R.at(wall, a, depth)
        faces = WALLS[wall][4]
        yaw = yaw_of(path, faces)
        self.emit("item", path, round(x, 3), self.R.y, round(z, 3), yaw, self.seed(), **k)
        self.log.append((path, f"{wall} {a:.2f}"))
        return spot

    def against(self, path, walls, **kw):
        spot = self.R.against(path, walls, **kw)
        if spot is None:
            self.log.append((path, "left out: no wall it fits"))
        return spot

    def free_item(self, path, x, z, faces, body, loose=False, **k):
        """a piece standing in the room (a table, a chair), if its box is free"""
        if not self.R.fits(body, loose=loose):
            self.log.append((path, "left out: no room"))
            return False
        self.R.take(body)
        yaw = yaw_of(path, faces)
        self.emit("item", path, round(x, 3), self.R.y, round(z, 3), yaw, self.seed(), **k)
        self.log.append((path, f"at {x:.2f}, {z:.2f}"))
        return True

    def box(self, name, wall, along0, along1, depth, h):
        body = self.R.band(wall, along0, along1, GAP, GAP + depth)
        self.R.take(body)
        self.emit("box", f"{name} {self.R.name}", body[0], body[1], body[2], body[3], self.R.y, h)
        self.log.append((name, f"{wall} {along0:.2f}..{along1:.2f}"))

    def box_against(self, name, w, d, h, walls, mode="corner", clear=0.6):
        for wall in walls:
            for a in self.R.spots(wall, w / 2, mode):
                body = self.R.band(wall, a - w / 2, a + w / 2, 0, GAP + d)
                keep = self.R.band(wall, a - w / 2, a + w / 2, GAP + d, GAP + d + clear)
                if self.R.fits(body, keep) and self.R.window_free(wall, a - w / 2, a + w / 2, h):
                    self.R.take(body, keep)
                    self.emit("box", f"{name} {self.R.name}", body[0], body[1], body[2], body[3], self.R.y, h)
                    self.log.append((name, f"{wall} {a:.2f}"))
                    return wall, a
        self.log.append((name, "left out: no wall it fits"))
        return None

    # ---- THE ROOMS
    def bedroom(self):
        """the bed first -- in the middle of its wall, else toward a corner, else with one side to the wall -- and the
        first of those that leaves a wardrobe room too; failing all, the first that holds the bed"""
        R = self.R
        first = None
        for mode, side in (("centre", None), ("corner", None), ("centre", 0.3), ("corner", 0.0)):
            st = self.state()
            bed = R.against("furniture/bed", walls_by(R), mode=mode, side=side)
            if bed:
                k = {"data": {"storey": R.storey}} if R.storey else {}
                if not R.reached: k["markers"] = False
                self.put("furniture/bed", bed, **k)
                rest = [w for w in walls_by(R, prefer_no_window=True) if w != bed[0]] + [bed[0]]
                wr = R.against("furniture/wardrobe", rest, mode="corner")
                if wr:
                    self.put("furniture/wardrobe", wr)
                    break
                first = first or (mode, side)
            self.restore(st)
        else:
            if not first:
                self.log.append(("furniture/bed", "left out: no wall it fits"))
                return
            bed = R.against("furniture/bed", walls_by(R), mode=first[0], side=first[1])
            self.put("furniture/bed", bed)
            self.log.append(("furniture/wardrobe", "left out: no wall it fits beside the bed"))
            rest = [w for w in walls_by(R, prefer_no_window=True) if w != bed[0]]
        if R.area > 14:
            wr = R.against("furniture/wardrobe", rest, mode="corner")
            if wr: self.put("furniture/wardrobe", wr)
        if R.area > 9:
            self.desk([w for w in WALLS if R.has_window(w)] or rest, fallback=rest)

    def desk(self, walls, chair="furniture/office-chair", fallback=()):
        """a desk under a window -- only where its chair has room before it too (facing the desk, its back to the room);
        where no window wall has room (the bed's and the wardrobe's), in a corner of a `fallback` wall, else at its middle"""
        R = self.R
        back, front, _ = extent("furniture/desk")
        cb, cf, chw = extent(chair)
        def with_chair(sp):
            wall, a, depth = sp
            d = depth + front + cf + 0.03   # (just clear of it: code/js/arch/room.js tests each set's box)
            body = R.band(wall, a - chw, a + chw, d - cf, d + cb)
            return R.fits(body, loose=True)
        sp = R.against("furniture/desk", walls, mode="window", accept=with_chair)
        for mode in ("corner", "centre"):
            sp = sp or (fallback and R.against("furniture/desk", fallback, mode=mode, accept=with_chair))
        if not sp:
            self.log.append(("furniture/desk", "left out: no wall with room for it and its chair"))
            return
        self.put("furniture/desk", sp)
        wall, a, depth = sp
        d = depth + front + cf + 0.03   # (just clear of it: code/js/arch/room.js tests each set's box)
        x, z = R.at(wall, a, d)
        self.free_item(chair, x, z, WALLS[R.opposite(wall)][4], R.band(wall, a - chw, a + chw, d - cf, d + cb), loose=True, markers=["seat"])

    def living(self):
        R = self.R
        sofa = self.against("furniture/sofa", walls_by(R), clear=1.25)
        if not sofa:
            return
        self.put("furniture/sofa", sofa)
        wall, a, depth = sofa
        sb, sf, shw = extent("furniture/sofa")
        tv = self.against("furniture/tv-stand", [R.opposite(wall)], mode="near", near=a)
        if tv:
            self.put("furniture/tv-stand", tv)
            tw, ta, td = tv
            x, z = R.at(tw, ta, td + 0.04)
            faces = WALLS[tw][4]
            self.emit("item", "electronics/television", round(x, 3), R.y + 0.5, round(z, 3), yaw_of("electronics/television", faces), self.seed())
        # the coffee table in the sofa's clear strip, a knee's width before it; an armchair at its end, facing along it
        tb, tf, thw = extent("furniture/coffee-table")
        d = depth + sf + 0.45 + tb
        x, z = R.at(wall, a, d)
        R.keep = [k for k in R.keep if not R.overlap(k, R.band(wall, a - 0.1, a + 0.1, d - 0.05, d + 0.05))]
        if self.free_item("furniture/coffee-table", x, z, WALLS[wall][4], R.band(wall, a - thw, a + thw, d - tb, d + tf)):
            R.keep.append(R.band(wall, a - shw, a + shw, depth + sf, d - tb))
        ab, af, ahw = extent("furniture/armchair")
        along_dir = "+" + WALLS[wall][3]
        for s in (1, -1):
            ca = a + s * (shw + 0.15 + ab)
            ax, az = R.at(wall, ca, d)
            faces = ("-" if s > 0 else "+") + WALLS[wall][3]
            body = R.band(wall, ca - ab, ca + af, d - ahw, d + ahw) if s < 0 else R.band(wall, ca - af, ca + ab, d - ahw, d + ahw)
            if R.fits(body):
                self.free_item("furniture/armchair", ax, az, faces, body)
                break
        lamp = self.R.against("furniture/floor-lamp", [wall], mode="near", near=a + shw + 0.35)
        if lamp: self.put("furniture/floor-lamp", lamp)
        shelf_walls = [w for w in walls_by(R) if w not in (wall, R.opposite(wall))] + [wall, R.opposite(wall)]
        sp = self.against("furniture/bookshelf", shelf_walls, mode="corner")
        if sp:
            self.put("furniture/bookshelf", sp)
            sp2 = R.against("furniture/bookshelf", [sp[0]], mode="near", near=sp[1])
            if sp2: self.put("furniture/bookshelf", sp2)

    def kitchen(self):
        R = self.R
        run = ["electronics/fridge-freezer", "furniture/kitchen", "electronics/cooker"]
        for pieces in (run, run[:2], run[1:2]):
            spot = self.run(pieces)
            if spot: break
        else:
            self.log.append(("kitchen", "left out: no wall holds it"))
        self.dining()

    def run(self, pieces):
        """the fitted run: the pieces side by side along one wall, from a corner"""
        R = self.R
        ex = [extent(p) for p in pieces]
        L = sum(2 * e[2] for e in ex) + 0.02 * (len(pieces) - 1)
        deep = max(GAP + e[0] + e[1] for e in ex)
        for wall in walls_by(R):
            a, b = R.span(wall)
            for start, sgn in ((a, 1), (b, -1)):
                lo, hi = (start, start + L) if sgn > 0 else (start - L, start)
                body = R.band(wall, lo, hi, 0, deep)
                keep = R.band(wall, lo, hi, deep, deep + 0.9)
                if not R.fits(body, keep) or not R.window_free(wall, lo, hi, max(height(p) for p in pieces)):
                    continue
                R.take(body, keep)
                s = lo
                for p, e in zip(pieces if sgn > 0 else pieces[::-1], ex if sgn > 0 else ex[::-1]):
                    self.put(p, (wall, s + e[2], GAP + e[0]))
                    s += 2 * e[2] + 0.02
                return wall
        return None

    def dining(self):
        """the table for six (modern.py House.dining: its chairs 0.7 out either side) where it fits, nearest the middle --
        or, in a smaller kitchen (a flat's), the table for four (its chairs 0.65 out)"""
        R = self.R
        cx, cz = (R.x0 + R.x1) / 2, (R.z0 + R.z1) / 2
        long_x = (R.x1 - R.x0) >= (R.z1 - R.z0)
        for seats, ha, hc in ((6, 0.9 + 0.35, 0.7 + 0.28 + 0.2), (4, 0.6 + 0.3, 0.65 + 0.28 + 0.15)):   # (half its length and the room at its ends; half across, chairs pulled out a little)
            best = None
            for along in (("x", "z") if long_x else ("z", "x")):
                hx, hz = (ha, hc) if along == "x" else (hc, ha)
                for i in range(-30, 31):
                    for j in range(-30, 31):
                        x, z = cx + i * 0.1, cz + j * 0.1
                        r = (x - hx, z - hz, x + hx, z + hz)
                        if R.fits(r, loose=True):
                            d = math.hypot(x - cx, z - cz)
                            if best is None or d < best[0]: best = (d, x, z, along, r)
                if best: break
            if best: break
        if not best:
            self.log.append(("dining", "left out: no room"))
            return
        _, x, z, along, r = best
        R.take(r)
        self.emit("dining", round(x, 2), round(z, 2), R.y, along, self.seed(), seats=seats)
        self.log.append(("dining", f"for {seats} at {x:.2f}, {z:.2f} along {along}"))

    def bath(self):
        R = self.R
        ws = walls_by(R)
        sp = self.box_against("bath", 1.7, 0.75, 0.55, ws, "corner", clear=0.55)
        sp = self.against("furniture/toilet", ws, mode="corner")
        if sp: self.put("furniture/toilet", sp)
        self.box_against("basin", 0.8, 0.47, 0.85, ws, "centre", clear=0.55)
        if R.wash:
            sp = self.against("electronics/washing-machine", ws, mode="corner")
            if sp: self.put("electronics/washing-machine", sp)

    def wc(self):
        R = self.R
        ws = walls_by(R)
        sp = self.against("furniture/toilet", ws, mode="corner")
        if sp: self.put("furniture/toilet", sp)
        self.box_against("basin", 0.6, 0.4, 0.85, ws, "centre", clear=0.5)
        sp = self.against("electronics/washing-machine", ws, mode="corner")
        if sp: self.put("electronics/washing-machine", sp)

    def study(self):
        R = self.R
        self.desk([w for w in WALLS if R.has_window(w)] or walls_by(R))
        for _ in range(2):
            sp = self.against("furniture/bookshelf", walls_by(R, prefer_no_window=True), mode="corner")
            if sp: self.put("furniture/bookshelf", sp)

    def hall(self):
        pass

    # ---- THE SHOP AND THE CAFE (modern.py shop-flats' ground floor)
    def counter(self, path):
        """the counter off a wall without a door or a window, the staff's strip behind it; else off any wall"""
        R = self.R
        sp = R.against(path, walls_by(R, prefer_no_window=True), mode="corner", off=BEHIND)
        if sp: self.put(path, sp)
        else: self.log.append((path, "left out: no wall with room behind it"))
        return sp

    def shelves(self, n, clear=0.9):
        """up to n runs of shelving along the walls, from the corners: a shop's aisles"""
        R = self.R
        for _ in range(n):
            sp = R.against("furniture/shop-shelves", walls_by(R, prefer_no_window=True), mode="corner", clear=clear)
            if not sp: break
            self.put("furniture/shop-shelves", sp)

    def shop(self):
        self.counter("furniture/shop-counter")
        self.shelves(10)

    def store(self):
        self.shelves(6, clear=0.8)

    def cafe(self):
        """the counter, then little round tables with a chair either side as many as fit, from the window first"""
        R = self.R
        self.counter("furniture/cafe-counter")
        tb, tf, thw = extent("furniture/cafe-table")
        cb, cf, chw = extent("furniture/dining-chair")
        n = 0
        win = [w for w in WALLS if R.has_window(w)]
        ref = R.at(win[0], sum(R.span(win[0])) / 2, 0) if win else ((R.x0 + R.x1) / 2, (R.z0 + R.z1) / 2)
        cands = [(R.x0 + 0.5 + i * 0.1, R.z0 + 0.5 + j * 0.1) for i in range(int((R.x1 - R.x0 - 1) / 0.1) + 1) for j in range(int((R.z1 - R.z0 - 1) / 0.1) + 1)]
        cands.sort(key=lambda p: math.hypot(p[0] - ref[0], p[1] - ref[1]))
        for x, z in cands:
            for along in ("z", "x"):   # (the chairs either side of it, along z or along x)
                r = 0.55 + cb + 0.05   # (the set's half length: the chair's back pulled out)
                hx, hz = (thw + 0.25, r) if along == "z" else (r, thw + 0.25)
                body = (x - hx, z - hz, x + hx, z + hz)
                if not R.fits(body): continue   # (clear of the counter's queue too)
                R.take(body)
                self.emit("item", "furniture/cafe-table", round(x, 3), R.y, round(z, 3), 0, self.seed())
                for s in (-1, 1):
                    cx, cz = (x, z + s * 0.55) if along == "z" else (x + s * 0.55, z)
                    faces = ("-" if s > 0 else "+") + along
                    self.emit("item", "furniture/dining-chair", round(cx, 3), R.y, round(cz, 3), yaw_of("furniture/dining-chair", faces), self.seed())
                n += 1
                break
        self.log.append(("furniture/cafe-table", f"{n} tables"))


def furnish(h, room, verbose=False):
    """furnish `room` in house `h` by its kind's rules; -> [(piece, where | why left out)]"""
    sizes([p for p in NEEDS] + ["furniture/coffee-table", "furniture/office-chair", "furniture/dining-chair"])
    f = Furnisher(h, room)
    getattr(f, room.kind)()
    for fn, a, k in f.out:
        getattr(h, fn)(*a, **k)
    if verbose:
        for what, where in f.log:
            print(f"    {room.name:<14} {what:<30} {where}")
    return f.log
