# THE COLOSSUS OF RHODES -- Chares of Lindos, 292-280 BC: the bronze HELIOS, the sun god of the Rhodians, set up from the
# sale of the siege engines Demetrios Poliorketes left behind (305-304 BC); thrown down by the earthquake of 226 BC, its
# pieces lying where they fell for 800 years. One of the Seven Wonders of the Ancient World.
# REBUILT 2026-12-22 (arch pass): the figure drawn in lofts at its true size (figure.py), the pedestal hollow with its
# stair, the stone piers and iron ties inside -- the scholars' Colossus, not the myth's.
# SOURCED (Wikipedia, Colossus of Rhodes, after Pliny NH 34.41 and Philo of Byzantium): about 33 m (70 cubits) of bronze
# plates over an iron frame, stabilised inside by columns of stone; a white marble pedestal about 15 m high; by the
# harbour, NOT astride its mouth -- a medieval fancy (the mouth too wide, the god's legs would have closed the port, and
# a statue so set would have fallen into the sea, where Pliny saw its pieces lying on land); Helios with the radiate
# crown and the youthful, beardless face with thick wavy hair, as on the Rhodian coins of the 3rd century BC; the
# dedication (Anthologia Palatina 6.171: "To thee, O Sun, the people of Dorian Rhodes set up this bronze colossus
# reaching to Olympus...").
# THE RECONSTRUCTION FOLLOWED (W. Hoepfner, Der Koloss von Rhodos, 2003; the placing argued against by others -- U. Vedder
# and D. Kebric put it up in the sanctuary of Helios, perhaps on the acropolis, and the question is open): a round
# marble base at the tip of the mole of Mandraki, by the harbour (the setting the city was famous for, and the one this
# model's harbour can show); the god standing naked in a quiet contrapposto, his weight on the right leg, his right hand
# raised to shade his eyes as he looks out to sea, the cloak hung over his left forearm falling to the base -- a third
# support for the 33 m figure, as the long drapes of most reconstructions are (Maryon 1956, Hoepfner).
# ESTIMATED: the pedestal's form (a stepped square base under a round drum: Hoepfner's is round), its mouldings and the
# inscription's band; the door, the stair and the piers inside (no source: the bronze was cast and set in courses from an
# earth ramp, Philo; the door and stair are this model's way up to the feet); the moles, their walls and towers, the
# harbour's size; the proportions (a Lysippan canon, eight heads to the figure -- Chares was Lysippos' pupil).
# NOT BUILT: the city, the acropolis with the temple of Helios, the other harbours; the bronze's courses and rivets.
# Frame: the statue on the origin facing +z (the sea), the mole running west (-x), the harbour basin to the north (-z).
#     python3 code/tools/archgen/colossus.py
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, merlon_ring
from figure import Figure, greek_head, male_torso

