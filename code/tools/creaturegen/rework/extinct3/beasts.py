# beasts.py (2027-01-01) [gorgonopsid pterodactylus compsognathus microraptor eohippus palaeoloxodon]: six extinct animals of the land and the
# air, each from its nearest kin's sculpt and rig (living5/l5lib.py), reshaped in the kin's own metres and brought to size at the end
#   python3 rework/extinct3/beasts.py [names]
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", d) for d in ("living5", "mesozoic")]
os.environ.setdefault("PREHIST_TMP", os.path.normpath(os.path.join(HERE, "../../../../../temp/shots/extinct3"))); os.makedirs(os.environ["PREHIST_TMP"], exist_ok=True)   # (where a skin is probed)
from l5lib import *
from mlib import cone_teeth, sail_fin, along, back_line
BY = "code/tools/creaturegen/rework/extinct3/" + os.path.basename(sys.argv[0])


def loft(d, id, rows, color, bone="head", k=.05, L=.1, **kw):
    """a long form as a run of ells: rows of (x, its top, its underside, its half width), each L half-long"""
    for i, (x, top, low, w) in enumerate(rows):
        add(d, {"id": f"{id}{i}", "type": "ell", "bone": bone, "c": [x, (top + low) / 2, 0], "r": [L, (top - low) / 2, w], "k": k, "color": color, **kw})


