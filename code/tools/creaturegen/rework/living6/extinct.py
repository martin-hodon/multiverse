# extinct.py (2027-01-01) -- hoofed beasts, elephants and rhinoceroses of deep time: rows on the nearest we have; on legs or a neck of their own the
# palaeothere, the moropus, the moerithere and the samothere
from l6lib import *
from hoofed import crowned, hangs, NO_ANTLERS
SPECIES.clear(); LOOKS.clear()             # (hoofed.py's own are its own to write)


# ---- horses on their way to one toe ----------------------------------------------------------------------------------
def side_toes(d, f=1.0):
    """a small toe either side of the middle one, its hoof off the ground: the three-toed horses"""
    for id, bone in (("fetlock", "legFLl"), ("hfetlock", "legHLl")):
        c = shape(d, id)["c"]
        for s in (-1, 1): z = c[2] + s * .034 * f; add(d, {"id": f"{id}T{s + 1}", "type": "cone", "bone": bone, "a": [c[0] - .012, c[1] + .02, z], "b": [c[0] + .002, c[1] - .05 * f, z + s * .008], "ra": .018 * f, "rb": .014 * f, "k": .006, "color": "@leg", "mirror": True}); add(d, {"id": f"{id}H{s + 1}", "type": "cone", "bone": bone, "a": [c[0] + .002, c[1] - .05 * f, z + s * .008], "b": [c[0] + .016, c[1] - .088 * f, z + s * .009], "ra": .0165 * f, "rb": .014 * f, "k": .003, "color": "@foot", "mirror": True})


def stiff_mane(d, h=.035):
    """no long hair: a short upright mane like a wild horse's, no forelock, a thinner tail"""
    drop(d, "^lk[A-L]", "^fl[0-9]"); s = shape(d, "maneRidge"); s["pts"] = [[p[0] - h * .5, p[1] + h, 0, p[3] * .8] for p in s["pts"]]; s["hair"] = 1.0; grow(d, "tailFall", .75, .9, .75); grow(d, "tailFall2", .7, .85, .75)


@old("mammals/eohippus", "Mesohippus", "the middle horse of North America's first open woods, 35 million years ago, 60 cm at the shoulder: the dawn horse grown to a greyhound, the back straighter, the face longer, THREE TOES on every foot and the weight on the middle one", 1.48, body="#a07a4e", back="#84623c", upleg="#96724a", head="#96724c", muzzle="#4a3828", ear="#7a5c3e", leg="#6a5038", belly="#d8c098", throat="#bea074", dapple="#c8a878", mane="#3e2c20")
def mesohippus(d):
    drop(d, "^dapple[0-9]_1$"); snout(d, 1.3, 1, 1); grow(d, "jaw", 1.15, 1.15, 1); slimmer(d, ("fore", "hind"), 1, 1, .92); grow(d, "barrel", 1, 1, .95); move(d, "rump", 0, -.008, 0); move(d, "loin", 0, -.01, 0); ear_fin(d, .85, .9, .9)
    n = shape(d, "neck")["c"]
    for i in range(9): u = i / 8; x, y = .17 + .155 * u, .345 + .078 * u; add(d, horned(f"maneS{i}", [[x, y - .012, 0, .008], [x - .006, y + .008, 0, .006], [x - .014, y + .02, 0, 0]], "@mane", "neck", False, sides=5))


@old("mammals/pony", "Merychippus", "the first horse that grazed, 15 million years ago, in herds on the young prairies of America, 1 m at the shoulder: a true HORSE'S HEAD and long grinding teeth, yet still a SMALL TOE either side of each hoof", .76, body="#b48a58", back="#8e683e", flank="#dcc298", leg="#5a4230", sock="#5a4230", pastern="#5a4230", mane="#3a2a1e", muzzle="#4e3a2c", ear="#8a6844")
def merychippus(d):
    stiff_mane(d); side_toes(d, 1.25); snout(d, .9, 1, 1); slimmer(d, ("fore", "hind"), .9, 1, .8); grow(d, "barrel", 1, .92, .88); grow(d, "belly", 1, .9, .88); grow(d, "neck", 1, .9, .9); ear_fin(d, 1.1, 1.1, 1.1)
    for i in range(5): paints(d, f"barM{i}", "ell", "@back", .012, c=[.42 - .13 * i, .99, 0], r=[.014, .14, .3], rot=[0, 0, 8])


@old("mammals/pony", "Hipparion", "the three-toed horse that crossed from America to the Old World 11 million years ago and ran there in the millions from Spain to China, 1.3 m at the shoulder: slender, with a deep PIT before each eye and small side toes that no longer touch the ground. At Laetoli its tracks lie beside those of the first people", 1.02, body="#a8744a", back="#8a5a36", flank="#e0c8a0", leg="#4a3426", sock="#4a3426", pastern="#4a3426", mane="#2e2018", muzzle="#4a362a", ear="#8a6040", pit="#7a5236")
def hipparion(d):
    stiff_mane(d); side_toes(d); slimmer(d, ("fore", "hind"), .92, 1, .84); grow(d, "barrel", 1, .92, .88); grow(d, "chest", 1, .95, .9); grow(d, "belly", 1, .85, .85); grow(d, "neck", 1, .9, .88); grow(d, "croup", 1, .95, .92); snout(d, 1.08, 1, 1)
    e = d["sculpt"]["eyes"]["at"]; add(d, {"id": "pit", "type": "ell", "bone": "head", "op": "sub", "c": [e[0] + .052, e[1] - .052, .088], "r": [.036, .024, .018], "rot": [0, 0, -50], "k": .016, "color": "@pit", "mirror": True})
    for b, y, z, x in (("legFLl", .33, .178, .5), ("legFLu", .44, .17, .5), ("legHLl", .36, .145, -.54), ("legHLu", .46, .145, -.5)): paints(d, f"barL{b}", "ell", "@leg", .008, bone=b, c=[x, y, z], r=[.09, .012, .08], mirror=True)


@old("mammals/pony", "Hippidion", "the little horse of South America, which came over the new land bridge and was still hunted with fish-tail points 10,000 years ago, 1.3 m at the shoulder: thickset and short of leg, the nose bones ARCHED high over a long notch, so that the face swells like a saiga's", 1.04, body="#9a7c56", back="#7a5e3e", flank="#c8ae84", leg="#4a382a", sock="#4a382a", pastern="#4a382a", mane="#2e221a", muzzle="#8a745a", ear="#7a6044")
def hippidion(d):
    stiff_mane(d, .025); slimmer(d, ("fore", "hind"), 1.05, 1, 1.18); grow(d, "barrel", 1, 1.06, 1.08); grow(d, "neck", 1, 1.08, 1.1); head_scale(d, 1.07, pivot=[1.115, 1.431, 0])
    f = shape(d, "face"); a, b = f["a"], f["b"]; n = [-(b[1] - a[1]), b[0] - a[0]]; l = math.hypot(*n); n = [n[0] / l, n[1] / l]; n = n if n[1] > 0 else [-n[0], -n[1]]
    P = [[a[j] + (b[j] - a[j]) * u + n[j] * v for j in (0, 1)] for u, v in ((.1, .035), (.4, .062), (.7, .066), (1.0, .045))]; add(d, {"id": "noseDome", "type": "tube", "bone": "head", "k": .03, "color": "@body", "pts": [[*P[0], 0, .04], [*P[1], 0, .048], [*P[2], 0, .048], [*P[3], 0, .04]]})
    for i in ids(d, "^(barrel|chest|withers|scapula|breast|loin|belly|croup|haunch|buttock|neck|neckBase|throat|jowl|cranium)$"): over(d, i, hair=1.0)


