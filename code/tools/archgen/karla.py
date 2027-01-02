#!/usr/bin/env python3
"""THE GREAT CHAITYA AT KARLA (Western Ghats, about AD 50-70, with a front of AD 120): a Buddhist hall cut into the living rock: assets/architecture/karla-cave.json.

MEASURED (Fergusson and Burgess; the figures everyone repeats): 37.9 m deep, 13.9 m wide, 14 m high; fifteen pillars a side and seven behind the stupa; a veranda some 15.8 m by 4.6.
WELL KNOWN: the pillars' water-pot bases, eight-sided shafts, bell capitals and kneeling elephants with their riders, the plain eight-sided ones behind the stupa; the teak ribs of the vault,
two thousand years old; the wooden umbrella over the stupa; the great horseshoe window with its wooden screen; three doors under a gallery; the couples beside the doors, the elephants
carrying the veranda's ends; the screen of two eight-sided pillars in front, and the pillar of four lions at the left. ESTIMATED: every height but the vault's, the figures' sizes, the cliff's
line and the hill's shape. NOT BUILT: the Ekvira temple that stands before the cave today, the monks' cells in the cliff beside it, the inscriptions.

+z out of the cliff (true west), the hall running back along -z, y 0 its floor.
    python3 code/tools/archgen/karla.py
"""
import math, random
from dravida import elephant
from kit import FLAT, horseshoe, op, r4
from meshkit import Mesh
from monument import Site, box

PI = math.pi
S = Site("karla-cave", "Karla Caves, the Great Chaitya"); A = S.D.add
L, HW, NV, AP = 37.9, 6.93, 4.42, 6.93              # the hall's depth, half width, the pillars' line, the apse's radius
ZC, CEIL, LINT, SPR, CROWN = AP - L, 6.5, 5.7, 8.6, 14.0  # the apse's middle; the aisles' ceiling, the beam on the pillars, the vault's foot and crown
VW, VD, VH, ZF = 7.9, 4.6, 13.2, 7.6                 # the veranda's half width, depth, height; the cliff's face
P = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]


class Skin:
    """faces seen from one side only, as the inside of a rock is"""
    def __init__(self): self.V, self.F, self.ix = [], [], {}
    def v(self, p):
        k = tuple(r4(c) for c in p)
        if k not in self.ix: self.ix[k] = len(self.V) // 3; self.V += k
        return self.ix[k]
    def tri(self, a, b, c, to=None):
        """a triangle that looks toward the point `to`"""
        if to:
            n = [(b[(i + 1) % 3] - a[(i + 1) % 3]) * (c[(i + 2) % 3] - a[(i + 2) % 3]) - (b[(i + 2) % 3] - a[(i + 2) % 3]) * (c[(i + 1) % 3] - a[(i + 1) % 3]) for i in range(3)]
            if sum(n[i] * (to[i] - (a[i] + b[i] + c[i]) / 3) for i in range(3)) < 0: b, c = c, b
        i = [self.v(p) for p in (a, b, c)]
        if len(set(i)) == 3: self.F += i
    def quad(self, a, b, c, d, to=None): self.tri(a, b, c, to); self.tri(a, c, d, to)
    def part(self, **kw): return {"type": "mesh", "verts": self.V, "faces": self.F, **kw}


# ------------------------------------------------------------------------------------------------ the hall: one section carried down a side, round the apse and back
vault = lambda r: [(r * math.cos(t), SPR + (CROWN - SPR) * math.sin(t)) for t in (PI / 2 * k / 12 for k in range(13))]
RV = NV - .28                                       # the vault's half width
stations = [((0, r4(-L0)), (1, 0)) for L0 in [0, *[2.2 + (-ZC - 2.2) * k / 14 for k in range(15)]]]
stations += [((0, ZC), (math.cos(PI * k / 16), -math.sin(PI * k / 16))) for k in range(1, 16)] + [((0, z[0][1]), (-1, 0)) for z in stations[::-1]]
at = lambda s, r, y: (s[0][0] + s[1][0] * r, y, s[0][1] + s[1][1] * r)
def carry(prof, look):
    """a strip through (out, height) along the hall, seen from (out, height) `look`"""
    M = Skin()
    for a, b in zip(stations, stations[1:]):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            q = at(a, *look), at(b, *look); M.quad(at(a, r0, y0), at(b, r0, y0), at(b, r1, y1), at(a, r1, y1), tuple((u + v) / 2 for u, v in zip(*q)))
    return M
