# KONARK'S SURFACES (docs/patterns.md): khondalite weathered warm and brown-grey, the green-grey chlorite of the doors and images, laterite; and the low relief that is too
# fine to model -- the creepers, beads and petals of the mouldings, the lattice between the platform's shrines, the marching armies on the roof slabs' edges.
# Slots of every relief: 0 the stone, 1 its shade, 2 the cut ground, 3 the lit edge. Schemes after the carving, not copies.
import json, math, os, random, re
from kit import ROOT
from rotonda_paint import c2, rect, line, blob

# slots of every relief: 0 the stone, 1 its shade, 2 the cut ground, 3 the lit face, 4 the shadow under it
KHON = ["#a08a74", "#94806b", "#87735f", "#b3a08a", "#74614f"]
GREY = ["#968a7c", "#8b7f72", "#7e7265", "#aa9f91", "#6a5f54"]       # weathered grey, near the ground and on the heights
OCHR = ["#ab9070", "#9f8566", "#90775a", "#bfa685", "#7c654b"]       # ochre, where the rain does not reach
RUST = ["#a5846f", "#997964", "#8b6c58", "#b99a85", "#785b49"]       # rusty pink
CHLO = ["#66685f", "#5c5e55", "#4e5048", "#7d7f73", "#3d3f38"]        # chlorite
LATE = ["#96644c", "#80513d", "#5e3b2d", "#aa795e"]            # laterite
DIM = ["#8f8172", "#837566", "#6d6156", "#9d8f80"]             # indoors
PLASTER = ["#cbbda6", "#bcae97", "#dacdb8", "#a4967f"]
# a wall's blocks: plain, ochre, rusty pink, grey, pale, dark; 6 the joints, 7 the weather's streaks
FACE = ["#9c8873", "#a98f6e", "#a38270", "#93877a", "#ae9c87", "#85735f", "#6f5e4e", "#62564a"]
HIGH = ["#988673", "#a28b6e", "#9b7f6e", "#8c8277", "#a59684", "#7d6e5f", "#695a4d", "#564d44"]
ROOF = ["#857767", "#8d7a62", "#877062", "#7b7269", "#958878", "#6c6156", "#584d43", "#453e38"]
HALL = ["#c4b69f", "#c9b596", "#bfa996", "#b9af9f", "#d2c6b1", "#ada08b", "#958872", "#a59883"]


def soft(P, to, k):
    """a palette drawn a part of the way to another colour or palette: no patchwork"""
    rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return ["#" + "".join(f"{round(a + (b - a) * k):02x}" for a, b in zip(rgb(c), rgb(to if isinstance(to, str) else to[i]))) for i, c in enumerate(P)]


GREY, OCHR, RUST = soft(GREY, KHON, .4), soft(OCHR, KHON, .5), soft(RUST, KHON, .5)
FACE, HIGH, ROOF, HALL = [soft(p[:6], p[0], k) + p[6:] for p, k in ((FACE, .5), (HIGH, .45), (ROOF, .4), (HALL, .6))]
PLAIN = soft(FACE[:6], FACE[0], .6) + soft(FACE[6:], FACE[0], .35)


def relief(L, d=.008):
    """layers as carving: under each raised shape its shadow, above it the light on its edge"""
    out = []
    def moved(l, dy, col):
        q = {k: v for k, v in l.items() if k not in ("stroke", "line")} if "fill" in l else dict(l); q["fill" if "fill" in l else "stroke"] = col
        for k in ("at", "points"):
            if k in q: P = q[k] if isinstance(q[k][0], list) else [q[k]]; q[k] = [[p[0], round(p[1] + dy, 3), *p[2:]] for p in P]
        return q
    for l in L:
        c = l.get("fill", l.get("stroke"))
        if l.get("shape") in (None, "rect") or c not in (0, 3): out.append(l); continue
        out += [moved(l, -d, 4), moved(l, d * .6, 3), moved(l, 0, 0) if c == 3 else l]
    return out


