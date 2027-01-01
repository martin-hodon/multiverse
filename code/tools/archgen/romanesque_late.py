"""romanesque_late.py -- WHERE ROMANESQUE TURNS GOTHIC (2026-12-26): Bamberg, Naumburg, Durham, on romanesque.Church.
In Bamberg +z is the EAST (its transept stands at the west); in Naumburg and Durham +z is the west.
    python3 code/tools/archgen/romanesque_late.py [bamberg-cathedral naumburg-cathedral durham-cathedral]"""
import math, sys
from kit import at, r4
from meshkit import Mesh
from monument import box
from romanesque import Church, finish, arch, rose, SEMI, ROM1, ROM3, BASE
import close
from close import cloister
from early_mosques import row, room, o
from interiors import comp as thing, GILT
PI = math.pi; Q = PI / 2; PT = {"profile": "pointed", "spread": .8}


def figure(h=2.2, arms=True, m=None, x=0, z=0, y=0):
    """a standing figure in a long robe and cloak, h tall, facing +z"""
    m = m or Mesh(); k = h / 2.2; m.rings([[(x + a * k * math.cos(2 * PI * i / 10), y + v * k, z + b * k * math.sin(2 * PI * i / 10)) for i in range(10)] for v, a, b in ((0, .36, .27), (.5, .3, .22), (1.15, .25, .17), (1.55, .31, .18), (1.78, .24, .14), (1.84, .09, .08), (1.88, .08, .08), (1.95, .13, .13), (2.08, .13, .14), (2.2, .05, .05))])
    if arms: [m.rings([[(x + q * u * k + e * .05 * k, y + v * k, z + (w + f * .05) * k) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for u, v, w in ((.31, 1.66, 0), (.36, 1.25, .08), (.08, 1.2, .24))]) for q in (-1, 1)]
    return m
def choir_bay(s, nm, z0, L, out, side, about=None):
    """a vaulted bay open to both ends, from z0 outwards (out -1 or 1)"""
    z = z0 + out * L / 2; s.add(nm, {"type": "enclosure", "plan": {"rect": [r4(s.SQ), r4(L)]}, "thickness": s.PT, "height": s.TOP, "openings": [], "interior": True, "at": [at(0, 0, z)], "faces": {"0": [s.big], "2": [s.big], "1": side, "3": side}}, about)
    s.vault(f"{nm} vault", 0, z, s.NW, L - 2 * s.PT); s.add(f"{nm} roof", {"type": "roof", "form": "gable", "width": r4(s.SQ + .6), "length": r4(L), "pitch": s.PITCH, "at": [at(0, s.ROOF, z)]}); return z0 + out * L
def tower_feet(s, D, H, door=None, win=True, W=None):
    """the two square rooms at the end of the aisles that carry towers, a floor on them (W wide: as wide as the tower on them, whose walls go down to the ground)"""
    W = W or s.AWT; a, z = s.HB + W / 2, s.NL / 2 + D / 2; way = s.HB + s.AW / 2 - a
    for q, nm in ((1, "right"), (-1, "left")): s.add(f"{nm} tower foot", {"type": "enclosure", "plan": {"rect": [r4(W), D]}, "thickness": 1.3, "height": H, "interior": True, "at": [at(q * a, 0, z)], "openings": [], "faces": {"0": [door] if door else [arch(1.0, 6.4, 0, 4.0, surround=ROM1)] if win else [], "2": [arch(min(2.6, s.AW * .6), 4.6, -q * way)], ("1" if q > 0 else "3"): [arch(.9, 6.4, 0, 4.0, surround=ROM1)]}})
    s.add("tower floors", {"type": "box", "width": r4(W), "length": D, "height": .5, "flatRoof": True, "at": [at(q * a, H, z) for q in (-1, 1)]}); return a, z


# ================================================================ BAMBERG
def bamberg():
    s = Church("bamberg-cathedral", "Bamberg Cathedral", BAYS=6, BAY=6.1, VB=2, NW=11.2, PT=1.6, AW=5.8, AT=1.25, OPEN=3.7, SPRING=6.4, ARC=13.4, CLEAR=18.6, TOP=24.6, GAL=0, PITCH=42, SHED=16, LA=.7, SH=.42, WIN=(1.6, 3.6), CWIN=(1.7, 1.8, 4.6)); A = s.add
    s.nave(ribs=True, about="THE NAVE, begun 1215 after the fire: pointed ribs over plain Romanesque walls"); s.crossing(); s.crossing_roof(); hi = {"pattern": "2", "width": 1.5, "gap": 3.0, "pier": 1.6, "sill": 3.0, "springing": 7.4, "head": SEMI, "surround": ROM1}
    s.arms(8.4, hi, [[arch(2.4, 4.2, surround=ROM3)]] * 2, 11.6); z = choir_bay(s, "west choir", s.EZ - s.HB, 14.0, -1, [{"h": 12.0, "openings": []}, {"openings": [arch(1.7, 7.4, 0, 2.6, surround=ROM1)], "lombard": s.LOM}], "THE WEST CHOIR of Saint Peter, already Gothic, where Pope Clement II lies: the only pope buried in Germany"); s.AZ = z
    s.polygon("west choir's end", z, PI, s.TOP, (2.4, 5.4, 16.4), "five sides with tall pointed windows", spr=True)
    w = 7.4; s.spired("west towers", [(q * (s.HB + w / 2), s.EZ - s.HB - w / 2) for q in (-1, 1)], w, 0, 74.0, 7, 15.0, 3, "the WEST TOWERS, 74 m, after Laon's: open turrets at the corners of their upper storeys", door=arch(1.0, 2.4)); y1 = 59.0
    t = Mesh()
    for y0 in (33.7, 42.1, 50.5):
        for p in (-1, 1):
            for q in (-1, 1):
                X, Z = p * (w / 2 + .1), q * (w / 2 + .1); t.lathe([(1.15, y0 - 1.0), (1.35, y0 - .4), (1.35, y0)], 8, X, Z); [t.lathe([(.13, y0), (.1, y0 + .2), (.1, y0 + 6.2), (.18, y0 + 6.6)], 6, X + 1.05 * math.cos(PI / 4 * (i + .5)), Z + 1.05 * math.sin(PI / 4 * (i + .5))) for i in range(8)]; t.lathe([(1.35, y0 + 6.6), (1.35, y0 + 7.0), (1.0, y0 + 7.1)], 8, X, Z)
                if y0 > 50: t.lathe([(1.4, y0 + 7.0), (.0, y0 + 13.5)], 8, X, Z)
    A("tower turrets", t.part(at=[at(q * (s.HB + w / 2), 0, s.EZ - s.HB - w / 2) for q in (-1, 1)], standsOn=["west towers"]), "the open turrets, column over column")
    # the east choir: a bay between two towers, the round apse with its dwarf gallery, the two east portals at the towers' feet
    D = 14.0; ze = choir_bay(s, "east choir", s.NL / 2, D, 1, [], "THE EAST CHOIR of Saint George, raised over its crypt"); a, tz = tower_feet(s, D, 17.0, arch(2.6, 4.4, surround=ROM3))
    s.spired("east towers", [(q * a, ze - 3.8) for q in (-1, 1)], 7.0, 17.5, 76.0, 5, 15.0, 0, "the EAST TOWERS, 76 m", on=["tower floors"]); A("feet's roofs", {"type": "roof", "form": "shed", "width": r4(s.AWT), "length": 6.4, "pitch": 16, "at": [at(-a, 17.5, s.NL / 2 + 3.2, 0), at(a, 17.5, s.NL / 2 + 3.2, PI)], "standsOn": ["tower floors"]})
    s.polygon("east apse", ze, 0, s.TOP - 2.6, (1.7, 6.0, 12.4), "the EAST APSE, its windows in rich round frames", 5.6); g = {"type": "ring", "count": 30, "at": [23, 24, 25, 26, 27, 28, 29, 0, 1, 2, 3, 4, 5, 6, 7], "rOuter": r4(s.HB / math.cos(PI / 10) + .75), "rInner": r4(s.HB / math.cos(PI / 10) + .3), "place": [at(0, 0, ze)]}
    b = Mesh(); b.box(0, ze, .1, .1, 0, .1); R0 = s.HB / math.cos(PI / 10); cs = Mesh()
    for i in range(16): t_ = -Q + PI * i / 15; cs.lathe([(.16, 17.4), (.11, 17.6), (.11, 19.6), (.2, 20.0)], 6, (R0 + .5) * math.sin(t_), ze + (R0 + .5) * math.cos(t_))
    for y0, y1_ in ((17.0, 17.4), (20.0, 20.5)): cs.rings([[(r * math.sin(-Q + PI * i / 30), y, ze + r * math.cos(-Q + PI * i / 30)) for r, y in ((R0 - .5, y0), (R0 + .85, y0), (R0 + .85, y1_), (R0 - .5, y1_))] for i in range(31)])
    A("dwarf gallery", cs.part(), "the dwarf gallery round the apse")
    cloister(A, -(s.BW / 2 + 1 + 14), 1.6, 28.0, 28.0, walk=3.8, h=4.6, door=[(1, 0)], about="THE CLOISTER, south of the nave, the diocese's museum today")
    # inside: both choirs raised on steps, the Rider, the imperial tomb
    s.inside(steps=6, z_pews=-2.0)
    for k in range(6): A("east sanctuary" if k == 0 else f"east step {k + 1}", {"type": "box", "width": r4(s.NW - .7), "length": r4(D + 1.6 - .42 * k), "height": .16, "walked": True, "at": [at(0, .16 * k, s.NL / 2 - 2.0 + .42 * k + (D + 1.6 - .42 * k) / 2)]})
    al = Mesh(); al.box(0, ze - 3.2, 2.8, 1.2, .96, 2.0); A("east altar", al.part()); tm = Mesh(); zt = s.NL / 2 - 4.6; tm.box(0, zt, 1.7, 3.1, 0, .25); tm.box(0, zt, 1.4, 2.8, .25, 1.5); tm.box(0, zt, 1.75, 3.2, 1.5, 1.7); [tm.rings([[(x + u * .22, 1.72 + v * .2, zt - 1.2 + z_) for u, v in ((-1, 0), (1, 0), (.7, .9), (-.7, .9))] for z_ in (0, .7, 2.0, 2.4)]) for x in (-.4, .4)]; A("imperial tomb", tm.part(), "Riemenschneider's TOMB of the emperor Henry II and Cunigunde (1499-1513)")
    # the Bamberg Rider on his console at a pier
    px = -(s.NW / 2 - .1); pz = -s.NL / 2 + 5 * s.BAY; y = 2.6;
    cn = Mesh(); cn.box(px + .5, pz, 1.7, 1.3, y - .5, y - .1); cn.box(px + .1, pz, .9, .9, y - 1.0, y - .5); cn.box(px + .2, pz, 1.1, .5, y + 3.3, y + 3.8); cn.lathe([(.3, y - .9), (.8, y - .3), (1.15, y - .15), (1.15, y)], 8, px + .95, pz); A("Rider's console", cn.part()); A("Bamberg Rider", {"type": "component", "use": "components/equestrian", "params": {"S": .8, "kind": "man", "style": "gothic", "stone": "limestone", "pose": "enthroned", "holdR": ""}, "at": [at(px + .95, y, pz)]}, "THE BAMBERG RIDER (before 1237), a king on horseback whose name nobody knows"); cp = Mesh(); cp.lathe([(.9, y + 3.1), (1.0, y + 3.3), (1.0, y + 3.9), (.5, y + 4.4), (.5, y + 5.0), (.0, y + 6.0)], 8); A("Rider's canopy", cp.part(at=[at(px + .85, 0, pz)]))
    st, ins = ["#cdbb96", "#bfac85", "#dacaa8", "#a5926d"], ["#dccfb4", "#cfc1a4", "#e7dcc5", "#b9aa8b"]
    s.S.write("BAMBERG CATHEDRAL (Saint Peter and Saint George, 1004; the present church about 1215-37), sandstone, four towers, a choir at each end; World Heritage. +z is the east. MEASURED (Wikipedia, German): 99 m long over all, 28.5 m wide, the nave's roof 25.5 m, the east towers 76 m, the west towers 74 m. WELL KNOWN: the round east apse with its dwarf gallery, the Gothic west choir and the towers after Laon's, the transept at the west, the Bamberg Rider, Riemenschneider's imperial tomb, the tomb of Clement II. ESTIMATED: six bays of 6.1 m, the storeys; 94 m long here. NOT BUILT: the crypt under the east choir, the Prince's Portal with its Last Judgement, the choir screens' prophets, the Veit Stoss altar. (code/tools/archgen/romanesque_late.py)",
              finish(st, ins, ["#ebe4d3", "#dfd6c3", "#f2ece0", "#cfc5b0"], ("roofs/slate", "slate"), stalls=False, palette_glass="grisaille", first=[*close.rules(s.S.D.parts), {"parts": ["Bamberg Rider", "Rider's console", "Rider's canopy", "imperial tomb", "east altar"], "pattern": "stone/ashlar fine", "palette": ["#cfc3a8", "#c0b397", "#ddd2ba", "#a89b7e"]}, {"parts": ["west towers spires", "east towers spires"], "pattern": "roofs/slate", "palette": "slate"}, {"parts": ["nave ribs"], "pattern": "stone/ashlar fine", "palette": st}]),
              {"color": st[0], "accent": st[1], "pat": "ashlar"}, "Bamberg Cathedral (code/tools/archgen/romanesque_late.py)", era="1237-today", region="Germany", **BASE(5))


# ================================================================ NAUMBURG
def naumburg():
    s = Church("naumburg-cathedral", "Naumburg Cathedral", BAYS=6, BAY=5.7, VB=2, NW=10.0, PT=1.3, AW=3.9, AT=1.05, OPEN=3.4, SPRING=5.6, ARC=11.0, CLEAR=15.0, TOP=20.4, GAL=0, PITCH=48, SHED=22, LA=.65, SH=.38, WIN=(1.3, 3.2), CWIN=(1.4, 1.6, 3.6)); A = s.add
    cloister(A, s.BW / 2 + 1 + 14, -1.6, 28.0, 28.0, walk=3.8, h=4.4, door=[(3, 0)], about="THE CLOISTER (13th century), south of the nave")
    s.nave(ribs=True, about="THE NAVE of about 1210-40: pointed arcades' piers of bundled shafts, groin and rib side by side"); s.crossing(); s.crossing_roof(); hi = {"pattern": "2", "width": 1.3, "gap": 2.4, "pier": 1.4, "sill": 2.6, "springing": 6.2, "head": SEMI, "surround": ROM1}
    s.arms(8.0, hi, [[arch(2.4, 4.0, surround=ROM3)], [arch(1.4, 6.6, 0, 3.4, surround=ROM1)]], 9.8); z = choir_bay(s, "east choir", s.EZ - s.HB, 11.0, -1, [{"h": 9.6, "openings": []}, {"openings": [arch(1.6, 6.8, 0, 2.2, surround=ROM1)], "lombard": s.LOM}], "the EAST CHOIR over the oldest crypt"); s.AZ = z; s.polygon("east choir's end", z, PI, s.TOP, (2.0, 5.0, 13.6), "its end of about 1330, five tall windows", spr=True)
    w = 6.0; ps = [(q * (s.HB + w / 2), s.EZ - s.HB - w / 2) for q in (-1, 1)]
    def octo(nm, places, y, top, n, cap, about, on):
        T = []; h = (top - cap - y) / n; R = r4(w / 2 / math.cos(PI / 8))
        for i in range(n): T.append({**({"h": r4(h)} if i < n - 1 else {}), "openings": {"pattern": "1", "width": 1.0, "gap": .3, "pier": .5, "sill": r4(h * .25), "springing": r4(h * .68), "head": SEMI, "surround": ROM1}})
        A(nm, {"type": "enclosure", "plan": {"sides": 8, "radius": R}, "thickness": .8, "height": r4(top - cap - y), "glass": False, "tiers": T, "at": [at(a, y, b) for a, b in places], "standsOn": on}, about); m = Mesh(); y1 = top - cap
        m.lathe([(R + .35, y1), (R + .35, y1 + .35), (R + .2, y1 + .4), (R * 1.02, y1 + cap * .18), (R * .72, y1 + cap * .34), (R * .42, y1 + cap * .42), (R * .4, y1 + cap * .6), (R * .52, y1 + cap * .66), (R * .3, y1 + cap * .78), (.08, y1 + cap * .9), (.05, y1 + cap)], 8); A(nm + " caps", m.part(at=[at(a, 0, b) for a, b in places], standsOn=[nm]))
    s.square_tower("east towers", ps, w, 0, 24.0, 3, blind=3, helm=False, door=arch(1.0, 2.4)); octo("east towers' octagons", ps, 24.0, 52.0, 3, 11.0, "the EAST TOWERS, square below and eight-sided above, with bell-shaped caps", ["east towers"])
    # the west: two towers, the founders' choir behind its screen
    D = 9.0; HW = 13.0; W = 5.4; a, tz = tower_feet(s, D, HW, W=W); A("feet's roofs", {"type": "box", "width": r4(W + .3), "length": D + .3, "height": .3, "flatRoof": True, "at": [at(q * a, HW + .5, tz) for q in (-1, 1)]})
    s.square_tower("west towers", [(q * a, tz) for q in (-1, 1)], W, HW + .8, 26.0, 1, blind=1, helm=False, on=["feet's roofs"]); T = Mesh(); w = 5.4; octo("west towers' octagons", [(q * a, tz) for q in (-1, 1)], 26.0, 62.0, 4, 11.0, "the WEST TOWERS, after Laon's with their open corner turrets, the southern one finished only in 1894", ["west towers"])
    for q in (-1, 1):
        for p in (-1, 1):
            for r in (-1, 1):
                X, Z = q * a + p * 2.35, tz + r * 2.35; [T.lathe([(.1, y0), (.08, y0 + 4.6), (.14, y0 + 5.0)], 6, X + .62 * math.cos(Q * i + PI / 4), Z + .62 * math.sin(Q * i + PI / 4)) for y0 in (26.0, 31.4, 36.8) for i in range(4)]; [T.lathe([(.85, y0), (.85, y0 + .4)], 8, X, Z) for y0 in (31.0, 36.4, 41.8)]; T.lathe([(.9, 42.2), (.0, 46.5)], 8, X, Z)
    A("tower turrets", T.part(standsOn=["west towers"])); z1 = choir_bay(s, "west choir", s.NL / 2, 14.0, 1, [{"h": 8.4, "openings": []}, {"openings": [{"at": 2.4, "width": 1.9, "sill": 0, "springing": 7.2, "head": PT}] if 0 else []}], "THE WEST CHOIR (about 1250), the founders'"); s.polygon("west choir's end", z1, 0, s.TOP, (2.4, 5.4, 13.8), "its five tall windows, medieval glass in them", spr=True)
    f = Mesh(); figure(2.3, True, f); f.lathe([(.35, -.5), (.5, -.12), (.5, 0)], 8); f.lathe([(.55, 2.75), (.6, 2.9), (.6, 3.3), (.25, 3.7), (.0, 4.4)], 6); ri = s.NW / 2; P = [at(q * (ri - .45), 3.4, s.NL / 2 + 3.4 + 3.0 * i, -q * Q) for q in (-1, 1) for i in range(4)] + [at((ri - .5) * math.sin(t), 3.4, z1 + (ri - .5) * math.cos(t), t + PI) for t in (PI / 5 * (i + .5) for i in (-2, -1, 0, 1))]
    A("founders", f.part(at=P[1::2]), "THE TWELVE FOUNDERS by the Naumburg Master, among them Ekkehard and Uta, the most famous face of the German Middle Ages"); A("founders, painted", f.part(at=P[::2]))
    # the west screen with its gabled door and the frieze of the Passion
    sz = s.NL / 2 - .2; g = Mesh(); W2 = s.NW / 2 - .1; [g.box(q * (W2 + 1.9) / 2, sz, W2 - 1.9, 1.2, 0, 4.6) for q in (-1, 1)]; g.box(0, sz, 3.8, 1.2, 3.5, 4.6); g.box(0, sz, 2 * W2, 1.5, 4.6, 5.0); g.rings([[(p * u, 5.0 + v, sz + e * .4) for u, v in ((1.9, 0), (1.5, 0), (0, 1.9), (0, 2.5))] for e in (-1, 1) for p in (1,)]); g.rings([[(-u, 5.0 + v, sz + e * .4) for u, v in ((1.9, 0), (1.5, 0), (0, 1.9), (0, 2.5))] for e in (-1, 1)]); [g.lathe([(.14, 0), (.1, .3), (.1, 2.6), (.18, 3.0)], 8, q * (2.05 + .82 * i), sz - .75) for q in (-1, 1) for i in range(4)]; [g.box(q * (2.05 + 1.3), sz - .72, 2.9, .3, 3.0, 3.2) for q in (-1, 1)]
    A("west screen", g.part(flatRoof=True), "THE WEST SCREEN (about 1250): the Passion in a frieze, Christ on the cross at the door between Mary and John"); r = Mesh(); [figure(1.05, True, r, q * (1.55 + .42 * i), sz - .72, 3.25) for q in (-1, 1) for i in range(8)]; [figure(1.9, True, r, q * 1.75, sz - .85, 0) for q in (-1, 1)]; r.box(0, sz - .7, .14, .12, 0, 3.4); r.box(0, sz - .7, 1.5, .12, 2.2, 2.34); figure(1.5, False, r, 0, sz - .85, .75); A("Passion", r.part())
    s.inside(steps=6, z_pews=-3.4); al = Mesh(); al.box(0, z1, 2.6, 1.2, 0, 1.05); A("west altar", al.part())
    st, ins = ["#cfc3a4", "#c0b392", "#dccfb4", "#a5987a"], ["#ddd2b9", "#d0c4a9", "#e8dfca", "#b9ad90"]
    s.S.write("NAUMBURG CATHEDRAL (Saint Peter and Saint Paul, 1213 to about 1330), shell limestone, two choirs and four towers; World Heritage since 2018. MEASURED (Wikipedia, German): 95 m long, 22.5 m wide. WELL KNOWN: the west choir with the twelve founders by the Naumburg Master (about 1250), its screen with the Passion, bell caps on the east towers, open corner turrets on the west ones. ESTIMATED: six bays of 5.7 m, the storeys, the towers' 52 and 62 m. SIMPLIFIED: the founders are one figure twelve times. NOT BUILT: the crypt, the east screen, Elisabeth's chapel with Neo Rauch's windows. (code/tools/archgen/romanesque_late.py)",
              finish(st, ins, ["#ebe4d3", "#dfd6c3", "#f2ece0", "#cfc5b0"], ("roofs/beaver tail", "tile-red"), stalls=False, first=[*close.rules(s.S.D.parts), {"parts": ["founders"], "pattern": "stone/ashlar fine", "palette": ["#cabd9f", "#b9a985", "#d6cbb2", "#a29474"]}, {"parts": ["founders, painted"], "color": "#7c4a3a", "accent": "#b39b62"}, {"parts": ["Passion", "west screen", "west altar"], "pattern": "stone/ashlar fine", "palette": ["#d6cab0", "#c8bb9e", "#e2d8c2", "#b0a283"]}, {"parts": ["east towers' octagons caps", "west towers' octagons caps"], "pattern": "roofs/sheet metal", "palette": "copper"}, {"parts": ["nave ribs"], "pattern": "stone/ashlar fine", "palette": st}]),
              {"color": st[0], "accent": st[1], "pat": "ashlar"}, "Naumburg Cathedral (code/tools/archgen/romanesque_late.py)", era="1250-today", region="Germany", **BASE(5))


# ================================================================ DURHAM
def durham():
    s = Church("durham-cathedral", "Durham Cathedral", BAYS=8, BAY=7.2, VB=1, NW=10.0, PT=2.2, AW=5.2, AT=1.8, OPEN=5.0, SPRING=7.6, ARC=15.6, CLEAR=17.0, TOP=22.6, GAL=0, PITCH=24, SHED=12, LA=.7, LOMB=0, SH=.34, WIN=(1.9, 4.0), CWIN=(1.7, 1.2, 3.4)); A = s.add; b = s.BAY
    cloister(A, s.BW / 2 + 1 + 21, -7.4, 42.0, 42.0, walk=4.6, h=4.8, bay=4.4, door=[(3, 14), (3, -14)], tracery=3, about="THE CLOISTER (1390-1418) of the monks of St Cuthbert, south of the nave")
    s.nave(ribs=True, about="THE NAVE (1093-1133), the first church in Europe with ribbed vaults throughout, its transverse arches pointed"); s.crossing(); z0 = s.EZ - s.HB; nc = 4; zc = z0 - nc * b / 2; s.nave(ribs=True, nm="choir", zc=zc, bays=nc, about="the choir's four bays, vaulted first")
    # the great drums, cut with chevrons, lozenges, flutes and spirals; each hides a pier of the arcade
    X = s.NW / 2 + s.PT / 2; dr = [(q * X, zz) for q in (-1, 1) for zz in [-s.NL / 2 + b * k for k in range(1, 8, 2)] + [zc - nc * b / 2 + b * k for k in (1, 3)]]
    for i, (tw, nm) in enumerate(((dict(lobes=10, depth=.07, turns=.7, rows=12), "spiral drums"), (dict(lobes=16, depth=.07, turns=0, rows=2), "fluted drums"), (None, "plain drums"))):
        A(nm, {"type": "column", "radius": 1.72, "height": 6.6, "sides": 32, **({"twist": tw} if tw else {}), "at": [at(x, .8, z) for x, z in dr[i::3]]}, "THE DRUMS, 6.6 m round and 6.6 m high, cut with spirals, flutes and chevrons" if i == 0 else None)
    m = Mesh(); m.box(0, 0, 4.0, 4.0, 0, .45); m.lathe([(1.95, .45), (1.95, .65), (1.75, .8)], 24); m.lathe([(1.72, 7.4), (1.8, 7.5), (2.15, 8.0), (2.15, 8.3), (1.72, 8.3)], 8); A("drums' feet and capitals", m.part(at=[at(x, 0, z) for x, z in dr])); cv = Mesh()
    for j in range(4):
        for e in range(12):
            t0, t1, tm = 2 * PI * e / 12, 2 * PI * (e + 1) / 12, 2 * PI * (e + .5) / 12; y = 1.4 + 1.5 * j; q_ = lambda t, v, r: (r * math.cos(t), v, r * math.sin(t))
            for (ta, ya), (tb, yb) in (((t0, y), (tm, y + .9)), ((tm, y + .9), (t1, y))): cv.rings([[q_(t, v + d, r) for r, d in ((1.66, 0), (1.8, 0), (1.8, .22), (1.66, .22))] for t, v in ((ta, ya), (tb, yb))])
    A("chevrons", cv.part(at=[at(x, 0, z) for x, z in dr[2::3]]))
    hi = {"pattern": "2", "width": 1.9, "gap": 3.4, "pier": 1.9, "sill": 2.2, "springing": 6.6, "head": SEMI, "surround": ROM1}; s.arms(16.5, hi, [[arch(2.4, 4.4, surround=ROM3)], [arch(5.4, 9.0, 0, 2.6, surround=ROM1)]], 12.4)
    # the aisle walls' blind arcades
    ar = Mesh(); n = 5
    for i in range(n): u = b * (i + .5) / n - b / 2; ar.lathe([(.12, .5), (.09, .7), (.09, 2.1), (.16, 2.45)], 6, u - b / n / 2, .2); [ar.rings([[(u + r * math.cos(PI * k / 8), 2.45 + r * math.sin(PI * k / 8), .02 + e) for r, e in ((.55, 0), (.72, 0), (.72, .16), (.55, .16))] for k in range(9)])]
    ar.box(0, .2, b, .4, 0, .5); W = s.HB + s.AW; A("wall arcades", ar.part(at=[at(q * W, 0, -s.NL / 2 + b * (k + .5), -q * Q) for q in (-1, 1) for k in range(s.BAYS)] + [at(q * W, 0, zc - nc * b / 2 + b * (k + .5), -q * Q) for q in (-1, 1) for k in range(nc)]), "the interlaced arcades along the walls")
    # the central tower, open far up inside in the real one
    sq = s.SQ; A("crossing floor", {"type": "box", "width": sq, "length": sq, "height": .4, "flatRoof": True, "at": [at(0, s.TOP, s.EZ)]}); H = 66.0 - 23.0 - 3.0; big = lambda h: {"pattern": "2", "width": 2.2, "gap": 1.4, "pier": 2.2, "sill": 3.0, "springing": r4(h - 5.0), "head": PT, "surround": ROM1}
    A("central tower", {"type": "enclosure", "plan": {"rect": [sq - .6, sq - .6]}, "thickness": 1.7, "height": H, "glass": False, "tiers": [{"h": 8.0, "openings": []}, {"h": 16.0, "openings": big(16.0)}, {"openings": big(16.0)}], "at": [at(0, s.TOP + .4, s.EZ)], "standsOn": ["crossing floor"]}, "THE CENTRAL TOWER, 66 m, rebuilt after the lightning of 1429")
    s.crossing_roof()
    def crown(w, y):
        c = Mesh(); h = w / 2
        for q in (-1, 1): c.box(0, q * h, w + .8, .8, y, y + .5); c.box(q * h, 0, .8, w + .8, y, y + .5); c.box(0, q * (h - .1), w, .5, y + .5, y + 1.3); c.box(q * (h - .1), 0, .5, w, y + .5, y + 1.3)
        k = int(w / 1.5)
        for i in range(k): u = -h + w * (i + .5) / k; [(c.box(u, q * (h - .1), .75, .5, y + 1.3, y + 2.2), c.box(q * (h - .1), u, .5, .75, y + 1.3, y + 2.2)) for q in (-1, 1)]
        return c
    y = s.TOP + .4 + H; c = crown(sq - .6, y); [c.box(p * (sq / 2 - .8), q * (sq / 2 - .8), 1.7, 1.7, y, y + 3.0) for p in (-1, 1) for q in (-1, 1)]; [c.box(p * (sq / 2 - .8), q * (sq / 2 - .8), 1.9, 1.9, s.TOP + 1.0, y) for p in (-1, 1) for q in (-1, 1)] if 0 else None; A("central tower's crown", c.part(at=[at(0, 0, s.EZ)])); A("central tower's top", {"type": "box", "width": sq - 1.4, "length": sq - 1.4, "height": .4, "flatRoof": True, "at": [at(0, y, s.EZ)]})
    # the west front: two towers over the aisles' ends, the nave's end between them with the great window
    w = D = 9.4; HW = 17.0; a, tz = tower_feet(s, D, HW, W=w); zw = s.NL / 2 + D; e_ = s.big; A("west bay", {"type": "enclosure", "plan": {"rect": [sq, D]}, "thickness": s.PT, "height": s.TOP, "openings": [], "interior": True, "at": [at(0, 0, tz)], "faces": {"2": [e_], "0": [{"h": 7.4, "openings": [arch(3.2, 4.2, surround=ROM3)]}, {"openings": [arch(6.4, 8.6, 0, 1.4, surround=ROM1)]}], "1": [], "3": []}}, "the west end: the door that Langley's tomb blocked, the great west window over it"); s.vault("west vault", 0, tz, s.NW, D - 2 * s.PT); A("west roof", {"type": "roof", "form": "gable", "width": sq + .6, "length": D, "pitch": s.PITCH, "at": [at(0, s.TOP, tz)]})
    yt = 41.6; s.square_tower("west towers", [(q * a, tz) for q in (-1, 1)], w, HW + .5, yt, 4, blind=1, helm=False, on=["tower floors"], about="the WEST TOWERS, 44 m, looking down on the Wear, square from the ground up"); A("west towers' crowns", crown(w, yt).part(at=[at(q * a, 0, tz) for q in (-1, 1)])); A("west towers' tops", {"type": "box", "width": w - .8, "length": w - .8, "height": .3, "flatRoof": True, "at": [at(q * a, yt, tz) for q in (-1, 1)]})
    # the Galilee: five aisles on slender columns before the west door, where Bede lies
    GW, GL, GH = 24.4, 14.6, 8.4; gz = zw + GL / 2; g0 = zw; A("Galilee", {"type": "enclosure", "plan": {"rect": [GW, GL]}, "thickness": 1.1, "height": GH, "openings": [], "interior": True, "at": [at(0, 0, gz)], "faces": {"0": [arch(1.8, 4.8, p, 2.2, surround=ROM1) for p in (-9, -4.5, 0, 4.5, 9)], "2": [arch(3.2, 4.2)], "1": [arch(2.2, 3.6, surround=ROM3)], "3": [arch(2.2, 3.6, surround=ROM3)]}}, "THE GALILEE (about 1175), a chapel for the women before the west door, where the Venerable Bede is buried"); gp = []
    for x in (-6.6, -2.4, 2.4, 6.6): P = row(A, f"Galilee arcade {x}", (x, g0 + 1.1), (x, g0 + GL - 1.1), GH - 3.5, .7, 4, 2.55, .15, y=3.5, head=SEMI, about="its arches cut in zigzags, on clustered shafts" if x < -6 else None); gp += P[1:-1]
    q4 = Mesh(); [q4.lathe([(.2, 0), (.2, .25), (.13, .4), (.13, 3.0), (.22, 3.4), (.22, 3.5)], 8, .18 * p, .18 * q) for p in (-1, 1) for q in (-1, 1)]; A("Galilee shafts", q4.part(at=[at(x, 0, z) for x, z in gp])); s.S.D.build.remove("Galilee shafts"); s.S.D.build.insert(0, "Galilee shafts"); A("Galilee roof", {"type": "box", "width": GW + .4, "length": GL, "height": .5, "flatRoof": True, "at": [at(0, GH, gz)]}); bd = Mesh(); bd.box(0, 0, 1.2, 2.4, 0, .75); bd.box(0, 0, 1.4, 2.7, .75, .95); A("Bede's tomb", bd.part(at=[at(4.5, 0, gz)]))
    # the Chapel of the Nine Altars across the east end, its rose
    NX, NZ, NH = 40.0, 12.0, 23.4; ze = zc - nc * b / 2; nz = ze - NZ / 2; ln = {"openings": [arch(1.5, 10.0, p, 3.0, surround=ROM1) for p in (-15.6, -11.8, -8.0)] + [arch(1.6, 10.0, p, 3.0, surround=ROM1) for p in (-3.0, 0, 3.0)] + [arch(1.5, 10.0, p, 3.0, surround=ROM1) for p in (8.0, 11.8, 15.6)]}
    A("Nine Altars", {"type": "enclosure", "plan": {"rect": [NX, NZ]}, "thickness": 1.8, "height": NH, "openings": [], "interior": True, "at": [at(0, 0, nz)], "faces": {"0": [arch(4.2, 6.2, -(s.HB + s.AW / 2)), s.big, arch(4.2, 6.2, s.HB + s.AW / 2)], "2": [{"h": 12.4, **ln}, {"openings": [rose(8.2, 5.4, surround=ROM1), *[arch(1.6, 7.0, p, 2.0) for p in (-14.5, -9.6, 9.6, 14.5)]]}], "1": [arch(5.0, 14.0, 0, 3.4, surround=ROM1)], "3": [arch(5.0, 14.0, 0, 3.4, surround=ROM1)]}}, "THE CHAPEL OF THE NINE ALTARS (1242-80) across the east end, its rose window 27 m round")
    for q in (-1, 0, 1): wv = 12.4 if q == 0 else 11.8; A(f"Nine Altars vault {q + 2}", {"type": "groin", "width": wv, "length": NZ - 3.6, "springing": 16.6, "top": NH, "across": {"profile": "segmental", "rise": 6.0}, "along": {"profile": "pointed", "spread": r4((36 - 4.2 ** 2) / (2 * 4.2 ** 2))}, "at": [at(q * 12.1, 0, nz)]})
    A("Nine Altars roof", {"type": "roof", "form": "gable", "width": NZ + .6, "length": NX, "pitch": 24, "at": [at(0, NH, nz, Q)]}); pn = Mesh(); [(pn.box(p * NX / 2, nz + q * NZ / 2, 2.2, 2.2, 0, NH + 4), pn.lathe([(1.5, NH + 4), (.0, NH + 11)], 8, p * NX / 2, nz + q * NZ / 2)) for p in (-1, 1) for q in (-1, 1)]; A("corner turrets", pn.part()); na = Mesh(); [na.box(x, nz - NZ / 2 + 2.6, 2.4, 1.0, 0, 1.0) for x in (-15.6, -11.8, -8.0, -3.4, 0, 3.4, 8.0, 11.8, 15.6)]; A("nine altars", na.part())
    # the furniture: the bishop's throne, the Neville screen, the great clock, Cuthbert's slab
    s.AZ = ze + 4.0; s.inside(steps=4, pews=True); sc = Mesh(); zn = ze + 1.6; sc.box(0, zn, 9.0, .9, 0, 5.0)
    for i in range(9): x = -4 + i; h = 9.2 if i % 2 == 0 else 7.6; [sc.box(x + e * .32, zn, .12, .12, 5.0, h - 1.2) for e in (-1, 1)]; sc.box(x, zn, .8, .4, h - 1.2, h - 1.0); sc.lathe([(.36, h - 1.0), (.0, h + 1.2)], 4, x, zn)
    A("Neville screen", sc.part(), "the NEVILLE SCREEN (1380) of Caen stone, once with 107 alabaster figures"); cb = Mesh(); cb.box(0, ze - 1.2, 1.4, 2.6, 0, .18); A("Cuthbert's slab", cb.part(), "the plain slab over SAINT CUTHBERT")
    st, ins = ["#b8a683", "#a99672", "#c6b594", "#8f7d5c"], ["#d0c2a3", "#c2b392", "#ddd1b6", "#ab9c7b"]
    s.S.write("DURHAM CATHEDRAL (Christ, Mary and Cuthbert, 1093-1133), the greatest Norman church in England, on its rock over the Wear; World Heritage. WELL KNOWN: 143 m long, the central tower 66 m, the west towers 44 m, ribbed vaults at 22 m, clustered piers in turn with drums as thick as they are high, cut in spirals, flutes, chevrons; the Galilee with Bede's tomb, the Nine Altars with the rose, the Neville Screen, Cuthbert's shrine. ESTIMATED: bays of 7.2 m, the thicknesses, the storeys; the drums (1.7 m in radius). NOT BUILT: the gallery over the aisles, the chapter house, the castle across the green, the sanctuary knocker, the font's cover. (code/tools/archgen/romanesque_late.py)",
              finish(st, ins, ["#ddd3bc", "#d0c5ab", "#e7dfcc", "#bfb396"], ("roofs/sheet metal", "lead"), palette_glass="paris", first=[*close.rules(s.S.D.parts), {"parts": ["nave ribs", "choir ribs", "drums' feet and capitals", "chevrons"], "pattern": "stone/ashlar fine", "palette": ins}, {"parts": ["Cuthbert's slab", "Bede's tomb"], "pattern": "stone/marble", "palette": ["#3a3b3c", "#2c2d2e", "#54524e", "#1f2021"]}, {"parts": ["Neville screen", "nine altars"], "pattern": "stone/ashlar fine", "palette": ["#e0d6bf", "#d2c7ae", "#ebe3d0", "#bcb093"]}]),
              {"color": st[0], "accent": st[1], "pat": "ashlar"}, "Durham Cathedral (code/tools/archgen/romanesque_late.py)", era="1133-today", region="England", **BASE(5))


ALL = {"bamberg-cathedral": bamberg, "naumburg-cathedral": naumburg, "durham-cathedral": durham}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