A("aisle walls", carry([(HW, 0), (HW, CEIL)], (NV + .8, 3)).part(), about="THE HALL, cut from the top down out of the basalt and never built at all: a nave and two aisles, round the stupa at its end, 38 m into the hill")
A("aisle ceiling", carry([(HW, CEIL), (NV + .36, CEIL)], (NV + 1, 3)).part())
A("beam", carry([(NV + .36, CEIL), (NV + .36, LINT), (NV - .36, LINT)], (NV + 1, 3)).part())
A("upper wall", carry([(NV - .36, LINT), (NV - .36, SPR - .3), (RV, SPR - .3), (RV, SPR)], (1, SPR)).part(), about="the plain wall over the pillars")
A("vault", carry(vault(RV), (0, SPR)).part())
fl = Skin()
for a, b in zip(stations, stations[1:]): fl.quad(at(a, 0, 0), at(b, 0, 0), at(b, HW, 0), at(a, HW, 0), (0, 50, -15))
A("hall floor", fl.part(walked=True))

# the teak ribs: curved beams, and battens over them
rib = vault(RV - .1); Z0, N = -.9, 34
paths = [[at(s, r, y) for r, y in rib] + [at((s[0], (-s[1][0], -s[1][1])), r, y) for r, y in rib[::-1][1:]] for s in [((0, Z0 + (ZC - Z0) * k / N), (1, 0)) for k in range(N + 1)]]
paths += [[at(((0, ZC), (math.cos(t), -math.sin(t))), r, y) for r, y in rib] for t in (PI * k / 14 for k in range(1, 14))]
A("vault ribs", {"type": "bars", "w": .13, "h": .3, "kind": "wood", "paths": [[[r4(c) for c in p] for p in q] for q in paths]}, about="THE RIBS, of teak, fitted in when the hall was new: the cave copies the wooden halls that stood in the open, down to the curved beams it had no need of")
A("vault battens", {"type": "bars", "w": .07, "h": .07, "kind": "wood", "paths": [[[r4(c) for c in at(s, r, y)] for s in stations[1:-1]] for r, y in vault(RV - .04)[1:12:2]]})

# ------------------------------------------------------------------------------------------------ the pillars
step = (-ZC - 3.1) / 14
places = [(s * NV, -3.1 - step * k, 0 if s > 0 else PI) for k in range(15) for s in (1, -1)]
eight = lambda M, prof: M.lathe(prof, 8, turn=PI / 8)
M = Mesh()
for w, y0, y1 in ((1.42, 0, .14), (1.24, .14, .28), (1.06, .28, .4)): M.box(0, 0, w, w, y0, y1)
M.lathe([(.38, .4), (.5, .55), (.53, .72), (.47, .9), (.34, 1.02), (.37, 1.1)], 16); eight(M, [(.34, 1.1), (.325, 3.65)])
M.lathe([(.35, 3.62), (.46, 3.72), (.5, 3.95), (.44, 4.12), (.3, 4.22)], 16); M.box(0, 0, .74, .74, 4.2, 4.34)
for w, y0, y1 in ((.66, 4.34, 4.42), (.8, 4.42, 4.5), (.96, 4.5, 4.58), (1.12, 4.58, 4.7)): M.box(0, 0, w, w, y0, y1)
A("pillars", M.part(at=[P(x, 0, z) for x, z, _ in places]), about="THE PILLARS, thirty with their feet in water pots and bells for capitals, set close like the posts of a wooden hall")
BK = Mesh().box(0, 0, .5, .9, 4.68, LINT + .05)
A("capital blocks", BK.part(at=[P(x, 0, z) for x, z, _ in places]))


