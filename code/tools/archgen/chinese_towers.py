#!/usr/bin/env python3
"""TWO TOWERS OF CHINA: the Iron Pagoda of Kaifeng (iron-pagoda.json) and the Yellow Crane Tower of Wuhan (yellow-crane-tower.json).

The Iron Pagoda. MEASURED (published): eight sides, thirteen storeys, 55.88 m; 4.16 m a side at the foot; one true window a storey, the others blind; a stair winding up inside the
brick; 104 bells. ESTIMATED: how the storeys draw in (to 2.5 m a side) and their heights, the eaves' reach, the brackets' number. CHANGED: the stair is wider and its steps lower
(.19 m; on site 168 steps of .28) so that it can be walked. NOT BUILT: the foot of the tower and its pool, which lie under the silt of the Yellow River.
The Yellow Crane Tower, as rebuilt in 1981-85. MEASURED (published): 51.4 m high, five storeys, 30 m wide at the foot and 18 m at the top, sixty upturned corners (twelve an eave: a square
with a bay standing out of each side), 72 columns, yellow tiles; the two bronze cranes 5.1 m high; the white stupa of 1343, 9.36 m. ESTIMATED: the storeys' heights, the bays' measures, the stairs, the terrace.

    eaves(contour, prof, lift)      an eave or a skirt roof round any plan, its corners swept up; contour: corners() below
    python3 code/tools/archgen/chinese_towers.py [iron|crane]
"""
import math, sys
from castlekit import Keep, way
from kit import Doc, op, r4, FLAT, at
from meshkit import Mesh
from paintkit import add_patterns, R
from stairs import switchback

PI, Q = math.pi, math.pi / 2


# ------------------------------------------------------------------------------------------------ roofs round a plan
def corners(P, reach=3.0, n=4):
    """the contour of a plan (its corners in order, outside on the left going round): e -> its points moved e out, each with its share of a corner's lift (1 at a corner that stands
    out, falling to 0 `reach` along the eave, 0 at one that goes in)"""
    N = len(P); U = []
    for i in range(N):
        (ax, az), (bx, bz) = P[i], P[(i + 1) % N]; L = math.hypot(bx - ax, bz - az); U.append(((bx - ax) / L, (bz - az) / L, L))
    sg = 1 if sum(P[i][0] * P[(i + 1) % N][1] - P[(i + 1) % N][0] * P[i][1] for i in range(N)) > 0 else -1
    nrm = [(u[1] * sg, -u[0] * sg) for u in U]; mit, out = [], []
    for i in range(N):
        a, b = nrm[i - 1], nrm[i]; k = 1 + a[0] * b[0] + a[1] * b[1]; mit.append(((a[0] + b[0]) / k, (a[1] + b[1]) / k))
        out.append((U[i - 1][0] * U[i][1] - U[i - 1][1] * U[i][0]) * sg > 0)

    def contour(e):
        Z = [(p[0] + m[0] * e, p[1] + m[1] * e) for p, m in zip(P, mit)]; pts = []
        for i in range(N):
            a, b = Z[i], Z[(i + 1) % N]; L = math.dist(a, b); r = min(reach, L / 2) / L; oa, ob = out[i], out[(i + 1) % N]
            for t in [r * k / n for k in range(n)] + [.5] + [1 - r * k / n for k in range(n - 1, 0, -1)]:
                da, db = t * L, (1 - t) * L; w = max((1 - da / reach) if oa else 0, (1 - db / reach) if ob else 0, 0)
                pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, w * w))
        return pts
    return contour


def eaves(contour, prof, lift, e0=0.0):
    """a closed roof skin round a contour: prof [(e, y), ...] a loop, the corners lifted by `lift` at the outermost e, dying away to e0"""
    top = max(e for e, _ in prof); f = lambda e: max(0.0, (e - e0) / (top - e0)) ** 1.5 if lift else 0
    return Mesh().rings([[(x, y + lift * w * f(e), z) for x, z, w in contour(e)] for e, y in prof], loop=True)


def skirt(out, y, back, top, t=.16, steps=4, sag=.35):
    """a skirt roof's loop: from its eave (out, y) in and up to (back, top), hollow by `sag` of its rise, t thick"""
    S = [(out + (back - out) * k / steps, y + (top - y) * ((1 - sag) * k / steps + sag * (k / steps) ** 2)) for k in range(steps + 1)]
    return S + [(e, v - t) for e, v in S[::-1]]


