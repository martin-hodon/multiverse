# THE STEP PYRAMID OF DJOSER, Saqqara -- Imhotep, c. 2670-2650 BC: the first monumental building of cut stone, six
# mastabas set one on another inside a walled precinct of fine white limestone.
# PLAN FROM THE SURVEY (2026-12-22): OpenStreetMap's Saqqara (code/tools/archgen/osm/djoser.json, (c) OpenStreetMap contributors,
# ODbL 1.0) turned -3.84 deg so the enclosure runs square to the frame; origin the enclosure's middle. Taken from it: the
# enclosure's line (its restored north and south stretches and the east wall's bastions round the entrance, 268 x 536 m on
# the walls' middle line), the pyramid's middle (5.8, 20.0: a little east and south of the precinct's middle), the mortuary
# temple on the north face (x -14.9..39.7) with the serdab against the face just east of it, the House of the North
# (x 66..101, z -98..-58) and of the South (x 88..129, z -35..22), the Heb-Sed court's two rows of chapels (west x 64..95,
# east x 112..133, z 74..185), Temple T, the entrance colonnade's roof (x 76..131, 11 m wide, on z 243.5) and the entrance
# bastion outside it (10.4 m, 4.5 m out), the South Court's altar at the pyramid's foot and one pair of B-shaped markers
# (z 132), the South Tomb's mastaba (x -47..-3, z 233..250), the north altar.
# SOURCED (Wikipedia, Pyramid of Djoser): the pyramid 121 m east-west by 109 m north-south and 62.5 m high, six steps; the
# enclosure wall 10.5 m high, over 1.6 km round, 1,680 niches 9 m tall, 14 larger bastions with false double doors and a
# 15th near the south-east corner with the only real entrance; the corridor through the wall 1.05 m wide; the colonnade's
# 40 engaged columns (two rows of twenty) nearly 6 m tall and its transverse hall of eight columns, linked in pairs, 5 m;
# the central shaft 7 m square and 28 m deep, entered from the north side; the serdab's two eye holes in its north wall;
# the Heb-Sed court's three flat-roofed chapels at each end and fluted columns on the west side's others. The House of the
# North's three papyrus columns and the House of the South's lotus column in the recesses east of their courts (Odyssey
# Adventures' plan text, ancientegyptonline).
# ESTIMATED: the steps' heights (11.4 down to 9.5 m), terraces and face (74 deg); the bastions' rhythm (one 2.8 m bastion
# standing 1.6 m out every ~6.4 m, as the surveyed east stretch shows) and where along each side the false doors stand;
# the colonnade's cross-section (nave 3 m between the column faces, tongue walls to the side walls, a clerestory over the
# nave, the roof carved as logs); the chapels' sizes and counts (13 west, 12 east); the Houses' fronts; the second pair of
# B markers; the South Tomb chapel's panelled wall and its cobra frieze along the south of the South Court.
# AS IT STANDS (critic r1, 2026-12-22): Lauer's restored stretch whole and panelled -- the east wall from the south-east
# corner to past the Heb-Sed court (z > 60) and the south wall's east end (x > 60), with the true gate and two false doors --
# the rest of the wall its core's lowest courses, 2-4 m, broken off, with bastion and false-door stubs; the South Tomb's
# cobra wall restored; the pyramid weathered to its core, its arrises broken back, heaps of fallen blocks and talus round
# its foot, patches of the white casing low down; the serdab leaning on the face at its batter.
# NOT BUILT: the galleries and shafts under the pyramid (the north trench is marked down to 3.4 m, where its passage goes
# on under the face), the dry moat round the precinct, the western massifs, the north court's cross walls.
# Frame: +x east, +z south (north is -z), y up from the desert.
#     python3 code/tools/archgen/djoser.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, rough_stone, tiles, split
from geom import clip, area2
from egypt import side_box, boxes, palace_facade, reed_plan, papyrus_plan, umbel, bud, uraeus, curved_top
from stairs import top_flight
from statuary import statue, FACE_NZ

NAME = "djoser"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
def bx(x0, z0, x1, z1, y0, y1, **kw):
    return box(x1 - x0, z1 - z0, y1 - y0, [[r4((x0 + x1) / 2), r4(y0), r4((z0 + z1) / 2), 0]], **kw)

# ---------------------------------------------------------------- THE FRAME (the survey's numbers)
X0, Z0 = 135.5, 270.5                          # the enclosure's curtain faces outside (277 x 545 over the false doors)
WT, H = 4.0, 10.5                              # the wall's core, its height
X1, Z1 = X0 - WT, Z0 - WT                      # its inner faces
PX, PZ = 5.8, 20.0                             # the pyramid's middle
W0, L0 = 121.0, 109.0                          # its foot (east-west, north-south)
ZC = 243.5                                     # the entrance colonnade's axis
TR = (-7.0, -60.5, -3.0, -34.5)                # the north entrance trench (cut through the desert floor)

ground = split(tiles(-160.0, -295.0, 160.0, 295.0, [TR, (PX - W0 / 2 + .5, PZ - L0 / 2 + .5, PX + W0 / 2 - .5, PZ + L0 / 2 - .5)]), 120.0)   # (none under the pyramid)
D.slabs("desert", [(a, b, c, d) for a, b, c, d in ground], -.5, h=.5, walked=True, about="the desert plateau of Saqqara")

# ---------------------------------------------------------------- THE PYRAMID: six battered steps
STEPS = [11.4, 11.0, 10.5, 10.2, 9.9, 9.5]
BAT = math.radians(74)
TER = 4.6
def crect(w, l, c):
    """a w x l rectangle's plan with its corners chamfered c (the arrises broken back)"""
    a, b = w / 2, l / 2
    return [[r4(x), r4(z)] for x, z in ((a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b))]
