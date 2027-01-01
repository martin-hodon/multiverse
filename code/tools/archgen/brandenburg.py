# THE BRANDENBURG GATE (Brandenburger Tor), Berlin -- Carl Gotthard Langhans, 1788-91, after the Propylaea of Athens; the
# QUADRIGA by Johann Gottfried Schadow (1793, hammered copper; recast 1958); the SAULENHALLEN joining it to the gatehouses
# by Heinrich Strack (1868, when the excise wall came down); the gatehouses rebuilt after 1945 with colonnades.
# PLAN AND SITE: OpenStreetMap (code/tools/archgen/osm/brandenburg-gate.json, (c) OpenStreetMap contributors, ODbL 1.0): the
# gate (way 518071791: 33.7 x 12.9 m over its cornice), the two Saulenhallen (ways 206159289, 518071779: 15.9 x 11 m), the
# north and south Torhaus (ways 518071762, 375247938: 11.3 x 17.7 m, standing east into the Pariser Platz, an Ehrenhof
# between them) -- 65.4 m from end to end. The gate's line runs 6.56 degrees east of north; here +x is NORTH along it,
# +z EAST through it (to the Pariser Platz and Unter den Linden), y up: the frame turned so, and not mirrored.
# SOURCED (de.wikipedia, Brandenburger Tor): 26 m to the quadriga's top, 20.3 m the building, 11 m deep, 62.5-65.5 m
# wide with the side buildings; two rows of six fluted Doric columns WITH BASES, 13.5 m high, 1.73 m across at the
# foot, on plinths of Lusatian granite; the walls between the column pairs (the columns alone could not carry the
# load); five passages, the middle one 18 feet (5.65 m), the others 12 ft 1 in (3.80 m); a triglyph and metope frieze on
# both faces, 16 metopes each (32, about a square metre each: Lapiths and Centaurs after the Parthenon, Schadow's models
# on the west, Eckstein's on the east), then the geison; an ATTIC instead of a pediment, flat steps up to its middle
# standing for the gable; the attic relief (the Triumph of Peace: Herakles, Nike, Eirene, Euporia) only on the side
# toward the city (the east), the west one never carved (left blank); twenty reliefs in the passages, two on each wall
# face (the life of Herakles); the quadriga's horses 12 feet (3.77 m) high, Victoria's standard (Schinkel, 1814: oak
# wreath, Iron Cross, eagle); the north Torhaus the excise office, the south one the guard.
# DERIVED: the walls 1.83 m thick, so that the triglyphs fall evenly -- four bays (1.87 m) over the middle passage and
# three over each other (1.877 m): the column axes at 3.74, 9.37 and 15.0 m from the middle; the 11 m depth the columns'
# outer faces, the cornice standing 0.95 m out (OSM's 12.9 m).
# ESTIMATED: the entablature (architrave 1.35, frieze 1.15, cornice 0.8 m) and the attic (2.05 m and its cornice, three
# steps of 0.2 m, the quadriga's plinth), so the building is 20.5 m; the passage reliefs' size and height; the Torhaus
# and Saulenhalle order (columns 6 m, 0.76 m thick, entablature 1.6 m) and their doors and windows; the team's spacing.
# NOT BUILT: the Soldatenkammer inside the entablature and attic (the gate is solid here), the guardrooms' furniture,
# the Torhaus's columns on the outer side (it stands 1.4 m from the next house), the rest of the Pariser Platz.
# Frame: x along the gate (north +x), z through it (+z east), y up; origin the gate's middle on the ground.
#     python3 code/tools/archgen/brandenburg.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, at, op, FLAT, write_json, index_add
from doric import doric_entablature, triglyph_axes
from quadriga import quadriga

D = Doc()
A = D.add
box = lambda w, l, h, places, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": places, **kw}
def bx(x0, z0, x1, z1, y, h, **kw):
    """a box over the rectangle (x0, z0)-(x1, z1), its foot at y"""
    return box(abs(x1 - x0), abs(z1 - z0), h, [at((x0 + x1) / 2, y, (z0 + z1) / 2)], **kw)


