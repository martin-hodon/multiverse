# THE BABIRUSA (Babyrousa celebensis, the North Sulawesi babirusa; 2026-12-21, rework/living3/babirusa.py). What makes it a
# babirusa, not a boar: NEAR-HAIRLESS GREY skin, WRINKLED in folds over the neck and shoulders; a slimmer barrel on SLIM
# LONGER LEGS (a deer-pig), no crest, no bristle coat; a smaller head with a long tapering snout to a small disc; and the
# boar's (male's) UPPER CANINE TUSKS growing UP THROUGH THE TOP OF THE SNOUT and curving back toward the forehead, the lower
# tusks up outside the lips beside them; small ears; a thin tail with a little tuft. 0.7 m at the shoulder, 1 m long.
# Base: the wild boar at .8, reshaped. Variant `sow`: no tusks (hers are tiny), a little smaller.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigC_lib import *        # noqa: F401,F403
from l3lib import check, face, index

PATH = "mammals/babirusa"
F = 0.8
d = load("mammals/boar")
d["name"] = "babirusa"
d.pop("extras", None); d.pop("pat", None); d.pop("patOn", None); d.pop("mount", None)
scale_def(d, F)
d["params"] = {"adult": True, "tusks": True}
d["shy"] = 12; d["graze"] = 0.8
drop(d, "crest", "crestN", "stripe0", "stripe1", "stripe2", "stripe3", "tusk")
for s in shapes(d): s.pop("pat", None)

# ---- the SLIM barrel: narrower and a little shallower; the shoulders not heavy
for i in ("shoulder", "withers", "barrel", "rump", "ham", "belly", "neck", "jowl"):
    grow(d, i, 1.0, 0.92, 0.8)
grow(d, "withers", 1.0, 0.8, 0.9); move(d, "withers", 0, -0.015, 0); move(d, "shoulder", 0, -0.01, 0)
over(d, "ham", c=[shape(d, "ham")["c"][0], shape(d, "ham")["c"][1], round(shape(d, "ham")["c"][2] * 0.8, 4)])
# ---- the head: smaller, the snout longer and tapering
cr = shape(d, "cranium")["c"][:]
for s in shapes(d):
    if s.get("bone") == "head":
        for k in ("c", "a", "b"):
            if k in s: s[k] = [round(cr[0] + (s[k][0] - cr[0]) * 0.95, 4), round(cr[1] + (s[k][1] - cr[1]) * 0.9, 4), round(s[k][2] * 0.85, 4)]
        if isinstance(s.get("r"), list): s["r"] = [round(s["r"][0] * 0.9, 4), round(s["r"][1] * 0.86, 4), round(s["r"][2] * 0.82, 4)]
        for k in ("ra", "rb"):
            if k in s: s[k] = round(s[k] * 0.84, 4)
        if s.get("type") == "sphere": s["r"] = round(s["r"] * 0.85, 4)
grow(d, "cheek", 0.85, 0.8, 0.8); grow(d, "snout", 0.85, 0.8, 0.8); grow(d, "disc", 0.85, 0.8, 0.8)
e = d["sculpt"]["eyes"]
e["at"] = [round(cr[0] + (e["at"][0] - cr[0]) * 0.95, 4), round(cr[1] + (e["at"][1] - cr[1]) * 0.9, 4), round(e["at"][2] * 0.85, 4)]
e["from"] = [round(e["at"][0] - 0.05, 4), e["at"][1], 0.0]
# small ears
for s in shapes(d):
    if s.get("bone") == "earL":
        o = s.get("root", [s.get("c")])[0]
        for k in ("root", "edge"):
            if k in s: s[k] = [[round(o[j] + (p[j] - o[j]) * 0.7, 4) for j in range(3)] + p[3:] for p in s[k]]
        if s.get("type") == "ell": grow(d, s["id"], 0.75)
# ---- the LONGER SLIM LEGS
DY = 0.05
lower_body(d, -DY, d["legs"]["front"][1], d["legs"]["hind"][1])
for s in shapes(d):
    b = s.get("bone") or ""
    if b.startswith("leg"):
        for k in ("ra", "rb"):
            if k in s: s[k] = round(s[k] * 0.85, 4)
        if s.get("type") == "sphere": s["r"] = round(s["r"] * 0.85, 4)
        if isinstance(s.get("r"), list) and s.get("type") == "ell": s["r"] = [round(s["r"][0] * 0.85, 4), s["r"][1], round(s["r"][2] * 0.85, 4)]
        if "pts" in s: s["pts"] = [p[:3] + [round(p[3] * 0.85, 4)] + p[4:] for p in s["pts"]]
