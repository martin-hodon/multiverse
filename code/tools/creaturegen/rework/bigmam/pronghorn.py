# THE PRONGHORN (2026-11-21, rework of the kin "pronghorn" -- Antilocapra americana, ~0.87 m at the shoulder, 1.4 m long):
# on the impala's deer frame and sculpt, made a pronghorn -- STOCKIER than the impala (a deep chest and barrel, the neck
# shorter and thicker with a short dark mane), a LARGER HEAD with big eyes set high, the impala's lyre horns gone and the
# buck's SHORT BLACK PRONGED HORNS in their place (straight up over the eyes, a flat forward PRONG halfway, the tips hooked
# back and in); the coat: TAN above, WHITE belly and lower flanks, a big round WHITE RUMP PATCH, TWO WHITE BANDS across the
# throat, white cheeks and chin, the buck's BLACK nose bridge and black cheek patch under the ear; a short white tail.
# Variant `doe`: no black on the face, short spike horns.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bigC_lib import *

d = load("mammals/impala")
fr = frame("deer")
d["name"] = "pronghorn"
d["shy"] = 16; d["graze"] = 1.0
d["params"] = {"s": 0.74, "bulk": 1.0, "buck": True}
P = {**fr["params"], **d["params"]}
for k in ("neck", "head", "muzzle", "nose", "ears", "eyes", "tail"):
    d[k] = ev(d[k], P)
d["legs"] = ev(d["legs"], P)
d["_about"] = ("THE PRONGHORN (2026-11-21, code/tools/creaturegen/rework/bigmam/pronghorn.py -- written whole by it): on the impala's deer "
               "frame, stockier, the neck shorter with a short dark mane, a larger head with big high-set eyes, the buck's short black "
               "pronged horns; tan above, white below and on the flanks, a big white rump patch, two white throat bands, white "
               "cheeks, the buck's black nose bridge and cheek patch; variant doe.")
# ---- the impala's marks and horns gone
drop(d, "horn0", "rumpB", "tuft", "tailStripe", "browW", "gland", "rumpPatch")
# ---- the trunk: deeper and rounder
for i, f in (("chest", (1.0, 1.15, 1.15)), ("barrel", (1.0, 1.15, 1.12)), ("belly", (1.0, 1.15, 1.08)), ("withers", (1.0, 1.1, 1.15)),
             ("girth", (1.0, 1.15, 1.12)), ("loin", (1.0, 1.08, 1.12)), ("rump", (1.0, 1.06, 1.1)), ("haunch", (1.0, 1.05, 1.1)), ("breast", (1.0, 1.1, 1.15))):
    grow(d, i, *f)
move(d, "belly", dy=-0.012); move(d, "girth", dy=-0.012)
# ---- the neck shorter and thicker: the head cluster drawn back and down onto it
DX, DY = -0.035, -0.07
HEADB = ("head", "earL", "earR")
for s in shapes(d):
    if s.get("bone") in HEADB: move(d, s["id"], DX, DY)
    elif s.get("bone") == "neck": move(d, s["id"], DX * .5, DY * .5)
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [e[k][0] + DX, e[k][1] + DY, e[k][2]]
for k, idx in (("head", [(0, 1)]), ("muzzle", [(0, 1), (3, 4)]), ("nose", [(0, 1)]), ("ears", [(0, 1), (3, 4)]), ("eyes", [(0, 1)])):
    for a, b in idx: d[k][a] = round(d[k][a] + DX, 4); d[k][b] = round(d[k][b] + DY, 4)
