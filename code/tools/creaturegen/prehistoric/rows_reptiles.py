"""The crocodiles' line, the early reptiles and the first gliders kept as rows (rowlib.py)."""
from rowlib import *

D, O = "dinosaurs/", "others/"
S, X, E, K, W, Gh = D + "deinosuchus", D + "postosuchus", D + "edaphosaurus", D + "coelophysis", O + "wall-lizard", O + "gharial"
SKULL = "^(head|jaw|snout)/(?!neck|throat)"
def skull(at, by): return {"on": SKULL, "at": at, "by": by}


def pal(back, limb, jaw, belly, plate, **o): return {"back": back, "head": back, "snout": back, "limb": limb, "jaw": jaw, "belly": belly, "plate": plate, "plateRim": plate, "lateral": limb, "fenestra": limb, **o}


J = [1.2, .88, 0]
def fangs(rows, color="@tooth"):   # [(x, y, z, length)] from the upper jaw down; below zero: from the lower up
    return [horn(f"fang{i}", [x, y, z], [x, y - l * .5, z + .005], [x - .02, y - l, z], abs(l) * .2, color, n=4) for i, (x, y, z, l) in enumerate(rows)]
def slim(by): return {"on": "^leg", "at": [0, 0, .2], "by": [1, 1, by]}


row(S, "sarcosuchus", "Sarcosuchus imperator, Early Cretaceous (133-112 Ma) of the Sahara: 9.5 m, over 4 tonnes, not a true crocodile but near them; narrow jaws of 1.5 m with a hundred teeth, the snout swelling at its tip into a hollow bulb, and one unbroken pavement of plates from the neck to half the tail.", .95,
    build=[{"on": "^(head|jaw)/", "at": [2.25, .62, 0], "by": [1.45, .9, .6]}], colors={"back": "#6a6444", "flank": "#7e7654", "belly": "#d6cca0", "plate": "#585236", "keel": "#48422c", "band": "#3e3a28", "inter": "#8c845e", "scute": "#48422c", "flankBar": "#56503a", "bulb": "#7e7654"},
    shapes=[ell("bulb", [3.82, .73, 0], [.2, .13, .17], "@bulb", .08), ell("bulbTop", [3.84, .83, 0], [.1, .05, .09], "@bulb", .05)])
row(X, "saurosuchus", "Saurosuchus galilei, Late Triassic (231-225 Ma) of Argentina: 7 m, the greatest hunter of the Ischigualasto valley when the first dinosaurs ran about its feet; a deep skull near 80 cm long on a strong neck, upright legs, a double row of small plates down the back.", 1.45,
    build=[skull(J, [1.08, 1.18, 1.25]), legs(.7, 1.12), wide(1.06)], colors=pal("#66644a", "#56543c", "#b8b08a", "#ccc49c", "#45432f"))
row(X, "prestosuchus", "Prestosuchus chiniquensis, Middle Triassic (240 Ma) of southern Brazil: 6 to 7 m, among the largest hunters before the dinosaurs; a long high narrow skull with a step in the upper jaw, legs held under the body, ankles like a crocodile's.", 1.35,
    build=[skull(J, [1.3, 1.1, .9]), legs(.7, 1.22), {"on": "^body/|^caud", "at": [0, .9, 0], "by": [1, .92, .88]}], colors=pal("#8c5c3c", "#6e4830", "#c8a67c", "#dcc094", "#5a3826"), shapes=[ell("step", [1.66, .885, 0], [.1, .06, .05], "@head", .05)])
row(X, "ornithosuchus", "Ornithosuchus woodwardi, Late Triassic (230 Ma) of Elgin in Scotland: 2 m and more; it walked on fours and ran on its hind legs, and the tip of its snout bent down over the lower jaw with a gap behind it for two long lower teeth.", .5,
    build=[legs(.7, 1.3), skull(J, [1.22, .88, .85]), slim(.78), {"on": "^legF", "at": [.5, .9, .2], "by": [.82, 1, .82]}, {"on": "^body/|^caud|^head/(neck|throat)", "at": [0, .95, 0], "by": [1, .74, .68]}], colors=pal("#5e6e4a", "#4c5a3a", "#b4b486", "#cfcba0", "#3c4a2e"),
    shapes=[ell("hookTip", [1.84, .95, 0], [.05, .085, .04], "@head", .03, -18), ell("gap", [1.755, .9, 0], [.025, .03, .07], "@mouth", 0, op="sub")])