def tints(R, W, H, w, n=26):
    """the blocks a moulding is cut in: each its own shade of the stone, thin joints between"""
    L, x = [], -W / 2
    while x < W / 2 - .01:
        b = min(R.uniform(.6, 1.1) * w, W / 2 - x); b = W / 2 - x if W / 2 - x - b < .35 * w else b
        L += [rect(x + b / 2, 0, b, H, R.choice([0, 3, 4, "#b08a5c", "#a56f58", "#807c76"]), alpha=round(R.uniform(.05, .16), 3)), rect(x, 0, .008, H, 4, alpha=.6)]; x += b
    return L


def ashlar(seed, W=6.0, H=3.0, c=.375, weather=.0):
    """KHONDALITE dry-laid: courses of long blocks, no two of one colour, the joints fine; `weather`: how dark the rain has run down it"""
    R = random.Random(seed); L = [rect(0, 0, W, H, 6)]; n = round(H / c)
    for i in range(n):
        x = -W / 2; y = -H / 2 + c * (i + .5)
        while x < W / 2 - .01:
            b = R.uniform(.7, 1.5); b = W / 2 - x if W / 2 - x - b < .6 else b
            L += [rect(x + b / 2, y, b - .012, c - .012, R.choice([0, 0, 0, 1, 1, 2, 3, 3, 4, 5])), rect(x + b / 2, y + c / 2 - .016, b - .03, .018, 4, alpha=.35)]; x += b
    L += [{"field": "cloud", "colors": [1, 3], "freq": .7, "amount": 1.3, "alpha": .28}, {"field": "speckle", "colors": [0, 4, 5], "grain": .012, "amount": 1, "alpha": .16}]
    if weather:
        L.append({"field": "cloud", "colors": [7, 5], "freq": .9, "amount": 1.5, "alpha": round(weather * .7, 2)})
        for _ in range(34): x, y, h = R.uniform(-W / 2 + .2, W / 2 - .2), R.uniform(-H / 2 + .7, H / 2 - .7), R.uniform(.5, 1.3); L.append(rect(x, y, R.uniform(.05, .22), h, 7, alpha=round(weather * R.uniform(.15, .45), 3)))
    return {"size": [W, H], "palette": FACE, "res": 1024, "ground": 0, "_about": "Konark's khondalite: ochre, rusty pink and grey blocks in courses" + (", darkened by rain" if weather else ""), "layers": L}


def beads(y, W, n, r, x0=0.0): return {"shape": "circle", "r": r, "fill": 3, "at": [[c2(-W / 2 + W * (i + .5) / n + x0), c2(y)] for i in range(n)]}


def creeper(R, y, h, W, n):
    """a running creeper: a wave with a curl and leaves in each bay"""
    p, L = W / n, [rect(0, y, W, h, 2)]
    L.append(line([(-W / 2 + p * k / 4, y + h * .27 * math.sin(math.pi * k / 2)) for k in range(4 * n + 1)], 0, c2(h * .14)))
    for i in range(n):
        x, s = -W / 2 + p * (i + .5), 1 if i % 2 else -1
        for q, t in ((-.25, 1), (.25, -1)):
            cx = x + q * p; L.append(line([(cx + h * .3 * (1 - k / 9) * math.cos(t * k * .8), y - t * h * .1 + h * .3 * (1 - k / 9) * math.sin(t * k * .8)) for k in range(9)], 3, c2(h * .085)))
            for a in (.4, 1.5, 2.6): L.append({"shape": "lens", "r": c2(h * .15), "w": c2(h * .12), "rot": round(math.degrees(t * a) + R.uniform(-14, 14)), "fill": 0, "at": [[c2(cx + h * .34 * math.cos(t * a)), c2(y - t * h * .1 + h * .34 * math.sin(t * a))]]})
    return L


