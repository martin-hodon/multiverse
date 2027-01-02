"""TEMPLES CUT FROM THE ROCK, AND ROCKS CUT INTO GODS (2027-01-01). One generator, `cave`: a cliff in steps, a hall with its rows of pillars cut out of it block by block (meshkit.Solid), a court before it.
#   elephanta-caves   Mumbai, 6th c.: a hall of 39 m and the three-faced Shiva          badami-caves   Karnataka, 578: a verandah, a hall, a cell, one over another along the cliff
#   dambulla-caves    Sri Lanka: one overhang, a white screen of arches, Buddhas behind    longyou-caves  Zhejiang: a hall under a slanting roof, its walls scored in lines, nobody knows by whom
#   maijishan         Gansu: a haystack of a rock hung with stairs and galleries            dazu-baodingshan   Sichuan, 1179-1249: the sleeping Buddha and the cliff about him
    python3 code/tools/archgen/caves.py [name ...]
MEASURED and ESTIMATED stand in each _about. +z is out of the rock."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at
from meshkit import Mesh, Solid
from monument import Site, add_patterns, box, heightfield, lines, rails
from precinct import Grounds, IRON, LAWN, crowd, deity, flow, person, rocks
from relief import oval, rect, relief
from eastern_domes import o, RD, Q
from pagodas_more import stair
from statuary import statue
PI = math.pi; SRC = " (code/tools/archgen/caves.py)"; FL = {"profile": "flat"}
col = lambda c, a=None, pat="plaster": {"color": c, "accent": a or c, "pat": pat}
ROCK = lambda p: {"pattern": "stone/rock face", "palette": p, "scale": 2.4}


def cliff(R, W, D, H, x0=0, seed=1, back=10, step=5.0, lean=.5, z1=0.0, cuts=()):
    """the rock: columns of stone W by (D + back) behind z1, H high, its face and head broken into ledges; then the `cuts` (x0, x1, z0, z1, y0, y1)"""
    rnd = random.Random(seed); n = max(3, round(W / step)); w = W / n; m = 4
    for i in range(n):
        f = math.sin(PI * (i + .5) / n); h = H * (.62 + .38 * f ** .6) + rnd.uniform(-.8, .8)
        for j in range(m): R.add(x0 - W / 2 + w * i, x0 - W / 2 + w * (i + 1), -D - back, z1 - lean * (j + rnd.uniform(0, .9)) * (1 if j else 0), 0 if not j else h * j / m, h * (j + 1) / m)
    for c in cuts: R.cut(*c)
    return R


def pillars(A, nm, pts, h, w, form="cushion", about=None, y=0.0):
    """a row's pillars: a square foot, an eight- or sixteen-sided shaft, the ribbed cushion of the western caves, or a plain bracketed post"""
    if form == "cushion": M = Mesh().box(0, 0, w * 1.5, w * 1.5, 0, h * .46).lathe([(w * .62, h * .45), (w * .5, h * .5), (w * .46, h * .66), (w * .62, h * .69), (w * .82, h * .76), (w * .82, h * .79), (w * .6, h * .86), (w * .56, h * .88)], 24).box(0, 0, w * 1.45, w * 1.45, h * .875, h * .94).box(0, 0, w * 2.4, w * 1.2, h * .935, h + .05)
    else: M = Mesh().box(0, 0, w, w, 0, h * .3).lathe([(w * .56, h * .29), (w * .56, h * .7)], 8).box(0, 0, w, w, h * .69, h * .82).lathe([(w * .5, h * .815), (w * .74, h * .87), (w * .5, h * .91)], 16).box(0, 0, w * 2.1, w, h * .9, h + .05)
    A(nm, M.part(at=[at(x, y, z) for x, z in pts]), about=about)


def bust(M, x, y, z, s, yaw=0, crown=1.0):
    """a great head on its shoulders, looking along +z turned by yaw: an egg, nose, brow, lips, ears with rings, a high crown"""
    c_, s_ = math.cos(yaw), math.sin(yaw); T = lambda u, v, w: (x + s * (u * c_ + w * s_), y + s * v, z + s * (-u * s_ + w * c_)); k = 20
    def rg(L): M.rings([[T(cx + a * math.cos(2 * PI * i / k), v, cz + b * math.sin(2 * PI * i / k)) for i in range(k)] for v, a, b, cx, cz in L])
    rg([(.0, 1.05, .5, 0, -.1), (.35, 1.12, .55, 0, -.1), (.7, .85, .5, 0, -.1), (.85, .36, .34, 0, 0), (1.1, .33, .33, 0, .02), (1.2, .4, .42, 0, .08), (1.35, .5, .52, 0, .1), (1.6, .56, .58, 0, .1), (1.9, .55, .57, 0, .08), (2.1, .5, .52, 0, .06), (2.15, .6, .6, 0, .04), (2.3, .6, .6, 0, .04), (2.35, .52, .52, 0, .02), (2.35 + .9 * crown, .34, .34, 0, 0), (2.35 + 1.05 * crown, .12, .12, 0, 0)])
    M.rings([[T(a, v, w) for a, w in ((-h, d0), (h, d0), (h * .4, d1), (-h * .4, d1))] for v, h, d0, d1 in ((1.52, .13, .55, .78), (1.62, .11, .55, .76), (1.9, .05, .55, .68))])   # nose
    for v, h, d, t in ((1.42, .19, .66, .04), (1.36, .17, .64, .04)): M.rings([[T(a, v + q, w) for a, w in ((-h, .45), (h, .45), (h * .6, d + .03), (-h * .6, d + .03))] for q in (-t, t)])
    for e in (-1, 1): M.rings([[T(e * (.22 + .13 * math.cos(2 * PI * i / 10)), 1.79 + .05 * math.sin(2 * PI * i / 10), w) for i in range(10)] for w in (.45, .645)]); M.rings([[T(e * .2 + a, v, w) for a, w in ((-.16, .45), (.16, .45), (.13, .69), (-.13, .69))] for v in (1.9, 1.95)]); M.rings([[T(e * a, v, w) for a, w in ((.5, -.05), (.62, -.05), (.62, .14), (.5, .14))] for v in (1.2, 1.85)])
    return M


def rough_rock(S, seed, xs, z0, z1, tops, n=60, size=(1.2, 3.4), look=None, clear=()):
    """boulders along the brow and the foot of a cliff made of blocks, scrub between them: tops(x) the height there"""
    rnd = random.Random(seed); P, B = [], []
    for k in range(n):
        x = rnd.uniform(*xs); s = rnd.uniform(*size); brow = k % 3
        if brow: P.append((x, tops(x) + .1 * s, rnd.uniform(z0, z1), s)); B.append((x + s, tops(x + s) + .1, rnd.uniform(z0 - 2, z1 - 1)))
        elif not any(a < x < b for a, b in clear): P.append((x, .1 * s, z1 + rnd.uniform(.6, 2.4), s * .6))
    S.put("boulders", rocks(P, seed).part(), look, scale=2.4); S.grow("scrub", None, B, 1.7, kind="bush")


def top_of(R):
    """how high a Solid's rock stands at x (its highest block there, a little behind the face)"""
    return lambda x: max([hi[1] for lo, hi, on in R.ops if on and lo[0] <= x < hi[0]] or [0])