# ---------------------------------------------------------------- THE GROUND
G = .1
A("roadway", bx(-36, -18, 36, 6.43, 0, G, walked=True), about="the roads through the gate and the square before it on the west (granite setts)")
A("pariser platz", bx(-36, 6.43, 36, 40, 0, G, walked=True), about="the PARISER PLATZ on the east, paved in granite slabs")

# ---------------------------------------------------------------- THE GATE
T = 1.83                                       # the walls between the passages
MID, SIDE = 5.65, 3.80
XS = [r4(MID / 2 + T / 2), r4(MID / 2 + T + SIDE + T / 2), r4(MID / 2 + 2 * (T + SIDE) + T / 2)]   # 3.74, 9.37, 15.0
CR, CH = .865, 13.5
ZC = 5.5 - CR                                  # the column rows: their outer faces 11 m apart
SH = .35                                       # the granite socle under the walls and columns
YB = G + SH
YE = YB + CH                                   # 13.95: the architrave's foot
A("socles", box(T + .3, 2 * ZC + 2.1, SH, [at(s * x, G, 0) for x in XS for s in (-1, 1)]),
  about="the plinths of Lusatian granite under the columns and the walls")
for k, x in enumerate(XS):
    A(f"columns {k + 1}", {"type": "colonnade", "order": "doric", "count": 2, "spacing": r4(2 * x), "columnR": CR, "height": CH, "sides": 20,
                           "base": {"h": .5, "r": 1.04}, "at": [at(0, YB, z) for z in (-ZC, ZC)]},
      about="the TWELVE fluted DORIC COLUMNS on Attic bases, six on each front, 13.5 m high" if k == 0 else None)
A("passage walls", box(T, 2 * ZC, CH, [at(s * x, YB, 0) for x in XS for s in (-1, 1)]),
  about="the WALLS between the five PASSAGES (the middle one 5.65 m, the others 3.8 m), a column at each end of each")
# the twenty RELIEFS in the passages: two on each wall face that looks into a passage (the life of Herakles)
RW, RH, RY = 2.6, 2.0, 6.2
rel, frm = {}, []
n = 0
for x in XS:
    for s in (-1, 1):
        for side in (-1, 1):                       # the wall's faces: toward the middle (-1) or away (+1)
            if x == XS[-1] and side == 1: continue  # (the end walls' outer faces look onto the Saulenhallen)
            fx = s * (x + side * T / 2)
            for zz in (-1.95, 1.95):
                yaw = Q
                rel.setdefault(n % 4, []).append(at(fx + s * side * .05, RY, zz, yaw))
                frm.append(at(fx + s * side * .025, RY - .2, zz, yaw))
                n += 1
A("passage relief frames", box(RW + .4, .1, RH + .4, frm), about="the moulded frames of the passage reliefs")
for k, pl in sorted(rel.items()):
    A(f"passage reliefs {k + 1}", box(RW, .14, RH, pl), about="the TWENTY RELIEFS in the passages, two on each wall face: the deeds of Herakles" if k == 0 else None)

# the ENTABLATURE: architrave, the Doric frieze (17 triglyphs and 16 metopes on each front, 6 on each end), the geison
X0 = XS[-1] + 1.0                              # the entablature's ends: a metre past the end columns' axes
ZF = 5.35                                      # the architrave's and frieze's faces (the columns' necks)
COLS = [-XS[2], -XS[1], -XS[0], XS[0], XS[1], XS[2]]
PER_X = triglyph_axes(COLS, [3, 3, 4, 3, 3])
PER_Z = triglyph_axes([-ZC, ZC], [5])
AH, FH, KH, KO = 1.35, 1.15, .8, .95
YA, _ = doric_entablature(D, "", -X0, X0, -ZF, ZF, YE, ah=AH, fh=FH, ch=KH, cout=KO, per_x=PER_X, per_z=PER_Z, tw=.75, td=.13,
                          cornice_top=(.3, .12))
