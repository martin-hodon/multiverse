# bugs.py (2026-11-21): the OTHER small crawlers on insectlib.py -- cockroach, true bugs, earwig, ant, termite, flea,
# louse, aphid, the eight-legged tick, mite and harvestman, and the many-legged centipede. `python3 bugs.py [names]`
# (none: all) writes assets/creatures/others/<name>.json whole and lists it in assets/index.json (Others). Each species
# is a function below, in body lengths (x forward, y up, z left, the body 1 long), headed by what makes it that animal.
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__file__))
from insectlib import *
from beetles import six

SPECIES = {}
def species(f): SPECIES[f.__name__.replace("_", "-")] = f; return f
TAIL = " Written whole by code/tools/creaturegen/rework/insects/bugs.py on insectlib.py (jointed legs on a walking gait, the antennae on bones of their own that wave)."

def eight(hips, lens, radii, yaws=(55, 20, -20, -55), rise=(40, 40, 40, 40), yaw2=(10, 0, 0, -10), yaw3=(10, 0, 0, -10), extra=None, ground=None):
    """four left legs of an arachnid from hips [(x, y, z)] (front first)"""
    extra = extra or ({},) * 4
    return [leg_spec(list(hips[i]), yaws[i], *lens[i], *radii[i], rise=rise[i], yaw2=yaw2[i], yaw3=yaw3[i], ground=ground, **extra[i]) for i in range(4)]

# ---------------------------------------------------------------------------------------------------------------------
# COCKROACH (the American cockroach, Periplaneta americana, 3.8 cm): flat and glossy reddish brown; the PRONOTUM a pale
# shield hiding the head from above, a dark brown blotch in its middle; leathery wings lying flat and overlapping over
# the whole abdomen; antennae as long as the body; long spiny legs; a pair of cerci at the tail.
@species
def cockroach():
    b = Bug("cockroach", .038, {"wing": "#7a3a1a", "pronotum": "#c89a5a", "blotch": "#4a2412", "head": "#5a2e16", "abdomen": "#4a2816",
                                "leg": "#7a4422", "ant": "#6a3a1c", "eye": "#120a06"},
            "The American cockroach (Periplaneta americana), 3.8 cm long: flat and glossy reddish brown; the pronotum a pale yellowish "
            "shield hiding the head from above with a dark brown blotch in its middle; leathery wings lying flat over the whole abdomen, the "
            "left over the right; antennae as long as the body; long legs bristling with spines; a pair of cerci at the tail. Coat: the "
            "German cockroach (small, pale brown, two dark stripes on the pronotum)." + TAIL,
            coats=[{"name": "American"}, {"name": "oriental (black)", "wing": "#2a1610", "pronotum": "#2a1610", "blotch": "#1a0e0a", "head": "#22140c", "abdomen": "#1e120c"}],
            variants={"German cockroach": {"scale": .38, "colors": {"wing": "#a8743e", "pronotum": "#c8a060", "head": "#8a5a30", "leg": "#b08050"}}},
            legLen=.5, tris=(11000, 2600))
    y = .12
    b.trunk(body=[.2, y], head=[.33, y - .02], abdomen=[.0, y], r=.08)
    b.head_at, b.head_r = [.37, .09, 0], .1
    b.ell("abdomen", [-.12, .09, 0], [.32, .045, .16], "@abdomen", k=.015, bone="abdomen")
    b.ell("wing", [-.1, .135, .035], [.43, .022, .115], "@wing", rot=[0, -2, 0], k=.01, mirror=True, wet=.7)
    PR = ([.27, .15, 0], [.12, .035, .155])
    b.ell("pronotum", *PR, "@pronotum", k=.012, wet=.6)
    b.spot("blotch", b.on_ell(*PR, (0, 1, 0)), None, "@blotch", rr=[.075, .05, .09])
    b.ell("head", [.37, .085, 0], [.055, .065, .065], "@head", rot=[0, 0, -25], k=.012, bone="head", wet=.4)
    b.eye([.38, .1, .052], [.03, .045, .02])
    b.antenna("thread", [[.42, .11, .035], [.55, .14, .1], [.75, .15, .25], [.95, .12, .42]], .008, "@ant", n=30, wave=10, speed=.8)
    b.palp([[.42, .05, .025], [.46, .03, .04], [.49, .02, .045]], .01, "@leg")
    b.cerci([[-.42, .1, .035], [-.5, .11, .07], [-.56, .12, .09]], .016, "@abdomen")
    b.legs(six((.25, .12, .0), .07, (.06, .08, .08), [(.17, .2, .18), (.21, .26, .24), (.27, .36, .32)], [(.03, .018, .01), (.032, .019, .01), (.035, .02, .011)],
               yaws=(48, -12, -45), rise=(35, 38, 38), extra=({"spines": 4, "spine_len": .04}, {"spines": 6, "spine_len": .045}, {"spines": 7, "spine_len": .05})),
           speed=2.6, swing=16, lift=14)
    b.save()

