"""AACHEN CATHEDRAL'S SURFACES AND FILES (aachen.py): the mosaics of the dome, the drum and the vaults, the dedication round the octagon, marble, floors, gold work, glass.
Every picture is drawn here, after what the cathedral shows and where; none is traced or copied."""
import re
from kit import Doc, index_add, write_json
from rotonda_paint import blob, c2, line, rect
from st_sophia_kyiv_paint import border, pat, tesserae as _tess, who
from aachen_kit import *

NAME = "aachen-cathedral"; ATTR = "(c) OpenStreetMap contributors, ODbL 1.0"; T = "painted/aachen "
CL = lambda *c, f=2, a=1.2, **k: {"field": "cloud", "colors": list(c), "freq": f, "amount": a, **k}
SPK = lambda *c, g=.008, a=.4, **k: {"field": "speckle", "colors": list(c), "grain": g, "amount": a, **k}
circ = lambda x, y, r, c, **k: {"shape": "circle", "r": c2(r), "at": [c2(x), c2(y)], "fill": c, **k}
ring = lambda x, y, r, w, c, **k: {"shape": "ring", "r": c2(r), "w": c2(w), "at": [c2(x), c2(y)], "fill": c, **k}
poly = lambda P_, c, **k: {"shape": "points", "points": [[c2(a), c2(b)] for a, b in P_], "fill": c, **k}

# ---- the dedication's letters, Roman capitals in strokes
O_ = [(.5, 0), (.08, .22), (.02, .5), (.08, .78), (.5, 1), (.92, .78), (.98, .5), (.92, .22), (.5, 0)]
LET = {"A": [[(0, 0), (.5, 1)], [(.5, 1), (1, 0)], [(.2, .36), (.8, .36)]], "B": [[(.1, 0), (.1, 1)], [(.1, 1), (.7, .95), (.8, .76), (.65, .56), (.1, .53)], [(.1, .53), (.8, .48), (.95, .26), (.8, .05), (.1, 0)]], "C": [[(.95, .82), (.6, 1), (.2, .85), (.03, .5), (.2, .15), (.6, 0), (.95, .18)]], "D": [[(.1, 0), (.1, 1)], [(.1, 1), (.7, .92), (.97, .5), (.7, .08), (.1, 0)]],
       "E": [[(.1, 0), (.1, 1)], [(.1, 1), (.85, 1)], [(.1, .52), (.7, .52)], [(.1, 0), (.88, 0)]], "F": [[(.1, 0), (.1, 1)], [(.1, 1), (.85, 1)], [(.1, .52), (.7, .52)]], "G": [[(.95, .82), (.6, 1), (.2, .85), (.03, .5), (.2, .15), (.6, 0), (.93, .12)], [(.93, .1), (.93, .45)], [(.93, .45), (.6, .45)]], "H": [[(.05, 0), (.05, 1)], [(.95, 0), (.95, 1)], [(.05, .52), (.95, .52)]],
       "I": [[(.5, 0), (.5, 1)]], "K": [[(.1, 0), (.1, 1)], [(.92, 1), (.12, .45)], [(.35, .6), (.98, 0)]], "L": [[(.1, 1), (.1, 0)], [(.1, 0), (.85, 0)]], "M": [[(0, 0), (.12, 1)], [(.12, 1), (.5, .2)], [(.5, .2), (.88, 1)], [(.88, 1), (1, 0)]], "N": [[(.05, 0), (.05, 1)], [(.05, 1), (.95, 0)], [(.95, 0), (.95, 1)]], "O": [O_], "P": [[(.1, 0), (.1, 1)], [(.1, 1), (.75, .95), (.9, .74), (.75, .52), (.1, .47)]],
       "Q": [O_, [(.55, .22), (1.05, -.12)]], "R": [[(.1, 0), (.1, 1)], [(.1, 1), (.75, .95), (.88, .75), (.75, .55), (.1, .5)], [(.42, .5), (.98, 0)]], "S": [[(.88, .85), (.5, 1), (.12, .8), (.25, .58), (.75, .43), (.9, .2), (.5, 0), (.08, .15)]], "T": [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], "U": [[(.05, 1), (.05, .3), (.25, .03), (.5, 0), (.75, .03), (.95, .3), (.95, 1)]], "V": [[(0, 1), (.5, 0)], [(.5, 0), (1, 1)]], "X": [[(.02, 1), (.98, 0)], [(.02, 0), (.98, 1)]], "+": [[(.1, .5), (.9, .5)], [(.5, .1), (.5, .9)]]}
WID = {"I": .4, "M": 1.2, "E": .82, "F": .8, "L": .8, " ": .62, "S": .85, "T": .95, "R": .95, "B": .9, "P": .88}


def words(text, x0, x1, y, h, ink, w, gap=.2):
    """a line of capitals from x0 to x1, spaced to fill it"""
    a = [WID.get(ch, 1) for ch in text]; k = (x1 - x0) / (sum(a) + gap * (len(text) - 1)); x = x0; L = []
    for ch, e in zip(text, a):
        for st in LET.get(ch, []): L.append(line([(x + u * e * k, y + v * h) for u, v in st], ink, w) if len(st) > 2 else {"shape": "line", "from": [c2(x + st[0][0] * e * k), c2(y + st[0][1] * h)], "to": [c2(x + st[1][0] * e * k), c2(y + st[1][1] * h)], "stroke": ink, "line": w})
        x += (e + gap) * k
    return L


VERSES = ["QUOD KAROLUS PRINCEPS CONDIDIT ESSE VELIT", "CUM LAPIDES VIVI PACIS CONPAGE LIGANTUR", "INQUE PARES NUMEROS OMNIA CONVENIUNT", "CLARET OPUS DOMINI TOTAM QUI CONSTRUIT AULAM", "EFFECTUSQUE PIIS DAT STUDIIS HOMINUM", "QUORUM PERPETUI DECORIS STRUCTURA MANEBIT", "SI PERFECTA AUCTOR PROTEGAT ATQUE REGAT", "SIC DEUS HOC TUTUM STABILI FUNDAMINE TEMPLUM"]
ES = 2 * AI * math.tan(PI / 8)                   # a side of the octagon: 5.985 m
def tesserae(layers, stone, turned=False):
    """the drawing laid in glass, the gold calm"""
    L = _tess(layers, stone, turned); L[0].update(gleam=.16, tone=.035, mix={"0": [0, 0, 0, 0, 0, 0, 1]}); return L


GP = ["#cfa348", "#e0bd68", "#b58a38", "#96352b", "#2c4676", "#ece4d2", "#2a211b", "#cf9d78", "#4e7152", "#7d5a3a", "#5c4468", "#8fa9b8", "#5d4531", "#a9afa4"]      # gold-stone's order: gold, light gold, amber, red, blue, white, ink, flesh, green, umber, purple, sky, brown, grey


def verse(i):
    W, H = ES, .45; L = [CL(0, 1, f=6, a=1.1, alpha=.6), rect(0, .195, W, .05, 6), rect(0, -.195, W, .05, 6), rect(0, .16, W, .012, 3), rect(0, -.16, W, .012, 3)]
    return pat(W, H, L + words(VERSES[i], -W / 2 + .16, W / 2 - .16, -.105, .21, 6, .034), 1536, "the dedication round the octagon: " + VERSES[i].lower(), GP, across=3, repeat=False)


# ---- figures: robes in few strong tones, dark lines, a halo; feet at (0, 0), h high
def robed(h, robe=5, shade=13, cloak=8, ink=6, lean=0.0, crown=True, beard=5, halo=False, stripe=3, s=1):
    """an elder walking, his crown held out before him in covered hands; `s` which way he turns"""
    q = lambda P_: [(s * (x + lean * y) * h, y * h) for x, y in P_]; L = []
    L.append(blob(q([(-.2, .0, ), (-.24, .28), (-.17, .6), (-.1, .8), (.05, .84), (.14, .74), (.2, .56), (.2, .3), (.23, .0), (.05, -.015)]), robe, stroke=ink, line=c2(.012 * h))); L.append(blob(q([(-.21, .16), (-.2, .5), (-.12, .78), (.03, .83), (.1, .72), (-.0, .5), (-.02, .3), (-.1, .12)]), cloak, alpha=.75)); L.append(blob(q([(.05, .58), (.2, .64), (.3, .6), (.29, .5), (.18, .4), (.07, .46)]), cloak))
    L += [line(q(P_), shade, c2(.016 * h)) for P_ in ([(-.14, .02), (-.13, .3), (-.03, .6)], [(-.04, .01), (-.03, .28), (.05, .5)], [(.07, .01), (.08, .25), (.12, .42)], [(.16, .02), (.15, .25), (.17, .38)])]; L += [line(q(P_), shade, c2(.02 * h)) for P_ in ([(-.17, .3), (-.1, .55), (.04, .72)], [(-.12, .2), (-.03, .42), (.1, .56)])]; L.append(line(q([(-.19, .05), (.0, .035), (.21, .05)]), stripe, c2(.022 * h)))
    if halo: L += [circ(s * (.06 + lean * .92) * h, .915 * h, .115 * h, 1), ring(s * (.06 + lean * .92) * h, .915 * h, .115 * h, .014 * h, 3)]
    x, y = s * (.06 + lean * .92) * h, .915 * h; L += [{"shape": "ellipse", "rx": c2(.058 * h), "ry": c2(.07 * h), "at": [c2(x), c2(y)], "fill": 7, "stroke": ink, "line": c2(.008 * h)}, blob([(x - s * .06 * h, y + .0 * h), (x - s * .05 * h, y + .075 * h), (x + s * .02 * h, y + .085 * h), (x + s * .045 * h, y + .05 * h), (x - s * .01 * h, y + .04 * h), (x - s * .025 * h, y - .02 * h)], beard if beard != 7 else 12)]
    if beard != 7: L.append(blob([(x + s * .05 * h, y - .01 * h), (x + s * .055 * h, y - .06 * h), (x + s * .02 * h, y - .11 * h), (x - s * .03 * h, y - .05 * h), (x + s * .015 * h, y - .025 * h)], beard))
    L += [circ(x + s * .025 * h, y + .012 * h, .011 * h, ink)]
    if crown: cx, cy = s * (.34 + lean * .6) * h, .62 * h; L += [ring(cx, cy, .062 * h, .036 * h, 3), *[circ(cx + .07 * h * math.cos(a), cy + .07 * h * math.sin(a), .014 * h, 1) for a in (PI / 3 * j for j in range(6))]]
    L.append(blob(q([(.24, .53), (.3, .55), (.31, .51), (.25, .49)]), 7)); return L


