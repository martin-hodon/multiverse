#!/usr/bin/env python3
# THE FOUNTAINS' BEASTS (2027-01-01): the stone and lead animals water runs from -- a dolphin on its head, a swan, a frog, a
# turtle, a standing lion, a lion's mask. Carved in lofts as the stag and the couchant lion are (stag.py, lion.py), each about a
# metre high at `S` 1, facing +z, standing on the component's floor (the mask: its middle at 0, its back to the wall at z 0).
# Where the water leaves each of them: code/js/arch/fountain/beasts.js SPOUTS.
#   python3 code/tools/archgen/fountain_beasts.py   ->   assets/architecture/components/fountain-*.json
from kit import parts_build, write_json

r4 = lambda v: round(v, 4)
S = lambda v: f"{r4(v)} * S" if v else 0
sec = lambda s, u, v, a, b, n=2.0: {"s": S(s), "u": S(u), "v": S(v), "a": S(a), "b": S(b), **({"n": n} if n != 2 else {})}
loft = lambda axis, secs, sides=12, smooth=2: {"type": "loft", "axis": axis, "sides": sides, "smooth": smooth, "sections": secs, "at": [[0, 0, 0, 0]]}
SIDES = (("right", 1), ("left", -1))


def across(add, name, secs, sides=8, smooth=2):
    """a pair reaching out to the sides (axis x: u is z, v is y): `secs` the right one's, from the middle out; the left its mirror"""
    for side, sx in SIDES:
        add(f"{name} {side}", loft("x", [sec(sx * s, *q) for s, *q in (secs if sx > 0 else secs[::-1])], sides, smooth))


def pair(add, name, axis, secs, **kw):
    """a pair standing either side (axis y: u is x; axis z: u is x)"""
    for side, sx in SIDES: add(f"{name} {side}", loft(axis, [sec(s, sx * u, *q) for s, u, *q in secs], **kw))


# (axis z: u is x, v is y; axis y: u is x, v is z; axis x: u is z, v is y)
def dolphin(add):
    add("body", loft("y", [sec(0, 0, .2, .07, .1), sec(.07, 0, .2, .15, .2), sec(.2, 0, .14, .175, .23), sec(.36, 0, 0, .15, .18), sec(.54, 0, -.1, .115, .125), sec(.72, 0, -.1, .08, .085),
                           sec(.88, 0, 0, .05, .055), sec(.97, 0, .08, .035, .04)], sides=14, smooth=3))
    add("beak", loft("z", [sec(.28, 0, .1, .11, .075), sec(.42, 0, .1, .08, .05), sec(.52, 0, .12, .055, .035), sec(.57, 0, .14, .02, .015)]))
    add("lip", loft("z", [sec(.28, 0, .03, .1, .035), sec(.42, 0, .015, .07, .025), sec(.5, 0, .005, .03, .015)], sides=8))
    pair(add, "brow", "z", [(.18, .11, .23, .03, .03), (.28, .1, .235, .05, .045), (.36, .08, .2, .02, .02)], sides=8)
    across(add, "flipper", [(.1, .06, .2, .08, .03), (.24, -.02, .14, .07, .02), (.34, -.1, .08, .025, .008)])
    add("fin", loft("y", [sec(.34, 0, -.2, .02, .09), sec(.5, 0, -.25, .018, .08), sec(.62, 0, -.3, .008, .03)], sides=8))
    across(add, "fluke", [(-.02, .12, .99, .07, .03), (.12, .14, 1.02, .07, .022), (.24, .1, 1.07, .045, .014), (.31, .05, 1.1, .01, .005)])


def swan(add):
    add("body", loft("z", [sec(-.52, 0, .36, .02, .02), sec(-.4, 0, .31, .1, .08), sec(-.2, 0, .25, .2, .18), sec(.05, 0, .22, .23, .22), sec(.25, 0, .25, .17, .2), sec(.36, 0, .31, .07, .1)], sides=16, smooth=3))
    add("neck", loft("y", [sec(.22, 0, .24, .1, .12), sec(.36, 0, .36, .075, .09), sec(.52, 0, .38, .058, .065), sec(.68, 0, .3, .05, .055), sec(.84, 0, .23, .046, .052), sec(.96, 0, .25, .045, .055), sec(1.06, 0, .31, .04, .06)], sides=10, smooth=3))
    add("head", loft("z", [sec(.28, 0, 1.02, .03, .03), sec(.35, 0, 1.03, .055, .055), sec(.44, 0, 1.01, .045, .042), sec(.52, 0, .985, .03, .022), sec(.6, 0, .965, .022, .01)], sides=10))
    pair(add, "wing", "z", [(-.55, .1, .6, .015, .03), (-.42, .17, .52, .04, .13), (-.15, .22, .42, .05, .19), (.1, .21, .36, .045, .15), (.24, .15, .32, .015, .05)], sides=10, smooth=3)


