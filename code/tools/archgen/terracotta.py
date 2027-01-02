# THE TERRACOTTA ARMY, PIT 1, beside the tomb of the First Emperor at Lintong near Xi'an: dug in by 210 BC, found by well diggers in 1974; as it is seen today (2027-01-01):
#     python3 code/tools/archgen/terracotta.py   ->   assets/architecture/terracotta-army.json and its finish
# PUBLISHED (Wikipedia; the excavation's reports as retold by the museum and by USC's "An Army Underground"): 230 by 62 m, some 5 m deep; eleven corridors, nine of them over 3 m wide with soldiers four abreast,
# a narrow one down each side; floors of small bricks, walls of rammed earth between, a roof of timber, mats and clay that burned and fell; 204 men in three ranks before the front, facing east, the
# flanks' outer files facing out; chariots of four horses among the foot; sloping ways down at the ends; the eastern part dug and its men mended and set up again, over a thousand, each face its own.
# ESTIMATED: the walls' width (2.5 m), the corridors' height, the ranks' spacing, which corridors have the chariots, where the digging stops, the railing. SIMPLIFIED: four kinds of body and five of head, in
# several clays, every man turned a little; 1.85 m tall with his plinth. NOT BUILT: the museum's steel hall over it, the chariots' rotted wood, the western end, still in the ground.
# THE FRAME: +z the east, the army's front; the ground at 0, the floor below it.
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import at, r4
from meshkit import Mesh, Solid
from monument import Site, box, heightfield

G, F, BENCH = .1, -4.8, -1.7                          # the ground, the corridors' floor, the earth walls' heads
HX, HZ, RIM = 31.0, 115.0, 6.0                        # the pit's half width and length, the ground round it
LANE, WALL, FLANK = 3.2, 2.5, 1.8                     # a corridor, an earth wall, the narrow corridor at either side
FRONT, DUG, OPEN = 109.8, 50.0, 54.0                  # where the corridors begin, where the digging stops, where the walls do
INNER = 9 * LANE / 2 + 5 * WALL + FLANK               # the floor's half width
RAMPS, RW, RL = (-22.8, -11.4, 0, 11.4, 22.8), 3.4, 16.0
R = random.Random(210); S = Site("terracotta-army", "Terracotta Army, Pit 1"); A = S.D.add
lane = lambda i: (i - 4) * (LANE + WALL)


def loft(M, rows, n=8, turn=0.0, caps=True):
    """rings up y: (y, x, z, half width, half depth); no `caps` where the ends are inside something"""
    return M.rings([[(x + a * math.cos(q), y, z + b * math.sin(q)) for q in [2 * math.pi * (i + turn) / n for i in range(n)]] for y, x, z, a, b in rows], caps)


def limb(M, pts, n=4):
    """a limb through (x, y, z, r), its rings level: for arms that hang or bend"""
    return M.rings([[(x + r * math.cos(q), y + r * .8 * math.sin(q) * abs(dz), z + r * math.sin(q) * (1 - abs(dz))) for q in [2 * math.pi * i / n for i in range(n)]]
                    for (x, y, z, r), dz in zip(pts, [0.0] * (len(pts) - 1) + [.95 if abs(pts[-1][2] - pts[-2][2]) > .15 else 0.0])])


