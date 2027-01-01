# MEGALODON, Otodus megalodon (2026-12-21): EXTINCT -- the giant shark of the world's warm seas from the early Miocene to
# the end of the Pliocene, ~23 to ~3.6 million years ago; ~15-18 m (estimates from its teeth and vertebrae; the 2024
# vertebral column suggests a more slender build than a scaled-up white shark, but its form is still argued). The
# largest predatory fish known: a short BLUNT snout, a huge mouth with serrated triangular teeth up to 18 cm, big
# pectoral fins, a tall dorsal, a lunate tail; countershaded (assumed, like the white shark).
# Built from the shark (parts rig and sculpt; the `pointed` form, the hammerhead shapes and variants dropped): the
# snout shortened and blunted, the trunk a little stockier, the pectorals 1.25x and the dorsal 1.2x, a row of tooth
# tips showing along the closed mouth; then all 4.6x (ilib.warp_parts): ~15 m.
import sys, os, math, json
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB")); sys.path.insert(0, os.path.join(HERE, "..", "..", "sc", "sea2", "gen"))
from clib import map_shape
from sealib import dumps_def
import ilib

NAME = "megalodon"
REPO = os.path.normpath(os.path.join(HERE, "../..", "..", "..", ".."))
d = read(os.path.join(REPO, "assets/creatures/sea/shark.json"))
d["name"] = NAME
d.pop("variants", None)
d["params"] = {"pointed": True, "hm": 0, "spots": False}
SH = d["sculpt"]["shape"]
SH[:] = [s for s in SH if s.get("when") != "hm"]
E = d["sculpt"]["eyes"]       # (its expressions of hm, at hm 0)
for k in ("at", "from"): E[k] = [eval(str(v), {"hm": 0}) for v in E[k]]
by = lambda i: next(s for s in SH if s["id"] == i)
# ---- the snout short and blunt
sn = by("snout")
sn["pts"] = [[1.15 + (p[0] - 1.15) * 0.8, p[1], p[2], round(p[3] * 1.08 + 0.005, 4)] for p in sn["pts"]]
sl = by("snoutLow"); sl["c"][0] = 1.15 + (sl["c"][0] - 1.15) * 0.8
ns = by("nostril"); ns["c"][0] = 1.15 + (ns["c"][0] - 1.15) * 0.8
# ---- stockier
for s in SH:
    if s["id"].startswith("trunk") and s["type"] == "tube":
        s["pts"] = [p[:3] + [round(p[3] * 1.12, 4)] + p[4:] for p in s["pts"]]
# ---- the pectorals 1.25x about their root, the dorsal 1.2x about its base
for sid, O, f in (("pect", [0.75, -0.16, 0.19], 1.25), ("dorsal", [0.1, 0.25, 0.0], 1.2), ("pectC", [0.75, -0.16, 0.19], 1.1)):
    map_shape(by(sid), lambda p, O=O, f=f: [O[i] + (p[i] - O[i]) * f for i in range(3)], f)
# ---- the TEETH: big triangular tips showing along the closed mouth, upper row
mo = by("mouth")["pts"]
def mouth_at(t):
    n = len(mo) - 1; i = min(n - 1, int(t * n)); u = t * n - i
    return [mo[i][k] + (mo[i + 1][k] - mo[i][k]) * u for k in range(3)]
for j in range(7):
    t = 0.04 + j * 0.14; a = mouth_at(t)
    a = [a[0], a[1] + 0.004, a[2] + 0.012]
    SH.append({"id": f"tooth{j}", "type": "cone", "bone": "head", "a": [round(v, 4) for v in a], "b": [round(a[0] + 0.006, 4), round(a[1] - 0.042, 4), round(a[2] + 0.01, 4)],
               "ra": 0.014, "rb": 0.0015, "k": 0.003, "color": "@tooth", "mirror": True})
K = 4.6
ilib.warp_parts(d, lambda p: [v * K for v in p], K)
d["colors"].update({"skin": "#4e5862", "fin": "#434c56", "pale": "#e4e2dc", "tooth": "#f2eee2"})
d["flags"]["fly"] = {"alt": [1.5, 5.0], "speed": [1.6, 3.0], "hz": 0.4}
d["_about"] = ("MEGALODON, Otodus megalodon (2026-12-21, code/tools/creaturegen/rework/icemam/megalodon.py): EXTINCT -- the warm seas worldwide, "
               "early Miocene to the end of the Pliocene, ~23 to ~3.6 million years ago; the largest predatory fish known. Built "
               "from the shark (its pointed form): the snout shortened (.8) and blunted, the trunk 1.12x stockier, the pectorals 1.25x "
               "and the dorsal 1.2x, big triangular tooth tips along the closed mouth; then all 4.6x: ~15 m. Countershaded "
               "grey (assumed). Its true build is argued (the 2024 vertebrae suggest a slimmer, longer shark). Region: none (extinct).")
out = os.path.join(REPO, f"assets/creatures/sea/{NAME}.json")
open(out, "w").write(dumps_def(d, 4)); print("wrote", out)
ilib.reg(NAME, "sea")
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head", "sea")
