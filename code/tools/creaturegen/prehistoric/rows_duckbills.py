"""The duckbills and the small two-legged plant eaters kept as rows (rowlib.py): by crest, bill, back and size."""
from rowlib import *

D = "dinosaurs/"
E, H, I, P, K = (D + n for n in ("edmontosaurus", "corythosaurus", "iguanodon", "pachycephalosaurus", "coelophysis"))


def pal(body, back, belly, leg=None, **o): return {**{k: body for k in ("body", "front", "neck", "head", "tail")}, "back": back, "belly": belly, "leg": leg or body, **o}


FACE = r"^head/(face|bill|billLow|jaw|naris|mouth)"
FR = r"frill\d+ "
def backfrill(xs, high, color="@back"):   # the skin frill of the back, as one fin a bone
    return ridge("edmontosaurus", "skinFrill", xs, high, color, thick=.05, sink=.1)


# ---- without a hollow crest: on the edmontosaur ------------------------------------------------------------------------------
row(E, "maiasaura", "Maiasaura peeblesorum, Late Cretaceous (76.7 Ma) of Montana: 9 m, the good mother lizard -- found with its nests, a body's length apart in a great colony, eggshell trodden small and young too weak to walk that were fed there; a broad flat bill and one low solid crest like a bump before the eyes.", .83,
    build=[{"on": FACE, "at": [3.1, 3.75, 0], "by": [.86, 1.06, 1.05]}], colors=pal("#7c6a48", "#4e4230", "#cdbd94", comb="#a8683a"), drop="comb",
    shapes=[ell("crest", [3.13, 3.99, 0], [.1, .11, .12], "@comb", .05, -25), ell("crestEdge", [3.15, 4.07, 0], [.05, .05, .14], "@comb", .03, -25)])
row(E, "saurolophus", "Saurolophus osborni and angustirostris, Late Cretaceous (70-66 Ma) of Alberta and Mongolia: 11 m; a solid bony spike runs up the face and out behind the head at a slant, perhaps to hold an inflatable skin over the nose.", 1.0,
    colors=pal("#6a7048", "#434a30", "#c4ba88", comb="#c0643a", naris="#a8683c"), drop="comb",
    shapes=[tube("crest", [[3.35, 3.86, 0, .07], [3.1, 4.02, 0, .085], [2.85, 4.16, 0, .08], [2.6, 4.34, 0, .065], [2.42, 4.5, 0, .045]], "@comb", .05)])
row(E, "gryposaurus", "Gryposaurus notabilis, Late Cretaceous (80-75 Ma) of Alberta, Montana and Utah: 8.5 m; no crest but a high arched nose like a Roman's, rough at the top, and along the back a fringe of little pyramid scales.", .79,
    colors=pal("#86694a", "#553f2c", "#d2bc94", comb="#8c5636"), drop="comb",
    shapes=[ell("arch", [3.3, 3.86, 0], [.26, .17, .085], "@head", .07, -22), ell("archTop", [3.27, 3.98, 0], [.15, .05, .06], "@comb", .04, -20)])
row(E, "shantungosaurus", "Shantungosaurus giganteus, Late Cretaceous (78-74 Ma) of Shandong in China: 15 m and 13 tonnes or more, the largest duckbill and the heaviest animal ever to walk on two legs now and then; a long low head without a crest, 1.6 m, with fifteen hundred teeth.", 1.35,
    build=[{"on": "^(head|snout)/", "at": [2.7, 3.8, 0], "by": [1.18, 1.0, 1.0]}, {"y": [[0, 0], [1.3, 1.22]]}, wide(1.1)], colors=pal("#6c675a", "#45423a", "#b8b096", naris="#4c4438"), drop="comb")

