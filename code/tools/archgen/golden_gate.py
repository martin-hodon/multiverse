# THE GOLDEN GATE BRIDGE, San Francisco -- Joseph Strauss, Charles Ellis and Leon Moisseiff the engineers, Irving Morrow
# the architect (the Art Deco towers, the colour), 1933-37: a suspension bridge over the strait, painted International
# Orange.
# SOURCED (Wikipedia, Golden Gate Bridge; the GGBHTD's facts page): main span 1280 m, side spans 343 m; towers 227 m
# over the water; clearance 67 m; the two main cables 0.92 m thick, 27.4 m (90 ft) apart; hangers every 15.2 m (50 ft);
# deck 27.4 m wide, roadway 18.9 m between the curbs, the sidewalks outside the towers' legs; the stiffening truss 7.6 m
# deep; the cables' sag 144 m; the south tower on a pier inside a fender in the water, the north one at Lime Point;
# the steel arch over Fort Point (1853-61, brick) at the south end; the Art Deco pylons and anchorages.
# WELL KNOWN, NOT RE-CHECKED: the towers' legs stepping in at each portal strut, their faces fluted (the steel cells'
# recessed corners); four portal struts over the deck, the openings shrinking upward, their top corners stepped; X-bracing
# between the legs under the deck.
# ESTIMATED: the struts' heights, the legs' sizes at each stage, the pylons, the anchorages, the land.
# NOT BUILT: the lamp standards, the toll plaza, the approach viaducts' far ends, the paint's rivet detail.
# Frame: x along the bridge (+x north, Marin), z across (+z west, the ocean), y up from the water.
#     python3 code/tools/archgen/golden_gate.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add

NAME = "golden-gate-bridge"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}

TX = 640.0                     # the towers (main span 1280 m)
AX = 983.0                     # the side spans' ends (343 m)
CZ = 13.7                      # the cables' (and the legs') middles across
PY = 12.0                      # the tower piers' top
TOP = 227.0                    # the towers' top over the water
RY = 75.0                      # the road
TD = 7.6                       # the stiffening truss's depth
SADDLE = 225.0                 # the cables' top, on the saddles
LOW = RY + 4.0                 # the main cable's lowest point, mid-span
SIDES = ((1, "north"), (-1, "south"))

# ---------------------------------------------------------------- THE WATER AND THE LAND
A("water", box(2900, 1500, 1.0, [[0, -1.0, 0, 0]]), about="the strait of the Golden Gate")


def land(s, x):
    """the land's height at distance x out from the shore (x > 0 inland) -- the Presidio's low bluff to the south, the steep
    Marin Headlands to the north"""
    if s < 0: return 6.0 if x < 140 else min(70.0, 6.0 + (x - 140) * .32)
    return min(190.0, 4.0 + x * .55 + max(0.0, x - 150) * .25)


CELL = 25.0
for s, nm in SIDES:
    shore = 700.0 if s > 0 else 870.0
    xs = [shore + CELL * i for i in range(int((1450 - shore) / CELL) + 1)]
    zs = [-700.0 + CELL * j for j in range(int(1400 / CELL) + 1)]
    rows = []
    for z in zs:
        row = []
        for x in xs:
            h = land(s, x - shore) + 14.0 * math.sin(z / 160.0 + s) * min(1.0, (x - shore) / 200.0)
            if s > 0 and abs(z) < 26: h = min(h, RY - 1.0)           # (the road's cut through the headland)
            if s < 0 and abs(z) < 26 and x > 1100: h = min(h, RY - 1.0)
            row.append(round(max(0.5, h) * 10))
        rows.append(" ".join(str(v) for v in (row if s > 0 else row)))
    # the south land runs toward -x: its rows laid from the far end so the origin is its -x corner
    if s < 0:
        rows = [" ".join(reversed(r.split())) for r in rows]
        origin = [-xs[-1], zs[0]]
    else:
        origin = [xs[0], zs[0]]
    A(f"{nm} land", {"type": "terrain", "origin": origin, "cell": CELL, "scale": .1, "base": -1.0, "bottom": False, "walked": True, "heights": rows},
      about="the land: the Presidio's bluff and Fort Point to the south, the steep Marin Headlands to the north" if s > 0 else None)

