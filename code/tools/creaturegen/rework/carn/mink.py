# THE MINK (2026-11-21, rework/carn/mink.py; replaces the kin "otter at .5"). What makes it a mink: a sleek LONG-bodied
# semi-aquatic mustelid, 40 cm nose to rump and 11 cm at the shoulder, the back a gentle arch, short legs, a small flat
# pointed head with tiny round ears barely above the fur, small dark eyes; the coat ONE COLOUR -- a deep chocolate
# brown, GLOSSY (dense oily fur), the tail and legs nearly black, only a small WHITE CHIN patch (and sometimes a fleck on
# the throat); a 18 cm tail, bushy-ish and tapering. Base: the least weasel (its rig and sculpt: the long mustelid build)
# at 1.85 -- an otter at half size would be the wrong animal, too broad and flat-tailed -- the trunk a little fuller,
# the ears smaller, a longer tail, the weasel's pale belly gone.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/weasel")
scale_def(d, 1.85)
d["name"] = "mink"; d.pop("variants", None)
d["shy"] = 6
for i, (gx, gy, gz) in (("rump", (1.05, 1.12, 1.12)), ("loin", (1.05, 1.14, 1.14)), ("waist", (1.0, 1.1, 1.1)), ("chest", (1.0, 1.08, 1.08))):
    grow(d, i, gx, gy, gz)
move(d, "loin", 0, 0.004, 0)
for s in shapes(d):
    if region(s) in ("fore", "hind") and s.get("type") == "cone": s["ra"] *= 1.1; s["rb"] *= 1.1
grow(d, "thigh", 1.08, 1.08, 1.1); grow(d, "foot", 1.05, 1.0, 1.1)
# ---- the head: flat and pointed, tiny ears
grow(d, "cranium", 1.02, 0.95, 1.08); grow(d, "cheek", 1.0, 1.0, 1.1)
ear_fin(d, 0.8, 0.7, 0.8, color="@body", inner="@earIn", rimColor="@body")
head_scale(d, 1.04)
d["sculpt"]["eyes"]["r"] *= 0.85
n = shape(d, "nose"); n["r"] = [v * 1.05 for v in n["r"]]; n["wet"] = 0.3
w = shape(d, "whiskers"); w["len"] = [v * 0.7 for v in w["len"]]

# ---- the TAIL: 18 cm, bushy-ish, nearly black
drop(d, "tail")
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.75, ru["c"][1] + ru["r"][1] * 0.2]
tail_arc(d, root, 0.3, 1.45, 2.05, 0.011, 0.008, n=5, sway=16, speed=0.7)
tail_sweep(d, lambda t: 0.01 + 0.007 * math.sin(min(1, t * 2) * math.pi / 2) - (0.009 * ((t - 0.72) / 0.28) ** 2 if t > 0.72 else 0),
           m=12, k=0.007, kc=0.004, hair=0.15, color="@tail", fleece={"amp": 0.0012, "size": 0.006})

# ---- the coat: one deep glossy brown, no pale belly; the white chin
for s in shapes(d):
    if s.get("pat") == "weasel": s["pat"] = "agouti"; s["hair"] = 0.06
for i in ("arm", "forearm", "thigh", "shank", "paw", "foot"): over(d, i, color="@leg")
jw = shape(d, "jaw")
add(d, paint("chin", [jw["c"][0] + 0.004, jw["c"][1] - jw["r"][1] * 0.6, 0], [jw["r"][0] * 0.9, jw["r"][1] * 0.9, jw["r"][2] * 1.3], "@white", 0.002, bone="head"))
add(d, paint("lipW", [jw["c"][0] + 0.009, jw["c"][1] + 0.001, 0], [0.006, 0.0025, 0.009], "@white", 0.0015, bone="head"))
d["c"].update({"body": "#2e1c12", "muzzle": "#2e1c12", "ear": "#2e1c12", "leg": "#24160e", "tail": "#1e120c", "eye": "#060404",
               "nose": "#1e1410", "belly": "#2e1c12", "paw": "#24160e", "lid": "#100a08", "white": "#e8e2d6", "earIn": "#2a1a12",
               "whisker": "#2a201a"})
d["coats"] = [{"name": "wild (dark brown)"}, {"name": "wild (dark brown)"},
              {"name": "black", "body": "#1e1814", "leg": "#141010", "tail": "#100c0a", "muzzle": "#1e1814", "ear": "#1e1814", "belly": "#1e1814"},
              {"name": "mid-brown", "body": "#5a3a24", "leg": "#3a2618", "tail": "#2e1e14", "muzzle": "#5a3a24", "ear": "#5a3a24", "belly": "#5a3a24"}]
d["_coats"] = "COATS: the wild deep chocolate mostly; nearly black animals and paler mid-brown ones"
d["_about"] = ("THE MINK (2026-11-21, code/tools/creaturegen/rework/carn/mink.py): built from the least weasel (its rig and sculpt: the "
               "long low mustelid build) at 1.85 -- not the otter at half size, which is too broad and flat-tailed -- and reshaped: "
               "the trunk 10-14% fuller with a gentle arch, stouter legs, a flat pointed head with tiny ears barely above the fur; "
               "an 18 cm bushy-ish tapering tail (one sweep); one glossy deep chocolate brown all over (the weasel's white belly "
               "gone), near-black legs and tail, a small white chin and lower lip (paints). Written whole by its script.")
run("mammals/mink", "mink", d, head=0.055)
