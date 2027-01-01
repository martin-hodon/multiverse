# THE KIZHI POGOST (Kizhi island, Lake Onega, Karelia): the two log churches and the bell tower inside their log fence,
# as they stand since the restorations (the Transfiguration's finished 2021). The Russian North's carpentry at its height:
# pine log frames (srub) notched at the corners, roofs of boards, and the domes clad in aspen shingles (lemekh) that
# weather from new gold to the silver-grey that shimmers in the lake's light.
#
# THE FRAME: OpenStreetMap's, unturned -- x EAST, z SOUTH (north is -z), metres from 62.0667 N, 35.2236 E shifted (OX, OZ)
# so the origin falls between the churches; y up from the turf (the pogost's knoll, ~4 m over the lake).
#
# THE CHURCH OF THE TRANSFIGURATION (1714; 37 m to the cross, plan 20 x 29 m; OSM way 79717101): the great octagon (vosmerik)
#   on its boulder footing, four two-stepped arms (prirub) on the cardinal faces, every step roofed by a BOCHKA -- a barrel
#   roof drawn up to a keel -- and on two smaller octagons stacked on the great one, eight and four bochkas more; on the
#   bochkas the domes, tier over tier, 22 in all: 8 on the arms (one on each step's bochka), 8 on the great octagon's
#   bochkas (the third tier, the larger), 4 on the middle octagon's (the fourth, the smallest), the great dome on the top
#   octagon and the small one over the altar apse on the east; the third tier's domes larger than the first two, the
#   fourth's the smallest (as the Kizhi museum's description gives them). The refectory (trapeznaya) on the west, lower,
#   under a hipped roof, its porch on the west.
# THE CHURCH OF THE INTERCESSION (1764; 27 m; 28 x 8 m; OSM 79717112): east to west the pentagonal altar, the square
#   church (chetverik) carrying an octagon crowned by a ring of eight small bochkas with eight domes round the ninth, the
#   great central dome on its drum; the long refectory under a gable roof, the porch at the west end.
# THE BELL TOWER (1862, 30 m; 6 x 6 m; OSM 79717103): the square log base, an octagon over it, the open bell chamber
#   (zvonnitsa) on eight posts, the octagonal tent (shatyor) with its flared skirt, a small onion and the cross.
# THE FENCE (ograda, ~300 m; OSM 1366762038): horizontal logs on a footing of boulders under a little plank roof, the main
#   gate on the east by the Intercession (a roofed gateway), a square corner tower with a hipped roof and spire on the
#   north-west.
# SOURCED: the plans' outlines and the buildings' places (OSM); heights 37 / 27 / 30 m, plans 20 x 29, 28 x 8, 6 x 6 m, the
#   fence's ~300 m, the arms, octagons and dome count (en.wikipedia Kizhi Pogost; buffaloah.com; museum texts). ESTIMATED:
#   every intermediate height (worked from photographs so the tops come out right), the octagons' widths (great 10 m across
#   the flats, then 6.6 and 4.6), the bochkas' rise, the domes' sizes, the fence's height (2.6 m with its footing).
# INSIDE (2026-12-22): the Transfiguration's REFECTORY wraps the church's west side on OSM's outline (13.1 m out from the
#   octagon's middle, 17 m across), its floor raised over the podklet to 1.8 m, under a three-slope roof leaning on the arms
#   (three sloped-top prisms hipped at the west corners), the west arm standing on its ceiling; before its west door the
#   PORCH on two flights (kryltso na dva vskhoda) from the north and south to a landing, under a gable and a bochka; the
#   NAVE inside the great octagon (an enclosure now) on the same floor, under its boarded nebo, the four-tier iconostasis
#   (wooden.iconostasis) before the altar arm. The arms' inner steps run in along the octagon's diagonal faces (no notches).
#   The Intercession: the high porch (seni) with its stair inside, the long refectory and the church (chetverik) on one
#   floor, its ceiling, its iconostasis; the chetverik lower (7.8 m) and the octagon taller, its head flared out (poval).
# ROUND 2 (critic): the summit onion ~1.5x the tier ones on a drum ~0.9x its height, the top octagon taller to keep the cross
#   at 37.3 m; the Intercession's ninth onion ~1.45x the ring's on a tall drum, its bulb wholly above them; windows with plank
#   nalichniki (sill, head) and mica panes; footings .15 proud; logs weathered grey (palette kizhi-log-grey); the fence's cap
#   low (.15 rise), gate and wicket roofs steep and shingled; the iconostases' icons gold grounds with coloured figures,
#   the royal doors gilded under an arched head.
# NOT BUILT: the bell tower's inside (antechamber, stair, store), the galleries' carved posts, the cemetery's crosses, the
#   small window frames, the fence's wickets (east and north).
#
# Writes assets/architecture/kizhi.json and assets/finishes/kizhi.json, and (under the lock every generator takes,
# /home/martin/store/apps/multiverse/temp/index.lock) adds both to assets/index.json (Architecture, Finishes) if they are not there.
#     python3 code/tools/archgen/kizhi.py
import os, json, math, sys, fcntl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, ROOT, op, FLAT, line_wall
from stairs import top_flight
from shapes import onion_height
from wooden import log_frame, bochka, shingle_onion, log_fence, tent, iconostasis

D = Doc(); add = D.add
OX, OZ = 7.0, -95.0
def P(x, z): return (r4(x - OX), r4(z - OZ))
PI, Q = math.pi, math.pi / 2
C8 = math.cos(PI / 8)
def oct_plan(flat): return {"sides": 8, "radius": r4(flat / C8)}
def polar(c, r, ang):
    """the point r out from c toward the bearing `ang` (the placement yaw that turns local +z there)"""
    return (r4(c[0] + r * math.sin(ang)), r4(c[1] + r * math.cos(ang)))
LOGS, ROOFS, ONIONS, DRUMS, CROSSES, BOARDS, STONE, DARK, GALLERY = [], [], [], [], [], [], [], [], []
_bochka = bochka
def bochka(add_, name, *a, **kw):
    """(every bochka here with its ridge board)"""
    r = _bochka(add_, name, *a, ridge=.12, **kw); BOARDS.append(name + " ridges"); return r
def onions(name, places, a, drum_h, **kw):
    tip = shingle_onion(add, name, places, a, drum_h, **kw)
    ONIONS.append(name + " onions"); DRUMS.extend([name + " drums", name + " collars"])
    CROSSES.extend([name + s for s in (" crosses", " cross bars", " cross titles", " cross feet")])
    return tip
