# THE HAWA MAHAL, Jaipur ("palace of the winds", 1799, Maharaja Sawai Pratap Singh; Lal Chand Ustad): the screen on the
# zenana's street side through which the court's women watched the city unseen -- five storeys of pink-washed red
# sandstone, the street front a honeycomb of JHAROKHAS (bay windows on brackets, each latticed, each under a little ribbed
# dome or a curved BANGALDAR hood with its finial), 953 windows in all, the whole edged in white lime; its top two
# storeys narrowing to a crown of domes like Krishna's (the crown peaks over the middle bay). Behind the screen the
# rooms are shallow -- the top three storeys one room deep, galleries a walker passes along behind the bays; the first
# and second storeys have their patios to the courtyard. The courtyard behind (entered from the City Palace side by the
# gate in its west range) has double-storeyed ranges on three sides, the screen on the fourth, a fountain in the middle;
# the upper storeys are reached by RAMPS, not stairs (for palanquins): four of them, each running along the back of the
# storey under the next, switching back storey by storey. The back is plain.
#
# Sources: the plan -- the block, its street line and the courtyard -- (c) OpenStreetMap contributors, ODbL 1.0
# (relation 1460207, mapped as "Saraogi Mansion": it holds the monument's node 542886858, Q836531; its inner ring by the
# street the courtyard, 20.2 x 17.3 m); facts from Wikipedia (five storeys, about 15 m over the high base, 953 windows,
# the top three storeys one room deep, the patios of the first and second, the top floors reached only by ramps, the
# courtyard with double-storeyed ranges on three sides); the front's elevation -- 13 bay columns, wide (bangaldar hood)
# and narrow (dome) alternating N W N N W N [W] ..., storey lines, the crown's steps, the flanking wing and tower --
# measured off the Commons photograph "East facade Hawa Mahal Jaipur from ground level (July 2022)" (scaled by the
# 15 m over the base storey). ESTIMATED: the depths behind the screen, the ramps' places (the real ones run inside the
# ends of the block), the court ranges' fronts, the gate.
#     python3 code/tools/archgen/hawa_mahal.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, arch_outline, door, op, ROUND, POINTED, FLAT
from osmplan import Site, ATTRIBUTION
from rajput import jharokha, chhatri, finials, bangaldar, cap_height

D = Doc(); add = D.add
NAME = "hawa-mahal"

# ---------------------------------------------------------------- THE PLAN (OSM): x along the street (north-north-east),
# +z out to the street (the front faces east-south-east, Jaipur's grid turned 15 degrees), x 0 on the courtyard's axis,
# z 0 the screen's face
S = Site("hawa-mahal", origin=(26.923932, 75.826870), yaw=75.4)
_blk = [f for f in S.features if f.id == 1460207][0]
_court = _blk.rings[2]
CX0 = sum(p[0] for p in _court) / 4                                    # (the court's axis in the survey's frame)
STREET = max(p[1] for p in _blk.rings[0][:2])                          # the street line
def P(x, z): return (r4(x - CX0), r4(z - STREET))
COURT = [P(*p) for p in _court]
CXH = r4(max(abs(p[0]) for p in COURT))                               # 10.1: the court's half width
CZ0, CZ1 = max(p[1] for p in COURT), min(p[1] for p in COURT)          # -11.35 (the screen wing's back), -28.65
BLK_X0, BLK_X1 = P(_blk.rings[0][1][0], 0)[0], P(_blk.rings[0][0][0], 0)[0]   # the block's ends along the street
WZ = CZ0                                                                # the screen wing: from the street to the court

