# seabed.py (2027-01-01): what sits, drifts and creeps IN THE SEA: sponge, sea fan, lamp shells, sea lily, tube worms, giant clam; the box
# jelly, the comb jelly, the stalked jelly, the graptolite; chiton, cone snail, sea slug, bristle worm, brittle star; and looks of the sea
# anemone, the octopus and the squid. Fixed and drifting ones at unit size on ../living5/shells.py's `made` (y up from the floor).
#   python3 rework/invertebrates/seabed.py [names]
from ivlib import *
import random, math
import shells                                                          # noqa: E402
from shells import S, sl                                               # noqa: E402
from insectlib import Bug, add, mul, lerp, nrm, polyline               # noqa: E402
from soft import wavy                                                  # noqa: E402


def made(name, L, *a, **kw):
    """shells.py's `made`, with the two numbers of a shape that its scaling treats wrongly set right: a sweep's aspect, a box's corner"""
    d = shells.made(name, L, *a, **kw)
    for s in d["sculpt"]["shape"]:
        if s["type"] == "sweep": s["pts"] = [[*p[:4], *(v / L for v in p[4:])] for p in s["pts"]]
        if "round" in s: s["round"] *= L
    return d


DRIFT = {"fly": {"alt": [.6, 2.5], "speed": [.02, .08], "hz": .7}}
ring = lambda r, a, y=0: [r * math.cos(a), y, r * math.sin(a)]
ell = lambda id, c, r, color, k=.01, **kw: S("ell", id=id, c=c, r=r, k=k, color=color, **kw)
dab = lambda id, c, r, color, kc=.01, **kw: S("ell", id=id, c=c, r=r, k=.001, kc=kc, color=color, op="paint", **kw)
tube = lambda id, pts, color, k=.01, **kw: S("tube", id=id, pts=pts, k=k, color=color, **kw)
horn = lambda id, pts, color, **kw: S("horn", id=id, pts=pts, color=color, **{"sides": 5, **kw})
FLOOR = lambda color: S("box", id="floor", c=[0, -.5, 0], r=[1.5, .5, 1.5], op="sub", k=.003, color=color)      # (flat underneath)
still = lambda **kw: {"print": "none", **kw}


# ---- what is rooted ----------------------------------------------------------------------------------------------------
@sp("sea/sponge", "sea/coral", bed=["mediterranean", "mesoamerica", "northamerica", "seasia", "australia", "neareast"])
def sponge():
    rng = random.Random(5); sh = []; B, T, V = ({"when": w} for w in ("bath", "tubes", "barrel"))
    lumps = [(0, .1, 0, .36, .22, .32), (-.2, .15, .12, .2, .19, .19), (.2, .13, -.1, .2, .17, .2), (.1, .2, .16, .17, .14, .15), (-.1, .21, -.14, .17, .13, .17)]
    sh += [ell(f"lump{i}", [x, y, z], [a, b, c], "@body", k=.05, pat="mottle", **B) for i, (x, y, z, a, b, c) in enumerate(lumps)]
    for i in range(80):                                     # (the pores, and among them the great ones it breathes out by)
        u, a = rng.uniform(.12, 1), i * 2.4; big = i % 9 == 0; d = nrm([math.cos(a) * math.sqrt(1 - u * u), u, math.sin(a) * math.sqrt(1 - u * u)]); p = max((Bug.on_ell([x, y, z], [l, m, n], d) for x, y, z, l, m, n in lumps), key=lambda q: sum(q[j] * d[j] for j in range(3)))
        sh.append(ell(f"pore{i}", p, [.034 if big else .016] * 3, "@dark", k=.006, op="sub", **B))
    for i, (x, z, h, r, lx, lz) in enumerate(((0, 0, .95, .085, .05, .03), (.15, .08, .72, .078, .16, .08), (-.14, .06, .8, .075, -.12, .1), (.04, -.15, .62, .072, .06, -.14), (-.1, -.12, .48, .066, -.16, -.12), (.17, -.06, .42, .062, .2, -.08))):
        top = [x + lx, h, z + lz]; sh += [tube(f"tube{i}", [[x * .6, .02, z * .6, r * .8], [x, h * .4, z, r], [*top, r * 1.12]], "@body", k=.03, pat="mottle", **T), tube(f"bore{i}", [[*lerp([x, h * .4, z], top, .35), r * .5], [top[0] + lx * .15, h + .12, top[2] + lz * .15, r * .78]], "@dark", k=.012, op="sub", **T)]
    sh += [tube("barrel", [[0, .12, 0, .24], [0, .3, 0, .36], [0, .5, 0, .4], [0, .62, 0, .37]], "@body", k=.02, pat="mottle", **V), S("box", id="brim", c=[0, 1.45, 0], r=[1, .55, 1], op="sub", k=.02, color="@dark", **V), tube("cask", [[0, .45, 0, .12], [0, .8, 0, .2], [0, 1.15, 0, .27]], "@dark", k=.03, op="sub", **V)]
    for i in range(18): a = i * math.pi / 9; sh.append(tube(f"rib{i}", [[*ring(.23, a, .05), .03], [*ring(.39, a, .3), .04], [*ring(.425, a, .55), .04], [*ring(.38, a + .05, .86), .026]], "@body", k=.014, **V))
    return made("sponge", .35, {"body": "#c8a04a", "dark": "#5a3e1c"}, [{"name": "bath sponge"}, {"name": "tube sponge", "scale": 1.6, "params": {"bath": False, "tubes": True}, "body": "#e0c02c", "dark": "#8a6a14"}, {"name": "violet tubes", "scale": 1.4, "params": {"bath": False, "tubes": True}, "body": "#8a5aa0", "dark": "#3e2450"}, {"name": "barrel sponge", "scale": 3.4, "params": {"bath": False, "barrel": True}, "body": "#8e4a34", "dark": "#3a1a12"}],
                f"SPONGES {DAY}, the simplest of all beasts, that sit and sieve the sea through their pores: the BATH SPONGE, Spongia officinalis, a golden-brown cushion full of holes, 25 cm, for which the divers of Kalymnos have gone down with a stone in their arms since Homer; TUBE SPONGES, yellow or violet organ pipes half a metre tall; and the BARREL SPONGE of the "
                "Caribbean, a ribbed brown cask over a metre high that may be two thousand years old.", sh + [FLOOR("@body")], [14000, 3200], cell=.009, params={"bath": True, "tubes": False, "barrel": False}, flags=still())


