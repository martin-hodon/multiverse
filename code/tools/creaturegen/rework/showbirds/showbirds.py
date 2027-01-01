# showbirds.py [names...] -- eight show-off birds, living and extinct (2026-12-20), each modelled for itself on nb.py's
#   standing body plan (code/tools/creaturegen/birds; units: the bird's length, bill tip to tail tip) through sblib.py (which
#   imports rework/ratites/ratlib.py and rework/bigbirds/bblib.py: the bill made the engine's two-mandible horns after):
#   the VICTORIA CROWNED PIGEON (its lace fan), the ANDEAN COCK-OF-THE-ROCK (the disc crest over the bill), the NORTHERN
#   CARDINAL, the GOLDEN PHEASANT (crest, barred cape, the long tail), the PALM COCKATOO (the huge bill, the red cheek),
#   the SADDLE-BILLED STORK (the banded bill with its yellow saddle), the KING VULTURE (the painted bare head and its
#   caruncle) and the extinct ELEPHANT BIRD of Madagascar. Writes assets/creatures/birds/<name>.json whole and lists it
#   in assets/index.json.
#     python3 code/tools/creaturegen/rework/showbirds/showbirds.py [names]      (none: all of them)
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sblib import *
from sblib import _rot
from newbirds import tail_alt

SP = {}
def sp(f): SP[f.__name__.replace("_", "-")] = f; return f
PARROT = {}   # name -> the bill circle's radius (metres): finished the parrot's way
BAND = {}     # name -> (f0, f1, colour): a band sleeved over the bill after finish
CROSS = {}    # name -> cross_tips kwargs: the crossbill's crossed mandibles after finish

def gated(f, when):
    def ex(B, M, R, u, sh):
        out = f(B, M, R, u, sh) if f.__code__.co_argcount == 5 else f(B, M, R, u)
        return [dict(q, when=when) for q in out]
    return ex

SONG = dict(eye=.016, sink=.7, socket=1.08)   # (a small bird's eyes set in: no marbles)

# =====================================================================================================================
# THE VICTORIA CROWNED PIGEON
# =====================================================================================================================
@sp
def crowned_pigeon():
    # the Victoria crowned pigeon (Goura victoria) of the lowland swamp forests of northern New Guinea: the biggest pigeon
    # alive, turkey-sized (~74 cm, 2.5-3.5 kg) and walking the forest floor -- BLUE-GREY all over, the BREAST MAROON
    # (purple-chestnut); the LACE FAN of a crest, a flat semicircle of long stiff filamentous feathers standing in the
    # midline from the forehead to the nape, each ending in a broad WHITE-TIPPED spatula; the BLACK MASK through the RED
    # eye; a maroon patch and a pale grey bar across the folded wing; a long broad tail, its end paler; dull red legs
    c = pal("#7a8ca8", "#6c2a40", head="#8294b0", wing="#788aa6", tail="#66789a", bill="#3a3e48", billLo="#363a44", leg="#8a5468",
            neck="#8092ae", crown="#8a9cb8", cheek="#8294b0", throat="#7c8eaa", vent="#7486a2", thigh="#7486a2", rump="#6e809c",
            mask="#161a24", crest="#8496b4", crestL="#9aaac4", crestT="#f6f8fc", cov="#7a8ca8", maroon="#6e2a42", bar="#b8c4d6", tailTip="#a4b2c6",
            primTip="#4a566c", eye="#c4161c", lid="#22262e", wpad="#74869e", talon="#3a3034")
    hc, hr = [.245, .255], [.056, .05, .046]
    # (the lace fan: 15 long feathers in the midline, the front ones leaning forward over the bill's root, the rear
    #  back over the nape, each the peacock's `train` outline -- a bare shaft opening into a broad tip, white)
    nF = 15
    roots = [(.034 - .085 * i / (nF - 1), .036 + .012 * math.sin(math.pi * i / (nF - 1))) for i in range(nF)]
    angs = [-38 + 112 * i / (nF - 1) for i in range(nF)]
    lens = [.07 + .045 * math.sin(math.pi * (.15 + .7 * i / (nF - 1))) for i in range(nF)]
    fan = fan_crest("crest", hc, hr, roots, angs, lens, .011, "@crest", "@crestL", outline="flight", curve=.04, seed=33, roll=8, zo=.003, n=nF, tips=(.8, "@crestT", .022))
    make("crowned-pigeon", "a Victoria crowned pigeon (Goura victoria) walking the swamp forest floor of northern New Guinea: the biggest pigeon alive, turkey-sized (~74 cm, up to 3.5 kg) -- blue-grey all over, the breast maroon; the lace fan of a crest, a flat semicircle of long filamentous feathers from the forehead to the nape, each ending in a broad white-tipped spatula; the black mask through the red eye; a maroon patch and a pale grey bar across the folded wing; the long broad tail paler at its end; dull red legs. It flies heavily up into the trees when alarmed, with a clatter of the wings. Coats: Victoria, western (Goura cristata: no white tips, the wing bar white), southern (Scheepmaker's: the breast blue-grey). (rework/showbirds/showbirds.py)",
         .74, c, eye=.02, sink=.7, socket=1.08, lid="@lid",
         bill=dict(len=.07, r=.017, droop=8, curve=4, depth=1.0, prof=.9, wK=.8, upK=.7, loK=.5, tipW=.18, rnd=.3),
         **M_(BIG, dict(mesh=[7000, 1600], focus={"head": 4}, tilt=14, trunk=[.22, .14, .13], breast=[.15, .14, .13], bc=[.11, -.01],
         rumpR=[.1, .085, .1], ventR=[.08, .07, .08],
         neck=[[.14, .08, .085], [.19, .15, .066], [.22, .205, .056]], head=hc, hr=hr, neckK=[.045, .035],
         tail=dict(len=.3, w=.08, n=8, ang=-2, spread=.24, lens=[.92, .97, 1.0, .97, .92], band={"f0": .74, "f1": 1.0, "col": "@tailTip"}),
         fold=dict(S=[.11, .07, .125], T=[-.27, .0, .07], H=.12, w=.055,
                   pad=PAD(col="@wpad", tipCol="@primTip", len=.6, h=.62,
                           patches=[dict(x=.34, y=.3, rx=.3, ry=.24, col="@maroon", rot=-8, paint=True),
                                    dict(x=.5, y=.56, rx=.36, ry=.07, col="@bar", rot=-8, paint=True)])),
         tars=.13, tib=.06, legr=.015, legz=.06, toes=.1, toeR=.7, thighR=[.075, .085, .06], talons=.012, clawK=.5, tuck="back",
         spread=dict(span=1.45, armF=.42, asp=2.1, tipC=.5, hsweep=.2), wing=dict(armK=1.2, th=(25, 76), rounded=True, n=NOTRACT),
         walk=dict(deg=22, speed=.8, flex=20), flight=dict(speed=.9, flyTurn={"neck": -20, "head": 15}),
         flags={"print": "bird", "shy": 5, "peck": 1.0},
         coats=[{"name": "Victoria crowned pigeon"},
                {"name": "western crowned pigeon", "crestT": "#9aaac4", "maroon": "#5e6e8e", "bar": "#f2f4f8", "under": "#7a8aa6", "eye": "#c4161c"},
                {"name": "southern crowned pigeon", "under": "#8092ae", "maroon": "#7a3044", "crestT": "#a8b8d0"}],
         marks=[P("h", "mask", [.012, -.002, .034], [.05, .017, .024], "@mask", mirror=True, rot=-4, k=.004, kc=.003),
                P("h", "lore", [.05, -.008, .02], [.02, .012, .02], "@mask", mirror=True, k=.003, kc=.002),
                P("b", "belly", [-.08, -.1, 0], [.15, .06, .13], "@vent", k=.03, kc=.03),
                P("m", "neckF", [.2, .14, 0], [.05, .06, .07], "@neck", bone="neck2", k=.02, kc=.02)],
         extra=fan)))

# =====================================================================================================================
# THE ANDEAN COCK-OF-THE-ROCK
# =====================================================================================================================
@sp
def cock_of_the_rock():
    # the Andean cock-of-the-rock (Rupicola peruvianus), the national bird of Peru, of the cloud-forest ravines of the
    # Andes (~32 cm, 300 g): the cock BRILLIANT SCARLET-ORANGE, chunky, the DISC CREST -- a laterally pressed semicircle of
    # feathers from the bill to the crown -- standing over the bill and all but hiding it; BLACK wings and tail, the
    # broad pale GREY TERTIALS a square patch on the folded wing; a pale eye; orange-yellow legs. The hen dark
    # brownish-orange, her crest small
    c = pal("#e8481c", "#ee521c", head="#f2581c", wing="#18181a", tail="#141416", bill="#e8b040", billLo="#e0a838", leg="#e0a030",
            neck="#f0521c", crown="#f45e1e", cheek="#f2581c", throat="#ee561c", rump="#e04a1c", vent="#e8521e", thigh="#d84a1c",
            disc="#f45c1c", tert="#aeb2b6", cov="#18181a", wpad="#1a1a1c", primTip="#0c0c0e", tailTip="#0e0e10", eye="#ece4a0", lid="#c8441a", talon="#6a4a2a")
    hc, hr = [.2, .17], [.08, .074, .07]
    make("cock-of-the-rock", "an Andean cock-of-the-rock (Rupicola peruvianus) at its lek in a cloud-forest ravine of the Andes, the national bird of Peru (~32 cm): the cock brilliant scarlet-orange and chunky, the disc crest -- a laterally pressed semicircle of feathers from the bill to the crown -- standing over the bill and all but hiding it; black wings and tail, the broad pale grey tertials a square patch on the folded wing; a pale eye; orange-yellow legs. Variant: hen (dark brownish-orange, her crest small, the eye dark). Coats: Andean (scarlet-orange), Guianan (Rupicola rupicola: deep orange, the wing white-flashed, the tertials orange). (rework/showbirds/showbirds.py)",
         .32, c, lid="@lid", **SONG,
         bill=dict(len=.07, r=.026, droop=8, curve=6, depth=1.05, prof=.8, wK=.85, upK=.72, loK=.5, tipW=.14),
         **M_(SMALL, dict(mesh=[6000, 1300], focus={"head": 3}, tilt=22, trunk=[.22, .15, .15], breast=[.16, .15, .145], bc=[.1, -.01],
         rumpR=[.09, .08, .09], ventR=[.08, .07, .08],
         neck=[[.12, .08, .1], [.16, .12, .09]], head=hc, hr=hr,
         tail=dict(len=.24, w=.075, n=6, ang=-12, spread=.2),
         fold=dict(S=[.12, .08, .14], T=[-.28, .0, .08], H=.13, w=.06,
                   pad=PAD(col="@wpad", tipCol="@primTip", len=.55, h=.56, patches=[dict(x=.64, y=.14, rx=.2, ry=.24, col="@tert", rot=-14, paint=True)])),
         tars=.09, legr=.014, toes=.09, thighR=[.06, .065, .05], talons=.008, clawK=.5, tuck="up",
         spread=dict(span=1.75, armF=.38, asp=2.0, tipC=.5, hsweep=.2), wing=dict(armK=1.1, th=(22, 72), rounded=True, n=NOTRACT),
         walk=dict(deg=24, speed=1.4, flex=22), flight=dict(speed=1.3),
         flags={"print": "bird", "shy": 5, "peck": .8},
         params={"cock": True, "hen": False},
         variants={"hen": {"scale": .92, "params": {"cock": False, "hen": True}, "colors": {"back": "#8a4a2c", "under": "#9a5632", "head": "#924e2c", "neck": "#8e4c2c", "crown": "#9a5230", "cheek": "#924e2c",
                   "throat": "#9a5632", "rump": "#86482a", "vent": "#9a5632", "thigh": "#8a4c2c", "disc": "#965030", "wing": "#5a3424", "cov": "#5a3424", "wpad": "#563222", "sec": "#543020",
                   "prim": "#4e2e1e", "primTip": "#3e2418", "tert": "#6e4430", "tertTip": "#6e4430", "tail": "#4e2e1e", "tailTip": "#3e2418", "eye": "#5a3a22", "bill": "#4a3a30", "billLo": "#4a3a30", "leg": "#8a6a4a",
                   "covTip": "#5a3424", "gcov": "#5a3424", "gcovTip": "#4e2e1e", "secTip": "#4a2c1e"}}},
         coats=[{"name": "Andean cock-of-the-rock"},
                {"name": "Guianan cock-of-the-rock", "back": "#f08a1c", "under": "#f4921e", "head": "#f6961e", "neck": "#f4921e", "crown": "#f89a20", "cheek": "#f6961e", "throat": "#f4921e",
                 "rump": "#ee881c", "vent": "#f4921e", "thigh": "#ea861c", "disc": "#f89a20", "tert": "#f08a1c", "wing": "#3a2a1e", "cov": "#e8841c", "wpad": "#2e241c", "eye": "#f0a030"}],
         marks=[P("b", "backO", [-.02, .1, 0], [.2, .06, .13], "@back", k=.02, kc=.02)],
         extra=chainx(disc("disc", hc, [.052, .062], [.13, .098, .026], "@disc", k=.008, kc=.004, rot=-4, when="cock"),
                      disc("discH", hc, [.045, .05], [.08, .06, .026], "@disc", k=.012, kc=.004, rot=-8, when="hen")))))

