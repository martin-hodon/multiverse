# game.py (2027-01-01) [white-tailed-deer chital muntjac nilgai dik-dik duiker civet agouti tanuki] -- deer, antelopes and three small beasts of the
# woods, each from its nearest kin's frame and sculpt (l5lib.py; the deer as deer.py has them), reshaped in the kin's metres and sized at the end
from l5lib import *
from deer import stag, tine, SKIN
SPECIES.clear()                            # (deer.py's own species are its own to write)


def antlers(d, beam, tines, tip=.75):
    """a pair of antlers from the crown: points [x, y, z, r] from its root"""
    c = shape(d, "cranium")["c"]; B = [c[0] - .012, c[1] + .055, .03]; at = lambda P: [[B[j] + p[j] for j in range(3)] + [p[3]] for p in P]
    add(d, tine("beam", at(beam), tip=tip))
    for i, t in enumerate(tines): add(d, tine(f"tine{i}", at(t), tip=.45))


def doe(d, s): d["variants"] = {"doe": {"params": {"antlers": False}, "scale": s}}


def face_marks(d, ring=True):
    """a pale ring round the eye, a pale band behind the black nose"""
    e = d["sculpt"]["eyes"]["at"]; m = shape(d, "muzzle")["c"]
    if ring: add(d, paint("eyeRing", [e[0], e[1], e[2]], [.036, .03, .03], "@chin", .008, "head", mirror=True))
    add(d, paint("noseBand", [m[0] - .012, m[1] - .008, 0], [.016, .05, .06], "@chin", .008, "head", rot=[0, 0, -26]))


@sp("mammals/white-tailed-deer", "mammals/deer")
def white_tailed_deer():
    d = stag(); drop(d, "^fspot", "gland"); d["params"]["fallow"] = False; d["params"].update(calm=True, flag=False); d["shy"] = 18
    slimmer(d, ("fore", "hind"), .94, 1, .9); grow(d, "neck", 1, .96, .95); grow(d, "chest", 1, .96, .95); grow(d, "barrel", .97, 1, .95); snout(d, .94); ear_fin(d, 1.05, 1.12, 1.12); grow(d, "rumpPatch", .8, .7, .8)
    face_marks(d); add(d, paint("bib", [1.08, 1.4, 0], [.06, .07, .07], "@patch", .015, "neck")); add(d, paint("under", [-.1, .84, 0], [.55, .06, .2], "@patch", .04))
    # the long broad tail: hanging, brown with a white rim -- or thrown up, the FLAG
    drop(d, "tail", "dock")
    for id, c, r, rot, col, when in (("tail", [-1.09, .96, 0], [.042, .17, .064], -14, "@back", "calm"), ("tailRim", [-1.062, .945, 0], [.024, .175, .07], -14, "@patch", "calm"), ("flagW", [-1.05, 1.24, 0], [.045, .2, .1], 12, "@patch", "flag"), ("flagB", [-1.015, 1.23, 0], [.03, .17, .06], 12, "@back", "flag")):
        add(d, {"id": id, "type": "ell", "bone": "tail", "c": c, "r": r, "rot": [0, 0, rot], "k": .02, "kc": .01, "color": col, "hair": .9, "when": when})
    # THE ANTLERS: a beam that leans back, then swings out and FORWARD over the face, its points all standing up from it, none forked
    antlers(d, [(0, 0, 0, .028), (-.045, .07, .04, .027), (-.1, .17, .13, .025), (-.1, .27, .24, .023), (-.01, .33, .32, .02), (.12, .355, .325, .016), (.25, .37, .26, .011), (.32, .4, .18, 0)],
            [[(-.03, .05, .03, .017), (.01, .12, .03, .012), (.03, .19, .03, 0)], [(-.1, .22, .18, .019), (-.1, .36, .2, .016), (-.06, .5, .19, 0)], [(-.03, .32, .3, .017), (-.03, .45, .31, .013), (.01, .57, .28, 0)], [(.1, .355, .325, .014), (.11, .44, .33, .011), (.14, .52, .3, 0)]], .8)
    recolor(d, body="#996b49", back="#875b3d", upleg="#92684a", head="#88634c", ear="#816451", throat="#966e50", leg="#926a4c", muzzle="#624b3c", chin="#f0e8d8", patch="#f6f0e4", nose="#14100e", belly="#e8d8bc", earIn="#e0d2bc", antler="#917e61", tine="#e0d4b4")
    d["coats"] = [{"name": "summer, red-brown"}, {"name": "summer, red-brown"}, {"name": "winter, grey-brown", **dict(zip(SKIN, ("#80705e", "#6c5c4c", "#786856", "#766858", "#70645a", "#86786a", "#786a58"))), "belly": "#c8bca8"}]
    doe(d, .84); d["variants"]["flagged"] = {"params": {"calm": False, "flag": True}}
    d["_variants"] = "VARIANTS: doe (smaller, no antlers); flagged (the tail thrown up, the alarm)"
    d["_about"] = ("THE WHITE-TAILED DEER, Odocoileus virginianus (2027-01-01, " + BY + "): the commonest large animal of North America, from Canada's woods to Peru; this is the buck, 95 cm at the shoulder, from the red deer's sculpt at .78 -- slim, a white throat, a white ring round the eye and a black nose, and a LONG BROAD TAIL, "
                   "brown above and white beneath, thrown up like a flag when it bounds away (variant `flagged`). The ANTLERS lean back, then swing out and FORWARD over the face, the points rising from the beam one behind another. Food and clothing of every people east of the Rockies, and holy meat to the Maya. Coats: red-brown in summer, grey-brown in winter.")
    return resized(d, .78)


