# THE PYGMY HIPPOPOTAMUS (Choeropsis liberiensis; 2026-12-21, rework/living3/pygmy_hippo.py). What makes it a pygmy
# hippo, not a small hippo: 0.8 m at the shoulder, 1.6 m head and body, a quarter of the weight; the LEGS LONGER for the
# body (it walks forest trails, not river beds), the back sloping a little forward; a ROUNDER, NARROWER HEAD with smaller
# jaws, the muzzle not wider than the brow; the EYES ON THE SIDES of the head and the nostrils at the snout's front (not
# raised on top as the river hippo's); GLOSSY DARK SLATE skin with a greenish cast, paler grey-pink below and on the
# cheeks. Base: the hippo at .45, the legs lengthened and the head reshaped.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigC_lib import *        # noqa: F401,F403
from l3lib import check, face, index

PATH = "mammals/pygmy-hippo"
F = 0.5
d = load("mammals/hippo")
d["name"] = "pygmy-hippo"
d.pop("mount", None)
scale_def(d, F)
d["headScale"] = 0.9

# ---- the head first (in the hippo's place): rounder, smaller jaws, the eyes on the sides, the nostrils at the front
cr = shape(d, "cranium")["c"][:]
HS = 0.84
def hs(p, fx=1.0): return [round(cr[0] + (p[0] - cr[0]) * HS * fx, 4), round(cr[1] + (p[1] - cr[1]) * HS, 4), round(p[2] * HS, 4)]
for s in shapes(d):
    if s.get("bone") in ("head",) or s.get("id") == "ear":
        if "c" in s and isinstance(s["c"], list): s["c"] = hs(s["c"], 0.9)
        if isinstance(s.get("r"), list): s["r"] = [round(v * HS, 4) for v in s["r"]]
        for k in ("root", "edge"):
            if k in s: s[k] = [hs(p, 0.9) + p[3:] for p in s[k]]
grow(d, "cranium", 1.08, 1.0, 1.0)
grow(d, "muzzle", 0.95, 0.85, 0.72); grow(d, "snoutFront", 0.95, 0.85, 0.72); grow(d, "jaw", 0.9, 0.8, 0.75); grow(d, "jowl", 0.9, 0.85, 0.85)
over(d, "pad", c=[shape(d, "pad")["c"][0], shape(d, "pad")["c"][1], round(shape(d, "pad")["c"][2] * 0.72, 4)]); grow(d, "pad", 0.85, 0.8, 0.85)
mz = shape(d, "muzzle"); sf = shape(d, "snoutFront")
# the nostrils on the snout's front, not raised on top
over(d, "nares", c=[round(sf["c"][0] + sf["r"][0] * 0.55, 4), round(sf["c"][1] + sf["r"][1] * 0.55, 4), 0.025]); grow(d, "nares", 0.55)
over(d, "nostril", c=[round(sf["c"][0] + sf["r"][0] * 0.8, 4), round(sf["c"][1] + sf["r"][1] * 0.6, 4), 0.025])
# the eyes on the sides: the orbit bumps lowered and moved out
e = d["sculpt"]["eyes"]
e["at"] = hs(e["at"], 0.9); e["from"] = hs(e["from"], 0.9)
e["at"] = [round(e["at"][0] - 0.01, 4), round(e["at"][1] - 0.035, 4), round(e["at"][2] + 0.012, 4)]
e["from"] = [round(e["at"][0] - 0.03, 4), round(e["at"][1] - 0.01, 4), 0.0]; e["r"] = round(e["r"] * 1.15, 4)
over(d, "orbit", c=[round(e["at"][0] - 0.01, 4), round(e["at"][1] - 0.004, 4), round(e["at"][2] - 0.018, 4)]); grow(d, "orbit", 0.85)
over(d, "orbitPink", c=[round(e["at"][0], 4), round(e["at"][1] - 0.002, 4), round(e["at"][2] - 0.006, 4)]); grow(d, "orbitPink", 0.8)
# (the rig's head points with it)
H = d["head"]; d["head"] = hs(H[:3], 0.9) + [round(H[3] * HS, 4)]
M = d["muzzle"]; d["muzzle"] = hs(M[:3], 0.9) + hs(M[3:6], 0.9) + [round(v * HS * 0.8, 4) for v in M[6:]]
Ea = d["ears"]; d["ears"] = hs(Ea[:3], 0.9) + hs(Ea[3:6], 0.9) + [round(v * HS, 4) for v in Ea[6:]]
d["eyes"] = list(e["at"]) + [round(e["r"], 4)]
# ---- the trunk: less barrel-wide, the folds lighter
for i in ("barrel", "shoulder", "rump", "belly"): grow(d, i, 1.0, 0.95, 0.86)
grow(d, "flank", 1.0, 0.95, 0.85); over(d, "flank", c=[shape(d, "flank")["c"][0], shape(d, "flank")["c"][1], round(shape(d, "flank")["c"][2] * 0.86, 4)])
grow(d, "neck", 0.95, 0.9, 0.85); grow(d, "throat", 0.95, 0.9, 0.85)
drop(d, "fold2"); grow(d, "fold1", 1.0, 0.92, 0.85)
# ---- the LONGER LEGS: everything above them raised by DY, the leg shapes stretched between the ground and the hips
DY = 0.15
lower_body(d, -DY, d["legs"]["front"][1], d["legs"]["hind"][1])
for s in shapes(d):
    b = s.get("bone") or ""
    if b.startswith("leg"):
        for k in ("ra", "rb"):
            if k in s: s[k] = round(s[k] * 0.86, 4)
        if isinstance(s.get("r"), list): s["r"] = [round(s["r"][0] * 0.88, 4), s["r"][1], round(s["r"][2] * 0.88, 4)]
