# SMALL MONUMENTS OF ANTIQUITY, each whole and measured (2026-12-26; from the notes' list):
#   tomb-of-cyrus      Pasargadae, c. 530 BC
#   pyramid-of-cestius Rome, 18-12 BC
#   samanid-mausoleum  Bukhara, c. 900-940
#     python3 code/tools/archgen/antiquity.py [name...]
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, op, at, FLAT, ROUND, POINTED
from meshkit import Mesh
from monument import Site, box, lean, add_patterns, R, FR
from lettering import raised


# ---- THE TOMB OF CYRUS -------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia after Stronach 1978): the foot 13.35 by 12.30 m; six steps, 1.65, 1.05, 1.05 and three of 0.575 m; the
# chamber's outside 6.40 by 5.35 m, its inside 3.17 long by 2.11 wide by 2.11 high, its walls up to 1.5 m thick; the doorway 0.78
# by 1.40 m; the whole a little over 11 m; in the roof a hollow 4.75 by 1 by 0.85 m. The door looks north-west (+z here).
# ESTIMATED: how the steps' outsets share the difference (alike), the cornice's profile, the disc in the gable (its upper half is
# lost; drawn whole), the ground's size. The steps are as high as they are: there is no stair, and never was one in stone.
def cyrus():
    S = Site("tomb-of-cyrus", "Tomb of Cyrus"); A = S.D.add
    A("ground", box(34, 36, .12, [at(0, 0, 0)], walked=True), about="the levelled ground of the royal garden")
    G, W0, L0, W6, L6 = .12, 12.30, 13.35, 5.35, 6.40
    H = [1.65, 1.05, 1.05, .575, .575, .575]
    y = G
    for k, h in enumerate(H):
        t = k / 5; w, l = W0 + (W6 + 1.0 - W0) * t, L0 + (L6 + 1.0 - L0) * t
        A(f"step {k + 1}", {**box(w, l, h, [at(0, y, 0)], walked=True)}, about="the SIX STEPS, the three upper ones half as high" if k == 0 else None); y += h
    F, CH = y, 2.11                      # the chamber's floor
    t = (W6 - 2.11) / 2
    A("chamber", {"type": "enclosure", "plan": {"rect": [W6, L6]}, "thickness": r4(t), "height": CH, "glass": False,
                  "faces": {"0": [op(0, .78, 0, 1.40, FLAT, glass=False)]}, "at": [at(0, F, 0)]},
      about="the CHAMBER's walls, great blocks without mortar, the low narrow doorway in its gable end")
    A("ceiling", box(W6, L6, .62, [at(0, F + CH, 0)]), about="the two great slabs over the room")
    A("tomb chamber", {"type": "interior", "plan": {"rect": [2.2, 3.27]}, "height": CH + .02, "at": [at(0, F, 0)]})
    y = F + CH + .62
    m = Mesh()                            # the moulded cornice all round: a fillet, a cyma, a fascia
    ring = lambda e, y: [(-W6 / 2 - e, y, -L6 / 2 - e), (W6 / 2 + e, y, -L6 / 2 - e), (W6 / 2 + e, y, L6 / 2 + e), (-W6 / 2 - e, y, L6 / 2 + e)]
    m.rings([ring(e, y + h) for e, h in ((0, -.14), (.05, -.14), (.05, -.06), (.09, -.02), (.2, .06), (.24, .12), (.24, .26), (0, .26))])
    A("cornice", m.part(), about="the moulded cornice, of the Ionians Cyrus brought")
    y += .26
    A("roof", {"type": "roof", "form": "gable", "width": r4(W6 + .34), "length": r4(L6 + .34), "pitch": 33.5, "at": [at(0, y, 0)]}, about="the GABLED ROOF of dressed blocks, hollow over the room")
    # the disc of many petals in the gable over the door
    A("disc", {"type": "loft", "axis": "z", "sides": 24, "sections": [{"s": 0, "a": .3, "b": .3}, {"s": .05, "a": .27, "b": .27}], "at": [at(0, y + .92, (L6 + .34) / 2 - .01)]}, about="the rayed DISC over the door, half of it left today")
    A("threshold", box(.78, .3, .06, [at(0, F, L6 / 2 - .16)], walked=True))
    # what is left of the precinct: column drums of the thirteenth-century mosque the Atabegs built round the tomb of Cyrus's own blocks
    P = [(sx * 9.6, sz * z) for sx in (-1, 1) for z in (3.6, 10.8) for sz in (-1, 1)] + [(sx * 3.4, -13.4) for sx in (-1, 1)]
    A("precinct bases", box(1.0, 1.0, .35, [at(x, G, z) for x, z in P]), about="bases left of the mosque court of the 1220s, built round the tomb out of the palaces' stone")
    A("precinct drums", {"type": "column", "radius": .36, "height": .9, "taper": .97, "sides": 16, "at": [at(x, G + .35, z) for x, z in P[:6]]})
    pal = ["#cfc6b2", "#b9ae97", "#a3977f", "#ded6c4"]
    S.write("THE TOMB OF CYRUS THE GREAT, Pasargadae (c. 530 BC; +z north-west, the way the door looks): a gabled stone house on SIX STEPS, "
            "13.35 by 12.30 m at the foot and some 11 m high, of white limestone blocks laid dry and cramped with iron. The room is 3.17 by 2.11 m and as high "
            "as it is wide; Aristobulus saw in it for Alexander a golden couch, a table with drinking cups, a golden coffin -- it has long been empty. The steps have no stair: "
            "the lowest is higher than a man's chest. Round it the bases left of a mosque of the 1220s. (code/tools/archgen/antiquity.py)",
            [{"parts": ["ground"], "pattern": "stone/pebbles", "palette": "gravel", "scale": 1.6},
             {"parts": ["disc"], "pattern": "ornament/rosette 16", "palette": pal, "map": "face", "whole": True, "align": "above", "above": r4(y + .62), "scale": .4},
             {"parts": ["step 1", "step 2", "step 3"], "pattern": "stone/ashlar", "palette": pal, "scale": 1.5, "_about": "the steps' great blocks"},
             {"parts": ["chamber"], "surface": "wall", "side": "in", "pattern": "stone/ashlar", "palette": ["#b8ad98", "#a4987f", "#8c806a", "#c9bfab"], "scale": 1.7, "_about": "the room's walls, darkened by fires"},
             {"pattern": "stone/ashlar", "palette": pal, "scale": 1.3, "_about": "white Sivand limestone weathered to buff"}],
            {"color": "#cfc6b2", "accent": "#a3977f", "pat": "ashlar"}, era="-530-today", region="Iran")


