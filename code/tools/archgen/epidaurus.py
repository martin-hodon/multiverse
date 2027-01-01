# THE THEATRE OF EPIDAURUS, the sanctuary of Asklepios in the Argolid -- attributed to Polykleitos the Younger, late 4th
# century BC, the upper tier added in the 2nd: the best-kept Greek theatre, its seats cut into the slope of Mount Kynortion
# round a fully circular orchestra. Rebuilt 2026-12-22 on code/tools/archgen/greek_theatre.py (the architecture pass).
# SOURCED (Wikipedia, Ancient Theatre of Epidaurus; the Theatron/KCL and Whitman theatre archives): 55 rows of limestone
# seats, 34 in the lower tier and 21 in the upper (the epitheatron) over a walkway (the diazoma); the lower tier split by
# 13 stairways into 12 wedges (kerkides), the upper by 23 into 22; the cavea a little more than a half circle, ~120 m
# across, 24 m from the top row down, drawn from THREE CENTRES (the wedges open out toward the ends); the orchestra a full
# circle ~20 m across, 24.65 m with its kerb and the drainage channel (the euripos, 1.99 m wide) round it, the altar's
# base (thymele) in its middle; the stage building (skene) with its proskenion of 14 half columns between projecting
# wings, today foundations; the two side gateways (parodoi), each two doorways side by side (one to the orchestra, one
# to the ramp up to the proskenion's roof), put back up; ~14,000 seats.
# SURVEY: OpenStreetMap's outline of the theatre (way 88492221; code/tools/archgen/osm/epidaurus.json) -- its seats' rim a
# circle of 65 m about the orchestra over 202 degrees (+-101 deg about the axis), the cavea's axis rising to bearing ~152
# degrees (SSE): the spectators look out NNW down the valley. The model keeps its own axes (cavea to -z); the rim's radius
# is taken from the sources' 120 m (OSM's line runs round the outer path). Data (c) OpenStreetMap contributors, ODbL.
# WELL KNOWN, NOT RE-CHECKED: the seats of honour (proedria) with backs on the front row and the upper tier's first row;
# two stairs' steps to each row; stone slab bridges over the euripos at the stairs; the retaining walls (analemmata)
# ending the cavea; ramps from the parodoi up to the proskenion.
# ESTIMATED: the rows' tread 0.8 m, rise 0.40 m (0.45 m in the upper tier), the diazoma 1.9 m; the three centres' offset
# (3.5 m, the outer two wedges each side on the side centres); the gateways' size; the skene's plan; the hill's shape.
# Frame: the orchestra's middle on the origin, the cavea rising to -z, the skene to +z; y up from the orchestra.
#     python3 code/tools/archgen/epidaurus.py
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, plant
from greek_theatre import Cavea, seat_profile, tier, stair_section, stairs, proedria, cheeks, u_of

NAME = "epidaurus"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}

RO, KERB, EUR = 10.0, .35, 1.97                  # the orchestra's earth, its kerb, the euripos
R0 = RO + KERB + EUR + .28                       # the front row's front (the euripos' outer lip .28)
T = .8
LOW, UP = 34, 21
RISE_L, RISE_U = .4, .45
DIAZ = 1.9
cav = Cavea(R0, wedge=17.5, central=8, side_wedge=14.5, sides=2, e=3.5)

lower = [(R0 + T * i, RISE_L * (i + 1)) for i in range(LOW)]
RD = R0 + T * LOW                                # the diazoma's front
DZY = lower[-1][1] + RISE_L                      # its floor
RU = RD + DIAZ
upper = [(RU + T * k, DZY + .45 + RISE_U * (k + 1)) for k in range(UP)]
RTOP, YTOP = RU + T * UP, upper[-1][1]
WALK = 2.5; YW = YTOP + .3                       # the walk round the top, and its outer wall
RWALL = RTOP + WALK + .7


def bottom(r):
    """the underside of the cavea's masonry at radius r (middle measure): the ground must stay under it"""
    if r < R0: return -1.2
    if r < RD: i = min(LOW - 1, int((r - R0) / T)); return lower[i][1] - RISE_L - .6
    if r < RU: return DZY - .8
    if r < RTOP: k = min(UP - 1, int((r - RU) / T)); return upper[k][1] - RISE_U - .7
    if r < RWALL: return YW - 1.0 if r < RTOP + WALK else YW - 3.5
    return YW - 3.5