@sp("sea/sea-fan", "sea/sponge", bed=["mesoamerica", "northamerica", "seasia", "australia", "neareast", "mediterranean"])
def sea_fan():
    rng = random.Random(11); sh = []; twigs = []

    def grow(p, a, r, ln, n):
        """a branch in the fan's plane (x across, y up), forked again and again; the thin ones are hard horns"""
        a += rng.uniform(-.12, .12); q = [p[0] + ln * math.sin(a), p[1] + ln * math.cos(a), p[2] + rng.uniform(-.012, .012)]; m = [(p[0] + q[0]) / 2 + .03 * ln * math.cos(a), (p[1] + q[1]) / 2, p[2]]
        if r > .011: sh.append(tube(f"stem{len(sh)}", [[*p, r], [*m, r * .9], [*q, r * .78]], "@stem", k=.01))
        else: twigs.append([[*p, r], [*m, r * .92], [*q, r * .8], [*add(q, [math.sin(a) * r, math.cos(a) * r, 0]), 0]])
        if n: [grow(q, a + d * rng.uniform(.7, 1.15), r * (.8 if abs(d) < .2 else .68), ln * rng.uniform(.78, .95), n - 1) for d in ((-.42, .36) if n % 3 else (-.55, .0, .55))]
    grow([0, .03, 0], 0, .03, .15, 7); ell_ = ell("foot", [0, .015, 0], [.09, .03, .08], "@stem", k=.02); tips = [t[2][:3] for t in twigs]
    sh += [ell_] + [horn(f"twig{i}", t, "@fan", strand=True) for i, t in enumerate(twigs)]
    links = [(p, q) for i, p in enumerate(tips) for q in tips[i + 1:] if .03 < math.dist(p, q) < .07]; rng.shuffle(links)      # (the cross-links that make a net of it)
    sh += [horn(f"link{i}", [[*p, .005], [*lerp(p, q, .5), .0042], [*q, .0045], [*lerp(q, p, -.05), 0]], "@fan", strand=True, sides=4) for i, (p, q) in enumerate(links[:420])]
    return made("sea-fan", .6, {"fan": "#8a4a9a", "stem": "#6a3a78"}, [{"name": "purple"}, {"name": "yellow", "fan": "#dcb03a", "stem": "#b0822a"}, {"name": "red", "fan": "#b8322e", "stem": "#8a2422"}, {"name": "white", "fan": "#d8d0c4", "stem": "#a89c8c"}],
                f"A SEA FAN {DAY}, Gorgonia ventalina and its kin, 60 cm: a horn coral that grows in ONE PLANE, set square across the current like a net, which it is -- a lattice of branches over branches, purple, yellow or red, each twig coated with little eight-armed mouths. Red coral, the jeweller's, is a cousin. Dried fans hung in every sailor's parlour.", sh + [FLOOR("@stem")], [9000, 2400], cell=.006, flags=still())


@sp("sea/lamp-shells", "sea/mussel", bed=["deep"])
def lamp_shells():
    rng = random.Random(8); sh = [ell("rock", [0, .05, 0], [.46, .13, .4], "@rock"), ell("rockB", [.2, .05, -.1], [.26, .15, .24], "@rock")]
    for i, (x, z, yaw, s, tip) in enumerate(((0, .02, 10, 1.0, 62), (-.24, .1, 160, .8, 50), (.24, .12, 40, .85, 58), (.12, -.2, -70, .78, 55), (-.14, -.18, -130, .88, 60), (.33, -.08, -20, .6, 48), (-.02, .27, 90, .62, 52))):
        a, e = math.radians(yaw), math.radians(tip); t = [math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)]; up = [-math.sin(e) * math.cos(a), math.cos(e), -math.sin(e) * math.sin(a)]; rot = sl.rot_to(t); o = [x, .15, z]
        at = lambda u, v=0: add(add(o, mul(t, (u + .07) * s)), mul(up, v * s))
        sh.append(tube(f"stalk{i}", [[x, .1, z, .022 * s], [*at(.03), .018 * s]], "@stalk"))      # (the fleshy stalk through the beak's hole)
        for nm, v, h in (("big", -.018, .075), ("small", .022, .06)):
            sh += [ell(f"{nm}{i}", at(.17, v), [.155 * s, h * s, .135 * s], "@shell", k=.004, rot=rot), ell(f"{nm}B{i}", at(.27, v), [.07 * s, h * .6 * s, .12 * s], "@shell", k=.02, rot=rot)]
        sh.append(ell(f"beak{i}", at(.035, -.045), [.05 * s, .04 * s, .045 * s], "@shell", k=.02, rot=rot)); sh.append(dab(f"gape{i}", at(.22, .003), [.16 * s, .007, .2 * s], "@gape", kc=.002, rot=rot))
        sh += [dab(f"grow{i}_{j}", at(0), [q * s, q * s * .9, q * s], col, kc=.005) for j, (q, col) in enumerate(((.27, "@zone"), (.255, "@shell"), (.19, "@zone"), (.175, "@shell"), (.11, "@zone"), (.1, "@shell")))]
    sh.append(dab("rockSkin", [0, -.02, 0], [.8, .215, .8], "@rock", kc=.01))
    return made("lamp-shells", .14, {"shell": "#c8a882", "zone": "#a07c56", "stalk": "#8a7452", "gape": "#3a2a1c", "rock": "#6a665e"}, [{"name": "horn-coloured"}, {"name": "coral red", "shell": "#c8684a", "zone": "#9a4a34"}, {"name": "grey", "shell": "#a8a296", "zone": "#7c766a"}],
                f"LAMP SHELLS {DAY}, brachiopods, 4 to 5 cm each, a cluster on a stone: like mussels at first sight, but the two halves are UNEQUAL, a larger below with a beak PIERCED like the spout of a Roman oil lamp, and a fleshy stalk through the hole holds it to the rock. For three hundred million years they were the shellfish of every sea and their shells are half of many a limestone; a few live on in the cold and the dark, hardly changed.",
                sh + [FLOOR("@rock")], [14000, 3200], cell=.006, flags=still())


@sp("sea/sea-lily", "sea/lamp-shells", bed=["deep"])
def sea_lily():
    sh = [tube("stem", [[.04 * math.sin(3 * t), t * .62, .02 * math.sin(4 * t + 1), .0125] for t in (i / 12 for i in range(13))], "@stem", k=.004)]; C = [.04 * math.sin(3), .62, .02 * math.sin(5)]
    sh += [dab(f"disc{i}", [.04 * math.sin(3 * t), t * .62, .02 * math.sin(4 * t + 1)], [.03, .0035, .03], "@joint", kc=.002) for i, t in enumerate((j + .5) / 30 for j in range(30))]       # (the stalk a pile of coin-like discs)
    for i in range(6): a = i * 1.05; sh.append(horn(f"root{i}", [[0, .03, 0, .012], [*ring(.06, a, .012), .009], [*ring(.13, a + .2, .005), .005], [*ring(.17, a + .35, .004), 0]], "@stem"))
    for j, y in enumerate((.2, .36, .5)): sh += [horn(f"cirrus{j}_{i}", [[.04 * math.sin(3 * y / .62), y, .01, .005], [*add([.03, y + .015, .01], ring(.045, i * 1.256 + j)), .004], [*add([.03, y - .02, .01], ring(.08, i * 1.256 + j)), 0]], "@joint", sides=4) for i in range(5)]
    sh.append(S("sweep", id="cup", pts=[[C[0], C[1] - .01, C[2], .018, 1], [C[0], C[1] + .03, C[2], .04, 1], [C[0], C[1] + .07, C[2], .048, 1], [C[0], C[1] + .085, C[2], .03, 1]], k=.008, color="@cup"))
    n = 0                                                   # (ten arms, feathered both sides, opened like a flower into the current)
    for i in range(10):
        a = i * math.pi / 5 + .1; P = [add(C, ring(r, a + w, y)) for r, y, w in ((.035, .07, 0), (.085, .13, 0), (.15, .2, .05), (.215, .25, .08), (.265, .27, .1), (.3, .26, .1), (.315, .23, .1))]
        sh.append(horn(f"arm{i}", [[*p, r] for p, r in zip(P, (.014, .012, .01, .008, .006, .004, 0))], "@arm", sides=6, bone="crown"))
        for j, p in enumerate(polyline(P, 15)[2:-1]):
            s = ring(1, a + math.pi / 2); ln = .055 * math.sin(math.pi * (j + 2.5) / 17) + .012
            for e in (1, -1): sh.append(horn(f"pinnule{n}", [[*p, .0035], [*add(add(p, mul(s, e * ln * .6)), [0, ln * .35, 0]), .0026], [*add(add(p, mul(s, e * ln)), [0, ln * .75, 0]), 0]], "@pinnule", sides=3, bone="crown", strand=True)); n += 1
    return made("sea-lily", .6, {"stem": "#c8a87a", "joint": "#a88656", "cup": "#c89a5a", "arm": "#d8a85a", "pinnule": "#e8c88a"}, [{"name": "straw"}, {"name": "rose", "arm": "#c86a5a", "pinnule": "#e0988a", "cup": "#b85a4a"}, {"name": "violet", "arm": "#8a5a8a", "pinnule": "#b890b8", "cup": "#7a4a7a"}],
                f"A SEA LILY {DAY}, a crinoid, 60 cm: no flower but a cousin of the starfish, mouth up, on a STALK OF STONE DISCS like a pile of coins, with a cup at its top and TEN FEATHERED ARMS spread to comb the water. In the warm shallow seas of old they stood in meadows; their scattered discs are Saint Cuthbert's beads and whole beds of limestone. A few still live, deep down, and can drag themselves away from a hungry urchin.",
                sh + [FLOOR("@stem")], [9000, 2200], cell=.005, rig=[("crown", "body", C, {"axis": "z", "deg": 4, "speed": .25, "phase": 0})], flags=still())


