# LA ROTONDA'S PAINTED SURFACES, as patterns (docs/patterns.md): Louis Dorigny's feigned colonnade with gods between its columns round the
# hall, the dome's figures on clouds, the rooms' painted architecture, the stuccoed vaults, the terrazzo floors. Schemes after the
# frescoes' layout, not copies of them. `write()` puts each on a line of its own in its family's file (a line already there is replaced).
import json, math, re

c2 = lambda v: round(v, 3)
rect = lambda x, y, w, h, fill, **kw: {"shape": "rect", "w": c2(w), "h": c2(h), "at": [c2(x), c2(y)], "fill": fill, **kw}
line = lambda pts, col, w, **kw: {"shape": "spline", "closed": False, "points": [[c2(a), c2(b), *k] for a, b, *k in pts], "stroke": col, "line": w, **kw}
blob = lambda pts, col, **kw: {"shape": "spline", "points": [[c2(a), c2(b), *k] for a, b, *k in pts], "fill": col, **kw}
SKIN, DARK = "#d9a77e", "#4b382c"


def shaft(x, y, w, h):
    """a painted round column: light down its middle, its base and capital"""
    return [rect(x, y + h / 2, w, h, 0), rect(x - w * .38, y + h / 2, w * .24, h, 3), rect(x + w * .3, y + h / 2, w * .4, h, 1), rect(x + w * .42, y + h / 2, w * .16, h, 2),
            rect(x, y + .07, w * 1.35, .14, 0, stroke=2, line=.015), rect(x, y + h - .05, w * 1.45, .1, 3, stroke=2, line=.015),
            *[{"shape": "circle", "r": c2(w * .2), "at": [c2(x + s * w * .5), c2(y + h - .16)], "fill": 3, "stroke": 2, "line": .015} for s in (-1, 1)]]


def figure(x, y, h, robe, cloak, side=1, gear=None):
    """a draped figure h high standing at (x, y), looking to `side`; gear: staff, spear, bow, cup, scythe, lyre"""
    p = lambda pts: [(x + side * a * h, y + b * h, *k) for a, b, *k in pts]
    fold = lambda pts: line(p(pts), "#2e2018", c2(.012 * h), alpha=.4)
    tool = {"staff": [line(p([(.27, 0), (.25, .5), (.23, 1.0)]), "#c9a24a", c2(.018 * h))], "spear": [line(p([(.27, 0), (.25, .5), (.23, 1.15)]), DARK, c2(.016 * h)), blob(p([(.21, 1.14), (.23, 1.24), (.25, 1.14)]), "#c8ccd0")],
            "bow": [line(p([(.22, .3), (.36, .5), (.3, .72), (.2, .85)]), "#8a5a30", c2(.02 * h))], "cup": [blob(p([(.2, .74), (.3, .74), (.26, .67), (.24, .67)]), "#c9a24a")],
            "scythe": [line(p([(.27, 0), (.24, 1.05)]), DARK, c2(.016 * h)), line(p([(.24, 1.05), (.12, 1.1), (0, 1.02)]), "#c8ccd0", c2(.022 * h))],
            "lyre": [line(p([(.18, .75), (.16, .55), (.24, .48), (.32, .55), (.3, .75)]), "#c9a24a", c2(.02 * h))]}.get(gear, [])
    return [line(p([(-.05, .3), (-.06, .15), (-.05, .02)]), SKIN, c2(.055 * h)), line(p([(.05, .3), (.08, .15), (.09, .02)]), SKIN, c2(.055 * h)),
            blob(p([(-.13, .8), (-.2, .55), (-.2, .3), (-.23, .08, 1), (-.17, .11), (-.11, .06, 1), (-.02, .45), (-.02, .8)]), cloak),
            blob(p([(-.12, .8), (-.09, .57), (-.12, .3), (-.13, .07, 1), (-.06, .1), (0, .06), (.06, .1), (.14, .07, 1), (.12, .35), (.08, .57), (.12, .8), (.0, .84)]), robe),
            blob(p([(.03, .8), (.02, .5), (.05, .1), (.14, .07, 1), (.12, .35), (.08, .57), (.12, .8)]), "#2e2018", alpha=.22),
            *[fold(q) for q in ([(-.06, .75), (-.05, .5), (-.09, .16)], [(.0, .7), (.02, .45), (.0, .13)], [(.07, .72), (.05, .5), (.09, .17)], [(-.1, .56), (0, .52), (.09, .56)])],
            blob(p([(-.13, .8), (0, .84), (.12, .62), (.1, .54), (-.02, .66), (-.13, .72)]), cloak),
            line(p([(-.12, .78), (-.19, .64), (-.1, .52)]), SKIN, c2(.045 * h)), line(p([(.12, .78), (.2, .68), (.24, .72)]), SKIN, c2(.045 * h)),
            line(p([(0, .8), (0, .88)]), SKIN, c2(.05 * h)), {"shape": "ellipse", "rx": c2(.045 * h), "ry": c2(.06 * h), "at": [c2(x + side * .008 * h), c2(y + .915 * h)], "fill": SKIN},
            blob(p([(-.055, .9), (-.05, .97), (.01, 1.0), (.05, .96), (.01, .945), (-.02, .9)]), DARK), *tool]


