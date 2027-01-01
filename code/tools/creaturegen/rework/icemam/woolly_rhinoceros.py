# THE WOOLLY RHINOCEROS (Coelodonta antiquitatis; 2026-12-20, rework/icemam/woolly_rhinoceros.py, ilib.py): EXTINCT -- the
# Pleistocene "mammoth steppe" of Europe and northern Asia, from ~350,000 years ago to its end some 14,000 years ago. Known
# from frozen carcasses (Siberia; the Starunia one in Galicia, with its skin) and the cave paintings of Chauvet: a rhino the
# size of the white rhinoceros -- 3.2-3.8 m head and body, 1.5-1.7 m at the shoulder, 2-3 t -- on SHORTER legs, its body
# long and low; a BIG SHOULDER HUMP (the neck's huge muscles for the head and horn) with the back falling from it to the
# rump; the long head carried LOW, a broad grazer's lip close to the ground; TWO horns -- the front one ENORMOUS (to ~1 m),
# flattened from side to side, sweeping FORWARD and up from the nose with a gentle backward curve (worn flat on its front by
# sweeping snow off the grass); the second much shorter, between the eyes; SMALL narrow ears; a short tail; and the THICK
# COAT -- a dense underwool under long coarse dark reddish-brown hair, longest over the hump and nape, on the throat and in
# a fringe down the flanks and under the belly.
# Base: the white rhinoceros (its rig and sculpt), .95 of its size, the legs .02 m shorter, the trunk 1.08x longer, a bigger
# hump, the folds gone (under the wool), smaller ears, new horns (`horn`s flattened sideways: up [0,0,1], aspect), a
# short tail; the WOOL: `pat: shag` and hair on every body shape, plus ilib.wool's long strands (a sculpt `coat`) on the
# hump, nape, throat, flanks and a belly fringe. Coats: reddish brown, dark, tawny; young (no long horn yet).
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa  (dlib + mammalsB's lift, shorten, region_map ...)
import ilib

d = load("mammals/rhinoceros")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
scale_def(d, 0.95)
d["tail"]["path"] = [[x * 0.95, y * 0.95] for x, y in d["tail"]["path"]]
d["name"] = "woolly-rhinoceros"
d["mount"] = {"h": 2.4, "speed": 1.4}
d["fur"] = True
d.pop("extras", None)                        # (the old rig horns: the sculpt's own `horn`s are the horns)
d["sculpt"].pop("_about", None)

# ---- the build: long and low, the shoulder hump high
shorten(d, 1.08)
lift(d, -0.02, -0.02)
drop(d, "neckFold", "neckFold2", "shoulderFold", "flankFold", "elbowFold", "hump", "saddle")
S = 0.95
# the TOP LINE as one mass (round 2: a hump ellipsoid on the shoulders read as a second body sitting there): a thick
# tube along the spine from the nape up over the shoulder hump (its peak over the forelegs) and down the back to the
# rump, so the line rises smoothly from the neck and falls away behind -- no step anywhere
add(d, {"id": "spine", "type": "tube", "pts": [[1.38, 1.12, 0, 0.3], [1.05, 1.42, 0, 0.4], [0.72, 1.56, 0, 0.45], [0.3, 1.4, 0, 0.42],
                                               [-0.3, 1.26, 0, 0.42], [-0.92, 1.2, 0, 0.42]], "k": 0.3, "color": "@wool"}, after="withers")
# the BELLY raised (legs show below the skirt) and a hanging WOOL SKIRT along the belly and down each flank: low shapes
# the long strands grow from (coat 2-2.6: ~.35 m of hair hanging)
over(d, "belly", c=[-0.15, 0.74, 0], r=[0.9, 0.26, 0.55])
add(d, {"id": "fringe", "type": "ell", "c": [-0.1, 0.72, 0], "r": [0.95, 0.12, 0.46], "k": 0.14, "color": "@belly"}, after="belly")
add(d, {"id": "skirt", "type": "ell", "c": [-0.12, 0.88, 0.44], "r": [1.0, 0.2, 0.14], "k": 0.18, "color": "@wool", "mirror": True}, after="fringe")
# the SKIRT itself: a ragged sheet of long locks hanging off each flank (ungulates/gen.py's `fringe`, a `fin` rooted
# along the lower flank, each lock a pointed tip), so the hair hangs below the belly line in profile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ungulates"))
from gen import fringe as _fringe
rootF = [[x, 0.8 + 0.04 * math.cos((x + 0.1) * 2.2)] for x in [0.62, 0.35, 0.05, -0.25, -0.55, -0.85]]
tips = [[0.6 - i * 0.075, 0.36 + 0.05 * ((i * 7) % 3) - 0.03 * math.sin(i * 1.7)] for i in range(20)]
for sid, z in (("skirtLocks", 0.52),):
    fr = _fringe(sid, rootF, tips, "@wool", "body", 0.035, z=z, face=(0, 0, 1), notch=0.6, mirror=True, pat="shag", hair=0.2,
                 fair={"r": 0.05, "sink": 3})
    fr.pop("bone", None); add(d, fr, after="skirt")
add(d, {"id": "beard", "type": "ell", "c": [1.3, 1.0, 0], "r": [0.3, 0.2, 0.26], "rot": [0, 0, -20], "k": 0.12, "color": "@wool"}, after="neck")

# ---- the head: long and low; small narrow ears
head_scale(d, 1.12)        # (a longer, heavier head than the white rhino's)
ear_fin(d, 0.8, 0.72, 0.8)
# the horns: the FRONT horn rooted over the nostrils, sweeping forward and up ~1 m, flattened side to side, a gentle
# backward curve, its front edge worn flat; the SECOND between the eyes, short and blunt
nose = shape(d, "horn")["pts"][0]          # (the white rhino's front horn root, deep in the face: the new horns rooted ~.2 m higher, just under the skin)
hx, hy = nose[0], nose[1]
P = [[0.0, 0.0, 0.15], [0.06, 0.12, 0.145], [0.15, 0.3, 0.125], [0.25, 0.49, 0.1], [0.33, 0.67, 0.075],
     [0.38, 0.83, 0.052], [0.4, 0.95, 0.03], [0.395, 1.02, 0.012], [0.385, 1.05, 0.0]]
over(d, "horn", pts=[[round(hx + u - 0.04, 4), round(hy + v + 0.17, 4), 0, r] for u, v, r in P], up=[0, 0, 1], aspect=0.58,
     tip="@hornTip", tipAt=0.55, fair=0.07, color="@horn")
h2 = shape(d, "horn2")["pts"][0]
over(d, "horn2", pts=[[round(h2[0] + u, 4), round(h2[1] + v + 0.19, 4), 0, r] for u, v, r in
                      [[0.03, -0.03, 0.14], [0.04, 0.05, 0.135], [0.06, 0.14, 0.1], [0.07, 0.22, 0.06], [0.065, 0.28, 0.022], [0.058, 0.3, 0.0]]],
     up=[0, 0, 1], aspect=0.7, tip="@hornTip", tipAt=0.6, fair=0.05, color="@horn")

# ---- a short tail: the rhino's tail shapes pulled up toward the dock (to ~.55 of their hang)
T0 = shape(d, "tail")["pts"][0][1]
for i in ids(d, r"^tail"):
    s = shape(d, i)
    if s.get("bone") == "tail" and "pts" in s: s["pts"] = [[p[0], T0 + (p[1] - T0) * 0.55, p[2], p[3]] for p in s["pts"]]
d["tail"]["path"] = [[x, T0 + (y - T0) * 0.55] for x, y in d["tail"]["path"]]
drop(d, "^tailLock")          # (the brush alone: the locks splayed into a hook once the tail was shortened)

# ---- the toe NAILS cheaper (2026-12-21, the triangle budget): the white rhino's nail horns bunch their rings where the
# radius bends at the blunt tip (~80 rings x 12 sides, ~2,000 triangles each: 24k of 65k near) -- 8 sides, and the
# point before the tip dropped (its .023 m shoulder: the steepest bend), so the nail tapers straight to its end
for i in ids(d, r"^h?nail\d$"):
    s = shape(d, i)
    del s["pts"][3]
    s["sides"] = 8

# ---- the coat: shag on the body (the pattern), hair (the surface), and the long strands
for s in shapes(d):
    b = s.get("bone")
    if s.get("type") in ("horn", "fin") or s.get("op"): continue
    if b in (None, "legFLu", "legHLu", "neck") or s["id"] in ("skull", "jaw", "cheek"):
        s["pat"] = "shag"; s["hair"] = 0.16
    elif b in ("legFLl", "legHLl"):
        s["pat"] = "shag"; s["hair"] = 0.1
ilib.mark_coat(d, {"spine": 1.0, "neck": 1.0, "beard": 2.0, "fringe": 2.6, "skirt": 2.2, "belly": 2.2, "barrel": 1.0,
                   "chest": 1.4, "withers": 1.0, "rump": 0.8, "scapula": 1.0, "thigh": 0.8, "jaw": 0.8})
# (the wool .036 apart, not .03 -- 30 % fewer strands, a little thicker: 23k -> 16k near triangles; the budget, 2026-12-21)
d["sculpt"]["coat"] = ilib.wool(0.15, 0.036, 0.0072, "@wool", "@woolTip", lean=0.97, drop=0.85, skirt=-0.5, face=0.3, rise=0.0, vary=0.3, dark=0.4, darkTip="#3a2414", sparse=0.2)

d["c"] = {"body": "#5c3e28", "skin": "#5c3e28", "front": "#5a3c26", "muzzle": "#4e3a2c", "ear": "#4a3424", "leg": "#3e2c1e",
          "foot": "#33261c", "eye": "#1e140c", "back": "#4e321e", "belly": "#4a301c", "dust": "#3a2a1c", "fold": "#4a3020",
          "horn": "#3e342a", "hornTip": "#2a231c", "lip": "#3e3028", "nail": "#6a5e4e", "earIn": "#6e5442", "lid": "#2a1c12",
          "tuft": "#2a1a10", "tail": "#4a301c", "wool": "#5e3c24", "woolTip": "#74502e"}
d["sculpt"]["shade"] = {"back": 0.9, "belly": 0.9, "low": 0.85, "on": "@body"}
d["sculpt"]["mesh"]["focus"] = {"head": 4, "tail": 4}
d["coats"] = [{"name": "reddish brown"}, {"name": "reddish brown"},
              {"name": "dark", "body": "#43301f", "skin": "#43301f", "wool": "#4e3420", "woolTip": "#6a4a30", "back": "#3a2818", "belly": "#36241a"},
              {"name": "tawny", "body": "#7a5634", "skin": "#7a5634", "wool": "#8a6038", "woolTip": "#b08850", "back": "#6a4a2c", "belly": "#5e4028"}]
d["young"] = {"s": 0.35, "n": 1, "side": 1.6, "hop": 0.03, "name": "woolly rhinoceros calf"}
d["_coats"] = "COATS: reddish brown; dark; tawny (bleached in summer)"
d["_about"] = ("a WOOLLY RHINOCEROS, Coelodonta antiquitatis (2026-12-20, code/tools/creaturegen/rework/icemam/woolly_rhinoceros.py, ilib.py): EXTINCT -- "
               "the Pleistocene mammoth steppe of Europe and northern Asia, ~350,000 to ~14,000 years ago (frozen carcasses in Siberia, "
               "the painted ones of Chauvet). 3.4 m head and body, ~1.6 m at the shoulder. Built from the white rhinoceros (rig and sculpt) "
               "at .95: the legs .02 m shorter and the trunk 1.08x longer (long and low), a big shoulder HUMP falling to the rump, the skin "
               "folds gone under the wool, small narrow ears, a short tail; the long head carried low; TWO horns -- the front one ~1 m, "
               "flattened side to side (a `horn` with up [0,0,1], aspect .58), sweeping forward and up from the nose with a gentle backward "
               "curve, the second short and blunt between the eyes; the COAT: shag pattern and hair on every body shape plus long coarse "
               "strands (ilib.wool, a sculpt `coat`) over the hump, nape and throat, down the flanks and in a fringe under the belly. "
               "Coats: reddish brown, dark, tawny; young (the calf). Region: none (extinct; it lived across the north and Europe).")
save("mammals/woolly-rhinoceros", d)
ilib.reg("woolly-rhinoceros")
ilib.check("woolly-rhinoceros")
if "--shot" in sys.argv: ilib.render("woolly-rhinoceros", sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
