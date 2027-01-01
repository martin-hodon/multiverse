# THE QUOLL (eastern quoll Dasyurus viverrinus and the spotted-tailed quoll D. maculatus; 2026-12-21,
# rework/living3/quoll.py). What makes it a quoll: a cat-sized marsupial CARNIVORE -- slender and low, longer in the leg
# than a polecat, the back a little arched; a POINTED MUZZLE with a PINK NOSE and long whiskers; small ROUNDED, furred
# ears; black eyes; a long FURRED tail, not bushy; the coat brown (or fawn, or black) set all over with crisp round WHITE
# SPOTS -- from the crown over the back and flanks to the rump, but not on the tail of the eastern quoll (its tail tip
# white instead); the spotted-tailed quoll's tail spotted too. Built from the Virginia opossum (rework/carn/opossum.py:
# another marsupial with a pointed snout and pink nose) via carn/clib.py, the naked tail replaced by a furred one, the
# ears made small and furred, the face brown; the spots dabs (herps/dabs.py) laid from the trunk's axis.
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "carn")); sys.path.insert(0, os.path.join(HERE, "..", "..", "herps"))
from l3lib import check, face, index
from clib import load, save, shapes, shape, region, grow, move, drop, over, add, paint, tail_arc, tail_sweep, ear_fin, lift, snout
from dabs import Dabs

d = load("mammals/opossum")
d["name"] = "quoll"; d.pop("variants", None); d.pop("_coats", None)
d["sculpt"]["keep"] = []
d["shy"] = 6
# ---- the BODY: slimmer and less hunched than the opossum, the legs a little longer
grow(d, "rump", 0.98, 0.9, 0.88); move(d, "rump", 0, -0.008, 0)
grow(d, "loin", 1.0, 0.92, 0.9); grow(d, "chest", 1.0, 0.95, 0.92); grow(d, "belly", 1.0, 0.9, 0.85)
lift(d, 0.008, 0.004)
grow(d, "thigh", 1.0, 1.0, 0.9)
# ---- the HEAD: the muzzle a little shorter and finer than the opossum's
# (2026-12-21 polish: it read as a rat's -- now a small carnivore's: the muzzle SHORTER and blunter, the CHEEKS broad, the
#  crown wider, the nose a larger, pinker pad; the ears smaller, set wider, rounder)
snout(d, 0.61, fy=1.05, fz=1.12)
drop(d, "^tooth$")
grow(d, "skull", 1.0, 1.02, 1.12); grow(d, "cheek", 1.12, 1.2, 1.45); move(d, "cheek", -0.004, -0.001, 0.004)
grow(d, "bridge", 1.0, 1.1, 1.15); grow(d, "jaw", 1.0, 1.05, 1.2); grow(d, "noseTip", 1.25, 1.2, 1.2)
ear_fin(d, 0.52, 0.5, 0.62, dz=0.004, color="@ear", inner="@earIn", rimColor="@ear")
drop(d, "^eyeLine$"); drop(d, "^eyeRing$"); drop(d, "^crown$")
for i in ("skull", "cheek", "bridge"): over(d, i, color="@head", pat="agouti", hair=0.25)
for i in ("snout", "whiskerPad"): over(d, i, color="@muzzle")
for i in ("lip", "jaw"): over(d, i, color="@chin")
for i in ("arm", "forearm", "thigh", "shin"): over(d, i, color="@body", pat="agouti", hair=0.2)
for i in ("paw", "hfoot"): over(d, i, color="@foot")
grow(d, "hfoot", 0.8, 0.9, 0.85); grow(d, "paw", 0.9, 0.9, 0.9)
for s in shapes(d):
    if s["id"].startswith("toe"): s["color"] = "@foot"
