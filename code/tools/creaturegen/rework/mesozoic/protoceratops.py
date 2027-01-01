# PROTOCERATOPS ANDREWSI (2026-12-21, rework/mesozoic/protoceratops.py) -- the sheep-sized early ceratopsian of the
# Gobi (the "fighting dinosaurs" with Velociraptor): ~1.8 m, a big head with a deep PARROT BEAK, a broad FRILL with two
# windows and NO HORNS (a low bump on the nose, small cheek bosses), a stocky body, a tall-sided tail. Built on the
# diabloceratops (dozen/dlib.py load): its horns, hooks and spikes dropped, the head made bigger, the beak deepened, a
# low crest along the tail (mlib.py sail_fin), scaled 0.36. Writes assets/creatures/dinosaurs/protoceratops.json whole.
import sys, os, math, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 0.36
d = load("dinosaurs/diabloceratops")
d["name"] = "protoceratops"
# ---- 1. no horns: the brow horns, the nose horn, the frill's hooks and spikes, the jugal horn tips dropped
drop(d, r"^(browHorn|hornRoot|noseHorn|kTipEpijugal|hook\d|spikeP\d)$")
d["extras"] = [x for x in d["extras"] if (x.get("id") or x.get("raw", {}).get("id")) not in ("noseHorn", "brow") and not str(x.get("id", "")).startswith("spike")]
grow(d, "noseRoot", 1.1, 0.9, 0.9)
# ---- 2. a bigger head (1.25x about the neck's end), the beak deeper and hooked, the frill broader and set up-back
HJ = [1.375, 1.06]
F = 1.25
def hs(p): return [HJ[0] + (p[0] - HJ[0]) * F, HJ[1] + (p[1] - HJ[1]) * F, p[2] * F] + list(p[3:4] and [p[3] * F] or [])
for q in [q for q in shapes(d) if q.get("bone") == "head"]:
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list): q[k] = hs(q[k])[:3]
    if "pts" in q: q["pts"] = [hs(p) for p in q["pts"]]
    if isinstance(q.get("r"), list): q["r"] = [v * F for v in q["r"]]
    elif isinstance(q.get("r"), (int, float)): q["r"] *= F
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = hs(e[k])[:3]
e["r"] *= F * 1.15
grow(d, "rostralKeel", 1.15, 1.35, 1.2); move(d, "rostralKeel", 0.02, -0.03, 0)
grow(d, "predentary", 1.2); grow(d, "jaw", 1.05, 1.2, 1.0)
# (the frill: a broad fan laid back over the neck, not a tall blade -- its plates tilted further back and less tall)
FR = r"^(frill|frillIn|fenestra|frillRoot|frillBase|parietalBar|frillRim)$"
fc = shape(d, "frillBase")["c"]
for q in [shapes(d)[i] for i, q in enumerate(shapes(d)) if re.search(FR, q["id"])]:
    a = math.radians(14); ca, sa = math.cos(a), math.sin(a)
    def rt(p):
        x, y = p[0] - fc[0], p[1] - fc[1]
        return [fc[0] + (x * ca - y * sa) * 0.92, fc[1] + (x * sa + y * ca) * 0.85] + list(p[2:])   # (turned 14 deg back, as the plates' rot)
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list): q[k] = rt(q[k])
    if "pts" in q: q["pts"] = [rt(p) for p in q["pts"]]
    if isinstance(q.get("rot"), list): q["rot"] = [q["rot"][0], q["rot"][1], q["rot"][2] + 14]
    if isinstance(q.get("r"), list) and q["id"] in ("frill", "frillIn", "fenestra"): q["r"] = [q["r"][0] * 1.5, q["r"][1] * 0.88, q["r"][2] * 1.2]
# (the cheek bosses small and skin-coloured)
for i in ("epijugal",): shape(d, i)["color"] = "@head"; grow(d, i, 0.8)
# ---- 3. a stocky little body; a tall-sided tail with a low crest along its top
for i, f in (("barrel", (1.0, 1.08, 1.08)), ("belly", (1.0, 1.15, 1.08))): grow(d, i, *f)
tt = shape(d, "tailTop"); tt["pts"] = [p[:3] + [p[3] * 1.15] for p in tt["pts"]]
xs = [-0.95, -1.15, -1.35, -1.55, -1.75]
top = back_line(d, xs, exclude=["tailBelly"])
top = [p for p in top if p]
d["sculpt"]["shape"].append(sail_fin("tailCrest", [[p[0], p[1] - 0.03, 0.0] for p in top], [0.0, 0.12, 0.13, 0.08, 0.0][:len(top)], bone="tail",
                                     color="@back", thick=0.05, slope=0.35, fair=0.03, lean=0.25, pat="scales"))
# ---- 4. colours, coats, size
recolor(d, body="#8a7a5a", front="#8a7a5a", neck="#8a7a5a", head="#8c7c5c", cheek="#86765a", leg="#6e6248", tail="#8a7a5a", back="#5e5240", belly="#cfc2a0",
        frill="#8c4a30", frillIn="#a86a44", beak="#2c2620")
d["coats"] = [{"name": "sand"}, {"name": "sand"},
              {"name": "grey-brown, blue frill", "body": "#6e665a", "front": "#6e665a", "neck": "#6e665a", "head": "#706858", "leg": "#585246", "tail": "#6e665a", "back": "#4a4438", "belly": "#c0b8a4", "frill": "#3e5a6e", "frillIn": "#6a8494"},
              {"name": "rust, barred", "body": "#8a5e3e", "front": "#8a5e3e", "neck": "#8a5e3e", "head": "#8c6040", "leg": "#6a4a30", "tail": "#8a5e3e", "back": "#5a3a24", "belly": "#d0b08a", "frill": "#c8a06a", "frillIn": "#e0c08a"}]
d.pop("young", None)
scale_def(d, S)
d["mount"] = None; d.pop("mount")
d["_about"] = ("PROTOCERATOPS ANDREWSI (2026-12-21, code/tools/creaturegen/rework/mesozoic/protoceratops.py) -- EXTINCT: a small early ceratopsian of the "
               "Late Cretaceous Gobi of Mongolia and China (Djadokhta Formation, Campanian, ~75-71 million years ago; found locked in combat with "
               "Velociraptor). Sheep-sized: ~1.8 m long, ~0.6 m at the hips. Built on the diabloceratops (scaled 0.36): every horn dropped (a low "
               "nasal bump and small cheek bosses left), the head 1.25x with a deep hooked PARROT BEAK and a broad windowed FRILL without spikes, "
               "a stocky body, a tall tail with a low crest (`fin`). Sand with a rust frill; grey-brown blue-frilled and rust barred coats. "
               "Written whole by its script; nothing patches it after.")
save("dinosaurs/protoceratops", d)
index("creatures/dinosaurs/protoceratops", "creatures/dinosaurs/")
check(["creatures/dinosaurs/protoceratops"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/protoceratops", "protoceratops", sys.argv[sys.argv.index("--shot") + 1], head=(1.8 * S, 1.15 * S, 0.9))
