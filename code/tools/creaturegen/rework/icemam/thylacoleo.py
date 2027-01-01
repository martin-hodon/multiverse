# THYLACOLEO carnifex, the MARSUPIAL LION (2026-12-21): EXTINCT -- Pleistocene Australia, ~2 million to ~40,000 years ago:
# a stocky, powerfully built predator (~0.7 m at the shoulder, ~1.5 m long, ~100-130 kg) with massive forelimbs, a semi-
# opposable THUMB bearing a huge hooked CLAW, a short deep head with blade-like cheek teeth and stabbing incisors, a strong
# tail (it could rear up on it); reconstructed with dark STRIPES across the back (cave art in the Kimberley).
# Built from the Tasmanian devil (rig and sculpt) at 2.7: the legs a little longer, the forelimbs thicker, the white bars
# gone, a tawny coat with dark stripes, the thumb claw added, a longer tail.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "thylacoleo"
d = load("mammals/tasmanian-devil")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
S0 = 2.7
scale_def(d, S0)
d["name"] = NAME
d["sculpt"].pop("_about", None)
drop(d, "blaze", "blaze0", "blaze1", "rumpBar", "whiskers")
for i in ("chest", "belly", "rump", "loin"):
    grow(d, i, 1.0, 0.85, 0.9)
lift(d, 0.26, 0.26)
ear_fin(d, 0.75, 0.75, 0.75)
head_scale(d, 0.86)
snout(d, 1.2)
for i in ("cheek", "masseter"):
    grow(d, i, 1.0, 0.9, 0.8)
grow(d, "whiskerPad", 0.85, 0.85, 0.85); grow(d, "nosePad", 0.8, 0.8, 0.8); grow(d, "noseTip", 0.8, 0.8, 0.8)
for s in shapes(d):
    if ilib.part_of(s) == "fore" and s.get("type") in ("cone", "ell") and s["id"] in ("arm", "forearm"):
        if s.get("type") == "cone": s["ra"] = round(s["ra"] * (0.85 if s["id"] == "arm" else 1.25), 4); s["rb"] = round(s["rb"] * 1.25, 4)
        else: s["r"] = [round(v * 1.2, 4) for v in s["r"]]
# the THUMB CLAW: a big hooked claw on the inner side of each fore paw
pw = shape(d, "paw"); pc = pw["c"]
zi = pc[2] - pw["r"][2] * 1.0
add(d, ilib.horn("thumbClaw", [[pc[0] - 0.01, pc[1] + 0.06, zi, 0.034], [pc[0] + 0.06, pc[1] + 0.1, zi - 0.02, 0.03], [pc[0] + 0.14, pc[1] + 0.09, zi - 0.03, 0.022],
                                [pc[0] + 0.2, pc[1] + 0.03, zi - 0.03, 0.011], [pc[0] + 0.19, pc[1] - 0.03, zi - 0.026, 0.0]], "@claw", "footFL", up=[0, 0, 1], aspect=0.55))
# a longer strong tail
ru = shape(d, "rump"); rc, rr = ru["c"], ru["r"]
root = [rc[0] - rr[0] * 0.75, rc[1] + rr[1] * 0.1]
tail_arc(d, root, 2.2, 1.66, 1.95, 0.09, 0.03, n=5, sway=8, speed=0.5)
tail_sweep(d, lambda t: 0.03 + (0.09 - 0.03) * (1 - t) ** 1.2, m=14, k=0.04, kc=0.01, color="@tail")
# the STRIPES across the back, behind the shoulders to the rump
xs0 = shape(d, "chest")["c"][0] - 0.05; xs1 = rc[0] - rr[0] * 0.4
yt = max(shape(d, i)["c"][1] + shape(d, i)["r"][1] for i in ("loin", "rump"))
for i in range(9):
    t = i / 8; x = xs0 + (xs1 - xs0) * t
    add(d, ilib.paint(f"stripe{i}", [x, yt - 0.06, 0], [0.022, 0.22, 0.5], "@stripe", 0.012, rot=[0, 0, -6 - 8 * t]))
c = d["c"]
c.update({"body": "#9a7a52", "front": "#967650", "head": "#94744e", "cheek": "#94744e", "belly": "#c2a880", "muzzle": "#7e6448", "pad": "#7e6448",
          "chin": "#b09670", "nose": "#2a201a", "ear": "#86684a", "earIn": "#8a6a4e", "earRim": "#6a5038", "leg": "#8a6c48", "foot": "#5a4632",
          "hand": "#5a4632", "claw": "#2e2620", "tail": "#86683e", "lip": "#8a6a5a", "stripe": "#3a2a1a", "blaze": "#9a7a52", "rumpBar": "#9a7a52"})
d["mount"] = {"h": 0.75, "speed": 1.4}
d["coats"] = [{"name": "tawny striped"}, {"name": "tawny striped"},
              {"name": "grey-brown", "body": "#7a6c5c", "front": "#766858", "head": "#746656", "leg": "#6a5c4e", "tail": "#6a5c4c"},
              {"name": "dark", "body": "#5e4a36", "front": "#5a4634", "head": "#5a4634", "leg": "#4e3e2e", "tail": "#4e3e2c", "stripe": "#1e1610"}]
d["_coats"] = "COATS: tawny striped; grey-brown; dark (the stripes from Kimberley rock art)"
d["young"] = {"s": 0.3, "n": 1, "side": 0.6, "hop": 0.03, "name": "thylacoleo joey"}
d["_about"] = ("THYLACOLEO carnifex, the marsupial lion (2026-12-21, code/tools/creaturegen/rework/icemam/thylacoleo.py, ilib.py): EXTINCT -- "
               "Pleistocene Australia, ~2 million to ~40,000 years ago; ~0.7 m at the shoulder, ~1.5 m long. Built from the Tasmanian "
               "devil at 2.7: stocky, the legs a little longer, the forelimbs thicker, a huge hooked THUMB CLAW on each fore paw (a "
               "`horn` on the inner side), a longer strong tail; the white bars gone, a tawny coat with dark STRIPES across the back "
               "(as the Kimberley rock art shows). Coats: tawny striped, grey-brown, dark; young. Region: none (extinct; Australia).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
