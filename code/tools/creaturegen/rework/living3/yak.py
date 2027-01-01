# THE YAK (Bos grunniens, domestic; Bos mutus, wild; 2026-12-21, rework/living3/yak.py -- written whole by it): on the
# bison's plan (bigmam muskox.py's way: the bison's cape, mats, beard, chaps and horns taken off) and made a yak -- a
# massive ox of the high plateau, 1.4 m at the withers domestic, up to 2 m the wild bull: a HIGH SHOULDER HUMP over the
# forelegs falling to a level back and FULL hindquarters (not the bison's small rump); the head long, narrow and carried
# LOW, a grey-pale muzzle in the wild; a LONG SKIRT of coarse hair hanging from the lower flanks, the belly, the chest
# and the upper legs almost to the ground (hanging locks as `brush` strands, the muskox's curtain
# rooted lower), only the lower legs showing beneath; the HORNS from the sides of the head OUT,
# then UP and a little forward, the tips turned back and in (the wild bull's long and wide, black); small ears; a long
# BUSHY TAIL like a horse's, hanging to the hocks. Coats: wild (blackish brown, grey muzzle, a pale grey stripe down the
# back), domestic black, black-and-white piebald, brown, white (domestic coats .75 of the wild bull); variants cow, calf.
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigC_lib import *          # noqa: F401,F403 (load, save, shapes, shape, drop, over, add, move, grow, lower_body, scale_def)
sys.path.insert(0, HERE)
from l3lib import index, check, shot, face   # noqa: E402

F = 0.94       # (the bison's bull is 1.9 m at the hump: the wild yak bull ~1.8 m)
rng = random.Random(11)
d = load("mammals/bison")
d["name"] = "yak"
d.pop("mount", None)
d["shy"] = 5; d["graze"] = 1.0; d["rest"] = 0.8
d["params"] = {"bull": True, "cow": False, "adult": True, "pied": False, "wild": True}
drop(d, r"^skirt\d", r"^mat\d", r"^chap\d", r"^lock\d", r"^flank\d", r"^capeEdge\d", r"^beard\d", "hornB", "hornC", "tailTuft")
# ---- the trunk: the hump high but narrower than the bison's, the back level behind it, the hindquarters FULL
over(d, "hump", c=[0.4, 1.42, 0], r=[0.5, 0.34, 0.3])
over(d, "humpTop", c=[0.46, 1.6, 0], r=[0.32, 0.15, 0.17])
over(d, "slope", c=[-0.2, 1.36, 0], r=[0.66, 0.16, 0.31], rot=[0, 0, 6])
over(d, "barrel", c=[-0.25, 1.04, 0], r=[0.6, 0.31, 0.38])
over(d, "rump", c=[-0.72, 1.2, 0], r=[0.32, 0.21, 0.3])
over(d, "quarter", c=[-0.76, 1.0, 0.18], r=[0.24, 0.3, 0.17])
over(d, "belly", c=[-0.18, 0.86, 0], r=[0.6, 0.18, 0.37])
over(d, "tailhead", c=[-0.98, 1.3, 0])
for s in shapes(d):
    if s.get("color") == "@cape": s["color"] = "@body"
# ---- the head: smaller and longer than the bison's, held low, a pale muzzle (the wild yak's grey)
grow(d, "skull", 0.95, 0.95, 0.88); move(d, "skull", dy=-0.01)
grow(d, "poll", 0.9, 0.8, 0.85); grow(d, "forehead", 0.95, 0.95, 0.85); grow(d, "cheek", 0.85, 0.85, 0.8)
over(d, "face", a=[1.28, 0.92, 0], b=[1.46, 0.64, 0], ra=0.115, rb=0.085)
for i in ("muzzle", "nose", "lip", "nostril"): move(d, i, dx=0.03, dy=-0.02)
grow(d, "muzzle", 0.95, 1.0, 0.82); grow(d, "nose", 1.0, 0.85, 0.78); grow(d, "lip", 1.0, 1.0, 0.82); grow(d, "jaw", 1.0, 1.0, 0.85)
shape(d, "nostril")["c"][2] = 0.04
for i in ("muzzle", "lip"): shape(d, i)["color"] = "@muzzle"
add(d, {"id": "muzzlePale", "type": "ell", "op": "paint", "bone": "head", "c": [1.47, 0.66, 0], "r": [0.075, 0.07, 0.09], "kc": 0.035, "color": "@muzzle"}, after="nostril")
add(d, {"id": "forelock", "type": "ell", "bone": "head", "c": [1.2, 1.12, 0], "r": [0.14, 0.09, 0.15], "rot": [0, 0, -25], "k": 0.05, "color": "@body",
        "pat": "coarse", "hair": 0.2}, after="poll")
