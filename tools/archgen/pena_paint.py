"""PENA PALACE (pena_palace.py): its colours -- limewash weathered in broad patches, the tiles of 14 cm, papers and stucco in the Moorish taste -- and the files written."""
import json
import math
import os
import re
import subprocess
from kit import ROOT, Doc, index_add, r4, write_json

ATTR = "(c) OpenStreetMap contributors, ODbL"
F = lambda *c, f=2, a=1.2, **k: {"field": "cloud", "colors": list(c), "freq": f, "amount": a, **k}
SP = lambda *c, g=.006, a=.5, **k: {"field": "speckle", "colors": list(c), "grain": g, "amount": a, **k}
rect = lambda w, h, x=0, y=0, fill=1, **k: {"shape": "rect", "w": w, "h": h, "at": [x, y], "fill": fill, **k}


def pat(w, h, layers, about, pal, ground=0, res=512): return {"size": [w, h], "palette": pal, "ground": ground, "res": res, "_about": about, "layers": layers}


def limewash(pal, about): return pat(7.0, 7.0, [F(0, 2, f=2, a=1.5), F(0, 1, f=5, a=1.3, alpha=.4), F(3, 1, f=11, a=1.1, alpha=.12), SP(1, 2, g=.012, a=.35, alpha=.35)], about, pal, res=1024)


def tile(layers, pal, about, s=.14, n=2):
    """a tile set n by n, each a shade off its neighbour, a fine joint round it"""
    T = [rect(s - .003, s - .003, 0, 0, 0, vary=.07, grid=[n, n])]
    for l in layers: T.append({**l, "grid": [n, n]})
    return pat(r4(s * n), r4(s * n), T, about, pal, ground=4)