def at_(x, y, L, **k): return {"at": [c2(x), c2(y)], "layers": L, **k}


def elders(v):
    """the vault's foot over one side: three elders on the meadow, crowns in their hands; seen on the plan, so foreshortened"""
    W, H = 6.1, 1.74; b = -H / 2; L = [rect(0, 0, W, H, 0), rect(0, b + .08, W, .22, 8), *[blob([(x - .5, b + .2), (x - .1, b + .3 + .03 * (i % 3)), (x + .5, b + .21)], 8) for i, x in enumerate((-2.5, -1.5, -.4, .7, 1.7, 2.6))], rect(0, b + .02, W, .05, 3), rect(0, b + .05, W, .012, 5)]
    L += [circ(-2.8 + .31 * i, b + .27 + .03 * (i % 3), .035, (5, 3, 1)[i % 3]) for i in range(19)]
    for i, x in enumerate((-1.62, -.1, 1.42)): j = i + 3 * v; L.append(at_(x, b + .2, robed(1.2, robe=5, shade=13, cloak=(8, 11, 13)[j % 3], lean=(.1, .16, .06)[j % 3], beard=(5, 13, 12)[(j + v) % 3], stripe=(3, 4)[j % 2]), scale=[1.5, 1.0]))
    L += [{"shape": "star", "n": 8, "r": .055, "inner": .028, "fill": 3, "at": [[c2(x), c2(b + 1.62)] for x in (-1.9, -1.2, -.5, .2, .9, 1.6)]}]; return pat(W, H, tesserae(L, .022, True), 1536, "three of the four and twenty elders rise and offer their crowns", GP, across=3, repeat=False)


def stars(rows, y0, w): return [z for j, y in enumerate(rows) for z in (lambda n, hw: [ring(-hw + 2 * hw * (i + .5) / n, y, .07, .03, 3) for i in range(n)] + [circ(-hw + 2 * hw * (i + .5) / n, y, .026, 3) for i in range(n)])(max(2, 7 - j), w(y))]


def boss(y):
    """the painted wheel at the crown, a quarter of it in every web"""
    return [circ(0, y, 1.42, 3), circ(0, y, 1.36, 8), *[circ(1.27 * math.cos(a), y + 1.27 * math.sin(a), .055, 5 if i % 2 else 1) for i, a in enumerate(PI / 12 * j for j in range(24))], circ(0, y, 1.14, 5), circ(0, y, 1.1, 4), *[poly([(.3 * math.cos(a - .05), y + .3 * math.sin(a - .05)), (1.06 * math.cos(a - .09), y + 1.06 * math.sin(a - .09)), (1.06 * math.cos(a + .09), y + 1.06 * math.sin(a + .09)), (.3 * math.cos(a + .05), y + .3 * math.sin(a + .05))], (13, 3)[i % 2]) for i, a in enumerate(PI / 8 * j for j in range(16))], ring(0, y, .72, .05, 1), circ(0, y, .3, 1), circ(0, y, .22, 3)]


def gore(kind):
    """a web over the elders, from apothem 5.5 (y = -2.75) to the crown (y = 2.75)"""
    W, H = 4.6, 5.5; hw = lambda y: (2.75 - y) * math.tan(PI / 8) * .96; L = [rect(0, 0, W, H, 0), CL(0, 1, f=2, a=1.3, alpha=.5)]
    if kind == "christ":
        z = lambda P_, y=-1.0: [(a, b + y) for a, b in P_]; g = -2.35
        L += [ring(0, g + .92, 1.02, .1, 3), ring(0, g + .92, .92, .1, 8), ring(0, g + .92, .82, .1, 11), ring(0, g + .92, .74, .07, 1)]
        L += [rect(0, g + 1.45, 1.02, 1.35, 2), rect(0, g + 1.45, .9, 1.24, 8), *[rect(s * .5, g + 1.2, .12, 1.9, 1) for s in (-1, 1)], *[circ(s * .5, g + 2.2, .09, 3) for s in (-1, 1)], *[circ(s * .5, g + .55 + .3 * j, .04, 4) for s in (-1, 1) for j in range(5)], rect(0, g + .12, 1.5, .2, 8), rect(0, g + .21, 1.5, .035, 5), rect(0, g + .02, 1.5, .035, 3)]
        r = lambda P_: [(a, g + b) for a, b in P_]
        L += [blob(r([(-.42, .3), (-.56, .75), (-.44, 1.15), (-.36, 1.75), (-.14, 1.98), (.14, 1.98), (.38, 1.75), (.46, 1.15), (.58, .75), (.42, .3), (.0, .24)]), 3, stroke=6, line=.02), blob(r([(-.3, 1.2), (-.33, 1.7), (-.13, 1.95), (.1, 1.95), (.12, 1.5), (-.02, 1.15)]), 13), blob(r([(-.3, .26), (-.3, .5), (-.05, .55), (.2, .5), (.28, .27), (.0, .2)]), 13)]
        L += [line(r(P_), 6, .016) for P_ in ([(-.44, .5), (-.2, .8), (.2, .86)], [(-.36, .4), (-.05, .62), (.3, .7)], [(.42, 1.1), (.2, 1.3), (.1, 1.75)], [(-.28, .95), (.0, 1.08), (.4, 1.0)], [(.5, .7), (.3, .5), (.25, .35)])]; L += [blob(r([(-.3, 1.7), (-.46, 1.5), (-.62, 1.75), (-.55, 1.9), (-.44, 1.72), (-.33, 1.86)]), 13, stroke=6, line=.014), blob(r([(-.63, 1.8), (-.66, 2.02), (-.56, 2.06), (-.53, 1.86)]), 7)]
        L += [rect(.24, g + 1.22, .42, .34, 6), rect(.135, g + 1.22, .18, .3, 5), rect(.345, g + 1.22, .18, .3, 5), *[rect(x, g + 1.12 + .055 * j, .13, .012, 12) for x in (.135, .345) for j in range(5)], circ(.24, g + 1.02, .06, 7), *[{"shape": "ellipse", "rx": .1, "ry": .045, "at": [s * .16, c2(g + .27)], "fill": 7} for s in (-1, 1)]]
        L += [circ(0, g + 2.2, .3, 1), ring(0, g + 2.2, .3, .03, 3), rect(0, g + 2.42, .07, .15, 3), rect(-.21, g + 2.2, .15, .07, 3), rect(.21, g + 2.2, .15, .07, 3), blob(r([(-.16, 1.98), (-.17, 2.25), (0, 2.4), (.17, 2.25), (.16, 1.98), (.0, 1.93)]), 12), {"shape": "ellipse", "rx": .105, "ry": .15, "at": [0, c2(g + 2.2)], "fill": 7}, blob(r([(-.1, 2.15), (-.06, 2.02), (0, 1.97), (.06, 2.02), (.1, 2.15), (.0, 2.1)]), 12), *[circ(s * .042, g + 2.22, .014, 6) for s in (-1, 1)], line(r([(0, 2.21), (-.012, 2.15), (.012, 2.145)]), 6, .01)]
        L += [ring(s * x, y, .07, .03, 3) for s in (-1, 1) for x, y in ((1.45, -2.0), (1.75, -2.45), (1.25, -1.1), (1.05, -.5), (1.6, -1.55))]
    else:
        L += stars([-2.45, -2.05, -1.65, -1.25, -.85, -.45], 0, hw)
        if kind != "plain":
            y = .52; w = lambda s: [blob([(s * .1, y), (s * .3, y + .3), (s * .72, y + .52), (s * .88, y + .3), (s * .6, y + .12), (s * .85, y - .1), (s * .5, y - .16), (s * .62, y - .4), (s * .2, y - .22)], 3, stroke=6, line=.015), blob([(s * .16, y + .05), (s * .4, y + .26), (s * .7, y + .4), (s * .62, y + .26), (s * .42, y + .1), (s * .6, y - .04), (s * .3, y - .1)], 4), line([(s * .3, y + .2), (s * .75, y + .44)], 11, .025), line([(s * .3, y - .0), (s * .72, y + .0)], 11, .025)]
            n0 = len(L); L += w(-1) + w(1); C = {"man": 5, "lion": 2, "ox": 9, "eagle": 12}[kind]; L += [blob([(-.17, y + .16), (-.2, y - .2), (-.12, y - .52), (.12, y - .52), (.2, y - .2), (.17, y + .16), (0, y + .24)], C, stroke=6, line=.015), rect(0, y - .2, .3, .2, 5), rect(0, y - .2, .3, .03, 3), rect(0, y - .2, .03, .2, 3), circ(0, y + .32, .22, 1), ring(0, y + .32, .22, .025, 3), {"shape": "ellipse", "rx": .1, "ry": .13, "at": [0, c2(y + .32)], "fill": 7 if kind == "man" else C, "stroke": 6, "line": .012}, *[circ(s * .042, y + .35, .015, 6) for s in (-1, 1)]]
            L += {"man": [blob([(-.11, y + .33), (-.09, y + .46), (.09, y + .46), (.11, y + .33), (0, y + .42)], 12)], "lion": [ring(0, y + .32, .13, .05, 12), circ(0, y + .28, .025, 6)], "ox": [line([(-.08, y + .42), (-.18, y + .52), (-.13, y + .6)], 5, .03), line([(.08, y + .42), (.18, y + .52), (.13, y + .6)], 5, .03), circ(0, y + .26, .05, 7)], "eagle": [poly([(-.035, y + .32), (.035, y + .32), (0, y + .2)], 1)]}[kind]; L[n0:] = [{"at": [0, -.28], "scale": [1.35, 1.35], "layers": L[n0:]}]
    return pat(W, H, tesserae(L + boss(2.75), .026, True), 1024, {"christ": "Christ enthroned on the rainbow, the book open in his hand"}.get(kind, "gold with ringed stars" + ("" if kind == "plain" else f", the winged {kind} of the Evangelists")), GP, repeat=False)


