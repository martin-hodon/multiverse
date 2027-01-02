#!/usr/bin/env python3
"""TWO EGYPTIAN TOMBS that stand for many: assets/architecture/{mastaba,royal-tomb}.json.

mastaba      a great official's at Giza or Saqqara, about 2400 BC: the bench of limestone with leaning sides, on its long axis north to south, its chapel let into the east side with
             two false doors, the closed cell for his statue behind a slit, the burial shaft going down from the roof (filled: what is under the ground is not shown).
             Measures are the usual ones (34 by 16 m, 5.5 high), no one tomb's.
royal-tomb   a king's in the Valley of the Kings, about 1150 BC, of the late, nearly level kind (Ramses IV, VI, IX): the open way cut into the hill, the front with the sun over the door,
             three corridors 3.2 m wide and 3.9 high parted by narrower gates, four little rooms off the first, the well room, the hall of four pillars, the burial chamber under its vault
             with the sarcophagus: some 84 m. ESTIMATED: the hill's shape. EASED: the floor falls by steps at the gates; it lies over the plain, for the hill is built, not dug.

x east, z south, metres.
    python3 code/tools/archgen/egypt_tombs.py [mastaba | royal-tomb]
"""
import math, sys
from ancient import Blockwork, PI, Place, Q
from kit import Doc, r4
from meshkit import Mesh, Solid
from monument import heightfield, lines


def seated(M, x=0.0, z=0.0, k=1.0):
    """a man of stone seated on his block, looking to +z"""
    for a, b, w, d, y0, y1, t in ((0, -.1, .6, .75, 0, .5, 1), (0, .16, .42, .5, .5, .68, 1), (-.11, .36, .17, .16, .08, .55, .9), (.11, .36, .17, .16, .08, .55, .9), (0, .45, .5, .36, 0, .08, 1), (0, -.14, .36, .26, .62, 1.18, 1.3), (0, -.15, .62, .2, 1.05, 1.2, .8), (-.29, -.02, .1, .36, .68, .8, 1), (.29, -.02, .1, .36, .68, .8, 1), (0, -.12, .32, .26, 1.2, 1.5, .85), (0, -.05, .19, .2, 1.22, 1.5, .9), (0, -.34, .5, .1, .5, 1.35, 1)):
        M.box(x + a * k, z + b * k, w * k, d * k, y0 * k, y1 * k, t)
    return M