# ---------------------------------------------------------------- THE TOWERS
# a leg's stages: (from y, to y, width along the bridge, width across); it steps in at each strut
STAGES = [(PY, 68.0, 16.5, 10.0), (68.0, 136.0, 14.5, 8.0), (136.0, 176.0, 13.0, 7.4), (176.0, 204.0, 11.6, 6.8), (204.0, TOP, 10.2, 6.2)]
# the portal struts over the deck (from, to) and the strut that carries the deck
STRUTS = [(126.0, 136.0), (168.0, 176.0), (197.0, 204.0), (217.0, TOP)]
for s, nm in SIDES:
    x0 = s * TX
    A(f"{nm} pier", {"type": "prism", "plan": {"points": [[-22, -30], [22, -30], [30, -20], [30, 20], [22, 30], [-22, 30], [-30, 20], [-30, -20]]},
       "height": r4(PY + 1.0), "walked": True, "at": [[r4(x0), -1.0, 0, 0]]},
      about="the tower piers, concrete; the south one inside its fender in the open water" if s > 0 else None)
    for k, (y0, y1, w, d) in enumerate(STAGES):
        places = [[r4(x0), r4(y0), r4(j * CZ), 0] for j in (-1, 1)]
        A(f"{nm} leg {k + 1}", box(w - 2.4, d, y1 - y0, places),
          about="the tower's two legs: steel cells riveted together, stepping in at each strut, 227 m over the water" if (s > 0 and k == 0) else None)
        A(f"{nm} leg {k + 1} flutes", box(w, d - 2.6, y1 - y0, places),
          about="the legs' fluted faces: the cells' recessed corners run up them in shadow lines" if (s > 0 and k == 0) else None)
    # the struts over the deck: the opening's head stepped at its corners
    for k, (y0, y1) in enumerate(STRUTS):
        w = [st for st in STAGES if st[0] <= y0 < st[1] or (st[0] < y0 <= st[1])][0]
        gap_w = 2 * CZ - w[3]
        A(f"{nm} strut {k + 1}", box(w[2] - 3.4, gap_w, y1 - y0, [[r4(x0), r4(y0), 0, 0]]),
          about="the PORTAL STRUTS between the legs, four over the deck, the openings shorter as they climb" if (s > 0 and k == 0) else None)
        A(f"{nm} strut {k + 1} face", box(w[2] - 2.0, gap_w - 4.0, (y1 - y0) * .55, [[r4(x0), r4(y0 + (y1 - y0) * .22), 0, 0]]),
          about="the struts' raised middle panel" if (s > 0 and k == 0) else None)
        if k < 3:
            A(f"{nm} strut {k + 1} steps", box(w[2] - 3.4, 2.2, 2.2, [[r4(x0), r4(y0 - 2.2), r4(j * (gap_w / 2 - 1.1)), 0] for j in (-1, 1)]),
              about="the openings' heads stepped at their corners, Art Deco" if (s > 0 and k == 0) else None)
            A(f"{nm} strut {k + 1} steps 2", box(w[2] - 3.4, 1.0, 1.8, [[r4(x0), r4(y0 - 4.0), r4(j * (gap_w / 2 - .5)), 0] for j in (-1, 1)]))
    # the deck strut and the X-bracing between the legs under the deck
    gap = 2 * CZ - STAGES[0][3]
    A(f"{nm} deck strut", box(STAGES[0][2] - 3.0, gap, 5.0, [[r4(x0), r4(RY - TD - 5.0), 0, 0]]),
      about="the strut that carries the deck between the legs" if s > 0 else None)
    A(f"{nm} low strut", box(STAGES[0][2] - 3.0, gap, 3.0, [[r4(x0), 38.0, 0, 0]]))
    xb = []
    for fx in (-1, 1):
        xx = r4(x0 + fx * (STAGES[0][2] / 2 - 2.6))
        for ya, yb in ((PY + 1.0, 38.0), (41.0, RY - TD - 5.0)):
            zi = CZ - STAGES[0][3] / 2
            xb += [[xx, ya, -zi, xx, yb, zi], [xx, ya, zi, xx, yb, -zi]]
    A(f"{nm} bracing", {"type": "bars", "w": 1.6, "h": 1.6, "lines": xb, "kind": "iron"},
      about="the X-bracing between the legs under the deck" if s > 0 else None)
    # the cable saddles' housings on the legs' tops
    A(f"{nm} saddles", box(9.0, 5.6, 3.0, [[r4(x0), TOP, r4(j * CZ), 0] for j in (-1, 1)]),
      about="the cable saddles' housings on the legs' tops" if s > 0 else None)
    A(f"{nm} saddle caps", {"type": "roof", "form": "gable", "width": 5.6, "length": 9.0, "pitch": 30, "overhang": 0.1,
                            "at": [[r4(x0), TOP + 3.0, r4(j * CZ), Q] for j in (-1, 1)]})
    A(f"{nm} beacons", {"type": "prism", "plan": {"sides": 8, "radius": .5}, "height": 2.4, "at": [[r4(x0), TOP + 4.0, r4(j * CZ), 0] for j in (-1, 1)]})