def drum(v):
    """a side of the drum: a prophet or apostle either side of the window, borders of green and red along the great arch"""
    W, H = ES, SPR - F - 17.0; b = -H / 2; Y0 = F + 17.0; at = lambda y: y - Y0 + b; L = [rect(0, 0, W, H, 0), CL(0, 1, f=2, a=1.2, alpha=.4)]; s0, a = at(F + 17.05), 2.2
    for r, w, c in ((2.98, .1, 6), (2.93, .22, 3), (2.8, .06, 5), (2.76, .06, 6)): L.append(ring(0, s0, r, w, c))
    L += [circ(2.88 * math.cos(t), s0 + 2.88 * math.sin(t), .05, 5 if i % 2 else 1) for i, t in enumerate(PI * (j + .5) / 26 for j in range(26))]
    # (the window's frame: a dark band with discs and lozenges)
    y0, y1, r = at(F + 21.3), at(F + 23.75), .875
    L += [circ(0, y1, r + .42, 6), rect(0, (y0 + y1) / 2 - .1, 2 * r + .84, y1 - y0 + .2, 6), circ(0, y1, r + .37, 4), rect(0, (y0 + y1) / 2 - .1, 2 * r + .74, y1 - y0 + .1, 4), *[circ((r + .2) * math.cos(t), y1 + (r + .2) * math.sin(t), .13, 1 if i % 2 else 5) for i, t in enumerate(PI * j / 8 for j in range(9))], *[circ(s * (r + .2), y0 + .2 + .43 * j, .13, 1 if j % 2 else 5) for s in (-1, 1) for j in range(6)], *[circ(s * (r + .2), y0 + .2 + .43 * j, .06, 3) for s in (-1, 1) for j in range(6)]]
    names = [("apostle-byz", 21), ("father", 33), ("apostle-byz", 47), ("father", 58)]
    for s in (-1, 1): x = s * 2.12; g = at(F + 20.35) + .25; L += [blob([(x - .8, g - .25), (x - .6, g + .05), (x + .6, g + .05), (x + .8, g - .25), (x, g - .4)], 8), at_(x, g, robed(3.1, robe=5, shade=13, cloak=((13, 11), (8, 5), (11, 9), (5, 8))[v][s > 0], crown=False, halo=True, beard=(5, 12, 13, 7)[(v + (s > 0) * 2) % 4], stripe=(3, 4)[(v + (s > 0)) % 2], s=-s), scale=[1.12, 1])]
    L += [rect(0, H / 2 - .22, W, .44, 6), rect(0, H / 2 - .22, W, .36, 4), rect(0, H / 2 - .42, W, .06, 3), rect(0, H / 2 - .03, W, .06, 3), *words(["VIRTUTEM QUIA TU CREASTI", "OMNIA ET PROPTER VOLUNTATEM", "TUAM ERANT ET CREATA SUNT", "GLORIAM ET HONOREM"][v], -W / 2 + .35, W / 2 - .35, H / 2 - .33, .2, 5, .045)]
    return pat(W, H, tesserae(L, .04), 1024, "two figures in pale robes on gold beside the drum's window", GP, repeat=False)


def scroll(x, y, r, s, c, w, n=9):
    return line([(x + s * r * (1 - .1 * i) * math.cos(.72 * i + 3.14), y + r * (1 - .1 * i) * math.sin(.72 * i + 3.14)) for i in range(n)], c, w)


def vaults(kind):
    """the ambulatory's vault mosaics of 1902-13: acanthus scrolls in gold on blue, or roundels in rows"""
    if kind == "scrolls":
        L = [rect(0, 0, 2.4, 2.4, 4), CL(4, 10, f=3, a=1.1, alpha=.5)]; q = lambda dx, dy, m: [scroll(dx, dy, .5, m, 1, .06), scroll(dx, dy, .5, m, 0, .03), circ(dx, dy, .09, 3), circ(dx, dy, .045, 1), *[blob([(dx + .5 * math.cos(t), dy + .5 * math.sin(t)), (dx + .62 * math.cos(t + .16), dy + .62 * math.sin(t + .16)), (dx + .58 * math.cos(t + .38), dy + .58 * math.sin(t + .38)), (dx + .5 * math.cos(t + .22), dy + .5 * math.sin(t + .22))], (8, 5)[i % 2]) for i, t in enumerate(1.05 * j for j in range(6))]]
        L += q(-.6, -.6, 1) + q(.6, -.6, -1) + q(-.6, .6, -1) + q(.6, .6, 1); return pat(2.4, 2.4, tesserae(L, .02), 1024, "gold scrolls on deep blue, the ambulatory's vaults", GP)
    if kind == "stars": return pat(1.6, 1.6, tesserae([rect(0, 0, 1.6, 1.6, 4), *[z for x, y in ((-.4, -.4), (.4, .4)) for z in (ring(x, y, .27, .05, 1), ring(x, y, .2, .02, 8), {"shape": "star", "n": 8, "r": .15, "inner": .07, "fill": 1, "at": [x, y]})], *[z for x, y in ((-.4, .4), (.4, -.4)) for z in ({"shape": "petals", "n": 4, "r": .2, "inner": .02, "w": .1, "fill": 0, "at": [x, y]}, circ(x, y, .04, 3))], *[circ(x, y, .03, 5) for x in (-.8, 0) for y in (-.8, 0)]], .016), 768, "gold roundels and flowers on blue", GP)
    if kind == "gallery": return pat(2.0, 2.0, tesserae([rect(0, 0, 2, 2, 0), CL(0, 2, f=3, a=1.1, alpha=.4), *[z for x, y in ((-.5, -.5), (.5, .5)) for z in (ring(x, y, .36, .07, 8), ring(x, y, .27, .03, 3), {"shape": "cross", "w": .34, "h": .34, "t": .09, "fill": 4, "at": [x, y]})], *[z for x, y in ((-.5, .5), (.5, -.5)) for z in ({"shape": "petals", "n": 8, "r": .3, "inner": .05, "w": .1, "fill": 8, "at": [x, y]}, circ(x, y, .07, 3))]], .02), 768, "green wreaths on gold, the gallery's barrels", GP)
    return pat(ES / 5, .22, [rect(0, 0, 2, .22, 3), rect(0, .1, 2, .02, 5), rect(0, -.1, 2, .02, 5), *[z for i in range(3) for z in (circ(-.4 + .4 * i, 0, .055, 1), circ(-.2 + .4 * i, 0, .03, 5))]], 512, "the jewelled band under the vault", GP)


