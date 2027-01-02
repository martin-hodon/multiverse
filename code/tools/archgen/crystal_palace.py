#!/usr/bin/env python3
"""THE CRYSTAL PALACE in Hyde Park, London (Joseph Paxton, with Fox, Henderson & Co.): the hall of the Great Exhibition, as it stood from May to October 1851.   python3 code/tools/archgen/crystal_palace.py

THE FRAME: +x EAST along the nave, +z SOUTH (the principal front), the origin under the crossing, y 0 the park. Everything is laid out in bays of 24 feet.
MEASURED (Berlyn and Fowler, "The Crystal Palace", 1851): 1,848 by 408 feet, and on the north side a projection 936 by 48; the nave and the transept 72 feet wide, avenues of 24 and 48 feet beside them;
columns of 19 feet below and 17 in the two storeys above, girders 3 feet deep between them (6 feet where the nave carries the transept's roof); galleries 24 feet wide in four lines, round the transept's ends
as well; eight double stairs, two flights up to a landing at half the height and one from there to each gallery; the transept 108 feet high, its timber ribs 24 feet apart, a flat of lead 24 feet wide on either side, louvres at the springing, fan
tracery in its ends; ridge-and-furrow roofs 8 feet from furrow to furrow, 1 in 2.5; three panels of 8 feet to a bay, a plinth of louvres 4 feet high, louvres 3 feet deep over every storey, a cornice, a
cresting, flagstaffs; boarding below, sashes above; three entrances, fifteen exits; Owen Jones's colours: red under the girders, yellow on the columns' rounds, blue in their hollows, white. The stepped front of three storeys, 120, 264 and 408 feet: well known.
ESTIMATED: the transept in the very middle; where the projection, the stairs, the cross galleries and the exits stand along the building; how the exhibits were set out.
NOT BUILT: the two open refreshment courts, the offices by the entrances, the diagonal rods, the boiler house and the park's railing; of fourteen thousand exhibitors a few stands."""
import math
from aachen_kit import PI, SITE, M3, circle, ellipsoid, slab, tube
from monument import add_patterns
from stage import Bars, Sheet, Stage, climb, Q
from statuary import statue

S = Stage("crystal-palace", "Crystal Palace")
U, FT = 7.3152, .3048                                                    # a bay of 24 feet
L0, G, T2, T3 = .15, 7.0, 13.1, 19.2                                     # the ground floor, the galleries (and the lowest roofs), the second and third roofs
TOP = (L0, G, T2, T3)
R, SPRING = 1.5 * U, 32.9 - 1.5 * U                                      # the transept's vault: 108 feet to its crown
CROSS, STAIRS = (6, 17, 31), (11, 24)                                    # the bays (from the crossing) of the cross galleries and of the double stairs
EXITS = [(i, 8) for i in (-32, -20, -8, 8, 20, 32)] + [(i, -8) for i in (-34, -24, 24, 34)] + [(s * 38, j) for s in (1, -1) for j in (5, -5)] + [(0, -10)]
IB, JB = range(-38, 39), range(-10, 9)


def tier(i, j):
    """how many storeys the bay stands high"""
    if not -38 <= i <= 38 or not -10 <= j <= 8 or (j < -8 and abs(i) > 19): return 0
    return 1 if j < -8 else 3 if abs(i) <= 2 or abs(j) <= 2 else 2 if abs(j) <= 5 else 1
def gallery(i, j):
    """is the bay floored at the galleries' height"""
    a, b = abs(i), abs(j)
    return j >= -8 and ((a == 2 and b >= 2) or (a <= 2 and b == 8) or (a >= 2 and b in (2, 5)) or (a == 38 and b <= 5) or (a in CROSS and b in (3, 4)))
def open_(i, j, s):
    """no girder crosses the nave, the transept and the avenues under their roofs"""
    return tier(i, j) > s and not gallery(i, j)
LINES = (-9.5 - 1, -8.5, -7.5, -5.5, -4.5, -2.5, -1.5, 1.5, 2.5, 4.5, 5.5, 7.5, 8.5)      # the rows of columns


