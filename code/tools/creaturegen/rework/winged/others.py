# others.py (2026-11-21): the OTHER WINGED INSECTS on insectlib.py + wlib.py -- grasshopper, cricket, locust, mantis,
# stick-insect, mayfly, cicada, lacewing, damselfly. `python3 others.py [names]` (none: all) writes
# assets/creatures/others/<name>.json whole (NOT indexed: NEW.txt). Body lengths (x forward, y up, z left; head front
# to abdomen tip 1 long -- tails, antennae and wings reach past it; Bug(L) the metres).
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__file__))
from wlib import *

SPECIES = {}
def species(f): SPECIES[f.__name__.replace("_", "-")] = f; return f
TAIL = (" Written whole by code/tools/creaturegen/rework/winged/others.py on insectlib.py + wlib.py (jointed legs on a walking gait, "
        "antennae that wave; the wings at rest as the animal holds them, beating in the variant \"flying\").")

def base(name, L, colors, about, coats=None, variants=None, params=None, legLen=.35, tris=(14000, 3200)):
    return WBug(name, L, colors, about + TAIL, coats=coats, variants={**(variants or {}), "flying": {"params": {"fly": True}}},
                params={"fly": False, **(params or {})}, legLen=legLen, tris=tris)

# ---- the jumpers (Orthoptera) ----------------------------------------------------------------------------------------
TEGMEN = [[.05, .03], [.08, .25], [.09, .55], [.08, .82], [.05, .96], [.0, 1.0], [-.04, .96], [-.07, .8], [-.08, .5], [-.07, .2], [-.05, .05], [-.035, 0]]
TEGMEN_V = [([[.04, .04], [.06, .5], [.05, .9]], .012), ([[.0, .05], [.01, .5], [.01, .92]], .01), ([[-.03, .06], [-.04, .5], [-.03, .88]], .01)]
HINDFAN = [[.06, .03], [.12, .3], [.14, .6], [.12, .85], [.06, .98], [-.05, 1.0], [-.2, .95], [-.35, .82], [-.45, .62], [-.48, .4], [-.42, .2], [-.25, .06], [-.06, 0]]

def jumper(b, *, y, head, eye, pron, thorax, abd, ant, ant_kind="thread", ant_n=20, ant_r=.009, front, mid, hind, femur_r, legcol,
           teg_o, teg_s, teg_lead=(0, -.85, .5), teg_col="@tegmen", vein="@vein", fan=None, fan_col="@fan", knee="@knee",
           femur_col="@femur", spines=9, cerci=None):
    """a grasshopper / cricket / locust: a big vertical-faced head, a saddle pronotum, tegmina along the sides of the
    abdomen, two small pairs of legs and the great jumping hind pair (femur thick and long, tibia folded under it, spined)"""
    TH = thorax
    b.trunk(body=[TH[0][0], TH[0][1]], head=[head[0][0] - head[1][0] * .5, head[0][1]], abdomen=[abd[0][0], abd[0][1]], r=.08)
    b.head_at, b.head_r = head[0], .14
    b.ell("thorax", *TH, "@body", k=.025)
    b.ell("pronotum", *pron, "@pron", k=.02, wet=.3)
    b.ell("head", *head, "@head", k=.025, bone="head", wet=.3, rot=[0, 0, -12])
    b.eye(*eye)
    hx, hy, hr = head[0][0], head[0][1], head[1]
    b.mandible([[hx + hr[0] * .55, hy - hr[1] * .7, hr[2] * .4], [hx + hr[0] * .75, hy - hr[1] * .95, hr[2] * .3], [hx + hr[0] * .8, hy - hr[1] * 1.05, hr[2] * .05]], .02, "@mand", up=[0, 0, 1])
    b.palp([[hx + hr[0] * .6, hy - hr[1] * .8, hr[2] * .5], [hx + hr[0] * .85, hy - hr[1] * 1.0, hr[2] * .6], [hx + hr[0] * .9, hy - hr[1] * 1.2, hr[2] * .55]], .012, "@head")
    b.sweep("abdomen", abd, "@abdomen", bones=["abdomen"], k=.02, wet=.25)
    b.antenna(ant_kind, ant, ant_r, "@ant", n=ant_n, wave=10, speed=.7)
    legs = [front, mid, hind]
    b.legs(legs, speed=1.4, swing=8, lift=8)
    bulk_femur(b, 2, hind, femur_r, femur_col, aspect=1.45, tip=knee, tipAt=.88)
    # the tegmina: leathery forewings lying along the abdomen, their inner edges meeting on the back (roof-like)
    b.wingbones("wing", teg_o, deg=40, speed=7, spread=[0, 75, 0])
    span = rot_axis(rot_y([-1, 0, 0], -3), [0, 0, 1], -4)
    tp = Plane(teg_o, list(teg_lead), span, teg_s)
    clear_wing(b, "tegmen", tp, TEGMEN, teg_col, "wingL", veins=TEGMEN_V, vein_col=vein, rim=.01, thick=.004)
    if fan:   # (the hind wing: a fan folded away under the tegmen at rest -- drawn only spread, in flight)
        b.wingbones("fan", add(teg_o, [-.03, -.01, 0]), deg=50, speed=7, phase=.5)
        fp = Plane(add(teg_o, [-.03, -.01, 0]), [1, 0, 0], [0, .05, 1], fan)
        q = clear_wing(b, "fanWing", fp, flipx(HINDFAN) if False else [[p[1] * -.05 + p[0], p[1]] for p in HINDFAN], fan_col, "fanL", rim=.01, vein_col=vein)
        for s in b.shapes:
            if s["id"].startswith("fanWing"): s["when"] = "fly"
    if cerci: b.cerci(*cerci)
    return b

def hindleg(H, K, A, F, rf, rt, rta, spines=9, col=None, spine_len=.035):
    sp = dict(hip=H, knee=K, ankle=A, foot=F, rf=rf, rt=rt, rta=rta, spines=spines, spine_len=spine_len, tarsi=3, swing=4, lift=4)
    if col: sp["col"] = col
    return sp

