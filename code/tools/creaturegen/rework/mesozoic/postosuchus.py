# POSTOSUCHUS KIRKPATRICKI (2026-12-21, rework/mesozoic/postosuchus.py) -- a rauisuchian ("loricatan") of the Late
# Triassic of Texas and Arizona, a crocodile-line archosaur and the top predator of its day: ~4.5 m, walking on all
# fours (or rising on its longer hind legs) with its legs SEMI-ERECT under it, not sprawled; a big DEEP, NARROW SKULL with
# a large window before the eye and a row of curved blade teeth; a deep body; TWO ROWS OF SMALL BONY SCUTES down the
# middle of the back and tail. Built on the desmatosuchus (dozen/dlib.py load; the aetosaur's crocodile-line rig): its
# armour, spikes and spade-snouted head dropped, the body lifted on longer, straighter legs (knees and feet drawn in
# under it), the deep head drawn new with mlib.py cone_teeth, the paired scutes laid along mlib.py back_line.
# Writes assets/creatures/dinosaurs/postosuchus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 1.0
d = load("dinosaurs/desmatosuchus")
d["name"] = "postosuchus"
d.pop("variants", None)
drop(d, r"^(pl|pl\d+|kspike\d+|cspike\d+|tspike\d+|shoulderSpike|tooth\d+|skull|snout|snoutTip|spade|jaw|jawAngle|cheek|brow|mouth|naris|carapace)$")
P = {p["id"]: p for p in d["parts"]}
# ---- 1. LONGER, STRAIGHTER LEGS: the body lifted DL on longer upper legs, the knees and feet drawn in by DZ (the lower
# legs nearly upright under the body)
DL, DZ = 0.2, 0.13
LEGS = r"^(legFLu|legHLu|legFLl|legHLl|elbow|knee|palm|sole|heel|finger\d|toe\d|clawFinger\d|clawToe\d)$"
LOW = r"^(legFLl|legHLl|elbow|knee|palm|sole|heel|finger\d|toe\d|clawFinger\d|clawToe\d)$"
P["body"]["pos"][1] += DL
for k in ("legFLl", "legHLl", "legFRl", "legHRl"):
    sg = 1 if k[4] == "L" else -1
    P[k]["pos"] = [P[k]["pos"][0], P[k]["pos"][1] - DL, P[k]["pos"][2] - sg * DZ]
for q in shapes(d):
    if re.search(LOW, q["id"]):
        for kk in ("c", "a", "b"):
            if isinstance(q.get(kk), list): q[kk] = [q[kk][0], q[kk][1], q[kk][2] - DZ]
        if "pts" in q: q["pts"] = [[p[0], p[1], p[2] - DZ] + p[3:] for p in q["pts"]]
        if q["id"] in ("elbow", "knee") and "c" in q: q["c"][1] += 0.0
    elif not re.search(LEGS, q["id"]):
        for kk in ("c", "a", "b"):
            if isinstance(q.get(kk), list): q[kk] = [q[kk][0], q[kk][1] + DL, q[kk][2]]
        if "pts" in q: q["pts"] = [[p[0], p[1] + DL] + p[2:] for p in q["pts"]]
for i in ("legFLu", "legHLu"):                     # (the upper legs: from the lifted hip/shoulder down to the drawn-in knee)
    q = shape(d, i); a, b = q["pts"][0], q["pts"][-1]
    a2 = [a[0], a[1] + DL, a[2]]; b2 = [b[0], b[1], b[2] - DZ]
    n = len(q["pts"])
    q["pts"] = [[a2[k] + (b2[k] - a2[k]) * j / (n - 1) for k in range(3)] + [q["pts"][j][3] * 1.25] for j in range(n)]
for i in ("legFLl", "legHLl"):
    q = shape(d, i); q["pts"] = [p[:3] + [p[3] * 1.2] for p in q["pts"]]
for k in ("at", "from"): d["sculpt"]["eyes"][k][1] += DL
# ---- 2. a DEEPER BODY, a longer thicker neck
grow(d, "trunk", 1.05, 1.35, 0.95); grow(d, "chest", 1.1, 1.35, 1.0); grow(d, "belly", 1.0, 1.6, 0.95); move(d, "belly", 0, -0.06, 0)
grow(d, "hips", 1.05, 1.3, 1.0); grow(d, "neckRoot", 1.0, 1.2, 0.9)
nq = shape(d, "neck"); nq["pts"] = [[p[0], p[1] + 0.06 * (p[0] - 0.6) / 0.57, p[2], p[3] * 1.15] for p in nq["pts"]]
# ---- 3. the DEEP NARROW HEAD (on the head bone), y measured from the lifted level
Y = 0.66 + DL
hd = [{"id": "skull", "type": "ell", "c": [1.3, Y + 0.06, 0], "r": [0.19, 0.135, 0.09], "k": 0.04, "color": "@head"},
      {"id": "snout", "type": "box", "c": [1.53, Y + 0.02, 0], "r": [0.19, 0.1, 0.06], "rot": [0, 0, -9], "round": 0.04, "k": 0.04, "color": "@head"},
      {"id": "snoutTip", "type": "ell", "c": [1.7, Y - 0.02, 0], "r": [0.06, 0.08, 0.052], "k": 0.03, "color": "@head"},
      {"id": "jaw", "type": "box", "c": [1.44, Y - 0.1, 0], "r": [0.3, 0.045, 0.062], "rot": [0, 0, -3], "round": 0.03, "k": 0.03, "color": "@jaw"},
      {"id": "jawAngle", "type": "ell", "c": [1.19, Y - 0.06, 0], "r": [0.09, 0.08, 0.08], "k": 0.03, "color": "@jaw"},
      {"id": "brow", "type": "ell", "c": [1.3, Y + 0.17, 0.05], "r": [0.08, 0.025, 0.035], "k": 0.02, "color": "@head", "mirror": True},
      {"id": "mouth", "type": "box", "c": [1.45, Y - 0.052, 0.06], "r": [0.28, 0.006, 0.03], "rot": [0, 0, -4], "k": 0.004, "round": 0.004, "color": "@mouth", "op": "sub", "mirror": True},
      {"id": "naris", "type": "sphere", "c": [1.72, Y + 0.04, 0.03], "r": 0.012, "color": "@mouth", "op": "sub", "mirror": True},
      {"id": "antorbital", "type": "ell", "op": "paint", "c": [1.5, Y + 0.05, 0.06], "r": [0.075, 0.04, 0.05], "rot": [0, 0, -8], "k": 0.01, "kc": 0.015,
       "color": "@fenestra", "mirror": True}]
