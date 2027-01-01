# THE PONY (2026-11-21, rework of the kin "pony" -- a Shetland/Welsh-type pony, 1.15-1.25 m at the withers): the horse's
# frame and sculpt at .82, then what makes it a pony and not a small horse -- SHORT LEGS (the body lowered 0.16 m, the
# leg shapes squeezed: the legs about as long as the trunk is deep), a ROUND DEEP BARREL and broad rump, a THICK SHORT
# NECK with a crest, a SHORT BROAD HEAD (the face shortened about the skull, the jowl and forehead wide), SMALL EARS, a
# THICK SHAGGY MANE falling to both sides and a LONG FORELOCK over the eyes, a FULL heavy tail to the hocks. Coats: bay, black, chestnut with a flaxen mane, palomino, dun, skewbald, grey, dapple grey.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bigC_lib import *

S = 0.82
d = load("mammals/horse")
fr = frame("horse")
d["params"]["s"] = S
scale_sculpt(d["sculpt"], S)
d["name"] = "pony"
rig_from_frame(d, fr, {**fr["params"], **d["params"]})
d["mount"] = {"h": 1.7, "speed": 1.6}
d["young"] = {**d["young"], "s": 0.6, "name": "foal"}
d["draft"] = {k: (round(v * .78, 3) if k not in ("speed",) else 1.1) for k, v in d["draft"].items()}
d["_about"] = ("THE PONY (2026-11-21, code/tools/creaturegen/rework/bigmam/pony.py -- written whole by it): the horse's frame and sculpt at .82 "
               "(1.2 m at the withers) made a pony: short legs (the body lowered, the legs squeezed), a round deep barrel, a thick "
               "crested neck, a short broad head with small ears, a thick shaggy mane to both sides and a long forelock, a full tail. Coats: bay, black, flaxen chestnut, palomino, dun, skewbald, grey, dapple grey.")

# ---- short legs: the trunk, neck and head lowered; the legs squeezed between the ground and the hips
hf, hh = d["legs"]["front"][1], d["legs"]["hind"][1]
lower_body(d, 0.16, hf, hh)

# ---- the trunk: rounder and deeper, the rump broad
for i, f in (("barrel", (1.0, 1.1, 1.14)), ("belly", (1.04, 1.25, 1.14)), ("chest", (1.0, 1.06, 1.12)), ("croup", (1.0, 1.05, 1.12)),
             ("haunch", (1.0, 1.04, 1.12)), ("loin", (1.0, 1.0, 1.1))):
    grow(d, i, *f)
move(d, "belly", dy=-.02)
# ---- the neck: thick and short, a crest along its top
for i, f in (("neck", (0.92, 1.2, 1.25)), ("neckBase", (1.0, 1.1, 1.18)), ("crest", (0.95, 1.5, 1.3)), ("throat", (1.0, 1.15, 1.2))):
    grow(d, i, *f)
move(d, "crest", dy=.012)

# ---- the head: shorter (every head shape pulled toward the poll), broad across the forehead and jowl, small ears
HEAD = [s["id"] for s in shapes(d) if s.get("bone") in ("head",) and not s["id"].startswith("fl")]
piv = shape(d, "cranium")["c"]
def pull(p, f):   # (a point drawn toward the pivot along x and y)
    return [round(piv[0] + (p[0] - piv[0]) * f, 4), round(piv[1] + (p[1] - piv[1]) * f, 4)] + list(p[2:])
FH = 0.84
for i in HEAD:
    s = shape(d, i)
    for k in ("c", "a", "b"):
        if k in s: s[k] = pull(s[k], FH)
    if "pts" in s: s["pts"] = [pull(p, FH) for p in s["pts"]]
    if isinstance(s.get("r"), list): s["r"] = [round(s["r"][0] * .92, 4), s["r"][1], round(s["r"][2] * 1.08, 4)]
    for k in ("ra", "rb"):
        if k in s: s[k] = round(s[k] * 1.02, 4)
for i, f in (("jowl", (1.05, 1.08, 1.2)), ("forehead", (1.0, 1.1, 1.15)), ("cranium", (1.0, 1.0, 1.1))):
    grow(d, i, *f)
e = d["sculpt"]["eyes"]; e["at"] = pull(e["at"], FH); e["from"] = pull(e["from"], FH); e["at"][2] = round(e["at"][2] * 1.06, 4); e["r"] = round(e["r"] * .9, 4)
# the forelock rides the head: drawn in with it, then made long (below)
for i in ids(d, r"^fl\d"):
    s = shape(d, i); s["pts"] = [pull(p, FH) for p in s["pts"]]
# the ears: the horse's leaf at .68 about its root
ear = shape(d, "ear")
for k in ("root", "edge"): ear[k] = [pull(p, FH) for p in ear[k]]
r0 = [(ear["root"][0][j] + ear["root"][1][j]) / 2 for j in range(3)]
ear["edge"] = [[round(r0[j] + (p[j] - r0[j]) * .8, 4) for j in range(3)] for p in ear["edge"]]
ear["thick"] = round(ear["thick"] * 1.15, 4)
# the rig's head joints follow (the eyes and ears where the sculpt has them)
for k in ("muzzle", "eyes", "ears", "nose"):
    v = d.get(k)
    if isinstance(v, dict): vv = v["v"]
    else: vv = v
    if vv is None: continue
    for j in range(0, len(vv) - 1, 3):
        if j + 1 < len(vv) and k in ("muzzle", "ears") and j <= 3: vv[j], vv[j + 1] = pull([vv[j], vv[j + 1]], FH)[:2]
    if k in ("eyes", "nose"): vv[0], vv[1] = pull([vv[0], vv[1]], FH)[:2]