@sp("sea/tube-worms", "sea/sea-lily", bed=["northamerica"])
def tube_worms():
    rng = random.Random(21); sh = [ell("rock", [0, .0, 0], [.34, .09, .3], "@rock", k=.03), ell("rockB", [-.14, .01, .1], [.2, .12, .17], "@rock", k=.03)]; n = 0
    for i in range(17):
        a, r = i * 2.4, .055 * math.sqrt(i); b = ring(r, a, .02); h = .92 - .55 * r / .25 * rng.uniform(.4, 1.1); lean = mul(ring(1, a + rng.uniform(-.6, .6)), r * 1.1 + .02); top = add(b, [lean[0], h, lean[2]]); mid = add(lerp(b, top, .5), [rng.uniform(-.03, .03), 0, rng.uniform(-.03, .03)]); w = .0155
        sh += [tube(f"tube{i}", [[*b, w * .9], [*mid, w], [*top, w * 1.15]], "@tube", k=.004), *[dab(f"ring{i}_{j}", lerp(mid, top, .1 + .3 * j), [.03, .003, .03], "@seam", kc=.002) for j in range(3)], tube(f"collar{i}", [[*top, w * .8], [*add(top, [0, .02, 0]), w * .75]], "@collar", k=.003)]
        sh.append(ell(f"heart{i}", add(top, [0, .062, 0]), [.0225, .05, .0225], "@plume", k=.002, bone="plumes", wet=.6))
        for j in range(9):
            q = j * .698; up = .085 if j % 2 else .1; sh.append(horn(f"plume{n}", [[*add(top, ring(.004, q, .01)), .007], [*add(top, ring(.024, q, up * .55)), .0095], [*add(top, ring(.02, q, up)), .005], [*add(top, ring(.012, q, up + .018)), 0]], "@plume", bone="plumes", strand=True, n=4, sides=5)); n += 1
    return made("tube-worms", 1.7, {"tube": "#e6e0d2", "seam": "#c0b8a4", "collar": "#d8a090", "plume": "#c8201e", "rock": "#3a3430"}, [{"name": "red plumes"}, {"name": "young, dark plumes", "scale": .6, "plume": "#8a1a18"}],
                f"GIANT TUBE WORMS {DAY}, Riftia pachyptila, a clump to 1.7 m tall about a hot spring of the Pacific deep, 2500 m down where no light has ever been: WHITE HORNY TUBES as thick as a wrist, out of each a BLOOD-RED PLUME that draws back at a touch. The worm has neither mouth nor gut: bacteria inside it make its food out of the spring's sulphur. Nobody knew of any of it before 1977.",
                sh + [FLOOR("@rock")], [12000, 2800], cell=.0075, rig=[("plumes", "body", [0, .7, 0], {"axis": "z", "deg": 1.2, "speed": .4, "phase": 0})], flags=still())


@sp("sea/giant-clam", "sea/oyster", bed=["oceania", "seasia", "australia", "india"])
def giant_clam():
    """hinge down, mouth up: two valves of corrugated sheet, their wavy lips parallel, and the mantle bulging between"""
    H = lambda u: .54 * (1 - .5 * abs(u) ** 2.6) + .045 * math.cos(u * math.pi * 2.5) ** 2 - .02; wave = lambda u: .085 * math.cos(u * math.pi * 2.5); gap = lambda u: .115 * (1 - abs(u) ** 3) + .012; NU, NV = 30, 6

    def valve(e):
        """from the hinge out over the belly and in again to the lip, folded deeper and deeper"""
        return lambda u, v: [u * (.2 + .33 * math.sin(v * math.pi / 2) ** .6), .045 + v * H(u), wave(u) * 1.25 * v ** .7 * (1 - .2 * v) + e * (gap(u) * v + .24 * math.sin(math.pi * v ** .8) * (1 - .55 * u * u) + .03), .036 - .012 * v]
    top = lambda u, w: [u * .525, H(u) + .01 + .055 * (1 - w * w) - .03 * abs(u) ** 4, wave(u) * 1.04 + w * (gap(u) + .045 * (1 - abs(u) ** 4)) * 1.0]
    sh = [sheet("valveL", "@shell", valve(1), NU, NV), sheet("valveR", "@shell", valve(-1), NU, NV), sheet("mantle", "@mantle", lambda u, v: [*top(u * .96, 2 * v - 1), .022], 24, 4, wet=.9), tube("hinge", [[-.2, .04, 0, .045], [.2, .04, 0, .045]], "@shell", k=.03)]
    sh += [S("tube", id=f"frill{nm}", pts=[[*add(top(-.95 + 1.9 * i / 30, e * 1.02), [0, .012 * (i % 2), 0]), .019] for i in range(31)], color="@frill", k=.008, wet=.9) for e, nm in ((1, "A"), (-1, "B"))]
    for e, hollows in ((1, (-.4, .4)), (-1, (-.8, 0, .8))):   # (the shadow in every fold, and the years' lines across)
        f = valve(e); sh += [S("tube", id=f"fold{e}_{u}", pts=[[*f(u, .15 + .17 * j)[:3], .02 + .012 * j / 5] for j in range(6)], color="@fold", op="paint", k=.001, kc=.02) for u in hollows]
        sh += [S("tube", id=f"year{e}_{v}", pts=[[*add(f(-1 + i / 9, v)[:3], [0, 0, e * .03]), .009] for i in range(19)], color="@fold", op="paint", k=.001, kc=.004) for v in (.55, .78, .91)]
    for i in range(30): u = -.9 + 1.8 * ((i * 11) % 30) / 29; w = ((i * 7) % 9 - 4) / 5; sh.append(dab(f"spot{i}", top(u, w), [.019, .05, .019], "@spot", kc=.004))
    a, c = top(-.22, 0), top(.28, 0)                          # (where it breathes in: a slit; and out: a chimney)
    sh += [ell("slit", a, [.055, .06, .014], "@dark", k=.008, op="sub"), tube("chimney", [[*c[:2], c[2], .036], [*add(c, [0, .06, 0]), .026]], "@mantle", k=.02, wet=.9), ell("hole", add(c, [0, .085, 0]), [.014, .045, .014], "@dark", k=.004, op="sub"), FLOOR("@shell")]
    return made("giant-clam", 1.05, {"shell": "#d6cdb8", "fold": "#9a8c72", "mantle": "#2a6a8a", "frill": "#3a9a9a", "spot": "#7ad8c8", "dark": "#122a34"}, [{"name": "blue"}, {"name": "brown and gold", "mantle": "#7a5a2e", "frill": "#a88a3a", "spot": "#4ab0a0"}, {"name": "violet", "mantle": "#4a3a8a", "frill": "#7a5ab8", "spot": "#9ad0e8"}, {"name": "green", "mantle": "#3a7a4a", "frill": "#6aa84a", "spot": "#c8e07a"}],
                f"THE GIANT CLAM {DAY}, Tridacna gigas, of the reefs from Sumatra to the Carolines, over a metre long and 200 kg: two shells thick as a wall, HEAVILY FLUTED, their wavy lips fitting one another, and bulging between them the MANTLE, blue, green or violet, spotted with shining rings -- a garden, for it lives by the algae it farms in its flesh and turns to the sun. It cannot snap shut on a diver's foot; it takes minutes to close. Its shells have been holy-water fonts, "
                "baths and, ground to rings, money.", sh, [18000, 7000], cell=.015, flags=still())