def seat_line(r):
    if r < R0: return 0.0
    if r < RD: return lower[min(LOW - 1, int((r - R0) / T))][1]
    if r < RU: return DZY
    if r < RTOP: return upper[min(UP - 1, int((r - RU) / T))][1]
    return YW


# ---------------------------------------------------------------- THE HILL
CELL = 3.6; DELTA = CELL * 1.45
X0, X1, Z0, Z1 = -96.0, 96.0, -96.0, 48.0
GX = 18.0                                        # the gateways' plane, either side


def nat(x, z):
    """Mount Kynortion's slope: rising behind the cavea (to -z), the stage's side level"""
    return min(YTOP + 9.0, .36 * max(0.0, -z - 2.0))


def analemma_z(x):
    """where the east (x > 0) end wall's outer face crosses x (the parodos' cavea side)"""
    cx, cz = cav.C["e"]; ux, uz = u_of(cav.the); tx, tz = math.cos(cav.the), math.sin(cav.the)
    ox, oz = cx + (.375 + 1.5) * tx, cz + (.375 + 1.5) * tz
    return oz + (x - ox) / ux * uz


ZA = analemma_z(GX)                              # the parodos' cavea side at the gateway


def ground(x, z):
    """the hill, eased down to the site's edges (no 30 m cliff where the ground block ends)"""
    v = ground_raw(x, z)
    t = max(0.0, min(1.0, (X1 - abs(x)) / 26)); ef = t * t * (3 - 2 * t)          # (smoothstep, the sides only: the back keeps its height)
    if v > 0: v = min(v, max(1.5, (YTOP + 9.0) * ef))
    return v - .07 * max(0.0, z - 30.0)                                               # (falling away gently beyond the skene)


def ground_raw(x, z):
    if abs(x) > GX - 7 and abs(x) < GX + 22 and ZA - .5 < z < ZA + 9.5: return 0.0      # (the parodoi: level)
    r, d = cav.locate(x, z)
    beyond = lambda r_: YW + .2 + min(8.0, .3 * max(0.0, r_ - RWALL - 1.5))       # (the hill behind the rim, from its kerb's level)
    if d <= 0:
        if r <= RWALL: return bottom(max(0.0, r - DELTA)) - .3 if r >= R0 - 2 else 0.0
        return max(nat(x, z), beyond(r))
    inner = bottom(max(0.0, r - DELTA)) - .3 if r <= RWALL else beyond(r)
    fade = max(0.0, min(1.0, 1 - (z - analemma_z(max(abs(x), 13.0)) + 1.0) / 6))   # (no bank out in front of the cavea's ends)
    bank = (inner - .8 * d) * fade if inner - .8 * d > 0 else inner - .8 * d
    return max(0.0, bank, min(nat(x, z), bank + .6 * max(0.0, d - 4)))


rows = []
for j in range(int((Z1 - Z0) / CELL) + 1):
    z = Z0 + j * CELL
    rows.append(" ".join(str(round(ground(X0 + i * CELL, z) * 10)) for i in range(int((X1 - X0) / CELL) + 1)))
GRID = [[ground(X0 + i * CELL, Z0 + j * CELL) for i in range(int((X1 - X0) / CELL) + 1)] for j in range(int((Z1 - Z0) / CELL) + 1)]


def ground_at(x, z):
    """the terrain as built (its grid, rounded to decimetres) under (x, z): bilinear, held down to the cell's lowest corner
    plus 1 m so a tree on a steep cell stands in the ground, never on air"""
    fi, fj = (x - X0) / CELL, (z - Z0) / CELL; i, j = int(fi), int(fj); a, b = fi - i, fj - j
    c = [round(GRID[j + dj][i + di] * 10) / 10 for dj in (0, 1) for di in (0, 1)]
    bil = c[0] * (1 - a) * (1 - b) + c[1] * a * (1 - b) + c[2] * (1 - a) * b + c[3] * a * b
    return min(bil, min(c) + 1.0) - .4


A("hill", {"type": "terrain", "origin": [X0, Z0], "cell": CELL, "scale": .1, "base": -3.0, "bottom": False, "walked": True, "heights": rows},
  about="the slope of Mount Kynortion the cavea is cut into, its pines' ground; banked against the analemmata, level at the parodoi")