def riders():
    """two elephants kneeling back to back along z and a couple on each, carved in the round: one side of a capital, seen from +x"""
    M = Mesh()
    for s in (-1, 1):
        R = lambda c, a, b, y, x=.3, n=8: [(x + a * math.cos(2 * PI * k / n), y + b * math.sin(2 * PI * k / n), c * s) for k in range(n)]
        M.rings([R(.02, .1, .14, 4.9), R(.12, .2, .2, 4.9), R(.3, .2, .19, 4.92), R(.4, .15, .17, 4.97), R(.5, .15, .18, 5.03), R(.6, .11, .13, 5.0), R(.64, .03, .04, 4.97)])                        # body, head
        M.rings([[(.3 + .05 * (1 - .5 * t) * math.cos(a), 4.96 - .26 * t, (.6 + .05 * math.sin(3 * t)) * s + .05 * (1 - .5 * t) * math.sin(a)) for a in (2 * PI * k / 6 for k in range(6))] for t in (0, .35, .7, 1)])   # trunk
        for q in (-1, 1): M.box(.3 + q * .15, .46 * s, .035, .17, 4.9, 5.12)                                                                                                                        # ears
        for z, h in ((.17, .44), (.36, .4)):                                                                                                                                                       # a man and a woman
            M.lathe([(.1, 5.04), (.085, 5.14), (.1, 5.28), (.04, 5.33)], 7, x=.3, z=z * s).lathe([(.01, 5.32), (.066, 5.38), (.07, 5.45), (.03, 5.52)], 7, x=.3, z=z * s)
            for q in (-1, 1): M.box(.33 + .06 * q, z * s + .02, .07, .06, 4.9, 5.1)
    return M
A("capital riders", riders().part(at=[P(x, 0, z, a) for x, z, _ in places for a in (0, PI)]), about="elephants kneeling on the capitals with men and women on their backs, toward the nave and toward the aisle")
plain = [(NV * math.cos(PI * k / 8), ZC - NV * math.sin(PI * k / 8)) for k in range(1, 8)]
A("apse pillars", eight(Mesh(), [(.37, 0), (.36, LINT + .05)]).part(at=[P(x, 0, z) for x, z in plain]), about="seven plain eight-sided pillars behind the stupa")

# ------------------------------------------------------------------------------------------------ the stupa
ZS = ZC + .3
M = Mesh().lathe([(2.25, 0), (2.25, .25), (2.1, .3), (2.1, 1.75), (2.22, 1.8), (2.22, 2.25), (1.9, 2.25), (1.9, 3.3), (2.02, 3.35), (2.02, 3.8), (1.72, 3.8), (1.9, 4.3), (1.88, 4.9), (1.62, 5.5), (1.15, 5.98), (.6, 6.2)], 32, z=ZS)
M.box(0, ZS, .95, .95, 6.1, 6.9)
for k in range(6): M.box(0, ZS, .95 + .2 * k, .95 + .2 * k, 6.9 + .14 * k, 7.04 + .14 * k)
A("stupa", M.part(), about="THE STUPA, what the hall was made for: a drum, a dome, a little railed box on top; the faithful walked round it with their right hand toward it")
rl = Mesh()
for y in (1.8, 3.35):
    r = 2.24 if y < 2 else 2.04; n = 40 if y < 2 else 36
    for k in range(n): t = 2 * PI * k / n; rl.rings([[(c * r * math.sin(t) + u * math.cos(t), v, ZS + c * r * math.cos(t) - u * math.sin(t)) for u, v in ((-.05, y + .02), (.05, y + .02), (.05, y + .43), (-.05, y + .43))] for c in (.97, 1.025)])
    for h in (.1, .22, .34): rl.rings([[(q * math.sin(2 * PI * k / 32), v, ZS + q * math.cos(2 * PI * k / 32)) for k in range(32)] for q, v in ((r, y + h - .035), (r + .03, y + h), (r, y + h + .035))], caps=False)
