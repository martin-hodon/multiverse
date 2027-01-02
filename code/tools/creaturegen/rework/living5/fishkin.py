# fishkin.py (2027-01-01) -- fishes, frogs and their like near enough to one we have to be a row of its `variants` (looks.py).
#   python3 rework/living5/fishkin.py [names]      writes the rows named (none: all) into their assets and build-checks them
import random, re
import looks
from looks import *
looks.LOOKS.clear()


def squeeze(d, ky=1.0, kz=1.0, kx=1.0, only=None, skip=None, r=None):
    """every shape (of the ids `only`, but not `skip`) taller by ky, wider by kz, longer by kx about the middle line, eyes too; its tubes' thickness by r"""
    r = r or math.sqrt(ky * kz); K = (kx, ky, kz); by = lambda v, f: f"({v})*{f}" if isinstance(v, str) else v * f; P = lambda p: [by(p[i], K[i]) for i in range(3)]
    for s in shapes(d):
        if (only and not re.search(only, s["id"])) or (skip and re.search(skip, s["id"])): continue
        for k in ("c", "a", "b"):
            if isinstance(s.get(k), list): s[k] = P(s[k])
        for k in ("pts", "root", "edge"):
            if k in s: s[k] = [P(p) + ([by(p[3], r if s["type"] not in ("membrane", "sheet") else 1)] if len(p) > 3 else []) + list(p[4:]) for p in s[k]]
        if s.get("type") in ("ell", "box") and isinstance(s["r"], list): s["r"] = P(s["r"])
    if not only:
        for k in ("at", "from"): e = d["sculpt"]["eyes"]; e[k] = P(e[k])


def fin(d, pat, o, kx, ky, kz=1.0):
    """a fin grown about its root o"""
    K = (kx, ky, kz)
    for i in ids(d, pat):
        s = shape(d, i); P = lambda p: [o[j] + (p[j] - o[j]) * K[j] for j in range(3)]
        if "pts" in s: s["pts"] = [P(p) + list(p[3:]) for p in s["pts"]]
        for k in ("a", "b", "c"):
            if isinstance(s.get(k), list): s[k] = P(s[k])
        if s["type"] == "ell": s["r"] = [s["r"][j] * K[j] for j in range(3)]


def strip(d, id, x0, x1, edge, y, color, joints, r, n=16):
    """one fin under or over several joints of a swimmer: its rim y(x) along `edge` [(x, y)...], its foot along y(x), skinned by `joints` [(bone, x from which it reigns)...]"""
    sys.path.append(REPO + "code/tools/creaturegen/sc/sea2/gen"); from finsheet import mfin
    at = lambda P, x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(P, P[1:]) if (a[0] - x) * (b[0] - x) <= 0); X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    add(d, mfin([[x, at(y, x), 0] for x in X] + [[x, at(edge, x), 0] for x in reversed(X)], r, color, bone=lambda x: next(b for b, q in joints if x >= q), id=id, smooth=0)[0])


COD = [("body", -.05), ("mid", -.2), ("stock", -.32), ("tail", -9)]; EEL = [("body", .25), *((f"seg{i}", .25 - .08 * i) for i in range(1, 8)), ("seg8", -9)]


# ---- sharks (the base: 3 m, head at +x) -----------------------------------------------------------------------------
@look("sea/shark", "tiger shark", "Galeocerdo, 4 m, of every warm shore: a BLUNT SQUARE HEAD and DARK BARS down grey-green flanks that fade with age; it eats turtles, birds, number plates, and in Hawaii it is the ancestor's spirit", 1.35, {"pointed": False}, skin="#7e877c", fin="#6c756b", pale="#e6e4d4", dark="#1c2126", bar="#454e48")
def tiger_shark(d):
    fin(d, "^caud", [-1.24, .05, 0], 1.12, 1.06); grow(d, "snoutLow", 1.06, 1.05, 1.2)
    for i in range(13): x = .62 - .145 * i; w = .1 - .005 * abs(i - 4); paints(d, f"bar{i}", "ell", "@bar", .018, c=[x, .11, .16], r=[.03 + .006 * (i % 2), max(.03, w) * (1 + .25 * (i % 3 == 0)), .2], rot=[0, 0, 8 if i % 2 else -6], mirror=True, **({"bone": "tail"} if x < -1.05 else {}))


