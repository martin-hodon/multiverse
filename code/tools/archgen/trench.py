#!/usr/bin/env python3
"""A STRETCH OF FIRST WORLD WAR TRENCH (the Western Front, 1915-17), fifty metres of a front line: assets/architecture/wartime-trench.json. No one place, but what the field manuals drew.

MEASURED (British field service manuals): fire bays 18 ft (5.5 m) long, traverses 9 to 12 ft thick between them; the fire step two feet wide, so high that a man stands 4 ft 6 in to
5 ft behind the top of his parapet; duckboards 18 in wide; the trench some 6 ft 6 in deep from the crest. WELL KNOWN: the plan like a battlement, so that neither a shell nor a man with a rifle
can clear more than a bay; sandbags, corrugated iron, hurdles and boards holding the sides; a zigzag communication trench to the rear; deep dugouts down a steep timbered stair; the wire some way in
front; the ground between all craters. ESTIMATED: the single craters and trees, the dugout's size. NOT BUILT: latrines, the second line, the enemy's trench, the dead.

+z the enemy, x along the front, y 0 the field.
    python3 code/tools/archgen/trench.py
"""
import math, random
from castlekit import Keep, Q
from kit import Doc, r4
from meshkit import Mesh
from monument import heightfield, lines

D = Doc(); K = Keep(D); R = random.Random(1916); PI = math.pi
BED, STEP, FRONT, REAR = -1.55, -1.05, .15, .35                                # the trench's floor, its fire step; the earth at its front and rear edge (bags on both)
BAY, LANE, DEEP, TRAV, N = 5.5, .9, 1.7, 3.0, 6
X = [-((BAY + TRAV) * N - TRAV) / 2 + (BAY + TRAV) * k for k in range(N)]
bays = [(x, 0, x + BAY, DEEP) for x in X]
turns = [r for x in X[:-1] for a, b in [(x + BAY - LANE, x + BAY + TRAV + LANE)] for r in ((a, -2.9, a + LANE, 0), (b - LANE, -2.9, b, 0), (a, -2.9 - LANE, b, -2.9))]
c0 = X[3] + BAY + TRAV / 2; END = -23.8
zigzag = [(c0 - .45, -9, c0 + .45, -2.9 - LANE), (c0 - .45, -9.9, c0 + 4.25, -9), (c0 + 3.35, -16, c0 + 4.25, -9.9), (c0 - .25, -16.9, c0 + 4.25, -16), (c0 - .25, END, c0 + .65, -16.9)]
CUT = bays + turns + zigzag
inside = lambda x, z: any(a < x < c and b < z < d for a, b, c, d in CUT)
away = lambda x, z: min(math.hypot(max(a - x, 0, x - c), max(b - z, 0, z - d)) for a, b, c, d in CUT)
sm = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, t)))

# ------------------------------------------------------------------------------------------------ the field: spoil beside the trench, craters over the rest
X0, Z0, X1, Z1 = -33.0, -30.0, 33.0, 36.0; WIRE = (14.0, 19.0); holes = []
for _ in range(4000):
    x, z, r = R.uniform(X0 + 5, X1 - 5), R.uniform(Z0 + 5, Z1 - 5), R.uniform(1.3, 3.6) * (1 if R.random() < .8 else 1.3)
    if z < 3 and R.random() < .8 or away(x, z) < r * 1.5 + 1.6 or any(abs(z - w - .3) < r * 1.35 + 2.2 for w in WIRE) or any(math.hypot(x - a, z - b) < (r + c) * .95 for a, b, c in holes) or math.hypot(x + 13, z + 7.7) < 8: continue
    holes.append((x, z, r))
def field(x, z):
    d = away(x, z); y = .1 + .07 * math.sin(x * .9 + z * .4) * math.cos(z * .7 - x * .2)
    for a, b, r in holes:
        t = math.hypot(x - a, z - b) / r
        if t < 1.6: y += r * .42 * (t * t - 1) if t < 1 else 0; y += r * .13 * math.exp(-((t - 1.02) / .25) ** 2)
    edge = (FRONT + (REAR - FRONT) * sm((DEEP - z) / DEEP)) * sm((z - END) / 4)
    return (y + (edge - y) * (1 - sm(d / 3.2))) * sm(min(x - X0, X1 - x, z - Z0, Z1 - z) / 4)
