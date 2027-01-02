"""The armoured and plated plant eaters kept as rows (rowlib.py): nodosaurs (no club, a narrow head, shoulder spikes), ankylosaurs, stegosaurs."""
from rowlib import *

D = "dinosaurs/"
K, S, N = (D + n for n in ("ankylosaurus", "stegosaurus", "kentrosaurus"))


def pal(body, back, belly, scute, horn, **o): return {"body": body, "head": body, "neck": body, "leg": body, "back": back, "belly": belly, "scute": scute, "keel": back, "horn": horn, **o}


def side(id, x, long, r=.11, up=-.1, fwd=-.1, z=None, y=1.0, color="@horn", bone="body", **o):
    """a spike standing out of the flank at x; `up`, `fwd`: where its tip goes, shares of its length"""
    z = z if z is not None else 1.02 * math.sqrt(max(0, 1 - ((x + .2) / 1.7) ** 2)) - .08
    return horn(id, [x, y, z - r], [x + fwd * long * .4, y + up * long * .3, z + long * .55], [x + fwd * long, y + up * long, z + long], r, color, bone, **o)


def flank(xs, longs, **o): return [side(f"side{i}", x, l, **o) for i, (x, l) in enumerate(zip(xs, longs))]


BARE = [{"id": "tail", "pts": [[-1.5, 1.15, 0, .38], [-2.3, 1.06, 0, .28], [-3.2, .95, 0, .17], [-4.1, .84, 0, .09], [-4.95, .76, 0, .025]]}]   # (a tail to a tip)
def tailblades(n, x0, x1, long, r=.1, up=.0, color="@scute"):
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(n - 1, 1); g = 1 - .55 * i / max(n - 1, 1); z = .34 - .26 * (x0 - x) / 2.6; y = 1.12 - .1 * (x0 - x)
        out.append(horn(f"tailBlade{i}", [x, y, z - .08], [x - .06, y + up * long * g * .5, z + long * g * .6], [x - .2, y + up * long * g, z + long * g], r * g, color, "tail", aspect=.5))
    return out
CLUB, FLANK, TSP = "club clubTip ", r"spike\d ", r"tailSpike\d "
NARROW = {"on": "^head/", "at": [2.1, 1.0, 0], "by": [1.12, 1.0, .68]}   # (a nodosaur's pear-shaped head)
SMALLHORN = "squamosal quadratojugal "

row(K, "borealopelta", "Borealopelta markmitchelli, Early Cretaceous (110 Ma) of Alberta: 5.5 m; the best preserved armoured dinosaur, found in an oil sands mine lying on its back with skin, scales and its last meal of ferns -- reddish brown above, pale below, rows of small plates across the back, and a pair of half-metre spikes over the shoulders.", .71,
    build=[NARROW], colors=pal("#8a4f3a", "#6b3626", "#d8b48c", "#a86e50", "#d2bc94"), drop=CLUB + SMALLHORN + FLANK + TSP,
    shapes=[BARE, horn("shoulder", [1.12, 1.12, .5], [1.08, 1.2, 1.1], [.62, 1.14, 1.55], .15, "@horn", "body", n=8), flank([.72, .3, -.1, -.5, -.9, -1.25], [.24] * 6, r=.09), tailblades(6, -1.8, -4.2, .22)])
row(K, "nodosaurus", "Nodosaurus textilis, mid Cretaceous (100 Ma) of Wyoming: 5 m; the back set with bands of bony knobs close as a weave, broad and narrow ones in turn, no spikes and no club; a small narrow head.", .645,
    build=[NARROW], colors=pal("#756c4c", "#565038", "#c0b48a", "#8c8260", "#b0a27a"), drop=CLUB + SMALLHORN + FLANK + TSP, shapes=[BARE, tailblades(7, -1.7, -4.4, .1, .09)])
row(K, "edmontonia", "Edmontonia longiceps and rugosidens, Late Cretaceous (76-69 Ma) of Alberta: 6.6 m; from each shoulder two big spikes point forward and out, the second forked at its tip, to lean into a rival or a tyrannosaur; three half-rings of plates on the neck, no tail club.", .85,
    build=[NARROW], colors=pal("#6e6450", "#4a4438", "#bcae8a", "#948666", "#cbb88e"), drop=CLUB + SMALLHORN + FLANK + TSP,
    shapes=[BARE, horn("shoulder0", [1.2, 1.0, .5], [1.3, .96, 1.05], [1.95, .92, 1.25], .17, "@horn", "body", n=8), horn("shoulder1", [.82, .96, .66], [.9, .9, 1.3], [1.5, .84, 1.6], .16, "@horn", "body", n=8), horn("shoulderFork", [.98, .9, 1.18], [1.0, .88, 1.4], [.94, .86, 1.66], .08, "@horn", "body"),
            flank([.35, -.1, -.55, -1.0], [.34, .28, .24, .2]), tailblades(6, -1.8, -4.2, .2)])
