# hymen.py (2026-11-21): BEES AND WASPS on insectlib.py + wlib.py -- honeybee, bumblebee, wasp, hornet.
# `python3 hymen.py [names]` (none: all) writes assets/creatures/others/<name>.json whole (NOT indexed: NEW.txt).
# Body lengths (x forward, y up, z left; head front to sting 1 long; Bug(L) the metres).
#
# THE PLAN: a head with two great kidney-shaped compound eyes, three ocelli on the crown, ELBOWED antennae (a long scape
# then a whip), short jaws; a THORAX that carries the legs and four wings (the hind pair hooked to the fore and smaller);
# a WAIST (the petiole: a bee's short and hidden, a wasp's and a hornet's a pinched stalk) and the GASTER, ringed by its
# segments, a sting at its end. At rest the wings lie FOLDED FLAT back over the gaster (the variant "flying": swung out
# sideways and beating). A wasp folds each forewing lengthwise, so its wings look narrow and dark along the sides.
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__file__))
from wlib import *

SPECIES = {}
def species(f): SPECIES[f.__name__.replace("_", "-")] = f; return f
TAIL = (" Written whole by code/tools/creaturegen/rework/winged/hymen.py on insectlib.py + wlib.py (jointed legs on a walking gait, "
        "elbowed antennae that wave, the wings folded flat over the abdomen -- swung out and beating in the variant \"flying\").")

# the forewing and hindwing of a bee or wasp in their own 2D (y the span from the root, x the chord: + the leading edge)
FORE = [[.04, .02], [.08, .25], [.1, .5], [.1, .72], [.07, .9], [.02, .99], [-.05, 1.0], [-.12, .93], [-.17, .78], [-.2, .58], [-.19, .38], [-.14, .18], [-.07, .05], [-.035, 0]]
HIND = [[.03, .02], [.05, .3], [.05, .6], [.03, .85], [-.02, .98], [-.08, .97], [-.14, .82], [-.16, .6], [-.14, .35], [-.09, .12], [-.035, 0]]
# veins: the costa and radius along the leading edge, the marginal and submarginal cells' veins, the cubitus
FORE_V = [([[.05, .03], [.08, .25], [.09, .45]], .022), ([[.02, .05], [.03, .3], [.04, .48], [.06, .62], [.06, .78]], .014),
          ([[.06, .48], [.0, .55], [-.06, .62], [-.08, .72]], .011), ([[.03, .3], [-.04, .36], [-.1, .45], [-.13, .58]], .011),
          ([[-.02, .1], [-.08, .28], [-.13, .45], [-.16, .62]], .011), ([[.06, .62], [-.03, .7], [-.08, .72]], .009)]
HIND_V = [([[.03, .04], [.045, .3], [.04, .55]], .016), ([[0, .05], [-.04, .3], [-.07, .5]], .01)]

