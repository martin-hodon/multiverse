# THE THYLACINE (Thylacinus cynocephalus, the "Tasmanian tiger" or "Tasmanian wolf"; 2026-12-20, rework/icemam/thylacine.py,
# on mammalsB/clib.py -- imported, not copied): the largest modern carnivorous marsupial, EXTINCT -- the last known one died in
# Hobart Zoo on 7 September 1936 (gone from mainland Australia some 3,000 years before). Dog-like at a glance but not a dog:
# 1.0-1.3 m head and body, ~60 cm at the shoulder, 15-30 kg; a LONG low trunk on fairly short legs, the hindquarters
# sloping and the hocks long (it stood a little "down at the back"); a big, long DOG-LIKE HEAD with long jaws (a famous wide
# gape), short ROUNDED erect ears, large eyes ringed paler; a short coarse SANDY yellow-brown coat, the belly creamy; 13-21
# DARK BROWN STRIPES across the back from behind the shoulders to the root of the tail, longest and closest over the rump and
# running down onto the thighs; and the STIFF TAIL (50-65 cm) -- very thick at its root where it flows straight out of the
# rump with no step, tapering evenly like a kangaroo's, carried straight out and a little down, hardly ever wagged.
# Base: the grey wolf (its rig and sculpt), scaled .9, its legs shortened (more behind), its trunk lengthened 1.15, the head
# enlarged with a longer, straighter muzzle and the wolf's ruff dropped, small rounded ears, a new tail, sandy colours and
# the stripes (paint bands across the back). Coats: sandy, greyer, dark brown; young (pouch young leave at ~half size).
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa  (mammalsB's: load, scale_def, lift, shorten, head_scale, snout, tail_arc ...)
import ilib

d = load("mammals/wolf")
for k in ("coats", "_coats", "variants", "_quality"): d.pop(k, None)
scale_def(d, 0.92)
d["name"] = "thylacine"
d["shy"] = 14
# ---- the build: long and low, the back sloping a little down to the hips
shorten(d, 1.17)
lift(d, -0.05, -0.06)
region_map(d, ("body",), lambda p: [p[0], p[1], p[2] * 0.95], 1.0, [1, 1, 0.95])
grow(d, "chest", 1.0, 1.04, 1.0)
grow(d, "belly", 1.05, 0.9, 1.0)
grow(d, "rump", 1.08, 1.0, 1.04)
grow(d, "thigh", 0.95, 0.8, 0.95); move(d, "thigh", 0.01, 0.035, 0)   # (the wolf's thigh hung below the belly line once the legs were shortened)
drop(d, "ruffC", "ruffP0", "ruffP1", "saddle", "nape", "foreLine")

# ---- the head (round 2: canid, not rat): the wolf's own head kept about its size, the muzzle drawn out LONG and
#      STRAIGHT and made deeper (a deep upper and lower jaw), the cranium broad and flat-topped and tapering evenly into
#      the muzzle (a filler cone over the stop; the wolf's flared cheek ball taken down), short ROUNDED erect ears
head_scale(d, 1.0)
snout(d, 1.26, fy=1.3)
grow(d, "cranium", 1.0, 0.8, 1.06)
grow(d, "zygo", 0.7, 0.75, 0.8); move(d, "zygo", 0.012, 0.004, -0.008); over(d, "zygo", color="@head")
grow(d, "forehead", 1.15, 0.85, 1.05)
cr, br = shape(d, "cranium"), shape(d, "bridge")
add(d, {"id": "taper", "type": "cone", "bone": "head", "a": [round(cr["c"][0] + 0.01, 4), round(cr["c"][1] - 0.005, 4), 0],
        "b": [round(br["b"][0] - 0.03, 4), round(br["b"][1] - 0.02, 4), 0], "ra": round(cr["r"][2] * 0.85, 4), "rb": round(br["rb"] * 1.2, 4),
        "k": 0.02, "color": "@head", "pat": "agouti"}, after="bridge")
jw = shape(d, "jaw"); jw["ra"] *= 1.4; jw["rb"] *= 1.5
add(d, {"id": "jawDeep", "type": "ell", "bone": "head", "c": [round((jw["a"][0] + jw["b"][0]) / 2, 4), round((jw["a"][1] + jw["b"][1]) / 2 - 0.008, 4), 0],
        "r": [0.075, 0.022, 0.03], "rot": [0, 0, -6], "k": 0.012, "color": "@chin", "pat": "agouti"}, after="jaw")
e0 = shape(d, "ear"); rc0 = [(e0["root"][0][i] + e0["root"][1][i]) / 2 for i in range(3)]
drop(d, "ear")
add(d, ilib.ear_fin("ear", [rc0[0] - 0.004, rc0[1] + 0.012, rc0[2] + 0.006], ilib.nrm([-0.1, 1, 0.3]), ilib.nrm([0.25, 0.0, -1.0]),
                    0.047, 0.032, [0.95, 0.05, 0.3], "@ear", "@earIn", 0.003, cup=0.5, tipness=1.0, root_half=0.9))
over(d, "brow", color="@head")
over(d, "jaw", color="@chin")
# ---- round 3: a DOG'S MUZZLE drawn afresh (the wolf's snout shapes stretched read blunt and rodent-like): the upper
#      jaw a cone tapering from in front of the eyes to a NARROW snout, its top a straight line from the stop to the nose;
#      the black nose pad at the very front tip; a slimmer lower jaw, shallow at the chin; the long MOUTH LINE (a dark
#      band) running back from the tip to under the eye -- the famous gape; the stop a small step under the forehead
drop(d, "muzzle", "snoutU", "bridge", "taper", "jaw", "jawDeep", "lip", "nose")
ey = d["sculpt"]["eyes"]["at"]; ex, eyy = ey[0], ey[1]          # (the eye: ~0.756, 0.739)
TX = ex + 0.18                                                  # (the nose's front)
def cone_(i, a, b, ra, rb, col, k=0.012, **kw):
    q = {"id": i, "type": "cone", "bone": "head", "a": [round(v, 4) for v in a], "b": [round(v, 4) for v in b], "ra": ra, "rb": rb, "k": k, "color": col}
    q.update(kw); return q
add(d, cone_("taper", [ex - 0.075, eyy - 0.014, 0], [ex + 0.04, eyy - 0.026, 0], 0.058, 0.036, "@head", k=0.018, pat="agouti"), after="zygo")
add(d, cone_("snoutU", [ex + 0.02, eyy - 0.024, 0], [TX - 0.012, eyy - 0.045, 0], 0.036, 0.016, "@muzzleC", k=0.012, pat="agouti"), after="taper")
add(d, cone_("bridge", [ex + 0.015, eyy + 0.001, 0], [TX - 0.02, eyy - 0.033, 0], 0.012, 0.007, "@head", k=0.01, pat="agouti"), after="snoutU")
add(d, cone_("jaw", [ex - 0.04, eyy - 0.068, 0], [TX - 0.022, eyy - 0.07, 0], 0.03, 0.0095, "@chin", k=0.012), after="bridge")
add(d, {"id": "nose", "type": "ell", "bone": "head", "c": [round(TX - 0.004, 4), round(eyy - 0.042, 4), 0], "r": [0.011, 0.012, 0.0135],
        "k": 0.004, "kc": 0.0015, "color": "@nose", "wet": 0.55}, after="jaw")
# (the GAPE: a thin dark band round the snout at the lips' meeting, from the tip back to under the eye's back corner)
add(d, {"id": "gape", "type": "ell", "op": "paint", "bone": "head", "c": [round((ex - 0.01 + TX) / 2, 4), round(eyy - 0.06, 4), 0],
        "r": [round((TX - ex + 0.01) / 2, 4), 0.0045, 0.05], "rot": [0, 0, -3], "kc": 0.002, "color": "@gape"}, after="nose")
for q in shapes(d):
    if q.get("type") == "whiskers": q["at"] = [round(TX - 0.05, 4), round(eyy - 0.048, 4), 0.016]
# (the ears set higher on the crown, a little in toward the midline)
ef = shape(d, "ear")
for k in ("root", "edge"): ef[k] = [[p[0] + 0.004, p[1] + 0.014, p[2] - 0.01] + list(p[3:]) for p in ef[k]]
d["sculpt"]["eyes"]["r"] = round(d["sculpt"]["eyes"]["r"] * 0.85, 4)

# ---- the TAIL: thick at its root (as wide as the rump's end), tapering evenly to a fine tip, held straight out and a
#      little down, stiff (low sway)
ru = shape(d, "rump"); rc, rr = ru["c"], ru["r"]
root = [rc[0] - rr[0] * 0.72, rc[1] + rr[1] * 0.12]
tail_arc(d, root, 2.4, 1.72, 1.94, 0.075, 0.012, n=4, sway=5, speed=0.5)
tail_sweep(d, lambda t: 0.012 + (0.072 - 0.012) * (1 - t) ** 1.15, m=14, k=0.05, kc=0.012, pat="agouti", color="@tail")

# ---- the STRIPES: dark bands across the back, behind the shoulders to the tail root, closer and longer over the rump
#      (each a paint ellipsoid across the midline, thin along x, reaching down the flanks; leaning back toward the belly)
xs_front = shape(d, "chest")["c"][0] - 0.03
xs_back = root[0] + 0.03
N = 16
for i in range(N):
    t = i / (N - 1)
    x = xs_front + (xs_back - xs_front) * (t ** 0.85)
    L = 0.08 + 0.1 * t                   # (how far down the flank: longer behind)
    w = 0.009 + 0.006 * t
    yb = 0.56 + 0.0 * t
    add(d, paint(f"stripe{i}", [x, yb + 0.02, 0], [w, L + 0.06, 0.2], "@stripe", 0.006, rot=[0, 0, -8 - 10 * t]))
# (the last few run down onto the thighs)
for j, (x, y) in enumerate(((-0.33, 0.44), (-0.37, 0.42))):
    add(d, paint(f"thighStripe{j}", [x + 0.06 * 0, y, 0.09], [0.011, 0.05, 0.06], "@stripe", 0.006, bone="legHLu", rot=[0, 0, -20], mirror=True))
# the base of the tail darkened, the face's pale rings round the eyes, a paler cheek and lip
e = d["sculpt"]["eyes"]
add(d, paint("eyeRing", [e["at"][0], e["at"][1] + 0.004, e["at"][2]], [0.014, 0.011, 0.01], "@ring", 0.004, bone="head", mirror=True))

d["c"] = {"body": "#a8895e", "muzzle": "#9c8462", "ear": "#8e7452", "leg": "#9c7e56", "tail": "#8c7048", "eye": "#2a1c10",
          "saddle": "#8a6c46", "belly": "#d4c4a0", "chestc": "#c4ac84", "throat": "#cdb994", "mask": "#b4a080", "head": "#a08664",
          "muzzleC": "#9a8264", "lip": "#c4b494", "chin": "#b8a684", "nose": "#141010", "gape": "#1e1610", "earIn": "#c4a888", "foot": "#8a7050", "lid": "#1e1610",
          "tip": "#6a5238", "stripe": "#3a281a", "ring": "#cebc9a"}
d["sculpt"]["shade"] = {"back": 0.86, "belly": 1.16, "k": 0.12, "low": 1.1, "on": "@body"}
d["coats"] = [{"name": "sandy"}, {"name": "sandy"},
              {"name": "greyer", "body": "#9c8a6e", "head": "#968672", "saddle": "#86745a", "tail": "#86745a", "leg": "#948268"},
              {"name": "dark brown", "body": "#8a6c48", "head": "#86684a", "saddle": "#6e5236", "tail": "#6e5438", "stripe": "#2a1c12"},
              {"name": "young", "scale": 0.5, "body": "#9c8462", "stripe": "#4a3424"}]
d["_coats"] = "COATS: sandy yellow-brown; greyer; dark brown; young (half size, softer stripes)"
d["_about"] = ("a THYLACINE, the Tasmanian tiger (2026-12-20, code/tools/creaturegen/rework/icemam/thylacine.py, on mammalsB/clib.py): EXTINCT -- "
               "the last known one died in Hobart Zoo in September 1936 (gone from mainland Australia ~3,000 years before); the largest "
               "modern carnivorous marsupial. About 1.1 m head and body, 60 cm at the shoulder, a 55 cm tail. Built from the grey wolf "
               "(rig and sculpt) at .92 and reshaped: the trunk 1.17x longer and lower on shorter legs (more so behind, so it stands a "
               "little down at the hips), a bigger head with a longer straighter muzzle, the wolf's ruff gone, short rounded erect ears; "
               "a sandy yellow-brown short coat, creamy below, pale rings round the eyes; 16 dark brown STRIPES across the back from "
               "behind the shoulders to the tail root, longer and closer over the rump and onto the thighs; the STIFF TAIL, thick at "
               "the root where it flows out of the rump and tapering evenly, carried straight out and a little down (sway 5). "
               "Coats: sandy, greyer, dark brown, young. Region: none (Tasmania; extinct).")
save("mammals/thylacine", d)
ilib.reg("thylacine")
ilib.check("thylacine")
if "--shot" in sys.argv: ilib.render("thylacine", sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