def frame():
    """columns and girders"""
    def column(h):
        m = M3(); m.rings([[(r * math.cos(PI / 3 * k), y, r * math.sin(PI / 3 * k)) for k in range(6)] for r, y in ((.1, .3), (.1, h - 1.3))], caps=False); return m
    def ends(h):
        m = M3(); [m.rings([[(r * math.cos(PI / 3 * k), y, r * math.sin(PI / 3 * k)) for k in range(6)] for r, y in p], caps=False) for p in (((.17, -.02), (.17, .22), (.1, .31)), ((.1, h - 1.31), (.17, h - 1.0), (.17, h - .02)))]; return m
    for a in range(-39, 39):
        i0, i1 = a, a + 1; x = (a + .5) * U
        for k in LINES:
            j0, j1 = int(k - .5), int(k + .5); face = k in (8.5, -10.5)
            t = max(tier(i, j) for i in (i0, i1) for j in (j0, j1))
            if not t or (abs(x) < U and not face and k != -8.5) or (k < -8.5 and abs(a + .5) > 19.6): continue
            for s in range(t): h = TOP[s + 1] - TOP[s]; S.share("yellow", "columns", round(h, 2), lambda h=h: column(h), SITE.place(x, TOP[s], k * U)); S.share("blue", "columns' feet and heads", round(h, 2), lambda h=h: ends(h), SITE.place(x, TOP[s], k * U))
        if abs(a + .5) > 38:
            for k in (-.5, .5):
                for s in range(3): h = TOP[s + 1] - TOP[s]; S.share("yellow", "columns", round(h, 2), lambda h=h: column(h), SITE.place(x, TOP[s], k * U)); S.share("blue", "columns' feet and heads", round(h, 2), lambda h=h: ends(h), SITE.place(x, TOP[s], k * U))
    lattice, soffit = Sheet(), Sheet(); e = U / 2; y0, y1 = -1.0, -.14
    for y in (y0, y1 - .08): [lattice.quad((-e, y + a, c), (e, y + a, c), (e, y + b, d), (-e, y + b, d)) for a, c, b, d in ((0, .05, .08, .05), (0, -.05, .08, -.05), (.08, -.05, .08, .05))]
    for i in range(3): a = -e + U / 3 * i; b = a + U / 3; lattice.strip((a, y0, 0), (b, y1, 0), .06); lattice.strip((a, y1, 0), (b, y0, 0), .06); lattice.strip((b, y0, .01), (b, y1, .01), .07)
    soffit.quad((-e, y0, -.05), (e, y0, -.05), (e, y0, .05), (-e, y0, .05)); span, along = [], []
    for s in (1, 2, 3):
        for i in IB:
            for k in LINES:      # (along the building)
                j = int(k - .5), int(k + .5); B = [b for b in j if tier(i, b) >= s]
                if B and not (abs(i) <= 1 and abs(k) < 8): span.append(SITE.place(i * U, TOP[s], k * U))
        for a in range(-39, 39):
            for j in JB:         # (across it)
                B = [i for i in (a, a + 1) if tier(i, j) >= s]
                if not B or (abs(a + .5) < 1 and abs(j) < 8) or all(open_(i, j, s) for i in B): continue
                along.append(SITE.place((a + .5) * U, TOP[s], j * U, Q))
                if s == 3 and abs(j) <= 1 and abs(a + .5) < 3: along.append(SITE.place((a + .5) * U, TOP[s] - .9, j * U, Q))      # (the nave's under the lead flats: twice as deep)
    S.put("white blue", "girders", lattice, span + along, about="the trellis girders, three feet deep everywhere, so that the same level lines run through the whole building"); S.put("red", "girders' undersides", soffit, span + along)


