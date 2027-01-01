# THE GIANT ELK, "Irish elk" (Megaloceros giganteus; 2026-12-20, rework/icemam/giant_elk.py, on ungulates/ulib.py -- imported):
# EXTINCT -- a giant DEER (not an elk nor a moose: closest to the fallow deer), Pleistocene Eurasia from Ireland to Lake
# Baikal, ~400,000 to ~7,700 years ago (the last in western Siberia); most skeletons come from Irish lake marls. A stag
# ~2.1 m at the shoulder, ~600 kg; a red deer's build made heavier -- a deep body, a strong neck and a high SHOULDER HUMP
# (the muscles that carried the antlers), the back falling to a lower rump, long legs; a rather small DEER head (no moose
# nose: a straight, fairly narrow face and a neat muzzle); and the ANTLERS -- the largest of any deer, up to 3.6 m across
# and 40 kg: from each pedicle a short round BEAM going straight out sideways, a forward BROW TINE (often a little
# palmate) close to the base, then the beam widening into a huge flat PALM held out to the side and tilted up and back,
# with a row of tines along its back edge and at its outer end. Cave paintings (Cougnac, Chauvet) show the coat: pale
# fawn-grey, a DARK HUMP, a dark stripe down from the withers across the shoulder, a dark band round the neck and throat,
# a dark line along the back. Coats: painted (as Cougnac), plainer; hind (no antlers); fawn (calf).
# Written in the manner of ungulates/gen.py's moose(): the deer frame, its own rig numbers, the trunk/neck/head by hand,
# the chamois' legs mapped on (ulib.legs_from), the deer's ear mapped (ulib.ear_onto), the antlers as a flattened `horn`
# beam, a palm `fin` sheet (ulib.palm_fin, its tines `horn`s on the rim) and a brow tine, roots sunk (plib.sink_horns).
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "ungulates"))
os.environ.setdefault("PREHIST_TMP", "/home/martin/store/apps/multiverse/temp/shots/species2/icemam")
from ulib import *   # noqa  (Shapes, joints, probe, legs_from, load_species, ear_onto, Plane, palm_fin, curve_horn, sink_horns, ray_hit, R4, crs ...)
import ilib


def eye_on(d, S, x, y, r, zin=0.3, **kw):
    """the sculpt's eye on the skin at (x, y): a ray in from the side (ungulates/gen.py's)"""
    hit = ray_hit(d, S, [x, y, zin + 1.0], [x, y, 0.0])
    z = round(hit[2], 4)
    d["sculpt"]["eyes"] = {"at": [round(x, 4), round(y, 4), z], "from": [round(x - 0.15, 4), round(y, 4), 0], "r": r, **kw}
    return z


d = {
    "name": "giant-elk", "shy": 10, "graze": 0.8, "rest": 0.7, "use": "creatures/frames/deer", "print": "cloven",
    "params": {"s": 1.7, "bulk": 1.05, "bull": True, "cow": False},
    "headScale": 1, "headTurn": 12,
    "colors": {"body": "#a68c6a", "back": "#7a644c", "belly": "#d0c0a4", "front": "#9a8262", "neck": "#5a4636", "hump": "#4a3a2c",
               "head": "#9a8264", "face": "#8e7658", "muzzle": "#6e5a48", "lip": "#5a4a3c", "chin": "#c8b89c", "nose": "#1d1714",
               "ear": "#8a7458", "earIn": "#c0ac90", "limb": "#9a8262", "upleg": "#8a7254", "leg": "#7a644e", "foot": "#2a2420",
               "tail": "#7a644c", "tailc": "#7a644c", "eye": "#1a120c", "lid": "#2a1f18", "antler": "#b49a72", "antlerTip": "#ece2cc", "antlerBase": "#6e5236", "antlerEdge": "#e2d4b6",
               "stripe": "#3e3024", "rumpP": "#d8c8ae", "mane": "#4a3a2c"},
    "legs": {"front": [0.46, 1.24, 0.21, 0.2], "hind": [-0.66, 1.26, 0.2, 0.6]},
    "rear": [-0.56, 1.42, 0, 0.62, 0.42, 0.36], "front": [0.3, 1.5, 0, 0.72, 0.48, 0.38],
    "neck": [0.64, 1.66, 0, 1.0, 1.98, 0, 0.3, 0.2],
    "head": [1.08, 2.0, 0, 0.15],
    "muzzle": [1.13, 1.95, 0, 1.5, 1.7, 0, 0.11, 0.075],
    "nose": [1.52, 1.68, 0, 0.055],
    "ears": [1.04, 2.08, 0.08, 0.95, 2.16, 0.3, 0.07, 0.022],
    "eyes": [1.2, 1.96, 0.1, 0.022],
    "tail": {"c": [-1.02, 1.6], "R": 0.12, "a0": 0, "a1": -1.0, "r1": 0.045, "r2": 0.03, "n": 3, "sway": 12, "speed": 0.8},
}
d["sculpt"] = {"keep": [], "mesh": {"tris": [9000, 2600], "focus": {"head": 4}, "symmetric": True},
               "shade": {"on": "@body", "back": 0.85, "belly": 1.1}, "shape": []}
