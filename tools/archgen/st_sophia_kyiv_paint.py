# SAINT SOPHIA'S SURFACES (docs/patterns.md): the mosaics of the apse and the dome, the frescoes, the opus mixtum, the cast-iron floor.
# Every figure is composed from the project's own story canon (docs/story.md) after what the cathedral shows and where; none is traced or copied.
import json, math, os, re
from kit import ROOT
from rotonda_paint import c2, rect, line, blob

GOLD = {"cobalt": 4, "ruby": 3, "gold": 1, "emerald": 8, "white": 5, "flesh": 7, "purple": 10, "sky": 11, "amber": 2, "navy": 10, "brown": 12, "rose": 3, "olive": 8, "grey": 13}
FRESCO = ["#c9b68e", "#c39a4c", "#a5764a", "#8c4a38", "#4d6076", "#ddd2b8", "#4a352a", "#c79a74", "#6d7a5a", "#9a6b4c", "#6b4657", "#8698a0", "#6a4a2c", "#a39a86"]
PEOPLE = [("father", {}), ("apostle-byz", {}), ("george", {"underfoot": None}), ("lady", {"halo": "gold"}), ("archangel", {}), ("father", {"pose": "bless"}), ("john-baptist", {}), ("mary", {}), ("king", {"halo": "gold"}), ("apostle-byz", {"pose": "stand"}), ("bishop", {"halo": "gold"}), ("gabriel", {})]
SCENES = ["crucifixion", "resurrection", "supper", "abraham", "cana", "pentecost", "presentation", "baptism"]
GAMES = ["hunt-boar", "gladiators", "hunt-stag", "orpheus", "venatio", "hunt-hare"]
WORN = [{"field": "cloud", "colors": [0, 13], "freq": 3, "amount": .35, "alpha": .3}]


def who(name, seed, x0, x1, y0, y1, wear=None, ground="gold", w=.02):
    """one person of the canon, fitted to a frame"""
    return {"kind": "story", "person": name, "wear": wear or {}, "seed": seed, "frame": {"x0": c2(x0), "x1": c2(x1), "y0": c2(y0), "y1": c2(y1)}, "dye": GOLD, "ink": 6, "ground": ground, "line": w, "stone": w}


def tesserae(layers, stone, turned=False):
    """the drawing laid in glass. `turned`: drawn left for right, for a picture mapped round an axis or on a plan and seen from within"""
    if turned: layers = [{"scale": [-1, 1], "layers": layers}]
    return [{"kind": "mosaic", "stone": stone, "joint": .13, "groutColor": "#54422a", "seed": 5, "tone": .05, "gleam": .34, "wander": .3, "jitter": [.4], "halo": 1, "mix": {"0": [0, 0, 0, 0, 0, 1, 2]},
             "model": {"3": [-.12, -.03, .05], "4": [-.12, -.03, .06], "5": [-.1, -.02, .03]}, "layers": layers}]


def pat(w, h, layers, res=1024, about="", pal="gold-stone", ground=0, **kw):
    return {"size": [c2(w), c2(h)], "palette": pal, "ground": ground, "res": res, "_about": about, "layers": layers, **kw}


def scene(name, seed, x0, x1, y0, y1, ground, w=.012):
    return {"kind": "story", "scene": name, "seed": seed, "frame": {"x0": c2(x0), "x1": c2(x1), "y0": c2(y0), "y1": c2(y1)}, "dye": GOLD, "ink": 6, "ground": ground, "line": w, "stone": w}


def border(y, w, n, a=3, b=1, h=.24):
    """a band of leaves between two lines, w wide"""
    return [rect(0, y, w, h, a), rect(0, y + h * .5, w, h * .12, 5), rect(0, y - h * .5, w, h * .12, 5),
            {"shape": "petals", "n": 4, "r": c2(h * .36), "inner": .01, "w": c2(h * .24), "fill": b, "at": [[c2(-w / 2 + w * (i + .5) / n), c2(y)] for i in range(n)]}]