row(K, "sauropelta", "Sauropelta edwardsorum, Early Cretaceous (115-108 Ma) of Wyoming and Montana: 5.5 m, half of it tail; pairs of great spines stand out from the sides of the neck, each longer than the one before, up to the shoulder; the back a pavement of small knobs.", .68,
    build=[NARROW, {"x": [[-4.9, -5.3], [-1.5, -1.5]]}], colors=pal("#7c7452", "#5c573c", "#c9bb90", "#9a8d66", "#d8c69a"), drop=CLUB + SMALLHORN + FLANK + TSP,
    shapes=[{"id": "tail", "pts": [[-1.5, 1.15, 0, .38], [-2.5, 1.06, 0, .27], [-3.5, .95, 0, .16], [-4.5, .84, 0, .08], [-5.4, .76, 0, .025]]},
            [horn(f"neckSpine{i}", [1.95 - .28 * i, 1.08, .2 + .06 * i], [1.9 - .28 * i, 1.36 + .02 * i, .5 + .1 * i], [1.62 - .32 * i, 1.5 + .08 * i, .66 + .16 * i], .085 + .015 * i, "@horn", "neck" if i < 2 else "body") for i in range(4)],
            horn("shoulder", [1.0, 1.0, .6], [.95, 1.0, 1.15], [.55, .98, 1.5], .14, "@horn", "body"), flank([.45, .05, -.35, -.75, -1.15], [.38, .32, .28, .24, .2]), tailblades(9, -1.7, -4.8, .2)])
row(K, "gastonia", "Gastonia burgei, Early Cretaceous (139-125 Ma) of Utah: 4.6 m; long curved spikes along shoulders and flanks, flat triangular blades down both sides of the tail like shears, and over the hips one solid shield of fused knobs.", .59,
    build=[NARROW], colors=pal("#8a7350", "#5e4c34", "#d0bc90", "#a8895c", "#e0cda0"), drop=CLUB + SMALLHORN + FLANK + TSP + r"scute[56]_\d scuteM[56] band[56]",
    shapes=[BARE, ell("shield", [-1.05, 1.2, 0], [.62, .36, .84], "@scute", .05, bone="body", pat="scales"), [side(f"back{i}", x, .6 - .1 * i, .13, 1.1, -.6, .42, 1.3) for i, x in enumerate((1.05, .6, .15))], flank([1.05, .6, .15, -.3, -.75], [.8, .72, .6, .48, .36], r=.14), tailblades(8, -1.7, -4.4, .36, .15)])
row(K, "polacanthus", "Polacanthus foxii, Early Cretaceous (130-125 Ma) of the Isle of Wight: 5 m; two rows of tall spikes along the front half of the back, a single sheet of fused armour over the hips, small upright plates along the tail.", .645,
    build=[NARROW], colors=pal("#67705a", "#454c3c", "#bcbc98", "#8a9070", "#c8bd94"), drop=CLUB + SMALLHORN + FLANK + TSP + r"scute[456]_\d scuteM[3456] band[456] scute[0123]_0",
    shapes=[BARE, ell("shield", [-.95, 1.2, 0], [.75, .38, .86], "@scute", .05, bone="body", pat="scales"), [horn(f"back{i}", [x, top("ankylosaurus", x) - .12, .2], [x, top("ankylosaurus", x) + .34, .3], [x - .18, top("ankylosaurus", x) + .62 - .06 * i, .36], .13, "@horn", "neck" if x > 1.4 else "body") for i, x in enumerate((1.6, 1.2, .8, .4, 0))],
            flank([.95, .5, .05, -.4], [.4, .36, .3, .24]), [horn(f"tailPlate{i}", [-1.9 - .42 * i, 1.24 - .08 * i, .08], [-1.95 - .42 * i, 1.5 - .1 * i, .12], [-2.1 - .42 * i, 1.62 - .12 * i, .14], .13 - .015 * i, "@scute", "tail", aspect=.6) for i in range(6)]])

