# deeptime.py (2027-01-01) [hesperornis elasmosaurus tanystropheus nothosaurus scutosaurus ichthyostega acanthostega pederpes diplocaulus]: nine long
# dead, whose rig or way of life is not their nearest shape's (l5lib.py): a bird without wings, necks drawn out, the first feet
import random
from l5lib import *
NOTE = f"(2027-01-01, {BY}) -- EXTINCT: "


def reach(d, x0, k, last, rise=0.0, thin=1.0, chain=()):
    """the neck from x0 on k times as long: the shapes of `last` (the neck's own bones) drawn out, what the head carries moved along, `rise` up at the
    end; `chain`: the parts whose own place along the neck grows with it, x0 being the first one's place"""
    HEAD = ("head", "jaw", "tongue"); hx = {}

    def far(p): x = x0 + (p[0] - x0) * k if p[0] > x0 else p[0]; return [x, p[1] + rise * min(1, max(0, (x - x0) / L)) ** 1.3, p[2]]
    at = {}; [at.__setitem__(p["id"], [p["pos"][i] + (at[p["parent"]][i] if p.get("parent") else 0) for i in range(3)]) for p in d["parts"]]
    L = (at["head"][0] - x0) * k; new = far(at["head"]); move_ = [new[i] - at["head"][i] for i in range(3)]; old = dict(at); at = {i: (far(p) if i in chain else [p[j] + move_[j] for j in range(3)] if i in HEAD else p) for i, p in at.items()}
    for p in d["parts"]:
        if p.get("parent") and (p["id"] in chain or p["id"] in HEAD or p["parent"] in chain or p["parent"] in HEAD): p["pos"] = [at[p["id"]][j] - at[p["parent"]][j] for j in range(3)]
    for s in shapes(d):
        if s.get("bone") in HEAD: map_shape(s, lambda p: [p[j] + move_[j] for j in range(3)])
        elif s.get("bone") in last and "pts" in s: s["pts"] = [[*q, *([p[3] * (thin if p[0] > x0 else 1)] if len(p) > 3 else []), *p[4:]] for s_ in [s] for p, q in zip(s["pts"], curve([far(p[:3]) for p in s["pts"]], len(s["pts"]) - 1))]
    for q in ("at", "from"): e = d["sculpt"]["eyes"]; e[q] = [e[q][j] + move_[j] for j in range(3)]
    return move_


def coats(d, *rows): d["coats"] = [{"name": rows[0][0]}, *({"name": n, **c} for n, c in rows)]


# ---- of the sea --------------------------------------------------------------------------------------------------------
@sp("birds/hesperornis", "birds/loon")
def hesperornis():
    d = base("birds/loon"); d["flags"].pop("flight", None); d["flags"]["shy"] = 2; d["flags"]["swim"]["depth"] = .07
    drop(d, "^sp(sec|cov|gcov|prim|pcov)$", "^wing", "^chk", "^neckS", "^chin$", "^foreN$"); gone = {p["id"] for p in d["parts"] if re_wing(p["id"])}; d["parts"] = [p for p in d["parts"] if p["id"] not in gone]; d["sculpt"]["shape"] = [s for s in shapes(d) if s.get("bone") not in gone]
    grow(d, "trunk", 1.06, .95, .95); grow(d, "belly", 1.05, 1, 1); s = shape(d, "upperBill"); o = s["pts"][0][:2]
    for i in ("upperBill", "lowerBill"): s = shape(d, i); s["pts"] = [[o[0] + (p[0] - o[0]) * 1.3, o[1] + (p[1] - o[1]) * 1.1, p[2], p[3] * .95, *p[4:]] for p in s["pts"]]
    P = shape(d, "lowerBill")["pts"]; x0, x1 = P[0][0], P[-1][0]
    for i in range(12): t = .12 + .066 * i; x = x0 + (x1 - x0) * t; y = P[0][1] + (P[-1][1] - P[0][1]) * t; z = .0078 * (1 - t) ** .8; add(d, horned(f"tooth{i}", [[x, y + .004, z, .0011], [x - .001, y - .003, z * 1.05, 0]], "@tooth", sides=4)); add(d, horned(f"toothL{i}", [[x + .003, y - .003, z * .95, .0011], [x + .002, y + .0035, z, 0]], "@tooth", sides=4))
    recolor(d, back="#3a4046", under="#e8e6de", rump="#3a4046", vent="#e8e6de", neck="#454c52", head="#33393f", crown="#2c3237", cheek="#3d444a", throat="#dcdad2", thigh="#3a4046", bill="#6a6458", billLo="#7a7466", leg="#5a564c", tail="#2e3338", tailTip="#2e3338", eye="#c8502a", tooth="#efe9d6")
    coats(d, ("slate",  {}), ("brown", {"back": "#54463a", "rump": "#54463a", "neck": "#5e5044", "head": "#483a30", "crown": "#3e3128", "cheek": "#54463a", "thigh": "#54463a"}))
    d["_about"] = "HESPERORNIS " + NOTE + "the western bird of the inland sea that lay over Kansas 84 to 78 million years ago, 1.8 m long: a diver like the loon, from whose body it is made at 2.7, but WITHOUT WINGS, only a splinter of an arm being left, rowing with great lobed feet set so far back that on land it could only push itself along on its belly; and in the long bill TEETH, for it is a bird of the dinosaurs' day. Mosasaurs ate it. Coats: slate; brown."
    return resized(d, 2.7)


