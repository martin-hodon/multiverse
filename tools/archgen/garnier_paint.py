# THE PALAIS GARNIER'S PAINTED SURFACES as patterns (docs/patterns.md): the auditorium's ceiling, the Grand Foyer's canvases, the vault over the Grand
# Escalier, the avant-foyer's mosaic, gilt panels. The paintings are colour compositions of our own: neither Chagall's, Baudry's nor Pils's.
import json, math, random, re
from rotonda_paint import c2, rect, line, blob
from sanssouci_paint import frame, dots, scroll, leafy, GOLD, LIGHT, UMBER

PI = math.pi


def cloudlet(R, x, y, r, col, a=.55, n=9):
    return blob([(x + r * (1 + .35 * R.uniform(-1, 1)) * math.cos(2 * PI * k / n), y + .7 * r * (1 + .35 * R.uniform(-1, 1)) * math.sin(2 * PI * k / n)) for k in range(n)], col, alpha=a)


def ceiling():
    """five fields of colour turning round a sun, brushed arcs and loose dabs in them"""
    R = random.Random(19)
    S = 20.6
    FIELD = [("#2f5fa8", "#5d8fcf", "#d8e2ee"), ("#3f8a5a", "#79b56f", "#e6d36a"), ("#c9443a", "#e2815a", "#f0c9a0"), ("#e0b43c", "#f0d67c", "#c9683a"), ("#d9dbe0", "#a9bcd6", "#7a6fae")]
    p = lambda r, t: (r * math.cos(t), r * math.sin(t))
    L = []
    for k, (a, b, c) in enumerate(FIELD):
        t0, t1 = 2 * PI * k / 5 + .3, 2 * PI * (k + 1) / 5 + .3
        L.append(blob([p(1.8, t0), *[p(10.2, t0 + (t1 - t0) * j / 8 + .12 * math.sin(j)) for j in range(9)], p(1.8, t1), p(1.5, (t0 + t1) / 2)], a))
        for _ in range(16): L.append(cloudlet(R, *p(R.uniform(3, 9), R.uniform(t0 + .12, t1 - .12)), R.uniform(.5, 1.5), R.choice((a, b, b, c)), .5))
        for _ in range(5):
            r, t = R.uniform(4, 8.8), R.uniform(t0 + .15, t1 - .55)
            L.append(line([p(r + .5 * math.sin(3 * j / 7 + r), t + .45 * j / 7) for j in range(8)], c, R.uniform(.06, .22)))
        L.append(dots([p(R.uniform(3.4, 9.2), R.uniform(t0 + .1, t1 - .1)) for _ in range(22)], .11, c)); L.append(dots([p(R.uniform(3.4, 9.2), R.uniform(t0 + .1, t1 - .1)) for _ in range(12)], .2, FIELD[(k + 2) % 5][1], alpha=.8))
    L += [{"shape": "circle", "r": 2.7, "fill": "#efc34a"}, {"shape": "star", "n": 22, "r": 2.6, "inner": .6, "fill": "#d9683a"}, {"shape": "circle", "r": 1.5, "fill": "#f4e3a4"}, {"shape": "ring", "r": 9.85, "w": .45, "fill": GOLD}]
    return {"size": [S, S], "repeat": False, "palette": ["#5d8fcf", "#d8e2ee"], "res": 2048, "ground": 0, "_about": "the Palais Garnier's auditorium: a colour composition of our own (not Chagall's): five fields turning round a sun", "layers": L}