YF = YE + AH                                   # the frieze's foot (the metopes' band: YF .. YF + FH)
# THE ATTIC: its block, its cornice, the flat steps to the middle standing for a pediment, the quadriga's plinth
AX, AZ, AHT = 15.6, 4.9, 2.05
A("attic", box(2 * AX, 2 * AZ, AHT, [at(0, YA, 0)]), about="the ATTIC in place of a pediment")
A("attic base", box(2 * AX + .2, 2 * AZ + .2, .3, [at(0, YA, 0)]), about="its base moulding")
YT = YA + AHT
A("attic cornice", box(2 * AX + .4, 2 * AZ + .4, .25, [at(0, YT, 0)]), about="the attic's cornice")
YT += .25
y = YT
for k, (hx, hz) in enumerate([(12.0, 4.6), (9.2, 4.3), (6.4, 4.0)]):
    A(f"attic step {k + 1}", box(2 * hx, 2 * hz, .2, [at(0, y, 0)]),
      about="the flat STEPS up to the attic's middle, standing for the gable of a temple front" if k == 0 else None)
    y += .2
A("quadriga plinth", box(7.4, 7.6, .35, [at(0, y, 0)]), about="the QUADRIGA's plinth")
YQ = y + .35
# the attic RELIEF on the east (the city's) face, the Triumph of Peace; its frame on the west, never carved
PW, PH = 11.4, 1.52
YP = YA + (AHT - PH) / 2 + .08
A("attic relief frames", box(PW + .4, .08, PH + .3, [at(0, YP - .15, s * (AZ + .04)) for s in (-1, 1)]), about="the attic panels' frames")
A("attic relief", box(PW, .12, PH, [at(0, YP, AZ + .06)]), about="the RELIEF of the TRIUMPH OF PEACE on the east face, toward the city")
A("attic panel west", box(PW, .1, PH, [at(0, YP, -AZ - .05)]), about="the west panel, left blank (its relief was never carved)")

# THE QUADRIGA: Victoria in her chariot behind four horses, driving east into the city; her standard (Schinkel's)
HS = 1.62
qi = quadriga(D, "quadriga ", 0, YQ, .75, S=HS, spacing=1.04, fan=.09, material="copper",
              figure={"kind": "woman", "pose": "spear bearer", "style": "greek", "scale": 2.25, "wings": "raised", "seed": 3},
              standard={"h": 4.6})

