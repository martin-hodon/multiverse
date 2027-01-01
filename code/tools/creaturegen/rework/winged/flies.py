# flies.py (2026-11-21): the TRUE FLIES (Diptera) on insectlib.py + wlib.py -- housefly (fly), horsefly, fleshfly,
# mosquito, gnat. `python3 flies.py [names]` (none: all) writes assets/creatures/others/<name>.json whole (NOT indexed:
# NEW.txt). Body lengths (x forward, y up, z left; head front to abdomen tip 1 long; Bug(L) the metres).
#
# THE PLAN OF A FLY: ONE pair of wings (the hind pair shrunk to HALTERES: little knobbed stalks behind the wing roots
# that steady its flight, a pale flap -- the calypter -- over each); a head that is nearly all eye, short antennae in a
# groove of the face with a bristle (arista) off each, a sucking or sponging proboscis hanging under it; a big box of a
# thorax bristling with black setae; a short abdomen; six bristly legs with pads on the feet. At rest the wings lie
# back over the abdomen in a shallow V (the variant "flying": swung out and beating). The nematocerans -- mosquito,
# gnat -- are slender, long-legged and long-feelered instead, the wings laid flat and narrow over the abdomen.
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__file__))
from wlib import *

SPECIES = {}
def species(f): SPECIES[f.__name__.replace("_", "-")] = f; return f
TAIL = (" Written whole by code/tools/creaturegen/rework/winged/flies.py on insectlib.py + wlib.py (jointed legs on a walking gait; the "
        "wings at rest laid back over the abdomen, swung out and beating in the variant \"flying\").")

# a calyptrate fly's wing (y the span, x the chord: + the leading edge) and its veins: the costa, R1, R2+3, R4+5,
# M1 bending forward toward R4+5 near the tip, CuA, the anal vein; the cross-veins r-m and dm-cu
FLY_W = [[.04, .03], [.1, .25], [.13, .5], [.13, .75], [.09, .92], [.02, 1.0], [-.06, .99], [-.14, .9], [-.2, .72], [-.23, .5], [-.22, .3], [-.18, .16], [-.13, .08], [-.09, .05], [-.035, 0]]
FLY_V = [([[.05, .04], [.11, .3], [.13, .55], [.12, .78]], .02), ([[.02, .06], [.06, .2], [.09, .38]], .012),
         ([[.01, .1], [.06, .4], [.09, .62], [.08, .88]], .011), ([[-.01, .12], [.01, .4], [.03, .7], [.03, .97]], .011),
         ([[-.04, .14], [-.05, .4], [-.07, .62], [-.04, .82], [.0, .98]], .011), ([[-.07, .14], [-.12, .35], [-.15, .5]], .011),
         ([[-.1, .1], [-.16, .2]], .01), ([[.01, .4], [-.05, .42]], .009), ([[-.06, .5], [-.12, .44]], .009)]
# a mosquito's: long and narrow, scaled along the veins and the fringe
MOS_W = [[.03, .03], [.06, .3], [.07, .6], [.06, .85], [.03, .97], [-.01, 1.0], [-.05, .96], [-.08, .82], [-.1, .6], [-.1, .35], [-.08, .15], [-.05, .05], [-.03, 0]]
MOS_V = [([[.04, .04], [.06, .4], [.06, .8]], .016), ([[.0, .08], [.02, .5], [.02, .96]], .012), ([[-.03, .1], [-.04, .5], [-.03, .92]], .012),
         ([[-.06, .1], [-.08, .45], [-.08, .75]], .011)]