# ---- with a hollow crest: on the corythosaur ----------------------------------------------------------------------------------
CR = "helmet.* "
row(H, "lambeosaurus", "Lambeosaurus lambei, Late Cretaceous (76-75 Ma) of Alberta: 9 m; a crest like a hatchet -- a tall hollow blade leaning forward over the eyes, and a solid spur pointing back from behind it.", 1.04,
    colors={**pal("#75654a", "#4a3e30", "#cab892"), "crest": "#b0502e", "crestTop": "#d89a4a"}, drop=CR,
    shapes=[ell("blade", [2.62, 3.47, 0], [.2, .31, .038], "@crest", .03, -16), ell("bladeFoot", [2.56, 3.28, 0], [.24, .1, .07], "@crest", .05, -10), ell("bladeRim", [2.64, 3.62, 0], [.22, .18, .1], "@crestTop", 0, -16, op="paint", kc=.03),
            tube("spur", [[2.44, 3.3, 0, .05], [2.25, 3.42, 0, .04], [2.02, 3.56, 0, .025]], "@crest", .04)])
row(H, "hypacrosaurus", "Hypacrosaurus altispinus and stebingeri, Late Cretaceous (75-67 Ma) of Alberta and Montana: 9 m; a low rounded helmet, lower and thicker than Corythosaurus', and tall spines along the back that raise it in a long keel.", 1.04,
    colors={**pal("#5e7058", "#3c4a3a", "#c2c09c"), "crest": "#8a6a3a", "crestTop": "#c8a45c"}, drop=CR,
    shapes=[ell("dome", [2.5, 3.33, 0], [.24, .14, .06], "@crest", .05, -10), ell("domeTop", [2.48, 3.43, 0], [.2, .07, .09], "@crestTop", 0, -10, op="paint", kc=.03),
            {"id": "keel", "type": "fin", "bone": "body", "color": "@back", "thick": .2, "slope": .3, "fair": .06, "pat": "scales", "root": [[x, y - .1, 0] for x, y in ((.75, 2.45), (.3, 2.62), (-.2, 2.8), (-.8, 2.92), (-1.3, 2.9))], "edge": [[x, y, 0] for x, y in ((.8, 2.5), (.5, 2.85), (.1, 3.12), (-.4, 3.3), (-.9, 3.32), (-1.3, 3.2), (-1.5, 2.98))]}])
row(H, "olorotitan", "Olorotitan arharensis, Late Cretaceous (70-67 Ma) of the Amur: 10 m, the giant swan -- a neck longer than any other duckbill's, and a hollow crest sweeping up and back from the skull that spreads behind into a broad axe blade.", 1.12,
    build=[{"on": "^(neck|head|snout|jaw|muzzle)/", "at": [1.0, 1.9, 0], "by": [1.08, 1.13, .95]}], colors={**pal("#74604e", "#483a32", "#ccb49a"), "crest": "#a8583a", "crestTop": "#e0a468"}, drop=CR,
    shapes=[ell("stem", [2.55, 3.55, 0], [.26, .14, .06], "@crest", .05, -38), {"id": "fan", "type": "fin", "bone": "head", "color": "@crest", "tip": "@crestTop", "tipAt": .55, "thick": .06, "root": [[2.62, 3.48, 0], [2.52, 3.5, 0], [2.42, 3.48, 0]],
            "edge": [[2.68, 3.66, 0], [2.58, 3.9, 0], [2.4, 4.14, 0], [2.2, 4.2, 0], [2.06, 4.0, 0], [2.0, 3.74, 0], [2.08, 3.56, 0], [2.26, 3.5, 0]]}])
row(H, "tsintaosaurus", "Tsintaosaurus spinorhinus, Late Cretaceous (72 Ma) of Shandong in China: 8.3 m; long drawn with a single straight horn like a unicorn's, it bore a tall lobed crest rising from the top of the snout, of which that spike was the back edge.", .96,
    colors={**pal("#806c40", "#524528", "#d4c490"), "crest": "#4e7c80", "crestTop": "#d4b04a"}, drop=CR,
    shapes=[{"id": "lobe", "type": "fin", "bone": "head", "color": "@crest", "tip": "@crestTop", "tipAt": .6, "thick": .085, "fair": .03, "root": [[2.72, 3.13, 0], [2.6, 3.2, 0], [2.5, 3.24, 0], [2.4, 3.26, 0]], "edge": [[2.75, 3.3, 0], [2.7, 3.56, 0], [2.62, 3.78, 0], [2.5, 3.9, 0], [2.38, 3.86, 0], [2.36, 3.66, 0], [2.37, 3.42, 0]]}])

