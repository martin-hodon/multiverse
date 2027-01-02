"""star_courts.py -- WHAT EACH STAR FORT HAS OF ITS OWN (2027-01-01), for star_forts.py: its houses, court, arcades, gardens, wells, powder houses, guns: f(K, the court's height), places in the survey's frame. (a library)"""
import math
import setting
from curtain import offset
from kit import ROUND, r4
from massing import inside_pt, line_dist, row
from meshkit import Mesh
from stronghold import SLOT, SUR

ring8 = lambda c, r, n=8: [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
BELLS = row(1, 1.2, 2.2, ROUND, us=[0], **SLOT)


def footings(K, name, polys, y, h=.7, t=.8, about=None):
    """what stands of houses gone: low broken walls along their outlines, the doorway in the first side"""
    for i, q in enumerate(polys):
        L = K.P(q, .6); a, b = L[:2]; u = .9 / math.dist(a, b); g = lambda k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); L = [g(.5 + u), *L[1:], a, g(.5 - u)]; n = f"{name} {i + 1}" if i else name; K.parapet(n, [(*p, y) for p in L], h, t, False, foot=lambda x, z: y - .5, about=None if i else about, role="stone"); K.jagged(f"{n} head", L, t, y + h - .05, .05, .6, seed=i + 3)
def dome(K, name, at, r, y, role="lead", about=None):
    """a drum on a roof, a dome and its lantern"""
    x, z = K.m(*at); K.add(f"{name} drum", Mesh().lathe([(r, -.5), (r, r * .7), (r + .2, r * .7 + .05), (r + .2, r * .7 + .3)], 16).part(at=[[r4(x), r4(y), r4(z), 0]]), about, "dressed")
    K.add(name, Mesh().lathe([(r * math.cos(a), r * math.sin(a)) for a in [math.pi * i / 16 for i in range(8)]] + [(r * .16, r), (r * .16, r * 1.28), (r * .22, r * 1.3), (.04, r * 1.6)], 16).part(at=[[r4(x), r4(y + r * .7 + .3), r4(z), 0]]), None, role)
def walks(K, lines, y, w=3.0, name="walk", about=None):
    for i, l in enumerate(lines): K.walk(f"{name} {i + 1}", l, w, about=None if i else about)
def basin(K, name, c, r, y, jet=2.0, about=None): setting.pool(K, name, K.q(ring8(c, r, 16)), .5, .4, "sand", y, .12, about); setting.jets(K, f"{name} jet", K.q([c]), jet, .07, 6, None, y + .5)


def komarno(K, y):
    O = [(-340.7, -263.4), (-273.8, -172.6), (-317.7, -140.3), (-386.8, -173.6), (-391.8, -190.8), (-352.4, -254.9)]; I = [(-343.2, -242), (-294.1, -175.7), (-319.2, -157.1), (-374.8, -184), (-376.1, -188.8)]; B = dict(y=y, foot=1.5, over=.35)
    for i, (q, ab) in enumerate((([O[0], O[1], I[1], I[0]], "the yellow ranges round the small yard, the garrison's offices"), ([O[1], O[2], I[2], I[1]], None), ([O[2], O[3], O[4], I[4], I[3], I[2]], None), ([O[4], O[5], O[0], I[0], I[4]], None))): K.block(f"yard range {i + 1}", q, 7.4, "barrack", 38, role="ochre", about=ab, fit=dict(dormers=12.0, stacks=16.0), **B)
    for n, q, h, r, role, ab in (("yard house", [(-326.3, -219.5), (-311.5, -199.5), (-317.7, -194.9), (-333.1, -215.5)], 5, 42, "plaster", None), ("guard house", 116949612, 4, 42, "plaster", "the guard house on the field"), ("store", 116949633, 4, 42, "ochre", None), ("bastion house", 116949601, 4.5, 36, "brick", None), ("old fort gate house", [(-196, -112), (-182, -101), (-188, -93), (-202, -104)], 7, 40, "brick", "the gate house between the New Fortress and the Old")): K.block(n, q, h, "house", r, role=role, about=ab, **B)
    K.powder("powder house", (-236, -262), (.95, .3), 16, 9, 4, y=y); K.well(-290, -232, y); K.parterre("garden", (-205, -215), (.6, .8), 46, 30, y + .05, about="the garrison's garden")
    walks(K, [[(-262, -310), (-292, -268), (-262, -176), (-214, -150), (-150, -60), (-100, 0)], [(-262, -176), (-208, -284)], [(-262, -176), (-300, -124)], [(-150, -60), (-120, -100)]], y, 4, about="the gravel ways over the field")
    K.trees("avenue", "linden", 13, [(-206 + 9 * i, -126 + 13.5 * i) for i in range(8)], "limes along the way to the Old Fortress")


