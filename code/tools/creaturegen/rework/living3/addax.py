# THE ADDAX (Addax nasomaculatus; 2026-12-21, rework/living3/addax.py). The Sahara's white antelope: what makes it an
# addax and not a sable or oryx: STOCKY and low-slung for its size (1.05 m at the shoulder, heavy body on shortish
# legs), the coat NEAR-WHITE (in winter the neck and head grey-brown), a dark brown FORELOCK tuft on the forehead between
# the horns, a WHITE X/BAND across the face below the eyes over a brown nose patch, white muzzle; short white ears;
# a short shaggy brown fringe on the throat; LONG THIN TWISTED SPIRAL HORNS (both sexes, 1.5-3 loose twists, ~0.8 m),
# up and back and out; BROAD SPLAYED HOOVES for sand; a short tufted tail. Base: the impala (deer frame and sculpt) at
# 1.15, made heavier, as rework/living3/sable.py does (bigmam/bigC_lib). The horn is kudu.py's spiral_horn (copied: the
# kudu's script writes its asset when imported).
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigC_lib import *        # noqa: F401,F403
from l3lib import check, face, index

PATH = "mammals/addax"
F = 1.15
d = load("mammals/impala")
d["name"] = "addax"
d["params"] = {"s": round(0.74 * F, 4), "bulk": 1.08, "horns": True}
scale_sculpt(d["sculpt"], F)
d["shy"] = 8; d["graze"] = 1.0
drop(d, "tuft", "tailStripe", "rumpB", "rumpPatch", "gland", "horn0", "browW")
for k in ("low", "lowAt"): d["sculpt"].get("shade", {}).pop(k, None)
# the rig's frame expressions evaluated (so the legs can be cut short: bigC_lib.lower_body, as mammalsA/saiga.py does)
P = {**frame("deer")["params"], **d["params"]}
for k in ("neck", "head", "muzzle", "nose", "ears", "eyes", "tail", "legs"):
    if k in d: d[k] = ev(d[k], P)

# ---- STOCKY: the trunk deeper and broader, the neck thicker
for i, (fx, fy, fz) in {"chest": (1.0, 1.12, 1.15), "girth": (1.0, 1.12, 1.15), "barrel": (1.0, 1.12, 1.15), "belly": (1.0, 1.1, 1.15),
                        "withers": (1.0, 1.1, 1.1), "rump": (1.05, 1.1, 1.15), "loin": (1.0, 1.08, 1.12), "haunch": (1.05, 1.1, 1.12),
                        "neck": (1.0, 1.2, 1.2), "neckBase": (1.0, 1.12, 1.12), "throat": (1.05, 1.15, 1.15)}.items():
    grow(d, i, fx, fy, fz)
move(d, "chest", 0, -0.018, 0); move(d, "girth", 0, -0.018, 0); move(d, "barrel", 0, -0.012, 0); move(d, "belly", 0, -0.01, 0)
d["neck"][6] = round(0.18 * P["s"] * P["bulk"], 4); d["neck"][7] = round(0.14 * P["s"] * P["bulk"], 4)
# the legs SHORTER (a stocky desert antelope): everything above them down 8 cm
lower_body(d, 0.14, d["legs"]["front"][1], d["legs"]["hind"][1])   # (round 2: 14 cm)
# the legs a little stouter, the HOOVES broad and splayed (wider, longer)
for s_ in d["sculpt"]["shape"]:
    if s_["id"] in ("cannon", "hcannon", "fetlock", "hfetlock", "pastern", "hpastern", "tendon", "htendon") and s_.get("type") == "cone":
        s_["ra"] = round(s_["ra"] * 1.7, 5); s_["rb"] = round(s_["rb"] * 1.7, 5)
    elif s_["id"] in ("forearm", "gaskin") and s_.get("type") == "cone":
        s_["ra"] = round(s_["ra"] * 1.22, 5); s_["rb"] = round(s_["rb"] * 1.3, 5)
for i in ("knee", "fetlock", "hfetlock", "hock", "hockPt"): grow(d, i, 1.55, 1.2, 1.55)
for i in ("arm", "thigh"): grow(d, i, 1.08, 1.0, 1.15)
for i in ("toeo", "toei", "htoeo", "htoei"):
    try:
        grow(d, i, 1.3, 1.0, 1.35)
        sz = shape(d, i)
        if "c" in sz: sz["c"][2] = round(sz["c"][2] + (0.008 if i.endswith("o") else -0.003) * (1 if sz["c"][2] >= 0 else -1), 4)
    except Exception: pass
# (2026-12-21 polish: the hooves read as small dark points -- the toes were mostly inside the white pastern. Now BROAD
#  SPLAYED desert hooves: each claw bigger, taller than the pastern's foot, set wider apart and splayed out at the
#  front; the pastern a little narrower at the bottom so the hoof stands proud of it)
for i in ("toeo", "toei", "htoeo", "htoei"):
    sz = shape(d, i); outer = i.endswith("o"); sg = 1 if sz["c"][2] >= 0 else -1
    sz["r"] = [round(sz["r"][0] * 1.25, 4), 0.0235, round(sz["r"][2] * 1.5, 4)]
    sz["c"][0] = round(sz["c"][0] + 0.006, 4); sz["c"][1] = 0.0215
    sz["c"][2] = round(sz["c"][2] + (0.008 if outer else -0.007) * sg, 4)
    sz["rot"] = [0, (-9 if outer else 9) * sg, -14]; sz["k"] = 0.004