def frame(name, plan, H, places, **kw):
    a, b = log_frame(add, name, plan, H, places, **kw)
    LOGS.append(a)
    if b: LOGS.append(b)
def windows(name, places, w=.7, h=.95):
    """small windows: dark panes in light board frames, on the faces at (x, y, z, yaw) (yaw: the face's outward normal)"""
    # (the nalichnik: plank surround standing .12 proud of the logs, a sill board under it and a head board over it; the pane
    #  of mica behind, dark blue-grey)
    add(name + " frames", {"type": "box", "width": r4(w + .24), "length": .28, "height": r4(h + .24), "at": [[p[0], r4(p[1] - .12), p[2], p[3]] for p in places]})
    add(name + " sills", {"type": "box", "width": r4(w + .5), "length": .34, "height": .07, "at": [[p[0], r4(p[1] - .19), p[2], p[3]] for p in places]})
    add(name + " heads", {"type": "box", "width": r4(w + .56), "length": .34, "height": .12, "at": [[p[0], r4(p[1] + h + .12), p[2], p[3]] for p in places]})
    add(name, {"type": "box", "width": w, "length": .3, "height": h, "at": [[p[0], p[1], p[2], p[3]] for p in places]})
    BOARDS.extend([name + " frames", name + " sills", name + " heads"]); DARK.append(name)
def face_pt(c, flat, ang, y, off=0.0):
    x, z = polar(c, flat + .02, ang); return [r4(x + off * math.cos(ang)), r4(y), r4(z - off * math.sin(ang)), r4(ang)]

FOOT = 0.6                                             # the boulder footing the frames stand on
# ============================================================ THE TRANSFIGURATION
T = P(-6.3, -116.7)
F0, H0 = 5.0, 15.0                                     # the great octagon: across its flats / 2, its walls' top
F1, H1 = 3.3, 21.0                                     # the middle octagon
F2, H2 = 2.3, 27.25                                     # the top octagon: tall, carrying the summit dome to 37 m
AW = 6.4                                               # the arms' width
A_IN, A_MID, A_OUT = F0, 7.6, 10.0                    # the arms' steps: from the octagon to the step, to the end
H_IN, H_OUT = 11.2, 8.6                                # their walls' tops
BR = 3.4                                               # the arms' bochkas' rise
ARMS = (("east", Q), ("south", 0.0), ("west", -Q), ("north", PI))
add("transfiguration footing", {"type": "prism", "plan": oct_plan(F0 + .15), "height": FOOT, "flatRoof": True, "at": [[T[0], 0, T[1], 0]],
                                "_about": "the footing of boulders under the frames"})
add("arm footings", {"type": "box", "width": r4(AW + .3), "length": r4(A_OUT - F0 + .15), "height": FOOT,
                     "at": [list(polar(T, (F0 + A_OUT + .15) / 2, ang))[:1] + [0] + list(polar(T, (F0 + A_OUT + .15) / 2, ang))[1:] + [r4(ang)] for nm, ang in ARMS if nm != "west"]})
STONE.append("arm footings")
STONE.append("transfiguration footing")
# THE NAVE: the great octagon is walls (an enclosure), the floor raised over the podklet to FLOOR, the door on its west face
# from the refectory; over the nave the "sky" (nebo) closes it at NEBO, solid from there to the walls' head so the octagons
# above stand on it
FLOOR, NEBO = 1.8, 9.4
frame("great octagon", oct_plan(F0), H0 - FOOT, [(T[0], FOOT, T[1], 0)], solid=False, t=.35,
      faces={"5": [op(0, 1.4, FLOOR - FOOT, FLOOR - FOOT + 2.2, FLAT, glass=False)]}, openings=[],
      about="the great octagon (vosmerik): pine logs notched at the corners, 10 m across; its walls the nave's, the door on the west from the refectory")
add("nave floor", {"type": "prism", "plan": oct_plan(F0 - .3), "height": r4(FLOOR - FOOT), "walked": True, "at": [[T[0], FOOT, T[1], 0]],
                   "_about": "the nave's plank floor over the podklet"})
add("nave sky", {"type": "prism", "plan": oct_plan(F0 - .3), "height": r4(H0 - NEBO), "flatRoof": True, "at": [[T[0], NEBO, T[1], 0]],
                 "_about": "the nebo: the nave's boarded 'sky' over the iconostasis (and the solid of the frame above it, which the octagons stand on)"})
BOARDS += ["nave floor", "nave sky"]
frame("middle octagon", oct_plan(F1), H1 - H0, [(T[0], H0, T[1], 0)], about="the middle octagon, standing on the great one")
frame("top octagon", oct_plan(F2), H2 - H1, [(T[0], H1, T[1], 0)], about="the top octagon under the great dome")
# THE ARMS (prirub): the inner step's plan runs in along the octagon's diagonal faces to its cardinal face, so the arm and the
# octagon close with no notch between them; local +z out from the centre
T8 = math.tan(PI / 8)
ZD = F0 * (1 + T8) - AW / 2                            # where the arm's side meets the octagon's diagonal face
ARM_IN = {"points": [[-AW / 2, r4(ZD - .1)], [r4(-F0 * T8), r4(F0 - .1)], [r4(F0 * T8), r4(F0 - .1)], [AW / 2, r4(ZD - .1)], [AW / 2, r4(A_MID + .1)], [-AW / 2, r4(A_MID + .1)]]}
RX0, RX1, RZ = -13.1, -AW / 2, 8.5                     # THE REFECTORY round the west arm (OSM: 13.1 m west of the octagon's middle, 17 m across)
RH = 5.0                                               # its walls' head; its ceiling under it, the west arm standing on that
for nm, ang in ARMS:
    y0 = RH if nm == "west" else FOOT
    frame(f"{nm} arm", ARM_IN, H_IN - y0, [(T[0], y0, T[1], ang)], skip=(0, 1, 2, 3),
          about=f"the {nm} arm's inner, taller step (prirub), fitted to the octagon's faces" + (" -- standing on the refectory, which wraps it" if nm == "west" else ""))
    co = polar(T, (A_MID + A_OUT) / 2, ang)
    if nm == "east":   # the altar arm: its end three-sided (the pentagonal prirub)
        L = A_OUT - A_MID; pl = {"points": [[-AW / 2, -L / 2], [AW / 2, -L / 2], [AW / 2, r4(L / 2 - 1.4)], [r4(AW / 2 - 1.6), L / 2],
                                            [r4(-AW / 2 + 1.6), L / 2], [-AW / 2, r4(L / 2 - 1.4)]]}
        frame(f"{nm} arm step", pl, H_OUT - FOOT, [(co[0], FOOT, co[1], ang)], skip=(0, 1), about="the altar arm's outer step: pentagonal, its end three-sided")
    else:
        frame(f"{nm} arm step", {"rect": [AW, r4(A_OUT - A_MID)]}, H_OUT - y0, [(co[0], y0, co[1], ang)], skip=(0, 1),
              about=f"the {nm} arm's outer, lower step")
