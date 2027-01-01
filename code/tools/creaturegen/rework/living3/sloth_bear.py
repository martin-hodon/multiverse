# THE SLOTH BEAR (Melursus ursinus; 2026-12-21, rework/living3/sloth_bear.py), reshaped from the brown bear (its rig,
# sculpt and claws; carn/clib.py) with hanging locks from primlib.py (the colobus's mantle helper, imported). What makes
# it a sloth bear and not a black bear: a SHAGGY long black coat, longest in a MANE over the nape, neck and shoulders
# (hanging locks), the ears lost in it; a long, narrow, PALE grey-buff MUZZLE with loose protrusible lips (it sucks up
# termites) and a bare grey snout; small eyes; a pale cream U/Y-shaped CHEST MARK; LONG curved PALE ivory FORE CLAWS
# (8 cm), the hind ones shorter; a leggy, low-backed, unkempt build, the hump less than a brown bear's. 1.6 m head-body,
# 75 cm at the shoulder. Coats: black (the common), rusty-black (brown-tinged), Sri Lankan (shorter-haired, smaller).
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import *                     # noqa: F401,F403
from primlib import hanging_locks, strands
import l3lib

d = load("mammals/bear")
d["name"] = "sloth-bear"
d.pop("variants", None)
scale_def(d, 0.7)
lift(d, 0.02, 0.02)
# ---- the build: the hump lower, the back level, the barrel a little slimmer
grow(d, "hump", 1.0, 0.7, 0.9); move(d, "hump", 0, -0.03, 0)
grow(d, "barrel", 1.0, 0.95, 0.92); grow(d, "belly", 1.0, 0.9, 0.92)
# ---- the LONG PALE MUZZLE: the face before the eyes stretched and narrowed, the lips loose and protruding
e0 = d["sculpt"]["eyes"]["at"][0]
snout(d, 1.7, x0=e0, fy=0.85, fz=0.72)
for i in ("muzzle", "bridge", "jaw"): over(d, i, color="@muzzle")
mz = shape(d, "muzzle"); nz = shape(d, "nose")
add(d, {"id": "lips", "type": "ell", "bone": "head", "c": [mz["b"][0] - 0.005, mz["b"][1] - 0.04, 0], "r": [0.05, 0.03, 0.05],
        "k": 0.02, "color": "@lip"})
over(d, "nose", color="@nose", r=[nz["r"][0] * 1.1, nz["r"][1] * 1.2, nz["r"][2] * 1.05])
d["sculpt"]["eyes"]["r"] *= 0.85
# ---- the ears: small, lost in the shag
ear_fin(d, fx=0.85, fy=0.8, fz=0.85, dy=-0.01)
# ---- the LONG PALE FORE CLAWS: stretched 1.9x from their roots, curved down at the tips, ivory
for i in range(4):
    c = shape(d, f"claw{i}"); p0 = c["pts"][0]; n = len(c["pts"])
    c["pts"] = [[p0[0] + (p[0] - p0[0]) * 1.9, p[1] - 0.012 * (j / (n - 1)) ** 2, p[2], p[3] * 1.1] for j, p in enumerate(c["pts"])]
    c["color"] = "@claw"; c.pop("tip", None)
for i in range(3): over(d, f"hclaw{i}", color="@claw")
for i in range(4): over(d, f"claw{i}", sides=8)
for i in range(3): over(d, f"hclaw{i}", sides=8)
# ---- the CHEST MARK: a pale U/Y -- two arms up the sides of the chest meeting low on the breast, a stem down
ch = shape(d, "chest"); nk = shape(d, "neck")
xf = ch["c"][0] + ch["r"][0] * 0.92
for i in range(11):      # (a U of small paints round the front of the chest: the arms rising to the shoulders' fronts)
    th = math.radians(-75 + 15 * i)
    y = 0.44 + 0.17 * (1 - math.cos(th)) / (1 - math.cos(math.radians(75)))
    add(d, paint(f"chestU{i}", [xf - 0.02, y, 0.14 * math.sin(th)], [0.14, 0.04, 0.032], "@mark", 0.008))
