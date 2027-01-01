# THE PHAROS OF ALEXANDRIA -- Sostratus of Cnidus for Ptolemy I and II, c. 280 BC: the lighthouse on the eastern tip of the
# island of Pharos at the mouth of Alexandria's harbours, one of the Seven Wonders of the Ancient World, standing (damaged
# by earthquakes from 956 on) till 1323; its stones went into the Citadel of Qaitbay (1477) on its site.
# BUILT TO THE ACCEPTED RECONSTRUCTION (2026-12-22): Hermann Thiersch, "Pharos, Antike, Islam und Occident" (1909) -- the
# section and elevation every later drawing follows -- with Ibn al-Shaykh's measured description (visit of 1165; Asin
# Palacios' reading) and Wikipedia's summary of both:
#   - a walled ENCLOSURE round it on the island's tip, with towers at its corners and a gate toward the island;
#   - the tower on a low stepped base, entered from a RAMP ON ARCHES that climbs from the court to a door up the south face;
#   - (1) the SQUARE LOWER STAGE, ~30 m a side at its foot and leaning in a little (here to 26.4 m), ~60 m high, many small
#     windows, and inside the RAMP round a central core, wide enough for pack animals carrying fuel to the top (Thiersch's
#     section: the ramp along the outer wall's inside round a square core); a cornice, and on its corners the TRITONS
#     blowing conch shells; the stage's flat top a terrace with a parapet;
#   - (2) the OCTAGONAL MIDDLE STAGE, ~27 m high, with a stair inside;
#   - (3) the ROUND UPPER STAGE: a drum, and on it the LANTERN of eight columns where the fire burned before the bronze
#     MIRROR that threw its light out to sea; a cupola, and on it the STATUE (Zeus Soter, the Saviour -- or Poseidon);
#   - white limestone faced with marble, granite in the courses that carry; the DEDICATION by Sostratus of Cnidus, son of
#     Dexiphanes, "to the Saviour Gods, for those who sail the sea" (Strabo 17.1.6, Lucian), on the seaward face.
#   Heights: base 1 m, square stage 60 m, octagon 27.6 m, drum 8.5 m, lantern 7.4 m, cupola 4 m, statue on its pedestal 8 m:
#   ~118 m over the sea (the sources' 100-130 m).
# ESTIMATED: the enclosure's size and towers (Thiersch draws it, nobody measured it), the ramp's slope (1:7.2), the core's
# and the ramp's widths (2.8 m), the windows' rows, the octagon's and drum's stairs (Thiersch: a stair; how it wound is
# not known), the lantern's fittings (the hearth, the mirror's size), the island's outline and the breakwater.
# NOT BUILT: the rooms Ibn al-Shaykh and al-Idrisi tell of round the ramp (the store rooms off it), the hoist for the
# fuel, the city across the harbours and the Heptastadion (out of the frame, west).
# Frame: the tower on the origin, +z north (the open sea), -z the Great Harbour and the city, y up from the sea.
#     python3 code/tools/archgen/pharos.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, at, wall_at, rough_stone, tiles
from statuary import statue
from hellenistic import marble_figure

NAME = "pharos-of-alexandria"
D = Doc(); A = D.add
box = lambda w, l, h, pl, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": pl, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]

# ---------------------------------------------------------------- THE SEA, THE ISLAND'S TIP, THE BREAKWATER
A("sea", box(420.0, 380.0, .3, [P_(-60, -.3, -20.0)]), about="the sea round the island of Pharos")
A("sea floor", box(420.0, 380.0, .4, [P_(-60, -8.0, -20.0)], flatRoof=True))
GY = 2.0                                         # the island's top, the court's ground
A("island", {"type": "loft", "axis": "y", "sides": 28, "smooth": 2, "at": [P_(-70.0, -8.0, -20.0)],
             "sections": [{"s": 0, "a": 168.0, "b": 118.0, "n": 2.8}, {"s": 7.0, "a": 158.0, "b": 108.0, "n": 2.9}, {"s": 9.3, "a": 152.0, "b": 102.0, "n": 3.0},
                          {"s": 10.0, "a": 150.0, "b": 100.0, "n": 3.0}]},
  about="the eastern tip of the island of PHAROS, a low limestone reef; the island runs on west out of the frame to the Heptastadion")
rocks = [(78.0, -40.0), (74.0, -2.0), (70.0, 30.0), (55.0, 58.0), (24.0, 76.0), (-8.0, 74.0), (66.0, -66.0), (40.0, -86.0), (83.0, 12.0), (62.0, 48.0),
         (12.0, -101.0), (-30.0, 80.0)]