# the bochkas: on each arm's two steps, on the great octagon's eight faces, on the middle one's four
ba = AW / 2 + .2
pin_ = [polar(T, A_IN - .2, ang) + (ang,) for _, ang in ARMS]
pout = [polar(T, A_MID - .1, ang) + (ang,) for _, ang in ARMS]
bochka(add, "arm bochkas", [(x, H_IN, z, a) for x, z, a in pin_], ba, A_MID - A_IN + .55, BR, about="the arms' upper bochkas: barrel roofs drawn up to a keel")
bochka(add, "arm step bochkas", [(x, H_OUT, z, a) for x, z, a in pout], ba, A_OUT - A_MID + .45, BR, about="the arms' lower bochkas")
G8 = [k * PI / 4 for k in range(8)]
B0a, B0r = F0 * math.tan(PI / 8) + .15, 3.4
bochka(add, "octagon bochkas", [polar(T, F1 - .5, g)[:1] + (H0,) + polar(T, F1 - .5, g)[1:] + (g,) for g in G8], B0a, F0 - F1 + .5 + .4, B0r,
       about="the great octagon's eight bochkas, one over each face, crowding round the middle octagon")
B1a, B1r = F1 * math.tan(PI / 8) + .25, 2.5
bochka(add, "middle bochkas", [polar(T, F2 - .3, g)[:1] + (H1,) + polar(T, F2 - .3, g)[1:] + (g,) for _, g in ARMS], B1a, F1 - F2 + .3 + .35, B1r,
       about="the middle octagon's four bochkas, on its cardinal faces")
ROOFS += ["arm bochkas", "arm step bochkas", "octagon bochkas", "middle bochkas"]
add("middle octagon roof", {"type": "dome", "radius": r4(F1 / C8 + .3), "thickness": 0, "sides": 8, "head": {"profile": "trigonal", "rise": 1.4}, "at": [[T[0], H1, T[1], 0]],
                            "_about": "the boards between the middle octagon's bochkas"})
add("top octagon roof", {"type": "dome", "radius": r4(F2 / C8 + .35), "thickness": 0, "sides": 8, "head": {"profile": "trigonal", "rise": 1.2}, "at": [[T[0], H2, T[1], 0]],
                         "_about": "the low roof of the top octagon round the great dome's drum"})
ROOFS += ["middle octagon roof", "top octagon roof"]
# THE DOMES (22): each on its bochka's ridge (the drum's foot a little into the keel)
def ridge(c, r0, L, y, rise, ang, at=.5):
    x, z = polar(c, r0 + L * at, ang); return (x, r4(y + rise - .25), z, ang + Q)
onions("arm step domes", [ridge(T, A_MID - .1, A_OUT - A_MID + .45, H_OUT, BR, ang, .55) for _, ang in ARMS], .6, 1.6, bulge=1.5, neck=1.3, drum_r=.52,
       about="the first tier: a dome on each arm's lower bochka")
onions("arm domes", [ridge(T, A_IN - .2, A_MID - A_IN + .55, H_IN, BR, ang, .6) for _, ang in ARMS], .58, 1.7, bulge=1.5, neck=1.3, drum_r=.5,
       about="the second tier: on the arms' upper bochkas, a little smaller")
onions("octagon domes", [ridge(T, F1 - .5, F0 - F1 + .9, H0, B0r, g, .68) for g in G8], .76, 1.9, bulge=1.5, neck=1.3, drum_r=.66,
       about="the third tier: the great octagon's eight domes, the larger ones")
onions("middle domes", [ridge(T, F2 - .3, F1 - F2 + .65, H1, B1r, g, .62) for _, g in ARMS], .52, 1.6, bulge=1.5, neck=1.3, drum_r=.45,
       about="the fourth tier: the middle octagon's four, the smallest")
GD = H2 + .55
add("great drum base", {"type": "column", "radius": 1.2, "height": .6, "sides": 16, "at": [[T[0], r4(H2 + .2), T[1], 0]]})
DRUMS.append("great drum base")
tipT = onions("great dome", [(T[0], GD, T[1], Q)], 1.2, 3.0, bulge=1.45, neck=1.15, drum_r=1.0, cross_h=2.6,
              about="the great dome on the top octagon, 37 m to its cross")
# THE ALTAR APSE beyond the east arm, low, its own small bochka and the 22nd dome
AP = polar(T, A_OUT + 1.3, Q)
frame("altar apse", {"points": [[-2.2, -1.4], [2.2, -1.4], [2.2, .2], [1.0, 1.4], [-1.0, 1.4], [-2.2, .2]]}, 6.4 - FOOT, [(AP[0], FOOT, AP[1], Q)], skip=(0, 1),
      about="the altar apse at the east end, its end three-sided")
add("apse footing", {"type": "prism", "plan": {"rect": [4.7, 3.0]}, "height": FOOT, "flatRoof": True, "at": [[AP[0], 0, AP[1], Q]]}); STONE.append("apse footing")
bochka(add, "apse bochka", [polar(T, A_OUT - .3, Q)[:1] + (6.4,) + polar(T, A_OUT - .3, Q)[1:] + (Q,)], 2.4, 3.1, 2.2, about="the apse's low bochka")
ROOFS.append("apse bochka")
onions("apse dome", [ridge(T, A_OUT - .3, 3.1, 6.4, 2.2, Q, .55)], .45, 1.4, bulge=1.5, drum_r=.4, about="the 22nd dome, the small one over the altar")
# THE REFECTORY (trapeznaya) wraps the church's west side: from the north and south arms' west faces out 13.1 m from the
# octagon's middle and 17 m across (OSM's outline), its floor at the nave's, under a three-slope roof (west, north, south)
# leaning on the arms -- a lean-to swept round the U, the west arm rising through it from the refectory's ceiling. Before its
# west door the PORCH (kryltso) on two flights, from the north and the south up to a landing, under a gable and a bochka.
def W(lx, lz): return (r4(T[0] + lx), r4(T[1] + lz))
def Wp(pts): return [list(W(x, z)) for x, z in pts]
REF_OUT = [(RX0, -RZ), (RX1, -RZ), (RX1, -ZD), (-F0, -F0 * T8), (-F0, F0 * T8), (RX1, ZD), (RX1, RZ), (RX0, RZ)]
add("refectory footing", {"type": "prism", "plan": {"points": Wp([(RX0 - .15, -RZ - .15), (RX1, -RZ - .15), (RX1, -ZD), (-F0, -F0 * T8), (-F0, F0 * T8), (RX1, ZD),
                                                               (RX1, RZ + .15), (RX0 - .15, RZ + .15)])}, "height": FOOT, "flatRoof": True, "at": [[0, 0, 0, 0]]})