LETTERS = {"A": [[(0, 0), (.5, 1), (1, 0)], [(.2, .38), (.8, .38)]], "B": [[(0, 0), (0, 1), (.7, .85), (.6, .55), (0, .52), (.8, .4), (.75, .08), (0, 0)]], "E": [[(1, .9), (.4, 1), (.05, .5), (.4, 0), (1, .1)], [(.05, .5), (.8, .5)]],
           "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]], "Q": [[(.5, 0), (.05, .5), (.5, 1), (.95, .5), (.5, 0)], [(.05, .5), (.95, .5)]], "I": [[(.5, 0), (.5, 1)]], "K": [[(0, 0), (0, 1)], [(.95, 1), (.05, .45), (.95, 0)]],
           "L": [[(0, 0), (.5, 1), (1, 0)]], "M": [[(0, 0), (.1, 1), (.5, .3), (.9, 1), (1, 0)]], "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]], "O": [[(.5, 0), (.05, .5), (.5, 1), (.95, .5), (.5, 0)]], "P": [[(.1, 0), (.1, 1)], [(.1, 1), (.9, .85), (.8, .5), (.1, .45)]],
           "G": [[(0, 0), (0, 1), (1, 1), (1, 0)]], "C": [[(1, .9), (.4, 1), (.05, .5), (.4, 0), (1, .1)]], "T": [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], "Y": [[(0, 1), (.5, .5), (1, 1)], [(.5, .5), (.5, 0)]], "W": [[(.1, 1), (0, .2), (.3, 0), (.5, .4), (.7, 0), (1, .2), (.9, 1)]]}


def words(text, x, y, h, step, ink, w):
    """a line of Greek capitals in strokes (Q theta, L lambda, G pi, C sigma, W omega, H eta)"""
    return [line([(x + step * i + u * step * .68, y + v * h) for u, v in st], ink, w) for i, ch in enumerate(text) if ch in LETTERS for st in LETTERS[ch]]


def inscription(W, H):
    """Psalm 45 (46), 6: God is in the midst of her, she shall not be moved -- the verse over the Orans"""
    t = "+OQEOCENMECWAYTHCKAIOYCALEYQHCETAIBOHQHCEIAYTHOQEOCTOGPOCGPWIGPWI"; st = (W - .3) / len(t)
    L = [rect(0, 0, W, H, 0), rect(0, H / 2 - .035, W, .07, 3), rect(0, -H / 2 + .035, W, .07, 3), rect(0, H / 2 - .085, W, .02, 5), rect(0, -H / 2 + .085, W, .02, 5), line([(-W / 2 + .1, 0), (-W / 2 + .22, 0)], 6, .024), line([(-W / 2 + .16, -.07), (-W / 2 + .16, .07)], 6, .024)]
    return pat(W, H, L + words(t, -W / 2 + .15, -.12, .24, st, 6, .036), 2048, "the Greek verse round the conch, in strokes", repeat=False)


