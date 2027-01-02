#!/usr/bin/env python3
"""THE SIEGESSAEULE, Berlin (Johann Heinrich Strack, 1864-73; moved to the Grosser Stern and raised by a fourth drum in 1938-39).   python3 code/tools/archgen/siegessaeule.py

THE FRAME: the column's axis at x = z = 0, +z the side with the door, y 0 the round place.
PUBLISHED (kauperts.de, visitberlin.de, the Bundestag's paper of 2011): 66.9 m in all; the base 25.3 m square at its foot and 7.2 m high; the hall of columns 15.7 m across; the platform at 50.66 m; the Victoria 8.32 m high,
35 tonnes of gilded bronze (Friedrich Drake); four drums of sandstone with gilded gun barrels taken from the Danes, the Austrians and the French. MEASURED: the round steps, 59 m across ((c) OpenStreetMap contributors, ODbL 1.0).
ESTIMATED: the drums' widths and heights, the hall's storey, the steps, the stair inside (285 steps in one newel here), the base's room. The reliefs are marching columns of soldiers, not copies of the four bronzes; the mosaic in the hall is not Anton von Werner's.
NOT BUILT: the four little temples at the edge of the place and the tunnels that lead in from them: here one enters by a door in the base."""
import math, random
from aachen_kit import PI, SITE, M3, Buf, r4, slab
from eastern_domes import climb
from lettering import raised
from nabataean import eagle
from relief import oval, rect, relief, scaled
from stage import Bars, Stage
from statuary import FACE_PZ, statue

S = Stage("siegessaeule", "Siegessäule, Berlin")
Y0, YB, YH, YS, YP, YV = .6, 2.2, 7.8, 16.2, 50.66, 56.2           # the place's steps, the base's foot, the hall, the shaft, the platform, the Victoria's feet
HB, RH, RM, RC = 9.4, 7.85, 4.35, 1.95                                # half the base; the hall's columns' plinth, its mosaic wall, the stair's core
circle = lambda r, n=72, t=0: [(r * math.cos(2 * PI * (i + t) / n), r * math.sin(2 * PI * (i + t) / n)) for i in range(n)]
OCT = [(RC * math.cos(PI / 4 * (i + .5)), RC * math.sin(PI / 4 * (i + .5))) for i in range(8)]
T4 = [SITE.place(0, 0, 0, PI / 2 * k) for k in range(4)]


def foot():
    for k in range(4): S.put("paving", "round steps", slab(circle(29.5 - .5 * k), .15 * k - (.1 if k else .3), .15 * (k + 1)), walked=True, about="the round steps of 1938-39 in the middle of the Grosser Stern" if k == 0 else None)
    for k in range(10):
        a = 12.65 - .3 * k; P = [(-a, -a), (a, -a), (a, a), (-a, a)]; S.put("granite", "base steps", slab(P, Y0 - .02 if k == 0 else Y0 + .16 * k - .06, Y0 + .16 * (k + 1)), walked=True)