CHAM = [.8, 1.2, 1.8, 2.4, 2.8, 3.2]                    # the corners broken back, more the higher
y, w, l = 0.0, W0, L0
TERR = []
for k, h in enumerate(STEPS):
    out = h / math.tan(BAT)
    tw, tl = w - 2 * out, l - 2 * out
    A(f"step {k + 1}", {"type": "prism", "plan": {"points": crect(tw, tl, CHAM[k])}, "height": r4(h), "batter": {"out": r4(out)}, "flatRoof": True,
                        "at": [[PX, r4(y), PZ, 0]]},
      about="the STEP PYRAMID: six mastabas of diminishing size one on another, each face leaning in at about 74 deg, 62.5 m high, "
            "121 m east-west by 109 north-south at the foot" if k == 0 else None)
    # the accretion layers: the faces weathered back between harder courses, two ledges a step
    for j, f in enumerate((.34, .68)):
        o = out * (1 - f)
        A(f"step {k + 1} ledge{'' if j == 0 else ' 2'}", {"type": "prism", "plan": {"points": crect(tw + 2 * o + .5, tl + 2 * o + .5, CHAM[k] + .4 * o)}, "height": .45, "flatRoof": True,
                                                          "at": [[PX, r4(y + h * f), PZ, 0]]},
          about="the accretion layers' coursing standing out as ledges, the core blocks weathered back between them" if k == 0 and j == 0 else None)
    TERR.append((y + h, tw, tl))
    y += h; w, l = tw - 2 * TER, tl - 2 * TER
TOP = y
# the white Tura casing left low down (south face by the altar, east, and north by the serdab), and the scree round the foot
for nm, (along, lw, hh) in (("south", (PX - 10.0, 44.0, 3.6)), ("east", (PZ + 8.0, 34.0, 3.6)), ("north", (PX + 22.0, 18.0, 2.4))):
    o = hh / math.tan(BAT); n_ = .7 + o - .4                     # 1.4 m thick, its face 0.4 m proud of the step's
    cx, cz, rw, rl = {"south": (along, PZ + L0 / 2 - n_, lw, 1.4), "east": (PX + W0 / 2 - n_, along, 1.4, lw), "north": (along, PZ - L0 / 2 + n_, lw, 1.4)}[nm]
    A(f"casing {nm}", {"type": "prism", "plan": {"rect": [r4(rw), r4(rl)]}, "height": hh, "batter": {"out": r4(o)}, "at": [[r4(cx), 0, r4(cz), 0]]},
      about="patches of the fine white Tura casing still on the lowest step" if nm == "south" else None)
import random
RS = random.Random(11)
SIZES = [(.7, .55, .45), (1.3, 1.0, .8), (2.1, 1.5, 1.1), (3.0, 2.2, 1.5)]
CASE = [(-26.0, 18.0, "s"), (PZ - 9.0, PZ + 25.0, "e"), (18.0, 38.0, "n")]          # the casing patches, kept clear
heaps = []                                                     # (along-face param, face) centres of the heaps
for face, n in (("s", 7), ("e", 5), ("w", 3), ("n", 2)):
    for k in range(n):
        heaps.append((face, RS.uniform(-1, 1) * (1 - .15 * RS.random())))
for cx in (-1, 1):                                             # and one at every corner
    for cz in (-1, 1): heaps.append(("c", (cx, cz)))
stones = {k: [] for k in range(len(SIZES))}
def clear(px, pz):
    if pz < PZ and (TR[0] - 3 < px < TR[2] + 3 or 36 < px < 50): return False           # the trench, the serdab
    for a, b, f in CASE:
        if f == "s" and pz > PZ + L0 / 2 - 2 and a - 2 < px < b + 2: return False
        if f == "e" and px > PX + W0 / 2 - 2 and a - 2 < pz < b + 2: return False
        if f == "n" and pz < PZ - L0 / 2 + 2 and a - 2 < px < b + 2: return False
    return True
for face, t in heaps:
    if face == "c": hx, hz = PX + t[0] * (W0 / 2 + 1.5), PZ + t[1] * (L0 / 2 + 1.5)
    elif face in "sn": hx, hz = PX + t * (W0 / 2 - 6), PZ + (1 if face == "s" else -1) * (L0 / 2 + 2.0)
    else: hx, hz = PX + (1 if face == "e" else -1) * (W0 / 2 + 2.0), PZ + t * (L0 / 2 - 6)
    for j in range(RS.randint(3, 5)):
        sz = RS.choices(range(4), weights=(4, 3, 2, 1))[0]
        px, pz = hx + RS.uniform(-3.5, 3.5), hz + RS.uniform(-2.5, 2.5)
        if abs(px - PX) < W0 / 2 - .5 and abs(pz - PZ) < L0 / 2 - .5: continue       # (not in the step)
        if clear(px, pz): stones[sz].append([r4(px), 0, r4(pz), r4(RS.uniform(0, 6.28))])
for k, (sw_, st_, sh_) in enumerate(SIZES):
    if stones[k]:
        A("scree" if k == 0 else f"scree {k + 1}", {**rough_stone(sw_, st_, sh_, seed=7 + k, sides=5 if k == 0 else 7 if k == 1 else 9), "at": stones[k]},
          about="fallen core blocks round the pyramid's foot, in heaps, thickest at the corners and on the south and east" if k == 0 else None)