def patterns():
    C = lambda r, f, x=0, y=0, **k: {"shape": "circle", "r": r, "fill": f, "at": [x, y], **k}
    dia = lambda w, f, **k: {"shape": "rect", "w": w, "h": w, "rot": 45, "fill": f, **k}
    P = {"red": limewash(["#a9473b", "#9a3d33", "#b95a4a", "#86493f"], "the old monastery's red limewash, weathered in broad patches"),
         "yellow": limewash(["#e6b242", "#dba433", "#efc263", "#c39a4c"], "the New Palace's yellow limewash"),
         "cream": pat(4, 4, [F(0, 2, f=2), F(0, 1, f=6, alpha=.3)], "a room's limewash", ["#ece2cb", "#e2d6bb", "#f4ecd9", "#d6c9ab"]),
         "grey": pat(3.2, 2.4, [{"shape": "rect", "w": .56, "h": .37, "r": .05, "fill": 0, "vary": .13, "grid": {"n": [5, 6], "offset": .5}}, {"shape": "rect", "w": .3, "h": .2, "r": .05, "fill": 2, "vary": .1, "alpha": .6, "grid": {"n": [3, 5], "offset": .37}}, F(1, 3, f=2, alpha=.35), SP(1, 2, g=.01, alpha=.5)], "granite blocks, roughly squared", ["#a39f94", "#7d7a70", "#b9b5a8", "#8a8f7c"], ground=1, res=1024),
         "violet tile": tile([dia(.092, 1), dia(.066, 2), C(.02, 3), {"shape": "circle", "r": .02, "fill": 3, "at": [.07, .07]}], ["#7d7fae", "#5c6096", "#a5a6cb", "#e6e3ee", "#c9c7d2"], "the tiles of the New Palace's front: blue-violet, a diamond in each"),
         "blue tile": tile([{"shape": "petals", "n": 4, "r": .058, "inner": .012, "w": .022, "fill": 1}, C(.014, 3), {"shape": "ring", "r": .034, "w": .005, "fill": 2, "at": [.07, .07]}], ["#eceae2", "#33589c", "#6f8fc7", "#d9b24c", "#cfcbc0"], "blue and white tiles, a flower of four petals"),
         "hispano tile": tile([{"shape": "star", "n": 8, "r": .06, "inner": .7, "fill": 1}, {"shape": "star", "n": 8, "r": .035, "inner": .6, "rot": 22.5, "fill": 0}, C(.013, 3), dia(.05, 2, at=[.07, .07]), dia(.024, 0, at=[.07, .07])], ["#e6dfc9", "#2f6b4d", "#2f5a94", "#a9662c", "#cfc6ae"], "Hispano-Moresque relief tiles of about 1500: stars in green, blue and honey"),
         "carpet tile": pat(.56, .56, [rect(.137, .137, 0, 0, 0, vary=.06, grid=[4, 4]), {"shape": "ring", "r": .2, "w": .035, "fill": 1}, {"shape": "petals", "n": 8, "r": .16, "inner": .03, "w": .035, "fill": 2}, {"shape": "circle", "r": .04, "fill": 3}, {"shape": "petals", "n": 4, "r": .1, "inner": .02, "w": .04, "fill": 1, "at": [.28, .28]}, {"shape": "circle", "r": .03, "fill": 3, "at": [.28, .28]}, *[{"shape": "circle", "r": .022, "fill": 1, "at": [x, y]} for x, y in ((.28, .1), (.28, -.1), (.1, .28), (-.1, .28))]], "carpet tiles of the 17th century: blue and yellow on white, four by four to the figure", ["#e9e6da", "#2f5796", "#d6a83f", "#e0b64e", "#c9c5b6"], ground=4),
         "green tile": tile([dia(.098, 1), C(.024, 2), C(.03, 3, .07, .07)], ["#e9e5d6", "#3f8062", "#d9b24c", "#35608f", "#c9c5b6"], "green and white tiles"),
         "kitchen tile": tile([], ["#f0ede4", "#e4e0d4", "#faf8f2", "#d0ccbf", "#c6c2b6"], "plain white tiles", n=4),
         "terrace floor": pat(.8, .8, [rect(.394, .394, .2, .2, 1, vary=.09), rect(.394, .394, -.2, -.2, 1, vary=.09), rect(.394, .394, -.2, .2, 0, vary=.09), rect(.394, .394, .2, -.2, 0, vary=.09), F(0, 2, f=2, alpha=.2)], "terracotta and pale stone laid as a chequer", ["#cfc3a8", "#b2684a", "#ddd3bc", "#9d9482"], ground=3),
         "dome tile": tile([{"shape": "circle", "r": .06, "fill": 1}], ["#e0ab3a", "#d49c2e", "#eec15a", "#b98a36", "#c89738"], "the great dome's yellow tiles", s=.3),
         "clock": pat(2.8, 2.8, [F(0, 2, f=2, alpha=.5)], "the clock's white face", ["#efeadd", "#ddd6c4", "#f8f4ea", "#c9c1ac"]),
         "turf": pat(9, 9, [F(0, 1, f=3, a=1.5), F(0, 2, f=8, a=1.3, alpha=.5), SP(1, 2, 3, g=.03, a=.5, alpha=.7)], "the hill's floor: moss, ivy and fallen leaves", ["#566b38", "#45582d", "#6d7a42", "#6b5a3a"], res=1024),
         "leaf": pat(1.6, 1.6, [F(0, 1, f=4, a=1.6), SP(1, 2, 3, g=.035, a=.8, alpha=.8)], "leaves in light and shade", ["#4c6a34", "#38522a", "#668444", "#2c4222"]),
         "setts": pat(1.1, 1.1, [{"shape": "rect", "w": .098, "h": .098, "r": .02, "fill": 0, "vary": .16, "grid": {"n": [10, 10], "offset": .5}}, F(1, 2, f=2, alpha=.25)], "granite setts of 10 cm", ["#918c80", "#6f6b61", "#a8a294", "#5b574e"], ground=3)}
    line = lambda pts, w, f, **k: {"shape": "spline", "points": [[r4(a), r4(b)] for a, b in pts], "w": w, "fill": f, **k}
    E = lambda rx, ry, x, y, f, **k: {"shape": "ellipse", "rx": rx, "ry": ry, "at": [x, y], "fill": f, **k}
    P["landscape"] = pat(1.15, .8, [rect(1.15, .5, 0, .2, 0), F(0, 1, f=2, a=1.3, alpha=.6), E(.5, .16, -.3, .0, 2), E(.6, .2, .35, -.02, 2, alpha=.8), rect(1.15, .3, 0, -.27, 3), E(.45, .1, .2, -.2, 4), E(.13, .16, -.36, .02, 5), E(.1, .13, -.24, -.02, 5), rect(.02, .14, -.35, -.16, 6), E(.1, .012, .1, -.24, 1), SP(3, 4, 5, g=.012, a=.4, alpha=.25)], "a landscape in oils", ["#a9bccb", "#dcd8c6", "#7f8fa0", "#6f7a48", "#8d8a50", "#3f4f30", "#4a3626"])
    P["seapiece"] = pat(1.0, .65, [rect(1.0, .4, 0, .15, 0), F(0, 1, f=2, a=1.4, alpha=.6), rect(1.0, .3, 0, -.18, 2), E(.4, .015, -.1, -.12, 1, alpha=.6), E(.5, .015, .15, -.22, 3), E(.13, .03, .12, -.05, 4), rect(.012, .26, .1, .09, 4), {"shape": "rect", "w": .11, "h": .16, "at": [.16, .1], "fill": 5}, rect(.08, .12, .05, .07, 5), SP(2, 3, g=.01, a=.4, alpha=.3)], "a ship at sea, as King Carlos painted them", ["#b9c6cc", "#e4dcc4", "#4d6f80", "#7f9da5", "#3a2c22", "#e9dfc6"])
    P["portrait"] = pat(.72, .95, [F(0, 1, f=2, a=1.2), E(.26, .3, 0, -.4, 2), E(.055, .1, 0, -.02, 3), E(.1, .13, 0, .12, 3), E(.115, .09, 0, .2, 4), E(.03, .1, -.1, .13, 4), E(.03, .1, .1, .13, 4), E(.013, .008, -.035, .13, 4), E(.013, .008, .035, .13, 4), E(.024, .008, 0, .055, 6), E(.012, .03, 0, .1, 3), E(.09, .05, 0, -.13, 5), SP(0, 1, g=.01, a=.4, alpha=.2)], "a portrait in oils", ["#3c342a", "#54483a", "#5b2a30", "#d3a988", "#3a2719", "#e9e0cd", "#a85a4c"])
    P["still life"] = pat(.75, .55, [F(0, 1, f=2, a=1.2), rect(.75, .2, 0, -.19, 2), E(.07, .1, -.1, -.04, 3), E(.09, .08, -.12, .1, 4), E(.06, .06, -.02, .13, 5), E(.05, .05, -.2, .14, 6), E(.055, .05, .12, -.1, 6), E(.05, .05, .2, -.11, 4), SP(0, 1, g=.01, a=.4, alpha=.2)], "flowers and fruit", ["#3a3428", "#564c38", "#7a5a3a", "#8fa3ad", "#b8493f", "#e2c7b4", "#d3a13c"])
    for w, n in ((4.7, 3), (4.1, 3)):      # (the Arab Room: arcades painted one behind another, by Paolo Pizzi 1854)
        L = [F(0, 1, f=3, a=1.1)]; e = w / n
        for i in range(n):
            x = r4(-w / 2 + e * (i + .5)); L += [rect(e * .74, 1.5, x, -.75, 2), {"shape": "circle", "r": r4(e * .40), "at": [x, .15], "fill": 2}, rect(e * .5, 1.35, x, -.8, 3), {"shape": "circle", "r": r4(e * .28), "at": [x, -.05], "fill": 3}, rect(e * .3, 1.2, x, -.85, 4), {"shape": "circle", "r": r4(e * .17), "at": [x, -.2], "fill": 4}, rect(e * .5, .12, x, -1.5, 5), rect(e * .74, .1, x, -1.62, 1),
                {"shape": "ring", "r": r4(e * .43), "w": .05, "at": [x, .15], "fill": 5}, {"shape": "ring", "r": r4(e * .29), "w": .03, "at": [x, -.05], "fill": 6}, *[rect(.05, 1.35, r4(x + s * e * .25), -.8, 0) for s in (-1, 1)], {"shape": "star", "n": 8, "r": .11, "inner": .6, "at": [r4(x), .95], "fill": 6}, {"shape": "star", "n": 8, "r": .055, "inner": .6, "at": [r4(x), .95], "fill": 0}]
        for i in range(n + 1): x = r4(max(-w / 2 + .05, min(w / 2 - .05, -w / 2 + e * i))); L += [rect(.13, 1.75, x, -.75, 0), rect(.03, 1.75, r4(x + .04), -.75, 1), rect(.22, .16, x, .18, 5), rect(.2, .12, x, -1.62, 5)]
        L += [rect(w, .06, 0, .68, 6), rect(w, .06, 0, 1.25, 6), rect(w, .34, 0, -1.83, 7), *[{"shape": "star", "n": 8, "r": .1, "inner": .7, "at": [r4(-w / 2 + .3 * (j + .5)), -1.83], "fill": 5} for j in range(int(w / .3))], rect(w, .62, 0, 1.66, 1, alpha=.6), *[{"shape": "petals", "n": 8, "r": .17, "inner": .05, "w": .05, "at": [r4(-w / 2 + w / 9 * (j + .5)), 1.62], "fill": 5 if j % 2 else 6} for j in range(9)], F(0, 1, f=6, a=1.2, alpha=.14)]
        P[f"arab arcade {'long' if w > 4.5 else 'short'}"] = pat(w, 4.0, L, "the Arab Room's walls: arcades painted one behind another", ["#e2d3b2", "#cdb88f", "#b89a72", "#927a62", "#7f8f98", "#a8654a", "#5a7a78", "#8b6a52"], res=1024)
    return {f"pena {k}": v for k, v in P.items()}


