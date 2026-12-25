"""SEGOVIA'S AQUEDUCT (segovia_aqueduct.py): colours -- granite from grey to warm ochre, darker at the top, the channel's brown lime; the sgraffito plaster of the
houses, two tones of lime and sand cut to repeating figures --, and the files written."""
import json, os, re
from dem import ground_parts
from kit import ROOT, Doc, index_add, r4, write_json
from segovia_kit import SHIFT, line_dist, poly_dist

ATTR = "(c) OpenStreetMap contributors, ODbL 1.0"
F = lambda *c, f=2, a=1.2, **k: {"field": "cloud", "colors": list(c), "freq": f, "amount": a, **k}
SP = lambda *c, g=.006, a=.5, **k: {"field": "speckle", "colors": list(c), "grain": g, "amount": a, **k}
rect = lambda w, h, x=0, y=0, fill=1, **k: {"shape": "rect", "w": w, "h": h, "at": [x, y], "fill": fill, **k}


def pat(w, h, layers, about, pal, ground=0, res=512): return {"size": [w, h], "palette": pal, "ground": ground, "res": res, "_about": about, "layers": layers}


def patterns():
    P = {"granite": pat(3.6, 3.6, [F(0, 1, f=3, a=1.3), F(0, 2, f=7, a=1.2, alpha=.45), F(0, 4, f=2, a=1.5, alpha=.4, seed=5), SP(3, 2, g=.012, a=.6, alpha=.45), F(3, 0, f=13, a=1.1, alpha=.16)], "Guadarrama granite: coarse grain, lichen and rain", ["#a89f90", "#958c7e", "#bab1a1", "#6f685e", "#b59f7c"], res=1024),
         "town wall": pat(5.2, 4.4, [F(0, 1, f=3, a=1.5), F(0, 2, f=6, a=1.3, alpha=.6), {"shape": "ellipse", "rx": 0.15, "ry": 0.085, "fill": 2, "vary": .35, "rot": 4, "at": [0, 0], "grid": {"n": [11, 13], "offset": 0.5}, "alpha": 0.8}, {"shape": "ellipse", "rx": 0.1, "ry": 0.06, "fill": 3, "vary": .35, "rot": -7, "at": [0.13, 0.09], "grid": {"n": [9, 14], "offset": 0.31}, "alpha": 0.75}, {"shape": "ellipse", "rx": 0.12, "ry": 0.05, "fill": 1, "vary": .35, "rot": 9, "at": [0.21, 0.17], "grid": {"n": [7, 11], "offset": 0.62}, "alpha": 0.75}, {"shape": "ellipse", "rx": 0.07, "ry": 0.05, "fill": 4, "vary": .35, "rot": -15, "at": [0.05, 0.2], "grid": {"n": [13, 9], "offset": 0.43}, "alpha": 0.6}, {"shape": "ellipse", "rx": 0.19, "ry": 0.08, "fill": 2, "vary": .35, "rot": -3, "at": [0.3, 0.1], "grid": {"n": [5, 7], "offset": 0.37}, "alpha": 0.65}, {"shape": "ellipse", "rx": 0.06, "ry": 0.04, "fill": 3, "vary": .35, "rot": 20, "at": [0.4, 0.3], "grid": {"n": [17, 12], "offset": 0.71}, "alpha": 0.6}, F(0, 1, f=5, a=1.4, alpha=.45, seed=3), F(3, 2, f=2, a=1.4, alpha=.3, seed=8), SP(3, 2, g=.02, a=.6, alpha=.5)], "rubble of calico stone in lime", ["#b9a47e", "#a59069", "#cab794", "#8d7955", "#a08362"], res=1024),
         "lime bed": pat(3.2, 2.4, [F(0, 1, f=3, a=1.4), {"shape": "ellipse", "rx": .11, "ry": .075, "fill": 2, "vary": .2, "grid": {"n": [9, 9], "offset": .5}, "alpha": .75}, {"shape": "ellipse", "rx": .07, "ry": .05, "fill": 3, "vary": .2, "grid": {"n": [8, 10], "offset": .37}, "alpha": .7}, F(1, 4, f=5, a=1.2, alpha=.5), SP(4, 2, g=.014, a=.6, alpha=.5)], "stones bedded in brown lime", ["#a08a68", "#8c7657", "#b8ab95", "#7d7466", "#685a45"], res=1024)}
    P["foliage"] = pat(3.2, 3.2, [F(0, 1, f=5, a=1.5), {"shape": "ellipse", "rx": .09, "ry": .05, "rot": 30, "fill": 2, "vary": .25, "grid": {"n": [13, 13], "offset": .5}, "alpha": .6}, {"shape": "ellipse", "rx": .08, "ry": .045, "rot": -40, "fill": 3, "vary": .25, "grid": {"n": [11, 14], "offset": .4}, "alpha": .5}, SP(2, 3, g=.02, a=.6, alpha=.5)], "leaves", ["#5d7341", "#4b6034", "#748a55", "#3c4d2a"], res=1024)
    P["lawn"] = pat(5, 5, [F(0, 1, f=3, a=1.4), F(2, 1, f=9, a=1.2, alpha=.55), {"shape": "ellipse", "rx": .008, "ry": .035, "rot": 14, "fill": 3, "vary": .3, "grid": {"n": [53, 47], "offset": .5}, "alpha": .4}, {"shape": "ellipse", "rx": .008, "ry": .03, "rot": -20, "fill": 2, "vary": .3, "grid": {"n": [47, 59], "offset": .37}, "alpha": .4}, {"shape": "ellipse", "rx": .035, "ry": .035, "fill": 5, "at": [.31, .12], "grid": {"n": [5, 7], "offset": .41}, "alpha": .8}, {"shape": "ellipse", "rx": .03, "ry": .03, "fill": 5, "at": [-.4, .33], "grid": {"n": [7, 4], "offset": .63}, "alpha": .8}, SP(3, 2, g=.012, a=.5, alpha=.4)], "a mown lawn with clover and daisies", ["#6f8a4b", "#5f7a40", "#86a05f", "#4c6430", "#8d9a58", "#e6e3d0"], res=1024)
    P["dry grass"] = pat(6, 6, [F(0, 1, f=3, a=1.5), F(0, 2, f=7, a=1.2, alpha=.5), SP(3, 2, g=.02, a=.6, alpha=.45), F(4, 0, f=2, a=1.6, alpha=.55, seed=4), *[{"shape": "ellipse", "rx": .009, "ry": ry, "rot": ro, "fill": fi, "vary": .35, "at": at, "grid": {"n": n, "offset": o}, "alpha": .42} for ry, ro, fi, at, n, o in ((.05, 12, 3, [0, 0], [53, 41], .5), (.045, -17, 2, [.04, .07], [43, 59], .37), (.06, 28, 4, [.05, .03], [37, 31], .61))]], "grass of the Castilian upland", ["#8d925b", "#737c46", "#aeab76", "#5d683a", "#c0ab7c"], res=1024)
    # SGRAFFITO: two coats of lime, the upper one cut away to a figure; each pattern a tile that repeats from edge to edge, its two tones close to one another
    lime = ["#cdb58b", "#b99f74", "#d9c49d", "#a88f67"]; old = [F(0, 1, f=1, a=1.2, alpha=.3, seed=9), SP(3, 2, g=.008, a=.4, alpha=.35)]; sg = lambda w, L, about, pal=lime: pat(w, w, L + old, "sgraffito: " + about, pal)
    P["sgraffito circles"] = sg(.8, [{"shape": "ring", "r": .4, "w": .045, "fill": 1, "grid": {"n": [2, 2]}}, {"shape": "petals", "n": 4, "r": .19, "w": .1, "rot": 45, "fill": 1, "grid": {"n": [2, 2]}}, {"shape": "circle", "r": .035, "fill": 1, "grid": {"n": [2, 2]}, "at": [.2, .2]}], "circles that cut one another")
    P["sgraffito lozenge"] = sg(.76, [{"shape": "poly", "n": 4, "r": .27, "fill": 1, "grid": {"n": [2, 2], "offset": .5}}, {"shape": "poly", "n": 4, "r": .2, "fill": 0, "grid": {"n": [2, 2], "offset": .5}}, {"shape": "petals", "n": 4, "r": .13, "w": .06, "fill": 1, "grid": {"n": [2, 2], "offset": .5}}], "lozenges with a leaf in each", ["#c9a98a", "#b28e6e", "#d6bca0", "#9f7f63"])
    P["sgraffito rosettes"] = sg(1.0, [{"shape": "ring", "r": .235, "w": .035, "fill": 1, "grid": {"n": [2, 2]}}, {"shape": "petals", "n": 6, "r": .19, "w": .085, "fill": 1, "grid": {"n": [2, 2]}}, {"shape": "star", "n": 4, "r": .12, "inner": .4, "fill": 1, "grid": {"n": [2, 2]}, "at": [.25, .25]}], "six-leaved roses in rings", ["#d3c19c", "#bda880", "#e0d1b0", "#aa9670"])
    P["sgraffito tracery"] = sg(.96, [{"shape": "circle", "r": .115, "fill": 1, "grid": {"n": [2, 2]}, "at": [a, b]} for a, b in ((.1, 0), (-.1, 0), (0, .1), (0, -.1))] + [{"shape": "poly", "n": 4, "r": .1, "fill": 1, "grid": {"n": [2, 2]}}, {"shape": "circle", "r": .05, "fill": 0, "grid": {"n": [2, 2]}}, {"shape": "circle", "r": .045, "fill": 1, "grid": {"n": [2, 2]}, "at": [.24, .24]}], "quatrefoils, after gothic tracery", ["#cbb794", "#b49e78", "#d8c7a7", "#a08b68"])
    P["sgraffito scales"] = sg(.72, [{"shape": "ring", "r": .18, "w": .035, "fill": 1, "grid": {"n": [2, 2], "offset": .5}}, {"shape": "circle", "r": .06, "fill": 1, "grid": {"n": [2, 2], "offset": .5}}], "rings and dots in quincunx", ["#c9ae92", "#b2957a", "#d5bea5", "#9c8169"])
    P["wall lime"] = pat(4, 4, [F(0, 1, f=2, a=1.3, alpha=.6), F(0, 2, f=5, a=1.1, alpha=.4), SP(3, 2, g=.01, a=.4, alpha=.3)], "lime plaster, brushed and weathered", lime, res=1024)
    P["tile dado"] = pat(.6, .6, [rect(.285, .285, 0, 0, 0, grid={"n": [2, 2]}), {"shape": "petals", "n": 4, "r": .12, "w": .075, "rot": 45, "fill": 2, "grid": {"n": [2, 2]}}, {"shape": "ring", "r": .125, "w": .014, "fill": 3, "grid": {"n": [2, 2]}}, {"shape": "circle", "r": .028, "fill": 4, "grid": {"n": [2, 2]}}, {"shape": "circle", "r": .05, "fill": 3, "grid": {"n": [2, 2]}, "at": [.15, .15]}], "Castilian tiles, blue and ochre on white", ["#e6dfcc", "#bdb39c", "#3f5f93", "#c0893a", "#6d8a5a"], ground=1)
    P["white tiles"] = pat(.6, .6, [rect(.144, .144, 0, 0, 0, vary=.04, grid={"n": [4, 4]})], "white glazed tiles", ["#e9e5da", "#bfb8a8"], ground=1)
    # the drawings on the panels: the arches in elevation, the town's plan with the line, how the stones are laid
    A = [rect(4.6, .5, 0, -.5, 3)]
    for i in range(14):
        x = -2.11 + .325 * i; A += [rect(.07, .62, x, -.18, 1), rect(.055, .3, x, .3, 1)]
        if i < 13: A += [{"shape": "ring", "r": .163, "w": .05, "fill": 1, "at": [x + .1625, y], "clip": {"shape": "rect", "w": .33, "h": .2, "at": [x + .1625, y + .1]}} for y in (.02, .38)]
    P["panel elevation"] = pat(4.6, 1.5, [F(0, 4, f=2, a=.8, alpha=.5), *A, rect(4.3, .07, 0, .56, 1), rect(4.3, .05, 0, .19, 1), rect(1.4, .03, -1.4, .69, 2), rect(4.6, .02, 0, -.27, 2)], "the double arches in elevation", ["#e9e2d0", "#8d7f6b", "#a5402f", "#c9bb9a", "#ded4bc"], res=1024)
    P["panel map"] = pat(2.1, 1.5, [F(0, 3, f=2, a=.8, alpha=.5), *[rect(.17 + .05 * (i * 7 % 3), .13 + .04 * (i * 5 % 3), -.85 + .29 * (i % 7), -.5 + .26 * (i // 7), 1, rot=i * 37 % 30, vary=.1) for i in range(35)], {"shape": "line", "from": [-.95, .55], "to": [-.3, -.02], "stroke": 2, "width": .035}, {"shape": "line", "from": [-.3, -.02], "to": [.95, -.42], "stroke": 2, "width": .035}, rect(.7, .04, -.6, .68, 4)], "a plan of the town with the aqueduct's line", ["#ece6d6", "#cdbfa3", "#b0452f", "#dcd2ba", "#5d5344"], res=1024)
    P["panel stonework"] = pat(2.1, 1.5, [F(0, 3, f=2, a=.8, alpha=.5), *[rect(.36 + .06 * ((i + j) % 2), .2, -.42 + .44 * i + .2 * (j % 2) - .1, -.55 + .22 * j, 1, r=.03, vary=.1) for j in range(5) for i in range(3)], {"shape": "circle", "r": .02, "fill": 4, "grid": {"n": [5, 7]}}, rect(.8, .04, -.45, .66, 4), {"shape": "line", "from": [.8, .6], "to": [.8, -.6], "stroke": 2, "width": .02}], "how the dry blocks are laid and lifted", ["#ece6d6", "#a89b86", "#b0452f", "#dcd2ba", "#5d5344"], res=1024)
    for i, (sky, hill, wall) in enumerate((("#b9c6cf", "#8d9169", "#c9ae83"), ("#d9c8a0", "#a88a5a", "#8f6f4d"), ("#c5cdd0", "#7d8a6a", "#b98a63"))):
        P[f"picture {i + 1}"] = pat(.85, .6, [F(0, 5, f=2, a=1, alpha=.5), {"shape": "ellipse", "rx": .5, "ry": .2, "fill": 1, "at": [-.15 + .2 * i, -.22]}, {"shape": "ellipse", "rx": .45, "ry": .16, "fill": 3, "at": [.25 - .1 * i, -.28]}, *[rect(.12, .14 + .03 * (j % 2), -.25 + .13 * j, -.06 + .02 * (j % 3), 2, vary=.12) for j in range(4)], *[rect(.12, .03, -.25 + .13 * j, .03 + .02 * (j % 3), 4) for j in range(4)], F(0, 1, f=6, a=1, alpha=.2)], "a small view of the country", [sky, hill, wall, "#6f7650", "#8a4f38", "#e8e2d2"])
    return {f"segovia {k}": v for k, v in P.items()}


GR = {"granite 1": ["#bab1a2", "#a89f91", "#cac1b2", "#827a6e", "#bfae90"], "granite 2": ["#c2b7a3", "#b0a591", "#d1c7b4", "#8a806f", "#c9b38c"], "granite 3": ["#aea69a", "#9c9488", "#beb6aa", "#787166", "#b3a48a"], "granite 4": ["#c9b99b", "#b7a789", "#d7c8ac", "#8f8168", "#cfb485"]}


def rules(role):
    R = []
    if role.get("granite step"): R += [{"parts": sorted(role["granite step"]), "surface": "wall", "above": 0, "pattern": "stone/ashlar", "palette": ["#a99f8f", "#998f80", "#b8ae9e", "#7c7366"], "scale": .7}]
    if role.get("granite flags"): R += [{"parts": ["roof terrace"], "surface": "ceiling", "pattern": "painted/segovia wall lime", "palette": ["#e5dcc6", "#d8cdb4", "#eee7d6", "#c4b799"]}]
    def add(r, pattern=None, palette=None, **k):
        if role.get(r): R.append({"parts": sorted(role[r]), **({"pattern": pattern} if pattern else {}), **({"palette": palette} if palette else {}), **k})
    dark = lambda pal, k=.86: ["#" + "".join(f"{round(int(c[i:i + 2], 16) * k):02x}" for i in (1, 3, 5)) for c in pal]
    if role.get("granite 1"):
        for r, pal in GR.items(): R.append({"parts": ["coping blocks " + "abcd"[int(r[-1]) - 1]], "pattern": "painted/segovia granite", "palette": dark(pal, .84), "_about": "the top, darker with lichen and rain"})
    for r, pal in GR.items(): add(r, "painted/segovia granite", pal)
    add("granite joint", "painted/segovia granite", ["#7a7265", "#6b6458", "#898072", "#554f46", "#7d6f55"]); add("tong hole", color="#37322b", accent="#2a2621", pat="plaster"); add("lime bed", "painted/segovia lime bed")
    for r, k, pal in (("granite trim", 1.0, None), ("granite low", .9, None), ("granite step", 1.02, None)): add(r, "painted/segovia granite", dark(["#ada596", "#9a9183", "#bfb7a8", "#756e63", "#b8a585"], k), scale=.7)
    add("granite wall", "stone/ashlar", ["#ada393", "#9d9384", "#bdb3a3", "#7f7669"], scale=.8)
    add("granite flags", "floors/flagstones", ["#a69e91", "#958d80", "#b5ada0", "#6e675c"]); add("setts", "floors/sampietrini", ["#8e8980", "#7d7870", "#9d978d", "#5f5a52"]); add("cobbles", "stone/pebbles", ["#ab9f88", "#978b74", "#bdb29b", "#7a705d"]); add("white line", color="#d8d5cb", accent="#bdb9ae", pat="plaster")
    add("rubble wall", "painted/segovia town wall", ["#b3a07d", "#a28f6c", "#c1ae8a", "#8d7a5a", "#a08a68"]); add("town wall", "painted/segovia town wall", ["#bda985", "#ad9873", "#cbb894", "#96825f", "#a08a68"]); add("town wall top", "painted/segovia town wall", ["#b7a27d", "#a6916c", "#c5b18c", "#907c5a", "#a08a68"]); add("vault stone", "painted/segovia town wall", ["#b9ab93", "#a99b82", "#c8baa2", "#94866d", "#a08a68"])
    for k in ("circles", "lozenge", "rosettes", "tracery", "scales"): add(f"sgraffito {k}", f"painted/segovia sgraffito {k}", None, whole=True)
    PL = {"plaster ochre": ["#cfa766", "#bd9455", "#dbb87c", "#a98350"], "plaster rose": ["#c99a7f", "#b7876d", "#d6ad95", "#a3765f"], "plaster pale": ["#d6c7a6", "#c5b592", "#e1d5b9", "#ac9c7b"], "plaster strip": ["#d8c7a2", "#c8b58e", "#e3d5b5", "#b09d78"], "lime plaster out": ["#d3bd8c", "#c2ab79", "#decb9f", "#a89265"], "lime plaster": ["#e5dcc6", "#d8cdb4", "#eee7d6", "#c4b799"], "white wash": ["#ebe6da", "#ddd6c7", "#f3efe6", "#c9c0ae"], "parchment": ["#dbc9a0", "#c9b588", "#e6d8b6", "#ad986c"]}
    for r, pal in PL.items(): add(r, "painted/segovia wall lime", pal)
    add("house brick", "stone/brick", ["#bb8d76", "#aa7c65", "#caa08a", "#cfc0a6"]); add("brick", "stone/brick", ["#b98b74", "#a87a63", "#c89e88", "#cfc0a6"]); add("oven brick", "stone/brick", ["#a4583d", "#8f4a32", "#b86d50", "#cbbba0"]); add("chimney", "stone/brick", ["#a8705a", "#956049", "#b9836c", "#c2b094"])
    add("roof tiles", "roofs/coppi", ["#a86e54", "#8c5541", "#bd8a70", "#6f4232"]); add("ridge tiles", color="#a9775f", accent="#8a5a45", pat="plaster"); add("terracotta", "floors/terracotta", ["#b57a5b", "#a66d4f", "#c28a6b", "#cdb99a"]); add("tile dado", "painted/segovia tile dado", None, align="part"); add("white tiles", "painted/segovia white tiles", None, align="part")
    add("frieze", "painted/segovia sgraffito circles", ["#d3bf98", "#bfa67c", "#decba6", "#ad946a"], align="part", whole=True)
    for r in ("panel elevation", "panel map", "panel stonework", "picture 1", "picture 2", "picture 3"): add(r, f"painted/segovia {r}", None, align="part", whole=True)
    add("oak", "timber/wood", ["#8f6b48", "#83603f", "#9c7752", "#735236"], scale=.5); add("dark oak", "timber/wood", ["#573e2b", "#4d3625", "#634834", "#402c1d"], scale=.5); add("oak panel", "timber/panelling", ["#86603c", "#6d4c2c", "#9a734b", "#4f3620"], align="part"); add("floor boards", "timber/planks", ["#8f6a45", "#7a5836", "#a47d56", "#523a23"]); add("street door", "timber/wood", ["#4d3a2a", "#3f2e20", "#5d4836", "#2b1f15"]); add("window frame", "timber/wood", ["#5a4331", "#4a3627", "#6b523e", "#35261a"])
    for r, c, a, p in (("window glass", "#3c464c", "#59666d", "metal"), ("ember", "#e8702a", "#c23c12", "plaster"), ("soot", "#2b2622", "#1c1815", "plaster"), ("lantern", "#f1e2b4", "#dcc78c", "plaster"), ("ink", "#33302b", "#25221e", "plaster"), ("red letters", "#9c2f24", "#7c231a", "plaster"), ("glassware", "#c9d6d8", "#aebfc2", "metal"), ("ware", "#efeadd", "#d6cfbd", "plaster"), ("clay", "#a55f3c", "#8a4b2d", "plaster"), ("roast", "#a8622c", "#7f421a", "plaster"), ("oven clay", "#c99e72", "#b0855a", "plaster"), ("cane", "#c9a566", "#a98548", "grooves"), ("steel", "#9aa0a2", "#7c8284", "metal"), ("bottle green", "#3f5a3a", "#2c4028", "metal"), ("bottle dark", "#3a2520", "#271714", "metal"), ("book 0", "#8f3b30", "#e9e2d0", "plaster"), ("book 1", "#38566f", "#e9e2d0", "plaster"), ("book 2", "#c8a45a", "#e9e2d0", "plaster"), ("book 3", "#d9d2c0", "#9b9382", "plaster"), ("water", "#4f6f70", "#3d5a5c", "metal")): add(r, color=c, accent=a, pat=p)
    add("clear glass", color="#bcd0d6", accent="#a9c0c8", opacity=.2); add("iron", "materials/metal", ["#34363a", "#26282b", "#484b50", "#1b1c1f"]); add("bronze", "materials/metal", ["#5a4a30", "#46391f", "#76623f", "#3d4a3d"]); add("copper", "materials/metal", ["#b06a3f", "#8f512c", "#cd8a5b", "#6d3c20"])
    add("cloth white", "fabrics/linen", ["#e9e4d8", "#d7d0c0", "#f3efe6"]); add("cloth wine", "fabrics/linen", ["#7e2b33", "#682129", "#93404a"]); add("canvas", "fabrics/linen", ["#e8e1d0", "#d5ccb7", "#f2ecdf"])
    add("bark", "timber/bark", ["#6d5a47", "#584735", "#836f5a"])
    for r, pal in (("foliage", ["#5d7341", "#4b6034", "#748a55", "#3c4d2a"]), ("foliage pine", ["#4f6540", "#3f5432", "#647a52", "#334428"]), ("foliage cypress", ["#3f5636", "#33482b", "#51694a", "#283a22"]), ("hedge", ["#4d6636", "#3f562b", "#627c48", "#314423"]), ("flower bed", ["#6b5640", "#5a4733", "#7e684e", "#483827"])): add(r, "painted/segovia foliage", pal)
    add("lawn", "painted/segovia lawn")
    for r, pal in (("foliage light", ["#6e8148", "#5b6f3a", "#889a5d", "#47592d"]), ("broom", ["#7d8547", "#69733a", "#a39a4e", "#525c2e"]), ("leaves", ["#5a7a3c", "#4a6830", "#729150", "#3b5426"])): add(r, "painted/segovia foliage", pal)
    add("straw", "painted/segovia dry grass", ["#b0a470", "#9d935e", "#c2b685", "#85794c", "#b8a56c"]); add("tuft green", "painted/segovia dry grass", ["#8f9656", "#7b8447", "#b0ab70", "#646c38", "#bfae72"]); add("trodden earth", "painted/segovia granite", ["#b7a37f", "#a5916d", "#c6b492", "#8d7a59", "#b89a68"])
    add("wolf bronze", "painted/segovia granite", ["#7d7150", "#626b51", "#9b8a5e", "#4c6156", "#728269"], scale=.35)
    for r, c, a in (("flower violet", "#7d5a9c", "#5f417c"), ("flower white", "#f0ead8", "#d9cfae"), ("flower red", "#b8323a", "#8e2229"), ("flower yellow", "#dfb23c", "#bb8c24")): add(r, color=c, accent=a, pat="plaster")
    add("statue", "stone/plaster", ["#c9bfa8", "#b9ae96", "#d8cfba", "#a0957e"])
    return R


ABOUT = ("The Aqueduct of Segovia (about AD 112), as it stands in 2026: the whole monumental stretch from the settling house of San Gabriel to the Plaza de Avendano, 776 m and 167 arches, 44 of them in two "
         "tiers over the Azoguejo, 28.1 m high, granite blocks laid dry. Line and ground true (OpenStreetMap; IGN MDT05); bays by stretch after Murguia (1858) and the city's leaflets, 36 of the single arches pointed, rebuilt about 1484-89 "
         "(which ones: inferred). Round it the Azoguejo and the Plaza de la Artilleria, the stairs to the Postigo del Consuelo, the town wall. To go into: the settling house, the visitor centre of 1931, a roast house. "
         "Map data " + ATTR + "; heights (c) Instituto Geografico Nacional de Espana, CC BY 4.0. tools/archgen/segovia_aqueduct.py")
FACTS = {}
SIGNATURE = ("roman arches blocks a", "lower arches blocks a", "late arches blocks a", "pier 1.9 by 2.55 blocks a", "pier 2.1 by 2.75 blocks a", "coping blocks a")


# the order of building where a part's many copies stand at many heights: what carries comes first
RANK = [(-1, "edges of|Plaza |streets? (beside|up|of)|calle|cobble|kerb|pavement|lane|slab band|greens?|Santa Col|zebra|flower beds|trodden|dry patches"), (.1, "pier (1.9|2)|cornice|lower|deck|corner pier|low wall|pier cores"), (.2, "inscription"), (.28, "plinth"), (.29, "upper pier"), (.3, "pier 1.45|niche"), (.35, "impost"), (.4, "(roman|late) arches"), (.5, "(roman|late) spand"), (.6, "coping|corner coping"), (.7, "channel|corner channel"), (.8, "Virgin"),
        (1.5, "tower par"), (1.6, "tower mer"), (2, "(plain-|kitchen-|chopping|inside|bench|cask|desk|settle|cupboard|oven-|bucket|shop-|dining|armchair|coffee-)"), (3, ".*cloths"), (3.1, "plates|glasses|wine jugs|roasting|bottles|terrace cups|boards on"), (3.2, "roast suck|.*sheets|board letters"),
        (2.5, "picture frames"), (2.6, "hams|iron wheels|hanging lamps|balcony slabs|jugs|copper"), (2.7, "lamp |street lan|balcony rails|bracket|street lamps|casement|shop frames|shop panes")]


def write(Y, g, extra):
    pats = patterns(); path = os.path.join(ROOT, "assets/patterns/painted.json"); text = open(path).read()      # (as pena_paint.write)
    text = re.sub(r',\n    "segovia [^"]*": \{"size".*', lambda m: "," if m.group().endswith(",") else "", text); text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text); end = re.search(r"\s*\}\s*\}\s*$", text)
    text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]; json.loads(text); open(path, "w").write(text)
    D = Doc(); near = lambda x, z: min([line_dist((x, z), g.line)] + [poly_dist((x, z), P) for P in g.near])
    def kind(x, z, slope): return "none" if near(x, z) > 73 else extra.get("kind", lambda *a: "grass")(x, z, slope, near(x, z))
    got = ground_parts(D.add, g.coarse, g.fine, kind, 0, prefix="ground", walked=True, about="the ground from the IGN's 5 m height model, falling to the world's ground beyond the strip that is modelled")
    for n in got.pop("none", []): D.parts.pop(n); D.build.remove(n)
    for n in D.parts: D.parts[n]["at"] = [[*[r4(v) for v in (SHIFT[0], 0, SHIFT[1])], 0]]
    foot = lambda p: (min(p[1]["verts"][1::3]) if p[1]["type"] == "mesh" else 0) + min(a[1] for a in p[1]["at"])
    rank = lambda p: next((v for v, k in RANK if re.match(k, p[0])), 0); P_ = [(*p, foot(p)) for p in Y.parts] + [(n, d, None, 0) for n, d in extra["items"]]
    for n, d, about, _ in sorted(P_, key=lambda p: (rank(p), p[3])): D.add(n, d, about)
    doors = extra["doors"]
    if doors: D.add("doors", {"type": "marker", "role": "door", "at": [d[0] for d in doors], "data": {"w": [r4(d[1]) for d in doors], "h": [r4(d[2]) for d in doors]}})
    f = "assets/architecture/segovia-aqueduct.json"
    D.write(f, "Aqueduct of Segovia", ABOUT, params={"detail": 4, "footW": 780, "footD": 516}, site={"origin": True}, railing=False, era="about AD 112", region="Spain, Segovia", signature=[n for n in SIGNATURE if n in D.parts], facts=FACTS)
    f = os.path.join(ROOT, f); t = re.sub(r"\[\s+(-?[\d.][^\[\]{}\"]*?)\s+\]", lambda m: "[" + re.sub(r",\s+", ",", m[1]) + "]", open(f).read()); open(f, "w").write(re.sub(r"(\d)\.0(?=[,\]])", r"\1", t))
    write_json("assets/finishes/segovia-aqueduct.json", {"name": "Aqueduct of Segovia", "building": "architecture/segovia-aqueduct", "_about": "Segovia (tools/archgen/segovia_aqueduct.py): granite laid dry, grey to warm ochre, block by block; the channel's brown lime; round the plaza sgraffito plaster, brick and timber.", "stone": {"color": "#a39a8b", "accent": "#857c6e", "pat": "ashlar"}, "rules": [{"parts": ["ground grass"], "pattern": "painted/segovia dry grass"}, *rules(Y.role)]})
    write_json("assets/doors/segovia-aqueduct.json", {"name": "Aqueduct of Segovia", "building": "segovia-aqueduct", "_about": "dark boarded leaves; the visitor centre's of glass", "doors": [{"markers": True, "near": [[d[0][0], d[0][2]] for d in doors if d[3] == k], **look} for k, look in extra.get("looks", {}).items() if any(d[3] == k for d in doors)]})
    index_add(("Architecture", "architecture/segovia-aqueduct"), ("Finishes", "finishes/segovia-aqueduct"), ("Doors", "doors/segovia-aqueduct")); print("json", os.path.getsize(f) // 1000, "kB", "doors", len(doors))