def sky(W, H, seed, fig, res=2048, about="", gold=True):
    """an opened heaven: cloud banks, light in the middle, and the coloured draperies of floating figures (fig of them)"""
    R = random.Random(seed)
    L = [{"field": "cloud", "colors": ["#6f93b8", "#c9d3d8"], "freq": 2, "amount": 1}]
    for _ in range(26): L.append(cloudlet(R, W * R.gauss(0, .13), H * R.gauss(0, .13), R.uniform(.7, 1.7), R.choice(("#f0dfb0", "#f3e8c8", "#e9cf9c")), .4))
    edge = lambda: (R.choice((-1, 1)) * W * R.uniform(.22, .47), R.uniform(-.46, .46) * H) if R.random() < .5 else (R.uniform(-.46, .46) * W, R.choice((-1, 1)) * H * R.uniform(.24, .46))
    for _ in range(34): L.append(cloudlet(R, *edge(), R.uniform(.6, 1.6), R.choice(("#e6e0d2", "#b9b6b4", "#d9c3a4", "#8f9aa8")), .5))
    for _ in range(fig):
        x, y = edge(); s = R.choice((-1, 1)); q = R.uniform(.75, 1.1)
        L += [blob([(x, y), (x + s * .5 * q, y + .28 * q), (x + s * 1.1 * q, y + .05 * q), (x + s * .8 * q, y - .3 * q), (x + s * .2 * q, y - .35 * q)], R.choice(("#a8433a", "#3f5f94", "#c98f3a", "#5a7d55", "#8a5a86"))),
              blob([(x - s * .02 * q, y + .2 * q), (x + s * .3 * q, y + .22 * q), (x + s * .3 * q, y - .12 * q), (x + s * .02 * q, y - .16 * q)], "#dcae88"), dots([(x - s * .14 * q, y + .12 * q)], c2(.14 * q), "#d8a680"),
              line([(x + s * .1 * q, y + .15 * q), (x - s * .1 * q, y + .5 * q), (x - s * .02 * q, y + .75 * q)], "#dcae88", c2(.08 * q))]
    return {"size": [c2(W), c2(H)], "repeat": False, "palette": ["#6f93b8", "#c9d3d8"], "res": res, "ground": 0, "_about": about, "layers": L}


def foyer(W, H):
    """the Grand Foyer's ceiling: three canvases, medallions between them, all in heavy gilding"""
    base = sky(W, H, 7, 40, about="the Palais Garnier's Grand Foyer: three framed heavens in gilt stucco (our own, after the scheme of the ceiling only)")
    L = base["layers"]
    hole = [(-12.2, 5.6), (0, 5.2), (12.2, 5.6)]
    xs = [-W / 2, -17.8, -6.6, -5.2, 5.2, 6.6, 17.8, W / 2]
    for a, b in ((xs[0], xs[1]), (xs[2], xs[3]), (xs[4], xs[5]), (xs[6], xs[7])): L.append(rect((a + b) / 2, 0, b - a, H, "#b98d38"))
    for s in (-1, 1): L.append(rect(0, s * (H / 2 + 2.1) / 2, W, H / 2 - 2.1, "#b98d38"))
    for x, w in hole: L += [frame(x, 0, 2 * w, 4.2, .22, LIGHT), frame(x, 0, 2 * w + .5, 4.7, .07, UMBER)]
    for x in (-20.4, -5.9, 5.9, 20.4):
        L += [{"shape": "ellipse", "rx": .62 if abs(x) < 6 else 1.9, "ry": 1.5, "at": [x, 0], "fill": "#4f6f96", "stroke": LIGHT, "line": .12}]
        for sy in (-1, 1): L += scroll(x, sy * 1.8, .8, 1, sy, LIGHT) + scroll(x, sy * 1.8, .8, -1, sy, LIGHT)
    n = int(W / 2)
    for k in range(n):
        for sy in (-1, 1): L += scroll(-W / 2 + (k + .5) * W / n, sy * 2.5, .42, 1 if k % 2 else -1, sy, UMBER)
    return base


def gilt():
    """a wall's gilded panel, 2.4 m wide: a lyre, scrolls, a frame"""
    W, H = 2.4, 3.0
    L = [frame(0, 0, W - .16, H - .16, .07, 2), frame(0, 0, W - .42, H - .42, .025, 3), {"shape": "ellipse", "rx": .5, "ry": .62, "fill": 1, "stroke": 2, "line": .05}]
    for s in (-1, 1):
        L += scroll(s * .2, .72, .6, s, 1, 2) + scroll(s * .2, -.72, .6, s, -1, 2) + [line([(s * .06, -.3), (s * .26, -.12), (s * .24, .14), (s * .1, .3), (s * .2, .42)], 2, .05), line([(s * .08, -.24), (s * .08, .26)], 3, .015)]
    L += [line([(-.18, .26), (.18, .26)], 2, .04)]
    return {"size": [W, H], "palette": ["#b8913f", "#a37b2e", "#e2c069", "#6b4c17"], "res": 512, "ground": 0, "_about": "the Palais Garnier: gilded panelling, a lyre in each", "layers": L}