# ---- THE PYRAMID OF CESTIUS ----------------------------------------------------------------------------------------------
# MEASURED (Wikipedia; the Soprintendenza): 100 Roman feet square at the foot, 29.6 m, 125 high, 37 m; the chamber 5.95 by 4.10 m
# and 4.80 m high under a barrel vault, its walls frescoed; brick-faced concrete under slabs of white Carrara marble on a travertine
# footing; the inscriptions on the east and the west face; built into the Aurelian Walls (271-275).
# Frame: x along the wall, +z the west side (the way in, a tunnel of the diggers of 1656). ESTIMATED: the chamber's place (on the axis,
# at the ground's level), the tunnel's line, the wall's stubs. The Porta San Paolo beside it is not built.
def cestius():
    S = Site("pyramid-of-cestius", "Pyramid of Cestius"); A = S.D.add
    B, H, Y0 = 14.8, 36.4, .6; T = Y0 + H
    dw, dh = .6, 2.0                                       # the way in: half its width, its height
    zf = lambda y: B * (1 - (y - Y0) / H)                  # how far out a face stands at a height
    A("ground", box(50, 50, .1, [at(0, 0, 0)], walked=True), about="the ground dug out round it to its ancient level")
    A("footing", box(2 * B + .7, 2 * B + .7, Y0 - .1, [at(0, .1, 0)], walked=True), about="the travertine footing")
    m = Mesh()
    P = lambda x, y, z: (x, y, z)
    ap = (0, T, 0)
    c = [(-B, Y0, B), (B, Y0, B), (B, Y0, -B), (-B, Y0, -B)]
    f = [(-B, Y0, B), (-dw, Y0, B), (-dw, Y0 + dh, zf(Y0 + dh)), (dw, Y0 + dh, zf(Y0 + dh)), (dw, Y0, B), (B, Y0, B), ap]
    tris = [(f[0], f[1], f[2]), (f[0], f[2], f[6]), (f[2], f[3], f[6]), (f[3], f[5], f[6]), (f[3], f[4], f[5])] + [(c[i], c[(i + 1) % 4], ap) for i in (1, 2, 3)]
    for t in tris:
        o = len(m.V); m.V += list(t); m.F.append((o, o + 1, o + 2))
    A("pyramid", m.part(), about="the PYRAMID: brick and concrete under slabs of white marble, steeper than Egypt's (it copied Nubia's)")
    # the chamber and the tunnel into it
    CW, CL, CHT = 4.10, 5.95, 4.80; spr = CHT - CW / 2
    A("chamber walls", {"type": "enclosure", "plan": {"rect": [CW + 1.2, CL + 1.2]}, "thickness": .6, "height": r4(CHT + .5), "glass": False,
                        "faces": {"0": [op(0, 2 * dw, 0, dh, FLAT, glass=False)]}, "at": [at(0, Y0, 0)]}, about="the burial CHAMBER in the solid mass")
    A("chamber vault", {"type": "barrel", "width": CW, "length": CL, "springing": r4(spr), "top": r4(CHT + .5), "head": ROUND, "at": [at(0, Y0, CL / 2)]}, about="its barrel vault")
    A("burial chamber", {"type": "interior", "plan": {"rect": [CW + .1, CL + .1]}, "height": r4(CHT + .3), "at": [at(0, Y0, 0)]})
    z0, z1 = CL / 2 + .6, zf(Y0 + dh)
    A("tunnel sides", {"type": "mesh", **{k: v for k, v in tunnel(dw, dh, Y0, z0, zf(Y0 + dh), B).items()}}, about="the tunnel the diggers of 1656 cut to the room")
    A("tunnel", {"type": "interior", "plan": {"rect": [2 * dw, r4(B - z0 + .6)]}, "height": dh, "at": [at(0, Y0, (B + z0) / 2 - .3)]})
    A("tunnel step", box(2.0, .35, .28, [at(0, .1, B + .55)], walked=True))
    # the inscriptions, on the east (-z) and the west face
    face = lambda s: (lambda x, y, z: (x, y, s * (zf(y) + .06)))
    for s, nm in ((1, "west"), (-1, "east")):
        for k, (t, h, y, w) in enumerate((("C·CESTIVS·L·F·POB·EPVLO·PR·TR·PL", .85, 16.6, 13.4), ("VII·VIR·EPVLONVM", .75, 15.2, 7.2))):
            A(f"inscription {nm} {k + 1}", lean(raised(t, h=h, y=y, z=0, width=w * (1 if k else .98), sx=s, stroke=.09), face(s)), about="GAIUS CESTIUS, son of Lucius, of the tribe Poblilia, member of the college of Epulones, praetor, tribune of the people, one of the seven epulones" if k == 0 and s > 0 else None)
    for k, (t, y) in enumerate((("OPVS·APSOLVTVM·EX·TESTAMENTO·DIEBVS·CCCXXX", 9.0), ("ARBITRATV·PONTI·P·F·CLA·MELAE·HEREDIS·ET·POTHI·L", 8.1))):
        A(f"inscription lower {k + 1}", lean(raised(t, h=.46, y=y, z=0, width=15.5, sx=-1, stroke=.05), face(-1)), about="the work was finished, by his will, in 330 days" if k == 0 else None)
    # the Aurelian Wall that took it in: a stub either side, its walk behind battlements
    for s in (-1, 1):
        A(f"aurelian wall {'east' if s > 0 else 'west'}", box(9.0, 3.4, 7.6, [at(s * 19.0, .1, 0)]), about="the AURELIAN WALL runs up to it on both sides: brick-faced concrete, 3.4 m thick" if s < 0 else None)
        A(f"aurelian merlons {'east' if s > 0 else 'west'}", box(1.1, .6, 1.5, [at(s * 19.0 + d, 7.7, -1.4) for d in (-3.6, -1.2, 1.2, 3.6)]))
    A("columns", {"type": "colonnade", "order": "corinthian", "count": 2, "spacing": 24.0, "columnR": .36, "height": 5.6, "at": [at(0, .1, 19.0)]}, about="two of the four columns that stood at its corners, set up again")
    A("column feet", box(1.1, 1.1, .0 + .3, [at(s * 12.0, .1, 21.0) for s in (-1, 1)]), about="the bases of the bronze statues, with Agrippa's name among the heirs")
    W_ = CL
    add_patterns("panels", {"cestius wall": {"size": [1.98, 2.75], "res": 1024, "palette": ["#e9e1cf", "#d9ceb6", "#8e3b2c", "#b98a3c", "#4c6b5c", "#6d5a48"], "ground": 0,
        "_about": "the chamber's fresco, third Pompeian style: white panels in thin candelabra and lines, a small figure in each",
        "layers": [{"field": "cloud", "colors": [0, 1], "freq": 1.2, "amount": .7}, R(1.98, .34, 0, -1.2, 5), R(1.98, .05, 0, -1.02, 2), R(1.98, .06, 0, 1.3, 2), R(1.98, .02, 0, 1.22, 3),
                   FR(1.62, 1.9, .025, 0, .1, 2), FR(1.5, 1.78, .01, 0, .1, 3), R(.035, 2.2, -.9, .1, 4), R(.12, .03, -.9, -.4, 3), R(.16, .03, -.9, .2, 3), R(.12, .03, -.9, .8, 3),
                   {"shape": "ellipse", "rx": .05, "ry": .14, "at": [0, .12], "fill": 5}, {"shape": "circle", "r": .035, "at": [0, .3], "fill": 5}, {"shape": "ellipse", "rx": .13, "ry": .04, "at": [-.08, .2], "rot": 35, "fill": 3}, {"shape": "ellipse", "rx": .13, "ry": .04, "at": [.08, .2], "rot": -35, "fill": 3}, R(.14, .1, 0, -.03, 2)]}})
    marb = ["#dcd8ce", "#c6c1b4", "#a9a497", "#ebe8e0"]
    S.write("THE PYRAMID OF CESTIUS, Rome (18-12 BC; +z the west): the tomb of Gaius Cestius, praetor, tribune, one of the seven Epulones -- a pyramid 29.6 m square and some 37 m high, "
            "brick-faced concrete under white Carrara MARBLE on a travertine footing, finished, its inscription says, in 330 days. Inside, one barrel-vaulted CHAMBER 5.95 by 4.10 m, white plaster "
            "painted with panels and candelabra, reached by the tunnel the diggers of 1656 cut. The AURELIAN WALL took it in for a bastion in 271-275 and runs up to it on both sides. (code/tools/archgen/antiquity.py)",
            [{"parts": ["ground"], "pattern": "materials/grass", "palette": "lawn"},
             {"parts": ["footing", "tunnel step", "column feet"], "pattern": "stone/travertine", "palette": "travertine"},
             {"parts": [f"inscription {n}" for n in ("west 1", "west 2", "east 1", "east 2", "lower 1", "lower 2")], "color": "#6f695e", "accent": "#5a554b", "pat": "marble", "_about": "the cut letters, dark with weather"},
             {"parts": ["pyramid"], "pattern": "stone/ashlar", "palette": marb, "scale": 1.5, "map": "face", "_about": "the marble slabs, cleaned in 2015"},
             {"parts": ["chamber walls"], "surface": "wall", "within": [-2.1, -3.05, 2.1, 3.05], "pattern": "panels/cestius wall", "align": "above", "above": Y0, "_about": "the frescoes"},
             {"parts": ["chamber vault"], "color": "#e9e1cf", "accent": "#d5c9b0", "pat": "plaster", "_about": "the white vault, its four Victories lost to damp"},
             {"parts": ["burial chamber", "tunnel sides"], "pattern": "stone/rubble", "palette": "roman-brick"},
             {"parts": ["columns shafts", "columns bases", "columns capitals", "columns abaci"], "pattern": "stone/marble", "palette": "carrara"},
             {"parts": ["chamber walls"], "surface": "floor", "pattern": "stone/travertine", "palette": "travertine"},
             {"pattern": "stone/brick", "palette": "roman-brick", "scale": 1.2, "_about": "the Aurelian Wall's brick"}],
            {"color": "#dcd8ce", "accent": "#a9a497", "pat": "ashlar"}, era="-12-today", region="Italy")


