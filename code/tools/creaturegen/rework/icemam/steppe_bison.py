# The STEPPE BISON, Bison priscus (2026-12-21): EXTINCT -- the Ice-Age bison of the mammoth steppe from Europe across
# Beringia to Alaska and Yukon, ~2 million to ~10,000 years ago (Blue Babe, the frozen Alaskan bull; the bison of
# Altamira and Lascaux). Bigger than today's bison (~2 m at the shoulder), a TALL HUMP over the shoulders, and LONG
# HORNS -- spanning about a metre, out far to the sides and then up, the tips turning back; a dark reddish-brown coat
# with a shaggy cape and beard (the cave paintings show a two-tone coat, darker forequarters).
# Built from the American bison (rig, sculpt and its cow/calf variants) at 1.08: the horns redrawn long, the hump
# taller, the coat more reddish.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "steppe-bison"
d = load("mammals/bison")
for k in ("_quality", "coats", "_coats"): d.pop(k, None)
S0 = 1.08
scale_def(d, S0)
T = d.get("tail")
if isinstance(T, dict) and "path" in T: T["path"] = [[x * S0, y * S0] for x, y in T["path"]]
d["name"] = NAME
d["sculpt"].pop("_about", None)
lift(d, 0.06, 0.06)
grow(d, "hump", 1.0, 1.15, 1.0); move(d, "hump", dy=0.05)
# ---- the LONG HORNS: far out to the side, then up, the tips back
for hid, k, r0 in (("hornB", 1.0, 0.085), ("hornC", 0.78, 0.06)):
    h = shape(d, hid); b = h["pts"][0][:3]
    OFF = [(0, 0, 0), (0.005, 0.005, 0.12), (0.01, 0.02, 0.26), (0.0, 0.06, 0.38), (-0.02, 0.14, 0.45), (-0.05, 0.23, 0.46), (-0.09, 0.3, 0.42), (-0.12, 0.33, 0.38)]
    n = len(OFF)
    h["pts"] = [[round(b[0] + dx * k, 4), round(b[1] + dy * k * 1.2, 4), round(b[2] + dz * k * 1.4, 4), round(r0 * (1 - i / (n - 1)) ** 0.8, 4)] for i, (dx, dy, dz) in enumerate(OFF)]
c = d["c"] if "c" in d else d["colors"]
c.update({"body": "#6a4428", "tail": "#5e3c22", "belly": "#523620", "mat": "#4a3220", "horn": "#2a2420", "hornTip": "#141110", "cape": "#3a2618", "fore": "#3a2618"})
d["coats"] = [{"name": "reddish brown"}, {"name": "reddish brown"}, {"name": "dark", "colors": {"body": "#4a3524", "cape": "#2a1e16", "fore": "#2a1e16"}}]
d["_coats"] = "COATS: reddish brown with dark forequarters (the cave paintings, Blue Babe); dark"
d["_about"] = ("The STEPPE BISON, Bison priscus (2026-12-21, code/tools/creaturegen/rework/icemam/steppe_bison.py): EXTINCT -- the mammoth "
               "steppe from Europe to Alaska and Yukon, ~2 million to ~10,000 years ago (Blue Babe, the frozen Alaskan bull; the "
               "bison of Altamira and Lascaux). Built from the American bison at 1.08 with its cow and calf variants: the legs "
               ".06 m longer, a TALLER HUMP, LONG HORNS (about 1.4 m tip to tip: far out to the side, then up, the tips back; the "
               "cow's .78), a reddish-brown coat with the dark shaggy cape and beard. Region: none (extinct).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
