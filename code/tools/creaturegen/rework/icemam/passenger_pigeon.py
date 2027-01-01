# The PASSENGER PIGEON, Ectopistes migratorius (2026-12-21): EXTINCT -- eastern North America; once perhaps 3-5 billion,
# the most numerous bird on earth, flying in flocks that darkened the sky for days; hunted and its forests cut, the
# last one, Martha, died at the Cincinnati Zoo on 1 September 1914. Slimmer than a rock dove (~40 cm with) a LONG
# POINTED TAIL; the male slate BLUE-GREY above, a RUFOUS-PINK BREAST fading to white on the belly, iridescent bronze
# and violet on the neck sides, dark spots on the wing coverts, a RED EYE and red legs; the female duller, browner.
# Built from the rock dove at 1.1 (birdx.py): the tail feathers drawn out 1.7x, narrowed and held level, the body a little slimmer,
# the colours re-laid.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import birdx, ilib

d = birdx.load("pigeon", "passenger-pigeon", 1.1)
SH = d["sculpt"]["shape"]
t = birdx.by(d, "tail")
for r in t["rows"]:
    r["to"] = [r["at"][i] + (r["to"][i] - r["at"][i]) * 1.7 for i in range(3)] + r["to"][3:]
    r["to"][1] = r["at"][1] + (r["to"][1] - r["at"][1]) * 0.6      # (held level, not drooping)
    r["to"][2] = r["at"][2] + (r["to"][2] - r["at"][2]) * 0.6      # (closed narrow: a long point, not a fan)
    r["w"] = r["w"] * 1.0
t["outline"] = "flight"
for i in ("trunk", "breast", "belly", "back"):
    s = birdx.by(d, i); s["r"] = [s["r"][0] * 1.05, s["r"][1] * 0.92, s["r"][2] * 0.88]
c = d["colors"]
c.update({"back": "#6e7888", "head": "#6a7586", "crown": "#6a7586", "cheek": "#6e7888", "rump": "#7a8494", "under": "#b8704a", "throat": "#b87a56",
          "vent": "#e6ddd2", "thigh": "#c8a088", "neck": "#7a7a80", "purple": "#8a5a7e", "cov": "#7e8492", "covTip": "#2e2a2c", "gcov": "#7e8492",
          "gcovTip": "#2e2a2c", "sec": "#6a6e78", "secTip": "#3a3a40", "prim": "#3e3e44", "primTip": "#2a2a2e", "tail": "#7a8090", "tailTip": "#c8c8c4",
          "eye": "#c42a20", "leg": "#c4505a", "cere": "#3a3436"})
birdx.by(d, "belly")["color"] = "@vent"
d["variants"] = {"female": {"_about": "the hen: duller, the breast grey-buff, the back browner", "colors": {"under": "#a89080", "throat": "#a89484", "back": "#7a7468", "head": "#7a7468", "purple": "#7a6a66"}}}
d["_about"] = ("The PASSENGER PIGEON, Ectopistes migratorius (2026-12-21, code/tools/creaturegen/rework/icemam/passenger_pigeon.py on birdx.py): "
               "EXTINCT -- eastern North America; once billions, in flocks that darkened the sky; the last, Martha, died at the "
               "Cincinnati Zoo on 1 September 1914. Built from the rock dove at 1.1: the TAIL drawn out 1.7x into a long narrow "
               "point, the body slimmer; the male slate BLUE-GREY above, a RUFOUS-PINK BREAST to a white belly, bronze-violet "
               "neck sheen, dark spots on the wing coverts, a RED EYE, red legs; variant `female`: duller. Region: none (extinct).")
birdx.finish(d, sys.argv)