# ---- on the iguanodon ----------------------------------------------------------------------------------------------------------
row(I, "camptosaurus", "Camptosaurus dispar, Late Jurassic (156-146 Ma) of North America: 6 m, a sturdy plain browser among the giants, on two legs or four; a long low head with a toothless beak, short arms with hoof-like nails and only a small spur on the thumb.", .53,
    build=[wide(.86), {"on": "^neck/", "at": [0, 0, 0], "by": [1, 1, .55]}, {"on": "^head/", "at": [2.0, 3.6, 0], "by": [.84, .78, .85]}, {"on": "^(body|front)/(torso|belly|chest|hips|sacral)", "at": [0, 3.2, 0], "by": [1, .86, 1]}], colors=pal("#6e7a4e", "#465032", "#cbc596", bill="#4a4636", spike="#8a8468"),
    shapes=[horn("thumbSpike", [1.22, .24, .55], [1.3, .32, .57], [1.36, .36, .58], .07, "@spike", "footFL")])
row(I, "tenontosaurus", "Tenontosaurus tilletti, Early Cretaceous (115-108 Ma) of the American west: 7 m, two thirds of it a deep heavy tail stiffened by bony tendons; teeth of Deinonychus were found among its bones again and again.", .535,
    build=[wide(.85), {"on": "^neck/", "at": [0, 0, 0], "by": [1, 1, .55]}, {"on": "^head/", "at": [2.0, 3.6, 0], "by": [.74, .8, .9]}, {"x": [[-7.1, -9.6], [-1.6, -1.6]]}, {"on": "^(body|front)/(torso|belly|chest|hips|sacral)", "at": [0, 3.2, 0], "by": [1, .85, 1]}], colors=pal("#8a6e48", "#58452e", "#d8c498", bill="#50402e"), drop="thumbSpike")

# ---- on the pachycephalosaur -----------------------------------------------------------------------------------------------------
row(P, "stegoceras", "Stegoceras validum, Late Cretaceous (77-74 Ma) of Alberta: 2.2 m, goat-sized, a small cousin of Pachycephalosaurus -- a rounder, lower dome with a shelf behind it edged by a neat row of little knobs, no spikes; lumps at the cheek.", .475,
    build=[{"on": "^head/(dome|forehead)$", "at": [1.45, 1.66, 0], "by": [.86, .82, .88]}], colors={**pal("#86704a", "#55462e", "#dccca0"), "dome": "#b86a3c", "domeRim": "#8c5a38", "knob": "#d8c49a", "brow": "#6a5638"}, drop=r"spike\d nasalKnob\d knob4",
    shapes=[ell("shelf", [1.33, 1.67, 0], [.09, .035, .145], "@domeRim", .03)])

# ---- small and quick, on the coelophysis' legs: a beak for the teeth -------------------------------------------------------------
NECK = {"on": "^(neck|head|snout|jaw|brow|upper|lower)/", "at": [.55, .7, 0], "by": [.8, .84, 1.25]}   # (then the head's joint stands at .91, .97)
BEAK = [horn("beakUp", [1.2, 1.025, 0], [1.29, 1.03, 0], [1.3, .985, 0], .017, "@beak", mirror=False, aspect=1.3, n=5), horn("beakLow", [1.19, .995, 0], [1.25, .99, 0], [1.275, .993, 0], .012, "@beak", mirror=False, n=4), ell("cheek", [1.08, 1.012, .024], [.05, .02, .012], "@head", .015, mirror=True)]
MEAT = r"tooth\w* notch premax "
def browser(name, about, scale, c, build=(), shapes=(), bulk=1.35, h=(.68, 1.4, 1.4), **o):
    B = [NECK, head([.91, .965, 0], h), {"on": "^(body|front)/", "at": [.2, .78, 0], "by": [1, bulk, bulk * 1.1]}, *build]
    row(K, name, about, scale, build=B, colors={**coat(c), "beak": "#3a3026", "brow": c[1], "scute": "#b8a070"}, shapes=[[moved(B, s) for s in BEAK], *shapes], drop=MEAT, **o)


