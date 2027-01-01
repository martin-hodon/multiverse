# KARNAK, the precinct of Amun-Re at Thebes (Luxor), AS IT STANDS TODAY -- built over 2,000 years: the main east-west
# axis from the quay on the old Nile canal through six pylons to the Akh-menu, the sacred lake south of it, the
# north-south axis's courts and pylons (7th-10th) toward the precinct of Mut.
# PLAN (2026-12-22): OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0; code/tools/archgen/osm/karnak.json, read in the
# frame below): every pylon's towers and gate, the Great Hypostyle Hall, the Great Court and its north colonnade, the
# Kiosk of Taharqa, Seti II's shrine, Ramesses III's temple, the Bubastite portal, the two groups of rams in the court,
# the quay's T-shaped tribune and the avenue's rams, the Wadjet hall, the bark shrine, the Middle Kingdom court, the
# Akh-menu, Thutmose III's enclosure walls, the Edifice of Taharqa, the sacred lake, the cachette court and the walls
# of the southern courts. Frame: +x along the main axis toward the east-south-east (the OSM plan turned 28.2 degrees),
# +z toward the south-south-west, the origin in the hypostyle hall, y up from the pavement.
# SOURCED (Wikipedia, Karnak, Great Hypostyle Hall; Brand's Karnak Great Hypostyle Hall Project): the hall 103 by 52 m,
# 134 columns in 16 rows -- the 12 open-papyrus nave columns 21 m high, 3.6 m across, the 122 closed-bud side
# columns ~15 m -- the nave lit by a clerestory of stone grilles, its roof mostly fallen; the First Pylon 113 m wide,
# 15 m thick, unfinished (planned ~43 m; its south tower stands 31.6 m, the north 21.7 m), the mud-brick construction
# ramp still behind it; Taharqa's kiosk (one of its ten 21 m columns standing); Seti II's triple shrine; Ramesses III's
# temple (pylon, court of Osiride pillars, hypostyle, three chapels) breaking through the court's south wall; the
# obelisks of Thutmose I (19.5 m) and Hatshepsut (29.6 m, the northern of her pair; the top of the fallen one lies by
# the lake); the Akh-menu's festival hall (44 by 16 m, 20 tent-pole columns in two rows round which 32 square pillars
# stand); Amenhotep III's granite scarab at the lake's north-west corner.
# ESTIMATED: pylon heights where ruined, the court's colonnades' column count, the Osiride figures' places in the Wadjet
# hall (along the back of the 4th pylon), the rams' size (4.2 m), the Ramesses III temple's inner plan, the Akh-menu's
# back rooms as low walls, the southern pylons' heights, the enclosure walls' heights (ruined, 5-6 m).
# NOT BUILT: the mud-brick temenos wall, the precincts of Mut and Montu, the temples of Khonsu, Opet and Ptah, the
# colossi before the 2nd and 7th pylons, the open-air museum, the reliefs (painted on as finishes).
#     python3 code/tools/archgen/karnak.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, tiles, yaw_along
from egypt import boxes, cornice, osiride, sphinx_lofts, place, umbel, bud

NAME = "karnak"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
PI = math.pi


def seg(name, a, b, t, h, y0=0.0, about=None, **kw):
    """a straight wall t thick from plan point a to b (x, z), h tall from y0, as boxes grouped by length (one part a
    length): used for the ruined enclosure walls and the southern courts' walls"""
    L = math.dist(a, b); yaw = yaw_along(b[0] - a[0], b[1] - a[1])
    return box(L, t, h, [P_((a[0] + b[0]) / 2, y0, (a[1] + b[1]) / 2, yaw)], **kw)


def walls(name, pts, t, h, about=None, gaps=()):
    """a polyline wall through pts as one part per segment ('name', 'name 2'...); `gaps` [(i, f0, f1)]: segment i left
    open between the fractions f0 and f1 of its length (a gate)"""
    k = 0
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        spans = [(0.0, 1.0)]
        for gi, f0, f1 in gaps:
            if gi == i: spans = [(0.0, f0), (f1, 1.0)]
        for s0, s1 in spans:
            p = (a[0] + (b[0] - a[0]) * s0, a[1] + (b[1] - a[1]) * s0); q = (a[0] + (b[0] - a[0]) * s1, a[1] + (b[1] - a[1]) * s1)
            k += 1
            A(name if k == 1 else f"{name} {k}", seg(name, p, q, t, h), about=about if k == 1 else None)


# ---------------------------------------------------------------- THE GROUND, THE OLD HARBOUR, THE SACRED LAKE
LAKE = (107.0, 72.0, 239.0, 155.0)              # x0, z0, x1, z1 (OSM: the lake's stone edge)
BASIN = (-246.0, -40.0, -217.5, 40.0)           # the old harbour west of the quay: dry, excavated
G0 = (-246.0, -80.0, 250.0, 356.0)
HOLES = []                                      # (the pylon towers' feet: no ground under the solid -- see the end)
bx, bz = (BASIN[0] + BASIN[2]) / 2, (BASIN[1] + BASIN[3]) / 2
A("harbour floor", box(BASIN[2] - BASIN[0], BASIN[3] - BASIN[1], .5, [[r4(bx), -3.5, r4(bz), 0]], walked=True),
  about="the floor of the old HARBOUR where the canal from the Nile reached the temple: dry today, dug out")
A("harbour banks", box(BASIN[2] - BASIN[0], 1.0, 3.0, [[r4(bx), -3.0, r4(BASIN[1] + .5), 0], [r4(bx), -3.0, r4(BASIN[3] - .5), 0]]),
  about="its banks, faced with stone")
lx, lz = (LAKE[0] + LAKE[2]) / 2, (LAKE[1] + LAKE[3]) / 2
LW, LD = LAKE[2] - LAKE[0], LAKE[3] - LAKE[1]
A("sacred lake water", box(LW - 2.0, LD - 2.0, .3, [[r4(lx), -2.6, r4(lz), 0]]), about="the SACRED LAKE, ~130 by 83 m with its stone edge, where the priests purified themselves")
A("sacred lake floor", box(LW, LD, .5, [[r4(lx), -4.0, r4(lz), 0]]))
A("sacred lake walls", box(LW, 1.0, 3.5, [[r4(lx), -3.5, r4(LAKE[1] + .5), 0], [r4(lx), -3.5, r4(LAKE[3] - .5), 0]]),
  about="its stone retaining walls")
A("sacred lake walls 2", box(LD - 2.0, 1.0, 3.5, [[r4(LAKE[0] + .5), -3.5, r4(lz), Q], [r4(LAKE[2] - .5), -3.5, r4(lz), Q]]))
lake_steps = [[r4(lx + dx), r4(-3.5 + .5 * i), r4(LAKE[1] + 1.0 + 3.0 - .5 * i), 0] for dx in (-40.0, 0.0, 40.0) for i in range(7)]
A("sacred lake stairs", box(6.0, .6, .5, lake_steps), about="the stairs down into it from the north")