def body(kind):
    """a soldier without his head, on his plinth, looking along +z: "robed", "armoured", "officer" (long coat, two hands on his sword)"""
    M = Mesh().box(0, .02, .46, .46, 0, .07)
    for s in (-1, 1):
        loft(M, [(.07, s * .1, .03, .07, .11), (.16, s * .1, .02, .065, .075), (.64, s * .095, 0, .09, .095)], 5, caps=False)
    low = .5 if kind != "officer" else .42
    loft(M, [(low, 0, 0, .265, .2), (1.0, 0, 0, .19, .135), (1.24, 0, .01, .225, .15), (1.42, 0, 0, .235, .125), (1.5, 0, 0, .11, .09), (1.57, 0, .01, .072, .075)], 8, caps=False)
    if kind != "robed":                                                                   # the coat of plates over the robe, its shoulder pieces
        hem = .74 if kind == "armoured" else .62
        loft(M, [(hem, 0, .02, .255, .215), (1.0, 0, .01, .225, .165), (1.24, 0, .01, .25, .172), (1.43, 0, 0, .225, .14), (1.45, 0, 0, .16, .11)], 8, caps=False)
        if kind == "armoured":
            for s in (-1, 1): loft(M, [(1.16, s * .315, 0, .08, .105), (1.36, s * .3, 0, .095, .115), (1.47, s * .2, 0, .07, .09)], 5)
    if kind == "officer":
        for s in (-1, 1): limb(M, [(s * .24, 1.42, 0, .075), (s * .33, 1.16, .05, .065), (s * .08, 1.02, .25, .05)])
    else:
        limb(M, [(-.24, 1.42, 0, .075), (-.325, 1.16, 0, .065), (-.3, .88, .05, .042)])
        limb(M, [(.24, 1.42, 0, .075), (.325, 1.15, -.03, .065), (.29, 1.1, .23, .045)] if kind == "armoured" else [(.24, 1.42, 0, .075), (.325, 1.16, 0, .065), (.3, .87, .07, .042)])
    return M


def head(kind):
    """a head from the neck up: hair drawn to a knot on one side, a flat cap tied under the chin, an officer's long cap, a beard"""
    M = loft(Mesh(), [(1.53, 0, .01, .055, .06), (1.58, 0, .02, .06, .075), (1.62, 0, .028, .078, .092), (1.7, 0, .015, .086, .1), (1.77, 0, .0, .08, .09), (1.81, 0, -.01, .045, .05)], 7, .25)
    M.rings([[(-.018, 1.665, .105), (.018, 1.665, .105), (0, 1.715, .1)], [(-.01, 1.67, .135), (.01, 1.67, .135), (0, 1.71, .108)]])
    if kind in (0, 3): loft(M, [(1.77, .045, -.02, .03, .03), (1.83, .05, -.02, .05, .045), (1.885, .05, -.02, .03, .03)], 5)
    if kind == 1: loft(M, [(1.77, -.045, -.03, .03, .03), (1.84, -.05, -.03, .045, .05), (1.88, -.05, -.03, .025, .03)], 5)
    if kind == 2: loft(M, [(1.73, 0, -.01, .098, .108), (1.8, 0, -.015, .09, .1), (1.84, 0, -.04, .06, .07)], 8, .5)
    if kind == 4: M.box(0, -.03, .11, .17, 1.77, 1.85, .9); M.box(0, -.1, .15, .06, 1.8, 1.93, 1.1)
    if kind in (3, 4): M.rings([[(-.05, 1.6, .07), (.05, 1.6, .07), (.03, 1.63, .11), (-.03, 1.63, .11)], [(-.015, 1.545, .09), (.015, 1.545, .09), (.015, 1.55, .11), (-.015, 1.55, .11)]])
    return M


