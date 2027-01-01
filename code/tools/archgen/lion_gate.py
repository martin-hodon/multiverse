# THE LION GATE OF MYCENAE (c. 1250 BC): the oldest great sculpture of Europe over the door of Agamemnon's citadel; with it the bastion, the court before it and the
# ring of Grave Circle A just inside, where Schliemann found the gold masks.
#     python3 code/tools/archgen/lion_gate.py
# MEASURED (Wikipedia): the opening 3.10 m wide at the threshold and 2.78 under the lintel, 2.95 high; the lintel 4.5 by 2.0 by 0.8 m; the bastion 14.80 by 7.23 m; the court 15 by 7.23.
# WELL KNOWN: two lionesses, forepaws on a double altar, on either side of a column that tapers downward, four discs of beam ends over it, their heads (made apart) lost; the relieving
# triangle of stepping courses; Grave Circle A 27.5 m across, a double ring of upright slabs, six shaft graves in it, its entrance toward the gate. ESTIMATED: the walls' heights (up to 8 m), each block's
# size, the ground's rise. NOT BUILT: the doors, the walls beyond the first stretch, the houses, the palace. THE FRAME: one comes from +z; the gate's outer face at z = 0.
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at
from monument import Site, box, heightfield, lines
from meshkit import Mesh

S = Site("lion-gate", "Lion Gate of Mycenae"); D, A = S.D, S.D.add
R = random.Random(1250); GH = 2.95; W0, W1 = 1.55, 1.39; GD = 2.0
ground = lambda x, z: .02 + max(0.0, min(2.4, (18 - z) * .085)) if z > 0 else r4(1.55 + min(1.6, -z * .05))
GY = 1.55                                                                          # the threshold's height


def block(M, x0, x1, y0, y1, z0, z1, j=.05, c=.07):
    """a rough block: a box with its corners pushed about and its front edges worn back"""
    J = lambda: R.uniform(-j, j)
    P = lambda x, y, z: (x + J() * .6, y + J() * .4, z + J())
    ring = lambda y, k: [P(x0 + k, y, z0 + k), P(x1 - k, y, z0 + k), P(x1 - k, y, z1 - k), P(x0 + k, y, z1 - k)]
    M.rings([ring(y0, c), ring(y0 + c, 0), ring(y1 - c, 0), ring(y1, c)])


def wall(name, a, b, t, y0, tops, ch=(.75, 1.15), bw=(1.0, 2.3), about=None, skip=None):
    """a stretch of wall from a to b (x, z), t thick to its LEFT, in courses of rough blocks up to tops(u) (u along it); skip(u0, u1, y0, y1): left out"""
    M = Mesh(); L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); y = y0
    while y < max(tops(L * q / 20) for q in range(21)):
        h = R.uniform(*ch); u = -R.uniform(0, .8)
        while u < L:
            w = R.uniform(*bw); u0, u1 = max(0, u), min(L, u + w)
            if L - u1 < .45: u1 = L; w = L - u
            if u1 - u0 > .3 and y + h * .45 < tops((u0 + u1) / 2) and not (skip and skip(u0, u1, y, y + h)): block(M, u0 + .012, u1 - .012, y + .01, y + h - .01, -t, R.uniform(-.05, .05))
            u += w
        y += h
    M.V = [(a[0] + u * d[0] + z * -d[1], y, a[1] + u * d[1] + z * d[0]) for u, y, z in M.V]
    A(name, M.part(), about=about)


X, Z0, Z1 = 24.0, -46.0, 24.0
A("hill", heightfield(lines(-X, X, 1.6), lines(Z0, Z1, 1.4, 0.0), ground), about="the ramp up to the gate, the citadel's hill inside it")
D.first(["hill"])
# ---- the gate
def slab(name, pts, z0, z1, about=None, j=.0):
    M = Mesh(); M.rings([[(x, y, z0) for x, y in pts], [(x, y, z1) for x, y in pts]]); A(name, M.part(), about=about)