def scroll():
    R = random.Random(1250); W, H = 3.6, 1.2
    L = [rect(0, 0, W, H, 0), {"field": "cloud", "colors": [0, 1], "freq": 1.4, "amount": .7}]
    y = -H / 2
    for kind, h in (("beads", .05), ("creep", .2), ("beads", .05), ("petals", .14), ("line", .04), ("geese", .16), ("beads", .05), ("lozenge", .13), ("line", .04), ("creep", .22), ("beads", .05), ("line", .07)):
        m = y + h / 2; y += h
        if kind == "beads": L += [rect(0, m, W, h, 2), beads(m, W, 72, .017)]
        elif kind == "creep": L += creeper(R, m, h * .94, W, 12)
        elif kind == "petals": L += [rect(0, m, W, h, 2), {"shape": "lens", "r": c2(h * .48), "w": c2(h * .62), "rot": 90, "fill": 3, "stroke": 1, "line": .008, "at": [[c2(-W / 2 + W * (i + .5) / 36), c2(m)] for i in range(36)]}]
        elif kind == "lozenge": L += [rect(0, m, W, h, 1)] + [{"shape": "poly", "n": 4, "r": c2(h * .42), "fill": 3, "stroke": 2, "line": .01, "at": [[c2(-W / 2 + W * (2 * i + .5) / 40), c2(m)] for i in range(20)]}, {"shape": "petals", "n": 4, "r": c2(h * .44), "inner": .008, "w": c2(h * .32), "fill": 0, "stroke": 2, "line": .006, "at": [[c2(-W / 2 + W * (2 * i + 1.5) / 40), c2(m)] for i in range(20)]}]
        elif kind == "geese":
            L.append(rect(0, m, W, h, 2))
            for i in range(18):
                x, k = -W / 2 + W * (i + .5) / 18, h * R.uniform(.88, 1)
                L += [blob([(x - .5 * k, m - .02), (x - .1 * k, m - .3 * k), (x + .3 * k, m - .12 * k), (x + .1 * k, m + .12 * k)], 3), line([(x + .22 * k, m), (x + .34 * k, m + .26 * k), (x + .5 * k, m + .28 * k)], 3, c2(.12 * k)), line([(x, m - .28 * k), (x + .02, m - .44 * k)], 0, .012)]
        else: L.append(rect(0, m, W, h, 1))
    L = relief(L, .007) + tints(R, W, H, 1.0)
    return {"size": [W, H], "palette": KHON, "res": 2048, "ground": 0, "_about": "Konark's mouldings: creepers, strings of beads, petals, a row of geese, flowers and lozenges, band over band", "layers": L}


def lattice():
    W, H, n, m = 1.0, 1.0, 8, 8
    L = [rect(0, 0, W, H, 0), {"field": "cloud", "colors": [0, 1], "freq": 1.2, "amount": .6}]
    pts = [[c2(-W / 2 + W * (i + .5 + .5 * (j % 2)) / n), c2(-H / 2 + H * (j + .5) / m)] for i in range(n) for j in range(m)]
    L += [{"shape": "poly", "n": 6, "r": .05, "rot": 30, "fill": 2, "at": pts}, {"shape": "petals", "n": 4, "r": .036, "inner": .008, "w": .024, "fill": 0, "at": pts}]
    return {"size": [W, H], "palette": KHON, "res": 1024, "ground": 0, "_about": "the honeycomb lattice cut behind Konark's little shrines, a flower in each cell", "layers": L}


