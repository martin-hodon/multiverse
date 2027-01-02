# THE HANGING GARDENS OF BABYLON: a sound reconstruction, not a find -- nobody has dug them up, and no Babylonian text names them (2027-01-01):
#     python3 code/tools/archgen/hanging_gardens.py   ->   assets/architecture/hanging-gardens.json and its finish
# FROM THE ANCIENT WRITERS (Diodorus 2.10, Strabo 16.1.5, Curtius 5.1): a square of four plethra (some 120 m) a side; rising from tier to tier like a theatre, galleries under the tiers, the highest 50 cubits
# (22 m), level with the city's battlements; walls 22 feet thick, the passages between them 10 feet wide; roofs of stone beams, reeds in bitumen, two courses of burnt brick and sheets of lead,
# the earth on them deep enough for the greatest trees; arched vaults of baked brick; a stair up through the tiers and beside it the screws that lifted the river's water; seen from afar, a wood on a hill.
# FROM BABYLON'S OWN BUILDINGS (Koldewey): burnt brick, buttressed walls, stepped battlements, the blue glaze with its rosettes, palms, the round arch. OURS: the horseshoe of six tiers round a court, each tier's
# height (3.7 m) and depth, the gate and the pool, which plant stands where. THE FRAME: the tiers climb toward -z, the gate is at +z.
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROUND, at, op, plant, r4, wall_at
from meshkit import Mesh, Solid
from monument import Site, box

Q = math.pi / 2; R = random.Random(604)
G, N, RISE, HALF = .1, 6, 3.7, 60.0                   # the court's floor, the tiers, a tier's height, half the square
BACK, SIDE = 10.8, 6.2                                # a tier's depth at the back and down the wings
ROOF, FACE, PASS = .9, .9, 3.05                       # the roof over a gallery, the arcade before it, the passage: 10 feet
STAIR, WATERS = 5.0, 4.6                              # the stair's width; half the way left for it and the water beside it
Y = lambda k: r4(G + RISE * (k + 1)); Z = lambda k: r4(6 - BACK * k); X = lambda k: r4(22 + SIDE * k)
S = Site("hanging-gardens", "Hanging Gardens of Babylon"); D = S.D; A = D.add


def masses():
    """every tier's masonry as one solid, its galleries cut out; the earth's beds on the tiers are boxes with a brick kerb"""
    M, K, E = Solid(), Solid(), []
    def bed(x0, x1, z0, z1, y, h=.85, t=.3):
        K.add(x0, x1, z0, z1, y, y + h); K.cut(x0 + t, x1 - t, z0 + t, z1 - t, y, y + h); E.append((x0 + t, x1 - t, z0 + t, z1 - t, y + h - .12))
    for k in range(N):
        y0, y1, x, z = Y(k) - RISE, Y(k), X(k), Z(k); d = FACE + PASS
        M.add(-HALF, HALF, -HALF, z, y0, y1)
        for s in (-1, 1): M.add(s * x, s * HALF, z, HALF, y0, y1)
        M.cut(-x - d, x + d, z - d, z, y0, y1 - ROOF)
        for s in (-1, 1): M.cut(s * x, s * (x + d), z - d, HALF - 1.2, y0, y1 - ROOF)
        for s in (-1, 1):
            bed(s * WATERS, s * (x + 1.8), z - 2.8, z, y1)
            K.add(s * x, s * (x + 1.8), z, HALF - .8, y1, y1 + .85); K.cut(s * (x + .3 if s > 0 else x + .3), s * (x + 1.5), z, HALF - 1.1, y1, y1 + .85); E.append((s * (x + .3), s * (x + 1.5), z - .3, HALF - 1.1, y1 + .73))
            K.add(s * STAIR / 2, s * WATERS, z - .4, z, y1, y1 + .85)
            K.add(s * x, s * (X(k + 1) if k < N - 1 else HALF), HALF - .8, HALF, y1, y1 + .95)
    top = Y(N - 1)
    for s in (-1, 1): K.add(s * (HALF - .8), s * HALF, -HALF, HALF, top, top + .95)
    K.add(-HALF, HALF, -HALF, -HALF + .8, top, top + .95)
    A("court", box(2 * HALF + 8, 2 * HALF + 8, G, [at(0, 0, 0)], walked=True), about="the court, paved with burnt brick")
    A("tiers", M.part(walked=True), about="THE SIX TIERS on their galleries: walls 22 feet thick, passages 10 feet wide, over them stone beams, reeds in bitumen, brick and lead, and on the lead the earth")
    A("kerbs", K.part(), about="the beds' kerbs and the parapets")
    V = Mesh()
    for x0, x1, z0, z1, y in E: V.box((x0 + x1) / 2, (z0 + z1) / 2, abs(x1 - x0) + .02, abs(z1 - z0) + .02, y - .7, y)
    A("earth", V.part(), about="the EARTH, deep enough for the roots of the greatest trees")