jw = 1.0
for s, nm in ((-1, "left"), (1, "right")): slab(f"jamb {nm}", [(s * W0, GY - .3), (s * (W0 + jw), GY - .3), (s * (W0 + jw), GY + GH), (s * W1, GY + GH)], -GD + .1, -.02, about="THE GATE: two upright monoliths, a threshold and a lintel of some twenty tonnes" if s < 0 else None)
slab("lintel", [(-2.62, GY + GH - .01), (2.62, GY + GH - .01), (2.62, GY + GH + .72), (1.2, GY + GH + .96), (0, GY + GH + 1.04), (-1.2, GY + GH + .96), (-2.62, GY + GH + .72)], -GD - .05, .06)
slab("threshold", [(-W0 - .5, GY - .4), (W0 + .5, GY - .4), (W0 + .5, GY + .06), (-W0 - .5, GY + .06)], -GD - .1, .25, about="the threshold, worn by carts")
LY = GY + GH + .96; TH = 3.35                                                        # the relief's foot, its height
# ---- the walls either side, their courses stepping in over the lintel to leave the triangle
def flank(nm, s):
    M = Mesh(); y = 0.6; top = lambda x: 9.4 - .12 * abs(x)
    while y < 9.2:
        h = R.uniform(.72, .95); inner = 2.6 if y < GY + GH + .55 else max(.0, 1.96 * (1 - (y + h * .5 - LY) / (TH + .25)))
        if y >= LY + TH - .1: inner = 0
        u = inner
        while u < 9.0:
            w = R.uniform(1.1, 2.0); e = min(9.0, u + w)
            if 9.0 - e < .5: e = 9.0
            if y + h * .5 < top(e): block(M, *(sorted((s * (u + .012), s * (e - .012)))), y + .01, y + h - .01, -2.6, R.uniform(-.04, .04), .035)
            u = e
        y += h
    A(nm, M.part(), about="the walls of conglomerate, sawn and hammered into courses, stepping in over the lintel to take the weight off it" if s < 0 else None)
flank("gate wall left", -1); flank("gate wall right", 1)
wall("east wall", (-3.68, 17.5), (-3.68, 0.0), 4.0, .0, lambda u: 4.75 + .22 * u - .5 * math.sin(u * .9), about="THE COURT before the gate: the citadel's wall on the left")
wall("bastion", (3.55, 0.0), (3.55, 14.8), 7.23, .0, lambda u: 8.0 - .16 * u + .4 * math.sin(u * 1.3), about="THE BASTION on the right, 14.80 m long: from it one struck the attacker's unshielded side")
wall("citadel wall west", (9.0, 0.0), (24.0, -4.5), 4.5, .4, lambda u: 6.8 - .15 * u + .5 * math.sin(u), ch=(.8, 1.3), bw=(1.2, 2.6), about="the CYCLOPEAN wall going on round the hill, that later Greeks said giants had built")
wall("inner wall left", (-1.95, -2.62), (-1.95, -6.5), 1.6, 1.0, lambda u: 5.4); wall("inner wall right", (2.3, -4.6), (2.3, -2.62), 1.4, 1.0, lambda u: 5.0); 

# ---- the relief
M = Mesh(); z = -.42
pt = [(-1.92, LY - .02), (1.92, LY - .02), (.34, LY + TH), (-.34, LY + TH)]
slab("relief slab", pt, -1.05, z, about="THE RELIEVING TRIANGLE, closed with a slab of grey limestone")
def ell(cx, cy, cz, a, b, c, tilt=0.0, n=14, m=8):
    ct, st = math.cos(tilt), math.sin(tilt); out = []
    for j in range(m + 1):
        t = math.pi * j / m; q = []
        for i in range(n): p = 2 * math.pi * i / n; x, y, w = a * math.sin(t) * math.cos(p), b * math.cos(t), c * math.sin(t) * math.sin(p); q.append((cx + x * ct - y * st, cy + x * st + y * ct, cz + w))
        out.append(q)
    M.rings(out)