# ---- the SHAG: hanging locks over the nape, neck, shoulders and the upper flanks, longest at the shoulders
rng = random.Random(7)
na = d["neck"]
R = []
for row, (ph, Lb) in enumerate(((10, 0.26), (30, 0.3), (50, 0.28), (70, 0.22), (88, 0.14))):
    for i in range(15):
        t = i / 14
        x = 0.05 + (na[3] - 0.05) * t + (rng.random() - 0.5) * 0.03       # shoulders .. behind the ears
        u = max(0.0, min(1.0, (x - 0.35) / 0.3))                          # the trunk's section -> the neck's
        cy, ry, rz = 0.56 + 0.1 * u, 0.25 - 0.06 * u, 0.25 - 0.07 * u
        a = math.radians(ph + (rng.random() - 0.5) * 8)
        y, z = cy + ry * math.cos(a), rz * math.sin(a)
        L = Lb * (1.15 - 0.6 * abs(t - 0.45))
        R.append(([x, y, z], [0.1, 0.0, 0.995], L, 0.03))
S = hanging_locks("shag", R, rng, "@shag", bone="body", r0=0.03, out=0.02, back=0.06, vary=0.35, sag=0.5)
# the crown's mop: a tuft of locks over the top of the head, hiding the ears
cr = shape(d, "cranium")
RH = []
for i in range(9):
    t = i / 8; x = cr["c"][0] - cr["r"][0] * 0.7 + cr["r"][0] * 0.9 * t
    for ph in (15, 45, 72):
        a = math.radians(ph + (rng.random() - 0.5) * 10)
        RH.append(([x, cr["c"][1] + cr["r"][1] * 0.95 * math.cos(a), cr["r"][2] * 0.95 * math.sin(a)], [0.0, 0.0, 1.0], 0.1 + 0.04 * rng.random(), 0.02))
S += hanging_locks("mop", RH, rng, "@shag", bone="head", r0=0.022, out=0.015, back=0.05, vary=0.3, sag=0.5)
strands(S, n=6, sides=5, far_every=3, skin=0.4)   # (the triangle budget: 220 lock horns were 72k of its 85k near triangles)
for s in S:
    if s["id"].startswith("shag") and s["pts"][0][0] > na[0]: s["bone"] = "neck"
    add(d, s)
d["c"] = {"body": "#141210", "hump": "#181512", "head": "#16130f", "cheek": "#1a1612", "belly": "#120f0d", "leg": "#100e0c",
          "foot": "#0e0c0a", "muzzle": "#a89c8a", "lip": "#b4a898", "ear": "#16130f", "earIn": "#100e0c", "tail": "#141210",
          "nose": "#3a3430", "eye": "#140c08", "lid": "#0c0806", "claw": "#e4dccb", "mark": "#e8dcc4", "shag": "#221d18"}
d["coats"] = [{"name": "black"}, {"name": "black"},
              {"name": "rusty", "body": "#2a1e16", "hump": "#30221a", "shag": "#3a2a1e", "head": "#261c14", "mark": "#d8c4a0"},
              {"name": "Sri Lankan", "scale": 0.85, "muzzle": "#9a8e7c", "mark": "#d8ccb4"}]
d["_about"] = ("THE SLOTH BEAR (Melursus ursinus; 2026-12-21, code/tools/creaturegen/rework/living3/sloth_bear.py): reshaped from the "
               "brown bear (its rig, sculpt and claws; carn/clib.py) at .7, the hump lowered; a SHAGGY black coat with a MANE of "
               "hanging locks (primlib.hanging_locks) over the nape, neck, shoulders and upper flanks, the small ears lost in it; "
               "a LONG narrow PALE grey-buff MUZZLE with loose protruding lips and a grey snout; small eyes; a pale cream U/Y "
               "CHEST MARK; LONG curved ivory FORE CLAWS. 1.6 m head-body, 75 cm at the shoulder. Coats: black, rusty, Sri Lankan.")
save("mammals/sloth-bear", d)
l3lib.index("creatures/mammals/sloth-bear", "creatures/mammals/")
l3lib.check("creatures/mammals/sloth-bear")
if "--shot" in sys.argv:
    hd = d["head"]
    l3lib.face("creatures/mammals/sloth-bear", "sloth-bear", hd[0] + 0.1, hd[1] - 0.02, 0.85, views="side,q")
