# AMMONITE, DACTYLIOCERAS-LIKE (2026-12-21, rework/extinct2/ammonite.py) -- the coiled, chambered cephalopod of the
# Devonian-to-Cretaceous seas, the index fossil everyone knows: here a Jurassic dactylioceratid-type ammonite, the shell
# ~25 cm across. What makes it an ammonite and not a nautilus: the coil is EVOLUTE -- each whorl only just touches the
# one before, so all the inner whorls show in a wide shallow navel (umbilicus) -- the whorls round and slowly widening
# (the radius only doubling a turn, ~3.5 turns), and the shell RIBBED all over (raised ribs straight across every whorl,
# close-set); the animal in the last whorl small for its shell, without the nautilus's leathery hood: a soft head with
# eyes, a ring of about TEN slender ARMS and the funnel under them. Built on the chambered nautilus (sea/nautilus.json,
# dozen/dlib.py load): its coiled smooth shell and flame stripes swapped for the evolute ribbed coil (laid as ellipsoids
# along a logarithmic spiral, rework/sea2/sl.py chain -- as the nautilus's own was made), its head, eyes, funnel and ten of
# its tentacles kept and shrunk to the smaller aperture, the hood dropped; scaled 1.5. Writes assets/creatures/sea/ammonite.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sea2"))
import sl   # noqa: E402

L0 = 0.2                     # (the nautilus's unit: its shell 0.2 m across; the coil authored at unit diameter, as there)
S = 1.5                      # (-> the shell ~0.25 m across)
d = load("sea/nautilus")
d["name"] = "ammonite"
NPE = [-3e-05 / L0, -0.07951 / L0]          # (the nautilus's aperture centre, unit)
drop(d, r"^(whorl\d+|shoulder\d+|core|navel|flame\d+_\d+|opening|hood|hoodfront|tent(8|9|1\d|2\d|3|4))$")
# ---- 1. the EVOLUTE RIBBED COIL (unit diameter; x forward, y up, the coil's centre at the origin)
W = 2.05                                      # (the whorl's radius grows ~twofold a turn)
B = math.log(W) / (2 * math.pi)
PE = math.radians(-95)
A = 0.372
RT, WZ = 0.33, 0.3                            # (the whorl's half height across the coil, half width: shares of its radius)
TURNS = 3.6
def rc(p): return A * math.exp(B * (p - PE))
def at(p): return [rc(p) * math.cos(p), rc(p) * math.sin(p), 0]
def tang(p): return sl.norm([-math.sin(p) + B * math.cos(p), math.cos(p) + B * math.sin(p), 0])
N = 92
pts = []
for i in range(N + 1):
    p = PE - (TURNS * 2 * math.pi) * (1 - i / N)                 # (even steps of the turn: each link a like share of its whorl)
    q = at(p)
    pts.append(q + [rc(p) * RT, rc(p) * WZ])
sh = sl.chain(pts, "@shell", "whorl", over=1.35, k=0.006)
sh[-1]["r"][0] = round(pts[-1][3] * 0.45, 5); sh[0]["r"][0] = round(pts[0][3] * 0.6, 5)   # (the end links' length their full step otherwise: past the aperture)
# the RIBS: thin raised rings straight across the whorl every ~11 degrees of the turn (closer, by angle, on the inner whorls)
n = 0
p = PE - math.radians(6)
while p > PE - TURNS * 2 * math.pi + 0.5:
    q, t, rr = at(p), tang(p), rc(p)
    sh.append(sl.S("ell", id=f"rib{n}", c=q, r=[0.006 + 0.02 * rr, rr * RT * 1.1, rr * WZ * 1.13], rot=sl.rot_to(t), k=0.002 + 0.006 * rr, color="@rib"))
    n += 1
    p -= math.radians(11.0)
# a faint keel line painted along the venter (the outer rim) and darker colour bands every few ribs
for j in range(0, n, 4):
    s_ = sh[len(pts) + j]
    sh.append(sl.S("ell", id=f"band{j // 4}", c=s_["c"], r=[s_["r"][0] * 1.6, s_["r"][1] * 1.05, s_["r"][2] * 1.05], rot=s_["rot"], k=0.0004, kc=0.006, color="@band", op="paint"))