# ---- the HIND FOOT joined to the leg (round 2: it lay ahead of the shin as a loose plate): pulled back so its heel meets
#      the shin's foot, a heel lump bridging them, the toes moved with it; fur-coloured on top, the pale SOLE only beneath
sh = shape(d, "shin"); hf = shape(d, "hfoot"); ax, az = sh["b"][0], sh["b"][2]
dx = (ax + hf["r"][0] * 0.72) - hf["c"][0]
hf["c"][0] += dx; hf["c"][1] += 0.001; hf["r"][2] *= 0.9; hf["color"] = "@body"
tx = None
for s in shapes(d):   # the toes rooted IN the foot's front (they sat a cm ahead of it, loose)
    if s["id"].startswith("toeH"):
        if tx is None: tx = (hf["c"][0] + hf["r"][0] * 0.8) - s["a"][0]
        s["a"][0] += tx; s["b"][0] += tx; s["a"][1] += 0.002
add(d, {"id": "heel", "type": "ell", "bone": "footHL", "c": [ax + 0.002, 0.014, az], "r": [0.012, 0.013, 0.0105], "k": 0.006,
        "color": "@body", "pat": "agouti", "hair": 0.2, "mirror": True})
add(d, paint("soleH", [hf["c"][0], 0.002, az], [hf["r"][0] * 0.95, 0.005, hf["r"][2] * 0.9], "@sole", 0.002, bone="footHL", mirror=True))
# ---- the TAIL: long and FURRED (not naked), held out low, a little thicker at the root, the eastern's tip white
drop(d, "^tailRoot$")
root = [shape(d, "rump")["c"][0] - shape(d, "rump")["r"][0] * 0.92, shape(d, "rump")["c"][1] + 0.002]
tail_arc(d, root, 0.36, math.pi / 2, math.pi / 2 + 0.72, 0.016, 0.007, n=6, sway=18, speed=0.7)
TP = lambda t: 0.0175 - 0.008 * t ** 1.3
tail_sweep(d, TP, m=18, k=0.008, kc=0.003, hair=0.5, color="@tail", bands=[[0.0, 0.84, "@tail"], [0.9, 1.0, "@tip"]], bandEdge=0.012, end="round")
# (its spots, for the spotted-tailed coat: paints round the sweep at its points; '@tspot' = the tail's own colour elsewhere)
T = d["tail"]; rng = random.Random(7)
for i in range(14):
    t = 0.08 + 0.72 * i / 13; a = T["a0"] + (T["a1"] - T["a0"]) * t
    p = [T["c"][0] + T["R"] * math.cos(a), T["c"][1] + T["R"] * math.sin(a)]
    th = rng.uniform(0.3, 2.6) * (1 if i % 2 else -1); r = TP(t)
    shapes(d).append(paint(f"tspot{i}", [p[0], p[1] + r * math.cos(th) * 0.95, r * math.sin(th) * 0.95], [0.007, 0.006, 0.006], "@tspot", 0.002, bone="tail"))

# ---- the WHITE SPOTS: dabs from the trunk's axis (rump -> loin -> chest -> neck), crisp, round-ish, smaller on the neck
C = sorted([(shape(d, i)["c"][0], shape(d, i)["c"][1]) for i in ("rump", "loin", "chest")])
nk = shape(d, "neck")["c"]; C.append((nk[0], nk[1]))
def axis(x):
    for (x0, y0), (x1, y1) in zip(C, C[1:]):
        if x <= x1 or (x1, y1) == C[-1]:
            t = (x - x0) / (x1 - x0); return [x, y0 + (y1 - y0) * t, 0.0]
R0 = 0.055
M = Dabs(axis_fn=axis, id="spot", soft=0.1)
x_lo, x_hi = C[0][0] - 0.1, C[-1][0] + 0.01
cs = []
# (2026-12-21 polish: they stopped at mid-flank -- now down the flanks to the belly's edge and over the haunch and
#  shoulder too (u to 0.128, phi ~133 deg), a little smaller low down; still none on the tail)
for _ in range(9000):
    x = rng.uniform(x_lo, x_hi); u = rng.uniform(0.008, 0.128)
    if (x < x_lo + 0.03 or x > C[-2][0] + 0.05) and u > 0.1: continue   # (the very ends low down: rays graze the legs)
    if all(math.hypot(x - a, u - b) > 0.025 for a, b in cs): cs.append((x, u))