for k in range(3):
    pl = [P_(x + 2.0 * k, -1.2, z - 1.5 * k, .7 * i + k) for i, (x, z) in enumerate(rocks) if i % 3 == k]
    A(f"shore rocks {k + 1}", {**rough_stone(8.0 + 2 * k, 6.0 + k, 5.5 + 1.0 * k, seed=11 + k, sink=1.0, rough=.18, sides=10, flat_top=False), "at": pl},
      about="the reef's broken rocks along the waterline round the tip" if k == 0 else None)
A("breakwater", {"type": "component", "use": "components/mole", "params": {"L": 100.0, "W": 9.0, "F": GY, "D": 6.0, "top": .4, "side": 1},
                 "at": [P_(46.0, GY, -88.0, math.radians(165))]},
  about="the BREAKWATER running out south from the tip, closing the Great Harbour's eastern side (its mouth between it and the "
        "Lochias opposite)")

A("landing", box(8.0, 2.4, 1.0, [P_(0, -1.0 + .4 * (k + 1), -128.0 + 2.4 * k) for k in range(5)]),
  about="the LANDING STEPS from the harbour up onto the island, below the enclosure's gate")
A("landing quay", box(14.0, 10.0, 3.0, [P_(0, GY - 3.0, -112.0)], walked=True))

# ---------------------------------------------------------------- THE ENCLOSURE
X0, X1, Z0, Z1 = -52.0, 52.0, -84.0, 36.0        # the court's walls' outer lines
WT, WH = 2.4, 9.0
A("court", box(X1 - X0, Z1 - Z0, .4, [P_(0, GY - .4, (Z0 + Z1) / 2)], walked=True), about="the walled COURT round the tower, paved")
A("court walls", box(X1 - X0 - 2 * WT, WT, WH, [P_(0, GY, Z1 - WT / 2)]), about="the enclosure's walls of local limestone")
GW = 4.0                                         # the gateway's width
sw = (X1 - X0 - GW) / 2 - 5.0
A("court walls south", box(sw, WT, WH, [P_(s * (GW / 2 + 5.0 + sw / 2), GY, Z0 + WT / 2) for s in (-1, 1)]))
A("court walls side", box(WT, Z1 - Z0, WH, [P_(s * (X1 - WT / 2), GY, (Z0 + Z1) / 2) for s in (-1, 1)]))
CT = [P_(sx * (X1 - 1.6), GY, z) for sx in (-1, 1) for z in (Z0 + 1.6, Z1 - 1.6)]
A("court towers", {"type": "prism", "plan": {"sides": 16, "radius": 4.6}, "height": 13.0, "at": CT}, about="its round towers at the four corners")
A("court tower merlons", {"type": "enclosure", "plan": {"sides": 16, "radius": 4.6}, "thickness": .6, "height": 1.3, "glass": False,
                          "openings": {"pattern": "1", "width": .7, "sill": .5, "springing": 1.3, "head": {"profile": "flat"}}, "at": [[p[0], GY + 13.0, p[2], 0] for p in CT]})
mer = [P_(X0 + 6.0 + 3.0 * i, GY + WH, Z1 - WT / 2) for i in range(31)] + \
      [P_(s * (X1 - WT / 2), GY + WH, Z0 + 6.4 + 3.0 * i, Q) for i in range(37) for s in (-1, 1)] + \
      [P_(s * (GW / 2 + 5.0 + 1.6 + 3.0 * i), GY + WH, Z0 + WT / 2) for i in range(14) for s in (-1, 1)]
A("court merlons", box(1.2, WT, 1.2, mer))
A("gate towers", box(5.0, 6.0, 12.0, [P_(s * (GW / 2 + 2.5), GY, Z0 + 2.0) for s in (-1, 1)]), about="the GATE toward the island, between two square towers")
A("gate lintel", box(GW + .4, 6.0, 5.0, [P_(0, GY + 7.0, Z0 + 2.0)]), about="the gate's lintel block, 5 m clear under it")
A("gate merlons", box(1.2, 6.0, 1.2, [P_(x, GY + 12.0, Z0 + 2.0) for x in (-6.0, -3.0, 0.0, 3.0, 6.0)]))

