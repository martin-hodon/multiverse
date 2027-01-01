# ANDREWSARCHUS mongoliensis (2026-12-21): EXTINCT -- a mesonychian-like ungulate (most likely near the entelodonts and
# hippos) of the middle Eocene of Inner Mongolia, ~45-36 million years ago; known from one HUGE SKULL, 83 cm long: long
# and low, broad behind, heavy jaws with big canines. Reconstructed on a wolf/bear-like body, ~1.8 m at the shoulder,
# ~3.5 m long, with blunt hoof-like toes (no claws); coat unknown (here a dark grey-brown, paler below).
# Built from the grey wolf (rig and sculpt) at 2.0: the body and legs thickened (bear-like), the HEAD 1.55x with the
# muzzle drawn out 1.35x and deepened, canines added, the toes blunt and dark (hoof-like), the tail shorter.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "andrewsarchus"
d = load("mammals/wolf")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
S0 = 2.0
scale_def(d, S0)
T = d.get("tail")
if isinstance(T, dict) and "path" in T: T["path"] = [[x * S0, y * S0] for x, y in T["path"]]
d["name"] = NAME
d["sculpt"].pop("_about", None)
drop(d, "ruffC", "ruffP0", "ruffP1", "saddle", "nape", "foreLine", "whiskers")
lift(d, 0.3, 0.28)
# ---- a heavier, bear-like build: the trunk and legs thickened
for i in ("chest", "belly", "rump", "loin", "barrel", "withers"):
    if any(s["id"] == i for s in shapes(d)): grow(d, i, 1.05, 1.12, 1.2)
for s in shapes(d):
    if ilib.part_of(s) in ("fore", "hind"):
        if s.get("type") == "cone": s["ra"] = round(s["ra"] * 1.3, 4); s["rb"] = round(s["rb"] * 1.3, 4)
        elif s.get("type") == "ell" and not s["id"].startswith(("toe", "htoe")): s["r"] = [round(v * 1.2, 4) for v in s["r"]]
# ---- the HUGE HEAD: long and low, broad behind, deep jaws
head_scale(d, 1.55)
snout(d, 1.35, fy=1.15)
grow(d, "cranium", 1.05, 0.8, 0.82); grow(d, "forehead", 1.0, 0.8, 0.85)
grow(d, "nose", 0.75, 0.8, 0.75)
for i in ("snoutU", "jaw"):
    s_ = shape(d, i); s_["ra"] = round(s_["ra"] * 1.3, 4); s_["rb"] = round(s_["rb"] * 1.35, 4)
grow(d, "muzzle", 1.0, 1.35, 1.25); grow(d, "lip", 1.0, 1.3, 1.3)
over(d, "lip", color="@muzzle"); over(d, "jaw", color="@muzzleC")
for i in ("zygo",):
    if any(s["id"] == i for s in shapes(d)): grow(d, i, 0.85, 0.7, 0.95)
jw = shape(d, "jaw"); jw["ra"] = round(jw["ra"] * 1.35, 4); jw["rb"] = round(jw["rb"] * 1.4, 4)
over(d, "zygo", color="@head")
lp = shape(d, "lip"); lc = lp["c"]
zc = lc[2] + lp["r"][2] * 0.9
for nm, a, b in (("canU", [lc[0] + 0.1, lc[1] + 0.03], [lc[0] + 0.09, lc[1] - 0.13]), ("canL", [lc[0] + 0.15, lc[1] - 0.1], [lc[0] + 0.16, lc[1] + 0.03])):
    add(d, ilib.horn(nm, [[a[0], a[1], zc - 0.01, 0.03], [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zc, 0.022], [b[0], b[1], zc, 0.0]], "@tooth", "head", up=[1, 0, 0], aspect=0.8))