def base():
    S.add("granite", "base", {"type": "enclosure", "plan": {"rect": [2 * HB, 2 * HB]}, "thickness": 1.5, "height": r4(YH - .35 - YB), "interior": True, "glass": False, "openings": [], "faces": {"0": [{"at": 0, "width": 1.9, "sill": 0, "springing": 3.0, "head": {"profile": "flat"}, "glass": False}]}}, "THE BASE of polished red granite", [[0, YB, 0, 0]])
    S.put("floor", "hall's floor", slab([(-HB, -HB), (HB, -HB), (HB, HB), (-HB, HB)], YH - .35, YH, [[(x * .97, z * .97) for x, z in OCT][::-1]]), walked=True); S.door(0, YB, HB - .2, 0, 1.9, 3.0)
    m = M3()
    for y0, y1, d in ((YB, YB + .9, .22), (YB + .9, YB + 1.05, .12), (YH - .75, YH - .5, .1), (YH - .5, YH - .34, .28)):
        for s, (x0, x1) in [(k, r) for k in range(4) for r in (((-HB - d, -1.15), (1.15, HB + d)) if k == 0 and y0 < 4 else ((-HB - d, HB + d),))]: c, n = math.cos(PI / 2 * s), math.sin(PI / 2 * s); m.tris(*(lambda V: (V, [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0)]))([(x * c + z * n, y, -x * n + z * c) for y in (y0, y1) for x, z in ((x0, HB - .1), (x1, HB - .1), (x1, HB + d), (x0, HB + d))]))
    S.put("granite", "base mouldings", m)
    for w, c in ((5.6, -5.0), (5.6, 5.0)): S.put("bronze dark", "relief grounds", M3().block(c - w / 2, c + w / 2, HB - .05, HB + .05, YB + 1.5, YB + 3.6), [T4[0]], about="the bronze reliefs of three wars and the army's entry into Berlin: taken down in 1945 and sent to Paris, back since 1987")
    S.put("bronze dark", "relief grounds", M3().block(-7.8, 7.8, HB - .05, HB + .05, YB + 1.5, YB + 3.6), T4[1:])
    man = relief((rect(-.13, 0, -.02, .5, .05), .05), (rect(.05, 0, .17, .5, -.05), .07), (rect(-.15, .46, .15, .84), .1), (rect(-.19, .5, -.1, .82), .12), (oval(0, .91, .07, .09), .11), (rect(-.09, .93, .09, .97), .13), (rect(-.01, .97, .01, 1.05), .1), (rect(.08, .55, .11, 1.25, .1), .13))
    rider = relief((rect(-.5, .35, .42, .72), .1), (rect(-.45, 0, -.37, .4), .06), (rect(-.28, 0, -.2, .4, .06), .09), (rect(.2, 0, .28, .4, -.08), .06), (rect(.33, 0, .41, .4, .05), .09), (rect(.34, .6, .52, 1.02, .12), .09), (oval(.66, .98, .15, .08), .1), (rect(-.1, .66, .14, 1.12), .13), (oval(.03, 1.2, .07, .09), .13), (rect(-.06, 1.22, .12, 1.26), .15), (rect(-.02, .4, .09, .72), .15))
    D = random.Random(1871); M, H = [], []
    for k in range(4):
        x = -7.4
        while x < 7.5:
            horse = D.random() < .22; w = 1.25 if horse else .46
            if k or abs(x + w / 2) > 2.5 and abs(x + w / 2) < 7.5: (H if horse else M).append([*map(r4, ((x + w / 2) * math.cos(PI / 2 * k) + (HB + .05) * math.sin(PI / 2 * k), YB + 1.58 + D.uniform(0, .06), -(x + w / 2) * math.sin(PI / 2 * k) + (HB + .05) * math.cos(PI / 2 * k))), r4(PI / 2 * k)])
            x += w
    S.put("bronze dark", "reliefs, men", scaled(man, 1.55), M); S.put("bronze dark", "reliefs, riders", scaled(rider, 1.45), H)
    S.part("inscription", raised("DAS DANKBARE VATERLAND", .42, YH - 1.5, HB + .005, width=12.6), "THE GRATEFUL FATHERLAND TO THE VICTORIOUS ARMY"); S.part("inscription 2", raised("DEM SIEGREICHEN HEERE", .24, YH - 1.9, HB + .005, width=7.0)); S.role["gold"] += ["inscription", "inscription 2"]


