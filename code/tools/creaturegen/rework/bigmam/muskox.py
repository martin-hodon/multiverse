# THE MUSKOX (2026-11-21, rework of the kin "muskox" -- Ovibos moschatus, 1.2-1.5 m at the shoulder, ~2.2 m long): on
# the bison's plan (the low-slung head, the shoulder hump) and made a musk ox -- the bison's curly cape, skirt, chaps and
# forelock mat gone and in their place A CURTAIN OF LONG GUARD HAIR hanging from the back and flanks almost to the ground
# all round (throat, chest, flanks, buttocks: one wall of hanging locks), only the short PALE-STOCKINGED lower legs
# showing beneath; a PALE SADDLE over the middle of the back; the hump lower and rounder; the head long and narrow with a
# pale grey muzzle, the HORN BOSSES meeting across the forehead, the horns sweeping DOWN close beside the face and then
# hooking forward, OUT AND UP at the tips (pale at the base, dark at the tips); small ears hidden in the hair; the tail a
# hidden stub. Dark brown to black. Coats: dark brown, black-brown, Greenland (paler); variants cow (smaller horns, no
# boss), calf.
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bigC_lib import *

F = 0.75
rng = random.Random(7)
d = load("mammals/bison")
d["name"] = "muskox"
d.pop("mount", None)
d["shy"] = 6; d["graze"] = 0.9; d["rest"] = 0.7
d["params"] = {"bull": True, "cow": False, "adult": True}
d["_about"] = ("THE MUSKOX (2026-11-21, code/tools/creaturegen/rework/bigmam/muskox.py -- written whole by it): on the bison's plan, the curly "
               "cape gone and a curtain of long guard hair hanging from the back and flanks nearly to the ground all round, pale "
               "stockinged lower legs beneath, a pale saddle, a low rounded hump; the long head with a pale muzzle, the horn bosses "
               "meeting across the forehead, the horns sweeping down beside the face and hooking out and up. Coats: dark brown, "
               "black-brown, Greenland (paler); variants cow, calf.")
drop(d, r"^skirt\d", r"^mat\d", r"^chap\d", r"^lock\d", r"^flank\d", r"^capeEdge\d", r"^beard\d", "hornB", "hornC", "humpTop", "tailTuft")
# ---- the trunk: the hump lower and rounder, the whole a woolly mound
over(d, "hump", c=[0.36, 1.38, 0], r=[0.5, 0.3, 0.34])
over(d, "chest", c=[0.42, 1.1, 0], r=[0.48, 0.42, 0.42])
over(d, "slope", c=[-0.2, 1.3, 0], r=[0.62, 0.17, 0.34])
over(d, "barrel", c=[-0.3, 1.04, 0], r=[0.52, 0.3, 0.37])
over(d, "rump", c=[-0.7, 1.16, 0], r=[0.26, 0.2, 0.3])
over(d, "quarter", c=[-0.78, 0.98, 0.16], r=[0.22, 0.27, 0.16])
over(d, "tail", bones=["tail"], pts=[[-0.95, 1.24, 0, 0.05], [-0.99, 1.2, 0, 0.04], [-1.0, 1.15, 0, 0.03]])
d["tail"] = {"path": [[-0.95, 1.24], [-0.99, 1.2], [-1.0, 1.15]], "r1": 0.04, "r2": 0.03, "tuft": 0, "sway": 6, "speed": 0.7}
# ---- the head: longer and narrower than the bison's, a pale grey muzzle, held low
grow(d, "skull", 0.9, 0.95, 0.82)
over(d, "face", a=[1.28, 0.92, 0], b=[1.44, 0.63, 0], ra=0.11, rb=0.085)
move(d, "muzzle", dx=0.03, dy=-0.03); grow(d, "muzzle", 1.0, 1.0, 0.8)
move(d, "nose", dx=0.03, dy=-0.03); grow(d, "nose", 1.0, 0.8, 0.7)
move(d, "lip", dx=0.03, dy=-0.03); grow(d, "lip", 1.0, 1.0, 0.8)
move(d, "nostril", dx=0.03, dy=-0.03); shape(d, "nostril")["c"][2] = 0.035
grow(d, "jaw", 1.0, 1.0, 0.85); grow(d, "cheek", 0.9, 0.9, 0.8)
over(d, "forehead", color="@head"); over(d, "poll", color="@hair")
for i in ("muzzle", "lip"): shape(d, i)["color"] = "@muzzle"
add(d, {"id": "muzzlePale", "type": "ell", "op": "paint", "bone": "head", "c": [1.45, 0.64, 0], "r": [0.09, 0.09, 0.1], "kc": 0.04, "color": "@muzzle"}, after="nostril")
e = d["sculpt"]["eyes"]; e["at"] = [1.29, 0.96, 0.17]; e["from"] = [1.15, 0.96, 0]; e["r"] = 0.02
d["eyes"] = [1.29, 0.96, 0.17, 0.02]
# the boss: two broad plates meeting across the crown, pale horn
add(d, {"id": "boss", "type": "ell", "bone": "head", "when": "bull", "c": [1.16, 1.23, 0.1], "r": [0.13, 0.085, 0.14], "rot": [0, 0, -12], "k": 0.015, "color": "@horn", "mirror": True}, after="skull")
add(d, {"id": "bossCow", "type": "ell", "bone": "head", "when": "cow", "c": [1.15, 1.2, 0.13], "r": [0.07, 0.04, 0.07], "k": 0.03, "color": "@horn", "mirror": True}, after="boss")
# the horns: down close beside the face, then forward, out and up at the tips
add(d, {"id": "horn", "type": "horn", "bone": "head", "when": "bull",
        "pts": [[1.16, 1.22, 0.16, 0.075], [1.14, 1.19, 0.25, 0.07], [1.13, 1.1, 0.3, 0.06], [1.15, 0.98, 0.32, 0.048], [1.2, 0.89, 0.33, 0.038],
                [1.27, 0.87, 0.36, 0.028], [1.32, 0.92, 0.4, 0.017], [1.34, 0.99, 0.42, 0.0]],
        "color": "@horn", "tip": "@hornTip", "tipAt": 0.45, "mirror": True}, after="bossCow")