@sp("mammals/chital", "mammals/fallow-deer")
def chital():
    d = stag(); d["params"]["fallow"] = True; d["shy"] = 14; drop(d, "gland")
    drop(d, *[f"fspot{i}" for i in range(2, 99, 3)])
    for s in shapes(d):
        if s["id"].startswith("fspot"): s["r"] *= 1.3
    d["sculpt"]["mesh"].update(tris=[15000, 3000], cell=.012); slimmer(d, ("fore", "hind"), .95, 1, .92); grow(d, "barrel", 1, 1, .95); grow(d, "rumpPatch", .9, .8, .8); snout(d, .96)
    face_marks(d, False); add(d, paint("bib", [1.1, 1.4, 0], [.09, .1, .08], "@patch", .012, "neck")); add(d, paint("under", [-.1, .85, 0], [.55, .05, .2], "@patch", .03))
    add(d, paint("backLine", [-.4, 1.25, 0], [.75, .07, .03], "@line", .02, rot=[0, 0, -3]))
    drop(d, "tail"); add(d, {"id": "tail", "type": "cone", "bone": "tail", "a": [-1.06, 1.08, 0], "b": [-1.14, .78, 0], "ra": .034, "rb": .014, "k": .02, "color": "@back", "hair": .6}); add(d, {"id": "tailW", "type": "cone", "bone": "tail", "a": [-1.04, 1.04, 0], "b": [-1.118, .78, 0], "ra": .028, "rb": .014, "k": .01, "color": "@patch", "hair": .6})
    # the LYRE: long thin beams back, out and up, a brow tine at the root and one fork near the top
    antlers(d, [(0, 0, 0, .03), (-.06, .07, .05, .028), (-.17, .24, .17, .025), (-.24, .45, .27, .023), (-.24, .66, .3, .02), (-.18, .84, .26, .015), (-.1, .98, .2, 0)],
            [[(-.02, .035, .02, .02), (.06, .09, .05, .017), (.13, .19, .07, .012), (.15, .3, .07, 0)], [(-.245, .6, .295, .016), (-.3, .72, .28, .012), (-.31, .83, .24, 0)]], .88)
    recolor(d, body="#aa7246", back="#8f5935", upleg="#a7754d", head="#9d7553", ear="#916b4d", throat="#ac7d56", leg="#b58a63", muzzle="#83654f", chin="#f4ecdc", patch="#f8f2e6", fspot="#faf4e8", belly="#f2e8d4", earIn="#ece0cc", line="#36251a", antler="#82694c", tine="#dccaa0", nose="#16110e")
    doe(d, .84)
    d["_about"] = ("THE CHITAL, Axis axis, the spotted deer of India (2027-01-01, " + BY + "): the default deer of its forests and the tiger's daily bread; the buck 90 cm at the shoulder, from the red deer's sculpt at .74 -- bright rufous with ROWS OF WHITE SPOTS all its life, a dark line down the back, a white bib, a long tail, and slender THREE-POINTED "
                   "ANTLERS in a tall lyre, up to a metre long. It goes in herds of dozens with the langurs, who drop it leaves and shout for it when the cat comes. It was in this deer's park at Sarnath that the Buddha first taught. Variant `doe`: smaller, no antlers.")
    return resized(d, .74)