row(K, "euoplocephalus", "Euoplocephalus tutus, Late Cretaceous (76-75 Ma) of Alberta: 5.5 m; a rounded club, a broad blunt head, two half-rings of plates round the neck and even the eyelids of bone -- shutters that dropped over the eyes.", .71,
    colors=pal("#6c6a4c", "#4a4a36", "#c2b88c", "#9c9468", "#c4b488"), drop=TSP + r"spike[2345]",
    shapes=[[tube(f"neckRing{i}", [[x, 1.06, -.42, .07], [x, 1.3, -.24, .08], [x, 1.36 - .05 * i, 0, .08], [x, 1.3, .24, .08], [x, 1.06, .42, .07]], "@keel", .03, "neck") for i, x in enumerate((1.5, 1.85))], flank([.1, -.35, -.8], [.24, .22, .2])])
row(K, "zuul", "Zuul crurivastator, Late Cretaceous (75 Ma) of Montana: 6 m; named the destroyer of shins -- a tail three metres long, stiff as an axe handle, edged with rows of flat sharp spikes up to the club; four horns at the back of a flat square head.", .74,
    build=[{"x": [[-4.8, -5.2], [-1.5, -1.5]]}], colors=pal("#7a5c44", "#50392a", "#ccb088", "#a87c54", "#dcc69a"), drop=TSP,
    shapes=[[horn(f"tailSpike{i}", [-2.0 - .38 * i, 1.03 - .045 * i, .24 - .03 * i], [-2.05 - .38 * i, 1.0 - .045 * i, .5 - .03 * i], [-2.3 - .38 * i, .98 - .045 * i, .74 - .035 * i], .12, "@horn", "tail", aspect=.45) for i in range(6)], horn("hornBack", [2.14, 1.06, .28], [2.0, 1.16, .52], [1.78, 1.24, .6], .11), horn("hornCheek", [2.22, .9, .32], [2.12, .72, .5], [1.96, .62, .58], .1)])
row(K, "pinacosaurus", "Pinacosaurus grangeri, Late Cretaceous (80-75 Ma) of the Gobi: 5 m, lightly built for its kind, with a small club and a row of extra holes in each side of the nose; young ones were buried together by a sandstorm, still lying side by side.", .645,
    build=[wide(.84), {"on": "^tail/club", "at": [-4.3, .87, 0], "by": [.75, .8, .75]}], colors=pal("#a08458", "#75603e", "#dfcda0", "#b89c6c", "#e2d2a8"), drop="",
    shapes=[[paint(f"noseHole{i}", [2.79 - .05 * i, .99 + .02 * i, .13 + .05 * i], [.03, .028, .03], "#2e2418", mirror=True, kc=.008) for i in range(3)]])
row(K, "saichania", "Saichania chulsanensis, Late Cretaceous (72 Ma) of Mongolia: 5.2 m, its name 'the beautiful one' -- a head paved with bulging knobs, rows of stout spikes along the sides, and armour even on the belly.", .67,
    colors=pal("#8c5e40", "#5c3e2a", "#d2ac80", "#b88454", "#e6cc98"), drop=FLANK + TSP + "brow",
    shapes=[[ell(f"tile{i}", [x, y, z], [.085, .05, .085], "@scute", .02, mirror=z > 0) for i, (x, y, z) in enumerate([(2.2, 1.14, 0), (2.38, 1.15, 0), (2.56, 1.11, 0), (2.29, 1.14, .16), (2.47, 1.12, .17), (2.22, 1.12, .31), (2.4, 1.1, .32), (2.66, 1.05, .1), (2.6, 1.05, .25)])], flank([1.0, .6, .2, -.2, -.6, -1.0, -1.32], [.5, .55, .55, .5, .44, .36, .28], r=.13), tailblades(5, -1.8, -3.6, .26, .11)])
row(K, "tarchia", "Tarchia kielanae, Late Cretaceous (70 Ma) of Mongolia: 6 m, one of the last in Asia; a big head with a swollen brow, large horns behind and below the eyes, the biggest braincase among its kin -- its name means brainy --, a heavy club.", .78,
    build=[{"on": "^head/", "at": [2.1, 1.0, 0], "by": [1.14, 1.25, 1.1]}, {"on": "^tail/club", "at": [-4.3, .87, 0], "by": [1.15, 1.2, 1.2]}], colors=pal("#747264", "#4e4d44", "#c4beA4".lower(), "#98927c", "#d4c8a8"), drop="squamosal quadratojugal",
    shapes=[horn("hornBack", [2.16, 1.08, .3], [2.02, 1.2, .56], [1.86, 1.28, .68], .14), horn("hornCheek", [2.24, .86, .36], [2.14, .68, .56], [2.02, .56, .66], .13)])
