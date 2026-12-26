# FOUR GREEK TEMPLES AS THEY STAND, broken (2026-12-26):
#   temple-of-aphaia         Aegina, c. 500-480 BC         olympian-zeus         Athens, finished by Hadrian AD 131
#   temple-of-apollo-bassae  Arcadia, c. 429-400 BC        tholos-of-delphi      the sanctuary of Athena Pronaia, c. 380 BC
# and THE PYRAMIDS OF MEROE (meroe-pyramids), Sudan, 300 BC - AD 350.
#     python3 tools/archgen/greek_ruins.py [name...]
# What is MEASURED (Wikipedia), ESTIMATED and NOT BUILT stands over each. Only the monument and its own ground.
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at, op, FLAT, wall_at
from monument import Site, box, heightfield, lines
from meshkit import Mesh
from greek_west import apron, write

Q = math.pi / 2
POROS = ["#c9ae83", "#b99d72", "#d8c19a", "#947b55"]; GREY = ["#a9a598", "#989487", "#b9b5a9", "#767265"]; PENT = ["#ddd2b9", "#cdc1a6", "#e8dfca", "#a89b7f"]


def beams(name, A, pairs, y, h, w, about=None, over=.02):
    """blocks laid from one column's middle to the next's: pairs [((x, z), (x, z))]"""
    by = {}
    for (x0, z0), (x1, z1) in pairs: l = r4(math.hypot(x1 - x0, z1 - z0) - over); by.setdefault(round(l, 2), []).append(at((x0 + x1) / 2, y, (z0 + z1) / 2, math.atan2(-(z1 - z0), x1 - x0)))
    for k, (l, p) in enumerate(sorted(by.items())): A(name + (f" {k + 1}" if k else ""), box(l, w, h, p), about=about if not k else None)
def column(A, name, order, r, h, pts, about=None, sides=20): A(name, {"type": "colonnade", "count": 1, "spacing": 1, "order": order, "columnR": r, "height": h, "sides": sides, "at": [at(x, y, z) for x, y, z in pts]}, about=about)
def rubble(A, name, R, area, n, avoid, y, size=(.75, 1.35), about=None):
    """fallen blocks about the ground"""
    x0, z0, x1, z1 = area; P = [[], [], []]; t = 0
    while sum(map(len, P)) < n and t < 4000:
        t += 1; x, z = R.uniform(x0, x1), R.uniform(z0, z1)
        if not avoid(x, z): P[t % 3].append(at(x, y - .24, z, R.uniform(0, 3)))
    for i, p in enumerate(P): s = size[0] + (size[1] - size[0]) * i / 2; A(f"{name} {i + 1}", box(s * 1.5, s * .8, s * .65, p), about=about if not i else None)


