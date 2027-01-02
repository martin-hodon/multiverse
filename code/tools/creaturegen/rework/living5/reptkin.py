# reptkin.py (2027-01-01) -- reptiles near enough to one we have to be a row of its `variants` (looks.py), living and long dead.
#   python3 rework/living5/reptkin.py [names]      writes the rows named (none: all) into their assets and build-checks them
import re, random
import looks
from looks import *
from fishkin import squeeze, fin
looks.LOOKS.clear()

def sail(id, bone, color, root, edge, **kw): return {"id": id, "type": "fin", "bone": bone, "color": color, "root": [list(p) for p in root], "edge": [[*p[:3], 1] for p in edge], **kw}


# ---- lizards ----------------------------------------------------------------------------------------------------------
@look("others/wall-lizard", "green lizard", "Lacerta viridis, the big one of Europe's sunny hedges, 35 cm: EMERALD peppered with black, the cock's THROAT SKY BLUE in spring; it bites and holds on", 1.75, {"male": False, "spotted": False}, back="#5aa632", head="#4f9a34", dark="#2e5a1e", pale="#7cc04a", pale2="#6cb440", belly="#d8e07a", throat="#3a8ad8", tailU="#cad878", blue="#2f78c4", limb="#569a34", toe="#5e8a3c", mouth="#2a3a1a", lip="#5aa8d8", tymp="#3c6a2a", tail="#6a9440", collar="#4a98d8", lid="#4f9a34", eye="#c87a2a")
def green_lizard(d):
    squeeze(d, 1.08, 1.1, only="^head|^temple|^trunk"); rng = random.Random(3)
    for i in range(46): x = rng.uniform(-.0, .045); a = math.radians(rng.uniform(-10, 85)); paints(d, f"pep{i}", "ell", "@dark", .0001, bone="nape" if x > .041 else "chest" if x > .026 else "body", c=[x, .0082 + .0036 * math.sin(a), .0058 * math.cos(a)], r=[.0003, .0003, .0007], mirror=bool(i % 2))


@look("others/wall-lizard", "whiptail", "the racerunner of American deserts, 27 cm, sharp-nosed and never still, SIX PALE STRIPES from head to a long blue-grey WHIP of a tail; of some kinds there are only females, who lay without ever having met a male", 1.35, {"male": False, "spotted": False}, back="#33291e", head="#54483a", dark="#2a2018", pale="#e6d698", pale2="#d8c88c", belly="#dfe6e6", throat="#c8dce4", tailU="#c4d8e0", blue="#4a90b8", limb="#4a3e30", toe="#5a5040", mouth="#2a2018", lip="#a8a890", tymp="#3a3026", tail="#5a8096", collar="#c0d0d4", lid="#54483a", eye="#c8902a")
def whiptail(d):
    squeeze(d, .96, .9, only="^head|^temple|^trunk")
    for i, a in enumerate((72, 38, 8)): u = math.radians(a); paints(d, f"str{i}", "tube", "@pale", .00015, mirror=True, pts=[[x, y + h * math.sin(u), w * math.cos(u), .00042] for x, y, h, w in ((.048, .0087, .0031, .0036), (.038, .0083, .0034, .0049), (.0225, .0081, .0037, .0055), (.008, .0079, .0033, .0049), (-.001, .0074, .0028, .0036))])
    for i in range(1, 5): tint(d, tail=f"^tail{i}$")


@look("others/monitor", "tegu", "the black-and-white tegu of Argentina and Brazil, 1.1 m: a STOUT glossy lizard banded in beads of white on black, heavy-jowled, the cock's cheeks like cushions; it robs nests, eats fruit, and in the breeding season warms its own blood. Hunted for boots, kept as a house pet that comes when called", .84, {"spots": False}, back="#1e1e1e", head="#3a3832", chin="#e6e2d4", belly="#dcd8ca", limb="#262624", spot="#e4e0d2", bar="#1a1a1a", claw="#2a2620", tongue="#b04a5a", mouth="#14120e", ear="#14120c", eye="#9a5a2a")
def tegu(d):
    squeeze(d, 1.16, 1.24, only="^trunk|^neck$|^shoulders|^pelvis|^tailRoot"); grow(d, "jowl", 1.15, 1.25, 1.5); grow(d, "snout", .9, 1.15, 1.15); grow(d, "headM", .95, 1.12, 1.1); rng = random.Random(7)
    for i in range(9):
        x = .31 - .062 * i; w = .088 if -.16 < x < .22 else .066
        for j in range(5): a = math.radians(-20 + 27 * j); paints(d, f"bead{i}_{j}", "ell", "@spot", .003, bone="nape" if x > .29 else "chest" if x > .13 else "body" if x > -.19 else "caud1", c=[x + rng.uniform(-.008, .008), .092 + .056 * math.sin(a), w * math.cos(a)], r=[rng.uniform(.008, .016), .012, .016], mirror=True)
    P = shape(d, "tail")["pts"]
    for i in range(2, len(P) - 3, 3): paints(d, f"ringT{i}", "ell", "@spot", .003, bone=f"caud{min(4, 1 + i * 4 // len(P))}", c=P[i][:3], r=[.011, P[i][3] * 1.2, P[i][3] * 1.2])