@sp("mammals/palaeotherium", "mammals/eohippus", "deep")
def palaeotherium():
    d = base("mammals/tapir"); d["shy"] = 11; d["params"] = {}; drop(d, "^crest", "^trunk", "^snout$", "^nostril$", "^earEdge$", "^jowl", "^lip$"); lift(d, .2, .1); carry(d, d["neck"][:2], 16, -14); long_neck(d, 1.3)
    grow(d, "barrel", 1, .88, .8); grow(d, "rump", 1, .85, .82); grow(d, "ham", 1, .95, .8); grow(d, "shoulder", 1, .9, .8); grow(d, "belly", 1, .8, .8); grow(d, "loin", 1, .9, .85); grow(d, "neck", 1.35, .78, .68); head_scale(d, .95); c = shape(d, "cranium")["c"]; drop(d, "^neck$"); add(d, {"id": "neckCol", "type": "cone", "bone": "neck", "a": [.42, .92, 0], "b": [c[0] - .06, c[1] - .03, 0], "ra": .25, "rb": .135, "k": .09, "color": "@body"}); add(d, {"id": "neckUnder", "type": "cone", "bone": "neck", "a": [.5, .76, 0], "b": [c[0] - .05, c[1] - .12, 0], "ra": .17, "rb": .09, "k": .08, "color": "@body"})
    f = shape(d, "face"); x, y = f["b"][0], f["b"][1]; f.update(rb=.082, color="@body"); add(d, {"id": "muzzleP", "type": "cone", "bone": "head", "a": [x - .02, y, 0], "b": [x + .19, y - .075, 0], "ra": .084, "rb": .056, "k": .03, "color": "@body"}); add(d, {"id": "lipP", "type": "ell", "bone": "head", "c": [x + .225, y - .1, 0], "r": [.05, .058, .05], "rot": [0, 0, -25], "k": .025, "color": "@snout"}); add(d, {"id": "jawP", "type": "cone", "bone": "head", "a": [x - .15, y - .09, 0], "b": [x + .17, y - .135, 0], "ra": .065, "rb": .035, "k": .03, "color": "@body"})
    add(d, {"id": "nostrilP", "type": "ell", "bone": "head", "op": "sub", "color": "@nostril", "c": [x + .262, y - .085, .028], "r": [.016, .012, .01], "k": .004, "mirror": True}); stripe(d, "mouthP", "@nostril", [[x + .235, y - .145, .02, .005], [x + .13, y - .115, .055, .005], [x + .03, y - .085, .08, .004]], .003, "head", mirror=True)
    for i in range(4): paints(d, f"bar{i}", "ell", "@pale", .012, c=[.1 - .2 * i, 1.02, 0], r=[.022, .2, .5], rot=[0, 0, 10])
    recolor(d, body="#8a6a4a", back="#6e5238", muzzle="#8a6a4a", snout="#4a3a2e", leg="#5a4432", joint="#5a4432", ear="#6e543c", throat="#a88a66", cheek="#8a6a4a", nose="#2a211c", pale="#b89a74", nostril="#1e1814", tail="#5a4432")
    d["coats"] = [{"name": "brown, faintly barred"}, {"name": "brown, faintly barred"}, {"name": "grey", "body": "#7c7064", "back": "#5f554c", "pale": "#a89c8c"}]; d["_coats"] = "COATS: brown, grey, both with pale bars (guesses)"; d.pop("variants", None); d.pop("_variants", None)
    d["_about"] = ("PALAEOTHERIUM (2027-01-01, " + BY + ") -- EXTINCT: a cousin of the horses that had the islands of Europe to itself 40 million years ago; this is the great one, P. magnum, 1.3 m at the shoulder. Cuvier pieced it together from bones of the gypsum quarries of Montmartre and drew it as a tapir; a whole skeleton showed another beast: LONG LEGS, a LONG NECK, "
                   "a browser more like an okapi or a small horse, on three toes, without a trunk. From the tapir's sculpt on higher legs and a longer neck. Coats: brown, grey.")
    return d


# ---- elephants and their kin -----------------------------------------------------------------------------------------
@old("mammals/platybelodon", "Gomphotherium", "the four-tusker from which the later elephants came, all over the world 15 million years ago, 2.6 m at the shoulder: a long low skull, two LONG UPPER TUSKS curved down and out, and a long LOWER JAW that ends in two more, lying side by side like chisels; a trunk as long as the jaw", 1.06, body="#7a6a58", skin="#786856", back="#665846", leg="#625444", belly="#86765f", chin="#7a6a58", tail="#6a5c4c")
def gomphotherium(d):
    drop(d, "^shovel", "^trunkFlat$"); over(d, "mandible", b=[2.62, 1.2, 0], ra=.2, rb=.1); grow(d, "jawSide", 1, 1, .8); add(d, {"id": "jawTusk", "type": "horn", "bone": "head", "pts": [[2.52, 1.215, .05, .055], [2.75, 1.17, .05, .052], [2.95, 1.15, .045, .02]], "color": "@tusk", "mirror": True})
    over(d, "tusk", pts=curve([[1.98, 1.62, .22, .085], [2.25, 1.44, .33, .08], [2.6, 1.3, .42, .068], [2.95, 1.28, .44, .045], [3.2, 1.33, .42, 0]], 14)); P = shape(d, "trunk")["pts"]; n = len(P) - 1; shape(d, "trunk")["pts"] = [[p[0] + .12 * (i / n), p[1] + .1 * (i / n) - .05, p[2], .175 - .085 * i / n] for i, p in enumerate(P)]


@old("mammals/asian-elephant", "Stegodon", "the stegodon of Asia, 8 million to 10,000 years ago, 3.3 m at the shoulder, a near cousin of the elephants whose teeth are ridged like a roof: its TUSKS, nearly 4 m long, ran so close together that the trunk had to hang to one side. On Flores a dwarf of its kind was hunted by the little people there", 1.26, body="#6c6258", skin="#6a6056", back="#5a5048", leg="#564d45", belly="#766b60")
def stegodon(d):
    grow(d, "temple", 1, .72, 1); drop(d, "^furrow$"); over(d, "tusk", pts=curve([[2.11, 1.78, .13, .12], [2.5, 1.35, .15, .118], [3.05, 1.05, .15, .108], [3.65, 1.02, .13, .09], [4.2, 1.28, .11, .06], [4.5, 1.6, .1, 0]], 20)); grow(d, "sheath", 1.25, 1.25, 1.1)
    s = shape(d, "trunk"); P = s["pts"]; n = len(P) - 1; s["pts"] = [[*p[:2], .36 * min(1, 1.6 * i / n), p[3]] for i, p in enumerate(P)]; move(d, "trunkTip", 0, 0, .36)


@old("mammals/asian-elephant", "Anancus", "the anancus of Europe's woods, 7 to 2 million years ago, 2.8 m at the shoulder: an elephant on rather short legs with a pair of perfectly STRAIGHT TUSKS up to 4 m long, longer than its body, with which it may have dug for roots; no lower ones any more", 1.1, body="#74685a", skin="#726658", back="#5e5346", leg="#5a5044", belly="#7e7262")
def anancus(d):
    grow(d, "temple", 1, .6, 1); drop(d, "^furrow$"); grow(d, "forehead", 1, .85, 1); over(d, "tusk", pts=[[2.11, 1.79, .2, .1], [2.9, 1.62, .27, .095], [3.7, 1.47, .33, .082], [4.5, 1.33, .38, .06], [5.15, 1.24, .41, 0]]); grow(d, "sheath", 1.2, 1.1, 1.1); ear_fin(d, .8, .82, .85); grow(d, "belly", 1, 1.15, 1.06)


