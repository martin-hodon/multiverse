# The QUAGGA, Equus quagga quagga (2026-12-21): EXTINCT -- a southern subspecies of the plains zebra, the Karoo and the
# southern Free State of South Africa; hunted out in the wild by the 1870s, the last one died in Amsterdam's Artis zoo
# on 12 August 1883 (DNA, 1984: a plains zebra). STRIPED ONLY IN FRONT -- bold brown-and-buff bands on the head and
# neck, fading over the shoulder and along the barrel -- the rest a plain warm BROWN, the belly and the LEGS WHITISH,
# no leg rings, a dark dorsal line; a short upright banded mane.
# Built from the zebra (frames/horse, its `bands` pattern): the bands taken off every shape behind the barrel and off
# the legs, the band colours turned brown and buff, the body brown, the belly and legs off-white.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "quagga"
d = load("mammals/zebra")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
d["name"] = NAME
d["sculpt"].pop("_about", None)
REAR = ("loin", "croup", "haunch", "buttock", "dock", "thigh", "stifle", "gaskin", "hamstring", "ham", "hock", "hockPt", "hcannon", "htendon",
        "hfetlock", "tailDock", "knee", "cannon", "tendon", "fetlock", "belly", "forearm", "elbow")
for s in shapes(d):
    base = s["id"][:-1] if s["id"].endswith("P") else s["id"]
    if base in REAR and s.get("pat") == "bands":
        s.pop("pat", None)
        if isinstance(s.get("color"), list): s["color"] = "@leg"
        if base == "belly": s["color"] = "@belly"
# (the forearm and elbow plain too: no leg stripes; the upper arm keeps its bands)
d["patOn"] = [p for p in d.get("patOn", []) if p != "leg"]
add(d, ilib.paint("dorsal", [-0.15, 1.3, 0], [0.85, 0.14, 0.035], "@line", 0.03))
c = d["c"] if "c" in d else d["colors"]
c.update({"body": "#8c6c4a", "leg": "#e0d8c6", "sock": "#e0d8c6", "tail": "#8c6c4a", "belly": "#d6ccb4", "zbWW": "#c4a880", "zbWD": "#c4a880",
          "zbDW": "#4e3a28", "zbDD": "#4e3a28", "mane": "#3a2a1e", "ear": "#b49a76", "earIn": "#d8ccb4", "line": "#4a3424", "tuft": "#3a2a1e"})
d["coats"] = [{"name": "quagga"}, {"name": "quagga"}, {"name": "darker", "colors": {"body": "#76583c", "zbDW": "#3e2c1e", "zbDD": "#3e2c1e"}}]
d["_coats"] = "COATS: brown behind, banded brown-and-buff in front, legs whitish (the Artis mare's photographs); darker"
d["_about"] = ("The QUAGGA, Equus quagga quagga (2026-12-21, code/tools/creaturegen/rework/icemam/quagga.py): EXTINCT -- the Karoo and "
               "southern Free State of South Africa; gone from the wild by the 1870s, the last died at Artis zoo, Amsterdam, on 12 "
               "August 1883 (a plains-zebra subspecies, as its DNA showed in 1984). Built from the zebra: STRIPED ONLY IN FRONT -- "
               "the bands (brown and buff) kept on the head, neck, shoulder and barrel, taken off the hindquarters and the legs; "
               "the rest plain warm BROWN, the belly and LEGS WHITISH, a dark dorsal line, the short banded mane. Region: none (extinct).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