# SHIELD BUG (the green shield bug, Palomena prasina, 1.3 cm): a flat SHIELD -- a broad pronotum with rounded
# shoulders, a big triangular scutellum down the middle of the back, the wings' dark membrane tips overlapping
# behind; a small flat head; five-jointed antennae, the last joints reddish; a beak (rostrum) folded under the body.
# Bright green in summer, bronze in autumn.
@species
def shield_bug():
    b = Bug("shield-bug", .013, {"body": "#4e9a32", "pronotum": "#56a636", "scut": "#4a9430", "membrane": "#4a3a26", "head": "#4a9230",
                                 "edge": "#7aba4a", "leg": "#6aa040", "ant": "#7a9a40", "antTip": "#a0502e", "eye": "#3a1c12", "under": "#8ab85a"},
            "The green shield bug (Palomena prasina), 1.3 cm long: a flat shield -- a broad pronotum with rounded shoulders, a big "
            "triangular scutellum down the middle of the back, the wings' dark membrane tips overlapping behind it; a small flat head with "
            "dark red eyes; five-jointed antennae, the last joints reddish; a sucking beak folded under the body; finely pitted, bright green "
            "in summer, bronze in autumn. Coat: the hawthorn shield bug (green and red)." + TAIL,
            coats=[{"name": "summer green"}, {"name": "autumn bronze", "body": "#7a4a2a", "pronotum": "#7a4a2a", "scut": "#744628", "head": "#6e4426", "edge": "#9a6a3a"},
                   {"name": "hawthorn shield bug", "scut": "#a8381e", "membrane": "#5a2414", "body": "#5a9a3a"}], legLen=.4, tris=(11000, 2600))
    y = .14
    b.trunk(body=[.18, y], head=[.32, y], r=.1)
    b.head_at, b.head_r = [.38, .14, 0], .1
    b.ell("belly", [-.05, .1, 0], [.36, .05, .25], "@under", k=.02)
    b.ell("abdomen", [-.08, .135, 0], [.38, .05, .27], "@body", k=.015, wet=.35)
    b.spot("membrane", [-.44, .16, 0], None, "@membrane", rr=[.1, .1, .17], kc=.02)
    b.line("connex", [[.1 - .5 * t / 8, .135, .27 * math.sqrt(max(0, 1 - ((-.08 - (.1 - .5 * t / 8)) / .38) ** 2)) * .99] for t in range(9)], .018, "@edge", mirror=True)
    b.ell("pronotum", [.18, .17, 0], [.11, .055, .27], "@pronotum", k=.015, wet=.35)
    b.ell("scutellum", [-.04, .175, 0], [.24, .035, .11], "@scut", k=.015, wet=.35)
    b.ell("scutTip", [-.24, .17, 0], [.08, .028, .045], "@scut", k=.012)
    b.ell("head", [.35, .145, 0], [.08, .03, .08], "@head", k=.01, bone="head")
    b.eye([.33, .155, .075], [.025, .03, .025])
    b.antenna("beads", [[.38, .14, .06], [.46, .16, .12], [.54, .16, .2], [.6, .14, .28]], .011, "@ant", n=5, cl=("@antTip", .62), wave=8)
    b.rostrum([[.41, .1, 0], [.36, .07, 0], [.24, .06, 0], [.12, .07, 0]], .013, "@under")
    b.legs(six((.2, .08, -.04), .1, (.1, .12, .13), [(.13, .15, .13), (.14, .16, .14), (.16, .18, .16)], [(.028, .02, .012)] * 3), speed=1.4, swing=12, lift=12)
    b.save()

# BEDBUG (Cimex lectularius, 5 mm): flat and oval, rusty brown; a broad round abdomen ringed with its segments, a
# pronotum wider than the head with a hollowed front, two tiny wing pads; a short broad head with bulging eyes, four-
# jointed antennae and a beak folded under; short legs; fine hairs. Fed, it is darker and swollen.
@species
def bedbug():
    b = Bug("bedbug", .005, {"body": "#9a4a24", "ring": "#6a2c14", "pronotum": "#8a3e1e", "head": "#8a4020", "pad": "#7a3418",
                             "leg": "#a85a30", "ant": "#a85a30", "eye": "#2a0e08"},
            "The bedbug (Cimex lectularius), 5 mm long: flat and oval, rusty brown; a broad round abdomen ringed with its segments, a "
            "pronotum wider than the head with a hollowed front edge, two tiny wing pads; a short broad head with bulging eyes, four-jointed "
            "antennae and a beak folded underneath; short legs; covered in fine hairs. Variant: fed (darker, plumper)." + TAIL,
            coats=[{"name": "unfed"}],
            variants={"fed": {"scale": 1.15, "colors": {"body": "#5a1a10", "ring": "#3a0e08"}}}, legLen=.35, tris=(10000, 2400))
    y = .1
    b.trunk(body=[.2, y], head=[.32, y], abdomen=[.08, y], r=.08)
    b.head_at, b.head_r = [.38, .1, 0], .1
    b.ell("abdomen", [-.12, .1, 0], [.36, .075, .31], "@body", k=.02, bone="abdomen", hair=.5, wet=.3)
    for i, x in enumerate((.06, -.04, -.14, -.24, -.34)):
        b.band(f"ring{i}", x + .008, x - .008, .1, .09, .33, "@ring", kc=.006)
    b.ell("pad", [.12, .13, .1], [.06, .035, .09], "@pad", k=.012, mirror=True)
    b.ell("pronotum", [.23, .11, 0], [.075, .045, .23], "@pronotum", k=.012, hair=.5)
    b.ell("head", [.36, .1, 0], [.075, .045, .075], "@head", k=.012, bone="head")
    b.eye([.34, .11, .08], [.025, .03, .025])
    b.antenna("beads", [[.42, .11, .05], [.5, .14, .12], [.58, .14, .2], [.64, .12, .27]], .012, "@ant", n=4, wave=8)
    b.rostrum([[.43, .07, 0], [.36, .04, 0], [.24, .035, 0]], .014, "@head")
    b.legs(six((.22, .1, -.02), .07, (.12, .14, .15), [(.14, .15, .1), (.15, .16, .11), (.17, .18, .12)], [(.03, .02, .012)] * 3), speed=1.4, swing=12, lift=12)
    b.save()