e = d["sculpt"]["eyes"]; e["at"] = [1.3, 0.95, 0.175]; e["from"] = [1.15, 0.95, 0]; e["r"] = 0.022
d["eyes"] = [1.3, 0.95, 0.175, 0.022]
# the HORNS: out of the sides of the head, OUT level, then UP and a little forward, the tips turned back and in
add(d, {"id": "horn", "type": "horn", "bone": "head", "when": "bull",
        "pts": [[1.13, 1.12, 0.13, 0.07], [1.13, 1.13, 0.26, 0.064], [1.15, 1.17, 0.4, 0.055], [1.17, 1.28, 0.49, 0.045], [1.16, 1.42, 0.51, 0.035],
                [1.11, 1.55, 0.47, 0.024], [1.04, 1.62, 0.41, 0.012], [0.99, 1.64, 0.37, 0.0]],
        "color": "@horn", "tip": "@hornTip", "tipAt": 0.55, "mirror": True}, after="forelock")
add(d, {"id": "hornCow", "type": "horn", "bone": "head", "when": "cow",
        "pts": [[1.13, 1.12, 0.13, 0.045], [1.14, 1.14, 0.24, 0.04], [1.16, 1.21, 0.32, 0.034], [1.16, 1.31, 0.35, 0.026], [1.12, 1.4, 0.33, 0.014], [1.08, 1.44, 0.3, 0.0]],
        "color": "@horn", "tip": "@hornTip", "tipAt": 0.5, "mirror": True}, after="horn")
# the ears: small, set low behind the horns
ear = shape(d, "ear")
r0 = [(ear["root"][0][j] + ear["root"][1][j]) / 2 for j in range(3)]
to = [1.08, 1.04, 0.19]
ear["root"] = [[round(to[j] + (p[j] - r0[j]) * .8, 4) for j in range(3)] for p in ear["root"]]
ear["edge"] = [[round(to[j] + (p[j] - r0[j]) * .8, 4) for j in range(3)] for p in ear["edge"]]
# ---- ROUND 2 (review: "head clearly out from the hump"): every head shape and the rig's head points 0.13 m forward and a
# little down, the neck lengthened to meet it
HDX, HDY = 0.13, -0.03
for sh in shapes(d):
    if sh.get("bone") == "head": move(d, sh["id"], dx=HDX, dy=HDY)
for k in ("head", "nose"):
    if k in d: d[k][0] += HDX; d[k][1] += HDY
for k in ("muzzle", "ears"): d[k][0] += HDX; d[k][1] += HDY; d[k][3] += HDX; d[k][4] += HDY
d["eyes"][0] += HDX; d["eyes"][1] += HDY; e["at"][0] += HDX; e["at"][1] += HDY; e["from"][0] += HDX; e["from"][1] += HDY
d["neck"][3] += HDX; d["neck"][4] += HDY
nk = shape(d, "neck"); move(d, "neck", dx=HDX * 0.5, dy=HDY * 0.5); grow(d, "neck", 1.0); nk["r"][0] += HDX * 0.5
# ---- THE SKIRT: hanging LOCKS (one `brush` of strands a part: the muskox's curtain, bigmam/muskox.py, rooted LOWER --
# the yak's back and upper flanks are short-haired, the skirt hangs from the mid flank): round the trunk's footprint
# from behind the elbow to the thigh, each lock rooted deep in the flank, out through the skin and down, flaring a
# little, to a ragged hem a hand above the ground; the locks by the legs ride the upper legs; a short beard of locks
# under the brisket at the midline only (none ahead of the forelegs: a reaching foreleg ran into them on the muskox)
BOT = 0.52   # (round 2: the hem at the knee, the lower legs showing; was .34, nearly to the ground)
CX, A, B = -0.06, 0.9, 0.41
S_BODY, S_FORE, S_HIND = [], [], []
th = 22.0
while th <= 158.0:
    a = math.radians(th)
    x, z = CX + A * math.cos(a), B * math.sin(a)
    y0 = 1.06 + 0.06 * math.sin(a)
    bot = BOT + rng.choice((-1, 1)) * rng.uniform(0.02, 0.1) + (0.08 if th < 34 or th > 148 else 0.0)
    r = 0.072 + rng.uniform(-0.012, 0.014)
    q = [[round(CX + (x - CX) * .85, 3), y0 + 0.12, round(z * .7, 3), r * 1.3], [round(CX + (x - CX) * .95, 3), round(y0 - 0.12, 3), round(z * .95, 3), r * 1.15],
         [round(x, 3), 0.72, round(z * 1.05, 3), r], [round(CX + (x - CX) * 1.03, 3), round(bot + 0.07, 3), round(z * 1.12, 3), r * .8],
         [round(CX + (x - CX) * 1.04, 3), round(bot, 3), round(z * 1.13, 3), r * .4]]
    (S_FORE if abs(x - 0.6) < 0.2 else S_HIND if abs(x + 0.72) < 0.2 else S_BODY).append(q)
    th += 3.4 + rng.uniform(-0.4, 0.4)