def re_wing(i): return i.startswith(("wing", "ws", "wpad"))


@sp("sea/elasmosaurus", "sea/plesiosaurus")
def elasmosaurus():
    d = base("sea/plesiosaurus"); reach(d, .18, 2.55, ("neck1", "neck2", "neck3", "neck4"), rise=-.1, thin=1.12, chain=("neck1", "neck2", "neck3", "neck4"))
    for s in shapes(d):
        if s.get("bone") == "neck1": s["pts"] = [[*p[:3], max(p[3], .19 - .02 * i), *p[4:]] for i, p in enumerate(s["pts"])]
    recolor(d, body="#48545a", belly="#ccc8b4"); coats(d, ("blue-grey", {}), ("dark", {"body": "#343a3e", "belly": "#b4b2a4"}), ("sand", {"body": "#7a7258", "belly": "#d8cfb0"}))
    d["_about"] = "ELASMOSAURUS " + NOTE + "the longest neck in the sea, 11 m in all and more than HALF OF IT NECK, seventy-two bones of it, with a small head of fangs like a trap at the far end; western inland sea of North America, 80 million years ago. From the plesiosaurus's rig, its four neck joints drawn out, at 2.05. It flew under water on four paddles and let the head come down out of the dark into the shoals. When Cope first put it together in 1868 he set the head on the tail, and never lived it down. Coats: blue-grey; dark; sand."
    return resized(d, 2.05)


