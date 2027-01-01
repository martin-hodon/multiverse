# beetles.py (2026-11-21): the BEETLES on insectlib.py -- `python3 beetles.py [names]` (none: all of them) writes
# assets/creatures/others/<name>.json whole and lists it in assets/index.json (Others). Each species is a function
# below, written in body lengths (insectlib: x forward, y up, z left, the body 1 long), a header comment saying what
# makes it that beetle.
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__file__))
from insectlib import *

SPECIES = {}
def species(f): SPECIES[f.__name__.replace("_", "-")] = f; return f

def hex6(legs, y=.0):
    return legs

# ---------------------------------------------------------------------------------------------------------------------
# LADYBIRD (Coccinella septempunctata, 7 mm, 5.5 mm wide): a near-hemispherical dome, flat underneath; glossy red
# elytra with seven black spots (one shared at the scutellum, three a side: a small one behind the shoulder, a big one
# mid-length out toward the edge, one in the rear third); a broad black pronotum with a white patch at each front
# corner; the small black head tucked under it with two white spots by the eyes; short clubbed antennae; short black
# legs, mostly hidden under the dome. Coats: two-spot (one spot an elytron) and its black form (red spots on black).
@species
def ladybird():
    b = Bug("ladybird", .007, {"elytra": "#cf2a17", "spot": "#121212", "black": "#141414", "white": "#efeadb", "under": "#151515",
                               "leg": "#161616", "eye": "#0a0a0a", "suture": "#7a160c"},
            "A seven-spot ladybird (Coccinella septempunctata), 7 mm long and 5.5 mm wide: a glossy near-hemispherical dome, flat "
            "underneath -- red wing cases with seven black spots (one shared at the scutellum, three on each: a small one behind the "
            "shoulder, a big one mid-length out toward the edge, one in the rear third), a broad black pronotum with a white patch at "
            "each front corner, the small black head tucked under it with two pale spots by the compound eyes, short clubbed antennae "
            "and short black legs mostly hidden under the dome, walking on a tripod gait. Coats: the two-spot ladybird (Adalia "
            "bipunctata: one spot an elytron) and its black form (two red spots on black). Written whole by "
            "code/tools/creaturegen/rework/insects/beetles.py on insectlib.py.",
            coats=[{"name": "seven-spot"}, {"name": "two-spot", "params": {"seven": False, "two": True}},
                   {"name": "two-spot (black form)", "params": {"seven": False, "two": True}, "elytra": "#141414", "spot": "#c4261a", "suture": "#0a0a0a"}],
            params={"seven": True, "two": False}, legLen=.4, tris=(14000, 3000))
    b.trunk(body=[.2, .2], head=[.34, .18], r=.15)
    b.head_at, b.head_r = [.38, .17, 0], .12
    # the dome: wing cases from the pronotum back, the belly carved flat
    b.elytra([(-.07, .17, .39, .33, .41)],
             "@elytra", k=.02, suture="@suture", suture_r=.008, flat=.13, flat_color="@under", wet=.6)
    PR = ([.25, .21, 0], [.11, .13, .265])
    b.ell("pronotum", *PR, "@black", k=.02, wet=.55)
    HD = ([.355, .16, 0], [.065, .07, .11])
    b.ell("head", *HD, "@black", k=.015, bone="head", wet=.5)
    b.ell("mouth", [.405, .12, 0], [.03, .03, .05], "@black", k=.01, bone="head")
    b.eye([.375, .175, .08], [.035, .045, .035])
    b.spot("corner", b.on_ell(*PR, (.45, .25, .85)), .065, "@white", mirror=True)
    b.spot("faceSpot", b.on_ell(*HD, (.7, .45, .55)), .016, "@white", bone="head", mirror=True)
    # spots: the seven-spot's (a `when` on its param), the two-spot's
    for nm, x, ang, r in (("spotA", .09, 42, .07), ("spotB", -.08, 50, .095), ("spotC", -.27, 30, .075)):
        s = b.spot(nm, b.on_sweep("elytra", x, ang), r, "@spot", mirror=True); s["when"] = "seven"
    s = b.spot("scutSpot", b.on_sweep("elytra", .13, 0, .01), .075, "@spot"); s["when"] = "seven"
    s = b.spot("twoSpot", b.on_sweep("elytra", -.04, 42), .1, "@spot", mirror=True); s["when"] = "two"
    # short clubbed antennae under the head's front, short palps
    b.antenna("club", [[.39, .17, .075], [.44, .18, .13], [.46, .16, .18]], .008, "@black", n=11, club=3, cr=.02, wave=10)
    b.palp([[.41, .11, .03], [.44, .1, .045], [.46, .08, .05]], .009, "@black")
    # legs: short, black, the tibiae and tarsi showing under the rim
    b.legs([dict(hip=[.24, .13, .07], knee=[.28, .13, .29], ankle=[.36, .04, .37], foot=[.44, .005, .41], rf=.032, rt=.026, rta=.017, coxa=0),
            dict(hip=[.1, .13, .1], knee=[.06, .14, .35], ankle=[.0, .04, .42], foot=[-.04, .005, .5], rf=.032, rt=.026, rta=.017, coxa=0),
            dict(hip=[-.04, .13, .1], knee=[-.15, .14, .33], ankle=[-.25, .04, .37], foot=[-.33, .005, .43], rf=.034, rt=.027, rta=.017, coxa=0)],
           speed=1.8, swing=13, lift=12)
    b.save()


# ---- shared pieces ------------------------------------------------------------------------------------------------
TAIL = " Written whole by code/tools/creaturegen/rework/insects/beetles.py on insectlib.py (six jointed legs on a tripod gait, the antennae on bones of their own that wave)."
def six(xs, hy, hz, lens, radii, yaws=(40, -8, -42), rise=(28, 30, 30), yaw2=(12, 0, -8), yaw3=(10, 0, -12), extra=({}, {}, {}), ground=None):
    """three left legs from hips at x = xs, y hy, z hz (a number or three), lens [(femur, tibia, tarsus)] and radii
    [(rf, rt, rta)] per leg, headings yaws (degrees: + forward)"""
    hz = hz if isinstance(hz, (list, tuple)) else (hz, hz, hz)
    out = []
    for i in range(3):
        (lf, lt, lta), (rf, rt, rta) = lens[i], radii[i]
        out.append(leg_spec([xs[i], hy, hz[i]], yaws[i], lf, lt, lta, rf, rt, rta, rise=rise[i], yaw2=yaw2[i], yaw3=yaw3[i], ground=ground, **extra[i]))
    return out