def arcades():
    """the arches before the galleries; returns where their piers stand: (x, y of the tier's top, z, the way they look)"""
    piers, W = [], {}
    def wall(a, b, x, z, yaw, y, skip=lambda u: False):
        """the arcade from a to b along x (yaw 0) or z, its face on the line"""
        L = b - a; n = max(1, round(L / 3.9)); p = L / n; us = [-L / 2 + p * (i + .5) for i in range(n)]; mid = (a + b) / 2
        ops = [op(u + L / 2, 2.0, 0, 1.5, {**ROUND, "seg": 10}, glass=False) for u in us if not skip(mid + u)]
        here = at(x if yaw else mid, y, mid if yaw else z, yaw); W.setdefault((r4(L), r4(mid) if not yaw else 0, len(ops)), (ops, []))[1].append(here)
        piers.extend((x, y + RISE, a + p * i, yaw) if yaw else (a + p * i, y + RISE, z, yaw) for i in range(1, n) if not skip(a + p * i))
    for k in range(N):
        x, z, y = X(k), Z(k), Y(k) - RISE
        wall(-x - FACE, x + FACE, 0, z, 0, y, lambda u: abs(u) < WATERS + 1.1)
        for s in (-1, 1): wall(z, HALF - 1.2, s * x, 0, -s * Q, y)
    for i, ((L, _, _), (ops, places)) in enumerate(W.items()):
        A(f"arcade {i + 1}", {"type": "wall", "width": L, "height": r4(RISE - ROOF), "thickness": FACE, "openings": ops, "at": places}, about="THE GALLERIES' ARCHES, of baked brick, tier behind tier like the seats of a theatre" if not i else None)
    return piers