def floors():
    P = [(-38.5 * U, 8.5 * U), (38.5 * U, 8.5 * U), (38.5 * U, -8.5 * U), (19.5 * U, -8.5 * U), (19.5 * U, -10.5 * U), (-19.5 * U, -10.5 * U), (-19.5 * U, -8.5 * U), (-38.5 * U, -8.5 * U)]
    S.put("boards", "ground floor", slab(P, 0, L0), walked=True, about="the floor of boards laid half an inch apart, for the dust of six million visitors to fall through"); S.air("the hall", P, 0, T3)
    deck = M3(); deck.block(-U / 2, U / 2, -U / 2, U / 2, -.13, 0); at = [(i, j) for i in IB for j in JB if gallery(i, j)]; S.put("boards", "gallery floors", deck, [SITE.place(i * U, G, j * U) for i, j in at], walked=True)
    rail = M3(); q = U / 2; g = Sheet(); rail.block(-q, q, -.04, .04, .96, 1.04); rail.block(-q, q, -.02, .02, .08, .14)
    for n in range(12): u = -q + U * (n + .5) / 12; g.strip((u - .2, .12, 0), (u + .2, .98, 0), .035); g.strip((u + .2, .12, 0), (u - .2, .98, 0), .035); g.strip((u + .305, .0, 0), (u + .305, 1, 0), .03)
    edges = []
    for i, j in at:
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (i + di, j + dj)
            if gallery(*n) or not tier(*n) or (abs(n[0]) in STAIRS and abs(n[1]) in (3, 4)) or tier(*n) < 2: continue
            edges.append(SITE.place((i + di * .495) * U, G, (j + dj * .495) * U, Q if di else 0))
    for a in STAIRS:
        for s in (1, -1):
            for t in (1, -1): stair(s * a, t, edges)
    S.put("mahogany", "railings' handrails", rail, edges); S.put("blue", "railings", g, edges)


def stair(i, t, edges):
    """a double stair in an avenue: two flights to the landing, one on to each gallery, a bridge on either side of these"""
    x, z = i * U, t * 3.5 * U; yl = (L0 + G) / 2; m = M3(); m.block(x - 3.62, x + 3.62, z - 1.2, z + 1.2, yl - .2, yl); S.put("boards", "stairs' landings", m, walked=True)
    p = M3(); [p.lathe([(.09, L0), (.06, .5), (.06, yl - .5), (.11, yl - .2)], 6, x + a, z + b) for a in (-3.5, -1.2, 1.2, 3.5) for b in (-1.05, 1.05)]; S.put("yellow", "stairs' posts", p); r = M3(); g = Sheet()
    def rail(a, b):
        r.beam((*a[:1], yl + 1, a[1]), (b[0], yl + 1, b[1]), .07, .07); n = max(2, round(math.dist(a, b) / .3)); [g.strip((a[0] + (b[0] - a[0]) * k / n, yl, a[1] + (b[1] - a[1]) * k / n), (a[0] + (b[0] - a[0]) * k / n, yl + 1, a[1] + (b[1] - a[1]) * k / n), .035, (0, 0, 1) if a[1] == b[1] else (1, 0, 0)) for k in range(n + 1)]
    for s in (1, -1):
        climb(S, "sabicu", "double stairs", (x + s * 2.44, z - t * 6.8), (0, t), 2.3, L0, yl, 20, .28, "the double stairs, their treads of sabicu wood" if (i, t, s) == (11, 1, 1) else None)
        climb(S, "sabicu", "upper flights", (x, z + s * 1.2), (0, s), 2.3, yl, G, 20, (U - 1.2) / 20); w = U / 2 - 1.24; b = M3(); b.block(-w / 2, w / 2, -U, U, -.13, 0); S.put("boards", "bridges beside the stairs", b, [SITE.place(x + s * (U / 2 - w / 2), G, z)], walked=True)
        for v in (.5, -.5): edges += [SITE.place(x + s * 1.3, G, z + v * U, Q), SITE.place(x + s * (U / 2 - .05), G, z + v * U, Q)]
        rail((x + s * 3.58, z - 1.16), (x + s * 3.58, z + 1.16)); rail((x + s * 1.25, z + t * 1.16), (x + s * 3.58, z + t * 1.16))
    rail((x - 1.22, z - t * 1.16), (x - 1.2, z - t * 1.16)); S.put("mahogany", "landings' handrails", r); S.put("blue", "landings' railings", g)