# ---- what drifts -------------------------------------------------------------------------------------------------------
SWAY = lambda n, y, ax="z", d=5, ph=0.0: (n, "body", [0, y, 0], {"axis": ax, "deg": d, "speed": .5, "phase": ph})


@sp("sea/box-jellyfish", "sea/jellyfish", sea=["australia", "seasia", "oceania"])
def box_jellyfish():
    sh = [S("box", id="bell", c=[0, .0, 0], r=[.36, .42, .36], round=.24, k=.02, color="@bell", wet=.9), S("box", id="hollow", c=[0, -.2, 0], r=[.3, .42, .3], round=.18, k=.02, op="sub", color="@inside"), ell("dome", [0, .36, 0], [.27, .14, .27], "@bell", k=.06, wet=.9), tube("stomach", [[0, .3, 0, .12], [0, .08, 0, .07], [0, -.06, 0, .05]], "@inside", k=.03)]
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; c = ring(.43, a); bn = f"legs{i}"; sh.append(tube(f"edge{i}", [[*ring(.4, a, .25), .05], [*ring(.43, a, -.1), .05], [*ring(.44, a, -.4), .055]], "@edge", k=.03)); f = ring(.42, a - math.pi / 4); sh.append(ell(f"eye{i}", [f[0] * .87, -.26, f[2] * .87], [.02, .024, .02], "@eye", k=.006))
        hand = ring(.56, a, -.56); sh += [tube(f"pedalium{i}", [[*ring(.43, a, -.38), .055], [*ring(.5, a, -.48), .05], [*hand, .055]], "@edge", k=.02, bone=bn)]
        for j in range(7):                                   # (a hand of ribbons at each corner)
            b = a + (j - 3) * .5; r = .03 + .025 * (j % 3); q = add(hand, ring(r, b, 0)); L = 2.5 + .5 * ((i * 3 + j * 5) % 4) / 3; w = .05 * math.sin(i + j); sh.append(horn(f"ribbon{i}_{j}", [[*hand, .016], [*add(q, [0, -.12, 0]), .014], [*add(q, [w, -L * .35, w]), .0125], [*add(q, [-w, -L * .7, w * 2]), .01], [*add(q, [w, -L, 0]), 0]], "@ribbon", sides=5, bone=bn, aspect=.45))
    return made("box-jellyfish", .3, {"bell": "#c2d6dc", "inside": "#a8c0ca", "edge": "#d4e4e6", "eye": "#2a2420", "ribbon": "#d8d4e0"}, [{"name": "glass blue"}, {"name": "milky", "bell": "#d8dcd8", "inside": "#bcc4c0"}],
                f"THE SEA WASP {DAY}, Chironex fleckeri, the great box jellyfish of northern Australia and the Malay seas, 30 cm: a BELL SQUARE LIKE A BOX, near invisible in the water, and from a claw-like stump at EACH OF ITS FOUR CORNERS a bundle of flat ribbons up to three metres long. It has twenty-four eyes, swims faster than a man and steers round posts. Its sting can stop a heart in three minutes: in summer "
                "nobody bathes there without a net.", sh, [9000, 2400], cell=.011, rig=[(f"legs{i}", "body", ring(.44, math.pi / 4 + i * math.pi / 2, -.4), {"axis": "zx"[i % 2], "deg": 5, "speed": .5, "phase": -1.2 * i}) for i in range(4)], flags=DRIFT)


@sp("sea/comb-jelly", "sea/box-jellyfish", sea=["north", "europe", "mediterranean", "northamerica", "japan"])
def comb_jelly():
    G, B = ({"when": w} for w in ("gooseberry", "melon")); hues = ("@combA", "@combB", "@combC", "@combD"); bag = (([0, .06, 0], [.37, .48, .25]), ([0, -.2, 0], [.36, .36, .25]))
    sh = [ell("body", [0, 0, 0], [.42, .5, .4], "@body", wet=1.0, **G), ell("gut", [0, .0, 0], [.12, .47, .6], "@gut", op="paint", k=.001, kc=.05, **G), *[ell(f"bag{i}", *e, "@body", k=.05, wet=1.0, **B) for i, e in enumerate(bag)], ell("mouth", [0, -.58, 0], [.29, .22, .17], "@gut", op="sub", k=.03, **B)]
    for i in range(8):                                      # (eight rows of beating combs, rainbows running down them)
        a = i * math.pi / 4 + math.pi / 8; face = dict(k=.004, wet=1.0, rot=[0, -math.degrees(a), 0])
        for j in range(13):
            t = .13 + .058 * j; n = ring(math.sin(math.pi * t), a, math.cos(math.pi * t)); sh.append(ell(f"combG{i}_{j}", [n[0] * .42, n[1] * .5, n[2] * .4], [.012, .009, .036], hues[(i + j) % 4], **face, **G))
            y = .42 - .062 * j; r, d = max((math.sqrt(max(0, 1 - ((y - c[1]) / e[1]) ** 2)), e) for c, e in bag); sh.append(ell(f"combM{i}_{j}", [d[0] * r * math.cos(a), y, d[2] * r * math.sin(a)], [.011, .008, .026], hues[(i + j) % 4], **face, **B))
    P = [[.34, -.1, 0], [.46, -.2, .04], [.56, -.6, .1], [.5, -1.1, .02], [.62, -1.7, -.08], [.55, -2.3, 0]]
    for e, bn in ((1, "trailA"), (-1, "trailB")):           # (two fishing lines, fringed down one side)
        L = [[e * p[0], p[1], e * p[2]] for p in P]; sh.append(horn(f"line{bn[-1]}", [[*p, r] for p, r in zip(L, (.02, .016, .012, .01, .008, 0))], "@line", bone=bn, **G))
        for j, p in enumerate(polyline(L, 22)[4:]): sh.append(horn(f"fringe{bn[-1]}{j}", [[*p, .006], [*add(p, [e * .1, -.07, .03]), .004], [*add(p, [e * .17, -.2, .05]), 0]], "@line", bone=bn, sides=3, strand=True, **G))
    return made("comb-jelly", .03, {"body": "#cfdfe4", "gut": "#e8c8b8", "combA": "#d86a9a", "combB": "#5ac8d8", "combC": "#8ad86a", "combD": "#e8c84a", "line": "#ecd8cc"}, [{"name": "sea gooseberry"}, {"name": "melon jelly", "scale": 4, "params": {"gooseberry": False, "melon": True}, "body": "#dcb0a8", "gut": "#c8706a"}],
                f"COMB JELLIES {DAY}, no jellyfish: they have no sting, and row with EIGHT ROWS OF TINY COMBS down the sides, along which RAINBOWS RUN as they beat. The SEA GOOSEBERRY, Pleurobrachia, 3 cm, a ball of glass trailing two fringed fishing lines ten times its length, cast up in thousands on North Sea beaches; the MELON JELLY, Beroe, a rosy bag of 12 cm, all mouth, that swallows other comb jellies whole.",
                sh, [9000, 2400], cell=.011, rig=[SWAY("trailA", -.1), SWAY("trailB", -.1, "x", 5, -1)], params={"gooseberry": True, "melon": False}, flags=DRIFT)