@sp("mammals/muntjac", "mammals/roe-deer")
def muntjac():
    d = stag(); drop(d, "^fspot", "dock", "rumpPatch", "gland"); d["params"]["fallow"] = False; d["shy"] = 15
    # a hunched little body, the rump its highest point, short thin legs, a big wedge of a head carried low
    lift(d, -.16, -.1); move(d, "loin", 0, .05, 0); grow(d, "loin", 1, 1.2, 1.05); move(d, "rump", 0, .055, 0); grow(d, "rump", 1, 1.1, 1.08); grow(d, "withers", .9, .75, .9); slimmer(d, ("fore", "hind"), .95, 1, .92); shorten(d, .86)
    grow(d, "neck", 1, .95, .95); head_scale(d, 1.28); snout(d, .88); ear_fin(d, .95, .85, 1.1)
    c = shape(d, "cranium")["c"]; n = shape(d, "nose")["c"]
    P = [[c[0] + .09, c[1] + .055, .03], [c[0] + .035, c[1] + .1, .048], [c[0] - .06, c[1] + .17, .062]]       # (the long furred pedicles run down the brow as two ribs)
    add(d, {"id": "pedicle", "type": "tube", "bone": "head", "pts": [P[0] + [.016], P[1] + [.022], P[2] + [.024]], "k": .015, "color": "@brow", "mirror": True, "when": "antlers", "pat": "agouti"})
    add(d, paint("browV", [0, 0, 0], [1, 1, 1], "@line", .004, "head")); s = shape(d, "browV"); s.pop("c"); s.pop("r"); s.update(type="tube", pts=[[c[0] + .17, c[1] - .005, .014, .012], P[0] + [.014], [c[0] + .035, c[1] + .09, .03, .014]], mirror=True)
    add(d, tine("beam", [P[2] + [.022], [P[2][0] - .05, P[2][1] + .07, .09, .02], [P[2][0] - .07, P[2][1] + .15, .1, .014], [P[2][0] - .03, P[2][1] + .2, .075, 0]], tip=.6)); add(d, tine("brow", [P[2] + [.014], [P[2][0] + .03, P[2][1] + .035, .07, .01], [P[2][0] + .045, P[2][1] + .065, .07, 0]]))
    m = shape(d, "muzzle")["c"]; add(d, horned("tusk", [[m[0] - .075, m[1] - .02, .038, .007], [m[0] - .085, m[1] - .055, .046, .005], [m[0] - .105, m[1] - .08, .048, 0]], "@tine", sides=5, when="antlers"))
    drop(d, "tail"); t = shape(d, "rump")["c"]; x, y = t[0] - .2, t[1] + .02
    add(d, {"id": "tail", "type": "cone", "bone": "tail", "a": [x + .03, y, 0], "b": [x - .05, y - .2, 0], "ra": .04, "rb": .022, "k": .02, "color": "@back", "hair": .7}); add(d, {"id": "tailW", "type": "cone", "bone": "tail", "a": [x + .045, y - .05, 0], "b": [x - .03, y - .21, 0], "ra": .035, "rb": .02, "k": .01, "color": "@patch", "hair": .7})
    add(d, paint("under", [-.1, .76, 0], [.5, .08, .14], "@patch", .04))
    recolor(d, body="#905c3c", back="#7c4c32", upleg="#81563d", head="#996b49", ear="#715341", throat="#bb9575", leg="#533c2f", muzzle="#7f5e47", chin="#efe4d0", patch="#f4ecdc", belly="#dcbc94", earIn="#d8c4a8", line="#211713", brow="#996b49", antler="#8a7454", tine="#e4dcc4", nose="#16110e")
    d["coats"] = [{"name": "red (India, southern China)"}, {"name": "red (India, southern China)"}, {"name": "Reeves's, chestnut-grey", "scale": .92, "body": "#80614a", "back": "#674b37", "leg": "#45352b", "upleg": "#6e5442", "throat": "#af9981"}]
    doe(d, .95)
    d["_about"] = ("THE MUNTJAC, Muntiacus (2027-01-01, " + BY + "): the BARKING DEER of the undergrowth from India to southern China and Java, 50 cm at the shoulder, one of the oldest kinds of deer; from the red deer's sculpt at .44 -- HUNCHED, the rump higher than the withers, on short thin legs; a wedge-shaped face with a BLACK V down the brow, where two long "
                   "FURRED PEDICLES run up as ribs and bear each a little hooked antler; the buck also carries two TUSKS. Alone and wary, it goes head down through bamboo and barks like a dog, for an hour if it smells a tiger. Coats: red, Reeves's. Variant `doe`: no antlers, no tusks.")
    return resized(d, .46)


