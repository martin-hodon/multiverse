#!/usr/bin/env python3
"""THE RED FORT, DELHI (2027-01-01): Shah Jahan's Lal Qila (1639-48, Ustad Ahmad Lahori and Ustad Hamid), as it stood in his
day: the walls with their bastions and moat, the Lahori and the Delhi Gate, the covered bazaar, the drum house, the hall of
public audience, the row of marble palaces along the river wall with the Stream of Paradise running through them.

    python3 code/tools/archgen/red_fort.py

THE PLAN is OpenStreetMap's ((c) OpenStreetMap contributors, ODbL 1.0) at its full size, turned so that the axis from the
Lahori Gate to the throne is z: +z the west, the town; -z the river; +x the south. SOURCED: the walls 18 m to the river, 33 to
the town, moat 23 m by 9 (the height to the town counts from the moat's bed); the hall of public audience 57 by 21 m.
ESTIMATED: all other heights, the arches' sizes, the palaces' rooms, the gates' inside. The bastions stand evenly along the
walls. NOT BUILT: the barracks of 1857 and after, the harem courts they replaced, Salimgarh across its bridge.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at, index_add, write_json
from monument import Site, box
from curtain import Works, Curtain, inset_world, area2
from eastern_domes import onion, cw
from mughal import CAR, RED
from rajput import chhatri, bangaldar
from stairs import flight_foot

Q = math.pi / 2; S = Site("red-fort", "Red Fort"); A = S.D.add; W = Works(S.D)
PT = {"profile": "pointed", "spread": .35}; CUSP = {"profile": "lobed", "lobes": 7, "over": .12}; FL = {"profile": "flat"}
o = lambda q, w, s, p, head=PT, glass=False: {"at": r4(q), "width": r4(w), "sill": r4(s), "springing": r4(p), "head": head, "glass": glass}
wall = lambda w, h, t, ops, places, **k: {"type": "wall", "width": r4(w), "height": r4(h), "thickness": r4(t), "tiers": [{"openings": ops}], "glass": False, "at": places, **k}
prism = lambda pts, h, y, **k: {"type": "prism", "plan": {"points": [[r4(a), r4(b)] for a, b in cw([tuple(p) for p in pts])]}, "height": r4(h), "railing": False, "at": [at(0, y, 0)], **k}
flow = lambda places, **data: {"type": "marker", "role": "flow", "at": places, "data": data}
rect = lambda x0, x1, z0, z1: [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
MARBLE, WHITE, GILT, WATER = [], [], [], []                       # (parts by what they are made of: the finish's lists)

# ================================================================ THE WALLS
H, TH, BED, LEVEL = 13.0, 4.0, -8.0, -3.6                          # the walk, the walls' thickness, the moat's bed, its water
TOWN = [[(24, 244), (26, 252), (322.7, 255.7), (401.4, 174.2), (400.4, 106)], [(403, 53), (405.4, -153.5), (329, -231.4), (320.6, -239), (150, -240.7)],
        [(-24, 244), (-26, 252), (-330.8, 245.5), (-412.4, 164.9), (-519.1, 118.7), (-531.6, 36.3), (-411.6, -155.2), (-330.4, -240.5)]]
RIVER = (-330.4, 150.0, -240.6)                                   # the river wall, as high as the palaces' terrace
RING = TOWN[0][1:] + TOWN[1] + [(x, z) for x, z in TOWN[2][:0:-1]]


def bastion(C, tw):
    """a solid half-round bastion, the walk running over it, a kiosk on top"""
    c, pts = tw["c"], tw["world"]
    W.add("tower", tw["name"], prism([(x - c[0], z - c[1]) for x, z in pts], H - BED + .02, 0, walked=True) | {"at": [at(c[0], BED, c[1])]}, role="red")
    p, t, n = tw["frame"]; out = lambda q: (q[0] - p[0]) * n[0] + (q[1] - p[1]) * n[1]
    ring = inset_world(pts, .3); k = max(range(len(ring)), key=lambda i: out(ring[i]) < C.T / 2 <= out(ring[(i + 1) % len(ring)]))
    arc = [q for q in ring[k + 1:] + ring[:k + 1] if out(q) >= C.T / 2]
    W.add("parapet", tw["name"] + " parapet", {"type": "bars", "w": .55, "h": 1.5, "caps": False, "paths": [[[r4(x), H + .75, r4(z)] for x, z in arc]]}, role="red")
    for a, b in zip(arc, arc[1:]):
        L = math.dist(a, b); yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0])
        W.group("roof", "bastion merlons", "bastion merlons", KANGURA, [(a[0] + b[0]) / 2, H + 1.48, (a[1] + b[1]) / 2, yaw], role="red")
    W.group("roof", "kiosks", "bastion kiosks", {"type": "component", "use": "components/chhatri", "params": {"r": 2.1, "floor": 0}}, [c[0] + n[0] * 1.2, H + .02, c[1] + n[1] * 1.2, 0], role="red")


KANGURA = {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "sections": [{"s": q, "u": 0, "v": 0, "a": a, "b": .24, "n": 2.6} for q, a in ((0, .55), (.55, .62), (1.05, .32), (1.4, .05))]}


def walls():
    for k, (line, nm) in enumerate(zip(TOWN, ("west", "south", "north"))):
        C = Curtain(W, f"{nm} wall", line, closed=False, inside="left" if k < 2 else "right", T=TH, H=H, sink=-BED, breast=1.5, merlon=1.35, step=1.95, crenel=.55, about="THE WALLS of red sandstone, 2.4 km round" if not k else None)
        L = C.line.L; n = round(L / 62)
        for i in range(n): C.tower(f"{nm} bastion {i + 1}", C.line.at(L * (i + .5) / n), R=6.6, kind="D", e=3.2, build=bastion)
        C.flights_auto(3, width=2.0)
    W.flush()
    x0, x1, z = RIVER
    A("river wall", box(x1 - x0, 2.6, TERR - BED, [at((x0 + x1) / 2, BED, z + 1.0)]), about="the river wall: the Yamuna ran at its foot then")
    grow = lambda P, d: [tuple(r4(v) for v in p) for p in inset_world(cw(P), -d)]
    shore, isle = grow(RING, 27), grow(RING, 1.0)
    def join(P, d):                                              # (the forework's outline in place of the gate's two corners)
        z = P[0][1]; x = 38 + d; return P[1:-1] + [(-x, z), (-x, 303 + d), (x, 303 + d), (x, z)]
    shore, isle = join(shore, 24), join(isle, 1.0); xs, zs = [p[0] for p in shore], [p[1] for p in shore]; cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    rel = lambda P: [[r4(x - cx), r4(z - cz)] for x, z in P]
    return {"pool": True, "hw": r4((max(xs) - min(xs)) / 2), "hd": r4((max(zs) - min(zs)) / 2), "w": 0, "depth": 7.0, "surface": LEVEL, "x": r4(cx), "z": r4(cz), "shore": rel(shore), "islands": [rel(isle)]}


# ================================================================ THE GATES
def gateblock(nm, x, z, yaw, w, d, h, aw, ah, rows=3, about=None, towers=0.0):
    """a gate: a block `w` by `d`, an arch `aw` wide and `ah` high right through, blind niches either side of it on both
    faces; `towers` the radius of the eight-sided ones at its ends, a kiosk on each"""
    P = lambda a, b, y=0, turn=0: at(x + a * math.cos(yaw) + b * math.sin(yaw), y, z - a * math.sin(yaw) + b * math.cos(yaw), yaw + turn)
    spr = ah - aw * .58; arch = lambda a: o(a, aw, 0, spr)
    A(nm, wall(w, h, d, [arch(0)], [P(0, d / 2)]), about=about)
    side = (w - aw) / 2 - 1.4; rh = (h - 1.4) / rows; m = 2 if side > 6 else 1; nw = min(side / m * .66, rh * .6)
    row = lambda k: [o(side / m * (i - (m - 1) / 2), nw, .6 + (0 if k else .5), rh * .86 + (0 if k else .5) - nw * .58) for i in range(m)]
    A(f"{nm} niches", {**wall(side, h - .9, .6, [], [P(s * (aw / 2 + .7 + side / 2), e * (d / 2 + .6), 0, 0 if e > 0 else math.pi) for s in (-1, 1) for e in (-1, 1)]), "tiers": [{**({"h": r4(rh + (0 if k else .5))} if k < rows - 1 else {}), "openings": row(k)} for k in range(rows)]})
    A(f"{nm} frame", wall(aw + 2.0, ah + 1.7, .9, [arch(0)], [P(0, e * (d / 2 + .9), 0, 0 if e > 0 else math.pi) for e in (-1, 1)]))
    n = int(w / 1.5); A(f"{nm} merlons", {**KANGURA, "at": [P((i + .5) * w / n - w / 2, e * (d / 2 - .3), h - .02) for i in range(n) for e in (-1, 1)]})
    if towers:
        A(f"{nm} towers", {"type": "prism", "plan": {"sides": 8, "radius": towers}, "height": r4(h + 1.5 - BED), "flatRoof": True, "at": [P(s * (w / 2 + towers * .55), e, BED, math.pi / 8) for s in (-1, 1) for e in (d / 2 - towers * .5,)]})
        chhatri(A_, f"{nm} tower kiosks", [P(s * (w / 2 + towers * .55), d / 2 - towers * .5, h + 1.48) for s in (-1, 1)], r=towers * .62, about="the towers' kiosks")
    return P


A_ = lambda n, d: A(n, d)


def gates():
    about = "THE LAHORI GATE, the way in from the town: three storeys between two half eight-sided towers, over the arch a row of seven marble kiosks between two slender turrets"
    for nm, x, z, yaw, ab in (("lahori gate", 0, 242.6, 0, about), ("delhi gate", 396.5, 79.8, Q, "THE DELHI GATE, its twin to the south, toward the great mosque")):
        P = gateblock(nm, x, z, yaw, 34.0 if x == 0 else 36.0, 20.0, 20.0, 7.3, 12.5, about=ab, towers=6.4)
        ks = [P(a, 7.6, 22.4) for a in (-7.5, -5, -2.5, 0, 2.5, 5, 7.5)]
        A(f"{nm} screen", wall(18.6, 2.5, 1.6, [o(a, 1.5, 0, 1.2) for a in (-7.5, -5, -2.5, 0, 2.5, 5, 7.5)], [P(0, 8.4, 20.0)]))
        chhatri(A_, f"{nm} kiosks", ks, r=.95); chhatri(A_, f"{nm} back kiosks", [P(a, -7.0, 20.0) for a in (-13.0, 13.0)], r=1.9)
        A(f"{nm} turrets", {"type": "column", "sides": 8, "radius": .75, "height": 7.0, "taper": .8, "at": [P(s * 9.9, 7.9, 20.0) for s in (-1, 1)]}); chhatri(A_, f"{nm} turret caps", [P(s * 9.9, 7.9, 27.0) for s in (-1, 1)], r=.62)
        MARBLE.extend([f"{nm} kiosks", f"{nm} turret caps"])
    # Aurangzeb's forework before the Lahori Gate, its own gate turned to the side; the bridge over the moat
    t, h = 3.0, 9.0
    for nm, a, b, c, d in (("front", -38, 38, 300, 303), ("south", 35, 38, 254.5, 300), ("north 1", -38, -35, 254.5, 269), ("north 2", -38, -35, 287, 300)):
        A(f"forework {nm}", box(b - a, d - c, h - BED, [at((a + b) / 2, BED, (c + d) / 2)], flatRoof=True), about="AURANGZEB'S FOREWORK (1658): 'you have veiled the bride', his father wrote from prison" if nm == "front" else None)
    L = [(-37.6, 302.6), (37.6, 302.6)], [(37.6, 302.6), (37.6, 254.5)], [(-37.6, 302.6), (-37.6, 287)], [(-37.6, 269), (-37.6, 254.5)]
    A("forework merlons", {**KANGURA, "at": [at(a[0] + (b[0] - a[0]) * (i + .5) / n, h - .02, a[1] + (b[1] - a[1]) * (i + .5) / n, 0 if a[1] == b[1] else Q) for a, b in L for n in [round(math.dist(a, b) / 1.5)] for i in range(n)]})
    A("forework turrets", {"type": "prism", "plan": {"sides": 8, "radius": 4.0}, "height": h + 2.4 - BED, "flatRoof": True, "at": [at(s * 37, BED, 302, math.pi / 8) for s in (-1, 1)]}); chhatri(A_, "forework kiosks", [at(s * 37, h + 2.38, 302) for s in (-1, 1)], r=2.5)
    gateblock("forework gate", -36.0, 278, -Q, 18.0, 8.0, 12.0, 5.2, 8.4, rows=2)
    chhatri(A_, "forework gate kiosks", [at(-36, 12.0, 278 + s * 7.3) for s in (-1, 1)], r=1.3)
    for nm, x, z, w, l in (("lahori bridge", -52.0, 278, 26, 9.0), ("delhi bridge", 418.0, 79.8, 26, 9.0)):
        A(nm, {**wall(w, .12 - BED, l, [o(a, 4.6, 0, 4.4) for a in (-8, 0, 8)], [at(x, BED, z + l / 2)]), "walked": True}, about="the bridge over the moat" if x < 0 else None)
        A(f"{nm} parapets", box(w, .5, 1.1, [at(x, .1, z + s * (l / 2 - .25)) for s in (-1, 1)]))


def bazaar():
    """the covered bazaar and the drum house on the way in"""
    x0, x1, z0, z1, n = 4.2, 14.0, 135.5, 230.5, 32; L = z1 - z0; zc = (z0 + z1) / 2; b = L / n
    for s, nm in ((1, "south"), (-1, "north")):
        A(f"bazaar {nm} shops", wall(L, 9.6, .9, [], [at(s * (x0 + (.9 if s > 0 else 0)), 0, zc, Q)]) | {"tiers": [{"h": 4.9, "openings": [o(-L / 2 + b * (i + .5), 2.0, .3, 2.4) for i in range(n)]}, {"openings": [o(-L / 2 + b * (i + .5), 1.7, .6, 2.6) for i in range(n)]}]},
          about="CHHATTA CHOWK, the covered bazaar: thirty-two arched shops a side, as many above them, silks and gold for the court" if s > 0 else None)
        A(f"bazaar {nm} cells", box(3.4, L, .28, [at(s * (x0 + 2.6), 0, zc)])); A(f"bazaar {nm} cell walls", box(3.4, .7, 4.6, [at(s * (x0 + 2.6), .0, z0 + b * i) for i in range(1, n)]))
        A(f"bazaar {nm} back", box(x1 - x0 - 4.3, L, 9.6, [at(s * (x0 + 4.3 + (x1 - x0 - 4.3) / 2), 0, zc)], flatRoof=True)); A(f"bazaar {nm} upper", box(3.4, L, 5.0, [at(s * (x0 + 2.6), 4.6, zc)], flatRoof=True))
    for k, (a, c) in enumerate(((z0, 176.0), (190.0, z1))):
        A(f"bazaar vault {k + 1}", {"type": "barrel", "width": 2 * x0 + .6, "length": r4(c - a), "springing": 9.0, "top": 15.4, "head": PT, "at": [at(0, 0, (a + c) / 2)]}, about="its vault, open to the sky in the middle" if not k else None)
    A("bazaar end arches", wall(28.0, 16.4, 1.2, [o(0, 7.3, 0, 7.6)], [at(0, 0, z1 + 1.2), at(0, 0, z0)]))
    P = gateblock("drum house", 0, 20.8, 0, 30.2, 15.0, 16.0, 4.9, 8.8, about="NAUBAT KHANA, the drum house: here all but princes got down from their elephants; music five times a day")
    chhatri(A_, "drum house kiosks", [P(s * 11.5, 0, 16.0) for s in (-1, 1)], r=2.6, about="its two kiosks")
    A("drum house eaves", box(32.0, 16.8, .22, [at(0, 15.2, 20.8)]))


# ================================================================ THE HALLS
TERR = 1.2                                                        # the palaces' terrace over the ground


def hall(nm, x, z, w, d, nx, nz, y, arch, top, *, pier=.9, double=False, rear=None, sides="arch", kiosks=0.0, head=CUSP, para=1.3, about=None, steps=(), balcony=False):
    """a Mughal arcaded hall `w` by `d` of `nx` by `nz` bays on its plinth: piers (or columns, `double` ones on the outer
    edge), cusped arches from `arch` up, a deep eave at `top`, the parapet, kiosks on the corners; `rear` "wall": the
    river side closed with lattice windows, `sides` "wall" the ends too; `balcony` its middle window a door"""
    P = lambda a, b, h=0, yaw=0: at(x + a, y + h, z + b, yaw); bx, bz, t = w / nx, d / nz, pier * .8
    A(f"{nm} plinth", box(w + 2.4, d + 2.4, y, [at(x, 0, z)], walked=True), about=about)
    xs, zs = [-w / 2 + pier / 2 + i * (w - pier) / nx for i in range(nx + 1)], [-d / 2 + pier / 2 + j * (d - pier) / nz for j in range(nz + 1)]
    closed = lambda i, j: (rear and j == 0) or (sides == "wall" and i in (0, nx))
    spots = [(a, b) for i, a in enumerate(xs) for j, b in enumerate(zs) if not closed(i, j)]
    if double: A(f"{nm} columns", {"type": "column", "radius": pier * .3, "height": r4(arch - .35), "sides": 12, "taper": .92, "at": [P(a + e * pier * .36, b) for a, b in spots for e in (-1, 1)]})
    else: A(f"{nm} piers", box(pier, pier, arch - .3, [P(a, b) for a, b in spots]))
    A(f"{nm} capitals", box(pier * 1.3, pier * 1.15, .36, [P(a, b, arch - .36) for a, b in spots]))
    bay = (w - pier) / nx; cross = (d - pier) / nz; rise = lambda g: (lambda g: o(0, g, 0, max(.02, top - arch - .3 - g * .6), head))(min(g, (top - arch - .35) / .6))
    row = [rise(bay - pier * 1.15) | {"at": r4(bay * (i - (nx - 1) / 2))} for i in range(nx)]
    A(f"{nm} arches", wall(w, top - arch, t, row, [P(0, b + t / 2, arch) for j, b in enumerate(zs) if not (rear and j == 0)]))
    if sides == "arch":
        across = [rise(cross - pier * 1.15) | {"at": r4(cross * (j - (nz - 1) / 2))} for j in range(nz)]
        for j in range(nz): A(f"{nm} cross arches {j + 1}", wall(cross - t, top - arch, t, [across[j] | {"at": 0}], [P(a + t / 2, (zs[j] + zs[j + 1]) / 2, arch, Q) for a in xs]))
    win = lambda i, g: o(i, min(1.9, g * .5), .8, 2.6, PT, True)
    if rear: A(f"{nm} river wall", wall(w, top, pier, [o(0, 1.9, 0, 2.6) if balcony and 2 * i == nx - 1 else win(bay * (i - (nx - 1) / 2), bay) for i in range(nx)], [P(0, zs[0] + pier / 2)], glass=True))
    if sides == "wall":
        l = d - (pier if rear else 0); ops = [win(l / nz * (j - (nz - 1) / 2), l / nz) for j in range(nz)]; m = (len(ops) - 1) // 2; ops[m] = o(ops[m]["at"], 1.9, 0, 2.6)
        A(f"{nm} ends", wall(l, top, pier, ops, [P(a + pier / 2, (pier / 2 if rear else 0), 0, Q) for a in (xs[0], xs[-1])], glass=True))
    A(f"{nm} eave", box(w + 3.2, d + 3.2, .24, [P(0, 0, top - .02)], flatRoof=True)); A(f"{nm} parapet", box(w + .3, d + .3, para, [P(0, 0, top + .2)], flatRoof=True))
    if kiosks: chhatri(A_, f"{nm} kiosks", [P(s * (w / 2 - kiosks), e * (d / 2 - kiosks), top + para + .18) for s in (-1, 1) for e in ((-1, 1) if rear != "one" else (1,))], r=kiosks)
    for a, b, way, sw in steps:
        fx, fz, yaw = flight_foot((x + a + way[0] * -4 * .34, z + b + way[1] * -4 * .34), way, sw)
        A(f"{nm} steps {len([p for p in S.D.parts if p.startswith(nm + ' steps')]) + 1}", {"type": "flight", "run": .34, "width": sw, "base": TERR if y > TERR + .2 and z < -200 else 0, "top": y, "steps": 4, "landing": 0, "railing": False, "at": [at(fx, 0, fz, yaw)]})
    return P


def audience():
    """the hall of public audience, its throne"""
    y, x, z = .68, 0, -114.5; d = 21.4
    hall("public audience", x, z, 56.8, d, 9, 3, y, 4.9, 9.4, pier=1.1, double=True, rear="one", kiosks=1.9, steps=[(0, d / 2 + 1.2, (0, -1), 12.0), (-29.6, 2, (1, 0), 6.0), (29.6, 2, (-1, 0), 6.0)],
         about="DIWAN-I-AM, the hall of public audience, 57 by 21 m: red sandstone once plastered white and gilt, nine arches wide, three deep, open on three sides")
    zb = z - d / 2 + 1.1; A("throne dais", box(6.4, 3.4, 2.3, [at(x, y, zb + 1.7)]), about="THE THRONE of white marble, high above the crowd"); A("throne wall", box(7.6, .2, 7.2, [at(x, y, zb + .1)]))
    A("throne columns", {"type": "column", "radius": .13, "height": 2.5, "sides": 12, "at": [at(x + a, y + 2.3, zb + b) for a in (-1.5, 1.5) for b in (.75, 2.75)]}); A("throne canopy", {**bangaldar(3.9, 2.9, 1.25), "at": [at(x, y + 4.8, zb + 1.75)]}, about="its canopy, curved like a hut of Bengal")
    A("throne slab", box(3.6, 2.6, .12, [at(x, y + 4.72, zb + 1.75)])); A("vizier's seat", box(2.1, 1.1, .7, [at(x, y, zb + 4.6)]), about="the marble bench the vizier stood on to hand up petitions")
    MARBLE.extend(["throne dais", "throne columns", "throne canopy", "throne slab", "vizier's seat"])


def palaces():
    """the terrace along the river, the palaces on it, the stream through them"""
    x0, x1, zr = RIVER; z0 = zr + 2.3; zf = -203.0
    A("river terrace", box(x1 - x0, zf - z0, TERR, [at((x0 + x1) / 2, 0, (zf + z0) / 2)], walked=True), about="the terrace the palaces stand on, over the river")
    for i, x in enumerate((-310, -190, -120, -50, 0, 60, 126)):
        fx, fz, yaw = flight_foot((x, zf + 7 * .34), (0, -1), 9.0); A(f"terrace steps {i + 1}", {"type": "flight", "run": .34, "width": 9.0, "base": 0, "top": TERR, "steps": 7, "landing": 0, "railing": False, "at": [at(fx, 0, fz, yaw)]})
    A("river parapet", box(x1 - x0, .4, .95, [at((x0 + x1) / 2, TERR, zr - .05)]))
    y, zc = TERR + .6, -227.0
    front = lambda d: [(0, d / 2 + 1.2, (0, -1), 9.0)]
    hall("private audience", -89.5, zc, 27.4, 20.4, 5, 3, y, 3.3, 6.6, pier=1.15, rear="wall", kiosks=1.9, steps=front(20.4), about="DIWAN-I-KHAS, the hall of private audience, 90 by 67 feet, all white marble, flowers of inlaid stone on its piers: 'If there is a paradise on earth, it is this, it is this, it is this'")
    A("peacock throne dais", box(3.2, 2.4, .75, [at(-89.5, y, zc - 5.0)]), about="the marble stand of the Peacock Throne, which Nadir Shah carried off in 1739")
    hall("rang mahal", -1.8, zc, 46.8, 21.1, 5, 3, y, 3.6, 8.3, pier=1.3, rear="wall", sides="wall", kiosks=2.0, steps=front(21.1), about="RANG MAHAL, the painted palace of the women, 153 by 69 feet, the stream running into a marble lotus in its floor")
    hall("mumtaz mahal", 126.4, zc, 29.0, 22.0, 5, 3, y, 3.6, 6.8, pier=1.2, rear="wall", sides="wall", steps=front(22.0), about="MUMTAZ MAHAL, the last of the women's palaces to the south")
    hall("khas mahal", -51.8, zc, 19.4, 20.4, 3, 3, y, 3.4, 6.4, pier=1.1, rear="wall", sides="wall", kiosks=1.3, steps=front(20.4), balcony=True, about="KHAS MAHAL, the emperor's own rooms: where he prayed, slept and sat")
    hall("shahi burj", -313.5, zc, 13.4, 16.0, 3, 2, y, 3.2, 5.8, pier=.9, rear="wall", steps=front(16.0), about="SHAHI BURJ, the emperor's tower at the north corner, where the Stream of Paradise began")
    # Muthamman Burj, the eight-sided balcony over the river where the emperor showed himself at sunrise
    bx, bz = -51.8, zr - .6; A("showing tower", {"type": "prism", "plan": {"sides": 8, "radius": 4.6}, "height": r4(y - BED), "walked": True, "railing": False, "at": [at(bx, BED, bz)]}, about="MUTHAMMAN BURJ: from its balcony the emperor showed himself to the people every morning")
    A("showing tower room", {"type": "enclosure", "plan": {"sides": 8, "radius": 4.5}, "thickness": .6, "height": 5.4, "openings": [o(0, 1.9, .5, 3.0, CUSP)], "glass": False, "faces": {"7": [o(0, 1.9, 0, 3.0, CUSP)]}, "at": [at(bx, y, bz)]}); A("showing tower eave", {"type": "prism", "plan": {"sides": 8, "radius": 5.6}, "height": .25, "flatRoof": True, "at": [at(bx, y + 5.38, bz)]}); onion(A, "showing tower dome", 3.9, y + 5.6, 4.6, x=bx, z=bz)
    # the baths: closed, three low domes
    hx, hw, hd = -126.0, 20.6, 24.0; A("baths", {"type": "enclosure", "plan": {"rect": [hw, hd]}, "thickness": 1.0, "height": 6.4, "interior": True, "openings": [], "faces": {"0": [o(0, 1.9, 0, 2.6), *(o(s * 6, 1.7, .8, 2.6, PT, True) for s in (-1, 1))], "2": [o(s * 5, 1.7, .8, 2.6, PT, True) for s in (-1, 0, 1)]}, "at": [at(hx, TERR, zc - .5)]}, about="HAMMAM, the baths: three rooms under domes, floors and basins inlaid with flowers, one basin of rose water")
    A("baths cross walls", wall(hw - 2, 6.3, .8, [o(0, 1.9, 0, 2.6)], [at(hx, TERR, zc - .5 + b) for b in (-3.4, 4.2)])); A("baths roof", box(hw + 1.6, hd + 1.6, .4, [at(hx, TERR + 6.38, zc - .5)], flatRoof=True)); onion(A, "baths domes", 2.6, TERR + 6.76, 2.0, places=[(hx, zc - .5 + b) for b in (-7.6, .4, 7.9)], bulge=1.02)
    A("baths basins", {"type": "enclosure", "plan": {"rect": [3.0, 3.0]}, "thickness": .35, "height": .5, "openings": [], "glass": False, "interior": False, "at": [at(hx, TERR, zc - .5 + b) for b in (-7.6, 8.2)]}); A("baths water", box(2.4, 2.4, .36, [at(hx, TERR, zc - .5 + b) for b in (-7.6, 8.2)]))
    # the Stream of Paradise: a shallow marble channel from the emperor's tower to the painted palace
    runs, yc = [(-306.6, -138.0, TERR), (-115.5, -105.0, TERR), (-103.0, -76.0, y), (-74.0, -63.0, TERR), (-61.3, -42.3, y), (-40.5, -27.0, TERR), (-25.0, -4.2, y)], zc + 1.2
    A("stream bed", {"type": "bars", "w": 2.6, "h": .06, "lines": [[a, r4(h + .01), yc, b, r4(h + .01), yc] for a, b, h in runs]}, about="NAHR-I-BIHISHT, the Stream of Paradise, water brought from the Yamuna sixty miles up"); A("stream", {"type": "bars", "w": 1.9, "h": .06, "lines": [[a, r4(h + .025), yc, b, r4(h + .025), yc] for a, b, h in runs]})
    A("lotus basin", {"type": "column", "radius": 2.3, "height": .12, "sides": 24, "at": [at(-1.8, y, yc)]}, about="the marble lotus"); A("lotus water", {"type": "column", "radius": 1.8, "height": .14, "sides": 24, "at": [at(-1.8, y, yc)]}); A("lotus jet", flow([at(-1.8, y + .14, yc)], kind="spray", h=.9, r=.05, n=8, spread=.5))
    WATER.extend(["stream", "lotus water", "baths water"])
    MARBLE.extend([p for p in S.D.parts if p.startswith(("private audience", "khas mahal", "showing tower", "shahi burj", "baths")) and p != "showing tower"] + ["peacock throne dais", "stream bed", "lotus basin", "river parapet"])
    WHITE.extend([p for p in S.D.parts if p.startswith(("rang mahal", "mumtaz mahal"))])


def pearl_mosque():
    """Moti Masjid: Aurangzeb's little mosque, white marble within walls of red"""
    x, z, w, d, h = -128.6, -182.0, 15.0, 20.0, 6.6; t = .9
    A("pearl mosque walls", {"type": "enclosure", "plan": {"rect": [w, d]}, "thickness": t, "height": h, "openings": [], "glass": False, "faces": {"1": [o(-5.5, 1.8, .6, 2.6)]}, "at": [at(x, 0, z, 0)]}, about="MOTI MASJID, the pearl mosque (1659): its walls stand with the fort's axis, what is inside is turned to Mecca")
    A("pearl mosque court", box(w - 2 * t, d - 2 * t, .6, [at(x, 0, z)], walked=True)); fx, fz, yaw = flight_foot((x + w / 2 + 3 * .34, z + 5.5), (-1, 0), 3.0); A("pearl mosque steps", {"type": "flight", "run": .34, "width": 3.0, "base": 0, "top": .6, "steps": 4, "landing": 0, "railing": False, "at": [at(fx + .34, 0, fz, yaw)]})
    zi = z + d / 2 - t; A("pearl mosque front", wall(w - 2 * t, 5.6, .8, [o(a, 2.9, 0, 2.7, CUSP) for a in (-4.3, 0, 4.3)], [at(x, .6, zi - 7.2, math.pi)])); A("pearl mosque arches", wall(w - 2 * t, 5.6, .7, [o(a, 2.9, 0, 2.7, CUSP) for a in (-4.3, 0, 4.3)], [at(x, .6, zi - 3.6, math.pi)]))
    A("pearl mosque roof", box(w - 2 * t, 8.8, .5, [at(x, 6.18, zi - 4.0)], flatRoof=True)); A("pearl mosque mihrab", wall(3.0, 4.6, .3, [o(0, 1.5, 0, 2.2)], [at(x, .6, zi - .3, math.pi)])); onion(A, "pearl mosque domes", 1.75, 6.66, 3.4, bulge=1.16, places=[(x + a, zi - 4.0) for a in (-4.3, 4.3)]); onion(A, "pearl mosque great dome", 2.3, 6.66, 4.4, bulge=1.16, x=x, z=zi - 4.0)
    chhatri(A_, "pearl mosque turrets", [at(x + s * (w / 2 - .5), h, z + e * (d / 2 - .5)) for s in (-1, 1) for e in (-1, 1)], r=.55)
    MARBLE.extend([p for p in S.D.parts if p.startswith("pearl mosque") and p not in ("pearl mosque walls", "pearl mosque steps")])


