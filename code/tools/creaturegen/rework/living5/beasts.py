# beasts.py (2027-01-01) [alpaca black-rhinoceros hartebeest gray-langur peccary howler-monkey]: six beasts, each from its nearest kin's
# sculpt and rig (l5lib.py), reshaped in the kin's own metres and brought to size at the end
from l5lib import *

wool = lambda: dict(hair=.7, lumps={"amp": .008, "size": .06})      # (a new one for each shape: the sizes are scaled in place)


@sp("mammals/alpaca", "mammals/llama")
def alpaca():
    d = base("mammals/llama"); d.pop("mount", None); d["shy"] = 4
    # a deep fleece: trunk, neck and upper legs swollen with it, the face short and blunt under a topknot
    for id, f in (("chest", (1.1, 1.14, 1.3)), ("barrel", (1.06, 1.16, 1.28)), ("back", (1, 1.3, 1.3)), ("belly", (1.1, 1.35, 1.25)), ("rump", (1.1, 1.25, 1.35)), ("haunch", (1.1, 1.05, 1.5)), ("scapula", (1.2, 1, 1.4)), ("neckBase", (1.05, 1.1, 1.35)),
                  *((f"neck{i}", (1, 1.36 - .05 * i, 1.5 - .05 * i)) for i in range(5)), ("arm", (1.15, 1, 1.25)), ("thigh", (1.15, 1.05, 1.3))): grow(d, id, *f); over(d, id, **wool())
    for id, f in (("forearm", 1.42), ("gaskin", 1.3), ("ham", 1.15)):
        over(d, id, hair=.9); s = shape(d, id); s["pts"] = [[*p[:3], p[3] * (f - .28 * i / (len(s["pts"]) - 1))] for i, p in enumerate(s["pts"])]
    for id in ("cannon", "hcannon"): s = shape(d, id); s["ra"] *= 1.35; s["rb"] *= 1.1; s["hair"] = .6
    snout(d, .74, fy=1.02, fz=1.04); ear_fin(d, .95, .74, 1.1); d["sculpt"]["mesh"].update(tris=[13000, 2800], cell=.014)
    for id, c, r in (("topknot", [.69, 1.862, 0], [.07, .05, .066]), ("topknotF", [.75, 1.838, 0], [.045, .032, .05]), ("cheekWool", [.67, 1.72, .06], [.06, .075, .045])):
        add(d, {"id": id, "type": "ell", "bone": "head", "c": c, "r": r, "k": .03, "color": "@body", "pat": "agouti", **wool(), **({"mirror": True} if c[2] else {})})
    grow(d, "tailBrush", 1.2, 1.1, 1.5)
    recolor(d, body="#eee6d6", muzzle="#ddd2c0", ear="#e6dccb", leg="#e6ddcc", tail="#eee6d6", tuft="#eee6d6", nose="#4a3e36")
    c = lambda body, muz, leg=None: {"body": body, "muzzle": muz, "ear": body, "leg": leg or body, "tail": body, "tuft": body}
    d["coats"] = [{"name": "white"}, {"name": "white"}, {"name": "fawn", **c("#c69a66", "#a87e50")}, {"name": "brown", **c("#6e452c", "#54341f")}, {"name": "black", **c("#2a2422", "#1e1a18")}, {"name": "silver grey", **c("#8e8a86", "#6c6864")}]
    d["_coats"] = "COATS: white, fawn, brown, black, silver grey -- a few of the twenty-two the breeders count"
    d["_about"] = ("THE ALPACA (2027-01-01, " + BY + "), the llama's small cousin of the high Andes, 85 cm at the shoulder and some 1.4 m to the crown: from the llama's sculpt at .78, in a FLEECE so deep that trunk and neck are one soft column, a TOPKNOT falling over the eyes, a SHORT BLUNT face and short straight spear-shaped ears (the llama's are long and curved like "
                   "bananas). Bred from the vicuna six thousand years ago for its wool alone, never for burdens; cloth of it was the Inca's treasure, dearer than gold. Kept in herds on the altiplano of Peru and Bolivia above 3500 m; it hums.")
    return resized(d, .78)