def carabid(name, L, colors, about, coats, *, W=.2, H=.105, y=.17, elx=(.135, -.47), pron=((.23, .175, 0), (.085, .068, .12)),
            head=((.36, .168, 0), (.08, .06, .07)), eye=((.38, .19, .062), .03), mand=.025, ant_r=.012, leg_scale=1.0, striae=None,
            margin=None, **kw):
    """a GROUND BEETLE's plan: a narrow head with forward jaws and long palps, a heart-shaped pronotum, a waist, long oval
    wing cases (fused: it cannot fly), long slender legs, long thread antennae"""
    b = Bug(name, L, colors, about + TAIL, coats=coats, legLen=.5, tris=kw.pop("tris", (12000, 2800)), **kw)
    b.trunk(body=[.2, y], head=[pron[0][0] + pron[1][0] * .8, y], r=.1)
    b.head_at, b.head_r = head[0], .1
    b.elytra(hull(elx[0], elx[1], W, H, y, shoulder=.62, peak=.55, tip=.2, hshoulder=.72, hpeak=.5, htip=.3), "@elytra", k=.012,
             suture="@suture", suture_r=.006, striae=striae, wet=.5)
    b.ell("pronotum", *pron, "@pronotum", k=.01, wet=.5)
    b.ell("waist", [pron[0][0] - pron[1][0] * .95, y - .01, 0], [.03, pron[1][1] * .7, pron[1][2] * .6], "@pronotum", k=.015)
    b.ell("head", *head, "@head", k=.012, bone="head", wet=.45)
    hx, hy = head[0][0], head[0][1]
    b.ell("neck", [hx - head[1][0] * .8, hy - .005, 0], [.04, head[1][1] * .75, head[1][2] * .8], "@head", k=.012, bone="head")
    b.ell("clypeus", [hx + head[1][0] * .85, hy - .012, 0], [.035, .03, head[1][2] * .7], "@head", k=.008, bone="head")
    b.eye(eye[0], [eye[1], eye[1] * 1.2, eye[1] * .9])
    if margin:   # (a coloured rim round pronotum and wing cases: Carabus violaceus' violet)
        col, mr = margin
        b.line("pronMargin", [b.on_ell(*pron, (math.cos(a), -.05, math.sin(a))) + [mr] for a in [math.radians(d) for d in (25, 55, 90, 125, 155)]], mr, col, mirror=True)
        b.line("elyMargin", [b.on_sweep("elytra", x, 86) + [mr] for x in [elx[0] - .03 - (elx[0] - elx[1] - .1) * t / 8 for t in range(9)]], mr, col, mirror=True)
    # jaws: sickle-shaped, crossing in front; long palps; thread antennae from in front of the eyes
    mx = hx + head[1][0] * .7
    b.mandible([[mx - .02, hy - .015, .035], [mx + .04, hy - .012, .042], [mx + .085, hy - .015, .025], [mx + .105, hy - .018, .002]], mand, "@mand", flat=.6, aspect=.55)
    b.palp([[mx, hy - .03, .03], [mx + .06, hy - .045, .055], [mx + .11, hy - .05, .06]], .011, "@leg")
    ax = eye[0][0] + .025
    s_ = leg_scale
    b.antenna("thread", [[ax, hy + .01, eye[0][2] - .005], [ax + .08, hy + .05, .14], [ax + .14, hy + .04, .25], [ax + .17, hy, .35]], ant_r, "@ant", n=11, wave=9)
    b.legs(six((pron[0][0] - .02, .07, -.02), y - .065, (.05, .065, .07),
               [(.2 * s_, .21 * s_, .19 * s_), (.22 * s_, .24 * s_, .21 * s_), (.28 * s_, .32 * s_, .27 * s_)],
               [(.03, .02, .012), (.03, .02, .012), (.032, .021, .012)],
               extra=({"spines": 2}, {"spines": 3}, {"spines": 3})), speed=2.2, swing=16, lift=14)
    return b

# ---------------------------------------------------------------------------------------------------------------------
# BEETLE (a generic ground beetle of the Poecilus / Pterostichus kind, 12 mm): the ground beetle's plan, compact -- a
# square pronotum nearly as wide as the wing cases, parallel-sided striate elytra, metallic green-black above, black
# legs and antennae. Coats: green, coppery, blue, black (the genus' colour forms).
@species
def beetle():
    b = carabid("beetle", .012, {"elytra": "#24502c", "pronotum": "#2a5a32", "head": "#244a2a", "suture": "#0e1a10", "stria": "#132a17",
                                 "mand": "#0c0c0c", "leg": "#111111", "ant": "#151515", "eye": "#0c0c0c"},
                "A ground beetle of the Poecilus / Pterostichus kind, 12 mm long: a narrow head with forward-crossing jaws, long palps and thread "
                "antennae; a square pronotum nearly as wide as the wing cases, parallel-sided wing cases with fine grooves, metallic green-black "
                "above; long black legs -- a fast runner of fields and gardens.",
                [{"name": "green"}, {"name": "coppery", "elytra": "#6a3a1e", "pronotum": "#74401f", "head": "#5e3418", "stria": "#2a160a", "suture": "#2a160a"},
                 {"name": "blue", "elytra": "#24305e", "pronotum": "#283868", "head": "#202a52", "stria": "#10162e", "suture": "#10162e"},
                 {"name": "black", "elytra": "#141414", "pronotum": "#161616", "head": "#141414", "stria": "#050505", "suture": "#050505"}],
                W=.22, H=.1, elx=(.13, -.47), pron=((.22, .172, 0), (.085, .066, .175)), head=((.355, .165, 0), (.075, .058, .085)),
                eye=((.375, .18, .074), .028), striae=(4, "@stria", .006, .92), leg_scale=.9)
    b.save()

# GROUND BEETLE (the violet ground beetle, Carabus violaceus, 28 mm): big, black, long-legged; a narrow head with strong
# sickle jaws, a heart-shaped pronotum and a waist, long oval fused wing cases finely granular, a VIOLET rim round
# pronotum and wing cases -- a night hunter of slugs.
@species
def ground_beetle():
    b = carabid("ground-beetle", .028, {"elytra": "#151318", "pronotum": "#17141b", "head": "#141216", "suture": "#08070a", "violet": "#5a2c8e",
                                        "mand": "#0a0a0a", "leg": "#101010", "ant": "#121212", "eye": "#101010"},
                "The violet ground beetle (Carabus violaceus), 28 mm long: a narrow head with strong sickle jaws and long palps, thread antennae "
                "half its length; a heart-shaped pronotum and a waist behind it; long oval wing cases fused shut (it cannot fly), black and finely "
                "granular, a violet-purple rim round them and the pronotum; long slender black legs -- a night hunter of slugs and worms.",
                [{"name": "violet"}, {"name": "blue-rimmed", "violet": "#2c4a9a"}, {"name": "green-rimmed (Carabus nemoralis)", "violet": "#2c6a4a"}],
                W=.2, H=.105, margin=("@violet", .02), leg_scale=1.05)
    b.save()

