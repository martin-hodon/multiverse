# THE WOLVERINE (2026-11-21, rework/carn/wolverine.py; replaces the kin "badger recoloured"). What makes it a wolverine:
# the biggest land weasel, built like a small BEAR -- 85 cm nose to rump and 40 cm at the shoulder, squat and powerful,
# the back ARCHED highest over the hips, a broad heavy head with a short blunt muzzle and small round ears, big
# flat-footed paws with pale claws; dark chocolate brown, the legs and feet nearly black, a PALE TAN BAND from each
# shoulder along the flank to the rump (the two meeting over the root of the tail), a paler greyish band across the brow
# between eyes and ears; a BUSHY 22 cm tail. Base: the European badger (its rig, sculpt and claws) at 1.12, the legs
# longer, the hips raised, the head the bear's (transplanted, smaller, shorter-muzzled), a new bushy tail, the badger's stripe pattern
# replaced by its own paints.
import sys, os, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/badger")
scale_def(d, 1.12)
d["name"] = "wolverine"
d["shy"] = 4
shorten(d, 0.88)
lift(d, 0.065, 0.085)
# the arch: the rump and loin up, the fringe (the badger's low skirt of hair) gone
move(d, "rump", 0, 0.012, 0); move(d, "hips", 0, 0.008, 0)
grow(d, "barrel", 1.0, 1.06, 1.0); move(d, "barrel", 0, 0.01, 0)
drop(d, "fringe")
grow(d, "belly", 0.95, 0.85, 0.92); move(d, "belly", 0, 0.015, 0)
# stout legs
for s in shapes(d):
    if region(s) in ("fore", "hind"):
        if s.get("type") == "cone": s["ra"] *= 1.12; s["rb"] *= 1.1
grow(d, "paw", 1.15, 1.1, 1.15); grow(d, "foot", 1.1, 1.1, 1.15)

# ---- the head (round 2): the BEAR's head transplanted -- its cranium, forehead, cheeks, ruff, bridge, muzzle, jaw, nose,
# ears and eyes -- at .41 of its size, seated on the wolverine's neck; then the muzzle shortened and the skull broadened.
# (Round 1 stretched the badger's long pointed head and it read as a tapir.)
B = load("mammals/bear")
Bne, Wne, hsB, f = neck_end(B), neck_end(d), B.get("headScale", 1), 0.36
drop(d, *[s["id"] for s in shapes(d) if region(s) == "head"])
T = lambda p: [Wne[i] + (p[i] - Bne[i]) * f for i in range(3)]
for s in shapes(B):
    if region(s) == "head":
        s = json.loads(json.dumps(s)); map_shape(s, T, f)
        if s.get("pat") == "coarse": s["pat"] = "agouti"
        add(d, s)
Be = B["sculpt"]["eyes"]; d["sculpt"]["eyes"] = dict(Be, at=T(Be["at"]), r=Be["r"] * f * 0.9, sink=0.45)
d["sculpt"]["eyes"]["from"] = T(Be["from"])
# (the rig's head cluster: the bear's, as its headScale placed it, then moved the same way)
TR = lambda p: T([Bne[i] + (p[i] - Bne[i]) * hsB for i in range(3)])
d["head"] = TR(B["head"][:3]) + [B["head"][3] * hsB * f]
d["nose"] = TR(B["nose"][:3]) + [B["nose"][3] * hsB * f]
d["muzzle"] = TR(B["muzzle"][:3]) + [v * hsB * f for v in B["muzzle"][3:]]
d["ears"] = TR(B["ears"][:3]) + TR(B["ears"][3:6]) + [v * hsB * f for v in B["ears"][6:]]
d["eyes"] = TR(B["eyes"][:3]) + [B["eyes"][3] * hsB * f]
d["headScale"] = 1
drop(d, "ruffC")
snout(d, 0.85)
for i in ("muzzle", "jaw", "bridge"): over(d, i, ra=shape(d, i)["ra"] * 0.82, rb=shape(d, i)["rb"] * 0.85)
grow(d, "cheek", 0.85, 0.85, 0.9)
for i in ("cranium", "forehead"): grow(d, i, 1.0, 0.95, 1.08)
ear_fin(d, 1.25, 1.25, 1.25, dz=0.004, color="@ear", inner="@earIn", rimColor="@brow")
for i in ("bridge", "muzzle", "jaw"): over(d, i, color="@muzzle")
for i in ("cheek", "cranium", "forehead"): over(d, i, color="@body")