d["neck"][3] = round(d["neck"][3] + DX, 4); d["neck"][4] = round(d["neck"][4] + DY, 4)
d["neck"][6] = round(d["neck"][6] * 1.15, 4); d["neck"][7] = round(d["neck"][7] * 1.15, 4)
grow(d, "neck", 0.85, 1.25, 1.2); grow(d, "neckBase", 1.0, 1.08, 1.12); grow(d, "throat", 1.0, 1.15, 1.15)
# ---- the head: larger, about the cranium; the eyes big
piv = shape(d, "cranium")["c"]
HG = 1.14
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
ear["edge"] = [[round(r0[j] + (p[j] - r0[j]) * .8, 4) for j in range(3)] for p in ear["edge"]]
e["at"] = big(e["at"]); e["from"] = big(e["from"]); e["r"] = round(e["r"] * 1.3, 4)
e["at"][1] = round(e["at"][1] + 0.006, 4)
cr = shape(d, "cranium")["c"]
# ---- the horns: up over the eyes, a flat forward prong halfway, the tips hooked back and in; black
hx, hy, hz = cr[0] + 0.035, cr[1] + 0.05, 0.03
add(d, {"id": "horn", "type": "horn", "bone": "head", "when": "buck",
        "pts": [[hx, hy - 0.01, hz, 0.021], [hx - 0.002, hy + 0.0246, hz + 0.004, 0.02], [hx - 0.004, hy + 0.0533, hz + 0.005, 0.016], [hx - 0.008, hy + 0.082, hz + 0.003, 0.011],
                [hx - 0.02, hy + 0.1066, hz - 0.004, 0.007], [hx - 0.04, hy + 0.1164, hz - 0.014, 0.0]],
        "color": "@hornc", "mirror": True, "fair": 0.01})
add(d, {"id": "prong", "type": "horn", "bone": "head", "when": "buck",
        "pts": [[hx - 0.004, hy + 0.0451, hz + 0.005, 0.013], [hx + 0.018, hy + 0.0558, hz + 0.006, 0.009], [hx + 0.036, hy + 0.0672, hz + 0.006, 0.0]],
        "color": "@hornc", "mirror": True})
add(d, {"id": "spike", "type": "horn", "bone": "head", "when": "doe",
        "pts": [[hx, hy - 0.005, hz, 0.01], [hx - 0.002, hy + 0.02, hz + 0.002, 0.008], [hx - 0.006, hy + 0.04, hz, 0.0]], "color": "@hornc", "mirror": True})
# ---- the mane: a short dark crest of hair down the back of the neck
nk = shape(d, "neck")["c"]
for i in range(6):
    t = i / 5
    x = cr[0] - 0.06 - t * 0.22; y = cr[1] - 0.0 - t * 0.2
    add(d, {"id": f"mane{i}", "type": "ell", "bone": "neck", "c": [round(x, 4), round(y, 4), 0], "r": [0.03, 0.022, 0.009], "rot": [0, 0, -40], "k": 0.01, "color": "@mane", "hair": 0.8})
# ---- the coat: tan above; white belly and lower flanks, a big white rump patch, white throat bands, cheeks and chin; the buck's black face
# crisp edges (kc a few mm): the white of the lower flank and belly up to mid-flank, the chest between the forelegs, the round rump disc
add(d, {"id": "flankW", "type": "ell", "op": "paint", "c": [-0.05, 0.6, 0.0], "r": [0.37, 0.145, 0.3], "kc": 0.004, "color": "@white"})
add(d, {"id": "chestW", "type": "ell", "op": "paint", "c": [0.27, 0.6, 0.0], "r": [0.1, 0.07, 0.065], "kc": 0.004, "color": "@white"})
# the legs tan on the outside (painted back over the flank's white where they leave the body; the inner faces stay pale)
for sid, nm in (("arm", "armT"), ("thigh", "thighT")):
    q = shape(d, sid); c = q["c"]
    add(d, {"id": nm, "type": "ell", "op": "paint", "bone": q["bone"], "c": [c[0], round(c[1] - 0.04, 4), round(c[2] + 0.03, 4)],
            "r": [round(q["r"][0] * 1.25, 4), round(q["r"][1] * 1.2, 4), 0.06], "kc": 0.004, "color": "@limb", "mirror": True})
