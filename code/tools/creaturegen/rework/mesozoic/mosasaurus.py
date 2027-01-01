# MOSASAURUS HOFFMANNII (2026-12-20, rework/mesozoic/mosasaurus.py) -- the great sea lizard of the last Cretaceous seas,
# ~12 m: a MONITOR-LIKE HEAD (long, conical, the jaws lined with big conical teeth), a short neck, a long body, FOUR
# PADDLE FLIPPERS (the front larger), a long tail ending in a SHARK-LIKE TWO-LOBED FIN -- the backbone bent down into the
# lower lobe, a fleshy upper lobe (Lindgren et al. 2013, the "hypocercal" fin). Built on the Nile monitor
# (rework/herps/monitor.py's asset, dozen/dlib.py load): its body, tail and rig kept (the tail swings side to side), the
# legs made paddles (mlib.py paddle), the neck shortened, the head drawn out, teeth (cone_teeth), the tail fin (tail_fin);
# the whole scaled 6.8 and lifted off the ground to swim. Writes assets/creatures/sea/mosasaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 6.8
d = load("others/monitor")
d["name"] = "mosasaurus"
P = {p["id"]: p for p in d["parts"]}
LIMBS = r"^(legFLu|legFLl|legHLu|legHLl|thigh|forearmM|palm|sole|finger\d|toe\d|clawFinger\d|clawToe\d)$"
drop(d, LIMBS, r"^(tongueS|forkL|forkR|pz0|pz1|ear)$")
d["parts"] = [p for p in d["parts"] if p["id"] != "tongue"]
d["sculpt"]["mesh"]["focus"] = {"head": 3}
for k in ("variants",): d.pop(k, None)
d["params"] = {}
HEAD = [q["id"] for q in shapes(d) if q.get("bone") == "head"]
# ---- 1. a short neck: the head set back on the nape (0.55 of its reach), the neck's shapes drawn in with it
NJ = [0.29, 0.106]
hp = P["head"]["pos"]; f = 0.55
dv = [hp[0] * (f - 1), hp[1] * (f - 1)]
P["head"]["pos"] = [hp[0] * f, hp[1] * f, 0.0]
for i in HEAD: move(d, i, dv[0], dv[1], 0)
for k in ("at", "from"): d["sculpt"]["eyes"][k] = [d["sculpt"]["eyes"][k][0] + dv[0], d["sculpt"]["eyes"][k][1] + dv[1], d["sculpt"]["eyes"][k][2]]
along(d, r"^(neck|throat)$", NJ, f + 0.1)
HJ = [0.48 + dv[0], 0.13 + dv[1]]
# ---- 2. the head drawn out 1.5x forward from its joint, 1.12x deeper: a long conical snout
FX, FY = 1.5, 1.12
def hx(p): return [HJ[0] + (p[0] - HJ[0]) * FX, HJ[1] + (p[1] - HJ[1]) * FY] + list(p[2:])
for i in HEAD:
    q = shape(d, i)
    for k in ("c", "a", "b"):
        if k in q and isinstance(q[k], list) and isinstance(q[k][0], (int, float)): q[k] = hx(q[k])
    if "pts" in q: q["pts"] = [hx(p) for p in q["pts"]]
    if q.get("type") in ("ell", "box") and isinstance(q.get("r"), list): q["r"] = [q["r"][0] * FX, q["r"][1] * FY, q["r"][2] * 1.05]
    if isinstance(q.get("frame"), dict): q["frame"]["o"] = hx(q["frame"]["o"])
for k in ("at", "from"): d["sculpt"]["eyes"][k] = hx(d["sculpt"]["eyes"][k])
d["sculpt"]["eyes"]["r"] = 0.0068
# the teeth along the lip line (the monitor's mouth paint, drawn out with the head): big conical, leaning forward
mp = shape(d, "mouth")["pts"]
xs = [p[0] for p in mp]; x0, x1 = min(xs), max(xs)
def lip(t, lower=False):
    x = x1 - 0.008 - (x1 - x0 - 0.03) * (1 - t)
    best = min(mp, key=lambda p: abs(p[0] - x))
    return [x, best[1] - (0.002 if lower else 0.0), abs(best[2]) * 1.02]
teeth = cone_teeth("toothU", lambda t: lip(t), 9, 0.011, 0.0028, down=True, lean=0.25, color="#e8dfc6", big=(5, 6)) + \
        cone_teeth("toothL", lambda t: lip(t, True), 8, 0.01, 0.0026, down=False, lean=0.3, color="#e8dfc6", big=(4, 5))
for t in teeth:
    if t["id"].startswith("toothL"): t["pts"] = [[p[0] - 0.006] + p[1:] for p in t["pts"]]
d["sculpt"]["shape"] += teeth
# ---- 3. a deeper, longer-looking trunk
# (a barrel chest, ~1/7 of the length deep: the trunk 1.9x deeper, 1.4x wider, its belly hanging; the neck and throat
#  thickened so the head runs into it; shoulders and hips filled out)
for i, fx, fy, fz in (("trunkF", 1.15, 2.0, 1.45), ("trunkM", 1.1, 2.05, 1.5), ("trunkR", 1.25, 1.8, 1.4), ("tailRoot", 1.2, 1.55, 1.3),
                      ("shoulders", 1.3, 1.8, 1.5), ("pelvis", 1.2, 1.6, 1.4), ("throat", 1.1, 1.7, 1.5)):
    grow(d, i, fx, fy, fz)
