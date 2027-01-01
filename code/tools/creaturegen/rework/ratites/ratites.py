# ratites.py [names...] -- the flightless giants, living and extinct, and two great eagles (2026-12-20), each modelled for
#   itself: the DODO, the giant MOA, the TERROR BIRD, the greater RHEA and the KAKAPO on nb.py's standing body plan
#   (code/tools/creaturegen/birds; units: the bird's length, bill tip to tail tip) through ratlib.py (rework/bigbirds/bblib.py
#   imported: the bill made the engine's two-mandible horns after), and the BALD EAGLE and the HARPY EAGLE drawn aloft on
#   the eagle's soaring plan (birds/raptor.py through bigbirds.py's `flier`, perch legs from perch/perchlegs.py), as the
#   osprey and the harrier are. Writes assets/creatures/birds/<name>.json whole and lists it in assets/index.json.
#     python3 code/tools/creaturegen/rework/ratites/ratites.py [names]      (none: all of them)
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ratlib import *
from ratlib import _rot

SP = {}
def sp(f): SP[f.__name__.replace("_", "-")] = f; return f

# =====================================================================================================================
# THE DODO
# =====================================================================================================================
@sp
def dodo():
    # the dodo (Raphus cucullatus), extinct by 1681: a big flightless pigeon of Mauritius, a metre tall and 10-18 kg --
    # PLUMP, round-bodied and blue-grey; the BIG HEAD with the bare grey-green FACE round the pale eye; the long, heavy
    # HOOKED BILL, greenish-grey, its swollen hooked tip pale yellow; a thick neck; STUBBY little wings of pale loose
    # feathers held against the flanks; the CURLY TUFT of soft whitish tail plumes curled up over the rump; short, stout
    # YELLOW legs with strong black-clawed toes. (Today's reconstructions: leaner than the old overfed paintings, the
    # body carried fairly level, the head up.)
    c = pal("#7e8288", "#959894", head="#7a7e84", wing="#cfc8b2", tail="#ece6d4", bill="#8e957a", billLo="#88907a", leg="#dcb42c",
            neck="#80848a", crown="#6e7278", cheek="#7a7e84", throat="#8c9094", thigh="#8a8e92", rump="#878a8c", vent="#a8aaa4",
            face="#b8b88e", tuft="#ece6d4", tuftT="#d4cbb0", talon="#2a2622", eye="#e8e2b8", lid="#a8ac94", wpad="#bcb5a0", primTip="#d8d2bc")
    hc, hr = [.21, .36], [.12, .1, .09]
    tuft = bplumes("tuft", [[-.24 + .01 * abs(i - 3), .12 - .012 * abs(i - 3), (i - 3) * .022] for i in range(7)],
                   [[-.35 - .1 * abs(i - 3), 1, (i - 3) * .3] for i in range(7)], [.13, .15, .17, .18, .17, .15, .13], .045, "@tuft", "@tuftT",
                   n=13, mirror=False, curve=.35, camber=.1, outline="round", seed=41, vary=.3, jitter=.3)
    make("dodo", "a dodo (Raphus cucullatus) of Mauritius, EXTINCT since about 1681 (last sighted 1662; wiped out within a century of the Dutch landing, by hunting and the pigs, rats and monkeys they brought): a big flightless pigeon, about a metre tall -- plump, round-bodied and blue-grey, carried fairly level (today's reconstructions are leaner than the old overfed paintings); the big head with its bare grey-green face round the pale eye; the long heavy hooked bill, greenish-grey, its swollen hooked tip pale yellow; a thick neck; stubby little wings of pale loose feathers held to the flanks; the curly tuft of soft whitish tail plumes curled up over the rump; short, stout yellow legs, strong toes with dark claws. Coats: grey, brown-grey (as some early accounts have it). (rework/ratites/ratites.py)",
         .78, c, eye=.034, sink=.7, socket=1.1, lid="@lid",
         bill=dict(len=.2, r=.056, droop=8, curve=4, depth=1.6, prof=.42, wprof=.7, wK=.62, upK=.8, loK=.55, tipW=.45, hook=.036, hookR=.95, lowTip=.84, tip="#e2d690", tipAt=.66, baseY=.12, dx=-.05),
         **M_(BIG, dict(mesh=[7000, 1600], focus={"head": 4}, cell=.0034, tilt=10, trunk=[.25, .19, .18], breast=[.17, .17, .16], bc=[.11, -.02],
         rumpR=[.12, .12, .13], ventR=[.1, .09, .11],
         neck=[[.14, .12, .12], [.17, .2, .105], [.19, .27, .095]], head=hc, hr=hr, neckK=[.05, .04],
         tail=dict(len=.06, w=.04, n=5, ang=20, spread=.3),
         fold=dict(S=[.08, .07, .17], T=[-.1, .02, .16], H=.1, w=.04, pad=PAD(col="@wpad", tipCol="@primTip", len=.55, h=.6, out=.03, th=.03)),
         tars=.11, tib=.07, legr=.036, legz=.08, toes=.1, toeR=.72, toePads=True, thighR=[.11, .12, .085], tibia="@leg", tibK=1.15, tibBare=.55, talons=.024, clawK=.55,   # (stout and yellow from the feathered thigh down: thick scaly tarsus, thick toes)
         flightless=True, wing=dict(armK=.4, th=(20, 70), rounded=True, hand=.3),
         walk=dict(deg=22, speed=.8, flex=22),
         flags={"print": "bird", "shy": 2, "peck": .9},
         coats=[{"name": "dodo"},
                {"name": "dodo, brown-grey", "back": "#7a7268", "under": "#8e8678", "head": "#72706a", "neck": "#7a766e", "crown": "#686660", "cheek": "#72706a", "throat": "#8a8478", "thigh": "#847c70", "rump": "#7e766c"}],
         marks=[P("h", "face", [.04, .0, .05], [.08, .05, .04], "@face", mirror=True, rot=-6, k=.004, kc=.003),
                P("h", "faceL", [.085, -.015, .035], [.04, .04, .035], "@face", mirror=True, k=.004, kc=.003),
                P("b", "backD", [-.02, .1, 0], [.22, .08, .14], "@back", k=.02, kc=.02)],
         extra=tuft)))