STONE.append("refectory footing")
add("refectory floor", {"type": "prism", "plan": {"points": Wp([(RX0 + .3, -RZ + .3), (RX1, -RZ + .3), (RX1, -ZD), (-F0, -F0 * T8), (-F0, F0 * T8), (RX1, ZD),
                                                             (RX1, RZ - .3), (RX0 + .3, RZ - .3)])}, "height": r4(FLOOR - FOOT), "walked": True, "at": [[0, FOOT, 0, 0]],
                        "_about": "the refectory's plank floor, level with the nave's"})
add("refectory ceiling", {"type": "prism", "plan": {"points": Wp(REF_OUT)}, "height": .25, "flatRoof": True, "at": [[0, r4(RH - .25), 0, 0]],
                          "_about": "its boarded ceiling, on which the west arm stands"})
BOARDS += ["refectory floor", "refectory ceiling"]
FL = FLOOR - FOOT
def win(at): return op(at, .7, FL + 1.0, FL + 1.9, FLAT)
line_wall(add, "refectory north wall", W(RX0, -RZ + .15), W(RX1, -RZ + .15), .3, FOOT, RH - .25 - FOOT, [{"openings": [win(-3.2), win(0), win(3.2)]}],
          _about="the refectory's log walls, windows in a row")
line_wall(add, "refectory south wall", W(RX1, RZ - .15), W(RX0, RZ - .15), .3, FOOT, RH - .25 - FOOT, [{"openings": [win(-3.2), win(0), win(3.2)]}])
line_wall(add, "refectory west wall", W(RX0 + .15, RZ - .3), W(RX0 + .15, -RZ + .3), .3, FOOT, RH - .25 - FOOT,
          [{"openings": [win(-5.0), op(0, 1.4, FL, FL + 2.2, FLAT, glass=False), win(5.0)]}])
add("refectory log ends", {"type": "box", "width": .34, "length": .34, "height": r4(RH - FOOT), "at": [list(W(RX0 - .06, s * (RZ + .06)))[:1] + [FOOT] + [W(RX0 - .06, s * (RZ + .06))[1], r4(PI / 4)] for s in (-1, 1)]})
LOGS += ["refectory north wall", "refectory south wall", "refectory west wall", "refectory log ends"]
RO, RWI, RR = .55, RZ - AW / 2, 2.6                    # the roof: eave out, run in from the wall line (the north leg's inner edge on the arm's line), rise
# three facets, each a prism whose top is the slope's plane (`slope`), meeting on the hip lines at the west corners; solid down
# to the eave's soffit (the attic filled), the inner edges against the arms
KR, E0, ET = RR / (RO + RWI), RH - .1, .22           # the slope, the soffit's level, the board's depth at the eave
xe, ze, xi = RX0 - RO, RZ + RO, RX0 - RO + (RO + RWI)    # the eave lines, the west facet's inner edge
for nm, pts, sx, sz, ref in (("north", [(xe, -ze), (RX1, -ze), (RX1, -AW / 2), (xi, -AW / 2)], 0, KR, -ze),
                             ("south", [(xe, ze), (xi, AW / 2), (RX1, AW / 2), (RX1, ze)], 0, -KR, ze),
                             ("west", [(xe, -ze), (xi, -AW / 2), (xi, AW / 2), (xe, ze)], KR, 0, xe)):
    w0 = W(0, 0)                                       # (the plan in the church's frame, placed at its middle)
    off = ET - (sx * ref + sz * ref)                   # the top's height over the soffit at the frame's origin
    add(f"refectory roof {nm}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in pts]}, "height": r4(off), "slope": [r4(sx), r4(sz)],
                                 "at": [[w0[0], r4(E0), w0[1], 0]], **({"_about": "the three-slope board roof: a facet over each of the refectory's sides, hipped "
                                                                       "at the west corners, leaning on the arms"} if nm == "north" else {})})
    ROOFS.append(f"refectory roof {nm}")

# the porch: a landing at the floor's level before the west door, a flight up to it from the north and from the south
PH = 4.1
add("porch landing", {"type": "box", "width": 2.6, "length": 3.4, "height": FLOOR, "walked": True, "at": [list(W(RX0 - 1.3, 0))[:1] + [0, W(0, 0)[1], 0]],
                      "_about": "the porch's landing before the refectory's west door"})
for nm, z, d in (("north", -1.7, "+z"), ("south", 1.7, "-z")):
    fd, FLEN = top_flight(W(RX0 - 1.25, 0)[0], W(0, z)[1], d, 0, FLOOR, 1.5, about=f"the porch's {nm} flight up along the refectory's west wall")
    add(f"porch {nm} flight", fd); BOARDS.append(f"porch {nm} flight")
add("porch parapet", {"type": "box", "width": .12, "length": 3.4, "height": 1.0, "at": [list(W(RX0 - 2.54, 0))[:1] + [FLOOR, W(0, 0)[1], 0]],
                      "_about": "the landing's boarded parapet"})
add("porch sides high", {"type": "box", "width": .12, "length": r4(FLEN / 2), "height": r4(FLOOR + 1.0),
                         "at": [list(W(RX0 - 2.06, s * (1.7 + FLEN / 4)))[:1] + [0, W(0, s * (1.7 + FLEN / 4))[1], 0] for s in (-1, 1)],
                         "_about": "the flights' boarded sides, stepping down with them"})
add("porch sides low", {"type": "box", "width": .12, "length": r4(FLEN / 2), "height": r4(FLOOR / 2 + 1.0),
                        "at": [list(W(RX0 - 2.06, s * (1.7 + FLEN * 3 / 4)))[:1] + [0, W(0, s * (1.7 + FLEN * 3 / 4))[1], 0] for s in (-1, 1)]})
