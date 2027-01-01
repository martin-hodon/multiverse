# THE JAGUAR (Panthera onca; 2026-12-20, rework/living3/jaguar.py). What makes it a jaguar and not the leopard it is
# built from: STOCKIER -- a deep barrel chest and heavy forequarters on short THICK legs with broad paws; a BIGGER,
# BROADER head (the strongest bite of the cats: wide cheeks and jowls, a massive short muzzle, a domed skull); a
# SHORTER tail (about a third of the body, 60 cm, not the leopard's two-thirds), its end ringed in black; and the
# coat's ROSETTES: few and LARGE, angular, each a broken ring of 4-6 black blotches round a darker tawny centre with
# ONE TO THREE black SPOTS INSIDE (a leopard's have none); a row of black spots down the spine running into a line;
# solid spots on the head, neck and legs, big black blotches on the white belly. Coats: golden (the usual), a paler
# sandy one, and the BLACK jaguar (melanistic: the rosettes faintly visible in the black, "black panther").
# Built from the leopard (cat frame, the tiger's sculpt) the way carn/puma.py is (carn/clib.py's region maps); the
# rosettes are `dabs` laid on the trunk by rays from its axis (herps/dabs.py), mirrored side for side.
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "carn")); sys.path.insert(0, os.path.join(HERE, "..", "..", "herps"))
from l3lib import check, shot, index, face, rosette_dabs
from clib import shorten, load, save, shapes, shape, region, region_map, map_shape, lift, head_scale, tail_arc, tail_sweep, grow, move, drop, over, add, paint
from dabs import Dabs

d = load("mammals/leopard")
d["name"] = "jaguar"
d.pop("variants", None)

# ---- STOCKIER: the trunk deeper and broader (the chest most), the legs shorter and thicker
for s in shapes(d):
    reg = region(s)
    if reg in ("body", "neck"):
        fz = 1.14 if reg == "body" else 1.12
        map_shape(s, lambda p, fz=fz: [p[0], p[1], p[2] * fz], 1.0, [1, 1.06, fz])
    elif reg in ("fore", "hind"):
        map_shape(s, lambda p: [p[0], p[1], p[2] * 1.12], 1.0, [1.24, 1, 1.26])
        if s.get("type") == "cone": s["ra"] *= 1.25; s["rb"] *= 1.25
        if s.get("type") == "tube": s["pts"] = [p[:3] + [p[3] * 1.22] for p in s["pts"]]
for k in ("front", "hind"): d["legs"][k][2] *= 1.1
d["legs"]["radii"] = [v * 1.24 for v in d["legs"]["radii"]]
d["legs"]["foot"] = [v * 1.12 for v in d["legs"]["foot"]]
for k in ("rear", "front"): d[k][5] *= 1.14; d[k][4] *= 1.06
shorten(d, 0.79)   # (a compact cat: the leopard's long trunk shortened)
lift(d, -0.01, -0.01)
grow(d, "chest", 1.04, 1.1, 1.06); move(d, "chest", 0, -0.012, 0)
grow(d, "keel", 1.1, 1.15, 1.12); move(d, "keel", 0, -0.008, 0)
grow(d, "withers", 1.05, 1.15, 1.1)
grow(d, "belly", 1.0, 1.1, 1.08)
grow(d, "neck", 1.0, 1.08, 1.12)
grow(d, "paw", 1.18, 1.05, 1.22); grow(d, "hpaw", 1.15, 1.05, 1.18)

# ---- the BIG BROAD HEAD: scaled up, broader still, the muzzle short and massive, the jowls heavy
head_scale(d, 1.2, fv=[1.1, 1.18, 1.28])
grow(d, "cheek", 1.12, 1.12, 1.16); grow(d, "jowl", 1.1, 1.2, 1.16); move(d, "jowl", 0, -0.008, 0)
grow(d, "skull", 1.0, 1.06, 1.04); move(d, "skull", 0, 0.006, 0)
grow(d, "muzzle", 1.04, 1.12, 1.3); move(d, "muzzle", 0.004, 0.002, 0); grow(d, "pad", 1.0, 1.0, 1.12); grow(d, "bridge", 1.05, 1.15, 1.15); grow(d, "chin", 1.1, 1.2, 1.15)
grow(d, "ruff", 1.15, 1.1, 1.15)
drop(d, "^tear")
# the muzzle SQUARE: a broad block under its front, the chin deeper (a jaguar's jaw)
mz = shape(d, "muzzle")
add(d, {"id": "muzzleSq", "type": "ell", "bone": "head", "c": [mz["c"][0] + mz["r"][0] * 0.35, mz["c"][1] - mz["r"][1] * 0.45, 0],
        "r": [mz["r"][0] * 0.62, mz["r"][1] * 0.6, mz["r"][2] * 0.95], "k": mz["k"] * 0.6, "color": "@body", "pat": 21, "frame": mz["frame"]})
grow(d, "chin", 1.1, 1.15, 1.2); move(d, "chin", 0, -0.004, 0)
# the NOSE: flat leather set INTO the muzzle's front (no ball stuck on it): thin along x, its centre just inside the skin
br = shape(d, "bridge")["b"]; nfront = max(mz["c"][0] + mz["r"][0], br[0] + shape(d, "bridge")["rb"])
drop(d, "^nose$")   # (the leopard's nose ball gone: the leather is PAINTED on the muzzle's front, a broad T over the lip line)
add(d, {"id": "nose", "type": "ell", "op": "paint", "bone": "head", "c": [nfront, br[1] - 0.004, 0.0], "r": [0.045, 0.028, 0.04], "kc": 0.002, "color": "@nose", "wet": 0.3})
add(d, {"id": "noseCleft", "type": "ell", "op": "paint", "bone": "head", "c": [nfront, br[1] - 0.03, 0.0], "r": [0.02, 0.014, 0.005], "kc": 0.002, "color": "@nose"})   # (no leopard's tear line: a jaguar's face is spotted plain)