@sp("mammals/nilgai", "mammals/eland")
def nilgai():
    d = framed(base("mammals/eland")); d["shy"] = 13; d["sculpt"]["keep"] = []
    drop(d, "^dewlap", "^dewTuft$", "^stripe", "^brush$", "^horn$", "^garter$", "^crest"); d["params"]["horns"] = True
    # a horse's height with the back falling away from high withers, deep in front and light behind, a long thin head
    lift(d, .1, -.07); slimmer(d, ("fore", "hind"), .88, 1, .84); grow(d, "barrel", .96, .95, .85); grow(d, "belly", .95, .85, .82); grow(d, "chest", .95, 1, .88); grow(d, "rump", 1, .92, .82); grow(d, "haunch", 1, .95, .85); grow(d, "loin", 1, 1, .85); grow(d, "neck", 1, .82, .78); grow(d, "neckBase", .95, .92, .85)
    # THE LIMBS IN BALANCE (2027-01-01, the user: "a bit unbalanced"): the thigh was a drumstick under a tucked-up belly, the foreleg a stick out of the
    # chest. Behind: thigh and gaskin slimmer and set up into the flank; before: shoulder, upper arm and forearm with flesh on them; a high ridge of withers; a deeper flank
    shape(d, "withers").update(c=[.2, 1.47, 0], r=[.58, .135, .115], rot=[0, 0, 13])
    shape(d, "belly").update(rot=[0, 0, -3]); grow(d, "belly", 1, 1.22, 1); move(d, "belly", -.03, -.015, 0)
    grow(d, "thigh", 1.06, 1, .84); move(d, "thigh", .01, .05, -.014); grow(d, "stifle", 1, .9, .85); move(d, "stifle", 0, .05, -.012); grow(d, "gaskin", .88); grow(d, "ham", 1.04); move(d, "ham", .025)
    grow(d, "scapula", 1.35, 1.1, 1); grow(d, "arm", 1.25, 1.22, 1.2); move(d, "arm", -.01, .02, .006); grow(d, "forearm", 1.28); grow(d, "knee", 1.12, 1, 1.12)
    snout(d, 1.02, .92, .9); head_scale(d, .95); ear_fin(d, 1.1, 1.05, 1.15)
    c = shape(d, "cranium")["c"]; B = [c[0] + .02, c[1] + .085, .042]
    add(d, horned("horn", [B + [.03], [B[0] - .02, B[1] + .09, .055, .024], [B[0] - .02, B[1] + .17, .068, .013], [B[0] - .005, B[1] + .23, .075, 0]], "@hornc", when="horns"))
    n = shape(d, "neck"); a = math.radians(n["rot"][2]); u = [math.cos(a), math.sin(a)]; q = lambda t, v, z=0: [n["c"][0] + u[0] * t - u[1] * v, n["c"][1] + u[1] * t + u[0] * v, z]
    for i in range(9): t = -.3 + .075 * i; p = q(t, .13 - .02 * abs(t)); add(d, horned(f"mane{i}", [[p[0] + .02, p[1] - .03, 0, .02], [p[0] - .012, p[1] + .035, 0, .014], [p[0] - .05, p[1] + .075, 0, 0]], "@crest", "neck", False, sides=5))
    p = q(.12, -.13); add(d, {"id": "beard", "type": "cone", "bone": "neck", "a": p, "b": [p[0] + .02, p[1] - .2, 0], "ra": .03, "rb": .014, "k": .01, "color": "@crest", "hair": 1.0, "when": "horns"})
    add(d, paint("throatPatch", q(.24, -.13), [.1, .09, .1], "@white", .015, "neck")); e = d["sculpt"]["eyes"]["at"]
    for i, (dx, dy) in enumerate(((.09, -.1), (.14, -.13))): add(d, paint(f"cheek{i}", [e[0] + dx * .7, e[1] + dy, .06], [.018, .018, .04], "@white", .004, "head", mirror=True))
    for id, x, z, b in (("sockF", shape(d, "pastern")["a"][0], .164, "legFLl"), ("sockH", shape(d, "hpastern")["a"][0], .177, "legHLl")):
        for j, y in enumerate((.17, .1)): add(d, paint(f"{id}{j}", [x, y, z], [.06, .014, .06], "@white", .004, b, mirror=True))
    recolor(d, body="#6a6c70", front="#6a6c70", back="#5c5e62", limb="#5c5d60", neck="#64666a", head="#5e5c5c", muzzle="#4a4644", ear="#54504e", leg="#1e1c1c", upleg="#3a393a", belly="#8a8a88", throat="#6a6c70", tail="#54545a", black="#141214", hornc="#1e1a1a", white="#eeeae0", crest="#1a1818", nose="#141112", throatW="#eeeae0")
    cow = dict(body="#b58a5a", front="#b58a5a", back="#a67c4e", limb="#ac8256", neck="#b08658", head="#a47a50", muzzle="#8a6646", ear="#9a7450", leg="#6a5038", upleg="#9c764e", belly="#dcc8a4", throat="#b58a5a", tail="#a67c50", crest="#4a3424")
    d["coats"] = [{"name": "blue bull"}, {"name": "blue bull"}, {"name": "cow, tawny", "params": {"horns": False, "bulk": .9}, "scale": .86, **cow}]; d["variants"] = {"cow": {"scale": .86, "params": {"horns": False, "bulk": .9}, "colors": cow}}
    d["_coats"] = "COATS: the iron-grey bull, the tawny hornless cow"
    d["_about"] = ("THE NILGAI, Boselaphus tragocamelus, the BLUE BULL (2027-01-01, " + BY + "): the largest antelope of Asia, on India's farmland and dry scrub, 1.45 m at the shoulder; from the eland's sculpt -- iron BLUE-GREY on black legs, HIGH WITHERS and a back that falls away behind, a thin neck with a short dark mane above and a TUFT of bristles hanging from the "
                   "throat below a white patch, white rings at the fetlocks, and two SHORT smooth horns hardly longer than a finger and a hand. The name makes it holy as a cow, so it eats the crops in peace; Jahangir had it painted. Variant `cow`: smaller, tawny, hornless.")
    return resized(d, .92)