ARAB_LONG = (1, 3)


def rules(role):
    R = []
    def add(r, pattern=None, palette=None, **k):
        if not role.get(r): return None
        d = {"parts": list(role[r]), **({"pattern": pattern} if pattern else {}), **({"palette": palette} if palette else {}), **k}; R.append(d)
    p = lambda n: f"painted/pena {n}"
    for r, n in (("red wall", "red"), ("yellow wall", "yellow"), ("gate yellow", "yellow"), ("tunnel wall", "cream"), ("tunnel vault", "cream"), ("plaster cream", "cream"), ("plaster ground", "cream"), ("ceiling plain", "cream"), ("cloister wall", "cream"), ("chapel wall", "cream"), ("kitchen wall", "cream"), ("grey wall", "grey"), ("rock foot", "grey"), ("stone foot", "grey"),
                 ("violet tile", "violet tile"), ("blue tile", "blue tile"), ("azulejo dado", "blue tile"), ("passage tile", "green tile"), ("tile panel", "blue tile"), ("cloister tile", "hispano tile"), ("chapel tile", "carpet tile"), ("tile parapet", "green tile"), ("kitchen tile", "kitchen tile"), ("terrace tile", "terrace floor"), ("garth tile", "green tile"), ("bath tile", "blue tile"), ("dome tiles", "dome tile"),
                 ("dial", "clock"), ("hill", "turf"), ("foliage dark", "leaf"), ("cobbles", "setts"), ("yard stone", "setts")): add(r, p(n))
    add("bath wall", p("kitchen tile"), ["#d9e2dc", "#c9d6cf", "#e8eee9", "#b4c4bc", "#b9c6be"])
    add("plum wall", p("cream"), ["#8a5a68", "#7d4f5d", "#976775", "#6d4450"]); add("passage wall", p("cream"), ["#d9b98a", "#cfac79", "#e4c89c", "#bf9b69"]); add("foliage gloss", p("leaf"), ["#2f5a34", "#234827", "#4c7a49", "#1b381f"]); add("foliage cypress", p("leaf"), ["#2f4a30", "#233a25", "#42603d", "#1b2e1d"]); add("fern", p("leaf"), ["#6b9140", "#54772f", "#86ab56", "#456326"]); add("agave", p("leaf"), ["#7f9a82", "#6a866f", "#9ab39a", "#56705c"])
    ST = ["#d8ccb2", "#c8bb9e", "#e4dac4", "#aca085"]; GR = ["#c9c0ab", "#b3aa94", "#d8d0bd", "#938b77"]
    for r in ("stone trim", "stair stone", "carved stone", "stone walk", "stone wall", "reveal", "threshold"): add(r, "stone/plaster", ST if r != "stair stone" else GR)
    add("stone quoin", "stone/plaster", GR); add("gate stone", "stone/plaster", ["#c6b48f", "#b3a07a", "#d6c6a4", "#93835f"]); add("coral stone", "stone/plaster", ["#cdbd9c", "#b8a785", "#ddd0b3", "#96866a"]); add("triton", "stone/plaster", ["#c9ba9a", "#b6a684", "#d9ccb0", "#92836a"]); add("dome rib", "stone/plaster", ST); add("melon dome", p("dome tile"), ["#d7cdb6", "#c9bea5", "#e5ddca", "#aea58d", "#b9ae96"])
    for r in ("pierced", "stucco trim", "dado rail"): add(r, "stone/plaster", ["#eee6d3", "#e2d8c1", "#f6f0e2", "#cfc4aa"])
    # the stucco in the Moorish taste: relief in tones close to the ground
    for r, n, pal, s in (("stucco hall", "star8 strap", ["#eadfc6", "#e0d3b6", "#f3ead6", "#d3c4a4"], .7), ("stucco frieze", "arabesque", ["#efe5cf", "#dfd0b0", "#cdb98f", "#f6efdd"], .7), ("stucco rose", "rosette 8", ["#ecd9cb", "#dfc7b7", "#f5e9df", "#cdaf9d"], .8), ("stucco lace", "arabesque double", ["#ebe2cf", "#dccfb4", "#f5eedf", "#cabb9b"], .9),
                         ("stucco dining", "star arabesque", ["#eee2cc", "#e0d0b2", "#f6eedc", "#cfbd9a"], .8), ("stucco star", "star12 strap", ["#dfe0cf", "#cfd1bb", "#eff0e2", "#bcbfa5"], .8), ("stucco moorish", "star8 strap", ["#e9dcc0", "#d9c69f", "#c9a86a", "#f4ecd9"], .9)): add(r, f"ornament/{n}", pal + pal[:2], scale=s)
    for i in (1, 2, 3, 4): add(f"arab wall {i}", p(f"arab arcade {'long' if i in ARAB_LONG else 'short'}"), whole=True, align="part")
    add("stag wall", p("cream"), ["#e2d2b0", "#d6c49f", "#ecdfc4", "#c6b38c"])
    for r, n, pal in (("paper olive", "damask", ["#7f8058", "#8a8b63", "#a89c62"]), ("paper gold", "damask", ["#c4a262", "#cdae72", "#e3cb94"]), ("paper damask red", "damask", ["#8c3532", "#97403b", "#b98a52"]), ("paper damask green", "damask", ["#52705a", "#5d7b64", "#a3a46e"])): add(r, f"fabrics/{n}", pal, scale=2.6)
    add("paper stripe", "fabrics/stripes", ["#d9cfb4", "#c7b78f", "#b7a67c"], scale=2.4); add("paper lozenge", "fabrics/lozenge", ["#9fb0b4", "#8fa1a6", "#d8d2b8"], scale=4)
    add("wood dado", "timber/panelling", "walnut", align="part"); add("door case", "timber/wood", ["#6a4a30", "#7d5a3b", "#5a3e28", "#8f6b48"]); add("sash", "timber/wood", ["#ece6d8", "#e0d9c8", "#f4efe4", "#cfc7b3"])
    add("boards", "timber/boards", "chestnut"); add("parquet", "timber/herringbone", "oak"); add("parquet star", "timber/basket parquet", "walnut"); add("marble floor", "floors/octagon and dot", "marble-bw", scale=1.5); add("chapel floor", "floors/checker diagonal", ["#e6dfd0", "#6b6a66", "#8f8a7e", "#cfc7b6"], scale=.5); add("stag floor", "floors/star and cross", ["#c9b48c", "#8a4a34", "#d9c9a6", "#5d5a50", "#a88f63"])
    add("tile floor", "floors/checker", ["#d9cdb2", "#a8583c", "#8f8674", "#c9bb9d"], scale=.33); add("kitchen floor", "floors/flagstones", ["#a9a498", "#97928a", "#8a857b", "#b9b4a8"], scale=.6); add("flags", "floors/flagstones", ["#b9b0a0", "#a79e8e", "#948c7d", "#c9c1b1"], scale=.7); add("terracotta", "floors/terracotta", "terracotta"); add("roof walk", "floors/terracotta", "terracotta"); add("roof flat", "floors/terracotta", ["#a8745a", "#b57e62", "#98664d", "#c08c70"]); add("core", "stone/plaster", GR)
    add("tile roof", "roofs/coppi", "coppi-terracotta"); add("striped spire", "roofs/onion stripes", None); add("iron", "materials/metal", "iron"); add("gate field", "stone/plaster", ["#c6b48f", "#b3a07a", "#d6c6a4", "#93835f"]); add("flag white", "fabrics/plain", ["#e9e6dc", "#dcd8cc", "#f4f1e8"]); add("flag blue", "fabrics/plain", ["#3f66a8", "#365a98", "#4d74b6"])
    add("granite", "stone/granite", ["#9b988d", "#7f7c71", "#b1aea2", "#6a6d58"], scale=2); add("crag", "stone/granite", ["#8f8d80", "#757367", "#a5a295", "#5f654c"], scale=3); add("bark", "timber/bark", None); add("soil", p("turf"), ["#5a4833", "#4a3b2a", "#6d5a40", "#4d5a30"]); add("camellia bloom", "stone/plaster", ["#c2354a", "#d9566a", "#e8909c", "#a82a3e"])
    add("ceiling hall", "ornament/star8 strap", ["#efe6d0", "#e4d8bd", "#f7f0e0", "#d6c8a8", "#efe6d0", "#e4d8bd"], scale=1.4); add("ceiling lattice", "ornament/star12 square", ["#f0e8d6", "#e2d6bc", "#f8f3e6", "#cfc09c", "#f0e8d6", "#e2d6bc"], scale=1.0); add("ceiling rosette", "ornament/rosette 12", ["#efe7d7", "#dfd4be", "#f8f3e6", "#cbbd9f", "#efe7d7", "#dfd4be"], scale=1.1)
    add("vault web", p("cream"), ["#ece4d2", "#e2d9c4", "#f4eee0", "#d3c8b0"]); add("dark boss", "stone/plaster", ["#6e6250", "#5d5242", "#7f7260", "#4a4034"]); add("palm rib", "stone/plaster", ["#b98f5c", "#a67d4c", "#c9a272", "#8b683e"]); add("deer", "stone/plaster", ["#8a6444", "#785538", "#9a7452", "#5f422b"]); add("antler", "stone/plaster", ["#b9a688", "#a39072", "#cbbb9f", "#8a7859"])
    add("dark wood", "timber/wood", "walnut"); add("gilt", "roofs/gold leaf", ["#c69a45", "#b3873a", "#d9b162", "#8f6a2c"]); add("candle", "stone/plaster", ["#f3ead2", "#e8dcbf", "#faf5e6", "#d8caa8"]); add("bronze figure", "stone/plaster", ["#5c4a38", "#4d3d2e", "#6d5946", "#3b2e22"]); add("skin", "stone/plaster", ["#a8764f", "#9b6b46", "#b5835b", "#855a3a"]); add("robe", "fabrics/damask", ["#8c2f33", "#983b3d", "#c9a050"], scale=.8); add("breeches", "fabrics/plain", ["#d8cba8", "#c9ba93", "#e6dcc0"]); add("niche shade", "stone/plaster", ["#7f6d55", "#73624b", "#8d7b62", "#5f513d"]); add("turban", "stone/plaster", ["#d9c9a2", "#c8b68c", "#e8dbbb", "#a8956c"]); add("alabaster", "stone/plaster", ["#e6dac2", "#d8c9ac", "#f1e8d6", "#bfae8f"]); add("black marble", "stone/marble", ["#2c2c2f", "#3a3a3e", "#55555a", "#1c1c1f"])
    for k, pal in (("red", "carpet-red"), ("blue", "carpet-blue")): add(f"carpet {k}", "carpets/herati", pal)
    add("copper", "materials/metal", ["#b8683c", "#a5582f", "#cf8555", "#7d4022"]); add("brass", "materials/metal", ["#b8924a", "#a37f3c", "#d1ac64", "#7d5f2a"]); add("mantel stone", "stone/marble", "carrara"); add("soot", "stone/plaster", ["#26221f", "#1e1b18", "#332e2a", "#141210"]); add("porcelain", "tiles/iznik rumi", ["#edeae2", "#2f5a94", "#7f9ccc", "#c9b06a"], scale=.4); add("flowers", "stone/plaster", ["#c9566a", "#e0a0a8", "#e8d9c0", "#8a3a4a"], scale=.2); add("lamp shade", "fabrics/plain", ["#e6d3a4", "#d8c28f", "#f0e2bf"]); add("tile stove", p("green tile")); add("plate", p("blue tile"), scale=.55)
    add("curtain red", "fabrics/damask", ["#8c3532", "#97403b", "#b98a52"], scale=1.5); add("curtain green", "fabrics/damask", ["#566b4c", "#617757", "#a3a46e"], scale=1.5)
    for k in ("landscape", "seapiece", "portrait", "still life"): add(f"picture {k}", p(k), whole=True, align="part")
    add("stained glass", "glass/saint virgin", None, map="opening", turn=90)   # (a tall light lies on its side in its tile)
    return R


