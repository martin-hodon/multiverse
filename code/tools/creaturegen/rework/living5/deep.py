# deep.py (2027-01-01) [edmontosaurus patagotitan lystrosaurus]: three of deep time, from their nearest kin's sculpt and rig (l5lib.py)
from l5lib import *


@sp("dinosaurs/edmontosaurus", "dinosaurs/corythosaurus")
def edmontosaurus():
    d = base("dinosaurs/corythosaurus"); d["mount"] = {"h": 3.0, "speed": 1.4}; d["young"]["name"] = "edmontosaurus juvenile"
    drop(d, "^helmet", "^nostril$", "^sacral$")
    # the long low head of a horse, flat-browed, widening in front to a broad square-cut bill; deep hollows round the nostrils
    grow(d, "skull", 1.08, .88, 1); over(d, "face", c=[2.79, 3.0, 0], r=[.4, .135, .118], rot=[0, 0, -17]); over(d, "bill", c=[3.15, 2.865, 0], r=[.17, .07, .19], rot=[0, 0, -20]); over(d, "jaw", c=[2.69, 2.9, 0], r=[.4, .08, .118], rot=[0, 0, -14])
    add(d, {"id": "billLow", "type": "ell", "bone": "head", "c": [3.09, 2.8, 0], "r": [.14, .045, .155], "rot": [0, 0, -20], "k": .03, "color": "@bill"}); add(d, {"id": "naris", "type": "ell", "bone": "head", "op": "sub", "c": [2.955, 3.0, .1], "r": [.13, .038, .045], "rot": [0, 0, -20], "k": .03, "color": "@naris", "kc": .02, "mirror": True})
    add(d, {"id": "mouth", "type": "tube", "bone": "head", "op": "sub", "pts": [[3.2, 2.825, .1, .008], [3.06, 2.85, .165, .008], [2.9, 2.895, .14, .008], [2.72, 2.95, .135, .007], [2.58, 2.99, .14, .005]], "k": .008, "color": "@naris", "mirror": True})
    grow(d, "cheek", 1.2, 1.1, 1.0)
    # the fleshy comb one mummy kept, and the low scalloped frill along neck, back and tail
    add(d, {"id": "comb", "type": "ell", "bone": "head", "c": [2.4, 3.31, 0], "r": [.14, .085, .05], "rot": [0, 0, 8], "k": .04, "color": "@comb"})
    nt = shape(d, "neck")["pts"]; tt = shape(d, "tail")["pts"]; top = lambda P, f: [[p[0], p[1] + p[3] * f] for p in P]
    line = top(nt[::-1], .96)[1:-1] + [[.45, 2.52], [-.1, 2.72], [-.6, 2.83], [-1.1, 2.86]] + top(tt, 1.0)[1:-2]
    for i, p in enumerate(curve([[*p, 0] for p in line], 46)):
        add(d, {"id": f"frill{i}", "type": "ell", "bone": "neck" if p[0] > .95 else "tail" if p[0] < -1.5 else "body", "c": [p[0], p[1] + .005, 0], "r": [.07, .11, .02], "rot": [0, 0, 0], "k": .025, "color": "@back"})
    recolor(d, body="#7a6a4a", front="#7a6a4a", neck="#7a6a4a", head="#74664a", leg="#665a42", foot="#4a4232", tail="#7a6a4a", back="#4e4430", belly="#c8b88e", bill="#3a322a", comb="#a8452e", naris="#3a2a22", crest=None, crestTop=None)
    c = lambda b, k, be, co: {"body": b, "front": b, "neck": b, "head": b, "tail": b, "leg": k, "back": k, "belly": be, "comb": co}
    d["coats"] = [{"name": "dun, red comb"}, {"name": "dun, red comb"}, {"name": "grey-green", **c("#66705a", "#3e4838", "#b8bc9c", "#c07a3a")}, {"name": "red-brown", **c("#84543a", "#54321f", "#d0ac84", "#d09a3a")}]
    d["_about"] = ("EDMONTOSAURUS (2027-01-01, " + BY + ") -- EXTINCT: the last and largest of the common duckbills, western North America, 73 to 66 million years ago, here 11.5 m. From the corythosaurus at 1.22: NO HELMET but a LONG LOW HEAD like a horse's with a BROAD SQUARE BILL, hollows round the nostrils, hundreds of grinding teeth behind; a small FLESHY COMB on the crown (one mummy from Alberta kept it) and a low "
                   "SCALLOPED FRILL down neck, back and tail. Mummies with their skin show it scaled. It went on four legs to feed, on two to run, in herds of thousands, and was the daily bread of Tyrannosaurus, whose healed bite one tail still bears.")
    return resized(d, 1.22)