@sp("mammals/black-rhinoceros", "mammals/rhinoceros")
def black_rhinoceros():
    d = base("mammals/rhinoceros"); d["mount"] = {"h": 2.25, "speed": 1.4}; d["shy"] = 5
    # no hump, the back hollow between shoulder and rump, a smaller and shorter head carried higher, a hooked upper lip
    grow(d, "hump", .8, .6, .8); move(d, "hump", -.04, -.16, 0); grow(d, "withers", 1, .95, .95); move(d, "saddle", 0, -.05, 0); move(d, "rump", 0, .03, 0); grow(d, "belly", 1, .92, .95)
    carry(d, [1.05, 1.35], 11, 5); snout(d, .84); head_scale(d, .94)
    drop(d, "^neckFold$", "^shoulderFold$", "^flankFold$"); f = shape(d, "face"); f["rb"] *= .78; lp = shape(d, "lip"); lp["r"] = [.085, .09, .1]; x, y = lp["c"][0], lp["c"][1]
    drop(d, "^mouth$")
    add(d, {"id": "lipHook", "type": "ell", "bone": "head", "c": [x + .07, y - .05, 0], "r": [.045, .09, .042], "rot": [0, 0, -16], "k": .035, "color": "@lip"}); add(d, {"id": "lipLow", "type": "ell", "bone": "head", "c": [x - .035, y - .07, 0], "r": [.075, .035, .07], "k": .025, "color": "@lip"})
    # two slim horns, the front one long and swept back, the hind nearly upright
    for id, L, r in (("horn", 1.12, .92), ("horn2", 1.15, 1.0)):
        s = shape(d, id); o = s["pts"][1]; s["pts"] = [[o[0] + (p[0] - o[0]) * L, o[1] + (p[1] - o[1]) * L, p[2], p[3] * r] for p in s["pts"]]
    ear_fin(d, 1.05, .92, 1.15)
    recolor(d, skin="#6a635c", back="#605a54", front="#746c64", body="#6a635c", leg="#5c554e", dust="#75695a", belly="#756b62", fold="#544e48", lip="#625a52", horn="#4a443c")
    d["coats"] = [{"name": "grey"}, {"name": "grey"}, {"name": "red with dust", "skin": "#8a6248", "back": "#7c563e", "dust": "#966a4a", "leg": "#7a5640", "belly": "#8c6a54"}]
    d["_about"] = ("THE BLACK RHINOCEROS, Diceros bicornis (2027-01-01, " + BY + "), no blacker than the white one: the browser of Africa's thornbush, from the white rhino's sculpt at .85, 1.5 m at the shoulder -- a HOOKED, GRASPING UPPER LIP to pluck twigs where the white has a broad mower's mouth, a shorter head carried HIGH, no hump on the neck, a HOLLOW back, rounder ears, two slim "
                   "horns, the front one often over half a metre. Short-sighted and quick to charge a noise. A hundred thousand in 1960, two and a half thousand in 1995, some six thousand now. Coats: grey, red with the dust it has rolled in.")
    return resized(d, .85)


