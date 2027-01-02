"""The pterosaurs kept as rows (rowlib.py): by head, crest, teeth and tail; the wings are their base's."""
from rowlib import *

D = "dinosaurs/"
P, R, Y, Q = (D + n for n in ("pteranodon", "rhamphorhynchus", "pterodactylus", "quetzalcoatlus"))


def pal(body, back, belly, beak, mem, **o): return {**{k: body for k in ("body", "neck", "head", "face")}, "back": back, "belly": belly, "beak": beak, "jaw": beak, "beakTip": mix3(beak), "mem": mem, "arm": back, "limb": back, "bone": back, **o}
def mix3(c): return "#" + "".join(f"{int(int(c[i:i + 2], 16) * .6):02x}" for i in (1, 3, 5))


# the heads: in the pteranodon's metres the skull's joint stands at .30, 1.03, the jaws run to 1.27, .83; the other three are drawn alike,
# so a place on a head is told by shares: u along the jaws (0 the joint, 1 the tip), v up from the line of the mouth, in lengths of the head
BOX = {P: ((.30, 1.0), (1.27, .87)), R: ((.066, .252), (.203, .220)), Y: ((.056, .193), (.172, .168)), Q: ((1.6, 3.8), (2.9, 3.4))}
def spot(path, u, v, z=0.0):
    (x0, y0), (x1, y1) = BOX[path]; dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); return [x0 + dx * u - dy * v, y0 + dy * u + dx * v, z * l]
def long(path): (x0, y0), (x1, y1) = BOX[path]; return math.hypot(x1 - x0, y1 - y0)


def crest(path, id, root, edge, color="@crest", tip="@crestEdge", thick=.02, **o):
    """a crest standing on the head: `root` and `edge` lines of (u, v)"""
    return {"id": id, "type": "fin", "bone": "head", "color": color, "tip": tip, "tipAt": .7, "thick": thick * long(path), "slope": .2, "fair": .012 * long(path), "root": [spot(path, *p) for p in root], "edge": [spot(path, *p) for p in edge]}


def teeth(path, us, size, z=.035, up=True, fwd=.3):
    """pairs of teeth at `us`, `size` in lengths of the head, leaning forward; from the upper jaw down and, `up`, between them from the lower"""
    L = long(path); out = []
    for i, u in enumerate(us):
        for s, d in (("U", -1), *((("L", 1),) if up else ())):
            a = spot(path, u + (.02 if d > 0 else 0), -.012 * d, z(u) if callable(z) else z * (1.15 - .7 * u)); b = [a[0] + size * L * fwd, a[1] + d * size * L, a[2] + .25 * size * L]
            out.append(horn(f"fang{s}{i}", a, mix(a, b, .5), b, .2 * size * L, "@fang", mirror=True, n=4))
    return out


def jaws(path, run, deep, wide, bend=0.0, gape=.0, up="@beak", low="@jaw", hook=0.0, start=.13, fall=.75, skull=1.0):
    """a skull and jaws of its own in the place of the base's (which are carved by planes and bear no stretching): `run` long, `deep` and `wide` at the root
    (half, in lengths of the head), their line bent up by `bend`, the upper tip hooked down by `hook`"""
    L = long(path); n = 7
    def one(id, v0, d, color, tip, sag):
        pts = []
        for i in range(n + 1):
            t = i / n; f = (1 - t) ** fall if i < n else 0; pts.append([*spot(path, start + (run - start) * t, v0 * (1 - t) ** .8 + bend * t * t + sag * t ** 3), max(.004, wide * f) * L if i < n else 0])
        return horn(id, [0, 0, 0], [0, 0, 0], [0, 0, 0], 1, color, mirror=False, aspect=d / wide, tip=tip, tipAt=.8, k=.03 * L) | {"pts": pts}
    s, g = {P: [.17, .085, .05], R: [.17, .135, .085], Y: [.17, .1, .06]}[path], skull
    return [ell("skull", spot(path, .07, .01), [v * L * g for v in s], "@head", .04 * L, math.degrees(math.atan2(BOX[path][1][1] - BOX[path][0][1], BOX[path][1][0] - BOX[path][0][0]))), one("jawUp", deep * .45, deep * .62, up, "@beakTip", -hook), one("jawLow", -deep * .5 - gape, deep * .42, low, "@beakTip", 0)]