# ---------------------------------------------------------------- THE CABLES
def cable_y(x):
    """the main cables' height over the water at x: a parabola in the main span, a shallower one in each side span"""
    ax = abs(x)
    if ax <= TX: return LOW + (SADDLE - LOW) * (ax / TX) ** 2
    t = (ax - TX) / (ANCH - TX)
    return SADDLE + (AY - SADDLE) * t - 4 * 16.0 * t * (1 - t)


ANCH, AY = 1095.0, RY + 6.0     # the cables run down to the anchorages (the south one beyond Fort Point's arch)
R = .46
prof = [[r4(R * math.cos(2 * math.pi * k / 10)), r4(R + R * math.sin(2 * math.pi * k / 10))] for k in range(10)]
for j in (-1, 1):
    path = [[r4(x), r4(cable_y(x) - R), r4(j * CZ)] for x in [-ANCH + i * (2 * ANCH) / 120 for i in range(121)]]
    # (the knee over each tower kept sharp: the points at the towers exact)
    path = sorted({p[0]: p for p in path + [[r4(s * TX), r4(SADDLE - R), r4(j * CZ)] for s in (-1, 1)]}.values())
    path = [p for p in path if not 0 < abs(abs(p[0]) - TX) < 8]
    A(f"cable {'west' if j > 0 else 'east'}", {"type": "sweep", "path": path, "profile": prof, "step": 6.0, "round": True},
      about="the two MAIN CABLES, 0.92 m thick, each of 27,572 wires, over the towers' saddles and down to the anchorages" if j > 0 else None)

# the hangers every 15.2 m, from the cables to the deck's edges
hang = []
n = int(AX / 15.24)
for i in range(-n, n + 1):
    x = i * 15.24
    if abs(abs(x) - TX) < 9: continue
    y1 = cable_y(x) - 2 * R
    if y1 - RY < 1.5: continue
    hang += [[r4(x), RY, r4(j * CZ), r4(x), r4(y1), r4(j * CZ)] for j in (-1, 1)]
A("hangers", {"type": "bars", "w": .35, "h": .35, "lines": hang, "kind": "iron"},
  about="the vertical suspender ropes, every 15.2 m (50 ft)")
A("cable bands", box(1.15, 1.15, .9, [[l[3], r4(l[4] - .1), l[5], 0] for l in hang]))