@sp("mammals/hartebeest", "mammals/wildebeest")
def hartebeest():
    d = framed(base("mammals/oryx")); d["shy"] = 11; d["params"]["adult"] = True; d["sculpt"]["keep"] = []
    drop(d, "^flankBand$", r"^thighF\d", "^dorsal", "^throatStripe$", "^throatLow$", "^garter", "^blaze$", "^eyeStripe$", "^strap$", "^horn", "^ring", "^girth$")
    for i, c in (("arm", "@body"), ("knee", "@leg"), ("throat", "@body"), ("neckBase", "@body"), ("withers", "@body"), ("loin", "@body"), ("tailDock", "@body"), ("tailHair", "@tuft")): over(d, i, color=c)
    # the shoulders high and the back falling away to the rump, a slim body on thin legs
    lift(d, .13, -.04, .25, -.5); grow(d, "withers", 1.1, .8, 1.1); move(d, "withers", .13, -.02, 0); grow(d, "barrel", 1, 1.02, .92); grow(d, "neck", 1, .92, .88); grow(d, "neckBase", .95, .95, .88); grow(d, "breast", 1, 1, .9); grow(d, "tailHair", .55, .9, .6)
    add(d, {"id": "spine", "type": "tube", "color": "@body", "k": .09, "pts": [[.42, 1.25, 0, .055], [.14, 1.215, 0, .06], [-.14, 1.145, 0, .06], [-.42, 1.085, 0, .055], [-.6, 1.05, 0, .045]]})
    # the long narrow sad face: everything of the head thinner, drawn out in front of the eyes, the brow rising into the horns' pedestal
    for s in shapes(d):
        if region(s) == "head" and s.get("type") != "fin":
            map_shape(s, lambda p: [p[0], p[1], p[2] * .72])
            if "r" in s and isinstance(s["r"], list): s["r"][2] *= .8
            for k in ("ra", "rb"):
                if k in s: s[k] *= .86
    d["sculpt"]["eyes"]["at"][2] *= .8; snout(d, 1.3, fy=.95); grow(d, "jaw", 1.45, 1, 1); move(d, "jaw", .045, -.017, 0)
    sk = shape(d, "cranium")["c"]; a = math.radians(18); q = lambda u, v, z=0: [sk[0] + u * math.cos(a) - v * math.sin(a), sk[1] + u * math.sin(a) + v * math.cos(a), z]
    add(d, {"id": "pedicel", "type": "tube", "bone": "head", "pts": [q(.02, 0) + [.07], q(.0, .09) + [.055], q(-.012, .17) + [.047]], "k": .03, "color": "@head"})
    hp = [q(-.012, .15, .015) + [.032], q(-.01, .2, .04) + [.034], q(.02, .25, .09) + [.032], q(.07, .3, .125) + [.028], q(.09, .36, .13) + [.024], q(.05, .42, .12) + [.019], q(-.03, .46, .11) + [.012], q(-.1, .485, .105) + [0]]
    add(d, horned("horn", curve(hp, 18), "@horn", tip="@hornTip", tipAt=.7, when="adult"))
    for i in range(9):                                     # (the rings round the horns' lower half)
        p = curve(hp, 24)[3 + i * 2]; n = curve(hp, 24)[4 + i * 2]; t = [n[j] - p[j] for j in range(3)]; l = math.hypot(*t)
        add(d, {"id": f"ring{i}", "type": "tube", "bone": "head", "when": "adult", "mirror": True, "pts": [[p[j] - t[j] / l * .004 for j in range(3)] + [p[3] * 1.13], [p[j] + t[j] / l * .004 for j in range(3)] + [p[3] * 1.13]], "k": .003, "color": "@horn"})
    ear_fin(d, 1, 1.15, 1.1)
    recolor(d, body="#a87c4a", front="#a87c4a", back="#a07442", neck="#a47846", head="#98693c", muzzle="#7c5636", nose="#2a1e18", chin="#c0a078", gland="#2a1e18", ear="#a87f52", leg="#a07444", upleg="#a47848", belly="#d0b084", throat="#a87c4a", tail="#a07444", tuft="#1e1610", horn="#3a322a", hornTip="#1a1612")
    add(d, paint("rumpPale", [-.66, .95, 0], [.14, .2, .2], "@belly", .06))
    d["sculpt"]["shade"] = {"on": "@body", "back": .95, "belly": 1.12}
    d["coats"] = [{"name": "Coke's (kongoni)"}, {"name": "Coke's (kongoni)"}, {"name": "red hartebeest", "body": "#8a4c2a", "back": "#703a20", "neck": "#7c4226", "head": "#4a2a1c", "muzzle": "#3a2218", "leg": "#3c261a", "upleg": "#5a3420", "belly": "#d0a878", "ear": "#a06844", "throat": "#8a4c2a"}, {"name": "lelwel", "body": "#9c6636", "back": "#8e5a2e", "neck": "#945e32", "head": "#8a582e", "leg": "#6e4628", "throat": "#9c6636"}]
    d["variants"] = {"calf": {"scale": .5, "params": {"adult": False}}}
    d["_about"] = ("THE HARTEBEEST, Alcelaphus buselaphus (2027-01-01, " + BY + "), 1.25 m at the shoulder: the wildebeest's near cousin, on the oryx's sculpt -- SHOULDERS HIGH and the back sloping down, thin legs, and a very LONG NARROW FACE ending above in a bony PEDESTAL on which the ringed horns stand close together, bending out, forward and sharply back. "
                   "Sandy fawn, the rump pale. Herds of it stand about the savannas, one always on a termite hill as sentry, and it outruns most things for longest. The northern kind, once kept in Egypt and drawn in its tombs, died out in the 1920s. Coats: Coke's, red hartebeest of the south, lelwel; variant calf.")
    return resized(d, 1.0)