# EARWIG (the common earwig, Forficula auricularia, 1.5 cm): long, flat and glossy chestnut; a flat heart-shaped head,
# beaded antennae; a square pronotum with pale side margins; short pale ELYTRA with the folded wings' tips peeping out
# behind them; a long abdomen of overlapping segments ending in the FORCEPS -- bowed calipers in the male, straight in
# the female (param); pale yellowish legs.
@species
def earwig():
    b = Bug("earwig", .017, {"body": "#5a2a16", "head": "#4a2010", "pronotum": "#5a2c16", "pale": "#c8a46a", "elytra": "#a87a48",
                             "forceps": "#3a1a0e", "leg": "#c8a46a", "ant": "#7a4a2a", "eye": "#100806", "ring": "#2a1208"},
            "The common earwig (Forficula auricularia), 1.5 cm long: long, flat and glossy chestnut; a flat heart-shaped head with beaded "
            "antennae; a square pronotum with pale side margins; short pale wing cases with the folded wings' tips peeping out behind; a "
            "long abdomen of overlapping segments ending in the forceps -- bowed calipers in the male, nearly straight in the female; pale "
            "yellowish legs." + TAIL,
            coats=[{"name": "male"}, {"name": "female", "params": {"male": False, "female": True}}], params={"male": True, "female": False}, legLen=.4, tris=(10000, 2400))
    y = .08
    b.trunk(body=[.22, y], head=[.33, y], abdomen=[.1, y], r=.06)
    b.head_at, b.head_r = [.38, .08, 0], .09
    b.segments([(.08, .08, .085, .04), (-.12, .085, .105, .045), (-.32, .08, .075, .042)], "@body", 7, ring="@ring", wet=.6, k=.006)
    b.ell("elytron", [.15, .1, .045], [.075, .03, .05], "@elytra", k=.008, mirror=True, wet=.4)
    b.ell("wingTip", [.06, .1, .035], [.03, .022, .035], "@pale", k=.008, mirror=True)
    b.ell("pronotum", [.27, .095, 0], [.055, .03, .07], "@pronotum", k=.01, wet=.4)
    b.line("pronEdge", [[.31, .095, .066], [.27, .095, .072], [.23, .095, .066]], .014, "@pale", mirror=True)
    b.ell("head", [.37, .085, 0], [.065, .035, .065], "@head", k=.01, bone="head", wet=.4)
    b.eye([.37, .09, .06], [.018, .022, .016])
    b.antenna("beads", [[.42, .09, .035], [.5, .11, .07], [.6, .12, .13], [.68, .11, .2]], .009, "@ant", n=13, wave=10)
    q = b.horn("forceps", [[-.3, .075, .035, .03], [-.38, .075, .065, .026], [-.47, .078, .075, .021], [-.55, .08, .055, .015], [-.59, .08, .025, .008], [-.6, .08, .012, 0]],
               "@forceps", bone="abdomen", mirror=True, sides=7); q["when"] = "male"
    q = b.horn("forcepsF", [[-.3, .075, .03, .026], [-.4, .076, .035, .021], [-.49, .078, .025, .014], [-.53, .078, .012, 0]],
               "@forceps", bone="abdomen", mirror=True, sides=7); q["when"] = "female"
    b.legs(six((.27, .18, .09), .05, (.05, .06, .06), [(.12, .13, .12), (.12, .14, .13), (.14, .16, .14)], [(.022, .016, .01)] * 3), speed=2.0, swing=14, lift=12)
    b.save()

# ANT (the red wood ant worker, Formica rufa, 8 mm): three parts on a waist -- a big head with jaws and ELBOWED
# antennae (a long scape, then a funicle), a narrow humped mesosoma carrying the six long legs, a one-noded petiole,
# then the round GASTER; red on the head's front and the mesosoma, the crown and gaster black-brown.
@species
def ant():
    b = Bug("ant", .008, {"head": "#9a3a1c", "crown": "#2a1a14", "thorax": "#a8401e", "gaster": "#1c1614", "ring": "#0c0a08", "leg": "#6a2c18",
                          "ant": "#5a2614", "eye": "#0e0a08", "mand": "#5a2412"},
            "A red wood ant worker (Formica rufa), 8 mm long: three parts on a waist -- a big head with toothed jaws and elbowed antennae "
            "(a long scape, then a whip of eleven joints), a narrow humped mesosoma carrying the six long legs, a one-noded petiole, and the "
            "round gaster; reddish on the face and the mesosoma, the crown and the gaster black-brown. Coats: the black garden ant (Lasius "
            "niger, 4 mm, all dark) and the yellow meadow ant." + TAIL,
            coats=[{"name": "red wood ant"}, {"name": "black garden ant", "head": "#241c18", "thorax": "#2a201a", "leg": "#3a2a20", "ant": "#3a2a20", "mand": "#3a2a20"},
                   {"name": "yellow meadow ant", "head": "#c8902e", "crown": "#b8802a", "thorax": "#d09a34", "gaster": "#c08a2c", "leg": "#d0a040", "ant": "#c8963a", "mand": "#a86a22"}],
            legLen=.5, tris=(10000, 2400))
    y = .2
    b.trunk(body=[.1, y], head=[.25, .22], abdomen=[-.1, .19], r=.06)
    b.head_at, b.head_r = [.33, .22, 0], .12
    HD = ([.33, .22, 0], [.085, .085, .08])
    b.ell("head", *HD, "@head", k=.015, bone="head", wet=.4)
    b.spot("crown", b.on_ell(*HD, (-.3, 1, 0)), None, "@crown", rr=[.07, .05, .085], bone="head")
    b.eye([.34, .245, .072], [.028, .036, .022])
    b.mandible([[.4, .19, .04], [.44, .18, .05], [.47, .175, .03], [.485, .175, .008]], .02, "@mand", teeth=[(.6, .015, .007)])
    b.antenna("elbow", [[.38, .26, .04], [.42, .38, .09], [.52, .41, .16], [.62, .36, .2], [.66, .3, .21]], .009, "@ant", n=12, club=4, cr=.013, scape=.011, wave=12, speed=1.1)
    b.ell("pronotum", [.17, .21, 0], [.065, .065, .06], "@thorax", k=.015, wet=.3)
    b.ell("mesonotum", [.08, .22, 0], [.055, .055, .048], "@thorax", k=.015, wet=.3)
    b.ell("propodeum", [.0, .2, 0], [.05, .05, .045], "@thorax", k=.012, wet=.3)
    b.ell("petiole", [-.07, .2, 0], [.018, .06, .04], "@thorax", k=.006, bone="abdomen")
    b.ell("gaster", [-.26, .2, 0], [.18, .13, .13], "@gaster", k=.01, bone="abdomen", wet=.4, hair=.3)
    for i, x in enumerate((-.17, -.27, -.36)):
        b.band(f"gRing{i}", x + .008, x - .008, .2, .14, .14, "@ring", kc=.006, bone="abdomen")
    b.legs(six((.16, .07, -.01), .16, (.04, .045, .045), [(.21, .23, .23), (.23, .25, .25), (.27, .3, .29)], [(.022, .015, .009)] * 3,
               yaws=(45, -5, -40), rise=(40, 42, 42)), speed=2.6, swing=16, lift=14)
    b.save()

