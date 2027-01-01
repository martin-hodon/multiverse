# THE WILDEBEEST (2026-11-21, rework of the kin "wildebeest" -- the blue wildebeest or brindled gnu, 1.3-1.4 m at the
# shoulder, ~2.1 m long): built on the bison's plan (the heavy forehand) and made a gnu -- the hump and the shaggy cape,
# skirt and chaps gone; HIGH SHOULDERS and a BACK SLOPING down to small narrow hindquarters; LONG SLIM LEGS (the body
# raised, every leg shape slimmed); a long neck carried forward; a BIG LONG BOXY HEAD hung low, the face straight to a
# broad square muzzle; COW-LIKE HORNS from a boss on the crown, out sideways, curving down and then up and in; small
# ears sticking out sideways under the horns; a BLACK BEARD hanging from the throat, an UPRIGHT BLACK MANE from the poll
# to the withers; a long black horse-like TAIL. Slate blue-grey with dark BRINDLE BANDS down the neck and forequarters,
# the face and lower legs darker. Coats: blue (slate), brindled brown-grey, pale (Cookson's). Variant `calf` (tawny, hornless).
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bigC_lib import *

F = 0.72          # (built in the bison's numbers, scaled to the gnu's size at the end)
d = load("mammals/bison")
d["name"] = "wildebeest"
d.pop("mount", None)
d["shy"] = 10; d["graze"] = 1.1; d["rest"] = 0.6; d["headTurn"] = 12
d["params"] = {"adult": True}
d["_about"] = ("THE WILDEBEEST (2026-11-21, code/tools/creaturegen/rework/bigmam/wildebeest.py -- written whole by it): the blue wildebeest "
               "(brindled gnu), on the bison's plan: high shoulders, a back sloping to small hindquarters, long slim legs, a big long "
               "boxy head hung low with a broad square muzzle, cow-like horns out, down and up from a boss, a black beard and an "
               "upright black mane, a long black tail; slate blue-grey with dark brindle bands on the neck and forequarters. Coats: "
               "blue, brindled brown, pale; variant calf (tawny, hornless).")