add("porch posts", {"type": "column", "radius": .14, "height": PH, "sides": 8, "at": [list(W(RX0 - 2.5, z))[:1] + [0, W(0, z)[1], 0] for z in (-1.7 - FLEN, -1.7, 1.7, 1.7 + FLEN)],
                    "_about": "the porch's posts"})
add("porch roof", {"type": "roof", "form": "gable", "width": 3.3, "length": r4(2 * (1.7 + FLEN) + .6), "pitch": 34, "overhang": .3,
                   "at": [list(W(RX0 - 1.25, 0))[:1] + [PH, W(0, 0)[1], 0]], "_about": "the porch's gable over both flights"})
bochka(add, "porch bochka", [W(RX0 + .1, 0)[:1] + (PH,) + W(0, 0)[1:] + (-Q,)], 1.8, 3.1, 1.9, about="the bochka over the landing, its keel to the west")
GALLERY += ["porch posts", "porch parapet", "porch sides high", "porch sides low"]; BOARDS.append("porch landing"); ROOFS += ["porch roof", "porch bochka"]
# THE ICONOSTASIS before the nave's east face: four tiers of icons in a gilt frame, the royal doors in the middle
ICO = iconostasis(add, "transfiguration iconostasis", (r4(T[0] + F0 - .35 - .35), FLOOR, T[1], -Q), 6.0, NEBO - FLOOR - .5, tiers=4,
                  about="the iconostasis: four tiers of icons (102 in the real one) in a carved, gilded frame, the royal doors in the middle")
# the windows: two rows on the great octagon's diagonal faces (the west ones' lower row under the refectory), one in each arm's end
# and sides (not where the refectory's roof is)
wins = [face_pt(T, F0, g + PI / 4, y) for g in G8[::2] for y in (4.6, 9.6) if not (y < 5 and math.sin(g + PI / 4) < 0)]
wins += [face_pt(polar(T, (A_MID + A_OUT) / 2, ang), (A_OUT - A_MID) / 2, ang, 5.6) for nm, ang in ARMS if nm not in ("east", "west")]
wins += [face_pt(polar(T, (A_IN + A_MID) / 2, ang), AW / 2, ang + s * Q, 5.0 if nm != "west" else 9.4) for nm, ang in ARMS for s in (-1, 1)
         if not (nm != "west" and math.sin(ang + s * Q) < -.9)]
windows("transfiguration windows", wins)
wins = [face_pt(T, F1, g, 17.4) for g in G8[1::2]]
windows("octagon windows", wins, w=.5, h=.7)

# ============================================================ THE INTERCESSION (the winter church)
IZ = P(0, -73.3)[1]
IX = lambda x: P(x, 0)[0]
IW = 8.4
CUBE = (IX(13.0), IZ); CW, CH = 9.0, 7.8
IR = (IX(2.0), IZ); IRL = 13.0
IP = (IX(-7.2), IZ)
IA = (IX(19.4), IZ)
IAP = [[-2.6, -2.0], [2.6, -2.0], [2.6, .3], [1.2, 1.7], [-1.2, 1.7], [-2.6, .3]]
# the footing of boulders under each frame, standing .15 proud of its logs
add("intercession footing", {"type": "prism", "plan": {"rect": [r4(CW + .3), r4(CW + .3)]}, "height": FOOT, "flatRoof": True,
                             "at": [[CUBE[0], 0, CUBE[1], 0]], "_about": "the footings of boulders, a hand's breadth proud of the logs"})
add("intercession refectory footing", {"type": "prism", "plan": {"rect": [r4(IRL + .3), r4(IW + .3)]}, "height": FOOT, "flatRoof": True, "at": [[IR[0], 0, IR[1], 0]]})
add("intercession porch footing", {"type": "prism", "plan": {"rect": [5.7, 6.3]}, "height": FOOT, "flatRoof": True, "at": [[IP[0], 0, IP[1], 0]]})
add("intercession altar footing", {"type": "prism", "plan": {"points": [[r4(x * 1.06), r4(z * 1.08 + (.15 if z < 0 else 0))] for x, z in IAP]}, "height": FOOT, "flatRoof": True,
                                   "at": [[IA[0], 0, IA[1], Q]]})
STONE += ["intercession refectory footing", "intercession porch footing", "intercession altar footing"]
STONE.append("intercession footing")
# inside: the porch's stair up to the refectory's floor, the refectory and the church on one level (FLOOR), the church's
# ceiling under the octagon (solid above it: the octagon stands on it), the iconostasis before the altar's wall
frame("intercession", {"rect": [CW, CW]}, CH - FOOT, [(CUBE[0], FOOT, CUBE[1], 0)], solid=False, t=.3,
      faces={"3": [op(0, 1.4, FL, FL + 2.2, FLAT, glass=False)]}, openings=[], about="the Intercession's square church (chetverik), its door from the refectory")
ICEIL = 6.6
add("intercession floor", {"type": "prism", "plan": {"rect": [r4(CW - .5), r4(CW - .5)]}, "height": r4(FL), "walked": True, "at": [[CUBE[0], FOOT, CUBE[1], 0]]})
add("intercession ceiling", {"type": "prism", "plan": {"rect": [r4(CW - .5), r4(CW - .5)]}, "height": r4(CH - ICEIL), "flatRoof": True, "at": [[CUBE[0], ICEIL, CUBE[1], 0]],
                             "_about": "the church's boarded ceiling (and the frame's solid over it, the octagon's footing)"})
BOARDS += ["intercession floor", "intercession ceiling"]
ICO2 = iconostasis(add, "intercession iconostasis", (r4(CUBE[0] + CW / 2 - .3 - .3), FLOOR, CUBE[1], -Q), 7.0, ICEIL - FLOOR - .3, tiers=4,
                   about="the iconostasis (rebuilt in the 1950s): four tiers before the altar")
IF1, IH1 = 3.7, 15.2
frame("intercession octagon", oct_plan(IF1), IH1 - CH, [(CUBE[0], CH, CUBE[1], 0)], about="the octagon on the square")
add("intercession shoulders", {"type": "roof", "form": "hip", "width": r4(CW + .2), "length": r4(CW + .2), "pitch": 28, "overhang": .6, "at": [[CUBE[0], CH, CUBE[1], 0]],
                               "_about": "the boards round the octagon's foot, falling to the square's eaves"})