@sp("dinosaurs/patagotitan", "dinosaurs/mamenchisaurus")
def patagotitan():
    d = base("dinosaurs/mamenchisaurus"); d["mount"] = {"h": 4.8, "speed": .9}
    drop(d, "^club", r"^[nb]spine\d")
    # a titanosaur: broad as a barn, legs set wide, a stout neck, the tail no whip and no club
    for i, f in (("torso", (1.06, 1.06, 1.28)), ("belly", (1.05, 1.08, 1.28)), ("chest", (1.02, 1.1, 1.3)), ("hips", (1.05, 1.0, 1.3)), ("spine", (1, 1, 1.25))): grow(d, i, *f)
    for id in ("neck", "neckBelly", "neckTop"):
        P = shape(d, id)["pts"]
        for i, p in enumerate(P): p[3] *= 1.0 + .25 * math.sin(math.pi * min(1, i / (len(P) - 1) * 1.1))
    for s in shapes(d):
        if "leg" in str(s.get("bone")) or "foot" in str(s.get("bone")): map_shape(s, lambda p: [p[0], p[1], p[2] + .2])
    for k in ("front", "hind"): d["legs"][k][2] += .2
    # the neck long but no mamenchisaur's: drawn in to NF about its root, the rig's arc with it, its thickness kept, the head carried along
    NF = .74; arc = next(x for x in d["extras"] if x.get("id") == "neck")["arc"]; O = [arc["c"][0] + arc["R"] * math.cos(arc["a0"]), arc["c"][1] + arc["R"] * math.sin(arc["a0"])]
    sk = shape(d, "skull")["c"]; gx, gy = (sk[0] - O[0]) * (NF - 1), (sk[1] - O[1]) * (NF - 1); head = lambda p: [p[0] + gx, p[1] + gy, *p[2:]]
    for s in shapes(d):
        if s.get("bone") in ("neck", "neckTuft"): map_shape(s, head if s["bone"] == "neckTuft" else lambda p: [O[0] + (p[0] - O[0]) * NF, O[1] + (p[1] - O[1]) * NF, p[2]])
    for k in ("at", "from"): e = d["sculpt"]["eyes"]; e[k] = head(e[k])
    arc["c"] = [O[i] + (arc["c"][i] - O[i]) * NF for i in (0, 1)]; arc["R"] *= NF
    P = shape(d, "tail")["pts"]; n = len(P)
    for i, p in enumerate(P): p[3] = .8 * (1 - i / (n - 1)) ** 1.15 + .05
    recolor(d, body="#77695a", front="#77695a", neck="#77695a", head="#7a6c5c", leg="#685c4e", tail="#77695a", back="#564a3e", belly="#b4a48c")
    c = lambda b, k, be: {"body": b, "front": b, "neck": b, "head": b, "tail": b, "leg": k, "back": k, "belly": be}
    d["coats"] = [{"name": "earth brown"}, {"name": "earth brown"}, {"name": "slate grey", **c("#6a6c6c", "#4a4c4e", "#aeaca2")}, {"name": "ochre", **c("#96784e", "#6a5234", "#d0b88a")}]
    d["_about"] = ("PATAGOTITAN (2027-01-01, " + BY + ") -- EXTINCT: a titanosaur of Patagonia, 101 million years ago, with its kin Argentinosaurus the HEAVIEST ANIMAL EVER TO WALK: here 29 m long, some 6 m at the shoulder, 55 to 60 tonnes, ten elephants. From the mamenchisaurus at 1.5: a body BROAD as a barn on pillar legs set WIDE apart, a stout neck, a tail that tapers plainly without whip or club, and "
                   "FORE FEET WITH NO TOES OR CLAWS at all -- it stood on the ends of its palm bones. Six of them died at one waterhole, and a shepherd of Chubut found the first thigh bone, 2.4 m long, in 2012. It laid eggs no larger than a football.")
    return resized(d, 1.5)