# ---------------------------------------------------------------- THE STOREYS
LV = [0.0, 3.9, 7.6, 11.2, 14.9, 17.25]       # ground (the high base), 1st (Sharad), 2nd (Ratan), 3rd (Vichitra), 4th (Prakash: the
SL = .3                                       # crown's storey, Hawa Mandir its top); a slab's thickness
HW = 13.0                                     # the screen's half width (26 m: the photograph, 13 bays)
T = .4                                        # walls
DEP = {1: 8.0, 2: 5.0, 3: 3.0, 4: 2.2}         # each storey's depth behind the screen's face (the top three one room deep)
CW = 8.62                                     # the 3rd storey's full-height middle (its ends lower)
DW, DW2 = 5.35, 7.3                           # the 4th storey: its gallery, and the low ends behind the crown's outer bays
# the bay columns: x and kind -- W wide (a big jali window under a bangaldar hood), N narrow (a domed oriel)
# (the bays fill their columns: 15 cm of wall between neighbours)
BAY = {"W": dict(w=2.3, d=.8, cap="bangaldar"), "N": dict(w=1.5, d=.62, cap="dome")}
_ks, _x, COLS = ["W", "N", "W", "N", "N", "W", "N"], 0.0, [(0.0, "W")]
for a_, b_ in zip(_ks, _ks[1:]):
    _x += BAY[a_]["w"] / 2 + .15 + BAY[b_]["w"] / 2
    COLS += [(r4(-_x), b_), (r4(_x), b_)]                      # 0, 2.05, 4.1, 6.15, 7.8, 9.85, 11.9

# the ground storey (solid: the high base, blind arcades to the street) under the screen wing
add("base", {"type": "prism", "plan": {"rect": [2 * HW, -WZ]}, "height": LV[1], "walked": True, "at": [[0, 0, r4(WZ / 2), 0]]},
    about="the high base: the ground storey, solid, its top the first storey's floor and the patio over the courtyard")
add("plinth band", {"type": "box", "width": r4(2 * HW + .3), "length": .3, "height": .5, "at": [[0, 0, .1, 0]]},
    about="the moulded plinth along the street")

def storey(name, k, x0, x1, depth, h, faces, about=None, slab=True, walked=True):
    """one storey's walls from LV[k], x0..x1 by `depth` back from the screen, h high (to the slab's underside), and its ceiling slab"""
    w = x1 - x0; cx = (x0 + x1) / 2
    add(name, {"type": "enclosure", "plan": {"rect": [r4(w), r4(depth)]}, "thickness": T, "height": r4(h), "glass": False,
               "faces": faces, "at": [[r4(cx), r4(LV[k]), r4(-depth / 2), 0]]}, about=about)
    if slab:
        add(name + " slab", {"type": "box", "width": r4(w), "length": r4(depth), "height": SL, "walked": walked,
                             "at": [[r4(cx), r4(LV[k] + h), r4(-depth / 2), 0]]})
    return cx

def front(x0, x1, cols, sill=.55, crown=2.1, w=None):
    """face 0's openings: a pointed arch behind each bay (the gallery's view into its jharokha), its crown at `crown`;
    `at` from the face's middle (face 0 runs +x)"""
    cx = (x0 + x1) / 2
    out = []
    for x, k in cols:
        if not (x0 + .9 < x < x1 - .9): continue
        ww = w or BAY[k]["w"] * .62
        out.append(op(x - cx, ww, sill, r4(crown - .72 * ww), POINTED))
        INNER.setdefault((r4(ww + .1), r4(crown - sill)), []).append([r4(x), r4(LEVEL[0] + sill), -.04, 0])
    return out
INNER, LEVEL = {}, [0.0]                                        # (the lattices seen from the galleries, filling those arches)

H1 = LV[2] - LV[1] - SL
# 1st storey: the gallery behind the screen and the rooms behind it; doors to the patio west of the ramps
LEVEL[0] = LV[1]
storey("first storey", 1, -HW, HW, DEP[1], H1, {"0": front(-HW, HW, COLS), "2": [door(8.0, 1.3, 2.3, ROUND), door(11.0, 1.3, 2.3, ROUND)]},
       about="the first storey (Sharad Mandir): the gallery behind the bays and the rooms behind, 8 m deep; doors to the patio")
add("first storey partition", {"type": "wall", "width": r4(2 * HW - 2 * T), "height": r4(H1), "thickness": .3, "glass": False,
                               "openings": [door(r4(HW - T + x), 1.2, 2.3, ROUND) for x in (-9.0, -3.2, 3.2, 9.0)],
                               "at": [[r4(-HW + T), LV[1], -2.4, 0]]}, about="the wall between the gallery along the screen and the rooms")