@sp("mammals/peccary", "mammals/boar")
def peccary():
    d = base("mammals/boar"); d.pop("mount", None); d["shy"] = 9; d["params"] = {"adult": True}
    drop(d, "^stripe", "^tusk$", "^disc$", "^nostril$"); d["sculpt"]["keep"] = []; d["tail"].update(r1=.012, r2=.008, R=.06)
    # round and short, big-headed, on thin little legs, with no tail to speak of
    shorten(d, .84); over(d, "crest", k=.05); move(d, "crest", 0, -.075, 0); move(d, "crestN", 0, -.06, 0); grow(d, "withers", .9, .7, .95); move(d, "withers", -.06, -.06, 0); grow(d, "barrel", 1, 1.14, 1.04); grow(d, "rump", 1, 1.12, 1.05); grow(d, "ham", 1, 1, .95); grow(d, "neck", 1, 1.1, 1); grow(d, "belly", 1, 1.3, 1)
    slimmer(d, ("fore", "hind"), .82, 1, .82); head_scale(d, 1.06); snout(d, .9); ear_fin(d, .8, .78, .9)
    for s in shapes(d):
        if region(s) in ("body", "neck", "head") and s.get("type") != "fin" and s.get("pat"): s["hair"] = .75
    sn = shape(d, "snout")["c"]
    add(d, {"id": "disc", "type": "ell", "bone": "head", "c": [sn[0] + .028, sn[1], 0], "r": [.012, .046, .05], "rot": [0, 0, -6], "k": .005, "kc": .003, "color": "@nose", "wet": .35}); add(d, {"id": "nostril", "type": "sphere", "bone": "head", "op": "sub", "c": [sn[0] + .041, sn[1], .018], "r": .011, "k": .004, "color": "@nostril", "mirror": True})
    nk = shape(d, "neck")["c"]
    add(d, {"id": "collar", "type": "ell", "op": "paint", "bone": "neck", "c": [nk[0] - .035, nk[1] + .07, 0], "r": [.028, .29, .4], "rot": [0, 0, -24], "kc": .03, "color": "@collar"})
    recolor(d, body="#55504a", back="#3a3632", belly="#6a645c", cheek="#68625a", crest="#24211e", muzzle="#5a5048", leg="#3a3430", ear="#3e3a34", nose="#8a7268", collar="#cfc4ac", tail="#3a3632", stripe=None, tusk=None)
    d["variants"] = {"piglet": {"scale": .4, "colors": {"body": "#9a6c48", "back": "#7c5436", "belly": "#b08a64", "cheek": "#a07650", "crest": "#4a3222", "leg": "#8a6244"}}, "white-lipped": {"scale": 1.12, "colors": {"body": "#3a322c", "back": "#26201c", "belly": "#4a4038", "collar": "#3a322c", "cheek": "#d8ccb8", "crest": "#1a1613"}}}
    d["_variants"] = "VARIANTS: piglet (reddish); white-lipped (the larger kind of the deep forest: no collar, white jaws)"
    d["_about"] = ("THE COLLARED PECCARY, Dicotyles tajacu, the javelina (2027-01-01, " + BY + "): the New World's pig that is no pig, 48 cm at the shoulder; the boar's sculpt at .5 made round and short, with a head too big for it on thin little legs, a coat of stiff GRIZZLED BRISTLES that rise along the spine, a pale COLLAR over the shoulders and hardly any TAIL. Its tusks point DOWN and "
                   "stay hidden. It goes in bands that smell one another out by a musk gland on the back, clacks its teeth when angry and eats prickly pear, spines and all, from Arizona to Argentina; the Maya hunted and painted it.")
    return resized(d, .52)


