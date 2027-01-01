# THE GOLDEN JACKAL (2026-11-21, rework/carn/jackal.py; replaces the kin "wolf at .62"). What makes it a jackal: a
# small, sturdy wild dog of the steppe, 75 cm nose to rump and 45 cm at the shoulder -- a wolf's build in miniature
# (legs about as long as the chest is deep, visible elbows and hocks), a shorter body; a pointed but not fine muzzle
# with a clear stop, medium ears with rounded tips; sandy gold, the back grizzled darker (black-tipped hairs over the
# saddle), the legs and the backs of the ears rufous, throat, lips and belly cream; a SHORT bushy tail (25 cm) hanging
# to the hocks, black at the tip. Base (round 2): the grey wolf (its rig and sculpt: the canid quality reference) at
# .6, the trunk shortened, the ruff gone, the muzzle a touch narrower, the ears larger, a new short tail. (Round 1 was
# a stretched fox on stilts.)
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/wolf")
scale_def(d, 0.6)
d["name"] = "jackal"; d.pop("variants", None)
d["shy"] = 6
shorten(d, 0.92)
grow(d, "belly", 0.95, 0.9, 0.95)
# ---- the head: the wolf's, no ruff, a narrower muzzle, bigger round-tipped ears; small canids carry bigger heads
drop(d, "ruffP0", "ruffP1")
grow(d, "ruffC", 0.6, 0.75, 0.6); move(d, "ruffC", 0.006, 0.004, -0.006)
grow(d, "zygo", 0.92, 0.9, 0.85)
head_scale(d, 1.06)
snout(d, 1.04, fz=0.88)
ear_fin(d, 1.3, 1.3, 1.3, color="@ear", inner="@earIn", rimColor="@ear")

# ---- the TAIL: short, bushy, hanging to the hocks, black-tipped
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.72, ru["c"][1] + ru["r"][1] * 0.5]
tail_arc(d, root, 0.22, 1.95, 2.95, 0.025, 0.03, n=4, sway=12, speed=0.8)
tail_sweep(d, lambda t: 0.022 + 0.02 * math.sin(min(1, t * 1.5) * math.pi / 2) - (0.022 * ((t - 0.72) / 0.28) ** 2 if t > 0.72 else 0),
           m=10, k=0.014, kc=0.008, hair=1, pat="agouti", color="@tail", bands=[[0.76, 1.0, "@tip"]])

d["c"] = {"body": "#b48a52", "muzzle": "#d8c8ac", "ear": "#a86a36", "leg": "#b47a44", "eye": "#b88a32", "saddle": "#6a5844",
          "belly": "#e8dcc4", "chestc": "#e2d4b8", "throat": "#ece2cc", "mask": "#e0cca8", "head": "#b88e58", "muzzleC": "#b47a44",
          "lip": "#efe6d4", "nose": "#141010", "earIn": "#e8dcc6", "foot": "#a87444", "tail": "#a88252", "lid": "#1a1210", "tip": "#1c1814"}
d["coats"] = [{"name": "golden"}, {"name": "golden"},
              {"name": "pale (desert)", "body": "#c8a878", "saddle": "#8a7660", "head": "#ccac7c", "mask": "#d2b48a", "leg": "#c49668", "tail": "#bc9c70"},
              {"name": "dark", "body": "#8e7656", "saddle": "#3e342a", "head": "#94785a", "mask": "#a08462", "leg": "#946840", "tail": "#7e6a50"}]
d["_about"] = ("THE GOLDEN JACKAL (2026-11-21, code/tools/creaturegen/rework/carn/jackal.py): built from the grey wolf (its rig and "
               "sculpt) at .6 and reshaped -- the trunk shortened to .92, the wolf's own leg proportions (45 cm at the shoulder); "
               "the cheek ruff gone, the muzzle a little narrower, the head 6% bigger, the ears 30% bigger with rounded tips; a "
               "short (25 cm) bushy tail hanging to the hocks with a black tip (one sweep); sandy gold with a grizzled dark saddle, "
               "rufous legs and ear backs, cream throat, lips and belly. Written whole by its script.")
run("mammals/jackal", "jackal", d, head=0.15)