# =====================================================================================================================
# THE GIANT MOA
# =====================================================================================================================
@sp
def moa():
    # the South Island giant moa (Dinornis robustus), extinct about 1445 (hunted out within two centuries of the Maori
    # settling New Zealand): the tallest bird that ever lived -- the hen up to 2 m at the back and 3.6 m with the head
    # raised, ~250 kg; but the neck was carried FORWARD, the head little above the back (the bones say so), not upright
    # as the old skeletons were mounted. NO WINGS AT ALL (not even the stub of a wing bone); a vast broad body under a
    # HAIR-LIKE coat of long, loose, reddish-brown feathers (the preserved ones of its kin), the head and neck feathered
    # too; the small flat head and short, broad, slightly down-curved bill; massive legs, the tibia long and thick,
    # three big forward toes and a small hind toe
    c = pal("#5e4630", "#6a5038", head="#4e3a28", wing="#5e4630", tail="#5e4630", bill="#b8a888", billLo="#a89878", leg="#6a6458",
            neck="#5a4430", throat="#5e4832", cheek="#4e3a28", crown="#46342a", thigh="#5e4630", talon="#3a342c", eye="#2a1a10", lid="#3e2e20")
    make("moa", "a South Island giant moa (Dinornis robustus), EXTINCT since about 1445 (hunted out within two centuries of the Maori settling New Zealand): the tallest bird that ever lived -- the hen up to 2 m at the back, ~250 kg -- browsing with its long neck carried forward, the head little above the back (as the bones say, not upright as the old museum skeletons were mounted); no wings at all, not even a stub; the vast broad body under a hair-like coat of long, loose, reddish-brown feathers, the head and neck feathered too; the small flat head and short, broad, slightly down-curved bill; massive legs, three big forward toes and a small hind toe. Variant: cock (much smaller, as in all moa: the hens were up to half again as tall). (rework/ratites/ratites.py)",
         2.3, c, eye=.02, sink=.6, socket=1.08, lid="@lid",
         bill=dict(len=.055, r=.017, droop=14, curve=10, depth=.9, prof=.6, wK=1.05, upK=.7, loK=.5, tipW=.25, rnd=.4),
         **M_(BIG, dict(mesh=[9000, 2400], focus={"head": 6, "tarsL": 3, "tarsR": 3}, tilt=8, trunk=[.25, .14, .15], breast=[.15, .14, .14], bc=[.12, -.02],
         rumpR=[.13, .12, .13], ventR=[.1, .09, .1],
         neck=[[.18, .06, .07], [.26, .12, .05], [.34, .17, .038], [.42, .2, .03]], head=[.47, .205], hr=[.036, .028, .027], neckK=[.05, .03],
         tail=dict(len=.04, w=.03, n=3, ang=-30, spread=.3),
         fold=dict(S=[.12, .06, .13], T=[-.1, -.02, .1], H=.08, w=.04, pad=None, lay=False),
         tars=.23, tib=.24, legr=.035, legz=.085, tibK=1.5, ankK=1.15, heel=.04, footFwd=.01, toes=.11, toeR=.6, toeDz=(.6, -.45), toeIK=.88, toePads=True,
         thighR=[.13, .16, .1], tibia="@thigh", talons=.022, clawK=.55,
         flightless=True, wing=dict(armK=.3, th=(20, 70), rounded=True, hand=.3),
         walk=dict(deg=22, speed=.6, flex=22),
         flags={"print": "bird", "shy": 3, "peck": .5},
         coat=dict(hair("#7e5a3a", "#3a2818", "#94704c", length=.2, gap=.028, r=.007, vary=.16), lean=.97),
         pats=hair_pats("neckA", "tibia"),
         variants={"cock": {"scale": .68}},
         coats=[{"name": "giant moa"},
                {"name": "giant moa, dark", "back": "#4a3a2e", "under": "#55443a", "head": "#3e3028", "neck": "#4a3a2e", "thigh": "#4a3a2e"}],
         marks=[P("b", "backD", [-.04, .1, 0], [.22, .08, .14], "@back", k=.03, kc=.03)],
         post=nowing())))