def frog(add):
    add("body", loft("z", [sec(-.42, 0, .14, .06, .06), sec(-.3, 0, .2, .22, .15), sec(-.05, 0, .32, .29, .23), sec(.18, 0, .44, .25, .19), sec(.36, 0, .47, .19, .12), sec(.45, 0, .46, .08, .05)], sides=14, smooth=3))
    pair(add, "eye", "y", [(.5, .15, .2, .06, .06), (.6, .16, .21, .08, .08), (.68, .16, .21, .03, .03)], sides=10)
    pair(add, "thigh", "z", [(-.44, .24, .16, .04, .05), (-.3, .3, .2, .1, .14), (-.05, .36, .19, .1, .12), (.14, .38, .12, .04, .06)], sides=10)
    pair(add, "hind foot", "z", [(-.2, .36, .03, .05, .03), (.05, .42, .03, .07, .03), (.24, .46, .02, .1, .02)], sides=8)
    pair(add, "foreleg", "y", [(0, .25, .36, .09, .1), (.05, .25, .34, .05, .06), (.22, .24, .28, .05, .06), (.4, .18, .22, .08, .09)], sides=8)


def turtle(add):
    add("shell", loft("z", [sec(-.48, 0, .2, .06, .04), sec(-.36, 0, .24, .24, .12), sec(-.05, 0, .28, .36, .2), sec(.22, 0, .26, .27, .15), sec(.36, 0, .22, .1, .06)], sides=14, smooth=3))
    add("rim", loft("y", [sec(.15, 0, -.06, .34, .4), sec(.19, 0, -.06, .4, .46), sec(.24, 0, -.06, .36, .42)], sides=20, smooth=1))
    add("neck", loft("z", [sec(.28, 0, .2, .09, .08), sec(.42, 0, .27, .07, .07), sec(.52, 0, .33, .09, .08), sec(.64, 0, .33, .075, .06), sec(.7, 0, .31, .02, .02)], sides=10))
    across(add, "fore flipper", [(.2, .2, .14, .1, .05), (.4, .26, .09, .1, .035), (.58, .16, .04, .07, .02), (.66, .06, .03, .02, .01)])
    across(add, "hind flipper", [(.16, -.34, .12, .08, .04), (.3, -.44, .06, .08, .03), (.42, -.52, .03, .03, .015)])


def lion(add):
    """the Alhambra's: short, square, four-footed, the head straight ahead"""
    for nm, z in (("foreleg", .24), ("hindleg", -.4)):
        pair(add, nm, "y", [(0, .12, z + .04, .065, .1), (.06, .12, z + .03, .065, .09), (.1, .12, z, .05, .055), (.34, .12, z, .055, .065), (.56, .12, z - .01, .08, .1)], sides=10)
    add("body", loft("z", [sec(-.52, 0, .58, .1, .12), sec(-.44, 0, .58, .18, .2), sec(-.15, 0, .57, .17, .18), sec(.15, 0, .6, .19, .22), sec(.33, 0, .62, .15, .2), sec(.4, 0, .62, .06, .1)], sides=14, smooth=3))
    add("mane", loft("z", [sec(.18, 0, .74, .1, .12), sec(.28, 0, .78, .22, .24), sec(.38, 0, .8, .2, .22), sec(.44, 0, .8, .1, .12)], sides=14))
    add("head", loft("z", [sec(.36, 0, .82, .1, .1), sec(.46, 0, .83, .13, .13), sec(.56, 0, .8, .1, .09), sec(.63, 0, .78, .07, .065), sec(.66, 0, .78, .02, .02)], sides=12))
    pair(add, "ear", "y", [(.9, .1, .42, .035, .025), (.97, .12, .42, .035, .02), (1.02, .12, .42, .01, .008)], sides=8)
    add("tail", loft("y", [sec(.3, .1, -.54, .035, .035), sec(.4, .05, -.55, .025, .025), sec(.62, 0, -.53, .025, .025), sec(.68, 0, -.48, .02, .02)], sides=8))


def mask(add):
    add("mane", loft("z", [sec(0, 0, 0, .5, .5), sec(.06, 0, 0, .5, .5), sec(.13, 0, 0, .42, .43), sec(.17, 0, 0, .3, .32)], sides=20, smooth=1))
    add("face", loft("z", [sec(.08, 0, 0, .34, .36), sec(.2, 0, .01, .29, .31), sec(.28, 0, .03, .18, .2), sec(.31, 0, .04, .05, .06)], sides=16))
    add("muzzle", loft("z", [sec(.16, 0, -.1, .2, .14), sec(.32, 0, -.09, .15, .1), sec(.39, 0, -.07, .08, .05), sec(.4, 0, -.07, .02, .02)], sides=12))
    add("jaw", loft("z", [sec(.12, 0, -.27, .14, .07), sec(.28, 0, -.27, .1, .045), sec(.33, 0, -.26, .03, .015)], sides=10))
    add("nose", loft("y", [sec(-.06, 0, .36, .05, .05), sec(.1, 0, .3, .04, .05), sec(.24, 0, .24, .05, .04)], sides=8))
    pair(add, "brow", "z", [(.2, .13, .14, .1, .05), (.29, .12, .13, .08, .04), (.32, .1, .12, .02, .015)], sides=8)
    pair(add, "ear", "z", [(.02, .31, .31, .07, .07), (.12, .31, .32, .06, .06), (.15, .31, .32, .02, .02)], sides=10)