# MEASURED (Wikipedia): the second temple, six by twelve Doric columns, on a platform of 15.5 by 30.5 m; a cella in three aisles, its inner columns in two storeys; some of it set up again in 1956-60. WELL KNOWN: twenty-five of the
# thirty-two columns stand, 5.27 m high, all but three of them single stones. ESTIMATED: which ones, the cella (8.0 by 22 m), its walls' height. NOT BUILT: the marbles of its pediments (Munich), the altar's court.
def aphaia():
    S = Site("temple-of-aphaia", "Temple of Aphaia"); A = S.D.add; W, L, D, sh = 13.77, 28.82, .99, .35; g = apron(S, 21, 38, "the hilltop on Aegina, among pines", seed=5); y = g - .1
    A("crepidoma", {"type": "crepidoma", "width": W, "length": L, "steps": 3, "stepH": sh, "stepOut": .43, "at": [at(0, y, 0)]}, about="the platform, three steps of the island's limestone"); b = y + 3 * sh; H = 5.27
    X = [-6.28 + 12.56 * i / 5 for i in range(6)]; Z = [-13.8 + 27.6 * i / 11 for i in range(12)]; gone = {(1, 0), (2, 0), (3, 0), (4, 0), (5, 3), (5, 4), (5, 5)}
    ring = [(i, 0) for i in range(6)] + [(5, j) for j in range(1, 12)] + [(i, 11) for i in range(4, -1, -1)] + [(0, j) for j in range(10, 0, -1)]; up = [c for c in ring if c not in gone]; P = lambda c: (X[c[0]], Z[c[1]])
    column(A, "peristyle", "doric", D / 2, H, [(P(c)[0], b, P(c)[1]) for c in up], about="TWENTY-FIVE of its thirty-two columns, most of one stone each, once under stucco"); pr = [(P(c), P(d)) for c, d in zip(ring, ring[1:] + ring[:1]) if c in up and d in up]
    beams("architrave", A, pr, b + H, .82, 1.0, about="the architrave"); fr = [q for k, q in enumerate(pr) if k % 7 < 5]; beams("frieze", A, fr, b + H + .82, .83, .92); tr = [at(x0 + (x1 - x0) * t + .47 * s * nx, b + H + .82, z0 + (z1 - z0) * t + .47 * s * nz, math.atan2(nx, nz)) for (x0, z0), (x1, z1) in fr for t in (.02, .5) for l in (math.hypot(x1 - x0, z1 - z0),) for nx, nz in (((z1 - z0) / l, -(x1 - x0) / l),) for s in (1, -1)]
    A("triglyphs", box(.5, .12, .8, tr)); A("cella step", box(8.6, 22.6, .2, [at(0, b, 0)], walked=True)); f = b + .2; cw, cl = 8.0, 22.0; t = .8
    A("cella walls", box(t, 15.0, 2.0, [at(s * (cw / 2 - t / 2), f, 0) for s in (-1, 1)]), about="the cella's walls, a few courses of them"); A("cella low walls", box(t, (cl - 15) / 2, .8, [at(s * (cw / 2 - t / 2), f, e * (7.5 + (cl - 15) / 4)) for s in (-1, 1) for e in (-1, 1)])); A("cross walls", box(2.2, t, 2.0, [at(s * 2.3, f, e * 7.1) for s in (-1, 1) for e in (-1, 1)]))
    IZ = [-4.9 + 2.45 * k for k in range(5)]; column(A, "inner columns", "doric", .38, 3.55, [(s * 1.75, f, z) for s in (-1, 1) for z in IZ], about="THE INNER COLUMNS in two storeys, set up again: with Paestum's the only ones left", sides=16); beams("inner architrave", A, [((s * 1.75, a), (s * 1.75, c)) for s in (-1, 1) for a, c in zip(IZ, IZ[1:])], f + 3.55, .5, .6)
    column(A, "upper columns", "doric", .27, 1.95, [(s * 1.75, f + 4.05, z) for s in (-1, 1) for z in IZ[:3]], sides=16); beams("upper architrave", A, [((s * 1.75, a), (s * 1.75, c)) for s in (-1, 1) for a, c in zip(IZ[:3], IZ[1:3])], f + 6.0, .38, .5)
    column(A, "porch columns", "doric", .48, 5.0, [(s * 1.35, f, 10.4) for s in (-1, 1)]); A("ramp", {"type": "flight", "width": 3.0, "run": .42, "rise": r4(3 * sh / 5), "base": y, "top": r4(b), "landing": 0, "soffit": 0, "solid": True, "at": [at(1.5, 0, L / 2 + .86 + 5 * .42 + .4, Q)]}, about="the way up at the east front"); A("altar", box(11, 2.2, .9, [at(0, g - .3, 24.0)]))
    R = random.Random(2); rubble(A, "fallen blocks", R, (-13, -19, 13, 19), 40, lambda x, z: abs(x) < 9 and abs(z) < 17, g)
    write(S, "THE TEMPLE OF APHAIA on Aegina (c. 500-480 BC; +z the east), a goddess known nowhere else. MEASURED (Wikipedia): six by twelve DORIC columns, 15.5 by 30.5 m, the inner columns in two storeys. ESTIMATED: which columns stand, the cella. NOT BUILT: the pediments' marbles (Munich), the court.",
          [{"parts": ["peristyle shafts", "porch columns shafts"], "count": 20, "pattern": "stone/fluted", "palette": POROS}, {"parts": ["inner columns shafts", "upper columns shafts"], "count": 16, "pattern": "stone/fluted", "palette": POROS}, {"pattern": "stone/ashlar", "palette": POROS, "scale": 1.3}], POROS, era="-490-today", region="Greece", facts={"width": {"value": 15.5, "src": "Wikipedia"}, "length": {"value": 30.5, "src": "Wikipedia"}})


