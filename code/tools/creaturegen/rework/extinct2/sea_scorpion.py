# SEA SCORPION, EURYPTERUS-LIKE (2026-12-21, rework/extinct2/sea_scorpion.py) -- a eurypterid of the Silurian seas
# (Eurypterus remipes and its kin; the clade ran Ordovician-Permian and reached ~2.5 m in Jaekelopterus): a flattened
# arthropod, ~45 cm here. A rounded-square head shield (PROSOMA) with kidney-shaped COMPOUND EYES on top and the two
# small median eyes between them; four pairs of short walking legs under it and, at its back corners, the big OAR-LIKE
# SWIMMING PADDLES (the sixth appendages); a broad, segmented PREABDOMEN of seven plates, narrowing into a slim
# POSTABDOMEN of five rings held straight out behind, ending in a long SPIKE (the telson) -- no sting, no up-curled tail.
# It walked the sea floor and rowed itself along. Built on the scorpion (others/scorpion, dozen/dlib.py load): its legs,
# median eyes and body plates kept (widened, flattened), its claws and arched sting dropped, the tail bones laid out
# straight and flat, the paddles new on the claw arms' bones (moved to the shield's back corners), scaled 5. Writes
# assets/creatures/sea/sea-scorpion.json whole.
import sys, os, math, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *

S = 5.0
d = load("others/scorpion")
d["name"] = "sea scorpion"
d.pop("variants", None)
drop(d, r"^(meta\d|vesicle|aculeus|palpFemur|patella|hand|fixed|movable|lateral\d)$")
P = {p["id"]: p for p in d["parts"]}
# ---- 1. the PROSOMA: flatter, wider, rounded-square; the compound eyes
over(d, "carapace", c=[0.0235, 0.0148, 0], r=[0.0118, 0.0042, 0.0125], k=0.0018)
d["sculpt"]["shape"] += [
    {"id": "shieldRim", "type": "ell", "bone": "head", "c": [0.0225, 0.0128, 0], "r": [0.0128, 0.0022, 0.0132], "k": 0.0012, "color": "@body2", "wet": 0.15},
    {"id": "compound", "type": "ell", "bone": "head", "c": [0.0262, 0.0182, 0.0062], "r": [0.0034, 0.0013, 0.0016], "rot": [0, 18, 0], "k": 0.0006,
     "color": "@eye", "wet": 0.5, "mirror": True},
    {"id": "cheli", "type": "ell", "bone": "head", "c": [0.0352, 0.0118, 0.0022], "r": [0.0022, 0.0011, 0.0011], "rot": [0, 0, -15], "k": 0.0004, "color": "@leg", "mirror": True},
]
d["sculpt"]["eyes"]["r"] = round(d["sculpt"]["eyes"]["r"] * 0.55, 5)     # (the median ocelli small beside the compound eyes)
grow(d, "tubercle", 0.8)
# ---- 2. the PREABDOMEN: the scorpion's seven tergites widened and flattened (broadest a third of the way back)
W = [0.0128, 0.0136, 0.0136, 0.013, 0.0118, 0.0102, 0.0086]
for i, w in enumerate(W):
    q = shape(d, f"tergite{i}"); q["r"] = [0.0036, 0.0021, w]; q["c"][1] = 0.0158
over(d, "mesosoma", r=[0.017, 0.003, 0.0118], c=[-0.0045, 0.0138, 0])
over(d, "belly", r=[0.021, 0.0028, 0.0108], c=[-0.004, 0.0118, 0])
# ---- 3. the POSTABDOMEN: the five tail bones laid out straight back and a little down, each a flattened ring; the
# telson a long spike
X0, Y0 = -0.023, 0.0158
SEG = [0.0068, 0.0068, 0.0066, 0.0064, 0.0062]
RW = [0.0068, 0.006, 0.0053, 0.0047, 0.0042]
x = X0; segs = []
for i, (L, w) in enumerate(zip(SEG, RW)):
    bn = f"tail{i + 1}"
    P[bn]["pos"] = [-0.018, -0.0003, 0] if i == 0 else [-SEG[i - 1], -0.0002, 0]
    P[bn]["size"] = {"a": [0, 0, 0], "c": [-L / 2, -0.0001, 0.0], "b": [-L, -0.0002, 0], "r1": w * 0.7, "r2": w * 0.6}
    P[bn]["anim"] = {"axis": "y" if i == 0 else "z", "deg": 4 if i == 0 else 3, "speed": 0.5, "phase": 0.6 * (i + 1)}
    y = Y0 - 0.0003 - 0.0002 * i
    segs.append({"id": f"ring{i}", "type": "ell", "bone": bn, "c": [round(x - L * 0.5, 5), round(y, 5), 0], "r": [round(L * 0.62, 5), round(w * 0.42, 5), round(w, 5)],
                 "k": 0.0006, "kc": 0.0004, "color": "@body" if i % 2 == 0 else "@body2", "wet": 0.15})
    x -= L
