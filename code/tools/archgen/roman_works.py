# ROMAN BUILDINGS BEYOND ROME (2026-12-26):
#   maison-carree       Nimes, c. AD 4-7 -- the best kept temple of all
#   library-of-celsus   Ephesus, c. AD 117-125 -- whole, as it was before the fire of 262
#   porta-nigra         Trier, from AD 170 -- as it stands
#     python3 code/tools/archgen/roman_works.py [name...]
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, op, at, ROUND, FLAT, wall_at
from arches import text
from monument import Site, box, add_patterns, R
from passage_tombs import Skin
from statuary import statue, FACE_PZ

Q = math.pi / 2


def climb(x, z, w, y0, y1, run=.3, rise=.19, **kw):
    """a flight from z going toward -z, `w` wide, centred on x; returns it and where it ends"""
    n = round((y1 - y0) / rise)
    return {"type": "flight", "width": r4(w), "run": run, "rise": r4((y1 - y0) / n), "base": r4(y0), "top": r4(y1), "landing": 0, "railing": False, "at": [at(x + w / 2, 0, z, Q)], **kw}, z - n * run


# ---- THE MAISON CARREE -----------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia, en and fr; Amy & Gros 1979): 26.42 by 13.54 m on a podium 2.85 m high, thirty Corinthian columns 9 m high -- six across, eleven
# along -- ten of them free round a porch three bays deep, twenty engaged in the cella's wall; the cella 10.5 by 16 m inside, its door 6.87 by 3.27 m;
# fifteen steps. The dedication as Seguier read it in 1758 from the holes of its lost bronze letters. +z the porch (the north). ESTIMATED: column .90 m
# thick, entablature 2.1 m with its cornice, pitch 16 degrees, the cheeks of the stair.
def maison():
    S = Site("maison-carree", "Maison Carree"); D, A = S.D, S.D.add
    W, L, PH, G, H, r = 13.54, 26.42, 2.85, .1, 9.0, .45; F = G + PH; ins = .62; dx = (W - 2 * ins) / 5; dz = (L - 2 * ins) / 10; X, Z = W / 2 - ins, L / 2 - ins
    A("pavement", box(30, 46, G, [at(0, 0, 3)], walked=True), about="the forum's floor, laid bare again in 1990")
    A("podium", box(W, L, PH - .3, [at(0, G, 0)]), about="THE PODIUM, 2.85 m high"); A("podium foot", box(W + .4, L + .4, .4, [at(0, G, 0)])); A("podium cap", box(W + .36, L + .36, .3, [at(0, F - .3, 0)], walked=True))
    st, _ = climb(0, L / 2 + .18 + 15 * .31, W - 2.6, G, F, run=.31); A("steps", {**st, "ground": 0}, about="FIFTEEN STEPS, an odd number, so that the right foot that began the climb also entered the temple")
    A("stair cheeks", box(1.25, 4.4, PH, [at(s * (W / 2 - .62), G, L / 2 + 2.3) for s in (-1, 1)]))
    free = [at(-X + i * dx, F, Z) for i in range(6)] + [at(s * X, F, Z - k * dz) for s in (-1, 1) for k in (1, 2)]
    eng = [at(s * X, F, Z - k * dz) for s in (-1, 1) for k in range(3, 11)] + [at(-X + i * dx, F, -Z) for i in range(1, 5)]
    col = {"type": "colonnade", "count": 1, "spacing": 1, "order": "corinthian", "columnR": r, "height": H, "sides": 24}
    A("porch columns", {**col, "at": free}, about="TEN FREE COLUMNS of the porch, three bays deep"); A("engaged columns", {**col, "at": eng}, about="TWENTY MORE half sunk in the cella's wall: a ring of columns for the eye alone (pseudoperipteral)")
    zc = Z - 3 * dz; t = .9; cl = zc + Z
    A("cella walls", box(t, cl, H, [at(s * (X - t / 2 + .02), F, (zc - Z) / 2) for s in (-1, 1)]), about="THE CELLA, its joints cut to look like a smaller masonry")
    A("cella back", box(2 * X, t, H, [at(0, F, -Z + t / 2 - .02)]))
    A("cella front", {"type": "wall", "width": r4(2 * X - 2 * t), "height": H, "thickness": t, "openings": [op(X - t, 3.27, 0, 6.87, FLAT, glass=False)], "beam": 7.8, "at": [wall_at(0, F, zc - t / 2, 0, t)]}, about="the door wall")
    A("door frame", box(.42, .16, 6.87, [at(s * (3.27 / 2 + .21), F, zc + .06) for s in (-1, 1)])); A("door lintel", box(4.3, .2, .5, [at(0, F + 6.87, zc + .08)])); A("door cornice", box(4.9, .5, .3, [at(0, F + 7.75, zc + .2)])); A("door consoles", box(.3, .4, .9, [at(s * 2.05, F + 6.87, zc + .16) for s in (-1, 1)]))
    A("door leaves", box(1.6, .12, 6.8, [at(s * 1.62, F, zc - t - .8, s * Q) for s in (-1, 1)]), about="its leaves, of 1824, standing open")
    d = .92
    for nm, y, h, o in (("architrave", 0, .62, 0), ("frieze", .62, .62, -.03), ("dentils", 1.24, .22, .16), ("cornice", 1.46, .56, .52)):
        w, l = 2 * X + d + 2 * o, 2 * Z + d + 2 * o; k = d + 2 * o
        A(nm, box(w, k, h, [at(0, F + H + y, s * (l / 2 - k / 2)) for s in (-1, 1)]), about={"frieze": "THE FRIEZE of acanthus scrolls, on three sides; on the front the bronze letters stood"}.get(nm))
        A(nm + " sides", box(k, r4(l - 2 * k), h, [at(s * (w / 2 - k / 2), F + H + y, 0) for s in (-1, 1)]))
    ye = F + H + 2.02
    t1 = text(S, "inscription", ["C CAESARI AVGVSTI F COS L CAESARI AVGVSTI F COS DESIGNATO"], F + H + .79, .3, .5, Z + d / 2 - .02, 11.4, about="TO GAIUS CAESAR, SON OF AUGUSTUS, CONSUL; TO LUCIUS CAESAR, SON OF AUGUSTUS, CONSUL DESIGNATE ...")
    t2 = text(S, "inscription foot", ["PRINCIPIBVS IVVENTVTIS"], F + H + .18, .3, .5, Z + d / 2, 6.0, about="... THE PRINCES OF YOUTH")
    A("ceiling", {"type": "coffered-ceiling", "width": r4(2 * X - 2 * t), "length": r4(cl - 2 * t), "thickness": .5, "nx": 6, "nz": 9, "at": [at(0, F + H, (zc - Z) / 2)]}, about="the cella's ceiling")
    A("porch ceiling", {"type": "coffered-ceiling", "width": r4(2 * X - d), "length": r4(3 * dz - d / 2 + .0), "thickness": .5, "nx": 6, "nz": 4, "at": [at(0, F + H + .3, (Z - d / 2 + zc) / 2)]}, about="the porch's coffers, of the 1820s")
    A("roof", {"type": "roof", "form": "gable", "width": r4(2 * X + d + 1.04), "length": r4(2 * Z + d + 1.04), "pitch": 16, "rake": {"h": .5, "out": .12}, "at": [at(0, ye, 0)]}, about="the roof, laid new with Roman tiles in 1992")
    A("cella", {"type": "interior", "plan": {"rect": [10.5, 16]}, "height": 8.8, "at": [at(0, F, (zc - Z) / 2)]})
    A("cella floor", box(10.5, 16.1, .02, [at(0, F, (zc - Z) / 2)], walked=True))
    ST = ["#dcd2ba", "#c7bb9f", "#a4977b", "#ece4d2"]
    S.write("THE MAISON CARREE, Nimes (c. AD 4-7; +z the porch), the best kept temple of the Roman world: 26.42 by 13.54 m on a PODIUM 2.85 m high with fifteen steps at its front only, thirty CORINTHIAN columns, ten round a deep PORCH and twenty half sunk in the walls of the CELLA, "
            "a frieze of acanthus scrolls, and across the front the dedication to GAIUS AND LUCIUS CAESAR, Augustus's heirs, both dead before they were twenty-four. It has been consuls' hall, stable, church, archive and museum, which kept it whole; Jefferson modelled Virginia's Capitol on it, Paris the Madeleine. (code/tools/archgen/roman_works.py)",
            [{"parts": ["pavement"], "pattern": "floors/flagstones", "palette": ["#cfc8b8", "#bdb5a3", "#ded8ca", "#a59c89"], "scale": 1.4},
             {"parts": t1 + t2, "color": "#6b5a3e", "accent": "#4f4230", "pat": "marble"},
             {"parts": ["roof"], "surface": "wall", "pattern": "stone/ashlar", "palette": ST},
             {"parts": ["roof"], "pattern": "roofs/coppi", "palette": "terracotta"},
             {"parts": ["frieze sides", "frieze"], "pattern": "ornament/arabesque border", "palette": ST, "scale": .62, "align": "part", "_about": "acanthus scrolls"},
             {"parts": ["porch columns shafts", "engaged columns shafts"], "count": 24, "pattern": "stone/fluted", "palette": ST},
             {"parts": ["door leaves"], "pattern": "timber/panelling", "palette": ["#5a4632", "#46362a", "#6d573f", "#372a1f"]},
             {"parts": ["cella floor"], "pattern": "floors/flagstones", "palette": ["#cabfa8", "#b5a98f", "#d9d0bc", "#968a70"]},
             {"parts": ["ceiling", "porch ceiling"], "color": "#d9cfb8", "accent": "#b9ac8f", "pat": "plaster"},
             {"parts": ["dentils", "dentils sides"], "pattern": "stone/fluted", "count": 60, "palette": ST},
             {"pattern": "stone/ashlar", "palette": ST, "scale": 1.0, "_about": "the soft white stone of Lens"}],
            {"color": ST[0], "accent": ST[2], "pat": "ashlar"}, era="5-today", region="France")


