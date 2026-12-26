# RAVENNA AND CONSTANTINOPLE IN THE SIXTH CENTURY (2026-12-26):
#   mausoleum-of-theodoric   Ravenna, c. 520 -- under one stone
#   san-vitale               Ravenna, 526-547 -- the double octagon and its mosaics
#   basilica-cistern         Istanbul, c. 532 -- 336 columns in the water
#     python3 tools/archgen/ravenna.py [name...]
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, op, at, ROUND, FLAT, wall_at
from meshkit import Mesh
from monument import Site, box, add_patterns, R
from passage_tombs import Skin
from roman_works import climb

Q = math.pi / 2; T8 = math.tan(math.pi / 8); C8 = math.cos(math.pi / 8)
pol = lambda p: {"points": [[r4(x), r4(z)] for x, z in p]}


# ---- THE MAUSOLEUM OF THEODORIC ---------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia, en and de; Heidenreich & Johannes 1971): two ten-sided storeys, a side 4.40 m; ten arched niches outside 2.45 wide and 1.75 deep, one of them the
# door; a cross-shaped lower room, its arms 3.5 m wide and 2 deep; a walk 1.30 m wide round the upper storey; a round upper room; an altar niche 1.20 deep, outside it a block 3 by 2 by
# .85 m; the ROOF ONE STONE about 11 m across and 2.5 to 3 high, some 230 tonnes, twelve lugs on it with the names of apostles and evangelists; the outside stair is of 1927.
# +z the west (the doors). ESTIMATED: the storeys' heights (4.9 and 5.6 m), the upper room's 9.2 m, the stair's course.
def theodoric():
    S = Site("mausoleum-of-theodoric", "Mausoleum of Theodoric"); D, A = S.D, S.D.add
    G = .1; RO = 4.4 / (2 * math.sin(math.pi / 10)); c10 = math.cos(math.pi / 10); ap = RO * c10; H1 = 4.9; Y1 = G + H1
    deca = lambda a: [(a / c10 * math.sin((k + .5) * math.pi / 5), a / c10 * math.cos((k + .5) * math.pi / 5)) for k in range(10)]
    A("pavement", {"type": "prism", "plan": {"sides": 40, "radius": 17}, "height": G, "at": [at(0, 0, 0)], "walked": True, "railing": False}, about="the lawn's gravel ring, over the old flood line")
    ci = ap - 1.75
    A("lower storey", {"type": "enclosure", "plan": {"sides": 10, "radius": r4(RO)}, "thickness": 1.75, "height": H1, "glass": False, "openings": [op(0, 2.45, 0, 2.55, ROUND, glass=False)], "at": [at(0, G, 0)]},
      about="THE LOWER STOREY, ten sides of Istrian stone laid without mortar, in each an arched niche whose voussoirs hook into one another so that none can slip")
    v = deca(ci + .02); ze = ci + .02; xe = v[2][0] - 1.75 * (v[2][0] - v[1][0]) / v[1][1]; b, e = 1.75, 3.75
    quarter = [(b, b), (b, ze), v[0], v[1], (xe, b)]
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): A(f"core {i + 1}", {"type": "prism", "plan": pol([(sx * x, sz * z) for x, z in quarter]), "height": H1, "at": [at(0, G, 0)], "railing": False}, about="the solid between the arms of the cross" if i == 0 else None)
    for i, s in enumerate((-1, 1)): A(f"core end {i + 1}", {"type": "prism", "plan": pol([(s * e, -b), (s * e, b), (s * xe, b), (s * v[2][0], 0), (s * xe, -b)]), "height": H1, "at": [at(0, G, 0)], "railing": False})
    A("core back", {"type": "wall", "width": 3.5, "height": H1, "thickness": r4(ze - e), "openings": [op(1.75, .8, 1.2, 1.9, ROUND, glass=False)], "at": [wall_at(0, G, -(e + ze) / 2, 0, ze - e)]})
    A("core front", {"type": "wall", "width": 3.5, "height": H1, "thickness": r4(ze - e), "openings": [op(1.75, 1.5, 0, 2.35, FLAT, glass=False)], "at": [wall_at(0, G, (e + ze) / 2, 0, ze - e)]}, about="the door to the lower room")
    A("lower vault", {"type": "groin", "width": 3.5, "length": 3.5, "springing": 2.3, "head": ROUND, "top": H1, "at": [at(0, G, 0)]}, about="barrels over the arms, meeting in a groin")
    A("lower barrels", {"type": "barrel", "width": 3.5, "length": 2.0, "springing": 2.3, "top": H1, "head": ROUND, "at": [wall_at(x, G, z, y, 2.0) for x, z, y in ((0, 2.75, 0), (0, -2.75, 0), (2.75, 0, Q), (-2.75, 0, Q))]})
    A("lower room", {"type": "interior", "plan": {"rect": [3.5, 7.5]}, "height": 4.0, "at": [at(0, G, 0)]})
    A("impost band", {"type": "prism", "plan": pol(deca(ap + .1)), "height": .22, "at": [at(0, Y1 - .22, 0)], "walked": True, "railing": False}, about="the walk round the upper storey")
    # the upper storey: ten-sided to 2.9 m, then round, under the lintel ring
    a2 = ap - 1.3; ri = 4.6; tu = r4(a2 - ri)
    A("upper storey", {"type": "enclosure", "plan": {"sides": 10, "radius": r4(a2 / c10)}, "thickness": tu, "height": 2.95, "glass": False, "faces": {"9": [op(0, 1.25, 0, 2.15, FLAT, glass=False)], "4": [op(0, 1.9, .55, 1.9, ROUND, glass=False)]}, "at": [at(0, Y1, 0)]},
      about="THE UPPER STOREY, set back; the cuttings for a lost arcade or loggia all round it")
    A("blind lintels", box(2.5, .1, .28, [at((a2 + .04) * math.sin(k * math.pi / 5), Y1 + 2.2, (a2 + .04) * math.cos(k * math.pi / 5), k * math.pi / 5) for k in range(10) if k != 5]), about="the flat joggled lintels over blind panels")
    A("blind jambs", box(.16, .08, 2.2, [at((a2 + .03) * math.sin(k * math.pi / 5) + u * math.cos(k * math.pi / 5), Y1, (a2 + .03) * math.cos(k * math.pi / 5) - u * math.sin(k * math.pi / 5), k * math.pi / 5) for k in range(10) if k != 5 for u in (-1.1, 1.1)]))
    A("altar niche block", box(3.0, 1.15, 2.3, [at(0, Y1 + .25, -a2 - .57)]), about="the block outside the altar's niche"); A("altar niche back", box(2.0, .1, 2.6, [at(0, Y1 + .4, -a2 + .1)]))
    A("altar niche block foot", box(3.0, 1.15, .25, [at(0, Y1, -a2 - .57)]))
    rd = r4(a2 + .02); ring = {"type": "prism", "plan": {"sides": 40, "radius": rd + .06, "well": {"radius": ri + .06, "sides": 40}}, "railing": False}
    A("string course", {**ring, "plan": {"sides": 40, "radius": rd + .22, "well": {"radius": ri + .06, "sides": 40}}, "height": .22, "at": [at(0, Y1 + 2.95, 0)]})
    A("drum", {**ring, "height": 1.35, "at": [at(0, Y1 + 3.17, 0)]}, about="the round band over the ten sides")
    A("windows", box(.28, .1, .55, [at((rd + .05) * math.sin(b_), Y1 + 3.55, (rd + .05) * math.cos(b_), b_) for b_ in [math.pi * (k + .5) / 5 for k in range(10)]]), about="little slit windows, one a cross")
    A("frieze", {**ring, "plan": {"sides": 40, "radius": rd + .2, "well": {"radius": ri + .06, "sides": 40}}, "height": .62, "at": [at(0, Y1 + 4.52, 0)]}, about="THE TONGS FRIEZE, a pattern out of the Goths' goldwork that no Roman building has")
    yr = Y1 + 5.14
    A("cap rim", {**ring, "plan": {"sides": 40, "radius": 5.5, "well": {"radius": ri + .06, "sides": 40}}, "height": .75, "at": [at(0, yr, 0)]}, about="THE ROOF, ONE STONE from Istria, 11 m across and 230 tonnes with a crack down it, brought over the Adriatic: how it was raised nobody knows")
    A("cap", {"type": "dome", "radius": 5.42, "thickness": .82, "head": {"profile": "segmental", "rise": 2.3}, "at": [at(0, yr + .75, 0)]})
    lug = Mesh(); lug.box(0, 0, .62, 1.0, -.3, .95); lug.box(-.21, .78, .2, .6, -.62, .62); lug.box(.21, .78, .2, .6, -.62, .62); lug.box(0, .78, .62, .6, .42, .82)
    A("lugs", lug.part(at=[at(4.05 * math.sin(b_), yr + 1.32, 4.05 * math.cos(b_), b_) for b_ in [math.pi * k / 6 for k in range(12)]]), about="TWELVE LUGS, pierced for ropes perhaps, each with the name of an evangelist or an apostle cut in it")
    A("upper room", {"type": "interior", "plan": {"sides": 24, "radius": ri}, "height": 5.6, "at": [at(0, Y1, 0)]}); A("upper floor", {"type": "prism", "plan": {"sides": 40, "radius": ri + .3}, "height": .03, "at": [at(0, Y1 - .01, 0)], "walked": True, "railing": False}, about="once of green porphyry")
    A("ceiling cross", box(.42, 3.0, .03, [at(0, yr + 2.17, 0)])); A("ceiling cross arm", box(1.9, .42, .03, [at(0, yr + 2.17, .4)]), about="a painted cross, jewelled, almost gone")
    # the tub of porphyry
    tub = Mesh(); prof = [(.82, 0), (.95, .25), (1.0, .95), (1.04, 1.05), (.92, 1.05), (.86, .5), (0, .32)]; tub.lathe(prof, n=24); tub.V = [(x * 1.5, y, z * .72) for x, y, z in tub.V]
    A("porphyry tub", tub.part(at=[at(0, Y1 + .02, 0)]), about="THE TUB OF PORPHYRY, a bath out of some Roman palace, in which Theodoric lay until Belisarius's men threw him out in 540"); A("tub lions", box(.3, .12, .3, [at(s * .7, Y1 + .55, sz * .74) for s in (-1, 1) for sz in (-1, 1)]))
    # the stair of 1927: one straight flight beside the building and a bridge to the walk
    xs = ap + 1.6; n = 26; run = .3; zt = -.2
    st = {"type": "flight", "width": 1.2, "run": run, "rise": r4(H1 / n), "base": G, "top": Y1, "landing": 0, "soffit": .2, "railing": True, "at": [at(xs - .6 + 1.2, 0, zt + n * run, Q)]}
    A("stair", st, about="the outside stair of 1927, and its bridge"); A("bridge", box(2.6, 1.3, .2, [at(ap + .95, Y1 - .2, zt - .64)], walked=True)); A("bridge piers", box(.35, 1.1, H1 - .2, [at(xs + .5, G, zt - .64)]))
    rl = []
    for k in range(10):
        a_, b_ = deca(ap - .06)[k], deca(ap - .06)[(k + 1) % 10]
        if a_[0] > 0 and b_[0] > 0 and abs(a_[1] + b_[1]) < 5 and (a_[1] + b_[1]) < 1: continue                 # (the bridge comes in here)
        for h in (.5, 1.0): rl.append([r4(a_[0]), r4(Y1 + h), r4(a_[1]), r4(b_[0]), r4(Y1 + h), r4(b_[1])])
        rl.append([r4(a_[0]), Y1, r4(a_[1]), r4(a_[0]), Y1 + 1.0, r4(a_[1])])
    A("rail", rails(rl), about="an iron rail")
    IS = ["#d9d3c4", "#c3bcab", "#a69e8c", "#e9e4d8"]
    tg = [R(1.24, .62, 0, 0, 0)] + [q for x in (-.31, .31) for q in ({"shape": "circle", "r": .13, "at": [x, .1], "fill": 2}, {"shape": "circle", "r": .075, "at": [x, .1], "fill": 0}, {**R(.06, .36, x - .1, -.1, 2), "rot": -18}, {**R(.06, .36, x + .1, -.1, 2), "rot": 18}, R(.62, .035, x, .27, 2), R(.62, .035, x, -.28, 2))]
    add_patterns("stone", {"tongs frieze": {"size": [1.24, .62], "palette": IS, "ground": 0, "_about": "the Zangenfries of Theodoric's mausoleum: rings over splayed legs, like a row of tongs", "layers": tg}})
    S.write("THE MAUSOLEUM OF THEODORIC, Ravenna (c. 520; +z the west, the doors): the tomb the king of the OSTROGOTHS built himself, two storeys of ten sides in blocks of Istrian stone without mortar, and over them ONE STONE for a roof, 11 m across and some 230 tonnes, with twelve lugs named for apostles. "
            "Below, ten deep niches round a room in the shape of a CROSS; above, behind a walk, a round room with the TUB OF PORPHYRY he was buried in. When Ravenna was the emperor's again his bones were thrown out as a heretic's and the tomb made a chapel. Round the drum runs a frieze of TONGS, a goldsmith's pattern. (tools/archgen/ravenna.py)",
            [{"parts": ["pavement"], "pattern": "stone/pebbles", "palette": "gravel"},
             {"parts": ["frieze"], "surface": "wall", "side": "out", "pattern": "stone/tongs frieze", "align": "part"},
             {"parts": ["windows"], "color": "#2b2925", "accent": "#1d1c19", "pat": "plaster"},
             {"parts": ["porphyry tub", "tub lions"], "color": "#6b2f36", "accent": "#4c1f26", "pat": "marble", "_about": "porphyry"},
             {"parts": ["upper floor"], "pattern": "floors/flagstones", "palette": ["#7f8b78", "#6a7664", "#94a08c", "#58634f"]},
             {"parts": ["ceiling cross", "ceiling cross arm"], "color": "#a3532f", "accent": "#c79a45", "pat": "plaster"},
             {"parts": ["rail"], "color": "#3a3c3e", "accent": "#26282a", "pat": "metal"},
             {"parts": ["cap", "cap rim", "lugs", "drum"], "pattern": "stone/bare granite", "palette": IS, "_about": "the monolith"},
             {"pattern": "stone/ashlar", "palette": IS, "scale": 1.5, "_about": "Istrian stone"}],
            {"color": IS[0], "accent": IS[2], "pat": "ashlar"}, era="520-today", region="Italy")