A("stupa railings", rl.part(), about="the railings carved round it, as round the great stupas in the open")
A("umbrella", Mesh().lathe([(.07, 7.7), (.06, 9.3), (.1, 9.35)], 8, z=ZS).lathe([(1.3, 9.3), (1.32, 9.42), (.9, 9.6), (.1, 9.72)], 24, z=ZS).part(), about="its wooden umbrella, carved with a lotus, as old as the hall")

# ------------------------------------------------------------------------------------------------ the front: the doors, the gallery, the great window
T = 1.3
door = lambda at_, w, h: op(at_, w, 0, h, FLAT, glass=False)
A("inner front", {"type": "wall", "width": 2 * VW, "height": VH + 1.0, "thickness": T, "tiers": [{"h": 5.2, "openings": [door(-5.5, 1.5, 2.9), door(0, 2.5, 3.4), door(5.5, 1.5, 2.9)]}, {"openings": [{"at": 0, "width": 6.6, "sill": 0, "springing": 2.3, "head": horseshoe(.34), "glass": False}]}], "glass": False,
                   "at": [P(0, 0, T)]}, about="THE FRONT: three doors, once one for the monks and two for the people, and over them the GREAT WINDOW, a horseshoe like the gable of a wooden hall, the only light there is; in the evening it falls straight on the stupa")
def hoop(w, c, over, d0, d1, t0, t1, n=28):
    """a horseshoe arch's moulding round a window w wide, its springing at c: its width from d0 to d1, its face from t0 to t1; the tip drawn up to a leaf"""
    a = w / 2; cy, R_ = c + a * over, math.hypot(a, a * over); t = math.asin(over * a / R_); out = []
    for d, z in ((d0, t0), (d1, t0), (d1, t1), (d0, t1)): out.append([((R_ + d) * math.cos(-t + (PI + 2 * t) * k / n), cy + (R_ + d) * math.sin(-t + (PI + 2 * t) * k / n) + (max(0, 1 - abs(k - n / 2) / 3) * .55 if d > 1e-6 and d == d1 else 0), z) for k in range(n + 1)])
    M = Mesh(); M.rings([[r[k] for r in out] for k in range(n + 1)]); return M
A("window arch", hoop(6.6, 7.5, .34, -.02, .55, T - .2, T + .5).part(), about="its moulding, a leaf at the tip")
A("window arch ribs", {"type": "bars", "w": .16, "h": .16, "kind": "wood", "paths": [[[r4(c) for c in q] for q in (lambda a, cy, R_: [(R_ * math.cos(t), cy + R_ * math.sin(t), z) for t in (PI * k / 24 for k in range(25))])(3.3, 7.5 + 3.3 * .34, 3.3 * 1.056 - .25 * i - .1)] for i, z in enumerate((T - .3, T - .75))]})
sc = []
for r in [.55 * k for k in range(1, 7)]: sc.append([(r * math.cos(t), 7.0 + r * math.sin(t), .5) for t in (PI * k / 20 for k in range(21))])
sc += [[(.45 * math.cos(PI * k / 10), 7.0 + .45 * math.sin(PI * k / 10), .5), (3.3 * math.cos(PI * k / 10), 7.0 + 3.3 * math.sin(PI * k / 10), .5)] for k in range(0, 11)]
A("window screen", {"type": "bars", "w": .07, "h": .1, "kind": "wood", "paths": [[[r4(c) for c in p] for p in q] for q in sc]}, about="the wooden sun screen in it, a fan of laths")
A("window screen sill", box(6.9, .3, 1.75, [P(0, 5.25, .5)]))
A("gallery", box(6.6, 1.7, .26, [P(0, 4.9, -.85)], flatRoof=True), about="the musicians' gallery over the middle door")
A("gallery posts", eight(Mesh(), [(.2, 0), (.2, 4.92)]).part(at=[P(x, 0, -1.45) for x in (-3.0, -1.75, 1.75, 3.0)]))