# =====================================================================================================================
# THE NORTHERN CARDINAL
# =====================================================================================================================
@sp
def cardinal():
    # the northern cardinal (Cardinalis cardinalis) of the gardens and thickets of eastern North America down to Mexico
    # and Belize (~22 cm, 45 g): the cock RED all over, duller on the back and wings; the pointed CREST; the BLACK MASK
    # round the bill, through the lores to the eye and down the chin; the thick, conical RED-ORANGE bill; a long tail. The
    # hen buff-brown, warm buff below, red-tinged on the crest, wings and tail, her mask greyish, the bill as red
    c = pal("#b0242a", "#d0222a", head="#d42430", wing="#a02228", tail="#90202a", bill="#ee6a2e", billLo="#e6602a", leg="#a8807a",
            crown="#d82a30", cheek="#d42430", throat="#d0222a", neck="#c42228", crest="#d42a30", crestT="#c0242a", blk="#121214",
            cov="#a42228", wpad="#9a2026", primTip="#6a181e", tailTip="#7a1a20", vent="#c4242a", thigh="#c02228", eye="#120c0a", lid="#141214", talon="#5a4440")
    hc, hr = [.17, .148], [.072, .066, .062]
    crest = fan_crest("crest", hc, hr, [(.022, .05), (.004, .058), (-.016, .058), (-.034, .052), (-.05, .042)], [26, 36, 46, 56, 64], [.055, .08, .105, .125, .12],
                      [.026, .028, .028, .026, .024], "@crest", "@crestT", outline="flight", curve=.08, seed=35, roll=50, zo=.006, n=9)
    make("cardinal", "a northern cardinal cock in a garden thicket: the red bird of eastern North America, south to Mexico and Belize (~22 cm) -- red all over, duller on the back and wings; the pointed crest; the black mask round the bill, through the lores to the eye and down the chin; the thick conical red-orange bill of a seed-cracker; the long tail. Variant: hen (buff-brown, warm buff below, red-tinged on the crest, wings and tail, the mask greyish, the bill as red). Coats: northern cardinal, pyrrhuloxia (the desert cardinal: grey, red face and crest, the stubby yellow bill). (rework/showbirds/showbirds.py)",
         .22, c, lid="@lid", eye=.013, sink=.76, socket=1.08,
         bill=dict(len=.078, r=.042, droop=12, curve=6, depth=1.3, prof=.95, wK=.82, upK=.72, loK=.62, tipW=.08, lowTip=.92),
         **M_(SMALL, dict(mesh=[5600, 1100], focus={"head": 3}, tilt=30, trunk=[.19, .12, .115], breast=[.125, .12, .11], bc=[.08, -.01],
         neck=[[.1, .06, .085], [.14, .1, .08]], head=hc, hr=hr,
         tail=dict(len=.42, w=.06, n=7, ang=-10, spread=.2, lens=[.9, .97, 1.0, .97, .9]),
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip")),
         tars=.1, legr=.012, toes=.09, thighR=[.05, .055, .04], talons=.006, clawK=.5, tuck="up",
         spread=dict(span=1.4, armF=.36, asp=2.0, tipC=.55, hsweep=.15), wing=dict(armK=1.0, th=(22, 72), rounded=True, n=NOTRACT),
         walk=dict(deg=26, speed=2.0, flex=24), flight=dict(speed=1.6),
         flags={"print": "bird", "shy": 5, "peck": 1.1},
         variants={"hen": {"scale": .97, "colors": {"back": "#9a8a6e", "under": "#c8aa86", "head": "#a89476", "neck": "#9e8c70", "crown": "#b0705a", "cheek": "#a89476",
                   "throat": "#c4a684", "vent": "#cdb294", "thigh": "#c4a684", "rump": "#968668", "crest": "#b8603e", "crestT": "#a84e34", "blk": "#4e4648",
                   "wing": "#a0503e", "cov": "#a0503e", "wpad": "#8e4838", "sec": "#984a3a", "prim": "#8a4436", "primTip": "#5e3428", "tail": "#94443a", "tailTip": "#7a3a30",
                   "covTip": "#9a4c3c", "gcov": "#984a3a", "gcovTip": "#8a4436", "secTip": "#7a3e32"}}},
         coats=[{"name": "northern cardinal"},
                {"name": "pyrrhuloxia", "back": "#8e8c8e", "under": "#a8a4a4", "head": "#9a9698", "neck": "#8e8c8e", "rump": "#8a8888", "vent": "#b0aaa8", "thigh": "#a8a4a4",
                 "wing": "#868488", "cov": "#868488", "wpad": "#7a787c", "sec": "#7e7c80", "prim": "#747276", "primTip": "#5a585c", "tail": "#a82a2e", "tailTip": "#7a2024",
                 "cheek": "#9a9698", "crown": "#9a9698", "crest": "#c8282e", "crestT": "#b0242a", "blk": "#c8282e", "throat": "#c8303a", "bill": "#e8c040", "billLo": "#e0b838"}],
         marks=[P("h", "mask", [.072, -.03, 0], [.04, .058, .064], "@blk"),
                P("h", "maskE", [.045, -.002, .045], [.034, .026, .024], "@blk", mirror=True),
                P("h", "chin", [.05, -.058, 0], [.04, .03, .04], "@blk"),
                P("b", "backD", [-.02, .08, 0], [.17, .05, .1], "@back", k=.015, kc=.015)],
         extra=crest)))

# =====================================================================================================================
# THE GOLDEN PHEASANT
# =====================================================================================================================
@sp
def golden_pheasant():
    # the golden pheasant (Chrysolophus pictus) of the mountain forests of western central China (the cock ~1 m, two
    # thirds of it tail; 600 g): the silky GOLDEN CREST laid back over the nape; the CAPE (tippet) of ORANGE feathers each
    # barred blue-black at its end, fanned round the neck in display; the green mantle, the golden-yellow rump, the
    # SCARLET underparts; the dark red scapulars and blue tertials; the very LONG tail, cinnamon-buff barred black; the
    # pale yellow eye, yellow bill and legs. The hen mottled and barred brown, her tail half as long
    c = pal("#2a6a3c", "#d8281a", head="#f0c030", wing="#5a4632", tail="#b8884a", bill="#e8d070", billLo="#e0c868", leg="#d0b860",
            crown="#f4c836", cheek="#eaa452", throat="#e09a50", neck="#f08a20", rump="#f0c040", vent="#c42418", thigh="#c02418",
            cov="#7a1e1c", wpad="#6a1c1a", tert="#1e2e7a", tertTip="#2a3a8a", sec="#5a4632", secTip="#8a7050", prim="#4a3a2a", primTip="#3a2e22",
            tailTip="#7a5430", cape="#f08a1e", capeT="#141a2e", crest="#f0c030", crestT="#f6d250", eye="#f0e480", lid="#e0b860", talon="#7a6a4a")
    hc, hr = [.142, .137], [.032, .028, .026]
    crest = fan_crest("crest", hc, hr, [(.026, .018), (.014, .024), (.002, .027), (-.01, .026), (-.02, .022)], [84, 92, 99, 106, 112], [.05, .07, .085, .09, .085],
                      .018, "@crest", "@crestT", outline="flight", curve=.08, seed=37, roll=35, zo=.005, n=12, vary=.15)
    tippet = cape("cape", [hc[0] - .01, hc[1] - .012], .026, 8, 88, [.11, .11, .105, .1, .094, .086, .076, .064], .022, "@cape", "@capeT",
                  down=(-1.1, -1.), out=.5, bone="neck2", n=22, bars={"n": 3, "dark": .7}, outline="round", curve=.1)
    make("golden-pheasant", "a golden pheasant cock of the mountain forests of western central China (~1 m, two thirds of it tail): the silky golden crest laid back over the nape; the cape of orange feathers each barred blue-black at its end, round the neck (fanned like a shield in display); the green mantle, the golden-yellow rump, the scarlet underparts; the dark red scapulars and blue tertials; the very long tail, cinnamon-buff finely barred black; the pale yellow eye, the yellow bill and legs. Variant: hen (mottled and barred brown, the tail half as long). Coats: golden pheasant, yellow golden (the aviary mutation: the scarlet yellow), Lady Amherst's pheasant (the white cape barred black, the white belly, the long white tail barred black, a red crest). (rework/showbirds/showbirds.py)",
         1.0, c, eye=.02, sink=.7, socket=1.08, lid="@lid",
         bill=dict(len=.028, r=.012, droop=20, curve=8, depth=1.2, prof=.8, wK=.85, upK=.72, loK=.55, tipW=.15),
         **M_(MED, dict(mesh=[6500, 1500], focus={"head": 4}, cell=.0024, tilt=8, trunk=[.12, .065, .06], breast=[.075, .066, .06], bc=[.06, -.004],
         rumpR=[.06, .05, .055], ventR=[.05, .04, .045],
         neck=[[.08, .045, .04], [.115, .095, .03]], head=hc, hr=hr, neckK=[.03, .025],
         tail=dict(len=.66, w=.032, n=8, ang=10, spread=.045, lens=[.5, .78, 1.0, .78, .5], bars={"n": 26, "dark": .6}),
         fold=dict(S=[.05, .025, .055], T=[-.13, .0, .035], H=.055, w=.028,
                   pad=PAD(col="@wpad", tipCol="@primTip", tip=False, h=.52, patches=[dict(x=.62, y=.28, rx=.22, ry=.36, col="@tert", rot=-6, paint=True),
                                                                   dict(x=.78, y=.7, rx=.2, ry=.3, col="@sec", rot=-6, paint=True)])),
         tars=.075, legr=.0065, toes=.05, thighR=[.035, .04, .028], talons=.006, clawK=.5, tuck="back",
         spread=dict(span=.75, armF=.38, asp=2.0, tipC=.6, hsweep=.12), wing=dict(armK=.8, th=(12, 58), rounded=True, tert=.5, hand=.3, n=NOTRACT),
         walk=dict(deg=22, speed=1.1, flex=22), flight=dict(flyTurn={"neck": -35, "head": 30, "tail": 6}), tailBone=True,   # (+: the tail turned DOWN aloft -- it rose ~20 deg with -6, fell ~10 with 12)
         flags={"print": "bird", "shy": 7, "peck": 1.1},
         params={"cock": True, "hen": False},
         variants={"hen": {"scale": .68, "params": {"cock": False, "hen": True},
                           "colors": {"back": "#8a6a44", "under": "#b8986a", "rump": "#8a6a44", "vent": "#b09068", "neck": "#9a7a50", "head": "#9a7a50", "crown": "#8a6a44",
                                      "cheek": "#b09068", "throat": "#c0a478", "thigh": "#b09068", "tail": "#8a6a44", "tailTip": "#5a4430", "cov": "#7e6040", "wpad": "#74583a",
                                      "gcov": "#7a5c3e", "gcovTip": "#c0a070", "sec": "#6a5438", "secTip": "#a88c62", "prim": "#5e4a34", "primTip": "#4a3a2a",
                                      "tert": "#7a5c3e", "tertTip": "#a88c62", "eye": "#8a7a5a", "bill": "#a89878", "billLo": "#a08e70", "leg": "#b8a888"}}},
         coats=[{"name": "golden pheasant"},
                {"name": "yellow golden pheasant", "under": "#f0c440", "vent": "#e8b838", "thigh": "#e8b838", "cov": "#b88a3a", "wpad": "#a87a32", "cheek": "#e8c070", "throat": "#e8c070"},
                {"name": "Lady Amherst's pheasant", "back": "#1e4a3a", "under": "#f2f0ea", "vent": "#eceae4", "thigh": "#eceae4", "head": "#1e4a3a", "crown": "#1e4a3a", "cheek": "#1e4a3a",
                 "throat": "#1e4a3a", "neck": "#1e4a3a", "crest": "#c82a1e", "crestT": "#a8201a", "cape": "#f2f0ea", "capeT": "#141418", "rump": "#e8b838",
                 "tail": "#e8e6e0", "tailTip": "#c0bcb4", "cov": "#1e3a4a", "wpad": "#1a3442", "tert": "#1e3a5a", "eye": "#e8e4d0"}],
         marks=[P("b", "mantle", [.035, .045, 0], [.06, .03, .045], "@back", k=.01, kc=.01),
                P("b", "rumpG", [-.07, .04, 0], [.07, .035, .05], "@rump", k=.012, kc=.012),
                P("h", "face", [.01, -.012, .018], [.022, .02, .014], "@cheek", mirror=True, k=.003, kc=.003)],
         post=tail_alt(.45, "cock", "hen"),
         extra=chainx(gated(crest, "cock"), gated(tippet, "cock")))))

# =====================================================================================================================
# THE PALM COCKATOO
# =====================================================================================================================
@sp
def palm_cockatoo():
    # the palm cockatoo (Probosciger aterrimus) of the rainforests of New Guinea and Cape York (~58 cm, up to 1.2 kg):
    # all SMOKY BLACK, a little powdery grey; the HUGE black bill, the upper mandible long and hooked, the lower not
    # closing on it (the tongue's red-and-black tip shows); the bare RED CHEEK PATCH that flushes when it is excited; the
    # long, ragged CREST of narrow feathers swept back from the crown, its tips curving up (raised in display); grey legs.
    # It drums on hollow trees with a stick it shapes for the purpose
    c = pal("#2a2c30", "#2e3034", head="#2c2e32", wing="#26282c", tail="#222428", bill="#18181a", billLo="#1c1c1e", leg="#3c3c40",
            crown="#2c2e32", cheek="#2c2e32", throat="#2a2c30", neck="#2a2c30", crest="#303236", crestT="#1e2024", cheekR="#d63238",
            wpad="#232528", primTip="#18181a", tailTip="#18181a", eye="#1a1210", lid="#3a3a3e", talon="#1e1e20")
    hc, hr = [.205, .15], [.07, .064, .058]
    PARROT["palm-cockatoo"] = .046
    crest = fan_crest("crest", hc, hr, [(.036, .042), (.02, .055), (.004, .06), (-.012, .059), (-.028, .054), (-.044, .046), (-.058, .036)],
                      [48, 56, 64, 72, 80, 88, 96], [.14, .19, .23, .25, .24, .21, .16], .014, "@crest", "@crestT",
                      outline="flight", curve=-.18, seed=39, roll=55, zo=.007, n=16, vary=.2, jitter=.25)
    nb.bird("palm-cockatoo", "a palm cockatoo (Probosciger aterrimus) in the rainforest of New Guinea or Cape York (~58 cm): all smoky black, a little powdery grey; the huge black bill, the upper mandible long and hooked, the lower not closing on it; the bare red cheek patch that flushes when it is excited; the long, ragged crest of narrow feathers swept back from the crown, its tips curving up (raised in display); grey legs, two toes forward and two back. It drums on hollow trees with a stick it shapes for the purpose. Coats: palm cockatoo, red-tailed black cockatoo (Calyptorhynchus banksii: the cheek feathered black, the short rounded crest, the tail's red panels). (rework/showbirds/showbirds.py)",
            .58, c, eye=.018, sink=.74, socket=1.08, lid="@lid",
            bill=dict(len=.09, r=.045, custom=True),
            **M_(MED, dict(mesh=[6500, 1500], focus={"head": 4}, tilt=40, trunk=[.2, .095, .088], breast=[.13, .12, .105], bc=[.07, -.005], rumpR=[.055, .05, .055], ventR=[.05, .045, .05],
            neck=[[.11, .07, .068], [.165, .1, .058]], head=hc, hr=hr,
            tail=dict(len=.34, w=.065, n=8, ang=-2, spread=.16, lens=[.86, .95, 1.0, .95, .86]),
            fold=dict(S=[.11, .065, .09], T=[-.33, .0, .055], H=.13, w=.06, pad=PAD(col="@wpad", tipCol="@primTip", out=.025, th=.032)),
            tars=.045, tib=0, gap=.008, legr=.013, toes=.075, zygo=True, thighR=[.055, .055, .046], tibia="@leg", talons=.01, clawK=.5, tuck="back",
            spread=dict(span=1.55, armF=.42, asp=2.3, tipC=.5, hsweep=.15), wing=dict(armK=1.1, th=(20, 72), rounded=True, n=NOTRACT),
            walk=dict(deg=20, speed=.8, flex=20), flight=dict(speed=1.0),
            flags={"print": "bird", "shy": 5, "peck": .7},
            coats=[{"name": "palm cockatoo"},
                   {"name": "red-tailed black cockatoo", "back": "#1a1a1c", "under": "#1e1e20", "head": "#1c1c1e", "crown": "#1c1c1e", "cheek": "#1c1c1e", "cheekR": "#1c1c1e",
                    "crest": "#1e1e20", "crestT": "#18181a", "tail": "#c8281e", "tailTip": "#141416", "bill": "#3a3a3c", "billLo": "#3a3a3c"}],
            marks=[P("h", "cheekR", [.05, -.02, .044], [.036, .027, .026], "@cheekR", mirror=True, rot=-12, k=.004, kc=.003),
                   ],
            extra=chainx(crest, parrot_bill(hc, hr, PARROT["palm-cockatoo"] / .58, "@bill", "@billLo", wz=.78)))))

