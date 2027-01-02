# meadow.py (2027-01-01) [water-strider katydid weevil] -- a skater of ponds made whole on rework/insects/insectlib.py (body 1 long, x forward,
# y up, z left), a bush-cricket and a weevil from the grasshopper's and the beetle's sculpts (l5lib.py)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "insects")]
import insectlib as I
from l5lib import *


def add(d, *S): d["sculpt"]["shape"] += S


def shut(d): d.setdefault("flags", {})["mouth"] = False; return d      # (no slit cut for an opening mouth: mouths.js)


@sp("others/water-strider", "others/gnat")
def water_strider():
    b = I.Bug("water-strider", .013, {"body": "#3a3026", "silver": "#b8b4a4", "head": "#2e261e", "wing": "#4a3c2c", "leg": "#241e18", "eye": "#0c0a0a", "stripe": "#a87a48"},
              f"THE WATER STRIDER (2027-01-01, {BY}), Gerris lacustris, the pond skater, 13 mm: it STANDS ON WATER. A body like a dark splinter, silver beneath with hairs that no drop can wet, two big eyes; short fore legs held out to seize a fallen fly, and two pairs of legs longer than itself spread wide -- the middle pair ROW, the hind pair steer -- each foot dimpling the surface it never breaks. "
              "On every pond and quiet stream of Europe and Asia from March on, in flocks that scatter when a shadow falls. Coats: dark, brown.", coats=[{"name": "dark"}, {"name": "dark"}, {"name": "brown", "body": "#5a4630", "wing": "#6a5438", "head": "#4a3a28"}], legLen=.3, tris=(8000, 2000), cell=1 / 190)
    b.trunk([.08, .2], [.34, .215], r=.06)
    b.S("trunk", "sweep", bones=["body"], pts=[[.33, .205, 0, .045, .95], [.22, .205, 0, .062, 1], [.08, .2, 0, .07, .95], [-.1, .196, 0, .066, .85], [-.3, .192, 0, .05, .75], [-.44, .19, 0, .028, .7], [-.5, .19, 0, .006, .7]], color="@body", k=.01)
    b.S("under", "ell", c=[0, .135, 0], r=[.5, .05, .08], op="paint", kc=.015, color="@silver")
    b.ell("head", [.37, .21, 0], [.06, .045, .05], "@head", bone="head"); b.eye([.375, .225, .046], [.032, .028, .026]); b.horn("beak", [[.42, .2, 0, .014], [.45, .17, 0, .01], [.4, .145, 0, 0]], "@head", bone="head")
    b.ell("wings", [-.08, .252, 0], [.3, .018, .05], "@wing", k=.008); [b.tube(f"vein{s}", [[.16, .262, .008 * s, .005], [-.1, .27, .03 * s, .005], [-.34, .25, .006 * s, .005]], "@stripe", op="paint", k=0, kc=.002) for s in (1, -1)]
    b.antenna("thread", [[.42, .225, .02], [.49, .28, .06], [.56, .27, .1], [.6, .25, .15]], .0075, "@leg", n=6, wave=7, speed=.8)
    F = lambda *p: [list(q) for q in p]
    def leg(i, pts, r, deg, sp_, ph):      # (one long leg on a bone of its own: thigh, shin and the foot laid flat on the water)
        b.pair(f"hip{i}L", "body", pts[0], None, {"axis": "y", "deg": deg, "speed": sp_, "phase": ph}, {"axis": "y", "deg": -deg, "speed": sp_, "phase": ph})
        b.horn(f"leg{i}L", [p + [r * k] for p, k in zip(pts, (1, 1.05, .85, .7, .5, 0))], "@leg", bone=f"hip{i}L", mirror=True, sides=6)
    leg(0, F([.27, .18, .045], [.38, .15, .11], [.45, .11, .1], [.49, .04, .085], [.52, .008, .08], [.55, .006, .078]), .017, 5, .9, 0)
    leg(1, F([.06, .19, .06], [.12, .26, .32], [.16, .2, .58], [.2, .06, .8], [.22, .007, .9], [.27, .006, 1.05]), .0135, 16, 1.5, .4)
    leg(2, F([-.02, .19, .06], [-.3, .25, .3], [-.5, .17, .46], [-.72, .05, .62], [-.82, .007, .68], [-.96, .006, .76]), .0125, 5, 1.5, 1.2)
    return shut(b.build())


