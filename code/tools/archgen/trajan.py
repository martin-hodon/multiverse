#!/usr/bin/env python3
"""TRAJAN'S COLUMN (Rome, dedicated AD 113), whole and climbable: assets/architecture/trajans-column.json and its finish.

MEASURED (the published surveys): the pedestal 5.29 m, the column 29.78 (base 1.70, shaft 26.92, capital 1.16), 35.07 to the balcony;
the shaft 3.68 m across at its foot and 3.29 under the capital, 24 flutes at its neck; the frieze's 23 1/4 turns; 185 steps, four straight
flights round the pedestal and then 14 steps a turn, always to the left; some forty slit windows in four upright rows; the balcony 4.34 m
square. ESTIMATED: the statue and the drums under it, the balcony's grille. EASED: the straight flights have 21 steps, not 27, so that
every step has its headroom under the wreath. SUGGESTED: the frieze -- its bands, its two wars and the Victory between them, its kinds of scene
in some 900 figures at their own size, not its 155 scenes one by one.

+z: the door, under the inscription. Angles run from +z toward +x: the way the stair climbs and the frieze reads.
    python3 code/tools/archgen/trajan.py
"""
import math
from kit import FLAT, op, r4, stacked
from lettering import raised
from meshkit import Mesh, tube
from monument import Site, box, rails
from nabataean import eagle
from relief import oval, rect, relief, scaled
from stairs import flight_foot
from statuary import FACE_PZ, statue

PI, N = math.pi, 72
S = Site("trajans-column", "Trajan's Column"); A = S.D.add
G = .12                                                  # the pavement
PED, PL, TOR, CAP, TOP = 5.29, 6.135, 6.99, 33.91, 35.07   # the heights: pedestal, plinth, wreath, shaft, balcony
RI = 1.2                                                 # the stair's well in the shaft
R0, R1 = 1.84, 1.645
rad = lambda y: R0 + (R1 - R0) * (y - TOR) / (CAP - TOR)
pt = lambda r, a, y: (r * math.sin(a), y, r * math.cos(a))
P = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
block = lambda x0, z0, x1, z1, y0, y1, **kw: box(x1 - x0, z1 - z0, y1 - y0, [P((x0 + x1) / 2, y0, (z0 + z1) / 2)], **kw)


# ---- THE PEDESTAL, its walls round a square way up, a solid core in the middle
C, I, H = 1.35, 2.1, 2.75                                # the core's half width, the way's outer line, the pedestal's
DW, DH = 1.0, 2.15
A("pavement", block(-7, -7, 7, 7, 0, G, walked=True), about="the marble pavement of its small court, between the two libraries")
A("pedestal front", {"type": "wall", "width": 2 * H, "height": r4(PED - G), "thickness": r4(H - I), "tiers": stacked([op(0, DW, 0, DH, FLAT, glass=False)]), "at": [P(0, G, H)]},
  about="THE PEDESTAL, which held the emperor's ashes: the door, and over it the inscription between two Victories")
A("pedestal walls", box(H - I, H + I, PED - G, [P(s * (H + I) / 2, G, (I - H) / 2) for s in (-1, 1)]))
A("pedestal back", block(-I, -H, I, -I, G, PED))
A("core", block(-C, -C, C, C, G, 4.087, walked=True), about="the solid core the straight flights climb round")
def mould(name, prof, y, gap=0, about=None):
    """a moulding round the pedestal, `gap` left open at the door"""
    path = [[gap, y, H], [H, y, H], [H, y, -H], [-H, y, -H], [-H, y, H], [-gap, y, H]] if gap else [[H, y, H], [H, y, -H], [-H, y, -H], [-H, y, H]]
    A(name, {"type": "sweep", "path": [[r4(c) for c in p] for p in path], "profile": [[u, v] for u, v in prof], "sharp": True, **({} if gap else {"closed": True})}, about=about)