# ---------------------------------------------------------------- THE DECK
A("road", box(2 * AX, 2 * CZ + 2.4, 1.0, [[0, r4(RY - 1.0), 0, 0]], walked=True),
  about="the roadway, six lanes, 18.9 m between the curbs; the sidewalks outside it go round the towers' legs")
st = []
for j in (-1, 1):
    m = int(2 * AX / 15.24)
    st = [[[r4(-AX + 2 * AX * i / m), r4(RY - 1.0), r4(j * CZ)], [r4(-AX + 2 * AX * i / m), r4(RY - TD), r4(j * CZ)]] for i in range(m + 1)]
    A(f"truss {'west' if j > 0 else 'east'}", {"type": "truss", "bracing": "n", "chord": [.9, .9], "strut": .5, "brace": .45, "caps": False, "stations": st},
      about="the STIFFENING TRUSSES under the deck's edges, 7.6 m deep (Warren girders with verticals)" if j > 0 else None)
A("deck floor beams", box(2 * AX, 2 * CZ - 1.0, 1.2, [[0, r4(RY - TD), 0, 0]]),
  about="the lower lateral bracing between the trusses (as a plate)")
A("curbs", box(2 * AX, .6, .35, [[0, RY, r4(j * 9.6), 0] for j in (-1, 1)]))
A("railings", box(2 * AX, .25, 1.3, [[0, RY, r4(j * (CZ + .9)), 0] for j in (-1, 1)]),
  about="the railings along the sidewalks, orange")
A("sidewalks", box(2 * AX, 2.4, .2, [[0, RY, r4(j * (CZ - .4)), 0] for j in (-1, 1)], walked=True))
lamps = [[r4(x), RY, r4(j * (CZ + .6)), 0] for x in range(-960, 961, 50) if abs(abs(x) - TX) > 12 for j in (-1, 1)]
A("lamps", {"type": "prism", "plan": {"sides": 6, "radius": .2}, "height": 7.5, "at": lamps}, about="the Art Deco lamp standards along the railings")
A("lamp heads", box(.4, 1.8, .4, [[l[0], RY + 7.5, r4(l[2] - (.7 if l[2] > 0 else -.7)), 0] for l in lamps]))

# ---------------------------------------------------------------- THE PYLONS, FORT POINT'S ARCH, THE ANCHORAGES, THE APPROACHES
for s, nm in SIDES:
    # each pylon a stepped concrete shaft from the ground, the road passing between the pair
    for k, (w, d, y0, y1) in enumerate(((14.0, 9.0, 0.0, RY + 24.0), (11.5, 7.2, RY + 24.0, RY + 34.0), (9.0, 5.6, RY + 34.0, RY + 40.0),
                                        (6.0, 3.6, RY + 40.0, RY + 44.0))):
        A(f"{nm} pylons {k + 1}", box(w, d, y1 - y0, [[r4(s * (AX + 7.0)), r4(y0), r4(j * (CZ + 6.0)), 0] for j in (-1, 1)]),
          about="the Art Deco concrete PYLONS where the suspended spans end, a pair astride the road, stepped back as they rise" if (s > 0 and k == 0) else None)
    A(f"{nm} pylon flutes", box(15.2, 3.0, RY + 20.0, [[r4(s * (AX + 7.0)), 0, r4(j * (CZ + 6.0)), 0] for j in (-1, 1)]),
      about="their fluted faces" if s > 0 else None)
    A(f"{nm} pylon beam", box(10.0, 2 * CZ, 4.0, [[r4(s * (AX + 7.0)), r4(RY - 4.0), 0, 0]]))