# MEASURED (Wikipedia): 110.35 by 43.68 m, 104 Corinthian columns 17.25 m high and 1.70 thick (2 m in Vitruvius's day), three rows of eight at the ends and two of twenty along the sides; sixteen left: fifteen standing, thirteen of
# them together at the south-east, two alone to the west, between them the one that fell in the storm of 1852. ESTIMATED: which of the plan's places the thirteen stand in. THE FRAME: +x the east, +z the south.
def olympieion():
    S = Site("olympian-zeus", "Temple of Olympian Zeus"); A = S.D.add; L, W = 110.35, 43.68; R = random.Random(1852)
    A("ground", heightfield(lines(-68, 68, 6.0), lines(-36, 36, 6.0), lambda x, z: .3 + .16 * math.sin(x * .13 + 1) * math.cos(z * .17) if max(abs(x) - 62, abs(z) - 30) < 0 else 0.05), about="the precinct, dry grass"); S.D.first(["ground"]); y = .3
    sx = (L - 3.2) / 19; X = [-L / 2 + 1.6 + sx * i for i in range(20)]; sz = (W - 3.2) / 7; Z = [W / 2 - 1.6 - sz * j for j in range(8)]
    A("platform", box(L + 4, W + 4, .55, [at(0, y - .35, 0)], walked=True), about="THE PLATFORM, 110 by 44 m, begun by the sons of Peisistratos and finished 638 years later"); A("stylobate", box(34, W * .52, .5, [at(L / 2 - 17, y + .2, W / 2 - W * .26)], walked=True)); A("stylobate west", box(16, 18.0, .5, [at(X[6], y + .2, W / 2 - 9.0)], walked=True)); b = y + .7
    grp = [(i, 0) for i in range(14, 20)] + [(i, 1) for i in range(15, 20)] + [(18, 2), (19, 2)]; two = [(5, 0), (7, 0)]; H = 17.25
    column(A, "columns", "corinthian", .95, H, [(X[i], b, Z[j]) for i, j in grp + two], about="FIFTEEN COLUMNS of Pentelic marble, 17.25 m high, thirteen together and two alone", sides=24); have = set(grp); pr = [((X[i], Z[j]), (X[i + 1], Z[j])) for i, j in grp if (i + 1, j) in have] + [((X[i], Z[j]), (X[i], Z[j + 1])) for i, j in ((19, 0), (19, 1), (15, 0))]
    beams("architraves", A, pr, b + H, 1.25, 1.35, about="their architraves, on which a hermit of the Middle Ages had his hut")
    x = X[6] - .2; F = Mesh()
    for k in range(13):                                                              # the fallen one: its drums in a row like a cut sausage, each leaning on the next
        r = .97 - .011 * k; z = W / 2 - 3.0 - 1.02 * k * 1.12; tilt = math.radians(62 + 7 * math.sin(k * 1.7)); yy = b + r * math.sin(tilt) - .04; c, s = math.cos(tilt), math.sin(tilt)
        F.rings([[(x + r * math.cos(q), yy + r * math.sin(q) * s + v * c, z + r * math.sin(q) * c - v * s) for q in [2 * math.pi * i / 20 for i in range(20)]] for v in (0, .96)])
    A("fallen column", F.part(), about="THE FALLEN ONE: a gale threw it down in October 1852, and its drums lie as they fell")
    A("bases", box(2.5, 2.5, .3, [at(X[i], b - .5, Z[j]) for i, j in ((2, 0), (9, 0), (11, 0), (3, 7), (8, 7), (12, 7), (16, 7), (0, 3))])); rubble(A, "fallen blocks", R, (-60, -29, 60, 29), 70, lambda q, z: q > 20 and z > -6 or abs(q - X[6]) < 9 and z > 4, y + .2)
    write(S, "THE TEMPLE OF OLYMPIAN ZEUS, Athens (begun c. 520 BC, finished by Hadrian AD 131), once the largest in Greece. +x the east. MEASURED (Wikipedia): 110.35 by 43.68 m, 104 CORINTHIAN columns 17.25 m high; fifteen stand, a sixteenth lies where the storm of 1852 threw it. ESTIMATED: which places the thirteen at the south-east stand in.",
          [{"parts": ["columns shafts"], "count": 24, "pattern": "stone/fluted", "palette": PENT}, {"parts": ["platform", "bases"], "pattern": "stone/ashlar", "palette": POROS, "scale": 1.4}, {"parts": ["stylobate", "stylobate west"], "surface": "floor", "pattern": "floors/flagstones", "palette": PENT}, {"pattern": "stone/ashlar", "palette": PENT, "scale": 1.6}], PENT, era="131-today", region="Greece", facts={"length": {"value": 110.35, "src": "Wikipedia"}, "columns": {"value": 104, "src": "Wikipedia"}})