# =====================================================================================================================
# THE TERROR BIRD
# =====================================================================================================================
@sp
def terror_bird():
    # a terror bird (Phorusrhacidae; here Phorusrhacos longissimus, Miocene Patagonia, ~15-13 million years ago; the
    # family lived from ~60 million to ~100,000 years ago, Titanis reaching Florida): a flightless predator up to
    # 2.5 m tall -- the HUGE HEAD (the skull ~60 cm) with its deep, narrow, AXE-LIKE hooked beak, laterally pressed and
    # tall as a hatchet, struck down at prey; a strong S-necked runner, the body fairly level; SMALL WINGS (the hand
    # with a claw-like knob); long, slender RUNNER'S LEGS with three forward toes and big curved claws; a longish
    # drooped tail. The plumage is unknown: drawn in a ground predator's dull browns, pale beneath, a darker face
    c = pal("#5a4a3a", "#b8a890", head="#4a3e32", wing="#4e4034", tail="#4a3c30", bill="#5a5048", billLo="#4e463e", leg="#8a7a62",
            neck="#5e4e3e", crown="#3e342a", cheek="#4a3e32", throat="#a89a84", thigh="#5a4a3a", rump="#54463a", vent="#a89a84",
            mask="#1c1612", ring="#b4a488", talon="#2a2420", eye="#d8a030", lid="#3a3028", wpad="#4a3c30", primTip="#2e261e", tailTip="#3a3028")
    hc, hr = [.25, .37], [.11, .068, .048]
    make("terror-bird", "a terror bird (Phorusrhacos longissimus), EXTINCT: Phorusrhacos ran the Miocene plains of Patagonia ~15-13 million years ago (the family, the Phorusrhacidae, lived from ~60 million to ~100,000 years ago, Titanis reaching Florida): a flightless predator 2.5 m tall -- the huge head, its skull ~60 cm, with the deep, narrow, axe-like hooked beak, tall as a hatchet and laterally pressed, struck down at prey; a strong S-curved neck, the body fairly level; small wings; long, slender runner's legs, three forward toes with big curved claws; a longish drooped tail. Its plumage is unknown: drawn in a ground hunter's dull browns, paler beneath, with a darker face. Coats: Phorusrhacos, Titanis (greyer), Kelenken (the biggest skull of all; tawny). (rework/ratites/ratites.py)",
         2.4, c, eye=.05, sink=.62, socket=1.1, lid="@lid",
         bill=dict(len=.25, r=.055, droop=8, curve=4, depth=1.6, prof=.22, wprof=.4, wK=.62, upK=.8, loK=.6, tipW=.42, hook=.05, hookR=1.0, lowTip=.85, tip="#2e2824", tipAt=.84, baseY=.0, dx=-.07, dy=-.016),
         **M_(BIG, dict(mesh=[9000, 2400], focus={"head": 6}, cell=.007, tilt=14, trunk=[.21, .115, .1], breast=[.13, .11, .095], bc=[.1, -.01],
         rumpR=[.1, .085, .09], ventR=[.08, .07, .08],
         neck=[[.15, .08, .075], [.19, .17, .066], [.22, .26, .062], [.24, .32, .06]], head=hc, hr=hr, neckK=[.045, .035],
         tail=dict(len=.22, w=.07, n=9, ang=-24, spread=.32, outline="flight", lens=[.85, .95, 1.0, .95, .85], camber=.08),
         fold=dict(S=[.08, .05, .09], T=[-.16, -.0, .08], H=.08, w=.04, pad=PAD(col="@wpad", tipCol="@primTip", len=.55, h=.55, out=.024, th=.026)),
         tars=.24, tib=.18, legr=.02, legz=.06, tibK=2.0, ankK=1.2, toes=.085, toeR=.75, toeDz=(.5, -.45), toeIK=.85, toePads=True, noHallux=True,
         thighR=[.12, .14, .085], tibia="@thigh", talons=.034, clawK=.6, tibBare=.35,
         flightless=True, wing=dict(armK=.4, th=(20, 70), rounded=True, hand=.3),
         walk=dict(deg=30, speed=.9, flex=26),
         flags={"print": "bird", "shy": 1, "peck": .6},
         coats=[{"name": "Phorusrhacos"},
                {"name": "Titanis", "back": "#5e5e58", "head": "#4a4a46", "neck": "#5a5a54", "wing": "#525250", "wpad": "#4e4e4a", "cov": "#555552", "tail": "#4a4a46", "rump": "#585852", "crown": "#3e3e3a", "cheek": "#4a4a46", "under": "#b0aea4", "throat": "#a4a298", "vent": "#a4a298"},
                {"name": "Kelenken", "scale": 1.1, "back": "#7a5e3e", "head": "#6a4e34", "neck": "#7a5e3e", "wing": "#6e5438", "wpad": "#6a5036", "cov": "#6e5438", "tail": "#664c32", "rump": "#745a3c", "crown": "#5a422c", "cheek": "#6a4e34", "under": "#c8b494", "throat": "#bca888"}],
         marks=[P("h", "sheath", [.125, -.004, 0], [.03, .085, .06], "@bill", k=.012, kc=.014),   # (the beak's horn carried back onto the face: no seam where the sharp beak leaves the head)
                ("h", "brow", [.052, .03, .042], [.036, .012, .016], "@crown", {"k": .005, "kc": .003, "mirror": True, "rot": -8}),   # (the brow ridge: a raptor's stare)
                ("h", "snout", [.07, .0, 0], [.075, .08, .05], "@head", {"k": .02, "kc": .01}),   # (the face deep where the axe of a bill roots: its back edge never stands proud of the head)
                P("h", "mask", [.0, .01, .042], [.046, .011, .022], "@mask", mirror=True, rot=-4, k=.003, kc=.002),   # (a narrow dark stripe back from the eye)
                P("h", "ring", [.046, .008, .04], [.015, .015, .014], "@ring", mirror=True, k=.002, kc=.0015),
                P("b", "backD", [-.02, .08, 0], [.19, .05, .09], "@back", k=.015, kc=.012),
                P("b", "underP", [.04, -.07, 0], [.17, .05, .08], "@under", k=.012, kc=.01)],
         post=flat_crown(.5, -.25))))