def tunnel(dw, dh, y0, z0, zt, B):
    """a passage's floorless skin seen from inside: two sides and a flat top from z0 out to a leaning face (its foot at B, at zt where
    the top meets it); the sides 0.5 m thick is not needed: the mass round it is solid"""
    V, F = [], []
    def quad(*p):
        o = len(V) // 3
        for q in p: V.extend(r4(c) for c in q)
        F.extend([o, o + 1, o + 2, o, o + 2, o + 3])
    quad((-dw, y0, z0), (-dw, y0 + dh, z0), (-dw, y0 + dh, zt), (-dw, y0, B))
    quad((dw, y0, B), (dw, y0 + dh, zt), (dw, y0 + dh, z0), (dw, y0, z0))
    quad((-dw, y0 + dh, z0), (dw, y0 + dh, z0), (dw, y0 + dh, zt), (-dw, y0 + dh, zt))
    return {"verts": V, "faces": F}


# ---- THE SAMANID MAUSOLEUM -------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia; Pugachenkova): a slightly tapering cube about 10.8 m a side outside (Wikipedia gives 9.4 for the walls between the corner
# columns), walls 1.8 m thick, so 7.2 m clear inside, a hemispherical dome about 7 m across; one arch alike in each of the four sides, a gallery of ten little arches a side
# over them all round, a small dome on each corner. Everything of baked brick laid in patterns. Frame: four like faces, +z the east (the entrance today).
# ESTIMATED: the heights (the cube 8.0 m, the gallery 6.2 to 7.6), the pattern of each field (basket weave outside, the discs' band, rosettes in the spandrels).
def samanid():
    S = Site("samanid-mausoleum", "Samanid Mausoleum"); A = S.D.add
    G, W, T, H = .3, 10.8, 1.8, 8.0; h = W / 2; YG, HG = 6.15, 1.35
    A("ground", box(30, 30, .1, [at(0, 0, 0)], walked=True), about="the park's paving round it")
    A("plinth", box(W + 1.6, W + 1.6, G - .1, [at(0, .1, 0)], walked=True))
    aw, asp, al = 2.3, 3.0, {"profile": "pointed", "spread": .35}
    arch = [op(0, aw, 0, asp, al, glass=False)]
    A("walls", {"type": "enclosure", "plan": {"rect": [W, W]}, "thickness": T, "height": YG, "glass": False, "openings": arch, "at": [at(0, G, 0)]},
      about="the CUBE, brick 1.8 m thick, one arch in each side alike: a chahartaq, the fire temples' plan")
    # the gallery round the top: an outer skin of ten arches a side, its walk, the inner wall
    n, gw = 10, .52
    gal = [op((k - (n - 1) / 2) * .9, gw, .1, .72, al, glass=False) for k in range(n)]
    A("gallery", {"type": "enclosure", "plan": {"rect": [W, W]}, "thickness": .42, "height": HG, "glass": False, "openings": gal, "at": [at(0, G + YG, 0)]}, about="the GALLERY of ten little arches a side, round the building under the cornice")
    A("gallery colonnettes", {"type": "column", "radius": .085, "height": .72, "sides": 8, "at": [at(*p) for f in range(4) for k in range(n + 1) for p in [side(f, (k - n / 2) * .9, h + .02, G + YG + .1)]]})
    A("gallery inner wall", {"type": "enclosure", "plan": {"rect": [W - 2.0, W - 2.0]}, "thickness": .8, "height": HG, "glass": False, "openings": [op(0, .55, .15, .8, al, glass=False)], "at": [at(0, G + YG, 0)]})
    A("roof", {"type": "prism", "plan": {"rect": [W + .25, W + .25], "well": {"radius": 3.42, "sides": 32}}, "height": .5, "at": [at(0, G + YG + HG, 0)], "railing": False}, about="the cornice and the flat roof round the dome")
    A("cornice bricks", box(.16, .12, .16, [at(*side(f, (k - 26) * .2, h + .15, G + YG + HG - .16)) for f in range(4) for k in range(53)]), about="a row of brick ends under it")
    # the framed arch in each face: an outer band round the arch, a rectangular frame (the first pishtaq)
    A("arch bands", {"type": "arch", "width": r4(aw), "depth": .5, "thickness": .22, "head": al, "at": [at(*side(f, 0, h + .04, G + asp)) for f in range(4)]}, about="the archivolts, laid in brick on edge")
    A("arch bands jambs", box(.5, .22, asp, [at(*side(f, s * (aw / 2 + .25), h + .04, G)) for f in range(4) for s in (-1, 1)]))
    fw, fh = 5.0, 5.25
    A("frames", box(.3, .16, fh, [at(*side(f, s * fw / 2, h + .03, G)) for f in range(4) for s in (-1, 1)]), about="the rectangular FRAME round each arch, a string of brick pearls in it")
    A("frames top", box(fw + .3, .16, .3, [at(*side(f, 0, h + .03, G + fh)) for f in range(4)]))
    A("spandrel discs", {"type": "loft", "axis": "z", "sides": 20, "sections": [{"s": 0, "a": .34, "b": .34}, {"s": .09, "a": .3, "b": .3}], "at": [at(*side(f, s * 1.75, h, G + 4.45)) for f in range(4) for s in (-1, 1)]}, about="a rosette in each spandrel")
    A("corner columns", {"type": "column", "radius": .78, "height": r4(YG + .02), "taper": .9, "sides": 20, "at": [at(sx * (h - .28), G, sz * (h - .28)) for sx in (-1, 1) for sz in (-1, 1)]}, about="the engaged COLUMNS at the corners, laid herringbone")
    # inside: four squinch arches turn the square to the eight on which sixteen and the dome stand
    IS = h - T
    y1 = G + 4.25
    A("squinch arches", {"type": "arch", "width": 2.5, "depth": .34, "thickness": .5, "head": al, "at": [at(s * (IS - .95), y1, c * (IS - .95), math.atan2(-s, -c)) for s in (-1, 1) for c in (-1, 1)]}, about="the SQUINCHES: arches over the corners that turn the square to eight sides")
    A("squinch hoods", {"type": "mesh", **hoods(IS, y1, 1.45)}, about="the half-vaults behind them, each on a strut")
    A("squinch colonnettes", {"type": "column", "radius": .13, "height": 1.5, "sides": 10, "at": [at(IS * a, G + 2.75, IS * b) for a, b in ((.985, .62), (.985, -.62), (-.985, .62), (-.985, -.62), (.62, .985), (-.62, .985), (.62, -.985), (-.62, -.985))]})
    A("octagon", {"type": "prism", "plan": {"rect": [r4(2 * IS + .1), r4(2 * IS + .1)], "well": {"radius": 3.55, "sides": 16}}, "height": .3, "at": [at(0, G + YG - .02, 0)], "railing": False})
    yd = G + YG + .28
    A("drum", {"type": "ring", "count": 16, "rOuter": 3.95, "rInner": 3.52, "height": r4(HG + .2), "y": 0, "solid": True, "place": [at(0, yd, 0)]}, about="the sixteen-sided drum under the dome, light coming in through the gallery")
    A("dome", {"type": "dome", "radius": 3.95, "thickness": .5, "head": {"profile": "semicircular"}, "sides": 48, "at": [at(0, G + YG + HG - .1, 0)]}, about="the DOME, a hemisphere about 7 m across")
    A("dome finial", {"type": "column", "radius": .28, "height": .45, "taper": .5, "sides": 12, "at": [at(0, G + YG + HG + 3.78, 0)]})
    for nm, tp, r_, y in (("corner drums", "column", .8, G + YG + HG + .5),):
        A(nm, {"type": "column", "radius": r_, "height": .45, "sides": 16, "at": [at(sx * (h - 1.15), y, sz * (h - 1.15)) for sx in (-1, 1) for sz in (-1, 1)]})
    A("corner domes", {"type": "dome", "radius": .78, "thickness": 0, "head": {"profile": "semicircular"}, "sides": 24, "at": [at(sx * (h - 1.15), G + YG + HG + .95, sz * (h - 1.15)) for sx in (-1, 1) for sz in (-1, 1)]}, about="a small DOME over each corner")
    A("tomb", {"type": "interior", "plan": {"rect": [2 * IS + .1, 2 * IS + .1]}, "height": r4(YG + HG), "at": [at(0, G, 0)]})
    m = Mesh(); m.box(0, 0, 1.15, 2.5, G, G + .35).box(0, 0, .85, 2.2, G + .35, G + .75, .8, .92)
    A("cenotaph", m.part(), about="the grave of the Samanids, Isma'il's by tradition")
    B_, D_, M_, L_ = "#c79a63", "#a97b49", "#8b6238", "#dcb581"
    wv = []
    c = .3
    for i in range(2):
        for j in range(2):
            x0, y0 = (i - .5) * c, (j - .5) * c
            for k in range(3):
                q = (k - 1) * c / 3
                wv.append(R(c * .93, c / 3 * .72, x0, y0 + q, (0, 3, 0)[k]) if (i + j) % 2 else R(c / 3 * .72, c * .93, x0 + q, y0, (3, 0, 0)[k]))
    pearls = [{"shape": "circle", "r": .1, "at": [r4((k - 1.5) * .25), 0], "fill": 3} for k in range(4)] + [{"shape": "circle", "r": .045, "at": [r4((k - 1.5) * .25), 0], "fill": 2} for k in range(4)]
    add_patterns("stone", {
        "samanid weave": {"size": [.6, .6], "palette": [B_, D_, M_, L_], "ground": 2, "_about": "baked brick in threes, lying and standing by turns: the basket weave of the Samanid mausoleum, deep in its joints", "layers": wv + [{"field": "cloud", "colors": [1, 3], "freq": 2, "amount": .5, "alpha": .16}]},
        "samanid pearls": {"size": [1.0, .3], "palette": [B_, D_, M_, L_], "ground": 1, "_about": "a string of brick discs between two courses", "layers": [R(1.0, .035, 0, .13, 0), R(1.0, .035, 0, -.13, 0)] + pearls},
        "samanid herringbone": {"size": [.56, .56], "palette": [B_, D_, M_, L_], "ground": 2, "_about": "brick laid herringbone", "layers": [{**R(.24, .062, (i - 3.5) * .14 + (.07 if j % 2 else 0) * 0, (j - 3.5) * .07 * 2, (0, 3)[(i + j) % 2]), "rot": 45 if i % 2 else -45} for i in range(8) for j in range(8)]}})
    frames = ["frames", "frames top", "arch bands", "arch bands jambs"]
    S.write("THE SAMANID MAUSOLEUM, Bukhara (c. 900-940; four faces alike, +z the east): the oldest great building of Muslim Central Asia -- a CUBE of baked brick, 10.8 m a side, open by one ARCH in each of its four sides, "
            "as the Zoroastrians' fire temples were, a HEMISPHERE of a dome on it and a little dome over each corner, a GALLERY of forty arches round its head. All its ornament is its own brick, "
            "laid in basket weave, herringbone, discs and strings of pearls, inside as outside; four SQUINCHES carry the dome over the corners. The graves of Isma'il Samani's house. (code/tools/archgen/antiquity.py)",
            [{"parts": ["ground"], "pattern": "floors/basketweave", "palette": "samarra-brick"},
             {"parts": ["plinth"], "pattern": "stone/brick", "palette": [D_, B_, M_, L_]},
             {"parts": ["corner columns", "gallery colonnettes", "squinch colonnettes"], "pattern": "stone/samanid herringbone"},
             {"parts": ["frames", "frames top"], "pattern": "stone/samanid pearls", "align": "part", "_about": "the frames' strings of pearls"},
             {"parts": ["arch bands", "arch bands jambs", "squinch arches", "cornice bricks"], "pattern": "stone/brick", "palette": [B_, L_, D_, B_], "scale": .8},
             {"parts": ["spandrel discs"], "pattern": "ornament/rosette 12", "palette": [B_, M_, L_, D_], "map": "face", "whole": True, "align": "above", "above": r4(G + 4.1), "scale": .42},
             {"parts": ["walls"], "surface": "floor", "pattern": "floors/basketweave", "palette": [B_, D_, M_, L_]},
             {"parts": ["dome", "corner domes", "corner drums", "dome finial"], "side": "out", "pattern": "stone/brick", "palette": [B_, L_, D_, B_]},
             {"parts": ["walls", "gallery", "gallery inner wall", "octagon", "squinch hoods", "dome", "roof"], "pattern": "stone/samanid weave", "_about": "the weave, outside and in"},
             {"parts": ["cenotaph"], "pattern": "stone/marble", "palette": "marble-grey"},
             {"pattern": "stone/brick", "palette": [B_, L_, D_, B_]}],
            {"color": B_, "accent": D_, "pat": "brick"}, era="940-today", region="Uzbekistan")