@look("sea/shark", "bull shark", "Carcharhinus leucas, 2.5 m: STOUT as a bull, a short round snout, tiny eyes, a tall fin, plain grey; it goes up rivers, hundreds of miles up the Ganges, the Zambezi and the Amazon, and into Lake Nicaragua, and is feared more than any other near the shore", .86, {"pointed": False}, skin="#85898a", fin="#74787a", pale="#f0efea", dark="#1c2126")
def bull_shark(d): squeeze(d, 1.16, 1.2); fin(d, "^dorsal(C?)$", [.1, .28, 0], 1.12, 1.12); d["sculpt"]["eyes"]["r"] = .012


@look("sea/shark", "mako", "the shortfin mako, 3 m, the fastest shark, seventy kilometres an hour: a SPINDLE of deep indigo above and white below, a needle snout, big black eyes, a CRESCENT TAIL; it leaps higher than a ship's rail", 1.0, {"pointed": True}, skin="#33496a", fin="#2c3e58", pale="#f4f4f2", dark="#10141c")
def mako(d):
    squeeze(d, .9, .88); s = shape(d, "snout"); s["pts"] = [[1.0 + (p[0] - 1.0) * 1.03, p[1], p[2], p[3] * (.92 - .1 * i / len(s["pts"])), *p[4:]] for i, p in enumerate(s["pts"])]; fin(d, "^dorsal2|^anal|^pelv", [-.87, .0, 0], 1, 1); d["sculpt"]["eyes"]["r"] = .027
    s = shape(d, "caud"); s["pts"] = [[p[0], p[1] * (1.35 if p[1] < 0 else .98), *p[2:]] for p in s["pts"]]; grow(d, "caudCl", 1, 1.2, 1); add(d, {"id": "stalkKeel", "type": "ell", "bone": "tail", "c": [-1.22, .01, .045], "r": [.13, .014, .05], "k": .02, "color": "@skin", "mirror": True})


@look("sea/shark", "Greenland shark", "Somniosus, 4.5 m, the old one of the Arctic: a heavy MOTTLED GREY-BROWN log with a stub of a fin, moving no faster than a walk; it lives four hundred years, longer than any beast with a backbone, and some now swimming were born before Newton. Icelanders bury its poisonous flesh and eat it as hákarl", 1.5, {"pointed": False}, skin="#6a645a", fin="#565048", pale="#8a8478", dark="#1e1c1a", bar="#565047")
def greenland_shark(d):
    squeeze(d, 1.1, 1.12); fin(d, "^dorsal(C?)$", [.05, .26, 0], .62, .42); fin(d, "^pect", [.7, -.2, .24], .72, .72, .72); fin(d, "^caud", [-1.24, .03, 0], .85, .85); rng = random.Random(6); drop(d, "^anal")
    for i in range(34): x = rng.uniform(-1.1, 1.1); a = math.radians(rng.uniform(-35, 80)); paints(d, f"mot{i}", "ell", "@bar", .03, c=[x, .2 * math.sin(a), .22 * math.cos(a)], r=[rng.uniform(.03, .09), rng.uniform(.02, .05), .1], mirror=True)


# ---- cod's kin (the base: 1 m) -----------------------------------------------------------------------------------------
@look("sea/cod", "haddock", "70 cm of the North Atlantic, silver-violet, a BLACK LINE down the side and a BLACK THUMB-MARK over the breast fin, the first back fin a pointed sail; Britain's fish for chips, and smoked over peat Finnan haddie", .7, body="#a8a4ac", back="#5a5666", pale="#f0eeec", fin="#6a6672", tail="#5e5a68", gill="#3e3a44", line="#1c1a20", dark="#100e12", thumb="#1e1c22")
def haddock(d):
    for s in shapes(d): (s.pop("pat", None), s.pop("frame", None)) if s["id"].startswith("trunk") else None
    fin(d, "^dorsal$", [.18, .097, 0], .92, 1.45); grow(d, "barbel", .5, .5, .5) if "r" in shape(d, "barbel") else drop(d, "barbel"); paints(d, "thumb", "ell", "@thumb", .008, c=[.2, .02, .07], r=[.032, .034, .05], mirror=True); squeeze(d, 1.05, .95)