@sp("mammals/gray-langur", "mammals/macaque")
def gray_langur():
    d = base("mammals/guenon"); d["shy"] = 4
    grow(d, "chest", 1, .96, .92); grow(d, "belly", 1, .9, .9); lift(d, .035)
    drop(d, "^browBand$", "^throatW$", "^whiskTip$")
    # the black face in a fringe of pale hair: the whiskers laid back, a cap peaked over the brow
    over(d, "whisk", color="@ruff", c=[.262, .508, .034], r=[.016, .034, .012], hair=1.0); over(d, "crown", color="@ruff", r=[.04, .016, .036]); over(d, "chinW", color="@ruff")
    add(d, {"id": "fringe", "type": "ell", "bone": "head", "c": [.281, .5515, 0], "r": [.014, .0085, .031], "rot": [0, 0, 24], "k": .008, "kc": .004, "color": "@ruff", "hair": 1.0})
    for p in range(5): a = -50 + 25 * p; add(d, {"id": f"lash{p}", "type": "horn", "bone": "head", "pts": [[.284, .546, .03 * math.sin(math.radians(a)), .003], [.301, .554, .034 * math.sin(math.radians(a)), .0016], [.314, .552, .037 * math.sin(math.radians(a)), 0]], "color": "@face", "sides": 4})
    # the tail half again the body's length, up from the rump and forward over the back
    drop(d, "^tail"); path = curve([[-.19, .425, 0], [-.235, .47, 0], [-.27, .56, 0], [-.255, .66, 0], [-.18, .735, 0], [-.07, .755, 0], [.03, .715, 0], [.09, .64, 0], [.105, .57, 0]], 34)
    add(d, {"id": "tail", "type": "sweep", "bones": ["tail", "tail1", "tail2", "tail3"], "pts": [[*p, .0125 - .005 * i / 33] for i, p in enumerate(path)], "k": .008, "color": "@tail", "pat": "agouti"})
    d["tail"] = {"path": [p[:2] for p in path[::6]] + [path[-1][:2]], "r1": .0125, "r2": .0075, "sway": 6, "speed": .4}
    recolor(d, body="#857c6c", belly="#b8aa90", ruff="#d6cdbc", white="#d6cdbc", brow="#d6cdbc", face="#1a1717", ear="#1e1a1a", earIn="#2a2422", hand="#1c1918", leg="#787060", tail="#7e7666", eye="#6a3e1a")
    d["coats"] = [{"name": "grey"}, {"name": "grey"}, {"name": "golden grey", "body": "#b0986e", "belly": "#dcc8a0", "ruff": "#dccaa6", "leg": "#a89068", "tail": "#a88f66"}, {"name": "Himalayan, pale-headed", "body": "#86807a", "ruff": "#ece8de", "belly": "#e0d8ca", "leg": "#7c766e", "tail": "#8c867e", "scale": 1.12}]
    d["_coats"] = "COATS: the grey langur of the northern plains, the golden grey, the Himalayan with its near-white head"
    d["_about"] = ("THE GRAY LANGUR, Semnopithecus entellus (2027-01-01, " + BY + "): the HANUMAN MONKEY, sacred in India to the monkey god who burnt his face and hands black in Lanka's fire. From the guenon's sculpt, larger and slimmer, 65 cm in the body and a metre of TAIL carried in a high loop forward over the back; long thin limbs, silver-grey, FACE, HANDS AND FEET BLACK, the face in a fringe of pale "
                   "hair with lashes standing out from the brow. It eats leaves, sits about temples and station roofs by the dozen unmolested, and barks at tigers for the deer's sake.")
    return resized(d, 1.42)


