# THE CARACAL (Caracal caracal; 2026-12-20, rework/living3/caracal.py). What makes it a caracal, not a lynx: a slender,
# long-legged desert cat (45 cm at the shoulder, 80 cm head-body) in ONE PLAIN tawny sandy-red coat (no spots, no ruff),
# a white belly and chin; TALL narrow pointed EARS, black on the back, ending in LONG BLACK TUFTS (4-5 cm); the face
# marked in black -- a dark line from the inner corner of the eye down to the nose, a black spot at the whisker base,
# white round the eye and on the lips; a short (25 cm) plain tail reaching the hock. Base: the lynx (cat frame, the
# tiger's sculpt) at .76, the trunk slimmed, the legs longer and thinner, the ears re-drawn.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import *          # noqa: F401,F403  (load, scale_rig, shapes, shape, grow, move, over, add, drop, lift, tail_arc ...)
from l3lib import check, face, index

PATH = "mammals/caracal"
d = load("mammals/lynx")
F = 0.76
scale_rig(d, F); scale_sculpt(d["sculpt"], F); d["params"]["s"] *= F
d["name"] = "caracal"
d.pop("variants", None)

# ---- slim and leggy: the trunk narrower, the legs thinner, then the whole trunk raised (longer legs)
region_map(d, ("body", "neck"), lambda p: [p[0], p[1], p[2] * 0.86], 1.0, [1, 0.95, 0.86])
for s in shapes(d):
    if region(s) in ("fore", "hind"):
        map_shape(s, lambda p: [p[0], p[1], p[2] * 0.9], 1.0, [0.84, 1, 0.84])
        if s.get("type") == "cone": s["ra"] *= 0.84; s["rb"] *= 0.84
        if s.get("type") == "tube": s["pts"] = [p[:3] + [p[3] * 0.84] for p in s["pts"]]
for k in ("front", "hind"): d["legs"][k][2] *= 0.9
d["legs"]["radii"] = [v * 0.84 for v in d["legs"]["radii"]]
for k in ("rear", "front"): d[k][5] *= 0.86
lift(d, 0.035, 0.04)
grow(d, "belly", 0.88, 0.7, 0.66); move(d, "belly", 0, -0.024, 0)
grow(d, "pouch", 0.9, 0.8, 0.9); move(d, "pouch", 0, 0.0, 0)
shorten(d, 0.9)
for i in ("paw", "hpaw"): grow(d, i, 0.9, 0.95, 0.86)

# ---- the head: no lynx ruff; a little smaller and narrower, the muzzle a touch longer
drop(d, "^ruff")
head_scale(d, 1.04, fv=[1.04, 1.04, 0.96])
grow(d, "neck", 1.0, 1.05, 1.0)
snout(d, 1.0)
grow(d, "cheek", 0.9, 0.95, 0.85); grow(d, "jowl", 0.9, 0.9, 0.85)

# ---- the EARS: tall and narrow (1.45 x the lynx's), black backs, the TUFT drawn out long from the tip
for s in shapes(d):
    if s.get("type") == "fin" and s.get("id") == "ear":
        c0 = [sum(p[i] for p in s["root"]) / len(s["root"]) for i in range(3)]
        map_shape(s, lambda p: [c0[0] + (p[0] - c0[0]) * 0.85, c0[1] + (p[1] - c0[1]) * 1.42, c0[2] + (p[2] - c0[2]) * 0.9], 1.0)
        E = s["edge"]; tip = s["corners"][0]
        # the tuft: the narrow spike round the tip corner pulled up (the points above the ear's shoulders)
        ys = sorted(p[1] for p in E); y0 = E[tip - 4][1]
        top = E[tip]
        # (the fin's own tip spike kept short; the TUFT is a brush cone added on the ear bone below)
        for p in E:   # the spike above the shoulders compressed (the brush cone below gives the tuft its body)
            if p[1] > y0: p[1] = y0 + (p[1] - y0) * 0.55
        TIP = list(top); SH = [(E[tip - 4][i] + E[tip + 4][i]) / 2 for i in range(3)]
        s["color"] = "@earBack"; s["inner"] = "@earIn"; s["rimColor"] = "@black"; s["rim"] = 0.008
ux = [TIP[i] - SH[i] for i in range(3)]; ul = math.sqrt(sum(v * v for v in ux)); ux = [v / ul for v in ux]
add(d, {"id": "tuft", "type": "cone", "bone": "earL", "a": SH, "b": [TIP[i] + ux[i] * 0.012 for i in range(3)],
        "ra": 0.0036, "rb": 0.0012, "k": 0.002, "kc": 0.001, "color": "@black", "mirror": True})
# the ear's rig (the bone) a little taller
e = d["ears"]; e[4] = e[1] + (e[4] - e[1]) * 1.3

# ---- the FACE MARKS: the lynx's tear decals kept black (eye to nose), a black whisker-base spot, white round the eye
drop(d, "^tear[0-9]")
for i in ("eyeIn", "eyeOut", "lipL0", "lipL1", "lipL2"):
    if has(d, i): over(d, i, color="@black")