row(X, "baurusuchus", "Baurusuchus salgadoensis, Late Cretaceous (90-83 Ma) of Brazil: 3.5 m, a crocodile that walked on land like a dog and hunted in the dry country -- long upright legs, a high narrow snout, nostrils in front, few but blade-like teeth with great canines.", .88,
    build=[legs(.7, 1.26), skull(J, [1.0, 1.12, .78]), slim(.85), {"x": [[-2.95, -2.2], [-.6, -.6]]}], colors=pal("#7c6e50", "#665a42", "#c0b08a", "#d2c6a0", "#4e4632"), shapes=[fangs([(1.66, .97, .035, .14), (1.5, .965, .04, .09)])])
row(X, "notosuchus", "Notosuchus terrestris, Late Cretaceous (86-83 Ma) of Patagonia: 1.5 m, a crocodile of the land with a short snout ending perhaps in a pig's fleshy nose to grub with, cheeks, and teeth of several shapes for mixed food.", .39,
    build=[legs(.7, 1.1), skull(J, [.66, 1.05, 1.15]), {"x": [[-2.95, -2.1], [-.6, -.6]]}], colors=pal("#8a7248", "#70603e", "#c8b488", "#dac89c", "#5c4c30", nose="#a07a68"), drop=r"tooth\w*[3-9] snoutTip",
    shapes=[ell("snoutPad", [1.55, .935, 0], [.035, .06, .06], "@nose", .03), ell("nostrils", [1.585, .94, .022], [.01, .014, .01], "@mouth", 0, mirror=True, op="sub")])
row(X, "simosuchus", "Simosuchus clarki, Late Cretaceous (70 Ma) of Madagascar: 75 cm, a crocodile that ate leaves -- a blunt pug's face as broad as long, teeth like cloves, a stout low body wrapped in plates above, below and round the limbs, and a stub of a tail.", .27,
    build=[skull(J, [.42, 1.0, 1.55]), {"x": [[-2.95, -1.35], [-.5, -.5]]}, wide(1.22), {"on": "^head/(neck|throat)", "at": [.6, .85, 0], "by": [1, 1.1, 1.2]}], colors=pal("#7a7a58", "#65654a", "#bdb68c", "#d0c9a0", "#55553c", stud="#94906a"), drop=r"tooth\w*",
    shapes=[ell("pug", [1.4, .89, 0], [.07, .13, .115], "@head", .05), [ell(f"shield{j}_{i}", [x, y, z], [.06, .026, .06], "@stud", .01, [40 * (z > .3), 0, 0], bone="body", mirror=True) for j, (y, z) in enumerate(((1.145, .1), (1.085, .22), (.97, .33))) for i, x in enumerate((.52, .38, .24, .1, -.04, -.18, -.32, -.46))]])
SP = [(.82, .6), (.62, .59), (.4, .6), (.15, .6), (-.1, .6), (-.35, .58), (-.55, .52)]
row(E, "lotosaurus", "Lotosaurus adentus, Middle Triassic (240 Ma) of Hunan in China: 2.5 m, kin of the crocodiles that looked like none -- a low sail of tall back spines, a toothless beak to crop plants, a stout body on four legs; a whole herd of bones lies at one place.", .86,
    build=[legs(.36, 1.55), {"on": "^head/", "at": [.76, .67, 0], "by": [1.25, 1.1, 1.2]}, {"on": "^leg", "at": [0, 0, .12], "by": [1, 1, .62]}], colors={"back": "#8a6e4a", "head": "#8a6e4a", "limb": "#745c3e", "jaw": "#6a5a44", "belly": "#cdb78c", "sail": "#a85a3a", "sailRim": "#5a3626", "stripe": "#6a5238", "beak": "#4a4034"}, drop=r"sail spine crossbars bar\d ring\d mask tooth\w*",
    shapes=[sail("backSail", [(x, y + .2) for x, y in SP], [.05, .24, .36, .4, .36, .22, .04], "@sail", "body", .05, .08, .1, tip="@sailRim", tipAt=.75, pat="finrays"), horn("beakUp", [1.08, .71, 0], [1.18, .7, 0], [1.2, .61, 0], .05, "@beak", mirror=False, n=5), horn("beakLow", [1.06, .63, 0], [1.14, .62, 0], [1.17, .63, 0], .035, "@beak", mirror=False, n=4)])

# ---- two-legged kin of the crocodiles, on the coelophysis: neither feather nor dinosaur -----------------------------------------
row(K, "poposaurus", "Poposaurus gracilis, Late Triassic (230-205 Ma) of Wyoming, Utah and Texas: 4 m, kin of the crocodiles that ran on two legs with tiny arms just as the first dinosaurs did, and was long taken for one; heavy blade-toothed jaws, a long stiff tail, five-toed flat feet.", 1.4,
    build=[{"on": "^(neck|head|snout|jaw|brow|upper|lower)/", "at": [.55, .74, 0], "by": [.85, .8, 1.3]}, head([.94, .98, 0], [1.25, 1.45, 1.3]), {"on": "^(body|front)/", "at": [.2, .78, 0], "by": [1, 1.2, 1.25]}, arms([.52, .68, .095], [.72, .72, 1]), legs(.55, .92)], colors={**coat(("#7a6a4c", "#4e4432", "#cfc096", "#4e4432")), "tooth": "#ece2c8"})
