# PSITTACOSAURUS MONGOLIENSIS (2026-12-21, rework/extinct2/psittacosaurus.py) -- the "parrot lizard", the best-known
# small early ceratopsian of the Early Cretaceous of Asia (Mongolia, China; Jehol): ~1.8 m, ~20 kg, more species and
# more skeletons than almost any dinosaur. NO FRILL and no nose horn: a SHORT, HIGH, BOXY HEAD with a deep hooked PARROT
# BEAK and a HORN-LIKE CHEEK BOSS (the jugal horn) sticking out sideways under each eye; it walked on its HIND LEGS as
# an adult (on all fours as a hatchling: the notes, "small, bipedal + quadrupedal"), short arms with grasping hands, a
# deep gut; a row of long BRISTLES along the top of the tail (the Senckenberg specimen keeps them, and its skin's
# countershading). Built on the pachycephalosaurus (dozen/dlib.py load) -- a small bipedal ornithischian of the same
# build -- its dome, knobs and spikes dropped, the head made high and short with the beak and cheek horns, the tail's
# bristles added as strands; scaled 0.42. Writes assets/creatures/dinosaurs/psittacosaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *
mlib.SHOTS = "/home/martin/store/apps/multiverse/temp/shots/extinct3"

S = 0.42
d = load("dinosaurs/pachycephalosaurus")
d["name"] = "psittacosaurus"
drop(d, r"^(dome|forehead|domeRim|shelf|knob\d|spike\d|nasalKnob\d|browKnob\d|beak)$")
d["extras"] = [e for e in d["extras"] if e.get("id") not in ("brow",)]
sc = {"pat": "scales", "frame": {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.3}}
# ---- 1. the HEAD: high and short -- a rounded skull roof, a tall short snout, a deep hooked PARROT BEAK, cheek horns
cr = shape(d, "cranium"); cx, cy = cr["c"][:2]
grow(d, "cranium", 0.95, 1.15, 0.95); move(d, "cranium", 0, 0.02, 0)
grow(d, "snout", 0.62, 1.7, 1.05); move(d, "snout", -0.06, 0.04, 0)
grow(d, "muzzle", 0.8, 1.2, 0.9); move(d, "muzzle", -0.11, 0.02, 0)
grow(d, "jaw", 0.8, 1.5, 1.0); move(d, "jaw", -0.05, -0.01, 0); grow(d, "jawPale", 0.8, 1.3, 1.0); move(d, "jawPale", -0.05, -0.01, 0)
move(d, "predentary", -0.1, 0.0, 0); grow(d, "predentary", 1.4, 1.5, 1.2)
move(d, "nostril", -0.07, 0.08, 0)
BX, BY = cx + 0.2, cy - 0.045           # (the beak's root, in front of the snout)
d["sculpt"]["shape"] += [
    r4({"id": "roof", "type": "ell", "bone": "head", "c": [cx + 0.03, cy + 0.08, 0], "r": [0.15, 0.09, 0.11], "k": 0.04, "color": "@head", **sc}),
    r4({"id": "rostral", "type": "horn", "bone": "head", "color": "@beak", "aspect": 0.7, "up": [0.4, 0.9, 0],
        "pts": [[BX - 0.03, BY + 0.03, 0, 0.075], [BX + 0.02, BY + 0.025, 0, 0.075], [BX + 0.07, BY - 0.01, 0, 0.06], [BX + 0.1, BY - 0.065, 0, 0.035], [BX + 0.1, BY - 0.12, 0, 0.0]]}),
    r4({"id": "jugalHorn", "type": "horn", "bone": "head", "color": "@horn", "mirror": True,
        "pts": [[cx + 0.06, cy - 0.06, 0.07, 0.04], [cx + 0.06, cy - 0.07, 0.1, 0.04], [cx + 0.055, cy - 0.1, 0.16, 0.026], [cx + 0.05, cy - 0.12, 0.22, 0.0]]}),
    r4({"id": "jugalBoss", "type": "ell", "bone": "head", "c": [cx + 0.06, cy - 0.06, 0.09], "r": [0.06, 0.05, 0.035], "k": 0.03, "color": "@head", "mirror": True, **sc}),
]
for k in ("cheek", "lidUp", "lidLo"):
    if has(d, k): move(d, k, 0, 0.01, 0)