# the couples by the doors, and the reliefs over them
def donor(x, lady, k=1.9):
    """one of a couple in high relief, k tall, standing on y 0 before the plane z 0: turban or piled hair, heavy belt, the near arm round the other"""
    M = Mesh(); s = -1 if lady else 1; el = lambda y, a, b, dx=0, z=.14, n=10: [((x + (dx + a * math.cos(2 * PI * j / n))) * 1, y * k, (z + b * math.sin(2 * PI * j / n))) for j in range(n)]
    hip, sh = (.19, .2) if lady else (.16, .25)
    for q in (-1, 1): M.rings([el(y, a, a * 1.05, q * d) for y, a, d in ((0, .05, .1), (.02, .075, .1), (.06, .05, .1), (.18, .075, .1), (.27, .06, .095), (.4, .1, .09), (.5, .11, .08))]); M.box(x + q * .1, .2, .11, .24, 0, .05)
    M.rings([el(y, a, b) for y, a, b in ((.47, hip * .95, .14), (.53, hip, .15), (.6, .125 if lady else .15, .11), (.7, .17, .14 + .03 * lady), (.78, sh, .12), (.82, sh * .8, .09), (.845, .06, .06), (.87, .055, .06))])
    M.rings([el(y, a, b) for y, a, b in ((.53, hip + .03, .18), (.56, hip + .03, .18))])
    M.rings([el(y, a, b) for y, a, b in ((.86, .05, .06), (.885, .085, .1), (.93, .09, .11), (.965, .08, .1))]); M.rings([el(y, a, b) for y, a, b in ((.945, .1, .12), (.975, .15, .14), (1.02, .12, .11), (1.04, .04, .04))])
    def limb(pts, r): M.rings([[(x + px + r * math.cos(2 * PI * j / 6), py * k + r * .5 * math.sin(2 * PI * j / 6), pz + r * math.sin(2 * PI * j / 6)) for j in range(6)] for px, py, pz in pts])
    limb([(s * -(sh - .02), .8, .14), (s * -(sh + .07), .66, .16), (s * -(sh + .02), .54, .22)], .05); limb([(s * (sh - .03), .8, .14), (s * (sh + .08), .76, .15), (s * (sh + .2), .8, .17)], .05)
    return M
F = Mesh()
for x in (-3.85, -2.3, 2.3, 3.85):
    for d, lady in ((-.33, 0), (.33, 1)): m = donor(x + d, lady, 1.8 if lady else 1.9); F.put([(a, b + .74, c + T - .03) for a, b, c in m.V], m.F)
A("couples", F.part(), about="THE COUPLES (mithuna) beside the doors, men and women hand on shoulder: the givers, or good luck, or both")
A("couples' ledges", box(1.5, .75, .75, [P(x, 0, T + .3) for x in (-3.85, -2.3, 2.3, 3.85)]))


def relief(M, w, y, out=.0, n=5, h=1.5, rail=True):
    """a storey of carved front w wide on the face z 0: a railing, little horseshoe gables over it"""
    if rail:
        for k in range(round(w / .3)): M.box(-w / 2 + .3 * (k + .5), .05 + out, .11, .14, y, y + .5)
        for d in (0, .2, .42): M.box(0, .06 + out, w, .17, y + d, y + d + .08)
    b = w / n
    for k in range(n):
        x = -w / 2 + b * (k + .5); a = b * .34; cy = y + .62 + a * .35; R_ = a * 1.06
        arc = [(x + (R_ + d) * math.cos(t), cy + (R_ + d) * math.sin(t)) for d in (0,) for t in (PI * (j / 12 * 1.2 - .1) for j in range(13))]; arc2 = [(x + (R_ + .13) * math.cos(t), cy + (R_ + .13) * math.sin(t)) for t in (PI * (j / 12 * 1.2 - .1) for j in range(13))]
        M.rings([[(u, v, 0), (p, q, 0), (p, q, .2 + out), (u, v, .2 + out)] for (u, v), (p, q) in zip(arc, arc2)])
        M.box(x, .05 + out, b * .98, .16, y + h - .16, y + h)
    return M


