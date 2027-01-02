#!/usr/bin/env python3
"""THE GREAT ALTAR OF PERGAMON (under Eumenes II, about 170 BC), whole: assets/architecture/pergamon-altar.json.

MEASURED (the Berlin reconstruction's published figures): 35.64 m wide, 33.40 m deep, 9.66 m high; the frieze 2.30 m high and some 113 m long. WELL KNOWN: a podium like a horseshoe, its two arms reaching forward on
either side of a stair nearly 20 m wide; a base of three steps; the battle of the gods and the giants round all of it and up the stair's cheeks; over it an Ionic colonnade before a closed wall, inside an open court with the altar,
the story of Telephos round its walls. ESTIMATED: the heights between (base, cornice, columns 2.9 m), the stair's 24 steps, the arms' depth, the columns' spacing, the hall behind the stair, the altar's own shape. NOT BUILT: the frieze figure by
figure (it is given by nine figures over and over), Telephos' story, the teams of horses on the roof.

+z the stair (true west).
    python3 code/tools/archgen/pergamon_altar.py
"""
import math
from castlekit import Keep
from hellenistic import marble_figure
from kit import Doc, r4
from meshkit import Mesh

D = Doc(); K = Keep(D); Q = math.pi / 2
HW, HL, SW, ZS = 17.1, 16.0, 9.77, 7.4                                          # the frieze's plane: half width, half depth; the stair's half width, its top edge
Y0, YF, YC, YT, COL = .75, 2.35, 4.65, 5.10, 2.9                                # the base's top, the frieze's foot and head, the floor, the columns
U = lambda o: [(-HW - o, -HL - o), (HW + o, -HL - o), (HW + o, HL + o), (SW - min(o, 0), HL + o), (SW - min(o, 0), ZS + min(o, 0)), (-SW + min(o, 0), ZS + min(o, 0)), (-SW + min(o, 0), HL + o), (-HW - o, HL + o)]
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
for k in range(3): o = .7 + .35 * (2 - k); K.mass(f"base step {k + 1}", rect(-HW - o, -HL - o, HW + o, HL + o), .25 * k, .25 * (k + 1), "THE BASE, three steps" if not k else None, walked=True, railing=False)
K.mass("socle", U(.3), Y0, Y0 + .3); K.mass("podium foot", U(.12), Y0 + .3, YF - .25, "the podium"); K.mass("frieze ledge", U(.45), YF - .25, YF); K.mass("frieze ground", U(0), YF, YC, None, "ground")
K.mass("cornice", U(.4), YC, YC + .22); K.mass("podium floor", U(.6), YC + .22, YT, None, walked=True, railing=False)
K.flight("stair", (0, ZS + 24 * .36), (0, ZS), 2 * SW - .02, Y0, YT, run=.36, rise=(YT - Y0) / 24 + 1e-4, railing=False, about="THE STAIR, nearly twenty metres wide, straight up into the colonnade")

# ------------------------------------------------------------------------------------------------ the frieze
sides = [((HW, -HL), (-HW, -HL), (0, -1)), ((HW, HL), (HW, -HL), (1, 0)), ((-HW, -HL), (-HW, HL), (-1, 0)), ((SW, HL), (HW, HL), (0, 1)), ((-HW, HL), (-SW, HL), (0, 1)), ((SW, 13.4), (SW, HL), (-1, 0)), ((-SW, HL), (-SW, 13.4), (1, 0))]   # (from, to, the way out)
POSES = ["warrior", "fallen", "draped", "warrior", "triton", "amazon", "fallen", "archer", "draped"]; SIDE = {"warrior", "amazon", "archer"}; where = {}; n = 0
for a, b, out in sides:
    L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); m = max(1, int(L / 1.22))
    for i in range(m):
        p = POSES[n % 9]; n += 1; s = L * (i + .5) / m; yaw = math.atan2(out[0], out[1]) + ((Q - .35) * (1 if n % 2 else -1) if p in SIDE else .25 * (1 if n % 2 else -1))
        where.setdefault((p, n % 2), []).append([r4(a[0] + e[0] * s + out[0] * .1), YF, r4(a[1] + e[1] * s + out[1] * .1), r4(yaw)])
for j, ((p, h), at) in enumerate(sorted(where.items())): marble_figure(D, f"frieze {p} {h + 1}", at, {"fallen": 2.1, "triton": 1.9, "amazon": 1.75, "archer": 2.0}.get(p, 2.05), p, seed=j + 1, about="THE FRIEZE: the gods against the giants, snakes for legs on some of them, a battle larger than life all round the building" if not j else None)

# ------------------------------------------------------------------------------------------------ the colonnade, the wall, the hall behind the stair
G, X, Z = 2.35, HW, HL; pts = set()
def rowof(a, b):
    L = math.dist(a, b); k = round(L / 1.55); pts.update((r4(a[0] + (b[0] - a[0]) * i / k), r4(a[1] + (b[1] - a[1]) * i / k)) for i in range(k + 1))
