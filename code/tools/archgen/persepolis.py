# PERSEPOLIS (Parsa, Fars; Darius I from c. 518 BC, Xerxes, Artaxerxes I; burnt by Alexander in 330 BC) AS ITS RUINS STAND
# TODAY (the state kept from the first version: what is stone stands -- columns, door and window frames, stairways and
# their reliefs, the gate's bulls -- the mud-brick walls gone to their footings, the wooden roofs burnt): the WHOLE GREAT
# TERRACE against the Kuh-e Rahmat, and the two royal tombs cut into the mountain behind it.
#
# PLAN FROM A SURVEY (2026-12-22): OpenStreetMap's outlines (code/tools/archgen/osm/persepolis.json, (c) OpenStreetMap
# contributors, ODbL 1.0) in the site's own grid, which is turned 19 deg off north (Site yaw 19): the terrace (318 x 472 m
# here, ~300 x 455 in the books), the Stairs of All Nations (in a recess of the west face), the Gate of All Nations, the
# Army Road, the Unfinished Gate, the Apadana (its north stairway's central flights and end flights placed by the mapped
# steps), the Hall of a Hundred Columns, the Tachara, the Tripylon (Council Hall), the Hadish, the two later palaces, the
# Queen's palace with the reconstructed wing (the museum), the Treasury, the Hall of 32 Columns, the two tombs. THE
# MOUNTAIN: AWS Terrain Tiles (Mapzen; SRTM and others, ~30 m) sampled every 10 m (code/tools/archgen/osm/persepolis-dem.json,
# dem.py), kept only east of the terrace (the samples blur the terrace's own walls into the plain).
#
# SOURCED: the Grand Stairway's 111 steps of ~10 cm, 6.9 m wide, 63 then 48 on each side about a landing (Wikipedia and
# the site's literature; built here at the engine's least riser, 12 cm: so the terrace stands 13.3 m); the Gate of All
# Nations 25 m square, four columns 16.5 m, bulls on the west portal and lamassu on the east (Wikipedia); the Apadana's
# hall 60 m square with 36 columns, three porticoes of 12, the columns 19.5 m with base and capital (Encyclopaedia
# Iranica), the capitals double bulls (and double lions on the east portico), 13 standing in 1900 and one re-erected;
# the reliefs of the north and east stairways -- Persians and Medes, the guards, the 23 delegations bringing tribute, the
# lion attacking the bull, the central panel; the Hall of a Hundred Columns' 10 x 10 columns and its north portico of 16
# with two colossal bulls; the Tachara's door and window frames of polished dark stone under cavetto cornices; the
# tombs' facades (the palace front with four engaged columns, the doorway, the king before the fire altar on the throne
# the nations carry).
# ESTIMATED: the levels (the Apadana's platform 3 m, the Tachara 2.6, the Tripylon 2, the Hadish 4 over the terrace), the
# rooms' columns where OSM gives only an outline (the halls laid out on their outlines), which columns stand and where the
# frames stand, the stair tread (40 cm), the porticoes' depths, the tombs' sizes (facades 18 m), the reliefs' figures
# (drawn after the type, not copied).
# NOT BUILT: the terrace's fortification wall up the mountain, the cisterns and drains, the Hall of 32 Columns' rooms
# beyond their column bases, the reliefs' individual nations.
#
# Frame: the site's grid -- x "east" (19 deg south of true east), z "south", y up from the plain at the terrace's west
# foot. Writes assets/architecture/persepolis.json and assets/finishes/persepolis.json (+ assets/index.json); the relief
# patterns go into assets/patterns/panels.json (persian.py).    python3 code/tools/archgen/persepolis.py
import os, sys, json, math, random, fcntl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, ROOT, write_json, rough_stone
from historicism import flight
from osmplan import Site, ATTRIBUTION
from dem import Dem, CREDIT as DEM_CREDIT
from geom import inside
import mesopotamia as M
import persian as PS

D = Doc()
A = D.add
box = lambda x0, x1, y0, y1, z0, z1, **kw: {"type": "box", "width": r4(abs(x1 - x0)), "length": r4(abs(z1 - z0)), "height": r4(y1 - y0),
                                             "at": [[r4((x0 + x1) / 2), r4(y0), r4((z0 + z1) / 2), 0]], **kw}
R = random.Random(7)
SITE = Site("persepolis", origin=(29.93539, 52.89046), yaw=19)
osm = lambda i: next(f for f in SITE.features if f.id == i)
def ext(i):
    P = osm(i).outer; xs = [p[0] for p in P]; zs = [p[1] for p in P]
    return min(xs), max(xs), min(zs), max(zs)
merl = M.Merlons(mw=0.85, mh=0.75, t=0.5, step=1.2)

# ================================================================ THE TERRACE
RISE, RUN = 0.12, 0.38                         # the Grand Stairway's riser (the engine's least) and tread
TY = r4(111 * RISE)                             # the terrace's top: 111 steps
SX0, SX1, SZ0, SZ1 = ext(95531785)              # the Stairs of All Nations' outline
LW = 7.0                                        # a lane's width (6.9 m in the books)
XW = r4(SX0 + 2 * LW)                           # the recess's back wall: the terrace's face behind the stair
T = osm(95531795).outer                          # the terrace's outline, the stair's recess cut into it
keep = [p for p in T if not (p[0] < XW - 1 and SZ0 - 0.5 < p[1] < SZ1 + 0.5)]
i = next(k for k in range(len(keep)) if keep[k][0] < XW - 1 and keep[k][1] < SZ0 and keep[(k + 1) % len(keep)][1] > SZ1)
# (the outline runs down the west face toward +z: in at the stair's north end, back out at its south end)
TPLAN = keep[:i + 1] + [[SX0 + 0.8, SZ0], [XW, SZ0], [XW, SZ1], [SX0 + 0.8, SZ1]] + keep[i + 1:]
A("terrace", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in TPLAN]}, "height": TY, "walked": True, "at": [[0, 0, 0, 0]]},
  about="the GREAT TERRACE (OSM's outline): cut from the mountain's foot and built up in great fitted blocks, 13 m over the plain on its west")
on_terrace = lambda x, z: inside(x, z, TPLAN)