P["sting"]["pos"] = [-SEG[-1], -0.0002, 0]
P["sting"]["size"] = {"a": [0, 0, 0], "c": [-0.011, 0.0, 0.0], "b": [-0.022, 0.0, 0], "r1": 0.002, "r2": 0.0008}
P["sting"]["anim"] = {"axis": "z", "deg": 4, "speed": 0.5, "phase": 3.6}
yT = Y0 - 0.0003 - 0.001
segs.append({"id": "telson", "type": "tube", "bone": "sting", "pts": [[round(x + 0.001, 5), yT, 0, 0.0024], [round(x - 0.007, 5), yT - 0.0004, 0, 0.0017],
             [round(x - 0.015, 5), yT - 0.0006, 0, 0.0009], [round(x - 0.023, 5), yT - 0.0006, 0, 0.0002]], "k": 0.0006, "color": "@sting", "wet": 0.15})
d["sculpt"]["shape"] += segs
# ---- 4. the SWIMMING PADDLES on the claw arms' bones, moved to the shield's back corners: a two-jointed leg out
# sideways and back, then a broad oval blade (rowing: the arm bone swings it fore and aft)
P["armL"]["pos"] = [-0.012, -0.003, 0.0095]; P["armR"]["pos"] = [-0.012, -0.003, -0.0095]
P["armL"]["anim"] = {"axis": "y", "deg": 14, "speed": 0.5, "phase": 1.0}; P["armR"]["anim"] = {"axis": "y", "deg": -14, "speed": 0.5, "phase": 1.0}
R0 = [0.006, 0.0125, 0.0095]; R1 = [-0.001, 0.0118, 0.019]; R2 = [-0.007, 0.0112, 0.0245]
BL = [-0.0115, 0.0108, 0.0285]
ang = math.degrees(math.atan2(-(BL[2] - R2[2]), (BL[0] - R2[0])))   # (the blade's long axis along the leg's last run)
d["sculpt"]["shape"] += [
    {"id": "oarLeg", "type": "tube", "bone": "armL", "pts": [R0 + [0.0026], R1 + [0.0023], R2 + [0.002]], "k": 0.0006, "color": "@leg", "mirror": True},
    {"id": "oarBlade", "type": "ell", "bone": "armL", "c": [round(BL[0], 5), BL[1], round(BL[2], 5)], "r": [0.0085, 0.0009, 0.0052], "rot": [0, round(ang, 2), 0],
     "k": 0.0008, "color": "@claw", "wet": 0.2, "mirror": True},
    {"id": "oarTip", "type": "ell", "bone": "armL", "c": [round(BL[0] - 0.0045, 5), BL[1], round(BL[2] + 0.0035, 5)], "r": [0.004, 0.0008, 0.0028], "rot": [0, round(ang, 2), 0],
     "k": 0.0006, "color": "@claw", "wet": 0.2, "mirror": True},
]
# ---- 5. the walking legs SHORT and low (a eurypterid's walk under its shield, not a scorpion's high stilts): each
# knee drawn in toward its hip (0.7 out, 0.35 up), each foot in 0.75 (left on the ground); the shin bones with them
def lerp3(a, b, t): return [a[k] + (b[k] - a[k]) * t for k in range(3)]
for i in range(4):
    fe, ti = shape(d, f"femur{i}"), shape(d, f"tibia{i}")
    h, k0, f0 = fe["pts"][0][:3], fe["pts"][-1][:3], ti["pts"][-1][:3]
    k1 = [h[0] + (k0[0] - h[0]) * 0.7, h[1] + (k0[1] - h[1]) * 0.35, h[2] + (k0[2] - h[2]) * 0.7]
    f1 = [h[0] + (f0[0] - h[0]) * 0.75, f0[1], h[2] + (f0[2] - h[2]) * 0.75]
    fe["pts"] = [[round(v, 5) for v in lerp3(h, k1, t)] + [fe["pts"][j][3]] for j, t in enumerate((0.0, 0.5, 1.0))]
    ti["pts"] = [[round(v, 5) for v in lerp3(k1, f1, t)] + [ti["pts"][j][3]] for j, t in enumerate((0.0, 0.5, 1.0))]
    for sd, sg in (("L", 1), ("R", -1)):
        P[f"shin{i}{sd}"]["pos"] = [round(k1[0] - h[0], 5), round(k1[1] - h[1], 5), round(sg * (k1[2] - h[2]), 5)]
