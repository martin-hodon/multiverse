# CITIPATI OSMOLSKAE (2026-12-21, rework/extinct2/citipati.py) -- the oviraptorid of the Late Cretaceous Gobi (the
# Djadokhta Formation, Ukhaa Tolgod), famous from the skeletons found BROODING ON THEIR NESTS of eggs, arms spread over
# them like a bird's wings (Oviraptor, "egg thief", is its kin): ~2.9 m, ~80 kg. A short, deep, TOOTHLESS PARROT-LIKE
# BEAK, a tall rounded CASQUE CREST on the head like a cassowary's, a fairly long S-curved neck, long feathered arms
# with wing feathers and three clawed fingers, long running legs, a SHORT TAIL ending in a FAN of feathers; feathered
# all over. Built on the gallimimus (dozen/dlib.py load; an ostrich frame) -- the neck shortened, the long beak made a
# short hooked one, the cassowary's way of a casque (thin `ell`s), the long tail cut short with a fan -- scaled 0.5.
# Writes assets/creatures/dinosaurs/citipati.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *
mlib.SHOTS = "/home/martin/store/apps/multiverse/temp/shots/extinct3"

S = 0.5
d = load("dinosaurs/gallimimus")
d["name"] = "citipati"
P = {p["id"]: p for p in d["parts"]}
# ---- 1. the NECK shortened: neck2 and head nearer the body, the head's shapes and eyes carried with them
n2, hd = P["neck2"]["pos"], P["head"]["pos"]
new_n2, new_hd = [0.34, 0.54], [0.2, 0.42]
DX = (new_n2[0] - n2[0]) + (new_hd[0] - hd[0]); DY = (new_n2[1] - n2[1]) + (new_hd[1] - hd[1])
P["neck2"]["pos"] = new_n2 + [0.0]; P["head"]["pos"] = new_hd + [0.0]
for q in shapes(d):
    if q.get("bone") != "head": continue
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list) and isinstance(q[k][0], (int, float)): q[k] = [q[k][0] + DX, q[k][1] + DY] + q[k][2:]
    if "pts" in q: q["pts"] = [[p[0] + DX, p[1] + DY] + p[2:] for p in q["pts"]]
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [e[k][0] + DX, e[k][1] + DY, e[k][2]]
K = shape(d, "skull")["c"]
R0 = [0.51, 2.1121]; KE = [K[0] - 0.07, K[1] - 0.17]
L_ = lambda t, ox: [round(R0[0] + (KE[0] - R0[0]) * t + ox, 4), round(R0[1] + (KE[1] - R0[1]) * t, 4)]
shape(d, "neck")["pts"] = [R0 + [0.0, 0.18], L_(0.36, 0.05) + [0.0, 0.13], L_(0.7, 0.0) + [0.0, 0.1], KE + [0.0, 0.085]]   # (a gentle S: the lower neck forward)
# ---- 2. the HEAD: short and deep; a short hooked toothless beak
grow(d, "skull", 0.95, 1.12, 1.0); grow(d, "throat", 1.0, 1.3, 1.0); move(d, "throat", 0.0, -0.02, 0)
ub = shape(d, "upperBill"); x0, y0 = ub["pts"][0][0] - 0.02, ub["pts"][0][1] + 0.01
ub["pts"] = [[x0, y0, 0, 0.085, 1.3], [x0 + 0.04, y0 - 0.002, 0, 0.085, 1.3], [x0 + 0.09, y0 - 0.02, 0, 0.068, 1.4], [x0 + 0.135, y0 - 0.055, 0, 0.038, 1.5],
             [x0 + 0.155, y0 - 0.095, 0, 0.0, 1.5]]
ub["up"] = [0.3, 0.95, 0.0]
lb = shape(d, "lowerBill"); lx, ly = lb["pts"][0][0] - 0.02, lb["pts"][0][1] - 0.03
lb["pts"] = [[lx, ly, 0, 0.07, 1.2], [lx + 0.03, ly - 0.004, 0, 0.07, 1.2], [lx + 0.075, ly - 0.012, 0, 0.05, 1.3], [lx + 0.11, ly - 0.012, 0, 0.022, 1.5], [lx + 0.12, ly - 0.008, 0, 0.0, 1.5]]
for p in d["parts"]:
    if p["id"] == "beak": p["size"] = {"r": 0.07, "h": 0.1}
# ---- 3. the CASQUE: a tall rounded crest from the top of the beak over the eyes (thin ells, as the cassowary's)
d["sculpt"]["shape"] += [
    {"id": "casque0", "type": "ell", "bone": "head", "c": r4([K[0] + 0.12, K[1] + 0.09, 0.0]), "r": [0.13, 0.1, 0.03], "rot": [0, 0, -28], "k": 0.05, "kc": 0.02, "color": "@casque"},
    {"id": "casque1", "type": "ell", "bone": "head", "c": r4([K[0] + 0.1, K[1] + 0.18, 0.0]), "r": [0.11, 0.1, 0.022], "rot": [0, 0, -28], "k": 0.04, "kc": 0.016, "color": "@casque"},
    {"id": "casque2", "type": "ell", "bone": "head", "c": r4([K[0] + 0.08, K[1] + 0.25, 0.0]), "r": [0.075, 0.06, 0.016], "rot": [0, 0, -28], "k": 0.035, "kc": 0.014, "color": "@casqueHi"},
]
# ---- 4. the TAIL: short, level, ending in a fan of feathers (rebuilt as gallimimus.py built its long one)
drop(d, r"^(tailBone|tailFeatherL|tailFeatherR)$")
T0 = [-0.495, 1.95]; TL = 1.45; TA = math.radians(-3)
tu = [-math.cos(TA), math.sin(TA)]
tp = lambda s: [round(T0[0] + tu[0] * s, 4), round(T0[1] + tu[1] * s, 4)]
d["sculpt"]["shape"].append({"id": "tailBone", "type": "sweep", "bones": ["tail"], "end": "point", "k": 0.06, "color": "@back", "pat": "shag",
                             "pts": [tp(-0.08) + [0.0, 0.3], tp(0.35) + [0.0, 0.21], tp(0.8) + [0.0, 0.13], tp(1.15) + [0.0, 0.075], tp(TL) + [0.0, 0.025]]})