@sp("dinosaurs/gorgonopsid", "dinosaurs/estemmenosuchus")
def gorgonopsid():
    d = base("mammals/andrewsarchus"); d["shy"] = 9; d["dinosaur"] = True; d["graze"] = .3; d.pop("young", None); d.pop("headForm", None); lift(d, -.36, -.4)
    drop(d, "^skull", "^mand", "^nose$", "^can", "^ear$", "^neckMass$", "^throat$", "^brisket$")
    for s in shapes(d):                                    # (a bare hide; the limbs a little sprawled, the feet broad and flat)
        s.pop("hair", None); s["pat"] = "scales" if s.get("pat") else None
        if region(s) in ("fore", "hind"):
            o = .07 if region(s) == "fore" else .05; map_shape(s, lambda p: [p[0], p[1], p[2] + o * max(0, 1 - p[1] / 1.1) + .02])
        if s["pat"] is None: s.pop("pat")
    for k in ("front", "hind"): d["legs"][k][2] += .05
    for id in [f"toe{i}" for i in range(4)] + [f"htoe{i}" for i in range(4)]:
        s = shape(d, id); c = s["c"]; b = s["bone"]; over(d, id, color="@foot", r=[.06, .035, .026])
        add(d, {"id": id + "claw", "type": "horn", "bone": b, "mirror": True, "color": "@claw", "pts": [[c[0] + .03, .05, c[2], .017], [c[0] + .08, .045, c[2], .013], [c[0] + .115, .012, c[2], 0]]})
    grow(d, "withers", 1, .7, .9); grow(d, "chest", 1, .84, .9); grow(d, "rump", 1, .85, .9); grow(d, "loin", 1.05, .95, .95)
    n = d["neck"]; hx, hy = n[3], n[4]; carry(d, [n[0], n[1]], -24, 24); hx, hy = d["neck"][3] - hx, d["neck"][4] - hy
    at = lambda rows: [(x + hx, t + hy, l + hy, w) for x, t, l, w in rows]
    # the SKULL: broad behind, the eye far back, a deep snout nearly level on top, blunt at its end; the chin deep and square
    U = at([(1.16, 2.06, 1.72, .25), (1.28, 2.1, 1.74, .27), (1.4, 2.1, 1.8, .235), (1.52, 2.075, 1.83, .185), (1.64, 2.065, 1.845, .155), (1.76, 2.07, 1.85, .145), (1.88, 2.06, 1.85, .145), (1.99, 2.02, 1.86, .125)])
    M = at([(1.24, 1.84, 1.66, .2), (1.38, 1.83, 1.68, .175), (1.5, 1.835, 1.695, .145), (1.62, 1.84, 1.7, .125), (1.74, 1.845, 1.685, .118), (1.86, 1.85, 1.66, .118), (1.95, 1.85, 1.69, .1)])
    loft(d, "skull", U, "@head", k=.05, L=.105, pat="scales"); loft(d, "mand", M, "@jaw", k=.04, L=.1)
    P = lambda x, y, z=0: [x + hx, y + hy, z]
    add(d, {"id": "nape", "type": "ell", "bone": "neck", "c": P(1.06, 1.84), "r": [.26, .25, .235], "k": .12, "color": "@body", "pat": "scales"})
    add(d, {"id": "mouth", "type": "tube", "bone": "head", "op": "sub", "k": .006, "kc": .004, "color": "@mouth", "mirror": True, "pts": [P(2.1, 1.852, .02) + [.011], P(2.05, 1.851, .1) + [.011], P(1.9, 1.849, .143) + [.011], P(1.7, 1.845, .15) + [.011], P(1.5, 1.832, .185) + [.01], P(1.38, 1.815, .225) + [.006]]})
    add(d, {"id": "nostril", "type": "ell", "bone": "head", "op": "sub", "c": P(2.05, 1.98, .075), "r": [.022, .014, .016], "k": .008, "color": "@mouth", "mirror": True})
    add(d, {"id": "noseTip", "type": "ell", "op": "paint", "bone": "head", "c": P(2.1, 1.95), "r": [.09, .09, .14], "kc": .03, "color": "@nose"})
    add(d, {"id": "brow", "type": "ell", "bone": "head", "c": P(1.45, 2.06, .14), "r": [.085, .03, .045], "rot": [0, 0, -4], "k": .03, "color": "@head", "mirror": True})
    # the SABRES, one to a side above, the lower canine before it half as long; five nippers in front
    T = lambda id, pts: add(d, {"id": id, "type": "horn", "bone": "head", "mirror": True, "color": "@tooth", "up": [1, 0, 0], "aspect": 1.5, "pts": pts})
    T("sabre", [P(1.87, 1.9, .118) + [.03], P(1.885, 1.8, .135) + [.027], P(1.88, 1.7, .137) + [.019], P(1.855, 1.61, .134) + [0]]); T("canL", [P(1.96, 1.79, .1) + [.02], P(1.965, 1.88, .118) + [.015], P(1.955, 1.94, .122) + [0]])
    for i, (x, z) in enumerate(((2.06, .025), (2.045, .062), (2.015, .095))): T(f"incisor{i}", [P(x, 1.9, z) + [.015], P(x + .012, 1.84, z) + [.012], P(x + .004, 1.79, z) + [0]])
    e = d["sculpt"]["eyes"]; e.update({"at": P(1.44, 2.01, .2), "from": P(1.4, 2.0), "r": .032}); d["eyes"] = [*e["at"], .034]; d["sculpt"]["mesh"]["focus"] = {"head": 2.5}
    s = shape(d, "tail"); s["pts"] = [[*p[:3], p[3] * (1.5 - .35 * i / (len(s["pts"]) - 1))] for i, p in enumerate(s["pts"])]; s["pat"] = "scales"
    recolor(d, body="#6e6250", head="#635644", jaw="#8c7c62", leg="#5c5142", foot="#463d32", tail="#665a48", belly="#a8977a", chestc="#85765e", ear="#635644", nose="#332a22", claw="#1e1a16", mouth="#3a1c18", tooth="#e8dcc0", eye="#c8902a", lid="#2e261e")
    c = lambda b, h, j, l: {"body": b, "head": h, "jaw": j, "leg": l, "tail": b}
    d["coats"] = [{"name": "grey-brown"}, {"name": "grey-brown"}, {"name": "rust", **c("#8a5436", "#764428", "#a87a56", "#6c4230")}, {"name": "slate", **c("#4c5054", "#42464a", "#7c7c76", "#3c4042")}]; d["_coats"] = "COATS: grey-brown, rust, slate (guesses: no skin is known)"
    d["_about"] = ("A GORGONOPSID, Inostrancevia alexandri (2027-01-01, " + BY + ") -- EXTINCT: the great killer of the Late Permian, some 255 million years ago, before the first dinosaur; from the Northern Dvina in Russia, and lately South Africa. 3 m long and about 1 m at the shoulder. Neither reptile nor mammal but a therapsid, a cousin on our own line: a bear-long trunk on "
                   "strong, HALF-SPRAWLED legs, flat clawed feet, a thick short tail, and a skull 60 cm long, broad behind and deep in the snout, with SABRE TEETH twelve centimetres long that hung bare past a deep square chin; no outer ears. From the Andrewsarchus's trunk at .6, its head made anew. Hide bare. Coats: grey-brown, rust, slate.")
    return resized(d, .6)


