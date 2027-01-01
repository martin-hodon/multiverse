# beetles.py (2026-12-21, rework/living3/): the HERCULES BEETLE and a JEWEL SCARAB on rework/insects/insectlib.py and
# beetles.py's shared pieces (six(), the stag beetle's plan) -- imported, never edited. `python3 beetles.py [names]
# [--shot VIEWS]` writes assets/creatures/others/<name>.json whole and lists it in assets/index.json (under the lock).
# Written in body lengths (insectlib: x forward, y up, z left, the body 1 long).
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "insects"))
from l3lib import check, shot, index
import insectlib
insectlib.HERE = HERE   # (Bug.save keeps its framing file in <HERE>/views: this group's folder, not the insects')
from insectlib import Bug, hull, add, nrm
import importlib.util as _iu   # (the insects' beetles.py: this file has its name, so loaded by path)
_spec = _iu.spec_from_file_location("ins_beetles", os.path.join(HERE, "..", "insects", "beetles.py")); _ib = _iu.module_from_spec(_spec); _spec.loader.exec_module(_ib)
six = _ib.six

TAIL = " Written whole by code/tools/creaturegen/rework/living3/beetles.py on rework/insects/insectlib.py (six jointed legs on a tripod gait, the antennae on bones of their own)."

# ---------------------------------------------------------------------------------------------------------------------
# HERCULES BEETLE (Dynastes hercules, the male up to 17 cm with its horn, the body ~9 cm): the longest beetle. The male's
# THORACIC HORN -- out of the pronotum's front, long, arching forward and down, a fringe of rust-brown hair beneath and
# two teeth -- over the HEAD HORN curving up to meet it (teeth along its top): a pair of pincers. Glossy BLACK head,
# pronotum, horns and legs; broad domed WING CASES olive-khaki to yellowish (they darken in damp air), with scattered
# BLACK SPOTS. Long legs, the tarsi long with hooked claws; short clubbed antennae. Variant: the female (no horns,
# dark brown, the wing cases rough and hairy, 7 cm).
def hercules():
    b = Bug("hercules-beetle", .085, {"elytra": "#a69a5a", "pronotum": "#0e0c0b", "head": "#110f0d", "horn": "#0c0a09", "hair": "#7a4a22",
                                      "spot": "#141210", "suture": "#4a4428", "leg": "#0e0c0b", "tarsus": "#1c1612", "spine": "#3a2a1e", "ant": "#2a1e16", "eye": "#1a1410",
                                      "under": "#1a1410", "edge": "#7a7040"},
            "The Hercules beetle (Dynastes hercules), the longest beetle: a male's body 9 cm, 17 with his horn. Out of the pronotum's front the "
            "long glossy black THORACIC HORN arches forward and down, a fringe of rust-brown hair beneath it and two teeth; under it the HEAD "
            "HORN curves up to meet it, toothed along its top -- a pair of pincers for prising rivals off branches. Glossy black head, "
            "pronotum and legs; broad domed wing cases olive-khaki (darker when damp) with scattered black spots; long legs with hooked "
            "claws; short clubbed antennae. Coats: khaki, yellowish, dark (damp). Variant: the female (no horns, dark brown, rough "
            "hairy wing cases, 0.8 the size). Rain forests of Central and South America and the Lesser Antilles." + TAIL,
            coats=[{"name": "khaki"}, {"name": "khaki"}, {"name": "yellowish", "elytra": "#c4b064", "edge": "#8a7a40"},
                   {"name": "dark (damp)", "elytra": "#4a4228", "spot": "#100e0c", "edge": "#3a3420"}],
            variants={"female": {"params": {"male": False, "female": True}, "scale": .8,
                                 "colors": {"elytra": "#3a2a1c", "pronotum": "#2a1e14", "head": "#241a12", "spot": "#3a2a1c", "edge": "#3a2a1c"}}},
            params={"male": True, "female": False}, legLen=.55, tris=(14000, 3200))
    y = .24
    b.trunk(body=[.14, y], head=[.33, y - .04], r=.12)
    b.head_at, b.head_r = [.42, .2, 0], .2
    b.ell("under", [-.1, .13, 0], [.42, .08, .24], "@under", k=.03)
    b.elytra(hull(.1, -.56, .27, .2, y + .02, shoulder=.95, peak=.42, tip=.5, hshoulder=.92, hpeak=.42, htip=.55), "@elytra", k=.014,
             suture="@suture", suture_r=.006, wet=.55)
    b.line("elyEdge", [b.on_sweep("elytra", .08 - .6 * t / 10, 88) for t in range(11)], .018, "@edge", mirror=True)
    rng = random.Random(7)
    pts = []
    for _ in range(400):
        x, a = rng.uniform(-.48, .04), rng.uniform(8, 80)
        if all(abs(x - p) > .06 or abs(a - q) > 14 for p, q in pts): pts.append((x, a))
    for i, (x, a) in enumerate(pts[:16]):
        s = rng.uniform(.022, .038)
        b.spot(f"spot{i}", b.on_sweep("elytra", x, a), None, "@spot", mirror=True, rr=[s, s * .9, s * 1.1], kc=s * .3)
    # the pronotum: a broad glossy dome, its front rising into the horn's root
    b.ell("pronotum", [.2, .25, 0], [.13, .13, .23], "@pronotum", k=.02, wet=.85)
    q = b.ell("pronHump", [.27, .32, 0], [.08, .08, .1], "@pronotum", k=.03, wet=.85); q["when"] = "male"
    # the THORACIC HORN: up and forward from the pronotum, arching down to its tip, two teeth, the hair fringe beneath
    TH = [[.26, .35, 0, .075], [.38, .42, 0, .058], [.52, .46, 0, .048], [.68, .47, 0, .042], [.84, .44, 0, .036],
          [.97, .39, 0, .028], [1.06, .32, 0, .018], [1.1, .26, 0, .006]]
    q = b.horn("hornT", TH, "@horn", sides=10, wet=.9); q["when"] = "male"
    def th_at(t):
        i = min(len(TH) - 2, int(t * (len(TH) - 1))); f = t * (len(TH) - 1) - i
        return [TH[i][k] + (TH[i + 1][k] - TH[i][k]) * f for k in range(4)]
    for j, t in enumerate((.42, .62)):   # two teeth on the underside, pointing down and a little back
        p = th_at(t)
        q = b.horn(f"hornTtooth{j}", [[p[0], p[1] - p[3] * .3, 0, .02], [p[0] - .005, p[1] - p[3] - .02, 0, .012], [p[0] - .015, p[1] - p[3] - .05, 0, 0]],
                   "@horn", sides=6)
        q["when"] = "male"
    # the fringe of rust-brown hair under the horn's front two thirds: one furred tube hugging its underside
    q = b.tube("hornHair", [[th_at(t)[0], th_at(t)[1] - th_at(t)[3] * .75, 0, .024 * (1 - .5 * abs(t - .62) / .4)] for t in [.3 + .62 * j / 8 for j in range(9)]],
               "@hair", k=.008, hair=.9)
    q["when"] = "male"
    # the head, low and small; the HEAD HORN up to meet the thoracic one, teeth on its top
    b.ell("head", [.38, .17, 0], [.07, .06, .09], "@head", k=.012, bone="head", wet=.6)
    b.eye([.38, .18, .08], [.028, .028, .026])
    HH = [[.42, .17, 0, .042], [.55, .17, 0, .036], [.68, .19, 0, .03], [.8, .23, 0, .024], [.9, .28, 0, .016], [.96, .32, 0, .008], [.985, .345, 0, 0]]
    q = b.horn("hornH", HH, "@horn", sides=8, bone="head", wet=.9); q["when"] = "male"
    for j, x in enumerate((.6, .72)):
        yy = .19 + (x - .55) * .3 + .03
        q = b.horn(f"hornHtooth{j}", [[x, yy - .01, 0, .016], [x + .01, yy + .02, 0, .01], [x + .02, yy + .04, 0, 0]], "@horn", sides=6, bone="head")
        q["when"] = "male"
    q = b.ell("headF", [.45, .16, 0], [.05, .045, .07], "@head", k=.012, bone="head"); q["when"] = "female"
    b.antenna("fan", [[.42, .15, .06], [.46, .14, .1], [.48, .14, .12]], .01, "@ant", n=6, leaves=3, leaf={"len": .045, "w": .016, "spread": 25, "aspect": .35}, wave=6)
    b.palp([[.43, .12, .04], [.47, .1, .05], [.5, .09, .05]], .01, "@ant")
    # (round 2: the legs read as flat straight planks) -- slimmer round segments (10 sides), the femur nearly level, the
    # tibia toothed along its outer edge and ending in spurs, the TARSUS a beaded chain of five segments ARCHED off the
    # ground (its middle lifted) to a big hooked CLAW
    L3 = six((.2, .04, -.1), .14, (.09, .11, .11), [(.25, .31, .3), (.25, .29, .27), (.29, .33, .29)], [(.034, .024, .011)] * 3,
             rise=(18, 20, 20), yaw2=(18, 4, -10), yaw3=(16, 4, -18),
             extra=({"spines": 5, "spine_len": .024, "pads": True, "claw": .03, "spinecol": "@spine"},
                    {"spines": 4, "spine_len": .02, "pads": True, "claw": .028, "spinecol": "@spine"},
                    {"spines": 4, "spine_len": .02, "pads": True, "claw": .028, "spinecol": "@spine"}))
    for sp in L3:   # the tarsus' arch: its middle lifted a little off the straight line ankle -> claw
        A, F = sp["ankle"], sp["foot"]; sp["mid"] = [(A[0] + F[0]) / 2, (A[1] + F[1]) / 2 + .03, (A[2] + F[2]) / 2]
        sp["col"] = ("@leg", "@leg", "@tarsus")
    b.legs(L3, speed=1.1, swing=12, lift=12, sides=10)
    return b

