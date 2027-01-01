# CHASMOSAURUS BELLI (2026-12-21, rework/mesozoic/chasmosaurus.py) -- a chasmosaurine ceratopsian of the Late Cretaceous
# of Alberta: ~4.4 m, the triceratops' build smaller, its own head -- a narrower deeper face with a POINTED PARROT
# BEAK, SHORT BROW HORNS and a short nose horn, and a HUGE, LONG, RECTANGULAR FRILL widening back to a straight hind
# edge, gently saddle-shaped, two great WINDOWS (fenestrae, skin-covered in life: dark inset panels) either side of a
# midline bar, a thick rim with small epoccipital bumps. Built on the triceratops (dozen/dlib.py load): its body kept,
# its frill, beak and long horns dropped, the new frill one curved sheet of thin `tri`s on a grid out of the back of the
# skull; scaled 0.55. Writes assets/creatures/dinosaurs/chasmosaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 0.55
d = load("dinosaurs/triceratops")
d["name"] = "chasmosaurus"
d.pop("young", None)
drop(d, r"^(epo\d+|frillRim|frill|frillIn|frillRoot|parietalBar)$")
d["extras"] = [x for x in d["extras"] if (x.get("id") or x.get("raw", {}).get("id")) not in ("brow", "noseHorn", "frillC", "frillL", "frillR")]   # (the rig's old horns and frill)
# ---- 1. SHORT HORNS: the brow horns a third as long, the nose horn 0.6
def shorten(id, f, rf=1.0):
    q = shape(d, id); p0 = q["pts"][0]
    q["pts"] = [[p0[k] + (p[k] - p0[k]) * f for k in range(3)] + [p[3] * rf] + p[4:] for p in q["pts"]]
shorten("browHorn", 0.45, 0.8); shorten("noseHorn", 0.6, 0.95)
# ---- 2. a NARROWER, DEEPER FACE with a pointed parrot beak: the face's shapes 0.75x as wide and deeper, the
# triceratops' blunt beak out, a hooked upper beak and a pointed lower one (`horn`s) in
FACE = r"^(snout|jaw|jugal|jugalFlare|epijugal|kTipEpijugal|hornRoot|browHorn|noseHorn)$"
for q in shapes(d):
    if q.get("bone") != "head" or not re.search(FACE, q["id"]): continue
    if "c" in q: q["c"] = [q["c"][0], q["c"][1], q["c"][2] * 0.75]
    if isinstance(q.get("r"), list): q["r"] = [q["r"][0], q["r"][1], q["r"][2] * 0.75]
    if "pts" in q: q["pts"] = [[p[0], p[1], p[2] * 0.75] + p[3:] for p in q["pts"]]
grow(d, "snout", 1.05, 1.2, 1.0); grow(d, "jaw", 1.0, 1.25, 1.0); move(d, "jaw", 0.0, -0.03, 0)
drop(d, r"^(rostral|rostralKeel|predentary|predentaryRoot)$")
d["extras"] = [x for x in d["extras"] if x.get("id") not in ("beak", "snout", "cheek")]   # (the rig's fat face capsules: the sculpt's narrowed face stands alone)
grow(d, "cranium", 1.0, 1.0, 0.85); grow(d, "snout", 1.0, 1.1, 0.95); grow(d, "jaw", 1.0, 1.0, 0.85)
d["sculpt"]["shape"] += [
    {"id": "nasalRidge", "type": "ell", "bone": "head", "color": "@head", "c": [3.45, 1.78, 0.0], "r": [0.5, 0.2, 0.12], "rot": [0, 0, -22], "k": 0.08},
    {"id": "beakKeel", "type": "ell", "bone": "head", "color": "@beak", "c": [3.95, 1.46, 0.0], "r": [0.2, 0.17, 0.075], "rot": [0, 0, -40], "k": 0.04},
    {"id": "upperBeak", "type": "horn", "bone": "head", "color": "@beak", "tip": "@beakTip", "tipAt": 0.6,
     "pts": [[3.62, 1.72, 0.0, 0.16], [3.92, 1.64, 0.0, 0.11], [4.1, 1.46, 0.0, 0.06], [4.16, 1.24, 0.0, 0.0]]},
    {"id": "lowerBeak", "type": "horn", "bone": "head", "color": "@beak", "tip": "@beakTip", "tipAt": 0.6,
     "pts": [[3.5, 1.22, 0.0, 0.12], [3.82, 1.17, 0.0, 0.08], [4.0, 1.2, 0.0, 0.04], [4.08, 1.26, 0.0, 0.0]]}]
# ---- 3. the FRILL: ONE CURVED SHEET out of the back of the skull (its root inside the frill base), up and back at 13
# deg, 0.7 half-wide at the root, 1.45 at the straight hind edge, a gentle saddle (its sides curl up toward the hind
# corners, its middle sags a little along its length); thin `tri`s on a grid; a thick rim with small epoccipital bumps
# all round; the windows dark inset panels either side of the midline
R0 = [2.66, 2.12]; A = math.radians(13); U = [-math.cos(A), math.sin(A)]; Nn = [math.sin(A), math.cos(A)]; L = 2.5
wz = lambda s: 0.7 + (1.45 - 0.7) * (s / L) ** 0.8
def F(s, z):
    w = wz(s); lift = 0.5 * (z / 1.45) ** 2 * (s / L) - 0.1 * math.sin(math.pi * s / L) * (1 - (z / w) ** 2)
    return [round(R0[0] + U[0] * s + Nn[0] * lift, 4), round(R0[1] + U[1] * s + Nn[1] * lift, 4), round(z, 4)]