xi = SW + .35; zi = ZS - .35; LINES = [((-X, -Z), (X, -Z)), ((X, -Z), (X, Z)), ((-X, -Z), (-X, Z)), ((xi, Z), (X, Z)), ((-X, Z), (-xi, Z)), ((xi, zi), (xi, Z)), ((-xi, zi), (-xi, Z)), ((-xi, zi), (xi, zi))]
for a, b in LINES: rowof(a, b)
K.add("colonnade", {"type": "colonnade", "count": 1, "spacing": 1, "order": "ionic", "columnR": .19, "height": COL, "sides": 12, "at": [[x, YT, z, 0] for x, z in sorted(pts)]}, "THE COLONNADE, small Ionic columns close together")
WX, WZ, WI, TW, CF = X - G, Z - G, xi + G, .5, 2.6                               # the closed wall's line; the court's front
wall = [((WI, CF + 2), (WI, WZ)), ((WI, WZ), (WX, WZ)), ((WX, WZ), (WX, -WZ)), ((WX, -WZ), (-WX, -WZ)), ((-WX, -WZ), (-WX, WZ)), ((-WX, WZ), (-WI, WZ)), ((-WI, WZ), (-WI, CF + 2))]
for k, (a, b) in enumerate(wall):
    L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); c, d = (TW / 2 if k in (1, 3, 5) else -TW / 2), (TW / 2 if k in (1, 3, 5) else -TW / 2)
    if k in (0, 6): c, d = (0, -TW / 2) if k == 0 else (-TW / 2, 0)
    K.wall(f"court wall {k + 1}", (a[0] - e[0] * c, a[1] - e[1] * c), (b[0] + e[0] * d, b[1] + e[1] * d), TW, YT, YT + COL, (), "the closed wall behind it" if not k else None)
nx = 9; K.add("hall pillars", {"type": "box", "width": .5, "length": .5, "height": COL, "at": [[r4(-WI + 2 * WI * i / nx), YT, CF, 0] for i in range(nx + 1)]}, "the hall at the head of the stair, open to the court")
E0 = YT + COL; CXI, CZI = WX - TW / 2, WZ - TW / 2
OUTL = lambda o: [(-X - o, -Z - o, X + o, -CZI), (-X - o, -CZI, -CXI, Z + o), (CXI, -CZI, X + o, Z + o), (-CXI, CF - .25 - o * .2, CXI, zi + o), (-CXI, zi + o, -xi + o, Z + o), (xi - o, zi + o, CXI, Z + o)]
for nm, o, y0, y1 in (("entablature", .25, E0, E0 + .5), ("roof", .6, E0 + .5, E0 + .78)):
    for k, r in enumerate(OUTL(o)): K.mass(f"{nm} {k + 1}", rect(*r), y0, y1, "the entablature and the flat roof, open over the court" if nm == "entablature" and not k else None, flatRoof=True)

# ------------------------------------------------------------------------------------------------ the altar in its court, the figures on the roof
K.mass("altar step", rect(-4.6, -8.2, 4.6, -2.6), YT, YT + .2, role="stone", walked=True, railing=False); K.mass("altar", rect(-4.0, -7.6, 4.0, -4.0), YT + .2, YT + 1.25, "THE ALTAR itself, on which the thighs of the victims were burnt"); K.mass("altar top", rect(-4.2, -7.8, 4.2, -3.8), YT + 1.25, YT + 1.45)
for s in (-1, 1): K.mass(f"altar cheek {'north' if s < 0 else 'south'}", rect(s * 4 - .2, -7.8, s * 4 + .2, -3.8), YT + 1.45, YT + 1.9)
marble_figure(D, "roof figures", [[r4(x), r4(E0 + .78), r4(z), yaw] for x, z, yaw in [(sx * X, sz * Z, 0 if sz > 0 else 2 * Q) for sx in (-1, 1) for sz in (-1, 1)] + [(sx * xi, Z, 0) for sx in (-1, 1)] + [(sx * X, z, sx * Q) for sx in (-1, 1) for z in (-8, 0, 8)] + [(x, -Z, 2 * Q) for x in (-8.5, 0, 8.5)]], 1.35, "draped", seed=77, about="gods on the edge of the roof")

M_ = ["#e8e0cf", "#d5cbb5", "#f2ece0", "#b2a68e"]; figs = [n for n in D.parts if n.startswith(("frieze ", "roof figures")) and n not in ("frieze ledge", "frieze ground")]
K.write("pergamon-altar", "Pergamon Altar", era="170 BC - 700", region="Turkey (Bergama); its frieze in Berlin", railing=False, signature=["stair", "colonnade", "frieze ground", "altar"],
        about=("THE GREAT ALTAR OF PERGAMON, whole, as King Eumenes II had it built on the terrace of his citadel about 170 BC, after beating the Gauls: a podium like a horseshoe, 36 by 33 m, with a stair twenty metres wide between its arms and a small Ionic colonnade on top. Round it runs the battle of the gods and the giants, 113 m long and taller than a man, "
               "the wildest carving the Greeks made; an early Christian writer may have meant this place by 'Satan's throne'. In the open court at the head of the stair stood the altar. Its marbles were burnt for lime or built into a wall, and were dug out of it in the 1880s and taken to Berlin, where the front stands in a museum. "
               "The frieze is given in kind, not figure by figure; the heights between the measured ones are estimated. (code/tools/archgen/pergamon_altar.py)"),
        finish_about="Pale island marble, the frieze on a blue ground.", stone={"color": M_[0], "accent": M_[3], "pat": "ashlar"},
        rules=[{"parts": ["frieze ground"], "color": "#5e7690", "accent": "#546b84", "pat": "plaster"}, {"parts": figs, "pattern": "stone/marble", "palette": "statuary-white"}, {"parts": ["podium floor", "stair", "base step 1", "base step 2", "base step 3"], "surface": "floor", "pattern": "floors/flagstones", "palette": M_}, {"pattern": "stone/ashlar", "palette": M_}])
