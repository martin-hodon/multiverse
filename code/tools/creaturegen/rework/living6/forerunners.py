# forerunners.py (2027-01-01) -- the small, the early and the strange: first whales, first primates, mammals of the dinosaurs' time, the marsupial
# hunters, and the mammals' forerunners; rows on the nearest we have, the dorudon a model of its own
from l6lib import *


# ---- whales with feet ------------------------------------------------------------------------------------------------
@old("mammals/thylacine", "Pakicetus", "the FIRST WHALE WE KNOW, a wader in the streams of Pakistan 50 million years ago, 1.8 m with its tail: a wolf's body on thin legs with small hoofs on the toes, a long heavy tail, a LONG NARROW SNOUT, and the eyes close together on TOP of the head like a crocodile's, to watch from the water. Only its ear bone tells that it is a whale", 1.0, body="#8a7458", head="#84704f", muzzle="#84704f", muzzleC="#7c6a4e", ear="#74614a", leg="#7c674c", tail="#7c674c", belly="#c2ae8c", chestc="#a89272", throat="#b8a482", foot="#4a3c2e", ring="#8a7458", chin="#b8a482", stripe="#8a7458")
def pakicetus(d):
    drop(d, "^stripe", "^thighStripe", "^toeClaw", "^claw", "^eyeRing$"); snout(d, 1.42, 1, 1.05); ear_fin(d, .8, .72, .85); e = d["sculpt"]["eyes"]; e["at"] = [e["at"][0] - .02, e["at"][1] + .024, e["at"][2] - .014]; grow(d, "brow", 1, 1.3, 1); move(d, "brow", -.018, .012, -.012); slimmer(d, ("fore", "hind"), .92, 1, .85); move(d, "jaw", 0, .012, 0)
    s = shape(d, "tail"); n = len(s["pts"]) - 1; s["pts"] = [[*p[:3], p[3] * (1.0 + .5 * i / n)] for i, p in enumerate(s["pts"])]


@old("mammals/eohippus", "Indohyus", "the whales' nearest cousin on land, Kashmir 48 million years ago, no bigger than a cat: a little hoofed beast like a mouse deer with a LONG THICK TAIL and heavy bones, which weighed it down when it fled into the water, as the African mouse deer still does", .8, body="#7a5a40", back="#5e4430", head="#6e5038", upleg="#72543c", leg="#5e4632", belly="#c0a482", throat="#a88a68", muzzle="#4a382a", ear="#5e4632", dapple="#7a5a40", mane="#5e4430", tail="#6a4e38")
def indohyus(d):
    drop(d, "^dapple", "^tail"); grow(d, "barrel", 1, 1.08, 1.1); grow(d, "loin", 1, 1.05, 1.05); ear_fin(d, .85, .7, .85); snout(d, 1.15, 1, .95); add(d, {"id": "tailI", "type": "sweep", "bones": ["tail", "tail1", "tail2"], "k": .03, "color": "@body", "pat": "agouti", "pts": [[-.28, .3, 0, .036], [-.36, .255, 0, .028], [-.44, .185, 0, .022], [-.52, .125, 0, .016], [-.6, .09, 0, .006]]})


@sp("sea/dorudon", "sea/basilosaurus", "deepWater.sea")
def dorudon():
    F, X0, S = .56, 4.4, 1.95; d = load("sea/basilosaurus"); near = lambda x: X0 + (x - X0) * F if x < X0 else x
    # the serpent's trunk drawn in: what lies behind the head at F of its length, paddles and feet whole, then the whole brought over the middle
    for s in shapes(d):
        b = s.get("bone")
        if b == "head": continue
        if s["id"] == "trunk" or s["id"] in ("belly", "bellyPale", "tailPale"): map_shape(s, lambda p: [near(p[0]), *p[1:]], 1, [F if "r" in s else 1, 1, 1])
        else: o = 3.8 if b == "pectL" or s["id"] == "pectRoot" else -1.4 if b == "tail1" else -7.3; map_shape(s, lambda p: [near(o) + (p[0] - o) * .9, *p[1:]])
    t = shape(d, "trunk"); J = [-.6]
    P = {p["id"]: p for p in d["parts"]}
    for i in ("tail2", "tail3", "tail4", "tail5", "fluke"): J.append(J[-1] + P[i]["pos"][0]); P[i]["pos"][0] *= F
    a, z = t["pts"][0][0], t["pts"][-1][0]; t["knotsAt"] = [round((a - near(x)) / (a - z), 4) for x in J]; P["tail1"]["pos"][0] = near(-.6); b = P["body"]["size"]
    for k in "acb": b[k][0] = near(b[k][0]) - S
    for p in d["parts"]:
        if p.get("parent") == "body": p["pos"][0] -= S
    for s in shapes(d): map_shape(s, lambda q: [q[0] - S, *q[1:]])
    e = d["sculpt"]["eyes"]; e["at"][0] -= S; e["from"][0] -= S
    recolor(d, body="#4c565c", pale="#d2d0c6"); d["_about"] = ("DORUDON atrox (2027-01-01, " + BY + ") -- EXTINCT: the small cousin of the basilosaurus, 5 m long, from the same warm sea over Egypt's Wadi al-Hitan, 38 million years ago, near the stem of all whales that live now. From the basilosaurus's sculpt with its trunk drawn in to a dolphin's length: a long low toothed head with the nostrils part way up the snout, "
                  "a deep body, a broad FLUKE, no back fin to speak of, paddles that still bend at the elbow, and TINY HIND FEET that no longer bore anything. Calves' skulls bear the basilosaurus's tooth marks.")
    return resized(d, .56)