@sp("dinosaurs/pterodactylus", "dinosaurs/rhamphorhynchus")
def pterodactylus():
    d = base("dinosaurs/rhamphorhynchus"); d["parts"] = [p for p in d["parts"] if p["id"] != "tail"]; P = {p["id"]: p for p in d["parts"]}
    drop(d, "^tail", "^vane", "^tooth")
    # the neck half as long again, the head drawn out and slim on it
    o, e, f = [.0306, .1783], [.0751, .2565], 1.45; D = [(e[i] - o[i]) * (f - 1) for i in (0, 1)]
    along(d, "^neck[123]$", o, f)
    for id in ("nkB", "nkC", "head"): P[id]["pos"] = [v * f for v in P[id]["pos"]]
    for id in ("neckRoot", "neck1", "neck2", "neck3"): s = shape(d, id); s["ra"] *= .86; s["rb"] *= .84
    q = lambda p: [e[0] + D[0] + (p[0] - e[0]) * 1.22, e[1] + D[1] + (p[1] - e[1]) * .92, p[2] * .9]
    for s in shapes(d):
        if s.get("bone") == "head":
            map_shape(s, q)
            if s.get("type") == "box" and s.get("op") != "sub": s["r"] = [s["r"][0] * 1.22, s["r"][1] * .92, s["r"][2] * .9]
            elif s.get("type") == "box": s["r"][0] *= 1.24
    E = d["sculpt"]["eyes"]; E["at"] = q(E["at"]); E["from"] = q(E["from"]); E["r"] *= 1.12
    a, b = shape(d, "mouthL")["a"], shape(d, "mouthL")["b"]; line = lambda lo, hi, dy, z: lambda t: [b[i] + (a[i] - b[i]) * (lo + (hi - lo) * t) + (dy if i == 1 else 0) for i in (0, 1)] + [z * (1 - .6 * t)]
    shapes(d).extend(cone_teeth("toothU", line(.42, .97, .002, .0072), 12, .0026, .0007, lean=.35, color="#e4dac2") + cone_teeth("toothL", line(.4, .95, -.002, .0068), 11, .0025, .0007, down=False, lean=.25, color="#e4dac2"))
    # a low soft crest along the crown, running out behind the skull in a short cone
    R = [[*h[:2], 0] for h in back_line(d, [q([x, 0, 0])[0] for x in (.128, .115, .102, .09, .078, .066)])]
    for p in R: p[1] -= .0012
    add(d, sail_fin("crest", R, [0, .006, .0105, .0135, .0145, .007], bone="head", lean=.5, color="@crest", tip="@crestTip", tipAt=.5, thick=.0012, fair=.002)); p = q([.064, .262, 0])
    add(d, {"id": "lappet", "type": "horn", "bone": "head", "color": "@crest", "tip": "@crestTip", "pts": [[p[0] + .002, p[1], 0, .0032], [p[0] - .007, p[1] + .003, 0, .0034], [p[0] - .022, p[1] + .007, 0, 0]]})
    add(d, {"id": "stub", "type": "horn", "color": "@back", "pts": [[-.055, .119, 0, .0075], [-.068, .11, 0, .005], [-.084, .1, 0, 0]], "fair": {"r": .003}})
    recolor(d, body="#8a7a62", back="#6a5a46", belly="#ddd2ba", neck="#94846a", head="#94846a", face="#97866a", beak="#b8a27a", jaw="#c4b088", beakTip="#4a3e30", mem="#7a6450", arm="#7e6e58", limb="#7e6a54", bone="#7e6a54", leg="#8a7862", foot="#5a4c3c", crest="#c0562e", crestTip="#e0a04a", vane=None, vaneTip=None)
    c = lambda b, k, m, cr: {"body": b, "back": k, "neck": b, "head": b, "face": b, "arm": k, "limb": k, "mem": m, "crest": cr}
    d["coats"] = [{"name": "buff"}, {"name": "buff"}, {"name": "grey, blue crest", **c("#8c8c86", "#5e6062", "#54524e", "#4a6a8c")}, {"name": "dark brown", **c("#54402e", "#3a2c20", "#3e2e24", "#b8862e")}]
    d["_about"] = ("PTERODACTYLUS ANTIQUUS (2027-01-01, " + BY + ") -- EXTINCT: the first pterosaur ever known, described in 1784 from the Solnhofen limestone of Bavaria, Late Jurassic, some 150 million years old; its name, wing finger, became everyone's word for the kind. About 1 m ACROSS THE WINGS, no dinosaur: from the Rhamphorhynchus, which shared its lagoon, at .68 -- but of the other "
                   "branch: hardly any TAIL, a long neck, a LONG STRAIGHT SLENDER HEAD with many small cone teeth crowded toward the tip, a low soft CREST on the crown with a point behind. It stands and walks on its folded wings and its soles. Coats: buff, grey with a blue crest, dark brown.")
    return resized(d, .68)


