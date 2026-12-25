# THE PERPENDICULAR GOTHIC (L2 style library, 2026-12-23, first for the Palace of Westminster): the English late Gothic
# and its Victorian revival (Barry and Pugin) -- panelled fronts, four-centred heads, grid tracery, hammerbeam roofs,
# tower clocks in gilded surrounds, debating chambers. Composes with neogothic.py (facade_block, turret: the ranges and
# their pinnacles) and clocks.py (components/clock-dial). Numbers are metres; every function takes the generator's
# `add(name, part)` (and `comp` where a component is placed).
#
#   PERP_HEAD, perp(lights)     the flattened (four-centred-looking) head; a window's `tracery` of PANELS (tracery.js
#                               "perpendicular": mullions straight into the head, transoms, a cusped head to every light)
#   flight_to(x, z, d, ...)     a straight flight whose FOOT's middle stands at (x, z), climbing toward d (+x -x +z -z)
#                               from `base` to `top` (absolute heights), the rise worked to arrive exactly
#   hammerbeam(...)             HAMMERBEAM TRUSSES (Westminster Hall, 1393): wall posts on corbels, hammer beams out from
#                               the wall head, the arch braces under them, hammer posts up to the collar, the GREAT ARCH
#                               ribs springing low on the walls to the collar, principal rafters and the king strut; one
#                               `screen` part a member and side, a copy a truss
#   clock_face(...)             a TOWER CLOCK FACE (the Elizabeth Tower's): the dial (components/clock-dial) in a square
#                               surround with a round opening -- four corner spandrels -- and a bezel ring round the dial
#   rooms(...)                  an ENFILADE of rooms along x on one axis (z): side walls, cross walls with a door on the
#                               axis (as high as the taller neighbour), an optional ceiling and an interior marker a room
#   benches(...)                a debating chamber's tiered BENCHES, one side: rows stepping up and back as one stepped
#                               solid (a `screen` of the section run the bench's length), walkable row by row
import math

r4 = lambda v: round(v, 4)
Q = math.pi / 2
PERP_HEAD = {"profile": "pointed", "spread": 0.35}
DIRS = {"+x": 0.0, "-x": math.pi, "+z": -Q, "-z": Q}


def perp(lights=None, **kw):
    """a window's tracery: Perpendicular panels (`lights` mullions' worth; None: as many as its width takes)"""
    return {"style": "perpendicular", **({"lights": lights} if lights else {}), **kw}


def flight_to(x, z, d, width, base, top, run=0.3, rise=0.17, landing=0, **kw):
    """a straight `flight` whose foot's middle is at (x, z), climbing toward d ("+x" "-x" "+z" "-z") from `base` to `top`:
    its steps as near `rise` as divide the height (the engine checks 12-22 cm on 25 cm or more); `landing` > 0 a landing
    that long at its head, part of the flight. Returns the part; its length is round((top - base) / rise) * run (+ landing)."""
    yaw = DIRS[d]
    ox, oz = -width / 2 * math.sin(yaw), -width / 2 * math.cos(yaw)   # (the foot's middle in the flight's frame: local z = -width / 2)
    return {"type": "flight", "width": r4(width), "run": run, "rise": rise, "base": r4(base), "top": r4(top), "landing": landing,
            "at": [[r4(x - ox), 0, r4(z - oz), r4(yaw)]], **kw}


def flight_len(base, top, run=0.3, rise=0.17):
    return max(1, round((top - base) / rise)) * run


def _strip(pts, w):
    """an open polyline as a band w wide (the line its one edge, the band to its left as it runs): a closed outline"""
    left = []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        left.append([x - dy / L * w, y + dx / L * w])
    return [[r4(x), r4(y)] for x, y in pts + left[::-1]]


def _rect(x0, x1, y0, y1):
    return [[r4(x0), r4(y0)], [r4(x1), r4(y0)], [r4(x1), r4(y1)], [r4(x0), r4(y1)]]