# ---------------------------------------------------------------- PYLONS
def pylon(name, cx, cz, yaw, T, W, gate_w, gate_h, ruin, about=None, crown=False, niches=0, sides=("north", "south"), jamb=1.6, lintel=True):
    """a PYLON centred on (cx, cz), its thickness T along the axis (local x, turned by `yaw` as a part's `at`: 0 the
    east-west axis, about -Q the north-south one), W wide across: two battered towers either side of the gate (the gap
    `gate_w` between them, a stone gateway of two jambs `jamb` wide and its lintel at gate_h); ruin (h_a, h_b) the two
    towers' heights as they stand; `crown` their torus and cavetto cornice where it is kept; `niches` flagpole niches a
    tower on its front (local -x) face"""
    c, s = math.cos(yaw), math.sin(yaw)
    W_ = lambda lx, lz: (cx + lx * c + lz * s, cz - lx * s + lz * c)
    tw = (W - gate_w) / 2
    for (side, j), h in zip(((sides[0], -1), (sides[1], 1)), ruin):
        o = h * .07                                         # (the batter: in 1 in 14 up each face)
        x, z = W_(0, j * (gate_w / 2 + tw / 2))
        d_ = math.sin(abs((yaw + Q / 2) % Q - Q / 2))     # (how far the pylon is turned off the grid)
        a_, b_ = T / 2 - d_ * tw / 2 - .02, tw / 2 - d_ * T / 2 - .02
        hx, hz = (a_, b_) if abs(math.cos(yaw)) > .7 else (b_, a_)
        HOLES.append((x - hx, z - hz, x + hx, z + hz))
        A(f"{name} {side} tower", {"type": "prism", "plan": {"rect": [r4(T - 2 * o), r4(tw - 2 * o)]}, "height": r4(h), "batter": {"out": r4(o)},
                                   "flatRoof": True, "at": [P_(x, 0, z, yaw)]}, about=about if j < 0 else None)
        if crown:
            a, b = (T - 2 * o) / 2, (tw - 2 * o) / 2
            loop = [[-a, b], [a, b], [a, -b], [-a, -b], [-a, b]]
            A(f"{name} {side} torus", {**cornice(loop, h=.7, out=.35, back=.4, profile="torus"), "at": [P_(x, h - 1.9, z, yaw)]})
            A(f"{name} {side} cornice", {**cornice(loop, h=1.9, out=1.3, back=.6), "at": [P_(x, h - 1.9 + .0, z, yaw)]},
              about="the cavetto (gorge) cornice over its torus roll" if j < 0 else None)
        if niches:
            ns = []
            for i in range(niches):
                lz = j * (gate_w / 2 + tw / 2) + (i - (niches - 1) / 2) * tw / (niches + 1) * 1.4
                nx, nz = W_(-T / 2 + .05, lz)
                ns.append(P_(nx, 0, nz, yaw))
            A(f"{name} {side} niches", {"type": "loft", "axis": "y", "sides": 4, "at": ns,
                                        "sections": [{"s": 0, "u": 0, "v": 0, "a": .25, "b": 1.1, "n": 30}, {"s": r4(h * .92), "u": r4(o * .92), "v": 0, "a": .25, "b": .9, "n": 30}]},
              about="the FLAGPOLE NICHES, slots for the cedar masts that flew the gods' pennants" if j < 0 else None)
    gt = T * .8
    A(f"{name} gate jambs", box(gt, jamb, gate_h, [P_(*(lambda p: (p[0], 0, p[1]))(W_(0, j * (gate_w / 2 - jamb / 2))), yaw) for j in (-1, 1)]),
      about=None)
    if lintel:
        lh = min(4.5, min(ruin) - gate_h)
        if lh > .5:
            x, z = W_(0, 0)
            A(f"{name} gate lintel", box(gt, gate_w, r4(lh), [P_(x, gate_h, z, yaw)]))


# the main axis, west to east (OSM: each pylon's towers; heights as they stand)
pylon("first pylon", -123.5, 0, 0, 15.0, 113.0, 11.0, 19.0, (21.7, 31.6),
      "the FIRST PYLON, 113 m wide and 15 m thick, the last built (30th dynasty) and never finished: undressed faces, no "
      "cornice, the north tower left at 21.7 m and the south at 31.6 m of a planned ~43", niches=4)
# the mud-brick construction ramp still against the back of the south tower: a wedge falling east into the court
A("first pylon ramp", {"type": "prism", "plan": {"rect": [18.0, 24.0]}, "height": 10.0, "slope": [-.9, 0],
                       "at": [P_(-107.0, 0, 23.0)]}, about="the MUD-BRICK RAMP the builders raised the blocks on, left behind the south tower")
pylon("second pylon", -30.0, 0, 0, 13.0, 100.0, 10.0, 21.0, (22.0, 26.0),
      "the SECOND PYLON (Horemheb, Ramesses I), its gate rebuilt by the Ptolemies, between the Great Court and the hall")
# the PINEDJEM COLOSSUS before the 2nd pylon's portal (north side): Ramesses II usurped by Pinedjem I, ~10.5 m, the arms
# crossed with crook and flail, the double crown, a small queen (Bentanta) standing at his feet; on the south side only
# the feet and lower legs of its pair are left
CXC, CZC = -39.4, -8.6
A("colossus pedestal", box(3.4, 3.4, 1.3, [P_(CXC, 0, CZC)]), about="the pedestal of the PINEDJEM COLOSSUS")
place(osiride(10.5), "colossus", [P_(CXC, 1.3, CZC, -Q)], A,
      about="the PINEDJEM COLOSSUS, ~10.5 m of granite: the king (Ramesses II, re-inscribed by Pinedjem I) with crook and flail and the double crown")
queen = osiride(2.4)
place({k: queen[k] for k in ("body", "head", "eyes")}, "colossus queen", [P_(CXC - 1.15, 1.3, CZC, -Q)], A,
      about="the small queen standing between his feet")
A("colossus fragments pedestal", box(3.4, 3.4, 1.3, [P_(CXC, 0, -CZC)]), about="its pair south of the portal: the pedestal and the stumps of the legs")
A("colossus fragments", box(1.5, 1.3, 2.6, [P_(CXC, 1.3, -CZC)]))
pylon("third pylon", 36.0, 0, 0, 10.0, 92.0, 7.5, 14.0, (17.0, 15.0), "the THIRD PYLON (Amenhotep III), the hall's east wall, ruined low")
pylon("fourth pylon", 60.5, 0, 0, 7.0, 78.0, 7.8, 10.0, (12.0, 9.0), "the FOURTH PYLON (Thutmose I), its towers broken")
pylon("fifth pylon", 83.5, 0, 0, 7.0, 77.0, 5.0, 5.0, (6.0, 4.5), "the FIFTH PYLON, a stump")
pylon("sixth pylon", 97.2, 0, 0, 4.6, 51.0, 9.0, 4.0, (4.0, 3.2), "the SIXTH PYLON (Thutmose III), knee-high", lintel=False)
# the north-south axis, from the cachette court toward Mut (simplified stubs, on OSM's towers)
NS = ("east", "west")
pylon("seventh pylon", 41.5, 109.5, -Q, 11.0, 63.0, 6.6, 9.0, (11.0, 12.0), "the SEVENTH PYLON (Thutmose III), first of the north-south axis", sides=NS)
pylon("eighth pylon", 44.5, 160.5, -Q + .05, 8.0, 48.0, 5.0, 10.0, (14.0, 13.0), "the EIGHTH PYLON (Hatshepsut)", sides=NS)
pylon("ninth pylon", 58.5, 241.5, -Q + .11, 11.0, 62.0, 6.4, 9.0, (10.0, 8.0), "the NINTH PYLON (Horemheb), taken down and being rebuilt", sides=NS)
pylon("tenth pylon", 72.5, 338.5, -Q + .095, 8.5, 68.0, 6.4, 11.0, (13.0, 12.0), "the TENTH PYLON (Horemheb), the gate toward the precinct of Mut", sides=NS)