def kannur(K, y):
    K.block("stables", [(64, 30), (70, 26), (88, 54), (82, 58)], 4.2, "barrack", 30, y=y, foot=1.5, about="the stables, a long low house with arches", over=.35); K.arcade("stable walk", (70, 26), (88, 54), y, 3.4, 2.8, 3.6); K.arcade("barrack walk", (60, -42), (92, 14), y, 3.6, 2.8, 3.6, about="the verandah of laterite arches along the barracks")
    K.drum("lighthouse", (30, 46), 1.7, 15, "tower", 40, y=y, n=12, foot=1.5, role="plaster", about="the small lighthouse on the sea side, white"); K.parterre("garden", (34, -14), (.78, -.62), 30, 20, y + .05, about="the garden in the court"); K.well(48, 32, y, roof=False, about="the well")
    walks(K, [[(38, -40), (52, -20), (56, 20), (40, 40)], [(56, 20), (110, 42)], [(-6, 24), (18, 34), (40, 40)]], y, 3, about="the paths of the lawn")
    K.trees("palms", "coconut", 13, [(-20, 46), (-8, 50), (8, 46), (100, 50), (116, 56), (130, 62), (70, -66), (78, -74)], "coconut palms under the sea wall"); K.trees("shade trees", "mango", 11, [(8, 8), (44, 8), (112, -20), (128, 34)]); K.trees("flame trees", "delonix", 9, [(24, 2), (76, 66)])


def jesus(K, y):
    B = dict(y=y, foot=1.5, role="plaster"); K.block("guard room", 263829119, 4, "house", "flat", about="the guard room", **B); K.block("omani house", 263829114, 6, "house", "flat", about="the OMANI HOUSE on the bastion of Sao Filipe, late 18th century", **B); K.block("ammunition store", [(28, -24), (22, -21.5), (20, -26), (26, -28.5)], 3.4, "blank", 26, about="the powder store", **B)
    footings(K, "church footings", [[(-22, -22), (-2, -30), (2, -20), (-18, -12)]], y, about="the footings of the Portuguese church"); footings(K, "barrack footings", [[(-40, -8), (-34, -10.5), (-28, 4), (-34, 6.5)], [(40, -28), (54, -34), (58, -25), (44, -19)], [(33, -25), (39, -27.5), (43, -18.5), (37, -16)]], y, .9, about="the footings of barracks and store houses")
    setting.pool(K, "cistern", K.q([(-26, 12), (-18, 8.6), (-15.4, 14.6), (-23.4, 18)]), .7, .5, "sand", y, .25, "the open cistern for the rain"); K.well(-38, 12, y, 1.4, False, "the Arab well, 23 m deep"); K.guns("court guns", [(-7 + 5 * i, 1.6 - 2.08 * i, (.38, .92)) for i in range(6)], about="old guns in a row before the barracks")
    K.trees("baobabs", "baobab", 11, [(47, -6), (-52, -28)], "the baobab trees"); K.trees("shade trees", "mango", 9, [(8, -14), (-10, -38), (-42, 32)]); walks(K, [[(14, -36), (8, -20), (10, -13)], [(8, -20), (-10, -6), (-36, 14)], [(10, -13), (44, -13), (66, -36)]], y)