d["sculpt"]["shape"] += tail_fringe("tailFeather", tp, TL, [(0.3, 0.2, 0.06), (0.75, 0.3, 0.07), (1.1, 0.45, 0.085), (1.3, 0.55, 0.09), (TL - 0.03, 0.6, 0.09)],
                                    color="@tail", tip="@tailTip", n=16, droop=0.12, bone="tail")
# ---- 5. the arms' feathers longer (the brooding "wings"): every wing feathers shape's rows drawn out from their roots
for q in shapes(d):
    if q.get("type") == "feathers" and not q["id"].startswith("tailFeather"):
        for r in q["rows"]:
            r["to"] = [round(r["at"][k] + (r["to"][k] - r["at"][k]) * 1.25, 4) for k in range(3)]
# ---- 6. colours, size
d["colors"].update({"back": "#3a332e", "under": "#cfc6b4", "rump": "#3a332e", "vent": "#b4aa98", "neck": "#5a504a", "head": "#6a6058", "crown": "#4a403a",
                    "cheek": "#7a6e64", "throat": "#cfc6b4", "bill": "#2a2420", "billLo": "#2a2420", "thigh": "#3e3630", "leg": "#6a5e52", "tail": "#3a332e",
                    "tailTip": "#e8e2d8", "cov": "#3a332e", "covTip": "#4a423a", "gcov": "#3a332e", "gcovTip": "#d8d0c0", "sec": "#3a332e", "secTip": "#e8e2d8",
                    "prim": "#3a332e", "primTip": "#e8e2d8", "tert": "#3a332e", "tertTip": "#e8e2d8", "collar": "#5a504a", "casque": "#b8402c", "casqueHi": "#e0a040",
                    "eye": "#c08a2a"})
d["coats"] = [{"name": "dark, white-tipped wings, red crest"}, {"name": "dark, white-tipped wings, red crest"},
              {"name": "sandy, blue crest", "colors": {"back": "#8a7458", "rump": "#8a7458", "neck": "#9a8466", "head": "#9a8466", "cheek": "#a8927a", "tail": "#8a7458",
                                                      "cov": "#6e5a44", "sec": "#8a7458", "prim": "#8a7458", "tert": "#8a7458", "collar": "#9a8466", "thigh": "#7a6650",
                                                      "casque": "#3a6a8a", "casqueHi": "#8ab8d0", "tailTip": "#3a2e22", "secTip": "#3a2e22", "primTip": "#3a2e22"}},
              {"name": "rufous, barred", "colors": {"back": "#7a4a2a", "rump": "#7a4a2a", "neck": "#8a5a36", "head": "#8a5a36", "cheek": "#9a6a44", "tail": "#7a4a2a",
                                                   "cov": "#5a3420", "sec": "#8a5a36", "secTip": "#2e1a10", "prim": "#8a5a36", "tert": "#8a5a36", "collar": "#8a5a36",
                                                   "thigh": "#6a4024", "casque": "#e0c060", "casqueHi": "#f0e0a0"}}]
d["flags"] = {"print": "bird", "shy": 4, "peck": 0.3}
d.pop("mount", None)
d["dinosaur"] = True   # (a parts frame ignores it; the group marks every dinosaur)
scale_def(d, S)
d["_about"] = ("CITIPATI OSMOLSKAE (2026-12-21, code/tools/creaturegen/rework/extinct2/citipati.py) -- EXTINCT: an oviraptorid theropod of the "
               "Late Cretaceous Gobi of Mongolia (Campanian, ~75 million years ago; the Djadokhta Formation, Ukhaa Tolgod), known from "
               "skeletons BROODING ON NESTS of eggs, the arms spread over them like wings (Oviraptor, the 'egg thief', is its kin; "
               "Gigantoraptor its giant cousin). ~2.9 m, ~80 kg. Built on the gallimimus (an ostrich frame), scaled 0.5: the neck shortened "
               "to an S-curve, a short deep head with a short hooked TOOTHLESS PARROT-LIKE BEAK and a tall rounded CASQUE CREST (thin `ell`s, "
               "as the cassowary's); long feathered arms (the wing feathers drawn out 1.25x) with three claws; long legs; a SHORT TAIL with "
               "a FAN of feathers at its end. Dark with white-tipped wing and tail feathers and a red-and-gold crest; sandy with a blue crest; "
               "rufous. Region: none (extinct; Asia). Written whole by its script; nothing patches it after.")
save("dinosaurs/citipati", d)
index("creatures/dinosaurs/citipati", "creatures/dinosaurs/")
check(["creatures/dinosaurs/citipati"])
tris("creatures/dinosaurs/citipati")
K2 = shape(d, "skull")["c"]
if "--shot" in sys.argv: shot("creatures/dinosaurs/citipati", "citipati", sys.argv[sys.argv.index("--shot") + 1], head=(K2[0] + 0.02, K2[1] + 0.03, 0.4))
