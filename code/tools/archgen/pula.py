# THE PULA ARENA, Istria (27 BC - AD 81): the only Roman amphitheatre whose outer wall still stands all the way round -- a shell of limestone with a green hollow in it.
#     python3 code/tools/archgen/pula.py
# MEASURED (Wikipedia): axes 132.45 by 105.10 m outside, the field 67.95 by 41.65 m; the wall 29.40 m high; two storeys of 72 arches and over them 64 rectangular openings; four towers
# set against the wall, each with two cisterns of scented water on top; the gates on the axes 4 m wide; seats for 23,000 in forty rows, resting on the slope; passages under the field, along
# its long axis. ESTIMATED: the storeys' heights, the wall's thickness (1.9 m), the towers' plan (8.6 by 3.4 m), what is left of the seats' substructures, the grass slope, the passage's sizes.
# CHANGED: the ground is level all round (the hill on its east side hides the lowest storey there). NOT BUILT: the towers' wooden stairs, the festival's stage and chairs, the museum's cases.
# THE FRAME: the long axis is x (+x the south-east gate, the town's); the sea side is +z.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at
from monument import Site, box
from passage_tombs import Skin
from ravenna import rails

S = Site("pula-arena", "Pula Arena"); D, A = S.D, S.D.add
AO, BO, CAV = 66.22, 52.55, 32.0; NE, NS = 13, 23; N = 2 * (NE + NS); assert N == 72
def layout(al): c = (AO - BO) / (1 + math.tan(al) - 1 / math.cos(al)); return c, c * math.tan(al), AO - c
def misfit(al): c, d, r1 = layout(al); K = math.hypot(c, d); return r1 * 2 * al / NE - (r1 + K) * (math.pi - 2 * al) / NS
lo, hi = math.radians(30), math.radians(60)
for _ in range(60): m = (lo + hi) / 2; lo, hi = (lo, m) if misfit(m) > 0 else (m, hi)
C_, D_, RO = (round(v, 3) for v in layout((lo + hi) / 2)); K = math.hypot(C_, D_); AL = math.atan2(D_, C_); BE = math.pi / 2 - AL
OVAL = {"c": C_, "d": D_, "ends": NE, "sides": NS}
ARCS = [(NE, 2 * AL / NE, math.pi / 2 - AL, (C_, 0), False), (NS, 2 * BE / NS, math.pi / 2 + AL, (0, D_), True), (NE, 2 * AL / NE, 3 * math.pi / 2 - AL, (-C_, 0), False), (NS, 2 * BE / NS, 3 * math.pi / 2 + AL, (0, -D_), True)]
def bay(k):
    g = (k + (NE - 1) // 2) % N
    for n, a, y0, C, side in ARCS:
        if g < n: return y0 + (g + .5) * a, a, C, side
        g -= n
def pt(k, s, f=0.0): y, a, C, side = bay(k); R = RO - s + (K if side else 0); y += f * a; return C[0] + R * math.sin(y), C[1] + R * math.cos(y), y
def ring(name, typ, s_in, s_out, **kw): d = {"type": typ, "oval": OVAL, "rInner": r4(RO - s_in), "rOuter": r4(RO - s_out)}; d.update({"polygon": True, "glass": False} if typ == "ring" else {}); about = kw.pop("about", None); d.update(kw); A(name, d, about=about)
ALLB = list(range(N)); GATES = [0, 18, 36, 54]                                    # the gates on the axes
T1 = [9, 26, 45, 62]                                                              # each tower covers bays t, t+1
TOW = [t + i for t in T1 for i in (0, 1)]; FREE = [k for k in ALLB if k not in TOW]; assert len(FREE) == 64
W = 1.9; Y = [0.0, 10.4, 19.8, 29.4]
bw = bay(18); BW = (RO + K - W / 2) * bw[1]
RD = {"profile": "semicircular"}

ring("ground", "ring", CAV + .02, 0, height=.3, y=-.3, solid=True, walked=True, about="the ground inside the wall")
ring("outer apron", "ring", 0.05, -9.0, height=.3, y=-.3, solid=True, walked=True, about="the ground round it")
# ---- the wall
ring("first storey", "ring", W, 0, height=Y[1], y=0, opening={"width": 3.55, "springing": 6.2, "head": RD, "glass": False}, at=ALLB, about="THE FIRST STOREY: seventy-two arches between flat pilasters")
ring("second storey", "ring", W, .12, height=r4(Y[2] - Y[1]), y=Y[1], opening={"width": 3.5, "sill": .95, "springing": 5.7, "head": RD, "glass": False}, at=FREE, about="THE SECOND, the same again")
ring("second storey at the towers", "ring", W, .12, height=r4(Y[2] - Y[1]), y=Y[1], opening={"width": 1.3, "sill": .02, "springing": 2.4, "head": RD, "glass": False}, at=TOW)
ring("attic", "ring", W - .3, .2, height=r4(Y[3] - Y[2]), y=Y[2], opening={"width": 2.2, "sill": 2.3, "springing": 5.6, "head": {"profile": "flat"}, "glass": False}, at=FREE, about="THE ATTIC, sixty-four square openings")
ring("attic at the towers", "ring", W - .3, .2, height=r4(Y[3] - Y[2]), y=Y[2], solid=True, at=TOW)
for i, (y, h, o) in enumerate(((Y[1] - .55, .6, .38), (Y[1] + .72, .24, .16), (Y[2] - .5, .55, .32), (Y[2] + 1.95, .3, .1), (Y[3] - .02, .55, .42), (-.02, .6, .22))): ring(f"cornice {i + 1}", "ring", .3, -o, height=h, y=r4(y), solid=True, at=ALLB if i not in (5,) else [k for k in ALLB if k not in GATES], **({"about": "the cornices, the top one pierced for the masts that carried the awnings"} if i == 0 else {}))
def pil(nm, y0, h, w, d, s0, about=None):
    P = [];
    for k in ALLB: x, z, a = pt(k, s0 - d / 2, .5); P.append(at(x, y0, z, a))
    A(nm, box(w, d, h, P), about=about)
pil("pilasters", .55, Y[1] - 1.7, 1.0, .5, .1, about="the pilasters between the arches"); pil("pilaster capitals", Y[1] - 1.17, .62, 1.3, .62, .12); pil("upper pilasters", Y[1] + .94, Y[2] - Y[1] - 1.9, .9, .42, .2); pil("upper capitals", Y[2] - .98, .5, 1.2, .55, .2)
imp = []
for k in ALLB:
    if k in GATES: continue
    for f in (-.39, .39): x, z, a = pt(k, W / 2, f); imp.append(at(x, 5.95, z, a))
A("impost stones", box(1.05, W + .3, .32, imp))
drain = [at(*(lambda q: (q[0], Y[3] + .5, q[1], q[2]))(pt(k, .0, f))) for k in ALLB for f in (-.25, .25)]
A("mast stones", box(.7, 1.0, .5, drain), about="the stone gutter at the top, with holes for the masts of the velarium")

# ---- the four towers
TW, TD = 8.6, 3.4
tp = []
for t in T1:
    a, b = pt(t, 0, .5), None; x, z, y = a; tp.append((x + math.sin(y) * (TD / 2 - .55), z + math.cos(y) * (TD / 2 - .55), y))
op = lambda q, w, s, p, h=RD: {"at": q, "width": w, "sill": s, "springing": p, "head": h, "glass": False}
flat = {"profile": "flat"}
lat = [op(q, 1.0, 1.6, 6.6, flat) for q in (-2.6, 0, 2.6)]
front = [{"h": Y[1], "openings": [op(-2.4, 1.5, 0, 3.0), op(2.4, 1.5, 0, 3.0)]}, {"h": r4(Y[2] - Y[1]), "openings": [op(q, 1.5, 1.4, 5.6) for q in (-2.3, 2.3)]}, {"openings": lat}]
back = [{"h": Y[1], "openings": [op(q, 1.4, 0, 3.0) for q in (-2.3, 2.3)]}, {"h": r4(Y[2] - Y[1]), "openings": [op(q, 1.3, 0, 2.4) for q in (-2.6, 2.6)]}, {"openings": []}]
A("towers", {"type": "enclosure", "plan": {"rect": [TW, TD]}, "thickness": .7, "height": Y[3], "tiers": [{"h": Y[1], "openings": []}, {"h": r4(Y[2] - Y[1]), "openings": []}, {"openings": []}], "faces": {"0": front, "2": back}, "at": [at(x, 0, z, y) for x, z, y in tp]},
  about="THE FOUR TOWERS, found on no other amphitheatre: they once held wooden stairs, and on top two cisterns each, whose scented water was sprinkled on the crowd")
A("tower lattices", rails([[x + math.cos(y) * (q + u) + math.sin(y) * (TD / 2 - .35), Y[2] + 1.6, z - math.sin(y) * (q + u) + math.cos(y) * (TD / 2 - .35), x + math.cos(y) * (q + u) + math.sin(y) * (TD / 2 - .35), Y[2] + 6.6, z - math.sin(y) * (q + u) + math.cos(y) * (TD / 2 - .35)] for x, z, y in tp for q in (-2.6, 0, 2.6) for u in (-.3, 0, .3)]
  + [[x + math.cos(y) * (q - .5) + math.sin(y) * (TD / 2 - .35), Y[2] + 1.6 + 1.0 * j, z - math.sin(y) * (q - .5) + math.cos(y) * (TD / 2 - .35), x + math.cos(y) * (q + .5) + math.sin(y) * (TD / 2 - .35), Y[2] + 1.6 + 1.0 * j, z - math.sin(y) * (q + .5) + math.cos(y) * (TD / 2 - .35)] for x, z, y in tp for q in (-2.6, 0, 2.6) for j in range(1, 5)], .07), about="stone lattices in their windows")
A("tower floors", box(TW - 1.2, TD - 1.2, .4, [at(x, h - .4, z, y) for x, z, y in tp for h in (Y[2] + .2, Y[3] - .3)]))
A("cisterns", box(3.4, TD - .4, 1.0, [at(x + s * 2.1 * math.cos(y), Y[3] + .0, z - s * 2.1 * math.sin(y), y) for x, z, y in tp for s in (-1, 1)]), about="the cisterns")

# ---- the hollow: grass over the slope the seats lay on, stone rows laid again on the sea side, stumps of the vaults that carried the upper rows
SEAT = [k for k in ALLB if 45 < k < 63 and k != 54]; HILL = [k for k in ALLB if k not in SEAT and k not in GATES]
RUN = .74; n = 20; s0 = CAV - 1.6
base = dict(run=RUN, rising="out", base=0, steps=n, solid=True)
ring("podium", "ring", CAV, CAV - .55, height=1.5, y=0, solid=True, at=[k for k in ALLB if k not in GATES], about="the wall round the field")
ring("podium walk", "ring", CAV - .5, s0 - .02, height=1.0, y=0, solid=True, walked=True, at=[k for k in ALLB if k not in GATES])
ring("stone rows", "steps", s0, r4(s0 - n * RUN), run=RUN, rising="out", base=0, first=1.42, top=r4(1.42 + .42 * (n - 1)), steps=n, at=SEAT, about="THE ROWS laid again in stone on the sea side; forty of them once held 23,000")
ring("grass terraces", "steps", s0, r4(s0 - 12 * 1.2), run=1.2, rising="out", base=0, first=1.3, top=r4(1.3 + .36 * 11), steps=12, at=HILL, about="the slope they lay on, under grass")
wl = []
for k in HILL + SEAT:
    if k % 3 == 1:
        x, z, a = pt(k, 9.0); wl.append((at(x, 0, z, a), 2.6 + 1.9 * abs(math.sin(k * 2.3))))
for i in range(4): A(f"substructure stumps {i + 1}", box(1.3, 3.8, 2.6 + .7 * i, [p for j, (p, h) in enumerate(wl) if j % 4 == i]), about="the piers that carried the upper rows, broken off; their stone went into Venice's and Pula's houses" if i == 0 else None)
gs = []
for k in GATES:
    for s in (-1, 1): x, z, a = pt(k, CAV / 2 + 7.0); q = bay(k); gs.append(at(x + s * 2.35 * math.cos(a), 0, z - s * 2.35 * math.sin(a), a))
A("gate walls", box(.7, 17.5, 2.6, gs), about="the walls of the ways in, on the axes")

# ---- the field and the passage under it
E = [pt(k, CAV - .02, -.5 + j / 3)[:2] for k in ALLB for j in range(3)]
def clip(P, a, b, c):                                                             # the part of P where a x + b z <= c
    out = []
    for p, q in zip(P, P[1:] + P[:1]):
        dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 0: out.append(p)
        if dp * dq < 0: t = dp / (dp - dq); out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out
def poly(name, P, y, h, **kw):
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0: P = P[::-1]
    about = kw.pop("about", None); A(name, {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "height": h, "flatRoof": True, "walked": True, "at": [at(0, y, 0)], **kw}, about=about)
HW, DP = 2.0, 4.4; nst = 23; FL = nst * .3; xs = 27.0                              # the stair holes: x xs - FL .. xs at either end
poly("field north", clip(E, 0, 1, -HW), -.3, .3, about="THE FIELD, 67.95 by 41.65 m"); poly("field south", clip(E, 0, -1, -HW), -.3, .3)
mid = clip(clip(E, 0, 1, HW), 0, -1, HW); poly("field middle", clip(clip(mid, 1, 0, xs - FL), -1, 0, xs - FL), -.3, .3); poly("field east", clip(mid, -1, 0, -xs), -.3, .3); poly("field west", clip(mid, 1, 0, -xs), -.3, .3)
for s, nm in ((1, "east"), (-1, "west")):
    A(f"stair {nm}", {"type": "flight", "width": 2 * HW, "run": .3, "rise": r4(DP / nst), "base": -DP, "top": 0, "landing": 0, "soffit": .3, "at": [at(s * (xs - FL), 0, s * HW, 0 if s > 0 else math.pi)]}, about="the way down to the passage where beasts and scenery waited" if s > 0 else None)
A("passage floor", box(2 * xs + .4, 2 * HW + .6, .3, [at(0, -DP - .3, 0)], walked=True), about="THE PASSAGE UNDER THE FIELD, now a cellar of oil presses and jars")
A("passage walls", box(2 * xs + 1.2, .6, DP - .02, [at(0, -DP, s * (HW + .3)) for s in (-1, 1)])); A("passage ends", box(.6, 2 * HW, DP - .32, [at(s * (xs + .3), -DP, 0) for s in (-1, 1)]))
V = Skin(); L = xs - FL; k = 12
for i in range(k):
    a, b = math.pi * i / k, math.pi * (i + 1) / k; f = lambda t: (-HW * math.cos(t), -DP + 2.5 + 1.55 * math.sin(t)); (z0, y0), (z1, y1) = f(a), f(b)
    V.poly((-L, y0, z0), (L, y0, z0), (L, y1, z1), (-L, y1, z1))
A("passage vault", V.part()); rb = Skin()
A("rib arches", {"type": "wall", "width": 2 * HW, "height": 4.05, "thickness": .5, "openings": [{"at": HW, "width": 3.3, "sill": 0, "springing": 2.3, "head": {"profile": "segmental", "rise": 1.2}, "glass": False}], "at": [at(x + .25, -DP, 0, math.pi / 2) for x in (-L + .3, -L / 2, 0, L / 2, L - .3)]})
jars = [(x, s * 1.45) for i, x in enumerate([-17 + 1.1 * q for q in range(32)]) for s in (-1, 1) if (i // 4) % 2 == (s > 0)]
A("amphorae", {"type": "loft", "axis": "y", "sides": 10, "smooth": 2, "sections": [{"s": q, "u": 0, "v": 0, "a": a, "b": a, "n": 2} for q, a in ((0, .05), (.12, .1), (.45, .2), (.7, .21), (.84, .1), (1.0, .07), (1.06, .1))], "at": [at(x, -DP - .01, z, x) for x, z in jars]}, about="wine and oil jars from Istria's estates")
A("press beds", {"type": "column", "radius": .85, "height": .55, "sides": 18, "at": [at(x, -DP, 0) for x in (-7.5, 7.5)]}, about="an oil press's stone bed"); A("press stones", {"type": "column", "radius": .42, "height": .8, "sides": 16, "at": [at(x, -DP + .53, 0) for x in (-7.5, 7.5)]})

S.write("THE PULA ARENA, Istria (27 BC - AD 81), as it stands: the whole outer wall, the seats gone. +x the long axis, +z the sea. MEASURED (Wikipedia): 132.45 by 105.10 m, the field 67.95 by 41.65, 29.40 m high, two storeys of 72 arches, 64 square openings above, four towers with cisterns, the passage under the field. "
        "ESTIMATED: storey heights, thicknesses, the towers' plans, the stumps and the slope. CHANGED: level ground all round. NOT BUILT: the towers' wooden stairs, the stage, the museum's cases.",
        [{"parts": ["grass terraces"], "pattern": "materials/grass", "palette": "andes-slope"}, {"parts": ["field north", "field south", "field middle", "field east", "field west"], "pattern": "stone/sand", "palette": "sandstone"}, {"parts": ["ground", "outer apron"], "pattern": "materials/grass", "palette": "andes-slope"},
         {"parts": ["amphorae"], "color": "#b5714a", "accent": "#995c3a", "pat": "plaster"}, {"parts": ["substructure stumps 1", "substructure stumps 2", "substructure stumps 3", "substructure stumps 4", "gate walls", "passage walls", "passage ends", "passage vault"], "pattern": "stone/rubble", "palette": "limestone"},
         {"parts": ["passage floor"], "pattern": "floors/flagstones", "palette": "limestone"}, {"pattern": "stone/ashlar", "palette": ["#d5cbb5", "#c6bba3", "#e2dac8", "#a79c84"], "scale": 1.2}],
        {"color": "#d5cbb5", "accent": "#b3a88f", "pat": "ashlar"}, era="80", region="Croatia", facts={"length": {"value": 132.45, "src": "Wikipedia"}, "width": {"value": 105.1, "src": "Wikipedia"}, "height": {"value": 29.4, "src": "Wikipedia"}, "arches": {"value": 144, "src": "Wikipedia"}})