def mazagao(K, y):
    B = dict(y=y, foot=1.5)
    for i, c in enumerate(((-51.6, -20.8), (-87, -2.6), (-32.8, 18), (-71.5, 36))): K.drum(f"castle tower {i + 1}", c, 4.6, 11 if i else 15, "tower", "battle", about=None if i else "the round towers on the castle's corners", **B)
    K.block("church tower", [(-122.5, 50.3), (-118, 48.6), (-116.4, 53), (-120.9, 54.8)], 18, "tower", 40, role="plaster", about="the church's square bell tower", n=4, win=[None, None, None, BELLS], **B); K.block("mosque", 1267679453, 7, "roman", "flat", role="plaster", about="the Great Mosque of the 19th century on the square", **B); K.block("chapel", 1267924184, 8, "roman", 30, role="plaster", about="the chapel of St Sebastian by its bastion", **B)
    K.drum("mosque minaret", (-97, -5.5), 3.6, 20, "tower", "battle", n=5, about="its minaret, the Portuguese watch tower El Briya, five-sided", **B); K.drum("minaret lantern", (-97, -5.5), 1.5, 24, "blank", 50, n=5, **B); footings(K, "church ruin", [1267741648], y, 1.6, about="what stands of the church of Sao Joao"); K.well(-20, -16, y, roof=False); basin(K, "fountain", (-64, 62), 2.6, y, about="the fountain on the square")
    walks(K, [[(-150, 78), (-60, 40), (0, 14), (66, -12)], [(-14, -90), (-16, -30), (-24, 26), (-14, 80)], [(-96, -48), (-104, 34)], [(40, -140), (62, -40)]], y, 5, "street", "the streets: the Rua da Carreira from the land gate to the sea"); K.trees("square trees", "washingtonia", 12, [(-112 + 11 * i, 72 - 4.4 * i) for i in range(6)], "palms on the church square")
    for i, (n, q, h, r, ab) in enumerate((("church of Our Lady of Nazareth", 1267462538, 7, 30, "the small churches of the Portuguese town, whitewashed"), ("church of the Piety", 1267594932, 6, 30, None), ("church of Our Lady of Light", 1267594933, 5, 30, None), ("church of the Holy Cross", 1267768709, 6, 30, None), ("church of St Joseph", 1267784722, 6, 30, None), ("Spanish chapel", 1267780571, 7, 30, None), ("synagogue", 1267924184, 6, "flat", "the SYNAGOGUE of St Bernard by the sea wall"), ("zaouia", 1267741637, 5, "flat", "the houses of the brotherhoods"), ("zaouia by the land gate", 1267741643, 5, "flat", None), ("zaouia on the wall", 1267721231, 5, "flat", None))): K.block(n, q, h, "roman", r, role="plaster", about=ab, tol=.8, n=1, **B)
    for n, q, h, ab in (("prison", 1267677362, 6, "the prison against the castle's wall"), ("store house", 1267677363, 5, "the cellars where the garrison's corn and wine lay"), ("bath house", 1267741669, 4.5, "the bath house"), ("governor's palace", 1267679455, 8, "what stands of the governor's palace by the land gate")): K.block(n, q, h, "house", "flat", role="plaster" if n != "prison" else "stone", about=ab, tol=.8, **B)
    K.avenues("street palms", "washingtonia", 10, every=17, off=1.2, least=60, room=14, about="palms along the streets")


def rosenberg(K, y):
    q = [(-16, 14), (-9, 7.5), (-2.5, 14.5), (-9.5, 21)]; a, b = row(1, .8, 1.4, us=[0], **SLOT), row(1, 1, 1.5, us=[0], **SUR); K.block("keep", q, 30, "tower", 62, y=y, foot=1.5, n=6, win=[None, a, None, a, b, b], about="the KEEP, the oldest part, about 1250", fit=dict(quoins=True, stacks=0)); K.turrets("keep turrets", [(*p, y + 30) for p in q], 1.0, 2.4, 3.2, "plaster", "its four corner turrets")
    K.block("barracks", [(x + 4.3, z + 2.9) for x, z in K.P(39437330)], 7.4, "barrack", 44, y=y, foot=1.5, role="plaster", about="the barracks on the west bastion", over=.35, fit=dict(dormers=9.0)); K.powder("powder house", (86, -88), (.9, -.4), 14, 8, 4, y=y); K.well(-30, 8, y, 1.3, about="the deep well of the castle court"); K.turrets("castle turrets", [(-75, 39, y + 8.5), (-54, -12, y + 8.5), (-20, -31, y + 8.5)], 1.6, 3.2, 4.2, "plaster", "the turrets of the inner castle")
    K.parterre("garden", (18, -76), (.97, -.24), 44, 24, y + .05, 4, 2, about="the commandant's garden on the north bastion"); K.parterre("rose garden", (62, 8), (.5, .86), 24, 16, y + .05, flowers="violet", about="the garden under the castle"); walks(K, [[(-48, 62), (-64, 20), (-44, -36), (-10, -44), (40, -10), (48, 40)], [(-10, -44), (18, -62)], [(40, -10), (52, 2)]], y, 3.4, about="the way round the inner castle")