# ---- the mane: the locks thicker and longer (a heavy shaggy mane), a second fall to the left side
for i in ids(d, r"^lk[ABC]\d+$"):
    s = shape(d, i); p0 = s["pts"][0]; n = len(s["pts"])
    s["pts"] = [[round(p0[0] + (p[0] - p0[0]) * 1.15, 4), round(p0[1] + (p[1] - p0[1]) * 1.3, 4), round(p0[2] + (p[2] - p0[2]) * 1.15, 4), round(p[3] * 1.45, 4)] for p in s["pts"]]
for i in ids(d, r"^lkA\d+$"):
    if int(i[3:]) % 2: continue
    s = copy.deepcopy(shape(d, i)); s["id"] = "lkL" + i[3:]
    s["pts"] = [[p[0] + .004, p[1] - .004, round(-p[2] * .8, 4), round(p[3] * .9, 4)] for p in s["pts"]]
    add(d, s, after="lkC5")
grow(d, "maneRidge", 1.5)
# the forelock: long, thick, down over the face to between the eyes
for i in ids(d, r"^fl\d$"):
    s = shape(d, i); p0 = s["pts"][0]
    s["pts"] = [[round(p0[0] + (p[0] - p0[0]) * 1.2, 4), round(p0[1] + (p[1] - p0[1]) * 1.45, 4), round(p[2] * 1.1, 4), round(p[3] * 1.5, 4)] for p in s["pts"]]

# ---- the tail: full and heavy to the hocks
grow(d, "tailDock", 1.25); grow(d, "tailFall", 1.6, 1.15, 1.7); grow(d, "tailFall2", 1.5, 1.2, 1.7)
move(d, "tailFall2", dy=-.03)

# ---- colours and coats
d["colors"].update({"body": "#7a4a2a", "back": "#6a4024", "flank": "#8c5a34", "muzzle": "#4e3424", "mane": "#241a14", "tail": "#241a14",
                    "leg": "#3a2a1e", "sock": "#241a14", "ear": "#5a3a22"})
BAY = {"name": "bay"}
d["coats"] = [
    BAY,
    {"name": "black", "body": "#26201c", "back": "#1e1916", "flank": "#2e2722", "muzzle": "#2a2420", "ear": "#221c18", "leg": "#1c1714", "sock": "#1c1714", "mane": "#121010", "tail": "#121010"},
    {"name": "chestnut, flaxen mane", "body": "#9a5428", "back": "#8a4820", "flank": "#ac6432", "muzzle": "#7a4428", "ear": "#8a4822", "leg": "#8a4822", "sock": "#8a4822", "mane": "#e2cc98", "tail": "#dcc28c"},
    {"name": "palomino", "body": "#cfa25a", "back": "#bf944e", "flank": "#d9ae68", "muzzle": "#a8845a", "ear": "#bf944e", "leg": "#bf944e", "sock": "#c09450", "mane": "#f0e8d0", "tail": "#e8dec4"},
    {"name": "dun", "body": "#b09670", "back": "#7a5e40", "flank": "#bca480", "muzzle": "#4a3a2c", "ear": "#3a2a1c", "leg": "#2a201a", "sock": "#2a201a", "mane": "#2a201a", "tail": "#2a201a"},
    {"name": "skewbald", "params": {"pinto": True}, "body": "#f0eae0", "back": "#e8e2d6", "flank": "#f2ece2", "muzzle": "#cfc4ba", "ear": "#8a4822", "leg": "#ece6da", "sock": "#ece6da", "mane": "#5a3420", "tail": "#d8d2c6", "pastern": "#ece6da"},
    {"name": "grey", "body": "#bdb9b1", "back": "#aeaaa2", "flank": "#c8c4bc", "muzzle": "#6a6560", "ear": "#a39f98", "leg": "#8f8b84", "sock": "#7a766f", "mane": "#e6e2da", "tail": "#dedad2"},
    {"name": "dapple grey", "params": {"dapple": True}, "body": "#a4a29c", "back": "#94928c", "flank": "#b2b0aa", "muzzle": "#57534e", "ear": "#8e8c86", "leg": "#7a7872", "sock": "#55524d", "mane": "#dcdad4", "tail": "#d2d0ca"},
    BAY,
]
d["_coats"] = "COATS (by seed): bay (twice), black, chestnut with a flaxen mane, palomino, dun, skewbald (pinto), grey, dapple grey -- the mane and tail each coat's own"
bundle(d, r"^lk[A-Z]\d+$")   # (2026-11-22: each run of locks -- lkA, lkB, lkL -- one brush bundle, made back into its tubes by bodyspec.js)
save("mammals/pony", d)
if "--shot" in sys.argv:
    check("pony")
    shot("creatures/mammals/pony", "pony", views=("side", "q", "head"), close=[("face", (1.25, 1.55), 0.9, 40)])