def horse():
    """a chariot's horse, 1.5 m at the withers, its mane cropped, its tail tied"""
    M = Mesh(); q = [2 * math.pi * i / 8 for i in range(8)]
    M.rings([[(a * math.cos(t), y + b * math.sin(t), z) for t in q] for z, y, a, b in ((-.78, 1.12, .1, .14), (-.62, 1.13, .25, .27), (-.25, 1.08, .25, .27), (.2, 1.07, .24, .27), (.5, 1.12, .2, .27), (.66, 1.14, .1, .16))])
    M.rings([[(a * math.cos(t), y + b * math.sin(t) * .55, z + b * math.sin(t) * -.75) for t in q] for y, z, a, b in ((1.18, .5, .13, .27), (1.42, .66, .095, .2), (1.66, .8, .075, .14))])
    M.rings([[(a * math.cos(t), y + b * math.sin(t), z) for t in q[::2]] for z, y, a, b in ((.68, 1.72, .08, .12), (.85, 1.68, .085, .12), (1.18, 1.5, .05, .07), (1.22, 1.49, .035, .05))])
    M.box(0, .6, .045, .3, 1.5, 1.86, 1, .5)
    for s in (-1, 1):
        M.box(s * .05, .74, .03, .05, 1.8, 1.93, .4)
        for z, b in ((.42, 0), (-.58, -.06)): loft(M, [(0, s * .14, z + b, .06, .07), (.1, s * .14, z + b, .045, .05), (.5, s * .14, z + b * .3, .05, .06), (.95, s * .14, z, .09, .13)], 5)
    loft(M, [(.62, 0, -.84, .035, .035), (1.0, 0, -.88, .05, .05), (1.18, 0, -.76, .04, .04)], 5)
    return M


lie = lambda M, y: Mesh().put([(x, z + y, v - .9) for x, v, z in M.V], [(a, c, b) for a, b, c in M.F])   # (laid on his back)


def ground():
    """the pit: the ground round it, a bench of earth at the walls' heads, five ways down at the front; the walls between the corridors; what is not dug yet"""
    M = Solid(); X, Z = HX + RIM, HZ + RIM
    M.add(-X, X, -Z, HZ + RL + 3, F - .6, G); M.cut(-HX, HX, -HZ, HZ, BENCH, G); M.cut(-INNER, INNER, DUG, HZ, F, G)
    for x in RAMPS: M.cut(x - RW / 2, x + RW / 2, HZ, HZ + RL, F, G)
    A("pit", M.part(walked=True), about="THE PIT, 230 by 62 m, and the ground round it")
    A("ramps", Mesh().rings([[(x, F - .2, HZ - .02), (x, F + .01, HZ - .02), (x, G, HZ + RL + .02), (x, F - .2, HZ + RL + .02)] for x in (-RW / 2, RW / 2)]).part(at=[at(x, 0, 0) for x in RAMPS], walked=True), about="the sloping ways by which the army was carried in")
    zs = [OPEN + (FRONT - OPEN) * i / 224 for i in range(225)]; h = lambda i: BENCH + (-.13 if i % 4 in (1, 2) else 0) + .05 * math.sin(i * .37)
    A("earth walls", Mesh().rings([[(-WALL / 2 - .06, F - .1, z), (WALL / 2 + .06, F - .1, z), (WALL / 2 - .06, h(i), z), (-WALL / 2 + .06, h(i), z)] for i, z in enumerate(zs)]).part(at=[at((i - 4.5) * (LANE + WALL), 0, 0) for i in range(10)]),
      about="THE WALLS OF RAMMED EARTH between the corridors, the roof beams' beds still in their heads")
    xs = sorted({r4(v) for i in range(9) for v in (lane(i) - LANE / 2 - .2, lane(i) - LANE / 4, lane(i) + LANE / 4, lane(i) + LANE / 2 + .2)} | {-HX, HX, r4(-INNER), r4(INNER), r4(-INNER + FLANK), r4(INNER - FLANK)})
    zz = [-HZ + .55 * i for i in range(int((DUG + HZ) / .55) + 1)]; zz[-1] = DUG
    sag = lambda x: .32 if any(abs(x - lane(i)) < LANE / 2 for i in range(9)) else 0
    A("not yet dug", heightfield(xs, zz, lambda x, z: BENCH + .5 - sag(x) * (.8 + .3 * math.sin(z * .21 + x)) + (.07 if round((z + HZ) / .55) % 2 else -.07) if -HZ < z < DUG and abs(x) < HX else BENCH + .02),
      about="WHAT IS NOT YET DUG: the fallen roof, its beams pressed in waves into the clay, the men under it still in pieces")
    S.D.parts["not yet dug"]["walked"] = True


