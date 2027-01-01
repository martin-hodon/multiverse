# THE TORRE DE BELEM, Lisbon (Francisco de Arruda, 1514-19): the tower that guarded the Tagus, in the Manueline style.
#     python3 code/tools/archgen/belem.py
# MEASURED (Wikipedia): the tower about 12 m wide and 30 m high, four storeys over a cistern; a hexagonal bastion with seventeen gun embrasures, its
# casemate round a small open cloister (three pointed arches on the long sides, one on the short); the loggia of seven arches on the south of the second
# floor, double-arched balconies on the other three; St Vincent and St Michael in the corners; the royal arms between two armillary spheres; the shields
# of the Order of Christ for battlements; the chapel at the top behind its walk; the bartizans with their ribbed domes, a rhinoceros under one of them.
# ESTIMATED: the bastion's outline and height, the wall's thickness, the storeys (4.9 m each), all the openings' sizes, where the stair stands.
# NOT BUILT: the drawbridge's chains, the storerooms' partitions, the cistern under the ground floor, the furniture (there is none).
# THE FRAME: +x east, +z south (the river); the water at 0.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, op, at, ROUND, FLAT, POINTED, wall_at
from monument import Site, box
from meshkit import Mesh
from ravenna import rails
from statuary import statue, madonna, FACE_PZ, FACE_NZ

Q = math.pi / 2; S = Site("belem-tower", "Torre de Belem"); D, A = S.D, S.D.add
HEX = [(-10.5, -9.5), (10.5, -9.5), (15, 5), (8, 18), (-8, 18), (-15, 5)]
if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(HEX, HEX[1:] + HEX[:1])) > 0: HEX = HEX[::-1]
SPIN = 0.0                                                                  # (the stair's first step, so that it passes every floor at its open side)
LZ = ["#d5cab2", "#c8bca2", "#e2d9c4", "#a89d86"]                           # lioz, the limestone of Lisbon
C0, T1, ST = 2.3, 7.2, 4.9; F = [C0 + ST * i for i in range(6)]          # casemate; Governor, King, Audience, Chapel and its walk, the roof
ZT, HW, WT = -14.0, 6.0, 2.0; IN = HW - WT; TB = 2.4
sx, sz, SR = -IN + 1.55, ZT - IN + 1.55, 1.53                               # the stair, in the north-west corner


def edge(a, b): L = math.dist(a, b); return L, ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
def torus(path, r=.14):                                                     # (an edge a run: one path round would be smoothed at its corners)
    return {"type": "sweep", "paths": [[[r4(v) for v in a], [r4(v) for v in b]] for a, b in zip(path, path[1:] + path[:1])], "profile": [[r4(r * math.cos(math.pi * k / 4)), r4(r * math.sin(math.pi * k / 4))] for k in range(8)], "step": 60.0}
def square(h, y, zc=ZT): return [(-h, y, zc - h), (h, y, zc - h), (h, y, zc + h), (-h, y, zc + h)]


# ---- the river, the quay and the way in
A("water", box(150, 130, .6, [at(0, -.55, -10)]), about="the Tagus")
A("quay", box(150, 30, 1.2, [at(0, -.75, -61)]), about="the river's bank, reclaimed since: the tower stood on an islet")
A("islet", {"type": "prism", "plan": {"points": [[r4(x * 1.16), r4((z - 3) * 1.13 + 3)] for x, z in HEX]}, "height": 1.0, "flatRoof": True, "at": [at(0, -.55, 0)]}, about="the slab it stands on, just out of the water")
A("islet north", box(17, 14, 1.0, [at(0, -.55, -15.5)]))
bx = 7.7
way = [(-46.5, .3), (-46.5, .45), (-9.6, C0), (-9.6, C0 - .45), (-45, .0)]
A("bridge", {"type": "screen", "outline": [[r4(-z), r4(y)] for z, y in way][::-1], "t": 1.9, "at": [at(bx + .95, 0, 0, Q)], "walked": True}, about="THE FOOTBRIDGE to the gate, ending in the drawbridge")
yb = lambda z: .45 + (z + 46.5) * (C0 - .45) / 36.9
A("bridge posts", box(.35, 1.7, 2.0, [at(bx, yb(z) - 2.3, z) for z in (-40, -34, -28, -22)]))
A("bridge rails", rails([[bx + s * .9, yb(z) - .05, z, bx + s * .9, yb(z) + 1.05, z] for s in (-1, 1) for z in range(-46, -11, 3)] + [[bx + s * .9, yb(-46) + 1.0, -46, bx + s * .9, yb(-13) + 1.0, -13] for s in (-1, 1)], .035))

