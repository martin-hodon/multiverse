# waterbirds.py [names...] -- eight waterbirds and waders new on 2026-12-19, each modelled for itself on nb.py's body
#   plan (code/tools/creaturegen/birds; units: the bird's length, bill tip to tail tip) through wblib.py (a copy of
#   rework/bigbirds/bblib.py: the bill made the engine's two-mandible horns drawn from the species' own numbers), with
#   per-species post passes: the jacana's long toes and claws as horns, the grebe's lobed toes as flat horns trailing
#   behind, the divers afloat (flags.swim as the duck's and the swan's), the frigatebird's red pouch blown up as a coat.
#   Writes assets/creatures/birds/<name>.json whole: re-running reproduces it.
#     python3 code/tools/creaturegen/rework/waterbirds/waterbirds.py [names]      (none: all of them)
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wblib import *
from wblib import _rot

SP = {}; POST = {}
def sp(f): SP[f.__name__.replace("_", "-")] = f; return f

def swim_post(depthK, legs=True):
    """afloat as the duck and the swan: flags.swim (the waterline's height in the rest frame: the trunk's centre less
       depthK of its half-height), no shore walking; legs=False: the legs gone (under the water, as the duck's)"""
    def fn(d):
        tr = shape(d, "trunk"); d["flags"].pop("shore", None)
        d["flags"]["swim"] = {"depth": round(tr["c"][1] - depthK * tr["r"][1], 3)}
        if not legs: drop(d, ("tibia", "tibiaLo", "ankle", "tarsus", "toeM", "toeO", "toeI", "hallux", "web"))
    return fn

# =====================================================================================================================
@sp
def jacana():
    # the African jacana, the "lily-trotter": a rail-like wader walking on floating leaves -- deep chestnut body and wings,
    # the black hindneck and crown, the white face and throat, the foreneck washing to gold on the breast; the slim
    # pale-blue bill and the big pale-blue FRONTAL SHIELD up the forehead; long grey legs and the EXTRAORDINARY TOES: four
    # thin toes each longer than the tarsus, with long straight claws, the hind claw longest of all (to spread its weight)
    c = pal("#7a3016", "#5e2412", head="#f4f2ec", wing="#7e3418", tail="#6a2812", bill="#9cb8d0", leg="#707a7c",
            crown="#121010", neck="#121010", cheek="#f4f2ec", throat="#f4f2ec", rump="#6e2a14", vent="#5a2210",
            prim="#141210", primTip="#141210", sec="#141210", secTip="#1a1612", shield="#86b0dc", wht="#f4f2ec", gold="#e4b448",
            claw="#3a3632", eye="#2a1a0e")
    coats = [{"name": "African jacana"},
             {"name": "African jacana, young", "back": "#7a5a3a", "rump": "#7a5a3a", "wing": "#7a5a3a", "cov": "#7a5a3a", "covTip": "#8a6a48", "wpad": "#6e5034",
              "under": "#f0ece2", "vent": "#ece6da", "thigh": "#ece6da", "crown": "#3a2818", "neck": "#4a3420", "gold": "#f0ece2", "tail": "#6a4c30", "tailTip": "#6a4c30",
              "shield": "#9aa49c", "bill": "#9aa49c", "billLo": "#9aa49c"}]
    make("jacana", "an African jacana, the lily-trotter, stepping over the floating leaves: a rail-like wader with a deep chestnut body and wings, the black crown and hindneck, the white face and throat, the foreneck washing to gold over the breast; the slim pale-blue bill running up into a big pale-blue frontal shield on the forehead; long grey legs and the extraordinary feet -- four thin toes each longer than the leg's bare tarsus, every one ending in a long straight claw, the hind claw the longest of all, spreading its weight over the lily pads. Coats: adult, young (brown above, white below, no gold). (rework/waterbirds/waterbirds.py)",
         .28, c, coats=coats, eye=.013, sink=.74, socket=1.08,
         bill=dict(len=.088, r=.0145, droop=6, depth=1.25, prof=1.1, wK=.6, upK=.75, loK=.5, lowTip=.94),
         **M_(MED, dict(mesh=[4600, 1100], focus={"head": 3}, tilt=10, trunk=[.18, .092, .08], breast=[.115, .085, .075], bc=[.09, -.01], rumpR=[.06, .05, .05],
         neck=[[.13, .06, .046], [.165, .14, .032], [.185, .2, .029]], head=[.21, .235], hr=[.043, .037, .034],
         tail=dict(len=.07, w=.04, n=5, ang=0, spread=.3),
         fold=dict(S=[.1, .05, .085], T=[-.24, .02, .05], H=.09, w=.045, pad=PAD(col="@wpad", tipCol="@prim", len=.6, out=.02, th=.024)),
         tars=.2, tib=.12, tibBare=.55, legr=.0075, toes=.3, legz=.07, tibia="@leg", tuck="trail",
         spread=dict(span=1.85, armF=.42, asp=2.2, tipC=.6, hsweep=.1), wing=dict(armK=.95, th=(18, 66), rounded=True, n=NOTRACT),
         walk=dict(deg=28, speed=.9, flex=30), flight=dict(speed=1.1),
         flags={"print": "bird", "shy": 6, "peck": 1.0, "shore": True},
         marks=[("h", "shield", [.034, .026, 0], [.012, .027, .013], "@shield", {"k": .004, "kc": .001, "rot": -62}),
                ("h", "shieldB", [.04, .01, 0], [.01, .012, .012], "@shield", {"k": .003, "kc": .001}),
                P("h", "cap", [-.004, .03, 0], [.052, .025, .048], "@crown", k=.003, kc=.002),
                P("h", "shieldP", [.036, .026, 0], [.012, .026, .016], "@shield", rot=-62, k=.002, kc=.001),
                P("h", "capN", [-.03, .0, 0], [.02, .03, .036], "@crown", k=.003, kc=.002),
                P("h", "eyeLine", [-.014, .006, .026], [.02, .007, .014], "@crown", mirror=True, rot=-24, k=.003, kc=.002),
                P("m", "foreW", [.2, .19, 0], [.022, .05, .024], "@wht", bone="neck2", k=.003, kc=.003),
                P("m", "foreG", [.185, .11, 0], [.024, .04, .03], "@gold", bone="neck", k=.004, kc=.004),
                P("b", "breastG", [.16, .03, 0], [.035, .04, .05], "@gold", k=.006, kc=.006)])))

