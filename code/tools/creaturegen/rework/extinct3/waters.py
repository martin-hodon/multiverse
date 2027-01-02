# waters.py (2027-01-01) [archelon titanoboa tiktaalik arthropleura]: four extinct animals of sea, swamp and shallows, three from their
# nearest kin's sculpt and rig (living5/l5lib.py), the great millipede on rework/insects/insectlib.py
#   python3 rework/extinct3/waters.py [names]
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", d) for d in ("insects", "living5")]
import insectlib
from l5lib import *
BY = "code/tools/creaturegen/rework/extinct3/" + os.path.basename(sys.argv[0])


def sized(d, f):
    """resized(), and the coat's marks with it: a dabs shape's axis, places and sizes"""
    for s in shapes(d):
        if s.get("type") != "dabs": continue
        s["axis"] = [[v * f for v in p] for p in s["axis"]]; s["reach"] = s.get("reach", .5) * f
        if isinstance(s.get("depth"), list): s["depth"][1] *= f
        for m in s["marks"]:
            if isinstance(m, list): m[0] *= f; m[2] *= f; m[3] *= f
            o = m[6] if isinstance(m, list) and len(m) > 6 else m if isinstance(m, dict) else {}
            for k in ("kc", "r", "w", "la", "lr"):
                if isinstance(o.get(k), (int, float)): o[k] *= f
            if "o" in o: o["o"] = [v * f for v in o["o"]]
            if "ring" in o: o["ring"] = [v * f for v in o["ring"]]
            if "stroke" in o: o["stroke"] = [[p[0] * f, *p[1:]] for p in o["stroke"]]
            if "rays" in o: o["rays"] = [[[v * f for v in a], b] for a, b in o["rays"]]
    return resized(d, f)