def orans(W, H):
    """THE VIRGIN ORANS, our own drawing: the blue robe, the violet mantle with gold folds, the kerchief at the red belt, hands raised, a jewelled footstool"""
    b, KX, KY = 0, 1.32, (H - .5) / 4.04; F = [rect(0, -H / 2 + .1, W, .2, 3), rect(0, -H / 2 + .22, W, .05, 5)] + [{"shape": "petals", "n": 4, "r": .07, "inner": .01, "w": .05, "fill": 1, "at": [[c2(-W / 2 + .1 + .2 * i), c2(-H / 2 + .1)] for i in range(int(W / .2))]}]; L = []
    B = lambda P, f: blob([(x, b + y) for x, y in P], f)
    S = lambda P, f, w=.03: line([(x, b + y) for x, y in P], f, w)
    both = lambda f: [f(s) for s in (-1, 1)]
    L += [rect(0, b - .04, 2.3, .2, 12), rect(0, b - .04, 2.2, .12, 2)] + [{"shape": "circle", "r": .045, "fill": f, "at": [[c2(-1.0 + .4 * i + d), c2(b - .04)] for i in range(5 + (d == 0))]} for f, d in ((5, 0), (3, .2))]
    L += [{"shape": "circle", "r": .56, "fill": 1, "stroke": 3, "line": .05, "at": [0, c2(b + 3.42)]}]
    L += both(lambda s: B([(s * .35, 2.95), (s * .74, 2.6), (s * .88, 1.9), (s * 1.2, .98), (s * .98, .8), (s * .86, 1.02), (s * .7, .84), (s * .5, 1.7)], 10))      # (the mantle's hanging ends)
    for k in range(4): L += both(lambda s: S([(s * (.52 + .1 * k), 2.5 - .1 * k), (s * (.62 + .1 * k), 1.7), (s * (.72 + .13 * k), .98)], 1 if k % 2 else 2, .028))
    L += both(lambda s: S([(s * .68, 1.2), (s * 1.14, 1.28)], 3, .04)) + both(lambda s: S([(s * .7, 1.1), (s * 1.17, 1.17)], 1, .03))
    L += [B([(-.42, 2.3), (.42, 2.3), (.52, 1.6), (.86, .2), (.6, .08), (.3, .2), (0, .08), (-.3, .2), (-.6, .08), (-.86, .2), (-.52, 1.6)], 4)]             # (the robe)
    L += [S([(x0, 1.95), (x1, 1.1), (x2, .22)], f, w) for x0, x1, x2, f, w in ((-.3, -.42, -.62, 6, .03), (-.12, -.1, -.2, 6, .035), (.12, .12, .22, 6, .035), (.3, .44, .64, 6, .03), (-.22, -.28, -.42, 11, .05), (.22, .3, .44, 11, .05), (0, .02, 0, 11, .04), (-.36, -.52, -.74, 1, .02), (.36, .52, .74, 1, .02))]
    L += [B([(s * .13, 1.75), (s * .34, 1.6), (s * .3, 1.05), (s * .16, 1.1)], 11) for s in (-1, 1)] + [S([(s * .14, 1.5), (s * .25, 1.3), (s * .28, 1.12)], 4, .02) for s in (-1, 1)]
    L += both(lambda s: B([(s * .42, 2.82), (s * .78, 2.3), (s * 1.06, 2.32), (s * 1.12, 2.95), (s * .9, 2.98), (s * .86, 2.62), (s * .56, 2.86)], 4)) + both(lambda s: S([(s * .8, 2.42), (s * .97, 2.5), (s * 1.0, 2.8)], 11, .04))
    L += [rect(s * 1.01, b + 2.9, .25, .2, 2) for s in (-1, 1)] + [rect(s * 1.01, b + 2.9, .13, .03, 5) for s in (-1, 1)] + [rect(s * 1.01, b + 2.9, .03, .13, 5) for s in (-1, 1)]
    for s in (-1, 1):                                  # (the hands: a palm, four fingers, a thumb)
        L += [B([(s * .91, 2.99), (s * 1.1, 2.99), (s * 1.12, 3.24), (s * .92, 3.24)], 7)] + [S([(s * (.94 + .053 * k), 3.2), (s * (.93 + .062 * k), 3.42 + (.05 if k in (1, 2) else 0))], 7, .05) for k in range(4)] + [S([(s * .93, 3.08), (s * .84, 3.24)], 7, .05)]
        L += [S([(s * (.967 + .053 * k), 3.22), (s * (.962 + .06 * k), 3.4)], 9, .012) for k in range(3)]
    L += [B([(-.3, 3.0), (-.66, 2.72), (-.72, 2.2), (-.36, 2.12), (.05, 1.98), (.42, 1.86), (.62, 2.1), (.7, 2.7), (.3, 3.0)], 10)]                          # (its front, drawn across to her left)
    L += [S([(-.62 + .06 * k, 2.62 - .1 * k), (-.1 + .05 * k, 2.42 - .09 * k), (.4, 2.62 - .13 * k)], 1 if k % 2 else 2, .028) for k in range(5)] + [S([(-.7, 2.2), (-.36, 2.11), (.05, 1.97), (.42, 1.86), (.62, 2.08)], 1, .04)]
    L += [B([(-.34, 2.9), (-.4, 3.4), (-.26, 3.76), (0, 3.86), (.26, 3.76), (.4, 3.4), (.34, 2.9), (0, 2.75)], 10), S([(-.33, 2.95), (-.38, 3.4), (-.25, 3.73), (0, 3.83), (.25, 3.73), (.38, 3.4), (.33, 2.95)], 1, .035)]
    L += [B([(-.235, 3.4), (-.2, 3.62), (0, 3.7), (.2, 3.62), (.235, 3.4), (.13, 3.12), (0, 3.05), (-.13, 3.12)], 7), S([(-.24, 3.45), (-.2, 3.62), (0, 3.69), (.2, 3.62), (.24, 3.45)], 4, .035), rect(0, b + 3.0, .2, .14, 7)]
    for s in (-1, 1): L += [S([(s * .05, 3.47), (s * .11, 3.5), (s * .17, 3.47)], 12, .022), {"shape": "circle", "r": .022, "fill": 6, "at": [c2(s * .105), c2(b + 3.43)]}, S([(s * .05, 3.425), (s * .105, 3.455), (s * .165, 3.425)], 6, .013)]
    L += [S([(.03, 3.47), (.035, 3.32), (-.02, 3.3)], 9, .016), S([(-.05, 3.21), (0, 3.2), (.05, 3.21)], 3, .025)]
    L += [{"shape": "petals", "n": 4, "r": .075, "inner": .01, "w": .04, "fill": 1, "at": [[0, c2(b + 3.78)], [-.5, c2(b + 2.66)], [.5, c2(b + 2.66)]]}]
    L += [S([(-.42, 1.93), (0, 1.86), (.42, 1.93)], 3, .06), B([(.0, 1.88), (.16, 1.88), (.2, 1.3), (.04, 1.3)], 5), S([(.05, 1.44), (.18, 1.44)], 3, .03), S([(.05, 1.38), (.19, 1.38)], 1, .025), *[S([(.06 + .04 * k, 1.3), (.06 + .042 * k, 1.2)], 5, .014) for k in range(4)]]
    L += [B([(s * .2, .1), (s * .46, .1), (s * .52, .0), (s * .3, -.02)], 3) for s in (-1, 1)]
    y = -H / 2 + .42; F += [{"scale": [KX, c2(KY)], "at": [0, c2(y)], "layers": L}]
    for t, x in (("MP", -W / 2 + .08), ("QY", W / 2 - .58)): F += words(t, x, H / 2 - .62, .3, .27, 6, .035) + [line([(x + .02, H / 2 - .24), (x + .44, H / 2 - .24)], 6, .03)]
    return pat(W, H, tesserae(F, .018), 2048, "the Virgin Orans, five metres tall, on gold: Saint Sophia of Kyiv's apse, a drawing of our own", repeat=False)