add(d, {"id": "hornCow", "type": "horn", "bone": "head", "when": "cow",
        "pts": [[1.15, 1.2, 0.17, 0.045], [1.14, 1.16, 0.25, 0.042], [1.14, 1.07, 0.29, 0.035], [1.17, 0.97, 0.3, 0.027], [1.23, 0.92, 0.33, 0.018], [1.27, 0.95, 0.36, 0.0]],
        "color": "@horn", "tip": "@hornTip", "tipAt": 0.45, "mirror": True}, after="horn")
# the ears: small, set low behind the horn and half in the hair
ear = shape(d, "ear")
r0 = [(ear["root"][0][j] + ear["root"][1][j]) / 2 for j in range(3)]
to = [1.06, 1.08, 0.2]
ear["root"] = [[round(to[j] + (p[j] - r0[j]) * .7, 4) for j in range(3)] for p in ear["root"]]
ear["edge"] = [[round(to[j] + (p[j] - r0[j]) * .7, 4) for j in range(3)] for p in ear["edge"]]
# ---- THE CURTAIN: hanging locks round the trunk's footprint (an ellipse under the back), each rooted deep inside the
# trunk, out through the flank and down, flaring a little, to a ragged hem a hand above the ground: one wall all round
BOT = 0.34
CX, A, B = -0.08, 0.96, 0.41
n = 0
th = 38.0
while th <= 180.0:
    a = math.radians(th)
    x, z = CX + A * math.cos(a), B * math.sin(a)
    y0 = 1.3 if x > 0.2 else (1.24 if x > -0.55 else 1.24 - (-0.55 - x) * 0.6)
    if x < -0.5: x = CX + (x - CX) * 0.95
    bot = BOT + rng.uniform(-0.03, 0.04) - (0.04 if 60 < th < 140 else 0)
    r = 0.075 + rng.uniform(-0.008, 0.01)
    fl = 1.1
    add(d, {"id": f"hang{n}", "type": "tube", "mirror": th < 179,
            "pts": [[round(CX + (x - CX) * .72, 3), y0, round(z * .55, 3), r * 1.3], [round(CX + (x - CX) * .9, 3), round((y0 + 0.8) / 2 + 0.05, 3), round(z * .9, 3), r * 1.1], [round(x, 3), 0.8, round(z * 1.02, 3), r],
                    [round(CX + (x - CX) * 1.04, 3), round(bot + 0.06, 3), round(z * fl, 3), r * .85], [round(CX + (x - CX) * 1.05, 3), round(bot, 3), round(z * fl, 3), r * .45]],
            "k": 0.05, "color": "@hair", "pat": "coarse", "hair": 0.5})
    n += 1; th += 3.6 if 70 < th < 120 else 4.5