xs, zs = lines(X0, X1, .9, *[v for r in CUT for v in (r[0], r[2])]), lines(Z0, Z1, .9, *[v for r in CUT for v in (r[1], r[3])], *WIRE)
K.add("field", heightfield(xs, zs, field, inside), "NO MAN'S LAND and the ground behind the line, turned over by shells until nothing of the fields was left", "mud")
for k, r in enumerate(CUT): K.mass(f"trench bed {k + 1}", [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], BED - .12, BED, "THE TRENCH: fire bays, and between them blocks of earth left standing that one has to walk round" if not k else None, "mud", walked=True, railing=False)

# ------------------------------------------------------------------------------------------------ what holds its sides: the outline of the cut, in panels
DX, DW = X[1] + BAY / 2, 1.2                                                   # the dugout's mouth, in the second bay's rear wall
panels, posts = {}, []
gx, gz = sorted({v for r in CUT for v in (r[0], r[2])}), sorted({v for r in CUT for v in (r[1], r[3])})
def side(a, b, n):
    """the cut's side a -> b, the earth on its side `n`: panels about a metre wide of whatever the company had"""
    L = math.dist(a, b); k = max(1, round(L / 1.1)); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); yaw = math.atan2(-e[1], e[0]); at = lambda s, o: (a[0] + e[0] * s + n[0] * o, a[1] + e[1] * s + n[1] * o)
    for i in range(k):
        x, z = at(L * (i + .5) / k, .05); top = r4(field(x, z) + .04 + .03 * R.random())
        if top - BED < .3: continue
        panels.setdefault(R.choice(("iron", "hurdle", "boards", "boards", "sacking")), []).append((L / k, top, [r4(x), BED - .1, r4(z), r4(yaw)]))
    posts.extend([(*at(min(max(L * i / k, .05), L - .05), -.04), r4(field(*at(L * i / k, .05)))) for i in range(k + 1)])
def runs(P, cell):
    """the sides along one grid line: neighbours joined as long as the cut lies on the same side"""
    a = None
    for p, q in zip(P, P[1:]):
        if cell(p, q): a = p if a is None else a; b = q
        elif a is not None: yield a, b; a = None
    if a is not None: yield a, b
e_ = .02
for z in gz:
    for s in (-1, 1):
        for a, b in runs(gx, lambda p, q: inside((p + q) / 2, z - s * e_) and not inside((p + q) / 2, z + s * e_)):
            if z == END: continue
            if z == 0 and s < 0 and a < DX < b: side((a, z), (DX - DW / 2, z), (0, s)); side((DX + DW / 2, z), (b, z), (0, s))
            else: side((a, z), (b, z), (0, s))
for x in gx:
    for s in (-1, 1):
        for a, b in runs(gz, lambda p, q: inside(x - s * e_, (p + q) / 2) and not inside(x + s * e_, (p + q) / 2)): side((x, a), (x, b), (s, 0))
for nm, ps in panels.items():
    M = Mesh()
    for w, top, (x, y, z, yaw) in ps: M.box(x, z, *((w - .01, .09) if abs(math.sin(yaw)) < .5 else (.09, w - .01)), y, top)
    K.add(f"side {nm}", M.part(), {"iron": "the sides held by corrugated iron", "hurdle": "by wattle hurdles", "boards": "by old boards", "sacking": "and by sacks of earth"}[nm], nm)
M = Mesh()
for x, z, top in posts: M.lathe([(.045, BED - .1), (.04, max(BED + .3, top + .1))], 6, x=x, z=z)
K.add("side posts", M.part(), None, "timber")