# TERMITE (Reticulitermes, a worker 5 mm): soft and pale cream, the gut showing dark through the abdomen; a round
# yellowish head with beaded antennae and no eyes; a narrow thorax, a long soft segmented abdomen; short legs. The
# SOLDIER (variant): a long, hard, orange-brown head and long dark sabre jaws.
@species
def termite():
    b = Bug("termite", .005, {"body": "#eee4cc", "gut": "#8a7458", "head": "#e6c88a", "shead": "#c8782e", "mand": "#3a1a0c", "leg": "#efe2c4",
                              "ant": "#e8d4a6", "ring": "#d8c8a6"},
            "A subterranean termite (Reticulitermes), a worker 5 mm long: soft and pale cream, its gut showing dark through the thin "
            "abdomen; a round yellowish head with beaded antennae and no eyes; a narrow thorax, a long soft segmented abdomen; short legs. "
            "Variant: the soldier, with a long hard orange-brown head and long dark sabre jaws for guarding the galleries." + TAIL,
            coats=[{"name": "worker"}], params={"worker": True, "soldier": False},
            variants={"soldier": {"params": {"worker": False, "soldier": True}, "scale": 1.2}}, legLen=.35, tris=(9000, 2200))
    y = .13
    b.trunk(body=[.18, y], head=[.28, y], abdomen=[.1, y], r=.07)
    b.head_at, b.head_r = [.35, .14, 0], .12
    b.segments([(.08, .13, .1, .08), (-.12, .14, .14, .11), (-.3, .13, .12, .1), (-.42, .12, .05, .05)], "@body", 8, ring="@ring", wet=.5, k=.01)
    b.S("gut", "ell", c=[-.15, .14, 0], r=[.22, .1, .09], k=0, kc=.04, color="@gut", op="paint", bone="abdomen")
    b.ell("thorax1", [.24, .135, 0], [.05, .055, .085], "@body", k=.012, wet=.5)
    b.ell("thorax2", [.16, .13, 0], [.045, .055, .08], "@body", k=.012, wet=.5)
    q = b.ell("head", [.36, .14, 0], [.09, .075, .085], "@head", k=.015, bone="head", wet=.4); q["when"] = "worker"
    q = b.mandible([[.43, .11, .03], [.46, .1, .035], [.48, .1, .015], [.49, .1, .003]], .014, "@mand"); q["when"] = "worker"
    q = b.ell("headS", [.42, .15, 0], [.16, .08, .085], "@shead", k=.015, bone="head", wet=.55); q["when"] = "soldier"
    q = b.mandible([[.55, .13, .035], [.65, .13, .05], [.75, .135, .04], [.81, .14, .01], [.83, .14, -.01]], .018, "@mand", id="sabre"); q["when"] = "soldier"
    b.antenna("beads", [[.4, .16, .06], [.47, .19, .11], [.55, .2, .17], [.6, .18, .23]], .011, "@ant", n=13, wave=10, speed=1.0)
    b.legs(six((.24, .16, .08), .08, (.07, .07, .07), [(.12, .13, .12), (.13, .14, .13), (.15, .16, .14)], [(.026, .018, .011)] * 3), speed=2.0, swing=14, lift=12)
    b.save()

