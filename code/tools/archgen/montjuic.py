#!/usr/bin/env python3
"""MONTJUIC'S AXIS, Barcelona (the International Exposition of 1929): the Palau Nacional on its hill, the cascades stepping
down its terraces, Puig i Cadafalch's Four Columns, Carles Buigas's Magic Fountain and the avenue of jets to the two
Venetian Towers -- one straight line, half a mile long in Barcelona, drawn together here to 350 m: every part at its own
size but the ground between them, and the palace, two thirds of its length.

    python3 code/tools/archgen/montjuic.py        -> assets/architecture/montjuic.json

x along the palace's front (east), z north down the axis (the towers at the far end), y 0 the avenue's ground.
SOURCES: the Magic Fountain's basin 65 x 50 m, its tallest jet some 52 m (Ajuntament de Barcelona); the Four Columns 20 m,
the Venetian Towers 47 m on 7.2 m squares; the palace's great dome after St Peter's, the four towers after Santiago's.
DERIVED: the terraces' heights and the palace's bays."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, comp, index_add
from neoclassical import Balusters, block, temple_front, grand_stair, dome_on_drum, dome_height, YAW
import interiors

D = Doc(); add = lambda n, d: D.add(n, d)
Q = math.pi / 2
bal = Balusters(every=0.9)
box = lambda w, l, h, places, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": [[r4(q) for q in p] for p in places], **kw}
mark = lambda role, places, **data: {"type": "marker", "role": role, "at": [[r4(q) for q in (*p, 0)[:4]] for p in places], **({"data": data} if data else {})}
flow = lambda places, **data: mark("flow", places, **data)

# ---- the hill: four terraces 5 m high, each 22 m deep, a retaining wall under a balustrade; grass slopes at their sides
STEP, DEEP, W = 5.0, 22.0, 120.0
FRONT = [-40.0 - DEEP * k for k in range(4)]                    # the terraces' fronts, the lowest first
BACK, TOP = -180.0, STEP * 4
CASC, STX, STW = 16.0, 18.5, 9.0                                # the cascade's width; the stairs' middles and width
for k, zf in enumerate(FRONT):
    y0, y1 = STEP * k, STEP * (k + 1)
    add(f"terrace {k + 1}", {"type": "prism", "plan": {"rect": [W if k < 3 else 168.0, r4(zf - BACK)]}, "height": STEP, "walked": True, "railing": False,
                             "at": [[0, y0, r4((zf + BACK) / 2), 0]], **({"_about": "the terraces the palace stands on, each a walled platform"} if k == 0 else {})})
    w2 = (W if k < 3 else 168.0) / 2
    heads = [(-STX - STW / 2 - 1.2, STX * -1 + STW / 2 + 1.2), (-CASC / 2 - 0.6, CASC / 2 + 0.6), (STX - STW / 2 - 1.2, STX + STW / 2 + 1.2)]
    x0 = -w2 + 0.3
    for a, b in heads + [(w2 - 0.3, None)]:
        bal.run((x0, zf - 0.3), (a, zf - 0.3), y1); x0 = b
    for s, nm in ((-1, "west"), (1, "east")):
        grand_stair(add, f"stair {k + 1} {nm}", s * STX, zf, "+z", y0, y1, STW, cheek=1.2)
for s, nm in ((-1, "west"), (1, "east")):
    add(f"slope {nm}", {"type": "prism", "plan": {"rect": [26.0, 118.0]}, "height": TOP - 0.4, "batter": {"out": 16}, "walked": True, "railing": False,
                        "at": [[s * 71.0, 0, -121.0, 0]], **({"_about": "the hill's planted flanks beside the terraces"} if s < 0 else {})})

# ---- the cascades: from each terrace's basin five sheets of a metre, step under step, into the basin on the next
FALLS, RUN = 5, 1.4
steps, rims, falls, treads = [], [], [], []
for k, zf in enumerate(FRONT):
    y0, y1 = STEP * k, STEP * (k + 1)
    for i in range(1, FALLS):                                  # (the top step is the terrace itself, over its basin's lip)
        steps.append((i, y0, zf + RUN * (i - 0.5)))
        treads.append((0, y1 - i + 0.05, zf + RUN * (i - 0.5)))
    falls += [(0, y1 - i + 0.06, zf + RUN * i + 0.02) for i in range(FALLS)]
    # the basin at the foot, and (the last terrace) the head basin the water starts from
    zb = zf + RUN * (FALLS - 1)
    rims.append((y0, zb, min(zb + 7.6, 1e9)))
rims.append((TOP, FRONT[3] - 7.6, FRONT[3]))
for i in range(1, FALLS):
    h = STEP - i
    add(f"cascade step {i}", box(CASC, RUN, h, [(0, y, z, 0) for j, y, z in steps if j == i], **({"_about": "the cascades' steps, a metre each"} if i == 1 else {})))
add("cascade cheeks", {"type": "prism", "plan": {"rect": [1.0, r4(RUN * 4)]}, "height": STEP + 0.6, "slope": [0, r4(-1 / RUN)], "railing": False,
                       "at": [[r4(s * (CASC / 2 + 0.5)), STEP * k, r4(zf + RUN * 2), 0] for k, zf in enumerate(FRONT) for s in (-1, 1)],
                       "_about": "the sloping walls that hold the water in"})
KERB, KH = 0.6, 0.55
add("basin kerbs side", box(KERB, 7.6, KH, [(s * (CASC / 2 + KERB / 2), y, (a + b) / 2, 0) for y, a, b in rims for s in (-1, 1)], _about="the basins on the terraces: their kerbs"))
add("basin kerbs front", box(CASC + 2 * KERB, KERB, KH, [(0, y, b - KERB / 2 if y < TOP else a + KERB / 2, 0) for y, a, b in rims]))
add("basin water", flow([(0, y + 0.34 if y < TOP else y + 0.06, (a + b) / 2 - (KERB / 2 if y < TOP else -KERB / 2)) for y, a, b in rims], kind="sheet", r=CASC / 2, h=r4((7.6 - KERB) / 2), run=[0, 0.35], play=[3, 0, 0]))
add("cascade treads", flow(treads, kind="sheet", r=CASC / 2, h=RUN / 2, run=[0, 1.3], play=[3, 0, 0]))
add("cascade falls", flow(falls, kind="fall", w=CASC, h=0.95, out=0.75, play=[3, 0, 0]))
add("cascade jets", flow([(x, y + 0.34, a + 4.0) for y, a, b in rims[:4] for x in (-5.5, 0, 5.5)], kind="spray", r=0.07, h=3.2, n=6, spread=0.5, play=[3, 0, 0]))

# ---- the Four Columns (Puig i Cadafalch, 1919; pulled down 1928, set up again 2010): the four bars of Catalonia
add("columns floor", {"type": "prism", "plan": {"rect": [46, 9]}, "height": 0.34, "walked": True, "railing": False, "at": [[0, 0, -8, 0]]})
COLX = (-18.0, -6.0, 6.0, 18.0)
add("four columns plinths", box(4.4, 4.4, 1.3, [(x, 0.34, -8, 0) for x in COLX]))
add("four columns", {"type": "colonnade", "count": 4, "spacing": 12.0, "columnR": 1.25, "height": 18.4, "order": "ionic", "at": [[0, 1.64, -8, 0]],
                     "_about": "Puig i Cadafalch's four Ionic columns, 20 m, carrying nothing"})

# ---- the Magic Fountain (Carles Buigas, 1929): three oval basins one in another, each standing over the last
FZ = 48.0
oval = lambda a, b, n=48: [[r4(a * math.cos(2 * math.pi * i / n)), r4(b * math.sin(2 * math.pi * i / n))] for i in range(n)]
def ring_bars(a, b, y, n=48):
    p = oval(a, b, n)
    return [[p[i][0], y, r4(FZ + p[i][1]), p[(i + 1) % n][0], y, r4(FZ + p[(i + 1) % n][1])] for i in range(n)]
BASINS = [("outer", 32.5, 25.0, 0.25, 0.95), ("middle", 20.0, 15.4, 1.55, 2.05), ("inner", 9.2, 7.1, 3.1, 3.55)]   # (half axes, floor, rim)
for i, (nm, a, b, y, rim) in enumerate(BASINS):
    add(f"fountain {nm} body", {"type": "prism", "plan": {"points": oval(a, b)}, "height": y, "railing": False, "at": [[0, 0, FZ, 0]],
                                **({"_about": "THE MAGIC FOUNTAIN: three oval basins, one standing in another (65 x 50 m)"} if i == 0 else {})})
    add(f"fountain {nm} rim", {"type": "bars", "lines": ring_bars(a - 0.45, b - 0.45, r4((rim + y - 0.2) / 2)), "w": 0.9, "h": r4(rim - y + 0.2), "kind": "moulding"})
    add(f"fountain {nm} water", flow([(0, r4(rim - 0.16), FZ)], kind="oval", r=a - 0.8, h=b - 0.8, play=[1, 3 - i, 0]))
water = {nm: rim - 0.16 for nm, _, _, _, rim in BASINS}
add("fountain heart", {"type": "column", "radius": 1.5, "height": 1.0, "sides": 16, "taper": 0.7, "at": [[0, 3.1, FZ, 0]]})
add("fountain great jet", flow([(0, 4.05, FZ)], kind="spray", r=0.5, h=46, n=18, spread=5.5, play=[1, 0, 0]))
ring = lambda nm, a, b, basin, **kw: add(f"fountain {nm} jets", flow([(0, r4(water[basin] + 0.04), FZ)], kind="ring", r=a, rz=b, **kw))
ring("inner", 6.4, 4.8, "inner", count=24, wide=0.17, h=19, out=2.0, n=3, spread=1.0, play=[1, 1, 0])
ring("middle", 16.8, 12.8, "middle", count=44, wide=0.11, h=10, out=5.2, n=3, spread=0.8, play=[1, 2, 0])
ring("outer", 29.6, 22.6, "outer", count=64, wide=0.09, h=5.5, out=6.4, n=3, spread=0.6, play=[1, 3, 0])
ring("fan", 30.6, 23.6, "outer", count=36, wide=0.06, h=1.6, out=2.4, n=3, spread=0.5)

# ---- the avenue of Queen Maria Cristina: paving, two long basins with a row of jets each, down to the towers
AZ0, AZ1, AX = 84.0, 160.0, 15.0
add("avenue", {"type": "prism", "plan": {"rect": [56, 220]}, "height": 0.08, "walked": True, "railing": False, "at": [[0, 0, 70, 0]],
               "_about": "the avenue and the square round the fountain, paved"})
AL, AM = AZ1 - AZ0, (AZ0 + AZ1) / 2
add("avenue kerbs", box(0.4, AL, 0.6, [(s * AX + t * 1.8, 0, AM, 0) for s in (-1, 1) for t in (-1, 1)], _about="the long basins either side of the avenue"))
add("avenue kerb ends", box(4.0, 0.4, 0.6, [(s * AX, 0, z, 0) for s in (-1, 1) for z in (AZ0, AZ1)]))
add("avenue water", flow([(s * AX, 0.44, AM) for s in (-1, 1)], kind="sheet", r=1.6, h=AL / 2 - 0.2, play=[2, 0, 0]))
add("avenue jets", flow([(s * AX, 0.46, AM, Q) for s in (-1, 1)], kind="row", count=15, gap=5.0, wide=0.1, h=5.5, n=6, spread=0.9, play=[2, 0, 0]))

# ---- the Venetian Towers (Ramon Reventos, 1929): brick after St Mark's campanile, 47 m
TX, TZ, S = 17.0, 172.0, 7.2
places = [[s * TX, 0.0, TZ, 0] for s in (-1, 1)]
up = lambda y: [[x, y, z, r] for x, _, z, r in places]
arch = lambda at, w, sill, spr: {"at": at, "width": w, "sill": sill, "springing": spr, "head": {"profile": "semicircular"}}
add("venetian base", {"type": "enclosure", "plan": {"rect": [S + 0.8, S + 0.8]}, "thickness": 1.3, "height": 8.0, "glass": False, "interior": True, "at": places,
                      "faces": {"0": [{"openings": [arch(0, 3.0, 0, 4.4)]}], "2": [{"openings": [arch(0, 3.0, 0, 4.4)]}]}, "_about": "the towers' stone foot, an arch through it along the avenue's walks"})
add("venetian base cornice", box(S + 1.6, S + 1.6, 0.7, up(8.0)))
add("venetian shaft", box(S, S, 25.0, up(8.7), _about="the brick shaft"))
P = S / 2 - 0.35
add("venetian lisenes", box(0.7, 0.7, 24.0, [(x + u, 8.7, TZ + v, 0) for x, _, _, _ in places for u, v in
    [(a * (S / 2), b * P) for a in (-1, 1) for b in (-1, -0.34, 0.34, 1)] + [(b * P, a * (S / 2)) for a in (-1, 1) for b in (-1, -0.34, 0.34, 1)]], _about="its strips, four to a side"))
add("venetian loggia floor", box(S + 1.6, S + 1.6, 0.8, up(33.0)))
add("venetian loggia", {"type": "enclosure", "plan": {"rect": [S, S]}, "thickness": 0.8, "height": 5.6, "glass": False, "at": up(33.8),
                        "faces": {str(f): [{"openings": [arch(u, 1.25, 0.9, 3.8) for u in (-2.05, 0, 2.05)]}] for f in range(4)}, "_about": "the white loggia, three arches to a side"})
add("venetian loggia cornice", box(S + 1.6, S + 1.6, 0.7, up(39.4)))
add("venetian attic", box(S - 1.2, S - 1.2, 1.4, up(40.1)))
add("venetian roof", {"type": "dome", "sides": 4, "radius": r4((S - 0.8) / 2), "thickness": 0, "head": {"profile": "trigonal", "rise": 5.5}, "at": up(41.5), "_about": "the copper pyramid, its tip 47 m up"})

# ---- the PALAU NACIONAL (Cendoya, Catà, Domènech i Roura, 1926-29)
ST = (7.0, 8.0, 5.0)
WIN = [(1.4, 1.9, 3.6, True, None), (1.0, 2.0, 5.0, False, {"head": "alternate", "sill": True}), (0.9, 1.6, 2.2, False, None)]
CW, CD, CZ = 56.0, 42.0, -150.0
WW, WD, WZ = 34.0, 30.0, -148.0
EW, ED, EZ = 14.0, 40.0, -148.0
kw = dict(y=TOP, storeys=ST, windows=WIN, bal=bal, floors=False)
cx, cf = CW / 2, CZ + CD / 2                                    # (the middle's side and front)
centre = block(add, "palace centre", CW, CD, 0, CZ, bay=5.6, well=10.0, about="THE PALAU NACIONAL: its middle, the great hall under the dome",
               doors=[("+z", u, 0, 3.0, 6.2, True) for u in (-8, 0, 8)],
               against={s: [(WZ - WD / 2 - CZ, WZ + WD / 2 - CZ)] for s in ("+x", "-x")}, **kw)
for s, nm in ((-1, "west"), (1, "east")):
    near, far = ("+x", "-x") if s < 0 else ("-x", "+x")
    wx, ex = s * (cx + WW / 2), s * (cx + WW + EW / 2)
    block(add, f"palace {nm} wing", WW, WD, wx, WZ, bay=5.6, about="a wing of the galleries", against={near: [(-WD / 2, WD / 2)], far: [(-WD / 2, WD / 2)]}, **kw)
    block(add, f"palace {nm} end", EW, ED, ex, EZ, bay=4.6, about="the pavilion that closes the front",
          doors=[("+z", 0, 0, 2.4, 5.0, True)], against={near: [(-WD / 2, WD / 2)]}, **kw)
    for f, (a, x) in enumerate((("palace centre", s * cx), (f"palace {nm} wing", s * cx), (f"palace {nm} wing", s * (cx + WW)), (f"palace {nm} end", s * (cx + WW)))):
        face = ("1" if s > 0 else "3") if f % 2 == 0 else ("3" if s > 0 else "1")
        interiors.doorway(D.parts, a, face, x, WZ, 0, 3.0, 4.6, "semicircular")
interiors.unpaned(D.parts)
add("palace floor", box(CW - 0.1, CD - 0.1, 0.1, [(0, TOP, CZ, 0)]))
add("palace wing floors", box(WW + 0.1, WD - 0.1, 0.1, [(s * (cx + WW / 2), TOP, WZ, 0) for s in (-1, 1)]))
add("palace end floors", box(EW - 0.1, ED - 0.1, 0.1, [(s * (cx + WW + EW / 2), TOP, EZ, 0) for s in (-1, 1)]))
temple_front(add, "palace front", 0, cf, "+z", ped=6, flank=0, spacing=4.4, depth=5.2, y0=TOP, y1=TOP, colR=0.72, colH=14.6, entH=2.6, stair=None, podium=False, bal=bal, cornice=(0.7, 0.55))
# the great hall's ring of columns under the drum
add("hall columns", {"type": "colonnade", "plan": "round", "radius": 11.6, "count": 12, "columnR": 0.7, "height": 17.6, "order": "corinthian", "entablature": {"h": 2.3, "depth": 1.7}, "at": [[0, TOP + 0.1, CZ, 0]],
                     "_about": "the great hall's ring of columns, the drum over them"})
ROOF = centre["top"]
DM = dome_on_drum(add, "dome", 0, CZ, ROOF, 10.0, dt=1.4, skirt=(15.0, 3.2), H=8.4, colH=6.8, n=24, colR=0.36, pw=2.4, win=(1.5, 0.8, 5.0), atticH=3.6,
                  atticWin=(1.2, 0.9, 1.8), atticHead="flat", domeR=11.0, plinth=0.8, spread=0.12, ribW=0.5, lanternR=2.5, lanternH=7.4, tholosN=8, windows=((0.4, 0.8, 1.2),), bal=bal)
add("dome finial", {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "sections": [{"s": 0, "a": .3, "b": .3}, {"s": .7, "a": .55, "b": .55}, {"s": 1.2, "a": .14, "b": .14}, {"s": 3.0, "a": .02, "b": .02}],
                    "at": [[0, r4(DM["top"] - 0.15), CZ, 0]]})
# the two lesser domes on the front's corners
LR, LH = 4.4, 5.0
D.comp("lesser domes", "components/drum-dome", {"R": LR, "dt": 0.8, "H": LH, "n": 12, "every": 1, "winW": 1.1, "winSill": 0.9, "winH": 2.8, "profile": "pointed", "spread": 0.12,
       "domeT": 0.4, "ribsN": 12, "ribW": 0.3, "lanternR": 1.0, "lanternH": 2.2}, [[s * 19.5, ROOF, cf - 8.5, 0] for s in (-1, 1)], "the two lesser domes either side of the great one",
       build=["drum", "drum piers", "dome", "ribs", "lantern"])
# the four towers after Santiago's: a square shaft, an arched belfry between urns, an octagon, a cap
AT = [[sx * (cx - 4.6), z] for sx in (-1, 1) for z in (CZ - CD / 2 + 4.6, cf - 21.5)]
tw = lambda y: [[x, r4(y), z, 0] for x, z in AT]
y = ROOF
add("tower foot", box(8.0, 8.0, 7.0, tw(y), _about="the four towers after Santiago de Compostela's: the shaft over the roofs"))
add("tower foot cornice", box(8.9, 8.9, 0.6, tw(y + 7.0)))
add("tower belfry", {"type": "enclosure", "plan": {"rect": [6.6, 6.6]}, "thickness": 0.9, "height": 8.4, "glass": False, "at": tw(y + 7.6),
                     "faces": {str(f): [{"openings": [arch(u, 1.3, 0.9, 5.4) for u in (-1.25, 1.25)]}] for f in range(4)}, "_about": "the belfry, two arches to a side"})
add("tower belfry cornice", box(7.8, 7.8, 0.6, tw(y + 16.0)))
add("tower octagon", {"type": "enclosure", "plan": {"sides": 8, "radius": 2.7}, "thickness": 0.5, "height": 5.6, "glass": False, "at": tw(y + 16.6),
                      "openings": [{"at": 0, "width": 0.95, "sill": 0.8, "springing": 3.8, "head": {"profile": "semicircular"}}], "_about": "the octagon over it"})
add("tower octagon cornice", {"type": "prism", "plan": {"sides": 8, "radius": 3.15}, "height": 0.5, "railing": False, "at": tw(y + 22.2)})
add("tower cap", {"type": "dome", "sides": 16, "radius": 2.6, "thickness": 0, "head": {"profile": "pointed", "spread": 0.3}, "at": tw(y + 22.7)})
add("tower finial", {"type": "column", "radius": 0.28, "height": 3.2, "sides": 6, "taper": 0.1, "at": tw(y + 22.7 + dome_height(2.6, 0, spread=0.3) - 0.1)})
add("tower urns", {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "at": [[r4(x + a * 3.3), r4(yy), r4(z + b * 3.3), 0] for x, yy, z, _ in tw(y + 16.6) for a in (-1, 1) for b in (-1, 1)],
                   "sections": [{"s": 0, "a": .5, "b": .5}, {"s": .5, "a": .3, "b": .3}, {"s": 1.2, "a": .55, "b": .55}, {"s": 1.8, "a": .22, "b": .22}, {"s": 3.0, "a": .03, "b": .03}]})
# inside: the galleries' paintings and benches
G = TOP + 0.1
add("gallery paintings", mark("painting", [(s * (cx + 8 + 9 * k), G + 0.0 + 2.4, z, yw) for s in (-1, 1) for k in range(3) for z, yw in ((WZ - WD / 2 + 1.24, 0), (WZ + WD / 2 - 1.24, math.pi))], w=1.7, h=1.3))
add("gallery benches", {"type": "item", "item": "items/furniture/bench", "at": [[r4(s * (cx + 8 + 9 * k)), r4(G), r4(z), 0] for s in (-1, 1) for k in range(3) for z in (WZ - 6, WZ + 6)]})

# ---- the planting: a row of trees outside each of the avenue's basins, cypresses on the lawns beside the stairs
add("avenue trees", {**mark("plant", [(s * 23.5, 0.08, z) for s in (-1, 1) for z in range(86, 164, 11)]), "data": {"kind": "tree", "species": "linden", "height": 8}})

# ---- by night: lamps along the way up, and behind the palace the nine beams fanned over it, as Buigas lit it in 1929
LAMPS = [(s * 27.0, z) for s in (-1, 1) for z in (0, 30, 66, 100, 130, 160)] + [(s * 26.0, zf + 15) for s in (-1, 1) for zf in FRONT]
yl = lambda z: next((STEP * (4 - i) for i, zf in enumerate(FRONT[::-1]) if z < zf), 0.08)
add("lamp posts", {"type": "column", "radius": 0.11, "height": 4.6, "sides": 6, "taper": 0.7, "at": [[x, yl(z), z, 0] for x, z in LAMPS]})
add("lamp globes", {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "sections": [{"s": 0, "a": .08, "b": .08}, {"s": .12, "a": .24, "b": .24}, {"s": .34, "a": .24, "b": .24}, {"s": .48, "a": .05, "b": .05}],
                    "at": [[x, r4(yl(z) + 4.6), z, 0] for x, z in LAMPS]})
add("lamp lights", mark("lamp", [(x, yl(z) + 4.85, z) for x, z in LAMPS]))
for i in range(9):
    a = (i - 4) / 4
    add(f"night beam {i + 1}", mark("searchlight", [(a * 14, ROOF, CZ - CD / 2 + 1.5, math.copysign(Q, a) if a else 0)], tilt=r4(abs(a) * 0.95), long=420))

for k, v in bal.parts().items(): add(k, v)
D.write("assets/architecture/montjuic.json", "Palau Nacional and the Magic Fountain", __doc__.split("\n\n")[0].replace("\n", " ") + " Generated by code/tools/archgen/montjuic.py.", base=False, site={"glazed": True})
index_add(("Architecture", "architecture/montjuic"), ("Finishes", "finishes/montjuic"))
print("dome top", r4(DM["top"]))