def panels():
    """the outer walls: three panels to a bay, arches, louvres, cornice and cresting; doors at the entrances and exits"""
    W = U / 3; r = W / 2 - .13
    def bay(h, low):
        m = M3(); s = Sheet(); arch = h - 1.18; sp = arch - r; n = 6; A = [(-r * math.cos(PI * k / n), sp + r * math.sin(PI * k / n)) for k in range(n + 1)]
        for c in (-W, 0, W):
            s.quad((c - W / 2, 0, .07), (c - r, 0, .07), (c - r, sp, .07), (c - W / 2, sp, .07)); s.quad((c + r, 0, .07), (c + W / 2, 0, .07), (c + W / 2, sp, .07), (c + r, sp, .07)); s.quad((c - r, 0, .07), (c - r, 0, -.04), (c - r, sp, -.04), (c - r, sp, .07)); s.quad((c + r, 0, .07), (c + r, 0, -.04), (c + r, sp, -.04), (c + r, sp, .07))
            s.poly([(c - W / 2, sp, .07), (c - r, sp, .07), (c - r, h - .95, .07), (c - W / 2, h - .95, .07)]); s.poly([(c + W / 2, sp, .07), (c + r, sp, .07), (c + r, h - .95, .07), (c + W / 2, h - .95, .07)])
            for (a, b), (d, e) in zip(A, A[1:]): s.quad((c + a, b, .07), (c + d, e, .07), (c + d, h - .95, .07), (c + a, h - .95, .07)); s.quad((c + a, b, .07), (c + d, e, .07), (c + d, e, -.04), (c + a, b, -.04))
        m.block(-U / 2, U / 2, 0, .2, h - .3, h - .02); m.block(-U / 2, U / 2, .0, .13, h - .98, h - .9); return m, s
    def crest():
        s = Sheet(); [s.poly([(u - .1, -.02, .1), (u + .1, -.02, .1), (u + .19, .22, .1), (u, .5, .1), (u - .19, .22, .1)]) for u in (-U / 2 + U / 15 * (k + .5) for k in range(15))]; return s
    post = lambda h: M3().lathe([(.16, 0), (.16, h - .3)], 6, 0, .06)
    def fill(role, name, key, x0, x1, y0, y1, p): S.share(role, name, (key, round(x0, 2), round(x1, 2), round(y0, 2)), lambda: Sheet().quad((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)), p)
    C = crest(); crests = []; flags = []
    for i in range(-38, 39):
        for j in JB:
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                hi, lo = tier(i, j), tier(i + di, j + dj)
                if hi <= lo: continue
                yaw = {(1, 0): Q, (-1, 0): -Q, (0, 1): 0, (0, -1): PI}[di, dj]; c = ((i + di / 2) * U + di * .12, (j + dj / 2) * U + dj * .12)
                for s in range(lo, hi):
                    h = TOP[s + 1] - (TOP[s] if s else 0); y = TOP[s] if s else 0; p = SITE.place(c[0], y, c[1], yaw); k = round(h, 2); doors = () if s else (-W, 0, W) if (i, j, dj) == (0, 8, 1) or (j == 0 and abs(i) == 38) else (0,) if (i, j) in EXITS and (dj if abs(j) in (8, 10) else di) else ()
                    S.share("white", "fronts' arches", k, lambda h=h: bay(h, 0)[1], p); S.share("white blue", "fronts' cornices", k, lambda h=h: bay(h, 0)[0], p); S.share("white blue", "fronts' posts", k, lambda h=h: post(h), SITE.place(c[0] - U / 2 * math.cos(yaw), y, c[1] + U / 2 * math.sin(yaw), yaw))
                    fill("louvre", "louvres over the panels", k, -U / 2, U / 2, h - .9, h - .3, p); crests.append(SITE.place(c[0], TOP[s + 1], c[1], yaw)); a = -U / 2
                    if s: fill("sash", "sashes", k, -U / 2, U / 2, 0, h - .95, p); continue
                    for d in [*doors, None]:
                        b = U / 2 if d is None else d - .95
                        if b - a > .05: fill("louvre", "plinth of louvres", k, a, b, 0, 1.22, p); fill("boarding" if not doors else "sash", "boarding" if not doors else "sashes", k, a, b, 1.22, h - .95, p)
                        if d is None: break
                        fill("sash", "lights over the doors", k, d - .95, d + .95, 2.75, h - .95, p); ca, sa = math.cos(yaw), math.sin(yaw); S.door(c[0] + d * ca, L0, c[1] - d * sa, yaw, 1.9, 2.6)
                        S.share("white", "doorways", 0, lambda: M3().block(-1.03, -.95, -.1, .1, 0, 2.75).block(.95, 1.03, -.1, .1, 0, 2.75).block(-1.03, 1.03, -.1, .1, 2.75, 2.85), SITE.place(c[0] + d * ca, 0, c[1] - d * sa, yaw)); S.share("stone", "doorsteps", 0, lambda: M3().block(-1.2, 1.2, .1, .9, 0, .12), SITE.place(c[0] + d * ca, 0, c[1] - d * sa, yaw)); a = d + .95
                if hi > 1 and (i + j) % 2 == 0: flags.append(SITE.place(c[0], TOP[hi], c[1], (i * 7 + j) % 3 * .2))
    S.put("blue", "crestings", C, crests); S.put("white", "flagstaffs", M3().lathe([(.05, -.3), (.03, 5.2)], 4), flags, about="a flag of every nation on the roofs"); f = Sheet(); f.quad((.03, 3.9, 0), (1.9, 3.8, .25), (1.9, 4.9, .25), (.03, 5.05, 0))
    for n, r_ in enumerate(("red", "white", "blue", "flag yellow", "flag green")): S.put(r_, f"flags {r_}", f, flags[n::5], cantilever=True)


