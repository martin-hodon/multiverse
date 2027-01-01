# THE CLOUDED LEOPARD (Neofelis nebulosa; 2026-12-21, rework/living4/clouded_leopard.py), reshaped from the leopard (cat
# frame, the tiger's sculpt; carn/clib.py region maps) the way living3/jaguar.py is. What makes it a clouded leopard:
# the CLOUDS -- big irregular blotches, each darker than the grey-ochre ground and edged in black (the rear and lower
# edge heaviest), parted by a pale net, in slanting rows down the flanks; two broad black BARS down the nape and neck
# and dotted lines along the spine; solid black spots on the head, legs and white belly; a VERY LONG, thick, plush
# TAIL (nearly the body's length) ringed in black; SHORT stout legs on broad paws (a climber), the hind ones longer; a
# long, low-slung skull. Small: 11-23 kg, ~0.9 m head-body, 0.5 m at the shoulder (the leopard x .75, scaleBy).
# Variant: the OCELOT (Leopardus pardalis), the same cloud-chain coat on a golden ground, smaller (a stand-in: it
# keeps this long tail).
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "carn")); sys.path.insert(0, os.path.join(HERE, "..", "..", "herps"))
from clib import load, save, shapes, shape, region, map_shape, lift, tail_arc, tail_sweep, grow, move, drop, add, head_scale   # noqa: E402
from dabs import Dabs   # noqa: E402
import l4lib   # noqa: E402

d = load("mammals/leopard")
d["name"] = "clouded-leopard"
d.pop("variants", None)
# ---- SHORT stout legs, the hind longer: the trunk lowered, more in front
lift(d, -0.04, -0.02)
for s in shapes(d):
    if region(s) in ("fore", "hind"):
        if s.get("type") == "cone": s["ra"] *= 1.1; s["rb"] *= 1.12
        if s.get("type") == "tube": s["pts"] = [p[:3] + [p[3] * 1.1] for p in s["pts"]]
grow(d, "paw", 1.12, 1.0, 1.15); grow(d, "hpaw", 1.1, 1.0, 1.12)
# ---- the head: long and low -- a little longer, flatter on top
head_scale(d, 1.0, fv=[1.08, 0.95, 0.96])
drop(d, "^tear")
# ---- the TAIL: very long, thick and plush, ringed black
root = [d["rear"][0] - d["rear"][3] * 0.95, d["rear"][1] + 0.03]
tail_arc(d, root, 0.62, -0.25, -1.75, 0.05, 0.045, n=6, sway=14, speed=0.7)
bands = []
for i in range(9):
    t0 = 0.12 + i * 0.094
    bands.append([round(t0, 3), round(t0 + 0.035 + 0.012 * i / 8, 3), "@black"])
bands.append([0.95, 1.0, "@black"])
tail_sweep(d, lambda t: 0.05 - 0.008 * t, m=16, k=0.026, kc=0.01, hair=1, color="@tail", bands=bands)
# ---- the COAT: no leopard rosettes on the trunk (the clouds below); legs, head, neck sides keep the solid spots
for s in shapes(d):
    if s.get("pat") == 18:
        if region(s) in ("fore", "hind"): s["pat"] = 21
        else: s.pop("pat"); s.pop("frame", None)
    if s.get("id") == "neck": s.pop("pat", None); s.pop("frame", None)
d["sculpt"]["patScale"] = 0.36
d["sculpt"]["keep"] = []
C = {i: shape(d, i)["c"] for i in ("rump", "loin", "chest")}
AX = sorted([(C[i][0], C[i][1]) for i in C]) + [(shape(d, "neck")["c"][0], shape(d, "neck")["c"][1])]
def axis(x):
    for (x0, y0), (x1, y1) in zip(AX, AX[1:]):
        if x <= x1 or (x1, y1) == AX[-1]:
            t = (x - x0) / (x1 - x0); return [x, y0 + (y1 - y0) * t, 0.0]
R0 = 0.12
rng = random.Random(17)
M = Dabs(axis_fn=axis, id="cloud", soft=0.2)
x_lo, x_hi = AX[0][0] - 0.16, AX[2][0] + 0.2
# CLOUDS: three slanting rows down the flank (the top row longest), the shoulder and haunch rows shorter
l4lib.cloud_dabs(M, rng, x_lo, x_hi, R0, rows=[(0.075, 0.15, 0.05, -12), (0.155, 0.13, 0.065, -25), (0.235, 0.1, 0.06, -30)], gap=0.028,
                 skip=lambda x, u: u > 0.2 and (x > x_hi - 0.03 or x < x_lo + 0.03))