# ---------------------------------------------------------------- THE STAIRS OF ALL NATIONS (the Grand Stairway)
ZC = (SZ0 + SZ1) / 2                             # its axis
N1, N2 = 63, 48                                  # the steps below and above the landings
L1, L2 = N1 * RUN, N2 * RUN
LY = r4(N1 * RISE)                               # the landings
XO0, XI0 = SX0, SX0 + LW                         # the outer lane (the lower flights), the inner lane (the upper ones, against the wall)
HALF = (SZ1 - SZ0) / 2
G0 = HALF - LW - L1                              # the lower flights' feet, either side of the middle
GT = HALF - LW - L2                              # the head platform's half length
for s, nm in ((-1, "north"), (1, "south")):
    zf = ZC + s * G0
    zl = zf + s * L1
    A(f"stair {nm} lower", flight(((XO0 + XI0) / 2, zf), (0, s), LW, 0.0, LY, run=RUN, rise=RISE),
      about="the STAIRS OF ALL NATIONS: from the plain two flights of 63 shallow steps climb apart along the terrace's face..." if s < 0 else None)
    za, zb = sorted((zl, zl + s * LW))
    A(f"stair {nm} landing", box(XO0, XW, 0, LY, za, zb, walked=True), about="...to a landing at each end..." if s < 0 else None)
    A(f"stair {nm} upper", flight(((XI0 + XW) / 2, zl), (0, -s), LW, LY, TY, run=RUN, rise=RISE, ground=0.0),
      about="...and 48 more climb back toward the middle, against the wall, to the top: 111 steps, shallow enough to ride up" if s < 0 else None)
A("stair head", box(XI0, XW, 0, TY, ZC - GT, ZC + GT, walked=True), about="the head of the stairway, where the two upper flights meet, before the Gate")
# THE PARAPETS: a low wall up the outer side of every flight and round the landings, crowned with STEPPED MERLONS
PH, PT = 0.95, 0.6
runs = []
for s in (-1, 1):
    zf = ZC + s * G0; zl = zf + s * L1
    runs.append((XO0 + PT / 2, zf, 0.0, zl, LY))
    runs.append((XI0 + PT / 2, zl, LY, ZC + s * GT, TY))
    runs.append((XO0 + PT / 2, zl, LY, zl + s * LW, LY))
walls = []
for x, z0, y0, z1, y1 in runs:
    walls.append({"type": "sweep", "step": 1.0, "profile": [[-PT / 2, -0.6], [PT / 2, -0.6], [PT / 2, PH], [-PT / 2, PH]],
                  "path": [[r4(x), r4(y0), r4(z0)], [r4(x), r4(y1), r4(z1)]]})
    L = abs(z1 - z0); n = max(1, int(L / 1.5))
    for k in range(n):
        t = (k + 0.5) / n
        merl.at.setdefault("stair", []).append([r4(x), r4(y0 + (y1 - y0) * t + PH), r4(z0 + (z1 - z0) * t), r4(Q)])
for i, w in enumerate(walls):
    A(f"stair parapet {i + 1}", w, about="the PARAPETS up the stairway's flights and round its landings" if i == 0 else None)
merl.write(D, "stair merlons", "stair", about="the STEPPED MERLONS crowning them: three courses, each narrower than the one under it")

# ================================================================ THE GATE OF ALL NATIONS (Xerxes)
gx0, gx1, gz0, gz1 = ext(95531813)
GX, GZ, GS = (gx0 + gx1) / 2, (gz0 + gz1) / 2, 25.0
GY = TY + 0.4
GH = 10.2
A("gate floor", box(GX - GS / 2, GX + GS / 2, TY, GY, GZ - GS / 2, GZ + GS / 2, walked=True), about="the GATE OF ALL NATIONS (Xerxes): its floor, a hall 25 m square")
A("gate wall footings", {"type": "enclosure", "plan": {"rect": [GS, GS]}, "thickness": 3.2, "height": 0.6, "glass": False, "interior": False, "at": [[r4(GX), GY, r4(GZ), 0]],
                         "faces": {"1": [{"openings": [{"at": 0, "width": 4.0, "sill": 0, "springing": 0.6, "head": {"profile": "flat"}}]}],
                                   "3": [{"openings": [{"at": 0, "width": 4.0, "sill": 0, "springing": 0.6, "head": {"profile": "flat"}}]}],
                                   "0": [{"openings": [{"at": 0, "width": 3.0, "sill": 0, "springing": 0.6, "head": {"profile": "flat"}}]}], "2": [{"openings": []}]}},
  about="the footings of its mud-brick walls, the rest long gone")
for s, nm in ((-1, "west"), (1, "east")):
    xw = GX + s * (GS / 2 + 0.6)
    # (each jamb 4.85 m deep: the beast's flank along its passage face, its chest and forelegs out past the outer end)
    jc = xw + s * (0.5 - 0.575)
    A(f"{nm} portal jambs", {"type": "box", "width": 4.85, "length": 2.2, "height": r4(GH + GY - TY), "at": [[r4(jc), TY, r4(GZ + d * 3.1), 0] for d in (-1, 1)]},
      about="the west portal's jambs, each carved with a colossal bull facing out to the stairway" if s < 0 else "the east portal's jambs, its human-headed winged bulls (lamassu) facing the Army Road")
    A(f"{nm} portal lintel stub", box(jc - 2.4, jc + 2.4, GY + GH, GY + GH + 0.8, GZ + 2.0, GZ + 4.2) if s < 0 else box(jc - 2.4, jc + 2.4, GY + GH, GY + GH + 0.8, GZ - 4.2, GZ - 2.0))
for s, nm, human in ((-1, "west", False), (1, "east", True)):
    xw = GX + s * (GS / 2 + 0.6)
    yaw = r4(math.atan2(s, 0))
    for d in (-1, 1):
        PS.guardian(D, f"{nm} {'lamassu' if human else 'bulls'} {'north' if d < 0 else 'south'}", (r4(xw + s * 0.5), GY, r4(GZ + d * 2.0), yaw), -s * d, human,
                    eyes=False, wings=human)
GC = [(GX + a, GZ + b) for a in (-6.25, 6.25) for b in (-6.25, 6.25)]
GR = 0.78
gate_up = PS.column(D, "gate columns", GC, GY, GR, 16.5 - PS.BASE_H["bell"](GR) - 5.0, "bell", stand={0, 3}, stumps=(0.0, 4.6, 0.0, 0.0),
                    about="the Gate's four columns, 16.5 m with their capitals: two stand, a third half-height")
PS.capital(D, "gate capital", gate_up[:1], GR, upto="calyx")
PS.frame(D, "gate south door", [(GX, GZ + GS / 2, True, 3.6, 7.2, 0.0)], GY, t=0.9, d=3.2, about="the south doorway's stone frame, toward the Apadana")
# the HOMA capital set on the ground south of the Gate, as the visitor finds it
PS.protome(D, "homa capital", [(GX + 4.0, TY, GZ + GS / 2 + 9.0)], 0.95, "griffin", yaw=0.35)

# the ARMY ROAD east to the Unfinished Gate: its walls' stone footings
ax0, ax1, az0, az1 = ext(1274042324)
for z, nm in ((az0, "north"), (az1, "south")):
    A(f"army road {nm} wall", box(GX + GS / 2 + 4.0, ax1, TY, TY + 0.7, z - 1.0, z + 1.0), about="the ARMY ROAD east from the Gate between its walls' footings" if nm == "north" else None)