browser("hypsilophodon", "Hypsilophodon foxii, Early Cretaceous (130-125 Ma) of the Isle of Wight: 1.8 m, a light quick plant eater on long shins, once thought to have perched in trees; big eyes under a bony lid, a small beak.", .61, ("#7e8048", "#4c5430", "#dcd6a4", "#4c5430"), [legs(.55, 1.08)])
browser("dryosaurus", "Dryosaurus altus, Late Jurassic (155-145 Ma) of North America: 3 m, the gazelle of the Morrison plains -- long neck for its kind, long slender legs, a stiff tail to steer by, a horny beak; the young ran in flocks.", 1.0, ("#94764a", "#5e482e", "#e2d2a4", "#5e482e"), [legs(.55, 1.12), {"on": "^(neck|head|snout|jaw|brow|upper|lower)/", "at": [.55, .74, 0], "by": [1.08, 1.14, 1]}])
browser("thescelosaurus", "Thescelosaurus neglectus, Late Cretaceous (68-66 Ma) of North America: 3.6 m, a heavy, low-slung neighbour of Tyrannosaurus, slow for its build, with a long low snout and thick thighs; it may have dug.", 1.17, ("#6e5e4a", "#42382c", "#c8b894", "#42382c"), [legs(.5, .84), wide(1.15)], bulk=1.55, h=(.86, 1.25, 1.35))
browser("lesothosaurus", "Lesothosaurus diagnosticus, Early Jurassic (200-190 Ma) of southern Africa: 1.5 m, hardly heavier than a goose, one of the earliest of the bird-hipped plant eaters; short arms, long shins, a beak at the tip of a small triangular face.", .5, ("#a07a4c", "#6a4c30", "#e8d8b0", "#6a4c30"), [arms([.52, .6, .095], .75)], bulk=1.15)
browser("pisanosaurus", "Pisanosaurus mertii, Late Triassic (229 Ma) of Argentina: 1 m, known from one broken skeleton, a small upright-walking plant eater close to the beginnings of the dinosaurs -- kin of the silesaurs or the first of the bird-hipped ones.", .33, ("#6a7a50", "#3e4c32", "#d4d4a8", "#3e4c32"), [legs(.55, .95)], bulk=1.2)
SCUTES = [horn(f"scute{j}_{i}", [x, top("coelophysis", x) - .045 - dy, z], [x, top("coelophysis", x) + .02 - dy, z * 1.15], [x - .03, top("coelophysis", x) + .034 - dy, z * 1.2], .022, "@scute", "tail" if x < -.1 else "body", n=3, mirror=z > 0) for j, (z, dy) in enumerate(((0, 0), (.05, .03), (.075, .08))) for i, x in enumerate([.42 - .1 * k for k in range(19 if j == 0 else 14 if j == 1 else 6)])]
browser("scutellosaurus", "Scutellosaurus lawleri, Early Jurassic (196 Ma) of Arizona: 1.2 m, the smallest and among the first of the armoured dinosaurs, still running on two legs; over three hundred little bony shields in rows along back and flanks, a tail longer than the rest of it to balance them.", .36, ("#8a7248", "#5a4a2e", "#dccca0", "#5a4a2e"), [{"x": [[-1.8, -2.2], [-.1, -.1]]}], [SCUTES], bulk=1.15)

if __name__ == "__main__": save()
