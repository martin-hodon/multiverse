"""tuscan.py -- THE STRIPED CATHEDRALS OF CENTRAL ITALY (2026-12-26): Siena and Orvieto, white stone and black in courses, a front
like a great altarpiece with three gables of mosaic (`front`). The west front faces +z.
    python3 code/tools/archgen/tuscan.py [siena-cathedral orvieto-cathedral]"""
import math, sys
from kit import at, r4, wall_at
from meshkit import Mesh
from monument import Site, box
from interiors import comp as thing, zone, GILT
from romanesque import Church, arch, rose, SEMI, ROM1, ROM3, BASE, comp
from early_mosques import row, room, o, lamps
PI = math.pi; Q = PI / 2; PT = {"profile": "pointed", "spread": .7}


def front(A, z, W, m, H1, H2, H3, T, doors, wheel, tall, rise=(1.0, 1.0), dh=6.4):
    """the front: three portals under gables, the wheel window in its square, three gables of mosaic on top, four spired piers; its face at z"""
    k = W / 2 - m; c = m + k / 2; ops = [o(W / 2 - c, doors[1], 0, dh * .82, SEMI, glass=False, surround=ROM3), o(W / 2, doors[0], 0, dh, SEMI, glass=False, surround=ROM3), o(W / 2 + c, doors[1], 0, dh * .82, SEMI, glass=False, surround=ROM3)]
    A("front", {"type": "wall", "width": W, "height": H1, "thickness": T, "openings": ops, "at": [at(0, 0, z)]}, about="THE FRONT: three deep portals of twisted shafts under gables")
    A("front, middle", {"type": "wall", "width": 2 * m, "height": r4(H3 - H1), "thickness": T, "openings": [{"at": m, "width": wheel, "sill": r4((H3 - H1) / 2), "springing": r4((H3 - H1) / 2), "head": SEMI, "foot": SEMI, "surround": ROM1}], "at": [at(0, H1, z)], "standsOn": ["front"]}, about="the wheel window in its square")
    A("front, sides", {"type": "wall", "width": r4(k), "height": r4(H2 - H1), "thickness": T, "openings": [], "at": [at(q * c, H1, z) for q in (-1, 1)], "standsOn": ["front"]})
    def tri(nm, places, w, h, d, about=None, y0=0):
        f, g = Mesh(), Mesh(); w /= 2; f.rings([[(p * u, y0 + v, e) for u, v in ((w, 0), (w - .55, 0), (0, h - .55 * h / w), (0, h))] for e in (0, d)]) if 0 else None
        for p in (-1, 1): f.rings([[(p * u, v, e) for u, v in ((w, 0), (w - .5, 0), (0, h - .5 * h / w), (0, h))] for e in (0, d)])
        f.box(0, d / 2, 2 * w, d, -.35, 0)
        for i in range(1, 6):
            for p in (-1, 1): f.box(p * w * (1 - i / 6), d / 2, .34, .3, h * i / 6 + .05, h * i / 6 + .55)
        f.lathe([(.12, h), (.3, h + .3), (.12, h + .55), (.32, h + .9), (.0, h + 1.5)], 8, 0, d / 2); g.plate([(-w + .4, 0), (w - .4, 0), (0, h - .4 * h / w)], .02, d * .55); A(nm + " frames", f.part(at=places), about=about); A(nm + " mosaics", g.part(at=places))
    tri("great gable", [at(0, H3, z - T * .7)], 2 * m + .4, m * 1.25 * rise[0], T * .7, "THE GABLES, filled with mosaic on gold"); tri("side gables", [at(q * c, H2, z - T * .7) for q in (-1, 1)], k + .2, k * .72 * rise[1], T * .7)
    pw = doors[0] + 2.6; tri("middle portal gable", [at(0, dh + doors[0] / 2 + .5, z + .1)], pw, pw * .62, .5); sw = doors[1] + 2.0; tri("side portal gables", [at(q * c, dh * .82 + doors[1] / 2 + .5, z + .1) for q in (-1, 1)], sw, sw * .66, .5)
    p = Mesh()
    for x, h, w in ((-W / 2 - .2, tall[0], 2.5), (W / 2 + .2, tall[0], 2.5), (-m, tall[1], 1.9), (m, tall[1], 1.9)):
        p.box(x, z - T * .35, w, w + .5, 0, h); [p.box(x, z - T * .35, w + .35, w + .85, y, y + .35) for y in (1.6, H1 - .4, H2 - .4, h - .3) if y < h]
        for a in (-1, 1): [p.box(x + a * w * .42, z - T * .35 + b * w * .5, .2, .2, h, h + 2.6) for b in (-1, 1)]
        p.box(x, z - T * .35, w, w + .4, h + 2.6, h + 2.9); p.lathe([(w * .52, h + 2.9), (w * .1, h + 2.9 + w * 2.6), (w * .2, h + 3.2 + w * 2.6), (.0, h + 3.9 + w * 2.6)], 8, x, z - T * .35)
        for a in (-1, 1): [p.lathe([(w * .13, h + 2.9), (.0, h + 2.9 + w * .9)], 4, x + a * w * .42, z - T * .35 + b * w * .5) for b in (-1, 1)]
    A("front piers", p.part(), about="the four piers with their spires")
    s = Mesh(); n = max(6, round(2 * m / 1.1)); y0 = H3 - 2.9
    for i in range(n + 1): x = -m + 1 + (2 * m - 2) * i / n; s.lathe([(.12, y0), (.08, y0 + .15), (.08, y0 + 1.7), (.16, y0 + 1.95)], 6, x, z + .22)
    s.box(0, z + .15, 2 * m - 1.6, .5, y0 - .25, y0); s.box(0, z + .15, 2 * m - 1.6, .5, y0 + 1.95, y0 + 2.25); A("front gallery", s.part())
    st = Mesh()
    for i in range(n): x = -m + 1 + (2 * m - 2) * (i + .5) / n; st.lathe([(.24, y0), (.2, y0 + .6), (.24, y0 + 1.15), (.1, y0 + 1.25), (.15, y0 + 1.45), (.0, y0 + 1.65)], 7, x, z + .2)
    A("front saints", st.part(), about="the row of apostles over the window")