# GRASSHOPPER (the common field grasshopper, Chorthippus brunneus, 2 cm): a big blunt head with a vertical face, large
# eyes and SHORT thread antennae; a saddle-shaped pronotum with pale keels down its sides; leathery forewings (tegmina)
# lying along the abdomen nearly to its tip; two small pairs of walking legs and the great JUMPING hind legs -- the femur
# long and thick, patterned, the knee dark, the spined tibia folded up under it. Green-and-brown (coats: green, brown,
# purple-flushed).
@species
def grasshopper():
    b = base("grasshopper", .02, {"body": "#6e8a3c", "pron": "#7a9440", "head": "#7a9640", "eye": "#6a5a3a", "mand": "#3a3020", "abdomen": "#8a8a4a",
                                  "ant": "#6a5a3a", "leg": "#7a8a44", "femur": "#7e9446", "knee": "#2a2218", "tegmen": "#8a8a58", "vein": "#5a5a32",
                                  "keel": "#d8d0a0", "fan": "#d8d8cc"},
             "A grasshopper -- the common field grasshopper (Chorthippus brunneus), 2 cm long: a big blunt head with a vertical face, large "
             "eyes and short thread antennae; a saddle-shaped pronotum with pale keels down its sides; leathery forewings (tegmina) lying "
             "along the abdomen nearly to its tip, the clear hind wings folded away under them; two small pairs of walking legs and the "
             "great jumping hind legs -- the femur long and thick, the knee dark, the spined tibia folded up under it. Coats: green, brown, "
             "purple-flushed.",
             coats=[{"name": "green"}, {"name": "brown", "body": "#7a5a34", "pron": "#8a6a3e", "head": "#8a6a3e", "abdomen": "#8a6a40", "femur": "#8a6a40",
                                        "leg": "#7a5a34", "tegmen": "#8a7050"},
                    {"name": "purple", "abdomen": "#8a4a5a", "tegmen": "#7a6a5a"}], legLen=.35)
    y = .15
    front = leg_spec([.28, .1, .045], 45, .12, .13, .1, .018, .013, .009, rise=30)
    mid = leg_spec([.2, .1, .05], -5, .13, .14, .1, .018, .013, .009, rise=30)
    hind = hindleg([.08, .11, .065], [-.36, .27, .13], [-.08, .035, .14], [-.17, .012, .16], .03, .018, .012)
    jumper(b, y=y, head=([.37, .18, 0], [.085, .1, .075]), eye=([.385, .22, .065], [.035, .05, .025]),
           pron=([.24, .19, 0], [.1, .09, .082]), thorax=([.18, .14, 0], [.12, .08, .075]),
           abd=[[.14, .15, 0, .07, 1.05], [-.05, .14, 0, .075, 1.05], [-.3, .13, 0, .06, 1.0], [-.47, .135, 0, .032, 1.0], [-.52, .14, 0, .012, 1.0]],
           ant=[[.43, .23, .035], [.5, .28, .06], [.6, .31, .09], [.68, .31, .11]], front=front, mid=mid, hind=hind,
           femur_r=[(0, .04), (.12, .06), (.35, .06), (.65, .045), (.88, .03), (1.0, .024)], legcol="@leg",
           teg_o=[.17, .2, .05], teg_s=.58, fan=.5)
    b.line("keel", [[.32, .25, .06], [.24, .26, .075], [.15, .25, .065]], .012, "@keel", mirror=True)
    b.save()

# CRICKET (the field cricket, Gryllus campestris, 2.3 cm): stout and GLOSSY BLACK; a big round head with very LONG
# thread antennae (longer than the body); a broad box of a pronotum; the forewings lying FLAT on the back, folded down
# at the sides, their bases yellow; two long cerci at the tail (and the female's long needle ovipositor); the hind
# femora thick, red beneath.
@species
def cricket():
    b = base("cricket", .023, {"body": "#141210", "pron": "#16140f", "head": "#121010", "eye": "#3a2a1a", "mand": "#2a1e14", "abdomen": "#1a1614",
                               "ant": "#1e1a16", "leg": "#1a1614", "femur": "#1e1814", "knee": "#100c0a", "tegmen": "#2a2018", "vein": "#120e0a",
                               "base": "#c8a032", "cercus": "#2a2218", "red": "#7a2a18"},
             "A cricket -- the field cricket (Gryllus campestris), 2.3 cm long: stout and glossy black; a big round head with very long "
             "thread antennae, longer than the body; a broad box of a pronotum; the forewings lying flat on the back and folded down at the "
             "sides, their bases yellow, the male's veined into a singing file; two long cerci at the tail (and the female's long needle "
             "ovipositor -- the variant); thick hind femora, red beneath. Coat: the house cricket (Acheta domesticus, straw-brown).",
             coats=[{"name": "field cricket"}, {"name": "house cricket", "body": "#a07a44", "pron": "#8a6a3a", "head": "#9a7440", "abdomen": "#8a6a3e",
                                                "leg": "#b08a54", "femur": "#b08a54", "tegmen": "#a88450", "vein": "#6a4a2a", "base": "#c8a86a", "ant": "#8a6a40"}],
             variants={"female": {"params": {"female": True}}}, params={"female": False}, legLen=.3)
    front = leg_spec([.27, .09, .05], 45, .12, .12, .1, .022, .016, .01, rise=30)
    mid = leg_spec([.19, .09, .06], -5, .13, .13, .1, .022, .016, .01, rise=30)
    hind = hindleg([.07, .1, .075], [-.28, .25, .14], [-.05, .035, .15], [-.13, .012, .17], .034, .02, .013, spines=7)
    jumper(b, y=.14, head=([.36, .17, 0], [.1, .11, .1]), eye=([.38, .22, .08], [.03, .04, .025]),
           pron=([.22, .18, 0], [.09, .085, .1]), thorax=([.18, .13, 0], [.12, .08, .09]),
           abd=[[.13, .14, 0, .085, .95], [-.05, .14, 0, .1, .9], [-.3, .13, 0, .085, .9], [-.45, .13, 0, .045, .9], [-.5, .13, 0, .015, .9]],
           ant=[[.44, .2, .045], [.6, .27, .13], [.85, .3, .3], [1.15, .25, .5]], ant_n=40, ant_r=.008, front=front, mid=mid, hind=hind,
           femur_r=[(0, .045), (.12, .065), (.35, .062), (.65, .045), (.88, .03), (1.0, .025)], legcol="@leg",
           teg_o=[.16, .22, .015], teg_s=.5, teg_lead=(0, -.5, 1),
           cerci=([[-.47, .15, .03], [-.6, .17, .06], [-.75, .19, .1]], .012, "@cercus"))
    b.sheet("tegBase", Plane([.16, .22, .015], [0, -.5, 1], rot_axis(rot_y([-1, 0, 0], -3), [0, 0, 1], -4), .5),
            [[.06, .02], [.08, .14], [-.07, .16], [-.05, .02]], "@base", "wingL", lift=.0035)
    q = b.horn("ovipositor", [[-.46, .14, 0, .015], [-.6, .15, 0, .012], [-.8, .16, 0, .01], [-.92, .165, 0, .008], [-.95, .165, 0, 0]], "@cercus", bone="abdomen", mirror=False, sides=6)
    q["when"] = "female"
    b.spot("redF", [-.1, .17, .14], None, "@red", rr=[.15, .04, .05], bone="femur2L", mirror=True) if False else None
    b.save()