# STAG BEETLE (Lucanus cervus, male 5 cm without its jaws, 7 with them): a broad flat black head with the huge chestnut
# ANTLER jaws (curved in, a big tooth inside halfway, the tip forked), elbowed antennae ending in a comb; a broad black
# pronotum, parallel-sided glossy chestnut wing cases; long black legs, the front tibiae toothed. Variant: the female
# (small black jaws, a narrower head).
@species
def stag_beetle():
    b = Bug("stag-beetle", .048, {"elytra": "#55281a", "pronotum": "#161210", "head": "#171211", "mand": "#6a2a16", "mandtip": "#2a120a",
                                  "suture": "#2a1209", "leg": "#120f0e", "ant": "#1a1412", "eye": "#0f0b0a", "under": "#1a1210"},
            "The stag beetle (Lucanus cervus), a male 5 cm long and 7 with its jaws: a broad flat black head carrying the huge chestnut-red "
            "ANTLER jaws -- curving in, a big tooth on the inside halfway along, the tip forked -- held up and open; elbowed antennae with a "
            "comb at the end; a broad black pronotum; glossy chestnut wing cases, parallel-sided; long black legs, the front tibiae toothed "
            "for digging. Variant: the female (small black jaws, a narrower head, 4 cm)." + TAIL,
            coats=[{"name": "male"}, {"name": "male (dark)", "elytra": "#2a1610", "mand": "#3a1c10"}],
            variants={"female": {"params": {"male": False, "female": True}, "scale": .85}},
            params={"male": True, "female": False}, legLen=.5, tris=(13000, 3000))
    y = .2
    b.trunk(body=[.18, y], head=[.3, y], r=.1)
    b.head_at, b.head_r = [.38, .21, 0], .16
    b.elytra(hull(.12, -.5, .2, .115, y, shoulder=.92, peak=.35, tip=.3, hshoulder=.8, hpeak=.4, htip=.35), "@elytra", k=.012, suture="@suture", suture_r=.006, wet=.65)
    b.ell("pronotum", [.21, .21, 0], [.09, .085, .175], "@pronotum", k=.012, wet=.55)
    b.ell("pronRim", [.21, .19, 0], [.085, .07, .185], "@pronotum", k=.012)
    for nm, sc, w in (("headM", "male", .17), ("headF", "female", .13)):
        q = b.ell(nm, [.37, .205, 0], [.085, .06, w], "@head", k=.012, bone="head", wet=.45); q["when"] = sc
        q = b.ell(nm + "Front", [.43, .2, 0], [.04, .045, w * .75], "@head", k=.01, bone="head"); q["when"] = sc
    b.ell("neck", [.3, .2, 0], [.05, .06, .11], "@head", k=.012, bone="head")
    b.eye([.4, .215, .14], [.03, .03, .03])
    # the antlers (male): out, forward and up, curving in; the inner tooth; the forked tip
    P = [[.42, .2, .08, .045], [.52, .22, .16, .045], [.63, .25, .19, .04], [.74, .28, .17, .032], [.82, .3, .12, .024], [.86, .31, .075, .016], [.875, .31, .045, 0]]
    q = b.mandible(P, .045, "@mand", teeth=[(.42, .07, .022), (.62, .035, .014)], flat=.4, aspect=.65, tip="@mandtip")
    q["when"] = "male"
    for t in b.shapes[-2:]: t["when"] = "male"
    q = b.horn("mandFork", [[.83, .3, .115, .016], [.87, .335, .105, .012], [.9, .36, .085, 0]], "@mandtip", bone="head", mirror=True, sides=6)
    q["when"] = "male"
    q = b.mandible([[.42, .19, .06], [.47, .19, .07], [.5, .185, .045], [.515, .18, .02]], .025, "@head", teeth=[(.5, .02, .01)], id="mandF")
    q["when"] = "female"
    b.shapes[-2]["when"] = "female"
    b.antenna("elbow", [[.42, .22, .12], [.48, .27, .25], [.53, .27, .29], [.56, .25, .33]], .012, "@ant", n=10, club=4, cr=.026, scape=.016, wave=7)
    b.palp([[.44, .16, .05], [.48, .14, .07], [.51, .13, .07]], .012, "@ant")
    b.legs(six((.2, .08, -.03), .14, (.07, .09, .09), [(.2, .24, .2), (.22, .25, .2), (.26, .29, .22)], [(.04, .028, .015)] * 3,
               extra=({"spines": 4, "spine_len": .03}, {"spines": 2}, {"spines": 2})), speed=1.4, swing=13, lift=12)
    b.save()

# DUNG BEETLE (the sacred scarab, Scarabaeus sacer, 3 cm): broad, flat and black; a semicircular head-shield with a rake
# of six teeth, broad front tibiae with four teeth for digging, long middle and hind legs; a short three-leaved antennal
# club; and its BALL of dung behind it, 3.5 cm across, rocking (param `ball`).
@species
def dung_beetle():
    b = Bug("dung-beetle", .03, {"elytra": "#141312", "pronotum": "#151413", "head": "#151413", "leg": "#121110", "ant": "#2a1e16",
                                 "suture": "#050505", "stria": "#0a0a09", "eye": "#0c0b0a", "dung": "#5a4530", "dung2": "#3e2f20"},
            "The sacred scarab (Scarabaeus sacer), 3 cm long: broad, flat and matt black; the head a semicircular shield with a rake of six "
            "teeth across its front, a short three-leaved antennal club; a wide rounded pronotum; short wing cases with faint grooves; broad "
            "front tibiae with four big teeth for digging and no front feet, long middle and hind legs; behind it its BALL of dung, 5 cm "
            "across -- twice its own length -- its hind legs up on it pushing, head down (param ball)." + TAIL,
            coats=[{"name": "sacred scarab"}, {"name": "dor beetle (blue-black)", "elytra": "#1a2240", "pronotum": "#1a2240", "head": "#18203a"}],
            params={"ball": True}, legLen=.55, tris=(12000, 2800))
    # POSED PUSHING: head down at the ground, the rear raised, the hind legs reaching back up onto the ball
    y = .2
    b.trunk(body=[.12, y], head=[.3, .15], r=.12)
    b.head_at, b.head_r = [.38, .12, 0], .16
    b.elytra(hull(.06, -.46, .29, .16, y + .02, shoulder=.95, peak=.35, tip=.55, hshoulder=.9, hpeak=.4, htip=.55, ydrop=-.1), "@elytra", k=.012,
             suture="@suture", suture_r=.006, striae=(3, "@stria", .004, .75), wet=.25)
    b.ell("pronotum", [.17, .2, 0], [.16, .15, .3], "@pronotum", k=.045, wet=.3)
    b.ell("head", [.35, .12, 0], [.11, .04, .23], "@head", rot=[0, 0, -12], k=.035, bone="head", wet=.2)
    for i in range(6):   # the rake: six flat teeth fanned round the shield's front edge
        a = math.radians(12 + 15 * i)
        if a > math.radians(85): continue
        p = [.36 + .1 * math.cos(a) * .95, .1 - .02 * math.cos(a), .22 * math.sin(a) * .95]
        d = nrm([math.cos(a), -.15, math.sin(a) * .8])
        b.horn(f"rake{i}", [add(p, d, -.03) + [.022], p + [.02], add(p, d, .035) + [0]], "@head", bone="head", mirror=True, sides=6, aspect=.4)
    b.eye([.33, .12, .2], [.025, .025, .025])
    b.antenna("fan", [[.33, .1, .15], [.36, .09, .21], [.38, .09, .24]], .01, "@ant", n=6, leaves=3, leaf={"len": .055, "w": .022, "spread": 30, "aspect": .35}, wave=6)
    BR = .85   # the ball: 1.7 times the beetle's length across
    BC = [-.5 - BR - .05, BR, 0]
    legs = six((.2, .03, -.12), .13, (.1, .12, .1), [(.18, .2, .05), (.24, .28, .2), (.3, .36, .2)], [(.05, .045, .012), (.035, .025, .012), (.04, .028, .013)],
               yaws=(60, -20, -45), rise=(10, 30, 40), yaw2=(30, 0, -15),
               extra=({"spines": 4, "spine_len": .06, "flat": .45, "tarsi": 1}, {"spines": 2}, {"spines": 3}))
    # the hind leg: femur up and back, the tibia back onto the ball's face, the tarsus gripping it
    H = legs[2]["hip"]
    legs[2]["knee"] = [-.3, .5, .32]
    on = lambda u, v: add(BC, nrm([math.cos(v) * math.cos(u), math.sin(v), math.cos(v) * math.sin(u)]), BR + .01)
    legs[2]["ankle"] = on(math.radians(25), math.radians(-15)); legs[2]["foot"] = on(math.radians(35), math.radians(-3))
    legs[2]["mid"] = on(math.radians(30), math.radians(-9))
    b.legs(legs, speed=1.2, swing=10, lift=10)
    b.bone("ball", "body", BC, {"shape": "sphere", "size": {"r": BR}}, anim={"axis": "z", "deg": 6, "speed": .3, "phase": 0}, color="@dung")
    q = b.sphere("ball", BC, BR, "@dung", k=0, bone="ball", hair=.9); q["when"] = "ball"
    for i, (d, r) in enumerate([((.3, .8, .5), .16), ((-.6, .3, .7), .14), ((.5, -.2, -.8), .15), ((-.2, .9, -.4), .12), ((-.9, .1, .1), .14)]):
        q = b.spot(f"ballMottle{i}", add(BC, nrm(d), BR), r, "@dung2", bone="ball"); q["when"] = "ball"
    b.save()