# ---------------------------------------------------------------- THE SAULENHALLEN AND THE TORHAUSER
# (the north ones built here at +x; the south ones are their mirror image: x -> -x)
YS = G + .25                                   # their stylobate's top (one step up from the pavement)
OCH, OCR = 6.0, .38                            # their order: columns, radius
XE = XS[-1] + T / 2                            # the gate's end walls' outer face: where the halls begin
HX1 = 32.45                                    # the halls' outer ends
HZ0, HZ1 = -5.45, 5.6                          # the halls' west and east faces
TX0, TX1, TZ1 = 19.67, 30.97, 23.3             # the Torhaus: its inner and outer sides, its east front
TCX, TCZ = 20.2, 22.8                          # its colonnade: the inner row's axis, the east row's
EAH, EFH, EKH, EKO = .6, .62, .42, .4
for s, nm in ((1, "north"), (-1, "south")):
    sx = lambda x: s * x
    xr = lambda a, b: (min(sx(a), sx(b)), max(sx(a), sx(b)))
    # -- the SAULENHALLE (Strack, 1868): open to the west behind six columns, open to the court on the east by the gate,
    #    its outer end walled; the pedestrians' way through it beside the gate
    a, b = xr(XE, HX1)
    A(f"{nm} hall stylobate", bx(a, HZ0, b, HZ1, G, .25, walked=True), about="the SAULENHALLE's floor, one step up" if s > 0 else None)
    hc = [r4(17.2 + 2.84 * k) for k in range(6)]
    A(f"{nm} hall columns", {"type": "colonnade", "order": "doric", "count": 6, "spacing": 2.84, "columnR": OCR, "height": OCH, "sides": 16,
                             "base": {"h": .3, "r": .48}, "at": [at(sx(17.2 + 2.5 * 2.84), YS, HZ0 + .5)]},
      about="the SAULENHALLE's six Doric columns on the west (Heinrich Strack, 1868), the pedestrians' way through it" if s > 0 else None)
    A(f"{nm} hall east column", {"type": "colonnade", "order": "doric", "count": 1, "spacing": 1, "columnR": OCR, "height": OCH, "sides": 16,
                                 "base": {"h": .3, "r": .48}, "at": [at(sx(18.6), YS, HZ1 - .45)]},
      about="the column in its east opening, toward the court" if s > 0 else None)
    A(f"{nm} hall end wall", bx(sx(HX1 - .55), HZ0 + .12, sx(HX1), HZ1, YS, OCH), about="the hall's outer end, walled" if s > 0 else None)
    ex0, ex1 = xr(XE, HX1)
    ht, _n = doric_entablature(D, f"{nm} hall ", ex0, ex1, HZ0 + .12, HZ1, YS + OCH, ah=EAH, fh=EFH, ch=EKH, cout=EKO,
                               per_x=[sx(v) for v in triglyph_axes(hc, 2)], faces={"-z"}, tw=.42, td=.08, guttae=False, glyphs=False, mutules=False, cornice_top=(.15, .08),
                               about=s > 0)
    A(f"{nm} hall roof", bx(ex0 + .2, HZ0 + .3, ex1 - .2, HZ1 - .2, ht, .35, flatRoof=True), about="its flat roof behind a low parapet" if s > 0 else None)
    # -- the TORHAUS: a small Doric temple standing east into the square, its pediment to the Pariser Platz, a
    #    colonnade before its front and down its side toward the court; the guardroom (south) or the excise office
    #    (north) in its cella, a door from the portico at the front and one from the side
    a, b = xr(TX0, TX1)
    A(f"{nm} torhaus stylobate", bx(a, HZ1, b, TZ1, G, .25, walked=True), about="the TORHAUS's stylobate" if s > 0 else None)
    zc = [r4(TCZ - 3.3 * k) for k in range(6)][::-1]
    A(f"{nm} torhaus side columns", {"type": "colonnade", "order": "doric", "count": 6, "spacing": 3.3, "columnR": OCR, "height": OCH, "sides": 16,
                                     "base": {"h": .3, "r": .48}, "at": [at(sx(TCX), YS, (zc[0] + zc[-1]) / 2, Q)]},
      about="the TORHAUS colonnade down its side toward the court (round it since the rebuilding after 1945)" if s > 0 else None)
    xc = [r4(TCX + 3.39 * k) for k in range(4)]
    A(f"{nm} torhaus front columns", {"type": "colonnade", "order": "doric", "count": 3, "spacing": 3.39, "columnR": OCR, "height": OCH, "sides": 16,
                                      "base": {"h": .3, "r": .48}, "at": [at(sx(xc[2]), YS, TCZ)]},
      about="the four columns of its front toward the Pariser Platz (the corner one shared)" if s > 0 else None)
    CX0, CZ1, WT = 21.5, 21.5, .6              # the cella: its inner side, its east front; the walls' thickness
    cw, cl = TX1 - CX0, CZ1 - HZ1
    inner = 3 if s > 0 else 1                  # (rect faces: 0 +z, 1 +x, 2 -z, 3 -x)
    A(f"{nm} torhaus cella", {"type": "enclosure", "plan": {"rect": [r4(cw), r4(cl)]}, "thickness": WT, "height": OCH, "glass": False,
                              "faces": {0: [op(0, 1.5, 0, 3.0, FLAT, glass=False)],
                                        inner: [op(0, 1.5, 0, 3.0, FLAT, glass=False), op(-4.6, 1.2, 1.4, 3.4, FLAT, glass=True), op(4.6, 1.2, 1.4, 3.4, FLAT, glass=True)]},
                              "at": [at(sx((CX0 + TX1) / 2), YS, (HZ1 + CZ1) / 2)]},
      about=("the CELLA: the excise office (north), the guardroom (south), a door from the front portico and one from the side, "
             "windows on the court") if s > 0 else None)
    ex0, ex1 = xr(TCX - .35, TX1)
    ht, _n = doric_entablature(D, f"{nm} torhaus ", ex0, ex1, HZ1, TCZ + .35, YS + OCH, ah=EAH, fh=EFH, ch=EKH, cout=EKO,
                               per_x=[sx(v) for v in triglyph_axes(xc, 2)] + ([sx(v) for v in triglyph_axes([xc[-1], TX1 - .45], 1)[1:]]),
                               per_z=triglyph_axes(zc, 2), faces={"+z", "-x", "+x"},
                               tw=.42, td=.08, guttae=False, glyphs=False, mutules=False, cornice_top=(.15, .08), about=s > 0)
    # its OUTER long wall (1.4 m from the next house: no columns there): a plinth course and pilasters under the triglyphs
    #  over the side colonnade's columns, so the wall keeps the order's rhythm
    ox = sx(TX1 + .06)
    A(f"{nm} torhaus plinth", bx(sx(TX1), HZ1, sx(TX1 + .12), CZ1, YS, .45), about="the outer wall's plinth course" if s > 0 else None)
    A(f"{nm} torhaus pilasters", box(.12, .62, OCH - .45, [at(ox, YS + .45, v) for v in zc if v < CZ1 - .3]),
      about="its pilasters, one under every column's triglyph" if s > 0 else None)
    rw, rl = ex1 - ex0 + 2 * EKO, TCZ + .35 - HZ1 + EKO
    A(f"{nm} torhaus roof", {"type": "roof", "form": "gable", "width": r4(rw), "length": r4(rl), "pitch": 16, "overhang": 0, "rake": {"h": .32, "out": .15},
                             "at": [at((ex0 + ex1) / 2, ht, HZ1 + rl / 2)]},
      about="the low gable, its PEDIMENT to the Pariser Platz" if s > 0 else None)

