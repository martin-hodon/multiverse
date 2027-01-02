# primates.py (2027-01-01) -- lemurs, monkeys, gibbons and the bonobo: rows on the nearest of their kin, the patas on legs of its own
from l6lib import *


# ---- Madagascar ------------------------------------------------------------------------------------------------------
@look("mammals/sifaka", "indri", "the largest lemur living, 70 cm and hardly a STUMP OF A TAIL: black with white patches on loins and arms, round tufted ears, green eyes; pairs of it sing across the rain forest at dawn, a wailing song that carries two kilometres", "africa", 1.22, body="#1c1a19", belly="#8a8278", head="#1c1a19", cap="#1c1a19", inner="#1f1d1c", face="#2a2624", muzzle="#38322e", ear="#141211", earIn="#2a2624", leg="#1c1a19", tail="#e6e0d2", eye="#a8b040", white="#ece6d8")
def indri(d):
    drop(d, "^tail[1-5]$"); over(d, "tail", pts=[[-.085, .262, 0, .03], [-.108, .245, 0, .024], [-.125, .228, 0, .012]])
    over(d, "ear", r=[.016, .026, .013], c=[.018, .655, .056], hair=1.0); snout(d, 1.18, 1, 1)
    paints(d, "loinW", "ell", "@white", .03, c=[-.09, .33, 0], r=[.05, .08, .07], rot=[0, 0, 12]); paints(d, "napeW", "ell", "@white", .015, bone="neck", c=[-.01, .565, 0], r=[.03, .035, .04]); paints(d, "armW", "tube", "@white", .012, bone="armL", pts=[[.035, .45, .11, .03], [.08, .43, .11, .024]], mirror=True); paints(d, "thighW", "ell", "@white", .025, bone="legHLu", c=[-.06, .2, .1], r=[.045, .07, .03], mirror=True)


@look("mammals/sifaka", "woolly lemur", "the avahi of Madagascar's eastern forest, 30 cm, the only one of its tall clinging kin that wakes by night: a ball of grey-brown WOOL with an owl's round face, a pale brow, a long rust-red tail and white at the back of the thighs; pairs sleep embraced", "africa", .56, body="#7e6a54", belly="#b8a88e", head="#77644e", cap="#77644e", inner="#84705a", face="#8c745a", muzzle="#5a4636", ear="#6a5844", earIn="#8a7660", leg="#7e6a54", foot="#4a3a2e", hand="#4a3a2e", tail="#9a5430", eye="#c8702a", white="#e8dfcc")
def woolly_lemur(d):
    for i in ("haunch", "waist", "chest", "back", "shoulder", "cranium", "cheek"): over(d, i, hair=1.0, lumps={"amp": .004, "size": .035})
    for i in ("haunch", "waist", "chest"): grow(d, i, 1.05, 1.02, 1.12)
    over(d, "ear", r=[.01, .013, .006]); grow(d, "cranium", 1.02, 1.08, 1.12); grow(d, "cheek", 1.1, 1.1, 1.3); snout(d, .72, .9, .9); d["sculpt"]["eyes"]["r"] *= 1.35
    paints(d, "browW", "ell", "@white", .005, bone="head", c=[.076, .657, .018], r=[.014, .006, .014], rot=[20, 0, 20], mirror=True); paints(d, "thighW", "ell", "@white", .02, bone="legHLu", c=[-.09, .17, .05], r=[.03, .07, .04], mirror=True)