def short_neck(d, f):
    """the neck f as long from its root, the head brought with it: rig and sculpt alike"""
    n = d["neck"]; b = n[:2]; off = [(n[3 + j] - b[j]) * (f - 1) for j in (0, 1)]; go = lambda p: [p[0] + off[0], p[1] + off[1], *p[2:]]
    for s in shapes(d):
        if region(s) == "head": map_shape(s, go)
        elif region(s) == "neck": map_shape(s, lambda p: [b[0] + (p[0] - b[0]) * f, b[1] + (p[1] - b[1]) * f, *p[2:]], 1.0, [f ** .5, 1, 1])
    n[3:5] = go(n[3:5]); e = d["sculpt"]["eyes"]
    for k in ("head", "nose", "eyes"): d[k][:2] = go(d[k][:2])
    for k in ("muzzle", "ears"): d[k][:2] = go(d[k][:2]); d[k][3:5] = go(d[k][3:5])
    for k in ("at", "from"): e[k] = go(e[k])


def little_antelope(shy):
    """the impala stripped of its marks, for the small ones of the bush: thin legs, a round rump, no tail to speak of"""
    d = base("mammals/impala"); d["rear"] = ["-0.42*s", "0.87*s", 0, "0.46*s", "0.36*s*bulk", "0.29*s*bulk"]; framed(d); d["shy"] = shy; d["params"]["horns"] = True; d["sculpt"]["keep"] = []
    drop(d, "^rump[WB]$", "^tuft$", "^tailStripe$", "^horn0$", "^throatW", "^browW$"); slimmer(d, ("fore", "hind"), .95, 1, .95); shorten(d, .84)
    grow(d, "neck", 1, .88, .88); grow(d, "neckBase", .95, .88, .9); grow(d, "rump", 1, 1.1, 1.05); move(d, "rump", 0, .03, 0); move(d, "loin", 0, .03, 0); grow(d, "chest", 1, .95, .92); grow(d, "withers", 1, .8, .9); grow(d, "tail", .7, .6, .7); move(d, "tail", .04, .03, 0); short_neck(d, .72); grow(d, "throat", .9, .75, .72)
    d["sculpt"]["mesh"].update(cell=.0085, tris=[9000, 2400])      # (shanks as thin as pencils: a finer grid, or they break)
    return d


def spikes(d, back, h, r, when="horns"):
    c = shape(d, "cranium")["c"]; B = [c[0] + .012, c[1] + .05, .026]; add(d, horned("horn", [B + [r], [B[0] - back * .5, B[1] + h * .55, .03, r * .72], [B[0] - back, B[1] + h, .034, 0]], "@hornc", when=when, pat="ridges"))


def topknot(d, h, n=7):
    c = shape(d, "cranium")["c"]
    for i in range(n): u = i / (n - 1) - .5; x, y = c[0] + .02 - .01 * abs(u), c[1] + .05; add(d, horned(f"knot{i}", [[x, y - .012, .03 * u, .009], [x - .005, y + h * .55, .036 * u, .007], [x - .03, y + h * (1 - .4 * abs(u)), .03 * u, 0]], "@crest", mirror=False, sides=4))


@sp("mammals/dik-dik", "mammals/gerenuk")
def dik_dik():
    d = little_antelope(16); head_scale(d, 1.3); snout(d, .92); ear_fin(d, .95, .95, 1.0)
    # the nose a soft drooping little trunk, the eye huge in a white ring
    n = shape(d, "nose"); m = shape(d, "muzzle")["c"]; add(d, {"id": "trunk", "type": "ell", "bone": "head", "c": [m[0] + .002, m[1] + .016, 0], "r": [.046, .03, .027], "rot": [0, 0, -34], "k": .018, "color": "@snoutC"}); move(d, "nose", .012, -.004, 0)
    e = d["sculpt"]["eyes"]; e["r"] *= 1.65; e["sink"] = .5; add(d, paint("eyeRing", e["at"], [.034, .03, .03], "@chin", .006, "head", mirror=True)); add(d, paint("tear", [e["at"][0] + .026, e["at"][1] - .02, e["at"][2]], [.007, .006, .02], "@black", .002, "head", mirror=True))
    spikes(d, .05, .1, .012); topknot(d, .06)
    recolor(d, body="#8e7c66", back="#7c6a56", limb="#a8845c", head="#a8784c", muzzle="#a8784c", snoutC="#9a6e48", ear="#a08a70", leg="#b08858", upleg="#aa845a", neck="#98846c", throat="#b8a48a", belly="#efe6d6", chin="#f0e8da", tailc="#8e7c66", crest="#8a5a34", hornc="#1e1a18", patch="#efe6d6", gland="#1a1412")
    d["variants"] = {"ewe": {"params": {"horns": False}, "scale": 1.05}}
    d["_about"] = ("THE DIK-DIK, Madoqua kirkii (2027-01-01, " + BY + "): an antelope the size of a HARE, 38 cm at the shoulder and 5 kg, of the thorn scrub of East Africa and Namibia; from the impala's sculpt at .42 -- a rounded grizzled body on legs like pencils, a huge dark eye in a white ring with a black spot of scent before it, a tuft of hair that hides two SPIKE HORNS, "
                   "and a long soft SNOUT it can turn about: blood cools in it, so it hardly needs to drink. Pairs stay together for life and mark their borders with tears. It whistles its own name through the nose. Variant `ewe`: hornless, a little larger.")
    return resized(d, .44)