def petersberg(K, y):
    D = dict(dormers=8.0, stacks=14.0)
    for n, q, h, st, rf, role, f, ab in (("lower barracks", 228340661, 10.5, "barrack", 46, "plaster", D, "the Lower Barracks"), ("commandants house", 40486883, 7.4, "barrack", 46, "ochre", D, "the Commandant's House beside the Peter's Gate"), ("barracks b", 40486760, 10.5, "barrack", 42, "plaster", {}, "Barracks B, where the abbey's cloister was"), ("hornwork barracks", 199963604, 9, "barrack", 44, "plaster", {}, None), ("new guard", 219702948, 4, "house", 40, "ochre", {}, "the New Guard house"), ("arrest house", 219702949, 4, "house", 34, "brick", {}, "the garrison's prison, brick"), ("harness masters house", 129019129, 6.4, "house", 54, "plaster", {}, "the Schirrmeister's house of 1530"), ("laboratory", 193382635, 4, "house", 40, "ochre", {}, "the Peace Laboratory, where cartridges were filled")): K.block(n, q, h, st, rf, about=ab, tol=.8, role=role, fit=f, y=y, foot=5 if n == "laboratory" else 1.5, over=.35)
    K.powder("powder magazine", (-92, 53), (.98, .2), 17, 11, 5, y=y, about="THE PEACE POWDER MAGAZINE: thick walls, buttresses, a wall round it"); footings(K, "abbey footings", [62062501], y, .6, about="the footings of the abbey's cloister"); footings(K, "war magazine", [1219968884], y, 1.2, 1.2, "the ruin of a powder magazine of war"); K.well(58, 72, y, 1.3)
    setting.lawn(K, "court lawns", [K.q(q) for q in ([(70, 50), (134, 34), (146, 64), (110, 100)], [(64, 62), (102, 106), (70, 124), (56, 96)])], .1, y, None, "the lawns of the upper square"); K.parterre("garden", (148, 148), (.98, .2), 30, 14, y + .05, 4, 2, about="the garden on the south rampart"); basin(K, "round basin", (118, 62), 4, y + .1, 2.4, "the round basin on the lawn")
    walks(K, [[(178, 128), (150, 112), (108, 104), (60, 60), (36, 48)], [(60, 60), (28, 110), (16, 140)], [(30, 44), (24, -20), (70, -70)]], y, 4, about="the ways over the square")


def lippe(K, y):
    K.block("governors house", 315086790, 9, "palace", ("flat", dict(breast=.9)), y=y + 9.3, foot=.5, role="ochre", about="THE GOVERNOR'S HOUSE over chapel and redoubt, yellow with white dressings", fit=dict(quoins=True)); K.drum("belvedere", (-33, 38), 5.2, 14, "house", 24, y=y + 9.3, n=8, foot=.5, role="ochre", about="its eight-sided belvedere over the middle hall", win=[None, None, None, row(.9, 1, 1.6, us=[0], **SUR)]); K.stack = "plaster"
    for i, f in enumerate(f for f in K.S.features if f.tags.get("building") == "barracks"): K.block(f"officers house {i + 1}", f.id, 5.5, "house", 28, foot=1.5, role="plaster", about=None if i else "the officers' small houses in pairs at the gorges of the bastions", over=.3, fit=dict(stacks=5.0))
    K.well(-4, 34, y, roof=False, about="the mouth of the great cistern in the court")