# ================================================================ THE UNFINISHED GATE
ux0, ux1, uz0, uz1 = ext(435001961)
UX, UZ, US = (ux0 + ux1) / 2, (uz0 + uz1) / 2, 26.0
A("unfinished gate floor", box(UX - US / 2, UX + US / 2, TY, TY + 0.3, UZ - US / 2, UZ + US / 2, walked=True),
  about="the UNFINISHED GATE between the Army Road and the court of the Hundred Columns, left half-built in 330 BC")
PS.column(D, "unfinished gate columns", [(UX + a, UZ + b) for a in (-6.5, 6.5) for b in (-6.5, 6.5)], TY + 0.3, 0.75, 4.0, "bell", stand=set(), stumps=(1.2, 0.0, 2.6, 0.6))
for s, nm in ((-1, "north"), (1, "south")):
    zz = UZ + s * (US / 2 + 0.4)
    A(f"unfinished {nm} jambs", {"type": "box", "width": 2.2, "length": 4.6, "height": 5.5, "at": [[r4(UX + d * 3.2), TY + 0.3, r4(zz), 0] for d in (-1, 1)]},
      about="its portals' jambs, the blocks for the bull-men only roughed out" if s < 0 else None)
    A(f"unfinished {nm} blocks", {**rough_stone(2.2, 4.4, 3.2, seed=3 + s), "at": [[r4(UX + d * 3.2), TY + 0.3 + 5.5, r4(zz), 0] for d in (-1, 1)]})

# ================================================================ THE APADANA
_, _, AZN, _ = ext(95531802)
HX, HZ = -86.5, -1.0                            # the hall's middle (on the north stairway's axis, as mapped)
AY = r4(TY + 3.0)
AX0, AX1, AZ0, AZ1 = -139.0, -34.0, r4(AZN + 3.8), 55.0
A("apadana platform", box(AX0, AX1, TY, AY, AZ0, AZ1, walked=True), about="the APADANA's platform, 3 m over the terrace, its faces carved where the stairways climb it")
ST = {}
ST["north"] = PS.relief_stair(D, "apadana north stair", "-z", AZ0, HX, TY, AY, wings=(12.5, 12.5), flight=flight, merl=merl)
ST["east"] = PS.relief_stair(D, "apadana east stair", "+x", AX1, HZ, TY, AY, wings=(14.0, 14.0), flight=flight, merl=merl)
# the parapet round the rest of the platform's edge
A("apadana parapet south", box(AX0, AX1, AY, AY + 0.9, AZ1 - 0.6, AZ1))
A("apadana parapet west", box(AX0, AX0 + 0.6, AY, AY + 0.9, AZ0, AZ1))
for nm, side, (a, b) in (("north", "-z", ST["north"]["ends"]), ("east", "+x", ST["east"]["ends"])):
    lo, hi = (AX0, AX1) if side[1] == "z" else (AZ0, AZ1)
    for k, (p, q) in enumerate(((lo + (0.6 if side[1] == "z" else 0), a), (b, hi))):
        if q - p < 0.5: continue
        A(f"apadana parapet {nm} {k + 1}", box(p, q, AY, AY + 0.9, AZ0, AZ0 + 0.6) if side[1] == "z" else box(AX1 - 0.6, AX1, AY, AY + 0.9, p, q))
# THE COLUMNS: the hall's 36 on square bases, the porticoes' on bell bases; 14 stand (13 of old and one set up again)
HS = 8.7
off = [HS * (k - 2.5) for k in range(6)]
hall = [(HX + a, HZ + b) for b in off for a in off]
north = [(HX + a, HZ - 30.25 - z) for z in (6.0, 14.7) for a in off]
east = [(HX + 30.25 + x, HZ + b) for x in (6.0, 14.7) for b in off]
west = [(HX - 30.25 - x, HZ + b) for x in (6.0, 14.7) for b in off]
CR = 0.8
CAPH = (PS.CAP_H["bell"] + PS.CAP_H["calyx"] + PS.CAP_H["volutes"]) * CR + 2.9 * CR
CH = 19.5 - PS.BASE_H["square"](CR) - CAPH          # the shaft: 19.5 m with base and capital
stumps = (0.6, 1.0, 1.4, 2.2, 0.0, 0.0, 3.4)
up = {}
up["hall"] = PS.column(D, "hall columns", hall, AY, CR, CH, "square", stand={4, 5, 11}, rng=R, stumps=stumps,
                       about="the HALL's 36 columns, 6 by 6 on square bases: three stand, the rest broken to their bases and stumps")
up["north"] = PS.column(D, "north portico columns", north, AY, CR, CH + 0.25, "bell", stand={0, 2, 9}, rng=R, stumps=stumps,
                        about="the north portico's twelve on bell bases: three stand")
# (Encyclopaedia Iranica, "Apadana": the composite capital only in the hall and the north portico; the east and west
# porticoes' bull/lion protomes sat straight on the shafts' heads -- so their shafts the taller, ~15.5-16 m, and
# what stands of them now bare and broken at the top)
up["east"] = PS.column(D, "east portico columns", east, AY, CR, 16.2, "bell", stand={0, 1, 2, 3}, rng=R, stumps=stumps,
                       about="the east portico's twelve: four stand in a row, 17-18 m, their protome capitals gone from the bare heads")
up["west"] = PS.column(D, "west portico columns", west, AY, CR, 15.5, "bell", stand={6, 7, 9, 11}, rng=R, stumps=stumps,
                       about="the west portico's twelve: four stand, as tall, bare at the top as well")
PS.capital(D, "hall capitals", up["hall"][0:2], CR, upto="volutes",
           about="what is left of the composite capitals on two of the hall's columns: the bell, the calyx, the volute block")
PS.capital(D, "north capital", up["north"][1:2], CR, upto="calyx")
# the double-bull and double-lion capitals fallen and set up on the ground, as visitors see them
PS.protome(D, "fallen bull capital", [(HX - 20.0, AY, AZ0 + 4.0)], 0.95, "bull", yaw=0.2)
PS.protome(D, "fallen lion capital", [(AX1 - 4.0, AY, HZ + 26.0)], 0.95, "lion", yaw=1.4)
# RUBBLE: column drums fallen and lying where they came down, and broken blocks
drums = []
for k in range(26):
    x, z = HX + R.uniform(-44, 44), HZ + R.uniform(-48, 44)
    if min(math.hypot(x - a, z - b) for a, b in hall + north + east + west) < 2.6: continue
    drums.append([r4(x), AY, r4(z), r4(R.uniform(0, math.pi))])
A("apadana fallen drums", {"type": "loft", "axis": "x", "sides": 12, "at": drums,
                           "sections": [{"s": -0.75, "v": 0.78, "a": 0.8, "b": 0.8}, {"s": 0.75, "v": 0.78, "a": 0.78, "b": 0.78}]},
  about="RUBBLE: the columns' drums fallen and lying where they came down")