@look("sea/cod", "hake", "Merluccius, 1 m, SLENDER and steel grey, with a long flat head, a black mouth full of sharp teeth and a second back fin that runs on to the tail; the merluza the Spaniards love above all fish, hunted at night near the surface, by day on the bottom", 1.0, body="#a4a8a8", back="#5e6468", pale="#eff0ee", fin="#747a7c", tail="#626a6e", gill="#2e3234", line="#6e7476", dark="#121416")
def hake(d):
    for s in shapes(d): (s.pop("pat", None), s.pop("frame", None)) if s["id"].startswith("trunk") else None
    drop(d, "barbel", "^dorsal2$", "^dorsal3$", "^anal"); squeeze(d, .74, .86); T = [(.5, .05), (.1, .072), (-.1, .058), (-.2, .038), (-.32, .016), (-.4, .01)]
    strip(d, "dorsalL", .04, -.3, [(.04, .1), (.0, .128), (-.1, .1), (-.2, .092), (-.28, .066), (-.3, .03)], T, "@fin", COD, .0011); strip(d, "analL", -.0, -.3, [(0, -.085), (-.04, -.112), (-.12, -.09), (-.2, -.086), (-.28, -.06), (-.3, -.028)], [(x, -y) for x, y in T], "@fin", COD, .0011)


@look("sea/cod", "pollock", "the saithe or coalfish, 90 cm: bottle green to black above, a WHITE LINE ruled straight along the flank, the LOWER JAW jutting, no beard; it hunts in shoals off Norway and Iceland and is coloured orange and sold as `sea salmon`", .9, body="#7e8e84", back="#26382f", pale="#e6eae4", fin="#3a4a42", tail="#33433b", gill="#26302a", line="#f2f4ee", dark="#0e1410")
def pollock(d):
    for s in shapes(d): (s.pop("pat", None), s.pop("frame", None)) if s["id"].startswith("trunk") else None
    drop(d, "barbel"); squeeze(d, .92, .92); s = shape(d, "line"); n = len(s["pts"]); s["pts"] = [[p[0], .012, p[2], p[3] * 1.15] for p in s["pts"]]; add(d, {"id": "jutJaw", "type": "ell", "c": [.478, -.026, 0], "r": [.045, .014, .026], "k": .012, "color": "@body"})


# ---- flatfish (the base: a plaice of 40 cm lying on its side) ------------------------------------------------------------
@look("sea/flounder", "halibut", "the giant of the flatfishes, 1.8 m here and up to 4, 300 kg: LONGER AND NARROWER than a plaice, olive-black without spots, a big mouth, the tail cut in a crescent; the holy butt of the fast days, taken by the Haida with carved hooks of wood", 4.5, body="#4e5240", back="#40442f", pale="#f0eee6", spot="#5e624e", knob="#4e5240", fin="#444834", tail="#40442f", gill="#22241a", dark="#0e0f0a")
def halibut(d): squeeze(d, 1.15, .74, only="^trunk|^fringe|^turret|^gill|^spot", skip="^caudal"); grow(d, "mouth", 1.5, 1.3, 1.6); s = shape(d, "caudal"); s["pts"] = [[p[0] + (.028 * (1 - min(1, abs(p[2]) / .03) ** 2) if p[0] < -.17 else 0), p[1], p[2] * 1.25] for p in s["pts"]]