# ---- what the bison has and the gnu has not
drop(d, r"^skirt\d", r"^mat\d", r"^chap\d", r"^lock\d", r"^flank\d", r"^capeEdge\d", r"^beard\d", "humpTop", "hornB", "hornC")
# ---- the trunk: high narrow withers, a back sloping down to a small rump, a slim barrel
over(d, "chest", c=[0.42, 1.12, 0], r=[0.44, 0.38, 0.29])
over(d, "hump", c=[0.36, 1.42, 0], r=[0.42, 0.24, 0.2])
over(d, "slope", c=[-0.16, 1.3, 0], r=[0.6, 0.15, 0.22], rot=[0, 0, 6])
over(d, "barrel", c=[-0.26, 1.06, 0], r=[0.5, 0.25, 0.26])
over(d, "rump", c=[-0.72, 1.12, 0], r=[0.23, 0.16, 0.17])
over(d, "hook", c=[-0.6, 1.2, 0.15], r=[0.07, 0.05, 0.05])
over(d, "tailhead", c=[-0.9, 1.19, 0], r=[0.07, 0.05, 0.06])
over(d, "quarter", c=[-0.74, 0.98, 0.12], r=[0.17, 0.22, 0.09])
over(d, "belly", c=[-0.2, 0.94, 0], r=[0.48, 0.13, 0.25])
over(d, "scapula", c=[0.46, 1.2, 0.24], r=[0.13, 0.27, 0.07])
over(d, "brisket", c=[0.68, 0.92, 0], r=[0.17, 0.14, 0.15])
# ---- the neck: long, deep, carried forward and a little down to a head hung low
over(d, "neckBase", c=[0.74, 1.24, 0], r=[0.32, 0.33, 0.23])
over(d, "neck", c=[1.1, 1.29, 0], r=[0.44, 0.19, 0.145], rot=[0, 0, -8])
over(d, "crest", c=[0.98, 1.44, 0], r=[0.44, 0.08, 0.09], rot=[0, 0, -11])
d["neck"] = [0.84, 1.3, 0, 1.4, 1.31, 0, 0.26, 0.18]
d["head"] = [1.24, 1.22, 0, 0.2]
d["muzzle"] = [1.3, 1.14, 0, 1.64, 0.7, 0, 0.14, 0.11]
d["ears"] = [1.2, 1.27, 0.12, 1.22, 1.24, 0.3, 0.045, 0.02]
d["eyes"] = [1.37, 1.18, 0.13, 0.022]
d["headScale"] = 1
# ---- the head: big, long and boxy, the face straight from the brow to a broad square muzzle, carried ~55 deg down
drop(d, "poll", "forehead", "cheek")
over(d, "skull", c=[1.25, 1.22, 0], r=[0.16, 0.14, 0.135])
add(d, {"id": "boss", "type": "ell", "bone": "head", "c": [1.24, 1.33, 0], "r": [0.08, 0.05, 0.13], "k": 0.03, "color": "@horn"}, after="skull")
add(d, {"id": "brow", "type": "ell", "bone": "head", "c": [1.36, 1.19, 0], "r": [0.08, 0.1, 0.125], "rot": [0, 0, -50], "k": 0.04, "color": "@face"}, after="boss")
over(d, "face", a=[1.33, 1.13, 0], b=[1.6, 0.76, 0], ra=0.105, rb=0.095, k=0.05, color="@face")
add(d, {"id": "bridge", "type": "cone", "bone": "head", "a": [1.38, 1.15, 0], "b": [1.64, 0.79, 0], "ra": 0.06, "rb": 0.065, "k": 0.03, "color": "@face"}, after="face")
over(d, "muzzle", c=[1.62, 0.7, 0], r=[0.095, 0.08, 0.12], rot=[0, 0, -52], k=0.04)
over(d, "nose", c=[1.685, 0.67, 0], r=[0.022, 0.075, 0.105], rot=[0, 0, -52], k=0.015)
over(d, "lip", c=[1.57, 0.62, 0], r=[0.075, 0.035, 0.1], rot=[0, 0, -40], k=0.03)
over(d, "nostril", c=[1.7, 0.69, 0.055], r=[0.014, 0.03, 0.018], rot=[0, 0, -52])
over(d, "jaw", c=[1.38, 0.96, 0.075], r=[0.2, 0.1, 0.06], rot=[0, 0, -52], k=0.05, color="@face")
add(d, {"id": "chin", "type": "ell", "bone": "head", "c": [1.47, 0.72, 0], "r": [0.1, 0.05, 0.07], "rot": [0, 0, -52], "k": 0.04, "color": "@face"}, after="jaw")
d["sculpt"]["eyes"] = {"at": [1.37, 1.17, 0.128], "from": [1.27, 1.17, 0], "r": 0.022, "iris": "@eye", "pupil": "bar", "lid": "#1a1412", "sink": 0.5}
# the ears: the bison's leaf moved up under the horn and stood out sideways, a little longer
ear = shape(d, "ear")
r0 = [(ear["root"][0][j] + ear["root"][1][j]) / 2 for j in range(3)]
to = [1.17, 1.2, 0.115]
def ear_pt(p):
    v = [p[j] - r0[j] for j in range(3)]
    return [round(to[0] + v[0] * 1.3, 4), round(to[1] + v[1] * 1.1 + v[2] * .1, 4), round(to[2] + v[2] * 1.5, 4)]
ear["root"] = [ear_pt(p) for p in ear["root"]]; ear["edge"] = [ear_pt(p) for p in ear["edge"]]
# pointed: the leaf narrowed toward a drawn-out tip (the width squeezed more the further out, the tip pulled 15 % longer)
tip = ear["edge"][ear["corners"][0]]; ax = [tip[j] - to[j] for j in range(3)]; L2 = sum(a * a for a in ax)
def point(p):
    v = [p[j] - to[j] for j in range(3)]; t = max(0.0, sum(v[j] * ax[j] for j in range(3)) / L2)
    w = [v[j] - ax[j] * t for j in range(3)]; sq = 1 - 0.55 * min(1.0, t) ** 1.5
    return [round(to[j] + ax[j] * t * (1 + 0.15 * t) + w[j] * sq, 4) for j in range(3)]
ear["edge"] = [point(p) for p in ear["edge"]]
ear["color"] = "@ear"
# the horns: from the boss out sideways, down past the ear, then up and in -- the cow's curve, ridged at the base
add(d, {"id": "horn", "type": "horn", "bone": "head", "when": "adult",
        "pts": [[1.24, 1.33, 0.07, 0.055], [1.24, 1.32, 0.17, 0.05], [1.245, 1.28, 0.27, 0.04], [1.255, 1.24, 0.34, 0.033], [1.27, 1.26, 0.4, 0.026],
                [1.28, 1.32, 0.43, 0.019], [1.275, 1.39, 0.42, 0.012], [1.26, 1.44, 0.39, 0.0]],
        "color": "@horn", "tip": "@hornTip", "tipAt": 0.55, "mirror": True}, after="boss")