def apse(W, H):
    """the apse wall, floor to conch: marbled dado, the Fathers between the windows, the Communion of the Apostles, their borders"""
    b = -H / 2; L = []
    L += [rect(-W / 2 + W * (k + .5) / 10, b + 1.35, W / 10 - .1, 2.3, 13 if k % 2 else 9) for k in range(10)] + border(b + 2.72, W, 44)
    fathers = [-5.0, -4.3, -3.6, -1.35, -.85, .85, 1.35, 3.6, 4.3, 5.0]
    L += [who("father", 11 + k, x - .36, x + .36, b + 2.95, b + 5.75, {"pose": "book"}) for k, x in enumerate(fathers)]
    L += border(b + 6.12, W, 44)
    L += [rect(0, b + 6.36, W, .2, 8), rect(0, b + 7.0, 1.7, 1.2, 3), rect(0, b + 7.62, 1.9, .1, 1), *[rect(s * .8, b + 7.6, .08, 2.3, 1) for s in (-1, 1)], blob([(-1.0, b + 8.7), (0, b + 9.35), (1.0, b + 8.7)], 1), {"shape": "circle", "r": .16, "at": [0, c2(b + 7.8)], "fill": 5, "stroke": 1, "line": .04}]
    for s in (-1, 1):
        L += [who("archangel", 4 + s, s * 1.22 - .34, s * 1.22 + .34, b + 6.4, b + 8.6, {"holdL": None, "holdR": None, "pose": "present"}), who("pantocrator", 5, s * 1.95 - .42, s * 1.95 + .42, b + 6.4, b + 8.75, {"pose": "present", "holdR": None, "turn": s})]
        L += [who("apostle-byz", 20 + k + 7 * (s > 0), s * (2.75 + .5 * k) - .34, s * (2.75 + .5 * k) + .34, b + 6.4, b + 8.45, {"pose": "adore", "holdL": None, "turn": -s}) for k in range(6)]
    L += border(b + 9.5, W, 44) + [rect(0, H / 2 - .1, W, .2, 1)]
    return pat(W, H, tesserae(L, .026, True), 2048, "Saint Sophia of Kyiv's apse wall: the Church Fathers, and over them the Communion of the Apostles at the altar", repeat=False)