@sp("sea/stalked-jellyfish", "sea/comb-jelly", bed=["north", "europe", "northamerica", "japan"])
def stalked_jellyfish():
    sh = [ell("foot", [0, .02, 0], [.12, .03, .12], "@body", k=.03), S("sweep", id="trumpet", pts=[[0, .02, 0, .06, 1], [0, .25, 0, .045, 1], [0, .45, 0, .07, 1], [0, .62, 0, .18, 1], [0, .71, 0, .31, 1], [0, .76, 0, .355, 1], [0, .785, 0, .2, 1], [0, .79, 0, .03, 1]], k=.02, color="@body", wet=.8, bones=["body", "cup"]), ell("bowl", [0, .93, 0], [.33, .2, .33], "@inside", k=.02, op="sub"), ell("mouth", [0, .76, 0], [.06, .06, .06], "@gonad", k=.03, bone="cup")]
    for i in range(8):
        a = i * math.pi / 4 + .2; sh += [tube(f"arm{i}", [[*ring(.27, a, .73), .05], [*ring(.4, a, .84), .042], [*ring(.47, a, .93), .034]], "@body", k=.03, bone="cup", wet=.8), tube(f"gonad{i}", [[*ring(.1, a, .715), .02], [*ring(.24, a, .775), .024], [*ring(.38, a, .86), .016]], "@gonad", k=.008, bone="cup"), ell(f"anchor{i}", ring(.36, a + math.pi / 8, .8), [.035, .045, .035], "@knob", k=.012, bone="cup")]
        o = ring(.48, a, .945)
        for j in range(11):                                  # (a pompom of knobbed tentacles on every arm)
            u = 1 - .17 * (j % 6); b = j * 2.4; d = add(mul(ring(1, b), math.sqrt(1 - u * u)), [math.cos(a) * .5, u, math.sin(a) * .5]); e = add(o, mul(nrm(d), .085)); sh += [horn(f"tent{i}_{j}", [[*o, .008], [*lerp(o, e, .6), .006], [*e, .012], [*add(e, mul(nrm(d), .012)), 0]], "@knob", bone="cup", sides=5)]
    return made("stalked-jellyfish", .035, {"body": "#b8603a", "inside": "#c87848", "gonad": "#7a3a20", "knob": "#e0a878"}, [{"name": "rust"}, {"name": "green", "body": "#7a8a3a", "inside": "#94a04c", "gonad": "#4e5a22", "knob": "#c8cc8a"}, {"name": "rose", "body": "#b85a78", "inside": "#cc7a92", "gonad": "#7a2e4a", "knob": "#e8b4c0"}],
                f"A STALKED JELLYFISH {DAY}, Haliclystus, 35 mm: a jellyfish that never let go -- it STANDS ON A STALK on weed and eelgrass of cold shores, its trumpet of a bell turned up, EIGHT ARMS each with a POMPOM of a hundred knobbed tentacles. It bends over to bring a shrimp to its mouth, and somersaults to a better place.", sh, [9000, 2400], cell=.0075, rig=[("cup", "body", [0, .3, 0], {"axis": "z", "deg": 5, "speed": .3, "phase": 0})], flags=still())


@sp("sea/graptolite", "sea/ammonite", sea=["deep"])
def graptolite():
    sh = []; T, L = ({"when": w} for w in ("fork", "saws"))
    def saw(id, a, b, n, side, when, r=.016):
        """one branch: a stem, and along one side of it the animals' little cups, each overlapping the next like saw teeth"""
        d = nrm([b[i] - a[i] for i in range(3)]); sh.append(tube(id, [[*a, r * .8], [*lerp(a, b, .5), r], [*b, r * .75]], "@stem", k=.006, **when))
        for j in range(n): p = lerp(a, b, (j + .4) / n); q = add(add(p, mul(side, r * 2.6)), mul(d, r * 1.7)); sh.append(horn(f"{id}cup{j}", [[*p, r * .8], [*lerp(p, q, .6), r * .75], [*q, r * .62], [*add(q, mul(d, r * .1)), 0]], "@cup", sides=6, **when)); sh.append(horn(f"{id}arm{j}", [[*q, r * .3], [*add(q, mul(add(side, d), r * 1.5)), 0]], "@polyp", sides=3, **when))
    for e in (1, -1): saw(f"prong{'ab'[e < 0]}", [0, .42, 0], [e * .16, -.5, 0], 24, nrm([-e, -.1, 0]), T)
    sh += [horn("sicula", [[0, .38, 0, .026], [0, .46, 0, .018], [0, .6, 0, .005], [0, .75, 0, 0]], "@stem", **T)]
    sh += [ell("float", [0, .5, 0], [.1, .09, .1], "@polyp", k=.02, wet=.9, **L)]
    for i in range(7): a = i * .9; saw(f"saw{i}", ring(.03, a, .45), ring(.24, a, -.25 - .1 * (i % 3)), 15, nrm(ring(1, a, .2)), L, .013)
    return made("graptolite", .09, {"stem": "#3e3428", "cup": "#5a4a36", "polyp": "#d8c8a8"}, [{"name": "tuning fork"}, {"name": "tuning fork"}, {"name": "cluster under a float", "scale": 1.5, "params": {"fork": False, "saws": True}}],
                f"GRAPTOLITES {DAY}, 'writing in the stone', of the seas 480 to 400 million years ago: a drifting colony, 9 cm, of hundreds of tiny animals, each in its own horny cup, the cups set along a stem like the TEETH OF A SAW. Didymograptus, here, is a TUNING FORK; others hung in bunches from a float. They rained down on the floors of all oceans and lie in black slate like pencil strokes, "
                "and changed so quickly that a geologist reads the age of the rock from them.", sh, [7000, 2000], cell=.006, params={"fork": True, "saws": False}, flags=DRIFT)


# ---- what creeps -------------------------------------------------------------------------------------------------------
@sp("sea/chiton", "sea/limpet", bed=["northamerica", "southamerica", "australia", "oceania", "japan", "europe"])
def chiton():
    sh = [ell("girdle", [0, .035, 0], [.5, .075, .3], "@girdle", k=.02, pat="mottle")]; X = [.335 - .094 * i for i in range(8)]
    for i in reversed(range(8)):                             # (eight roof tiles, each over the next one's front)
        x = X[i]; w = .225 * math.sqrt(1 - (x / .47) ** 2); h = .13 * (1 - (x / .6) ** 2); sh += [ell(f"plate{i}", [x, .03 + .004 * (i % 2), 0], [.07, h, w], "@plate", k=.006, rot=[0, 0, -7]), dab(f"edge{i}", [x - .052, .05, 0], [.009, .2, .24], "@edge", kc=.004), dab(f"keel{i}", [x, .03 + h, 0], [.05, .03, .02], "@keel", kc=.008)]
        for e, z in enumerate((.45, .75)): sh.append(dab(f"ray{i}_{e}", [x + .01, .05, w * z], [.045, .2, .012], "@edge", kc=.006, mirror=True))
    for i in range(54): a = i * math.pi / 27; c = [.47 * math.cos(a), .06, .275 * math.sin(a)]; sh.append(horn(f"spine{i}", [[*c, .011], [*add(c, [.035 * math.cos(a), .02, .035 * math.sin(a)]), .007], [*add(c, [.06 * math.cos(a), .012, .06 * math.sin(a)]), 0]], "@spine", sides=4))
    return made("chiton", .07, {"girdle": "#6a5a44", "plate": "#5e7268", "edge": "#2e3a36", "keel": "#a8a890", "spine": "#9a8a68"}, [{"name": "green-grey"}, {"name": "green-grey"}, {"name": "brown", "plate": "#7a5a40", "edge": "#3e2a1e"}, {"name": "lined, rose and blue", "plate": "#b05a5a", "edge": "#3a4a8a", "keel": "#e0b0a0"}],
                f"A CHITON {DAY}, a coat-of-mail shell, 7 cm: an oval snail without a spiral, its back armoured with EIGHT OVERLAPPING PLATES in a leathery spiny belt. It clings to the surf's rocks so hard that a knife is needed, rolls up like a woodlouse when it is got off, and rasps the stone with teeth tipped in IRON. Each night it grazes and by morning is back in its own hollow.", sh + [FLOOR("@girdle")], [11000, 2600], cell=.0065, flags=still())