# COCKCHAFER (the May bug, Melolontha melolontha, 2.8 cm): a stout cylinder -- black head and pronotum furred grey,
# chestnut wing cases with faint ribs and a white bloom, the white TRIANGLES down each side of the abdomen showing
# below them, the pointed pygidium sticking out behind; the male's antennae end in a fan of seven leaves.
@species
def cockchafer():
    b = Bug("cockchafer", .028, {"elytra": "#7a4320", "rib": "#8c5430", "pronotum": "#1a1614", "head": "#1a1614", "abdomen": "#22201e",
                                 "white": "#e6e2d8", "leg": "#6a3818", "ant": "#5a3016", "eye": "#0e0c0a", "suture": "#3e200e"},
            "The cockchafer or May bug (Melolontha melolontha), 2.8 cm long: a stout cylinder -- black head and pronotum furred with grey hair, "
            "chestnut wing cases with four faint ribs and a white bloom, the white triangles down each side of the abdomen showing below them, "
            "the pointed pygidium sticking out behind; the male's antennae end in a fan of seven reddish leaves; reddish-brown legs, the front "
            "tibiae three-toothed. Coat: the red-necked form (a reddish pronotum)." + TAIL,
            coats=[{"name": "cockchafer"}, {"name": "red-necked", "pronotum": "#6a2e16"}], legLen=.5, tris=(12000, 2800))
    y = .2
    b.trunk(body=[.16, y], head=[.3, y], abdomen=[-.1, y], r=.12)
    b.head_at, b.head_r = [.37, .19, 0], .12
    b.ell("abdomen", [-.16, .15, 0], [.3, .085, .19], "@abdomen", k=.02, bone="abdomen", hair=.6)
    for i in range(5):   # the white triangles along the abdomen's side, below the wing cases' edge
        x = .02 - .085 * i
        b.spot(f"tri{i}", [x, .135, .19], .028, "@white", bone="abdomen", mirror=True, rr=[.026, .03, .03])
    b.elytra(hull(.11, -.37, .2, .14, y + .02, shoulder=.9, peak=.45, tip=.55, hshoulder=.85, hpeak=.45, htip=.6), "@elytra", k=.012,
             suture="@suture", suture_r=.006, striae=(4, "@rib", .008, .85), wet=.25, hair=.5)
    b.ell("pygidium", [-.42, .16, 0], [.07, .06, .08], "@abdomen", k=.015, bone="abdomen", hair=.5)
    b.horn("pygTip", [[-.43, .15, 0, .05], [-.5, .13, 0, .035], [-.56, .11, 0, .015], [-.6, .09, 0, 0]], "@abdomen", bone="abdomen", sides=8)
    b.ell("pronotum", [.2, .22, 0], [.1, .1, .15], "@pronotum", k=.012, hair=.8)
    b.ell("head", [.34, .19, 0], [.07, .07, .09], "@head", k=.012, bone="head", hair=.6)
    b.ell("clypeus", [.4, .17, 0], [.03, .04, .065], "@head", k=.008, bone="head")
    b.eye([.36, .2, .075], [.035, .035, .03])
    b.antenna("fan", [[.39, .19, .07], [.43, .2, .11], [.45, .2, .13]], .011, "@ant", n=4, leaves=7,
              leaf={"len": .1, "w": .016, "spread": 70, "aspect": .3}, fan_axis=[0, 1, .3], wave=6)
    b.legs(six((.18, .07, -.03), .12, (.07, .08, .08), [(.17, .2, .18), (.2, .23, .2), (.23, .26, .22)], [(.035, .026, .014)] * 3,
               extra=({"spines": 3, "spine_len": .035}, {"spines": 2}, {"spines": 2})), speed=1.3, swing=12, lift=12)
    b.save()

# ROSE CHAFER (Cetonia aurata, 1.8 cm): broad-shouldered and flat-topped, the wing cases narrowing behind, brilliant
# metallic golden-green with a few small white cross-marks on their back half; a trapezoid pronotum, a small head with a
# short three-leaved club; coppery-green legs.
@species
def rose_chafer():
    b = Bug("rose-chafer", .018, {"elytra": "#3a8a2e", "pronotum": "#3c8e32", "head": "#357a2c", "white": "#f2efe6", "leg": "#3c5a24",
                                  "ant": "#1a1a14", "eye": "#141410", "suture": "#1e4a18", "under": "#7a4a22", "copper": "#9a7a2a"},
            "The rose chafer (Cetonia aurata), 1.8 cm long: broad-shouldered and flat-topped, the wing cases narrowing behind, brilliant "
            "metallic golden-green, a few small white cross-marks on their back half; a trapezoid pronotum, a small head with a short "
            "three-leaved antennal club; coppery-green legs, the tarsi long. It flies with its wing cases closed." + TAIL,
            coats=[{"name": "golden-green"}, {"name": "bronze", "elytra": "#7a6a2a", "pronotum": "#7a682a", "head": "#6a5a24", "copper": "#a8642a"},
                   {"name": "blue-green", "elytra": "#2a6a6a", "pronotum": "#2a6e6e", "head": "#245e5e"}], legLen=.45, tris=(12000, 2800))
    y = .14
    b.trunk(body=[.16, y], head=[.3, y], r=.1)
    b.head_at, b.head_r = [.36, .13, 0], .1
    b.ell("belly", [-.08, .1, 0], [.36, .06, .22], "@under", k=.02)
    b.elytra(hull(.14, -.46, .25, .085, y + .01, shoulder=1.0, peak=.15, tip=.55, hshoulder=.95, hpeak=.3, htip=.6, n=5), "@elytra", k=.012,
             suture="@suture", suture_r=.006, flat=.08, flat_color="@under", wet=.85)
    b.line("elyRim", [b.on_sweep("elytra", .12 - .55 * t / 8, 84) for t in range(9)], .025, "@copper", mirror=True)
    # the pronotum a trapezoid: a broad rounded box, its front corners cut back
    b.S("pronotum", "box", c=[.22, .15, 0], r=[.085, .045, .2], round=.04, k=.015, color="@pronotum", wet=.85)
    for sg in (1, -1):
        b.S(f"pronCut{'LR'[sg < 0]}", "box", c=[.34, .15, sg * .25], r=[.1, .2, .1], rot=[0, -sg * 28, 0], op="sub", k=.01, color="@pronotum")
    b.line("pronRim", [[.15, .15, .2], [.22, .15, .19], [.28, .15, .14]], .02, "@copper", mirror=True)
    b.horn("scutellum", [[.15, .2, 0, .07], [.07, .2, 0, .045], [-.01, .19, 0, 0]], "@pronotum", aspect=.25, up=[0, 1, 0], sides=8)
    b.ell("head", [.34, .13, 0], [.06, .04, .07], "@head", k=.01, bone="head", wet=.6)
    b.eye([.34, .13, .065], [.022, .025, .022])
    for i, (x, ang, w) in enumerate([(-.1, 22, .05), (-.18, 52, .045), (-.27, 30, .05), (-.34, 64, .04), (-.04, 66, .035), (-.4, 16, .04), (-.22, 8, .03)]):
        p = b.on_sweep("elytra", x, ang)
        b.spot(f"mark{i}", p, None, "@white", mirror=True, rr=[.008, .04, w], kc=.003)
    b.antenna("fan", [[.38, .13, .055], [.42, .14, .11], [.44, .14, .14]], .009, "@ant", n=6, leaves=3, leaf={"len": .05, "w": .018, "spread": 25, "aspect": .35}, wave=6)
    b.legs(six((.2, .07, -.03), .08, (.07, .08, .08), [(.17, .19, .18), (.19, .21, .2), (.22, .25, .23)], [(.03, .024, .012)] * 3,
               extra=({"spines": 3, "col": ("@copper", "@leg", "@leg")}, {"spines": 2, "col": ("@copper", "@leg", "@leg")}, {"spines": 2, "col": ("@copper", "@leg", "@leg")})), speed=1.4, swing=12, lift=12)
    b.save()