def roofs():
    g = Sheet(); gut = Bars(.13, .12); rise = U / 6 / 2.5; w = U / 6
    def run(x0, x1, z, y):
        """one ridge and its two slopes, hipped ends"""
        for s in (1, -1): g.quad((x0, y, z + s * w), (x1, y, z + s * w), (x1, y + rise, z), (x0, y + rise, z))
        for x in (x0, x1): g.poly([(x, y, z - w), (x, y, z + w), (x, y + rise, z)])
    for j in JB:
        X = [(-38.5, -2.5), (2.5, 38.5)] if j >= -8 else [(-19.5, 19.5)]; y = TOP[1 if j < -8 else 3 if abs(j) <= 2 else 2 if abs(j) <= 5 else 1] + .02
        for x0, x1 in X:
            for k in (-1, 0, 1): run(x0 * U, x1 * U, j * U + k * U / 3, y); gut.line((x0 * U, y - .06, j * U + k * U / 3 + w), (x1 * U, y - .06, j * U + k * U / 3 + w))
    S.put("roof glass", "ridge and furrow roofs", g, about="the ridge-and-furrow roof: 293,655 panes, each 49 inches by 10"); S.put("white", "Paxton's gutters", gut)
    b = M3(); [b.block(*sorted((s * (R + .12), s * 2.5 * U)), -8.5 * U, 8.5 * U, T3 + .02, T3 + .14) for s in (1, -1)]; S.put("lead", "lead flats", b)
    v, ribs, tie = Sheet(), M3(), Bars(.1); N = 20; A = [PI * k / N for k in range(N + 1)]; q = lambda a, r, z: (-r * math.cos(a), SPRING + r * math.sin(a), z)
    for k in range(51):
        z = -8.5 * U + U / 3 * (k + .5)
        for a, c in zip(A, A[1:]): [v.quad(q(a, R + .02, z + s * w), q(c, R + .02, z + s * w), q(c, R + rise, z), q(a, R + rise, z)) for s in (1, -1)]
    S.put("roof glass", "transept's vault", v, about="the barrel over the transept, 108 feet high, raised so that the elms of the park could stay standing under it")
    for k in range(18): z = (-8.5 + k) * U; z = max(-8.5 * U + .12, min(8.5 * U - .12, z)); ribs.rings([[q(a, r, z + d) for r, d in ((R, -.1), (R - .46, -.1), (R - .46, .1), (R, .1))] for a in A])
    S.put("white blue", "transept's ribs", ribs); [tie.line(q(a, R - .05, -8.5 * U), q(a, R - .05, 8.5 * U)) for a in A[1:-1:2]]; S.put("white", "transept's purlins", tie); l = Sheet(); [l.quad((s * R, T3, -8.5 * U), (s * R, T3, 8.5 * U), (s * R, SPRING, 8.5 * U), (s * R, SPRING, -8.5 * U)) for s in (1, -1)]; S.put("louvre", "louvres at the springing", l)
    p, f = Sheet(), M3(); H = lambda a, r: (-r * math.cos(a), SPRING + r * math.sin(a)); p.poly([(*H(a, R - .05), 0) for a in A])
    for k in range(1, 16): a = PI * k / 16; f.beam((*H(a, 1.3), 0), (*H(a, R - .1), 0), .12, .16)
    for r in (1.3, 4.6, 8.0, R - .12): tube(f, [(*H(a, r), 0) for a in A], .1, 4, up=(0, 0, 1))
    for k in range(16): a = PI * (k + .5) / 16; c = H(a, R - 1.5); tube(f, [(c[0] + .9 * math.cos(t), c[1] + .9 * math.sin(t), 0) for t in (2 * PI * i / 10 for i in range(11))], .06, 4, up=(0, 0, 1))
    f.block(-R, R, -.14, .14, SPRING - .25, SPRING + .1); f.block(-R, R, -.12, .12, T3 - .02, T3 + .3); [f.block(-R + U / 3 * k - .07, -R + U / 3 * k + .07, -.1, .1, T3, SPRING) for k in range(1, 9)]
    ends = [SITE.place(0, 0, 8.5 * U + .05), SITE.place(0, 0, -8.5 * U - .05, PI)]; S.put("sash", "transept's end lights", p, ends); S.put("white blue", "transept's fan tracery", f, ends); d = Sheet(); d.quad((-R, T3, 0), (R, T3, 0), (R, SPRING, 0), (-R, SPRING, 0)); S.put("louvre", "louvres under the fans", d, ends)
    c = Sheet(); [c.poly([(k, 0, 0), (k + .5, 0, 0), (k + .25, 1, 0)]) for k in (-R + .5 * i for i in range(44))]


