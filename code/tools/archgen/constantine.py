# THE ARCH OF CONSTANTINE, Rome (dedicated AD 315, for the victory at the Milvian Bridge): the largest Roman triumphal arch
# left, three passages through a block of marble-faced brick and concrete, four free-standing Corinthian columns of giallo
# antico on high carved pedestals on each long face, the entablature breaking forward over each, the Dacian captives (from
# Trajan's forum) on plinths before the attic, the Hadrianic roundels in pairs over the side passages over the Constantinian
# frieze, the Aurelian panels either side of the inscription in the attic, Sol and Luna on the ends.
# Built on the kit code/tools/archgen/triumphal.py (body + lined coffered passages, archivolts, keystones, the order on
# pedestals, entablature with ressauts, hollow attic with plinths, the stair in the west pier).
# MEASURED (Wikipedia, the Soprintendenza's figures): 21 m high, 25.9 m wide, 7.4 m deep; the middle passage 11.5 m high
# and 6.5 m wide, the side passages 7.4 m by 3.4 m; the tondi about 2 m across in their frames (2.2 here, frame included);
# the Trajanic panels on the attic's ends about 3 m high. The stair: in the WEST pier, entered by a low door in the west end
# (toward the Palatine), climbing past the west passage's vault to the attic, whose inside is a chamber.
# PLAN AND SITE: OpenStreetMap way 23590989 (building=triumphal_arch, 25.4 x 6.9 m outline -- the sourced 25.9 x 7.4 is
# used), the fence round it (way 683585709, about 34 x 20 m) -- code/tools/archgen/osm/arch-of-constantine.json,
# (c) OpenStreetMap contributors, ODbL 1.0. The long faces run at bearing 102.9 (ESE): +x points 102.9 degrees, +z (the
# "south" face, toward the Via di San Gregorio and the Circus Maximus) 192.9; the Colosseum stands some 150 m off to
# -z/+x (not built), the Via Sacra leaves to the north-west.
# ESTIMATED: the pedestals (3.4 m) and columns (8.8 m to the entablature at 12.6 m), the attic's height (5.8 m + 0.7 m
# cornice), the captives (about 3 m), the panels' sizes, the stair's form (a newel stair here) and the shaft's size, the
# attic chamber as one room; the reliefs are textures (figures from the Greek frieze painter, not the real scenes).
# NOT BUILT: the river gods' and Victories' figures (their spandrels are relief slabs), the bronze letters (the inscription's lines are dark
# bands), the cross-walls of the attic; the attic's roof is not walked (no parapet: reached for maintenance only).
# Frame: x along the faces (west to east), z north (-) to south (+), y up.
#     python3 code/tools/archgen/constantine.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, at
from statuary import statue, FACE_PZ, FACE_NZ, FACE_PX, FACE_NX
from triumphal import triumphal_arch, box

D = Doc()
A = D.add
W, T = 25.9, 7.4                    # the arch's width and depth
G, Y0 = .1, .4                      # the pavement's top; the arch's foot on its travertine footing
PH, CH, CR = 3.4, 8.8, .45          # the pedestals' height, the columns' (base to abacus) and their radius
YE = Y0 + PH + CH                   # the entablature's foot: 12.6
PIER = (W - 6.5 - 2 * 3.4) / 4      # the four piers alike: 3.15
XS = 3.25 + PIER + 1.7        # the side passages' axes: 8.1 (sourced 3.4 m passages, 3.15 m piers)
XI, XO = 3.25 + PIER / 2, XS + 1.7 + PIER / 2   # the columns on the piers' middles: 4.825, 11.375

# THE GROUND: the paved square round the arch (the piazza toward the Colosseum), and the fence round it (OSM)
A("pavement", box(56, 38, G, [at(0, 0, 0)], walked=True), about="the paved ground round the arch, toward the Colosseum")
A("footing", box(W + 1.2, T + 1.4, Y0 - G, [at(0, G, 0)], walked=True), about="the travertine footing")
FX, FZ, GATE = 17.0, 9.9, 3.5      # the fence's rectangle (OSM: -17.2..16.8 by -9.7..10.1), gates on the axis
# (iron: a kerb, posts every 4 m, a top rail -- boxes, not the fence component's 1,800 triangles)
runs = [((-FX, z), (-GATE, z)) for z in (-FZ, FZ)] + [((GATE, z), (FX, z)) for z in (-FZ, FZ)] + [((x, -FZ), (x, FZ)) for x in (-FX, FX)]
def run_rect(a, b, w):
    return (min(a[0], b[0]) - w / 2, min(a[1], b[1]) - w / 2, max(a[0], b[0]) + w / 2, max(a[1], b[1]) + w / 2)
