"""SEGOVIA'S AQUEDUCT (segovia_aqueduct.py): what stands round it -- the stairs of the Postigo del Consuelo, the gate, the town wall and the viewpoint, the paving, the
Capitoline Wolf, terraces and lamps, the houses. Outlines from OpenStreetMap; the heights of the houses, their fronts and colours after photographs."""
import json, os
from kit import TREES
from osmplan import *
from segovia_town import *
from segovia_kit import *
from segovia_green import BED, lawn_beds, slopes, trees_
from segovia_wolf import wolf

G0 = 2.0                                                            # the plaza
F0, F1 = (-51.7, 6.0), (-27.5, -8.2)
V = along(F1, F0)                                                   # the visitor centre: x along its front from the stairs, z into the hill
M = along((-15.3, 34.8), (-4.1, 31.5))                              # the roast house: x along its front from the west, z inward
W = along((-44.9, -58.5), (-61.8, -46.7))                           # the town wall by the gate: x westward, z into the town
WE = along((-31.8, -62.4), (-7.0, -83.5)); WE2 = along((-7.0, -83.5), (14.6, -101.0)); WW = along((-61.8, -46.7), (-84, -33)); WW2 = along((-84, -33), (-100, -25.2))
HQ = along((534.0, 278.5), (540.9, 283.2)); HW, HD = 8.35, 7.05     # the settling house: x along the water, z across
UP, GATE = 7.45, 22.8                                               # Santa Columba's little square (and the centre's roof terrace), the gate's threshold
VISITOR = [V.pt(*p) for p in ((0, 0), (28, 0), (24.4, 13), (0, 13))]
MESON = [M.pt(*p) for p in ((0, 0), (11.7, 0), (13.3, 6.5), (15.2, 13.2), (4.2, 13.8), (.55, 6.6))]
AZOG = [(-23.6, -9.7), (-54.9, 8.5), (-59, 11), (-54.5, 15.6), (-50.3, 19.5), (-45.7, 27), (-41.9, 31), (-35.3, 36), (-33.4, 37.7), (-28.6, 37.5), (-24.7, 36.6), (-3.9, 30.4), (1.5, 28.3), (5.6, 26.1), (-5.8, 7.5), (-18.3, -12.8)]
ARTI = [(41.1, -47), (62, -57.7), (63.4, -54.8), (63.3, -49.6), (75.9, -32.5), (78, -24), (77, 1.8), (75, 18.6), (56.3, 38.4), (46, 50), (34, 56), (-4.2, 6.5), (-14.9, -11), (-4.5, -24.4), (6.8, -49.5), (18.5, -48.3)]
STAIR = [(V.pt(-4.1, .6), G0 + .08), (V.pt(-4.1, 22), UP), (W.pt(6, -8.4), 14.05), (W.pt(2.3, -8.4), 15.37), (W.pt(2.3, -4.75), 15.7), (W.pt(19.6, -4.75), 18.84), (W.pt(19.6, -2.35), 18.84), (W.pt(3.4, -2.35), GATE)]
quad = lambda F, x0, x1, z0, z1: [F.pt(x0, z0), F.pt(x1, z0), F.pt(x1, z1), F.pt(x0, z1)]


KEEP = [quad(V, -1.4, 28.4, -.5, 13.4), quad(V, -1.4, 22.4, 13, 28.6), quad(V, -8, 31, -3, .6), quad(W, -13, 15, -2.8, 11.6), quad(HQ, -4, 24, -4, 11), AZOG]      # (nothing grows here)


def ground(line):
    path = STAIR[:6]
    def hill(x, z):
        best = min(((seg_dist((x, z), a[0], b[0]), a, b) for a, b in zip(path, path[1:])), key=lambda t: t[0]); d, a, b = best; f = along(a[0], b[0]); L = math.dist(a[0], b[0]); t = max(0, min(1, f.inv(x, z)[0] / L)); return a[1] + (b[1] - a[1]) * t - 1.6
    zones = [(quad(HQ, -3, HW + 10, -5, HD + 4), 30.0, 9), *[(quad(along(a[0], b[0]), -1, math.dist(a[0], b[0]) + 1, -3, 3), hill, 6) for a, b in zip(path, path[1:])],
             (quad(W, -11, 26, 1.9, 12), GATE - .15, 2.6), (quad(W, -11, -4, -2.0, 6), GATE - .3, 2.2), (quad(V, 4, 22, 17, 28), UP - .35, 4), (AZOG, G0, 6), (quad(V, -8, 31, -2, 14.6), G0, .6), (quad(M, -3, 17, -3, 16), G0, 5), (quad(along((-20, -14), (20, 46)), 0, 72, -7, 9), G0, 6)]
    return Ground(line, zones, fine=((-102, -126, 78, 84), (510, 258, 558, 306)), near=[AZOG, [(-60, -75), (-44, -58), (-84, -33), (-100, -25), (-95, -40)], [(-89, 31), (-84, -5), (-50, -30), (-45, 55), (-20, 58), (-73, 38)], ARTI, [(-31, -62), (14.6, -101), (20, -95)]])