@sp("mammals/moeritherium", "mammals/pygmy-hippo", "deep")
def moeritherium():
    d = base("mammals/tapir"); d["shy"] = 5; d["params"] = {}; drop(d, "^crest", "^trunk", "^earEdge$", "^jowlFold$", "^snout$"); lift(d, -.14, -.16); shorten(d, 1.4)
    for i in ("barrel", "belly", "loin", "back"): grow(d, i, 1.35, .84, .84)
    grow(d, "rump", 1.1, .84, .86); grow(d, "shoulder", 1.15, .88, .84); grow(d, "ham", 1, .9, .9); grow(d, "neck", 1.1, .85, .85); slimmer(d, ("fore", "hind"), 1.05, 1, 1.15)
    for i in ids(d, "^ear$"): grow(d, i, .8, .6, 1)
    c = shape(d, "cranium")["c"]; S = shape(d, "shoulder")["c"]; add(d, {"id": "neckCol", "type": "cone", "bone": "neck", "a": [S[0] - .05, S[1] + .02, 0], "b": [c[0] - .03, c[1] - .01, 0], "ra": .26, "rb": .17, "k": .1, "color": "@body"})
    f = shape(d, "face"); x, y = f["b"][0], f["b"][1]; add(d, {"id": "snoutM", "type": "ell", "bone": "head", "c": [x + .035, y - .005, 0], "r": [.1, .085, .1], "k": .04, "color": "@snout"}); add(d, {"id": "upLip", "type": "ell", "bone": "head", "c": [x + .1, y - .045, 0], "r": [.055, .06, .085], "k": .03, "color": "@snout"}); move(d, "lip", 0, -.02, 0)
    add(d, {"id": "nostrilM", "type": "sphere", "bone": "head", "op": "sub", "c": [x + .15, y - .02, .03], "r": .012, "k": .004, "color": "@nostril", "mirror": True}); add(d, horned("tuskU", [[x + .06, y - .08, .05, .018], [x + .075, y - .135, .056, .014], [x + .07, y - .17, .057, 0]], "@tusk")); add(d, horned("tuskL", [[x + .07, y - .12, .02, .015], [x + .13, y - .118, .022, .011], [x + .155, y - .105, .022, 0]], "@tusk")); e = d["sculpt"]["eyes"]; e["at"] = [e["at"][0] + .035, e["at"][1] + .03, e["at"][2]]; e["r"] *= .85
    recolor(d, body="#6a5e54", back="#584d45", muzzle="#6e6258", snout="#75685e", leg="#584d45", joint="#584d45", ear="#584d45", throat="#82756a", cheek="#6e6258", tail="#584d45", tusk="#e8dcc0", nostril="#1e1814")
    d["coats"] = [{"name": "grey-brown"}, {"name": "grey-brown"}, {"name": "dark", "body": "#4a423c", "back": "#3c3530", "snout": "#584e47"}]; d["_coats"] = "COATS: grey-brown, dark (guesses)"; d.pop("variants", None); d.pop("_variants", None)
    d["_about"] = ("MOERITHERIUM, the beast of Lake Moeris (2027-01-01, " + BY + ") -- EXTINCT: a cousin near the root of the elephants, from the swamps of the Fayum in Egypt 37 million years ago: 70 cm at the shoulder and over two metres long, a LOW LONG BARREL on short legs that lived like a small hippopotamus, eyes and ears high on the head, NO TRUNK but a thick mobile lip, "
                   "and second incisors just beginning to be tusks. From the tapir's sculpt, lower and a third longer. Coats: grey-brown, dark.")
    return resized(d, .9)


@old("mammals/platybelodon", "Phiomia", "a small early elephant of the Fayum in Egypt, 33 million years ago, 1.6 m at the shoulder: a SHORT TRUNK, small down-turned upper tusks, and a long lower jaw with two flat incisors at its end like a spade, hardly wider than the jaw", .68, body="#7e6c56", skin="#7c6a54", back="#685844", leg="#645440", belly="#8a7860", chin="#806e58", tail="#6a5a46")
def phiomia(d):
    drop(d, "^shovel", "^trunkFlat$"); over(d, "mandible", b=[2.42, 1.22, 0], ra=.19, rb=.11); grow(d, "jawSide", 1, 1, .85); add(d, {"id": "spade", "type": "ell", "bone": "head", "c": [2.49, 1.2, .045], "r": [.12, .028, .048], "rot": [0, 0, -8], "k": .004, "color": "@tusk", "mirror": True}); over(d, "tusk", pts=[[2.0, 1.56, .18, .055], [2.16, 1.42, .23, .048], [2.24, 1.27, .25, .032], [2.24, 1.16, .25, 0]])
    s = shape(d, "trunk"); P = s["pts"]; n = len(P) - 1; s["pts"] = [[2.07 + .4 * u - .06 * u * u, 1.66 - .34 * u, 0, .18 - .08 * u] for u in (i / n for i in range(n + 1))]; ear_fin(d, .62, .68, .72)


@old("mammals/platybelodon", "Barytherium", "the heavy beast of the Libyan desert when it was a river mouth, 34 million years ago, one of the first elephants of elephant's size, 2.3 m at the shoulder: a short trunk, and EIGHT SHORT TUSKS, four above and four below, that met like shears to crop water plants", .95, body="#6e665e", skin="#6c645c", back="#5a534c", leg="#565049", belly="#7a7168", chin="#6e665e", tail="#5e5750")
def barytherium(d):
    drop(d, "^shovel", "^trunkFlat$", "^tusk$"); over(d, "mandible", b=[2.2, 1.32, 0], ra=.2, rb=.15); over(d, "jawSide", c=[1.78, 1.34, 0]); s = shape(d, "trunk"); P = s["pts"]; n = len(P) - 1; s["pts"] = [[2.07 + .3 * u, 1.68 - .36 * u - .08 * u * u, 0, .2 - .07 * u] for u in (i / n for i in range(n + 1))]; ear_fin(d, .6, .66, .7)
    for i, (z, x) in enumerate(((.07, 2.27), (.16, 2.2))): add(d, horned(f"tuskU{i}", [[x - .06, 1.46, z, .042], [x + .01, 1.37, z + .012, .038], [x + .03, 1.27, z + .015, 0]], "@tusk")); add(d, horned(f"tuskL{i}", [[x - .1, 1.3, z * .8, .042], [x + .06, 1.27, z * .85, .037], [x + .17, 1.29, z * .9, 0]], "@tusk"))
    grow(d, "belly", 1, 1.15, 1.05)


# ---- South America, when it was an island -----------------------------------------------------------------------------
@old("mammals/black-rhinoceros", "Toxodon", "the toxodon of South America, 1.5 m at the shoulder and over a tonne, until 10,000 years ago: a hornless rhinoceros's body, high at the withers, with a hippopotamus's BROAD MUZZLE and chisel teeth bowed like a drawn bow. Darwin bought a skull of it for eighteen pence; boys had set it up to throw stones at the teeth", 1.1, body="#7a6450", front="#7a6450", muzzle="#8a7460", ear="#6a5644", leg="#66523f", foot="#5a4a3c", skin="#786250", back="#66523f", belly="#8a7460", dust="#6c5844", fold="#5a4838", lip="#8e7866", tail="#5e4c3c", tooth="#e0d2b0")
def toxodon(d):
    drop(d, "^horn", "^lipHook$", "^neckFold2$"); grow(d, "hump", 1.3, 1.5, 1.2); grow(d, "withers", 1, 1.25, 1.05); over(d, "face", a=[1.53, 1.06, 0], b=[1.86, .9, 0], ra=.175, rb=.14)
    add(d, {"id": "muzzleT", "type": "ell", "bone": "head", "c": [1.9, .88, 0], "r": [.13, .1, .175], "rot": [0, 0, -24], "k": .05, "color": "@muzzle"}); over(d, "lip", c=[1.95, .835, 0], r=[.07, .065, .15]); over(d, "lipLow", c=[1.88, .775, 0], r=[.11, .045, .135]); add(d, {"id": "incis", "type": "box", "bone": "head", "c": [1.985, .785, .034], "r": [.014, .03, .028], "k": .004, "color": "@tooth", "mirror": True}); move(d, "nostril", .035, -.012, .02)
    for i in ids(d, "^(barrel|saddle|withers|hump|rump|chest|neck|scapula|skull|cheek)$"): over(d, i, pat="coarse")