# =====================================================================================================================
# THE SADDLE-BILLED STORK
# =====================================================================================================================
@sp
def saddle_billed_stork():
    # the saddle-billed stork (Ephippiorhynchus senegalensis) of the swamps and rivers of tropical Africa, the Sudd of the
    # White Nile among them: the tallest stork, ~1.5 m (2.7 m across) -- BLACK head, neck, back, wing coverts and tail,
    # WHITE body and flight feathers; the HUGE, slightly up-turned RED BILL with its broad BLACK BAND and the YELLOW
    # frontal shield, the "saddle", on top at its root; the cock's dark eye and two small yellow wattles at the bill's
    # base, the hen's yellow eye; a bare red patch on the breast; long black legs with PINK-RED hocks and feet
    c = pal("#141416", "#f4f4f0", head="#141416", wing="#141416", tail="#121214", bill="#cc2a20", billLo="#c42620", leg="#1c1c1e",
            neck="#141416", throat="#141416", cheek="#141416", crown="#141416", rump="#141416", vent="#f6f6f2", thigh="#f2f2ee",
            cov="#141416", covTip="#1c1c1e", gcov="#141416", gcovTip="#1e1e20", sec="#f4f4f0", secTip="#ecece8", prim="#f2f2ee", primTip="#e6e6e2",
            wpad="#161618", saddle="#f2c820", knee="#d8606a", red="#c8323a", eye="#3a2418", lid="#1c1c1e", talon="#1a1a1a")
    hc, hr = [.31, .425], [.048, .038, .034]
    b = dict(len=.235, r=.03, droop=10, curve=-7, depth=1.25, prof=.7, wK=.66, upK=.82, loK=.6, tipW=.1, lowTip=.97)
    BAND["saddle-billed-stork"] = (.3, .52, "#141414")
    tars, legx = .27, .01
    def hocks(B, M, R, u):   # (the pink-red "knees", the intertarsal joints, and the feet: painted over the black leg)
        return [ell("hock", [legx * u, (tars + .01) * u, .045 * u], [.018 * u, .03 * u, .018 * u], "@knee", k=.002 * u, kc=.002 * u, bone="tarsL", mirror=True, op="paint")]
    head = lumps("saddle", hc, [(hr[0] * .9 + .03, .014, 0, .042, .01, .019, -10)], "@saddle", k=.003, kc=.0015)
    wat = lumps("wattle", hc, [(hr[0] * .78, -hr[1] * .55, .014, .008, .013, .006, 10)], "@saddle", k=.003, kc=.0015, when="cock", mirror=True)
    make("saddle-billed-stork", "a saddle-billed stork (Ephippiorhynchus senegalensis) wading a swamp of tropical Africa -- the Sudd of the White Nile among them: the tallest stork, ~1.5 m tall and 2.7 m across; the black head, neck, back, wing coverts and tail, the white body and flight feathers (in flight a white wing with a black band along it); the huge, slightly up-turned red bill with its broad black band and the yellow frontal shield, the saddle, on top at its root; the cock's dark eye and two small yellow wattles at the bill's base; a bare red patch on the breast; long black legs with pink-red hocks. Variant: hen (the yellow eye, no wattles). Coats: saddle-billed stork, jabiru (Jabiru mycteria of the Americas: all white, the bare black head and neck, the red band at the neck's base, the black bill). (rework/showbirds/showbirds.py)",
         1.45, c, eye=.016, sink=.7, socket=1.08, lid="@lid", bill=b,
         **M_(BIG, dict(mesh=[9000, 2000], focus={"head": 4, "neck": 2, "neck2": 2}, tilt=2, trunk=[.2, .105, .1], breast=[.12, .1, .095], bc=[.1, 0],
         neck=[[.15, .05, .05], [.21, .15, .036], [.25, .27, .029], [.28, .37, .026], [.3, .405, .025]], head=hc, hr=hr, neckK=[.03, .016],
         tail=dict(len=.12, w=.06, n=6, ang=-6, spread=.3),
         fold=dict(S=[.1, .045, .105], T=[-.28, -.02, .065], H=.11, w=.05,
                   pad=PAD(col="@wpad", tipCol="@primTip", tip=False, dx=-.015, len=.58, h=.62,
                           patches=[dict(x=.62, y=.72, rx=.46, ry=.3, col="@sec", rot=-4, paint=True), dict(x=.9, y=.5, rx=.2, ry=.5, col="@prim", rot=-4, paint=True)])),
         tars=tars, tib=.22, legr=.0105, legx=legx, legz=.045, toes=.09, tibia="@leg", tuck="trail",
         spread=dict(span=1.85, armF=.5, asp=3.0, tipC=.62, hsweep=.08, fingered=True, kink=.08), wing=dict(armK=1.45, th=(15, 80), hand=.42, rounded=True, n=NOTRACT),
         walk=dict(deg=20, speed=.5, flex=26), flight=dict(speed=.55, flyTurn={"neck": -62, "head": 66}),
         flags={"print": "bird", "shy": 8, "peck": .45, "shore": True},
         params={"cock": True}, variants={"hen": {"scale": .95, "params": {"cock": False}, "colors": {"eye": "#f0d020"}}},
         coats=[{"name": "saddle-billed stork"},
                {"name": "jabiru", "back": "#f4f4f0", "wing": "#f4f4f0", "cov": "#f2f2ee", "covTip": "#ecece8", "gcov": "#f2f2ee", "gcovTip": "#ecece8", "wpad": "#eeeeea",
                 "tail": "#f2f2ee", "tailTip": "#ecece8", "rump": "#f2f2ee", "bill": "#1c1c1e", "billLo": "#1c1c1e", "saddle": "#1c1c1e", "red": "#d02a2a", "knee": "#1c1c1e", "band": "#1c1c1e"}],
         marks=[P("b", "breastR", [.17, -.02, 0], [.025, .035, .03], "@red", k=.004, kc=.003),
                P("b", "mantle", [-.02, .085, 0], [.2, .04, .09], "@back", k=.008, kc=.008),
                P("b", "flank", [-.02, -.04, 0], [.24, .06, .12], "@under", k=.01, kc=.01)],
         extra=chainx(hocks, head, wat))))

# =====================================================================================================================
# THE KING VULTURE
# =====================================================================================================================
@sp
def king_vulture():
    # the king vulture (Sarcoramphus papa) of the lowland forests from southern Mexico to Argentina (~75 cm, 1.7-2 m
    # across): the body WHITE-CREAM, the flight feathers, rump and tail BLACK, the thick GREY RUFF round the neck's foot;
    # the BARE HEAD painted orange, red, purple and yellow -- the crown red, the face and the side of the head purple,
    # the neck orange-yellow, wrinkled; the orange fleshy CARUNCLE lumped on the cere over the bill; the heavy hooked
    # bill black at its root, red-orange at the tip; the WHITE eye in a red ring; grey legs
    c = pal("#ece2cc", "#f2ecdc", head="#e05a2a", wing="#efe6d4", tail="#141416", bill="#1c1a1a", billLo="#1c1a1a", leg="#9a9a9c",
            crown="#d43626", cheek="#7a4a8c", throat="#e87e3a", neck="#f0a430", rump="#18181a",
            cov="#efe6d4", covTip="#e8dcc4", gcov="#161618", gcovTip="#1e1e20", sec="#141416", secTip="#101012", prim="#121214", primTip="#0e0e10",
            wpad="#161618", ruff="#5a5a62", car="#f06a1e", billTip="#e8502a", eye="#f4f2ea", lid="#d02a24", talon="#2a2a2a", wrinkle="#c84a2a")
    hc, hr = [.31, .245], [.058, .046, .043]
    car = lumps("car", hc, [(hr[0] * .95 + .006, .016, 0, .022, .013, .015, -10), (hr[0] * 1.1 + .014, .024, .005, .014, .012, .011, 20),
                            (hr[0] * 1.0 + .006, .031, -.007, .013, .011, .01, -30), (hr[0] * 1.2 + .022, .018, -.004, .01, .009, .008, 40)], "@car", k=.004, kc=.002)
    make("king-vulture", "a king vulture (Sarcoramphus papa) on a forest branch, anywhere from southern Mexico to Argentina (~75 cm, up to 2 m across): the body white-cream, the flight feathers, rump and tail black, the thick grey ruff round the neck's foot; the bare head painted orange, red, purple and yellow -- the crown red, the face and the side of the head purple, the neck orange-yellow and wrinkled; the orange fleshy caruncle lumped on the cere over the bill; the heavy hooked bill black at its root, red-orange at the tip; the white eye in a red ring; grey legs. It soars low over the canopy and finds carrion by smell after the turkey vultures. Variant: juvenile (dark grey-brown all over, the head dusky, no caruncle). (rework/showbirds/showbirds.py)",
         .75, c, eye=.024, sink=.7, socket=1.08, lid="@lid",
         bill=dict(len=.07, r=.03, droop=6, curve=6, depth=1.5, prof=.65, wprof=.85, hook=.014, hookR=.7, tipW=.32, lowTip=.8, tip="@billTip", tipAt=.42),
         **M_(BIG, dict(mesh=[7000, 1500], focus={"head": 4}, cell=.0045, tilt=26, trunk=[.25, .14, .14], breast=[.14, .13, .125], bc=[.11, -.015],
         neck=[[.15, .1, .065], [.2, .16, .042], [.245, .21, .034], [.28, .235, .03]], head=hc, hr=hr,
         tail=dict(len=.18, w=.08, n=6, ang=-12, spread=.3),
         fold=dict(S=[.12, .09, .15], T=[-.4, .0, .07], H=.17, w=.075, pad=PAD(col="@wpad", tipCol="@primTip", len=.52, dx=-.04, out=.026, th=.036,
                   patches=[dict(x=.22, y=.32, rx=.3, ry=.42, col="@cov", rot=-6, paint=True)])),
         tars=.11, legr=.02, toes=.09, legz=.065, tuck="back", thighR=[.085, .1, .06], talons=.016, clawK=.55,
         spread=dict(span=2.4, armF=.55, asp=2.5, tipC=.72, hsweep=.04, fingered=True, kink=.06), wing=dict(armK=1.4, th=(15, 80), hand=.42, rounded=True, n=NOTRACT),
         walk=dict(deg=20, speed=.5, flex=20), flight=dict(speed=.45, flyTurn={"neck": 15, "head": 5}),
         flags={"print": "bird", "shy": 9, "peck": .6},
         params={"adult": True},
         variants={"juvenile": {"params": {"adult": False}, "colors": {"back": "#3a3634", "under": "#4a4644", "wing": "#363230", "cov": "#3a3634", "covTip": "#423e3a", "wpad": "#2e2a28",
                   "head": "#4a3e3e", "crown": "#3e3434", "cheek": "#4a3e44", "throat": "#5a4a46", "neck": "#5a4a44", "ruff": "#3a3634", "eye": "#6a5a4a", "lid": "#4a3e3e",
                   "billTip": "#3a3634", "vent": "#4a4644", "thigh": "#4a4644", "wrinkle": "#4a3e3e"}}},
         coats=[{"name": "king vulture"}],
         marks=[("m", "ruff", [.195, .158, 0], [.058, .044, .068], "@ruff", {"k": .012, "kc": .004, "bone": "neck", "lumps": {"amp": .007, "size": .016}}),   # (the thick grey collar round the neck's foot, above the body)
                ("m", "ruffB", [.17, .135, 0], [.07, .05, .095], "@ruff", {"k": .012, "kc": .004, "bone": "neck", "lumps": {"amp": .006, "size": .018}}),
                P("h", "crownR", [-.004, .03, 0], [.05, .022, .04], "@crown", k=.004, kc=.004),
                P("h", "face", [.018, -.004, .032], [.035, .026, .016], "@cheek", mirror=True, k=.004, kc=.004),
                P("h", "nape", [-.045, -.01, 0], [.03, .04, .045], "@throat", k=.006, kc=.006),
                P("m", "neckW", [.235, .205, .03], [.03, .02, .012], "@wrinkle", bone="neck2", mirror=True, k=.003, kc=.002),
                P("b", "backC", [-.02, .1, 0], [.22, .06, .12], "@back", k=.02, kc=.02)],
         extra=gated(car, "adult"))))