# ---------------------------------------------------------------- THE GREAT HYPOSTYLE HALL
HX0, HX1, HZ = -23.5, 31.0, 51.5                # between the 2nd and 3rd pylons; its outer walls' outer faces at z +-51.5
X0 = 4.0                                        # (the column grid's middle along the axis)
NAVE_H, SIDE_H = 21.0, 14.8                     # the columns' heights to the abacus's top
WALL_T, WALL_H = 2.4, 17.6
A("hall pavement", box(HX1 - HX0, 2 * HZ, .2, [P_((HX0 + HX1) / 2, 0, 0)], walked=True), about="the GREAT HYPOSTYLE HALL of Seti I and Ramesses II, 103 by 52 m")


def column_kind(name, pts, R, H, open_, about, sides=12, cap_sides=None):
    """papyrus columns at (x, z): a disc base, the shaft swelling a little at its foot and narrowing to five bands under
    the capital, the capital (egypt.umbel: an open papyrus; egypt.bud: the closed bud), the square abacus"""
    at = [P_(x, 0, z) for x, z in pts]
    cap = H * (.2 if open_ else .16); ab = .9
    sh = H - cap - ab - .6
    A(f"{name} bases", {"type": "column", "radius": r4(R * 1.35), "height": .6, "sides": sides, "at": at})
    if open_:                                   # (the open-papyrus columns in two lofts: the paint survives high up, the foot is worn)
        A(f"{name} shafts", {"type": "loft", "axis": "y", "sides": sides, "at": [P_(p[0], .6, p[2]) for p in at],
                             "sections": [{"s": 0, "a": r4(R * .9), "b": r4(R * .9)}, {"s": r4(sh * .07), "a": r4(R * 1.04), "b": r4(R * 1.04)},
                                          {"s": r4(sh * .5), "a": r4(R), "b": r4(R)}, {"s": r4(sh * .55), "a": r4(R * .99), "b": r4(R * .99)}]},
          about=about)
        A(f"{name} upper shafts", {"type": "loft", "axis": "y", "sides": sides, "at": [P_(p[0], .6 + sh * .55, p[2]) for p in at],
                                   "sections": [{"s": 0, "a": r4(R * .99), "b": r4(R * .99)}, {"s": r4(sh * .45), "a": r4(R * .9), "b": r4(R * .9)}]})
    else:
        A(f"{name} shafts", {"type": "loft", "axis": "y", "sides": sides, "at": [P_(p[0], .6, p[2]) for p in at],
                             "sections": [{"s": 0, "a": r4(R * .9), "b": r4(R * .9)}, {"s": r4(sh * .07), "a": r4(R * 1.04), "b": r4(R * 1.04)},
                                          {"s": r4(sh * .5), "a": r4(R), "b": r4(R)}, {"s": r4(sh), "a": r4(R * .9), "b": r4(R * .9)}]},
          about=about)
    A(f"{name} bands", {"type": "column", "radius": r4(R * .93), "height": r4(sh * .07), "sides": sides, "at": [P_(p[0], .6 + sh * .86, p[2]) for p in at]})
    y0 = .6 + sh
    capd = umbel(R * .95, cap, flare=2.1, sides=cap_sides or sides, bell=True) if open_ else bud(R * .95, cap, swell=1.12, sides=sides)
    A(f"{name} capitals", {**capd, "smooth": 1, "at": [P_(p[0], y0, p[2]) for p in at]},
      about="the capitals: the open papyrus as a great convex bell, its rim twice the shaft's width, a lip turned out" if open_ else "the capitals: the closed papyrus bud")
    abw = R * 1.6 if not open_ else R * 1.4      # (the open bell's abacus small, nearly hidden in the bell's mouth)
    A(f"{name} abaci", box(abw, abw, ab, [P_(p[0], y0 + cap, p[2]) for p in at]))


NAVE_Z = 5.4
NXS = [X0 - 19.0 + 7.6 * i for i in range(6)]
column_kind("nave columns", [(x, j * NAVE_Z) for x in NXS for j in (-1, 1)], 1.8, NAVE_H, True,
            "the twelve NAVE COLUMNS, open papyrus, 21 m high and 3.6 m across, carved and painted", sides=20, cap_sides=24)
SIDE_Z = [12.4 + 5.6 * k for k in range(7)]
SXS = [X0 - 22.0 + 5.5 * i for i in range(9)]
side = []
for k, zz in enumerate(SIDE_Z):
    for i, x in enumerate(SXS):
        if k == 0 and i in (0, 8): continue     # (the rows by the nave are short at both ends: 122 in all)
        side += [(x, j * zz) for j in (-1, 1)]
column_kind("side columns", side, 1.4, SIDE_H, False, "the 122 SIDE COLUMNS, closed papyrus, ~15 m, in seven rows each side")
# the architraves along the rows (along x); the clerestory over the first side rows; the nave's roof
AL = SXS[-1] - SXS[0] + 3.0
A("nave architraves", box(NXS[-1] - NXS[0] + 4.0, 2.4, 2.4, [P_(X0, NAVE_H, j * NAVE_Z) for j in (-1, 1)]),
  about="the architraves along the column rows, carrying the roof slabs")
A("side architraves", box(AL, 2.0, 1.8, [P_(X0, SIDE_H, j * zz) for zz in SIDE_Z[1:] for j in (-1, 1)]))
CL = SIDE_Z[0]
CXS = SXS[1:-1]
A("clerestory architraves", box(CXS[-1] - CXS[0] + 3.0, 2.0, 1.8, [P_(X0, SIDE_H, j * CL) for j in (-1, 1)]))
CY0, CY1 = SIDE_H + 1.8, NAVE_H + 2.4           # the clerestory from the aisles' architraves to the nave's
A("clerestory pillars", box(1.5, 1.6, CY1 - CY0, [P_(x, CY0, j * CL) for x in CXS for j in (-1, 1)]),
  about="the CLERESTORY: the nave stands higher than the aisles, lit through windows between square pillars over the first side rows")
grille = []
for x0_, x1_ in zip(CXS, CXS[1:]):
    a_, b_ = x0_ + .75, x1_ - .75
    for f in (.2, .4, .6, .8):
        grille += [P_(a_ + (b_ - a_) * f, CY0, j * CL) for j in (-1, 1)]