@look("others/anole", "Draco", "the FLYING LIZARD of the forests from Malabar to the Philippines, 20 cm: six pairs of ribs reach out of its sides and stretch two WINGS OF SKIN, orange barred with black, on which it sails thirty metres from tree to tree; the cock flashes a yellow throat flag. Linnaeus named it dragon", 1.35, {"dewlap": True}, back="#7a6a50", head="#7e7058", belly="#c8bc9c", lip="#a8987a", limb="#74644c", toe="#6a5c46", pad="#74644c", stripe="#5a4c38", dewlap="#f0cc2a", dewlapRim="#f6e07a", dewlapRow="#e0b020", eye="#a87a3a", lid="#8a7c62", wing="#d87a28", wingD="#2a1c14", rib="#3a2418")
def draco(d):
    drop(d, "Pad$"); grow(d, "dewlap", .62, 1.5, 1); grow(d, "trunkM", 1, .85, 1); O = [(.0285, .0068), (.029, .022), (.024, .033), (.015, .0385), (.004, .038), (-.006, .031), (-.012, .019), (-.014, .006)]; E_ = curve([[x, .0092 + .0012 * math.sin(z * 60), z] for x, z in O], 24)
    add(d, sail("patagium", "body", "@wing", [[.027 - .0055 * i, .0092, .003] for i in range(8)], E_, mirror=True))
    for i, (x0, x1, z) in enumerate(((.025, .0265, .0315), (.019, .0195, .0362), (.013, .0125, .0385), (.007, .0055, .038), (.001, -.0015, .0345), (-.005, -.0085, .0265))): add(d, {"id": f"rib{i}", "type": "horn", "mirror": True, "color": "@rib", "sides": 5, "pts": [[x0, .0096, .003, .0009], [(x0 + x1) / 2, .0102, z * .55, .0008], [x1, .0104, z, .0003], [x1, .0104, z + .0004, 0]]})
    for i, (x, z, r) in enumerate(((.02, .016, .0042), (.012, .018, .005), (.003, .016, .0045), (.019, .028, .0045), (.009, .0315, .0055), (-.002, .027, .005), (-.006, .016, .004))): add(d, {"id": f"blotch{i}", "type": "ell", "c": [x, .0092 + .0012 * math.sin(z * 60), z], "r": [.0017, .0009, r], "rot": [0, 14 * (i % 3 - 1), 0], "k": .0002, "color": "@wingD", "mirror": True})


@look("others/anole", "plumed basilisk", "the JESUS CHRIST LIZARD of Central American streams, 65 cm, mostly tail: leaf green dotted with blue, the cock with THREE SAILS, on the head, the back and the tail; startled, it runs on its hind legs over the water, slapping the air into it under fringed toes", 3.6, {"dewlap": False}, back="#3c9a4a", head="#46a450", belly="#a8d890", lip="#8cd0a0", limb="#3a9046", toe="#38843e", pad="#3a9046", stripe="#8ad8e0", dewlap="#3c9a4a", dewlapRim="#3c9a4a", dewlapRow="#3c9a4a", eye="#e0a82a", lid="#46a450", sail="#348a44", ray="#266a36")
def basilisk(d):
    drop(d, "Pad$", "^dorsal"); comb = lambda X, H, n: [[x, y + h, 0] for x, y, h in curve([[X[i][0], X[i][1], H[i]] for i in range(len(X))], n)]
    add(d, sail("crestHead", "head", "@sail", [[.053, .0136, 0], [.047, .0143, 0], [.041, .0137, 0], [.037, .0128, 0]], curve([[.053, .014, 0], [.048, .0195, 0], [.041, .0245, 0], [.0345, .0245, 0], [.0335, .0185, 0], [.0365, .0135, 0]], 18)))
    R = [[.027, .0138], [.019, .0139], [.01, .0137], [.001, .0135], [-.008, .0126], [-.015, .0115]]; add(d, sail("crestBack", "body", "@sail", [[*p, 0] for p in R], comb(R, [.0015, .0085, .0118, .0115, .0085, .0015], 26)))
    T = shape(d, "tail")["pts"]; R = [[p[0], p[1] + p[3] * .9] for p in T[1:9]]
    for s in range(2): q = R[:5] if s == 0 else R[4:]; add(d, sail(f"crestTail{s}", ("caud1", "caud2")[s], "@sail", [[*p, 0] for p in q], comb(q, ([.0015, .0065, .0088, .009, .0082] if s == 0 else [.0082, .006, .0032, .001]), 20)))
    for i in range(7): x = .022 - .0055 * i; add(d, {"id": f"ray{i}", "type": "horn", "color": "@ray", "sides": 4, "pts": [[x, .0125, 0, .0006], [x - .0012, .0125 + .0105 * math.sin(math.pi * (i + 1) / 8.4) + .001, 0, .0004]]})
    for i in range(12): x = .04 - .0046 * i; paints(d, f"blu{i}", "ell", "@stripe", .0001, bone="nape" if x > .032 else "chest" if x > .014 else "body", c=[x, .0098 + .0016 * (i % 3 - 1), .0042], r=[.0006, .0005, .0015], mirror=True)