def marbles():
    M = {}; pale = ["#c9cdcf", "#b3bac0", "#dcdedd", "#929ca6", "#a7a59f", "#6d7780"]; veins = lambda x, n, s, w=.8, h=3.2: [line([(x - s * w / 2 + s * w * t, -h / 2 + h * (i + .5) / n + .32 * math.sin(3.0 * t + i * 1.9) + .55 * t) for t in (0, .25, .5, .75, 1)], (3, 1, 4)[i % 3], (.05, .11, .03)[i % 3], alpha=(.28, .4, .22)[i % 3]) for i in range(-2, n)]
    slab_ = lambda x, s, n: {"clip": {"shape": "rect", "w": .79, "h": 3.19, "at": [x, 0]}, "layers": [rect(x, 0, .8, 3.2, 0 if s > 0 else 2, vary=.03), CL(0, 1, 2, f=3, a=1.3, alpha=.5), *veins(x, n, s)]}
    M["slabs"] = pat(3.2, 3.2, [rect(0, 0, 3.2, 3.2, 5), *[slab_(-1.2 + .8 * i, 1 if i % 2 else -1, 9 + i) for i in range(4)]], 1024, "slabs of veined marble, opened like a book", pale)
    # (the walls of ambulatory and gallery: framed fields, a dark dado's edge)
    fr = lambda x, w, h, y, c: [rect(x, y, w, h, 4), rect(x, y, w - .06, h - .06, 5), rect(x, y, w - .16, h - .16, c), {"clip": {"shape": "rect", "w": c2(w - .16), "h": c2(h - .16), "at": [c2(x), c2(y)]}, "layers": veins(x, 8, 1 if x > 0 else -1, w, h)}]
    M["fields"] = pat(2.4, 4.0, [rect(0, 0, 2.4, 4, 0), CL(0, 2, f=3, a=1.2, alpha=.5), *fr(-.6, 1.05, 2.5, -.55, 1), *fr(.6, 1.05, 2.5, -.55, 2), *fr(-.6, 1.05, .85, 1.3, 2), *fr(.6, 1.05, .85, 1.3, 1), circ(-.6, 1.3, .24, 4), circ(-.6, 1.3, .2, 6), circ(.6, 1.3, .24, 4), circ(.6, 1.3, .2, 7), rect(0, .77, 2.4, .05, 6), rect(0, 1.86, 2.4, .05, 6)], 1024, "marble fields framed in white, discs of porphyry and green marble", ["#c5c2ba", "#a9b2b4", "#cfcac0", "#8b949b", "#ece8de", "#5a5450", "#6b3a3c", "#4f6a5a"])
    M["revet"] = pat(1.6, 1.6, [CL(0, 1, f=2, a=1.3), CL(2, 0, f=5, a=1.0, alpha=.4), *[line([(-.8, y), (-.3, y + .1), (.2, y - .07), (.8, y)], 3, .012, alpha=.45) for y in (-.6, -.15, .3, .65)]], 1024, "veined marble", ["#c9c6bf", "#b0b3b4", "#dedbd3", "#83898d"])
    # the octagon's floor: white, grey, dark stone in squares, discs and lozenges
    F_ = [rect(0, 0, 3, 3, 0), CL(0, 1, f=3, a=1.1, alpha=.4)]
    for i in range(2):
        for j in range(2):
            x, y = -.75 + 1.5 * i, -.75 + 1.5 * j; F_ += [rect(x, y, 1.44, 1.44, 3), rect(x, y, 1.36, 1.36, 0, vary=.03)]
            F_ += [circ(x, y, .6, 2), circ(x, y, .55, 1), {"shape": "star", "n": 8, "r": .52, "inner": .26, "fill": 0, "at": [x, y]}, circ(x, y, .17, 4), circ(x, y, .12, 1)] if (i + j) % 2 else [{"shape": "poly", "n": 4, "r": .9, "fill": 1, "at": [x, y]}, {"shape": "poly", "n": 4, "r": .72, "fill": 0, "at": [x, y]}, rect(x, y, .62, .62, 2), rect(x, y, .52, .52, 0), {"shape": "poly", "n": 4, "r": .32, "fill": 4, "at": [x, y]}]
            F_ += [{"shape": "poly", "n": 4, "r": .11, "fill": 2, "at": [[c2(x + a * .54), c2(y + b * .54)] for a in (-1, 1) for b in (-1, 1)]}]
    M["floor"] = pat(3, 3, F_, 1024, "the floor of 1913: white, grey and dark marble in stars, discs and lozenges", ["#cfcac0", "#8f918f", "#57565a", "#aaa79f", "#87544a"])
    M["floor plain"] = pat(1.6, 1.6, [rect(0, 0, 1.6, 1.6, 2), *[rect(-.4 + .8 * i, -.4 + .8 * j, .785, .785, (i + j) % 2, vary=.05) for i in range(2) for j in range(2)], CL(0, 1, f=5, a=1.0, alpha=.25), {"shape": "poly", "n": 4, "r": .12, "fill": 3, "at": [[0, 0], [.8, .8], [0, .8], [.8, 0]]}], 1024, "squares of grey and white marble, dark at their corners", ["#c6c2b9", "#a2a29e", "#6d6b69", "#5b4a46"])
    M["choir floor"] = pat(1.5, 1.5, [rect(0, 0, 1.5, 1.5, 3), *[rect(-.5 + .5 * i, -.5 + .5 * j, .49, .49, 2 if (i + j) % 3 == 0 else (i + 2 * j) % 2, vary=.08) for i in range(3) for j in range(3)], CL(0, 1, f=6, a=1.0, alpha=.2)], 1024, "the choir's slabs: brown, dark, now and then a white one", ["#6b5a4c", "#4a4644", "#b7afa0", "#37322f"]); return M


def gold_work():
    """beaten gold: reliefs in four tones, no harsh contrast"""
    G = {}; pal = ["#c99a3a", "#e2bd66", "#a3752a", "#7d571f", "#efd792", "#3c5a86", "#8c3a34", "#4d7a62"]
    def fig(x, y, h, i=0, hal=True):
        """a figure in relief: gown, mantle over a shoulder, a hand raised or a book, hair and a face"""
        s = 1 if i % 2 else -1; q = lambda P_: [(x + s * u * h, y + v * h) for u, v in P_]; L = [circ(x, y + .885 * h, .135 * h, 2), circ(x, y + .885 * h, .115 * h, 4)] if hal else []
        L += [blob(q([(-.15, 0), (-.16, .3), (-.17, .6), (-.12, .77), (0, .8), (.12, .77), (.17, .62), (.14, .3), (.17, 0)]), 1, stroke=2, line=c2(.022 * h)), blob(q([(-.16, .25), (-.18, .62), (-.1, .78), (.04, .78), (.0, .55), (.1, .3), (.02, .2)]), 0), *[line(q(P_), 2, c2(.016 * h)) for P_ in ([(-.08, .02), (-.05, .2)], [(.01, .02), (.03, .24)], [(.09, .02), (.08, .3)], [(-.12, .35), (-.02, .45), (.06, .7)], [(-.13, .5), (-.05, .62), (.0, .76)])]]
        L += [blob(q([(.1, .68), (.2, .6), (.24, .76), (.19, .78), (.16, .68), (.1, .74)]), 1, stroke=2, line=c2(.014 * h)), circ(x + s * .215 * h, y + .8 * h, .028 * h, 4)] if i % 3 else [rect(x + s * .06 * h, y + .52 * h, .13 * h, .17 * h, 4), rect(x + s * .06 * h, y + .52 * h, .09 * h, .13 * h, 1)]
        return L + [circ(x, y + .9 * h, .078 * h, 3 if i % 2 else 2), {"shape": "ellipse", "rx": c2(.054 * h), "ry": c2(.07 * h), "at": [c2(x), c2(y + .88 * h)], "fill": 4}]
    def sc(x, y, w, h, n, i): return [rect(x, y, w, h, 2), rect(x, y, w - .02, h - .02, 0), CL(0, 2, f=8, a=1, alpha=.25), *[z for j in range(n) for z in fig(x - w / 2 + w * (j + .5) / n, y - h / 2 + .025, h * (.84 - .08 * ((i + j) % 3)), i + j, (i + j) % 3 == 0)]]
    W = 2.52; w = W / 5; L = [rect(0, 0, W, .86, 0), CL(0, 1, f=5, a=1.1, alpha=.5)]
    for i in range(3):
        y = -.43 + .1425 + .2875 * i; L += [z for s in (-1, 1) for z in sc(s * .4 * W, y, w * .94, .255, 4, i + (s > 0) * 3)]
    for s in (-1, 1):
        L += sc(s * .21 * W, -.43 + .1425 + .575, .52, .2, 4, 4 + s) + sc(s * .21 * W, -.43 + .1425, .52, .2, 4, 2 + s)
        for y in (-.145, .145): L += [circ(s * W * .21, y, .12, 2), circ(s * W * .21, y, .1, 0), blob([(s * W * .21 - .07, y - .05), (s * W * .21 - .05, y + .05), (s * W * .21 + .02, y + .07), (s * W * .21 + .07, y - .02), (s * W * .21, y - .07)], 1, stroke=2, line=.008)]
        L += fig(s * .27, -.24, .48, s)
    L += [{"shape": "ellipse", "rx": .2, "ry": .4, "at": [0, 0], "fill": 2}, {"shape": "ellipse", "rx": .18, "ry": .375, "at": [0, 0], "fill": 0}, *fig(0, -.33, .66, 1), rect(.05, .02, .07, .09, 4)]; G["pala"] = pat(W, .86, L, 1024, "the Pala d'Oro: Christ in his almond, Mary, Michael, the Evangelists' signs, the Passion", pal, repeat=False)
    jewel = lambda x, y, r, c: [circ(x, y, r * 1.5, 3), circ(x, y, r * 1.3, 4), circ(x, y, r, c)]
    G["ambo"] = pat(.4, .4, [CL(0, 1, f=3, a=1.1), *[z for x, y, m in ((-.1, -.1, 1), (.1, -.1, -1), (-.1, .1, -1), (.1, .1, 1)) for z in (scroll(x, y, .085, m, 2, .016), scroll(x, y, .085, m, 4, .008))], *[z for i, (x, y) in enumerate(((0, 0), (-.2, -.2), (0, -.2), (-.2, 0))) for z in jewel(x, y, .017, (5, 6, 7, 5)[i])]], 512, "the ambo: gilt filigree and stones", pal)
    e, h = .235, .53; G["shrine side"] = pat(e * 2, h, [z for k in (0, 1) for x in (-e / 2 + e * k,) for z in [rect(x, 0, e, h, 0), rect(x, -.02, e * .82, h * .82, 5 if k else 6, alpha=.5), circ(x, h * .2, e * .4, 5 if k else 6, alpha=.5), *fig(x, -h * .43, h * .72, k), ring(x, h * .2, e * .44, .022, 1), rect(x - e / 2, -.03, .022, h * .8, 4), rect(x + e / 2, -.03, .022, h * .8, 4), rect(x, h * .465, e, .03, 5), rect(x, -h * .465, e, .03, 6), *[circ(x - .09 + .045 * j, h * .465, .008, 4) for j in range(5)], *[circ(x - .09 + .045 * j, -h * .465, .008, 4) for j in range(5)]]], 512, "a shrine's side: kings or apostles enthroned under arches, enamel behind them", pal)
    G["shrine roof"] = pat(.51, .5, [rect(0, 0, .51, .5, 0), *sc(0, 0, .45, .4, 4, 2), rect(0, .23, .51, .03, 5), rect(0, -.23, .51, .03, 7), *[circ(-.23 + .046 * j, y, .008, 4) for j in range(11) for y in (.23, -.23)], rect(-.25, 0, .025, .5, 4)], 512, "a shrine's roof: stories in relief", pal)
    G["shrine end"] = pat(.6, 1.0, [rect(0, 0, .6, 1.0, 0), rect(0, -.12, .4, .6, 5, alpha=.55), circ(0, .18, .2, 5, alpha=.55), *fig(0, -.42, .7, 1), ring(0, .18, .23, .03, 1), rect(-.22, -.14, .03, .64, 4), rect(.22, -.14, .03, .64, 4), *[circ(-.27 + .09 * i, -.46, .015, (5, 6, 7)[i % 3]) for i in range(7)]], 512, "a shrine's end", pal, repeat=False)
    G["chandelier"] = pat(6.6, .27, [rect(0, 0, 6.6, .27, 0), CL(0, 1, f=9, a=1.1, alpha=.5), *[rect(0, s * .1, 6.6, .012, 4) for s in (-1, 1)], *words("+ CELICA IHERUSALEM SIGNATUR IMAGINE TALI VISIO PACIS CERTA QUIETIS SPES IBI NOBIS ", -3.27, 3.27, -.055, .11, 3, .016)], 1536, "the chandelier's first verses in brown enamel: the heavenly Jerusalem is signified by such an image", pal, across=3); return G