# LONGHORN BEETLE (the Rosalia longicorn, Rosalia alpina, 3 cm): long and parallel-sided, velvety ASH-BLUE with black
# velvet marks (a patch on the pronotum's front, on each wing case a spot by the shoulder, a broad band mid-way and a
# spot near the tip); the ANTENNAE far longer than the body, blue with a black tuft at each joint, swept back.
@species
def longhorn_beetle():
    b = Bug("longhorn-beetle", .03, {"elytra": "#7c9cbc", "pronotum": "#7c9cbc", "head": "#7090b0", "black": "#121214", "leg": "#7090b0",
                                     "ant": "#7494b4", "eye": "#0e0e10", "suture": "#5a7896", "tuft": "#101012"},
            "The Rosalia longicorn (Rosalia alpina), 3 cm long: long and parallel-sided, velvety ash-blue with black velvet marks -- a patch "
            "on the pronotum's front, and on each wing case a spot by the shoulder, a broad band mid-way and a spot near the tip; a small "
            "spine each side of the pronotum; the ANTENNAE half again the body's length, blue with a black tuft of hair at each joint, swept "
            "back; long blue legs with black knees. Variant: the great capricorn (Cerambyx cerdo, black-brown, unmarked)." + TAIL,
            coats=[{"name": "Rosalia longicorn"}],
            variants={"great capricorn": {"params": {"marks": False}, "scale": 1.5, "colors": {"elytra": "#2a1c14", "pronotum": "#1a1410", "head": "#1a1410",
                      "leg": "#1a1410", "ant": "#2a1c14", "suture": "#140e0a", "tuft": "#2a1c14"}}},
            params={"marks": True}, legLen=.5, tris=(13000, 3000))
    y = .17
    b.trunk(body=[.16, y], head=[.3, y], r=.1)
    b.head_at, b.head_r = [.36, .17, 0], .11
    b.ell("belly", [-.12, .11, 0], [.36, .06, .17], "@leg", k=.02)
    b.elytra(hull(.15, -.5, .2, .11, y + .01, shoulder=1.0, peak=.15, tip=.55, hshoulder=.92, hpeak=.3, htip=.6, n=6), "@elytra", k=.01,
             suture="@suture", suture_r=.005, wet=.15, hair=.6)
    PR = ([.23, .18, 0], [.09, .085, .13])
    b.ell("pronotum", *PR, "@pronotum", k=.015, hair=.6)
    b.horn("pronSpine", [[.23, .17, .11, .028], [.23, .175, .15, .018], [.225, .18, .18, 0]], "@pronotum", mirror=True, sides=6)
    b.ell("head", [.35, .165, 0], [.075, .075, .095], "@head", k=.015, bone="head", hair=.5)
    b.ell("face", [.41, .135, 0], [.035, .055, .065], "@head", k=.01, bone="head")
    b.eye([.35, .175, .08], [.025, .05, .025])
    b.mandible([[.43, .11, .035], [.46, .1, .04], [.48, .1, .02], [.485, .1, .005]], .018, "@black")
    M = lambda q: q.__setitem__("when", "marks") or q
    M(b.spot("pronSpot", b.on_ell(*PR, (.5, .85, 0)), None, "@black", rr=[.045, .06, .06]))
    M(b.spot("shoulderSpot", b.on_sweep("elytra", .04, 50), None, "@black", mirror=True, rr=[.05, .06, .06]))
    M(b.S("band", "ell", c=b.on_sweep("elytra", -.15, 0), r=[.07, .2, .3], k=0, kc=.012, color="@black", op="paint"))
    M(b.spot("tipSpot", b.on_sweep("elytra", -.38, 35), None, "@black", mirror=True, rr=[.045, .06, .06]))
    pts = [[.38, .21, .06], [.4, .27, .12], [.33, .31, .22], [.15, .31, .36], [-.12, .27, .52], [-.45, .2, .64], [-.8, .12, .7]]
    A = b.antenna("thread", pts, .017, "@ant", n=11, wave=5, speed=.4)
    C = polyline(pts, 22)
    for j in range(2, 10):   # the black tufts at the joints of segments 3 to 10
        p = C[2 * j + 2]; d = nrm(sub(C[2 * j + 3], C[2 * j + 1]))
        r_ = .017 * (1 - .35 * (2 * j + 2) / 22)
        M(b.horn(f"tuft{j}", [add(p, d, -.035) + [r_ * .9], add(p, d, -.01) + [r_ * 1.9], add(p, d, .008) + [r_ * 1.5], add(p, d, .02) + [0]], "@tuft", bone="antL", mirror=True, sides=6))
    knee = {"col": ("@leg", "@leg", "@black")}
    b.legs(six((.22, .07, -.07), .1, (.07, .08, .08), [(.15, .16, .12), (.16, .17, .13), (.2, .22, .15)], [(.032, .022, .014)] * 3,
               extra=(knee, knee, knee)), speed=1.4, swing=13, lift=12)
    b.save()

# BURYING BEETLE (the sexton beetle, Nicrophorus vespillo, 1.8 cm): flat and black with the wing cases cut off square,
# the abdomen's last segments bare behind them; two jagged ORANGE bands across the wing cases; antennae with an orange
# club; a round pronotum with a golden-haired front edge; curved hind tibiae.
@species
def burying_beetle():
    b = Bug("burying-beetle", .018, {"elytra": "#121110", "orange": "#e0701a", "pronotum": "#141312", "head": "#141312", "abdomen": "#161514",
                                     "leg": "#121110", "ant": "#141312", "club": "#e07a22", "eye": "#0c0b0a", "suture": "#050505", "gold": "#c8a040"},
            "The sexton or burying beetle (Nicrophorus vespillo), 1.8 cm long: flat and black, the wing cases cut off square so the last "
            "three segments of the abdomen show bare behind them; two jagged ORANGE bands across the wing cases; clubbed antennae, the club "
            "orange; a round pronotum with golden hair along its front edge; strong legs, the hind tibiae curved. It buries dead mice." + TAIL,
            coats=[{"name": "vespillo"}, {"name": "vespilloides (black club)", "club": "#1a1816", "gold": "#141312"}], legLen=.5, tris=(12000, 2800))
    y = .15
    b.trunk(body=[.16, y], head=[.3, y], abdomen=[-.15, y], r=.1)
    b.head_at, b.head_r = [.36, .15, 0], .11
    b.segments([(-.14, y - .01, .19, .07), (-.48, y - .02, .07, .04)], "@abdomen", 4, ring="#050505", wet=.4)
    b.elytra(hull(.12, -.23, .2, .085, y + .01, shoulder=.95, peak=.45, tip=.92, hshoulder=.8, hpeak=.45, htip=.75), "@elytra", k=.01,
             suture="@suture", suture_r=.005, wet=.45)
    for nm, x0, x1 in (("band1", .06, -.02), ("band2", -.12, -.19)):
        for j, a in enumerate((12, 35, 58, 80)):
            p = b.on_sweep("elytra", (x0 + x1) / 2 + (.012 if j % 2 else -.012), a)
            b.spot(f"{nm}_{j}", p, None, "@orange", mirror=True, rr=[(x0 - x1) * .62, .05, .05], kc=.006)
    b.ell("pronotum", [.22, .165, 0], [.1, .06, .15], "@pronotum", k=.012, wet=.4)
    b.line("pronGold", [b.on_ell([.22, .165, 0], [.1, .06, .15], (math.cos(math.radians(a)), .3, math.sin(math.radians(a)))) for a in (0, 30, 60)], .015, "@gold", mirror=True)
    b.ell("head", [.35, .145, 0], [.075, .055, .1], "@head", k=.012, bone="head", wet=.4)
    b.eye([.37, .16, .08], [.035, .04, .03])
    b.mandible([[.4, .13, .04], [.45, .12, .05], [.48, .12, .025], [.49, .12, .005]], .018, "@head")
    b.antenna("club", [[.4, .16, .07], [.45, .2, .12], [.49, .21, .17], [.52, .2, .21]], .012, "@ant", n=10, club=4, cr=.032, cl=("@club", .58), wave=8)
    b.legs(six((.2, .07, -.03), .095, (.06, .07, .07), [(.17, .19, .17), (.19, .22, .19), (.22, .25, .2)], [(.032, .024, .013)] * 3,
               extra=({"spines": 3}, {"spines": 3}, {"spines": 3})), speed=1.6, swing=14, lift=12)
    b.save()

