"""habitat.py -- HABITAT 67, Montreal (2026-12-29): one concrete box, 354 times.
    python3 code/tools/archgen/habitat.py
x along the quay, +z the river. The boxes stand on a lattice of square cells `G` apart, a box two cells long; what is written is the RULE they
are piled by (`pile`), and every opening, terrace and doorway follows from which cells round a box are taken."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import FLAT, at, op, plant, r4
from monument import Site, box
from savoye import Slopes

L, W, G, P, T = 11.7, 5.3, 5.9, 3.05, .2                    # a box: long, wide; the cells' pitch; a storey; a box's floor and its roof
STOREYS, STREETS, COUNT = 12, (4, 8), 354
MIDDLES = (-11, 0, 11)                                      # the three pyramids' middle cells
ALLEY, CORE = -1, -2                                        # the row the streets run in; the row the stair towers stand in
LIFT = W / 2 + 1.52                                         # the lift, that far along from its stair
NEAR, FAR = -W / 2 - .02, -W / 2 - 3.3                      # a street's edges: against the front boxes, and the open one
SEED = 770
FLOORS, ROOFS = "box 101", "box 102"                         # (of one name with the walls: they are raised together, storey on storey)
QUARTER = math.pi / 2


# ---- the pile --------------------------------------------------------------------------------------------------------------------------
def draw(*n):
    """a number in 0..1 out of whole numbers, the same every time"""
    h = 2166136261 ^ SEED
    for v in n: h = (h ^ (v + 97)) * 16777619 & 0xffffffff; h ^= h >> 13
    return (h * 2654435761 & 0xffffffff) / 2 ** 32


def within(c, i, j, k):
    """is the cell (i, j) of pyramid `c` built up as far as storey k: steep at the tower, ragged and wide toward the river"""
    u, v = i - MIDDLES[c], j + .7
    return k < STOREYS + .9 - 1.9 * abs(u) - 2.3 * abs(v) + 6 * draw(i, j) - 3 and abs(u) <= 5 and -4 <= j <= 3 and not (j == CORE and u in (0, 1))


def pile():
    """{cell and storey: box}, [(i, j, k, along x?)]: storey on storey, each box standing on at least one below with one of its two cells"""
    taken, boxes = {}, []
    for k in range(STOREYS):
        for c, m in enumerate(MIDDLES):
            cells = [(i, j) for j in range(-4, 4) for i in range(m - 5, m + 6) if within(c, i, j, k) and not (j == ALLEY and (k in STREETS or k == 0))]
            for i, j in sorted(cells, key=lambda q: (abs(q[1] + .4), abs(q[0] - m), q[0])):
                turns = [((i + 1, j), True), ((i, j + 1), False), ((i - 1, j), True), ((i, j - 1), False)]
                if draw(i, j, k) < .5: turns = turns[1:] + turns[:1]
                if draw(i, j, k, 1) < .46 and k: continue                                             # (a gap left: light for the street, a garden)
                for (a, b), along in turns:
                    if (i, j, k) in taken or (a, b, k) in taken or (a, b) not in cells: continue
                    if k and (i, j, k - 1) not in taken and (a, b, k - 1) not in taken: continue
                    taken[i, j, k] = taken[a, b, k] = len(boxes); boxes.append((min(i, a), min(j, b), k, along)); break
    return taken, boxes


# ---- a box -----------------------------------------------------------------------------------------------------------------------------
SIDES = (("0", 0, 1), ("1", 1, 0), ("2", 0, -1), ("3", -1, 0))       # an enclosure's faces, and where each looks


def openings(kind, end):
    """what a side has in it: nothing (another box stands there), windows, or a way out as well"""
    if kind == "shut": return []
    if end: return [op(-.75 if kind == "way" else 0, 2.6 if kind == "way" else 3.7, .45 if kind == "look" else .1, 2.2, FLAT)] + ([op(1.55, .95, 0, 2.1, FLAT, glass=False)] if kind == "way" else [])
    return [op(-3.3, 2.2, .9, 2.2, FLAT), op(3.1, 1.5, .9, 2.2, FLAT)] + ([op(0, .95, 0, 2.1, FLAT, glass=False)] if kind == "way" else [])


def sides(taken, me, i, j, k, along):
    """the box's four sides as an enclosure lying along x numbers them, whatever way it lies here"""
    cells = [(i, j), (i + 1, j) if along else (i, j + 1)]; out = []
    walk = lambda a, b: k in STREETS and (b == ALLEY and a_street(a, k) or ((a, b, k) not in taken and (a, b, k - 1) in taken))
    for f, x, z in SIDES:
        dx, dz = (x, z) if along else (-z, x)                        # (one lying along z is turned a quarter)
        beside = [(a + dx, b + dz) for a, b in cells if (a + dx, b + dz) not in cells]
        blocked = [(a, b, k) in taken or b == CORE and any(a - m in (0, 1) for m in MIDDLES) for a, b in beside]
        if k == 0 and not any(blocked) and "way" not in out: out.append("way"); continue                       # (on the ground: one front door)
        out.append("shut" if all(blocked) else "way" if not any(blocked) and all(walk(a, b) for a, b in beside) else "shut" if any(blocked) else "terrace" if all((a, b, k - 1) in taken for a, b in beside) else "look")
    return tuple(out)