# MEASURED (Wikipedia): a stylobate of 38.3 by 14.5 m, six by fifteen Doric columns, the entrance north, a door in the side; Ionic half-columns within and one Corinthian column, the oldest known; grey limestone. ESTIMATED: the columns (5.96 m
# high, 1.12 thick), the cella's walls and how high they stand, the spurs. NOT BUILT: the frieze (British Museum), the tent over it since 1987. THE FRAME: -z the north.
def bassae():
    S = Site("temple-of-apollo-bassae", "Temple of Apollo Epikourios, Bassae"); A = S.D.add; W, L, D, sh = 14.5, 38.3, 1.12, .3; g = apron(S, 22, 46, "the ledge on Mount Kotylion, 1131 m up", seed=9, drop=.5); y = g - .1
    A("crepidoma", {"type": "crepidoma", "width": W, "length": L, "steps": 3, "stepH": sh, "stepOut": .36, "at": [at(0, y, 0)]}); b = y + 3 * sh; H = 5.96; X = [-6.55 + 13.1 * i / 5 for i in range(6)]; Z = [-18.45 + 36.9 * i / 14 for i in range(15)]
    ring = [(i, 0) for i in range(6)] + [(5, j) for j in range(1, 15)] + [(i, 14) for i in range(4, -1, -1)] + [(0, j) for j in range(13, 0, -1)]; gone = {(5, 14)}; up = [c for c in ring if c not in gone]; P = lambda c: (X[c[0]], Z[c[1]])
    column(A, "peristyle", "doric", D / 2, H, [(P(c)[0], b, P(c)[1]) for c in up], about="THE PERISTYLE, thirty-seven of thirty-eight DORIC columns, longer than the rule for its width"); beams("architrave", A, [(P(c), P(d)) for c, d in zip(ring, ring[1:] + ring[:1]) if c in up and d in up], b + H, .84, 1.05, about="the architrave, nearly whole")
    A("cella floor", box(8.6, 29.0, .12, [at(0, b, 0)], walked=True)); f = b + .12; t = .62; cw = 7.6; hw = 3.6
    A("cella west wall", box(t, 28.0, hw, [at(-cw / 2, f, 0)])); A("cella east wall north", box(t, 19.6, hw, [at(cw / 2, f, -4.2)])); A("cella east wall south", box(t, 5.6, 2.6, [at(cw / 2, f, 11.2)]), about="the DOOR in the side, by which the morning sun came to the god"); A("front walls", box(2.0, t, hw, [at(s * 2.7, f, z) for s in (-1, 1) for z in (-9.6, 9.6)]))
    SZ = [-7.4 + 3.05 * k for k in range(5)]; A("spurs", box(1.25, .55, hw, [at(s * 2.95, f, z) for s in (-1, 1) for z in SZ]), about="spur walls, an IONIC half-column on the end of each"); column(A, "ionic columns", "ionic", .3, hw - .1, [(s * 2.2, f, z) for s in (-1, 1) for z in SZ], sides=20); column(A, "corinthian column", "corinthian", .3, hw - .1, [(0, f, SZ[-1])], about="THE FIRST CORINTHIAN COLUMN, in the middle, between the god's room and the hall", sides=20)
    column(A, "porch columns", "doric", .5, 4.4, [(s * 1.4, f, e * 13.4) for s in (-1, 1) for e in (-1, 1)]); R = random.Random(3); rubble(A, "fallen blocks", R, (-13, -23, 13, 23), 46, lambda x, z: abs(x) < 9.4 and abs(z) < 21, g)
    write(S, "THE TEMPLE OF APOLLO EPIKOURIOS at Bassae, Arcadia (c. 429-400 BC), alone in the mountains, by Iktinos it was said. -z the north, its front. MEASURED (Wikipedia): 38.3 by 14.5 m, six by fifteen DORIC columns, IONIC ones within and one CORINTHIAN, the first. ESTIMATED: the columns' height, the cella's walls. NOT BUILT: the frieze (London), the tent of 1987.",
          [{"parts": ["peristyle shafts", "porch columns shafts", "ionic columns shafts", "corinthian column shafts"], "count": 20, "pattern": "stone/fluted", "palette": GREY}, {"pattern": "stone/ashlar", "palette": GREY, "scale": 1.3}], GREY, era="-420-today", region="Greece", facts={"length": {"value": 38.3, "src": "Wikipedia"}, "width": {"value": 14.5, "src": "Wikipedia"}, "columns": {"value": 38, "src": "Wikipedia"}})