def fountain():
    """Osler's fountain of cut crystal, 27 feet high, in its basin in the middle of the crossing"""
    b = M3(); b.lathe([(4.1, L0), (4.1, L0 + .5), (3.75, L0 + .55), (3.7, L0 + .2)], 32); S.put("stone", "fountain's basin", b); S.put("water", "fountain's water", slab(circle(0, 0, 3.72, 32), L0 + .02, L0 + .42)); y = L0 + .1; g = M3()
    g.lathe([(1.0, y), (.85, y + .9), (.5, y + 1.3), (.55, y + 2.2), (1.55, y + 2.9), (1.6, y + 3.05), (.4, y + 3.1), (.33, y + 4.6), (1.0, y + 5.1), (1.05, y + 5.2), (.27, y + 5.25), (.2, y + 6.5), (.55, y + 6.85), (.58, y + 6.95), (.14, y + 7.0), (.12, y + 7.6), (.26, y + 7.8), (.02, y + 8.2)], 20)
    for k in range(8): a = PI / 4 * k; g.lathe([(.22, y), (.14, y + .5), (.1, y + 2.6), (.16, y + 2.95)], 6, 1.15 * math.cos(a), 1.15 * math.sin(a))
    S.put("crystal", "crystal fountain", g, about="the crystal fountain of F. & C. Osler: four tons of pure cut glass, where everybody met"); j = M3(); [tube(j, [((1.5 + t * 1.6) * math.cos(a), y + 2.95 + .5 * t - 3.3 * t * t, (1.5 + t * 1.6) * math.sin(a)) for t in (k / 6 for k in range(7))], .035, 4) for a in (PI / 6 * k for k in range(12))]; S.put("jet", "fountain's jets", j)


