# SANSSOUCI'S ROOMS as patterns (docs/patterns.md): the white and gold rocaille of the concert room and the gallery, the Voltaire room's
# yellow lacquer with its carved and painted flowers, fruit and birds, the cedar library, the gilt web of the music room's ceiling, the
# Marble Hall's coffered dome and its inlaid floor of vines. Schemes after the rooms, not copies of them. A wall's tile is H high:
# from the floor to the cornice.
import math
from rotonda_paint import c2, rect, line, blob
import json, re

H = 5.35                                               # a room's wall: floor to cornice
B = -H / 2
GOLD, LIGHT, UMBER = "#c89b3c", "#ecd083", "#7d5a1e"
frame = lambda x, y, w, h, t, f, **kw: {"shape": "frame", "w": c2(w), "h": c2(h), "t": t, "at": [c2(x), c2(y)], "fill": f, **kw}
dots = lambda pts, r, f, **kw: {"shape": "circle", "r": r, "at": [[c2(x), c2(y)] for x, y in pts], "fill": f, **kw}
both = lambda f: [l for s in (-1, 1) for l in f(s)]


def scroll(x, y, r, s=1, t=1, col=GOLD, w=.05):
    """a C-scroll with its curl and three leaves, r tall, opening to the side s and up (t 1) or down"""
    p = lambda a, b: (x + s * a * r, y + t * b * r)
    return [line([p(0, 0), p(.55, .12), p(.8, .55), p(.55, .95), p(.2, .85), p(.25, .62), p(.42, .66)], col, w), line([p(.05, .02), p(.6, .2), p(.72, .55)], LIGHT, w * .35),
            *[blob([p(.75, .3 + k * .2), p(1.08, .34 + k * .24), p(.8, .42 + k * .2)], col) for k in range(3)]]


def leafy(pts, col="#4f6b3a", every=1):
    """a stem through the points, a leaf to each side at every one"""
    out = [line(pts, col, .02)]
    for i, (x, y, *_) in enumerate(pts[::every]):
        for s in (-1, 1): out.append({"shape": "lens", "r": .075, "w": .045, "rot": (55 if s > 0 else 125) + 23 * (i % 3), "at": [c2(x + s * .07), c2(y + .03)], "fill": col})
    return out


def rocaille():
    """slots: the wall, the panel, the dado, a line's shade, the ornament"""
    W = 2.5
    top, foot = B + 4.95, B + 1.15
    L = [rect(0, B + .45, W, .9, 2), rect(0, B + .93, W, .07, 1), rect(0, B + .9, W, .02, 3), frame(0, B + .47, W - .35, .56, .035, 4), rect(0, B + .06, W, .12, 1),
         rect(0, (top + foot) / 2, W - .3, top - foot, 1), frame(0, (top + foot) / 2, W - .3, top - foot, .045, 4), frame(0, (top + foot) / 2, W - .5, top - foot - .2, .015, 3)]
    for s in (-1, 1):
        L += scroll(s * .06, top - .55, .62, s, 1, 4) + scroll(s * .06, foot + .5, .5, s, -1, 4) + scroll(s * (W / 2 - .2), top - .15, .42, -s, -1, 4) + scroll(s * (W / 2 - .2), foot + .15, .36, -s, 1, 4)
        L += [line([(s * .07, foot + .55), (s * .3, foot + 1.0), (s * .12, foot + 1.5), (s * .34, foot + 2.0), (s * .1, foot + 2.5), (s * .05, foot + 2.9)], 4, .03),
              dots([(s * (.3 + .05 * k), foot + .95 + k * .5) for k in range(4)], .04, 4)]
    L += [{"shape": "petals", "n": 9, "r": .24, "inner": .05, "w": .09, "fill": 4, "at": [[0, c2(top - .2)], [0, c2(foot + .3)]]}, dots([(0, top - .2), (0, foot + .3)], .06, LIGHT)]
    return {"size": [W, H], "palette": ["#e9e4d6", "#f6f2e8", "#ece7da", "#c9bfa6", GOLD], "res": 1024, "ground": 0, "_about": "Sanssouci: a room's boiserie, white with gilt rocaille: the dado, a panel framed in scrolls", "layers": L}