# LEAF BEETLE (the rosemary beetle, Chrysolina americana, 8 mm): a convex oval like a ladybird's but longer, flat
# below, metallic green striped lengthwise with purple-red; a broad metallic pronotum, a small head, short antennae
# thickening to the tip. Coats: the dock leaf beetle (plain metallic green) and the poplar leaf beetle (red wing
# cases, blue-black front).
@species
def leaf_beetle():
    b = Bug("leaf-beetle", .008, {"elytra": "#2e7a44", "stripe": "#7a2858", "pronotum": "#2a6e4a", "head": "#286a46", "leg": "#1e3a30",
                                  "ant": "#1a2a22", "eye": "#0c0c0c", "suture": "#1a4a28", "under": "#1e3a30"},
            "The rosemary beetle (Chrysolina americana), 8 mm long: a convex oval, flat below, metallic green striped lengthwise with "
            "purple-red; a broad metallic pronotum, a small head, short antennae thickening to the tip, short metallic legs. Coats: the dock "
            "leaf beetle (Gastrophysa viridula, plain metallic green) and the red poplar leaf beetle (Chrysomela populi: red wing cases, "
            "a blue-black front)." + TAIL,
            coats=[{"name": "rosemary beetle"}, {"name": "dock leaf beetle", "params": {"stripes": False}, "elytra": "#2a7a3a"},
                   {"name": "poplar leaf beetle", "params": {"stripes": False}, "elytra": "#c22a18", "suture": "#7a160c", "pronotum": "#1a2236", "head": "#1a2236", "leg": "#161a26"}],
            params={"stripes": True}, legLen=.4, tris=(12000, 2800))
    y = .17
    b.trunk(body=[.18, y], head=[.32, y - .02], r=.12)
    b.head_at, b.head_r = [.36, .14, 0], .11
    b.elytra(hull(.17, -.47, .3, .25, y, shoulder=.85, peak=.45, tip=.3, hshoulder=.75, hpeak=.45, htip=.3), "@elytra", k=.016,
             suture="@suture", suture_r=.008, flat=.1, flat_color="@under", wet=.75)
    if True:
        for j, f in enumerate((.18, .42, .66, .88)):
            ang = math.degrees(math.asin(f))
            L = [b.on_sweep("elytra", .13 - .55 * t / 10, ang) for t in range(11)]
            q = b.line(f"stripe{j}", L, .022, "@stripe", mirror=True); q["when"] = "stripes"
    b.ell("pronotum", [.25, .18, 0], [.1, .11, .22], "@pronotum", k=.015, wet=.75)
    b.ell("head", [.35, .14, 0], [.06, .06, .1], "@head", k=.012, bone="head", wet=.6)
    b.eye([.37, .155, .075], [.025, .03, .025])
    b.antenna("club", [[.39, .15, .06], [.44, .17, .12], [.49, .16, .18], [.52, .13, .22]], .01, "@ant", n=11, club=5, cr=.016, wave=8)
    b.legs(six((.22, .1, -.02), .1, (.07, .09, .09), [(.13, .15, .15), (.14, .16, .16), (.16, .17, .17)], [(.03, .024, .016)] * 3), speed=1.5, swing=12, lift=12)
    b.save()

# COLORADO BEETLE (Leptinotarsa decemlineata, 1 cm): a high convex oval, flat below; cream-yellow wing cases with FIVE
# black stripes each; an orange pronotum and head spotted black; orange legs with black knees and feet.
@species
def colorado_beetle():
    b = Bug("colorado-beetle", .01, {"elytra": "#e6d07a", "black": "#141210", "pronotum": "#d8862a", "head": "#d07e28", "leg": "#d08a30",
                                     "ant": "#2a1e14", "eye": "#0c0a08", "suture": "#141210", "under": "#c8742a"},
            "The Colorado potato beetle (Leptinotarsa decemlineata), 1 cm long: a high convex oval, flat below; cream-yellow wing cases with "
            "five black stripes on each (ten lines); an orange pronotum with black spots (a V in the middle), an orange head with a black "
            "mark, short antennae dark at the tip; orange legs with black knees and feet." + TAIL,
            coats=[{"name": "Colorado beetle"}], legLen=.4, tris=(12000, 2800))
    y = .18
    b.trunk(body=[.18, y], head=[.32, y - .02], r=.12)
    b.head_at, b.head_r = [.37, .15, 0], .11
    b.elytra(hull(.17, -.47, .31, .27, y, shoulder=.8, peak=.45, tip=.3, hshoulder=.75, hpeak=.45, htip=.3), "@elytra", k=.016,
             suture="@suture", suture_r=.01, flat=.1, flat_color="@under", wet=.55)
    for j, (f, x0, x1) in enumerate(((.14, .14, -.44), (.34, .13, -.4), (.52, .12, -.37), (.7, .1, -.32), (.86, .06, -.24))):
        ang = math.degrees(math.asin(f))
        L = [b.on_sweep("elytra", x0 + (x1 - x0) * t / 10, ang) for t in range(11)]
        b.line(f"stripe{j}", L, .015, "@black", mirror=True)
    PR = ([.25, .19, 0], [.1, .11, .22])
    b.ell("pronotum", *PR, "@pronotum", k=.015, wet=.55)
    for i, (d, r) in enumerate((((.3, 1, .12), .03), ((.1, 1, .25), .028), ((.5, .7, .55), .025), ((-.2, .8, .6), .028), ((.3, .3, .9), .025))):
        b.spot(f"pronSpot{i}", b.on_ell(*PR, d), r, "@black", mirror=True)
    HD = ([.36, .15, 0], [.065, .065, .1])
    b.ell("head", *HD, "@head", k=.012, bone="head", wet=.5)
    b.spot("headSpot", b.on_ell(*HD, (.2, 1, 0)), .035, "@black", bone="head")
    b.eye([.38, .165, .075], [.025, .03, .025])
    b.antenna("club", [[.4, .16, .06], [.45, .18, .12], [.5, .17, .18], [.53, .14, .22]], .011, "@pronotum", n=11, club=5, cr=.017, cl=("@ant", .5), wave=8)
    b.legs(six((.22, .1, -.02), .11, (.07, .09, .09), [(.14, .16, .15), (.15, .17, .16), (.17, .18, .17)], [(.03, .024, .015)] * 3,
               extra=({"col": ("@leg", "@leg", "@black")},) * 3), speed=1.4, swing=12, lift=12)
    b.save()