STRIPE = lambda a, b, **k: {"pattern": "stone/striped marble", "palette": [a, b, "#8b867c", "#d6d1c6"], **k}


# ================================================================ SIENA
def duomo_nuovo(A, s, L=46.0):
    """THE NEW CATHEDRAL that the plague of 1348 stopped: Siena meant the church it had to be the transept of one far larger. Its great front stands alone with the sky in
    its window (people walk along the top), and one row of its nave's arches, now the museum"""
    z = -30.9; x0 = 25.0; x1 = x0 + L; W = 31.0; P = lambda w, sp, sill=0, at_=0: {"at": at_, "width": w, "sill": sill, "springing": sp, "head": SEMI, "glass": False}
    A("new front", {"type": "wall", "width": W, "height": 36.0, "thickness": 2.6, "glass": False, "tiers": [{"h": 15.0, "openings": [P(5.0, 8.6)]}, {"h": 21.0, "openings": [P(8.4, 12.0, 2.0)]}], "courses": [{"y": 14.6, "h": .5, "out": .4, "profile": "band"}, {"y": 35.3, "h": .7, "out": .5, "profile": "band"}], "at": [at(x1, 0, z, Q)], "_about": "THE GREAT FRONT of the new cathedral (1339-48), its window open to the sky"})
    n = 4; step = L / n
    for i, sz in enumerate((-1, 1)):
        A(f"new nave arches {i + 1}", {"type": "wall", "width": L - 1.4, "height": 17.0, "thickness": 1.6, "glass": False, "openings": [P(8.2, 9.8, 0, (L - 1.4) * (k + .5) / n) for k in range(n)], "courses": [{"y": 16.4, "h": .6, "out": .3, "profile": "band"}], "at": [at(x0 + L / 2 - 2.0, 0, z + sz * 8.6 + .8 * sz, 0 if sz > 0 else 2 * Q)], **({"_about": "the arches of the nave that was never roofed"} if not i else {})})