# LOCUST (the desert locust, Schistocerca gregaria, 5.5 cm): the swarming grasshopper -- long, the pronotum a saddle
# with a keel, SHORT antennae, striped eyes; the tegmina LONG, reaching well past the abdomen and the hind knees,
# pale and spotted brown; the hind legs long and powerful. A swarming adult is bright YELLOW (coats: the young pink
# adult of the swarm, the solitary sandy-grey phase).
@species
def locust():
    b = base("locust", .055, {"body": "#d8b430", "pron": "#d8b034", "head": "#dcb838", "eye": "#8a6a3a", "mand": "#3a2a14", "abdomen": "#d8b434",
                              "ant": "#c8a030", "leg": "#d0aa34", "femur": "#d8b23a", "knee": "#3a2e1a", "tegmen": "#d8c48a", "vein": "#8a6a3a",
                              "spot": "#6a4a2a", "stripe": "#7a5a2a", "fan": "#e0dcc8"},
             "A locust -- the desert locust (Schistocerca gregaria), 5.5 cm long: the swarming grasshopper; long-bodied, the pronotum a "
             "saddle with a keel, short antennae, striped eyes; the tegmina long, reaching well past the abdomen and the hind knees, pale and "
             "spotted brown; the hind legs long and powerful, the tibia spined. A swarming adult is bright yellow. Coats: the young pink adult "
             "of the swarm, the solitary sandy-grey phase.",
             coats=[{"name": "gregarious (yellow)"}, {"name": "immature (pink)", "body": "#c86a6a", "pron": "#c06060", "head": "#c86e6a", "abdomen": "#c26a66",
                                                      "leg": "#c87070", "femur": "#c87070", "tegmen": "#c8a08a"},
                    {"name": "solitary (sandy)", "body": "#a8946a", "pron": "#9a8660", "head": "#a8946a", "abdomen": "#a8946a", "leg": "#a08a62",
                     "femur": "#a8946a", "tegmen": "#b8a888"}], legLen=.3)
    front = leg_spec([.29, .09, .04], 45, .11, .12, .09, .016, .012, .008, rise=30)
    mid = leg_spec([.22, .09, .045], -5, .12, .13, .09, .016, .012, .008, rise=30)
    hind = hindleg([.1, .1, .055], [-.33, .25, .11], [-.06, .03, .12], [-.14, .01, .14], .026, .015, .01, spines=10, spine_len=.025)
    jumper(b, y=.13, head=([.4, .16, 0], [.07, .085, .06]), eye=([.41, .2, .052], [.03, .045, .02]),
           pron=([.28, .17, 0], [.1, .075, .065]), thorax=([.22, .12, 0], [.12, .065, .06]),
           abd=[[.16, .13, 0, .055, 1.05], [-.05, .12, 0, .06, 1.05], [-.3, .115, 0, .05, 1.0], [-.48, .115, 0, .028, 1.0], [-.53, .12, 0, .012, 1.0]],
           ant=[[.45, .2, .03], [.52, .25, .05], [.6, .28, .08], [.67, .28, .1]], ant_n=22, front=front, mid=mid, hind=hind,
           femur_r=[(0, .034), (.12, .048), (.35, .046), (.65, .034), (.88, .023), (1.0, .018)], legcol="@leg",
           teg_o=[.21, .18, .04], teg_s=.85, fan=.7)
    for i in range(7):   # the tegmen's brown spots
        t = .3 + .09 * i
        p = [(.02 if i % 2 else -.03), t]
        b.sheet(f"tegSpot{i}", Plane([.21, .18, .04], [0, -.85, .5], rot_axis(rot_y([-1, 0, 0], -3), [0, 0, 1], -4), .85),
                ellipse(p, .025, .02, 10), "@spot", "wingL", lift=.0045)
    b.line("keel", [[.37, .245, 0], [.28, .25, 0], [.19, .24, 0]], .01, "@stripe")
    for i, yy in enumerate((.18, .21)):
        b.line(f"eyeStripe{i}", [[.43, yy, .045], [.4, yy + .005, .058], [.37, yy, .052]], .006, "@stripe", bone="head", mirror=True)
    b.save()

