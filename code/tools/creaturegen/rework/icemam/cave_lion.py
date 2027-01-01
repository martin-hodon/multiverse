# The CAVE LION, Panthera spelaea (2026-12-21): EXTINCT -- Middle to Late Pleistocene Eurasia and Beringia, ~370,000 to
# ~13,000 years ago; a little bigger than a modern lion (~1.2 m at the shoulder). The Ice-Age cave art (Chauvet,
# Lascaux) draws the males WITHOUT a mane (at most a short ruff) and the frozen cubs from Yakutia (Boris, Sparta) had
# a thick pale grey-buff coat with a woolly undercoat; a tufted tail; faint darker bars on the flanks in some art.
# Built from the lion (rig and sculpt, frames/cat) at its size: the mane off (`mane`
# false, its shapes are `when: mane`), the jowls kept, a pale grey-buff coat, faint flank bars painted, the lioness
# variant kept as the cave lioness.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib
from dlib import scale_rig, scale_sculpt

NAME = "cave-lion"
d = load("mammals/lion")
for k in ("_quality", "coats", "_coats"): d.pop(k, None)
# (not rescaled: the lion's frame-built shapes hold expressions of its params, and scale_sculpt left the hind toes behind)
d["name"] = NAME
d["sculpt"].pop("_about", None)
d["params"]["mane"] = False
# faint dark bars across the flanks (behind the shoulder to the haunch)
L = d["legs"]      # (the lion's shape radii are expressions of its params: the bars placed from the rig)
x0, x1 = L["front"][0] - 0.12, L["hind"][0] + 0.12
yt = L["front"][1] + 0.4
for i in range(7):
    t = i / 6; x = x0 + (x1 - x0) * t
    add(d, ilib.paint(f"bar{i}", [round(x, 4), round(yt - 0.12, 4), 0], [0.03, 0.2, 0.6], "@bar", 0.05, rot=[0, 0, -4 + 6 * t]))
c = d["c"] if "c" in d else d["colors"]
c.update({"body": "#c2ad86", "head": "#c4ae88", "leg": "#bba57e", "tail": "#bba57e", "bridge": "#bca682", "pale": "#d8c8a6", "cream": "#e6dcc4",
          "muzzle": "#dcd0b4", "paw": "#c2ad86", "bar": "#b49e78"})
lv = d["variants"]["lioness"]
lv["colors"].update({"body": "#c6b28e", "head": "#c4b08c", "leg": "#bea984", "tail": "#bea984", "bridge": "#beaa86", "paw": "#c6b28e"})
lv["_about"] = "the cave lioness: as the lion's lioness variant (smaller, lighter build, .8), the same pale grey-buff coat"
d["coats"] = [{"name": "grey-buff"}, {"name": "grey-buff"}, {"name": "sandy", "colors": {"body": "#c8a46c", "head": "#c8a66e", "leg": "#c09c64", "tail": "#c09c64", "paw": "#c8a46c"}}]
d["_coats"] = "COATS: pale grey-buff (the Yakutian cubs); sandy"
d["_about"] = ("The CAVE LION, Panthera spelaea (2026-12-21, code/tools/creaturegen/rework/icemam/cave_lion.py): EXTINCT -- Middle to Late "
               "Pleistocene Eurasia and Beringia, ~370,000 to ~13,000 years ago. Built from the lion (at its size; the biggest cave lions were ~10 % larger): "
               "MANELESS (as the cave art at Chauvet and Lascaux draws the males), a pale grey-buff coat (the frozen Yakutian "
               "cubs), faint darker bars on the flanks, the tail tuft kept; variant `lioness`: the cave lioness. Region: none (extinct).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