# ---- small beasts ----------------------------------------------------------------------------------------------------
@old("mammals/opossum", "Deinogalerix", "the GIANT HAIRY HEDGEHOG without spines of Gargano, when it was an island 8 million years ago: 60 cm without the tail, a third of it HEAD, long and pointed like a shrew's; it ate beetles, snails and the island's small beasts, and feared the giant barn owl", 1.28, body="#7e6a54", front="#846f58", head="#8a755c", cheek="#94806a", face="#94806a", muzzle="#a08c76", ear="#b08e7e", earIn="#c8a698", earTip="#b08e7e", leg="#6a5846", foot="#c09a88", hand="#c09a88", tail="#a8887a", tailBase="#7a6452", belly="#b8a68c", chin="#b8a68c", crown="#8a755c", line="#54453a", pad="#a08c76", nose="#a06a66")
def deinogalerix(d):
    head_scale(d, 1.3, pivot=[.14, .118, 0]); snout(d, 1.25, 1.05, .95); ear_fin(d, .85, .8, .85); grow(d, "neck", 1.05, 1.15, 1.2); drop(d, "^eyeLine$"); paints(d, "maskD", "ell", "@line", .01, bone="head", c=[.27, .135, .028], r=[.05, .014, .02], mirror=True)
    for i in ("rump", "loin", "chest"): over(d, i, pat="shag")


@old("mammals/dormouse", "Purgatorius", "the oldest beast thought a PRIMATE, Montana 65 million years ago, when the dust of the dinosaurs had hardly settled, 15 cm with its tail and 40 g: a quick little climber with a pointed face, its ankle already made to turn in the branches, its teeth for fruit and insects", .8, body="#7c5e42", front="#806246", head="#7c5e42", cheek="#96785a", belly="#d8c4a0", muzzle="#8a6c50", pad="#b89c84", chin="#d8c4a0", ear="#8a6a54", leg="#7c5e42", foot="#b89682", hand="#b89682", tail="#6e523a", tip="#6e523a", tipW="#5a422e", mask="#7c5e42", ring="#5a4434", nose="#8a5e56")
def purgatorius(d):
    drop(d, "^mask$", "^tail[A-Z]", "^tailHair", "^tailBrush"); over(d, "noseTip", op=None); snout(d, 2.3, .95, .8); ear_fin(d, .8, .8, .85); d["sculpt"]["eyes"]["r"] *= .8; grow(d, "rump", 1, .9, .9); grow(d, "loin", 1, .88, .88); s = shape(d, "tail"); s["hair"] = 0; s["coat"] = 0; s["pts"] = [[*p[:3], min(p[3], .0042) * (1 - .35 * i / (len(s["pts"]) - 1))] for i, p in enumerate(s["pts"])]


@old("mammals/kinkajou", "Plesiadapis", "a near cousin of the first primates, as common in France and Dakota 57 million years ago as squirrels are now, 75 cm with its bushy tail: a marmot-headed climber with CLAWS, not nails, and two pairs of long CHISEL TEETH that stick out in front, a gap behind them", .92, body="#8a7a62", head="#84745c", back="#6a5c48", belly="#cdbd9e", leg="#74654f", limb="#7e6e57", tail="#74654f", muzzleC="#94846a", ear="#74654f", earIn="#8a745e", paw="#54483a", dark="#54483a", tip="#4a3e32", tooth="#e8d8a8")
def plesiadapis(d):
    over(d, "snout", a=[.245, .256, 0], b=[.338, .23, 0], ra=.041, rb=.017); over(d, "nose", c=[.353, .234, 0]); over(d, "pNose", c=[.353, .234, 0]); over(d, "chin", c=[.3, .216, 0], r=[.046, .013, .019], rot=[0, 0, -12]); drop(d, "^muzzleDark$", "^whisk"); d["sculpt"]["eyes"]["r"] *= .78; e = d["sculpt"]["eyes"]; e["at"][2] += .006; s = shape(d, "tail"); n = len(s["pts"]) - 1; s["pts"] = [[*p[:3], .026 + .016 * math.sin(math.pi * min(1, i / n * 1.05)) if i < n else .012] for i, p in enumerate(s["pts"])]; s["hair"] = .8
    x, y = shape(d, "snout")["b"][:2]; add(d, horned("chiselU", [[x - .004, y - .008, .005, .0048], [x + .008, y - .018, .0055, .004], [x + .01, y - .03, .0055, .0015]], "@tooth")); add(d, horned("chiselL", [[x - .012, y - .024, .004, .0042], [x + .002, y - .029, .0045, .0035], [x + .008, y - .026, .0045, .001]], "@tooth"))


@old("mammals/shrew", "Morganucodon", "one of the FIRST MAMMALS, 205 million years ago, from Wales to Yunnan, 10 cm with the tail: it slipped about by night under the feet of the first dinosaurs, warm, furred, laying eggs as the platypus does, and its jaw still hinged in two ways, the old reptile's and the new", 1.18, body="#5e4a3a", front="#624e3e", head="#5e4a3a", cheek="#7a6450", flank="#7a6450", belly="#a8947c", muzzle="#6a5544", pad="#8a7060", chin="#a8947c", ear="#8a6c5c", earIn="#a88a7a", tail="#6a5544", foot="#b0968a", hand="#b0968a", leg="#6a5544")
def morganucodon(d):
    drop(d, "^tooth"); snout(d, .74, 1.25, 1.3); d["sculpt"]["eyes"]["r"] *= 1.9; d["sculpt"]["eyes"]["at"][1] += .0006; grow(d, "chest", 1, .95, 1); s = shape(d, "tail"); n = len(s["pts"]) - 1; s["pts"] = [[*p[:3], .0036 - .0026 * i / n] for i, p in enumerate(s["pts"])]; s["hair"] = .5; grow(d, "jaw", 1, 1.3, 1.2)