def siena():
    s = Church("siena-cathedral", "Siena Cathedral", BAYS=6, BAY=8.2, VB=1, NW=9.4, PT=1.6, AW=5.9, AT=1.4, OPEN=6.0, SPRING=9.4, ARC=20.0, CLEAR=23.0, TOP=28.2, GAL=0, PITCH=24, SHED=14, LA=.7, LOMB=0, SH=.42, WIN=(1.9, 6.0), CWIN=(1.9, 1.6, 4.4)); A = s.add; HB = s.HB
    s.nave(about="the NAVE: six great round arches a side on clustered piers of black and white courses, the busts of 171 popes in a row over them")
    s.EZ = -s.NL / 2 - HB; sq = s.SQ
    A("crossing", {"type": "enclosure", "plan": {"rect": [sq, sq]}, "thickness": s.PT, "height": s.TOP, "openings": [arch(s.NW - .6, 18.6)], "interior": True, "at": [at(0, 0, s.EZ)]}, "the crossing under the dome")
    A("pendentives", {"type": "pendentives", "span": s.NW, "springing": 23.2, "sides": 24, "at": [at(0, 0, s.EZ)]}); R = s.NW / 2; W = 19.0
    A("dome's floor", {"type": "prism", "plan": {"rect": [W, W], "well": {"radius": R, "sides": 24}}, "height": .7, "flatRoof": True, "railing": False, "at": [at(0, s.TOP - .3, s.EZ)]}); y = s.TOP + .4
    A("inner drum", {"type": "ring", "count": 12, "rOuter": R + .9, "rInner": R, "height": 9.0, "y": y, "place": [at(0, 0, s.EZ)], "opening": {"width": 1.0, "sill": 4.6, "springing": 6.6, "head": SEMI}}); A("inner dome", {"type": "dome", "radius": R + .5, "thickness": .5, "sides": 24, "head": SEMI, "at": [at(0, y + 8.98, s.EZ)]}, "the dome seen from inside, a sky of gold stars")
    A("drum", {"type": "ring", "count": 12, "rOuter": 9.0, "rInner": 8.2, "height": 4.4, "y": y, "place": [at(0, 0, s.EZ)], "solid": True}, "the DOME on its base of many sides, two open galleries round it, copper-sphered under Bernini's lantern"); g = {"type": "ring", "count": 36, "place": [at(0, 0, s.EZ)], "glass": False, "outside": True}
    A("dome gallery", {**g, "rOuter": 9.0, "rInner": 8.55, "height": 3.4, "y": y + 4.4, "opening": {"width": .95, "sill": .5, "springing": 2.4, "head": SEMI}}); A("dome gallery floor", {"type": "ring", "count": 12, "rOuter": 9.2, "rInner": 6.4, "height": .4, "y": y + 7.8, "solid": True, "place": [at(0, 0, s.EZ)]}); A("dome wall", {"type": "ring", "count": 12, "rOuter": 7.9, "rInner": 7.2, "height": 8.0, "y": y + 4.4, "place": [at(0, 0, s.EZ)], "opening": {"width": 1.2, "sill": 5.0, "springing": 6.4, "head": SEMI}, "glass": True})
    A("dome cornice", {"type": "ring", "count": 12, "rOuter": 8.45, "rInner": 7.2, "height": .45, "y": y + 12.38, "solid": True, "place": [at(0, 0, s.EZ)]})
    A("dome", {"type": "dome", "radius": 8.2, "thickness": 0, "cap": False, "sides": 12, "head": {"profile": "pointed", "spread": .1}, "at": [at(0, y + 12.8, s.EZ)]}); A("dome ribs", {"type": "ribs", "on": "dome", "count": 12, "width": .35, "depth": .25}); l = Mesh(); yt = y + 12.8 + 8.6
    l.lathe([(1.5, yt - .8), (1.5, yt), (1.0, yt + .1), (1.0, yt + 2.6), (1.35, yt + 2.8), (1.35, yt + 3.0), (.8, yt + 3.6), (.3, yt + 4.3), (.25, yt + 4.6), (.6, yt + 5.0), (.6, yt + 5.5), (.1, yt + 5.9), (.06, yt + 7.4), (.0, yt + 7.5)], 12, 0, s.EZ); [l.lathe([(.14, yt), (.12, yt + 2.7)], 6, 1.2 * math.cos(PI / 4 * i), s.EZ + 1.2 * math.sin(PI / 4 * i)) for i in range(8)]; A("lantern", l.part())
    # the arms, two bays each
    TL = 17.0; TX = HB + TL / 2; hi = {"openings": {"pattern": "2", "width": 1.7, "gap": 5.0, "pier": 2.0, "sill": 2.6, "springing": 6.8, "head": SEMI, "surround": ROM1}}; a = HB + s.AW / 2 - TX
    for q, nm in ((1, "south"), (-1, "north")):
        A(f"{nm} transept", {"type": "enclosure", "plan": {"rect": [TL, sq]}, "thickness": s.PT, "height": s.TOP, "openings": [], "interior": True, "at": [at(q * TX, 0, s.EZ)], "tiers": [{"h": 15.4, "openings": []}, hi],
                             "faces": {("3" if q > 0 else "1"): [arch(s.NW - .6, 18.6)], "0": [{"h": 15.4, "openings": [arch(5.4, 9.4, q * a)]}, {"openings": []}], ("1" if q > 0 else "3"): [{"h": 15.4, "openings": [arch(2.0, 4.6, surround=ROM3)] if q > 0 else []}, {"openings": [rose(4.6, 5.6)]}]}}, "the transept's arms" if q > 0 else None)
        s.vault(f"{nm} transept vault", q * (TX - s.PT / 2), s.EZ, TL - s.PT, s.NW); A(f"{nm} transept roof", {"type": "roof", "form": "gable", "width": sq + .6, "length": TL, "pitch": s.PITCH, "at": [at(q * TX, s.ROOF, s.EZ, q * Q)]})
    # the choir, four bays with a flat east end and Duccio's round window
    L = 22.0; z0 = s.EZ - HB; s.AZ = z0 - L + 3.2; side = [{"h": 15.4, "openings": []}, hi]
    A("choir", {"type": "enclosure", "plan": {"rect": [sq, L]}, "thickness": s.PT, "height": s.TOP, "openings": [], "interior": True, "at": [at(0, 0, z0 - L / 2)], "faces": {"0": [arch(s.NW - .6, 18.6)], "1": side, "3": side, "2": [{"h": 13.0, "openings": []}, {"openings": [rose(6.0, 6.6, surround=ROM1)]}]}}, "the choir, flat at its end, with the round window of 1288 after Duccio's drawing")
    s.vault("choir vault", 0, z0 - L / 2, s.NW, L - 2 * s.PT); A("choir roof", {"type": "roof", "form": "gable", "width": sq + .6, "length": L, "pitch": s.PITCH, "at": [at(0, s.ROOF, z0 - L / 2)]})
    # the bell tower: one more light to each storey as it climbs
    w = 7.6; tx, tz = HB + TL * .30, z0 - w / 2; H = 60.0; n = 6; h0 = 24.0; h = (H - h0) / n; T = [{"h": h0, "openings": []}]
    for i in range(n): T.append({**({"h": r4(h)} if i < n - 1 else {}), "openings": {"pattern": str(i + 1), "width": .72, "gap": .24, "pier": .6, "sill": 1.2, "springing": 3.8, "head": SEMI}})
    A("campanile", {"type": "enclosure", "plan": {"rect": [w, w]}, "thickness": 1.1, "height": H, "glass": False, "tiers": T, "at": [at(tx, 0, tz)]}, "the BELL TOWER (1313), 77 m: one light in the lowest storey, two in the next, and so to six"); A("campanile spire", {"type": "roof", "form": "pyramid", "width": w - .8, "length": w - .8, "pitch": 74, "overhang": 0, "at": [at(tx, H + .5, tz)]}); c = Mesh(); c.box(0, 0, w + .7, w + .7, H, H + .5); [c.lathe([(.8, H + .5), (.8, H + 2.4), (.95, H + 2.5), (.0, H + 6.4)], 4, p * (w / 2 - .55), q * (w / 2 - .55)) for p in (-1, 1) for q in (-1, 1)]; A("campanile crown", c.part(at=[at(tx, 0, tz)])); s.S.D.build.remove("campanile crown"); s.S.D.build.insert(s.S.D.build.index("campanile spire"), "campanile crown")
    fz = s.NL / 2 + 2.6; front(A, fz, r4(s.BW + 1.4), HB + .4, 13.8, 21.6, 30.0, 2.6, (3.6, 2.8), 6.6, (24.0, 27.0))
    # the she-wolf's column beside the front, and the steps
    f = Mesh(); [f.box(0, fz + 2.6 + (4 - i) * .42 / 2 - .0, s.BW + 8 + (4 - i) * .8, 5.2 + (4 - i) * .42, i * .16, (i + 1) * .16) for i in range(0)]; k = Mesh(); kx, kz = -s.BW / 2 - 4.5, fz + 3.0
    k.box(kx, kz, 1.3, 1.3, 0, .8); k.lathe([(.42, .8), (.42, 1.0), (.32, 1.2), (.27, 6.2), (.45, 6.7), (.45, 6.9)], 14, kx, kz); k.box(kx, kz, .7, 1.7, 6.9, 7.05); A("wolf column", k.part(), "the column with the SHE-WOLF and the twins, Siena's own as well as Rome's"); wf = Mesh()
    wf.rings([[(kx + r * math.cos(t), 7.85 + yy + r * 1.1 * math.sin(t), kz + zz) for t in (2 * PI * i / 8 for i in range(8))] for zz, r, yy in ((-.6, .1, .05), (-.55, .2, 0), (-.1, .2, 0), (.35, .24, .02), (.6, .15, .18), (.75, .17, .28), (.98, .07, .2))]); [wf.box(kx + p * .13, kz + q, .1, .12, 7.05, 7.75) for p in (-1, 1) for q in (-.45, .4)]; [wf.lathe([(.08, 7.05), (.1, 7.25), (.06, 7.4), (.08, 7.5), (.0, 7.6)], 6, kx, kz + q) for q in (-.15, .12)]; A("she-wolf", wf.part())
    # inside: popes' busts, Pisano's pulpit, the altar under its bronze tabernacle, benches
    b = Mesh(); b.box(0, .2, 1.0, .5, -.5, -.3); b.lathe([(.34, -.3), (.4, .1), (.16, .3), (.24, .55), (.2, .8), (.0, .95)], 8, 0, .24); pb = 14.55; m_ = 7
    A("popes", b.part(at=[at(q * (s.NW / 2 - .02), 16.7, -s.NL / 2 + s.BAY * i + 1.1 + (s.BAY - 2.2) * (j + .5) / m_, -q * Q) for q in (-1, 1) for i in range(s.BAYS) for j in range(m_)]), "the row of popes' busts under the cornice"); cn = Mesh(); cn.box(0, .25, s.NL, .5, 16.05, 16.2); cn.box(0, .3, s.NL, .6, 17.9, 18.2); A("popes' cornice", cn.part(at=[at(q * s.NW / 2, 0, 0, -q * Q) for q in (-1, 1)]))
    p, px, pz = Mesh(), -HB - 1.8, s.EZ + .6; p.lathe([(2.0, 0), (2.0, .25), (1.8, .3)], 8, px, pz)
    for i in range(8): t = PI / 4 * (i + .5); p.lathe([(.22, .3), (.12, .55), (.11, 2.5), (.24, 2.85)], 8, px + 1.5 * math.cos(t), pz + 1.5 * math.sin(t))
    p.lathe([(.14, .3), (.13, 2.8)], 8, px, pz); p.lathe([(0, 2.85), (1.8, 2.85), (1.9, 3.1), (1.75, 3.2), (1.75, 4.5), (1.95, 4.65), (1.95, 4.8), (1.55, 4.8), (1.55, 3.3), (0, 3.3)], 8, px, pz); A("pulpit", p.part(), "NICOLA PISANO'S PULPIT (1265-68), an octagon of carved panels on columns, some standing on lions")
    Y = .48; [A("sanctuary" if i == 0 else f"sanctuary step {i + 1}", {"type": "box", "width": s.NW - .8, "length": r4(L + 3 - .42 * i), "height": .16, "walked": True, "at": [at(0, i * .16, z0 + 1.0 - .42 * i - (L + 3 - .42 * i) / 2 - .0)]}) for i in range(3)]; az = z0 - 8.0; al = Mesh(); al.box(0, az, 3.4, 1.4, Y, Y + 1.05); A("high altar", al.part()); tb = Mesh(); tb.box(0, az - .3, 1.3, .8, Y + 1.05, Y + 1.6); tb.lathe([(.3, Y + 1.6), (.7, Y + 2.0), (.7, Y + 2.4), (.4, Y + 2.7), (.8, Y + 3.6), (.2, Y + 4.3), (.0, Y + 4.8)], 12, 0, az - .3); [tb.lathe([(.12, Y + 1.05), (.03, Y + 1.2), (.03, Y + 1.9), (.0, Y + 1.95)], 6, q * x, az) for q in (-1, 1) for x in (1.0, 1.4)]; A("altar bronze", tb.part(), "the bronze tabernacle (Vecchietta, 1472)")
    A("choir stalls", thing("choir-stall", [[r4(q * (s.NW / 2 - .75)), Y, r4(z0 - 11.0 - .72 * k_), r4(-q * Q)] for q in (-1, 1) for k_ in range(9)])); A("seating", zone("seating", 7.4, 26.0, [0, 0, -9.0, r4(Q)]))
    duomo_nuovo(A, s)
    W_, B_ = "#e4e0d5", "#3b403c"; ST = STRIPE(W_, B_)
    s.S.write("SIENA CATHEDRAL (Santa Maria Assunta, about 1215-1370), white marble and greenish black in courses, inside and out. MEASURED (Wikipedia): the dome of 1264 on a six-sided base, the round window of 1288, the front's three mosaics of 1878, Pisano's pulpit of 1265-68. WELL KNOWN: 89 m long, 24 m across the aisles, the bell tower 77 m with one to six lights, the busts of the popes, the vaults blue with gold stars, Bernini's lantern, the she-wolf's column. ESTIMATED: six bays of 8.2 m, the storeys, the dome (its open width inside is 9.4 m here, in truth about 17 m over six piers). NOT BUILT: the pavement of 56 inlaid scenes (a floor of cut marbles stands for it), the Piccolomini Library, the Chigi chapel, the baptistery under the choir. (code/tools/archgen/tuscan.py)",
              [{"parts": ["new front", "new nave arches 1", "new nave arches 2"], "pattern": "stone/ashlar", "palette": ["#c9a98a", "#bd9a7b", "#d6bb9f", "#a5846a"], "_about": "the unfinished cathedral: bare stone and brick"}, {"parts": ["great gable mosaics", "middle portal gable mosaics"], "pattern": "mosaic/gold virgin", "align": "part"}, {"parts": ["side gables mosaics", "side portal gables mosaics"], "pattern": "mosaic/gold fathers", "align": "part"}, {"parts": ["altar bronze", "she-wolf"], "color": "#6d5a34", "accent": "#4c3f26", "pat": "metal"}, {"parts": ["lantern"], **GILT}, {"parts": ["popes", "popes' cornice", "pulpit", "high altar", "front saints", "front gallery", "wolf column"], "pattern": "stone/marble", "palette": "carrara"},
               {"parts": ["choir stall oak", "choir stall desk"], "color": "#5b3d25", "accent": "#3b2616", "pat": "wood"}, {"parts": ["kind:vault", "kind:groin", "inner dome", "pendentives"], "side": "in", "pattern": "painted/starry vault", "palette": "starry"}, {"parts": ["kind:vault", "kind:groin"], "pattern": "painted/starry vault", "palette": "starry"},
               {"parts": ["kind:glass"], "opening": "round", "map": "opening", "pattern": "glass/rose chartres", "palette": "chartres"}, {"parts": ["kind:glass"], "map": "opening", "turn": 90, "opening": "tall", "pattern": "glass/saint bishop", "palette": "chartres"}, {"parts": ["kind:glass"], "pattern": "painted/stained glass", "palette": "stained"},
               {"parts": ["front", "front, middle", "front, sides"], "side": "out", "pattern": "stone/ashlar two stones", "palette": ["#e2dccd", "#c8958a", "#d5cebd", "#b9776d"]}, {"parts": ["front piers", "great gable frames", "side gables frames", "middle portal gable frames", "side portal gables frames"], "pattern": "stone/marble", "palette": ["#ddd5c4", "#c9bfac", "#e8e2d4", "#ad8d80"]},
               {"parts": ["dome", "dome ribs"], "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": ["kind:roof"], "surface": "roof", "pattern": "roofs/coppi", "palette": "coppi-terracotta"}, {"parts": ["campanile spire"], "pattern": "stone/ashlar", "palette": "limestone"}, {"surface": "floor", "side": "in", "pattern": "floors/opus sectile", "palette": ["#e3ddcf", "#4a4c48", "#b98f7c", "#c9b27f"]}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite"}, ST],
              {"color": W_, "accent": B_, "pat": "ashlar"}, **BASE(6, .8, 5))


# ================================================================ ORVIETO
def orvieto():
    S = Site("orvieto-cathedral", "Orvieto Cathedral"); A = S.D.add; NW, T, AW, TA = 13.6, 1.5, 6.7, 1.5; HB = NW / 2 + T; BW = 2 * (HB + AW + TA); n, b = 6, 9.6; NL = n * b; CH, TOP, EAVE = 10.6, 30.0, 15.2; X = HB - T / 2; WX = BW / 2; z1, z0 = NL / 2, -NL / 2; ARC = 18.2
    for q, nm in ((-1, "north"), (1, "south")):
        row(A, f"arcade {nm}", (q * X, z0), (q * X, z1), ARC - CH, T, n, 7.3, .35, y=CH, head=SEMI, about="THE NAVE: six round arches a side on round pillars in courses of basalt and travertine" if q < 0 else None, standsOn=["pillars"])
        A(f"clerestory {nm}", {"type": "wall", "width": NL, "height": r4(TOP - ARC), "thickness": T, "openings": [o((i + .5) * b, 1.7, 3.0, 8.0, PT) for i in range(n)], "at": [at(q * HB, ARC, 0, q * Q)], "standsOn": [f"arcade {nm}"]})
        ops = []
        for i in range(n): ops += [o((i + .5) * b, 4.2, 0, 4.6, SEMI, glass=False)] + ([o((i + 1) * b, 1.5, 4.6, 10.2, PT)] if i < n - 1 else [])
        A(f"aisle wall {nm}", {"type": "wall", "width": NL, "height": EAVE, "thickness": TA, "openings": ops, "at": [at(q * WX, 0, 0, q * Q)]}, about="the aisles' walls with a half-round chapel at every bay, windows between them, the lower panes of alabaster" if q < 0 else None)
    c = Mesh(); c.lathe([(1.3, 0), (1.3, .5), (1.22, .6), (1.22, .75), (1.0, 1.0), (.98, CH - 1.7), (1.1, CH - 1.6), (1.12, CH - 1.4), (1.45, CH - .5), (1.45, CH - .3)], 8 * 3); c.box(0, 0, 2.7, 2.7, CH - .3, CH); A("pillars", c.part(at=[at(q * X, 0, z0 + b * i) for q in (-1, 1) for i in range(1, n)])); h = Mesh(); h.box(0, 0, T, 2.4, 0, CH); A("end piers", h.part(at=[at(q * X, 0, z) for q in (-1, 1) for z in (z0 + .6, z1 - .6)])); S.D.first(["pillars", "end piers"])
    R = 2.9; ring = {"type": "ring", "count": 12, "turn": .5, "at": [0, 1, 2, 9, 10, 11], "rOuter": R, "rInner": R - .7, "place": [at(q * WX, 0, z0 + b * (i + .5), q * Q) for q in (-1, 1) for i in range(n)]}
    A("chapels", {**ring, "height": 9.0, "opening": {"width": .8, "sill": 2.6, "springing": 5.2, "head": SEMI}}, about="the little half-round chapels, like a row of turrets along the flanks"); A("chapels' vaults", {"type": "dome", "sweep": .5, "sides": 12, "radius": R - .1, "thickness": .5, "head": SEMI, "at": [[p[0], 7.0, p[2], p[3]] for p in ring["place"]]}); A("chapels' roofs", {"type": "dome", "sweep": .5, "sides": 12, "radius": R + .25, "thickness": 0, "head": {"profile": "trigonal", "rise": 1.6}, "at": [[p[0], 9.0, p[2], p[3]] for p in ring["place"]]})
    A("chapels' air", {"type": "interior", "plan": {"sides": 12, "radius": R - .35}, "arc": [-90, 90], "height": 7.0, "at": ring["place"]})
    # open timber roofs over nave and aisles
    pit = 25; A("nave roof", {"type": "roof", "form": "gable", "width": r4(2 * HB + .8), "length": NL, "pitch": pit, "at": [at(0, TOP + .5, 0)]}); wa = AW + TA; A("aisle roofs", {"type": "roof", "form": "shed", "width": r4(wa + .3), "length": NL, "pitch": 13, "at": [at(-(HB + wa / 2), EAVE + .3, 0, 0), at(HB + wa / 2, EAVE + .3, 0, PI)]})
    A("nave boards", box(NW + .4, NL, .2, [at(0, TOP + .3, 0)])); A("aisle boards", box(AW + .2, NL, .2, [at(q * (HB + AW / 2), EAVE + .1, 0) for q in (-1, 1)])); t = Mesh(); t.box(0, 0, NW + 1.2, .45, TOP - .3, TOP + .3); [t.box(q * (NW / 2 - .4), 0, .8, .5, TOP - .9, TOP - .3) for q in (-1, 1)]; A("tie beams", t.part(at=[at(0, 0, z0 + 1.6 + 3.2 * i) for i in range(int(NL / 3.2))]), about="the painted beams of the open roof (boarded over here)"); t = Mesh(); t.box(0, 0, AW + .6, .35, EAVE - .35, EAVE + .1); A("aisle beams", t.part(at=[at(q * (HB + AW / 2), 0, z0 + 1.6 + 3.2 * i) for q in (-1, 1) for i in range(int(NL / 3.2))]))
    p = Mesh(); p.lathe([(.0, 0), (.0, .1)], 4) if 0 else None
    room(A, "nave air", 2 * HB - .02, NL, TOP, 0, 0); [room(A, f"aisle air {q}", AW, NL, EAVE, q * (HB + AW / 2), 0) for q in (-1, 1)]
    # the transept in one line with the aisles, the square choir, the two painted chapels
    TL = 13.0; tz = z0 - TL / 2; big = dict(w=11.6, s=17.6); LX = BW / 2 - WX
    A("transept", {"type": "enclosure", "plan": {"rect": [BW, TL]}, "thickness": 1.5, "height": TOP, "openings": [], "interior": True, "at": [at(0, 0, tz)], "faces": {"0": [arch(5.6, 9.0, -(HB + AW / 2)), arch(big["w"], big["s"]), arch(5.6, 9.0, HB + AW / 2)], "2": [arch(big["w"], big["s"])], "1": [{"h": 12.0, "openings": [arch(5.0, 6.4)]}, {"openings": [rose(4.6, 9.0)]}], "3": [{"h": 12.0, "openings": [arch(5.0, 6.4)]}, {"openings": [rose(4.6, 9.0)]}]}}, about="the transept, no wider than the nave with its aisles")
    A("transept roof", {"type": "roof", "form": "gable", "width": TL + .8, "length": BW, "pitch": pit, "at": [at(0, TOP + .5, tz, Q)]}); xs = (BW - 3.0) / 3
    V = lambda nm, x, z, w, l, spr, top: A(nm, {"type": "groin", "width": r4(w), "length": r4(l), "springing": spr, "top": top, "across": {"profile": "pointed", "spread": r4(max(0, ((l / 2) ** 2 - (w / 2) ** 2) / (2 * (w / 2) ** 2)))} if l > w else SEMI, "along": SEMI if l >= w else {"profile": "pointed", "spread": r4(((w / 2) ** 2 - (l / 2) ** 2) / (2 * (l / 2) ** 2))}, "at": [at(x, 0, z)] if not isinstance(x, tuple) else [at(q, 0, z) for q in x]})
    A("transept ceiling", {"type": "box", "width": r4(BW - 1), "length": TL - 1, "height": .4, "flatRoof": True, "at": [at(0, TOP - .4, tz)]}); V("transept vaults", (-xs, 0, xs), tz, xs, TL - 3.0, TOP - .7 - xs / 2, TOP - .4)
    CL = 16.0; cz = z0 - TL - CL / 2; lt = [o(HB - 0 - HB + (i - 1.5) * 1.55, 1.3, 7.0, 21.0, SEMI) for i in range(4)]
    A("choir", {"type": "enclosure", "plan": {"rect": [2 * HB, CL]}, "thickness": T, "height": TOP, "openings": [], "interior": True, "at": [at(0, 0, cz)], "faces": {"0": [arch(big["w"], big["s"])], "2": lt}}, about="the square CHOIR with its tall window of four lights (Giovanni di Bonino, 1328-34)"); V("choir vault", 0, cz, NW, CL - 2 * T, TOP - .7 - NW / 2, TOP); A("choir roof", {"type": "roof", "form": "gable", "width": 2 * HB + .8, "length": CL, "pitch": pit, "at": [at(0, TOP + .5, cz)]})
    KX, KZ = 13.0, 10.4; kx = BW / 2 + KX / 2
    for q, nm in ((1, "San Brizio chapel"), (-1, "Corporal chapel")):
        A(nm, {"type": "enclosure", "plan": {"rect": [KX, KZ]}, "thickness": 1.1, "height": 14.6, "openings": [], "interior": True, "at": [at(q * kx, 0, tz)], "faces": {("3" if q > 0 else "1"): [arch(5.0, 6.4)], ("1" if q > 0 else "3"): [arch(1.0, 7.4, -2.2, 3.6), arch(1.0, 7.4, 2.2, 3.6)]}}, about="the CHAPEL OF SAN BRIZIO, painted by Fra Angelico and Luca Signorelli with the end of the world (1447-1504)" if q > 0 else "the chapel of the Corporal, for the cloth of the miracle of Bolsena")
    V("chapels' groins", (-kx, kx), tz, KX - 2.2, KZ - 2.2, 14.3 - (KX - 2.2) / 2, 14.6); A("side chapels' roofs", {"type": "roof", "form": "gable", "width": KZ + .6, "length": KX, "pitch": pit, "at": [at(q * kx, 14.6, tz, Q) for q in (-1, 1)]})
    front(A, z1 + 2.6, r4(BW + 6.4), HB + .7, 15.6, 24.6, 34.6, 2.6, (5.0, 3.6), 9.4, (32.0, 41.0), (1.0, 1.15), 7.4)
    # inside: altar, crucifix, stalls, benches, font
    [A("sanctuary" if i == 0 else f"sanctuary step {i + 1}", {"type": "box", "width": NW - .6, "length": r4(CL - 1.8 + 1.2 - .42 * i), "height": .16, "walked": True, "at": [at(0, i * .16, r4(cz + (CL / 2 + .9 - .42 * i) - (CL - .6 - .42 * i) / 2))]}) for i in range(4)]; Y = .64; al = Mesh(); al.box(0, cz, 3.2, 1.3, Y, Y + 1.05); A("high altar", al.part()); g = Mesh(); g.box(0, cz - .3, .12, .12, Y + 1.05, Y + 4.4); g.box(0, cz - .3, 1.9, .12, Y + 3.2, Y + 3.36); [g.lathe([(.13, Y + 1.05), (.03, Y + 1.2), (.03, Y + 1.9), (.0, Y + 1.95)], 6, x, cz) for x in (-1.3, -.8, .8, 1.3)]; A("altar gilt", g.part())
    A("choir stalls", thing("choir-stall", [[r4(q * (NW / 2 - .75)), Y, r4(cz + 4 - .72 * k_), r4(-q * Q)] for q in (-1, 1) for k_ in range(12)])); A("seating", zone("seating", 9.6, 34.0, [0, 0, -7.0, r4(Q)])); f = Mesh(); f.lathe([(1.5, 0), (1.5, .3), (.5, .5), (.45, 1.0), (1.4, 1.4), (1.5, 1.6), (1.2, 1.6), (.9, 1.3), (.0, 1.2)], 8, -HB - AW / 2, z1 - 6); A("font", f.part())
    W_, B_ = "#dcd3bf", "#5d646b"; ST = STRIPE(W_, B_)
    S.write("ORVIETO CATHEDRAL (Santa Maria Assunta, 1290-1607), built for the bloodstained cloth of the miracle of Bolsena. MEASURED (Wikipedia): begun 1290, the front Lorenzo Maitani's (from 1310), the wheel window Orcagna's (1354-80), layers of white travertine and blue-grey basalt on walls and pillars, a choir window of four lights. WELL KNOWN: three gables of mosaic between four spired piers, about 40 m wide and 52 m high, half-round chapels along the flanks, an open timber roof, round arches on round pillars, about 90 m long. ESTIMATED: six bays of 9.6 m, the storeys. SIMPLIFIED: the mosaics are types, the gold of the front between them plain stone. NOT BUILT: Maitani's reliefs on the piers (Genesis to the Last Judgement), Signorelli's paintings, the bronze doors, the statues of the evangelists. (code/tools/archgen/tuscan.py)",
            [{"parts": ["great gable mosaics", "middle portal gable mosaics"], "pattern": "mosaic/gold virgin", "align": "part"}, {"parts": ["side gables mosaics", "side portal gables mosaics"], "pattern": "mosaic/gold fathers", "align": "part"}, {"parts": ["altar gilt"], **GILT}, {"parts": ["high altar", "font", "front saints", "front gallery"], "pattern": "stone/marble", "palette": "carrara"}, {"parts": ["nave boards", "aisle boards", "tie beams", "aisle beams", "choir stall oak", "choir stall desk"], "color": "#6a4a2e", "accent": "#46301d", "pat": "wood"},
             {"parts": ["San Brizio chapel"], "surface": "wall", "side": "in", "above": 2.2, "pattern": "panels/last judgement", "align": "part"}, {"parts": ["chapels' groins"], "pattern": "painted/starry vault", "palette": "starry"}, {"parts": ["kind:vault", "kind:groin"], "pattern": "stone/plaster", "palette": ["#d9cfb9", "#cbc0a8", "#e5ddcb", "#b7ab91"]},
             {"parts": ["kind:glass"], "opening": "round", "map": "opening", "pattern": "glass/rose stone 12", "palette": "chartres"}, {"parts": ["kind:glass"], "map": "opening", "turn": 90, "opening": "tall", "pattern": "glass/medallion stack", "palette": "cologne"}, {"parts": ["kind:glass"], "pattern": "stone/marble", "palette": "alabaster"},
             {"parts": ["front", "front, middle", "front, sides"], "side": "out", "pattern": "stone/ashlar two stones", "palette": ["#e0d6c0", "#c9a07f", "#d3c8b0", "#b98d6d"]}, {"parts": ["front piers", "great gable frames", "side gables frames", "middle portal gable frames", "side portal gables frames"], "pattern": "stone/marble", "palette": ["#ddd2bc", "#c8bba2", "#e8dfcc", "#b0987c"]},
             {"parts": ["kind:roof", "chapels' roofs"], "surface": "roof", "pattern": "roofs/coppi", "palette": "coppi-terracotta"}, {"surface": "floor", "side": "in", "pattern": "floors/flagstones", "palette": ["#a5564a", "#94493e", "#b36657", "#7b3c33"]}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite"}, {"parts": ["clerestory north", "clerestory south", "aisle wall north", "aisle wall south", "arcade north", "arcade south", "transept", "choir"], "surface": "wall", "side": "in", "above": 1.6, "pattern": "stone/striped courses", "palette": ["#ded6c4", "#9aa0a3", "#cfc6b2", "#b9b7ae"]}, ST],
            {"color": W_, "accent": B_, "pat": "ashlar"}, era="1290-today", region="Italy", **BASE(6, .9, 6))


ALL = {"siena-cathedral": siena, "orvieto-cathedral": orvieto}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