# ---- THE LIBRARY OF CELSUS -----------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia, de and en; Wilberg 1953): the front 21 m long and over 16 high, nine steps between statue bases, eight columns below and eight above on forward-breaking
# entablatures, the space before the wall 2.5 m; the room 16.7 by 10.9 m, its apse 4.5 m wide, ten niches a storey 2.55 by 1.10 by 0.58 m; double walls; the crypt with
# Celsus's sarcophagus under the apse. +z the east (the front). ESTIMATED: three storeys of niches (two are sure), every height, the galleries, the stairs in the wall's
# hollow, the ceiling and roof; the crypt is lower than it was, over the ground here. NOT BUILT: the columns' false perspective, the Greek inscriptions.
def celsus():
    S = Site("library-of-celsus", "Library of Celsus"); D, A = S.D, S.D.add
    G, F, H = .1, 1.95, 4.1; hx, z1 = 8.35, -11.9; T, C = .75, .9; xo = hx + T + C
    zf = 3.2
    A("pavement", box(34, 32, G, [at(0, 0, -4)], walked=True), about="the marble court at the foot of Curetes Street")
    # the platform, in blocks round the crypt and the way down to it
    xn = hx + T
    P0 = [(-xo - .5, -12.65, xn, zf), (xn, -3.0, xo + .5, zf), (-xo - .5, -15.8, -1.9, -12.65), (1.9, -13.5, xn, -12.65), (1.9, -15.8, xo + .5, -14.6), (-1.9, -15.8, 1.9, -15.05)]
    D.slabs("platform", [(a, b, c, d) for a, b, c, d in P0], G, F - G, about="THE PLATFORM", walked=True)
    A("outer footing", box(.5, 11.6, F - G, [at(xo + .25, G, -8.8)])); A("crypt roof", box(xn + 1.9, 2.4, .12, [at((xn - 1.9) / 2, F - .12, -13.85)], walked=True))
    st, _ = climb(0, zf + 9 * .33, 17.6, G, F, run=.33, rise=.205); A("steps", {**st, "ground": 0}, about="NINE STEPS; on the second from the top someone scratched a menorah")
    A("statue bases", box(1.7, 2.9, F - G + .15, [at(s * 9.65, G, zf + 1.45) for s in (-1, 1)]), about="the great bases either side, inscribed in Greek and in Latin with Celsus's offices")
    # THE FRONT WALL
    fw = 2 * (xo + .5); cx = lambda x: fw / 2 + x
    DR = [(0, 2.5, 3.75), (-5.45, 1.9, 3.5), (5.45, 1.9, 3.5)]; NX = (-8.15, -2.75, 2.75, 8.15)
    w = lambda y, h, ops: {"type": "wall", "width": r4(fw), "height": h, "thickness": 1.0, "openings": ops, "at": [wall_at(0, y, -.5, 0, 1.0)]}
    A("front 1", w(F, H, sorted([op(cx(x), a, 0, b, FLAT, glass=False) for x, a, b in DR] + [op(cx(x), 1.25, .95, 3.0, ROUND, glass=False) for x in NX], key=lambda o: o["at"])), about="THE FRONT, of marble, three doors toward the morning sun")
    A("front 2", w(F + H, H, [op(cx(x), 1.7, .4, 1.95, FLAT, glass=False) for x in (-5.45, 0, 5.45)])); A("front 3", w(F + 2 * H, H, [op(cx(x), 1.7, .95, 3.4, FLAT, glass=False) for x in (-5.45, 0, 5.45)])); A("front 4", w(F + 3 * H, 1.9, []))
    A("niche backs", box(1.5, .4, 2.9, [at(x, F + .85, -.8) for x in NX]))
    A("door frames", box(.3, .16, 3.6, [at(x + s * (a / 2 + .15), F, .06) for x, a, _ in DR for s in (-1, 1)])); A("door lintels", box(3.1, .22, .42, [at(x, F + b, .08) for x, _, b in DR]))
    CXL = [s * x for s in (-1, 1) for x in (1.65, 3.85, 7.05, 9.25)]; zc = 1.75
    A("pedestals", box(1.0, 1.0, .95, [at(x, F, zc) for x in CXL])); A("lower columns", {"type": "colonnade", "count": 1, "spacing": 1, "order": "corinthian", "columnR": .36, "height": 6.05, "sides": 24, "at": [at(x, F + .95, zc) for x in CXL]}, about="EIGHT COLUMNS below, two and two before the statues, their capitals composite")
    A("pilasters", box(.62, .2, 7.0, [at(x, F, .1) for x in CXL]))
    y = F + 7.0
    A("lower entablature", box(3.2, 2.2, .85, [at(x, y, 1.1) for x in NX]), about="the ENTABLATURE breaking forward over each pair"); A("lower cornice", box(3.6, 2.45, .3, [at(x, y + .85, 1.22) for x in NX]))
    A("entablature back", box(fw, .4, .85, [at(0, y, .2)])); A("cornice back", box(fw, .7, .3, [at(0, y + .85, .35)]))
    y += 1.15
    A("upper pedestals", box(.9, .9, .9, [at(x, y, zc) for x in CXL])); A("upper columns", {"type": "colonnade", "count": 1, "spacing": 1, "order": "corinthian", "columnR": .28, "height": 4.2, "sides": 24, "at": [at(x, y + .9, zc) for x in CXL]}, about="eight more above, Corinthian, but coupled the other way, over the doors")
    y2 = y + 5.1
    A("upper entablature centre", box(4.2, 2.1, .6, [at(0, y2, 1.05)])); A("upper entablature sides", box(4.1, 2.1, .6, [at(s * 5.45, y2, 1.05) for s in (-1, 1)])); A("upper entablature ends", box(.95, 2.1, .6, [at(s * 9.25, y2, 1.05) for s in (-1, 1)]))
    A("upper cornice centre", box(4.7, 2.35, .2, [at(0, y2 + .6, 1.17)])); A("upper cornice sides", box(4.6, 2.35, .2, [at(s * 5.45, y2 + .6, 1.17) for s in (-1, 1)])); A("upper cornice ends", box(1.3, 2.35, .2, [at(s * 9.25, y2 + .6, 1.17) for s in (-1, 1)]))
    seg = [[r4(2.3 * math.sin(a)), r4(3.2 * math.cos(a) - 3.2 * math.cos(math.asin(2.3 / 3.2)))] for a in [math.asin(2.3 / 3.2) * (k / 6 - 1) for k in range(13)]]
    A("round pediments", {"type": "screen", "t": 2.2, "outline": seg, "at": [at(s * 5.45, y2 + .8, 1.15) for s in (-1, 1)]}, about="PEDIMENTS round and pointed by turns")
    A("pointed pediment", {"type": "screen", "t": 2.2, "outline": [[-2.35, 0], [0, 1.05], [2.35, 0]], "at": [at(0, y2 + .8, 1.15)]})
    A("upper cornice back", box(fw, .6, .2, [at(0, y2 + .6, .3)]))
    # the statues: four virtues below, Celsus and his son above
    VT = (("sophia", "SOPHIA, wisdom"), ("arete", "ARETE, excellence"), ("ennoia", "ENNOIA, judgement"), ("episteme", "EPISTEME, knowledge"))
    A("niche plinths", box(1.0, .5, .3, [at(x, F + .95, -.33) for x in NX]))
    for i, ((n, a), x) in enumerate(zip(VT, NX)): A(n, statue((x, r4(F + 1.25), -.33), kind="woman", pose=("contrapposto", "stand")[i % 2], style="greek", stone="marble", scale=1.02, seed=117 + i, face=FACE_PZ), about=a + " (the originals are in Vienna)")
    A("podia", box(1.1, .9, 1.0, [at(x, y, .75) for x in (-7.4 + .15, -2.75, 2.75, 7.25)]))
    for i, x in enumerate((-7.25, -2.75, 2.75, 7.25)): A(f"celsus statue {i + 1}", statue((x, r4(y + 1.0), .75), kind="man", pose=("stand", "contrapposto")[i % 2], style="roman", stone="marble", scale=1.12, seed=92 + i // 3, face=FACE_PZ), about="TIBERIUS JULIUS CELSUS Polemaeanus, consul in 92, governor of Asia; three of him, and his son Aquila who built this" if i == 0 else None)
    # THE ROOM: an inner wall with the niches, a hollow behind it, an outer wall
    ND = (-3.35, -6.45, -9.55); Lz = -1.0 - z1; zm = (z1 - 1.0) / 2; u = lambda z: Lz / 2 + (zm - z)
    doors = {(-1, 0): -1.75, (1, 0): -1.75, (-1, 1): -11.2, (1, 1): -1.75, (1, 2): -11.2}
    for lv in range(3):
        yy = F + lv * H
        for s in (-1, 1):
            o = [op(u(z), 1.1, .9, 3.45, FLAT, glass=False) for z in ND] + ([op(u(doors[s, lv]), .8, 0, 2.2, FLAT, glass=False)] if (s, lv) in doors else [])
            A(f"side wall {'north' if s > 0 else 'south'} {lv + 1}", {"type": "wall", "width": Lz, "height": H, "thickness": T, "openings": sorted(o, key=lambda q: q["at"]), "at": [wall_at(s * (hx + T / 2), yy, zm, Q, T)]},
              about="THE INNER WALL with its niches; between it and the outer one a hollow keeps the damp from the books, and holds the stairs" if s < 0 and lv == 0 else None)
        ww = hx + T - 2.25
        A(f"back wall {lv + 1}", {"type": "wall", "width": r4(ww), "height": H, "thickness": T, "openings": [op(ww / 2 + q, 1.1, .9, 3.45, FLAT, glass=False) for q in (-1.4, 1.2)], "at": [wall_at(s * (2.25 + ww / 2), yy, z1 - T / 2, 0, T) for s in (-1, 1)]})
    # (its niches in each half stand at the same places from the half's left end)
    bx = [s * (2.25 + ww / 2) + q for s in (-1, 1) for q in (-1.4, 1.2)]
    A("apse arch", {"type": "wall", "width": 4.5, "height": 1.6, "thickness": T, "openings": [], "at": [wall_at(0, F + 3 * H - 1.6, z1 - T / 2, 0, T)]})
    A("cupboards", box(1.1, .36, 2.55, [at(x, F + lv * H + .9, z1 - .26) for x in bx for lv in range(3)]), about="THE ARMARIA: thirty cupboards let into the walls, for some twelve thousand scrolls")
    A("cupboards sides", box(1.1, .36, 2.55, [at(s * (hx + .26), F + lv * H + .9, z, -s * Q) for s in (-1, 1) for z in ND for lv in range(3)]))
    A("podium bench", box(.55, r4(ND[0] - ND[2] + 1.9), .55, [at(s * (hx - .27), F, ND[1]) for s in (-1, 1)]), about="the step along the walls to reach them by")
    A("podium bench back", box(4.2, .55, .55, [at(s * 5.7, F, z1 + .27) for s in (-1, 1)]))
    n = 8; Ra = 2.25; aw = 2 * (Ra + .5) * math.tan(math.pi / n / 2)
    A("apse", box(r4(aw), .5, 3 * H - 2.6, [at((Ra + .25) * math.cos(b), F, z1 - T - (Ra + .25) * math.sin(b), b + Q) for b in [math.pi * (k + .5) / n for k in range(n)]]), about="THE APSE, 4.5 m wide")
    A("apse vault", {"type": "dome", "radius": Ra, "thickness": .4, "sweep": .5, "head": ROUND, "cap": False, "at": [at(0, F + 3 * H - 2.6, z1 - T, math.pi)]})
    A("apse jambs", box(.3, T, 3 * H - 1.6, [at(s * 2.4, F, z1 - T / 2) for s in (-1, 1)]))
    A("statue base", box(1.3, 1.3, 1.3, [at(0, F, z1 - T - .9)])); A("athena", statue((0, r4(F + 1.3), r4(z1 - T - .9)), kind="woman", pose="guard", style="greek", stone="marble", scale=1.75, seed=9, face=FACE_PZ, hold={"R": "items/weapons/spear"}), about="a statue in the apse: Celsus, or as some think MINERVA")
    A("masonry", box(hx + T - 2.8, 2.6, 3 * H, [at(s * (2.8 + (hx + T - 2.8) / 2), F, z1 - T - 1.35) for s in (-1, 1)]), about="the masonry either side of the apse")
    A("outer walls", box(.5, 14.8, 3 * H + .6, [at(s * (xo + .25), F, -8.4) for s in (-1, 1)]), about="the plain OUTER WALL"); A("outer back", box(2 * xo, .5, 3 * H + .6, [at(0, F, -15.55)]))
    # stairs in the hollow
    xc = hx + T + C / 2
    f1, e1 = climb(-xc, -3.0, C - .04, F, F + H, rise=.195); A("stair up", {**f1, "soffit": .16}, about="the stair in the wall's hollow, up to the first gallery")
    f2, e2 = climb(xc, -3.0, C - .04, F + H, F + 2 * H, rise=.195); A("stair to the second gallery", {**f2, "soffit": .16})
    A("stair landings", box(C, r4(e1 - z1), .16, [at(-xc, F + H - .16, (e1 + z1) / 2), at(xc, F + 2 * H - .16, (e2 + z1) / 2)], walked=True)); A("stair head", box(C, 2.0, .16, [at(xc, F + H - .16, -2.0)], walked=True))
    nst = 9; A("stair down", {"type": "flight", "width": C, "run": .3, "rise": r4((F - G) / nst), "base": G, "top": F, "landing": 0, "railing": False, "at": [at(xc - C / 2, 0, -3.0 - nst * .3, -Q)]}, about="the way down behind the wall to the crypt")
    # the galleries
    g = 1.25; GR = [(-hx, z1, -hx + g, -1.0), (hx - g, z1, hx, -1.0), (-hx + g, -1.0 - g, hx - g, -1.0), (-hx + g, z1, -2.45, z1 + g), (2.45, z1, hx - g, z1 + g)]
    gc = [(s * (hx - g + .22), z) for s in (-1, 1) for z in (-2.05, -4.9, -8.0, -10.85)] + [(s * x, -2.05) for s in (-1, 1) for x in (2.6,)] + [(s * x, z1 + g - .2) for s in (-1, 1) for x in (2.7, 4.9)]
    for lv in (0, 1):
        D.slabs(f"gallery {lv + 1}", GR, F + (lv + 1) * H - .35, .35, about="THE GALLERIES before the upper cupboards, on slender columns" if lv == 0 else None, walked=True)
        A(f"gallery columns {lv + 1}", {"type": "colonnade", "count": 1, "spacing": 1, "order": ("ionic", "corinthian")[lv], "columnR": .19, "height": H - .35, "sides": 20, "at": [at(x, F + lv * H, z) for x, z in gc]})
        yy = F + (lv + 1) * H; rx = hx - g + .06
        A(f"gallery rails {lv + 1}", box(.09, r4(Lz - 2 * g + .1), .95, [at(s * rx, yy, zm) for s in (-1, 1)])); A(f"gallery rails front {lv + 1}", box(2 * rx, .09, .95, [at(0, yy, -1.0 - g + .06)])); A(f"gallery rails back {lv + 1}", box(r4(rx - 2.45), .09, .95, [at(s * (rx + 2.45) / 2, yy, z1 + g - .06) for s in (-1, 1)])); A(f"gallery rail ends {lv + 1}", box(.09, g, .95, [at(s * 2.5, yy, z1 + g / 2) for s in (-1, 1)]))
    yc = F + 3 * H
    A("ceiling", {"type": "coffered-ceiling", "width": 2 * hx, "length": Lz, "thickness": .6, "nx": 9, "nz": 6, "at": [at(0, yc, zm)]}, about="the flat ceiling, gilt coffers")
    A("wall heads", box(2 * xo, 3.4, .6, [at(0, yc, z1 - 1.7)])); A("wall heads sides", box(T + C, Lz, .6, [at(s * (hx + (T + C) / 2), yc, zm) for s in (-1, 1)]))
    A("roof", {"type": "roof", "form": "hip", "width": r4(fw + .6), "length": 15.2, "pitch": 14, "at": [at(0, yc + .6, -8.5)]}, about="its low roof, out of sight behind the front")
    A("hall floor", box(2 * hx, Lz, .02, [at(0, F, zm)], walked=True)); A("hall", {"type": "interior", "plan": {"rect": [2 * hx, Lz]}, "height": 3 * H, "at": [at(0, F, zm)]})
    # reading tables and the crypt
    A("tables", {"type": "component", "use": "furniture/table", "params": {}, "at": [at(x, F + .02, z) for x in (-3.4, 0, 3.4) for z in (-5.4, -8.2)]}, about="tables to unroll a book on: none was lent out")
    A("sarcophagus", box(2.5, 1.0, .85, [at(0, G, -14.35)]), about="CELSUS'S SARCOPHAGUS, garlands, Erotes and Nikes on its sides, the lead coffin still in it when it was opened in 1904"); A("sarcophagus lid", {"type": "roof", "form": "gable", "width": 1.1, "length": 2.6, "pitch": 24, "at": [at(0, G + .85, -14.35, Q)]})
    A("crypt", {"type": "interior", "plan": {"rect": [3.8, 2.4]}, "height": 1.7, "at": [at(0, G, -13.85)]})
    M = ["#ded6c8", "#cbc1b0", "#a89d8a", "#eee8dc"]; IV = ["#e6d9c3", "#cfa07a", "#8f4a34", "#f1e8d8"]
    WD = ["#4a3422", "#5e432c", "#2a1c12", "#e3d2a8", "#c9b27f", "#8c2f22"]
    sc = [R(1.1, 2.55, 0, 0, 0)]
    for j in range(6):
        yy = -1.06 + j * .41; sc += [R(.94, .35, 0, yy, 2)]; g_ = random.Random(j)
        for row in range(3):
            for i in range(9 - row % 2):
                if row == 2 and g_.random() < .45: continue
                x = -.42 + (i + .5 * (row % 2)) * .104; sc += [{"shape": "circle", "r": .048, "at": [r4(x), r4(yy - .12 + row * .088)], "fill": 3 + (g_.random() < .3)}, {"shape": "circle", "r": .013, "at": [r4(x), r4(yy - .12 + row * .088)], "fill": 1}] + ([R(.018, .07, x + .02, yy - .17 + row * .088, 5)] if g_.random() < .25 else [])
        sc += [R(1.0, .03, 0, yy - .19, 1)]
    add_patterns("panels", {"scroll cupboard": {"size": [1.1, 2.55], "res": 1024, "palette": WD, "ground": 0, "_about": "an armarium: papyrus scrolls piled on six shelves, their ends outward, red tags on some", "layers": sc}})
    S.write("THE LIBRARY OF CELSUS, Ephesus (AD 117-125, +z the east; as it was before the fire of 262): built by the consul Aquila as library and tomb for his father, TIBERIUS JULIUS CELSUS. Nine steps climb to a FRONT of marble 21 m long and 17 high, eight columns below "
            "standing two and two before statues of WISDOM, EXCELLENCE, JUDGEMENT and KNOWLEDGE, eight above coupled the other way over the three doors, under pediments round and pointed. Inside a room 16.7 by 10.9 m, three storeys of niches with the CUPBOARDS for twelve thousand scrolls, "
            "reached by GALLERIES and by stairs in the hollow of its double walls; a statue in the apse; and under it, down a passage behind the wall, the CRYPT with Celsus's sarcophagus. The front was set up again by Volker Michael Strocka and Friedmund Hueber in 1970-78. (code/tools/archgen/roman_works.py)",
            [{"parts": ["cupboards", "cupboards sides"], "pattern": "panels/scroll cupboard", "map": "face", "align": "part"},
             {"parts": ["pavement"], "pattern": "floors/flagstones", "palette": M, "scale": 1.5},
             {"parts": ["hall floor"], "pattern": "floors/opus sectile", "palette": ["#e6dfd2", "#8a3f33", "#4f6b58", "#c9a764"], "_about": "marble in several colours"},
             {"parts": ["roof"], "pattern": "roofs/coppi", "palette": "terracotta"},
             {"parts": ["ceiling"], "color": "#b88a46", "accent": "#7c4a2c", "pat": "wood"},
             {"parts": ["lower columns shafts", "upper columns shafts"], "pattern": "stone/marble", "palette": ["#cfc3b4", "#b5a595", "#e2d9cc", "#8d7f72"]},
             {"parts": ["gallery columns 1 shafts", "gallery columns 2 shafts"], "pattern": "painted/faux marble", "palette": ["#b98a6a", "#8f5f48", "#d7b394", "#6d4334"]},
             {"parts": ["lower entablature", "upper entablature centre", "upper entablature sides", "upper entablature ends", "entablature back", "pilasters"], "pattern": "stone/candi reliefs", "palette": M, "scale": .55, "_about": "scrolls and tendrils"},
             {"parts": ["sarcophagus"], "pattern": "stone/candi reliefs", "palette": M, "scale": .5},
             {"parts": ["outer walls", "outer back", "outer footing"], "pattern": "stone/rubble", "palette": ["#b8a88c", "#9d8d72", "#cbbd a2".replace(" ", ""), "#82745c"]},
             {"parts": [n for n in D.parts if n.startswith(("side wall", "back wall", "apse", "masonry", "front"))], "within": [-xo + .05, -15.25, xo - .05, -.98], "pattern": "stone/revetment", "palette": IV, "scale": 1.3, "_about": "the room's marble facing, whose dowel holes are all that is left"},
             {"parts": [n for n in D.parts if n.startswith("front")], "pattern": "stone/ashlar", "palette": M, "scale": 1.2},
             {"pattern": "stone/marble", "palette": M}],
            {"color": M[0], "accent": M[2], "pat": "marble"}, era="125-262", region="Turkey")


# ---- THE PORTA NIGRA ---------------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia, de; Goethert 2003): 36 m long, 21.5 deep, 29.3 high; about 7,200 blocks of grey sandstone held by iron clamps, no mortar; two towers, round toward the country, either
# side of a double gate with a court between its two pairs of arches; the west tower of four storeys, the east one short of its top; the choir of the church
# it was from 1035 to 1804 on the east. +z the north (the country), +x the WEST. ESTIMATED: storeys of 7.1, 6.7, 6.7 and 8 m, the walls 1.4 m, the plan's divisions,
# the floors and the spiral stairs inside. NOT BUILT: the baroque reliefs, the medieval stairs.
def porta():
    S = Site("porta-nigra", "Porta Nigra"); D, A = S.D, S.D.add
    G = .1; Y = [G, 7.2, 13.9, 20.6, 28.4]; SL = .5; t = 1.4; HW, ZS = 5.75, -10.75; ZR = ZS + 21.5 - HW; CXT = 18 - HW
    BZ = [(1.0, 5.0), (-9.75, -5.75)]; zc = -2.4; W2 = 13.0
    A("pavement", box(56, 44, G, [at(0, 0, 0)], walked=True), about="the way out of the city to the north")
    m = 8; WIN = []; COL = {}
    def outline(cx, d=0.0):
        """the tower's plan, `d` wider all round, so wound that build.js keeps the faces' order"""
        p = [(cx - HW - d, ZS - d), (cx - HW - d, ZR)] + [(cx - (HW + d) * math.cos(math.pi * k / m), ZR + (HW + d) * math.sin(math.pi * k / m)) for k in range(1, m)] + [(cx + HW + d, ZR), (cx + HW + d, ZS - d)]
        a = sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(p, p[1:] + p[:1])); return p if a <= 0 else p[::-1]
    pts = lambda p: {"points": [[r4(x), r4(z)] for x, z in p]}
    hole = lambda cx, s, i: (cx + s * 1.9 * (1 if i % 2 else -1), -4.4 if i % 2 else .8)      # where the stair from storey i comes up: by turns
    cols = [[], [], [], []]
    for s in (-1, 1):
        nm = "west" if s > 0 else "east"; cx = s * CXT; P = outline(cx); top = 4 if s > 0 else 3
        for i in range(top):
            faces = {}
            for f, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
                Lf = math.hypot(b[0] - a[0], b[1] - a[1]); mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; dx, dz = (b[0] - a[0]) / Lf, (b[1] - a[1]) / Lf
                arc = mz > ZR + .01; city = abs(mz - ZS) < .01; inner = not arc and not city and s * (mx - cx) < 0; o = []
                h = Y[i + 1] - Y[i] - SL; win = lambda u: op(r4(u), 1.45, 1.15, 3.6, ROUND, glass=False)
                if inner:
                    v = lambda z: (z - mz) * dz
                    if i == 0: o = [op(r4(v(zc)), 1.5, 0, 2.4, ROUND, glass=False)]
                    elif i < 3: o = [op(r4(v((p + q) / 2)), 1.3, 0, 2.3, ROUND, glass=False) for p, q in BZ] + [win(v(zc + q)) for q in (-1.5, 1.5)]
                    else: o = [win(v(q)) for q in (-7.6, -4.6, -1.6, 1.4)] + [op(r4(v(3.9)), 1.2, 0, 2.3, ROUND, glass=False)]
                elif i > 0:
                    us = [0] if arc else ([-4.05, -1.35, 1.35, 4.05] if city else [-6.5, -3.9, -1.3, 1.3, 3.9, 6.5])
                    o = [win(u) for u in us if not (s < 0 and not arc and not city and i < 3 and abs(mz + u * dz - zc) < 5.0)]
                    if s < 0 and i == 1 and not arc and not city: o.append(op(r4((zc - mz) * dz), 4.6, 0, 3.0, ROUND, glass=False))
                faces[str(f)] = sorted(o, key=lambda q: q["at"])
                if not inner:
                    # the half-columns between the windows, their axes on the wall's face
                    cu = [-Lf / 2] if arc else ([-5.4, -2.7, 0, 2.7, 5.4] if city else [-7.75 + .35, -5.2, -2.6, 0, 2.6, 5.2])
                    n_ = (dz, -dx) if (dz * (mx - cx) - dx * (mz - 0)) > 0 else (-dz, dx)
                    for u in cu:
                        x, z = mx + u * dx, mz + u * dz
                        if s < 0 and not arc and not city and i < 2 and abs(z - zc) < 5.0: continue
                        cols[i].append(at(x + n_[0] * .05, Y[i], z + n_[1] * .05))
            A(f"{nm} tower {i + 1}", {"type": "enclosure", "plan": pts(P), "thickness": t, "height": r4(Y[i + 1] - Y[i] - SL), "glass": False, "faces": faces, "at": [at(0, Y[i], 0)]},
              about={("west", 0): "THE WEST TOWER, four storeys, its foot blind", ("east", 0): "THE EAST TOWER, short of its top storey since the Middle Ages"}.get((nm, i)))
            hx, hz = hole(cx, s, i)
            A(f"{nm} floor {i + 1}", {"type": "prism", "plan": {**pts(outline(cx, .38)), "well": {"at": [r4(hx), r4(hz)], "radius": 1.62, "sides": 24}}, "height": SL, "at": [at(0, r4(Y[i + 1] - SL), 0)], "walked": True}, about="floor and cornice in one" if i == 0 and s > 0 else None)
            A(f"{nm} stair {i + 1}", {"type": "spiral-stair", "radius": 1.55, "newel": .16, "turn": 22, "top": r4(Y[i + 1] - Y[i]), "rise": .19, "soffit": .2, "at": [at(hx, Y[i], hz)]})
            A(f"{nm} room {i + 1}", {"type": "interior", "plan": {"rect": [2 * (HW - t), 19.0]}, "height": 6.0, "at": [at(cx, Y[i], -.5)]})
        # the parapet, what is left of the storey over
        Pp = outline(cx, .1); yt = Y[top]
        Bx = {}
        for a, b in zip(Pp, Pp[1:] + Pp[:1]):
            Lf = math.hypot(b[0] - a[0], b[1] - a[1]); dx, dz = (b[0] - a[0]) / Lf, (b[1] - a[1]) / Lf; mz = (a[1] + b[1]) / 2
            gaps = sorted((q - a[1]) * dz for q in (3.0, -7.75)) if s < 0 and abs(dx) < .01 and (a[0] - cx) * s < 0 else []      # (the ways out to the terraces over the gates)
            e = [0] + [v for g_ in gaps for v in (g_ - .7, g_ + .7)] + [Lf]; nx, nz = (dz, -dx) if dz * (a[0] - cx) - dx * a[1] > 0 else (-dz, dx)
            for u0, u1 in zip(e[::2], e[1::2]): Bx.setdefault(r4(u1 - u0), []).append(at(a[0] + dx * (u0 + u1) / 2 - nx * .25, yt, a[1] + dz * (u0 + u1) / 2 - nz * .25, math.atan2(-dz, dx)))
        for k, (l, pl) in enumerate(Bx.items()): A(f"{nm} parapet {k + 1}", box(l, .5, 1.05, pl))
    for i, c in enumerate(cols):
        A(f"half-columns {i + 1}", {"type": "colonnade", "count": 1, "spacing": 1, "order": "tuscan", "columnR": .42, "height": r4(Y[i + 1] - Y[i] - SL), "sides": 16, "at": c}, about="HALF-COLUMNS by the hundred, left rough as they came from the quarry: the gate was never finished" if i == 0 else None)
    # THE GATE between the towers: two pairs of arches, a court between
    for k, (z0, z1) in enumerate(BZ):
        nm = ("north", "south")[k]; zz = (z0 + z1) / 2; d = z1 - z0; h0 = Y[1] - Y[0] - SL
        A(f"{nm} gate", {"type": "wall", "width": W2, "height": r4(h0), "thickness": d, "openings": [op(W2 / 2 + q, 4.1, 0, 4.2, ROUND, glass=False) for q in (-3.0, 3.0)], "at": [wall_at(0, G, zz, 0, d)]}, about="THE DOUBLE GATE toward the country; a portcullis fell in the slot behind it" if k == 0 else "its fellow toward the city")
        for i in (1, 2):
            A(f"{nm} gallery {i}", {"type": "wall", "width": W2, "height": r4(Y[i + 1] - Y[i] - SL), "thickness": .85, "openings": [op(W2 / 2 + 2.45 * q, 1.45, 1.15, 3.6, ROUND, glass=False) for q in (-2, -1, 0, 1, 2)], "at": [wall_at(0, Y[i], z, 0, .85) for z in (z0 + .425, z1 - .425)]}, about="the wall passages over it, from tower to tower" if k == 0 and i == 1 else None)
        A(f"{nm} floors", box(W2 + .4, d + .76, SL, [at(0, Y[i] - SL, zz) for i in (1, 2, 3)], walked=True))
        A(f"{nm} parapets", box(W2 - .2, .4, .95, [at(0, Y[3], z) for z in (z0 - .1, z1 + .1)]))
        for i in (0, 1, 2):
            xs = (-6.1, -.35, .35, 6.1) if i == 0 else [2.45 * q for q in (-2.5, -1.5, -.5, .5, 1.5, 2.5)]
            A(f"{nm} half-columns {i + 1}", {"type": "colonnade", "count": 1, "spacing": 1, "order": "tuscan", "columnR": .4, "height": r4(Y[i + 1] - Y[i] - SL), "sides": 16, "at": [at(x, Y[i], z) for x in xs for z in (z0, z1)]})
    # THE CHOIR of the church of Saint Simeon, c. 1150, against the east tower
    ra = 4.7; na = 6; xw = -18.0; ap = [(xw + .3, zc - ra)] + [(xw - ra * math.sin(math.pi * k / na), zc - ra * math.cos(math.pi * k / na)) for k in range(1, na)] + [(xw + .3, zc + ra)]
    if sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(ap, ap[1:] + ap[:1])) > 0: ap = ap[::-1]
    flat = [f for f, (a, b) in enumerate(zip(ap, ap[1:] + ap[:1])) if abs(a[0] - b[0]) < .01 and abs(a[0] - xw - .3) < .01][0]
    A("choir foot", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in ap]}, "height": 7.1, "at": [at(0, G, 0)], "walked": True, "railing": False}, about="THE CHOIR of Saint Simeon's, about 1150, spared in 1817 when all the rest of the church was taken down")
    A("choir", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in ap]}, "thickness": .8, "height": 5.6, "glass": True, "openings": [op(0, 1.1, 1.3, 3.4, ROUND)], "faces": {str(flat): [op(0, 7.6, 0, 1.2, ROUND, glass=False)]}, "at": [at(0, Y[1], 0)]})
    rp = lambda r_, k: (xw - r_ * math.sin(math.pi * k / na), zc - r_ * math.cos(math.pi * k / na))
    A("dwarf gallery", {"type": "colonnade", "count": 1, "spacing": 1, "order": "tuscan", "columnR": .13, "height": 1.5, "sides": 10, "at": [at(rp(ra - .25, k)[0], Y[1] + 5.75, rp(ra - .25, k)[1]) for k in [q * na / 24 for q in range(1, 24)]]}, about="its DWARF GALLERY under the eaves, the Rhine's own device")
    A("dwarf gallery floor", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in ap]}, "height": .15, "at": [at(0, Y[1] + 5.6, 0)], "railing": False}); A("dwarf gallery back", {"type": "prism", "plan": {"points": [[r4(xw + .3 + (x - xw - .3) * .8), r4(zc + (z - zc) * .8)] for x, z in ap]}, "height": 1.5, "at": [at(0, Y[1] + 5.75, 0)], "railing": False})
    ev = [(xw + .3 + (x - xw - .3) * 1.06, zc + (z - zc) * 1.06) for x, z in ap]
    A("choir eaves", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in ev]}, "height": .3, "at": [at(0, Y[1] + 7.25, 0)], "railing": False})
    rs = Skin(); ye = Y[1] + 7.55; apex = (xw + .3, ye + 2.6, zc)
    for a, b in zip(ev, ev[1:] + ev[:1]): rs.poly((a[0], ye, a[1]), (b[0], ye, b[1]), apex)
    A("choir roof", rs.part())
    ST = ["#5e5a52", "#4a4741", "#746f64", "#383631"]; IN = ["#8f8573", "#7b7262", "#a3987f", "#665e50"]
    D.build.remove("dwarf gallery floor"); D.build.insert(D.build.index("dwarf gallery"), "dwarf gallery floor")
    S.write("THE PORTA NIGRA, Trier (begun AD 170; +z the north, the country; +x the west), the largest Roman city gate north of the Alps: two TOWERS, round toward the enemy, either side of a DOUBLE GATE with a court between its two pairs of arches, 36 m long, 21.5 deep and 29.3 high, "
            "7,200 blocks of sandstone gone BLACK, laid without mortar and held by iron clamps -- the holes where they were hacked out pit it all over. Storey on storey of arched windows between half-columns, a hundred and more, still rough from the quarry. The hermit SIMEON had himself walled into it in 1028; made a double church to him, "
            "it escaped the stone-robbers until Napoleon had the church removed. The Romanesque CHOIR on the east is all that stayed of it. (code/tools/archgen/roman_works.py)",
            [{"parts": ["pavement"], "pattern": "floors/sampietrini", "palette": "basalt"},
             {"parts": ["choir", "choir foot", "choir eaves", "dwarf gallery back", "dwarf gallery floor"], "pattern": "stone/ashlar", "palette": ["#a08a70", "#8b765e", "#b39d82", "#74624e"]},
             {"parts": ["choir roof"], "pattern": "roofs/slate", "palette": "slate"},
             {"parts": [n for n in D.parts if "floor " in n or n.endswith("floors")], "surface": "floor", "pattern": "floors/flagstones", "palette": ["#6f685b", "#5f594e", "#7d7567", "#4d483f"]},
             {"parts": [n for n in D.parts if " tower " in n], "side": "in", "pattern": "stone/ashlar", "palette": IN, "scale": 1.4, "_about": "inside, out of the smoke, the sandstone's own colour"},
             {"parts": [n for n in D.parts if " stair " in n], "color": "#8a7f6b", "accent": "#6c6353", "pat": "stone"},
             {"pattern": "stone/ashlar", "palette": ST, "scale": 1.5, "_about": "the blackened Kordel sandstone"}],
            {"color": ST[0], "accent": ST[3], "pat": "ashlar"}, era="175-today", region="Germany")


ALL = {"maison-carree": maison, "library-of-celsus": celsus, "porta-nigra": porta}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