def garden():
    """Hayat Bakhsh, the life-giving garden: a pool with its red pavilion, channels, two marble pavilions facing"""
    cx, cz, hx, hz = -229.0, -127.0, 82.0, 66.0; e = 24.0
    lanes = [(cx, (cz + s * (e + hz) / 2), 10.0, hz - e) for s in (-1, 1)] + [(cx + s * (e + hx) / 2, cz, hx - e, 10.0) for s in (-1, 1)]
    A("garden walks", {"type": "prism", "plan": {"points": [[r4(a), r4(b)] for a, b in cw(rect(cx - hx, cx + hx, cz - hz, cz + hz))]}, "height": .1, "walked": True, "railing": False, "at": [at(0, 0, 0)]}, about="HAYAT BAKHSH, the life-giving garden")
    A("garden beds", box(hx - 11.0, hz - 11.0, .18, [at(cx + s * (hx / 2 + 3.0), 0, cz + q * (hz / 2 + 3.0)) for s in (-1, 1) for q in (-1, 1)]))
    A("garden channels", {"type": "bars", "w": 2.4, "h": .1, "lines": [[a, .1, b, c, .1, d] for a, b, c, d in ((cx, cz - hz, cx, cz - e), (cx, cz + e, cx, cz + hz), (cx - hx + 10, cz, cx - e, cz), (cx + e, cz, cx + hx - 10, cz))]})
    A("garden tank", {"type": "enclosure", "plan": {"rect": [2 * e, 2 * e]}, "thickness": .7, "height": .6, "openings": [], "glass": False, "interior": False, "at": [at(cx, 0, cz)]}); A("garden water", flow([at(cx, .45, cz)], kind="sheet", r=23.3, h=23.3, run=[0, 0]))
    hall("zafar mahal", cx, cz, 14.0, 13.0, 3, 3, .9, 3.0, 5.4, pier=.9, para=.9, about="ZAFAR MAHAL, red in the middle of its pool, the last emperor's (1842)")
    A("zafar causeway", box(3.0, e - 7.0 - .6, .6, [at(cx, .0, cz + (e + 7.2) / 2 + .2)], walked=True), about="(the bridge to it is gone; here it stands)"); fx, fz, yaw = flight_foot((cx, cz + e + 3 * .34 + .3), (0, -1), 3.0); A("zafar steps", {"type": "flight", "run": .34, "width": 3.0, "base": 0, "top": .6, "steps": 4, "landing": 0, "railing": False, "at": [at(fx, 0, fz, yaw)]})
    for nm, x in (("sawan", cx + hx - 4.5), ("bhadon", cx - hx + 4.5)): hall(nm, x, cz, 10.4, 15.0, 2, 3, .5, 2.9, 5.0, pier=.8, para=.8, kiosks=.8, about="SAWAN and BHADON, the two months of the rains: marble pavilions, water falling before lamps in their niches" if nm == "sawan" else None)
    A("garden trees", {"type": "marker", "role": "plant", "at": [at(cx + s * a, .18, cz + q * b) for s in (-1, 1) for q in (-1, 1) for a in (16, 32, 48, 64) for b in (16, 34, 52) if max(a, b) > e + 4], "data": {"kind": "tree", "species": "cypress", "height": 8}})
    WATER.append("garden channels"); MARBLE.extend([p for p in S.D.parts if p.startswith(("sawan", "bhadon"))])