def flower(x, y, r, col):
    return [{"shape": "petals", "n": 6, "r": r, "inner": .02, "w": r * .55, "fill": col, "at": [c2(x), c2(y)]}, dots([(x, y)], r * .32, "#e8c04a")]


def bird(x, y, h, body, wing, s=1):
    p = lambda pts: [(x + s * a * h, y + b * h) for a, b in pts]
    return [line(p([(-.05, 0), (-.03, .3)]), UMBER, .012), line(p([(.08, 0), (.05, .3)]), UMBER, .012), blob(p([(-.75, .1), (-.2, .28), (.15, .35), (.3, .6), (.25, .82), (.1, .85), (0, .7), (-.2, .55)]), body),
            blob(p([(-.6, .22), (-.05, .35), (.08, .55), (-.1, .6), (-.3, .45)]), wing), dots(p([(.2, .86)]), .13 * h, body), blob(p([(.3, .9), (.48, .82), (.3, .8)]), "#c98a2e"), dots(p([(.23, .89)]), .025 * h, "#201810")]


def voltaire():
    W = 3.0
    top, foot = B + 5.0, B + 1.05
    L = [{"field": "cloud", "colors": [0, 1], "freq": 2, "amount": .35}, rect(0, B + .42, W, .84, 1), frame(0, B + .44, W - .3, .56, .04, 2), rect(0, B + .88, W, .08, 2)]
    for q in (-1, 1): L += [frame(q * W / 4, (top + foot) / 2, W / 2 - .16, top - foot, .045, 2, stroke=3, line=.008)]
    FL = ["#c9574a", "#e9dcc8", "#6f86b0", "#d98a3e", "#b04a66"]
    for q in (-1, 1):
        x = q * W / 4
        hang = [(x - .5, top - .12), (x - .28, top - .42), (x, top - .5), (x + .28, top - .42), (x + .5, top - .12)]
        L += leafy(hang)
        for k, (a, b) in enumerate(hang): L += flower(a, b, .13, FL[(k + (q > 0)) % 5])
        drop = [(x + .02 * math.sin(3 * k), top - .6 - .17 * k) for k in range(6)]
        L += leafy(drop)
        for k, (a, b) in enumerate(drop[::2]): L += flower(a + .05, b, .1, FL[(2 * k + (q > 0)) % 5])
    # the left panel: an apple branch over a mound of grapes, figs; a parrot over it. The right: a crane before reeds, a basket of fruit
    x = -W / 4
    trunk = [(x + .05, foot + .3), (x + .1, foot + .8), (x - .05, foot + 1.25), (x + .08, foot + 1.75)]
    L += [line(trunk, "#6d4a2a", .06)] + leafy([(x + .1, foot + .8), (x + .32, foot + 1.05), (x + .42, foot + 1.35)]) + leafy([(x - .03, foot + 1.15), (x - .28, foot + 1.35), (x - .4, foot + 1.65)]) + leafy(trunk[1:])
    L += [dots([(x + .35, foot + .98), (x - .3, foot + 1.28), (x + .15, foot + 1.6), (x - .12, foot + .95), (x + .42, foot + 1.45)], .075, "#b3352b"), dots([(x - .42 + .07 * i + .035 * (j % 2), foot + .34 - .06 * j + .1) for i in range(5) for j in range(4)], .042, "#3b3a5e"),
          dots([(x + .3, foot + .25), (x + .45, foot + .3)], .09, "#7a5a78"), *bird(x - .02, foot + 2.02, .42, "#3f7d4a", "#c9574a", 1), line([(x - .35, foot + 2.02), (x + .35, foot + 2.0)], "#6d4a2a", .03)]
    x = W / 4
    L += [line([(x + .08, foot + .15), (x + .06, foot + .75)], UMBER, .025), line([(x - .06, foot + .15), (x - .02, foot + .75)], UMBER, .025),
          blob([(x - .4, foot + .75), (x - .1, foot + 1.0), (x + .15, foot + 1.1), (x + .2, foot + .85), (x, foot + .7)], "#d9d3c4"), line([(x + .14, foot + 1.0), (x + .3, foot + 1.35), (x + .14, foot + 1.6), (x + .22, foot + 1.85)], "#d9d3c4", .06),
          dots([(x + .22, foot + 1.88)], .06, "#b3352b"), blob([(x + .27, foot + 1.9), (x + .52, foot + 1.82), (x + .27, foot + 1.84)], "#8a6a2a")]
    for d in (-.5, -.38, .42, .52): L += leafy([(x + d, foot + .12), (x + d + .04, foot + .6), (x + d - .02, foot + 1.0 + d * .4)], "#5f7a44")
    L += [*bird(x - .1, foot + 2.55, .3, "#c98a3e", "#5b7da3", -1), line([(x - .3, foot + 2.55), (x + .25, foot + 2.57)], "#6d4a2a", .025)]
    return {"size": [W, H], "palette": ["#e6c56c", "#dcb75a", "#f1dfa6", "#b28a3a"], "res": 2048, "ground": 0, "_about": "Sanssouci's Voltaire room: yellow lacquer, garlands of flowers, an apple branch and grapes, a crane, parrots", "layers": L}