def army():
    men = {k: [] for k in ("robed", "armoured", "officer")}; heads = [[] for _ in range(5)]; horses = []
    def man(kind, x, z, yaw=0.0, cap=None):
        p = at(x + R.uniform(-.04, .04), F, z + R.uniform(-.05, .05), yaw + R.uniform(-.07, .07)); men[kind].append(p)
        heads[cap if cap is not None else R.choice((0, 0, 1, 1, 3)) if kind == "robed" else R.choice((0, 1, 2, 2, 3))].append([*p[:3], r4(p[3] + R.uniform(-.09, .09))])
    for rank in range(3):
        for i in range(68): man("robed", (i - 33.5) * .8, FRONT + 2.55 - .9 * rank)
    for s in (-1, 1):
        for i in range(32): man("robed" if i % 3 else "armoured", s * (INNER - .42), FRONT - 1.6 - 1.05 * i, s * math.pi / 2)
    for i in range(9):
        z = FRONT - 1.0; team = {1: 5, 3: 3, 4: 8, 5: 3, 7: 5, 0: 11, 8: 11, 2: 13}.get(i)
        for row in range(20):
            if row == team:
                z -= 1.1; horses += [at(lane(i) + (j - 1.5) * .74, F, z, R.uniform(-.04, .04)) for j in range(4)]; z -= 3.6       # (the chariot stood here: its wood is a print in the earth)
                man("officer", lane(i) - .5, z + 1.0, cap=4); man("armoured", lane(i) + .5, z + 1.0, cap=2); z -= .3
            for j in range(4): man("armoured" if (row * 3 + i) % 5 else "robed", lane(i) + (j - 1.5) * .78, z)
            z -= 1.28
    TEXT = {"robed": "THE MEN IN ROBES, without armour: archers and the van, 204 in three ranks before the front", "armoured": "THE MEN IN COATS OF PLATES, four abreast, the right hand shut round a spear long gone", "officer": "officers in long coats, by the chariots"}
    for k, places in men.items():
        n = 1 if k == "officer" else 3
        for c in range(n): A(f"{k} men {c + 1}", body(k).part(at=places[c::n]), about=TEXT[k] if not c else None)
    for k, places in enumerate(heads): A(f"heads {k + 1}", head(k).part(at=places), about="THE HEADS, made apart and set on: a knot of hair on one side, a cap, an officer's crest, a beard" if not k else None)
    A("horses", horse().part(at=horses), about="THE CHARIOT HORSES, four to a team")
    # where the digging goes on: men in pieces
    spot = lambda i, lo=OPEN + 1.5, hi=72.0: (lane(i) + R.uniform(-1.0, 1.0), R.uniform(lo, hi))
    taken = []
    def free(n, gap):
        out = []
        while len(out) < n:
            x, z = spot(R.randrange(9))
            if all(math.hypot(x - a, z - b) > gap for a, b in taken): taken.append((x, z)); out.append((x, z))
        return out
    for j, k in enumerate(("robed", "armoured")): A(f"fallen men {j + 1}", lie(body(k), .2).part(at=[at(x, F - .02, z, R.uniform(0, 6.3)) for x, z in free(13, 1.9)]), about="men as the diggers find them, thrown down and broken" if not j else None)
    for j in range(2): A(f"fallen heads {j + 1}", lie(head(j), .09).part(at=[at(x, F - .01, z, R.uniform(0, 6.3)) for x, z in free(14, .9)]))
    for j, (w, l, t) in enumerate(((.5, .35, .12), (.3, .22, .1), (.75, .4, .16))): A(f"shards {j + 1}", Mesh().rings([[(w / 2 * math.cos(q), y, l / 2 * math.sin(q)) for q in (.3, 1.5, 2.9, 4.4, 5.5)] for y in (-.05, t)]).part(at=[at(x, F, z, R.uniform(0, 6)) for x, z in free(34, .55)]), about="shards" if not j else None)