def rails(bars, r=.025):
    """thin square bars [x0, y0, z0, x1, y1, z1] as one mesh"""
    V, F = [], []
    for x0, y0, z0, x1, y1, z1 in bars:
        d = (x1 - x0, y1 - y0, z1 - z0); l = math.sqrt(sum(c * c for c in d)) or 1; d = tuple(c / l for c in d)
        u = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0); a = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); m = math.sqrt(sum(c * c for c in a)); a = tuple(c / m for c in a)
        b = (a[1] * d[2] - a[2] * d[1], a[2] * d[0] - a[0] * d[2], a[0] * d[1] - a[1] * d[0]); o = len(V) // 3
        for p in ((x0, y0, z0), (x1, y1, z1)):
            for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V += [r4(p[i] + r * (s * a[i] + t * b[i])) for i in range(3)]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): F += [o + q[0], o + q[2], o + q[1], o + q[0], o + q[3], o + q[2]]
    return {"type": "mesh", "verts": V, "faces": F}


# ---- SAN VITALE -----------------------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia, en and de; Deichmann 1969-89): a double octagon, the inner one on eight piers, the dome 15.70 m across, on seven sides of it niches of two storeys of arcades on two columns each,
# the ambulatory of two storeys; the chancel on the eighth under a groin vault, the apse three-sided outside; the stair towers 5.40 m; the narthex askew, touching the octagon at one corner only.
# +z the front (the south-west), -z the apse. ESTIMATED: the outer octagon (34.4 m across its faces), every height (dome's crown 25 m, roof's 28.6),
# columns, the narthex's length (26 m), the tower stairs. NOT BUILT: the medieval buttresses, the bell tower's top, the cloister; the chapels beside the apse stand as plain round rooms.
def vitale():
    S = Site("san-vitale", "Basilica of San Vitale"); D, A = S.D, S.D.add
    G = .1; F = .2; AI, AT_, AO, TO = 7.9, 9.4, 17.2, 1.0
    f8 = lambda k: (k - 1) % 8                                     # (the enclosure's face at angle k * 45 degrees from +z toward +x)
    def P(k, u, v, y, yaw=0.0, turn=0.0):
        a = k * math.pi / 4 + turn; return at(u * math.cos(a) + v * math.sin(a), y, -u * math.sin(a) + v * math.cos(a), a + yaw)
    def pts(k, uv, turn=0.0): return [(u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)) for a in [k * math.pi / 4 + turn] for u, v in uv]
    A("pavement", {"type": "prism", "plan": {"rect": [50, 62]}, "height": G, "at": [at(3, 0, 1)], "walked": True, "railing": False}, about="the lawns and paths round the church")
    A("floor", {"type": "prism", "plan": {"sides": 8, "radius": r4(AO / C8)}, "height": F - G, "at": [at(0, G, 0)], "walked": True, "railing": False}, about="THE FLOOR, marble inlay of the 6th and 16th centuries, a labyrinth before the chancel")
    H1, H2 = 5.6, 10.7                                             # under the gallery; the gallery's arcades' top, where the great arches spring
    # the inner octagon, its eight great arches, the drum
    great = [{"h": 14.4, "openings": [op(0, 5.0, 0, H2, ROUND, glass=False)]}, {"h": 7.2, "openings": [op(0, 1.7, 2.0, 3.7, ROUND)]}]
    A("octagon", {"type": "enclosure", "plan": {"sides": 8, "radius": r4(AT_ / C8)}, "thickness": r4(AT_ - AI), "height": 21.6, "tiers": great, "glass": True, "at": [at(0, F, 0)]}, about="THE EIGHT PIERS and their great arches, a window over each in the drum")
    rc = 2.5; vc = 9.2; ex = [k for k in range(8) if k != 4]
    wl = lambda h, spr, w=1.95: {"type": "wall", "width": rc, "height": h, "thickness": .55, "openings": [op(rc / 2, w, 0, spr, ROUND, glass=False)]}
    pl = lambda y: [P(k, (rc * math.cos(math.pi / 6)) * math.sin(q), vc + rc * math.cos(math.pi / 6) * math.cos(q), y, q) for k in ex for q in (-math.pi / 3, 0, math.pi / 3)]
    shift = lambda pls, t: [[r4(p[0] + t / 2 * math.sin(p[3])), p[1], r4(p[2] + t / 2 * math.cos(p[3])), p[3]] for p in pls]
    A("niches lower", {**wl(H1, 3.9), "at": shift(pl(F), .55)}, about="SEVEN NICHES swelling out of the octagon into the aisle behind, each on two columns below and two above"); A("niches upper", {**wl(H2 - H1 - .4, 3.3), "at": shift(pl(F + H1 + .4), .55)})
    cj = lambda y: [P(k, rc * math.sin(q), vc + rc * math.cos(q), y) for k in ex for q in (-math.pi / 6, math.pi / 6)]
    cr = lambda y: [P(k, s * (rc - .02), vc + .1, y) for k in ex for s in (-1, 1)]
    col = lambda h, r: {"type": "colonnade", "count": 1, "spacing": 1, "order": "corinthian", "columnR": r, "height": h, "sides": 20}
    A("columns lower", {**col(3.55, .27), "at": cj(F)}, about="columns of Proconnesian marble, their basket capitals cut to lace"); A("impost blocks lower", box(.78, .78, .42, cj(F + 3.55)), about="the impost blocks over them, with bishop Victor's monogram")
    A("columns upper", {**col(2.95, .23), "at": cj(F + H1 + .4)}); A("impost blocks upper", box(.66, .66, .38, cj(F + H1 + .4 + 2.95)))
    A("niche vaults", {"type": "dome", "radius": rc - .02, "thickness": .3, "sweep": .5, "cap": False, "head": ROUND, "at": [P(k, 0, vc, F + H2) for k in ex]})
    # the galleries: a sector of floor to each side, notched round its niche
    notch = [(-3.85, vc + .1), (-rc, vc + .1)] + [(rc * math.sin(q), vc + rc * math.cos(q)) for q in (-math.pi / 6, math.pi / 6)] + [(rc, vc + .1), (3.85, vc + .1)]
    vo = AO - TO + .15; ho = vo * T8; sector = notch + [(ho, vo), (-ho, vo)]
    for k in range(8):
        for nm, y, h in (("gallery", F + H1, .4), ("gallery ceiling", F + H2, .3)):
            polys = [sector] if k != 4 else [[(s * 3.72, vc + .1), (s * 3.85, vc + .1), (s * ho, vo), (s * 3.72, vo)] for s in (-1, 1)]
            for j, q in enumerate(polys): A(f"{nm} {k + 1}{'ab'[j] if len(polys) > 1 else ''}", {"type": "prism", "plan": pol(pts(k, q)), "height": h, "at": [at(0, y, 0)], "railing": False, **({"walked": True} if nm == "gallery" else {})}, about="THE GALLERY for the women, all round" if k == 0 and nm == "gallery" else None)
    # the outer octagon
    win = lambda u, sill=1.7, spr=3.4, w=1.35: op(u, w, sill, spr, ROUND); T1, T2 = H1 + .4, 5.3
    gw = [win(u, 1.0, 2.8) for u in (-3.6, 0, 3.6)]; FC = {}
    for k in range(8):
        lo, hi = [win(u) for u in (-3.6, 0, 3.6)], gw
        if k == 0: lo, hi = [win(-1.9), op(1.5, 1.7, 0, 2.6, ROUND, glass=False)], [op(-5.88, .85, 0, 2.05, FLAT, glass=False)] + gw[1:]
        if k == 1: lo, hi = [op(-1.5, 1.7, 0, 2.6, ROUND, glass=False), win(1.9)], gw[:2] + [op(5.88, .85, 0, 2.05, FLAT, glass=False)]
        FC[str(f8(k))] = [{"h": T1, "openings": lo}, {"h": T2, "openings": hi}]
    FC[str(f8(4))] = [op(-6.05, .7, 0, 2.1, FLAT, glass=False), op(0, 5.5, 0, 7.4, ROUND, glass=False), op(6.05, .7, 0, 2.1, FLAT, glass=False)]
    A("outer octagon", {"type": "enclosure", "plan": {"sides": 8, "radius": r4(AO / C8)}, "thickness": TO, "height": T1 + T2, "glass": True, "faces": FC, "at": [at(0, F, 0)]}, about="THE OUTER OCTAGON, of long thin bricks in thick mortar")
    A("pilaster strips", box(.7, .25, T1 + T2, [P(k, s * 5.3, AO + .1, F) for k in range(2, 8) if k != 4 for s in (-1, 1)] + [P(k, s * 1.85, AO + .1, F) for k in (2, 3, 5, 6, 7) for s in (-1, 1)]))
    cr8 = lambda a: [(a / C8 * math.sin((k + .5) * math.pi / 4), a / C8 * math.cos((k + .5) * math.pi / 4)) for k in range(8)]
    def skirt(a0, y0, a1, y1, only=range(8)):
        s = Skin(); p, q = cr8(a0), cr8(a1)
        for k in only: s.poly((p[k - 1][0], y0, p[k - 1][1]), (p[k][0], y0, p[k][1]), (q[k][0], y1, q[k][1]), (q[k - 1][0], y1, q[k - 1][1]))
        return s
    ye = F + T1 + T2; rf = skirt(AO + .5, ye, AT_, F + 14.2, [0, 1, 2, 3, 5, 6, 7]); e0, e1 = (AO + .5), AT_
    for s_ in (-1, 1): q = [(s_ * 4.1, ye, -e0), (s_ * e0 * T8, ye, -e0), (s_ * e1 * T8, F + 14.2, -e1), (s_ * e1 * T8, F + 14.2, -e1)] if e1 * T8 > 4.1 else [(s_ * 4.1, ye, -e0), (s_ * e0 * T8, ye, -e0), (s_ * 4.1, ye + (F + 14.2 - ye) * (e0 - 4.1 / T8) / (e0 - e1), -4.1 / T8)]; rf.poly(*(q if s_ < 0 else q[::-1]))
    A("aisle roof", rf.part(), about="the aisle's lean-to roof"); A("aisle eaves", {"type": "prism", "plan": {"sides": 8, "radius": r4((AO + .5) / C8), "well": {"radius": 15.6, "sides": 24}}, "height": .22, "at": [at(0, ye - .2, 0)], "railing": False})
    s = Skin(); yt = F + 21.6; p = cr8(AT_ + .55)
    for k in range(8): s.poly((p[k - 1][0], yt, p[k - 1][1]), (p[k][0], yt, p[k][1]), (0, yt + 6.8, 0))
    A("roof", s.part(), about="the tent roof that hides the dome"); A("eaves", {"type": "prism", "plan": {"sides": 8, "radius": r4((AT_ + .55) / C8), "well": {"radius": 7.4, "sides": 24}}, "height": .25, "at": [at(0, yt - .2, 0)], "railing": False})
    A("dome ring", {"type": "prism", "plan": {"sides": 8, "radius": r4((AI + .1) / C8), "well": {"radius": 7.8, "sides": 40}}, "height": .3, "at": [at(0, F + 18.95, 0)], "railing": False})
    A("dome", {"type": "dome", "radius": 7.85, "thickness": .3, "head": {"profile": "segmental", "rise": 5.6}, "at": [at(0, F + 19.25, 0)]}, about="THE DOME, 15.70 m across, light because it is built of clay TUBES pushed one into another; its painting is of 1780")
    # THE CHANCEL and the apse
    zi, zo = -(vc + .1), -(AO - .8); L = zi - zo; zm = (zi + zo) / 2
    tri = lambda spr: [op(L / 2 + q * 2.15, 1.75, 0, spr, ROUND, glass=False) for q in (-1, 0, 1)]
    for s_ in (-1, 1):
        nm = "left" if s_ < 0 else "right"
        A(f"chancel wall {nm}", {"type": "wall", "width": r4(L), "height": H1 + .4, "thickness": .8, "openings": tri(2.75), "at": [wall_at(s_ * 3.7, F, zm, Q, .8)]}, about="THE CHANCEL, three arches a side below and above" if s_ < 0 else None)
        A(f"chancel wall upper {nm}", {"type": "wall", "width": r4(L), "height": r4(H2 - H1 + .1), "thickness": .8, "openings": tri(2.6), "at": [wall_at(s_ * 3.7, F + H1 + .4, zm, Q, .8)]})
        A(f"chancel wall top {nm}", box(.8, r4(L + 1.0), 3.7, [at(s_ * 3.7, F + H2 + .5, zm - .5)]))
    cc = lambda y: [at(s_ * 3.7, y, zm + q * 1.075) for s_ in (-1, 1) for q in (-1, 1)]
    A("chancel columns", {**col(2.45, .24), "at": cc(F)}); A("chancel impost blocks", box(.78, .6, .32, cc(F + 2.45))); A("chancel columns upper", {**col(2.3, .2), "at": cc(F + H1 + .4)}); A("chancel impost blocks upper", box(.7, .5, .32, cc(F + H1 + 2.7)))
    A("chancel vault", {"type": "groin", "width": 6.6, "length": r4(L), "springing": 0, "across": ROUND, "along": {"profile": "segmental", "rise": 3.3}, "top": 3.7, "at": [at(0, F + H2 + .5, zm)]}, about="THE CHANCEL'S VAULT: four angels among leaves and peacocks hold up the crown with the LAMB")
    A("chancel end wall", box(8.2, 1.0, 14.4 - T1 - T2, [at(0, ye, -(AO - .5))]))
    A("chancel roof", {"type": "roof", "form": "gable", "width": 9.0, "length": 8.6, "pitch": 22, "at": [at(0, F + 14.4, -(AT_ + 4.1))]})
    ra = 3.2; t_ = .9; ro = ra + t_ / math.cos(math.pi / 6); za = -AO + .05; HA = 10.0
    op_ = [(-ro, za), (ro, za), (ro / 2, za - ro * math.sin(math.pi / 3)), (-ro / 2, za - ro * math.sin(math.pi / 3))]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(op_, op_[1:] + op_[:1])) > 0: op_ = op_[::-1]
    fl = [i for i, (a, b) in enumerate(zip(op_, op_[1:] + op_[:1])) if abs(a[1] - za) < .01 and abs(b[1] - za) < .01][0]
    A("apse", {"type": "enclosure", "plan": pol(op_), "thickness": t_, "height": HA + .4, "glass": True, "openings": [op(0, 1.15, 4.75, 6.3, ROUND)], "faces": {str(fl): [op(0, 5.5, 0, 9.2, FLAT, glass=False)]}, "at": [at(0, F, 0)]}, about="THE APSE, three-sided without and round within")
    A("apse floor", box(6.4, 3.2, .22, [at(0, G, za - 1.4)], walked=True)); A("conch", {"type": "dome", "radius": 2.78, "thickness": .25, "sweep": .5, "cap": False, "head": ROUND, "at": [at(0, F + 7.4, za, math.pi)]}, about="THE APSE'S MOSAIC: Christ, young, on the globe of the world, gives the crown to SAINT VITALIS; bishop Ecclesius brings him this church")
    s = Skin(); ev = [(x * 1.1, za + (z - za) * 1.1) for x, z in op_]
    for a, b in zip(ev, ev[1:] + ev[:1]): s.poly((a[0], F + HA + .4, a[1]), (b[0], F + HA + .4, b[1]), (0, F + 13.2, za + .1))
    A("apse roof", s.part())
    ip = ra * math.cos(math.pi / 6) - .04
    for s_, nm in ((-1, "justinian"), (1, "theodora")):
        q = math.pi - s_ * math.pi / 3; A(nm, box(2.5, .05, 1.25, [at(ip * math.sin(q) + s_ * .3 * math.cos(q), F + 2.8, za + ip * math.cos(q) - s_ * .3 * math.sin(q), q + math.pi)]), about="JUSTINIAN with bishop Maximian, his court and his guard, bringing the paten" if s_ < 0 else "THEODORA with her ladies, bringing the chalice; the three kings on the hem of her cloak")
    A("lunettes", box(.05, 5.6, 1.35, [at(s_ * 3.27, F + 4.0 + .15, zm) for s_ in (-1, 1)]), about="ABEL and MELCHIZEDEK at one altar; ABRAHAM, his three guests and Isaac")
    A("altar", box(1.9, 1.0, 1.0, [at(0, F, zm - .8)]), about="the altar, a slab of alabaster"); A("altar slab", box(2.1, 1.15, .1, [at(0, F + 1.0, zm - .8)])); A("chancel rail", box(2.0, .14, 1.0, [at(s_ * 2.15, F, zi + .3) for s_ in (-1, 1)]), about="the pierced marble screens")
    A("synthronon", box(1.4, .6, .5, [at(s_ * 1.5, F, za - 1.75, -s_ * math.pi / 6) for s_ in (-1, 1)]), about="the clergy's bench"); A("cathedra", box(.9, .7, 1.1, [at(0, F, za - 2.3)]))
    for s_ in (-1, 1): A(f"chapel {'left' if s_ < 0 else 'right'}", {"type": "enclosure", "plan": {"sides": 8, "radius": r4(3.6 / C8)}, "thickness": .7, "height": 6.4, "glass": True, "openings": [op(0, .9, 2.4, 3.6, ROUND)], "faces": {"7": [op(-s_ * 1.0, .7, 0, 2.1, FLAT, glass=False)], "1" if s_ < 0 else "5": [], "0" if s_ < 0 else "6": []}, "at": [at(s_ * 7.05, F, -AO - 3.6 + .05)]}, about="the two round chapels beside the apse" if s_ < 0 else None)
    A("chapel roofs", Mesh().lathe([(4.2, 0), (0, 2.3)], n=8).part(at=[at(s_ * 7.05, F + 6.4, -AO - 3.55, math.pi / 8) for s_ in (-1, 1)]))
    A("chapel floors", {"type": "prism", "plan": {"sides": 8, "radius": r4(3.5 / C8)}, "height": F - G, "at": [at(s_ * 7.05, G, -AO - 3.55) for s_ in (-1, 1)], "walked": True, "railing": False})
    # THE NARTHEX askew at the corner between two sides, a stair tower in each of the wedges it leaves
    tn = math.pi / 8; vN = AO / C8; NW, NL, NH = 26.0, 6.0, 6.6
    A("narthex", {"type": "enclosure", "plan": {"rect": [NW, NL]}, "thickness": .7, "height": NH, "glass": True, "faces": {"0": [win(u, 2.2, 4.0) for u in (-10.5, -7.0)] + [op(-3.5, 1.5, 0, 2.7, ROUND, glass=False), op(0, 2.0, 0, 3.2, ROUND, glass=False), op(3.5, 1.5, 0, 2.7, ROUND, glass=False)] + [win(u, 2.2, 4.0) for u in (7.0, 10.5)], "2": [op(-5.2, 1.6, 0, 2.6, ROUND, glass=False), op(5.2, 1.6, 0, 2.6, ROUND, glass=False)], "1": [win(0, 2.2, 4.0)], "3": [win(0, 2.2, 4.0)]}, "at": [P(0, 0, vN + NL / 2, F, 0, tn)]},
      about="THE NARTHEX, set askew so that it touches the octagon at one corner: from its two doors one comes in under two different sides, and nobody knows for certain why")
    A("narthex floor", box(NW, NL, F - G, [P(0, 0, vN + NL / 2, G, 0, tn)], walked=True)); A("narthex roof", {"type": "roof", "form": "gable", "width": NL + .8, "length": NW + .8, "pitch": 24, "at": [P(0, 0, vN + NL / 2, F + NH, Q, tn)]})
    cx, cz = vN * math.sin(tn), vN * math.cos(tn)
    for k, sg in ((0, -1), (1, 1)):
        nm = ("south", "east")[k]; e1 = (sg * math.cos(k * math.pi / 4), -sg * math.sin(k * math.pi / 4)); e2 = (sg * math.cos(tn), -sg * math.sin(tn)); LW = 11.4
        w = [(cx, cz), (cx + e1[0] * LW, cz + e1[1] * LW), (cx + e2[0] * LW, cz + e2[1] * LW)]
        A(f"wedge floor {nm}", {"type": "prism", "plan": pol(w), "height": F - G, "at": [at(0, G, 0)], "walked": True, "railing": False}); A(f"wedge roof {nm}", {"type": "prism", "plan": pol(w), "height": .3, "at": [at(0, F + 5.3, 0)], "railing": False})
        u = -sg * 7.12 + sg * 13.0; tw = {"sides": 16, "radius": r4(2.6 / math.cos(math.pi / 16))}
        A(f"stair tower {nm}", {"type": "enclosure", "plan": tw, "thickness": .5, "height": 13.4, "glass": False, "faces": {("3" if sg < 0 else "11"): [op(0, .8, 0, 2.0, ROUND, glass=False)], "7": [{"at": 0, "width": .85, "sill": H1 + .4, "springing": H1 + .4 + 2.05, "head": {"profile": "flat"}, "glass": False}], "0": [op(0, .3, 8.6, 9.6, ROUND, glass=False)], "15": [op(0, .3, 4.6, 5.6, ROUND, glass=False)]}, "at": [P(k, u, AO + 2.6, F)]},
          about="THE STAIR TOWERS, 5.40 m across, up to the gallery" if k == 0 else None)
        A(f"stair tower floor {nm}", {"type": "prism", "plan": tw, "height": F - G, "at": [P(k, u, AO + 2.6, G)], "walked": True, "railing": False})
        A(f"tower stair {nm}", {"type": "spiral-stair", "radius": 2.05, "newel": .3, "turn": 15, "top": H1 + .4, "rise": .19, "soffit": .22, "landing": 1.3, "hand": "right" if sg < 0 else "left", "at": [P(k, u, AO + 2.6, F, SPIN[k])]})
        A(f"stair tower roof {nm}", Mesh().lathe([(3.0, 0), (0, 2.6)], n=16).part(at=[P(k, u, AO + 2.6, F + 13.4, math.pi / 16)]))
    A("nave", {"type": "interior", "plan": {"sides": 8, "radius": r4(AI / C8)}, "height": 24, "at": [at(0, F, 0)]}); A("aisle", {"type": "interior", "plan": {"sides": 8, "radius": r4((AO - TO) / C8)}, "height": 10.7, "at": [at(0, F, 0)]}); A("chancel", {"type": "interior", "plan": {"rect": [6.6, 11.5]}, "height": 13, "at": [at(0, F, -14.5)]})
    # the mosaics that no pattern had
    GO = ["#c69a3a", "#dcb654", "#8f6a22", "#3f6b46", "#6fa06a", "#f2ead6", "#5a2f6b", "#2f4a86", "#c98f6a", "#7a2f2a", "#e8cf8a", "#4a3222"]
    def man(x, y, h, robe, hem=None, halo=True, hair=11, lean_=0, arm=0):
        L_ = [{"shape": "points", "points": [[-.17 * h, -.42 * h], [.17 * h, -.42 * h], [.12 * h, .27 * h], [-.12 * h, .27 * h]], "at": [r4(x), r4(y)], "rot": lean_, "fill": robe}] + [R(.012 * h, .6 * h, x + q * h, y - .08 * h, hem if hem is not None else 2) for q in (-.07, .0, .07)]
        if halo: L_ += [{"shape": "circle", "r": r4(.135 * h), "at": [r4(x), r4(y + .37 * h)], "fill": 9}, {"shape": "circle", "r": r4(.12 * h), "at": [r4(x), r4(y + .37 * h)], "fill": 10}]
        L_ += [{"shape": "ellipse", "rx": r4(.075 * h), "ry": r4(.09 * h), "at": [r4(x), r4(y + .385 * h)], "fill": hair}, {"shape": "ellipse", "rx": r4(.056 * h), "ry": r4(.075 * h), "at": [r4(x), r4(y + .365 * h)], "fill": 8}] + [R(.012 * h, .012 * h, x + q * h, y + .378 * h, 11) for q in (-.022, .022)]
        if arm: L_ += [{**R(.28 * h, .06 * h, x + arm * .2 * h, y + .1 * h, robe), "rot": arm * 14}, {"shape": "circle", "r": r4(.03 * h), "at": [r4(x + arm * .34 * h), r4(y + .135 * h)], "fill": 8}]
        return L_
    sp = {"field": "cloud", "colors": [0, 1], "freq": 6, "amount": .7}
    W, H = 8.73, 4.36
    conch = [sp, R(W, .9, 0, -H / 2 + .4, 3)] + [{"shape": "ellipse", "rx": .5, "ry": .28, "at": [r4(-4 + k * .62), r4(-H / 2 + .82 + .1 * (k % 2))], "fill": (4, 3)[k % 2]} for k in range(14)] + [{"shape": "circle", "r": .045, "at": [r4(-3.9 + k * .37), r4(-H / 2 + .5 + .22 * (k * 7 % 3) / 2)], "fill": (5, 9, 10)[k % 3]} for k in range(22)] \
        + [{"shape": "circle", "r": .62, "at": [0, -.95], "fill": 7}, {"shape": "circle", "r": .56, "at": [0, -.92], "fill": 7}] + man(0, .25, 1.75, 6, 0, hair=11) + [R(.09, .42, 0, .895, 9), R(.42, .09, 0, .9, 9)] + man(0, .25, 1.75, 6, 0, halo=False)[-5:] \
        + man(-1.0, -.35, 1.75, 5, 2) + man(1.0, -.35, 1.75, 5, 2) + [{**R(.16, 1.0, x + s * .33, -.25, 10), "rot": s * 14} for x in (-1.0, 1.0) for s in (-1, 1)] + man(-1.95, -.5, 1.6, 9, 10, arm=1) + man(1.95, -.5, 1.6, 6, 2, halo=False, arm=1) \
        + [R(.42, .26, 2.62, -.16, 5), {"shape": "points", "points": [[-.18, 0], [.18, 0], [0, .22]], "at": [2.62, .06], "fill": 9}, {"shape": "circle", "r": .13, "at": [-1.2, .02], "fill": 1}, {"shape": "circle", "r": .08, "at": [-1.2, .02], "fill": 0}] + [R(W, .1, 0, -H / 2 + .02, 9), R(W, .06, 0, -H / 2 + .12, 10)]
    W2, H2_ = 5.6, 1.35
    lun = [sp, R(W2, .3, 0, -.55, 3), R(.9, .45, 0, -.35, 5), R(.96, .06, 0, -.11, 9), {"shape": "circle", "r": .07, "at": [0, -.02], "fill": 10}, R(.05, .12, 0, -.03, 10)] + man(-.85, -.05, 1.05, 5, 9, halo=False, arm=1) + man(.85, -.05, 1.05, 6, 10, arm=-1) \
        + [R(.7, .5, -1.75, -.2, 11), {"shape": "points", "points": [[-.45, 0], [.45, 0], [0, .35]], "at": [-1.75, .05], "fill": 9}, R(.75, .55, 1.8, -.15, 5), {"shape": "points", "points": [[-.45, 0], [.45, 0], [0, .25]], "at": [1.8, .12], "fill": 7}] + [{"shape": "ellipse", "rx": .22, "ry": .11, "at": [x, -.42], "fill": 5} for x in (-2.45, 2.5)] + [R(.03, .16, x + q, -.55, 5) for x in (-2.45, 2.5) for q in (-.13, .13)] \
        + [{"shape": "ellipse", "rx": .3, "ry": .1, "at": [r4(-2.4 + k * .8), .52], "fill": (5, 7)[k % 2]} for k in range(7)] + [R(W2, .05, 0, .64, 9), R(W2, .05, 0, -.65, 9)]
    VS = 1.6; vl = [R(VS, VS, 0, 0, 0)] + [{"shape": "circle", "r": .34, "at": [x, y], "fill": 3} for x, y in ((-.4, -.4), (.4, .4))] + [{"shape": "circle", "r": .27, "at": [x, y], "fill": 0} for x, y in ((-.4, -.4), (.4, .4))] + [{"shape": "circle", "r": .34, "at": [x, y], "fill": 4} for x, y in ((-.4, .4), (.4, -.4))] + [{"shape": "circle", "r": .27, "at": [x, y], "fill": 1} for x, y in ((-.4, .4), (.4, -.4))] \
        + [q for x, y in ((-.4, -.4), (.4, .4)) for q in ({"shape": "ellipse", "rx": .12, "ry": .07, "at": [x, y], "fill": 7}, {"shape": "circle", "r": .04, "at": [x + .12, y + .08], "fill": 7}, {**R(.2, .05, x - .13, y - .07, 3), "rot": 32})] + [{"shape": "circle", "r": r_, "at": [x, y], "fill": f} for x, y in ((-.4, .4), (.4, -.4)) for r_, f in ((.11, 9), (.05, 10))] \
        + [{"shape": "ellipse", "rx": .07, "ry": .03, "at": [r4(x + .305 * math.cos(q)), r4(y + .305 * math.sin(q))], "rot": r4(math.degrees(q) + 60), "fill": 4 if (x > 0) == (y > 0) else 3} for x in (-.4, .4) for y in (-.4, .4) for q in [math.pi * j / 6 for j in range(12)]]
    add_patterns("panels", {"vitale conch": {"size": [W, H], "res": 2048, "palette": GO, "ground": 0, "_about": "San Vitale's apse: Christ on the globe between two angels, Vitalis receiving his crown, bishop Ecclesius with the church", "layers": conch},
                            "vitale abel": {"size": [W2, H2_], "res": 1024, "palette": GO, "ground": 0, "_about": "San Vitale's lunette: Abel and Melchizedek offering at one altar", "layers": lun},
                            "vitale vault": {"size": [VS, VS], "res": 1024, "palette": GO, "ground": 0, "_about": "San Vitale's chancel vault: rings of leaves with birds and flowers on gold", "layers": vl}})
    BR = ["#a9795a", "#8f6248", "#bd8f6e", "#cdbda4"]; MB = ["#d9d4c8", "#b9b1a3", "#eae6dc", "#8d8a84"]
    S.write("SAN VITALE, Ravenna (526-547, +z the front; begun under the Goths, hallowed under JUSTINIAN): an octagon within an octagon, plain brick without. Within, eight piers carry a DOME of clay tubes 15.70 m across; between them seven NICHES of two storeys of arches swell into the aisle and the gallery behind, so that no wall seems to end anywhere. "
            "The eighth side opens on the CHANCEL and its MOSAICS, the best kept of the age: Christ on the globe with Saint Vitalis; JUSTINIAN and THEODORA with their courts, who never saw the place; Abel and Melchizedek; the Lamb in a vault of leaves and birds. The NARTHEX stands askew at one corner, a stair tower either side. Charlemagne's chapel at Aachen was built after it. (tools/archgen/ravenna.py)",
            [{"parts": ["pavement"], "pattern": "materials/grass", "palette": "lawn"},
             {"parts": ["conch"], "side": "in", "map": "meridian", "count": 2, "offset": [0, -H / 2], "pattern": "panels/vitale conch"},
             {"parts": ["justinian"], "pattern": "mosaic/wall emperor", "map": "face", "align": "part", "scale": .9615}, {"parts": ["theodora"], "pattern": "mosaic/wall empress", "map": "face", "align": "part", "scale": .9615},
             {"parts": ["lunettes"], "pattern": "panels/vitale abel", "map": "face", "align": "part"},
             {"parts": ["chancel vault"], "pattern": "panels/vitale vault"},
             {"parts": ["chancel wall left", "chancel wall right", "chancel wall upper left", "chancel wall upper right", "chancel wall top left", "chancel wall top right", "chancel end wall"], "within": [-3.75, -17, 3.75, -9], "above": F + 3.9, "pattern": "panels/vitale vault"},
             {"parts": ["apse"], "side": "in", "above": F + 4.4, "pattern": "mosaic/gold ground"}, {"parts": ["outer octagon"], "within": [-3.4, -17.3, 3.4, -16], "above": F + 6.8, "pattern": "mosaic/gold ground"},
             {"parts": ["octagon"], "within": [-3.2, -9.45, 3.2, -7.8], "below": F + 13.5, "above": F + 10.0, "pattern": "mosaic/wall roundels", "scale": .8, "_about": "Christ and the apostles in roundels on the great arch"},
             {"parts": ["dome", "dome ring"], "side": "in", "pattern": "painted/rotonda dome", "_about": "the baroque painting"},
             {"parts": ["octagon"], "side": "in", "above": F + 13.6, "pattern": "painted/sanssouci stucco", "_about": "the drum's, of the same hands"},
             {"parts": ["floor", "narthex floor", "apse floor", "chapel floors", "wedge floor south", "wedge floor east", "stair tower floor south", "stair tower floor east"], "surface": "floor", "pattern": "floors/cosmati"},
             {"parts": [n for n in D.parts if n.startswith("gallery ") and "ceiling" not in n], "surface": "floor", "pattern": "floors/terracotta"},
             {"parts": ["octagon", "apse", "chancel wall left", "chancel wall right"], "side": "in", "below": F + 5.5, "pattern": "stone/revetment", "palette": ["#cfc3b2", "#a8876f", "#7f8a7a", "#e4dccd"], "_about": "slabs of veined marble, cut and opened like a book"},
             {"parts": ["impost blocks lower", "impost blocks upper", "chancel impost blocks", "chancel impost blocks upper", "chancel rail", "altar"], "pattern": "ornament/arabesque", "palette": MB, "scale": .35, "map": "face", "align": "part"},
             {"parts": [n + q for n in ("columns lower", "columns upper", "chancel columns", "chancel columns upper") for q in (" shafts", " bases", " capitals", " abaci")] + ["altar slab", "synthronon", "cathedra"], "pattern": "stone/marble", "palette": ["#cfccc6", "#a9a8a6", "#e2dfd9", "#7d7e80"], "_about": "Proconnesian marble, grey-veined"},
             {"parts": ["roof", "aisle roof", "chancel roof", "apse roof", "narthex roof", "chapel roofs", "stair tower roof south", "stair tower roof east"], "surface": "roof", "pattern": "roofs/coppi", "palette": "terracotta"},
             {"parts": ["roof", "aisle roof", "apse roof", "chapel roofs", "stair tower roof south", "stair tower roof east"], "pattern": "roofs/coppi", "palette": "terracotta"},
             {"parts": ["octagon"], "side": "in", "color": "#d9c9ae", "accent": "#bba887", "pat": "plaster"},
             {"parts": ["niches lower", "niches upper", "niche vaults", "chancel wall top left", "chancel wall top right"] + [n for n in D.parts if n.startswith("gallery ceiling")], "color": "#d9c9ae", "accent": "#bba887", "pat": "plaster"},
             {"parts": ["outer octagon", "apse", "narthex"], "side": "in", "color": "#d6c6aa", "accent": "#b9a685", "pat": "plaster"},
             {"pattern": "stone/brick", "palette": BR, "_about": "long thin bricks"}],
            {"color": BR[0], "accent": BR[3], "pat": "brick"}, era="547-today", region="Italy")