@sp("dinosaurs/compsognathus", "dinosaurs/coelophysis")
def compsognathus():
    d = base("dinosaurs/coelophysis"); d["shy"] = 9; o = [.5074, .688]
    # a shorter neck, a bigger head and eye on it, the tail drawn out fine
    e = d["neck"][3:5]; D = [(e[i] - o[i]) * -.24 for i in (0, 1)]
    for s in shapes(d):
        if region(s) == "head": map_shape(s, lambda p: [p[0] + D[0], p[1] + D[1], p[2]])
        elif region(s) == "neck": map_shape(s, lambda p: [o[0] + (p[0] - o[0]) * .76, o[1] + (p[1] - o[1]) * .76, p[2]])
    d["neck"][3:5] = [e[i] + D[i] for i in (0, 1)]
    for k in ("head", "eyes"): d[k][:2] = [d[k][i] + D[i] for i in (0, 1)]
    for k in ("at", "from"): d["sculpt"]["eyes"][k][:2] = [d["sculpt"]["eyes"][k][i] + D[i] for i in (0, 1)]
    for x in d["extras"]:
        for k in ("from", "to"): x[k] = [x[k][0] + D[0], x[k][1] + D[1], x[k][2]] if k in x else x.get(k)
        if "ell" in x: x["ell"][0] += D[0]; x["ell"][1] += D[1]
    d["extras"] = [{k: v for k, v in x.items() if v is not None} for x in d["extras"]]
    head_scale(d, 1.3); d["sculpt"]["eyes"]["r"] *= 1.45; grow(d, "lidUp", 1.3)
    for id in ("cranium", "jawBack"): grow(d, id, 1, 1.1, 1.12)
    down = ("hips", "torso", "ribs", "spine", "chest", "neck", "nape", "tail", "tailRoot", "tailRidge", "thigh", "arm", "roof", "cranium")
    for id in down: over(d, id, pat="agouti", hair=.55)
    drop(d, "^finger2$", "^fclaw2$", "^notch$")
    for i in range(9):                                     # (rings of dark on the tail)
        x = -.42 - .155 * i; add(d, {"id": f"ring{i}", "type": "ell", "op": "paint", "bone": "tail", "c": [x, .7, 0], "r": [.036, .2, .2], "kc": .025, "color": "@back"})
    recolor(d, body="#8c6a3e", front="#8c6a3e", neck="#8c6a3e", head="#84623a", muzzle="#84623a", leg="#8a7248", foot="#54442c", tail="#8c6a3e", back="#4a3420", flank="#a4824e", belly="#e6d8b4", lip="#a0825a", brow="#5a4226", eye="#c8922e")
    c = lambda b, k, l: {"body": b, "front": b, "neck": b, "head": b, "muzzle": b, "tail": b, "back": k, "leg": l}
    d["coats"] = [{"name": "ringed brown"}, {"name": "ringed brown"}, {"name": "moss green", **c("#5e6a40", "#2e3820", "#6c7048")}, {"name": "ginger", **c("#a85c2c", "#6a3418", "#8e6a44")}]
    d["_about"] = ("COMPSOGNATHUS LONGIPES (2027-01-01, " + BY + ") -- EXTINCT: the dinosaur no bigger than a TURKEY, 1.1 m long and most of that TAIL, 30 cm at the hip, some 3 kg; Late Jurassic, 150 million years ago, of the islands that are now Bavaria and Provence. From the Coelophysis at .37, with a shorter neck, a longer-snouted small head with a great EYE, fine teeth, two working fingers to a hand, "
                   "long shins. One was found with a lizard swallowed whole in its belly. A thin down as its Chinese cousin Sinosauropteryx wore, and that one's dark-ringed tail. Coats: ringed brown, moss green, ginger.")
    return resized(d, .37)


