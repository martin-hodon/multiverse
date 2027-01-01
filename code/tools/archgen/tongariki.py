# AHU TONGARIKI, Rapa Nui (Easter Island): the largest ahu of the island -- a stone platform about 100 m long on the
# shore of Hotu Iti bay under the cliffs of Poike, its FIFTEEN MOAI standing in a row with their backs to the sea,
# looking inland over the paved ramp toward Rano Raraku, the quarry they were cut from; one of them wears his PUKAO,
# the topknot of red scoria from Puna Pau. Built about AD 1250-1600; thrown down in the wars and swept inland by the
# tsunami of 1960; set up again 1992-96 (Claudio Cristino and Patricia Vargas, with Tadano's crane).
# SOURCES: Wikipedia (Ahu Tongariki: fifteen moai, the heaviest 86 t, the heaviest ever erected; the pukao on the
#   second from the right as one faces them; the moai face the sunset of the winter solstice; Rano Raraku and Poike
#   about 1 km off); NOVA 1998 (Cristino: the back wall built first, the front ramp last, the ramp the tool they were
#   raised with). WELL KNOWN, NOT RE-CHECKED: the central platform about 100 m long, with its lateral wings about
#   220 m; the moai 5.6 to 8.7 m; the sea wall of large dressed basalt slabs; the ramp paved with rounded beach
#   boulders (poro); the scattered pukao on the plaza in front.
# ESTIMATED: the platform's height (2.6 m at the sea wall, the ramp falling 10 m inland) and depth (6 m), the wings'
#   fall, the order of the moai's heights along the row (which one is the 86-tonne giant), each one's breadth, depth
#   and nose; the classic Rano Raraku moai drawn as one loft (component architecture/components/moai, written here):
#   the long head with its flat back-sloping crown, the heavy brow over the sunk eyes, the long concave nose with
#   flared nostrils, the pouting lips, the jutting chin over a set-back neck, the long ears, the arms in low relief
#   down the sides and the long fingers reaching in over the belly; the fallen moai drawn from the same loft, face down.
# NOT BUILT: Rano Raraku (~1 km inland, ~150 m: the world's terrain, not the asset's -- at any true scale it set the
#   asset's box to ~400 m and fought the ground; tried and taken out 2026-12-22), the petroglyphs (the turtle), Poike, the moai's back carvings, the sea itself (the game's water: the
#   definition's `site.moat`, a pool behind the ahu).
# Frame: x along the ahu (the moai's right hand at -x), z inland (+: the way the moai look), the sea at -z; y up.
#     python3 code/tools/archgen/tongariki.py   -> assets/architecture/ahu-tongariki.json, components/moai.json, finishes
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, comp, blob_loft

# ======================================== THE MOAI (a component) ========================================
# H its height from the foot of its base to the crown, W its breadth and D its depth against a classic Tongariki moai,
# N its nose's length. Faces +z, its foot on the component's floor. (x across, y up, z forward; numbers are shares of H)
E = lambda v, *f: f"{r4(v)} * H" + "".join(f" * {k}" for k in f)
M = Doc()
# the body and head in one loft: (t up, half-breadth, front, back, n)
BODY = [(0.0, .172, .118, .118, 3.2), (.1, .176, .126, .118, 3.2), (.27, .178, .136, .118, 3.0), (.42, .176, .124, .116, 3.0),
        (.5, .17, .112, .114, 3.0), (.545, .155, .09, .108, 3.0),            # shoulders, then the neck set in under the chin
        (.575, .148, .128, .104, 3.2), (.62, .145, .134, .104, 3.4),          # the jutting chin, the mouth
        (.69, .143, .122, .104, 3.4), (.775, .142, .114, .104, 3.6),          # the long upper lip, the cheeks
        (.815, .142, .098, .104, 3.6),                                         # the sunk band of the eyes
        (.855, .141, .132, .102, 3.6), (.885, .139, .12, .1, 3.4),            # the heavy brow, ...
        (.96, .133, .085, .094, 3.2), (1.0, .124, .055, .088, 3.0)]           # the forehead sloping back to the flat crown
M.add("body", {"type": "loft", "axis": "y", "sides": 16, "smooth": 1, "at": [[0, 0, 0, 0]],
               "sections": [{"s": E(t), "a": E(a, "W"), "b": E(f, "D"), "b2": E(b, "D"), "n": n} for t, a, f, b, n in BODY]},
      about="the body and the long head in one block of tuff: the belly, the shoulders, the neck set back under the jutting chin, the sunk eyes under the heavy brow, the flat crown sloping back")