# 2nd storey: one room deep (5 m) -- its patio the first storey's roof
H2 = LV[3] - LV[2] - SL
LEVEL[0] = LV[2]
storey("second storey", 2, -HW, HW, DEP[2], H2, {"0": front(-HW, HW, COLS), "2": [door(8.0, 1.3, 2.3, ROUND), door(11.0, 1.3, 2.3, ROUND)]},
       about="the second storey (Ratan Mandir), one room deep behind its bays, its patio the first storey's roof")
# 3rd storey: the middle full height, the ends lower (the crown begins: the end bays stop short)
H3 = LV[4] - LV[3] - SL
C3 = [c for c in COLS if abs(c[0]) < CW]; LEVEL[0] = LV[3]
storey("third storey", 3, -CW, CW, DEP[3], H3, {"0": front(-CW, CW, C3), "1": [door(0, 1.0, 2.2, ROUND)], "3": [door(0, 1.0, 2.2, ROUND)]},
       about="the third storey (Vichitra Mandir): a gallery one room deep, 3 m, behind the bays")
for s in (-1, 1):
    x0, x1 = sorted((s * CW, s * HW))
    ce = [c for c in COLS if x0 < c[0] < x1]
    # (face 2's door from the ramps' terrace: at x = s*12.2, `at` running -x along face 2)
    storey(f"third storey {'south' if s < 0 else 'north'} end", 3, x0, x1, DEP[3], 2.3,
           {"0": front(x0, x1, ce, sill=.45, crown=1.45, w=.7), "3" if s > 0 else "1": [door(0, 1.2, 2.0, FLAT)],
            **({"2": [door(r4(-(s * 12.2 - (x0 + x1) / 2)), 1.3, 2.0, FLAT)]} if s > 0 else {})},
           about="its ends, lower: the crown steps down to them" if s > 0 else None, walked=False)
# 4th storey: the crown's middle a gallery, the outer crown bays on low solid ends
H4 = LV[5] - LV[4] - SL
C4 = [c for c in COLS if abs(c[0]) < DW]; LEVEL[0] = LV[4]
storey("fourth storey", 4, -DW, DW, DEP[4], H4, {"0": front(-DW, DW, C4, sill=.3, crown=1.9), "2": [door(-4.4, 1.2, 1.85, FLAT), door(4.4, 1.2, 1.85, FLAT)]},
       about="the fourth storey (Prakash and Hawa Mandir): the crown's gallery, 1.4 m clear between walls, the screen 1.5 m with its bays", walked=False)
add("fourth storey ends", {"type": "prism", "plan": {"rect": [r4(DW2 - DW), DEP[4]]}, "height": 1.55, "flatRoof": True,
                           "at": [[r4(s * (DW + DW2) / 2), LV[4], r4(-DEP[4] / 2), 0] for s in (-1, 1)]},
    about="the low ends of the crown behind its outer bays")

for j, ((w_, h_), places) in enumerate(sorted(INNER.items())):
    add(f"gallery lattices {j + 1}", {"type": "box", "width": w_, "length": .04, "height": h_, "at": places},
        about="the lattices closing the bays' arches, as the women saw the street: from the galleries" if j == 0 else None)

# ---------------------------------------------------------------- THE JHAROKHAS: per storey, by kind and height
BAYS = {}            # (kind, h, depth, bracket, lights, cap_k) -> places
FIN = .3
def bays(foot, cols, avail=None, d=None, bracket=.3, lights=True, cap_k=.36, eave=None):
    """bays standing at `foot`, each body as tall as fills `avail` (to the next storey's bay: its finial touching the bracket
    above, so a column reads as one stack) -- or ending its chhajja at `eave`"""
    for x, k in cols:
        b = BAY[k]
        if eave is not None: h = eave - foot - bracket - .19
        elif not lights: h = avail - bracket - .19 - .25                 # (the ground storey's: no cap, a flat arcade)
        else: h = avail - bracket - .19 - cap_height(b["w"], b["cap"], cap_k) - FIN
        BAYS.setdefault((k, r4(h), d or b["d"], bracket, lights, cap_k), []).append([r4(x), r4(foot), 0.0, 0])
FOOT = [.62] + [LV[k] + .15 for k in (1, 2, 3, 4)]
bays(FOOT[0], COLS, FOOT[1] - FOOT[0], d=.12, bracket=.12, lights=False, cap_k=.3)   # the ground storey's: blind niches, flat
for k in (1, 2, 3):
    bays(FOOT[k], [c for c in COLS if k < 3 or abs(c[0]) < CW], FOOT[k + 1] - FOOT[k])