def _mirror(poly):
    return [[r4(-x), y] for x, y in poly[::-1]]


def hammerbeam(add, name, places, *, S, Hw, Hr, t=0.45, beam=0.24, post_drop=5.5, arch_drop=7.5, collar=0.55, seg=8, about=None,
               cantilever=True):
    """HAMMERBEAM TRUSSES across a hall S wide between its walls' inner faces, the wall heads Hw over the floor and the
    roof's ridge (inside) Hr: places [[x, y, z, yaw], ...] -- the truss's middle on the hall's floor, its plane turned by
    yaw (local x across the hall, from -S/2 to S/2). beam: the hammer beams' reach as a share of S; post_drop: how far
    under the wall head the wall posts stand on their corbels; arch_drop: where the great arch ribs spring under it;
    collar: the collar's height between wall head and ridge (a share). The members are `screen`s t thick (their face on
    the truss's plane + t/2), one part a member and side. A truss is a frame tied in itself: its parts say `cantilever`
    (they bear on each other and on the walls at their ends, not under their middles)."""
    a = S / 2; Lh = beam * S; Hc = Hw + collar * (Hr - Hw); bw = 0.55
    pl = [[r4(p[0] + t / 2 * math.sin(p[3])), p[1], r4(p[2] + t / 2 * math.cos(p[3])), p[3]] for p in places]
    # the great arch: two-centred, springing at x = -a (+.25) at Hw - arch_drop, vertical there, its crown at the collar's foot
    A = a - 0.25; R = (Hc - 0.3) - (Hw - arch_drop); r = (A * A + R * R) / (2 * A)
    arch = [[-A + r - r * math.cos(th), Hw - arch_drop + r * math.sin(th)] for th in (k / seg * math.asin(R / r) for k in range(seg + 1))]
    arch[-1] = [0.0, Hc - 0.3]
    # the arch brace under the hammer beam: a quarter ellipse from the wall post's foot to the beam's end
    cx, cy, rx, ry = -a + Lh, Hw - post_drop, Lh - 0.5, post_drop - 0.6
    brace = [[cx - rx * math.cos(th), cy + ry * math.sin(th)] for th in (k / seg * Q for k in range(seg + 1))]
    left = {
        "wall posts": _rect(-a, -a + 0.5, Hw - post_drop - 0.5, Hw),
        "hammer beams": _rect(-a, -a + Lh, Hw - 0.6, Hw),
        "braces": _strip(brace, -0.3),
        "hammer posts": _rect(-a + Lh - 0.45, -a + Lh, Hw - 0.6, Hc),
        "arches": _strip(arch, 0.38),
        "rafters": [[r4(-a), r4(Hw - 0.1)], [0.0, r4(Hr - 0.25)], [0.0, r4(Hr - 0.95)], [r4(-a + 0.6), r4(Hw - 0.6)]],
    }
    names = []
    for m, poly in left.items():
        for sfx, P in ((" l", poly), (" r", _mirror(poly))):
            d = {"type": "screen", "outline": P, "t": t, "at": pl, "kind": "timber"}
            if cantilever: d["cantilever"] = True
            if about and not names: d["_about"] = about
            n = f"{name} {m}{sfx}"; add(n, d); names.append(n)
    for m, P in (("collars", _rect(-a + Lh - 0.45, a - Lh + 0.45, Hc - 0.5, Hc)), ("king struts", _rect(-0.18, 0.18, Hc, Hr - 0.9))):
        d = {"type": "screen", "outline": P, "t": t, "at": pl, "kind": "timber"}
        if cantilever: d["cantilever"] = True
        n = f"{name} {m}"; add(n, d); names.append(n)
    return names


def _disc(r, n, cx=0.0, cy=0.0, a0=0.0, a1=2 * math.pi, closed=True):
    k = n if closed else n + 1
    return [[r4(cx + r * math.sin(a0 + (a1 - a0) * i / n)), r4(cy + r * math.cos(a0 + (a1 - a0) * i / n))] for i in range(k)]