def aculeate(name, L, colors, about, coats=None, variants=None, params=None, *, y=.22, head=None, eye=None, thorax=None,
             waist=None, gaster=None, legs=None, ant=None, fore=.7, wing_out=10, wing_y=None, wing_col="@wing", vein="@vein", chord=1.0, vscale=1.0,
             fold=False, hair=.0, tris=(14000, 3200)):
    b = WBug(name, L, colors, about + TAIL, coats=coats, variants={**(variants or {}), "flying": {"params": {"fly": True}}},
             params={"fly": False, **(params or {})}, legLen=.35, tris=tris)
    TH = thorax
    HD = head
    GA = gaster
    b.trunk(body=[TH[0][0], TH[0][1]], head=[HD[0][0] - HD[1][0] * .6, HD[0][1]], abdomen=[waist[0][0], waist[0][1]], r=.08)
    b.head_at, b.head_r = HD[0], .16
    b.ell("thorax", *TH, "@thorax", k=.03, hair=hair, wet=.25)
    b.ell("head", *HD, "@head", k=.025, bone="head", hair=hair * .6, wet=.25)
    b.eye(*eye)
    hx, hy, hr = HD[0][0], HD[0][1], HD[1]
    b.ocelli([[hx - hr[0] * .2, hy + hr[1] * .95, 0], [hx - hr[0] * .45, hy + hr[1] * .88, hr[2] * .22]], .014)
    # jaws: short, toothed, crossing in front of the mouth
    b.mandible([[hx + hr[0] * .55, hy - hr[1] * .75, hr[2] * .35], [hx + hr[0] * .8, hy - hr[1] * .95, hr[2] * .3], [hx + hr[0] * .85, hy - hr[1] * 1.05, hr[2] * .05]],
               .022, "@mand", up=[0, 0, 1])
    b.ell("waist", *waist, "@waist", k=.012, bone="abdomen", hair=hair * .6, wet=.3)
    b.sweep("gaster", GA, "@gaster", bones=["abdomen"], k=.02, hair=hair, wet=.3)
    tip = GA[-1]
    b.horn("sting", [[tip[0] + .03, tip[1], 0, .012], [tip[0] - .01, tip[1] - .003, 0, .008], [tip[0] - .045, tip[1] - .008, 0, 0]], "@sting", bone="abdomen", mirror=False, sides=5)
    b.antenna("elbow", ant, .013, "@ant", n=12, club=0, scape=.016, wave=10, speed=.9)
    b.legs(legs, speed=2.0, swing=12, lift=12)
    # the wings: folded flat back over the gaster, the forewing over the hindwing; flying: swung out and beating
    wy = wing_y if wing_y is not None else TH[0][1] + TH[1][1] * .8
    o = [TH[0][0] + TH[1][0] * .15, wy, TH[1][2] * .62]
    b.wingbones("wing", o, deg=45, speed=9, spread=[0, 72, 0])
    b.wingbones("hwing", add(o, [-.05, -.012, -.01]), deg=45, speed=9, phase=.4, spread=[0, 62, 0])
    span = rot_y([-1, 0, 0], wing_out)   # (+: the tip out to the left -- a V)       # (back, splayed a little outward)
    span = rot_axis(span, [0, 0, 1], 4)       # (and falling slightly toward the tip, over the gaster's dome)
    lead = [0, -.08, 1] if not fold else [0, -.8, 1]   # (a wasp's forewing folded: its leading half turned down the flank)
    fp = Plane(o, rot_y(lead, wing_out), span, fore)   # (the chord turned with the span: else the V is projected away)
    hp = Plane(add(o, [-.05, -.012, -.01]), rot_y([0, -.06, 1], wing_out + 4), rot_y(span, 4), fore * .7)
    clear_wing(b, "hindWing", hp, HIND, wing_col, "hwingL", veins=HIND_V, vein_col=vein, rim=.01, chord=chord, vscale=vscale)
    clear_wing(b, "foreWing", fp, FORE, wing_col, "wingL", veins=FORE_V, vein_col=vein, rim=.012,
               stig=([.07, .5], .03, .012, 0, vein), chord=chord, vscale=vscale)
    return b

def bee_legs(xs=(.27, .2, .13), hy=.15, hz=.055, sc=1.0, hind_flat=2.2):
    L = [(.15, .15, .19), (.17, .18, .21), (.21, .23, .25)]
    L = [tuple(v * sc for v in l) for l in L]
    sp = six(xs, hy, hz, L, [(.025, .02, .013), (.026, .021, .013), (.03, .026, .016)], yaws=(50, -6, -42), rise=(35, 36, 38),
             extra=({"tarsi": 5}, {"tarsi": 5}, {"tarsi": 5, "flat": hind_flat}))
    return sp

def gaster_bands(b, xs, ymid, h, w, col, wid=.018, id="ring"):
    for i, x in enumerate(xs):
        b.band(f"{id}{i}", x + wid / 2, x - wid / 2, ymid, h, w, col, kc=.006, bone="abdomen")