def hall():
    """the round hall of sixteen columns, the mosaic behind them"""
    R = RH - .75; h = YS - 1.9 - YH - .5; c = M3(); c.lathe([(.66, 0), (.66, .14), (.56, .22), (.62, .34), (.5, .46), (.5, 2.2), (.44, h - .62)], 20); cap = M3(); cap.lathe([(.46, h - .64), (.5, h - .58), (.44, h - .5), (.46, h - .3), (.68, h - .08)], 20); cap.box(0, 0, 1.3, 1.3, h - .1, h)
    P = [SITE.place(R * math.sin(a), YH + .5, R * math.cos(a), a) for a in (2 * PI * (k + .5) / 16 for k in range(16))]
    S.put("granite", "hall's columns", c, P, about="sixteen columns of red granite round the hall"); S.put("bronze", "hall's capitals", cap, P)
    S.put("granite", "hall's plinth", slab(circle(RH), YH - .01, YH + .25, [circle(R - .95)[::-1]]), walked=True); S.put("granite", "hall's plinth", slab(circle(RH - .12), YH + .24, YH + .5, [circle(R - .7)[::-1]]), walked=True)
    w = Buf(); n = 48; y1 = YS - 1.9; q = lambda r, y, i: (r * math.sin(2 * PI * i / n), y, r * math.cos(2 * PI * i / n)); door = lambda i: i in (0, n - 1); hd = YH + 2.7
    for i in range(n):
        lo = hd if door(i) else YH - .01; m = 2 * PI * (i + .5) / n; N = (math.sin(m), 0, math.cos(m))
        for r, s in ((RM, 1), (RM - .55, -1)): w.poly([q(r, lo, i), q(r, lo, i + 1), q(r, y1, i + 1), q(r, y1, i)], (N[0] * s, 0, N[2] * s))
        if door(i): w.poly([q(RM, lo, i), q(RM, lo, i + 1), q(RM - .55, lo, i + 1), q(RM - .55, lo, i)], (0, -1, 0))
    for i, s in ((1, -1), (n - 1, 1)): w.poly([q(RM, YH, i), q(RM - .55, YH, i), q(RM - .55, hd, i), q(RM, hd, i)], (s, 0, 0))
    S.put("mosaic", "mosaic wall", w, about="THE MOSAIC of the founding of the empire, in Venetian glass (the real one after Anton von Werner's cartoons)")
    e = M3(); e.rings([[(r * math.cos(2 * PI * i / 64), y, r * math.sin(2 * PI * i / 64)) for i in range(64)] for r, y in ((R - .55, y1), (R + .55, y1), (R + .55, y1 + .5), (R + .62, y1 + .55), (R + .62, y1 + 1.15), (R + .8, y1 + 1.25), (R + 1.05, y1 + 1.5), (R + 1.05, y1 + 1.7), (R + .5, y1 + 1.9), (3.0, y1 + 2.0), (1.96, y1 + 2.0), (1.96, y1))], loop=True); S.put("sandstone", "hall's entablature", e, about="the entablature and the hall's ceiling"); 
    g = M3().box(0, 0, .5, .09, y1 + .68, y1 + 1.02); S.put("gold", "frieze bosses", g, [SITE.place((R + .62) * math.sin(a), 0, (R + .62) * math.cos(a), a) for a in (2 * PI * k / 32 for k in range(32))])


