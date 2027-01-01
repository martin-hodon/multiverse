# THE BANDED MONGOOSE (Mungos mungo; 2026-12-21, rework/living3/banded_mongoose.py), reshaped from the meerkat
# (dozen/meerkat.py: its rig and sculpt; carn/clib.py). Not a meerkat: bigger (35 cm head-body, a 22 cm tail) and
# STOCKIER, the body a low thick tube, the legs shorter and dark, the feet black; a short POINTED face with small
# rounded ears close to the head and no dark eye patches; grizzled GREY-BROWN with 12 DARK TRANSVERSE BANDS across the
# back from the shoulders to the rump, running half down the flanks; the tail thick at the root, tapering, darker to the tip.
# Coats: grey-brown, rufous (the darker western/forest tone), pale.
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import *                     # noqa: F401,F403
import l3lib

d = load("mammals/meerkat")
d["name"] = "banded-mongoose"
d.pop("variants", None)
scale_def(d, 1.45)
# ---- STOCKIER: the trunk thicker and deeper, the legs a little shorter (the body lowered)
for s in shapes(d):
    if region(s) in ("body", "neck"):
        yc = 0.112
        map_shape(s, lambda p: [p[0], yc + (p[1] - yc) * 1.0, p[2] * 1.3], 1.0, [1.0, 1.45, 1.45])
        if s.get("rot") and s.get("type") == "ell": s["r"] = [s["r"][0], s["r"][1] * 1.45, s["r"][2] * 1.45]   # (map_shape: rotated ells get f only)
        if s.get("type") == "tube": s["pts"] = [p[:3] + [p[3] * 1.3] for p in s["pts"]]
lift(d, -0.012, -0.012)
for i in ("arm", "forearm", "thigh", "shank"):
    s = shape(d, i)
    if s.get("type") == "cone": s["ra"] *= 1.2; s["rb"] *= 1.2
    else: grow(d, i, 1.1, 1.1, 1.2)
# ---- the head: shorter, broader face, the cranium fuller; small rounded ears close to the head
snout(d, 1.0, fy=1.05, fz=1.1)
grow(d, "cranium", 1.05, 1.35, 1.3); grow(d, "cheek", 1.1, 1.2, 1.25); grow(d, "jaw", 1.0, 1.2, 1.2)
ear_fin(d, fx=1.1, fy=1.0, fz=1.1, dy=-0.001)
drop(d, "eyePatch")
over(d, "tail", tipAt=0.75, tip="#2a2018")
tl = shape(d, "tail"); tl["pts"] = [p[:3] + [p[3] * (1.25 - 0.45 * i / (len(tl["pts"]) - 1))] for i, p in enumerate(tl["pts"])]
# ---- the 12 DARK BANDS across the back, shoulder to rump, half down the flanks (paints; thin in x, wide round the back)
bands = [s for s in shapes(d) if s["id"].startswith("band")]
for s in bands: shapes(d).remove(s)
ru, ch = shape(d, "rump"), shape(d, "chest")
x0, x1 = ru["c"][0] - ru["r"][0] * 0.95, ch["c"][0] + ch["r"][0] * 0.1
ytop = max(s["c"][1] + s["r"][1] for s in (ru, shape(d, "loin"), shape(d, "waist"), ch))
for i in range(12):
    t = i / 11; x = x0 + (x1 - x0) * t
    bone = "body" if t < 0.4 else ("body2" if t < 0.75 else "body3")
    add(d, paint(f"band{i}", [x, ytop - 0.004, 0], [0.0075 * (0.85 + 0.3 * ((i * 7) % 3) / 2), 0.03, 0.06], "@band", 0.003, bone=bone))
over(d, "bellyP", r=[0.16, 0.02, 0.034])
for i in ("forearm", "shank"): over(d, i, color="@leg")
d["c"] = {"body": "#8a7e6a", "muzzle": "#7a6e5c", "ear": "#6a5e4c", "leg": "#4a4034", "tail": "#7a6e5c", "eye": "#0e0806",
          "nose": "#141010", "belly": "#a89c86", "paw": "#1e1a16", "lid": "#14100c", "whisker": "#2a2420", "whiskerW": "#2a2420",
          "patch": "#3a3026", "band": "#3c3428", "tailTip": "#2a2018"}
d["coats"] = [{"name": "grey-brown"}, {"name": "grey-brown"},
              {"name": "rufous", "body": "#8c6e52", "muzzle": "#7c6048", "tail": "#7c624a", "band": "#3e2c1e"},
              {"name": "pale", "body": "#a49a86", "muzzle": "#968a76", "tail": "#968c78", "band": "#5a5040"}]
d["_about"] = ("THE BANDED MONGOOSE (Mungos mungo; 2026-12-21, code/tools/creaturegen/rework/living3/banded_mongoose.py): reshaped "
               "from the meerkat (its rig and sculpt; carn/clib.py) at 1.45, the trunk thickened to a low stocky tube, the legs "
               "shorter and dark, the feet black; a short pointed face, small rounded ears close to the head, no eye patches; "
               "grizzled GREY-BROWN with 12 DARK TRANSVERSE BANDS across the back from shoulders to rump (paints); a tapering "
               "tail darker to the tip. 35 cm head-body, 22 cm tail. Lives in troops. Coats: grey-brown, rufous, pale.")
save("mammals/banded-mongoose", d)
l3lib.index("creatures/mammals/banded-mongoose", "creatures/mammals/")
l3lib.check("creatures/mammals/banded-mongoose")
if "--shot" in sys.argv:
    hd = d["head"]
    l3lib.face("creatures/mammals/banded-mongoose", "banded-mongoose", hd[0] + 0.01, hd[1], 0.18, views="side,q,top")
