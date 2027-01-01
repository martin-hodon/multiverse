# THREE MEMORIAL AND SHOW BUILDINGS (2026-12-26):
#   walhalla          near Regensburg, Leo von Klenze, 1830-42: a Doric temple on terraces over the Danube, a hall of famous Germans in it
#   mazar-e-quaid     Karachi, Yahya Merchant, 1970: the tomb of Muhammad Ali Jinnah
#   niteroi-museum    Oscar Niemeyer, 1996: a saucer on a stem over the bay of Rio
#     python3 code/tools/archgen/memorials.py [name...]
# What is MEASURED (Wikipedia), ESTIMATED and NOT BUILT stands over each.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at, op, wall_at, FLAT
from monument import Site, box, heightfield, lines
from meshkit import Mesh
from passage_tombs import Skin
from greek_west import peripteral
from ravenna import rails
from statuary import statue, FACE_PZ

Q = math.pi / 2


# ---- WALHALLA -----------------------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia): the temple 66.7 by 31.6 m and 20 high, a Doric peripteros (8 by 17 columns, after the Parthenon); with its terraces 125 m long and 55 high; the hall 48.5 by 14 m, 15.5 high; 358 marble steps.
# WELL KNOWN: the hall in three bays between piers, walls of Adnet marble, busts in rows on consoles, fourteen Valkyries as caryatids over them, Rauch's six Victories, King Ludwig seated at the far end, an iron roof
# in blue and gold with skylights. The way up FROM PHOTOGRAPHS (one flight, a pair outward, a pair inward, one flight). ESTIMATED: the terraces' heights, the flights' measures, the hall's divisions. NOT BUILT: the names' tablets, the frieze's reliefs. THE FRAME: +z the Danube (south).
def walhalla():
    S = Site("walhalla", "Walhalla"); A = S.D.add; Y = 35.0
    # THE STAIRS, from the river up: one broad flight to a landing, a pair outward to the great platform, a pair back inward against the next wall to a landing in
    # the middle, one straight flight over the terraces to the temple. Heights: the landing, the platform, the landing over it, the temple's terrace
    L1, L2, L3 = 10.0, 15.0, 22.0; RUN, STEP = .32, .165; far = lambda h: round(h / STEP) * RUN
    TZ, TW = 38.0, 22.0; up = far(Y - L3); rise = (Y - L3) / 3; tiers = [(TZ + up * k / 3, TW + 3.5 * k, Y - rise * k) for k in range(3)]             # (the terraces: front, half width, top)
    BZ, BW = TZ + up + 4.7, TW + 10.5; PW, OW, MID = 5.0, 6.0, 6.0; TR = BZ + PW + 6.0; AZ, AW = TR + OW + 1.0, 39.0; FW = 7.5                      # (the wall over the platform, the trough of the outer pair, the platform)
    ground = [(-48, Y - 1.4), (20, Y - 1.4), (TZ, 29.5), (tiers[1][0], 25.4), (tiers[2][0], 21.0), (BZ, L2 - .3), (TR, L1 - .7), (AZ, L1 - 1.2), (AZ + far(L1), 0), (200, 0)]
    def hill(x, z):
        k = next(k for k in range(1, len(ground)) if z <= ground[k][0]); (z0, y0), (z1, y1) = ground[k - 1], ground[k]
        return max(-.05, y0 + (y1 - y0) * (z - z0) / (z1 - z0) - .05 - max(0, abs(x) - 45) * (.32 if z < 95 else 0) * min(1, max(0, (110 - z) / 30)))
    A("hill", heightfield(sorted(set(lines(-74, 74, 6.0) + [-AW, AW])), sorted(set(lines(-48, 124, 5.5) + [r4(z) for z, _ in ground[1:-1]])), hill), about="the Braeuberg, over the Danube")
    def terrace(name, x0, x1, z0, z1, top, foot, about=None): A(name, box(x1 - x0, z1 - z0, top - foot, [at((x0 + x1) / 2, foot, (z0 + z1) / 2)], walked=True), about=about)
    terrace("terrace 1", -TW, TW, -42.0, TZ, Y, Y - rise - .9, "THE TERRACES that carry the temple, their walls of great many-sided blocks")
    for k, ((zi, wi, _), (z, w, y)) in enumerate(zip(tiers, tiers[1:] + [(BZ, BW, L3)])):                                                            # (each round three sides of the one over it)
        wi -= .6; zi -= .6; A(f"terrace {k + 2}", {"type": "prism", "plan": {"points": [[r4(x), r4(q)] for x, q in ((-w, -42), (-w, z), (w, z), (w, -42), (wi, -42), (wi, zi), (-wi, zi), (-wi, -42))]},
                                                   "height": r4(rise + .9 if z < BZ else L3 - L2 + 1.5), "at": [at(0, y - (rise + .9 if z < BZ else L3 - L2 + 1.5), 0)], "walked": True})
    terrace("platform back", -AW, AW, BZ - 1.0, TR, L2, 4.0, "THE GREAT PLATFORM, the broadest, the two pairs of stairs on it")
    OX = FW + far(L2 - L1); [terrace(f"platform {n}", min(s * OX, s * AW), max(s * OX, s * AW), TR - .1, AZ, L2, 4.0) for s, n in ((-1, "left"), (1, "right"))]
    terrace("lower landing", -FW, FW, TR - .1, AZ, L1, 4.0); terrace("upper landing", -MID, MID, BZ - .1, BZ + PW, L3, L2 - .5)
    A("hall of expectation door", box(1.8, .12, 3.0, [at(0, L2, BZ + PW)]), about="the door to the Hall of Expectation, built for those not yet dead; shut")
    A("forecourt", box(148, 124 - AZ - far(L1) + .3, .1, [at(0, -.05, (124 + AZ + far(L1) - .3) / 2)], walked=True))
    def flight(name, x, z, yaw, w, y0, y1, about=None):
        """a flight from (x, z), its foot's right-hand corner, climbing along its yaw, solid"""
        n = round((y1 - y0) / STEP); A(name, {"type": "flight", "width": w, "run": RUN, "rise": r4((y1 - y0) / n), "base": r4(y0), "top": r4(y1), "landing": 0, "soffit": 0, "at": [at(x, 0, z, yaw)]}, about=about)
    def cheeks(name, y0, y1, foot, ats, over=.9, t=1.0):
        """walls beside flights from y0 to y1, `over` above their steps, sloping with them"""
        l = far(y1 - y0); A(name, {"type": "screen", "outline": [[r4(u), r4(v)] for u, v in ((-.7, foot), (l, foot), (l, y1 + over), (0, y0 + over), (-.7, y0 + over))], "t": t, "at": ats})
    flight("great stair", FW, AZ + far(L1), Q, 2 * FW, 0, L1, "THE STAIRS, 358 steps of marble in all")
    cheeks("great stair cheeks", 0, L1, -.3, [at(FW + 1.0, 0, AZ + far(L1), Q), at(-FW, 0, AZ + far(L1), Q)])
    flight("outer stair right", FW, AZ - 1.0, 0, OW, L1, L2, "the lower pair, outward from the landing to the platform"); flight("outer stair left", -FW, TR, math.pi, OW, L1, L2)
    cheeks("outer stair cheeks", L1, L2, L1 - 2.0, [at(FW, 0, AZ, 0), at(-FW, 0, AZ - 1.0, math.pi)])
    IX = MID + far(L3 - L2)
    flight("inner stair right", IX, BZ, math.pi, PW, L2, L3, "the upper pair, back inward along the wall to the middle"); flight("inner stair left", -IX, BZ + PW, 0, PW, L2, L3)
    cheeks("inner stair cheeks", L2, L3, L2 - .4, [at(IX, 0, BZ + PW, math.pi), at(-IX, 0, BZ + PW + .8, 0)], t=.8); A("upper landing parapet", box(2 * MID, .8, .9, [at(0, L3, BZ + PW + .4)]))
    A("upper landing wall", box(2 * MID, .8, L3 - L2 + .4, [at(0, L2 - .4, BZ + PW + .4)]))
    flight("temple stair", MID - 1.0, TZ + up, Q, 2 * MID - 2, L3, Y, "the last flight, straight over the terraces to the temple")
    cheeks("temple stair cheeks", L3, Y, L3 - .3, [at(MID, 0, TZ + up, Q), at(1.0 - MID, 0, TZ + up, Q)])
    W, L, D = 31.6, 66.7, 1.86; base, top = peripteral(S, W, L, 8, 17, D, 10.0, 2.55, .65, 3, .5, .55, Y, inset=1.15, pitch=13.6, cornOut=.5)
    zp = L / 2 - 1.15 + D * .56 + .14                                                # (before the gables' faces, on their cornice)
    for f, sg, first in ((FACE_PZ, 1, "Germania"), (-FACE_PZ, -1, "Arminius")):    # south: Germania, the German states to either side; north: the battle in the Teutoburg Forest
        for i, (x, k, pose) in enumerate(((0, 1.68, "aloft"), (2.3, 1.42, "stand"), (4.5, 1.14, "stand"), (6.8, 1.3, "kneeling"), (9.6, 1.05, "reclining"))):
            for s in ((1, -1) if x else (1,)): A(f"{first if not x else first + chr(39) + 's ' + ('right' if s > 0 else 'left')} {i}", statue((s * x, top + .02, sg * zp), kind="woman" if sg > 0 and i < 2 else "man", pose=pose, style="greek", stone="marble", scale=k, seed=40 + 9 * i + s + 3 * sg, face=f, **({"hold": {"R": "items/weapons/gladius"}} if not x and sg < 0 else {})))
    CW, CL, TH = 14.0, 48.5, 1.75; oz = 0.0; HI = 15.5; yb = base
    # the cella: the outer walls to the peristyle's ceiling, over it the hall goes on up under the roof
    A("cella sides", box(TH, CL + 2 * TH, 13.1, [at(s * (CW / 2 + TH / 2), yb, oz) for s in (-1, 1)])); A("cella back", box(CW, TH, 13.1, [at(0, yb, oz - CL / 2 - TH / 2)]))
    A("cella front", {"type": "wall", "width": CW, "height": 13.1, "thickness": TH, "openings": [op(CW / 2, 4.0, 0, 7.0, FLAT, glass=False)], "at": [wall_at(0, yb, oz + CL / 2 + TH / 2, 0, TH)]}, about="the door toward the Danube, its bronze leaves open"); A("door leaves", box(.12, 1.95, 6.9, [at(s * 2.1, yb, oz + CL / 2 - 1.0) for s in (-1, 1)]))
    A("pronaos columns", {"type": "colonnade", "order": "doric", "count": 6, "spacing": 3.05, "columnR": .82, "height": 9.4, "sides": 20, "entablature": {"h": 1.6, "depth": 1.4}, "at": [at(0, yb, s * (CL / 2 + TH + 1.6)) for s in (-1, 1)]})
    [A(f"peristyle ceiling {i + 1}", box(w, l, .3, [at(x, yb + 11.4, z) for x, z in p], flatRoof=True)) for i, (w, l, p) in enumerate((((W - CW) / 2 - TH - 1.0, L - 3.2, [(s * (CW / 2 + TH + ((W - CW) / 2 - TH - 1.0) / 2), 0) for s in (-1, 1)]), (CW + 2 * TH, (L - CL) / 2 - TH - 1.2, [(0, s * (CL / 2 + TH + ((L - CL) / 2 - TH - 1.2) / 2)) for s in (-1, 1)])))]
    rw, rl, rs = (W - 2.3 + D * 1.12 + 1.1) / 2, L / 2 - 1.3, math.tan(math.radians(13.6)); R_ = Mesh(); [R_.rings([[(0, top + rw * rs + e, z), (s * rw, top + e, z), (s * rw, top + e - .3, z), (0, top + rw * rs + e - .3, z)] for z in (-rl, rl)]) for s in (-1, 1) for e in (.16,)]
    A("roof", R_.part(), about="the roof, iron trusses under copper")
    # the hall
    A("hall floor", box(CW, CL, .06, [at(0, yb - .02, oz)], walked=True)); hy = yb + .04; bz = [oz - CL / 2 + CL * (k + .5) / 3 for k in range(3)]; pz = [oz + s * CL / 6 for s in (-1, 1)]
    A("hall dado", box(.12, CL, 1.1, [at(s * (CW / 2 - .06), hy, oz) for s in (-1, 1)])); A("hall piers", box(2.0, 2.6, 13.0, [at(s * (CW / 2 - 1.0), hy, z) for s in (-1, 1) for z in pz]), about="the piers between its three bays"); A("hall pier caps", box(2.3, 2.9, .5, [at(s * (CW / 2 - 1.0), hy + 12.5, z) for s in (-1, 1) for z in pz]))
    A("frieze", box(.35, CL, 1.05, [at(s * (CW / 2 - .15), hy + 7.6, oz) for s in (-1, 1)]), about="the frieze of the old Germans' history, all round"); A("frieze ends", box(CW, .35, 1.05, [at(0, hy + 7.6, oz - CL / 2 + .15)])); A("hall cornices", box(.7, CL, .35, [at(s * (CW / 2 - .3), hy + h, oz) for s in (-1, 1) for h in (8.65, 12.6)]))
    A("upper order", box(.5, .9, 3.6, [at(s * (CW / 2 - .2), hy + 9.0, z + d) for s in (-1, 1) for z in bz for d in (-5.2, 5.2)]))
    M = Mesh(); lz = lambda p, n=10, z0=0.0: M.rings([[(r * math.cos(2 * math.pi * k / n), y, z0 + r * .72 * math.sin(2 * math.pi * k / n)) for k in range(n)] for y, r in p])
    lz([(0, .4), (.5, .36), (1.4, .3), (1.9, .27), (2.25, .3), (2.6, .33), (2.8, .16), (2.9, .12), (3.0, .17), (3.2, .19), (3.38, .1), (3.4, .02)]); [M.rings([[(s * .28 + .08 * math.cos(q) + s * e, y, .08 * math.sin(q) + f) for q in (0, 1.6, 3.1, 4.7)] for y, e, f in ((2.68, 0, 0), (2.2, .1, .02), (1.75, .05, .12))]) for s in (-1, 1)]
    A("valkyries", M.part(at=[at(s * (CW / 2 - .72), hy + 9.0, z + d, -s * Q) for s in (-1, 1) for z in bz for d in (-2.6, 2.6)] + [at(x, hy + 9.0, oz - CL / 2 + .72, 0) for x in (-3.0, 3.0)]), about="THE VALKYRIES that carry the roof: fourteen, painted, in bearskins")
    B = Mesh()
    B.rings([[(r * c * math.cos(2 * math.pi * k / 10), y, z0 + r * math.sin(2 * math.pi * k / 10)) for k in range(10)] for y, r, c, z0 in ((0, .13, 1, 0), (.1, .1, 1, 0), (.13, .16, 1.35, 0), (.3, .15, 1.5, .0), (.36, .07, 1.1, .02), (.42, .07, 1, .03), (.47, .1, .85, .04), (.58, .115, .85, .04), (.68, .09, .85, .02), (.72, .02, 1, .02))])
    B.rings([[(-.13, y, -.17), (.13, y, -.17), (.13, y, d), (-.13, y, d)] for y, d in ((-.2, -.05), (-.02, .16), (0, .16))])
    bp = []
    for s in (-1, 1):
        for z in bz:
            for r, y in enumerate((1.9, 3.1)):
                for i in range(11): bp.append(at(s * (CW / 2 - .16), hy + y, z + (i - 5) * .95, -s * Q))
    A("busts", B.part(at=bp), about="THE BUSTS, 130 of them, kings, poets, scholars: whoever spoke German and was great, by a Bavarian king's choosing")
    A("victory plinths", box(1.0, 1.0, 1.0, [at(s * (CW / 2 - 2.2), hy, z) for s in (-1, 1) for z in bz])); 
    A("end ledge", box(CW, .7, .35, [at(0, hy + 8.65, oz - CL / 2 + .55)]))
    for i, (s, z) in enumerate((s, z) for s in (-1, 1) for z in bz): A(f"victory {i + 1}", statue((s * (CW / 2 - 2.2), r4(hy + 1.0), r4(z)), kind="woman", pose="victor", style="greek", stone="marble", wings="folded", scale=1.1, seed=11 + i, face=r4(-s * Q)), about="RAUCH'S VICTORIES, six, with their wreaths" if not i else None)
    A("king's plinth", box(2.2, 2.4, 1.1, [at(0, hy, oz - CL / 2 + 2.6)])); T = Mesh()
    T.rings([[(x * w, y, z) for x, z in ((-1, -.9), (1, -.9), (1, d), (-1, d))] for y, w, d in ((0, .85, .75), (.95, .8, .6), (1.0, .8, .55))]); T.rings([[(x * w, y, z) for x, z in ((-1, -.9), (1, -.9), (1, -.6), (-1, -.6))] for y, w in ((.9, .8), (2.3, .7), (2.5, .2))])
    T.rings([[(r * 1.15 * math.cos(2 * math.pi * k / 12), y, z0 + r * math.sin(2 * math.pi * k / 12)) for k in range(12)] for y, r, z0 in ((.95, .5, 0), (1.3, .42, -.1), (1.9, .4, -.2), (2.25, .3, -.2), (2.36, .12, -.18), (2.5, .15, -.16), (2.7, .17, -.15), (2.88, .06, -.17))]); [T.rings([[(s * .3 + .2 * math.cos(q), y, z + .18 * math.sin(q)) for q in (0, 1.05, 2.1, 3.14, 4.2, 5.2)] for y, z in ((.0, .85), (.7, .75), (1.1, .5))]) for s in (-1, 1)]
    A("king", T.part(at=[at(0, hy + 1.1, oz - CL / 2 + 2.6)]), about="KING LUDWIG I, who had it built, seated as Zeus")
    ch = hy + HI - .6
    A("hall ceiling", box(CW - .02, CL, .25, [at(0, ch, oz)]), about="THE CEILING, blue and gold on iron trusses, a skylight in every bay"); bm = [[-CW / 2, ch - .15, z, CW / 2, ch - .15, z] for z in lines(oz - CL / 2 + .3, oz + CL / 2 - .3, 2.7)] + [[x, ch - .15, oz - CL / 2, x, ch - .15, oz + CL / 2] for x in (-5.4, -2.7, 0, 2.7, 5.4)]
    A("ceiling ribs", rails(bm, .14)); A("skylights", box(5.2, 7.8, .06, [at(0, ch - .06, z) for z in bz])); A("hall attic", box(TH, CL + 2 * TH, 2.6, [at(s * (CW / 2 + TH / 2), yb + 13.1, oz) for s in (-1, 1)])); A("hall attic ends", box(CW, TH, 2.6, [at(0, yb + 13.1, s * (CL / 2 + TH / 2)) for s in (-1, 1)]))
    ross = [at(x, ch - .2, z) for z in lines(oz - CL / 2 + 1.65, oz + CL / 2 - 1.65, 2.7) for x in (-4.05, 4.05, -6.2, 6.2)]; A("ceiling stars", {"type": "column", "radius": .42, "height": .18, "sides": 8, "at": ross})
    WALLS = ["platform back", "platform left", "platform right", "lower landing", "upper landing"] + [f"terrace {k}" for k in (4, 3, 2, 1)]; S.D.first(["hill", "forecourt"] + WALLS)
    lime = {"pattern": "stone/ashlar", "palette": ["#d9d5c8", "#cbc6b8", "#e6e2d7", "#aba698"], "scale": 1.5}
    S.write("WALHALLA over the Danube near Regensburg (Leo von Klenze for King Ludwig I, 1830-42): the Parthenon's outside, a hall of fame within. +z the river. MEASURED (Wikipedia): the temple 66.7 by 31.6 m, 20 high, with its terraces 125 long and 55 high; the hall 48.5 by 14 m, 15.5 high. "
            "FROM PHOTOGRAPHS: the way up -- one broad flight, a pair outward to the great platform, a pair back inward, one straight flight over the terraces. ESTIMATED: their heights and widths (steps of 16 cm, not the 358 counted), the hall's divisions, the ceiling's drawing. The pediments' figures are nine carved statues each (Germania between the states; Arminius and the Romans), not the fifteen. NOT BUILT: the tablets of names, the frieze's reliefs.",
            [{"parts": ["hill"], "pattern": "materials/grass", "palette": "andes-slope"}, {"parts": ["valkyries"], "color": "#d9c7a0", "accent": "#b99b4e", "pat": "plaster"}, {"parts": ["busts", "king"], "color": "#efece4", "accent": "#dcd8cd", "pat": "marble"}, {"parts": ["ceiling ribs", "ceiling stars", "hall pier caps", "hall cornices", "end ledge"], "pattern": "materials/metal", "palette": "gold"}, {"parts": ["hall ceiling"], "color": "#2d5f94", "accent": "#234d7b", "pat": "plaster"},
             {"parts": ["skylights"], "color": "#e8f0f2", "accent": "#d2dfe4", "pat": "plaster"}, {"parts": ["hall floor"], "pattern": "floors/checker diagonal", "palette": ["#e5dfd2", "#5d5852", "#d2cbbc", "#3f3b37"]}, {"parts": ["hall piers", "cella sides", "cella back", "cella front", "hall attic", "hall attic ends"], "within": [-7.02, -24.3, 7.02, 24.3], "pattern": "stone/marble", "palette": ["#a5564a", "#8c463c", "#bd7364", "#d9b5a4"], "_about": "the red marble of Adnet"},
             {"parts": ["hall dado", "victory plinths", "king's plinth", "upper order"], "pattern": "stone/marble", "palette": ["#c9b48c", "#b8a279", "#dccba8", "#927d57"]}, {"parts": ["frieze", "frieze ends"], "pattern": "stone/marble", "palette": "statuary-white"}, {"parts": ["roof"], "pattern": "roofs/sheet metal", "palette": ["#7f9a86", "#6d8875", "#93ac99", "#58705f"]}, {"parts": ["door leaves"], "pattern": "materials/metal", "palette": "bronze"},
             {"parts": WALLS + ["great stair cheeks", "outer stair cheeks", "inner stair cheeks", "temple stair cheeks", "upper landing wall"], "surface": "wall", "pattern": "stone/inca polygonal", "palette": ["#c9c4b5", "#b9b3a3", "#d6d1c3", "#8f8a7b"], "scale": 1.6}, {"parts": WALLS + ["forecourt"], "surface": "floor", "pattern": "floors/flagstones", "palette": ["#cfcabb", "#c0baaa", "#dcd8cb", "#a29c8d"]}, {"parts": ["hall of expectation door"], "pattern": "materials/metal", "palette": "bronze"}, {"parts": ["peristyle shafts", "pronaos columns shafts"], "count": 20, "pattern": "stone/fluted", "palette": ["#d9d5c8", "#cbc6b8", "#e6e2d7", "#aba698"]}, lime],
            {"color": "#d9d5c8", "accent": "#b3ae9f", "pat": "ashlar"}, era="1842", region="Germany", facts={"length": {"value": 66.7, "src": "Wikipedia"}, "width": {"value": 31.6, "src": "Wikipedia"}, "height": {"value": 55, "src": "Wikipedia"}})