SPIN = [0.0, 0.0]


# ---- THE BASILICA CISTERN ----------------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia): 138 by 65 m, 336 marble columns 9 m high in twelve rows of twenty-eight, 4.9 m apart, brick walls 4 m thick with waterproof mortar, 52 steps down to it, two columns on MEDUSA HEADS, one on its
# side, one upside down; a column carved with "hen's eyes". x its length. ESTIMATED: the vaults' curve, water .35 m deep, the walkways. It is under the street: here
# it stands on the ground under a bank of earth, a door in its side to walk in by as well as the 52 steps from the top.
def cistern():
    S = Site("basilica-cistern", "Basilica Cistern"); D, A = S.D, S.D.add
    G, sp, nx, nz = .1, 4.9, 28, 12; H, VT = 9.0, 1.8; r = .38; xs = [(i - (nx - 1) / 2) * sp for i in range(nx)]; zs = [(j - (nz - 1) / 2) * sp for j in range(nz)]
    WX, WZ = (nx + 1) * sp, (nz + 1) * sp; T = 4.0; TOP = G + H + VT + .5
    A("floor", box(WX + 2 * T, WZ + 2 * T, G, [at(0, 0, 0)], walked=True), about="the floor of brick, bare again since 2020")
    med = {(0, nz - 1): 0, (0, nz - 2): 1}; eye = (9, 5); por = {(i, j) for i in range(nx) for j in range(nz)} - set(med) - {eye}
    cor = [p for p in sorted(por) if (p[0] * 7 + p[1] * 5) % 7 < 2]; dor = [p for p in sorted(por) if p not in set(cor)]
    pl = lambda q, y=G: [at(xs[i], y, zs[j]) for i, j in q]
    A("columns", {"type": "colonnade", "count": 1, "spacing": 1, "order": "doric", "carved": False, "columnR": r, "height": H - .45, "sides": 14, "at": pl(dor)}, about="THE COLUMNS, 336 of them in twelve rows of twenty-eight, 9 m high, out of older buildings all over the empire")
    A("corinthian columns", {"type": "colonnade", "count": 1, "spacing": 1, "order": "corinthian", "columnR": r, "height": H - .45, "sides": 14, "at": pl(cor)}, about="ninety-eight have Corinthian capitals"); A("impost blocks", box(1.0, 1.0, .45, pl(sorted(por) + list(med) + [eye], G + H - .45)))
    A("eye column", {"type": "colonnade", "count": 1, "spacing": 1, "order": "doric", "carved": False, "columnR": r + .06, "height": H - .45, "sides": 20, "at": pl([eye])}, about="THE COLUMN OF TEARS, carved with peacocks' eyes, always wet")
    A("medusa columns", {"type": "colonnade", "count": 1, "spacing": 1, "order": "doric", "carved": False, "columnR": r, "height": H - .45 - 1.35, "sides": 14, "at": pl(list(med), G + 1.35)})
    A("medusa sideways", {**medusa(side=True), "at": [at(xs[0], G, zs[nz - 1], Q)]}); A("medusa upside down", {**medusa(upside=True), "at": [at(xs[0], G, zs[nz - 2], Q)]}, about="THE TWO MEDUSAS under columns in the far corner, one on its side, one upside down: blocks to hand, or so that her look should turn no one to stone")
    gone = {(2, 0), (3, 0), (4, 0)}                                   # the bays the stair comes down through
    V = [at((i - nx / 2) * sp, G + H, (j - nz / 2) * sp) for i in range(nx + 1) for j in range(nz + 1) if (i, j) not in gone]
    A("vaults", {"type": "groin", "width": sp, "length": sp, "springing": 0, "head": {"profile": "segmental", "rise": 1.4}, "top": VT, "at": V}, about="the vaults of brick, thirteen by twenty-nine of them")
    A("tie rods", box(WX, .05, .05, [at(0, G + H + .02, z) for z in zs]), about="rods of stainless steel, put in in 2020-22 against the next earthquake"); A("tie rods across", box(.05, WZ - sp, .05, [at(x, G + H + .02, sp / 2) for x in xs]))
    A("walls long", box(WX + 2 * T, T, H + VT, [at(0, G, s * (WZ / 2 + T / 2)) for s in (-1, 1)]), about="walls of brick 4 m thick, lined with waterproof mortar"); A("wall west", box(T, WZ, H + VT, [at(-WX / 2 - T / 2, G, 0)]))
    A("wall east", {"type": "wall", "width": WZ, "height": H + VT, "thickness": T, "openings": [op(WZ / 2, 2.0, 0, 2.6, ROUND, glass=False)], "at": [wall_at(WX / 2 + T / 2, G, 0, Q, T)]})
    hx0, hx1 = (2 - nx / 2 - .5) * sp, (4 - nx / 2 + .5) * sp; hz0 = -WZ / 2; hz1 = hz0 + sp
    D.slabs("roof", [(-WX / 2 - T, -WZ / 2 - T, WX / 2 + T, hz0), (-WX / 2 - T, hz0, hx0, hz1), (hx1, hz0, WX / 2 + T, hz1), (-WX / 2 - T, hz1, WX / 2 + T, WZ / 2 + T)], G + H + VT, .5, about="the street's paving over it", walked=True)
    # 52 steps along the wall, in one flight with a landing halfway
    n = 26; yT = TOP - .1; ym = G + (yT - G) / 2; run = .27; w = 2.2; zc_ = hz0 + 1.25
    xa = hx1 - .15
    fl = lambda x, yb, yt: {"type": "flight", "width": w, "run": run, "rise": r4((yt - yb) / n), "base": r4(yb), "top": r4(yt), "landing": 0, "soffit": .3, "railing": True, "at": [at(x, 0, zc_ - w / 2, 0)]}
    # (a flight at yaw 0 climbs toward +x, its width on -z of its placement)
    A("steps lower", {**fl(xa - 2 * n * run - 1.3, G, ym), "at": [at(xa - 2 * n * run - 1.3, 0, zc_ + w / 2, 0)]}, about="THE FIFTY-TWO STEPS down from the street"); A("steps upper", {**fl(xa - n * run, ym, yT), "at": [at(xa - n * run, 0, zc_ + w / 2, 0)]})
    A("steps landing", box(1.32, w, .3, [at(xa - n * run - .65, ym - .3, zc_)], walked=True)); A("steps landing pier", box(1.0, w - .2, ym - .3 - G, [at(xa - n * run - .65, G, zc_)]))
    A("steps head", box(hx1 - xa + .1, w, .3, [at((hx1 + xa) / 2, yT - .3, zc_)], walked=True))
    rl = [[hx0, TOP + h, hz1, hx1, TOP + h, hz1] for h in (.5, 1.0)] + [[hx0, TOP + h, hz0, hx1, TOP + h, hz0] for h in (.5, 1.0)] + [[hx0, TOP + h, hz0, hx0, TOP + h, hz1] for h in (.5, 1.0)] + [[hx0 + q * (hx1 - hx0) / 6, TOP, z, hx0 + q * (hx1 - hx0) / 6, TOP + 1.0, z] for q in range(7) for z in (hz0, hz1)]
    A("hatch rail", rails([[r4(v) for v in b] for b in rl], .03))
    # the walkways over the water
    y = G + .55; WK = [(-WX / 2 + 1.0, -.9, WX / 2 - 3.2, .9), (-WX / 2 + 1.0, .9, -WX / 2 + 2.8, zs[-1] + 2.2), (hx0 - 2.0, hz0 + 2.6, hx0 - .3, -.9)]
    WK = [(xs[0] - 2.2, -.9, WX / 2 - 3.0, .9), (xs[0] - 2.2 + 3.2, .9, xs[0] - 2.2 + 4.6, zs[-1] + 2.0), (xs[4] + 1.6, hz0 + 3.0, xs[4] + 3.2, -.9)]
    D.slabs("walkways", WK, y - .1, .1, about="steel walkways, touching nothing of the old work", walked=True)
    A("walkway legs", box(.08, .08, .45, [at(x, G, z) for a, b, c, d in WK for x in [a + .15 + (c - a - .3) * i / max(1, round((c - a) / 4)) for i in range(max(1, round((c - a) / 4)) + 1)] for z in [b + .15 + (d - b - .3) * j / max(1, round((d - b) / 4)) for j in range(max(1, round((d - b) / 4)) + 1)]]))
    A("walkway ramp", box(3.0, 1.8, .28, [at(WX / 2 - 1.5, G, 0)], walked=True), about="a step down to the door")
    A("water", box(WX, WZ, .3, [at(0, G, 0)]), about="the water, kept a hand deep; it was 9 m once, eighty thousand tonnes of it")
    A("lamps", box(.18, .18, .06, [at(xs[i] + .7, G + .32, zs[j]) for i in range(nx) for j in range(nz) if (i + j) % 4 == 0]))
    A("cistern", {"type": "interior", "plan": {"rect": [WX, WZ]}, "height": 10.5, "at": [at(0, G, 0)]})
    # the bank of earth it lies in
    s = Skin(); a, b = WX / 2 + T, WZ / 2 + T; m = 14; dw = 2.2
    P = [(-a, -b), (a, -b), (a, b), (-a, b)]; O = [(-a - m, -b - m), (a + m, -b - m), (a + m, b + m), (-a - m, b + m)]; yy = G + H + VT
    for i in (0, 2, 3): j = (i + 1) % 4; s.poly((O[i][0], .02, O[i][1]), (P[i][0], yy, P[i][1]), (P[j][0], yy, P[j][1]), (O[j][0], .02, O[j][1]))
    for q in (-1, 1): p = [(a + m, .02, q * (b + m)), (a, yy, q * b), (a, yy, q * dw), (a + m, .02, q * dw)]; s.poly(*(p if q < 0 else p[::-1]))
    A("bank", s.part(walked=False), about="earth: the cistern is under the street, and cannot be sunk here")
    for q in (-1, 1):
        c = Skin(); p = [(a, 0, q * dw), (a + m, .02, q * dw), (a, yy, q * dw)]; c.poly(*(p if q > 0 else p[::-1])); A(f"cutting {'north' if q < 0 else 'south'}", c.part())
    A("way in", box(m + .2, 2 * dw + .1, G, [at(a + m / 2, 0, 0)], walked=True), about="the way in")
    MB = ["#cfcabd", "#aeb0a8", "#8f938c", "#e0dcd0"]; BR = ["#a5765a", "#8a5d45", "#bb8f70", "#c9b9a0"]
    ey = [{"shape": "ellipse", "rx": rx, "ry": ry, "at": [x, y_], "fill": f} for x, y_ in ((-.125, -.12), (.125, .13)) for rx, ry, f in ((.1, .14, 2), (.075, .105, 3), (.045, .06, 2), (.022, .028, 1))]
    add_patterns("stone", {"peacock eyes": {"size": [.5, .5], "palette": MB, "ground": 0, "_about": "hen's or peacock's eyes in rows, as on Theodosius's column and the cistern's", "layers": ey}})
    for n, a in (("medusa columns", "medusa upside down"), ("impost blocks", "medusa columns"), ("tie rods", "vaults"), ("tie rods across", "vaults"), ("steps landing pier", "floor"), ("steps landing", "steps landing pier"), ("steps lower", "steps landing"), ("steps upper", "steps landing")): D.build.remove(n); D.build.insert(D.build.index(a) + 1, n)
    S.write("THE BASILICA CISTERN, Istanbul (c. 532, JUSTINIAN; x its length): Yerebatan, the palace under the ground -- 138 by 65 m, 336 COLUMNS nine metres high in twelve rows of twenty-eight, standing in the water that came 19 km by aqueduct from the Belgrade forest for the Great Palace. The columns are out of older buildings, no two rows alike; "
            "in the far corner two stand on HEADS OF MEDUSA, one on its side and one upside down, and one is carved with eyes and always wet. FIFTY-TWO STEPS lead down. Forgotten after 1453, it was found again when people were seen fishing through the floors of their houses. It is under the street; here it lies in a bank of earth. (tools/archgen/ravenna.py)",
            [{"parts": ["bank"], "pattern": "materials/grass", "palette": "lawn"},
             {"parts": ["water"], "pattern": "materials/harbour water", "palette": ["#2f3b36", "#3b4a43", "#26302c", "#4d5d54"]},
             {"parts": ["eye column shafts"], "pattern": "stone/peacock eyes", "map": "revolve"},
             {"parts": [n + q for n in ("columns", "corinthian columns", "medusa columns", "eye column") for q in (" shafts", " bases", " capitals", " abaci")] + ["impost blocks", "medusa sideways", "medusa upside down"], "pattern": "stone/marble", "palette": MB},
             {"parts": ["walkways", "walkway legs", "walkway ramp", "tie rods", "tie rods across", "hatch rail"], "color": "#5b5e60", "accent": "#43474a", "pat": "metal"},
             {"parts": ["lamps"], "color": "#ffd9a0", "accent": "#ffb765", "pat": "plaster"},
             {"parts": ["roof", "way in"], "surface": "floor", "pattern": "floors/sampietrini", "palette": "basalt"},
             {"parts": ["floor"], "pattern": "floors/terracotta"},
             {"parts": ["steps lower", "steps upper", "steps landing", "steps head"], "pattern": "stone/ashlar", "palette": MB},
             {"parts": ["cutting north", "cutting south"], "pattern": "stone/rubble", "palette": "limestone"},
             {"pattern": "stone/brick", "palette": BR}],
            {"color": BR[0], "accent": BR[3], "pat": "brick"}, era="532-today", region="Turkey")