@sp("dinosaurs/nothosaurus", "dinosaurs/lystrosaurus")
def nothosaurus():
    d = base("others/monitor"); d["flags"].update(shore=True, shy=1.5); d["params"] = {}; drop(d, "^pz", "^tongue", "^fork", "^claw", "^ear$", "^keel$")
    reach(d, .29, 2.0, ("nape",), thin=.95, chain=()); H = shape(d, "headM")["c"]; drop(d, "^jowl$", "^snout$", "^naris$", "^mouth$", "^brow$"); over(d, "headM", r=[.062, .02, .034], rot=[0, 0, 0]); E = lambda id, x, y, r, col="@head", **kw: add(d, {"id": id, "type": "ell", "bone": "head", "c": [H[0] + x, H[1] + y, 0], "r": r, "k": .008, "color": col, **kw})
    E("snoutB", .07, -.006, [.062, .0125, .0185]); E("snoutT", .118, -.008, [.026, .0115, .018]); over(d, "chin", c=[H[0] + .045, H[1] - .02, 0], r=[.1, .0085, .021]); add(d, {"id": "nostril", "type": "ell", "op": "sub", "bone": "head", "c": [H[0] + .07, H[1] + .006, .009], "r": [.005, .003, .003], "k": .001, "color": "@mouth", "mirror": True})
    add(d, {"id": "lips", "type": "tube", "op": "paint", "bone": "head", "color": "@mouth", "kc": .0006, "mirror": True, "pts": [[H[0] + .143, H[1] - .014, .003, .0015], [H[0] + .125, H[1] - .0145, .0165, .0015], [H[0] + .07, H[1] - .0145, .0195, .0015], [H[0] + .0, H[1] - .0145, .031, .0015]]})
    for i in range(13): x = H[0] + .138 - .0095 * i; z = .006 + .0026 * min(i, 4); L = .017 if i < 5 else .01; add(d, horned(f"tU{i}", [[x, H[1] - .011, z, .0019], [x + .003, H[1] - .011 - L, z + .004, 0]], "@tooth", sides=5)); add(d, horned(f"tL{i}", [[x - .0045, H[1] - .018, z, .0019], [x - .001, H[1] - .018 + L * .8, z + .0045, 0]], "@tooth", sides=5))
    e = d["sculpt"]["eyes"]; e["at"] = [H[0] + .022, H[1] + .0125, .0235]; e["from"] = [H[0] + .02, H[1] + .008, 0]; e["r"] = .007
    for s in shapes(d):                    # (webbed hands and feet, and a tail flattened to scull with)
        if s["id"] in ("palm", "sole"): s["r"] = [s["r"][0] * 1.5, s["r"][1] * .8, s["r"][2] * 1.5]
    for leg, foot, n in (("legFLl", "finger", "webF"), ("legHLl", "toe", "webH")): T = [shape(d, f"{foot}{i}")["pts"] for i in range(1, 6)]; r = shape(d, leg)["pts"][-1]; add(d, {"id": n, "type": "fin", "bone": leg, "color": "@web", "mirror": True, "root": [[*T[0][0][:3]], [*T[2][0][:3]], [*T[4][0][:3]]], "edge": [[*p[3][:3], 1] for p in T]})
    s = shape(d, "tail"); n = len(s["pts"]); s["pts"] = [[*p[:3], p[3], 1 + 1.1 * math.sin(math.pi * min(1, i / n * 1.1)) ** 2] for i, p in enumerate(s["pts"])]
    recolor(d, back="#5c6456", head="#606856", limb="#565e50", belly="#c8c4a4", chin="#c0bc9c", tooth="#ece6d0", web="#4c5446", eye="#b0903a"); d["colors"].pop("spot", None); coats(d, ("olive", {}), ("brown", {"back": "#6a543c", "head": "#6e5840", "limb": "#624e38", "web": "#56442f", "belly": "#d0bc98"}))
    d["_about"] = "NOTHOSAURUS " + NOTE + "the seal of the Muschelkalk sea, which covered Germany 240 to 210 million years ago, 3 m here: a long-necked lizard shape with WEBBED HANDS AND FEET, a tail flattened for sculling, and a long FLAT HEAD whose needles of teeth stand out and cross like the fingers of two hands. It fished along the shore and lay on the rocks between; the plesiosaurs came of its kin. From the monitor's rig, the neck twice as long, at 1.9. Coats: olive; brown."
    return resized(d, 1.9)