def waters():
    """the stair up the middle; on its right the screws that lift the water, on its left the steps it falls down again"""
    zs = [(Y(k) - RISE, Z(k)) for k in range(N)]; run = .3; n = 20; L = n * run
    A("stair", {"type": "flight", "width": STAIR, "run": run, "base": 0, "top": RISE, "steps": n, "landing": 0, "at": [at(STAIR / 2, y, z + L, Q) for y, z in zs]}, about="THE STAIR from tier to tier")
    a, b = (L + .1, .45), (-.55, RISE + 1.35); l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)               # (z, y) from the lower basin to over the upper one
    up = (-d[1], d[0]) if d[0] > 0 else (d[1], -d[0]); P = lambda u, r, q: (r * math.cos(q), a[1] + d[1] * u + up[1] * r * math.sin(q), a[0] + d[0] * u + up[0] * r * math.sin(q))
    M = Mesh().rings([[P(u, .1, 2 * math.pi * i / 8) for i in range(8)] for u in (0, l)]); t = int(l / .5) * 12
    M.rings([[P(u + e, r, 2 * math.pi * i / 12) for r, e in ((.08, 0), (.42, 0), (.42, .05), (.08, .05))] for i in range(t) for u in (.2 + .5 * i / 12,)])
    sx = (STAIR / 2 + WATERS) / 2; where = [at(sx, y, z) for y, z in zs]
    A("screws", M.part(at=where), about="THE SCREWS, turned by men, that lifted the river's water unseen: Strabo's")
    A("screw troughs", Mesh().rings([[P(u, r, q) for r, qs in ((.46, range(9)), (.56, range(8, -1, -1))) for q in [math.pi + math.pi * i / 8 for i in qs]] for u in (.1, l - .35)], caps=False).part(at=where, kind="moulding"))
    A("screw stands", box(.16, .16, 1.75, [at(sx + e * .62, y, z + 3.0) for y, z in zs for e in (-1, 1)])); A("screw bearers", box(1.4, .16, .16, [at(sx, y + 1.7, z + 3.0) for y, z in zs]))
    basin = lambda M, x, z0, z1, y, h: [M.add(x - .8, x + .8, z0, z1, y, y + h), M.cut(x - .62, x + .62, z0 + .18, z1 - .18, y + .12, y + h)]
    B, water = Solid(), []
    for k, (y, z) in enumerate(zs):
        for x in (sx, -sx): basin(B, x, z + L - .5, z + L + 1.0, y, .55); water.append((1.24, 1.14, x, y + .1, z + L + .25, .33))
        basin(B, sx, z - 1.6, z - .4, y + RISE, .85); water.append((1.24, .84, sx, y + RISE + .1, z - 1.0, .62))
        if k: water.append((.5, BACK - L - 1.0 - .4, -sx, y, z + L + 1.0 + (BACK - L - 1.4) / 2, .04))
    A("basins", B.part(), about="the basins they dip from and pour into")
    steps = 5; M, C = Mesh(), Mesh(); g, h = (L - .5) / steps, RISE / steps
    for i in range(steps): M.box(0, g * (steps - i - .5), 1.5, g, 0, h * i + h * .62 if i < steps - 1 else RISE - .35); C.box(0, g * (steps - i - .5) + .02, 1.1, g, h * i + h * .55, h * i + h * .62 + .06 if i < steps - 1 else RISE - .29); i and C.box(0, g * (steps - i) + .05, 1.1, .1, h * (i - 1) + h * .6, (h * i + h * .62 if i < steps - 1 else RISE - .35) + .05)
    A("water stairs", M.part(at=[at(-sx, y, z) for y, z in zs]), about="the water's way down, step by step past the beds"); A("water falling", C.part(at=[at(-sx, y, z) for y, z in zs], kind="water"))
    V = Mesh()
    for w, l_, x, y, z, h_ in water: V.box(x, z, w, l_, y, y + h_)
    A("water", V.part(kind="water"))