def dome(D):
    """the main dome from below: the Pantocrator in his rings, four archangels round him"""
    L = [{"shape": "circle", "r": 1.95, "fill": 0}, who("pantocrator", 5, -1.35, 1.35, -1.55, 1.6, {"bust": True, "holdR": "book"}, w=.03)]
    L += [{"shape": "ring", "r": c2(r), "w": c2(w), "fill": f} for r, w, f in ((2.05, .12, 3), (2.16, .1, 5), (2.27, .12, 4), (2.38, .1, 8), (2.49, .1, 1))]
    L += [{"rot": 45 + 90 * k, "layers": [who("archangel", 7, -.62, .62, -3.85, -2.6, {"wings": "purple" if k else "cobalt"}, w=.025)]} for k in range(4)]
    return pat(D, D, tesserae(L, .024, True), 2048, "Christ Pantocrator in a medallion of many rings, four archangels with orbs and labara round him", repeat=False)


def drum():
    """one bay of the drum: an apostle on the pier between two windows"""
    W, H = 2.02, 5.8
    L = [who("apostle-byz", 41, -.55, .55, -1.9, 1.5)] + border(-2.5, W, 8) + border(2.6, W, 8)
    return pat(W, H, tesserae(L, .024, True), 1024, "an apostle on gold between two windows of Saint Sophia's drum")


def saint(k, W=1.0, H=2.4):
    n, wear = PEOPLE[k]
    L = [rect(0, 0, W, H, 3), rect(0, 0, W - .07, H - .07, 5), rect(0, 0, W - .1, H - .1, 4 if k % 2 else 11), rect(0, -H / 2 + .2, W - .1, .3, 8), who(n, 31 + k, -W / 2 + .08, W / 2 - .08, -H / 2 + .1, H / 2 - .16, wear, "navy", .02 * W)]
    return pat(W, H, L + WORN, 512, "a saint on a pier of Saint Sophia, Kyiv: fresco, in the 11th century's ochres, greys and olive", FRESCO, repeat=False)


def roundel(k):
    n, wear = PEOPLE[k]; R = .45
    return pat(.9, .9, [{"shape": "circle", "r": R, "fill": 3}, {"shape": "circle", "r": .4, "fill": 5}, {"shape": "circle", "r": .38, "fill": 11 if k % 2 else 4}, who(n, 60 + k, -.27, .27, -.36, .33, {**wear, "bust": True}, "navy", .012)] + WORN, 384, "a saint's bust in a ring", FRESCO, 3, repeat=False)


