"""pisa_square.py -- THE BAPTISTERY AND THE CAMPOSANTO of Pisa's Square of Miracles (2026-12-31), for pisa.py. `add(name, part)`; the
cathedral's frame (+z west, +x south).
MEASURED (Wikipedia): the Baptistery 54.86 m high, 34.13 m across, 107.24 m round; twelve supports within; Nicola Pisano's pulpit of 1260. WELL KNOWN: round
arches below, a Gothic loggia under gables above; a cone within the dome that stands out through its top; the Camposanto a long cloister of 43 arcades, traceried
to the grass. ESTIMATED: the storeys' heights, the Camposanto's 126 by 44 m, the walks."""
import math
from kit import at, r4
from close import cloister
RD, PT = {"profile": "semicircular"}, {"profile": "pointed", "spread": .5}


def baptistery(add, x, z):
    """the round Baptistery (Diotisalvi, 1152; Nicola and Giovanni Pisano, to 1363)"""
    R, T = 17.05, 2.4; H1, H2, H3 = 11.6, 8.4, 9.6; pl = [at(x, 0, z)]; Y2, Y3, YD = H1, H1 + H2, H1 + H2 + H3; N = 20; RI = R - T; say = lambda s: {"_about": s}
    ring = lambda ro, ri, y, h, n=N, **kw: {"type": "ring", "count": n, "rOuter": r4(ro), "rInner": r4(ri), "y": r4(y), "height": r4(h), "place": pl, **kw}
    band = lambda h: [{"y": r4(h - .6), "h": .6, "out": .4, "profile": "band"}]; op = lambda w, s, sp, head=RD, **kw: {"width": w, "sill": s, "springing": sp, "head": head, **kw}; doors = [0, 5, 10, 15]; rest = [k for k in range(N) if k not in doors]
    add("baptistery skin", {**ring(R, R - .45, 0, H1), "opening": op(3.9, 0, 7.4), "glass": False, "courses": band(H1), **say("THE BAPTISTERY, the largest in Italy: its foot of twenty round arches on engaged columns, like the cathedral's and the tower's")})
    add("baptistery wall", {**ring(R - .45, RI, 0, H1), "at": rest, "opening": op(.9, 4.2, 6.6)}); add("baptistery doors", {**ring(R - .45, RI, 0, H1), "at": doors, "opening": op(2.6, 0, 5.2), "glass": False, **say("four doors, the richest toward the cathedral")})
    col = lambda r, n, rad, h, y, off: {"type": "colonnade", "plan": "round", "radius": r4(r), "count": n, "columnR": rad, "height": r4(h), "order": "corinthian", "sides": 8, "at": [at(x, y, z, off)]}
    add("baptistery columns", col(R + .05, N, .36, 7.4, 0, math.pi / N))
    M = 60; add("baptistery loggia", {**ring(R - .1, R - .5, Y2, 4.6, M), "opening": op(1.2, 0, 2.9), "glass": False, **say("THE LOGGIA, sixty little arches, under Nicola and Giovanni Pisano's gables and pinnacles")}); add("baptistery loggia columns", col(R - .3, M, .15, 2.9, Y2, math.pi / M))
    add("baptistery loggia wall", {**ring(R - 1.7, RI, Y2, H2), "opening": op(1.1, 4.9, 6.6, PT)}); add("baptistery loggia floor", {**ring(R - .45, R - 1.72, Y2 - .02, .3), "solid": True}); add("baptistery loggia roof", {**ring(R - .1, R - 1.72, Y2 + 4.6, .35), "solid": True})
    t = [2 * math.pi * k / N for k in range(N)]; rim = lambda r, off, y: [at(x + r * math.sin(a + off), r4(y), z + r * math.cos(a + off), a + off) for a in t]
    gable = lambda w, h: {"type": "screen", "outline": [[-w / 2, 0], [w / 2, 0], [w / 2, .5], [0, h], [-w / 2, .5]], "t": .35}
    add("baptistery gables", {**gable(3.9, 4.4), "at": rim(R - .45, 0, Y2 + 4.9), **say("a steep gable over every pair of arches, saints and prophets in them")}); pin = lambda w, h, s, pts: {"type": "component", "use": "components/pinnacle", "params": {"w": w, "h": h, "s": s}, "at": pts}
    add("baptistery pinnacles", pin(.85, 1.8, 3.2, rim(R - .45, math.pi / N, Y2 + 4.9)))
    add("baptistery upper wall", {**ring(R - 1.7, RI, Y3, H3), "opening": op(1.7, 1.2, 4.4, PT, tracery=2), "courses": band(H3), **say("the clerestory, a window of two lights in every bay")}); add("baptistery upper gables", {**gable(3.4, 3.4), "at": rim(R - 1.5, 0, Y3 + 5.6)}); add("baptistery upper pinnacles", pin(.7, 1.4, 2.4, rim(R - 1.45, math.pi / N, Y3 + 5.4)))
    # the dome: a half ball, and out of it the cone of the first roof (54.86 m to the figure of the Baptist)
    RO = R - 1.5; add("baptistery dome", {"type": "dome", "radius": r4(RO), "thickness": .6, "sides": 40, "head": {"profile": "semicircular"}, "at": [at(x, YD, z)], **say("THE DOME of 1363, half under lead and half under tiles: the lead looks to the sea")})
    y0 = YD + RO - 1.2; add("baptistery cone", {"type": "loft", "axis": "y", "sides": 12, "smooth": 0, "sections": [{"s": s, "u": 0, "v": 0, "a": a, "b": a, "n": 2} for s, a in ((0, 4.6), (1.7, 4.2), (1.72, 4.5), (2.1, 4.5), (2.12, 3.9), (8.2, 1.5), (8.3, 1.75), (8.7, 1.75))], "at": [at(x, r4(y0), z)], **say("the cone within the dome comes out through its top")})
    add("baptistery cone cap", {"type": "dome", "radius": 1.6, "thickness": 0, "sides": 12, "head": {"profile": "semicircular"}, "at": [at(x, r4(y0 + 8.68), z)]})
    # inside: twelve supports, eight columns and four piers, a gallery over them, the cone's foot, the font and the pulpit
    RA = 9.6; K = 12; add("baptistery floor", {"type": "prism", "plan": {"sides": 40, "radius": r4(RI + .1)}, "height": .15, "walked": True, "flatRoof": True, "railing": False, "at": [at(x, 0, z)]})
    add("baptistery arcade", {**ring(RA, RA - 1.1, 0, H1 - .3, K), "opening": op(3.5, 0, 7.2), "glass": False, **say("within: twelve supports in a ring, tall striped arches on them; a voice sung here answers itself")})
    add("baptistery gallery floor", {**ring(RI + .1, RA - 1.1, H1 - .3, .5, K), "solid": True}); add("baptistery gallery", {**ring(RA, RA - .9, H1 + .2, H2 + H3 - .4, K), "opening": op(3.3, 0, 5.2), "glass": False})
    add("baptistery inner cone", {"type": "dome", "radius": r4(RA + .1), "thickness": .4, "sides": 12, "cap": False, "head": {"profile": "trigonal", "rise": 13.6}, "at": [at(x, YD - .2, z)], **say("the cone, twelve-sided, that roofed the Baptistery first")})
    add("baptistery font step", {"type": "prism", "plan": {"sides": 8, "radius": 3.6}, "height": .35, "flatRoof": True, "railing": False, "at": [at(x, .14, z)]}); add("baptistery font", {"type": "prism", "plan": {"sides": 8, "radius": 2.3, "well": {"radius": 1.8, "sides": 8}}, "height": 1.0, "flatRoof": True, "railing": False, "at": [at(x, .48, z)], **say("the font of Guido da Como (1246), eight-sided, large enough to stand in")})
    px, pz = x + 5.2, z - 4.2; add("baptistery pulpit", {"type": "prism", "plan": {"sides": 6, "radius": 1.7}, "height": 1.35, "flatRoof": True, "railing": False, "at": [at(px, 3.0, pz)], **say("NICOLA PISANO'S PULPIT (1260), six-sided on seven columns, where Italian sculpture begins again")}); add("baptistery pulpit columns", {"type": "column", "radius": .13, "height": 2.95, "sides": 10, "at": [at(px, .12, pz), *(at(px + 1.4 * math.sin(math.pi / 3 * k + math.pi / 6), .12, pz + 1.4 * math.cos(math.pi / 3 * k + math.pi / 6)) for k in range(6))]})
    for i, (y, h) in enumerate(((.15, H1 - .5), (H1 + .2, H2 + H3 - .3))): add(f"baptistery air {i + 1}", {"type": "interior", "plan": {"sides": N, "radius": r4(RI)}, "height": r4(h), "at": [at(x, y, z)]})


def camposanto(add, x, z):
    """the CAMPOSANTO (Giovanni di Simone, 1278-1464), the cloister of the dead north of the cathedral"""
    cloister(add, x, z, 44.0, 126.0, walk=9.6, h=8.2, bay=5.2, door=[(1, 26), (1, -26)], wall=1.4, head=RD, tracery=4, name="camposanto", about="THE CAMPOSANTO, the last built of the square's four: a long cloister round earth brought, they say, from Golgotha")
    n = 43; step = 124.0 / n; f = x + 22.0
    add("camposanto blind arcade", {"type": "wall", "width": 124.0, "height": 10.2, "thickness": .35, "openings": [{"at": r4(step * (k + .5)), "width": r4(step - .55), "sill": 0, "springing": 7.2, "head": RD, "glass": False} for k in range(n)], "at": [at(f + .35, 0, z, math.pi / 2)], "_about": "forty-three blind arches of white marble toward the cathedral"})