LOCK = {"type": "brush", "color": "@hair", "mirror": True, "k": 0.022, "pat": "coarse", "hair": 0.12}
# (round 2: every third lock the lighter TIP brown, so the skirt reads as locks and the form shows)
LOCKT = {**LOCK, "color": "@hairTip"}
def split(S): return [q for i, q in enumerate(S) if i % 3], [q for i, q in enumerate(S) if not i % 3]
(a1, a2), (f1, f2), (h1, h2) = split(S_BODY), split(S_FORE), split(S_HIND)
add(d, {"id": "hang", **LOCK, "strands": a1}, after="belly")
add(d, {"id": "hangT", **LOCKT, "strands": a2}, after="hang")
add(d, {"id": "hangF", **LOCK, "strands": f1, "bone": "legFLu"}, after="hangT")
add(d, {"id": "hangFT", **LOCKT, "strands": f2, "bone": "legFLu"}, after="hangF")
add(d, {"id": "hangH", **LOCK, "strands": h1, "bone": "legHLu"}, after="hangFT")
add(d, {"id": "hangHT", **LOCKT, "strands": h2, "bone": "legHLu"}, after="hangH")
# (the belly's middle: a second row of shorter locks hanging from under the barrel, the skirt's inner wall)
SB = []
for i in range(9):
    x = 0.45 - i * 0.13; z = 0.12 + 0.12 * (i % 2)
    SB.append([[x, 0.92, z * 0.5, 0.08], [x - 0.02, 0.7, z, 0.075], [x - 0.03, BOT + 0.12 + 0.05 * (i % 3), z * 1.1, 0.03]])
add(d, {"id": "hangB", **LOCK, "strands": SB}, after="hangH")
add(d, {"id": "skirtRoll", "type": "ell", "c": [-0.1, 0.86, 0.3], "r": [0.78, 0.18, 0.13], "k": 0.14, "color": "@hair", "mirror": True,
        "pat": "coarse", "hair": 0.3}, after="hangB")
SC = [[[0.82, 0.9, 0.0, 0.08], [0.8, 0.62, 0.0, 0.075], [0.78, BOT + 0.22, 0.0, 0.03]],
      [[0.76, 0.88, 0.08, 0.075], [0.74, 0.6, 0.09, 0.07], [0.72, BOT + 0.18, 0.1, 0.03]]]
add(d, {"id": "bib", **LOCK, "strands": SC, "mirror": False}, after="skirtRoll")
add(d, {"id": "bibR", **LOCK, "strands": [[[p[0], p[1], -p[2], p[3]] for p in SC[1]]], "mirror": False}, after="bib")
# ---- the TAIL: long, the dock to the hocks, a horse's bushy switch of long hair below it
TP = [[-0.98, 1.3], [-1.06, 1.2], [-1.08, 0.98], [-1.07, 0.72], [-1.05, 0.5]]
d["tail"] = {"path": TP, "r1": 0.05, "r2": 0.03, "tuft": 0, "sway": 10, "speed": 0.6}
over(d, "tail", bones=["tail", "tail1", "tail2"], pts=[[-0.96, 1.31, 0, 0.06], [-1.03, 1.26, 0, 0.055], [-1.07, 1.16, 0, 0.05], [-1.08, 1.0, 0, 0.045], [-1.075, 0.86, 0, 0.04]])
add(d, {"id": "switch", "type": "tube", "bones": ["tail1", "tail2"],
        "pts": [[-1.075, 1.08, 0, 0.07], [-1.09, 0.88, 0, 0.12], [-1.09, 0.66, 0, 0.13], [-1.08, 0.46, 0, 0.1], [-1.07, 0.32, 0, 0.04]],
        "k": 0.05, "color": "@tail", "pat": "coarse", "hair": 0.5}, after="tail")