def company(W=3.0, H=1.75):
    """Yaroslav's kin, walking in a row"""
    L = [rect(0, 0, W, H, 3), rect(0, 0, W - .08, H - .08, 11), rect(0, -H / 2 + .18, W - .08, .28, 8)]
    L += [who(q, 50 + i, -1.4 + .56 * i, -.84 + .56 * i, -H / 2 + .1, H / 2 - (.12 + .07 * i), {"halo": "gold"}, "sky", .014) for i, q in enumerate(["king", "lady", "lady", "lady", "lady"])]
    return pat(W, H, L + WORN, 768, "Yaroslav's family in a row, after the nave's portrait", FRESCO, repeat=False)


def feast(k):
    """a story from the Gospels or the Law, in its red frame"""
    W, H = 3.0, 1.75; L = [rect(0, 0, W, H, 3), rect(0, 0, W - .08, H - .08, 5), rect(0, 0, W - .11, H - .11, 11 if k % 2 else 4), rect(0, -H / 2 + .18, W - .11, .26, 8), scene(SCENES[k], 5 + k, -W / 2 + .1, W / 2 - .1, -H / 2 + .12, H / 2 - .1, "navy")]
    return pat(W, H, L + WORN, 768, f"a scene on Saint Sophia's walls: {SCENES[k]}", FRESCO, repeat=False)


def game(k):
    W, H = 2.3, 1.55; L = [rect(0, 0, W, H, 0), {"field": "cloud", "colors": [0, 5], "freq": 2, "amount": .7}, scene(GAMES[k], 21 + k, -W / 2 + .06, W / 2 - .06, -H / 2 + .16, H / 2 - .16, "white"), rect(0, -H / 2 + .05, W, .1, 3), rect(0, H / 2 - .05, W, .1, 3), rect(0, -H / 2 + .13, W, .03, 2)]
    return pat(W, H, L + WORN, 768, f"a ruler's pictures on Saint Sophia's stairs: {GAMES[k]}", FRESCO, repeat=False)


def plaster():
    """old plaster: ochre washes, paler patches where the paint is gone, scratches"""
    W = 5.6; L = [{"field": "cloud", "colors": [0, 5], "freq": 2, "amount": .8}, {"field": "cloud", "colors": [0, 13, 2], "freq": 5, "amount": .6, "alpha": .22}]
    for x, y, r in ((-1.9, 1.3, .5), (.6, -1.7, .7), (1.9, .6, .42), (-.7, .1, .3), (-2.0, -1.4, .36)): L.append(blob([(x + r * math.cos(t) * (1 + .35 * math.sin(3 * t + x)), y + .7 * r * math.sin(t) * (1 + .3 * math.cos(2 * t + y))) for t in [2 * math.pi * k / 9 for k in range(9)]], 5) | {"alpha": .2})
    return pat(W, W, L, 768, "Saint Sophia's old plaster, washed ochre, worn pale in patches", FRESCO)


def band():
    W, H = 2.4, .26; return pat(W, H, [rect(0, 0, W, H, 9)] + border(0, W, 12, 9, 0, .22) + [{"field": "cloud", "colors": [0, 5], "freq": 3, "amount": .9, "alpha": .25}], 512, "a band of leaves run round the walls", FRESCO)


def vault():
    return pat(1.1, 1.1, [{"field": "cloud", "colors": [0, 5], "freq": 2, "amount": .8}, {"shape": "petals", "n": 8, "r": .075, "inner": .015, "w": .025, "fill": 9, "at": [[0, 0]]}, {"shape": "petals", "n": 4, "r": .04, "inner": .01, "w": .02, "fill": 8, "at": [[.55, .55], [-.55, .55], [.55, -.55], [-.55, -.55]]}, {"field": "cloud", "colors": [0, 5], "freq": 3, "amount": .9, "alpha": .4}], 256, "small flowers strewn over the vaults, faded", FRESCO)