# OIL BEETLE (Meloe proscarabaeus, a female 3 cm): a huge soft swollen ABDOMEN, segmented, blue-black and dull, with
# two short wing cases overlapping over its front only, gaping; a big head, a narrow pronotum; beaded antennae; long legs.
@species
def oil_beetle():
    b = Bug("oil-beetle", .03, {"body": "#1c2030", "abdomen": "#1a1e2c", "ring": "#0c0e14", "elytra": "#1e2440", "leg": "#161a26",
                                "ant": "#161a26", "eye": "#0a0a0c", "suture": "#0a0a0c"},
            "The black oil beetle (Meloe proscarabaeus), a female 3 cm long: a huge soft swollen abdomen, its segments ringed, blue-black and "
            "dull, with two short wing cases overlapping over its front only and gaping apart behind (it cannot fly); a big head on a "
            "narrow pronotum; beaded antennae; long legs. It oozes an oily, blistering fluid from its knees when touched." + TAIL,
            coats=[{"name": "black oil beetle"}, {"name": "violet oil beetle", "body": "#2a2042", "abdomen": "#261e3c", "elytra": "#30285a"}],
            legLen=.5, tris=(12000, 2800))
    y = .2
    b.trunk(body=[.18, y], head=[.27, y + .02], abdomen=[.06, y], r=.12)
    b.head_at, b.head_r = [.34, .23, 0], .13
    b.segments([(.1, .21, .14, .1), (-.06, .22, .21, .15), (-.25, .2, .2, .14), (-.42, .17, .12, .09), (-.5, .15, .05, .04)], "@abdomen", 7,
               ring="@ring", overlap=.45, k=.012, wet=.25)
    b.ell("elytron", [.05, .3, .055], [.13, .045, .085], "@elytra", rot=[0, -12, -6], k=.012, mirror=True, wet=.35)
    b.ell("pronotum", [.2, .25, 0], [.07, .06, .07], "@body", k=.015)
    b.ell("head", [.32, .23, 0], [.085, .085, .1], "@body", k=.015, bone="head")
    b.eye([.35, .26, .085], [.025, .035, .02])
    b.mandible([[.38, .18, .04], [.42, .17, .05], [.44, .16, .025], [.445, .16, .005]], .02, "@body")
    b.antenna("beads", [[.37, .27, .07], [.43, .31, .12], [.48, .32, .18], [.52, .3, .25]], .016, "@ant", n=11, wave=8)
    b.legs(six((.2, .12, .05), .16, (.06, .08, .1), [(.22, .24, .17), (.24, .27, .19), (.27, .3, .21)], [(.03, .022, .013)] * 3,
               yaws=(45, -5, -35)), speed=1.0, swing=12, lift=12)
    b.save()

# BARK BEETLE (the eight-toothed spruce bark beetle, Ips typographus, 5 mm): a hairy dark brown CYLINDER -- the
# pronotum a long hood hiding the head from above, rough in front; the wing cases ending in a steep hollow DECLIVITY
# rimmed with four teeth a side; short elbowed antennae with a round club; short legs.
@species
def bark_beetle():
    b = Bug("bark-beetle", .005, {"elytra": "#3e2616", "pronotum": "#2e1c12", "head": "#2a1a10", "leg": "#5a3a20", "ant": "#6a4626",
                                  "eye": "#0a0806", "suture": "#22140a", "tooth": "#2a1a10", "pit": "#22140a"},
            "The spruce bark beetle (Ips typographus), 5 mm long: a hairy, dark brown cylinder -- the pronotum a long hood hiding the head "
            "from above, rough with small bumps in front; the wing cases ending in a steep, hollow, shiny declivity rimmed with four teeth "
            "a side; short elbowed antennae with a round club; short legs. Coat: a young one, light brown." + TAIL,
            coats=[{"name": "mature"}, {"name": "young (light brown)", "elytra": "#7a5030", "pronotum": "#6a4428", "head": "#5e3c22"}],
            legLen=.35, tris=(10000, 2500))
    y = .2
    b.trunk(body=[.14, y], head=[.3, y - .02], r=.15)
    b.head_at, b.head_r = [.36, .16, 0], .12
    b.ell("pronotum", [.19, .22, 0], [.21, .16, .155], "@pronotum", k=.015, hair=.7, wet=.3)
    for i, (d, r) in enumerate((((.8, .55, 0), .022), ((.7, .6, .35), .02), ((.88, .4, .25), .02), ((.6, .78, .15), .018), ((.55, .7, .45), .018))):
        b.sphere(f"asperity{i}", b.on_ell([.19, .22, 0], [.21, .16, .155], d), r, "@pronotum", k=.006, mirror=d[2] > 0)
    b.ell("head", [.35, .16, 0], [.07, .08, .1], "@head", k=.012, bone="head", hair=.4)
    b.eye([.35, .17, .085], [.02, .04, .02])
    b.elytra(hull(.03, -.49, .155, .155, y + .015, shoulder=1.0, peak=.2, tip=.85, hshoulder=.95, hpeak=.3, htip=.85), "@elytra", k=.012,
             suture="@suture", suture_r=.008, striae=(4, "@pit", .008, .9), wet=.3, hair=.6)
    b.S("declivity", "ell", c=[-.56, .37, 0], r=[.13, .2, .13], k=.02, op="sub", color="@suture")
    for i, (x, yy, z) in enumerate(((-.37, .33, .05), (-.4, .32, .1), (-.43, .29, .135), (-.46, .24, .15))):
        b.horn(f"tooth{i}", [[x + .02, yy - .03, z * .9, .018], [x, yy, z, .014], [x - .02, yy + .025, z, 0]], "@tooth", mirror=True, sides=6)
    b.antenna("elbow", [[.38, .14, .07], [.42, .14, .13], [.46, .15, .17], [.48, .14, .19]], .01, "@ant", n=7, club=2, cr=.03, scape=.013, wave=6)
    b.legs(six((.2, .08, -.04), .12, (.08, .09, .09), [(.11, .12, .11), (.12, .13, .12), (.13, .14, .13)], [(.03, .025, .014)] * 3,
               extra=({"spines": 2},) * 3), speed=1.6, swing=12, lift=12)
    b.save()

# WOODWORM BEETLE (the common furniture beetle, Anobium punctatum, 4 mm): slender, cylindrical, mid-brown under fine
# pale hair; the pronotum a hood with a raised hump, the head tucked under it; the wing cases with rows of PITS;
# antennae with the last three segments long. Its grubs are the woodworm.
@species
def woodworm_beetle():
    b = Bug("woodworm-beetle", .004, {"elytra": "#6a4a2c", "pronotum": "#5e4026", "head": "#56391f", "leg": "#7a5a38", "ant": "#7a5a38",
                                      "eye": "#120c08", "suture": "#4a3018", "pit": "#3a2412"},
            "The common furniture beetle (Anobium punctatum), 4 mm long, whose grubs are the woodworm: slender and cylindrical, mid-brown "
            "under fine pale hair; the pronotum a hood with a raised hump, the head tucked under it; the wing cases with rows of small pits; "
            "antennae with the last three segments long; short legs folded close." + TAIL,
            coats=[{"name": "furniture beetle"}, {"name": "dark", "elytra": "#4a321c", "pronotum": "#42301a", "head": "#3e2a16"}], legLen=.35, tris=(10000, 2500))
    y = .17
    b.trunk(body=[.14, y], head=[.3, y - .03], r=.13)
    b.head_at, b.head_r = [.35, .13, 0], .1
    b.ell("pronotum", [.21, .19, 0], [.15, .145, .14], "@pronotum", k=.015, hair=.7)
    b.ell("hood", [.24, .29, 0], [.08, .06, .06], "@pronotum", k=.03, hair=.7)
    b.ell("head", [.34, .13, 0], [.06, .075, .085], "@head", k=.012, bone="head", hair=.5)
    b.eye([.35, .14, .075], [.025, .035, .022])
    b.elytra(hull(.08, -.49, .15, .14, y + .01, shoulder=1.0, peak=.3, tip=.5, hshoulder=.95, hpeak=.3, htip=.55), "@elytra", k=.01,
             suture="@suture", suture_r=.006, wet=.25, hair=.7)
    for j, f in enumerate((.2, .42, .62, .8)):   # rows of pits: beads of dark paint
        ang = math.degrees(math.asin(f))
        for i in range(9):
            b.spot(f"pit{j}_{i}", b.on_sweep("elytra", .04 - .48 * i / 8, ang), .011, "@pit", mirror=True)
    b.antenna("club", [[.37, .13, .06], [.42, .14, .12], [.47, .13, .18], [.52, .1, .24]], .009, "@ant", n=11, club=3, cr=.012, wave=6)
    b.legs(six((.2, .08, -.04), .1, (.07, .08, .08), [(.1, .11, .12), (.11, .12, .13), (.12, .13, .14)], [(.026, .02, .012)] * 3), speed=1.3, swing=11, lift=11)
    b.save()