@look("others/agama", "horned lizard", "the horned TOAD of the North American deserts, 11 cm: FLAT AND ROUND as a coin purse, a CROWN OF HORNS behind the head, a fringe of thorns along the flank, a stub of a tail; it eats ants by the hundred, and when a coyote takes it in its mouth it squirts BLOOD FROM ITS EYES. The Navajo greet it as grandfather", .95, {"male": False, "female": False}, head="#b8926a", nape="#7a5a3e", throat="#e4d8be", crest="#b89a70", back="#b49468", belly="#ece2cc", limb="#b09068", toe="#a4845e", claw="#3a2e22", tailPale="#b49468", tailOrange="#b49468", tailDark="#8a6a48", spot="#5a4230", flank="#e0cca4", lip="#d8c4a0", eye="#6a4a2a", horn="#d8b890", blot="#54402e")
def horned_lizard(d):
    drop(d, "^spot", "^flank", "^crest$"); squeeze(d, .8, 1.75, only="^trunk|^pelvis|^tailRoot|^shoulders"); squeeze(d, .92, 1.15, only="^headM|^jowl|^neck$"); drop(d, "tail"); add(d, {"id": "stub", "type": "tube", "bone": "caud1", "k": .002, "color": "@back", "pts": [[-.03, .013, 0, .0058, .7], [-.038, .0105, 0, .0038, .8], [-.046, .007, 0, .0022], [-.054, .0038, 0, .0007]]}); H = lambda id, bone, pts: add(d, horned(id, pts, "@horn", bone=bone, sides=6)); rng = random.Random(4)
    for i, (z, L, out) in enumerate(((.0024, .0085, .25), (.0055, .0095, .55), (.0082, .0068, 1.0), (.0092, .0046, 1.5))): H(f"horn{i}", "head", [[.05 + .003 * (i > 1) + .003 * (i > 2), .0285 - .0012 * i, z, .0017], [.0475 + .003 * (i > 1) + .003 * (i > 2) - L * .35, .0305 - .0014 * i, z + L * .25 * out, .0011], [.05 - L + .003 * (i > 2), .032 - .0016 * i, z + L * .5 * out, 0]])
    for i in range(13): x = .03 - .0043 * i; z = .0165 * math.sqrt(max(.1, 1 - ((x - .003) / .038) ** 2)); H(f"fringe{i}", "chest" if x > .014 else "body", [[x, .0142, z * .95, .0011], [x - .001, .0145, z + .0032, 0]])
    for i in range(30): x = rng.uniform(-.028, .03); z = rng.uniform(.002, .012); H(f"thorn{i}", "chest" if x > .014 else "body", [[x, .0155 + .0078 * math.sqrt(max(0, 1 - (z / .017) ** 2)) * (1 - ((x - .003) / .05) ** 2) - .0006, z, .001], [x - .0012, .0185 + .0078 * math.sqrt(max(0, 1 - (z / .017) ** 2)) * (1 - ((x - .003) / .05) ** 2) - .0006, z + .0005, 0]])
    for i, x in enumerate((.021, .008, -.006, -.019)): paints(d, f"blot{i}", "ell", "@blot", .001, bone="chest" if x > .014 else "body", c=[x, .023, .0062], r=[.0042, .005, .0034], mirror=True); paints(d, f"blotR{i}", "ell", "@flank", .0008, bone="chest" if x > .014 else "body", c=[x - .005, .022, .0062], r=[.0011, .005, .0036], mirror=True)