def shaft():
    """four drums, a little narrower each, fluted; in the flutes stand the gilded barrels"""
    n = 20; top = 47.0; H = (top - YS) / 4; rad = lambda y: 3.25 - .75 * (y - YS) / (top - YS); drum, band, leaf = M3(), M3(), M3()
    def flute(r, y, d=.3): return [(q * math.sin(2 * PI * (i + f) / n), y, q * math.cos(2 * PI * (i + f) / n)) for i in range(n) for f, q in ((0, r - d), (.16, r - d * .8), (.3, r - d * .3), (.4, r), (.6, r), (.7, r - d * .3), (.84, r - d * .8))]
    for k in range(4):
        a, b = YS + H * k, YS + H * (k + 1); ra, rb = rad(a), rad(b); drum.lathe([(ra, a - (.02 if k == 0 else 0)), (ra, a + .8)], 60); drum.rings([flute(ra, a + .79), flute(rb, b - .85)]); drum.lathe([(rb, b - .86), (rb, b)], 60)
        band.lathe([(rb - .1, b - .75), (rb + .1, b - .7), (rb + .16, b - .5), (rb + .16, b - .3), (rb + .1, b - .1), (rb - .1, b - .05)], 60)
        N = 3 * n
        for i in range(N):       # a garland of laurel round each drum's head
            t = 2 * PI * i / N; d = (math.sin(t), math.cos(t)); e = (d[1], -d[0]); leaf.rings([[(d[0] * (rb + .15 + o) + e[0] * u, b - .5 + v, d[1] * (rb + .15 + o) + e[1] * u) for o, v in ((0, -h), (.1, 0), (0, h))] for u, h in ((-.1, .04), (.05, .15), (.2, .02))])
        h = H - 2.5; gun = M3().lathe([(.15, 0), (.16, .25), (.13, .32), (.12, h * .5), (.1, h - .25), (.13, h - .15), (.12, h), (.06, h), (.05, h - .1)], 10)
        if k < 3: S.put("gold", "gun barrels", gun, [SITE.place((ra - .11) * math.sin(2 * PI * i / n), a + .78, (ra - .11) * math.cos(2 * PI * i / n), 2 * PI * i / n) for i in range(n)], about="twenty gilded barrels to a drum: captured Danish, Austrian and French guns" if k == 0 else None)
        else:
            w = M3()          # the drum of 1938: laurel staves for guns
            for j in range(12): y = h * j / 12; [w.rings([[(s * u, y + v, o) for o, v in ((0, -.02), (.09, .1), (0, .2))] for u in (.01, .16)]) for s in (1, -1)]
            w.box(0, 0, .07, .07, 0, h); S.put("gold", "laurel staves", w, [SITE.place((ra - .2) * math.sin(2 * PI * i / n), a + .78, (ra - .2) * math.cos(2 * PI * i / n), 2 * PI * i / n) for i in range(n)], about="the fourth drum, put in when the column was moved: gilded laurel")
    S.put("sandstone", "drums", hollow(drum), about="THE SHAFT, four drums of sandstone"); S.put("sandstone", "drums' mouldings", band, cantilever=True); S.put("gold", "drums' garlands", leaf, cantilever=True)
    c = M3(); r0 = rad(top); c.rings([[(r * math.cos(2 * PI * i / 48), y, r * math.sin(2 * PI * i / 48)) for i in range(48)] for r, y in ((1.9, top - .03), (r0, top - .03), (r0 + .1, top + .25), (r0 + .05, top + 1.2), (r0 + .45, top + 2.2), (r0 + 1.3, top + 2.8), (r0 + 1.3, top + 3.1), (1.9, top + 3.1))], loop=True); S.put("sandstone", "capital", c, cantilever=True, about="the capital with its eagles")
    for k, d in eagle(2.3).items(): S.put("bronze", f"capital's eagle {k}", d, [SITE.place((r0 + .28) * math.sin(a), top + .35, (r0 + .28) * math.cos(a), a) for a in (PI / 4 * (i + .5) for i in range(8))], cantilever=True)


def hollow(m):
    """the masonry's caps taken out: the stair's core stands inside"""
    m.F = [t for t in m.F if max(math.hypot(m.V[i][0], m.V[i][2]) for i in t) > .5 and min(math.hypot(m.V[i][0], m.V[i][2]) for i in t) > .5]; return m