# MANTIS (the praying mantis, Mantis religiosa, 7 cm): long and green; the PROTHORAX a long neck raised up in front,
# carrying a small free-turning TRIANGULAR head with big eyes at its corners and thin antennae; the RAPTORIAL forelegs
# -- long coxae, femora armed beneath with spines, the spined tibiae folded back against them like a jack-knife -- held
# up before the face in prayer; two pairs of long thin walking legs; green tegmina flat over a broad abdomen. The fore
# coxa's inner face with a black eye-spot ringed white. Coat: brown.
@species
def mantis():
    b = base("mantis", .065, {"body": "#7aa03a", "head": "#8aae44", "eye": "#b8b468", "mand": "#5a6a2a", "abdomen": "#7a9c3a", "ant": "#7a8a3a",
                              "leg": "#86a840", "tegmen": "#7ea83e", "vein": "#5a8030", "spine": "#3a3a20", "black": "#141410", "white": "#f0f0e0"},
             "A mantis -- the praying mantis (Mantis religiosa), 7 cm long: long and green; the prothorax a long neck raised up in front, "
             "carrying a small free-turning triangular head with big eyes at its corners and thin antennae; the raptorial forelegs -- long "
             "coxae, the femora armed beneath with spines, the spined tibiae folded back against them like jack-knives -- held up before the "
             "face as if in prayer; two pairs of long thin walking legs; green tegmina lying flat over a broad abdomen. On the inner face of "
             "each fore coxa a black eye-spot ringed white. Coat: brown.",
             coats=[{"name": "green"}, {"name": "brown", "body": "#8a6a42", "head": "#9a7a4a", "abdomen": "#8a6a44", "leg": "#9a7a4c", "tegmen": "#9a7a4c",
                                        "vein": "#6a4a2a", "eye": "#a89060"}], legLen=.3, tris=(16000, 3600))
    y = .2
    b.trunk(body=[.03, y], head=[.39, .44], abdomen=[-.05, y], r=.06, head_yaw=18)
    b.head_at, b.head_r = [.42, .45, 0], .12
    b.ell("meso", [.02, y, 0], [.1, .045, .045], "@body", k=.02)
    b.sweep("prothorax", [[.06, .205, 0, .03, 1.1], [.2, .29, 0, .026, 1.1], [.3, .35, 0, .036, 1.0], [.36, .4, 0, .03, 1.0], [.38, .42, 0, .02, 1.0]], "@body", k=.012)
    b.sweep("abdomen", [[.0, .2, 0, .045, .8], [-.15, .19, 0, .08, .7], [-.35, .17, 0, .075, .7], [-.52, .15, 0, .04, .75], [-.58, .15, 0, .012, .8]], "@abdomen", bones=["abdomen"], k=.015)
    # the triangular head: wide at the eyes, narrowing to the mouth below
    b.ell("head", [.42, .45, 0], [.035, .045, .06], "@head", k=.012, bone="head")
    b.ell("face", [.445, .41, 0], [.025, .04, .03], "@head", k=.012, bone="head")
    b.eye([.42, .475, .055], [.03, .035, .028])
    b.ocelli([[.435, .485, 0], [.43, .48, .012]], .006)
    b.mandible([[.455, .38, .01], [.465, .365, .008], [.465, .355, .0]], .008, "@mand", up=[0, 0, 1])
    b.antenna("thread", [[.445, .47, .015], [.55, .55, .04], [.7, .6, .08], [.82, .6, .11]], .006, "@ant", n=30, wave=10)
    # raptorial forelegs: coxa (on the body), femur up and forward, tibia folded back under it
    for side_c in (1,):
        b.tube("coxa", [[.31, .35, .03, .02], [.34, .27, .045, .02], [.37, .2, .055, .016]], "@leg", k=.004, mirror=True)
        b.spot("coxaRing", [.335, .28, .03], None, "@white", rr=[.018, .022, .02], mirror=True)
        b.spot("coxaSpot", [.335, .28, .03], None, "@black", rr=[.01, .014, .016], mirror=True)
    H, K, A, F = [.37, .2, .055], [.47, .37, .065], [.395, .23, .065], [.43, .18, .07]
    rapt = dict(hip=H, knee=K, ankle=A, foot=F, rf=.02, rt=.013, rta=.007, tarsi=4, swing=2, lift=3, spines=6, spine_len=.022, spinecol="@spine", coxa=0)
    mid = leg_spec([.06, .17, .04], 35, .24, .26, .14, .011, .008, .005, rise=40)
    hind = leg_spec([.0, .17, .04], -45, .3, .33, .18, .011, .008, .005, rise=38)
    b.legs([rapt, mid, hind], speed=1.0, swing=8, lift=8)
    for j in range(7):   # the femur's spines beneath (its front edge)
        t = .25 + .65 * j / 6; p = lerp(H, K, t)
        d = nrm(sub(K, H)); dn = nrm([d[1], -d[0], 0]); dn = mul(dn, -1) if dn[1] > 0 else dn
        dn = nrm(add(dn, [.0, .0, 0]))
        b.horn(f"femSpine{j}", [p + [.006], add(p, dn, .025 + .01 * (j % 2)) + [0]], "@spine", bone="femur0L", mirror=True, sides=4)
    # the tegmina: flat over the abdomen, green, the costa pale
    o = [.03, .25, .03]
    b.wingbones("wing", o, deg=40, speed=6, spread=[0, 75, 0])
    span = rot_axis(rot_y([-1, 0, 0], -3), [0, 0, 1], -5)
    tp = Plane(o, [0, -.35, 1], span, .55)
    clear_wing(b, "tegmen", tp, [[.05, .03], [.09, .3], [.1, .6], [.08, .85], [.04, .97], [-.01, 1.0], [-.05, .95], [-.08, .75], [-.09, .45], [-.08, .2], [-.05, .05], [-.035, 0]],
               "@tegmen", "wingL", veins=[([[.06, .04], [.09, .5], [.07, .9]], .016), ([[.0, .05], [.01, .5], [.0, .92]], .01)], vein_col="@vein", rim=.008, thick=.004)
    b.save()

