# THE BRIHADISVARA'S SURFACES (docs/patterns.md): its granite, the courses cut with inscriptions, the murals of the ambulatory, the painted ceiling over Nandi.
# The murals are bands of dancers, worshippers and trees of our own in the Chola painters' earths, not copies; the inscriptions are rows of signs, not text.
import json, math, os, random, re
from kit import ROOT
from rotonda_paint import c2, rect, line, blob

STONE = ["#b09471", "#9d8260", "#c1a785", "#84694d"]          # weathered granite, a warm grey-ochre
LOW = ["#94765a", "#83664c", "#a4886a", "#64503c"]            # the lower walls, redder and darker
DIM = ["#6f675c", "#625a50", "#7d7467", "#4c463f"]            # the halls inside, greyed by lamp smoke and hands
EARTH = ["#74463a", "#b0925f", "#5a6a52", "#cdbd98", "#40302a", "#8f5f48"]


def dancer(R, x, y, h, robe, s):
    """a painted figure h high, one knee out, an arm flung up"""
    skin = R.choice(("#b98c63", "#a67a55", "#84886a")); p = lambda P: [(x + s * a * h, y + b * h) for a, b in P]; u = R.uniform
    limb = lambda P, w, col=skin: line(p(P), col, c2(w * h))
    return [limb([(-.03, .45), (-.12, .24), (-.05, .02)], .06), limb([(.04, .45), (.17, .3), (.1 + u(0, .1), .06 + u(0, .1))], .06), blob(p([(-.09, .52), (.09, .52), (.13, .34), (.02, .28), (-.12, .3)]), robe),
            blob(p([(-.09, .76), (.09, .76), (.055, .6), (.08, .5), (-.08, .5), (-.055, .6)]), skin), limb([(-.09, .75), (-.2, .64 + u(-.05, .1)), (-.17 - u(0, .1), .82)], .036), limb([(.09, .75), (.2, .7), (.27, .86 + u(-.2, .1))], .036),
            {"shape": "ellipse", "rx": c2(.042 * h), "ry": c2(.055 * h), "at": [c2(x + s * .01 * h), c2(y + .86 * h)], "fill": skin}, blob(p([(-.06, .87), (-.04, .96), (.0, 1.03), (.04, .96), (.05, .89), (0, .92)]), "#2f221a"),
            line(p([(-.08, .7), (0, .67), (.08, .7)]), "#e6c873", c2(.014 * h)), line(p([(-.1, .5), (0, .485), (.1, .5)]), "#e6c873", c2(.018 * h))]


def mural():
    R = random.Random(1010); W, H = 4.8, 5.4
    L = [{"field": "cloud", "colors": [0, 5], "freq": 1.2, "amount": .6}]
    for k, (y, h) in enumerate(((-2.35, 1.75), (-.35, 1.35), (1.25, 1.0))):
        L += [rect(0, y - .12, W, .12, 1), rect(0, y - .2, W, .05, 4), {"shape": "circle", "r": .035, "fill": 3, "at": [[c2(-W / 2 + .1 + .2 * i), c2(y - .12)] for i in range(24)]}]
        n = (5, 6, 8)[k]
        for i in range(n):
            x = -W / 2 + W * (i + .5) / n + R.uniform(-.1, .1)
            if (i + k) % 4 == 3:                            # a tree between the groups
                L += [line([(x, y), (x + .04, y + h * .6)], "#4a3324", .07)] + [{"shape": "circle", "r": c2(h * R.uniform(.1, .17)), "at": [c2(x + R.uniform(-.22, .22) * h), c2(y + h * R.uniform(.62, .98))], "fill": R.choice((2, "#4c5d49", "#6f7c5c"))} for _ in range(9)]
            else: L += dancer(R, x, y, h * R.uniform(.86, 1), R.choice(("#c4ae82", "#91483a", "#53695c", "#cfc3a6", "#80583c")), R.choice((-1, 1)))
    L += [rect(0, 2.5, W, .28, 1), {"shape": "petals", "n": 6, "r": .11, "inner": .02, "w": .06, "fill": 0, "at": [[c2(-W / 2 + .2 + .4 * i), 2.5] for i in range(12)]}, rect(0, -2.62, W, .16, 4)]
    for _ in range(14):                                     # where the plaster has gone
        x, y = R.uniform(-W / 2, W / 2), R.uniform(-H / 2, H / 2); r = R.uniform(.05, .3)
        L.append(blob([(x + r * R.uniform(.5, 1.3) * math.cos(t * .9), y + r * R.uniform(.4, 1) * math.sin(t * .9)) for t in range(7)], "#a8957a", alpha=.75))
    return {"size": [W, H], "palette": EARTH, "res": 2048, "ground": 0, "_about": "the ambulatory of the Brihadisvara: three bands of dancers, worshippers and trees in the Chola painters' earths, a composition of our own", "layers": L}