@look("others/earthworm", "worm lizard", "Bipes, the mole lizard of Baja California, 20 cm: a PINK RINGED WORM with a blunt digging head and, just behind it, TWO STOUT LITTLE HANDS of five claws and no hind legs at all. Its kin the amphisbaenas have none; the ancients took the blunt tail for a second head and told of a snake that goes either way", 1.35, body="#e8a898", front="#eeb4a4", ring="#c8867a", clit="#e8a898", claw="#f4e4d8", eye="#3a2826")
def worm_lizard(d):
    P = shape(d, "body")["pts"]
    for i, p in enumerate(P): p[3] = .0036 * (.88 if i < 1 else .9 if i > len(P) - 2 else 1)
    h, n = P[0], P[4]; u = [P[0][j] - P[2][j] for j in range(3)]; m = math.hypot(*u); u = [v / m for v in u]; w = [-u[2], 0, u[0]]; at = lambda o, f, y, z: [o[j] + u[j] * f + (y if j == 1 else 0) + w[j] * z for j in range(3)]; yaw = -math.degrees(math.atan2(u[2], u[0]))
    add(d, {"id": "head", "type": "ell", "c": at(h, .0005, 0, 0), "r": [.0055, .003, .0032], "rot": [0, yaw, 0], "k": .0015, "color": "@front"})
    for z in (-1, 1):
        add(d, {"id": f"eye{z}", "type": "ell", "c": at(h, .0022, .0015, z * .0023), "r": [.0005, .0005, .0005], "k": .0001, "color": "@eye"}); add(d, {"id": f"arm{z}", "type": "tube", "k": .0008, "color": "@front", "pts": [at(n, 0, -.0008, z * .0028) + [.0013], at(n, .0012, -.0016, z * .0055) + [.0012], at(n, .0034, -.0026, z * .0068) + [.0012]]})
        for j in range(5): a = math.radians(-50 + 25 * j); add(d, {"id": f"claw{z}_{j}", "type": "horn", "color": "@claw", "sides": 4, "pts": [at(n, .0038 + .0006 * math.cos(a), -.0028, z * (.0069 + .0011 * math.sin(a))) + [.0005], at(n, .0038 + .0032 * math.cos(a), -.0031, z * (.0069 + .003 * math.sin(a))) + [0]]})


# ---- snakes (the base 1.2 m) ------------------------------------------------------------------------------------------
NO = {"bars": False, "collar": False}


@look("others/snake", "milk snake", "of America from Canada to Ecuador, 80 cm, harmless, in the RED, BLACK AND WHITE rings of a coral snake, whose dress keeps hawks away; it was said to milk the cows in the barn, where it hunted the mice", .68, {**NO, "girth": .85, "rings": True}, body="#c0321e", head="#1a1412", belly="#e6dccc", fill="#c0321e", mark="#161210", band="#efe8d8", plate="#1a1412", mouth="#2a1a16", tongue="#6a1c1c", eye="#2a1a14")
def milk_snake(d): pass


@look("others/snake", "king snake", "the California king snake, 1.1 m: BLACK AND WHITE IN BROAD BANDS, glossy, the king because it eats other snakes, rattlesnakes too, whose poison does nothing to it", .92, {**NO, "girth": .98, "rings": True}, body="#17140f", head="#17140f", belly="#ded4be", fill="#17140f", mark="#17140f", band="#f2ead4", plate="#17140f", mouth="#1a1612", tongue="#2a1a1a", eye="#3a2a1c")
def king_snake(d): paints(d, "nose", "ell", "@band", .0005, bone="head", c=[.772, .024, 0], r=[.008, .009, .014])


@look("others/snake", "boomslang", "the tree snake of Africa, 1.4 m, slim and GRASS GREEN, a short egg of a head with the LARGEST EYE of any snake; shy, fanged far back in the jaw, and deadly: the scholar Karl Schmidt, bitten in 1957, noted his own symptoms to the last", 1.2, {**NO, "girth": .78}, body="#5cb02c", head="#66b834", belly="#bcd468", plate="#4a9426", mouth="#1e2a12", tongue="#1c1c1c", eye="#a8c02a", fill="#5cb02c", mark="#223a10")
def boomslang(d):
    grow(d, "skull", .84, 1.28, .92); grow(d, "snout", .8, 1.15, .95); grow(d, "jaw", .84, 1.05, .9); grow(d, "brow", .9, 1, .9); e = d["sculpt"]["eyes"]; e["at"] = [.752, .0268, .0142]; e["r"] = .0058; rng = random.Random(2)
    for i in range(16): x = .7 - .016 * i; paints(d, f"edge{i}", "ell", "@mark", .0004, c=[x, .03, .009], r=[.0012, .006, .006], rot=[0, 0, 35], mirror=True)


