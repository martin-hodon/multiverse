# THE COYOTE (2026-11-21, rework/carn/coyote.py; replaces the kin "wolf at .78"). What makes it a coyote and not a small
# wolf: a lighter, slimmer build (60 cm at the shoulder, 90 cm nose to rump), a NARROW pointed muzzle and a flatter
# brow, BIG ears for its head, no heavy cheek ruff; grizzled grey-buff, the saddle darker with black-tipped hairs, the
# muzzle, ear backs and legs RUSTY tan, throat and belly whitish; a full BUSHY tail (35 cm) carried low, hanging below
# the line of the back, BLACK at the tip. Base: the grey wolf (its rig and sculpt) at .8, the trunk shortened, the ruff
# gone, the muzzle stretched and narrowed, the ears enlarged, a new hanging tail.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/wolf")
scale_def(d, 0.8)
d["name"] = "coyote"; d.pop("variants", None)
# (round 2: no extra leg length -- the wolf's own proportions, legs about as long as the chest is deep; only a little slimmer)
shorten(d, 0.95)
region_map(d, ("body", "neck"), lambda p: [p[0], p[1], p[2] * 0.94], 1.0, [1, 1, 0.94])
grow(d, "belly", 0.95, 0.9, 0.95)
for s in shapes(d):
    if region(s) in ("fore", "hind"):
        if s.get("type") == "cone": s["ra"] *= 0.96; s["rb"] *= 0.96

# ---- the head: the wolf's, no ruff, the muzzle a little longer and narrower (straight, not drooping), big ears
drop(d, "ruffP0", "ruffP1")
grow(d, "ruffC", 0.6, 0.75, 0.6); move(d, "ruffC", 0.008, 0.006, -0.008)
grow(d, "zygo", 0.92, 0.9, 0.85)
snout(d, 1.08, fz=0.88)
ear_fin(d, 1.3, 1.25, 1.25, color="@ear", inner="@earIn", rimColor="@earRim")
e = d["sculpt"]["eyes"]; e["r"] *= 0.92

# ---- the TAIL: bushy, carried low, black-tipped
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.72, ru["c"][1] + ru["r"][1] * 0.5]
tail_arc(d, root, 0.36, 1.85, 2.85, 0.04, 0.05, n=5, sway=12, speed=0.8)
tail_sweep(d, lambda t: 0.032 + 0.03 * math.sin(min(1, t * 1.5) * math.pi / 2) - (0.03 * ((t - 0.72) / 0.28) ** 2 if t > 0.72 else 0),
           m=12, k=0.02, kc=0.01, hair=1, pat="agouti", color="@tail", bands=[[0.8, 1.0, "@tip"]])

d["c"] = {"body": "#968670", "muzzle": "#d4c6b0", "ear": "#a8743e", "leg": "#a8865c", "tail": "#8c7c66", "eye": "#c8a040",
          "saddle": "#4e4438", "belly": "#e4dccc", "chestc": "#dcd2c0", "throat": "#e8e0d2", "mask": "#c8b89c", "head": "#9a8a70",
          "muzzleC": "#b08656", "lip": "#ece6da", "nose": "#151210", "earIn": "#d8ccb6", "foot": "#a08462", "lid": "#1e1a16",
          "tip": "#1a1714", "earRim": "#3a3026"}
d["coats"] = [{"name": "grey-buff"}, {"name": "grey-buff"},
              {"name": "tawny (desert)", "body": "#b09a74", "head": "#b49c76", "saddle": "#6e604c", "tail": "#a89070", "mask": "#d4c4a4"},
              {"name": "dark (mountain)", "body": "#7a6c5c", "head": "#7e705e", "saddle": "#34302a", "tail": "#6e6252", "leg": "#9a6e44"}]
d["_coats"] = "COATS: grey-buff mostly; the paler tawny of the deserts and the darker, greyer coyotes of the northern mountains"
d["_about"] = ("THE COYOTE (2026-11-21, code/tools/creaturegen/rework/carn/coyote.py): built from the grey wolf (its rig and sculpt) at .8 "
               "and reshaped -- the trunk shortened to .95 and slimmed a little, the legs the wolf's own; the wolf's cheek ruff "
               "gone, the muzzle 8% longer and narrower, the ears 25-30% bigger, the eyes a little smaller; a bushy 35 cm tail (one sweep) "
               "carried low and hanging, black at the tip; grizzled grey-buff with a darker saddle, rusty muzzle, ear backs and "
               "legs, whitish throat and belly. Written whole by its script.")
run("mammals/coyote", "coyote", d, head=0.17)