# =====================================================================================================================
# THE GREATER RHEA
# =====================================================================================================================
@sp
def rhea():
    # the greater rhea (Rhea americana, the nandu) of the South American pampas: smaller than an ostrich, 1.3-1.5 m tall
    # and 20-25 kg -- grey-brown, the plumage soft and loose (feathered, not hair-like); the LONG NECK FEATHERED to the
    # head, grey, the cock's base of the neck and upper breast BLACK, a dark line down the nape and the crown black; the
    # whitish belly and thighs; LARGE WINGS for a ratite, held loose and DROOPING over the flanks like a cloak, used for
    # balance when it jinks; no tail to see; long grey legs, THREE forward toes; a short flat pinkish-grey bill
    c = pal("#8a8478", "#d8d2c4", head="#7a7870", wing="#8e887c", tail="#8a8478", bill="#a89c8c", billLo="#9a8e7e", leg="#8a8a84",
            neck="#8e8c86", crown="#2a2826", cheek="#8a8880", throat="#b4b0a6", thigh="#d0cabc", rump="#848074", vent="#e0dace",
            collar="#2a2826", nape="#3a3834", wpad="#8a8478", primTip="#b8b2a4", plume="#8e887c", plumeT="#c8c2b4", talon="#3a3632", eye="#6a4a2a", lid="#5a5850")
    drape = bplumes("drape", [[.06 - .045 * i, .0 - .006 * i, .135 + .006 * (i % 2)] for i in range(7)],
                    [[-.45 - .05 * i, -1, .3] for i in range(7)], [.26, .28, .3, .3, .3, .28, .25], .065, "@plume", "@plumeT",
                    n=14, up=None, curve=-.08, camber=.06, outline="round", seed=43, vary=.3, jitter=.3)
    make("rhea", "a greater rhea (the nandu) striding over the pampas of South America: smaller than an ostrich, 1.3-1.5 m tall -- grey-brown, the plumage soft and loose; the long neck feathered to the head, grey, the cock's neck-base and upper breast black, a dark line down the nape and the crown black; the whitish belly and thighs; large wings for a ratite, held loose and drooping over the flanks like a cloak (raised for balance as it jinks); no tail to be seen; long grey legs and three forward toes; the short flat pinkish-grey bill. Variant: hen (paler, no black collar). Coats: greater rhea, white (the leucistic birds kept on estancias), lesser (Darwin's) rhea (smaller, brown spotted white). (rework/ratites/ratites.py)",
         1.35, c, eye=.03, sink=.6, socket=1.1, lid="@lid",
         bill=dict(len=.08, r=.023, droop=8, depth=.7, prof=.6, wK=1.15, upK=.7, loK=.5, tipW=.32, rnd=.5),
         **M_(BIG, dict(mesh=[8000, 2200], focus={"head": 6, "tarsL": 3, "tarsR": 3}, tilt=12, trunk=[.27, .16, .15], breast=[.15, .15, .135], bc=[.12, -.02],
         rumpR=[.12, .11, .12], ventR=[.09, .08, .09],
         neck=[[.16, .1, .065], [.21, .22, .045], [.235, .36, .034], [.25, .5, .03]], head=[.265, .53], hr=[.048, .036, .034], neckK=[.04, .025],
         tail=dict(len=.06, w=.03, n=3, ang=-30, spread=.3),
         fold=dict(S=[.12, .09, .15], T=[-.24, -.03, .14], H=.18, w=.06, pad=PAD(col="@wpad", tipCol="@primTip", len=.66, h=.7, out=.04, th=.04, pitch=-14, roll=-14)),
         tars=.25, tib=.13, legr=.022, legz=.075, tibK=1.5, ankK=1.15, heel=.03, footFwd=.012, toes=.12, toeR=.6, toeDz=(.6, -.45), toeIK=.85, toePads=True, noHallux=True,
         thighR=[.11, .13, .085], tibia="@thigh", talons=.022, clawK=.5,
         flightless=True, wing=dict(armK=.6, th=(20, 70), rounded=True, hand=.3),
         walk=dict(deg=28, speed=.9, flex=24),
         flags={"print": "bird", "shy": 6, "peck": .8},
         params={"cock": True},
         variants={"hen": {"scale": .92, "params": {"cock": False}, "colors": {"collar": "#8e8c86", "nape": "#6e6c66", "crown": "#5a5852"}}},
         coats=[{"name": "greater rhea"},
                {"name": "white rhea", "back": "#ece8e0", "under": "#f2efe8", "head": "#e8e4dc", "neck": "#ece8e0", "crown": "#e0dcd2", "cheek": "#e8e4dc", "throat": "#f0ede6",
                 "wing": "#ece8e0", "wpad": "#e4e0d6", "cov": "#ece8e0", "primTip": "#f4f2ec", "plume": "#ece8e0", "plumeT": "#f6f4ef", "collar": "#e0dcd2", "nape": "#e0dcd2",
                 "rump": "#e8e4dc", "thigh": "#f0ede6", "eye": "#4a8ab0", "bill": "#e0c8b8", "billLo": "#d8c0b0", "leg": "#d8c4b8"},
                {"name": "lesser rhea", "scale": .7, "back": "#7a6a56", "wing": "#7e6e5a", "wpad": "#786852", "cov": "#7e6e5a", "plume": "#7e6e5a", "plumeT": "#e8e0d0",
                 "primTip": "#e8e0d0", "neck": "#8a7c68", "head": "#7a6c58", "cheek": "#7a6c58", "crown": "#5a4c3c", "collar": "#8a7c68", "nape": "#6a5c4a", "rump": "#766652"}],
         marks=[("m", "collar", [.17, .14, 0], [.07, .09, .08], "@collar", {"k": .02, "kc": .015, "op": "paint", "bone": "neck", "when": "cock"}),
                P("m", "napeL", [.222, .36, 0], [.03, .2, .03], "@nape", bone="neck2", k=.012, kc=.01, rot=10),
                P("h", "crownD", [-.012, .026, 0], [.05, .028, .04], "@crown", k=.006, kc=.006),
                P("b", "bellyW", [-.02, -.1, 0], [.2, .06, .1], "@vent", k=.015, kc=.015)],
         extra=drape)))

