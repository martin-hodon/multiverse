# THE FOSSA (Cryptoprocta ferox; 2026-12-21, rework/living3/fossa.py), reshaped from the puma (carn/puma.py's JSON; its
# rig and sculpt; carn/clib.py). Madagascar's top predator, a euplerid (mongoose kin) built like a small cat: NOT a puma
# -- LOW and LONG (75 cm head-body on short legs, 37 cm at the shoulder, the back level), a TAIL nearly as long as the
# body (70 cm), thick and even, carried low; a small round head with a SHORT muzzle, big-ish ROUNDED ears, large eyes;
# SEMI-PLANTIGRADE feet (the heel near the ground: the hind feet long, flat); short, dense UNIFORM reddish-brown coat, a
# shade paler and greyer below, no marks. Coats: red-brown, dark (the darker older male), pale.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import *                     # noqa: F401,F403
import l3lib

d = load("mammals/puma")
d["name"] = "fossa"
d.pop("variants", None)
F = 0.62
scale_rig(d, F); scale_sculpt(d["sculpt"], F); d["params"]["s"] *= F; d["headScale"] = d.get("headScale", 1)
# ---- LOW and LONG: the legs much shorter, the trunk longer
lift(d, -0.05, -0.06)
shorten(d, 1.16)
for s in shapes(d):
    if region(s) in ("fore", "hind"):
        if s.get("type") == "cone": s["ra"] *= 1.08; s["rb"] *= 1.08
        if s.get("type") == "tube": s["pts"] = [p[:3] + [p[3] * 1.08] for p in s["pts"]]
# the hind feet SEMI-PLANTIGRADE: the hind paw stretched back along the ground (a longer flat sole toward the heel)
# (round 2: the long flat SOLE from the toes back under the hock -- the heel nearly down -- and a heel pad; the fore paw
#  longer too, a plantigrade-ish wrist)
grow(d, "hpaw", 1.25, 0.9, 0.92); move(d, "hpaw", 0.004, -0.002, 0)
hk = shape(d, "hock")
add(d, {"id": "hsole", "type": "ell", "bone": "footHL", "c": [hk["b"][0] - 0.012, 0.016, hk["b"][2]], "r": [0.05, 0.015, 0.02],
        "k": 0.012, "color": "@leg", "mirror": True})
add(d, {"id": "heel", "type": "cone", "bone": "legHLl", "a": [hk["a"][0] + (hk["b"][0] - hk["a"][0]) * 0.45, hk["a"][1] + (hk["b"][1] - hk["a"][1]) * 0.45, hk["b"][2]],
        "b": [hk["b"][0] - 0.05, 0.02, hk["b"][2]], "ra": 0.015, "rb": 0.014, "k": 0.012, "color": "@leg", "mirror": True})
grow(d, "paw", 1.22, 0.95, 0.95); move(d, "paw", 0.006, 0, 0)
# ---- the HEAD: round, the muzzle SHORT and blunt, the ears bigger and ROUNDED
# (round 2: less puma -- the head SMALLER and NARROWER, the muzzle LONGER and slimmer, the cheeks and jowls slight)
head_scale(d, 0.86, fv=[0.9, 0.86, 0.76])
snout(d, 1.22, fy=0.9, fz=0.82)
grow(d, "skull", 1.0, 1.0, 0.96)
grow(d, "cheek", 0.9, 0.85, 0.8); grow(d, "jowl", 0.9, 0.85, 0.82); grow(d, "neck", 1.0, 0.8, 0.78); grow(d, "throat", 1.0, 0.8, 0.8)
for s in shapes(d):
    if s.get("id") == "ear":
        c0 = [sum(p[i] for p in s["root"]) / len(s["root"]) for i in range(3)]
        map_shape(s, lambda p: [c0[0] + (p[0] - c0[0]) * 1.85, c0[1] + (p[1] - c0[1]) * 1.35, c0[2] + (p[2] - c0[2]) * 1.85], 1.5)
        s["color"] = "@body"; s["inner"] = "@pale"; s["rimColor"] = "@back"
        # (2026-12-21 polish: seen edge-on from a three-quarter view the thin fin read as a spike -- now a thicker, deeper
        #  cupped shell, turned to face more forward, so from a three-quarter view the far ear still shows its round back)
        s["thick"] = 0.0042; s["slope"] = 0.6; s["cup"] = 0.9
        f_ = s["face"]; f_ = [f_[0], f_[1] * 0.6, f_[2] * 0.45]; n_ = math.sqrt(sum(v * v for v in f_)); s["face"] = [round(v / n_, 4) for v in f_]