def mastaba():
    K = Place(Doc()); K.paint("granite", "#8e5647", "#7a4638"); K.paint("painted", "#a5563c", "#8f4631"); K.paint("white", "#e5dcc6", "#d6ccb2"); K.paint("rubble", "#b7a98b", "#a3956f")
    LX, LZ, H, n = 8.0, 17.0, 5.5, 10; G = .1                                    # half its width, half its length, its height, its courses
    K.ground("plain", (-16, -24, 20, 24), "the desert plateau", "sand", top=G, holes=[(-LX + .2, -LZ + .2, LX - .2, LZ - .2)])
    S = Blockwork(); dh = H / n
    for k in range(n): S.add(-LX + .09 * k, LX - .09 * k, -LZ + .09 * k, LZ - .09 * k, G - .3 if not k else G + dh * k, G + dh * (k + 1))
    ch = [(3.6, 5.6, 2.0, 12.0), (-1.6, 2.9, 5.2, 10.2)]; h = 3.1                 # the long room with the false doors; the pillared room behind
    for a, b, c, d in ch: S.cut(a, b, c, d, G, G + h)
    S.cut(5.5, LX + 1, 9.6, 10.8, G, G + 2.4); S.cut(7.0, LX + 1, 8.4, 12.0, G, G + 3.0)   # the doorway and its porch
    S.cut(2.8, 3.7, 7.1, 8.2, G, G + 2.2)
    S.cut(.2, 1.3, 2.1, 4.3, G + .5, G + 2.4); S.cut(.68, .82, 4.2, 5.3, G + 1.55, G + 1.85)   # the cell of the statue and its slit
    S.cut(7.55, LX + 1, -12.2, -10.8, G, G + 2.3)                                  # the wife's false door in the outer face
    K.add("mastaba", S.part(walked=True), "THE MASTABA (Arabic for a bench): courses of limestone round a core of rubble, each set a hand's breadth back", "stone")
    K.mass("roof", [(-LX + .84, -LZ + .84), (LX - .84, -LZ + .84), (LX - .84, LZ - .84), (-LX + .84, LZ - .84)], G + H - .2, G + H + .12, "gravel on the top", "rubble", flatRoof=True)
    for k, (z, w) in enumerate(((-6.0, 2.2), (3.4, 1.8))): K.blocks(f"shaft kerb {k + 1}", w, w, .5, [(-2.4, G + H, z)], "the mouth of the burial shaft, filled with rubble when the dead lay twelve metres down" if not k else None, "stone", flatRoof=True); K.blocks(f"shaft fill {k + 1}", w - .6, w - .6, .1, [(-2.4, G + H + .46, z)], role="rubble", flatRoof=True)
    K.room("chapel", (3.6, 2.0, 5.6, 12.0), G, h); K.room("pillared room", (-1.6, 5.2, 2.9, 10.2), G, h)
    K.blocks("pillars", .62, .62, h, [(.65, G, 7.7)], "a pillar of one stone", "text"); K.blocks("porch columns", .46, .46, 3.0, [(7.5, G, 8.9), (7.5, G, 11.5)], role="text")
    # the false doors: a door of stone no living man goes through
    F = Mesh(); W = 1.5
    for s in (-1, 1):
        for i, (u, w, d) in enumerate(((.68, .24, .3), (.45, .2, .2), (.28, .14, .1))): F.box(s * u, d / 2, w, d, 0, 2.2 - .28 * i)
    F.box(0, .03, .42, .06, 0, 1.6).box(0, .1, .76, .2, 1.64, 1.9).box(0, .15, W, .3, 2.2, 2.42).box(0, .08, .8, .16, 2.42, 2.95).box(0, .17, W + .1, .34, 2.95, 3.06).lathe([(.11, 1.5), (.11, 1.64)], 8, 0, .1)
    K.mesh("false doors", F, [(3.6, G, 4.0, Q), (3.6, G, 10.3, Q)], "THE FALSE DOORS in the west wall, where the dead came to take the offerings", "granite")
    W2 = Mesh()
    for s in (-1, 1): W2.box(s * .52, .12, .26, .24, 0, 2.0).box(s * .3, .06, .16, .12, 0, 1.7)
    W2.box(0, .12, 1.3, .24, 2.0, 2.28).box(0, .05, .44, .1, 1.5, 1.7)
    K.mesh("wife's false door", W2, [(7.55, G, -11.5, Q)], "his wife's false door, in the outer wall", "text")
    K.mesh("offering slabs", Mesh().box(0, 0, 1.0, .7, 0, .22).box(0, 0, .5, .3, .22, .27).box(0, -.22, .12, .14, .22, .33), [(4.35, G, 4.0, Q), (4.35, G, 10.3, Q), (8.9, G, -11.5, Q)], "offering tables in the shape of a loaf on its mat", "white")
    K.mesh("statue", seated(Mesh(), k=1.0), [(.75, G + .5, 2.75)], "his statue in the closed cell, seeing out through the slit", "painted")
    K.blocks("yard wall", 9.0, .7, 1.3, [(LX + 4.6, 0, 1.4), (LX + 4.6, 0, 15.4)], "the low wall of the forecourt", "brick"); K.blocks("yard wall side", .7, 5.2, 1.3, [(LX + 9.0, 0, z) for z in (4.35, 12.45)], role="brick")
    K.mesh("obelisks", Mesh().box(0, 0, .34, .34, 0, 1.6, .8).box(0, 0, .272, .272, 1.6, 1.85, .05), [(LX + .9, G, z) for z in (7.9, 12.5)], "small obelisks by the door", "white")
    K.thing("offerings", "items/tableware/bowl", (4.5, G + .22, 3.75), (4.5, G + .22, 10.55)); K.thing("jars", "items/tools/storage-jar", (5.15, G, 2.5), (5.1, G, 3.2), (2.4, G, 5.7)); K.spots("mourners", (4.9, G, 8.9, -Q), (11, G, 8.5, -Q), pose="stand")
    st = lambda **k: {"parts": ["mastaba"], "side": "in", "surface": "wall", **k}
    K.write("mastaba", "Mastaba", era="-2700 - -2150", region="Egypt", railing=False,
            about=("A MASTABA, the tomb of a great man of the Old Kingdom, about 2400 BC, as they stand in streets round the pyramids of Giza and at Saqqara: a bench of limestone with leaning sides, longest north to south. In its east side is the chapel, its walls carved and painted with offerings and the life of his estate; in the west wall the false doors, by which the dead came and went "
                   "to eat the bread set before them; behind a slit his statue in a closed cell. The burial lies deep under the rock, its shaft filled. The first royal tombs were such benches, and piling them up led to the step pyramid. Not one man's tomb but the usual kind and size. (code/tools/archgen/egypt_tombs.py)"),
            finish_about="Limestone, painted relief in the chapel, false doors painted as red granite.", stone={"color": "#d6c59f", "accent": "#c2b088", "pat": "ashlar"},
            rules=[st(pattern="murals/the-dead-and-their-offerings", align="above", above=G + .55, within=[3.0, 1.5, 6.2, 12.5], params={"W": 5.2, "H": 2.5}), st(pattern="hieroglyphs/tomb wall", palette="limestone", within=[-2, 5, 3.0, 10.5]),
                   *K.rules(("sand", "stone/sand", "djoser-sand"), ("text", "hieroglyphs/tomb wall", "limestone"), ("brick", "stone/brick", "mudbrick"), {"surface": "floor", "pattern": "floors/flagstones", "palette": "muqattam"}, {"pattern": "stone/ashlar", "palette": "muqattam"})])