JAWS = r"rostrum cheek.* jawSide.* mouth. culmen. keel\d tooth\w* "
def side(wide, run, u, fall=.75, start=.08): return wide * (1 - (u - start) / (run - start)) ** fall


HEADED = "^(head|eye.)/"
CREST = r"crest.* "

row(R, "dimorphodon", "Dimorphodon macronyx, Early Jurassic (195-190 Ma) of Lyme Regis in England: 1.45 m across the wings, found by a fossil hunter of the coast in 1828; a head like a puffin's, deep and light and far too big for it, two kinds of teeth, strong legs to climb cliffs.", 1.3,
    build=[{"on": "^(head|neckTuft)/", "at": spot(R, .05, 0), "by": 1.35}], colors=pal("#5a4a3e", "#3c322c", "#cbb896", "#c8603a", "#54403a", band="#e0b850", fang="#ece2c8", vane="#5a4a3e", vaneTip="#3c322c"), drop=JAWS + "vaneUp vaneDown",
    shapes=[jaws(R, 1.12, .19, .085, skull=1.1, hook=.03, fall=.6), paint("bandUp", spot(R, .55, 0), [.01, .06, .05], "@band", -13, kc=.004), paint("bandTip", spot(R, .8, 0), [.01, .06, .05], "#33302c", -13, kc=.004),
            teeth(R, [.9, .78, .66], .09, lambda u: .9 * side(.085, 1.12, u, .6)), [{**s, "id": "small" + s["id"]} for s in teeth(R, [.56, .48, .4, .32], .035, lambda u: .9 * side(.085, 1.12, u, .6))]])
row(R, "sordes", "Sordes pilosus, Late Jurassic (155 Ma) of Kazakhstan: 63 cm across the wings, the hairy devil -- the first pterosaur found with its coat, a thick pelt of fine threads over body, neck and the roots of the wings; slender jaws, a long tail with a narrow vane.", .5,
    build=[{"on": "^body/(torso|chest|keel|pectoral|neckRoot|shoulder)|^nk", "at": [.02, .15, 0], "by": [1, 1.1, 1.3]}], colors=pal("#a07848", "#7c5a34", "#dcc69a", "#8a7258", "#6a5038", vane="#7c5a34", vaneTip="#4a3622", pelt="#8a643a", fang="#ece2c8"), drop=JAWS,
    shapes=[jaws(R, .9, .09, .05), teeth(R, [.35, .5, .65, .78], .045, lambda u: .85 * side(.05, .9, u), fwd=.2),
            {"id": "pelt", "type": "feathers", "bone": "body", "color": "@pelt", "n": 9, "outline": "point", "up": [0., .5, 1.], "camber": .02, "curve": -.05, "seed": 5, "jitter": .35, "vary": .3, "mirror": True, "rows": [{"at": [x, y, z], "to": [x - .022, y - .014, z + .008], "w": .006, "up": [0., .5, 1.]} for x, y, z in ((.035, .18, .018), (.015, .168, .026), (-.005, .154, .027), (-.025, .14, .02))]}])
row(R, "scaphognathus", "Scaphognathus crassirostris, Late Jurassic (150 Ma) of Solnhofen in Bavaria: 90 cm across the wings; a shorter, blunter, deeper snout than its neighbour Rhamphorhynchus, with upright teeth set far apart, and a larger brain.", .75,
    colors=pal("#77745a", "#54523e", "#d0cba8", "#a8a080", "#565444", fang="#efe6cc", vane="#a8643a", vaneTip="#4a3020"), drop=JAWS,
    shapes=[jaws(R, .8, .125, .062, fall=.5), teeth(R, [.3, .43, .56, .68], .08, lambda u: .9 * side(.062, .8, u, .5), True, .05)])