# ---------------------------------------------------------------------------------------------------------------------
# BEE (the western honeybee, Apis mellifera, a worker 13 mm): slim for a bee; head and thorax covered in fawn hair, the
# eyes hairy; the gaster amber-brown banded black-brown at the back edge of each ring, a pale band of fine hair at the
# front of each; elbowed black antennae; the hind legs' tibiae broad and flat -- the POLLEN BASKETS, packed with an
# orange load in the variant "with pollen"; four clear wings, smoky-veined, folded flat over the gaster.
@species
def bee():
    LEGS = bee_legs()
    b = aculeate("bee", .013, {"thorax": "#7a5a34", "head": "#4a3a2a", "eye": "#2a2018", "mand": "#5a3a1c", "waist": "#6a4a2a",
                               "gaster": "#c08a3a", "dark": "#3a2414", "fuzz": "#d8c08a", "sting": "#3a2a1a", "ant": "#2a1e16",
                               "leg": "#3a2a1c", "wing": "#a8acae", "vein": "#2a241e", "pollen": "#f0a820"},
                 "A bee -- the western honeybee (Apis mellifera), a worker 13 mm long: a head and thorax covered in fawn hair, hairy compound "
                 "eyes and three ocelli on the crown; elbowed antennae; the gaster amber-brown, each ring's back edge black-brown and a band of "
                 "pale hair at its front; a barbed sting; on each hind leg the broad flat tibia of the pollen basket (the variant \"with pollen\": "
                 "packed with an orange load); four clear, finely veined wings folded flat over the gaster at rest. Coats: the dark European "
                 "bee (Apis mellifera mellifera) and the golden Italian.",
                 coats=[{"name": "worker"}, {"name": "dark European", "gaster": "#5a3a22", "thorax": "#4a3624", "fuzz": "#a89070"},
                        {"name": "Italian (golden)", "gaster": "#e0a040", "dark": "#7a4a1c", "thorax": "#8a6a3a"}],
                 variants={"with pollen": {"params": {"pollen": True}}}, params={"pollen": False},
                 head=([.4, .24, 0], [.075, .115, .11]), eye=([.4, .26, .085], [.045, .1, .035]),
                 thorax=([.21, .25, 0], [.14, .13, .125]), waist=([.06, .22, 0], [.035, .06, .055]),
                 gaster=[[.07, .22, 0, .07, 1.0], [-.04, .21, 0, .14, .95], [-.2, .2, 0, .155, .92], [-.36, .17, 0, .11, .9], [-.47, .15, 0, .05, .9], [-.51, .145, 0, .012, .9]],
                 legs=LEGS, ant=[[.46, .28, .035], [.5, .4, .07], [.6, .43, .12], [.68, .38, .16], [.72, .31, .18]], wing_out=16, fore=.64, chord=.85, vscale=1.5,
                 hair=.9)
    # the gaster's rings: a pale hair band at the front of each tergite, a dark band at its back edge
    gaster_bands(b, (-.06, -.17, -.28, -.38, -.46), .2, .17, .17, "@dark", wid=.04, id="dark")
    gaster_bands(b, (-.01, -.115, -.225, -.33), .2, .17, .17, "@fuzz", wid=.018, id="pale")
    # pollen loads (the variant): an orange lump on each hind tibia
    H = LEGS[2]; M = lerp(H["knee"], H["ankle"], .6)
    q = b.ell("pollen", add(M, [0, 0, .02]), [.06, .05, .04], "@pollen", bone="tibia2L", mirror=True, k=.01)
    q["when"] = "pollen"
    for i, (p, d) in enumerate(ell_dirs([.21, .25, 0], [.14, .13, .125], 7, 4, -.7, .8, (10, 170))):
        b.hair(f"thfuzz{i}", p, d, .032, .005, "@fuzz")
    b.save()

def fuzz(b, pts_dirs, ln, r, color_of, bone, id):
    for i, (p, d) in enumerate(pts_dirs):
        b.hair(f"{id}{i}", p, d, ln, r, color_of(p), bone=bone, bend=[-1.6, -.5, 0])