ear_fin(d, 0.7, 0.7, 0.7)
# ---- (2026-12-21 round 2) THE HEAD REBUILT as a long, low, flat-topped WEDGE (~0.95 m, the skull 0.83): the wolf's
# round cranium, brow, cheeks and muzzle replaced by stations of ellipsoids above and below a long STRAIGHT mouth line,
# broad behind and narrowing to the snout; the canines at the front; small ears
drop(d, "cranium", "forehead", "zygo", "bridge", "muzzle", "snoutU", "lip", "jaw", "brow", "canU", "canL", "nose")
X0, X1 = 1.12, 2.1
yt = lambda t: 2.14 - 0.15 * t          # (the flat top, sloping a little to the snout)
ym = lambda t: 1.86 - 0.03 * t          # (the mouth line: long and straight)
yb = lambda t: 1.68 + 0.07 * t          # (the jaw's lower edge, deepest behind)
wd = lambda t: 0.25 - 0.16 * t ** 1.1   # (the half width: broad behind)
N = 9
for i in range(N):
    t = i / (N - 1); x = X0 + (X1 - X0) * t; w = wd(t)
    add(d, ilib.ell(f"skull{i}", [round(x, 4), round((yt(t) + ym(t)) / 2, 4), 0], [0.12, round((yt(t) - ym(t)) / 2 + 0.02, 4), round(w, 4)], "@head", k=0.06, bone="head"))
    add(d, ilib.ell(f"mand{i}", [round(x, 4), round((ym(t) + yb(t)) / 2, 4), 0], [0.12, round((ym(t) - yb(t)) / 2 + 0.015, 4), round(w * 0.88, 4)], "@muzzleC", k=0.05, bone="head"))
add(d, {"id": "mouth", "type": "tube", "bone": "head", "op": "sub", "color": "@mouth", "mirror": True, "k": 0.006,
        "pts": [[round(X0 + (X1 - X0) * t, 4), round(ym(t), 4), round(wd(t) * 0.9, 4), 0.012] for t in (0.18, 0.4, 0.6, 0.8, 0.97)]})
add(d, ilib.ell("nose", [X1 + 0.06, round(yt(1) - 0.06, 4), 0], [0.035, 0.045, 0.06], "@nose", k=0.015, bone="head", wet=0.5))
tc = 0.86; xc = X0 + (X1 - X0) * tc; zc = wd(tc) * 0.95
add(d, ilib.horn("canU", [[xc, ym(tc) + 0.04, zc - 0.01, 0.034], [xc - 0.005, ym(tc) - 0.06, zc + 0.005, 0.025], [xc - 0.015, ym(tc) - 0.15, zc + 0.008, 0.0]], "@tooth", "head", up=[1, 0, 0], aspect=0.8))
tc = 0.76; xl = X0 + (X1 - X0) * tc; zl = wd(tc) * 0.88
add(d, ilib.horn("canL", [[xl, ym(tc) - 0.06, zl, 0.03], [xl + 0.005, ym(tc) + 0.03, zl + 0.01, 0.022], [xl + 0.01, ym(tc) + 0.11, zl + 0.012, 0.0]], "@tooth", "head", up=[1, 0, 0], aspect=0.8))
te = 0.27; xe = X0 + (X1 - X0) * te; ye = yt(te) - 0.07; ze = wd(te) * math.sqrt(max(0.0, 1 - ((ye - (yt(te) + ym(te)) / 2) / ((yt(te) - ym(te)) / 2 + 0.02)) ** 2))
d["sculpt"]["eyes"].update({"at": [round(xe, 4), round(ye, 4), round(ze, 4)], "from": [round(xe - 0.05, 4), round(ye, 4), 0.0], "r": 0.034})
d["eyes"] = [round(xe, 4), round(ye, 4), round(ze, 4), 0.034]
d["nose"] = [X1 + 0.06, round(yt(1) - 0.06, 4), 0.0, 0.05]
ear_fin(d, 0.65, 0.65, 0.65)
# ---- (2026-12-21 round 3) a HEAVY body to carry that head: chest and barrel deeper and broader, the legs much thicker,
# a stout neck mass from the withers to the skull's back, the hindquarters raised and filled (no droop)
grow(d, "chest", 1.05, 1.3, 1.3); move(d, "chest", dy=-0.04)
grow(d, "brisket", 1.2, 1.4, 1.4); move(d, "brisket", dy=-0.06)
grow(d, "belly", 1.15, 2.2, 1.5); move(d, "belly", dy=-0.08)
grow(d, "loin", 1.0, 1.3, 1.3); move(d, "loin", dy=0.02)
grow(d, "rump", 1.08, 1.15, 1.25); move(d, "rump", dy=0.08)
grow(d, "withers", 1.1, 1.3, 1.3)
grow(d, "scapula", 1.2, 1.1, 1.3); grow(d, "thigh", 1.15, 1.05, 1.3); move(d, "thigh", dy=0.04)
for s_ in shapes(d):
    if ilib.part_of(s_) in ("fore", "hind") and s_["id"] not in ("scapula", "thigh") and not s_["id"].startswith(("toe", "htoe")):
        if s_.get("type") == "cone": s_["ra"] = round(s_["ra"] * 1.45, 4); s_["rb"] = round(s_["rb"] * 1.55, 4)
        elif s_.get("type") == "ell": s_["r"] = [round(s_["r"][0] * 1.25, 4), round(s_["r"][1] * 1.1, 4), round(s_["r"][2] * 1.35, 4)]
        elif s_.get("type") in ("tube", "sweep") and "pts" in s_: s_["pts"] = [p[:3] + [round(p[3] * 1.45, 4)] + p[4:] for p in s_["pts"]]