def dipteran(name, L, colors, about, coats=None, variants=None, params=None, *, y=.22, head, eye, thorax, abdomen, legs,
             wing=FLY_W, veins=FLY_V, ws=.85, wing_out=24, wing_col="@wing", vein="@vein", hair=.3, bristles=10, tris=(14000, 3200), chord=.8, vscale=1.5,
             proboscis="sponge", antenna="short", ant_pts=None, wing_y=None, wing_lean=3):
    b = WBug(name, L, colors, about + TAIL, coats=coats, variants={**(variants or {}), "flying": {"params": {"fly": True}}},
             params={"fly": False, **(params or {})}, legLen=.35, tris=tris)
    TH, HD, AB = thorax, head, abdomen
    b.trunk(body=[TH[0][0], TH[0][1]], head=[HD[0][0] - HD[1][0] * .5, HD[0][1]], abdomen=[TH[0][0] - TH[1][0] * .9, AB[0][1]], r=.08)
    b.head_at, b.head_r = HD[0], .17
    b.ell("thorax", *TH, "@thorax", k=.03, hair=hair, wet=.2)
    b.ell("scutellum", [TH[0][0] - TH[1][0] * .95, TH[0][1] + TH[1][1] * .45, 0], [.045, .03, .055], "@thorax", k=.02, hair=hair)
    b.ell("abdomen", *AB, "@abdomen", k=.03, bone="abdomen", hair=hair, wet=.3)
    b.ell("head", *HD, "@head", k=.02, bone="head", hair=hair * .5)
    b.eye(*eye)
    hx, hy, hr = HD[0][0], HD[0][1], HD[1]
    b.ocelli([[hx - hr[0] * .3, hy + hr[1] * .97, 0], [hx - hr[0] * .5, hy + hr[1] * .93, hr[2] * .12]], .012)
    if antenna == "short":   # (three short segments in a groove of the face, the arista off the last)
        a0 = [hx + hr[0] * .85, hy + hr[1] * .1, hr[2] * .15]
        a1 = add(a0, [.03, -.06, .01]); a2 = add(a1, [.01, -.05, .005])
        b.horn("antenna", [add(a0, [-.02, .02, 0]) + [.014], a0 + [.016], a1 + [.018], a2 + [.016], add(a2, [.0, -.01, 0]) + [0]], "@ant", bone="head", mirror=True, sides=6)
        b.horn("arista", [lerp(a1, a2, .5) + [.004], add(lerp(a1, a2, .5), [.05, .02, .03]) + [.0025], add(lerp(a1, a2, .5), [.1, .03, .06]) + [0]], "@ant", bone="head", mirror=True, sides=3)
    if proboscis == "sponge" and False: pass
    if proboscis == "sponge":   # (a housefly's: a stalk folded down under the head, the sponge pad at its end)
        p0 = [hx + hr[0] * .2, hy - hr[1] * .8, 0]
        p1 = add(p0, [.04, -.07, 0]); p2 = add(p1, [.01, -.04, 0])
        b.tube("proboscis", [p0 + [.03], p1 + [.026], p2 + [.022]], "@mouth", k=.01, bone="head")
        b.ell("labellum", add(p2, [.01, -.015, 0]), [.032, .018, .034], "@mouth", k=.01, bone="head")
    # halteres and calypters behind the wing roots
    hb = [TH[0][0] - TH[1][0] * .75, TH[0][1] + TH[1][1] * .05, TH[1][2] * .75]
    b.horn("haltere", [hb + [.01], add(hb, [-.03, -.01, .03]) + [.008], add(hb, [-.06, -.02, .055]) + [.006], add(hb, [-.07, -.022, .06]) + [0]], "@haltere", mirror=True, sides=5)
    b.ell("haltereKnob", add(hb, [-.065, -.02, .06]), [.018, .016, .016], "@haltere", k=.004, mirror=True)
    b.ell("calypter", [TH[0][0] - TH[1][0] * .6, TH[0][1] + TH[1][1] * .45, TH[1][2] * .62], [.045, .012, .04], "@calypter", k=.01, mirror=True)
    # the thorax's bristles (macrochaetae): stiff black setae pointing back
    for i in range(bristles):
        u = -.6 + 1.3 * (i // 2) / max(1, bristles // 2); a = 25 + 45 * (i % 2)
        p = b.on_ell(TH[0], TH[1], (u, math.cos(math.radians(a)), math.sin(math.radians(a))))
        b.hair(f"seta{i}", p, nrm([-.6, .8, .25]), .1, .007, "@seta")
    b.legs(legs, speed=2.4, swing=12, lift=12)
    wy = wing_y if wing_y is not None else TH[0][1] + TH[1][1] * .7
    o = [TH[0][0] - TH[1][0] * .1, wy, TH[1][2] * .55]
    b.wingbones("wing", o, deg=50, speed=10, spread=[0, 90 - wing_out, 0])
    span = rot_y([-1, 0, 0], wing_out)   # (+: the tip out to the left -- a V)
    span = rot_axis(span, [0, 0, 1], wing_lean)   # (+: the tip falls)
    fp = Plane(o, rot_y([0, -.05, 1], wing_out), span, ws)   # (the chord turned with the span: else the V is projected away)
    clear_wing(b, "wing", fp, wing, wing_col, "wingL", veins=veins, vein_col=vein, rim=.012, chord=chord, vscale=vscale)
    return b

def antenna(b, pts, kind="thread", r=.008, **kw): b.antenna(kind, pts, r, "@ant", **kw)

def fly_legs(sc=1.0, hy=.14, xs=(.26, .2, .13), hz=.05, r=1.0, spines=3, col=None):
    L = [(.15, .15, .15), (.16, .18, .16), (.19, .2, .18)]
    ex = {"spines": spines, "spine_len": .03}
    if col: ex["col"] = col
    return six(xs, hy, hz, [tuple(v * sc for v in l) for l in L], [(.022 * r, .017 * r, .011 * r)] * 3, yaws=(48, -4, -40), rise=(32, 34, 36),
               extra=(dict(ex), dict(ex), dict(ex)))

# ---------------------------------------------------------------------------------------------------------------------
# FLY (the housefly, Musca domestica, 7 mm): a grey thorax with FOUR black stripes down its back, bristly; the abdomen
# buff-yellow at the sides and chequered grey with a dark stripe down the middle; big red-brown eyes (a male's almost
# meeting on the crown); short antennae with a feathered arista; the sponge-tipped proboscis; black bristly legs; clear
# wings with the fourth vein bent sharply forward near the tip, held back in a V at rest.
@species
def fly():
    b = dipteran("fly", .007, {"thorax": "#7a7870", "stripe": "#1e1c1a", "abdomen": "#8a7a5a", "side": "#c8a860", "midline": "#2a2622",
                               "head": "#3a3632", "face": "#d8d0b0", "eye": "#8a2c1c", "ant": "#3a3632", "mouth": "#4a3e32", "haltere": "#c8b890",
                               "calypter": "#ece6d4", "seta": "#141210", "leg": "#1c1a18", "wing": "#a4a8aa", "vein": "#2a2420"},
                 "A fly -- the housefly (Musca domestica), 7 mm long: a grey thorax with four black stripes down its back and stiff black "
                 "bristles; the abdomen buff-yellow at the sides, chequered grey on top with a dark stripe down the middle; big red-brown "
                 "compound eyes nearly meeting on the crown, a silvery face, short antennae with a feathery bristle; a sponge-tipped proboscis "
                 "folded under the head; black bristly legs with sticky pads; clear wings, the fourth vein bent sharply forward near the tip, "
                 "held back over the abdomen in a V; behind each the knobbed haltere.",
                 coats=[{"name": "housefly"}, {"name": "lesser housefly", "abdomen": "#6a6458", "side": "#b8a060"}],
                 head=([.39, .25, 0], [.07, .13, .14]), eye=([.39, .27, .085], [.068, .115, .065]),
                 thorax=([.2, .26, 0], [.17, .135, .125]), abdomen=([-.17, .22, 0], [.28, .1, .15]),
                 legs=fly_legs(), wing_out=34, ws=.8)
    for i, z in enumerate((.022, .062)):
        b.line(f"stripe{i}", [[.34, .37, z * .8], [.2, .4, z], [.06, .37, z * .9]], .016, "@stripe", mirror=True)
    b.spot("face", [.45, .22, 0], None, "@face", rr=[.03, .08, .05], bone="head")
    b.spot("side", b.on_ell([-.17, .22, 0], [.28, .1, .15], (.3, .2, 1)), None, "@side", rr=[.14, .07, .06], bone="abdomen", mirror=True)
    b.line("midline", [[.08, .32, 0], [-.17, .325, 0], [-.4, .27, 0]], .025, "@midline", bone="abdomen")
    for i, x in enumerate((-.05, -.17, -.29)):
        b.band(f"ring{i}", x + .012, x - .012, .23, .11, .16, "@midline", kc=.008, bone="abdomen")
    b.save()

# HORSEFLY (the band-eyed horsefly, Tabanus bovinus, 22 mm): STOUT and broad; a wide head that is almost all EYE -- big
# green-bronze eyes crossed by shining purple bands; short stout antennae jutting forward; blade-like biting mouthparts
# hanging below; a brownish-grey, finely haired thorax; a broad flat abdomen, brown, a pale triangle on the midline of
# each ring and pale patches at the sides; clear, faintly smoky wings held out flat at rest in a delta.
@species
def horsefly():
    b = dipteran("horsefly", .022, {"thorax": "#6a5e4a", "stripe": "#4a4236", "abdomen": "#7a5a34", "pale": "#c8b088", "head": "#8a7a5a",
                                    "face": "#c8b890", "eye": "#3e6a32", "band": "#6a2a5a", "ant": "#6a3a1e", "mouth": "#3a2a1a", "haltere": "#a08a60",
                                    "calypter": "#d8ccb0", "seta": "#2a2218", "leg": "#9a6a3a", "wing": "#a8a49c", "vein": "#3a2c1e"},
                 "A horsefly -- the band-eyed horsefly (Tabanus bovinus), 22 mm long: stout and broad; a wide head that is almost all eye, "
                 "big green-bronze eyes crossed by shining purple bands; short stout antennae jutting forward; blade-like biting mouthparts "
                 "hanging below; a brownish-grey, finely haired thorax; a broad flat abdomen, brown, with a pale triangle on the midline of each "
                 "ring and pale patches at the sides; clear, faintly smoky wings held out flat in a delta at rest. Coat: the cleg (Haematopota, "
                 "grey, the wings mottled).",
                 coats=[{"name": "band-eyed horsefly"}, {"name": "cleg", "abdomen": "#5a5650", "thorax": "#5a5650", "wing": "#a8a49a", "leg": "#5a4a3a"}],
                 head=([.37, .25, 0], [.075, .14, .16]), eye=([.385, .27, .085], [.07, .125, .085]),
                 thorax=([.19, .25, 0], [.16, .13, .13]), abdomen=([-.17, .21, 0], [.3, .085, .19]),
                 legs=fly_legs(sc=.95, spines=0), wing_out=45, ws=.78, bristles=0, hair=.6, proboscis="blade", antenna="none")
    hx = .37
    for i, yy in enumerate((.2, .26, .32)):   # the eyes' shining bands
        b.line(f"eyeBand{i}", [[hx + .07, yy - .01, .03], [hx + .02, yy + .005, .12], [hx - .05, yy, .15]], .012, "@band", bone="head", mirror=True)
    b.horn("antenna", [[.43, .26, .015, .016], [.47, .26, .02, .018], [.5, .255, .025, .016], [.55, .24, .03, .012], [.58, .23, .032, 0]], "@ant", bone="head", mirror=True, sides=6)
    b.horn("mouth", [[.42, .17, .01, .03], [.44, .12, .012, .025], [.45, .07, .01, .018], [.455, .05, .006, 0]], "@mouth", bone="head", mirror=True, sides=6, aspect=.5)
    b.ell("palp", [.45, .13, .03], [.02, .045, .015], "@face", bone="head", mirror=True, k=.008)
    for i, x in enumerate((-.03, -.13, -.23, -.33)):
        p = b.on_ell([-.17, .21, 0], [.3, .085, .19], (x + .17, 1, 0))
        b.spot(f"tri{i}", p, None, "@pale", rr=[.035, .03, .025], bone="abdomen")
        b.spot(f"sideP{i}", b.on_ell([-.17, .21, 0], [.3, .085, .19], (x + .17, .5, .9)), None, "@pale", rr=[.03, .04, .04], bone="abdomen", mirror=True)
    for i, z in enumerate((.025, .07)):
        b.line(f"stripe{i}", [[.32, .36, z * .8], [.19, .38, z], [.06, .35, z * .9]], .012, "@stripe", mirror=True)
    b.save()

# FLESHFLY (the flesh fly, Sarcophaga carnaria, 14 mm): a big grey fly, the thorax with THREE black stripes, the abdomen
# CHEQUERED grey and black like a board (the squares shifting with the light), its tip red; red eyes set wide apart;
# long bristles all over; black legs with big pads on the feet; clear wings held back in a V.
@species
def fleshfly():
    b = dipteran("fleshfly", .014, {"thorax": "#8a8884", "stripe": "#161616", "abdomen": "#9a9890", "chequer": "#1e1e1e", "tip": "#9a2a1c", "head": "#3a3632",
                                    "face": "#d8d4c4", "eye": "#a02a1e", "ant": "#2a2622", "mouth": "#2a2622", "haltere": "#5a5040",
                                    "calypter": "#f0ece0", "seta": "#101010", "leg": "#161616", "wing": "#a4a8aa", "vein": "#262220"},
                 "A fleshfly -- the flesh fly (Sarcophaga carnaria), 14 mm long: a big grey fly, the thorax with three black stripes, the "
                 "abdomen chequered grey and black like a board (the squares shifting with the light), its tip red; red eyes set wide apart "
                 "with a silvery face between; long black bristles all over; black legs with big pads on the feet; clear wings held back in a V.",
                 coats=[{"name": "flesh fly"}],
                 head=([.39, .25, 0], [.07, .13, .14]), eye=([.385, .27, .09], [.06, .11, .055]),
                 thorax=([.2, .26, 0], [.17, .135, .125]), abdomen=([-.18, .22, 0], [.3, .11, .15]),
                 legs=fly_legs(sc=1.05, spines=4), bristles=14, ws=.76, wing_out=36)
    for i, z in enumerate((0, .055)):
        b.line(f"stripe{i}", [[.34, .37, z * .8], [.2, .4, z], [.06, .37, z * .9]], .02, "@stripe", mirror=bool(z))
    b.spot("face", [.45, .24, 0], None, "@face", rr=[.03, .1, .05], bone="head")
    for i, x in enumerate((-.02, -.13, -.24, -.34)):   # the chequer: black squares on each ring, alternating sides
        for j, a in enumerate((20, 70)):
            if (i + j) % 2: continue
            p = b.on_ell([-.18, .22, 0], [.3, .11, .15], (x + .18 - .03, math.cos(math.radians(a)), math.sin(math.radians(a))))
            b.spot(f"chq{i}_{j}", p, None, "@chequer", rr=[.045, .045, .045], kc=.006, bone="abdomen", mirror=True)
        b.band(f"ring{i}", x + .008, x - .008, .23, .12, .16, "@chequer", kc=.006, bone="abdomen")
    b.spot("redTip", [-.47, .21, 0], None, "@tip", rr=[.04, .06, .06], bone="abdomen")
    b.save()

def nemato(name, L, colors, about, coats, variants, params, *, TH, HD, eye, AB, legs, ant, ant_kind, ant_kw, ws, wing, veins,
           proboscis=None, palps=None, wing_out=6, wing_col="@wing", vein="@vein", hair=.4, tris=(12000, 2800), chord=1.0, vscale=1.0):
    """a slender nematoceran (mosquito, gnat): a small round head, a humped thorax, a long thin abdomen, very long legs"""
    b = WBug(name, L, colors, about + TAIL, coats=coats, variants={**(variants or {}), "flying": {"params": {"fly": True}}},
             params={"fly": False, **(params or {})}, legLen=.5, tris=tris)
    b.trunk(body=[TH[0][0], TH[0][1]], head=[HD[0][0] - HD[1][0] * .5, HD[0][1]], abdomen=[TH[0][0] - TH[1][0] * .9, AB[0][1]], r=.06)
    b.head_at, b.head_r = HD[0], .14
    b.ell("thorax", *TH, "@thorax", k=.025, hair=hair, wet=.2)
    b.ell("scutellum", [TH[0][0] - TH[1][0] * .95, TH[0][1] + TH[1][1] * .2, 0], [.03, .025, .04], "@thorax", k=.015)
    b.sweep("abdomen", AB, "@abdomen", bones=["abdomen"], k=.015, hair=hair, wet=.25)
    b.ell("head", *HD, "@head", k=.015, bone="head")
    b.eye(*eye)
    b.antenna(ant_kind, ant, .01, "@ant", **ant_kw)
    if proboscis: b.horn("proboscis", proboscis, "@mouth", bone="head", mirror=False, sides=6)
    if palps:
        for pp in palps:
            q = b.horn(pp[0], pp[1], "@mouth", bone="head", mirror=True, sides=5)
            if len(pp) > 2: q["when"] = pp[2]
    hb = [TH[0][0] - TH[1][0] * .7, TH[0][1], TH[1][2] * .7]
    b.horn("haltere", [hb + [.008], add(hb, [-.05, -.01, .03]) + [.006], add(hb, [-.09, -.02, .05]) + [0]], "@haltere", mirror=True, sides=5)
    b.ell("haltereKnob", add(hb, [-.085, -.02, .048]), [.016, .014, .014], "@haltere", k=.004, mirror=True)
    b.legs(legs, speed=1.6, swing=10, lift=10)
    o = [TH[0][0] - TH[1][0] * .2, TH[0][1] + TH[1][1] * .55, TH[1][2] * .5]
    b.wingbones("wing", o, deg=45, speed=12, spread=[0, 80, 0])
    span = rot_axis(rot_y([-1, 0, 0], wing_out), [0, 0, 1], -6)
    fp = Plane(o, rot_y([0, -.12, 1], wing_out), span, ws)
    clear_wing(b, "wing", fp, wing, wing_col, "wingL", veins=veins, vein_col=vein, rim=.02, chord=chord, vscale=vscale)
    return b

def long_legs(xs, hy, hz, lens, r=(.012, .009, .006), raise_hind=True, col=None):
    sp = six(xs, hy, hz, lens, [r] * 3, yaws=(55, -2, -50), rise=(55, 58, 55), yaw2=(15, 0, -10), yaw3=(15, 0, -15),
             extra=tuple({"col": col} if col else {} for _ in range(3)))
    if raise_hind:   # (a mosquito holds its hind legs up and back, off the ground)
        h = sp[2]; K = h["knee"]
        A = add(K, nrm([-.9, .38, .3]), lens[2][1]); F = add(A, nrm([-.85, .3, .12]), lens[2][2])
        h.update(ankle=A, foot=F)
    return sp

# MOSQUITO (the common house mosquito, Culex pipiens, a female 6 mm): slender and long-legged; a small round head with
# dark wrap-round eyes, the long PROBOSCIS held forward and down (the female's, for blood) with short palps beside it;
# antennae with short whorls of hair (a male's -- the variant -- great bushy plumes, and long palps); a humped, scaly
# brown thorax; a long thin abdomen, brown ringed pale at the front of each segment; very long thin legs, the hind pair
# held up behind; narrow scaled wings laid flat one over the other along the abdomen. Coat: the tiger mosquito.
@species
def mosquito():
    LEGS = long_legs((.25, .19, .14), .17, .03, [(.3, .34, .45), (.34, .38, .5), (.36, .42, .55)])
    b = nemato("mosquito", .006, {"thorax": "#7a5a3a", "head": "#3a2e24", "eye": "#141210", "abdomen": "#6a5038", "ring": "#c8b898", "ant": "#4a3a2a",
                                  "mouth": "#3a2e24", "haltere": "#a89070", "leg": "#5a4632", "wing": "#c8c2b4", "vein": "#5a4a38"},
               "A mosquito -- the common house mosquito (Culex pipiens), a female 6 mm long: slender and long-legged; a small round head with "
               "dark wrap-round eyes, the long proboscis held forward and down with short palps beside it; antennae with short whorls of hair; a "
               "humped, scaly brown thorax; a long thin abdomen, brown ringed pale at the front of each segment; very long thin legs, the hind "
               "pair held up behind; narrow scaled wings laid flat over the abdomen. Variant: the male (great bushy plumed antennae, long "
               "palps, no bite). Coat: the tiger mosquito (Aedes albopictus: black, banded white, a white line down the thorax).",
               coats=[{"name": "house mosquito"}, {"name": "tiger mosquito", "thorax": "#141414", "head": "#141414", "abdomen": "#161616", "ring": "#f0f0ea", "leg": "#161616"}],
               variants={"male": {"params": {"male": True, "female": False}}}, params={"male": False, "female": True},
               TH=([.24, .23, 0], [.12, .1, .075]), HD=([.38, .22, 0], [.05, .055, .055]), eye=([.385, .225, .03], [.045, .05, .035]),
               AB=[[.13, .21, 0, .04, .9], [.0, .2, 0, .055, .85], [-.25, .19, 0, .05, .85], [-.45, .18, 0, .035, .85], [-.52, .18, 0, .015, .85]],
               legs=LEGS, ant=[[.42, .25, .015], [.5, .3, .04], [.6, .34, .07], [.68, .35, .09]], ant_kind="plume",
               ant_kw=dict(n=13, hairs={"len": .025, "whorl": 4, "every": 2}, wave=6),
               proboscis=[[.42, .2, 0, .012], [.55, .14, 0, .01], [.7, .06, 0, .008], [.76, .03, 0, 0]],
               palps=[("palp", [[.42, .2, .012, .009], [.47, .175, .015, .007], [.5, .16, .016, 0]], "female"),
                      ("palpM", [[.42, .2, .012, .009], [.55, .14, .02, .008], [.7, .07, .025, .006], [.75, .06, .03, 0]], "male")],
               ws=.62, wing=MOS_W, veins=MOS_V)
    for i, x in enumerate((.05, -.06, -.17, -.28, -.38, -.46)):
        b.band(f"ring{i}", x + .012, x - .012, .19, .07, .07, "@ring", kc=.004, bone="abdomen")
    # (the male's plumes: long hair whorls along the antenna)
    b.antenna("plume", [[.42, .25, .015], [.5, .3, .04], [.6, .34, .07], [.68, .35, .09]], .01, "@ant", n=13, ids="antM", bone="antL",
              hairs={"len": .1, "whorl": 6, "every": 1, "color": "@ring"}, wave=6)
    for s in b.shapes:
        if s["id"].startswith("antMHair"): s["when"] = "male"
    b.save()

# GNAT (a fungus gnat, Sciaridae, 4 mm): a tiny, delicate black fly of damp soil and houseplants -- a small head with
# big black eyes meeting over the antennae, long beaded antennae, a humped black thorax, a slender dark abdomen, long
# thin pale-kneed legs, smoky grey wings laid flat over its back, the halteres pale.
@species
def gnat():
    LEGS = long_legs((.25, .19, .14), .14, .03, [(.22, .26, .3), (.24, .3, .34), (.28, .34, .38)], raise_hind=False)
    b = nemato("gnat", .004, {"thorax": "#1c1a1a", "head": "#1a1818", "eye": "#0e0c0c", "abdomen": "#2a2624", "ant": "#2a2624", "mouth": "#3a3430",
                              "haltere": "#c8c0a8", "leg": "#6a6258", "wing": "#8e9092", "vein": "#1e1c1a"},
               "A gnat -- a fungus gnat (Sciaridae), 4 mm long: a tiny, delicate black fly of damp soil and houseplants; a small head with "
               "big black eyes meeting over the antennae, long beaded antennae, a humped black thorax, a slender dark abdomen, long thin "
               "legs, smoky grey wings laid flat over its back, pale halteres.",
               coats=[{"name": "fungus gnat"}], variants=None, params=None,
               TH=([.24, .24, 0], [.13, .12, .085]), HD=([.38, .22, 0], [.05, .06, .06]), eye=([.385, .235, .03], [.045, .055, .04]),
               AB=[[.13, .21, 0, .045, .9], [.0, .2, 0, .065, .85], [-.25, .18, 0, .055, .85], [-.45, .16, 0, .03, .85], [-.5, .16, 0, .012, .85]],
               legs=LEGS, ant=[[.42, .26, .015], [.5, .33, .05], [.6, .38, .1], [.7, .37, .14]], ant_kind="beads", ant_kw=dict(n=16, wave=10),
               palps=[("palp", [[.42, .19, .012, .009], [.45, .16, .016, .007], [.47, .14, .016, 0]])],
               ws=.62, wing=[[.04, .03], [.1, .3], [.13, .6], [.11, .85], [.05, .98], [-.03, 1.0], [-.1, .9], [-.15, .7], [-.16, .45], [-.13, .22], [-.08, .08], [-.035, 0]],
               veins=[([[.05, .04], [.1, .3], [.12, .55]], .018), ([[.0, .08], [.04, .4], [.07, .7], [.05, .95]], .011),
                      ([[-.03, .2], [-.06, .5], [-.07, .8]], .01), ([[-.03, .2], [-.1, .45], [-.13, .65]], .01)], wing_out=24, chord=.85, vscale=1.5)
    b.save()

if __name__ == "__main__":
    for n in (sys.argv[1:] or list(SPECIES)): SPECIES[n]()