A("clerestory grilles", box(.42, .6, CY1 - CY0 - 1.1, grille), about="the windows' GRILLES: upright stone slats, light falling between them in bars")
A("clerestory sills", box(CXS[-1] - CXS[0], 1.2, .5, [P_(X0, CY0, j * CL) for j in (-1, 1)]))
A("clerestory lintels", box(CXS[-1] - CXS[0] + 1.5, 1.8, 1.1, [P_(X0, CY1 - 1.1, j * CL) for j in (-1, 1)]))
# what is left of the roof: slabs over the nave at its east end and by the clerestory, a few over the aisles
A("nave roof", box(NXS[-1] + 2.0 - (NXS[-3] + 3.8), 2 * CL + 1.6, 1.1, [P_((NXS[-1] + 2.0 + NXS[-3] + 3.8) / 2, CY1, 0)]), about="what remains of the roof slabs: most fell long ago")
A("nave roof 2", box(7.6, 8.2, 1.1, [P_(NXS[1] + 3.8, CY1, j * 9.1) for j in (-1, 1)]))
# (the aisles' roofs survive as whole bays next to the clerestory: the first aisle each side from the 2nd to the 7th
#  column, the second aisle on the south over the middle bays -- slabs from architrave to architrave, edge to edge)
RZA, RZB, RZC = CL + .8, SIDE_Z[1] + 1.0, SIDE_Z[2] + 1.0      # (from the clerestory pillars' face to the architraves' backs)
A("aisle roofs", box(SXS[7] - SXS[1], RZB - RZA, .9, [P_((SXS[1] + SXS[7]) / 2, SIDE_H + 1.8, j * (RZA + RZB) / 2) for j in (-1, 1)]))
A("aisle roofs 2", box(SXS[6] - SXS[2], RZC - RZB, .9, [P_((SXS[2] + SXS[6]) / 2, SIDE_H + 1.8, (RZB + RZC) / 2)]))
# the outer walls north and south, carved outside with the wars of Seti I (north) and Ramesses II (south); a door in each
DX = X0 + 2.75; DW, DH = 4.2, 8.5
for j, nm in ((-1, "north"), (1, "south")):
    zc = j * (HZ - WALL_T / 2)
    A(f"hall {nm} wall", box(DX - DW / 2 - HX0 + 1.5, WALL_T, WALL_H, [P_((HX0 - 1.5 + DX - DW / 2) / 2, 0, zc)]),
      about="its outer walls, carved outside with the wars of Seti I (north) and Ramesses II (south)" if j < 0 else None)
    A(f"hall {nm} wall 2", box(HX1 + 1.5 - DX - DW / 2, WALL_T, WALL_H, [P_((HX1 + 1.5 + DX + DW / 2) / 2, 0, zc)]))
    A(f"hall {nm} door lintel", box(DW + .2, WALL_T, WALL_H - DH, [P_(DX, DH, zc)]))
    path = [[HX0, 0], [HX1, 0]] if j > 0 else [[HX1, 0], [HX0, 0]]
    A(f"hall {nm} torus", {**cornice(path, h=.5, out=.25, back=.3, profile="torus"), "at": [P_(0, WALL_H - .5, zc + j * WALL_T / 2)]})

# ---------------------------------------------------------------- THE GREAT COURT
CX0, CX1 = -116.0, -36.5                        # from the first pylon's back to the second's front
CZN, CZS = -54.0, 48.0                          # the side walls' inner faces (OSM)
A("court north wall", box(CX1 - CX0 + 3.0, 3.0, 10.2, [P_((CX0 + CX1) / 2, 0, CZN - 1.5)]), about="its side walls")
RX0, RX1 = -77.8, -51.0                         # Ramesses III's temple (OSM), breaking through the south wall
BUB = (-45.5, -41.0)                            # the BUBASTITE PORTAL (Shoshenq I), the south wall's gate by the 2nd pylon
for k, (a, b) in enumerate(((CX0 - 1.5, RX0), (RX1, BUB[0]), (BUB[1], CX1 + 1.5))):
    A(f"court south wall{'' if k == 0 else f' {k + 1}'}", box(b - a, 3.0, 10.2, [P_((a + b) / 2, 0, CZS + 1.5)]))
A("bubastite portal jambs", box(1.6, 4.0, 10.2, [P_(x, 0, CZS + 1.5) for x in (BUB[0] - .8, BUB[1] + .8)]),
  about="the BUBASTITE PORTAL, its walls carved with Shoshenq I's campaign in Palestine")
A("bubastite portal lintel", box(BUB[1] - BUB[0] + 3.2, 4.0, 2.2, [P_((BUB[0] + BUB[1]) / 2, 8.0, CZS + 1.5)]))
A("bubastite portal cornice", {**cornice([[-(BUB[1] - BUB[0]) / 2 - 1.6, 0], [(BUB[1] - BUB[0]) / 2 + 1.6, 0]], h=1.0, out=.6, back=.6),
                               "at": [P_((BUB[0] + BUB[1]) / 2, 10.2, CZS + 3.5)]})
# the colonnades: the north side's whole length, the south's either side of Ramesses III's temple (Bubastite)
nc = [(CX0 + 4.5 + 4.35 * i, CZN + 4.2) for i in range(18)]
sc = [(CX0 + 4.5 + 4.35 * i, CZS - 4.2) for i in range(8)] + [(RX1 + 3.5, CZS - 4.2), (RX1 + 7.85, CZS - 4.2)]
column_kind("court columns", nc + sc, 1.0, 9.0, False, "the COLONNADES down its sides, closed-papyrus columns (the south one Shoshenq's, the 'Bubastite')", sides=10)
A("court architraves", box(4.35 * 17 + 2.0, 1.6, 1.2, [P_(CX0 + 4.5 + 4.35 * 8.5, 9.0, CZN + 4.2)]))
A("court architraves 2", box(4.35 * 7 + 2.0, 1.6, 1.2, [P_(CX0 + 4.5 + 4.35 * 3.5, 9.0, CZS - 4.2)]))
A("court architraves 3", box(4.35 + 2.0, 1.6, 1.2, [P_(RX1 + 5.675, 9.0, CZS - 4.2)]))
# the colonnades' roofs, from the architraves to the walls
A("court porch roofs", box(4.35 * 17 + 2.0, 5.0, .7, [P_(CX0 + 4.5 + 4.35 * 8.5, 10.2, CZN + 1.7)]))
A("court porch roofs 2", box(4.35 * 7 + 2.0, 5.0, .7, [P_(CX0 + 4.5 + 4.35 * 3.5, 10.2, CZS - 1.7)]))
# Taharqa's kiosk: one column of ten standing, the stumps of the rest, the low screen walls' feet, the bark stand
TX, TZ = -77.3, 0.0
column_kind("taharqa column", [(TX + 13.0, -6.5)], 1.6, 21.0, True, sides=20, cap_sides=24, about= "TAHARQA'S COLUMN, the one of his kiosk's ten still standing, 21 m")
A("taharqa stumps", {"type": "column", "radius": 1.6, "height": 1.4, "sides": 14,
                     "at": [P_(TX + dx, 0, TZ + j * 6.5) for dx in (-13.0, -6.5, 0.0, 6.5, 13.0) for j in (-1, 1) if not (dx == 13.0 and j < 0)]})
A("taharqa screens", box(4.0, .8, 1.0, [P_(TX + dx, 0, TZ + j * 6.5) for dx in (-9.75, -3.25, 3.25, 9.75) for j in (-1, 1)]),
  about="the feet of the screen walls between its columns")
A("taharqa altar", box(3.0, 2.0, 1.4, [P_(TX, 0, TZ)]), about="the calcite bark stand in its middle")
# Seti II's triple shrine (north-west, facing the court): three chapels side by side, their doors to the south
SX, SZ = -107.5, -28.5
A("seti ii shrine", box(20.4, 15.0, 7.0, [P_(SX, 0, SZ)]), about="SETI II'S TRIPLE SHRINE, the way stations of the barques of Amun, Mut and Khonsu")
A("seti ii doors", box(2.2, .25, 4.2, [P_(SX + d, 0, SZ + 7.55) for d in (-6.5, 0, 6.5)]))
A("seti ii door frames", box(3.6, .5, 5.2, [P_(SX + d, 0, SZ + 7.5) for d in (-6.5, 0, 6.5)]))
A("seti ii torus", {**cornice([[-10.2, 0], [10.2, 0]], h=.4, out=.2, back=.3, profile="torus"), "at": [P_(SX, 6.0, SZ + 7.5)]})
A("seti ii cornice", {**cornice([[-10.2, 0], [10.2, 0]], h=1.0, out=.7, back=.6), "at": [P_(SX, 6.4, SZ + 7.5)]})