# FLEA (the cat flea, Ctenocephalides felis, 2.5 mm): flattened SIDEWAYS -- tall and narrow, glossy dark reddish brown;
# a small rounded head with a comb of black spines along the cheek and another behind the pronotum; short antennae in a
# groove; a piercing beak; a big abdomen of overlapping plates; the HIND LEGS huge, their coxae broad plates.
@species
def flea():
    b = Bug("flea", .0025, {"body": "#5a2a14", "ring": "#2a1208", "comb": "#1a0e08", "leg": "#7a3e1e", "ant": "#7a3e1e", "eye": "#0c0604"},
            "The cat flea (Ctenocephalides felis), 2.5 mm long: flattened sideways -- tall and narrow, glossy dark reddish brown; a small "
            "rounded head with a comb of black spines along the cheek and another behind the pronotum; short clubbed antennae lying in a "
            "groove; a piercing beak; a big abdomen of overlapping plates bristling with backward hairs; the hind legs huge, their coxae broad "
            "plates, for leaps of 30 cm. Coat: the human flea (no combs, paler)." + TAIL,
            coats=[{"name": "cat flea"}, {"name": "human flea", "body": "#8a4a22", "comb": "#8a4a22"}], legLen=.45, tris=(9000, 2200))
    y = .42
    b.trunk(body=[.18, y], head=[.32, .38], abdomen=[.05, y], r=.1)
    b.head_at, b.head_r = [.38, .38, 0], .14
    b.ell("head", [.36, .37, 0], [.11, .12, .065], "@body", k=.02, bone="head", wet=.5)
    b.eye([.38, .4, .055], [.02, .025, .012])
    b.ell("pronotum", [.22, .4, 0], [.08, .16, .075], "@body", k=.05, wet=.5)
    b.ell("thorax", [.12, .42, 0], [.09, .18, .085], "@body", k=.05, wet=.5)
    b.segments([(.04, .43, .1, .2), (-.18, .44, .11, .22), (-.4, .42, .07, .14)], "@body", 7, ring="@ring", overlap=.6, wet=.55, k=.03, ring_r=.006)
    for i in range(6):   # the combs: cheek (genal) and pronotal
        x = .36 - .025 * i; yy = .27 + .012 * i
        b.horn(f"genal{i}", [[x + .01, yy + .04, .05, .01], [x, yy, .055, .008], [x - .03, yy - .025, .055, 0]], "@comb", bone="head", mirror=True, sides=4)
    for i in range(7):
        yy = .3 + .035 * i
        b.horn(f"pronComb{i}", [[.2, yy, .065, .009], [.17, yy, .07, .007], [.13, yy - .01, .07, 0]], "@comb", mirror=True, sides=4)
    b.antenna("club", [[.34, .4, .05], [.31, .38, .07], [.28, .36, .075]], .012, "@ant", n=4, club=2, cr=.025, wave=4)
    b.rostrum([[.44, .3, 0], [.44, .2, 0], [.42, .12, 0]], .014, "@body")
    for i, c in enumerate(([.25, .27, .065], [.12, .26, .075], [-.02, .27, .08])):   # the coxae: broad plates down the sides
        b.ell(f"coxaPlate{i}", c, [.06 + .02 * i, .09 + .03 * i, .025], "@body", k=.012, mirror=True, wet=.5)
    legs = [leg_spec([.27, .2, .07], 70, .14, .16, .16, .03, .022, .013, rise=-30, yaw2=-10, yaw3=10),
            leg_spec([.12, .19, .08], 10, .18, .2, .2, .035, .024, .014, rise=-10, yaw2=-30, yaw3=20),
            leg_spec([-.04, .2, .09], -20, .26, .3, .28, .05, .03, .016, rise=5, yaw2=-80, yaw3=-20)]
    # the hind leg FOLDED to jump: the femur raised forward along the side, the tibia back down along the body, the
    # long tarsus on the ground behind
    legs[2].update(knee=[.1, .3, .12], ankle=[-.3, .08, .12], foot=[-.52, .01, .1])
    for s in legs: s["coxa"] = 0
    b.legs(legs, speed=1.6, swing=10, lift=10)
    b.save()

# LOUSE (the head louse, Pediculus humanus capitis, 3 mm): flat, wingless and greyish translucent; a small head with
# short five-jointed antennae and tiny eyes; a squat thorax; a long oval abdomen with dark plates (spiracles) along its
# lobed edges and the gut showing as a dark red-brown blur; three pairs of stout legs, each ending in one big CLAW for
# gripping a hair.
@species
def louse():
    b = Bug("louse", .003, {"body": "#c8b49a", "plate": "#5a4028", "gut": "#6a2a1a", "head": "#bca88e", "leg": "#c0a888", "claw": "#5a4028",
                            "ant": "#b09a7e", "eye": "#1a0c06"},
            "The head louse (Pediculus humanus capitis), 3 mm long: flat, wingless and greyish, half translucent; a small head with short "
            "five-jointed antennae and tiny dark eyes; a squat thorax; a long oval abdomen with dark plates along its lobed edges and the "
            "last blood meal showing through as a red-brown blur; three pairs of stout legs, each ending in one big claw that closes on a "
            "hair. Coat: unfed (pale)." + TAIL,
            coats=[{"name": "fed"}, {"name": "unfed", "gut": "#a89070"}], legLen=.35, tris=(9000, 2200))
    y = .1
    b.trunk(body=[.18, y], head=[.3, y], abdomen=[.08, y], r=.07)
    b.head_at, b.head_r = [.36, .1, 0], .1
    b.ell("abdomen", [-.15, .1, 0], [.32, .065, .2], "@body", k=.02, bone="abdomen", wet=.45)
    for i in range(6):
        x = .07 - .085 * i
        b.ell(f"lobe{i}", [x, .095, .18 * math.sqrt(max(0, 1 - ((x + .15) / .34) ** 2)) + .01], [.04, .045, .035], "@body", k=.02, bone="abdomen", mirror=True)
        b.spot(f"plate{i}", [x, .11, .19 * math.sqrt(max(0, 1 - ((x + .15) / .34) ** 2)) + .02], .022, "@plate", bone="abdomen", mirror=True)
    b.S("gut", "ell", c=[-.08, .13, 0], r=[.15, .06, .09], k=0, kc=.04, color="@gut", op="paint", bone="abdomen")
    b.ell("thorax", [.18, .1, 0], [.09, .06, .12], "@body", k=.015, wet=.4)
    b.ell("head", [.34, .1, 0], [.08, .055, .075], "@head", k=.015, bone="head", wet=.4)
    b.eye([.33, .11, .072], [.015, .018, .012])
    b.antenna("beads", [[.38, .11, .055], [.43, .12, .09], [.48, .12, .12], [.52, .11, .14]], .016, "@ant", n=5, wave=8)
    legs = six((.22, .17, .12), .06, (.11, .12, .12), [(.12, .11, .07), (.12, .11, .07), (.13, .12, .07)], [(.04, .035, .025)] * 3,
               yaws=(40, -5, -35), rise=(35, 35, 35), extra=({"claw": .09, "tarsi": 1, "col": ("@leg", "@leg", "@claw")},) * 3)
    b.legs(legs, speed=1.0, swing=10, lift=10)
    b.save()