@look("mammals/galago", "sportive lemur", "the sportive lemur or lepilemur of Madagascar, 26 cm: clings upright to a trunk by day at the mouth of its hole, and boxes with its fists if one comes near, whence the name; grey-brown, round ears, no more food than a few leaves a night", "africa", 1.75, body="#8a7660", belly="#d0c2a8", head="#86725c", cheek="#a8967c", muzzle="#a08c74", pad="#b8a890", chin="#d4c6ac", ear="#8a7262", earIn="#b89c8c", earRib="#8a7262", leg="#a08a70", tail="#7a6450", tuft="#6a5442", eye="#b0702a", stripe="#8a7660")
def sportive_lemur(d):
    drop(d, "^earRib", "^tailEnd$"); ear_fin(d, .8, .58, .8); d["sculpt"]["eyes"]["r"] *= .86; snout(d, 1.25, 1.1, 1.1)
    for i in ("tail1", "tail2", "tail3", "tail4"): grow(d, i, .72)
    for i in ("haunch", "torso", "chest"): grow(d, i, 1.02, 1.05, 1.1)
    grow(d, "thigh", 1.1, 1.05, 1.2)


@look("mammals/galago", "mouse lemur", "the mouse lemur of Madagascar, 12 cm and 60 g, the smallest primate in the world: rufous, white beneath, a white stripe between eyes that fill half its face, a thick tail in which it stores fat for the dry season's sleep", "africa", .68, body="#9a5e34", belly="#f0e6d2", head="#9c6238", cheek="#c8986a", muzzle="#c09a78", pad="#d8c0a4", chin="#f0e6d2", ear="#b08468", earIn="#d0a890", earRib="#a87a5e", leg="#b87c50", foot="#c8a08a", hand="#c8a08a", tail="#8e5630", tuft="#7a4628", stripe="#f4ecdc", ring="#5a3420", eye="#8a4a1a")
def mouse_lemur(d):
    drop(d, "^earRib"); ear_fin(d, .78, .6, .8); grow(d, "noseStripe", 1.2, 1, 1.1); ends(d, "tail1", 1.2, 1.2); ends(d, "tail2", 1.2, 1.1); ends(d, "tail3", 1.05, .75); ends(d, "tail4", .75, .6); grow(d, "thigh", 1, .95, 1)


# ---- Africa ----------------------------------------------------------------------------------------------------------
@look("mammals/chimpanzee", "bonobo", "the bonobo of the forest south of the Congo river, which the chimpanzee never crossed: lighter and more slender, a smaller round head with the hair PARTED in the middle and standing out at the cheeks, a black face from birth with red lips; it lives under its females' rule and settles quarrels with love, not war", "africa", .95, body="#171514", face="#2c2523", chest="#332a26", lip="#3c302c", nose="#241e1c", mask="#2c2523", mouthC="#b0706a", earC="#332a27", earIn="#3e3430", tuft="#171514", skin="#2a2422", lid="#2a2320", pad="#2c2624")
def bonobo(d):
    head_scale(d, .94); grow(d, "chest", 1, .95, .92); grow(d, "shoulders", 1, .95, .92); grow(d, "belly", 1, .92, .9); ear_fin(d, .8, .75, .72); grow(d, "brow", .75); grow(d, "browC", .8); grow(d, "chinTuft", .6)
    for i in ("arm", "forearm", "shank", "thigh"): grow(d, i, .92)
    paints(d, "lipsP", "tube", "@mouthC", .0025, bone="head", pts=[[.552, .643, 0, .0062], [.543, .643, .02, .0062], [.522, .641, .033, .005], [.506, .639, .037, .003]], mirror=True)
    o = shape(d, "crown")["c"]; drop(d, "crown")
    for sd in ("L",): add(d, {"id": "part" + sd, "type": "ell", "bone": "head", "c": [o[0] + .005, o[1] - .006, .034], "r": [.068, .03, .036], "rot": [-24, 0, 0], "k": .007, "color": "@body", "pat": "shag", "mirror": True})
    for i in range(6): a = -50 + 24 * i; y = .722 + .05 * math.sin(math.radians(a)); add(d, horned(f"tress{i}", [[.395, y, .062, .016], [.38, y - .006, .1, .012], [.362, y - .03, .122, 0]], "@body", sides=5))