def dragon(add):
    """couched on its forelegs, the neck drawn up in an S, the wings half open, the tail curled round"""
    add("body", loft("z", [sec(-.5, 0, .14, .05, .05), sec(-.38, 0, .2, .14, .14), sec(-.12, 0, .26, .19, .2), sec(.14, 0, .34, .18, .21), sec(.3, 0, .4, .11, .14), sec(.36, 0, .42, .04, .06)], sides=14, smooth=3))
    add("neck", loft("y", [sec(.32, 0, .2, .13, .14), sec(.46, 0, .33, .09, .11), sec(.6, 0, .33, .075, .085), sec(.72, 0, .28, .065, .075), sec(.84, 0, .31, .065, .08), sec(.92, 0, .37, .04, .05)], sides=12, smooth=3))
    add("head", loft("z", [sec(.26, 0, .86, .05, .05), sec(.36, 0, .87, .095, .085), sec(.48, 0, .85, .085, .065), sec(.62, 0, .84, .06, .045), sec(.72, 0, .845, .05, .04), sec(.76, 0, .84, .02, .02)], sides=12))
    add("jaw", loft("z", [sec(.36, 0, .77, .06, .03), sec(.52, 0, .74, .05, .022), sec(.68, 0, .73, .03, .015)], sides=8))
    pair(add, "horn", "z", [(.12, .1, 1.04, .01, .01), (.22, .08, .99, .025, .025), (.36, .05, .92, .035, .035)], sides=8)
    add("crest", loft("y", [sec(.44, 0, .18, .012, .05), sec(.62, 0, .21, .014, .07), sec(.8, 0, .18, .012, .06), sec(.96, 0, .22, .005, .03)], sides=8))
    across(add, "wing", [(.1, -.02, .44, .1, .05), (.26, -.12, .7, .2, .06), (.44, -.2, .86, .27, .035), (.66, -.3, .82, .2, .02), (.82, -.36, .68, .06, .01)], sides=10, smooth=3)
    pair(add, "foreleg", "y", [(0, .17, .44, .07, .11), (.05, .17, .42, .05, .07), (.2, .16, .3, .05, .06), (.36, .13, .22, .08, .1)], sides=8)
    pair(add, "haunch", "z", [(-.44, .18, .14, .04, .05), (-.28, .2, .17, .09, .15), (-.08, .22, .13, .08, .12), (.08, .22, .04, .06, .04)], sides=10)
    add("tail", loft("x", [sec(-.34, -.3, .1, .02, .02), sec(-.22, -.52, .09, .05, .045), sec(0, -.58, .1, .075, .07), sec(.1, -.5, .12, .09, .09)], sides=10, smooth=3))


BEASTS = {
    "dolphin": (dolphin, "A FOUNTAIN'S DOLPHIN, as the Baroque carved it: on its head, the beak ahead, the body up in a curve, the flukes spread at the top"),
    "swan": (swan, "A FOUNTAIN'S SWAN: afloat, its wings half raised, its neck in an S, the water from its bill"),
    "frog": (frog, "A FOUNTAIN'S FROG: squatting, its head up, the water thrown from its mouth (Latona's at Versailles, in lead)"),
    "turtle": (turtle, "A FOUNTAIN'S TURTLE: its neck stretched, its flippers out (Latona's again, the Fontana delle Tartarughe's in Rome)"),
    "lion": (lion, "A FOUNTAIN'S LION, four-square on its feet, the head straight ahead with the spout in its mouth: the twelve that carry the Alhambra's bowl"),
    "mask": (mask, "A LION'S MASK on a fountain's wall, the spout in its open mouth; its middle at 0, its back to the wall"),
    "dragon": (dragon, "A FOUNTAIN'S DRAGON, couched, winged and horned, the water from its jaws (the four of the Villa d'Este, 1572)"),
}
for name, (carve, about) in BEASTS.items():
    parts, build, add = parts_build()
    carve(add)
    write_json(f"assets/architecture/components/fountain-{name}.json", {"name": f"Fountain {name}", "_about": about + ". Carved in lofts. `S` its size: about a metre at 1; it faces +z. Generated by code/tools/archgen/fountain_beasts.py.",
                                                                        "params": {"detail": 4, "S": 1.0, "_S": "its size (1: about a metre)"}, "build": build, "parts": parts}, indent=2)
    print(name, len(parts), "parts")