D.slabs("fence kerb", [run_rect(a, b, .3) for a, b in runs], G, .25, about="the railing round the arch (OSM way 683585709), its gates on the passages' axis: the kerb")
D.slabs("fence rail", [run_rect(a, b, .06) for a, b in runs], G + 1.05, .06, about="its top rail")
posts = []
for a, b in runs:
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / 4.0))
    posts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
posts = sorted({(round(x, 3), round(z, 3)) for x, z in posts})
A("fence posts", box(.05, .05, .8, [at(x, G + .25, z) for x, z in posts]), about="its iron posts")

info = triumphal_arch(
    D, W, T, Y0, [(-XS, 3.4, 7.4), (0, 6.5, 11.5), (XS, 3.4, 7.4)], YE,
    lining=.32, coffers={6.5: (7, 5, 1), 3.4: (3, 4)},
    columns={"xs": [XI, XO], "r": CR, "h": CH, "order": "corinthian", "out": 1.3, "ped": (PH, 1.9), "sides": 16},
    entab=1.4, cornice=.6, cornice_out=.35,
    attic={"h": 5.8, "inset": .2, "wall": .35, "top": .7, "plinth": (1.2, 1.4)},
    stair={"end": -1, "w": 2.65, "t": .35, "R": .95, "door": (.95, 2.3), "turn": 27, "yaw": -math.pi / 2},
    inscription=(8.2, 3.9), panels={"xs": [6.95, 9.25], "w": 2.05, "h": 3.1})
YA, YT = info["YA"], info["attic_top"]
AF = info["attic_face"]
yi = YA + 5.8 / 2

# THE CONSTANTINIAN FRIEZE: the band over the side passages, round the whole arch (faces and ends)
YF = Y0 + 7.4 + .5 + .1            # over the side arches' archivolts
FH = 1.0
fx0, fx1 = XI + .55, XO - .55
A("frieze", box(fx1 - fx0, .12, FH, [at(s * (fx0 + fx1) / 2, YF, z * (T / 2 + .06)) for s in (-1, 1) for z in (-1, 1)]),
  about="the Constantinian FRIEZE: the campaign of 312 (profectio, obsidio, proelium, ingressus, oratio, liberalitas)")
A("frieze ends", box(.12, T - 1.0, FH, [at(s * (W / 2 + .06), YF, 0) for s in (-1, 1)]))
# THE HADRIANIC TONDI: a pair over each side passage, over the frieze
TR = 1.1
YR = YF + FH + .25 + TR
def medallion(R, axis, s, places, relief=None):
    """a carved roundel standing out of a face (s its outward sign along axis): a plain moulded FRAME disc R across,
    0.08 deep, and the RELIEF disc in it, R - .14 across, 0.08 further out -- two drums, no bevel to smear a picture over"""
    def disc(r, d0, d1):
        return {"type": "loft", "axis": axis, "sides": 16, "sections": [{"s": r4(s * d), "a": r4(r), "b": r4(r)} for d in ((d0, d1) if s > 0 else (d1, d0))],
                "at": places}
    return disc(R, 0, .08), disc(R - .14, .08, .16)
# the PORPHYRY backing behind each pair (only the north face's right one survives; all four drawn)
for s in (-1, 1):
    A(f"porphyry {'south' if s > 0 else 'north'}", box(5.0, .05, 2.6, [at(sx * XS, YR - 1.3, s * (T / 2 + .025)) for sx in (-1, 1)]),
      about="the dark red PORPHYRY slabs the tondi were set on" if s > 0 else None)
for s in (-1, 1):
    fr, rl = medallion(TR, "z", s, [at(sx * (XS + d * 1.2), YR, s * (T / 2 + .05)) for sx in (-1, 1) for d in (-1, 1)])
    A(f"tondo frames {'south' if s > 0 else 'north'}", fr)
    A(f"tondi {'south' if s > 0 else 'north'}", rl,
      about="the Hadrianic TONDI, a pair over each side passage: hunting (boar, lion, bear) and sacrifice (Apollo, Diana, Hercules, Silvanus)" if s > 0 else None)
