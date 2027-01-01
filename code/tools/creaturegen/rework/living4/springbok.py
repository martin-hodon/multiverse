# THE SPRINGBOK (Antidorcas marsupialis; 2026-12-21, rework/living4/springbok.py) -- and, as a variant, THOMSON'S
# GAZELLE (Eudorcas thomsonii). Built from the impala (deer frame and sculpt) the way living3/gerenuk.py and kudu.py are.
# What makes it a springbok, not an impala: smaller (0.75-0.85 m at the shoulder) and a little stockier; the coat in
# THREE sharp bands -- a light CINNAMON back and upper flank, a broad DARK RED-BROWN FLANK STRIPE from the elbow to the
# stifle, the belly, the legs' insides and the RUMP WHITE; a WHITE FACE with a dark red-brown STRIPE from the eye down to
# the mouth's corner and a brown blaze down the forehead and nose; the DORSAL FAN -- a fold of skin along the rear half
# of the back lined with long white hair, shut, a thin white line, opened in the pronk; SHORT stout LYRE horns in BOTH
# sexes (35-45 cm, ringed, the tips hooked in and back); a short white tail with a black tuft.
# Variant `gazelle` (the DORCAS gazelle, Gazella dorcas, of Egypt and the Near East): .72, a pale sandy back over a faint
# brown flank band, the face sandy with the pale eye stripe and the darker cheek stripe; the same lyre horns.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
L3 = os.path.join(HERE, "..", "living3")
sys.path.insert(0, HERE); sys.path.insert(0, L3); sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigC_lib import *        # noqa: F401,F403  (load, shapes, shape, grow, move, over, add, drop, save, scale_sculpt ...)
import l4lib   # noqa: E402
l4lib.OUT = "/home/martin/store/apps/multiverse/temp/shots/living5/"

PATH = "mammals/springbok"
F = 0.9
d = load("mammals/impala")
d["name"] = "springbok"
d["params"] = {"s": round(0.74 * F, 4), "bulk": 0.92, "horns": True}
scale_sculpt(d["sculpt"], F)
d["shy"] = 14; d["graze"] = 0.75
drop(d, "tuft", "tailStripe", "rumpB", "gland", "browW", "rumpPatch")
# a touch stockier than the impala: the barrel and chest deeper
grow(d, "barrel", 1.0, 1.06, 1.05); grow(d, "chest", 1.0, 1.05, 1.04); grow(d, "girth", 1.0, 1.06, 1.04)

# ---- the HORNS: the impala's lyre shortened about its base (x .58), stouter, the tips hooked further in
h = shape(d, "horn0"); P0 = h["pts"][0]; n = len(h["pts"])
pts = []
for i, p in enumerate(h["pts"]):
    t = i / (n - 1)
    q = [P0[j] + (p[j] - P0[j]) * 0.5 for j in range(3)]
    q[2] -= 0.022 * F * max(0.0, (t - 0.55) / 0.45) ** 1.5          # (the tips in toward each other)
    q[0] -= 0.012 * F * max(0.0, (t - 0.7) / 0.3)                     # (and back)
    pts.append([round(v, 4) for v in q] + [round(p[3] * 1.18, 4)] + p[4:])
h["pts"] = pts
h.pop("frame", None)

# ---- the FACE: white, a brown blaze down the forehead and the bridge of the nose, a dark stripe from the eye to the
# mouth's corner
e = d["sculpt"]["eyes"]; fc = shape(d, "face"); cr = shape(d, "cranium")
ex, ey, ez = e["at"]
for i in ("cranium", "face", "jaw"): over(d, i, color="@head")
over(d, "muzzle", color="@head")
def face_pt(t, ang):
    """a point on the face cone at t (0 its back, 1 its tip), ang degrees round from the top (90 the side)"""
    a, b = fc["a"], fc["b"]; r = fc["ra"] + (fc["rb"] - fc["ra"]) * t
    c = [a[j] + (b[j] - a[j]) * t for j in range(3)]
    th = math.radians(ang)
    return [c[0], c[1] + r * math.cos(th), r * math.sin(th)], r