def planting(piers):
    beds = {"palms": [], "cypresses": [], "oranges": [], "planes": []}; shrubs = []
    for k in range(N):
        y = Y(k) + .7; x, z = X(k), Z(k); n = int((x - WATERS - 1.5) / 4.6)
        for s in (-1, 1):
            for i in range(n + 1):
                u = WATERS + 1.6 + i * (x - WATERS - 1.6) / max(1, n); w = ("planes", "palms", "oranges", "cypresses")[(i * 3 + k + (s > 0)) % 4]
                beds[w].append((s * u, y, z - 1.3)); shrubs.extend([(s * (u + d), y, z - .9 - R.random() * 1.1) for d in (1.3, 2.9)] if i < n else [])
            m = 9
            for i in range(m):
                v = z + 3 + i * (HALF - 5 - z) / m; w = ("cypresses", "oranges", "palms")[(i + k * 2) % 3]
                beds[w].append((s * (x + .9), y, v)); shrubs.extend((s * (x + .9), y, v + d) for d in (1.6, 3.1))
    for s in (-1, 1): beds["palms"] += [(s * 13.0, G - .1, 20 + 7.5 * i) for i in range(5)]
    for kind, name in (("palm", "palms"), ("cypress", "cypresses"), ("orange", "oranges"), ("broadleaf", "planes")): plant(D, kind, beds[name], name, {"palms": "DATE PALMS", "planes": "plane trees, such as Alexander's gardeners knew"}.get(name))
    M = Mesh()                                                                            # the palms' heads: leaves folded along their ribs, arching out and down
    for i in range(15):
        q = 2.39996 * i; e = 1.15 - .075 * i; c, t = math.cos(q), math.sin(q); ring = []
        for f, w in ((0, .1), (.3, .36), (.65, .32), (1, .03)):
            r_, v = 3.3 * f * math.cos(e * (1 - .35 * f)), .15 + 3.3 * f * math.sin(e) * (1 - .75 * f) - .9 * f * f
            ring.append([(r_ * c - u * t, v + d, r_ * t + u * c) for u, d in ((-w, -.14 * (w > .1)), (0, .05), (w, -.14 * (w > .1)), (0, 0))])
        M.rings(ring)
    D.parts["palms fronds"] = M.part(at=D.parts["palms fronds"]["at"], _about="their crowns of leaves, arching out and down")
    for j in range(2):
        A(f"shrubs {j + 1}", Mesh().lathe([(.25, -.1), (.8 + .2 * j, .25), (.95, .6 + .1 * j), (.6, 1.0 + .3 * j), (.1, 1.2 + .4 * j)], 7).part(at=[at(*p, R.uniform(0, 6)) for p in shrubs[j::2]]))
    for j, (l, w) in enumerate(((2.3, .95), (1.5, 1.25), (2.7, .7))):                       # a curtain of creepers over the kerb: a lumpy sheet, thinner as it falls
        ring = lambda v, f, o: [(w * f * math.cos(q) + .12 * math.sin(v * 5 + j), -v, o + .17 * f * math.sin(q) * (1 if math.sin(q) > 0 else .6)) for q in [2 * math.pi * i / 8 for i in range(8)]]
        M = Mesh().rings([ring(-1.1, .5, -.35), ring(-1.14, .8, -.05), ring(-.8, 1, .08)] + [ring(l * f, g, .08) for f, g in ((0, .92), (.25, 1.05), (.5, .75), (.75, .8), (1, .2))])
        A(f"creepers {j + 1}", M.part(at=[at(x, y, z, q) for x, y, z, q in piers[j::3]]), about="what HANGS: creepers over every kerb" if not j else None)


def enclose():
    """the outer face: buttresses, a glazed band, stepped battlements; the gate and the pool"""
    top = Y(N - 1); bt = [-52 + 13 * i for i in range(9)]
    A("buttresses", box(4.2, .6, r4(top - 1.9), [at(u, 0, -HALF - .28) for u in bt] + [at(s * (HALF + .28), 0, u, Q) for s in (-1, 1) for u in bt]), about="the outer wall, buttressed as Babylon's were")
    gw = 2 * X(0); h = 7.4
    A("gate wall", {"type": "wall", "width": gw, "height": h, "thickness": 1.6, "openings": [op(gw / 2, 4.6, 0, 3.0, {**ROUND, "seg": 16}, glass=False)], "at": [at(0, G, HALF - .2)]}, about="THE GATE WALL, glazed blue")
    for s in (-1, 1): A(f"gate tower {'east' if s > 0 else 'west'}", box(4.0, 3.2, 9.4, [at(s * 5.2, G, HALF - 1.0)]))
    def merlons(name, places, k=1.0):
        M = Mesh(); [M.box(0, 0, 1.5 * k * (1 - .3 * i), .5 * k, .42 * k * i, .42 * k * (i + 1)) for i in range(3)]; A(name, M.part(at=places), about="stepped BATTLEMENTS" if name == "merlons" else None)
    m = 48; e = [-HALF + 1.2 + (2 * HALF - 2.4) * i / m for i in range(m + 1)]; yt = top + .95
    merlons("merlons", [at(u, yt, -HALF + .4) for u in e] + [at(s * (HALF - .4), yt, u, Q) for s in (-1, 1) for u in e[1:]])
    merlons("gate merlons", [at(s * u, G + h, HALF - 1.0) for s in (-1, 1) for u in [8.4 + 2.5 * i for i in range(6)]] + [at(s * 5.2 + u, G + 9.4, HALF - 1.0 + v) for s in (-1, 1) for u in (-1.2, 1.2) for v in (-1.3, 1.3)] + [at(u, G + h, HALF - 1.0) for u in (-1.5, 1.5)], .9)
    P = Solid(); P.add(-7, 7, 22, 48, G, G + .6); P.cut(-6.5, 6.5, 22.5, 47.5, G, G + .6); A("pool", P.part(), about="the pool the water comes down to"); A("pool water", box(13.0, 25.0, .42, [at(0, G, 35)], kind="water"))