NAME = "colossus-of-rhodes"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
ring = lambda R, r, h, at, sides=40, **kw: {"type": "prism", "plan": {"sides": sides, "radius": r4(R), "well": {"radius": r4(r), "sides": sides}}, "height": r4(h),
                                             "railing": False, "flatRoof": True, "at": at, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
WY = -2.4                                       # the sea's surface
MY = 0.0                                        # the moles' and quays' top: the ground the game walks

# ---------------------------------------------------------------- THE SEA, THE MOLES, THE SHORE
A("sea", box(460.0, 360.0, .3, [P_(-40.0, WY - .3, -20.0)]), about="the sea and the harbour of Mandraki")
A("sea floor", box(460.0, 360.0, .4, [P_(-40.0, WY - 1.9, -20.0)]))   # (shallow: under the opaque sea, no floor to be walked)
A("shore", box(460.0, 70.0, MY - WY + 1.0, [P_(-40.0, WY - 1.0, -165.0)], walked=True), about="the shore of the city, its quays")
A("west mole", {"type": "prism", "plan": {"rect": [196.0, 22.0]}, "height": r4(MY - WY + 9.0), "batter": {"out": 3.0}, "flatRoof": True, "walked": True,
                "at": [P_(-102.0, WY - 9.0, 0)]}, about="the WEST MOLE, a breakwater of great blocks, the statue at its end by the harbour's mouth")
A("mole head", {"type": "prism", "plan": {"rect": [40.0, 40.0]}, "height": r4(MY - WY + 9.0), "batter": {"out": 3.0}, "flatRoof": True, "walked": True,
                "at": [P_(0, WY - 9.0, 0)]}, about="the mole's broad head, where the Colossus stands (Hoepfner: the tip of the mole of Mandraki)")
A("west mole spur", {"type": "prism", "plan": {"rect": [18.0, 126.0]}, "height": r4(MY - WY + 9.0), "batter": {"out": 3.0}, "flatRoof": True, "walked": True,
                     "at": [P_(-191.0, WY - 9.0, -72.0)]})
A("east mole", {"type": "prism", "plan": {"rect": [150.0, 16.0]}, "height": r4(MY - WY + 9.0), "batter": {"out": 3.0}, "flatRoof": True, "walked": True,
                "at": [P_(130.0, WY - 9.0, -12.0)]}, about="the EAST MOLE across the mouth, about 40 m of open water between")
A("east mole spur", {"type": "prism", "plan": {"rect": [16.0, 118.0]}, "height": r4(MY - WY + 9.0), "batter": {"out": 3.0}, "flatRoof": True, "walked": True,
                     "at": [P_(197.0, WY - 9.0, -79.0)]})
# the walls along the moles and their towers
A("mole walls", box(150.0, 2.4, 6.0, [P_(-120.0, MY, 7.0)]), about="the harbour walls along the moles' sea side")
A("mole walls 2", box(130.0, 2.4, 6.0, [P_(135.0, MY, -5.0)]))
merl = [P_(-194.0 + 3.0 * i, MY + 6.0, 7.0) for i in range(50)] + [P_(71.0 + 3.0 * i, MY + 6.0, -5.0) for i in range(43)]
A("mole merlons", box(1.6, 2.4, 1.3, merl))
TW = [(-196.0, 7.0), (-140.0, 7.0), (-84.0, 7.0), (72.0, -5.0), (135.0, -5.0), (198.0, -5.0)]
A("mole towers", box(9.0, 9.0, 12.0, [P_(x, MY, z) for x, z in TW]), about="the square towers of the moles")
MR = merlon_ring(lambda n, d, about=None: d, "merlons", [9.4, 9.4], 0, h=1.4, mw=1.2, step=2.4, t=.7)["at"]      # (one tower's, placed round each)
A("mole tower merlons", box(1.2, .7, 1.4, [P_(x + p[0], MY + 12.0, z + p[2], p[3]) for x, z in TW for p in MR]))
A("mouth tower", {"type": "prism", "plan": {"sides": 20, "radius": 7.0}, "height": 16.0, "at": [P_(62.0, MY, -12.0)]},
  about="the round tower at the end of the east mole, the mouth's other side")
A("mouth tower merlons", box(1.2, .8, 1.5, [P_(62.0 + 6.6 * math.sin(2 * math.pi * k / 16), MY + 16.0, -12.0 + 6.6 * math.cos(2 * math.pi * k / 16), 2 * math.pi * k / 16) for k in range(16)]))
A("mouth tower floor", {"type": "prism", "plan": {"sides": 20, "radius": 7.0}, "height": .2, "at": [P_(62.0, MY + 15.8, -12.0)]})

# ---------------------------------------------------------------- THE PEDESTAL: 15 m of white marble, hollow
# the krepis (four steps), the square base with its door and the chamber, the round drum with its mouldings and the
# dedication's band, the cornice; the top the god stands on.
KS = .2                                          # a krepis step's rise
BW = 18.0                                        # the square base's width
BT = 1.6                                         # the base's walls
for k in range(4):
    w = BW + 2 * .45 * (5 - k)
    A(f"krepis step {k + 1}", box(w, w, KS, [P_(0, MY + KS * k, 0)], walked=True), about="the pedestal's KREPIS, five marble steps" if k == 0 else None)
Y1 = MY + 5 * KS                                 # the chamber's floor
# (the top step a ring round the base's walls and the chamber's floor inside them: no floor left under the stone)
A("krepis step 5", {"type": "prism", "plan": {"rect": [BW + .9, BW + .9], "well": {"rect": [BW - .1, BW - .1]}}, "height": KS, "walked": True, "railing": False,
                    "at": [P_(0, Y1 - KS, 0)]})
A("chamber floor", box(BW - 2 * BT + .1, BW - 2 * BT + .1, KS, [P_(0, Y1 - KS, 0)], walked=True), about="the chamber's floor, under the god")
A("door threshold", box(2.2, BT + .2, KS, [P_(0, Y1 - KS, -(BW - BT) / 2)], walked=True))
BH = 4.6                                         # the base's height (its chamber's)
A("pedestal base", {"type": "enclosure", "plan": {"rect": [BW, BW]}, "thickness": BT, "height": BH, "openings": [], "interior": True,
                    "faces": {"2": [{"at": 0, "width": 2.2, "sill": 0, "springing": 3.4, "head": {"profile": "flat"}, "glass": False}]},
                    "at": [P_(0, Y1, 0)]},
  about="the square BASE, its walls 1.6 m thick, the door on the harbour side into the chamber under the god")
sq = lambda w, well, h, y, **kw: {"type": "prism", "plan": {"rect": [r4(w), r4(w)], "well": well}, "height": r4(h), "railing": False, "flatRoof": True, "at": [P_(0, y, 0)], **kw}
PM, DOOR = .5, 2.2                               # (the foot moulding's height; the door's width: the moulding stops either side of it)
A("base plinth moulding", box(BW + .5, .45, PM, [P_(0, Y1, (BW / 2 + .02)), P_((BW / 2 + .02), Y1, 0, Q), P_(-(BW / 2 + .02), Y1, 0, Q)], flatRoof=True),
  about="the base's foot moulding")
SEG = (BW + .5 - DOOR) / 2
A("base plinth moulding front", box(SEG, .45, PM, [P_(sx * (DOOR / 2 + SEG / 2), Y1, -(BW / 2 + .02)) for sx in (-1, 1)], flatRoof=True))
A("base cornice", sq(BW + 1.0, {"radius": 5.1, "sides": 40}, .5, Y1 + BH), about="its cornice")
A("base ceiling", sq(BW - .2, {"radius": 5.1, "sides": 40}, .4, Y1 + BH - .4))
Y2 = Y1 + BH + .5                                # the drum's foot
DR, DW = 7.0, 5.1                                # the drum's radius, its shaft's
FT = MY + 15.0                                   # the pedestal's top: 15 m over the mole
DH = FT - .8 - Y2                                # the drum's wall
A("drum foot torus", ring(DR + .45, DW, .35, [P_(0, Y2, 0)]), about="the drum's foot: a torus over a plinth")
A("drum foot scotia", ring(DR + .22, DW, .3, [P_(0, Y2 + .35, 0)]))
A("drum", ring(DR, DW, r4(DH), [P_(0, Y2, 0)]), about="the round DRUM of white marble, hollow: the shaft the stair climbs and the piers rise in")
IB = Y2 + DH * .52                               # the inscription's band
for k, (y0, h) in enumerate(((0.0, .42), (.48, .42), (.96, .34))):
    A(f"inscription band {k + 1}" if k else "inscription band", ring(DR + .08, DW, h, [P_(0, IB + y0, 0)]),
      about="the band of the DEDICATION, a plain fascia round the drum (Anth. Pal. 6.171), its two lines cut in it" if k == 0 else None)
A("inscription lines", ring(DR + .035, DW, .06, [P_(0, IB + .42, 0), P_(0, IB + .9, 0)]), about="the lines of the inscription, shallow cuts")
A("band fillets", ring(DR + .16, DW, .12, [P_(0, IB - .12, 0), P_(0, IB + 1.3, 0)]))
FY = FT - .8
A("cornice ovolo", ring(DR + .3, DW, .3, [P_(0, FY, 0)]), about="the drum's CORNICE: an ovolo, the corona, the cyma")
A("cornice corona", ring(DR + .6, DW, .3, [P_(0, FY + .3, 0)]))
SX, SZ, SR = 0.0, -3.3, 1.75                     # the stair: its centre, its radius
A("pedestal top", {"type": "prism", "plan": {"sides": 40, "radius": DR + .7, "well": {"radius": r4(SR + .12), "sides": 20, "at": [SX, SZ]}}, "height": .2,
                   "walked": True, "railing": False, "at": [P_(0, FT - .2, 0)]},
  about="the TOP of the pedestal, round the god's feet, the stair coming up through it")
A("cornice parapet", ring(DR + .7, DR + .45, .9, [P_(0, FT, 0)]), about="a low parapet round the top's edge")
# the stair's head: a low parapet round the well, open where the stair's landing comes out (its bearing read off the built stair)
PR = SR + .12 + .25
SEGS = [t for t in range(15, 360, 30) if not 0 < t < 120]
A("stair head parapet", box(2 * PR * math.sin(math.radians(15)) + .05, .25, 1.0,
                            [P_(SX + (PR - .12) * math.sin(math.radians(t)), FT, SZ + (PR - .12) * math.cos(math.radians(t)), math.radians(t)) for t in SEGS]),
  about="the stair's head on the top, a low parapet round its well")
# the stair: wound up the shaft from the chamber's floor to the top
NS = round((FT - Y1) / .19)
A("shaft stair", {"type": "spiral-stair", "radius": SR, "newel": .22, "turn": 18, "top": r4(FT - Y1), "steps": NS, "post": True,
                  "at": [P_(SX, Y1, SZ, Q)]},
  about="a stair wound up the shaft from the chamber to the god's feet (this model's way up: no source says how one went up)")
# the iron frame and the stone: three piers of stone in courses under the feet and the cloak, iron ties between them
SCALE = 31.5 / 1.8                               # the figure: 1.8 design units to the top of the head = 31.5 m; the crown's rays to 33 m
FX, FZ = -1.4, .3                                # (the figure set a little to the right of the axis, so the cloak's fall comes over the drum)
FIG = Figure(A, (FX, FT - .1, FZ), SCALE)
PIERS = [(FX - .06 * SCALE, FZ + .05 * SCALE), (FX + .135 * SCALE, FZ + .05 * SCALE), (FX + .27 * SCALE, FZ + .08 * SCALE)]
A("stone piers", box(1.5, 1.5, r4(FT - .2 - Y1), [P_(x, Y1, z) for x, z in PIERS]),
  about="the PIERS of stone in courses that rose up the legs and the cloak inside the bronze (Philo), here standing in the shaft")
for k, ((x0, z0), (x1, z1)) in enumerate(zip(PIERS, PIERS[1:])):
    A(f"iron ties {k + 1}", box(math.hypot(x1 - x0, z1 - z0), .18, .18,
                                [P_((x0 + x1) / 2, y, (z0 + z1) / 2, math.atan2(-(z1 - z0), x1 - x0)) for y in (Y1 + 4.0, Y1 + 8.0, Y1 + 12.0)]),
      about="the IRON frame: bars tying the piers together, anchored in the stone" if k == 0 else None)
A("frame verticals", box(.16, .16, r4(FT - .2 - Y1), [P_(x + .82 * sx, Y1, z + .82 * sz) for x, z in PIERS for sx, sz in ((1, 1), (-1, -1))]),
  about="iron uprights along the piers, the frame the bronze plates were riveted to")

# ---------------------------------------------------------------- HELIOS, in lofts (figure.py), design units: 1.8 to the crown of the head
# eight heads (0.225) to the crown, the band at 7.9; contrapposto: the weight on the right leg (-x), its hip up ~11 deg,
# the pelvis and the head over the weight foot, the free left knee forward and in, its heel lifted
F = FIG
def lean(y):
    pts = [(0.0, -.025), (.95, -.025), (1.3, -.015), (1.55, -.03), (1.9, -.035)]
    for (y0, x0), (y1, x1) in zip(pts, pts[1:]):
        if y0 <= y <= y1: return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return pts[-1][1]
F.tube("right foot", [(-.058, .035, -.05, .03, .032), (-.058, .04, 0, .038, .038), (-.06, .03, .07, .045, .03), (-.062, .015, .15, .045, .015)], sides=10,
       about="the feet on the marble, the bronze bolted to the stone; the free left heel lifted")
F.blob("toes", [(x + .013 * d, .016, .156 - .006 * abs(d)) for x in (-.062, .144) for d in (-1.5, -.5, .5, 1.5)],
       .011, .012, .016, sides=6, about="the toes")
F.tube("left foot", [(.124, .072, -.045, .03, .03), (.128, .06, 0, .036, .036), (.136, .035, .07, .045, .03), (.144, .015, .15, .045, .015)], sides=10)
F.tube("right leg", [(-.06, .075, -.01, .032, .036), (-.064, .20, -.014, .042, .048), (-.072, .36, -.02, .056, .064), (-.082, .49, 0, .049, .053),
                     (-.086, .56, .004, .062, .066), (-.095, .70, .004, .078, .082), (-.105, .84, 0, .09, .095), (-.11, .93, -.005, .088, .092)], sides=12,
       about="the legs: the right straight under his weight, the left eased, its knee forward and in (contrapposto)")
F.tube("left leg", [(.124, .095, -.01, .032, .036), (.12, .21, 0, .042, .048), (.108, .36, .03, .056, .064), (.08, .49, .085, .049, .053),
                    (.077, .56, .08, .062, .066), (.075, .70, .06, .078, .082), (.072, .83, .025, .09, .095), (.07, .895, -.005, .088, .092)], sides=12)
F.blob("knees", [(-.082, .5, .042), (.08, .5, .127)], .035, .04, .025, sides=6)
F.blob("pubis", [(lean(.83), .83, .078)], .035, .03, .03, sides=6)
JR, JL = male_torso(F, lean, about="HELIOS, the sun god, naked, some 33 m of bronze: the torso of a Lysippan athlete, deep-chested, narrow-hipped")
# the right arm raised, the forearm coming in from the side at the eyes' height, the hand flat over the brow shading his eyes
F.tube("right upper arm", [(JR[0], JR[1] + .01, 0, .06), (-.3, 1.5, .045, .053), (-.37, 1.6, .085, .046)], sides=10, cantilever=True,
       about="the right arm raised, the hand flat over the brow shading his eyes, looking out to sea (Hoepfner)")
F.blob("right elbow", [(-.37, 1.6, .085)], .046, .046, .046, sides=8, cantilever=True)
F.tube("right forearm", [(-.37, 1.6, .085, .046), (-.26, 1.665, .11, .04), (-.15, 1.715, .128, .03)], sides=10, cantilever=True)
F.tube("right hand", [(-.155, 1.717, .135, .03, .016), (-.09, 1.724, .14, .04, .014), (-.03, 1.727, .14, .04, .012), (.015, 1.725, .14, .032, .009)],
       sides=10, cantilever=True, about="the hand flat, palm down, its edge just over the brow, clear of the forehead")
F.tube("right thumb", [(-.13, 1.711, .168, .012), (-.1, 1.705, .175, .01), (-.075, 1.703, .177, .008)], sides=6, cantilever=True)
# the left arm down, the forearm forward, the cloak hung over it
F.tube("left upper arm", [(JL[0], JL[1] + .01, 0, .058), (.205, 1.29, -.012, .05), (.225, 1.16, -.025, .044)], sides=10)
F.blob("left elbow", [(.225, 1.16, -.025)], .045, .045, .045, sides=8)
F.tube("left forearm", [(.225, 1.16, -.025, .045), (.24, 1.125, .09, .04), (.255, 1.095, .2, .03)], sides=10, cantilever=True)
F.blob("left fist", [(.26, 1.085, .235)], .035, .042, .045, sides=8, cantilever=True)
# the CLOAK (chlamys) folded over the left forearm and falling in two layers either side of it to the marble -- the third
# support: thin over the arm with a lip front and back, the swags hanging deep between elbow and hand, long tube folds
# below, the layers widening toward the ground, curved a little in plan, the hem ragged and spread on the base
RC = random.Random(280)
def arm(t): return .225 + .03 * t, 1.16 - .065 * t, -.025 + .225 * t          # the forearm's top line, elbow (0) to wrist (1)
F.tube("cloak lip", [(.223, 1.175, -.045, .032), (.24, 1.142, .09, .03), (.256, 1.112, .205, .028)], sides=10, cantilever=True,
       about="the CLOAK folded over his left forearm, falling to the marble in two layers -- the third support of most reconstructions")
COLS = 6
for li, (side, x_top, x_bot, wob) in enumerate(((-1, -.02, .218, .02), (1, .022, .305, .032))):
    for j in range(COLS):
        t = j / (COLS - 1)
        ax, ay, az = arm(t)
        top = (ax + x_top, ay - .03, az)
        zb = -.075 + .33 * t + RC.uniform(-.01, .01)
        xb = x_bot + wob * math.sin(math.pi * t) + (RC.uniform(0, .015) if side > 0 else 0)
        yb = RC.uniform(0, .02)
        r0, r1 = .02 + RC.uniform(0, .01), .026 + RC.uniform(0, .022)
        pts = [(top[0], top[1], top[2], r0)]
        for y, f in ((.85, .25), (.55, .55), (.25, .82)):
            w = (y - yb) / (top[1] - yb)
            pts.insert(0, (xb + (top[0] - xb) * (1 - f) * 0 + (top[0] - xb) * w + side * .006 * math.sin(9 * y + j),
                           y, zb + (top[2] - zb) * w + .008 * math.sin(7 * y + 2 * j), r0 + (r1 - r0) * (1 - w)))
        pts.insert(0, (xb + side * .012, yb + .012, zb, r1 + .008))
        F.tube(f"cloak {'outer' if side > 0 else 'inner'} fold {j + 1}", pts, sides=8, cantilever=True,
               about="the cloak's long folds, its hem ragged on the marble" if (side > 0 and j == 0) else None)
    for k, (t0, t1) in enumerate(((.1, .75), (.45, 1.15), (.85, .3))[:3 if side > 0 else 2]):   # folds pulled across, forearm to hem
        ax, ay, az = arm(t0)
        zb = -.075 + .33 * t1
        F.tube(f"cloak {'outer' if side > 0 else 'inner'} cross fold {k + 1}",
               [(x_bot + side * .01, .02, zb, .036), (ax + x_top * 1.6 + (x_bot - ax) * .45, ay * .5, az + (zb - az) * .55, .028), (ax + x_top * 1.2, ay - .05, az, .02)],
               sides=8, cantilever=True, about="folds drawn across from the forearm to the hem" if (side > 0 and k == 0) else None)
    for k, dip in enumerate((.11, .07)):          # the swags hanging between elbow and hand
        a0, a1 = arm(.05), arm(.95)
        F.tube(f"cloak {'outer' if side > 0 else 'inner'} swag {k + 1}",
               [(a0[0] + x_top * 1.2, a0[1] - .03 - k * .1, a0[2], .02), ((a0[0] + a1[0]) / 2 + x_top * 1.3, (a0[1] + a1[1]) / 2 - .03 - k * .1 - dip, (a0[2] + a1[2]) / 2, .024),
                (a1[0] + x_top * 1.2, a1[1] - .03 - k * .1, a1[2], .02)], sides=8, cantilever=True,
               about="the swags hanging deep between elbow and hand" if (side > 0 and k == 0) else None)
# the neck and the head (figure.greek_head): the youthful, beardless Helios of the Rhodian coins, under the radiate crown
F.tube("neck", [(lean(1.45), 1.45, -.005, .068), (lean(1.53), 1.53, 0, .062), (lean(1.6), 1.61, -.005, .056)], sides=12)
HD = greek_head(F, (lean(1.6), 1.575, -.01), .225, about="the HEAD: the youthful, beardless Helios of the Rhodian coins -- the Greek profile, the full curly hair")
BY, (CX, CZ) = HD["band"], HD["c"]
F.body("crown band", [(BY - .008, CX, CZ, HD["a"] + .006, HD["b"] + .006, 2.0), (BY + .014, CX, CZ, HD["a"] + .004, HD["b"] + .004, 2.0)], sides=24,
       about="the CROWN's band, on the hair over the anastole")
F.rays("crown rays", (CX, BY + .006, CZ), 11, .13, 25.0, .015, .08, about="the RADIATE CROWN: the sun's rays standing out all round the head, as on the city's coins",
       cantilever=True)
HY = FT - .1 + 1.7 * SCALE

# ---------------------------------------------------------------- SHIPS IN THE HARBOUR
A("triremes", {"type": "item", "item": "items/ships/trireme", "params": {"L": 36, "set": "furled", "oars": "out"}, "solid": False,
               "at": [P_(-60.0, WY - 1.2, -60.0, .4), P_(30.0, WY - 1.2, 45.0, -1.9)]}, about="triremes of the Rhodian fleet")
A("merchantman", {"type": "item", "item": "items/ships/roman-merchant", "solid": False, "at": [P_(-120.0, WY - 1.0, -95.0, 1.4)]})

D.first(["sea floor"])
TOP = FT - .1 + (BY + .006 + .13 * math.sin(math.radians(25))) * SCALE
ABOUT = ("THE COLOSSUS OF RHODES (Chares of Lindos, 292-280 BC; fell 226 BC), one of the Seven Wonders, as the scholars draw it "
         "and not as the medieval myth: HELIOS in bronze, 31.5 m to the top of his head and 33 m to the rays of his crown, standing "
         "naked in a quiet contrapposto on a white marble PEDESTAL of 15 m at the tip of the mole of Mandraki, by the harbour's "
         "mouth, not astride it (Hoepfner's reconstruction; others put him up in the sanctuary of Helios on the acropolis). His "
         "right hand shades his eyes as he looks out to sea; his cloak hangs over his left forearm and falls to the marble, a third "
         "support; the youthful, beardless face and thick hair of the Rhodian coins under the radiate crown. The pedestal: five "
         "steps, a square base with a door into a chamber, a round drum with the dedication's band (Anth. Pal. 6.171) and a "
         "cornice; inside, the shaft with a stair to the god's feet and the three PIERS of stone with their iron ties that rose "
         "inside the legs and the cloak (Philo). The moles, their walls and square towers, the round tower across the mouth; "
         "triremes in the harbour. About %.0f m from the sea to the crown. (code/tools/archgen/colossus.py)" % TOP)
FACTS = {"statue": {"parts": ["head", "right foot"], "height": 31.5, "src": "Pliny: 70 cubits (about 33 m with the crown)"},
         "pedestal": {"parts": ["krepis step 1", "pedestal top"], "height": 15.0, "src": "Wikipedia: white marble pedestal about 15 m"},
         "placing": {"value": "on the mole by the harbour, not astride its mouth", "src": "Wikipedia; Hoepfner 2003"}}
D.write(f"assets/architecture/{NAME}.json", name="Colossus of Rhodes", about=ABOUT, params={"detail": 4}, era="280 BC - 226 BC", region="Rhodes (Greece)",
        facts=FACTS, signature=["torso", "head", "crown rays", "right upper arm", "cloak lip", "drum", "inscription band", "mole head", "mouth tower"])

rules = [
    {"parts": ["sea"], "color": "#2f6478", "accent": "#28566a", "pat": "plaster", "_about": "the blue of the Aegean"},
    {"parts": ["sea floor"], "color": "#4a5a50", "accent": "#3e4c44", "pat": "plaster"},
    {"parts": F.names, "pattern": "materials/hammered", "palette": "helios-bronze", "scale": 6.0, "moss": False,
     "_about": "the bronze new and polished, warm gold-brown (not the green of an old bronze: it stood only 54 years)"},
    {"parts": ["iron ties 1", "iron ties 2", "frame verticals"], "pattern": "materials/metal", "palette": "iron", "moss": False, "_about": "the iron frame"},
    {"parts": ["stone piers"], "pattern": "stone/ashlar", "palette": "rhodes-stone", "moss": False, "_about": "the piers' courses of local stone"},
    {"parts": ["shore", "west mole", "mole head", "west mole spur", "east mole", "east mole spur"], "pattern": "stone/ashlar", "palette": "rhodes-stone", "moss": False,
     "_about": "the moles' great blocks of local limestone, sea-worn"},
    {"parts": ["mole walls", "mole walls 2", "mole merlons", "mole towers", "mole tower merlons", "mouth tower", "mouth tower merlons", "mouth tower floor"],
     "pattern": "stone/ashlar", "palette": "rhodes-stone", "moss": False, "_about": "the harbour walls and towers"},
    {"parts": ["inscription band", "inscription band 2", "inscription band 3"], "pattern": "stone/marble", "palette": "rhodes-marble-band", "moss": False, "_about": "the band a little greyer than the drum"},
    {"parts": ["inscription lines"], "color": "#9a958a", "accent": "#8a8578", "pat": "marble", "_about": "the cut lines of the inscription, in shadow"},
    {"parts": ["shaft stair", "pedestal top", "chamber floor", "door threshold"] + [n for n in D.parts if n.startswith("krepis")], "surface": "floor", "pattern": "floors/flagstones", "palette": "mausoleum-marble"},
    {"parts": ["pedestal base", "drum"], "side": "in", "pattern": "stone/ashlar", "palette": "rhodes-stone", "_about": "the shaft's walls inside, rough stone"},
    {"pattern": "stone/marble", "palette": "mausoleum-marble", "moss": False, "_about": "the pedestal's white marble"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Colossus of Rhodes", "building": f"architecture/{NAME}",
           "_about": "The Colossus of Rhodes (code/tools/archgen/colossus.py): Helios in new, polished bronze on the white marble pedestal, the moles and their walls of sea-worn limestone, the blue harbour.",
           "stone": {"color": "#ebe7de", "accent": "#d9d4c8", "pat": "ashlar"}, "rules": rules})
print(NAME, "top %.1f" % TOP, "head %.1f" % HY, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