# ---------------------------------------------------------------- THE ORCHESTRA
A("orchestra", {"type": "column", "radius": RO, "height": .63, "sides": 48, "walked": True, "at": [[0, -.6, 0, 0]]},
  about="the ORCHESTRA, the full circle of beaten earth where the chorus danced, 20 m across")
A("orchestra kerb", {"type": "sweep", "closed": True, "step": 1.4, "walked": True, "profile": [[0, -1.0], [KERB, -1.0], [KERB, .06], [0, .06]],
                     "path": [[r4((RO + KERB) * math.sin(a)), 0, r4(-(RO + KERB) * math.cos(a))] for a in [2 * math.pi * k / 48 for k in range(48)]]},
  about="its ring of white stone, closing the whole circle")
A("thymele", {"type": "column", "radius": .6, "height": .18, "sides": 16, "at": [[0, -.1, 0, 0]]}, about="the THYMELE, the altar's round stone base in the middle")
fx, fz = cav.path(R0, 0)[0][0], cav.path(R0, 0)[0][2]
TH_E = abs(math.atan2(fx, -fz)) + .02            # (the euripos' reach about the orchestra's centre: the cavea's front ends)
RE = RO + KERB + EUR + .6
A("euripos", {"type": "sweep", "step": 1.2, "profile": [[0, -1.15], [r4(EUR + .6), -1.15], [r4(EUR + .6), -.9], [0, -.9]],
              "path": [[r4(RE * math.sin(a)), 0, r4(-RE * math.cos(a))] for a in [-TH_E + 2 * TH_E * k / 60 for k in range(61)]]},
  about="the EURIPOS, the open drainage channel round the orchestra at the seats' foot, 2 m wide, its floor")
A("euripos lip", {"type": "sweep", "path": cav.path(R0, 0, step=1.2), "step": 1.2, "walked": True, "profile": [[-.3, -1.1], [.28, -1.1], [.28, 0], [-.3, 0]]},
  about="its outer kerb, the seats' foot (following the cavea's three centres, so the channel widens a little at the ends)")
br = []
for reg, th in cav.aisles():
    px, pz = cav.point(reg, th, R0); ph = math.atan2(px, -pz); rm = RO + KERB + EUR / 2
    br.append([r4(rm * math.sin(ph)), -.12, r4(-rm * math.cos(ph)), r4(-ph)])
A("euripos bridges", box(1.0, EUR + .5, .2, br, walked=True), about="the stone slabs bridging the channel at each stairway")

# ---------------------------------------------------------------- THE SEATS
tier(D, "lower rows", cav, [(r, y) for r, y in lower], seat_profile(T, RISE_L), bands=((0, 17, 1.3), (17, None, 2.8)),
     about="the SEATS of the lower tier: 34 rows of limestone in 12 wedges (kerkides) -- one wedge drawn and placed on all; the middle "
           "eight about the orchestra's centre, the outer two each side about centres 3.5 m back across it (the THREE-CENTRED plan)")
tier(D, "upper rows", cav, [(r, y) for r, y in upper], seat_profile(T, RISE_U, drop=.7), split=2, whole_end=True, bands=((0, None, 4.0),),
     about="the EPITHEATRON, the upper tier: 21 rows in 22 wedges, its stairs between the lower tier's and on them")
proedria(D, "proedria", cav, lower[0][0], lower[0][1], T, about="the PROEDRIA, the front row's seats of honour, with backs and arms")
proedria(D, "upper proedria", cav, upper[0][0], upper[0][1], T, split=2, whole_end=True, back=.5,
         about="the second row of honour, at the upper tier's foot")
A("diazoma", {"type": "sweep", "path": cav.path(RD, DZY, step=2.0), "step": 2.0, "walked": True, "profile": [[r4(-DIAZ), -.8], [0, -.8], [0, 0], [r4(-DIAZ), 0]]},
  about="the DIAZOMA, the walkway between the tiers, 1.9 m")
A("upper tier plinth", {"type": "sweep", "path": cav.path(RU, DZY, step=2.0), "step": 2.0, "profile": [[-.6, -.4], [0, -.4], [0, .45], [-.6, .45]]},
  about="the upper tier's front, standing up off the diazoma under its first row")