@sp("mammals/patas-monkey", "mammals/guenon", "africa nile")
def patas_monkey():
    d = base("mammals/guenon"); d["shy"] = 12; lift(d, .13, .11)
    P = d["tail"]["path"]; d["tail"]["path"] = [[x, y + .11] for x, y in P]
    # a greyhound among monkeys: a deep narrow chest, a drawn-up belly, limbs as long as a dog's
    grow(d, "chest", 1.02, 1.08, .92); grow(d, "belly", 1, .8, .85); grow(d, "loin", 1.05, .95, .9); grow(d, "delt", 1, 1.15, .85); drop(d, "^browBand$"); snout(d, 1.16, 1, 1)
    add(d, paint("browB", [.3, .623, 0], [.016, .007, .034], "@black", .004, "head")); add(d, {"id": "moustache", "type": "ell", "bone": "head", "c": [.322, .5695, .012], "r": [.011, .006, .012], "rot": [0, -35, 0], "k": .004, "color": "@white", "hair": 1.0, "mirror": True})
    add(d, {"id": "whisk2", "type": "ell", "bone": "head", "c": [.272, .585, .03], "r": [.02, .03, .012], "k": .01, "color": "@white", "hair": 1.0, "mirror": True})
    for i in ("arm", "thigh"): shape(d, i)["bands"] = [[.3 if i == "arm" else .42, 1, "@white"]]
    add(d, paint("underW", [0, .46, 0], [.16, .035, .07], "@white", .02))
    recolor(d, body="#b2592c", belly="#f2ead8", brow="#1a1614", face="#8a7a70", hand="#e0d6c4", tail="#b06236", tip="#dcc8a4", leg="#f0e8d8", foot="#e0d6c4", ear="#4a3a34", earIn="#6a5850", black="#1a1614", white="#f2ead8", eye="#6a4424")
    d["coats"] = [{"name": "male"}, {"name": "female, paler", "scale": .76, "body": "#b87a4e", "tail": "#b88660"}]
    d["_about"] = ("THE PATAS MONKEY, Erythrocebus patas (2027-01-01, " + BY + "): the HUSSAR, the fastest of all monkeys, 55 km an hour over the dry savanna from Senegal to Ethiopia; 75 cm in the body, from the guenon's sculpt on LONG GREYHOUND'S LIMBS -- brick red above, white below and on legs and arms, a white moustache under a dark brow. The one male of a band plays the decoy and runs "
                   "the wrong way while the females lie flat in the grass. In the paintings of Egypt and of Akrotiri on Thera: trade brought it north. Coats: male, female.")
    return resized(d, 1.25)


@look("mammals/guenon", "Allen's swamp monkey", "Allenopithecus of the flooded forests of the Congo, 45 cm: a thickset grey-green guenon with a shorter tail, a broad ruff from the cheeks to the ears and WEBBED fingers; it dives from the branches to get away from an eagle, and fishes with its hands", "africa", .96, body="#6a6a50", belly="#d8d0bc", white="#b8ae94", brow="#6a6a50", face="#8a6e5e", ear="#6a5248", earIn="#8a6e60", hand="#5a4c40", tail="#64634c", tip="#4a4838", leg="#68674e", eye="#8a5a2a")
def swamp_monkey(d):
    drop(d, "^browBand$"); grow(d, "chest", 1, 1.1, 1.2); grow(d, "loin", 1, 1.15, 1.2); grow(d, "rump", 1, 1.1, 1.15); ends(d, "arm", 1.25, 1.2); ends(d, "thigh", 1.25, 1.2); ends(d, "tail", 1.3, 1.6); s = shape(d, "tail"); s["pts"] = s["pts"][:27]; s.pop("bands", None); s["pts"][-1][3] = .004; grow(d, "neck", 1, 1.15, 1.25)
    add(d, {"id": "ruffW", "type": "ell", "bone": "head", "c": [.262, .448, .034], "r": [.018, .034, .014], "rot": [0, 20, 20], "k": .01, "color": "@white", "pat": "agouti", "hair": 1.0, "mirror": True})