A("apadana fallen blocks", {**rough_stone(1.6, 1.0, 0.9, seed=11, sink=0.1), "at": [[r4(HX + R.uniform(-45, 45)), AY, r4(HZ + R.uniform(-50, 50)), r4(R.uniform(0, 3))] for _ in range(14)]},
  about="...and broken blocks of the capitals and walls")
# the walls' footings: the hall's four sides with their doorways; the four corner towers'
for nm, rect in (("hall north", (HX - 30.25, HX + 30.25, HZ - 32.0, HZ - 30.25)), ("hall south", (HX - 30.25, HX + 30.25, HZ + 30.25, HZ + 32.0)),
                 ("hall west", (HX - 32.0, HX - 30.25, HZ - 30.25, HZ + 30.25)), ("hall east", (HX + 30.25, HX + 32.0, HZ - 30.25, HZ + 30.25))):
    x0, x1, z0, z1 = rect
    if nm.endswith(("north", "south")): segs = [(x0, HX - 2.0, z0, z1), (HX + 2.0, x1, z0, z1)]
    else: segs = [(x0, x1, z0, HZ - 2.0), (x0, x1, HZ + 2.0, z1)]
    for k, (a, b, c, e) in enumerate(segs):
        A(f"apadana {nm} footing {k + 1}", box(a, b, AY, AY + 0.45, c, e), about="the footings of the hall's mud-brick walls, 5 m thick once" if nm == "hall north" and k == 0 else None)
for k, (cx, cz) in enumerate(((AX0 + 9.5, AZ0 + 9.5), (AX1 - 9.5, AZ0 + 9.5), (AX0 + 9.5, AZ1 - 9.5), (AX1 - 9.5, AZ1 - 9.5))):
    A(f"apadana tower footing {k + 1}", {"type": "enclosure", "plan": {"rect": [15.0, 15.0]}, "thickness": 1.6, "height": 0.45, "glass": False, "interior": False,
                                         "at": [[r4(cx), AY, r4(cz), 0]]}, about="the corner towers' footings" if k == 0 else None)

# ================================================================ THE HALL OF A HUNDRED COLUMNS
hx0, hx1, hz0, hz1 = ext(95531814)
WT = 3.4
CX0, CX1, CZ0, CZ1 = hx0 + WT + 0.3, hx1 - WT - 0.3, hz0 + 12.5, hz1 - WT - 0.3      # the hall within its walls (its portico on the north)
CY = TY + 0.35
A("hundred floor", box(hx0, hx1, TY, CY, hz0, hz1, walked=True), about="the HALL OF A HUNDRED COLUMNS (the Throne Hall, Xerxes and Artaxerxes I): its floor, 68 m square, its portico on the north")
sx, sz = (CX1 - CX0) / 10, (CZ1 - CZ0) / 10
H100 = [(CX0 + sx * (i + .5), CZ0 + sz * (j + .5)) for j in range(10) for i in range(10)]
A("hundred bases", {"type": "column", "radius": 1.05, "height": 0.5, "sides": 8, "taper": 0.78, "at": [[r4(x), CY, r4(z), 0] for x, z in H100]},
  about="the hundred columns' bases, all that is left of them (the columns 14 m, of stone, their roof of cedar)")
PORT = [(CX0 + (CX1 - CX0) * (i + .5) / 8, z) for z in (hz0 + 3.2, hz0 + 8.6) for i in range(8)]
A("hundred portico bases", {"type": "column", "radius": 1.05, "height": 0.5, "sides": 8, "taper": 0.78, "at": [[r4(x), CY, r4(z), 0] for x, z in PORT]},
  about="the north portico's sixteen")
# its walls' footings, and the stone frames of its doors (two a side, the jambs carved with the king) and window niches
A("hundred fallen drums", {"type": "loft", "axis": "x", "sides": 10, "at": [[r4(x + R.uniform(1.4, 2.4)), CY, r4(z + R.uniform(-1.5, 1.5)), r4(R.uniform(0, 3))] for x, z in R.sample(H100, 18)],
                           "sections": [{"s": -0.6, "v": 0.66, "a": 0.68, "b": 0.68}, {"s": 0.6, "v": 0.66, "a": 0.66, "b": 0.66}]},
  about="fallen drums of its columns among the bases")
for nm, (a, b, c, e) in (("north", (CX0 - WT, CX1 + WT, CZ0 - WT, CZ0)), ("south", (CX0 - WT, CX1 + WT, CZ1, CZ1 + WT)),
                         ("west", (CX0 - WT, CX0, CZ0, CZ1)), ("east", (CX1, CX1 + WT, CZ0, CZ1))):
    A(f"hundred {nm} footing", box(a, b, CY, CY + 0.5, c, e), about="the footings of its walls, 3.4 m of mud brick once" if nm == "north" else None)
mx, mz = (CX0 + CX1) / 2, (CZ0 + CZ1) / 2
DOORS = [(mx + d * 17.0, CZ0 - WT / 2, True, 3.4, 7.5, 0.0) for d in (-1, 1)] + [(mx + d * 17.0, CZ1 + WT / 2, True, 3.4, 7.5, 0.0) for d in (-1, 1)] + \
        [(CX0 - WT / 2, mz + d * 17.0, False, 3.4, 7.5, 0.0) for d in (-1, 1)] + [(CX1 + WT / 2, mz + d * 17.0, False, 3.4, 7.5, 0.0) for d in (-1, 1)]
WINS = [(mx + d, CZ0 - WT / 2, True, 2.2, 4.0, 1.4) for d in (-28.0, -6.0, 6.0, 28.0)] + \
       [(CX0 - WT / 2, mz + d, False, 2.2, 4.0, 1.4) for d in (-28.0, -6.0, 6.0, 28.0)] + [(CX1 + WT / 2, mz + d, False, 2.2, 4.0, 1.4) for d in (-28.0, -6.0, 6.0, 28.0)]
HD = PS.frame(D, "hundred doors", DOORS, CY + 0.5, t=1.0, d=WT, crown=False, about="its EIGHT DOORWAYS' jambs, carved with the king on his throne and the king fighting monsters")
HW = PS.frame(D, "hundred windows", WINS, CY + 0.5, t=0.8, d=WT, crown=False, about="the jambs of its window niches")
# the portico's colossal bulls at its two ends, broken above their bellies, facing north
for s, nm in ((-1, "west"), (1, "east")):
    xj = (CX0 + 1.6) if s < 0 else (CX1 - 1.6)
    A(f"hundred {nm} anta", {"type": "box", "width": 2.2, "length": 4.4, "height": 5.0, "at": [[r4(xj), CY, r4(hz0 + 4.6), 0]]},
      about="the portico's end walls, each carrying a colossal bull" if s < 0 else None)
    PS.guardian(D, f"hundred bull {nm}", (r4(xj - s * 1.6), CY, r4(hz0 + 4.0), math.pi), s, False, ruin=True, eyes=False)