@sp("sea/cone-snail", "sea/cowrie", bed=["oceania", "seasia", "australia", "india", "africa"])
def cone_snail():
    O = lambda x, y=0, z=0: [x, .2 + y, z]; prof = [(-.37, .205), (-.33, .215), (-.2, .195), (.0, .145), (.2, .092), (.36, .05), (.4, .04)]
    sh = [S("sweep", id="shell", pts=[[*O(x), r, 1] for x, r in prof], k=.01, color="@shell", wet=.8)]
    for i, (x, r) in enumerate(((-.385, .17), (-.41, .13), (-.44, .09), (-.47, .055), (-.5, .025))): sh.append(ell(f"whorl{i}", O(x), [.025, r, r], "@shell", k=.006, wet=.8))
    for i in range(13):                                       # (the net of a textile cone: tents, row on row)
        for j in range(4):
            x = -.3 + .215 * j + .05 * (i % 2); a = i * 2 * math.pi / 13; r = next(r0 + (r1 - r0) * (x - x0) / (x1 - x0) for (x0, r0), (x1, r1) in zip(prof, prof[1:]) if x0 <= x <= x1); c = O(x, r * math.cos(a), r * math.sin(a)); w = r * .24; r += .004; c = O(x, r * math.cos(a), r * math.sin(a))
            sh.append(S("tube", id=f"tent{i}_{j}", pts=[[x - .05, c[1] - w * math.sin(a), c[2] + w * math.cos(a), .0125], [x + .045, c[1], c[2], .015], [x - .05, c[1] + w * math.sin(a), c[2] - w * math.cos(a), .0125]], k=.001, kc=.004, color="@net", op="paint"))
    sh += [dab(f"belt{i}", O(x), [.022, .3, .3], "@net", kc=.012) for i, x in enumerate((-.13, .12))]
    sh += [ell("slit", O(.06, -.14, .07), [.3, .05, .02], "@lip", k=.01, op="sub", rot=[0, 8, 14]), ell("foot", [-.02, .025, .01], [.42, .035, .11], "@foot", k=.03, wet=.8), ell("neck", [.3, .07, .01], [.14, .065, .07], "@foot", k=.04, wet=.8), tube("siphon", [[.36, .13, .0, .04], [.48, .17, .0, .034], [.58, .24, .0, .036]], "@foot", k=.02, bone="head", wet=.8), dab("siphonRing", [.56, .225, 0], [.02, .06, .06], "@net", kc=.006, bone="head"), ell("siphonHole", [.6, .258, 0], [.03, .018, .018], "@net", op="sub", k=.004, bone="head")]
    sh += [tube("snout", [[.4, .07, .01, .035], [.5, .055, .01, .022], [.56, .05, .01, .016]], "@snout", k=.02, bone="head", wet=.8), horn("eyeStalk", [[.4, .09, .03, .011], [.45, .11, .07, .008], [.475, .115, .085, 0]], "@foot", mirror=True, bone="head"), horn("dart", [[.55, .05, .01, .005], [.63, .046, .01, 0]], "@lip", bone="head", sides=4)]
    return made("cone-snail", .1, {"shell": "#e8dcc0", "net": "#8a4a1e", "lip": "#f4ece0", "foot": "#c8b49a", "snout": "#c8503a"}, [{"name": "cloth of gold"}, {"name": "geographer", "scale": 1.25, "shell": "#e0c8b8", "net": "#9a5a40"}, {"name": "marbled, black and white", "net": "#1e1816", "shell": "#f0ece2"}],
                f"A CONE SNAIL {DAY}, Conus textile, the cloth of gold, 10 cm: a shell like an ICE-CREAM CONE laid down, a low spire at the broad end, polished and covered with a NET OF BROWN TENTS. Out of the narrow end reach a banded breathing pipe and a red snout, and in that a HARPOON, hollow, dipped in the strongest poison of any snail: it spears fish and swallows them asleep, and has killed some thirty people who picked it up for its "
                "beauty. Collectors once paid more for a cone than for a Vermeer.", sh + [FLOOR("@foot")], [13000, 3000], cell=.006, rig=[("head", "body", [.36, .1, 0], {"axis": "y", "deg": 8, "speed": .4, "phase": 0})], flags=still())


@sp("sea/sea-slug", "sea/cone-snail", bed=["seasia", "australia", "oceania", "mediterranean", "india", "japan"])
def sea_slug():
    b = Bug("sea-slug", .05, {"body": "#2a4ab8", "edge": "#f0c02a", "line": "#14163a", "pale": "#a8d0f0", "horn": "#f07a1e", "foot": "#4a6ad0"}, f"A SEA SLUG {DAY}, a nudibranch, Chromodoris, 5 cm: a snail that gave up its shell for a dress, BLUE STRIPED BLACK WITH A GOLDEN HEM, two ORANGE HORNS on the head with which it smells, and a ROSETTE OF GILLS standing open on its back like a flower. It eats sponges and stores their poison; the colours say so. Coats: blue and gold; white spotted red; the rose. "
            f"Written by {BY} on insects/insectlib.py.", coats=[{"name": "blue and gold"}, {"name": "blue and gold"}, {"name": "white, spotted", "body": "#f0ece4", "pale": "#f0ece4", "line": "#c83a3a", "horn": "#c83a6a", "edge": "#e0a0c0", "foot": "#f0ece4"}, {"name": "rose", "body": "#d86a8a", "pale": "#f0b0c0", "line": "#a83a5a", "horn": "#f0d0d8", "edge": "#f4e0e4", "foot": "#e088a0"}], legLen=.04, tris=(12000, 3000), cell=1 / 160, dir="sea")
    R = .085; names = b.chain(wavy(.42, -.46, R, .025, 9), 10, wave=("y", 4, .5, -.5), r=R); b.bone("head", "body", [.42, R, 0], {"shape": "sphere", "size": {"r": .04}}, anim={"axis": "y", "deg": 8, "speed": .3, "phase": 0}); b.head_at, b.head_r = [.45, R, 0], .1
    b.soft("body", [(0, R * .7, 1), (.12, R * 1.0, 1), (.45, R * 1.25, .95), (.75, R * .95, .9), (.92, R * .5, .8), (1, R * .2, .7)], "@body", wet=.9)
    for i in range(24):                                       # (the skirt of the mantle, waving, hemmed with gold)
        t = .015 + .93 * i / 23; p = b.chain_pt(t, 100); w = .03 + .012 * math.sin(i * 1.7); bn = names[min(9, int(t * 10))]; b.ell(f"skirt{i}", add(p, [0, .012 + .01 * math.sin(i * 1.7), w * .4]), [.035, .014, w], "@body", k=.014, bone=bn, mirror=True, wet=.9); b.ell(f"hem{i}", add(p, [0, .012 + .012 * math.sin(i * 1.7), w * 1.3]), [.03, .0125, .016], "@edge", k=.01, bone=bn, mirror=True, wet=.9)
    for j, a in enumerate((0, 42)): b.line(f"stripe{j}", [b.chain_pt(.05 + .85 * i / 10, a) for i in range(11)], .013, "@line", bone=names[4], mirror=bool(j)); b.line(f"pale{j}", [b.chain_pt(.08 + .8 * i / 10, a + 21) for i in range(11)], .006, "@pale", bone=names[4], mirror=True)
    b.S("sole", "box", c=[0, -.5 + .012, 0], r=[.7, .5, .3], round=.01, op="sub", k=.01, color="@foot")
    b.horn("rhinophore", [[.38, .13, .035, .016], [.4, .19, .05, .018], [.415, .245, .062, .012], [.42, .27, .066, 0]], "@horn", bone="head", mirror=True, sides=8); b.horn("feeler", [[.46, .05, .03, .012], [.52, .045, .05, .009], [.55, .045, .06, 0]], "@horn", bone="head", mirror=True, sides=6)
    g = b.chain_pt(.72, 0)
    for i in range(9):
        a = i * math.pi * 2 / 9; P = [add(g, ring(.018, a, -.01)), add(g, ring(.045, a, .05)), add(g, ring(.085, a, .1)), add(g, ring(.11, a, .115))]; b.horn(f"gill{i}", [[*p, r] for p, r in zip(P, (.01, .009, .006, 0))], "@horn", bone=names[7], sides=5)
        for j in (1, 2): [b.horn(f"gillet{i}_{j}{'ab'[e > 0]}", [[*P[j], .005], [*add(P[j], mul(ring(1, a + e * 1.0), .032), 1.0), 0]], "@horn", bone=names[7], sides=3) for e in (1, -1)]
    return b