@sp("others/katydid", "others/grasshopper")
def katydid():
    d = base("others/grasshopper"); drop(d, "^ant$", "^keel$"); M = lambda v: [x * .001 for x in v]
    grow(d, "head", .85, .85, .85); grow(d, "femurBulk2L", 1, .8, .8)
    # the wing cases a green LEAF that stands higher than the back and reaches past the tail, veined like one; hair-thin FEELERS longer than the animal
    for s in shapes(d):
        if s["id"].startswith("tegmen"): map_shape(s, lambda p: [.0034 + (p[0] - .0034) * 1.28, .0033 + (p[1] - .0033) * 1.9, p[2] * .95])
        elif (s.get("bone") or "").startswith(("tibia", "femur")) and "2L" not in s["bone"]: map_shape(s, lambda p: [p[0] * 1.02, p[1], p[2] * 1.12], .9)
    add(d, {"id": "ant", "type": "horn", "bone": "antL", "color": "@antc", "mirror": True, "sides": 5, "pts": [[*M(p[:3]), p[3] * .001] for p in curve([[8.7, 4.9, .6, .15], [11.5, 8.5, 1.9, .1], [12.5, 13.5, 4.0, .08], [9.5, 18.5, 6.8, .065], [3.0, 21.5, 9.6, .05], [-4.5, 21.5, 11.6, .03]], 22)]},
        {"id": "ovipositor", "type": "horn", "bone": "abdomen", "color": "@ovi", "sides": 6, "when": "hen", "pts": [[*M(p[:3]), p[3] * .001, 1.5] for p in curve([[-9.4, 2.7, 0, .3], [-12.5, 2.3, 0, .28], [-15.5, 2.6, 0, .22], [-18, 3.6, 0, .06]], 8)]})
    a = shape(d, "pronotum"); add(d, {"id": "ridge", "type": "ell", "op": "paint", "c": [a["c"][0] - .002, a["c"][1] + .0017, 0], "r": [.005, .0011, .0006], "kc": .0003, "color": "@brown"}, {"id": "headRidge", "type": "ell", "op": "paint", "bone": "head", "c": [.0076, .0056, 0], "r": [.0016, .0008, .0005], "kc": .0003, "color": "@brown"})
    d["params"]["hen"] = True; recolor(d, body="#6a9a34", pron="#5e9030", head="#6e9c3a", abdomen="#8aae4c", leg="#6a9a38", femur="#68983a", tegmen="#4e8a2c", vein="#74a84a", mand="#7a5a30", eye="#4a3018", antc="#8a7a48", ovi="#7a8a3a", brown="#8a5a30", fan="#a8c888")
    d["coats"] = [{"name": "great green bush-cricket"}, {"name": "great green bush-cricket"}, {"name": "broad-winged katydid", "tegmen": "#5aa038", "vein": "#8ac060", "params": {"hen": False}}, {"name": "brown", "body": "#8a6a42", "pron": "#7e5e3a", "head": "#8c6e48", "abdomen": "#a88a5c", "leg": "#8a6a44", "femur": "#886842", "tegmen": "#7a6038", "vein": "#a08458"}]
    d["_about"] = ("THE KATYDID or BUSH-CRICKET, Tettigonia viridissima (2027-01-01, " + BY + "): the great green singer of summer evenings, 4 cm long; from the grasshopper's sculpt -- where that has short horns this has FEELERS as fine as hair and longer than itself, wing cases like a green LEAF with its veins, longer thinner legs, and the female (this one) a long flat blade to lay her eggs in the ground. The male rubs his wings "
                   "together and is heard two hundred steps off; in America the crowds of them say katy-did, katy-didn't. China kept its cousins in little cages of straw for their song. It bites. Coats: green, a male broad-winged katydid, brown.")
    return resized(d, 1.9)