def gods(R):
    """half the hall's round, 7.1 m high: arches at 0 and the ends, stair doors at a quarter, a god in each space between"""
    W, H = math.pi * R, 7.1
    b = -H / 2
    L = [{"field": "cloud", "colors": [4, 5], "freq": 2, "amount": .8}, rect(0, b + .45, W, .9, 2), rect(0, b + .45, W, .7, 1), rect(0, b + .93, W, .1, 3), rect(0, b + 6.05, W, .3, 1), rect(0, b + 6.42, W, .44, 0), rect(0, b + 6.72, W, .12, 3),
         rect(0, b + 6.62, W, .03, 2), rect(0, b + 6.95, W, .3, 1)]
    who = [("#a8433a", "#d8b45a", "staff", 1), ("#5a7f5c", "#c98a4c", "cup", -1), ("#5b7da3", "#d9c9b0", "bow", 1), ("#7a6a92", "#b85c3a", "spear", -1)]
    for k, (robe, cloak, gear, side) in enumerate(who):
        x = W * (k / 4 - .375)
        L += [rect(x, b + 3.4, 1.5, 4.9, "#8f9f9a"), {"field": "cloud", "colors": ["#a9b5ad", "#8b9c9a"], "freq": 3, "amount": 1, "clip": {"shape": "rect", "w": 1.5, "h": 4.8, "at": [c2(x), c2(b + 3.4)]}},
              rect(x, b + 1.35, 1.0, .75, 0, stroke=2, line=.02), rect(x, b + 1.35, .75, .5, 1), rect(x, b + 1.76, 1.15, .1, 3), *figure(x, b + 1.8, 2.75, robe, cloak, side, gear)]
        for s in (-1, 1): L += shaft(x + s * .8, b + 1.0, .32, 4.9)
    for s in (-1, 1): L += [{"shape": "frame", "w": 1.3, "h": 1.5, "t": .1, "at": [c2(s * W / 4), c2(b + 4.35)], "fill": 3}]
    return {"size": [c2(W), H], "palette": ["#e2dccd", "#c4bba6", "#8f8570", "#f3eee2", "#cf9a6c", "#c08457"], "res": 2048, "ground": 4, "_about": "La Rotonda's hall: feigned columns, gods between them (after Dorigny)", "layers": L}