def jamb():
    """the bands of a door's side, .24 m each: a climbing creeper with little figures' scrolls, a string of rosettes between beads"""
    W, H = .48, 1.44; L = [rect(0, 0, W, H, 0), {"field": "cloud", "colors": [0, 1], "freq": 2, "amount": .5}, rect(-.12, 0, .2, H, 2), rect(.12, 0, .2, H, 2)]
    L.append(line([(-.12 + .055 * math.sin(2 * math.pi * k / 16), -H / 2 + H * k / 48) for k in range(49)], 3, .022))
    for i in range(6):
        y, s = -H / 2 + H * (i + .5) / 6 , 1 if i % 2 else -1
        L += [line([(-.12 + s * .02 + .05 * (1 - k / 9) * math.cos(k * .8), y + .05 * (1 - k / 9) * math.sin(k * .8)) for k in range(9)], 3, .014), {"shape": "lens", "r": .035, "w": .03, "rot": 60 * s, "fill": 0, "at": [[c2(-.12 - s * .05), c2(y + .06)]]}]
    L += [{"shape": "petals", "n": 8, "r": .07, "inner": .015, "w": .035, "fill": 3, "stroke": 1, "line": .005, "at": [[.12, c2(-H / 2 + H * (i + .5) / 9)] for i in range(9)]}, {"shape": "circle", "r": .02, "fill": 0, "at": [[.12, c2(-H / 2 + H * i / 9)] for i in range(10)]}]
    L += [{"shape": "circle", "r": .009, "fill": 3, "at": [[x, c2(-H / 2 + H * (i + .5) / 48)] for i in range(48)]} for x in (-.23, -.01, .01, .23)]
    L = relief(L, .004)
    return {"size": [W, H], "palette": CHLO, "res": 1024, "ground": 0, "_about": "Konark's door jambs: a climbing creeper and a string of rosettes, band by band", "layers": L}