for sid, nm in (("forearm", "foreT"), ("gaskin", "gaskT")):
    q = shape(d, sid)
    add(d, {"id": nm, "type": "cone", "op": "paint", "bone": q["bone"], "a": q["a"], "b": q["b"], "ra": round(q["ra"] * 1.6, 4), "rb": round(q["rb"] * 1.6, 4),
            "kc": 0.004, "color": "@upleg", "mirror": True})
add(d, {"id": "rumpWh", "type": "ell", "op": "paint", "c": [-0.5, 0.75, 0.0], "r": [0.1, 0.115, 0.2], "kc": 0.004, "color": "@white"})
nc = shape(d, "neck")["c"]; ax = (math.cos(math.radians(44.7)), math.sin(math.radians(44.7))); nm = (ax[1], -ax[0])
for i, (tt, w) in enumerate([(0.13, 0.03), (-0.02, 0.035)]):
    add(d, {"id": f"band{i}", "type": "ell", "op": "paint", "c": [round(nc[0] + ax[0] * tt + nm[0] * 0.075, 4), round(nc[1] + ax[1] * tt + nm[1] * 0.075, 4), 0.0],
            "r": [w, 0.075, 0.1], "rot": [0, 0, 44.7], "kc": 0.003, "color": "@white"})
fc = shape(d, "face")
add(d, {"id": "bridge", "type": "cone", "op": "paint", "bone": "head", "a": [fc["a"][0] + 0.03, fc["a"][1] + 0.035, 0], "b": [fc["b"][0] + 0.01, fc["b"][1] + 0.025, 0],
        "ra": 0.026, "rb": 0.028, "kc": 0.006, "color": "@mask"}, after="nose")
add(d, {"id": "cheekW", "type": "ell", "op": "paint", "bone": "head", "c": [cr[0] + 0.05, cr[1] - 0.09, 0.045], "r": [0.055, 0.028, 0.035], "rot": [0, 0, -30], "kc": 0.01, "color": "@white", "mirror": True})
add(d, {"id": "cheekB", "type": "ell", "op": "paint", "bone": "head", "c": [cr[0] - 0.02, cr[1] - 0.035, 0.05], "r": [0.022, 0.022, 0.03], "kc": 0.006, "color": "@mask", "mirror": True})
for i in ("chin", "chinW", "lip"): shape(d, i)["color"] = "@white"
# ---- the tail: short and white
grow(d, "tail", 0.9, 0.6, 1.0); move(d, "tail", 0.03, 0.04)
# ---- colours
d["colors"].update({"body": "#c8884a", "front": "#c8884a", "neck": "#c0804a", "head": "#b47a46", "muzzle": "#a87044", "ear": "#c08850", "leg": "#bc7c44", "upleg": "#c4844a",
                    "limb": "#c8884a", "back": "#b8783e", "belly": "#c8884a", "white": "#f4efe6", "throat": "#c0804a", "throatW": "#f4efe6", "patch": "#f4efe6",
                    "tail": "#f4efe6", "tailc": "#f4efe6", "mask": "#1a1614", "mane": "#5a3a22", "hornc": "#1a1716", "earTip": "#2a2420", "foot": "#1a1614"})
d["coats"] = [{"name": "tan"}, {"name": "dark cinnamon", "body": "#b06e38", "front": "#b06e38", "neck": "#a8683a", "back": "#9c5e30", "limb": "#b06e38", "head": "#a06a3a"}, {"name": "tan"}]
d["_coats"] = "COATS (by seed): tan (twice), dark cinnamon -- each with the white rump, flanks, throat bands and cheeks"
d["variants"] = {"doe": {"scale": 0.92, "params": {"buck": False}, "colors": {"mask": "#b47a46"}}}
d["_variants"] = "VARIANTS: `doe` -- .92, short spike horns, no black on the face"
save("mammals/pronghorn", d)
if "--shot" in sys.argv:
    check("pronghorn")
    shot("creatures/mammals/pronghorn", "pronghorn", views=("side", "q"), close=[("face", (0.72, 1.05), 0.5, 40)])
