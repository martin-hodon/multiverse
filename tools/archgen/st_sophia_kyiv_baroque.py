# SAINT SOPHIA'S BAROQUE (1690-1744): the pieces its fronts are dressed with, each built once as a mesh and placed many times by st_sophia_kyiv.py.
# A piece stands on y 0 and looks along +z, its back on the wall's face at z 0. Proportions from the building's look, no photograph traced.
import math
from meshkit import Mesh

PI, S2 = math.pi, (-1, 1)


def ribbon(M, P, w, z0, z1, y=0.0):
    """a flat strip along the line P [(x, y)], w wide, from z0 to z1: an archivolt, a scroll, a gable's edge"""
    a, b = [], []
    for i, (px, py) in enumerate(P):
        q, r = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; dx, dy = r[0] - q[0], r[1] - q[1]; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l * w / 2, dx / l * w / 2
        a.append((px + nx, py + ny + y)); b.append((px - nx, py - ny + y))
    M.rings([[(*p, z0), (*q, z0), (*q, z1), (*p, z1)] for p, q in zip(a, b)]); return M


arc = lambda r, a0, a1, n, cx=0.0, cy=0.0: [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
spiral = lambda cx, cy, r, turns, a0, s=1, n=16: [(cx + s * r * (1 - .82 * k / n) * math.cos(a0 + turns * 2 * PI * k / n), cy + r * (1 - .82 * k / n) * math.sin(a0 + turns * 2 * PI * k / n)) for k in range(n + 1)]


def disc(M, x, y, r, z0, z1, n=8, k=.7): return M.plate([(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n)) for i in range(n)], z0, z1, x, y, k)


def rosette(r=.2):
    M = Mesh(); disc(M, 0, 0, r, 0, .06, 8, .9)
    for k in range(5): a = 2 * PI * k / 5 + PI / 2; disc(M, r * .55 * math.cos(a), r * .55 * math.sin(a), r * .36, .05, .13, 5, .5)
    return disc(M, 0, 0, r * .25, .05, .17, 6, .5)


def niche(w, h, z0=0.0, z1=.14, band=.09):
    """a blind niche's roll, or an arcade's arch: two legs and a round head, w wide between them"""
    a = w / 2 + band / 2; return ribbon(Mesh(), [(a, 0), (a, h - w / 2)] + arc(a, 0, PI, 10, 0, h - w / 2)[1:-1] + [(-a, h - w / 2), (-a, 0)], band, z0, z1)


def frame(w, h, kind, arched=True, door=False):
    """a WINDOW'S FRAME round an opening w wide and h high to its springing, y 0 its sill: two mouldings, slim columns, an entablature, a curved pediment (1) with a shell or a pointed one (2)"""
    M = Mesh(); a = w / 2; top = h + (a if arched else 0); bot = 0
    for d, b, z in ((.11, .2, .13), (.17, .07, .2)):
        P = [(a + d, bot), (a + d, h)] + (arc(a + d, 0, PI, 10, 0, h)[1:-1] if arched else [(a + d, h + d), (-a - d, h + d)]) + [(-a - d, h), (-a - d, bot)]
        ribbon(M, P, b, 0, z)
    W = a + .62
    for s in S2:
        M.lathe([(.12, bot), (.12, .12), (.085, .16), (.085, top - .1), (.12, top - .04), (.16, top + .12)], 6, s * (a + .42), .1)
        M.box(s * (a + .42), .09, .34, .22, bot - (.0 if door else .34), bot + .04)
        if not door: disc(M, s * (a + .42), -.2, .1, .1, .26, 6)
    if not door: M.box(0, .15, 2 * W, .34, -.14, 0).box(0, .06, w * .8, .16, -.62, -.14, .8)
    y = top + .14; M.box(0, .11, 2 * W, .26, y, y + .12).box(0, .17, 2 * W + .16, .4, y + .12, y + .22)
    y += .22
    if kind == 1:                                      # (two curling halves, a shell between them)
        R = W * 1.02
        for s in S2:
            ribbon(M, [(s * (W + .02 - .62 * W * t), y + .07 + .5 * W * math.sin(t * PI / 2) ** 1.2) for t in [k / 6 for k in range(7)]], .15, 0, .34)
            ribbon(M, spiral(s * W * .3, y + .4 * W, .15, 1.0, PI / 2, s, 7), .07, 0, .3)
        for k in range(5): t = PI * (k + .5) / 5; ribbon(M, [(0, y + .1), (.3 * W * math.cos(t), y + .1 + .42 * W * math.sin(t))], .13, 0, .2)
        disc(M, 0, y + .12, .12, 0, .28, 6)
    else:
        for s in S2: ribbon(M, [(s * (W + .06), y + .05), (0, y + .5 * W)], .15, 0, .36)
        disc(M, 0, y + .2 * W, .16 * W, 0, .2, 7)
    return M


