# MACRAUCHENIA patachonica (2026-12-21): EXTINCT -- a litoptern (a South American native ungulate) of the late Pleistocene
# pampas and Patagonia, ~2 million to ~10,000 years ago: a camel/llama-like body ~3 m long and ~1.7 m at the shoulder, a
# long neck, long slender legs with THREE-TOED feet, a small head with the nostrils set high and back between the eyes --
# reconstructed with a SHORT TRUNK (or a moose-like snout); short brown hair.
# Built from the llama (rig and sculpt) at 1.6: the fleece taken down to short hair, the ears smaller, a short trunk on
# the muzzle, a third (middle) toe on each foot.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "macrauchenia"
d = load("mammals/llama")
for k in ("variants", "_quality", "coats", "_coats", "extras", "params"): d.pop(k, None)
S0 = 1.6
scale_def(d, S0)
T = d.get("tail")
if isinstance(T, dict) and "path" in T: T["path"] = [[x * S0, y * S0] for x, y in T["path"]]
d["name"] = NAME
d["sculpt"].pop("_about", None)
d["sculpt"].pop("coat", None)
# ---- short hair everywhere (the llama's fleece gone), the body a little deeper
for s in shapes(d):
    if s.get("pat") is not None and s.get("op") != "paint":
        s["pat"] = "agouti"
    if "hair" in s: s["hair"] = min(s["hair"], 0.12)
    if s.get("when"): s.pop("when")
grow(d, "barrel", 1.05, 1.08, 1.08); grow(d, "belly", 1.0, 1.1, 1.05)
ear_fin(d, 0.6, 0.6, 0.6)
# ---- the SHORT TRUNK: off the top of the muzzle, hanging forward and down past the lips
fc = shape(d, "face"); A, B = fc["a"], fc["b"]
ax = ilib.nrm(ilib.sub(B, A))
r0 = fc["rb"]
t0 = [B[0] - ax[0] * 0.02, B[1] + 0.03, 0]
pts = [t0 + [r0 * 0.95], [t0[0] + 0.07, t0[1] - 0.02, 0, r0 * 0.8], [t0[0] + 0.13, t0[1] - 0.08, 0, r0 * 0.66], [t0[0] + 0.16, t0[1] - 0.16, 0, r0 * 0.56],
       [t0[0] + 0.16, t0[1] - 0.22, 0, r0 * 0.5]]
add(d, {"id": "trunk", "type": "tube", "bone": "head", "pts": [[round(v, 4) for v in p] for p in pts], "k": 0.02, "color": "@muzzle", "pat": "agouti"}, after="face")
add(d, {"id": "trunkTip", "type": "ell", "bone": "head", "c": [round(t0[0] + 0.165, 4), round(t0[1] - 0.24, 4), 0], "r": [0.04, 0.025, 0.04], "k": 0.01, "color": "@nose"}, after="trunk")
for q in shapes(d):
    if q["id"] == "nostril": q["c"] = [round(A[0] + 0.03, 4), round(A[1] + 0.07, 4), 0.025]     # (the nostrils high on the face)
# ---- THREE TOES: a middle toe and nail added between the llama's two
for pre, foot in (("", "footFL"), ("h", "footHL")):
    to, ti = shape(d, f"{pre}toeo"), shape(d, f"{pre}toei")
    c = [(to["c"][i] + ti["c"][i]) / 2 for i in range(3)]; c[0] += 0.02
    add(d, {"id": f"{pre}toem", "type": "ell", "bone": foot, "c": [round(v, 4) for v in c], "r": [round(to["r"][0] * 1.15, 4), to["r"][1], to["r"][2]],
            "k": to["k"], "kc": to.get("kc", 0), "color": "@foot", "mirror": True}, after=f"{pre}toei")
    no = shape(d, f"{pre}nailo"); dz = c[2] - no["pts"][0][2]
    add(d, {"id": f"{pre}nailm", "type": "horn", "bone": foot, "pts": [[p[0] + 0.025, p[1], p[2] + dz, p[3] * 1.1] for p in no["pts"]], "color": "@nail",
            "mirror": True, **{k: no[k] for k in ("up", "aspect") if k in no}}, after=f"{pre}toem")

d["c"] = {"body": "#8a6c4c", "muzzle": "#6e5640", "ear": "#7a5e44", "leg": "#7a5e44", "foot": "#3a2e24", "tail": "#7a5e44", "eye": "#1a120c",
          "pad": "#5a4636", "nose": "#2a2018", "nail": "#2e261e", "tuft": "#6a5038", "earIn": "#a08470", "belly": "#a88c6c"}
d["mount"] = {"h": 1.7, "speed": 1.6}
d["coats"] = [{"name": "brown"}, {"name": "brown"},
              {"name": "sandy", "body": "#a88a62", "leg": "#987a56", "ear": "#987a56"},
              {"name": "dark", "body": "#6a5240", "leg": "#5e4838", "ear": "#5e4838", "muzzle": "#4e3e30"}]
d["_coats"] = "COATS: brown; sandy; dark"
d["young"] = {"s": 0.35, "n": 1, "side": 1.3, "hop": 0.03, "name": "macrauchenia calf"}
d["_about"] = ("MACRAUCHENIA patachonica (2026-12-21, code/tools/creaturegen/rework/icemam/macrauchenia.py, ilib.py): EXTINCT -- a litoptern, "
               "one of South America's native hoofed mammals, of the Pleistocene pampas and Patagonia, ~2 million to ~10,000 years ago "
               "(described by Owen from Darwin's Beagle bones); ~3 m long, ~1.7 m at the shoulder. Built from the llama at 1.6: a "
               "camel-like body with a long neck and long slender legs, the fleece taken down to short brown hair, smaller ears, the "
               "nostrils set high on the face and a SHORT TRUNK hanging from the muzzle (the usual reconstruction), and THREE-TOED feet "
               "(a middle toe and nail added). Coats: brown, sandy, dark; young (the calf). Region: none (extinct; South America).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