# the TEAR LINE: one run of short overlapping paints from the inner eye down the bridge's side to the nose's side
ein = shape(d, "eyeIn")["c"]; ns = shape(d, "nose")["c"]
pa, pb = [ein[0] + 0.002, ein[1] - 0.002, ein[2] - 0.004], [ns[0] - 0.012, ns[1] - 0.004, 0.014]
for i in range(5):
    a = [pa[j] + (pb[j] - pa[j]) * i / 5 for j in range(3)]; b = [pa[j] + (pb[j] - pa[j]) * (i + 1) / 5 for j in range(3)]
    c = [(a[j] + b[j]) / 2 for j in range(3)]; L = math.hypot(b[0] - a[0], b[1] - a[1])
    ang = math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))
    add(d, paint(f"tearL{i}", c, [0.0042 - 0.0004 * i, L * 0.9, 0.02], "@black", 0.0026, bone="head", rot=[0, 0, ang], mirror=True))
pd = shape(d, "pad"); E = d["sculpt"]["eyes"]
add(d, paint("whiskSpot", [pd["c"][0] - 0.002, pd["c"][1] + pd["r"][1] * 0.75, pd["c"][2] + pd["r"][2] * 0.85], [0.009, 0.006, 0.01], "@black", 0.004,
             bone="head", mirror=True))
add(d, paint("eyeBelow", [E["at"][0] - 0.002, E["at"][1] - E["r"] * 1.15, E["at"][2] + 0.002], [0.011, 0.0035, 0.012], "@muzzle", 0.003, bone="head", mirror=True))
add(d, paint("eyeAbove", [E["at"][0] - 0.004, E["at"][1] + E["r"] * 1.05, E["at"][2] - 0.002], [0.009, 0.003, 0.012], "@muzzle", 0.003, bone="head", mirror=True))
# (the black brow stripes over the eyes to the ears' base)
sk = shape(d, "skull")
add(d, paint("browLine", [sk["c"][0] + 0.006, sk["c"][1] + sk["r"][1] * 0.9, 0.018], [0.022, 0.004, 0.006], "@line", 0.002, bone="head", rot=[0, 0, -10], mirror=True))

# ---- the coat: plain, no spots; a sleek short coat (the lynx's long fur trimmed)
for s in shapes(d):
    if s.get("pat") == "lynx": s.pop("pat")
d.pop("pat", None)
M = d["sculpt"]["mesh"]; M["tris"] = [12000, 3000]; M["cell"] = M.get("cell", 0.0068) * 0.8; M["focus"] = {"head": 6}
C = d["sculpt"]["coat"]; C["len"] = 0.012; C["gap"] = 0.006; C["r"] = 0.0016; C["tip"] = "#e0b888"; C["base"] = "#9a6038"; C["darkTip"] = "#7a4a2a"; C["dark"] = 0.15

# ---- the TAIL: 25 cm, plain, reaching the hock, a little darker toward the end
root = [d["rear"][0] - d["rear"][3] * 0.95, d["rear"][1] + 0.01]
tail_arc(d, root, 0.2, -0.35, -1.6, 0.025, 0.022, n=4, sway=14, speed=0.8)
tail_sweep(d, lambda t: 0.027 - 0.008 * t, m=10, k=0.018, kc=0.004, color="@tail", bands=[[0.8, 1.0, "@tailTip"]], bandEdge=0.03)

d["colors"] = {"body": "#b47a4e", "back": "#a66d44", "muzzle": "#efe4d2", "ear": "#2a1e16", "earBack": "#2a1e16", "earIn": "#e8ddcc",
               "leg": "#bc8050", "eye": "#b89a40", "nose": "#a8685a", "tail": "#b47548", "tailTip": "#6a4430", "white": "#f2ebe0",
               "ruff": "#e2d2bc", "black": "#16110c", "tear": "#16110c", "line": "#3a2618"}
d["coats"] = [{"name": "sandy-red"}, {"name": "sandy-red"},
              {"name": "pale (desert)", "colors": {"body": "#c89a6a", "back": "#bc8c5c", "leg": "#cca070", "tail": "#c49668"}},
              {"name": "brick red", "colors": {"body": "#a8603a", "back": "#9c5632", "leg": "#ac6840", "tail": "#a45e38"}}]
d["_about"] = ("THE CARACAL (Caracal caracal; 2026-12-20, code/tools/creaturegen/rework/living3/caracal.py): the desert lynx of Africa and "
               "south-west Asia, built from the lynx (cat frame, the tiger's sculpt) at .76 and reshaped -- slender and long-legged "
               "(45 cm at the shoulder, 80 cm head-body), one plain tawny sandy-red coat with a white belly and chin, no spots, no "
               "ruff; tall narrow pointed ears, black on the back, ending in long black tufts; black face marks (a line from the "
               "inner eye to the nose, a spot at the whisker base, brow lines) and white round the eyes; a short plain 25 cm tail. "
               "Coats: sandy-red, pale (desert), brick red. Written whole by its script.")
save(PATH, d)
index("creatures/" + PATH, "creatures/mammals/")
check("creatures/" + PATH)
if "--shot" in sys.argv:
    e = d["sculpt"]["eyes"]
    face("creatures/" + PATH, "caracal", e["at"][0] + 0.02, e["at"][1] - 0.01, 0.2, views="side,q")