# the NECK BARS: two broad black bars from behind the ears down the nape onto the shoulders, a thinner pair below them
for ph, w in ((12, 0.02), (36, 0.014)):
    M.stroke([(AX[-1][0] + 0.1, ph), (AX[-1][0], ph + 2), (AX[2][0] + 0.12, ph + 3), (AX[2][0], ph + 4)], w, "@black", mirror=True)
# (and as paints laid straight on the nape, where the trunk axis's rays no longer meet it square: two broad bars and a
#  thinner pair outside them, from behind the ears back onto the withers)
for j, (zz, w, dy) in enumerate(((0.026, 0.011, 0.0), (0.062, 0.008, -0.035))):
    for i in range(7):
        t = i / 6; x = 0.53 - 0.27 * t; y = 0.635 - 0.04 * t + dy
        add(d, {"id": f"nape{j}_{i}", "type": "ell", "op": "paint", "bone": "neck" if x > 0.4 else None, "c": [round(x, 4), round(y, 4), zz],
                "r": [0.028, 0.06, w], "kc": 0.004, "color": "@black", "mirror": True})
for q in shapes(d):
    if q["id"].startswith("nape") and q.get("bone") is None: q.pop("bone")
# the SPINE: a broken line of black dashes
x = AX[2][0]
while x > x_lo:
    M.spot(x, 0, 0.026, 0.013, "@black", rot=0); x -= 0.06
for q in M.shapes(): shapes(d).append(q)
d["colors"] = {"body": "#b0a07e", "muzzle": "#e6dcc6", "ear": "#1e1814", "leg": "#ab9b7a", "eye": "#b0a050", "nose": "#8a6458",
               "back": "#a49272", "tuft": "#b0a07e", "tail": "#a99a78", "white": "#ece6da", "cream": "#ddd2bc", "pale": "#cbbd9c",
               "black": "#16120e", "tear": "#4a3c2a", "cloud": "#7d6a4c"}
d["coats"] = [{"name": "grey-ochre"}, {"name": "grey-ochre"},
              {"name": "tawny", "body": "#c0a274", "back": "#b29466", "leg": "#b8996c", "tail": "#b4976a", "tuft": "#c0a274", "cloud": "#8a6c46"},
              {"name": "grey", "body": "#a8a28e", "back": "#9c9682", "leg": "#a29c88", "tail": "#a09a86", "tuft": "#a8a28e", "cloud": "#6c6656"}]
d["variants"] = {"ocelot": {"scale": 0.72, "colors": {"body": "#c8a466", "back": "#bc965a", "leg": "#c4a062", "tail": "#c09c60", "tuft": "#c8a466",
                                                       "cloud": "#a87a3e", "muzzle": "#f0e4cc", "white": "#f4efe4", "eye": "#b0a040"}}}
d["scaleBy"] = 0.75
d["_about"] = ("THE CLOUDED LEOPARD, Neofelis nebulosa (2026-12-21, code/tools/creaturegen/rework/living4/clouded_leopard.py): reshaped "
               "from the leopard (cat frame, the tiger's sculpt) with carn/clib.py and scaled .75 (scaleBy) -- SHORT stout legs on broad "
               "paws, a long low head; a VERY LONG, thick, plush TAIL (one sweep) with nine black rings and a black tip. The coat: big "
               "CLOUDS (l4lib.cloud_dabs) in three slanting rows down the flank, each darker than the grey-ochre ground and edged in "
               "black, heaviest behind and below, parted by the pale net; two black BARS down the nape and neck, a dashed spine line, "
               "solid spots on head, legs and the white belly. 0.9 m head-body. Coats: grey-ochre, tawny, grey; variant: OCELOT "
               "(golden, smaller; a stand-in that keeps the long tail). Region: india (Himalayan foothills, Assam) and china "
               "(the south: Yunnan to Guangdong).")
save("mammals/clouded-leopard", d)
hd = d["head"]
l4lib.finish("creatures/mammals/clouded-leopard", "creatures/mammals/", head=(hd[0] * 0.75 + 0.05, hd[1] * 0.75, 0.45))