# ---- America ---------------------------------------------------------------------------------------------------------
@look("mammals/capuchin", "saki", "the white-faced saki of Guiana and the lower Amazon, 38 cm, the male: a long-haired black monkey with a flat WHITE MASK split by a black nose, and a tail bushy as a fox's that holds nothing; it lives in pairs and leaps ten metres at need", "southamerica", .95, body="#191715", belly="#2a2420", cream="#191715", cap="#191715", face="#efe6d2", ear="#1e1a18", hand="#141210", tail="#191715", leg="#191715", foot="#141210", mask="#f2ead8", noseB="#171413", nostril="#0a0808", eye="#6a4220")
def saki(d):
    for i in ("chest", "shoulder", "loin", "rump", "neck", "cranium", "cap", "capBack", "cheekFur", "jaw"): over(d, i, hair=1.0)
    for i in ("chest", "loin", "rump"): grow(d, i, 1.03, 1.1, 1.14)
    for i in ("arm", "thigh"): ends(d, i, 1.35, 1.25); shape(d, i)["hair"] = .9
    drop(d, "^ear$"); paints(d, "maskW", "ell", "@mask", .003, bone="head", c=[.278, .426, 0], r=[.03, .038, .036]); paints(d, "noseBar", "ell", "@noseB", .003, bone="head", c=[.294, .416, 0], r=[.02, .028, .0095])
    add(d, {"id": "hood", "type": "ell", "bone": "head", "c": [.246, .468, 0], "r": [.034, .02, .044], "rot": [0, 0, 14], "k": .012, "color": "@cap", "hair": 1.0})
    s = shape(d, "tail"); P = s["pts"]; n = int(len(P) * .72); s["pts"] = [[*p[:3], .013 + .02 * math.sin(math.pi * min(1, .12 + i / n * .86))] for i, p in enumerate(P[:n])]; s.pop("bands", None); s.update(hair=1.0, pat="agouti", bones=s["bones"][:4])


@look("mammals/spider-monkey", "woolly monkey", "Humboldt's woolly monkey of the upper Amazon, 50 cm and a tail of 70: grey-brown and deep-furred, heavy in the limbs, a ROUND DARK HEAD and a paunch, whence the Portuguese call it barrigudo, big-belly; the tail is a fifth hand", "southamerica", .98, body="#8a7a68", belly="#54463a", crown="#3a302a", limb="#54473c", tail="#6e6052", face="#231d1a", skin="#231d1a", hand="#1e1916", leg="#54473c", foot="#1e1916", eye="#5a3418")
def woolly_monkey(d):
    wool = {"amp": .006, "size": .05}
    for i, f in (("chest", (1, 1.08, 1.18)), ("shoulder", (1.1, 1.25, 1.15)), ("back", (1, 1.25, 1.2)), ("loin", (1, 1.15, 1.18)), ("belly", (1.02, 1.12, 1.14)), ("rump", (1, 1.1, 1.12)), ("neck", (1.1, 1.25, 1.35)), ("cranium", (1.1, 1.15, 1.15))): grow(d, i, *f); over(d, i, hair=.9, lumps=dict(wool))
    drop(d, "^crownTuft$", "^eyeRingL$"); ends(d, "arm", 1.45, 1.4); ends(d, "thigh", 1.3, 1.45); ends(d, "tail", 1.7, 1.3); over(d, "jaw", color="@face"); ear_fin(d, .6, .6, .6); grow(d, "cheek", 1.3, 1.25, 1.3)