@old("mammals/platybelodon", "Pyrotherium", "the fire beast, named for the volcanic ash it lay in, Patagonia 28 million years ago, 1.5 m at the shoulder and 3 m long: an elephant's double that is none, on column legs, a SHORT TRUNK, four blunt tusks slanting from the upper jaw and two from the lower, and SMALL EARS", .62, body="#85745f", skin="#82725e", back="#6c5d4b", leg="#675846", belly="#928069", chin="#85745f", tail="#6c5d4b")
def pyrotherium(d):
    drop(d, "^shovel", "^trunkFlat$", "^tusk$"); over(d, "mandible", b=[2.14, 1.3, 0], ra=.19, rb=.13); over(d, "jawSide", c=[1.76, 1.34, 0]); s = shape(d, "trunk"); P = s["pts"]; n = len(P) - 1; s["pts"] = [[2.06 + .3 * u, 1.68 - .3 * u - .12 * u * u, 0, .19 - .08 * u] for u in (i / n for i in range(n + 1))]; ear_fin(d, .36, .4, .5); grow(d, "barrel" if ids(d, "^barrel$") else "belly", 1, 1.12, 1.06)
    for i, (z, x, L) in enumerate(((.07, 2.2, 1), (.15, 2.1, .7))): add(d, horned(f"tuskU{i}", [[x - .05, 1.46, z, .046], [x + .09 * L, 1.35, z + .02, .042], [x + .2 * L, 1.24, z + .03, 0]], "@tusk"))
    add(d, horned("tuskLow", [[2.1, 1.3, .06, .046], [2.27, 1.25, .065, .042], [2.4, 1.24, .065, 0]], "@tusk"))


@old("mammals/tapir", "Astrapotherium", "the lightning beast of Patagonia, 20 million years ago, 1.35 m at the shoulder and nearly 3 m long: like a tapir the size of a rhinoceros, long-bodied, strong before and WEAK BEHIND, a short trunk, a domed brow, and FOUR TUSKS, the canines, that whet each other like a boar's and never stop growing", 1.35, body="#75675a", muzzle="#6e6054", ear="#64574b", leg="#5c5046", tail="#5c5046", back="#61544a", throat="#8a7b6c", cheek="#75675a", snout="#6a5c50", crest="#4a4038", tusk="#e4d6b4", joint="#5c5046")
def astrapotherium(d):
    drop(d, "^crest", "^earEdge$"); grow(d, "rump", .95, .84, .82); grow(d, "ham", .95, .85, .82); grow(d, "barrel", 1.08, 1, 1); grow(d, "shoulder", 1, 1.06, 1); grow(d, "shoulderTop", 1, 1.25, 1); add(d, {"id": "dome", "type": "ell", "bone": "head", "c": [1.15, .87, 0], "r": [.13, .08, .11], "k": .04, "color": "@body"})
    add(d, horned("tuskU", [[1.3, .6, .068, .024], [1.325, .51, .092, .021], [1.3, .42, .1, 0]], "@tusk")); add(d, horned("tuskL", [[1.33, .53, .052, .022], [1.39, .565, .07, .019], [1.41, .635, .076, 0]], "@tusk")); add(d, {"id": "jawA", "type": "cone", "bone": "head", "a": [1.08, .6, 0], "b": [1.36, .53, 0], "ra": .09, "rb": .055, "k": .03, "color": "@muzzle"})


@old("mammals/chalicotherium", "Homalodotherium", "a hoofed beast of Patagonia that had given up hoofs for CLAWS, 17 million years ago, 1.4 m at the shoulder: higher before than behind, it rose on its hind legs to hook branches down, as the clawed chalicotheres did in the other world, to which it owes nothing; a short neck's head with a broad blunt snout", .72, body="#8a6c4c", front="#90724f", back="#6e5439", belly="#a88a66", head="#8a6c4c", cheek="#8a6c4c", muzzle="#6a5440", mane="#5a4430", leg="#6e5439", tail="#6e5439", chin="#9a7c5a", lip="#5a4636", foot="#5a4636", ear="#6a5038", nose="#2a211b")
def homalodotherium(d):
    drop(d, "^maneR$", "^muzzleSoft$", "^noseTip$"); over(d, "snout", a=[1.86, 2.56, 0], b=[2.17, 2.34, 0], ra=.145, rb=.12); over(d, "lip", c=[2.18, 2.235, 0], r=[.085, .05, .095]); over(d, "jaw", c=[2.0, 2.37, 0], r=[.18, .08, .1]); add(d, {"id": "nosePad", "type": "ell", "bone": "head", "c": [2.262, 2.31, 0], "r": [.045, .055, .075], "k": .02, "color": "@nose"}); drop(d, "^nostril$"); grow(d, "neckCol", 1.18); grow(d, "throatCol", 1, 1.3, 1.25); ear_fin(d, .9, .8, 1)
    ends(d, "tail", 1.1, 1.4)


@old("mammals/hyrax", "Hegetotherium", "a little hoofed beast that played the HARE in Patagonia 17 million years ago, 40 cm long: long hind legs folded under it, a rodent's ever-growing teeth, no tail to speak of, and small nails for hoofs; it fed the terror birds", .98, body="#b0905e", front="#b49566", head="#a88858", cheek="#c0a274", belly="#ecdcbc", muzzle="#8a6e4a", pad="#d8c4a0", ear="#a08256", earIn="#d8b89c", leg="#a88a5a", foot="#6a5238", glandR="#b0905e", gland="#b0905e", brow="#dcc8a0", chin="#ecdcbc", tail="#f0e4cc", nose="#4a3628", tooth="#ece0c0")
def hegetotherium(d):
    drop(d, "^gland"); ear_fin(d, 1.15, 2.1, 1.15); grow(d, "rump", 1, 1.14, 1.05); move(d, "rump", 0, .008, 0); grow(d, "chest", 1, .88, .88); grow(d, "loin", 1, .95, .92); d["sculpt"]["eyes"]["r"] *= 1.35; snout(d, 1.1, 1, .95)
    add(d, {"id": "thighB", "type": "ell", "bone": "legHLu", "c": [-.1, .1, .078], "r": [.06, .068, .036], "rot": [0, 0, 20], "k": .02, "color": "@body", "pat": "agouti", "mirror": True}); add(d, {"id": "hindF", "type": "ell", "bone": "footHL", "c": [-.085, .01, .072], "r": [.045, .01, .0155], "k": .01, "color": "@foot", "mirror": True}); add(d, {"id": "scutH", "type": "ell", "c": [-.222, .165, 0], "r": [.022, .026, .022], "k": .012, "color": "@tail", "hair": .8})