for q in hd: q["bone"] = "head"
d["sculpt"]["shape"] += hd
up = lambda t: [1.22 + 0.5 * t, Y - 0.045 - 0.02 * t, 0.058 - 0.012 * t]
lo = lambda t: [1.25 + 0.44 * t, Y - 0.06 - 0.01 * t, 0.052 - 0.01 * t]
d["sculpt"]["shape"] += cone_teeth("toothU", up, 9, 0.042, 0.0085, bone="head", down=True, lean=-0.25, big=(5, 6), color="@tooth")
d["sculpt"]["shape"] += cone_teeth("toothL", lo, 8, 0.034, 0.0075, bone="head", down=False, lean=-0.2, color="@tooth")
hit = probe_rays(d, [[[1.29, Y + 0.1, 0.4], [1.29, Y + 0.1, 0.0]]])[0]
d["sculpt"]["eyes"] = {"at": [1.29, Y + 0.1, round((hit[2] if hit else 0.075) - 0.006, 4)], "from": [1.29, Y + 0.1, 0], "r": 0.022, "color": "@eyeDark",
                       "iris": "@eye", "pupil": "round", "lid": "@head", "sink": 0.55, "bone": "head"}
# ---- 4. TWO ROWS OF SMALL SCUTES down the back and tail (a pair every 9 cm, on the probed back line)
def bone_at(x): return "head" if x > 0.62 else None if x > -0.62 else "caud1" if x > -1.15 else "caud2" if x > -1.7 else "caud3" if x > -2.25 else "caud4"
xs = [0.55 - 0.09 * i for i in range(30)]
for i, h in enumerate(back_line(d, xs, top=3.0, bottom=-1.0)):
    if not h: continue
    w = max(0.35, 1 - i / 34)
    q = {"id": f"scute{i}", "type": "ell", "c": [round(h[0], 4), round(h[1] + 0.008, 4), round(0.042 * w, 4)], "r": [round(0.052 * w, 4), round(0.022 * w, 4), round(0.038 * w, 4)],
         "rot": [0, 0, -6], "k": 0.012, "color": "@plate", "mirror": True}
    b = bone_at(h[0])
    if b: q["bone"] = b
    d["sculpt"]["shape"].append(q)
# ---- 5. colours, coats, flags
d["colors"].update({"back": "#7a4e34", "head": "#7e5438", "limb": "#6a4630", "jaw": "#b09070", "belly": "#c4ac88", "plate": "#4e3222", "tooth": "#ece2c8",
                    "mouth": "#3a2018", "fenestra": "#4a2c1e", "eye": "#b8862a", "eyeDark": "#120c08", "claw": "#2a221a"})
d["coats"] = [{"name": "rust-brown"}, {"name": "rust-brown"},
              {"name": "olive, dark-backed", "colors": {"back": "#4e5236", "head": "#565a3c", "limb": "#464a30", "jaw": "#a4a07a", "belly": "#bcb894", "plate": "#2c2e1e", "fenestra": "#2e301e"}},
              {"name": "grey, banded", "colors": {"back": "#5a5650", "head": "#605c56", "limb": "#4e4a44", "jaw": "#a8a49a", "belly": "#c4c0b4", "plate": "#2a2826", "fenestra": "#302c28"}}]
d["flags"]["legLen"] = round(d["flags"].get("legLen", 0.55) + DL, 3)
d["flags"].pop("dinosaur", None)
scale_def(d, S)
d["_about"] = ("POSTOSUCHUS KIRKPATRICKI (2026-12-21, code/tools/creaturegen/rework/mesozoic/postosuchus.py) -- EXTINCT: a rauisuchian (loricatan), a "
               "crocodile-line archosaur and top predator of the Late Triassic of Texas and Arizona (Dockum Group, Chinle Formation, Norian, "
               "~228-206 million years ago). ~4.5 m. Built on the desmatosuchus (the aetosaur's crocodile-line rig): its armour, spikes and "
               "spade-snouted head dropped; the body lifted on longer legs held SEMI-ERECT (knees and feet drawn in under it); a deeper body; "
               "a big DEEP NARROW SKULL with a dark window (antorbital fenestra) before the eye and curved blade teeth (mlib.py cone_teeth); "
               "TWO ROWS OF SMALL BONY SCUTES down the back and tail (on mlib.py back_line). Rust-brown; olive dark-backed and grey banded coats. "
               "Written whole by its script; nothing patches it after.")
save("dinosaurs/postosuchus", d)
index("creatures/dinosaurs/postosuchus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/postosuchus"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/postosuchus", "postosuchus", sys.argv[sys.argv.index("--shot") + 1], head=(1.45 * S, Y * S, 0.9))