# ---- the bastion
FACES = {}; order = list(zip(HEX, HEX[1:] + HEX[:1])); B0 = -.5; gun = 0
for i, (a, b) in enumerate(order):
    L, d = edge(a, b); n = 0
    if a[1] == b[1] and a[1] < 0:
        u = bx if d[0] > 0 else -bx; FACES[str(i)] = [op(u, 1.5, C0 - B0, C0 - B0 + 2.1, ROUND, glass=False), op(0, 1.3, C0 - B0, C0 - B0 + 2.0, ROUND, glass=False)]; GATE = i
    else:
        n = 3 if a[1] == b[1] or 18 in (a[1], b[1]) else 4; gun += n; g = (L - 5.4) / (n - 1) if n > 1 else 0
        FACES[str(i)] = [op(-L / 2 + 2.7 + g * k, 1.05, C0 - B0 + .75, C0 - B0 + 1.5, {"profile": "segmental", "rise": .3}, glass=False) for k in range(n)]
assert gun == 17, gun
pts = lambda P, dx=0, dz=0: {"points": [[r4(x - dx), r4(z - dz)] for x, z in P]}
A("bastion wall", {"type": "enclosure", "plan": pts(HEX), "thickness": TB, "height": T1 - .5 - B0, "openings": [], "faces": FACES, "glass": False, "at": [at(0, B0, 0)]}, about="THE BASTION, six-sided, pushed out into the river: seventeen guns in its casemate")
def inset(P, k):
    c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); return [(c[0] + (x - c[0]) * k, c[1] + (z - c[1]) * k) for x, z in P]
A("casemate floor", {"type": "prism", "plan": pts(inset(HEX, .9)), "height": .4, "flatRoof": True, "walked": True, "at": [at(0, C0 - .4, 0)]}); A("casemate fill", {"type": "prism", "plan": pts(inset(HEX, .88)), "height": C0 - .3 - B0, "flatRoof": True, "at": [at(0, B0, 0)]})
CX, CZ, ZC = 6.4, 9.0, 3.5
A("cloister arcade", {"type": "enclosure", "plan": {"rect": [CX + 1.2, CZ + 1.2]}, "thickness": .6, "height": T1 - .5 - C0, "openings": [], "glass": False, "at": [at(0, C0, ZC)],
  "faces": {**{k: [op(q, 2.1, 0, 2.1, POINTED, glass=False) for q in (-3.0, 0, 3.0)] for k in "13"}, **{k: [op(0, 2.4, 0, 2.0, POINTED, glass=False)] for k in "02"}}}, about="THE SMALL CLOISTER, open to the sky, that let the powder smoke out")
hull = lambda z: (10.5 + 4.5 * (z + 9.5) / 14.5 if z < 5 else 15 - 7 * (z - 5) / 13) - TB - .1
for k, z in enumerate((-1.0, 2.0, 5.0, 8.0)):
    w = hull(z) - CX / 2 - .5
    A(f"casemate arches {k + 1}", {"type": "wall", "width": r4(w), "height": T1 - .5 - C0, "thickness": .7, "openings": [op(w / 2, w - 1.0, 0, max(1.9, 3.6 - (w - 1) * .5), {"profile": "segmental", "rise": r4(min(1.2, (w - 1) * .24))}, glass=False)],
      "at": [wall_at(s * (CX / 2 + .5 + w / 2), C0, z, 0, .7) for s in (-1, 1)]}, about="the arches that carry the terrace between the guns" if k == 0 else None)
A("casemate piers", box(.7, .7, T1 - .5 - C0, [at(s * 2.6, C0, z) for s in (-1, 1) for z in (10.9, 13.3)] + [at(s * 6.4, C0, -4.6) for s in (-1, 1)]))
T_ = lambda P: pts(P, 0, ZC)
A("terrace", {"type": "prism", "plan": {**T_(inset(HEX, .998)), "well": {"rect": [CX, CZ]}}, "height": .5, "flatRoof": True, "walked": True, "at": [at(0, T1 - .5, ZC)]}, about="the bastion's terrace, the second row of guns")
gx, gy = [], []
for i, (a, b) in enumerate(order):
    if i == GATE: continue
    L, d = edge(a, b); n = FACES[str(i)]
    for o in n:
        u = L / 2 + o["at"]; px, pz = a[0] + d[0] * u, a[1] + d[1] * u; gx.append(at(px * .9, C0, pz * .9 + .3, math.atan2(px, pz))); 