@old("mammals/springbok", "Thoatherium", "a horse that was no horse, Patagonia 17 million years ago, 70 cm long and as light as a gazelle: one of the litopterns, which went down to a SINGLE HOOF on each foot more perfectly than the true horse has ever done, in a land no horse would reach for 15 million years", .72, {"horns": False}, body="#a8824e", front="#a8824e", neck="#a8824e", head="#9a7648", muzzle="#5a4630", ear="#8a6a42", leg="#8a6a44", white="#dcc69c", stripe="#a8824e", throat="#c4a474", throatW="#c4a474", chin="#c4a474", blaze="#6a5032", limb="#a07a4a", upleg="#9a7648", ring="#dcc69c", belly="#dcc69c", mane="#4a3626")
def thoatherium(d):
    drop(d, "^flank", "^cheek[0-9]", "^eyeLine$", "^fan$", "^rumpW", "^blaze", "^tail$"); over(d, "muzzle", color="@muzzle"); snout(d, 1.18, 1.05, 1.1); ear_fin(d, .9, .8, .95); grow(d, "neck", 1, 1.1, 1.05); add(d, {"id": "tailT", "type": "tube", "bone": "tail", "pts": [[-.47, .735, 0, .022], [-.53, .67, 0, .018], [-.545, .56, 0, .013], [-.54, .47, 0, .005]], "k": .01, "color": "@mane", "hair": .8})
    for i in range(9): u = i / 8; x, y = .42 + .2 * u, .88 + .135 * u; add(d, horned(f"maneT{i}", [[x, y - .03, 0, .016], [x - .012, y + .016, 0, .011], [x - .03, y + .036, 0, 0]], "@mane", "neck", False, sides=5))


# ---- clawed horses ---------------------------------------------------------------------------------------------------
@sp("mammals/moropus", "mammals/chalicotherium", "deep")
def moropus():
    d = base("mammals/chalicotherium"); d["shy"] = 9; lift(d, -.12, .32); carry(d, d["neck"][:2], -6, 4)
    # its back slopes but a little: the trunk thrown higher behind, a draught horse's neck and head
    move(d, "loin", 0, .03, 0); grow(d, "hips", 1.02, 1.1, 1.0); grow(d, "chest", 1, .95, .9); grow(d, "belly", 1.05, .85, .9); grow(d, "shin", 1.05); snout(d, 1.12, 1, .95); grow(d, "maneR", .8)
    add(d, {"id": "loinTop", "type": "tube", "k": .08, "color": "@back", "pts": [[.3, 1.78, 0, .24], [-.15, 1.76, 0, .25], [-.55, 1.72, 0, .24]]})
    recolor(d, body="#9a7248", front="#a07a4e", back="#7a5836", belly="#c8a87c", head="#8e6a44", cheek="#9a764e", muzzle="#4e3a2a", mane="#3a2a1e", leg="#6a4c32", tail="#3e2c20", chin="#a8845a", ear="#6e5236", foot="#4a382a")
    d["coats"] = [{"name": "bay"}, {"name": "bay"}, {"name": "dun, dark legs", "body": "#b09468", "front": "#b49a70", "back": "#8a7048", "head": "#a08458", "cheek": "#a88e62", "leg": "#54402e"}]; d["_coats"] = "COATS: bay, dun (guesses)"
    d["variants"] = {"Tylocephalonyx": {"own": True, "scale": .9, "colors": {"body": "#7c6a54", "front": "#806e58", "back": "#5f5040", "head": "#786650", "cheek": "#806e58", "belly": "#a08c70", "leg": "#564637", "mane": "#4a3a2c", "dome": "#95795a"}, "sculpt": {"shape": [{"id": "dome", "type": "ell", "bone": "head", "c": None, "r": [.17, .18, .095], "rot": [0, 0, -38], "k": .04, "color": "@dome"}]}}}
    s = [1.02 * v for v in shape(d, "skull")["c"]]; d["variants"]["Tylocephalonyx"]["sculpt"]["shape"][0]["c"] = [s[0] + .035, s[1] + .175, 0]
    d["_variants"] = "VARIANTS: Tylocephalonyx (EXTINCT: a moropus of western North America, 15 million years ago, 2 m at the shoulder, with a high hollow DOME of bone on its crown, which the males may have butted or shown)"
    d["_about"] = ("MOROPUS, the slow-foot (2027-01-01, " + BY + ") -- EXTINCT: a clawed cousin of the horses that browsed America's woods 20 million years ago, 2.2 m at the shoulder, whole herds of it drowned together at Agate in Nebraska. From the chalicotherium's sculpt, whose back falls away like a gorilla's: here the hind legs are nearly as long as the fore, the back slopes but a little, "
                   "the head is a horse's -- and the feet bear great split CLAWS, lifted as it walks, to hook branches or dig roots. Coats: bay, dun. Variant: the domed Tylocephalonyx.")
    return resized(d, 1.02)


@old("mammals/chalicotherium", "Anisodon", "the chalicothere of Europe's woods, 15 million years ago, whose bones at Sansan in Gascony were long taken for two beasts, the claws for an anteater's: 1.5 m at the hips and 2.4 at the shoulder, arms LONGER than the gorilla's, knuckles to the ground; it sat down to eat", .92, body="#3e342c", front="#463a31", back="#8a8076", belly="#5a4c40", head="#3e342c", cheek="#4a3e34", muzzle="#2c241f", mane="#2a221c", leg="#342b24", tail="#342b24", chin="#5a4c40", ear="#342b24", foot="#241d19")
def anisodon(d):
    for i in ids(d, "^(hips|loin|chest|backLine|neckCol|throatCol|skull|cheek|jowl)$"): over(d, i, pat="shag")
    over(d, "backLine", color="@body"); paints(d, "silver", "ell", "@back", .1, c=[-.25, 1.95, 0], r=[.5, .3, .6]); grow(d, "neckCol", 1.12); ear_fin(d, .8, .75, 1)


# ---- rhinoceroses ----------------------------------------------------------------------------------------------------
@old("mammals/hippo", "Metamynodon", "the RHINOCEROS THAT LIVED AS A HIPPO in the rivers of Dakota 33 million years ago, 1.3 m at the shoulder and 3 m long: a barrel on short thick legs, no horn, the eyes high up, canine tusks; its bones fill old channels called after it", .88, body="#77695c", muzzle="#7e7062", ear="#6a5d51", leg="#685b4f", skin="#77695c", back="#64574b", belly="#8c7c6c", flank="#7c6e60", pink="#948072", front="#84766a", dark="#5a4e44", tail="#685b4f", tusk="#e2d6b8")
def metamynodon(d):
    drop(d, "^fold[12]$", "^orbitPink$"); over(d, "muzzle", c=[1.8, .95, 0], r=[.26, .17, .22]); over(d, "snoutFront", c=[1.93, .9, 0], r=[.13, .15, .19]); over(d, "pad", c=[1.87, .85, .13], r=[.16, .14, .1]); grow(d, "jaw", 1, .85, .75); grow(d, "throat", 1, .85, .85); move(d, "nares", -.04, -.07, 0); grow(d, "nares", .8); grow(d, "barrel", 1, .96, .9); grow(d, "flank", 1, .9, .9); grow(d, "belly", 1, .85, .85); ear_fin(d, 1.3, 1.5, 1.2)
    add(d, horned("tuskM", [[1.99, .78, .13, .036], [2.06, .86, .175, .031], [2.06, .95, .19, 0]], "@tusk"))