# the beard: a fringe of black hair hanging from the throat and down the underside of the neck
for i, (x, y, l) in enumerate([(1.4, 0.9, 0.12), (1.33, 0.96, 0.16), (1.26, 1.02, 0.2), (1.19, 1.06, 0.23), (1.12, 1.09, 0.25), (1.05, 1.1, 0.25),
                               (0.98, 1.1, 0.24), (0.91, 1.09, 0.21), (0.84, 1.06, 0.17), (0.78, 1.02, 0.12)]):
    add(d, {"id": f"beard{i}", "type": "ell", "bone": "head" if i < 2 else "neck", "c": [x - 0.01 + (0 if i < 2 else 0.12 * (x - 0.78) / 0.55), y + 0.08 - l * .5, 0], "r": [0.04, l * .5 + 0.08, 0.022],
            "rot": [0, 0, -8], "k": 0.025, "color": "@beard", "hair": 0.7})
# the mane: an upright black brush from the poll to past the withers, rooted just under the skin of the crest line
def crest_y(x):
    if x <= 0.62: return 1.42 + 0.24 * math.sqrt(max(0.0, 1 - ((x - 0.36) / 0.44) ** 2))
    return 1.6 + (1.44 - 1.6) * (x - 0.62) / (1.44 - 0.62)
# (2026-11-22: as `brush` shapes -- bodyspec.js brushTufts, `each`: a tuft at every root -- where 68 tubes were; two of
#  them, the neck's tufts (x > .75) and the body's, numbered on: mane0a ... mane33b as before)
tufts = []; x = 1.42
while x > 0.26:
    y = crest_y(x) - 0.03
    h = 0.15 if 0.62 < x < 1.32 else (0.1 if x >= 1.32 else 0.06 + 0.06 * (x - 0.26) / 0.36)
    tufts.append((x, [round(x, 4), round(y, 4), 0], [round(x - 0.008, 4), round(y + 0.03 + h, 4), 0]))
    x -= 0.035
first = 0
for neck in (True, False):
    run = [t for t in tufts if (t[0] > 0.75) == neck]
    # (two bristles a tuft at z -+.007; the middle point 1.5 cm above the root-to-tip line: it was y + .03 + h / 2)
    add(d, {"id": "maneNeck" if neck else "maneBody", "tuft": "mane", "type": "brush", **({"bone": "neck"} if neck else {}), "each": True, "first": first,
            "roots": [t[1] for t in run], "tips": [t[2] for t in run], "rows": [[0, -0.007, 1], [0, 0.007, 1]], "at": [0, .5, 1],
            "r": [0.016, 0.013, 0.005], "lift": [0, 0.015, 0], "k": 0.008, "color": "@mane"})
    first += len(run)
# the tail: thin at the root, a long black horse-like switch to the hocks
over(d, "tail", pts=[[-0.92, 1.18, 0, 0.04], [-0.96, 1.15, 0, 0.034], [-0.99, 1.1, 0, 0.028], [-1.0, 1.03, 0, 0.024], [-1.0, 0.96, 0, 0.022]])
over(d, "tailTuft", pts=[[-1.0, 1.02, 0, 0.03], [-1.01, 0.88, 0, 0.06], [-1.02, 0.72, 0, 0.07], [-1.03, 0.56, 0, 0.06], [-1.035, 0.42, 0, 0.035], [-1.04, 0.36, 0, 0.01]], hair=0.7)
d["tail"] = {"path": [[-0.92, 1.18], [-0.99, 1.1], [-1.0, 0.96], [-1.02, 0.76]], "r1": 0.035, "r2": 0.03, "tuft": 0, "sway": 16, "speed": 1.0}
# ---- the brindle: dark bands down the neck, the shoulders and the fore-barrel (paint)
for i, x in enumerate([1.12, 1.0, 0.88, 0.76, 0.64, 0.52, 0.4, 0.28, 0.16, 0.04, -0.08]):
    add(d, {"id": f"band{i}", "type": "ell", "op": "paint", "c": [x, 1.2, 0.0], "r": [0.017 + 0.006 * (i % 2), 0.42, 0.6], "rot": [0, 0, -14 if x > 0.7 else 8],
            "kc": 0.025, "color": "@band"})