A("gun carriages", box(.62, 1.3, .55, [q for q in gx])); A("cannon", rails([[q[0] - .3 * math.sin(q[3]), C0 + .72, q[2] - .3 * math.cos(q[3]), q[0] + 1.5 * math.sin(q[3]), C0 + 1.05, q[2] + 1.5 * math.cos(q[3])] for q in gx], .17), about="a gun at each embrasure")
A("bastion rope", torus([(x * 1.0, T1 - .75, z) for x, z in HEX], .17), about="THE STONE ROPE knotted round tower and bastion"); A("bastion rope low", torus([(x, 1.7, z) for x, z in HEX], .17)); A("terrace moulding", torus([(x, T1 + .02, z) for x, z in HEX], .2))

# ---- the shields of the Order of Christ, for battlements
def shield():
    M = Mesh(); w, h = .52, 1.3; o = [(-w, h), (-w, .45), (-w * .8, .16), (-w * .4, .03), (0, 0), (w * .4, .03), (w * .8, .16), (w, .45), (w, h)]
    return [[r4(x), r4(y)] for x, y in o]
CROSS = [(-.1, .2), (.1, .2), (.07, .62), (.4, .59), (.4, .83), (.07, .8), (.1, 1.18), (-.1, 1.18), (-.07, .8), (-.4, .83), (-.4, .59), (-.07, .62)]
def battlement(nm, runs, y, gap=1.18, skip=1.35, about=None):
    P = []; low = {}
    for a, b in runs:
        L, d = edge(a, b); n = max(1, int((L - 2 * skip) / gap)); yaw = math.atan2(-d[1], d[0])
        low.setdefault(r4(L - 2 * skip + .7), []).append(at((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2, yaw))
        for i in range(n): u = skip + (L - 2 * skip) * (i + .5) / n; P.append((a[0] + d[0] * u, a[1] + d[1] * u, yaw))
    for i, (w, q) in enumerate(low.items()): A(f"{nm} parapet {i + 1}", box(w, .2, .5, q))
    A(f"{nm} shields", {"type": "screen", "outline": shield(), "t": .3, "at": [at(x + .15 * math.sin(w), y, z + .15 * math.cos(w), w) for x, z, w in P]}, about=about)
    A(f"{nm} crosses", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in CROSS], "t": .4, "at": [at(x + .2 * math.sin(w), y, z + .2 * math.cos(w), w) for x, z, w in P]})
ins = inset(HEX, .985)
battlement("terrace", [(a, b) for i, (a, b) in enumerate(zip(ins, ins[1:] + ins[:1])) if i != GATE], T1 - .02, about="THE BATTLEMENTS: shields with the cross of the Order of Christ, whose governor King Manuel was")
A("gate parapets", box(4.0, .35, 1.25, [at(s * 8.2, T1 - .02, -9.2) for s in (-1, 1)]))

# ---- the bartizans
def bartizan(nm, places, r=1.15, h=2.5, drop=2.6, about=None):
    """places: (x, y, z, yaw of the way in)"""
    A(f"{nm} corbels", {"type": "column", "radius": .22, "height": drop, "sides": 12, "taper": r4((r + .12) / .22), "at": [at(x, y - drop - .02, z) for x, y, z, w in places]}, about=about)
    A(f"{nm} floors", {"type": "prism", "plan": {"sides": 12, "radius": r4(r + .1)}, "height": .3, "flatRoof": True, "at": [at(x, y - .3, z) for x, y, z, w in places]})
    A(f"{nm} walls", {"type": "enclosure", "plan": {"sides": 12, "radius": r}, "thickness": .2, "height": h, "openings": [], "glass": False, "at": [at(*p) for p in places],
      "faces": {**({"11": [op(0, r * .46, 0, 1.75, ROUND, glass=False)]} if h > 2 else {}), **{k: [op(0, r * .18, h * .4, h * .64, ROUND, glass=False)] for k in "258"}}})
    A(f"{nm} ropes", {"type": "column", "radius": r4(r + .1), "height": .16, "sides": 12, "at": [at(x, y + q, z) for x, y, z, w in places for q in (-.2, h - .12)]})
    A(f"{nm} domes", {"type": "dome", "radius": r4(r + .05), "thickness": 0, "sides": 16, "head": {"profile": "pointed", "spread": .35}, "at": [at(x, y + h, z, w) for x, y, z, w in places]}); A(f"{nm} dome ribs", {"type": "ribs", "on": f"{nm} domes", "count": 16, "width": .13, "depth": .1})
    A(f"{nm} finials", {"type": "column", "radius": .13, "height": .75, "sides": 8, "taper": .3, "at": [at(x, y + h + r * 1.05 - .06, z) for x, y, z, w in places]})