def a_street(i, k):
    """does the street of storey k pass the cell i: the lower one from pyramid to pyramid, the upper one within each"""
    return k == STREETS[0] and MIDDLES[0] - 3 <= i <= MIDDLES[2] + 3 or k == STREETS[1] and any(-2 <= i - m <= 2 for m in MIDDLES)


def spot(i, j, k, along, y=0.0): return at((i + (.5 if along else 0)) * G, k * P + y, (j + (0 if along else .5)) * G, 0 if along else -QUARTER)


def homes(A, taken, boxes):
    kinds = {}
    for n, (i, j, k, along) in enumerate(boxes):
        s = sides(taken, n, i, j, k, along); places = spot(i, j, k, along, T)
        kinds.setdefault(s, []).append(places)
    for n, (s, places) in enumerate(sorted(kinds.items(), key=lambda q: -len(q[1]))):
        faces = {f: o for f, kind in zip("0123", s) if (o := openings(kind, f in "13"))}
        A(f"box {n + 1}", {"type": "enclosure", "plan": {"rect": [L, W]}, "thickness": .25, "height": r4(P - 2 * T), "interior": True, "faces": faces, "at": places}, about="THE BOX: its sides " + ", ".join(s))
    A(FLOORS, box(L, W, T, [spot(*b) for b in boxes], walked=True)); A(ROOFS, {**box(L, W, T, [spot(*b, P - T) for b in boxes]), "flatRoof": True})


def terraces(A, taken, boxes):
    """THE GARDENS: each on the roof of the home below, a breastwork round it and a trough of green along its outer edge"""
    half, green, h, t = [], [], .85, .14; f = L / 2
    for i, j, k, along in boxes:
        for e, (a, b) in ((-1, (i, j)), (1, (i + 1, j) if along else (i, j + 1))):
            if (a, b, k + 1) in taken or k + 1 in STREETS and b == ALLEY: continue
            q = spot(i, j, k + 1, along); turn = 0 if e == 1 else math.pi
            half.append([*q[:3], r4(q[3] + turn)])
            if draw(a, b, k, 2) < .75: green.append(half[-1])
    c = W / 2 - t / 2 - .01
    A("terrace walls", {"type": "sweep", "profile": [[-t / 2, 0], [-t / 2, h], [t / 2, h], [t / 2, 0]], "path": [[.35, 0, -c], [f - t, 0, -c], [f - t, 0, c], [.35, 0, c]], "sharp": True, "step": 99, "caps": True, "at": half}, about=terraces.__doc__)
    A("troughs", box(.5, 3.6, .45, [[r4(x + (f - .42) * math.cos(w)), y, r4(z - (f - .42) * math.sin(w)), w] for x, y, z, w in green])); A("terrace green", box(.42, 3.5, .5, [[r4(x + (f - .42) * math.cos(w)), r4(y + .44), r4(z - (f - .42) * math.sin(w)), w] for x, y, z, w in green]))