mould("socle", [(0, 0), (.42, 0), (.42, .5), (.3, .6), (.3, .72), (.1, .95), (0, .95)], G, DW / 2 + .17, "the socle's mouldings")
mould("cornice", [(0, 0), (.06, 0), (.12, .14), (.3, .3), (.36, .34), (.36, .5), (0, .5)], PED - .5)
A("door frame", box(.17, .08, DH, [P(s * (DW / 2 + .085), G, H + .04) for s in (-1, 1)])); A("door lintel", box(DW + .34, .08, .2, [P(0, G + DH, H + .04)]))
A("plinth", {"type": "prism", "plan": {"rect": [4.7, 4.7], "well": {"rect": [4.2, 4.2]}}, "height": r4(PL - PED), "at": [P(0, PED, 0)]})
A("plinth ceiling", {"type": "prism", "plan": {"rect": [4.2, 4.2], "well": {"radius": 1.3, "sides": N}}, "height": .1, "at": [P(0, PL - .1, 0)]})

# ---- the way up: in at the door, right, and then always left
st = (4.087 - G) / 21; ys = [G + st * k for k in (6, 11, 16, 21)]; run = .26
def leg(k, foot, d, n, y, **kw):
    x, z, yaw = flight_foot(foot, d, I - C)
    A(f"flight {k}", {"type": "flight", "steps": n, "run": run, "top": r4(n * st), "width": r4(I - C), "landing": 0, "railing": False, "at": [P(x, y, z, yaw)], **kw}, about="the four straight flights round the pedestal, each turned left from the last" if k == 1 else None)
m = (C + I) / 2
leg(1, (m, C), (0, -1), 6, G); A("landing 1", block(C, -I, I, C - 6 * run, G, ys[0], walked=True))
leg(2, (C, -m), (-1, 0), 5, ys[0], ground=r4(G - ys[0])); A("landing 2", block(-I, -I, C - 5 * run, -C, G, ys[1], walked=True))
leg(3, (-m, -C), (0, 1), 5, ys[1], ground=r4(G - ys[1])); A("landing 3", block(-I, -C + 5 * run, -C, C, G, ys[2], walked=True)); A("landing 3 corner", block(-I, C, -C, I, ys[2] - .22, ys[2], walked=True))
leg(4, (-C, m), (1, 0), 5, ys[2], soffit=.2); A("landing 4", block(-C + 5 * run, C, I, I, ys[3] - .22, ys[3], walked=True))
A("turret", tube([(4.087, 1.33), (PL - .1, 1.33)], [(0, 10, 4.087, PL - .35)]).part(), about="the wall round the winding stair's foot")
n = 164; start, end = PI / 4, math.radians(250 + 11 * 360)
A("stair", {"type": "spiral-stair", "radius": RI - .01, "newel": .17, "turn": r4(math.degrees(end - start) / n), "top": r4(TOP - ys[3]), "steps": n, "soffit": .2, "landing": .48, "railing": False, "at": [P(0, ys[3], 0, start)]},
  about="THE WINDING STAIR cut out of the solid drums, 14 steps to a turn, 185 in all from the pavement to the balcony")
A("urn bench", block(-I, I - .4, -1.25, I, G, G + .8), about="the chamber under the stair: the bench on which stood the golden urns of Trajan and Plotina")
urn = Mesh().lathe([(0, 0), (.09, 0), (.05, .06), (.14, .22), (.15, .32), (.08, .42), (.1, .45), (0, .52)], 12).part(at=[P(x, G + .8, I - .2) for x in (-1.9, -1.5)]); A("urns", urn)

