# DEINONYCHUS ANTIRRHOPUS (2026-12-21, rework/extinct2/deinonychus.py) -- the "terrible claw", a dromaeosaurid of the
# Early Cretaceous of Montana and Wyoming (Cloverly Formation): ~3.4 m, ~70 kg, the animal behind the films' "raptors".
# A long, low, fairly deep head with a mouthful of curved teeth, a slim S-neck, a stiff tail held straight out, long
# arms with three hooked fingers, and on each foot the big SICKLE CLAW on the second toe held up off the ground;
# FEATHERED (dromaeosaurs had pennaceous feathers): a downy coat over the body, "wings" of long feathers down the
# forearms, a fan of feathers along both sides of the tail. Built on the velociraptor (dozen/dlib.py load; already the
# films' big one) scaled 0.85, the body's skin made feathery (`shag`), feather strips (`feathers`) along the arms, the
# neck and the tail (mlib.py tail_fringe), the head a little deeper. Writes assets/creatures/dinosaurs/deinonychus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *

S = 0.85
d = load("dinosaurs/velociraptor")
d["name"] = "deinonychus"
# ---- 1. the skin: feathery on the body, neck, tail and thighs (the snout, the shins and feet stay scaly)
FEATH = r"^(hips|torso|ribs|spine|belly|boot|chest|breast|tail|tailRoot|tailRidge|tailBelly|neck|nape|throat|cranium|arm|fore|thigh|thighLow)$"
for i in ids(d, FEATH):
    q = shape(d, i)
    if q.get("pat") == "scales": q["pat"] = "shag"
# ---- 2. the head: deeper (Deinonychus' skull deeper and broader than Velociraptor's), the snout less upturned
K = shape(d, "cranium")["c"][:2]
head_scale(d, K, 1.15, fx=1.0)
grow(d, "snout", 1.0, 1.2, 1.1); grow(d, "jaw", 1.0, 1.3, 1.05)
# (the hand claws' hidden stem dropped, as the spinosaurus's: the velociraptor's claw horns run a thin stem up inside
#  the finger and jump to the claw's girth at the knuckle -- a jump that bunches rings and costs ~2k triangles a claw;
#  each now starts at the stem's last point at .8 of the claw's girth)
for i in ("fclaw0", "fclaw1", "fclaw2"):
    P = shape(d, i)["pts"]
    del P[:2]; P[0][3] = round(P[1][3] * 0.8, 4)
# ---- 3. FEATHERS: strips of `feathers` -- a WING along each forearm (long, trailing back and down), a crest of
# plumes down the back of the neck, the TAIL fringe both sides (the rows ride the tail)
def strip(id, pts, L, w, n, color, tip, seed, back=0.55, down=0.75, out=0.25, bone=None):
    rows = []
    for p in pts:
        r = {"at": [round(v, 4) for v in p], "to": [round(p[0] - L * back, 4), round(p[1] - L * down, 4), round(p[2] + math.copysign(L * out, p[2] or 1), 4)],
             "w": w, "up": [0.0, 0.0, 1.0]}
        if bone: r["bone"] = bone
        rows.append(r)
    return {"id": id, "type": "feathers", "rows": rows, "n": n, "outline": "round", "up": [0.0, 0.0, 1.0], "camber": 0.05, "curve": -0.1,
            "seed": seed, "color": color, "tip": tip, "jitter": 0.2, "vary": 0.25}
A, B = shape(d, "fore")["a"], shape(d, "fore")["b"]
E0 = shape(d, "arm")["a"]
wing = []
for side, sg in (("L", 1), ("R", -1)):
    pts = [[E0[0] + (A[0] - E0[0]) * t, E0[1] + (A[1] - E0[1]) * t, sg * (E0[2] + (A[2] - E0[2]) * t)] for t in (0.5, 1.0)] + \
          [[A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, sg * (A[2] + (B[2] - A[2]) * t)] for t in (0.35, 0.7, 1.0)]
    s_ = strip(f"wing{side}", pts, 0.34, 0.075, 10, "@wing", "@wingTip", 61 + (sg < 0), back=0.95, down=0.2, out=0.2)
    s_["rows"] = [dict(r, bone=("armL" if j < 2 else "foreL") if sg > 0 else ("armR" if j < 2 else "foreR")) for j, r in enumerate(s_["rows"])]
    wing.append(s_)
npts = shape(d, "neck")["pts"]
for side, sg in (("L", 1), ("R", -1)):
    rows = [[p[0] - p[3] * 0.5, p[1] + p[3] * 0.6, sg * p[3] * 0.45] for p in npts[1:-1]]
    s_ = strip(f"mane{side}", rows, 0.11, 0.035, 8, "@back", "@wingTip", 71 + (sg < 0), back=0.9, down=0.3, out=0.3)
    s_["rows"] = [dict(r, bone="neck") for r in s_["rows"]]
    wing.append(s_)