@sp("sea/archelon", "sea/leatherback-turtle")
def archelon():
    d = base("sea/leatherback-turtle"); d["flags"]["shy"] = 2
    drop(d, "^shell", "^ridge", "^n?fleck", "^cusp$", "^crownSpot$", r"^ms\d", "^plastronRim$")
    # a broad round back, blunt before and behind, one row of bosses down the middle
    Y = .17; E = [(.3, .56, .25, .58), (-.05, .78, .29, .7), (-.42, .6, .25, .62), (-.74, .36, .17, .4)]
    d["sculpt"]["shape"][:0] = [{"id": f"shell{i}", "type": "ell", "color": "@shell", "k": .06, "c": [x, Y, 0], "r": [rx, ry, rz]} for i, (x, rx, ry, rz) in enumerate(E)]
    top = lambda x, z: Y + max([ry * math.sqrt(q) for X, rx, ry, rz in E if (q := 1 - ((x - X) / rx) ** 2 - (z / rz) ** 2) > 0] or [0])
    half = lambda x: max([rz * math.sqrt(q) for X, rx, _, rz in E if (q := 1 - ((x - X) / rx) ** 2) > 0] or [0])
    for i in range(11): x = .6 - .145 * i; add(d, {"id": f"boss{i}", "type": "ell", "color": "@ridge", "k": .03, "c": [x, top(x, 0), 0], "r": [.075, .03, .035]})
    # the ribs, standing through the leather like the spokes of a boat: the shell beneath was all gaps
    for i, x in enumerate((.56, .4, .22, .04, -.14, -.32, -.5, -.67)):
        pts = []
        for j in range(9): u = .08 + .84 * j / 8; X = x + (x + .05) * .28 * u; z = half(X) * u; pts.append([X, top(X, z) + .004, z, .017 - .006 * u])
        add(d, {"id": f"rib{i}", "type": "tube", "color": "@ridge", "k": .03, "kc": .015, "pts": pts, "mirror": True})
    add(d, {"id": "rim", "type": "tube", "color": "@ridge", "k": .03, "kc": .02, "mirror": True, "pts": [[x, Y + .01, max(.0, half(x) - .012), .024] for x in [.84 - .0965 * i for i in range(20)]]})
    over(d, "plastron", c=[0, -.0228, 0], r=[1.2, .1617, .8]); add(d, {"id": "plastronRim", "type": "ell", "color": "@plastron", "k": .008, "kc": .005, "c": [-.05, .15, 0], "r": [.84, .022, .62]})
    map_shape(shape(d, "flipper"), lambda p: [p[0] + .03, p[1], p[2] + .07]); map_shape(shape(d, "hindFlipper"), lambda p: [-.44 + (p[0] + .44) * 1.15, p[1], .32 + (p[2] - .32) * 1.3])
    # the head long and narrow, a third longer than the leatherback's, the beak a raptor's hook
    o = [.86, .36, 0]; q = lambda p: [o[0] + (p[0] - o[0]) * 1.42, o[1] + (p[1] - o[1]) * 1.18, p[2] * 1.12]
    for s in shapes(d):
        if s.get("bone") == "head": map_shape(s, q, 1.15, [1.4, 1.18, 1.12])
    for k in ("at", "from"): d["sculpt"]["eyes"][k] = q(d["sculpt"]["eyes"][k])
    drop(d, "^beak$"); H = lambda x, y, r, a=1.15: [*q([x, y, 0]), r, a]
    add(d, {"id": "hook", "type": "horn", "bone": "head", "color": "@horn", "pts": [H(1.14, .362, .05), H(1.185, .345, .05), H(1.215, .315, .036), H(1.222, .285, .019), H(1.212, .25, 0)]})
    add(d, {"id": "lowHook", "type": "horn", "bone": "head", "color": "@horn", "pts": [H(1.08, .285, .036, .7), H(1.13, .286, .03, .7), H(1.165, .3, 0)]})
    for id, c, r, col in (("bridge", (1.06, .375), [.17, .085, .085], "@skin"), ("bill", (1.15, .35), [.1, .06, .062], "@horn"), ("lowBill", (1.085, .288), [.1, .034, .058], "@horn")):
        add(d, {"id": id, "type": "ell", "bone": "head", "c": q([*c, 0]), "r": r, "k": .03, "kc": .02, "color": col, "wet": .2})
    recolor(d, shell="#4a4a42", ridge="#5c5a4e", skin="#454a48", plastron="#c4b89c", chin="#6a6e68", beak="#22211c", horn="#8a7c5c", eye="#4a3a20", spot=None, pink=None)
    d["coats"] = [{"name": "grey-olive"}, {"name": "grey-olive"}, {"name": "slate blue", "shell": "#36424c", "ridge": "#485662", "skin": "#34404a", "chin": "#5a666e"}, {"name": "brown", "shell": "#5a4634", "ridge": "#705842", "skin": "#4e4032", "chin": "#78654e"}]
    d["_about"] = ("ARCHELON ISCHYROS (2027-01-01, " + BY + ") -- EXTINCT: the largest turtle that ever lived, of the shallow sea that lay over the middle of North America in the Late Cretaceous, some 75 million years ago; found in South Dakota. 4.6 m from beak to tail, 4 m and more across the flippers, 2 to 3 t. Its shell was a RAFT OF OPEN RIBS under thick leather, here showing through it, with a low row of "
                   "bosses down the middle; the head a metre long, narrow, ending in a great HOOKED BEAK like an eagle's, that broke squid and ammonites. It could not draw in head or limbs; the finest skeleton lacks a hind flipper, bitten off young. From the leatherback, its nearest living kin. Coats: grey-olive, slate blue, brown.")
    return resized(d, 1.82)


@sp("others/titanoboa", "others/anaconda")
def titanoboa():
    d = base("others/anaconda"); d["flags"]["shy"] = 0
    # the same slow water snake, deeper in the head: heavy temples and a broad blunt snout
    for s in shapes(d):
        if s.get("bone") == "head" and s["id"] not in ("tongueS", "forkL", "forkR") and isinstance(s.get("r"), list): s["r"] = [s["r"][0], s["r"][1] * 1.18, s["r"][2] * 1.12]
    grow(d, "snout", 1.08, 1.1, 1.1); d["sculpt"]["mesh"]["tris"] = [14000, 3400]
    recolor(d, body="#5c4a32", head="#4c3c28", belly="#c2a878", chin="#ccb68a", mark="#1c140c", ocel="#8a6c40", stripe="#2a1e12", eye="#a87e34")
    d["coats"] = [{"name": "brown"}, {"name": "brown"}, {"name": "olive", "body": "#4c5030", "head": "#3e4226", "belly": "#b8b07c", "ocel": "#7e7a40"}, {"name": "near black", "body": "#322a22", "head": "#2a231c", "belly": "#94805e", "ocel": "#5e4c34"}]
    d["_about"] = ("TITANOBOA CERREJONENSIS (2027-01-01, " + BY + ") -- EXTINCT: the largest snake known, 13 m long, 60 cm through at its thickest and over a tonne; Paleocene, some 58 million years ago, soon after the dinosaurs were gone; out of the Cerrejon coal mine in Colombia, then a hot wet river forest. From the green anaconda, its build and way of life, at 2.6: a boa that lay in the water with eyes and nostrils "
                   "above it. Its teeth say it ate mostly FISH, lungfish as long as a man; a land as warm as 30 degrees the year round let a cold-blooded thing grow so. Dark brown with black blotches (a guess). Coats: brown, olive, near black.")
    return sized(d, 2.6)