# ---- MAZAR-E-QUAID ----------------------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia): a footprint of 75 by 75 m, 43 m high, on a platform 4 m high; white marble, curved arches with copper grilles, a chandelier given by the People's Republic of China. WELL KNOWN: battered walls like the
# Samanid mausoleum's at Bukhara, fifteen pools in steps before it, the real grave under the marble cenotaph. ESTIMATED: the body (27 m wide at its foot, 23.6 at its head, 22 high), the arches, the dome's curve, the four-tiered
# chandelier. NOT BUILT: the park, the chamber below with its other graves. THE FRAME: the great stair +z.
def mazar():
    S = Site("mazar-e-quaid", "Mazar-e-Quaid"); A = S.D.add; G, P = .1, 4.0; W0, W1, H = 13.5, 11.8, 22.0; T = 2.1; AW, AS, AP = 3.9, 8.0, 15.2; Y = G + P
    S.D.slabs("ground", [(-55, 37.4, 55, 100), (-55, -50, 55, -37.4), (-55, -37.4, -37.4, 37.4), (37.4, -37.4, 55, 37.4)], y=0, h=G, walked=True); A("platform", box(75, 75, P, [at(0, G, 0)], walked=True), about="THE PLATFORM, 75 m square, 4 m high"); A("platform cornice", box(75.5, 75.5, .35, [at(0, Y - .45, 0)])); n = 24
    A("great stair", {"type": "flight", "width": 15.0, "run": .34, "rise": r4(P / n), "base": G, "top": r4(Y), "landing": 0, "soffit": 0, "at": [at(7.5, 0, 37.5 + n * .34, Q)]}, about="the stair up from the pools"); A("stair walls", box(1.0, n * .34 + .1, 1.6, [at(s * 8.1, G, 37.5 + n * .17) for s in (-1, 1)]))
    k = 16; pts = [(-AW, 0.0), (-AW, AS)]                                                                    # the arch: a pointed Moorish one, a little drawn in at its foot
    for i in range(1, k + 1): t = i / k; pts.append((-AW * (1 - t ** 1.9), AS + (AP - AS) * (1 - (1 - t) ** 1.55) ** .92))
    arch = pts + [(-x, y) for x, y in pts[-2::-1]]
    def half(y): return W0 + (W1 - W0) * y / H
    W = Skin(); IN = W1 - T; IH = 17.5
    of = lambda x, y: (x, y, half(y)); inn = lambda x, y: (x, y, IN)
    def face(f, wd, top, flip):
        P4 = lambda *p: W.poly(*(p[::-1] if flip else p)); ys = [0, AS] + [arch[i][1] for i in range(2, k + 2)]
        for a, b in zip(arch, arch[1:]):
            if b[0] > a[0] + 1e-6: P4(f(a[0], a[1]), f(b[0], b[1]), f(b[0], top), f(a[0], top))
        for s in (-1, 1): q = [f(s * AW, 0), f(s * wd(0), 0), f(s * wd(top), top), f(s * AW, top)]; P4(*(q if s > 0 else q[::-1]))
    face(of, half, H, False); face(inn, lambda y: IN, IH, True)
    for a, b in zip(arch, arch[1:]): W.poly(of(*a), inn(*a), inn(*b), of(*b))
    four = [at(0, Y, 0, i * Q) for i in range(4)]
    A("walls", W.part(at=four), about="THE TOMB: four leaning walls of white marble, a tall arch open in each"); band = Skin()
    def ringp(f, e0, e1): return [(a, b) for a, b in zip([(x * (1 + e0 / AW), y + (e0 if y > AS else 0)) for x, y in arch], [(x * (1 + e1 / AW), y + (e1 if y > AS else 0)) for x, y in arch])]
    pr = ringp(0, .25, .95); off = lambda p, d: (p[0], p[1], half(p[1]) + d)
    for (a, b), (c, d) in zip(pr, pr[1:]): band.poly(off(a, .1), off(c, .1), off(d, .1), off(b, .1)); band.poly(off(b, .1), off(d, .1), off(d, -.05), off(b, -.05)); band.poly(off(c, .1), off(a, .1), off(a, -.05), off(c, -.05))
    A("arch bands", band.part(at=four)); g = []
    for i in range(1, 16):
        x = -AW + 2 * AW * i / 16; top = next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(arch, arch[1:]) if a[0] <= x <= b[0] and b[0] > a[0]); lo = 3.4 if abs(x) < 1.6 else 0; g.append([x, lo, IN + .5, x, top, IN + .5])
    for y in [3.4 + .82 * j for j in range(15)]:
        w = AW if y <= AS else abs(next((a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(arch[: k + 2], arch[1: k + 2]) if a[1] <= y <= b[1] and b[1] > a[1]), 0));
        if w > .3: g.append([-w, y, IN + .5, w, y, IN + .5])
    A("copper grilles", {**rails(g, .045), "at": four}, about="the copper grilles, a door in each")
    # the head, the inside's corners drawn in to the dome
    A("parapet", box(2 * W1 + .3, .9, .7, [at((W1 - .4) * math.sin(a), Y + H, (W1 - .4) * math.cos(a), a) for a in (0, Q, 2 * Q, 3 * Q)])); R = 10.4; n = 72; C = Skin(); sq = lambda a, h: h / max(abs(math.sin(a)), abs(math.cos(a)))
    As = [2 * math.pi * i / n for i in range(n + 1)]; u = lambda a, r, y: (r * math.sin(a), y, r * math.cos(a))
    for a, b in zip(As, As[1:]):
        prev = None
        for j in range(9):
            t = j / 8; rr = lambda q: sq(q, IN) * (1 - t) + (R - .7) * t; yy = IH + (H - IH + .3) * t
            if prev: C.poly(u(b, prev[1], prev[2]), u(a, prev[0], prev[2]), u(a, rr(a), yy), u(b, rr(b), yy))
            prev = (rr(a), rr(b), yy)
        C.poly(u(a, sq(a, W1 - .3), H), u(b, sq(b, W1 - .3), H), u(b, R - .75, H), u(a, R - .75, H))
    A("squinches", C.part(at=[at(0, Y, 0)])); A("drum", {"type": "ring", "rInner": R - .75, "rOuter": R + .35, "height": 1.3, "y": r4(Y + H), "solid": True, "count": 32, "at": list(range(32))}, about="the drum")
    prof = [(R * math.cos(t) ** .82 * (1.0 + .05 * math.sin(2 * t)), 15.4 * math.sin(t) ** .96) for t in [Q * i / 14 for i in range(15)]]; Dm = Skin()
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for a, b in zip(As, As[1:]):
            Dm.poly(u(a, r0, y0), u(b, r0, y0), u(b, max(.02, r1), y1), u(a, max(.02, r1), y1)); i0, i1 = max(.02, r0 - .6), max(.02, r1 - .6); Dm.poly(u(b, i0, y0 * .965), u(a, i0, y0 * .965), u(a, i1, y1 * .965), u(b, i1, y1 * .965))
    A("dome", Dm.part(at=[at(0, Y + H + 1.3, 0)]), about="THE DOME, white marble over concrete"); A("finial", {"type": "column", "radius": .16, "height": 1.6, "sides": 8, "taper": .3, "at": [at(0, Y + H + 16.6, 0)]})
    # inside
    A("chamber floor", {"type": "prism", "plan": {"sides": 8, "radius": 8.4}, "height": .06, "at": [at(0, Y, 0, math.pi / 8)], "walked": True, "railing": False}); A("cenotaph steps", {"type": "crepidoma", "width": 3.4, "length": 5.0, "steps": 2, "stepH": .2, "stepOut": .35, "at": [at(0, Y + .05, 0)]}); A("cenotaph", {"type": "roof", "form": "hip", "width": 1.1, "length": 2.6, "pitch": 25, "overhang": 0, "at": [at(0, Y + 1.45, 0)]}); A("cenotaph chest", box(1.2, 2.7, 1.0, [at(0, Y + .45, 0)]), about="THE CENOTAPH of Muhammad Ali Jinnah; he lies in the ground under it")
    rl = []; oc = [(4.3 * math.sin(math.pi / 8 + i * math.pi / 4), 4.3 * math.cos(math.pi / 8 + i * math.pi / 4)) for i in range(9)]
    for a, b in zip(oc, oc[1:]): rl += [[a[0], Y + h, a[1], b[0], Y + h, b[1]] for h in (.25, .75, 1.05)] + [[a[0] + (b[0] - a[0]) * i / 9, Y, a[1] + (b[1] - a[1]) * i / 9, a[0] + (b[0] - a[0]) * i / 9, Y + 1.05, a[1] + (b[1] - a[1]) * i / 9] for i in range(9)]
    A("silver railing", rails(rl, .028), about="the silver railing"); cy = Y + 14.5; A("chandelier rod", box(.09, .09, Y + H + 16.3 - cy - 4.5, [at(0, cy + 4.5, 0)])); ch = Mesh()
    for r, y in ((2.9, 0), (2.2, 1.4), (1.5, 2.7), (.8, 3.8)): ch.rings([[(q * math.cos(2 * math.pi * i / 20), yy, q * math.sin(2 * math.pi * i / 20)) for i in range(20)] for yy, q in ((y, r * .7), (y + .25, r), (y + .75, r * .92), (y + .8, r * .3))])
    A("chandelier", ch.part(at=[at(0, cy, 0)]), about="THE CHANDELIER, 81 lamps in four tiers, a gift of China")
    for i in range(5): A(f"pool {i + 1}", box(7.0, 7.6, .3, [at(x, G, 54 + 9.4 * i) for x in (-9, 0, 9)]), about="the fifteen pools before it, in steps" if not i else None); A(f"pool water {i + 1}", box(6.3, 6.9, .04, [at(x, G + .29, 54 + 9.4 * i) for x in (-9, 0, 9)]))
    S.D.build.remove("chandelier"); S.D.build.append("chandelier"); gr = [k for k in S.D.parts if k.startswith("ground")]; S.D.first(gr + ["platform"]); mar = {"pattern": "stone/marble", "palette": ["#eeece6", "#e2dfd7", "#f7f5f0", "#c9c5bb"], "scale": 1.6}
    S.write("MAZAR-E-QUAID, Karachi (Yahya Merchant, 1960-70), the tomb of Muhammad Ali Jinnah, Pakistan's founder. MEASURED (Wikipedia): 75 by 75 m, 43 m high on a platform of 4 m. ESTIMATED: the body's sizes, the arches, the dome's curve, the chandelier. NOT BUILT: the park, the lower chamber with its other graves. +z the great stair and the pools.",
            [{"parts": ["copper grilles"], "pattern": "materials/metal", "palette": ["#b87843", "#9a6236", "#d1935c", "#6f4626"]}, {"parts": ["silver railing", "chandelier rod", "finial"], "pattern": "materials/metal", "palette": "silver"}, {"parts": ["chandelier"], "color": "#fbf1cf", "accent": "#e6cf8a", "pat": "plaster"}, {"parts": [f"pool water {i + 1}" for i in range(5)], "color": "#4f93a8", "accent": "#437f93", "pat": "plaster"},
             {"parts": gr, "pattern": "floors/flagstones", "palette": "sandstone"}, {"parts": ["platform"], "surface": "floor", "pattern": "floors/flagstones", "palette": ["#dedad0", "#d2cdc2", "#e8e5dc", "#b3aea2"]}, {"parts": ["chamber floor"], "pattern": "floors/octagon and dot", "palette": ["#ece9e1", "#6f7f86", "#dcd8ce", "#b8a77e"]}, {"parts": ["arch bands", "great stair"], "pattern": "stone/marble", "palette": ["#dcd6c8", "#cfc8b8", "#e7e2d6", "#b0a894"]}, mar],
            {"color": "#eeece6", "accent": "#cfcbc1", "pat": "marble"}, era="1970", region="Pakistan", facts={"width": {"value": 75, "src": "Wikipedia"}, "height": {"value": 43, "src": "Wikipedia"}})