d["legs"]["radii"] = [round(v * 0.85, 4) for v in d["legs"]["radii"]]
# ---- WRINKLES: dark folds round the neck and over the shoulder (paint), and a few raised ridges
nk = shape(d, "neck"); sh = shape(d, "shoulder")
for i in range(4):
    x = nk["c"][0] - 0.05 * i + 0.04
    add(d, {"id": f"fold{i}", "type": "ell", "op": "paint", "c": [round(x, 4), round(nk["c"][1] + 0.01, 4), 0.0], "r": [0.011, 0.15 - 0.012 * (i % 2), 0.3],
            "rot": [0, 0, -12 - 5 * i + 3 * (i % 2)], "kc": 0.01, "color": "@fold"})
for i in range(3):
    x = sh["c"][0] - 0.06 - 0.05 * i
    add(d, {"id": f"sfold{i}", "type": "ell", "op": "paint", "c": [round(x, 4), round(sh["c"][1] + 0.02, 4), 0.0], "r": [0.01, 0.1 + 0.015 * i, 0.3],
            "rot": [0, 0, 18 + 6 * i], "kc": 0.01, "color": "@fold"})
# ---- THE TUSKS
def curved(base, length, th0, th1, r0, spread, n=26):
    """a curved tusk/horn [x, y, z, r]: the heading turns evenly th0 -> th1 (degrees from +x in the side plane), `spread`
    outward (z) by the tip; girth r0 tapering to a point"""
    p = list(base); out = []; ds = length / (n - 1)
    for i in range(n):
        t = i / (n - 1)
        out.append([round(p[0], 4), round(p[1], 4), round(base[2] + spread * t, 4), round(r0 * (1 - t) ** 0.7 + 0.0015 if i < n - 1 else 0.0, 4)])
        a = math.radians(th0 + (th1 - th0) * t); p[0] += math.cos(a) * ds; p[1] += math.sin(a) * ds
    return out
fc = shape(d, "face"); br = shape(d, "brow")
# the upper tusks: rooted in the upper jaw inside the snout, through the top of the snout and back over the face
T = 0.8
ux = fc["a"][0] + T * (fc["b"][0] - fc["a"][0])
uy = fc["a"][1] + T * (fc["b"][1] - fc["a"][1])
ytop = max(uy + fc["ra"] + (fc["rb"] - fc["ra"]) * T, br["a"][1] + T * (br["b"][1] - br["a"][1]) + br["ra"] + (br.get("rb", br["ra"]) - br["ra"]) * T)
add(d, {"id": "tuskUp", "type": "horn", "bone": "head", "pts": curved([round(ux, 4), round(ytop - 0.035, 4), 0.024], 0.27, 84, 222, 0.0095, 0.03),
        "color": "@tusk", "mirror": True, "when": "tusks"})
add(d, {"id": "tuskSocket", "type": "ell", "bone": "head", "c": [round(ux, 4), round(ytop - 0.012, 4), 0.024], "r": [0.022, 0.014, 0.018], "k": 0.008,
        "color": "@muzzle", "mirror": True, "when": "tusks"})
lp = shape(d, "lip")
lx = lp["c"][0] + lp["r"][0] * 0.45
add(d, {"id": "tuskLo", "type": "horn", "bone": "head", "pts": curved([round(lx, 4), round(lp["c"][1] - 0.005, 4), round(lp["r"][2] * 0.75, 4)], 0.13, 95, 165, 0.008, 0.02),
        "color": "@tusk", "mirror": True, "when": "tusks"})
# ---- the tail: thin with a little tuft
d["c"].update({"body": "#7c736c", "back": "#6a625c", "belly": "#9a8c84", "cheek": "#8a7e76", "muzzle": "#6e6560", "leg": "#6a625c",
               "tail": "#5e5650", "ear": "#5e5650", "nose": "#8a6e68", "foot": "#2a2422", "tusk": "#ece4d0", "fold": "#625a54"})
d["variants"] = {"sow": {"scale": 0.9, "params": {"tusks": False}}, "piglet": {"scale": 0.3, "params": {"tusks": False}}}
d["_variants"] = "VARIANTS: `sow` (no tusks, .9), `piglet` (.3)"
d["sculpt"]["_about"] = "the babirusa, from the wild boar's sculpt at .8 (rework/living3/babirusa.py)"
d["_about"] = ("THE BABIRUSA (Babyrousa celebensis; 2026-12-21, code/tools/creaturegen/rework/living3/babirusa.py): from the wild boar at .8, "
               "reshaped -- 0.7 m at the shoulder; near-hairless grey skin wrinkled in folds over the neck and shoulders, no crest; a "
               "slimmer barrel on slim longer legs; a smaller head with a long tapering snout; the boar's UPPER TUSKS growing up through "
               "the top of the snout and curving back toward the forehead, the lower tusks up outside the lips; small ears; a thin tail. "
               "Variants: `sow` (no tusks), `piglet`. Written whole by its script.")
save(PATH, d)
index("creatures/" + PATH, "creatures/mammals/")
check("creatures/" + PATH)
if "--shot" in sys.argv:
    face("creatures/" + PATH, "babirusa", e["at"][0] + 0.05, e["at"][1] - 0.01, 0.45, views="side,q")