J = joints(d)
S = Shapes(); C = {"pat": "coarse", "hair": 0.12}
# ---- the trunk: deep, a high HUMP over the shoulders, the back falling to a lower rump
S.ell("chest", [0.34, 1.46, 0], [0.44, 0.4, 0.33], "@body", k=0.12, **C)
S.ell("withers", [0.22, 1.78, 0], [0.42, 0.2, 0.23], "@hump", k=0.12, rot=[0, 0, -8], **C)
S.ell("hump", [0.28, 1.92, 0], [0.34, 0.15, 0.17], "@hump", k=0.14, rot=[0, 0, -10], **C)
S.ell("barrel", [-0.16, 1.48, 0], [0.58, 0.34, 0.37], "@body", k=0.12, rot=[0, 0, -4], **C)
S.ell("loin", [-0.46, 1.58, 0], [0.32, 0.16, 0.28], "@back", k=0.12, rot=[0, 0, 4], **C)
S.ell("rump", [-0.66, 1.52, 0], [0.28, 0.24, 0.27], "@body", k=0.1, rot=[0, 0, 12], **C)
S.ell("haunch", [-0.68, 1.42, 0.13], [0.22, 0.26, 0.14], "@body", k=0.08, mirror=True, **C)
S.ell("belly", [-0.1, 1.28, 0], [0.5, 0.16, 0.3], "@belly", k=0.1, kc=0.06, **C)
S.ell("girth", [0.38, 1.2, 0], [0.26, 0.15, 0.24], "@belly", k=0.1, kc=0.06, **C)
S.ell("scapula", [0.42, 1.56, 0.2], [0.09, 0.27, 0.1], "@body", k=0.08, rot=[0, 0, 25], mirror=True, **C)
S.ell("breast", [0.62, 1.38, 0.09], [0.14, 0.19, 0.12], "@front", k=0.08, rot=[0, 0, 12], mirror=True, **C)
# ---- the neck: thick and strong, carried up at ~45 degrees, a dark collar; a shaggy throat
S.ell("neckBase", [0.64, 1.68, 0], [0.28, 0.3, 0.25], "@neck", k=0.12, rot=[0, 0, 45], **C)
S.ell("neck", [0.84, 1.84, 0], [0.27, 0.19, 0.17], "@neck", bone="neck", k=0.1, rot=[0, 0, 42], **C)
S.ell("crest", [0.72, 2.0, 0], [0.22, 0.07, 0.08], "@mane", bone="neck", k=0.08, rot=[0, 0, 30], pat="shag", hair=0.3)
S.ell("throat", [0.96, 1.72, 0], [0.13, 0.15, 0.12], "@neck", bone="neck", k=0.08, pat="shag", hair=0.3)
# ---- the legs (the chamois' stretched)
for s in legs_from(J, (2.0, 1.9), fx=(2.2, 2.15), cols={"@limb": "@body"}, pat="coarse", hair=0.12):
    if s["color"] != "@foot": s["kc"] = 0.07
    S.append(s)