# ---------------------------------------------------------------- THE TOWER: dimensions
B0, B1, H1 = 15.0, 13.2, 60.0                    # the square stage: half its side at the foot and the top, its height
I = 11.4                                         # half the inside (the outer wall's inner face, plumb)
C = 8.6                                          # half the core
W = I - C                                        # the ramp's width, 2.8 m
c = (I + C) / 2                                  # the ramp's middle line
Y0 = GY + 1.05                                   # the stage's foot, on its stepped base
E, DH = 6.0, 4.2                                 # the door's sill over the foot, its height
Ye = Y0 + E
TD = .6                                          # the terrace deck's thickness
YT = Y0 + H1                                     # the terrace (the square stage's top)
thick = lambda y: (B0 - I) - (B0 - B1) * (y - Y0) / H1     # the outer wall's thickness at y
half = lambda y: B0 - (B0 - B1) * (y - Y0) / H1            # half the outer face at y
A("tower base", {"type": "crepidoma", "width": r4(2 * B0 + .8), "length": r4(2 * B0 + .8), "steps": 3, "stepH": .35, "stepOut": .45,
                 "at": [P_(0, GY, 0)]}, about="the tower's low stepped base, granite")

# the square stage's shell, battered outside, plumb inside: a sweep round the inner face (sharp corners), its section the
# wall's -- in three bands so the door can pass the middle one
def shell(name, y0, y1, gap=None, about=None):
    t0, t1 = thick(y0), thick(y1)
    prof = [[0, 0], [0, r4(y1 - y0)], [r4(-t1), r4(y1 - y0)], [r4(-t0), 0]]       # (u right of the way: inward on a CCW path)
    loop = [[I, -I], [I, I], [-I, I], [-I, -I]]
    if gap:
        path = [[gap, 0, -I]] + [[x, 0, z] for x, z in loop] + [[-gap, 0, -I]]
    else:
        path = [[x, 0, z] for x, z in loop]
    A(name, {"type": "sweep", "sharp": True, "closed": not gap, "step": 100.0, "path": [[r4(v) for v in p] for p in path], "profile": prof,
             "at": [P_(0, y0, 0)]}, about=about)
shell("stage 1", Y0, Ye, about="THE FIRST STAGE: the square tower, 30 m a side at its foot leaning in to 26.4 m at 60 m, its walls 3.6 m thick "
                               "at the foot and 1.8 m at the top, the inside face plumb")
shell("stage 1 door band", Ye, Ye + DH, gap=1.6)
shell("stage 1 upper", Ye + DH, YT - TD)
A("stage 1 fill", {"type": "prism", "plan": {"rect": [2 * I, 2 * I]}, "height": r4(E + .05 - .5), "at": [P_(0, Y0 - .05, 0)]},
  about="the solid masonry under the door's level (the ramp starts at the door)")
D.slabs("ramp foot floor", [(x0, z0 + .0, x1, z1) for x0, z0, x1, z1 in tiles(-I, -I, I, I, [(0.0, -I, c - W / 2, -C)])], Ye - .5, h=.5,
        about="the floor at the door's level, round the ramp's first run (which starts on the masonry under it)")
A("core", {"type": "prism", "plan": {"rect": [2 * C, 2 * C]}, "height": r4(YT - TD - Ye), "at": [P_(0, Ye, 0)]},
  about="the square CORE the ramp winds round")
A("door threshold", box(3.2, thick(Ye) + .1, .12, [P_(0, Ye, -(I + thick(Ye) / 2))], walked=True))

# THE RAMP: from the door east, round the core anticlockwise (seen from above), level at the corners, 1:7.2 between
RUN = 2 * c - W                                  # a side's run between two corner landings, 17.2 m
NRUN = 22
g = (YT - Ye) / (c - W / 2 + NRUN * RUN)
pts = [[0.0, Ye, -c]]
y = Ye + g * (c - W / 2)
x_, z_ = c - W / 2, -c
pts.append([x_, y, z_])
dirs = [(0, 1), (-1, 0), (0, -1), (1, 0)]       # east side north, north side west, west side south, south side east
corners = [(c, -c), (c, c), (-c, c), (-c, -c)]
for k in range(NRUN):
    cx, cz = corners[k % 4]; dx, dz = dirs[k % 4]
    pts.append([cx, y, cz])                       # the corner landing: in, round, out, level
    pts.append([cx + dx * W / 2, y, cz + dz * W / 2])
    y += g * RUN
    pts.append([cx + dx * (2 * c - W / 2), y, cz + dz * (2 * c - W / 2)])
assert abs(y - YT) < 1e-6
EMB = .06                                        # (into the walls either side)
A("ramp", {"type": "sweep", "sharp": True, "step": 100.0, "walked": True, "path": [[r4(v) for v in p] for p in pts],
           "profile": [[r4(-W / 2 - EMB), -.5], [r4(W / 2 + EMB), -.5], [r4(W / 2 + EMB), 0], [r4(-W / 2 - EMB), 0]]},
  about="THE RAMP inside the square stage: 2.8 m wide, for the pack animals that carried the fuel up (Ibn al-Shaykh), from the door "
        "round the core five and a half times anticlockwise to the terrace, rising 1 in 7.2, level on the corners")