# BUMBLEBEE (the buff-tailed bumblebee, Bombus terrestris, a worker 17 mm): ROUND and dense with fur -- black, a
# dark-yellow collar across the front of the thorax and a second yellow band across the gaster, the tail buff-white;
# a short head with a longer face than a honeybee's; short elbowed antennae; black hairy legs, the hind ones with pollen
# baskets; small smoky-brown wings for so heavy a body. Coats: the white-tailed and the red-tailed bumblebee.
@species
def bumblebee():
    LEGS = bee_legs(xs=(.27, .2, .12), hy=.15, hz=.07, sc=.95, hind_flat=2.0)
    b = aculeate("bumblebee", .017, {"thorax": "#1a1816", "head": "#1a1816", "eye": "#141210", "mand": "#2a2016", "waist": "#1a1816",
                                     "gaster": "#1a1816", "yellow": "#d8a62a", "tail": "#ece4d0", "sting": "#2a2016", "ant": "#141210",
                                     "leg": "#1e1a18", "wing": "#a89c88", "vein": "#4a3c2c", "pollen": "#e8b030"},
                 "A bumblebee -- the buff-tailed bumblebee (Bombus terrestris), a worker 17 mm long: round and dense with fur, black with a "
                 "dark-yellow collar across the front of the thorax and a second yellow band across the gaster, the tail buff-white; a short "
                 "head, hairy all over; short elbowed antennae; black hairy legs, the hind ones with pollen baskets (the variant \"with pollen\"); "
                 "small smoky-brown wings, folded back over the gaster at rest. Coats: the white-tailed and the red-tailed bumblebee.",
                 coats=[{"name": "buff-tailed"}, {"name": "white-tailed", "yellow": "#e8c030", "tail": "#f8f6f0"},
                        {"name": "red-tailed", "yellow": "#1a1816", "tail": "#c8501e"}],
                 variants={"with pollen": {"params": {"pollen": True}}}, params={"pollen": False},
                 head=([.4, .24, 0], [.075, .11, .1]), eye=([.405, .265, .075], [.04, .085, .03]),
                 thorax=([.21, .26, 0], [.155, .16, .16]), waist=([.05, .22, 0], [.035, .07, .07]),
                 gaster=[[.05, .22, 0, .09, 1.0], [-.05, .22, 0, .18, .92], [-.2, .21, 0, .205, .9], [-.35, .19, 0, .16, .88], [-.46, .17, 0, .08, .85], [-.5, .16, 0, .02, .85]],
                 legs=LEGS, ant=[[.46, .29, .035], [.49, .38, .065], [.57, .41, .1], [.63, .37, .13], [.66, .31, .14]],
                 fore=.56, wing_y=.4, hair=1.0, tris=(16000, 3600))
    b.band("collar", .4, .25, .27, .2, .2, "@yellow", kc=.015)
    b.band("gBand", -.01, -.13, .22, .23, .23, "@yellow", kc=.012, bone="abdomen")
    b.band("tail", -.33, -.56, .19, .23, .23, "@tail", kc=.015, bone="abdomen")
    H = LEGS[2]; M = lerp(H["knee"], H["ankle"], .6)
    q = b.ell("pollen", add(M, [0, 0, .02]), [.065, .055, .045], "@pollen", bone="tibia2L", mirror=True, k=.01)
    q["when"] = "pollen"
    def thc(p): return "@yellow" if p[0] > .26 else "@thorax"
    def gac(p): return "@yellow" if -.13 < p[0] < -.01 else "@tail" if p[0] < -.33 else "@gaster"
    fuzz(b, ell_dirs([.21, .26, 0], [.155, .16, .16], 8, 5, -.75, .85, (5, 165)), .045, .006, thc, "body", "thFuzz")
    fuzz(b, ell_dirs([-.2, .21, 0], [.3, .18, .2], 8, 6, -.85, .75, (5, 150)), .042, .006, gac, "abdomen", "gaFuzz")
    fuzz(b, ell_dirs([.4, .25, 0], [.07, .1, .09], 4, 2, -.6, .2, (5, 60)), .035, .005, lambda p: "@head", "head", "hdFuzz")
    b.save()