# ================================================================ THE TACHARA (the palace of Darius)
kx0, kx1, kz0, kz1 = ext(95531822)
KY = r4(TY + 2.6)
KX0, KX1, KZ0, KZ1 = kx0 + 0.5, kx1 - 0.5, kz0 + 0.5, kz1 - 7.0
KXC = (KX0 + KX1) / 2
A("tachara platform", box(KX0, KX1, TY, KY, KZ0, KZ1, walked=True), about="the TACHARA, the palace of Darius, on its own platform, facing south")
ST["tachara"] = PS.relief_stair(D, "tachara stair", "+z", KZ1, KXC, TY, KY, wings=(4.5, 4.5), panel=4.4, w=5.6, outer=False,
                                registers=(("guards", "guards", "guards"), ("guards", "guards", "guards")), flight=flight, merl=merl)
for nm, (a, b) in (("west", (KX0, ST["tachara"]["ends"][0])), ("east", (ST["tachara"]["ends"][1], KX1))):
    if b - a > 0.5: A(f"tachara parapet {nm}", box(a, b, KY, KY + 0.9, KZ1 - 0.6, KZ1))
# the hall (12 columns: their bases), the portico (8), and the stone frames that stand where the walls were
TH0, TH1 = KZ0 + 8.0, KZ0 + 23.5                 # the hall's north and south walls
HXW = 7.75
A("tachara hall bases", {**PS.bell_base(0.42, sides=8), "at": [[r4(KXC + a), KY, r4(TH0 + 3.9 * (j + .5) + 0.3), 0] for a in (-3.9, 0.0, 3.9) for j in range(4)]},
  about="the bases of the hall's twelve columns (wooden, plastered and painted)")
A("tachara portico bases", {**PS.bell_base(0.42, sides=8), "at": [[r4(KXC + 3.9 * (i - 1.5)), KY, r4(z), 0] for i in range(4) for z in (TH1 + 3.5, TH1 + 7.5)]},
  about="the portico's eight")
FR = [(KXC, TH1, True, 2.4, 5.6, 0.0), (KXC - 5.0, TH1, True, 1.8, 4.4, 1.4), (KXC + 5.0, TH1, True, 1.8, 4.4, 1.4),        # the portico to the hall
      (KXC - HXW, TH0 + 7.75, False, 2.2, 5.0, 0.0), (KXC + HXW, TH0 + 7.75, False, 2.2, 5.0, 0.0),                           # the side doors
      (KXC - HXW, TH0 + 2.6, False, 1.6, 4.0, 1.4), (KXC + HXW, TH0 + 2.6, False, 1.6, 4.0, 1.4),
      (KXC - HXW, TH0 + 12.9, False, 1.6, 4.0, 1.4), (KXC + HXW, TH0 + 12.9, False, 1.6, 4.0, 1.4),
      (KXC, TH0, True, 2.2, 5.0, 0.0), (KXC - 12.5, TH1, True, 1.6, 4.0, 1.4), (KXC + 12.5, TH1, True, 1.6, 4.0, 1.4),          # the back door, the side rooms' windows
      (KXC - 12.5, TH0 + 4.0, True, 1.6, 4.0, 0.0), (KXC + 12.5, TH0 + 4.0, True, 1.6, 4.0, 0.0)]
TF = PS.frame(D, "tachara", FR, KY, about="the stone DOOR AND WINDOW FRAMES of the Tachara -- dark, polished like mirrors -- standing where the mud-brick walls between them are gone")

# ================================================================ THE TRIPYLON (the Council Hall)
tx0, tx1, tz0, tz1 = ext(95531793)
PY = r4(TY + 2.0)
PX0, PX1, PZ0, PZ1 = tx0 + 0.2, tx1 - 0.2, tz0 + 4.4, tz1 - 0.3
PXC = (PX0 + PX1) / 2
A("tripylon platform", box(PX0, PX1, TY, PY, PZ0, PZ1, walked=True), about="the TRIPYLON (the Council Hall) between the Apadana and the Hundred Columns, on its platform")
ST["tripylon"] = PS.relief_stair(D, "tripylon stair", "-z", PZ0, PXC, TY, PY, wings=(0.4, 0.4), panel=3.6, w=4.0, outer=False,
                                 registers=(("nobles",) * 3, ("nobles",) * 3), flight=flight, merl=None)
A("tripylon bases", {**PS.bell_base(0.5, sides=8), "at": [[r4(PXC + a), PY, r4(PZ0 + 18.0 + b), 0] for a in (-4.2, 4.2) for b in (-4.2, 4.2)]},
  about="its hall's four columns: their bases")
PF = PS.frame(D, "tripylon doors", [(PXC, PZ0 + 9.5, True, 2.6, 6.0, 0.0), (PX0 + 0.9, PZ0 + 18.0, False, 2.6, 6.0, 0.0), (PX1 - 0.9, PZ0 + 18.0, False, 2.6, 6.0, 0.0),
                                      (PXC, PZ1 - 3.0, True, 2.6, 6.0, 0.0)], PY, t=0.9, d=1.8, crown=False,
              about="its three doorways' tall jambs (the Tripylon: three gates), the king and his crown prince carved on them")

# ================================================================ THE HADISH (the palace of Xerxes) and the later palaces
dx0, dx1, dz0, dz1 = ext(95531809)
DY = r4(TY + 4.0)
DX0, DX1, DZ0, DZ1 = dx0 + 2.0, dx1 - 0.5, dz0 + 0.5, dz1 - 0.5
A("hadish platform", box(DX0, DX1, TY, DY, DZ0, DZ1, walked=True), about="the HADISH, Xerxes's palace, on the terrace's highest rock")
ST["hadish"] = PS.relief_stair(D, "hadish stair", "-x", DX0, 124.0, TY, DY, wings=(0.4, 0.4), panel=4.0, w=4.4, run=0.35, outer=False,
                               registers=(("guards",) * 3, ("guards",) * 3), flight=flight, merl=None)
A("hadish east flight", flight((DX1 + 8.0, 129.6), (-1, 0), 3.6, TY, DY, run=0.32, rise=0.16), about="the east stair down to the Queen's palace's court")
DHX, DHZ, DS = (DX0 + DX1) / 2, DZ0 + 46.0, 6.4
A("hadish hall bases", {"type": "column", "radius": 0.85, "height": 0.45, "sides": 10, "at": [[r4(DHX + DS * (i - 2.5)), DY, r4(DHZ + DS * (j - 2.5)), 0] for i in range(6) for j in range(6)]},
  about="its hall's 36 column bases (the columns were of wood)")
A("hadish portico bases", {"type": "column", "radius": 0.85, "height": 0.45, "sides": 10, "at": [[r4(DHX + DS * (i - 2.5)), DY, r4(z), 0] for i in range(6) for z in (DZ0 + 6.0, DZ0 + 12.0)]})
DF = PS.frame(D, "hadish doors", [(DHX + d, DHZ - 21.0, True, 2.6, 6.2, 0.0) for d in (-10.0, 0.0, 10.0)] + [(DHX + d, DHZ - 21.0, True, 2.0, 4.6, 1.2) for d in (-17.0, -5.0, 5.0, 17.0)],
              DY, t=0.85, d=2.2, crown=False, about="the jambs of its north doorways and windows, the king and his attendants on them")