# ---- the head: a DEER's -- a rounded crown, a straight fairly narrow face, a neat muzzle with a dark nose pad
H = "head"
S.ell("cranium", [1.08, 2.02, 0], [0.13, 0.12, 0.11], "@head", bone=H, k=0.05, rot=[0, 0, -30])
S.ell("pedicle", [1.07, 2.1, 0.075], [0.05, 0.045, 0.05], "@head", bone=H, k=0.03, mirror=True, when="bull")
S.ell("face", [1.27, 1.86, 0], [0.24, 0.085, 0.075], "@face", bone=H, k=0.05, rot=[0, 0, -40])
S.ell("cheek", [1.13, 1.9, 0.06], [0.11, 0.09, 0.06], "@head", bone=H, k=0.05, mirror=True)
S.ell("muzzleB", [1.45, 1.7, 0], [0.085, 0.07, 0.065], "@muzzle", bone=H, k=0.04, rot=[0, 0, -40])
S.ell("noseP", [1.51, 1.66, 0], [0.04, 0.045, 0.05], "@nose", bone=H, k=0.02, kc=0.01, rot=[0, 0, -40], wet=0.4)
S.ell("jaw", [1.25, 1.77, 0.04], [0.2, 0.05, 0.04], "@head", bone=H, k=0.04, rot=[0, 0, -40], mirror=True)
S.ell("chin", [1.41, 1.63, 0], [0.05, 0.028, 0.04], "@muzzle", bone=H, k=0.03, rot=[0, 0, -40])
S.ell("nostril", [1.53, 1.68, 0.03], [0.02, 0.008, 0.012], "@nose", bone=H, k=0.006, op="sub", rot=[0, 20, -50], mirror=True)
S.ell("mouth", [1.46, 1.6, 0], [0.06, 0.005, 0.05], "@nose", bone=H, k=0.006, op="sub", rot=[0, 0, -40])
# ---- the tail: short, a pale rump patch round it
S.ell("tailDock", [-0.88, 1.62, 0], [0.06, 0.05, 0.05], "@back", k=0.04, rot=[0, 0, 30], **C)
S.tube("tail", [[-0.89, 1.64, 0, 0.045], [-0.95, 1.6, 0, 0.042], [-0.99, 1.52, 0, 0.034], [-1.0, 1.45, 0, 0.016]], "@tailc", bone="tail", k=0.02, **C)
# ---- the markings (Cougnac's): a dark stripe from the withers down across the shoulder, a dark line along the back,
#      the dark collar (the neck's colour) and hump, a pale rump patch
S.append({"id": "shoulderStripe", "type": "ell", "op": "paint", "c": [0.38, 1.55, 0], "r": [0.05, 0.36, 0.5], "rot": [0, 0, -28], "kc": 0.03, "color": "@stripe"})
S.append({"id": "backLine", "type": "ell", "op": "paint", "c": [-0.25, 1.78, 0], "r": [0.6, 0.06, 0.08], "rot": [0, 0, -4], "kc": 0.03, "color": "@stripe"})
S.append({"id": "rumpPatch", "type": "ell", "op": "paint", "c": [-0.86, 1.52, 0], "r": [0.06, 0.16, 0.16], "kc": 0.04, "color": "@rumpP"})
# ---- the eye, the ears
eye_on(d, S, 1.2, 1.96, 0.021, iris="@eye", pupil="bar", lid="@lid", sink=0.45)
ears = load_species("mammals/deer")
e0 = next(p for p in ears["sculpt"]["shape"] if p["id"] == "ear")
T = ray_hit(d, S, [1.04, 2.04, 0.0], [1.04, 2.2, 0.3]); T = add(T, nrm([0, 0.5, 1.0]), -0.012)
ear = ear_onto(e0, T, [-0.35, 0.35, 1.0], [1.0, 0.15, 0.3], 1.05, 1.0)