# =====================================================================================================================
# THE ELEPHANT BIRD
# =====================================================================================================================
@sp
def elephant_bird():
    # the elephant bird (Aepyornis maximus; its kin Vorombe titan the biggest) of Madagascar, EXTINCT about 1000 years ago
    # (the last radiocarbon dates ~1000-1200 CE; people hunted them and took their eggs, the forests changed): the
    # heaviest bird that ever lived, ~3 m tall with the head raised and 500-800 kg -- a vast rounded body on MASSIVE,
    # pillar-like legs, the tibia long and thick, the tarsus short and stout, three broad toes; a long, thick neck held
    # up in a gentle S; the small head with a stout, straight, pointed bill; VESTIGIAL WINGS, tiny stubs hidden in the
    # plumage; the HAIR-LIKE coat of long loose feathers (as its kin the kiwi's and the moa's). Its egg, up to 10 litres,
    # was the biggest of any animal. The plumage colour is unknown: drawn in a dull forest brown
    c = pal("#4e3e2e", "#5a4836", head="#46382a", wing="#4e3e2e", tail="#4e3e2e", bill="#8a7a62", billLo="#7a6a54", leg="#4a443c",
            neck="#4a3a2c", throat="#54432f", cheek="#46382a", crown="#3e3226", thigh="#4e3e2e", talon="#3a342c", eye="#2a1a10", lid="#3e3022",
            stub="#4a3a2c", stubT="#6a5440")
    stub = bplumes("stub", [[.08 - .02 * i, .02 - .01 * i, .17] for i in range(4)], [[-.4, -1, .25] for i in range(4)], [.12, .13, .12, .1], .04, "@stub", "@stubT",
                   n=6, curve=-.05, camber=.06, outline="round", seed=45, vary=.3, jitter=.3)
    make("elephant-bird", "an elephant bird (Aepyornis maximus) of Madagascar, EXTINCT about 1000 years ago (the last radiocarbon dates ~1000-1200 CE: hunted, their giant eggs taken, the forests changing): the heaviest bird that ever lived (its kin Vorombe titan the biggest of all), ~3 m tall with the head raised and 500-800 kg -- a vast rounded body on massive pillar-like legs, the thigh and drumstick long and thick, the tarsus short and stout, three short broad toes; a thick neck about as long as the body, carried in an S; the small head with a stout, straight, pointed bill; vestigial wings, tiny stubs hidden in the plumage; the hair-like coat of long loose feathers (as its kin the kiwi's and the moa's). Its egg, up to 10 litres, was the biggest of any animal. The plumage colour is unknown: drawn in a dull forest brown. Coats: brown, dark, Mullerornis (the slender small elephant bird, ~1.5 m: greyer). (rework/showbirds/showbirds.py)",
         2.7, c, eye=.022, sink=.6, socket=1.08, lid="@lid",
         bill=dict(len=.06, r=.024, droop=8, curve=2, depth=1.05, prof=.65, wK=1.0, upK=.74, loK=.55, tipW=.22, rnd=.25),
         **M_(BIG, dict(mesh=[9000, 2400], focus={"head": 6, "tarsL": 3, "tarsR": 3}, tilt=8, trunk=[.27, .2, .21], breast=[.18, .18, .18], bc=[.12, -.02],
         rumpR=[.15, .15, .16], ventR=[.12, .12, .13],
         neck=[[.19, .1, .11], [.25, .17, .088], [.26, .26, .074], [.285, .34, .064], [.31, .38, .058]], head=[.335, .405], hr=[.052, .044, .04], neckK=[.07, .05],   # (2026-12-21: the neck about the body's length, thick, in an S -- not the moa's stalk)
         tail=dict(len=.04, w=.03, n=3, ang=-30, spread=.3),
         fold=dict(S=[.12, .06, .15], T=[-.1, -.02, .12], H=.08, w=.04, pad=None, lay=False),
         tars=.14, tib=.22, legr=.038, legz=.1, tibK=2.3, ankK=1.15, heel=.01, toes=.11, toeR=.8, toeDz=(.55, -.45), toeIK=.9, toePads=True, noHallux=True,   # (elephantine: tarsus ~20 cm thick, short broad toes)
         thighR=[.17, .2, .13], tibia="@thigh", talons=.022, clawK=.6,
         flightless=True, wing=dict(armK=.3, th=(20, 70), rounded=True, hand=.3),
         walk=dict(deg=18, speed=.45, flex=18),
         flags={"print": "bird", "shy": 3, "peck": .5},
         coat=dict(hair("#6e563c", "#2e2218", "#86684a", length=.22, gap=.03, r=.008, vary=.16), lean=.97),
         pats={**hair_pats("tibia"), "neckA": {"coat": .66}, "neckB": {"coat": .58}},   # (the neck's coat shorter: on an upright neck the long quills stood out behind it like spines)
         coats=[{"name": "elephant bird"},
                {"name": "elephant bird, dark", "back": "#3a2e24", "under": "#44362a", "head": "#342a20", "neck": "#3a2e24", "thigh": "#3a2e24", "stub": "#3a2e24"},
                {"name": "Mullerornis", "scale": .5, "back": "#5e5850", "under": "#6a6258", "head": "#56504a", "neck": "#5a544c", "thigh": "#5e5850", "stub": "#5a544c", "stubT": "#7a7268"}],
         marks=[P("b", "backD", [-.04, .12, 0], [.22, .08, .15], "@back", k=.03, kc=.03)],
         extra=stub, post=nowing())))

# =====================================================================================================================
# =====================================================================================================================
# ROUND 2 (2026-12-21): THE BLUE JAY, THE RED-BACKED SHRIKE, THE RED CROSSBILL
# =====================================================================================================================
@sp
def blue_jay():
    # the blue jay (Cyanocitta cristata) of the woods and gardens of eastern and central North America (~28 cm, 85 g):
    # a crow's build -- BLUE above, the pointed blue CREST, the face and underparts greyish WHITE, a BLACK NECKLACE from
    # the nape round the throat; the wings and long tail bright blue BARRED black, the secondaries and the tail's
    # corners TIPPED WHITE (the white bar across the folded wing); a stout black bill, black legs
    c = pal("#3e6cb4", "#eceef0", head="#5e8ccc", wing="#3c78d0", tail="#3e7ad2", bill="#18181a", billLo="#1c1c1e", leg="#26262a",
            crown="#5e8ccc", cheek="#e8eaee", throat="#f0f0f2", neck="#5e8ccc", crest="#6290d0", crestT="#4e7cbc", blk="#141416", wht="#f6f6f4",
            cov="#4a84d4", covTip="#4a84d4", gcov="#3c78d0", gcovTip="#f4f4f2", sec="#3a76d0", secTip="#f4f4f2", prim="#2e64b8", primTip="#1e2a44",
            tert="#3a76d0", tertTip="#f4f4f2", wpad="#4680d0", tailTip="#3a72c8", tailW="#f4f4f2", vent="#f2f2f2", thigh="#e4e6ea", rump="#6a8cba", eye="#141010", lid="#202024", talon="#1a1a1c")
    hc, hr = [.205, .14], [.078, .068, .066]
    crest = fan_crest("crest", hc, hr, [(.026, .056), (.008, .064), (-.012, .064), (-.03, .058), (-.046, .048)], [30, 40, 50, 60, 68], [.055, .085, .105, .11, .09],
                      .026, "@crest", "@crestT", outline="flight", curve=.06, seed=41, roll=50, zo=.006, n=9)
    make("blue-jay", "a blue jay (Cyanocitta cristata) of the woods and gardens of eastern and central North America (~28 cm): a crow's build -- blue above with a pointed blue crest, the face and underparts greyish white, a black necklace from the nape round the throat; the wings and long tail bright blue barred black, the secondaries and the tail's corners tipped white (a white bar across the folded wing); the stout black bill, black legs. Coat: Steller's jay (Cyanocitta stelleri of the western mountains: the head, crest and breast sooty black, the body deep blue). (rework/showbirds/showbirds.py)",
         .28, c, lid="@lid", **SONG,
         bill=dict(len=.09, r=.03, droop=6, curve=8, depth=1.1, prof=.85, wK=.8, upK=.72, loK=.55, tipW=.08, lowTip=.9),
         **M_(SMALL, dict(mesh=[5600, 1200], focus={"head": 3}, tilt=20, trunk=[.2, .118, .11], breast=[.13, .112, .104], bc=[.09, -.01],
         neck=[[.12, .06, .08], [.17, .095, .07]], head=hc, hr=hr,
         tail=dict(len=.42, w=.068, n=8, ang=0, spread=.22, lens=[.85, .95, 1.0, .95, .85], band={"f0": .86, "f1": 1.0, "col": "@tailW"}),
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip",
                   patches=[dict(x=.16 + .11 * i, y=.6, rx=.018, ry=.17, col="@blk", rot=-12, paint=True) for i in range(5)] +
                           [dict(x=.5, y=.78, rx=.4, ry=.07, col="@wht", paint=True)])),
         tars=.11, legr=.011, toes=.09, thighR=[.05, .055, .04], talons=.006, clawK=.5, tuck="up",
         spread=dict(span=1.55, armF=.42, asp=2.0, tipC=.6, hsweep=.12, fingered=True),
         wing=dict(armK=1.1, th=(18, 72), rounded=True, n=NOTRACT, sbars=dict(n=6, w=.06, col="@blk"), pbars=dict(n=5, w=.06, col="@blk")),
         walk=dict(deg=24, speed=1.8, flex=22), flight=dict(speed=1.5),
         flags={"print": "bird", "shy": 5, "peck": 1.0},
         coats=[{"name": "blue jay"},
                {"name": "Steller's jay", **{k: "#1e2028" for k in ("head", "crown", "cheek", "throat", "neck", "crest", "crestT", "blk")},
                 "under": "#3a62a8", "vent": "#3a62a8", "thigh": "#34589a", "back": "#2e4c84", "rump": "#3a5c98",
                 **{k: "#2e5ab0" for k in ("wing", "cov", "covTip", "gcov", "gcovTip", "wpad", "sec", "secTip", "tert", "tertTip", "tail", "tailTip", "tailW")}, "wht": "#2e5ab0"}],
         marks=[P("h", "face", [.03, -.03, .04], [.05, .04, .03], "@cheek", mirror=True, k=.006, kc=.005),
                P("h", "lore", [.062, .004, .03], [.016, .008, .016], "@blk", mirror=True, k=.002, kc=.0015),
                P("h", "neckl0", [-.03, -.03, .055], [.016, .05, .03], "@blk", mirror=True, rot=-30, k=.002, kc=.002),
                P("h", "neckl1", [.0, -.075, .04], [.06, .012, .04], "@blk", mirror=True, rot=-8, k=.002, kc=.002),
                P("b", "breastW", [.08, -.05, 0], [.1, .06, .09], "@under", k=.01, kc=.008),
                P("b", "backD", [.0, .075, 0], [.22, .065, .115], "@back", k=.012, kc=.01),
                P("b", "mantle", [.1, .075, 0], [.1, .06, .1], "@back", k=.012, kc=.01)],
         extra=crest)))

@sp
def shrike():
    # the red-backed shrike (Lanius collurio) of the thorny hedges and scrub of Europe and western Asia, wintering in
    # Africa (~17 cm, 28 g): the 'butcher bird' that spikes its prey on thorns -- the cock's crown and nape ASH-GREY, the
    # bold BLACK MASK from the bill through the eye, the back and wings CHESTNUT, the underparts washed PINK, the throat
    # white; the long black tail with white sides; the stout HOOKED black bill with its tooth. The hen brown, finely
    # scalloped below, her mask brown
    c = pal("#a0583a", "#f0d8d0", head="#9aa2aa", wing="#8a4a32", tail="#1c1c1e", bill="#141416", billLo="#202022", leg="#2a2a2e",
            crown="#9aa2aa", cheek="#f0e8e4", throat="#f8f4f0", neck="#9aa2aa", blk="#121214", wht="#f6f4f0", rump="#9aa2aa",
            cov="#a0583a", covTip="#a65e40", gcov="#94502e", gcovTip="#b0704e", sec="#5a3626", secTip="#a8704e", prim="#3a2a24", primTip="#241c18",
            tert="#4a2e22", tertTip="#b47a56", wpad="#9a5436", tailTip="#1a1a1c", vent="#f6ece6", thigh="#ead2c8", eye="#120c0a", lid="#141416", talon="#141416")
    hc, hr = [.19, .135], [.07, .062, .06]
    make("shrike", "a red-backed shrike cock (Lanius collurio) on a thorn bush in Europe or western Asia (~17 cm), wintering in Africa: the 'butcher bird' that spikes its prey on thorns -- the crown and nape ash-grey, the bold black mask from the bill through the eye, the back and wings chestnut, the underparts washed pink, the throat white; the long black tail with white sides; the stout hooked black bill with its tooth. Variant: hen (brown, the underparts scalloped, the mask brown). Coat: great grey shrike (Lanius excubitor, a third bigger: grey above, white below, the black mask and wings with a white bar). (rework/showbirds/showbirds.py)",
         .17, c, lid="@lid", **SONG,
         bill=dict(len=.085, r=.034, droop=8, curve=10, depth=1.2, prof=.9, wK=.8, upK=.74, loK=.55, tipW=.12, lowTip=.85, hook=.012, hookR=.4),
         **M_(SMALL, dict(mesh=[5000, 1100], focus={"head": 3}, tilt=32, trunk=[.19, .115, .11], breast=[.12, .11, .105], bc=[.08, -.01],
         neck=[[.11, .06, .08], [.155, .095, .072]], head=hc, hr=hr,
         tail=dict(len=.42, w=.05, n=8, ang=-6, spread=.18, lens=[.85, .95, 1.0, .95, .85]),
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip", patches=[dict(x=.62, y=.5, rx=.3, ry=.4, col="@sec", paint=True)])),
         tars=.11, legr=.011, toes=.09, thighR=[.05, .055, .04], talons=.006, clawK=.6, tuck="up",
         spread=dict(span=1.4, armF=.38, asp=2.2, tipC=.5, hsweep=.2), wing=dict(armK=1.0, th=(20, 72), rounded=True, n=NOTRACT),
         walk=dict(deg=24, speed=2.0, flex=22), flight=dict(speed=1.7),
         flags={"print": "bird", "shy": 5, "peck": 1.0},
         variants={"hen": {"scale": .98, "colors": {"head": "#8a6a52", "crown": "#8a6a52", "neck": "#8a6a52", "rump": "#8a6a52", "back": "#8e6248", "blk": "#6a4a38",
                   "under": "#ece0d0", "cheek": "#ece0d0", "thigh": "#e0d0be", "cov": "#8e6248", "covTip": "#946a50", "wpad": "#86603e", "tail": "#6a4a3a", "tailTip": "#5a3e30"}}},
         coats=[{"name": "red-backed shrike"},
                {"name": "great grey shrike", "scale": 1.4, "back": "#9ea4aa", "head": "#a4aab0", "crown": "#a4aab0", "neck": "#a4aab0", "rump": "#b4b8bc",
                 "under": "#f2f2f0", "cheek": "#f2f2f0", "thigh": "#ececea", "vent": "#f4f4f2",
                 **{k: "#1c1c1e" for k in ("wing", "cov", "covTip", "gcov", "gcovTip", "wpad", "sec", "prim", "primTip", "tert")}, "secTip": "#f2f2f0", "tertTip": "#e8e8e6"}],
         marks=[P("h", "mask", [.035, .0, .05], [.065, .016, .03], "@blk", mirror=True, rot=-4, k=.002, kc=.0015),
                P("h", "maskF", [.07, .006, .0], [.014, .01, .03], "@blk", k=.002, kc=.0015),
                P("h", "throatW", [.04, -.052, 0], [.045, .025, .045], "@throat", k=.004, kc=.004),
                P("b", "breastP", [.06, -.05, 0], [.14, .07, .1], "@under", k=.01, kc=.008),
                P("b", "mantle", [.04, .075, 0], [.16, .05, .1], "@back", k=.01, kc=.008),   # (the breast's field reaches over the shoulders: the mantle painted back)
                P("h", "nape", [-.06, .0, 0], [.04, .06, .06], "@neck", k=.008, kc=.006),
                P("b", "tailSide", [-.2, .0, .03], [.05, .02, .02], "@wht", mirror=True, k=.002)])))