def dome(R):
    """half the dome round, up its meridian: four fields, a figure on clouds in each, putti's clouds over them"""
    W, H = math.pi * R, 7.4
    b = -H / 2
    L = [{"field": "cloud", "colors": ["#a9b8b8", "#ddd3ba"], "freq": 3, "amount": 1.1}]
    who = [("#b5533c", "#e0c070", "staff", 1), ("#e6dcc6", "#4f7a9c", None, -1), ("#6f8f5e", "#c98a4c", "lyre", 1), ("#d8a94e", "#8a3f46", "scythe", -1)]
    for k, (robe, cloak, gear, side) in enumerate(who):
        x = W * (k / 4 - .375)
        for i, (dx, dy, r) in enumerate([(-1.1, .55, .42), (-.6, .4, .55), (0, .35, .6), (.6, .42, .55), (1.1, .6, .4), (-.5, 4.6, .3), (0, 4.75, .38), (.45, 4.55, .3)]):
            L += [{"shape": "circle", "r": r, "at": [c2(x + dx), c2(b + dy)], "fill": ["#e9dfca", "#d5c9b4", "#f1ead9"][i % 3]}]
        L += [*figure(x, b + .7, 2.2, robe, cloak, side, gear), *figure(x - .1, b + 4.7, 1.0, cloak, robe, -side)]
    return {"size": [c2(W), H], "palette": "fresco", "res": 2048, "ground": 0, "_about": "La Rotonda's dome: figures on clouds in eight fields (after Maganza)", "layers": L}


def room():
    """two bays of a feigned loggia, 5.4 m high: a dado, columns before one long landscape, in every other bay a statue in a niche, a frieze. Slots: ground, dado, frame, light, shade, accent"""
    W, H = 4.4, 5.6
    b, q = -H / 2, W / 4
    sky = {"clip": {"shape": "rect", "w": W / 2, "h": 3.4, "at": [q, c2(b + 2.75)]}, "layers": [
        {"field": "cloud", "colors": ["#b7c6c8", "#dcd6c1"], "freq": 2, "amount": 1}, blob([(-.2, b + 1), (-.2, b + 2.3), (.6, b + 2.75), (1.2, b + 2.35), (1.8, b + 2.6), (2.5, b + 2.2), (2.5, b + 1)], "#93a59f"),
        blob([(-.2, b + 1), (-.2, b + 1.9), (.9, b + 2.1), (1.7, b + 1.8), (2.5, b + 2.0), (2.5, b + 1)], "#8b9468"), rect(1.55, b + 2.1, .07, .9, DARK),
        *[{"shape": "circle", "r": r, "at": [x, c2(b + y)], "fill": col} for x, y, r, col in ((1.4, 2.8, .3, "#5c6e42"), (1.72, 2.85, .28, "#66794a"), (1.55, 3.15, .3, "#54663d"))]]}
    stone = figure(-q, b + 1.55, 1.75, "#d8cfbb", "#c3b89f")
    for l in stone:                                    # (a statue: all of one stone)
        for k in ("fill", "stroke"):
            if l.get(k) in (SKIN, DARK): l[k] = "#cfc5ae"
    niche = [rect(-q, b + 2.5, 1.05, 2.1, 2), {"shape": "circle", "r": .525, "at": [-q, c2(b + 3.55)], "fill": 2}, rect(-q, b + 1.38, 1.3, .3, 3), *stone]
    L = [sky, *niche, rect(0, b + .5, W, 1.0, 1), *[rect(s * q, b + .5, W / 2 - .55, .6, 4) for s in (-1, 1)], rect(0, b + 1.04, W, .1, 3), rect(0, b + 4.5, W, .18, 3), rect(0, b + 4.86, W, .55, 5), rect(0, b + 5.18, W, .1, 3), rect(0, b + 5.42, W, .38, 2),
         {"shape": "petals", "n": 6, "r": .17, "inner": .03, "w": .07, "fill": 3, "at": [[c2(-1.65 + 1.1 * k), c2(b + 4.86)] for k in range(4)]},
         *[line([(-1.65 + 1.1 * k + .25, b + 4.86), (-1.1 + 1.1 * k, b + 4.98), (-.8 + 1.1 * k, b + 4.86)], 3, .035) for k in range(4)]]
    for x in (0, W / 2, -W / 2): L += [{**l, **({"fill": {0: 3, 1: 4, 2: 2, 3: 3}.get(l["fill"], l["fill"])})} for l in shaft(x, b + 1.05, .3, 3.35)]
    return {"size": [W, H], "palette": "fresco", "res": 1024, "ground": 0, "_about": "La Rotonda's rooms: a feigned loggia -- landscape and statues between columns, a frieze", "layers": L}