@sp("dinosaurs/microraptor", "dinosaurs/archaeopteryx")
def microraptor():
    d = base("dinosaurs/archaeopteryx"); d["flags"]["shy"] = 8; drop(d, "^frond", "^tailBone$", "^hallux$", "^clawH$")
    T = [-.0673, .1677]; tp = lambda s, y=0: [T[0] - s * .985, T[1] - s * .11 + y, 0]; TL = .43
    add(d, {"id": "tailBone", "type": "sweep", "bones": ["tail"], "color": "@tail", "k": .008, "pts": [tp(0) + [.0125], tp(.07) + [.0075], tp(.2) + [.0045], tp(TL) + [.0022]]})
    # the tail bare-shafted at first, then a long lozenge of vanes, two plumes out past its end
    for S, z in (("L", 1), ("R", -1)):
        rows = [{"at": [*tp(s)[:2], z * .002], "to": [tp(s)[0] - l * .8, tp(s)[1] - l * .1, z * l * .55], "w": .013, "up": [0, 1, 0], "bone": "tail"} for s, l in ((.05, .03), (.15, .045), (.24, .07), (.32, .09), (.39, .085), (.43, .07))]
        add(d, {"id": f"frond{S}", "type": "feathers", "rows": rows, "n": 16, "outline": "round", "up": [0, 1, 0], "camber": .04, "curve": -.08, "seed": 5, "color": "@tail", "tip": "@tailTip", "jitter": .12, "vary": .12})
        add(d, {"id": f"plume{S}", "type": "feathers", "rows": [{"at": [*tp(TL - .01)[:2], 0], "to": [tp(TL + .13)[0], tp(TL + .13)[1], z * .012], "w": .012, "up": [0, 1, 0], "bone": "tail"}], "n": 1, "outline": "train", "up": [0, 1, 0], "seed": 3, "color": "@tail", "tip": "@tailTip"})
        # the HIND WINGS: long vanes down the shank and the foot, swept back and out
        rows = [{"at": [x, y, z * .0262], "to": [x - l * .86, y - l * dn, z * (.0262 + l * .42)], "w": .0135, "up": [0, .4, z], "bone": b + S} for x, y, l, dn, b in ((-.004, .128, .05, .5, "leg"), (.003, .105, .075, .42, "leg"), (.005, .085, .1, .32, "tars"), (.006, .06, .115, .18, "tars"), (.0085, .035, .105, .04, "tars"), (.0095, .018, .075, -.06, "tars"))]
        add(d, {"id": f"hindWing{S}", "type": "feathers", "rows": rows, "n": 15, "outline": "flight", "up": [0, .4, z], "camber": .05, "curve": -.1, "seed": 9, "color": "@prim", "tip": "@primTip", "jitter": .08, "vary": .1})
        rows = [{"at": [x, y, z * .029], "to": [x - l * .8, y - l * .45, z * (.03 + l * .3)], "w": .011, "up": [0, .4, z], "bone": b + S} for x, y, l, b in ((.0, .13, .035, "leg"), (.005, .1, .042, "leg"), (.006, .07, .042, "tars"), (.009, .035, .035, "tars"))]
        add(d, {"id": f"hindCov{S}", "type": "feathers", "rows": rows, "n": 10, "outline": "round", "up": [0, .4, z], "camber": .05, "curve": -.1, "seed": 11, "color": "@cov", "tip": "@cov", "jitter": .1, "vary": .12})
    # the sickle claw on the inner toe, held off the ground
    s = shape(d, "toeI"); s["b"] = [.028, .0135, .0165]; drop(d, "^clawI$"); add(d, {"id": "sickle", "type": "horn", "bone": "footL", "mirror": True, "color": "@claw", "aspect": 1.4, "pts": [[.0265, .0128, .0172, .0022], [.0325, .0165, .0158, .0024], [.0385, .0155, .0148, .0017], [.0415, .0105, .0143, 0]]})
    for id in ("trunk", "back", "breast", "neckA", "skull", "crown", "wing", "wingP0", "wingTip", "thigh"): over(d, id, wet=.22)
    blue, ink = "#1c2436", "#10131c"
    recolor(d, back=blue, rump=blue, neck="#1e2638", head="#181e2c", crown=ink, cheek="#1e2638", under="#252b3a", vent="#252b3a", throat="#2c3242", thigh="#1c2232", tail="#18202f", tailTip="#0c0f18", cov="#1c2740", prim="#151c2c", primTip="#0a0d15", leg="#2c2c30")
    if "sec" in d["colors"]: d["colors"]["sec"] = "#182136"
    c = lambda a, b, u: {"back": a, "rump": a, "neck": a, "cheek": a, "head": b, "crown": b, "cov": a, "tail": b, "prim": b, "under": u, "vent": u, "throat": u, "thigh": a}
    d["coats"] = [{"name": "blue-black"}, {"name": "blue-black"}, {"name": "green-black", **c("#16281f", "#101c17", "#22302a")}, {"name": "violet-black", **c("#261c34", "#191224", "#2e2638")}]
    d["_about"] = ("MICRORAPTOR GUI (2027-01-01, " + BY + ") -- EXTINCT: the FOUR-WINGED dinosaur, a raptor no bigger than a crow, 80 cm long with its tail, some 1 kg; Early Cretaceous, 120 million years ago, of the lake forests of Liaoning in China. From the Archaeopteryx at 1.25: long flight feathers on the arms AND ON THE SHANKS AND FEET, with which it glided from tree to tree and perhaps flapped; "
                   "a long stiff tail ending in a lozenge of vanes with two plumes; the raptors' SICKLE CLAW held up on the inner toe; toothed jaws that took birds, lizards and fish. The pigment grains kept in its feathers were laid as a starling's: it shone BLUE-BLACK. Coats: blue-black, green-black, violet-black.")
    return resized(d, 1.25)