# ---------------------------------------------------------------------------------------------------------------------
# JEWEL SCARAB (Chrysina resplendens, 2.8 cm): a rounded convex oval like a big ladybird's, flatter beneath, the whole
# beetle MIRROR-METALLIC GOLD -- wing cases, pronotum, head and legs -- the gold shading darker coppery at the edges and
# in the hollows (the engine has no metal: a bright gold, a pale highlight band along the top and coppery edges stand
# for it). A small head, short clubbed antennae; the legs long-tarsied, gold-green. Coats: gold (resplendens), green
# with silver stripes (Chrysina gloriosa), silver (C. chrysargyrea).
def jewel_scarab():
    b = Bug("jewel-scarab", .028, {"elytra": "#d8b23a", "pronotum": "#d4ac34", "head": "#c09a2c", "hi": "#f6e7a2", "edge": "#9a6a1e",
                                   "leg": "#a8862a", "tarsus": "#9a8a2a", "ant": "#4a3a16", "eye": "#1a140a", "suture": "#a07a22",
                                   "under": "#8a6a20", "stripe": "#d4d8d0"},
            "A jewel scarab (Chrysina resplendens), 2.8 cm long: a rounded convex oval, flat beneath, the whole beetle mirror-metallic "
            "GOLD -- wing cases, pronotum, head and legs -- darker coppery at the edges (a pale highlight band along its top stands for the "
            "mirror: the engine has no metal); a small head with short clubbed antennae; long-tarsied gold-green legs. Coats: gold "
            "(C. resplendens), green with silver stripes (C. gloriosa), silver (C. chrysargyrea). Mountain cloud forests of Central "
            "America (Costa Rica, Panama; C. gloriosa north to Arizona)." + TAIL,
            coats=[{"name": "gold"}, {"name": "gold"},
                   {"name": "gloriosa (green, silver stripes)", "params": {"stripes": True}, "elytra": "#4aa43c", "pronotum": "#4aa43c", "head": "#3e9434",
                    "hi": "#b4e0a0", "edge": "#2a6a2a", "leg": "#3a8a3a", "suture": "#d4d8d0", "under": "#2a5a2a"},
                   {"name": "silver (chrysargyrea)", "elytra": "#c8ccc8", "pronotum": "#c4c8c4", "head": "#b4b8b4", "hi": "#f4f6f4", "edge": "#7a8a7a",
                    "leg": "#9aa49a", "suture": "#9aa49a", "under": "#6a7a6a"}],
            params={"stripes": False}, legLen=.45, tris=(12000, 2800))
    y = .18
    b.trunk(body=[.16, y], head=[.3, y - .02], r=.1)
    b.head_at, b.head_r = [.38, .15, 0], .12
    b.ell("under", [-.05, .1, 0], [.4, .06, .26], "@under", k=.02)
    b.elytra(hull(.13, -.48, .3, .24, y + .01, shoulder=.85, peak=.45, tip=.3, hshoulder=.82, hpeak=.45, htip=.28), "@elytra", k=.016,
             suture="@suture", suture_r=.005, wet=.95)
    b.line("elyHi", [b.on_sweep("elytra", .06 - .46 * t / 8, 26) for t in range(9)], .035, "@hi", mirror=True)
    for j, a in enumerate((18, 40, 62)):
        q = b.line(f"stripe{j}", [b.on_sweep("elytra", .1 - .54 * t / 10, a) for t in range(11)], .012, "@stripe", mirror=True)
        q["when"] = "stripes"
    b.ell("pronotum", [.22, .2, 0], [.1, .1, .22], "@pronotum", k=.02, wet=.95)
    b.spot("pronHi", [.22, .3, .08], None, "@hi", mirror=True, rr=[.05, .03, .05])
    b.line("pronEdge", [[.16, .17, .22], [.22, .17, .215], [.28, .16, .18], [.31, .15, .12]], .02, "@edge", mirror=True)
    b.horn("scutellum", [[.15, .27, 0, .05], [.09, .27, 0, .03], [.04, .265, 0, 0]], "@pronotum", aspect=.25, up=[0, 1, 0], sides=8)
    b.ell("head", [.36, .14, 0], [.06, .05, .09], "@head", k=.012, bone="head", wet=.9)
    b.ell("clypeus", [.42, .13, 0], [.03, .035, .07], "@head", k=.008, bone="head", wet=.9)
    b.eye([.36, .14, .085], [.025, .028, .024])
    b.antenna("fan", [[.4, .13, .06], [.44, .14, .1], [.46, .14, .12]], .009, "@ant", n=6, leaves=3, leaf={"len": .045, "w": .016, "spread": 25, "aspect": .35}, wave=6)
    col = ("@leg", "@leg", "@tarsus")
    b.legs(six((.2, .06, -.06), .1, (.08, .1, .1), [(.18, .2, .22), (.2, .22, .24), (.23, .26, .26)], [(.032, .024, .012)] * 3,
               extra=({"spines": 3, "col": col}, {"spines": 2, "col": col}, {"spines": 2, "col": col})), speed=1.3, swing=12, lift=12)
    return b

SP = {"hercules-beetle": hercules, "jewel-scarab": jewel_scarab}
if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a in SP] or list(SP)
    for n in names:
        SP[n]().save(index=False)
        index(f"creatures/others/{n}", "creatures/others/")
        check(f"creatures/others/{n}")
        if "--shot" in sys.argv:
            shot(f"creatures/others/{n}", n, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,top,head")