def wasp_gaster(b, xs, ymid, band_w, spots=True, tri=True):
    """a wasp's tergites: each yellow with a black front band, a black point running back from it and two black dots"""
    for i, x in enumerate(xs):
        b.band(f"wBand{i}", x, x - band_w, ymid, .24, .24, "@black", kc=.006, bone="abdomen")
        if tri and i < len(xs) - 1:
            p = b.on_sweep("gaster", x - band_w - .03, 0)
            b.spot(f"wTri{i}", p, None, "@black", rr=[.04, .03, .022], bone="abdomen")
        if spots and i < len(xs) - 1:
            p = b.on_sweep("gaster", x - band_w - .045, 62)
            b.spot(f"wDot{i}", p, None, "@black", rr=[.022, .022, .022], bone="abdomen", mirror=True)

# WASP (the common wasp, Vespula vulgaris, a worker 15 mm): smooth and glossy, almost hairless; WARNING colours -- the
# gaster yellow, each ring with a black front band drawn back into a point on the midline and two black dots beside it;
# a pinched WAIST; the thorax black with yellow lines down its front edges and yellow spots on the scutellum; a yellow
# face with a black anchor mark, the eyes deeply notched; long black elbowed antennae; yellow legs; amber-smoked wings
# folded LENGTHWISE at rest, so they lie narrow along the sides of the gaster.
@species
def wasp():
    LEGS = six((.27, .2, .13), .15, .05, [(.15, .15, .17), (.17, .18, .2), (.2, .23, .24)], [(.022, .018, .011), (.023, .018, .011), (.025, .02, .012)],
               yaws=(50, -6, -42), rise=(35, 36, 38), extra=({"col": ("@black", "@yellow", "@yellow")}, {"col": ("@black", "@yellow", "@yellow")}, {"col": ("@black", "@yellow", "@yellow")}))
    b = aculeate("wasp", .015, {"thorax": "#141210", "head": "#141210", "black": "#141210", "yellow": "#f2c418", "eye": "#3a2c1a", "mand": "#c89a18",
                                "waist": "#141210", "gaster": "#f2c418", "sting": "#3a2a14", "ant": "#141210", "leg": "#f2c418",
                                "wing": "#b8a678", "vein": "#6a5434"},
                 "A wasp -- the common wasp (Vespula vulgaris), a worker 15 mm long: smooth, glossy and nearly hairless, in warning colours -- "
                 "the gaster yellow, each ring with a black front band drawn back into a point on the midline and two black dots beside it; a "
                 "pinched waist; the thorax black with yellow lines down its front edges and yellow spots on the scutellum; a yellow face with "
                 "a black anchor mark, the eyes deeply notched; long black elbowed antennae; yellow legs; amber-smoked wings folded lengthwise "
                 "at rest, lying narrow along the gaster's sides. Coat: the German wasp (three black dots on the face).",
                 coats=[{"name": "common wasp"}, {"name": "German wasp", "yellow": "#f6cc20"}],
                 head=([.4, .23, 0], [.07, .11, .105]), eye=([.395, .25, .082], [.04, .1, .03]),
                 thorax=([.22, .24, 0], [.13, .115, .11]), waist=([.065, .2, 0], [.04, .035, .035]),
                 gaster=[[.05, .2, 0, .03, 1.0], [.0, .2, 0, .1, .95], [-.12, .19, 0, .15, .92], [-.28, .17, 0, .13, .9], [-.42, .14, 0, .06, .9], [-.5, .13, 0, .012, .9]],
                 legs=LEGS, ant=[[.46, .27, .035], [.5, .38, .07], [.6, .43, .13], [.7, .4, .19], [.76, .32, .22]],
                 fore=.62, fold=True, hair=.1)
    for s in b.shapes:
        if s["id"] in ("thorax", "head", "gaster", "waist"): s["wet"] = .55
    wasp_gaster(b, (.01, -.1, -.21, -.31, -.4), .18, .035)
    # the face: yellow with the black anchor; the thorax's yellow lines and spots
    b.spot("face", [.47, .2, 0], None, "@yellow", rr=[.05, .09, .07], bone="head")
    b.spot("anchor", [.475, .2, 0], None, "@black", rr=[.03, .03, .012], bone="head")
    b.spot("brow", [.45, .28, .05], None, "@yellow", rr=[.02, .03, .02], bone="head", mirror=True)
    b.line("pronLine", [[.33, .24, .095], [.3, .29, .085], [.26, .33, .065]], .014, "@yellow", mirror=True)
    for i, (x, z) in enumerate(((.12, .03), (.16, .05))):
        b.spot(f"scutSpot{i}", b.on_ell([.22, .24, 0], [.13, .115, .11], (x - .22, .9, z)), None, "@yellow", rr=[.015, .015, .015], mirror=True)
    b.save()