inw = lambda x, z, cx=0, cz=ZC: math.atan2(cx - x, cz - z)
bartizan("bastion turrets", [(x * .985, T1, z * .985, inw(x, z)) for x, z in HEX], about="THE BARTIZANS: round watch turrets under ribbed domes, that Arruda had seen in Morocco")
bartizan("tower turrets", [(sg * 6.35, F[4], ZT + tg * 6.35, inw(sg, tg, 0, 0)) for sg in (-1, 1) for tg in (-1, 1)], 1.05, 2.5, 2.4)
bartizan("roof turrets", [(sg * 4.75, F[5], ZT + tg * 4.75, inw(sg, tg, 0, 0)) for sg in (-1, 1) for tg in (-1, 1)], .62, 1.5, 1.4)

# ---- the tower
def win(a=0, w=1.0, sill=1.1, spr=2.3): return [op(a, w, sill, spr, ROUND)]
twin = [op(q, .8, .95, 2.3, ROUND) for q in (-.55, .55)]
tiers = lambda *f: [{"h": h, "openings": o} for h, o in f]
dr = lambda w=1.3, a=0: op(a, w, 0, 2.05, ROUND, glass=False)
A("tower base", box(2 * HW, 2 * HW, C0 - B0, [at(0, B0, ZT)]), about="the foot of the tower, a cistern in it")
A("tower", {"type": "enclosure", "plan": {"rect": [2 * HW, 2 * HW]}, "thickness": WT, "height": F[4] - .3 - C0, "at": [at(0, C0, ZT)],
  "tiers": tiers((ST, []), (ST, win()), (ST, []), (ST - .3, twin)),
  "faces": {"0": tiers((ST, [dr()]), (ST, [dr(1.4)]), (ST, [dr(1.3, q) for q in (-2.6, 0, 2.6)]), (ST - .3, twin)), **{k: tiers((ST, []), (ST, win(0 if k != "3" else 1.6)), (ST, [dr(1.3, {"1": 0, "2": -1.6, "3": 1.6}[k])]), (ST - .3, [{**o, "at": o["at"] + {"1": 0, "2": -1.6, "3": 1.6}[k]} for o in twin])) for k in "123"}}},
  about="THE TOWER: a guardroom, the GOVERNOR'S HALL, the KING'S HALL behind its loggia, the AUDIENCE HALL")
hx, hz = sx + 1.5, sz + 1.5                                                  # the stairwell's corner: x -4 .. hx, z ZT-4 .. hz
for i, nm in ((1, "Governor's hall"), (2, "King's hall"), (3, "Audience hall")): D.slabs(f"{nm} floor", [(hx, ZT - IN - .3, IN + .3, ZT + IN + .3), (-IN - .3, hz, hx, ZT + IN + .3)], y=F[i] - .3, h=.3)
D.slabs("chapel floor", [(hx, ZT - 6.75, 6.75, ZT + 6.75), (-6.75, hz, hx, ZT + 6.75), (-6.75, ZT - 6.75, hx, ZT - IN), (-6.75, ZT - IN, -IN, hz)], y=F[4] - .3, h=.3)
D.slabs("roof", [(hx, ZT - 5.1, 5.1, ZT + 5.1), (-5.1, hz, hx, ZT + 5.1), (-5.1, ZT - 5.1, hx, ZT - IN), (-5.1, ZT - IN, -IN, hz)], y=F[5] - .3, h=.3)
A("stair", {"type": "spiral-stair", "radius": SR, "newel": .16, "turn": r4(360 / 26), "top": r4(F[5] - C0), "rise": r4(ST / 26), "soffit": .2, "landing": 0, "hand": "right", "at": [at(sx, C0, sz, SPIN)]}, about="THE STAIR, winding from the guns to the roof")
A("stair rails", rails([[hx - .04, F[i] - .02, z, hx - .04, F[i] + 1.0, z] for i in range(1, 6) for z in (ZT - IN + .1, ZT - IN + 1.0)] + [[hx - .04, F[i] + 1.0, ZT - IN + .06, hx - .04, F[i] + 1.0, ZT - IN + 1.04] for i in range(1, 6)], .03))
for i in (1, 2, 3): A(f"beams {i}", box(.26, 2 * IN + .2, .32, [at(hx + .5 + (IN - hx - .8) * k / 4, F[i + 1] - .6, ZT) for k in range(5)]), about="the timber ceilings" if i == 1 else None)

