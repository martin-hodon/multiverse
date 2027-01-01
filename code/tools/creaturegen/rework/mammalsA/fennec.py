# THE FENNEC (2026-12-19, rework/mammalsA; its own species -- the red fox's `fennec` variant stays the fox's). Vulpes
# zerda, the smallest fox: 36 cm nose to rump, 20 cm at the shoulder, ~1.2 kg. What makes it a fennec and not a little
# red fox: the ENORMOUS ears (12 cm, longer than the head, broad at the root, white-furred inside, pale-rimmed); a
# small, ROUND head with a SHORT fine muzzle and big dark eyes, a dark streak from each eye down to the muzzle; a soft
# CREAM coat (sand above, white below), pale furred legs and feet; a bushy tail (25 cm) hanging low, BLACK at the tip,
# with a dark spot over its gland near the root. Base: the red fox (its rig and sculpt) reshaped at its own size and
# scaled .56 at the end: the head 22% bigger, the muzzle cut to .8, the legs a little longer and the trunk shorter.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alib import *

d = load("mammals/fox")
fen = d["variants"]["fennec"]["sculpt"]["shape"]
d["name"] = "fennec"; d.pop("variants", None); d.pop("_quality", None)
d["shy"] = 14
# ---- the ears: the fox variant's broad fennec sheets (rim, curl) in place of the red fox's, then grown with the head
ear = shape(d, "ear"); fe = [s for s in fen if s["id"] == "ear"][0]
for k in ("root", "edge"): ear[k] = [[p[0], p[1], p[2]] for p in fe[k]]
for k in ("thick", "face", "cup", "rim", "rimColor", "rimBack", "curl", "curlAt", "innerRim", "fair"): ear[k] = fe[k]
ear.pop("corners", None); ear.pop("pat", None)
ear["color"] = "@ear"; ear["inner"] = "@earIn"
# ---- the frame: a little longer in the leg, shorter in the body
lift(d, 0.03, 0.03)
shorten(d, 0.9)
grow(d, "belly", 0.95, 0.9, 0.95)
# ---- the head: rounder and bigger, a short fine muzzle, big eyes
head_scale(d, 1.22)
snout(d, 0.8, fz=0.92)
grow(d, "cranium", 1.08, 1.1, 1.08)
drop(d, "ruffC")
ear_fin(d, 1.1, 1.12, 1.1)
e = d["sculpt"]["eyes"]; e["r"] *= 1.3; e["sink"] = 0.62
# the dark streak from the inner eye down to the muzzle side
ea = e["at"]
add(d, {"id": "streak", "type": "cone", "op": "paint", "bone": "head", "a": [ea[0] + 0.004, ea[1] - 0.006, ea[2] + 0.002],
        "b": [ea[0] + 0.034, ea[1] - 0.026, ea[2] - 0.006], "ra": 0.0045, "rb": 0.0032, "kc": 0.0014, "color": "@streak", "mirror": True})
w = shape(d, "whiskers"); w["len"] = [0.05, 0.08]; w["color"] = "#2a2420"

# ---- the TAIL: bushy, hanging low, black tip and the dark gland spot near the root
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.75, ru["c"][1] + ru["r"][1] * 0.45]
tail_arc(d, root, 0.3, 1.9, 3.0, 0.03, 0.04, n=5, sway=14, speed=0.7)
tail_sweep(d, lambda t: 0.022 + 0.022 * math.sin(min(1, t * 1.4) * math.pi / 2) - (0.026 * ((t - 0.75) / 0.25) ** 2 if t > 0.75 else 0),
           m=12, k=0.018, kc=0.01, hair=1, pat="agouti", color="@tail", bands=[[0.84, 1.0, "@tip"]])
T = d["tail"]; c, R, a0 = T["c"], T["R"], T["a0"]
ag = a0 + (T["a1"] - a0) * 0.22
add(d, {"id": "gland", "type": "ell", "op": "paint", "bone": "tail", "c": [round(c[0] + R * math.cos(ag), 4), round(c[1] + R * math.sin(ag) + 0.03, 4), 0],
        "r": [0.02, 0.016, 0.018], "kc": 0.005, "color": "@gland"})

# ---- colours: cream-sand above, white below; pale legs; the ears sand behind, white inside
d["c"] = {"body": "#e2c592", "saddle": "#d4ac74", "head": "#e6cca0", "mask": "#f0dec0", "muzzleC": "#ecd8b8", "muzzle": "#f2e6d0",
          "lip": "#f8f2e8", "belly": "#f8f4ec", "chestc": "#f6f0e4", "throat": "#f8f4ec", "ear": "#dcb680", "earIn": "#f0dcc8",
          "earRim": "#f8f2e8", "leg": "#e4c898", "foot": "#ecd8b4", "tail": "#d8b07a", "tip": "#1e1612", "gland": "#4a3020",
          "eye": "#2a1a10", "streak": "#8a5a32", "nose": "#141010", "lid": "#2a1a10"}
d["coats"] = [{"name": "cream"}, {"name": "cream"},
              {"name": "pale", "body": "#eedcb8", "saddle": "#e2c89c", "head": "#f0e0c0", "tail": "#e4c89c", "leg": "#efdcbc"},
              {"name": "fawn", "body": "#d6ae76", "saddle": "#c49660", "head": "#dab47e", "tail": "#c89a62", "leg": "#d8b480"}]
scale_def(d, 0.56)
d["sculpt"]["mesh"] = {"tris": [6400, 2000], "focus": {"head": 5, "earL": 3, "earR": 3}}
d["_about"] = ("THE FENNEC (2026-12-19, code/tools/creaturegen/rework/mammalsA/fennec.py): its own species (the red fox's `fennec` variant "
               "stays the fox's), built from the red fox (its rig and sculpt) reshaped -- the legs a little longer, the trunk .9, the "
               "head 22% bigger and rounder, the muzzle cut to .8, the eyes 30% bigger, the fox variant's broad rimmed fennec ears "
               "grown again with the head (~12 cm), a dark streak from eye to muzzle, a bushy hanging tail (one sweep) black at the tip "
               "with the dark gland spot; cream-sand above, white below, pale furred legs -- then the whole at .56: 36 cm nose to "
               "rump, 20 cm at the shoulder. Coats: cream (twice), pale, fawn. Written whole by its script.")
run("mammals/fennec", "fennec", d, head=0.08)