TOP3 = LV[3] + 2.3 + SL                                         # (the third storey's low ends' roof)
bays(FOOT[3], [c for c in COLS if abs(c[0]) > CW], TOP3 + .25 - FOOT[3], cap_k=.3)
for x_, ev in ((2.05, LV[5] + .3), (4.1, LV[5] + .02), (6.15, LV[4] + 1.57)):   # the crown: the chhajjas at the roof's line, the middle ones over it
    bays(FOOT[4], [c for c in COLS if abs(abs(c[0]) - x_) < .01], eave=ev)
NB = 0; first = True
for j, ((k, h, d, br, li, ck), places) in enumerate(sorted(BAYS.items())):
    b = BAY[k]
    jharokha(add, f"jharokhas {j + 1}", places, w=b["w"], d=d, h=h, cap=b["cap"] if li else None, bracket=br, lights=li, frames=li, cap_k=ck, finial=FIN,
             about="the JHAROKHAS: bay windows on brackets, latticed (jali) in white frames, under ribbed domes (the narrow) and curved "
                   "bangaldar hoods (the wide), each with its finial -- the honeycomb; edged in white" if first else None)
    if not li:                                                  # (the ground storey's: an arched niche, outlined white, on each)
        for nm, ww, hh, z0, z1 in (("ground niche rims", .72, .9, d - .005, d + .015), ("ground niches", .6, .84, d + .015, d + .03)):
            add(f"{nm} {j + 1}", {"type": "sweep", "path": [[0, 0, r4(z0)], [0, 0, r4(z1)]], "step": 1.0,
                                  "profile": arch_outline(r4(b["w"] * .3 * 2 * ww), r4(h * hh), 8),
                                  "at": [[p[0], r4(p[1] + br + .09 + h * .06), 0.0, 0] for p in places]},
                about="the ground storey's blind arched niches, outlined in white" if nm == "ground niches" and j == 0 else None)
    first = False; NB += len(places)
# the crown's middle bay, wider, under the tallest hood: the top of the front
jharokha(add, "crown bay", [[0.0, r4(FOOT[4]), 0.0, 0]], w=2.5, d=.9, h=2.4, cap="bangaldar", cap_k=.45, finial=.6,
         about="the crown's middle bay, the tallest, its hood and finial the top of the front"); NB += 1
# the crown's corner turrets: a little drum and dome on each step's corner
TUR = [[r4(s_ * (DW - .3)), LV[5], -1.9, 0] for s_ in (-1, 1)] + [[r4(s_ * (HW - .35)), r4(TOP3), -2.65, 0] for s_ in (-1, 1)]
add("corner turrets", {"type": "prism", "plan": {"sides": 8, "radius": .32}, "height": .7, "at": TUR},
    about="the corner turrets on the crown's steps")
add("corner turret domes", {"type": "dome", "radius": .36, "thickness": 0, "sides": 10, "head": {"profile": "onion", "bulge": 1.18, "neck": .4},
                            "at": [[p[0], r4(p[1] + .7), p[2], 0] for p in TUR]})
finials(add, "corner turret finials", [[p[0], r4(p[1] + .7 + cap_height(1.0, "dome") - .03), p[2], 0] for p in TUR], .3)

# ---------------------------------------------------------------- THE WHITE LIME LINES, THE CROWN
for k in (1, 2):
    add(f"string course {k}", {"type": "box", "width": r4(2 * HW + .2), "length": .22, "height": .16, "at": [[0, r4(LV[k] - .08), .11, 0]]},
        about="the white string courses along the storey lines" if k == 1 else None)
add("string course 3", {"type": "box", "width": r4(2 * CW + .2), "length": .22, "height": .16, "at": [[0, r4(LV[3] - .08), .11, 0]]})
add("string course 3 ends", {"type": "box", "width": r4(HW - CW), "length": .22, "height": .16, "at": [[r4(s * (HW + CW) / 2), r4(LV[3] - .08), .11, 0] for s in (-1, 1)]})
YT = LV[5]                                                     # (the crown storey's roof)