def vault():
    S = 1.9
    return {"size": [S, S], "palette": ["#f1ead9", "#d9c49a", "#c9a24a", "#9fb0ae", "#b8705a", "#fbf7ec"], "res": 768, "ground": 0, "_about": "a stuccoed vault: framed fields, a painted medallion in each, rosettes where the frames meet",
            "layers": [{"shape": "frame", "w": S, "h": S, "t": .08, "fill": 5, "stroke": 1, "line": .02}, {"shape": "ring", "r": .62, "w": .09, "fill": 5}, {"shape": "ring", "r": .56, "w": .02, "fill": 2}, {"shape": "circle", "r": .53, "fill": 3},
                       {"shape": "circle", "r": .2, "at": [[-.2, -.22], [.05, -.28], [.25, -.2]], "fill": 0}, *figure(0, -.28, .72, "#b8705a", "#d9c49a", 1), {"shape": "petals", "n": 5, "r": .2, "inner": .02, "w": .07, "fill": 1, "at": [[s * .72, t * .72] for s in (-1, 1) for t in (-1, 1)]},
                       {"shape": "petals", "n": 8, "r": .14, "inner": .02, "w": .05, "fill": 2, "at": [[S / 2, S / 2], [-S / 2, S / 2], [S / 2, -S / 2], [-S / 2, -S / 2]]}]}


TERRAZZO = ["#d9cbb6", "#b98a72", "#8d8478", "#ece4d4"]
speck = {"field": "speckle", "colors": [0, 2], "grain": .012, "amount": .5}


def floor(R):
    D = 2 * R + .3
    ring = lambda r, w, f: {"shape": "ring", "r": c2(r), "w": w, "fill": f}
    return {"size": [c2(D), c2(D)], "repeat": False, "palette": TERRAZZO, "res": 2048, "ground": 0, "_about": "La Rotonda's hall floor, a PANEL: rings and rays of terrazzo round the drain in its middle",
            "layers": [speck, ring(R - .3, .35, 1), ring(R - .55, .05, 2), {"shape": "star", "n": 16, "r": c2(R - .75), "inner": .45, "fill": 1}, {"shape": "star", "n": 16, "r": c2(R - 1.1), "inner": .5, "fill": 3}, ring(2.3, .14, 2), {"shape": "circle", "r": 2.1, "fill": 0},
                       {"shape": "petals", "n": 12, "r": 1.95, "inner": .7, "w": .36, "fill": 1}, ring(.62, .12, 2), {**speck, "alpha": .35}]}


def field():
    return {"size": [1.6, 1.6], "palette": TERRAZZO, "res": 768, "ground": 0, "_about": "Venetian terrazzo: marble chips in lime, a thin line between the bays", "layers": [speck, {"shape": "frame", "w": 1.6, "h": 1.6, "t": .02, "fill": 1}]}


def write(R):
    for fam, pats in (("painted", {"rotonda gods": gods(R), "rotonda dome": dome(R), "rotonda room": room(), "rotonda vault": vault()}), ("floors", {"rotonda terrazzo": floor(R), "rotonda terrazzo field": field()})):
        path = f"assets/patterns/{fam}.json"
        text = open(path).read()
        for k, d in pats.items():
            text = re.sub(r',\n    "%s": \{"size".*' % k, lambda m: "," if m.group().endswith(",") else "", text)
        text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text)
        end = re.search(r"\s*\}\s*\}\s*$", text)
        text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]
        json.loads(text)
        open(path, "w").write(text)