for q, y in enumerate((F[1] - .05, F[2] - .35, F[3] - .35)): A(f"tower rope {q + 1}", torus(square(HW + .02, y), .15))
A("tower knots", rails([[sg * .5, F[1] + 3.2, ZT + 6.05, -sg * .5, F[1] + 4.0, ZT + 6.05] for sg in (-1, 1)], .09), about="the rope tied in a knot over the door")

# the balconies: the loggia of seven arches on the south, two arches on the other three
def balcony(nm, yaw, u, W, n, out, about=None):
    c, s = math.cos(yaw), math.sin(yaw); y = F[2]; P = lambda a, o, h, w=0: at(a * c + o * s, h, ZT - a * s + o * c, yaw + w); f = HW
    A(f"{nm} floor", box(W, out + .3, .3, [P(u, f + out / 2 - .15, y - .3)], walked=True))
    m = max(3, round(W / 1.05)); A(f"{nm} corbels", {"type": "screen", "outline": [[0, 0], [0, 1.1], [out, 1.1], [out, .75], [out * .62, .62], [out * .55, .32], [out * .2, .22]], "t": .32, "at": [P(u - W / 2 + .3 + (W - .6) * k / (m - 1) - .16, f - .02, y - 1.38, -Q) for k in range(m)]})
    g = (W - .3) / n; A(f"{nm} front", {"type": "wall", "width": W, "height": 3.1, "thickness": .24, "openings": [op(.15 + g * (k + .5), g - .24, .95, 2.05, ROUND, glass=False) for k in range(n)], "at": [P(u, f + out, y)]}, about=about)
    A(f"{nm} sides", {"type": "wall", "width": r4(out - .2), "height": 3.1, "thickness": .24, "openings": [op((out - .2) / 2, min(.75, out - .5), .95, 2.05, ROUND, glass=False)], "at": [P(u + sg * (W / 2 - (0 if sg > 0 else 0)), f + (out - .2) / 2, y, sg * Q) for sg in (-1, 1)]})
    A(f"{nm} balusters", rails([[*P(u - W / 2 + .3 + (W - .6) * k / (n * 5), f + out - .12, y)[:3], *P(u - W / 2 + .3 + (W - .6) * k / (n * 5), f + out - .12, y + .95)[:3]] for k in range(n * 5 + 1)], .05))
    A(f"{nm} roof", {"type": "roof", "form": "shed", "width": r4(out + .35), "length": r4(W + .5), "pitch": 26, "overhang": 0, "at": [P(u, f + (out + .35) / 2 - .02, y + 3.08, Q)]})
balcony("loggia", 0, 0, 10.4, 7, 1.5, about="THE LOGGIA of the King's Hall: seven round arches on heavy corbels over the river, Venice's in Lisbon")
balcony("east balcony", Q, 0, 3.0, 2, 1.0); balcony("north balcony", math.pi, -1.6, 3.0, 2, 1.0); balcony("west balcony", -Q, 1.6, 3.0, 2, 1.0)

# the royal arms between two armillary spheres
def sphere(cx, cy, cz, r, w=.05):
    out = []; N = 18
    for ax in range(4):
        for i in range(N):
            def p(t):
                a, b = r * math.cos(t), r * math.sin(t); q = {0: (a, b, 0), 1: (0, a, b), 2: (a, 0, b), 3: (a, b * .4, b * .917)}[ax]; return (cx + q[0], cy + q[1], cz + q[2])
            out.append([*p(2 * math.pi * i / N), *p(2 * math.pi * (i + 1) / N)])
    return out + [[cx, cy - r * 1.25, cz, cx, cy + r * 1.3, cz]]