M.add("nose", {"type": "loft", "axis": "y", "sides": 6, "at": [[0, 0, 0, 0]],
               "sections": [{"s": E(.692), "v": E(.112, "D"), "a": E(.03, "W"), "b": E(.016, "D")},
                            {"s": E(.705), "v": E(.124, "D"), "a": E(.05, "W"), "b": E(.036, "D", "N")},    # the flared nostrils
                            {"s": E(.735), "v": E(.124, "D"), "a": E(.038, "W"), "b": E(.04, "D", "N")},
                            {"s": E(.79), "v": E(.112, "D"), "a": E(.027, "W"), "b": E(.03, "D", "N")},      # the bridge, hollowed
                            {"s": E(.86), "v": E(.118, "D"), "a": E(.022, "W"), "b": E(.016, "D")}]},
      about="the long nose, its bridge hollowed, its tip turned up over the flared nostrils")
M.add("lips", {"type": "loft", "axis": "x", "sides": 6, "at": [[0, 0, 0, 0]],
               "sections": [{"s": E(-.052, "W"), "u": E(.126, "D"), "v": E(.632), "a": E(.006, "D"), "b": E(.006)},
                            {"s": E(-.036, "W"), "u": E(.132, "D"), "v": E(.632), "a": E(.013, "D"), "b": E(.014)},
                            {"s": E(0), "u": E(.137, "D"), "v": E(.632), "a": E(.016, "D"), "b": E(.017)},
                            {"s": E(.036, "W"), "u": E(.132, "D"), "v": E(.632), "a": E(.013, "D"), "b": E(.014)},
                            {"s": E(.052, "W"), "u": E(.126, "D"), "v": E(.632), "a": E(.006, "D"), "b": E(.006)}]},
      about="the lips pressed out in a pout")
for sx, side in ((1, "left"), (-1, "right")):
    M.add(f"ear {side}", {"type": "loft", "axis": "y", "sides": 6, "at": [[0, 0, 0, 0]],
                          "sections": [{"s": E(.6), "u": E(sx * .136, "W"), "v": E(.0, "D"), "a": E(.009), "b": E(.02, "D")},
                                       {"s": E(.64), "u": E(sx * .141, "W"), "v": E(.0, "D"), "a": E(.01), "b": E(.034, "D")},   # the lobe, stretched
                                       {"s": E(.78), "u": E(sx * .143, "W"), "v": E(-.01, "D"), "a": E(.01), "b": E(.04, "D")},
                                       {"s": E(.86), "u": E(sx * .14, "W"), "v": E(-.012, "D"), "a": E(.008), "b": E(.03, "D")}]},
          about="the long ears down the sides of the head, the lobes stretched" if sx > 0 else None)
    # (shallow relief, ~.006 H proud of the stone -- 4 cm on a 7 m figure: the arms down the sides, bending in just over the hips)
    M.add(f"arm {side}", {"type": "loft", "axis": "y", "sides": 6, "at": [[0, 0, 0, 0]],
                          "sections": [{"s": E(.285), "u": E(sx * .171, "W"), "v": E(.05, "D"), "a": E(.007), "b": E(.022, "D")},
                                       {"s": E(.32), "u": E(sx * .174, "W"), "v": E(.03, "D"), "a": E(.007), "b": E(.024, "D")},    # the elbow
                                       {"s": E(.44), "u": E(sx * .172, "W"), "v": E(-.01, "D"), "a": E(.007), "b": E(.022, "D")},
                                       {"s": E(.5), "u": E(sx * .163, "W"), "v": E(-.015, "D"), "a": E(.006), "b": E(.02, "D")}]},
          about="the thin arms in low relief down the sides" if sx > 0 else None)
    M.add(f"forearm {side}", {"type": "loft", "axis": "x", "sides": 6, "at": [[0, 0, 0, 0]],
                              "sections": [{"s": E(sx * .172, "W"), "u": E(.06, "D"), "v": E(.3), "a": E(.007, "D"), "b": E(.016)},
                                           {"s": E(sx * .15, "W"), "u": E(.1, "D"), "v": E(.293), "a": E(.007, "D"), "b": E(.017)},
                                           {"s": E(sx * .102, "W"), "u": E(.127, "D"), "v": E(.285), "a": E(.006, "D"), "b": E(.016)}][::-sx]},
              about="the forearms bending in round the belly just over the hips" if sx > 0 else None)
    # the long fingers: four ridges a hand, pointing in to the navel, stopping short of the middle
    M.add(f"fingers {side}", {"type": "box", "width": E(.062, "W"), "length": E(.012, "D"), "height": E(.006),
                              "at": [[E(sx * .072, "W"), E(.266 + .011 * k), E(.1335, "D"), 0] for k in range(4)]},
          about="the long fingers, four ridges a hand, reaching in toward the navel" if sx > 0 else None)