# ------------------------------------------------------------------------------------------------ the bays: fire step, bags, duckboards
K.add("fire steps", {"type": "box", "width": BAY - .1, "length": .62, "height": STEP - BED, "walked": True, "railing": False, "at": [[r4(x + BAY / 2), BED, DEEP - .31, 0] for x in X]}, "THE FIRE STEP, on which the men stood to at dawn and at dusk, rifles over the parapet", "sacking")
K.add("half steps", {"type": "box", "width": .7, "length": .32, "height": .25, "walked": True, "railing": False, "at": [[r4(x + .5), BED, DEEP - .78, 0] for x in X]}, None, "sacking")
GUN = X[3] + BAY / 2
def bag():
    ring = lambda u, w, h, y: [(u, y + h * math.sin(2 * PI * k / 8 + PI / 8), w * math.cos(2 * PI * k / 8 + PI / 8)) for k in range(8)]
    return Mesh().rings([ring(-.27, .1, .03, .09), ring(-.21, .15, .085, .085), ring(0, .165, .1, .085), ring(.21, .15, .085, .085), ring(.27, .1, .03, .09)])
bags = []; J = lambda a: R.uniform(-a, a)
def course(x0, x1, z, rows, skip=()):
    for c in range(rows):
        n = int((x1 - x0) / .54)
        for i in range(n):
            x = x0 + .27 + .54 * i + (.27 if c % 2 else 0) + J(.02)
            if x > x1 - .1 or any(a < x < b and c >= r for a, b, r in skip): continue
            bags.append([r4(x), r4(field(x, z) - .02 + .15 * c), r4(z + J(.03)), r4(J(.12))])
for k, x in enumerate(X):
    loops = [(x + f * BAY - .25, x + f * BAY + .25, 1) for f in (.25, .75)] + ([(GUN - .4, GUN + .4, 0)] if k == 3 else [])
    course(x, x + BAY, DEEP + .25, 2, loops); course(x, x + BAY, DEEP + .6, 2, [(a - .1, b + .1, c) for a, b, c in loops])
    course(x + (LANE if k else 0), DX - 1.1 if k == 1 else x + BAY - (LANE if k < N - 1 else 0), -.3, 1)
    if k == 1: course(DX + 1.1, x + BAY - LANE, -.3, 1)
K.add("sandbags", bag().part(at=bags), "sacks of earth on the parapet and the parados, a gap here and there to shoot through", "sacking")
units = []
for a, b, c, d in CUT:
    L, al = max(c - a, d - b), c - a > d - b; L = L - (2.4 if b == END else 0); n = max(1, int(L / 1.86)); w = .5 if d == DEEP else (b + d) / 2 if al else (a + c) / 2
    for i in range(n): s = L * (i + .5) / n; units.append([r4(a + s), BED, r4(w), 0] if al else [r4(w), BED, r4(d - s), r4(Q)])
M = Mesh()
for s in (-1, 1): M.box(0, s * .16, 1.8, .07, 0, .06)
for i in range(13): M.box(-.84 + .14 * i, 0, .085, .46, .06, .09)
K.add("duckboards", M.part(at=units), "DUCKBOARDS over the mud", "timber")
K.flight("way out", (c0 + .2, END + 8 * .3), (c0 + .2, END), .86, BED, 0, run=.3, rise=.2, role="sacking", about="the way out to the rear")
lad = [(x + 1.9, DEEP - .66) for x in (X[0], X[2], X[4], X[5])]
M = Mesh(); stick = lambda p, q: M.rings([[(x + a, y, z + b) for a, b in ((-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03))] for x, y, z in (p, q)])
for x, z in lad:
    for s in (-1, 1): stick((x + s * .2, STEP - .01, z), (x + s * .2, .62, z + .5))
    for f in (.13, .27, .41, .54, .75, .89): M.box(x, z + .5 * f, .4, .05, STEP + 1.67 * f - .025, STEP + 1.67 * f + .025)