ROOFS.append("intercession shoulders")
# the crown: eight small bochkas round the octagon's head, a dome on each, the ninth on the drum in their midst
add("intercession poval", {"type": "prism", "plan": oct_plan(IF1 + .45), "height": 1.3, "flatRoof": True, "batter": {"out": -.45, "power": 1.0},
                           "at": [[CUBE[0], r4(IH1 - 1.3), CUBE[1], 0]], "_about": "the povál: the octagon's head flared out under the crown, logs corbelled out"})
LOGS.append("intercession poval")
ICr, ICa = 1.9, IF1 * math.tan(PI / 8) + .2
bochka(add, "crown bochkas", [polar(CUBE, IF1 - 1.6, g)[:1] + (IH1,) + polar(CUBE, IF1 - 1.6, g)[1:] + (g,) for g in G8], ICa, 1.6 + .45, ICr,
       about="the crown: eight small bochkas round the octagon's head")
ROOFS.append("crown bochkas")
onions("crown domes", [ridge(CUBE, IF1 - 1.6, 2.05, IH1, ICr, g, .6) for g in G8], .6, 1.6, bulge=1.5, drum_r=.52, about="the eight domes of the crown")
# the ninth: ~1.45x the ring's onions, on a tall drum rising out of the crown so its bulb stands wholly over theirs
RING_TIP = IH1 + ICr - .25 + 1.6 + onion_height(.6, 1.5, 1.15)
onions("intercession dome", [(CUBE[0], IH1, CUBE[1], Q)], .9, r4(RING_TIP - IH1 + .15), bulge=1.45, neck=1.15, drum_r=.8, cross_h=2.2,
       about="the ninth, the central dome, on its tall drum out of the crown")
# the altar on the east (pentagonal), the refectory and the porch on the west
frame("intercession altar", {"points": IAP}, 6.6 - FOOT, [(IA[0], FOOT, IA[1], Q)], skip=(0, 1),
      about="the pentagonal altar on the east")
bochka(add, "altar bochka", [(r4(IA[0] - 2.0), 6.6, IA[1], Q)], 2.85, 4.1, 2.4, about="its bochka, without a dome")
ROOFS.append("altar bochka")
frame("intercession refectory", {"rect": [IRL, IW]}, 6.8 - FOOT, [(IR[0], FOOT, IR[1], 0)], skip=(1, 2), solid=False, t=.3,
      faces={"3": [op(0, 1.4, FL, FL + 2.2, FLAT, glass=False)], "1": [op(0, 1.4, FL, FL + 2.2, FLAT, glass=False)]}, openings=[],
      about="the long refectory, the winter church's warm hall: a door from the porch, one into the church")
add("intercession refectory floor", {"type": "prism", "plan": {"rect": [r4(IRL - .5), r4(IW - .5)]}, "height": r4(FL), "walked": True, "at": [[IR[0], FOOT, IR[1], 0]]})
BOARDS.append("intercession refectory floor")
add("intercession refectory roof", {"type": "roof", "form": "gable", "width": IW, "length": IRL, "pitch": 38, "overhang": .6, "at": [[IR[0], 6.8, IR[1], Q]]})
frame("intercession porch", {"rect": [5.4, 6.0]}, 5.2 - FOOT, [(IP[0], FOOT, IP[1], 0)], skip=(1, 2), solid=False, t=.3,
      faces={"3": [op(0, 1.4, 0, 2.3, FLAT, glass=False)], "1": [op(0, 1.4, FL, FL + 2.2, FLAT, glass=False)]}, openings=[],
      about="the high porch (seni) at the west end: its door at the ground, its stair inside up to the refectory's floor")
fd, _ = top_flight(r4(IP[0] + 1.4), IP[1], "+x", FOOT, FLOOR, 1.6, run=.27, rise=.2, about="the porch's stair up to the refectory's door")
add("intercession porch stair", fd)
add("intercession porch floor", {"type": "box", "width": 4.8, "length": 5.4, "height": .04, "walked": True, "at": [[IP[0], FOOT, IP[1], 0]]})
add("intercession porch landing", {"type": "box", "width": 1.1, "length": 2.0, "height": FLOOR, "walked": True, "at": [[r4(IP[0] + 1.4 + .55), 0, IP[1], 0]]})
fd, _ = top_flight(r4(IP[0] - 2.85), IP[1], "+x", 0, FOOT, 1.8, about="the steps up to the porch's door")
add("intercession porch steps", fd)
BOARDS += ["intercession porch floor", "intercession porch stair", "intercession porch landing", "intercession porch steps"]
add("intercession porch roof", {"type": "roof", "form": "gable", "width": 6.0, "length": 5.4, "pitch": 42, "overhang": .5, "at": [[IP[0], 5.2, IP[1], Q]]})
ROOFS += ["intercession refectory roof", "intercession porch roof"]
wins = [face_pt(IR, IW / 2, s * PI, 3.0, o) for s in (0, 1) for o in (-4.0, -1.3, 1.3, 4.0)]
wins += [face_pt(CUBE, CW / 2, s * PI, y, o) for s in (0, 1) for o in (-2.0, 2.0) for y in (3.2, 5.6)]
wins += [face_pt(CUBE, IF1, g, 11.0) for g in G8[::2]]
windows("intercession windows", wins)

# ============================================================ THE BELL TOWER
BT = P(-16.1, -90.5)
BW, BH = 5.6, 11.6
add("belfry footing", {"type": "prism", "plan": {"rect": [5.9, 5.9]}, "height": FOOT, "flatRoof": True, "at": [[BT[0], 0, BT[1], 0]]}); STONE.append("belfry footing")
frame("belfry", {"rect": [BW, BW]}, BH - FOOT, [(BT[0], FOOT, BT[1], 0)], about="the bell tower's square log base")
BF, BOH = 2.5, 14.8
add("belfry shoulders", {"type": "roof", "form": "hip", "width": r4(BW + .1), "length": r4(BW + .1), "pitch": 30, "overhang": .5, "at": [[BT[0], BH, BT[1], 0]]})
frame("belfry octagon", oct_plan(BF), BOH - BH, [(BT[0], BH, BT[1], 0)], about="the octagon over it")
ZH = 3.6                                               # the bell chamber
add("bell chamber posts", {"type": "column", "radius": .2, "height": ZH, "sides": 8,
                           "at": [[r4(BT[0] + BF / C8 * .93 * math.sin((k + .5) * PI / 4)), BOH, r4(BT[1] + BF / C8 * .93 * math.cos((k + .5) * PI / 4)), 0] for k in range(8)],
                           "_about": "the open bell chamber (zvonnitsa) on its eight posts"})