def jacana_post(d):
    u = .28
    # (the toes: middle one straight on and a little out, the outer splayed, the inner in toward the other foot, the
    #  hind toe straight back with its long straight claw; each ~8 cm, the claws ~1.3 cm, the hind claw ~4 cm)
    horn_toes(d, [("toeM", 8, .27 * u, .05 * u, .0017, .0011),
                  ("toeO", 48, .24 * u, .045 * u, .0016, .001),
                  ("toeI", -30, .24 * u, .045 * u, .0016, .001),
                  ("hallux", 186, .13 * u, .14 * u, .0016, .0011)], col="@leg", claw="@claw", aspect=.85)
POST["jacana"] = jacana_post

# =====================================================================================================================
@sp
def avocet():
    # the pied avocet: a slender, elegant white wader -- the BLACK CAP from the forehead over the crown and down the
    # hindneck, black bands on the back and folded wing and black wing tips on pure white; the long, fine, black bill
    # CURVED UP towards its tip (swept side to side through the shallows); long blue-grey legs, the toes part-webbed
    c = pal("#f6f6f4", "#f8f8f6", head="#f6f6f4", wing="#f4f4f2", tail="#f2f2f0", bill="#121212", leg="#7fa4bc",
            crown="#121212", cap="#121212", neck="#f6f6f4", cheek="#f6f6f4", throat="#f8f8f6", blk="#121212",
            prim="#121212", primTip="#121212", tailTip="#d8dad8", eye="#7a2a1a", web="#7fa4bc")
    make("avocet", "a pied avocet wading the shallows: a slender, elegant white wader, the black cap from the forehead over the crown and down the hindneck, black bands along the back and across the folded wing and the black wing tips on pure white; the long, fine black bill curving up towards its tip, swept side to side through the water; long blue-grey legs and part-webbed toes. (rework/waterbirds/waterbirds.py)",
         .44, c, eye=.014, sink=.72, socket=1.08,
         bill=dict(len=.19, r=.0095, droop=0, curve=-11, depth=1.0, prof=1.0, wK=.8, upK=.7, loK=.5, tipW=.06, lowTip=.97),
         **M_(MED, dict(mesh=[6400, 1300], focus={"head": 3}, tilt=2, trunk=[.17, .076, .07], breast=[.1, .072, .066], bc=[.06, -.01], rumpR=[.055, .045, .045],
         neck=[[.12, .045, .045], [.17, .11, .034], [.19, .16, .03]], head=[.212, .18], hr=[.042, .038, .034],
         tail=dict(len=.09, w=.035, n=5, ang=-4, spread=.22),
         fold=dict(S=[.08, .04, .075], T=[-.3, .02, .04], H=.08, w=.04,
                   pad=PAD(col="@wpad", tipCol="@prim", tip=True, len=.52, dx=-.04, out=.018, th=.022,
                           patches=[dict(x=.32, y=.16, rx=.45, ry=.22, col="@blk", rot=-2, paint=True), dict(x=.42, y=.6, rx=.2, ry=.3, col="@blk", rot=-8, paint=True),
                                    dict(x=.88, y=.5, rx=.2, ry=.6, col="@prim", paint=True)])),
         tars=.2, tib=.1, tibBare=.6, legr=.0055, toes=.07, web="@web", tibia="@leg", legz=.04, tuck="trail",
         spread=dict(span=1.75, armF=.42, asp=3.0, tipC=.3, hsweep=.35, pinch=.7, strips=[{"x": .62, "w": .14, "col": "@blk"}]), wing=dict(armK=1.0, th=(22, 76), pointed=True, n=NOTRACT),
         walk=dict(deg=26, speed=1.0, flex=24), flight=dict(speed=1.4),
         flags={"print": "bird", "shy": 7, "peck": .9, "shore": True},
         coats=[{"name": "pied avocet"},
                {"name": "pied avocet, young", "cap": "#4a3c30", "crown": "#4a3c30", "blk": "#4a3c30", "prim": "#3a2e24", "primTip": "#3a2e24"}],
         marks=[P("h", "cap", [-.004, .02, 0], [.05, .028, .042], "@cap", k=.003, kc=.002),
                P("h", "capF", [.03, .014, 0], [.018, .012, .03], "@cap", k=.003, kc=.002),
                P("h", "capE", [-.004, .002, .03], [.03, .012, .016], "@cap", mirror=True, k=.003, kc=.002),
                P("m", "nape", [.158, .135, 0], [.018, .06, .034], "@cap", bone="neck2", k=.003, kc=.002),
                P("b", "scap", [-.01, .062, .045], [.13, .022, .026], "@blk", mirror=True, k=.004, kc=.004)])))