moai_doc = {"name": "Moai", "_about": ("A MOAI of Rapa Nui, the classic figure cut from the tuff of Rano Raraku (code/tools/archgen/tongariki.py): one loft for "
                                       "the body and the long head -- the belly, the neck set back under the jutting chin, the sunk eyes under the heavy "
                                       "brow, the flat crown sloping back -- the long hollowed nose, the pouting lips, the long ears, the arms in low "
                                       "relief down the sides and the long fingers over the belly. `H` its height, `W` and `D` its breadth and depth "
                                       "against a Tongariki moai, `N` its nose; it faces +z, its foot on the floor (stand it on an ahu)."),
            "params": {"detail": 4, "H": 6.5, "W": 1.0, "D": 1.0, "N": 1.0, "_H": "its height in metres", "_W": "its breadth (1: about 0.35 H across the belly)",
                       "_D": "its depth (1: about 0.25 H)", "_N": "its nose's length"},
            "build": M.build, "parts": M.parts}
write_json("assets/architecture/components/moai.json", moai_doc)

# ======================================== THE AHU AND ITS SITE ========================================
D = Doc()
A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
prism = lambda pts, h, at, **kw: {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in pts]}, "height": r4(h), "at": at, **kw}
R = random.Random(15)

L, AD = 98.0, 6.0                   # the central platform: its length and depth (z -AD/2 .. AD/2)
G, BG = 0.3, 0.15                   # the plaza's turf, the beach's boulders behind
TOP = 2.6                           # the platform's top (the sea wall 2.45 m over the beach)
KERB = 0.25                         # the front kerb over the ramp's head
RD = 10.0                           # the ramp's depth inland
WL = 58.0                           # each wing's length
Z0, Z1 = -AD / 2, AD / 2

A("plaza", box(240.0, 40.0, G, [[0, 0, r4(Z1 + 20.0), 0]], walked=True), about="the TAHUA, the plaza in front of the ahu, its turf now")
A("beach", box(240.0, 14.0, BG, [[0, 0, r4(Z0 - 7.0), 0]], walked=True), about="the shore of boulders behind the sea wall, down to Hotu Iti bay")
A("ahu", box(L, AD, TOP, [[0, 0, 0, 0]], walked=True), about="the AHU: the central platform, rubble fill faced with fitted basalt, the moai standing on it")

# THE SEA WALL: two courses of great dressed basalt slabs, fitted edge to edge, standing a little proud of the core; a coping over them
slabs = {}
for course, (y0, h) in enumerate(((BG, 1.3), (BG + 1.33, 0.9))):
    x = -L / 2 + 0.05
    while x < L / 2 - 0.4:
        w = min(R.choice((1.9, 2.3, 2.8, 3.2, 3.6)) if course == 0 else R.choice((1.4, 1.7, 2.0, 2.4)), L / 2 - 0.05 - x)
        if w < 0.6: break
        slabs.setdefault((r4(w - 0.05), h), []).append([r4(x + w / 2), r4(y0), r4(Z0 + 0.1), 0]); x += w
for k, ((w, h), places) in enumerate(sorted(slabs.items())):
    A(f"sea wall {k + 1}", box(w, 0.32, h, places), about="the SEA WALL: great slabs of dressed basalt fitted edge to edge, the backs of the moai over it" if k == 0 else None)