# ---------------------------------------------------------------- THE COURTYARD, ITS RANGES, THE GATE, THE FOUNTAIN
CD = CZ0 - CZ1                                                     # 17.3
RG = 7.4                                                           # the ranges' depth
RH = 7.2                                                           # double-storeyed
add("court paving", {"type": "box", "width": r4(2 * CXH), "length": r4(CD), "height": .05, "walked": True,
                     "at": [[0, 0, r4((CZ0 + CZ1) / 2), 0]]}, about="the courtyard (OSM: 20.2 x 17.3 m)")
for s in (-1, 1):
    add(f"{'south' if s < 0 else 'north'} range", {"type": "prism", "plan": {"rect": [RG, r4(CD + RG)]}, "height": RH, "flatRoof": True,
        "at": [[r4(s * (CXH + RG / 2)), 0, r4(CZ1 + (CD - RG) / 2), 0]]},
        about="the double-storeyed ranges on three sides of the court (the museum now)" if s < 0 else None)
GW = 3.2                                                            # the gate in the west range
for s in (-1, 1):
    add(f"west range {'south' if s < 0 else 'north'}", {"type": "prism", "plan": {"rect": [r4(CXH - GW / 2), RG]}, "height": RH, "flatRoof": True,
        "at": [[r4(s * (GW / 2 + (CXH - GW / 2) / 2)), 0, r4(CZ1 - RG / 2), 0]]})
add("gate", {"type": "wall", "width": GW, "height": r4(RH - 4.2), "thickness": RG, "glass": False, "at": [[0, 4.2, r4(CZ1), 0]]},
    about="the gate from the City Palace side: the passage through the west range")
add("gate arch", {"type": "wall", "width": r4(GW + 1.2), "height": 5.0, "thickness": .25, "glass": False,
                  "openings": [op(r4((GW + 1.2) / 2), GW, 0, 2.6, ROUND)], "at": [[0, 0, r4(CZ1 + .25), 0]]},
    about="its arched frame on the court side, white")
# the ranges' court fronts: blind arcades, two storeys
ARC = [[r4(s * (CXH + .02)), y, r4(z), r4(-s * math.pi / 2)] for s in (-1, 1) for y in (.4, 4.0) for z in (CZ0 - 2.6, CZ0 - 6.2, CZ0 - 9.8, CZ0 - 13.4)]
ARC += [[r4(x), y, r4(CZ1 + .02), 0] for y in (.4, 4.0) for x in (-7.2, -4.0, 4.0, 7.2)] + [[r4(x), 4.0, r4(CZ1 + .02), 0] for x in (0.0,)]
add("court arcades", {"type": "sweep", "path": [[0, 0, 0], [0, 0, .06]], "step": 1.0, "profile": arch_outline(1.9, 2.8, 8), "at": ARC},
    about="the blind arches of the ranges' court fronts")
add("court cornice", {"type": "box", "width": .3, "length": r4(CD), "height": .2, "at": [[r4(s * (CXH + .1)), 3.7, r4((CZ0 + CZ1) / 2), 0] for s in (-1, 1)]})
add("fountain water", {"type": "prism", "plan": {"sides": 8, "radius": 1.7}, "height": .3, "flatRoof": True, "at": [[0, .05, r4((CZ0 + CZ1) / 2), 0]]},
    about="the FOUNTAIN in the court's middle: the water in its octagonal basin")
add("fountain basin", {"type": "enclosure", "plan": {"sides": 8, "radius": 1.95}, "thickness": .3, "height": .55, "glass": False,
                       "at": [[0, .05, r4((CZ0 + CZ1) / 2), 0]]}, about="the basin's rim")
add("fountain spout", {"type": "column", "radius": .12, "height": .9, "sides": 8, "taper": .4, "at": [[0, .35, r4((CZ0 + CZ1) / 2), 0]]})

# ---------------------------------------------------------------- THE RAMPS: four, along the backs of the storeys
RW = 1.8
def ramp(name, x0, x1, y0, y1, z0, z1, about=None):
    """a solid ramp rising from (x0, y0) to (x1, y1) along x, between z0 and z1, standing on y_base = min(y0, y1) - .0"""
    L = abs(x1 - x0); mx = (x0 + x1) / 2; g = (y1 - y0) / (x1 - x0)
    yb = min(y0, y1) - .1                                       # (its foot set into what it stands on)
    add(name, {"type": "prism", "plan": {"rect": [r4(L), r4(abs(z1 - z0))]}, "height": r4((y0 + y1) / 2 - yb), "slope": [r4(g), 0.0],
               "railing": False, "walked": True, "at": [[r4(mx), r4(yb), r4((z0 + z1) / 2), 0]]}, about=about)
    return mx