def pilaster(h):
    """an order of the fronts: a pedestal, a shaft with a sunk panel, a capital of leaves and scrolls"""
    M = Mesh().box(0, .1, .98, .3, 0, .75).box(0, .12, 1.06, .38, .75, .85).box(0, .1, .86, .28, .85, 1.02, .9).box(0, .06, .7, .2, 1.02, h - .72)
    for s in S2: M.box(s * .27, .18, .09, .08, 1.2, h - .95)
    M.box(0, .08, .74, .26, h - .78, h - .7).box(0, .08, .7, .24, h - .7, h - .16, 1.24, 1.5)
    for s in S2: ribbon(M, spiral(s * .36, h - .3, .15, 1.0, PI / 2, s, 7), .06, .1, .34); disc(M, s * .17, h - .54, .11, .15, .3, 5)
    disc(M, 0, h - .32, .1, .2, .36, 5)
    return M.box(0, .12, 1.02, .42, h - .14, h)


def gable(w, h):
    """a BAROQUE GABLE: scrolls at its shoulders, a waist, scrolls again, a small pediment and a ball; a niche and flowers on its face"""
    a = w / 2; H = h
    side = [(a, 0), (a, .16 * H), (a * .93, .22 * H), (a * .8, .24 * H), (a * .68, .3 * H), (a * .6, .42 * H), (a * .56, .52 * H), (a * .5, .56 * H), (a * .42, .6 * H), (a * .34, .68 * H), (a * .31, .78 * H)]
    P = side + [(a * .36, .8 * H), (0, .95 * H)] + [(-x, y) for x, y in side[::-1]] + [(-a * .36, .8 * H)][:0]
    M = Mesh().plate([(-a, 0)] + side + [(0, .93 * H)] + [(-x, y) for x, y in side[:0:-1]], -.25, .22)
    for s in S2:
        ribbon(M, [(s * x, y) for x, y in side[1:]], .16, -.32, .42); ribbon(M, spiral(s * a * .8, .13 * H, .1 * H, 1.5, PI / 2, s, 14), .09, .2, .4); ribbon(M, spiral(s * a * .44, .5 * H, .07 * H, 1.4, PI / 2, s, 12), .07, .2, .38)
        ribbon(M, [(s * a * .42, .79 * H), (0, .96 * H)], .16, -.34, .46); M.box(s * a * .5, .22, .22, .2, .08 * H, .4 * H).box(s * a * .5, .24, .34, .3, .4 * H, .43 * H)
        M.lathe([(.14, .16 * H), (.16, .16 * H + .25), (.1, .16 * H + .32), (.26, .16 * H + .62), (.2, .16 * H + .95), (.05, .16 * H + 1.2)], 7, s * (a - .12))
    M.box(0, .12, w * 1.02, .62, 0, .06 * H).box(0, .1, a * .84, .6, .76 * H, .8 * H)
    V = niche(a * .5, .3 * H, .2, .36, .1); M.put(V.V, V.F, lambda p: (p[0], p[1] + .1 * H, p[2]))
    for y, r in ((.23, .11), (.58, .06), (.85, .045)):
        R = rosette(r * a); M.put(R.V, R.F, lambda p, y=y: (p[0], p[1] + y * H, p[2] + .2))
    return M.lathe([(.1, .93 * H), (.12, .95 * H + .12), (.24, .95 * H + .34), (.18, .95 * H + .6), (.04, .95 * H + .9)], 7)


def buttress():
    """a BUTTRESS and its green roofs: a broad foot, a skirt roof, the shaft, a steep lean-to up to the wall (its back at local -x)"""
    B = Mesh().plate([(-1.7, 0), (1.75, 0), (1.75, 2.35), (1.2, 2.85), (1.2, 7.0), (-1.7, 9.85)], -1.2, 1.2)
    B.box(0 - .1, 0, 3.0, 2.62, 6.55, 6.78)
    C = Mesh().plate([(1.5, 6.58), (1.5, 6.8), (-1.72, 10.0), (-1.72, 9.7)], -1.42, 1.42).plate([(1.98, 2.18), (1.98, 2.3), (1.15, 3.02), (1.15, 2.18)], -1.42, 1.42)
    return B, C


