# THE SAIGA (2026-12-19, rework/mammalsA): Saiga tatarica, the steppe antelope -- 0.72 m at the shoulder, ~1.25 m long,
# a ram ~40 kg. What makes it a saiga: the NOSE -- a big, soft, bulbous PROBOSCIS hanging down over the mouth, the
# nostrils opening downward at its end, the face's profile a swollen arch from the brow to it; a STOCKY barrel body on
# short thin legs, a short thick neck, a large head with big eyes set high and short ears; the ram's waxy, translucent
# AMBER horns, ~25 cm, rising nearly straight up and a little back, the lower two thirds RINGED, curving out and their
# tips in (a lyre); a sandy-cinnamon coat, white belly and inner legs, a short tail. Variant `ewe`: hornless, smaller.
# On the impala's deer frame and sculpt (the pronghorn's way, rework/bigmam/pronghorn.py): the impala's marks and horns
# gone, the trunk deepened, the legs cut short (aung.lower_body), the neck shortened, the head enlarged and the nose
# built over the muzzle; the whole at .8 at the end (params.s and the written numbers together).
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aung import *

d = load("mammals/impala")
fr = frame("deer")
d["name"] = "saiga"
d["shy"] = 18; d["graze"] = 1.1
d["params"] = {"s": 0.74, "bulk": 1.0, "ram": True}
P = {**fr["params"], **d["params"]}
for k in ("neck", "head", "muzzle", "nose", "ears", "eyes", "tail"):
    d[k] = ev(d[k], P)
d["legs"] = ev(d["legs"], P)
# ---- the impala's marks and horns gone
drop(d, "horn0", "rumpB", "rumpW", "tuft", "tailStripe", "browW", "gland", "rumpPatch", "throatW", "throatW2")
# ---- the trunk: a deep round barrel
for i, f in (("chest", (1.0, 1.2, 1.18)), ("barrel", (1.02, 1.22, 1.18)), ("belly", (1.0, 1.2, 1.12)), ("withers", (1.0, 1.05, 1.18)),
             ("girth", (1.0, 1.2, 1.15)), ("loin", (1.0, 1.12, 1.15)), ("rump", (1.0, 1.1, 1.12)), ("haunch", (1.0, 1.08, 1.12)), ("breast", (1.0, 1.1, 1.15))):
    grow(d, i, *f)
move(d, "belly", dy=-0.016); move(d, "girth", dy=-0.016)
# ---- the legs short: everything above them down 9 cm (at the impala's size)
lower_body(d, 0.09, d["legs"]["front"][1], d["legs"]["hind"][1])
# ---- the neck shorter and thicker: the head cluster drawn back and down onto it
DX, DY = -0.07, -0.11
HEADB = ("head", "earL", "earR")
for s in shapes(d):
    if s.get("bone") in HEADB: move(d, s["id"], DX, DY)
    elif s.get("bone") == "neck": move(d, s["id"], DX * .5, DY * .5)
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [e[k][0] + DX, e[k][1] + DY, e[k][2]]
for k, idx in (("head", [(0, 1)]), ("muzzle", [(0, 1), (3, 4)]), ("nose", [(0, 1)]), ("ears", [(0, 1), (3, 4)]), ("eyes", [(0, 1)])):
    for a, b in idx: d[k][a] = round(d[k][a] + DX, 4); d[k][b] = round(d[k][b] + DY, 4)
d["neck"][3] = round(d["neck"][3] + DX, 4); d["neck"][4] = round(d["neck"][4] + DY, 4)
d["neck"][6] = round(d["neck"][6] * 1.2, 4); d["neck"][7] = round(d["neck"][7] * 1.2, 4)
grow(d, "neck", 0.82, 1.3, 1.25); grow(d, "neckBase", 1.0, 1.1, 1.15); grow(d, "throat", 1.0, 1.2, 1.2)
# ---- the head: larger, about the cranium
piv = shape(d, "cranium")["c"]
HG = 1.2
def big(p): return [round(piv[j] + (p[j] - piv[j]) * HG, 4) for j in range(3)] + list(p[3:])
for s in shapes(d):
    if s.get("bone") not in HEADB: continue
    for k in ("c", "a", "b"):
        if k in s: s[k] = big(s[k])
    for k in ("root", "edge"):
        if k in s: s[k] = [big(p) for p in s[k]]
    if isinstance(s.get("r"), list): s["r"] = [round(x * HG, 4) for x in s["r"]]
    for k in ("ra", "rb"):
        if k in s: s[k] = round(s[k] * HG, 4)