def montjuic(K, y):
    o, i = [(-49.9, 35.7), (-45.7, 43)], [(-24.4, 29.9), (-28.3, 23.3)]; K.own["court gate"] = dict(doors=False, stacks=0); K.gate("court gate", [*o, *i], y + .06, 3.2, 4.0, [3.9], [row(.9, 1.1, 1.6, us=[0], **SUR)], roof=("flat",), foot=1, about="the way through the keep into the court of arms"); K.front("keep front", (-47.8, 39.35), (-.864, .503), y + .06, 3.0, 4.0, 8.0, 5.4)
    c = [(-40.6, 2.7), (-7.7, -12.1), (16.9, 29.4), (-12, 50.7)]
    for n, (a, b) in enumerate(zip(c, c[1:])): L = math.dist(a, b); s = lambda u: tuple(p + (q - p) * u / L for p, q in zip(a, b)); K.arcade(f"court arcade {n + 1}", s(4), s(L - 4), y, 4.4, 3.6, 4.4, about=None if n else "THE COURT OF ARMS, round arches on its sides, a terrace over them")
    setting.paving(K, "court of arms", K.q(c), "flags", y, .05, "floors/flagstones"); K.well(-10, 20, y, 1.2, False, "the cistern's mouth"); K.block("directors house", 243594655, 7, "house", 24, y=y, foot=1.5, role="ochre", about="the governor's house on the west bastion", over=.35)
    e, f = (-.494, -.869), (-.869, .494)
    for n, u in enumerate((16, -15)): K.parterre(f"moat garden {n + 1}", (-94.5 + e[0] * u + f[0] * 8, 55.5 + e[1] * u + f[1] * 8), e, 20, 9, y - 6.95, 3, 1, about=None if n else "THE GARDENS in the dry ditch, hedges and flowers on both sides of the bridge")
    for n, q in enumerate(([(-88, 18), (-78, 14), (-70, 24), (-76, 38)], [(-66, 52), (-56, 54), (-52, 66), (-60, 66)])): setting.lawn(K, f"lawn {n + 1}", [K.q(q)], .12, y); setting.bed(K, f"flower bed {n + 1}", [setting._in(K.q(q), 2.6)], "red", .4, y + .12, None)
    o, e = (.55, .84), (.84, -.55); C = [(-76, 121), (-63.3, 111.5), (-50, 102)]   # (on the rampart toward the sea, each on a bed of concrete)
    for n, c in enumerate(C): K.mass(f"gun bed {n + 1}", [(c[0] + e[0] * u + o[0] * v, c[1] + e[1] * u + o[1] * v) for u, v in ((-2.2, -2.6), (2.2, -2.6), (2.2, 2), (-2.2, 2))], y + 5, y + 9.06, role="dressed")
    K.guns("coast guns", [(*c, o, y + 9.06) for c in C], "components/fortress-gun", "the coast guns on the sea battery"); K.trees("court pines", "pine", 10, [(-112, 24), (-96, 26), (20, -50), (2, -66), (80, 34)])


def manoel(K, y):
    for n, (a, b) in enumerate((((7, -38.4), (43.3, -16.3)), ((-17.8, -8.7), (-40.3, 27.8)), ((-26.2, 15.4), (10.1, 37.4)))): K.arcade(f"parade arcade {n + 1}", a, b, y, 4.0, 3.2, 4.0, about=None if n else "the arcades of the parade square, a terrace over them")
    K.front("chapel front", (-7.7, -25.1), (.854, .52), y, 1.7, 3.6, 9.6, 6.6, about="the chapel's front"); dome(K, "chapel dome", (-14.6, -29.7), 3.2, y + 9.2, about="the chapel's little dome"); K.block("north-west barracks", 793975328, 7, "barrack", "flat", y=y, foot=1.5)
    K.powder("powder house", (14.6, 74), (.14, .99), 18, 12, 5, y=y, wall=0, tint="terrace", about="THE POWDER HOUSE on the south bastion, no other house near"); K.powder("powder house 2", (-72, 10), (.86, .5), 13, 8, 4, y=y, wall=0, tint="terrace", about=None); K.well(4, 0, y, 1.3, False, "the cistern's mouth in the parade square"); K.trees("parade trees", "oleander", 4, [(36, 2), (28, 14), (20, 26)])
    K.add("founder's plinth", Mesh().box(0, 0, 2.6, 2.6, 0, .4).box(0, 0, 1.9, 1.9, .4, 2.6).box(0, 0, 2.3, 2.3, 2.6, 2.9).part(at=[K.spot((20, 6), y + .05, (-.85, -.52))]), "the plinth of the founder's statue, which now stands in Floriana", "dressed")


