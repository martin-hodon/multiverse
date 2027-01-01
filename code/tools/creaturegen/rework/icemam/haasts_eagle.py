# HAAST'S EAGLE, Hieraaetus moorei (2026-12-21): EXTINCT -- New Zealand's South Island, gone by ~1400 CE with the moa it
# hunted (the moa were hunted out by the Maori: Te Hokioi / Pouakai of the stories). The largest eagle known: ~10-15 kg,
# a wingspan of ~2.6-3 m (SHORT, BROAD wings for a forest hunter), a huge DEEP BILL, legs as thick as a tiger's with
# talons ~9 cm. Its plumage is unknown (here a dark brown with a paler streaked head and nape, after Te Papa's model).
# Built from the golden eagle at 1.4 (birdx.py): the bill deepened 1.35x, the talons and toes 1.3x, the golden nape and
# crown dulled to a streaked pale brown.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import birdx, ilib

d = birdx.load("eagle", "haasts-eagle", 1.4)
SH = d["sculpt"]["shape"]
for i in ("upper", "lower"):
    s = birdx.by(d, i); s["pts"] = [p[:3] + [p[3] * 1.35] + p[4:] for p in s["pts"]]
grow = lambda s, f: s.update(r=[v * f for v in s["r"]]) if isinstance(s.get("r"), list) else None
grow(birdx.by(d, "cere"), 1.25); grow(birdx.by(d, "gape"), 1.2)
for s in SH:
    if s["id"].startswith(("claw", "toe")) and s["type"] in ("horn", "tube"):
        s["pts"] = [p[:3] + [p[3] * 1.3] + p[4:] for p in s["pts"]]
    if s["id"] in ("tarsus",) and s["type"] == "tube":
        s["pts"] = [p[:3] + [p[3] * 1.25] + p[4:] for p in s["pts"]]
c = d["colors"]
c.update({"brown": "#33241a", "dark": "#241a12", "warm": "#4a3626", "gold": "#8a7258", "head": "#5a4634", "face": "#3a2c20", "pale": "#6a5644",
          "remex": "#3a2c22", "tail": "#4a3a2c", "cere": "#d4a830", "foot": "#d4a830", "beak": "#3a3430"})
d["_about"] = ("HAAST'S EAGLE, Hieraaetus moorei (2026-12-21, code/tools/creaturegen/rework/icemam/haasts_eagle.py on birdx.py): EXTINCT -- "
               "New Zealand's South Island, gone by ~1400 CE with the moa it hunted (Te Hokioi / Pouakai). The largest eagle known. "
               "Built from the golden eagle at 1.4 (wingspan ~2.8 m): the bill 1.35x deeper, the toes, talons and tarsi stouter; "
               "plumage unknown -- here dark brown with a paler streaked head and nape. Region: none (extinct).")
birdx.finish(d, sys.argv)