# talus: banks of weathered rubble against the lowest step on some stretches
TAL = [("s", 38.0, 56.0), ("s", -55.0, -34.0), ("e", -28.0, 4.0), ("e", 52.0, 70.0), ("w", -8.0, 30.0), ("n", -52.0, -22.0)]
for k, (f, a, b) in enumerate(TAL):
    L = b - a; d, hh, o = 1.2, 2.6, 3.2
    m = (a + b) / 2; n_ = d / 2 - 1.0
    cx, cz, rw, rl = {"s": (m, PZ + L0 / 2 + n_, L, d), "n": (m, PZ - L0 / 2 - n_, L, d), "e": (PX + W0 / 2 + n_, m, d, L), "w": (PX - W0 / 2 - n_, m, d, L)}[f]
    A(f"talus {k + 1}", {"type": "prism", "plan": {"rect": [r4(rw), r4(rl)]}, "height": hh, "batter": {"out": o}, "flatRoof": True, "at": [[r4(cx), 0, r4(cz), 0]]},
      about="talus: banks of weathered rubble slid against the lowest step" if k == 0 else None)
# a few broken blocks lying on the terraces under the broken corners
chunks = []
for k, (yy, tw, tl) in enumerate(TERR[1:5]):
    for sx_, sz_ in ((1, 1), (-1, -1), (1, -1)) if k % 2 == 0 else ((-1, 1), (1, -1)):
        chunks.append([r4(PX + sx_ * (tw / 2 - 1.2)), r4(yy), r4(PZ + sz_ * (tl / 2 - 1.6)), r4(k + sx_)])
A("terrace blocks", {**rough_stone(1.6, 1.1, .8, seed=21, sides=7, sink=.1), "at": chunks}, about="blocks fallen from the broken corners, lying on the terraces")

# ---------------------------------------------------------------- THE ENCLOSURE WALL: the palace facade all round
GATES = {"e": [(-210.0, "false"), (-130.0, "false"), (-50.0, "false"), (110.0, "false"), (ZC, "true")],
         "w": [(-210.0, "false"), (-90.0, "false"), (30.0, "false"), (150.0, "false")],
         "n": [(-80.0, "false"), (0.0, "false"), (80.0, "false")],
         "s": [(-80.0, "false"), (0.0, "false"), (80.0, "false")]}
FAC = {"body": [], "band": [], "rib": [], "leaf": [], "frame": []}
RZ, RXS = 60.0, 60.0                              # restored: the east wall south of z 60, the south wall east of x 60 (Lauer)
for side, face, t0, t1, ext, gates in (("s", Z0, RXS, X0, .35, [g for g in GATES["s"] if g[0] > RXS]), ("e", X0, RZ, Z0, 0.0, [g for g in GATES["e"] if g[0] > RZ])):
    f = palace_facade(side, face, t0, t1, H, gates=gates, ext=ext, pass_w=1.05, pass_h=3.6)
    for k in FAC: FAC[k] += f[k]
PW = 1.05
A("wall restored south", bx(RXS, Z1, X0, Z0, 0, H),
  about="THE ENCLOSURE WALL, 277 by 545 m round the precinct, 10.5 m of fine white Tura limestone: here Lauer's RESTORED stretch "
        "by the south-east corner and the entrance, whole and panelled")