@sp("dinosaurs/tanystropheus", "dinosaurs/nothosaurus")
def tanystropheus():
    d = base("others/monitor"); d["flags"].update(shore=True, shy=1.5); d["params"] = {}; drop(d, "^pz", "^tongue", "^fork", "^keel$", "^ear$")
    for s in shapes(d):                    # (a small head on a long thin neck, a short tail)
        if s.get("bone") == "head": map_shape(s, lambda p: [.48 + (p[0] - .48) * .8, .125 + (p[1] - .125) * .8, p[2] * .75], .78)
        if s["id"] == "tail": s["pts"] = [[-.17 + (p[0] + .17) * .72, *p[1:]] for p in s["pts"]]
    for q in ("at", "from"): e = d["sculpt"]["eyes"]; e[q] = [.48 + (e[q][0] - .48) * .8, .125 + (e[q][1] - .125) * .8, e[q][2] * .75]
    for p in d["parts"]:
        if p["id"] in ("caud2", "caud3", "caud4"): p["pos"] = [p["pos"][0] * .72, *p["pos"][1:]]
    s = shape(d, "neck"); s["pts"] = [[.25, .102, 0, .046], [.29, .106, 0, .041], [.32, .11, 0, .034], [.35, .113, 0, .029], [.38, .117, 0, .0265], [.41, .121, 0, .025], [.44, .123, 0, .024], [.48, .125, 0, .0235]]
    reach(d, .29, 7.4, ("nape",), rise=.3, chain=()); P = shape(d, "neck")["pts"]; pale = curve([[*p[:3], p[3]] for p in P], 15)
    for i, p in enumerate(pale[2:-1]): paints(d, f"band{i}", "sphere", "@band", .004, bone="nape", c=[p[0], p[1] + p[3] * .9, 0], r=p[3] * .95)
    H = shape(d, "headM")["c"]
    for i in range(7): x = H[0] + .06 - .009 * i; add(d, horned(f"tU{i}", [[x, H[1] - .013, .008 + .0013 * i, .0016], [x + .002, H[1] - .025, .010 + .0013 * i, 0]], "@tooth", sides=5))
    recolor(d, back="#7a7448", head="#7e7850", limb="#706a42", belly="#d8d0a4", chin="#d4cc9e", band="#4e4a2c", tooth="#ece6d0", eye="#b8782a"); d["colors"].pop("spot", None)
    coats(d, ("olive", {}), ("grey", {"back": "#686c68", "head": "#6c706c", "limb": "#5e625e", "band": "#444846", "belly": "#ccccc0"}), ("russet", {"back": "#84583a", "head": "#885e40", "limb": "#785036", "band": "#54341f", "belly": "#dcc49c"}))
    d["_about"] = "TANYSTROPHEUS " + NOTE + "the absurdity of the Triassic, from Monte San Giorgio on Lake Lugano, 242 million years ago, 5 m long: three metres of it a STIFF NECK of only thirteen bones, each as long as a forearm and thin as a tent pole, before a body no bigger than a dog's; the first finds were taken for the finger bones of a flying reptile. It stood in the shallows, or lay on the shore, and let the small toothed head swing out over the fish like an angler's rod; two necks have been found bitten through. From the monitor's rig, at 2.1. Coats: olive; grey; russet."
    return resized(d, 2.1)


def paints(d, id, kind, color, kc, **kw): return add(d, {"id": id, "type": kind, "op": "paint", "color": color, "kc": kc, **kw})


