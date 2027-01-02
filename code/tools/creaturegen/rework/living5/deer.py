# deer.py (2027-01-01): the two smaller deer of Europe, from the red deer's frame and sculpt (l5lib.py); everything here is set on the
# red deer at its own size and the whole beast made small at the end
from l5lib import *
sys.path.insert(0, CG + "/ungulates")
from ulib import Plane, palm_fin           # noqa: E402

SKIN = ("body", "back", "upleg", "head", "ear", "throat", "leg")
ANTLER = {"when": "antlers", "up": [0, 1, 0]}


def stag():
    """the red deer without its antlers"""
    d = framed(base("mammals/deer")); drop(d, "beam", "^crown", "brow", "bez", "trez")
    d["sculpt"]["mesh"] = {"tris": [6400, 2000], "focus": {"head": 4}}
    return d


def tine(id, pts, asp=.9, tip=.5): return horned(id, [list(p) + [asp] for p in curve(pts, 8)], "@antler", tip="@tine", tipAt=tip, **ANTLER)


@sp("mammals/roe-deer", "mammals/deer")
def roe_deer():
    d = stag(); drop(d, "^fspot", "dock", "tail", "gland"); d["params"]["fallow"] = False; d["shy"] = 16
    # light on its feet, the rump higher than the withers, a slim neck, a short face
    slimmer(d, ("fore", "hind"), .92, 1, .9); grow(d, "withers", 1, .8, .9); move(d, "loin", 0, .035, 0); move(d, "rump", 0, .045, 0); grow(d, "loin", 1, 1.1, 1)
    grow(d, "neck", 1, .88, .88); grow(d, "throat", 1, .85, .85); grow(d, "chest", 1, .95, .95); grow(d, "barrel", .95, .97, .95)
    shorten(d, .88); snout(d, .88); head_scale(d, 1.06); ear_fin(d, 1.1, 1.2, 1.15)
    grow(d, "nose", 1.25, 1.1, 1.15); over(d, "muzzle", color="@muzzle"); over(d, "chin", color="@chin"); grow(d, "chin", 1.15, 1.2, 1.25)
    p = shape(d, "rumpPatch"); x = p["c"][0]; p.update(c=[x - .005, 1.03, 0], r=[.07, .15, .135])
    add(d, {"id": "scut", "type": "ell", "c": [x - .05, 1.06, 0], "r": [.03, .05, .04], "k": .03, "kc": .01, "color": "@patch", "bone": "body"})
    cr = shape(d, "cranium")["c"]; B = [cr[0] - .012, cr[1] + .055, .03]
    # the buck's antlers: three points a side, close together and nearly upright, no longer than his ears are high, rough with pearls at the root
    q = lambda x, y, z: [B[0] + x, B[1] + y, B[2] + z]
    beam = [q(0, 0, 0) + [.026], q(-.008, .05, .012) + [.027], q(-.03, .16, .04) + [.021], q(-.04, .25, .055) + [.017], q(-.03, .34, .05) + [.012], q(0, .43, .035) + [0]]
    add(d, tine("beam", beam, tip=.75))
    add(d, tine("front", [q(-.028, .15, .037) + [.016], q(.02, .2, .047) + [.015], q(.07, .28, .05) + [.009], q(.09, .34, .047) + [0]]))
    add(d, tine("backT", [q(-.04, .26, .055) + [.014], q(-.085, .3, .06) + [.012], q(-.125, .36, .062) + [0]]))
    for i in range(14):                                    # (the coronet and the pearls up the beam)
        a = i * 2.4; h = .05 + (0 if i < 7 else (i - 6) * .017); r = .027 if i < 7 else .021; x = -.008 - (h - .05) * .2; z = .012 + (h - .05) * .25
        c = q(x, h, z); add(d, horned(f"pearl{i}", [c + [.011], [c[0] + math.cos(a) * (r + .012), c[1] + .008, c[2] + math.sin(a) * (r + .012), 0]], "@antler", sides=5, when="antlers"))
    recolor(d, body="#a85f30", back="#974f26", upleg="#a05c30", head="#8a6244", ear="#7c5a40", throat="#a8683c", leg="#96603a", muzzle="#55402f", chin="#f1ece0", nose="#15100d", patch="#f4e9d2",
            belly="#cf9c6c", earIn="#d8c8b0", antler="#6a543c", tine="#d8c8a4")
    grey = dict(zip(SKIN, ("#7c6f60", "#6a5e50", "#74685a", "#756a5e", "#6e6256", "#857868", "#6e6050")))
    d["coats"] = [{"name": "summer, fox red"}, {"name": "summer, fox red"}, {"name": "winter, grey-brown", **grey, "belly": "#a89a86", "patch": "#fbf8f0"}]
    d["_coats"] = "COATS: fox red in summer, grey-brown in winter with the white of the rump at its brightest"
    d["variants"] = {"doe": {"params": {"antlers": False}, "scale": .95}}
    d["_about"] = ("THE ROE DEER, Capreolus capreolus (2027-01-01, " + BY + "): the small deer of hedge, field edge and young wood all over Europe; this is the buck, 68 cm at the "
                   "shoulder, from the red deer's sculpt at .56 -- slender, its RUMP HIGHER than its withers as in a creature that creeps through thickets; a short face with a black nose and a "
                   "white chin, large ears, NO TAIL to be seen but a white patch it flares when it flees. The antlers are short, three points a side, upright and close together, pearled at the "
                   "root, shed in autumn. Variant `doe`: a little smaller, no antlers. Its bark in the night is often taken for a dog's.")
    return resized(d, .56)