def royal():
    K = Place(Doc()); K.paint("gold", "#d3a63c", "#b98a29"); K.paint("red", "#a8452f", "#8f3826"); K.paint("blue", "#2f5f8a", "#264e73"); K.paint("white", "#e8e0cc", "#d9cfb6"); K.paint("granite", "#8b5548", "#764539")
    F = [4.0, 3.68, 3.36, 3.04, 2.72, 2.4, 2.08]                                  # the floors, from the door in
    CW, CH, FZ = 3.2, 3.9, -.05; S = Blockwork(); S.add(-9.6, 9.6, -87, FZ, 0, 11.6); S.add(-2.1, 2.1, -3, FZ, 11.6, 12.0)
    ROOM = [("first corridor", -1.3, -16, CW, CH), ("second corridor", -17, -30.6, CW, CH), ("third corridor", -31.6, -45, CW, CH), ("well room", -46, -51, 4.4, 4.3), ("pillared hall", -52, -62.6, 9.2, 4.0), ("lower corridor", -63.6, -71, CW, CH), ("burial chamber", -72, -85, 10.0, 4.4)]
    for k, (nm, z0, z1, w, h) in enumerate(ROOM):
        S.cut(-w / 2, w / 2, z1, z0, F[k], F[k] + h); K.room(nm, (-w / 2, z1, w / 2, z0), F[k], h)
        g = z0 + 1.1 if k else 2.0; a, b = (F[k - 1] if k else F[0]), F[k]; S.cut(-1.35, 1.35, z0 - .05, g, a, a + 3.35)       # the gate before it
    S.add(-5.0, 5.0, -73.3, -72, F[6], F[6] + .16); S.add(-1.35, 1.35, -72.35, -72, F[6], F[6] + .16)
    for sx in (-1, 1):
        for z in (-5.2, -11.0): S.cut(sx * 1.5, sx * 2.4, z - .5, z + .5, F[0], F[0] + 2.1); S.cut(sx * 2.3, sx * 5.0, z - 1.5, z + 1.5, F[0], F[0] + 2.4)
    K.add("tomb", S.part(walked=True), "THE TOMB, cut into the rock by lamplight, plastered and painted", "rock")
    for k in range(1, 7): K.blocks(f"gate step {k}", 2.68, .5, .16, [(0, F[k], ROOM[k][1] - .2)], role="rock", walked=True)
    for sx in (-1, 1):
        for j, z in enumerate((-5.2, -11.0)): K.room(f"side room {(sx + 1) + j + 1}", (min(sx * 2.4, sx * 5.0), z - 1.5, max(sx * 2.4, sx * 5.0), z + 1.5), F[0], 2.4)
    # the hill over it
    def hill(x, z):
        n = min(1, max(0, -.3 - z) / 8 + max(0, z) / 8) * (.9 * math.sin(.21 * x + .13 * z) + .6 * math.sin(.37 * z - .11 * x + 1.3) + .5 * math.sin(.5 * x + 2))
        e = lambda v, k: v * k if v < 24 else 24 * k + (v - 24) * k * .55
        h = min(12.0 + (-.3 - z) * .8 if z > -.3 else 12.0 + e(-.3 - z, .62), e(44 - abs(x - 1.5), .72), e(z + 118, .68)); return max(0.0, h + n * min(1, max(0, h - 1) / 8))
    CX = CW / 2 + .4; xs = lines(-46, 46, 2.6, -CX - .5, -CX, CX, CX + .5); zs = [z for z in lines(-118, 32, 2.6, -.3, 0) if not (-.3 < z < 0 or 0 < z < .8)]
    yard = lambda z: 4.0 if z < 12 else max(.06, 4.0 - (z - 12) * .2)
    def land(x, z):
        d = abs(x); return yard(z) if d <= CX + 1e-6 and z > -.2 else hill(x, z)
    K.add("hill", heightfield(xs, zs, land, lambda x, z: abs(x) < CX and -.3 < z < 0), "the limestone hill it is cut into", "hill")
    xs2 = [-CX, 0, CX]; K.add("way in", heightfield(xs2, [z for z in lines(-.1, 33, 1.6, 12)], lambda x, z: yard(z) + .05), "THE WAY IN, a cutting open to the sky", "path")
    K.blocks("way walls", .45, 13.0, 1.6, [(s * (CX + .1), 3.6, 6.2) for s in (-1, 1)], "low walls that held back the scree", "rubble")
    # the front: the jambs, the lintel, the sun on it with the kneeling goddesses
    K.blocks("door jambs", .55, .3, 3.35, [(s * 1.63, F[0], .0) for s in (-1, 1)], "the door's frame, with the king's names", "text"); K.blocks("door lintel", 3.9, .34, .95, [(0, F[0] + 3.35, .02)], role="white")
    K.blocks("door cornice", 4.0, .55, .28, [(0, F[0] + 4.3, .1)], role="white"); K.mesh("sun", Mesh().plate([(.4 * math.cos(2 * PI * i / 20), .4 * math.sin(2 * PI * i / 20)) for i in range(20)], 0, .07), [(0, F[0] + 3.82, .18)], "THE SUN over the door, in it the beetle of the morning and the ram-headed god of the evening", "gold")
    K.mesh("beetle", Mesh().plate([(-.1, -.14), (.1, -.14), (.13, .02), (.07, .15), (-.07, .15), (-.13, .02)], 0, .1), [(-.13, F[0] + 3.82, .18)], role="blue"); K.mesh("ram-headed god", Mesh().box(0, 0, .09, .1, -.2, .08).box(.02, 0, .15, .1, .08, .2).box(0, 0, .2, .1, .2, .23), [(.15, F[0] + 3.82, .18)], role="blue")
    g = Mesh().box(0, 0, .34, .08, 0, .14).box(-.07, 0, .18, .08, .14, .48, .9).box(.12, 0, .3, .08, .36, .42).box(-.06, 0, .14, .09, .48, .68).box(-.06, 0, .05, .08, .68, .84)
    K.mesh("goddess west", g, [(-.95, F[0] + 3.4, .18)], "Isis and Nephthys on their knees before it", "red"); K.mesh("goddess east", Mesh().box(0, 0, .34, .08, 0, .14).box(.07, 0, .18, .08, .14, .48, .9).box(-.12, 0, .3, .08, .36, .42).box(.06, 0, .14, .09, .48, .68).box(.06, 0, .2, .08, .68, .76), [(.95, F[0] + 3.4, .18)], role="red")
    K.blocks("hall pillars", 1.05, 1.05, 4.0, [(sx * 2.1, F[4], z) for sx in (-1, 1) for z in (-55.4, -59.2)], "the four pillars of the hall, the king before a god on each side", "pillars")
    K.mesh("sarcophagus", Mesh().box(0, 0, 2.1, 3.5, 0, 1.75).box(0, 0, 2.3, 3.7, 1.75, 2.0), [(0, F[6], -79.4)], "THE SARCOPHAGUS, a box of red granite with room for the coffins one in another", "granite")
    K.mesh("sarcophagus lid", Mesh().rings([[(u * 1.15, 2.0 + .55 * (1 - abs(u) ** 2.2) * f, z) for u in (-1, -.75, -.4, 0, .4, .75, 1)] + [(1.15, 2.0, z), (-1.15, 2.0, z)] for z, f in ((-1.85, .55), (-1.2, .9), (1.0, 1), (1.85, .8))]), [(0, F[6], -79.4)], "its lid, rounded like a cartouche", "granite")
    K.thing("chests", "items/furniture/painted-chest", (-4.1, F[6], -82.5, Q), (4.1, F[6], -82.5, -Q)); K.thing("jars", "items/tools/storage-jar", *[(s * 4.5, F[0], z) for s in (-1, 1) for z in (-4.4, -5.0, -11.8)], (4.3, F[6], -75.0), (4.3, F[6], -75.8)); K.thing("lamps", "items/tools/oil-lamp", (-1.35, F[1], -24), (1.35, F[2], -38), (-4.2, F[4], -61.9), (1.6, F[6], -76.6))
    K.thing("offering table", "items/furniture/low-table", (0, F[6], -75.6)); K.spots("people", (-.6, 4.05, 9, PI), (1.1, F[1], -22, 0), (-2.6, F[6], -76.2, PI), pose="stand")
    al = lambda k, mural, c=.35, **kw: {"parts": ["tomb"], "side": "in", "surface": "wall", "within": [-5.2, ROOM[k][2] - .1, 5.2, ROOM[k][1] + .1], "above": r4(F[k] + c), "pattern": f"murals/{mural}", "align": "above", "params": {"W": r4((ROOM[k][1] - ROOM[k][2]) / max(1, round((ROOM[k][1] - ROOM[k][2]) / 6.6))), "H": r4(ROOM[k][4] - c)}, **kw}
    K.write("royal-tomb", "Royal Tomb, Valley of the Kings", era="-1300 - -1070", region="Egypt (Thebes)", railing=False,
            about=("A KING'S TOMB IN THE VALLEY OF THE KINGS, of the later Ramses' time, about 1150 BC. To be safe from robbers no pyramid marked it, only a cutting in the foot of the hill and a door with the sun over it, the beetle of morning and the ram of evening inside, two goddesses on their knees. Behind it three painted corridors lead straight in, the king before the gods, then the journey of the sun through the twelve hours of night; "
                   "past the well room, where floods and thieves were to be stopped, comes the hall with its four pillars, and at the end, under a ceiling of stars, the sarcophagus. Nearly all were robbed in antiquity. No one king's tomb, but the usual plan and measures of the time; the hill's shape is estimated. (code/tools/archgen/egypt_tombs.py)"),
            finish_about="White plaster painted to the last hand's breadth; limestone scree outside.", stone={"color": "#cdb78f", "accent": "#b9a27a", "pat": "plaster"},
            rules=[al(0, "adoration-of-ra"), al(1, "gods-procession"), al(2, "the-dead-and-their-offerings"), al(3, "isis-and-hathor"), al(4, "offering-to-osiris"), al(5, "anubis-guardian"), al(6, "gods-procession"),
                   {"parts": ["tomb"], "surface": "ceiling", "pattern": "panels/star ceiling"}, {"parts": ["tomb"], "side": "in", "surface": "wall", "pattern": "stone/plaster", "palette": ["#d8ccb0", "#c9bb9b", "#e4dac3", "#b5a684"]}, {"parts": ["tomb", *K.roles["rock"][1:]], "surface": "floor", "pattern": "stone/plaster", "palette": "muqattam"},
                   *K.rules(("text", "hieroglyphs/tomb wall", "limestone"), ("pillars", "hieroglyphs/painted columns", "limestone"), ("rubble", "stone/field rubble", "muqattam"), ("path", "stone/sand", "muqattam"), {"parts": ["hill"], "map": "plan", "pattern": "stone/sand", "palette": "hatshepsut-cliff"}, {"pattern": "stone/plaster", "palette": "muqattam"})])


ALL = {"mastaba": mastaba, "royal-tomb": royal}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