@old("mammals/elephant-shrew", "Megazostrodon", "one of the first mammals, known by a nearly whole skeleton from Lesotho, 200 million years ago, 11 cm with the tail: longer and lower than a shrew, the back long and supple, a narrow snout, big ears and eyes for the night, when the cold-blooded hunters slept", .62, body="#6e6458", front="#726859", head="#6e6458", cheek="#8a7e70", belly="#c4b8a4", muzzle="#7a6e62", leg="#7a6e62", tail="#7a6e62", foot="#b8a294", hand="#b8a294")
def megazostrodon(d): snout(d, .4, 1.2, 1.1); ear_fin(d, .7, .7, .8); d["sculpt"]["eyes"]["r"] *= .9; over(d, "snout", ra=.0068); drop(d, "^eyeRing$", "^eyeLine$", "^snoutTip$")


@old("mammals/platypus", "Castorocauda", "the BEAVER-TAILED swimmer of a Chinese lake, 164 million years ago, in the middle of the dinosaurs' time, 45 cm long: a mammal of its own line with an otter's fur, a pointed face with back-curved teeth for fish, and a FLAT SCALY TAIL like a beaver's; the slab shows fur and scales", 1.0, body="#4e3a2a", front="#523e2d", head="#4e3a2a", cheek="#6a5240", belly="#9a8468", tail="#3a3028", muzzle="#6a5240", web="#5a4a3e", whiskC="#c8b8a0", nose="#1e1814", scaleC="#55483a")
def castorocauda(d):
    drop(d, "^bill", "^shield$", "^groove$", "^spur$", "^whisk"); add(d, {"id": "snoutC", "type": "cone", "bone": "head", "a": [.168, .062, 0], "b": [.214, .051, 0], "ra": .024, "rb": .01, "k": .014, "color": "@head"}); add(d, {"id": "jawC", "type": "ell", "bone": "head", "c": [.188, .043, 0], "r": [.026, .008, .014], "k": .01, "color": "@muzzle"}); add(d, {"id": "noseC", "type": "ell", "bone": "head", "c": [.223, .053, 0], "r": [.0045, .0045, .0055], "k": .003, "color": "@nose"})
    add(d, {"id": "earC", "type": "ell", "bone": "head", "c": [.138, .088, .03], "r": [.007, .008, .004], "k": .003, "color": "@tail", "mirror": True}); over(d, "paddle", c=[-.222, .045, 0], r=[.082, .0095, .043], hair=0); over(d, "paddleTip", c=[-.262, .038, 0], r=[.05, .008, .036], hair=0)
    for i in range(8): paints(d, f"scaleC{i}", "ell", "@scaleC", .002, bone="tail", c=[-.19 - .015 * i, .045, 0], r=[.0022, .03, .05])


@old("mammals/rat", "Ptilodus", "a MULTITUBERCULATE: of the longest-lived order of mammals, which went through the dinosaurs' end and throve, 166 to 35 million years ago; this one from Montana, 60 million years ago, 50 cm with its GRASPING TAIL: a squirrel's ways before squirrels, hind feet that turn backward to go head first down a trunk, and a great blade tooth in the lower jaw", 1.25, body="#8a6a48", front="#8e6e4c", head="#86664a", cheek="#a08060", belly="#dccaa6", muzzle="#947454", ear="#8a6a54", earIn="#b09080", tail="#6e5238", foot="#a8887a", hand="#a8887a", leg="#86664a", chin="#dccaa6", pad="#b09a86", dark="#4a3626", ring="#6e5238")
def ptilodus(d):
    snout(d, .72, 1.3, 1.35); head_scale(d, 1.15, pivot=[.095, .062, 0]); ear_fin(d, .7, .62, .8); grow(d, "jaw", 1, 1.3, 1.2); d["sculpt"]["eyes"]["r"] *= 1.25; s = shape(d, "tail"); n = len(s["pts"]) - 1; s["pts"] = [[*p[:3], .0105 - .006 * i / n] for i, p in enumerate(s["pts"])]; s["hair"] = .7
    paints(d, "backStripe", "ell", "@dark", .004, c=[-.02, .102, 0], r=[.1, .016, .0055])
    paints(d, "sideStripe", "ell", "@dark", .004, c=[-.02, .088, .024], r=[.085, .005, .012], mirror=True)


# ---- pouched hunters -------------------------------------------------------------------------------------------------
@old("mammals/thylacine", "Borhyaena", "a marsupial kind of HYENA-WOLF of Patagonia, 17 million years ago, 1.5 m long and half as heavy again as a thylacine: a short strong face, a low long body on short strong legs, a long tail; on an island continent without cats or dogs it and its kin were the beasts of prey, with the terror birds", 1.05, body="#7c6248", head="#705841", muzzle="#5e4936", muzzleC="#5e4936", ear="#5e4936", leg="#5e4936", tail="#6a523c", belly="#ac9474", chestc="#94795a", throat="#9a8060", saddle="#5e4936", foot="#4a3a2c", stripe="#54402e", chin="#7a6450", ring="#7c6248")
def borhyaena(d):
    drop(d, "^stripe", "^thighStripe"); head_scale(d, 1.14); snout(d, .8, 1.2, 1.35); slimmer(d, ("fore", "hind"), 1.2, 1, 1.3); grow(d, "chest", 1, 1.08, 1.22); grow(d, "loin", 1, 1.1, 1.2); grow(d, "rump", 1, 1.0, 1.1); grow(d, "neck", 1, 1.2, 1.3); ear_fin(d, .8, .75, .85); grow(d, "zygo", 1.1, 1.1, 1.15); R = random.Random(3)
    for i in range(26): paints(d, f"spotB{i}", "ell", "@stripe", .006, c=[R.uniform(-.38, .36), R.uniform(.48, .64), .1], r=[R.uniform(.014, .024), R.uniform(.012, .02), .06], mirror=True)