@look("others/snake", "taipan", "the coastal taipan of northern Australia, 2 m, and its inland cousin whose bite could kill a hundred men, the strongest poison of any snake: smooth COPPER BROWN, the long coffin-shaped HEAD PALER, creamy at the jaw, the eye orange-red; fast, nervous, and gone before it is seen", 1.7, {**NO, "girth": .84}, body="#8a5a34", head="#c49a68", belly="#ecdcb4", plate="#b48a5a", mouth="#3a2418", tongue="#3a1a1a", eye="#c8501e", fill="#8a5a34")
def taipan(d): grow(d, "skull", 1.16, 1.1, .9); grow(d, "jaw", 1.14, 1.05, .88); move(d, "snout", .004, 0, 0)


@look("others/snake", "sea krait", "the banded SEA SNAKE of coral shores from Bengal to Fiji, 1.1 m: BLUE-GREY RINGED WITH BLACK, a yellow lip, the tail flattened into a PADDLE; it hunts eels in the reef and comes ashore to sleep, to lay and to drink, ten times as poisonous as a cobra and so gentle that children carry it about", .92, {**NO, "girth": .9, "rings": True}, body="#8fa8bc", head="#1c2024", belly="#e8e4cc", fill="#8fa8bc", mark="#16181c", band="#16181c", plate="#1c2024", mouth="#e0c84a", tongue="#2a2a2a", eye="#16181c", lip="#ecd252")
def sea_krait(d):
    paints(d, "lipY", "ell", "@lip", .0006, bone="head", c=[.772, .021, 0], r=[.012, .0055, .016]); paints(d, "browY", "tube", "@lip", .0005, bone="head", mirror=True, pts=[[.772, .029, .004, .002], [.756, .032, .0095, .002], [.738, .031, .0135, .002]])
    for i, (at, h) in enumerate((("$seg7", .009), ("$seg7.mid", .0135), ("$seg7.end", .0125))): add(d, {"id": f"paddle{i}", "type": "ell", "bone": "seg7", "k": .006, "color": ("@body", "@mark", "@body")[i], "c": [at, 0, .006, 0], "r": [.024, h, .0036]})


@look("others/slowworm", "blind snake", "the flowerpot snake, 17 cm, thin as a bootlace and GLOSSY BROWN-BLACK, head and tail alike, the eyes TWO SPECKS UNDER THE SCALES; it lives in ant nests and eats the brood. All of them are daughters without fathers, and in the earth of potted plants they have travelled to every warm country on earth", .48, {"stripe": False, "flank": False, "blue": False}, body="#3a2c28", head="#42322c", belly="#6a5650", chin="#8a746c", mark="#3a2c28", side="#3a2c28", mouth="#1e1614", tongue="#d8c8c0", eye="#14100e")
def blind_snake(d): squeeze(d, .6, .6, only="^trunk$"); squeeze(d, .62, .62, only="^skull|^snout|^jaw|^chin"); drop(d, "^tongue", "^fork"); e = d["sculpt"]["eyes"]; e["at"] = [.1785, .0052, .0027]; e["from"] = [.1775, .0048, 0]; e["r"] = .0004


# ---- turtles (the base 28 cm) -----------------------------------------------------------------------------------------
SCUTES = ("^vert", "^cost", "^cs\\d", "^ms", "^mst", "^serr", "^vside", "^marg", "^stripe", "^throatStripe", "^chinStripe", "^ear$", "^hook")


def necked(d, dx, dy, r=None, bow=0):
    """the head set dx, dy further out on a longer neck"""
    for s in shapes(d):
        if s.get("bone") == "head": map_shape(s, lambda p: [p[0] + dx, p[1] + dy, p[2]])
    for k in ("at", "from"): e = d["sculpt"]["eyes"]; e[k] = [e[k][0] + dx, e[k][1] + dy, e[k][2]]
    s = shape(d, "neck"); a, b = s["pts"][0], s["pts"][-1]; r = r or b[3]; s["pts"] = [[*p, q] for p, q in zip(curve([a[:3], [a[0] + (b[0] + dx - a[0]) * .5, (a[1] + b[1] + dy) / 2 + bow, 0], [b[0] + dx, b[1] + dy, 0]], 8), [a[3] + (r - a[3]) * min(1, i / 3) for i in range(9)])]