# STICK-INSECT (the Indian stick insect, Carausius morosus, 8.5 cm): a TWIG -- a long, thin, round body of segments
# with little knobs at the joints, no wings; a small head with short beaded antennae; the long thin FORELEGS stretched
# straight out ahead alongside the antennae (the twig's tip), the four others thin and splayed. Brown or green.
@species
def stick_insect():
    b = base("stick-insect", .085, {"body": "#6a5a3a", "head": "#6e5e3e", "eye": "#3a2a1a", "ant": "#5a4a2e", "leg": "#6a5a38", "abdomen": "#6a5a3a",
                                    "node": "#4e4228", "red": "#a8382a"},
             "A stick-insect -- the Indian stick insect (Carausius morosus), 8.5 cm long: a twig; a long, thin, round body of segments with "
             "little knobs at the joints, no wings; a small head with short beaded antennae; the long thin forelegs stretched straight out "
             "ahead alongside the antennae, the four others thin and splayed; red at the base of the forelegs. Coats: brown, green.",
             coats=[{"name": "brown"}, {"name": "green", "body": "#6a8a3c", "head": "#6e8e40", "leg": "#6a8a3c", "abdomen": "#6a8a3c", "node": "#4e6a2e", "ant": "#5a7a34"}],
             legLen=.25, tris=(12000, 3000))
    y = .085
    b.trunk(body=[.25, y], head=[.43, y], abdomen=[.0, y], r=.03, head_yaw=3, breathe=.5)
    b.head_at, b.head_r = [.46, y, 0], .06
    b.sweep("thorax", [[.42, y, 0, .018, 1.0], [.3, y, 0, .016, 1.0], [.12, y, 0, .018, 1.0], [.0, y + .002, 0, .019, 1.0]], "@body", k=.006)
    b.sweep("abdomen", [[.02, y + .002, 0, .019, 1.0], [-.2, y + .004, 0, .018, 1.0], [-.4, y + .006, 0, .015, 1.0], [-.52, y + .01, 0, .01, 1.0], [-.56, y + .014, 0, .004, 1.0]],
            "@abdomen", bones=["abdomen"], k=.006)
    for i, x in enumerate((.32, .12, -.06, -.14, -.22, -.3, -.38, -.46)):
        b.band(f"node{i}", x + .004, x - .004, y, .022, .022, "@node", kc=.003, bone="abdomen" if x < .01 else "body")
    b.ell("head", [.46, y + .003, 0], [.04, .02, .018], "@head", k=.008, bone="head")
    b.eye([.47, y + .01, .014], [.008, .008, .006])
    b.antenna("beads", [[.495, y + .006, .006], [.56, y + .008, .012], [.62, y + .008, .016]], .005, "@ant", n=14, wave=4, speed=.4)
    fore = dict(hip=[.4, y - .01, .012], knee=[.58, y + .004, .02], ankle=[.75, y + .006, .02], foot=[.8, y + .004, .018],
                rf=.007, rt=.006, rta=.004, tarsi=5, swing=2, lift=2, coxa=.01)
    mid = leg_spec([.2, y - .01, .012], 20, .2, .22, .08, .007, .006, .004, rise=30)
    hind = leg_spec([.04, y - .01, .012], -40, .23, .26, .09, .007, .006, .004, rise=30)
    b.legs([fore, mid, hind], speed=.8, swing=8, lift=8)
    b.spot("redBase", [.4, y - .01, .014], None, "@red", rr=[.02, .01, .01], mirror=True)
    b.save()

# ---- clear-winged ones -----------------------------------------------------------------------------------------------
# MAYFLY (the green drake, Ephemera danica, 2 cm, its tails 3 cm): a dainty, short-lived fly of rivers; big dark eyes,
# tiny bristle antennae; the WINGS held UPRIGHT together over the back like a sail -- the forewing a big veined
# triangle, cream-tinted and spotted dark, the hindwing small; a slender cream abdomen curving up, dark-marked at the
# end, with THREE long tails; the forelegs long and held forward.
@species
def mayfly():
    b = base("mayfly", .02, {"body": "#6a5034", "head": "#5a4430", "eye": "#1c1814", "abdomen": "#e8dcb4", "mark": "#5a4028", "ant": "#4a3a28",
                             "leg": "#8a7454", "wing": "#d8d2b8", "vein": "#4a3e2c", "blot": "#3e3428", "tail": "#4a3e30"},
             "A mayfly -- the green drake (Ephemera danica), 2 cm long with three tails half as long again: a dainty, short-lived fly of "
             "rivers; big dark eyes, tiny bristle antennae; the wings held upright together over the back like a sail -- the forewing a big "
             "veined triangle, cream-tinted with dark spots, the hindwing small; a slender cream abdomen curving up, dark-marked toward its "
             "end, with three long tails; the long forelegs held forward.", legLen=.3)
    y = .15
    b.trunk(body=[.2, y], head=[.32, y], abdomen=[.08, y], r=.05)
    b.head_at, b.head_r = [.36, .16, 0], .1
    b.ell("thorax", [.19, .165, 0], [.12, .075, .06], "@body", k=.02, wet=.3)
    b.ell("head", [.35, .16, 0], [.04, .05, .05], "@head", k=.012, bone="head")
    b.eye([.35, .18, .035], [.035, .04, .03])
    b.antenna("bristle", [[.39, .19, .015], [.43, .21, .025], [.47, .22, .03]], .006, "@ant", n=6, wave=6)
    b.sweep("abdomen", [[.1, .155, 0, .04, 1.0], [-.05, .155, 0, .045, 1.0], [-.25, .175, 0, .036, 1.0], [-.42, .22, 0, .026, 1.0], [-.5, .26, 0, .015, 1.0]],
            "@abdomen", bones=["abdomen"], k=.012, bands=[[.55, .62, "@mark"], [.7, .77, "@mark"], [.84, 1.0, "@mark"]])
    for i, z in enumerate((.012, 0)):
        b.horn(f"tail{i}", [[-.49, .255, z * .5, .008], [-.7, .38, z * 2 + .02 * (1 - i), .006], [-1.0, .5, z * 4 + .05 * (1 - i), .005], [-1.3, .54, z * 6 + .08 * (1 - i), .004],
                            [-1.45, .53, z * 7 + .09 * (1 - i), 0]], "@tail", bone="abdomen", mirror=bool(z), sides=4)
    fore = dict(hip=[.27, .11, .03], knee=[.36, .14, .07], ankle=[.48, .17, .09], foot=[.6, .17, .1], rf=.01, rt=.008, rta=.006, swing=3, lift=3)
    mid = leg_spec([.2, .11, .035], 0, .12, .13, .1, .01, .008, .006, rise=35)
    hind = leg_spec([.13, .11, .035], -40, .13, .14, .11, .01, .008, .006, rise=35)
    b.legs([fore, mid, hind], speed=1.2, swing=8, lift=8)
    # wings upright: the left sheet's face outward (x flipped), pressed against the right's
    o = [.2, .21, .012]
    b.wingbones("wing", o, deg=40, speed=6)
    up = nrm([-.35, 1, 0]); fwd = [1, .35, 0]
    fp = Plane(o, mul(fwd, -1), up, .85)
    FW = [[.06, .04], [.18, .3], [.3, .6], [.38, .85], [.4, 1.0], [.3, .99], [.1, .9], [-.1, .75], [-.25, .5], [-.3, .3], [-.2, .12], [-.08, .03], [-.035, 0]]
    FV = [([[.05, .05], [.2, .35], [.32, .65], [.39, .95]], .014), ([[.03, .08], [.12, .4], [.2, .7], [.22, .95]], .009),
          ([[0, .1], [.0, .45], [.0, .8]], .009), ([[-.04, .1], [-.12, .4], [-.15, .6]], .009), ([[-.06, .08], [-.2, .3], [-.28, .4]], .009)]
    clear_wing(b, "foreWing", fp, flipx(FW), "@wing", "wingL", veins=flip_veins(FV), vein_col="@vein", rim=.01)
    for i, (p, r) in enumerate((([.1, .55], .035), ([.0, .38], .03), ([.2, .72], .03), ([-.1, .55], .025))):
        b.sheet(f"blot{i}", fp, ellipse([-p[0], p[1]], r, r * .8, 10), "@blot", "wingL", lift=.0018)
    hp = Plane(add(o, [-.08, -.02, -.004]), mul(fwd, -1), nrm([-.8, 1, 0]), .3)
    clear_wing(b, "hindWing", hp, flipx([[.04, .03], [.15, .4], [.2, .8], [.1, 1.0], [-.1, .9], [-.2, .5], [-.12, .15], [-.035, 0]]), "@wing", "wingL", vein_col="@vein", rim=.02)
    b.save()