A("coping", box(L + 0.3, 0.6, 0.32, [[0, r4(TOP - 0.32), r4(Z0 + 0.22), 0]]), about="the coping course along the sea wall's top")
A("ahu ends", box(0.32, AD - 0.4, TOP - BG - 0.05, [[r4(s * (L / 2 + 0.06)), BG, 0, 0] for s in (-1, 1)]), about="the dressed stones of the platform's ends")
A("front kerb", box(L, 0.5, KERB + 0.05, [[0, r4(TOP - KERB - 0.05), r4(Z1 - 0.2), 0]]), about="the kerb of set stones along the platform's front, over the ramp")

# THE RAMP: paved with rounded beach boulders (poro), falling inland from the kerb to the plaza; the moai were raised up it
RH = TOP - KERB - G                 # its head over the plaza
A("ramp", prism([(-L / 2 + 1.0, 0), (L / 2 - 1.0, 0), (L / 2 - 4.0, RD), (-L / 2 + 4.0, RD)], RH, [[0, G, Z1, 0]], slope=[0, r4(-(RH - 0.04) / RD)], walked=True),
  about="the RAMP falling inland, paved with rounded beach boulders (poro): the moai were raised up it")
A("ramp kerbs", box(0.5, RD, 0.25, [[r4(s * (L / 2 - 2.5)), G, r4(Z1 + RD / 2), r4(-s * math.atan2(3.0, RD))] for s in (-1, 1)]),
  about="the ramp's edging stones")
# THE WINGS: lower platforms going on both ways along the shore, falling toward their ends
WH0 = 1.65                          # (from the ground: the beach's level plus 1.5)
for s in (-1, 1):
    x0 = s * L / 2
    A(f"wing {'north-east' if s < 0 else 'south-west'}", prism([(0, -AD / 2 + 0.6), (s * WL, -AD / 2 + 1.4), (s * WL, AD / 2 - 1.6), (0, AD / 2 - 0.4)][::s], WH0,
                                                    [[r4(x0), 0, 0, 0]], slope=[r4(-s * (WH0 - 0.65) / WL), 0], walked=True),
      about="the WINGS: lower platforms going on along the shore both ways, falling toward their ends" if s < 0 else None)

# THE FIFTEEN MOAI, numbered from the viewer's left as one faces them from the plaza (+x the viewer's right, the moai's left):
# (height, breadth, depth, nose). The 86-tonne giant 8.7 m; the pukao on the second from the right.
MOAI = [(5.6, 1.06, 1.0, 1.0), (6.6, 1.0, 0.96, 1.1), (6.2, 1.04, 1.04, 0.95), (7.3, 0.97, 1.0, 1.05), (6.0, 1.08, 1.06, 0.9),
        (6.8, 1.0, 1.0, 1.0), (8.7, 1.03, 1.08, 1.05), (7.4, 0.98, 0.98, 1.1), (6.5, 1.02, 1.02, 0.95), (7.0, 0.96, 0.96, 1.0),
        (6.1, 1.05, 1.0, 1.05), (6.9, 1.0, 1.04, 0.95), (6.3, 1.03, 0.98, 1.1), (6.7, 1.06, 1.06, 1.0), (5.8, 1.1, 1.02, 0.9)]
widths = [h * .356 * w for h, w, d, n in MOAI]
gaps = [3.0 + 1.0 * R.random() for _ in range(14)]   # (about a body's width apart)
row = sum(widths) + sum(gaps)
x = -row / 2
SINK = 0.08
for i, (h, w, d, n) in enumerate(MOAI):
    x += widths[i] / 2
    yaw = r4(0.04 * math.sin(i * 2.7))
    D.comp(f"moai {i + 1}", "components/moai", {"H": h, "W": w, "D": d, "N": n}, [[r4(x), r4(TOP - SINK), r4(0.2 + 0.25 * math.sin(i * 1.3)), yaw]],
           about={0: "the FIFTEEN MOAI, their backs to the sea, each of its own height and build: 5.6 to 8.7 m", 6: "the tallest, 8.7 m and 86 tonnes, the heaviest ever raised on the island"}.get(i))
    if i == 13: P = (x, h, d, yaw)
    if i < 14: x += widths[i] / 2 + gaps[i]