A("top walk", {"type": "sweep", "path": cav.path(RTOP, YW, step=3.0), "step": 3.0, "walked": True, "profile": [[-WALK, -1.0], [0, -1.0], [0, 0], [-WALK, 0]]},
  about="the walk round the top row")
A("rim wall", {"type": "sweep", "path": cav.path(RTOP + WALK, YW, step=3.0), "step": 3.0, "profile": [[-.7, -3.5], [0, -3.5], [0, .3], [-.7, .3]]},
  about="the kerb round the cavea's rim, retaining the hill behind it: the path out onto the hillside")

# the stairways: two steps to each row, of a lighter stone
sec_l = stair_section([(r, T, y) for r, y in lower], R0, 0.0)
stairs(D, "lower stairs", cav, sec_l, cav.aisles(), width=.74,
       about="the STAIRWAYS: 13 in the lower tier, 23 in the upper, two steps to a row (half the seats' rise)")
sec_u = stair_section([(r, T, y) for r, y in upper], RU - .4, DZY, foot=[(RU - .4, DZY + .3)])
stairs(D, "upper stairs", cav, sec_u, cav.aisles(2, True), width=.74)
cheeks(D, "upper stair cheeks", cav, [(r, T, y) for r, y in upper], (RU, DZY + .3), cav.aisles(2, True),
       about="the stairs' stone carried up past the rows' cut ends either side of each upper aisle (the steep tier, where the ends showed)")

# the retaining walls (analemmata) ending the cavea, outside the end stairs
for s, reg, nm in ((1, "e", "east"), (-1, "w", "west")):
    th = s * cav.the; cx, cz = cav.C[reg]; tx, tz = math.cos(th), math.sin(th)
    e = cav.e
    top = [[r4(R0 - .3 + e), .4]] + [[r4(r + e + T), r4(y + .35)] for r, y in lower[::3] + [lower[-1]]] + [[r4(RU + e), r4(DZY + .35)]] + \
          [[r4(r + e + T), r4(y + .35)] for r, y in upper[::3] + [upper[-1]]] + [[r4(RWALL + e), r4(YW + .45)]]
    bot = [[r4(RWALL + e), r4(YW - 3.6)]] + [[r4(r + e), r4(bottom(max(0.0, r - DELTA)) - 1.2)] for r in [RTOP, RU, RD, (R0 + RD) / 2]] + [[r4(R0 - .3 + e), -1.4]]
    t = 1.5; g = .375
    ox, oz = (cx + (g + t) * tx, cz + (g + t) * tz) if s > 0 else (cx - g * tx, cz - g * tz)
    A(f"{nm} analemma", {"type": "screen", "outline": top + bot, "t": t, "at": [[r4(ox), 0, r4(oz), r4(Q - th)]]},
      about="the ANALEMMATA, the retaining walls of squared stone that end the cavea, stepping up with its rows" if s > 0 else None)

# ---------------------------------------------------------------- THE SKENE (its foundations) AND THE GATEWAYS
SZ = RO + KERB + .25                             # the proskenion's front, on the orchestra's tangent
A("proskenion stylobate", box(22.0, 1.1, .45, [[0, 0, r4(SZ + .55), 0]], walked=True),
  about="the PROSKENION's stylobate before the skene, its fourteen half columns' stumps")
stub = [.5, 1.1, .3, 1.6, .5, .3, 1.1, .5, .3, .5, 1.6, .3, 1.1, .5]
for hh in sorted(set(round(h, 1) for h in stub)):
    pts = [[r4(-10.4 + 1.6 * i), .45, r4(SZ + .5), 0] for i, h in enumerate(stub) if round(h, 1) == hh]
    A(f"proskenion columns {hh}", {"type": "column", "radius": .27, "height": hh, "sides": 10, "at": pts},
      about="the half columns, stumps of different heights" if hh == .3 else None)
SK0, SK1 = SZ + 1.6, SZ + 9.4                    # the skene's front and back
A("skene foundations", box(22.6, r4(SK1 - SK0), .25, [[0, 0, r4((SK0 + SK1) / 2), 0]], walked=True),
  about="the SKENE, the stage building: its foundations, the walls a metre or so high, the rest gone")