# the front: the throat and chest beard-curtain, from the jaw down between the forelegs
# (2026-12-19 motion review: only the middle locks -- those at z .2/.29 hung right ahead of the forelegs, and a
#  foreleg reaching forward ran into them: its skin, blended with theirs (body-weighted), stayed behind and the lower leg
#  was drawn out flat. The muskox.json in the repo is this script's output post-processed (its curtain made a `brush`):
#  the same four locks were taken out of it by hand)
for i, z in enumerate((0.0, 0.1)):
    for j, (x, y0) in enumerate(((1.06, 0.84), (0.94, 0.96))):
        bot = BOT + 0.06 + rng.uniform(0, 0.05)
        add(d, {"id": f"bib{i}{j}", "type": "tube", "mirror": z > 0,
                "pts": [[x, y0, z, 0.09], [x - 0.04, (y0 + bot) / 2, z * 1.05, 0.08], [x - 0.07, bot, z * 1.1, 0.04]], "k": 0.05, "color": "@hair", "pat": "coarse", "hair": 0.5})
# the saddle: pale over the middle of the back
add(d, {"id": "saddle", "type": "ell", "op": "paint", "c": [-0.12, 1.5, 0], "r": [0.36, 0.16, 0.28], "kc": 0.1, "color": "@saddle"})
# ---- the legs: short, the lower legs pale stockings, the upper parts the hair's colour
for s in shapes(d):
    b = s.get("bone") or ""
    if b.startswith("leg"):
        if s.get("color") in ("@cape", "@body"): s["color"] = "@hair"
        elif s.get("color") == "@leg": s["color"] = "@stock"
lower_body(d, 0.1, 1.02, 0.72)
# ---- colours
d["c"] = {"body": "#2c2018", "cape": "#2c2018", "fore": "#2c2018", "hair": "#2c2018", "head": "#2a1e16", "muzzle": "#6e665e", "nose": "#2a2420", "ear": "#2e2218",
          "earIn": "#2a201a", "leg": "#d6ccb6", "stock": "#d6ccb6", "foot": "#2a2420", "tail": "#2c2018", "eye": "#120c08", "horn": "#c8bca6", "hornTip": "#1a1614",
          "saddle": "#9a8a72", "belly": "#2c2018", "beard": "#2c2018", "tuft": "#2c2018"}
d["sculpt"]["shade"] = {"on": "@hair", "back": 0.9, "belly": 0.8}
d["coats"] = [
    {"name": "dark brown"},
    {"name": "black-brown", "body": "#1c1410", "cape": "#1c1410", "hair": "#1c1410", "head": "#1c1410", "saddle": "#7a6c5a", "belly": "#1c1410", "tail": "#1c1410"},
    {"name": "Greenland (paler)", "body": "#4e3a2c", "cape": "#4e3a2c", "hair": "#4e3a2c", "head": "#3a2c22", "saddle": "#b8a88c", "belly": "#4e3a2c", "tail": "#4e3a2c"},
    {"name": "dark brown"},
]
d["_coats"] = "COATS (by seed): dark brown (twice), black-brown, Greenland (paler) -- each with the pale saddle, pale stockings and the grey muzzle"
d["variants"] = {"cow": {"params": {"bull": False, "cow": True, "adult": True}, "scale": 0.85},
                 "calf": {"params": {"bull": False, "cow": False, "adult": False}, "scale": 0.4,
                          "colors": {"hair": "#4a3a2c", "body": "#4a3a2c", "saddle": "#6a5a48", "stock": "#a89a84"}}}
d["_variants"] = "VARIANTS: `cow` -- .85, no boss, thin horns down and out; `calf` -- .4, hornless, browner"
scale_def(d, F)
save("mammals/muskox", d)
if "--shot" in sys.argv:
    check("muskox")
    shot("creatures/mammals/muskox", "muskox", views=("side", "q"), close=[("face", (0.95, 0.75), 0.9, 40)])