@sp("others/weevil", "others/beetle")
def weevil():
    d = base("others/beetle"); drop(d, "^mand$", "^palp$", "^ant$", "^clypeus$"); u = .001
    for s in shapes(d):                    # (a pear of a body, high and round behind, narrow before)
        if s["id"].startswith("elytra"): map_shape(s, lambda p: [p[0], .0019 + (p[1] - .0019) * 1.35, p[2] * .9], 1, [1, 1.35, .9])
    grow(d, "pronotum", 1.4, 1.35, .7); move(d, "pronotum", -.0003, .0001, 0); grow(d, "waist", 1.6, 1.5, .95); grow(d, "head", .95, .95, .72); grow(d, "eye", .8, .8, .8); move(d, "eye", -.0001, 0, -.00022)
    # THE SNOUT: half as long as the body, bent down, its tiny jaws at the very end; the elbowed, clubbed feelers spring from the middle of it
    P = curve([[4.5, 2.0, 0, .5], [5.4, 1.95, 0, .33], [6.3, 1.6, 0, .29], [7.0, 1.0, 0, .3], [7.25, .68, 0, .24]], 10); k = lambda p: [v * u for v in p]
    add(d, {"id": "snout", "type": "tube", "bone": "head", "pts": [k(p) for p in P], "k": .00015, "color": "@snoutc"}); add(d, {"id": "jaws", "type": "horn", "bone": "head", "pts": [k([7.2, .72, .1, .12]), k([7.4, .5, .12, .08]), k([7.42, .38, .03, 0])], "color": "@mandc", "mirror": True, "sides": 5})
    add(d, {"id": "antScape", "type": "horn", "bone": "antL", "pts": [k([6.2, 1.66, .2, .09]), k([5.9, 1.9, .75, .08]), k([5.55, 2.1, 1.2, .1]), k([5.5, 2.12, 1.24, 0])], "color": "@ant", "mirror": True, "sides": 5}); add(d, {"id": "antFlag", "type": "horn", "bone": "antL", "pts": [k(p) for p in ([5.55, 2.1, 1.2, .08], [6.1, 1.95, 1.5, .07], [6.7, 1.7, 1.7, .08], [6.95, 1.58, 1.78, .17], [7.25, 1.42, 1.86, .15], [7.4, 1.35, 1.9, 0])], "color": "@ant", "mirror": True, "sides": 6})
    recolor(d, elytra="#4a2c1a", pronotum="#4e3020", head="#452a1a", snoutc="#3e2416", suture="#24140c", stria="#2a180e", leg="#4a2e1e", ant="#5a3a24", eye="#0c0a08", mandc="#1a0e08")
    d["coats"] = [{"name": "granary weevil"}, {"name": "granary weevil"}, {"name": "acorn weevil", "scale": 2.1, "elytra": "#8a6a42", "pronotum": "#84643e", "head": "#7a5a38", "stria": "#5a4228", "snoutc": "#6a3a20", "leg": "#7a5834"}, {"name": "red palm weevil", "scale": 8.5, "elytra": "#a83a1c", "pronotum": "#b8481f", "head": "#8a2c16", "stria": "#5a1c0e", "snoutc": "#7a2412", "leg": "#5a2416"}, {"name": "green leaf weevil", "scale": 1.6, "elytra": "#5a9a5a", "pronotum": "#62a060", "head": "#5a945a", "stria": "#3a6e40", "snoutc": "#4a7e4c", "leg": "#6a8a4a"}]
    d["_coats"] = "COATS: granary weevil (4 mm), acorn weevil, red palm weevil (3.5 cm), green leaf weevil"
    d["_about"] = ("THE WEEVIL, Sitophilus granarius (2027-01-01, " + BY + "): the granary's thief, 4 mm; from the ground beetle's sculpt -- a pear-shaped body on stout legs, and a long SNOUT bent down like an elephant's trunk with the jaws at its very tip, its ELBOWED FEELERS springing from the middle of it. The female bores a hole in a grain, lays one egg and seals it; the whole beetle grows inside. It has "
                   "forgotten how to fly and lives only where men store corn: it was in the pyramids' barley, in Pompeii's bread and the ship's biscuit tapped on every mess table. Sixty thousand kinds make it the largest family of animals. Coats: granary, acorn, red palm, green leaf weevil.")
    return resized(shut(d), .36)


if __name__ == "__main__": main()