def elephanta():
    S = Grounds("elephanta-caves", "Elephanta Caves"); A = S.D.add; w, H, n = 39.6, 5.4, 7; b = w / n; stone = ("stone/rock face", ["#8f806c", "#7f705c", "#a0917c", "#6b5d4b"]); R = Solid(); cz = -19
    S.put("ground", box(190, 100, .4, [at(-22, -.4, -18)], walked=True), ("materials/meadow", "meadow")); S.sheet("forecourt", [(-24, 1.2, 24, 9), (-4, 9, 4, 31), (-104, 4, -24, 8)], ("floors/flagstones", ["#8f806c", "#7f705c", "#a0917c", "#6b5d4b"]), .06, about="the forecourt and the path to the other caves")
    S.sheet("cave floors", [(-w / 2 + .05, -w - .9, w / 2 - .05, 1.1)], stone, .05); court = lambda s: (s * 28.5 - 9, s * 28.5 + 9)
    cuts = [(-w / 2, w / 2, -w - 1, 1, 0, H), (-3.2, 3.2, -w - 4.4, -w, .0, H + 1.6)] + [(s * 10.5 - 2.6, s * 10.5 + 2.6, -w - 2.4, -w, .4, H) for s in (-1, 1)] + [(*court(s), cz - 10, cz + 10, 0, 40) for s in (-1, 1)] + [(court(s)[0] + 3, court(s)[1] - 3, cz - 16, cz - 9.9, 1.0, 5.0) for s in (-1, 1)] + [(court(1)[0] + 2, court(1)[1] - 2, cz + 9.9, cz + 14, -.0, 3.2)]
    cuts += [(x - 9, x + 9, -7, 1, .5, 4.6) for x in (-62, -88)] + [(x + u - 1.9, x + u + 1.9, -11, -6.9, .7, 3.9) for x in (-62, -88) for u in (-5.6, 0, 5.6)]
    cliff(R, 172, w + 6, 16, x0=-22, seed=4, back=8, step=5.4, cuts=cuts); tops = top_of(R); S.put("rock", R.part(), ("stone/rock face", ["#8a7a66", "#786956", "#9b8b76", "#655847"]), "the hill of basalt the temple is cut from", scale=2.4, surface="wall"); S.rules.append({"parts": ["rock"], "above": 7.5, "pattern": "materials/meadow", "palette": "meadow"}); S.rules.append({"parts": ["rock"], **dict(zip(("pattern", "palette"), stone))})
    sh = lambda x, z: abs(x - 8.5) < 4.6 and abs(z + 20) < 5.2; pl = [(-w / 2 + b * i, -b * j - 1.2) for i in range(1, n) for j in range(n)]; pl = [p for p in pl if not sh(*p)]; broken = [(-w / 2 + b * 1, -b * 1 - 1.2), (-w / 2 + b * 5, -b * 1 - 1.2), (-w / 2 + b * 1, -b * 4 - 1.2)]
    pillars(A, "pillars", [p for p in pl if p not in broken], H, 1.05, about="THE PILLARS, in rows of six, ribbed like cushions under the weight of the hill"); S.put("broken pillars", Mesh().box(0, 0, 1.58, 1.58, 0, 1.5).rings([[(.78 * a, y + .35 * math.sin(3 * a + 2 * c), .78 * c) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (1.4, 2.0)]).part(at=[at(x, 0, z) for x, z in broken]), stone, "pillars the Portuguese guns broke"); A("beams", box(w, .9, .45, [at(0, H - .42, -b * j - 1.2) for j in range(n)]))
    A("linga shrine", {"type": "enclosure", "plan": {"rect": [6.2, 6.2]}, "thickness": .9, "height": H - .01, "glass": False, "openings": [o(0, 1.6, 0, 2.7, FL)], "at": [at(8.5, .0, -20)]}, about="THE SHRINE of the linga, four doors, two giants at each"); yaws = [Q * i for i in range(4)]
    gp = [(8.5 + 3.12 * math.sin(y) + s * 1.95 * math.cos(y), .05, -20 + 3.12 * math.cos(y) - s * 1.95 * math.sin(y), y) for y in yaws for s in (-1, 1)]; S.put("door giants", deity(3.6, 2, company=0).part(at=[at(*p) for p in gp]), stone, "the giants at its doors, 4.5 m with their crowns"); LG = Mesh().box(0, 0, 2.2, 2.2, 0, .9).lathe([(.42, .85), (.42, 1.6), (.3, 1.85), (.05, 1.95)], 20, 0, 0)
    S.put("lingas", LG.part(at=[at(8.5, 0, -20)] + [at(court(s)[0] + 9, .98, cz - 14, 0) for s in (-1, 1)]), ("stone/granite", "basalt")); M = Mesh(); z0 = -w - 2.9; bust(M, 0, .35, z0, 1.72); bust(M, -1.25, .5, z0 - .35, 1.5, yaw=-Q * .92, crown=.8); bust(M, 1.25, .5, z0 - .35, 1.5, yaw=Q * .92, crown=.9); S.put("Trimurti", M.part(), stone, "THE TRIMURTI, 5.5 m: Shiva the maker with a lotus, the keeper in the middle with eyes shut, the destroyer with a snake"); A("Trimurti plinth", box(6.0, 2.6, .9, [at(0, 0, -w - 2.6)]))
    P = [(s * 10.5, .42, -w - 2.34, 0) for s in (-1, 1)] + [(s * (w / 2 - .06), .42, z, -s * Q) for s in (-1, 1) for z in (-4.4, -35)]
    for i, (p, kw, ab) in enumerate(zip(P, ((4, False), (4, False), (8, True), (4, False), (6, True), (4, False)), ("SHIVA HALF WOMAN", "SHIVA who lets the Ganges fall on his hair", "the dance of Shiva", "his wedding", "Shiva who kills the demon of blindness", "the demon who shook the mountain"))): S.put(f"great relief {i + 1}", deity(3.4, *kw, company=4, seed=i).part(at=[at(*p)]), stone, ab)
    A("panel steps", box(4.6, 1.5, .42, [at(s * 10.5, 0, -w - 1.6) for s in (-1, 1)] + [at(s * (w / 2 - .75), 0, z, Q) for s in (-1, 1) for z in (-4.4, -35)])); elephanta_courts(S, court, cz, stone); rough_rock(S, 6, (-104, 60), -6, -1.5, tops, 110, look=stone, clear=((-98, -52), (-22, 22)))
    S.grow("mangoes", "mango", [(x, tops(x) - .3, z) for x, z in ((-48, -12), (-40, -30), (-12, -18), (14, -30), (4, -8), (44, -14), (52, -32), (-70, -20), (-92, -28), (-58, -36))], 11, "the wood on the hill"); S.grow("foot trees", "fig", [(-30, 16), (-46, 14), (30, 15), (46, 8), (-74, 15), (-100, 13), (12, 25), (-13, 26)], 13); S.things("benches", "modern/street/bench", [(s * 5.2, 0, 17, 0 if s > 0 else PI) for s in (-1, 1)])
    S.D.first(["ground", "Trimurti plinth"]); S.write("THE CAVES OF ELEPHANTA, on an island off Mumbai, India (about 550): a temple of Shiva cut out of the living basalt, light from three sides, an open court on either hand, and along the same hill two lesser caves with their cells. The Portuguese shot at the statues and named the island after an elephant of stone. +z the north, the way in. "
            "MEASURED (Wikipedia): 39 m from front to back, the Trimurti 5.5 m. ESTIMATED: pillars, height, courts, the lesser caves (two of four). CHANGED: most pillars stand whole, as restored." + SRC,
            [{**dict(zip(("pattern", "palette"), stone)), "scale": 1.2}], col("#94836e", "#6f604e", "ashlar"), era="550-today", region="India (Mumbai)", facts={"depth": {"value": 39, "src": "Wikipedia"}, "Trimurti": {"value": 5.5, "src": "Wikipedia"}})


def elephanta_courts(S, court, cz, stone):
    """the two courts open to the sky: in the east one a round stand for the bull and lions at a shrine's stair, in the west a shrine and the cistern under the rock; then the fronts of the lesser caves"""
    for s, nm in ((-1, "east"), (1, "west")):
        x = s * 28.5; pillars(S.D.add, f"{nm} shrine pillars", [(x + u, cz - 10.9) for u in (-4.6, -1.7, 1.7, 4.6)], 4.0, .8, about=f"the {nm} court's shrine", y=1.0); stair(S.D.add, f"{nm} shrine stair", x, cz - 9.9, (0, 1), 0, 2.2, 1.0, run=.3, rise=.2)
        S.sheet(f"{nm} court floor", [(x - 8.95, cz - 9.9, x + 8.95, cz + 9.95)], ("floors/flagstones", ["#8f806c", "#7f705c", "#a0917c", "#6b5d4b"]), .05)
    S.put("Nandi's round", Mesh().lathe([(3.4, 0), (3.4, .22), (2.9, .24), (2.9, .5), (.02, .5)], 36, -28.5, cz + 1).part(walked=True), stone, "the round stand of Shiva's bull"); S.D.add("Nandi", {"type": "component", "use": "components/nandi", "params": {}, "at": [at(-28.5, .5, cz + 1, PI)]}); S.D.add("shrine lions", {"type": "component", "use": "components/couchant-lion", "params": {}, "at": [at(-28.5 + e * 2.6, .05, cz - 8.3) for e in (-1, 1)]}, about="the lions at the stair")
    for nm in ("Nandi", "shrine lions"): S.rules.append({"parts": [nm], "pattern": stone[0], "palette": stone[1]})
    S.pool("cistern", 28.5, cz + 11.6, 13.6, 3.0, h=.4, look=stone, about="the cistern under the rock"); fr = [(x + u, -.4) for x in (-62, -88) for u in (-7.2, -4.3, -1.45, 1.45, 4.3, 7.2)]; pillars(S.D.add, "lesser caves' pillars", fr, 4.1, .8, about="THE LESSER CAVES, a verandah and three cells each", y=.5)
    for x in (-62, -88): stair(S.D.add, f"lesser stair {1 if x == -62 else 2}", x, 0.9, (0, 1), 0, 3.0, .5, run=.3, rise=.17)
    S.put("lesser lingas", Mesh().box(0, 0, 1.3, 1.3, 0, .5).lathe([(.28, .48), (.28, 1.0), (.04, 1.2)], 16).part(at=[at(x, .68, -9.6) for x in (-62, -88)]), ("stone/granite", "basalt")); S.put("lesser guards", deity(2.3, 2, company=0).part(at=[at(x + e * 2.75, .5, -6.98) for x in (-62, -88) for e in (-1, 1)]), stone)


def fence(runs, h=1.0, gap=1.7):
    """bars for `rails`: two lines and posts along each run ((x, y, z), (x, y, z)), y the ground at either end"""
    out = []
    for a, b in runs:
        n = max(1, round(math.dist(a, b) / gap)); P = [[p + (q - p) * k / n for p, q in zip(a, b)] for k in range(n + 1)]
        out += [[a[0], a[1] + e, a[2], b[0], b[1] + e, b[2]] for e in (h * .5, h)] + [[x, y - .1, z, x, y + h + .03, z] for x, y, z in P]
    return out


def worn(S, tops, x0, x1, z0, z1, x2, x3, z2, look, seed=1, edge=-5):
    """the head, the ends and the back of a cliff built of blocks (x0..x1, z0 behind, z1 its face) under one worn skin, in beds, down to the ground at x2, x3 and z2"""
    sm = lambda x: sum(tops(min(x1 - .1, max(x0 + .1, x + d))) for d in (-5, -2.5, 0, 2.5, 5)) / 5; ease = lambda q: .5 + .5 * math.cos(PI * min(1, max(0, q)))
    def f(x, z):
        n = math.sin(x * .33 + z * .21 + seed) + .6 * math.sin(x * .71 - z * .53) + .4 * math.sin(z * 1.1 + x * .15); out = max((x0 - x) / (x0 - x2), (x - x1) / (x3 - x1), 0); fall = ease(out + .06 * n * (out > 0)) * ease((z0 - z) / (z0 - z2) * (1 + .1 * n) if z < z0 else 0) * ease((z - z1) / 9 + .1 * n if z > z1 else 0)
        y = (sm(x) + .5 + .35 * n) * fall; b = y / 3.2; y = 3.2 * (math.floor(b) + min(1, max(0, (b % 1) * 1.9 - .45))) if 0 < fall < .97 else y
        return max(0, y) if edge - .1 > z or not x0 < x < x1 else y - 1.2
    S.put("worn rock", heightfield(lines(x2, x3, 2.2, x0, x1), lines(z2, z1 + 9, 1.6, edge, z1), f, holes=lambda x, z: x0 < x < x1 and z > edge, cantilever=True), look, "the back and the ends of the rock, worn in beds", scale=3)


def badami_cave(S, i, c, court, tones):
    """one cave: its shade (a darker lining of the cut, the hall's darker than the verandah's), two pillars' rows and the hall's, eave, plinth with dwarfs, steps, the cell's god"""
    x, y, w, d, h, n = c; A = S.D.add; b = w / (n + 1); X = [x - w / 2 + b * (j + 1) for j in range(n)]; v = -3.9
    for nm, z0, z1, cell in (("verandah", v, -.35, 0), ("hall", -d, v, 1)):
        L = Solid(); L.add(x - w / 2 - .4, x + w / 2 + .4, z0 - .4 * cell, z1, y - .4, y + h + .4)
        if cell: L.add(x - 1.9, x + 1.9, -d - 3.6, -d, y - .4, y + 3.4); L.cut(x - 1.44, x + 1.44, -d - 3.14, -d, y + .05, y + 2.94)
        L.cut(x - w / 2 + .06, x + w / 2 - .06, z0 + .06 * cell, z1, y + .05, y + h - .06); S.put(f"{nm} {i + 1}", L.part(), (tones[0], tones[1 + cell]), scale=1.6)
    pillars(A, f"front pillars {i + 1}", [(q, -.75) for q in X], h, .8, "post", ("THE FIRST CAVE, Shiva's", "THE SECOND, Vishnu's", "THE THIRD and greatest, Vishnu's, of 578: the date is cut in it", "THE FOURTH, highest and last, of the Jains")[i], y)
    pillars(A, f"hall pillars {i + 1}", [(q, v) for q in X] + [(q, -z) for q in X for z in (6.9, 9.9) if z < d - 1.5 and abs(q - x) > 1.8], h, .66, "post", None, y)
    A(f"eave {i + 1}", Mesh().rings([[(x + q * (w / 2 + .6), y + e, z) for e, z in ((h - .05, -1.5), (h + .7, -1.5), (h + .45, .9), (h - .1, 2.1), (h - .32, 2.1), (h - .05, .7))] for q in (-1, 1)]).part()); A(f"eave ribs {i + 1}", Mesh().rings([[(u, y + e, z) for e, z in ((h - .04, -.2), (h - .04, .7), (h - .31, 2.0), (h - .42, 2.0), (h - .2, .7), (h - .3, .0))] for u in (-.07, .07)]).part(at=[at(x - w / 2 + .5 + (w - 1) * k / (4 * n), 0, 0) for k in range(4 * n + 1)]))
    A(f"plinth {i + 1}", Mesh().box(x, .6, w + 1.2, 1.2, court - .1, y - .14).box(x, .64, w + 1.3, 1.4, y - .16, y).part(walked=True)); S.put(f"dwarfs {i + 1}", crowd(w / 2 - 1.5, .6, seed=i, robe=.1).part(at=[at(x + s * (w / 4 + .7), court + .05, 1.19) for s in (-1, 1)]), None, "the row of dancing dwarfs along the plinth" if not i else None); stair(A, f"cave steps {i + 1}", x, 0, (0, 1), 1.33, 2.4, y - court, court, run=.32, rise=.2)
    if i < 3: A(f"altar {i + 1}", Mesh().box(0, 0, 1.3, 1.3, 0, .7).lathe([(.3, .65), (.3, 1.2), (.05, 1.45)], 16).part(at=[at(x, y + .04, -d - 1.9)]))
    else: A("Mahavira", {"type": "component", "use": "components/seated-buddha", "params": {"S": .9}, "at": [at(x, y + .04, -d - 1.8)]}, about="a Jina seated in the cell")


def badami():
    S = Grounds("badami-caves", "Badami Cave Temples"); red = ("stone/rock face", ["#b5694a", "#a25a3d", "#c67b5a", "#8a4a31"]); cut = ("stone/rock face", ["#c98363", "#b87254", "#d7967a", "#a3603f"]); pave = ("floors/flagstones", ["#c48a70", "#b67b61", "#d19b82", "#a56c53"]); R = Solid(); Z = 8.0; step = .8     # (each cave's floor stands `step` over its court, a ledge Z deep)
    C = [(31, 3.2, 21, 12.0, 4.2, 4), (4, 7.2, 18, 9.0, 4.0, 4), (-27, 11.0, 24, 14.0, 4.8, 6), (-57, 14.0, 13, 8.0, 3.8, 4)]; E = [43.5, 15.0, -13.0, -48.5, -66.5]; Y = [c[1] - step for c in C]; cuts = []                # (+x is the west: the first cave is the westernmost, the lake lies to the north-east)
    for x, y, w, d, h, n in C: cuts += [(x - w / 2, x + w / 2, -d, 2, y, y + h), (x - 1.5, x + 1.5, -d - 3.2, -d, y, y + 3.0)]
    S.put("ground", box(176, 130, .4, [at(-14, -.4, 19)], walked=True), ("stone/sand", ["#b98a68", "#a87a5a", "#c99a78", "#93684a"])); cliff(R, 140, 15, 30, x0=-16, seed=8, back=5, step=5, lean=.3, cuts=cuts); tops = top_of(R)
    for y, a, b in zip(Y, E, E[1:]): R.add(b, a, 0, Z, 0, y)
    for x, y, w, *_ in C: R.add(x - w / 2 - .5, x + w / 2 + .5, -3, .1, 0, y)                 # (the face leans back in its beds: each cave's sill reaches out to the plinth)
    S.put("rock", R.part(walked=True), red, "the cliff of red sandstone over the lake Agastya", scale=3); worn(S, tops, -86, 54, -20, 0, -102, 74, -45.5, red)
    steps = Mesh(); W = 2.6; zi = Z - W; runs = [((a - .1, y, Z - .08), (b + .1, y, Z - .08)) for y, a, b in zip(Y[1:], E[1:], E[2:])] + [((32.7, Y[0], Z - .08), (E[0] - .1, Y[0], Z - .08)), ((E[1] + .1, Y[0], Z - .08), (29.3, Y[0], Z - .08)), ((E[0] - .08, Y[0], .1), (E[0] - .08, Y[0], Z - .1)), ((E[4] + .08, Y[3], .1), (E[4] + .08, Y[3], Z - .1))]
    for i in range(3):
        n = math.ceil((Y[i + 1] - Y[i]) / .2); r = (Y[i + 1] - Y[i]) / n; x = E[i + 1]; [steps.box(x + .3 * (n - j - .5), Z - W / 2 - .12, .3, W - .24, Y[i] - .05, Y[i] + r * (j + 1)) for j in range(n)]; L = .3 * n
        runs += [((x + L, Y[i], z), (x + .05, Y[i + 1], z)) for z in (zi + .1,)] + [((x - .08, Y[i + 1], .1), (x - .08, Y[i + 1], zi + .1))]; runs.append(((x + L, Y[i] + .0, Z - .2), (x + .05, Y[i + 1], Z - .2)))
        S.sheet(f"court {i + 1}", [(E[i + 1] + .15, 1.3, E[i] - .15, zi), (E[i + 1] + L + .05, zi, E[i] - .15, Z - .15)], pave, .05, Y[i], "each cave's forecourt on its ledge" if not i else None)
    S.sheet("court 4", [(E[4] + .15, 1.3, E[3] - .15, Z - .15)], pave, .05, Y[3]); S.put("ledge steps", steps.part(walked=True), pave, "the steps from cave to cave"); stair(S.D.add, "stair 1", 31, 0, (0, 1), Z, 3.2, Y[0], run=.3, rise=.19); S.put("rails", rails(fence(runs), .03), IRON, "iron rails along the ledges")
    for i, c in enumerate(C): badami_cave(S, i, c, Y[i], (cut[0], ["#7d4631", "#6f3c2a", "#8a5039", "#5d3022"], ["#4f2b1f", "#432419", "#5b3326", "#371c13"]))
    side = lambda i, s, z, h, arms, dance, ab: (C[i][0] + s * (C[i][2] / 2 - .05), C[i][1] + .25, z, -s * Q, h, arms, dance, ab)
    G = [(43.2, 2.65, .62, 0, 3.0, 18, True, "SHIVA WHO DANCES with eighteen arms, by the first cave's door"), side(0, -1, -2.1, 2.6, 4, False, "Shiva and Vishnu in one body"), side(1, 1, -2.1, 2.6, 8, True, "VISHNU who strides over the world"), side(1, -1, -2.1, 2.6, 4, False, "the Boar who lifts the earth"), side(2, 1, -2.1, 3.1, 8, False, "VISHNU enthroned on the serpent"), side(2, -1, -2.1, 3.1, 8, True, "the Strider again, greater"), side(2, 1, -6.5, 2.9, 4, False, "the Man-lion"), side(2, -1, -6.5, 2.9, 4, False, "Vishnu and Shiva in one"), side(3, 1, -2.1, 2.4, 2, False, "a Jina standing so long in thought that the vines climb him"), side(3, -1, -2.1, 2.4, 2, False, "a Jina under the serpent's hoods")]
    S.put("dancer's wall", box(3.2, 1.0, 4.6, [at(43.2, Y[0] - .1, .1)]), cut)
    for i, (x, y, z, yw, h, arms, dance, ab) in enumerate(G): S.put(f"god {i + 1}", deity(h, arms, dance, 2, i).part(at=[at(x, y, z, yw)]), cut, ab)
    badami_lake(S, tops, red); rough_rock(S, 3, (-84, 52), -7, -1.2, tops, 130, look=red, clear=[(E[4] - 2, E[0] + 3)])
    S.write("THE CAVE TEMPLES OF BADAMI, Karnataka, India, capital of the early Chalukyas (6th and 7th centuries): three Hindu caves and, higher, a Jain one, up a cliff of red sandstone over a tank; each a forecourt on a ledge, a verandah, a hall of pillars and a small square cell at the back. A later fort keeps the top of the rock. +z the north-west, the town; the lake to the north-east. "
            "WELL KNOWN: the plan of each, the third of AD 578. MEASURED (OpenStreetMap, ODbL): where the lake lies. ESTIMATED: every size (fronts 13 to 24 m). CHANGED: a corner of the lake only, and nearer." + SRC,
            [{"pattern": cut[0], "palette": cut[1], "scale": 1.3}], col("#c47c5c", "#8e5038", "ashlar"), era="578-today", region="India (Badami, Karnataka)")


def badami_lake(S, tops, red):
    """the tank Agastya with its steps, a small temple on its bank; the fort's wall, tower and granary on the rock; trees"""
    st = ("stone/ashlar", ["#b9765a", "#a8674c", "#c78769", "#90563e"]); G = Mesh(); x0, x1, z0, z1 = -100, -22, 44, 82; G.box((x0 + x1) / 2, z0 - 3.2, x1 - x0 + 6.4, 1.6, -.1, .34); [G.box((x0 + x1) / 2, z0 - 2.4 + .8 * i + .4, x1 - x0 + 4, .82, -.1, .3 - .07 * i) for i in range(3)]; [G.box(x1 + 2.4 - .8 * i - .4, (z0 + z1) / 2, .82, z1 - z0, -.1, .3 - .07 * i) for i in range(3)]; G.box(x1 + 3.2, (z0 + z1) / 2, 1.6, z1 - z0, -.1, .34)
    S.put("ghats", G.part(walked=True), st, "the steps of the tank"); S.D.add("Agastya lake", flow([((x0 + x1) / 2, .1, (z0 + z1) / 2)], kind="sheet", r=r4((x1 - x0) / 2 - .01), h=r4((z1 - z0) / 2 - .01), run=[.02, .03]), about="THE LAKE AGASTYA")
    tx, tz = -66, 34; S.put("bank temple", Mesh().box(tx, tz, 8.4, 6.4, 0, .9).box(tx + .0, tz - .6, 5.0, 4.2, .88, 4.0).box(tx, tz, 7.8, 5.9, 3.98, 4.4).box(tx, tz - .6, 4.6, 4.2, 4.38, 5.2).box(tx, tz - .6, 3.7, 3.4, 5.18, 6.1).box(tx, tz - .6, 2.7, 2.5, 6.08, 6.9).lathe([(1.2, 6.88), (1.35, 7.3), (.9, 7.9), (.2, 8.2), (.25, 8.5), (.02, 9.0)], 8, tx, tz - .6).part(), st, "a small temple on the bank, as the Bhutanatha stands on the far one")
    pillars(S.D.add, "bank temple pillars", [(tx + u, tz + 2.4) for u in (-3.3, -1.2, 1.2, 3.3)], 3.1, .5, "post", None, .88); S.leaf("islamic", tx, .88, tz + 1.5, 0, 1.2, 2.3, color="#5a3a24"); stair(S.D.add, "bank temple stair", tx, tz + 3.2, (0, 1), 0, 2.0, .9, run=.3, rise=.18)
    xs = list(range(-78, 46, 6)); z = -13.0; W = Mesh(); f = lambda x: min(tops(x - 3), tops(x + 2.9), tops(x)); [W.box(x, z, 6.02, 1.6, f(x) - .6, f(x) + 3.4) for x in xs]; [W.box(x + u, z + .5, 1.1, .55, f(x) + 3.38, f(x) + 4.2) for x in xs for u in (-2, 0, 2)]; [W.lathe([(3.3, f(x) - 1.2), (3.0, f(x) + 5.2), (3.3, f(x) + 5.3), (3.3, f(x) + 6.2), (2.7, f(x) + 6.2), (2.7, f(x) + 5.4)], 20, x, z) for x in (-78, -36, 6, 42)]
    S.put("fort wall", W.part(), ("stone/rubble", ["#a86a4e", "#96593f", "#b97b5d", "#7e4831"]), "THE FORT's wall and towers on the rock (Tipu Sultan's, 18th century)"); gx = -16; gy = tops(gx) - .3; S.put("granary", Mesh().lathe([(3.6, gy), (3.5, gy + 4), (2.9, gy + 5.6), (1.6, gy + 6.8), (.1, gy + 7.2)], 28, gx, -19).part(), st, "a round granary of the fort")
    S.lawn("lawns", [(-12, 16, 20, 42), (26, 16, 62, 42), (-12, 47, 20, 78), (26, 47, 62, 78)], about="the keepers' lawns"); S.sheet("paths", [(20.5, 11, 25.5, 82), (-12, 42.5, 20.4, 46.5), (25.6, 42.5, 62, 46.5), (-80, 11, 20.4, 14), (25.6, 11, 62, 14)], ("floors/flagstones", ["#b9765a", "#a8674c", "#c78769", "#90563e"]), .06); S.hedge("hedges", [(-12, 15, 20, 15.7), (26, 15, 62, 15.7)], 0, .8); S.grow("neems", "ash", [(44, 30), (24, 40), (6, 33), (-10, 52), (30, 62), (52, 54), (-46, 30), (-88, 30), (8, 70)], 10, "neems and tamarinds below"); S.grow("palms", "palm", [(-14, 74), (-15, 60), (-40, 36), (-58, 27), (-78, 37)], 12)


def dambulla():
    S = Grounds("dambulla-caves", "Dambulla Cave Temple"); A = S.D.add; W, D, H, P = 78.0, 19.0, 6.4, 1.2; R = Solid(); rooms = [(-32, 10, 15), (-12, 28, 23), (18, 27, 20), (36, 8, 12)]; cuts = [(x - w / 2, x + w / 2, -d, -.0, P, P + H * (.8 if w < 12 else 1)) for x, w, d in rooms]; cliff(R, 100, D + 8, 21, seed=5, back=1, step=6.2, lean=-.9, cuts=cuts); tops = top_of(R); R.cut(-W / 2 - 3, W / 2 + 3, 0, 9, 0, 7.8); A("rock", R.part(), about="the black rock, 160 m over the plain, leaning out over the caves; a groove along it throws the rain off")
    A("terrace", box(W + 6, 12, P, [at(0, 0, 6.0)], walked=True)); [stair(A, f"stair {i + 1}", x, 6, (0, 1), 6, 6, P) for i, x in enumerate((-28, 28))]; n = 20; b = W / n; z1 = 3.6; A("gallery", {"type": "wall", "width": W, "height": 4.78, "thickness": .55, "glass": False, "openings": [o((i + .5) * b, 2.6, 0, 2.0, RD) for i in range(n)], "at": [at(0, P, z1)]}, about="THE WHITE GALLERY along the caves, of 1938: arches and gables half Kandyan, half colonial"); A("gallery roof", Mesh().rings([[(x, y, z) for y, z in ((P + 5.6, -.02), (P + 5.9, -.02), (P + 4.75, z1 + 1.0), (P + 4.5, z1 + 1.0))] for x in (-W / 2 - .5, W / 2 + .5)]).part())
    dr = [(x + u, 1.7) for x, w, d in rooms for u in ((-w / 4, w / 4) if w > 12 else (0,))]; A("cave walls", {"type": "wall", "width": W, "height": 5.9, "thickness": .7, "glass": False, "openings": sorted([o(x + W / 2, w, 0, 2.3, RD) for x, w in dr] + [o(x + W / 2 + u, 1.2, 1.1, 2.3, FL) for x, w, d in rooms if w > 12 for u in (0, -w * .42, w * .42)], key=lambda q: q["at"]), "at": [at(0, P, .68)]}, about="the white walls that close the caves"); gx = [-28, -12, 11, 25]; A("gate gables", {"type": "screen", "outline": [[-2.6, 0], [2.6, 0], [2.6, 1.0], [1.5, 1.4], [0, 3.0], [-1.5, 1.4], [-2.6, 1.0]], "t": .5, "at": [at(x, P + 4.55, z1 - .02) for x in gx]})
    def sleeper(nm, x, z, L, about):
        M = Mesh(); k = 14; f = L / 14; sec = [(-6.9, .55, .3, .3), (-6.5, .75, .5, .5), (-4.4, .8, .55, .55), (-2.0, 1.05, .8, .7), (0, 1.15, .8, .78), (1.5, 1.05, .75, .72), (3.0, 1.45, .95, .95), (4.0, 1.5, 1.0, .95), (4.6, .9, .7, .6), (4.8, .5, .5, .55)]
        M.rings([[(x + f * u, P + .75 + f * (h * .5 + h * .62 * math.sin(2 * PI * i / k)), z + f * d * math.cos(2 * PI * i / k)) for i in range(k)] for u, h, d, v0 in sec]); hd = Mesh(); hd.lathe([(.01, -.95), (.5, -.85), (.78, -.35), (.8, .15), (.6, .7), (.34, .9), (.3, 1.1), (.05, 1.3)], 20); hd.V = [(x + f * (5.7 + b_), P + .75 + f * (1.05 + a_), z + f * c_) for a_, b_, c_ in hd.V]; o_ = len(M.V); M.V += hd.V; M.F += [tuple(i + o_ for i in t) for t in hd.F]
        M.rings([[(x + f * (5.5 + .9 * u), P + .75 + f * v, z + f * .45 * w) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v in (-.02, .3)]); A(nm, M.part(), about=about); A(nm + " bed", box(L * 1.08, f * 2.6, .78, [at(x, P, z)]))
    sleeper("sleeping Buddha", -32, -14.1, 8.8, "THE BUDDHA at his end, in the first cave, cut from the rock: 14 m (9 m here)"); sleeper("sleeping Buddha 2", 18, -17.0, 9.0, "the sleeper of the third cave")
    sb = [(-25 + 3.1 * i, -20.6, 0) for i in range(9)] + [(-25.2, -4.5 - 3.0 * i, Q) for i in range(5)] + [(1.3, -4.5 - 3.0 * i, -Q) for i in range(5)] + [(5.2, -4 - 3.0 * i, Q) for i in range(4)] + [(30.8, -4 - 3.0 * i, -Q) for i in range(4)] + [(33.4 + 2.6 * i, -10.6, 0) for i in range(3)]; A("seated Buddhas", {"type": "component", "use": "components/seated-buddha", "params": {"S": .62}, "at": [at(x, P + .68, z, y) for x, z, y in sb]}, about="a hundred and fifty Buddhas sit and stand along the walls"); A("Buddha benches", box(2.0, 1.9, .7, [at(*(x, P, z), y) for x, z, y in sb])); A("dagoba", Mesh().lathe([(2.6, P), (2.6, P + .5), (2.1, P + .55), (1.95, P + 1.5), (1.5, P + 2.4), (.7, P + 2.9), (.6, P + 2.95), (.6, P + 3.4), (.3, P + 3.5), (.02, P + 5.0)], 28, -10, -11).part(), about="the little stupa of the second cave")
    king = Mesh().lathe([(.62, 0), (.62, .22), (.42, .24), (.46, .7), (.38, 1.5), (.34, 1.9), (.44, 2.3), (.5, 2.55), (.4, 2.72), (.15, 2.8), (.13, 2.95), (.23, 3.05), (.25, 3.25), (.2, 3.45), (.26, 3.5), (.12, 3.9), (.02, 4.3)], 16); [king.rings([[(s * (.44 + a), v, c + .1 * b) for a, b in ((-.1, -1), (.1, -1), (.1, 1), (-.1, 1))] for v, a_, c in ((2.5, 0, 0), (1.9, .1, .06), (1.75, .12, .34))]) for s in (-1, 1)]; S.put("standing figures", king.part(at=[at(x, P, z) for x, z in [(-22 + 4.2 * i, -18.0) for i in range(6)] + [(8.5 + 4.6 * i, -14.6) for i in range(5) if i != 2]]), ("stone/plaster", ["#d9a53a", "#c9922c", "#e6bb5c", "#a8432f"]), "Buddhas standing, and the kings Valagamba and Nissanka Malla among them")
    M = Mesh(); [M.rings([[(x + q_ * (a * math.cos(2 * PI * i / 20)), v, z + b * math.sin(2 * PI * i / 20)) for i in range(20)] for v, q_ in ((P + H - .25, 1), (P + H - .2, .3))]) for x, z, a, b in ((-12, -11, 11, 9), (18, -10, 10.5, 8))]; S.put("painted heavens", M.part(), ("ornament/rosette 10", ["#a8432f", "#d9a53a", "#e8d6a4", "#7d3020"]), "the painted roof: a thousand Buddhas over the rock's every fold"); dambulla_way(S, W, P, tops, rooms, b, z1)
    S.write("THE CAVE TEMPLE OF DAMBULLA, Sri Lanka: King Valagamba hid here from invaders in the first century BC, and when he had his throne again made the caves a temple; kings up to the 18th century filled and painted them. Five caves, over 150 Buddhas, 2,100 square metres of painted rock. +z the south. "
            "MEASURED (Wikipedia): the sleeping Buddha 14 m, the rock 160 m. ESTIMATED: the caves' sizes (the greatest 28 by 23 m). CHANGED: four rooms for five; the sleepers 9 m; the terrace 9 m over the land, for 160 m. LEFT OUT: the golden temple of 2001 at the foot of the hill." + SRC,
            [{"parts": ["sleeping Buddha", "sleeping Buddha 2", "seated Buddhas"], **col("#d9a53a", "#b98726")}, {"parts": ["sleeping Buddha bed", "sleeping Buddha 2 bed", "Buddha benches"], "pattern": "ornament/braid", "palette": ["#a8432f", "#e0c98a", "#8a3424", "#d8b45c"]}, {"parts": ["rock"], "side": "in", "pattern": "ornament/rosette 10", "palette": ["#a8432f", "#d9a53a", "#e8d6a4", "#7d3020"]}, {"parts": ["gallery roof"], "pattern": "roofs/coppi", "palette": "coppi-terracotta"}, {"parts": ["rock"], **ROCK(["#6e665c", "#5c554c", "#80776c", "#4a443c"])}, {"parts": ["gallery", "cave walls", "gate gables", "dagoba"], "surface": "wall", **col("#f1ede2", "#dcd6c6")}, {"parts": ["gallery", "cave walls", "gate gables", "dagoba"], **col("#f1ede2", "#dcd6c6")}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite"}, {"pattern": "stone/ashlar", "palette": "granite"}], col("#f1ede2", "#dcd6c6"), era="-80-today", region="Sri Lanka (Dambulla)", facts={"Buddha": {"value": 14, "src": "Wikipedia"}})


def dambulla_way(S, W, P, tops, rooms, b, z1):
    """the rock's back; door leaves; the court before the caves with its lotus basin, bo tree and gatehouse; all lifted onto the shoulder of the hill, and the steps and ramps of rock up to it"""
    dark = ("stone/rock face", ["#6e665c", "#5c554c", "#80776c", "#4a443c"]); gran = ("stone/ashlar", "granite"); white = ("stone/plaster", "plaster-white"); H = 9.0; S.leaves("persian", "cave walls", **{"from": [0, -40]}); worn(S, tops, -50, 50, -28, 0, -62, 62, -52, dark, 4, edge=-9)
    S.put("court", box(W + 24, 20, .5, [at(0, -.48, 20.9)], walked=True), ("floors/flagstones", ["#a79c8a", "#978c7a", "#b8ad9b", "#7f7564"]), "the court of swept sand and slabs before the caves"); S.put("side courts", box(9, 12, .5, [at(s * (W / 2 + 7.5), -.48, 6) for s in (-1, 1)], walked=True), ("stone/sand", "sandstone"))
    S.pool("lotus basin", 14, 20, 5, 5, .02, rim=.4, h=.6, look=white, about="the lotus basin"); S.put("bo tree terrace", Mesh().lathe([(3.6, .0), (3.6, 1.3), (3.3, 1.35), (3.2, 1.1), (.02, 1.1)], 8, -16, 21).part(), white, "the bo tree in its walled terrace"); S.grow("bo tree", "ash", [(-16, 1.05, 21)], 10); S.grow("frangipani", "magnolia", [(28, .0, 24), (-34, .0, 24), (40, .0, 14)], 5)
    g = 30.9; S.put("gatehouse", {"type": "wall", "width": 9, "height": 4.2, "thickness": 2.4, "glass": False, "openings": [o(4.5, 2.4, 0, 2.2, RD)], "at": [at(0, 0, g)]}, white, "the white gatehouse at the head of the steps"); S.put("gatehouse roof", {"type": "roof", "form": "hip", "width": 9, "length": 2.4, "pitch": 34, "overhang": .9, "at": [at(0, 4.18, g - 1.2)]}, ("roofs/coppi", "coppi-terracotta")); S.leaves("persian", "gatehouse", (0, 30)); S.wall("court wall", [(-4.5, 29.7), (-50.5, 29.7), (-50.5, 1)], 1.1, .5, 0, white); S.wall("court wall east", [(4.5, 29.7), (50.5, 29.7), (50.5, 1)], 1.1, .5, 0, white)
    S.put("oil lamps", Mesh().lathe([(.3, 0), (.3, .1), (.08, .16), (.08, 1.1), (.34, 1.2), (.34, 1.26), (.02, 1.22)], 12).part(at=[at(x, P, 9.4) for x in (-20, -6, 6, 20)]), ("materials/hammered", "brass"), "lamps for coconut oil"); S.raise_by(H)
    S.put("hill core", box(100.4, 57, H - .02, [at(0, 0, 1.6)]), dark); Z0, Z1 = 32.0, 62.0; way = lambda x: abs(x) < 3.6; n = 50; run = (Z1 - Z0 - 3) / n
    def hill(x, z): q = max(0, (z - Z0) / (Z1 - Z0), (abs(x) - 52) / 14, (-52 - z) / 9); q = min(1, q); y = H * (.5 + .5 * math.cos(PI * q)); return y + (.55 * math.sin(x * .37) * math.sin(z * .31) - .2 if 0 < q < 1 else -.06)
    xs, zs = lines(-66, 66, 2.6, -3.7, -3.5, 3.5, 3.7, -52, 52), lines(-61, 62, 2.6, Z0, 29.9, -52); f = lambda x, z: min(hill(x, z), H - max(0, z - Z0) / (Z1 - Z0 - 3) * H - .5) if way(x) and z > Z0 else hill(x, z) - (.3 if z > Z1 - 3.5 and abs(x) < 10 else 0); hole = lambda x, z: abs(x) < 50.4 and -27 < z < 30.5; green, rock_ = parted(xs, zs, f, lambda x, z: .9 - abs(math.sin(x * .09 + .6) + .5 * math.sin(z * .23 + x * .05)) * 1.6, hole); S.put("hill", green, ("materials/meadow", ["#6f7f3f", "#607037", "#808f50", "#8c8455"]), "the shoulder of the hill"); S.put("bare rock", rock_, dark, "bare black rock between the grass")
    st = Mesh(); [st.box(0, Z0 + run * (i + .5), 6.0, run, H - H / n * (i + 1) - .8, H - H / n * (i + 1) + .05) for i in range(n)]; st.box(0, Z0 - .6, 6.0, 1.3, H - .8, H + .04); S.put("way up", st.part(walked=True), ("stone/ashlar", ["#8b8376", "#7a7266", "#9d9588", "#665f54"]), "THE WAY UP, steps cut in the slope of the rock"); CW = Mesh(); [CW.rings([[(s * 3.3 + u, v, z) for u, v in ((-.29, t - 1.6), (.29, t - 1.6), (.29, t), (-.29, t))] for z, t in ((Z0 - 1.25, H + .3), (Z0, H + .3), (Z0 + run * n, .3), (Z0 + run * n + .5, .3))]) for s in (-1, 1)]; S.put("way walls", CW.part(), ("stone/ashlar", ["#8b8376", "#7a7266", "#9d9588", "#665f54"]), "low walls of stone on either side"); S.put("way rails", {**rails([[s * 2.9, H + e, Z0, s * 2.9, e, Z0 + run * n] for s in (-1, 1) for e in (.5, 1.0)] + [[s * 2.9, H - H * i / 15 - .2, Z0 + run * n * i / 15, s * 2.9, H - H * i / 15 + 1.03, Z0 + run * n * i / 15] for s in (-1, 1) for i in range(16)], .04), "cantilever": True}, IRON)
    S.sheet("foot court", [(-9, Z1 - 3, 9, 68)], ("floors/flagstones", "granite"), .06); S.put("ground", box(132, 12, .4, [at(0, -.4, 64.5)], walked=True), ("materials/meadow", ["#6f7f3f", "#607037", "#808f50", "#8c8455"])); rnd = random.Random(8); T = []
    while len(T) < 46:
        x, z = rnd.uniform(-63, 63), rnd.uniform(-58, 60)
        if abs(x) > 6 and (z > 34 or abs(x) > 54 or z < -54) and all(math.dist((x, z), (a, c)) > 5.5 for a, _, c in T): T.append((x, f(x, z) - .2, z))
    S.grow("dry forest", "laurel", T[::2], 9, "the dry forest of the hill"); S.grow("palms", "palm", T[1::4], 10); S.grow("flame trees", "ash", T[3::4], 8); S.put("boulders", rocks([(x + 2.4, y + .1, z + 1.5, 1.2) for x, y, z in T[::3]], 6).part(), dark)
    S.D.first(["ground", "hill core", "court", "side courts", "terrace", "rock", "worn rock", "sleeping Buddha bed", "sleeping Buddha 2 bed", "Buddha benches"])


def longyou():
    S = Grounds("longyou-caves", "Longyou Caves"); A = S.D.add; W, D, H = 30.0, 34.0, 20.0; T = 5.0; k = 20; y0 = -16.0                                                   # the roof falls from the mouth at +z down to the back
    M = Mesh(); xo, zo0, zo1 = W / 2 + T, -D / 2 - T, D / 2 + T; roof = lambda z: 2.2 - (D / 2 - z) * .32
    B = Mesh(); [B.box(s * (W / 2 + T / 2), 0, T, D + 2 * T, y0 - 3, 0) for s in (-1, 1)]; B.box(0, zo0 + T / 2, W, T, y0 - 3, 0); [B.box((a + b) / 2, zo1 - T / 2, b - a, T, u, v) for a, b, u, v in ((-W / 2, PORTAL[0], y0 - 3, 0), (PORTAL[1], W / 2, y0 - 3, 0), (*PORTAL, y0 - 3, y0), (*PORTAL, y0 + 4.6, 0))]; A("rock", B.part(walked=True), about="the siltstone of the hill"); z1 = D / 2 - 9.0
    A("roof", Mesh().rings([[(x, y, z) for y, z in ((min(roof(z1), -.02) - .9, z1), (0, z1), (0, -D / 2), (roof(-D / 2), -D / 2))] for x in (-W / 2, W / 2)]).part(walked=True), about="THE ROOF, slanting down with the layers of the rock, scored in parallel lines"); A("floor", box(W, D, 1.0, [at(0, y0 - 1.0, 0)], walked=True))
    pz = [(-7.5, 1.0), (7.5, 1.0), (0, -7.5), (-8.5, -11.5), (8.5, -11.5)]; [A(f"pillar {i + 1}", Mesh().rings([[(x + u, y, z + v) for u, v in ((-.5 * q, -1.5 * q), (.5 * q, -1.5 * q), (1.35 * q, 1.5 * q), (-1.35 * q, 1.5 * q))] for y, q in ((y0 - .02, .9), (-5.5, 1.0), (-2.0, 1.2))]).part(), about="PILLARS shaped like fish tails, 2 m through, three to five in each cave" if not i else None) for i, (x, z) in enumerate(pz)]
    n = math.ceil(-y0 / .2); half = n // 2; s1 = Mesh(); r = .3                                                        # stairs: along the front wall down, a landing, back
    [s1.box(-W / 2 + 1.2 + r * (j + .5), D / 2 - 1.25, r, 2.5, y0, -.2 * (j + 1)) for j in range(half)]; xl = -W / 2 + 1.2 + r * half; s1.box(xl + 1.3, D / 2 - 2.5, 2.6, 5.0, y0, -.2 * half); [s1.box(xl - r * (j + .5), D / 2 - 3.75, r, 2.48, y0, y0 + (-.2 * half - y0) * (1 - (j + 1) / (n - half))) for j in range(n - half - 1)]; s1.box(-W / 2 + .6, D / 2 - 1.25, 1.2, 2.5, y0, 0) ; A("stairs", s1.part(walked=True), about="the steps down")
    A("stair rail", rails([[x0_, y_ + 1.0, D / 2 - 2.5, x1_, y1_ + 1.0, D / 2 - 2.5] for x0_, y_, x1_, y1_ in ((-W / 2 + 1.2, 0, xl, -.2 * half),)] + [[-W / 2 + 1.2 + r * j, -.2 * j - .25, D / 2 - 2.47, -W / 2 + 1.2 + r * j, 1.0 - .2 * j, D / 2 - 2.47] for j in range(0, half + 1, 5)], .035)); A("landing rail", rails([[xl + .1, -.2 * half + h, D / 2 - 4.95, xl + 2.55, -.2 * half + h, D / 2 - 4.95] for h in (.5, 1.0)] + [[xl + 2.55, -.2 * half + h, D / 2 - 4.95, xl + 2.55, -.2 * half + h, D / 2 - .05] for h in (.5, 1.0)] + [[x, -.2 * half - .1, z, x, -.2 * half + 1.05, z] for x, z in ((xl + .1, D / 2 - 4.95), (xl + 2.55, D / 2 - 4.95), (xl + 2.55, D / 2 - 2.5))], .035))
    A("mouth rail", {"type": "enclosure", "plan": {"rect": [W + .5, 9.5]}, "thickness": .25, "height": 1.0, "openings": [], "faces": {"0": [o(-W / 2 + .9, 1.4, 0, 1.0, FL)]}, "at": [at(0, -.02, D / 2 - 4.5)]}); A("relief", Mesh().plate([(-1.6, -.5), (-1.3, .1), (-1.5, .9), (-1.0, .6), (-.4, .75), (.8, .7), (1.5, 1.3), (1.3, .6), (1.7, .2), (1.1, .1), (1.0, -.6), (.75, -.6), (.6, .0), (-.6, .0), (-.9, -.6), (-1.15, -.6)], 0, .12).part(at=[at(4, y0 + 3.2, -D / 2)]), about="a horse, a bird and a fish cut in one wall: the only picture"); longyou_hill(S, .2 - y0, xo, zo1)
    S.write("THE LONGYOU CAVES, Zhejiang, China: two dozen halls cut by hand from the siltstone of a low hill by the river before about 200 BC, a million cubic metres of rock, and no book says a word of them. In 1992 a villager emptied a pond said to have no bottom and found stairs; the other ponds on the hill are caves still full of water. +z the way up. "
            "MEASURED (Wikipedia): each cave over 1000 m2 and up to 30 m high. ESTIMATED: this one (30 by 34 m, 18 m high), pillars, steps, the hill and its ponds. CHANGED: a level cutting leads through the foot of the hill to a door in the cave's wall, so that it is found from the front; the old way is the mouth on top, with its steps down." + SRC,
            [{"parts": ["rock", "roof"], "surface": "floor", "pattern": "materials/meadow", "palette": GRASS[0]}, {"parts": ["stair rail", "landing rail"], **col("#5a5650", "#45413c", "metal")}, {"parts": ["floor", "stairs"], "pattern": "stone/sand", "palette": ["#a8876a", "#967658", "#b8987b", "#7f6147"]}, {"pattern": "stone/chisel lines", "palette": SILT}], col("#b08c6c", "#8a694d", "ashlar"), era="-200-today", region="China (Longyou, Zhejiang)", facts={"area": {"value": 1000, "src": "Wikipedia"}})


SILT = ["#b08c6c", "#a37f60", "#bd9a7b", "#8a694d"]; GRASS = ["#6f8a44", "#607a3a", "#809a52", "#8c8f58"], ["#93a05c", "#a3a86a", "#84954f", "#b0a877"]; PORTAL = (8.0, 12.0)


def longyou_hill(S, H, xo, zo):
    """the hill over the cave, H high: everything so far lifted onto it; the ponds that are other caves, the steps up, the bamboo, the name on a stone"""
    add_patterns("stone", {"chisel lines": {"size": [1.6, 1.2], "palette": SILT, "palettes": ["sandstone"], "_about": "a rock face dressed with the chisel in level bands, slanting strokes in each (the caves of Longyou)", "layers": [{"field": "cloud", "colors": [0, 2], "freq": 3, "amount": 1}, {"shape": "path", "d": "M-0.06 -0.19L-0.035 -0.19L0.06 0.19L0.035 0.19Z", "fill": 1, "grid": {"n": [14, 3]}}, {"shape": "rect", "w": 1.6, "h": 0.022, "fill": 3, "grid": {"n": [1, 3], "offset": 0.0}}, {"field": "speckle", "colors": [1, 2, 3], "grain": 0.012, "amount": 0.5, "alpha": 0.35}]}})
    S.pool("cave pool", 8, -3, 6, 5, y=.2 - H, rim=.3, h=.4, look=("stone/chisel lines", SILT), about="the water that is left"); S.raise_by(H); pits = [(34, -12, 12, 9), (40, 10, 9, 11), (56, -2, 10, 8), (35, 27, 9, 7)]; x0, x1, z0, z1 = -25, 65, -27, 34
    def hill(x, z): d = math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1)); q = min(1, d / 32); return H * (.5 + .5 * math.cos(PI * q)) + (.5 * math.sin(x * .31) * math.sin(z * .27) if 4 < d < 30 else 0)
    c0, c1, cz = PORTAL[0] - 1.4, PORTAL[1] + 1.4, z1 + 32; cut = lambda x, z: c0 < x < c1 and zo < z < cz     # (the cutting to the cave's door)
    way = lambda x, z: -3.4 < x < 3.4 and z > zo; f = lambda x, z: min(hill(x, z), max(0, H - (z - zo - 6) * .5) - .25) if way(x, z) else hill(x, z); inside = lambda x, z: abs(x) < xo and abs(z) < zo or cut(x, z) or any(abs(x - a) < w / 2 and abs(z - b) < l / 2 for a, b, w, l in pits)
    xs = lines(-58, 98, 2.2, -xo, xo, -3.5, -3.3, 3.3, 3.5, c0, c1, *[a + s * w / 2 for a, _, w, _ in pits for s in (-1, 1)]); zs = lines(-60, 72, 2.2, -zo, zo, zo + 6, cz, *[b + s * l / 2 for _, b, _, l in pits for s in (-1, 1)]); dry = lambda x, z: math.sin(x * .17 + 1.3 * math.sin(z * .11)) + math.sin(z * .19 + x * .05) + .5 * math.sin(x * .53 - z * .41) - .55
    green, pale = parted(xs, zs, f, lambda x, z: dry(x, z), inside); S.put("hill", green, ("materials/meadow", GRASS[0]), "PHOENIX HILL, a low hill by the river Qu"); S.put("dry grass", pale, ("materials/meadow", GRASS[1]), "lighter, drier grass on it")
    longyou_cutting(S, hill, zo, c0, c1, cz); longyou_rocks(S, H, hill, lambda x, z: inside(x, z) or abs(x) < 7 or c0 - 3 < x < c1 + 3 and z > 0 or abs(x) < xo + 3 and abs(z) < zo + 3, zo, pits)
    W = Mesh()
    for a, b, w, l in pits: q = lambda e, y: [(a + s * (w / 2 + e), y, b + t * (l / 2 + e)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; W.rings([q(.5, H - 5), q(.5, H + .12), q(-.02, H + .12), q(-.02, H - 5)], loop=True); S.D.add(f"pond {pits.index((a, b, w, l)) + 1}", flow([(a, H - 1.6, b)], kind="sheet", r=r4(w / 2), h=r4(l / 2)))
    S.put("pond walls", W.part(), ("stone/chisel lines", SILT), "the mouths of other caves, never pumped dry"); S.put("pond rails", rails([[a + s * (w / 2 + .3), H + e, b - l / 2 - .3, a + s * (w / 2 + .3), H + e, b + l / 2 + .3] for a, b, w, l in pits for s in (-1, 1) for e in (.5, 1.0)] + [[a - w / 2 - .3, H + e, b + s * (l / 2 + .3), a + w / 2 + .3, H + e, b + s * (l / 2 + .3)] for a, b, w, l in pits for s in (-1, 1) for e in (.5, 1.0)] + [[a + s * (w / 2 + .3) * u, H - .1, b + t * (l / 2 + .3), a + s * (w / 2 + .3) * u, H + 1.05, b + t * (l / 2 + .3)] for a, b, w, l in pits for s, t, u in ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1), (1, 1, 0), (1, -1, 0))], .035), IRON)
    n = 100; h = H / n; foot = zo + 6 + n * .32; st = Mesh(); [st.box(0, zo + 6 + .32 * (i + .5), 5.0, .32, H - h * (i + 1) - .9, H - h * (i + 1) + .06) for i in range(n)]; st.box(0, zo + 3.0, 5.0, 6.02, H - .9, H + .07); stone = ("floors/flagstones", "sandstone"); S.put("hill stair", st.part(walked=True), stone, "the hundred steps up the hill"); S.sheet("foot path", [(-2.5, foot, 2.5, 72)], stone, .07)
    CW = Mesh(); [CW.rings([[(s * 2.96 + u, v, z) for u, v in ((-.45, t - 1.6), (.45, t - 1.6), (.45, t), (-.45, t))] for z, t in ((zo + .2, H + .2), (zo + 6, H + .2), (foot, .2), (foot + .6, .2))]) for s in (-1, 1)]; S.put("hill stair walls", CW.part(), ("stone/chisel lines", SILT), "low walls of stone on either side")
    S.put("hill stair rails", rails([[s * 2.6, H - .1 - H * i / 20 + .1, zo + 6 + n * .32 * i / 20, s * 2.6, H + 1.0 - H * i / 20, zo + 6 + n * .32 * i / 20] for s in (-1, 1) for i in range(21)] + [[s * 2.6, H + .98, zo + 6, s * 2.6, .98, foot] for s in (-1, 1)], .04), IRON)
    S.put("name stone", rocks([(16.6, 1.2, 68, 1.9)], 3, 1.1).part(), ("stone/granite", "granite")); S.things("lamps", "modern/street/heritage-lamp", [(s * 4.6, f(4.6, z), z, 0) for s in (-1, 1) for z in (30,)] + [(s * 4.6, 0, 70, 0) for s in (-1, 1)])
    rnd = random.Random(5); bam, tr = [], []
    while len(bam) < 70:
        x, z = rnd.uniform(-52, 92), rnd.uniform(-54, 66)
        if not inside(x + 0, z) and abs(x) > 6 and not (c0 - 3 < x < c1 + 3 and z > 0) and not (z > 22 and x < c1 + 8) and not (abs(x) < xo + 2 and abs(z) < zo + 2) and all(math.hypot(x - a, z - b) > 9 for a, b, *_ in pits): (tr if len(tr) * 4 <= len(bam) else bam).append((x, f(x, z) - .2, z))
    S.grow("bamboo", "bamboo", bam, 9, "bamboo over the hill"); S.grow("camphor trees", "laurel", tr, 11)


def parted(xs, zs, f, g, holes):
    """a heightfield in two stuffs, parted along the line g(x, z) = 0: the meshes where g is under and over it"""
    out = [Mesh(), Mesh()]
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            if holes((x0 + x1) / 2, (z0 + z1) / 2): continue
            for T in (((x0, z0), (x1, z1), (x1, z0)), ((x0, z0), (x0, z1), (x1, z1))):
                P = [(x, f(x, z), z, g(x, z)) for x, z in T]
                for M, s in zip(out, (-1, 1)):
                    K = []
                    for a, b in zip(P, P[1:] + P[:1]):
                        if a[3] * s >= 0: K.append(a[:3])
                        if a[3] * b[3] < 0: u = a[3] / (a[3] - b[3]); K.append(tuple(p + (q - p) * u for p, q in zip(a[:3], b[:3])))
                    if len(K) > 2: o_ = len(M.V); M.V += K; M.F += [(o_, o_ + k, o_ + k + 1) for k in range(1, len(K) - 1)]
    return [M.part(walked=True) for M in out]


def longyou_cutting(S, hill, zo, c0, c1, cz):
    """the cutting through the foot of the hill: its two sides of scored rock up to the grass, gravel between them, the door's frame"""
    Z = lines(zo, cz, 2.2); M = Mesh()
    for a, b in ((c0 - 1.6, c0), (c1, c1 + 1.6)): M.rings([[(a, -.4, z), (b, -.4, z), (b, max(.5, hill((a + b) / 2, z) + .35), z), (a, max(.5, hill((a + b) / 2, z) + .35), z)] for z in Z][::-1])
    S.put("cutting", M.part(walked=True), ("stone/rock face", ["#b3947a", "#a18268", "#c2a58b", "#8a6d55"]), "the cutting to the cave's door"); S.sheet("cutting floor", [(PORTAL[0] + .02, zo - 5, PORTAL[1] - .02, zo + .1), (c0, zo, c1, 72)], ("stone/pebbles", "sandstone"), .2); a, b = PORTAL; top = lambda x, z: max(.5, hill(x, z) + .35)
    S.put("cutting rails", {**rails(fence([((x, top(x, u), u), (x, top(x, v), v)) for x in (c0 - .3, c1 + .3) for u, v in zip(Z, Z[1:]) if top(x, v) > 2] + [((c0 - .3, hill(c0, zo), zo - .2), (c1 + .3, hill(c1, zo), zo - .2))], gap=2.2), .035), "cantilever": True}, IRON)
    S.put("door frame", Mesh().box(a - .45, zo + .1, .9, .6, 0, 5.0).box(b + .45, zo + .1, .9, .6, 0, 5.0).box((a + b) / 2, zo + .15, b - a + 2.4, .8, 4.75, 5.6).part(), ("stone/ashlar", "sandstone-grey")); S.put("door board", box(3.2, .12, .9, [at((a + b) / 2, 5.58, zo + .1)]), ("timber/planks", ["#5a3a26", "#4b2f1e", "#6a4730", "#3b2416"]))


def longyou_rocks(S, H, hill, taken, zo, pits):
    """the siltstone showing through: an apron about every pit, ledges and boulders on the slopes; gravel paths from pit to pit"""
    silt = ("stone/rock face", ["#b3947a", "#a18268", "#c2a58b", "#8a6d55"]); M = Mesh(); N = 20
    for k, (a, b, w, l) in enumerate(pits):
        def q(e, y, j=0): return [(a + sx * (w / 2 + e + j * (1 + .5 * math.sin(i * 2.1 + k))), y, b + sz * (l / 2 + e + j * (1 + .5 * math.cos(i * 1.7 + k)))) for i in range(N) for sx, sz in (sq(i / N),)]
        M.rings([q(.45, H - .3), q(.45, H + .1), q(.9, H + .1, 1), q(1.1, H - .3, 1)], loop=True)
    S.put("rock aprons", M.part(walked=True), silt, "bare rock about the mouths"); rnd = random.Random(2); P = []
    while len(P) < 60:
        x, z = rnd.uniform(-50, 92), rnd.uniform(-54, 68)
        if not taken(x, z) and 1 < hill(x, z) < H - .8: s = rnd.uniform(.8, 2.8); P += [(x + d * s * 1.3, hill(x + d * s * 1.3, z) - .1 * s, z + .4 * d, s * (1 - .2 * abs(d))) for d in (-1, 0, 1)]
    S.put("outcrops", rocks(P, 4, .5).part(), silt); G = Mesh(); R = [[(0, zo), (0, zo - 2.6), (24.5, zo - 2.6), (24.5, -14)], [(24.5, zo - 2.6), (47.6, zo - 2.6), (47.6, -14)], [(-22.5, zo + 3), (-2.4, zo + 3)]]
    for L in R:
        for (x0, z0), (x1, z1) in zip(L, L[1:]): d = math.dist((x0, z0), (x1, z1)); u, v = (x1 - x0) / d, (z1 - z0) / d; G.rings([[(x0 - u * .7 + v * s, y, z0 - v * .7 - u * s), (x1 + u * .7 + v * s, y, z1 + v * .7 - u * s), (x1 + u * .7 - v * s, y, z1 + v * .7 + u * s), (x0 - u * .7 - v * s, y, z0 - v * .7 + u * s)] for s, y in ((.9, H - .1), (.9, H + .06 + .01 * (abs(u) > .5)))])
    S.put("hill paths", G.part(walked=True), ("stone/pebbles", "sandstone"), "gravel paths from pit to pit")


def sq(t):
    """once round the edge of the square -1..1, by parts of 1"""
    k, u = divmod(t * 4, 1); u = 2 * u - 1; return [(u, -1), (1, u), (-u, 1), (-1, -u)][int(k)]


CLAY = ("stone/plaster", ["#c99f78", "#b98e67", "#d7af8a", "#9f7651"])


def crag(f, xs, k=64, face=None, sx=1.0, full=1.0):
    """a great rock as one skin: `f` its (radius, height) lines, the outline broken by waves; `face(x, y)`: as far out as its front may come"""
    J = [1 + .03 * math.sin(3 * a) + .025 * math.sin(7 * a + 1) + .012 * math.sin(17 * a) for a in [2 * PI * i / k for i in range(k)]]; R = []
    for n, (r, y) in enumerate(f):
        row = []
        for i in range(k):
            a = 2 * PI * i / k; q = r * J[i] * (1 + .022 * math.sin(11 * a + n * 1.9) + .018 * math.sin(5 * a - n * 1.1)); c, s = math.cos(a), math.sin(a); x, z = sx * q * math.copysign(abs(s) ** full, s), xs + q * math.copysign(abs(c) ** full, c); row.append((x, y + (.7 * math.sin(9 * a + n) if 0 < n < len(f) - 1 else 0), min(z, face(x, y)) if face else z))
        R.append(row)
    return Mesh().rings(R)


def giant(M, x, y, z, h, seat):
    """a Buddha or bodhisattva of clay over a core of stone, `h` high, seated in the western way or standing, looking along +z"""
    s = h / (4.4 if seat else 5.2); rg = lambda L: M.rings([[(x + s * (cx + a * math.cos(2 * PI * i / 20)), y + s * v, z + s * (cz + b * math.sin(2 * PI * i / 20))) for i in range(20)] for v, a, b, cx, cz in L]); u = 3.1 if seat else 3.9
    rg([(0, .9, .9, 0, .2), (1.2, .95, .95, 0, .2), (1.5, 1.0, .9, 0, .15), (1.7, .75, .5, 0, .05), (2.5, .85, .48, 0, .05), (2.9, .9, .44, 0, .03), (3.15, .5, .36, 0, .03)] if seat else [(0, .75, .5, 0, .1), (.5, .7, .45, 0, .1), (2.0, .72, .45, 0, .08), (2.6, .66, .42, 0, .06), (3.3, .8, .45, 0, .05), (3.7, .85, .42, 0, .03), (3.95, .5, .36, 0, .03)])
    rg([(u, .24, .24, 0, .08), (u + .2, .25, .26, 0, .1), (u + .35, .36, .38, 0, .14), (u + .65, .4, .42, 0, .14), (u + .95, .36, .38, 0, .1), (u + 1.05, .2, .22, 0, .06), (u + 1.2, .18, .2, 0, .06), (u + 1.28, .03, .03, 0, .06)]); slab = lambda P, a, b: M.rings([[(x + s * p, y + s * v, z + s * w) for p, w in P] for v in (a, b)])
    tube = lambda P, r: M.rings([[(x + s * (p + r_ * math.cos(2 * PI * i / 10)), y + s * (v + r_ * .9 * math.sin(2 * PI * i / 10)) if flat else y + s * v, z + s * (w + (0 if flat else r_ * math.sin(2 * PI * i / 10)))) for i in range(10)] for p, v, w, r_, flat in P])
    for e in (-1, 1):
        tube([(e * .78, u - .2, .05, .2, 0), (e * .93, u - .5, .08, .25, 0), (e * .96, u - 1.15, .16, .22, 0), (e * .9, u - 1.3, .2, .2, 0)], 0); hand = (e * .42, u - (.75 if e < 0 else 1.25)); tube([(e * .92, u - 1.25, .1, .2, 1), (e * .72, u - 1.15 + (.25 if e < 0 else 0), .5, .17, 1), (hand[0], hand[1], .72, .13, 1), (hand[0], hand[1] + .02, .86, .09, 1)], 0); slab([(e * .36, 0), (e * .44, 0), (e * .44, .2), (e * .36, .2)], u + .25, u + .75); slab([(e * .1, .5), (e * .26, .5), (e * .24, .56), (e * .12, .56)], u + .74, u + .79)
    slab([(-.08, .48), (.08, .48), (.03, .62), (-.03, .62)], u + .5, u + .78); slab([(-.12, .48), (.12, .48), (.08, .57), (-.08, .57)], u + .38, u + .42)
    for i in range(6):                                                                 # the robe's folds, hanging in bows
        w = .3 + .09 * i; v0 = u - .55 - .2 * i; P = [(w * math.cos(t), v0 - .22 * math.sin(t), (.5 if not seat else .52) + .08 * math.sin(t)) for t in [PI * j / 8 for j in range(9)]]; M.rings([[(x + s * (a), y + s * (v + b), z + s * (c + d)) for b, d in ((-.03, -.1), (-.03, .035), (.03, .035), (.03, -.1))] for a, v, c in P])
    return M


def zigzag(F, zf, D_, B, RL):
    """stairs before the galleries in two lanes by turns, from landing to landing: their mesh, and where each landing breaks the gallery's rail"""
    stp, gaps = Mesh(), {}
    for i, (ya, yb) in enumerate(F):
        n = math.ceil((yb - ya) / .2); L = n * .27; s = 1 if i % 2 == 0 else -1; xa = -s * L / 2; z0 = zf + D_; zz = z0 + .8 + 1.55 * (i % 2); xe = xa + s * L; yy = lambda j: ya + (yb - ya) * j / n
        for j in range(n): stp.box(xa + s * .27 * (j + .5), zz, .27, 1.4, max(0, yy(j + 1) - .42) if ya or j > 1 else 0, yy(j + 1))
        stp.box(xe + s * .75, z0 + 1.55, 1.5, 3.1, yb - .22, yb); gaps.setdefault(yb, []).append((xe + s * .75, 1.5)); B += [[xe + s * u, yb - 2.6, zf, xe + s * u, yb - .2, z0 + 2.6] for u in (.3, 1.2)]
        RL += [[xa + s * .27 * j, yy(j) - .1, zz + e, xa + s * .27 * j, yy(j) + 1.02, zz + e] for e in (-.68, .68) for j in range(0, n + 1, 5)] + [[xa, ya + h, zz + e, xe, yb + h, zz + e] for e in (-.68, .68) for h in (.5, 1.0)]
        RL += [[xe + s * 1.45, yb + h, z0 + .05, xe + s * 1.45, yb + h, z0 + 3.05] for h in (.5, 1.0)] + [[xe, yb + h, z0 + 3.05, xe + s * 1.45, yb + h, z0 + 3.05] for h in (.5, 1.0)]
    return stp, gaps


def maijishan():
    S = Grounds("maijishan", "Maijishan Grottoes"); A = S.D.add; zc, zf, D_ = -34.0, -2.0, 2.0; wood = ("timber/planks", ["#7d6a58", "#6d5b4a", "#8d7a67", "#594a3b"])
    S.put("ground", box(150, 128, .4, [at(0, -.4, -14)], walked=True), ("materials/meadow", "meadow")); S.sheet("way", [(-5, 3.5, 5, 49.5), (-26, 9, 26, 15)], ("floors/flagstones", "sandstone-grey"), .06, about="the pilgrims' way")
    top = lambda y: 0 if y < 54 else (y - 54) * .3; S.put("rock", crag([(36, 0), (36.5, 4), (37.5, 10), (38, 17), (38.5, 24), (39, 31), (39, 38), (38.5, 45), (37.5, 51), (35.5, 57), (32, 63), (27.5, 69), (22, 74), (15, 78.5), (8, 81), (3, 82)], zc, 72, lambda x, y: zf - top(y), 1.22, .6).part(), ("stone/rock face", ["#b07f5c", "#9e6e4d", "#c08f6c", "#87593b"]), "THE ROCK, 'corn rick mountain', of soft red stone", scale=3.2)
    S.rules.insert(0, {"parts": ["rock"], "above": 69, "pattern": "materials/meadow", "palette": "cloud-forest"}); lev = [(6.0, -17, 17), (13.0, -41, 19), (20.0, -41, 19), (27.0, -19, 19), (34.0, -19, 19), (41.0, -17, 17)]; G, B, RL = Mesh(), [], []
    for y, x0, x1 in lev:
        G.box((x0 + x1) / 2, zf + D_ / 2 - .2, x1 - x0, D_ + .4, y - .22, y); n = round((x1 - x0) / 3); px = [x0 + (x1 - x0) * j / n for j in range(n + 1)]; B += [[x, y - .25, zf - .5, x, y - .25, zf + D_] for x in px] + [[x, y - 1.6, zf - .1, x, y - .3, zf + D_ - .3] for x in px]
    stp, gaps = zigzag([(0.0, 6.0)] + [(a[0], b[0]) for a, b in zip(lev, lev[1:])], zf, D_, B, RL); zr = zf + D_ - .06
    for y, x0, x1 in lev[:-1]:                                                          # (the highest is the Seven Buddhas' hall, railed between its pillars)
        p = x0
        for a, b in sorted((c - w / 2, c + w / 2) for c, w in gaps.get(y, [])) + [(x1, x1)]:
            if a - p > .2: m = max(1, round((a - p) / 2)); RL += [[p, y + h, zr, a, y + h, zr] for h in (.5, 1.0)] + [[x, y - .1, zr, x, y + 1.05, zr] for x in [p + (a - p) * j / m for j in range(m + 1)]]
            p = b
        RL += [[x, y + h, zf - .1, x, y + h, zr] for x in (x0, x1) for h in (.5, 1.0)]
    S.put("galleries", G.part(walked=True), wood, "THE GALLERIES hung on the cliff on beams let into holes in it"); S.put("stairs", stp.part(walked=True), wood, "the stairs between them, the 'flying bridges'"); S.put("rails", rails(RL, .05), wood); S.put("beams", rails(B, .11), wood)
    nx = [(x, y) for y, x0, x1 in lev[:5] for x in [x0 + 2.2 + 3.4 * j for j in range(int((x1 - x0 - 2) / 3.4))]]; S.put("cave mouths", {"type": "wall", "width": 2.4, "height": 2.9, "thickness": .5, "glass": False, "openings": [o(1.2, 1.5, .25, 1.7, RD)], "at": [at(x, y, zf + .45) for x, y in nx]}, CLAY, "221 caves, 10,000 figures of clay and straw: there was no stone to carve")
    S.put("cave backs", box(1.7, .1, 2.6, [at(x, y + .1, zf + .05) for x, y in nx]), ("painted/starry vault", ["#5b3a2c", "#8a4a35", "#3f5a55", "#c9a063"]), "their painted backs"); sit = Mesh().lathe([(.42, .26), (.46, .5), (.36, .62), (.3, .95), (.36, 1.15), (.14, 1.28), (.19, 1.45), (.18, 1.62), (.08, 1.72), (.02, 1.78)], 14); S.put("cave figures", sit.part(at=[at(x, y, zf + .26) for x, y in nx]), CLAY)
    lumps(S, lev); seven_buddhas(S, 41.0, zf, wood)
    for nm, x, y, hs, ab in (("great Buddha", 31, 15, (15.7, 12.5), "THE GREAT BUDDHA of the east cliff, 15.7 m, a book and a bowl were found in its face; a bodhisattva on either hand"), ("western Buddha", -31, 28, (13.0, 10.5), "THE WEST CLIFF's standing Buddha and his two, about 500")):
        M = giant(Mesh(), x, y, zf + .1, hs[0], nm[0] == "g"); [giant(M, x + s * (8.2 if nm[0] == "g" else 6.4), y, zf, hs[1], False) for s in (-1, 1)]; S.put(nm, M.part(), CLAY, ab); S.put(nm + "'s ledge", Mesh().box(x, zf + 1.2, 23, 4.0, y - .7, y + .04).box(x, zf + .9, 21, 3.0, y - 1.3, y - .68).part(), CLAY); S.put(nm + "'s props", rails([[x + e, y - 4.2, zf - .3, x + e, y - .65, zf + 2.3] for e in (-9, -6, -3, 0, 3, 6, 9)], .16), wood)
    maijishan_foot(S)
    S.write("THE MAIJISHAN GROTTOES, Gansu, China, on the Silk Road (from about 384): a single rock like a rick of corn, hung all over with stairs. An earthquake in 734 split its face into two cliffs: the east one has the seated Buddha and, highest, the hall of the Seven Buddhas with its row of stone pillars, the west one the older caves and a standing three. +z the south. "
            "WELL KNOWN: the rock 142 m high, 221 caves from 20 to 80 m up, the great Buddha near 16 m, the Seven Buddhas' hall over 30 m wide and seven bays. ESTIMATED: everything else. CHANGED: the rock is 82 m high here, its galleries six for twelve, the caves niches with one figure. NOT BUILT: the rooms of the deeper caves." + SRC,
            [{"surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone-grey"}], col("#c99f78", "#9f7651"), era="384-today", region="China (Tianshui, Gansu)")


def lumps(S, lev):
    """the cliff's own unevenness between the galleries: shallow bosses of the red stone, scrub in its cracks"""
    rnd = random.Random(9); M, P = Mesh(), []; free = lambda x, y: not any(x0 - 2 < x < x1 + 2 and y_ - 2.4 < y < y_ + 3.6 for y_, x0, x1 in lev) and not (16 < x < 45 and 10 < y < 33) and not (-45 < x < -19 and 23 < y < 43) and not (abs(x) < 18 and 38 < y < 53)
    for _ in range(420):
        x, y = rnd.uniform(-41, 41), rnd.uniform(1, 54)
        if not free(x, y): continue
        a, b, d = rnd.uniform(1.5, 4.5), rnd.uniform(.8, 2.0), rnd.uniform(.25, .8); M.rings([[(x + a * q * math.cos(2 * PI * i / 9) * (1 + .2 * math.sin(3 * i + x)), y + b * q * math.sin(2 * PI * i / 9), -2.0 + w) for i in range(9)] for q, w in ((1, -.5), (.8, d * .6), (.4, d))]); P.append((x, y + b * .3, -1.9)) if rnd.random() < .16 else None
    S.put("bosses", M.part(), ("stone/rock face", ["#b07f5c", "#9e6e4d", "#c08f6c", "#87593b"]), scale=3.2); S.grow("cliff scrub", None, P, 1.4, kind="bush")


def seven_buddhas(S, y, zf, wood):
    """THE HALL OF THE SEVEN BUDDHAS (cave 4, about 565): eight-sided pillars under a roof hewn from the rock as if of tiles, seven niches with curtains behind"""
    b, n = 4.5, 7; W = b * n; C = ("stone/plaster", ["#c48f6a", "#b47f5b", "#d29f7a", "#9a6a49"]); z0 = zf + 3.0
    S.put("Seven Buddhas' floor", Mesh().box(0, zf + 1.5, W + 3, 3.8, y - .5, y + .05).part(walked=True), C); S.put("Seven Buddhas' pillars", Mesh().box(0, 0, 1.3, 1.3, 0, .5).lathe([(.56, .48), (.5, 5.6), (.72, 5.9), (.72, 6.2)], 8).box(0, 0, 1.9, .9, 6.18, 6.7).part(at=[at(-W / 2 + b * i, y + .03, z0) for i in range(n + 1)]), C, "THE HALL OF THE SEVEN BUDDHAS, 30 m wide, its pillars near 9 m in truth")
    S.put("Seven Buddhas' roof", Mesh().rings([[(x, y + v, z) for v, z in ((6.7, zf - .6), (6.7, z0 + .5), (7.4, z0 + .5), (7.5, z0 + 1.5), (7.8, z0 + 1.5), (10.2, zf + .3), (10.2, zf - .6))] for x in (-W / 2 - 1.5, W / 2 + 1.5)]).box(0, zf + .2, W + 2, .8, y + 10.1, y + 10.7).part(), ("stone/rock face", ["#a8724f", "#956242", "#b98562", "#7d5136"])); S.put("Seven Buddhas' tiles", Mesh().rings([[(u, y + v + w, z) for u, w in ((-.13, 0), (.13, 0), (.08, .16), (-.08, .16))] for v, z in ((7.78, z0 + 1.45), (10.18, zf + .3))]).part(at=[at(-W / 2 - 1.2 + .6 * i, 0, 0) for i in range(int((W + 2.4) / .6) + 1)]), C)
    S.put("Seven Buddhas' rail", rails([[x0 + .6, y + h, z0, x0 + b - .6, y + h, z0] for i in range(n) for x0 in (-W / 2 + b * i,) if i != 2 for h in (.5, 1.0)], .05), wood)
    nx = [-W / 2 + b * (i + .5) for i in range(n)]; S.put("Seven Buddhas' niches", {"type": "wall", "width": b - .02, "height": 6.72, "thickness": .7, "glass": False, "openings": [o(b / 2, 2.9, .3, 3.4, RD)], "at": [at(x, y, zf + .6) for x in nx]}, C); S.put("Seven Buddhas' backs", box(3.2, .12, 5.4, [at(x, y + .05, zf + .04) for x in nx]), ("painted/starry vault", ["#3f5a55", "#8a4a35", "#5b3a2c", "#c9a063"]))
    cur = Mesh(); [cur.rings([[(s * u, v, .02 + e) for e, u in ((-.06, a), (-.06, a + .5), (.1, a + .5), (.1, a))] for v, a in ((.4, 1.25), (2.6, 1.15), (4.6, .45))]) for s in (-1, 1)]; S.put("Seven Buddhas' curtains", cur.part(at=[at(x, y, zf + .6) for x in nx]), ("stone/plaster", ["#a8553f", "#934633", "#bb6a52", "#7c3a29"]), "curtains of clay, drawn back from each"); S.D.add("the seven", {"type": "component", "use": "components/seated-buddha", "params": {"S": 1.35}, "at": [at(x, y + .03, zf + .75) for x in nx]}, about="the seven Buddhas of the past"); S.rules.append({"parts": ["the seven"], **dict(zip(("pattern", "palette"), CLAY))})


def maijishan_foot(S):
    """at its foot the gate and the temple, and the cypress and maple wood all round"""
    hall = lambda nm, x, z, yaw, **k: S.D.add(nm, {"type": "component", "use": "components/chinese-hall", "params": {"nx": 3, "bw": 4.0, "nz": 2, "bd": 4.0, "H": 4.2, "s": .7, "plat": .8, "over": 1.8, **k}, "at": [at(x, 0, z, yaw)]})
    hall("temple hall", 34, 24, -Q); hall("west lodge", -34, 24, Q); S.D.add("gate", {"type": "component", "use": "components/paifang", "params": {"span": 4.2, "side": 2.4, "H": 5.6}, "at": [at(0, 0, 44)]}, about="the gate on the pilgrims' way"); S.rules.append({"parts": ["gate"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "slate"}); S.rules.append({"parts": ["gate"], "pattern": "painted/caihua", "palette": "chinese-red"})
    for nm in ("temple hall", "west lodge"): S.rules += [{"parts": [nm], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "slate"}, {"parts": [nm], "surface": "wall", "pattern": "stone/plaster", "palette": "chinese-red"}]
    S.put("incense burner", Mesh().lathe([(.9, 0), (.9, .25), (.35, .3), (.3, .8), (.8, 1.2), (.85, 1.7), (.6, 1.75), (.6, 1.6), (.1, 1.5)], 20, 0, 22).part(), ("materials/hammered", "bronze")); rnd = random.Random(4); ring_ = [(x, z) for x, z in ((rnd.uniform(-73, 73), rnd.uniform(-76, 48)) for _ in range(900)) if math.hypot(x / 1.3, z + 34) > 45 and not (abs(x) < 9 and z > 0) and not (abs(x) < 46 and -2 < z < 36)]; keep = []
    for p in ring_:
        if all(math.dist(p, q) > 7.5 for q in keep): keep.append(p)
    S.grow("wood of firs", "fir", keep[::2], 16, "the wood of Maijishan, green to the rock's foot"); S.grow("wood of maples", "maple", keep[1::2], 12); T = [(1.3 * r * math.sin(a), y - .4, -34 + r * math.cos(a)) for r, y, n, e in ((21, 74, 9, 0), (13, 78.6, 7, .4), (5, 81.2, 4, .2), (27, 69, 9, .3)) for a in [2 * PI * (i + e) / n for i in range(n)] if r * math.cos(a) < 24]; S.grow("top trees", "pine", T, 7, "trees on its head")


RUST, OCHRE, JADE = [("stone/plaster", p) for p in (["#a5604a", "#934f3b", "#b67560", "#c2a06c"], ["#c2a06c", "#b08d58", "#d1b384", "#8f6f42"], ["#7f9a84", "#6d8872", "#95ad99", "#a5604a"])]; PAINT = ("stone/plaster", ["#5f8a82", "#a5604a", "#c2a06c", "#8b8b78"]); GREY = ("stone/rock face", ["#a89a84", "#988a74", "#b8ab96", "#82755f"])


def dazu():
    """the gorge: three cliffs about a garden, every scene drawn in the frame of its own cliff (x along it, +z out of it)"""
    S = Grounds("dazu-baodingshan", "Dazu Rock Carvings, Baodingshan"); X, Z0, Z1 = 22.0, -34.0, 46.0; zm = (Z0 + Z1) / 2; L, B, R_ = (-X, zm, Q), (0, Z0, 0), (X, zm, -Q)
    spots = lambda w, P: [at(w[0] + x * math.cos(w[2]) + z * math.sin(w[2]), y, w[1] - x * math.sin(w[2]) + z * math.cos(w[2]), w[2]) for x, y, z in P]
    def scene(w, nm, M, look, about=None, P=((0, 0, 0),), **k): S.put(nm, {**(M if isinstance(M, dict) else M.part()), "at": spots(w, P)}, look, about, **k)
    S.put("ground", box(112, 102, .4, [at(0, -.4, 2)], walked=True), ("materials/meadow", "meadow"), "the floor of the Great Buddha Bend"); stone = ("floors/flagstones", "sandstone-grey"); S.sheet("way", [(-X - 2, Z0 - 3, -X + 7.5, Z1 + 6), (X - 7.5, Z0 - 3, X + 2, Z1 + 6), (-X + 7.5, Z0 - 3, X - 7.5, Z0 + 11), (-X + 7.5, Z1, X - 7.5, Z1 + 6)], stone, .06, about="the way along the cliffs")
    cutL = [(-38, -18.5, -2.0, 3, .9, 6.4), (-16.5, -7.5, -3.2, 3, .9, 9.0), (-5.5, 11.5, -3.0, 3, .9, 10.0), (20, 38, -3.2, 3, .9, 9.0)]; cutR = [(-38.5, -31.5, -2.2, 3, .6, 6.5), (-29.5, -22, -2.6, 3, .9, 7.2), (-18.2, -15.4, -2.5, 3, .05, 3.0), (-20.6, -13, -9.5, -2.4, .05, 4.6), (-9.5, 7.5, -2.4, 3, .9, 8.4), (9, 24, -2.4, 3, .9, 8.8), (25.5, 39.5, -1.8, 3, .9, 4.6)]
    tops = {}; grn = []
    for i, (w, W, c) in enumerate(((L, 79, cutL), (B, 78, [(-17, 17, -5.5, 3, 1.0, 8.6)]), (R_, 79, cutR))):
        R = Solid(); cliff(R, W, 6, 17, seed=12 + i, back=10, step=5.5, lean=-.45, cuts=c); tops[w] = top_of(R); S.put(f"rock {i + 1}", {**R.part(), "at": spots(w, [(0, 0, 0)])}, ("stone/rock face", ["#9c8f7c", "#8a7d6a", "#ad9f8c", "#746856"]), ("THE SOUTH CLIFF", "THE EAST CLIFF, the gorge's end", "THE NORTH CLIFF")[i], scale=2.4, surface="wall")
        rnd = random.Random(40 + i); E = [(x, tops[w](x), rnd.uniform(-9, .2)) for x in [rnd.uniform(-W / 2 + 2, W / 2 - 2) for _ in range(46)]]; S.grow(f"scrub {i + 1}", None, [q[:3] for q in spots(w, E)], 1.7, kind="bush"); S.put(f"brow {i + 1}", {**rocks([(x + 1.3, y + .1, z * .2, 1.1 + .3 * (k % 4)) for k, (x, y, z) in enumerate(E[::3])], i, 1).part(), "at": spots(w, [(0, 0, 0)])}, ("stone/rock face", ["#9c8f7c", "#8a7d6a", "#ad9f8c", "#746856"]), scale=2.4); grn += spots(w, [(x, tops[w](x) - .3, z - 3) for x, _, z in E[::4]])
    S.rules.append({"parts": ["rock 1", "rock 2", "rock 3"], "surface": "floor", "above": 9, "pattern": "materials/meadow", "palette": "meadow"}); S.grow("brow trees", "fig", [(q[0], q[1], q[2]) for q in grn[::2]], 9, "the wood above"); S.grow("brow pines", "pine", [(q[0], q[1], q[2]) for q in grn[1::2]], 11)
    sleeping_buddha(S, scene, B)
    scene(L, "nine guardians", deity(3.6, 2, company=0), JADE, "NINE GUARDIANS of the law at the way in, and the six messengers under them", [(-37 + 2.15 * i, 1.9, -1.98) for i in range(9)]); scene(L, "messengers", crowd(19, 1.0, 16, 4), RUST, None, [(-28.2, .9, -1.98)])
    wheel_of_life(S, scene, L, -12.0); M = Mesh(); [giant(M, 3.0 + 5.2 * s, .9, -2.9, 7.0, False) for s in (-1, 0, 1)]; [M.box(8.2, -1.5, .9 - .1 * k, .9 - .1 * k, 4.75 + .38 * k, 5.06 + .38 * k).box(8.2, -1.5, 1.15 - .1 * k, 1.15 - .1 * k, 5.04 + .38 * k, 5.14 + .38 * k) for k in range(5)]; M.box(8.2, -1.4, .5, 2.6, 4.45, 4.76);scene(L, "three saints", M, ("stone/rock face", ["#a3937c", "#94846d", "#b3a48d", "#7e705b"]), "THE THREE SAINTS OF HUAYAN, 7 m: Vairocana between Manjushri and Samantabhadra; one holds out a pagoda of half a ton that has not fallen in eight centuries")
    scene(L, "small Buddhas", Mesh().lathe([(.3, 0), (.34, .2), (.2, .4), (.24, .7), (.1, .8), (.15, .95), (.02, 1.1)], 10), OCHRE, "Buddhas in round windows behind the three", [(-4.8 + 1.3 * i, y, -2.75) for y in (8.3,) for i in range(13)])
    M = Mesh(); [M.rings([[(15.8 + a * r, y, -.6 + b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, y in ((1.5 - .18 * k, 1.9 * k), (1.35 - .18 * k, 1.9 * k + 1.5), (1.8 - .18 * k, 1.9 * k + 1.55), (1.2 - .18 * k, 1.9 * k + 1.95))]) for k in range(4)]; scene(L, "relic pagoda", M, GREY, "the pagoda of the relics, half out of the rock"); thousand_hands(S, scene, spots, L, 29.0)
    M = Mesh(); M.lathe([(1.5, .55), (1.7, .7), (1.7, 1.25), (1.45, 1.25), (1.4, .9), (.02, .9)], 28, -35, .2); scene(R_, "bathing basin", M, GREY); scene(R_, "the newborn", Mesh().lathe([(.3, .88), (.26, 1.5), (.34, 1.9), (.12, 2.1), (.2, 2.3), (.2, 2.5), (.02, 2.65)], 14, -35, .2), ("roofs/gold leaf", "gold"), "THE NEWBORN BUDDHA washed by nine dragons: the spring of the gorge led through the largest one's mouth"); M = Mesh()
    for k in range(9): a = PI * (k + .5) / 9; x, y = -35 + 2.7 * math.cos(a), 3.0 + 2.6 * math.sin(a); M.rings([[(x + r * math.cos(v) - .35 * d * math.cos(a), y + r * .8 * math.sin(v) - .5 * d, -2.25 + d) for v in [2 * PI * q / 10 for q in range(10)]] for d, r in ((-2.2, .5), (-.4, .5), (.5, .42), (.9, .48), (1.3, .36), (1.9, .26), (2.0, .1))]); [M.rings([[(x + s * .25 + u, y + .3 + .5 * v, -1.6 - .4 * v + w) for u, w in ((-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05))] for v in (0, 1)]) for s in (-1, 1)]
    scene(R_, "nine dragons", M, JADE); S.D.parts["nine dragons"]["cantilever"] = True; S.D.add("dragon water", flow(spots(R_, [(-35, 5.05, -.35)]), kind="jet", h=.1, r=.45), about="it falls on the child's head and runs on to the brook"); S.D.add("basin water", flow(spots(R_, [(-35, 1.1, .2)]), kind="pool", r=1.4)); M = Mesh(); peacock(M, -25.8); scene(R_, "peacock king", M, PAINT, "THE PEACOCK KING on his bird, its tail spread up the rock"); S.D.add("the king", {"type": "component", "use": "components/seated-buddha", "params": {"S": .62}, "at": spots(R_, [(-25.8, 3.75, -1.2)])})
    M = Mesh(); M.box(-16.8, -5.9, 7.5, 7.0, .0, .09); scene(R_, "cave floor", {**M.part(), "walked": True}, stone); S.D.add("Vairocana", {"type": "component", "use": "components/seated-buddha", "params": {"S": .8}, "at": spots(R_, [(-16.8, .8, -7.6)])}, about="THE CAVE OF VAIROCANA behind a round mouth: the Buddha under an eight-sided reliquary, his hearers on the walls"); scene(R_, "Vairocana's seat", Mesh().lathe([(1.5, .06), (1.5, .3), (1.25, .36), (1.25, .7), (1.5, .76), (1.5, .84), (.02, .84)], 8, -16.8, -7.6), GREY); scene(R_, "hearers", crowd(5.6, 1.7, 8, 3), JADE, None, [(-16.8, .5, -9.48)]); S.rules.append({"parts": ["the king", "Vairocana"], "pattern": PAINT[0], "palette": PAINT[1]})
    M = Mesh(); [bust(M, -7.6 + 2.2 * i, 5.3, -2.0, .8, crown=.25) for i in range(7)]; scene(R_, "cloud ledge", Mesh().box(-1, -1.9, 16.4, 1.1, 5.0, 5.36), GREY); scene(R_, "seven Buddhas", M, GREY, "THE KINDNESS OF PARENTS: seven Buddhas look down on a couple's child from the prayer for it to the old mother's farewell"); scene(R_, "parents", crowd(16, 1.9, 15, 7), RUST, None, [(-1, 3.0, -2.38)]); scene(R_, "children", crowd(16, 1.7, 17, 2, robe=.7), OCHRE, None, [(-1, .9, -2.38)])
    M = Mesh(); [bust(M, 10.4 + 1.36 * i, 5.6, -2.0, .5, crown=.55) for i in range(10)]; scene(R_, "ten kings", M, GREY, "THE HELLS: ten kings at their desks, and below them the knives, the ice, the boiling pot and the woman who kept hens"); scene(R_, "the judged", crowd(14, 1.5, 16, 5, robe=.1), OCHRE, None, [(16.5, 3.3, -2.38)]); scene(R_, "the punished", crowd(14, 1.9, 13, 9, robe=.1), RUST, None, [(16.5, .9, -2.38)]); scene(R_, "king's desks", Mesh().box(16.5, -1.8, 14, 1.2, 5.2, 5.62), GREY); S.D.first(["king's desks", "cloud ledge", "Guanyin seat", "Vairocana's seat"])
    M = oxen(26.8, 1.35, 6); scene(R_, "herding the ox", M, GREY, "THE HERDING OF THE OX, the mind tamed in ten pictures: wild, roped, led, at rest under the moon", [(0, .9, -1.78)]); dazu_garden(S, X, Z0, Z1); S.D.first(["ground", "way"])
    last = [n for n in S.D.build if n in ("ten kings", "parents", "seven Buddhas", "Guanyin", "Vairocana")]; S.D.build[:] = [n for n in S.D.build if n not in last] + last; S.D.first([n for n in S.D.build if n.startswith(("rock ", "cave floor", "fan ground"))])
    S.write("THE ROCK CARVINGS OF DAZU, Chongqing, China: the Great Buddha Bend of Baodingshan, a horseshoe of cliff carved after one plan in seventy years (1179-1249) by the monk Zhao Zhifeng: a picture book in stone for people who could not read, with hells, herdsmen and ungrateful children. The Buddha going out of the world fills the gorge's end, the guardians stand at the way in on the left, the herdsmen at the way out. +z the gorge's open end. "
            "WELL KNOWN: the order of the scenes, the sleeping Buddha 31 m, the three saints 7 m, the thousand-handed Guanyin. ESTIMATED: the cliff, all other sizes. CHANGED: the bend is 80 m deep, a good part of its 500 m of cliff; fourteen of its thirty-one scenes. LEFT OUT: the temple of the Holy Longevity above." + SRC,
            [], col("#a89a84", "#82755f"), era="1249-today", region="China (Dazu, Chongqing)", facts={"sleeping Buddha": {"value": 31, "src": "guides"}})


def sleeping_buddha(S, scene, w):
    """THE SLEEPING BUDDHA along the gorge's end, robe in folds, his head on his hand, his people rising out of the ground before him"""
    M, H = Mesh(), Mesh(); L = 31.0; f = lambda u: -L / 2 + u * L; k = 40; sec = [(0, 1.6, 1.5), (.08, 2.3, 1.9), (.25, 2.6, 2.0), (.45, 2.7, 2.1), (.6, 3.2, 2.3), (.72, 3.6, 2.4), (.78, 2.4, 1.9), (.81, 1.5, 1.5)]; U = [i / 60 * .81 for i in range(61)]; val = lambda u, j: next(a[j] + (b[j] - a[j]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(sec, sec[1:]) if u <= b[0] + 1e-9)
    M.rings([[(f(u), 1.0 + max(0, val(u, 1) * .5 + val(u, 1) * .62 * math.sin(2 * PI * i / k)), -3.1 + (val(u, 2) + .09 * math.sin(6 * 2 * PI * i / k + 9 * u) * (u < .74)) * math.cos(2 * PI * i / k)) for i in range(k)] for u in U]); scene(w, "sleeping Buddha", M, ("stone/rock face", ["#a08f78", "#917f69", "#b0a08a", "#7a6a55"]), "THE SLEEPING BUDDHA, 31 m, his feet lost in the rock: 'his head is in Sichuan, his feet in Tibet'")
    ix = lambda a, b, c: (f(.89) + b, 3.0 + a * .92, -3.0 + c); n = 28; R = [(.01, -2.9), (1.3, -2.6), (2.1, -1.3), (2.25, .4), (1.95, 1.6), (1.3, 2.3), (1.1, 2.9), (.2, 3.3)]; H.rings([[ix(r * math.cos(2 * PI * i / n), y, r * math.sin(2 * PI * i / n)) for i in range(n)] for r, y in R]); face = lambda a, b, r: ix(a, b, r)
    E = lambda a, b, ra, rb, d, c: H.rings([[ix(a + ra * q * math.cos(v), b + rb * q * math.sin(v), c + e) for v in [2 * PI * i / 12 for i in range(12)]] for q, e in ((1, -.35), (1, d * .5), (.6, d), (.1, d * 1.1))])
    for s in (-1, 1): E(s * .72, .25, .5, .09, .1, 2.05); E(s * .75, .62, .6, .05, .08, 2.0)                    # (shut eyes and brows, across his face as he lies on his side)
    E(0, -.25, .2, .62, .42, 2.05); E(0, -1.15, .5, .09, .12, 1.95); E(0, -1.33, .4, .08, .1, 1.85); [H.rings([[ix(s * 2.2 + u, y, v) for u, v in ((-.15, -.3), (.15, -.3), (.15, .5), (-.15, .5))] for y in (-1.6, .6)]) for s in (-1, 1)]
    scene(w, "his head", H, ("stone/plaster", ["#b7a78f", "#a8987f", "#c6b7a0", "#93846c"])); c = Mesh().lathe([(.2, 0), (.2, .1), (.1, .2), (.02, .22)], 7); scene(w, "curls", c, ("stone/plaster", ["#3f5a63", "#4b6871"]), None, [(f(.89) + y, 3.0 + (r + .02) * .92 * math.cos(v), -3.0 + (r + .02) * math.sin(v)) for r, y in ((1.95, 1.6), (1.65, 1.95), (1.3, 2.3), (1.2, 2.65)) for v in [PI * i / 11 - .05 for i in range(12)]])
    scene(w, "sleeping bed", Mesh().box(0, -2.9, 33, 5.0, .42, 1.02), GREY); xs = [-13.5 + 2.0 * i for i in range(13)]; yaw = -Q
    for i, x in enumerate(xs): S.D.add(f"mourner {i + 1}", statue((x, .25, w[1] + 1.1 + .25 * (i % 2)), kind=("man", "woman")[i % 3 == 0], style="chinese", pose=("prayer", "offering", "mourning")[i % 3], stone="painted", scale=1.55, seed=200 + i, face=yaw), about="his disciples rise waist-deep from the ground before him" if not i else None)
    scene(w, "mourners' bench", Mesh().box(-1.5, 1.2, 28, 1.4, 0, .3), GREY)


def wheel_of_life(S, scene, w, cx):
    W, cy = Mesh(), 5.0; RG = lambda M, r0, r1, d, n=44: M.rings([[(cx + r * math.cos(2 * PI * i / n), cy + r * math.sin(2 * PI * i / n), -3.2 + z) for i in range(n)] for r, z in ((r0, 0), (r1, 0), (r1, d), (r0, d))], loop=True)
    [RG(W, *q) for q in ((3.5, 3.8, .6), (2.45, 2.62, .5), (1.15, 1.32, .5), (.02, .55, .6))]; [W.rings([[(cx + q * math.cos(a) - u * math.sin(a), cy + q * math.sin(a) + u * math.cos(a), v) for u, v in ((-.08, -3.2), (.08, -3.2), (.08, -2.78), (-.08, -2.78))] for q in (.55, 3.52)]) for a in [PI / 3 * i for i in range(6)]]; scene(w, "wheel", W, ("stone/plaster", ["#5f8a82", "#4f766f", "#a5604a", "#c2a06c"]), "THE WHEEL OF LIFE: six spokes, six worlds to be born in, a demon holding it in his teeth and claws")
    P = [(cx + r * math.cos(a), cy + r * math.sin(a) - .42, -3.19) for r, n in ((1.85, 6), (3.05, 18)) for a in [2 * PI * (i + .5) / n for i in range(n)]]; scene(w, "the born", crowd(.8, .85, 2, 3), OCHRE, None, P); D = Mesh(); bust(D, cx, 7.4, -2.9, .8, crown=.3)
    for s in (-1, 1): [D.rings([[(x + u, y, z + v) for u, v in ((-h, -h), (h, -h), (h, h), (-h, h))] for x, y, z, h in P_]) for P_ in ([(cx + s * 1.1, 7.6, -2.9, .5), (cx + s * 3.9, 6.6, -2.6, .42), (cx + s * 3.6, 5.2, -2.5, .3)], [(cx + s * 1.9, .9, -2.5, .55), (cx + s * 2.9, 1.6, -2.5, .4), (cx + s * 2.6, 2.4, -2.5, .25)])]
    scene(w, "demon", D, ("stone/plaster", ["#9a5a45", "#8a4d3a", "#ab6a54", "#6f3d2e"])); scene(w, "wheel sill", Mesh().box(cx, -2.0, 9, 2.4, .5, 1.02), GREY)


def thousand_hands(S, scene, spots, w, gx):
    """Guanyin's fan of hands in gilt, in the hall that leans on the rock over it"""
    G = Mesh()
    for k, (r, n) in enumerate(((1.5, 16), (2.1, 24), (2.7, 32), (3.3, 40), (3.85, 48))):
        for i in range(n):
            a = -.3 * PI + 1.6 * PI * (i + .5) / n; c, s = math.cos(a), math.sin(a); z = -3.16 + .11 * (4 - k); p = lambda q, u, d=0: (gx + q * c - u * s, 4.7 + q * s + u * c, z + d)
            G.rings([[p(q, u, d) for u, d in ((-h, 0), (h, 0), (h, .12), (-h, .12))] for q, h in ((.5, .05), (r - .42, .06), (r - .34, .1), (r - .16, .11))]); [G.rings([[p(q, u * m + e, d) for e, d in ((-.022, 0), (.022, 0), (.02, .1), (-.02, .1))] for q, m in ((r - .17, 1), (r + .04 - abs(u) * .8, 1.5))]) for u in (-.08, -.027, .027, .08)]
    scene(w, "fan ground", Mesh().rings([[(gx + 3.95 * math.cos(v), 4.75 + 3.95 * math.sin(v) * (1 if math.sin(v) > 0 else .95), z) for v in [2 * PI * i / 40 for i in range(40)]] for z in (-3.6, -3.08)]), ("stone/plaster", ["#8f3c2b", "#7e3324", "#a04a37", "#652719"])); scene(w, "thousand hands", G, ("roofs/gold leaf", "gold"), "THE THOUSAND HANDS of Guanyin, 830 by count, gilt, opened like a peacock's tail over 88 square metres; restored hand by hand from 2008 to 2015"); S.D.add("Guanyin", {"type": "component", "use": "components/seated-buddha", "params": {"S": .95}, "at": spots(w, [(gx, 1.9, -1.9)])}); S.rules.append({"parts": ["Guanyin"], "pattern": "roofs/gold leaf", "palette": "gold"}); scene(w, "Guanyin seat", Mesh().box(gx, -1.9, 4.2, 2.6, .88, 1.92), GREY)
    wood = ("timber/planks", ["#7a2f22", "#6a271c", "#8b3a2b", "#571e15"]); scene(w, "hall posts", Mesh().lathe([(.34, .05), (.34, .25), (.22, .3), (.21, 6.0)], 14).box(0, 0, .5, .5, 5.95, 6.2), wood, "THE HALL OF GREAT COMPASSION that shelters her", [(gx + x, 0, 5.0) for x in (-8.4, -5.0, -1.9, 1.9, 5.0, 8.4)]); M, T = Mesh(), Mesh(); M.box(gx, 5.0, 17.4, .36, 6.15, 6.6).box(gx, 5.0, 17.2, .16, 4.9, 5.25); [M.box(gx + x, 1.6, .3, 7.0, 6.15, 6.5) for x in (-8.4, -5.0, 5.0, 8.4)]
    M.box(gx, 2.6, 14.4, .3, 7.5, 9.0); M.box(gx, 1.6, 10.4, .3, 9.8, 11.0)
    for hw, z1, z0, y1, y0 in ((9.9, 6.6, -1.2, 6.2, 8.5), (8.1, 4.1, -1.2, 8.5, 10.6), (6.0, 2.9, -1.4, 10.6, 12.8)):
        n = 6; e = [(z0 + (z1 - z0) * i / n, y0 - (y0 - y1) * (1.25 * i / n - .25 * (i / n) ** 2)) for i in range(n + 1)]; up = lambda x: .7 * (abs(x) / hw) ** 6; T.rings([[(gx + x, y + up(x) * (z - z0) / (z1 - z0), z) for z, y in e] + [(gx + x, y + up(x) * (z - z0) / (z1 - z0) - .22, z) for z, y in e[::-1]] for x in [-hw + 2 * hw * i / 24 for i in range(25)]])
    scene(w, "hall beams", M, wood); scene(w, "hall roofs", T, ("roofs/tube tiles", "slate"), "its three eaves"); S.put("hall rail", {**rails([[gx + a, h, 2.2, gx + b, h, 2.2] for a, b in ((-8, 8),) for h in (.5, 1.0)] + [[gx + x, .0, 2.2, gx + x, 1.05, 2.2] for x in range(-8, 9, 2)], .05), "at": spots(w, [(0, 0, 0)])}, wood)


def peacock(M, x):
    """the bird from the front: breast and neck, wings, the tail a fan of eyed feathers"""
    M.rings([[(x + r * math.cos(v), y, z + r * 1.2 * math.sin(v)) for v in [2 * PI * i / 16 for i in range(16)]] for r, y, z in ((.9, .9, -1.2), (1.3, 1.6, -1.2), (1.5, 2.6, -1.2), (1.3, 3.5, -1.2), (1.1, 3.76, -1.2))]); M.rings([[(x + r * math.cos(v), y, z + r * math.sin(v)) for v in [2 * PI * i / 12 for i in range(12)]] for r, y, z in ((.7, 1.8, .0), (.42, 2.6, .5), (.3, 3.3, .6), (.36, 3.6, .65), (.1, 3.85, .6))]); M.rings([[(x + u, 3.5 + v, z) for u, v in ((-r, -r), (r, -r), (r, r), (-r, r))] for r, z in ((.12, .9), (.02, 1.4))])
    for r, n in ((2.2, 11), (2.9, 15), (3.5, 19)):
        for i in range(n): a = PI * (i + .5) / n; p = lambda q, u, d: (x + q * math.cos(a) - u * math.sin(a), 3.3 + q * math.sin(a) + u * math.cos(a), -2.62 + d); z = .5 - .1 * r; M.rings([[p(q, u, d) for u, d in ((-h, 0), (h, 0), (h, z), (-h, z))] for q, h in ((1.0, .1), (r - .5, .12), (r - .25, .26), (r, .2), (r + .12, .04))])


def oxen(x0, h, n):
    """oxen and their herdsmen in relief, led along the rock"""
    O = [(oval(0, .78, .62, .3, 14), .3), ([(.42, .7), (.6, .62), (.95, .95), (.8, 1.12), (.45, 1.05)], .26), (oval(.95, .95, .24, .16, 10), .34), ([(.78, 1.08), (.84, 1.08), (1.06, 1.38), (.98, 1.4)], .3), ([(.92, 1.08), (.98, 1.06), (1.24, 1.26), (1.2, 1.32)], .34), (rect(-.5, 0, -.34, .7), .2), (rect(-.3, 0, -.16, .6), .28), (rect(.24, 0, .38, .6), .28), (rect(.42, 0, .55, .7), .2), ([(-.6, .9), (-.66, .88), (-.74, .3), (-.66, .3)], .24)]; out = []
    for i in range(n): s = 1 if i % 3 else -1; x = x0 + 2.25 * i; out += [([(x + s * a * h * .9, b * h * .95 + .25 * (i % 2)) for a, b in P], d) for P, d in O] + [([(x + s * 1.15 + a, b + .1) for a, b in P], d) for P, d in person(1.7, i, i % 2)]
    return relief(*out)


def dazu_garden(S, X, Z0, Z1):
    """the floor of the gorge: the rail along the way, the brook that winds from the dragons' basin to a pool, figs, bamboo and ferns"""
    a, b = X - 7.5, Z0 + 11; pts = [(-a, Z1), (-a, b), (a, b), (a, Z1), (1.8, Z1)]; runs = list(zip(pts, pts[1:])) + [((-a, Z1), (-1.8, Z1))]; S.balustrade("way balustrade", [[p, q] for p, q in runs], look=GREY); S.sheet("garden path", [(-1.7, 12, 1.7, Z1)], ("floors/flagstones", "sandstone-grey"), .05); P = [(a - 1, b + 1.5)] + [(5.5 * math.sin(t * 2.1) * (1 - t * .1) + 1.5, b + 3.5 + 3.4 * t) for t in [k / 4 for k in range(25)]]
    strip = lambda w, y0, y1: Mesh().rings([[(x + e * w, y, z) for e, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))] for x, z in P]).part(); S.put("brook bed", strip(.95, -.02, .07), ("stone/sand", ["#5f6a58", "#54604f", "#6b7563", "#485244"]), "THE BROOK that winds before the sleeping Buddha"); S.put("brook stones", rocks([(x + s * 1.15, .1, z + .4 * (i % 2), .38 + .1 * (i * 3 % 4)) for i, (x, z) in enumerate(P) for s in (-1, 1)], 7).part(), GREY)
    S.D.add("brook", flow([((p[0] + q[0]) / 2, .11, (p[1] + q[1]) / 2) for p, q in zip(P, P[1:])], kind="sheet", r=.85, h=.62, run=[0, .2])); S.pool("garden pool", P[-1][0] + 2, P[-1][1] + 5, 9, 7, rim=.5, h=.4, look=GREY, about="the pool the brook ends in")
    free = lambda x, z: abs(x - P[-1][0] - 2) > 6.5 or abs(z - P[-1][1] - 5) > 5.5; near = lambda x, z: all(math.dist((x, z), p) > 2.6 for p in P); rnd = random.Random(3); G = [(x, z) for x, z in [(rnd.uniform(-a + 1.5, a - 1.5), rnd.uniform(b + 2, Z1 - 2)) for _ in range(110)] if free(x, z) and near(x, z) and abs(x) > 2.8]; S.grow("garden figs", "fig", [(-10.5, -14), (10.8, -4), (-10, 10), (11, 24), (-11, 33)], 8, "the trees of the gorge's floor"); S.grow("bamboo", "bamboo", G[::3], 7); S.grow("shrubs", None, G[1::3], 1.3, kind="bush"); S.grow("flowers", None, G[2::3], .6, kind="bush"); S.things("benches", "modern/street/bench", [(s * (a + .9), 0, z, s * Q) for s in (-1, 1) for z in (2, 30)])


ALL = {"elephanta-caves": elephanta, "badami-caves": badami, "dambulla-caves": dambulla, "longyou-caves": longyou, "maijishan": maijishan, "dazu-baodingshan": dazu}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