# ---- the domestic PIEBALD: white patches (when `pied`): a blaze, the tail, the lower legs, patches on the flank
for i, (c, r) in enumerate((([1.38, 0.86, 0], [0.18, 0.2, 0.12]), ([-0.3, 1.2, 0.35], [0.32, 0.26, 0.2]), ([0.5, 1.3, 0.3], [0.22, 0.28, 0.2]),
                            ([-0.2, 0.8, 0], [0.5, 0.2, 0.5]))):
    add(d, {"id": f"pied{i}", "type": "ell", "op": "paint", "when": "pied", "c": c, "r": r, "kc": 0.05, "color": "@white", "mirror": c[2] > 0})
add(d, {"id": "dorsal", "type": "tube", "op": "paint", "when": "wild", "kc": 0.08, "color": "@stripe",
        "pts": [[0.62, 1.72, 0, 0.13], [0.3, 1.72, 0, 0.14], [0.0, 1.56, 0, 0.14], [-0.4, 1.5, 0, 0.14], [-0.8, 1.42, 0, 0.13], [-0.95, 1.36, 0, 0.1]]})
# ---- legs: the upper legs in the hair, the lower legs short and dark
for s in shapes(d):
    b = s.get("bone") or ""
    if b.startswith("leg") and s.get("color") == "@body": s["color"] = "@hair"
lower_body(d, 0.08, 1.02, 0.72)
# (round 2: the lower legs THICK and showing below the hem; the hooves dark above, pale at the tip)
for i in ("knee", "cannon", "fetlock", "pastern", "hock", "hcannon", "hfetlock", "hpastern"):
    sh = shape(d, i)
    if isinstance(sh.get("r"), list): sh["r"] = [sh["r"][0] * 1.3, sh["r"][1], sh["r"][2] * 1.3]
    for k in ("ra", "rb"):
        if k in sh: sh[k] *= 1.35
for i in ("fetlock", "hfetlock", "pastern", "hpastern"): shape(d, i)["color"] = "@leg2"
for i in ("toeo", "toei", "htoeo", "htoei"):
    t = shape(d, i); t["color"] = "@foot"; grow(d, i, 1.15, 1.1, 1.15)
    add(d, {"id": i + "Tip", "type": "ell", "op": "paint", "bone": t["bone"], "c": [t["c"][0] + 0.02, 0.0, t["c"][2]], "r": [0.08, 0.03, 0.06],
            "kc": 0.02, "color": "@hoofTip", "mirror": True}, after=i)
# the coat's lighter brown sheen over the hump, the back and the hips (the form reads)
for i, (c, r) in enumerate((([0.42, 1.62, 0.12], [0.36, 0.16, 0.22]), ([-0.2, 1.44, 0.18], [0.5, 0.14, 0.22]), ([-0.68, 1.3, 0.2], [0.26, 0.16, 0.16]),
                            ([0.62, 1.22, 0.3], [0.2, 0.2, 0.14]))):
    add(d, {"id": f"sheen{i}", "type": "ell", "op": "paint", "c": c, "r": r, "kc": 0.12, "color": "@sheen", "mirror": True})
# (ilib.wool -- the ice-age coat's quills -- tried in round 1 and dropped: its strands lie back ALONG the body, so on the
#  yak's flanks they stuck out level like a porcupine's; the yak's skirt HANGS: the locks above)
# ---- colours
W = {"body": "#2e2018", "hair": "#2a1c14", "hairTip": "#4a3324", "sheen": "#5e4430", "leg2": "#1c1410", "hoofTip": "#8e8474", "head": "#201610", "muzzle": "#4e4842", "nose": "#2a2420", "ear": "#2a1d16",
     "earIn": "#3a2a20", "leg": "#3a2a1e", "foot": "#2a2420", "tail": "#221812", "tuft": "#221812", "eye": "#120c08", "horn": "#c4baa8",
     "hornTip": "#3a342e", "belly": "#261a13", "white": "#ece6da", "stripe": "#4a3e34", "fore": "#2a1d16", "cape": "#2a1d16", "beard": "#261a13", "mat": "#261a13"}