@sp("mammals/fallow-deer", "mammals/deer")
def fallow_deer():
    d = stag(); d["params"]["fallow"] = True; d["shy"] = 12
    grow(d, "neck", 1, 1.12, 1.1); grow(d, "throat", 1.15, 1.25, .95); snout(d, .92); grow(d, "withers", 1, 1.1, 1)
    add(d, {"id": "apple", "type": "ell", "bone": "neck", "c": [1.03, 1.38, 0], "r": [.045, .035, .035], "k": .03, "color": "@throat", "pat": "agouti"})   # (the buck's Adam's apple)
    drop(d, *[f"fspot{i}" for i in range(1, 99, 2)])       # (fewer spots and bigger than the doe's in the red deer's file: each stays clear)
    for s in shapes(d):
        if s["id"].startswith("fspot"): s["r"] *= 1.45
    d["sculpt"]["mesh"].update(tris=[15000, 3000], cell=.012)
    # a long tail, black above, on a white patch edged in black; a black line down the back
    drop(d, "tail"); add(d, {"id": "tail", "type": "cone", "bone": "tail", "a": [-1.07, 1.09, 0], "b": [-1.15, .83, 0], "ra": .036, "rb": .022, "k": .02, "color": "@line", "hair": .5})
    add(d, {"id": "tailW", "type": "cone", "bone": "tail", "a": [-1.05, 1.05, 0], "b": [-1.125, .84, 0], "ra": .03, "rb": .02, "k": .01, "color": "@patch", "hair": .5})
    add(d, {"id": "backLine", "type": "ell", "op": "paint", "c": [-.4, 1.25, 0], "r": [.72, .07, .03], "rot": [0, 0, -3], "kc": .012, "color": "@line"})
    add(d, {"id": "flankLine", "type": "ell", "op": "paint", "c": [-.2, .93, .2], "r": [.34, .012, .08], "rot": [0, 0, -5], "kc": .006, "color": "@fspot", "mirror": True, "when": "fallow"})
    add(d, {"id": "rumpLine", "type": "tube", "op": "paint", "pts": [[-.93, 1.17, .09, .016], [-.95, 1.05, .135, .016], [-.94, .9, .13, .014]], "kc": .008, "color": "@line", "mirror": True})
    # the ANTLERS: a round beam with a brow and a trez tine, then a tall palm that stands fore and aft, its hind edge cut into points
    B = [1.145, 1.56, .02]; root0 = [.955, 1.9, .25]; n = [.18, -.34, .92]
    pl = Plane(root0, n, [1, 0, 0])
    beam = [B + [.036], [1.13, 1.61, .05, .036], [1.06, 1.68, .12, .03], [.985, 1.78, .19, .027], root0 + [.027], pl.p3(.0, .14) + [.025], pl.p3(.015, .28) + [.02], pl.p3(.05, .42) + [.012], pl.p3(.085, .5) + [0]]
    add(d, tine("beam", beam, tip=.85))
    root = [pl.p3(-.005, v) for v in (-.02, .1, .2, .3)] + [pl.p3(.025, .38)]
    palm, pts = palm_fin(pl, "palm", root, [("p", -.03, -.005, 1), ("t", "palmT0", -.115, .03, 205, .016, .1, 10, .0), ("p", -.1, .1, 1), ("t", "palmT1", -.155, .17, 190, .015, .07, 8, .0),
        ("p", -.135, .22, 1), ("t", "palmT2", -.17, .28, 175, .015, .07, 6, .0), ("p", -.145, .33, 1), ("t", "palmT3", -.16, .39, 155, .014, .065, 4, .0), ("p", -.125, .43, 1),
        ("t", "palmT4", -.11, .48, 130, .013, .06, 0, .0), ("p", -.06, .48, 1), ("t", "palmT5", -.03, .52, 105, .012, .05, 0, .0), ("p", .02, .5, 1), ("p", .05, .45, 1)],
        "@antler", thick=.022, slope=1.2, swell=(.03, .07, 1.2), bt=1.2, n=100, across=6, extra={"mirror": True, "when": "antlers"})
    palm.update(face=pl.n, cup=.12, tip="@palm", tipAt=.5, rim=.012, rimColor="@tine"); add(d, palm)
    for t, P in pts: add(d, horned(t, P, "@palm", up=pl.n, tip="@tine", tipAt=.5, when="antlers"))
    add(d, tine("brow", [[1.12, 1.62, .06, .024], [1.17, 1.63, .075, .022], [1.26, 1.67, .09, .014], [1.33, 1.75, .09, 0]]))
    add(d, tine("trez", [[1.0, 1.76, .175, .022], [1.05, 1.79, .185, .019], [1.13, 1.86, .2, .012], [1.18, 1.94, .2, 0]]))
    recolor(d, body="#b06c36", back="#99582a", upleg="#a9693a", head="#9c6c44", ear="#8c6040", throat="#a87044", leg="#a8744a", muzzle="#7c5a40", chin="#eadfca", patch="#f6f0e2", fspot="#f6efe0", belly="#e6d2b0",
            line="#1d1612", antler="#8a7356", palm="#a8916c", tine="#ddcfae")
    flat = lambda n, c, **k: {"name": n, "params": {"fallow": False}, **{x: c for x in SKIN}, **k}
    d["coats"] = [{"name": "common, summer"}, {"name": "common, summer"}, {"name": "menil", "body": "#c48a52", "back": "#b87c46", "upleg": "#c08a58", "head": "#b88c60", "throat": "#c69866", "line": "#6a4a30"},
                  flat("common, winter", "#75655a", belly="#a8988a"), flat("black", "#332a25", belly="#41362f", patch="#4a3e36", chin="#54483e", muzzle="#2a221e"),
                  flat("white", "#e9e0cf", belly="#f0e9da", line="#d8ccb6", muzzle="#c8a890", earIn="#d8b8a4")]
    d["_coats"] = "COATS: the common spotted summer coat; menil, paler with the spots all year; the plain grey-brown winter coat; the black and the white that parks have kept for centuries"
    d["variants"] = {"doe": {"params": {"antlers": False}, "scale": .86}}
    d["_about"] = ("THE FALLOW DEER, Dama dama (2027-01-01, " + BY + "): the deer of the park; this is the buck in his prime, 92 cm at the shoulder, from the red deer's sculpt at .74 -- a thick "
                   "neck with an ADAM'S APPLE, a rusty summer coat with rows of WHITE SPOTS and a white line along the flank, a black stripe down the back and a LONG BLACK TAIL swinging over a "
                   "white patch edged in black; and the PALMATE ANTLERS, a brow and a trez tine under a tall flat blade cut into points along its hind edge. Native to Anatolia, carried by the "
                   "Romans and the Normans into every chase of Europe. Variant `doe`: smaller, no antlers.")
    return resized(d, .74)


if __name__ == "__main__": main()