add("bell chamber rail", {"type": "prism", "plan": {"sides": 8, "radius": r4(BF / C8), "well": {"sides": 8, "radius": r4(BF / C8 - .25)}}, "height": 1.0,
                          "at": [[BT[0], BOH, BT[1], 0]]})
add("bell chamber head", {"type": "prism", "plan": oct_plan(BF + .1), "height": .45, "flatRoof": True, "at": [[BT[0], BOH + ZH, BT[1], 0]]})
add("bell beam", {"type": "box", "width": r4(BF * 2), "length": .2, "height": .2, "at": [[BT[0], r4(BOH + ZH - .2), BT[1], 0]]})
BELL_Y = r4(BOH + ZH - .2 - .55 * 1.8)
add("bells", {"type": "dome", "radius": .55, "thickness": 0, "sides": 12, "head": {"profile": "bell", "waist": .6, "lift": 1.2},
              "at": [[BT[0], BELL_Y, BT[1], 0], [r4(BT[0] + 1.0), BELL_Y, BT[1], 0], [r4(BT[0] - 1.0), BELL_Y, BT[1], 0]], "_about": "the bells, hung from the beam"})
GALLERY += ["bell chamber posts", "bell chamber rail", "bell chamber head", "bell beam"]
TY = BOH + ZH + .45
ttip = tent(add, "belfry tent", (BT[0], TY, BT[1]), BF / C8 + .2, 9.0, skirt=1.0, skirt_rise=.8, about="the octagonal tent (shatyor), its foot flared")
ROOFS += ["belfry tent", "belfry tent skirt", "belfry shoulders"]
onions("belfry dome", [(BT[0], r4(ttip - 1.2), BT[1], Q)], .55, .8, cross_h=1.4, about="the small onion and cross on the tent")

# ============================================================ THE FENCE
RING = [P(x, z) for x, z in [(-21.8, -58.8), (6.4, -44.4), (10.7, -41.8), (46.2, -45.4), (47.2, -56.3), (2.4, -147.4), (-32.4, -143.3), (-33.2, -78.2),
                              (-30.3, -72.4)]]
# open at the east gate: run from its south post round to its north post
GA, GB = P(46.2, -45.4), P(47.2, -56.3)
GM = ((GA[0] + GB[0]) / 2, (GA[1] + GB[1]) / 2); GL = math.dist(GA, GB); GE = ((GB[0] - GA[0]) / GL, (GB[1] - GA[1]) / GL)
GW = 4.2
g1 = (r4(GM[0] - GE[0] * GW / 2), r4(GM[1] - GE[1] * GW / 2)); g2 = (r4(GM[0] + GE[0] * GW / 2), r4(GM[1] + GE[1] * GW / 2))
def dense(pts, step=6.0):
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out + [pts[-1]]
# the north wicket (Wikipedia: wickets on the east and north) halfway along the north run: the fence in two runs either side
WK = ((RING[5][0] + RING[6][0]) / 2, (RING[5][1] + RING[6][1]) / 2); WL = math.dist(RING[5], RING[6])
WE = ((RING[6][0] - RING[5][0]) / WL, (RING[6][1] - RING[5][1]) / WL); WW = 1.6
w1 = (r4(WK[0] - WE[0] * WW / 2), r4(WK[1] - WE[1] * WW / 2)); w2 = (r4(WK[0] + WE[0] * WW / 2), r4(WK[1] + WE[1] * WW / 2))
fpath = dense([g2, RING[4], RING[5], w1])
FENCE = log_fence(add, "fence", [(x, 0, z) for x, z in fpath], closed=False, cap_out=.06, cap_rise=.15,
                  about="the log fence round the pogost on its footing of boulders, under a low gabled plank cap")
FENCE += log_fence(add, "fence west", [(x, 0, z) for x, z in dense([w2, RING[6], RING[7], RING[8], RING[0], RING[1], RING[2], RING[3], g1])], closed=False,
                    cap_out=.06, cap_rise=.15)
WY = math.atan2(WE[0], WE[1]) + Q
add("wicket posts", {"type": "box", "width": .4, "length": .4, "height": 3.0, "at": [[g[0], 0, g[1], r4(WY)] for g in (w1, w2)],
                     "_about": "the north wicket: two posts, a beam and a little gable over the gap"})
add("wicket beam", {"type": "box", "width": r4(WW + .8), "length": .35, "height": .3, "at": [[r4(WK[0]), 2.7, r4(WK[1]), r4(WY)]]})
add("wicket roof", {"type": "roof", "form": "gable", "width": 1.6, "length": r4(WW + 1.2), "pitch": 56, "overhang": .2, "at": [[r4(WK[0]), 3.0, r4(WK[1]), r4(WY + Q)]]})
GY = math.atan2(GE[0], GE[1]) + Q
add("gate posts", {"type": "box", "width": .45, "length": .45, "height": 3.6, "at": [[g[0], 0, g[1], r4(GY)] for g in (g1, g2)]})
add("gate roof", {"type": "roof", "form": "gable", "width": 2.4, "length": r4(GW + 1.4), "pitch": 56, "overhang": .3, "at": [[r4(GM[0]), 3.6, r4(GM[1]), r4(GY + Q)]],
                  "_about": "the roofed main gate on the east, by the Intercession"})
add("gate beam", {"type": "box", "width": r4(GW + .9), "length": .4, "height": .4, "at": [[r4(GM[0]), 3.2, r4(GM[1]), r4(GY)]]})
GALLERY += ["gate posts", "gate beam", "wicket posts", "wicket beam"]; SHINGLE = ["gate roof", "wicket roof"]
NW = RING[6]
frame("corner tower", {"rect": [3.4, 3.4]}, 4.6, [(NW[0], 0, NW[1], .1)], about="the small square tower on the fence's north-west corner")
add("corner tower roof", {"type": "roof", "form": "pyramid", "width": 3.9, "length": 3.9, "pitch": 48, "overhang": .3, "at": [[NW[0], 4.6, NW[1], .1]]})
add("corner tower spire", {"type": "column", "radius": .12, "height": 2.6, "sides": 6, "taper": .1, "at": [[NW[0], r4(4.6 + 1.95 * math.tan(math.radians(48)) - .3), NW[1], 0]]})
ROOFS += ["corner tower roof"]; CROSSES.append("corner tower spire")