@sp("mammals/howler-monkey", "mammals/spider-monkey")
def howler_monkey():
    d = base("mammals/spider-monkey"); d["shy"] = 4
    # thickset where the spider monkey is a skeleton: limbs half as thick again and shorter, a deep chest hunched forward
    for id in ("arm", "thigh"): s = shape(d, id); s["pts"] = [[*p[:3], p[3] * 1.34] + p[4:] for p in s["pts"]]; s["hair"] = .7
    lift(d, -.07); d["tail"]["path"] = [[x, y - .07] for x, y in d["tail"]["path"]]; grow(d, "chest", 1.05, 1.08, 1.2); grow(d, "shoulder", 1.1, 1.3, 1.15); grow(d, "neck", 1.15, 1.25, 1.35); grow(d, "back", 1, 1.15, 1.1); grow(d, "belly", 1, 1.05, 1.1); over(d, "belly", color="@body")
    head_scale(d, 1.3)
    j = shape(d, "jaw")["c"]; m = shape(d, "muzzle"); grow(d, "muzzle", 1.1, 1.15, 1.2); over(d, "muzzle", color="@face"); over(d, "eyeRingL", color="@face"); over(d, "jaw", color="@beard", hair=.9); grow(d, "jaw", 1.15, 1.35, 1.4)
    # the swollen THROAT: a resonating bone the size of a lemon under a beard
    add(d, {"id": "throatSac", "type": "ell", "bone": "head", "c": [j[0] - .028, j[1] - .024, 0], "r": [.046, .038, .038], "k": .018, "color": "@beard", "pat": "agouti", "hair": 1.0})
    for i, (x, y, r) in enumerate(((.012, -.034, .024), (-.012, -.052, .027), (-.04, -.05, .024))): add(d, {"id": f"beard{i}", "type": "ell", "bone": "head", "c": [j[0] + x, j[1] + y, 0], "r": [r, r * 1.05, r * 1.25], "k": .014, "color": "@beard", "pat": "agouti", "hair": 1.0})
    for p in shape(d, "tail")["pts"]: p[3] *= 1.3
    recolor(d, body="#70401f", crown="#5a2e18", tail="#64381c", belly="#7a4a2c", limb="#4a2616", hand="#2a1a16", face="#2e2422", skin="#3a2c28", beard="#4a2212", eye="#5a3418")
    d["coats"] = [{"name": "red howler"}, {"name": "red howler"}, {"name": "black howler, male", "body": "#1e1a18", "crown": "#1a1614", "tail": "#1e1a18", "limb": "#181412", "beard": "#141110", "belly": "#2a2422"}, {"name": "black howler, female", "body": "#c8a468", "crown": "#b89258", "tail": "#b89258", "limb": "#a8844e", "beard": "#c0985c", "belly": "#d8bc88", "scale": .85},
                  {"name": "mantled howler", "body": "#2a221e", "crown": "#241c18", "tail": "#241c18", "limb": "#201916", "beard": "#2a211c", "belly": "#a8743c"}]
    d["_coats"] = "COATS: the red howler of the Amazon and Orinoco, the black howler (the male black, the female straw-coloured), the mantled howler of Central America with its golden flanks"
    d["_about"] = ("THE HOWLER MONKEY, Alouatta (2027-01-01, " + BY + "), here the red howler, 60 cm and as much again of tail: the loudest beast on land. From the spider monkey's sculpt, THICKSET and heavy-shouldered, a broad black bare face over a deep jaw and a BEARDED, SWOLLEN THROAT in which a hollow bone makes the dawn roar that carries five kilometres through the forest -- heard first it is taken "
                   "for a jaguar or a storm. The tail is a fifth hand, bare-skinned under its tip. It eats leaves and dozes most of the day. Two howler gods were the scribes of the Maya.")
    return resized(d, 1.08)


if __name__ == "__main__": main()