# ---- of the land ---------------------------------------------------------------------------------------------------------
@sp("dinosaurs/scutosaurus", "dinosaurs/tanystropheus")
def scutosaurus():
    d = base("dinosaurs/estemmenosuchus"); drop(d, *(s["id"] for s in shapes(d) if s.get("bone") == "head" and s["id"] not in ("neckH", "jawAngle")), "^stripe"); rng = random.Random(5)
    for i, f in (("trunk", (1, 1.16, 1.2)), ("chest", (1, 1.1, 1.22)), ("hips", (1.02, 1.22, 1.3)), ("belly", (1, 1.1, 1.2))): grow(d, i, *f)
    for s in shapes(d):                    # (legs like posts, and a short tail)
        if s["id"] in ("legFLu", "legFLl", "legHLu", "legHLl"): s["pts"] = [[*p[:3], p[3] * 1.22] for p in s["pts"]]
        if str(s.get("bone", "")).startswith("caud"): map_shape(s, lambda p: [-.45 + (p[0] + .45) * .62, p[1], p[2]])
    for p in d["parts"]:
        if p["id"] in ("caud2", "caud3", "caud4"): p["pos"] = [p["pos"][0] * .62, *p["pos"][1:]]
    E = lambda id, c, r, k=.04, col="@head", rot=None, **kw: add(d, {"id": id, "type": "ell", "bone": "head", "c": c, "r": r, "k": k, "color": col, **({"rot": rot} if rot else {}), **({"mirror": True} if c[2] else {}), **kw})
    E("cranium", [1.16, .78, 0], [.19, .125, .16]); E("face", [1.31, .7, 0], [.13, .12, .115], rot=[0, 0, -18]); E("muzzle", [1.4, .655, 0], [.06, .085, .085]); E("jaw", [1.2, .585, 0], [.2, .055, .115], col="@jaw"); E("brow", [1.22, .87, .1], [.075, .028, .035], k=.02)
    E("flange", [1.06, .68, .175], [.11, .15, .05], k=.03, rot=[0, -18, -12]); E("flangeLow", [1.07, .55, .19], [.08, .07, .035], k=.03); E("horn0", [1.1, .47, .165], [.026, .055, .024], k=.015, col="@horn")     # (the cheeks grown out into shields, hung with knobs)
    for i, (x, y, z, r) in enumerate(((.96, .72, .215, .03), (.95, .64, .225, .032), (.98, .56, .225, .03), (1.05, .5, .215, .026), (1.0, .8, .185, .026), (1.13, .6, .2, .022))): E(f"knob{i}", [x, y, z], [r, r, r * .9], k=.012, col="@horn")
    E("noseBoss", [1.42, .745, 0], [.04, .035, .035], k=.015, col="@horn"); E("naris", [1.445, .695, .045], [.016, .014, .014], k=.006, col="@mouth", op="sub")
    add(d, {"id": "mouth", "type": "tube", "bone": "head", "op": "sub", "pts": [[1.46, .61, .01, .006], [1.42, .612, .075, .006], [1.32, .618, .108, .006], [1.2, .62, .13, .005]], "k": .006, "color": "@mouth", "mirror": True})
    top = shape(d, "trunk"); c, r = top["c"], top["r"]
    for i in range(54):                    # (bones in the hide: cones in rows along the back, buttons over the flanks)
        x = rng.uniform(-.42, .68) if i > 21 else .72 - .11 * (i // 2); row = i < 22; a = math.radians(78 if row else rng.uniform(5, 62)); q = math.sqrt(max(.05, 1 - ((x - c[0]) / (r[0] * 1.1)) ** 2)); y, z = c[1] + r[1] * q * math.sin(a), r[2] * q * math.cos(a) * (.55 if row else 1)
        if row and i % 2: continue
        add(d, {"id": f"scute{i}", "type": "ell", "c": [x, y + (.01 if row else 0), max(.03, z)], "r": [.034, .024, .03] if row else [.024, .024, .018], "k": .012, "color": "@scute", "mirror": True})
    d["sculpt"]["eyes"].update(at=[1.27, .805, .108], r=.023); d["sculpt"]["eyes"]["from"] = [1.27, .805, 0]; d["sculpt"]["mesh"]["focus"] = {"head": 2}
    recolor(d, back="#6e6250", head="#6a5e4c", limb="#5e5444", jaw="#7e725e", belly="#9c8f78", horn="#8a7e66", scute="#57503f", stripe=None); coats(d, ("mud brown", {}), ("grey", {"back": "#62625c", "head": "#5e5e58", "limb": "#52524c", "scute": "#484842", "belly": "#8e8e84"}), ("rust", {"back": "#80583c", "head": "#7a543a", "limb": "#6c4a34", "scute": "#5c3c28", "belly": "#a88464"}))
    d["_about"] = "SCUTOSAURUS, a PAREIASAUR " + NOTE + "the cattle of the late Permian, 252 million years ago, from the banks of the northern Dvina in Russia, 2.5 m and more than a ton: a great gut on legs like gateposts, the back set with BONY BUTTONS in rows, and a blunt head whose CHEEKS GROW OUT INTO KNOBBED SHIELDS; it cropped rough leaves with small teeth like a tree's. It lived beside the sabre-toothed gorgonopsians and went with them in the worst dying of all. From the estemmenosuchus's rig. Coats: mud brown; grey; rust."
    return resized(d, .98)


# ---- and one that lives ------------------------------------------------------------------------------------------------
@sp("sea/sea-squirt", "sea/sea-anemone")
def sea_squirt():
    from shells import made, S, chain
    sh = []; VASES = [(0, 0, .5, .125, 4), (.19, .1, .36, .1, 14), (-.17, .12, .41, .105, -12), (.06, -.19, .31, .09, 8), (-.15, -.14, .25, .08, -16)]
    for i, (x, z, h, w, lean) in enumerate(VASES):       # (a vase, its open mouth at the top and a second, lower, at the side)
        q = math.tan(math.radians(lean)); at = lambda u: [x + q * u * h, .06 + u * h, z]; m = at(1); s = -1 if lean < 0 else 1
        sh += [S("tube", id=f"vase{i}", pts=[[*at(u), w * f] for u, f in ((-.1, .6), (.15, .78), (.45, 1), (.7, .86), (.9, .55), (1, .5))], k=.02, color="@tunic"), S("tube", id=f"siphon{i}", pts=[[*at(.62), w * .5], [at(.74)[0] + s * w * .95, at(.76)[1], z, w * .42], [at(.8)[0] + s * w * 1.35, at(.87)[1], z, w * .36]], k=.03, color="@tunic")]
        for j, (c, r) in enumerate(((m, w * .5), ([at(.8)[0] + s * w * 1.35, at(.87)[1], z], w * .36))):
            sh += [S("sphere", id=f"rim{i}_{j}", c=[c[0], c[1] + r * .35, c[2]], r=r * 1.12, k=.001, kc=.006, color="@rim", op="paint"), S("tube", id=f"hole{i}_{j}", pts=[[c[0], c[1] + r * 1.5, z, r * .62], [c[0], c[1] - r * 1.1, z, r * .45]], k=.006, kc=.004, color="@inside", op="sub")]
        for j in range(5): a = j * 1.257 + i; sh.append(S("tube", id=f"band{i}_{j}", pts=[[at(u)[0] + math.cos(a) * w * f, at(u)[1], z + math.sin(a) * w * f, w * .07] for u, f in ((.1, .78), (.45, 1.0), (.75, .8), (.92, .54))], k=.001, kc=.004, color="@band", op="paint"))
    sh += [S("ell", id="rock", c=[0, .0, 0], r=[.4, .12, .36], k=.02, kc=.004, color="@rock"), S("ell", id="rockB", c=[.15, .0, .08], r=[.27, .1, .25], k=.02, kc=.004, color="@rock"), S("box", id="floor", c=[0, -.2, 0], r=[.8, .2, .8], op="sub", k=.004, color="@rock")]
    return made("sea-squirt", .24, {"tunic": "#b9cfa8", "rim": "#e8d84a", "band": "#93b08c", "inside": "#5a6a48", "rock": "#5c5a52"},
                [{"name": "yellow-lipped glass"}, {"name": "red", "colors": {"tunic": "#c2402c", "rim": "#e0694a", "band": "#a03020", "inside": "#54140e"}}, {"name": "blue", "colors": {"tunic": "#3c5cae", "rim": "#a8c4ec", "band": "#2c4690", "inside": "#141e48"}}],
                "SEA SQUIRTS (2027-01-01), a clump of five on a stone, 12 cm high: vases of a jelly-like coat with TWO MOUTHS, one at the top drawing water in, one at the side letting it out, and a jet from both when touched. It looks like a plant or a sponge and is the nearest relation the backboned animals have: its larva is a tadpole with a rod along the back, which swims for a day, glues its head to a rock, and digests its own brain. All seas, harbour walls and rocks; eaten in Korea, Japan, Chile and Marseille. Coats: yellow-lipped glass; red; blue.", sh, [9000, 2600])


# ---- the first feet --------------------------------------------------------------------------------------------------------
def footed(d, n, fore=True, size=1.0):
    """the fish's paired fins made feet: a broad sole with n toes in a fan, pointing back and out as an oar does"""
    drop(d, "^pectoral$", "^pelvic$")
    for leg, back, on in (("legFLl", 20 if fore else 60, "hand"), ("legHLl", 75, "foot")):
        a = shape(d, leg)["pts"][-1]; c = [a[0] + (.02 if leg == "legFLl" and fore else -.03), .016, a[2] + .022]; add(d, {"id": on, "type": "ell", "bone": leg, "c": c, "r": [.038 * size, .014, .032 * size], "k": .012, "color": "@limb", "mirror": True})
        for i in range(n): t = math.radians(-back + (i - (n - 1) / 2) * 118 / n); L = (.085 - .006 * abs(i - n * .45)) * size; u = [math.cos(t), math.sin(t)]; u = [math.sin(math.radians(90 - back) + (i - (n - 1) / 2) * math.radians(118 / n)), math.cos(math.radians(90 - back) + (i - (n - 1) / 2) * math.radians(118 / n))]; add(d, {"id": f"{on}T{i}", "type": "tube", "bone": leg, "k": .006, "color": "@limb", "mirror": True, "pts": [[c[0] + u[0] * .02, .015, c[2] + u[1] * .02, .0105 * size], [c[0] + u[0] * L * .6, .0125, c[2] + u[1] * L * .6, .009 * size], [c[0] + u[0] * L, .008, c[2] + u[1] * L, .0055 * size]]})


def blunt(d, k, wide=1.0, high=1.0):
    """the flat spade of a head drawn in to k of its length"""
    for s in shapes(d):
        if s.get("bone") == "head": map_shape(s, lambda p: [.55 + (p[0] - .55) * k, .13 + (p[1] - .13) * high, p[2] * wide]); (isinstance(s.get("r"), list) and s.__setitem__("r", [s["r"][0] * (k + .12), s["r"][1] * high, s["r"][2] * wide]))
    for q in ("at", "from"): e = d["sculpt"]["eyes"]; e[q] = [.55 + (e[q][0] - .55) * k, .13 + (e[q][1] - .13) * high, e[q][2] * wide]


@sp("others/ichthyostega", "others/tiktaalik")
def ichthyostega():
    d = base("others/tiktaalik"); blunt(d, .78, .98, 1.18); footed(d, 7, size=1.1)
    for i, f in (("trunkF", (1, 1.25, 1.15)), ("trunkM", (1, 1.28, 1.18)), ("trunkR", (1, 1.2, 1.15))): grow(d, i, *f)
    for i in ("legFLu", "legFLl"): s = shape(d, i); s["pts"] = [[*p[:3], p[3] * 1.3] for p in s["pts"]]
    recolor(d, back="#5a5a42", head="#54543c", limb="#5e5a42", belly="#c4b48c", speck="#33321f"); coats(d, ("olive, dark-flecked", {}), ("brown", {"back": "#6a5238", "head": "#634c34", "limb": "#6a543c", "speck": "#3a2a1a", "belly": "#ccb48c"}))
    d["_about"] = "ICHTHYOSTEGA " + NOTE + "the four-footed fish of Greenland, 365 million years ago, 1.5 m: from the tiktaalik, its fins become LEGS, the hind ones paddles of SEVEN TOES, ribs broad and overlapping like a barrel's staves to hold the body up out of the water, a fish's tail with its fin still behind. It could not walk as a newt does; it hauled itself over the mud on its strong arms like a seal or a mudskipper. Found in 1929 by expeditions that had gone to look for something else. Coats: olive; brown."
    return resized(d, .76)


@sp("others/acanthostega", "others/ichthyostega")
def acanthostega():
    d = base("others/tiktaalik"); blunt(d, .82, .9); footed(d, 8, fore=False, size=.95); s = shape(d, "tail"); n = len(s["pts"]); s["pts"] = [[*p[:3], p[3], p[4] * (1 + .7 * math.sin(math.pi * i / n))] for i, p in enumerate(s["pts"])]
    for i in ("trunkF", "trunkM", "trunkR"): grow(d, i, 1, .95, .88)
    for i in range(3): x = .525 - .025 * i; paints(d, f"gill{i}", "ell", "@mouth", .002, bone="nape", c=[x, .135, .11], r=[.0045, .04, .05], mirror=True)
    recolor(d, back="#4e5a3a", head="#4a5436", limb="#56603c", belly="#c0bc88", speck="#26301c"); coats(d, ("weed green", {}), ("yellow-brown", {"back": "#7a6a3c", "head": "#706036", "limb": "#786a40", "speck": "#43361c", "belly": "#d0c290"}))
    d["_about"] = "ACANTHOSTEGA " + NOTE + "60 cm, from the same red hills of Greenland as Ichthyostega, 365 million years ago: LEGS WITH EIGHT TOES that could not carry it on land, GILLS like a fish's, a tall tail fin. It showed that feet were made in the water, for pushing through weed in choked rivers, long before anyone walked out on them, and that five fingers were not the first number tried. Coats: weed green; yellow-brown."
    return resized(d, .31)


@sp("others/pederpes", "others/acanthostega")
def pederpes():
    d = base("others/giant-salamander"); d["params"] = {}; drop(d, "^blotch", "^pz", "^costal", "^flankFold", "^jaw$", "^lidUp", "^naris")
    for s in shapes(d):                    # (a head higher than broad; the body off the ground on stronger legs)
        if s.get("bone") == "head": map_shape(s, lambda p: [p[0], p[1], p[2] * .6]); (isinstance(s.get("r"), list) and s["type"] == "ell" and s.__setitem__("r", [s["r"][0] * .95, s["r"][1] * 1.6, s["r"][2] * .56]))
        if s["id"] in ("legFLu", "legFLl", "legHLu", "legHLl"): s["pts"] = [[*p[:3], p[3] * 1.2] for p in s["pts"]]
    for i, f in (("trunkF", (1, 1.25, .9)), ("trunkM", (1, 1.25, .92)), ("trunkR", (1, 1.2, .9)), ("neck", (1, 1.1, .68))): grow(d, i, *f)
    add(d, {"id": "jawline", "type": "tube", "bone": "head", "op": "paint", "color": "@mouth", "kc": .002, "mirror": True, "pts": [[.635, .083, .004, .004], [.6, .08, .046, .004], [.53, .078, .068, .004], [.45, .08, .078, .004]]}); add(d, {"id": "brow", "type": "ell", "bone": "head", "c": [.5, .148, .04], "r": [.04, .014, .02], "k": .012, "color": "@head", "mirror": True})
    e = d["sculpt"]["eyes"]; e["at"] = [.505, .135, .055]; e["from"] = [.5, .12, 0]; e["r"] = .0135
    recolor(d, back="#6a5a3e", head="#64543a", limb="#665640", belly="#b8a47c", eye="#b8862a"); coats(d, ("brown", {}), ("grey-green", {"back": "#55604a", "head": "#505a44", "limb": "#56604a", "belly": "#a8ac8c"}))
    d["_about"] = "PEDERPES " + NOTE + "1 m, from Dumbarton in Scotland, 350 million years ago: the FIRST KNOWN FOOT MADE FOR WALKING, its toes turned FORWARD instead of out to the side, on a beast with a high narrow head like a crocodile's turned on edge. It stands almost alone in a gap of twenty million years from which hardly any bones of land animals are known. It lay in a drawer for thirty years as a fish until someone freed the legs from the stone. Coats: brown; grey-green."
    return resized(d, .74)


@sp("others/diplocaulus", "others/pederpes")
def diplocaulus():
    d = base("others/giant-salamander"); d["params"] = {}; drop(d, "^blotch", "^pz", "^lidUp", "^jaw$", "^naris", "^cutChin$")
    over(d, "headM", c=[.47, .082, 0], r=[.105, .034, .13]); over(d, "snout", c=[.545, .078, 0], r=[.06, .026, .085]); 
    add(d, {"id": "boom", "type": "tube", "bone": "head", "k": .03, "color": "@head", "mirror": True, "pts": [[.49, .084, .04, .04], [.445, .084, .12, .043], [.38, .083, .19, .038], [.315, .082, .245, .028], [.262, .081, .27, .013]]})
    add(d, {"id": "rim", "type": "tube", "op": "paint", "bone": "head", "color": "@mark", "kc": .006, "mirror": True, "pts": [[.36, .11, .1, .012], [.33, .11, .19, .012], [.27, .105, .265, .01]]})
    add(d, {"id": "jawline", "type": "tube", "bone": "head", "op": "paint", "color": "@mouth", "kc": .002, "mirror": True, "pts": [[.603, .07, .004, .004], [.58, .07, .05, .004], [.53, .068, .088, .004]]})
    e = d["sculpt"]["eyes"]; e["at"] = [.545, .1, .036]; e["from"] = [.54, .08, .03]; e["r"] = .011
    for i in ("trunkF", "trunkM", "trunkR"): grow(d, i, 1, .85, 1.08)
    for i in ("legFLu", "legFLl", "legHLu", "legHLl"): s = shape(d, i); s["pts"] = [[*p[:3], p[3] * .72] for p in s["pts"]]
    recolor(d, back="#5e5440", head="#645a44", limb="#5a503e", belly="#b4a684", mark="#8a7a54", eye="#a8842e"); coats(d, ("mud", {}), ("dark", {"back": "#3e3a32", "head": "#423e36", "limb": "#3c3830", "mark": "#6a6248", "belly": "#8e8468"}), ("rust", {"back": "#7a5234", "head": "#80583a", "limb": "#704c32", "mark": "#a8824e", "belly": "#c4a47c"}))
    d["_about"] = "DIPLOCAULUS " + NOTE + "the BOOMERANG HEAD, 1 m, a salamander-like amphibian of the ponds and rivers of Texas, 290 to 270 million years ago: the back corners of the skull grow out into two flat HORNS, in all as wide as the body is long, perhaps to lift it in the current like a wing, perhaps so that nothing could swallow it. Weak legs, a flat body, eyes looking up: it lay on the bottom and waited; in dry years it dug itself into the mud, and there some were eaten, head first, by Dimetrodon. Coats: mud; dark; rust."
    return resized(d, .78)


if __name__ == "__main__": main()