d["c"] = W
d["sculpt"]["shade"] = {"on": "@body", "back": 0.92, "belly": 0.85}
DOM = {"params": {"wild": False}, "scale": 0.76}
BLACK = {"body": "#221a15", "hair": "#1e1712", "hairTip": "#463a30", "sheen": "#4a3e34", "leg": "#2e2620", "head": "#1c1612", "muzzle": "#2e2824", "belly": "#1a1410", "tail": "#1a1410", "horn": "#bab0a0", "hornTip": "#3a342e"}
d["coats"] = [
    {"name": "wild (blackish brown)"},
    {"name": "domestic black", **DOM, **BLACK},
    {"name": "domestic black", **DOM, **BLACK},
    {"name": "domestic piebald", **DOM, **BLACK, "params": {"wild": False, "pied": True}, "tail": "#ece6da", "hairTip": "#3a3028", "leg": "#e2dccf"},
    {"name": "domestic brown", **DOM, "body": "#5a3a24", "hair": "#4e3220", "hairTip": "#8a6440", "sheen": "#86603e", "leg": "#5a3a24", "head": "#4a3020", "muzzle": "#6a5444", "belly": "#4e3220",
     "tail": "#3e2818", "horn": "#bab0a0", "hornTip": "#3a342e"},
    {"name": "domestic white", **DOM, "body": "#e6e0d4", "hair": "#e2dccf", "hairTip": "#c8bfb0", "sheen": "#f4f0e8", "head": "#e0dacd", "muzzle": "#c8bcb0", "belly": "#e2dccf",
     "tail": "#ece6da", "nose": "#6a5a54", "leg": "#d8d0c2", "foot": "#4a4440", "horn": "#d8d0c0", "hornTip": "#8a8070", "ear": "#e0dacd", "earIn": "#d6b8b0"},
]
d["_coats"] = ("COATS (by seed): wild (blackish brown, grey muzzle, pale dorsal stripe: the bull at full size); domestic (.76) black (twice), "
               "black-and-white piebald, brown, white")
d["variants"] = {"cow": {"params": {"bull": False, "cow": True, "adult": True, "wild": False}, "scale": 0.7},
                 "calf": {"params": {"bull": False, "cow": False, "adult": False, "wild": False}, "scale": 0.35,
                          "colors": {"hair": "#3a2a20", "body": "#3a2a20", "head": "#3a2a20"}}}
d["_variants"] = "VARIANTS: `cow` -- .7, thin horns; `calf` -- .35, hornless, browner"
d["_about"] = ("THE YAK (Bos grunniens / B. mutus; 2026-12-21, code/tools/creaturegen/rework/living3/yak.py -- written whole by it, on the bison's "
               "plan, its skirt hanging locks): a massive ox of the high plateau, the wild bull ~1.8 m at the withers (domestic "
               "coats .76 of it): a high shoulder hump, a level back, full hindquarters; a long narrow head carried low, a grey muzzle in the "
               "wild; a LONG SKIRT of coarse hair hanging from the flanks, belly, chest and upper legs almost to the ground; horns out "
               "from the sides of the head, up and a little forward, the tips turned back and in; small ears; a long bushy horse-like tail "
               "to the hocks. Coats: wild blackish brown with a pale dorsal stripe; domestic black, piebald, brown, white. Variants cow, calf.")
d.pop("_quality", None)
scale_def(d, F)
save("mammals/yak", d)
index("creatures/mammals/yak", "creatures/mammals/")
check("creatures/mammals/yak")
if "--shot" in sys.argv:
    shot("creatures/mammals/yak", "yak", views="side,q")
    shot("creatures/mammals/yak", "yak_pied", views="side,q", dress={"coat": 3})
    face("creatures/mammals/yak", "yak", 1.2, 0.95, 1.2, look=(1.5, 0.3, 1.1))