for i in ("trunkF", "trunkM"): move(d, i, 0, -0.018, 0)
grow(d, "belly", 1.0, 2.2, 1.5); move(d, "belly", 0, -0.04, 0)
nk = shape(d, "neck")
nk["pts"] = [p[:1] + [p[1] - 0.012 * (1 - i / (len(nk["pts"]) - 1))] + p[2:3] + [p[3] * (1.7 - 0.4 * i / (len(nk["pts"]) - 1))] for i, p in enumerate(nk["pts"])]
# ---- 4. the tail: its end bent down into the lower lobe; the two-lobed fin on the last link
tl = shape(d, "tail")
tl["pts"] = [[p[0], p[1] - (0.42 * (-0.95 - p[0]) ** 1.5 if p[0] < -0.95 else 0.0), p[2], p[3] * (1.25 if p[0] < -0.9 else 1.0 + 0.75 * min(1.0, max(0.0, (p[0] + 0.85) / 0.68)) ** 1.3)] for p in tl["pts"]]
d["sculpt"]["shape"].append(tail_fin("tailFin", [-0.935, 0.034, 0], [-0.935, 0.012, 0], [-1.11, 0.16, 0], [-1.06, 0.03, 0], [-1.22, -0.07, 0], "caud4",
                                     color="@back", tip_color="@bar", thick=0.012, fair=0.006))
# ---- 5. the PADDLES: front larger, on the old legs' upper bones
d["sculpt"]["shape"].append(paddle("foreFlipper", [0.25, 0.05, 0.07], [0.17, 0.05, 0.08], [0.1, -0.03, 0.27], 0.046, "legFLu", color="@limb", tip_color="@bar", thick=0.011, fair=0.006))
d["sculpt"]["shape"].append(paddle("hindFlipper", [-0.08, 0.06, 0.06], [-0.155, 0.062, 0.062], [-0.24, 0.0, 0.22], 0.036, "legHLu", color="@limb", tip_color="@bar", thick=0.01, fair=0.006))
# ---- 6. to swim: lifted so the body's axis is at 0, the anims always on (no gait), slower, broad strokes
shift(d, 0, -0.09, rig=False)
for q in shapes(d):
    if isinstance(q.get("frame"), dict) and isinstance(q["frame"].get("o"), list): q["frame"]["o"][1] -= 0.09
P["body"]["pos"][1] = 0.0
for p in d["parts"]:
    a = p.get("anim")
    if not a: continue
    a.pop("amp", None); a["speed"] = 0.42
    if p["id"].startswith("caud"): a["deg"] = a["deg"] * 1.2
    if p["id"] in ("legFLl", "legFRl", "legHLl", "legHRl"): a.pop("flick", None); a["deg"] = a["deg"] * 0.3
    if p["id"] in ("legFLu", "legFRu", "legHLu", "legHRu"): a["deg"] = 14
d["flags"] = {"fly": {"alt": [1.5, 5.0], "speed": [1.5, 3.2], "hz": 0.42}}
# ---- 7. colours, size
d["colors"].update({"back": "#3c444c", "head": "#40484e", "chin": "#d6d2c4", "belly": "#d2cebe", "limb": "#363e46", "bar": "#22282e", "spot": "#3c444c", "mouth": "#1c1a18", "eye": "#c8a040", "eyeDark": "#0a0806"})
for k in ("tongue", "ear", "claw"): d["colors"].pop(k, None)
d["params"] = {"spots": False}
d["coats"] = [{"name": "slate, countershaded"},
              {"name": "dark olive", "colors": {"back": "#3a3e30", "head": "#3e4234", "limb": "#33372a", "bar": "#22251a", "chin": "#d0ccb0", "belly": "#ccc6a8"}},
              {"name": "blue-grey, banded", "colors": {"back": "#4a5a68", "head": "#4e5e6a", "limb": "#42525e", "bar": "#2a3640", "chin": "#e0e2dc", "belly": "#dcded8"}}]
scale_def(d, S)
d["_about"] = ("MOSASAURUS HOFFMANNII (2026-12-20, code/tools/creaturegen/rework/mesozoic/mosasaurus.py) -- EXTINCT: a mosasaur, a giant marine lizard (a squamate, "
               "not a dinosaur) of the latest Cretaceous seas of Europe and North America (Maastrichtian, ~70-66 million years ago; first found at "
               "Maastricht). ~12 m. Built on the Nile monitor (scaled 6.8): a MONITOR-LIKE HEAD drawn out 1.5x into a long conical snout, the jaws "
               "lined with big conical teeth leaning forward (`horn`s on the lip line); a short neck (the head set back to 0.55); a deep long body; "
               "FOUR PADDLE FLIPPERS (`fin`s on the old legs' bones, the front larger); a long side-to-side tail ending in a SHARK-LIKE TWO-LOBED FIN "
               "-- the backbone bent down into the lower lobe, a fleshy upper lobe (Lindgren et al. 2013; one `fin`). Slate, countershaded; dark "
               "olive and banded blue-grey coats. It swims in the open sea. Written whole by its script; nothing patches it after.")
save("sea/mosasaurus", d)
index("creatures/sea/mosasaurus", "creatures/sea/")
check(["creatures/sea/mosasaurus"])
if "--shot" in sys.argv: shot("creatures/sea/mosasaurus", "mosasaurus", sys.argv[sys.argv.index("--shot") + 1], head=((HJ[0] + 0.1) * S, (HJ[1] - 0.09) * S, 1.6))