# ---- the streets and the towers --------------------------------------------------------------------------------------------------------
def spans(cells):
    """runs of neighbouring cells, as [from, to] in metres"""
    out = []
    for i in sorted(cells):
        if out and i == out[-1][1] + 1: out[-1][1] = i
        else: out.append([i, i])
    return [((a - .5) * G, (b + .5) * G) for a, b in out]


def less(a, b, holes):
    """the stretch a..b less the holes"""
    out = []
    for p, q in sorted((max(p, a), min(q, b)) for p, q in holes if q > a and p < b):
        if p > a: out.append((a, p))
        a = max(a, q)
    return out + ([(a, b)] if b > a else [])


def streets(A, D, taken, boxes):
    """THE STREETS IN THE AIR, on the fifth storey and the ninth: front doors along them, a bridge to every door at the back"""
    back = CORE * G + W / 2; floors, walls = [], Slopes(); wall = lambda x0, x1, z0, z1, y: walls.add(r4(x0), r4(x1), r4(z0), r4(z1), y + 1.0, y + 1.0, 1.02)
    for k in STREETS:
        y = k * P + T; deck = []; cells = [i for i in range(MIDDLES[0] - 6, MIDDLES[2] + 7) if a_street(i, k)]
        gates = [q for m in MIDDLES for q in ((m * G - 1.75, back), (m * G + LIFT, CORE * G + 1.4))]
        for i, j, q, along in boxes:   # a door at the back: at the middle of a long side, by the corner of a short one
            if q == k and (j == CORE if along else j + 1 == CORE):
                s = sides(taken, None, i, j, k, along)
                if s[0 if along else 1] == "way": gates.append(((i + .5) * G if along else i * G - 1.55, back))
        for a, b in spans(cells):
            deck.append((a, FAR, b, NEAR)); near = [((i - .5) * G, (i + .5) * G) for i in cells if (i, 0, k) in taken]
            for p, q in less(a, b, [(g - .8, g + .8) for g, _ in gates]): wall(p, q, FAR, FAR + .14, y)
            for p, q in less(a, b, near): wall(p, q, NEAR - .14, NEAR, y)
            for e in (a, b - .14): wall(e, e + .14, FAR, NEAR, y)
        for g, z in gates:
            if any(a < g < b for a, b in spans(cells)): deck.append((g - .8, z - .02, g + .8, FAR)); wall(g - .94, g - .8, z, FAR + .14, y); wall(g + .8, g + .94, z, FAR + .14, y)
        D.slabs(f"street {k + 1}", deck, r4(y - .35), .35, walked=True)
    A("street walls", walls.part(), about=streets.__doc__)
    piers = [x * G for x in range(MIDDLES[0] - 2, MIDDLES[2] + 3) if not any((x, ALLEY, k) in taken for k in range(STREETS[0])) and x % 2]
    A("street piers", box(.6, 2.2, r4(STREETS[0] * P + T - .33), [at(x, 0, (NEAR + FAR) / 2) for x in piers]), about="they carry the street from one pyramid to the next")


def towers(A):
    """THE THREE TOWERS: a stair to the streets, the lift beside it"""
    z = CORE * G; rise = STREETS[0] * P; mids = [m * G for m in MIDDLES]; n = 9; run = .28; r = P / 2 / n; edge = n * run / 2 - run / 2; inner = W / 2 - .25
    A("stair towers", {"type": "enclosure", "plan": {"rect": [W, W]}, "thickness": .25, "height": r4(rise), "interior": True, "glass": True, "at": [at(x, r4(T + rise * q), z) for q in range(3) for x in mids],
                       "faces": {"0": [op(-1.75, 1.0, 0, 2.1, FLAT, glass=False)], "2": [op(1.7, .5, .8, r4(rise - .6), FLAT)]}}, about=towers.__doc__)
    s = Slopes()   # one storey of the stair: up along x, a half landing, and back
    for k in range(n):
        for z0, z1, d, base in ((.06, inner, 1, 0), (-inner, -.06, -1, P / 2)): x = d * (-edge + run * k); y = r4(base + r * (k + 1)); s.add(r4(x - run / 2 - .01), r4(x + run / 2 + .01), z0, z1, y, y, .16)
    e = edge + run / 2; s.add(e, inner, -inner, inner, P / 2, P / 2, .16); s.add(-e, e, -.06, .06, P / 2 + .95, P / 2 + .95, .95)
    A("stairs", {**s.part(walked=True), "at": [at(x, r4(T + P * k), z) for k in range(STREETS[1]) for x in mids]})
    A("stair landings", box(r4(inner - e), 2 * inner, .16, [at(r4(x - (inner + e) / 2), r4(T + P * k - .16), z) for k in range(1, STREETS[1] + 1) for x in mids], walked=True))
    A("tower feet", box(W, W, T, [at(x, 0, z) for x in mids], walked=True)); A("tower heads", {**box(W + .2, W + .2, .3, [at(x, r4(T + 3 * rise), z) for x in mids]), "flatRoof": True})
    A("lifts", box(3.0, 3.6, r4(3 * rise + 2.6), [at(r4(x + LIFT), 0, z - .4) for x in mids])); A("lift doors", box(1.3, .06, 2.1, [at(r4(x + LIFT), r4(T + rise * q), z + 1.42) for q in range(3) for x in mids]))