# ---- Asia ------------------------------------------------------------------------------------------------------------
@look("mammals/gray-langur", "douc", "the red-shanked douc of Laos and Vietnam, 60 cm, the costumed ape of the old travellers and the brightest of all monkeys: a grey coat, MAROON STOCKINGS from knee to ankle, white sleeves, black gloves, a white tail on a white triangle, a golden face in white whiskers with pale blue lids", "seasia", .95, body="#8c8e90", belly="#a8a8a6", ruff="#f2eee4", white="#f2eee4", brow="#1c1a1a", face="#d8a060", nostril="#4a2a18", ear="#d8a068", earIn="#d8a068", hand="#171515", tail="#f4f2ec", leg="#1c1a1a", foot="#171515", eye="#1a100a", lid="#9ab4c8", maroon="#7e2a1e", black="#191717", orange="#c06a30", muzz="#f0e4d4")
def douc(d):
    drop(d, "^lash", "^fringe$"); tint(d, black="^crown$", muzz="^lip$|^jaw$|^snout$"); over(d, "chinW", hair=1.0); grow(d, "chinW", 1.3, 1.4, 1.5); move(d, "chinW", -.012, -.006, 0); snout(d, .9, .95, 1.05); s = shape(d, "tail"); s.pop("pat", None); s["hair"] = .5
    for i in ids(d, "^whisk$"): over(d, i, r=[.016, .05, .014], rot=[-25, 0, 20], hair=1.0)
    shape(d, "arm")["bands"] = [[0, .46, "@body"], [.5, .97, "@white"]]; shape(d, "thigh")["bands"] = [[0, .44, "@black"], [.46, .95, "@maroon"]]
    paints(d, "rumpW", "ell", "@white", .012, c=[-.27, .6, 0], r=[.035, .06, .05]); paints(d, "collar", "ell", "@orange", .014, bone="neck", c=[.315, .615, 0], r=[.03, .03, .05]); paints(d, "thighRoot", "ell", "@black", .03, c=[-.21, .52, .08], r=[.06, .045, .05], mirror=True)


@look("mammals/gray-langur", "surili", "the Javan surili of the mountain woods of West Java, 50 cm: slate-grey above and snow white beneath in one sharp line, a bluish face, a black peaked cap like a helmet; few thousands are left", "seasia", .78, body="#5c5e62", belly="#f2efe8", ruff="#1c1a1b", white="#f2efe8", brow="#1c1a1b", face="#8c8a90", nostril="#3a3436", ear="#5a5658", earIn="#8a8284", hand="#2a2829", tail="#6a6c70", leg="#5c5e62", foot="#2a2829", eye="#8a5a2a")
def surili(d):
    drop(d, "^lash", "^whisk$"); over(d, "chinW", color="@white"); grow(d, "crown", 1.1, 1.3, 1.02)
    for i, (x, h) in enumerate(((.4, .03), (.385, .046), (.366, .05), (.345, .04))): add(d, horned(f"peak{i}", [[x - .006, .762, 0, .022], [x - .018, .772 + h * .5, 0, .015], [x - .04, .775 + h, 0, 0]], "@ruff", mirror=False, sides=6))
    paints(d, "under", "ell", "@white", .012, c=[.03, .525, 0], r=[.22, .045, .1]); paints(d, "breast", "ell", "@white", .012, c=[.24, .58, 0], r=[.04, .06, .06]); paints(d, "armIn", "tube", "@white", .006, bone="legFLu", pts=[[.17, .55, .045, .03], [.17, .32, .05, .02]], mirror=True)


@look("mammals/gibbon", "hoolock", "the hoolock gibbon of Assam and Burma, 50 cm, the male: black, with two thick WHITE BROWS that end in a flick; the female is straw-coloured. It walks on its boughs with the arms up, as if crossing a rope", "india seasia", 1.05, body="#1d1a18", ring="#f4efe6", face="#1a1716", hand="#1d1a18", leg="#1d1a18", foot="#1d1a18", tail="#1d1a18", eye="#4a2c14")
def hoolock(d):
    drop(d, *[i for i in ids(d) if (shape(d, i).get("color") == "@ring")])
    for i, (p, q) in enumerate((([.1635, .766, .006], [.158, .774, .031]),)): paints(d, "browW", "tube", "@ring", .0015, bone="head", pts=[[*p, .0062], [(p[0] + q[0]) / 2 + .002, .771, .019, .0068], [*q, .0045]], mirror=True)
    add(d, {"id": "goatee", "type": "ell", "bone": "head", "c": [.148, .698, 0], "r": [.014, .012, .012], "k": .006, "color": "@body", "hair": 1.0})