@sp("dinosaurs/lystrosaurus", "dinosaurs/estemmenosuchus")
def lystrosaurus():
    d = base("dinosaurs/estemmenosuchus"); d["flags"]["legLen"] = .29
    drop(d, *(s["id"] for s in shapes(d) if s.get("bone") == "head" and s["id"] not in ("neckH", "throat")), "^tail[234]$", "^stripe")
    # a pig's barrel on short sprawled legs, and a stub of a tail
    grow(d, "trunk", .96, 1.12, 1.12); grow(d, "chest", 1, 1.05, 1.1); grow(d, "hips", 1, 1.05, 1.1); grow(d, "belly", 1, 1.05, 1.15)
    d["parts"] = [p for p in d["parts"] if p["id"] not in ("caud3", "caud4")]
    add(d, {"id": "tail2", "type": "tube", "bone": "caud2", "pts": [[-.8, .598, 0, .106], [-.9, .57, 0, .082], [-.98, .54, 0, .055], [-1.05, .51, 0, .012]], "k": .03, "color": "@back"})
    E = lambda id, c, r, k=.045, col="@head", rot=None, **kw: add(d, {"id": id, "type": "ell", "bone": "head", "c": c, "r": r, "k": k, "color": col, **({"rot": rot} if rot else {}), **kw})
    # the head: a square box, the face broken steeply DOWN before the eyes into a horned beak; two tusks and no other tooth
    E("cranium", [1.13, .8, 0], [.19, .135, .15]); E("temple", [1.05, .74, .085], [.13, .12, .075], mirror=True)
    E("face", [1.29, .715, 0], [.095, .2, .112], rot=[0, 0, 16]); E("cheek", [1.235, .655, .08], [.085, .11, .05], k=.03, mirror=True)
    E("beak", [1.345, .565, 0], [.06, .085, .088], k=.02, col="@horn", rot=[0, 0, 12], kc=.012)
    E("jaw", [1.17, .55, 0], [.17, .06, .095], col="@jaw", rot=[0, 0, -3]); E("jawBeak", [1.295, .515, 0], [.07, .05, .066], k=.02, col="@horn", kc=.012)
    E("brow", [1.235, .875, .088], [.065, .026, .035], k=.02, mirror=True); E("socket", [1.235, .668, .117], [.045, .06, .035], k=.02, mirror=True)
    E("naris", [1.358, .76, .062], [.022, .026, .02], k=.012, col="@mouth", op="sub", mirror=True)
    add(d, {"id": "mouth", "type": "tube", "bone": "head", "op": "sub", "pts": [[1.4, .53, .012, .006], [1.345, .535, .078, .006], [1.25, .568, .112, .006], [1.12, .6, .115, .005]], "k": .006, "color": "@mouth", "mirror": True})
    add(d, {"id": "tusk", "type": "horn", "bone": "head", "mirror": True, "pts": [[1.25, .63, .118, .03], [1.26, .56, .128, .028], [1.268, .49, .132, .021], [1.27, .44, .13, .01], [1.27, .425, .129, 0]], "sides": 10, "color": "@tooth", "fair": {"r": .01}})
    d["sculpt"]["eyes"].update(at=[1.262, .825, .1], r=.027); d["sculpt"]["eyes"]["from"] = [1.262, .825, 0]
    recolor(d, back="#7c6a54", head="#786650", limb="#6a5a48", jaw="#8c7a62", belly="#a8967a", horn="#3e352b", stripe=None)
    d["sculpt"]["mesh"]["focus"] = {"head": 2}
    d["coats"] = [{"name": "clay brown"}, {"name": "clay brown"}, {"name": "slate", "back": "#5c5e58", "head": "#585a54", "limb": "#4c4e4a", "belly": "#94948a", "jaw": "#70726a"}, {"name": "red earth", "back": "#8a5a40", "head": "#84563e", "limb": "#704832", "belly": "#b8906e", "jaw": "#9a6e50"}]
    d["_about"] = ("LYSTROSAURUS (2027-01-01, " + BY + ") -- EXTINCT: no dinosaur but a dicynodont, of the mammals' own side, 252 to 248 million years ago, a metre long and built like a PIG: a barrel on short sprawled legs, a stub of tail, and a face broken STEEPLY DOWN into a horn-sheathed BEAK with two TUSKS and no other tooth, the nostrils high by the eyes. It dug burrows, and lived through the worst dying the "
                   "earth has known; for some while after it most large land animals anywhere WERE Lystrosaurus. Its bones in South Africa, India, China, Russia and Antarctica helped to prove that the continents had once been one. From the estemmenosuchus's rig, at .47.")
    return resized(d, .47)


if __name__ == "__main__": main()