# WELL KNOWN: a round building of c. 380 BC by Theodoros of Phokaia, 14.76 m across its top step, twenty Doric columns 5.93 m high outside and ten Corinthian half-columns within; three columns with their entablature set up again in 1938.
# ESTIMATED: the entablature's height, the wall's remains. NOT BUILT: the sanctuary's other temples and treasuries.
def tholos():
    S = Site("tholos-of-delphi", "Tholos of Delphi"); A = S.D.add; g = apron(S, 18, 18, "the terrace of Marmaria under Parnassos", seed=12, drop=.45); y = g - .1; RS = 7.38; sh = .32
    for k in range(3): A(f"step {k + 1}", {"type": "column", "radius": r4(RS + .38 * (2 - k)), "height": sh + (.1 if not k else 0), "sides": 60, "at": [at(0, y + sh * k - (.1 if not k else 0), 0)], "walked": True}, about="three steps, round" if not k else None)
    b = y + 3 * sh; RC = 6.72; H = 5.93; n = 20; a = lambda i: 2 * math.pi * i / n + .16; C = lambda i, r=RC: (r * math.sin(a(i)), r * math.cos(a(i))); up = [0, 1, 2]
    column(A, "columns", "doric", .43, H, [(C(i)[0], b, C(i)[1]) for i in up], about="THREE of the twenty DORIC columns, new drums of pale stone between the old"); A("drums", {"type": "column", "radius": .42, "height": .85, "sides": 20, "at": [at(C(i)[0], b, C(i)[1]) for i in range(3, 20) if i % 3]}, about="the feet of the others")
    for nm, yy, h, d, o in (("architrave", b + H, .64, .8, 0), ("frieze", b + H + .64, .66, .72, 0), ("cornice", b + H + 1.3, .3, 1.3, .22)):
        M = Mesh(); k = 12; a0, a1 = a(0) - .07, a(2) + .07; M.rings([[((RC + o + e) * math.sin(a0 + (a1 - a0) * j / k), v, (RC + o + e) * math.cos(a0 + (a1 - a0) * j / k)) for e, v in ((-d / 2, yy), (d / 2, yy), (d / 2, yy + h), (-d / 2, yy + h))] for j in range(k + 1)]); A(nm, M.part(), about="their curved entablature" if nm == "architrave" else None)
    A("triglyphs", box(.4, .1, .62, [at((RC + .37) * math.sin(q), b + H + .66, (RC + .37) * math.cos(q), q) for q in [a(0) + (a(2) - a(0)) * j / 4 for j in range(5)]])); A("lion heads", box(.18, .22, .2, [at((RC + .9) * math.sin(q), b + H + 1.36, (RC + .9) * math.cos(q), q) for q in [a(0) + (a(2) - a(0)) * j / 6 for j in range(7)]]))
    A("cella floor", {"type": "column", "radius": 4.65, "height": .22, "sides": 48, "at": [at(0, b, 0)], "walked": True}, about="the floor of black Eleusis stone, a white ring in its middle"); A("floor ring", {"type": "column", "radius": 1.0, "height": .235, "sides": 32, "at": [at(0, b, 0)]}); f = b + .22; M = Mesh(); k = 40; g0 = 2 * math.pi * .06
    M.rings([[(r * math.sin(g0 + (2 * math.pi - 2 * g0) * j / k), v, r * math.cos(g0 + (2 * math.pi - 2 * g0) * j / k)) for r, v in ((3.95, f - .02), (4.55, f - .02), (4.55, f + .95 + .55 * (math.sin(j * .5) > .2)), (3.95, f + .95 + .55 * (math.sin(j * .5) > .2)))] for j in range(k + 1)]); A("cella wall", M.part(), about="the round CELLA's wall, two or three courses")
    column(A, "inner columns", "corinthian", .22, 2.4, [(3.55 * math.sin(q), f, 3.55 * math.cos(q)) for q in (2.2, 2.9)], about="two of ten slender CORINTHIAN columns that stood against the wall"); rubble(A, "fallen blocks", random.Random(6), (-12, -12, 12, 12), 36, lambda x, z: math.hypot(x, z) < 9.4, g, (.7, 1.0))
    write(S, "THE THOLOS OF DELPHI (c. 380 BC, Theodoros of Phokaia), a round building whose use nobody knows, in the sanctuary of Athena Pronaia. WELL KNOWN: 14.76 m across, twenty DORIC columns 5.93 m high, ten CORINTHIAN within; three set up again in 1938. ESTIMATED: the entablature, the wall's remains. NOT BUILT: the sanctuary's other temples.",
          [{"parts": ["cella floor"], "surface": "floor", "color": "#5b5d61", "accent": "#4c4e52", "pat": "marble"}, {"parts": ["columns shafts", "inner columns shafts"], "count": 20, "pattern": "stone/fluted", "palette": PENT}, {"pattern": "stone/ashlar", "palette": PENT, "scale": 1.1}], PENT, era="-380-today", region="Greece")