def elmo(K, y):
    for n, q, h, ab in (("south barracks", 553845215, 7, "the barracks of the lower square"), ("lower barracks", 261426812, 7, None), ("east store", 552448493, 5, None), ("gun house", 552448492, 5, None), ("long store", 261426823, 6, None)): K.block(n, q, h, "barrack", "flat", y=y, foot=1.5, about=ab)
    K.block("long barracks", 247680420, 7.4, "barrack", "flat", y=y - 7, foot=1.5, tol=1.5, about="the barracks of the lower fort, 120 m long"); K.block("cavalier barracks", [(60.4, -54), (63, -24), (58.6, -22.6), (54.6, -53.2)], 4.5, "barrack", "flat", tol=1, about="the gunners' rooms on the cavalier")
    for i, q in enumerate((551965355, 551965356, 551965357, 551965358)): c = K.OF[q].centre; K.block(f"watch tower {i + 1}", [(c[0] + a * 2.1, c[1] + b * 2.1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 11, "tower", "flat", n=4, win=[None] + [row(.9, 2.2, 1.0, us=[0], **SUR)] * 3, role="plaster", about="the towers of 1937 from which the twin guns were laid on the harbour mouth" if not i else None)
    K.arcade("parade arcade", (37.6, -1.9), (-10, -21.8), y, 3.8, 3.0, 4.0, about="the arches along the parade ground"); K.well(8, 4, y, 1.2, False, "the cistern's mouth"); K.guns("court guns", [(u, v, (-.37, .93)) for u, v in ((12, -6.4), (18, -4), (24, -1.6))]); K.powder("powder house", (-56, 50), (.98, -.2), 12, 8, 4, y=y, wall=0, tint="terrace")
    L = [K.m(*p) for p in setting.grove([K.P(7893492)], 6.2, 2.6, loose=0, turn=.53)]; setting.paving(K, "corn square", K.q(K.P(7893492)), "flags", y - .2, .24, "floors/flagstones", "the square over the corn pits before the fort"); K.add("corn pits", Mesh().lathe([(1.5, -.2), (1.5, .32), (1.25, .5), (.1, .56)], 14).part(at=[[r4(x), r4(y + .04), r4(z), 0] for x, z in L]), "the stone lids of the pits the Order kept its corn in", "dressed")


def almeida(K, y):
    B = dict(y=y, foot=1.5); PL = dict(role="plaster", over=.35, **B); K.block("casemates", 7225851, 4.5, "roman", "flat", about="THE CASEMATES on the bastion of St John, twenty vaults proof to shells, where the whole town sheltered", win=[row(.1, 1.8, 2.0, ROUND, every=6, end=3, **SLOT)], **B); K.block("misericordia", 491949666, 8, "roman", 28, about="the church of the Misericordia", tol=3.5, **PL); K.block("parish church", 491949661, 8.5, "roman", 28, about="the parish church, a convent's once", tol=3.5, **PL); K.block("church tower", [(119.8, 30), (119.8, 36.1), (113.8, 35.5), (114.2, 29)], 15, "tower", 50, n=3, win=[None, None, BELLS], **PL)
    L = K.P(491949670, 2.5); L = L + L[:1]; K.parapet("castle ruin", [(*p, y) for p in L], 2.2, 2.4, False, foot=lambda x, z: y - 1, about="what the explosion of 1810 left of the medieval castle: its walls' feet, the stumps of four towers", role="stone"); K.jagged("castle ruin head", L, 2.2, y + 2.15, .1, 1.6, seed=7)
    for i, c in enumerate(((-134, -50), (-84, -12), (-104, 32), (-151, 14))): K.drum(f"castle stump {i + 1}", c, 5, 3.4, "blank", "flat", t=1.6, **B)
    K.drum("clock tower", (-82, -42), 2.6, 15, "tower", 48, n=4, role="plaster", about="the clock tower of 1830 beside the ruin", **B); K.powder("powder house", (-196, 178), (.9, .44), 14, 9, 4, y=y); K.well(0, 40, y, 1.4); K.parterre("garden", (62, 46), (.97, .24), 36, 22, y + .05, about="the public garden")
    walks(K, [[(66, 140), (36, 78), (6, 20), (-20, -60), (10, -150), (150, -110)], [(6, 20), (110, 14), (150, 80)], [(-10, -98), (-60, -102), (-150, -106), (-196, -130)], [(6, 20), (-60, 60), (-170, 60)]], y, 5, "street", "the town's streets; its houses are left out")
    for n, q, h, ab in (("town hall", 155732235, 7.4, "the town hall"), ("courthouse", 441788889, 6.5, "the courthouse"), ("foundling house", 491950897, 6, "the house of the foundlings' wheel, where children could be left unseen"), ("guard house", 491949663, 4, "the guard house under the castle")): K.block(n, q, h, "house", 30, about=ab, tol=1, fit=dict(quoins=True), **PL)
    c = K.OF[1327372341].centre; R = K.P(1327372341, 1.5); K.parapet("cemetery wall", [(*p, y) for p in R[1:] + R[:1]], 2.2, .5, False, foot=lambda x, z: y - 1, about="THE OLD CEMETERY in the castle's shadow: a wall, cypresses, crosses of granite", role="plaster"); X = [(c[0] + 5.5 * i, c[1] + 6 * j) for i in range(-4, 5) for j in range(-3, 4) if inside_pt((c[0] + 5.5 * i, c[1] + 6 * j), R) and line_dist((c[0] + 5.5 * i, c[1] + 6 * j), R + R[:1]) > 3]
    K.add("graves", Mesh().box(0, 1.0, .9, 2.0, -.1, .22).box(0, 0, .2, .2, .2, 1.5).box(0, 0, .8, .18, .95, 1.15).part(at=[K.spot(p, y) for p in X if (round(p[0]) + round(p[1])) % 3]), None, "dressed"); K.trees("cemetery cypresses", "cypress", 9, [q for q in offset(R, 2.2, True) + offset(R, -2.2, True) if inside_pt(q, R)])
    basin(K, "fountain", (20, 92), 3, y, 1.6, "the fountain on the square before the gate"); K.avenues("street planes", "plane", 10, every=15, off=1.5, least=70, room=16, about="trees along the streets")


def rows(c, turn, half, step=7.5):
    """trees along the four sides of a square of `half` metres round c, its corners left open"""
    u = (math.cos(math.radians(turn)), math.sin(math.radians(turn))); n = int((half - 6) / step); return [(c[0] + u[0] * a - u[1] * b, c[1] + u[1] * a + u[0] * b) for i in range(-n, n + 1) for s in (-1, 1) for a, b in ((i * step, s * half), (s * half, i * step))]


def brisach(K, y):
    B = dict(y=y, foot=1.5, role="plaster", over=.35)
    for n, q, h, ab in (("arsenal", 109723839, 8, "the arsenal on the great square"), ("government house", 109730909, 8, "the governor's house"), ("officers' house", 109730917, 7, None), ("king's lieutenants' house", 109730919, 7, None), ("town hall", 31469976, 8, "the town hall of the king's town")): K.block(n, q, h, "house", 46, about=ab, tol=1.2, **B)
    K.block("barracks south", [(-53, 275), (-26, 272.3), (80, 263), (81, 277), (-52, 289)], 9, "barrack", 44, about="the barracks on the other side of the town, along the curtain", **B)
    C = (10, -22); K.trees("square limes", "linden", 11, rows(C, 39, 56) + rows(C, 39, 48), "THE PLACE D'ARMES, two rows of limes round the drill square in the middle of the town")
    for i, (a, b) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): t = math.radians(39); K.well(C[0] + 38 * (a * math.cos(t) - b * math.sin(t)), C[1] + 38 * (a * math.sin(t) + b * math.cos(t)), y, 1.3, about="one of the four wells on the corners of the square" if not i else None, name=f"well {i + 1}")
    K.guns("parade guns", [(C[0] + 6 * i, C[1] + 4.8 * i, (-.63, .78)) for i in (-2, -1, 1, 2)])
    e, f = (.972, -.235), (.235, .972); p = lambda u, v: (20 + e[0] * u + f[0] * v, -96 + e[1] * u + f[1] * v)
    K.block("church", [p(0, 0), p(50, 0), p(56, 5), p(56, 14), p(50, 19), p(0, 19)], 12, "roman", 42, n=1, about="the church of St Louis, 1731-36", fit=dict(quoins=True), **B); K.block("church tower", [p(-5.5, 5.8), p(.5, 5.8), p(.5, 13.2), p(-5.5, 13.2)], 25, "tower", 56, n=4, win=[None, None, None, BELLS], about="its tower before the west front", **B)
    setting.paving(K, "drill square", K.q([(C[0] + 42 * math.sqrt(2) * math.cos(math.radians(a)), C[1] + 42 * math.sqrt(2) * math.sin(math.radians(a))) for a in (84, 174, 264, 354)]), "parade", y, .05, "floors/sampietrini", "the paved middle of the drill square"); basin(K, "fountain", C, 4.5, y + .05, 2.6, "the fountain on the square"); K.avenues("street limes", "linden", 10, every=13, off=1.6, least=60, room=18, about="limes along the king's straight streets")
    for i, a in enumerate((16, 106, 196, 286)): t = math.radians(a); c = (20 + 228 * math.cos(t), 228 * math.sin(t)); K.powder(f"powder house {i + 1}", c, (-math.sin(t), math.cos(t)), 15, 9, 4, y=y, about="the powder houses at the bastion towers" if not i else None)
    for i, (u, v) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))): t = math.radians(39); d = (C[0] + 128 * (u * math.cos(t) - v * math.sin(t)), C[1] + 128 * (u * math.sin(t) + v * math.cos(t))); K.parterre(f"town garden {i + 1}", d, (math.cos(t), math.sin(t)), 34, 34, y + .05, about="gardens on the plots of the town" if not i else None)