# =====================================================================================================================
@sp
def oystercatcher():
    # the Eurasian oystercatcher: a stocky, loud pied wader of the shore -- black head, breast and back, white below;
    # the long, straight, blade-like ORANGE-RED BILL (it stabs and hammers open mussels), the red eye in its orange-red
    # eye-ring; sturdy PINK LEGS; in flight a broad white wing bar and white rump. In winter a white collar on the throat
    c = pal("#121214", "#121214", head="#121214", wing="#141416", tail="#121214", bill="#e44a1a", leg="#e89c9a",
            crown="#121214", neck="#121214", cheek="#121214", throat="#121214", rump="#121214", blk="#121214", wht="#f6f6f4",
            vent="#f6f6f4", thigh="#f6f6f4", prim="#121214", primTip="#0e0e10", eye="#c81e1a", ring="#c8341c", billTip="#e8a040")
    make("oystercatcher", "a Eurasian oystercatcher on the mussel beds: a stocky, noisy pied wader -- black head, breast and back, white below; the long, straight, blade-like orange-red bill that stabs and hammers mussels open, paler at the tip; the red eye in its orange-red ring; sturdy pink legs; in flight a broad white wing bar. Coats: summer, winter (the white collar across the throat). (rework/waterbirds/waterbirds.py)",
         .42, c, eye=.014, sink=.74, socket=1.06, lid="@ring",
         bill=dict(len=.2, r=.016, droop=2, depth=1.05, prof=.7, wK=.5, upK=.78, loK=.55, tipW=.28, lowTip=.97, tip="@billTip", tipAt=.86),
         **M_(MED, dict(mesh=[4600, 1100], focus={"head": 3}, tilt=8, trunk=[.2, .11, .1], breast=[.13, .1, .095], bc=[.09, -.015], rumpR=[.07, .06, .065],
         neck=[[.13, .06, .06], [.18, .12, .05]], head=[.215, .155], hr=[.052, .047, .044],
         tail=dict(len=.13, w=.045, n=5, ang=-4, spread=.24),
         fold=dict(S=[.1, .05, .1], T=[-.3, .02, .055], H=.1, w=.05, pad=PAD(col="@wpad", tipCol="@prim", tip=True, len=.54, dx=-.03, out=.022, th=.026)),
         tars=.12, tib=.035, legr=.012, toes=.085, tibia="@leg", tuck="back",
         spread=dict(span=2.0, armF=.42, asp=3.0, tipC=.3, hsweep=.4, pinch=.7, strips=[{"x": .45, "w": .12, "col": "@wht"}]), wing=dict(armK=1.05, th=(24, 78), pointed=True, n=NOTRACT),
         walk=dict(deg=24, speed=1.2, flex=20), flight=dict(speed=1.5),
         flags={"print": "bird", "shy": 6, "peck": 1.0, "shore": True},
         params={"collar": False},
         coats=[{"name": "oystercatcher"}, {"name": "oystercatcher, winter", "params": {"collar": True}, "billTip": "#5a3a2a"}],
         marks=[P("b", "bellyW", [-.03, -.095, 0], [.22, .07, .14], "@wht", k=.006, kc=.004),
                P("h", "collar", [.022, -.05, 0], [.022, .014, .05], "@wht", when="collar", k=.003, kc=.003)])))

