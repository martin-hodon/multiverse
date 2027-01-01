# THE GERENUK (Litocranius walleri; 2026-12-21, rework/living3/gerenuk.py). What makes it a gerenuk, not an impala: the
# VERY LONG THIN NECK carried steeply up (the giraffe-gazelle), a SMALL WEDGE HEAD, BIG rounded ears, long thin legs; a
# RED-BROWN SADDLE over the back above paler fawn sides, the belly white; a WHITE EYE RING, white lips and chin; the buck's
# short stout horns (S/lyre: back, then the tips hooked forward), the doe hornless; a short tail with a black tuft. 0.95 m
# at the shoulder. Base: the impala (deer frame and sculpt) at 1.05, the neck lengthened ~1.7x and raised to ~58 degrees.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigC_lib import *        # noqa: F401,F403
from l3lib import check, face, index

PATH = "mammals/gerenuk"
F = 1.05
S = 0.74 * F
d = load("mammals/impala")
d["name"] = "gerenuk"
d["params"] = {"s": round(S, 4), "bulk": 0.78, "horns": True}
scale_sculpt(d["sculpt"], F)
d["shy"] = 16; d["graze"] = 0.6
drop(d, "tuft", "tailStripe", "rumpB", "rumpPatch", "gland")

# ---- THE LONG NECK: the head end of the neck moved by D (in s units) -- the rig's head points as expressions
NR, NE = (0.630, 1.030), (0.948, 1.350)
L0 = math.hypot(NE[0] - NR[0], NE[1] - NR[1]); L1 = L0 * 1.75; A = math.radians(58)
NE2 = (NR[0] + L1 * math.cos(A), NR[1] + L1 * math.sin(A))
D = (NE2[0] - NE[0], NE2[1] - NE[1]); Dm = (D[0] * S, D[1] * S)
def shift(v, ix, iy):
    v = list(v); v[ix] = f"{v[ix]}+{D[0]:.4f}*s"; v[iy] = f"{v[iy]}+{D[1]:.4f}*s"; return v
d["neck"] = shift(d["neck"], 3, 4); d["neck"][6] = "0.13*s*bulk"; d["neck"][7] = "0.09*s*bulk"
d["head"] = shift(d["head"], 0, 1)
m = shift(d["muzzle"], 0, 1); d["muzzle"] = shift(m, 3, 4)
d["nose"] = shift(d["nose"], 0, 1)
e_ = shift(d["ears"], 0, 1); d["ears"] = shift(e_, 3, 4)
d["eyes"] = shift(d["eyes"], 0, 1)
for s in shapes(d):
    if s.get("bone") in ("head", "earL", "earR"): move(d, s["id"], Dm[0], Dm[1], 0)
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [e[k][0] + Dm[0], e[k][1] + Dm[1], e[k][2]]
# the neck shapes: the main ell stretched along the new line, thinner; a second ell for the upper neck
nk = shape(d, "neck"); deg = math.degrees(A)
c0 = nk["c"]
nk["c"] = [round(c0[0] + Dm[0] * 0.5, 4), round(c0[1] + Dm[1] * 0.5, 4), 0]; nk["r"] = [round(nk["r"][0] * 1.45, 4), round(nk["r"][1] * 0.72, 4), round(nk["r"][2] * 0.78, 4)]
nk["rot"] = [0, 0, round(deg, 2)]
add(d, {"id": "neckUp", "type": "ell", "bone": "neck", "c": [round(c0[0] + Dm[0] * 0.92, 4), round(c0[1] + Dm[1] * 0.92, 4), 0],
        "r": [round(0.16 * F, 4), round(0.052 * F, 4), round(0.046 * F, 4)], "rot": [0, 0, round(deg + 4, 2)], "k": round(0.03 * F, 4), "color": "@body"}, after="neck")
move(d, "throat", Dm[0] * 0.8, Dm[1] * 0.8, 0); grow(d, "throat", 0.75)
move(d, "throatW", Dm[0], Dm[1], 0); grow(d, "throatW", 0.8)
grow(d, "neckBase", 0.9, 0.9, 0.85)
# ---- the SMALL WEDGE HEAD: the head shapes shrunk about the cranium, the face a little longer
cr = shape(d, "cranium")["c"][:]
HS = 0.86
for s in shapes(d):
    if s.get("bone") in ("head",) and s.get("type") in ("ell", "cone"):
        for k in ("c", "a", "b"):
            if k in s: s[k] = [round(cr[j] + (s[k][j] - cr[j]) * HS * (1.08 if j == 0 else 1), 4) for j in range(3)]
        if "r" in s: s["r"] = [round(v * HS, 4) for v in s["r"]]
        for k in ("ra", "rb"):
            if k in s: s[k] = round(s[k] * HS, 4)
for k in ("at",):
    e[k] = [round(cr[j] + (e[k][j] - cr[j]) * HS * (1.08 if j == 0 else 1), 4) for j in range(3)]