# ---- THE ANTLERS (the stag's): from each pedicle a short round BEAM straight out sideways (a little up and back), a
#      BROW TINE forward off its base, then the beam widening into the PALM -- one great dished sheet held out to the
#      side and tilted up and back, its front edge smooth, a row of tines along its back edge and three round its end
B = [1.07, 2.12, 0.08]
L = nrm([-0.16, 0.3, 1.0])                       # (the beam's way: out, up a little, back a little)
def plane(e1):
    n = nrm(crs(L, e1)); n = n if n[1] > 0 else mul(n, -1)
    return Plane(B, n, e1)
pm = plane([-math.cos(math.radians(38)), math.sin(math.radians(38)), 0])   # (the palm's plane: through the beam, tipped up and back)
A = {"mirror": True, "when": "bull"}
BV = [(-0.05, 0.05, 1.0), (0.0, 0.052, 1.0), (0.08, 0.048, 1.0), (0.16, 0.045, 0.95), (0.24, 0.043, 0.85), (0.32, 0.04, 0.7),
      (0.4, 0.036, 0.6), (0.48, 0.03, 0.55), (0.54, 0.02, 0.55), (0.58, 0.0, 0.55)]
beam = curve_horn("beam", [R4(pm.p3(0, v)) + [r, a] for v, r, a in BV], "@antlerBase", mirror=True, up=R4(pm.n), tip="@antler", tipAt=0.45, when="bull")
root = [pm.p3(0, v) for v in (0.3, 0.38, 0.46, 0.53)]
palm, pt = palm_fin(pm, "palm", root, [
    ("p", 0.06, 0.27, 1.0), ("p", 0.14, 0.3, 1.0), ("p", 0.22, 0.38, 1.0),
    ("t", "palmT0", 0.27, 0.48, 8, 0.024, 0.22, 10, 0.25),
    ("p", 0.3, 0.6, 1.0),
    ("t", "palmT1", 0.33, 0.72, 12, 0.024, 0.26, 8, 0.25),
    ("p", 0.36, 0.84, 1.0),
    ("t", "palmT2", 0.38, 0.96, 18, 0.024, 0.28, 6, 0.25),
    ("p", 0.38, 1.08, 1.0),
    ("t", "palmT3", 0.37, 1.18, 28, 0.022, 0.26, 4, 0.2),
    ("p", 0.33, 1.28, 1.0),
    ("t", "palmT4", 0.27, 1.36, 48, 0.021, 0.22, 0, 0.15),
    ("p", 0.2, 1.42, 1.0),
    ("t", "palmT5", 0.12, 1.47, 70, 0.02, 0.2, -6, 0.1),
    ("p", 0.04, 1.48, 1.0),
    ("t", "palmT6", -0.03, 1.44, 100, 0.019, 0.16, -10, 0.1),
    ("p", -0.07, 1.36, 1.0), ("p", -0.09, 1.2, 1.0), ("p", -0.09, 1.0, 1.0), ("p", -0.08, 0.82, 1.0), ("p", -0.06, 0.66, 1.0), ("p", -0.03, 0.56, 1.0)],
    "@antlerBase", thick=0.048, slope=1.2, swell=(0.07, 0.16, 1.2), bt=1.3, n=130, across=8, extra=dict(A))