@old("mammals/thylacine", "Lycopsis", "a fox-faced pouched hunter of South America, 15 to 11 million years ago, 1.1 m long without the tail: slim, long in the snout, a climber as well as a runner; one skeleton from Colombia still had the bones of a rodent in its belly", .88, body="#a06a42", head="#96623e", muzzle="#8a5a3a", muzzleC="#8a5a3a", ear="#5a3c28", leg="#5a3e2c", tail="#8a5a3a", belly="#dcc6a0", chestc="#c8a880", throat="#dcc6a0", saddle="#7c4e32", foot="#3e2c20", stripe="#a06a42", tip="#3e2c20", ring="#c8a880", chin="#e0ccaa")
def lycopsis(d):
    drop(d, "^stripe", "^thighStripe"); snout(d, 1.2, .95, .92); ear_fin(d, 1.05, 1.15, 1.05); s = shape(d, "tail"); n = len(s["pts"]) - 1; s["pts"] = [[*p[:3], p[3] * .75 + .022 * math.sin(math.pi * i / n)] for i, p in enumerate(s["pts"])]; s["hair"] = .7; paints(d, "tailTipL", "ell", "@tip", .03, bone="tail", c=[-.9, .35, 0], r=[.1, .09, .08])


@old("mammals/tasmanian-devil", "Didelphodon", "the largest mammal that lived beside the TYRANNOSAUR, Montana 66 million years ago, 1 m with the tail: a kin of the marsupials, with an otter's low long body and, for its size, the STRONGEST BITE any mammal has had, for snails, turtles, carrion, and now and then a young dinosaur", 1.15, body="#6a5238", front="#6e563c", head="#664e36", cheek="#7c6448", belly="#a88e6a", muzzle="#7a6248", pad="#8a7058", chin="#a88e6a", ear="#5a4632", earIn="#a8806c", earRim="#7a5e4a", leg="#54402c", foot="#4a3828", hand="#4a3828", tail="#5e4832", blaze="#6a5238", rumpBar="#6a5238", lip="#7a5a4a", whisker="#d8ccb4", eye="#1a100a")
def didelphodon(d):
    drop(d, "^blaze", "^rumpBar$", "^lipPink$"); ear_fin(d, .72, .6, .8); grow(d, "rump", 1.08, 1, .96); grow(d, "chest", 1, .92, .95); snout(d, 1.1, 1, 1.1); grow(d, "cheek", 1, 1.05, 1.1); s = shape(d, "tail"); n = len(s["pts"]) - 1; s["pts"] = [[-.238 + (p[0] + .238) * 1.25, p[1] - .02 * i / n, 0, .052 - .038 * i / n] for i, p in enumerate(s["pts"])]


# ---- forerunners: the beast-headed of South Africa and the Urals -------------------------------------------------------
def bob(d, *keep):
    """a shorter tail: the named last joints away, the one before them drawn to a point"""
    drop(d, *[f"^{k}$" for k in keep[1:]]); s = shape(d, keep[0]); n = len(s["pts"]) - 1; s["pts"] = [[*p[:3], p[3] * (1 - .92 * (i / n) ** 1.5)] for i, p in enumerate(s["pts"])]


NO_CREST = ("^horn", "^nasalKnob$", "^browBoss$", "^tusk$")


@old("dinosaurs/estemmenosuchus", "Moschops", "the HEAD-BUTTER of the Karoo, 265 million years ago, 2.7 m long: a plant eater built like a barrel on its elbows, far higher and heavier before than behind, a short deep face and a skull roof TEN CENTIMETRES THICK, with which the bulls may have run at each other; short tail", .95, back="#74604a", head="#7e6850", limb="#68563f", jaw="#948066", belly="#a8947a", stripe="#4e3f2e", horn="#8a7256")
def moschops(d):
    drop(d, *NO_CREST, "^fang", "^cheek", "^incisor", "^fenestra$", "^mouth", "^notch$"); [move(d, i, 0, .045, 0) for i in ("jaw", "chin")]; snout(d, .62, 1.05, 1.5); add(d, {"id": "dome", "type": "ell", "bone": "head", "c": [1.16, .9, 0], "r": [.175, .125, .145], "k": .06, "color": "@head"}); add(d, {"id": "mouthM", "type": "tube", "bone": "head", "op": "sub", "k": .006, "color": "@mouth", "mirror": True, "pts": [[1.5, .645, 0, .007], [1.47, .642, .06, .007], [1.38, .638, .1, .007], [1.26, .64, .115, .006]]}); add(d, {"id": "domeTop", "type": "ell", "bone": "head", "op": "paint", "c": [1.16, 1.0, 0], "r": [.13, .05, .1], "k": .04, "color": "@horn"}); move(d, "brow", .04, -.02, .025); d["sculpt"]["eyes"]["at"] = [1.262, .855, .118]
    grow(d, "chest", 1.35, 1.25, 1.18); move(d, "chest", -.06, .04, 0); grow(d, "shoulder", 1.1, 1.25, 1.2); grow(d, "trunk", 1, 1.08, 1); grow(d, "hips", 1, .88, .88); grow(d, "neck", 1, 1.3, 1.3); grow(d, "neckH", 1, 1.15, 1.2); grow(d, "belly", 1, 1.05, 1); bob(d, "tail2", "tail3", "tail4")