# CICADA (the great cicada of the south, Lyristes plebejus, 3.5 cm, its wings 4.5 cm): a stout BROAD-HEADED bug -- the
# head as wide as the thorax, the eyes bulging at its corners, three ocelli, tiny bristle antennae, the ridged face
# (the swollen clypeus) and the beak beneath; a broad thorax black marked ochre-orange; a short tapering abdomen; and
# the great CLEAR WINGS, longer than the body, held ROOF-LIKE over it, their veins green-brown, the cells near the tip
# long and narrow.
@species
def cicada():
    b = base("cicada", .035, {"body": "#1e1a14", "head": "#26201a", "eye": "#5a4a32", "mark": "#c8822a", "abdomen": "#2a2218", "ring": "#8a6a3a",
                              "ant": "#2a2218", "leg": "#5a4a2e", "wing": "#80867c", "vein": "#24401a", "rostrum": "#3a2e20", "face": "#3a2e22"},
             "A cicada -- the great cicada (Lyristes plebejus), 3.5 cm long with wings of 4.5 cm: a stout broad-headed bug, the head as wide "
             "as the thorax, the eyes bulging at its corners, three ocelli on the crown, tiny bristle antennae, the ridged swollen face and a "
             "sucking beak beneath; a broad thorax, black marked ochre-orange; a short tapering abdomen ringed brown; and the great clear "
             "wings, longer than the body, held in a shallow roof over it, smoky-glassy, their strong veins green. Coat: the manna cicada (Cicada orni, grey-brown, "
             "the wings dotted).",
             coats=[{"name": "great cicada"}, {"name": "manna cicada", "body": "#6a6050", "head": "#6a6050", "abdomen": "#5a5244", "mark": "#a8986a", "vein": "#6a5a40"}],
             legLen=.25, tris=(15000, 3400))
    y = .17
    b.trunk(body=[.2, y], head=[.35, y], abdomen=[.03, y], r=.08)
    b.head_at, b.head_r = [.38, .18, 0], .16
    b.ell("head", [.37, .19, 0], [.055, .065, .14], "@head", k=.02, bone="head", wet=.3)
    b.ell("face", [.42, .15, 0], [.045, .07, .055], "@face", k=.02, bone="head", wet=.3)
    for i in range(4): b.band(f"faceRidge{i}", .46, .38, .12 + .025 * i, .006, .06, "@body", kc=.003, bone="head")
    b.eye([.37, .2, .13], [.04, .045, .045])
    b.ocelli([[.36, .255, 0], [.345, .25, .025]], .01)
    b.antenna("bristle", [[.41, .2, .075], [.44, .21, .095], [.47, .2, .11]], .007, "@ant", n=6, wave=4)
    b.rostrum([[.43, .09, 0], [.38, .06, 0], [.25, .05, 0], [.15, .06, 0]], .015, "@rostrum")
    b.ell("pronotum", [.27, .2, 0], [.08, .085, .15], "@body", k=.025, wet=.3)
    b.ell("mesonotum", [.13, .21, 0], [.11, .09, .125], "@body", k=.025, wet=.3)
    b.line("collar", [[.32, .22, .13], [.34, .25, .07], [.35, .26, 0]], .012, "@mark", mirror=True)
    b.line("mesoW", [[.2, .29, .02], [.15, .29, .06], [.08, .27, .05], [.04, .25, .02]], .012, "@mark", mirror=True)
    b.spot("cruciform", [.03, .27, 0], None, "@mark", rr=[.03, .02, .04])
    b.sweep("abdomen", [[.05, .18, 0, .12, .95], [-.1, .17, 0, .13, .9], [-.28, .15, 0, .1, .9], [-.42, .13, 0, .05, .9], [-.47, .13, 0, .015, .9]], "@abdomen",
            bones=["abdomen"], k=.02, bands=[[.15, .19, "@ring"], [.33, .37, "@ring"], [.51, .55, "@ring"], [.68, .72, "@ring"]])
    legs = six((.28, .2, .12), .11, (.06, .07, .07), [(.12, .12, .08), (.12, .13, .08), (.13, .15, .09)], [(.03, .02, .012), (.025, .018, .011), (.025, .018, .011)],
               yaws=(45, -5, -40), rise=(30, 32, 32), extra=({"spines": 2, "spine_len": .03}, {}, {"spines": 3, "spine_len": .025}))
    b.legs(legs, speed=1.2, swing=10, lift=10)
    o = [.15, .27, .09]
    b.wingbones("wing", o, deg=45, speed=8, spread=[0, 70, 0])
    b.wingbones("hwing", add(o, [-.07, -.02, -.01]), deg=45, speed=8, phase=.4, spread=[0, 60, 0])
    span = rot_axis(rot_y([-1, 0, 0], 15), [0, 0, 1], 7)   # (a shallow roof, the wings splayed so the body shows between)
    fp = Plane(o, rot_y([0, -.32, 1], 15), span, 1.08)
    FW = [[.05, .03], [.11, .3], [.13, .6], [.12, .82], [.08, .95], [.02, 1.0], [-.06, .98], [-.13, .88], [-.17, .7], [-.18, .5], [-.16, .3], [-.11, .12], [-.06, .04], [-.035, 0]]
    FV = [([[.06, .04], [.11, .3], [.12, .55]], .02), ([[.02, .06], [.06, .3], [.07, .55], [.06, .62]], .012),
          ([[.07, .55], [.0, .58], [-.08, .56], [-.13, .52]], .012), ([[-.02, .1], [-.05, .3], [-.08, .52]], .011),
          ([[.06, .62], [.09, .8], [.06, .96]], .009), ([[.03, .6], [.03, .8], [.0, .98]], .009), ([[-.02, .58], [-.04, .8], [-.07, .96]], .009),
          ([[-.08, .56], [-.12, .75], [-.14, .86]], .009), ([[-.13, .52], [-.17, .65]], .009), ([[-.06, .05], [-.13, .2], [-.16, .35]], .009)]
    clear_wing(b, "foreWing", fp, FW, "@wing", "wingL", veins=FV, vein_col="@vein", rim=.012, chord=.9, vscale=1.7)
    hp = Plane(add(o, [-.07, -.02, -.01]), rot_y([0, -.32, 1], 18), rot_y(span, 3), .6)
    clear_wing(b, "hindWing", hp, [[.04, .03], [.1, .35], [.1, .7], [.05, .95], [-.05, 1.0], [-.15, .85], [-.2, .55], [-.18, .25], [-.1, .06], [-.035, 0]], "@wing", "hwingL",
               veins=[([[.05, .04], [.09, .4], [.08, .8]], .014), ([[0, .05], [-.02, .5], [-.03, .9]], .009)], vein_col="@vein", rim=.014, chord=.9, vscale=1.7)
    b.save()