@look("sea/flounder", "sole", "the Dover sole, 40 cm, shaped like the SOLE OF A SHOE: a long oval with a ROUND SNOUT curling over a little crooked mouth, the fins running on to the tail, brown with dark clouds; buried in the sand by day; the dish of Normandy, fried in butter, `meunière`", 1.0, body="#7c6446", back="#6a543a", pale="#f0e8da", spot="#43321f", knob="#7c6446", fin="#6e5a3e", tail="#5e4a32", gill="#3a2e20", dark="#100a06")
def sole(d):
    drop(d, "^knob"); squeeze(d, 1, .7, only="^trunk|^fringe|^spot")
    add(d, {"id": "nose", "type": "ell", "c": [.166, .003, -.002], "r": [.038, .008, .037], "k": .006, "color": "@body"}); add(d, {"id": "nape", "type": "ell", "c": [.115, .0035, 0], "r": [.06, .0098, .055], "k": .008, "color": "@body"}); add(d, {"id": "rear", "type": "ell", "c": [-.11, .002, 0], "r": [.06, .005, .03], "k": .006, "color": "@body"})
    s = shape(d, "fringe"); s["pts"] = [[p[0] * (1.13 if p[0] > 0 else 1.12), *p[1:]] for p in s["pts"]]; fin(d, "^caudal$", [-.14, 0, 0], .8, 1, .72); grow(d, "spot0", 1.3, 1, 1.2); fin(d, "^gill|^mouth", [.15, 0, 0], 1, 1, .8); drop(d, "^pectoral$"); e = d["sculpt"]["eyes"]; e["at"][1] -= .0028; e["r"] = .0036; grow(d, "turret", 1.25, 1, 1.2)


# ---- long and eel-like (the base: 80 cm) -------------------------------------------------------------------------------
@look("sea/eel", "electric eel", "Electrophorus, no eel but a knifefish of the Orinoco and the Amazon, 1.8 m: a dark heavy cylinder with a BROAD FLAT HEAD and an ORANGE THROAT, no fin on the back, one LONG FIN rippling under the whole body; four fifths of it is battery, six hundred volts and more. Humboldt saw horses driven among them; Volta built his pile after them", 2.2, body="#3c3a34", pale="#c8723a", fin="#33312c", fin2="#4a443a", dark="#0e0d0b")
def electric_eel(d):
    drop(d, "^dors", "^gillslit", "^anal"); squeeze(d, 1.3, 1.35, only="^trunk|^jaw|^mouth"); squeeze(d, 1, 1.25, only="^trunk[0-6]$|^jaw"); d["sculpt"]["shade"].update(back="#2c2a26", belly="#4a4238", at=-.012); d["sculpt"]["eyes"]["at"] = [.376, .0095, .0135]
    paints(d, "throat", "ell", "@pale", .006, c=[.35, -.03, 0], r=[.06, .024, .05])
    strip(d, "analL", .3, -.4, [(.3, -.026), (.26, -.042), (.0, -.05), (-.25, -.042), (-.38, -.024), (-.4, -.012)], [(.4, -.012), (.28, -.018), (.0, -.018), (-.25, -.014), (-.4, -.004)], "@fin2", EEL, .0006, 28)


