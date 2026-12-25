# THE INDIAN RHINOCEROS (Rhinoceros unicornis, the greater one-horned rhino; 2026-12-21, rework/living4/indian_rhino.py),
# reshaped from the white rhinoceros (its rig, sculpt, nails, ears; carn/clib.py region maps). What makes it the Indian
# and not the white: ONE HORN only, short (25-40 cm), thick and blunt, on the nose tip; NO nuchal hump; a shorter head
# carried a little higher, with a POINTED, PREHENSILE UPPER LIP (the white's is broad and square); and the ARMOUR: the
# skin in great plates parted by deep FOLDS -- one behind the shoulder down to the belly, one before the thigh, one
# across the rump above the tail, two heavy ones round the neck with a hanging BIB of skin under the throat, and the
# folds at the tops of the legs -- the plates over the shoulders, haunches and upper legs studded with rivet-like
# KNOBS (tubercles). Grey-brown, PINKISH in the folds. 1.75 m at the shoulder.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import load, save, shapes, shape, region, map_shape, snout, scale_def, grow, move, drop, over, add, paint   # noqa: E402
import l4lib   # noqa: E402

d = load("mammals/rhinoceros")
d["name"] = "indian-rhinoceros"
d.pop("extras", None)
scale_def(d, 0.95)
f = 0.95
# ---- NO HUMP: the white's nuchal hump flattened into the neck's line; the withers a little lower
grow(d, "hump", 0.8, 0.55, 0.85); move(d, "hump", -0.05 * f, -0.17 * f, 0)
grow(d, "withers", 1.0, 0.9, 1.0)
# ---- the head: a shorter face, the lip POINTED (a hooked prehensile upper lip over a small lower one)
e = d["sculpt"]["eyes"]
snout(d, 0.86, x0=e["from"][0])
lp = shape(d, "lip"); fc = shape(d, "face")
lp["r"] = [0.085 * f, 0.1 * f, 0.13 * f]; move(d, "lip", -0.015, 0.02, 0)
lc = lp["c"]
add(d, {"id": "lipTip", "type": "ell", "bone": "head", "c": [lc[0] + 0.075, lc[1] - 0.035, 0], "r": [0.05, 0.08, 0.045],
        "rot": [0, 0, -22], "k": 0.035, "color": "@lip"})   # (the hooked tip hanging over the lower lip)
add(d, {"id": "lipLow", "type": "ell", "bone": "head", "c": [lc[0] - 0.02, lc[1] - 0.07 * f, 0], "r": [0.08 * f, 0.04 * f, 0.09 * f], "k": 0.03, "color": "@lip"})
over(d, "mouth", c=[lc[0] + 0.01, lc[1] - 0.045 * f, 0], r=[0.08 * f, 0.008, 0.1 * f])
# ---- ONE HORN: short, thick and blunt, curving back a little, on the nose's top above the nostrils
drop(d, "^horn2$")
ns = shape(d, "nostril")["c"]
bx, by = ns[0] - 0.15, ns[1] + 0.1      # (on the snout's top: the face cone's surface just behind the nostrils)
H = [[bx, by - 0.1, 0, 0.13], [bx + 0.01, by, 0, 0.13], [bx + 0.02, by + 0.11, 0, 0.112], [bx + 0.01, by + 0.21, 0, 0.088],
     [bx - 0.01, by + 0.31, 0, 0.062], [bx - 0.04, by + 0.4, 0, 0.034], [bx - 0.075, by + 0.46, 0, 0.0]]
over(d, "horn", pts=[[round(v, 4) for v in p] for p in H], sides=12, fair=0.06)
over(d, "face", rb=shape(d, "face")["rb"] * 0.88)   # (the muzzle narrower than the white's broad grazing one)
for s in shapes(d):
    if s.get("type") == "horn" and s["id"] != "horn": s["sides"] = 7
# ---- the ARMOUR FOLDS: each a plate EDGE (a thin disc a little proud of the trunk, the plate in front overlapping the
# one behind) and a GROOVE (op sub) just behind it, coloured pinkish; the white's soft folds replaced
drop(d, "^shoulderFold$", "^flankFold$", "^neckFold$", "^neckFold2$")
def fold(id, c, r, rot, groove=-1, gk=0.02):
    c = [v * f for v in c]; r = [v * f for v in r]
    add(d, {"id": id, "type": "ell", "c": c, "r": r, "rot": [0, 0, rot], "k": 0.035, "color": "@skin"})
    g = [c[0] + groove * (r[0] + 0.03), c[1], c[2]]
    add(d, {"id": id + "G", "type": "ell", "op": "sub", "c": g, "r": [0.028, r[1] * 0.97, r[2] * 0.97], "rot": [0, 0, rot], "k": gk, "color": "@fold"})