def mosaic():
    W = 2.9
    L = [{"field": "cloud", "colors": [0, 1], "freq": 3, "amount": .5}]
    for s in (-1, 1):
        L += [rect(s * W / 2, 0, .3, W, "#8d3b2f"), rect(0, s * W / 2, W, .3, "#2f5a6b"), dots([(s * W / 2, -W / 2 + .29 * (k + .5)) for k in range(10)], .07, LIGHT), dots([(-W / 2 + .29 * (k + .5), s * W / 2) for k in range(10)], .07, LIGHT)]
    L += [{"shape": "circle", "r": .62, "fill": "#2f5a6b", "stroke": "#8d3b2f", "line": .09}, {"shape": "petals", "n": 8, "r": .5, "inner": .08, "w": .16, "fill": LIGHT}, dots([(0, 0)], .12, "#8d3b2f")]
    for sx in (-1, 1):
        for sy in (-1, 1): L += scroll(sx * .55, sy * .55, .62, sx, sy, "#47703f") + leafy([(sx * (.25 + .1 * k), sy * (.8 + .06 * k)) for k in range(5)], "#7a5a24")
    L.append({"field": "grain", "colors": [0, 2], "freq": 20, "amount": .12})
    return {"size": [W, W], "palette": ["#c9a24a", "#b58c34", "#e0c070"], "res": 1024, "ground": 0, "_about": "the Palais Garnier's avant-foyer: arabesques in mosaic on a gold ground", "layers": L}


def backcloth():
    """a stage cloth: a lake between wooded hills, a temple, evening light"""
    W, H = 21.0, 14.2
    R, b = random.Random(5), -H / 2
    hill = lambda y, a, f, col: blob([(-W, b - 1), *[(-W * .6 + W * 1.2 * k / 12, b + y + a * math.sin(f * k)) for k in range(13)], (W, b - 1)], col)
    L = [{"field": "cloud", "colors": ["#a9b9c4", "#ecd3a6"], "freq": 1.5, "amount": 1}, hill(6.2, .9, 1.1, "#8f9db0"), hill(5.0, .6, .8, "#768c86"), rect(0, b + 2.9, W, 2.2, "#a9b8b4"), hill(1.9, .5, 1.4, "#4f6446")]
    L += [rect(3.2 + .55 * k, b + 4.4, .2, 2.4, "#e4d8bd") for k in range(6)] + [rect(4.6, b + 5.75, 3.4, .3, "#d9cbac"), blob([(2.8, b + 5.9, 1), (4.6, b + 6.8, 1), (6.4, b + 5.9, 1)], "#cfc09f"), rect(4.6, b + 3.1, 3.6, .3, "#cdbf9f")]
    for s in (-1, 1):
        L.append(line([(s * 8.6, b), (s * 8.3, b + 4), (s * 8.8, b + 8)], "#3a2c1e", .6))
        L += [cloudlet(R, s * R.uniform(6.6, 10.6), b + R.uniform(6, 13), R.uniform(.9, 1.7), R.choice(("#3c5234", "#4b6340", "#5d744a")), .9) for _ in range(20)]
    return {"size": [W, H], "repeat": False, "palette": ["#a9b9c4", "#ecd3a6"], "res": 1024, "ground": 0, "_about": "a painted stage cloth: a lake and a temple", "layers": L}


def front():
    """a tier's front: ivory, gilt garlands and shells"""
    W, H = 1.6, 1.0
    L = [rect(0, H / 2 - .06, W, .12, 2), rect(0, -H / 2 + .06, W, .12, 2)] + scroll(.12, 0, .34, 1, 1, 2, .05) + scroll(-.12, 0, .34, -1, 1, 2, .05) + scroll(.12, 0, .3, 1, -1, 2, .05) + scroll(-.12, 0, .3, -1, -1, 2, .05)
    L += [{"shape": "petals", "n": 9, "r": .17, "inner": .03, "w": .07, "fill": 3}, {"shape": "petals", "n": 7, "r": .14, "inner": .02, "w": .06, "fill": 2, "at": [[W / 2, 0], [-W / 2, 0]]}]
    return {"size": [W, H], "palette": ["#d9c79c", "#c9b07a", "#b98a33", "#ecd083"], "res": 512, "ground": 0, "_about": "the Palais Garnier's house: the fronts of the boxes, ivory and gilt", "layers": L}


