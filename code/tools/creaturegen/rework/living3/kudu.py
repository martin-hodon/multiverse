# THE GREATER KUDU (Tragelaphus strepsiceros; 2026-12-21, rework/living3/kudu.py). What makes it a kudu, not an impala:
# BIG (the bull 1.45 m at the shoulder, 2.2 m long, the cow 1.15 m), long-legged and slender, the back rising to a slight
# hump over the shoulders; GREY-BROWN (the cow a warmer fawn) with 6-9 thin WHITE STRIPES down the flanks from a white
# line along the spine, a short CREST of hair along the back; a long neck, the bull with a FRINGE of long hair hanging
# along the throat; a long narrow head with a WHITE CHEVRON between the eyes, white CHEEK SPOTS and a white upper lip;
# BIG ROUND EARS; the bull's long OPEN SPIRAL HORNS (2.5 turns, ~1.2 m along the curve, ivory tipped); a bushy tail,
# white beneath, the tip dark; the legs fawn, darker at the knees. Base: the impala (deer frame) at 1.55, reshaped.
# Coats: bull (horns, fringe), cow (variant `cow`: hornless, no fringe, warmer, .8).
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigC_lib import *        # noqa: F401,F403  (load, frame, ev, shapes, shape, grow, move, over, add, drop, save, scale_sculpt ...)
from l3lib import check, face, index

PATH = "mammals/greater-kudu"
F = 1.55
d = load("mammals/impala")
d["name"] = "greater-kudu"
d["params"] = {"s": round(0.74 * F, 4), "bulk": 0.86, "horns": True}
scale_sculpt(d["sculpt"], F)
d["shy"] = 18; d["graze"] = 0.9   # (a browser: the head held higher, less grazing)
drop(d, "tuft", "tailStripe", "rumpB", "rumpW", "gland", "browW", "rumpPatch", "horn0")

# ---- the trunk: the withers raised a little (a slight hump), the chest deeper, the loin a touch lower
grow(d, "withers", 1.1, 1.35, 1.05); move(d, "withers", 0.02, 0.03, 0)
grow(d, "chest", 1.0, 1.08, 1.0); move(d, "chest", 0, -0.01, 0)
grow(d, "girth", 1.0, 1.1, 1.0); move(d, "girth", 0, -0.015, 0)
move(d, "loin", 0, -0.012, 0); move(d, "rump", 0, -0.008, 0)
grow(d, "neck", 1.06, 0.94, 0.95); grow(d, "neckBase", 1.0, 1.0, 0.96)

# ---- the head: longer and narrower (the face drawn forward about the cranium)
cr = shape(d, "cranium")["c"]
LX = 0.05
for s in shapes(d):
    if s.get("bone") == "head" and s["id"] not in ("cranium",):
        for k in ("c", "a", "b"):
            if k in s and s[k][0] > cr[0] + 0.02: s[k] = [s[k][0] + LX * min(1, (s[k][0] - cr[0]) / 0.2), s[k][1] - 0.4 * LX * min(1, (s[k][0] - cr[0]) / 0.2), s[k][2] * 0.92]
grow(d, "face", 1.0, 0.95, 0.9)
# ---- the BIG ROUND EARS: the impala's fins widened about their root's line, rounder at the tip
for s in shapes(d):
    if s.get("type") == "fin" and s.get("id") == "ear":
        r0 = [(s["root"][0][j] + s["root"][1][j]) / 2 for j in range(3)]
        tip = s["edge"][s["corners"][0]]
        ax = [tip[j] - r0[j] for j in range(3)]; L = math.sqrt(sum(v * v for v in ax)); ax = [v / L for v in ax]
        def W(p):
            q = [p[j] - r0[j] for j in range(3)]; t = sum(q[j] * ax[j] for j in range(3)); perp = [q[j] - t * ax[j] for j in range(3)]
            f = 1.0 + 0.8 * math.sin(math.pi * min(1, max(0, t / L)) * 0.85)
            return [r0[j] + ax[j] * t * 1.05 + perp[j] * f for j in range(3)]
        s["edge"] = [W(p) for p in s["edge"]]; s.pop("corners", None)
        s["tip"] = "@earTip"; s["tipAt"] = 0.9

# ---- the face marks: the WHITE CHEVRON between the eyes, white CHEEK SPOTS, the white upper lip and chin
e = d["sculpt"]["eyes"]; fc = shape(d, "face")
ex, ey = e["at"][0], e["at"][1]
for i, sgn in enumerate((1, -1)):
    pass