def signs():
    """courses of granite cut with rows of small signs (invented strokes: no writing)"""
    R = random.Random(29); W, H = 2.4, .6
    L = [rect(x, y, 1.192, .295, 0, vary=.05) for y in (-.15, .15) for x in ((-.6, .6) if y < 0 else (-1.2, 0, 1.2))]
    for row in range(5):
        y = -H / 2 + .07 + row * .115; x = -W / 2 + .03
        while x < W / 2 - .04:
            w = R.uniform(.03, .055); h = .05; k = R.randrange(5)
            P = [[(0, 0), (0, h), (w, h), (w, 0)], [(0, h), (0, 0), (w, 0), (w, h * .7)], [(0, h * .5), (w * .5, h), (w, h * .5), (w * .5, 0), (0, h * .5)], [(0, h), (w, h), (w, 0), (w * .4, 0)], [(0, 0), (w * .3, h), (w * .6, 0), (w, h)]][k]
            L.append(line([(x + a, y + b, 1) for a, b in P], 3, .009, alpha=.75)); x += w + .022
    return {"size": [W, H], "palette": LOW, "res": 1024, "ground": 1, "_about": "granite courses close-set with incised signs, as the Brihadisvara's plinth is (strokes, not text)", "layers": L}


def ceiling():
    L = [rect(0, 0, 2.4, 2.4, 1), rect(0, 0, 2.2, 1.5, 0, r=.3), {"shape": "ring", "r": .5, "w": .05, "fill": 2}, {"shape": "petals", "n": 12, "r": .46, "inner": .16, "w": .13, "fill": 3}, {"shape": "circle", "r": .15, "fill": 4}, {"shape": "circle", "r": .06, "fill": 2}]
    for s in (-1, 1):
        for t in (-1, 1): L += [line([(s * .55, 0), (s * .75, t * .3), (s * .95, t * .15), (s * .85, t * .02)], 2, .04), {"shape": "petals", "n": 5, "r": .13, "inner": .02, "w": .07, "fill": 5, "at": [[c2(s * .78), c2(t * .48)]]}]
    for y in (-.98, .98): L += [rect(0, y, 2.4, .3, 4), {"shape": "petals", "n": 4, "r": .1, "inner": .01, "w": .06, "fill": 2, "at": [[c2(-1.05 + .3 * i), y] for i in range(8)]}]
    return {"size": [2.4, 2.4], "palette": ["#4a5a78", "#b59a68", "#d9ccaa", "#a86a4c", "#84463a", "#6d8468"], "res": 1024, "ground": 1, "_about": "the ceiling over the Brihadisvara's Nandi: lotus medallions on blue, scrolls, red borders", "layers": L}


def write(path=os.path.join(ROOT, "assets/patterns/painted.json")):
    text = open(path).read()                               # (a line to each pattern, an old one of the name replaced: garnier_paint.write)
    pats = {"thanjavur mural": mural(), "thanjavur signs": signs(), "thanjavur ceiling": ceiling()}
    for k in pats: text = re.sub(r',\n    "%s": \{"size".*' % k, lambda m: "," if m.group().endswith(",") else "", text)
    text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text)
    end = re.search(r"\s*\}\s*\}\s*$", text)
    text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]
    json.loads(text)
    open(path, "w").write(text)


