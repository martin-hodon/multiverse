# The GREAT AUK, Pinguinus impennis (2026-12-21): EXTINCT -- the North Atlantic's flightless auk (the original
# "penguin"), ~80 cm tall, ~5 kg, upright on land; bred on a few rocky islands (Funk Island, St Kilda, Geirfuglasker,
# Eldey); the last pair was killed on Eldey, Iceland, on 3 June 1844. BLACK above and WHITE below, a big WHITE OVAL
# PATCH between the bill and the eye, a deep, laterally flattened, hooked BLACK BILL with white grooves across it, short
# wings used as flippers, black legs and webbed feet set far back.
# Round 2 (2026-12-21): rebuilt from the PENGUIN (birds/penguin.json, the king penguin, ~81 cm) instead of the puffin
# (that read as a hunched puffin blob): the king's ear commas and gold/cream bib dropped, the trunk leaned from 82 to
# ~68 degrees and slimmed (narrower across, longer), the head a little bigger and carried high, the bill replaced by
# a deep, narrow, hooked auk bill (horns with a tall aspect) with white grooves (thin white horns across its sides),
# the white loral oval painted, the legs and feet black and set back, all upperparts black.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import birdx, ilib

d = birdx.load("penguin", "great-auk", 1.0)
SH = d["sculpt"]["shape"]
DROP = {"ear", "earRun0", "earRun1", "earRun2", "goldBib", "creamBib"}
SH[:] = [s for s in SH if s["id"] not in DROP]
LEAN = 68
for s in SH:      # the trunk leaned forward a little and slimmed: narrower across (z), a little longer
    if s["id"] in ("trunk", "breast", "belly", "back", "paunch", "vent"):
        s["rot"] = [0, 0, LEAN]
        s["r"] = [round(s["r"][0] * 1.06, 4), round(s["r"][1] * 0.9, 4), round(s["r"][2] * 0.82, 4)]
    if s["id"] in ("thigh", "tibia", "tarsus", "toeM", "toeO", "toeI", "hallux", "web", "rump"):   # legs set back
        for k in ("c", "a", "b"):
            if k in s: s[k] = [round(s[k][0] - 0.04, 4)] + s[k][1:]
for p in d["parts"]:
    if p["id"] in ("legL", "legR"): p["pos"] = [round(p["pos"][0] - 0.04, 4)] + p["pos"][1:]
for i in ("skull", "crown", "cheek", "throat"):
    s = birdx.by(d, i); s["r"] = [round(v * 1.12, 4) for v in s["r"]]
# the AUK BILL: deep, laterally flattened, the upper mandible hooked over at the tip
ux, uy = 0.158, 0.738
up = birdx.by(d, "upperBill"); lo = birdx.by(d, "lowerBill")
UP = [[0, 0.013, 2.8], [0.035, 0.0115, 3.1], [0.07, 0.0085, 3.0], [0.1, 0.005, 2.2], [0.112, 0.0, 1.5]]
UPY = [0, -0.002, -0.008, -0.022, -0.04]
up.update(pts=[[ux + x, uy + UPY[i], 0, r, a] for i, (x, r, a) in enumerate(UP)], up=[0, 1, 0], flat=0.6, keel=0.12)
lo.update(pts=[[ux + 0.002, uy - 0.03, 0, 0.011, 2.4], [ux + 0.04, uy - 0.033, 0, 0.009, 2.5], [ux + 0.075, uy - 0.03, 0, 0.006, 1.8],
               [ux + 0.094, uy - 0.034, 0, 0.0, 1.5]], up=[0, -1, 0], flat=0.6)
lo.pop("keel", None)
for j, gx in enumerate((0.048, 0.064)):   # white grooves across the upper mandible's side, laid in its surface
    r = 0.0115 + (0.0085 - 0.0115) * (gx - 0.035) / 0.035; y0 = uy - 0.002 - 0.006 * (gx - 0.035) / 0.035
    z = round(r * 0.92, 4)
    SH.append({"id": f"groove{j}", "type": "horn", "bone": "head", "color": "@patch", "mirror": True, "sides": 4,
               "pts": [[ux + gx - 0.003, y0 + 0.016, z * 0.7, 0.0013], [ux + gx, y0 + 0.004, z, 0.0013], [ux + gx + 0.003, y0 - 0.012, z, 0.0011], [ux + gx + 0.0035, y0 - 0.015, z * 0.9, 0]]})
eye = d["sculpt"]["eyes"]["at"]   # the WHITE OVAL PATCH between bill and eye
SH.append(ilib.paint("ovalPatch", [round(eye[0] + 0.036, 4), round(eye[1] + 0.006, 4), round(eye[2] - 0.008, 4)], [0.021, 0.015, 0.03], "@patch", 0.006, bone="head", mirror=True))
c = d["colors"]
BLK = "#131315"
for k in ("back", "rump", "neck", "head", "crown", "cheek", "throat", "tail", "tailTip", "cov", "covTip", "gcov", "gcovTip", "sec", "secTip",
          "prim", "primTip", "tert", "tertTip", "wpad", "flipper", "thigh"): c[k] = BLK
c.update({"bill": "#18181a", "billLo": "#18181a", "leg": "#1a1a1c", "patch": "#f4f4f2", "eye": "#3a2a1a", "flipperIn": "#2a2a2e"})
for k in ("orange", "gold", "cream"): c.pop(k, None)
for s in SH:
    if s["id"] == "web": s["color"] = "@leg"
d["flags"]["flightless"] = True
d.pop("coats", None)
d["_about"] = ("The GREAT AUK, Pinguinus impennis (2026-12-21, code/tools/creaturegen/rework/icemam/great_auk.py on birdx.py): EXTINCT -- the "
               "flightless auk of the North Atlantic (the first 'penguin'), ~80 cm tall, upright on land; the last pair killed on Eldey, "
               "Iceland, on 3 June 1844. Built from the king penguin: BLACK above, WHITE below, the big WHITE OVAL PATCH between bill and "
               "eye, a deep, laterally flattened, hooked BLACK BILL with white grooves, short flipper wings, black legs and webbed feet "
               "set far back. Flightless (flags.flightless). Region: none (extinct).")
birdx.finish(d, sys.argv)