# SOL (east) and LUNA (west) on the ends, over the frieze
fr, rl = medallion(1.2, "x", 1, [at(W / 2, YR, 0)]); A("sol frame", fr); A("sol", rl, about="SOL rising in his chariot, the Constantinian roundel on the east end")
fr, rl = medallion(1.2, "x", -1, [at(-W / 2, YR, 0)]); A("luna frame", fr); A("luna", rl, about="LUNA sinking in hers on the west end")
# THE INSCRIPTION's eight lines (the letters' sockets, once gilt bronze): a dark band a line, as long as its text
LINES = ["IMP CAES FL CONSTANTINO MAXIMO", "P F AVGVSTO S P Q R", "QVOD INSTINCTV DIVINITATIS MENTIS", "MAGNITVDINE CVM EXERCITV SVO",
         "TAM DE TYRANNO QVAM DE OMNI EIVS", "FACTIONE VNO TEMPORE IVSTIS", "REMPVBLICAM VLTVS EST ARMIS", "ARCVM TRIVMPHIS INSIGNEM DICAVIT"]
IW, IH = 8.2, 3.9
pitch = (IH - .3) / len(LINES)
longest = max(len(t) for t in LINES)
for s in (-1, 1):
    zl = s * (info["attic_face"] + .205)
    for i, t in enumerate(LINES):
        A(f"inscription line {i + 1} {'south' if s > 0 else 'north'}",
          box((IW - .5) * len(t) / longest, .02, .27 if i else .32, [at(0, yi + IH / 2 - .15 - pitch * (i + .5) - .14, zl)]),
          about="the INSCRIPTION's eight lines: IMP CAES FL CONSTANTINO MAXIMO P F AVGVSTO S P Q R QVOD INSTINCTV DIVINITATIS MENTIS ..." if i == 0 and s > 0 else None)
# THE GREAT TRAJANIC FRIEZE: its slabs on the attic's ends and on the walls of the middle passage
A("trajanic ends", box(.1, 5.6, 3.0, [at(s * (info["attic_x"] + .05), yi - 1.5, 0) for s in (-1, 1)]),
  about="the GREAT TRAJANIC FRIEZE: Trajan's battle with the Dacians, slabs on the attic's ends")
A("trajanic passage", box(.08, 5.0, 3.0, [at(s * (3.25 - .04), Y0 + 4.7, 0) for s in (-1, 1)]),
  about="and on the two walls of the middle passage (LIBERATORI VRBIS, FVNDATORI QVIETIS over them)")
A("passage inscriptions", box(.06, 4.0, .45, [at(s * (3.25 - .03), Y0 + 7.75, 0) for s in (-1, 1)]))
# THE SPANDRELS: Victories with trophies over the middle passage, river gods over the side ones -- relief slabs
def spandrel(x0, ys, y1, r, n=6):
    """the LEFT spandrel's outline in the face (x across, y up): from the frame's edge x0 at the springing ys round the
    archivolt (radius r about x 0) toward the crown, up to the entablature's foot y1"""
    arc = [(-r * math.cos(t), ys + r * math.sin(t)) for t in [k * .46 * math.pi / n for k in range(n + 1)]]
    return [(x0, ys)] + arc + [(arc[-1][0], y1), (x0, y1)]
def screen_at(outline, s):
    """a thin relief slab with this outline on the face of the arch at z = s * T/2 (s its outward sign)"""
    return {"type": "screen", "t": .08, "outline": [[r4(a), r4(b)] for a, b in outline],
            "at": [at(0, 0, r4(s * (T / 2 + .08)), 0 if s > 0 else math.pi)]}
spr_c = Y0 + 11.5 - 3.25
for s in (-1, 1):
    for side in (-1, 1):
        o = [(side * a * s, b) for a, b in spandrel(-XI + .55, spr_c, YE - .12, 3.25 + .5)]   # (yaw pi on the north face turns x)
        A(f"victories {'south' if s > 0 else 'north'} {'west' if side * 1 < 0 else 'east'}", screen_at(o, s),
          about="the VICTORIES with trophies in the middle arch's spandrels" if s > 0 and side < 0 else None)
# THE DACIAN CAPTIVES, one over each column, on their plinths before the attic
for i, (x, y, z) in enumerate(info["statues"]):
    A(f"captive {i + 1}", statue((r4(x), r4(y), r4(z)), kind="man", pose="mourning", style="roman", stone="marble", scale=1.65, seed=11 + i,
                                 face=FACE_PZ if z > 0 else FACE_NZ),
      about="the DACIAN CAPTIVES, from Trajan's forum, in pavonazzetto (heads and hands of 1732)" if i == 0 else None)