SP = math.degrees(1 / R0)
for x, u in cs:
    f = 0.7 if x > C[-2][0] else 1.0
    r = rng.uniform(0.0065, 0.0095) * f * (1.0 - 0.3 * max(0.0, (u - 0.08) / 0.048))
    M.spot(x, u * SP, r, r * rng.uniform(0.75, 0.95), "@spot", rot=rng.uniform(-25, 25), mirror=True)
for q in M.shapes(): shapes(d).append(q)
# a few on the crown and cheeks
sk = shape(d, "skull")
for j, (dx, dy, dz) in enumerate(((-0.02, 0.02, 0.012), (0.0, 0.024, 0.016), (-0.03, 0.01, 0.024), (0.012, 0.012, 0.024))):
    shapes(d).append(paint(f"hspot{j}", [sk["c"][0] + dx, sk["c"][1] + dy, dz], [0.0042, 0.0042, 0.0042], "@spot", 0.0012, bone="head", mirror=True))

d["c"].update({"body": "#8a6a4a", "front": "#8a6a4a", "belly": "#c8b8a0", "head": "#86684a", "face": "#86684a", "cheek": "#8e7052",
               "muzzle": "#9a7e62", "chin": "#d0c2ac", "pad": "#c4a898", "leg": "#8a6a4a", "foot": "#7e6048", "hand": "#7e6048", "sole": "#b49c84",
               "nose": "#ec98a2", "ear": "#7e6044", "earIn": "#a88a76", "earTip": "#7e6044", "eye": "#060404", "lid": "#1a120c",
               "tail": "#6e5440", "tip": "#f0ece4", "tspot": "#6e5440", "spot": "#f4f0e8", "whisker": "#2a221c", "ring": "#6e5440",
               "tailBase": "#6e5440", "line": "#5a4632"})
d["coats"] = [{"name": "eastern fawn"}, {"name": "eastern fawn"},
              {"name": "eastern black", "body": "#2a2420", "front": "#2a2420", "head": "#2a2420", "face": "#2a2420", "cheek": "#302a24",
               "muzzle": "#3a322c", "leg": "#2a2420", "foot": "#4a3e36", "hand": "#4a3e36", "sole": "#5e5248", "ear": "#262020", "belly": "#5a524a",
               "tail": "#221c18", "tspot": "#221c18", "tip": "#2a2420"},
              {"name": "spotted-tailed", "scale": 1.35, "body": "#6a4630", "front": "#6a4630", "head": "#684430", "face": "#684430",
               "cheek": "#704c36", "muzzle": "#7a5640", "leg": "#6a4630", "ear": "#5e3e2a", "tail": "#5a3c28", "tspot": "#f4f0e8",
               "tip": "#5a3c28", "belly": "#b8a48c", "sole": "#a08870"}]
d["_about"] = ("THE QUOLL (eastern quoll Dasyurus viverrinus, spotted-tailed quoll D. maculatus; 2026-12-21, "
               "code/tools/creaturegen/rework/living3/quoll.py): a cat-sized marsupial carnivore, 40 cm head-body and a 25 cm tail; "
               "built from the Virginia opossum (carn/opossum.py) via carn/clib.py and re-made -- slimmer and less hunched, the "
               "legs a little longer; a POINTED MUZZLE with a PINK NOSE; small rounded furred ears; a long FURRED tail held out "
               "low; the coat set all over with crisp round WHITE SPOTS (dabs from the trunk's axis, herps/dabs.py; a few on "
               "the crown), none on the eastern quoll's tail, which ends white. Coats: eastern fawn, eastern black (still "
               "white-spotted), spotted-tailed (1.35x, rich red-brown, the tail spotted, its tip dark). Australia (Tasmania).")
# (2026-12-21 polish: the spots are paint, carried by the mesh's points -- at 5200 triangles the small ones on the flanks
#  smeared into comet streaks along long triangles; finer, as the jaguar's rosettes are)
d["sculpt"]["mesh"]["tris"] = [8400, 1800]
save("mammals/quoll", d)
index("creatures/mammals/quoll", "creatures/mammals/")
check("creatures/mammals/quoll")
if "--shot" in sys.argv: face("creatures/mammals/quoll", "quoll", 0.22, 0.13, 0.3, views="side,q")