@look("others/turtle", "softshell turtle", "a turtle WITHOUT SCUTES, 45 cm, of muddy rivers on three continents: the shell a FLAT LEATHER PANCAKE, soft at the rim, a long neck and a SNORKEL of a nose by which it breathes without showing itself; it lies buried in the sand, bites like a trap, and runs faster than any other. In China it is soup and medicine, raised by the million", 1.5, shell="#6e6a4c", seam="#55523a", streak="#8a8560", shell2="#6e6a4c", plastron="#e8e0cc", skin="#666447", chin="#c8c2a0", yellow="#c8b868", red="#666447", beak="#4e4c38", claw="#2a2618", eye="#d8b84a", dot="#3a3826")
def softshell(d):
    drop(d, *SCUTES); over(d, "dome", c=[0, .034, 0], r=[.125, .046, .1], k=.02); add(d, {"id": "brim", "type": "ell", "c": [-.006, .034, 0], "r": [.158, .0115, .127], "k": .02, "color": "@shell"}); necked(d, .075, .012, .0145, .004); h = shape(d, "snout")["c"]; rng = random.Random(5)
    add(d, {"id": "snorkel", "type": "tube", "bone": "head", "k": .004, "color": "@skin", "pts": [[h[0] + .006, h[1] + .003, 0, .0062], [h[0] + .022, h[1] + .004, 0, .0042], [h[0] + .032, h[1] + .004, 0, .004]]}); paints(d, "snorkelEnd", "sphere", "@dot", .0006, bone="head", c=[h[0] + .0375, h[1] + .004, 0], r=.0028); grow(d, "head", 1.05, .82, .86)
    for i in range(26): x, z = rng.uniform(-.12, .11), rng.uniform(.01, .1); paints(d, f"dot{i}", "ell", "@dot", .0015, c=[x, .06, z], r=[.0045, .05, .0045], mirror=True)


@look("others/turtle", "snake-necked turtle", "one of the SIDE-NECKED turtles of the southern lands, from Australia, 25 cm of shell and nearly as much of NECK, like a snake put through a turtle; it cannot draw it in but folds it SIDEWAYS under the rim, and strikes with it at fish. When seized it lets off a stink that carries ten paces", 1.0, shell="#4e3e2c", seam="#2a2016", streak="#5e4c36", shell2="#584632", plastron="#e6d6a8", skin="#58584a", chin="#d8d2b4", yellow="#58584a", red="#4a4a3e", beak="#4a4838", claw="#2a2618", eye="#e0c04a")
def snake_necked(d): drop(d, "^stripe", "^throatStripe", "^chinStripe", "^mst", "^vert\\ds$", "^cost\\ds$", "^hook"); squeeze(d, .82, 1.0, only="^dome$|^vert|^cost|^vside|^cs\\d|^ms"); necked(d, .15, .03, .0135, .016); grow(d, "head", 1.15, .72, 1.1); grow(d, "jaw", 1.1, .9, 1.1)


@look("others/turtle", "Odontochelys", "the turtle HALF MADE, 40 cm, from the coast of southern China 220 million years ago: a full plate of armour beneath and NO SHELL ABOVE, only ribs grown broad under the skin; a long tail, and TEETH in the jaws. It showed that the turtle's shell began at the belly", 1.35, shell="#6a5c3e", seam="#4a3e28", streak="#7c6c4a", shell2="#6a5c3e", plastron="#d8c894", skin="#6e6040", chin="#b8a878", yellow="#b0a070", red="#6e6040", beak="#5a4e34", claw="#2a2618", eye="#c8a04a", tooth="#ece4cc")
def odontochelys(d):
    drop(d, *SCUTES); over(d, "dome", c=[0, .045, 0], r=[.125, .034, .07], k=.014); tint(d, skin="^dome$"); squeeze(d, 1, .78, only="^plastronRim$"); necked(d, .03, .002, .0165); grow(d, "head", 1.25, .8, .95); over(d, "tail", a=[-.105, .045, 0], b=[-.29, .012, 0], ra=.021, rb=.003)
    for i in range(8): x = .085 - .025 * i; w = .07 * math.sqrt(1 - (x / .125) ** 2); add(d, {"id": f"rib{i}", "type": "tube", "mirror": True, "k": .008, "color": "@streak", "pts": [[x, .0755 - .02 * (x / .125) ** 2, .008, .0052], [x - .004, .067 - .02 * (x / .125) ** 2, w * .62, .0052], [x - .009, .05, w * .95, .004]]})
    h = shape(d, "beak")["c"]
    for i in range(5): add(d, horned(f"tooth{i}", [[h[0] + .008 - .005 * i, h[1] + .003, .0045 + .0013 * i, .0011], [h[0] + .008 - .005 * i, h[1] - .0035, .005 + .0013 * i, 0]], "@tooth", sides=4))