lx0, lx1 = -c + W / 2, c + W / 2                  # the last run (along the north side, westward) and the corner before it come out
A("terrace", {"type": "prism", "plan": {"rect": [r4(2 * B1 + 1.6), r4(2 * B1 + 1.6)], "well": {"rect": [r4(lx1 - lx0), r4(W)], "at": [r4((lx0 + lx1) / 2), r4(c)]}},
              "height": TD, "walked": True, "at": [P_(0, YT - TD, 0)]},
  about="the TERRACE on the first stage, its slab standing out 0.8 m as the cornice's crown; open over the ramp's last run")
A("cornice", {"type": "sweep", "sharp": True, "closed": True, "step": 100.0, "cantilever": .9,
              "path": [[r4(B1), 0, r4(-B1)], [r4(B1), 0, r4(B1)], [r4(-B1), 0, r4(B1)], [r4(-B1), 0, r4(-B1)]],
              "profile": [[.05, -1.4], [.05, 0], [-.8, 0], [-.55, -.35], [-.3, -.55], [-.12, -1.0], [-.12, -1.4]], "at": [P_(0, YT - TD, 0)]},
  about="the cornice round the first stage's head")
PB = B1 + .8                                     # the parapet's outer line
A("terrace parapet", {"type": "enclosure", "plan": {"rect": [r4(2 * PB), r4(2 * PB)]}, "thickness": .5, "height": 1.15, "openings": [], "at": [P_(0, YT, 0)]},
  about="the terrace's parapet")
TP = PB - .5 - 1.6                               # the Tritons' pedestals, in the corners
A("triton pedestals", box(3.0, 3.0, 1.5, [P_(sx * TP, YT, sz * TP) for sx in (-1, 1) for sz in (-1, 1)]))
tri = []
for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
    tri.append([r4(sx * TP), r4(YT + 1.5), r4(sz * TP), r4(math.atan2(sx, sz))])
marble_figure(D, "triton", tri, 5.6, pose="triton",
              about="the TRITONS on the corners of the first stage, blowing conch shells, facing out (Ibn al-Shaykh; Thiersch) -- bronze")

# the windows: rows of small ones up every face, outside and in, lighting the ramp and the rooms
win_o, win_i = [], []
for k in range(12):
    yw = Ye + DH + 1.2 + 4.0 * k
    if yw + 1.6 > YT - TD - 1.5: break
    hf = half(yw + .8)
    for d in (-9.0, -4.5, 0.0, 4.5, 9.0) if k % 2 == 0 else (-6.75, -2.25, 2.25, 6.75):
        for yaw, (ox, oz) in ((0.0, (d, hf)), (math.pi, (-d, -hf)), (Q, (hf, -d)), (-Q, (-hf, d))):
            win_o.append(P_(ox, yw, oz, yaw))
            win_i.append(P_(ox * I / hf if abs(ox) > abs(oz) else ox, yw, oz * I / hf if abs(oz) > abs(ox) else oz, yaw))
A("windows", box(1.0, .16, 1.7, win_o), about="the windows up the square stage, small, in rows (Thiersch's elevation)")
A("windows inside", box(1.0, .16, 1.7, win_i))
# the door: a granite frame -- jambs and a lintel standing proud of the batter -- and its reveals lined dark (the bronze-
# plated leaves stand open against them)
zf = -half(Ye + DH / 2)
A("door jambs", box(.7, .6, DH, [P_(s * (1.6 + .35), Ye, zf - .1) for s in (-1, 1)]), about="the door's granite frame: jambs and lintel")
A("door lintel", box(5.0, .7, 1.0, [P_(0, Ye + DH, -half(Ye + DH) - .15)]))
A("door leaves", box(.12, thick(Ye) - .2, DH - .1, [P_(s * (1.6 - .06), Ye, -(I + thick(Ye) / 2) - .1) for s in (-1, 1)]),
  about="its leaves, plated with bronze, standing open against the reveals")
A("door soffit", box(3.2, thick(Ye + DH), .1, [P_(0, Ye + DH - .1, -(I + thick(Ye + DH) / 2))]))
# the dedication on the seaward face, under the cornice: a framed tablet standing proud, its letters bronze
hz, yd = half(YT - TD - 3.3), YT - TD - 4.6
A("dedication panel", box(21.0, .7, 2.6, [P_(0, yd, hz)]),
  about="the DEDICATION: 'Sostratus son of Dexiphanes of Cnidus to the Saviour Gods, for those who sail the sea' (Strabo, Lucian), on a "
        "framed tablet on the seaward face")