# behind the shoulder: down from over the back to the belly, leaning back at the top
fold("shoulderPlate", [0.28, 1.08, 0], [0.06, 0.66, 0.7], 12)
# before the thigh: the hip plate's front edge, leaning forward at the top
fold("hipPlate", [-0.55, 1.08, 0], [0.06, 0.62, 0.69], -14, groove=+1)
# round the neck: two heavy folds, the first hanging as a BIB under the throat
fold("neckPlate", [1.12, 1.28, 0], [0.06, 0.46, 0.44], -18)
fold("neckPlate2", [1.36, 1.18, 0], [0.05, 0.38, 0.38], -22)
add(d, {"id": "bib", "type": "ell", "c": [1.2 * f, 0.86 * f, 0], "r": [0.24 * f, 0.13 * f, 0.22 * f], "rot": [0, 0, -15], "k": 0.08, "color": "@skin"})
# across the rump: the tail plate's lower edge, a horizontal fold from the tail's root round to the thigh's back
add(d, {"id": "rumpPlate", "type": "ell", "c": [-1.12 * f, 1.32 * f, 0], "r": [0.36 * f, 0.05 * f, 0.5 * f], "rot": [0, 0, 28], "k": 0.03, "color": "@skin"})
add(d, {"id": "rumpPlateG", "type": "ell", "op": "sub", "c": [-1.12 * f, 1.25 * f, 0], "r": [0.36 * f, 0.025, 0.49 * f], "rot": [0, 0, 28], "k": 0.02, "color": "@fold"})
# the legs' tops: a fold (a groove: a raised ring stood off the leg as a tube) round each upper leg where the plate ends (the fore over the elbow, the hind over the stifle)
for id, bone, c, r, rot in (("armFold", "legFLu", [0.78, 0.66, 0.38], [0.24, 0.05, 0.25], 12), ("thighFold", "legHLu", [-0.98, 0.7, 0.36], [0.27, 0.05, 0.27], -10)):
    add(d, {"id": id + "G", "type": "ell", "op": "sub", "bone": bone, "c": [c[0] * f, c[1] * f - 0.055, c[2] * f], "r": [r[0] * f * 0.98, 0.022, r[2] * f * 0.98],
            "rot": [0, 0, rot], "k": 0.015, "color": "@fold", "mirror": True})
over(d, "elbowFold", color="@fold")
# ---- the KNOBS: the plates over the shoulders, haunches, flanks and upper legs studded (osteoderm domes, coatpat 25)
for i in ("scapula", "thigh", "rump", "arm", "gaskin", "shoulderPlate", "hipPlate"):
    over(d, i, pat="osteoderms")
d["sculpt"]["patScale"] = 2.0   # (the knobs 2.5-4 cm, not a carnotaur's 5-8)
d["c"].update({"body": "#6f6862", "skin": "#706a64", "back": "#67615b", "front": "#7d766f", "leg": "#625c56", "dust": "#6a6258",
               "belly": "#7a6e68", "fold": "#8e7570", "lip": "#6a625c", "horn": "#3e3832", "hornTip": "#2c2824", "muzzle": "#6c6660"})
d["coats"] = [{"name": "grey"}, {"name": "grey"}, {"name": "mud-caked", "skin": "#7a6c5c", "back": "#82735f", "leg": "#6e5f4e", "dust": "#7c6a54", "body": "#786a5a"}]
d["_about"] = ("THE INDIAN RHINOCEROS, Rhinoceros unicornis (greater one-horned rhino; 2026-12-21, tools/creaturegen/rework/living4/"
               "indian_rhino.py): reshaped from the white rhinoceros (its rig, sculpt, nails, ears) at .95 -- ONE short thick blunt HORN "
               "on the nose, no second one, NO nuchal hump; a shorter face with a POINTED prehensile UPPER LIP; the ARMOUR: deep folds "
               "(a raised plate edge and a groove, pinkish in the crease) behind the shoulder, before the thigh, across the rump, two "
               "round the neck over a hanging throat BIB, and round the tops of the legs; the plates studded with rivet-like knobs. "
               "1.75 m at the shoulder. Coats: grey, mud-caked. Region: india (the Terai and Assam grasslands, Nepal to Assam).")
save("mammals/indian-rhinoceros", d)
hd = d["head"]
l4lib.finish("creatures/mammals/indian-rhinoceros", "creatures/mammals/", head=(hd[0] + 0.3, hd[1] - 0.05, 1.6))