row(R, "jeholopterus", "Jeholopterus ninchengensis, Middle Jurassic (160 Ma) of Inner Mongolia: 90 cm across the wings; a frog-mouthed hunter of insects on soft wings -- broad short head, wide gape, small peg teeth, a stump of a tail, and a dense fur preserved even on its wings.", .8,
    build=[{"on": "^(head|eye.)/", "at": spot(R, .0, 0), "by": 1.1}, {"on": "^body/(torso|chest|keel|pectoral|pelvis)", "at": [.0, .14, 0], "by": [1, 1.1, 1.3]}], colors=pal("#8a6a4a", "#62482f", "#d2b88e", "#8a6a4a", "#5c4634", fang="#efe6cc", pelt="#7a5836"), drop=JAWS + "vane.* tail",
    shapes=[ell("broad", spot(R, .1, .0), [.022, .016, .022], "@head", .008), jaws(R, .5, .1, .13, fall=.4, up="@head", low="@head"), teeth(R, [.2, .28, .36, .43], .025, lambda u: .88 * side(.13, .5, u, .4), True, .0),
            {"id": "pelt", "type": "feathers", "bone": "body", "color": "@pelt", "n": 9, "outline": "point", "up": [0., .5, 1.], "camber": .02, "curve": -.05, "seed": 5, "jitter": .35, "vary": .3, "mirror": True, "rows": [{"at": [x, y, z], "to": [x - .024, y - .016, z + .009], "w": .007, "up": [0., .5, 1.]} for x, y, z in ((.035, .18, .018), (.015, .168, .026), (-.005, .154, .027), (-.025, .14, .02))]}])

row(P, "nyctosaurus", "Nyctosaurus gracilis, Late Cretaceous (85 Ma) of the inland sea of Kansas: 2 m across the wings; grown ones bore the strangest crest of all -- a bony mast half a metre long with a second spar behind it, like an antler or a boat's rigging, more than twice as long as the head. It had lost all fingers but the wing's.", .42,
    colors=pal("#dcd8ce", "#8a8a8c", "#f0eee6", "#d8b878", "#5a5654", crest="#c8502e"), drop=CREST + r"wDig\w*",
    shapes=[tube("mast", [[.33, 1.07, 0, .032], [.2, 1.25, 0, .022], [.06, 1.6, 0, .017], [-.06, 2.1, 0, .013], [-.12, 2.55, 0, .006]], "@crest", .02), tube("spar", [[.15, 1.34, 0, .02], [-.05, 1.42, 0, .016], [-.35, 1.5, 0, .012], [-.75, 1.56, 0, .006]], "@crest", .015)])
row(P, "tapejara", "Tapejara wellnhoferi, Early Cretaceous (112 Ma) of Brazil: 1.5 m across the wings; a short deep down-turned beak without teeth, on the snout a half-round crest, behind the head a prong, and between them perhaps a bright sail of skin; it ate fruits and seeds.", .36,
    colors=pal("#cfc4ac", "#8c7c64", "#ece4d0", "#4a4038", "#6e5644", crest="#d0782e", crestEdge="#8a2e22"), drop=CREST + JAWS,
    shapes=[jaws(P, .58, .11, .045, bend=-.07, fall=.6), crest(P, "sail", [(.4, .05), (.3, .06), (.18, .07), (.06, .07), (-.02, .04)], [(.46, .06), (.5, .2), (.42, .34), (.26, .4), (.06, .36), (-.1, .26), (-.24, .15), (-.28, .07)]), tube("prong", [[.33, 1.04, 0, .03], [.18, 1.09, 0, .022], [-.02, 1.13, 0, .008]], "@crest", .02)])
row(P, "tupuxuara", "Tupuxuara leonardii, Early Cretaceous (112 Ma) of Brazil: 4.5 m across the wings; a long toothless beak whose low crest starts at the tip and rises all along it to a great rounded fan behind the head, run through with blood vessels.", .78,
    colors=pal("#c0b49c", "#7c7060", "#e4dac2", "#c8a468", "#5e4a3c", crest="#a83e5a", crestEdge="#e0a850"), drop=CREST,
    shapes=[crest(P, "fan", [(.82, .03), (.6, .05), (.4, .07), (.2, .08), (.04, .07), (-.04, .0)], [(.84, .05), (.6, .11), (.38, .2), (.14, .33), (-.14, .4), (-.38, .34), (-.46, .18), (-.34, .04), (-.14, -.02)])])