A("wall restored east", bx(X1, RZ, X0, ZC - PW / 2, 0, H))
A("wall restored east 2", bx(X1, ZC + PW / 2, X0, Z1, 0, H))
A("wall restored east lintel", bx(X1, ZC - PW / 2, X0, ZC + PW / 2, 3.6, H))
# the ruined runs: the core's lowest courses, 2 to 4 m, broken off at different heights; stubs of the bastions and false doors
RR = random.Random(5)
ruin, stubs, gstubs = [], [], []
q5 = lambda v: round(v * 2) / 2
for side, face, t0, t1 in (("n", -Z0, -X0, X0), ("w", -X0, -Z1, Z1), ("s", Z0, -X0, RXS), ("e", X0, -Z1, RZ)):
    n = max(1, round((t1 - t0) / 18.0)); seg = (t1 - t0) / n
    hs = []
    for k in range(n):
        hh = q5(RR.uniform(2.0, 4.0)); hs.append(hh)
        ruin.append(side_box(side, face, t0 + k * seg, t0 + (k + 1) * seg, -WT, 0, 0, hh))
    hat = lambda t: hs[min(n - 1, max(0, int((t - t0) // seg)))]
    for (tc, kind) in GATES[side]:
        if t0 < tc < t1 and not (side == "s" and tc > RXS) and not (side == "e" and tc > RZ):
            gstubs.append(side_box(side, face, tc - 5.2, tc + 5.2, 0, 4.0, 0, max(1.0, hat(tc) - .5)))
    m = max(1, round((t1 - t0) / 6.4)); p = (t1 - t0) / m
    for k in range(m):
        c = t0 + p * (k + .5)
        if any(abs(c - g[0]) < 7.0 for g in GATES[side]) or RR.random() < .3: continue
        stubs.append(side_box(side, face, c - 1.4, c + 1.4, 0, 1.6, 0, max(.5, min(hat(c), q5(RR.uniform(.5, 3.0))))))
for k, hh in enumerate((8.5, 6.5, 4.5)):                    # the restored stretches' broken ends, stepping down course by course
    ruin.append(side_box("s", Z0, RXS - 1.5 * (k + 1), RXS - 1.5 * k, -WT, 0, 0, hh))
    ruin.append(side_box("e", X0, RZ - 1.5 * (k + 1), RZ - 1.5 * k, -WT, 0, 0, hh))
boxes(A, "wall ruin", ruin, about="the rest of the wall as it is now: its core's lowest courses, 2 to 4 m, broken off -- the facing robbed long ago")
boxes(A, "wall ruin bastions", stubs, about="stubs of the bastions")
boxes(A, "wall ruin false doors", gstubs, about="the false doors' great bastions, ruined to their lower courses")
boxes(A, "facade bastions", FAC["body"], about="its 'PALACE FACADE' on the restored stretch: a bastion every 6.4 m, larger ones carrying false doors")
boxes(A, "facade bands", FAC["band"], about="the plinth and the band over the niches")
boxes(A, "facade niches", FAC["rib"], about="the niches (1,680 round the whole wall), 9 m tall, between narrow piers -- the panelling of a mud-brick palace done in stone")
boxes(A, "facade door frames", FAC["frame"])
boxes(A, "false doors", FAC["leaf"], about="the FALSE DOORS: double leaves carved shut in fourteen of the bastions (two whole here), for the king's spirit alone")

# ---------------------------------------------------------------- THE ENTRANCE: passage, vestibule, colonnade, transverse hall
EX = X0 + 4.0                                   # the entrance bastion's face
A("entrance passage floor", bx(X1, ZC - PW / 2, EX, ZC + PW / 2, 0, .05), about="the ONE TRUE ENTRANCE, a corridor 1.05 m wide through the bastion near the south-east corner")
CW0, CW1 = 4.1, 5.3                              # the colonnade's side walls (inner, outer faces) off its axis
CX0, CX1, HX0 = X1, 76.0, 64.7                   # its east end (the wall), west end, the transverse hall's west wall
CH, RH = 5.9, 6.5                                # the columns' height, the side roofs' bearing
A("colonnade walls", bx(HX0, ZC - CW1, CX0, ZC - CW0, 0, RH), about="the ENTRANCE COLONNADE, 55 m, between its side walls")
A("colonnade paving", bx(HX0, ZC - CW0, CX0, ZC + CW0, 0, .08, walked=True), about="the colonnade's and the hall's paving slabs")
A("colonnade walls 2", bx(HX0, ZC + CW0, CX0, ZC + CW1, 0, RH))
# the vestibule: stone door leaves carved standing open against its east wall either side of the passage
A("open door leaves", box(.22, 1.0, 3.4, [[r4(X1 - .11), 0, r4(ZC + s * (PW / 2 + .6)), 0] for s in (-1, 1)]),
  about="the stone DOOR LEAVES carved standing open, the hinge posts and all, inside the gate")
A("vestibule roof", bx(127.0, ZC - CW1, CX0, ZC + CW1, RH, RH + .7))
# twenty pairs of engaged reeded columns, each at the end of a tongue wall from the side wall
NCOL, CR = 20, .5
xs = [125.6 - i * 2.45 for i in range(NCOL)]
A("colonnade tongues", box(1.0, r4(CW0 - 2.0), RH, [[r4(x), 0, r4(ZC + s * (2.0 + (CW0 - 2.0) / 2)), 0] for x in xs for s in (-1, 1)]),
  about="the tongue walls, each closing an alcove and ending in a column")
A("colonnade columns", {"type": "prism", "plan": {"points": reed_plan(CR, 12, .1)}, "height": CH,
                        "at": [[r4(x), 0, r4(ZC + s * 2.0), 0] for x in xs for s in (-1, 1)]},
  about="the forty COLUMNS, nearly 6 m: bundles of reeds in stone, engaged to the tongue walls -- two rows of twenty either side of the narrow nave")
A("colonnade architraves", bx(xs[-1] - .8, ZC - 2.5, 127.0, ZC - 1.5, CH, RH))
A("colonnade architraves 2", bx(xs[-1] - .8, ZC + 1.5, 127.0, ZC + 2.5, CH, RH))
A("colonnade side roofs", bx(CX1, ZC - CW1, 127.0, ZC - 1.5, RH, RH + .7), about="the alcoves' roofs")
A("colonnade side roofs 2", bx(CX1, ZC + 1.5, 127.0, ZC + CW1, RH, RH + .7))
# the clerestory over the nave: posts with slits of light between, the nave's roof over them carved underneath as logs
posts = [x for x in xs] + [CX1 + .5]
A("clerestory posts", box(.7, .8, .8, [[r4(x), r4(RH + .7), r4(ZC + s * 1.9), 0] for x in posts for s in (-1, 1)]),
  about="the clerestory: the nave's roof raised on posts over the side roofs, light falling in through the slits between them")
A("nave roof", bx(CX1, ZC - 2.4, 127.0, ZC + 2.4, RH + 1.5, RH + 2.2), about="the nave's roof slabs, their undersides carved as the round logs of a timber roof")
A("nave end walls", box(.8, 4.8, .8, [[r4(CX1 + .4), r4(RH + .7), ZC, 0], [126.6, r4(RH + .7), ZC, 0]]))
A("nave logs", {"type": "loft", "axis": "x", "sides": 8, "sections": [{"s": 0, "a": .2, "b": .2}, {"s": r4(127.0 - CX1), "a": .2, "b": .2}],
                "at": [[CX1, r4(RH + 1.5 - .18), r4(ZC + d), 0] for d in (-1.2, -.6, 0, .6, 1.2)]})
# the transverse hall: eight columns linked in pairs by walls, 5 m, and the door on into the South Court
TH = 5.0
pairs = [-3.2, -1.1, 1.1, 3.2]
A("hall column pairs", box(2.2, .7, TH, [[70.4, 0, r4(ZC + d), 0] for d in pairs]), about="the TRANSVERSE HALL: eight columns 5 m tall, linked in pairs by walls")
A("hall columns", {"type": "prism", "plan": {"points": reed_plan(.42, 12, .08)}, "height": TH, "at": [[r4(x), 0, r4(ZC + d), 0] for x in (69.2, 71.6) for d in pairs]})
A("hall roof", bx(HX0, ZC - CW1, CX1, ZC + CW1, RH, RH + .7))
A("hall roof beams", bx(68.4, ZC - CW0, 72.4, ZC + CW0, TH, RH))
A("hall west wall", bx(HX0 - 1.2, ZC - CW1, HX0, ZC - .9, 0, RH), about="the hall's west wall, its door into the South Court")
A("hall west wall 2", bx(HX0 - 1.2, ZC + .9, HX0, ZC + CW1, 0, RH))
A("hall west lintel", bx(HX0 - 1.2, ZC - .9, HX0, ZC + .9, 3.4, RH))

# ---------------------------------------------------------------- THE SOUTH COURT: altar, B markers; THE SOUTH TOMB
A("south court", bx(-X1 + .2, PZ + L0 / 2 + .5, 62.5, 233.0, 0, .06, walked=True), about="the GREAT SOUTH COURT, where the king ran the Heb-Sed course between the markers")
A("south altar", bx(24.8, PZ + L0 / 2, 31.8, 85.5, 0, 1.3), about="the altar at the pyramid's south foot")
A("south altar ramp", bx(25.0, 85.5, 31.6, 90.0, 0, .5))
bm = []
for zc in (132.4, 190.0):
    for xc in (23.2, 29.4):
        bm.append([xc, 0, zc, 0])
BPL = [[-2.75, .9], [-2.75, 0.0]] + [[r4(-1.375 + 1.375 * math.cos(math.pi * (1 - k / 8))), r4(-1.2 * math.sin(math.pi * k / 8))] for k in range(1, 8)] + [[0.0, 0.0]] + \
      [[r4(1.375 + 1.375 * math.cos(math.pi * (1 - k / 8))), r4(-1.2 * math.sin(math.pi * k / 8))] for k in range(1, 8)] + [[2.75, 0.0], [2.75, .9]]
A("b markers", {"type": "prism", "plan": {"points": BPL},
                "height": .8, "at": bm},
  about="the B-SHAPED MARKERS, two pairs: the turning points of the king's run")
A("south tomb", bx(-47.2, 233.5, -2.6, 249.5, 0, 6.5), about="the SOUTH TOMB, a second burial for the king (its shaft 30 m down under it), its mastaba against the south wall")
A("south tomb massif", bx(-47.2, 249.6, 62.5, 252.5, 0, 8.4), about="the South Tomb's chapel: its panelled wall along the court's south side, restored with the cobras")
A("south tomb niche backs", bx(-2.0, 249.5, 60.0, 249.6, .5, 7.5))
A("south tomb ruin", bx(-47.2, 252.5, 62.5, Z1, 0, 3.0), about="the chapel's body behind it, ruined to its lower courses")
TOMB = palace_facade("n", 249.5, -2.0, 60.0, 8.4, bastions=False, crown=.9, plinth=.5, margin=.8)
boxes(A, "tomb niches", TOMB["rib"])
boxes(A, "tomb bands", TOMB["band"])
A("cobra frieze", {**uraeus(1.3, sides=6), "smooth": 1, "at": [[r4(-1.2 + i * .95), 8.4, 249.95, r4(math.pi)] for i in range(65)]},
  about="the FRIEZE OF COBRAS (uraei) rearing along the top of the South Tomb's chapel wall, hoods spread")

# ---------------------------------------------------------------- THE HEB-SED COURT: two rows of dummy chapels
HW0, HW1, HZ0, HZ1 = 95.0, 112.0, 80.5, 183.0
A("heb-sed court", bx(HW0, HZ0, HW1, HZ1, 0, .06, walked=True), about="the HEB-SED COURT, where the jubilee was played out before two rows of dummy chapels")
A("heb-sed west wall", bx(61.8, 81.0, 63.4, 244.0 - CW1 - 0.2, 0, 5.0), about="the walls between the courts")
A("heb-sed south wall", bx(72.0, 188.0, 121.0, 189.4, 0, 5.0))
# west: 13 chapels, the three at each end flat-roofed, the rest with curved tops over two fluted columns
NW, NE = 13, 12
west = [84.5 + i * (181.0 - 84.5) / (NW - 1) for i in range(NW)]
east = [83.0 + i * (180.0 - 83.0) / (NE - 1) for i in range(NE)]
CWD = 6.2
flat_w = [z for i, z in enumerate(west) if i < 3 or i >= NW - 3]
curv_w = [z for i, z in enumerate(west) if 3 <= i < NW - 3]
A("west chapels", box(13.0, CWD, 7.0, [[r4(HW0 - 6.5), 0, r4(z), 0] for z in flat_w]),
  about="the CHAPELS of the west side, solid with no inside: three flat-roofed at either end")
A("west chapel fronts", {"type": "screen", "outline": curved_top(CWD, 7.0, 1.6), "t": 13.0, "at": [[HW0, 0, r4(z), Q] for z in curv_w]},
  about="the others' fronts rising in a curved top over fluted columns")
A("west chapel columns", {"type": "prism", "plan": {"points": reed_plan(.32, 10, .06)}, "height": 6.6,
                          "at": [[r4(HW0 + .05), 0, r4(z + s * (CWD / 2 - .55)), 0] for z in curv_w for s in (-1, 1)]})
A("east chapels", box(19.5, CWD, 7.6, [[r4(HW1 + 9.75), 0, r4(z), 0] for z in east]),
  about="the chapels of the east side, flat-roofed, backed against the enclosure wall")
A("chapel cornices", box(.5, r4(CWD + .3), .6, [[r4(HW0 + .25), 6.6, r4(z), 0] for z in flat_w] + [[r4(HW1 - .25), 7.2, r4(z), 0] for z in east]))
A("chapel doors", box(.1, 1.1, 2.5, [[r4(HW0 + .05), 0, r4(z), 0] for z in west] + [[r4(HW1 - .05), 0, r4(z), 0] for z in east]),
  about="their doors: shallow niches, a carved leaf ajar in each")
fside, fret = [], []                              # each chapel's forecourt: two side walls and short returns, its mouth open
for xf, sg, zs_ in ((HW0, 1, west), (HW1, -1, east)):
    for z in zs_:
        for e in (-1, 1):
            fside.append([r4(xf + sg * 1.55), 0, r4(z + e * (CWD / 2 - .2)), 0])
            fret.append([r4(xf + sg * 2.9), 0, r4(z + e * (CWD / 2 - .95)), 0])
A("forecourt walls", box(3.1, .35, 1.2, fside), about="the chapels' little forecourts: low walls, each open to the court in the middle")
A("forecourt returns", box(.35, 1.2, 1.2, fret))
A("heb-sed ends", bx(91.7, 73.5, X1, 80.4, 0, 7.0), about="the flat-roofed chapels across the court's north end")
dais, Ld = top_flight(103.5, 176.0, "+z", 0.0, 1.2, 3.0, railing=False)
A("heb-sed dais", bx(98.5, 176.0, 108.5, 182.4, 0, 1.2, walked=True), about="the dais of the double throne at the court's south end, where the king was crowned for each land")
A("heb-sed dais steps", dais)
A("temple t", bx(66.6, 155.6, 75.0, 172.5, 0, 5.4), about="TEMPLE T, the small palace of the king's jubilee by the court")
A("temple t door", bx(75.0, 162.0, 75.1, 165.0, 0, 2.6))

# ---------------------------------------------------------------- THE HOUSES OF THE SOUTH AND NORTH
for key, (x0, x1, zb, zf, rz0, rz1, kind, n) in {"south": (88.2, 113.4, -35.0, -12.0, -.7, 21.9, "lotus", 1),
                                                 "north": (68.0, 100.0, -95.0, -70.0, -62.0, -44.0, "papyrus", 3)}.items():
    nm = f"house of the {key}"; w = x1 - x0
    A(nm, bx(x0, zb, x1, zf - 1.0, 0, 10.0),
      about="the HOUSES OF THE SOUTH and OF THE NORTH: solid shrines of the two lands, each before its own court" if key == "south" else None)
    A(f"{nm} front", {"type": "screen", "outline": curved_top(w, 10.0, 2.2, 10), "t": 1.0, "at": [[r4((x0 + x1) / 2), 0, r4(zf), 0]]},
      about="its front rising in a curve over engaged fluted columns, ribbed pilasters at the corners, the door off the middle" if key == "south" else None)
    dc = x0 + w * .47                                   # the door, a little off the middle
    if key == "south":
        cols = [x0 + w * f for f in (.2, .36, .58, .74)]
        A(f"{nm} columns", {"type": "prism", "plan": {"points": reed_plan(.38, 12, .07)}, "height": 6.7,
                            "at": [[r4(x), 0, r4(zf + .02), 0] for x in cols]},
          about="four engaged FLUTED COLUMNS, two either side of the door, two-thirds of the front's height")
        A(f"{nm} capitals", box(1.0, .5, .45, [[r4(x), 6.7, r4(zf + .2), 0] for x in cols]))
    else:
        cols = [x0 + w * f for f in (.3, .62, .74)]
        A(f"{nm} columns", {"type": "prism", "plan": {"points": papyrus_plan(.4)}, "height": 6.2, "at": [[r4(x), 0, r4(zf + .05), 0] for x in cols]},
          about="its front's three engaged PAPYRUS half-columns")
        A(f"{nm} capitals", {**umbel(.36, 1.0, 1.7), "at": [[r4(x), 6.2, r4(zf + .05), 0] for x in cols]})
    A(f"{nm} pilasters", box(1.0, .5, 9.6, [[r4(x0 + .7), 0, r4(zf + .2), 0], [r4(x1 - .7), 0, r4(zf + .2), 0]]))
    A(f"{nm} door frame", box(.45, .3, 3.6, [[r4(dc + s_ * .83), 0, r4(zf + .15), 0] for s_ in (-1, 1)]))
    A(f"{nm} door lintel", bx(dc - 1.05, zf, dc + 1.05, zf + .3, 3.6, 4.1))
    A(f"{nm} door", bx(dc - .6, zf, dc + .6, zf + .08, 0, 3.0))
    # the recess in the court's east side, its columns against the back
    A(f"{nm} recess", bx(116.0, rz0, X1, rz0 + 1.2, 0, 7.5))
    A(f"{nm} recess 2", bx(116.0, rz1 - 1.2, X1, rz1, 0, 7.5))
    A(f"{nm} recess back", bx(X1 - .8, rz0 + 1.2, X1, rz1 - 1.2, 0, 7.5))
    zs = [(rz0 + rz1) / 2 + (i - (n - 1) / 2) * 3.4 for i in range(n)]
    if kind == "papyrus":
        A(f"{nm} papyrus", {"type": "prism", "plan": {"points": papyrus_plan(.5)}, "height": 5.6, "at": [[r4(X1 - .95), 0, r4(z), 0] for z in zs]},
          about="the three engaged PAPYRUS columns of the House of the North, their stems triangular, for Lower Egypt")
        A(f"{nm} umbels", {**umbel(.45, 1.3, 1.9), "at": [[r4(X1 - .95), 5.6, r4(z), 0] for z in zs]})
    else:
        A(f"{nm} lotus", {"type": "prism", "plan": {"sides": 12, "radius": .5}, "height": 5.8, "at": [[r4(X1 - 1.0), 0, r4(z), 0] for z in zs]},
          about="the engaged LOTUS column of the House of the South, for Upper Egypt")
        A(f"{nm} lotus bud", {**bud(.5, 1.2), "at": [[r4(X1 - 1.0), 5.8, r4(z), 0] for z in zs]})

# ---------------------------------------------------------------- THE NORTH SIDE: mortuary temple, entrance trench, serdab
TX0, TX1, TZ0, TZ1 = -14.9, 39.7, -66.8, PZ - L0 / 2
TW, TWH = 1.4, 2.4
A("temple walls", bx(TX0, TZ0, TX1, TZ0 + TW, 0, TWH), about="the MORTUARY TEMPLE against the north face, ruined to its lower courses: two courts either side of its axis")
A("temple walls 2", bx(TX0, TZ0 + TW, TX0 + TW, TZ1, 0, TWH))
A("temple walls 3", bx(TX1 - TW, TZ0 + TW, TX1, -54.0, 0, TWH))
A("temple walls 4", bx(TX1 - TW, -51.5, TX1, TZ1, 0, TWH))
A("temple axis wall", bx(4.6, TZ0 + TW, 6.0, -55.0, 0, TWH))
A("temple axis wall 2", bx(4.6, -52.5, 6.0, TZ1, 0, TWH))
# the north entrance: a trench cut down into the rock, a stair to 3.4 m, the passage on under the face (sealed here)
tx0, tz0, tx1, tz1 = TR
A("trench sides", box(.5, r4(tz1 - tz0), 3.6, [[r4(tx0 + .25), -3.6, r4((tz0 + tz1) / 2), 0], [r4(tx1 - .25), -3.6, r4((tz0 + tz1) / 2), 0]]),
  about="THE NORTH ENTRANCE: a trench cut in the rock inside the temple, a stair down, the passage on toward the shaft (7 m square, 28 m deep, under the middle)")
A("trench ends", box(r4(tx1 - tx0 - 1.0), .5, 3.6, [[r4((tx0 + tx1) / 2), -3.6, r4(tz0 + .25), 0], [r4((tx0 + tx1) / 2), -3.6, r4(tz1 - .25), 0]]))
A("trench floor", bx(tx0 + .5, tz0 + .5, tx1 - .5, tz1 - .5, -3.6, -3.4, walked=True))
fl, Lf = top_flight((tx0 + tx1) / 2, tz0 + .5, "-z", -3.4, 0.0, tx1 - tx0 - 1.0, railing=False)
A("trench stair", fl)
A("passage mouth", bx(tx0 + 1.0, tz1 - .52, tx1 - 1.0, tz1 - .5, -3.4, -.9), about="the passage's mouth, going on down under the pyramid")
# the serdab: a stone box LEANING against the face at its batter (16 deg), its top sloping with it; Djoser's statue inside
# looking out through two eye holes in its north wall; the inside dark
SX, SZ = 42.6, PZ - L0 / 2                       # its middle along the face, the face's foot
sw, D_, Hs = 3.2, 3.0, 4.4                       # its width, depth out from the face, height along the lean
SN, CS = math.sin(math.radians(16)), math.cos(math.radians(16))
def lean(a0, a1, b0, b1):
    """a slab in the serdab's leaning frame -- a out from the face, b up along it -- as a `screen` outline [u = -z, y],
    cut at the ground"""
    pts = [(SZ + b * SN - a * CS, b * CS + a * SN) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
    pts = clip([list(p) for p in pts], lambda p: p[1])
    out = [[r4(-z), r4(y)] for z, y in pts]
    return out if area2(out) > 0 else out[::-1]
def lean_part(name, x0, x1, a0, a1, b0, b1, about=None):
    A(name, {"type": "screen", "outline": lean(a0, a1, b0, b1), "t": r4(x1 - x0), "at": [[r4(x1), 0, 0, Q]]}, about)
e0, e1 = .70, .93                                # the eye holes' band along the lean (at the statue's eyes)
xa, xb = SX - sw / 2, SX + sw / 2
holes = [(SX - .42, SX - .16), (SX + .16, SX + .42)]
lean_part("serdab sides", xa, xa + .4, -.4, D_, -2.0, Hs, about="the SERDAB against the north face: a box of white limestone leaning on the pyramid at its batter, "
          "Djoser's statue sealed inside, looking out to the north through two holes")
lean_part("serdab sides 2", xb - .4, xb, -.4, D_, -2.0, Hs)
lean_part("serdab front", xa + .4, xb - .4, D_ - .4, D_, -2.0, e0)
lean_part("serdab front 2", xa + .4, xb - .4, D_ - .4, D_, e1, Hs)
for k, (a, b) in enumerate([(xa + .4, holes[0][0]), (holes[0][1], holes[1][0]), (holes[1][1], xb - .4)]):
    lean_part(f"serdab front {k + 3}", a, b, D_ - .4, D_, e0, e1)
lean_part("serdab roof", xa - .1, xb + .1, -.4, D_ + .1, Hs, Hs + .45)
# the inside lined dark: what is seen through the holes is shadow and the statue
lean_part("serdab dark back", xa + .4, xb - .4, -.05, .02, -2.0, Hs)
lean_part("serdab dark sides", xa + .4, xa + .45, .02, D_ - .4, -2.0, Hs)
lean_part("serdab dark sides 2", xb - .45, xb - .4, .02, D_ - .4, -2.0, Hs)
lean_part("serdab dark top", xa + .45, xb - .45, .02, D_ - .4, Hs - .05, Hs)
lean_part("serdab dark plug", xa + .4, xb - .4, D_ - .09, D_ - .05, e0 - .05, e1 + .05)   # the holes' void, 5 cm in
A("serdab dark floor", bx(xa + .45, SZ - D_ * CS + .5, xb - .45, SZ + .2, 0, .04))
A("serdab throne", bx(SX - .35, SZ - 1.75, SX + .35, SZ - 1.05, 0, .55))
A("djoser statue", statue((SX, .55, SZ - 1.4), kind="man", pose="enthroned", style="egyptian", outfit="robed", stone="limestone", scale=.95, seed=3, face=FACE_NZ),
  about="Djoser seated in his jubilee cloak, painted limestone, life size")
A("north altar", bx(7.9, -245.5, 21.8, -233.3, 0, 1.8), about="the great altar of the north court")
A("north altar 2", bx(12.7, -233.3, 18.4, -227.4, 0, 1.0))

D.first([n for n in D.build if n.startswith("desert")])
ABOUT = ("THE STEP PYRAMID OF DJOSER, Saqqara (Imhotep, c. 2670-2650 BC; +x east, north -z, the enclosure square to the frame): the "
         "first monumental building of cut stone, six battered mastabas one on another, 121 by 109 m at the foot and %.1f m high, "
         "weathered to its core, its arrises broken, rubble heaped round its foot, patches of white casing low down; round it the "
         "precinct of 277 by 545 m inside its wall of white Tura limestone -- 10.5 m and panelled like a palace front on Lauer's "
         "restored stretch by the south-east corner (a bastion every 6.4 m, the niches between, false doors), elsewhere ruined to "
         "its lowest courses -- entered by one narrow true gate near the south-east corner into the colonnade of forty engaged reeded columns and "
         "its transverse hall; the Great South Court with its altar and B-shaped markers, the South Tomb's chapel under its frieze "
         "of cobras; the Heb-Sed court between its two rows of dummy chapels, Temple T; the Houses of the South and North with "
         "their lotus and papyrus columns; on the north the mortuary temple with the entrance trench and the serdab where the "
         "king's statue looks out through two eye holes, the box leaning on the face. Plan from OpenStreetMap, (c) OpenStreetMap contributors, ODbL "
         "(code/tools/archgen/djoser.py)." % TOP)
D.write(f"assets/architecture/{NAME}.json", name="Step Pyramid of Djoser", about=ABOUT, params={"detail": 4}, era="2670 BC - today", region="Egypt",
        site={"dig": [[TR[0], TR[1], TR[2], TR[3]]], "_dig": "the north entrance trench in the mortuary temple, down to 3.4 m"})

P = D.build
st = lambda *p: [n for n in P if n.startswith(p)]
WHITE = st("wall restored", "facade", "false doors", "colonnade", "vestibule", "clerestory", "nave ", "hall ", "open door", "tomb ", "south tomb massif",
           "west chapel", "east chapel", "chapel cornices", "forecourt", "heb-sed ends", "heb-sed dais", "temple t", "house of", "serdab", "casing", "cobra",
           "heb-sed west wall", "heb-sed south wall", "entrance") + ["b markers"]
rules = [
    {"parts": st("desert"), "surface": "floor", "pattern": "stone/sand", "palette": "djoser-sand", "_about": "the desert's sand"},
    {"parts": ["south court", "heb-sed court"], "surface": "floor", "pattern": "stone/sand", "palette": "djoser-court", "_about": "the courts' beaten floors"},
    {"parts": st("chapel doors", "temple t door", "passage mouth") + [n for n in P if n.endswith(" door")], "color": "#3a2f25", "accent": "#2c241c", "pat": "plaster", "_about": "the doorways' shadow"},
    {"parts": st("serdab dark"), "color": "#1c1814", "accent": "#15120f", "pat": "plaster", "moss": False, "_about": "the serdab's inside, in the dark"},
    {"parts": st("nave roof", "nave logs", "colonnade side roofs", "hall roof", "vestibule roof"), "surface": "ceiling", "color": "#8c8270", "accent": "#7f7563", "pat": "ashlar", "moss": False,
     "_about": "the colonnade's ceilings in shade, the logs carved under the nave's roof"},
    {"parts": st("colonnade paving"), "surface": "floor", "pattern": "stone/ashlar", "palette": "limestone", "moss": False, "_about": "the paving"},
    {"parts": st("wall ruin"), "pattern": "stone/rubble", "palette": "djoser-core", "moss": False, "_about": "the ruined wall's core courses, weathered"},
    {"parts": st("talus", "terrace blocks"), "pattern": "stone/rubble", "palette": "djoser-core", "moss": False, "_about": "rubble and fallen blocks"},
    {"parts": st("wall restored", "south tomb massif"), "surface": "floor", "pattern": "stone/ashlar fine", "palette": "limestone", "moss": False, "_about": "the wall's top"},
    {"parts": st("facade bastions", "wall restored", "south tomb niche backs"), "color": "#b9ad95", "accent": "#ab9f87", "pat": "ashlar", "moss": False,
     "_about": "the niches' backs, in their own shade (the wall's core and the bastions' bodies, behind the piers and bands)"},
    {"parts": st("false doors"), "color": "#d9cfb8", "accent": "#c9bea4", "pat": "ashlar", "_about": "the false doors' leaves, carved shut"},
    {"parts": WHITE, "pattern": "stone/ashlar fine", "palette": "limestone", "moss": False, "_about": "the fine white Tura limestone of the wall, the courts' buildings and the casing"},
    {"parts": st("trench", "south tomb", "temple", "south altar", "north altar", "scree"), "pattern": "stone/rubble", "palette": "djoser-core", "moss": False,
     "_about": "the local limestone of the temple's ruined courses, the trench, the altars, the fallen blocks"},
    {"pattern": "stone/rubble long", "palette": "djoser-core", "moss": False, "_about": "the pyramid's local limestone core, weathered tawny"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Step Pyramid of Djoser", "building": f"architecture/{NAME}",
           "_about": "The Step Pyramid of Djoser (code/tools/archgen/djoser.py): the core of local limestone weathered tawny and rough, the wall and shrines in fine white Tura limestone, the desert sand.",
           "stone": {"color": "#c9a979", "accent": "#b39367", "pat": "rubble"}, "rules": rules})
print(NAME, "top %.1f" % TOP, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