def procession(seed):
    """an army on the march along a roof slab's edge: elephants, horsemen, foot, palanquins, by lot; .72 m a slab, the edge its lower half"""
    R = random.Random(seed); W, H = 5.76, .72; y0, h = .075 - H / 2, .28
    L = [rect(0, 0, W, H, 0), {"field": "cloud", "colors": [0, 1], "freq": .8, "amount": .7}, rect(0, y0 + h * .5, W, h, 2), beads(y0 - .02, W, 64, .016), beads(y0 + h + .025, W, 64, .016)]
    x = -W / 2 + .05
    def leg(a, k, d=0.0): return line([(a, y0 + k * .4), (a + d, y0 + .01)], 3, c2(.16 * k))
    while x < W / 2 - .45:
        t = R.random(); k = h * R.uniform(.86, .96)
        if t < .4:
            w = 1.25 * k; c = x + w * .45
            L += [leg(c - .3 * k, k, .02), leg(c - .12 * k, k, -.01), leg(c + .16 * k, k, .02), leg(c + .3 * k, k, -.015), blob([(c - .46 * k, y0 + .45 * k), (c - .4 * k, y0 + .75 * k), (c, y0 + .82 * k), (c + .3 * k, y0 + .85 * k), (c + .5 * k, y0 + .7 * k), (c + .42 * k, y0 + .42 * k), (c, y0 + .33 * k)], 3),
                  line([(c + .5 * k, y0 + .66 * k), (c + .58 * k, y0 + .3 * k), (c + (.7 if R.random() < .5 else .52) * k, y0 + .12 * k)], 3, c2(.1 * k)), blob([(c + .24 * k, y0 + .74 * k), (c + .34 * k, y0 + .5 * k), (c + .2 * k, y0 + .44 * k)], 1)]
            if R.random() < .5: L += [{"shape": "circle", "r": c2(.09 * k), "fill": 3, "at": [[c2(c + .1 * k), c2(y0 + 1.02 * k)]]}, line([(c + .08 * k, y0 + .95 * k), (c + .06 * k, y0 + .78 * k)], 3, c2(.14 * k))]
            x += w + .05
        elif t < .65:
            w = 1.0 * k; c = x + w * .45
            L += [line([(c - .24 * k, y0 + .4 * k), (c - .38 * k, y0 + .02)], 3, c2(.09 * k)), line([(c - .18 * k, y0 + .4 * k), (c - .12 * k, y0 + .02)], 3, c2(.09 * k)), line([(c + .2 * k, y0 + .42 * k), (c + .36 * k, y0 + .28 * k), (c + .32 * k, y0 + .1 * k)], 3, c2(.08 * k)), blob([(c - .3 * k, y0 + .4 * k), (c - .24 * k, y0 + .6 * k), (c + .2 * k, y0 + .58 * k), (c + .24 * k, y0 + .4 * k)], 3),
                  line([(c + .18 * k, y0 + .52 * k), (c + .34 * k, y0 + .8 * k), (c + .48 * k, y0 + .7 * k)], 3, c2(.12 * k)), line([(c, y0 + .56 * k), (c, y0 + .84 * k)], 0, c2(.14 * k)), {"shape": "circle", "r": c2(.08 * k), "fill": 0, "at": [[c2(c), c2(y0 + .95 * k)]]}]
            x += w + .05
        elif t < .95:
            for _ in range(R.randrange(2, 5)):
                c = x + .2 * k; d = R.uniform(.08, .14)
                L += [line([(c, y0 + .45 * k), (c + d * k, y0 + .01)], 3, c2(.09 * k)), line([(c, y0 + .45 * k), (c - d * k, y0 + .01)], 3, c2(.09 * k)), line([(c, y0 + .42 * k), (c + .02, y0 + .72 * k)], 3, c2(.16 * k)), {"shape": "circle", "r": c2(.075 * k), "fill": 3, "at": [[c2(c + .02), c2(y0 + .86 * k)]]}]
                L.append({"shape": "circle", "r": c2(.12 * k), "fill": 0, "stroke": 1, "line": .008, "at": [[c2(c + .13 * k), c2(y0 + .55 * k)]]} if R.random() < .5 else line([(c + .16 * k, y0 + .1 * k), (c + .1 * k, y0 + 1.0 * k)], 0, .012))
                x += .42 * k
            x += .04
        else:
            c = x + .7 * k; L += [line([(c - .65 * k, y0 + .7 * k), (c + .65 * k, y0 + .7 * k)], 3, .014), blob([(c - .28 * k, y0 + .35 * k), (c - .3 * k, y0 + .6 * k), (c, y0 + .86 * k), (c + .3 * k, y0 + .6 * k), (c + .28 * k, y0 + .35 * k)], 3)]
            for s in (-1, 1): L += [line([(c + s * .52 * k, y0 + .7 * k), (c + s * .52 * k, y0 + .4 * k), (c + s * .6 * k, y0 + .01)], 3, c2(.11 * k)), {"shape": "circle", "r": c2(.075 * k), "fill": 3, "at": [[c2(c + s * .52 * k), c2(y0 + .84 * k)]]}]
            x += 1.5 * k
    L = relief(L, .006) + tints(R, W, H, 1.2)
    return {"size": [W, H], "palette": KHON, "res": 2048, "ground": 0, "_about": "Konark's roof slabs: elephants, horsemen, foot soldiers and a palanquin on the march between strings of beads; four such lengths, no two alike", "layers": L}


def write(path=os.path.join(ROOT, "assets/patterns/painted.json")):
    text = open(path).read()                               # (a line to each pattern, an old one of the name replaced: brihadisvara_paint.write)
    pats = {"konark ashlar": ashlar(1), "konark ashlar weathered": ashlar(2, weather=.8), "konark scroll": scroll(), "konark lattice": lattice(), "konark jamb": jamb(), **{f"konark procession {k}": procession(16 + k) for k in range(4)}}
    text = re.sub(r',\n    "konark procession": \{"size".*', lambda m: "," if m.group().endswith(",") else "", text)
    for k in pats: text = re.sub(r',\n    "%s": \{"size".*' % k, lambda m: "," if m.group().endswith(",") else "", text)
    text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text)
    end = re.search(r"\s*\}\s*\}\s*$", text)
    text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]
    json.loads(text)
    open(path, "w").write(text)