F = Mesh()
for k, y in enumerate((8.4, 9.9, 11.4)):
    for s in (-1, 1): relief(m := Mesh(), 3.1, y, n=3); F.put([(vx + s * 6.3, vy, vz + T) for vx, vy, vz in m.V], m.F)
relief(m := Mesh(), 15.4, 3.62, n=13, h=1.45); F.put([(x, y, z + T) for x, y, z in m.V], m.F)
A("front reliefs", F.part(), about="railings and little gables in rows, a whole town of wooden balconies turned to stone")
E_ = Mesh()
for s in (-1, 1):
    for y in (3.4, 5.1, 6.8, 8.5, 10.2): relief(m := Mesh(), 4.5, y, n=3, h=1.6); E_.put([(s * (VW - z), y_, T + VD / 2 + s * x) for x, y_, z in m.V], m.F)
A("side reliefs", E_.part())
ZO = T + VD
V_ = Skin(); c = (0, 6, T + VD / 2)
for s in (-1, 1): V_.quad((s * VW, 0, T - .01), (s * VW, 0, ZF), (s * VW, VH, ZF), (s * VW, VH, T - .01), c)
V_.quad((-VW, VH, T - .01), (VW, VH, T - .01), (VW, VH, ZF), (-VW, VH, ZF), c)
A("veranda", V_.part(), about="the veranda")
A("elephants' ledge", box(1.3, VD, .58, [P(s * (VW - .6), 0, T + VD / 2) for s in (-1, 1)]))
elephant(A, "veranda elephants", [P(s * (VW - .55), .55, T + VD / 2 + d, PI if s > 0 else 0) for s in (-1, 1) for d in (-1.45, 0, 1.45)], 2.0, half=True, about="ELEPHANTS at the veranda's ends, three a side, bearing all the storeys over them")
A("elephants' beam", box(1.05, VD, .55, [P(s * (VW - .5), 2.85, T + VD / 2) for s in (-1, 1)]))

# ------------------------------------------------------------------------------------------------ the veranda's rock and the screen before it
fl = Skin(); fl.quad((-VW, 0, 0), (VW, 0, 0), (VW, 0, ZF + .6), (-VW, 0, ZF + .6), (0, 50, 0)); A("veranda floor", fl.part(walked=True))
A("screen pillars", eight(Mesh().box(0, 0, 1.3, 1.3, 0, .3), [(.52, .3), (.5, 6.6)]).box(0, 0, 1.15, 1.15, 6.6, 7.0).part(at=[P(s * 2.35, 0, ZO + .65) for s in (-1, 1)]), about="THE SCREEN before the veranda, much broken: two eight-sided pillars without capitals")
A("screen piers", box(1.5, 1.3, 7.0, [P(s * (VW - .73), 0, ZO + .65) for s in (-1, 1)]))
A("screen beam", box(2 * VW - .02, 1.3, 1.5, [P(0, 7.0, ZO + .65)]))
A("screen attic posts", box(.5, .9, 2.5, [P(x, 8.5, ZO + .65) for x in (-4.8, -1.6, 1.6, 4.8)]), about="an open storey of four posts over them, where the wooden front was fastened")
A("screen head", box(2 * VW - .02, 1.3, VH - 11.0 + .02, [P(0, 11.0, ZO + .65)]))