NECKED = [{"on": "^(neck|head|snout|jaw|brow|upper|lower)/", "at": [.55, .72, 0], "by": [.92, 1.12, 1]}, head([.97, 1.07, 0], [.62, 1.25, 1.25]), arms([.52, .68, .095], [.72, .72, 1])]
row(K, "shuvosaurus", "Shuvosaurus inexpectatus, Late Triassic (220-205 Ma) of Texas: 3 m, kin of the crocodiles that copied the ostrich dinosaurs eighty million years before them -- two long legs, tiny arms, a small head with huge eyes and a toothless beak.", 1.0,
    build=NECKED, colors={**coat(("#9c8050", "#645032", "#e4d4a6", "#645032")), "beak": "#3c3228"}, drop=r"tooth\w* notch premax",
    shapes=[moved(NECKED, q) for q in (horn("beakUp", [1.2, 1.025, 0], [1.3, 1.03, 0], [1.33, .98, 0], .018, "@beak", mirror=False, aspect=1.3, n=5), horn("beakLow", [1.19, .995, 0], [1.26, .99, 0], [1.3, .985, 0], .012, "@beak", mirror=False, n=4))])

# ---- lizard-like, before the lizards (the wall lizard is .2 m, its trunk some 12 mm thick) -----------------------------------------
PLAIN = r"(belly|tailU|throat)[LR]-?\d+ collar[LR]? "
def liz(back, belly, limb, dark, **o): return {"back": back, "head": back, "tail": back, "dark": dark, "pale": back, "pale2": back, "belly": belly, "throat": belly, "tailU": belly, "collar": belly, "blue": back, "limb": limb, "toe": limb, **o}
LH = "^head/"
row(W, "hylonomus", "Hylonomus lyelli, Late Carboniferous (312 Ma) of Joggins in Nova Scotia: 20 to 25 cm, the oldest sure reptile, first of all that lay eggs on dry land; like a slim lizard, snapping up millipedes; its bones lie in hollow stumps of the coal forest, which had trapped it or been its den.", 1.1,
    build=[{"on": LH, "at": [.046, .008, 0], "by": [1.1, 1.15, 1.15]}], colors=liz("#6e5436", "#c8a878", "#5c462e", "#3a2c1c"))
row(W, "captorhinus", "Captorhinus aguti, Early Permian (285-272 Ma) of Oklahoma and Texas: 40 cm, a stout early reptile with a broad heart-shaped head, a hooked snout hanging over the lower jaw and rows of grinding teeth; a tail that could break off to save its life.", 2.2,
    build=[{"on": LH, "at": [.046, .008, 0], "by": [1.3, 1.5, 1.75]}, {"on": "^(body|chest|nape)/", "at": [0, .003, 0], "by": [1, 1.25, 1.3]}, {"x": [[-.13, -.1], [0, 0]]}], colors=liz("#7a4a34", "#d2a884", "#663c2a", "#40241a", hook="#5a3626"),
    shapes=[ell("hookSnout", [.0712, .0078, 0], [.0024, .0032, .003], "@head", .002, -20)])
row(W, "araeoscelis", "Araeoscelis gracilis, Early Permian (275 Ma) of Texas: 60 cm, one of the first of the line that led to lizards, crocodiles and birds -- slender, with a long neck and long thin running legs; strong blunt teeth cracked beetles.", 2.75,
    build=[{"x": [[.040, .040], [.050, .066]]}, {"y": [[0, 0], [.006, .0105]]}, {"on": "^(body|chest)/", "at": [0, .0125, 0], "by": [1, .85, .8]}, {"on": "^leg", "at": [0, 0, .002], "by": [1, 1, 1.15]}], colors=liz("#8a8050", "#dcd0a0", "#766c42", "#4a4428"))