# ---- the SHORT tail: 60 cm, low, the end lifted a little; black rings and a black tip
root = [d["rear"][0] - d["rear"][3] * 0.95, d["rear"][1] + 0.04]
tail_arc(d, root, 0.42, -0.2, -1.62, 0.046, 0.04, n=5, sway=12, speed=0.7)
tail_sweep(d, lambda t: 0.048 - 0.01 * t, m=14, k=0.026, kc=0.01, hair=1, color="@tail", pat=21, frame="body",
           bands=[[0.7, 0.75, "@black"], [0.8, 0.85, "@black"], [0.9, 1.0, "@black"]])

# ---- the COAT: no leopard rosettes (the engine's have no inner spots): the trunk plain gold under the dabs below,
# the legs, neck and head the solid spots (pat 21)
for s in shapes(d):
    if s.get("pat") == 18:
        if region(s) in ("fore", "hind"): s["pat"] = 21
        else: s.pop("pat"); s.pop("frame", None)
d["sculpt"]["patScale"] = 0.46   # (the spots a bit bigger than the leopard's .39)
d["sculpt"]["keep"] = []

# the trunk's axis (x -> centre) through rump, loin, chest; its radius there
C = {i: shape(d, i)["c"] for i in ("rump", "loin", "chest")}
AX = sorted([(C[i][0], C[i][1]) for i in C])
def axis(x):
    for (x0, y0), (x1, y1) in zip(AX, AX[1:]):
        if x <= x1 or (x1, y1) == AX[-1]:
            t = (x - x0) / (x1 - x0); return [x, y0 + (y1 - y0) * t, 0.0]
R0 = 0.17   # (the trunk's girth radius, metres: turns a distance round the skin into degrees of phi)

rng = random.Random(41)
M = Dabs(axis_fn=axis, id="ros", soft=0.22)
x_lo, x_hi = AX[0][0] - 0.12, AX[-1][0] + 0.12
# ROSETTES (l3lib.rosette_dabs): large, a broken ring round a darker centre with one to three spots inside
rosette_dabs(M, rng, x_lo, x_hi, R0, skip=lambda x, u: (x > x_hi - 0.12 or x < x_lo + 0.08) and u > 0.28)   # (the shoulder and haunch sides: a ray there grazes the leg, the mark smears)
# the SPINE: a row of elongated black spots, closer toward the rump, merging into a line there
x = x_hi + 0.05
while x > x_lo - 0.05:
    t = (x_hi - x) / (x_hi - x_lo)
    M.spot(x, 0, 0.022 + 0.018 * t, 0.012, "@black", rot=0)
    x -= 0.07 - 0.03 * t
for q in M.shapes(): shapes(d).append(q)

# the face: the leopard's lip line kept; the head's spots smaller (pat 21 at the head's own frame r)
for s in shapes(d):
    if region(s) == "head" and isinstance(s.get("frame"), dict): s["frame"] = {**s["frame"], "r": s["frame"]["r"] * 0.9}

d["colors"] = {"body": "#c8964e", "muzzle": "#eedcb4", "ear": "#1e1610", "leg": "#c29250", "eye": "#c8a838", "nose": "#5e3a36",
               "back": "#b8843e", "tuft": "#c4944e", "tail": "#c29250", "white": "#f0ebe0", "cream": "#e8d4a8", "pale": "#dcbc84",
               "black": "#16110c", "tear": "#5a3c22", "rosin": "#a8732e"}
d["coats"] = [{"name": "golden"}, {"name": "golden"}, {"name": "golden"},
              {"name": "sandy", "body": "#d4ac70", "back": "#c89e60", "leg": "#d0a86c", "tail": "#d0a86c", "tuft": "#d4ac70", "rosin": "#b88a4c"},
              {"name": "black", "body": "#231d17", "back": "#1d1813", "leg": "#211b15", "tail": "#211b15", "tuft": "#231d17", "muzzle": "#2e2720",
               "cream": "#2b241d", "pale": "#27211a", "white": "#332c25", "ear": "#100d0a", "black": "#0e0b08", "nose": "#2a2220",
               "rosin": "#1c1712", "eye": "#c8b040"}]
d["_about"] = ("THE JAGUAR, Panthera onca (2026-12-20, code/tools/creaturegen/rework/living3/jaguar.py, written whole): built from the "
               "leopard (cat frame, the tiger's sculpt) and reshaped with carn/clib.py -- STOCKIER, a deep barrel chest and heavy "
               "forequarters on short thick legs with broad paws; a BIGGER, broader head (x1.14, wider still: heavy cheeks and jowls, "
               "a short massive muzzle); a SHORT tail (~60 cm, one sweep) ringed black at the end. The coat: few LARGE rosettes, each "
               "a broken ring of 4-6 black blotches round a darker tawny centre with one to three black SPOTS INSIDE (dabs laid on "
               "the trunk, mirrored), a row of black spots down the spine, solid spots on head, neck and legs, black blotches on the "
               "white belly. Coats: golden, sandy, black (melanistic, the rosettes faint in the black). Latin America, Mexico "
               "to Argentina.")
save("mammals/jaguar", d)
index("creatures/mammals/jaguar", "creatures/mammals/")
check("creatures/mammals/jaguar")
if "--shot" in sys.argv:
    v = sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head"
    shot("creatures/mammals/jaguar", "jaguar", v)