def pear(R, H, lan, nut, cross, hollow=None):
    """a PEAR DOME (hrusha): its eave, the swelling foot, a long waist, an open lantern of eight columns, a small onion on a neck, the cross. (what is sheeted, what is gilt, the cross's top)"""
    P = [(1.05, -.16), (1.13, -.09), (1.13, 0), (1.0, .03), (.93, .08), (.965, .15), (.985, .23), (.955, .32), (.87, .41), (.73, .5), (.58, .59), (.46, .69), (.375, .8), (.325, .92), (.31, 1.0), (0, 1.0)]
    n = 16 if R > 5 else 8; k = 1 / math.cos(PI / n)
    B = Mesh().lathe((hollow or [(R * k * .8, -.09 * R)]) + [(R * k * r, H * y if y > 0 else y * R * .5) for r, y in P], n)
    r = R * .245; y = H + lan
    G = Mesh().lathe([(r * 1.32, H - .05), (r * 1.4, H + .12), (r * 1.2, H + .2), (r * .72, H + .22), (r * .72, y - .3), (r * 1.2, y - .26), (r * 1.42, y - .1), (r * 1.42, y), (r * 1.0, y + .06), (r * .74, y + nut * .07),
                       (r * .92, y + nut * .13), (r * 1.26, y + nut * .24), (r * 1.36, y + nut * .36), (r * 1.22, y + nut * .5), (r * .85, y + nut * .64), (r * .45, y + nut * .78), (r * .2, y + nut * .92), (.05, y + nut + .2)], 8)
    for q in range(8):
        t = 2 * PI * (q + .5) / 8; x, z = r * 1.12 * math.cos(t), r * 1.12 * math.sin(t); G.lathe([(r * .12, H + .18), (r * .1, y - .42), (r * .17, y - .24)], 5, x, z)
    y += nut + .15; b = R * .055 + .06
    G.lathe([(0, y), (b, y + b * .5), (b, y + b * 1.4), (0, y + 1.9 * b)], 8)
    for w, h, yy in ((.07, cross, y), (cross * .52, .08, y + cross * .62), (cross * .26, .07, y + cross * .8)): G.box(0, 0, .07, w, yy, yy + h)
    return B, G, y + cross


def cap(k=1.0):
    """a lesser dome: a green bell, a small gilt lantern under a tent, a cross"""
    B = Mesh().lathe([(1.0, 1.85), (2.3, -.1), (2.5, -.15), (2.62, -.05), (2.62, .05), (2.38, .1), (2.42, .5), (2.34, 1.0), (2.0, 1.6), (1.45, 2.1), (.98, 2.5), (.8, 2.8), (0, 2.8)], 8)
    G = Mesh().lathe([(.82, 2.78), (.86, 2.9), (.45, 2.94), (.45, 3.62), (.8, 3.66), (.92, 3.76), (.9, 3.84), (.5, 4.3), (.26, 4.9), (.1, 5.6), (.05, 5.9)], 8)
    for q in range(8): t = 2 * PI * (q + .5) / 8; G.lathe([(.07, 2.9), (.07, 3.68)], 4, .7 * math.cos(t), .7 * math.sin(t))
    G.lathe([(0, 5.85), (.17, 6.02), (0, 6.2)], 6)
    for w, h, yy in ((.05, 1.3, 6.15), (.6, .06, 6.95), (.3, .05, 7.2)): G.box(0, 0, .05, w, yy, yy + h)
    return B, G


def bell(r):
    """a bell r in radius, hung by its crown from y 0"""
    h = 1.75 * r; return Mesh().lathe([(r, -h), (r * .95, -h * .92), (r * .72, -h * .6), (r * .6, -h * .3), (r * .46, -h * .14), (r * .16, -h * .08), (r * .13, .12)], 12)