# 1: the court up to the first storey's patio, along the screen wing's back
ramp("ramp 1", -8.6, 8.4, 0.0, LV[1], WZ, WZ - 2.2,
     about="the RAMPS (no stairs: the upper storeys were reached by ramps, for palanquins): the first from the court to the patio")
# 2: on the patio, along the first storey's back, up to its roof (the second storey's patio)
ramp("ramp 2", 11.6, -4.4, LV[1], LV[2], -DEP[1], -DEP[1] - RW)
# 3: on that roof, along the second storey's back, the other way
ramp("ramp 3", -5.6, 11.6, LV[2], LV[3], -DEP[2], -DEP[2] - 1.6)
# 4: on the second storey's roof, behind the third storey, up to the crown's floor
ramp("ramp 4", 10.6, -8.2, LV[3], LV[4], -DEP[3], -DEP[2])
# the parapets: along the ramps' open sides and the terraces' edges (white)
PAR, COP = {}, []
def parapet(x0, x1, z, y0, y1=None, h=1.0, t=.3):
    """a solid wall t thick along x from x0 to x1 at z, h over what it stands on, its foot rising from y0 to y1 with a ramp's"""
    y1 = y0 if y1 is None else y1
    L = abs(x1 - x0); g = (y1 - y0) / (x1 - x0); yb = min(y0, y1) - .1
    PAR.setdefault((r4(L), r4(g)), []).append([r4((x0 + x1) / 2), r4(yb), r4(z), 0, r4((y0 + y1) / 2 - yb + h)])
    COP.append([r4(x0), r4(y0 + h + .04), r4(z), r4(x1), r4(y1 + h + .04), r4(z)])
parapet(-8.6, 8.4, WZ - 2.2 + .15, 0.0, LV[1])                     # ramp 1's court side
parapet(-HW, 6.6, WZ + .15, LV[1])                                  # the patio's edge over the court (left open where ramp 1 arrives)
parapet(-4.4, 11.6, -DEP[1] - RW + .15, LV[2], LV[1])               # ramp 2's open side
parapet(-HW, -6.4, -DEP[1] + .15, LV[2])                            # the second storey's patio edge
parapet(-5.6, 11.6, -DEP[2] - 1.6 + .15, LV[2], LV[3])              # ramp 3's open side
parapet(-8.2, 10.6, -DEP[2] + .15, LV[4], LV[3])                    # ramp 4's
parapet(-HW, -8.4, -DEP[2] + .15, LV[3])                            # the second storey's roof edge past ramp 4's head
parapet(-7.2, 7.2, -DEP[3] + .15, LV[4], h=.9)                      # the third storey's roof walk behind the crown
k_ = 0
for (L, g), pl in sorted(PAR.items()):
    for q in pl:
        k_ += 1
        add(f"parapet {k_}", {"type": "prism", "plan": {"rect": [L, .3]}, "height": q[4], "slope": [g, 0.0], "railing": False,
                              "at": [q[:4]]}, about="the RAMPS' PARAPETS: solid sloping walls of the pink masonry, a metre over the ramp" if k_ == 1 else None)
add("parapet copings", {"type": "bars", "w": .36, "h": .08, "kind": "moulding", "lines": COP},
    about="their white lime copings")

# ---------------------------------------------------------------- THE FLANKS: the wing south, the tower north, the block to its ends
add("south wing", {"type": "prism", "plan": {"rect": [7.0, -WZ]}, "height": 11.4, "flatRoof": True, "at": [[r4(-HW - 3.5), 0, r4(WZ / 2), 0]]},
    about="the plain wing south of the screen, a balustrade on its roof")
add("north tower", {"type": "prism", "plan": {"rect": [3.6, 6.4]}, "height": 12.8, "flatRoof": True, "at": [[r4(HW + 1.8), 0, -3.2, 0]]},
    about="the tower north of the screen, a kiosk on its terrace")