# Fort Point's arch (south): a steel arch over the old fort, between the pylon and the anchorage
FA0, FA1 = AX + 14.0, ANCH - 22.0
span = FA1 - FA0; mid = (FA0 + FA1) / 2
for j in (-1, 1):
    st = []
    for i in range(17):
        t = i / 16; x = -(FA0 + span * t)
        yb = 14.0 + (RY - TD - 4.0 - 14.0) * math.sin(math.pi * t) ** .8
        st.append([[r4(x), r4(yb + 4.0), r4(j * 9.0)], [r4(x), r4(yb), r4(j * 9.0)]])
    A(f"fort point arch {'west' if j > 0 else 'east'}", {"type": "truss", "bracing": "n", "chord": [1.2, 1.2], "strut": .6, "brace": .5, "caps": False, "stations": st},
      about="the steel ARCH over Fort Point, so that the fort could stay" if j > 0 else None)
posts = []
for i in range(1, 16):
    t = i / 16; x = -(FA0 + span * t)
    yb = 14.0 + (RY - TD - 4.0 - 14.0) * math.sin(math.pi * t) ** .8 + 4.0
    if RY - TD - yb > 1.0: posts += [[r4(x), r4(yb), r4(j * 9.0), r4(x), r4(RY - TD), r4(j * 9.0)] for j in (-1, 1)]
A("fort point arch posts", {"type": "bars", "w": .7, "h": .7, "lines": posts, "kind": "iron"})
A("fort point deck", box(FA1 - FA0 + 14.0, 2 * CZ + 2.4, TD, [[r4(-mid), r4(RY - TD), 0, 0]], walked=True))
A("fort point deck railings", box(FA1 - FA0 + 14.0, .25, 1.3, [[r4(-mid), RY, r4(j * (CZ + .9)), 0] for j in (-1, 1)]))
A("fort point", {"type": "prism", "plan": {"points": [[-36, -22], [30, -26], [38, 20], [-30, 26]]}, "height": 14.0, "flatRoof": True, "walked": True,
                 "at": [[r4(-mid), 6.0, -4.0, .05]]}, about="FORT POINT (1853-61), the brick casemated fort under the arch")
A("fort point parapet", box(66.0, 1.2, 1.4, [[r4(-mid), 20.0, r4(-4.0 + j * 23.5), 0] for j in (-1, 1)]))
A("fort point casemates", box(60.0, .6, 9.0, [[r4(-mid + 1), 7.0, r4(-4.0 + j * 24.6), 0] for j in (-1, 1)]),
  about="the fort's casemate arcades (as a darker band)")
for s, nm in SIDES:
    ax = s * (ANCH + 10.0)
    A(f"{nm} anchorage", {"type": "prism", "plan": {"rect": [40.0, 2 * CZ + 16.0]}, "height": RY, "batter": {"out": 4.0}, "flatRoof": True,
                          "walked": True, "at": [[r4(ax), 0, 0, 0]]},
      about="the ANCHORAGES, great concrete blocks the cables run down into" if s > 0 else None)
    A(f"{nm} anchorage housings", box(12.0, 6.0, 7.0, [[r4(s * (ANCH - 2.0)), RY, r4(j * CZ), 0] for j in (-1, 1)]))
    # the approach beyond, on piers to the land
    x1 = s * 1440.0; xa = s * (ANCH + 30.0)
    A(f"{nm} approach", box(abs(x1 - xa), 2 * CZ + 2.4, 3.0, [[r4((xa + x1) / 2), r4(RY - 3.0), 0, 0]], walked=True),
      about="the approach viaducts" if s > 0 else None)
    A(f"{nm} approach railings", box(abs(x1 - xa), .25, 1.3, [[r4((xa + x1) / 2), RY, r4(j * (CZ + .9)), 0] for j in (-1, 1)]))
    piers = [[r4(s * x), 0, r4(j * 10.0), 0] for x in range(int(ANCH + 50), 1440, 45) for j in (-1, 1)]
    A(f"{nm} approach piers", box(3.0, 3.0, RY - 3.0, piers))
