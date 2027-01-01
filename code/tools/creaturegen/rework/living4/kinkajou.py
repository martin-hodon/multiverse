# THE KINKAJOU (Potos flavus, the "honey bear"; 2026-12-21, rework/living4/kinkajou.py), reshaped from the raccoon (its
# rig, sculpt, fleece, hand-like paws, whiskers; carn/clib.py helpers). What makes it a kinkajou and not a raccoon: a
# ROUND head with a SHORT blunt muzzle, BIG dark eyes, SMALL ROUND ears set low and wide on the sides of the head; a long
# lithe body on short legs, the back level (no raccoon hunch); the LONG PREHENSILE TAIL, as long as the body, thick at the
# root and tapering, furred short and evenly (no rings), hanging and curling at the tip; short dense woolly fur, GOLDEN
# brown, the back a little darker, the belly paler, a dark line down the spine in some; no mask, no white. 0.5 m head and
# body, the tail 0.45 m more.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import (load, save, shapes, shape, scale_def, snout, ear_fin, lift, grow, move, drop, over, add, paint,   # noqa: E402
                  tail_arc, tail_sweep, head_scale)
import l4lib   # noqa: E402
l4lib.OUT = "/home/martin/store/apps/multiverse/temp/shots/living5/"

d = load("mammals/raccoon")
d["name"] = "kinkajou"
d.pop("coats", None)
f = 0.95
scale_def(d, f)
drop(d, "^pCheek$", "^pMuzzle$", "^pBrow$", "^mask$", "^maskLow$", "^bridgeStripe$")
# ---- the body: the raccoon's hunch flattened (the hips lowered), longer and slimmer
lift(d, 0.0, -0.05 * f)
grow(d, "saddle", 1.1, 0.8, 0.9); grow(d, "rump", 1.05, 0.9, 0.92); grow(d, "barrel", 1.08, 0.94, 0.92); move(d, "rump", -0.01, 0, 0)
# ---- the head: ROUND, the muzzle SHORT and blunt, the eyes BIG
e = d["sculpt"]["eyes"]
snout(d, 0.55, x0=e["at"][0] - 0.02 * f)
grow(d, "cranium", 1.08, 1.06, 1.06); grow(d, "forehead", 1.0, 1.1, 1.1)
grow(d, "snout", 1.0, 1.15, 1.2)
over(d, "nose", r=[v * 1.2 for v in shape(d, "nose")["r"]])
grow(d, "cheek", 0.9, 0.95, 0.95)
e["r"] = round(e["r"] * 1.35, 4); e["socket"] = 1.2
# ---- the EARS: small, round, set LOW and WIDE on the sides
ear_fin(d, fx=0.95, fy=0.8, fz=0.95, dy=-0.01 * f, dz=0.004 * f)
# ---- the LONG PREHENSILE TAIL: out back from the rump, drooping, the tip curling under (one sweep along the rig's arc)
rp = shape(d, "rump")
start = [rp["c"][0] - rp["r"][0] * 0.75, rp["c"][1] + rp["r"][1] * 0.35]
tail_arc(d, start, 0.23 * f, 1.45, 3.3, 0.03 * f, 0.016 * f, n=8, sway=16, speed=0.5)
tail_sweep(d, lambda t: (0.032 - 0.02 * t ** 0.8) * f, m=18, k=0.012, color="@tail", hair=0.15, pat="agouti")
over(d, "whiskers", color="#2a1a10")
# ---- the coat: golden brown, the back darker, a faint dark line down the spine, the belly paler
for s in shapes(d):
    if s.get("color") == "@leg" and s["id"] in ("arm", "shank"): s["color"] = "@limb"
add(d, paint("spine", [-0.02 * f, shape(d, "saddle")["c"][1] + 0.035 * f, 0], [0.16 * f, 0.02 * f, 0.012 * f], "@dark", 0.006, rot=[0, 0, -3]))
add(d, paint("muzzleDark", [shape(d, "snout")["b"][0], shape(d, "snout")["b"][1], 0], [0.025 * f, 0.022 * f, 0.03 * f], "@muzzleC", 0.006, bone="head"))
d["c"] = {"body": "#a8783c", "head": "#a27236", "back": "#8c6030", "belly": "#c8a062", "leg": "#86602e", "limb": "#9a6e36", "tail": "#9c6e36",
          "muzzle": "#a27236", "muzzleC": "#6a4a28", "ear": "#946834", "earIn": "#c49a62", "eye": "#0a0604", "nose": "#2a1a12", "lid": "#100a06",
          "paw": "#3e2c1c", "dark": "#6c4824", "white": "#c8a062", "black": "#3a2614", "tip": "#9c6e36"}
d["coats"] = [{"name": "golden"}, {"name": "golden"}, {"name": "tawny-olive", "body": "#9a8048", "head": "#94783e", "back": "#7e6838", "tail": "#8e7440", "limb": "#8a7240"},
              {"name": "dark brown", "body": "#6e4a26", "head": "#684422", "back": "#56381c", "tail": "#664424", "limb": "#5e3e20", "belly": "#9a7448"}]
d["_about"] = ("THE KINKAJOU, Potos flavus (the honey bear; 2026-12-21, code/tools/creaturegen/rework/living4/kinkajou.py): reshaped from the "
               "raccoon (rig, sculpt, fleece, hand-like paws, whiskers) at .95 -- a ROUND head with a SHORT blunt muzzle, BIG dark eyes, SMALL "
               "ROUND ears set low and wide; a long lithe body on short legs, the back level; the LONG PREHENSILE TAIL (one sweep, as long as "
               "the body, thick at the root, evenly furred, no rings) drooping and curling under at the tip; short dense GOLDEN-brown fur, the "
               "back darker with a faint spinal line, the belly paler; no mask. Coats: golden, tawny-olive, dark brown. Region: mesoamerica "
               "(the rainforest canopy, southern Mexico to Brazil).")
save("mammals/kinkajou", d)
hd = d["head"]
l4lib.finish("creatures/mammals/kinkajou", "creatures/mammals/", head=(hd[0] + 0.02, hd[1], 0.2))