A("skene long walls", box(22.6, .9, .9, [[0, .25, r4(SK0 + .45), 0], [0, .25, r4(SK1 - .45), 0]]))
A("skene cross walls", box(.9, r4(SK1 - SK0 - 1.8), .7, [[r4(x), .25, r4((SK0 + SK1) / 2), 0] for x in (-10.85, -3.8, 3.8, 10.85)]))
A("paraskenia", box(3.4, 4.4, 1.0, [[r4(s * 12.9), 0, r4(SZ + 1.0), 0] for s in (-1, 1)], walked=True),
  about="the PARASKENIA, the wings either end of the proskenion, their foundations")
A("skene back stoa", box(26.0, 2.4, .4, [[0, 0, r4(SK1 + 1.4), 0]], walked=True))
# the ramps from the parodoi up to the proskenion's roof (their foundations, the climb kept), through the gateways' outer doors
for s, nm in ((1, "east"), (-1, "west")):
    x0, x1, h = 14.6, 25.0, 1.0
    zc = ZA + 6.2
    prof = [[r4(s * x0), -.3], [r4(s * x1), -.3], [r4(s * x1), .02], [r4(s * x0), h]]
    A(f"{nm} ramp", {"type": "sweep", "path": [[0, 0, r4(zc + 1.1)], [0, 0, r4(zc - 1.1)]], "step": 50.0, "profile": prof, "walked": True},
      about="the RAMPS up from the parodoi to the proskenion, their lower courses" if s > 0 else None)

for s, nm in ((1, "east"), (-1, "west")):
    x = s * GX; zs = [ZA + .55, ZA + 4.3, ZA + 8.05]
    A(f"{nm} gate plinth", box(1.3, 8.9, .3, [[r4(x), 0, r4(ZA + 4.3), 0]]),
      about="the PARODOS GATEWAYS, put back up: two doorways side by side, one into the orchestra, one onto the ramp" if s > 0 else None)
    A(f"{nm} gate piers", box(.9, 1.1, 4.3, [[r4(x), .3, r4(z), 0] for z in zs]))
    A(f"{nm} gate half columns", {"type": "column", "radius": .25, "height": 3.85, "sides": 12, "at": [[r4(x + sx * .45), .45, r4(z), 0] for z in zs for sx in (-1, 1)]},
      about="Ionic half columns on both faces of each pier")
    A(f"{nm} gate column bases", {"type": "column", "radius": .34, "height": .15, "sides": 12, "at": [[r4(x + sx * .45), .3, r4(z), 0] for z in zs for sx in (-1, 1)]})
    A(f"{nm} gate capitals", box(1.5, .9, .35, [[r4(x), 4.3, r4(z), 0] for z in zs]))
    A(f"{nm} gate architrave", box(1.1, 8.6, .6, [[r4(x), 4.65, r4(ZA + 4.3), 0]]), about="the lintels over both doorways")
    A(f"{nm} gate frieze", box(.95, 8.6, .55, [[r4(x), 5.25, r4(ZA + 4.3), 0]]))
    A(f"{nm} gate cornice", box(1.5, 9.1, .3, [[r4(x), 5.8, r4(ZA + 4.3), 0]]))
    A(f"{nm} parodos", box(17.0, 8.6, .05, [[r4(s * (GX + 1.5)), 0, r4(ZA + 4.3), 0]], walked=True))

# ---------------------------------------------------------------- THE PINES round the hill
rng = random.Random(7); pines = []
while len(pines) < 62:
    x, z = rng.uniform(X0 + 4, X1 - 4), rng.uniform(Z0 + 4, Z1 - 4)
    r, d = cav.locate(x, z)
    if d <= 2.5 and r < RWALL + 4: continue                 # (not on the seats or the rim)
    if z > -6 and abs(x) < 34 and z < SK1 + 5: continue        # (not on the stage's ground; beyond the stoa a few)
    if abs(x) > GX - 8 and abs(x) < GX + 23 and ZA - 2 < z < ZA + 11: continue   # (the parodoi clear)
    if any(math.hypot(x - a, z - c) < 6.5 for a, _, c in pines): continue
    pines.append((r4(x), r4(ground_at(x, z) - .3), r4(z)))
plant(D, "pine", pines, about="the ALEPPO PINES on the hill round the theatre")