A("dedication frame", box(22.2, .9, .4, [P_(0, yd - .4, hz), P_(0, yd + 2.6, hz)]))
A("dedication frame 2", box(.6, .9, 2.6, [P_(s * 10.8, yd, hz) for s in (-1, 1)]))
WORDS = [["SOSTRATOS", "DEXIPHANOUS", "KNIDIOS"], ["THEOIS", "SOTERSIN", "HYPER", "TON", "PLOIZOMENON"]]   # (Strabo 17.1.6)
ded = []
for row, words in enumerate(WORDS):
    L = sum(.42 * len(w) for w in words) + .9 * (len(words) - 1)
    x = -L / 2
    for w in words:
        for k in range(len(w)):
            ded.append(P_(x + .42 * k + .17, yd + (1.5 if row == 0 else .6), hz + .35))
        x += .42 * len(w) + .9
A("dedication letters", box(.3, .1, .5, ded), about="its letters, in gilt bronze: SOSTRATOS DEXIPHANOUS KNIDIOS / "
                                                   "THEOIS SOTERSIN HYPER TON PLOIZOMENON")

# ---------------------------------------------------------------- THE APPROACH RAMP ON ARCHES
ZD = -half(Ye)                                   # the south face at the door
LR = (Ye - GY) * 7.0
ZF = ZD - LR
DK = 1.0                                         # the deck's depth
A("approach", {"type": "sweep", "sharp": True, "step": 100.0, "walked": True, "path": [[0, r4(GY), r4(ZF)], [0, r4(Ye), r4(ZD + .3)]],
               "profile": [[-2.5, -DK], [2.5, -DK], [2.5, 0], [-2.5, 0]]},
  about="the RAMP ON ARCHES from the court to the door 7 m up the south face (Thiersch), 5 m wide")
A("approach parapets", {"type": "sweep", "sharp": True, "step": 100.0, "path": [[0, r4(GY + 1.0), r4(ZF + 7.0)], [0, r4(Ye + 1.0), r4(ZD + .3)]],
                        "profile": [[-2.5, -1.0], [-2.0, -1.0], [-2.0, .1], [-2.5, .1]]})
A("approach parapets 2", {"type": "sweep", "sharp": True, "step": 100.0, "path": [[0, r4(GY + 1.0), r4(ZF + 7.0)], [0, r4(Ye + 1.0), r4(ZD + .3)]],
                          "profile": [[2.0, -1.0], [2.5, -1.0], [2.5, .1], [2.0, .1]]})
BAY, AW, SINK = 5.0, 3.4, .4                     # a bay, its arch's span; the piers set into the court's paving
soffit = lambda z: GY + (Ye - GY) * (z - ZF) / LR - DK
z = ZD - .6
nb = 0
while True:
    z1 = z - BAY
    hb = soffit(z) + .02 - GY                    # the soffit at the bay's high end, over the court
    spr = soffit(z1) - .2 - AW / 2 - GY          # the arch's springing: its crown .2 under the soffit's low end
    if spr < .6: break
    nb += 1
    A(f"approach arcade {nb}", {"type": "wall", "width": BAY, "height": r4(hb + SINK), "thickness": 4.6, "glass": False,
                                "openings": [{"at": r4(BAY / 2), "width": AW, "sill": SINK, "springing": r4(spr + SINK), "head": {"profile": "semicircular"}}],
                                "at": [wall_at(0, GY - SINK, (z + z1) / 2, Q, 4.6)]},
      about="the arches under it" if nb == 1 else None)
    z = z1
ZA = ZF + (DK - SINK + .2) / (Ye - GY) * LR      # (below there the deck's own depth reaches the ground)
SL = (Ye - GY) / LR
A("approach foot", {"type": "prism", "plan": {"rect": [4.6, r4(z - ZA)]}, "height": r4(soffit((z + ZA) / 2) - .01 - GY + SINK), "slope": [0, r4(SL)],
                    "at": [P_(0, GY - SINK, (z + ZA) / 2)]},
  about="its foot, solid, under the deck")

