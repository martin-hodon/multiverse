# THE BINTURONG (2026-12-19, rework/mammalsA): Arctictis binturong, the bearcat -- ~0.75 m nose to rump, the tail as long
# again (~0.7 m), 0.3 m at the shoulder, ~12 kg. What makes it a binturong: a LONG, low, heavy body on short plantigrade
# legs with broad dark paws; a SHAGGY coat of long coarse BLACK hair, frosted grey-buff on the head and face; a long
# face, a dog's muzzle with a big black nose and very long WHITE WHISKERS; small round ears with long black TUFTS edged
# WHITE; reddish-brown eyes; and the TAIL -- thick and muscular at the root, as thick as the rump, tapering a little,
# hairy, prehensile, its tip CURLED under. Base: the red panda (its rig, sculpt and fleece) reshaped at its own size and
# scaled 1.55 at the end: the trunk lengthened, the legs a little shorter, the muzzle longer, the face paints frosted grey,
# the ear tufts added, the tail one sweep down a long arc ending in a curl.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alib import *

d = load("mammals/redpanda")
d["name"] = "binturong"; d.pop("variants", None)
d["shy"] = 4; d["rest"] = 0.7
# ---- the frame: long and low
shorten(d, 1.2)
grow(d, "barrel", 1.12, 1.02, 1.04); grow(d, "saddle", 1.18, 1.0, 1.0)
lift(d, -0.012, -0.012)
# ---- the head: a longer, dog-like muzzle, a lower brow; small round ears with tufts
snout(d, 1.35, fy=0.95, fz=0.92)
grow(d, "forehead", 0.95, 0.85, 0.9); move(d, "forehead", 0, -0.005, 0)
grow(d, "cranium", 1.0, 0.94, 0.92)
ear_fin(d, 0.8, 0.82, 0.8, color="@black", inner="@earIn", rimColor="@white")
for s in shapes(d):
    if s.get("type") == "fin" and s["id"] == "ear":
        s["rim"] = s.get("rim", 0.003) * 1.6
        tip = max(s["edge"], key=lambda p: p[1]); rt = s["root"]; rm = [(rt[0][i] + rt[1][i]) / 2 for i in range(3)]
        up = [tip[i] - rm[i] for i in range(3)]
# the TUFTS: long black hair off each ear's tip, swept up and back
for j, (dz, l) in enumerate(((0.0, 1.0), (0.005, 0.85), (-0.005, 0.8), (0.009, 0.6), (-0.009, 0.6))):
    a = [tip[0] + 0.002, tip[1] - 0.006, tip[2] + dz]
    b = [a[0] - 0.014 * l, a[1] + 0.03 * l, a[2] + 0.004 + dz * 2.2]
    add(d, {"id": f"tuft{j}", "type": "horn", "bone": "earL", "pts": [a + [0.0042], [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.002, (a[2] + b[2]) / 2, 0.003], b + [0.0]],
            "color": "@black", "mirror": True})
e = d["sculpt"]["eyes"]; e["r"] *= 0.85
drop(d, "pTear")
over(d, "pMuzzle", color="@frost"); over(d, "pCheek", color="@frost"); over(d, "pBrow", color="@frost")
w = shape(d, "whiskers"); w["len"] = [x * 2.6 for x in (w["len"] if isinstance(w["len"], list) else [w["len"], w["len"]])]
w["color"] = "#ece8e0"; w["r"] = w.get("r", 0.0004) * 1.4; w["droop"] = 0.18

# ---- the TAIL: as thick as the rump at the root, long, hanging back and down, the tip curled under
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.6, ru["c"][1] + ru["r"][1] * 0.1]
tail_arc(d, root, 0.42, 1.4, 2.35, 0.05, 0.035, n=7, sway=8, speed=0.35)
d["sculpt"]["shape"] = [s for s in shapes(d) if region(s) != "tail"]
P = arc_pts(d, lambda t: 0.058 - 0.026 * t, m=16)
# the curl: past the arc's end, a small circle turning down and in under the tail
x1, y1 = P[-1][0], P[-1][1]; T = d["tail"]; tang = T["a1"] - math.pi / 2     # (the arc runs with decreasing... its tangent at a1)
dx, dy = -math.sin(T["a1"]), math.cos(T["a1"])
if (T["a1"] - T["a0"]) < 0: dx, dy = -dx, -dy
nx, ny = -dy, dx       # (the curl's centre on the inside)
rc = 0.03
for i in range(1, 6):
    a = i / 5 * math.pi * 1.1
    P.append([round(x1 + dx * rc * math.sin(a) + nx * rc * (1 - math.cos(a)), 4), round(y1 + dy * rc * math.sin(a) + ny * rc * (1 - math.cos(a)), 4), 0,
              round(0.032 - 0.016 * i / 5, 4)])
add(d, {"id": "tail", "type": "sweep", "bones": ["tail"], "pts": P, "k": 0.02, "kc": 0.008, "pat": "shag", "color": "@tail",
        "fleece": {"amp": 0.006, "size": 0.02}})

# ---- the shaggy coat: the fleece rougher; black all over, the head frosted
for s in shapes(d):
    if isinstance(s.get("fleece"), dict): s["fleece"] = {**s["fleece"], "amp": s["fleece"].get("amp", 0.003) * 1.25}
    if s.get("hair") is not None: s.pop("hair")
    if s.get("pat") == "agouti" and region(s) != "head": s["pat"] = "shag"
d["c"].update({"body": "#1e1b19", "back": "#181614", "head": "#34302c", "tail": "#1c1a18", "black": "#141210", "leg": "#141210", "paw": "#121010",
               "white": "#e8e4dc", "frost": "#8a857c", "earIn": "#3a3632", "ear": "#141210", "muzzle": "#4a4640", "eye": "#7a3a1c", "nose": "#0e0c0c"})
for k in ("ring", "tear", "earMid"): d["c"].pop(k, None)
d["coats"] = [{"name": "black"}, {"name": "black"},
              {"name": "grizzled", "colors": {"body": "#2e2a26", "back": "#262320", "head": "#6a645a", "tail": "#2a2622", "frost": "#a09a8e"}},
              {"name": "brownish", "colors": {"body": "#2a221c", "back": "#221c18", "head": "#5a4e42", "tail": "#28201a"}}]
scale_def(d, 1.55)
d["sculpt"]["mesh"] = {"tris": [7400, 2300], "focus": {"head": 4, "earL": 3, "earR": 3}}
d["_about"] = ("THE BINTURONG (2026-12-19, code/tools/creaturegen/rework/mammalsA/binturong.py): built from the red panda (its rig, sculpt and "
               "fleece) reshaped -- the trunk lengthened 1.2 and the legs shortened (long and low, plantigrade), the muzzle 35% longer, "
               "the brow lower, small round ears with a white rim and long black TUFTS (three `horn` hairs each), long white whiskers, "
               "the face's paints frosted grey; a SHAGGY black coat (the fleece rougher); the TAIL one sweep as thick as the rump at the "
               "root, down a long arc and CURLED under at the tip -- then the whole at 1.55: ~0.75 m nose to rump, the tail ~0.7 m. "
               "Coats: black (twice), grizzled, brownish. Written whole by its script.")
run("mammals/binturong", "binturong", d, head=0.14)