def finish(R, p):
    n = lambda *r: [x for k in r for x in R.get(k, [])]
    P = lambda names, **kw: {"parts": names, **kw}
    march = lambda names, pitch, k: P(names, surface="wall", pattern=f"painted/konark procession {k % 4}", scale=round(pitch / .72, 4), align="part")
    tier = lambda name, pitch, k, c: [march([name], pitch, k + i) | {"facing": d, "palette": c} for i, d in enumerate("nesw")]
    roofs = [x for x in n("procession")]
    some = lambda role, k, m: [x for x in n(role) if sum(map(ord, x)) % m == k]
    grow = lambda b, e: [b[0] - e, b[1] - e, b[2] + e, b[3] + e]
    rules = [
        P(n("leaves"), pattern="materials/grass", palette=["#6e7a58", "#7b8663", "#5f6b4b", "#889270"], scale=1.5), P(n("leaves dark"), pattern="materials/grass", palette=["#5f6b4e", "#6b7758", "#525e43", "#788363"], scale=1.5), P(n("tuft"), color="#9b9160", accent="#7f774a", pat="plaster"), P(n("trail"), pattern="stone/sand", palette=["#bfa684", "#b39a78", "#cab292", "#a78e6d"], scale=2.0, _about="trodden sand"), P(n("fronds"), color="#73834a", accent="#5b6b3a", pat="plaster"), P(n("bark"), color="#7d6a58", accent="#5f4e40", pat="plaster"),
        P(n("gold"), pattern="roofs/gold leaf", palette="gold"), P(n("banner"), color="#a8362a", accent="#84271f", pat="plaster"), P(n("iron"), color="#5a4035", accent="#3f2c25", pat="plaster"), P(n("brass"), color="#a9803c", accent="#80602c", pat="plaster"), P(n("clay"), color="#8f5238", accent="#6f3e2a", pat="plaster"), P(n("water"), color="#38443c", accent="#2b352f", pat="plaster"),
        P(n("chlorite floor"), pattern="floors/flagstones", palette=CHLO),
        P([x for x in n("chlorite") if x.startswith(("door head", "nine planets"))], pattern="painted/konark scroll", palette=CHLO, scale=.5, _about="the chlorite of the doors, cut fine"),
        P([x for x in n("chlorite", "carved") if x.startswith("door jambs")], surface="wall", pattern="painted/konark jamb", align="part", _about="the door jambs: creepers and rosettes climbing"),
        march(["throne frieze"], .33, 0) | {"palette": CHLO},
        P(n("chlorite"), pattern="stone/granite", palette=CHLO, _about="chlorite: a dark stone, green-grey"),
        *[march(n("upana")[k::4], .77, k) | {"palette": (GREY, KHON, GREY, RUST)[k]} for k in range(4)],
        P(roofs, surface="floor", pattern="painted/konark ashlar weathered", palette=ROOF, _about="the slabs' tops, dark with rain and lichen"), P(roofs, surface="roof", pattern="painted/konark ashlar weathered", palette=ROOF),
        *tier("porch roof 1", .72, 0, GREY), *tier("porch roof 2", .62, 2, KHON), *tier("dance hall roof 1", .5, 1, KHON), march(["dance hall roof 2"], .46, 3) | {"palette": GREY}, march(["Chhaya porch roof 1"], .45, 2) | {"palette": GREY},
        P(roofs, pattern="painted/konark ashlar weathered", palette=ROOF),
        *[P([x for x in n("carved") if x.endswith(e)], surface="wall", pattern="painted/konark scroll", palette=c) for e, c in ((" foot", GREY), (" girdle", OCHR), (" cornice", RUST), ("eaves courses", GREY), ("rib courses " + "s", GREY), (" eaves", OCHR))],
        P(n("carved"), surface="wall", pattern="painted/konark scroll", _about="the mouldings: creepers, beads, petals, geese"),
        P(n("core"), surface="wall", pattern="painted/konark lattice", _about="the lattice behind the platform's shrines"),
        P(n("plain"), pattern="painted/konark ashlar", palette=PLAIN, _about="the plain stone behind each wheel"),
        P(n("plaster"), pattern="stone/plaster", palette=PLASTER), P(n("brick"), pattern="stone/brick", palette=["#a86a4e", "#8f563f", "#b87b5d", "#c9ab8e"]),
        P([x for x in n("pavement") if x.startswith("loose")], pattern="stone/granite", palette=["#a1806a", "#93735e", "#84654f", "#b0917c"]), P(n("pavement"), surface="floor", pattern="floors/flagstones", palette=["#a5846d", "#8a6b57", "#b39680", "#94806d"], scale=1.4, _about="laterite flags"), P(n("sand", "dune"), pattern="stone/sand", palette=["#d6c6a8", "#cab999", "#dfd1b8", "#bfad8c"], scale=2.0),
        P(n("laterite"), surface="wall", pattern="stone/ashlar", palette=LATE, scale=.9), P(n("laterite"), pattern="floors/flagstones", palette=LATE),
        P(n("steps"), pattern="stone/ashlar fine", palette=KHON, scale=1.5),
        *[P(some("figures", k, 4) + some("players", k, 4) + some("beasts", k, 4), pattern="stone/granite", palette=c) for k, c in enumerate((KHON, OCHR, RUST, GREY))],
        {"side": "in", "surface": "wall", "within": grow(p["CELL"], .3), "pattern": "painted/konark ashlar", "palette": HIGH, "_about": "the cell: plain walls"},
        {"side": "in", "surface": "wall", "within": grow(p["H"], .4), "below": 17.7, "pattern": "painted/konark ashlar", "palette": HALL, "_about": "the hall: bare of carving, its courses showing through what is left of the plaster"},
        {"side": "in", "surface": "floor", "pattern": "floors/flagstones", "palette": DIM}, {"side": "in", "surface": "wall", "pattern": "painted/konark ashlar", "palette": HIGH}, {"side": "in", "pattern": "painted/konark ashlar", "palette": HALL},
        P(n("wall", "core", "carved"), surface="floor", pattern="floors/flagstones", palette=KHON),
        P(n("wall"), surface="wall", pattern="painted/konark ashlar", palette=FACE, _about="khondalite, dry-laid: ochre, rust, grey"), P(n("wall"), pattern="painted/konark ashlar weathered", palette=ROOF),
        *[P(["tower tower"], above=a, pattern="painted/konark ashlar weathered", palette=soft(FACE, ROOF, k), _about="the tower darkens with the weather towards its head") for a, k in ((48.0, 1), (42.0, .75), (36.0, .5), (30.0, .25), (0, 0))],
        P(n("groove"), color="#54493f", accent="#463c33", pat="plaster", _about="the shadow in the amalakas' grooves"), P([x for x in n("ribs") if "crown" in x or "bell" in x], pattern="stone/granite", palette=["#94836f", "#867663", "#776857", "#a39280"]), P(n("ribs"), pattern="painted/konark ashlar", palette=FACE), P(n("coping"), pattern="painted/konark ashlar weathered", palette=HIGH),
        P(n("stones"), pattern="stone/granite", palette=GREY), P(n("wheel"), pattern="stone/granite", palette=["#ad9a83", "#a28e77", "#947f69", "#bdab95"], _about="the wheels: the finest, palest blocks"),
        {"pattern": "stone/granite", "palette": KHON, "_about": "the carved khondalite, weathered warm and brown-grey"}]
    return {"name": "Sun Temple, Konark", "building": "architecture/konark", "_about": "The Sun Temple of Konark (code/tools/archgen/konark.py): weathered khondalite, chlorite doors and images, laterite walls and paving, sand.",
            "stone": {"color": KHON[0], "accent": KHON[2], "pat": "ashlar"}, "rules": [r for r in rules if r.get("parts", 1)]}