@look("mammals/gibbon", "crested gibbon", "the white-cheeked crested gibbon of Laos, Vietnam and Yunnan, 50 cm, the male: black, WHITE CHEEKS, the hair of the crown standing up in a peak; young ones and females are golden. The apes of old Chinese scrolls, whose calls drew tears from travellers in the Yangtze gorges, were its kin", "seasia china", 1.08, body="#171514", ring="#171514", face="#1c1817", hand="#171514", leg="#171514", foot="#171514", tail="#171514", cheekC="#f0e6d2", eye="#4a2c14")
def crested_gibbon(d):
    grow(d, "crownFur", .9, 1.2, .8); add(d, horned("crest", [[.105, .806, 0, .032], [.098, .835, 0, .024], [.086, .862, 0, 0]], "@body", mirror=False, sides=8, hair=1.0)); paints(d, "cheekW", "ell", "@cheekC", .004, bone="head", c=[.128, .727, .043], r=[.024, .03, .02], rot=[0, 0, 18], mirror=True)


# ---- lemurs that are gone --------------------------------------------------------------------------------------------
@sp("mammals/megaladapis", "mammals/lemur", "deep")
def megaladapis():
    d = base("mammals/koala"); d["shy"] = 3; lift(d, .075, .03); carry(d, d["neck"][:2], -14, 4)
    # a tree-hugger's short trunk, longer before than behind, and a calf's head on it
    for i in ("arm", "forearm", "thigh", "shin"): grow(d, i, .86)
    grow(d, "chest", 1.05, .9, .85); grow(d, "barrel", 1.05, .88, .85); grow(d, "rump", 1, .85, .85); grow(d, "neck", 1.15, .9, .85)
    drop(d, "^ear", "^nose$", "^muzzle$", "^chin", "^jowl$", "bellyP"); e = d["sculpt"]["eyes"]; x, y = e["at"][0], e["from"][1]; e["at"] = [x - .012, y + .016, .047]; e["r"] = .0075
    for i in ("cranium", "forehead", "cheek"): grow(d, i, 1.05, .9, .82)
    add(d, {"id": "snoutL", "type": "cone", "bone": "head", "a": [x - .03, y - .012, 0], "b": [x + .1, y - .045, 0], "ra": .044, "rb": .03, "k": .025, "color": "@head"}); add(d, {"id": "jawL", "type": "cone", "bone": "head", "a": [x - .05, y - .05, 0], "b": [x + .088, y - .075, 0], "ra": .034, "rb": .02, "k": .018, "color": "@head"})
    add(d, {"id": "lipU", "type": "ell", "bone": "head", "c": [x + .122, y - .058, 0], "r": [.025, .024, .027], "rot": [0, 0, -40], "k": .014, "color": "@nose"}); add(d, {"id": "noseP", "type": "ell", "bone": "head", "c": [x + .118, y - .034, 0], "r": [.02, .012, .02], "k": .008, "color": "@nose"}); add(d, {"id": "nostril", "type": "sphere", "bone": "head", "op": "sub", "c": [x + .136, y - .036, .012], "r": .0045, "k": .002, "color": "@lid", "mirror": True})
    add(d, {"id": "mouth", "type": "tube", "bone": "head", "op": "paint", "kc": .002, "color": "@lid", "mirror": True, "pts": [[x + .125, y - .076, .01, .003], [x + .08, y - .068, .03, .003], [x + .03, y - .05, .042, .002]]})
    add(d, {"id": "earB", "type": "ell", "bone": "head", "c": [x - .065, y + .035, .047], "r": [.011, .017, .007], "rot": [0, -25, 15], "k": .006, "color": "@ear", "mirror": True})
    recolor(d, body="#6e5640", head="#644e3a", black="#5c4836", ear="#4a3a2c", nose="#3a2e28", cream="#a08a6c", muzzle="#644e3a", leg="#5c4836", foot="#3a2e26", eye="#8a5a24", tail="#6e5640")
    d["coats"] = [{"name": "brown"}, {"name": "brown"}, {"name": "grey", "body": "#76726a", "head": "#6a665e", "black": "#5c5850", "cream": "#a8a294"}]; d["_coats"] = "COATS: brown, grey (guesses: no hair is known)"
    d["_about"] = ("MEGALADAPIS EDWARDSI, the KOALA LEMUR (2027-01-01, " + BY + ") -- EXTINCT: the giant of Madagascar's lost lemurs, as heavy as a man, 1.4 m long, alive until some five or six hundred years ago, when people had cleared and hunted its forest. From the koala's sculpt at 2.1, for it lived as one: a squat body on LONG ARMS with hands and feet like tongs round a trunk, no tail -- "
                   "and a LONG HEAVY HEAD like a calf's, the eyes at its sides, with a limber upper lip to pull in leaves. The tretretretre of which a French governor was told in 1658, a beast as big as a calf with a man's face, may be it. Coats: brown, grey.")
    return resized(d, 2.1)