for j in range(7):                       # the blaze: from between the horns down the bridge to the nose
    t = -0.25 + 1.2 * j / 6
    p, r = face_pt(max(0, t), 0)
    if t < 0: p = [cr["c"][0] + 0.04 * F + t * 0.06, cr["c"][1] + cr["r"][1] * 0.95, 0]
    add(d, {"id": f"blaze{j}", "type": "ell", "op": "paint", "bone": "head", "c": [round(v, 4) for v in p],
            "r": [0.026, 0.016, round(0.02 * F - 0.004 * j / 6, 4)], "kc": 0.004, "color": "@blaze"})
for j in range(11):                      # the cheek stripe: the eye's front corner down to the mouth
    t = j / 10
    tc = 0.12 + 0.74 * t
    p, r = face_pt(tc, 78 + 62 * t)
    y = (ey - 0.006) * (1 - t) + p[1] * t; z = ez * (1 - t) + p[2] * t
    add(d, {"id": f"cheek{j}", "type": "ell", "op": "paint", "bone": "head", "c": [round(p[0], 4), round(y, 4), round(z, 4)],
            "r": [0.016, 0.011, 0.02], "rot": [0, 0, -30], "kc": 0.003, "color": "@stripe", "mirror": True})
add(d, {"id": "eyeLine", "type": "ell", "op": "paint", "bone": "head", "c": [round(ex - 0.012, 4), round(ey + 0.002, 4), round(ez, 4)],
        "r": [0.016, 0.006, 0.014], "kc": 0.002, "color": "@stripe", "mirror": True})
add(d, {"id": "eyeRing", "type": "ell", "op": "paint", "bone": "head", "c": [round(ex, 4), round(ey + 0.008, 4), round(ez, 4)],
        "r": [0.014, 0.006, 0.014], "kc": 0.002, "color": "@ring", "mirror": True})

# ---- the FLANK STRIPE: a broad dark band along the lower flank, elbow to stifle (paint: a long flat slab on each side)
bl = shape(d, "belly")
SY = 0.675 * F / 0.9                     # (the band's middle height: the lower third of the flank)
for i, (x, L, rot) in enumerate(((0.2, 0.12, 2), (0.04, 0.14, -2), (-0.13, 0.13, -5), (-0.27, 0.08, -10))):
    add(d, {"id": f"flank{i}", "type": "ell", "op": "paint", "c": [round(x * F / 0.9, 4), round(SY + 0.004 * (i == 2) - 0.006 * (i == 3), 4), 0.0],
            "r": [round(L * F / 0.9, 4), round(0.03 * F / 0.9 * (0.8 if i == 3 else 1), 4), 0.4], "rot": [0, 0, rot], "kc": 0.005, "color": "@stripe"})
# the belly WHITE right up to the band
add(d, {"id": "bellyW", "type": "ell", "op": "paint", "c": [round(-0.03 * F / 0.9, 4), round(SY - 0.085, 4), 0.0],
        "r": [round(0.42 * F, 4), 0.058, 0.4], "rot": [0, 0, -4], "kc": 0.005, "color": "@white"})
rw = shape(d, "rumpW")
over(d, "rumpW", pts=[[p[0], p[1], p[2] * 0.7, p[3] * 2.0] for p in rw["pts"]], color="@white")
add(d, {"id": "rumpW2", "type": "ell", "op": "paint", "c": [round(-0.5 * F, 4), round(0.78 * F, 4), 0.0], "r": [0.06, round(0.09 * F, 4), 0.07],
        "kc": 0.01, "color": "@white"})
# ---- the DORSAL FAN shut: a thin white line along the back's rear half, a low crest of white hair in it
def top_y(x):
    best = 0
    for q in shapes(d):
        if q.get("type") != "ell" or q.get("bone") or q.get("op") or q.get("mirror"): continue
        dx = (x - q["c"][0]) / q["r"][0]
        if abs(dx) < 1: best = max(best, q["c"][1] + q["r"][1] * math.sqrt(1 - dx * dx))
    return best
xs = [0.02 - 0.07 * i for i in range(7)]
add(d, {"id": "fan", "type": "tube", "op": "paint", "pts": [[round(x * F, 4), round(top_y(x * F) - 0.002, 4), 0, round(0.008 + 0.006 * math.sin(math.pi * i / 6), 4)] for i, x in enumerate(xs)],
        "kc": 0.003, "color": "@white"})