row(K, "minmi", "Minmi paravertebra, Early Cretaceous (119-113 Ma) of Queensland: 3 m, a small long-legged armoured dinosaur, quicker than its kin; only small knobs on back and belly, a pair of low blades at the hips, no club.", .385,
    build=[NARROW, {"y": [[0, 0], [.6, .92]]}, wide(.72)], colors=pal("#7e6e48", "#564a30", "#cebd90", "#988458", "#bca87a"), drop=CLUB + SMALLHORN + FLANK + TSP + r"scuteM\d collar.*",
    shapes=[{"id": "tail", "pts": [[-1.5, 1.47, 0, .36], [-2.3, 1.38, 0, .26], [-3.2, 1.25, 0, .16], [-4.1, 1.12, 0, .08], [-4.95, 1.02, 0, .025]]}, [horn(f"hip{i}", [x, 1.52, .5], [x - .05, 1.72, .66], [x - .3, 1.84, .76], .12, "@scute", "body", aspect=.5) for i, x in enumerate((-.9, -1.25))],
            [horn(f"tailPlate{i}", [-1.9 - .45 * i, 1.55 - .09 * i, .1], [-2 - .45 * i, 1.74 - .1 * i, .16], [-2.2 - .45 * i, 1.8 - .12 * i, .2], .09, "@scute", "tail", aspect=.6) for i in range(5)]])
row(K, "scelidosaurus", "Scelidosaurus harrisonii, Early Jurassic (196-183 Ma) of Dorset: 4 m, the first dinosaur known from a whole skeleton (1858) and near the root of all armoured ones -- a small head, hind legs longer than the fore, long rows of low oval plates, and behind each ear a cluster of three points.", .5,
    build=[{"on": "^head/", "at": [2.05, 1.0, 0], "by": [.95, .88, .5]}, {"y": [[0, 0], [.6, .85]]}, wide(.6)], colors=pal("#5f6e4e", "#425038", "#c4c094", "#838c62", "#a89c74"), drop=CLUB + SMALLHORN + FLANK + TSP + "skirt carapace collar.*",
    shapes=[{"id": "tail", "pts": [[-1.5, 1.38, 0, .36], [-2.4, 1.33, 0, .26], [-3.4, 1.22, 0, .16], [-4.4, 1.08, 0, .08], [-5.3, .98, 0, .025]]}, [horn(f"ear{i}", [2.1, 1.2 + .05 * i, .08 + .02 * i], [2.05, 1.28 + .06 * i, .16], [1.96, 1.31 + .07 * i, .2 - .04 * i], .035, "@horn") for i in range(3)],
            [horn(f"tailPlate{i}", [-1.8 - .34 * i, 1.58 - .05 * i, .06], [-1.85 - .34 * i, 1.72 - .06 * i, .08], [-1.95 - .34 * i, 1.76 - .07 * i, .09], .08 - .005 * i, "@scute", "tail", aspect=.6) for i in range(8)], [horn(f"neckPlate{i}", [1.9 - .22 * i, 1.4 + .03 * i, .08], [1.88 - .22 * i, 1.56 + .03 * i, .11], [1.82 - .22 * i, 1.6 + .03 * i, .12], .08, "@scute", "neck", aspect=.6) for i in range(3)]])


# ---- the plates -----------------------------------------------------------------------------------------------------------
LEAF = [(-.5, .1), (-.56, .4), (-.36, .78), (.02, 1), (.3, .74), (.5, .36), (.5, .08)]            # (a plate's outline: along, up, shares of its length and height; its tip leaning back)
LOW = [(-.5, .15), (-.56, .55), (-.4, .88), (-.1, 1), (.25, .95), (.48, .62), (.5, .12)]
BOX = [(-.5, .1), (-.54, .7), (-.44, .97), (-.1, 1), (.25, .98), (.46, .86), (.5, .1)]