@look("mammals/sloth", "Palaeopropithecus", "EXTINCT: the SLOTH LEMUR of Madagascar, 50 kg, which hung and crept beneath the boughs on hooks of hands as the sloths do on the other side of the world, and could hardly walk: a lemur's foxlike face on a sloth's body, the last shot or snared some five hundred years ago", "deep", 1.95, body="#7a5c40", back="#6c5038", belly="#a88c6a", head="#7a5e44", face="#4a3a2e", mask="#2e241c", throat="#a88c6a", nose="#1c1512", leg="#74583e", foot="#3a2e26", muzzle="#4a3a2e", eye="#a86a24", mouth="#1c1512")
def palaeopropithecus(d):
    drop(d, "mask", "brow", "faceDisc", "button", "smile", "crownHair", "^(arm|leg)Claw"); grow(d, "rump", 1.05, .82, .8); grow(d, "chest", 1.05, .85, .82); grow(d, "flank", 1, .8, .8); grow(d, "belly", 1, .85, .8)
    over(d, "snout", a=[.33, .238, 0], b=[.408, .214, 0], ra=.032, rb=.017); add(d, {"id": "nosePad", "type": "ell", "bone": "head", "c": [.424, .216, 0], "r": [.007, .008, .01], "k": .004, "color": "@nose"}); d["sculpt"]["eyes"]["r"] *= 1.25
    add(d, {"id": "earL2", "type": "ell", "bone": "head", "c": [.288, .29, .05], "r": [.012, .016, .007], "rot": [0, -25, 10], "k": .005, "color": "@face", "mirror": True})
    over(d, "legUp", ra=.045, rb=.036); over(d, "legLo", ra=.036, rb=.022)
    for b, bone, x0, z0, L in (("arm", "footFL", .36, .2, .075), ("leg", "footHL", -.1, .16, .06)):
        for i in range(4): z = z0 + .0115 * (i - 1.5); add(d, {"id": f"{b}Fing{i}", "type": "tube", "bone": bone, "mirror": True, "k": .004, "color": "@foot", "pts": [[x0, .027, z, .0085], [x0 + L * .5, .038, z + .004 * (i - 1.5), .0075], [x0 + L, .018, z + .006 * (i - 1.5), .0062]]})


if __name__ == "__main__": main()