@look("sea/eel", "sea lamprey", "Petromyzon, 80 cm, older than jaws: a marbled tube ending in a ROUND SUCKER ringed with horn teeth, SEVEN GILL HOLES in a row behind the eye, no paired fins; it rasps its way into living fish, climbs the rivers in spring to spawn and die, and a surfeit of them is said to have killed Henry I of England", 1.0, body="#8a7a4e", pale="#d8cca0", fin="#6a5c3c", fin2="#6a5c3c", dark="#1c1610", mottle="#3e3622", sucker="#c89a72", tooth="#e0b048")
def lamprey(d):
    drop(d, "^jaw$", "^mouth$", "^gillslit", "^pectoral", "^anal", "^dors[124]_"); fin(d, "^dors3_", [-.07, .018, 0], .9, 1.1); d["sculpt"]["shade"].update(back="#4a4028", belly="#d0c498")
    add(d, {"id": "hood", "type": "ell", "c": [.395, -.003, 0], "r": [.02, .0165, .0155], "k": .006, "color": "@body"}); add(d, {"id": "cup", "type": "ell", "op": "sub", "c": [.416, -.007, 0], "r": [.0115, .0135, .0128], "k": .002, "color": "@sucker"}); paints(d, "gullet", "sphere", "@dark", .001, c=[.4055, -.0065, 0], r=.0042)
    for i in range(12): a = i * math.pi / 6; add(d, {"id": f"tooth{i}", "type": "horn", "pts": [[.4065, -.0065 + .0085 * math.sin(a), .008 * math.cos(a), .0011], [.411, -.0065 + .0078 * math.sin(a), .0074 * math.cos(a), 0]], "color": "@tooth", "sides": 4})
    for i in range(7): paints(d, f"hole{i}", "ell", "@dark", .0008, c=[.352 - .0105 * i, .0005, .0155], r=[.0021, .0027, .008], mirror=True)
    d["sculpt"]["eyes"].update(at=[.368, .004, .0125]); rng = random.Random(4)
    for i in range(30): x = rng.uniform(-.1, .33); paints(d, f"mar{i}", "ell", "@mottle", .002, c=[x, rng.uniform(.002, .018), .014], r=[rng.uniform(.006, .013), rng.uniform(.003, .006), .012], **({"mirror": True} if i % 2 else {}))


@look("sea/eel", "hagfish", "Myxine, 45 cm, the undertaker of the deep mud: a blind PINK-GREY tube without jaws, scales or fins but a fold round the tail, SIX FEELERS about the mouth and a row of SLIME PORES down each side; seized, it turns a bucket of water to jelly. It ties itself in a knot to wipe itself clean, and Korean eel-skin purses are its hide", .58, body="#b08c86", pale="#d0b4ac", fin="#a07e78", fin2="#a07e78", dark="#4a3230", pore="#efe2dc")
def hagfish(d):
    drop(d, "^jaw$", "^mouth$", "^gillslit", "^pectoral", "^anal", "^dors"); d["sculpt"]["shade"].update(back="#8e6c68", belly="#ccb0a8"); d["sculpt"]["eyes"].update(at=[.37, .0045, .0075], r=.0004)
    for i, (y, z, L) in enumerate(((.004, .003, .024), (-.001, .0055, .028), (-.006, .004, .022))): add(d, horned(f"feeler{i}", [[.395, y, z, .0024], [.395 + L * .5, y * 1.4, z * 1.9, .0017], [.395 + L, y * 2.2, z * 2.4, 0]], "@body", bone="body", sides=5))
    add(d, {"id": "lips", "type": "ell", "op": "sub", "c": [.409, -.002, 0], "r": [.005, .003, .0028], "k": .001, "color": "@dark"}); paints(d, "gillPore", "ell", "@dark", .0008, c=[.16, -.014, .012], r=[.003, .0022, .008], mirror=True)
    for i in range(30): x = .3 - .0118 * i; paints(d, f"pore{i}", "ell", "@pore", .0006, c=[x, -.011, .0155], r=[.0018, .0018, .01], mirror=True, **({"bone": "seg2"} if x < .17 and x > .08 else {}))


# ---- small fry --------------------------------------------------------------------------------------------------------
@look("sea/tetra", "zebrafish", "Danio, 4 cm, of the rice paddies of Bengal: slim, gold and silver with FIVE BLUE STRIPES from gill to tail fin; its eggs are as clear as glass, and no fish has taught the laboratories more of how a body is made", 1.15, body="#d8cc9a", back="#8a7e50", pale="#f2eedc", neon="#2a3a86", red="#2a3a86", fin="#d4cc9c", tail="#d8ce98", dark="#0a0a0c")
def zebrafish(d):
    drop(d, "^neon", "^red", "^adipose"); squeeze(d, .84, .95)
    for i, y in enumerate((.0021, .0009, -.0003, -.0015)): paints(d, f"stripe{i}", "tube", "@neon", .0002, mirror=True, pts=[[.0095, y * .95, .002, .00034], [.001, y, .0024, .00036], [-.006, y * .8, .0017, .00032], [-.0112, y * .45, .0008, .00026]])
    for i, y in enumerate((.0028, .0009, -.0009, -.0028)): paints(d, f"tailS{i}", "tube", "@neon", .0002, bone="tail", pts=[[-.0108, y * .35, 0, .00028], [-.0165, y, 0, .00028]])