grow(d, "neck", 1.1, 1.45, 1.55)
add(d, ilib.ell("neckMass", [0.86, 1.74, 0], [0.42, 0.3, 0.27], "@body", k=0.12, rot=[0, 0, 28]), after="neck")
add(d, ilib.ell("upperArm", [0.6, 1.2, 0.2], [0.2, 0.3, 0.13], "@body", k=0.1, bone="legFLu", mirror=True), after="scapula")
# ---- blunt, dark, hoof-like toes
for s in shapes(d):
    if s["id"].startswith(("toe", "htoe")):
        s["color"] = "@hoof"; s["r"] = [round(s["r"][0] * 1.15, 4), round(s["r"][1] * 1.1, 4), round(s["r"][2] * 1.15, 4)]
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.85, ru["c"][1] + ru["r"][1] * 0.25]
tail_arc(d, root, 0.8, -0.89, -1.72, 0.12, 0.05, n=5, sway=10, speed=0.7)
tail_sweep(d, lambda t: 0.04 + 0.08 * (1 - t) ** 1.1, m=14, k=0.04, kc=0.01, color="@tail", pat="agouti")
c = d["c"]
c.update({"body": "#4e463e", "head": "#4a423a", "muzzle": "#6a6056", "muzzleC": "#5e564c", "leg": "#3e3832", "tail": "#423a32", "belly": "#6a6258",
          "chestc": "#625a50", "throat": "#665e54", "mask": "#5a5248", "lip": "#7a7066", "ear": "#3e3630", "foot": "#2e2a26", "eye": "#3a2a1a",
          "hoof": "#2a2420", "tooth": "#e0d6c0", "mouth": "#3a2422", "saddle": "#3a342e"})
d["mount"] = {"h": 1.8, "speed": 1.5}
d["coats"] = [{"name": "dark grey-brown"}, {"name": "dark grey-brown"},
              {"name": "sandy", "body": "#7a6a56", "head": "#766652", "leg": "#64584a", "tail": "#6a5c4c"},
              {"name": "black", "body": "#2e2a26", "head": "#2c2824", "leg": "#24201c", "tail": "#2a2622"}]
d["_coats"] = "COATS: dark grey-brown; sandy; black (unknown: guesses)"
d["young"] = {"s": 0.3, "n": 2, "side": 0.9, "hop": 0.03, "name": "andrewsarchus young"}
d["_about"] = ("ANDREWSARCHUS mongoliensis (2026-12-21, code/tools/creaturegen/rework/icemam/andrewsarchus.py, ilib.py): EXTINCT -- middle "
               "Eocene Inner Mongolia, ~45 to ~36 million years ago; known only from a HUGE SKULL 83 cm long (found by the 1923 Roy "
               "Chapman Andrews expedition), most likely kin of the entelodonts and hippos. Reconstructed (as usual) on a wolf/bear-"
               "like body. Built from the grey wolf at 2.0: the trunk deep and broad, the legs thick, a stout neck mass, the hindquarters raised (heavy, bear-like), the HEAD rebuilt as a long, low, flat-topped "
               "WEDGE (~0.95 m: the skull ~0.83) over a long straight mouth line, broad behind, big canines at the front, small ears; the toes blunt and dark like small hooves; a shorter tail; a dark "
               "grey-brown coat (unknown). Coats: dark grey-brown, sandy, black; young. Region: none (extinct; Mongolia).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