def limb(pts, r0, r1, n=8):                                                         # a tapering limb through points, lying in the relief's plane
    out = []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = math.atan2(b[1] - a[1], b[0] - a[0]); r = r0 + (r1 - r0) * i / (len(pts) - 1)
        out.append([(x - math.sin(d) * r * math.cos(2 * math.pi * k / n), y + math.cos(d) * r * math.cos(2 * math.pi * k / n), z + .02 + r * .9 * math.sin(2 * math.pi * k / n)) for k in range(n)])
    M.rings(out)
for s in (-1, 1):                                                                   # the lionesses, rearing, hind paws on the ledge, forepaws on the altar
    f = lambda pts: [(s * x, LY + y) for x, y in pts]
    ell(s * 1.02, LY + 1.22, z + .02, .30, .74, .2, s * .42); ell(s * .74, LY + 1.76, z + .04, .3, .42, .23, s * .3); ell(s * 1.33, LY + .68, z + .03, .3, .36, .2, s * .3)
    limb(f([(.68, 1.98), (.6, 2.25), (.55, 2.42)]), .22, .17)                          # the neck, its top cut for the head
    limb(f([(.72, 1.62), (.5, 1.3), (.42, .98), (.3, .94)]), .14, .08); limb(f([(.86, 1.55), (.66, 1.2), (.56, .96), (.44, .93)]), .13, .08)
    limb(f([(1.36, .72), (1.5, .42), (1.32, .2), (1.34, .08), (1.16, .06)]), .19, .08); limb(f([(1.26, .6), (1.3, .32), (1.12, .14), (1.0, .07)]), .15, .07)
    limb(f([(1.5, .6), (1.68, .36), (1.72, .16), (1.6, .06)]), .06, .045)
for x0, x1, y0, y1, d in ((-.62, -.06, .0, .16, .2), (.06, .62, .0, .16, .2), (-.68, .68, .72, .9, .26), (-.34, .34, 2.18, 2.3, .22), (-.42, .42, 2.52, 2.66, .24)): M.rings([[(x0, LY + y, z - .05), (x1, LY + y, z - .05), (x1, LY + y, z + d), (x0, LY + y, z + d)] for y in (y0, y1)])
for s in (-1, 1): M.rings([[(s * .34 - w, LY + y, z - .05), (s * .34 + w, LY + y, z - .05), (s * .34 + w, LY + y, z + .16), (s * .34 - w, LY + y, z + .16)] for y, w in ((.14, .24), (.42, .13), (.74, .25))])   # the two altars, waisted
lathe = lambda prof: M.rings([[(r * math.cos(2 * math.pi * k / 14), LY + y, z + .04 + r * .85 * math.sin(2 * math.pi * k / 14)) for k in range(14)] for y, r in prof])
lathe([(.88, .13), (1.9, .185), (1.92, .24), (2.0, .27), (2.08, .22), (2.12, .25), (2.2, .25)])   # the column, wider at its head
for k in range(4): x = -.3 + .2 * k; M.rings([[(x + .09 * math.cos(2 * math.pi * i / 10), LY + 2.41 + .09 * math.sin(2 * math.pi * i / 10), zz) for i in range(10)] for zz in (z - .05, z + .2)])
A("lionesses", M.part(), about="THE LIONESSES, or the goddess's sphinxes: forepaws on an altar, a column between them, their heads -- of another stone, turned to whoever came -- long gone")

# ---- Grave Circle A
cx, cz, RC = 9.5, -24.0, 13.75; gy = lambda x, z: ground(x, z)
up, cap = [], []; n = 58; a_g = math.atan2(-cx + 3, 24 - 8.0)
for r in (RC, RC - 1.2):
    for k in range(n):
        a = 2 * math.pi * k / n
        if abs((a - a_g + math.pi) % (2 * math.pi) - math.pi) < .11: continue
        x, zz = cx + r * math.sin(a), cz + r * math.cos(a); up.append((x, zz, a, k))