# ---- frogs and the limbless (the base frog 9 cm, toad 10, axolotl 20, worm 15) ---------------------------------------------
@look("others/frog", "goliath frog", "Conraua, the LARGEST FROG on earth, of the rapids of Cameroon: 32 cm without the legs and as heavy as a cat; green-brown and grained, yellow below, big-eyed and mute; it shifts stones of its own weight to dam nurseries for its young", 3.6, {"ridges": False, "mask": False, "spots": False, "tympS": .8}, back="#55603a", side="#6a6a3c", belly="#d8c468", tymp="#4c5434", web="#7a6a34", eye="#a88a3a", eyeDark="#14120a", mouth="#33361f", limb="#5c6038", leg="#5c6038", toe="#7e7440")
def goliath_frog(d):
    squeeze(d, .94, 1.06); d["sculpt"]["eyes"].update(at=[.029, .0405, .0188], r=.0038)     # (an eye grows less than its frog)


@look("others/frog", "clawed frog", "Xenopus laevis, the platanna of southern Africa, 10 cm: FLAT, smooth and slippery, a small wedge of a head with the EYES ON TOP looking up, no eardrum and no tongue, seams like stitches along the flanks, huge webbed hind feet with THREE BLACK CLAWS; it never leaves the water, and for decades it was the pregnancy test of every hospital", 1.15, {"ridges": False, "mask": False, "spots": True, "tympS": .01}, back="#6e6c4c", side="#8a8660", belly="#e8e2c8", tymp="#6e6c4c", web="#a89a6c", eye="#b8a050", eyeDark="#14120a", mouth="#3a3826", limb="#7c7854", leg="#747050", toe="#8e8660", bar="#3e3e2a", claw="#14120e")
def clawed_frog(d):
    e = d["sculpt"]["eyes"]; squeeze(d, .74, 1.14); squeeze(d, 1, .72, only="^head$|^snout$"); e.update(at=[.034, .0345, .0088], r=.0029); e["from"] = [.034, .028, .006]; over(d, "eyeBump", c=[.033, .0315, .0085], r=[.0055, .0042, .0048]); drop(d, "^lidLine", "^tympanum"); s = shape(d, "mouth"); s["pts"] = [[*p[:2], p[2] * .72, *p[3:]] for p in s["pts"]]
    for i in (0, 1, 2): t = shape(d, f"toe{i}"); a, b = t["a"], t["b"]; n = math.dist(a, b); u = [(b[j] - a[j]) / n for j in range(3)]; add(d, horned(f"claw{i}", [[b[j] - u[j] * .002 for j in range(3)] + [.0011], [b[j] + u[j] * .0035 for j in range(3)] + [0]], "@claw", bone=t["bone"]))
    for i in range(9): x = .006 - .0062 * i; paints(d, f"stitch{i}", "ell", "@belly", .0004, c=[x, .025, .021], r=[.0006, .0026, .008], rot=[0, 0, 20], mirror=True)


@look("others/toad", "cane toad", "Rhinella marina, 18 cm, of tropical America: a huge dun toad with bony brows and POISON GLANDS like cushions on the shoulders; loosed in Queensland in 1935 to eat the cane beetles, it left them alone and has marched across Australia ever since, killing what bites it", 1.8, {"tympS": .9}, back="#8c7450", side="#98825c", belly="#dccda6", tymp="#7a6444", web="#8c7450", eye="#c8a848", eyeDark="#1a140a", mouth="#33281a", gland="#a0845a", wart="#a88e64", limb="#907a54", leg="#8c7450", toe="#a08a62")
def cane_toad(d): grow(d, "parotoid", 1.7, 1.5, 1.45); move(d, "parotoid", -.004, -.002, .003); grow(d, "browBar", 1.35, 1.9, 1.1); grow(d, "flank", 1.04, 1.05, 1.1); grow(d, "head", 1.05, 1, 1.05)


