# STELLER'S SEA COW, Hydrodamalis gigas (2026-12-21): EXTINCT -- the giant sirenian of the Bering Sea (the Commander
# Islands), described by Georg Steller in 1741 and hunted out by 1768, 27 years later. ~8 m long and ~8-10 t: a huge
# spindle body, a SMALL HEAD for its size, no teeth (horny chewing plates), bristly lips, stubby flippers without nails,
# a WHALE-LIKE FORKED tail fluke (as the dugong's, not the manatee's round paddle), and a thick, rough, BARK-LIKE dark
# brown-black hide, often flecked pale.
# Built from the manatee (parts rig and sculpt): the head shrunk .72 about its joint, the nails gone, the round paddle
# replaced by a forked fluke (two swept sheets, sealib.sheet), then the whole scaled 3x (ilib.warp_parts); bark-dark
# skin, strong mottle.
import sys, os, math, json
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB")); sys.path.insert(0, os.path.join(HERE, "..", "..", "sc", "sea2", "gen"))
from clib import map_shape
from sealib import sheet, dumps_def
import ilib

NAME = "steller-sea-cow"
REPO = os.path.normpath(os.path.join(HERE, "../..", "..", "..", ".."))
d = read(os.path.join(REPO, "assets/creatures/sea/manatee.json"))
d["name"] = NAME
SH = d["sculpt"]["shape"]
SH[:] = [s for s in SH if s["id"] not in ("paddle", "scar0", "scar1", "scar2", "bristles") and not s["id"].startswith("nail")]
# ---- the small head: every head shape .72 about the head joint (eyes too)
J = [0.88, 0.0, 0.0]; HS = 0.72
PH = lambda p: [J[0] + (p[0] - J[0]) * HS, J[1] + (p[1] - J[1]) * HS, p[2] * HS]
for s in SH:
    if s.get("bone") == "head" and s["id"] != "trunk0": map_shape(s, lambda p: PH(p[:3]), HS)
t0 = next(s for s in SH if s["id"] == "trunk0")      # (the neck-to-snout tube: its front half shrunk, its root kept)
t0["pts"] = [PH(p[:3]) + [p[3] * HS] if p[0] > 1.0 else p for p in t0["pts"]]
E = d["sculpt"]["eyes"]; E["at"] = PH(E["at"]); E["from"] = PH(E["from"])
# ---- the FORKED FLUKE: two swept-back lobes, notched in the middle
def lobe(sg):
    pts = []
    for i in range(13):
        t = i / 12; pts.append([-1.12 - 0.22 * t ** 1.4, 0.008, sg * (0.05 + 0.5 * t)])
    for i in range(12, -1, -1):
        t = i / 12; pts.append([-1.12 - 0.22 * t ** 1.4 - (0.2 * (1 - t) ** 0.7 + 0.03) + 0.06 * (1 - t) ** 6, 0.008, sg * (0.05 + 0.5 * t)])
    return pts
SH.append(sheet(lobe(1), 0.022, "@skin", bone="fluke", id="flukeL", k=0.02))
SH.append(sheet(lobe(-1), 0.022, "@skin", bone="fluke", id="flukeR", k=0.02))
# ---- 3x: ~7.8 m
K = 3.0
ilib.warp_parts(d, lambda p: [v * K for v in p], K)
d["colors"].update({"skin": "#3e3630", "lipC": "#4a423a", "algae": "#5a5248", "scar": "#8a8278", "dark": "#1e1a18"})
d["sculpt"]["mottle"] = {"amount": 0.45}
d["sculpt"]["shade"].update({"back": "#342c26", "belly": "#5a524a"})
d["flags"]["fly"] = {"alt": [0.3, 1.2], "speed": [0.3, 0.7], "hz": 0.35}
d["_about"] = ("STELLER'S SEA COW, Hydrodamalis gigas (2026-12-21, code/tools/creaturegen/rework/icemam/steller_sea_cow.py): EXTINCT -- the "
               "giant sirenian of the Bering Sea's Commander Islands, described by Georg Steller in 1741 and hunted out by 1768. "
               "Built from the manatee: the head shrunk .72 (a SMALL head for so huge a body), the flipper nails gone, the round "
               "paddle replaced by a WHALE-LIKE FORKED FLUKE (two swept lobes, notched), then all 3x: ~7.8 m; a thick rough "
               "BARK-LIKE dark brown-black hide, strongly mottled; bristly lips kept. It grazed kelp at the surface, back awash. "
               "Region: none (extinct).")
out = os.path.join(REPO, f"assets/creatures/sea/{NAME}.json")
open(out, "w").write(dumps_def(d, 4)); print("wrote", out)
ilib.reg(NAME, "sea")
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head", "sea")