@look("others/snapping-turtle", "Proganochelys", "the first turtle with a WHOLE SHELL, 1 m, of the swamps of Swabia 210 million years ago: it could not draw in head or legs, and so wore SPIKES ON ITS NECK and carried a TAIL LIKE A MACE", 1.9, shell="#5e4e32", seam="#33291a", streak="#74613e", shell2="#6e5c3a", plastron="#c8b888", skin="#6e6446", chin="#a8987a", yellow="#6a5e46", red="#6a5e46", beak="#3a3222", claw="#1e1a12", eye="#c8a040", horn="#cbb98a")
def proganochelys(d):
    grow(d, "dome", 1.0, 1.12, 1.04); drop(d, "^tailSaw", "^barbel", "^hook"); s = shape(d, "tail"); P = s["pts"]; n = len(P); s["pts"] = [[*p[:3], p[3] * (1 + .25 * i / n)] for i, p in enumerate(P)]; e = s["pts"][-1]; q = s["pts"][-3]
    add(d, {"id": "mace", "type": "ell", "bone": "tail", "c": q[:3], "r": [.045, .021, .024], "k": .012, "color": "@shell2"})
    for i in range(3):
        for j, (y, z) in enumerate(((.016, .008), (.002, .021))): x = q[0] + .03 - .028 * i; add(d, horned(f"maceS{i}{j}", [[x, q[1] + y, z, .009], [x - .008, q[1] + y * 2.1 + .004, z * 1.9, 0]], "@horn", bone="tail", sides=6))
    for i in range(4): x = .225 + .024 * i; add(d, horned(f"neckS{i}", [[x, .108 + .004 * i, .014 + .004 * (i % 2), .008], [x - .012, .134 + .004 * i, .024 + .008 * (i % 2), 0]], "@horn", bone="neck", sides=6))
    for i in range(10): a = math.radians(38 + 14 * i); add(d, horned(f"rimS{i}", [[.186 * math.cos(a), .046, .138 * math.sin(a), .012], [.212 * math.cos(a) - .006, .05, .162 * math.sin(a), 0]], "@shell2", bone="body", sides=6))


@look("others/turtle", "Henodus", "a PLACODONT, no turtle but dressed as one, 1 m, from a brackish lagoon at Tübingen 230 million years ago: a shell BROADER THAN LONG of hundreds of little plates, and a SQUARE SHOVEL of a mouth, edged with baleen like a whale's, for raking and straining the mud", 3.3, shell="#5a5f4c", seam="#3a3e30", streak="#70765e", shell2="#656a55", plastron="#cfc8a4", skin="#5e6250", chin="#a4a484", yellow="#8a8a6a", red="#5e6250", beak="#4a4c3c", claw="#2a2618", eye="#b89a4a")
def henodus(d):
    drop(d, *SCUTES); over(d, "dome", c=[0, .034, 0], r=[.118, .05, .14], k=.02); add(d, {"id": "slab", "type": "box", "c": [-.002, .036, 0], "r": [.1, .012, .125], "k": .03, "color": "@shell"}); rng = random.Random(6); squeeze(d, 1, 1.22, only="^plastronRim$")
    for i in range(9):
        for j in range(6): x, z = .096 - .024 * i, .012 + .023 * j; q = 1 - (x / .118) ** 2 - (z / .14) ** 2; (add(d, {"id": f"tile{i}_{j}", "type": "ell", "c": [x + .006 * (j % 2), .0335 + .05 * math.sqrt(q), z], "r": [.0105, .0032, .0105], "k": .002, "color": ("@shell2", "@streak")[(i + j) % 2], "mirror": True}) if q > .06 else None)
    squeeze(d, 1, 1.22, only="^legF$|^legH$|^footF$|^footH$|^claw"); h = shape(d, "snout")["c"]; over(d, "snout", r=[.012, .0105, .019], c=[h[0] - .002, h[1] - .001, 0]); add(d, {"id": "shovel", "type": "box", "bone": "head", "c": [h[0] + .006, h[1] - .005, 0], "r": [.006, .0035, .021], "k": .004, "color": "@beak"}); grow(d, "beak", .6, 1, 1.8)


# ---- of the Triassic, on their nearest living shape --------------------------------------------------------------------
@look("others/gharial", "phytosaur", "Smilosuchus and its kin, 5.5 m, of every river of the late Triassic, 220 million years ago: a crocodile to the eye and no kin of it, for its NOSTRILS STAND ON A KNOLL BEFORE THE EYES, not at the snout's tip, and the long jaw is deep and hooked; armoured back, and bite marks that show it took the first dinosaurs", 1.45, {"ghara": False}, back="#56503a", head="#5c5640", chin="#c8b88a", belly="#cabb8e", limb="#504a36", ghara="#5c5640", jaw="#9a8c66", band="#2e2a1e", scute="#3e3a2a", keel="#332f22", tooth="#e6dcc0")
def phytosaur(d):
    drop(d, "^naris", "^rosette"); s = shape(d, "snout"); s["pts"] = [[*p[:3], p[3] * 1.35, *p[4:]] for p in s["pts"]]; s = shape(d, "mandible"); s["pts"] = [[*p[:3], p[3] * 1.3, *p[4:]] for p in s["pts"]]; e = shape(d, "snout")["pts"][-1]
    add(d, {"id": "knoll", "type": "ell", "bone": "head", "c": [1.015, .292, 0], "r": [.085, .05, .04], "k": .03, "color": "@head"}); add(d, {"id": "nostrilK", "type": "ell", "op": "sub", "bone": "head", "c": [1.025, .342, .014], "r": [.024, .012, .009], "k": .004, "color": "@mouth", "mirror": True})
    add(d, {"id": "hookSnout", "type": "ell", "bone": "head", "c": [e[0] + .0, e[1] - .018, 0], "r": [.05, .05, .042], "k": .025, "color": "@head"}); [grow(d, i, 1.0, 1.35, 1.25) for i in ids(d, "^sc\\d")]
    for z in (-1, 1): add(d, {"id": f"fangT{z}", "type": "horn", "bone": "head", "color": "@tooth", "sides": 7, "pts": [[e[0] + .01, e[1] - .035, z * .026, .012], [e[0] + .012, e[1] - .08, z * .03, .008], [e[0] + .0, e[1] - .115, z * .03, 0]]})