e["from"] = [round(e["at"][0] + 0.012, 4), round(e["at"][1] - 0.025, 4), 0.0]
e["r"] = round(e["r"] * 1.05, 4)
# the horns: shorter (the buck's ~30 cm), stouter, about their base
h = shape(d, "horn0"); b0 = h["pts"][0]
h["pts"] = [[round(b0[j] + (p[j] - b0[j]) * 0.4, 4) for j in range(3)] + [round(p[3] * 1.35, 4)] + p[4:] for p in h["pts"]]
for j in range(3):
    pass
move(d, "horn0", (cr[0] - b0[0]) * (1 - HS) * 0.5, 0, 0)
# ---- BIG rounded EARS (the impala's leaves widened about their root line, a touch longer)
for s in shapes(d):
    if s.get("type") == "fin" and s.get("id") == "ear":
        r0 = [(s["root"][0][j] + s["root"][1][j]) / 2 for j in range(3)]
        tip = s["edge"][s["corners"][0]] if "corners" in s else max(s["edge"], key=lambda p: sum((p[j] - r0[j]) ** 2 for j in range(3)))
        ax = [tip[j] - r0[j] for j in range(3)]; L = math.sqrt(sum(v * v for v in ax)); ax = [v / L for v in ax]
        def W(p):
            q = [p[j] - r0[j] for j in range(3)]; t = sum(q[j] * ax[j] for j in range(3)); perp = [q[j] - t * ax[j] for j in range(3)]
            f = 1.0 + 0.55 * math.sin(math.pi * min(1, max(0, t / L)) * 0.85)
            return [r0[j] + ax[j] * t * 1.1 + perp[j] * f for j in range(3)]
        s["edge"] = [W(p) for p in s["edge"]]; s.pop("corners", None)
        s["tip"] = "@earTip"; s["tipAt"] = 0.93
# ---- slimmer legs
for s in shapes(d):
    b = s.get("bone") or ""
    if b.startswith("leg"):
        if isinstance(s.get("r"), list): s["r"] = [s["r"][0], s["r"][1], round(s["r"][2] * 0.88, 4)] if s.get("type") == "ell" else s["r"]
        for k in ("ra", "rb"):
            if k in s: s[k] = round(s[k] * 0.88, 4)
# the long neck fawn (out of the back's shade: the saddle is the back's only)
for i in ("neck", "neckUp", "neckBase"): over(d, i, color="@neck")
# ---- the WHITE EYE RING; the tail's black tuft
add(d, {"id": "eyeRing", "type": "ell", "op": "paint", "bone": "head", "c": [round(e["at"][0] - 0.002, 4), round(e["at"][1], 4), round(e["at"][2], 4)],
        "r": [0.022, 0.017, 0.02], "kc": 0.003, "color": "@ring", "mirror": True})
tl = shape(d, "tail")
add(d, {"id": "tailTip", "type": "ell", "op": "paint", "bone": "tail", "c": [round(tl["c"][0] - 0.02, 4), round(tl["c"][1] - 0.06, 4), 0], "r": [0.04, 0.03, 0.04],
        "kc": 0.008, "color": "@black"})
d["colors"].update({"body": "#c89a6c", "front": "#c89a6c", "neck": "#c08e5e", "head": "#a8703e", "back": "#8a4a26", "upleg": "#b8875a",
                    "leg": "#c09264", "limb": "#c2925e", "throat": "#c0905e", "tailc": "#b07a4a", "ring": "#f4efe6"})
d["coats"] = [{"name": "red saddle"}, {"name": "red saddle"}, {"name": "pale", "back": "#9c5e34", "body": "#d2ac80", "front": "#d2ac80", "neck": "#c48e5e"}]
d["variants"] = {"doe": {"scale": 0.92, "params": {"horns": False}}}
d["_variants"] = "VARIANTS: `doe` -- hornless, a little smaller"
d["sculpt"]["_about"] = "the gerenuk, from the impala's sculpt at 1.05, the neck lengthened (rework/living3/gerenuk.py)"
d["_about"] = ("THE GERENUK (Litocranius walleri; 2026-12-21, code/tools/creaturegen/rework/living3/gerenuk.py): built from the impala (deer "
               "frame and sculpt) at 1.05 -- 0.95 m at the shoulder, slender and long-legged, the VERY LONG THIN NECK carried steeply up, a "
               "small wedge head, big rounded black-tipped ears; a red-brown saddle over paler fawn sides, a white belly; a white eye ring, "
               "white lips and chin; the buck's short stout S-curved horns, the tips hooked forward; a short tail with a black tuft. "
               "Variant `doe`: hornless. Written whole by its script.")
save(PATH, d)
index("creatures/" + PATH, "creatures/mammals/")
check("creatures/" + PATH)
if "--shot" in sys.argv:
    face("creatures/" + PATH, "gerenuk", e["at"][0] + 0.04, e["at"][1] + 0.03, 0.55, views="side,q")