@sp
def crossbill():
    # the red crossbill (Loxia curvirostra) of the conifer forests round the northern world, south to the Himalaya and the
    # mountains of Central America (~16 cm, 40 g): a stocky big-headed finch -- the cock BRICK-RED, brightest on the
    # rump, the wings and short FORKED tail dark brown; the BILL'S TIPS CROSSED, the upper curving down past the lower to
    # one side, the lower up past it to the other: it prises open the scales of pine and spruce cones. The hen OLIVE-GREEN,
    # yellower on the rump
    c = pal("#b8443a", "#c84c40", head="#c44a3e", wing="#4a3a34", tail="#3e302c", bill="#3a3434", billLo="#4a4240", leg="#4a3c38",
            crown="#c44a3e", cheek="#b84438", throat="#c84c40", neck="#c04a3e", rump="#e0503e", vent="#b89a8a", thigh="#a8584c",
            cov="#4e3e36", covTip="#5e4a40", gcov="#4a3a34", gcovTip="#5a4840", sec="#42342e", secTip="#5a4a42", prim="#3a2e2a", primTip="#2a2220",
            wpad="#4a3a34", tailTip="#2e2420", eye="#120c0a", lid="#2a2020", talon="#2a2220")
    hc, hr = [.18, .14], [.074, .068, .066]
    CROSS["crossbill"] = dict(f0=.35, side=.8, lift=.85)
    make("crossbill", "a red crossbill cock (Loxia curvirostra) in the conifer forests round the northern world, south to the Himalaya and the mountains of Central America (~16 cm): a stocky big-headed finch -- brick-red, brightest on the rump, the wings and short forked tail dark brown; the bill's tips crossed, the upper curving down past the lower to one side, the lower up past it to the other, to prise open the scales of pine and spruce cones. Variant: hen (olive-green, yellower on the rump). Coat: two-barred crossbill (Loxia leucoptera: pinker, two broad white wing bars). (rework/showbirds/showbirds.py)",
         .165, c, lid="@lid", **SONG,
         bill=dict(len=.078, r=.038, droop=12, curve=20, depth=1.2, prof=.8, wK=.78, upK=.72, loK=.62, tipW=.08, lowTip=.97),
         **M_(SMALL, dict(mesh=[5000, 1100], focus={"head": 4}, tilt=28, trunk=[.2, .128, .122], breast=[.13, .122, .116], bc=[.08, -.01],
         neck=[[.11, .06, .085], [.15, .1, .08]], head=hc, hr=hr,
         tail=dict(len=.3, w=.05, n=8, ang=-6, spread=.25, lens=[1.0, .9, .78, .9, 1.0]),
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip")),
         tars=.08, legr=.011, toes=.09, thighR=[.05, .055, .04], talons=.007, clawK=.6, tuck="up",
         spread=dict(span=1.6, armF=.36, asp=2.4, tipC=.4, hsweep=.3), wing=dict(armK=1.0, th=(22, 72), pointed=True, n=NOTRACT),
         walk=dict(deg=22, speed=2.0, flex=22), flight=dict(speed=1.8),
         flags={"print": "bird", "shy": 4, "peck": 1.2},
         variants={"hen": {"scale": .98, "colors": {k: v for k, v in [("back", "#7a8248"), ("under", "#9aa060"), ("head", "#868c52"), ("crown", "#868c52"), ("cheek", "#7e8450"),
                   ("throat", "#9aa060"), ("neck", "#808850"), ("rump", "#c8c048"), ("thigh", "#8a8e5a"), ("vent", "#a8a888")]}}},
         coats=[{"name": "red crossbill"},
                {"name": "two-barred crossbill", "back": "#c85a60", "under": "#d8646a", "head": "#d6626a", "crown": "#d6626a", "rump": "#e8707a",
                 "wing": "#1e1a1c", "cov": "#1e1a1c", "covTip": "#f2f0ee", "gcov": "#1e1a1c", "gcovTip": "#f2f0ee", "tertTip": "#f2f0ee", "wpad": "#1e1a1c", "bar": "#f2f0ee"}],
         marks=[P("b", "rumpR", [-.12, .07, 0], [.07, .05, .08], "@rump", k=.01, kc=.008),
                P("b", "backD", [-.0, .09, 0], [.15, .04, .09], "@back", k=.015, kc=.012)])))

# =====================================================================================================================
# THE GREY PARROT, THE ROSY-FACED LOVEBIRD, THE KEA
# =====================================================================================================================
@sp
def grey_parrot():
    # the grey parrot (Psittacus erithacus) of the rainforests of West and Central Africa (~33 cm, 400 g): the talker --
    # ASH-GREY all over, each feather edged paler so the head and breast look SCALLOPED, the rump paler; the bare WHITE
    # FACE round the pale yellow eye; the stout hooked BLACK bill; the short square SCARLET tail; dark grey feet, two toes
    # forward and two back
    c = pal("#8a8c90", "#8e9094", head="#9a9ca0", wing="#7a7c80", tail="#c8201e", bill="#18181a", billLo="#1e1e20", leg="#4a4a4e",
            crown="#a0a2a6", cheek="#a4a6aa", throat="#9a9ca0", neck="#9496a0", rump="#b8babe", vent="#c22420", thigh="#8a8c90",
            cov="#80828a", covTip="#a0a2a8", gcov="#7a7c84", gcovTip="#94969c", sec="#6a6c72", secTip="#7a7c80", prim="#3a3c42", primTip="#2a2c30",
            wpad="#7e8086", tailTip="#b01c1a", face="#eceae4", scal="#b4b6ba", eye="#e8dc98", lid="#e0ded8", talon="#2a2a2e")
    hc, hr = [.2, .15], [.075, .068, .064]
    PARROT["grey-parrot"] = .022
    nb.bird("grey-parrot", "a grey parrot (Psittacus erithacus) of the rainforests of West and Central Africa (~33 cm): the talker -- ash-grey all over, each feather edged paler so that the head and breast look scalloped, the rump paler; the bare white face round the pale yellow eye; the stout hooked black bill; the short square scarlet tail; dark grey feet, two toes forward and two back. Coat: Timneh parrot (Psittacus timneh: darker, the tail dark maroon, the upper mandible horn-pink). (rework/showbirds/showbirds.py)",
            .33, c, eye=.016, sink=.72, socket=1.08, lid="@lid",
            bill=dict(len=.06, r=.03, custom=True),
            **M_(SMALL, dict(mesh=[5600, 1300], focus={"head": 4}, tilt=40, trunk=[.21, .11, .105], breast=[.14, .125, .115], bc=[.07, -.005], rumpR=[.06, .055, .06], ventR=[.055, .05, .055],
            neck=[[.11, .07, .075], [.165, .1, .066]], head=hc, hr=hr,
            tail=dict(len=.2, w=.07, n=8, ang=-4, spread=.18, lens=[1.0, 1.0, 1.0, 1.0, 1.0]),
            fold=dict(S=[.11, .07, .1], T=[-.27, .0, .06], H=.13, w=.06, pad=PAD(col="@wpad", tipCol="@primTip", out=.024, th=.03)),
            tars=.045, tib=0, gap=.008, legr=.012, toes=.075, zygo=True, thighR=[.055, .055, .046], tibia="@leg", talons=.009, clawK=.5, tuck="back",
            spread=dict(span=1.65, armF=.4, asp=2.4, tipC=.45, hsweep=.2), wing=dict(armK=1.05, th=(20, 72), rounded=True, n=NOTRACT),
            walk=dict(deg=20, speed=.8, flex=20), flight=dict(speed=1.4),
            flags={"print": "bird", "shy": 4, "peck": .7},
            coats=[{"name": "grey parrot"},
                   {"name": "Timneh parrot", "scale": .9, "back": "#6a6c70", "under": "#74767a", "head": "#7c7e82", "crown": "#808286", "wing": "#606266", "wpad": "#5e6064",
                    "tail": "#5a2224", "tailTip": "#4a1c1e", "vent": "#6a3a3a", "bill": "#c89a8a"}],
            pats={k_: {"pat": "scales", "frame": {"o": "$body", "u": [1, 0, 0], "r": .02}} for k_ in ("head", "neck", "breast")}, patScale=.05,
            marks=[P("h", "face", [.04, .005, .046], [.04, .03, .022], "@face", mirror=True, rot=-10, k=.003, kc=.002),
                   P("b", "rumpP", [-.15, .05, 0], [.07, .05, .07], "@rump", k=.01, kc=.008)],
            extra=parrot_bill(hc, hr, PARROT["grey-parrot"] / .33, "@bill", "@billLo", wz=.8))))

@sp
def lovebird():
    # the rosy-faced (peach-faced) lovebird (Agapornis roseicollis) of the dry country of south-western Africa (~17 cm,
    # 55 g): a small stocky short-tailed parrot -- GRASS-GREEN, the FACE AND THROAT ROSE-PINK, the forehead red; the RUMP
    # bright BLUE; the short rounded tail green, its sides barred red and black; the horn-coloured hooked bill; grey feet.
    # Pairs sit pressed side by side
    c = pal("#5aa848", "#7ec05a", head="#62ac4a", wing="#4e9a40", tail="#58a44a", bill="#e0d8b0", billLo="#d0c8a0", leg="#7a7a84",
            crown="#62ac4a", cheek="#f08a8a", throat="#f49494", neck="#64ae4c", rump="#3a7ad8", vent="#8ac460", thigh="#6ab650",
            cov="#52a044", covTip="#5aa848", gcov="#4e9a40", gcovTip="#56a248", sec="#3a7a34", secTip="#3e8038", prim="#2a5a3a", primTip="#1e3a2a",
            wpad="#4e9a40", tailTip="#3a7a3a", face="#f08a8a", fore="#e04a4e", eye="#141010", lid="#e8e6e0", talon="#4a4a50")
    hc, hr = [.17, .12], [.07, .064, .062]
    PARROT["lovebird"] = .0125
    nb.bird("lovebird", "a rosy-faced lovebird (Agapornis roseicollis) of the dry country of south-western Africa (~17 cm): a small stocky short-tailed parrot -- grass-green, the face and throat rose-pink, the forehead red; the rump bright blue; the short rounded green tail; the horn-coloured hooked bill; grey feet, two toes forward and two back. Pairs sit pressed side by side. Coats: rosy-faced, Fischer's lovebird (Agapornis fischeri: the face orange, the head olive, a white ring round the eye, the bill red), masked lovebird (Agapornis personatus: the head black, a yellow collar, the white eye-ring, the bill red), blue masked (the cage form: blue and white, the head black). (rework/showbirds/showbirds.py)",
            .17, c, eye=.016, sink=.72, socket=1.08, lid="@lid",
            bill=dict(len=.045, r=.024, custom=True),
            **M_(SMALL, dict(mesh=[5000, 1100], focus={"head": 4}, tilt=36, trunk=[.21, .125, .118], breast=[.14, .13, .122], bc=[.07, -.005], rumpR=[.06, .055, .06], ventR=[.055, .05, .055],
            neck=[[.11, .07, .085], [.155, .095, .076]], head=hc, hr=hr,
            tail=dict(len=.2, w=.06, n=8, ang=-6, spread=.2, lens=[.85, .95, 1.0, .95, .85]),
            fold=dict(S=[.11, .07, .1], T=[-.25, .0, .065], H=.13, w=.06, pad=PAD(col="@wpad", tipCol="@primTip", out=.024, th=.03)),
            tars=.045, tib=0, gap=.008, legr=.012, toes=.075, zygo=True, thighR=[.055, .055, .046], tibia="@leg", talons=.008, clawK=.5, tuck="back",
            spread=dict(span=1.5, armF=.38, asp=2.6, tipC=.3, hsweep=.35), wing=dict(armK=1.0, th=(22, 74), pointed=True, n=NOTRACT),
            walk=dict(deg=20, speed=1.0, flex=20), flight=dict(speed=1.8),
            flags={"print": "bird", "shy": 4, "peck": .9},
            coats=[{"name": "rosy-faced lovebird"},
                   {"name": "Fischer's lovebird", "face": "#f08a3a", "cheek": "#f08a3a", "throat": "#f4a44a", "fore": "#e8702e", "head": "#8a9a3a", "crown": "#8a9a3a", "neck": "#a8b048",
                    "bill": "#d02a26", "billLo": "#c02622", "lid": "#f6f4f0", "rump": "#4a6ac8"},
                   {"name": "masked lovebird", **{k: "#1a1a1c" for k in ("face", "cheek", "throat", "fore", "head", "crown")}, "neck": "#f0d840", "under": "#c8d060",
                    "bill": "#d02a26", "billLo": "#c02622", "lid": "#f6f4f0", "rump": "#4a8a48"},
                   {"name": "blue masked lovebird", **{k: "#1a1a1c" for k in ("face", "cheek", "throat", "fore", "head", "crown")}, "neck": "#f2f2f0", "bill": "#e8a8a0", "billLo": "#d89890", "lid": "#f6f4f0",
                    **{k: "#5a9ad0" for k in ("back", "wing", "cov", "covTip", "gcov", "gcovTip", "wpad", "tail", "rump", "thigh")}, "under": "#7ab0dc", "vent": "#7ab0dc"}],
            marks=[P("h", "face", [.03, -.02, .0], [.06, .06, .072], "@face", k=.006, kc=.005),
                   P("h", "fore", [.05, .035, .0], [.03, .025, .045], "@fore", k=.004, kc=.004),
                   P("b", "rumpB", [-.15, .06, 0], [.07, .045, .07], "@rump", k=.008, kc=.006)],
            extra=parrot_bill(hc, hr, PARROT["lovebird"] / .17, "@bill", "@billLo", wz=.82))))

@sp
def kea():
    # the kea (Nestor notabilis) of the alpine Southern Alps of New Zealand (~48 cm, 900 g): the mountain parrot, bold and
    # inquisitive -- OLIVE-GREEN, each feather edged BLACK (scaled), the head and neck duller; the rump and the underwing
    # ORANGE-RED (flashing in flight); the flight feathers blue-green; the LONG, NARROW, strongly curved grey-black upper
    # mandible hanging well past the lower; grey feet
    c = pal("#6a7a3a", "#7a8448", head="#6e7844", wing="#5e7036", tail="#5a6c36", bill="#2e2e30", billLo="#3a3a3c", leg="#5a5a5e",
            crown="#707a46", cheek="#6e7844", throat="#727c48", neck="#6e7844", rump="#d8582a", vent="#6e7848", thigh="#6a7440",
            cov="#62743a", covTip="#2a2a20", gcov="#5e7036", gcovTip="#2a2a20", sec="#3a7a6a", secTip="#2a4a40", prim="#2e6a72", primTip="#1e3a3a",
            tert="#5e7036", tertTip="#2a2a20", wpad="#5e7036", tailTip="#2a3a2a", edge="#1e1e16", eye="#1a1210", lid="#3a3a3a", talon="#2a2a2c")
    hc, hr = [.19, .15], [.07, .062, .06]
    make("kea", "a kea (Nestor notabilis), the alpine parrot of the Southern Alps of New Zealand (~48 cm): bold and inquisitive -- olive-green, each feather edged black, the head and neck duller; the rump orange-red, flashing in flight; the flight feathers blue-green; the long, narrow, strongly curved grey-black upper mandible hanging well past the lower; grey feet, two toes forward and two back. Coat: kaka (Nestor meridionalis of the lowland forest: olive-brown, the rump, belly and collar crimson, the crown grey). (rework/showbirds/showbirds.py)",
         .48, c, eye=.016, sink=.72, socket=1.08, lid="@lid",
         bill=dict(len=.1, r=.036, droop=28, curve=44, depth=1.3, prof=.55, wprof=.8, wK=.62, upK=.78, loK=.62, tipW=.08, lowTip=.55, hook=.014, hookR=.4),
         **M_(MED, dict(mesh=[6000, 1400], focus={"head": 4}, tilt=34, trunk=[.21, .1, .095], breast=[.13, .115, .105], bc=[.07, -.005], rumpR=[.055, .05, .055], ventR=[.05, .045, .05],
         neck=[[.11, .07, .07], [.165, .1, .06]], head=hc, hr=hr,
         tail=dict(len=.3, w=.065, n=8, ang=-4, spread=.16, lens=[.9, .97, 1.0, .97, .9]),
         fold=dict(S=[.11, .065, .09], T=[-.3, .0, .055], H=.13, w=.06, pad=PAD(col="@wpad", tipCol="@primTip", out=.025, th=.032)),
         tars=.045, tib=0, gap=.008, legr=.013, toes=.075, zygo=True, thighR=[.055, .055, .046], tibia="@leg", talons=.01, clawK=.5, tuck="back",
         spread=dict(span=1.6, armF=.42, asp=2.1, tipC=.55, hsweep=.12, fingered=True), wing=dict(armK=1.1, th=(20, 72), rounded=True, n=NOTRACT),
         walk=dict(deg=22, speed=1.0, flex=22), flight=dict(speed=1.2),
         flags={"print": "bird", "shy": 2, "peck": .9},
         coats=[{"name": "kea"},
                {"name": "kaka", "back": "#5a4a30", "head": "#8a8478", "crown": "#a8a49a", "neck": "#a02a26", "cheek": "#a8743a", "throat": "#6a5236", "under": "#9a2e26", "vent": "#a02a26",
                 "rump": "#a8282a", "wing": "#56462e", "cov": "#56462e", "gcov": "#56462e", "wpad": "#56462e", "tert": "#56462e", "sec": "#4a3e2e", "prim": "#3e342a", "tail": "#4e402c", "thigh": "#7a3a2a"}],
         pats={k_: {"pat": "scales", "frame": {"o": "$body", "u": [1, 0, 0], "r": .02}} for k_ in ("back", "breast", "belly", "wing", "neck", "head")}, patScale=.06,
         marks=[P("b", "rumpR", [-.15, .05, 0], [.07, .045, .07], "@rump", k=.008, kc=.006)])))