def sides(P):
    """each side of a plan: (its middle, length, the yaw that faces out, along); outside on the right going round as the plan's own order asks"""
    N = len(P); sg = 1 if sum(P[i][0] * P[(i + 1) % N][1] - P[(i + 1) % N][0] * P[i][1] for i in range(N)) > 0 else -1; out = []
    for i in range(N):
        a, b = P[i], P[(i + 1) % N]; L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (e[1] * sg, -e[0] * sg)
        out.append((((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), L, math.atan2(n[0], n[1]), e, n))
    return out


def along(P, y, every, out=0.0, end=0.0, yaw=True, skip=lambda x, z: False):
    """places along every side of a plan, `every` apart, `end` clear of its corners (0: on them, each once), facing out"""
    pl = []
    for c, L, w, e, n in sides(P):
        m = max(1, round((L - 2 * end) / every))
        for k in range(m + 1 if end else m):
            s = -L / 2 + end + (L - 2 * end) * k / m; x, z = c[0] + e[0] * s + n[0] * out, c[1] + e[1] * s + n[1] * out
            if not skip(x, z): pl.append([r4(x), r4(y), r4(z), r4(w if yaw else 0)])
    return pl


def bracket(h, d):
    """a bracket set (dougong) in small: the cap block, an arm out, an arm along, the blocks that take the beam; its back on the wall at z 0"""
    return (Mesh().box(0, d * .2, .36 * h, d * .45, 0, .24 * h, 1.3).box(0, d * .38, .2 * h, d * .76, .24 * h, .46 * h).box(0, d * .3, .95 * h, .2 * h, .42 * h, .6 * h)
            .box(0, d * .5, .2 * h, d, .6 * h, .8 * h).box(0, d * .86, .95 * h, .2 * h, .78 * h, h))


def balustrade(K, name, lines, y, h=1.0, every=2.0, about=None, role="marble", panel="panel"):
    """posts with knobs and carved slabs between them along open lines [(a, b), ...]"""
    posts, slabs = {}, {}
    for a, b in lines:
        L = math.dist(a, b); m = max(1, round(L / every)); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); w = math.atan2(-e[1], e[0]); s = L / m
        for k in range(m + 1): p = (r4(a[0] + e[0] * s * k), r4(a[1] + e[1] * s * k)); posts.setdefault(p, [*p[:1], r4(y), p[1], r4(w)])
        slabs.setdefault(r4(s - .2), []).extend([r4(a[0] + e[0] * s * (k + .5)), r4(y), r4(a[1] + e[1] * s * (k + .5)), r4(w)] for k in range(m))
    M = Mesh().box(0, 0, .22, .22, 0, h * 1.05).lathe([(.07, h * 1.05), (.13, h * 1.12), (.13, h * 1.25), (.05, h * 1.36)], 8)
    K.add(f"{name} posts", M.part(at=list(posts.values())), about, role)
    for j, (l, at_) in enumerate(sorted(slabs.items())): K.add(f"{name} slabs" + (f" {j + 1}" if j else ""), {"type": "box", "width": l, "length": .12, "height": r4(h * .9), "at": at_}, None, panel)


# ------------------------------------------------------------------------------------------------ the Iron Pagoda
def octagon(r):
    """eight corners, a side facing each of the winds; r to a corner"""
    return [(r * math.sin(PI / 8 + k * PI / 4), r * math.cos(PI / 8 + k * PI / 4)) for k in range(8)]