# =====================================================================================================================
@sp
def great_crested_grebe():
    # the great crested grebe in its breeding dress: a long, low diving bird riding low on the water, the slender neck
    # held straight up, white in front; the white face framed by the CHESTNUT-AND-BLACK TIPPETS fanned out round the
    # cheeks and the two BLACK EAR TUFTS on the crown; the dagger of a pink bill, the red eye; grey-brown back, rufous
    # flanks, a stub of a "powder-puff" rear with no real tail; the legs set far back, the toes broad flat LOBES
    c = pal("#5c4c3c", "#9a6a44", head="#f6f4f0", wing="#5c4c3c", tail="#5c4c3c", bill="#c8686a", leg="#3e4a3e", wht="#f6f4f0",
            crown="#141210", neck="#f4f0e8", cheek="#f6f4f0", throat="#f6f4f0", rump="#5c4c3c", vent="#f0ece6",
            flank="#a8683a", hind="#3e3226", tippet="#b8501e", tipBlk="#1a1210", tuft="#141210", lore="#141210",
            prim="#4a3e30", primTip="#3a3026", eye="#d01e1a", billTip="#e8c8c0", lobe="#56624c")
    hc, hr = [.226, .27], [.048, .04, .037]
    # (the tippets: a fan of broad feathers each side, rooted on the cheek behind and below the eye, spread out, back and down)
    fan = []
    for i in range(7):
        a = math.radians(-70 + i * 22)   # (round the back of the cheek: from up-back to down-forward)
        fan.append(([hc[0] - .008 - .006 * math.cos(a), hc[1] - .016 + .012 * math.sin(a), .026],
                    [-.5 + .15 * math.cos(a) - .25, -.35 + .9 * math.sin(a) * .75, .6], .058 + .016 * math.sin(math.pi * i / 6)))
    tippets = plumes("tippet", [f[0] for f in fan], [f[1] for f in fan], [f[2] for f in fan], .024, "@tippet", "@tipBlk",
                     n=7, bone="head", curve=.06, camber=.06, seed=61, mirror=True)
    rim = plumes("tippetRim", [[f[0][0] + .002, f[0][1], f[0][2] - .002] for f in fan], [f[1] for f in fan], [f[2] * 1.16 for f in fan], .026, "@tipBlk", "@tipBlk",
                 n=7, bone="head", curve=.06, camber=.06, seed=61, mirror=True)   # (the black border: a fan a size larger behind the chestnut one)
    tufts = plumes("earTuft", [[hc[0] - .012, hc[1] + .03, .012], [hc[0] - .02, hc[1] + .028, .014], [hc[0] - .004, hc[1] + .033, .01]],
                   [[-.75, 1, .3], [-.9, .8, .35], [-.6, 1, .25]], [.05, .042, .036], .013, "@tuft", "@tuft",
                   n=3, bone="head", curve=-.05, camber=.03, seed=63, mirror=True)
    make("great-crested-grebe", "a great crested grebe in breeding dress, riding low on the water: a long, low diving bird with the slender neck held straight up, white in front and dark behind; the white face framed by the chestnut tippets edged black, fanned out round the cheeks, and the two black ear tufts on the crown; the long pink dagger of a bill, the black line to the red eye; a grey-brown back, rufous flanks and a stub of a powder-puff rear with no real tail; the legs set far back at the stern, the toes broad flat lobes trailing behind. Coats: breeding, winter (no tippets or tufts, the face plain white). (rework/waterbirds/waterbirds.py)",
         .48, c, eye=.015, sink=.72, socket=1.08,
         bill=dict(len=.11, r=.0125, droop=4, depth=1.2, prof=1.1, wK=.62, upK=.72, loK=.5, lowTip=.95, tip="@billTip", tipAt=.85),
         **M_(MED, dict(mesh=[4800, 1200], focus={"head": 3}, tilt=-2, trunk=[.2, .085, .1], breast=[.13, .09, .09], bc=[.1, .0], rumpR=[.08, .07, .08],
         neck=[[.13, .045, .055], [.17, .14, .036], [.2, .23, .031]], head=hc, hr=hr,
         tail=dict(len=.035, w=.03, n=3, ang=10, spread=.4),
         fold=dict(S=[.06, .05, .095], T=[-.2, .04, .06], H=.07, w=.045, pad=PAD(col="@wpad", tipCol="@back", tip=False, len=.5, h=.45, dx=-.02, dy=.2, out=.012, th=.02)),
         tars=.045, tib=.0, legr=.009, toes=.1, legx=-.16, legz=.06, tibia="@leg", tuck="back",
         spread=dict(span=1.7, armF=.42, asp=3.4, tipC=.3, hsweep=.3, strips=[{"x": .25, "w": .2, "col": "@wht"}]), wing=dict(armK=1.0, th=(20, 74), pointed=True, n=NOTRACT),
         walk=dict(deg=20, speed=1.0, flex=18), flight=dict(speed=1.4, flyTurn={"neck": -70, "head": 65}),   # (aloft the neck stretched forward, a little low, 2026-12-19: it flew upright as it swims)
         flags={"print": "bird", "shy": 6, "peck": .6},
         params={"breeding": True},
         coats=[{"name": "great crested grebe"},
                {"name": "great crested grebe, winter", "params": {"breeding": False}, "under": "#b8aa98", "thigh": "#b8aa98", "crown": "#2a2420", "hind": "#4a3e32", "lore": "#f6f4f0"}],
         marks=[P("m", "hindneck", [.128, .17, 0], [.032, .13, .034], "@hind", bone="neck2", k=.004, kc=.004, rot=-16),
                P("m", "hindneckB", [.108, .07, 0], [.03, .06, .045], "@hind", bone="neck", k=.006, kc=.006),
                P("h", "lore", [.032, .006, .02], [.024, .006, .014], "@lore", mirror=True, rot=-14, k=.002, kc=.002),
                P("h", "capB", [.0, .034, 0], [.058, .026, .046], "@crown", k=.003, kc=.002),
                P("b", "breastW", [.17, -.01, 0], [.085, .09, .1], "@wht", k=.01, kc=.01),
                P("b", "bellyW", [.02, -.1, 0], [.16, .04, .07], "@wht", k=.01, kc=.01)],
         extra=chainx(gate(rim, "breeding"), gate(tippets, "breeding"), gate(tufts, "breeding")))))