zf = ZT + HW; ya = F[3] + 1.0
A("armillary spheres", rails([b for s in (-1, 1) for b in sphere(s * 3.4, ya + 1.2, zf + .2, .75)], .055), about="King Manuel's armillary spheres, his device, for the ships that found the way round the world")
arms = [[-.95, 2.3], [-.95, .9], [-.7, .35], [0, 0], [.7, .35], [.95, .9], [.95, 2.3]]
A("royal arms", {"type": "screen", "outline": arms, "t": .3, "at": [at(0, ya + 2.9 - 2.35 + .5, zf + .32)]}, about="THE ROYAL ARMS of Portugal over the loggia"); A("royal arms inner", {"type": "screen", "outline": [[r4(x * .6), r4(y * .6 + .55)] for x, y in arms], "t": .4, "at": [at(0, ya + 1.05, zf + .42)]})
A("royal crown", {"type": "screen", "outline": [[-.75, 0], [.75, 0], [.95, .75], [.5, .4], [.28, .85], [0, .45], [-.28, .85], [-.5, .4], [-.95, .75]], "t": .3, "at": [at(0, ya + 3.4, zf + .32)]})
for nm, sg, kw in (("St Vincent", 1, dict(kind="man", pose="offering", hold={"R": "items/tools/palm-frond"})), ("St Michael", -1, dict(kind="man", pose="aloft", wings="folded", hold={"R": "items/weapons/sword"}))):
    A(nm, statue((sg * 5.3, F[2] + .3, ZT - 6.28), style="gothic", stone="limestone", scale=1.0, seed=16 + sg, face=FACE_NZ, **kw), about=f"{nm}, at the north {'east' if sg > 0 else 'west'} corner")
A("saints' corbels", {"type": "column", "radius": .12, "height": .9, "sides": 8, "taper": 3.4, "at": [at(s * 5.3, F[2] - .6, ZT - 6.25) for s in (-1, 1)]}); A("saints' canopies", {"type": "column", "radius": .42, "height": .9, "sides": 8, "taper": .1, "at": [at(s * 5.3, F[2] + 2.35, ZT - 6.2) for s in (-1, 1)]})

# the walk, the chapel, the roof
A("walk corbels", box(.35, .8, .7, [at(*q) for k in range(10) for q in ((-5.2 + 10.4 * k / 9, F[4] - .98, ZT + 6.3), (-5.2 + 10.4 * k / 9, F[4] - .98, ZT - 6.3))] + [at(s * 6.3, F[4] - .98, ZT - 5.2 + 10.4 * k / 9, Q) for k in range(10) for s in (-1, 1)]))
A("walk moulding", torus(square(6.75, F[4] - .12), .16)); sq = lambda h: [((-h, ZT - h), (h, ZT - h)), ((h, ZT - h), (h, ZT + h)), ((h, ZT + h), (-h, ZT + h)), ((-h, ZT + h), (-h, ZT - h))]
battlement("walk", sq(6.55), F[4] - .02, skip=1.25)
A("chapel", {"type": "enclosure", "plan": {"rect": [9.8, 9.8]}, "thickness": .9, "height": ST - .3, "openings": [], "at": [at(0, F[4], ZT)], "faces": {"0": [dr(1.2, 1.2)], "1": [op(0, 1.1, 1.0, 2.3, ROUND)], "2": [dr(1.2, -1.4)], "3": [op(1.6, .7, 1.2, 2.3, ROUND)]}}, about="THE CHAPEL, set back behind the walk")
vx0, vx1 = hx + .1, IN + .02
A("chapel vault", {"type": "groin", "width": r4(vx1 - vx0), "length": 4.0, "springing": 2.0, "across": {"profile": "segmental", "rise": 2.0}, "along": {"profile": "segmental", "rise": 2.0}, "top": ST - .34, "at": [at((vx0 + vx1) / 2, F[4], ZT + s * 2.0) for s in (-1, 1)]}, about="its rib vault, in two bays")
A("chapel ribs", {"type": "ribs", "on": "chapel vault", "width": .2, "depth": .16}); A("chapel piers", box(.3, .3, 2.05, [at(vx0 + .05, F[4], ZT + z) for z in (0, 3.9)])); A("chapel altar", box(.8, 1.9, 1.0, [at(3.4, F[4], ZT)])); A("chapel cross", rails([[3.65, F[4] + 1.0, ZT, 3.65, F[4] + 1.75, ZT], [3.65, F[4] + 1.5, ZT - .22, 3.65, F[4] + 1.5, ZT + .22]], .03))
A("roof moulding", torus(square(5.1, F[5] - .12), .15))
mr = [(-3.6 + 1.2 * k) for k in range(7)]; mp = [at(q, F[5] - .02, ZT + s * 4.85) for q in mr for s in (-1, 1)] + [at(s * 4.85, F[5] - .02, ZT + q, Q) for q in mr for s in (-1, 1)]
A("roof parapet", box(9.0, .3, .55, [at(0, F[5] - .02, ZT + s * 4.85) for s in (-1, 1)] + [at(s * 4.85, F[5] - .02, ZT, Q) for s in (-1, 1)])); A("roof merlons", box(.62, .32, .75, [[q[0], r4(q[1] + .5), *q[2:]] for q in mp])); A("roof merlon caps", {"type": "roof", "form": "pyramid", "width": .74, "length": .44, "pitch": 55, "overhang": 0, "at": [[q[0], r4(q[1] + 1.24), *q[2:]] for q in mp]}, about="the merlons with their little pyramids")