# ---------------------------------------------------------------- RAMESSES III'S TEMPLE (OSM: x -77.8..-51, z 33..94)
RXC = (RX0 + RX1) / 2; RW = RX1 - RX0             # 26.8 wide
RZ0 = 33.5                                       # the pylon's front, in the court
pylon("ramesses iii pylon", RXC, RZ0 + 2.6, Q, 5.2, RW, 4.4, 7.4, (12.5, 12.5),
      "RAMESSES III'S TEMPLE, a whole temple of its own set across the court's south side: its pylon faces north into the court",
      crown=True, sides=("west", "east"), jamb=.7)
RC0, RC1 = RZ0 + 5.2, 59.0                       # its court
RB0, RB1 = 62.0, 94.0                            # its closed halls behind
RT = 1.8; RH = 9.0
for j in (-1, 1):
    A(f"ramesses iii court wall {'west' if j < 0 else 'east'}", box(RT, RB0 - RC0, RH, [P_(RXC + j * (RW / 2 - RT / 2), 0, (RC0 + RB0) / 2)]),
      about="the court's side walls" if j < 0 else None)
A("ramesses iii court floor", box(RW - 2 * RT, RC1 - RC0, .1, [P_(RXC, 0, (RC0 + RC1) / 2)], walked=True))
# the Osiride pillars down both sides of its court, the king as Osiris against each, facing across; the roofs of the porches
OZ = [RC0 + 1.8 + 2.55 * i for i in range(8)]
OXJ = RW / 2 - RT - 3.4
A("ramesses iii pillars", box(1.3, 1.3, 7.0, [P_(RXC + j * OXJ, 0, z) for z in OZ for j in (-1, 1)]),
  about="the square pillars of the court's porches")
osi = osiride(5.6)
place(osi, "ramesses iii osiride", [P_(RXC + j * (OXJ - 1.0), .0, z, -j * Q) for z in OZ for j in (-1, 1)], A,
      about="the OSIRIDE FIGURES: the king wrapped as Osiris, arms crossed with crook and flail, the double crown, against each pillar")
A("ramesses iii architraves", box(1.5, OZ[-1] - OZ[0] + 2.0, 1.0, [P_(RXC + j * OXJ, 7.0, (OZ[0] + OZ[-1]) / 2) for j in (-1, 1)]))
A("ramesses iii porch roofs", box(3.4 + .75 + .3, OZ[-1] - OZ[0] + 2.0, .6, [P_(RXC + j * (OXJ + 2.0), 8.0, (OZ[0] + OZ[-1]) / 2) for j in (-1, 1)]))
# the portico on its terrace at the court's back: four more Osirides, the steps up, the closed hypostyle and chapels behind
A("ramesses iii terrace", box(RW - 2 * RT, 3.0, .9, [P_(RXC, 0, RC1 + 1.5)], walked=True))
A("ramesses iii terrace steps", box(5.0, .7, .45, [P_(RXC, 0, RC1 - .35)], walked=True))
place(osi, "ramesses iii portico osiride", [P_(RXC + d, .9, RC1 + .8, PI) for d in (-7.5, -2.5, 2.5, 7.5)], A)
A("ramesses iii portico pillars", box(1.3, 1.3, 6.1, [P_(RXC + d, .9, RC1 + 1.75) for d in (-7.5, -2.5, 2.5, 7.5)]))
A("ramesses iii portico roof", box(RW - 2 * RT, 3.4, 1.0, [P_(RXC, 7.0, RC1 + 1.5)]))
A("ramesses iii temple", box(RW, RB1 - RB0, 8.0, [P_(RXC, 0, (RB0 + RB1) / 2)]), about="its hypostyle hall and the three chapels of Amun, Mut and Khonsu, roofed")
A("ramesses iii door", box(2.4, .25, 4.6, [P_(RXC, .9, RB0 - .1)]))
A("ramesses iii cornice", {**cornice([[-RW / 2, 0], [RW / 2, 0]], h=1.0, out=.6, back=.6), "at": [P_(RXC, 8.0, RB0 - .02, PI)]})
A("ramesses iii back cornice", {**cornice([[-RW / 2, 0], [RW / 2, 0]], h=1.0, out=.6, back=.6), "at": [P_(RXC, 8.0, RB1)]})

# ---------------------------------------------------------------- THE RAMS (criosphinxes), THE QUAY
RAM_L = 4.2; RAMK = RAM_L / 3.0
rams = []
for i in range(20):                             # the avenue from the quay: 20 a side (OSM's two groups each row)
    x = -201.0 + 2.55 * i + (3.0 if i >= 6 else 0.0)
    rams += [(x, -8.4, 0.0), (x, 8.4, PI)]      # (facing each other across the way)
for i in range(10): rams.append((-93.0 + 2.55 * i, -40.4, 0.0))     # in the court (OSM): moved to its sides by Ramesses III's temple
for i in range(13): rams.append((-111.0 + 2.55 * i, 39.4, PI))
A("ram pedestals", box(2.2, RAM_L + .5, 1.2, [P_(x, 0, z) for x, z, y in rams]), about="the AVENUE OF RAMS: CRIOSPHINXES, Amun's ram-headed lions, on their pedestals")
place(sphinx_lofts(RAM_L, ram=True), "ram", [P_(x, 1.2, z, y) for x, z, y in rams], A,
      about="the ram-headed lions couchant, the wig on the breast, the horns curled flat, the king standing between the paws")
A("dromos", box(-131.0 + 203.0, 12.0, .12, [P_((-131.0 - 203.0) / 2, 0, 0)], walked=True), about="the processional way from the quay")
# the quay's T-shaped TRIBUNE (OSM): its head over the harbour, the stem to the dromos, a little higher than the ground
A("quay tribune", box(13.5, 15.4, 3.8, [P_(-210.75, -3.0, 0)], walked=True), about="the QUAY TRIBUNE, where the god's barque landed from the canal")
A("quay tribune stem", box(15.0, 9.4, 1.8, [P_(-196.5, -1.0, 0)], walked=True))
A("quay tribune steps", box(1.0, 9.4, 1.4, [P_(-188.5, -1.0, 0)], walked=True))
boxes(A, "quay stairs", [(-218.0 - .5 * (i + 1), -4.0, -218.0 - .5 * i, 4.0, -3.0, .8 - .42 * (i + 1)) for i in range(8)],
      about="the stairs down to the water, now to the dry harbour", walked=True)
A("harbour quay wall", box(1.0, 32.3, 3.0, [P_(-217.0, -3.0, j * 23.85) for j in (-1, 1)]), about="the harbour's east bank either side of the tribune")
A("quay obelisk", {"type": "column", "radius": .75, "height": 6.0, "sides": 4, "taper": .65, "at": [P_(-212.0, .8, -5.5, PI / 4)]},
  about="the small obelisk of Seti II on the quay, one of its pair")
A("quay obelisk stump", box(1.2, 1.2, .8, [P_(-212.0, .8, 5.5)]))