# HORNET (the European hornet, Vespa crabro, a worker 25 mm): the giant of the wasps -- head and thorax CHESTNUT and
# black, the face and the broad crown behind the eyes yellow-orange; the gaster's first ring chestnut-brown, the second
# brown edged yellow, the rest yellow with paired brown spots; a waist; red-brown legs; amber wings folded lengthwise.
@species
def hornet():
    LEGS = six((.27, .2, .13), .15, .05, [(.15, .15, .17), (.17, .18, .2), (.2, .23, .24)], [(.022, .018, .011), (.023, .018, .011), (.025, .02, .012)],
               yaws=(50, -6, -42), rise=(35, 36, 38))
    b = aculeate("hornet", .027, {"thorax": "#5a2618", "head": "#c8762a", "black": "#5a2a18", "yellow": "#eec02a", "eye": "#3a1c12", "mand": "#b8722a",
                                  "waist": "#6a2c1a", "gaster": "#eec02a", "brown": "#7a3a1e", "sting": "#3a1a0c", "ant": "#6a3018", "leg": "#8a3c1e",
                                  "wing": "#c8a46a", "vein": "#7a4a24", "dark": "#2a1410"},
                 "A hornet -- the European hornet (Vespa crabro), a worker 25 mm long, the largest wasp in Europe: head and thorax chestnut "
                 "and black, the face and the broad crown behind the eyes yellow-orange; the gaster's first ring chestnut-brown, the second "
                 "brown edged yellow, the rest yellow with paired brown spots; a pinched waist; red-brown legs and antennae; amber wings folded "
                 "lengthwise along its sides. Variant: the queen (35 mm).",
                 coats=[{"name": "worker"}], variants={"queen": {"scale": 1.3}},
                 head=([.4, .23, 0], [.08, .115, .115]), eye=([.405, .25, .088], [.04, .1, .03]),
                 thorax=([.22, .24, 0], [.135, .12, .115]), waist=([.065, .2, 0], [.04, .04, .04]),
                 gaster=[[.05, .2, 0, .035, 1.0], [.0, .2, 0, .11, .95], [-.12, .19, 0, .155, .92], [-.28, .17, 0, .13, .9], [-.42, .14, 0, .06, .9], [-.5, .13, 0, .012, .9]],
                 legs=LEGS, ant=[[.47, .27, .035], [.51, .38, .07], [.61, .43, .13], [.7, .4, .19], [.75, .33, .22]],
                 fore=.62, fold=True, hair=.25)
    for s in b.shapes:
        if s["id"] in ("thorax", "head", "gaster", "waist"): s["wet"] = .45
    b.band("g1", .06, -.07, .19, .2, .2, "@thorax", kc=.008, bone="abdomen")
    b.band("g2", -.07, -.15, .19, .2, .2, "@brown", kc=.008, bone="abdomen")
    for i, x in enumerate((-.2, -.29, -.37)):
        p = b.on_sweep("gaster", x, 45)
        b.spot(f"hDot{i}", p, None, "@brown", rr=[.025, .025, .025], bone="abdomen", mirror=True)
    b.spot("vertex", [.37, .32, 0], None, "@thorax", rr=[.05, .04, .06], bone="head")
    b.spot("thMark", b.on_ell([.22, .24, 0], [.135, .12, .115], (0, 1, 0)), None, "@dark", rr=[.09, .06, .06])
    b.save()

if __name__ == "__main__":
    for n in (sys.argv[1:] or list(SPECIES)): SPECIES[n]()