# THE PUKAO on the second moai from the right: a cylinder of red scoria with its knob on top, set a little forward on the sloping crown
px, ph, pd, pyaw = P
pz = 0.2 + 0.25 * math.sin(13 * 1.3)
ytop = TOP - SINK + ph
def pukao_loft(r, h, knob=True, axis="y", rough=0.0, seed=0):
    """a PUKAO: a squat drum of red scoria, its edges worn round, the knob on its top; up y standing, along x lying on its side"""
    Q = random.Random(seed)
    j = lambda: 1 + Q.uniform(-rough, rough)
    prof = [(0.0, .86), (.12, 1.0), (.8, 1.0), (.93, .9)] + ([(.95, .5), (1.12, .44), (1.18, .3)] if knob else [(1.0, .7)])
    if axis != "y": prof = [(0.0, .8), (.12, .98), (.5, 1.0), (.88, .98), (1.0, .8)]   # (lying: worn alike at both ends)
    secs = []
    for t, f in prof:
        rr = r * f
        if axis == "y": secs.append({"s": r4(h * t), "a": r4(rr * j()), "b": r4(rr * j()), "n": 2.0})
        else: secs.append({"s": r4(h * (t - .5)), "u": 0, "v": r4(r * .84), "a": r4(rr * j()), "b": r4(rr * j()), "n": 2.0})
    return {"type": "loft", "axis": axis, "sides": 10, "sections": secs}


A("pukao", {**pukao_loft(ph * .13, ph * .14), "at": [[r4(px), r4(ytop - ph * .015), r4(pz - ph * .012), pyaw]]},
  about="the PUKAO, the topknot of red scoria from Puna Pau, its knob on top, on the one moai that wears it again")

# THE PLAZA: the pukao lying where they fell, rolled together in front of the ahu; fallen moai at the wings' ends; the travelling moai
PUK = [(-22.0, 27.0, 0.0, 0.95, 1.2, "y"), (-17.5, 29.5, 0.5, 0.8, 1.0, "x"), (-13.0, 27.5, 1.1, 0.9, 1.1, "y"), (-25.0, 31.5, 0.3, 0.85, 1.05, "x"),
       (-19.0, 33.5, 0.8, 1.0, 1.25, "y"), (-14.5, 32.0, 1.5, 0.75, 0.95, "x"), (-9.5, 30.5, 0.2, 0.85, 1.0, "y"), (-28.5, 28.0, 0.9, 0.9, 1.1, "x")]
for k, (x, z, yaw, r, h, ax) in enumerate(PUK):
    A(f"fallen pukao {k + 1}", {**pukao_loft(r, h, knob=False, axis=ax, rough=0.06, seed=k), "at": [[x, r4(G - 0.1), z, yaw]]},
      about="the PUKAO that lie on the plaza, rolled together in front of the ahu, some on their sides" if k == 0 else None)
def lying_moai(name, H, W, Dd, place, t0=0.0, t1=1.0, sink=0.05, about=None):
    """a MOAI fallen face down: the body loft's own sections (BODY) laid along z (its crown at +z), the face to the ground,
    sunk `sink` x H into the turf; t0..t1 the part of it there is (the head alone, broken off at the neck)"""
    tc = (t0 + t1) / 2
    vc = .118 * Dd - sink
    secs = [{"s": r4((t - tc) * H), "u": 0, "v": r4(vc * H), "a": r4(a * H * W), "b": r4(b * H * Dd), "b2": r4(f * H * Dd), "n": n}
            for t, a, f, b, n in BODY if t0 - 1e-9 <= t <= t1 + 1e-9]
    A(name, {"type": "loft", "axis": "z", "sides": 12, "sections": secs, "at": [place]}, about=about)


lying_moai("fallen moai", 6.4, 1.04, 1.0, [r4(-L / 2 - 20.0), G, 9.0, 1.9], about="a MOAI still lying where it fell, face down in the turf, at the wing's end")
lying_moai("fallen moai 2", 5.4, 1.0, 1.0, [r4(L / 2 + 24.0), G, 8.0, -1.35])
lying_moai("broken head", 6.0, 1.0, 1.0, [r4(L / 2 + 13.0), G, 12.5, 2.6], t0=.545, sink=.03, about="a head broken off at the neck, face down")

# THE BOULDERS at the sea wall's foot: rounded basalt lumps the sea has rolled up against it
Rb = random.Random(7)
for k, (rx, ry, rz, n) in enumerate(((.75, .45, .6, 12), (.45, .3, .4, 14))):
    pl = []
    for _ in range(n):
        bx = Rb.uniform(-L / 2 - 4, L / 2 + 4); bz = Z0 - .35 - rz - Rb.uniform(0, 2.5)
        pl.append([r4(bx), r4(BG + ry * .45), r4(bz), r4(Rb.uniform(0, 3.1))])
    A(f"wall boulders{'' if k == 0 else ' 2'}", {**blob_loft(rx, ry, rz, sides=5), "at": pl},
      about="rounded basalt boulders rolled up against the sea wall's foot" if k == 0 else None)