# =====================================================================================================================
# THE ROCKHOPPER PENGUIN, THE TURACO, THE KAGU, THE POTOO
# =====================================================================================================================
@sp
def rockhopper_penguin():
    # the southern rockhopper penguin (Eudyptes chrysocome) of the windswept sub-Antarctic islands (~55 cm, 2.5 kg): the
    # smallest crested penguin, hopping up the rocks feet together -- slate-BLACK above and on the head and throat, WHITE
    # below; a narrow YELLOW BROW from above the bill's root back over the eye, ending in long drooping yellow PLUMES
    # splayed out behind the eye; the black feathers of the crown spiky; the short, thick, ORANGE-RED bill; the RED eye;
    # pink feet
    c = pal("#2a2e36", "#f6f4ee", head="#1c1e24", wing="#2a3038", tail="#1e2228", bill="#d8502a", billLo="#c84824", leg="#e4a0a0",
            neck="#1c1e24", throat="#1c1e24", cheek="#1c1e24", crown="#18191e", rump="#2a2e36", vent="#f2f0ea",
            gold="#f4d43a", goldT="#f0c830", spike="#1a1c22", flipper="#262c36", flipperIn="#f2f0ea", eye="#c4161c", lid="#1c1e24", talon="#3a3030")
    hc, hr = [.1, .405], [.068, .06, .058]
    plumes = fan_crest("plume", hc, hr, [(.04 - .012 * i, .03 + .004 * i) for i in range(6)], [96 + 7 * i for i in range(6)], [.12, .16, .2, .22, .22, .2],
                       .016, "@gold", "@goldT", outline="flight", curve=-.1, seed=43, zo=.046, n=18, vary=.25, jitter=.3)
    brow = fan_crest("brow", hc, hr, [(.062, .026), (.046, .034), (.03, .039), (.014, .042)], [78, 82, 86, 90], [.05, .05, .05, .05], .016, "@gold", "@goldT", outline="round", seed=44, zo=.04, n=10, lift=.002)
    spikes = fan_crest("spike", hc, hr, [(.03 - .015 * i, .056 - .002 * i * i) for i in range(6)], [20 + 14 * i for i in range(6)], [.04, .05, .055, .055, .05, .045],
                       .01, "@spike", "@spike", outline="flight", seed=45, roll=60, zo=.006, n=12, vary=.3, jitter=.4)
    make("rockhopper-penguin", "a southern rockhopper penguin (Eudyptes chrysocome) on the rocks of the sub-Antarctic islands (~55 cm): the smallest crested penguin, hopping up the rocks with its feet together -- slate-black above and on the head and throat, white below; a narrow yellow brow from above the bill's root back over the eye, ending in long drooping yellow plumes splayed out behind it; the crown's black feathers spiky; the short, thick, orange-red bill; the red eye; pink feet. Coats: southern rockhopper, macaroni penguin (Eudyptes chrysolophus, a fifth bigger: the orange-yellow plumes meeting across the forehead, the bill heavier). (rework/showbirds/showbirds.py)",
         .55, c, lid="@lid", eye=.02, sink=.7, socket=1.08,
         bill=dict(len=.066, r=.04, droop=14, curve=8, depth=1.3, prof=.6, wprof=.8, wK=.78, upK=.76, loK=.64, tipW=.14, lowTip=.92, rnd=.3),
         **M_(MED, dict(mesh=[5000, 1400], focus={"head": 4}, tilt=80, trunk=[.33, .17, .16], breast=[.24, .16, .15], bc=[.02, -.03],
         neck=[[.07, .24, .1], [.09, .33, .08]], head=hc, hr=hr,
         tail=dict(len=.08, w=.05, n=6, ang=-30, spread=.3),
         fold=dict(S=[.17, .03, .16], T=[-.1, .02, .15], H=.08, w=.04),
         tars=.02, legr=.022, toes=.07, legx=-.05, legz=.065, web="@leg", gap=.004, toeR=.9,
         flightless=True, flipper=dict(len=.3, w=.09, ang=70, out=8, flap=10), waddle=10, kc=.006,
         walk=dict(deg=16, speed=1.8, flex=12),
         flags={"print": "bird", "shy": 3, "peck": .25, "shore": True},
         coats=[{"name": "southern rockhopper penguin"},
                {"name": "macaroni penguin", "scale": 1.2, "gold": "#f4a02a", "goldT": "#f0b030", "eye": "#a0281e", "leg": "#e8a8a8"}],
         marks=[P("b", "paunch", [-.12, -.06, 0], [.19, .13, .15], "@under", k=.05),
                P("h", "throatB", [.02, -.07, 0], [.06, .05, .06], "@throat", k=.006, kc=.006)],
         extra=chainx(plumes, brow, spikes))))

@sp
def turaco():
    # the green (Guinea) turaco (Tauraco persa) of the West African forest canopy (~43 cm, 300 g): bright GRASS-GREEN, the
    # rounded GREEN CREST its tips edged WHITE, a white line under and a black-and-white mark before the eye, the eye ringed
    # RED; the long broad tail and the wing coverts glossed blue-violet; the flight feathers CRIMSON (turacin, a copper
    # pigment no other birds have), hidden at rest and FLASHING RED IN FLIGHT; the short red-orange bill. It runs along
    # the branches like a squirrel
    c = pal("#2e7a3a", "#3c9a44", head="#3cae48", wing="#2e5a6a", tail="#2a3a6a", bill="#d04a26", billLo="#c04424", leg="#3a3a3e",
            crown="#3cae48", cheek="#3cae48", throat="#44b04c", neck="#3aa846", rump="#2a4a5a", vent="#2a4a4a", thigh="#2a5a3a",
            crest="#3cae48", crestT="#f4f4f2", cov="#2e4e72", covTip="#2a4a6e", gcov="#2e4e72", gcovTip="#2a4a6e", tert="#2e4e72", tertTip="#2a4a6e",
            sec="#c8202a", secTip="#5a1a22", prim="#c8202a", primTip="#3a141a", pcov="#2a4a6e", pcovTip="#2a4a6e",
            wpad="#2e5070", tailTip="#1e2a50", wht="#f4f4f2", blk="#141416", eyeR="#d0242a", eye="#3a1a10", lid="#d0242a", talon="#1e1e20")
    hc, hr = [.2, .135], [.068, .06, .058]
    crest = fan_crest("crest", hc, hr, [(.032 - .016 * i, .05 + .008 * math.sin(math.pi * i / 6)) for i in range(7)], [-10 + 18 * i for i in range(7)],
                      [.05, .07, .08, .085, .08, .07, .055], .026, "@crest", "@crest", outline="round", curve=.04, seed=47, roll=55, zo=.006, n=12,
                      tips=(.82, "@crestT", .024))
    make("turaco", "a green turaco (Tauraco persa) in the canopy of the West African forest (~43 cm): bright grass-green, the rounded green crest its tips edged white, a white line under the eye and a black-and-white mark before it, the eye ringed red; the long broad tail and the wing coverts glossed blue-violet; the flight feathers crimson (turacin, a copper pigment no other birds have), hidden at rest and flashing red in flight; the short red-orange bill. It runs along the branches like a squirrel. Coats: green turaco, Knysna turaco (Tauraco corythaix of the southern African forests: the crest taller, the tail greener), violet turaco (Musophaga violacea: violet-black, the crown crimson, the forehead's yellow shield; the same red flight feathers). (rework/showbirds/showbirds.py)",
         .43, c, lid="@lid", eye=.016, sink=.7, socket=1.08,
         bill=dict(len=.06, r=.026, droop=12, curve=12, depth=1.25, prof=.9, wK=.8, upK=.74, loK=.6, tipW=.14, lowTip=.9, hook=.004, hookR=.4),
         **M_(MED, dict(mesh=[5600, 1300], focus={"head": 4}, tilt=22, trunk=[.2, .1, .095], breast=[.13, .11, .1], bc=[.08, -.01],
         neck=[[.12, .06, .07], [.17, .1, .06]], head=hc, hr=hr,
         tail=dict(len=.5, w=.07, n=10, ang=-8, spread=.12, lens=[.95, .98, 1.0, .98, .95]),
         fold=dict(S=[.1, .06, .1], T=[-.22, .0, .06], H=.12, w=.055, pad=PAD(col="@wpad", tipCol="@tailTip", out=.024, th=.03)),
         tars=.07, legr=.011, toes=.08, thighR=[.05, .055, .04], talons=.007, clawK=.5, tuck="back",
         spread=dict(span=1.4, armF=.42, asp=1.8, tipC=.7, hsweep=.08, fingered=True), wing=dict(armK=1.05, th=(18, 70), rounded=True, n=NOTRACT),
         walk=dict(deg=22, speed=1.6, flex=22), flight=dict(speed=1.3),
         flags={"print": "bird", "shy": 4, "peck": .8},
         coats=[{"name": "green turaco"},
                {"name": "Knysna turaco", "crest": "#46b852", "tail": "#2a5a4a", "tailTip": "#1e3e3a"},
                {"name": "violet turaco", **{k: "#2a1a4a" for k in ("back", "under", "head", "cheek", "throat", "neck", "rump", "vent", "thigh", "cov", "covTip", "gcov", "gcovTip", "tert", "tertTip", "wpad", "tail", "tailTip", "pcov", "pcovTip")},
                 "crown": "#b8202a", "crest": "#b8202a", "crestT": "#9a1a24", "wing": "#2a1a4a", "wht": "#2a1a4a", "bill": "#f0c030", "billLo": "#e8b028"}],
         marks=[P("h", "eyeLine", [.015, -.02, .05], [.04, .006, .02], "@wht", mirror=True, rot=-8, k=.0015, kc=.001),
                P("h", "lore", [.05, .002, .04], [.012, .01, .02], "@blk", mirror=True, k=.0015, kc=.001),
                P("h", "loreW", [.058, .016, .035], [.012, .006, .02], "@wht", mirror=True, k=.0015, kc=.001),
                P("h", "ring", [.026, .0, .052], [.016, .016, .012], "@eyeR", mirror=True, k=.0015, kc=.001)],
         extra=crest)))

@sp
def kagu():
    # the kagu (Rhynochetos jubatus) of the forests of New Caledonia (~55 cm, 900 g): a nearly flightless ghost of the
    # forest floor, the last of its family -- PALE ASH-GREY all over; the long loose CREST of grey plumes laid back over
    # the nape (raised in a fan in display); the big dark-red EYE set forward; the RED-ORANGE bill and the long RED legs;
    # the wings, spread in display, barred black, white and chestnut. It barks like a dog at dawn
    c = pal("#b8bcc0", "#c8ccd0", head="#c4c8cc", wing="#a8acb0", tail="#a4a8ac", bill="#e0582e", billLo="#d0502a", leg="#e0582e",
            crown="#c8ccd0", cheek="#c0c4c8", throat="#ccd0d4", neck="#c0c4c8", rump="#b0b4b8", vent="#d0d4d8", thigh="#c0c4c8",
            crest="#c4c8cc", crestT="#80848a", cov="#a8acb0", covTip="#b4b8bc", wpad="#a4a8ac", prim="#2a2a2c", primTip="#1e1e20",
            sec="#f0eeea", secTip="#3a2a22", tert="#a8acb0", tertTip="#6a5a4a", eye="#7a2a1a", lid="#9a9ea4", talon="#8a4a3a", bar="#1e1e20", chest="#a8603a")
    hc, hr = [.25, .345], [.07, .06, .058]   # (2026-12-21 review: it read as a gull -- now upright, heron-like, on a longer neck)
    # (the shaggy crest at rest: long loose plumes from the crown back over the nape -- a midline fan and a ragged layer to
    #  each side, the tips darker grey, varied in length and splayed (vary/jitter) so it reads as plumes, not one blade)
    crest = fan_crest("crest", hc, hr, [(.02 - .014 * i, .048 + .003 * (4 - abs(i - 4))) for i in range(9)], [108 + 6 * i for i in range(9)],
                      [.2, .25, .29, .31, .32, .3, .27, .23, .19], .018, "@crest", "@crestT", outline="flight", curve=-.2, seed=49, roll=30, zo=.01, n=22,
                      vary=.35, jitter=.45, lift=.003)
    side = fan_crest("crestS", hc, hr, [(.0 - .016 * i, .036 - .002 * i) for i in range(6)], [118 + 7 * i for i in range(6)],
                     [.18, .22, .25, .25, .22, .18], .016, "@crest", "@crestT", outline="flight", curve=-.15, seed=50, zo=.036, n=14, vary=.35, jitter=.45, lift=.002)
    make("kagu", "a kagu (Rhynochetos jubatus) on the forest floor of New Caledonia (~55 cm): a nearly flightless ghost of the forest, the last of its family -- pale ash-grey all over; the long loose crest of grey plumes laid back over the nape (raised in a fan in display); the big dark-red eye set forward; the red-orange bill and long red legs; the wings, spread in display, barred black, white and chestnut. It barks like a dog at dawn. (rework/showbirds/showbirds.py)",
         .55, c, lid="@lid", eye=.022, sink=.66, socket=1.08,
         bill=dict(len=.11, r=.017, droop=10, curve=5, depth=1.1, prof=.95, wK=.68, upK=.72, loK=.55, tipW=.1, lowTip=.96),
         **M_(MED, dict(mesh=[5600, 1300], focus={"head": 4}, tilt=22, trunk=[.21, .12, .115], breast=[.13, .12, .11], bc=[.08, -.01],
         neck=[[.13, .09, .072], [.18, .17, .058], [.215, .25, .052], [.235, .31, .05]], neckK=[.04, .03], head=hc, hr=hr,
         tail=dict(len=.1, w=.06, n=8, ang=-28, spread=.25),
         fold=dict(S=[.11, .07, .12], T=[-.22, .02, .08], H=.12, w=.055,
                   # (2026-12-21 polish: the pad's front end stood out of the lower breast as a pale flap in front views --
                   #  now shorter and set back, so it starts behind the breast's curve and lies closer on the flank)
                   pad=PAD(col="@wpad", tipCol="@crestT", len=.56, dx=-.03, out=.024, th=.03,
                   patches=[dict(x=.62 + .1 * i, y=.55, rx=.025, ry=.3, col="@crestT", rot=-10, paint=True) for i in range(3)])),
         tars=.2, tib=.09, legr=.014, toes=.085, thighR=[.05, .055, .045], talons=.008, clawK=.5, tibia="@thigh",
         flightless=True, wing=dict(armK=1.0, th=(20, 70), rounded=True, n=NOTRACT, pbars=dict(n=4, w=.1, col="@sec"), sbars=dict(n=3, w=.12, col="@chest")),
         walk=dict(deg=26, speed=1.5, flex=26),
         flags={"print": "bird", "shy": 3, "peck": 1.1},
         marks=[P("h", "lore", [.04, .005, .04], [.02, .012, .02], "@crestT", mirror=True, k=.0015, kc=.001)],
         extra=chainx(crest, side))))