def breccia():
    """the Grand Escalier's monoliths: warm brown marble broken into paler and darker pieces, pale veins between -- no
    joints, each shaft is one stone"""
    R = random.Random(8)
    L = []
    for _ in range(26): L.append(cloudlet(R, R.uniform(-.55, .55), R.uniform(-1.1, 1.1), R.uniform(.07, .2), R.choice(("#a37a5e", "#cfae90", "#8d644b", "#c39c7c", "#dcc3a8")), .75, 7))
    for k in range(15):
        x, y, a = R.uniform(-.6, .6), R.uniform(-1.2, 1.2), R.uniform(.5, 1.3) * R.choice((-1, 1)); P = [(x, y)]
        for _ in range(7):
            a += R.uniform(-.5, .5); x += .11 * math.cos(a); y += .11 * math.sin(a); P.append((x, y))
        L.append(line(P, "#f4e8d6" if k % 3 else "#6a4635", R.choice((.005, .008, .013))))
    return {"size": [1.2, 2.4], "palette": ["#b8927a", "#a37a5e", "#7b5642", "#f0e0cc"], "res": 512, "ground": 0, "_about": "the Palais Garnier's stair columns: brown breccia with pale veins, in one piece", "layers": L}


def dance_mirror():
    """the Foyer de la Danse as its end mirror shows it: ceiling, gilt walls with twisted columns, boards, the opening to the stage"""
    W, H = 8.6, 5.2
    w, h, y = 1.7, 1.0, -.15                           # (the far wall in the glass)
    q = lambda *P, col: blob([(px, py, 1) for px, py in P], col)
    a, b, c, d = (-w, y - h), (w, y - h), (w, y + h), (-w, y + h)
    A, B, C, D = (-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)
    L = [q(A, B, b, a, col="#7d5738"), q(D, C, c, d, col="#6d8fae"), q(A, a, d, D, col="#a98440"), q(B, C, c, b, col="#b48e48"), q(a, b, c, d, col="#c09a50")]
    L += [line([(-W / 2 + W * k / 10, -H / 2), (-w + 2 * w * k / 10, y - h)], "#5d3e26", .025) for k in range(11)]
    L += [rect(0, y - .12, 1.7, 1.76, "#2f2a2e"), rect(0, y - .35, 1.5, 1.2, "#4d5a5e"), rect(0, y - .8, 1.5, .4, "#6b5138")]
    L += [cloudlet(random.Random(k + 5), -2.4 + 1.2 * k, 1.75 + .12 * (k % 3), .42, "#d9d2c0", .5) for k in range(5)]
    for s in (-1, 1):
        for t in (.12, .22, .5, .58, .82, .88):
            x = s * (W / 2 + (w - W / 2) * t); f = 1 - t * (1 - 2 * w / W); lo, hi = -H / 2 + (y - h + H / 2) * t, H / 2 + (y + h - H / 2) * t
            L += [line([(x, lo + .05), (x, hi - .1)], "#e0bd68", c2(.26 * f)), line([(x + .05 * f, lo + .05), (x + .05 * f, hi - .1)], "#7a5a22", c2(.05 * f))]
        L += [line([(s * W / 2, H / 2 - .3), (s * w, y + h - .1)], "#e6c877", .1), line([(s * (W / 2 - .7), -H / 2 + 1.0), (s * (w - .1), y - h + .42)], "#4a3a20", .04)]
    L += [line([(0, H / 2), (0, 1.35)], "#c89b3c", .04), {"shape": "ellipse", "rx": .42, "ry": .3, "fill": "#f0dc9c", "at": [0, 1.2], "stroke": "#b98a33", "line": .06}]
    L += [q((-W / 2, -1.2), (-W / 2, .4), (-1.2, H / 2), (-2.6, H / 2), col="#ffffff")]
    L[-1]["alpha"] = .08
    return {"size": [W, H], "repeat": False, "palette": ["#b48e48", "#7d5738"], "res": 1024, "ground": 0, "_about": "the Palais Garnier's Foyer de la Danse as seen in its own mirror", "layers": L}


def write():
    pats = {"garnier ceiling": ceiling(), "garnier vault": sky(17.4, 17.4, 3, 46, about="the vault over the Grand Escalier: an opened heaven of our own (the four canvases there are by Pils)"), "garnier foyer": foyer(46, 11.4),
            "garnier dance": sky(12.1, 11.7, 11, 26, 1024, "the Foyer de la Danse, its ceiling"), "garnier gilt": gilt(), "garnier mosaic": mosaic(), "garnier box front": front(), "garnier backcloth": backcloth(), "garnier breccia": breccia(), "garnier dance mirror": dance_mirror()}
    path = "assets/patterns/painted.json"              # (a line to each pattern, an old one of the name replaced: sanssouci_paint.write)
    text = open(path).read()
    for k in pats: text = re.sub(r',\n    "%s": \{"size".*' % k, lambda m: "," if m.group().endswith(",") else "", text)
    text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text)
    end = re.search(r"\s*\}\s*\}\s*$", text)
    text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]
    json.loads(text)
    open(path, "w").write(text)