@look("others/axolotl", "olm", "Proteus anguinus, 25 cm, of the flooded caves under Slovenia and Croatia: THIN AS A FINGER and pale as a person, the Slovenes' `human fish`, BLIND, with little RED GILLS, a flat spade of a snout and toothpick legs with three toes; it can live a hundred years and go ten without food. When floods washed them out people took them for the young of dragons", 1.35,
      back="#f0cdc0", head="#f0cdc0", limb="#f2d2c6", belly="#f6dcd2", gill="#d83048", gillTip="#b81e38", mouth="#c89a90", speck="#f0cdc0", fleck="#f0cdc0", eye="#e0b4a8", eyeDark="#e0b4a8")
def olm(d):
    squeeze(d, .62, .6); d["sculpt"]["eyes"]["r"] = .0004; squeeze(d, 1, .84, only="^headM$|^snout$|^chin$|^mouth$|^naris$"); fin(d, "^snout$|^mouth$|^naris$|^chin$", [.07, .01, 0], 1.25, 1.0); drop(d, "^dorsal$", "^toe[45]$"); fin(d, "^gill\\d$", [.0605, .0105, .008], .75, .85, .8)
    drop(d, "^fringe\\da$")


@look("others/earthworm", "caecilian", "an amphibian without legs, 45 cm, of the wet soils of tropical America, Africa and India: a SLATE-BLUE RINGED TUBE, glossy, with a blunt bony head, eyes lost under the skin and a little feeler before each; the mother feeds her brood on her own fatty skin. People dig one up and call it worm or snake, and it is a cousin of the frogs", 3.1, body="#4a5668", front="#4a5668", ring="#333c4a", clit="#4a5668")
def caecilian(d):
    s = shape(d, "body"); P = s["pts"]; n = len(P)
    for i, p in enumerate(P): p[3] = .0042 * (1 if 2 < i < n - 4 else (.8, .92, .98)[i] if i < 3 else (.97, .9, .78, .5)[i - n + 4]); p[1] = max(p[1], .0042)
    h = P[0]; u = [h[j] - P[1][j] for j in range(3)]; m = math.hypot(*u); u = [v / m for v in u]; w = [-u[2], 0, u[0]]; at = lambda f, y, z: [h[j] + u[j] * f + (y if j == 1 else 0) + w[j] * z for j in range(3)]; yaw = -math.degrees(math.atan2(u[2], u[0]))
    add(d, {"id": "head", "type": "ell", "c": at(.001, 0, 0), "r": [.0075, .0034, .0038], "rot": [0, yaw, 0], "k": .002, "color": "@front"})
    for z in (-1, 1): add(d, {"id": f"eye{z}", "type": "ell", "c": at(.0038, .0014, z * .0024), "r": [.0007, .0006, .0006], "k": .0001, "color": "@ring"}); add(d, {"id": f"feeler{z}", "type": "horn", "pts": [at(.0062, .0003, z * .0019) + [.0005], at(.0082, .0003, z * .0032) + [0]], "color": "@clitP", "sides": 4})
    add(d, {"id": "lipline", "type": "tube", "op": "paint", "color": "@ring", "kc": .0003, "pts": [at(.002, -.0012, .0037) + [.0003], at(.0068, -.0012, .0018) + [.0003], at(.0084, -.0012, 0) + [.0003], at(.0068, -.0012, -.0018) + [.0003], at(.002, -.0012, -.0037) + [.0003]]})
looks.LOOKS["caecilian"][4]["clitP"] = "#c8ccd4"

if __name__ == "__main__":
    for n in sys.argv[1:] or looks.LOOKS: looks.write(n)