# ============================================================ THE KNOLL
KN = [(x * 1.18 + 2.0, z * 1.16) for x, z in RING]
add("knoll", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in KN][::-1]}, "height": 3.0, "flatRoof": True, "walked": True, "batter": {"out": 9.0, "power": 1.3},
              "at": [[0, -3.0, 0, 0]], "_about": "the knoll on the south of the island the pogost stands on, ~4 m over Lake Onega"})
D.first(["knoll"])

ABOUT = ("THE KIZHI POGOST (Kizhi island, Lake Onega, Karelia) as restored: inside the log fence on its knoll, the CHURCH OF THE TRANSFIGURATION "
         "(1714, 37 m) -- the great log octagon with four two-stepped arms, two smaller octagons stacked on it, every step and face roofed by a "
         "keel-shaped bochka, and 22 aspen-shingled onion domes in tiers (8 on the arms, 8 on the great octagon, 4 on the middle one, the great "
         "dome, the small one over the altar), the low refectory on the west; the winter CHURCH OF THE INTERCESSION (1764, 27 m) -- altar, "
         "square church with its octagon crowned by eight bochkas and eight domes round the ninth, the long refectory and porch; the BELL "
         "TOWER (1862, 30 m) -- square base, octagon, open bell chamber, tented roof; the FENCE of logs on boulders (~300 m), its roofed east "
         "gate and the north-west corner tower (x east, z south; plans and places from OpenStreetMap, (c) OpenStreetMap contributors, ODbL). "
         "Inside: the Transfiguration's refectory wrapping its west side, the two-flight porch, the nave and its four-tier iconostasis; the "
         "Intercession's high porch, refectory and church with its iconostasis. (code/tools/archgen/kizhi.py)")
D.write("assets/architecture/kizhi.json", name="Kizhi Pogost", about=ABOUT, params={"detail": 4}, era="1714-1862", region="Russia")

FRAMES = [n for n in LOGS]
rules = [
    {"parts": ONIONS, "pattern": "roofs/fish scale", "palette": "aspen-shingle", "scale": .55,
     "_about": "the onions clad in aspen shingles (lemekh), weathered silver-grey"},
    {"parts": ROOFS, "surface": "roof", "pattern": "timber/planks", "palette": "oak-grey", "_about": "the bochkas and roofs: boards, gone grey"},
    {"parts": ROOFS, "pattern": "timber/boards", "palette": "oak-grey", "_about": "the bochkas' gable ends"},
    {"parts": DRUMS, "pattern": "roofs/fish scale", "palette": "aspen-shingle", "scale": .45, "_about": "the drums shingled too"},
    {"parts": CROSSES, "pattern": "roofs/fish scale", "palette": "aspen-shingle", "scale": .3, "_about": "the crosses, clad in aspen"},
    {"parts": ICO["frame"] + ICO2["frame"], "pattern": "roofs/gold leaf", "_about": "the iconostases' carved frames and cornices, gilded"},
    {"parts": ICO["doors"] + ICO2["doors"], "pattern": "painted/russian floral", "palette": "gold", "_about": "the royal and deacons' doors: gilded and carved with vines"},
    {"parts": ICO["icons"] + ICO2["icons"], "color": "#b8903f", "accent": "#d9b766", "pat": "plaster", "_about": "the icons' gold-ochre grounds"},
    {"parts": ICO["figures"]["red"] + ICO2["figures"]["red"], "color": "#8e2a1e", "accent": "#5e1a12", "pat": "plaster", "_about": "the saints' robes: cinnabar"},
    {"parts": ICO["figures"]["green"] + ICO2["figures"]["green"], "color": "#2f5a3a", "accent": "#1f3d27", "pat": "plaster"},
    {"parts": ICO["figures"]["blue"] + ICO2["figures"]["blue"], "color": "#2a4270", "accent": "#1b2c4c", "pat": "plaster"},
    {"parts": SHINGLE, "pattern": "roofs/fish scale", "palette": "aspen-shingle", "scale": .5, "_about": "the gate's and the wicket's steep roofs, aspen-shingled"},
    {"parts": DARK, "color": "#3b4249", "accent": "#2b3036", "pat": "plaster", "_about": "the windows' panes: mica, dark blue-grey"},
    {"parts": BOARDS + GALLERY + ["bells"], "pattern": "timber/boards", "palette": "oak-grey"},
    {"parts": ["bells"], "pattern": "materials/metal", "palette": "bronze"},
    {"parts": FENCE[0::3] + STONE, "pattern": "stone/rubble", "palette": "granite", "_about": "the footings of grey boulders"},
    {"parts": ["knoll"], "pattern": "materials/grass", "palette": "lawn", "_about": "the knoll's meadow"},
    {"parts": FENCE[2::3], "pattern": "timber/planks", "palette": "oak-grey"},
    {"parts": FRAMES + FENCE[1::3], "pattern": "timber/logs", "palette": "kizhi-log-grey", "_about": "the log frames: pine weathered silver-grey to grey-brown, a little darker than the aspen shingles"}]
fin = {"name": "Kizhi Pogost", "building": "architecture/kizhi",
       "_about": "Kizhi (written by code/tools/archgen/kizhi.py): weathered pine logs, grey board roofs, the onions and drums in silver aspen shingle, grey boulder footings, the knoll's meadow.",
       "stone": {"color": "#8a7a66", "accent": "#6e604f", "pat": "ashlar"}, "rules": rules}
write_json("assets/finishes/kizhi.json", fin)

p = os.path.join(ROOT, "assets", "index.json")
lock = open("/home/martin/store/apps/multiverse/temp/index.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
try:
    idx = json.loads(open(p).read()); changed = False
    cats = {c["name"]: c for c in idx["categories"]}
    for cat, path in (("Architecture", "architecture/kizhi"), ("Finishes", "finishes/kizhi")):
        if path not in cats[cat]["paths"]: cats[cat]["paths"].append(path); changed = True
    if changed:
        with open(p, "w") as f: json.dump(idx, f, indent=2, ensure_ascii=False); f.write("\n")
finally:
    fcntl.flock(lock, fcntl.LOCK_UN)
print("kizhi: parts", len(D.parts), "great dome tip", round(GD + tipT[0], 2), "cross", round(GD + tipT[1], 2), "index", "added" if changed else "unchanged")