@sp("mammals/duiker", "mammals/dik-dik")
def duiker():
    d = little_antelope(16); lift(d, -.07, -.02); head_scale(d, 1.16); snout(d, .96); ear_fin(d, .85, 1.12, .95); grow(d, "withers", 1, .7, 1); grow(d, "loin", 1, 1.12, 1)
    f = shape(d, "face"); add(d, {"id": "blaze", "type": "tube", "op": "paint", "bone": "head", "pts": [[f["a"][0], f["a"][1] + f["ra"], 0, .016], [f["b"][0] + .01, f["b"][1] + f["rb"], 0, .014]], "kc": .006, "color": "@black"})
    spikes(d, .07, .17, .014); topknot(d, .09)
    recolor(d, body="#a08460", back="#8a7050", limb="#8e6e48", head="#a88054", muzzle="#a88054", ear="#9a8060", leg="#5a4838", upleg="#98795a", neck="#a08460", throat="#c0a884", belly="#efe6d4", chin="#eee4d2", tailc="#2a221c", crest="#6a4a2e", hornc="#221d1a", black="#1c1612")
    d["coats"] = [{"name": "common (grey)"}, {"name": "common (grey)"}, {"name": "red forest", "scale": .86, "body": "#9a4a22", "back": "#843c1a", "limb": "#964a26", "head": "#a0582e", "muzzle": "#a0582e", "ear": "#7a4024", "leg": "#6a3a24", "upleg": "#8e4826", "neck": "#98502a", "throat": "#c08860", "crest": "#a8401a"}, {"name": "blue", "scale": .68, "body": "#6e6862", "back": "#5a5550", "limb": "#6e5a48", "head": "#70665c", "muzzle": "#70665c", "ear": "#4e4844", "leg": "#7a5a3c", "upleg": "#70604e", "neck": "#726c66"}]
    d["_coats"] = "COATS: the common duiker of the savanna, the red forest duiker, the little blue duiker of the deep woods"
    d["_about"] = ("THE COMMON DUIKER, Sylvicapra grimmia (2027-01-01, " + BY + "): 'DIVER' in Afrikaans, for the way it plunges head down into the thicket; all over Africa south of the Sahara, 52 cm at the shoulder. From the impala's sculpt at .6 -- the back arched and the forelegs short for slipping under branches, a black stripe down the face, long narrow ears, straight spikes of "
                   "horn with a TUFT between. Some twenty kinds live in the forests; they follow monkeys for dropped fruit and will even take a chick. Coats: common, red forest, blue.")
    return resized(d, .6)