@sp("sea/bristle-worm", "sea/starfish", bed=["mediterranean", "mesoamerica", "northamerica", "africa"])
def bristle_worm():
    b = Bug("bristle-worm", .2, {"body": "#8a3a2a", "seam": "#d8a05a", "under": "#c88a6a", "gill": "#d83a2a", "bristle": "#f0ece2", "head": "#b04a34"}, f"THE BEARDED FIREWORM {DAY}, Hermodice carunculata, a bristle worm, 20 cm, of warm shallow seas: a flat body of a hundred rings, green-brown to red, and from both sides of every ring a tuft of RED GILLS and a PUFF OF WHITE BRISTLES. They are glass-brittle and hollow and break off in the skin, which burns for hours. It grazes coral to the white bone. "
            f"Its cousins the lugworm and the ragworm are every fisherman's bait. Coats: red; green. Written by {BY} on insects/insectlib.py.", coats=[{"name": "red"}, {"name": "red"}, {"name": "green", "body": "#4a6a4a", "seam": "#c8c88a", "head": "#6a7a4a"}], legLen=.03, tris=(12000, 2800), cell=1 / 260, dir="sea")
    R = .032; names = b.chain(wavy(.48, -.48, R * .85, .09, 17, 3.0), 14, wave=("y", 7, .8, -.7), r=R); b.bone("head", "body", [.48, R, 0], {"shape": "sphere", "size": {"r": .03}}, anim={"axis": "y", "deg": 8, "speed": .5, "phase": 0}); b.head_at, b.head_r = [.49, R, 0], .05
    N = 34; b.soft("body", [(0, R * .6, .75), (.06, R, .75), (.5, R * 1.1, .75), (.85, R * .8, .75), (1, R * .25, .75)], "@body", bands=[[i / N + .012, i / N + .018, "@seam"] for i in range(N)], n=60, wet=.5)
    b.ell("caruncle", [.455, .062, b.chain_pt(.03, 0)[2]], [.03, .012, .012], "@gill", k=.004, bone="head"); [b.horn(f"antenna{i}", [[.49, .035, z, .006], [.515, .045, z * 1.6, .004], [.53, .05, z * 2, 0]], "@head", bone="head", mirror=False, sides=5) for i, z in enumerate((-.012, 0, .012))]
    for i in range(N - 1):
        t = (i + .55) / N; bn = names[min(13, int(t * 13 + .5))]; f = 1 - .5 * max(0, t - .6) / .4
        for e in (1, -1):
            p = b.chain_pt(t, 62 * e); d = nrm([0, .55, e]); q = b.chain_pt(t, 90 * e)
            b.horn(f"gill{i}{'ab'[e > 0]}", [[*p, .006], [*add(p, d, .018 * f), .005], [*add(p, nrm([.3, 1, e * .6]), .03 * f), 0]], "@gill", bone=bn, mirror=False, sides=4)
            for j, (dx, dy) in enumerate(((.35, .3), (.1, .55), (-.15, .15), (-.4, .4))): b.horn(f"bristle{i}{'ab'[e > 0]}{j}", [[*q, .0032], [*add(q, nrm([dx, dy, e]), .045 * f), 0]], "@bristle", bone=bn, mirror=False, sides=3)
    return b


@sp("sea/brittle-star", "sea/starfish", bed=["europe", "north", "mediterranean", "northamerica", "japan", "australia", "seasia"])
def brittle_star():
    sh = [ell("disc", [0, .032, 0], [.095, .028, .095], "@disc", k=.01, pat="mottle")]; n = 0; rig = []
    for i in range(5):
        a = i * 2 * math.pi / 5; s = ring(1, a + math.pi / 2); sh += [ell(f"lobe{i}", ring(.07, a + math.pi / 5, .032), [.045, .026, .045], "@disc", k=.015), ell(f"shield{i}", ring(.075, a, .05), [.02, .01, .014], "@band", k=.006, rot=[0, -math.degrees(a), 0])]
        bend = (1, -1, 1, 1, -1)[i] * .07; P = [add(ring(r, a, .02 + .006 * math.sin(r * 14 + i)), mul(s, bend * math.sin((r - .06) * 9.5))) for r in (.06 + .042 * j for j in range(11))]; W = lambda t: .0185 * (1 - t) + .004
        rig.append((f"arm{i}", "body", ring(.07, a, .02), {"axis": "y", "deg": 7, "speed": .5, "phase": -1.3 * i})); sh.append(S("sweep", id=f"arm{i}", pts=[[*p, W(j / 10), .8] for j, p in enumerate(P)], k=.008, color="@arm", bone=f"arm{i}"))
        for j, p in enumerate(polyline(P, 30)[2:]):
            t = (j + 2) / 30; w = W(t)
            if j % 4 < 2: sh.append(dab(f"band{i}_{j}", p, [w * .62, .05, w * 1.6], "@band", kc=.003, rot=[0, -math.degrees(a), 0], bone=f"arm{i}"))
            for e in (1, -1): sh.append(horn(f"spine{n}", [[*add(p, mul(s, e * w * .7)), .0042], [*add(p, add(mul(s, e * (w + .03 * (1 - .6 * t))), [0, .012, 0])), 0]], "@spine", sides=3, bone=f"arm{i}", strand=True)); n += 1
    return made("brittle-star", .2, {"disc": "#7a4a34", "arm": "#b87a50", "band": "#5a3022", "spine": "#e0c09a"}, [{"name": "brown"}, {"name": "violet", "disc": "#5a3a6a", "arm": "#8a6a9a", "band": "#3a2448", "spine": "#d8c0e0"}, {"name": "grey and orange", "disc": "#6a6a64", "arm": "#d8884a", "band": "#6a6a64", "spine": "#f0dcc0"}],
                f"A BRITTLE STAR {DAY}, Ophiothrix fragilis, 20 cm across: a small round BUTTON of a body set off sharply from FIVE LONG, THIN, SPINY ARMS that lash like snakes' tails -- snake stars, the Germans say -- and row it over the bottom far faster than any starfish. Take hold of an arm and it breaks off, and another grows. They lie in beds of thousands, arms lifted to sift the current.",
                sh, [9000, 2400], cell=.0045, rig=rig, flags=still())


