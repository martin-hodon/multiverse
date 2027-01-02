# waters.py (2027-01-01) [right-whale gray-whale marlin spiny-lobster caiman snapping-turtle giant-salamander sea-cucumber limpet cowrie abalone barnacles]
# -- two whales, a billfish, a lobster, three of river and pond from their nearest kin (l5lib.py), five of the sea bed and the rocks made whole (shells.py)
import copy, random
from l5lib import *
from shells import made, S, sl
SPECIES.clear()                            # (shells.py's own species are its own to write)


def add(d, *S_): d["sculpt"]["shape"] += S_


def shut(d): d.setdefault("flags", {})["mouth"] = False; return d      # (no slit cut for an opening mouth: mouths.js)


def move_all(d, bones, P, f=1.0, fv=None):
    for s in shapes(d):
        if s.get("bone") in bones: map_shape(s, P, f, fv)


def sheet(id, line, foot, color, bone="body", t=.004, **kw):
    """an upright fin: its edge [x, y] from front to back and the line of its foot under it, in quads"""
    n = len(line); pts = [[x, y, 0, t] for x, y in line] + [[x, y, 0, t] for x, y in foot]; tris = [v for i in range(n - 1) for v in (i, i + 1, n + i + 1, i, n + i + 1, n + i)]
    return {"id": id, "type": "sheet", "bone": bone, "color": color, "pat": "finrays", "pts": pts, "tris": tris, "frame": {"o": [*foot[n // 2], 0], "u": [-.3, .95, 0], "v": [-.95, -.3, 0], "r": .5}, "ids": [id, 0], **kw}


def bare_whale():
    d = base("sea/humpback"); drop(d, "^j?tub", "^boss", "^chinboss$", "^guard$")
    for s in shapes(d): s.pop("pat", None)
    return d


def short_flippers(d, f, wide=1.0):
    o = [.85, -.95, .75]
    map_shape(shape(d, "pect"), lambda p: [o[0] + (p[0] - o[0]) * f * wide, o[1] + (p[1] - o[1]) * f, o[2] + (p[2] - o[2]) * f] if p[2] > 1.05 else p)


@sp("sea/right-whale", "sea/humpback")
def right_whale():
    d = bare_whale(); rng = random.Random(3); drop(d, "^fin$", "^hump$", "^knuckle", "^rostrum$", "^ramus$", "^throat0$", "^keelV$")
    for i in range(6):                     # (the round fat body: as thick as a third of its length; the tail stock thin behind it)
        s = shape(d, f"trunk{i}")
        for p in s["pts"]: g = 1 + .2 * math.exp(-((p[0] + .6) / 3.2) ** 2); p[3] *= g
    for p in shape(d, "throat1")["pts"]: p[3] *= 1.22
    # THE HEAD, a quarter of the whole: a narrow upper jaw arched like a bow, and the huge lower lips that rise over it at either side
    hue = dict(color="@dark", bone="head")
    add(d, {"id": "jawTop", "type": "tube", "pts": [[*p, 0, r] for (*p, r) in curve([[1.6, .55, .62], [2.7, .72, .5], [3.7, .48, .38], [4.5, 0, .29], [5.0, -.6, .2]], 14)], "k": .3, **hue},
        {"id": "lip", "type": "tube", "pts": [[*p[:3], p[3], 1.5] for p in curve([[1.7, -.5, .78, .62], [2.7, -.28, .84, .58], [3.7, -.5, .66, .48], [4.5, -.85, .38, .36], [4.95, -1.1, .1, .26]], 14)], "k": .22, "mirror": True, **hue},
        {"id": "floor", "type": "ell", "c": [3.1, -1.1, 0], "r": [1.85, .5, .85], "rot": [0, 0, -3], "k": .35, **hue},
        {"id": "fill", "type": "tube", "pts": [[2.2, -.3, 0, .9], [3.4, -.35, 0, .78], [4.3, -.6, 0, .5], [4.8, -.85, 0, .28]], "k": .1, **hue},       # (no hollow between the jaws)
        {"id": "mouthCut", "type": "tube", "op": "sub", "pts": curve([[5.15, -.78, .2, .07], [4.6, -.3, .44, .09], [3.7, .14, .72, .1], [2.8, .26, 1.02, .09], [2.3, .02, 1.36, .07]], 20), "k": .04, "bone": "head", "color": "@line", "mirror": True})
    C = [(4.72, -.06, 0, .25), (4.45, .24, 0, .2), (4.1, .48, .03, .12), (3.55, .82, .04, .1), (3.1, 1.02, -.04, .11), (2.3, 1.2, 0, .1)]; E = [2.05, .32, 1.28]      # (CALLOSITIES: the bonnet at the snout's tip, islands up the jaw, brows, chin)
    for i, (x, y, z, r) in enumerate(C + [(E[0] + .1, E[1] + .1, E[2], .14), (4.35, -.62, .74, .11), (4.75, -.95, .46, .13), (3.7, -.05, 1.08, .09)]):
        for j in range(5):
            a = j * 1.257 + i; add(d, {"id": f"call{i}_{j}", "type": "ell", "bone": "head", "c": [x + r * .7 * math.cos(a) * (j > 0), y - .04 + r * .1 * math.sin(3 * a), z + r * .6 * math.sin(a) * (j > 0)], "r": [(q := r * rng.uniform(.65, .95)), q * .5, q], "k": .05, "kc": .02, "color": ("@callo", "@calloB")[j % 2], "when": "callo", **({"mirror": True} if z > .1 else {})})
    add(d, {"id": "chinW", "type": "ell", "op": "paint", "bone": "head", "c": [4.3, -1.15, 0], "r": [1.0, .55, .9], "kc": .08, "color": "@white", "when": "bow"}); [add(d, {"id": f"chinDot{i}", "type": "sphere", "op": "paint", "bone": "head", "c": [3.85 + .2 * i, -.92 - .05 * i, .78 - .09 * i], "r": .07, "kc": .02, "color": "@dark", "mirror": True, "when": "bow"}) for i in range(4)]
    short_flippers(d, .5, 1.45); e = d["sculpt"]["eyes"]; e["at"] = [2.12, -.42, 1.35]; e["from"] = [2.12, -.42, 0]
    d["params"] = {"callo": True, "bow": False}; recolor(d, dark="#34373c", callo="#d2cab4", calloB="#b8ae94", white="#dcdad2", line="#101114")
    d["variants"] = {"bowhead": {"scale": 1.12, "params": {"callo": False, "bow": True}, "colors": {"dark": "#2c2f34"}, "sculpt": {"shape": [{"id": "jawTop", "pts": [[round(v, 4) for v in [*p, 0, r]] for (*p, r) in curve([[1.4, .5, .66], [2.6, 1.02, .52], [3.7, .86, .38], [4.6, .16, .28], [5.15, -.6, .2]], 14)]}]}}}
    d["_variants"] = "VARIANTS: bowhead (Balaena mysticetus of the Arctic: larger, no callosities, the jaw a still higher bow, a white chin with a string of black dots; it breaks ice with its crown and may live two hundred years)"
    d["_about"] = ("THE RIGHT WHALE, Eubalaena glacialis (2027-01-01, " + BY + "): the RIGHT whale to hunt, whalers said, for it is slow, swims near the shore and floats when dead; from the humpback's rig at 15 m -- black and hugely fat, NO FIN on its back, short broad paddles, a head a quarter of its length with a narrow upper jaw bent like a BOW between the tall lips "
                   "of the lower, and pale horny CALLOSITIES on snout, brow and chin by which each is known. Basques took it in the Bay of Biscay from the 11th century, then all Europe and New England for oil and whalebone; some 350 are left in the North Atlantic. Variant `bowhead`.")
    return resized(shut(d), 1.08)


@sp("sea/gray-whale", "sea/right-whale")
def gray_whale():
    d = bare_whale(); rng = random.Random(7); drop(d, "^fin$", "^hump$", "^keelV$")
    for i in range(6):
        for p in shape(d, f"trunk{i}")["pts"]: p[3] *= .9
    for i in ("throat0", "throat1"):
        for p in shape(d, i)["pts"]: p[1] += .1; p[3] *= .84
    grow(d, "rostrum", 1.05, 1.5, .62); move(d, "rostrum", .05, -.02, 0); shape(d, "rostrum")["rot"] = [0, 0, -15]; grow(d, "ramus", 1, .9, .8)      # (a narrow wedge of a head, bent down)
    for s in shapes(d):
        if s["id"] == "ramus": s["pts"] = [[p[0], p[1], p[2] * .72, *p[3:]] for p in s["pts"]]
    for i in range(5): move(d, f"knuckle{i}", 0, .02, 0)                                       # (a low hump and a row of knuckles down the ridge of the tail)
    add(d, *[{"id": f"knuckleF{i}", "type": "ell", "bone": "tail1", "c": [-3.5 - .46 * i, 1.0 - .07 * i, 0], "r": [.26 - .03 * i, .14 - .02 * i, .11], "k": .1, "color": "@dark"} for i in range(3)],
        {"id": "mouthCut", "type": "tube", "op": "sub", "bone": "head", "pts": curve([[4.95, -.5, .1, .075], [4.2, -.44, .58, .08], [3.1, -.36, .9, .085], [2.3, -.5, 1.08, .07]], 14), "k": .04, "color": "@line", "mirror": True},
        *[{"id": f"pleat{i}", "type": "tube", "op": "sub", "bone": "head", "pts": [[3.9, -1.0 + .02 * i, .12 + .16 * i, .02], [3.0, -1.42 + .04 * i, .14 + .2 * i, .035], [2.1, -1.66 + .05 * i, .14 + .2 * i, .02]], "k": .04, "color": "@line", "mirror": True} for i in range(2)])
    # the mottling: pale scars all over, and the yellow-white colonies of BARNACLES with their orange lice, thickest on head and back
    for i in range(70):
        x = rng.uniform(-6.5, 4.6); s = 1 if i % 2 else -1; R = 1.25 * math.exp(-((x - .4) / 5.2) ** 2); a = rng.uniform(-.3, 1.5); add(d, {"id": f"scar{i}", "type": "ell", "op": "paint", "bone": "head" if x > 2.3 else "body" if x > -2.8 else "tail1" if x > -5 else "tail2", "c": [x, R * math.sin(a), s * R * math.cos(a)], "r": [rng.uniform(.06, .3), rng.uniform(.05, .16), rng.uniform(.3, .5)], "rot": [0, 0, rng.uniform(-50, 50)], "kc": .05, "color": ("@pale", "@paleB")[i % 3 == 0]})
    for i in range(9):
        x = (4.3, 3.7, 3.2, 2.7, 1.9, 1.1, .2, -1.0, -2.2)[i]; z = rng.uniform(-.25, .25); top = -.02 + .26 * (4.5 - x) if x > 2.4 else .62 + .42 * math.exp(-((x + .3) / 2.4) ** 2); b = "head" if x > 2.3 else "body"
        for j in range(7): a = j * .9; add(d, {"id": f"barn{i}_{j}", "type": "sphere", "bone": b, "c": [x + .13 * math.cos(a) * (j > 0), top - .05, z + .12 * math.sin(a) * (j > 0)], "r": rng.uniform(.045, .08), "k": .02, "kc": .01, "color": "@lice" if j == 3 else "@barn"})
    short_flippers(d, .46, 1.3); recolor(d, dark="#5e6468", pale="#8e9494", paleB="#a4a8a4", barn="#d8d0b0", lice="#c88a50", line="#2c3034")
    d["_about"] = ("THE GRAY WHALE, Eschrichtius robustus (2027-01-01, " + BY + "): the coast's whale of the North Pacific, from the humpback's rig at 13 m -- slender, grey and MOTTLED all over with scars and patches of BARNACLES, a narrow wedge of a head bent down, no fin but a low hump and a row of KNUCKLES along the tail. It swims within sight of land from the "
                   "Bering Sea to the lagoons of Mexico and back, 16,000 km a year, and ploughs the mud of the sea floor for shrimps on its right side. The Makah and Chukchi hunted it from canoes; whalers called it devil-fish, for the mothers fought. The Atlantic's own died out about 1700.")
    return resized(shut(d), .95)


@sp("sea/marlin", "sea/swordfish")
def marlin():
    d = base("sea/swordfish"); drop(d, "^bill$", "^ridge$", "^dorsal", "^anal"); d["params"] = {"marlin": True, "sail": False}
    for i in range(22): s = shape(d, f"trunk{i}"); u = s["c"][0]; g = 1 + .12 * math.exp(-((u - .42) / .25) ** 2); s["r"] = [s["r"][0], s["r"][1] * g, s["r"][2] * .84]
    add(d, {"id": "nape", "type": "ell", "bone": "body", "c": [.5, .12, 0], "r": [.22, .12, .09], "k": .06, "color": "@body"},
        horned("bill", [[.84, .012, 0, .05], [1.0, .012, 0, .04], [1.2, .016, 0, .025], [1.36, .02, 0, .012], [1.44, .022, 0, 0]], "@bill", "body", False, sides=10))      # (a round spear, a third of the swordfish's)
    n = 15; T = lambda j: j / (n - 1); foot = [[.5 - 1.28 * T(j), .2 - .13 * max(0, T(j) - .35) - .02 * T(j)] for j in range(n)]
    up = [.03, .3, .42, .3, .2, .14, .1, .085, .08, .078, .075, .072, .07, .06, .03]; sail = [.03, .4, .6, .67, .7, .72, .74, .74, .72, .68, .62, .54, .44, .3, .08]
    add(d, sheet("dorsal", [[x - .11 * (j > 0) * (1 - T(j)), y + up[j]] for j, (x, y) in enumerate(foot)], foot, "@fin", when="marlin"), sheet("sailfin", [[x - .1 * (1 - T(j)), y + sail[j]] for j, (x, y) in enumerate(foot)], foot, "@sailc", when="sail", t=.0035),
        sheet("dorsal2", [[-.94, .1], [-.985, .16], [-1.05, .13], [-1.1, .1]], [[-.92, .04], [-.97, .035], [-1.02, .03], [-1.06, .028]], "@fin", "mid", .003), sheet("anal2", [[-.92, -.1], [-.97, -.15], [-1.03, -.12], [-1.08, -.09]], [[-.9, -.04], [-.95, -.035], [-1.0, -.03], [-1.04, -.028]], "@fin", "mid", .003),
        sheet("anal", [[-.42, -.2], [-.55, -.36], [-.62, -.34], [-.68, -.2], [-.74, -.14]], [[-.4, -.13], [-.47, -.12], [-.55, -.11], [-.62, -.1], [-.7, -.09]], "@fin", "mid", .0035), horned("pelvic", [[.4, -.19, .03, .012], [.2, -.28, .05, .008], [-.06, -.33, .05, 0]], "@fin", "body", sides=5))
    for i in range(13): x = .42 - .1 * i; add(d, {"id": f"bar{i}", "type": "ell", "op": "paint", "bone": "body" if x > -.36 else "mid", "c": [x, .04, 0], "r": [.012, .15 - .006 * i, .25], "rot": [0, 0, 8], "kc": .012, "color": "@bar"})
    recolor(d, body="#3a5a7c", back="#14304e", pale="#c8ccc8", bill="#3a4858", fin="#1c3858", sailc="#1e3e78", dark="#0c141c", bar="#7aa8c4"); d["sculpt"]["shade"].update(back="#14304e", belly="#d2d6d2")
    d["variants"] = {"sailfish": {"scale": .82, "params": {"marlin": False, "sail": True}, "colors": {"body": "#46688a", "bar": "#9ac4d4"}}}
    d["_variants"] = "VARIANTS: sailfish (Istiophorus: slimmer and smaller, the back fin a blue SAIL taller than the body is deep, raised to herd sardines; at 100 km an hour long called the fastest fish)"
    d["_about"] = ("THE BLUE MARLIN, Makaira nigricans (2027-01-01, " + BY + "): the great billfish of warm open seas, from the swordfish's sculpt at 3.2 m (the biggest females pass four and half a ton) -- cobalt above and silver below with pale BARS, a SHORT ROUND SPEAR for a bill where the swordfish has a long flat blade, a high pointed front to the back fin that runs on "
                   "low to the tail, long thin feelers of belly fins, a tall sickle of a tail. It slashes through a shoal and turns to eat the stunned. The fish of Hemingway's old man, off Havana. Variant `sailfish`.")
    return resized(d, 1.12)


@sp("sea/spiny-lobster", "sea/lobster")
def spiny_lobster():
    d = base("sea/lobster"); rng = random.Random(5)
    drop(d, "^merus", "^carpus", "^cspine", "^palm", "^fixed", "^dactyl[LRt]", "^ctooth", "^tuber", "^antenna[LR]$", "^scale[LR]$", "^rostrum$", "^rtooth")
    for a, b in (("femur0", "femurA"), ("tibia0", "tibiaA"), ("dactylus0", "dactylusA")):      # (where the claws were, a first pair of plain walking legs, reaching forward)
        s = map_shape(copy.deepcopy(shape(d, a)), lambda p: [p[0] + .027 + (p[2] - .0225) * .35, p[1], p[2]]); s.update(id=b, bone="cheL"); add(d, s)
    # THE ANTENNAE: stout spined stalks and then whips thicker than a leg and longer than the animal, laid back over it; two HORNS over the eyes
    add(d, {"id": "antBase", "type": "tube", "bone": "antL", "pts": [[.19, .058, .016, .0105], [.222, .066, .027, .0095], [.245, .08, .037, .008]], "k": .003, "color": "@body", "mirror": True},
        horned("antenna", [[*p[:3], p[3]] for p in curve([[.243, .079, .036, .0062], [.262, .112, .052, .0056], [.235, .165, .075, .005], [.12, .2, .115, .004], [-.06, .205, .155, .0027], [-.26, .18, .18, 0]], 22)], "@antenna", "antL", sides=8, pat="ridges"),
        horned("browHorn", [[.178, .083, .012, .006], [.2, .098, .016, .0045], [.222, .1, .018, 0]], "@tip", "body"))
    for i in range(3): add(d, horned(f"antSpine{i}", [[.2 + .016 * i, .066 + .005 * i, .024 + .006 * i, .0026], [.21 + .016 * i, .078 + .005 * i, .029 + .006 * i, 0]], "@tip", "antL", sides=5))
    for i in range(26):                    # (the whole carapace set with forward thorns)
        x = .165 - .021 * (i % 8) + rng.uniform(-.004, .004); a = (.25, .7, 1.15, 1.5)[i // 8] + rng.uniform(-.1, .1); R = .0325 - .09 * max(0, x - .12); c = [x, .0605 + R * math.cos(a), R * 1.03 * math.sin(a)]
        add(d, horned(f"thorn{i}", [[c[0] - .002, c[1] - .002, c[2] * .95, .0024], [c[0] + .004, c[1] + .005 * math.cos(a) + .001, c[2] + .005 * math.sin(a), .0016], [c[0] + .01, c[1] + .008 * math.cos(a), c[2] + .008 * math.sin(a), 0]], "@tip", "body", sides=5))
    for i in range(6): x = -.036 * i - .004 * (i > 3); bone = "body" if i == 0 else f"abd{(i + 1) // 2}"; add(d, {"id": f"spot{i}", "type": "sphere", "op": "paint", "bone": bone, "c": [x, .077 - .0022 * i, .0185 - .0014 * i], "r": .0042, "kc": .001, "color": "@spot", "mirror": True})
    recolor(d, body="#8a3a20", back="#5e2414", under="#e0c49a", leg="#a8603a", legtip="#d8a878", tip="#e8c890", antenna="#a04a28", fan="#8a3e24", fanedge="#d8b080", eye="#0a0806", dark="#3a140c", spot="#f2e2bc")
    d["sculpt"]["shade"]["on"] = "@body"
    d["coats"] = [{"name": "European, red-brown"}, {"name": "European, red-brown"}, {"name": "Caribbean", "body": "#8a6a3a", "back": "#5a4424", "leg": "#9a7a4a", "fan": "#6a5230", "antenna": "#8a6236", "spot": "#f4ecc8"}, {"name": "Japanese (ise-ebi)", "body": "#8e2418", "back": "#641610", "leg": "#9a3a28", "fan": "#7a2418", "antenna": "#a03020"}]
    d["_about"] = ("THE SPINY LOBSTER, Palinurus elephas (2027-01-01, " + BY + "): the langouste of the Mediterranean and the Atlantic's rocks, 35 cm; from the lobster's sculpt -- NO CLAWS, five pairs of plain legs, and for weapons two ANTENNAE thicker than the legs and longer than the whole animal, whipped at an enemy and scraped against the brow to SCREECH; brick red, THORNS "
                   "all over its back, two horns above the eyes, pale spots down the tail. Romans painted it on dining-room floors; Tiberius had a fisherman's face rubbed with one. Coats: European, Caribbean, Japanese (ise-ebi, the New Year's lobster, its bent back a wish for old age).")
    return d


@sp("others/caiman", "others/crocodile")
def caiman():
    d = base("others/crocodile"); d["sculpt"]["mesh"]["cell"] = .016; H = ("head", "jaw")
    drop(d, "^toothL", "^rosette$", "^inter", "^crest8$", "^crestS5$")
    def P(p):                              # (the snout two thirds as long, broad and round as a spade at its end)
        if p[0] <= .96: return p
        u = (p[0] - .96) / .4; return [.96 + (p[0] - .96) * .66, p[1], p[2] * (1 + .75 * min(1, u))]
    move_all(d, H, P)
    for s in shapes(d):
        if s.get("bone") in H and s["id"] in ("snoutW", "mandible", "mandV"): s["r"] = [s["r"][0] * .74, s["r"][1] * 1.15, s["r"][2] * 1.1]
        if s["id"] == "snout": s["pts"] = [[*q[:3], q[3] * (1 + .35 * i / 3)] for i, q in enumerate(s["pts"])]
    add(d, {"id": "snoutEnd", "type": "ell", "bone": "head", "c": [1.165, .262, 0], "r": [.065, .034, .085], "k": .03, "color": "@back", "pat": "scales"},
        {"id": "spectacle", "type": "tube", "bone": "head", "pts": [[.985, .33, .07, .011], [1.012, .334, .03, .012], [1.018, .335, 0, .012]], "k": .01, "color": "@scute", "mirror": True})          # (the bony bridge of a pair of spectacles)
    e = d["sculpt"]["eyes"]; e["r"] *= 1.15
    recolor(d, back="#4e5038", flank="#6a6a48", belly="#d8d0a4", scute="#383a26", band="#26281a", plate="#585a3e", flankBar="#3a3c28", keel="#3c3e2a", eye="#9a8a34")
    d["coats"] = [{"name": "spectacled caiman"}, {"name": "spectacled caiman"}, {"name": "broad-snouted, brown", "back": "#5a4a34", "flank": "#705e42", "plate": "#62523a", "scute": "#3c3020"}, {"name": "black caiman", "scale": 1.9, "back": "#23241f", "flank": "#33342c", "scute": "#141510", "plate": "#2a2b25", "flankBar": "#b8b088", "band": "#a8a07a", "keel": "#181912", "eye": "#7a5a2a"}]
    d["_coats"] = "COATS: spectacled, broad-snouted, black (Melanosuchus: twice the size, barred pale, the Amazon's top hunter)"
    d["_about"] = ("THE SPECTACLED CAIMAN, Caiman crocodilus (2027-01-01, " + BY + "): the alligator's small cousin of every river and lagoon from Mexico to Argentina, from the Nile crocodile's sculpt at 1.9 m -- a SHORT BROAD SNOUT, the lower teeth hidden when its mouth is shut, and a RIDGE OF BONE from eye to eye like the bridge of a pair of spectacles; olive, banded. It lies "
                   "by the hundred on the banks of the Pantanal and the Orinoco in the dry months, eyes red in a lantern's light. Maya and Aztec saw the whole earth as such a back afloat on the water. Coats: spectacled, broad-snouted, the great black caiman.")
    return resized(d, .55)


@sp("others/snapping-turtle", "others/turtle")
def snapping_turtle():
    d = base("others/turtle"); drop(d, "^vert", "^cost", "^mst", "^stripe", "Stripe$", "^ear$", "^serr", "^tail$", "^plastronRim$", "^hook$"); d["shy"] = 1
    for s in shapes(d):                    # (a low rough shell, too small for what it should hide)
        if s.get("bone", "body") == "body": map_shape(s, lambda p: [p[0], .034 + (p[1] - .034) * .8 if p[1] > .034 else p[1], p[2] * .95], 1, [1, .8, .95])
    dome = lambda x, z: .034 + .076 * math.sqrt(max(0, 1 - (x / .138) ** 2 - (z / .1) ** 2))
    for r, z in enumerate((0, .045)):
        for i in range(5 if r == 0 else 4): x = .092 - .046 * i - .012 * r; y = dome(x, z); add(d, {"id": f"keel{r}_{i}", "type": "cone", "bone": "body", "a": [x + .018, y - .004, z], "b": [x - .018, y + .003, z * 1.03], "ra": .005, "rb": .0075, "k": .006, "color": "@shell2", **({"mirror": True} if z else {})})
    for i, a in enumerate((8, 27, 46, 64)): c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); add(d, {"id": f"saw{i}", "type": "cone", "bone": "body", "a": [-.126 * c, .032, .094 * s_], "b": [-.16 * c, .027, .117 * s_], "ra": .017, "rb": .003, "k": .003, "color": "@shell", "mirror": True})
    # the HEAD twice the slider's, with a hooked beak and a warty neck; stout legs; the long saw-backed TAIL of a little crocodile
    o = [.1, .06]; P = lambda p: [o[0] + (p[0] - o[0]) * 1.5, o[1] + (p[1] - o[1]) * 1.2, p[2] * 1.75]; move_all(d, ("head",), P, 1.6, [1.5, 1.45, 1.8]); move_all(d, ("neck",), P, 1.0, [1.4, 1.0, 1.1])
    e = d["sculpt"]["eyes"]
    for k in ("at", "from"): p = e[k]; e[k] = [o[0] + (p[0] - o[0]) * 1.5 + .01, o[1] + (p[1] - o[1]) * 1.2 + .008, p[2] * 1.55]
    b = shape(d, "beak")["c"]; add(d, horned("hook", [[b[0] + .006, b[1] + .01, 0, .009], [b[0] + .018, b[1] + .002, 0, .006], [b[0] + .019, b[1] - .013, 0, 0]], "@beak", "head", False), horned("barbel", [[b[0] - .012, b[1] - .022, .008, .0022], [b[0] - .01, b[1] - .034, .009, 0]], "@skin", "head", sides=5))
    rng = random.Random(2)
    for i in range(14): x = rng.uniform(.13, .19); a = rng.uniform(.3, 2.4); add(d, {"id": f"wart{i}", "type": "sphere", "bone": "neck", "c": [x, .06 + .021 * math.cos(a), .022 * math.sin(a)], "r": rng.uniform(.0035, .005), "k": .003, "color": "@shell2", "mirror": True})
    for s in shapes(d):
        if s["id"] in ("legF", "legH"): s["pts"] = [[*p[:3], p[3] * 1.4] for p in s["pts"]]
        elif s["id"] in ("footF", "footH"): s["r"] = [s["r"][0] * 1.25, s["r"][1] * 1.4, s["r"][2] * 1.25]; s["c"][1] = .009
        elif s["id"].startswith("claw"): s["pts"] = [[s["pts"][0][j] + (p[j] - s["pts"][0][j]) * 1.25 for j in range(3)] + [p[3] * 1.35] for p in s["pts"]]; [p.__setitem__(1, max(p[1], .003)) for p in s["pts"]]
    T = curve([[-.11, .036, 0, .022], [-.17, .03, 0, .016], [-.22, .02, .006, .01], [-.265, .011, .018, .0045], [-.285, .0065, .024, .0015]], 12); add(d, {"id": "tail", "type": "tube", "bone": "tail", "pts": T, "k": .01, "color": "@skin", "pat": "scales"})
    for i in range(7): p = T[1 + i]; add(d, {"id": f"tailSaw{i}", "type": "cone", "bone": "tail", "a": [p[0] + .005, p[1] + p[3] * .8, p[2]], "b": [p[0] - .008, p[1] + p[3] * 1.35 + .004, p[2]], "ra": .0068 - .0006 * i, "rb": .001, "k": .003, "color": "@shell2"})
    recolor(d, shell="#37301f", seam="#1a160d", shell2="#453b26", streak="#453b26", plastron="#c8b888", skin="#776a50", chin="#a8987a", beak="#3a3222", eye="#c8a040", red="#6a5e46", yellow="#6a5e46", claw="#1e1a12")
    d["coats"] = [{"name": "brown"}, {"name": "brown"}, {"name": "green with algae", "shell": "#46502e", "shell2": "#586438", "skin": "#5e5c42"}, {"name": "black-brown", "shell": "#2c2820", "shell2": "#3a342a", "skin": "#4a443a"}]
    d["_about"] = ("THE SNAPPING TURTLE, Chelydra serpentina (2027-01-01, " + BY + "): the bad-tempered giant of North America's ponds, a shell of 38 cm and up to 16 kg, from the slider's sculpt at 1.4 -- a low rough shell with three worn KEELS and a toothed hind edge, far too small to hide in, so it BITES: a big head with a HOOKED BEAK on a long warty neck, stout clawed legs, "
                   "and a long tail SAW-TOOTHED like a crocodile's. It lies in the mud like a mossy stone; on land to lay its eggs it stands its ground against a cart. Good soup from Canada to Philadelphia; the Haudenosaunee beat time with rattles of its shell, and on a turtle's back their world was made.")
    return resized(d, 1.4)


@sp("others/giant-salamander", "others/fire-salamander")
def giant_salamander():
    d = base("others/fire-salamander"); d["params"].update(spotted=False, striped=False); drop(d, "^parotoid", "^pz[12]$"); d["shore"] = True; rng = random.Random(6)
    HB = ("head", "nape")
    for s in shapes(d):
        b = s.get("bone") or (s.get("bones") or ["body"])[0]
        if b in HB: map_shape(s, lambda p: [.038 + (p[0] - .038) * 1.15, .0098 + (p[1] - .0125) * .78, p[2] * 1.55], 1, [1.2, .74, 1.55])
        elif b in ("body", "chest"): map_shape(s, lambda p: [p[0], .0098 + (p[1] - .0125) * .9, p[2] * 1.15], 1, [1, .88, 1.2])
        elif b.startswith("leg"): map_shape(s, lambda p: [p[0], p[1] * .85, p[2] * 1.02], 1.25)
    # the tail a deep oar flattened from side to side; a wavy FOLD of loose skin down each flank, through which it breathes
    T = shape(d, "tail"); T["pts"] = [[-.036 + (p[0] + .036) * .8, .0078 + (p[1] - .012) * .25, 0, max(.0006, .0066 * (1 - t) ** .6), 1 + .75 * min(1, t * 3)] for p, t in ((p, i / (len(T["pts"]) - 1)) for i, p in enumerate(T["pts"]))]
    add(d, {"id": "flankFold", "type": "tube", "bone": "body", "pts": [[.03 - .0045 * i, .0076 + .0005 * (i % 2), .0112 + .0011 * (i % 2) - .00006 * i, .0013] for i in range(15)], "k": .0016, "color": "@back", "mirror": True})
    for i in range(44): x = rng.uniform(-.055, .06); z = rng.uniform(-.0125, .0125); add(d, {"id": f"blotch{i}", "type": "ell", "op": "paint", "c": [x, .0155, z], "r": [rng.uniform(.0015, .0042), .006, rng.uniform(.0012, .003)], "rot": [0, rng.uniform(0, 180), 0], "bone": "head" if x > .044 else "chest" if x > .012 else "body", "kc": .0008, "color": "@blotch"})
    e = d["sculpt"]["eyes"]; e["at"] = [.0545, .0129, .0098]; e["from"] = [.052, .011, .006]; e["r"] *= .42
    recolor(d, back="#4c4134", head="#514536", limb="#483d30", belly="#8a7a66", blotch="#2c241c", mouth="#2a1e18", jaw="#6a5a48", eye="#14100c", eyeDark="#080605", mark="#5a4a3a")
    d["coats"] = [{"name": "Japanese, brown"}, {"name": "Japanese, brown"}, {"name": "Chinese, grey-brown", "scale": 1.15, "back": "#4e4a44", "head": "#524e46", "limb": "#4a463e", "blotch": "#302c28"}, {"name": "hellbender (Ohio)", "scale": .5, "back": "#6a5434", "head": "#6e5838", "limb": "#624c30"}]
    d["_coats"] = "COATS: Japanese (Andrias japonicus), Chinese (A. davidianus, to 1.8 m, the largest amphibian alive), the American hellbender (half the size)"
    d["_about"] = ("THE GIANT SALAMANDER, Andrias japonicus (2027-01-01, " + BY + "): the largest amphibian there is, 1.2 m in Japan's and up to 1.8 in China's cold mountain streams; from the fire salamander's sculpt at 9 -- a great FLAT SPADE of a head with a mouth from side to side and eyes like pinheads, a wrinkled FOLD of skin along each flank to breathe with, short thick legs, "
                   "a deep oar of a tail; mottled brown like the stones. It lies under a bank all day and sucks in crabs and trout at night. The hanzaki of Japanese legend dragged horses into the river; China calls it the baby fish, for its cry. In 1726 a fossil one was shown as a man drowned in Noah's flood.")
    return resized(d, 9)


def hump_rock(rng, r=(.47, .1, .4), pale=7):
    """a stone of the tide line with a flat sole, and where its top stands at (x, z)"""
    sh = [S("ell", id="rock", c=[0, .03, 0], r=list(r), k=.008, kc=.003, color="@rock"), S("ell", id="rockB", c=[-.16, .035, .1], r=[r[0] * .6, r[1] * .95, r[2] * .62], k=.02, kc=.003, color="@rock"), *[S("ell", id=f"lump{i}", c=[.4 * math.cos(a), .03, .33 * math.sin(a)], r=[rng.uniform(.08, .15), rng.uniform(.05, .09), rng.uniform(.08, .14)], rot=[0, 50 * i, 0], k=.02, kc=.003, color="@rock") for i, a in enumerate((.3, 1.2, 2.2, 3.0, 3.9, 4.7, 5.6))], S("box", id="sole", c=[0, -.2, 0], r=[.8, .2, .8], op="sub", k=.004, color="@rock")]
    return sh, lambda x, z: .03 + r[1] * math.sqrt(max(0, 1 - (x / r[0]) ** 2 - (z / r[2]) ** 2))


@sp("sea/limpet", "sea/scallop")
def limpet():
    rng = random.Random(8); sh, top = hump_rock(rng)
    L = [(0, .02, .14), (.24, -.08, .11), (-.22, -.12, .12), (-.1, .22, .1), (.2, .18, .085), (-.33, .1, .07), (.05, -.25, .08), (.34, .08, .06)]
    for i, (x, z, r) in enumerate(L):
        y = top(x, z); n = sl_norm([x / .47 ** 2, (y - .03) / .1 ** 2, z / .4 ** 2]); at = lambda a, t, h: _seat([x, y, z], n, r * t * math.cos(a) * 1.12, h * r, r * t * math.sin(a) * .92); tip = at(0, .12, .8)
        sh += [S("ell", id=f"cone{i}_{j}", c=at(0, .1 * h, h), r=[r * th, r * w, r * w], rot=sl.rot_to(n), k=.006, color="@shell") for j, (h, th, w) in enumerate(((.02, .2, .97), (.22, .17, .74), (.43, .17, .46)))]
        for j in range(24):                # (ribs run down from the tip to a scalloped rim, side by side: they are the cone)
            a = math.pi * (j + rng.uniform(-.15, .15)) / 12; sh.append(S("tube", id=f"rib{i}_{j}", pts=[at(a, .1, .74) + [r * .05], at(a, .55, .4) + [r * .085], at(a, rng.uniform(.93, .99), .03) + [r * .12]], k=.004, color=("@rib", "@shell")[j % 2]))
        sh.append(S("sphere", id=f"worn{i}", c=tip, r=r * .14, k=.004, kc=.008, color="@tip"))
    for i in range(14): a = rng.uniform(0, 6.28); u = rng.uniform(.5, .88); x, z = .47 * u * math.cos(a), .4 * u * math.sin(a); y = top(x, z); sh.append(S("tube", id=f"barnacle{i}", pts=[[x, y - .005, z, .017], [x, y + .014, z, .008]], k=.003, color="@barnacle"))
    return made("limpet", .22, {"shell": "#8e8672", "rib": "#b0a68c", "tip": "#d6ccb0", "rock": "#62625c", "barnacle": "#cfc8b6"}, [{"name": "common limpet"}, {"name": "green with weed", "shell": "#6e7a54", "rib": "#96a076"}, {"name": "rust-banded", "shell": "#8a6a48", "rib": "#c0a07a"}],
                f"LIMPETS (2027-01-01, {BY}), Patella vulgata: eight of them, 3 to 6 cm, on a stone of the tide line -- each a ribbed, chalky CONE like a Chinese hat, its tip worn pale, ground to fit its one place on the rock so well that no wave shifts it. At high tide it crawls off to graze the weed with the hardest teeth in nature and comes HOME along its own slime before the sea goes out. "
                "Food of the poor since the Stone Age: middens of shells lie along every western coast.", sh, [14000, 3000], cell=.005)


def sl_norm(v): n = math.sqrt(sum(x * x for x in v)); return [x / n for x in v]


def _seat(o, n, u, h, w):
    """the point u forward, h out and w aside on a seat at o whose face looks along n"""
    X = sl_norm([n[1], -n[0], 0]); Z = [X[1] * n[2] - X[2] * n[1], X[2] * n[0] - X[0] * n[2], X[0] * n[1] - X[1] * n[0]]
    return [o[j] + X[j] * u + n[j] * h + Z[j] * w for j in range(3)]


@sp("sea/cowrie", "sea/limpet")
def cowrie():
    def shell(pre, c, turn, flip, when):
        a = math.radians(turn); sg = -1 if flip else 1; at = lambda x, y, z: [c[0] + x * math.cos(a) + z * math.sin(a), c[1] + sg * y, c[2] - x * math.sin(a) + z * math.cos(a)]; o = {"when": when}; rot = lambda b=0: [0, turn + b, 0]
        out = [S("ell", id=pre + "egg", c=at(0, .19, 0), r=[.44, .2, .29], rot=rot(), k=.02, color="@shell", wet=.9, **o), S("ell", id=pre + "egg2", c=at(-.1, .18, 0), r=[.31, .18, .31], rot=rot(), k=.03, color="@shell", wet=.9, **o),
               S("ell", id=pre + "rim", c=at(0, .07, 0), r=[.43, .075, .3], rot=rot(), k=.06, color="@base", wet=.8, **o), S("box", id=pre + "flat", c=at(0, -.1, 0), r=[.6, .102, .5], rot=rot(), op="sub", k=.02, color="@base", **o)]
        for i, (x, z) in enumerate(((.3, .2), (-.25, .23), (-.34, .12), (.1, .28))): out += [S("ell", id=f"{pre}knob{i}{s}", c=at(x, .075, z * s), r=[.07, .05, .05], rot=rot(), k=.05, color="@base", wet=.8, **o) for s in (1, -1)]      # (the money cowrie's humped corners)
        slit = [[x, 0, .035 * math.sin(x * 4.5)] for x in (-.4, -.25, -.1, .05, .2, .33, .41)]
        out.append(S("tube", id=pre + "slit", pts=[at(*p) + [.034] for p in slit], op="sub", k=.006, color="@dark", **o))
        for i in range(14): x = -.33 + .052 * i; z = .035 * math.sin(x * 4.5); out += [S("tube", id=f"{pre}groove{i}{s}", pts=[at(x, -.002, z + s * .03) + [.013], at(x, .002, z + s * .125) + [.005]], op="sub", k=.003, color="@dark", **o) for s in (1, -1)]      # (grooves across either lip leave its rows of teeth)
        out.append(S("tube", id=pre + "ring", pts=[at(.27 * math.cos(t) - .02, .33, .185 * math.sin(t)) + [.03] for t in [2 * math.pi * k / 24 for k in range(25)]], op="paint", kc=.012, color="@ring", when="one")) if when == "one" else None
        rng = random.Random(1)
        out += [S("sphere", id=f"{pre}spot{i}", c=at(.4 * math.cos(q) * u, .12 + .26 * math.sqrt(1 - u * u), .28 * math.sin(q) * u), r=rng.uniform(.03, .055), op="paint", kc=.01, color="@spot", **o) for i, (q, u) in enumerate((rng.uniform(0, 6.28), math.sqrt(rng.uniform(0, .95))) for _ in range(46))]
        return out
    sh = shell("a", [0, 0, 0], 0, False, "one") + shell("b", [0, .39, 0], 0, True, "mouth")
    return made("cowrie", .025, {"shell": "#ece0b8", "base": "#f4eedc", "ring": "#d8a840", "dark": "#5a4630", "spot": "#ece0b8"},
                [{"name": "money cowrie"}, {"name": "money cowrie, white", "shell": "#f2ecd6", "ring": "#e6cc88", "spot": "#f2ecd6"}, {"name": "tiger cowrie", "scale": 3.4, "shell": "#d8c8a4", "ring": "#c89a60", "spot": "#4a3020", "base": "#f2ece0"}],
                f"THE MONEY COWRIE, Monetaria moneta (2027-01-01, {BY}), 25 mm: a glossy porcelain EGG with humped corners, flat below, where a long TOOTHED SLIT is its mouth. Small change for three thousand years: China's first money (the character for wealth is its picture), then India's, and shipped from the Maldives by the ton to West Africa, where a fixed string of them bought salt, cloth "
                "and, in the slavers' time, people; sewn on masks, braided in hair, thrown to tell fortunes. Coats: money, white, the tiger cowrie (Cypraea tigris, 8 cm, dark-spotted). Variant `mouth up`: turned over, as it is strung and cast.", sh, [9000, 2200], cell=.008,
                params={"one": True, "mouth": False}, variants={"mouth up": {"params": {"one": False, "mouth": True}}})


@sp("sea/abalone", "sea/cowrie")
def abalone():
    sh = []; o = {"when": "shut"}; q = {"when": "open"}
    # a flat EAR: whorls that open so fast that nearly all of it is the last one; the small spire far back at one side
    sh += [S("ell", id="ear", c=[.02, .03, 0], r=[.47, .13, .35], k=.02, color="@shell", **o), S("ell", id="whorl", c=[-.24, .08, .12], r=[.2, .09, .17], k=.03, color="@shell", **o), S("ell", id="spire", c=[-.3, .135, .15], r=[.1, .055, .09], k=.02, color="@shellB", **o), S("sphere", id="apex", c=[-.325, .17, .165], r=.035, k=.012, color="@shellB", **o)]
    dome = lambda x, z: max(y + h * math.sqrt(1 - q) for cx, y, cz, a, h, b in ((.02, .03, 0, .47, .13, .35), (-.24, .08, .12, .2, .09, .17), (-.3, .135, .15, .1, .055, .09)) if (q := ((x - cx) / a) ** 2 + ((z - cz) / b) ** 2) < 1)
    def onear(x, z): g = min(1, .94 / max(1e-6, math.hypot((x - .02) / .47, z / .35))); return .02 + (x - .02) * g, z * g
    for i in range(11):                    # (lines of growth, each a wider lip round the spire, and the coarse spiral ribs that cross them)
        f = .22 + .065 * i; ring = [onear(-.3 + .32 * f + .46 * f * math.cos(t), .15 - .15 * f + .33 * f * math.sin(t)) for t in [k * 2 * math.pi / 28 for k in range(29)]]
        sh.append(S("tube", id=f"growth{i}", pts=[[x, dome(x, z) - .004, z, .0085 + .003 * (i % 3 == 0)] for x, z in ring], k=.008, color=("@shell", "@shellB", "@shell", "@weed")[i % 4], **o))
    for i in range(7): w = .55 + .09 * i; sh.append(S("tube", id=f"rib{i}", pts=[[x, dome(x, z) - .002, z, .009] for x, z in (onear(.02 + .46 * w * math.cos(t) - .1 * (1 - w), .34 * w * math.sin(t) + .1 * (1 - w)) for t in [-1.9 + k * .16 for k in range(17)])], k=.008, color=("@shellB", "@shell")[i % 2], **o))
    for i in range(9):                     # THE ROW OF HOLES along one edge, each on its own little chimney, the last five or six open: it breathes through them
        t = i / 8; a = 2.75 - 2.1 * t; x, z = .02 + .395 * math.cos(a), .3 * math.sin(a); y = dome(x, z); r = .016 + .014 * t
        sh.append(S("tube", id=f"chimney{i}", pts=[[x, y - .01, z, r * 1.5], [x, y + .018, z, r]], k=.012, color="@shell", **o))
        if i > 2: sh.append(S("sphere", id=f"hole{i}", c=[x, y + .032, z], r=r * .75, op="sub", k=.003, color="@dark", **o))
    sh.append(S("tube", id="frill", pts=[[.02 + (.452 + .012 * (i % 2)) * math.cos(a), .014, (.335 + .012 * (i % 2)) * math.sin(a), .02] for i, a in ((i, i * 2 * math.pi / 36) for i in range(37))], k=.008, color="@foot", wet=.6, **o))      # (the dark frill of the foot round the rim)
    sh.append(S("box", id="sole", c=[0, -.2, 0], r=[.8, .2, .8], op="sub", k=.004, color="@foot", **o))
    # turned over and empty: a bowl of MOTHER-OF-PEARL
    sh += [S("ell", id="bowl", c=[0, .12, 0], r=[.47, .13, .35], k=.01, color="@shell", **q), S("ell", id="hollow", c=[.02, .165, .01], r=[.435, .135, .315], op="sub", k=.01, color="@nacre", **q), S("box", id="level", c=[0, .36, 0], r=[.7, .2, .6], op="sub", k=.01, color="@nacre", **q),
           S("tube", id="lipIn", pts=[[-.4, .15, -.1, .025], [-.36, .15, .1, .035], [-.2, .15, .25, .03]], k=.03, color="@nacre", **q)]
    for i, (x, z, r, c) in enumerate(((.1, .05, .2, "@green"), (-.15, -.08, .16, "@rose"), (.24, -.1, .14, "@blue"), (-.1, .16, .13, "@blue"), (.28, .12, .1, "@rose"), (-.28, .02, .1, "@green"), (.05, -.2, .1, "@green"))): sh.append(S("ell", id=f"sheen{i}", c=[x, .05, z], r=[r, .08, r * .55], rot=[0, 25 * i, 0], op="paint", kc=.07, color=c, wet=1.0, **q))
    return made("abalone", .15, {"shell": "#8a4e3c", "shellB": "#a87460", "weed": "#6a7a5a", "dark": "#1a1210", "foot": "#2a2420", "nacre": "#cfd8d4", "green": "#8cc8b0", "rose": "#dcaec0", "blue": "#8ab0d8"},
                [{"name": "red abalone"}, {"name": "green ormer", "shell": "#5e6a52", "shellB": "#8a9478", "weed": "#a07a5a"}, {"name": "paua, blue inside", "shell": "#6a6458", "shellB": "#8e8878", "nacre": "#6aa8b8", "green": "#3a9a80", "rose": "#a878b8", "blue": "#2a68b0"}],
                f"THE ABALONE, Haliotis (2027-01-01, {BY}), the sea-ear or ormer, 15 cm: a flat rough EAR of a shell with a row of HOLES along its edge, clamped to the rock by one huge muscle of a foot; weed and lime without, and within a bowl of MOTHER-OF-PEARL in green, rose and blue. Divers pry it off in one breath, the ama of Japan for two thousand years, and dried it was worth silver in China; "
                "the Chumash cut fish-hooks and money from it, the Maori set paua in the eyes of their carvings. Coats: red, green ormer, paua. Variant `empty, turned over`.", sh, [12000, 2600], cell=.006, params={"shut": True, "open": False}, variants={"empty, turned over": {"params": {"shut": False, "open": True}}})


@sp("sea/barnacles", "sea/mussel")
def barnacles():
    rng = random.Random(12); sh = [S("ell", id="crust", c=[0, 0, 0], r=[.41, .016, .37], k=.02, color="@crust"), S("ell", id="crustB", c=[.14, 0, -.12], r=[.27, .014, .28], k=.02, color="@crust"), S("ell", id="crustC", c=[-.17, 0, .12], r=[.26, .015, .27], k=.02, color="@crust")]; put_ = []
    for i in range(2500):                   # (crowded till they touch: the big ones first, the small in the gaps)
        r = max(.022, .062 - .00012 * i); a, u = rng.uniform(0, 6.283), math.sqrt(rng.random()); x, z = .4 * u * math.cos(a), .37 * u * math.sin(a)
        if len(put_) < 74 and all(math.hypot(x - p[0], z - p[1]) > (r + p[2]) * .93 for p in put_): put_.append((x, z, r))
    for i, (x, z, r) in enumerate(put_):
        h = r * rng.uniform(.95, 1.35); t = [rng.uniform(-.12, .12) * r, rng.uniform(-.12, .12) * r]; base_ = rng.uniform(0, 6.28); n = 6 if r > .035 else 0
        sh.append(S("tube", id=f"wall{i}", pts=[[x, .002, z, r * .96], [x + t[0] * .5, h * .5, z + t[1] * .5, r * .74], [x + t[0], h * .92, z + t[1], r * .48]], k=.004, color=("@plate", "@plateB")[i % 3 == 0]))
        for j in range(n): a = base_ + j * 6.283 / n; c, s_ = math.cos(a), math.sin(a); sh.append(S("tube", id=f"plate{i}_{j}", pts=[[x + c * r * .98, .002, z + s_ * r * .98, r * .17], [x + t[0] + c * r * .52, h * 1.12, z + t[1] + s_ * r * .52, r * .1]], k=.003, color="@plate"))       # (six plates like a little volcano's sides)
        sh.append(S("ell", id=f"mouth{i}", c=[x + t[0], h * 1.25, z + t[1]], r=[r * .4, h * .42, r * .3], rot=[0, math.degrees(base_), 0], op="sub", k=.003, color="@dark"))
        if r > .03: sh.append(S("ell", id=f"door{i}", c=[x + t[0], h * .84, z + t[1]], r=[r * .34, r * .16, r * .2], rot=[0, math.degrees(base_), 0], k=.001, color="@door"))      # (and the door shut in its mouth)
    sh.append(S("box", id="sole", c=[0, -.2, 0], r=[.8, .2, .8], op="sub", k=.002, color="@crust"))
    return made("barnacles", .16, {"plate": "#d2ccba", "plateB": "#b8b2a0", "crust": "#9a9686", "dark": "#2c2a26", "door": "#8a8676"}, [{"name": "white"}, {"name": "grey", "plate": "#a8a69a", "plateB": "#8e8c82", "crust": "#76746a"}, {"name": "green with weed", "plate": "#b4b898", "plateB": "#94a078", "crust": "#6a7450"}],
                f"ACORN BARNACLES (2027-01-01, {BY}), Semibalanus balanoides: an ENCRUSTING PATCH of some sixty, 16 cm across, flat beneath, to be laid on a pier's pile, a hull, a rock or a whale -- each a little VOLCANO of six chalky plates with a two-leaved door in its mouth, shut now; under water it opens, and feathery legs comb the sea for food. A shrimp, in truth, that stands on its head and kicks its dinner "
                "into its mouth, as one naturalist put it; Darwin gave them eight years. On a ship's bottom they halved her speed, so hulls were burned, tarred, and from 1780 sheathed in copper.", sh, [16000, 3200], cell=.0055)


@sp("others/sea-cucumber", "others/slug")
def sea_cucumber():
    rng = random.Random(4); sh = []; N = 15; y0 = .115
    prof = lambda u: .125 * (1 - abs(2 * u - 1) ** 3.2) ** .5 + .012; line = lambda u: [.46 - .92 * u, y0 * .9 - .012 * math.sin(6 * u), .045 * math.sin(u * 5.2)]; bone = lambda u: ("fore", "body", "hind")[min(2, int(u * 3))]
    for i in range(N): u = .02 + .96 * i / (N - 1); r = prof(u) * (1 + .05 * (i % 2)); sh.append(S("ell", id=f"trunk{i}", bone=bone(u), c=line(u), r=[.055, r * .88, r], k=.03, color="@skin"))
    sh.append(S("ell", id="solePale", c=[0, -.02, 0], r=[.6, .065, .3], op="paint", kc=.03, color="@under"))
    for row, a in enumerate((20, 62, -20, -62, 92, -92)):       # THE WARTS in rows along the back and sides
        for i in range(11): u = .07 + .083 * i + (.04 if row % 2 else 0) + rng.uniform(-.012, .012); u = min(.95, u); c = line(u); r = prof(u); t = math.radians(a + rng.uniform(-7, 7)); d = [0, math.cos(t), math.sin(t)]; h = rng.uniform(.028, .05) * (1 if abs(a) < 80 else .6); p = [c[0], c[1] + r * .84 * d[1], c[2] + r * .96 * d[2]]; sh.append(S("horn", id=f"wart{row}_{i}", bone=bone(u), pts=[[p[0], p[1] - d[1] * .012, p[2] - d[2] * .012, .02], [p[0], p[1] + d[1] * h * .5, p[2] + d[2] * h * .5, .013], [p[0] + rng.uniform(-.008, .008), p[1] + d[1] * h, p[2] + d[2] * h, 0]], color="@wart", tip="@tip", tipAt=.5))
    for i in range(24): u = .06 + .9 * (i // 2) / 11; c = line(u); s = 1 if i % 2 else -1; sh.append(S("tube", id=f"foot{i}", bone=bone(u), pts=[[c[0], .035, c[2] + s * prof(u) * .62, .012], [c[0] + .004, .006, c[2] + s * prof(u) * .78, .011]], k=.006, color="@under"))      # (tube feet)
    for i in range(12):                    # the crown of mop-like feelers round the mouth, dabbing the mud
        a = 2 * math.pi * i / 12; c = line(0); y, z = .05 * math.cos(a), .06 * math.sin(a); e = [c[0] + .085, max(.018, c[1] - .03 + y * 1.6), c[2] + z * 1.7]; sh.append(S("tube", id=f"feeler{i}", bone="fore", pts=[[c[0] - .01, c[1] - .01 + y * .6, c[2] + z * .6, .01], [c[0] + .05, c[1] - .02 + y, c[2] + z * 1.15, .009], e + [.008]], k=.004, color="@under"))
        for j in range(4): b = a + (j - 1.5) * .5; sh.append(S("ell", id=f"mop{i}_{j}", bone="fore", c=[e[0] + .012, max(.012, e[1] + .013 * math.cos(b)), e[2] + .015 * math.sin(b)], r=[.01, .01, .01], k=.004, color="@wart"))
    sh.append(S("box", id="sole", c=[0, -.2, 0], r=[.8, .2, .8], op="sub", k=.006, color="@under"))
    sway = lambda ph: {"axis": "y", "deg": 6, "speed": .12, "phase": ph}
    return made("sea-cucumber", .24, {"skin": "#4a4436", "under": "#9a8a68", "wart": "#5e5644", "tip": "#c8a860"}, [{"name": "Japanese, olive-brown"}, {"name": "Japanese, red", "skin": "#7a3a28", "wart": "#94503a", "tip": "#d8a880", "under": "#c09878"}, {"name": "black (Mediterranean)", "skin": "#262320", "wart": "#36312c", "tip": "#8a7a60", "under": "#6a5e4c"}, {"name": "leopard", "skin": "#8a7a5c", "wart": "#3a2c20", "tip": "#e0cc9c", "under": "#c8b890"}],
                f"THE SEA CUCUMBER (2027-01-01, {BY}), Apostichopus japonicus, 24 cm: no slug and no plant but a STARFISH'S COUSIN drawn out to a sausage, lying on the sea bed from the shallows to the deepest trench -- a leathery body set with rows of WARTS, hundreds of tube feet beneath, at the one end a crown of mop-headed FEELERS with which it eats mud and leaves clean sand. Seized, it throws out its own guts and grows new ones. "
                "Dried it is TREPANG, hai shen, the ginseng of the sea: for it Makassar's praus sailed to Australia each monsoon long before the English, and no Chinese banquet was whole without it.", sh, [13000, 2800], cell=.0055, rig=[("fore", "body", [.15, .1, 0], sway(0)), ("hind", "body", [-.15, .1, 0], sway(2.2))])


if __name__ == "__main__": main()