for nm, i in (("palace h", 95531811), ("palace g", 95531800)):
    x0, x1, z0, z1 = ext(i)
    y = TY + 1.2
    A(f"{nm} platform", box(x0 + 1.0, x1 - 1.0, TY, y, z0 + 1.0, z1 - 1.0, walked=True),
      about={"palace h": "PALACE H (Artaxerxes I's, as OSM names it): its platform and column bases", "palace g": "PALACE G (Artaxerxes III's): its platform and column bases"}[nm])
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    A(f"{nm} bases", {"type": "column", "radius": 0.6, "height": 0.35, "sides": 8, "at": [[r4(cx + 4.5 * (a - 1.5)), y, r4(cz + 4.5 * (b - 1.5)), 0] for a in range(4) for b in range(4)]})
    Lf = round((y - TY) / 0.15) * 0.32
    if nm == "palace g": A(f"{nm} flight", flight((cx, z1 - 1.0 + Lf), (0, -1), 4.0, TY, y, run=0.32, rise=0.15))
    else: A(f"{nm} flight", flight((cx, z0 + 1.0 - Lf), (0, 1), 4.0, TY, y, run=0.32, rise=0.15))

# ================================================================ THE QUEEN'S PALACE (the reconstructed wing: the museum)
qx0, qx1, qz0, qz1 = ext(95531805)
A("harem reconstructed", box(qx0, qx1, TY, TY + 7.5, qz0 + 9.0, qz1, flatRoof=True),
  about="the HAREM of Xerxes's west wing, rebuilt in mud brick by the Oriental Institute in the 1930s (the site's museum)")
# its portico 9 m deep: two rows of slim columns, their heads dark timber brackets under the flat roof
QW = qx1 - qx0
nq = max(4, int(round(QW / 4.2)))
HPC = [(qx0 + QW * (i + .5) / nq, qz0 + z_) for z_ in (2.2, 5.8) for i in range(nq)]
A("harem portico columns", {"type": "column", "radius": 0.3, "height": 6.45, "sides": 10, "at": [[r4(x), TY, r4(z), 0] for x, z in HPC]},
  about="its deep PORTICO, rebuilt: slim columns in two rows")
A("harem portico brackets", {"type": "box", "width": 1.6, "length": 0.55, "height": 0.3, "at": [[r4(x), TY + 6.45, r4(z), 0] for x, z in HPC]},
  about="their double-bracket heads and the beams on them, of dark timber")