for i in ("foot", "hfoot"): grow(d, i, 0.88, 1.0, 0.88)
d["legs"]["radii"] = [round(v * 0.86, 4) for v in d["legs"]["radii"]]
# legs a little closer in (a narrower body)
for s in shapes(d):
    b = s.get("bone") or ""
    if b.startswith("leg") or b.startswith("foot"):
        for k in ("c", "a", "b"):
            if k in s and isinstance(s[k], list): s[k] = [s[k][0], s[k][1], round(s[k][2] * 0.88, 4)]
        if "pts" in s: s["pts"] = [[p[0], p[1], round(p[2] * 0.88, 4)] + p[3:] for p in s["pts"]]
for k in ("front", "hind"): d["legs"][k][2] = round(d["legs"][k][2] * 0.88, 4)
# the trunk a little shorter (a rounder pig-shaped barrel): the body shapes and the hind legs drawn forward
for s in shapes(d):
    b = s.get("bone") or "body"
    if b in ("body",) or b.startswith("legH") or b.startswith("footH") or b.startswith("tail"):
        for k in ("c", "a", "b"):
            if k in s and isinstance(s[k], list) and s[k][0] < 0: s[k] = [round(s[k][0] * 0.86, 4)] + s[k][1:]
        if "pts" in s and (b.startswith("legH") or b.startswith("footH")): s["pts"] = [[round(p[0] * 0.86, 4)] + p[1:] for p in s["pts"]]
        if b == "body" and isinstance(s.get("r"), list) and s["c"][0] < 0.2: s["r"] = [round(s["r"][0] * 0.9, 4)] + s["r"][1:]
d["legs"]["hind"][0] = round(d["legs"]["hind"][0] * 0.86, 4); d["rear"][0] = round(d["rear"][0] * 0.86, 4)
d["tail"]["c"] = [round(d["tail"]["c"][0] * 0.86, 4), d["tail"]["c"][1]]
# ---- GLOSSY skin
for s in shapes(d):
    if s.get("color") in ("@skin", "@back", "@flank") and not s.get("op"): s["wet"] = 0.1
d["c"].update({"body": "#383c38", "skin": "#3c403b", "back": "#2e322f", "flank": "#4a4a44", "muzzle": "#3c403b", "ear": "#343834",
               "leg": "#363a36", "tail": "#363a36", "dark": "#2a2c2a", "pink": "#8a7470", "belly": "#7e7068", "front": "#5e5652",
               "lip": "#6e605a", "lid": "#5a4a46", "nail": "#6a645c"})
d["variants"] = {"calf": {"scale": 0.35, "colors": {"skin": "#5a5450", "back": "#4e4844", "flank": "#6a625c"}}}
d["_about"] = ("THE PYGMY HIPPOPOTAMUS (Choeropsis liberiensis; 2026-12-21, code/tools/creaturegen/rework/living3/pygmy_hippo.py): from the "
               "hippo at .45, reshaped -- 0.8 m at the shoulder, 1.6 m head and body; the legs longer for the body, the back sloping a "
               "little forward; a rounder, narrower head with smaller jaws, the eyes on the sides of the head and the nostrils at the "
               "snout's front (not raised on top); glossy dark slate skin, paler grey-pink below and on the cheeks. Variant `calf`. "
               "Written whole by its script.")
save(PATH, d)
index("creatures/" + PATH, "creatures/mammals/")
check("creatures/" + PATH)
if "--shot" in sys.argv:
    face("creatures/" + PATH, "pygmy-hippo", e["at"][0] + 0.06, e["at"][1] - 0.03, 0.6, views="side,q")