for j in range(6):   # the chevron: two arms from the eyes' inner corners meeting on the bridge ahead of them
    t = j / 5
    x = ex + 0.01 + t * 0.05
    ta = max(0, min(1, (x - fc["a"][0]) / (fc["b"][0] - fc["a"][0])))
    ytop = fc["a"][1] + (fc["b"][1] - fc["a"][1]) * ta + (fc["ra"] + (fc["rb"] - fc["ra"]) * ta) * 0.95
    y = (ey + 0.006) * (1 - t) + ytop * t; z = e["at"][2] * (1 - t) * 0.8
    add(d, {"id": f"chev{j}", "type": "ell", "op": "paint", "bone": "head", "c": [round(x, 4), round(y, 4), round(z, 4)], "r": [0.013, round(0.008 + 0.035 * t, 4), round(0.022 - 0.006 * t, 4)],
            "rot": [0, 0, -30], "kc": 0.003, "color": "@white", "mirror": True})
add(d, {"id": "cheekSpot", "type": "ell", "op": "paint", "bone": "head", "c": [round(ex + 0.03, 4), round(ey - 0.06, 4), round(e["at"][2] + 0.005, 4)],
        "r": [0.013, 0.011, 0.03], "kc": 0.003, "color": "@white", "mirror": True})
add(d, {"id": "cheekSpot2", "type": "ell", "op": "paint", "bone": "head", "c": [round(ex + 0.06, 4), round(ey - 0.075, 4), round(e["at"][2] - 0.004, 4)],
        "r": [0.009, 0.008, 0.03], "kc": 0.003, "color": "@white", "mirror": True})
for i in ("lip", "chin", "chinW"): over(d, i, color="@white")
for i in ("throatW", "throatW2"): over(d, i, color="@throat")

# ---- the WHITE BODY STRIPES: thin, down the flank from the spine, slightly raked back; and the white spinal line
def top_y(x):   # the back's height at x: the highest trunk ell (unrotated reading) over x
    best = 0
    for q in shapes(d):
        if q.get("type") != "ell" or q.get("bone") or q.get("op") or q.get("mirror"): continue
        dx = (x - q["c"][0]) / q["r"][0]
        if abs(dx) < 1: best = max(best, q["c"][1] + q["r"][1] * math.sqrt(1 - dx * dx))
    return best
for i in range(9):
    x = 0.46 - 0.13 * i
    yt = top_y(x)
    add(d, {"id": f"stripe{i}", "type": "ell", "op": "paint", "c": [round(x, 4), round(yt - 0.17, 4), 0.0], "r": [0.012, 0.19 - 0.008 * abs(i - 4), 0.4],
            "rot": [0, 0, -4 - 1.5 * i], "kc": 0.004, "color": "@stripe"})
add(d, {"id": "spineLine", "type": "tube", "op": "paint", "pts": [[round(x, 4), round(top_y(x) - 0.004, 4), 0, 0.011] for x in (0.3, 0.1, -0.1, -0.3, -0.5, -0.7)],
        "kc": 0.003, "color": "@stripe"})
print("back", [round(top_y(x), 3) for x in (0.4, 0.2, 0, -0.2, -0.4, -0.6, -0.8)])

# ---- the CREST: a short mane along the back of the neck and the spine; the bull's THROAT FRINGE
nk = shape(d, "neck"); th = math.radians(nk["rot"][2]); u = (math.cos(th), math.sin(th)); n = (math.sin(th), -math.cos(th))
a, b = nk["r"][0], nk["r"][1]
for i in range(7):
    s_ = -0.9 + 1.6 * i / 6
    p = [nk["c"][0] + u[0] * a * s_ - n[0] * b * 0.92, nk["c"][1] + u[1] * a * s_ - n[1] * b * 0.92]
    add(d, {"id": f"crest{i}", "type": "ell", "bone": "neck", "c": [round(p[0], 4), round(p[1], 4), 0], "r": [0.05, 0.02, 0.012], "rot": [0, 0, round(nk["rot"][2] - 90 + 90, 1)],
            "k": 0.012, "color": "@crest", "hair": 0.8})
for i in range(13):
    s_ = -0.85 + 1.6 * i / 12
    p = [nk["c"][0] + u[0] * a * s_ + n[0] * b * 0.85, nk["c"][1] + u[1] * a * s_ + n[1] * b * 0.85]
    L = 0.06 + 0.04 * math.sin(math.pi * i / 12)
    add(d, {"id": f"fringe{i}", "type": "ell", "bone": "neck", "c": [round(p[0] + 0.004, 4), round(p[1] - L * 0.55, 4), 0], "r": [0.03, L, 0.018], "rot": [0, 0, -10],
            "k": 0.022, "kc": 0.008, "color": "@fringe", "hair": 1, "when": "horns"})