def gate():
    """THE ZABOROVSKY GATE's stone, 11 m wide: paired columns, the broad low arch over the way, the great curling pediment. (white relief, the gilding)"""
    M = Mesh(); G = Mesh()
    for s in S2:
        for x in (3.55, 4.85):
            M.box(s * x, 1.25, 1.0, 1.0, 0, .8).lathe([(.46, .8), (.46, .95), (.38, 1.05), (.34, 4.6), (.4, 4.7), (.36, 4.8), (.56, 5.35), (.6, 5.42)], 12, s * x, 1.25).box(s * x, 1.25, 1.1, 1.1, 5.4, 5.55)
            for q in S2: disc(M, s * x + q * .34, 5.15, .16, 1.6, 1.86, 7)
        M.box(s * 4.2, 1.1, 2.5, 1.5, 5.55, 5.85).box(s * 4.2, 1.15, 2.7, 1.75, 5.85, 6.1).box(s * 4.7, .9, 1.0, 1.1, 6.1, 7.7).box(s * 4.7, .95, 1.25, 1.4, 7.7, 7.95)
        for x, y in ((4.4, 7.95), (5.05, 7.95), (2.1, 10.75)): M.lathe([(.12, y), (.14, y + .15), (.09, y + .22), (.24, y + .48), (.19, y + .8), (.03, y + 1.05)], 7, s * x, .7)
        P = [(4.1, 8.15), (4.1, 8.7), (3.7, 9.15), (3.1, 9.35), (2.75, 9.75), (2.45, 10.45), (2.0, 10.7), (1.65, 10.95), (1.4, 11.6), (1.25, 12.1)]
        ribbon(M, [(s * x, y) for x, y in P], .22, .5, 1.25)
        for x, y, r in ((3.45, 8.7, .42), (2.2, 9.1, .5), (1.75, 10.1, .42), (.75, 9.3, .4), (3.0, 7.55, .3)): ribbon(M, spiral(s * x, y, r, 1.6, PI / 2, s, 14), .12, .85, 1.12)
        for t in range(4): ribbon(M, [(s * (1.0 + .5 * t), 8.4), (s * (1.25 + .52 * t), 8.75), (s * (1.15 + .55 * t), 9.05)], .1, .85, 1.05)
        M.box(s * 2.35, .88, .85, .2, .9, 4.6)
    out = [(4.1, 8.0), (4.1, 8.7), (3.7, 9.15), (3.1, 9.35), (2.75, 9.75), (2.45, 10.45), (2.0, 10.7), (1.65, 10.95), (1.4, 11.6), (1.25, 12.1)]
    A = Mesh().plate(out + [(-x, y) for x, y in out[::-1]], .1, .9)           # (the pediment's field, pale blue under its scrolls)
    M.box(0, .7, 8.6, 1.1, 7.75, 8.0).box(0, .7, 3.1, 1.1, 12.0, 12.25)
    ribbon(M, [(3.35 * math.cos(t), 5.95 + 1.75 * math.sin(t)) for t in [PI * k / 14 for k in range(15)]], .5, .6, 1.9); ribbon(M, [(3.05 * math.cos(t), 5.95 + 1.5 * math.sin(t)) for t in [PI * k / 14 for k in range(15)]], .14, .6, 2.0)
    M.box(0, 1.35, .6, 1.4, 7.25, 7.85)
    ribbon(M, [(1.78, 0), (1.78, 2.7)] + arc(1.78, 0, PI, 12, 0, 2.7)[1:-1] + [(-1.78, 2.7), (-1.78, 0)], .34, .7, 1.1)
    ribbon(M, arc(1.0, -PI / 2, 1.5 * PI, 18, 0, 9.75), .16, .85, 1.15)
    for s in S2: ribbon(M, spiral(s * .62, 12.6, .3, 1.2, PI / 2, s, 9), .1, .5, .9)
    M.plate([(-1.0, 12.25), (1.0, 12.25), (.8, 12.6), (.35, 12.85), (.3, 13.2), (-.3, 13.2), (-.35, 12.85), (-.8, 12.6)], .4, .85).box(0, .6, .9, .6, 13.15, 13.3)
    G.lathe([(.3, 13.3), (.16, 13.6), (.04, 14.6)], 6, 0, .6); disc(G, 0, 14.9, .2, .55, .65, 10, 1)
    for k in range(12): t = 2 * PI * k / 12; ribbon(G, [(.18 * math.cos(t), 14.9 + .18 * math.sin(t)), (.45 * math.cos(t), 14.9 + .45 * math.sin(t))], .06, .57, .63)
    for k in range(5): t = PI * (k + .5) / 5; ribbon(G, [(.45 * math.cos(t), 10.15), (.5 * math.cos(t), 10.6), (.12 * math.cos(t), 10.95)], .07, 1.0, 1.2)
    ribbon(G, [(-.5, 10.15), (.5, 10.15)], .16, .95, 1.25)
    return M, A, G