# ---------------------------------------------------------------- THE OBELISKS, THE WADJET HALL, THE BARK SHRINE
def obelisk(name, x, z, H, foot, about):
    A(f"{name} base", box(foot * 1.7, foot * 1.7, 1.2, [P_(x, 0, z)]))
    py = H * .06
    A(f"{name} shaft", {"type": "column", "radius": r4(foot / 2 * math.sqrt(2)), "height": r4(H - py), "sides": 4, "taper": .66,
                        "at": [P_(x, 1.2, z, PI / 4)]}, about=about)
    A(f"{name} pyramidion", {"type": "column", "radius": r4(foot / 2 * math.sqrt(2) * .66), "height": r4(py), "sides": 4, "taper": .02,
                             "at": [P_(x, 1.2 + H - py, z, PI / 4)]})


obelisk("thutmose obelisk", 49.0, 7.0, 19.5, 1.8, "THUTMOSE I'S OBELISK, 19.5 m of red Aswan granite, the southern of his pair, standing")
A("thutmose obelisk stump", box(2.6, 2.6, 1.6, [P_(49.0, 0, -7.0)]), about="the base of its fallen twin")
obelisk("hatshepsut obelisk", 72.0, -6.5, 29.6, 2.45, "HATSHEPSUT'S OBELISK, 29.6 m, the tallest standing in Egypt, the northern of her pair")
A("hatshepsut obelisk stump", box(3.0, 3.0, 2.2, [P_(72.0, 0, 6.5)]), about="the stump of its fallen twin")
# its top lies by the sacred lake, the pyramidion and some 9 m of the shaft, on its side
A("fallen obelisk", {"type": "loft", "axis": "x", "sides": 8, "at": [P_(125.0, 0, 66.0, .25)],
                     "sections": [{"s": 0, "v": .9, "a": .9, "b": .9, "n": 12}, {"s": 8.2, "v": .9, "a": .78, "b": .78, "n": 12},
                                  {"s": 9.8, "v": .9, "a": .05, "b": .05, "n": 12}]},
  about="the TOP OF HATSHEPSUT'S FALLEN OBELISK, lying by the sacred lake")
A("wadjet hall floor", box(16.0, 64.0, .25, [P_(72.0, 0, 0)], walked=True), about="the WADJET HALL of Thutmose I between the 4th and 5th pylons, its columns gone")
for j, nm in ((-1, "north"), (1, "south")):
    A(f"wadjet {nm} wall", box(16.0, 2.0, 6.0, [P_(72.0, 0, j * 33.0)]), about="its side walls, broken down" if j < 0 else None)
WOZ = [j * (7.0 + 3.8 * i) for i in range(6) for j in (-1, 1)]
place(osiride(5.4), "wadjet osiride", [P_(64.9, .25, z, Q) for z in WOZ], A,
      about="the OSIRIDE STATUES of Thutmose I along the back of the 4th pylon (estimated places)")
# the heraldic pillars of Thutmose III (lotus of the south, papyrus of the north) and Philip Arrhidaeus's bark shrine
A("heraldic pillars", box(1.4, 1.4, 6.8, [P_(102.0, 0, j * 3.4) for j in (-1, 1)]),
  about="THUTMOSE III'S HERALDIC PILLARS of red granite, carved with the lotus of Upper Egypt (south) and the papyrus of Lower Egypt (north)")
A("bark shrine", box(16.5, 6.6, 6.2, [P_(113.3, 0, 0)]), about="the GRANITE BARK SHRINE of Philip Arrhidaeus, where the god's boat rested, its stars painted on the ceiling")
A("bark shrine doors", box(.25, 2.0, 3.6, [P_(105.0, 0, 0), P_(121.6, 0, 0)]))
A("bark shrine cornice", {**cornice([[-8.25, 3.3], [8.25, 3.3], [8.25, -3.3], [-8.25, -3.3], [-8.25, 3.3]], h=.7, out=.45, back=.4), "at": [P_(113.3, 6.2, 0)]})
# the Middle Kingdom court: open ground over the oldest temple's foundations, its sills and a few blocks
A("middle kingdom court", box(42.0, 42.0, .3, [P_(151.0, 0, 0)], walked=True), about="the MIDDLE KINGDOM COURT: the bare floor where Senusret I's temple stood, its sandstone sills")
A("middle kingdom sills", box(1.2, 30.0, .4, [P_(x, .3, 0) for x in (136.0, 144.0, 158.0, 166.0)]))
A("middle kingdom blocks", box(2.2, 1.6, 1.1, [P_(140.0, .3, -14.0), P_(162.0, .3, 13.0), P_(150.0, .3, -16.0), P_(133.0, .3, 9.0)]))

# ---------------------------------------------------------------- THE AKH-MENU, THUTMOSE III'S FESTIVAL HALL (OSM: x 182..222)
AX0, AX1, AZ0, AZ1 = 183.0, 201.0, -25.0, 21.0   # the hall's outer walls: 44 by 16 m inside
AT = 1.0; AH_P, AH_C = 5.4, 7.2                  # the walls; the pillars' and the tent poles' heights
AXC = (AX0 + AX1) / 2; AZC = (AZ0 + AZ1) / 2
A("akh-menu floor", box(AX1 - AX0, AZ1 - AZ0, .2, [P_(AXC, 0, AZC)], walked=True), about="THE AKH-MENU, Thutmose III's FESTIVAL HALL, set across the axis, 44 by 16 m")
A("akh-menu west wall", box(AT, AZ1 - AZ0, AH_P + .8, [P_(AX0 + AT / 2, 0, AZC)]), about="its walls, standing to the aisles' roof")
A("akh-menu east wall", box(AT, AZ1 - AZ0, AH_P + .8, [P_(AX1 - AT / 2, 0, AZC)]))
A("akh-menu north wall", box(AX1 - AX0 - 2 * AT, AT, AH_P + .8, [P_(AXC, 0, AZ0 + AT / 2)]))
DOOR = 3.0                                       # its door at the south-west corner, as built
A("akh-menu south wall", box(AX1 - AX0 - 2 * AT - DOOR - 1.0, AT, AH_P + .8, [P_(AXC + (DOOR + 1.0) / 2, 0, AZ1 - AT / 2)]))
A("akh-menu south wall 2", box(1.0, AT, AH_P + .8, [P_(AX0 + AT + .5, 0, AZ1 - AT / 2)]))
A("akh-menu door lintel", box(DOOR, AT, AH_P + .8 - 3.6, [P_(AX0 + AT + 1.0 + DOOR / 2, 3.6, AZ1 - AT / 2)]))
# the 20 tent-pole columns in two rows down the middle, widening upward to the inverted bell of the capital
PZS = [AZ0 + AT + 1.6 + 3.7 * i for i in range(12)]   # (the pillars' places along the hall: 12 a long side)
TZS = PZS[1:-1]
TXJ = 2.9; PXJ = 6.0
tp_at = [P_(AXC + j * TXJ, 0, z) for z in TZS for j in (-1, 1)]
A("tent-pole bases", {"type": "column", "radius": .62, "height": .3, "sides": 10, "at": tp_at})
A("tent-pole columns", {"type": "loft", "axis": "y", "sides": 12, "at": [P_(p[0], .3, p[2]) for p in tp_at],
                        "sections": [{"s": 0, "a": .37, "b": .37}, {"s": 2.5, "a": .44, "b": .44}, {"s": 5.0, "a": .5, "b": .5}]},
  about="the TENT-POLE COLUMNS, their shafts WIDENING UPWARD like the poles of a festival tent cut in stone")