# DIVING BEETLE (the great diving beetle, Dytiscus marginalis, 3.2 cm): a smooth streamlined oval, flattish, very glossy
# dark olive-black with a YELLOW RIM round pronotum and wing cases and a yellow band on the face; thread antennae; the
# hind legs long flattened OARS fringed with golden swimming hairs, the front and middle legs small.
@species
def diving_beetle():
    b = Bug("diving-beetle", .032, {"elytra": "#1e2416", "pronotum": "#20281a", "head": "#1e2618", "yellow": "#c89a2e", "leg": "#7a5e2a",
                                    "hair": "#c8a050", "ant": "#7a5e2a", "eye": "#101008", "suture": "#0e120a", "under": "#6a4e22"},
            "The great diving beetle (Dytiscus marginalis), 3.2 cm long: a smooth streamlined oval, flattish, very glossy dark olive-black "
            "with a yellow rim round the pronotum and the wing cases and a yellow band across the face; thread antennae; the hind legs long "
            "flattened OARS fringed with golden swimming hairs, the front and middle legs small and brown. A fierce hunter of ponds." + TAIL,
            coats=[{"name": "male"}, {"name": "olive", "elytra": "#2e3a1e", "pronotum": "#2e3a1e", "head": "#2a361c"}], legLen=.5, tris=(13000, 3000))
    y = .16
    b.trunk(body=[.14, y], head=[.32, y], r=.1)
    b.head_at, b.head_r = [.38, .15, 0], .13
    b.ell("belly", [-.06, .11, 0], [.4, .05, .24], "@under", k=.02)
    b.elytra(hull(.17, -.48, .27, .105, y, shoulder=.86, peak=.4, tip=.22, hshoulder=.8, hpeak=.35, htip=.3), "@elytra", k=.014,
             suture="@suture", suture_r=.005, wet=.9)
    b.line("elyRim", [b.on_sweep("elytra", .15 - .58 * t / 10, 84) + [.022 * (1 - .5 * t / 10)] for t in range(11)], .02, "@yellow", mirror=True)
    PR = ([.24, .165, 0], [.1, .07, .225])
    b.ell("pronotum", *PR, "@pronotum", k=.014, wet=.9)
    b.line("pronRim", [b.on_ell(*PR, (math.cos(math.radians(a)), .25, math.sin(math.radians(a)))) for a in (10, 45, 80, 120, 160)], .03, "@yellow", mirror=True)
    HD = ([.37, .15, 0], [.08, .055, .13])
    b.ell("head", *HD, "@head", k=.012, bone="head", wet=.8)
    b.line("faceBand", [b.on_ell(*HD, (1, .45, math.tan(math.radians(a)))) for a in (-40, -20, 0, 20, 40)], .025, "@yellow", bone="head")
    b.eye([.38, .155, .11], [.035, .035, .028])
    b.antenna("thread", [[.42, .16, .09], [.47, .18, .17], [.51, .17, .25], [.53, .15, .3]], .008, "@ant", n=11, wave=8)
    b.palp([[.44, .12, .04], [.48, .11, .06], [.5, .1, .065]], .01, "@ant")
    legs = six((.2, .1, -.02), .1, (.07, .09, .08), [(.11, .12, .1), (.14, .15, .13), (.2, .24, .3)], [(.025, .02, .012), (.025, .02, .012), (.045, .045, .03)],
               yaws=(50, 0, -60), rise=(20, 22, 8), yaw2=(15, 0, -15), yaw3=(10, 0, -10),
               extra=({}, {}, {"flat": .3, "fringe": (10, .07, "@hair"), "tarsi": 5}))
    legs[2]["ankle"][1] = .07; legs[2]["foot"][1] = .06
    b.legs(legs, speed=1.4, swing=14, lift=10)
    b.save()

# FIREFLY (the common eastern firefly, Photinus pyralis, 1.2 cm): long, soft and flattened; the pronotum a SHIELD over
# the head, yellow with a black centre and pink to each side; dark wing cases edged pale yellow; big eyes; the last
# segments of the abdomen the pale yellow-green LANTERN underneath.
@species
def firefly():
    b = Bug("firefly", .012, {"elytra": "#2a2826", "pale": "#d8c870", "shield": "#e2c35a", "pink": "#d8705e", "black": "#141210", "head": "#1e1c1a",
                              "abdomen": "#2a2624", "lantern": "#eaf2a0", "leg": "#2a2624", "ant": "#1e1c1a", "eye": "#141412", "suture": "#d8c870"},
            "The common eastern firefly (Photinus pyralis), 1.2 cm long: long, soft and flattened; the pronotum a broad SHIELD hiding the head "
            "from above, yellow with a black centre spot and a pink patch to each side; soft dark wing cases edged pale yellow at the sides "
            "and down the seam; big eyes; dark thread antennae; the last segments of the abdomen the pale yellow-green lantern underneath." + TAIL,
            coats=[{"name": "male"}], legLen=.4, tris=(12000, 2800))
    y = .14
    b.trunk(body=[.16, y], head=[.33, y - .02], abdomen=[-.1, y - .02], r=.1)
    b.head_at, b.head_r = [.38, .12, 0], .1
    b.ell("abdomen", [-.22, .11, 0], [.26, .045, .14], "@abdomen", k=.015, bone="abdomen")
    b.S("lantern", "ell", c=[-.4, .07, 0], r=[.1, .05, .15], k=0, kc=.01, color="@lantern", op="paint", bone="abdomen")
    b.elytra(hull(.17, -.4, .17, .065, y + .005, shoulder=.95, peak=.3, tip=.55, hshoulder=.8, hpeak=.4, htip=.6), "@elytra", k=.01,
             suture="@suture", suture_r=.01, wet=.3)
    b.line("elyEdge", [b.on_sweep("elytra", .16 - .55 * t / 10, 82) for t in range(11)], .02, "@pale", mirror=True)
    SH = ([.27, .155, 0], [.12, .045, .16])
    b.ell("shield", *SH, "@shield", k=.012, wet=.3)
    b.spot("shieldSpot", b.on_ell(*SH, (0, 1, 0)), .045, "@black", rr=[.045, .05, .03])
    b.spot("shieldPink", b.on_ell(*SH, (.05, .28, 1)), .04, "@pink", mirror=True)
    b.ell("head", [.37, .11, 0], [.05, .045, .065], "@head", k=.01, bone="head")
    b.eye([.38, .11, .055], [.035, .04, .035])
    b.antenna("thread", [[.41, .12, .04], [.46, .14, .1], [.51, .13, .17], [.55, .1, .23]], .01, "@ant", n=11, wave=8)
    b.legs(six((.2, .1, .0), .09, (.05, .06, .06), [(.13, .14, .13), (.14, .16, .14), (.16, .18, .16)], [(.025, .02, .012)] * 3), speed=1.4, swing=12, lift=12)
    b.save()

if __name__ == "__main__":
    names = sys.argv[1:] or list(SPECIES)
    for n in names: SPECIES[n]()