masses(); piers = arcades(); waters(); enclose(); planting(piers)
BRICK = ["#c29f74", "#a98459", "#8d6b46", "#d3b48a"]; n = lambda w: [p for p in D.parts if p.startswith(w)]
S.write("THE HANGING GARDENS OF BABYLON, one of the Seven Wonders -- A RECONSTRUCTION: no trace of them has been found and no Babylonian text names them; some look for them at Nineveh instead. Built here to what the ancient writers say (said of Nebuchadnezzar II, c. 600 BC): a square of four plethra, some 120 m, a side; tiers rising like a theatre's to 50 cubits, the height of the city wall; walls 22 feet thick with passages of 10 feet between; vaults of baked brick, roofs of stone, reeds, bitumen, brick and lead under deep earth; great trees; a stair, and beside it the screws that lift the river. OURS: the six tiers round three sides of a court, their measures, the gate, the pool, the plants' places. +z the gate.",
        [{"parts": ["palms trunks"], "color": "#7c6244", "accent": "#5f4a32", "pat": "grooves"}, {"parts": ["cypresses trunks", "oranges trunks", "planes trunks"], "color": "#6b5844", "accent": "#54442f"},
         {"parts": ["palms fronds"], "color": "#6f8a45", "accent": "#56703a", "pat": "grooves"}, {"parts": ["cypresses foliage", "cypresses spires"], "color": "#36502f", "accent": "#2a3f26"},
         {"parts": ["oranges crowns", "shrubs 1"], "pattern": "materials/grass", "palette": ["#3f6a35", "#335a2c", "#4f7d40", "#2c4a26"]}, {"parts": ["planes crowns", "creepers 1", "creepers 3"], "pattern": "materials/grass", "palette": ["#5c8040", "#4a6c34", "#6f954e", "#3b572b"]},
         {"parts": ["shrubs 2", "creepers 2"], "pattern": "materials/grass", "palette": ["#7a8f45", "#647a39", "#94a65a", "#8a4a5c"]}, {"parts": ["earth"], "pattern": "materials/grass", "palette": ["#6e6a3c", "#5a4836", "#76803f", "#4a3a2c"]},
         {"parts": ["water", "water falling", "pool water"], "color": "#4d8795", "accent": "#3d7382", "pat": "plain"},
         {"parts": ["screws", "screw troughs", "screw stands", "screw bearers"], "pattern": "timber/planks", "palette": "oak", "turn": 90},
         {"parts": ["gate wall"], "surface": "wall", "above": r4(G + 6.3), "below": r4(G + 6.9), "pattern": "tiles/babylon rosettes", "align": "above"}, {"parts": n("gate tower"), "surface": "wall", "above": r4(G + 8.3), "below": r4(G + 8.9), "pattern": "tiles/babylon rosettes", "align": "above"},
         {"parts": ["gate wall", "gate merlons", *n("gate tower")], "pattern": "tiles/babylon brick"},
         {"parts": ["tiers"], "surface": "wall", "above": r4(Y(N - 1) - .75), "pattern": "tiles/babylon rosettes", "align": "above"}, {"parts": ["merlons"], "pattern": "tiles/babylon brick"},
         {"parts": ["court"], "surface": "floor", "pattern": "floors/flagstones", "palette": BRICK, "scale": .8}, {"parts": ["tiers", "stair"], "surface": "floor", "pattern": "floors/flagstones", "palette": BRICK, "scale": .6},
         {"pattern": "stone/brick", "palette": BRICK, "scale": 1.35}],
        {"color": BRICK[0], "accent": BRICK[1], "pat": "brick"}, era="-600--280", region="Mesopotamia", facts={"side": {"value": 120, "src": "Diodorus 2.10, four plethra"}, "height": {"value": 22.2, "src": "Diodorus 2.10, fifty cubits"}})