A("tent-pole capitals", {"type": "loft", "axis": "y", "sides": 12, "at": [P_(p[0], 5.3, p[2]) for p in tp_at],
                         "sections": [{"s": 0, "a": .5, "b": .5}, {"s": .1, "a": .76, "b": .76}, {"s": .35, "a": .74, "b": .74},
                                      {"s": .7, "a": .62, "b": .62}, {"s": 1.0, "a": .47, "b": .47}, {"s": 1.25, "a": .41, "b": .41}]},
  about="their capitals: a bell turned mouth down")
A("tent-pole bands red", {"type": "column", "radius": .52, "height": .16, "sides": 8, "at": [P_(p[0], .3 + y, p[2]) for p in tp_at for y in (4.2, 4.74)]},
  about="the painted bands under the capital, red and blue")
A("tent-pole bands blue", {"type": "column", "radius": .52, "height": .16, "sides": 8, "at": [P_(p[0], .3 + 4.47, p[2]) for p in tp_at]})
A("tent-pole abaci", box(1.3, 1.3, AH_C - 6.55, [P_(p[0], 6.55, p[2]) for p in tp_at]))
# the 32 square pillars round them (the aisles: two rows of 12 along the long walls, four more at each end)
pil = [P_(AXC + j * PXJ, 0, z) for z in PZS for j in (-1, 1)] + [P_(AXC + dx, 0, z) for z in (PZS[0], PZS[-1]) for dx in (-3.4, -1.1, 1.1, 3.4)]
A("akh-menu pillars", box(.95, .95, AH_P, pil), about="the square pillars of the aisles")
A("akh-menu pillar architraves", box(.95, AZ1 - AZ0 - 2 * AT, .8, [P_(AXC + j * PXJ, AH_P, AZC) for j in (-1, 1)]))
A("akh-menu architraves", box(1.2, TZS[-1] - TZS[0] + 1.3, 1.0, [P_(AXC + j * TXJ, AH_C, AZC) for j in (-1, 1)]),
  about="the architraves along the tent poles, standing; the nave's roof partly kept")
A("akh-menu aisle roofs", box(AX1 - AT - (AXC + PXJ) + .45, AZ1 - AZ0 - 2 * AT, .6, [P_(AXC + j * (PXJ + (AX1 - AT - AXC - PXJ) / 2 - .2), AH_P + .8, AZC) for j in (-1, 1)]))
A("akh-menu clerestory", box(.8, AZ1 - AZ0 - 2 * AT, AH_C + 1.0 - AH_P - .8, [P_(AXC + j * PXJ, AH_P + .8, AZC) for j in (-1, 1)]))
A("akh-menu nave roof", box(2 * PXJ + .8, 17.6, .7, [P_(AXC, AH_C + 1.0, AZ0 + AT + 8.8)]))
# its back rooms (the sanctuaries, the Botanical Garden, the Sokarian chambers): walls broken low
A("akh-menu rooms", box(20.0, 1.0, 3.0, [P_(211.5, 0, z) for z in (-40.0, -26.0, -8.0, 9.0, 24.0, 37.0)]), about="the rooms behind: the 'Botanical Garden' of Thutmose III's foreign plants, the sanctuaries, their walls broken low")
boxes(A, "akh-menu rooms 2", [(201.5, z0, 202.5, z1, 0, 3.0) for z0, z1 in ((-40.0, -34.0), (-32.0, 29.5), (31.5, 37.0))])
A("akh-menu rooms 3", box(1.0, 14.0, 3.0, [P_(212.0, 0, -33.0), P_(212.0, 0, 30.5)]))
A("botanical garden columns", {"type": "column", "radius": .45, "height": 4.0, "sides": 8, "at": [P_(x, 0, z) for x in (205.5, 208.5) for z in (-21.0, -13.0)]})

# ---------------------------------------------------------------- THUTMOSE III'S ENCLOSURE, THE EDIFICE OF TAHARQA, THE SCARAB
walls("enclosure north wall", [(81.0, -51.5), (226.0, -51.5)], 2.6, 5.5, about="THUTMOSE III'S ENCLOSURE WALL round the inner temple, broken down")
walls("enclosure south wall", [(51.0, 44.0), (226.0, 44.0)], 2.6, 5.5, gaps=[(0, .28, .31)])
walls("enclosure east wall", [(226.0, -52.8), (226.0, 45.3)], 2.6, 5.5, gaps=[(0, .36, .48)])
A("taharqa edifice", box(28.0, 18.0, 2.4, [P_(104.0, 0, 58.0)]), about="the EDIFICE OF TAHARQA by the lake, its crypts roofed over, the rest broken low")
A("taharqa edifice steps", box(28.0, 1.2, .9, [P_(104.0, 0, 67.6)]))
# Amenhotep III's granite scarab on its pedestal at the lake's north-west corner (walk round it seven times for luck)
SCX, SCZ = 99.0, 72.0
A("scarab pedestal", {"type": "column", "radius": 1.25, "height": 1.8, "sides": 12, "at": [P_(SCX, 0, SCZ)]}, about="AMENHOTEP III'S SCARAB, the god Khepri, on its pedestal")
A("scarab plinth", box(1.9, 2.5, .25, [P_(SCX, 1.8, SCZ)]))
A("scarab wings", {"type": "loft", "axis": "z", "sides": 10, "smooth": 1, "at": [P_(SCX, 2.05, SCZ, PI)],
                   "sections": [{"s": -.95, "v": .0, "a": .25, "b": .1}, {"s": -.75, "v": .1, "a": .7, "b": .32}, {"s": -.2, "v": .12, "a": .82, "b": .5},
                                {"s": .25, "v": .1, "a": .78, "b": .42}, {"s": .32, "v": .05, "a": .6, "b": .2}]},
  about="its back: the wing cases (elytra), domed")
A("scarab thorax", {"type": "loft", "axis": "z", "sides": 10, "smooth": 1, "at": [P_(SCX, 2.05, SCZ, PI)],
                    "sections": [{"s": .3, "v": .05, "a": .55, "b": .2}, {"s": .4, "v": .1, "a": .66, "b": .33}, {"s": .65, "v": .08, "a": .55, "b": .26},
                                 {"s": .78, "v": .02, "a": .3, "b": .1}]})
A("scarab head", {"type": "loft", "axis": "z", "sides": 8, "at": [P_(SCX, 2.05, SCZ, PI)],
                  "sections": [{"s": .74, "v": .02, "a": .36, "b": .08}, {"s": .9, "v": .02, "a": .4, "b": .06}, {"s": 1.0, "v": .01, "a": .22, "b": .03}]})

# ---------------------------------------------------------------- THE NORTH-SOUTH AXIS: THE CACHETTE COURT, THE COURTS OF THE 7TH-10TH PYLONS
walls("cachette court west wall", [(19.5, 51.5), (19.5, 104.0)], 4.0, 6.0, about="the CACHETTE COURT, where 1903-05 Legrain lifted some 800 statues buried by the priests")
walls("cachette court east wall", [(62.3, 54.5), (63.2, 104.0)], 3.6, 6.0)
walls("southern courts east wall", [(64.9, 115.0), (66.3, 156.5)], 3.0, 4.5, about="the walls of the courts between the southern pylons, broken down")
walls("southern courts west wall", [(14.3, 115.0), (11.0, 156.0), (13.2, 201.0), (16.3, 255.0), (19.1, 300.0), (21.0, 334.0)], 3.0, 4.5)