# APHID (the pea aphid, Acyrthosiphon pisum, 4 mm): a soft green PEAR, broad behind; a small head with red eyes and
# antennae longer than the body swept back over it; two long tubes (SIPHUNCULI) sticking up and back from the rear and a
# short tail (cauda) between them; long thin legs dark at the joints; a beak folded under. Variant: the winged form, two
# pairs of clear wings held roof-wise past the tail. Coat: the black bean aphid.
@species
def aphid():
    b = Bug("aphid", .004, {"body": "#7ac24a", "dark": "#2a3a18", "head": "#86c854", "leg": "#9ad06a", "ant": "#8ac85a", "eye": "#9a1a12",
                            "wing": "#e8f0f0", "vein": "#5a6a3a"},
            "The pea aphid (Acyrthosiphon pisum), 4 mm long: a soft green pear, broad behind; a small head with red eyes and antennae longer "
            "than the body swept back over it; two long tubes (siphunculi) sticking up and back from the rear and a short tail between them; "
            "long thin legs with dark knees and feet; a beak folded under it for sucking sap. Variant: the winged form, two pairs of clear "
            "wings held roof-wise past the tail. Coats: the black bean aphid (Aphis fabae), a pink pea aphid." + TAIL,
            coats=[{"name": "green"}, {"name": "black bean aphid", "body": "#2a2a22", "head": "#22221c", "leg": "#c8c09a", "ant": "#8a8a6a"},
                   {"name": "pink", "body": "#d88a8a", "head": "#d07c7c", "leg": "#d89a9a", "ant": "#c88a8a"}],
            params={"winged": False}, variants={"winged": {"params": {"winged": True}}}, legLen=.45, tris=(9000, 2200))
    y = .2
    b.trunk(body=[.2, y], head=[.32, .17], abdomen=[.1, .2], r=.08)
    b.head_at, b.head_r = [.37, .16, 0], .12
    b.ell("abdomen", [-.1, .21, 0], [.32, .17, .2], "@body", k=.03, bone="abdomen", wet=.55)
    b.ell("thorax", [.22, .19, 0], [.1, .1, .11], "@body", k=.02, wet=.5)
    b.ell("head", [.36, .16, 0], [.07, .07, .075], "@head", k=.015, bone="head", wet=.5)
    b.eye([.35, .18, .068], [.025, .03, .022])
    b.horn("siphunculus", [[-.2, .31, .08, .028], [-.28, .36, .12, .024], [-.38, .4, .16, .02], [-.42, .41, .17, 0]], "@body", bone="abdomen", mirror=True, sides=6)
    b.horn("cauda", [[-.36, .17, 0, .035], [-.44, .16, 0, .025], [-.5, .15, 0, 0]], "@body", bone="abdomen", sides=6)
    b.antenna("thread", [[.4, .19, .045], [.48, .28, .08], [.42, .38, .16], [.15, .44, .27], [-.2, .4, .35], [-.5, .32, .38]], .01, "@ant", n=6, wave=6, speed=.5,
              tip="@dark")
    b.rostrum([[.41, .12, 0], [.36, .08, 0], [.26, .07, 0]], .012, "@head")
    b.legs(six((.24, .17, .1), .12, (.08, .09, .09), [(.24, .28, .12), (.26, .3, .12), (.32, .4, .14)], [(.02, .014, .01)] * 3,
               yaws=(45, -5, -40), rise=(40, 45, 45), extra=({"col": ("@leg", "@leg", "@dark")},) * 3), speed=1.0, swing=10, lift=10)
    for side_up, (rx, out) in enumerate(((.2, [[.2, .3, .06], [.0, .4, .22], [-.4, .44, .3], [-.8, .4, .25], [-.9, .34, .15], [-.7, .3, .08], [-.3, .3, .06], [.1, .29, .05]]),
                                          (.12, [[.12, .28, .07], [-.05, .33, .18], [-.35, .33, .2], [-.5, .3, .14], [-.35, .28, .08], [.05, .27, .06]]))):
        q = b.wing(f"wing{side_up}", [out[0], out[-1]], out[1:-1], "@wing", thick=.004, rim=.012, rimColor="@vein")
        q["when"] = "winged"
    b.save()