def clock_face(add, comp, name, faces, *, R, side, t=0.3, bezel=0.3, n=24, dial=None, about=None):
    """TOWER CLOCK FACES at `faces` ([x, y, z, yaw]: the dial's middle ON the wall's face, yaw turning +z out of it): the
    dial R in radius (components/clock-dial, its params `dial`), a square SURROUND `side` across, t proud of the wall, with a
    round opening R + bezel -- four corner spandrels (`<name> spandrels`, the gilded tracery of Big Ben's) -- and the
    BEZEL (`<name> bezels`), a ring from R to R + bezel round the dial, standing a little prouder. Returns the names."""
    h = side / 2; Ro = R + bezel
    out = lambda p, d: [r4(p[0] + d * math.sin(p[3])), p[1], r4(p[2] + d * math.cos(p[3])), p[3]]
    rot = lambda poly, k: [[r4(x * math.cos(k * Q) - y * math.sin(k * Q)), r4(x * math.sin(k * Q) + y * math.cos(k * Q))] for x, y in poly]
    quarter = [[0.0, r4(h)], [r4(h), r4(h)], [r4(h), 0.0], [r4(Ro), 0.0]] + _disc(Ro, n // 4, a0=Q, a1=0.0, closed=False)[1:-1] + [[0.0, r4(Ro)]]
    names = []
    for k in range(4):
        nm = f"{name} spandrels" if k == 0 else f"{name} spandrels {k + 1}"
        d = {"type": "screen", "outline": rot(quarter, k), "t": t, "at": [out(p, t) for p in faces]}
        if about and k == 0: d["_about"] = about
        add(nm, d); names.append(nm)
    for k in range(2):                                   # (the ring in two halves: an outline has no hole)
        a0 = k * math.pi
        half = _disc(Ro, n // 2, a0=a0, a1=a0 + math.pi, closed=False) + _disc(R - 0.02, n // 2, a0=a0 + math.pi, a1=a0, closed=False)
        nm = f"{name} bezels" if k == 0 else f"{name} bezels 2"
        add(nm, {"type": "screen", "outline": half, "t": r4(t + 0.12), "at": [out(p, t + 0.12) for p in faces],
                 **({"_about": "the moulded ring round each dial"} if k == 0 else {})}); names.append(nm)
    add(f"{name} dials", comp("components/clock-dial", {"R": R, "t": 0.12, **(dial or {})}, [out(p, 0.0) for p in faces],
                              _about="the dials (components/clock-dial)")); names.append(f"{name} dials")
    return names


def rooms(add, name, chain, *, y, axis, t=0.6, door=(2.4, 3.6), ceiling=True, ends=(True, True), floor=0.0, head=None):
    """AN ENFILADE along x: `chain` [{"name", "x0", "x1", "z0", "z1", "h"}, ...] in order of x, each room's walls standing on
    y; between two rooms one CROSS WALL (as high as the taller, across the wider) with a DOOR on the axis z (`door` (w, h)
    or the room's own "door"); the chain's two ends walled too where `ends` says (a door in them as well); the side walls
    between the cross walls' faces; a CEILING slab over each room ("ceil": False for one roofed otherwise) and an
    `interior` marker in it; floor > 0: a FLOOR that thick in each room, from y up (walked: the rooms' own, where the
    structure they stand on is a slab that is not walked as a whole -- `flatRoof`). Returns the names."""
    names = []
    head = head or PERP_HEAD
    def put(n, d):
        add(n, d); names.append(n)
    def cross(nm, x, z0, z1, h, dw, dh):
        spr = r4(dh - dw / 2 * math.sqrt(1 + 2 * head.get("spread", 1.0)))
        put(nm, {"type": "wall", "width": r4(z1 - z0 + t), "height": r4(h), "thickness": t,
                 "tiers": [{"openings": [{"at": r4(axis - (z0 + z1) / 2), "width": dw, "sill": 0, "springing": spr, "head": head, "glass": False}]}],
                 "at": [[r4(x - t / 2), r4(y), r4((z0 + z1) / 2), -Q]]})
    for i, rm in enumerate(chain):
        nm = f"{name} {rm['name']}"
        x0, x1, z0, z1, h = rm["x0"], rm["x1"], rm["z0"], rm["z1"], rm["h"]
        dw, dh = rm.get("door", door)
        if i == 0 and ends[0]: cross(f"{nm} end wall", x0, z0, z1, h, dw, dh)
        if i + 1 < len(chain):
            nx = chain[i + 1]
            ndw, ndh = nx.get("door", door)
            w = (z0, z1) if z1 - z0 >= nx["z1"] - nx["z0"] else (nx["z0"], nx["z1"])
            cross(f"{nm} cross wall", x1, w[0], w[1], max(h, nx["h"]), min(dw, ndw), min(dh, ndh))
        elif ends[1]: cross(f"{nm} end wall", x1, z0, z1, h, dw, dh)
        L = x1 - x0 - t
        put(f"{nm} side walls", {"type": "wall", "width": r4(L), "height": r4(h), "thickness": t, "tiers": [{"openings": rm.get("side_openings", [])}],
                                 "at": [[r4((x0 + x1) / 2), r4(y), r4(z1 + t), 0], [r4((x0 + x1) / 2), r4(y), r4(z0 - t + 0.0), math.pi]]}
            | ({"_about": rm["about"]} if rm.get("about") else {}))
        # (a wall stands behind its face: yaw 0 its face at z1 + t looking +z, its body z1..z1 + t; yaw pi its face at z0 - t, body z0 - t..z0)
        if floor:
            put(f"{nm} floor", {"type": "box", "width": r4(x1 - x0 + t), "length": r4(z1 - z0), "height": floor, "walked": True,
                                "at": [[r4((x0 + x1) / 2), r4(y), r4((z0 + z1) / 2), 0]]})
        if rm.get("ceil", ceiling):
            put(f"{nm} ceiling", {"type": "box", "width": r4(x1 - x0 + t), "length": r4(z1 - z0 + 2 * t), "height": 0.4,
                                  "at": [[r4((x0 + x1) / 2), r4(y + h), r4((z0 + z1) / 2), 0]]})
        put(f"{nm} air", {"type": "interior", "plan": {"rect": [r4(x1 - x0 - t), r4(z1 - z0)]}, "height": r4(h - 0.1),
                          "at": [[r4((x0 + x1) / 2), r4(y), r4((z0 + z1) / 2), 0]]})
    return names


def benches(add, name, *, x0, x1, z, side, y=0.0, rows=5, depth=0.95, seat=0.45, rise=0.33, about=None):
    """A DEBATING CHAMBER's BENCHES on one side of its floor: `rows` rows from the line z outward (`side` +1: toward +z, -1:
    toward -z), each `depth` deep and `rise` higher than the one before (the first `seat` over the floor y), running from x0
    to x1 -- one stepped solid, walkable from the floor up row by row. Returns the name."""
    sec = [[0.0, 0.0]]
    for k in range(rows):
        hk = seat + k * rise
        sec += [[r4(k * depth), r4(hk)], [r4((k + 1) * depth), r4(hk)]]
    sec += [[r4(rows * depth), 0.0]]
    # the section in the plane across the benches: local x outward from z (by side), the solid run along world x
    if side > 0:
        outline, yaw, x_at = sec, -Q, x0          # (yaw -Q: local x -> world +z, the thickness behind -> world +x)
    else:
        outline, yaw, x_at = _mirror(sec), -Q, x0
    d = {"type": "screen", "outline": outline, "t": r4(x1 - x0), "at": [[r4(x_at), r4(y), r4(z), yaw]]}
    if about: d["_about"] = about
    add(name, d)
    return name