def vane(y, x0, x1, span, n=14, back=.35, dark="@vaneBar", color="@vane", tip="@vaneTip"):
    """a gliding skin spread on long ribs from the flank, mirrored: from x0 (front) to x1, `span` out, swept `back`"""
    X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; z = .0035
    f = lambda t: math.sin(math.pi * min(1, .1 + .9 * t) ** .62) ** .55 if 0 < t < 1 else .12
    return [{"id": "vane", "type": "fin", "bone": "body", "mirror": True, "color": color, "tip": tip, "tipAt": .78, "thick": .0006, "pat": "finrays", "root": [[x, y, z] for x in X],
             "edge": [[x - span * back * f(i / n) * (.3 + i / n), y + .1 * span * f(i / n), z + span * f(i / n)] for i, x in enumerate(X)]},
            *[ell(f"vaneBar{i}", [(x0 + x1) / 2 - span * back * .6, y, z + span * u], [abs(x1 - x0) * .95, .02, span * .05], dark, 0, [0, -14, 0], bone="body", mirror=True, op="paint", kc=.0006) for i, u in enumerate((.35, .62))]]


row(W, "kuehneosaurus", "Kuehneosaurus latus, Late Triassic (210-201 Ma) of the limestone caves near Bristol in England: 70 cm; its ribs stood out far to either side with skin between them, a pair of short broad wings a parachute wide -- it dropped steeply from tree to ground; its near kin Kuehneosuchus had them twice as long and glided well.", 3.5,
    build=[{"on": LH, "at": [.046, .008, 0], "by": [1.1, 1.3, 1.1]}], colors=liz("#5c6e44", "#c8c698", "#4c5c38", "#33402a", vane="#a8a060", vaneTip="#6e7a44", vaneBar="#5e6a3c"), shapes=[vane(.0095, .034, .004, .03)])
CASQ = [[.045, .016], [.04, .02], [.035, .0215]]
row(W, "weigeltisaurus", "Weigeltisaurus jaekeli, Late Permian (258-252 Ma) of the copper shale of Germany and England: 60 cm, the first backboned creature to glide -- two dozen long bony rods, no ribs but bones of their own, folded and spread like a fan on each side; behind the head a collar of horns like a chameleon's casque.", 3.0,
    build=[{"on": LH, "at": [.046, .008, 0], "by": [1.1, 1.3, 1.05]}, {"on": "^leg", "at": [0, 0, .003], "by": [1, 1, .9]}], colors=liz("#8a5e3c", "#dcc098", "#744e32", "#4a3020", vane="#c87c3c", vaneTip="#5a2e22", vaneBar="#7a3e26", casque="#6a4028"),
    shapes=[vane(.0095, .038, .022, .052, 16, .55), {"id": "casque", "type": "fin", "bone": "head", "mirror": True, "color": "@casque", "thick": .0012, "slope": .2, "root": [[.058, .0135, .0012], [.053, .0135, .003], [.049, .011, .005], [.048, .007, .0055]], "edge": [[.055, .0165, .0018], [.047, .0195, .005], [.041, .014, .0085], [.043, .007, .0085]]}])

row(Gh, "mesosaurus", "Mesosaurus tenuidens, Early Permian (285 Ma) of southern Africa and Brazil: 1 m, one of the first reptiles to go back to the water -- a long snout full of needle teeth to sieve shrimps, webbed feet, a tall swimming tail, heavy ribs to sink by; that the same beast lies on both sides of an ocean it could not cross was an early proof that the continents had drifted.", .225,
    build=[{"on": "^(head|nape)/", "at": [.62, .2, 0], "by": [.9, 1, .72]}, {"on": "^(chest|body)/", "at": [0, .2, 0], "by": [1, 1.05, .8]}, {"on": "^leg", "at": [0, .1, .1], "by": [1.15, 1, .95]}], colors={"back": "#4e5a4e", "head": "#4e5a4e", "snout": "#4e5a4e", "jaw": "#8a9078", "chin": "#b4b494", "belly": "#c4c2a2", "limb": "#455046", "fin": "#3c4840", "finTip": "#5e6e60", "tooth": "#e8e2cc"}, drop=r"rosette ghara.* (sc|keel|pz)\d.* cr[A-E]",
    shapes=[{"id": "tailFin", "type": "fin", "bone": "body", "color": "@fin", "tip": "@finTip", "tipAt": .6, "thick": .012, "slope": .2, "pat": "finrays", "root": [[-.75 - .2 * i, .2 - .009 * i, 0] for i in range(11)], "edge": [[-.78 - .21 * i, h, 0] for i, h in enumerate((.3, .37, .41, .43, .44, .43, .41, .38, .33, .26, .13))]},
            {"id": "tailFinLow", "type": "fin", "bone": "body", "color": "@fin", "thick": .012, "slope": .2, "pat": "finrays", "root": [[-1.3 - .17 * i, .15 - .008 * i, 0] for i in range(9)], "edge": [[-1.32 - .175 * i, h, 0] for i, h in enumerate((.09, .05, .03, .02, .02, .02, .03, .04, .07))]}])

if __name__ == "__main__": save()