D.first(["roadway", "pariser platz"])
ABOUT = ("THE BRANDENBURG GATE, Berlin (Carl Gotthard Langhans, 1788-91), after the Propylaea of Athens: twelve fluted DORIC COLUMNS on "
         "Attic bases, six on each front, 13.5 m high, standing at the ends of the walls between the FIVE PASSAGES (the middle one 5.65 m, "
         "the others 3.8 m), each passage wall carved with two Herakles reliefs; the Doric FRIEZE of triglyphs and metopes (sixteen "
         "metopes a front: Lapiths and Centaurs), the geison; the ATTIC in place of a pediment, flat steps up to its middle, the relief of "
         "the Triumph of Peace on its east face; on top Schadow's copper QUADRIGA -- Victoria in her chariot behind four horses, driving "
         "east into the city, her standard with the oak wreath, the Iron Cross and the eagle. Either side Strack's SAULENHALLEN (1868) "
         "join it to the TORHAUSER, small Doric temples standing east into the Pariser Platz (the excise office north, the guard south). "
         "26 m high, 65.4 m from end to end, 11 m deep. Plan: OpenStreetMap, (c) OpenStreetMap contributors, ODbL. "
         "(code/tools/archgen/brandenburg.py)")
D.write("assets/architecture/brandenburg-gate.json", name="Brandenburg Gate", about=ABOUT, params={"detail": 4}, era="1791-today", region="Prussia")