for i in ("pastern", "hpastern"):
    sz = shape(d, i); sz["rb"] = round(sz["rb"] * 0.82, 5)
for fo, (a_, b_) in (("footFL", ("toeo", "toei")), ("footHL", ("htoeo", "htoei"))):   # (the heel bulb filling the cleft behind)
    ta, tb = shape(d, a_), shape(d, b_)
    add(d, {"id": "bulb" + fo[-2:], "type": "ell", "bone": fo, "c": [round((ta["c"][0] + tb["c"][0]) / 2 - 0.016, 4), 0.026, round((ta["c"][2] + tb["c"][2]) / 2, 4)],
            "r": [0.028, 0.018, 0.026], "k": 0.006, "color": "@foot", "mirror": True})
# the head: a little heavier and broader, the muzzle square
for i in ("cranium", "jaw", "muzzle", "lip", "chin", "chinW"): grow(d, i, 1.05, 1.08, 1.12)
e = d["sculpt"]["eyes"]
ears = [s for s in d["sculpt"]["shape"] if s.get("id", "").startswith("ear") and s.get("type") == "fin"]

# ---- the FACE: brown nose patch, the WHITE BAND across the face below the eyes (an X from the eyes down to the nose's
#      sides), white muzzle and chin; the dark FORELOCK on the forehead
mz = shape(d, "muzzle"); cr = shape(d, "cranium")
mid = [(e["at"][0] + mz["c"][0]) / 2, (e["at"][1] + mz["c"][1]) / 2]
add(d, {"id": "nosePatch", "type": "ell", "op": "paint", "bone": "head", "c": [round(mid[0] + 0.02, 4), round(mid[1] + 0.03, 4), 0],
        "r": [0.09, 0.03, 0.035], "rot": [0, 0, -22], "kc": 0.006, "color": "@nosePatch"})
for j in range(7):
    t = j / 6
    p = [e["at"][0] + 0.015 + t * 0.07, e["at"][1] - 0.012 + t * 0.03, e["at"][2] * (1 - 0.75 * t) + 0.004]
    add(d, {"id": f"faceX{j}", "type": "ell", "op": "paint", "bone": "head", "c": [round(v, 4) for v in p], "r": [0.022, 0.014, 0.026],
            "rot": [0, 0, 25], "kc": 0.004, "color": "@white", "mirror": True})
# the BAND: a slab across the whole face just before the eyes (it reaches the bridge and both cheeks)
add(d, {"id": "faceBand", "type": "ell", "op": "paint", "bone": "head", "c": [round(e["at"][0] + 0.05, 4), round(e["at"][1] + 0.005, 4), 0],
        "r": [0.022, 0.05, 0.12], "rot": [0, 0, -30], "kc": 0.005, "color": "@white"})
add(d, {"id": "muzzleW", "type": "ell", "op": "paint", "bone": "head", "c": [round(mz["c"][0] + 0.01, 4), round(mz["c"][1] - 0.01, 4), 0],
        "r": [0.06, 0.04, 0.06], "kc": 0.006, "color": "@white"})
for i in ("lip", "chin", "chinW"): over(d, i, color="@white")
fl = [round(cr["c"][0] + 0.02, 4), round(cr["c"][1] + cr["r"][1] * 0.75, 4), 0]
add(d, {"id": "forelock", "type": "ell", "bone": "head", "c": fl, "r": [0.055, 0.04, 0.05], "k": 0.014, "kc": 0.006, "color": "@forelock", "hair": 1})
add(d, {"id": "forelockP", "type": "ell", "op": "paint", "bone": "head", "c": [fl[0] + 0.03, fl[1] - 0.01, 0], "r": [0.06, 0.03, 0.045], "kc": 0.008,
        "color": "@forelock"})

# ---- the THROAT FRINGE: short shaggy brown hair down the throat
# (2026-12-21 polish: it read as a hard dark band -- now a paler brown only a shade under the neck's, smaller tufts with
#  a soft paint edge, fading out at the top and bottom)
nk = shape(d, "neck"); th = math.radians(nk["rot"][2]); u = (math.cos(th), math.sin(th)); n = (math.sin(th), -math.cos(th))
a, b = nk["r"][0], nk["r"][1]
for i in range(6):
    s_ = -0.2 + 0.9 * i / 5
    p = [nk["c"][0] + u[0] * a * s_ + n[0] * b * 0.85, nk["c"][1] + u[1] * a * s_ + n[1] * b * 0.85]
    f_ = 0.75 + 0.25 * math.sin(math.pi * i / 5)
    add(d, {"id": f"fringe{i}", "type": "ell", "bone": "neck", "c": [round(p[0], 4), round(p[1] - 0.02, 4), 0], "r": [round(0.026 * f_, 4), round(0.04 * f_, 4), 0.017], "rot": [0, 0, -10],
            "k": 0.02, "kc": 0.022, "color": "@fringe", "hair": 1})

