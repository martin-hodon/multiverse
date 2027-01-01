# KENTROSAURUS AETHIOPICUS (2026-12-20, rework/mesozoic/kentrosaurus.py) -- the small stegosaur of Tendaguru: ~4.5 m,
# the hips high and the head low as in its big cousin, but its armour its own: PAIRED narrow PLATES over the neck and
# shoulders, passing into tall narrow plate-spikes over the back, then PAIRED LONG SPIKES over the hips and all down the
# tail, longer toward its end (the last pair the longest, pointing back); and a long SPIKE on each SHOULDER pointing
# back and out (the parascapular spine). Built on the stegosaurus (dozen/dlib.py load) at 0.64: its body, legs, head and
# its front plates (made pairs, narrower) kept; the rest of the armour new (`horn`s rooted on the back by rays through
# the body field, prehistoric/probe.mjs). Writes assets/creatures/dinosaurs/kentrosaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 0.64
d = load("dinosaurs/stegosaurus")
d["name"] = "kentrosaurus"
JT = [("body3", 0.6017), ("body2", 0.2383), ("body", -0.5), ("tail", -1.3), ("tail1", -1.765), ("tail2", -2.2271), ("tail3", -2.6837),
      ("tail4", -3.132), ("tail5", -3.5693), ("tail6", -3.9929)]
def bone_at(x):
    """the bone whose stretch holds x: the trunk's three, or the tail link whose joint is the last at or in front of x"""
    if x >= 0.6017: return "body3"
    if x >= 0.2383: return "body2"
    if x >= -1.3: return "body"
    return min((jx, n) for n, jx in JT if jx >= x)[1]
# ---- 1. the armour cleared behind the shoulders; the front plates made PAIRS, narrower and a little smaller
drop(d, r"^plate([6-9]|1\d)$", r"^spike\d$", r"^spikeBase\d$")
for i in range(6):
    q = shape(d, f"plate{i}")
    z0 = abs(q["root"][0][2])
    rc = [sum(p[k] for p in q["root"]) / len(q["root"]) for k in range(3)]
    f_along, f_up = 0.72, (0.9 if i < 3 else 1.05)
    def sq(p):
        x = rc[0] + (p[0] - rc[0]) * f_along; y = rc[1] + (p[1] - rc[1]) * f_up
        return [x, y, abs(p[2])] + list(p[3:])
    q["root"] = [sq(p) for p in q["root"]]; q["edge"] = [sq(p) for p in q["edge"]]
    q["mirror"] = True
    if "frame" in q: q["frame"]["o"][2] = abs(q["frame"]["o"][2]); q["frame"]["u"][2] = abs(q["frame"]["u"][2])
# ---- 2. the spikes: roots found where rays straight down meet the back, a little off the midline
tmp = json.loads(json.dumps(d))
XS = [0.15, -0.25, -0.65, -1.05, -1.5, -1.95, -2.4, -2.85, -3.3, -3.72]
ZS = 0.09
hits = back_line(tmp, XS, z=ZS, top=4.0, bottom=0.6)
# (two narrow plate-spikes over the back, then true spikes)
LEN = [0.42, 0.5, 0.55, 0.6, 0.66, 0.72, 0.8, 0.9, 1.0, 1.12]
TILT = [12, 18, 26, 32, 40, 48, 56, 63, 70, 76]        # (degrees back from upright)
OUT = [14, 16, 20, 24, 28, 30, 32, 34, 34, 34]          # (degrees out from the vertical plane)
RB = [0.1, 0.1, 0.095, 0.095, 0.09, 0.085, 0.08, 0.072, 0.065, 0.06]
armour = []
for i, (x, h) in enumerate(zip(XS, hits)):
    if h is None: print("no back at", x); continue
    t, o = math.radians(TILT[i]), math.radians(OUT[i])
    dv = [-math.sin(t) * math.cos(o), math.cos(t) * math.cos(o), math.sin(o)]
    root = [h[0] - dv[0] * 0.05, h[1] - 0.06, h[2]]
    L = LEN[i]; pts = []
    for k in range(6):
        u = k / 5
        bend = 0.06 * L * 4 * u * (1 - u)   # (a slight backward sweep: the spike curves rearward)
        p = [root[0] + dv[0] * L * u - bend, root[1] + dv[1] * L * u, root[2] + dv[2] * L * u]
        pts.append([round(v, 4) for v in p] + [round(RB[i] * (1 - u) ** 0.9, 4) if k < 5 else 0.0])
    kind = "plateSpike" if i < 2 else "spike"
    q = {"id": f"{kind}{i}", "type": "horn", "bone": bone_at(h[0]), "pts": pts, "color": "@spikeBase", "tip": "@spike", "tipAt": 0.25, "mirror": True,
         "fair": {"r": 0.03, "skin": 0.3}}
    if i < 2: q.update({"aspect": 0.45, "up": [0, 0, 1]})   # (flattened side to side: a narrow plate drawn out to a point)
    armour.append(q)
