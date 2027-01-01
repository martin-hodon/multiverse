# THE MUTT (2026-11-21, rework/carn/mutt.py; replaces the kin "dog recoloured"). What makes it a mongrel: a medium
# everyday dog of no breed, 45 cm at the shoulder, a body a little long for its legs, a moderate muzzle with a soft
# stop, FLOPPY ears folded down beside the cheeks, a medium tail carried in a loose curve; a WHITE dog with irregular
# PATCHES -- a brown head with a white blaze and muzzle, a black patch over one flank and the back, a brown one on the
# other hip, white legs and chest -- placed unevenly (no two sides alike). Base: the farm dog (its rig and sculpt) at
# .86, the trunk a touch longer, the domed forehead flattened, the muzzle lengthened, the drop ears longer and lower,
# a new tail; the colour all from one-sided paints.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/dog")
scale_def(d, 0.86)
d["name"] = "mutt"; d.pop("_quality", None)
shorten(d, 1.06)
lift(d, -0.012, -0.012)
# ---- the head: a flatter skull, a softer stop, a slightly longer muzzle
grow(d, "forehead", 0.95, 0.7, 0.9); move(d, "forehead", -0.004, -0.012, 0)
grow(d, "cranium", 1.04, 0.92, 0.96)
snout(d, 1.08)
# the drop ears: longer, hanging lower beside the cheeks
ear_fin(d, 1.05, 1.25, 1.05, color="@ear", inner="@earIn")

# ---- the tail: medium, a loose upward curve
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.75, ru["c"][1] + ru["r"][1] * 0.55]
tail_arc(d, root, 0.22, -0.5, -1.9, 0.03, 0.02, n=5, sway=28, speed=1.4)
tail_sweep(d, lambda t: 0.026 - 0.013 * t, m=12, k=0.014, kc=0.006, hair=1, color="@tail", bands=[[0.0, 0.55, "@patchB"]])

# ---- the coat: white ground, patches painted (one-sided: a mongrel's are never symmetric)
for s in shapes(d): s.pop("pat", None)
drop(d, "saddle")
over(d, "nape", color="@body")
import random
rnd_ = random.Random(11)
def blob(name, p, r, c, n=3, kc=0.012, **kw):
    """an irregular patch: n overlapping paints, each a little off the centre and of its own size"""
    for i in range(n):
        q = [p[0] + rnd_.uniform(-0.7, 0.7) * r[0] * (0 if i == 0 else 0.7), p[1] + rnd_.uniform(-0.5, 0.5) * r[1] * (0 if i == 0 else 0.8), p[2]]
        f = 1.0 if i == 0 else rnd_.uniform(0.5, 0.75)
        add(d, paint(f"{name}{i}", q, [r[0] * f, r[1] * f * rnd_.uniform(0.8, 1.2), r[2]], c, kc, rot=[0, 0, rnd_.uniform(-30, 30)], **kw))
ch, lo, rp = shape(d, "chest")["c"], shape(d, "loin")["c"], shape(d, "rump")["c"]
top = lo[1] + shape(d, "loin")["r"][1]
blob("patchA", [lo[0] + 0.02, top - 0.02, 0.07], [0.13, 0.085, 0.09], "@patchA", 4)      # black over the left flank and back
blob("patchB", [rp[0] - 0.01, rp[1] + 0.03, -0.08], [0.08, 0.07, 0.07], "@patchB", 3)     # brown on the right hip
blob("patchC", [ch[0] + 0.06, ch[1] + 0.07, -0.02], [0.05, 0.04, 0.12], "@patchA", 2, 0.01)  # a black spot on the withers
# the head: brown with a white blaze up the face and a white muzzle
cr = shape(d, "cranium")["c"]; mz = shape(d, "muzzle")
for s in shapes(d):
    if region(s) == "head" and s.get("type") != "fin" and s.get("color") in ("@head", "@mask"): s["color"] = "@headC"
add(d, paint("blaze", [cr[0] + 0.05, cr[1] + 0.035, 0], [0.07, 0.03, 0.012], "@body", 0.006, bone="head", rot=[0, 0, -22]))
d["c"] = {"body": "#ece6da", "muzzle": "#ece6da", "ear": "#6a4628", "leg": "#ece6da", "eye": "#4a2f1a", "saddle": "#ece6da",
          "belly": "#f0ebe2", "chestc": "#f2eee6", "throat": "#f0ebe2", "mask": "#ece6da", "head": "#ece6da", "headC": "#7a5230",
          "muzzleC": "#ece6da", "lip": "#e4dccf", "nose": "#221a17", "earIn": "#5a3a22", "black": "#14100e", "foot": "#ece6da",
          "tail": "#ece6da", "lid": "#2a1e16", "patchA": "#221c18", "patchB": "#7a5230"}
d["coats"] = [{"name": "white, black and brown"},
              {"name": "brown and white", "patchA": "#6a4426", "patchB": "#8a5c34", "headC": "#8a5c34", "ear": "#6a4426", "earIn": "#5a3a22"},
              {"name": "black and white", "patchA": "#1c1816", "patchB": "#1c1816", "headC": "#1e1a18", "ear": "#1a1614", "earIn": "#2a2420"},
              {"name": "tan", "body": "#c49a64", "muzzle": "#e0cca8", "leg": "#c49a64", "foot": "#d8c09a", "tail": "#c49a64", "belly": "#dcc8a4",
               "chestc": "#e8dcc4", "throat": "#e0d0b2", "patchA": "#a8784a", "patchB": "#b4885a", "headC": "#b88a56", "ear": "#7a5232"}]
d["_coats"] = "COATS: white with black and brown patches; brown-and-white; black-and-white; a plain tan with darker smudges"
d["_about"] = ("THE MUTT (2026-11-21, code/tools/creaturegen/rework/carn/mutt.py): built from the farm dog (its rig and sculpt) at .86 and "
               "reshaped -- the trunk 6% longer and a little lower on the leg, the domed forehead flattened, the muzzle 8% longer, the "
               "drop ears 25% longer, a medium tail in a loose upward curve (one sweep); a white ground with one-sided patches "
               "(paints): black over the left flank and back, brown on the right hip, a black spot at the withers, a brown head "
               "with a white blaze and muzzle, brown drop ears. Written whole by its script.")
run("mammals/mutt", "mutt", d, head=0.16)