@old("dinosaurs/estemmenosuchus", "Anteosaurus", "the great hunter of the Karoo, 262 million years ago, over 5 m long: largest beast of prey on land before the dinosaurs, a skull of 80 cm with a BOSS OVER EACH EYE, interlocking front teeth and heavy canines, a long body and tail low over sprawled legs", 1.5, back="#55493a", head="#5e5040", limb="#4c4134", jaw="#8a7a60", belly="#a29070", stripe="#2c2419", horn="#6e5e4a", eye="#c89a3a")
def anteosaurus(d):
    drop(d, "^horn", "^nasalKnob$", "^tusk$"); head_scale(d, 1.12, pivot=[.95, .7, 0]); snout(d, 1.22, 1, 1.25)
    for i in ("fang1", "fang2"): s = shape(d, i); y = s["pts"][0][1]; s["pts"] = [[p[0], y + (p[1] - y) * 1.25, p[2], p[3] * 1.4] for p in s["pts"]]
    e = d["sculpt"]["eyes"]["at"]; add(d, {"id": "bossA", "type": "ell", "bone": "head", "c": [e[0] - .05, e[1] + .09, .1], "r": [.095, .045, .055], "rot": [0, 0, 10], "k": .02, "color": "@horn", "mirror": True}); grow(d, "trunk", 1, .88, .82); grow(d, "belly", 1, .8, .82); grow(d, "hips", 1, 1.02, .95); grow(d, "chest", 1, .95, .9); grow(d, "nasal", 1, 1.15, 1.1)
    for i in range(6): paints(d, f"barA{i}", "ell", "@stripe", .03, c=[.55 - .22 * i, .9, 0], r=[.035, .2, .36], rot=[0, 0, 12])


@old("dinosaurs/estemmenosuchus", "Titanophoneus", "the titanic murderer of the Urals, 267 million years ago, 2.8 m long: a long low hunter with a LONG NARROW HEAD, great canines, and short sprawled legs under a slender body with a strong tail; it followed the plant eaters along the rivers of the Permian red beds", .84, back="#7a5a42", head="#7e5e46", limb="#6c4e3a", jaw="#a88c6c", belly="#c0a684", stripe="#4a3222", eye="#d8a840")
def titanophoneus(d):
    drop(d, *NO_CREST); snout(d, 1.3, .86, .95); grow(d, "cranium", 1, .82, .9); grow(d, "trunk", 1, .74, .7); grow(d, "belly", 1, .6, .7); move(d, "belly", 0, .06, 0); grow(d, "chest", 1, .8, .8); grow(d, "hips", 1, .88, .85); grow(d, "neck", 1, .85, .85); slimmer(d, ("fore", "hind"), .85, 1, .85); move(d, "brow", 0, -.018, 0)
    for i in ("fang1", "fang2"): s = shape(d, i); y = s["pts"][0][1]; s["pts"] = [[p[0], y + (p[1] - y) * 1.3, p[2], p[3] * 1.2] for p in s["pts"]]
    for i in range(7): paints(d, f"barT{i}", "ell", "@stripe", .02, c=[.6 - .18 * i, .86, 0], r=[.03, .12, .25])


def beaked(d, L=.085, drop_=.05, r=.06, hook=1.0):
    """the lystrosaurus's steep face away; a snout L long that sinks by drop_ to a horn beak"""
    drop(d, "^face$", "^cheek$", "^beak$", "^jawBeak$", "^naris$", "^mouth$", "^tusk$", "^socket$"); x, y = .575, .352; X, Y = x + L, y - drop_
    add(d, {"id": "snoutK", "type": "cone", "bone": "head", "a": [x, y, 0], "b": [X, Y, 0], "ra": r, "rb": r * .66, "k": .03, "color": "@head"}); add(d, {"id": "gapeK", "type": "ell", "bone": "head", "c": [.545, .312, 0], "r": [.06, .05, r * .8], "k": .02, "color": "@head"}); add(d, {"id": "beakK", "type": "ell", "bone": "head", "c": [X + .018, Y - .018 * hook, 0], "r": [.03, .035 * hook, r * .55], "rot": [0, 0, -20], "k": .012, "color": "@horn"})
    over(d, "jaw", c=[(.5 + X) / 2, Y - .045, 0], r=[(X - .46) / 2, .026, r * .72]); add(d, {"id": "jawTipK", "type": "ell", "bone": "head", "c": [X - .005, Y - .048, 0], "r": [.03, .022, r * .5], "k": .012, "color": "@horn"}); add(d, {"id": "narisK", "type": "ell", "bone": "head", "op": "sub", "c": [X - .005, Y + .018, r * .55], "r": [.009, .007, .01], "k": .003, "color": "@mouth", "mirror": True})
    add(d, {"id": "mouthK", "type": "tube", "bone": "head", "op": "sub", "k": .003, "color": "@mouth", "mirror": True, "pts": [[X + .03, Y - .034, .008, .003], [X - .02, Y - .028, r * .62, .003], [x - .03, Y - .018, r * .95, .002]]}); return X, Y


@old("dinosaurs/lystrosaurus", "Placerias", "the last great TWO-TUSKER, Arizona 220 million years ago, 3.2 m long and a tonne, among the first dinosaurs: an ox of a beast with a beak, a deep neck, and a broad BONY TUSK on each cheek pointing down and forward, not a tooth at all, to dig with. Forty of them died together at one waterhole", 2.9, back="#6e6450", head="#756a54", limb="#5e5544", jaw="#8a7e66", belly="#a09478", horn="#4a4236", claw="#2e281f", tusk="#a89c84")
def placerias(d):
    X, Y = beaked(d, .1, .055, .066); grow(d, "chest", 1.05, 1.15, 1.08); grow(d, "neck", 1, 1.2, 1.2); grow(d, "neckH", 1, 1.15, 1.15); grow(d, "trunk", 1, 1.05, 1)
    add(d, {"id": "flange", "type": "cone", "bone": "head", "a": [X - .055, Y + .015, .046], "b": [X - .01, Y - .07, .066], "ra": .032, "rb": .018, "k": .014, "color": "@head", "mirror": True}); add(d, {"id": "flangeTip", "type": "horn", "bone": "head", "pts": [[X - .018, Y - .055, .064, .019], [X + .004, Y - .088, .07, .014], [X + .018, Y - .115, .072, 0]], "color": "@tusk", "mirror": True}); grow(d, "temple", 1.1, 1.1, 1.15)