def exhibits():
    """a few of the hundred thousand things shown: sculpture down the nave, counters in the avenues, carpets over the galleries' rails, machines in the north"""
    S.after("crestings", "flagstaffs", "flags", "carpets over the rails"); X = [s * (8 + 5.5 * k) * U / 1.5 for s in (1, -1) for k in range(9)]; X = [x for x in X if abs(x) < 37 * U]; plinth = M3(); plinth.block(-.9, .9, -.9, .9, 0, .25); plinth.block(-.75, .75, -.75, .75, .25, 1.35); plinth.block(-.85, .85, -.85, .85, 1.35, 1.5); S.put("crimson", "statues' plinths", plinth, [SITE.place(x, L0, 0) for x in X])
    for k, x in enumerate(X): S.part(f"nave statue {k + 1}", statue((x, L0 + 1.5, 0), kind="woman" if k % 2 else "man", pose=("contrapposto", "orator", "stand", "offering", "aloft", "pensive")[k % 6] if k % 6 != 5 else "contrapposto", style="greek", stone="marble" if k % 3 else "bronze", scale=1.35, seed=1851 + k, face=Q if x < 0 else -Q), "sculpture down the middle of the nave" if not k else None)
    c = M3(); c.block(-2.4, 2.4, -.7, .7, 0, .9); top = M3(); top.block(-2.45, 2.45, -.75, .75, .9, .96); case = Sheet(); [case.quad((a, .96, b), (c_, .96, d), (c_, 1.9, d), (a, 1.9, b)) for a, b, c_, d in ((-2.3, -.6, 2.3, -.6), (2.3, -.6, 2.3, .6), (2.3, .6, -2.3, .6), (-2.3, .6, -2.3, -.6))]; case.quad((-2.3, 1.9, -.6), (2.3, 1.9, -.6), (2.3, 1.9, .6), (-2.3, 1.9, .6))
    wares = M3(); [wares.lathe([(.1, .96), (.16, 1.1), (.07, 1.3), (.13, 1.4 + .1 * (k % 3))], 6, -1.9 + .63 * k, .1 * (-1) ** k) for k in range(7)]
    P = [SITE.place(s * (4 + 2 * k) * U, L0, t * z * U) for s in (1, -1) for t in (1, -1) for z in (3.5, 6.5) for k in range(17) if z == 6.5 or 4 + 2 * k not in (*STAIRS, *[q + d for q in STAIRS for d in (-1, 1)])]
    S.put("crimson", "counters", c, P, about="the stands, draped in Turkey red"); S.put("mahogany", "counters' tops", top, P); S.put("case glass", "show cases", case, P); S.put("brass", "wares in the cases", wares, P[::2]); S.put("porcelain", "china in the cases", wares, P[1::2])
    h = Sheet(); h.quad((-1.5, -2.6, 0), (1.5, -2.6, 0), (1.5, .98, 0), (-1.5, .98, 0)); hang = [SITE.place(s * i * U, G, t * 1.48 * U, 0) for s in (1, -1) for t in (1, -1) for i in range(4, 37, 3)]; [S.put(f"carpet {n}", f"carpets over the rails {n}", h, hang[n::3]) for n in range(3)]
    N = lambda k: ((-17 + k * 2.6) * U, L0, -9.5 * U, 0)
    for nm, it, ks in (("printing presses", "furniture/printing-press", (0, 6)), ("spinning jennies", "furniture/spinning-jenny", (1, 4, 7)), ("spinning wheels", "furniture/spinning-wheel", (2, 8)), ("looms", "furniture/floor-loom", (3, 9)), ("workbenches", "furniture/workbench", (5, 10, 12)), ("pianos", "furniture/upright-piano", (11,))): S.item(nm, it, [N(k) for k in ks])
    S.item("benches", "furniture/bench", [(s * (5 + 3 * k) * U, L0, t * 1.2 * U, 0 if t < 0 else PI) for s in (1, -1) for t in (1, -1) for k in range(11)]); S.item("palms in pots", "tools/flowerpot", [(s * (4.5 + 3 * k) * U, L0, t * 1.25 * U, k) for s in (1, -1) for t in (1, -1) for k in range(11)], params={"plant": "items/flowers/rose"})
    S.part("elms", {"type": "marker", "role": "plant", "at": [[x, L0, z, a] for x, z, a in ((-4.5, -44, .3), (4.2, -52, 1.9), (0, -36, 4.1), (4.8, 40, 2.2), (-4.6, 49, 5.0))], "data": {"kind": "tree", "species": "elm", "seed": 51, "height": 19}}, "the park's old elms, which Parliament would not see felled: the transept was vaulted over them")
    e = M3(); [e.lathe([(1.5, L0), (1.5, L0 + .35), (1.35, L0 + .35), (1.3, L0 + .2)], 16, x, z) for x, z in ((-4.5, -44), (4.2, -52), (0, -36), (4.8, 40), (-4.6, 49))]; S.put("stone", "kerbs round the elms", e); S.put("earth", "earth round the elms", M3().lathe([(1.32, 0), (1.32, .25)], 16), [SITE.place(x, L0, z) for x, z in ((-4.5, -44), (4.2, -52), (0, -36), (4.8, 40), (-4.6, 49))])