def squared(d, frames):
    """a mesh of walls that stand square in a turned frame, set in that frame: its faces lie true in their planes, and a pattern runs over them without a jump"""
    if d["type"] != "mesh" or len(d["at"]) != 1 or any(d["at"][0][i] for i in (0, 2, 3)): return
    V, F = d["verts"], d["faces"]; tri = [F[i:i + 3] for i in range(0, len(F), 3)] if not isinstance(F[0], (list, tuple)) else F; best = None
    for fr in frames:
        c, s = math.cos(fr.yaw), math.sin(fr.yaw); good = all_ = 0
        for t in tri:
            p, q, r = (V[3 * i:3 * i + 3] for i in t[:3]); u = [q[k] - p[k] for k in range(3)]; w = [r[k] - p[k] for k in range(3)]; nx, nz = u[1] * w[2] - u[2] * w[1], u[0] * w[1] - u[1] * w[0]; l = math.hypot(nx, nz); all_ += l
            if l and min(abs(nx * c - nz * s), abs(nx * s + nz * c)) < .03 * l: good += l
        if all_ > 1 and good > .6 * all_ and (best is None or good > best[0]): best = (good, fr)
    if not best: return
    fr = best[1]; c, s = math.cos(fr.yaw), math.sin(fr.yaw); X, Z = fr.pt(0, 0); X, Z = round(X, 4), round(Z, 4)
    for i in range(0, len(V), 3): x, z = V[i] - X, V[i + 2] - Z; V[i], V[i + 2] = round(x * c - z * s, 3), round(x * s + z * c, 3)
    for o in (0, 2):      # (and each plane one number)
        vals = sorted({V[i] for i in range(o, len(V), 3)}); to = {}
        for v in vals: to[v] = to[u] if to and v - (u := max(to)) < .0016 else v
        for i in range(o, len(V), 3): V[i] = to[V[i]]
    d["at"] = [[X, d["at"][0][1], Z, round(fr.yaw, 4)]]