TX, TZ = -58.0, 36.0
A("travelling moai base", box(3.4, 3.0, 0.7, [[TX, G, TZ, 0.4]]), about="the small ahu of the TRAVELLING MOAI by the entrance (it went to Osaka in 1982)")
D.comp("travelling moai", "components/moai", {"H": 4.6, "W": 1.05, "D": 1.0, "N": 1.0}, [[TX, r4(G + 0.7 - 0.05), TZ, 0.4]])

D.first(["plaza", "beach", "ahu"])
ABOUT = ("AHU TONGARIKI, Rapa Nui (x along the ahu, the moai looking +z inland, the sea at -z): the AHU, about 100 m long, its SEA WALL of great "
         "fitted basalt slabs, its paved RAMP of beach boulders falling inland to the plaza, its low WINGS going on along the shore; on it the "
         "FIFTEEN MOAI of Rano Raraku tuff, 5.6 to 8.7 m, each of its own build (the moai component: the long head, the heavy brow over the sunk "
         "eyes, the long hollowed nose, the pouting lips, the long ears, the arms and the long fingers over the belly), their backs to the sea; the "
         "second from the right wears his red PUKAO; more pukao lie on the plaza, fallen moai at the wings' ends, the travelling moai by the "
         "entrance. (code/tools/archgen/tongariki.py)")
SEA = {"pool": True, "hw": 130.0, "hd": 45.0, "w": 0, "depth": 4.0, "surface": -0.5, "z": r4(Z0 - 14.0 - 45.0),
       "shore": [[-130.0, 25.0], [-60.0, 45.0], [0.0, 45.0], [60.0, 43.0], [110.0, 30.0], [130.0, 10.0], [130.0, -45.0], [-130.0, -45.0]]}
D.write("assets/architecture/ahu-tongariki.json", name="Ahu Tongariki", about=ABOUT, params={"detail": 4}, era="1600-today", region="Polynesia",
        site={"moat": SEA})

MOAI_P = [n for n in D.parts if "moai" in n and "base" not in n and "fallen" not in n]
rules = [
    {"parts": ["pukao"] + [n for n in D.parts if n.startswith("fallen pukao")], "pattern": "stone/rock face", "palette": "red-sandstone", "_about": "red scoria from Puna Pau"},
    {"parts": MOAI_P + ["fallen moai", "fallen moai 2", "broken head"], "pattern": "stone/rock face", "palette": "rano-raraku",
     "_about": "the grey-brown lapilli tuff of Rano Raraku, weathered and lichen-spotted"},
    {"parts": ["plaza"], "pattern": "materials/grass", "palette": "lawn"},
    {"parts": [n for n in D.parts if n.startswith("sea wall")] + ["coping", "ahu ends", "front kerb", "ramp kerbs"], "pattern": "stone/granite",
     "palette": "basalt", "_about": "the dressed and fitted basalt"},
    {"parts": ["ahu", "wing north-east", "wing south-west", "travelling moai base"], "pattern": "stone/rubble", "palette": "basalt", "_about": "the ahu's rubble fill and its paving"},
    {"parts": ["ramp", "beach", "wall boulders", "wall boulders 2"], "pattern": "stone/pebbles", "palette": "basalt", "_about": "the poro: rounded beach boulders"},
    {"pattern": "stone/field rubble", "palette": "basalt"}]
write_json("assets/finishes/ahu-tongariki.json", {"name": "Ahu Tongariki", "building": "architecture/ahu-tongariki",
           "_about": "Ahu Tongariki (written by code/tools/archgen/tongariki.py): the moai's grey-brown tuff, the red scoria pukao, the dark basalt ahu and its poro, the turf.",
           "stone": {"color": "#6f665c", "accent": "#4f4842", "pat": "rubble"}, "rules": rules})
print("ahu-tongariki index", "added" if index_add(("Architecture", "architecture/ahu-tongariki"), ("Finishes", "finishes/ahu-tongariki"),
                                                  ("Architecture components", "architecture/components/moai")) else "unchanged")