# MEASURED (Wikipedia): over a hundred pyramids in three cemeteries, 10 to 30 m high, much steeper than Egypt's (about 70 degrees); the early ones 18 m a side and stepped, the late ones 6.6 m, of brick, plastered; chapels before their
# east sides; some forty lost their tops to Giuseppe Ferlini in 1834, who found gold in one. ESTIMATED: the twelve here (sizes within those bounds, their places on the ridge), the chapels. NOT BUILT: the other hundred, the burial chambers (reached
# by stairs to the east, filled in). THE FRAME: +x the east.
def meroe():
    S = Site("meroe-pyramids", "Pyramids of Meroë"); A = S.D.add; R = random.Random(300); dune = lambda x, z: 1.1 + .9 * math.sin(x * .055 + .6) * math.cos(z * .045) + .35 * math.sin(x * .16 + z * .11)
    P = [(-8, -34, 14.5, 23, 2.2), (-13, -13, 17.8, 28, 4.0), (-6, 9, 13.0, 21, 6.5), (-14, 30, 15.5, 25, 1.4), (17, -42, 9.0, 15.5, 0), (15, -23, 10.5, 17, 3.0), (22, -5, 8.4, 14, 2.4), (18, 13, 9.6, 16, 0), (21, 31, 8.0, 13, 4.2), (41, -31, 6.6, 11, 0), (43, -14, 7.0, 11.5, 2.5), (40, 20, 6.6, 10.5, 1.0)]
    flat = lambda x, z: next(((dune(px + .3 * w, pz)) for px, pz, w, h, c in P if abs(z - pz) < w * .5 + 1.0 and -w * .5 - 1.0 < x - px < w * .5 + 8.0), None)
    xs, zs = lines(-34, 62, 2.0), lines(-56, 48, 2.0); A("sand", heightfield(xs, zs, lambda x, z: (lambda q: dune(x, z) if q is None else q)(flat(x, z)) * min(1, max(0, min(x + 34, 62 - x, z + 56, 48 - z) / 6))), about="the ridge in the desert, the Nile an hour's walk west")
    for i, (x, z, w, h, cut) in enumerate(P):
        y = dune(x + .3 * w, z) - .35; M = Mesh(); q = w / 2; H = h - cut; n = max(8, round(H / .62)); sq = lambda e, v: [(-e, v, -e), (e, v, -e), (e, v, e), (-e, v, e)]; hw = lambda v: q * (1 - v / h * .93)
        rg = [sq(q + .35, 0), sq(q + .35, .8), sq(q, .8)]
        for k in range(n):
            v0, v1 = .8 + (H - .8) * k / n, .8 + (H - .8) * (k + 1) / n; e = hw(v0); rg += [sq(e, v0), sq(e if i < 9 else hw(v1), v1)]
        if cut: d = hw(H); rg += [[(-d * .5, H + .0, -d * .8), (d * .7, H + .3, -d * .5), (d * .5, H + .1, d * .6), (-d * .6, H + .4, d * .4)]]
        M.rings(rg)
        if i < 9:                                                                     # the smooth rolls up its corners
            for sx in (-1, 1):
                for sz in (-1, 1): M.rings([[(sx * hw(v) + .2 * a, v, sz * hw(v) + .2 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v in (.8, H - .1)])
        A(f"pyramid {i + 1}", M.part(at=[at(x, y, z)]), about={0: "THE PYRAMIDS, of kings and queens (kandakes) of Kush, steep as spires", 2: "Amanishakheto's: Ferlini took it down from the top and found her gold"}.get(i))
        # the chapel: a pylon, a room with its walls carved
        k = .72 + w / 34; cx = x + q + .35; cl, cw, ch, t = 4.4 * k, 3.6 * k, 3.1 * k, .45 * k; yy = y + .3; dw = max(1.0, .62 * k + .3); dh = max(2.1, 1.9 * k)
        A(f"chapel walls {i + 1}", box(cl, t, ch, [at(cx + cl / 2, yy, z + s * (cw / 2 - t / 2)) for s in (-1, 1)]), about="a CHAPEL to each on the side of the sunrise, its walls carved with the dead king and the gods" if not i else None); A(f"chapel roof {i + 1}", box(cl, cw + .1, .28 * k, [at(cx + cl / 2, yy + ch, z)])); A(f"chapel floor {i + 1}", box(cl + 1.0, cw, .1, [at(cx + cl / 2 + .5, yy - .02, z)], walked=True)); T = Mesh(); tw = (cw * 1.5 - dw) / 2
        for s in (-1, 1): T.rings([[(a * 1.0, v, s * b) for a, b in ((-.5 * d0, dw / 2 + g_), (.5 * d0, dw / 2 + g_), (.5 * d0, dw / 2 + tw - g2), (-.5 * d0, dw / 2 + tw - g2))] for v, d0, g_, g2 in ((0, 1.3 * k, 0, 0), (ch * 1.35, .85 * k, 0, .22 * k), (ch * 1.35 + .02, 1.05 * k, 0, .1 * k), (ch * 1.35 + .28 * k, 1.05 * k, 0, .1 * k))])
        T.rings([[(a, v, b) for a, b in ((-.42 * k, -dw / 2 - .05), (.42 * k, -dw / 2 - .05), (.42 * k, dw / 2 + .05), (-.42 * k, dw / 2 + .05))] for v in (dh, dh + .75 * k)]); A(f"pylon {i + 1}", T.part(at=[at(cx + cl + .45 * k, yy - .1, z)])); A(f"stela {i + 1}", box(.12, cw * .5, ch * .62, [at(cx + .08, yy + .05, z)])); A(f"offering table {i + 1}", box(.55, .5, .55, [at(cx + 1.0 * k, yy + .05, z)]))
    st = [[], [], []]
    for _ in range(420):
        x, z = R.uniform(-28, 56), R.uniform(-50, 42)
        if flat(x, z) is None: st[_ % 3].append(at(x, dune(x, z) * min(1, max(0, min(x + 34, 62 - x, z + 56, 48 - z) / 6)) - .2, z, R.uniform(0, 3)))
    for k in range(3): A(f"stones {k + 1}", box(.5 + .25 * k, .4 + .1 * k, .3 + .08 * k, st[k]), about="what Ferlini threw down" if not k else None)
    S.D.first(["sand"]); K = ["#b98f63", "#a87e54", "#caa278", "#7f5d3c"]; nn = len(P)
    S.write("THE PYRAMIDS OF MEROE, Sudan: twelve of the northern cemetery's, tombs of the kings and queens of Kush, 300 BC - AD 350. +x the east. MEASURED (Wikipedia): 10 to 30 m high, 18 m a side the early ones and 6.6 the late, some forty beheaded by Ferlini in 1834. ESTIMATED: these twelve's sizes and places, the chapels. NOT BUILT: the others, the burial chambers.",
            [{"parts": ["sand"], "pattern": "stone/sand", "palette": ["#d9a561", "#cc9752", "#e3b475", "#b07f42"]}, {"parts": [f"chapel walls {i + 1}" for i in range(nn)] + [f"stela {i + 1}" for i in range(nn)] + [f"pylon {i + 1}" for i in range(nn)], "surface": "wall", "pattern": "hieroglyphs/sunk relief", "palette": K, "scale": .8}, {"parts": [f"pyramid {i + 1}" for i in range(9, nn)], "pattern": "stone/plaster", "palette": ["#c49a70", "#b58a61", "#d3ac85", "#936b46"]}, {"pattern": "stone/ashlar", "palette": K, "scale": .9}],
            {"color": K[0], "accent": K[3], "pat": "ashlar"}, era="-300-350", region="Sudan", facts={"height": {"value": 30, "src": "Wikipedia"}})


ALL = {"temple-of-aphaia": aphaia, "olympian-zeus": olympieion, "temple-of-apollo-bassae": bassae, "tholos-of-delphi": tholos, "meroe-pyramids": meroe}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