@old("mammals/pony", "Hyracodon", "the RUNNING RHINOCEROS of America, 30 million years ago, 75 cm at the shoulder: a rhinoceros as light and long-legged as a pony, hornless, three-toed, with a head somewhat too big for it, that trusted to its speed", .6, body="#8a7a66", back="#6e604f", flank="#a89882", leg="#5e5142", sock="#5e5142", pastern="#5e5142", mane="#4a3f33", muzzle="#6a5c4c", ear="#6e604f")
def hyracodon(d):
    drop(d, "^lk[A-L]", "^fl[0-9]", "^maneRidge$", "^tailFall"); side_toes(d, 1.5); head_scale(d, 1.16, pivot=[1.115, 1.431, 0]); snout(d, .92, 1.05, 1.12); grow(d, "barrel", 1, 1.03, 1); grow(d, "neck", 1, 1.02, 1.1); grow(d, "crest", 1, .7, 1); ear_fin(d, 1.05, 1, 1.15)
    a = shape(d, "tailDock"); add(d, {"id": "tailR", "type": "tube", "bone": "tail", "pts": [[*a["a"], .045], [a["b"][0] - .02, a["b"][1], 0, .032], [a["b"][0] - .02, a["b"][1] - .2, 0, .022], [a["b"][0] - .01, a["b"][1] - .32, 0, .012]], "k": .02, "color": "@back"}); drop(d, "^tailDock$")


@old("mammals/rhinoceros", "Stephanorhinus", "the forest and steppe rhinoceros of Europe and Asia through the warm spells of the ice age, 1.7 m at the shoulder, hunted at Schoeningen and Taubach: higher on its legs and slimmer than today's, TWO LONG HORNS on a bony partition of the nose, the head carried low. Its nearest living kin is the small hairy one of Sumatra", .98, body="#73604e", front="#7a6754", muzzle="#7e6c5a", ear="#66543f", leg="#5e4e3f", skin="#73604e", back="#5e4d3d", belly="#8a7662", dust="#665646", fold="#54453a", lip="#806e5c", tail="#54453a", horn="#3a332b")
def stephanorhinus(d):
    drop(d, "^neckFold", "^shoulderFold$", "^flankFold$"); grow(d, "barrel", 1, .9, .88); grow(d, "belly", 1, .8, .86); grow(d, "hump", 1, .9, .9); grow(d, "rump", 1, .95, .9); over(d, "lip", c=[2.235, .67, 0], r=[.085, .1, .16]); drop(d, "^mouth$")
    over(d, "horn", pts=curve([[2.08, .78, 0, .125], [2.2, 1.06, 0, .1], [2.24, 1.38, 0, .07], [2.19, 1.68, 0, .04], [2.1, 1.9, 0, 0]], 10)); over(d, "horn2", pts=curve([[1.88, .97, 0, .105], [1.97, 1.2, 0, .08], [1.99, 1.42, 0, .045], [1.96, 1.58, 0, 0]], 8))
    for i in ids(d, "^(barrel|saddle|withers|hump|rump|chest|neck|scapula|skull|cheek|belly)$"): over(d, i, pat="coarse")


@old("mammals/rhinoceros", "Menoceras", "the two-horned rhinoceros of Nebraska, 20 million years ago, no bigger than a large pig, 75 cm at the shoulder: the bull bore TWO SMALL HORNS SIDE BY SIDE at the tip of the nose, not one behind the other. Hundreds lie together in the bone bed at Agate", .44, body="#82705a", front="#88765f", muzzle="#8a7862", ear="#705f4b", leg="#67573f", skin="#82705a", back="#6c5b47", belly="#a08d74", dust="#6e5e48", fold="#5a4b3a", lip="#8c7a66", tail="#5e4f3c", horn="#4a4034")
def menoceras(d):
    drop(d, "^horn", "^neckFold", "^shoulderFold$", "^flankFold$", "^mouth$"); grow(d, "hump", 1, .55, .9); grow(d, "barrel", 1, .9, .88); grow(d, "belly", 1, .85, .86); slimmer(d, ("fore", "hind"), .95, 1, .88); over(d, "lip", c=[2.235, .67, 0], r=[.085, .1, .15]); head_scale(d, 1.1); ear_fin(d, 1.15, 1.15, 1.15)
    f = shape(d, "face"); x, y = f["b"][0], f["b"][1]; add(d, horned("hornS", [[x - .03, y + .13, .075, .075], [x + .015, y + .24, .115, .058], [x + .01, y + .36, .145, .036], [x - .02, y + .44, .155, 0]], "@horn"))


@old("mammals/black-rhinoceros", "Trigonias", "one of the first true rhinoceroses, Colorado 35 million years ago, 1.2 m at the shoulder: a rhinoceros BEFORE THE HORN, long in the body, the back straight, four toes still on the fore foot, its weapons a pair of chisel tusks below", .8, body="#85796a", front="#8a7e6f", muzzle="#8e8272", ear="#74695b", leg="#6c6154", foot="#665b4f", skin="#85796a", back="#6e6355", belly="#9c8f7e", dust="#71665a", fold="#5f5549", lip="#90846f", tail="#665b4f", tusk="#e2d6b8")
def trigonias(d):
    drop(d, "^horn", "^neckFold2$", "^lipHook$"); grow(d, "hump", 1, .6, .9); grow(d, "barrel", 1.02, .94, .9); grow(d, "belly", 1, .9, .88); snout(d, .94, 1, 1); ear_fin(d, 1.1, 1.1, 1.1); j = shape(d, "jaw")["c"]; add(d, horned("tuskT", [[j[0] + .2, j[1] - .07, .05, .02], [j[0] + .27, j[1] - .06, .066, .016], [j[0] + .31, j[1] - .025, .07, 0]], "@tusk"))


# ---- cattle, deer, giraffes -------------------------------------------------------------------------------------------
@old("mammals/african-buffalo", "Pelorovis", "the GIANT LONG-HORNED BUFFALO of Africa, 1.85 m at the shoulder, until 4000 years ago: the Cape buffalo's great cousin, whose horns spread THREE METRES and more from tip to tip. Herders and hunters of the green Sahara cut it life-size into the rocks of the Atlas and the Fezzan", 1.14, body="#3a2c22", fore="#33271f", head="#33271f", muzzle="#2a211b", ear="#3a2c22", leg="#2c221b", belly="#4a3a2d", tail="#2c221b", hornc="#4a4136", nose="#1a1512")
def pelorovis(d):
    drop(d, "^bossMid$"); over(d, "boss", r=[.1, .058, .11], c=[1.256, 1.42, .1]); over(d, "horn", pts=curve([[1.25, 1.43, .08, .1], [1.24, 1.45, .35, .098], [1.2, 1.4, .68, .088], [1.14, 1.37, 1.02, .07], [1.08, 1.47, 1.3, .047], [1.05, 1.66, 1.44, .024], [1.06, 1.78, 1.47, 0]], 26)); grow(d, "hump", 1, 1.15, .95); ear_fin(d, .85, .85, .85)


@old("mammals/deer", "Eucladoceros", "the BUSH-ANTLERED DEER of Europe and Asia, 2 million years ago, 1.7 m at the shoulder: each antler a comb of up to twelve points that branch again and again, the most tangled crown any deer has borne; the sabre-tooths at Senèze and Dmanisi hunted it", 1.36, body="#7a5a3c", back="#5f452d", upleg="#74563a", head="#6c5038", ear="#6a503a", throat="#8a6a4a", leg="#5c4431", muzzle="#4a382b", belly="#b89c76", patch="#d0b890", antler="#85694a", tine="#d8c49a", tailc="#8a6a4a")
def eucladoceros(d):
    drop(d, *NO_ANTLERS); grow(d, "neck", 1, 1.15, 1.2); over(d, "neck", pat="coarse")
    T = [[(-.01, .05, .03, .026), (.07, .1, .08, .021), (.18, .15, .13, .014), (.27, .27, .15, 0)], [(.08, .105, .085, .016), (.14, .2, .1, .011), (.17, .31, .09, 0)], [(-.09, .2, .15, .025), (.0, .3, .2, .02), (.08, .42, .24, .013), (.09, .55, .22, 0)], [(.0, .3, .2, .016), (.1, .32, .27, .011), (.2, .4, .3, 0)],
         [(-.17, .36, .26, .024), (-.12, .5, .33, .019), (-.05, .62, .37, .012), (-.05, .75, .35, 0)], [(-.12, .5, .33, .015), (-.18, .62, .41, .011), (-.18, .74, .44, 0)], [(-.24, .5, .36, .022), (-.33, .62, .41, .017), (-.37, .75, .42, .011), (-.34, .87, .39, 0)], [(-.33, .62, .41, .014), (-.43, .67, .48, .01), (-.49, .76, .5, 0)], [(-.25, .6, .44, .018), (-.22, .74, .53, .013), (-.17, .87, .55, 0)], [(-.22, .74, .53, .011), (-.27, .82, .6, .008), (-.27, .91, .62, 0)]]
    crowned(d, [(0, 0, 0, .036), (-.05, .1, .07, .034), (-.12, .24, .17, .031), (-.2, .4, .28, .028), (-.25, .54, .39, .023), (-.26, .66, .48, .016), (-.3, .8, .54, 0)], T, tip=.85)