ear = shape(d, "ear"); r0 = [(ear["root"][0][j] + ear["root"][1][j]) / 2 for j in range(3)]
ear["edge"] = [[round(r0[j] + (p[j] - r0[j]) * .62, 4) for j in range(3)] for p in ear["edge"]]
e["at"] = big(e["at"]); e["from"] = big(e["from"]); e["r"] = round(e["r"] * 1.35, 4)
e["at"][1] = round(e["at"][1] + 0.008, 4); e["sink"] = 0.56
cr = shape(d, "cranium")["c"]
grow(d, "cranium", 1.05, 1.08, 1.1)
# ---- the NOSE: the muzzle swollen into a soft proboscis that hangs down over the mouth, the nostrils opening downward
fc = shape(d, "face"); mz = shape(d, "muzzle"); ns = shape(d, "nose"); ch = shape(d, "chin"); lp = shape(d, "lip")
fa, fb = fc["a"], fc["b"]
ax = [fb[0] - fa[0], fb[1] - fa[1]]; L = math.hypot(*ax); ax = [ax[0] / L, ax[1] / L]; nrm = [-ax[1], ax[0]]   # (along the face; up from it)
def F(t, u, z=0.0): return [round(fa[0] + ax[0] * t + nrm[0] * u, 4), round(fa[1] + ax[1] * t + nrm[1] * u, 4), z]
ang = math.degrees(math.atan2(ax[1], ax[0]))
add(d, {"id": "probRoot", "type": "ell", "bone": "head", "c": F(L * 0.62, 0.012), "r": [0.06, 0.04, 0.04], "rot": [0, 0, round(ang + 4, 2)],
        "k": 0.02, "color": "@nosec"})
add(d, {"id": "prob", "type": "ell", "bone": "head", "c": F(L * 0.97, 0.0), "r": [0.055, 0.056, 0.05], "rot": [0, 0, round(ang - 14, 2)],
        "k": 0.02, "color": "@nosec"})
add(d, {"id": "probTip", "type": "ell", "bone": "head", "c": F(L * 1.12, -0.05), "r": [0.036, 0.046, 0.044], "rot": [0, 0, round(ang - 45, 2)],
        "k": 0.016, "color": "@nosec"})
tipc = F(L * 1.12, -0.05)
add(d, {"id": "nostril", "type": "ell", "bone": "head", "c": [round(tipc[0] + 0.004, 4), round(tipc[1] - 0.04, 4), 0.016], "r": [0.012, 0.005, 0.008],
        "rot": [0, 0, round(ang - 20, 2)], "k": 0.003, "kc": 0.002, "color": "@nostril", "mirror": True})
for j, tt in enumerate((0.78, 0.88, 1.0)):
    add(d, {"id": f"noseFold{j}", "type": "ell", "op": "paint", "bone": "head", "c": F(L * tt, 0.04), "r": [0.006, 0.004, 0.07], "rot": [0, 0, round(ang + 75, 2)],
            "kc": 0.003, "color": "@fold"})
# the mouth tucked under the overhang: the old muzzle, nose and chin drawn back and down
for s_, dx_, dy_ in ((mz, -0.03, -0.02), (ns, -0.05, -0.03), (ch, -0.03, -0.012), (lp, -0.03, -0.02)):
    move(d, s_["id"], dx_, dy_)
grow(d, "muzzle", 0.9, 0.9, 1.15); grow(d, "nose", 0.6, 0.6, 0.6); over(d, "nose", color="@nosec")
grow(d, "face", 1.0)
fc["ra"] = round(fc["ra"] * 1.12, 4); fc["rb"] = round(fc["rb"] * 1.45, 4)
# ---- the HORNS (the ram's): amber, ringed on the lower two thirds, up and a little back, out, the tips in (a lyre)
hx, hy, hz = cr[0] + 0.05, cr[1] + 0.05, 0.03
C = [(0.0, 0.0, 0.0), (-0.008, 0.045, 0.008), (-0.016, 0.09, 0.022), (-0.022, 0.13, 0.036), (-0.024, 0.17, 0.044), (-0.018, 0.21, 0.042),
     (-0.006, 0.243, 0.032), (0.008, 0.264, 0.02)]