# the APERTURE: hollowed, facing forward under the coil's front
pe, te = at(PE), tang(PE)
re = rc(PE)
sh.append(sl.S("ell", id="opening", c=sl.add(pe, sl.mul(te, 0.02)), r=[0.03, re * RT * 0.66, re * WZ * 0.64], rot=sl.rot_to(te), k=0.006, color="@inner", op="sub"))
sh.append(sl.S("ell", id="lip", c=sl.add(pe, sl.mul(te, -0.004)), r=[0.012, re * RT * 1.12, re * WZ * 1.14], rot=sl.rot_to(te), k=0.004, color="@rib"))
shell = [r4(sl.scale_shape(s, L0)) for s in sh]
# ---- 2. the soft parts kept from the nautilus, shrunk about its aperture to fit this one (F) and moved onto it
F = 0.62
O = [NPE[0] * L0, NPE[1] * L0]; T = [pe[0] * L0, pe[1] * L0]
def mv(p): return [round(T[0] + (p[0] - O[0]) * F, 5), round(T[1] + (p[1] - O[1]) * F, 5), round(p[2] * F, 5)] + list(p[3:])
for q in shapes(d):
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list): q[k] = mv(q[k])
    if isinstance(q.get("r"), list): q["r"] = [round(v * F, 5) for v in q["r"]]
    for k in ("k", "kc"):
        if k in q: q[k] = round(q[k] * F, 5)
    if "pts" in q:
        # (the arms: shrunk about their roots less than the head -- ammonite arms long for the small body)
        if q["id"].startswith("tent"):
            r0 = q["pts"][0]
            q["pts"] = [mv([r0[0] + (pp[0] - r0[0]) * 1.35, r0[1] + (pp[1] - r0[1]) * 1.35, r0[2] + (pp[2] - r0[2]) * 1.35]) + [round(pp[3] * F * 1.1, 5)] for pp in q["pts"]]
        else:
            q["pts"] = [mv(pp[:3]) + [round(pp[3] * F, 5)] for pp in q["pts"]]
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = mv(e[k])
e["r"] = round(e["r"] * F * 1.1, 5)
for p_ in d["parts"]:
    if p_["id"] in ("tentU", "tentD"): p_["pos"] = mv(p_["pos"])
# (the head fills the aperture -- bigger than the nautilus's shrunk, a little forward -- and the eyes sit on it, inside the lip)
hd = shape(d, "head"); hd["r"] = [round(v * 1.3, 5) for v in hd["r"]]; hd["c"][0] = round(hd["c"][0] + 0.004, 5)
for k in ("at", "from"): e[k] = [round(e[k][0] + 0.003, 5), e[k][1], round(e[k][2] * 0.85, 5)]
st = shape(d, "eyestalk"); st["c"] = [round(st["c"][0] + 0.003, 5), st["c"][1], round(st["c"][2] * 0.85, 5)]
d["sculpt"]["shape"] = shell + d["sculpt"]["shape"]
d["sculpt"]["mesh"] = {"cell": 0.0009, "tris": [16000, 4000]}
# ---- 3. colours, coats, scale
d["colors"].update({"shell": "#c8b08a", "rib": "#b0946c", "band": "#7a5a3a", "inner": "#3a2418", "flesh": "#c8a890", "tent": "#d8bca4", "dark": "#100806"})
for k in ("stripe", "navel", "hood"): d["colors"].pop(k, None)
d["coats"] = [{"name": "tawny, banded"}, {"name": "tawny, banded"},
              {"name": "pale cream", "shell": "#e4d8c0", "rib": "#d0c0a2", "band": "#a88a66"},
              {"name": "dark, rust bands", "shell": "#7a6650", "rib": "#6a5642", "band": "#8a3e22", "flesh": "#b08a74"}]
scale_def(d, S)
d["_about"] = ("AMMONITE, DACTYLIOCERAS-LIKE (2026-12-21, code/tools/creaturegen/rework/extinct2/ammonite.py) -- EXTINCT: an ammonoid cephalopod; "
               "ammonites lived from the Devonian to the end of the Cretaceous (~410-66 million years ago), the index fossils of the Mesozoic; "
               "this one a Jurassic dactylioceratid type (Dactylioceras of the Toarcian, ~180 million years ago; Whitby, Holzmaden). The shell ~25 "
               "cm across. Built on the chambered nautilus (scaled 1.5): its smooth involute shell swapped for an EVOLUTE coil (a logarithmic "
               "spiral of ellipsoids, rework/sea2/sl.py chain, the radius doubling a turn, ~3.6 turns, every inner whorl showing in the wide "
               "shallow navel) RIBBED all over with close raised ribs straight across each whorl and darker colour bands every fourth rib; in "
               "the aperture the nautilus's head, eyes and funnel shrunk to fit, no hood, and a ring of TEN slender ARMS. A slow swimmer. Tawny "
               "with dark bands; pale cream and dark rust-banded coats. Region: none (extinct). Written whole by its script; nothing patches it after.")
save("sea/ammonite", d)
index("creatures/sea/ammonite", "creatures/sea/")
check(["creatures/sea/ammonite"])
tris("creatures/sea/ammonite")
if "--shot" in sys.argv: shot("creatures/sea/ammonite", "ammonite", sys.argv[sys.argv.index("--shot") + 1], head=(pe[0] * L0 * S + 0.04, pe[1] * L0 * S, 0.14))