def unstriped(d): drop(d, "^bar[0-9]", "^fbar[0-9]")


@old("mammals/okapi", "Palaeotragus", "one of the first giraffes, Africa and Asia 15 to 8 million years ago, 1.6 m at the shoulder: an okapi in body, lighter and longer of leg, without bars, and in the bull two LONG SLENDER horn cones, straight up over the eyes. Some see it in the beast of the god Seth, others in the chimaera", 1.04, body="#a87e50", face="#8e6a46", brow="#8a6440", ear="#a07a50", leg="#c8a878", sock="#c8a878", earRim="#4a3628", ossi="#3a2c22", tail="#a87e50", spotP="#86603a", white="#e0cba4")
def palaeotragus(d):
    unstriped(d); ear_fin(d, .78, .75, .8); drop(d, "^ossi"); c = shape(d, "cranium")["c"]; x, y = c[0] + .045, c[1] + .09
    add(d, {"id": "ossiL", "type": "cone", "bone": "head", "a": [x, y, .062], "b": [x - .04, y + .27, .098], "ra": .03, "rb": .011, "k": .012, "color": "@body", "mirror": True, "when": "bull"}); add(d, {"id": "ossiE", "type": "sphere", "bone": "head", "c": [x - .041, y + .275, .099], "r": .0125, "k": .004, "color": "@ossi", "mirror": True, "when": "bull"}); R = random.Random(6)
    for i in range(34): u = R.uniform(-.7, .6); paints(d, f"patchP{i}", "ell", "@spotP", .008, c=[u, R.uniform(.92, 1.3), .2], r=[R.uniform(.035, .06), R.uniform(.03, .05), .12], rot=[0, 0, R.uniform(-30, 30)], mirror=True)
    paints(d, "underP", "ell", "@white", .03, c=[0, .8, 0], r=[.45, .08, .16])


@sp("mammals/samotherium", "mammals/okapi", "deep")
def samotherium():
    d = base("mammals/okapi"); d["shy"] = 13; unstriped(d); long_neck(d, 1.62); carry(d, d["neck"][:2], 8, -6); ear_fin(d, .72, .7, .8); drop(d, "^ossi"); d["params"] = {"bull": True}
    c = shape(d, "cranium")["c"]; x, y = c[0] + .05, c[1] + .09; add(d, {"id": "ossicone", "type": "cone", "bone": "head", "a": [x, y, .06], "b": [x - .08, y + .2, .125], "ra": .034, "rb": .013, "k": .014, "color": "@body", "mirror": True, "when": "bull"}); add(d, {"id": "ossiTip", "type": "sphere", "bone": "head", "c": [x - .083, y + .207, .127], "r": .0145, "k": .004, "color": "@ossi", "mirror": True, "when": "bull"}); R = random.Random(9)
    grow(d, "chest", 1, 1.05, 1.05); grow(d, "withers", 1.1, 1.3, 1.1)
    for i in range(40): paints(d, f"patchP{i}", "ell", "@spotP", .008, c=[R.uniform(-.72, .6), R.uniform(.9, 1.35), .2], r=[R.uniform(.045, .075), R.uniform(.04, .06), .13], rot=[0, 0, R.uniform(-40, 40)], mirror=True)
    N = shape(d, "neck")["pts"]
    for i in range(1, len(N) - 1):
        for m in (-1, 1): paints(d, f"patchN{i}{m + 1}", "ell", "@spotP", .008, bone="neck", c=[N[i][0] + m * .035, N[i][1] - m * .05, N[i][3] * .75], r=[.045, .035, .07], rot=[0, 0, 40], mirror=True)
    recolor(d, body="#b8905c", face="#a07a50", brow="#94703f", ear="#a8855a", leg="#d4b888", sock="#d4b888", earRim="#4a3628", ossi="#33271e", tail="#a87e50", spotP="#8c6338", white="#e8d6b0")
    d["coats"] = [{"name": "tawny, brown patches"}, {"name": "tawny, brown patches"}, {"name": "dark", "body": "#8a6644", "spotP": "#5f4229", "face": "#7a5a3e"}]; d["_coats"] = "COATS: tawny and dark, both with brown patches (guesses)"
    X, Y = 1.1 * x, 1.1 * y
    d["variants"] = {"cow": {"params": {"bull": False}, "scale": .9}, "Shansitherium": {"own": True, "scale": .98, "colors": {"body": "#7a5638", "spotP": "#68472d", "face": "#6a4a32", "brow": "#5c4029", "leg": "#a88a62", "sock": "#a88a62", "ossi": "#9a8260"}, "sculpt": {"shape": [{"id": "ossicone", "drop": True}, {"id": "ossiTip", "drop": True},
        {"id": "palmS", "type": "fin", "bone": "head", "mirror": True, "when": "bull", "thick": .045, "color": "@ossi", "root": [[X + .07, Y - .03, .05], [X - .05, Y - .01, .06]], "edge": [[X + .1, Y + .12, .1], [X + .11, Y + .3, .18], [X + .06, Y + .42, .24], [X - .04, Y + .46, .27], [X - .12, Y + .38, .25], [X - .13, Y + .2, .16]]}]}}}
    d["_variants"] = "VARIANTS: cow (smaller, hornless); Shansitherium (EXTINCT: a heavier cousin from Shanxi in China, 9 million years ago, its two horn cones FLAT AND BROAD like a moose's palms, rising from above the eyes outward)"
    d["_about"] = ("SAMOTHERIUM, the beast of Samos (2027-01-01, " + BY + ") -- EXTINCT: the giraffe on its way, from the Aegean to China 7 million years ago, 1.7 m at the shoulder; its neck is longer than the okapi's and shorter than the giraffe's, a good metre, held forward and up. From the okapi's sculpt with the neck drawn out; the bull's horn cones lean back over the eyes. Its skulls washed from the cliffs of Samos "
                   "were known to the Greeks: a monster on a Corinthian vase, at which Heracles shoots, is taken for one. Coats: tawny, dark. Variants: cow; the palm-horned Shansitherium.")
    return resized(d, 1.1)