@old("dinosaurs/lystrosaurus", "Kannemeyeria", "the ox of the early Triassic, 245 million years ago, South Africa to China, 3 m long: a dicynodont with a HIGH NARROW CREST running up and back over the skull for the jaw muscles, a sharp hooked beak, two short tusks, a huge gut on stout sprawled legs", 2.65, back="#8a6a4a", head="#8e6e4e", limb="#745840", jaw="#a88a68", belly="#bca07c", horn="#54402e", tusk="#e8dcc0")
def kannemeyeria(d):
    X, Y = beaked(d, .115, .062, .056, 1.25); add(d, {"id": "crestK", "type": "ell", "bone": "head", "c": [.478, .425, 0], "r": [.1, .047, .019], "rot": [0, 0, -34], "k": .022, "color": "@head"}); add(d, {"id": "noseRidge", "type": "tube", "bone": "head", "pts": [[.565, .405, 0, .014], [.62, .375, 0, .016], [X, Y + .032, 0, .013]], "k": .014, "color": "@head"}); grow(d, "cranium", 1, 1, .88)
    add(d, horned("tuskK", [[X - .035, Y - .01, .042, .012], [X - .026, Y - .055, .05, .01], [X - .018, Y - .085, .051, 0]], "@tusk")); grow(d, "belly", 1, 1.1, 1.08); grow(d, "trunk", 1, 1.08, 1.06); grow(d, "neck", 1, 1.15, 1.1)


@old("dinosaurs/lystrosaurus", "Diictodon", "the burrower of the Karoo, 255 million years ago, 45 cm long, by far its commonest beast: a LONG LOW BODY on short legs with strong claws, a square beaked head a quarter of its length. Pairs lie curled together at the bottom of CORKSCREW BURROWS a metre and a half deep", .42, back="#8a7458", head="#927c60", limb="#786450", jaw="#a8947a", belly="#c0ac8c", horn="#4a3e32", claw="#2a241c", tusk="#ece2c8", stripe="#5e4e3a")
def diictodon(d):
    X, Y = beaked(d, .06, .035, .062); grow(d, "trunk", 1.08, .74, .72); move(d, "trunk", 0, -.02, 0); grow(d, "belly", 1.05, .7, .72); move(d, "belly", 0, .012, 0); grow(d, "chest", 1, .8, .78); grow(d, "hips", 1, .85, .85); head_scale(d, 1.16, pivot=[.44, .335, 0]); slimmer(d, ("fore", "hind"), .9, 1, .9); X, Y = .44 + (X - .44) * 1.16, .335 + (Y - .335) * 1.16
    add(d, horned("tuskD", [[X - .04, Y - .01, .05, .01], [X - .032, Y - .055, .056, .008], [X - .024, Y - .08, .056, 0]], "@tusk")); paints(d, "backD", "ell", "@stripe", .02, c=[.05, .42, 0], r=[.3, .05, .05])


@old("dinosaurs/lystrosaurus", "Dicynodon", "the TWO-DOG-TOOTH from which the whole tribe has its name, 252 million years ago, at the very end of the Permian, 1.2 m long: toothless but for two tusks, a horny beak, a barrel body; the great dying took it, and only its cousin the lystrosaurus came through", 1.06, back="#6a6a50", head="#727258", limb="#5a5a44", jaw="#8e8c6e", belly="#aaa684", horn="#3e3a2c", tusk="#ece2c8", stripe="#44452f")
def dicynodon(d):
    X, Y = beaked(d, .088, .05, .06); add(d, horned("tuskDi", [[X - .045, Y - .002, .046, .0145], [X - .035, Y - .06, .057, .0115], [X - .025, Y - .11, .058, 0]], "@tusk")); grow(d, "trunk", 1.02, .95, .92); grow(d, "belly", 1, .9, .9); R = random.Random(5)
    for i in range(40): paints(d, f"spotDi{i}", "ell", "@stripe", .005, c=[R.uniform(-.24, .36), R.uniform(.33, .44), R.uniform(-.14, .14)], r=[R.uniform(.014, .026), .03, R.uniform(.012, .022)])