def painted():
    P = {}; P["oak panels"] = pat(1.0, 1.55, [CL(0, 1, f=3, a=1.1), *[z for s in (-1, 1) for x in (s * .25,) for z in (rect(x, -.1, .42, 1.2, 2), rect(x, -.1, .38, 1.16, 0), circ(x, .3, .17, 2), circ(x, .3, .14, 1), {"shape": "petals", "n": 4, "r": .12, "inner": .01, "w": .08, "fill": 3, "at": [x, .3]}, rect(x, -.35, .24, .5, 2), rect(x, -.35, .2, .46, 1))], rect(0, .68, 1.0, .06, 2), rect(0, .74, 1, .06, 3)], 512, "oak panelling with little arches", ["#4a3626", "#3f2d1f", "#2c1f16", "#634a35"])
    ink = lambda x, i: at_(x, -.78, robed(1.5, robe=(5, 8, 3, 9)[i % 4], shade=13, cloak=(3, 5, 8, 4)[i % 4], crown=False, halo=True, beard=(12, 5, 7)[i % 3], s=1 if i % 2 else -1))
    P["choir painting"] = pat(4.2, 1.8, [rect(0, 0, 4.2, 1.8, 0), rect(0, -.8, 4.2, .2, 9), *[z for i in range(5) for z in (rect(-1.68 + .84 * i, .05, .74, 1.5, (3, 8)[i % 2], alpha=.35), ink(-1.68 + .84 * i, i))], CL(0, 13, f=3, a=1.3, alpha=.5), CL(0, 12, f=9, a=1.0, alpha=.25)], 1024, "faded saints painted under the choir's windows", ["#a08b6c", "#b59a62", "#947a52", "#8a5546", "#5c6a72", "#bdae92", "#4a3b2e", "#b0906e", "#6f7a5f", "#7b6248", "#665563", "#8b9694", "#5d4735", "#8d8673"])
    P["choir vault"] = pat(3, 3, [CL(0, 1, f=2, a=1.2), CL(2, 0, f=6, a=1.0, alpha=.35), {"shape": "star", "n": 6, "r": .13, "inner": .05, "fill": 3, "grid": {"n": [5, 5], "offset": .5}, "alpha": 1}], 1024, "the choir's vault: brown gone golden, small gilt stars", ["#9a7a4c", "#8a6b40", "#ae8e5e", "#d8b768"])
    P["lime"] = pat(5, 5, [CL(0, 2, f=2, a=1.4), CL(0, 1, f=5, a=1.2, alpha=.4), SPK(1, 2, g=.012, a=.3, alpha=.3)], 1024, "limewash", ["#e6e1d6", "#dad4c7", "#efebe2", "#c9c2b4"])
    st = lambda W, H, n, m, pal, about, s=3, vary=.1: pat(W, H, [rect(0, 0, W, H, 4), *[{"shape": "rect", "w": c2(w - .025), "h": c2(h - .022), "r": .02, "at": [c2(x), c2(y)], "fill": f, "vary": vary, "seed": s + j} for j, (x, y, w, h, f) in enumerate(_courses(W, H, n, m, s))], CL(0, 1, f=7, a=1.0, alpha=.22), SPK(3, 2, g=.012, a=.4, alpha=.25)], 1024, about, pal)
    P["rubble"] = st(3.6, 2.7, 13, 8, ["#a39174", "#968469", "#b09e7e", "#85775f", "#7f7260", "#9b7d63"], "Carolingian quarry stone in rough courses: sandstone, greywacke, a brick now and then", 5)
    P["ashlar"] = st(3.6, 2.7, 8, 5, ["#beaf91", "#b3a486", "#c9bb9e", "#a2947a", "#a0927a", "#ab9a7b"], "dressed blocks of warm stone", 8, .07); P["choir ashlar"] = st(3.6, 3.2, 8, 5, ["#988e7d", "#8a8272", "#aca18b", "#7b7466", "#7a7363", "#a2967e"], "the choir's blocks: old dark ones, light new ones", 11, .1)
    P["paving"] = pat(1.8, 1.8, [rect(0, 0, 1.8, 1.8, 4), *[{"shape": "rect", "w": .172, "h": .134, "r": .02, "at": [c2(-.9 + .18 * (i + .5) + (.09 if j % 2 else 0)), c2(-.9 + .15 * (j + .5))], "fill": (i * 7 + j * 5) % 4, "vary": .08, "seed": i * 13 + j} for i in range(10) for j in range(12)], CL(0, 1, f=4, a=1, alpha=.2)], 1024, "granite setts in rows", ["#8c8781", "#7d7974", "#9a958d", "#86807a", "#5d5954"])
    P["court"] = pat(2.4, 2.4, [rect(0, 0, 2.4, 2.4, 1), *[rect(-.6 + 1.2 * i, -.6 + 1.2 * j, .98, .98, 0, vary=.06) for i in range(2) for j in range(2)], CL(0, 1, f=6, a=1, alpha=.4)], 512, "a court's paving: dark setts framed by pale stone", ["#7f7a72", "#b4ac9b"])
    P["net"] = pat(.9, .9, [rect(0, 0, .9, .9, 6), *[{"shape": "poly", "n": 4, "r": .046, "rot": 0, "at": [c2(-.45 + .075 * i + (.0375 if j % 2 else 0)), c2(-.45 + .0375 * j)], "fill": [0, 3, 1, 5, 0, 2, 3, 4, 1, 0, 3][(i * 5 + j * 3 + i * j) % 11], "vary": .12, "seed": i + 9 * j} for i in range(13) for j in range(25)]], 512, "small panes of red, blue and white: Wendling's windows of 1949-51", ["#2f4c9c", "#a13540", "#d5d3e2", "#22356f", "#6e3a78", "#b9616e", "#14131a"])
    P["net fine"] = pat(.6, .6, [rect(0, 0, .6, .6, 1), *[rect(-.225 + .15 * i, -.225 + .15 * j, .14, .14, (0, 2, 3)[(i + 2 * j) % 3], vary=.06, rot=0) for i in range(4) for j in range(4)], *[circ(-.225 + .15 * i, -.225 + .15 * j, .035, 4) for i in range(4) for j in range(4) if (i + j) % 2]], 512, "pale panes, a coloured one between", ["#dfe6e2", "#2a2c2e", "#cfd9dc", "#e9e4cf", "#7fa0c0"])
    P["sash"] = pat(1.05, 1.5, [rect(0, 0, 1.05, 1.5, 1), CL(1, 2, f=2, a=1.4, alpha=.6), *[rect(s * .49, 0, .07, 1.5, 0) for s in (-1, 1)], *[rect(0, y, 1.05, .07, 0) for y in (-.715, .27, .715)], rect(0, 0, .08, 1.5, 0), *[rect(s * .26, -.24, .02, .95, 0) for s in (-1, 1)]], 256, "a house's window: white sashes, dark panes", ["#d9d7d0", "#39434a", "#5a6871"])
    P["lattice"] = pat(.6, .6, [rect(0, 0, .6, .6, 0), CL(0, 2, f=2, a=1.3, alpha=.6), rect(0, 0, .03, .6, 1), rect(0, 0, .6, .03, 1), rect(.3, 0, .03, .6, 1), rect(0, .3, .6, .03, 1), *[ring(x, y, .1, .022, 1) for x in (-.15, .15) for y in (-.15, .15)], *[ring(x, y, .045, .016, 1) for x in (-.15, .15) for y in (-.15, .15)], *[{"shape": "line", "from": [c2(x + a * .1), c2(y + b * .1)], "to": [c2(x + a * .15), c2(y + b * .15)], "stroke": 1, "line": .016} for x in (-.15, .15) for y in (-.15, .15) for a in (-1, 1) for b in (-1, 1)]], 512, "a bronze lattice of rings before pale glass", ["#dfe3dc", "#24251f", "#f0ecd8"])
    P["plain"] = pat(1.8, 1.8, [CL(0, 2, f=2, a=1.3, alpha=.7), CL(0, 1, f=5, a=1.1, alpha=.35), SPK(3, 2, g=.01, a=.35, alpha=.22)], 512, "dressed stone", ["#b9ab8e", "#a99c80", "#c8bb9f", "#8c816a"])
    P["oak"] = pat(1.2, .6, [CL(0, 1, f=2, a=1.2), *[line([(-.6, y), (-.2, y + .012 * (i % 3 - 1)), (.2, y - .01 * (i % 2)), (.6, y)], 1 if i % 3 else 2, .006, alpha=.45) for i, y in enumerate(-.28 + .04 * j for j in range(15))]], 512, "oiled oak", ["#5a4431", "#4f3b2a", "#665039"])
    P["stucco"] = pat(3.0, 3.0, [CL(0, 1, f=2, a=1.1), *[z for x, y in ((-.75, -.75), (.75, .75)) for z in (ring(x, y, .42, .05, 2), ring(x, y, .43, .015, 1), {"shape": "petals", "n": 8, "r": .3, "inner": .04, "w": .1, "fill": 2, "at": [x, y], "stroke": 1, "line": .01})], *[z for x, y in ((-.75, .75), (.75, -.75)) for z in (scroll(x, y, .4, 1, 1, .05), scroll(x, y, .4, 1, 2, .03))]], 1024, "white stucco, its relief a shade lighter and darker", ["#e9e8e3", "#d5d5d0", "#f5f4f0"])
    P["lintel"] = pat(2.9, .44, [CL(0, 1, f=3, a=1.1), *words("SANCTISSIMUM TEMPLUM VIRGINIS", -1.35, 1.35, .04, .12, 2, .017), *words("MARIAE DEVOTE MEMENTO INGREDI", -1.35, 1.35, -.16, .12, 2, .017)], 1024, "the lintel: remember to enter devoutly the most holy church of the Virgin Mary", ["#cbc3b2", "#bcb4a2", "#5b5145"], repeat=False); return P