# ------------------------------------------------------------------------------------------------ the pillar of the lions
LX, LZ = -6.6, ZF + 3.6
M = Mesh().box(0, 0, 2.6, 2.6, 0, .35).box(0, 0, 2.2, 2.2, .35, .7); M.lathe([(.66, .7), (.6, 1.1), (.52, 8.9)], 16); M.lathe([(.5, 8.9), (.8, 9.1), (.86, 9.5), (.7, 9.85), (.45, 9.95)], 16).box(0, 0, 1.0, 1.0, 9.9, 10.1)
for k in range(4): M.box(0, 0, 1.0 + .2 * k, 1.0 + .2 * k, 10.1 + .12 * k, 10.22 + .12 * k)
A("lion pillar", M.part(at=[P(LX, 0, LZ)]), about="THE LION PILLAR at the left of the way in, gift of a chieftain; on its capital four lions sit back to back")
def lion():
    M = Mesh(); R = lambda x, y, a, b, n=9: [(x, y + b * math.sin(2 * PI * k / n), a * math.cos(2 * PI * k / n)) for k in range(n)]
    up = lambda y, x, a, b, n=9: [(x + a * math.cos(2 * PI * k / n), y, b * math.sin(2 * PI * k / n)) for k in range(n)]
    M.rings([up(0, .28, .3, .3), up(.3, .3, .3, .28), up(.65, .42, .24, .25), up(.95, .52, .26, .28), up(1.15, .56, .25, .27), up(1.32, .55, .14, .16)])                     # haunch, chest, mane, head
    M.rings([R(.66, 1.05, .16, .15), R(.86, 1.02, .11, .1), R(.92, 1.01, .07, .06)])
    for s in (-1, 1): M.lathe([(.085, 0), (.08, .7)], 7, x=.68, z=s * .15).box(.76, s * .15, .26, .16, 0, .1)
    return M
A("lions", lion().part(at=[P(LX, 10.58, LZ, PI / 4 + k * PI / 2) for k in range(4)]))

# ------------------------------------------------------------------------------------------------ the cliff and the hill
sm = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, t)))
ROW = [(-62, -46), (-54, -18), (-42, -2), (-28, 4.5), (-16, 7.0), (-VW, ZF), (VW, ZF), (16, 7.2), (28, 5.5), (42, -1), (54, -17), (62, -46)]
H_ = lambda x, z: 25.5 * sm((62.5 - abs(x)) / 38) * sm((z + 84) / 34) * (1 + .05 * math.sin(x * .17) + .04 * math.sin(z * .23 + 1))
R = random.Random(120); rim = []
for a, b in zip(ROW, ROW[1:]):
    n = 1 if a[0] == -VW else max(2, round(math.dist(a, b) / 1.9)); rim += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
rim.append(ROW[-1]); J = 15; bed = [R.uniform(-.6, .6) for _ in range(J + 1)]
def rock(i, j):
    """a point of the cliff: its foot on the line, standing back as it rises, its beds of lava in ledges"""
    x, z = rim[i]; h = max(.05, H_(x, z - 3)); y = h * j / J; near = abs(x) <= VW + .1
    a, b = rim[max(0, i - 1)], rim[min(len(rim) - 1, i + 1)]; l = math.dist(a, b); nx, nz = (b[1] - a[1]) / l, -(b[0] - a[0]) / l                                            # (into the hill)
    d = (.16 * y + (bed[j] * .9 + .5 * math.sin(i * 1.7 + j * 2.3) + R.uniform(-.35, .35)) * sm(j / 2)) * (1 if not near else 0)
    return (x + nx * d, y, z + nz * d)
G = [[rock(i, j) for j in range(J + 1)] for i in range(len(rim))]; C, TOP_ = Skin(), Skin()
m = next(i for i, p in enumerate(rim) if p[0] >= -VW - 1e-6)
for i in range(len(rim) - 1):
    if i == m: continue
    for j in range(J):
        out = (rim[i][0] * 1.5, 60, 90) if abs(rim[i][0]) < 45 else (rim[i][0] * 4, 30, 40); C.tri(G[i][j], G[i + 1][j], G[i + 1][j + 1], out); C.tri(G[i][j], G[i + 1][j + 1], G[i][j + 1], out)