drop(d, "^moustache$"); drop(d, "^lipDark$"); drop(d, "^eyePale$")
for i in ("muzzle", "pad", "chin"): over(d, i, color="@muzzle")
# ---- (2026-12-21 polish) the NECK and SHOULDERS: they read heavy and puma-like -- the neck now LONGER (the head carried
#      5 cm further forward and 3 cm higher, the neck's shapes stretched along with it) and SLIMMER, the withers and
#      shoulder blades LOWER and narrower, the chest a little shallower: a slender, low, mongoose-like forequarter
HDX, HDY = 0.05, 0.03
n0, n1 = d["neck"][0], d["neck"][3]
def neck_P(p):
    t = min(1.0, max(0.0, (p[0] - n0) / (n1 - n0)))
    return [p[0] + HDX * t, p[1] + HDY * t, p[2]]
for s in shapes(d):
    if region(s) == "head": map_shape(s, lambda p: [p[0] + HDX, p[1] + HDY, p[2]])
    elif region(s) == "neck": map_shape(s, neck_P)
e_ = d["sculpt"]["eyes"]
for k in ("at", "from"): e_[k] = [e_[k][0] + HDX, e_[k][1] + HDY, e_[k][2]]
d["neck"][3] += HDX; d["neck"][4] += HDY
for k, idx in (("head", [0]), ("muzzle", [0]), ("nose", [0]), ("ears", [0, 3]), ("eyes", [0])):
    for i in idx: d[k][i] += HDX; d[k][i + 1] += HDY
grow(d, "neck", 1.25, 0.8, 0.8); grow(d, "throat", 1.2, 0.85, 0.82)
d["neck"][6] *= 0.85; d["neck"][7] *= 0.85
grow(d, "withers", 1.0, 0.8, 0.85); move(d, "withers", 0, -0.016, 0)
grow(d, "scapula", 0.9, 0.85, 0.8); move(d, "scapula", 0, -0.012, -0.004)
grow(d, "chest", 1.0, 0.94, 0.92)
# ---- the TAIL: as long as the body, thick and EVEN (no taper to speak of), low, the end lifted a little; one colour
root = [d["rear"][0] - d["rear"][3] * 0.95, d["rear"][1] + 0.015]
tail_arc(d, root, 0.55, -0.55, -1.85, 0.026, 0.024, n=6, sway=16, speed=0.6)
tail_sweep(d, lambda t: 0.027 - 0.004 * t - 0.012 * max(0.0, t - 0.92) / 0.08, m=16, k=0.016, kc=0.006, hair=1, color="@tail", bands=[[0.9, 1.0, "@back"]])

d["colors"] = {"body": "#8c5a38", "muzzle": "#a08068", "ear": "#6a4630", "earBack": "#6a4630", "leg": "#7c5034", "eye": "#a07a3a",
               "nose": "#3a2a24", "back": "#764a2e", "tuft": "#8c5a38", "tail": "#80522f", "tip": "#5a3a24", "white": "#b8987a",
               "cream": "#b49678", "pale": "#a88868", "black": "#2a1e16", "tear": "#5a4030"}
d["coats"] = [{"name": "red-brown"}, {"name": "red-brown"},
              {"name": "dark", "body": "#6a4630", "back": "#583a26", "leg": "#5e3e2a", "tail": "#604028", "tuft": "#6a4630", "muzzle": "#8a6c58"},
              {"name": "pale", "body": "#a07450", "back": "#8a6242", "leg": "#946a48", "tail": "#966a46", "tuft": "#a07450", "white": "#c8ac90"}]
d["_about"] = ("THE FOSSA (Cryptoprocta ferox; 2026-12-21, code/tools/creaturegen/rework/living3/fossa.py): built from the puma at .62 and "
               "reshaped with carn/clib.py -- Madagascar's euplerid predator, built like a small cat but LOW and LONG: 75 cm head-body "
               "on short legs (37 cm at the shoulder), the back level; a tail nearly as long as the body (70 cm), thick and even, carried "
               "low; a small round head with a SHORT blunt muzzle, big rounded ears; the hind feet long and flat (semi-plantigrade); "
               "short dense UNIFORM reddish-brown, paler below. Coats: red-brown, dark, pale. Written whole by its script.")
PATH = "mammals/fossa"
save(PATH, d)
l3lib.index("creatures/" + PATH, "creatures/mammals/")
l3lib.check("creatures/" + PATH)
if "--shot" in sys.argv:
    e = d["sculpt"]["eyes"]["at"]
    l3lib.face("creatures/" + PATH, "fossa", e[0] + 0.03, e[1], 0.32, views="side,q")