@sp("mammals/civet", "mammals/binturong")
def civet():
    d = base("mammals/fox"); d["shy"] = 9; d["pupil"] = "slit"; rng = __import__("random").Random(9)
    drop(d, "^tail", "^ruffC$"); lift(d, -.02, .012); grow(d, "chest", 1, 1, 1.05); grow(d, "rump", 1, 1.12, 1.08); grow(d, "loin", 1, 1.15, 1.1); snout(d, .82, 1.05, 1.15); ear_fin(d, 1.0, .5, 1.05); oval_ear(d, .038, .021, [-.1, .9, .42], [.6, .05, -.8], wide=.5)
    # a crest of stiff hair down the whole back, raised when it is frightened
    add(d, {"id": "crest", "type": "tube", "color": "@black", "pts": [[.27, .435, 0, .016], [.16, .402, 0, .02], [0, .378, 0, .022], [-.13, .375, 0, .022], [-.2, .345, 0, .016]], "k": .012, "kc": .008, "hair": 1.0})
    tail_arc(d, [-.2, .33], .36, 1.35, 2.6, .034, .02); P = [[-.2, .33, 0, .03], [-.27, .315, 0, .037], [-.35, .275, 0, .039], [-.43, .22, 0, .035], [-.5, .165, 0, .028], [-.56, .13, 0, .018], [-.585, .12, 0, .006]]
    d["tail"] = {"path": [p[:2] for p in P], "r1": .034, "r2": .012, "sway": 8, "speed": .7}
    add(d, {"id": "tail", "type": "sweep", "bones": ["tail", "tail1", "tail2"], "pts": P, "k": .02, "color": "@tail", "hair": .9, "bands": [[.16, .24, "@black"], [.34, .42, "@black"], [.52, .6, "@black"], [.68, 1, "@black"]]})
    # the black marks: blotches in rows that run together to bars on the neck and rump; black legs; the mask
    for r, (y, n, sz) in enumerate(((.345, 9, .019), (.305, 9, .02), (.265, 8, .017))):
        for i in range(n): x = .13 - .037 * i + rng.uniform(-.006, .006); add(d, paint(f"blot{r}_{i}", [x, y + rng.uniform(-.006, .006) + (.012 if x < -.1 else 0), .07], [sz * rng.uniform(.55, .85), sz * rng.uniform(.6, 1), .06], "@black", .004, rot=[0, 0, rng.uniform(-30, 30)], mirror=True))
    for i, (x, y) in enumerate(((.235, .4), (.275, .415))): add(d, paint(f"neckBar{i}", [x, y - .02, .05], [.011, .07, .05], "@black", .004, "neck", rot=[0, 0, 32], mirror=True))
    e = d["sculpt"]["eyes"]["at"]; add(d, paint("mask", [e[0] + .004, e[1] - .012, .03], [.026, .024, .03], "@black", .005, "head", rot=[0, 0, -20], mirror=True)); add(d, paint("throatB", [.35, .385, 0], [.035, .03, .06], "@black", .008, "neck"))
    recolor(d, body="#a09684", back="#8e8474", saddle="#8a8070", head="#a8a092", mask="#b0a898", muzzleC="#e0dacc", lip="#e8e2d6", throat="#c8c0b0", chestc="#8a8070", belly="#6a6258", leg="#1e1a17", foot="#181412", ear="#4a423a", earIn="#c8c0b2", tail="#a8a08e", tip="#16120f", black="#1a1613", eye="#a8742a", muzzle="#e0dacc")
    d["coats"] = [{"name": "African civet"}, {"name": "African civet"}, {"name": "Indian civet, tawny grey", "scale": .9, "body": "#a8906a", "saddle": "#8e7852", "head": "#a8926e", "tail": "#c8b894", "belly": "#8a7656"}]
    d["_coats"] = "COATS: the African civet, the large Indian civet (tawny, its tail ringed black and cream)"
    d["_about"] = ("THE CIVET, Civettictis civetta of Africa (2027-01-01, " + BY + "), with its Indian cousin as a coat: no cat and no dog, a beast of the night 45 cm at the shoulder, from the fox's sculpt at 1.2 -- the hindquarters HIGHER than the shoulders, head down, grey with BLACK BLOTCHES in rows that join to bars on the neck, a standing black CREST from nape to tail, black "
                   "legs, a robber's MASK over a white muzzle, a ringed tail. A gland gives CIVET, the heavy musk once in every perfume: Ethiopian farmers keep it caged for that, and sent the stuff to Solomon's court in zebra horns, they say. Walks its own paths, eats millipedes, fruit and frogs.")
    return resized(d, 1.2)


@sp("mammals/agouti", "mammals/capybara")
def agouti():
    d = base("mammals/capybara"); d["shy"] = 14; d.pop("shore", None); d["graze"] = .5
    # an egg of a body, highest over the rump, on long thin legs; a small head with naked round ears
    for i, f in (("rump", (.92, .98, .78)), ("barrel", (.95, .84, .7)), ("chest", (.95, .82, .7)), ("belly", (.9, .8, .68)), ("haunch", (1, 1, .8)), ("neck", (1, .75, .68)), ("throat", (1, .7, .68))): grow(d, i, *f)
    lift(d, .1, .14); slimmer(d, ("fore", "hind"), .55, 1, .44)
    for i in ("haunch", "shoulder"): grow(d, i, 1.35, 1, 1.15)
    for i in ("gaskin",): s = shape(d, i); s["ra"] *= 1.3
    snout(d, .92, .6, .6); head_scale(d, .86); [grow(d, i, 1, .72, .74) for i in ("snout", "lip", "face")]; drop(d, "^cleft$", "^mouth$"); shorten(d, .86); drop(d, "gland"); ear_fin(d, 1.45, 1.6, 1.5)
    add(d, {"id": "tail", "type": "ell", "bone": "body", "c": [-.545, .62, 0], "r": [.03, .02, .02], "k": .02, "color": "@rumpC"}); add(d, paint("rumpP", [-.45, .62, 0], [.19, .22, .3], "@rumpC", .09))
    for i in range(16): u = i / 15; x = -.34 - .18 * u; y = .76 - .2 * u * u; z = .06 * math.sin(i * 2.4); add(d, horned(f"cape{i}", [[x + .03, y - .03, z, .01], [x - .04, y - .005, z * 1.1, .008], [x - .1, y - .05, z * 1.2, 0]], "@rumpC", "body", False, sides=4))
    recolor(d, body="#7a5230", head="#7a5634", muzzle="#6a4a30", rumpC="#b8692a", belly="#c8a070", ear="#c09080", earIn="#d0a090", leg="#3a2a1e", foot="#2e221a", lip="#a88058", nail="#1a120c")
    d["coats"] = [{"name": "orange-rumped"}, {"name": "orange-rumped"}, {"name": "Central American, chestnut", "body": "#8a4a22", "head": "#8a4e28", "rumpC": "#8e4c20", "belly": "#b88050"}, {"name": "black", "body": "#3a302a", "head": "#3e342c", "rumpC": "#241e1a", "belly": "#5a4c40"}]
    d["_about"] = ("THE AGOUTI, Dasyprocta (2027-01-01, " + BY + "): the forest floor's runner from Mexico to Argentina, 30 cm high and 55 long; from the capybara's sculpt at .44 made small and quick -- a glossy EGG-SHAPED body highest over the rump, where long coarse hair hangs like a cape, on LONG THIN LEGS, bare round ears. It sits up to eat from its hands, and is the one animal that can "
                   "gnaw open a brazil nut; what it buries and forgets becomes the next trees. Game for every village, painted on Maya pots, called tzub. Coats: orange-rumped, chestnut, black.")
    return resized(d, .44)