A("harem portico beams", {"type": "box", "width": r4(QW), "length": 0.6, "height": 0.25, "at": [[r4(qx0 + QW / 2), TY + 6.75, r4(qz0 + z_), 0] for z_ in (2.2, 5.8)]})
A("harem portico roof", box(qx0, qx1, TY + 7.0, TY + 7.6, qz0, qz0 + 9.0, flatRoof=True))
# the facade's ORIGINAL stone frames, set back into the rebuilt walls: doors and windows under cavetto cornices
nf = max(3, int(QW // 7.0))
QF = []
for i in range(nf):
    cx = qx0 + QW * (i + .5) / nf
    QF.append((cx, qz0 + 9.0, True, 2.0, 4.6, 0.0) if i in (nf // 2, (nf - 1) // 2) or nf < 4 and i == 1 else (cx, qz0 + 9.0, True, 1.6, 3.6, 1.0))
PS.frame(D, "museum frames", QF, TY, t=0.6, d=1.0, lintel=0.6, gorge=0.55, about="the original dark stone door and window frames, reset in the museum's facade")
for k, (cx, cz, ax, w, h, sill) in enumerate(QF):
    A(f"museum opening {k + 1}", box(cx - w / 2, cx + w / 2, TY + sill, TY + h, cz - 0.08, cz))
D.first(["terrace"])
for n_ in ("harem portico roof",): D.build.remove(n_); D.build.append(n_)
fx0, fx1, fz0, fz1 = ext(95531815)
A("harem bases", {"type": "column", "radius": 0.55, "height": 0.3, "sides": 6, "at": [[r4(fx0 + 6 + 4.6 * i), TY, r4(fz0 + 60 + 4.6 * j), 0] for i in range(18) for j in range(6) if fx0 + 6 + 4.6 * i < qx0 - 3]},
  about="the rest of the Queen's palace: its column bases")

# ================================================================ THE TREASURY and the Hall of 32 Columns
rx0, rx1, rz0, rz1 = ext(95531781)
A("treasury floor", box(rx0 + 1, rx1 - 1, TY, TY + 0.25, rz0 + 1, rz1 - 1, walked=True), about="the TREASURY, its storerooms and halls, dug out by Schmidt: their floors, column bases and wall footings")
TB = []
for (a, b, c, e, n, m) in ((rx0 + 4, rx1 - 4, rz0 + 4, rz0 + 52, 11, 9), (rx0 + 4, rx0 + 46, rz0 + 60, rz1 - 6, 6, 12), (rx0 + 52, rx1 - 4, rz0 + 60, rz0 + 110, 4, 7)):
    TB += [(a + (b - a) * (i + .5) / n, c + (e - c) * (j + .5) / m) for i in range(n) for j in range(m)]
A("treasury bases", {"type": "column", "radius": 0.6, "height": 0.3, "sides": 6, "at": [[r4(x), TY + 0.25, r4(z), 0] for x, z in TB]},
  about="the bases of the halls' wooden columns, hundreds of them")
for k, (a, b, c, e) in enumerate(((rx0 + 1, rx1 - 1, rz0 + 1, rz0 + 2.5), (rx0 + 1, rx1 - 1, rz1 - 2.5, rz1 - 1), (rx0 + 1, rx0 + 2.5, rz0 + 1, rz1 - 1), (rx1 - 2.5, rx1 - 1, rz0 + 1, rz1 - 1),
                                  (rx0 + 1, rx1 - 1, rz0 + 55, rz0 + 57), (rx0 + 48, rx0 + 50, rz0 + 57, rz1 - 1), (rx0 + 50, rx1 - 1, rz0 + 113, rz0 + 115))):
    A(f"treasury footing {k + 1}", box(a, b, TY + 0.25, TY + 0.75, c, e), about="the footings of its walls" if k == 0 else None)
gx0_, gx1_, gz0_, gz1_ = ext(95531787)
A("hall 32 bases", {"type": "column", "radius": 0.6, "height": 0.3, "sides": 6, "at": [[r4(gx0_ + 6 + 7.4 * i), TY, r4(gz0_ + 8 + 6.0 * j), 0] for i in range(4) for j in range(8)]},
  about="the HALL OF 32 COLUMNS by the guard house: its bases")

# ================================================================ THE MOUNTAIN and the ROYAL TOMBS cut into it
DEM = Dem("persepolis")
Y0 = 1616.0                                      # the plain at the terrace's west foot (m above the sea)
c19, s19 = math.cos(math.radians(19)), math.sin(math.radians(19))
dem = lambda x, z: DEM(x * c19 + z * s19, -x * s19 + z * c19) - Y0
TOMBS = {}
TD = 14.0                                        # the rock block's depth into the mountain
for nm, i, W in (("tomb iii", 95531791, 18.0), ("tomb ii", 630479661, 16.0)):
    P = osm(i).outer
    # the facade: the forecourt's uphill (east) end, looking back west down the slope
    e = max(range(len(P)), key=lambda k: P[k][0] + P[(k + 1) % len(P)][0])
    a, b = P[e], P[(e + 1) % len(P)]
    mx_, mz_ = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    nx, nz = -(b[1] - a[1]), (b[0] - a[0]); L = math.hypot(nx, nz); nx, nz = nx / L, nz / L
    if nx > 0: nx, nz = -nx, -nz
    cxp, czp = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
    foot = r4(min(dem(mx_ + nx * 6, mz_ + nz * 6), dem(cxp, czp)))
    TOMBS[nm] = dict(poly=P, face=(mx_, mz_), n=(nx, nz), foot=foot, W=W, yaw=math.atan2(nx, nz))
XG0, XG1, ZG0, ZG1, CELL = 120.0, 420.0, -250.0, 450.0, 10.0
nx_, nz_ = int((XG1 - XG0) / CELL) + 1, int((ZG1 - ZG0) / CELL) + 1
def hill(x, z):
    w = min(1.0, max(0.0, (x - 125.0) / 40.0))
    h = dem(x, z) * w
    for t in TOMBS.values():                     # (the forecourts cut down to the tombs' feet)
        fx, fz = t["face"]
        # (the forecourt and the ground under the rock block cut down to the tomb's foot; behind the block the mountain
        #  stands up as the cliff the tomb is cut in, the block's top its brow)
        nx, nz = t["n"]; back = -((x - fx) * nx + (z - fz) * nz); lat = abs((x - fx) * nz - (z - fz) * nx)
        if math.hypot(x - fx, z - fz) < 8.0 or (-12.0 < back < 0.0 and lat < t["W"] / 2 + 2.0) or (0.0 <= back < TD and lat < t["W"] / 2 - 1.0):
            h = min(h, t["foot"])
        elif -2.0 < back < TD and lat < t["W"] / 2 + 22.0:   # (the rock either side of the block: the block sunk in its cut)
            h = max(h, t["foot"] + 26.0 - 0.9 * max(0.0, lat - t["W"] / 2 - 6.0) - 0.5 * max(0.0, -back))
        elif TD <= back < 45.0 and lat < t["W"] / 2 + 14.0:
            h = max(h, t["foot"] + 25.0 - 0.5 * max(0.0, back - TD - 6.0) - 0.6 * max(0.0, lat - t["W"] / 2 - 2.0))
    if on_terrace(x, z) or on_terrace(x - 6, z) : h = min(h, TY - 0.6)
    return h
# (the land falls away smoothly over its last 60-80 m to the north, south and east: no cut edge, no skirt)
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u)))
edge = lambda i, j: smooth(min(j, nz_ - 1 - j) / 6.0) * smooth((nx_ - 1 - i) / 8.0)
HG = [[hill(XG0 + i * CELL, ZG0 + j * CELL) * edge(i, j) for i in range(nx_)] for j in range(nz_)]
rows = []
for j in range(nz_):
    row = []
    for i in range(nx_):
        near = [HG[jj][ii] for jj in range(max(0, j - 1), min(nz_, j + 2)) for ii in range(max(0, i - 1), min(nx_, i + 2))]
        row.append(str(round(HG[j][i] * 10)) if max(near) > 1.0 else "-")
    rows.append(" ".join(row))
A("mountain", {"type": "terrain", "origin": [XG0, ZG0], "cell": CELL, "scale": 0.1, "bottom": False, "heights": rows},
  about="the KUH-E RAHMAT, the Mount of Mercy, rising behind the terrace (" + DEM_CREDIT + ")")
for nm, t in TOMBS.items():
    fx, fz = t["face"]; nx, nz = t["n"]
    PS.tomb_facade(D, nm, (fx + nx * 0.5, t["foot"], fz + nz * 0.5), t["yaw"], W=t["W"], H=24.0, depth=TD,
                   about={"tomb iii": "the TOMB OF ARTAXERXES III (as OSM names it), cut into the mountain over the terrace",
                          "tomb ii": "the TOMB OF ARTAXERXES II (as OSM names it), further south on the slope"}[nm])
    A(f"{nm} forecourt", box(fx + nx * 9.0 - 6.0, fx + nx * 9.0 + 6.0, t["foot"] - 0.3, t["foot"], fz + nz * 9.0 - 6.0, fz + nz * 9.0 + 6.0, walked=True))

merl.write(D, "parapet merlons", "stone", about="the stepped merlons on the platforms' parapets")

ABOUT = ("PERSEPOLIS (Fars, Iran; Darius I from c. 518 BC, burnt 330 BC) as its ruins stand, on OpenStreetMap's plan (x along the site's grid, 19 deg off "
         "north; z south): the GREAT TERRACE, 13 m over the plain on its west, against the Kuh-e Rahmat; the STAIRS OF ALL NATIONS in a recess of its "
         "west face, 111 shallow steps a side doubling back on two landings, parapets crowned with stepped merlons; the GATE OF ALL NATIONS, its "
         "west portal's colossal BULLS and its east portal's human-headed winged LAMASSU, two of its four columns standing, the homa capital on "
         "the ground; the ARMY ROAD to the UNFINISHED GATE; the APADANA on its 3 m platform -- 72 columns on square and bell bases, 14 standing "
         "19.5 m, two with the broken stages of their capitals, the double-bull and double-lion capitals on the ground -- its NORTH and EAST "
         "STAIRWAYS carved with the court, the guards and the tribute of the nations, the lion attacking the bull, the central panel; the HALL OF "
         "A HUNDRED COLUMNS' bases and door jambs and its portico's broken bulls; the TACHARA's dark stone door and window frames under cavetto "
         "cornices; the TRIPYLON's tall jambs; the HADISH on the highest rock; the later palaces; the Queen's palace's rebuilt wing (the museum); the "
         "TREASURY's hundreds of column bases; and in the mountain behind, the two ROYAL TOMBS -- the palace front with its four columns and "
         "doorway, the king before the fire altar on the throne the nations carry. Grey limestone. Plan " + ATTRIBUTION.replace("(c)", "(c)") +
         "; mountain " + DEM_CREDIT + ". (code/tools/archgen/persepolis.py, persian.py)")
D.write("assets/architecture/persepolis.json", name="Persepolis", about=ABOUT, params={"detail": 3}, era="-518-today", region="Persia",
        railing={"type": "stone", "height": 1.0})

# ================================================================ THE FINISH
PS.install()
P = D.parts
def named(*pre, ends=None):
    return [n for n in P if n.startswith(pre) and (ends is None or n.endswith(ends))]
bands = {}
for st in ST.values():
    for pat, nms in st["bands"].items(): bands.setdefault(pat, []).extend(nms)
PALETTE = PS.PALETTE
rules = [
    {"parts": ["terrace", "stair north landing", "stair south landing", "stair head"], "surface": "wall", "pattern": "stone/inca polygonal",
     "palette": "persepolis-terrace", "scale": 1.6,
     "_about": "the terrace's great blocks, fitted to each other without mortar (large and flat, the tones close)"}]
for pat, nms in sorted(bands.items()):
    rules.append({"parts": nms, "pattern": "panels/" + pat, "whole": True, "align": "part", "_about": "a register of the stairways' reliefs"})
rules.append({"parts": [n for st in ST.values() for n in st["rosettes"]], "pattern": "panels/persepolis rosettes", "whole": True, "align": "part",
              "_about": "the band of rosettes over the registers"})
rules.append({"parts": [ST[k]["panel"] for k in ST], "pattern": "panels/persepolis stair centre", "whole": True, "align": "part",
              "_about": "the central panels: the guards before the tablet, the winged disc"})
for st in ST.values():
    for nm in st["plaques"]:
        flip, k = st["flips"][nm]
        rules.append({"parts": [nm], "pattern": "panels/persepolis lion bull" + ("" if k == 1.0 else f" {int(k * 100)}") + (" left" if flip else ""),
                      "whole": True, "align": "part", "_about": "the lion attacking the bull"})
rules.append({"parts": [n for n in named("tachara jambs") if n.endswith((" 56", " 50"))], "pattern": "panels/persepolis king", "whole": True, "align": "part",
              "palette": "persepolis-polished", "_about": "the doorways' jambs: the king under his parasol, attendants behind"})
rules.append({"parts": named("tachara jambs", "tachara lintels", "tachara cornice", "tachara sill"), "pattern": "stone/marble", "palette": "persepolis-polished",
              "_about": "the Tachara's frames: the dark grey stone polished like a mirror (the 'hall of mirrors')"})
rules.append({"parts": named("hundred doors jambs", "tripylon doors jambs", "hadish doors jambs"), "pattern": "panels/persepolis king", "whole": True, "align": "part",
              "_about": "the doorways' jambs carved with the king"})
for nm in TOMBS:
    rules.append({"parts": [f"{nm} upper relief"], "pattern": "panels/persepolis tomb relief", "whole": True, "align": "part", "_about": "the tomb's upper register"})
    rules.append({"parts": [f"{nm} doorway"], "color": "#2a2622", "_about": "the doorway's dark"})
rules.append({"parts": named("hall columns shafts", "north portico columns shafts", "east portico columns shafts", "west portico columns shafts", "gate columns shafts")
              + named("hall columns stumps", "north portico columns stumps", "east portico columns stumps", "west portico columns stumps", "gate columns stumps"),
              "pattern": "stone/fluted", "palette": PALETTE, "_about": "the fluted shafts (48 flutes)"})
rules.append({"parts": [n for n in P if n.endswith(("pupils", "eye sockets", "nostrils", "mouth"))], "color": "#4e4a44",
              "_about": "the deep-cut eyes, nostrils and mouths of the guardians, in shadow"})
rules.append({"parts": [n for n in P if n.startswith(("west bulls", "east lamassu", "fallen ", "homa ", "hundred bull", "hall capitals", "north capital", "gate capital", "apadana fallen"))
                        or " capitals " in n],
              "pattern": "stone/plaster", "palette": PALETTE, "_about": "the carved stone of the guardians and the capitals, smooth, without courses"})
rules.append({"parts": named("museum frames"), "pattern": "stone/marble", "palette": "persepolis-polished",
              "_about": "the museum's original frames, the dark polished stone"})
rules.append({"parts": named("museum opening"), "color": "#2e2924", "_about": "the doorways and windows, dark"})
rules.append({"parts": ["harem portico brackets", "harem portico beams"], "color": "#4a3b2c", "_about": "the portico's timber brackets and its beamed roof's edge"})
rules.append({"parts": ["harem portico columns"], "pattern": "stone/plaster", "palette": "persepolis-mudbrick", "_about": "its slim plastered columns"})
rules.append({"parts": named("harem reconstructed", "harem portico roof"), "pattern": "stone/plaster", "palette": "persepolis-mudbrick",
              "_about": "the rebuilt wing's mud-brick walls, plastered with straw-mud, warmer and darker than the stone"})
rules.append({"parts": named("harem"), "pattern": "stone/plaster", "palette": PALETTE, "_about": "the Queen's palace's column bases"})
rules.append({"parts": ["mountain"], "pattern": "stone/sand", "palette": "persepolis-rock", "_about": "the mountain's bare grey-brown limestone and scree"})
rules.append({"parts": [f"{nm} palace front" for nm in TOMBS], "color": "#8b857b", "_about": "the palace front's field, cut back into the rock's shadow"})
rules.append({"parts": named("tomb"), "surface": "wall", "pattern": "stone/plaster", "palette": PALETTE, "_about": "the dressed rock of the tombs"})
rules += [{"surface": "floor", "pattern": "stone/sand", "palette": "sandstone", "_about": "the terrace's dust and gravel"},
          {"pattern": "stone/ashlar fine", "palette": PALETTE, "_about": "everything the grey limestone of the Kuh-e Rahmat"}]
fin = {"name": "Persepolis", "building": "architecture/persepolis",
       "_about": "Persepolis (written by code/tools/archgen/persepolis.py): grey limestone throughout -- the terrace's fitted blocks, the fluted columns, the reliefs (panels/persepolis ..., persian.py) -- the Tachara's frames dark and polished, on the pale dusty ground of the terrace.",
       "stone": {"color": "#a9a398", "accent": "#8e887d", "pat": "ashlar"}, "rules": rules}
write_json("assets/finishes/persepolis.json", fin)

p = os.path.join(ROOT, "assets", "index.json")
lock = open("/home/martin/store/apps/multiverse/temp/index.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
try:
    idx = json.loads(open(p).read()); changed = False
    cats = {c["name"]: c for c in idx["categories"]}
    for cat, path in (("Architecture", "architecture/persepolis"), ("Finishes", "finishes/persepolis")):
        if path not in cats[cat]["paths"]: cats[cat]["paths"].append(path); changed = True
    if changed:
        with open(p, "w") as f: json.dump(idx, f, indent=2, ensure_ascii=False); f.write("\n")
finally:
    fcntl.flock(lock, fcntl.LOCK_UN)
print("persepolis: parts", len(D.parts), "index", "added" if changed else "unchanged")