# the cloister's parapet, its columns, Our Lady; the gate; the rhinoceros
A("cloister parapet", {"type": "enclosure", "plan": {"rect": [CX + .5, CZ + .5]}, "thickness": .22, "height": 1.0, "openings": [], "at": [at(0, T1 - .02, ZC)]}, about="the parapet round the cloister's well, crosses of Christ on it")
cp = [at(s * (CX / 2 + .14), T1, ZC + t * (CZ / 2 + .14)) for s in (-1, 1) for t in (-1, 0, 1)]
A("cloister crosses", {"type": "screen", "outline": [[r4(a * .8), r4(b * .8)] for a, b in CROSS], "t": .32, "at": [at((-2.4 + 1.2 * k), T1 + .0, ZC + s * (CZ / 2 + .14) + .16) for k in range(5) for s in (-1, 1)] + [at(s * (CX / 2 + .14) + .16, T1 + .0, ZC - 3.6 + 1.2 * k, Q) for k in range(7) for s in (-1, 1)]})
A("cloister columns", {"type": "column", "radius": .16, "height": 2.5, "sides": 8, "at": cp}); A("cloister spheres", rails([b for q in cp for b in sphere(q[0], T1 + 2.86, q[2], .32)], .03))
zv = ZC + CZ / 2 + .75
A("Our Lady's pedestal", {"type": "prism", "plan": {"sides": 8, "radius": .62}, "height": 1.35, "flatRoof": True, "at": [at(0, T1 - .02, zv)]});
for k, v in madonna((0, T1 + 1.33, zv), scale=1.0, face=FACE_PZ, stone="limestone", seed=5, style="gothic", prefix="Our Lady").items(): A(k, v, about="OUR LADY OF GOOD SUCCESS, of the Safe Homecoming, looking out to sea" if k.endswith("Lady") or "0" in k else None)
A("Our Lady's posts", rails([[s * .5, T1, zv - .42, s * .5, T1 + 3.6, zv - .42] for s in (-1, 1)], .07)); A("Our Lady's canopy", {"type": "column", "radius": .66, "height": 1.7, "sides": 8, "taper": .06, "at": [at(0, T1 + 3.55, zv - .12)]}); D.slabs("Our Lady's back", [(-.62, zv - .55, .62, zv - .38)], y=T1, h=3.6)
A("gate arms", {"type": "screen", "outline": [[r4(x * .55), r4(y * .55)] for x, y in arms], "t": .2, "at": [at(bx, C0 + 3.15, -9.7, math.pi)]}, about="the royal arms over the gate"); A("gate columns", {"type": "column", "radius": .12, "height": 3.2, "sides": 8, "at": [at(bx + s * 1.0, C0 - .05, -9.62) for s in (-1, 1)]}); A("gate spheres", rails([b for s in (-1, 1) for b in sphere(bx + s * 1.0, C0 + 3.6, -9.66, .3)], .03))
def rhino():
    M = Mesh()
    def ball(cx, cy, cz, a, b, c, n=12, m=8): M.rings([[(cx + a * math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), cy + b * math.cos(math.pi * j / m), cz + c * math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n)) for i in range(n)] for j in range(m + 1)])
    ball(0, 0, 0, .42, .5, .75); ball(0, -.18, .62, .3, .33, .5); ball(0, -.3, 1.0, .2, .2, .22)
    for i in range(5): ball(0, .02 + .09 * i, 1.0 + .03 * i, .1 - .018 * i, .1, .1 - .018 * i, 8, 5)
    for s in (-1, 1): ball(s * .25, .32, .42, .07, .2, .06, 6, 5); ball(s * .26, -.05, .72, .05, .05, .05, 6, 5); ball(s * .28, -.55, .3, .13, .3, .15, 8, 5)
    return M