def iron():
    K = Keep(Doc()); A = K.add; c8 = math.cos(PI / 8); BR, GL, RF = "brick", "trim", "tiles"
    ap = lambda k: 5.02 - 2.0 * k / 12                                              # a storey's half width, face to face
    Y0, WELL = .75, 1.62; P = [4.9] + [4.25 - .085 * k for k in range(1, 13)]; Y = [Y0]
    for p in P: Y.append(Y[-1] + p)
    plan = lambda a: {"sides": 8, "radius": r4(a / c8)}
    for k, (a, y0, y1) in enumerate(((8.6, 0, .375), (7.9, .375, .75))): K.mass(f"terrace step {k + 1}", octagon(a / c8), y0, y1, "the terrace laid round its foot, which the river has buried" if not k else None, role="paving", walked=True, railing=False)
    lights, blinds, cols, sets, bells, teeth = [], [], [], {}, [], []
    for k in range(13):
        a, y, p = ap(k), Y[k], P[k]; R_ = octagon(a / c8); top = k == 12; wl = p - 1.25
        # (f eighths of a turn from +z toward +x; an eight-sided plan's face f - 1 looks that way)
        lit = 4 if k == 0 else (4, 0, 6, 2)[k % 4]
        face = {str(f): [] for f in range(8)}
        face[str((lit - 1) % 8)] = [op(0, 1.1, 0, 2.0, {"profile": "trigonal", "rise": .45}, glass=False) if k == 0 else op(0, .62, .95 if not top else 1.0, 1.75, {"profile": "trigonal", "rise": .3}, glass=False)]
        if top: face = {str(f): [op(0, .62, 1.0, 1.75, {"profile": "trigonal", "rise": .3}, glass=False)] if f % 2 else [] for f in range(8)}
        A(f"storey {k + 1}", {"type": "enclosure", "plan": plan(a), "thickness": r4(a - (2.35 if top else WELL)), "height": r4(p), "glass": False, "interior": True, "openings": [], "faces": face, "at": [[0, r4(y), 0, 0]]},
          "THE THIRTEEN STOREYS, one in on the other: brick faced with brown glaze, each brick cast with a flower, a dragon, a flying spirit or a lion" if not k else None, BR)
        for f in range(0, 8, 2):
            if f == lit or top: continue
            w = f * PI / 4; blinds.append([r4(a * math.sin(w)), r4(y + (.0 if k == 0 else .95)), r4(a * math.cos(w)), r4(w)])
        w = lit * PI / 4
        cols += [[r4(x * .995), r4(y), r4(z * .995), 0] for x, z in R_]
        # the head of the wall: a lintel band, the bracket sets, the eave; over it the little gallery the next storey stands on
        C = corners(R_, reach=1.1, n=3); ye = y + wl
        A(f"lintel {k + 1}", eaves(C, [(-.1, ye - .22), (.1, ye - .22), (.1, ye), (-.1, ye)], 0).part(), None, GL)
        side = 2 * a * math.tan(PI / 8); n = max(3, round(side / .8)); sets.setdefault("s", []).extend(along(R_, ye, side / n))
        out = .95 if k else 1.05
        A(f"eave {k + 1}", eaves(C, skirt(out, ye + .5, -.2, ye + (1.02 if not top else .8)), .2).part(kind="roof"), "the eaves of glazed tile on brackets of brick, turned up at the corners" if not k else None, RF)
        if not top:
            b = ap(k + 1); D = corners(octagon(b / c8), reach=1.1, n=3); g = a - b
            A(f"gallery {k + 1}", eaves(D, [(-.1, ye + .9), (g + .1, ye + .9), (g + .3, ye + 1.08), (g + .3, y + p), (-.1, y + p)], 0).part(), "the corbelled ledge under each storey, a gallery's in a timber tower" if not k else None, GL)
        bells += [[r4(x * (1 + (out - .05) / (a / c8) / c8)), r4(ye + .2), r4(z * (1 + (out - .05) / (a / c8) / c8)), 0] for x, z in R_]
    A("corner columns", {"type": "column", "radius": .17, "height": 2.4, "sides": 8, "at": cols}, "the round columns at its corners, glazed", GL)
    A("brackets", bracket(.5, .62).part(at=sets["s"]), "the bracket sets, a timber tower's in glazed brick", GL)
    nich = lambda w, h, pk, d: Mesh().plate([(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + pk), (-w / 2, h)], -.1, d)
    low = [b for b in blinds if b[1] < 1]; up = [b for b in blinds if b[1] > 1]
    for nm, at_, w, h, pk in (("blind doors", low, 1.1, 2.0, .5), ("blind windows", up, .62, .8, .25)):
        A(nm, nich(w, h, pk, .05).part(at=at_), "the blind doors and windows: one in each storey is true, the others keep the pattern" if nm == "blind doors" else None, "dark")
        fr = Mesh()
        for s in (-1, 1): fr.box(s * (w / 2 + .08), 0, .16, .24, 0, h); fr.rings([[(s * (w / 2 + .16), h, -.1), (0, h + pk + .16, -.1), (0, h + pk, -.1), (s * w / 2, h, -.1)], [(s * (w / 2 + .16), h, .12), (0, h + pk + .16, .12), (0, h + pk, .12), (s * w / 2, h, .12)]])
        A(nm + " frames", fr.part(at=at_), None, GL)
    A("bells", Mesh().lathe([(.012, .5), (.012, .25), (.05, .22), (.07, .1), (.11, 0)], 8).part(at=bells), "a hundred and four iron bells, one under every corner", "iron")
    K.newel("stair", (0, 0), 1.55, Y0, Y[12], (0, -5), turn=24, newel=.4)
    K.roles.setdefault("inside", []).append("stair")
    yr = Y[13] - 1.25 + .8; a = ap(12); R_ = octagon(a / c8); C = corners(R_, reach=1.1, n=3)
    # the tent of eight sides over the top storey, drawn in to its finial
    K.mass("top ceiling", octagon((a - .05) / c8), Y[13], Y[13] + .2, None, "brick", flatRoof=True)
    A("roof", {"type": "dome", "sides": 8, "radius": r4((a + .15) / c8), "thickness": 0, "head": {"profile": "jujia", "lo": .55, "hi": 1.25}, "turn": .5, "at": [[0, r4(Y[13] + .1), 0, 0]]}, "its roof of eight slopes", RF)
    yt = Y[13] + .1 + (a + .15) * .9
    A("finial", Mesh().lathe([(.55, yt - .75), (.62, yt - .3), (.45, yt), (.3, yt + .12), (.62, yt + .55), (.66, yt + .95), (.4, yt + 1.35), (.2, yt + 1.5), (.36, yt + 1.8), (.3, yt + 2.1), (.1, yt + 2.4), (.04, 55.88)], 16).part(), "the gourd of bronze on its point", "bronze")
    print("  iron pagoda: wall head", Y[13], "tip 55.88, finial from", round(yt, 2))
    br = ["#6a4a31", "#74513a", "#82603f", "#5f4630", "#6c6840", "#4f3a29"]
    cell = lambda x, y, j: [R(.25, .17, x, y, j % 3, vary=.18, seed=j + 3), {"shape": "petals", "n": 8, "r": .065, "inner": .02, "w": .03, "at": [x, y], "fill": 2 if j % 3 else 4}, {"shape": "circle", "r": .018, "at": [x, y], "fill": 5}]
    add_patterns("tiles", {"kaifeng glaze": {"size": [1.08, .72], "res": 1024, "ground": 5, "palette": br, "_about": "Kaifeng's Iron Pagoda (chinese_towers.py): bricks in a brown glaze, a flower cast in each, here and there one gone green",
                                             "layers": [l for r in range(4) for c in range(4) for l in cell(-.405 + .27 * c + (.135 if r % 2 else 0), -.27 + .18 * r, r * 5 + c * 3)]}})
    K.write("iron-pagoda", "Iron Pagoda", era="1049 - today", region="China (Kaifeng, Henan)", railing={"type": "wood", "height": 1.0}, signature=["storey 1", "eave 1", "brackets", "finial"],
            about=("THE IRON PAGODA of Kaifeng, built in 1049 for a tooth of the Buddha when the city was the capital of the Song: not of iron, but of brick in a brown glaze that looks like rust from afar. Eight sides and thirteen storeys, 56 m high and only some 10 m wide; "
                   "columns, brackets, rafters and tiles are all cast in brick after a timber tower, and every brick carries a picture. A narrow stair winds up in the thick of it to the top room. Each storey has one window that lets in light; the others are blind. Floods of the Yellow River have buried its foot. "
                   "(code/tools/archgen/chinese_towers.py)"),
            finish_about="Brown glaze over brick, the tiles darker, green here and there.", stone={"color": br[1], "accent": br[0], "pat": "brick"},
            rules=[{"parts": K.roles["iron"], "color": "#3a3632", "accent": "#2c2926", "pat": "plaster"}, {"parts": K.roles["bronze"], "pattern": "materials/hammered", "palette": ["#8f7a3e", "#6f5f30", "#a8914e"]}, {"parts": K.roles["dark"], "color": "#2b211a", "accent": "#231b15", "pat": "plaster"},
                   {"parts": K.roles["tiles"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": ["#6b4a2e", "#54391f", "#80603c", "#3c2a1a"], "scale": .6}, {"parts": K.roles["tiles"], "pattern": "roofs/tube tiles", "palette": ["#6b4a2e", "#54391f", "#80603c", "#3c2a1a"], "scale": .6},
                   {"parts": K.roles["paving"], "pattern": "floors/flagstones", "palette": "granite"}, {"parts": K.roles["inside"], "pattern": "stone/brick", "palette": "qing-brick"}, {"side": "in", "pattern": "stone/brick", "palette": "qing-brick"},
                   {"parts": K.roles["brick"], "surface": "wall", "pattern": "tiles/kaifeng glaze"}, {"parts": K.roles["trim"], "pattern": "tiles/kaifeng glaze", "palette": ["#54402c", "#5d4a30", "#6b5836", "#4a3a28", "#5f6a3e", "#3a2c1e"], "scale": .7}])


# ------------------------------------------------------------------------------------------------ the Yellow Crane Tower
def bays(a, b, d):
    """a square of half width a with a bay 2 b wide standing d out of each side: twelve corners out, eight in"""
    q = [(b, a + d), (b, a), (a, a), (a, b), (a + d, b)]
    P = q + [(z, -x) for x, z in q] + [(-x, -z) for x, z in q] + [(-z, x) for x, z in q]
    out = []
    for p in P:
        if not out or math.dist(p, out[-1]) > 1e-6: out.append(p)
    return out                                                                       # (round from +z toward +x: the engine's own way, edge i its face i)


def crane():
    K = Keep(Doc()); A = K.add; M = K.mass
    YF = [3.0, 14.4, 21.0, 27.4, 33.6]; YE = [12.1, 19.0, 25.4, 31.6, 37.9]            # the five floors over the ground outside; the walls' heads
    LIFT = 3.0                                                                         # (the terrace; the tower is measured from it)
    S = [(12.3, 6.4, 2.7), (10.5, 5.5, 2.3), (9.5, 5.0, 2.1), (8.5, 4.5, 1.9), (7.4, 4.0, 1.6)]    # each storey: half width, half a bay, how far the bay stands out
    IN = 2.3                                                                           # the gallery round the rooms
    # ---- the terrace
    for k, (w, y0, y1) in enumerate(((27.0, 0, 1.5), (21.5, 1.5, 3.0))):
        M(f"terrace {k + 1}", [(-w, -w), (w, -w), (w, w), (-w, w)], y0, y1, "THE TERRACE in two steps, railed with white stone" if not k else None, role="paving", walked=True, railing=False)
        for j, (dx, dz) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))): K.flight(f"terrace stair {k + 1} {'south east north west'.split()[j]}", (dx * (w + 10 * .32), dz * (w + 10 * .32)), (0, 0), 6.0, y0, y1, run=.32, rise=.151, role="paving", railing=False)
        e = w - .2; balustrade(K, f"terrace rail {k + 1}", [l for s in (-1, 1) for g in (-1, 1) for l in (((s * 3.2, g * e), (s * e, g * e)), ((g * e, s * 3.2), (g * e, s * e)))], y1)
    # ---- the five storeys
    FL = [4, 2, 2, 2]; SX, SZ = -3.1, -4.3                     # the stair's foot, its second lane to +z
    for k, (a, b, d) in enumerate(S):
        y, yh = YF[k], YE[k]; P = bays(a, b, d); top = k == 4; RM = bays(a - IN, b - 1.7, d)
        # the columns: on the corners and along the eave
        pos = {(r4(x), r4(z)) for x, z in P} | {(r4(p[0]), r4(p[2])) for p in along(P, 0, 4.4, yaw=False)}
        pos = [p for p in pos if all(math.dist(p, (c[0], c[1])) > 1.2 or p == (r4(c[0]), r4(c[1])) for c in P)]
        cr = .42 - .05 * k
        A(f"columns {k + 1}", {"type": "column", "radius": cr, "height": r4(yh - y - .02), "sides": 14, "at": [[x, r4(y), z, 0] for x, z in sorted(pos)]}, "the round red columns that carry the eaves" if not k else None, "red")
        A(f"column feet {k + 1}", Mesh().lathe([(cr * 1.5, 0), (cr * 1.6, .1), (cr * 1.25, .22), (cr * 1.0, .24)], 14).part(at=[[x, r4(y), z, 0] for x, z in sorted(pos)]), None, "marble")
        C = corners(P, reach=3.2)
        A(f"beams {k + 1}", eaves(C, [(-.25, yh - .75), (.25, yh - .75), (.25, yh), (-.25, yh)], 0).part(), "the painted beams from column to column" if not k else None, "beams")
        # the rooms: lattice doors all round, the corners closed
        sp = {"every": 1.75, "width": 1.4, "end": .4, "sill": .8, "springing": 2.9, "head": FLAT, "glass": True}; fc = {}
        for i, (c, L, yaw, e, n_) in enumerate(sides(RM)):
            front = abs(c[0]) < .01 or abs(c[1]) < .01
            fc[str(i)] = {**sp, "with": [op(0, 2.2, 0, 2.9, FLAT, glass=False)]} if front else dict(sp) if L > 2.4 else []
        A(f"rooms {k + 1}", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in RM]}, "thickness": .35, "height": r4((YF[k + 1] - .45 if not top else yh + .6) - y), "glass": True, "interior": True, "openings": [], "faces": fc, "at": [[0, r4(y), 0, 0]]},
          "the rooms of each storey, red lattice between the posts, a gallery round them" if not k else None, "walls")
        # the bracket sets and the eave over them
        brk = along(P, yh - .04, .95, out=-.1, end=.5); A(f"brackets {k + 1}", bracket(.64, 1.3).part(at=brk), "the bracket sets under every eave" if not k else None, "brackets")
        out = 2.7 - .15 * k; lift = 1.25
        if not top:
            a2, b2, d2 = S[k + 1]; yt = YF[k + 1] - .75
            # (from this storey's plan to the next one's: the ring under the gallery stands at the next storey's size, the roof runs in under it)
            A(f"eave {k + 1}", eaves(C, skirt(out, yh + .5, -(a + d - a2 - d2) - .5, yt + .1, t=.22, steps=5), lift, e0=-1.0).part(kind="roof"), "THE EAVES of yellow tiles, twelve corners each flung up like a crane's wing" if not k else None, "tiles")
            G = corners(bays(a2, b2, d2), reach=2.0)
            A(f"gallery foot {k + 1}", eaves(G, [(-3.0, yt - .6), (.1, yt - .6), (.55, yt + .32), (-3.0, yt + .32)], 0).part(), None, "beams")
            NP = bays(a2 + .7, b2 + .7, d2); stairwell = {"rect": [5.7, 3.3], "at": [r4(SX + 2.0), r4(SZ + .8)]}
            A(f"floor {k + 2}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in NP], "well": stairwell}, "height": .43, "walked": True, "at": [[0, r4(YF[k + 1] - .43), 0, 0]]}, "the floors, their galleries open to the river" if not k else None, "floor")
        if k:
            r_ = bays(a + .58, b + .58, d); lines = [(r_[i], r_[(i + 1) % 20]) for i in range(20)]
            balustrade(K, f"gallery rail {k + 1}", lines, y, h=.95, every=1.7, role="red", panel="lattice", about="the galleries' rails" if k == 1 else None)
        # the stair to the next floor: flights there and back beside each other, its landings at the ends
        if not top:
            nf = FL[k]; H = YF[k + 1] - y; per = H / nf; m = math.ceil(per / .2 - 1e-9)
            A(f"stair {k + 1}", switchback([m] * nf, per / m, .25, 1.45, .2, 1.3, [SX, y, SZ, 0]), None, "timber")
    # ---- the roof: a pyramid, a gable to each wind, the gourd on its point
    a, b, d = S[4]; yh = YE[4]; C = corners(bays(a, b, d), reach=3.2); ye = yh + .5; out = 2.2
    A("eave 5", eaves(C, skirt(out, ye, -2.6, ye + 1.9, t=.22, steps=5), 1.35, e0=-1.0).part(kind="roof"), None, "tiles")
    M("top ceiling", bays(a - .4, b - .4, d), yh + .55, yh + .8, None, "beams", flatRoof=True)
    sq = a + d - 2.4; Cq = corners([(sq, sq), (sq, -sq), (-sq, -sq), (-sq, sq)], reach=2.0)
    yb, ya = ye + 1.5, 45.9; prof = [(-(sq - .55) * t, yb + (ya - yb) * (.5 * t + .5 * t * t)) for t in (0, .2, .4, .6, .8, 1)]
    A("roof", eaves(Cq, prof + [(prof[-1][0], yb), (0, yb - .6)], 0).part(kind="roof"), "the top roof, a pyramid drawn up to its gourd", "tiles")
    gw, gy = 2 * b - 1.2, ye + 1.25; gl = d + 4.2
    A("gables", {"type": "roof", "form": "gable", "width": r4(gw), "length": r4(gl), "pitch": 42, "overhang": .5, "lo": .75, "hi": 1.15, "upturn": .5, "flare": .2,
                 "at": [[r4(math.sin(w) * (a + d - .5 - gl / 2)), r4(gy), r4(math.cos(w) * (a + d - .5 - gl / 2)), r4(w)] for w in (0, Q, PI, -Q)]}, "a gable to each of the four winds", "tiles")
    A("plaque", {"type": "box", "width": 3.4, "length": .25, "height": 1.3, "at": [[r4(math.sin(w) * (S[4][0] + S[4][2] + .35)), r4(yh - 1.35), r4(math.cos(w) * (S[4][0] + S[4][2] + .35)), r4(w)] for w in (0, Q, PI, -Q)]}, "the name boards under the top eave", "plaque")
    tip = LIFT + 51.4
    A("finial", Mesh().lathe([(.95, ya - .8), (.95, ya + .2), (.6, ya + .5), (.8, ya + .8), (1.3, ya + 1.9), (1.15, ya + 2.9), (.55, ya + 3.6), (.42, ya + 3.9), (.72, ya + 4.5), (.6, ya + 5.2), (.22, ya + 5.8), (.05, tip)], 20).part(), "the gilt gourd", "gold")
    # ---- what stands by it
    import numpy as np
    from sanssouci_carve import skin, ball
    L = []
    for s, lean, k in ((-1, .0, 1.0), (1, .25, .84)):
        bx = s * .62; by = 2.7 * k
        L += [((bx - .05, by, -.35), .22 * k, (bx + .05, by + .32, .28), .3 * k, .1), ((bx, by - .05, -.4), .2 * k, (bx - s * .05, by - .45, -1.0), .07, .1)]
        nk = [(bx + .05, by + .35, .4), (bx + .1, by + .8, .62), (bx + .02, by + 1.25, .5), (bx - .02 - s * lean * .5, by + 1.65, .52)]
        L += [(p, .13 - .02 * i, q, .115 - .02 * i, .06) for i, (p, q) in enumerate(zip(nk, nk[1:]))]; h = nk[-1]
        L += [ball((h[0], h[1] + .04, h[2] + .03), .11, .03), ((h[0], h[1] + .03, h[2] + .08), .045, (h[0] - s * lean, h[1] + .12 * (1 if s > 0 else -.3), h[2] + .55), .018, .02)]
        for g in (-1, 1): L += [((bx + g * .13, by - .2, 0), .09, (bx + g * .12, by * .5 + .5, -.1), .05, .05), ((bx + g * .12, by * .5 + .5, -.1), .05, (bx + g * .12, .95, .05), .045, .02), ((bx + g * .12, .95, .05), .045, (bx + g * .12, .92, .32), .025, .02)]
        L += [((bx + g * .28, by + .2, .2), .12, (bx + g * .3, by - .1, -.75), .06, .08) for g in (-1, 1)]
    L += [((-.85, .55, 0), .5, (.85, .55, 0), .5, .1), ((-.3, .6, -.1), .55, (.3, .6, .1), .55, .15), ((1.2, .6, .3), .2, (1.75, .95, .6), .16, .1)] + [((g * .9, .4, h * .5), .2, (g * 1.25, .06, h * .85), .15, .08) for g in (-1, 1) for h in (-1, 1)]
    L += [((math.sin(t) * 1.25, .35 + .05 * math.sin(3 * t), math.cos(t) * .95), .13, (math.sin(t + .5) * 1.25, .35 + .05 * math.sin(3 * t + 1.5), math.cos(t + .5) * .95), .13, .05) for t in np.linspace(-2.2, 2.2, 10)]
    from meshkit import thin
    V, T = (np.reshape(v, (-1, 3)) for v in skin([(p, r, q, r2, k_) for p, r, q, r2, k_ in L], .07)); V, T = thin(V, T, 3600); f = 5.1 / (V[:, 1].max() - V[:, 1].min())
    CX, CZ = 0, 38.0
    M("cranes' plinth", [(-2.3, CZ - 2.0), (2.3, CZ - 2.0), (2.3, CZ + 2.0), (-2.3, CZ + 2.0)], 0, 1.1, "before the tower the two bronze cranes stand on a tortoise and a snake")
    A("bronze cranes", Mesh().put(V, T, lambda p: (p[0] * f + CX, (p[1] - V[:, 1].min()) * f + 1.06, p[2] * f + CZ)).part(), None, "bronze")
    X, Z = 17.0, 36.0
    M("stupa plinth", [(X + x, Z + z) for x, z in bays(2.2, 1.5, .6)], 0, 1.5, "THE WHITE STUPA of 1343, moved here from the river bank: the oldest thing on the hill", "stupa")
    M("stupa base", [(X + x, Z + z) for x, z in bays(1.9, 1.25, .5)], 1.5, 2.3, None, "stupa")
    A("stupa", Mesh().lathe([(1.75, 2.25), (1.8, 2.5), (1.55, 2.6), (1.65, 3.2), (1.9, 4.2), (1.75, 4.9), (1.1, 5.4), (.75, 5.5), (.75, 5.9), (.62, 5.95), (.3, 8.0), (.85, 8.05), (.9, 8.25), (.25, 8.35), (.18, 8.6), (.3, 8.9), (.04, 9.36)], 24, x=X, z=Z).part(), None, "stupa")
    KK = K.roles; YEL = ["#d39a2c", "#b27c1f", "#e3b548", "#8a611a"]; RED = ["#8f2a1e", "#7a2118"]
    K.write("yellow-crane-tower", "Yellow Crane Tower", era="223; as built in 1985", region="China (Wuhan, Hubei)", railing={"type": "wood", "height": 1.0}, signature=["eave 1", "eave 5", "roof", "gables", "finial", "bronze cranes"],
            about=("THE YELLOW CRANE TOWER over the Yangtze at Wuhan: a watchtower of the year 223 that became a place to drink, look at the river and write verses, after a sage who is said to have flown off from it on a yellow crane. It burnt or fell a dozen times and was built anew each time in the fashion of the day. This is the one of 1985, in concrete after the lost tower of the 1860s: "
                   "five storeys, 51 m high, sixty flying corners under yellow tiles, galleries round every floor and a stair up to the last. In front stand two bronze cranes on a tortoise and a snake, and a small white stupa of 1343. The storeys' heights and the stairs are estimated. (code/tools/archgen/chinese_towers.py)"),
            finish_about="Yellow glazed tiles, red columns and lattice, painted beams, white stone rails.", stone={"color": "#e4dfd3", "accent": "#cfc8b8", "pat": "plaster"},
            rules=[{"parts": "kind:glass", "pattern": "painted/lattice", "palette": "chinese-red"}, {"parts": KK["gold"], "pattern": "roofs/gold leaf"}, {"parts": KK["bronze"], "pattern": "materials/hammered", "palette": ["#6b5a33", "#544728", "#80703f"]}, {"parts": KK["stupa"], "pattern": "stone/plaster", "palette": "plaster-white"},
                   {"parts": KK["plaque"], "color": "#1f3a5c", "accent": "#d9b24a", "pat": "plaster"}, {"parts": KK["tiles"], "surface": "ceiling", "pattern": "painted/caisson", "palette": "caihua", "scale": .5}, {"parts": KK["tiles"], "pattern": "roofs/tube tiles", "palette": YEL},
                   {"parts": KK["beams"], "pattern": "painted/caihua", "palette": "caihua"}, {"parts": KK["brackets"], "color": "#2f6f78", "accent": "#275c64", "pat": "plaster"}, {"parts": KK["red"], "color": RED[0], "accent": RED[1], "pat": "plaster"}, {"parts": KK["lattice"], "pattern": "painted/lattice", "palette": "chinese-red"},
                   {"parts": KK["walls"], "surface": "wall", "color": RED[0], "accent": RED[1], "pat": "plaster"}, {"parts": KK["timber"], "pattern": "timber/planks", "palette": "cherry"}, {"parts": KK["floor"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite"}, {"parts": KK["floor"], "pattern": "painted/caisson", "palette": "caihua"},
                   {"parts": KK["panel"], "surface": "wall", "pattern": "panels/balustrade", "palette": "carrara", "align": "part"}, {"parts": KK["marble"], "pattern": "stone/ashlar fine", "palette": "carrara"}, {"parts": KK["paving"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite"}, {"parts": KK["paving"], "pattern": "stone/ashlar fine", "palette": "carrara"}])


if __name__ == "__main__":
    which = sys.argv[1:] or ["iron", "crane"]
    for w in which: globals()[w]()