# =====================================================================================================================
# THE KAKAPO
# =====================================================================================================================
PARROT = {}
@sp
def kakapo():
    # the kakapo (Strigops habroptilus), New Zealand's flightless night parrot, the heaviest parrot of all (to 4 kg,
    # 60 cm): a HEAVY, round, short-legged bird that WALKS and climbs -- soft MOSS-GREEN above, finely mottled and barred
    # black and yellow (camouflage on the forest floor), the underparts yellower green; the OWL-LIKE FACE, a disc of
    # fine pale yellowish-brown feathers round the forward eyes, whiskery at the bill; the big pale grey parrot bill; the
    # rounded wings short for its weight (used only to break a fall, spread as it jumps down); a short worn tail; big
    # strong grey feet, two toes forward and two back
    c = pal("#6a8a38", "#a0ac4a", head="#8a9040", wing="#66863a", tail="#6e7c3a", bill="#c8c4b8", billLo="#b8b4a8", leg="#8a8a86",
            crown="#5e7c32", cheek="#a8a058", throat="#a8a456", neck="#6e8a3a", rump="#6e8a3a", vent="#b4b05a", thigh="#9aa448",
            cov="#66863a", wpad="#5e7e34", primTip="#3e5226", tailTip="#56682e", disc="#b8aa6a", rim="#6a6a3a", brow="#c8bc80",
            dark="#1e2614", yel="#c8c050", talon="#5a5854", eye="#1a120c", lid="#4a4a30")
    hc, hr = [.17, .28], [.095, .084, .088]
    PARROT["kakapo"] = .028   # (the bill circle's radius in metres)
    s_ = (.6 * hr[0]) / (.38 * .125)
    # (the whiskery fringe of the disc: fine pale feathers fanned forward round the bill's root)
    whisk = plumes("whisk", [[hc[0] + .078, hc[1] - .008 - .012 * i, .03 + .004 * i] for i in range(5)], [[1, .25 - .15 * i, .55 + .1 * i] for i in range(5)],
                   [.035, .04, .042, .04, .035], .009, "@brow", "@disc", n=5, bone="head", up=[0, 1, 0], curve=.05, camber=.02, seed=73, vary=.25)
    nb.bird("kakapo", "a kakapo on the forest floor at night: New Zealand's flightless owl-parrot, the heaviest parrot of all (to 4 kg, 60 cm long) -- a heavy, round, short-legged bird that walks and climbs; soft moss-green above, finely mottled and barred black and yellow, the underparts yellower green; the owl-like face, a disc of fine pale yellowish-brown feathers round the forward-set eyes, whiskery at the bill; the big pale grey parrot bill; the rounded wings short for its weight (only to break a fall); a short worn tail; big strong grey feet, two toes forward and two back. Critically endangered: some 250 birds, every one named, on predator-free islands. Coats: green, olive (the rarer browner birds). (rework/ratites/ratites.py)",
         .6, c, eye=.024, sink=.72, socket=1.08, lid="@lid",
         eyeAt=[.06, .02, .05], eyeFrom=[.0, .02, .05],
         bill=dict(len=.06, r=.03, custom=True),
         **M_(BIG, dict(mesh=[6500, 1500], focus={"head": 4}, cell=.0026, patScale=.12, tilt=18, trunk=[.22, .15, .16], breast=[.15, .14, .15], bc=[.08, -.02],
         rumpR=[.1, .09, .1], ventR=[.08, .07, .08],
         neck=[[.11, .1, .1], [.14, .18, .095]], head=hc, hr=hr, neckK=[.05, .04],
         tail=dict(len=.2, w=.06, n=8, ang=-14, spread=.18, lens=[.85, .95, 1.0, .95, .85], bars={"n": 6, "dark": .35}),
         fold=dict(S=[.1, .07, .15], T=[-.24, .02, .12], H=.13, w=.055, pad=PAD(col="@wpad", tipCol="@primTip", len=.62, h=.62, out=.03, th=.034)),
         tars=.06, tib=.04, gap=.01, legr=.02, legz=.065, toes=.075, zygo=True, thighR=[.08, .09, .065], talons=.016, clawK=.5,
         flightless=True, wing=dict(armK=.8, th=(20, 70), rounded=True, hand=.35),
         walk=dict(deg=20, speed=.7, flex=22),
         flags={"print": "bird", "shy": 2, "peck": .5, "active": "night"},
         coats=[{"name": "kakapo"},
                {"name": "kakapo, olive", "back": "#6e7434", "wing": "#6a7032", "cov": "#6a7032", "wpad": "#62682e", "crown": "#62682e", "neck": "#707634", "rump": "#707634", "under": "#a09a4a"}],
         pats={**{k_: {"pat": "mottle"} for k_ in ("trunk", "rump", "belly")},
               **{k_: {"pat": "palespots", "frame": {"o": "$body", "u": [0, 1, 0], "r": .018}} for k_ in ("back", "wing", "crown")}},
         marks=[P("b", "backD", [-.02, .1, 0], [.2, .07, .13], "@back", k=.02, kc=.02),
                ("h", "ruff", [.045, -.012, .035], [.05, .06, .045], "@disc", {"k": .012, "kc": .006, "mirror": True}),   # (the facial disc: a soft fullness round each eye)
                P("h", "faceD", [.06, -.01, .035], [.045, .055, .05], "@disc", mirror=True, k=.006, kc=.006),
                P("h", "chinD", [.07, -.05, 0], [.04, .03, .05], "@disc", k=.006, kc=.006)],
         extra=chainx(whisk, parrot_bill(hc, hr, PARROT["kakapo"] / .6, "@bill", "@billLo", wz=.85)))))