STUCCO = ["#8fbcc0", "#f8f7f3", "#d9dedb"]


def scrolls(x, y, r, s, w):
    return [line([(x + s * r * (1 - .8 * k / 14) * math.cos(1.57 + 9 * k / 14), y + r * (1 - .8 * k / 14) * math.sin(1.57 + 9 * k / 14)) for k in range(15)], 1, w)]


def garland():
    """a panel of the bell tower: flowers, leaves and scrolls hung one under another, white on turquoise"""
    W, H = 1.0, 2.6; L = [rect(0, 0, W, H, 0), {"shape": "frame", "w": W - .06, "h": H - .06, "t": .05, "fill": 1}, line([(0, -1.15), (0, 1.15)], 1, .03)]
    for k in range(5):
        y = 1.06 - .46 * k
        L += [{"shape": "petals", "n": 6, "r": .13, "inner": .02, "w": .09, "fill": 1, "at": [0, c2(y)]}, {"shape": "circle", "r": .035, "fill": 2, "at": [0, c2(y)]}]
        for s in (-1, 1): L += scrolls(s * .2, y - .22, .13, s, .035) + [blob([(s * .05, y - .1), (s * .22, y - .02), (s * .34, y + .06), (s * .2, y + .08)], 1)]
    return pat(W, H, L, 768, "white stucco garlands on turquoise", STUCCO, repeat=False)


def scrollwork():
    W = 1.4; L = [rect(0, 0, W, W, 0)]
    for s in (-1, 1): L += scrolls(s * .32, .3, .28, s, .06) + scrolls(s * .34, -.32, .24, s, .06) + [blob([(s * .05, 0), (s * .3, -.04), (s * .55, .06), (s * .3, .1)], 1), blob([(s * .6, .1), (s * .68, .4), (s * .6, .62), (s * .55, .4)], 1)]
    return pat(W, W, L + [{"shape": "petals", "n": 6, "r": .14, "inner": .02, "w": .1, "fill": 1, "at": [[0, 0], [0, .6]]}], 512, "white stucco scrolls on pale blue", STUCCO)


