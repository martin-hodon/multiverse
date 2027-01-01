"""church.py -- A GOTHIC CHURCH'S FURNISHING (2026-12-26), shared by every generator of one: the pieces as definitions of
their own (assets/architecture/furniture/), and `furnish`, which sets them out in a church whose axis runs along z, its
altar toward -z. Each piece stands on y = 0 and is seen from +z. Its parts are named by what they are made of ("winged
altar gilt"), so FINISH -- rules any church's finish takes in front of its own (`finish`) -- dresses them everywhere alike.
  winged-altar  a carved shrine between painted wings on its mensa, tracery and pinnacles over it (after 1450-1520)
  choir-stall   one seat of the stalls: misericord, arms, a high panelled back under a canopy
  pulpit        an octagonal stone pulpit on its foot, its stair, a sounding board on its post
  font          an octagonal font under a spired oak cover
  crown-light   a ring of candles on a chain (param `drop`: from the vault to the ring)
  triumph-cross the great crucifix on its beam across the choir's opening (param `span`)
None of them copies one church's own piece: they are the KIND such a church has. ESTIMATED.
    python3 code/tools/archgen/church.py        # writes the pieces and their patterns"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROOT, write_json, index_add
import close
PI = math.pi


class M:
    """closed solids gathered into one mesh, each wound outward by its own volume"""
    def __init__(self): self.V, self.F = [], []

    def _solid(self, V, T):
        vol = 0
        for a, b, c in T:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = V[a], V[b], V[c]
            vol += ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx)
        o = len(self.V) // 3
        for v in V: self.V += [round(c, 4) for c in v]
        for t in T: self.F += [o + i for i in (t if vol > 0 else t[::-1])]
        return self

    def rings(self, R):
        """convex rings of as many points each, skinned one to the next, both ends closed"""
        n = len(R[0]); V = [p for r in R for p in r]; T = []
        for i in range(len(R) - 1):
            for j in range(n):
                a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j
                T += [(a, b, c), (a, c, d)]
        for j in range(1, n - 1): T += [(0, j + 1, j), ((len(R) - 1) * n, (len(R) - 1) * n + j, (len(R) - 1) * n + j + 1)]
        return self._solid(V, T)

    def box(self, x0, x1, y0, y1, z0, z1):
        return self.rings([[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)] for y in (y0, y1)])

    def lathe(self, prof, n=8, x=0, z=0, turn=None):
        t = PI / n if turn is None else turn
        return self.rings([[(x + max(r, .002) * math.cos(t + 2 * PI * k / n), y, z + max(r, .002) * math.sin(t + 2 * PI * k / n)) for k in range(n)] for r, y in prof])

    def plate(self, pts, z0, z1):
        """a convex outline (x, y) from z0 to z1"""
        return self.rings([[(x, y, z) for x, y in pts] for z in (z0, z1)])

    def bar(self, a, b, w, d):
        """a bar in a plane of constant z: from (x, y, z) to (x, y, z), `w` across, `d` deep"""
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); u, v = -dy / L * w / 2, dx / L * w / 2
        return self.plate([(a[0] + u, a[1] + v), (b[0] + u, b[1] + v), (b[0] - u, b[1] - v), (a[0] - u, a[1] - v)], a[2] - d / 2, a[2] + d / 2)

    def pinnacle(self, x, y, z, w, h):
        """a small pinnacle: a square shaft, a gablet band, a spirelet and its finial"""
        s = w * .7071; q = PI / 4
        return self.lathe([(s, y), (s, y + h * .35), (s * 1.3, y + h * .38), (s * 1.3, y + h * .42), (s * .8, y + h * .45), (s * .15, y + h * .92), (s * .5, y + h * .95), (0, y + h)], 4, x, z, q)

    def gable(self, x, y, z, w, h, b, d):
        """an open gable of two bars, crockets up it, over a pointed arch"""
        self.bar((x - w / 2, y, z), (x, y + h, z), b, d); self.bar((x + w / 2, y, z), (x, y + h, z), b, d)
        for s in (-1, 1):
            for k in (.25, .5, .75): cx, cy = x + s * w / 2 * (1 - k), y + h * k; self.box(cx + s * b * .2 - b * .55, cx + s * b * .2 + b * .55, cy + b * .3, cy + b * 1.5, z - d * .4, z + d * .4)
        arc = [(x + w * .42 * math.cos(t), y + h * .62 * math.sin(t)) for t in [PI * k / 8 for k in range(9)]]
        for p, q in zip(arc, arc[1:]): self.bar((*p, z), (*q, z), b * .7, d * .7)
        return self

    def part(self, **kw): return {"type": "mesh", "verts": self.V, "faces": self.F, "at": [[0, 0, 0, 0]], **kw}


def write(name, title, about, parts, params=None):
    write_json(f"assets/architecture/furniture/{name}.json", {"name": title, "_about": about, "params": {"detail": 4, **(params or {})}, "parts": parts, "build": list(parts)})


def winged_altar():
    stone, oak, gilt, wings, back = M(), M(), M(), M(), M()
    stone.box(-2.6, 2.6, 0, .18, -1.1, 1.5).box(-1.6, 1.6, .18, .36, -.9, .95).box(-1.35, 1.35, .36, 1.22, -.6, .4).box(-1.5, 1.5, 1.22, 1.36, -.7, .5)
    oak.box(-1.4, 1.4, 1.36, 1.95, -.7, -.15)                                                       # the predella
    B, T, W = 1.95, 5.0, 1.45                                                                         # the shrine: a case open to the front
    for x in (-W, W - .12): oak.box(x, x + .12, B, T, -.75, -.1)
    oak.box(-W - .06, W + .06, B, B + .12, -.78, -.06).box(-W - .06, W + .06, T, T + .14, -.8, -.04); back.box(-W + .12, W - .12, B + .12, T, -.75, -.66)
    for k in range(4):                                                                                # its colonnettes and canopies over three figures
        x = -W + .16 + k * (2 * W - .32) / 3; gilt.lathe([(.05, B + .12), (.03, B + .2), (.03, T - .62), (.055, T - .55), (.055, T)], 6, x, -.2)
    for k in range(3): x = -W + .16 + (k + .5) * (2 * W - .32) / 3; gilt.gable(x, T - .62, -.18, (2 * W - .32) / 3, .58, .045, .07)
    for k, (h, w) in enumerate(((1.55, .3), (1.8, .34), (1.55, .3))):                                 # three figures, robed, haloed
        x, z = -W + .16 + (k + .5) * (2 * W - .32) / 3, -.42; y = B + .2; oak.box(x - .3, x + .3, B + .12, y, z - .2, z + .2)
        gilt.lathe([(w * .78, y), (w * .66, y + h * .3), (w * .6, y + h * .55), (w * .74, y + h * .76), (w * .3, y + h * .84), (w * .2, y + h * .86), (w * .34, y + h * .91), (w * .33, y + h * .96), (w * .1, y + h)], 10, x, z)
        for s in (-1, 1): gilt.rings([[(x + s * w * .7, y + h * .74, z - .05), (x + s * w * .45, y + h * .74, z - .05), (x + s * w * .45, y + h * .74, z + .06), (x + s * w * .7, y + h * .74, z + .06)],
                                     [(x + s * w * .5, y + h * .56, z + .1), (x + s * w * .2, y + h * .56, z + .1), (x + s * w * .2, y + h * .56, z + .24), (x + s * w * .5, y + h * .56, z + .24)]])
        gilt.plate([(x + w * .55 * math.cos(2 * PI * j / 12), y + h * .93 + w * .55 * math.sin(2 * PI * j / 12)) for j in range(12)], z - .16, z - .13)
    for s in (-1, 1):                                                                                 # the wings, open: a frame, its two painted panels
        x0, x1 = sorted((s * (W + .06), s * (2 * W - .1))); oak.box(x0, x0 + .07, B, T, -.24, -.12).box(x1 - .07, x1, B, T, -.24, -.12)
        for y in (B, (B + T) / 2 - .035, T - .07): oak.box(x0 + .07, x1 - .07, y, y + .07, -.24, -.12)
        wings.box(x0 + .07, x1 - .07, B + .07, (B + T) / 2 - .035, -.2, -.16).box(x0 + .07, x1 - .07, (B + T) / 2 + .035, T - .07, -.2, -.16)
    y = T + .14                                                                                       # the crest: gables and pinnacles
    for x, w, h in ((-.92, .85, 1.0), (0, .95, 1.7), (.92, .85, 1.0)): gilt.gable(x, y, -.42, w, h, .07, .1)
    for x, h in ((-1.4, 1.3), (-.48, 2.2), (.48, 2.2), (1.4, 1.3)): gilt.pinnacle(x, y, -.42, .13, h)
    gilt.pinnacle(0, y + 1.55, -.42, .14, 1.5)
    n = "winged altar "
    write("winged-altar", "Winged altar", "a late Gothic winged altar: the stone mensa on its two steps, the predella, a gilt carved shrine of three saints between two painted wings, a crest of gables and pinnacles",
          {n + "mensa": stone.part(), n + "case": oak.part(), n + "ground": back.part(), n + "gilt": gilt.part(), n + "panels": wings.part(),
           "candles": {"type": "item", "item": "items/tools/candlestick", "at": [[x, 1.36, .25, 0] for x in (-1.2, -.8, .8, 1.2)], "solid": False},
           "priest": {"type": "marker", "role": "spot", "at": [[0, .36, .7, 0]], "data": {"work": 1, "gesture": "bless", "face": 1.5707963, "pose": "stand"}}})


def choir_stall():
    o = M(); w = .72
    o.box(-w / 2, w / 2, 0, .18, -.62, .55)                                                           # the footpace
    o.box(-w / 2, w / 2, .18, 3.1, -.62, -.55)                                                        # the high back
    o.box(-w / 2 + .05, w / 2 - .05, .6, .66, -.55, -.08)                                             # the seat, its misericord under it
    o.rings([[(-.05, .46, -.36), (.05, .46, -.36), (.05, .46, -.26), (-.05, .46, -.26)], [(-.17, .6, -.42), (.17, .6, -.42), (.17, .6, -.12), (-.17, .6, -.12)]])
    for s in (-1, 1):                                                                                 # half of each arm it shares with its neighbour
        a, b = sorted((s * w / 2, s * (w / 2 - .05))); o.box(a, b, .18, 1.12, -.55, -.02); o.box(*sorted((s * w / 2, s * (w / 2 - .09))), 1.12, 1.19, -.55, .02)
        a, b = sorted((s * w / 2, s * (w / 2 - .035))); o.box(a, b, 1.19, 3.1, -.55, -.48)
    o.rings([[(-w / 2, 3.1, -.62), (w / 2, 3.1, -.62), (w / 2, 3.1, -.5), (-w / 2, 3.1, -.5)], [(-w / 2, 3.5, -.62), (w / 2, 3.5, -.62), (w / 2, 3.5, .02), (-w / 2, 3.5, .02)]]).box(-w / 2, w / 2, 3.5, 3.62, -.62, .06)   # the canopy's cove
    o.gable(0, 2.42, -.5, w * .86, .56, .04, .06)
    for x in (-w / 4, w / 4): o.bar((x, 1.3, -.53), (x, 2.4, -.53), .03, .05)
    o.pinnacle(0, 3.62, -.02, .07, .5).gable(0, 3.62, -.02, w * .8, .34, .035, .05)
    d = M(); d.box(-w / 2, w / 2, .18, .98, .42, .48); d.rings([[(-w / 2, .98, .3), (w / 2, .98, .3), (w / 2, .98, .55), (-w / 2, .98, .55)], [(-w / 2, 1.02, .3), (w / 2, 1.02, .3), (w / 2, 1.1, .55), (-w / 2, 1.1, .55)]]); d.gable(0, .5, .5, w * .8, .4, .035, .05)
    write("choir-stall", "Choir stall", "one seat of a choir's stalls, .72 m wide, its desk before it: set side by side they make the row",
          {"choir stall oak": o.part(), "choir stall desk": d.part(), "seat": {"type": "marker", "role": "spot", "at": [[0, .66, -.3, 0]], "data": {"pose": "sit", "face": -1.5707963}}})


def pulpit():
    s, o = M(), M(); q = PI / 8
    s.lathe([(.62, 0), (.62, .16), (.42, .26), (.3, .36), (.28, 1.3), (.36, 1.42), (.5, 1.6), (.9, 1.98), (.98, 2.08)], 8, turn=q)
    s.lathe([(.98, 2.08), (.98, 2.2)], 8, turn=q)
    for k in range(8):                                                                                # the parapet's eight sides, a gate at the back left open
        if k == 5: continue
        a0, a1 = q + 2 * PI * k / 8, q + 2 * PI * (k + 1) / 8; c = lambda r, a: (r * math.cos(a), r * math.sin(a))
        ring = lambda r0, r1, y: [(c(r0, a0)[0], y, c(r0, a0)[1]), (c(r0, a1)[0], y, c(r0, a1)[1]), (c(r1, a1)[0], y, c(r1, a1)[1]), (c(r1, a0)[0], y, c(r1, a0)[1])]
        s.rings([ring(.94, .8, 2.2), ring(.94, .8, 3.12)]).rings([ring(1.02, .76, 3.12), ring(1.02, .76, 3.24)])
        s.lathe([(.07, 2.2), (.05, 2.3), (.05, 2.95), (.08, 3.05), (.08, 3.12)], 6, *c(.96, a0))
        m = (a0 + a1) / 2; x, z = c(.9, m)
        s.lathe([(.12, 2.32), (.1, 2.5), (.09, 2.68), (.12, 2.8), (.045, 2.87), (.065, 2.94), (.02, 3.0)], 7, x, z)
    for i in range(11): s.box(-.42 + .0, .42, 0, .2 * (i + 1), -.9 - .27 * (11 - i), -.9 - .27 * (10 - i))          # its stair behind
    for x in (-.42, .35): s.rings([[(x, 0, -3.87), (x + .07, 0, -3.87), (x + .07, 0, -.92), (x, 0, -.92)], [(x, 1.1, -3.87), (x + .07, 1.1, -3.87), (x + .07, 3.2, -.92), (x, 3.2, -.92)]])
    o.box(-.1, .1, 2.2, 4.75, -.86, -.72)                                                             # the sounding board on its post
    for k in (1, 2): a = q + 2 * PI * k / 8; o.lathe([(.035, 3.24), (.035, 4.75)], 6, .88 * math.cos(a), .88 * math.sin(a))      # and on two slender staves off the parapet
    o.lathe([(1.12, 4.7), (1.2, 4.78), (1.2, 4.98), (1.0, 5.02), (.7, 5.2), (.62, 5.7), (.34, 5.8), (.28, 6.5), (.06, 7.5), (.1, 7.56), (0, 7.7)], 8, turn=q)
    for k in range(8): a = q + 2 * PI * k / 8; o.pinnacle(1.06 * math.cos(a), 4.98, 1.06 * math.sin(a), .09, .8)
    write("pulpit", "Pulpit", "a Gothic pulpit: an octagon of stone with saints in its panels on a flaring foot, a straight stair behind, a sounding board with a spire",
          {"pulpit stone": s.part(), "pulpit sounding board": o.part()})


def font():
    s, o = M(), M(); q = PI / 8
    s.lathe([(1.25, 0), (1.25, .16)], 8, turn=q).lathe([(.95, .16), (.95, .32), (.5, .42), (.38, .52), (.38, .78), (.72, 1.02), (.78, 1.08), (.78, 1.3), (.84, 1.34), (.84, 1.4)], 8, turn=q)
    for k in range(8): a = 2 * PI * k / 8 + PI / 4; s.lathe([(.1, .5), (.07, .62), (.1, .9), (.05, .97)], 6, .52 * math.cos(a), .52 * math.sin(a))
    o.lathe([(.8, 1.4), (.8, 1.5), (.66, 1.56), (.6, 1.95), (.66, 2.0), (.42, 2.1), (.1, 3.2), (.14, 3.26), (.02, 3.45)], 8, turn=q)
    for k in range(8): a = q + 2 * PI * k / 8; o.pinnacle(.66 * math.cos(a), 1.5, .66 * math.sin(a), .07, .95)
    write("font", "Font", "an octagonal baptismal font on its step, under a spired oak cover", {"font stone": s.part(), "font cover": o.part()})


def crown_light():
    b, c = M(), M(); R, n = 1.1, 12
    P = lambda r, k, y: (r * math.cos(2 * PI * k / n), y, r * math.sin(2 * PI * k / n))
    for k in range(n): b.rings([[P(R, k, y), P(R, k + 1, y), P(R - .05, k + 1, y), P(R - .05, k, y)] for y in (0, .3)])
    for k in range(n):
        x, _, z = P(R, k, 0); b.lathe([(.02, .3), (.09, .38), (.09, .41)], 6, x, z); c.lathe([(.03, .41), (.03, .78), (.004, .86)], 6, x, z)
    for k in range(0, n, 3):
        x, _, z = P(R - .025, k, 0); u, v = (.015, 0) if abs(z) > abs(x) else (0, .015); y0, y1 = .3, 2.4
        b.rings([[(x - u - v, y0, z - v - u), (x + u - v, y0, z - u + v), (x + u + v, y0, z + v + u), (x - u + v, y0, z + u - v)], [(-.015, y1, -.015), (.015, y1, -.015), (.015, y1, .015), (-.015, y1, .015)]])
    b.lathe([(.02, 2.3), (.1, 2.38), (.1, 2.46), (.02, 2.54)], 8)
    write("crown-light", "Crown of lights", "a wheel of candles hung on a chain from the vault: its ring at y 0, `drop` up to the vault's own surface",
          {"crown light chain": {"type": "box", "width": .035, "length": .035, "height": "drop - 2.4", "at": [[0, 2.4, 0, 0]]}, "crown light ring": b.part(), "crown light candles": c.part()}, {"drop": 12})


def triumph_cross():
    o, g = M(), M()
    o.box(-.13, .13, .5, 5.0, -.08, .08).box(-1.5, -.13, 3.55, 3.8, -.08, .08).box(.13, 1.5, 3.55, 3.8, -.08, .08)
    for x, y in ((-1.5, 3.675), (1.5, 3.675), (0, 5.0)): g.plate([(x + .24 * math.cos(2 * PI * k / 8 + PI / 8), y + .24 * math.sin(2 * PI * k / 8 + PI / 8)) for k in range(8)], -.1, .1)
    f = M(); f.lathe([(.05, 1.5), (.08, 1.75), (.13, 2.3), (.18, 2.62), (.14, 2.95), (.2, 3.35), (.19, 3.5), (.07, 3.58), (.06, 3.62), (.12, 3.72), (.12, 3.86), (.04, 3.93)], 8, 0, .24)
    for s in (-1, 1): f.rings([[(s * .12, 3.4, .2), (s * .12, 3.52, .2), (s * .12, 3.52, .3), (s * .12, 3.4, .3)], [(s * 1.15, 3.64, .08), (s * 1.15, 3.72, .08), (s * 1.15, 3.72, .16), (s * 1.15, 3.64, .16)]])
    for s in (-1, 1):                                                                                 # Mary and John beside it
        f.lathe([(.3, .5), (.26, .95), (.22, 1.35), (.27, 1.62), (.1, 1.74), (.08, 1.78), (.13, 1.86), (.13, 1.96), (.03, 2.03)], 9, s * 1.15, 0)
    write("triumph-cross", "Triumphal cross", "the great crucifix over the choir's opening, Mary and John beside it, on a beam from pier to pier",
          {"triumph cross beam": {"type": "box", "width": "span", "length": .36, "height": .5, "at": [[0, 0, 0, 0]]}, "triumph cross oak": o.part(), "triumph cross gilt": g.part(), "triumph cross figures": f.part()}, {"span": 12})


# ---- the painted wings: four saints on a gold ground (a part's own face, so each panel holds one)
def panels():
    from paintkit import add_patterns, R
    E = lambda x, y, rx, ry, f: {"shape": "ellipse", "rx": rx, "ry": ry, "at": [x, y], "fill": f}
    def saint(robe, mantle):
        return [{"shape": "circle", "r": .17, "at": [0, .44], "fill": 1}, {"shape": "circle", "r": .15, "at": [0, .44], "fill": 0},
                {"shape": "points", "points": [[-.3, -.62], [.3, -.62], [.23, .1], [.15, .26], [-.15, .26], [-.23, .1]], "fill": mantle},
                {"shape": "points", "points": [[-.13, -.62], [.16, -.62], [.09, .24], [-.07, .24]], "fill": robe},
                *[R(.012, .7, x, -.24, 7) for x in (-.05, .03, .1)], E(0, .43, .085, .11, 6), E(0, .49, .095, .07, 7), R(.07, .08, 0, .31, 6), E(-.1, .02, .05, .035, 6), E(.11, .05, .05, .035, 6), R(.13, .18, .16, .1, mantle), R(.11, .16, .16, .1, 5)]
    pal = ["#c9992f", "#8d6418", "#8f2b26", "#27477a", "#35603f", "#e7dcc0", "#d9ad88", "#3a2517"]
    out = {}
    for n, (a, b) in {"retable saint": (2, 3), "retable saint 2": (3, 2), "retable saint 3": (4, 2)}.items():
        out[n] = {"size": [1.15, 1.4], "palette": pal, "ground": 0, "res": 768, "_about": "a painted wing of a Gothic altar: a saint on a gold ground",
                  "layers": [*[{"shape": "circle", "r": .022, "at": [x * .115 - .5 + (y % 2) * .057, y * .1 - .35], "fill": 1} for x in range(10) for y in range(11)], R(1.15, .14, 0, -.65, 4), *saint(a, b), R(1.15, .03, 0, -.57, 1)]}
    add_patterns("panels", out)


FINISH = [
    {"parts": ["winged altar panels"], "pattern": "panels/retable saint", "align": "part", "_about": "THE CHURCH'S FURNISHING (code/tools/archgen/church.py), its own materials: the painted wings"},
    {"parts": ["winged altar gilt", "triumph cross gilt"], "color": "#b98a35", "accent": "#7e5a1c", "pat": "metal", "_about": "gilt carving"},
    {"parts": ["winged altar case", "choir stall oak", "choir stall desk", "pulpit sounding board", "font cover", "triumph cross beam", "triumph cross oak"], "color": "#5b3d25", "accent": "#3b2616", "pat": "wood", "_about": "dark oak"},
    {"parts": ["winged altar ground"], "color": "#24365e", "accent": "#182544", "pat": "plain", "_about": "the shrine's back, azurite blue behind the gilt figures"},
    {"parts": ["triumph cross figures"], "color": "#c9a88a", "accent": "#8d6a50", "pat": "plain", "_about": "painted limewood"},
    {"parts": ["winged altar mensa", "pulpit stone", "font stone", "statue corbels"], "pattern": "stone/ashlar fine", "palette": "limestone"},
    {"parts": ["crown light ring", "crown light chain"], "color": "#8b6b34", "accent": "#5c4521", "pat": "metal", "_about": "brass"},
    {"parts": ["crown light candles"], "color": "#ece3c8", "accent": "#d8cba6", "pat": "plain"},
]
GLASS = {"stephansdom": "cologne"}     # churches whose finish had only the repeating glass
NO_PIER_SAINTS = {"notre-dame", "reims", "amiens", "chartres", "strasbourg"}
VAULTS = {   # what each church's vaults, ribs and floor are of: its webs plastered, its ribs and shafts cut stone; ESTIMATED tones
    "cologne": (["#cfc3a6", "#c2b597", "#d8cdb2", "#ad9f82"], ["#9c927f", "#8b8170", "#aaa08d", "#756c5d"], ("floors/octagon and dot", ["#c9bfa8", "#7c3f33", "#e0d8c6", "#4b4a47"])),
    "notre-dame": (["#ded3ba", "#d2c6ab", "#e6dcc6", "#beb196"], None, None),
    "regensburg": (["#d9cba4", "#cdbd93", "#e2d6b4", "#b7a67c"], ["#a7a184", "#979175", "#b5af93", "#7f7961"], None),
    "stephansdom": (["#c9b997", "#bbaa87", "#d4c6a6", "#a39270"], ["#9a8f7c", "#8a7f6c", "#a99e8b", "#71675a"], None),
    "ulm": (["#e4dac4", "#d8cdb4", "#ece4d2", "#c3b69a"], ["#b08a68", "#a07b5a", "#bd9977", "#8a6848"], ("floors/flagstones", "sandstone")),
}


def rules_of(name, parts):
    webs, ribs, floor = VAULTS[name]; hall = name == "ulm"          # (Ulm's nave is a component's, the others the `basilica` part's: their parts' names)
    out = [{"parts": ["nave vault", "aisle vaults", "choir vault"] if hall else ["high vault", "aisle vault"], "pattern": "stone/plaster", "palette": webs, "_about": "the vaults' webs, plastered"}, *close.rules(parts),
           *([{"parts": ["wall tower roofs"], "pattern": "roofs/coppi", "palette": "coppi-terracotta"}] if "wall tower roofs" in parts else [])]
    if ribs: out.append({"parts": ["aisle ribs", "nave ribs", "choir ribs", "aisle columns"] if hall else ["high ribs", "aisle ribs", "capitals"], "pattern": "stone/ashlar fine", "palette": ribs, "_about": "ribs and capitals, cut stone"})
    if name in GLASS:      # its windows by the opening (as Ulm's): a rose, the tracery's lights, saints and stories by turns
        G = lambda op, pat, pal, **kw: {"parts": "kind:glass", "opening": op, "map": "opening", "pattern": "glass/" + pat, "palette": pal, **kw}
        out += [G("round", "rose chartres", GLASS[name]), G("head", "tracery white", "grisaille")]
        out += [G("tall", pat, GLASS[name], nth=[4, k], turn=90) for k, pat in enumerate(("saint bishop", "medallion story", "saint virgin", "medallion story"))]
        out += [G("short", "medallion annunciation", GLASS[name])]
    if floor: out.append({"surface": "floor", "side": "in", "pattern": floor[0], "palette": floor[1]})
    return out


def finish(name):
    """the church's finish with FINISH and its own vaults before what it had: `_church` counts them, so that run again it
    replaces what it put"""
    rel = f"assets/finishes/{name}.json"; d = json.load(open(os.path.join(ROOT, rel)))
    parts = json.load(open(os.path.join(ROOT, f"assets/architecture/{name}.json")))["parts"]
    base = [r if name not in NO_PIER_SAINTS or "statue corbels" not in r["parts"] else {**r, "parts": [p for p in r["parts"] if p != "statue corbels"]} for r in FINISH]   # (its piers carry no saints)
    new = [*base, *rules_of(name, parts)]; d["rules"] = [*new, *d["rules"][d.get("_church", 0):]]; d["_church"] = len(new)
    write_json(rel, d)


def dress(name, rules):
    """any building's own inside rules before the finish it had (`_inside` counts them: run again, it replaces them)"""
    rel = f"assets/finishes/{name}.json"; d = json.load(open(os.path.join(ROOT, rel)))
    d["rules"] = [*rules, *d["rules"][d.get("_inside", 0):]]; d["_inside"] = len(rules); write_json(rel, d)