# =====================================================================================================================
# THE BALD EAGLE AND THE HARPY EAGLE: fliers on the eagle's soaring plan (birds/raptor.py through bigbirds.py's `flier`,
# as the harrier and the osprey are): authored at the golden eagle's size, scaled; perch legs from perch/perchlegs.py
# =====================================================================================================================
EAGLES = set()
def _flier(*a, **k):
    import bigbirds   # (its `flier`: the buzzard's perch-leg spec scaled to this bird, then raptor.raptor)
    bigbirds.flier(*a, **k)

@sp
def bald_eagle():
    # the bald eagle (Haliaeetus leucocephalus), the sea eagle of North America: big and dark, ~0.9 m long and 2 m
    # across -- the DARK BROWN body and wings, the snow-WHITE HEAD and neck and the WHITE TAIL (the adult's, from its
    # fifth year); the BIG, deep, hooked YELLOW BILL, the pale yellow eye under a flat brow, the YELLOW FEET with their
    # black talons, the tarsi half feathered; long, broad, plank-like wings held flat, the primaries fingered; a
    # wedge-shaped tail. Coats: the juvenile (brown blotched white, the bill dark), the white-tailed eagle of Europe
    # (pale brown head), Steller's sea eagle (the white shoulders and thighs, the huge orange bill)
    EAGLES.add("bald-eagle")
    c = {"back": "#3a2818", "chest": "#3e2a1a", "belly": "#36261a", "head": "#f4f2ec", "nape": "#f0eee8", "crown": "#f6f4ee", "face": "#f2f0ea",
         "beak": "#e8b42a", "cere": "#ecc23a", "thigh": "#3a2818", "foot": "#e8c030", "talon": "#151210", "eye": "#ece4a8",
         "remex": "#2e2016", "remTip": "#1e140e", "pTip": "#140e0a", "cov": "#3e2c1c", "covTip": "#4a3422", "carpal": "#2a1c12",
         "lining": "#3a2818", "tail": "#f4f2ec", "tailTip": "#ecebe4", "streak": "#3a2818", "edge": "#3a2818", "neckW": "#f2f0ea", "should": "#3e2c1c"}
    W = dict(zW=.5, zT=.98, dih=.04, chord=.25, deg=26, hand=15, speed=.38, hsweep=.06, htaper=.7, kink=.06,
             ucov=[{"id": "ulesser", "s": .34, "len": .1, "w": .042, "n": 6, "color": "@lining", "tip": "@lining"},
                   {"id": "ugreater", "s": .16, "len": .15, "w": .046, "n": 8, "color": "@lining", "tip": "@remex"}],
             sec={"n": 11, "len": .28, "lens": [.25, .28, .3, .29, .26], "w": .05, "outline": "round", "color": "@remex", "tip": "@remTip"},
             prim={"n": 7, "a": (8, 46), "lens": [.3, .36, .4, .4, .36], "w": .052, "color": "@remex", "tip": "@pTip", "curve": .05},
             covs=[{"id": "lesser", "s": .4, "len": .1, "w": .042, "n": 3, "h": .7, "color": "@cov", "tip": "@covTip"},
                   {"id": "greater", "s": .18, "len": .15, "w": .045, "n": 5, "color": "@cov", "tip": "@covTip"}],
             pcov={"s": .16, "len": .13, "w": .044, "n": 2, "color": "@cov", "tip": "@covTip"},
             under=[{"s": .2, "w": .3, "color": "@lining"}, {"s": .5, "w": .2, "color": "@carpal"}])
    T = dict(n=7, len=.3, spread=20, w=.054, lens=[.27, .29, .31, .29, .27])
    extra = [ell("neckW", [.2, .445, 0], [.085, .062, .075], "@neckW", k=.03, kc=.02),                    # (the white of the head carried down the neck)
             ell("should", [.06, .43, 0], [.12, .05, .085], "@should", k=.03, kc=.02),                    # (Steller's white shoulders: brown on the others)
             ell("gapeY", [.35, .452, .022], [.02, .006, .006], "@cere", k=.004, kc=.0015, bone="head", mirror=True)]   # (the yellow gape line back under the eye)
    coats = [{"name": "bald eagle"},
             {"name": "bald eagle, juvenile", "head": "#4a3624", "nape": "#4e3826", "crown": "#463220", "face": "#4a3624", "neckW": "#4a3624", "tail": "#8a7458", "tailTip": "#3a2a1c",
              "chest": "#5a4430", "belly": "#7a6448", "lining": "#9a8466", "beak": "#2e2a26", "cere": "#5a5040", "eye": "#6a4a2a", "back": "#4a3420", "cov": "#6a5038", "covTip": "#a08868"},
             {"name": "white-tailed eagle", "head": "#c8b894", "nape": "#bcac88", "crown": "#c4b490", "face": "#c0b08c", "neckW": "#b4a07c", "back": "#5a4430", "chest": "#5a4430",
              "belly": "#4e3a28", "cov": "#6a5238", "covTip": "#8a7050", "lining": "#4a3828", "eye": "#e8d890"},
             {"name": "Steller's sea eagle", "head": "#2a2018", "nape": "#2a2018", "crown": "#2a2018", "face": "#2a2018", "neckW": "#2a2018", "back": "#1e1812", "chest": "#1e1812",
              "belly": "#1e1812", "should": "#f4f2ec", "thigh": "#f0eee8", "beak": "#e8901e", "cere": "#e8a02a", "cov": "#241c14", "lining": "#241c14"}]
    _flier("bald-eagle", .95, "a bald eagle soaring over the water: the sea eagle of North America, ~0.9 m long and 2 m across -- the dark brown body and wings, the snow-white head and neck and the white wedge of a tail (the adult's, from its fifth year); the big, deep, hooked yellow bill, the pale yellow eye under a flat brow; long, broad, plank-like wings held flat, the primaries fingered; the yellow feet with their black talons drawn up. Coats: juvenile (brown blotched white, the bill dark), white-tailed eagle (Europe's: the pale brown head), Steller's sea eagle (Kamchatka and Hokkaido: black, the white shoulders and thighs, the huge orange bill). (rework/ratites/ratites.py)",
           c, W, T, {"bill": 1.15, "shelf": 1.25, "dome": .95, "eye": 1.0, "lid": "@cere"}, extra, {"alt": [15, 130], "speed": [4, 8], "hz": .38}, coats,
           dict(tars=.095, tarsR=.013, claw=.034, toeR=.012), tris=(4200, 1100))