# ---- 2. the TAIL'S BRISTLES: a row of long thin quills along the top of the tail root, leaning back (strands)
tmpd = json.loads(json.dumps(d))
xs = [-0.25 - 0.075 * i for i in range(16)]
top = back_line(tmpd, xs, top=4.0, bottom=0.8)
for i, p in enumerate(top):
    t = i / (len(top) - 1); L = 0.18 + 0.28 * math.sin(math.pi * min(1, t * 1.15)) ** 0.7
    a = math.radians(58 + 10 * t); z = 0.012 * (1 if i % 2 else -1)
    b = [p[0] + 0.01, p[1] - 0.03, z]
    pts = [[b[0] + math.cos(a) * -s * L, b[1] + math.sin(a) * s * L, z * (1 + s), 0.009 * (1 - s) ** 0.8 if s < 1 else 0.0] for s in (0.0, 0.12, 0.4, 0.7, 1.0)]
    d["sculpt"]["shape"].append(r4({"id": f"bristle{i}", "type": "horn", "bone": "tail", "pts": pts, "color": "@bristle", "tip": "@bristleTip", "tipAt": 0.5,
                                    "strand": True, "n": 3, "sides": 4}))
# ---- 3. a little lighter in front: arms a touch shorter and slimmer; a longer tail held level
for i in ("arm", "fore"):
    if has(d, i): q = shape(d, i); q["ra"] = round(q["ra"] * 0.9, 4); q["rb"] = round(q["rb"] * 0.9, 4)
# ---- 4. scale, colours, coats (countershaded, as the Senckenberg specimen's skin)
scale_def(d, S)
d.pop("mount", None)
recolor(d, body="#7a6248", front="#7a6248", neck="#7a6248", head="#7e664a", muzzle="#8a7054", leg="#6e5840", foot="#3e3428", tail="#7a6248",
        back="#4e3c2a", flank="#8e7656", belly="#e0d2b4", lip="#8a7258", beak="#2a2420", horn="#3e3226", bristle="#5a4630", bristleTip="#c8b088",
        eye="#2a1e14")
d["coats"] = [{"name": "brown, countershaded"}, {"name": "brown, countershaded"},
              {"name": "olive, banded tail", "body": "#6a6a48", "front": "#6a6a48", "neck": "#6a6a48", "head": "#6e6e4a", "muzzle": "#7a7a56", "leg": "#5c5c40",
               "tail": "#6a6a48", "back": "#44442e", "flank": "#7c7c58", "belly": "#d8d4b0", "bristle": "#3a3a26", "bristleTip": "#b0aa7a"},
              {"name": "sandy, dark bristles", "body": "#a08a64", "front": "#a08a64", "neck": "#a08a64", "head": "#a48e68", "muzzle": "#b09a74", "leg": "#8e7a58",
               "tail": "#a08a64", "back": "#6e5a40", "flank": "#b09a72", "belly": "#ece2c8", "bristle": "#2e2418", "bristleTip": "#5a4830"}]
d["_about"] = ("PSITTACOSAURUS MONGOLIENSIS (2026-12-21, code/tools/creaturegen/rework/extinct2/psittacosaurus.py) -- EXTINCT: a small early "
               "ceratopsian of the Early Cretaceous of Asia (Aptian-Albian, ~125-100 million years ago; Mongolia and China, the Jehol beds; "
               "Leptoceratops is a later cousin). ~1.8 m, ~20 kg. Built on the pachycephalosaurus (a small bipedal ornithischian), scaled "
               "0.42: its dome, knobs and spikes dropped; NO FRILL, no nose horn -- a SHORT HIGH BOXY HEAD with a deep hooked PARROT BEAK "
               "(a `horn`) and a horn-like CHEEK BOSS (the jugal horn) out sideways under each eye; walking on its HIND LEGS (adults; "
               "hatchlings went on all fours), short grasping arms, a deep gut; a row of long BRISTLES along the top of the tail root "
               "(strands; the Senckenberg specimen keeps them and its skin's countershading). Brown countershaded; olive and sandy coats. "
               "Region: none (extinct; Asia). Written whole by its script; nothing patches it after.")
save("dinosaurs/psittacosaurus", d)
index("creatures/dinosaurs/psittacosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/psittacosaurus"])
tris("creatures/dinosaurs/psittacosaurus")
if "--shot" in sys.argv: shot("creatures/dinosaurs/psittacosaurus", "psittacosaurus", sys.argv[sys.argv.index("--shot") + 1], head=((cx + 0.06) * S, (cy - 0.02) * S, 0.3))