# ---- dog-jaws --------------------------------------------------------------------------------------------------------
@old("dinosaurs/gorgonopsid", "Cynognathus", "the DOG-JAW of the early Triassic, 245 million years ago, 1.8 m long, on every southern land: a head like a wolf's made too big, 40 cm of it, wide at the cheeks where the jaw muscles lay, with dog's teeth of three kinds; near the line that became mammals, and maybe already FURRED", .84, body="#7a5e42", head="#745a40", muzzle="#6a523c", muzzleC="#6a523c", jaw="#a08a6a", belly="#b89e7a", chestc="#9a8060", throat="#a88e6c", saddle="#4e3a28", leg="#5e4834", foot="#46362a", tail="#664e38", mask="#5e4834", ear="#745a40", hairC="#5a4430")
def cynognathus(d):
    drop(d, "^sabre$", "^brow$")
    for s in shapes(d):
        if s.get("pat") == "scales": s["pat"] = "agouti"
    for i, f in ((0, 1.18), (1, 1.25), (2, 1.2), (3, 1.08)): grow(d, f"skull{i}", 1, 1, f)
    for i in (0, 1, 2): grow(d, f"mand{i}", 1, 1.25, 1.25)
    add(d, {"id": "sagittal", "type": "tube", "bone": "head", "pts": [[.72, 1.11, 0, .018], [.82, 1.15, 0, .022], [.93, 1.135, 0, .014]], "k": .03, "color": "@head"}); add(d, horned("canU", [[1.19, 1.02, .07, .016], [1.196, .95, .08, .011], [1.186, .905, .079, 0]], "@tooth")); s = shape(d, "tail"); n = len(s["pts"]) - 1; s["pts"] = [[*p[:3], p[3] * (1 + .3 * i / n)] for i, p in enumerate(s["pts"])]; slimmer(d, ("fore", "hind"), 1.05, 1, 1.1)
    for i in range(5): add(d, horned(f"post{i}", [[1.0 + .034 * i, 1.01, .088 - .002 * i, .008], [1.0 + .034 * i, .985, .091 - .002 * i, .005], [.998 + .034 * i, .965, .091 - .002 * i, 0]], "@tooth"))
    for i in range(6): paints(d, f"barC{i}", "ell", "@saddle", .03, c=[.3 - .15 * i, .86, 0], r=[.024, .12, .26])


@old("mammals/badger", "Thrinaxodon", "the little furred burrower that outlived the great dying, South Africa and Antarctica 250 million years ago, 50 cm long: half reptile, half weasel, the legs still a little sprawled, whisker pits on the snout, NO OUTER EARS. One was found curled up in its burrow with a wounded amphibian asleep beside it", .62, body="#8a6e4e", leg="#6a543c", tail="#74593e", white="#8a6e4e", paw="#54412e", ear="#5a4632", dark="#54412e", claw="#3a2e22", belly="#c0a47c", muzzle="#7a6044", nose="#2a1e16")
def thrinaxodon(d):
    drop(d, "^ear", "^stripe", "^mask", "^crown", "^white", "^face", "^blaze", "^cheekW", "^chinW", "^band")
    for s in shapes(d):
        if s.get("pat") == "badger": s["pat"] = "agouti"
    grow(d, "barrel", 1.05, .84, .82); grow(d, "rump", 1, .74, .7); move(d, "rump", 0, -.012, 0); grow(d, "hips", 1, .8, .85); grow(d, "belly", 1, .9, .8); head_scale(d, 1.12, pivot=[.245, .171, 0]); grow(d, "cheek", 1, 1, 1.15); drop(d, "^tail$")
    add(d, {"id": "tailT", "type": "tube", "bone": "tail", "pts": [[-.35, .215, 0, .05], [-.43, .18, 0, .036], [-.52, .125, 0, .026], [-.6, .075, 0, .016], [-.66, .05, 0, .006]], "k": .03, "color": "@tail", "pat": "agouti"}); paints(d, "earHole", "ell", "@dark", .004, bone="head", c=[.262, .17, .058], r=[.007, .009, .02], mirror=True); paints(d, "backT", "ell", "@dark", .03, c=[-.05, .3, 0], r=[.32, .035, .04]); paints(d, "bellyT", "ell", "@belly", .02, c=[-.05, .08, 0], r=[.3, .03, .1])


# ---- the sail-backs' kin, and a great amphibian ------------------------------------------------------------------------
@old("dinosaurs/edaphosaurus", "Diadectes", "one of the FIRST BIG PLANT EATERS on land, Texas and Thuringia 290 million years ago, 3 m long: neither quite amphibian nor reptile, a wide heavy body slung between stout sprawled legs, a short blunt head with peg teeth in front and grinders behind, no sail", .96, back="#6e5a42", head="#78634a", limb="#604e3a", jaw="#a08a68", belly="#b8a27e", stripe="#4e3e2c", eye="#b88a3a")
def diadectes(d):
    drop(d, "^sail$", "^spine", "^crossbar", "^bar[0-9]", "^ring[0-9]", "^mask$"); head_scale(d, 1.5, pivot=[.8, .47, 0]); snout(d, .72, 1.05, 1.5); drop(d, "^chin$", "^jaw$", "^mouth", "^notch$"); add(d, {"id": "jawD", "type": "ell", "bone": "head", "c": [1.01, .415, 0], "r": [.135, .042, .07], "rot": [0, 0, 4], "k": .025, "color": "@jaw"}); add(d, {"id": "mouthD", "type": "tube", "bone": "head", "op": "sub", "k": .004, "color": "@mouth", "mirror": True, "pts": [[1.16, .44, .0, .005], [1.13, .44, .05, .005], [1.06, .437, .078, .005], [.97, .435, .088, .004]]}); slimmer(d, ("fore", "hind"), 1.15, 1, 1.25); grow(d, "chest", 1, 1.08, 1); grow(d, "neck", 1, 1.2, 1.25); grow(d, "neckH", 1, 1.1, 1.2); grow(d, "dorsum", 1, .8, 1.6); bob(d, "tail3", "tail4"); R = random.Random(8)
    for i in range(6): add(d, {"id": f"ribPlate{i}", "type": "ell", "c": [.46 - .11 * i, .45, .2], "r": [.045, .07, .05], "k": .03, "color": "@back", "pat": "scales", "mirror": True})
    for i in range(46): paints(d, f"blotD{i}", "ell", "@stripe", .012, c=[R.uniform(-.45, .65), .55, R.uniform(-.26, .26)], r=[R.uniform(.03, .055), .12, R.uniform(.025, .045)])


def unsailed(d): drop(d, "^sail$", "^spine", "^crossbar")