@look("others/tuatara", "rhynchosaur", "Hyperodapedon, 1.3 m, the sheep of the middle Triassic, 230 million years ago, so many in places that half of all bones are theirs: a barrel of a body and a SKULL BROADER THAN LONG, a triangle seen from above, running to a HOOKED PARROT'S BEAK of bone; it dug roots and sliced them between rows of teeth", 2.5, {"male": False, "female": False}, back="#8a6a46", head="#94704a", chin="#b89a70", belly="#c4aa80", limb="#80623f", crest="#8a6a46", crestTip="#8a6a46", speck="#6a4e32", dark="#5e462c", claw="#2e261c", eye="#c88a2a", beak="#d8c8a0")
def rhynchosaur(d):
    drop(d, "^cr[NCBT]"); squeeze(d, 1.2, 1.25, only="^trunk|^pelvis|^shoulders|^fold|^neck$|^tailRoot"); grow(d, "jowl", 1.15, 1.2, 1.5); move(d, "jowl", -.006, -.002, .013); grow(d, "headM", 1, 1.02, 1.3); drop(d, "^beak$"); s = shape(d, "tail"); o = s["pts"][0]; s["pts"] = [[o[0] + (p[0] - o[0]) * .8, p[1], p[2], p[3] * 1.1, *p[4:]] for p in s["pts"]]
    add(d, horned("beakU", [[.192, .058, 0, .0105], [.203, .054, 0, .0072], [.209, .045, 0, .0042], [.2085, .037, 0, 0]], "@beak", mirror=False)); add(d, horned("beakL", [[.182, .037, .0045, .0055], [.194, .036, .0035, .0042], [.202, .04, .002, 0]], "@beak"))


@look("others/tuatara", "Placodus", "2 m, a barrel-bodied reptile of the Muschelkalk shores of Germany, 240 million years ago: THREE PAIRS OF TEETH STANDING STRAIGHT OUT of the front of the jaw like a shovel, to prise shellfish off the rocks, and in the palate black bean-shaped grindstones to crack them; a row of knobs down the back, short paddling feet, heavy bones to keep it on the bottom", 3.9, {"male": False, "female": False}, back="#5c665e", head="#66706a", chin="#b8b89a", belly="#c2bfa0", limb="#566058", crest="#48524c", crestTip="#48524c", speck="#7c867a", dark="#48524c", claw="#26282a", eye="#a89a5a", tooth="#e8e0c8")
def placodus(d):
    drop(d, "^cr[NCBT]", "^beak$", "^claw"); squeeze(d, 1.12, 1.22, only="^trunk|^pelvis|^shoulders|^neck$"); grow(d, "headM", 1, .95, .95); s = shape(d, "tail"); s["pts"] = [[p[0] * 1.05, *p[1:4], 1.5] for p in s["pts"]]
    for i in ("palm", "sole"): grow(d, i, 1.45, .8, 1.5)
    for i, (z, a) in enumerate(((.0025, 0), (.0065, 7), (.0098, 16))): add(d, horned(f"prise{i}", [[.2, .051, z * .9, .0024], [.212, .0485, z, .0026], [.2215, .0455, z * 1.06, .0012]], "@tooth", sides=6)); add(d, horned(f"priseL{i}", [[.194, .041, z * .85, .0022], [.206, .0415, z * .9, .0022], [.2135, .043, z * .95, .001]], "@tooth", sides=6)) if i < 2 else None
    for i in range(13): x = .1 - .0145 * i; add(d, {"id": f"knob{i}", "type": "ell", "bone": "chest" if x > .062 else "body" if x > -.078 else "caud1", "c": [x, .0845 - .9 * (x - .005) ** 2, 0], "r": [.0062, .0055, .0042], "k": .003, "color": "@crest"})


if __name__ == "__main__":
    for n in sys.argv[1:] or looks.LOOKS: looks.write(n)