row(P, "anhanguera", "Anhanguera blittersdorffi, Early Cretaceous (112 Ma) of Brazil: 4.6 m across the wings; a fisher on gull's wings, long jaws spreading at the tip into a rosette of crossing fangs, and a rounded keel above and below the snout's end to cut the water.", .8,
    colors=pal("#b8b4a8", "#64686c", "#ecebe2", "#9c9078", "#4c484a", crest="#7a8a94", crestEdge="#3e4e5c", fang="#f0e8d0"), drop=CREST + JAWS,
    shapes=[jaws(P, 1.0, .085, .05, fall=.35), crest(P, "keelUp", [(.5, .04), (.62, .035), (.74, .03), (.86, .025), (.95, .01)], [(.48, .05), (.58, .1), (.7, .125), (.84, .1), (.96, .03)]), crest(P, "keelDown", [(.93, -.03), (.84, -.04), (.74, -.045), (.64, -.05)], [(.94, -.04), (.85, -.1), (.74, -.11), (.62, -.06)]),
            teeth(P, [.3, .4, .5, .6, .7], .035, lambda u: .9 * side(.05, 1.0, u, .35)), [{**s, "id": "rosette" + s["id"]} for s in teeth(P, [.8, .88, .95], .055, lambda u: side(.05, 1.0, u, .35), True, .5)]])
row(P, "dsungaripterus", "Dsungaripterus weii, Early Cretaceous (130-125 Ma) of Xinjiang: 3 to 3.5 m across the wings; the tip of its jaws bends up into bare pincers to pry shellfish loose, behind them blunt knobs of teeth crush the shells; a low ridge along the snout and a short crest behind.", .6,
    colors=pal("#a89a7c", "#6c6450", "#dcd2b4", "#8a7a58", "#54483a", crest="#8a4a3a", crestEdge="#c88a5a", fang="#d8ccb0"), drop=CREST + JAWS,
    shapes=[jaws(P, 1.02, .1, .045, bend=.13, fall=.7), crest(P, "ridge", [(.62, .05), (.45, .05), (.25, .06), (.08, .07)], [(.64, .07), (.5, .12), (.3, .15), (.1, .15), (.0, .1)]), tube("knobCrest", [[.33, 1.05, 0, .035], [.22, 1.11, 0, .028], [.12, 1.17, 0, .012]], "@crest", .02), teeth(P, [.22, .3, .38, .46], .018, lambda u: .9 * side(.045, 1.02, u, .7), True, 0)])
row(Y, "pterodaustro", "Pterodaustro guinazui, Early Cretaceous (105 Ma) of Argentina: 2.5 m across the wings, the flamingo of its age -- long jaws bending upward, in the lower one a thousand fine bristle teeth standing like a comb, to sieve brine shrimps from the lakes; stones in its gizzard ground them.", 5.2,
    colors=pal("#d8a89c", "#b07a70", "#efd8cc", "#8a6a5e", "#6e4a46", bristle="#e0d4b0"), drop=JAWS + "crest lappet",
    shapes=[jaws(Y, 1.3, .07, .035, bend=.32, fall=.5), {"id": "comb", "type": "fin", "bone": "head", "color": "@bristle", "thick": .0012, "pat": "finrays", "mirror": True,
            "root": [spot(Y, u, -.05 * (1 - u / 1.3) + .32 * ((u - .08) / 1.22) ** 2, .8 * side(.035, 1.3, u, .5)) for u in (.45, .6, .75, .9, 1.05, 1.2)], "edge": [spot(Y, u, .035 + .32 * ((u - .08) / 1.22) ** 2, 1.25 * side(.035, 1.3, u, .5)) for u in (.44, .6, .75, .9, 1.05, 1.21)]}])

if __name__ == "__main__": save()