# ---------------------------------------------------------------- THE FINISH
Q_PARTS = [n for n in D.parts if n.startswith("quadriga ") and n not in ("quadriga plinth", "quadriga figure")]
HOUSE_COLS = [f"{nm} {k} shafts" for nm in ("north", "south") for k in ("hall columns", "hall east column", "torhaus side columns", "torhaus front columns")]
TRI = [n for n in D.parts if "triglyph" in n]
FRIEZES = [n for n in D.parts if n.endswith("frieze")]
TW = PER_X[1] - PER_X[0]
SAND = "brandenburg-sandstone"
rules = [
    {"parts": Q_PARTS, "pattern": "roofs/sheet metal", "palette": "copper", "_about": "the quadriga: hammered copper, green with age"},
    # the METOPES: the frieze's faces between the triglyphs, a tile of eight relief metopes, two tiles a front (four seeds' worth)
    {"parts": ["frieze"], "surface": "wall", "within": [-X0 - .1, ZF - .1, X0 + .1, ZF + .1], "pattern": "greek/brandenburg-metopes-1",
     "params": {"W": r4(8 * TW), "H": FH}, "above": r4(YF), "align": "above", "_about": "the sixteen METOPES of the east front: Lapiths and Centaurs (Eckstein's)"},
    {"parts": ["frieze"], "surface": "wall", "within": [-X0 - .1, -ZF - .1, X0 + .1, -ZF + .1], "pattern": "greek/brandenburg-metopes-2",
     "params": {"W": r4(8 * TW), "H": FH}, "above": r4(YF), "align": "above", "_about": "and of the west front (Schadow's models)"},
    *[{"parts": [f"passage reliefs {k}"], "pattern": f"greek/brandenburg-herakles-{k}", "map": "face", "whole": True, "params": {"W": RW, "H": RH},
       **({"_about": "the passage reliefs: the deeds of Herakles, carved in the sandstone"} if k == 1 else {})} for k in range(1, 5)],
    {"parts": ["attic relief"], "pattern": "greek/brandenburg-peace", "map": "face", "whole": True, "params": {"W": PW, "H": PH},
     "_about": "the attic's relief, the Triumph of Peace"},
    {"parts": [n for n in TRI if n.endswith("torhaus triglyphs") or n.endswith("hall triglyphs")], "color": "#cfc4a8", "accent": "#a89c80", "pat": "grooves",
     "_about": "the small order's triglyphs, their grooves drawn"},
    {"parts": TRI, "pattern": "stone/ashlar fine", "palette": SAND, "_about": "the triglyphs"},
    {"parts": ["columns 1 shafts", "columns 2 shafts", "columns 3 shafts"] + HOUSE_COLS, "pattern": "stone/fluted", "palette": SAND,
     "_about": "the fluted shafts"},
    {"parts": ["north torhaus roof", "south torhaus roof"], "surface": "roof", "pattern": "roofs/sheet metal", "palette": "lead",
     "_about": "the Torhauser's roofs: dark grey zinc sheet"},
    {"parts": ["socles"], "pattern": "stone/ashlar", "palette": "granite", "_about": "the plinths of Lusatian granite"},
    {"parts": ["roadway"], "surface": "floor", "pattern": "floors/sampietrini", "palette": "granite", "_about": "granite setts on the roads through the gate"},
    {"parts": ["pariser platz"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "_about": "the Pariser Platz's granite paving"},
    {"parts": [n for n in D.parts if "stylobate" in n], "surface": "floor", "pattern": "floors/flagstones", "palette": "limestone",
     "_about": "the halls' and gatehouses' floors (shell limestone from Oberdorla)"},
    {"pattern": "stone/ashlar fine", "palette": SAND, "_about": "the pale Saxon sandstone (Cotta, Posta)"}]
write_json("assets/finishes/brandenburg-gate.json", {"name": "Brandenburg Gate", "building": "architecture/brandenburg-gate",
           "_about": "The Brandenburg Gate (written by code/tools/archgen/brandenburg.py): pale Elbe sandstone throughout, its reliefs carved in it "
                     "(metopes, the passages' Herakles panels, the attic's Triumph of Peace); granite plinths, setts and paving; the "
                     "quadriga green copper, the Torhauser's roofs grey zinc.",
           "stone": {"color": "#d9cfb8", "accent": "#c7bca3", "pat": "ashlar"}, "rules": rules})
print("brandenburg-gate index", "added" if index_add(("Architecture", "architecture/brandenburg-gate"), ("Finishes", "finishes/brandenburg-gate")) else "unchanged")
