# AMARGASAURUS CAZAUI (2026-12-21, rework/mesozoic/amargasaurus.py) -- a dicraeosaurid sauropod of the Early Cretaceous
# of Patagonia: ~10 m, SHORT-NECKED for a sauropod, and along its neck TWO PARALLEL ROWS OF LONG SPINES (the split
# neural spines, the longest over half a metre), shorter paired spines on down the back over the hips. Built on the
# diplodocus (dozen/dlib.py load): its body, legs, tail and small long head kept; its neck arc cut to ~0.65 of its length
# (the head and the neck's shapes brought back along it); its little neck and back triangles dropped, the paired spines
# new (`horn`s); scaled 0.45. Writes assets/creatures/dinosaurs/amargasaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 0.45
d = load("dinosaurs/diplodocus")
d["name"] = "amargasaurus"
drop(d, r"^(nspine\d+|bspine\d+)$")
# ---- 1. the SHORT NECK: the rig's neck arc ends sooner; the head (on neckTuft) and the eyes moved by what the end moves
nk = [x for x in d["extras"] if x.get("id") == "neck"][0]["arc"]
end = lambda a: [nk["c"][0] + nk["R"] * math.cos(a), nk["c"][1] + nk["R"] * math.sin(a)]
old = end(nk["a1"]); nk["a1"] = round(nk["a0"] - (nk["a0"] - nk["a1"]) * 0.65, 4); new = end(nk["a1"])
D = [new[0] - old[0], new[1] - old[1]]
nk["r2"] = 0.3
for q in shapes(d):
    if q.get("bone") == "neckTuft":
        for k in ("c", "a", "b"):
            if isinstance(q.get(k), list): q[k] = [q[k][0] + D[0], q[k][1] + D[1], q[k][2]]
        if "pts" in q: q["pts"] = [[p[0] + D[0], p[1] + D[1]] + p[2:] for p in q["pts"]]
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [e[k][0] + D[0], e[k][1] + D[1], e[k][2]]
for i in ("neck", "neckBelly", "neckTop"):
    q = shape(d, i); x0, x1 = q["pts"][0][0], q["pts"][-1][0]
    q["pts"] = [[p[0] + D[0] * (p[0] - x0) / (x1 - x0), p[1] + D[1] * (p[0] - x0) / (x1 - x0), p[2], p[3] * (1.0 + 0.4 * (p[0] - x0) / (x1 - x0))] + p[4:] for p in q["pts"]]
# ---- 2. the PAIRED SPINES: two rows (z +-0.13) along the neck's top, leaning back, longest a third of the way out;
# shorter on down the back to the hips
nq = shape(d, "neck")["pts"]
def neck_at(t):
    f = t * (len(nq) - 1); i = min(int(f), len(nq) - 2); u = f - i
    return [nq[i][k] + (nq[i + 1][k] - nq[i][k]) * u for k in range(4)]
sp = []
N = 9
for j in range(N):
    t = 0.12 + 0.8 * j / (N - 1)
    c = neck_at(t); top = [c[0], c[1] + c[3] * 0.82]
    L = 3.0 * math.sin(math.pi * (0.2 + 0.8 * (1 - t))) ** 0.7 * (0.55 + 0.45 * (1 - t))
    lean = math.radians(28 + 18 * (1 - t))                 # (back, the more so toward the shoulders)
    tip = [top[0] - math.sin(lean) * L, top[1] + math.cos(lean) * L]
    sp.append({"id": f"neckSpine{j}", "type": "horn", "bone": "neck", "mirror": True, "color": "@spine", "tip": "@spineTip", "tipAt": 0.55,
               "pts": [[round(top[0] + (tip[0] - top[0]) * u, 4), round(top[1] - 0.1 + (tip[1] - top[1] + 0.1) * u + 0.06 * math.sin(math.pi * u), 4),
                        round(0.13 + 0.06 * u, 4), round(0.11 * (1 - u) ** 0.8, 4) if u < 1 else 0.0] for u in (0, 0.3, 0.6, 1.0)]})
for j, x in enumerate((1.4, 0.7, 0.0, -0.7, -1.4, -2.0)):
    top = back_line(d, [x])[0]
    L = 0.95 - 0.1 * j
    tip = [top[0] - 0.35 * L, top[1] + L]
    sp.append({"id": f"backSpine{j}", "type": "horn", "mirror": True, "color": "@spine", "tip": "@spineTip", "tipAt": 0.55,
               "pts": [[round(top[0] + (tip[0] - top[0]) * u, 4), round(top[1] - 0.12 + (tip[1] - top[1] + 0.12) * u, 4), round(0.12 + 0.04 * u, 4),
                        round(0.085 * (1 - u) ** 0.8, 4) if u < 1 else 0.0] for u in (0, 0.4, 1.0)]})
d["sculpt"]["shape"] += sp
# ---- 3. colours, size
d["c"].update({"spine": "#3e3a2c", "spineTip": "#c8bc9c"})
d["coats"] = [{"name": "olive"}, {"name": "olive"},
              {"name": "rufous, dark spines", "body": "#6b5c48", "front": "#685e4e", "neck": "#685e4e", "head": "#6c5f4d", "leg": "#5d5343", "tail": "#685e4e",
               "back": "#493e2e", "belly": "#bba285", "spine": "#2a221a", "spineTip": "#a8907a"},
              {"name": "grey, pale spines", "body": "#67655e", "front": "#686661", "neck": "#686661", "head": "#6a6962", "leg": "#5c5b55", "tail": "#686661",
               "back": "#46443f", "belly": "#aeaba2", "spine": "#8a8680", "spineTip": "#e0dcd4"}]
scale_def(d, S)
d["_about"] = ("AMARGASAURUS CAZAUI (2026-12-21, code/tools/creaturegen/rework/mesozoic/amargasaurus.py) -- EXTINCT: a dicraeosaurid sauropod of the Early "
               "Cretaceous of Patagonia, Argentina (La Amarga Formation, Barremian-Aptian, ~129-122 million years ago). ~10 m. Built on the "
               "diplodocus (scaled 0.45): its body, legs, whip tail and small long head kept, its NECK cut SHORT (~0.65); along the neck TWO "
               "PARALLEL ROWS OF LONG SPINES (the split neural spines, leaning back, the longest over half a metre; `horn`s), shorter paired "
               "spines on down the back to the hips. Olive; rufous with dark spines, grey with pale spines. Written whole by its script; "
               "nothing patches it after.")
save("dinosaurs/amargasaurus", d)
index("creatures/dinosaurs/amargasaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/amargasaurus"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/amargasaurus", "amargasaurus", sys.argv[sys.argv.index("--shot") + 1], head=((9.3 + D[0]) * S, (5.5 + D[1]) * S, 2.5))