@sp("mammals/eohippus", "mammals/entelodon")
def eohippus():
    d = base("mammals/roe-deer"); d["shy"] = 12; d["print"] = "paw"; d["params"]["antlers"] = False
    drop(d, "^beam$", "^front$", "^backT$", "^pearl", "^rumpPatch$", "^scut$", "^chin$", "^toe", "^htoe", "^tendon$", "^htendon$", "^hockPt$")
    lift(d, -.15, -.13); carry(d, d["neck"][:2], -16, 8)
    o, e = d["neck"][:2], d["neck"][3:5]; D = [(e[i] - o[i]) * -.22 for i in (0, 1)]           # (the neck shorter, the head set back with it)
    for s in shapes(d):
        if region(s) == "head": map_shape(s, lambda p: [p[0] + D[0], p[1] + D[1], p[2]])
        elif region(s) == "neck": map_shape(s, lambda p: [o[0] + (p[0] - o[0]) * .78, o[1] + (p[1] - o[1]) * .78, p[2]]); s["r"][0] *= .85
    d["neck"][3:5] = [e[i] + D[i] for i in (0, 1)]
    for k in ("head", "muzzle", "nose", "eyes", "ears"):
        for j in (0, 3) if k in ("muzzle", "ears") else (0,): d[k][j] += D[0]; d[k][j + 1] += D[1]
    for k in ("at", "from"): d["sculpt"]["eyes"][k] = [d["sculpt"]["eyes"][k][i] + (D + [0])[i] for i in range(3)]
    # the back bowed up over the loins, highest at the rump, the belly round
    grow(d, "barrel", 1, 1.22, 1.08); move(d, "barrel", 0, .012, 0); grow(d, "loin", 1.15, 1.25, 1.05); move(d, "loin", .02, .022, 0); grow(d, "rump", 1, 1.25, 1.05); grow(d, "belly", 1, 1.15, 1); grow(d, "withers", 1, .8, .95); grow(d, "neck", 1, 1.25, 1.2); grow(d, "chest", 1, 1.08, 1)
    b = shape(d, "barrel")["c"][1]; add(d, {"id": "spine", "type": "tube", "color": "@back", "pat": "agouti", "k": .05, "pts": [[.16, b + .03, 0, .05], [.02, b + .052, 0, .055], [-.14, b + .082, 0, .06], [-.29, b + .088, 0, .06], [-.42, b + .05, 0, .05]]})
    for id in ("cannon", "hcannon", "fetlock", "hfetlock", "pastern", "hpastern", "knee", "hock"):
        s = shape(d, id)
        for k in ("ra", "rb"):
            if k in s: s[k] *= 1.22
        if "r" in s and isinstance(s["r"], list): s["r"] = [v * 1.15 for v in s["r"]]
    # four small hoofed toes before and three behind, over a dog's pad
    for id, bone, x, z, T in (("toe", "footFL", .172, .0728, (-.021, -.0075, .0075, .021)), ("htoe", "footHL", -.354, .0784, (-.016, 0, .016))):
        add(d, {"id": id + "Pad", "type": "ell", "bone": bone, "mirror": True, "color": "@leg", "k": .006, "c": [x - .003, .017, z], "r": [.017, .015, .02]})
        for i, t in enumerate(T):
            f = 1 - abs(t) * 14; add(d, {"id": f"{id}{i}", "type": "cone", "bone": bone, "mirror": True, "color": "@leg", "k": .003, "a": [x, .02, z + t * .55], "b": [x + .024 * f, .0095, z + t], "ra": .009, "rb": .0078})
            add(d, {"id": f"{id}{i}hoof", "type": "ell", "bone": bone, "mirror": True, "color": "@foot", "k": .0015, "kc": .001, "c": [x + .03 * f, .0078, z + t * 1.08], "r": [.0115, .0078, .0066], "rot": [0, 0, -14]})
    # a short blunt face, small rounded ears, a long tail with a brush
    for id, f in (("face", 1.12), ("muzzle", 1.1)):
        s = shape(d, id)
        for k in ("ra", "rb"):
            if k in s: s[k] *= f
    snout(d, .86, fy=1.05, fz=1.1); ear_fin(d, .8, .8, .62)
    h = [-.49, d["rear"][1] + .06]; path = curve([h, [h[0] - .05, h[1] - .01], [h[0] - .09, h[1] - .07], [h[0] - .105, h[1] - .16], [h[0] - .1, h[1] - .25]], 12)
    d["tail"] = {"path": path[::3], "r1": .018, "r2": .009, "sway": 12, "speed": .8}
    add(d, {"id": "tail", "type": "sweep", "bones": ["tail", "tail1", "tail2"], "pts": [[p[0], p[1], 0, .019 - .009 * i / 12] for i, p in enumerate(path)], "k": .014, "color": "@body", "pat": "agouti"})
    add(d, {"id": "tailBrush", "type": "tube", "bone": "tail2", "color": "@mane", "hair": 1, "k": .006, "pts": [[path[-5][0], path[-5][1], 0, .011], [path[-2][0], path[-2][1], 0, .017], [path[-1][0] + .004, path[-1][1] - .035, 0, .004]]})
    recolor(d, body="#8a6240", back="#6a482e", head="#7e5a3c", muzzle="#54402e", leg="#6e4e34", upleg="#80593a", foot="#2a211a", ear="#6e5038", throat="#9a7450", belly="#c8a67c", tail="#8a6240", mane="#3a2a1c", nose="#1c1512")
    # broken pale bars on the flanks and rump, as a young tapir's: cover in forest light
    for i in range(7):
        x = .1 - .09 * i
        for j, (y, l) in enumerate(((b + .035, .021), (b - .012, .017))):
            add(d, {"id": f"dapple{i}_{j}", "type": "ell", "op": "paint", "c": [x - .03 * j, y + .018 * math.sin(i * .5), .1], "r": [l, .008, .07], "kc": .006, "color": "@dapple", "mirror": True})
    d["colors"]["dapple"] = "#b08a5e"
    d["coats"] = [{"name": "dappled brown"}, {"name": "dappled brown"}, {"name": "plain tawny", "body": "#a87e50", "back": "#8a623c", "head": "#9a7248", "upleg": "#a0764a", "leg": "#866040", "tail": "#a87e50", "dapple": "#a87e50"}, {"name": "dark", "body": "#54402e", "back": "#3c2c20", "head": "#4c3a2a", "upleg": "#4e3a2a", "leg": "#42321f", "tail": "#54402e", "dapple": "#8a7454"}]
    d["_coats"] = "COATS: dappled brown, plain tawny, dark (guesses)"
    d["_about"] = ("EOHIPPUS, the DAWN HORSE (2027-01-01, " + BY + ") -- EXTINCT: Early Eocene, 52 million years ago, in the warm forests of North America, its kin Hyracotherium in England. A horse the size of a FOX TERRIER, 35 cm at the shoulder: a BOWED back highest over the loins, a short neck, a short face with the eye in its middle, a long tail, and no hoof but FOUR SMALL HOOFLETS before and THREE behind "
                   "over a pad like a dog's. It browsed soft leaves and fruit; grass and the single toe came tens of millions of years later. From the roe deer's sculpt at .6. Coats: dappled brown as forest young are, plain tawny, dark.")
    return resized(d, .61)