def railing():
    """a railing round the edge, open at the ways down"""
    X, Z = HX + .5, HZ + .5; posts, bars = [], {}
    cuts = [v for x in RAMPS for v in (x - RW / 2 - .3, x + RW / 2 + .3)]; edge = [-X] + cuts + [X]
    runs = [((a, Z), (b, Z)) for a, b in zip(edge[::2], edge[1::2])] + [((-X, -Z), (X, -Z))] + [((s * X, -Z), (s * X, Z)) for s in (-1, 1)]
    runs += [((v, Z), (v, HZ + RL - .5)) for v in cuts]
    for (x0, z0), (x1, z1) in runs:
        L = math.hypot(x1 - x0, z1 - z0); n = max(1, round(L / 2.4)); posts += [at(x0 + (x1 - x0) * i / n, G, z0 + (z1 - z0) * i / n) for i in range(n + 1)]
        bars.setdefault(r4(L), []).extend(at((x0 + x1) / 2, G + h, (z0 + z1) / 2, 0 if z0 == z1 else math.pi / 2) for h in (.5, .98))
    A("railing posts", box(.06, .06, 1.04, [list(p) for p in {tuple(p) for p in posts}]), about="the visitors' railing")
    for k, (L, p) in enumerate(bars.items()): A(f"railing bars {k + 1}", box(L, .05, .05, p))


ground(); army(); railing()
EARTH = ["#ad946e", "#9b825e", "#bda581", "#85704f"]; CLAY = [("#9c8d78", "#857765"), ("#a89378", "#8f7b62"), ("#8d857a", "#777067")]
S.write("THE TERRACOTTA ARMY, PIT 1, of the First Emperor of Qin (d. 210 BC), near Xi'an, as it is seen since it was found in 1974: over a thousand of its six thousand men mended and standing in the ranks they were buried in. +z the east, the way they face. PUBLISHED: 230 by 62 m, 5 m deep; eleven corridors between walls of rammed earth, men four abreast in nine; 204 in three ranks before the front; the flank files facing out; teams of four horses. Behind them men still lying in pieces, and behind those the fallen roof not yet dug. ESTIMATED: the walls' width, the spacing, the chariots' corridors. SIMPLIFIED: three bodies and five heads in several clays. NOT BUILT: the hall over it, the chariots' rotted wood.",
        [*[{"parts": [p for p in S.D.parts if p.endswith(f"men {c + 1}") or p in (f"heads {c + 1}", f"heads {c + 4}", f"fallen heads {c + 1}", f"shards {c + 1}")], "color": a, "accent": b, "pat": "plain"} for c, (a, b) in enumerate(CLAY)],
         {"parts": ["horses"], "color": "#94836c", "accent": "#7d6d58", "pat": "plain"}, {"parts": [p for p in S.D.parts if p.startswith("railing")], "color": "#5a5d60", "accent": "#46494c", "pat": "plain"},
         {"parts": ["pit"], "surface": "floor", "below": r4(F + .3), "pattern": "floors/flagstones", "palette": ["#8f8878", "#7c7566", "#a39b89", "#625c50"], "scale": .35, "_about": "the floor's small grey bricks"},
         {"pattern": "stone/sand", "palette": EARTH, "scale": 2.0}],
        {"color": EARTH[0], "accent": EARTH[1], "pat": "plain"}, era="-210-today", region="China",
        site={"dig": [[-HX, -HZ, HX, HZ]] + [[x - RW / 2, HZ, x + RW / 2, HZ + RL] for x in RAMPS], "_dig": "the pit and the ways down into it"},
        facts={"length": {"value": 230, "src": "Wikipedia"}, "width": {"value": 62, "src": "Wikipedia"}, "van": {"value": 204, "src": "USC, An Army Underground"}})
print("men standing:", sum(len(S.D.parts[p]["at"]) for p in S.D.parts if p.endswith(("men 1", "men 2", "men 3")) and "fallen" not in p))