# ---- looks ---------------------------------------------------------------------------------------------------------------
def raised(d, dy):
    for s in d["sculpt"]["shape"]:
        for k in ("c", "a", "b"):
            if isinstance(s.get(k), list): s[k][1] += dy
        for p in s.get("pts") or []: p[1] += dy


@row("sea/sea-anemone", "tube anemone", "Cerianthus, 25 cm, no true anemone: it lives in a FELT TUBE of its own making stuck upright in the mud, into which it shoots back at a touch; a double crown, LONG thin banded tentacles outside and a tuft of short ones about the mouth; a tank of them has outlived its keeper's career", 2.0, dict(bed=["mediterranean", "seasia", "japan", "northamerica", "mesoamerica"]), dict(short=False, long=True), foot="#5a4a36", body="#6a563e", disc="#5a3a6a", mouth="#3a2048", lines="#4a3a28", tent="#d8cce0", tip="#8a4aa0", felt="#5e4c38", inner="#a86ac0")
def tube_anemone(d):
    less(d, "pedal", "column", "line", "bead"); raised(d, .055); U = .07
    d["sculpt"]["shape"][:0] = [{"id": "felt", "type": "sweep", "pts": [[0, 0, 0, .026, 1], [.002, .03, .001, .024, 1], [-.001, .065, 0, .026, 1], [0, .09, 0, .031, 1]], "k": .004, "color": "@felt", "pat": "mottle"}] + [{"id": f"feltRing{i}", "type": "ell", "c": [0, .012 + .016 * i, 0], "r": [.029, .0035, .029], "k": .004, "color": "@felt"} for i in range(5)]
    for i in range(16): a = i * math.pi / 8; d["sculpt"]["shape"].append({"id": f"inner{i}", "type": "horn", "bone": "crown", "color": "@inner", "sides": 5, "pts": [[*ring(.009, a, .1), .0012], [*ring(.0125, a, .113), .001], [*ring(.014, a, .124), 0]]})


@row("sea/octopus", "blue-ringed octopus", "Hapalochlaena, 15 cm arms and all, of tide pools from Japan to Tasmania: sand-yellow and meek until it is angered, and then SIXTY RINGS OF ELECTRIC BLUE flash up; its bite is hardly felt and stops the breath within minutes, and there is no antidote", .17, dict(sea=["australia", "seasia", "japan", "oceania"]), body="#cfae5e", dark="#1a0c08", brown="#7a5426", blue="#1a8af0")
def blue_ringed(d):
    def eyelet(id, p, n, r, bone):
        for nm, f, c in (("rim", 1.5, "@brown"), ("ring", 1.2, "@blue"), ("heart", .6, "@brown")): d["sculpt"]["shape"].append({"id": f"{nm}{id}", "type": "sphere", "op": "paint", "c": p, "r": r * f, "k": .0005, "kc": .0008, "color": c, **({"bone": bone} if bone else {})})
    M = d["sculpt"]["mesh"]; d["sculpt"]["mesh"] = {**M, "cell": M["cell"] * .6, "tris": [int(v * 2) for v in M["tris"]]}; m = of(d, "mantle"); i = 0; a = math.radians(-37)
    for u, v, w in ((.1, .95, .35), (.1, .95, -.35), (-.45, .8, .0), (-.4, .55, .7), (-.4, .55, -.7), (.5, .8, .15), (.45, .5, .75), (.45, .5, -.75), (-.8, .3, .4), (-.8, .3, -.4), (0, .3, .95), (0, .3, -.95)):
        l = [q * r for q, r in zip(nrm([u, v, w]), m["r"])]; eyelet(f"M{i}", add(m["c"], [l[0] * math.cos(a) - l[1] * math.sin(a), l[0] * math.sin(a) + l[1] * math.cos(a), l[2]]), None, .0155, "mantle"); i += 1
    for s in [s for s in d["sculpt"]["shape"] if s["id"].startswith("arm") and s["type"] == "tube"]:
        p = s["pts"][len(s["pts"]) // 2]
        if p[3] > .007: eyelet(s["id"], [p[0], p[1] + p[3] * .9, p[2]], None, p[3] * .78, s.get("bone"))


def longer(s, x0, f):
    for p in s["pts"]: p[0] = x0 + (p[0] - x0) * f


@row("sea/squid", "giant squid", "Architeuthis dux, the kraken of the sailors' tales, 12 m with its tentacles: brick-red, a narrow body, a small spade of a fin, EYES AS BIG AS DINNER PLATES and two TENTACLES TWICE AS LONG AS ALL THE REST with toothed clubs; sperm whales come up scarred by its suckers", 11.0, dict(giants=["north", "europe", "japan", "northamerica", "oceania"]), body="#a04a32", back="#7a2e20", pale="#c88068", fin="#a8523a")
def giant_squid(d):
    for side in "LR":
        longer(of(d, "tentacle" + side), .105, 5.6); c = of(d, "club" + side); c["c"][0] = .105 + (c["c"][0] - .105) * 5.1; c["r"] = [v * f for v, f in zip(c["r"], (2.4, 1.7, 1.7))]
        if c.get("frame"): c["frame"] = {**c["frame"], "o": [c["c"][0] - .04, *c["frame"]["o"][1:]]}
    for s in d["sculpt"]["shape"]:
        if s["id"].startswith("arm"): longer(s, .1, 1.5)
    f = of(d, "fin"); xs = [p[0] for p in f["pts"]]; x0 = min(xs)
    for p in f["pts"]: p[2] *= .72; p[0] = x0 + (p[0] - x0) * .7
    e = of(d, "eyebulge"); e["r"] = [v * 1.25 for v in e["r"]]
    if d["sculpt"].get("eyes"): d["sculpt"]["eyes"]["r"] *= 1.45


@row("sea/squid", "belemnite", "Belemnitella and its kin, 45 cm, squid of the seas of the ammonites: TEN ARMS ALL ALIKE, set with little hooks, no long tentacles, and inside the tail a POINTED STONE BULLET that country folk pick up as thunderbolts and devil's fingers", 1.0, dict(sea=["deep"]), body="#a87a5a", back="#6a4430", pale="#e0ccb4", fin="#b88a6a", hook="#1e1612")
def belemnite(d):
    less(d, "tentacle", "club"); f = of(d, "fin")
    for p in f["pts"]: p[2] *= .8
    tail = min(s["c"][0] - s["r"][0] for s in d["sculpt"]["shape"] if s["id"].startswith("mantle"))
    d["sculpt"]["shape"].append({"id": "guard", "type": "horn", "color": "@back", "sides": 10, "pts": [[tail + .06, 0, 0, .012], [tail, 0, 0, .0085], [tail - .03, 0, 0, .005], [tail - .045, 0, 0, 0]]})
    for s in [s for s in d["sculpt"]["shape"] if s["id"].startswith("arm")]:
        for j, p in enumerate(s["pts"][1:-1]):
            for e in (1, -1): d["sculpt"]["shape"].append({"id": f"hook{s['id']}_{j}{'ab'[e > 0]}", "type": "horn", "bone": s.get("bone"), "color": "@hook", "sides": 4, "pts": [[p[0], p[1], p[2] + e * p[3] * .8, .0014], [p[0] - .002, p[1], p[2] + e * (p[3] + .003), .001], [p[0] - .006, p[1], p[2] + e * (p[3] + .004), 0]]})


if __name__ == "__main__": main()