# ---- NITEROI --------------------------------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia): 16 m high, the cupola 50 m across, three floors, the pool of 817 square metres round the round foot. WELL KNOWN: a red-edged ramp in two bends up to the door, a band of leaning windows all round, the main
# hall a hexagon inside a ring walk. ESTIMATED: the saucer's curve, the floors' heights, the ramp's line. NOT BUILT: the rooms under the ground, the cliff.
def niteroi():
    S = Site("niteroi-museum", "Niterói Contemporary Art Museum"); A = S.D.add; G = .1; n = 60; F1, F2 = 5.6, 10.0
    A("ground", box(104, 92, G, [at(8, 0, 6)], walked=True), about="the forecourt on the headland"); A("pool rim", {"type": "ring", "rInner": 15.7, "rOuter": 16.3, "height": .35, "y": G, "solid": True, "count": 40, "at": list(range(40))}); A("pool", {"type": "column", "radius": 15.8, "height": .22, "sides": 60, "at": [at(0, G, 0)]}, about="THE POOL, 817 square metres, that the saucer stands in like a flower")
    As = [2 * math.pi * i / n for i in range(n + 1)]; u = lambda a, r, y: (r * math.sin(a), G + y, r * math.cos(a)); DA = math.pi / 2; dw = 2 * math.pi / n * 1.01
    near = lambda a, b, c, w: abs(((a + b) / 2 - c + math.pi) % (2 * math.pi) - math.pi) < w
    def lathe(P, inner=False, cut=lambda a, b, y0, y1: False):
        K = Skin()
        for (r0, y0), (r1, y1) in zip(P, P[1:]):
            for a, b in zip(As, As[1:]):
                if cut(a, b, y0, y1): continue
                q = (u(a, r0, y0), u(b, r0, y0), u(b, r1, y1), u(a, r1, y1)); q = [p for i, p in enumerate(q) if math.dist(p, q[i - 1]) > .001]
                if len(q) > 2: K.poly(*(q[::-1] if inner else q))
        return K.part()
    door = lambda a, b, y0, y1: near(a, b, DA, dw) and y0 >= F2 - .3 and y1 <= F2 + 3.0
    lower = [(4.6, 0), (4.5, 1.6), (4.8, 3.0), (6.4, 4.4), (10.0, 5.9), (15.0, 7.6), (19.6, 9.3), (20.6, 9.8)]; mid = [(20.6, 9.8), (21.3, 10.3)]; win = [(21.3, 10.3), (23.9, 12.9)]; up = [(23.9, 12.9), (25.0, 14.2), (24.9, 14.9), (24.0, 15.4), (18, 15.75), (9, 15.95), (.02, 16.0)]
    A("saucer", lathe(lower, cut=door), about="THE SAUCER, 50 m across, on a single stem"); A("saucer lip", lathe(mid, cut=lambda a, b, y0, y1: near(a, b, DA, dw))); A("window band", lathe(win, cut=lambda a, b, y0, y1: near(a, b, DA, dw)), about="THE WINDOWS, leaning out all round over the bay of Guanabara"); A("cupola", lathe(up))
    rb = [[*u(a, 21.3, 10.3), *u(a, 23.9, 12.9)] for i, a in enumerate(As[:-1]) if i % 2 == 0 and not near(a, a, DA, dw * 1.6)]; A("window bars", rails(rb, .07)); A("inner lining", lathe([(23.7, 12.9), (23.0, 14.3)], inner=True)); A("ceiling", {"type": "column", "radius": 23.4, "height": .15, "sides": n, "at": [at(0, G + 14.2, 0)]})
    A("gallery floor", {"type": "prism", "plan": {"sides": 48, "radius": 20.9}, "height": .3, "walked": True, "railing": False, "at": [at(0, G + F2 - .3, 0)]}, about="the main floor"); A("stem", {"type": "column", "radius": 4.2, "height": F2 - .3, "sides": 24, "at": [at(0, G, 0)]})
    h = 14.2 - F2; A("hall", {"type": "enclosure", "plan": {"sides": 6, "radius": 13.0}, "thickness": .3, "height": r4(h), "interior": True, "openings": [], "faces": {str(k): [{"at": 0, "width": 2.6, "sill": 0, "springing": 2.7, "head": FLAT, "glass": False}] for k in (0, 1, 3, 5)}, "at": [at(0, G + F2, 0)]}, about="THE HALL, six-sided, for the pictures; round it one walks along the windows")
    # the door's reveal and the ramp
    y = G + F2; xd = 20.4; A("door cheeks", box(3.4, .3, 3.0, [at(xd + 1.6, y, s * 1.35) for s in (-1, 1)], cantilever=4)); A("door head", box(3.4, 3.0, .3, [at(xd + 1.6, y + 3.0, 0)], cantilever=4)); path = [(xd - .1, 0.0, F2), (xd + 3.6, 0.0, F2)]; L = 0; R0 = 8.6; cx, cz = xd + 3.6, R0
    turn = [];  m = 22
    for i in range(1, m + 1): t = math.pi * 1.0 * i / m; turn.append((cx + R0 * math.sin(t), cz - R0 * math.cos(t)))
    ex, ez = turn[-1]; R1 = 9.4
    turn += [(ex - 2.0 * i, ez) for i in range(1, 3)]; ex, ez = turn[-1]
    for i in range(1, m + 1): t = math.pi * i / m; turn.append((ex - R1 * math.sin(t), ez + R1 - R1 * math.cos(t)))
    ex, ez = turn[-1]; turn += [(ex + 2.5 * i, ez) for i in range(1, 13)]
    pts = [path[-1][:2]] + turn; tot = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])); s = 0
    for a, b in zip(pts, pts[1:]): s += math.dist(a, b); path.append((*b, F2 * (1 - s / tot)))
    RF, RS, bars = Skin(), Skin(), []; w = 1.35; nm = []
    for i, (x, z, yy) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; d = math.hypot(b[0] - a[0], b[1] - a[1]); nm.append((-(b[1] - a[1]) / d, (b[0] - a[0]) / d))
    E = lambda i, sd, dy=0.0, e=0.0: (path[i][0] + sd * (w + e) * nm[i][0], G + path[i][2] + dy, path[i][1] + sd * (w + e) * nm[i][1])
    for i in range(len(path) - 1):
        j = i + 1; RF.poly(E(i, -1), E(i, 1), E(j, 1), E(j, -1)); RS.poly(E(j, -1, -.4), E(j, 1, -.4), E(i, 1, -.4), E(i, -1, -.4))
        for sd in (-1, 1):
            o, q = (lambda *p: RS.poly(*(p if sd > 0 else p[::-1]))), .14
            o(E(i, sd, -.4, q), E(j, sd, -.4, q), E(j, sd, .85, q), E(i, sd, .85, q)); o(E(i, sd, .85, q), E(j, sd, .85, q), E(j, sd, .85), E(i, sd, .85)); o(E(j, sd, 0), E(i, sd, 0), E(i, sd, .85), E(j, sd, .85))
            o(E(i, sd, -.4), E(j, sd, -.4), E(j, sd, -.4, q), E(i, sd, -.4, q))
    A("ramp floor", RF.part(walked=True), about="THE RAMP, red, in two bends up to the door"); A("ramp walls", RS.part())
    leg = [i for i in range(4, len(path) - 14, 7)]; A("ramp legs", {"type": "mesh", **{k: v for k, v in rails([[path[i][0], G - .1, path[i][1], path[i][0], G + path[i][2] - .3, path[i][1]] for i in leg], .28).items() if k != "type"}})
    # pictures and benches
    pc = []
    for k in (2, 4):
        a = (k + 1) * math.pi / 3; ap = 13.0 * math.cos(math.pi / 6) - .4
        for d in (-3.4, 0, 3.4): pc.append(at(ap * math.sin(a) + d * math.cos(a), y + 1.1, ap * math.cos(a) - d * math.sin(a), a))
    for i in range(3): A(f"pictures {i + 1}", box(2.4 - .4 * i, .1, 1.6 + .2 * i, pc[i::3]), about="Brazilian pictures of the Sattamini collection" if not i else None)
    A("benches", box(2.6, .7, .45, [at(0, y, 0), at(0, y, 4.5), at(0, y, -4.5)]))
    S.D.first(["ground", "stem", "gallery floor"]); white = {"color": "#eeeeea", "accent": "#e0e0da", "pat": "plaster"}
    S.write("THE NITEROI CONTEMPORARY ART MUSEUM (Oscar Niemeyer, 1991-96) across the bay from Rio de Janeiro. MEASURED (Wikipedia): 16 m high, the cupola 50 m across, the pool 817 square metres. ESTIMATED: the saucer's curve, the floor at 10 m, the ramp's line. NOT BUILT: the rooms under the ground, the cliff.",
            [{"parts": ["window band"], "color": "#4b6c7a", "accent": "#3c5b69", "pat": "plaster", "opacity": .42}, {"parts": ["pool"], "color": "#4d8fa3", "accent": "#417c90", "pat": "plaster"}, {"parts": ["ramp floor"], "color": "#b23a2e", "accent": "#9a3026", "pat": "plaster"}, {"parts": ["gallery floor"], "surface": "floor", "color": "#6b7f74", "accent": "#5e7167", "pat": "plaster"}, {"parts": ["ground"], "pattern": "floors/flagstones", "palette": ["#c9c5bb", "#bab6ac", "#d6d2c8", "#96928a"]},
             {"parts": ["pictures 1"], "color": "#c8452f", "accent": "#e8b23a", "pat": "plaster"}, {"parts": ["pictures 2"], "color": "#2f5f9a", "accent": "#e9e4d6", "pat": "plaster"}, {"parts": ["pictures 3"], "color": "#e0a92e", "accent": "#2d2d2d", "pat": "plaster"}, {"parts": ["benches"], "pattern": "timber/wood", "palette": "walnut"}, white],
            {"color": "#eeeeea", "accent": "#d6d6d0", "pat": "plaster"}, era="1996", region="Brazil", facts={"height": {"value": 16, "src": "Wikipedia"}, "width": {"value": 50, "src": "Wikipedia"}})


ALL = {"walhalla": walhalla, "mazar-e-quaid": mazar, "niteroi-museum": niteroi}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