def finish(R, p):
    x, i, o = p["TX"], p["I0"], p["I1"]
    amb = [x - o - .1, -o - .1, x + o + .1, o + .1]
    P = lambda names, **kw: {"parts": names, **kw}
    names = lambda *r: [n for k in r for n in R.get(k, [])]
    rules = [
        P([n for n in p["parts"] if n.endswith(("tree crowns", "palm fronds"))], color="#5b7a35", accent="#47632a", pat="plaster"), P([n for n in p["parts"] if n.endswith("trunks")], color="#7a6650", accent="#5c4b3a", pat="plaster"),
        P(names("gold"), pattern="roofs/gold leaf", palette="gold", _about="the finials, gilded copper"),
        P(names("copper"), color="#8f5b3a", accent="#6d4028", pat="plaster"), P(names("brass"), color="#b8893c", accent="#8d6426", pat="plaster"), P(names("bronze"), color="#6b5433", accent="#4a3a24", pat="plaster"),
        P(names("cloth"), color="#efe6d2", accent="#d8c9a8", pat="plaster"), P(names("wood"), pattern="timber/planks", palette="oak", _about="grilles and doors"),
        P(names("polished"), color="#3d3935", accent="#2a2724", pat="plaster", _about="dark stone, polished with oil"),
        P(names("gopura window"), color="#2a211a", accent="#1c1611", pat="plaster"),
        P(names("dancers"), pattern="stone/plaster", palette=["#9d8e78", "#8d7f6a", "#ab9c86", "#746853"]), P(names("dark", "hall pillar"), pattern="stone/granite", palette=DIM), P(["karana panels"], pattern="stone/plaster", palette=["#8a7c68", "#7b6e5b", "#988a74", "#5f5546"]),
        P(names("water"), color="#5d6f58", accent="#4a5b49", pat="plaster"), P(names("grass"), color="#848c50", accent="#6f7742", pat="plaster"), P(names("earth"), color="#b39a74", accent="#9a825f", pat="plaster"),
        P(names("lawn"), color="#6f8a3f", accent="#5a7332", pat="plaster"), P(names("brick"), surface="floor", pattern="stone/brick", palette=["#c9ae98", "#b0896f", "#a07860", "#bd9a82"], scale=1.0, _about="the court's brick"),
        P(names("flags"), surface="floor", pattern="floors/flagstones", palette=["#b8a78c", "#8f8068", "#c6b69b", "#a4957b"]),
        P(names("fort plaster"), pattern="stone/plaster", palette=["#cdbb95", "#bca880", "#d9caa8", "#a08c68"]), P(names("fort"), pattern="stone/brick", palette=["#b3a48c", "#9a745c", "#8c6a54", "#ab8a70"], _about="the fort's brick, its plaster half gone"),
        P(["nandi roof"], surface="ceiling", pattern="painted/thanjavur ceiling"),
        {"parts": ["temple walls"], "within": [x - p["CE"] - .4, -p["CE"] - .4, x + p["CE"] + .4, p["CE"] + .4], "pattern": "stone/ashlar fine", "scale": 1.6, "palette": DIM, "_about": "the sanctum, bare"},
        {"parts": ["temple walls"], "surface": "wall", "side": "in", "within": amb, "above": p["FL"] + .25, "below": 10.4, "pattern": "painted/thanjavur mural", "align": "above", "_about": "the ambulatory's two walls, painted"},
        {"parts": ["temple walls", "vimana walls"], "side": "in", "surface": "floor", "pattern": "floors/flagstones", "palette": DIM},
        {"parts": ["temple walls", "vimana walls", "hall beams", "front hall beams"], "side": "in", "pattern": "stone/ashlar fine", "scale": 1.6, "palette": DIM, "_about": "the halls and the hollow of the tower, dark"},
        {"side": "in", "surface": "wall", "pattern": "stone/ashlar fine", "palette": ["#94836c", "#85745e", "#a3927a", "#6b5d4b"]},
        P(["cloister"], surface="ceiling", pattern="stone/ashlar fine", scale=1.4, palette=["#a08a6c", "#8f7a5e", "#ae997b", "#74624b"]), P(["cloister"], surface="floor", pattern="floors/flagstones", palette=["#a39a8b", "#857c6e", "#b1a899", "#948b7c"]),
        P(names("inscribed"), pattern="painted/thanjavur signs", _about="the mouldings, inscribed"),
        P(["temple walls"], surface="floor", pattern="floors/flagstones", palette=LOW), P(["temple walls"], pattern="stone/ashlar fine", scale=1.7, palette=LOW, _about="the great wall, redder and darker below"),
        P(names("steps"), pattern="stone/ashlar fine", scale=1.4, palette=["#a8957a", "#98856b", "#b6a388", "#7d6c56"]),
        P(names("cloister", "wall pilaster", "vase pilaster", "niche frame", "frieze beast"), pattern="stone/granite", palette=LOW),
        P([n for n in R["granite"] if n.endswith("walls")], pattern="stone/ashlar fine", scale=1.6, palette=LOW, _about="the walls behind the carving, darker"), P([n for n in R["granite"] if n.startswith("cloister")], pattern="stone/ashlar fine", scale=1.6, palette=STONE),
        {"pattern": "stone/granite", "palette": STONE, "_about": "the carved granite, never painted: a warm grey-ochre"}]
    return {"name": "Brihadisvara Temple, Thanjavur", "building": "architecture/brihadisvara", "_about": "The Brihadisvara (code/tools/archgen/brihadisvara.py): bare granite, weathered warm; the plinth cut with inscriptions; the ambulatory painted; a brick court.",
            "stone": {"color": STONE[0], "accent": STONE[3], "pat": "ashlar"}, "rules": [r for r in rules if r.get("parts", 1)]}