# the face over the veranda's mouth, between the two edges
a, b = G[m], G[m + 1]; ya = [p[1] for p in a]; j0 = next(j for j, y in enumerate(ya) if y > VH); out = (0, 30, 90)
low = [(-VW + 2 * VW * k / 8, VH, ZF) for k in range(9)]; rows = [low] + [[(-VW + 2 * VW * k / 8, a[j][1] + (b[j][1] - a[j][1]) * k / 8, ZF + (R.uniform(-.5, .3) if 0 < k < 8 else 0)) for k in range(9)] for j in range(j0, J + 1)]
for p, q in zip(rows, rows[1:]):
    for k in range(8): C.tri(p[k], p[k + 1], q[k + 1], out); C.tri(p[k], q[k + 1], q[k], out)
A("cliff", C.part(), about="the cliff, basalt in its beds, one flow of lava on another")
edge = [*[g[J] for g in G[:m + 1]], *rows[-1][1:-1], *[g[J] for g in G[m + 1:]]]; NB = 16
def over(p, t):
    """the hill from the cliff's brow back to the plain"""
    x, z = p[0] * (1 + .06 * t), p[2] + (-88 - p[2]) * t; y = H_(x, z); return (x, p[1] if t == 0 else p[1] * (1 - sm(t * 6)) + (y + .25 * math.sin(x * .9) * math.sin(z * .8)) * sm(t * 6) if t < .99 else 0, z)
for p, q in zip(edge, edge[1:]):
    for k in range(NB): t0, t1 = (k / NB) ** 1.1, ((k + 1) / NB) ** 1.1; TOP_.quad(over(p, t0), over(q, t0), over(q, t1), over(p, t1), (p[0], 400, -30))
A("hill", TOP_.part(), about="the hill it is cut into")
fl = Skin(); court = [(-VW, ZF), (-16, 7.0), (-20, 9), (-20, 22), (20, 22), (20, 9), (16, 7.2), (VW, ZF)]
for k in range(1, len(court) - 1): fl.tri(*[(x, .02, z) for x, z in (court[0], court[k], court[k + 1])], (0, 50, 15))
A("court", fl.part(walked=True), about="the levelled ground before it")

BAS = ["#6e675f", "#5c564f", "#80786f", "#4a453f"]; LIGHT = ["#a2978a", "#918678", "#b1a698", "#7a7064"]; TEAK = ["#6a4b32", "#573c27", "#7d5b3e", "#412c1c"]
wood = [n for n in S.D.parts if "ribs" in n or n in ("vault battens", "window screen", "umbrella", "gallery", "gallery posts")]
S.write("THE GREAT CHAITYA AT KARLA, in the Western Ghats between Bombay and Poona, cut in the first century AD: the largest and finest of India's rock-cut halls. Nothing of it was built; it was carved down out of the basalt as a copy of the wooden halls of its day, 38 m deep and 14 m high, with pillars it does not need to stand and teak ribs that hold up nothing. "
        "At its end, in the light of one great horseshoe window, stands the stupa round which the monks and pilgrims walked. Merchants, Greeks among them, paid for the pillars and had their names cut on them. Before it stand a broken screen and a pillar with four lions. The heights, the small figures and the lie of the hill are estimated. (code/tools/archgen/karla.py)",
        [{"parts": ["hill"], "pattern": "materials/grass", "palette": ["#7d7a45", "#6c6b3b", "#8f8a55", "#5b5a33"], "scale": 3}, {"parts": ["cliff"], "pattern": "stone/rock face", "palette": BAS, "scale": 3}, {"parts": wood, "pattern": "timber/wood", "palette": TEAK},
         {"parts": ["hall floor", "veranda floor"], "pattern": "stone/sand", "palette": LIGHT}, {"parts": ["court"], "pattern": "stone/sand", "palette": ["#9a8768", "#877558", "#ab9878", "#6f6049"]}, {"pattern": "stone/sand", "palette": LIGHT}],
        {"color": "#8d8377", "accent": "#655d53", "pat": "ashlar"}, era="50-today", region="India (Maharashtra)", facts={"the hall": {"value": 37.9, "src": "Fergusson and Burgess, its depth"}}, signature=["stupa", "pillars", "vault ribs", "window arch", "lion pillar"])