@sp
def potoo():
    # the common potoo (Nyctibius griseus) of the forests and wooded savanna from Mexico (the northern potoo, N. jamaicensis)
    # to Argentina (~36 cm, 180 g): by day it sits bolt UPRIGHT on the end of a broken stump, bill raised, eyes shut to slits,
    # and is a STUMP -- the plumage MOTTLED and streaked grey-brown like BARK; the big flat head, the tiny bill over a
    # huge gape; the HUGE YELLOW EYES (notched lids to watch through when shut); short wings, a long tail; tiny feet. At
    # night it sallies out after moths with its mouth open; its call a mournful falling whistle
    c = pal("#7a6c5a", "#8a7c68", head="#867866", wing="#6e604e", tail="#76685a", bill="#3a3028", billLo="#3a3028", leg="#6a5a48",
            crown="#6e604e", cheek="#8a7a66", throat="#9a8a74", neck="#7e705c", rump="#7a6c5a", vent="#9a8c78", thigh="#867866",
            cov="#7a6c5a", covTip="#a8987e", gcov="#6e604e", gcovTip="#9a8a70", sec="#5a4e40", secTip="#8a7a64", prim="#4a4036", primTip="#3a322a",
            wpad="#766856", tailTip="#5a4e40", dark="#2e2620", eye="#e8c22a", lid="#6e604e", talon="#3a3028")
    hc, hr = [.085, .335], [.07, .056, .078]
    make("potoo", "a common potoo (Nyctibius griseus) from Mexico to Argentina (~36 cm): by day it sits bolt upright on the end of a broken stump, the bill raised, and is a stump -- the plumage mottled and streaked grey-brown like bark; the big flat head, the tiny bill over a huge gape; the huge yellow eyes; short wings and a long tail; tiny feet. At night it sallies out after moths, its call a mournful falling whistle. Coat: great potoo (Nyctibius grandis, half as big again: paler, greyer, finely vermiculated, the eye dark brown). (rework/showbirds/showbirds.py)",
         .36, c, lid="@lid", eye=.034, sink=.64, socket=1.06,
         bill=dict(len=.035, r=.05, droop=-30, curve=12, depth=.55, prof=1.2, wK=1.25, upK=.6, loK=.4, tipW=.08, lowTip=.95, hook=.005, hookR=.3),
         **M_(SMALL, dict(mesh=[5600, 1300], focus={"head": 4}, tilt=70, trunk=[.25, .12, .12], breast=[.17, .12, .12], bc=[.06, -.01],
         neck=[[.06, .22, .085], [.075, .28, .08]], head=hc, hr=hr,
         tail=dict(len=.44, w=.1, n=12, ang=4, spread=.22, lens=[.92, .98, 1.0, .98, .92], bars=dict(n=7, w=.25, col="@dark")),
         fold=dict(S=[.15, .02, .1], T=[-.18, .0, .07], H=.1, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", out=.022, th=.028)),
         tars=.02, legr=.01, toes=.06, legx=-.02, gap=.004, thighR=[.04, .04, .035], talons=.006, clawK=.5, tuck="back",
         spread=dict(span=1.7, armF=.38, asp=2.4, tipC=.5, hsweep=.2), wing=dict(armK=1.05, th=(20, 72), rounded=True, n=NOTRACT, pbars=dict(n=6, w=.2, col="@dark"), sbars=dict(n=5, w=.2, col="@dark")),
         walk=dict(deg=12, speed=1.0, flex=10), flight=dict(speed=1.2),
         flags={"print": "bird", "shy": 2, "peck": .2},
         coats=[{"name": "common potoo"},
                {"name": "great potoo", "scale": 1.5, "back": "#9a948a", "under": "#aaa498", "head": "#a49e92", "crown": "#8e887c", "wing": "#8a847a", "wpad": "#8e887e", "tail": "#968e84",
                 "cov": "#9a948a", "neck": "#a09a8e", "cheek": "#aaa498", "throat": "#b4aea2", "eye": "#4a2a1a"}],
         pats={k_: {"pat": "mottle", "frame": {"o": "$body", "u": [0, 1, 0], "r": .02}} for k_ in ("trunk", "back", "breast", "belly", "rump", "wing", "head", "neck", "thigh")}, patScale=.06,
         marks=[P("b", "streak%d" % i, [.12 - .07 * i, -.02 + .01 * (i % 2), .07 * (1 if i % 2 else -1)], [.06, .006, .02], "@dark", rot=-80, k=.002, kc=.002) for i in range(5)] +
               [P("h", "brow", [.02, .03, .05], [.04, .01, .02], "@dark", mirror=True, k=.0015, kc=.001),
                P("h", "mal", [.03, -.04, .04], [.03, .008, .02], "@dark", mirror=True, rot=-30, k=.0015, kc=.001)])))

# =====================================================================================================================
# THE RED-BILLED TROPICBIRD, THE AMAZONIAN UMBRELLABIRD, THE VULTURINE GUINEAFOWL
# =====================================================================================================================
@sp
def tropicbird():
    # the red-billed tropicbird (Phaethon aethereus) of the tropical seas -- the eastern Pacific, the Caribbean and Atlantic,
    # the Red Sea, the Persian Gulf and the Arabian Sea (~1 m with its streamers, the body ~48 cm, 700 g): a satiny WHITE
    # seabird like a big tern, the back and wing coverts finely BARRED black; the bold BLACK STRIPE through the eye to the
    # nape; the black outer primaries; the stout, pointed, slightly decurved RED bill; the two central tail feathers drawn
    # out into white STREAMERS as long again as the bird; tiny legs set far back -- on land it shuffles on its belly
    c = pal("#f2f2ee", "#f8f8f6", head="#f6f6f4", wing="#f2f2ee", tail="#f6f6f4", bill="#e0302a", billLo="#d02a26", leg="#c8c4b8",
            crown="#f6f6f4", cheek="#f6f6f4", throat="#f8f8f6", neck="#f6f6f4", rump="#f4f4f0", cov="#f2f2ee", covTip="#f2f2ee",
            gcov="#f0f0ec", gcovTip="#f0f0ec", pcov="#1e1e20", pcovTip="#1e1e20", prim="#1e1e20", primTip="#1a1a1c", sec="#f0f0ec", secTip="#e8e8e4",
            tert="#f0f0ec", tertTip="#2a2a2c", wpad="#f0f0ec", tailTip="#f6f6f4", streamer="#f6f6f4", streamerT="#f4f4f2", blk="#141416", bar="#2a2a2c", eye="#141010", lid="#141416", talon="#2a2a2a")
    hc, hr = [.205, .14], [.072, .062, .06]
    make("tropicbird", "a red-billed tropicbird (Phaethon aethereus) of the tropical seas -- the eastern Pacific, the Caribbean and Atlantic, the Red Sea, the Persian Gulf and the Arabian Sea (~1 m with its streamers, the body ~48 cm): a satiny white seabird like a big tern, the back and wing coverts finely barred black; the bold black stripe through the eye to the nape; the black outer primaries; the stout, pointed, slightly decurved red bill; the two central tail feathers drawn out into white streamers as long again as the bird; tiny legs set far back, so that on land it shuffles on its belly. Coats: red-billed, white-tailed tropicbird (Phaethon lepturus: smaller, the back unbarred, a broad black bar across the inner wing, the bill yellow), red-tailed tropicbird (Phaethon rubricauda: the streamers red, the white flushed pink). (rework/showbirds/showbirds.py)",
         .48, c, lid="@lid", eye=.016, sink=.7, socket=1.08,
         bill=dict(len=.125, r=.026, droop=10, curve=6, depth=1.1, prof=.95, wK=.75, upK=.72, loK=.58, tipW=.06, lowTip=.96),
         **M_(MED, dict(mesh=[5600, 1300], focus={"head": 3}, tilt=6, trunk=[.25, .11, .11], breast=[.1, .1, .095], bc=[.03, -.0],
         neck=[[.13, .06, .07], [.18, .1, .062]], head=hc, hr=hr,
         tail=dict(len=.2, w=.06, n=10, ang=-2, spread=.2, lens=[.85, .95, 1.0, .95, .85]),
         fold=dict(S=[.08, .06, .092], T=[-.32, .02, .045], H=.11, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", len=.75, out=.024, th=.03,
                   patches=[dict(x=.9, y=.5, rx=.13, ry=.42, col="@prim", paint=True)] +
                           [dict(x=.12 + .09 * i, y=.45, rx=.008, ry=.38, col="@bar", rot=-15, paint=True) for i in range(6)])),
         tars=.03, legr=.011, toes=.08, legx=-.06, gap=.004, web="@leg", thighR=[.045, .045, .04], talons=.005, clawK=.5, tuck="back",
         spread=dict(span=2.1, armF=.38, asp=3.4, tipC=.2, hsweep=.3, pinch=.7), wing=dict(armK=1.0, th=(24, 76), pointed=True, n=NOTRACT),
         walk=dict(deg=10, speed=1.0, flex=10), flight=dict(speed=1.6, flyTurn={"tail": 2}),
         flags={"print": "bird", "shy": 3, "peck": .4, "shore": True},
         coats=[{"name": "red-billed tropicbird"},
                {"name": "white-tailed tropicbird", "scale": .8, "bar": "#f2f2ee", "bill": "#f0b030", "billLo": "#e8a828", "tertTip": "#1e1e20", "gcov": "#1e1e20", "gcovTip": "#1e1e20"},
                {"name": "red-tailed tropicbird", "scale": 1.0, "bar": "#f4ecec", "back": "#f8ecec", "under": "#faf0f0", "streamer": "#d02a26", "streamerT": "#c02422", "prim": "#f0f0ec", "primTip": "#3a3a3a", "pcov": "#f0f0ec", "pcovTip": "#f0f0ec"}],
         marks=[P("h", "stripe", [-.005, .008, .05], [.085, .012, .03], "@blk", mirror=True, rot=-6, k=.0015, kc=.001),
                P("h", "stripeF", [.055, .012, .035], [.025, .009, .02], "@blk", mirror=True, k=.0015, kc=.001)] +
               [P("b", "bb%d" % i, [.12 - .06 * i, .1, 0], [.006, .02, .08], "@bar", k=.001, kc=.001) for i in range(5)],
         post=streamers(.62, .03, "@streamer", "@streamerT", gap=.004, drop=-.16))))

@sp
def umbrellabird():
    # the Amazonian umbrellabird (Cephalopterus ornatus) of the river-island forests of Amazonia (the cock ~50 cm, 570 g):
    # a crow-sized cotinga, glossy BLUE-BLACK all over; the UMBRELLA, a great crest of long feathers with white shafts rising
    # from the crown and spreading forward over the bill in a dome; the long FEATHERED WATTLE hanging from the throat like a
    # tassel; the pale grey-white eye; a heavy black bill
    c = pal("#16181e", "#1a1c22", head="#181a20", wing="#14161c", tail="#121418", bill="#141416", billLo="#18181a", leg="#2a2a2e",
            crown="#181a20", cheek="#181a20", throat="#1a1c22", neck="#181a20", crest="#1e2028", crestT="#2a3040", shaft="#e8e8e4",
            wat="#1a1c24", watT="#24283a", sac="#d8282a", wpad="#16181e", primTip="#0e0e12", tailTip="#0e0e12", eye="#d8d8d0", lid="#2a2a2e", talon="#141416")
    hc, hr = [.2, .14], [.072, .064, .062]
    nC = 13
    # (the umbrella: the feathers rooted across the crown, the front ones laid forward almost flat over the bill, the rear
    #  ones upright, every one curling forward and down at its tip; rolled and doubled wide apart so the dome is round)
    crest = fan_crest("crest", hc, hr, [(.035 - .07 * i / (nC - 1), .05 + .008 * math.sin(math.pi * i / (nC - 1))) for i in range(nC)], [-78 + 74 * i / (nC - 1) for i in range(nC)],
                      [.075 + .02 * math.sin(math.pi * i / (nC - 1)) for i in range(nC)], .034, "@crest", "@crestT", outline="round", curve=-.3, lift=.002, seed=53, roll=80, zo=.028, n=30, vary=.12, jitter=.15)
    wattle = fan_crest("wattle", hc, hr, [(.0 - .006 * i, -.06 - .004 * i) for i in range(5)], [176, 179, 182, 185, 188], [.15, .18, .2, .18, .15],
                       .04, "@wat", "@watT", outline="round", curve=.04, seed=54, roll=80, zo=.016, n=16, vary=.1)
    longw = fan_crest("wattleL", hc, hr, [(.0 - .006 * i, -.06 - .004 * i) for i in range(5)], [174, 177, 180, 183, 186], [.48, .56, .6, .56, .48],
                      .04, "@wat", "@watT", outline="round", curve=.03, seed=55, roll=80, zo=.016, n=18, vary=.1)
    make("umbrellabird", "an Amazonian umbrellabird cock (Cephalopterus ornatus) in the river-island forests of Amazonia (~50 cm): a crow-sized cotinga, glossy blue-black all over; the umbrella, a great crest of long feathers rising from the crown and spreading forward over the bill in a dome; the long feathered wattle hanging from the throat like a tassel; the pale grey-white eye; a heavy black bill. Coats: Amazonian, long-wattled umbrellabird (Cephalopterus penduliger of the Chocó, the wattle as long as the bird), bare-necked umbrellabird (Cephalopterus glabricollis of the cloud forests of Costa Rica and Panama: the wattle a bare scarlet throat sac). (rework/showbirds/showbirds.py)",
         .5, c, lid="@lid", eye=.015, sink=.72, socket=1.08,
         bill=dict(len=.085, r=.032, droop=6, curve=8, depth=1.1, prof=.85, wK=.85, upK=.72, loK=.55, tipW=.12, lowTip=.92),
         **M_(MED, dict(mesh=[6000, 1400], focus={"head": 4}, tilt=22, trunk=[.21, .12, .115], breast=[.14, .12, .11], bc=[.08, -.01],
         neck=[[.12, .06, .08], [.17, .095, .072]], head=hc, hr=hr,
         tail=dict(len=.34, w=.07, n=10, ang=-6, spread=.18, lens=[.9, .97, 1.0, .97, .9]),
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip")),
         tars=.08, legr=.013, toes=.09, thighR=[.05, .055, .045], talons=.008, clawK=.5, tuck="up",
         spread=dict(span=1.55, armF=.42, asp=1.9, tipC=.6, hsweep=.12, fingered=True), wing=dict(armK=1.1, th=(18, 72), rounded=True, n=NOTRACT),
         walk=dict(deg=22, speed=1.4, flex=22), flight=dict(speed=1.3),
         flags={"print": "bird", "shy": 4, "peck": .8},
         params={"feathered": True, "long": False, "bare": False},
         coats=[{"name": "Amazonian umbrellabird"},
                {"name": "long-wattled umbrellabird", "params": {"feathered": False, "long": True, "bare": False}},
                {"name": "bare-necked umbrellabird", "params": {"feathered": False, "long": False, "bare": True}, "sac": "#d8282a"}],
         extra=chainx(disc("umbrella", hc, (.04, .07, 0), (.11, .058, .09), "@crest", k=.014, kc=.006, rot=-12), crest, gated(wattle, "feathered"), gated(longw, "long"),
                      gated(lumps("sac", hc, [(.03, -.085, 0, .04, .055, .038), (.015, -.12, 0, .03, .035, .03)], "@sac", k=.008, kc=.004), "bare")))))