# TICK (the castor bean tick, Ixodes ricinus, a female 3.5 mm): EIGHT legs and no waist -- a flat teardrop body,
# red-brown, a dark hard SCUTUM over its front half; the mouthparts (capitulum) sticking forward like a head: a basis,
# two club palps and the barbed hypostome between them; dark brown legs. Param `fed`: engorged, a grey bean ten times
# the size.
@species
def tick():
    b = Bug("tick", .0035, {"body": "#9a3a20", "scutum": "#1e120c", "fed": "#8a8a90", "cap": "#2a1810", "leg": "#2a1810", "eye": "#000000"},
            "The castor bean tick (Ixodes ricinus), a female 3.5 mm long: eight legs and no waist -- a flat teardrop body, red-brown, with a "
            "dark hard scutum over its front half; the mouthparts (capitulum) sticking forward like a head -- a basis, two club palps and the "
            "barbed hypostome between them; dark brown legs, the front pair held up to sense. Variant: fed, engorged into a grey bean 1 cm "
            "long, the legs tiny at its front." + TAIL,
            coats=[{"name": "female"}, {"name": "male (all dark)", "body": "#2a1810"}], params={"unfed": True, "fed": False},
            variants={"engorged": {"params": {"unfed": False, "fed": True}}}, legLen=.4, tris=(9000, 2200))
    y = .12
    b.trunk(body=[.1, y], head=[.32, y], r=.08, head_yaw=0)
    b.head_at, b.head_r = [.38, .12, 0], .1
    q = b.ell("idiosoma", [-.08, .12, 0], [.36, .07, .27], "@body", k=.02, wet=.4); q["when"] = "unfed"
    q = b.S("scutum", "ell", c=[.16, .2, 0], r=[.16, .12, .18], k=0, kc=.02, color="@scutum", op="paint"); q["when"] = "unfed"
    q = b.ell("engorged", [-.72, .47, 0], [.95, .4, .7], "@fed", k=.05, wet=.6); q["when"] = "fed"
    q = b.S("scutumF", "ell", c=[.18, .5, 0], r=[.12, .3, .16], k=0, kc=.03, color="@scutum", op="paint"); q["when"] = "fed"
    b.ell("basis", [.33, .12, 0], [.05, .035, .06], "@cap", k=.01, bone="head")
    b.horn("palp", [[.33, .12, .035, .03], [.4, .125, .04, .032], [.46, .12, .03, .022], [.49, .115, .02, 0]], "@cap", bone="head", mirror=True, sides=6)
    b.horn("hypostome", [[.35, .11, 0, .022], [.43, .11, 0, .018], [.48, .1, 0, 0]], "@cap", bone="head", sides=6)
    legs = eight([(.2, .09, .1), (.12, .09, .14), (.03, .09, .16), (-.06, .09, .16)],
                 [(.16, .17, .14), (.16, .17, .14), (.16, .18, .15), (.18, .2, .17)], [(.03, .025, .016)] * 4,
                 yaws=(60, 25, -15, -45), rise=(45, 40, 40, 40))
    for s in legs: s["coxa"] = .035; s["tarsi"] = 2
    b.legs(legs, speed=1.0, swing=10, lift=10)
    b.save()

# MITE (the red velvet mite, Trombidium holosericeum, 4 mm): a plump scarlet body thick with velvet hair, narrowed at
# the front where the small eyes sit on stalks; eight short red legs, the front pair longest and held forward like
# feelers; small palps.
@species
def mite():
    b = Bug("mite", .004, {"body": "#d0201a", "leg": "#c41c16", "eye": "#1a0606", "palp": "#b81a14"},
            "The red velvet mite (Trombidium holosericeum), 4 mm long: a plump scarlet body thick with velvety hair, narrowed in front "
            "where the small dark eyes sit on stalks; eight short red legs, the front pair the longest, held forward like feelers; small "
            "palps. It hunts tiny insects in leaf litter after rain." + TAIL,
            coats=[{"name": "red velvet"}, {"name": "orange", "body": "#e04a18", "leg": "#d84418"}], legLen=.35, tris=(9000, 2200))
    y = .2
    b.trunk(body=[.15, y], head=[.32, .18], r=.08, head_yaw=0)
    b.head_at, b.head_r = [.38, .17, 0], .1
    b.ell("opisthosoma", [-.08, .22, 0], [.36, .19, .3], "@body", k=.03, hair=1.0)
    b.ell("propodosoma", [.26, .19, 0], [.12, .11, .16], "@body", k=.03, hair=1.0)
    b.ell("gnathosoma", [.38, .16, 0], [.05, .045, .05], "@body", k=.012, bone="head", hair=.6)
    b.sphere("eyeStalk", [.28, .27, .11], .028, "@body", k=.01, mirror=True)
    b.eye([.29, .29, .125], .022)
    b.palp([[.4, .15, .03], [.45, .15, .05], [.48, .13, .06]], .018, "@palp")
    legs = eight([(.27, .13, .1), (.18, .12, .15), (.06, .12, .18), (-.06, .12, .18)],
                 [(.18, .2, .14), (.13, .13, .1), (.13, .13, .1), (.15, .15, .11)], [(.032, .026, .018)] * 4,
                 yaws=(70, 25, -20, -50), rise=(40, 35, 35, 35))
    for s in legs: s["tarsi"] = 2
    b.legs(legs, speed=1.4, swing=11, lift=10)
    b.save()