def naarden(K, y):
    B = dict(y=y, foot=1.5, role="plaster", over=.35); K.block("arsenal", 3752892, 7, "barrack", 44, about="THE ARSENAL of 1688 round its yard, where the guns and powder of the province lay", tol=1.5, **{**B, "role": "stone"}); K.block("weigh house", 282710042, 6, "house", 46, tol=1.5, about="the old weigh house", **B); K.block("comenius chapel", 282708008, 7, "gothic", 52, tol=1.5, about="the chapel of a convent, in it the grave of the schoolmaster Comenius", **{**B, "role": "stone"})
    for n, q, ab in (("old harbour", 74568582, "the harbour inside the walls, reached through a water gate"), ("new harbour", 1081160052, None)): setting.pool(K, n, K.q(K.P(q, 1.5)), .35, .7, "grey", y, .12, ab)
    K.trees("church limes", "linden", 13, [(46 + 52 * math.cos(a), 30 + 36 * math.sin(a)) for a in (2 * math.pi * i / 16 for i in range(16))], "the limes round the church yard")
    K.block("the deck", 282708753, 5, "barrack", 44, about="HET DEK, the barracks of the old fortress by the rampart", tol=1, **B); K.well(-24, 96, y, 1.2, about="the town pump's well"); K.well(-30, -96, y, 1.2, name="well 2", about=None)
    K.avenues("street limes", "linden", 11, every=14, off=1.5, least=60, room=18, about="limes along the streets"); K.parterre("town garden", (-96, 150), (.96, .28), 44, 26, y + .05, about="the garden inside the Utrecht Gate"); K.parterre("parsonage garden", (126, 60), (.96, .28), 36, 26, y + .05, about="the garden by the church"); K.guns("arsenal guns", [(-30 + 6 * i, -140, (0, 1)) for i in range(5)], about="guns before the arsenal")