@old("mammals/moose", "Sivatherium", "SHIVA'S BEAST, the giant short-necked giraffe of India and Africa, 2.2 m at the shoulder and over a tonne: an okapi built like an ox, with two broad branching horn palms on the crown and two small cones over the eyes. It was alive when people walked; a copper figure from Kish looks so like it that some think Sumer still knew it", 1.14, body="#a47c50", back="#86623c", belly="#c8a880", front="#a47c50", neck="#a07850", head="#94704a", face="#8a6844", muzzle="#6a503a", lip="#7a5e46", leg="#c0a078", mane="#6a4c30", ear="#94704a", hornS="#7a6248", tipS="#d0bc92", patchC="#7e5a36")
def sivatherium(d):
    drop(d, "^bulb$", "^bell", "^dewlap", "^hump$", "^pedicle$", *[i for i in ids(d) if (shape(d, i).get("when") in ("bull", ["bull"]) and shape(d, i).get("bone") == "head")]); grow(d, "crest", 1, .7, 1); grow(d, "withers", 1.05, 1.1, 1.05); over(d, "face", r=[.27, .1, .092]); over(d, "bridge", c=[1.43, 1.53, 0], r=[.13, .065, .075]); over(d, "upLip", c=[1.53, 1.42, 0], r=[.075, .08, .075]); grow(d, "neck", 1, 1.1, 1.1); add(d, {"id": "nostrilS", "type": "ell", "bone": "head", "op": "sub", "color": "@nose", "c": [1.58, 1.465, .05], "r": [.02, .014, .016], "k": .005, "mirror": True})
    c = shape(d, "cranium")["c"]; x, y = c[0] - .03, c[1] + .09; add(d, {"id": "palmSv", "type": "fin", "bone": "head", "mirror": True, "thick": .045, "color": "@hornS", "root": [[x + .06, y, .05], [x - .07, y - .01, .055]], "edge": [[x + .08, y + .12, .16], [x + .1, y + .24, .29], [x + .17, y + .36, .36], [x + .06, y + .37, .4], [x - .03, y + .52, .44], [x - .1, y + .42, .43], [x - .24, y + .5, .44], [x - .22, y + .32, .36], [x - .14, y + .13, .17]]})
    add(d, {"id": "coneS", "type": "cone", "bone": "head", "a": [c[0] + .11, c[1] + .06, .06], "b": [c[0] + .125, c[1] + .2, .085], "ra": .04, "rb": .016, "k": .015, "color": "@hornS", "mirror": True}); R = random.Random(4)
    for i in range(30): paints(d, f"patchS{i}", "ell", "@patchC", .012, c=[R.uniform(-.7, .5), R.uniform(1.3, 1.75), .27], r=[R.uniform(.06, .1), R.uniform(.05, .085), .16], rot=[0, 0, R.uniform(-40, 40)], mirror=True)


# ---- the first big beasts after the dinosaurs --------------------------------------------------------------------------
@old("mammals/bear", "Barylambda", "one of the first great mammals, Colorado 56 million years ago, 2.5 m long and half a tonne: a ponderous leaf eater on thick legs with five-toed feet, a VERY SMALL HEAD and a TAIL as thick as a thigh, on which it may have propped itself to reach up, as the ground sloths did after it", 1.16, body="#7c6750", hump="#7c6750", head="#7a6650", cheek="#7c6750", muzzle="#66543f", ear="#66543f", leg="#67553f", belly="#9a8468", foot="#4e4032", tail="#7c6750", nose="#2c241d")
def barylambda(d):
    drop(d, "^ruffC$", "^nape$"); head_scale(d, .66); grow(d, "hump", 1, .7, .9); grow(d, "neck", .95, .78, .78); grow(d, "rump", 1, 1.14, 1.08); grow(d, "barrel", 1, 1.06, 1.02); ear_fin(d, .8, .7, .9); slimmer(d, ("fore", "hind"), 1.05, 1, 1.12); drop(d, "^tail$")
    add(d, {"id": "tail", "type": "tube", "bone": "tail", "pts": [[-.72, .82, 0, .22], [-.95, .7, 0, .17], [-1.18, .5, 0, .13], [-1.4, .31, 0, .095], [-1.62, .18, 0, .055], [-1.74, .13, 0, .02]], "k": .1, "color": "@body", "pat": "coarse"})


@old("mammals/pygmy-hippo", "Coryphodon", "the largest beast of its day, 55 million years ago, from Wyoming to Mongolia and in the warm swamps of Ellesmere near the pole, 1 m at the shoulder and 2.3 m long: a hippopotamus's life in a heavy low body, a broad muzzle with CANINE TUSKS, in the dark of the polar winter too", 1.18, body="#6b5d50", muzzle="#75675a", ear="#5f5246", leg="#5b4f44", tail="#5b4f44", skin="#6b5d50", back="#584c41", belly="#82735f", flank="#6f6153", pink="#87776a", front="#7a6b5e", dark="#4a4038", tusk="#e4d8b8")
def coryphodon(d):
    grow(d, "muzzle", .95, .9, .82); grow(d, "snoutFront", 1, .9, .8); grow(d, "pad", 1, .95, .85); ear_fin(d, 1.3, 1.4, 1.2); grow(d, "jaw", 1, .9, .85); drop(d, "^orbit$")
    for i in ids(d, "^(barrel|shoulder|rump|flank|neck|cranium|jowl)$"): over(d, i, pat="coarse")
    add(d, horned("tuskC", [[.91, .575, .06, .016], [.925, .52, .08, .014], [.91, .475, .086, 0]], "@tusk")); add(d, horned("tuskD", [[.925, .52, .045, .013], [.95, .57, .062, .011], [.945, .61, .068, 0]], "@tusk")); add(d, {"id": "tailC", "type": "tube", "bone": "tail", "pts": [[-.55, .74, 0, .05], [-.64, .62, 0, .035], [-.67, .48, 0, .025], [-.66, .38, 0, .01]], "k": .03, "color": "@back"})


@old("mammals/wolverine", "Pantolambda", "a sheep-sized mammal of New Mexico, 62 million years ago, one of the first to outgrow the little things that had outlived the dinosaurs, 1 m long: the grasping five-toed feet of a climber's child, a CAT'S ROUND HEAD with canines, a long strong tail; it ate leaves and perhaps flesh", 1.22, body="#7a6248", muzzle="#86705a", ear="#6a543e", leg="#5a4632", tail="#6e5840", band="#927858", brow="#8a7254", paw="#4a3a2b", belly="#a48c6a", nose="#2a211b", claw="#8a7a62")
def pantolambda(d):
    drop(d, "^browBand$"); head_scale(d, 1.02); grow(d, "rump", 1, .92, .9); ear_fin(d, .9, .8, 1); s = shape(d, "tail"); n = len(s["pts"]); s["pts"] = [[-.35 - .4 * i / (n - 1), .385 - .27 * (i / (n - 1)) ** .9, 0, .055 - .042 * i / (n - 1)] for i in range(n)]
    for i in ids(d, "^band[0-9]"): over(d, i, r=[.01, .09, .12])


@old("mammals/wolverine", "Periptychus", "a stout plant eater of the San Juan basin, 62 million years ago, 90 cm long and 20 kg, one of the condylarths from which the hoofed beasts come: a low thick body on short legs with five small HOOFS to a foot, and ridged bulbous teeth for hard fruit and roots", 1.12, body="#8a7656", muzzle="#6c5a42", ear="#74614a", leg="#6a583f", tail="#7c694c", band="#a48f6c", brow="#8a7656", paw="#5c4b36", nose="#30261d", claw="#3a3026")
def periptychus(d):
    drop(d, "^browBand$", "^band[1357]$"); grow(d, "barrel", 1, 1.02, 1.05); snout(d, 1.2, 1.1, 1.1); ear_fin(d, .9, .75, 1); s = shape(d, "tail"); n = len(s["pts"]); s["pts"] = [[-.35 - .25 * i / (n - 1), .375 - .2 * i / (n - 1), 0, .034 - .025 * i / (n - 1)] for i in range(n)]; s.pop("hair", None)
    for i in ids(d, "^band[0-9]"): over(d, i, c=[shape(d, i)["c"][0], .37, .12], r=[.022, .05, .12])
    for i in ids(d, "claw"): s = shape(d, i); s["pts"] = [[*p[:3], p[3] * 1.5] for p in s["pts"]]


if __name__ == "__main__": main()