def bone_at(path, x):   # the bone the base's own plate or spike nearest to x rides
    L = [(s.get("root") or s.get("pts"), s["bone"]) for i, s in base(path).items() if i.startswith(("plate", "spike")) and ("root" in s or "pts" in s)]
    return min(L, key=lambda q: abs(q[0][len(q[0]) // 2 if len(q[0][0]) == 3 else 0][0] - x))[1]


def plates(path, rows, form=LEAF, z=.055, pairs=True, color="@plate", tip="@plateRim"):
    """plates along the back, `rows` [(x, length, height)]: in pairs, or one left, one right"""
    nm = path.split("/")[1]; out = []
    for i, (x, l, h) in enumerate(rows):
        s = 1 if pairs or i % 2 else -1; zs = lambda up: s * (z + .16 * up * h)
        y = lambda dx: top(nm, x + dx)
        o = {"id": f"leaf{i}", "type": "fin", "bone": bone_at(path, x), "color": color, "tip": tip, "tipAt": .45, "pat": "finrays", "thick": .04 * (h ** .5) + .008, "slope": .35, "across": 4, "corners": [3] if form is LEAF else [],
             "root": [[x + l * u, y(l * u) - .07, zs(0)] for u in (-.5, -.25, 0, .25, .5)], "edge": [[x + l * u, y(l * u * .8) * (1 - v) + y(0) * v + h * v, zs(v)] for u, v in form]}
        out.append({**o, "mirror": True} if pairs else o)
    return out


def spines(path, rows, r=.06, out=.7, color="@spike"):
    """pairs of spikes along the tail, `rows` [(x, length)], leaning back and `out`"""
    nm = path.split("/")[1]
    return [horn(f"thorn{i}", [x, top(nm, x) - r, .04], [x - l * .2, top(nm, x) + l * .5, .06 + l * out * .4], [x - l * .62, top(nm, x) + l * .72, .06 + l * out], r, color, bone_at(path, x)) for i, (x, l) in enumerate(rows)]


def hump(xs, peak, long, high, end=.3, w=1.0):   # lengths and heights swelling to the middle
    a, b = xs[0], xs[-1]; f = lambda x: end + (1 - end) * math.exp(-((x - peak) / (abs(b - a) * .28 * w)) ** 2); return [(x, long * (.45 + .55 * f(x)), high * f(x)) for x in xs]


def line(a, b, n): return [a + (b - a) * i / (n - 1) for i in range(n)]
KSP, KPL, SPL = r"plateSpike\d spike\d shoulderSpike ", r"plate\d+ ", r"plate\d+ "

row(N, "huayangosaurus", "Huayangosaurus taibaii, Middle Jurassic (165 Ma) of Sichuan: 4.5 m, the oldest well-known plated dinosaur -- front legs nearly as long as the hind, a deeper, shorter snout with teeth to the very front, narrow pointed plates in pairs, a spine over each shoulder and two pairs of tail spikes.", .97,
    build=[{"on": "^head/", "at": [1.36, .82, 0], "by": [.92, 1.3, 1.25]}], colors={"body": "#7e7a4a", "leg": "#6c6840", "back": "#565230", "plate": "#a06a34", "plateRim": "#d8a050", "spike": "#d8c898", "spikeBase": "#a89468"}, drop=KSP + KPL,
    shapes=[plates(N, hump(line(1.22, -1.9, 15), -.5, .2, .34, .35)), spines(N, [(-2.15, .42), (-2.4, .36)], .04), horn("shoulderSpine", [.62, 1.1, .26], [.6, 1.36, .46], [.3, 1.56, .62], .07, "@spike", "legFLu")])
row(N, "tuojiangosaurus", "Tuojiangosaurus multispinus, Late Jurassic (157-154 Ma) of Sichuan: 7 m, China's Stegosaurus -- seventeen pairs of narrow pointed plates, tallest over the hips like spearheads, and two pairs of outward spikes at the tail's end.", 1.5,
    colors={"body": "#6a5e4c", "leg": "#584e40", "back": "#463c30", "plate": "#7a4a38", "plateRim": "#b88058", "spike": "#d4c49c", "spikeBase": "#9a8a68"}, drop=KSP + KPL,
    shapes=[plates(N, hump(line(1.24, -2.05, 17), -.55, .21, .56, .22, .9)), spines(N, [(-2.2, .5), (-2.42, .44)], .042, .9)])
NECKLINE = [[.74, .98, 0, .25], [1.06, 1.0, 0, .19], [1.42, 1.12, 0, .14], [1.76, 1.25, 0, .105], [2.02, 1.34, 0, .08]]
row(N, "miragaia", "Miragaia longicollum, Late Jurassic (150 Ma) of Portugal: 6 m; a plated dinosaur with the neck of a sauropod -- seventeen neck bones, more than most long-necks have --, small paired plates along it, and long spines on the tail.", 1.13,
    build=[{"on": "^head/", "x": [[0, .66]], "y": [[0, .53]]}], colors={"body": "#5e6e50", "leg": "#4e5c44", "back": "#3c4836", "plate": "#4e6a78", "plateRim": "#a8c0b0", "spike": "#cfc4a0", "spikeBase": "#8a8468"}, drop=r"plateSpike\d spike[23456] shoulderSpike plate[012]",
    shapes=[{"id": "neck", "pts": NECKLINE}, {"id": "throat", "c": [1.3, .96, 0], "r": [.42, .09, .11], "rot": [0, 0, 18]},
            [{"id": f"neckLeaf{i}", "type": "fin", "mirror": True, "bone": "neck", "color": "@plate", "tip": "@plateRim", "tipAt": .45, "thick": .018, "slope": .35, "root": [[x - .07, y - .05, .035], [x, y - .03, .035], [x + .07, y - .01, .035]], "edge": [[x - .1, y + .04, .05], [x - .07, y + .13, .065], [x + .02, y + .1, .06], [x + .08, y + .02, .045]]}
             for i, (x, y) in enumerate((mix(NECKLINE[j], NECKLINE[j + 1], u)[0] - .04, mix(NECKLINE[j], NECKLINE[j + 1], u)[1] + .9 * (NECKLINE[j][3] + (NECKLINE[j + 1][3] - NECKLINE[j][3]) * u)) for j, u in ((1, .0), (1, .5), (2, 0), (2, .5), (3, 0), (3, .6)))],
            [{**p, "id": f"small{i}"} for i, p in enumerate(plates(N, [(x, .2, .2) for x in line(.05, -1.5, 7)], LEAF))]])
row(N, "dacentrurus", "Dacentrurus armatus, Late Jurassic (154-150 Ma) of England, France, Spain and Portugal: 8 m, among the biggest of its kind and the first ever described (1875) -- broad in the belly, small plates on the neck, and from the back to the tail's tip eight pairs of sharp-edged spikes half a metre long.", 1.72,
    build=[wide(1.25)], colors={"body": "#75583e", "leg": "#604832", "back": "#4c3626", "plate": "#a87a44", "plateRim": "#d4b070", "spike": "#e0d0a4", "spikeBase": "#9c8258"}, drop=KSP + KPL,
    shapes=[plates(N, [(x, .15, .13 + .02 * i) for i, x in enumerate(line(1.22, .2, 6))], LEAF), spines(N, [(x, .44 + .02 * i) for i, x in enumerate(line(-.25, -2.35, 8))], .058, .75), horn("shoulderSpike", [.59, 1.04, .36], [.3, 1.14, .62], [0, 1.15, .84], .07, "@spike", "legFLu")])
row(S, "hesperosaurus", "Hesperosaurus mjosi, Late Jurassic (156 Ma) of Wyoming: 6.5 m, Stegosaurus' older cousin -- its plates are longer than they are tall, low and rounded like half-moons, the skull short and deep; one was found with the horn sheath of a plate still on it.", .9,
    build=[{"on": "^head/", "at": [2.1, 1.27, 0], "by": [.9, 1.2, 1.2]}], colors={"body": "#806a44", "leg": "#6c5838", "back": "#55432b", "plate": "#556a3c", "plateRim": "#b8bc68", "belly": "#d0bf90"}, drop=SPL,
    shapes=[plates(S, hump(line(1.9, -3.1, 13), -.5, .78, .46, .35), LOW, .06, False)])
row(S, "wuerhosaurus", "Wuerhosaurus homheni, Early Cretaceous (130 Ma) of Xinjiang and Mongolia: 6.5 m, one of the last plated dinosaurs -- long, low, almost rectangular plates, a wide round body close to the ground, short front legs to browse low plants.", .9,
    build=[{"y": [[0, 0], [.9, .7]]}, wide(1.15)], colors={"body": "#5c6660", "leg": "#4c5650", "back": "#3a4440", "plate": "#8a5a3c", "plateRim": "#c89a64", "belly": "#bcbca0"}, drop=SPL,
    shapes=[[{**p, "root": [[a, b - .2, c] for a, b, c in p["root"]], "edge": [[a, b - .2, c] for a, b, c in p["edge"]]} for p in plates(S, hump(line(1.75, -3.0, 11), -.5, .74, .36, .5), BOX, .06, False)]])

if __name__ == "__main__": save()