pts = []
m = 22
for i in range(m + 1):
    t = i / m * (len(C) - 1); j = min(len(C) - 2, int(t)); f = t - j
    x, y, z = [C[j][q] + (C[j + 1][q] - C[j][q]) * f for q in range(3)]
    g = i / m
    r = 0.019 * (1 - g) ** 0.75 + 0.0015
    if g < 0.66 and i % 2 == 1: r *= 1.14         # (the rings)
    pts.append([round(hx + x, 4), round(hy - 0.012 + y, 4), round(hz + z, 4), round(r if i < m else 0.0, 4)])
add(d, {"id": "horn", "type": "horn", "bone": "head", "when": "ram", "pts": pts, "color": "@hornc", "mirror": True, "fair": 0.01})
# ---- the coat: sandy-cinnamon above, white belly and inner legs, a paler face; a short tail
for i in ("chin", "lip"): over(d, i, color="@white")
grow(d, "tail", 0.8, 0.55, 1.0); move(d, "tail", 0.03, 0.02)
d["colors"].update({"body": "#c8a06a", "front": "#c8a06a", "neck": "#c09862", "head": "#c09a68", "muzzle": "#b89466", "ear": "#c49c68", "leg": "#c8a878",
                    "upleg": "#c8a070", "limb": "#c8a06a", "back": "#b88c56", "belly": "#efe8da", "white": "#efe8da", "throat": "#d0b088", "patch": "#efe8da",
                    "tail": "#c8a06a", "tailc": "#c8a06a", "hornc": "#d4a860", "nosec": "#c09a6a", "nostril": "#2a1e16", "fold": "#a07a4e",
                    "earTip": "#8a6a44", "foot": "#2a2420", "chin": "#efe8da", "earIn": "#ece2d2"})
d["coats"] = [{"name": "summer sand"}, {"name": "summer sand"},
              {"name": "winter (pale, thick)", "body": "#ddd0b8", "front": "#ddd0b8", "neck": "#d8cab0", "head": "#d4c4a6", "back": "#d2c2a4", "limb": "#ddd0b8",
               "upleg": "#d8c8ac", "nosec": "#d4c2a2", "muzzle": "#d0bea0", "tail": "#ddd0b8", "tailc": "#ddd0b8"},
              {"name": "cinnamon", "body": "#c08a54", "front": "#c08a54", "neck": "#b8824e", "back": "#a8744a", "limb": "#c08a54", "head": "#b88a58"}]
d["_coats"] = "COATS (by seed): summer sand (twice), the pale thick winter coat, cinnamon"
d["variants"] = {"ewe": {"scale": 0.85, "params": {"ram": False}}}
d["_variants"] = "VARIANTS: `ewe` -- .85, hornless"
# ---- the whole at .8: the frame's s and the numbers written here together
FS = 0.8
d["params"]["s"] = round(0.74 * FS, 4)
for k in ("neck", "head", "muzzle", "nose", "ears", "eyes"): d[k] = [round(v * FS, 5) for v in d[k]]
d["legs"] = {k: ([round(v * FS, 5) for v in val] if isinstance(val, list) else val) for k, val in d["legs"].items()}
for k in ("c", "R", "r1", "r2"):
    if k in d["tail"]: d["tail"][k] = [round(v * FS, 5) for v in d["tail"][k]] if isinstance(d["tail"][k], list) else round(d["tail"][k] * FS, 5)
scale_sculpt(d["sculpt"], FS)
# the countershading: sand above, the belly and lower flanks white, the legs sand again (bodymesh.js shadeOf; metres from the root joint)
d["sculpt"]["shade"] = {"on": "@body", "back": "@back", "belly": "@white", "low": "@limb", "mode": "mix", "tol": 0.05, "k": 0.025, "at": -0.07, "lowAt": -0.15}
d["_about"] = ("THE SAIGA (2026-12-19, code/tools/creaturegen/rework/mammalsA/saiga.py -- written whole by it): on the impala's deer frame and "
               "sculpt, the impala's marks and horns gone; a deep round barrel on SHORT thin legs (9 cm off them), a short thick neck, "
               "the head 20% bigger with big high-set eyes and short ears; the NOSE a soft bulbous proboscis (three ellipsoids along the "
               "face) hanging over the mouth, the nostrils opening down at its end, the mouth tucked under; the ram's amber waxy LYRE "
               "horns, ringed on the lower two thirds; sandy-cinnamon above, white belly and chest; the whole at .8 -- 0.72 m at the "
               "shoulder. Variant `ewe`: .85, hornless. Coats: summer sand, winter pale, cinnamon.")
save("mammals/saiga", d)
check("saiga")