add("north tower back", {"type": "prism", "plan": {"rect": [3.6, r4(-WZ - 6.4)]}, "height": 7.2, "flatRoof": True,
                         "at": [[r4(HW + 1.8), 0, r4((WZ - 6.4) / 2), 0]]})
add("flank balustrades", {"type": "box", "width": 7.0, "length": .25, "height": .8, "at": [[r4(-HW - 3.5), 11.4, -.15, 0], [r4(HW + 1.8), 12.8, -.15, 0]]},
    about="their pierced balustrades, white")
add("tower balustrade", {"type": "box", "width": .25, "length": 6.4, "height": .8, "at": [[r4(HW + 1.8 + s_ * 1.675), 12.8, -3.2, 0] for s_ in (-1, 1)]})
chhatri(add, "tower kiosk", [[r4(HW + 1.8), 12.8, -3.0, 0]], r=1.1, about="the kiosk (chhatri) on the tower")
for nm, xa, xb in (("street range south", BLK_X0, -HW - 7.0), ("street range north", HW + 3.6, BLK_X1)):
    add(nm, {"type": "prism", "plan": {"rect": [r4(xb - xa), -WZ]}, "height": 7.0, "flatRoof": True, "at": [[r4((xa + xb) / 2), 0, r4(WZ / 2), 0]]},
        about="the block's plain ranges along the street to its ends (OSM), shops under them" if "south" in nm else None)