# ---- THE SHAFT, its windows following the stair: one to a quarter turn, a metre over the tread
step_at = lambda a: ys[3] + (TOP - ys[3]) * (a - start) / (end - start)
slits = [(q * N // 4, 1, r4(y), r4(y + .5)) for q in range(4) for k in range(13) for y in (step_at(q * PI / 2 + 2 * PI * k) + 1.0,) if TOR + .4 < y < CAP - .9]
A("shaft", tube([(TOR, R0), (CAP, R1)], slits).part(), about=f"THE SHAFT, seventeen drums of Carrara marble, hollow; {len(slits)} slit windows light the stair")
arc = lambda r, y, e, f: [(y + .5 * e * (1 - math.cos(PI * k / 8)), r + f * math.sin(PI * k / 8)) for k in range(9)]
A("wreath", tube([(PL, 1.95)] + arc(1.95, PL, .76, .32)[1:] + [(PL + .76, 1.9), (TOR, 1.9)]).part(), about="its base, a great wreath of laurel")
leaf = Mesh().rings([[(-.13, -.02, -.02), (-.05, .1, -.02), (.13, .0, -.02), (-.05, -.1, -.02)], [(-.1, -.01, .03), (-.04, .04, .05), (.1, .0, .03), (-.04, -.04, .05)]])
lv = []
for j, t in enumerate((.22, .36, .5, .64, .78)):
    a = PI * t; y, r = PL + .38 * (1 - math.cos(a)), 1.95 + .32 * math.sin(a)
    lv += [P(*pt(r, 2 * PI * (i + .5 * (j % 2)) / 48, y), 2 * PI * (i + .5 * (j % 2)) / 48) for i in range(48)]
A("wreath leaves", leaf.part(at=lv))

# ---- THE FRIEZE: figures as reliefs (relief.py), x along the band, a man 1 high
legs = [(rect(-.17, 0, -.07, .45, .1), .05), (rect(.1, 0, .2, .45, -.1), .07)]
tunic = ([(-.14, .36), (.15, .36), (.13, .62), (.15, .82), (-.11, .82), (-.12, .6)], .09)
head = (oval(.03, .92, .065, .085), .1)
MEN = {"legionary": [*legs, tunic, head, (rect(.02, .34, .26, .74), .14), (rect(-.05, .97, .11, 1.02), .09)],
       "auxiliary": [*legs, tunic, head, (oval(.13, .56, .12, .21, 8), .14), (rect(-.17, .5, -.14, 1.18), .06)],
       "worker": [*legs, tunic, head, (rect(.1, .6, .34, .69), .11), (rect(.27, .42, .47, .62), .12)],
       "standard": [*legs, tunic, head, (rect(.2, .3, .235, 1.42), .08), (rect(.13, 1.2, .31, 1.38), .1), (oval(.218, 1.08, .07, .07), .1)],
       "emperor": [*legs, ([(-.19, .2), (.15, .36), (.13, .62), (.15, .82), (-.11, .82), (-.17, .6)], .1), head, (rect(.1, .68, .38, .76, .04), .1)],
       "dacian": [*legs, ([(-.17, .3), (.16, .33), (.13, .62), (.15, .8), (-.11, .8), (-.15, .6)], .09), (oval(.03, .9, .075, .1), .1), (rect(.1, .66, .3, .74, .1), .1), ([(.3, .7), (.35, .7), (.44, .95), (.36, 1.1), (.38, .94)], .08)],
       "fallen": [(rect(-.45, .02, .05, .16), .07), (oval(.15, .12, .17, .12), .1), (oval(.38, .15, .08, .08), .1), (oval(-.1, .24, .2, .1, 8), .08)]}
THINGS = {"horseman": [(oval(0, .5, .42, .17, 8), .1), (rect(-.38, 0, -.3, .42, .03), .05), (rect(-.22, 0, -.14, .42, -.04), .07), (rect(.2, 0, .28, .42, .05), .05), (rect(.36, .08, .44, .42, -.1), .07), ([(.28, .5), (.5, .74), (.6, .68), (.66, .78), (.5, .95), (.25, .68)], .11),
                       ([(-.14, .58), (.12, .58), (.13, .98), (-.1, .98)], .13), (oval(.02, 1.08, .065, .085), .13), (oval(.08, .78, .13, .17, 8), .16), (rect(-.05, .3, .05, .62, -.03), .14)],
          "tree": [(rect(-.05, 0, .05, .8), .06), (oval(-.13, .85, .17, .2), .08), (oval(.14, .95, .17, .2), .1), (oval(0, 1.2, .16, .2), .09)],
          "fort": [(rect(-.9, 0, .9, .55), .05)] + [(rect(-.9 + .3 * k, .55, -.72 + .3 * k, .68), .05) for k in range(6)] + [(rect(-.14, 0, .14, .4), .08), (rect(-.9, .25, .9, .28), .07)],
          "watchtower": [(rect(-.25, 0, .25, .95), .1), (rect(-.33, .6, .33, .66), .15), ([(-.32, .95), (.32, .95), (0, 1.25)], .13), (rect(-.07, 0, .07, .34), .13), (rect(-.08, .7, .08, .88), .13), (rect(.25, .84, .6, .88, 0), .1)],
          "boat": [([(-.85, .3), (-.6, .05), (.6, .05), (.85, .3), (.7, .32), (-.7, .28)], .13), (rect(-.95, 0, .95, .05), .04), *[(rect(-.5 + .3 * k, -.02, -.47 + .3 * k, .22, .12), .16) for k in range(4)], *[(oval(-.4 + .3 * k, .4, .08, .1), .1) for k in range(3)]],
          "podium": [(rect(-.45, 0, .45, .34), .1), (rect(-.5, .34, .5, .4), .14)],
          "tent": [([(-.4, 0), (.4, 0), (.4, .3), (0, .62), (-.4, .3)], .09), ([(-.1, 0), (.1, 0), (0, .4)], .12)],
          "victory": [([(-.16, 0), (.16, 0), (.13, .5), (.14, .82), (-.12, .82), (-.13, .5)], .12), (oval(.02, .93, .07, .09), .13), ([(-.12, .8), (-.5, 1.15), (-.42, .6), (-.16, .45)], .08), (rect(.12, .66, .3, .73), .12), (oval(.38, .68, .14, .28, 8), .13)],
          "trophy": [(rect(-.03, 0, .03, 1.1), .06), (rect(-.3, .78, .3, .84), .08), (oval(0, .75, .16, .25, 8), .1), (oval(0, 1.1, .08, .1), .1), (oval(-.28, .45, .12, .22, 8), .08), (oval(.28, .45, .12, .22, 8), .08)]}
TURNS = 23.25; FY0, FY1 = TOR + .06, CAP - .46; pitch = (FY1 - FY0) / TURNS
fy = lambda a: FY0 + pitch * a / (2 * PI)
places = {}
def put(kind, a, up=0.0, flip=False, back=0.0):
    """one figure at the band's angle a, `up` over its ground line, `back` sunk into the stone behind another"""
    y = fy(a) + .05 + up; w = .1 + (.24 if kind in ("fort", "boat") else .0)
    near = lambda q: abs((a - q * PI / 2 + PI) % (2 * PI) - PI) < w + .09
    if y + .55 > FY1 + .3 or any(near(s[0] * 4 // N) and y - .1 < s[3] and y + .62 > s[2] for s in slits): return
    places.setdefault((kind, flip), []).append(P(*pt(rad(y + .3) * math.cos(PI / N) - back, a, y), a))
def scene(kind, a, b):
    """one scene from angle a to b: a front row, a row behind it with its heads over, what stands among them"""
    L = b - a; row = lambda step, off=0: [a + step * (i + .5) + off for i in range(int(L / step))]; J = lambda i, q=.05: q * ((i * 7 + int(a * 3)) % 4) / 3
    if kind == "march":
        for i, t in enumerate(row(.19)): put("standard" if i % 5 == 2 else "legionary", t, J(i)); put("auxiliary", t + .09, .36 + J(i + 1), back=.04)
    elif kind == "horse":
        for i, t in enumerate(row(.34)): put("horseman", t, J(i)); put("auxiliary", t + .17, .38, back=.04)
    elif kind in ("build", "siege"):
        put("fort", (a + b) / 2, .36); put("watchtower", b - .2, .3)
        for i, t in enumerate(row(.2)): put("worker" if kind == "build" else ("legionary", "dacian")[i % 2], t, 0, kind == "build" and i % 2 == 1 or kind == "siege" and i % 2 == 1)
    elif kind == "address":
        put("podium", a + .35); put("emperor", a + .33, .25); put("standard", a + .2, .25, back=.03)
        for i, t in enumerate(row(.18)[4:]): put("legionary" if i % 3 else "standard", t, 0, True); put("auxiliary", t + .09, .36 + J(i), True, .04)
    elif kind == "battle":
        for i, t in enumerate(row(.2)):
            put("fallen" if i % 4 == 3 else "auxiliary" if i % 2 == 0 else "dacian", t, 0, i % 2 == 1); put("dacian" if t > (a + b) / 2 else "legionary", t + .1, .37 + J(i), t > (a + b) / 2, .04)
    elif kind == "river":
        for i, t in enumerate(row(.68)): put("boat", t, .02 + J(i)); put("watchtower" if i % 2 else "tent", t + .2, .42, back=.03)
    elif kind == "towers":
        for i, t in enumerate(row(.42)): put("watchtower", t, .1); put("auxiliary", t + .2)
    elif kind == "camp":
        for i, t in enumerate(row(.3)): put("tent", t, .42, back=.02); put(("worker", "emperor", "legionary")[i % 3], t, 0, i % 2 == 1); put("auxiliary", t + .15, J(i))
    elif kind == "victory":
        put("trophy", a + .25); put("victory", (a + b) / 2, .03); put("trophy", b - .25)
WAR = ["march", "address", "build", "horse", "battle", "camp", "river", "march", "siege", "battle", "address", "horse", "build", "march", "battle"]
a, k, last = .25, 0, 2 * PI * TURNS - .2
while a < last:
    kind = "towers" if k == 0 else "river" if k == 1 else WAR[(k * 4 + k // 15) % 15]; L = {"victory": 1.1, "address": 2.0, "march": 2.3}.get(kind, 1.9)
    if a < PI * TURNS <= a + L: kind, L = "victory", 1.1
    scene(kind, a, min(a + L, last)); put("tree", a + L + .1, .04); a += L + .22; k += 1
for (kind, flip), at in sorted(places.items()):
    A(f"frieze {kind}" + (" back" if flip else ""), scaled(relief(*{**MEN, **THINGS}[kind]), .6 if kind in MEN else .66, flip).part(at=at), about="THE FRIEZE: Trajan's two wars against the Dacians, 101-102 and 105-106, read from the foot up; the emperor on his podium, the legions marching, building and fighting" if kind == "emperor" else None)
D = Mesh(); q = int(TURNS * N); ridge = []
for i in range(q + 1):
    a = 2 * PI * (i - .5) / N; a = max(0, a); y = fy(a); r = rad(y); ridge.append([pt(r - .02, a, y - .03), pt(r + .055, a, y + .01), pt(r - .02, a, y + .05)])
D.rings([x[::-1] for x in ridge]); A("frieze ground line", D.part(), about="the rough ground line that winds up the shaft 23 times between the scenes")
A("neck", tube([(FY1 + .05, rad(FY1) - .02), (FY1 + .05, rad(FY1) + .05), (FY1 + .1, rad(FY1) + .05), (FY1 + .1, rad(FY1) - .02)], ri=rad(FY1) - .03).part())
A("flutes", box(.09, .1, CAP - FY1 - .1, [P(*pt(R1 - .01, 2 * PI * (i + .5) / 24, FY1 + .1), 2 * PI * (i + .5) / 24) for i in range(24)]), about="the 24 flutes, seen only at the neck")

# ---- THE CAPITAL and the balcony
A("capital", tube([(CAP, R1), (CAP, R1 + .07), (CAP + .1, R1 + .07), (CAP + .1, R1 + .02), (CAP + .2, R1 + .06), (CAP + .42, R1 + .24), (CAP + .62, R1 + .4), (CAP + .72, R1 + .4)]).part(), about="the Doric CAPITAL, its egg moulding")
egg = Mesh().lathe([(0, 0), (.09, .1), (.12, .25), (.08, .4), (0, .43)], 8)
egg.V = [(x, y, z * .8 + (y - .2) * .8) for x, y, z in egg.V]; A("capital eggs", egg.part(at=[P(*pt(R1 + .19, 2 * PI * i / 24, CAP + .2), 2 * PI * i / 24) for i in range(24)]))
AB = 2.17
A("abacus", {"type": "prism", "plan": {"rect": [2 * AB, 2 * AB], "well": {"radius": RI, "sides": N}}, "height": r4(TOP - CAP - .72), "walked": True, "railing": False, "at": [P(0, CAP + .72, 0)]}, about="the abacus is the BALCONY, 35 metres up")
door = (3 * N // 4 - 5, 11, TOP, TOP + 2.05)
A("lantern", tube([(TOP, 1.42), (TOP + 2.35, 1.42), (TOP + 2.35, 1.5), (TOP + 2.55, 1.5)], [door]).part(), about="the drum over the stair's head, its door to the balcony")
ag = math.radians(250 + math.degrees(.48 / .68) - 1); A("stair guard", box(1.0, .06, 1.0, [P(*pt(.68, ag, TOP - .05), ag - PI / 2)]), about="the slab at the landing's end, over the stair below")
yl = TOP + 2.55; A("lantern roof", {"type": "column", "radius": 1.5, "height": .2, "sides": N, "at": [P(0, yl, 0)]}); A("statue drum", {"type": "column", "radius": 1.05, "height": .9, "sides": 48, "at": [P(0, yl + .2, 0)]})
A("trajan", statue((0, yl + 1.1, 0), kind="man", style="roman", stone="bronze", scale=2.6, seed=113, pose="spear bearer", face=FACE_PZ, hold={"R": "items/weapons/pilum"}), about="TRAJAN in bronze, lost in the Middle Ages; Saint Peter has stood here since 1587")
e = AB - .06; c4 = [(e, e), (e, -e), (-e, -e), (-e, e)]; bars = []
for (x0, z0), (x1, z1) in zip(c4, c4[1:] + c4[:1]):
    bars += [[x0, TOP + h, z0, x1, TOP + h, z1] for h in (.5, 1.0)] + [[x0 + (x1 - x0) * i / 18, TOP - .05, z0 + (z1 - z0) * i / 18, x0 + (x1 - x0) * i / 18, TOP + 1.0, z0 + (z1 - z0) * i / 18] for i in range(18)]
A("grille", rails(bars, .018), about="the balcony's bronze grille")

# ---- what the pedestal carries
A("inscription panel", block(-1.5, H, 1.5, H + .05, 3.0, 4.25))
for i, t in enumerate(("SENATVS·POPVLVSQVE·ROMANVS", "IMP·CAESARI·DIVI·NERVAE·F·NERVAE", "TRAIANO·AVG·GERM·DACICO·PONTIF", "MAXIMO·TRIB·POT·XVII·IMP·VI·COS·VI·P·P", "AD·DECLARANDVM·QVANTAE·ALTITVDINIS", "MONS·ET·LOCVS·TANTIS·OPERIBVS·SIT·EGESTVS")):
    A(f"inscription {i + 1}", raised(t, h=.115 if i < 3 else .1, y=r4(4.02 - .185 * i), z=H + .05, width=2.75, stroke=.014, depth=.012), about="the inscription: the Senate and People of Rome to Trajan, to show how high a hill was cleared away for these works" if i == 0 else None)
for s in (-1, 1): A("pedestal victory" + (" left" if s < 0 else ""), scaled(relief(*THINGS["victory"]), 1.2, s > 0).part(at=[P(s * 2.0, 2.95, H)]))
ARMS = {"shields": relief((oval(0, 0, .28, .42, 10), .07), (oval(0, 0, .09, .09), .12)), "long shields": relief((rect(-.22, -.38, .22, .38), .08), (oval(0, 0, .08, .08), .13)),
        "cuirasses": relief(([(-.2, -.3), (.2, -.3), (.17, 0), (.26, .28), (.1, .34), (0, .27), (-.1, .34), (-.26, .28), (-.17, 0)], .13)),
        "helmets": relief(([(-.2, -.15), (.2, -.15), (.18, .05), (.08, .2), (-.08, .2), (-.18, .05)], .14), (oval(0, .24, .04, .07), .1)),
        "swords": relief((rect(-.035, -.5, .035, .35), .05), (rect(-.12, .3, .12, .36), .07), ([(0, -.5), (.16, -.72), (.08, -.44)], .05)), "dragons": relief((rect(-.025, -.6, .025, .5), .05), ([(-.05, .35), (.3, .42), (.42, .3), (.5, .5), (.3, .62), (-.05, .5)], .09))}
at = {k: [] for k in ARMS}; names = list(ARMS); y0, y1 = 1.45, PED - .85
for side in range(4):
    yaw = side * PI / 2; c, s = math.cos(yaw), math.sin(yaw)
    for row, y in enumerate((1.62, 2.4, 3.18, 3.96)):
        for i in range(8):
            u = -2.2 + .62 * i + (.14 if row % 2 else 0)
            if side == 0 and (abs(u) < 1.0 or row > 1): continue
            at[names[(i * 5 + row * 7 + side) % 6]].append(P(H * s + u * c, y, H * c - u * s, yaw))
for k, p in at.items(): A(f"arms {k}", ARMS[k].part(at=p), about="the arms of the beaten Dacians heaped on the four sides" if k == "shields" else None)
for k, d in eagle(.95).items(): A(f"eagles {k}", {**d, "at": [P(x * 2.52, PED, z * 2.52, math.atan2(x, z)) for x in (-1, 1) for z in (-1, 1)]}, about="four eagles on the corners, oak garlands between them" if k == "body" else None)
sag = [[u, r4(PED + .62 - .38 * math.sin(PI * (u + 2.3) / 4.6) ** .7), 2.46] for u in [r4(-2.3 + .46 * i) for i in range(11)]]
A("garlands", {"type": "sweep", "path": sag, "profile": [[r4(.11 * math.cos(2 * PI * i / 8)), r4(.11 * math.sin(2 * PI * i / 8))] for i in range(8)], "round": True, "at": [P(0, 0, 0, i * PI / 2) for i in range(4)]})

MARB = {"pattern": "stone/marble", "palette": ["#e4dccb", "#d5cab6", "#efe9dc", "#b3a791"]}
S.write("TRAJAN'S COLUMN (Rome, AD 113), in white marble, as it was when new: the pedestal heaped with the arms of the Dacians, which held the emperor's ashes; the shaft, hollow, wound about 23 times by the story of his two wars on the Danube; "
        "the bronze emperor on top, 35 metres over the pavement to his balcony. A stair of 185 steps climbs inside it, lit by slits hidden among the figures, and comes out on the balcony. The frieze is suggested, in some 900 figures of their true size, not copied scene by scene. "
        "Not built: Trajan's Forum round it, its two libraries, and the scaffold of colours some believe it had. (code/tools/archgen/trajan.py)",
        [{"parts": ["pavement"], "pattern": "floors/flagstones", "palette": "limestone"}, {"parts": ["urns"], "pattern": "materials/metal", "palette": "brass"}, {"parts": ["grille"], "color": "#66553a", "accent": "#4f4a38", "pat": "plaster"},
         {"parts": [f"inscription {i + 1}" for i in range(6)], "color": "#7c2a20", "accent": "#6a231b", "pat": "plaster"},
         {"parts": [n for n in S.D.parts if n.startswith(("shaft", "lantern", "turret", "neck", "frieze", "wreath", "capital", "arms", "eagles", "garlands", "pedestal victory", "flutes"))], "pattern": "stone/plaster", "palette": MARB["palette"], "moss": False, "_about": "carved marble; the drums' joints are too fine to see"}, MARB],
        {"color": "#e4dccb", "accent": "#cbbfa9", "pat": "ashlar"}, era="113", region="Italy", facts={"column": {"value": 29.78, "src": "Wikipedia"}, "height to the balcony": {"value": TOP, "src": "Wikipedia"}})
print(len(slits), "windows;", sum(len(v) for v in places.values()), "figures on the frieze")