def annulus(m, r0, r1, y0, y1, n=24, x=0, z=0):
    """a flat ring of `n` closed blocks, from r0 to r1"""
    P = lambda r, k, y: (x + r * math.cos(2 * PI * k / n), y, z + r * math.sin(2 * PI * k / n))
    for k in range(n): m.rings([[P(r1, k, y), P(r1, k + 1, y), P(r0, k + 1, y), P(r0, k, y)] for y in (y0, y1)])
    return m


def furnish(add, comp, *, naveW, zAltar, stalls=None, pulpit=None, font=None, lights=None, cross=None, side=(), saints=None):
    """sets the pieces out, numbers in metres. zAltar: the high altar's place; stalls (z0, z1, x): a row either side, x the
    backs' distance from the axis; pulpit (x, z, yaw); font (x, z); lights (zs, y, vault): pairs of crowns, their
    height, the vault's crown; cross (z, y, span): the beam's foot; side: altars of the aisles (x, z, yaw); saints
    (points (x, y, z, face)): figures on corbels"""
    from statuary import row
    U = "furniture/"
    add("high altar", comp(U + "winged-altar", {}, [[0, 0, zAltar, 0]], _about="the high altar, a winged retable on its steps"))
    if side: add("side altars", comp(U + "winged-altar", {}, [[round(x, 3), 0, round(z, 3), round(a, 6)] for x, z, a in side], _about="the altars at the aisles' ends"))
    if stalls:
        z0, z1, x = stalls; n = int((z1 - z0) / .72); zs = [round((z0 + z1) / 2 + (k - (n - 1) / 2) * .72, 3) for k in range(n)]
        add("choir stalls", comp(U + "choir-stall", {}, [[round(s * (x - .62), 3), 0, z, round(-s * PI / 2, 6)] for s in (-1, 1) for z in zs], _about="the canons' stalls, facing each other across the choir"))
    if pulpit: add("pulpit", comp(U + "pulpit", {}, [[pulpit[0], 0, pulpit[1], pulpit[2]]], _about="the pulpit by its pier"))
    if font: add("font", comp(U + "font", {}, [[font[0], 0, font[1], 0]], _about="the font toward the west end"))
    if lights:
        zs, y, top = lights; add("crown lights", comp(U + "crown-light", {"drop": round(top - y, 3)}, [[round(s * naveW * .27, 3), y, round(z, 3), 0] for z in zs for s in (-1, 1)], _about="crowns of candles hung from the nave's vault, a pair to a bay, the view down the axis to the cross left free"))
    if cross: add("triumph cross", comp(U + "triumph-cross", {"span": cross[2]}, [[0, cross[1], cross[0], 0]], _about="the triumphal cross on its beam across the choir's opening"))
    if saints:
        add("statue corbels", {"type": "prism", "plan": {"rect": [.7, .7]}, "height": .3, "at": [[round(x, 3), round(y - .3, 3), round(z, 3), 0] for x, y, z, _ in saints], "_about": "the corbels the piers' saints stand on"})
        for i, (x, y, z, f) in enumerate(saints):
            for k, v in row(f"pier saint {i + 1}", [(x, y, z)], kind="woman" if i % 3 == 1 else "man", style="gothic", stone="limestone", scale=1.15, face=f, seed=40 + i).items(): add(k, v)


if __name__ == "__main__":
    for f in (winged_altar, choir_stall, pulpit, font, crown_light, triumph_cross, panels): f()
    index_add(*[("Furniture", f"architecture/furniture/{n}") for n in ("winged-altar", "choir-stall", "pulpit", "font", "crown-light", "triumph-cross")])