# ---- stairs, gate and wall ------------------------------------------------------------------------------------------
def stairs(Y, g):
    N = [33, 40, 8, 2, 19, 0, 24]; Wd = [5.2, 2.7, 2.3, 2.0, 2.0, 0, 1.9]; bad = []
    def parapet(f, pts, z, foot=.5):
        if pts[1][1] > pts[0][1]: pts = [pts[0], (pts[0][0] + .3, pts[0][1]), *pts[1:]]      # (a level stone at the foot, where the coping beds)
        (x0, y0), (x1, y1) = pts[-2:]; cap = [*pts[:-1], (x1 + .04, y1 + .04 * (y1 - y0) / (x1 - x0))]; m = M3().strip([(x, y + .95) for x, y in pts], [(x, y - foot) for x, y in pts], z - .17, z + .17); Y.put("granite low", "stair parapets", m, [f.place()]); Y.put("granite trim", "stair copings", M3().strip([(x, y + 1.07) for x, y in cap], [(x, y + .95) for x, y in cap], z - .23, z + .23), [f.place()])      # (each flight's own, on its own parapet)
    for k, (n, w) in enumerate(zip(N, Wd)):
        if not n: continue
        (a, y0), (b, y1) = STAIR[k], STAIR[k + 1]; f = along(a, b); L = math.dist(a, b); e0 = 0 if k == 0 else 1.1; e1 = 1.1 if k != 6 else .9
        if k == 6: e0 = .9
        L2 = L - e0 - e1; fl = max(1, round(n / 11)); run = min(.4, L2 / n); rest = (L2 - run * n) / fl; r = (y1 - y0) / n; x, y = e0, y0; top = []
        for j in range(fl):
            m = n // fl + (j < n % fl)
            for i in range(m): top += [(x, y + r), (x + run, y + r)]; x += run; y += r
            x += rest; top[-1] = (x, y)
        top = [(e0, y0)] + top; low = min(min(g(*f.pt(u, v)) for v in (-w / 2, w / 2)) for u in (0, L / 4, L / 2, L * .75, L)) - .6
        def under(u): return min(g(*f.pt(u + d, v)) for v in (-w / 2, 0, w / 2) for d in (-1.5, 0, 1.5)) - .5
        bot = [(u, min(under(u), v - .35)) for u, v in top]; m = M3().strip(top, bot, -w / 2, w / 2); Y.put("granite step", "stairs of the Postigo", m, [f.place()], "the stairs from the Azoguejo to the Postigo del Consuelo, 126 steps", walked=True)
        bad += [(k, round(u, 1), round(v - g(*f.pt(u, s)), 2)) for u, v in top for s in (-w / 2, 0, w / 2) if g(*f.pt(u, s)) > v - .04]
        line = [(e0, y0)] + [p for i, p in enumerate(top) if i and (top[i - 1][1] == p[1])]; line = [(e0, y0 + .15)] + [line[i] for i in range(1, len(line)) if i % 5 == 0 or i == len(line) - 1]
        for s in ((-1, 1) if k in (0, 1, 2) else (-1,) if k == 4 else (1,)): parapet(f, line, s * (w / 2 + .17), .9)
    # the turns: a paved block each, walled where no flight leaves
    def pad(P, y, w0=None): lo = min(g(*p) for p in P) - .6; Y.put("granite step", "stair landings", flat(P, lo, y), None, walked=True)
    def rim(p, q, y): f = along(p, q); parapet(f, [(0, y), (math.dist(p, q), y)], 0)
    f1 = along(STAIR[1][0], STAIR[2][0]); c = STAIR[1][0]
    P1 = [V.pt(-6.9, 20.85), V.pt(-1.2, 20.85), V.pt(-1.2, 24.6), V.pt(-6.9, 24.6)]; pad(P1, UP); rim(P1[0], P1[3], UP)
    f = f1; back = [f.pt(1.15, 1.6), f.pt(1.15, -1.6)]; Y.put("granite step", "stair landings", flat([P1[3], P1[2], back[1], back[0]], UP - 2.5, UP - .004), None, walked=True)
    pad(quad(W, 4.85, 7.4, -9.9, -7.0), 14.05); rim(W.pt(7.35, -9.6), W.pt(7.35, -7.0), 14.05); rim(W.pt(7.3, -7.1), W.pt(4.9, -7.1), 14.05)
    pad(quad(W, 1.2, 3.42, -9.9, -7.28), 15.37); rim(W.pt(3.3, -9.75), W.pt(1.3, -9.75), 15.37); rim(W.pt(1.3, -9.75), W.pt(1.3, -7.3), 15.37)
    pad(quad(W, 1.2, 3.42, -5.88, -3.7), 15.7); rim(W.pt(1.3, -5.8), W.pt(1.3, -3.7), 15.7)
    pad(quad(W, 18.5, 20.8, -5.75, -1.4), 18.84); rim(W.pt(18.5, -5.7), W.pt(20.7, -5.7), 18.84); rim(W.pt(20.7, -5.7), W.pt(20.7, -1.5), 18.84)
    pad(quad(W, 1.6, 4.32, -3.5, 1.45), GATE); rim(W.pt(1.7, -3.4), W.pt(4.3, -3.4), GATE); rim(W.pt(1.72, -3.4), W.pt(1.72, -1.3), GATE)
    Y.put("rubble wall", "retaining wall of the stairs", flat(quad(W, 4.0, 20.7, -1.45, -1.25), 14, GATE - .05), None)
    print("stairs under ground:", bad[:8], len(bad))
    # the cobbled ramp between stairs and visitor centre
    Y.put("cobbles", "cobbled slope beside the stairs", M3().strip([(0, G0 + .06), (20.3, UP - .02), (20.9, UP - .02)], [(0, G0 - .6), (20.3, G0 - .6), (20.9, G0 - .6)], -.54, .54), [Frame(*V.pt(-.57, .6), V.yaw - PI / 2).place()], walked=True)