# ---- the SPIRAL HORNS: long and thin, ~2 loose open twists round a line raked up, back and out; ringed, pale-tipped
from hornlib import spiral_horn   # (living3/hornlib.py)
base = [round(e["at"][0] - 0.012, 4), round(e["at"][1] + 0.06, 4), 0.026]
pts = spiral_horn(base, [-0.42, 0.88, 0.2], 0.78, 2.4, lambda t: 0.006 + 0.016 * math.sin(math.pi * min(1.0, t * 1.1) * 0.7), 0.02)
add(d, {"id": "horn", "type": "horn", "bone": "head", "pts": pts, "color": "@hornc", "mirror": True, "pat": "ridges",
        "bands": [[0.85, 1.0, "@hornTip"]], "fair": 0.01, "when": "horns"})

# ---- the tail: short, white, a darker tuft
over(d, "tail", color="@white")
over(d, "neck", color="@neck")
nb = shape(d, "neckBase")
for j, (dx, col, kc) in enumerate(((0.06, "@neck2", 0.05), (-0.04, "@neck3", 0.06))):
    add(d, {"id": f"neckFade{j}", "type": "ell", "op": "paint", "bone": "body", "c": [round(nb["c"][0] + dx, 4), round(nb["c"][1] + 0.03, 4), 0],
            "r": [round(nb["r"][0] * 0.75, 4), round(nb["r"][1] * 1.05, 4), round(nb["r"][2] * 1.15, 4)], "kc": kc, "color": col})
tl = shape(d, "tail")
add(d, {"id": "tailTuft", "type": "ell", "bone": "tail", "c": [round(tl["c"][0] - 0.02, 4), round(tl["c"][1] - 0.09, 4), 0], "r": [0.03, 0.05, 0.03],
        "rot": [0, 0, -20], "k": 0.02, "color": "@tuft", "hair": 1})

W = "#ece6da"
d["colors"].update({"body": W, "front": W, "neck": "#c2b4a2", "head": "#a89480", "muzzle": "#a89480", "back": "#e2dacb", "belly": "#f2eee6",
                    "upleg": W, "leg": "#eee8de", "limb": W, "throat": "#c2b4a2", "throatW": "#c2b4a2", "ear": "#ece6da", "earIn": "#f0e8e0",
                    "earTip": "#c8bcac", "hornc": "#8c7c62", "hornTip": "#d0c4ac", "white": "#f6f2ea", "chin": "#f6f2ea", "patch": W,
                    "nosePatch": "#8a6e56", "neck2": "#cfc3b2", "neck3": "#ddd4c6", "forelock": "#4a3022", "fringe": "#ac9882", "tuft": "#a08a74", "foot": "#34302c"})
d["coats"] = [{"name": "winter"}, {"name": "winter"},
              {"name": "summer", "neck": "#e0d6c6", "head": "#d8ccba", "muzzle": "#d8ccba", "throat": "#e0d6c6", "throatW": "#e0d6c6", "fringe": "#c0ac94", "neck2": "#e4dccf", "neck3": "#e8e1d5"},
              {"name": "sandy", "body": "#e2d4bc", "front": "#e2d4bc", "upleg": "#e2d4bc", "limb": "#e2d4bc", "back": "#d8c8ae", "neck": "#a89478", "neck2": "#bcaa90", "neck3": "#d0c0a6"}]
d["sculpt"]["_about"] = "the addax, from the impala's sculpt at 1.15 (rework/living3/addax.py)"
d["sculpt"]["mesh"]["tris"] = [9000, 2600]; d["sculpt"]["mesh"]["focus"] = {"head": 5, "footFL": 2, "footHL": 2}
d["_about"] = ("THE ADDAX (Addax nasomaculatus; 2026-12-21, code/tools/creaturegen/rework/living3/addax.py): from the impala (deer frame and "
               "sculpt) at 1.15, made stocky as sable.py does -- the Sahara's white antelope, 1.05 m at the shoulder, heavy-bodied; "
               "near-white, the neck and head grey-brown in winter; a dark brown FORELOCK between the horns; a WHITE BAND across the face "
               "below the eyes over a brown nose patch, white muzzle and chin; a short brown throat fringe; LONG SLENDER SPIRAL HORNS (2.4 "
               "tight twists, ~0.8 m, both sexes; hornlib.spiral_horn) rising steeply up and back from close bases, ringed; broad splayed hooves; a short white "
               "tail with a tuft. Critically endangered (Niger, Chad). Coats: winter, summer, sandy. Written whole by its script.")
save(PATH, d)
index("creatures/" + PATH, "creatures/mammals/")
check("creatures/" + PATH)
if "--shot" in sys.argv:
    face("creatures/" + PATH, "addax", e["at"][0] + 0.05, e["at"][1] + 0.03, 0.7, views="side,q")