if __name__ == "__main__":
    ground = [(24, 250), RING[0], *TOWN[0][2:], *TOWN[1], (150, -238.4), (-330.4, -238.4), *TOWN[2][-2:1:-1], (-26, 252), (-34.9, 252), (-34.9, 300), (34.9, 300), (34.9, 252)]
    A("ground", prism(ground, .3, -.3, walked=True), about="the fort's ground")
    A("great way", {"type": "bars", "w": 7.0, "h": .12, "caps": True, "walked": True, "lines": [[0, 0, -102, 0, 0, 298]]}, about="the way from the gate to the throne")
    moat = walls(); gates(); bazaar(); audience(); palaces(); pearl_mosque(); garden()
    S.write("THE RED FORT, DELHI, Lal Qila (Shah Jahan, 1639-48; architects Ustad Ahmad Lahori and Ustad Hamid): the walls of red sandstone with their bastions and the moat, the Lahori Gate behind Aurangzeb's forework, the covered bazaar, the drum house, the hall of public audience with the emperor's marble throne, and along the river wall the white palaces: the hall of private audience, the emperor's rooms with their balcony over the river, the painted palace, the baths, a stream running through them all; the pearl mosque, the life-giving garden. +z the west, the town; the river at the back. Plan at full size, (c) OpenStreetMap contributors, ODbL 1.0. Published: the walls 18 m to the river and 33 to the town from the moat's bed, the moat 23 m wide, the hall of public audience 57 by 21 m. Estimated: the other heights, the arches, the rooms, where the bastions stand. Not built: the later barracks, the courts they replaced, Salimgarh.",
            [{"parts": WATER, "color": "#5f8c8a", "accent": "#4a7472", "pat": "plain"}, {"parts": ["ground", "garden beds"], "pattern": "materials/grass", "palette": "andes-slope"},
             {"parts": ["throne wall"], "pattern": "panels/pietra dura", "palette": "mughal"}, {"parts": ["river terrace", "garden walks"], "surface": "floor", "pattern": "floors/flagstones", "palette": RED}, {"parts": [n for n in S.D.parts if n.endswith("niches")], "pattern": "stone/ashlar fine", "palette": ["#b56a52", "#a65c45", "#c27a61", "#8a4633"]},
             {"parts": ["kind:glass"], "pattern": "panels/jali", "palette": ["#efeae0", "#4a443c", "#e2dccf", "#f6f2ea"]}, {"parts": MARBLE, **CAR, "_about": "white marble"}, {"parts": WHITE, "pattern": "stone/plaster", "palette": "plaster-white", "_about": "polished white plaster"},
             {"parts": ["bastion kiosks/dome", "drum house kiosks/dome", "public audience kiosks/dome", "lahori gate tower kiosks/dome", "delhi gate tower kiosks/dome", "forework kiosks/dome"], **CAR},
             {"side": "in", "surface": "floor", "pattern": "floors/flagstones", "palette": RED}, {"pattern": "stone/ashlar fine", "palette": RED, "_about": "red sandstone"}],
            {"color": RED[0], "accent": RED[3], "pat": "ashlar"}, era="Mughal", region="Delhi, India", site={"moat": moat, "glazed": True})
    write_json("assets/doors/red-fort.json", {"name": "Red Fort: doors", "building": "red-fort", "doors": [
        {"_about": "the two great gates and the forework's, the drum house's", "part": ["lahori gate", "delhi gate", "forework gate"], "style": "mughal", "leafH": 7.0, "open": 1.45}]})
    index_add(("Doors", "doors/red-fort"))
    print(len(S.D.parts), "parts")