def rampart(Y, g, f, L, t0, t1, w=2.5, holes=(), x0=0.0, inner=True, name="town wall"):
    n = max(1, round((L - x0) / 6))
    for i in range(n):
        a, b = x0 + (L - x0) * i / n, x0 + (L - x0) * (i + 1) / n; top = t0 + (t1 - t0) * (i + .5) / n; lo = min(g(*f.pt(u, v)) for u in (a, (a + b) / 2, b) for v in (-w / 2 - .5, w / 2 + .5)) - .8
        pool(Y, "town wall", f"{name}", M3().block(a, b, -w / 2, w / 2, lo, top), f); k = max(1, round((b - a) / 2.0)); p = (b - a) / k
        pool(Y, "town wall top", f"{name} parapets", M3().block(a, b, -w / 2, -w / 2 + .5, top, top + .7).block(a, b, w / 2 - .4, w / 2, top, top + .95), f)
        for j in range(k): Y.share("town wall top", "merlons", 1, lambda: M3().block(-.5, .5, -.25, .25, 0, .8).rings([[(sx * a_, y, sz * b_) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, a_, b_ in ((.8, .56, .31), (.86, .56, .31), (1.12, .08, .06))]), f.place(a + p * (j + .5), top + .7, -w / 2 + .25))


def gate(Y, g):
    x, w, sp = 3.4, 2.3, 2.2; top = 28.6
    Y.put("rubble wall", "gate wall", M3().block(1.6, x - w / 2, -1.25, 1.25, GATE - 4, GATE + sp).block(x + w / 2, 5.2, -1.25, 1.25, GATE - 4, GATE + sp).block(1.6, 5.2, -1.25, 1.25, GATE + sp + 1.85, top), [W.place()])
    arch(Stones(77, holes=0), 3.6, w / 2, 2.62, .45, 1.85, 0, 11, .1).put(Y, "Postigo del Consuelo", [W.place(x, GATE + sp, 0)], about="the Postigo del Consuelo, the small gate where the aqueduct enters the town")
    st = Stones(78, holes=0, soft=.05)
    for z in (1.29, -1.31):      # (the wall between the arch's back and its square opening)
        O_ = [(x - (w / 2 + .45) * math.cos(PI * i / 12), GATE + sp + (w / 2 + .45) * math.sin(PI * i / 12)) for i in range(13)]; O_ = [(1.6, O_[0][1]), *O_, (5.2, O_[-1][1])]; Y.put("rubble wall", "gate spandrels", M3().strip([(a, GATE + sp + 1.86) for a, _ in O_], O_, z, z + .02), [W.place()])
    for y0, y1 in ((0, .75), (.75, 1.45), (1.45, 2.2)):
        for s in (1, -1): st.course(.5, 2.66, y0, y1, 1.1, x=s * (w / 2 + .25))
    st.put(Y, "gate jambs", [W.place(x, GATE, 0)])
    for f, L, a, b, x0 in ((W, 20.6, 28.6, 28.6, 5.2), (WW, 26.1, 28.4, 26.5, 0), (WW2, 17.8, 26.0, 23.5, 0), (WE, 32.6, 27.8, 26.5, 0), (WE2, 27.8, 26.3, 23.0, 0)): rampart(Y, g, f, L, a, b, x0=x0)
    Y.put("town wall", "town wall by the aqueduct", M3().block(-.1, 1.6, -1.25, 1.25, GATE - 5, 28.6), [W.place()])
    for (x, z), t in (((-84, -33), 28.6), ((-101, -24.7), 26), ((-7.6, -83), 29), ((15.6, -101.8), 26.5)):
        lo = min(g(x + a, z + b) for a in (-3, 3) for b in (-3, 3)) - .8; f = Frame(x, z); Y.put("town wall", "wall towers", M3().lathe([(3.5, lo), (3.3, t)], 12), [f.place()], "")
        Y.put("town wall top", "tower parapets", M3().lathe([(3.3, t), (3.3, t + .8), (2.8, t + .8), (2.8, t)], 12), [f.place()])
        for k in range(8): a = PI / 4 * k; Y.share("town wall top", "tower merlons", 1, lambda: M3().block(-.5, .5, -.25, .25, 0, .8), Frame(x + 3.02 * math.sin(a), z + 3.02 * math.cos(a), a).place(0, t + .8, 0))
    # the square inside the gate, and the lookout on the far side of the aqueduct
    Y.put("granite flags", "square inside the gate", flat(quad(W, -11.4, 14, 1.35, 11), GATE - 1.6, GATE + .02), None, "the way under the first arch from the gate to the lookout", walked=True)
    Y.put("granite flags", "lookout", flat(quad(W, -11.4, -3.6, -2.4, 1.36), GATE - 7, GATE + .016), None, walked=True); st = Stones(79, holes=0); st.run(7.8, .5, 0, .5, 1.4).run(7.8, .5, .5, .95, 1.4); st.put(Y, "lookout parapet", [W.place(-11.4, GATE + .016, -2.1)])
    Y.put("granite trim", "lookout coping", M3().block(-11.5, -3.6, -2.45, -1.75, GATE + .96, GATE + 1.08), [W.place()])
    Y.put("rubble wall", "wall beside the lookout", M3().block(-12.6, -11.4, -2.6, 1.4, GATE - 7, 27), [W.place()])
    Y.put("granite trim", "kerb wall of the square", M3().block(-11.4, 14, 10.8, 11.1, GATE - 1, GATE + .55), [W.place()])


# ---- the plazas -----------------------------------------------------------------------------------------------------
def offset(L, s0, s1, a, b):
    """strips along a line between the stations s0 and s1, from a to b to its right: one quad a length"""
    out = []; s = 0
    for p, q in zip(L, L[1:]):
        l = math.dist(p, q); u, v = max(0, s0 - s), min(l, s1 - s); s += l
        if v > u: out.append(quad(along(p, q), u, v, a, b))
    return out


def lamp():
    m = M3(); m.lathe([(.2, 0), (.2, .12), (.11, .2), (.13, .55), (.055, .75), (.05, 2.1), (.075, 2.16), (.04, 2.25), (.032, 3.3), (.09, 3.38)], 6); m.lathe([(.19, 3.98), (.07, 4.12), (.03, 4.24), (0, 4.3)], 4)
    for k in range(4): a = PI / 4 + PI / 2 * k; m.beam((.09 * math.cos(a), 3.38, .09 * math.sin(a)), (.17 * math.cos(a), 4.0, .17 * math.sin(a)), .02, .02)
    return m


def chair():
    m = M3()
    for x in (-.2, .2): m.beam((x, 0, .2), (x, .66, .17), .025, .025); m.beam((x, 0, -.22), (x, .88, -.24), .025, .025); m.beam((x, .65, -.23), (x, .66, .2), .03, .025)
    return m


def cafe(Y, F, x, y, z, k, shade=True, yaw=0, g=None):
    """a terrace table with four chairs of tube and cane, a cloth, a parasol"""
    at = F.place(x, y, z, yaw + .1 * (k % 3 - 1)); f = Frame(*F.pt(x, z), F.yaw + yaw + .1 * (k % 3 - 1))
    Y.share("steel", "terrace table legs", 1, lambda: M3().lathe([(.26, 0), (.03, .04), (.03, .7)], 6), at); Y.share("cloth " + ("wine", "white")[k % 2], f"terrace cloths {k % 2}", 1, lambda: M3().box(0, 0, .86, .86, .5, .735, .95), at)
    Y.share("ware", "terrace cups", 1, lambda: M3().lathe([(.1, .737), (.13, .75)], 8, x=.2, z=.18).lathe([(.1, .737), (.13, .75)], 8, x=-.2, z=-.16).lathe([(.03, .737), (.036, .85)], 6, x=-.05, z=.2).lathe([(.03, .737), (.036, .85)], 6, x=.08, z=-.22), at)
    for i in range(4):
        a = PI / 2 * i; c = f.place(.72 * math.sin(a), y + (g(*f.pt(.72 * math.sin(a), .72 * math.cos(a))) - g(*f.pt(0, 0)) if g else 0), .72 * math.cos(a), a + PI + .15 * ((k + i) % 3 - 1)); Y.share("steel", "terrace chair frames", 1, chair, c); Y.share("cane", "terrace chair seats", 1, lambda: M3().block(-.21, .21, -.2, .2, .43, .46).block(-.2, .2, -.245, -.22, .55, .86), c)
    if shade: q = f.place(.75, y, .75); Y.share("steel", "parasol poles", 1, lambda: M3().lathe([(.28, 0), (.26, .06), (.025, .08), (.025, 2.75)], 8), q); Y.share("canvas", "parasols", 1, lambda: M3().rings([[(r * math.cos(PI / 4 * i), yy, r * math.sin(PI / 4 * i)) for i in range(8)] for r, yy in ((1.45, 2.05), (1.45, 2.2), (.7, 2.52), (.03, 2.75))]), q)


def plaza(Y, G, items, trees):
    g = G.y; at = lambda x, z, yaw=0, dy=.08: SITE.place(x, g(x, z) + dy, z, yaw)
    LIFT = .03; paved = []      # (all paving at least 6 cm over the ground: nearer, the game's walk takes the ground under it for the floor)
    def P(role, name, poly, off, about=None): paved.append(poly); pool(Y, role, name, G.drape(poly, off + LIFT), SITE, about, walked=True)
    bay = [(-23.6, -9.7), *AZOG[1:]]; P("granite flags", "Plaza del Azoguejo", bay, .05, "the Azoguejo, the old market place under the highest arches"); line = [(-43.2, -58.8), (-9.4, .1), (96.1, 169.7), (359, 191.9), (482, 244.7), (532, 281.3)]
    P("setts", "Plaza de la Artilleria", ARTI, .05)
    P("setts", "streets of the lower town", [(-64, -30), (-56.5, -13), (-52.5, 5), (-60, 11), (-54.5, 15), (-46, 26.5), (-35.5, 36), (-28.5, 37.8), (-24.5, 36.8), (-15.4, 35), (-4, 31.2), (6, 26), (34, 60), (44, 78), (30, 92), (12, 96), (-24, 64), (-52, 60), (-64, 44), (-92, 44), (-94, 28), (-88, -6), (-80, -30)], .035)
    P("setts", "streets of the lower town", [(-14.5, -13), (-4.2, -24.4), (13.4, -63.5), (24.5, -88), (29, -86), (18, -60), (7, -48), (-3, -22), (-12.5, -10.5)], .035)
    for q in offset(line, 58, 262, 3.4, 10.5): P("granite flags", "street beside the arches", q, .075)
    for q in offset(line, 47, 262, 3.0, 3.4): P("granite trim", "kerb beside the arches", q, .11)
    for q in offset(line, 47, 262, -3.0, 3.0): P("cobbles", "cobbles under the arches", q, .085)
    for q in offset(line, 47, 262, -3.4, -3.0): P("granite trim", "kerb beside the arches", q, .11)
    for q in offset(line, 120, 262, -12, -3.4): P("setts", "calle beside the arches", q, .06)
    for q in offset(line, 262, 735, -3.2, 3.2): P("cobbles", "cobbles under the arches", q, .085)
    for q in offset(line, 266, 722, 3.2, 9.5): P("setts", "street up to San Gabriel", q, .06)
    for q in offset(line, 266, 722, 9.5, 10.6): P("granite flags", "pavement up to San Gabriel", q, .1)
    Y.put("granite flags", "Santa Columba", flat(quad(V, 0, 22, 12.75, 28), 1.6, UP), None, walked=True); Y.put("granite flags", "Santa Columba, the corner", flat(quad(V, -1.25, 0, 20.9, 28), 5, UP - .004), None, walked=True)
    for F_, *q in ((V, -7, 31, -1.6, .3), (M, -2, 13, -2, .4), (Frame(-15.5, -11.5, .5), -5, 9, -3, 9)): P("granite flags", "edges of the paving", quad(F_, *q), .042)
    # bands of long slabs across the paving, as laid in the plaza
    for k in range(9): a, b = V.pt(2 + 3.1 * k, -2.0), V.pt(-6 + 3.1 * k, -38); f = along(a, b); L = min(38, max((s for s in range(39) if inside(f.pt(s, 0), AZOG)), default=0)); P("granite trim", "slab bands of the plaza", quad(f, .5, L, -.22, .22), .068)
    # the Artilleria: the green with the Wolf, the round bed, zebra, bollards with chains
    turf = lambda c, r0, r1, n=18, a0=.13: [(c[0] + r0 * math.cos(a0 + 2 * PI * i / n), c[1] + r1 * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]
    for c, r in (((42, -8), (12, 7.5)), ((24, -31), (8.5, 6))): P("granite trim", "kerbs of the greens", turf(c, r[0] + .35, r[1] + .35), .16); P("lawn", "greens", turf(c, *r), .22); P("flower bed", "flower beds", turf(c, r[0] * .45, r[1] * .3, 10), .27) if c[0] > 30 else None
    y = g(22.9, -28.1) + .2; Y.put("granite trim", "pedestal of the Wolf", M3().box(0, 0, 2.2, 1.3, 0, .25).box(0, 0, 1.8, .95, .25, 1.75, .97).box(0, 0, 2.0, 1.12, 1.75, 1.95), [SITE.place(22.9, y, -28.1, -.6)]); Y.put("wolf bronze", "Capitoline Wolf", wolf(), [SITE.place(22.9, y + 1.95, -28.1, -.6)], "the Capitoline Wolf with Romulus and Remus, given by Rome in 1974 for the aqueduct's two thousand years")
    m = lettering("SEGOVIA ROMA", .16); Y.put("bronze", "letters on the pedestal", m, [SITE.place(22.9 + .466 * math.sin(-.6), y + .95, -28.1 + .466 * math.cos(-.6), -.6)])
    Y.put("granite trim", "wayside cross", M3().box(0, 0, 1.3, 1.3, 0, .3).box(0, 0, .8, .8, .3, .6).box(0, 0, .24, .24, .6, 3.1, .85).box(0, 0, 1.1, .2, 2.4, 2.62), [at(-13.5, 2.4, .5)]); Y.put("granite trim", "World Heritage stone", M3().box(0, 0, 1.0, .5, 0, 1.15, .95, .6), [at(-14.6, -13.9, .6, -.02)]); Y.put("bronze", "World Heritage plate", M3().block(-.33, .33, .19, .27, .35, .85), [at(-14.6, -13.9, .6, -.02)]); Y.put("granite 2", "milestone", M3().lathe([(.45, 0), (.45, .3), (.32, .34), (.3, 1.7)], 12), [at(39.9, -35.1)])
    for q in offset(line, 120, 236, -4.6, -4.5):
        f = along(q[0], q[1]); L = math.dist(q[0], q[1]); n = round(L / 3); X = [L * (i + .5) / n for i in range(n)]
        for x in X: p = f.pt(x, 0); Y.share("granite trim", "bollards", 1, lambda: M3().lathe([(.2, 0), (.2, .1), (.15, .14), (.14, .62), (.19, .72), (.13, .88), (0, .94)], 6), at(*p))
        for a, b in zip(X, X[1:]):
            p, r = f.pt(a, 0), f.pt(b, 0); h0, h1 = g(*p) + .75, g(*r) + .75
            if round(b - a, 2) and int(a) % 9 > 2: pool(Y, "iron", "bollard chains", M3().bar([(p[0] + (r[0] - p[0]) * t, h0 + (h1 - h0) * t - .28 * 4 * t * (1 - t), p[1] + (r[1] - p[1]) * t) for t in (.04, .27, .5, .73, .96)], [(-.018, -.018), (.018, -.018), (0, .02)]), SITE)
    for k in range(7): f = along((33, 21), (46, 10)); P("white line", "zebra", quad(f, 1.1 * k, 1.1 * k + .55, -1.8, 1.8), .075)
    # lamps, benches, trees and tubs, terraces
    LAMPS = [(-26, 8), (-40, 14), (-30, 27), (-15, 26), (-46, 5), (12, -18), (41.1, -32.9), (34, 16), (60, -10), (26, 44), (48, 80), (72, 119), (108, 178), (150, 180.5), (195, 184), (240, 188), (285, 192), (330, 196), (380, 208), (425, 228), (468, 246), (510, 272), *[V.pt(x, z) for x, z in ((3, 20), (18, 18))]]
    for x, z in LAMPS: Y.share("iron", "street lamps", 1, lamp, at(x, z)); Y.share("lantern", "street lanterns", 1, lambda: M3().rings([[(r * math.cos(PI / 4 + PI / 2 * i), yy, r * math.sin(PI / 4 + PI / 2 * i)) for i in range(4)] for r, yy in ((.08, 3.4), (.155, 3.98))]), at(x, z))
    for x, z in ((-27.4, -2.4), (-34.1, 1.2), (-41.3, 5.1)):
        f = Frame(x, z, V.yaw); Y.share("granite trim", "stone benches", 1, lambda: M3().block(-1.0, 1.0, -.24, .24, .38, .5).block(-.75, -.45, -.18, .18, 0, .38).block(.45, .75, -.18, .18, 0, .38), f.place(1.2, G0 + .08, -1.6))
    for i in range(8): cafe(Y, M, -13.5 + 2.9 * (i % 4), G0 + .08, -5.2 - 3.0 * (i // 4), i)
    for i in range(3): cafe(Y, M, 1.6 + 3.2 * i, G0 + .08, -3.6, i + 1)
    S1 = along((-9.4, .1), (96.1, 169.7))
    for i in range(5): x, z = 50 + 3.1 * i, 8.9; p = S1.pt(x, z); cafe(Y, S1, x, g(*p) + .12, z, i, i % 2 == 0, PI / 4, g)
    trees += [("cypress", x, z) for x, z in ((30.6, -32.6), (31, -29.6), (18.5, -33.5), (15, -58), (-39, -76), (-30, -82), (-66, -58), (-90, -43), (10, -108))] + [("round tree", x, z) for x, z in ((36, -40), (50, -42), (62, -36), (70, -14), (66, 14), (52, 30), (-52, -78), (-70, -72), (-24, -92), (2, -26), (6, -34))]
    lawn_beds(Y, g)
    for x, z, w, l in ((-1, -36, 1.4, 14), (14, -62, 1.2, 12), (40, -44, 1.2, 10)): f = Frame(x, z, -.42 if x < 20 else .1); lo = min(g(*f.pt(a, b)) for a in (-w, w) for b in (-l / 2, l / 2)); Y.put("hedge", "hedges", M3().rings([[(sx * w / 2 * a, yy, sz * (l / 2 - (1 - a) * .3)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for yy, a in ((lo - .2, .95), (lo + .5, 1), (lo + 1.0, .92), (lo + 1.15, .6))]), [f.place()])
    return paved


# ---- the houses -----------------------------------------------------------------------------------------------------
def houses(Y, G, line):
    g = G.y; h = lambda *a, **k: taken.append(house(Y, g, *a, **k)[0]); taken = [MESON, VISITOR]
    h("portico house", [(-21, 36.6), (-15.6, 35.2), (-15.1, 41.4), (-11.4, 48.4), (-4.3, 56.5), (-12.8, 58.5), (-20.2, 53.3)], (3.9, 3.0, 2.9, 2.7), "plaster ochre", y=G0, party=[(-15.4, 38), (-13, 45), (-8, 52)], arcade=[(-18.3, 36)], plain=True)
    h("brick house", [(-46, 47), (-35.3, 36.3), (-28.5, 37.8), (-25.4, 54.9), (-35, 58.5)], (4.1, 3.1, 3.0, 2.8), "house brick", y=G0, arcade=[(-41, 41.5), (-32, 37)], bay=3.0, plain=True)
    h("sgraffito house", [(-56.3, 19.6), (-50.3, 19.5), (-45.7, 27), (-53.3, 34.2), (-61, 34.8), (-61.8, 25.9)], (3.8, 3.0, 2.9), "sgraffito circles", y=G0, bay=2.9)
    h("lozenge house", [(-83, 19), (-62.4, 19.6), (-61.5, 34.8), (-73.5, 38.3), (-86.2, 41.8), (-89, 31)], (3.8, 3.0, 2.8), "sgraffito lozenge", party=[(-62, 27)])
    h("rosette house", [(-76.2, -10), (-61.6, -12), (-60.2, 9.8), (-62, 12.1), (-75, 12)], (3.9, 3.1, 3.0), "sgraffito rosettes", y=G0 + .3)
    h("tracery house", [(-76.2, -23.4), (-63.5, -25.8), (-61.7, -12.4), (-76.2, -10.4)], (3.4, 3.0, 2.8), "sgraffito tracery", party=[(-69, -11.4)], balconies=False)
    h("upper house", [(-61, -36), (-52.6, -41.5), (-47.5, -32), (-54, -29.8), (-59, -27.8)], (3.3, 2.9, 2.8), "plaster rose", plain=True, bay=2.5); h("upper brick house", [(-72.5, -37.3), (-61.4, -35.8), (-59.4, -27.8), (-65.5, -25.6), (-76, -27.8)], (3.3, 2.9), "house brick", plain=True, party=[(-60.4, -32)])
    for i, (P, sk) in enumerate((([(-4.5, -24.4), (4.5, -44.4), (-9, -51), (-17, -31)], "plaster rose"), ([(4.6, -44.6), (13, -63.5), (0, -70), (-8.8, -51.2)], "sgraffito scales"), ([(13.1, -63.7), (24, -88), (12, -95), (.2, -70.1)], "plaster ochre"))): h(f"row {i}", P, (3.2, 2.8), sk, plain="plaster" in sk, bay=3.0, party=[(-2, -47.7), (6.5, -66.8)], ground="door", y=max(g(*P[0]), g(*P[1])) + .1)
    h("back of the roast house", [M.pt(4.2, 13.95), M.pt(15.25, 13.35), M.pt(17, 19.7), M.pt(12.1, 20.8)], (3.2, 3.0), "plaster ochre", party=[M.pt(10, 13.5)], plain=True)
    h("south row 1", [(8.2, 50.5), (15, 61.7), (6.1, 65.9), (-1.6, 62.7), (2.5, 54.9)], (3.4, 2.9, 2.7), "sgraffito lozenge", bay=2.8); h("south row 2", [(15.2, 62), (20.8, 69.3), (29.1, 84.8), (14.6, 91.1), (6.2, 66.4)], (3.4, 2.9, 2.7), "sgraffito circles", party=[(10, 64)], balconies=False, bay=3.0)
    # further up: the rectangles of the map's buildings along the line, plain and lower in tone
    d = json.load(open(os.path.join(os.path.dirname(__file__), "osm/segovia-aqueduct.json"))); KX = 111320 * math.cos(math.radians(40.948)); q = random.Random(4); n = 0
    SK = ["plaster ochre", "sgraffito scales", "house brick", "plaster rose", "sgraffito circles", "plaster pale", "sgraffito lozenge", "plaster ochre", "sgraffito tracery"]; cand = []
    for e in d["elements"]:
        if "building" not in e["tags"] or e["type"] != "way": continue
        P = [((b + 4.1178) * KX, -(a - 40.948) * 111050) for a, b in e["pts"]][:-1]; area = abs(SIGN(P)) / 2
        if len(P) < 4 or not 45 < area < 900: continue
        a, b = max(zip(P, P[1:] + P[:1]), key=lambda t: math.dist(*t)); f = along(a, b); U = [f.inv(*p) for p in P]; x0, x1, z0, z1 = min(u[0] for u in U), max(u[0] for u in U), min(u[1] for u in U), max(u[1] for u in U); R = turned(quad(f, x0 + .1, x1 - .1, z0 + .1, z1 - .1)); dl = min(line_dist(p, line) for p in R); fill = area / ((x1 - x0) * (z1 - z0))
        if fill < .72 or min(x1 - x0, z1 - z0) < 5 or max(x1 - x0, z1 - z0) > 32: continue
        c = f.pt((x0 + x1) / 2, (z0 + z1) / 2); cand.append((min(line_dist(p, line) for p in R + [c, *[((u[0] + v[0]) / 2, (u[1] + v[1]) / 2) for u, v in zip(R, R[1:])]]), R, c, e["tags"]))
    for dl, R, c, tg in sorted(cand, key=lambda t: t[0]):
        if not 11.2 < dl < 27 or n >= 30 or c[0] < 28 or line_dist(c, line) > 42: continue
        smp = lambda A: A + [((u[0] + v[0]) / 2, (u[1] + v[1]) / 2) for u, v in zip(A, A[1:] + A[:1])] + [(sum(p[0] for p in A) / len(A), sum(p[1] for p in A) / len(A))]
        if any(any(inside(p, T) for p in smp(R)) or any(inside(p, R) for p in smp(T)) for T in taken) or any(inside(p, ARTI) for p in smp(R)): continue
        lv = [g(*p) for p in R]; far = sorted(range(4), key=lambda i: line_dist(((R[i][0] + R[(i + 1) % 4][0]) / 2, (R[i][1] + R[(i + 1) % 4][1]) / 2), line)); sides = [((R[i][0] + R[(i + 1) % 4][0]) / 2, (R[i][1] + R[(i + 1) % 4][1]) / 2) for i in far]; n += 1; sk = SK[n % len(SK)]
        h(f"house {n}", R, (3.3, 2.8, 2.7)[:2 + (q.random() < .45)], sk, y=sum(lv) / 4 + .3, party=sides[2:], plain="sgraffito" not in sk, bay=3.3, balconies=False, ground="shop" if n % 4 == 0 else "door", seed=n)
    print("houses", len(taken), "from the map", n); return taken


def build(Y, G, TOP):
    import segovia_rooms as rooms
    items, trees = [], []; g = G.y; line = G.line; stairs(Y, g); gate(Y, g); paved = plaza(Y, G, items, trees); taken = houses(Y, G, line); extra = rooms.build(Y, G, TOP)
    q = random.Random(2)
    for s in range(300, 735, 26):      # (trees on the slopes behind the street)
        for p in offset(line, s, s + 1, -17 - q.random() * 8, -16):
            if all(math.dist(p[0], t[1:]) > 5.5 for t in trees): trees.append((("round tree", "pine")[s % 3 == 0], *p[0]))
    trees_(Y, g, trees); slopes(Y, G, offset, inside, paved + taken + KEEP, STAIR, trees); drain(Y)
    return extra