add_patterns("materials", {"exhibition sash": {"size": [2.032, 2.49], "palette": ["#b9cfd3", "#c9dade", "#f4f5f0"], "ground": 0, "res": 1024, "_about": "Chance's sheet glass of 1851 in its sash bars: panes 10 inches wide and 49 long (slots: glass, its sheen, the bars; code/tools/archgen/crystal_palace.py)",
    "layers": [{"field": "cloud", "colors": [0, 1], "freq": .8, "amount": .6}, {"shape": "rect", "w": .03, "h": 2.49, "fill": 2, "grid": [8, 1]}, {"shape": "rect", "w": 2.032, "h": .02, "fill": 2, "grid": [1, 2]}]},
    "louvre blades": {"size": [1.2192, .6], "palette": ["#dfe5e4", "#9db0b6", "#f6f6f1"], "ground": 0, "_about": "a ventilating frame of bent iron blades on pivots (slots: blade, the shade under it, the frame; code/tools/archgen/crystal_palace.py)", "layers": [{"shape": "rect", "w": 1.2192, "h": .05, "fill": 1, "grid": [1, 4]}, {"shape": "vband", "w": .06, "fill": 2, "at": [0, 0]}]}})
GLASS = lambda o, **k: {"pattern": "materials/exhibition sash", "opacity": o, "moss": False, **k}
PAINT = {"white": ("#f1f1ea", "#dcdfda"), "white blue": ("#c3d6e2", "#a9c2d2"), "blue": ("#5b8fc0", "#4a7aa8"), "yellow": ("#e7c763", "#d3b04c"), "red": ("#c2402f", "#a83426"), "flag yellow": ("#e2b93c", "#c9a02e"), "flag green": ("#3f8a55", "#347347"), "mahogany": ("#6e3524", "#5a2a1c"),
         "boards": {"pattern": "timber/boards", "palette": "pine"}, "sabicu": {"pattern": "timber/boards", "palette": "mahogany"}, "boarding": {"pattern": "timber/boards", "palette": ["#cfdde2", "#c3d3da", "#a9bdc6", "#dfe8ea"], "turn": 90}, "louvre": {"pattern": "materials/louvre blades"}, "sash": GLASS(.42), "roof glass": GLASS(.36), "lead": {"pattern": "roofs/sheet metal", "palette": "lead"},
         "stone": ("#d9d4c6", "#c6c0b0"), "water": ("#6d95a0", "#5d838e"), "jet": {"pattern": "materials/paint", "palette": ["#e9f1f3", "#dbe7ea", "#f2f7f8", "#cfdde1"], "opacity": .5, "moss": False}, "crystal": {"pattern": "materials/paint", "palette": ["#dcecf0", "#c6dfe6", "#f4fafb", "#b2d0da"], "opacity": .6, "moss": False}, "crimson": ("#9c2430", "#821c27"),
         "case glass": {"pattern": "materials/paint", "palette": ["#d3e0e3", "#c3d4d8", "#e2ebec", "#b2c6cb"], "opacity": .22, "moss": False}, "brass": {"pattern": "materials/metal", "palette": "brass"}, "porcelain": ("#eef1f4", "#5f7fb4"), "earth": ("#5a4632", "#4a3928"), "carpet 0": {"pattern": "carpets/herati", "palette": "carpet-red"}, "carpet 1": {"pattern": "carpets/kilim", "palette": "kilim"}, "carpet 2": {"pattern": "carpets/herati", "palette": "carpet-blue"}}
ABOUT = ("THE CRYSTAL PALACE, Hyde Park, London: Joseph Paxton's hall of iron, timber and glass for the Great Exhibition of 1851, put up in under nine months from parts made by machine, every one a fraction of 24 feet. Three steps of glass wall, 563 m long, "
         "a nave from end to end and a vaulted transept across it over the park's own elms; inside, trellis girders on slender columns painted blue, yellow and red, four lines of galleries reached by double stairs, and at the crossing the crystal fountain. "
         "It was taken down in 1852 and rebuilt, larger, at Sydenham. Measures and what is estimated: code/tools/archgen/crystal_palace.py")

if __name__ == "__main__":
    floors(); frame(); panels(); roofs(); fountain(); exhibits()
    S.write(ABOUT, PAINT, look={"style": "classical", "color": "#dfe6e6", "accent": "#b9c9d0"}, railing={"type": "iron"}, era="1851", region="Britain", signature=["transept's vault", "ridge and furrow roofs", "crystal fountain"])