def double_crest(id, at, L, w, col, tip, n=5, rise=1.4):
    """the harpy's double crest: two fans of long feathers from the back of the crown, one each side of the midline,
       raised up and back (the eagle's authored frame: metres before raptor scales it)"""
    rows = [row([at[0] + .004 * i, at[1] - .004 * i, .012 + .006 * i], [at[0] - L * (.7 + .05 * i), at[1] + L * (rise - .12 * i) * .7, .02 + .012 * i], w, up=[0, 0, 1]) for i in range(n)]
    return fea(id, rows, n * 2, col, tip, outline="flight", camber=.04, curve=-.08, seed=59, bone="head", mirror=True, vary=.2, jitter=.2)

@sp
def harpy_eagle():
    # the harpy eagle (Harpia harpyja), the great eagle of the American rainforests, hunting sloths and monkeys in the
    # canopy: ~1 m long, the heaviest eagle with the biggest TALONS of any (the hind claw 7 cm) -- the PALE GREY HEAD
    # with the DOUBLE CREST of long dark-grey feathers raised in two horns, a faint facial disc, the BLACK BAND across
    # the chest, the WHITE breast and belly and the white thighs barred black; slate-black back and wings; short, broad,
    # rounded wings for the forest and a LONG tail, black with three grey bands; the black hooked bill, dark eye;
    # thick yellow tarsi and huge yellow feet
    EAGLES.add("harpy-eagle")
    c = {"back": "#2e3034", "chest": "#f2f0ec", "belly": "#f4f2ee", "head": "#a4a8aa", "nape": "#8a8e92", "crown": "#8e9296", "face": "#b4b8ba",
         "beak": "#1e1e20", "cere": "#3a3a3c", "thigh": "#f0eeea", "foot": "#e8c030", "talon": "#121212", "eye": "#3a2418",
         "remex": "#3a3c40", "remTip": "#1e1e22", "pTip": "#18181a", "cov": "#2e3034", "covTip": "#3a3c40", "carpal": "#2a2a2e",
         "lining": "#f2f0ec", "tail": "#2a2a2e", "tailTip": "#1e1e20", "streak": "#1e1e20", "edge": "#2e3034", "band": "#1e1e20", "crest": "#3a3c40", "crestT": "#2a2a2c", "tband": "#8a8e92"}
    W = dict(zW=.44, zT=.86, dih=.02, chord=.28, deg=28, hand=16, speed=.48, hsweep=.04, htaper=.78, kink=.05,
             ucov=[{"id": "ulesser", "s": .34, "len": .1, "w": .044, "n": 6, "color": "@lining", "tip": "@lining"},
                   {"id": "ugreater", "s": .16, "len": .16, "w": .048, "n": 8, "color": "@lining", "tip": "@lining"}],
             sec={"n": 11, "len": .3, "lens": [.27, .3, .31, .3, .28], "w": .054, "outline": "round", "color": "@remex", "tip": "@remTip", "bars": {"n": 4, "dark": .55}},
             prim={"n": 6, "a": (8, 40), "lens": [.28, .32, .34, .34, .32], "w": .056, "color": "@remex", "tip": "@pTip", "curve": .04, "bars": {"n": 4, "dark": .55}},
             covs=[{"id": "lesser", "s": .4, "len": .1, "w": .044, "n": 3, "h": .7, "color": "@cov", "tip": "@covTip"},
                   {"id": "greater", "s": .18, "len": .16, "w": .047, "n": 5, "color": "@cov", "tip": "@covTip"}],
             pcov={"s": .16, "len": .13, "w": .046, "n": 2, "color": "@cov", "tip": "@covTip"},
             under=[{"s": .2, "w": .3, "color": "@lining"}])
    T = dict(n=7, len=.4, spread=12, w=.056, lens=[.38, .39, .4, .39, .38], bars={"n": 4, "dark": .75})
    extra = [ell("backP", [-.02, .468, 0], [.3, .03, .11], "@back", k=.01, kc=.01, op="paint"),             # (the slate back over the white body, painted)
             ell("band", [.225, .41, 0], [.055, .085, .14], "@band", k=.01, kc=.006, op="paint"),     # (the black band across the chest)
             ell("hood", [.25, .45, 0], [.04, .045, .08], "@head", k=.01, kc=.01, op="paint"),          # (the grey of the head down the neck to the band)
             ell("disc", [.335, .462, .026], [.02, .03, .016], "@face", k=.006, kc=.004, bone="head", mirror=True),   # (the faint facial disc)
             double_crest("crest", (.285, .505), .07, .018, "@crest", "@crestT", n=6)]
    coats = [{"name": "harpy eagle"},
             {"name": "harpy eagle, juvenile", "head": "#e8e6e0", "face": "#ecebe6", "crown": "#dcdad4", "nape": "#d0cec8", "back": "#9a9690", "cov": "#a8a49e", "covTip": "#b8b4ae",
              "band": "#c8c6c0", "crest": "#c8c6c0", "crestT": "#b0aea8", "tail": "#8a8680", "eye": "#6a5a4a"},
             {"name": "Philippine eagle", "head": "#c8a060", "face": "#b89458", "crown": "#b08c50", "nape": "#a88448", "crest": "#9a7440", "crestT": "#3a2a1a", "back": "#5a4430",
              "cov": "#5a4430", "covTip": "#7a6048", "band": "#f2f0ec", "beak": "#5a6a7a", "cere": "#6a7a8a", "eye": "#8aa0c8", "tail": "#5a4430", "tband": "#7a6048"}]
    _flier("harpy-eagle", 1.05, "a harpy eagle gliding through the rainforest canopy: the great eagle of the Americas' forests, ~1 m long, that takes sloths and monkeys from the trees -- the heaviest eagle, with the biggest talons of any (the hind claw 7 cm); the pale grey head with its double crest of long dark-grey feathers raised in two horns and a faint owl-like facial disc, the black band across the chest, the white breast and belly, the white thighs barred black; slate-black back and wings; short, broad, rounded wings for the forest and a long black tail with grey bands; the black hooked bill, the dark eye; thick yellow tarsi and huge yellow feet. Coats: juvenile (pale grey and white), Philippine eagle (the monkey-eating eagle: the shaggy tawny crest, the blue-grey bill, white below). (rework/ratites/ratites.py)",
           c, W, T, {"bill": 1.05, "shelf": 1.1, "dome": 1.15, "eye": 1.05}, extra, {"alt": [6, 45], "speed": [4, 8], "hz": .48}, coats,
           dict(tars=.11, tarsR=.019, thighR=.05, claw=.055, toeR=.016), tris=(4200, 1100))

# =====================================================================================================================
if __name__ == "__main__":
    names = sys.argv[1:] or list(SP)
    sys.path.insert(0, CG + "/prehistoric"); import rept, fcntl
    for n in names:
        SP[n]()
        with open("/home/martin/store/apps/multiverse/temp/index.lock", "a") as lk:
            fcntl.flock(lk, fcntl.LOCK_EX); rept.index_add(["creatures/birds/" + n], "creatures/birds/")
        cwd = os.getcwd(); os.chdir(CG + "/sharp")
        if n in PARROT:   # (the parrot's bill: exotic.py's macaw way -- its chain made two horns, then the cockatiel's profile scaled)
            import bills, review
            bills.chain("birds/" + n, "upperBill", "lowerBill", every=1, extra_lower=["lowerBill"])
            k = PARROT[n] / (.027 * .32); review.parrotbill("birds/" + n, .183 * k, .235 * k, .18 * k, .227 * k, 1.1, 0.9)
        elif n in EAGLES:
            import bills; bills.pair("birds/" + n, "upper", "lower")
        else: finish(n)
        os.chdir(cwd)