# LACEWING (the common green lacewing, Chrysoperla carnea, 1 cm, its wings 1.5 cm): delicate and pale GREEN, with
# shining GOLDEN eyes; long thread antennae; four big clear wings, each a fine NET of green veins, held steeply ROOF-
# like over the slender body and reaching far beyond it; thin pale legs.
@species
def lacewing():
    b = base("lacewing", .011, {"body": "#9ac85a", "head": "#a8d066", "eye": "#d8a82a", "abdomen": "#a4cc62", "stripe": "#e8f0b0", "ant": "#a8b878",
                                "leg": "#b8d888", "wing": "#d6e2d0", "vein": "#7aa84a"},
             "A lacewing -- the common green lacewing (Chrysoperla carnea), 1 cm long with wings of 1.5 cm: delicate and pale green, with "
             "shining golden eyes and a pale stripe down its back; long thread antennae; four big clear wings, each a fine net of green veins, "
             "held steeply roof-like over the slender body and reaching far beyond it; thin pale legs. Coat: autumn (flushed brownish).",
             coats=[{"name": "green"}, {"name": "autumn", "body": "#b8a870", "abdomen": "#c0a878", "head": "#b8a870"}], legLen=.35)
    y = .17
    b.trunk(body=[.2, y], head=[.36, y], abdomen=[.06, y], r=.05)
    b.head_at, b.head_r = [.4, .17, 0], .12
    b.ell("thorax", [.2, .18, 0], [.13, .075, .065], "@body", k=.02)
    b.ell("head", [.39, .17, 0], [.05, .05, .055], "@head", k=.015, bone="head")
    b.eye([.395, .18, .05], [.035, .04, .03])
    b.antenna("thread", [[.43, .2, .02], [.6, .3, .07], [.85, .38, .14], [1.1, .4, .2]], .006, "@ant", n=40, wave=8)
    b.sweep("abdomen", [[.08, .17, 0, .045, 1.0], [-.1, .16, 0, .05, 1.0], [-.32, .15, 0, .04, 1.0], [-.47, .14, 0, .022, 1.0], [-.5, .14, 0, .01, 1.0]], "@abdomen", bones=["abdomen"], k=.012)
    b.line("stripe", [[.42, .215, 0], [.2, .26, 0], [-.3, .2, 0]], .012, "@stripe")
    legs = six((.27, .2, .13), .12, .03, [(.14, .15, .1), (.15, .16, .11), (.17, .19, .12)], [(.012, .009, .006)] * 3, yaws=(45, -5, -40), rise=(35, 36, 36))
    b.legs(legs, speed=1.4, swing=10, lift=10)
    o = [.18, .23, .04]
    b.wingbones("wing", o, deg=45, speed=6, spread=[0, 75, 0])
    b.wingbones("hwing", add(o, [-.05, -.01, -.005]), deg=45, speed=6, phase=.6, spread=[0, 70, 0])
    W = [[.05, .03], [.12, .25], [.16, .5], [.16, .75], [.12, .92], [.05, 1.0], [-.04, .99], [-.12, .9], [-.18, .72], [-.2, .5], [-.18, .28], [-.12, .1], [-.035, 0]]
    V = [([[.06, .04], [.13, .3], [.15, .6], [.14, .8]], .014), ([[.02, .06], [.07, .4], [.08, .75], [.05, .97]], .01), ([[-.02, .08], [-.04, .45], [-.06, .8]], .01),
         ([[-.06, .1], [-.13, .4], [-.17, .6]], .009)]
    for k in range(9):   # the cross-veins: rungs of the net
        t = .15 + .085 * k
        V.append(([[.15 * (1 - abs(t - .55)), t], [-.16 * (1 - abs(t - .5)), t + .02]], .006))
    span = rot_axis(rot_y([-1, 0, 0], -3), [0, 0, 1], -6)
    fp = Plane(o, [0, -.9, .45], span, 1.25)
    clear_wing(b, "foreWing", fp, W, "@wing", "wingL", veins=V, vein_col="@vein", rim=.008)
    hp = Plane(add(o, [-.05, -.01, -.005]), [0, -.9, .45], rot_y(span, 2), 1.08)
    clear_wing(b, "hindWing", hp, [[p[0] * .85, p[1]] for p in W], "@wing", "hwingL", veins=V[:4], vein_col="@vein", rim=.008)
    b.save()