def flowers():
    W = 1.2; L = [{"field": "cloud", "colors": [0, 1], "freq": 5, "amount": 1}]
    for i in range(36): L.append({"shape": "petals", "n": 5, "r": .07, "inner": .01, "w": .05, "fill": 2 + i % 4, "at": [c2(-.5 + .2 * (i % 6) + .04 * (i % 5)), c2(-.5 + .2 * (i // 6) + .03 * (i % 7))]})
    return pat(W, W, L, 384, "a flower bed", ["#4f7a38", "#3f6630", "#c8353c", "#efc540", "#f2efe6", "#b5509a"])


def opus():
    """opus mixtum: courses of thin brick with every other one sunk behind pink mortar, a band of rough red quartzite"""
    W, H = 1.6, 1.0; L = [rect(0, 0, W, H, 1, vary=.04)]
    for k in range(5):
        y = -H / 2 + .05 + .11 * k
        L.append(rect(0, y, .34, .042, 0, vary=.12) | {"at": [[c2(-W / 2 + .1 + .36 * i + (.18 if k % 2 else 0)), c2(y)] for i in range(5)]})
    x = -W / 2 + .02
    for k, w in enumerate((.42, .3, .5, .32)): L.append(blob([(x + .02, .1), (x + w * .5, .07), (x + w - .03, .12), (x + w - .02, .4), (x + w * .5, .45), (x + .03, .4)], 2 + k % 2)); x += w
    return pat(W, H, L, 512, "Rus opus mixtum: thin brick, sunk courses under pink mortar, bands of quartzite", ["#b0694e", "#d9bba4", "#8e5a50", "#a3746a"], 1)


def iron():
    L = [rect(0, 0, .59, .59, 0, r=.01), {"shape": "frame", "w": .54, "h": .54, "t": .02, "fill": 2}, {"shape": "ring", "r": .19, "w": .025, "fill": 2}, {"shape": "petals", "n": 8, "r": .16, "inner": .03, "w": .05, "fill": 2}]
    L += [{"shape": "petals", "n": 3, "r": .07, "inner": .01, "w": .03, "fill": 2, "at": [[x, y] for x in (-.21, .21) for y in (-.21, .21)]}]
    return pat(.6, .6, L, 512, "the cast-iron floor plates, their relief worn bright", ["#4a4744", "#2f2d2b", "#68635d"], 1)


def slate():
    W, H = 2.2, 1.0; L = [rect(0, 0, W, H, 0), {"shape": "frame", "w": 2.08, "h": .9, "t": .06, "fill": 2}]
    for x in (-.68, 0, .68): L += [{"shape": "ring", "r": .29, "w": .05, "fill": 2, "at": [x, 0]}, {"shape": "petals", "n": 8 if x else 6, "r": .22, "inner": .03, "w": .08, "fill": 2, "at": [x, 0]}]
    L += [{"shape": "ring", "r": .09, "w": .035, "fill": 2, "at": [[-.34, .26], [-.34, -.26], [.34, .26], [.34, -.26]]}]
    return pat(W, H, L, 512, "a carved slab of red Ovruch slate from the gallery's parapet: knotted rings and rosettes", ["#8b6466", "#74504f", "#b08c8a"])


def icons(who_="theotokos", seed=9):
    W, H = 1.2, 2.2
    L = [rect(0, 0, W, H, 1), rect(0, -.05, .86, 1.7, 3), rect(0, -.05, .8, 1.64, 0), who(who_, seed, -.36, .36, -.82, .7, {}, "gold", .015)]
    for s in (-1, 1): L += [{"shape": "petals", "n": 6, "r": .1, "inner": .01, "w": .05, "fill": 2, "at": [[c2(s * .5), c2(-.9 + .3 * i)] for i in range(7)]}]
    return pat(W, H, L + [blob([(-.45, .84), (0, 1.06), (.45, .84)], 2)], 512, "an icon in a carved gilt frame", ["#d6b765", "#c99a3a", "#e6c46a", "#7d2d26", "#34507a", "#efe6d0", "#3a2415", "#d0a27a", "#4d6b4a", "#9c6e4e", "#5b2a6e", "#7f9fc0", "#6a4a2c", "#8b8676"])


def patterns(RA, AH, OR, D, IN):
    P = {"orans": orans(*OR), "apse": apse(math.pi * RA, AH), "dome": dome(D), "apostles": drum(), "inscription": inscription(*IN), "plaster": plaster(), "band": band(), "vault": vault(), "opus mixtum": opus(), "iron floor": iron(), "slate": slate(),
         "icon 1": icons(), "icon 2": icons("pantocrator", 5), "garland": garland(), "scrollwork": scrollwork(), "flowers": flowers(), "scene 9": company()}
    n = len(PEOPLE)
    P.update({f"saint {k + 1}": saint(k) for k in range(n)}); P.update({f"narrow {k + 1}": saint(k, .62, 1.9) for k in range(n)}); P.update({f"roundel {k + 1}": roundel(k) for k in range(n)})
    P.update({f"scene {k + 1}": feast(k) for k in range(len(SCENES))}); P.update({f"game {k + 1}": game(k) for k in range(len(GAMES))})
    return {f"sophia {k}": v for k, v in P.items()}


def write(pats, path=os.path.join(ROOT, "assets/patterns/painted.json")):
    text = open(path).read()                               # (a line to each pattern, an old one of the name replaced: brihadisvara_paint.write)
    text = re.sub(r',\n    "sophia [^"]*": \{"size".*', lambda m: "," if m.group().endswith(",") else "", text)
    text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text)
    end = re.search(r"\s*\}\s*\}\s*$", text)
    text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]
    json.loads(text); open(path, "w").write(text)