# north, the deck from the pylons to the anchorage on the hillside (Fort Point's arch has it to the south)
A("north viaduct", box(ANCH - 10.0 - AX, 2 * CZ + 2.4, TD, [[r4((ANCH - 10.0 + AX) / 2), r4(RY - TD), 0, 0]], walked=True),
  about="the deck girder from the north pylons to the anchorage")
A("north viaduct railings", box(ANCH - 10.0 - AX, .25, 1.3, [[r4((ANCH - 10.0 + AX) / 2), RY, r4(j * (CZ + .9)), 0] for j in (-1, 1)]))
A("north viaduct piers", box(4.0, 4.0, RY - TD, [[r4(x), 0, r4(j * 10.0), 0] for x in (1030.0, 1060.0) for j in (-1, 1)]))

D.build.remove("south pylon beam"); D.build.insert(D.build.index("fort point deck") + 1, "south pylon beam")   # (it rests on the arch's deck)
D.first(["water", "north land", "south land", "north pier", "south pier"])
ABOUT = ("THE GOLDEN GATE BRIDGE, San Francisco (Strauss, Ellis, Moisseiff; Irving Morrow's Art Deco towers and colour; 1933-37; x along "
         "it, +x north to Marin): the main span of 1280 m and the side spans of 343 m hung from two main cables, 0.92 m thick, over "
         "the two TOWERS, 227 m over the water -- each two fluted legs stepping in at four portal struts over the deck (the openings "
         "shorter as they climb, their heads stepped), X-braced under it; hangers every 15.2 m to the deck, stiffened by 7.6 m Warren "
         "trusses, 67 m over the strait; Art Deco pylons at the spans' ends, the cables down into the anchorages; the steel arch over "
         "Fort Point at the south end, the Marin Headlands at the north. All the steel International Orange. (code/tools/archgen/golden_gate.py)")
D.write(f"assets/architecture/{NAME}.json", name="Golden Gate Bridge", about=ABOUT, params={"detail": 4}, era="1937-today", region="United States")

STEEL = [n for n in D.build if any(k in n for k in ("leg", "strut", "bracing", "saddle", "cable", "hanger", "truss", "railings", "lamps", "lamp heads",
                                                     "arch", "deck floor", "beacons"))]
CONC = [n for n in D.build if any(k in n for k in ("pier", "pylon", "anchorage", "approach piers"))]
rules = [
    {"parts": ["water"], "color": "#2d5d74", "accent": "#26516a", "pat": "plaster", "_about": "the strait's grey-green water"},
    {"parts": ["north land", "south land"], "pattern": "materials/grass", "palette": "andes-slope", "_about": "the headlands' scrub and grass"},
    {"parts": ["fort point", "fort point parapet"], "pattern": "stone/brick", "palette": "brick", "_about": "Fort Point's red brick"},
    {"parts": ["fort point casemates"], "pattern": "stone/brick", "palette": "brick", "color": "#6b3a2a", "_about": "the casemates' arches in shadow"},
    {"parts": ["road", "fort point deck"], "surface": "floor", "pattern": "materials/paint", "palette": "gg-asphalt", "_about": "the asphalt"},
    {"parts": STEEL, "pattern": "materials/paint", "palette": "gg-orange", "_about": "International Orange, Irving Morrow's colour"},
    {"parts": ["sidewalks", "curbs"], "pattern": "materials/paint", "palette": "concrete-white"},
    {"parts": CONC, "pattern": "stone/plaster", "palette": "gg-concrete", "moss": False, "_about": "the piers', pylons' and anchorages' concrete"},
    {"pattern": "materials/paint", "palette": "gg-orange"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Golden Gate Bridge", "building": f"architecture/{NAME}",
           "_about": "The Golden Gate Bridge (code/tools/archgen/golden_gate.py): every piece of steel International Orange, the piers, pylons and anchorages pale concrete, Fort Point's brick, the strait's water, the headlands' scrub.",
           "stone": {"color": "#c0442c", "accent": "#a8392a", "pat": "plaster"}, "rules": rules})
print(NAME, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