K.add("trench ladders", M.part(), "ladders, for the order to go over the top", "timber")
K.mass("gun platform", [(GUN - .7, 1.0), (GUN + .7, 1.0), (GUN + .7, DEEP), (GUN - .7, DEEP)], BED, -.3, "a machine gun's place", "sacking"); K.item("machine gun", "items/weapons/maxim-gun", (GUN, 1.45, -.3, -Q), params={"mount": "tripod"})
K.item("ammunition crates", "items/tools/crate", (X[2] + .6, .3, BED, 0), (X[4] + BAY - 1.5, .3, BED, 0))

# ------------------------------------------------------------------------------------------------ the dugout
FL, n = -5.6, 21; RUN = .27; ZE = -.15 - n * RUN; CX0, CX1, CZ, CT = DX - 3.6, DX + 3.6, ZE - 3.3, FL + 1.95
K.flight("dugout stair", (DX, ZE), (DX, 0), DW - .12, FL, BED, run=RUN, rise=(BED - FL) / n + .0001, role="timber", railing=False, about="THE DUGOUT: twenty-one steep steps down to a room four metres under the field, safe from all but the heaviest shells, with two ways of dying in it, gas and a blocked stair")
K.mass("dugout sill", [(DX - DW / 2, -.15), (DX + DW / 2, -.15), (DX + DW / 2, 0), (DX - DW / 2, 0)], BED - .12, BED, role="timber", walked=True, railing=False)
slope = lambda z: BED + 1.85 + (z + .15) * (BED - FL) / (n * RUN)
M = Mesh()
for s in (-1, 1): M.plate([(-z, y) for z, y in ((0, BED - .2), (0, slope(0)), (ZE, CT), (ZE, FL - .1))], *sorted((s * DW / 2, s * (DW / 2 + .08))))
side_ = Mesh(); side_.put([(z + DX, y, -x) for x, y, z in M.V], M.F)
K.add("dugout stair sides", side_.part(), None, "boards")
top = Mesh(); top.rings([[(DX + x, y, z) for z, y in ((.1, slope(0)), (.1, slope(0) + .3), (ZE, CT + .12), (ZE, CT))] for x in (-DW / 2 - .08, DW / 2 + .08)]); K.add("dugout stair head", top.part(), None, "boards")
K.add("dugout frames", {"type": "box", "width": .14, "length": .14, "height": r4(slope(0) - BED), "at": [[r4(DX + s * (DW / 2 + .02)), BED, .06, 0] for s in (-1, 1)]}, None, "timber")
K.mass("dugout floor", [(CX0, CZ), (CX1, CZ), (CX1, ZE), (CX0, ZE)], FL - .1, FL, role="boards", walked=True, railing=False)
for a, b in (((CX0, CZ - .05), (CX1, CZ - .05)), ((CX0 - .05, CZ), (CX0 - .05, ZE)), ((CX1 + .05, CZ), (CX1 + .05, ZE)), ((CX0, ZE + .05), (DX - DW / 2 - .08, ZE + .05)), ((DX + DW / 2 + .08, ZE + .05), (CX1, ZE + .05))): K.wall(f"dugout wall {len([p for p in D.parts if p.startswith('dugout wall')]) + 1}", a, b, .1, FL - .1, CT, (), None, "boards")
K.mass("dugout ceiling", [(CX0 - .1, CZ - .1), (CX1 + .1, CZ - .1), (CX1 + .1, ZE + .1), (CX0 - .1, ZE + .1)], CT, CT + .15, role="boards")
K.add("dugout props", {"type": "box", "width": .16, "length": .16, "height": r4(CT - .16 - FL), "at": [[r4(x), FL, r4(z), 0] for x in (CX0 + 1.3, DX, CX1 - 1.3) for z in (CZ + .1, CZ + 1.5)]}, None, "timber")
K.add("dugout beams", {"type": "box", "width": .18, "length": r4(ZE - CZ), "height": .16, "at": [[r4(x), r4(CT - .16), r4((CZ + ZE) / 2), 0] for x in (CX0 + 1.3, DX, CX1 - 1.3)]}, None, "timber")
M = Mesh()
for x in (CX0 + .45, CX1 - .45):
    for y in (.35, 1.1): M.box(x, CZ + 1.15, .8, 1.95, FL + y, FL + y + .06)
    for sx in (-.38, .38):
        for z in (CZ + .2, CZ + 2.1): M.box(x + sx, z, .07, .07, FL, FL + 1.4)