# DAMSELFLY (the azure damselfly, Coenagrion puella, a male 3.3 cm): slender as a needle -- a wide HAMMER head with the
# eyes far apart at its ends (blue, with pale spots behind them); a small slanted thorax, sky BLUE with black stripes;
# a very long thin abdomen, blue ringed black, a black U on its second segment, the tip black and blue; four narrow
# STALKED wings, clear with a small dark spot (pterostigma) near each tip, held CLOSED together over the abdomen at rest;
# thin bristly black legs set forward. Coat: the female (green and black).
@species
def damselfly():
    b = base("damselfly", .033, {"body": "#3aa0e0", "black": "#141414", "head": "#1a2a3a", "eye": "#2a6aa0", "spot": "#8ad0f0", "abdomen": "#3aa6e6",
                                 "ant": "#141414", "leg": "#161616", "wing": "#d8dee2", "vein": "#2a2e32", "stig": "#2a2622"},
             "A damselfly -- the azure damselfly (Coenagrion puella), a male 3.3 cm long: slender as a needle; a wide hammer of a head with "
             "the eyes far apart at its ends, blue, with pale spots behind them; a small slanted thorax, sky blue with black stripes; a very "
             "long thin abdomen, blue ringed black, a black U on its second segment, the tip black and blue; four narrow stalked wings, clear "
             "with a small dark pterostigma near each tip, held closed together over the abdomen at rest; thin bristly black legs set forward. "
             "Coats: the female (green and black), the banded demoiselle (metallic blue-green, a dark band across the wings).",
             coats=[{"name": "male"}, {"name": "female", "body": "#7aa04a", "abdomen": "#2a3a22", "eye": "#5a7a3a", "spot": "#a8c070"},
                    {"name": "banded demoiselle", "body": "#1a5a7a", "abdomen": "#1a6a8a", "black": "#103040", "wing": "#8a9cb8", "eye": "#1a3a5a"}],
             legLen=.3, tris=(13000, 3000))
    y = .1
    b.trunk(body=[.33, y + .01], head=[.4, y + .02], abdomen=[.26, y + .01], r=.04)
    b.head_at, b.head_r = [.43, .12, 0], .12
    b.ell("thorax", [.33, .115, 0], [.075, .065, .045], "@body", k=.015, rot=[0, 0, 25], wet=.4)
    for i, z in enumerate((0, .03)):
        b.line(f"thStripe{i}", [[.39, .16, z], [.33, .155, z * 1.2], [.27, .12, z * 1.2]], .01 if z else .014, "@black", mirror=bool(z))
    b.ell("head", [.43, .12, 0], [.03, .035, .085], "@head", k=.012, bone="head")
    b.eye([.43, .125, .075], [.034, .038, .034])
    b.spot("postocular", [.415, .15, .045], None, "@spot", rr=[.012, .008, .014], bone="head", mirror=True)
    b.antenna("bristle", [[.46, .14, .015], [.48, .155, .025], [.5, .16, .03]], .005, "@ant", n=5, wave=4)
    b.sweep("abdomen", [[.28, .1, 0, .022, 1.0], [.2, .1, 0, .017, 1.0], [-.1, .105, 0, .014, 1.0], [-.45, .11, 0, .014, 1.0], [-.58, .115, 0, .016, 1.0], [-.62, .115, 0, .01, 1.0]],
            "@abdomen", bones=["abdomen"], k=.008, wet=.4,
            bands=[[.06, .1, "@black"], [.17, .2, "@black"], [.29, .32, "@black"], [.41, .44, "@black"], [.52, .55, "@black"], [.63, .66, "@black"], [.74, .84, "@black"], [.95, 1.0, "@black"]])
    b.spot("U", [.17, .118, 0], None, "@black", rr=[.03, .008, .01])
    legs = six((.38, .34, .3), .07, .02, [(.08, .09, .05), (.09, .1, .06), (.1, .12, .07)], [(.008, .006, .004)] * 3, yaws=(50, 15, -10), rise=(35, 35, 35),
               extra=({"spines": 3, "spine_len": .02}, {"spines": 3, "spine_len": .02}, {"spines": 3, "spine_len": .02}))
    b.legs(legs, speed=1.0, swing=6, lift=6)
    # wings closed over the abdomen: near-vertical sheets, pressed together, the hind pair a hair outside the fore
    W = [[.02, .04], [.035, .22], [.06, .45], [.07, .7], [.065, .9], [.035, .99], [0, 1.0], [-.035, .97], [-.055, .85], [-.06, .6], [-.045, .35], [-.02, .15], [-.012, .04], [-.01, 0]]
    V = [([[.025, .05], [.05, .45], [.065, .85]], .01), ([[0, .1], [.0, .6], [.0, .95]], .007), ([[-.015, .15], [-.04, .6], [-.04, .9]], .007)]
    up = nrm([-1, .2, 0])
    for nm, dx, dz, s, bone in (("foreWing", 0, .006, .62, "wing"), ("hindWing", -.04, .011, .6, "hwing")):
        o = [.3 + dx, .17, dz]
        b.wingbones(bone, o, deg=40, speed=6, spread=[-70, 0, 0], phase=0 if bone == "wing" else .5)
        lead = nrm([.15, 1, 0])
        p = Plane(o, mul(lead, -1), up, s)
        clear_wing(b, nm, p, flipx(W), "@wing", bone + "L", veins=flip_veins(V), vein_col="@vein", rim=.012, stig=([-.02, .9], .035, .02, 0, "@stig"))
    b.save()

if __name__ == "__main__":
    for n in (sys.argv[1:] or list(SPECIES)): SPECIES[n]()