@sp("mammals/palaeoloxodon", "mammals/mammoth")
def palaeoloxodon():
    d = base("mammals/asian-elephant"); d["mount"] = {"h": 4.75, "speed": 1.4}; d["shy"] = 0
    # longer legs, a straight back falling a little behind, high at the shoulder
    lift(d, .16, .1); grow(d, "back", 1, .84, .95); grow(d, "withers", 1, 1.22, 1.05); grow(d, "belly", 1, .94, .95)
    # the FOREHEAD: a thick roll of bone across the crown, hanging over the brow, no furrow
    drop(d, "^furrow$"); y = .16
    t = shape(d, "temple"); t["c"] = [1.8, 2.6 + y, .2]; t["r"] = [.33, .27, .25]
    add(d, {"id": "crest", "type": "ell", "bone": "head", "c": [1.93, 2.7 + y, 0], "r": [.24, .2, .4], "rot": [0, 0, -18], "k": .11, "color": "@skin"}); add(d, {"id": "brow", "type": "ell", "bone": "head", "c": [2.14, 2.57 + y, 0], "r": [.16, .21, .34], "k": .1, "color": "@skin"})
    grow(d, "forehead", 1.05, 1, 1.12); grow(d, "trunkRoot", 1.12); grow(d, "sheath", 1.35, 1.25, 1.3)
    # the TUSKS: three metres, all but straight, out and down and a little in and up at the tip
    over(d, "tusk", pts=[[*p[:3], r] for p, r in zip(curve([[2.08, 1.84 + y, .2], [2.32, 1.6 + y, .28], [2.72, 1.32 + y, .38], [3.2, 1.1 + y, .45], [3.65, .97 + y, .46], [4.05, .94 + y, .41]], 18), [.084 * (1 - (i / 18) ** 2.6) ** .8 for i in range(19)])])
    recolor(d, body="#6e655c", skin="#6c635a", back="#5e554d", leg="#5e564e", tail="#625950", belly="#7c7167", dust="#7c7062", trunk="#665d54")
    d["coats"] = [{"name": "grey-brown"}, {"name": "grey-brown"}, {"name": "red with earth", "skin": "#80604a", "back": "#6e503c", "dust": "#8c6a50", "belly": "#8a6c56", "leg": "#74563f", "trunk": "#785a46"}]
    d["_about"] = ("PALAEOLOXODON ANTIQUUS, the STRAIGHT-TUSKED ELEPHANT (2027-01-01, " + BY + ") -- EXTINCT: the giant of Europe's warm ages between the ice, from some 800,000 to 30,000 years ago, in the woods of Germany, Italy, Spain and England. A bull stood 4 m and more at the shoulder and weighed 13 t, half as much again as any elephant now: from the Asian elephant's sculpt at 1.43 -- TUSKS of 3 m, "
                   "nearly STRAIGHT; a broad head under a thick ROLL OF BONE across the crown; longer legs, the shoulder the highest point of the back. Neanderthals hunted it at Neumark-Nord, and a yew spear was found among the ribs of one at Lehringen; its dwarfed kin of Sicily were a metre high, and their skulls, with the trunk's one great hole in the brow, may have given the Greeks the Cyclops. "
                   "Coats: grey-brown, red with earth.")
    return resized(d, 1.43)


if __name__ == "__main__": main()