# ---- the head set forward on the longer neck
HX, HY = 0.24, 0.08
for s in shapes(d):
    if s.get("bone") in ("head", "earL") or s["id"].startswith("horn") or s["id"] == "boss": move(d, s["id"], HX, HY)
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [round(e[k][0] + HX, 4), round(e[k][1] + HY, 4), e[k][2]]
for k, idx in (("head", [(0, 1)]), ("muzzle", [(0, 1), (3, 4)]), ("ears", [(0, 1), (3, 4)]), ("eyes", [(0, 1)])):
    for a, b in idx: d[k][a] = round(d[k][a] + HX, 4); d[k][b] = round(d[k][b] + HY, 4)
# ---- the legs: long and slim -- the body raised, every leg shape thinned
d["legs"]["front"] = [0.6, 1.02, 0.22, 0.32]; d["legs"]["hind"] = [-0.72, 0.78, 0.2, 0.34]
d["legs"]["radii"] = [0.1, 0.06, 0.045]; d["legs"]["foot"] = [0.07, 0.05, 0.06]
for s in shapes(d):
    b = s.get("bone") or ""
    if not (b.startswith("leg") or b.startswith("foot")): continue
    zf = 0.75 if "F" in b[3:5] else 0.9
    for k in ("c", "a", "b"):
        if k in s: s[k] = [s[k][0], s[k][1], round(s[k][2] * zf, 4)]
    if "pts" in s: s["pts"] = [[p[0], p[1], round(p[2] * zf, 4), round(p[3] * .55, 4)] for p in s["pts"]]
    if isinstance(s.get("r"), list): s["r"] = [round(s["r"][0] * .6, 4), s["r"][1], round(s["r"][2] * .6, 4)]
    elif isinstance(s.get("r"), (int, float)): s["r"] = round(s["r"] * .6, 4)
    for k in ("ra", "rb"):
        if k in s: s[k] = round(s[k] * .55, 4)
    if s.get("color") == "@cape": s["color"] = "@fore"
over(d, "arm", r=[0.16, 0.2, 0.11])
lower_body(d, -0.24, 1.02, 0.78)
# ---- colours
d["c"] = {"body": "#55585c", "fore": "#4c4f54", "cape": "#4a4d52", "band": "#34363a", "face": "#2a2624", "head": "#3a3836", "muzzle": "#1e1a18", "nose": "#141110",
          "ear": "#4a4848", "earIn": "#2a2624", "leg": "#2e2c2c", "foot": "#1a1614", "tail": "#1c1a18", "tuft": "#141210", "eye": "#140e0a", "horn": "#2a2622",
          "hornTip": "#121010", "beard": "#161412", "mane": "#161412", "belly": "#46484a"}
d["sculpt"]["shade"] = {"on": "@body", "back": 0.9, "belly": 0.85}
d["coats"] = [
    {"name": "blue"},
    {"name": "brindled", "body": "#7a7066", "fore": "#6c6258", "cape": "#685e54", "band": "#40362e", "head": "#40362e", "leg": "#5a4e44", "belly": "#665c52"},
    {"name": "pale (Cookson's)", "body": "#8e8e8c", "fore": "#82827e", "cape": "#7e7e7a", "band": "#55524e", "leg": "#6a6560", "belly": "#7a7874"},
    {"name": "blue"},
]
d["_coats"] = "COATS (by seed): blue (slate, twice), brindled brown-grey, pale (Cookson's) -- each with the dark brindle bands, black face, beard, mane and tail"
d["variants"] = {"calf": {"params": {"adult": False}, "scale": 0.45,
                          "colors": {"body": "#a8885e", "fore": "#a07e54", "cape": "#a07e54", "band": "#a07e54", "face": "#5a4430", "head": "#7a6040", "leg": "#8a6c48",
                                     "mane": "#5a4430", "beard": "#8a6c48", "tail": "#5a4430", "tuft": "#4a3626", "belly": "#b09470"}}}
d["_variants"] = "VARIANTS: `calf` -- .45, tawny brown, no horns (the `adult` gate), the face darker"
scale_def(d, F)
save("mammals/wildebeest", d)
if "--shot" in sys.argv:
    check("wildebeest")
    shot("creatures/mammals/wildebeest", "wildebeest", views=("side", "q"), close=[("face", (0.95, 0.95), 0.9, 40)])