D.first(["pavement", "footing"])
ABOUT = ("THE ARCH OF CONSTANTINE, Rome (AD 315; x along the faces, bearing 102.9; z toward 192.9): 25.9 m wide, 7.4 m deep, 21 m "
         "high -- three PASSAGES, the middle one 11.5 by 6.5 m, the side ones 7.4 by 3.4 m, under COFFERED vaults; on each face "
         "four free-standing CORINTHIAN COLUMNS of yellow giallo antico on high carved PEDESTALS, the entablature broken forward "
         "over them, and over each a DACIAN CAPTIVE before the ATTIC; the Hadrianic TONDI in pairs over the side passages, the "
         "Constantinian FRIEZE round the arch under them, Victories in the spandrels, the Aurelian PANELS either side of the "
         "INSCRIPTION; Sol and Luna on the ends, the Great Trajanic Frieze on the attic's ends and in the middle passage; a "
         "newel STAIR in the west pier, from a low door in the west end, to the chamber in the attic. On its paved ground in "
         "its railing (plan: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0). (code/tools/archgen/constantine.py, "
         "code/tools/archgen/triumphal.py)")
D.write("assets/architecture/arch-of-constantine.json", name="Arch of Constantine", about=ABOUT, params={"detail": 4}, era="315-today", region="Italy")

RELIEF = [n for n in D.parts if n.startswith(("attic panels", "pedestal dies", "keystones", "victories"))]
TONDI = [n for n in D.parts if n.startswith("tondi ")]
FRIEZE = [n for n in D.parts if n.startswith(("frieze", "trajanic"))]
rules = [
    {"parts": [n + " shafts" for n in D.parts if n.startswith("columns ")], "color": "#dcc27e", "accent": "#c4a25c", "pat": "marble",
     "_about": "the columns' shafts of yellow giallo antico"},
    {"parts": ["inscriptions", "passage inscriptions"], "color": "#ece6d8", "accent": "#5a4f42", "pattern": "stone/ashlar fine",
     "_about": "the inscriptions' panels (their letters once gilt bronze)"},
    {"parts": TONDI, "pattern": "ornament/rosette 16", "palette": "capitol-marble", "scale": 1.6, "map": "face", "whole": True,
     "align": "above", "above": r4(YR - TR + .14), "_about": "the tondi: a carved roundel centred on each (their scenes not drawn)"},
    {"parts": ["sol", "luna"], "pattern": "ornament/rosette 16", "palette": "capitol-marble", "scale": 1.77, "map": "face", "whole": True,
     "align": "above", "above": r4(YR - 1.2 + .14)},
    {"parts": [n for n in D.parts if n.startswith("porphyry")], "color": "#6a2b2c", "accent": "#4c1d21", "pat": "marble", "_about": "imperial porphyry, dark purple-red"},
    {"parts": [n for n in D.parts if n.startswith("inscription line")], "color": "#4a4038", "accent": "#3a322b", "pat": "marble",
     "_about": "the letters' sockets, dark"},
    {"parts": FRIEZE, "pattern": "stone/candi reliefs", "palette": "capitol-marble", "_about": "the friezes: the Constantinian, Trajan's battle"},
    {"parts": [n for n in D.parts if n.endswith("vault")], "pattern": "stone/marble", "palette": "capitol-marble", "_about": "the coffered vaults, plain marble"},
    {"parts": RELIEF, "pattern": "stone/candi reliefs", "palette": "capitol-marble",
     "_about": "the reliefs, re-used from Trajan's, Hadrian's and Marcus Aurelius' monuments, and Constantine's own"},
    {"parts": ["pavement"], "pattern": "floors/flagstones", "palette": "travertine", "_about": "the square's paving"},
    {"parts": ["footing"], "pattern": "stone/travertine", "palette": "travertine"},
    {"parts": ["stair"], "pattern": "stone/travertine", "palette": "travertine", "_about": "the stair's treads"},
    {"pattern": "stone/ashlar", "palette": "capitol-marble", "_about": "Proconnesian marble, weathered warm grey"}]
write_json("assets/finishes/arch-of-constantine.json", {"name": "Arch of Constantine", "building": "architecture/arch-of-constantine",
           "_about": "Arch of Constantine (written by code/tools/archgen/constantine.py): weathered white marble, yellow giallo antico columns, the reliefs and friezes.",
           "stone": {"color": "#d9d2c3", "accent": "#a79e8e", "pat": "ashlar"}, "rules": rules})
print("arch-of-constantine index", "added" if index_add(("Architecture", "architecture/arch-of-constantine"), ("Finishes", "finishes/arch-of-constantine")) else "unchanged")