def habitat():
    S = Site("habitat-67", "Habitat 67"); D, A = S.D, S.D.add
    taken, boxes = pile(); assert len(boxes) == COUNT, len(boxes)
    x1, z0, z1 = 19 * G, -34.0, 36.0
    A("ground", box(2 * x1, z1 - z0, .3, [at(0, -.3, (z0 + z1) / 2)], walked=True)); homes(A, taken, boxes); terraces(A, taken, boxes); towers(A); streets(A, D, taken, boxes)
    A("quay", box(2 * x1, 7.0, .06, [at(0, 0, z1 - 3.5)], walked=True)); A("quay edge", box(2 * x1, .5, .45, [at(0, 0, z1 - .25)]))
    A("lawns", box(24.0, 6.0, .05, [at(x, 0, 25.4) for x in (-76, -32.5, 32.5, 76)], walked=True))
    plant(D, "broadleaf", [(x, 0, z) for x in (-100, -84, -66, -40, -24, 24, 40, 66, 84, 100) for z in (25.4, -30.0) if z > 0 or abs(x) % 5 == 0])
    c = {"color": "#b9b1a3", "accent": "#a39a8b", "pat": "plaster"}; flat = lambda names, a, b, pat="plain": {"parts": names, "color": a, "accent": b, "pat": pat, "moss": False}
    S.write("HABITAT 67, Montreal (Moshe Safdie, for the world's fair of 1967; +z the Saint Lawrence): 354 like boxes of concrete, cast on the ground and lifted into three pyramids of twelve storeys, "
            "so that the roof of each home is the garden of another. "
            "KNOWN: the count, a box of 11.7 x 5.3 x 3 m, three pyramids, twelve storeys, three lifts, streets half covered. ESTIMATED: where each box stands, the streets' storeys, the openings. "
            "LEFT OUT: the parking storey, the streets' plastic hoods. The homes on the ground and on the streets can be entered. Generated by code/tools/archgen/habitat.py.",
            [flat(["ground"], "#9a958b", "#8b867c", "flags"), flat(["quay", "quay edge"], "#a8a297", "#979186", "flags"), {"parts": ["lawns"], "pattern": "materials/grass"},
             flat(["terrace green", "broadleaf crowns"], "#55703a", "#40582b"), {"parts": ["broadleaf trunks"], "color": "#5a4a3a", "accent": "#43362a", "pat": "wood"}, flat(["lift doors"], "#6d3b2a", "#5a2f21", "metal"),
             {"parts": [FLOORS], "surface": "floor", "color": "#a58560", "accent": "#8a6c4b", "pat": "planks", "moss": False}, {**c, "_about": "concrete, sand-blasted, the colour of oatmeal"}],
            c, era="1967-today", region="Canada", glazed=True, facts={"boxes": {"value": COUNT, "src": "https://en.wikipedia.org/wiki/Habitat_67"}, "storeys": {"value": STOREYS, "src": "https://en.wikipedia.org/wiki/Habitat_67"}})


if __name__ == "__main__": habitat()