def platform():
    R = 3.75; S.put("sandstone", "platform", slab(circle(R + .15, 48), YP - .56, YP, [[(x * .97, z * .97) for x, z in OCT][::-1]]), walked=True, cantilever=True, about="THE PLATFORM at 50.66 m, over 285 steps")
    r, p = Bars(.06), Bars(.035); C = circle(R, 48); [r.line(*[(x, YP + h, z) for x, z in C + C[:1]]) for h in (1.15, .12)]; [p.line((x, YP, z), (x, YP + 1.15, z)) for x, z in circle(R, 144)]; S.put("iron", "platform's rail", r); S.put("iron", "platform's balusters", p)
    d = M3().lathe([(2.02, YP + 2.55), (2.25, YP + 2.62), (2.3, YP + 2.85), (1.9, YP + 3.0), (1.75, YV - 1.0), (1.95, YV - .9), (2.05, YV - .6), (1.85, YV - .5), (1.7, YV - .4), (1.7, YV)], 32); S.put("bronze", "Victoria's pedestal", d)
    S.part("Victoria", statue((0, YV, 0), kind="woman", style="greek", outfit="peplos", pose="standard bearer", wings="raised", stone="gold", scale=4.67, seed=8, face=FACE_PZ, hold={"R": "items/jewelry/head/laurel-wreath"}, wear=[]), "THE VICTORIA (Friedrich Drake), 8.3 m of gilded bronze: the laurel in her right hand, the field sign with the iron cross in her left; Berliners call her Goldelse")
    a, b = (1.12, YV - .02, 1.16), (1.66, 66.0, 1.94); m = M3(); m.beam(a, b, .13, .13)          # the staff through her left hand, a wreath and the iron cross on its head
    m.rings([[(b[0] + r * math.cos(t), b[1] + .6 + r * math.sin(t), b[2] + c) for r, c in ((.5, 0), (.6, .09), (.7, 0), (.6, -.09))] for t in (2 * PI * k / 20 for k in range(20))], loop=True)
    for w, h in ((.9, .16), (.16, .9)): m.box(b[0], b[2], w, .06 + .02 * (w < h), b[1] + .6 - h / 2, b[1] + .6 + h / 2)
    S.put("gold", "field sign", m, cantilever=True)


if __name__ == "__main__":
    foot(); base(); hall(); shaft(); platform()
    climb(lambda n, d, about=None: S.add("stair" if "stair" in n else "sandstone", n, d, "THE STAIR, in a shaft of its own up through the column" if about else None), [YB, YH, YP], [RC, RC, RC], skins=(), clear=1.35)
    S.air("base", [(-HB + 1.5, -HB + 1.5), (HB - 1.5, -HB + 1.5), (HB - 1.5, HB - 1.5), (-HB + 1.5, HB - 1.5)], YB, YH - .35)
    S.write("THE SIEGESSÄULE, the VICTORY COLUMN in Berlin (Johann Heinrich Strack, 1864-73), set up before the Reichstag for the wars against Denmark, Austria and France, moved to the Grosser Stern in the Tiergarten in 1938-39 and raised by a fourth drum. A base of red granite with bronze reliefs, a round hall of columns with a mosaic, four fluted drums in which gilded gun barrels stand, and on top the golden Victoria. "
            "One climbs inside, 285 steps to the platform at 50.66 m. 66.9 m high. Measures as published, the round steps (c) OpenStreetMap contributors, ODbL 1.0; estimated: the drums, the hall's storey, the rooms; the reliefs and the mosaic are of their kind, not copies. Not built: the four little gatehouses and their tunnels (here a door in the base leads in).",
            {"paving": {"pattern": "floors/flagstones", "palette": "granite"}, "granite": {"pattern": "stone/granite", "palette": "granite-red"}, "floor": {"pattern": "floors/flagstones", "palette": "granite"}, "sandstone": {"pattern": "stone/ashlar fine", "palette": "sandstone"}, "bronze": ("#6c5a3c", "#57482f"), "bronze dark": ("#4c4334", "#3b3428"),
             "gold": {"pattern": "roofs/gold leaf", "palette": "gold"}, "mosaic": {"pattern": "mosaic/wall emperor"}, "iron": ("#30353a", "#262a2e"), "stair": ("#a9a294", "#979082")},
            look={"style": "bronze"}, era="1873-1939", region="Berlin, Germany", railing={"type": "iron"}, signature=["Victoria", "gun barrels", "hall's columns", "reliefs, men"])