def pamplona(K, y):
    K.block("bakehouse", 163713396, 6, "house", 38, y=y, foot=1.5, tol=1.2, tint="tile", about="the round-ended bakehouse, the HORNO, of the garrison"); K.well(20, 20, y, 1.4, about="the well of the court"); K.trees("court planes", "plane", 14, [(-90 + 14 * i, 64 - 6 * i) for i in range(5)] + [(40, 30), (48, 8), (30, -24), (8, -40), (-70, -60), (-94, -44)], "the planes of the park"); K.trees("court cypresses", "cypress", 9, [(-24, 60), (-10, 64), (4, 62), (-60, 20), (-58, 6)])
    K.seats("benches", [(-20, 40, (0, -1)), (0, 44, (0, -1)), (-50, -20, (1, 0))]); K.guns("court guns", [(-30 + 5 * i, 30, (0, 1)) for i in range(4)], about="old guns on the lawn")


def spandau(K, y):
    K.well(0, 20, y, 1.3, about="the court's well"); K.trees("court limes", "linden", 13, [(-30 + 12 * i, 52) for i in range(5)] + [(-34, -18 + 13 * i) for i in range(4)] + [(6, -30), (20, -28)], "limes in the court"); K.seats("benches", [(-10, 48, (0, -1)), (14, 48, (0, -1))]); K.guns("court guns", [(-14 + 5 * i, -6, (0, 1)) for i in range(4)], about="the old guns of the collection")