for i in range(4): A(f"circle slabs {i + 1}", box(1.36 - .05 * i, .16, 1.75 + .08 * i, [at(x, r4(gy(x, q) - .45 - .08 * i), q, a) for j, (x, q, a, k) in enumerate(up) if j % 4 == i]), about="GRAVE CIRCLE A: two rings of upright slabs round the royal shaft graves of the 16th century BC" if i == 0 else None)
A("circle cover slabs", box(1.4, 1.5, .13, [at(cx + (RC - .6) * math.sin(a), gy(cx + (RC - .6) * math.sin(a), cz + (RC - .6) * math.cos(a)) + 1.28, cz + (RC - .6) * math.cos(a), a) for i, (x, q, a, k) in enumerate(c for c in up[: len(up) // 2] if c[3] % 9 < 5)]), about="the slabs that covered the ring, where they are left")
GR = [(-5.5, 4, 3.0, 3.5, .3), (1.5, 6, 2.2, 3.0, .1), (5.8, 1.5, 2.9, 3.4, -.2), (-1.0, -2.0, 4.1, 6.4, 1.4), (4.6, -6.0, 2.9, 6.0, 1.2), (-6.4, -5.0, 2.2, 3.4, .2)]
kerb = [];
for x, q, w, l, a in GR:
    for u, v, L, yw in ((w / 2, 0, l, 0), (-w / 2, 0, l, 0), (0, l / 2, w, math.pi / 2), (0, -l / 2, w, math.pi / 2)): px, pz = cx + x + u * math.cos(a) + v * math.sin(a), cz + q - u * math.sin(a) + v * math.cos(a); kerb.append((L, at(px, gy(px, pz) - .2, pz, a + yw)))
for i, L in enumerate(sorted({k[0] for k in kerb})): A(f"grave kerbs {i + 1}", box(.4, r4(L + .4), .5, [p for l, p in kerb if l == L]), about="THE SHAFT GRAVES, six of them, marked by their kerbs: nineteen people and fifteen kilos of gold lay in them" if i == 0 else None)
st = [(cx + x, cz + q + .2, a) for x, q, w, l, a in GR]
A("stelae", {"type": "screen", "outline": [[-.5, 0], [.5, 0], [.47, 1.45], [.2, 1.6], [-.2, 1.6], [-.47, 1.45]], "t": .16, "at": [at(x, gy(x, q) - .15, q, a) for x, q, a in st]}, about="gravestones, carved with chariots and spirals on the real ones")

S.write("THE LION GATE of Mycenae (c. 1250 BC) with its court, its bastion and Grave Circle A inside it. MEASURED (Wikipedia): the opening 3.10 m wide (2.78 at the head) by 2.95 high, the lintel 4.5 by 2.0 by 0.8 m, the bastion 14.80 by 7.23 m, the court 15 m deep. ESTIMATED: the walls' heights, the blocks, the ground's rise. NOT BUILT: the doors, the rest of the circuit, the houses and the palace.",
        [{"parts": ["hill"], "surface": "floor", "pattern": "stone/sand", "palette": ["#b3a07e", "#a4916f", "#c0ae8d", "#8d7b5b"]}, {"parts": ["hill"], "pattern": "stone/sand", "palette": ["#b3a07e", "#a4916f", "#c0ae8d", "#8d7b5b"]},
         {"parts": ["lionesses", "relief slab"], "color": "#a9a397", "accent": "#8e887c", "pat": "plaster"}, {"parts": ["gate wall left", "gate wall right", "bastion", "east wall", "jamb left", "jamb right", "lintel", "threshold"], "pattern": "stone/granite", "palette": ["#ab9a7e", "#a08f73", "#b8a78b", "#8f7e63"]},
         {"parts": ["circle slabs 1", "circle slabs 2", "circle slabs 3", "circle slabs 4", "circle cover slabs", "stelae"], "pattern": "stone/granite", "palette": ["#c4b799", "#b5a889", "#d1c6ab", "#9a8d6f"]}, {"pattern": "stone/granite", "palette": ["#a39a88", "#928976", "#b3ab9a", "#787060"]}],
        {"color": "#a8967a", "accent": "#857458", "pat": "ashlar"}, era="1250 BC", region="Greece", facts={"width": {"value": 3.1, "src": "Wikipedia"}, "height": {"value": 2.95, "src": "Wikipedia"}})