def write(Y, W, extra):
    pats = patterns(); path = os.path.join(ROOT, "assets/patterns/painted.json"); text = open(path).read()      # (as st_sophia_kyiv_paint.write)
    text = re.sub(r',\n    "pena [^"]*": \{"size".*', lambda m: "," if m.group().endswith(",") else "", text); text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text); end = re.search(r"\s*\}\s*\}\s*$", text)
    text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]; json.loads(text); open(path, "w").write(text)
    D = Doc(); EARLY = ("hill", "crags", "turf under", "forecourt")
    for _, d, *_ in Y.parts: squared(d, extra.get("frames", ()))
    foot = lambda p: (min(p[1]["verts"][1::3]) if p[1]["type"] == "mesh" else 0) + min(a[1] for a in p[1]["at"])
    top = lambda p: foot(p) if len(p[1]["at"]) < 2 or p[0].startswith(("corbel", "arcade")) else (min(p[1]["verts"][1::3]) if p[1]["type"] == "mesh" else 0) + max(a[1] for a in p[1]["at"])      # (what stands on several floors comes after the highest)
    late = lambda p: p[0].startswith(tuple(extra.get("late", ())))
    PL = sorted((p for p in Y.parts if not late(p)), key=lambda p: (0 if p[0].startswith(EARLY) and p[0] not in ("forecourt bed", "forecourt bed kerb") else 1, top(p) + (.3 if p[0].startswith(("stair parapet", "lower arcade floor")) else 1.8 if p[0].startswith(("boulders 5", "boulders 8")) else 7 if p[0].startswith("boulders 2") else 3 if p[0].startswith(("camellia", "agave")) else 0)))
    for n, d, about in PL: D.add(n, {**d, "cantilever": 3} if "leaves" in n or n in ("camellia flowers", "turf under the terrace") else {**d, "cantilever": 8} if n.startswith("stair copings") else d, about)
    for n, d, about in extra.get("items", []): D.add(n, d, about)
    for n, d, about in sorted((p for p in Y.parts if late(p)), key=foot): D.add(n, d, about)
    doors = W.doors; D.add("palace doors", {"type": "marker", "role": "door", "at": [d[0] for d in doors], "data": {"w": [r4(d[1]) for d in doors], "h": [r4(d[2]) for d in doors]}})
    D.write("assets/architecture/pena-palace.json", "Pena Palace", extra["about"], era="1511; 1838-1854", region="Portugal, Sintra", signature=[n for n in extra["signature"] if n in D.parts], facts=extra["facts"])
    f = os.path.join(ROOT, "assets/architecture/pena-palace.json"); t = re.sub(r"\[\s+(-?[\d.][^\[\]{}\"]*?)\s+\]", lambda m: "[" + re.sub(r",\s+", ",", m[1]) + "]", open(f).read()); open(f, "w").write(re.sub(r"(\d)\.0(?=[,\]])", r"\1", t))
    write_json("assets/finishes/pena-palace.json", {"name": "Pena Palace", "building": "architecture/pena-palace", "_about": "Pena Palace (tools/archgen/pena_palace.py): the colours as restored in the 1990s -- the monastery and its clock tower red, the New Palace yellow, its front in blue-violet tiles, the ramparts bare granite.", "stone": {"color": "#d8ccb2", "accent": "#aca085", "pat": "plaster"}, "rules": rules(Y.role)})
    near = lambda w: [[r4(d[0][0]), r4(d[0][2])] for d in doors if d[3] == w]
    write_json("assets/doors/pena-palace.json", {"name": "Pena Palace", "building": "pena-palace", "_about": "the outer doors of studded oak; inside, panelled leaves", "doors": [{"markers": True, "near": near("outer"), "look": "boards", "color": "#5a3d28", "accent": "#2a2420", "leaves": 2}, {"markers": True, "near": near("inner"), "look": "panel", "color": "#7a583a", "accent": "#b9924a", "leaves": 1}]})
    index_add(("Architecture", "architecture/pena-palace"), ("Finishes", "finishes/pena-palace"), ("Doors", "doors/pena-palace"))
    print("json", os.path.getsize(f) // 1000, "kB", "doors", len(doors))