@old("dinosaurs/dimetrodon", "Ophiacodon", "the snake-tooth of the Permian rivers, Texas and New Mexico 290 million years ago, 3 m long: the dimetrodon's older cousin without a sail, known by its HIGH, NARROW, LONG SKULL, the eye far back and high, and many small sharp teeth, for fish along the banks", .93, back="#4e5a4c", head="#566252", limb="#465044", jaw="#8c8e72", belly="#b0ac8a", stripe="#2c352c", eye="#c8a848")
def ophiacodon(d):
    unsailed(d); stretched_head(d, [.84, .47, 0], [1.25, 1.35, .92]); grow(d, "dorsum", 1, .8, 1.3); grow(d, "trunk", 1, .95, .9); drop(d, "^fang2$", "^notch$")


def stretched_head(d, o, f):
    """every shape on the head drawn out from o, each axis by its own f, the eyes with them"""
    for s in shapes(d):
        if s.get("bone") == "head": map_shape(s, lambda p: [o[j] + (p[j] - o[j]) * f[j] for j in range(3)] + list(p[3:]), 1, f)
    e = d["sculpt"]["eyes"]
    for k in ("at", "from"): e[k] = [o[j] + (e[k][j] - o[j]) * f[j] for j in range(3)]


@old("dinosaurs/dimetrodon", "Sphenacodon", "the wedge-tooth of New Mexico, 290 million years ago, 2.5 m long: the dimetrodon's nearest cousin, the same deep head with two sizes of fangs, but instead of a sail only a LOW RIDGE of blade-like spines along the back, sheathed in muscle", .8, back="#7a5440", head="#7e5a44", limb="#6a4836", jaw="#a88a6c", belly="#c0a482", stripe="#42291e", sail="#8a5a40", sailMid="#9a6a4a", sailRim="#54362a", spine="#6a4836", spineTip="#54362a")
def sphenacodon(d):
    drop(d, "^spine", "^crossbar"); s = shape(d, "sail"); e = [[p[0], .56 + (p[1] - .56) * .2, *p[2:]] for p in s["edge"]]; over(d, "sail", edge=e, thick=max(.05, 1.6 * s.get("thick", .03))); grow(d, "dorsum", 1, 1.3, 1.1)


@old("dinosaurs/dimetrodon", "Eryops", "the great AMPHIBIAN of the coal swamps and red beds, Texas to New Mexico, 295 million years ago, 2 m long and 90 kg: a huge FLAT BROAD HEAD like a crocodile's shovel, eyes on top, rims full of teeth and fangs in the palate, a barrel body on short stout legs, a short tail; it lay at the bank for fish and whatever came to drink", .86, back="#5a5a42", head="#62624a", limb="#525240", jaw="#a09a74", belly="#bcb48c", stripe="#3a3c2a", eye="#c89c38", tooth="#ece2c4")
def eryops(d):
    unsailed(d); drop(d, *[f"^{i}$" for i in ids(d) if shape(d, i).get("bone") == "head" and i not in ("neckH", "throat")]); drop(d, "^bar[0-9]", "^ring[0-9]")
    for s in shapes(d):
        if s.get("pat") == "scales": s["pat"] = "coarse"
    H = lambda id, c, r, col="@head", **k: add(d, {"id": id, "type": "ell", "bone": "head", "c": c, "r": r, "k": .05, "color": col, "pat": "coarse", **k})
    H("skullE", [.93, .475, 0], [.18, .075, .185]); H("midE", [1.07, .455, 0], [.19, .062, .165]); H("snoutE", [1.2, .44, 0], [.13, .05, .125]); H("jawE", [1.05, .385, 0], [.27, .042, .165], "@jaw"); H("jowlE", [.9, .4, .1], [.13, .05, .08], "@jaw", mirror=True); H("orbE", [.985, .53, .075], [.045, .028, .038], mirror=True)
    d["sculpt"]["eyes"]["at"] = [.995, .548, .092]; d["sculpt"]["eyes"]["from"] = [.985, .52, .06]
    rim = [(1.318, .035), (1.3, .075), (1.26, .108), (1.2, .135), (1.13, .156), (1.05, .17), (.97, .178)]; add(d, {"id": "mouthE", "type": "tube", "bone": "head", "op": "sub", "k": .004, "color": "@mouth", "mirror": True, "pts": [[x, .419, z + .006, .007] for x, z in [(1.326, .0)] + rim]}); add(d, {"id": "narisE", "type": "ell", "bone": "head", "op": "sub", "c": [1.27, .482, .06], "r": [.014, .01, .012], "k": .004, "color": "@mouth", "mirror": True})
    for i, (x, z) in enumerate(rim): add(d, horned(f"toothE{i}", [[x - .006, .428, z - .004, .0085], [x - .004, .405, z + .002, .006], [x - .004, .384 + .008 * (i % 2), z + .002, 0]], "@tooth"))
    grow(d, "neckH", 1, .85, 1.5); grow(d, "neck", 1, .9, 1.35); grow(d, "throat", 1, 1, 1.6); grow(d, "chest", 1, 1, 1.18); grow(d, "trunk", 1, 1.05, 1.15); grow(d, "belly", 1, 1.1, 1.2); grow(d, "dorsum", 1, .6, 1.8); slimmer(d, ("fore", "hind"), 1.15, 1, 1.25); bob(d, "tail2", "tail3", "tail4"); R = random.Random(11)
    for i in range(60): paints(d, f"blotE{i}", "ell", "@stripe", .012, c=[R.uniform(-.7, .75), .55, R.uniform(-.22, .22)], r=[R.uniform(.025, .05), .14, R.uniform(.022, .045)])


if __name__ == "__main__": main()