# ---- the bull's SPIRAL HORNS: an open helix, 2.5 turns, round a line raked back, up and out; ivory tips
cr = shape(d, "cranium")["c"]
base = [cr[0] + 0.035, cr[1] + 0.075, 0.042]
from hornlib import spiral_horn   # (living3/hornlib.py)
pts = spiral_horn(base, [-0.5, 0.75, 0.48], 0.86, 2.5, lambda t: 0.012 + 0.06 * math.sin(math.pi * min(1, t * 1.05) * 0.62) - 0.01 * t, 0.034)
add(d, {"id": "horn", "type": "horn", "bone": "head", "pts": pts, "color": "@hornc", "mirror": True, "pat": "ridges", "when": "horns",
        "bands": [[0.88, 1.0, "@hornTip"]], "fair": 0.012})

# ---- the tail: bushy, white beneath, the tip dark
over(d, "tail", color="@tail"); grow(d, "tail", 1.25, 1.2, 1.25)
add(d, {"id": "tailTip", "type": "ell", "op": "paint", "bone": "tail", "c": shape(d, "tail")["c"][:2] + [0], "r": [0.05, 0.035, 0.05], "kc": 0.01,
        "color": "@black"})
grow(d, "tailTip", 1, 1, 1); move(d, "tailTip", -0.03, -0.08, 0)

d["colors"].update({"body": "#8c7c68", "front": "#8c7c68", "neck": "#857462", "head": "#7a6a58", "muzzle": "#6a5a4a", "ear": "#86725e",
                    "earIn": "#cfc4b2", "earTip": "#3a2e24", "leg": "#7c6c5a", "upleg": "#827260", "limb": "#8c7c68", "back": "#7a6a58",
                    "belly": "#a39684", "throat": "#857462", "throatW": "#efe8dc", "white": "#f2ede4", "stripe": "#f2ede4", "patch": "#f2ede4",
                    "tail": "#7a6a58", "tailc": "#7a6a58", "crest": "#5e5244", "fringe": "#5a4c3e", "hornc": "#4a3e32", "hornTip": "#e8dcc4",
                    "chin": "#f2ede4", "brow": "#f2ede4", "black": "#1e1a16", "foot": "#1e1a18"})
d["coats"] = [{"name": "grey bull"}, {"name": "grey bull"}, {"name": "brown", "body": "#94806a", "front": "#94806a", "limb": "#94806a", "neck": "#8a7662"}]
d["variants"] = {"cow": {"scale": 0.8, "params": {"horns": False},
                         "colors": {"body": "#a68664", "front": "#a68664", "limb": "#a68664", "neck": "#9c7e5e", "head": "#94765a", "back": "#957658", "upleg": "#9c7e5e"}}}
d["_variants"] = "VARIANTS: `cow` -- .8, hornless, no throat fringe, a warmer fawn coat"
d["sculpt"]["_about"] = "the greater kudu, from the impala's sculpt at 1.55 (rework/living3/kudu.py)"
d["sculpt"]["mesh"]["tris"] = [9000, 2600]
# (2026-12-21: the impala's countershade `low` tone (@belly below lowAt) whitened the kudu's legs: dropped, the legs take the body's grey-brown)
for k in ("low", "lowAt"): d["sculpt"].get("shade", {}).pop(k, None)
# the shanks a little stouter (the impala's were spindly at kudu size)
for s_ in d["sculpt"]["shape"]:
    if s_["id"] in ("cannon", "hcannon", "fetlock", "hfetlock", "pastern", "hpastern", "tendon", "htendon") and s_.get("type") == "cone":
        s_["ra"] = round(s_["ra"] * 1.15, 5); s_["rb"] = round(s_["rb"] * 1.15, 5)
d["sculpt"]["mesh"]["focus"] = {"head": 5}
d["_about"] = ("THE GREATER KUDU (Tragelaphus strepsiceros; 2026-12-21, code/tools/creaturegen/rework/living3/kudu.py): built from the impala "
               "(deer frame and sculpt) at 1.55 and reshaped -- the bull 1.45 m at the shoulder, long-legged and slender with a slight "
               "hump over the withers; grey-brown with nine thin white stripes down the flanks from a white spinal line, a short dark "
               "crest along the neck and back, the bull's fringe of long hair down the throat; a long narrow head with a white chevron "
               "between the eyes, white cheek spots, a white lip and chin; big round ears; the bull's long open spiral horns (2.5 "
               "turns, ivory tipped); a bushy tail with a dark tip. Variant `cow`: .8, hornless, no fringe, a warmer fawn. "
               "Written whole by its script.")
save(PATH, d)
index("creatures/" + PATH, "creatures/mammals/")
check("creatures/" + PATH)
if "--shot" in sys.argv:
    face("creatures/" + PATH, "greater-kudu", e["at"][0] + 0.05, e["at"][1] + 0.05, 0.75, views="side,q")