# the SHOULDER spike: rooted on the side over the shoulder blade, pointing back, out and a little up
sh = probe_rays(tmp, [[[0.86, 1.62, 1.6], [0.86, 1.62, 0.0]]])[0]
dv = [-0.82, 0.12, 0.56]; Ld = math.sqrt(sum(v * v for v in dv)); dv = [v / Ld for v in dv]
root = [sh[0] - dv[0] * 0.08, sh[1], sh[2] - dv[2] * 0.08]; L = 1.15
pts = [[round(root[0] + dv[0] * L * k / 6 - 0.04 * L * 4 * (k / 6) * (1 - k / 6), 4), round(root[1] + dv[1] * L * k / 6 + 0.05 * L * 4 * (k / 6) * (1 - k / 6), 4),
        round(root[2] + dv[2] * L * k / 6, 4), round(0.11 * (1 - k / 6) ** 0.85, 4) if k < 6 else 0.0] for k in range(7)]
armour.append({"id": "shoulderSpike", "type": "horn", "bone": "legFLu", "pts": pts, "color": "@spikeBase", "tip": "@spike", "tipAt": 0.25, "mirror": True, "fair": {"r": 0.035, "skin": 0.3}})
d["sculpt"]["shape"] += armour
# ---- 3. life size, colours, coats
scale_def(d, S)
d["young"] = {"s": 0.35, "n": 1, "side": 1.4, "hop": 0.02, "name": "kentrosaurus juvenile"}
recolor(d, body="#7c7650", front="#7a744e", neck="#807a54", head="#807a54", leg="#6a6444", foot="#403c2c", tail="#78724c", back="#5a5436", belly="#c4b88c",
        plate="#8a5a36", plateRim="#5a3a24", spike="#e0d4b4", spikeBase="#6a6044")
d["coats"] = [{"name": "olive-tan"}, {"name": "olive-tan"},
              {"name": "rust-banded", "body": "#8a6a48", "front": "#86664a", "neck": "#8a6c4a", "head": "#8a6c4a", "leg": "#74583c", "tail": "#86664a", "back": "#5e432c", "belly": "#d2c0a0", "plate": "#a4442a", "plateRim": "#6a2a1a", "spikeBase": "#6a4a30"},
              {"name": "grey-green", "body": "#666e58", "front": "#646c56", "neck": "#6a725c", "head": "#6a725c", "leg": "#5a6250", "tail": "#646c56", "back": "#464e3c", "belly": "#b8bca0", "plate": "#4e5a44", "plateRim": "#30382a", "spikeBase": "#4e5444"}]
d["_about"] = ("KENTROSAURUS AETHIOPICUS (2026-12-20, code/tools/creaturegen/rework/mesozoic/kentrosaurus.py) -- EXTINCT: a small stegosaur of the Late "
               "Jurassic Tendaguru beds of Tanzania (Kimmeridgian-Tithonian, ~155-150 million years ago). ~4.5 m: the stegosaurus's body, legs and "
               "head at 0.64 (hips high, the head low). Its own armour: PAIRED narrow PLATES over the neck and shoulders (the stegosaurus's first six "
               "`fin` plates made mirrored pairs, narrower), two pairs of flattened plate-spikes over the back, then EIGHT PAIRS OF LONG SPIKES over "
               "the hips and all down the tail, longer and swept further back toward its end (`horn`s rooted on the back by rays through the body "
               "field, each riding the bone under it); a long SPIKE on each SHOULDER pointing back and out. Olive-tan, pale spikes; rust-banded and "
               "grey-green coats; a juvenile. Written whole by its script; nothing patches it after.")
save("dinosaurs/kentrosaurus", d)
index("creatures/dinosaurs/kentrosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/kentrosaurus"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/kentrosaurus", "kentrosaurus", sys.argv[sys.argv.index("--shot") + 1], head=(2.35 * S, 1.22 * S, 0.7))