@sp("others/tiktaalik", "others/axolotl")
def tiktaalik():
    d = base("others/axolotl"); d["params"] = {"wild": True}; d["flags"].update(shy=4, legLen=.12)
    drop(d, "^gill", "^fringe", "^toe", "^finger", "^sole$", "^palm", "^costal", "^dorsal$", "^cutChin$", "^headM$", "^snout$", "^crown$", "^chin$", "^mouth$", "^naris$")
    for id in ("trunkF", "trunkM", "trunkR", "belly", "neck", "throat", "pelvis"): grow(d, id, 1, 1.12 if id != "belly" else 1, 1.22); over(d, id, pat="scales", wet=.12)
    grow(d, "neck", 1, .92, .95)                           # (a neck at last: no gill cover ties the head to the shoulders)
    s = shape(d, "tail"); s["pts"] = [[*p[:3], p[3] * 1.15, min(p[4], 1.2 + 1.5 * math.sin(math.pi * i / (len(s["pts"]) - 1)) ** .8)] for i, p in enumerate(s["pts"])]; s.update(pat="scales", wet=.12)
    # the HEAD: a crocodile's from above, flat, pointed-round before, the two eyes close together on its roof
    for i, (x, y, rx, ry, rz) in enumerate(((.057, .0158, .01, .0066, .0128), (.0645, .0162, .0105, .0066, .0148), (.0725, .016, .0105, .006, .0134), (.0805, .0153, .01, .0052, .0108), (.088, .0146, .0085, .0044, .0081), (.0935, .014, .006, .0037, .0058))):
        add(d, {"id": f"head{i}", "type": "ell", "bone": "head", "c": [x, y, 0], "r": [rx, ry, rz], "k": .003, "color": "@head", "pat": "scales", "wet": .12})
    for i, (x, rx, rz) in enumerate(((.062, .012, .0118), (.074, .012, .0105), (.085, .01, .0072))): add(d, {"id": f"jaw{i}", "type": "ell", "bone": "head", "c": [x, .0112, 0], "r": [rx, .0032, rz], "k": .0025, "color": "@belly", "wet": .12})
    add(d, {"id": "brow", "type": "ell", "bone": "head", "c": [.0715, .0212, .0044], "r": [.0042, .0022, .0026], "k": .0016, "color": "@head", "pat": "scales", "mirror": True})
    add(d, {"id": "spiracle", "type": "ell", "bone": "head", "op": "sub", "c": [.0575, .0222, .0072], "r": [.0036, .0016, .0011], "rot": [0, 18, 0], "k": .0006, "color": "@mouth", "mirror": True})
    add(d, {"id": "naris", "type": "sphere", "bone": "head", "op": "sub", "c": [.0972, .0142, .0036], "r": .0008, "k": .0003, "color": "@mouth", "mirror": True})
    add(d, {"id": "mouth", "type": "tube", "bone": "head", "op": "sub", "k": .0003, "kc": .0002, "color": "@mouth", "mirror": True, "pts": [[x, .0121, z, .0004] for x, z in ((.0996, 0), (.0988, .003), (.0955, .0062), (.089, .0092), (.081, .0118), (.0725, .0142), (.0645, .0155), (.059, .0148))]})
    d["sculpt"]["eyes"].update({"at": [.073, .0222, .0056], "from": [.0712, .0205, .0042], "r": .0016, "sink": .55})
    # the FINS: a fleshy arm with its own elbow and wrist, a fan of rays round the end of it, propped on the ground
    over(d, "legFLu", pts=[[.033, .0115, .007, .0046], [.033, .0104, .0115, .0042], [.0335, .0088, .0165, .0036]]); over(d, "legFLl", pts=[[.0335, .0088, .0165, .0034], [.0345, .0058, .0198, .0032], [.0345, .0026, .0232, .0022]])
    over(d, "legHLu", pts=[[-.03, .0112, .0065, .0042], [-.0295, .0102, .0115, .0036], [-.0285, .009, .0165, .003]]); over(d, "legHLl", pts=[[-.0285, .009, .0165, .0029], [-.0305, .0056, .0195, .0027], [-.0325, .0026, .0222, .0018]])
    for id in ("legFLu", "legFLl", "legHLu", "legHLl"): over(d, id, pat="scales", wet=.12)
    fan = lambda id, bone, c, f, a0, a1, L: add(d, {"id": id, "type": "fin", "bone": bone, "mirror": True, "color": "@fin", "tip": "@finTip", "tipAt": .45, "thick": .0011, "slope": .3, "fair": {"r": .0012}, "wet": .1,
        "root": [[c[0] + .0026 * f, c[1] + .0006, c[2] - .0016], [c[0] - .0036 * f, c[1] + .0012, c[2] - .003]],
        "edge": [[c[0] + math.sin(a) * L * w, max(.0006, c[1] * (1 - .8 * w) + .0003 * (j % 2)), c[2] + math.cos(a) * L * w] for j in range(23) for a, w in ((math.radians(a0 + (a1 - a0) * j / 22), (.62 + .38 * math.sin(math.pi * (j + 1.5) / 25) ** .6) * (1 - .05 * (j % 2))),)]})
    fan("pectoral", "legFLl", [.0345, .0034, .0222], 1, 62, -128, .0175); fan("pelvic", "legHLl", [-.0325, .0034, .0212], .85, 50, -130, .0135)
    recolor(d, back="#5e6040", head="#575a3c", limb="#62623f", belly="#c6b88a", speck="#2c2e1e", fleck="#8a8658", mouth="#241e16", eye="#c09a3c", eyeDark="#0c0a08", fin="#6e6844", finTip="#3e3c28", gill=None, gillTip=None)
    d["colors"] = {k: v for k, v in d["colors"].items() if v}
    d["coats"] = [{"name": "olive, mottled"}, {"name": "olive, mottled"}, {"name": "brown", "back": "#6a4e34", "head": "#62482f", "limb": "#6c5036", "fin": "#785c3c", "speck": "#2e2016", "fleck": "#9a7a50"}, {"name": "grey", "back": "#585e5e", "head": "#525858", "limb": "#5c6262", "fin": "#666c68", "speck": "#2a2e30", "fleck": "#80867e"}]
    d["sculpt"]["mesh"].update(tris=[16000, 3600], focus={"head": 2.5})
    d["_about"] = ("TIKTAALIK ROSEAE (2027-01-01, " + BY + ") -- EXTINCT: the FISH THAT COULD DO A PRESS-UP, Late Devonian, 375 million years ago, of the streams of what is now Ellesmere Island in the Canadian Arctic, then near the equator. 2.3 m long here. Half fish, half four-footed beast: fish's SCALES, FINS WITH RAYS and gills, but a FLAT CROCODILE'S HEAD with both eyes on its roof and breathing holes "
                   "behind them, a NECK that turned free of the shoulders, stout ribs, and in the fore-fins an upper arm, an elbow and a wrist to prop it up in the shallows. It was looked for, and found in 2004, in rocks of just the age where such a thing ought to be. Its tail is not known: here a plain low paddle. Coats: olive mottled, brown, grey.")
    return sized(d, 9.6)