D.first(["hill", "lower stairs", "lower stairs side", "euripos lip", "diazoma", "upper tier plinth", "upper stairs", "upper stairs side"])
ABOUT = ("THE THEATRE OF EPIDAURUS (late 4th century BC; the upper tier 2nd century BC): cut into the slope of Mount Kynortion, the "
         "cavea of 55 rows of limestone seats, ~120 m across -- 34 below the diazoma in 12 wedges, 21 above it in 22, a little more than a "
         "half circle drawn from three centres -- climbed by 13 and 23 stairways of two steps to a row, with the seats of honour at the "
         "foot of each tier; the ANALEMMATA ending it; the full round ORCHESTRA, 20 m, with its thymele and kerb, the EURIPOS channel "
         "bridged at each stair; the SKENE's foundations and the proskenion's stumps; the two restored PARODOS GATEWAYS and the ramps; the "
         "pines. %.1f m from the orchestra to the top row. Plan after OpenStreetMap ((c) OpenStreetMap contributors, ODbL). "
         "(code/tools/archgen/epidaurus.py, greek_theatre.py)" % YTOP)
FACTS = {"cavea": {"parts": ["rim wall"], "width": 120.0, "src": "Theatron/KCL, Whitman archive (119-120 m)"},
         "height": {"parts": ["top walk"], "top": 24.0, "src": "Theatron/KCL (24 m from the top tier)"},
         "orchestra": {"parts": ["orchestra"], "width": 20.0, "src": "Wikipedia (~20 m); 24.65 m with kerb and euripos (Whitman)"},
         "euripos": {"parts": ["euripos"], "width": 1.99, "src": "Ancient Theatre Archive"},
         "rows": {"count": 55, "lower": 34, "upper": 21, "src": "Wikipedia"},
         "stairways": {"count": 36, "lower": 13, "upper": 23, "src": "Wikipedia"},
         "plan": {"span_deg": 202, "axis_bearing_deg": 152, "src": "OSM way 88492221 (c) OpenStreetMap contributors, ODbL"}}
SIGNATURE = ["lower rows middle 1-17", "upper rows middle", "lower stairs", "upper stairs", "diazoma", "proedria backs middle",
             "orchestra", "thymele", "euripos", "east analemma", "east gate architrave", "skene foundations", "pine crowns"]
D.write(f"assets/architecture/{NAME}.json", name="Theatre of Epidaurus", about=ABOUT, params={"detail": 4}, era="330 BC - today", region="Greece",
        facts=FACTS, signature=SIGNATURE)
rules = [
    {"parts": ["hill"], "pattern": "materials/grass", "palette": "epidaurus-scrub", "_about": "the hillside's dry grass and scrub under the pines"},
    {"parts": ["orchestra", "east parodos", "west parodos"], "pattern": "stone/sand", "palette": "djoser-court", "_about": "the beaten earth"},
    {"parts": ["euripos"], "color": "#8d8578", "accent": "#7d7568", "pat": "ashlar"},
    {"parts": ["orchestra kerb", "thymele", "euripos bridges", "euripos lip"], "pattern": "stone/ashlar fine", "palette": "epidaurus-stairs", "moss": False,
     "_about": "the white stone of the kerb, the bridges, the altar's base"},
    {"parts": [n for n in D.build if "stair" in n], "pattern": "stone/ashlar fine", "palette": "epidaurus-stairs", "moss": False, "_about": "the stairways' lighter stone"},
    {"parts": [n for n in D.build if n.startswith("skene") or n.startswith("paraskenia") or n.endswith("ramp")], "pattern": "stone/rubble", "palette": "epidaurus-limestone",
     "_about": "the skene's foundations, rubble of the same limestone"},
    {"parts": ["pine trunks"], "color": "#5b5048", "accent": "#4a4038"},
    {"parts": ["pine crowns"], "color": "#3f5a2e", "accent": "#324a24", "_about": "the Aleppo pines' grey-green"},
    {"pattern": "stone/ashlar fine", "palette": "epidaurus-limestone", "moss": False, "_about": "the grey-gold limestone of the seats"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Theatre of Epidaurus", "building": f"architecture/{NAME}",
           "_about": "The Theatre of Epidaurus (code/tools/archgen/epidaurus.py): the seats' grey-gold limestone, the stairs and kerbs lighter, the orchestra's earth, the hillside's dry grass, the pines.",
           "stone": {"color": "#cfc3a8", "accent": "#bdb195", "pat": "ashlar"}, "rules": rules})
print(NAME, "top %.1f" % YTOP, "rim r %.1f" % RWALL, "gate z %.1f" % ZA, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