def cedar():
    W = 2.4
    L = [{"field": "grain", "colors": [0, 1], "freq": 3, "turns": 8, "amount": .7}, rect(0, B + .5, W, .06, 2), rect(0, B + .95, W, .07, 2), frame(0, B + 3.0, W - .3, 3.7, .05, 2), {"shape": "ring", "r": .5, "w": .05, "at": [0, c2(B + 4.2)], "fill": GOLD}, {"shape": "circle", "r": .45, "at": [0, c2(B + 4.2)], "fill": UMBER}]
    for s in (-1, 1): L += scroll(s * .5, B + 3.2, .55, s, 1) + scroll(s * .06, B + 1.75, .5, s, -1) + leafy([(s * .85, B + 1.5), (s * .8, B + 2.2), (s * .9, B + 2.9), (s * .75, B + 3.6)], GOLD)
    L += [{"shape": "petals", "n": 9, "r": .2, "inner": .04, "w": .08, "fill": GOLD, "at": [[0, c2(B + 4.2)], [0, c2(B + 2.0)]]}]
    return {"size": [W, H], "palette": ["#7a4526", "#92572f", "#5d331b"], "res": 1024, "ground": 0, "_about": "Sanssouci's library: cedar panelling with gilt bronze rocaille", "layers": L}