@sp("others/arthropleura", "others/millipede")
def arthropleura():
    b = insectlib.Bug("arthropleura", 2.3, {"plate": "#5a3a22", "rim": "#9a6a38", "seam": "#24160d", "boss": "#7a5230", "head": "#4a2e1c", "leg": "#8a5e36", "ant": "#7a5230", "eye": "#0c0a08"},
        "ARTHROPLEURA (2027-01-01, " + BY + ") -- EXTINCT: the largest creeping thing with jointed legs there ever was on land, kin of the millipedes, of the coal-age forests of Europe and North America, 345 to 290 million years ago. 2.3 m long and 55 cm broad, some 50 kg: a low flat armoured back of thirty PLATES, each in three lobes, the side ones drawn out and bossed, over some SIXTY PAIRS of short legs; a small "
        "round head, known only since 2024, with short beaded feelers and eyes on stalks. Its tracks, two rows of prints like a cart's, run over sandstones in Scotland. It ate leaves, seeds and rotten wood, and there was nothing on land that could kill it. Colours are guesses. Coats: brown, black and yellow, rust.",
        coats=[{"name": "brown"}, {"name": "brown"}, {"name": "black and yellow", "plate": "#26231f", "rim": "#c0902c", "boss": "#3c372f", "head": "#26231f", "leg": "#a07a34"}, {"name": "rust", "plate": "#7a3a1e", "rim": "#c07a44", "boss": "#96502c", "head": "#64301a"}], legLen=.05, tris=(24000, 5000), cell=1 / 300)
    n = 15; path = [[.455, .05, 0], [.3, .05, .012], [.1, .05, .008], [-.1, .05, -.01], [-.32, .05, -.008], [-.47, .05, .01]]
    names = b.chain(path, n, wave=("y", 2.2, .5, .5), r=.05); N = 30
    line = lambda t: insectlib.polyline(path, 60)[min(60, max(0, round(t * 60)))]; seg = lambda t: names[min(n - 1, int(t * (n - 1) + .5))]
    b.bone("head", "body", [.458, .045, 0], {"shape": "sphere", "size": {"r": .03}}, anim={"axis": "y", "deg": 6, "speed": .5, "phase": 0})
    b.ell("head", [.482, .04, 0], [.026, .022, .036], "@head", k=.006, bone="head", wet=.12); b.ell("clypeus", [.498, .032, 0], [.014, .014, .024], "@head", k=.006, bone="head", wet=.12)
    for s in (1,): b.tube("stalk", [[.494, .05, .024, .0045], [.504, .058, .034, .0045]], "@head", k=.003, bone="head", mirror=True); b.eye([.506, .06, .036], [.0065, .0065, .0065])
    b.antenna("beads", [[.503, .04, .014], [.522, .042, .026], [.538, .036, .036], [.55, .022, .042]], .0042, "@ant", n=7, wave=10, speed=1.0)
    for i in range(N):
        t = (i + .5) / N; x, _, z0 = line(t); w = .118 * min(1, .62 + 4.2 * t, .35 + 4.6 * (1 - t)); h = .046 * min(1, .75 + 3 * t, .5 + 4 * (1 - t)); bn = seg(t); l = .0205; c = lambda dx, y, z: [x + dx, y, z0 + z]
        b.ell(f"axis{i}", c(0, .042, 0), [l, h, w * .56], "@plate", k=.002, bone=bn, wet=.14)
        for sd, s in (("L", 1), ("R", -1)):                # (the side lobe, flatter, its hind corner drawn back to a point)
            b.ell(f"lobe{i}{sd}", c(-.002, .046, s * w * .66), [l * .98, h * .5, w * .34], "@plate", k=.004, bone=bn, rot=[s * 16, 0, 0], wet=.14)
            b.horn(f"corner{i}{sd}", [[*c(.004, .046, s * w * .84), .011, .6], [*c(-.008, .042, s * w * .98), .0095, .6], [*c(-.024, .038, s * w * 1.06), 0]], "@rim", bone=bn, sides=6)
            for j, (u, v) in enumerate(((.42, .8), (.68, .52), (.86, .36))): b.ell(f"boss{i}_{j}{sd}", c(-.003, .046 + h * v * (.98 - .1 * j), s * w * u), [.0065, .005, .0075], "@boss", k=.004, bone=bn)
        b.S(f"hem{i}", "ell", c=c(-l * .86, .045, 0), r=[.004, h * 1.2, w * 1.1], k=0, kc=.003, color="@rim", op="paint", bone=bn)
        b.S(f"seam{i}", "ell", c=c(-l * 1.06, .045, 0), r=[.0022, h * 1.2, w * 1.1], k=0, kc=.0015, color="@seam", op="paint", bone=bn)
        for j in (0, 1):                                   # (two pairs to a plate, a wave of steps running along them)
            ph = round(-(i * 2 + j) * .55, 3); xx = .008 - j * .016; H = c(xx, .03, w * .5); q = math.sin(ph) * .008
            b.pair(f"leg{i}_{j}L", bn, H, None, {"axis": "y", "deg": 12, "speed": 2.4, "phase": ph}, {"axis": "y", "deg": -12, "speed": 2.4, "phase": ph})
            for sd, s in (("L", 1), ("R", -1)):
                P = lambda dx, y, z: [x + xx + dx, y, z0 + s * z]; b.horn(f"legS{i}_{j}{sd}", [[*P(0, .032, w * .42), .0065], [*P(q * .3, .034, w * .66), .0058], [*P(q * .8, .02, w * .84), .0045], [*P(q * 1.2, .0006, w * .9), 0]], "@leg", bone=f"leg{i}_{j}{sd}", sides=5)
    b.ell("telson", [-.484, .042, .01], [.02, .018, .03], "@plate", k=.006, bone=names[-1], wet=.14)
    return b.build()


if __name__ == "__main__": main()