boxes(A, "court pavement", [(a, b, c, d, 0, .15) for a, b, c, d in tiles(CX0, CZN, CX1, CZS, [h for h in HOLES if h[0] > CX0 and h[2] < CX1])],
      about="the GREAT COURT, 80 by 100 m, the largest in Egypt", walked=True)
boxes(A, "ground", [(a, b, c, d, -.5, 0) for a, b, c, d in tiles(*G0, [LAKE, BASIN] + HOLES)], about="the ground of the precinct, packed earth and sand", walked=True)
D.first([n for n in D.build if n == "ground" or n.startswith("ground ")] + ["harbour floor", "sacred lake floor"])
ABOUT = ("KARNAK, the precinct of Amun-Re at Thebes as it stands today (main axis from the old harbour, west, into the "
         "temple; +x along it, east-south-east), on OpenStreetMap's plan ((c) OpenStreetMap contributors, ODbL): the dry "
         "harbour and the QUAY TRIBUNE (Seti II's small obelisk), the AVENUE OF RAMS (criosphinxes, 20 a side), the "
         "unfinished FIRST PYLON (113 m wide, 15 m thick; its towers left at 21.7 and 31.6 m of a planned ~43, flagpole "
         "niches, the mud-brick ramp still behind the south tower), the GREAT COURT (Taharqa's one standing column of ten, "
         "Seti II's triple shrine, the colonnades, the rams moved to its sides, the Bubastite portal; RAMESSES III'S TEMPLE "
         "with its pylon, a court of Osiride pillars and the closed halls behind, breaking through the south wall), the "
         "SECOND PYLON, the GREAT HYPOSTYLE HALL (134 papyrus columns in 16 rows: the twelve open-papyrus nave columns 21 m "
         "high, 122 closed-bud columns ~15 m, the clerestory of square pillars and stone grilles, the architraves, what is "
         "left of the roof, doors north and south), the THIRD and FOURTH PYLONS, Thutmose I's obelisk, the WADJET HALL "
         "with Hatshepsut's obelisk (29.6 m) and Osiride statues, the fifth and sixth pylons, the heraldic pillars, the "
         "granite bark shrine, the MIDDLE KINGDOM COURT, the AKH-MENU (Thutmose III's festival hall: 20 tent-pole columns "
         "and 32 pillars, its door at the south-west corner), Thutmose III's enclosure walls, the SACRED LAKE with "
         "Amenhotep III's granite SCARAB and the top of Hatshepsut's fallen obelisk, and the north-south axis: the "
         "cachette court and the 7th to 10th pylons as stubs. Walkable along the axis from the quay through every gate, "
         "the court, the hall's aisles, into Ramesses III's court and the Akh-menu, and round the lake. "
         "(code/tools/archgen/karnak.py)")
D.write(f"assets/architecture/{NAME}.json", name="Karnak: the Temple of Amun-Re", about=ABOUT, params={"detail": 4}, era="1500 BC - today", region="Egypt")

GRANITE = [n for n in D.build if ("obelisk" in n and "base" not in n) or n.startswith(("bark shrine", "heraldic"))]
SHAFTS = [n for n in D.build if n.endswith((" upper shafts", " capitals")) and n.startswith(("nave", "taharqa"))] + ["nave architraves", "tent-pole capitals"]
CARVED = [n for n in D.build if n.endswith((" shafts", " capitals")) and n not in SHAFTS] + ["tent-pole columns"]
rules = [
    {"parts": [n for n in D.build if n == "ground" or n.startswith("ground ")] + ["harbour floor"], "surface": "floor", "pattern": "stone/sand", "palette": "djoser-sand", "_about": "the packed earth and sand"},
    {"parts": ["sacred lake water"], "color": "#4a6e62", "accent": "#3f5f55", "pat": "plaster", "_about": "the green water"},
    {"parts": ["first pylon ramp"], "pattern": "stone/brick", "palette": "mudbrick", "moss": False, "_about": "the mud-brick ramp"},
    {"parts": ["hatshepsut obelisk pyramidion"], "pattern": "roofs/gold leaf", "palette": "gold", "_about": "Hatshepsut's pyramidion, gilded again here as it was"},
    {"parts": [n for n in D.build if n.startswith("colossus") and "pedestal" not in n and not n.endswith(" eyes")],
     "pattern": "stone/granite", "palette": "granite-rose", "moss": False, "_about": "the colossus's pink granite"},
    {"parts": GRANITE, "pattern": "stone/granite", "palette": "granite-red", "moss": False, "_about": "red Aswan granite"},
    {"parts": ["scarab wings", "scarab thorax", "scarab head", "scarab plinth"], "pattern": "stone/granite", "palette": "granite", "moss": False, "_about": "the scarab's grey granite"},
    {"parts": [n for n in D.build if n.startswith("ram horn")], "color": "#b39a76", "accent": "#a48b68", "pat": "plaster", "_about": "the horns' coils, weathered darker"},
    {"parts": ["seti ii doors", "ramesses iii door", "bark shrine doors"] + [n for n in D.build if n.endswith(" niches")], "color": "#7e6a4e", "accent": "#6f5d44", "pat": "plaster", "_about": "doorways and niches in shadow"},
    {"parts": [n for n in D.build if n.endswith(" eyes")], "color": "#2c2622", "accent": "#221d1a", "pat": "plaster", "_about": "the figures' painted eyes"},
    {"parts": ["tent-pole bands red"], "color": "#9b3a28", "accent": "#86321f", "pat": "plaster", "_about": "red ochre"},
    {"parts": ["tent-pole bands blue"], "color": "#3d5f8a", "accent": "#33527a", "pat": "plaster", "_about": "the blue of the bands and bells, faded"},
    {"parts": SHAFTS, "pattern": "hieroglyphs/painted columns", "palette": "sandstone", "moss": False, "_about": "the great columns, their paint best kept"},
    {"parts": CARVED, "pattern": "hieroglyphs/sunk relief", "palette": "sandstone", "moss": False, "_about": "the lesser columns carved with the king's names and offerings, the paint mostly gone"},
    {"parts": [n for n in D.build if n.startswith(("hall north wall", "hall south wall", "court north wall", "court south wall", "bubastite", "ramesses iii court wall", "ramesses iii temple", "seti ii shrine", "akh-menu west", "akh-menu east", "akh-menu north", "akh-menu south"))]
              + [n for n in D.build if n.endswith(" tower") and "first" not in n],
     "side": "out", "pattern": "hieroglyphs/sunk relief", "palette": "sandstone", "moss": False, "_about": "the walls and pylons carved in sunk relief"},
    {"surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone"},
    {"pattern": "stone/ashlar", "palette": "sandstone", "moss": False, "_about": "Nubian sandstone"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Karnak", "building": f"architecture/{NAME}",
           "_about": "Karnak (code/tools/archgen/karnak.py): the sandstone of the pylons, halls and columns (carved in sunk relief, the great columns painted), red granite obelisks, bark shrine, heraldic pillars and scarab, the mud-brick ramp, the green water of the Sacred Lake.",
           "stone": {"color": "#d2b48a", "accent": "#bf9f74", "pat": "ashlar"}, "rules": rules})
print(NAME, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