# the flanks' fronts: latticed windows in rows, the shops' arches along the street
FW_ = [[r4(x), y, .01, 0] for x in (-14.8, -16.6, -18.4) for y in (4.6, 8.0)] + [[r4(HW + 1.8), y, .01, 0] for y in (4.6, 8.0, 10.8)]
FW_ += [[r4(x), 4.2, .05, 0] for x in [BLK_X0 + 1.8 + 3.2 * i for i in range(int((-HW - 7.0 - BLK_X0 - 1.0) // 3.2))] +
        [HW + 5.2 + 3.2 * i for i in range(int((BLK_X1 - HW - 5.0) // 3.2))]]
add("flank windows", {"type": "box", "width": .8, "length": .04, "height": 1.3, "at": FW_}, about="the flanks' windows, latticed")
WA_ = [[r4(p_[0]), 3.9, .0, 0] for p_ in FW_ if p_[1] == 4.2]
WA_ += [[r4(s_ * (CXH + RG + .0)), y_, r4(z_), r4(s_ * math.pi / 2)] for s_ in (-1, 1) for y_ in (1.0, 4.4) for z_ in (CZ0 - 3.0, CZ0 - 7.0, CZ0 - 11.0, CZ0 - 15.0, CZ0 - 19.0, CZ0 - 23.0)]
add("wing arch rims", {"type": "sweep", "path": [[0, 0, -.01], [0, 0, .02]], "step": 1.0, "profile": arch_outline(1.25, 2.0, 8), "at": WA_},
    about="arched (cusped-headed) windows along the long wings, outlined white")
add("wing arches", {"type": "sweep", "path": [[0, 0, .02], [0, 0, .04]], "step": 1.0, "profile": arch_outline(1.0, 1.85, 8), "at": WA_})
SA_ = [[r4(x), 0, 0.0, 0] for x in [BLK_X0 + 1.8 + 3.2 * i for i in range(int((-HW - 1.0 - BLK_X0 - 1.0) // 3.2))] +
       [HW + 5.2 + 3.2 * i for i in range(int((BLK_X1 - HW - 5.0) // 3.2))]]
add("shop arch rims", {"type": "sweep", "path": [[0, 0, -.01], [0, 0, .02]], "step": 1.0, "profile": arch_outline(2.5, 3.1, 8), "at": SA_},
    about="the shops' arches along the street, outlined white")
add("shop arches", {"type": "sweep", "path": [[0, 0, .02], [0, 0, .04]], "step": 1.0, "profile": arch_outline(2.2, 2.9, 8), "at": SA_})

D.first(["base", "court paving"])
NW = 953
doc = D.write(f"assets/architecture/{NAME}.json", "Hawa Mahal",
        "THE HAWA MAHAL, Jaipur (1799, Lal Chand Ustad for Sawai Pratap Singh): the zenana's street screen of pink-washed sandstone, "
        "five storeys -- the high base, three full storeys, the crown -- 26 m along the street, its face a honeycomb of %d JHAROKHAS in 13 "
        "columns (the real front has 953 windows): bay windows on brackets, latticed, under ribbed domes and curved bangaldar hoods, "
        "finials on all, white lime on the pink; the crown stepping up to the middle bay like Krishna's. Behind: galleries one room deep "
        "at the top, the courtyard with its fountain and double-storeyed ranges, the four RAMPS (no stairs) up the storeys' backs, the "
        "plain rear. Plan: (c) OpenStreetMap contributors, ODbL 1.0 (relation 1460207). (code/tools/archgen/hawa_mahal.py)" % NB,
        era="1799-1900", region="India, Rajasthan")
doc["facts"] = {"height over the base": {"parts": ["crown bay finial"], "top": 19.4, "src": "Wikipedia: about 15 m over the high base (3.9 m)"},
                "storeys": {"count": 5, "src": "Wikipedia"},
                "windows": {"count": 953, "src": "Wikipedia (drawn as 13 columns of bays, the lattice a finish)"},
                "courtyard": {"parts": ["court paving"], "length": 20.2, "width": 17.3, "src": "OSM relation 1460207, inner ring"}}
doc["signature"] = ["jharokhas 1", "jharokhas 1 lights", "crown bay", "fourth storey", "ground niches 1", "ramp 1", "ramp 4", "parapet 1", "fountain basin", "court paving"]
write_json(f"assets/architecture/{NAME}.json", doc)
JX = lambda suf: [n for n in D.build if (n.startswith("jharokhas") or n.startswith("crown bay")) and n.endswith(suf)]
JH = JX(" lights") + [n for n in D.build if n.startswith("gallery lattices")]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Hawa Mahal", "building": f"architecture/{NAME}",
    "_about": "The Hawa Mahal (code/tools/archgen/hawa_mahal.py): pink-washed red sandstone, the bays' lattices pink-white over the dark, "
              "the lime outlines white -- brackets, sills, chhajjas, string courses, the crown's edge, parapets; brass finials.",
    "stone": {"color": "#e09a82", "accent": "#c98670", "pat": "plaster"},
    "rules": [
        {"parts": JH, "side": "out", "pattern": "panels/jali", "palette": "hawa-jali",
         "_about": "the bays' lattices: pierced screens, the holes dark"},
        {"parts": JX(" sill") + JX(" eave") + ["plinth band", "string course 1", "string course 2", "string course 3",
                   "string course 3 ends", "gate arch", "court cornice",
                   "tower balustrade", "shop arch rims", "wing arch rims"] + JX(" frames") + JX(" side frames") + [n for n in D.build if n.startswith("ground niche rims")],
         "color": "#f4ece2", "accent": "#e2d8ca", "pat": "plaster", "_about": "the white lime edging"},
        {"parts": JX(" finial") + JX(" finial ball") + ["corner turret finials", "corner turret finials ball"],
         "color": "#c9a24a", "accent": "#a8842e", "pat": "plaster", "_about": "the finials"},
        {"parts": JX(" cap") + ["corner turret domes"], "color": "#e7a48c", "accent": "#cf8c74", "pat": "plaster", "_about": "the domes and hoods, a lighter pink"},
        {"parts": ["flank balustrades"], "side": "out", "pattern": "panels/jali", "palette": "carrara", "_about": "the white pierced balustrades"},
        {"parts": ["flank windows"], "pattern": "panels/jali", "palette": "hawa-jali", "_about": "the flanks' latticed windows"},
        {"parts": ["court arcades", "shop arches", "wing arches"] + [n for n in D.build if n.startswith("ground niches")], "color": "#c47a64", "accent": "#b06a56", "pat": "plaster", "_about": "the blind arches, shaded"},
        {"parts": ["fountain water"], "color": "#5f8fa0", "accent": "#4f7f90", "pat": "plaster", "_about": "the water"},
        {"surface": "floor", "pattern": "floors/flagstones", "palette": "jaipur-pink", "_about": "the floors, terraces, ramps"},
        {"pattern": "stone/plaster", "palette": "jaipur-pink", "_about": "the pink wash over the sandstone"}]})
print(NAME, "bays", NB, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