# HARVESTMAN (Phalangium opilio, body 7 mm, legs 5 cm): one round body, no waist, slung low between EIGHT immensely
# long thin legs that arch high over it -- the second pair longest, used as feelers; a turret (ocularium) on top with
# an eye each side; small chelicerae and palps in front; greyish brown with a darker saddle.
@species
def harvestman():
    b = Bug("harvestman", .007, {"body": "#a08260", "saddle": "#5a4430", "under": "#d8c8a8", "leg": "#6a5038", "knee": "#3a2a1c", "eye": "#0c0806",
                                 "palp": "#b89a72"},
            "A harvestman (Phalangium opilio), the body 7 mm long and the legs 5 cm: one round body with no waist, slung low between eight "
            "immensely long thin legs that arch high over it -- the second pair the longest, waved as feelers; a turret on top with a dark "
            "eye each side; small chelicerae and palps in front; greyish brown with a darker saddle, pale below. Not a spider: one body, two "
            "eyes, no silk, no venom." + TAIL,
            coats=[{"name": "Phalangium"}, {"name": "dark", "body": "#5a4434", "saddle": "#2a1e14", "leg": "#3a2c20"}], legLen=2.5, tris=(9000, 2400))
    y = .55
    b.trunk(body=[.0, y], head=[.3, y], r=.15, head_yaw=0)
    b.head_at, b.head_r = [.38, .55, 0], .2
    BD = ([-.02, .55, 0], [.5, .3, .38])
    b.ell("body", *BD, "@body", k=.03, wet=.3)
    b.S("saddle", "ell", c=[-.05, .85, 0], r=[.38, .12, .2], k=0, kc=.06, color="@saddle", op="paint")
    b.S("underside", "ell", c=[-.02, .3, 0], r=[.55, .12, .45], k=0, kc=.06, color="@under", op="paint")
    b.ell("ocularium", [.22, .86, 0], [.06, .07, .07], "@body", k=.03)
    b.eye([.22, .89, .05], [.03, .035, .025])
    b.horn("chelicera", [[.42, .55, .06, .05], [.52, .5, .07, .045], [.58, .42, .06, .03], [.6, .36, .05, 0]], "@palp", bone="head", mirror=True, sides=6)
    b.horn("palpH", [[.42, .48, .14, .035], [.55, .5, .2, .03], [.68, .4, .24, .025], [.75, .28, .24, .018], [.78, .2, .23, 0]], "@palp", bone="head", mirror=True, sides=6)
    legs = eight([(.25, .45, .22), (.12, .45, .28), (-.05, .45, .3), (-.22, .45, .26)],
                 [(1.6, 2.4, 2.6), (2.7, 3.6, 4.0), (1.4, 1.8, 2.0), (2.0, 2.7, 3.0)], [(.045, .035, .022)] * 4,
                 yaws=(55, 15, -25, -55), rise=(55, 60, 55, 55), yaw2=(10, 5, -5, -10), yaw3=(5, 0, 0, -5))
    for s in legs: s["coxa"] = .07; s["tarsi"] = 3; s["col"] = ("@leg", "@leg", "@leg"); s["claw"] = .05
    b.legs(legs, speed=1.1, swing=9, lift=8)
    b.save()

# CENTIPEDE (the brown centipede, Lithobius forficatus, 3 cm): flat and glossy chestnut; FIFTEEN pairs of legs, one
# to each trunk segment, the tergites alternately long and short; a flat head with long many-jointed antennae and the
# poison claws (forcipules) curving round beneath it; the last pair of legs long and trailing behind. Its legs step in a
# wave running back down the body.
@species
def centipede():
    b = Bug("centipede", .03, {"body": "#8a4a22", "tergite": "#7a3e1a", "head": "#6a3416", "forc": "#3a1a0a", "leg": "#b0743e", "ant": "#9a5a2e",
                               "eye": "#100804"},
            "The brown centipede (Lithobius forficatus), 3 cm long: flat and glossy chestnut; fifteen pairs of legs, one to each trunk segment, "
            "the plates on its back alternately long and short; a flat head with long many-jointed antennae and the poison claws "
            "(forcipules) curving round beneath it; the last pair of legs long, trailing behind as feelers. Its legs step in a wave that "
            "runs back down the body." + TAIL,
            coats=[{"name": "brown"}, {"name": "dark", "body": "#4a2412", "tergite": "#3e1e0e", "head": "#3a1c0c"}], legLen=.12, tris=(12000, 3000))
    n = 16; y = .04
    names = b.chain([[.4, y, 0], [-.44, y, 0]], n, wave=("y", 4, 1.0, .5), r=.03)
    b.head_at, b.head_r = [.45, .04, 0], .06
    b.bone("head", "body", [.42, y, 0], {"shape": "sphere", "size": {"r": .03}}, anim={"axis": "y", "deg": 6, "speed": .5, "phase": 0})
    P = b.chain_pts
    b.ell("head", [.46, y, 0], [.045, .02, .045], "@head", k=.008, bone="head", wet=.6)
    b.eye([.45, y + .008, .038], [.01, .01, .008])
    b.ell("forcBase", [.4, y - .008, 0], [.03, .016, .045], "@head", k=.008)
    b.horn("forcipule", [[.41, y - .012, .03, .012], [.45, y - .014, .045, .01], [.49, y - .014, .03, .006], [.5, y - .014, .01, 0]], "@forc", mirror=True, sides=5)
    b.antenna("beads", [[.49, y + .01, .02], [.56, y + .03, .06], [.66, y + .03, .1], [.74, y + .02, .16]], .005, "@ant", n=18, wave=10, speed=1.0)
    for i in range(1, n):
        p = P[i]; gap = .84 / (n - 1)
        long_ = i % 2 == 1
        b.ell(f"tergite{i}", [p[0] + gap * .1, y + .002, 0], [gap * (.62 if long_ else .5), .016, .05 if long_ else .045], "@tergite" if long_ else "@body",
              k=.006, bone=names[i], wet=.6)
        t = i / (n - 1)
        last = i == n - 1
        if last:
            spec = leg_spec([p[0], y - .005, .04], -70, .07, .09, .09, .007, .006, .004, rise=15, yaw2=-10, yaw3=-5, ground=.025)
        else:
            spec = leg_spec([p[0], y - .005, .04], 25 - 50 * t, .04, .045, .035, .007, .006, .004, rise=20, yaw2=0, yaw3=-5)
        spec["coxa"] = .008; spec["tarsi"] = 2
        b.leg(i, spec, parent=names[i], phase=-i * .9, speed=3.0, swing=10 if not last else 3, lift=12 if not last else 2, sides=4)
    b.save()


if __name__ == "__main__":
    names = sys.argv[1:] or list(SPECIES)
    for n in names: SPECIES[n]()