fr = []
NS, NZ = 6, 3
for a_ in range(NS):
    s0, s1 = L * a_ / NS, L * (a_ + 1) / NS
    for b_ in range(NZ):
        for sg, side in ((1, "L"), (-1, "R")):
            z00, z01 = sg * wz(s0) * b_ / NZ, sg * wz(s0) * (b_ + 1) / NZ
            z10, z11 = sg * wz(s1) * b_ / NZ, sg * wz(s1) * (b_ + 1) / NZ
            p00, p01, p10, p11 = F(s0, z00), F(s0, z01), F(s1, z10), F(s1, z11)
            fr += [{"id": f"frill{a_}{b_}{side}a", "type": "tri", "bone": "head", "a": p00, "b": p01, "c": p11, "r": 0.06, "k": 0.05, "color": "@frill"},
                   {"id": f"frill{a_}{b_}{side}b", "type": "tri", "bone": "head", "a": p00, "b": p11, "c": p10, "r": 0.06, "k": 0.05, "color": "@frill"}]
fr.append({"id": "parietalBar", "type": "tube", "bone": "head", "color": "@frill", "k": 0.05, "pts": [F(0.05, 0) + [0.1], F(L * 0.5, 0) + [0.08], F(L, 0) + [0.09]]})
rim = [F(s, wz(s)) for s in (0.1, 0.6, 1.2, 1.8, 2.2)] + [F(L, wz(L)), F(L, wz(L) * 0.5), F(L, 0.0)]
fr.append({"id": "frillRim", "type": "tube", "bone": "head", "color": "@rim", "k": 0.04, "mirror": True, "pts": [p + [0.1] for p in rim]})
bumps = [(s, 1.0) for s in (0.5, 0.85, 1.2, 1.55, 1.9, 2.25)] + [(L, t) for t in (0.85, 0.6, 0.35, 0.1)]
for j_, (s_, t_) in enumerate(bumps):
    c = F(s_, wz(s_) * t_)
    c = [round(c[0] + (U[0] * 0.13 if s_ == L else 0.0), 4), round(c[1] + (U[1] * 0.13 if s_ == L else 0.0), 4), round(c[2] + (0.13 if s_ < L else 0.0), 4)]
    fr.append({"id": f"epoccipital{j_}", "type": "sphere", "bone": "head", "c": c, "r": 0.085, "k": 0.03, "color": "@rim", "mirror": True})
wc = F(L * 0.6, wz(L * 0.6) * 0.48)
fr += [{"id": "windowRim", "type": "ell", "op": "paint", "bone": "head", "color": "@frillIn", "c": wc, "r": [0.62, 0.35, 0.46], "rot": [0, 0, -20],
        "k": 0.02, "kc": 0.05, "mirror": True},
       {"id": "window", "type": "ell", "op": "paint", "bone": "head", "color": "@frillWin", "c": wc, "r": [0.5, 0.35, 0.34], "rot": [0, 0, -20],
        "k": 0.02, "kc": 0.03, "mirror": True}]
d["sculpt"]["shape"] += fr
# ---- 4. colours, coats, size
d["c"].update({"frill": "#7c6e46", "frillIn": "#b0905a", "frillWin": "#4a1a12", "rim": "#4a3a26", "horn": "#d8ccb0", "hornBase": "#8a7a5c", "beak": "#3a3228", "beakTip": "#8a7a62"})
d["coats"] = [{"name": "olive, red-windowed frill"}, {"name": "olive, red-windowed frill"},
              {"name": "sand, blue frill", "body": "#8a7e61", "front": "#8f8163", "neck": "#8f8163", "head": "#908263", "cheek": "#8a7d5f", "leg": "#7a6f57",
               "tail": "#7f755c", "back": "#70664e", "belly": "#b4a890", "frill": "#5a6a7a", "frillIn": "#9aaab8", "frillWin": "#2a3a5a", "rim": "#2e3440"},
              {"name": "forest, orange frill", "body": "#545c3b", "front": "#565f3b", "neck": "#565f3b", "head": "#57603b", "cheek": "#545c39", "leg": "#4b5135",
               "tail": "#4d5538", "back": "#434a2f", "belly": "#94a262", "frill": "#a8642e", "frillIn": "#d8a060", "frillWin": "#7a2a12", "rim": "#4a2a18"}]
scale_def(d, S)
d["_about"] = ("CHASMOSAURUS BELLI (2026-12-21, code/tools/creaturegen/rework/mesozoic/chasmosaurus.py) -- EXTINCT: a chasmosaurine ceratopsian of the Late "
               "Cretaceous of Alberta (Dinosaur Park Formation, Campanian, ~76-75 million years ago). ~4.4 m. Built on the triceratops (scaled "
               "0.55): its body kept; its own head -- a narrower deeper face with a POINTED PARROT BEAK (`horn`s), SHORT BROW HORNS and a short "
               "nose horn, a HUGE LONG RECTANGULAR FRILL (one curved, gently saddle-shaped sheet of thin `tri`s out of the back of the skull) "
               "widening back to a straight hind edge, two great WINDOWS (skin-covered in life: dark inset panels in a pale surround) either "
               "side of a midline bar, a thick rim with small epoccipital bumps. Olive with a red-windowed frill; sand with a blue frill, "
               "forest with an orange frill. Written whole by its script; nothing patches it after.")
save("dinosaurs/chasmosaurus", d)
index("creatures/dinosaurs/chasmosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/chasmosaurus"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/chasmosaurus", "chasmosaurus", sys.argv[sys.argv.index("--shot") + 1], head=(2.9 * S, 2.0 * S, 1.6))