def web(W, L_):
    """the music room's ceiling: a gilt spider's web in the middle, trellis bowers in the corners, vines between"""
    n = 24
    at = lambda r, a: (r * 1.15 * math.cos(a), r * math.sin(a))
    L = []
    for k in range(n): L.append(line([at(.25, 2 * math.pi * k / n), at(2.1, 2 * math.pi * k / n)], GOLD, .03))
    for j in range(1, 8):
        r = .27 * j + .2
        L += [line([at(r, 2 * math.pi * k / n), at(r * .955, 2 * math.pi * (k + .5) / n), at(r, 2 * math.pi * (k + 1) / n)], GOLD, .026) for k in range(n)]
    L += [{"shape": "petals", "n": 12, "r": .3, "inner": .04, "w": .1, "fill": GOLD}, dots([(0, 0)], .1, LIGHT)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (W / 2 - .15), sy * (L_ / 2 - .15)
            c = lambda a, b: (cx - sx * a, cy - sy * b)
            L += [line([c(0, 2.6), c(1.0, 2.2), c(2.0, 1.2), c(2.6, 0)], GOLD, .09), line([c(0, 2.35), c(.9, 2.0), c(1.85, 1.05), c(2.35, 0)], GOLD, .03)]
            for k in range(1, 9):
                u = .28 * k; v = 2.35 * math.sqrt(max(0, 1 - (u / 2.45) ** 2))
                L += [line([c(u, 0), c(u, v)], GOLD, .024), line([c(0, u), c(v, u)], GOLD, .024)]
            L += scroll(*c(2.7, .2), .8, -sx, -sy) + scroll(*c(.2, 2.7), .8, -sx, -sy) + leafy([c(1.2, 2.3), c(2.0, 2.6), c(2.6, 2.1), c(3.0, 1.4)], GOLD)
    for s in (-1, 1): L += leafy([(-1.4, s * (L_ / 2 - .5)), (-.7, s * (L_ / 2 - .9)), (0, s * (L_ / 2 - .6)), (.7, s * (L_ / 2 - .9)), (1.4, s * (L_ / 2 - .5))], GOLD)
    return {"size": [c2(W), c2(L_)], "repeat": False, "palette": ["#f7f4ec", "#e6dfcd"], "res": 2048, "ground": 0, "_about": "Sanssouci's concert room, its ceiling: a gilt spider's web, bowers of trellis in the corners", "layers": L}


def sun(D):
    L = [{"shape": "circle", "r": c2(D / 2 - .3), "fill": 1}, {"shape": "ring", "r": c2(D / 2 - .25), "w": .12, "fill": GOLD}, {"shape": "star", "n": 40, "r": .95, "inner": .4, "fill": GOLD}, {"shape": "star", "n": 28, "r": .6, "inner": .5, "fill": LIGHT}, dots([(0, 0)], .2, GOLD)]
    for k in range(8):
        a = math.pi * k / 4
        L += scroll(1.75 * math.cos(a), 1.75 * math.sin(a), .7, 1 if math.cos(a) >= 0 else -1, 1 if math.sin(a) >= 0 else -1)
    return {"size": [D, D], "repeat": False, "palette": ["#c98f7c", "#a9b99a"], "res": 1024, "ground": 0, "_about": "Sanssouci's library, its ceiling: Apollo's gilt sun on sea green, a rose border", "layers": L}


def coffers():
    """an eighth of the Marble Hall's dome: gilt coffers narrowing to the eye between white bands, trophies and medallions at the foot"""
    W, h = 2.9, 6.6
    b = -h / 2
    L = [rect(0, 0, W, h, 1), *[rect(s * (W / 2 - .13), 0, .26, h, 0) for s in (-1, 1)], *[rect(s * (W / 2 - .27), 0, .04, h, 2) for s in (-1, 1)]]
    n, m = 7, 15
    for i in range(n):
        for j in range(3, m):
            x, y, s = (i - (n - 1) / 2) * .33, b + .42 * j + .3, .27
            L += [rect(x, y, s, .34, 0), frame(x, y, s, .34, .03, 3)]
            L.append({"shape": "petals", "n": 6, "r": .1, "inner": .02, "w": .05, "fill": 2, "at": [c2(x), c2(y)]})
    L += [rect(0, b + .65, W - .56, 1.2, 0), {"shape": "circle", "r": .5, "at": [0, c2(b + .68)], "fill": 1, "stroke": 2, "line": .06}, *[l for s in (-1, 1) for l in scroll(s * .5, b + .2, .75, s, 1)], rect(0, b + 1.33, W - .56, .1, 2),
          blob([(-.2, b + .4), (-.12, b + .8), (0, b + 1.0), (.14, b + .8), (.2, b + .4)], 3)]
    return {"size": [W, h], "palette": ["#f3eee1", "#c08f35", "#9a6d22", "#e6c469"], "res": 1024, "ground": 1, "_about": "Sanssouci's Marble Hall, an eighth of its dome: gilt coffers between white bands, trophies at their foot", "layers": L}


def marble(a, b):
    """the Marble Hall's floor, an oval of inlay: vines and flowers in eight fields round a wreath"""
    e = lambda f, t: (a * f * math.cos(t), b * f * math.sin(t))
    oval = lambda f, **kw: {"shape": "ellipse", "rx": c2(a * f), "ry": c2(b * f), **kw}
    L = [{"field": "cloud", "colors": [0, 1], "freq": 2, "amount": .5}, oval(.97, fill=3), oval(.95, fill=0), oval(.9, fill=4), oval(.88, fill=1), oval(.86, fill=0)]
    for k in range(8):
        t = math.pi * (k + .5) / 4
        L += [line([e(.4, t), e(.86, t)], 3, .34), line([e(.4, t), e(.86, t)], 1, .24), line([e(.4, t), e(.86, t)], 4, .04)]
        u = math.pi * k / 4
        L += leafy([e(.45 + .06 * j, u + (.1 * math.sin(j * 1.3))) for j in range(7)], "#5b6b58") + leafy([e(.8, u - .26 + .065 * j) for j in range(9)], "#6d7a5c")
        L += flower(*e(.62, u + .12), .16, "#a9574a") + flower(*e(.74, u - .1), .14, "#b98a4a") + flower(*e(.52, u - .08), .12, "#7c6a86")
    L += [oval(.4, fill=3), oval(.38, fill=0), oval(.3, fill=4), oval(.285, fill=1)] + [{"shape": "petals", "n": 16, "r": 1.0, "inner": .2, "w": .2, "fill": 3}, {"shape": "petals", "n": 8, "r": .7, "inner": .1, "w": .16, "fill": 4}]
    L += [dots([e(.34, math.pi * k / 14) for k in range(28)], .09, "#6d7a5c")]
    return {"size": [c2(2 * a), c2(2 * b)], "repeat": False, "palette": ["#e9e5da", "#cfcabd", "#a7a196", "#8d8a86", "#b57f5e"], "res": 2048, "ground": 0, "_about": "Sanssouci's Marble Hall, its floor: an oval of inlaid marbles, vines and flowers in eight fields", "layers": L}


def stucco():
    """a ceiling: white, a gilt cartouche in each field, trails of vine between"""
    S = 3.4
    L = [frame(0, 0, S - .2, S - .2, .05, 2), frame(0, 0, S - .45, S - .45, .015, 2), {"shape": "ellipse", "rx": .62, "ry": .62, "fill": 1, "stroke": 2, "line": .04}, {"shape": "petals", "n": 12, "r": .5, "inner": .06, "w": .12, "fill": 2}]
    for sx in (-1, 1):
        for sy in (-1, 1): L += scroll(sx * .55, sy * .5, .6, sx, sy) + leafy([(sx * (.2 + .25 * k), sy * (1.3 + .08 * math.sin(2 * k))) for k in range(6)], GOLD) + scroll(sx * (S / 2 - .2), sy * (S / 2 - .75), .5, -sx, sy)
    return {"size": [S, S], "palette": ["#f6f2e8", "#e4e2d4", GOLD], "res": 1024, "ground": 0, "_about": "Sanssouci's ceilings: white stucco with gilt cartouches and vines", "layers": L}


def landscape():
    """a small painting: ruins and trees under a wide evening sky, its foot the canvas's"""
    W, h = 1.5, 2.4
    b = -h / 2
    L = [{"field": "cloud", "colors": ["#8fa3ae", "#c9c1a6"], "freq": 2, "amount": 1}, rect(0, b + .75, W, .5, "#d9b98a", alpha=.6), blob([(-.8, b), (-.8, b + .62), (-.3, b + .72), (.3, b + .55), (.8, b + .66), (.8, b)], "#6f7f78"), blob([(-.8, b - .1), (-.8, b + .42), (-.2, b + .3), (.4, b + .38), (.8, b + .28), (.8, b - .1)], "#4f4a2f"),
         *[rect(x, b + .58, .06, .56, "#b7a888") for x in (.08, .24, .4)], rect(.24, b + .88, .44, .08, "#c4b596"), line([(-.5, b + .3), (-.48, b + .8)], "#3a2c1c", .05), dots([(-.62, b + .9), (-.42, b + .95), (-.52, b + 1.12), (-.35, b + .8), (-.66, b + .76)], .17, "#3f4a2a"),
         dots([(-.05, b + .28)], .04, "#c9a27e"), blob([(-.1, b + .1), (-.05, b + .27), (0, b + .1)], "#9c3b2e"), dots([(.05, b + .26)], .035, "#c9a27e"), blob([(.0, b + .1), (.05, b + .24), (.1, b + .1)], "#42607c")]
    return {"size": [W, h], "palette": ["#8fa3ae", "#c9c1a6"], "res": 512, "ground": 0, "_about": "a landscape with ruins, as in Sanssouci's guest rooms and gallery", "layers": L}


def write(sizes):
    fams = {"painted": {"sanssouci rocaille": rocaille(), "sanssouci voltaire": voltaire(), "sanssouci cedar": cedar(), "sanssouci web": web(*sizes["web"]), "sanssouci sun": sun(sizes["sun"]), "sanssouci coffers": coffers(), "sanssouci stucco": stucco(), "sanssouci landscape": landscape()},
            "floors": {"sanssouci marble": marble(*sizes["marble"])}}
    for fam, pats in fams.items():                     # (a line to each pattern in its family's file, an old one of the name replaced)
        path = f"assets/patterns/{fam}.json"
        text = open(path).read()
        for k in pats: text = re.sub(r',\n    "%s": \{"size".*' % k, lambda m: "," if m.group().endswith(",") else "", text)
        text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text)
        end = re.search(r"\s*\}\s*\}\s*$", text)
        text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]
        json.loads(text)
        open(path, "w").write(text)