# ---- the TAIL: bushy, hanging, 22 cm
drop(d, "tail")
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.72, ru["c"][1] + ru["r"][1] * 0.35]
tail_arc(d, root, 0.24, 1.75, 2.65, 0.04, 0.035, n=4, sway=9, speed=0.5)
tail_sweep(d, lambda t: 0.036 + 0.014 * math.sin(min(1, t * 2) * math.pi / 2) - (0.03 * ((t - 0.7) / 0.3) ** 2 if t > 0.7 else 0),
           m=10, k=0.022, kc=0.01, hair=0.08, color="@tail", fleece={"amp": 0.004, "size": 0.014})

# ---- the coat: the badger's pattern gone; dark brown, black legs, the pale side bands and brow band painted
for s in shapes(d):
    if s.get("pat") == "badger": s["pat"] = "agouti"
for i in ("arm", "forearm", "shank", "thigh"): over(d, i, color="@leg")
over(d, "paw", color="@paw"); over(d, "foot", color="@paw")
ch, ru, ba = shape(d, "chest"), shape(d, "rump"), shape(d, "barrel")
yb = ba["c"][1] + ba["r"][1] * 0.05
# (the band: one soft stripe of overlapping paints from the shoulder along the flank, rising over the hip to the tail's root)
x0, x1 = ch["c"][0] + 0.02, ru["c"][0] - ru["r"][0] * 0.5
for i in range(9):
    t = i / 8; x = x0 + (x1 - x0) * t
    y = yb + 0.012 * t + (0.07 * ((t - 0.6) / 0.4) ** 2 if t > 0.6 else 0)
    add(d, paint(f"band{i}", [x, y, 0.12], [0.05, 0.026 + 0.008 * math.sin(t * math.pi), 0.12], "@band", 0.016, rot=[0, 0, -40 * max(0, t - 0.6) / 0.4], mirror=True))
cr = shape(d, "cranium")["c"]; e = d["sculpt"]["eyes"]["at"]
xb = (e[0] + d["ears"][0]) / 2
add(d, paint("browBand", [xb, cr[1] + 0.01, 0], [0.013, 0.045, 0.08], "@brow", 0.008, bone="head", rot=[0, 0, -25]))
d["c"] = {"body": "#3a2a1e", "muzzle": "#4a3628", "ear": "#3a2c22", "leg": "#1a1410", "tail": "#2e221a", "eye": "#0e0a08",
          "nose": "#141010", "white": "#ecebe6", "paw": "#120e0c", "lid": "#0a0808", "claw": "#d6ccb8", "pad": "#1a1614",
          "band": "#9a7a52", "brow": "#a08a6c", "earIn": "#5a4a3c"}
d["coats"] = [{"name": "dark brown"}, {"name": "dark brown"},
              {"name": "pale-banded", "band": "#c8a878", "brow": "#9a8a72", "body": "#43301f"},
              {"name": "blackish", "body": "#241a14", "band": "#7e6448", "brow": "#5a4c3e", "tail": "#1e1612"}]
d["_about"] = ("THE WOLVERINE (2026-11-21, code/tools/creaturegen/rework/carn/wolverine.py): built from the European badger (its rig, sculpt "
               "and claws) at 1.12 and reshaped -- the legs 40% longer and stouter (40 cm at the shoulder), the hips raised and the "
               "loin arched, the badger's low skirt gone; a broad bear-like head -- the brown bear's head shapes, ears and eyes "
               "transplanted at .36, its cheek ruff dropped, the muzzle shortened to .85 and narrowed, the skull broadened -- small round ears set wide, small eyes; a bushy 22 cm hanging tail (one sweep); dark chocolate brown with near-black legs, the "
               "pale tan band from each shoulder along the flank to the rump and over the tail's root, a paler band across the brow "
               "(paints). Written whole by its script.")
run("mammals/wolverine", "wolverine", d, head=0.1)