tq = shape(d, "tail")["pts"]
TL = sum(math.dist(tq[i][:2], tq[i + 1][:2]) for i in range(len(tq) - 1))
def tp(s):
    acc = 0.0
    for i in range(len(tq) - 1):
        L_ = math.dist(tq[i][:2], tq[i + 1][:2])
        if acc + L_ >= s or i == len(tq) - 2:
            u = min(1.0, max(0.0, (s - acc) / L_)); return [tq[i][0] + (tq[i + 1][0] - tq[i][0]) * u, tq[i][1] + (tq[i + 1][1] - tq[i][1]) * u]
        acc += L_
def trad(s):
    acc = 0.0
    for i in range(len(tq) - 1):
        L_ = math.dist(tq[i][:2], tq[i + 1][:2])
        if acc + L_ >= s or i == len(tq) - 2: u = min(1.0, max(0.0, (s - acc) / L_)); return tq[i][3] + (tq[i + 1][3] - tq[i][3]) * u
        acc += L_
# (mlib.tail_fringe roots its feathers on the tail's axis -- right for a thin bony tail; this tail is thick at the
# root, so the rows here start on its sides: the same feathers, each row's root out at .8 of the tail's girth)
fr = tail_fringe("tailFeather", tp, TL, [(TL * f, 0.14 + 0.32 * f, 0.075) for f in (0.28, 0.45, 0.6, 0.74, 0.86, 0.97)],
                 color="@wing", tip="@wingTip", n=12, droop=0.06, bone="tail")
for q in fr:
    for r in q["rows"]:
        z = trad(max(0.0, -(r["at"][0] - tq[0][0]))) * 0.8 * (1 if r["at"][2] > 0 else -1)
        r["at"][2] = round(z, 4); r["to"][2] = round(r["to"][2] + z, 4)
wing += fr
d["sculpt"]["shape"] += [r4(w) for w in wing]
# ---- 4. scale, colours, coats
scale_def(d, S)
recolor(d, body="#6a5038", front="#6a5038", neck="#6a5038", head="#6e5a40", muzzle="#6e5a40", leg="#5e4a34", foot="#3e3226", tail="#6a5038",
        back="#3e2c1e", flank="#7e6246", belly="#cdb898", lip="#6a5640", brow="#4e3a28", eye="#d8a02a", wing="#4a3424", wingTip="#22160e")
d["coats"] = [{"name": "brown, dark wings"}, {"name": "brown, dark wings"},
              {"name": "dark grey, white-tipped", "body": "#4e4c48", "front": "#4e4c48", "neck": "#4e4c48", "head": "#5a5650", "muzzle": "#5a5650", "leg": "#4a4640",
               "tail": "#4e4c48", "back": "#2e2c2a", "flank": "#5e5a54", "belly": "#c8c4ba", "lip": "#56524c", "brow": "#3a3834", "wing": "#3a3836", "wingTip": "#e8e4da"},
              {"name": "rufous", "body": "#8a5a36", "front": "#8a5a36", "neck": "#8a5a36", "head": "#7e5434", "muzzle": "#7e5434", "leg": "#6e4a30", "tail": "#8a5a36",
               "back": "#5a3420", "flank": "#9a6a44", "belly": "#dcc4a0", "lip": "#7a5638", "brow": "#5a3a24", "wing": "#5a3420", "wingTip": "#1e1610"}]
d["_about"] = ("DEINONYCHUS ANTIRRHOPUS (2026-12-21, code/tools/creaturegen/rework/extinct2/deinonychus.py) -- EXTINCT: a dromaeosaurid theropod of the "
               "Early Cretaceous of North America (Aptian-Albian, ~115-108 million years ago; the Cloverly Formation of Montana and Wyoming), the "
               "real animal behind the films' 'raptors'. ~3.4 m, ~70 kg. Built on the velociraptor (the films' big one), scaled 0.85: the head "
               "deeper, the curved teeth, the long three-fingered arms, the stiff tail held out straight, the big SICKLE CLAW held up on each "
               "foot -- and FEATHERED: the body, neck, thighs and tail in a downy coat (`shag`), wings of long feathers down the forearms, a "
               "plume crest down the neck and a fan of feathers along both sides of the tail (`feathers`). Brown with dark-tipped "
               "wings; dark grey white-tipped and rufous coats. Region: none (extinct; North America). Written whole by its script; nothing patches it after.")
save("dinosaurs/deinonychus", d)
index("creatures/dinosaurs/deinonychus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/deinonychus"])
tris("creatures/dinosaurs/deinonychus")
if "--shot" in sys.argv: shot("creatures/dinosaurs/deinonychus", "deinonychus", sys.argv[sys.argv.index("--shot") + 1], head=((K[0] + 0.12) * S, K[1] * S, 0.5))