@sp
def vulturine_guineafowl():
    # the vulturine guineafowl (Acryllium vulturinum) of the dry thorn scrub of the Horn of Africa and East Africa (~65 cm,
    # 1.4 kg): the biggest guineafowl, long-legged and long-necked -- the small BARE head and neck blue-grey, a band of
    # short CHESTNUT down across the nape; a cape of long, narrow, glossy HACKLES over the neck and breast, each striped
    # black, white and cobalt; the breast and flanks COBALT BLUE; the body black spotted white; the long drooping tail; the
    # red eye; the stout pale bill; dark legs
    c = pal("#1e1e24", "#2a5ab8", head="#7a8a9e", wing="#1e1e24", tail="#1c1c22", bill="#a8a8a0", billLo="#a0a098", leg="#3a3a3e",
            neck="#7a8a9e", throat="#7a8a9e", cheek="#7a8a9e", crown="#7a8a9e", cov="#1e1e24", gcov="#1e1e24", wpad="#1c1c22",
            prim="#1a1a20", primTip="#141418", tailTip="#141418", chest="#8a3a22", hack="#141418", hackT="#4a7ae0", hackW="#f2f2ee",
            cobalt="#2a5ab8", eye="#c4161c", lid="#5a6a7e", vent="#1e1e24", thigh="#1e1e24", talon="#2a2a2e")
    hc, hr = [.225, .32], [.034, .03, .028]
    hackles = cape("hack", [.2, .2], .036, 10, 165, [.2, .21, .21, .2, .19, .18, .17, .16, .15, .14], .018, "@hack", "@hackT",
                   down=(-.45, -1.), out=.6, bone="neck", seed=57, curve=.06, outline="flight", n=44, vary=.2, jitter=.25,
                   bars=dict(n=1, w=.18, col="@hackW"))
    make("vulturine-guineafowl", "a vulturine guineafowl (Acryllium vulturinum) of the dry thorn scrub of the Horn of Africa and East Africa (~65 cm): the biggest guineafowl, long-legged and long-necked -- the small bare head and neck blue-grey, a band of short chestnut down across the nape; a cape of long, narrow, glossy hackles over the neck and breast, each striped black, white and cobalt; the breast and flanks cobalt blue; the body black spotted white; the long drooping tail; the red eye; the stout pale bill; dark legs. (rework/showbirds/showbirds.py)",
         .65, c, eye=.014, sink=.7, socket=1.08, lid="@lid",
         bill=dict(len=.04, r=.015, droop=22, curve=10, depth=1.25, prof=.9, hook=.005, hookR=.4, tipW=.3, lowTip=.85),
         **M_(MED, dict(mesh=[6000, 1400], focus={"head": 3, "neck": 2}, tilt=-4, trunk=[.23, .14, .13], breast=[.14, .14, .13], bc=[.09, -.02], rumpR=[.1, .1, .1], ventR=[.08, .07, .08],
         neck=[[.14, .08, .055], [.18, .2, .03], [.21, .29, .024]], neckK=[.03, .02], head=hc, hr=hr,
         tail=dict(len=.3, w=.05, n=8, ang=42, spread=.12,   # (positive: down -- the long tail droops)
         lens=[.85, .95, 1.0, .95, .85]),
         fold=dict(S=[.1, .08, .14], T=[-.22, .03, .1], H=.14, w=.06, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, out=.026, th=.034)),
         tars=.17, tib=.04, legr=.011, toes=.08, tibia="@leg", tuck="back",
         spread=dict(span=1.4, armF=.4, asp=1.9, tipC=.62, hsweep=.1), wing=dict(armK=.85, th=(12, 60), rounded=True, tert=.5, hand=.3, n=NOTRACT),
         walk=dict(deg=26, speed=1.3, flex=24), flight=dict(speed=1.3, flyTurn={"neck": -45, "head": 40}),
         flags={"print": "bird", "shy": 5, "peck": 1.2},
         pats={k_: {"pat": "palespots", "frame": {"o": "$body", "u": [1, 0, 0], "r": .02}} for k_ in ("trunk", "back", "rump", "vent", "wing", "thigh")},
         patScale=.1,
         marks=[P("b", "hump", [-.02, .07, 0], [.17, .09, .12], "@back", k=.04),
                P("b", "flankB", [.04, -.03, .07], [.1, .06, .05], "@cobalt", mirror=True, k=.01, kc=.008),
                P("b", "breastB", [.12, -.04, 0], [.07, .07, .09], "@cobalt", k=.01, kc=.008),
                P("h", "nape", [-.03, .0, .0], [.012, .03, .03], "@chest", k=.002, kc=.002)],
         extra=hackles)))

# =====================================================================================================================
# THE GREATER SAGE-GROUSE (2026-12-21)
# =====================================================================================================================
@sp
def sage_grouse():
    # the greater sage-grouse (Centrocercus urophasianus) of the sagebrush plains of western North America (the cock ~70 cm,
    # 3 kg; the hen ~55 cm): on the spring lek the cock DISPLAYS -- upright, the SPIKY TAIL FAN of stiff pointed feathers
    # raised and spread behind him, the WHITE RUFF of the breast puffed round the neck, the TWO OLIVE-YELLOW AIR SACS of
    # bare skin popping out of it with a plop, the wings drooped; the throat and bib BLACK edged white, the YELLOW COMB over
    # the eye, black filoplumes on the nape; the back mottled grey-brown, the belly black. The hen mottled grey-brown, the
    # belly black, the tail down
    c = pal("#7a7060", "#3a3632", head="#5a5248", wing="#7a7060", tail="#4a4238", bill="#2a2622", leg="#8a8070", wht="#f4f2ec", ruffT="#e8e6de",
            neck="#5a5248", crown="#5a5248", cheek="#4a443c", throat="#1e1c1a", rump="#6e665a", vent="#2a2622", thigh="#6a6256",
            cov="#7a7060", covTip="#a89c84", gcov="#6e6658", gcovTip="#a09480", sec="#6a6254", secTip="#9a907c", prim="#5e574c", primTip="#4a443a",
            wpad="#766c5c", tailTip="#2a2622", sac="#c8b84a", comb="#e8c83a", blk="#1a1816", plume="#1a1816", eye="#3a2414", lid="#5a5248", talon="#3a342c")
    hc, hr = [.235, .27], [.05, .044, .042]
    ruff = cape("ruff", [.2, .19], .05, 10, 178, [.14, .15, .17, .19, .2, .2, .2, .19, .18, .17], .034, "@wht", "@ruffT",
                down=(.5, -1.), out=.75, bone="neck", seed=63, curve=.1, outline="round", n=48, vary=.2, jitter=.2, lift=.002)
    plumes = fan_crest("plume", hc, hr, [(-.03 - .01 * i, .0 - .012 * i) for i in range(4)], [120 + 8 * i for i in range(4)], [.1, .12, .12, .1],
                       .006, "@plume", "@plume", outline="flight", curve=.1, seed=64, zo=.03, n=10, vary=.3, jitter=.4)
    # (2026-12-21 polish: the fan read as a turkey's -- broad barred blades touching all the way out. Now ~20 NARROW stiff
    #  pointed rectrices, a clear gap between their tips (a starburst of spikes), no bars across the fan)
    fan = display_fan("fan", [-.2, .05, 0], 9, 176, [.3, .32, .34, .35, .36, .35, .34, .32, .3], .0165, "@tail", "@tailTip", lean=-.35, n=20,
                      camber=.04, curve=.015, vary=.06, jitter=.05)
    def hen_tail(B, M, R, u, sh):   # (the lying tail only the hen's: the cock's is the raised fan)
        for q in sh:
            if q.get("type") == "feathers" and q.get("id") in ("tail", "tailB", "tailU"): q["when"] = "hen"
        return []
    def sacs(B, M, R, u):
        return [ell("airSac", M([.235, .16, .042]), R([.033, .038, .03]), "@sac", k=.006 * u, kc=.003 * u, bone="neck", mirror=True)]
    make("sage-grouse", "a greater sage-grouse cock (Centrocercus urophasianus) displaying on a spring lek in the sagebrush plains of western North America (~70 cm): upright, the spiky tail fan of stiff pointed feathers raised and spread behind him, the white ruff of the breast puffed round the neck, the two olive-yellow air sacs of bare skin bulging out of it, the wings drooped; the throat and bib black edged white, the yellow comb over the eye, black filoplumes on the nape; the back mottled grey-brown, the belly black. Variant: hen (~55 cm, mottled grey-brown, the belly black, the tail down). Coat: Gunnison sage-grouse (Centrocercus minimus: a third smaller, the filoplumes long and thick, the tail barred whiter). (rework/showbirds/showbirds.py)",
         .7, c, lid="@lid", eye=.014, sink=.7, socket=1.08,
         bill=dict(len=.04, r=.018, droop=24, curve=12, depth=1.3, prof=.9, wK=.85, upK=.74, loK=.6, tipW=.2, lowTip=.85, hook=.004, hookR=.4),
         **M_(MED, dict(mesh=[6400, 1500], focus={"head": 3, "neck": 2}, tilt=24, trunk=[.25, .15, .15], breast=[.17, .16, .16], bc=[.08, -.01], rumpR=[.1, .1, .11], ventR=[.08, .08, .09],
         neck=[[.15, .1, .075], [.2, .2, .058], [.225, .245, .048]], neckK=[.04, .03], head=hc, hr=hr,
         tail=dict(len=.22, w=.06, n=12, ang=18, spread=.3, outline="flight", lens=[.85, .95, 1.0, .95, .85], bars={"n": 4, "dark": .45}),
         fold=dict(S=[.12, .06, .15], T=[-.2, -.04, .13], H=.13, w=.06, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, out=.026, th=.034)),
         tars=.06, tib=.04, legr=.014, toes=.07, thighR=[.07, .075, .06], tibia="@thigh", talons=.008, clawK=.5, tuck="back",
         spread=dict(span=1.3, armF=.42, asp=1.9, tipC=.6, hsweep=.1), wing=dict(armK=.85, th=(12, 60), rounded=True, tert=.5, hand=.3, n=NOTRACT),
         walk=dict(deg=22, speed=1.0, flex=22), flight=dict(speed=1.3, flyTurn={"neck": -40, "head": 35}),
         flags={"print": "bird", "shy": 5, "peck": 1.0},
         params={"cock": True, "hen": False},
         variants={"hen": {"scale": .78, "params": {"cock": False, "hen": True},
                   "colors": {"throat": "#8a7e6a", "neck": "#7a7060", "head": "#7a7060", "cheek": "#8a8070", "crown": "#6a6050", "tail": "#6a6050", "tailTip": "#4a4238", "blk": "#7a7060", "wht": "#827868", "comb": "#7a7060"}}},
         coats=[{"name": "greater sage-grouse"},
                {"name": "Gunnison sage-grouse", "scale": .7, "tailTip": "#d8d4c8"}],
         pats={k_: {"pat": "mottle", "frame": {"o": "$body", "u": [0, 1, 0], "r": .02}} for k_ in ("back", "wing", "rump", "thigh")}, patScale=.08,
         marks=[P("b", "belly", [.0, -.1, 0], [.2, .06, .12], "@under", k=.012, kc=.01),
                P("b", "breastW", [.2, .02, 0], [.1, .15, .16], "@wht", k=.008, kc=.006),
                P("h", "bib", [.02, -.05, 0], [.04, .045, .045], "@throat", k=.004, kc=.004),
                P("h", "bibW", [.0, -.025, .042], [.035, .008, .015], "@wht", mirror=True, rot=-30, k=.0015, kc=.001),
                P("h", "comb", [.012, .022, .036], [.022, .008, .014], "@comb", mirror=True, rot=-5, k=.0015, kc=.001)],
         extra=chainx(gated(ruff, "cock"), gated(plumes, "cock"), gated(sacs, "cock"), gated(fan, "cock")),
         post=hen_tail)))

if __name__ == "__main__":
    names = sys.argv[1:] or list(SP)
    sys.path.insert(0, CG + "/prehistoric"); import rept, fcntl
    for n in names:
        SP[n]()
        with open("/home/martin/store/apps/multiverse/temp/index.lock", "a") as lk:
            fcntl.flock(lk, fcntl.LOCK_EX); rept.index_add(["creatures/birds/" + n], "creatures/birds/")
        if n in PARROT: parrot_finish(n, PARROT[n])
        else:
            cwd = os.getcwd(); os.chdir(CG + "/sharp"); finish(n); os.chdir(cwd)
        if n in BAND: bill_band(n, *BAND[n])
        if n in CROSS: cross_tips(n, **CROSS[n])