# ---- the tail: short, white, the tip a black tuft
tl = shape(d, "tail"); over(d, "tail", color="@white")
add(d, {"id": "tailTip", "type": "ell", "bone": "tail", "c": [round(tl["c"][0] - 0.022, 4), round(tl["c"][1] - 0.06, 4), 0], "r": [0.016, 0.03, 0.016],
        "rot": [0, 0, -20], "k": 0.006, "color": "@black", "hair": 1})
d["colors"].update({"body": "#c08654", "front": "#c08654", "back": "#c08654", "neck": "#c08654", "head": "#f0eae0", "muzzle": "#f0eae0",
                    "limb": "#c89a6c", "upleg": "#c08654", "leg": "#c89c70", "throat": "#c48c5c", "blaze": "#a8703e", "stripe": "#5a2c1a",
                    "white": "#f4f0e8", "ring": "#f6f2ea", "ear": "#c8a07a", "earTip": "#3a2a20", "tailc": "#f4f0e8", "hornc": "#2a2420",
                    "chin": "#f4f0e8", "throatW": "#f2ede4", "black": "#141110"})
# the impala's three-band countershade would paint its fawn mid band over the stripe: the shade keeps the belly's white only
sh = d["sculpt"].get("shade", {})
sh.update({"back": "@body", "belly": "@body"})
for k in ("low", "lowAt"): sh.pop(k, None)    # (the impala's white legs: the springbok's are cinnamon)
d["coats"] = [{"name": "cinnamon"}, {"name": "cinnamon"}, {"name": "pale", "body": "#cc966a", "front": "#cc966a", "back": "#cc966a", "neck": "#cc966a", "stripe": "#6e3a22"},
              {"name": "dark (black springbok)", "body": "#3a2a22", "front": "#3a2a22", "back": "#3a2a22", "neck": "#3a2a22", "upleg": "#3a2a22",
               "stripe": "#1e1410", "blaze": "#2e2018", "head": "#c8bca8", "muzzle": "#c8bca8"}]
d["variants"] = {"gazelle": {"scale": 0.72, "colors": {"body": "#d2aa78", "front": "#d2aa78", "back": "#d2aa78", "neck": "#cca474", "upleg": "#cca474",
                                                       "limb": "#d6b282", "leg": "#d8b688", "stripe": "#9a6a42", "blaze": "#b88a58", "head": "#d8b890",
                                                       "muzzle": "#d8b890", "throat": "#d0a878"}}}
d["_variants"] = "VARIANTS: `gazelle` -- the Dorcas gazelle: .72, a pale sandy back over a faint brown flank band, the face sandy with the darker cheek stripe"
d["sculpt"]["_about"] = "the springbok, from the impala's sculpt at .9 (rework/living4/springbok.py)"
d["sculpt"]["mesh"]["focus"] = {"head": 4}
d["_about"] = ("THE SPRINGBOK, Antidorcas marsupialis (2026-12-21, code/tools/creaturegen/rework/living4/springbok.py): built from the impala "
               "(deer frame and sculpt) at .9 -- 0.8 m at the shoulder, a little stockier; three sharp bands: a light CINNAMON back and "
               "upper flank, a broad DARK RED-BROWN FLANK STRIPE elbow to stifle, the belly and the rump WHITE; a WHITE FACE with a dark "
               "stripe from the eye to the mouth's corner and a brown blaze down the forehead and nose; the DORSAL FAN shut, a thin white "
               "line along the back's rear half; SHORT stout LYRE HORNS, ringed, the tips hooked in and back (both sexes); a short white "
               "tail with a black tuft. Coats: cinnamon, pale, dark (the black springbok). Variant `gazelle`: the DORCAS GAZELLE, .72, pale "
               "sandy over a faint brown flank band. Region: none of the fauna regions for the springbok (southern Africa: the Karoo and "
               "Kalahari); the gazelle variant: nile, neareast (the Dorcas gazelle of Egypt, Sinai, Arabia and the Levant).")
save(PATH, d)
l4lib.finish("creatures/" + PATH, "creatures/mammals/", head=(e["at"][0] + 0.04, e["at"][1] + 0.02, 0.5))