def medusa(side=False, upside=False):
    """a Gorgon's head as a block to stand a column on, 1.35 m high, its face toward local +z"""
    M = Mesh()
    def ball(cx, cy, cz, rx, ry, rz, n=14, m=8):
        M.rings([[(cx + rx * max(1e-6, math.sin(a)) * math.sin(b), cy + ry * math.cos(a), cz + rz * max(1e-6, math.sin(a)) * math.cos(b)) for b in [2 * math.pi * j / n for j in range(n)]] for a in [math.pi * i / m for i in range(m + 1)]], caps=False)
    ball(0, 0, .05, .5, .6, .5, 22, 14)                                                                            # the face: broad, its brow heavy
    ball(0, -.07, .54, .07, .17, .075, 10, 8); ball(0, -.2, .55, .1, .055, .07, 10, 6)                                 # the nose
    ball(0, -.33, .47, .16, .035, .06, 12, 6); ball(0, -.39, .455, .12, .04, .06, 12, 6); ball(0, -.52, .33, .19, .1, .14, 12, 6)
    for s in (-1, 1): ball(s * .19, .06, .47, .1, .05, .05, 12, 6); ball(s * .19, .06, .515, .035, .035, .02, 8, 5); ball(s * .19, .165, .48, .15, .035, .06, 12, 6); ball(s * .25, -.19, .34, .16, .16, .12, 12, 8)
    for k in range(17):                                                                                                    # the snakes of her hair, in coils back from the brow
        a = -2.3 + 4.6 * k / 16; wob = 1 if k % 2 else -1
        for j in range(9):
            t = j / 8; q = a + wob * .13 * math.sin(t * 5.5); rad = .5 + .13 * t; ball(rad * math.sin(q), .02 + rad * math.cos(q), .36 - .62 * t, .095 - .02 * t, .095 - .02 * t, .1, 7, 5)
        ball(.53 * math.sin(a), .02 + .53 * math.cos(a), .43, .075, .075, .09, 8, 5)
    ball(0, 0, -.25, .66, .66, .45, 18, 8)
    if side: M.V = [(y, -x, z) for x, y, z in M.V]
    if upside: M.V = [(-x, -y, z) for x, y, z in M.V]
    V = [c for x, y, z in M.V for c in (r4(max(-.7, min(.7, x))), r4(max(-.675, min(.675, y)) + .675), r4(max(-.68, z)))]
    return {"type": "mesh", "verts": V, "faces": [i for t in M.F for i in t]}


ALL = {"mausoleum-of-theodoric": theodoric, "san-vitale": vitale, "basilica-cistern": cistern}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