def _courses(W, H, n, m, s):
    """stones in n uneven courses, about m to a course; the tile closes round its edges"""
    q = random.Random(s); hs = [q.uniform(.8, 1.25) for _ in range(n * 1)]; k = H / sum(hs); y = -H / 2; out = []
    for h in hs:
        h *= k; ws = [q.uniform(.6, 1.6) for _ in range(m)]; e = W / sum(ws); x = -W / 2 + q.uniform(0, .5)
        for w in ws: w *= e; out.append((x + w / 2, y + h / 2, w, h, q.choice([0, 0, 1, 2, 2, 3, 5]))); x += w
        y += h
    return out


def patterns():
    P = {f"verse {i}": verse(i) for i in range(8)}; P.update({f"elders {v}": elders(v) for v in (0, 1)}); P.update({f"gore {k}": gore(k) for k in ("christ", "plain", "man", "lion", "ox", "eagle")}); P.update({f"drum {v}": drum(v) for v in range(4)}); P.update({f"vault {k}": vaults(k) for k in ("scrolls", "stars", "gallery", "band")}); P.update(marbles()); P.update(gold_work()); P.update(painted()); return {f"aachen {k}": v for k, v in P.items()}


def rules(role):
    R = []; used = set()
    def add(r, pattern=None, palette=None, **k):
        used.add(r)
        if role.get(r): R.append({"parts": sorted(role[r]), **({"pattern": pattern} if pattern else {}), **({"palette": palette} if palette else {}), **k})
    for i in range(8): a = PI / 4 * i; add(f"inscription {i}", T + f"verse {i}", None, align="part", whole=True, moss=False); add(f"drum mosaic {i}", T + f"drum {i % 4}", None, align="part", moss=False)
    for i in range(8):
        a = PI / 4 * i; at = lambda r: [r4(r * math.cos(a)), r4(r * math.sin(a))]; big = lambda r, e: (lambda p: [r4(p[0] - e), r4(p[1] - e), r4(p[0] + e), r4(p[1] + e)])(at(r)); turn = 45 * i - 90
        add(f"dome elders {i}", T + f"elders {i % 2}", None, at=at(6.355), within=big(6.355, 6), turn=turn, moss=False); add(f"dome gore {i}", T + "gore " + ("christ" if i == 0 else "plain" if i % 2 == 0 else ("man", "lion", "ox", "eagle")[i // 2]), None, at=at(2.75), within=big(2.75, 6), turn=turn, moss=False)
    add("drum band", T + "vault band", ["#8a6a30", "#e0bd68", "#b58a38", "#7d3029", "#2c4676", "#ece4d2"], align="part", moss=False); add("drum reveal", T + "vault gallery", None, scale=.6); add("vault scrolls", T + "vault scrolls", map="plan"); add("vault stars", T + "vault stars", map="plan"); add("gallery vault", T + "vault gallery", map="plan"); add("gallery vault wedge", T + "vault stars", map="plan")
    # marble and floors
    add("pier marble", T + "slabs", offset=[0, 0]); add("pier marble up", T + "slabs", ["#cdd2d6", "#b2bcc6", "#dfe2e3", "#8c99a8", "#a9aaa8", "#69747f"], offset=[0, 0]); add("ambulatory marble", T + "fields", None, align="part"); add("gallery marble", T + "fields", ["#c3c3bb", "#a7b3ac", "#cbcabf", "#84928d", "#eae7dc", "#5b5650", "#6b3a3c", "#4f6a5a"], align="part"); add("marble plinth", T + "revet", ["#6f6a66", "#5d5956", "#827c77", "#494543"]); add("cornice stone", T + "plain", ["#d2c6ac", "#c3b699", "#e0d6bf", "#a39678"]); add("impost", T + "plain", ["#d9d3c6", "#cac3b5", "#e6e1d6", "#a9a294"]); add("bridge marble", T + "plain", ["#d6d2c8", "#c5c1b7", "#e4e0d7", "#a29d92"]); add("capital marble", T + "plain", ["#dbd5c8", "#cbc5b7", "#e8e3d8", "#aaa396"])
    add("arch light", T + "plain", ["#dcd8ce", "#ccc8be", "#e8e5dd", "#aeaaa0"]); add("arch dark", T + "plain", ["#454a50", "#3a3f45", "#555b61", "#6d7379"]); add("porphyry", "stone/granite", ["#6c3d40", "#5a3034", "#7d4c4d", "#9a7674"]); add("granite grey", "stone/granite", ["#777a7c", "#64686b", "#8b8e8f", "#4c5053"]); add("granite green", "stone/granite", ["#56665d", "#47564e", "#68786e", "#879389"]); add("granite red", "stone/granite", ["#94665c", "#82564d", "#a7796d", "#5d4541"])
    add("octagon floor", T + "floor", None, at=None) if False else add("octagon floor", T + "floor"); add("ambulatory floor", T + "floor"); add("ambulatory floor wedge", T + "floor plain"); add("gallery floor", T + "floor plain"); add("gallery floor wedge", T + "floor plain", ["#b9b3a7", "#96958f", "#66635f", "#5b4a46"]); add("threshold", T + "plain", ["#a9a49a", "#979389", "#bbb6ac", "#7d796f"]); add("granite step", T + "plain", ["#b5ab9b", "#a59b8a", "#c4bbac", "#898070"])
    add("window reveal", T + "revet"); add("hall wall", T + "ashlar", ["#d8d0c0", "#d2c9b8", "#ddd6c7", "#c4baa7", "#cfc6b4", "#d6cdbc"], offset=[0, 0]); add("room wall", T + "ashlar", ["#d6cdba", "#d0c6b2", "#dbd3c1", "#c2b7a1", "#cdc2ae", "#d3c9b5"], offset=[0, 0]); add("hall vault", T + "lime", offset=[0, 0]); add("room vault", T + "lime", ["#ddd5c4", "#d0c7b4", "#e8e1d3", "#bcb19b"], offset=[0, 0]); add("hall floor", T + "floor plain", ["#8a8883", "#75736f", "#55534f", "#a8a49a"]); add("stair wall", "stone/rubble", ["#9a8c74", "#877a64", "#ada087", "#6d624f"]); add("stair floor", "floors/flagstones", ["#8e887c", "#7f796e", "#9d978b", "#645f55"])
    # outside stone
    add("rubble", T + "rubble", offset=[0, 0]); add("rubble pink", T + "rubble", ["#b0977a", "#9c8369", "#c4ae90", "#847060", "#a2917a", "#a67a62"], offset=[0, 0]); add("rubble brick", T + "rubble", ["#a18b70", "#8f7860", "#b39c7f", "#7a6a5a", "#938470", "#985f49"], offset=[0, 0]); add("ashlar base", T + "ashlar", ["#8f8a80", "#7e7970", "#a09b90", "#69655d", "#77726a", "#8a7f6d"], offset=[0, 0]); add("ashlar gold", T + "ashlar", offset=[0, 0]); add("sandstone", T + "plain", ["#b9ab8e", "#a7997d", "#cabda2", "#857a64"]); add("sandstone pale", T + "plain", ["#cfc3a8", "#beb195", "#ddd3bc", "#978b72"]); add("bridge stone", T + "ashlar", ["#aaa08c", "#978d7a", "#bdb39f", "#7e7566", "#8f8674", "#9f9079"]); add("bluestone", T + "plain", ["#96958e", "#898882", "#a3a29a", "#73726d"]); add("bluestone pale", T + "ashlar", ["#b4b2aa", "#b0aea6", "#b8b6ae", "#aaa8a0", "#a3a199", "#b2aea5"], offset=[0, 0]); add("portal stone", T + "plain", ["#c9c0ae", "#bab19e", "#d6cebd", "#9c9381"])
    add("portal words", T + "lintel", None, align="part", whole=True); add("tracery", T + "plain", ["#a59b86", "#938a76", "#b7ad98", "#756d5d"]); add("choir ashlar", T + "choir ashlar", None, scale=.75, offset=[0, 0]); add("chapel ashlar", T + "choir ashlar", ["#a59a84", "#978c78", "#b8ac94", "#7a7265", "#8a8170", "#ada088"], scale=.75, offset=[0, 0]); add("chapel stone", T + "plain", ["#c2b69e", "#b1a58c", "#d1c7b1", "#91866f"]); add("choir stone", T + "plain", ["#9d8f78", "#8b7e68", "#afa189", "#6f6350"]); add("chapel wall", T + "ashlar", ["#d9d1c0", "#d4cbb9", "#ded6c6", "#c6bca9", "#d0c7b5", "#d7cebd"], offset=[0, 0]); add("choir wall", T + "ashlar", ["#96856b", "#8e7d64", "#a08f74", "#84745c", "#83735b", "#928168"], offset=[0, 0]); add("stall panel", T + "oak panels", None, scale=.48, align="part"); add("choir panel", T + "oak panels", None, align="part"); add("choir painting", T + "choir painting", None, align="part"); add("choir vault", T + "choir vault", map="plan"); add("choir floor", T + "choir floor"); add("rib blue", color="#3f5688", accent="#8c3a34", pat="plaster"); add("gilt stone", color="#b08a48", accent="#8c6a32", pat="plaster"); add("travertine", "stone/travertine"); add("black marble", T + "revet", ["#33343a", "#292a2f", "#404249", "#5c5e66"]); add("chapel vault", T + "lime", ["#d9cfb8", "#ccc1a8", "#e4dcc8", "#b7ab90"], offset=[0, 0]); add("chapel floor", T + "floor plain", ["#8f8880", "#79736c", "#5d5852", "#a39c91"]); add("stucco", T + "lime", ["#e9e8e4", "#dddcd7", "#f3f2ef", "#cfcec8"], offset=[0, 0]); add("stucco white", T + "lime", ["#f1f0ec", "#e5e4df", "#f8f7f4", "#d6d5cf"], offset=[0, 0]); add("stucco dome", T + "stucco", map="plan"); add("chapel marble floor", T + "floor plain", ["#dcd7cc", "#7d7b7a", "#a7a39b", "#5d3b38"])
    # glass
    G_ = lambda r, p, pal=None, **k: add(r, p, pal, map="opening", **k)
    for i, p in enumerate(("medallion story", "window infancy", "medallion stack", "window lives", "window passion")): G_("glass story", "glass/" + p, "chartres", opening="tall", nth=[5, i], turn=90)
    G_("glass story", "glass/panel any", "chartres"); G_("glass net", T + "net"); G_("glass head", "glass/tracery diaper", "chartres"); G_("glass white", "glass/quarries", "grisaille"); G_("glass white head", "glass/tracery white", "grisaille"); G_("glass chapel", T + "net fine"); G_("glass lattice", T + "lattice"); G_("glass pale", "glass/quarries", "grisaille"); G_("glass crystal", "glass/grisaille strap", "grisaille")
    # roofs
    add("lead", "roofs/sheet metal", ["#8d9296", "#7c8286", "#9ea3a6", "#666c71"]); add("dome lead", "roofs/slate", ["#8c97a2", "#7c8894", "#9ca6b0", "#66717c"]); add("slate", "roofs/slate", ["#565c66", "#4a505a", "#646a74", "#3b414a"]); add("roof stone", T + "plain", ["#a39a86", "#918875", "#b3aa96", "#776f5e"]); add("dormer red", color="#8f4a3c", accent="#7a3d31", pat="plaster"); add("lantern wood", color="#5d666e", accent="#4d565e", pat="plaster"); add("louvre", "roofs/slate", ["#5b5f66", "#4f535a", "#686c73", "#40444a"], scale=.7); add("oak dark", T + "oak", ["#4f3b2a", "#453324", "#5a4532"]); add("oak", T + "oak", ["#8d6b48", "#80603f", "#9b7955"]); add("walnut", T + "oak", ["#5b412d", "#503826", "#684c36"]); add("oak beams", T + "oak", ["#745a40", "#694f37", "#826749"]); add("plank floor", "timber/planks", ["#8b6d4d", "#7b5f42", "#9b7d5b", "#5e4831"])
    # gold and other work
    add("pala", T + "pala", None, align="part", whole=True, moss=False); add("ambo gold", T + "ambo", None, align="part"); add("shrine side", T + "shrine side", None, align="part", whole=True); add("shrine roof", T + "shrine roof", None, align="part"); add("shrine end", T + "shrine end", None, align="part", whole=True); add("chandelier words", T + "chandelier", None, map="revolve", count=2, align="part")
    for r, c, a in (("gilt", "#d3a548", "#a97f30"), ("gilt copper", "#cb9a41", "#9c722a"), ("window bronze", "#3d4034", "#2e3027"), ("railing bronze", "#3a3c34", "#4f5140"), ("door bronze", "#4f4a3a", "#3a372b"), ("dark bronze", "#4b5146", "#3a4037"), ("steel black", "#2b2d2f", "#1f2122"), ("steel pale", "#b9bdc0", "#999da1"), ("iron", "#33353a", "#26282c"), ("verdigris", "#5f8478", "#4d7065"), ("tin", "#b9bcbd", "#94989a")): add(r, color=c, accent=a, pat="metal")
    for r, c, a in (("dark", "#25241f", "#1c1b18"), ("dark opening", "#2c2b29", "#201f1e"), ("hidden", "#8d8371", "#7d7463"), ("clock", "#26374f", "#1d2b40"), ("wax", "#eee4c9", "#dccfae"), ("flame", "#ffd98a", "#ffbf52"), ("lilies", "#f3efe6", "#e4a9b4"), ("leaves", "#4e6d3d", "#3e5931"), ("agate", "#8f6a58", "#6d4d45"), ("ivory", "#dfe3dc", "#c3cbc6"), ("alabaster", "#efc98a", "#e0ab5e"), ("rush", "#b7965e", "#9c7e4c"), ("curtain", "#6f2c2f", "#5c2427"), ("carved figure", "#b08c68", "#957353"), ("dark glass", "#3a444b", "#55626b"), ("lamp glass", "#f4e6bf", "#e3d3a4"), ("sash", "#d9d7d0", "#c6c4bc"), ("street door", "#4b5c50", "#3c4a41"), ("awning", "#a8453a", "#93392f"), ("shop front", "#4a4440", "#3a3532"), ("flag blue", "#2f62ab", "#28559a"), ("flag white", "#f2f1ec", "#e4e3dd"), ("house trim", "#cfc8b8", "#bdb5a3"), ("house base", "#8f8a80", "#7e7970"), ("stucco ", "#fff", "#eee")): add(r, color=c, accent=a, pat="plaster")
    add("bronze pale", T + "plain", ["#6f6a4c", "#615c41", "#80795a", "#4b4733"]); add("clear glass", "materials/paint", ["#c9d6d8", "#bccbce", "#d6e0e1", "#a9babd"], opacity=.16, moss=False); add("water", "materials/paint", ["#86a3a6", "#779599", "#98b3b5", "#648388"], opacity=.7, moss=False); add("parian", T + "plain", ["#e6e1d6", "#d8d2c5", "#efebe2", "#b9b1a1"]); add("throne steps", T + "plain", ["#c4bfb3", "#b4aea1", "#d0cbc0", "#958f82"]); add("altar marble", T + "plain", ["#dcd3c1", "#cdc4b1", "#e8e0d1", "#a99f8b"])
    add("sash pane", T + "sash", None, align="part", whole=True); add("yew", "materials/grass", ["#3f5a35", "#334a2b", "#4e6b41", "#273a21"]); add("lawn", "materials/grass"); add("foliage 0", "materials/grass", ["#5d7d3f", "#4d6b33", "#6f904f", "#3f572a"]); add("foliage 1", "materials/grass", ["#6b8445", "#5a7138", "#7d9755", "#485c2d"]); add("flowers pink", "materials/flower coat", ["#4c7a35", "#c8447a", "#d9748f", "#e8e4dc", "#c05a86", "#d5662f"]); add("flower box", "materials/flower coat", ["#4c7a35", "#c8447a", "#e9e3da", "#d9748f", "#5d8a42", "#c05a86"]); add("terracotta", color="#a8694c", accent="#8f573e", pat="plaster"); add("bark", "timber/bark")
    add("paving", T + "paving"); add("court paving", T + "court"); add("house quarry", T + "rubble", ["#9a9083", "#877d71", "#aca294", "#736a60", "#8a8177", "#94705e"], offset=[0, 0]); add("house brick", "stone/brick", ["#97604b", "#86523f", "#a87059", "#b9a68d"], offset=[0, 0]); add("house red", T + "lime", ["#a9503d", "#9a4634", "#b65d49", "#873b2b"], offset=[0, 0]); add("house cream", T + "lime", ["#ddd0b2", "#cfc1a2", "#e8ddc4", "#b9aa8a"], offset=[0, 0]); add("house rose", T + "lime", ["#c9a08c", "#bb917d", "#d6b09d", "#a37b68"], offset=[0, 0]); add("house ochre", T + "lime", ["#cfae76", "#c09e66", "#dcbf8c", "#a68651"], offset=[0, 0])
    print("roles without a rule:", sorted(set(role) - used)); return R


ABOUT = """AACHEN CATHEDRAL as it stands today (2026), after the restorations that ended in 2014 and the mosaics' of 2011. The core is Charlemagne's palace chapel, built by Odo of Metz about 793-805; the choir was dedicated in 1414, the chapels are of 1367-1487, the Hungarian chapel by Joseph Moretti of 1756-67, the porch of 1788, the tower and its spire of 1879-84, the dome's mosaic of 1880-81 (Salviati after Jean-Baptiste de Bethune), marble and the other mosaics by Hermann Schaper of 1902-13, the choir's glass of 1949-51 (Wendling, Buschulte, Benner, Geyer). SOURCES: the plan and the section in Dehio and von Bezold, scaled; outlines, heights, trees and lamps from OpenStreetMap (tools/archgen/osm/aachen-cathedral.json, """ + ATTR + """); published measures: the vault's crown 31.40 m, the octagon 14.45 m across, the choir 25 x 13 x 32 m with windows of 25.55 m, the spire 74 m, Wolf's Door 3.95 x 2.75 m, railings 4.27 x 1.24 m, the Barbarossa chandelier 4.16 m; the dedication's verses after the published text, one to a side as the photographs show them. WALKABLE: from the Domhof through the porch and the hall into the octagon, all round the ambulatory, over the altar's steps into the choir; the chapel of Saints Nicholas and Michael and the Hungarian chapel; up either of the two Carolingian stairs to the gallery, round it past Charlemagne's throne and the organ; up the north stair to the tower room, out to the relics' gallery over the Domhof and across the bridge to the octagon's shut loft door. ESTIMATED: the stairs' steps (known are the round wells and thick newels), the northern stair's run above the gallery, the tower room, the insides of both chapels (known are their outlines and, of the Hungarian one, its dome and altar), places of chairs, stalls and lamps, the run of the marble's slabs. SIMPLIFIED: figures, glass and mosaics are our own drawings after the originals' subjects; the Pala d'Oro's scenes and the shrines' reliefs are types; the bronze she-bear is carved freely. SHUT: the chapels of Saint Anne, Saint Matthias, Saints Charles and Hubert, the loft, the treasury, the cloister. NOT SHOWN: the houses round the squares and Saint Foillan's, the crypts, the excavations, the upper floors of the chapels. Written by tools/archgen/aachen.py."""


def write(Y, doors):
    pats = patterns(); path = os.path.join(ROOT, "assets/patterns/painted.json"); text = open(path).read()      # (only this building's lines)
    text = re.sub(r',\n    "aachen [^"]*": \{"size".*', lambda m: "," if m.group().endswith(",") else "", text); text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text); end = re.search(r"\s*\}\s*\}\s*$", text)
    text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]; json.loads(text); open(path, "w").write(text)
    D = Doc(); LATE = ("alabaster", "the chandelier", "Barbarossa", "the Madonna", "choir's keystones", "painted ribs", "the chain's", "flower balls", "western block's quoins", "great crucifix", "dormers", "Matare", "the ambo's desk", "western block's strings", "Shrine of Mary's glass case", "Shrine of Charlemagne's glass case", "Shrine of Mary's panes", "Shrine of Charlemagne's panes", "windows' dressed frames"); foot = lambda d: (min(d["verts"][1::3]) if d["type"] == "mesh" else 0) + min(a[1] for a in d["at"])
    for n, d, about in sorted(Y.parts, key=lambda p: (p[0].startswith(LATE), foot(p[1]) - (.6 if re.search(r"floor|flat roofs by|paving|threshold|lawn", p[0]) and p[1]["type"] == "mesh" else .3 if "step" in p[0] and p[1]["type"] == "mesh" else 0))): D.add(n, d, about)
    from aachen_furnish import STATUES
    for n, d in STATUES.items(): D.add(n, d)
    for i, (n, P_, y0, y1) in enumerate(SPACES): D.add(f"room {i + 1}: {n}", {"type": "interior", "plan": {"points": P_}, "height": r4(y1 - y0), "at": [[0, r4(y0), 0, 0]]})
    if doors: D.add("doors", {"type": "marker", "role": "door", "at": [d[0] for d in doors], "data": {"w": [r4(d[1]) for d in doors], "h": [r4(d[2]) for d in doors]}})
    f = f"assets/architecture/{NAME}.json"; D.write(f, "Aachen Cathedral", ABOUT, params={"detail": 4, "footW": 146, "footD": 150}, site={"origin": True}, railing=False, era="793-805, choir 1355-1414, tower 1879-84", region="Germany, Aachen", signature=["folded dome", "octagon", "choir roof", "tower's spire"], facts={"length m": 74, "height m": 74, "vault m": 31.4, "architect": "Odo of Metz", "built": "793-805", "choir": "1355-1414", "world heritage": 1978, "sources": "Dehio and von Bezold; OpenStreetMap (ODbL 1.0); Aachener Dom (aachenerdom.de); Wikipedia (de, en)"})
    f = os.path.join(ROOT, f); t = re.sub(r"\[\s+(-?[\d.][^\[\]{}\"]*?)\s+\]", lambda m: "[" + re.sub(r",\s+", ",", m[1]) + "]", open(f).read()); open(f, "w").write(re.sub(r"(\d)\.0(?=[,\]])", r"\1", t))
    write_json(f"assets/finishes/{NAME}.json", {"name": "Aachen Cathedral", "building": f"architecture/{NAME}", "_about": "Aachen Cathedral (tools/archgen/aachen.py): gold mosaic, veined marble in slabs, banded arches, quarry stone and later ashlar, slate and lead.", "stone": {"color": "#b3a78f", "accent": "#9d917a", "pat": "plaster"}, "rules": rules(Y.role)})
    write_json(f"assets/doors/{NAME}.json", {"name": "Aachen Cathedral", "building": NAME, "_about": "oak leaves to the relics' gallery and the bridge", "doors": [{"markers": True, "near": [[d[0][0], d[0][2]] for d in doors], "look": "panel", "color": "#5a412c", "accent": "#443020", "leaves": 1}]})
    index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}"), ("Doors", f"doors/{NAME}")); print("json", os.path.getsize(f) // 1000, "kB, parts", len(D.parts), "doors", len(doors))