def grebe_post(d):
    u = .48
    # (the toes: broad flat lobes, trailing back and out from the foot at the stern -- a swimmer's stroke)
    horn_toes(d, [("toeM", 160, .1 * u, 0, .0032, .002, .32), ("toeO", 135, .09 * u, 0, .003, .0018, .32),
                  ("toeI", 185, .085 * u, 0, .003, .0018, .32), ("hallux", 110, .025 * u, 0, .0018, .001, .5)], col="@lobe", aspect=.32)
    swim_post(.25)(d)
POST["great-crested-grebe"] = grebe_post

# =====================================================================================================================
@sp
def loon():
    # the common loon (great northern diver) in summer: a big, long, low diver riding deep in the water -- the black head
    # glossed green, the heavy black DAGGER of a bill, the RED EYE; the white NECKLACE of fine stripes round the side of
    # the neck and the striped bar across the throat; the back CHEQUERED with rows of white squares on black, the flanks
    # spotted, white below; the legs far back under the water
    c = pal("#121416", "#141618", head="#0e1612", wing="#121416", tail="#121416", bill="#141414", leg="#2a2a2a",
            crown="#0e1410", neck="#0e1612", cheek="#0e1612", throat="#0e1612", rump="#121416", vent="#f0f0ee", thigh="#f0f0ee",
            chk="#f0f0ec", neckW="#f0f0ec", fore="#0e1612", wht="#f2f2f0", prim="#141618", primTip="#101214", eye="#c81e1a")
    def necklace(B, M, R, u, sh):
        # (the white stripes round the side of the neck: the necklace from the front round to the back at mid-neck, and the
        #  short striped bar across the throat above it -- each an upright dab of paint found on the skin, as wide as the
        #  mesh holds)
        out = []
        for band, (x0, y0, a0, a1, n, h, bone) in enumerate(((.2, .088, 40, 140, 6, .016, "neck"), (.232, .128, 20, 60, 3, .008, "neck2"))):
            for i in range(n):
                a = math.radians(a0 + (a1 - a0) * i / (n - 1))
                p = surf(sh, M([x0, y0, 0]), [math.cos(a), 0, math.sin(a)])
                out.append(ell("neckS%d_%d" % (band, i), p, R([.006, h, .006]), "@neckW", k=.001 * u, kc=.001 * u, bone=bone, mirror=True, op="paint", rot=[0, 0, -25]))
        return out
    chk = grid_dabs("chk", [-.17 + .034 * i for i in range(9)], [.022, .05, .074, .094], .0085, "@chk", top=.5, rz=.0085, jx=.5)
    pad_spots = [dict(x=.08 + .11 * i + (.05 if j % 2 else 0), y=.18 + .16 * j, rx=.022, ry=.06, col="@chk", paint=True) for i in range(6) for j in range(3)]
    make("loon", "a common loon -- the great northern diver -- in summer, riding deep in the water: a big, long, low diver, the black head glossed green, the heavy black dagger of a bill, the red eye; the white necklace of fine stripes round the side of the neck and the striped bar across the throat; the back chequered with rows of white squares on black, the flanks finely spotted, white below; the legs far back under the water. Coats: summer, winter (grey-brown above, white throat and foreneck, the bill grey). (rework/waterbirds/waterbirds.py)",
         .8, c, eye=.015, sink=.74, socket=1.08,
         bill=dict(len=.12, r=.021, droop=3, depth=1.15, prof=1.1, wK=.7, upK=.7, loK=.5, lowTip=.95),
         **M_(BIG, dict(mesh=[6500, 1400], focus={"head": 3, "neck": 2}, tilt=-3, trunk=[.22, .08, .1], breast=[.14, .085, .095], bc=[.1, .0], rumpR=[.08, .06, .08],
         neck=[[.13, .04, .07], [.2, .09, .056], [.23, .135, .05]], head=[.255, .16], hr=[.058, .046, .044],
         tail=dict(len=.06, w=.04, n=5, ang=6, spread=.3),
         fold=dict(S=[.08, .04, .1], T=[-.26, .03, .06], H=.08, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", tip=True, len=.6, out=.02, th=.024, patches=pad_spots)),
         tars=.02, tib=.0, legr=.012, toes=.1, legx=-.17, tibia="@leg", tuck="back",
         spread=dict(span=1.65, armF=.42, asp=4.0, tipC=.2, hsweep=.3, pinch=.7), wing=dict(armK=1.0, th=(24, 80), pointed=True, n=NOTRACT),
         walk=dict(deg=12, speed=.8, flex=12), flight=dict(speed=1.6),
         flags={"print": "bird", "shy": 7, "peck": .4},
         coats=[{"name": "common loon"},
                {"name": "common loon, winter", "under": "#46484c", "head": "#4a4a4c", "crown": "#3e3e40", "neck": "#4a4a4c", "cheek": "#4a4a4c", "throat": "#f2f2f0", "fore": "#f2f2f0",
                 "back": "#3e4044", "rump": "#3e4044", "wing": "#3e4044", "cov": "#3e4044", "covTip": "#4a4c50", "wpad": "#383a3e", "chk": "#3e4044", "neckW": "#4a4a4c",
                 "bill": "#8a9098", "billLo": "#9aa0a6", "eye": "#8a1e1a"}],
         marks=[P("m", "foreN", [.25, .1, 0], [.022, .06, .03], "@fore", bone="neck2", k=.004, kc=.004),
                P("b", "breastW", [.13, -.07, 0], [.1, .05, .085], "@wht", k=.01, kc=.01),
                P("b", "bellyW", [-.02, -.095, 0], [.2, .04, .08], "@wht", k=.01, kc=.01),
                P("h", "chin", [.03, -.04, 0], [.04, .014, .03], "@fore", k=.003, kc=.003)],
         extra=chainx(necklace, chk))))
POST["loon"] = swim_post(.35, legs=False)

# =====================================================================================================================
@sp
def frigatebird():
    # the magnificent frigatebird: a pirate of tropical seas, all angles -- a slim black body on tiny legs, the immensely
    # long, narrow, ANGULAR wings (2.3 m across) and the long, DEEPLY FORKED tail; the long slender grey bill ending in a
    # sharp HOOK; the male glossed purple-green on the back, with the RED THROAT POUCH he blows up into a scarlet balloon
    # to court; the female with a white breast and a blue eye-ring; the young with a white head and belly
    c = pal("#121214", "#141416", head="#121214", wing="#141416", tail="#121214", bill="#8a9098", leg="#2a2a2c",
            crown="#121214", neck="#121214", cheek="#121214", throat="#121214", rump="#121214", gloss="#2a2038", bib="#141416",
            pouch="#d4241c", prim="#0e0e10", primTip="#0e0e10", eye="#1a1210", ring="#141416", web="#2a2a2c")
    def pouch(B, M, R, u, sh):
        # (the balloon: from under the bill down over the breast, scarlet, thin-skinned)
        return [ell("pouchA", M([.218, .012, 0]), R([.075, .08, .07]), "@pouch", k=.02 * u, kc=.004 * u, bone="neck"),
                ell("pouchB", M([.205, .075, 0]), R([.035, .035, .032]), "@pouch", k=.02 * u, kc=.004 * u, bone="neck2")]
    make("frigatebird", "a magnificent frigatebird perched on the mangroves: a pirate of tropical seas, all angles -- a slim black body on tiny legs, immensely long, narrow, angular wings (some 2.3 m across) and the long, deeply forked tail; the long slender grey bill ending in a sharp hook; the male glossed purple-green on the back, the red throat pouch at his chin. Coats: male, male displaying (the pouch blown up into a scarlet balloon), female (the white breast, the blue eye-ring), young (the white head and belly). (rework/waterbirds/waterbirds.py)",
         1.0, c, eye=.014, sink=.72, socket=1.08, lid="@ring",
         bill=dict(len=.125, r=.0125, droop=4, depth=1.25, prof=1.0, hook=.017, hookR=.6, tipW=.32, lowTip=.9),
         **M_(BIG, dict(mesh=[5200, 1300], focus={"head": 3}, tilt=12, trunk=[.2, .1, .1], breast=[.12, .1, .095], bc=[.08, -.01], rumpR=[.06, .05, .055],
         neck=[[.11, .05, .05], [.16, .1, .04]], head=[.195, .13], hr=[.05, .042, .04],
         tail=dict(len=.2, w=.032, n=6, ang=-8, spread=.3, lens=[2.4, 1.25, .5, 1.25, 2.4], outline="flight"),
         fold=dict(S=[.07, .05, .08], T=[-.58, .07, .05], H=.08, w=.045,
                   pad=PAD(col="@wpad", tipCol="@prim", tip=True, len=.5, h=.5, dx=-.05, dy=.5, out=.022, th=.024)),
         tars=.024, tib=.012, legr=.0085, toes=.05, web="@web", tibia="@leg", tuck="back",
         spread=dict(span=2.1, armF=.38, asp=5.5, tipC=.12, hsweep=.75, pinch=.8, kink=.3), wing=dict(armK=1.4, th=(30, 84), pointed=True, tert=.34, prim=.05, n=NOTRACT),
         walk=dict(deg=12, speed=.5, flex=10), flight=dict(speed=.8, beat=26),
         flags={"print": "bird", "shy": 4, "peck": .3, "shore": True},
         params={"pouch": False},
         coats=[{"name": "magnificent frigatebird, male"},
                {"name": "magnificent frigatebird, male displaying", "params": {"pouch": True}},
                {"name": "magnificent frigatebird, female", "bib": "#f4f4f0", "pouch": "#121214", "ring": "#5a8ad0", "gloss": "#1e1a20", "bill": "#a8b0b8", "billLo": "#a8b0b8", "leg": "#c89a98", "web": "#c89a98"},
                {"name": "magnificent frigatebird, young", "head": "#f4f4f0", "crown": "#f4f4f0", "cheek": "#f4f4f0", "throat": "#f4f4f0", "neck": "#f4f4f0", "bib": "#f4f4f0",
                 "under": "#f4f4f0", "pouch": "#f4f4f0", "gloss": "#1e1a20", "covTip": "#4a3e34", "bill": "#a8b0b8", "billLo": "#a8b0b8", "leg": "#c8b8b0", "web": "#c8b8b0"}],
         marks=[P("h", "gular", [.02, -.036, 0], [.03, .016, .026], "@pouch", k=.003, kc=.003),
                P("m", "gularN", [.15, .075, 0], [.02, .03, .03], "@pouch", bone="neck", k=.004, kc=.004),
                P("b", "bibW", [.12, -.02, 0], [.08, .07, .09], "@bib", k=.008, kc=.006),
                P("b", "glossB", [-.04, .07, 0], [.12, .03, .06], "@gloss", k=.01, kc=.01)],
         extra=gate(pouch, "pouch"))))

# =====================================================================================================================
@sp
def blue_footed_booby():
    # the blue-footed booby of the Galapagos: a gannet-like plunge-diver standing on the rocks -- the brown back and wings
    # scaled paler, the white belly and white patch on the nape and rump, the pale brown-streaked head and neck; the long
    # blue-grey dagger of a bill on bare blue-grey face skin, the staring yellow eye; and the BRIGHT TURQUOISE-BLUE FEET,
    # big and webbed, that the male lifts in his strutting dance
    c = pal("#5e4834", "#f6f4ee", head="#cfc0a8", wing="#5a4430", tail="#3e3024", bill="#7e9cb4", leg="#2ab0d6",
            crown="#c4b49c", neck="#d6c8b2", cheek="#cfc0a8", throat="#e2d6c4", rump="#f2f0ea", covTip="#cbb89c", gcovTip="#cbb89c",
            prim="#3a2c20", primTip="#2e2418", skin="#4a6478", eye="#f0d440", web="#22a8d0", streak="#7a644c", nape="#f2f0ea")
    streaks = dabs_at("hstreak", [.225, .165], grid_dirs(6, 5, az=(-30, 150), el=(-50, 60), jit=.25, seed=13), .0045, "@streak", bone="head", asp=2.2)
    make("blue-footed-booby", "a blue-footed booby on the Galapagos rocks: a gannet-like plunge-diver -- brown back and wings scaled paler, white below, a white patch on the nape and on the rump, the head and neck pale and streaked brown; the long blue-grey dagger of a bill on bare blue-grey skin, the staring yellow eye; and the bright turquoise-blue feet, big and webbed, that the male lifts high in his strutting dance. Coats: male, female (the dark ring round the pupil: her eye looks bigger), young (the darker head, dull grey-blue feet). (rework/waterbirds/waterbirds.py)",
         .8, c, eye=.017, sink=.7, socket=1.08, lid="@skin",
         bill=dict(len=.135, r=.026, droop=8, depth=1.1, prof=1.15, wK=.72, upK=.66, loK=.46, lowTip=.95, baseY=.05, dx=-.012),
         **M_(BIG, dict(mesh=[5200, 1300], focus={"head": 3}, tilt=24, trunk=[.21, .11, .105], breast=[.13, .105, .1], bc=[.1, -.015], rumpR=[.07, .06, .07],
         neck=[[.15, .07, .068], [.2, .13, .056]], head=[.235, .175], hr=[.062, .052, .05],
         tail=dict(len=.2, w=.055, n=6, ang=-14, spread=.22, lens=[.7, .85, 1.0, .85, .7], outline="flight"),
         fold=dict(S=[.09, .06, .11], T=[-.42, .03, .06], H=.11, w=.05,
                   pad=PAD(col="@wpad", tipCol="@prim", tip=True, len=.6, h=.62, dx=.02, dy=.4, out=.034, th=.028)),
         tars=.065, tib=.025, legr=.016, toes=.13, toeR=.6, web="@web", tibia="@leg", legz=.06, tuck="back",
         spread=dict(span=1.9, armF=.45, asp=4.0, tipC=.2, hsweep=.45, pinch=.8, kink=.12), wing=dict(armK=1.2, th=(30, 82), pointed=True, tert=.36, prim=.05, n=NOTRACT),
         walk=dict(deg=22, speed=.8, flex=22), flight=dict(speed=1.1),
         pats={"wing": {"pat": "rowscales", "frame": {"o": "$body", "u": [-1, 0, 0], "v": [0, 1, 0], "r": .05}}},
         flags={"print": "bird", "shy": 3, "peck": .4, "shore": True},
         coats=[{"name": "blue-footed booby, male"},
                {"name": "blue-footed booby, female", "scale": 1.08, "eye": "#8a7428"},
                {"name": "blue-footed booby, young", "head": "#7a6650", "crown": "#6e5c48", "neck": "#86725c", "cheek": "#7a6650", "throat": "#9a8670", "streak": "#5a4a38",
                 "leg": "#7a98a8", "web": "#7090a0", "eye": "#8a7a50"}],
         marks=[P("h", "lore", [.05, .0, .032], [.03, .012, .02], "@skin", mirror=True, rot=-8),
                P("h", "chinS", [.06, -.036, 0], [.04, .01, .014], "@skin", rot=-12),
                P("h", "eyeSkin", [.022, .008, .04], [.016, .012, .012], "@skin", mirror=True),
                P("m", "napeW", [.14, .13, 0], [.03, .03, .05], "@nape", bone="neck", k=.006, kc=.006),
                P("b", "mantle", [.0, .085, 0], [.2, .045, .085], "@back", k=.008, kc=.008),
                P("b", "rumpW", [-.19, .05, 0], [.05, .04, .06], "@rump", k=.006, kc=.006)],
         extra=streaks)))

# =====================================================================================================================
@sp
def marabou():
    # the marabou stork: a huge, hunched, undertaker of a stork -- the BALD, scabby PINK HEAD and neck, the MASSIVE
    # wedge of a bill, dirty horn-coloured; the long pink THROAT SAC hanging from the front of the neck, the white ruff at
    # its base; the dark slate wings held like a CLOAK over the white body; long grey legs whitewashed
    c = pal("#3a3e44", "#f0eee8", head="#e4a49c", wing="#3e4248", tail="#2e3238", bill="#d6c8a8", leg="#a8a8a2",
            crown="#d89890", neck="#e8b0a4", cheek="#e4a49c", throat="#e8aca0", rump="#3a3e44", vent="#ecebe6",
            cov="#40444a", covTip="#6a7078", gcov="#3a3e44", gcovTip="#5e646c", sec="#2e3238", prim="#26292e", primTip="#222428",
            sac="#e898a0", nuchal="#d8584a", ruff="#f4f2ee", scab="#5a3a36", eye="#2a1e1a", billLo="#cbbc9c", billTip="#a8a090")
    def sac(B, M, R, u, sh):
        # (the pendant throat sac: from the throat down the front of the neck, swelling to its round end over the breast)
        return [tube("sac", [M([.2, .2, 0, .02]), M([.212, .14, 0, .03]), M([.214, .08, 0, .04]), M([.205, .03, 0, .042])], "@sac", k=.012 * u, kc=.004 * u, bone="neck"),
                ell("ruff", M([.11, .12, 0]), R([.06, .045, .085]), "@ruff", k=.02 * u, kc=.008 * u, bone="neck")]
    scabs = dabs_at("scab", [.21, .28], grid_dirs(7, 4, az=(-50, 150), el=(-30, 75), jit=.3, seed=21), .0042, "@scab", bone="head")
    make("marabou", "a marabou stork standing hunched on the rubbish heap: a huge undertaker of a stork -- the bald, scabby pink head and neck, the massive wedge of a bill, dirty horn-coloured; the long pink throat sac hanging from the front of the neck, the white ruff at its base; the dark slate wings held like a cloak over the white body; long grey legs whitewashed with droppings. (rework/waterbirds/waterbirds.py)",
         1.35, c, eye=.014, sink=.72, socket=1.08, lid="#b87870",
         bill=dict(len=.24, r=.054, droop=18, depth=1.12, prof=.8, wK=.66, upK=.8, loK=.6, tipW=.12, lowTip=.97, tip="@billTip", tipAt=.88, baseY=.1),
         **M_(BIG, dict(mesh=[6000, 1500], focus={"head": 4}, tilt=30, trunk=[.22, .14, .13], breast=[.13, .13, .12], bc=[.08, -.01], rumpR=[.1, .09, .1],
         neck=[[.12, .1, .085], [.155, .16, .062], [.18, .21, .054]], head=[.2, .255], hr=[.058, .052, .049],
         tail=dict(len=.13, w=.06, n=6, ang=-28, spread=.28),
         fold=dict(S=[.12, .1, .13], T=[-.38, -.02, .08], H=.15, w=.06,
                   pad=PAD(col="@wpad", tipCol="@primTip", tip=True, len=.6, h=.72, dx=-.02, out=.035, th=.04, k=.012, kc=.003)),
         tars=.3, tib=.17, tibBare=.6, legr=.017, toes=.13, thighR=[.08, .1, .06], tibia="@leg", tuck="trail",
         spread=dict(span=2.3, armF=.5, asp=2.8, tipC=.62, hsweep=.08, fingered=True, kink=.08), wing=dict(armK=1.45, th=(15, 80), hand=.42, rounded=True, n=NOTRACT),
         walk=dict(deg=18, speed=.4, flex=24), flight=dict(speed=.5, flyTurn={"neck": -40, "head": 35}),
         flags={"print": "bird", "shy": 2, "peck": .5, "shore": True},
         coats=[{"name": "marabou stork"}],
         marks=[P("m", "nuchalS", [.128, .19, 0], [.02, .025, .025], "@nuchal", bone="neck2", k=.004, kc=.004),
                P("b", "mantle", [.01, .1, 0], [.25, .075, .135], "@back", k=.004, kc=.003)],
         extra=chainx(sac, scabs))))

# =====================================================================================================================
if __name__ == "__main__":
    names = sys.argv[1:] or list(SP)
    for n in names:
        SP[n]()
        if n in POST: post(n, POST[n])
        os.chdir(CG + "/sharp"); finish(n)