@sp("mammals/tanuki", "mammals/raccoon")
def tanuki():
    d = base("mammals/raccoon"); d["shy"] = 7
    drop(d, "^bridgeStripe$", "^pBrow$", "^whiskers$", "^nape$"); fur = lambda i, *f: (grow(d, i, *f), over(d, i, hair=1.0))
    for i, f in (("chest", (1, 1.06, 1.1)), ("barrel", (1, 1.06, 1.08)), ("rump", (1, .92, 1)), ("saddle", (1.05, 1.2, 1.15)), ("neck", (1.05, 1.1, 1.15))): fur(i, *f)
    move(d, "rump", 0, -.02, 0); move(d, "saddle", 0, -.012, 0); snout(d, 1.12, .95, .9); ear_fin(d, .9, .82, .9)
    c = shape(d, "cheek")["c"]; add(d, {"id": "ruff", "type": "ell", "bone": "head", "c": [c[0] - .035, c[1] - .004, c[2] + .018], "r": [.026, .05, .026], "rot": [-14, 0, 12], "k": .02, "kc": .012, "color": "@ruff", "hair": 1.0, "mirror": True})
    m = shape(d, "mask"); m.update(r=[.03, .024, .03], rot=[0, 0, 24]); move(d, "mask", -.002, -.008, 0); grow(d, "maskLow", 1.15, 1.3, 1)
    add(d, paint("shoulderB", [.07, .24, .07], [.035, .11, .07], "@back", .03, rot=[0, 0, 18], mirror=True)); add(d, paint("breastB", [.11, .17, 0], [.05, .05, .07], "@leg", .02))
    P = [[-.17, .295, 0, .03], [-.215, .27, 0, .042], [-.265, .225, 0, .047], [-.31, .175, 0, .042], [-.335, .135, 0, .026], [-.342, .115, 0, .008]]; drop(d, "^tail"); d["tail"] = {"path": [p[:2] for p in P], "r1": .035, "r2": .012, "sway": 10, "speed": .9}
    add(d, {"id": "tail", "type": "sweep", "bones": ["tail", "tail1", "tail2"], "pts": P, "k": .02, "color": "@tail", "hair": 1.0, "pat": "agouti", "bands": [[.7, 1, "@tip"]]})
    recolor(d, body="#8e7a5e", back="#3e342a", head="#a4917a", ruff="#b8a68a", white="#d2c4aa", muzzle="#d2c4aa", belly="#5a4c3e", leg="#241e1a", paw="#1c1714", ear="#2a221c", earIn="#a8967c", tail="#8a7658", tip="#2a221c", black="#1a1512", dark="#3a3026")
    d["coats"] = [{"name": "brown"}, {"name": "brown"}, {"name": "red-brown", "body": "#9a6e48", "head": "#ac8a68", "ruff": "#c09c78", "tail": "#946a46"}, {"name": "winter, grey", "scale": 1.06, "body": "#9a9080", "head": "#b0a698", "ruff": "#c8beac", "tail": "#988e7c"}]
    d["_about"] = ("THE TANUKI, Nyctereutes, the RACCOON DOG (2027-01-01, " + BY + "): a true dog in a raccoon's mask, 30 cm at the shoulder, from the raccoon's sculpt -- deep loose fur, a BLACK PATCH under each eye but no white brow and no rings, side whiskers standing out like a ruff, a dark cross over back and shoulders, short black legs, a short bushy tail. The one dog that sleeps "
                   "through the winter. Of Japan, China and eastern Siberia, and now half of Europe. In Japanese tales it is the jolly shape-changer who drums on its belly in the moonlight, pays with leaves turned to coins, and stands in pottery with a straw hat and a flask of sake before every tavern.")
    return resized(d, 1.0)


if __name__ == "__main__": main()