palm["face"] = R4(pm.n); palm["cup"] = 0.14
# (BONE SHADING, round 2: brown at the base, paling out toward the tines -- `tip` along the sheet from its root -- and a
#  pale worn band round the whole rim on both faces; thicker, with a swollen body, so it reads as bone, not paper)
palm.update({"tip": "@antler", "tipAt": 0.35, "rim": 0.05, "rimColor": "@antlerEdge"})
tines = [curve_horn(t, P, "@antlerEdge", mirror=True, up=R4(pm.n), tip="@antlerTip", tipAt=0.4, when="bull") for t, P in pt]
# the BROW TINE: off the beam's base, forward and up, a little flattened
b0 = pm.p3(0, 0.07)
brow = curve_horn("browT", [R4(add(b0, [-0.02, -0.01, 0])) + [0.032, 0.7], R4(b0) + [0.034, 0.7], R4(add(b0, [0.1, -0.01, 0.04])) + [0.03, 0.62],
                            R4(add(b0, [0.21, -0.0, 0.07])) + [0.026, 0.6], R4(add(b0, [0.31, 0.03, 0.08])) + [0.02, 0.62],
                            R4(add(b0, [0.39, 0.08, 0.075])) + [0.012, 0.7], R4(add(b0, [0.43, 0.13, 0.07])) + [0.0, 0.8]],
                  "@antler", mirror=True, up=[0, 1, 0], tip="@antlerTip", tipAt=0.6, when="bull")
sink_horns(d, [beam])
d["sculpt"]["shape"] = list(S) + [beam, palm, brow] + tines + [ear]
d["variants"] = {
    "hind": {"params": {"bull": False, "cow": True}, "scale": 0.85,
             "colors": {"hump": "#7a644c", "neck": "#8a7458", "mane": "#7a644c", "stripe": "#6a5644"}},
    "fawn": {"params": {"bull": False, "cow": False}, "scale": 0.45,
             "colors": {"body": "#9a7a56", "hump": "#8a6c4e", "neck": "#8a6c4e", "mane": "#8a6c4e", "stripe": "#8a6c4e", "back": "#8a6c4e"}}}
d["_variants"] = ("VARIANTS (species.js variantDef): `hind`, the female -- .85 the stag's size, no antlers, the dark marks faint; "
                  "`fawn`, .45, no antlers, a plain brown coat")
d["coats"] = [{"name": "painted"}, {"name": "painted"},
              {"name": "plainer", "hump": "#6a5440", "neck": "#76604a", "stripe": "#6a5644", "mane": "#6a5440"},
              {"name": "darker", "body": "#8a7254", "front": "#806a4e", "back": "#6a5440", "hump": "#3a2c22", "neck": "#45362a"}]
d["_coats"] = "COATS: painted (pale fawn-grey, dark hump, collar and shoulder stripe, as at Cougnac); plainer; darker"
d["sculpt"]["_about"] = d["_about"] = (
    "the GIANT ELK or Irish elk, Megaloceros giganteus (2026-12-20, code/tools/creaturegen/rework/icemam/giant_elk.py, on ungulates/ulib.py, "
    "the deer frame): EXTINCT -- a giant deer of Pleistocene Eurasia from Ireland to Siberia, ~400,000 to ~7,700 years ago. A stag "
    "~2.1 m at the shoulder: a red deer's build made heavy -- a deep body, a strong neck carried up, a high SHOULDER HUMP falling to a "
    "lower rump, long legs (the chamois' mapped on); a small DEER head (straight narrow face, neat muzzle, dark nose pad, no moose "
    "nose); the ANTLERS ~3.3 m across (`when: bull`, mirrored): a short round beam (a flattened `horn`) straight out sideways, a "
    "forward BROW TINE off its base, and the great PALM (a dished `fin` sheet, ulib.palm_fin) held out to the side tilted up and "
    "back, a smooth front edge and seven tines (`horn`s) along its back edge and round its end; the coat as the cave painters "
    "saw it -- pale fawn-grey, a dark hump and collar, a dark stripe from the withers across the shoulder, a dark back line, a "
    "pale rump patch. Variants hind (no antlers) and fawn; coats painted, plainer, darker. Region: none (extinct; Europe and the north).")
dirn = "mammals"
import dlib as _dl  # noqa  (dozen/dlib through ilib's path: one shape a line)
ilib.dlib.save("mammals/giant-elk", d)
ilib.reg("giant-elk")
ilib.check("giant-elk")
if "--shot" in sys.argv: ilib.render("giant-elk", sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