def side(f, u, d, y):
    """a place on face f of a square (0 +z, 1 +x, 2 -z, 3 -x): u along it, d out from the middle; turned to look out"""
    a = f * math.pi / 2; c, s = math.cos(a), math.sin(a)
    return (r4(u * c + d * s), r4(y), r4(-u * s + d * c), r4(a))


def hoods(IS, y1, r, n=8):
    """the four quarter domes behind the squinch arches: from the corner's two walls over to the arch across it"""
    V, F = [], []
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        cx, cz = IS * .985, IS * .985; o = len(V) // 3; rows = 5
        for i in range(rows + 1):              # from the arch (i 0) back into the corner
            t = i / rows
            for j in range(n + 1):
                a = math.pi * j / n; k = 1 - t ** 1.7
                u = r * math.cos(a) * k; v = r * 1.15 * math.sin(a) * (1 - t * .75) ** .8
                d = 1.42 * (1 - t) + 0.02 * t                # its distance from the corner along the diagonal
                x = cx - (d + abs(0) - u) / math.sqrt(2) * 1.0; z = cz - (d + u) / math.sqrt(2) * 1.0
                V += [r4(sx * x), r4(y1 + v), r4(sz * z)]
        flip = sx * sz < 0
        for i in range(rows):
            for j in range(n):
                a, b, c, d = o + i * (n + 1) + j, o + i * (n + 1) + j + 1, o + (i + 1) * (n + 1) + j + 1, o + (i + 1) * (n + 1) + j
                F += [a, b, c, a, c, d] if flip else [a, c, b, a, d, c]
    return {"verts": V, "faces": F}


ALL = {"tomb-of-cyrus": cyrus, "pyramid-of-cestius": cestius, "samanid-mausoleum": samanid}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