K.add("dugout bunks", M.part(), "bunks, two high", "timber")
K.item("dugout table", "items/furniture/plain-table", (DX + 1.2, CZ + .75, FL, 0)); K.item("dugout lantern", "items/tools/kerosene-lamp", (DX + 1.2, CZ + .7, FL + .79, 0), solid=False); K.item("dugout crates", "items/tools/crate", (DX - 1.0, CZ + .4, FL, 0))

# ------------------------------------------------------------------------------------------------ the wire, the trees
K.item("wire", "items/siege/barbed-wire", *[(x, z, field(x, z) - .04, 0) for z, xs_ in zip(WIRE, ([-24.8 + 6.2 * k for k in range(9)], [-21.7 + 6.2 * k for k in range(8)])) for x in xs_])
M = Mesh()
for x, z, h, r in ((-19, 8.5, 3.6, .2), (11, 10, 2.4, .24), (24.5, 22, 4.4, .22), (-9, 24, 3.0, .26), (-25, -14, 4.8, .24), (20, -13, 5.2, .25), (2, 29, 1.7, .28)):
    dx, dz = J(.35), J(.35); y = field(x, z) - .6; ring = lambda t, q: [(x + dx * t + q * math.cos(2 * PI * k / 8), y + h * t + (R.uniform(-.1, .55) if t == 1 else 0), z + dz * t + q * math.sin(2 * PI * k / 8)) for k in range(8)]
    M.rings([ring(0, r * 1.5), ring(.12, r), ring(.6, r * .8), ring(1, r * .6)])
K.add("dead trees", M.part(), "what was a wood", "dead")

P = K.roles; WOOD = ["#7a6548", "#66533a", "#8b7555", "#4c3d2a"]; MUD = ["#6b5a43", "#5a4b38", "#7b694f", "#463a2b"]
K.write("wartime-trench", "First World War Trench", era="1914 - 1918", region="Europe (the Western Front)", railing=False, site={"dig": [[X0, Z0, X1, Z1]]},
        about=("A STRETCH OF FRONT-LINE TRENCH of the First World War, as the armies dug them from the North Sea to the Swiss border from the autumn of 1914 on: no one place, but the pattern of the field manuals. Seen from above it runs like a battlement, so that a shell bursting in one bay leaves the next one whole. "
               "Each bay has its fire step, its parapet of sandbags toward the enemy and duckboards over the mud; one of them has the steep stair down to a dugout, and behind the line a zigzag trench leads to the rear. In front lie two belts of barbed wire, and then the craters of no man's land. One can walk the whole of it. "
               "Men lived here a few days at a time, mostly at night, in water and cold, with rats and the smell of the dead. The sizes are the manuals'; craters, trees and the dugout's room are estimated. (code/tools/archgen/trench.py)"),
        finish_about="Mud, sacking, grey boards and rusted iron.", stone={"color": MUD[0], "accent": MUD[3], "pat": "plaster"},
        rules=[{"parts": P["mud"], "pattern": "stone/sand", "palette": MUD, "scale": 2}, {"parts": P["iron"], "pattern": "roofs/sheet metal", "palette": ["#7c5a44", "#6a5548", "#8a6a50", "#57463a"]}, {"parts": P["hurdle"], "pattern": "timber/basket parquet", "palette": WOOD, "scale": .4},
               {"parts": P["sacking"], "pattern": "stone/sand", "palette": ["#9a8a68", "#877858", "#a89878", "#6d6046"]}, {"parts": P["boards"], "pattern": "timber/boards", "palette": WOOD}, {"parts": P["dead"], "pattern": "timber/bark", "palette": ["#4b4239", "#3c352e", "#5a5046", "#2c2722"]}, {"pattern": "timber/wood", "palette": WOOD, "scale": .4}])