# (the whole animal LOWERED onto its short legs: everything 0.005 down but the feet -- the shins' tips stay on the ground)
DY = -0.005
shift(d, 0, DY, keep=r"^tibia\d$", rig=False)
P["body"]["pos"][1] = round(P["body"]["pos"][1] + DY, 5)
for i in range(4):
    t_ = shape(d, f"tibia{i}")["pts"]; t_[0][1] = round(t_[0][1] + DY, 5); t_[1][1] = round(t_[1][1] + DY * 0.5, 5)
# ---- 6. colours, coats, scale
d["colors"].update({"body": "#5e4e34", "body2": "#3e3220", "under": "#a8906a", "pale": "#c0a880", "leg": "#6e5c40", "claw": "#5a4a30", "sting": "#4a3a26",
                    "tip": "#2a2016", "eye": "#141210"})
d["coats"] = [{"name": "olive-brown"}, {"name": "olive-brown"},
              {"name": "rust, banded", "body": "#7a4a2c", "body2": "#5e3420", "leg": "#8a5a36", "claw": "#6e4228", "sting": "#5e3420"},
              {"name": "grey-green", "body": "#4e5446", "body2": "#3e4438", "under": "#9aa08a", "leg": "#5e6454", "claw": "#4a5042", "sting": "#3e4438"}]
scale_def(d, S)
d["flags"] = {"print": "none", "legLen": round(0.008 * S, 4)}   # (the hip height of the low legs)
d["_about"] = ("SEA SCORPION, EURYPTERUS-LIKE (2026-12-21, code/tools/creaturegen/rework/extinct2/sea_scorpion.py) -- EXTINCT: a eurypterid, the 'sea "
               "scorpions' of the Ordovician to the Permian (~467-252 million years ago; Eurypterus remipes of the Silurian, ~420 million years "
               "ago, New York and the Baltic; the clade's giant Jaekelopterus reached ~2.5 m). ~45 cm here. Built on the scorpion, scaled 5: a "
               "flattened rounded-square head shield with kidney-shaped COMPOUND EYES and the two median eyes, small chelicerae, four pairs of "
               "short walking legs, the big OAR-LIKE SWIMMING PADDLES at the shield's back corners (rowing on the old claw arms' bones), a "
               "broad seven-plated PREABDOMEN narrowing into five flat rings held straight out behind and the long SPIKE of the telson -- the "
               "scorpion's claws and arched sting gone. It walks the sea floor. Olive-brown; rust-banded and grey-green coats. Region: none "
               "(extinct). Written whole by its script; nothing patches it after.")
save("sea/sea-scorpion", d)
index("creatures/sea/sea-scorpion", "creatures/sea/")
check(["creatures/sea/sea-scorpion"])
tris("creatures/sea/sea-scorpion")
if "--shot" in sys.argv: shot("creatures/sea/sea-scorpion", "sea-scorpion", sys.argv[sys.argv.index("--shot") + 1], head=(0.024 * S, 0.015 * S, 0.13))