west = min(HEX, key=lambda p: p[0]); wy = math.atan2(west[0], west[1] - ZC)
M = rhino(); d = M.part() if hasattr(M, "part") else {"type": "mesh", "verts": [r4(v) for v in M.V], "faces": M.F}
A("rhinoceros", {**d, "at": [at(west[0] * .985 + .1, T1 - 2.75, west[1], wy)]}, about="THE RHINOCEROS under the western turret, worn by the weather: the Indian beast sent to King Manuel in 1515, the first in Europe since the Romans, that Duerer drew unseen")

for n in [f"tower turrets {k}" for k in ("corbels", "floors", "walls", "ropes", "domes", "dome ribs", "finials")]: D.build.remove(n); D.build.append(n)
for n in ("roof turrets corbels", "roof turrets floors", "roof turrets walls", "roof turrets ropes", "roof turrets domes", "roof turrets dome ribs", "roof turrets finials"): D.build.remove(n); D.build.append(n)   # (they hang on the roof)
S.write("TORRE DE BELEM, Lisbon (Francisco de Arruda, 1514-19), King Manuel's fort at the mouth of the Tagus; +z south, the river. MEASURED (Wikipedia): the tower about 12 m wide and 30 m high, four storeys, the bastion of six sides with "
        "seventeen embrasures, its casemate about a little cloister, the loggia of seven arches, the shields of the Order of Christ, the bartizans. ESTIMATED: the bastion's outline, wall thicknesses, storey heights, openings. NOT BUILT: the drawbridge's chains, the storerooms, the cistern.",
        [{"parts": ["water"], "color": "#3d6a7a", "accent": "#335c6b", "pat": "plaster"},
         {"parts": ["cannon", "bridge rails", "stair rails", "chapel cross"], "color": "#2c2e2f", "accent": "#1e2021", "pat": "metal"},
         {"parts": ["gun carriages", "beams 1", "beams 2", "beams 3"], "pattern": "timber/wood", "palette": "oak"},
         {"parts": ["bridge"], "pattern": "timber/boards", "palette": "larch"}, {"parts": ["bridge posts"], "pattern": "timber/wood", "palette": "larch"},
         {"parts": ["quay", "islet", "islet north"], "pattern": "stone/ashlar", "palette": "limestone"},
         {"parts": ["terrace crosses", "walk crosses", "cloister crosses"], "color": "#a8977a", "accent": "#8d7d63", "pat": "plaster"},
         {"parts": ["bastion rope", "bastion rope low", "terrace moulding", "tower rope 1", "tower rope 2", "tower rope 3", "tower knots", "walk moulding", "roof moulding"], "pattern": "stone/manueline band", "palette": LZ},
         {"parts": ["chapel vault", "rhinoceros", "royal arms", "royal arms inner", "royal crown", "armillary spheres", "cloister spheres", "gate spheres"], "color": "#d9cfb8", "accent": "#b9ae96", "pat": "plaster"},
         {"surface": "floor", "pattern": "floors/flagstones", "palette": LZ},
         {"surface": "roof", "pattern": "stone/ashlar fine", "palette": LZ},
         {"side": "in", "pattern": "stone/ashlar", "palette": LZ},
         {"pattern": "stone/ashlar", "palette": LZ}],
        {"color": "#d5cab2", "accent": "#b8ad95", "pat": "ashlar"}, era="1514-today", region="Portugal", facts={"height": {"value": 30, "src": "Wikipedia"}, "width": {"value": 12, "src": "Wikipedia"}, "embrasures": {"value": 17, "src": "Wikipedia"}})