# ---------------------------------------------------------------- THE OCTAGON
R2 = C / math.cos(math.pi / 8)                   # its corners' radius: its faces on the core's
H2 = 27.0
OT = 1.8
YD = YT + H2 + .6                                # the octagon's deck (top)
def face_of(n, want):
    """the number of a regular plan's face whose outward normal points `want` (radians from +z toward +x): planPoints'
    order (corners at (k + .5) 2 pi / n from +z, reversed to run clockwise seen from above)"""
    pts = [(math.sin((k + .5) * 2 * math.pi / n), math.cos((k + .5) * 2 * math.pi / n)) for k in range(n)]
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    if area > 0: pts = pts[::-1]
    best, bi = -9, 0
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        m = math.atan2((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        d = math.cos(m - want)
        if d > best: best, bi = d, i
    return bi
oct_win = [{"h": 5.0, "openings": []}] + [{"h": 6.0, "openings": [{"at": 0, "width": .9, "sill": 2.5, "springing": 4.2, "head": {"profile": "semicircular"}}]} for _ in range(3)] + \
          [{"openings": []}]
oct_door = [{"h": 5.0, "openings": [{"at": 0, "width": 1.8, "sill": 0, "springing": 2.6, "head": {"profile": "semicircular"}}]}] + oct_win[1:]
A("octagon", {"type": "enclosure", "plan": {"sides": 8, "radius": r4(R2)}, "thickness": OT, "height": H2, "glass": False, "tiers": oct_win,
              "faces": {str(face_of(8, 0.0)): oct_door}, "at": [P_(0, YT, 0)]},
  about="THE SECOND STAGE: the octagon, 17.2 m across its faces, 27 m high, its door from the terrace on the seaward side, three rows of windows")
SA = (0.0, 2.9)                                  # the octagon's stair, north of the middle; the drum's, south
SB = (0.0, -2.9)
SR, SN = 2.3, .3
A("octagon stair", {"type": "spiral-stair", "radius": SR, "newel": SN, "turn": 15, "top": r4(YD - YT), "landing": 1.6, "soffit": .25,
                    "at": [P_(SA[0], YT, SA[1], 0.0)]},
  about="the octagon's stair: a stone spiral from the terrace to the octagon's deck, coming up inside the drum")
A("octagon deck", {"type": "prism", "plan": {"sides": 8, "radius": r4(R2 + .75), "well": {"radius": r4(SR + .1), "sides": 24, "at": [SA[0], SA[1]]}},
                   "height": .6, "walked": True, "cantilever": .9, "at": [P_(0, YD - .6, 0)]},
  about="the octagon's deck and cornice, the gallery round the drum")
A("octagon parapet", {"type": "enclosure", "plan": {"sides": 8, "radius": r4(R2 + .7)}, "thickness": .45, "height": 1.1, "openings": [], "at": [P_(0, YD, 0)]})
# its dress (Thiersch): a plinth moulding, string courses at the windows' rows, a pilaster at each angle, a cornice under the deck
OCT = [[r4(R2 * math.sin(-(k + .5) * math.pi / 4)), 0, r4(R2 * math.cos(-(k + .5) * math.pi / 4))] for k in range(8)]   # (anticlockwise: u in)
octsweep = lambda name, y, prof, about=None: A(name, {"type": "sweep", "sharp": True, "closed": True, "step": 100.0, "path": OCT, "profile": prof,
                                                      "at": [P_(0, y, 0)]}, about=about)
octsweep("octagon plinth", YT, [[.1, 0], [.1, .9], [-.15, .9], [-.4, .35], [-.4, 0]], about="the octagon's plinth moulding, string courses and cornice")
A("octagon courses", {"type": "sweep", "sharp": True, "closed": True, "step": 100.0, "path": OCT, "profile": [[.1, 0], [.1, .35], [-.22, .35], [-.22, 0]],
                      "at": [P_(0, YT + y0, 0) for y0 in (5.0, 11.0, 17.0, 23.0)]})
octsweep("octagon cornice", YD - .6, [[.05, -1.1], [.05, 0], [-.72, 0], [-.5, -.3], [-.25, -.5], [-.12, -1.1]])
A("octagon pilasters", box(1.0, .5, r4(H2 - .9), [P_(R2 * math.sin(t), YT + .9, R2 * math.cos(t), t) for t in [(k + .5) * math.pi / 4 for k in range(8)]]),
  about="a pilaster at each angle")

# ---------------------------------------------------------------- THE DRUM, THE LANTERN, THE STATUE
R3, H3 = 6.6, 8.0
YL = YD + H3 + .5                                # the lantern's floor
A("drum", {"type": "enclosure", "plan": {"sides": 16, "radius": R3}, "thickness": 1.0, "height": H3, "glass": False,
           "tiers": [{"h": 3.2, "openings": []}, {"h": 2.6, "openings": [{"at": 0, "width": .7, "sill": .4, "springing": 1.9, "head": {"profile": "semicircular"}}]}, {"openings": []}],
           "faces": {str(face_of(16, math.pi)): [{"h": 3.2, "openings": [{"at": 0, "width": 1.5, "sill": 0, "springing": 2.4, "head": {"profile": "semicircular"}}]},
                                                 {"h": 2.6, "openings": []}, {"openings": []}]},
           "at": [P_(0, YD, 0)]},
  about="THE THIRD STAGE: the round drum, 13.2 m across, its door onto the octagon's gallery toward the harbour")
A("drum stair", {"type": "spiral-stair", "radius": SR, "newel": SN, "turn": 15, "top": r4(YL - YD), "landing": 1.6, "soffit": .25,
                 "at": [P_(SB[0], YD, SB[1], 0.0)]},
  about="the drum's stair, up to the lantern")
A("lantern floor", {"type": "prism", "plan": {"sides": 16, "radius": R3 + 1.0, "well": {"radius": r4(SR + .1), "sides": 24, "at": [SB[0], SB[1]]}},
                    "height": .5, "walked": True, "cantilever": 1.1, "at": [P_(0, YL - .5, 0)]},
  about="the lantern's floor, its edge the gallery round the columns")
A("lantern parapet", {"type": "enclosure", "plan": {"sides": 16, "radius": R3 + .95}, "thickness": .3, "height": 1.0, "openings": [], "at": [P_(0, YL, 0)]})
LC_R, LC_H = 5.7, 6.4
A("lantern columns", {"type": "column", "radius": .42, "height": LC_H, "sides": 12, "taper": .88,
                      "at": [P_(LC_R * math.sin((k + .5) * math.pi / 4), YL, LC_R * math.cos((k + .5) * math.pi / 4)) for k in range(8)]},
  about="THE LANTERN: eight columns round the fire chamber")
A("lantern capitals", box(1.1, 1.1, .45, [P_(LC_R * math.sin((k + .5) * math.pi / 4), YL + LC_H, LC_R * math.cos((k + .5) * math.pi / 4), (k + .5) * math.pi / 4)
                                         for k in range(8)]))
YE = YL + LC_H + .45
A("lantern entablature", {"type": "prism", "plan": {"sides": 16, "radius": 6.4}, "height": 1.0, "cantilever": .9, "at": [P_(0, YE, 0)]})
A("cupola", {"type": "column", "radius": 6.0, "height": 4.0, "taper": .3, "sides": 16, "at": [P_(0, YE + 1.0, 0)]}, about="the cupola over the lantern")
A("cupola ring", {"type": "column", "radius": 6.25, "height": .45, "sides": 16, "at": [P_(0, YE + 1.0, 0)]}, about="the ring moulding round its foot")
A("cupola ring 2", {"type": "column", "radius": 6.1, "height": .3, "sides": 16, "at": [P_(0, YE + 1.45, 0)]})
YS = YE + 5.0
A("statue plinth", box(2.6, 2.6, .6, [P_(0, YS, 0)]), about="the statue's base: a square granite plinth, the round pedestal, its cap")
A("statue pedestal", {"type": "column", "radius": 1.0, "height": 1.6, "sides": 12, "at": [P_(0, YS + .6, 0)]})
A("statue cap", box(2.3, 2.3, .3, [P_(0, YS + 2.2, 0)]))
YS += 2.5 - 1.6
A("hearth", {"type": "column", "radius": 1.1, "height": .7, "sides": 12, "flatRoof": True, "at": [P_(0, YL, 2.6)]}, about="the hearth the fire burned on")
A("fire", {"type": "marker", "role": "fire", "at": [P_(0, YL + .7, 2.6)], "data": {"r": 1.0, "h": 2.2}})
A("mirror stand", box(.5, .5, 1.6, [P_(0, YL, .55)]))
A("mirror", {"type": "loft", "axis": "z", "sides": 20, "at": [P_(0, YL + 3.2, .3)],
             "sections": [{"s": 0, "a": 1.6, "b": 1.6}, {"s": .12, "a": 1.6, "b": 1.6}, {"s": .3, "a": 1.25, "b": 1.25}]},
  about="the MIRROR of polished bronze behind the fire, throwing its light out to sea (the Arab writers)")
A("zeus soter", statue((0, YS + 1.6, 0), kind="man", style="greek", stone="bronze", scale=3.8, seed=41, face=-Q, pose="spear bearer",
                       hold={"R": "items/weapons/pike"}),
  about="the statue on the top: ZEUS SOTER (the Saviour) -- or Poseidon -- in bronze, looking out to sea")
TOP = YS + 1.6 + 1.78 * 3.8

D.first(["sea floor"])
ABOUT = ("THE PHAROS OF ALEXANDRIA (Sostratus of Cnidus, c. 280 BC; fell 1323), one of the Seven Wonders, as Thiersch (1909) and "
         "Ibn al-Shaykh (1165) give it: on the eastern tip of the island of Pharos within a walled court with corner towers, a ramp "
         "on arches to its door; the square first stage, 30 m a side leaning in, 60 m high, its windows in rows and inside it the "
         "RAMP for pack animals winding round the core to the terrace; the Tritons with their conches on its corners; the octagon "
         "with its stair; the round drum and the lantern of columns, the fire and the bronze mirror; on the top Zeus Soter, "
         "%.0f m over the sea; the dedication of Sostratus on the seaward face; the breakwater. (code/tools/archgen/pharos.py)" % TOP)
D.write(f"assets/architecture/{NAME}.json", name="Pharos of Alexandria", about=ABOUT, params={"detail": 4}, era="280 BC - 1323", region="Egypt (Alexandria)")

TRITON = [n for n in D.parts if n.startswith("triton ") and n != "triton pedestals"]
rules = [
    {"parts": ["sea"], "color": "#2f6478", "accent": "#28566a", "pat": "plaster", "_about": "the blue Mediterranean"},
    {"parts": ["sea floor"], "color": "#4a5a50", "accent": "#3e4c44", "pat": "plaster"},
    {"parts": ["breakwater/mole mound", "breakwater/mole head", "breakwater/mole parapet", "breakwater/mole bollards", "landing", "landing quay"],
     "pattern": "stone/ashlar", "palette": "rhodes-stone", "moss": False, "_about": "the breakwater's rubble and blocks, the landing steps"},
    {"parts": ["island", "shore rocks 1", "shore rocks 2", "shore rocks 3"], "pattern": "stone/rock face", "palette": "rhodes-stone", "moss": False,
     "_about": "the island's low limestone rock"},
    {"parts": ["windows", "door soffit"], "color": "#2e2924", "accent": "#26221e", "pat": "plaster"},
    {"parts": ["windows inside"], "color": "#a9bccb", "accent": "#93a9ba", "pat": "plaster", "_about": "the windows seen from inside: the sky's light"},
    {"parts": ["door leaves"], "color": "#4a3a26", "accent": "#3a2c1c", "pat": "plaster", "_about": "the door's bronze-plated leaves, dark"},
    {"parts": ["dedication panel", "dedication frame", "dedication frame 2"], "color": "#d6cdbb", "accent": "#c9bfab", "pattern": "stone/ashlar fine",
     "_about": "the tablet, a warmer, darker stone than the facing"},
    {"parts": TRITON + ["mirror", "dedication letters"], "pattern": "materials/hammered", "palette": "helios-bronze", "scale": 4.0, "moss": False, "_about": "bronze"},
    {"parts": ["hearth"], "color": "#3a3330", "accent": "#2a2420", "pat": "plaster", "_about": "the blackened hearth"},
    {"parts": ["court", "terrace", "octagon deck", "lantern floor", "door threshold"] + [n for n in D.parts if n.startswith("ramp foot floor")], "surface": "floor", "pattern": "floors/flagstones", "palette": "limestone"},
    {"parts": ["ramp", "approach"], "surface": "floor", "pattern": "floors/flagstones", "palette": "limestone", "_about": "the ramps' worn paving"},
    {"parts": ["approach"], "pattern": "stone/ashlar", "palette": "rhodes-stone", "moss": False, "_about": "the ramp's deck, its sides"},
    {"parts": ["court walls", "court walls south", "court walls side", "court towers", "court tower merlons", "court merlons", "gate towers", "gate lintel",
               "gate merlons", "approach foot", "approach parapets", "approach parapets 2"] + [n for n in D.parts if n.startswith("approach arcade")],
     "pattern": "stone/ashlar", "palette": "rhodes-stone", "moss": False, "_about": "the court's walls and the arches of local limestone"},
    {"parts": ["tower base", "lantern columns", "triton pedestals", "door jambs", "door lintel", "statue plinth", "statue cap"], "pattern": "stone/ashlar fine", "palette": "granite-rose", "moss": False,
     "_about": "red-grey Aswan granite: the base, the columns, the pedestals"},
    {"pattern": "stone/ashlar fine", "palette": "mausoleum-marble", "moss": False, "_about": "the tower's white limestone and marble"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Pharos of Alexandria", "building": f"architecture/{NAME}",
           "_about": "The Pharos of Alexandria (code/tools/archgen/pharos.py): the tower in white limestone (marble facing), granite base and columns, the court and causeway of local limestone, bronze figures, the blue sea.",
           "stone": {"color": "#ebe7de", "accent": "#d9d4c8", "pat": "ashlar"}, "rules": rules})
print(NAME, "top %.1f" % TOP, "slope 1:%.2f" % (1 / g), "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
