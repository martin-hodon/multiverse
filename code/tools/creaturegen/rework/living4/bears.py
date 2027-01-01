# THE SUN BEAR and THE SPECTACLED BEAR (2026-12-21, rework/living4/bears.py): both reshaped from the brown bear (its rig,
# sculpt and claws; carn/clib.py) the way living3/sloth_bear.py is -- the two small bears the set lacked.
#  SUN BEAR (Helarctos malayanus): the smallest bear, 1.2-1.5 m, 0.7 m at the shoulder, 30-60 kg; a SLEEK, short, glossy
#   black coat; a SHORT broad PALE orange-buff MUZZLE; small ROUND ears set low; a GOLDEN-CREAM U/crescent CHEST mark;
#   big inturned forepaws with long sickle CLAWS (a climber, bow-legged); no hump, the back level.
#  SPECTACLED BEAR (Tremarctos ornatus): 1.5-1.8 m, 0.75 m at the shoulder; a shaggy black-brown coat; the SHORTEST
#   muzzle of the bears; CREAM "SPECTACLES" -- rings round the eyes running down the muzzle's sides onto the throat and a
#   cream bib on the chest (every bear's its own; this one's ringed nearly round); a round head, small ears.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import load, save, shapes, shape, region, map_shape, snout, scale_def, lift, ear_fin, grow, move, drop, over, add, paint, head_scale   # noqa: E402
import l4lib   # noqa: E402

def base(name, f, muz):
    d = load("mammals/bear"); d["name"] = name; d.pop("variants", None)
    scale_def(d, f)
    grow(d, "hump", 1.0, 0.6, 0.85); move(d, "hump", 0, -0.06 * f, 0)
    over(d, "nape", kc=0.1)
    e0 = d["sculpt"]["eyes"]["at"][0]
    snout(d, muz, x0=e0 - 0.02 * f)
    head_scale(d, 1.05)
    mz, nz = shape(d, "muzzle"), shape(d, "nose")   # (the nose leather out on the muzzle's tip: the short snout buried it)
    grow(d, "muzzle", 1.0, 0.88, 0.85); grow(d, "jaw", 1.0, 0.9, 0.85)
    front = mz["b"][0] + mz["rb"]
    nz["c"] = [front + nz["r"][0] * 0.15, nz["c"][1] + 0.006 * f, 0.0]; nz["kc"] = nz["kc"] * 2
    for i in ("muzzle", "bridge", "jaw"): shape(d, i).pop("pat", None)
    return d

def claws(d, k):
    for i in range(4):
        c = shape(d, f"claw{i}"); p0 = c["pts"][0]; n = len(c["pts"])
        c["pts"] = [[p0[0] + (p[0] - p0[0]) * k, p[1] - 0.008 * (j / (n - 1)) ** 2, p[2], p[3]] for j, p in enumerate(c["pts"])]
        c["sides"] = 8
    for i in range(3): over(d, f"hclaw{i}", sides=8)

def chest_u(d, pre, xf, y0, h, w, color, n=17, r=(0.12, 0.035, 0.03), kc=0.007):
    # (r[0] deep along x: the chest's front is the neck's and the chest's skin, wherever it lies)
    """a pale U on the front of the chest: n small paints round it, the arms rising h to the shoulders' fronts, w apart"""
    for i in range(n):
        th = math.radians(-75 + 150 * i / (n - 1))
        y = y0 + h * (1 - math.cos(th)) / (1 - math.cos(math.radians(75)))
        add(d, paint(f"{pre}{i}", [xf, y, w * math.sin(th)], list(r), color, kc))

# ================================================================ SUN BEAR
f = 0.6
d = base("sun-bear", f, 0.78)
for s in shapes(d):
    if s.get("pat") == "coarse": s.pop("pat")            # (sleek: no coarse guard hair)
    s.pop("hair", None)
ear_fin(d, fx=0.75, fy=0.7, fz=0.75, dy=-0.012)
claws(d, 1.6)
grow(d, "paw", 1.12, 1.0, 1.12)
for i in ("muzzle", "bridge", "jaw"): over(d, i, color="@muzzle")
ch = shape(d, "chest")
chest_u(d, "chestU", ch["c"][0] + ch["r"][0] + 0.06, ch["c"][1] - 0.02, 0.1, 0.1, "@mark", r=(0.13, 0.022, 0.02))
d["c"] = {"body": "#141210", "hump": "#171411", "head": "#151210", "cheek": "#181512", "belly": "#11100e", "leg": "#121010",
          "foot": "#100e0c", "muzzle": "#c49a66", "ear": "#151210", "earIn": "#100e0c", "tail": "#141210", "nose": "#2a2220",
          "eye": "#2a1a10", "lid": "#0c0806", "claw": "#b0a48c", "mark": "#e2b65e"}
d["coats"] = [{"name": "black"}, {"name": "black"}, {"name": "pale crescent", "mark": "#efdcb4"},
              {"name": "rusty", "body": "#2a1c14", "hump": "#2e2016", "head": "#281a12", "muzzle": "#cfa877"}]
d["_about"] = ("THE SUN BEAR, Helarctos malayanus (2026-12-21, code/tools/creaturegen/rework/living4/bears.py): reshaped from the brown "
               "bear (rig, sculpt, claws; carn/clib.py) at .6 -- the smallest bear, 1.2-1.5 m, 0.7 m at the shoulder; no hump; a SLEEK "
               "short glossy black coat (no coarse guard hair); a SHORT broad PALE orange-buff MUZZLE; small round low ears; a "
               "GOLDEN-CREAM U CHEST CRESCENT; big forepaws with long sickle claws. Coats: black, pale crescent, rusty. Region: india "
               "(the north-east: Assam) and china (Yunnan); south-east Asia's rainforests.")
save("mammals/sun-bear", d)
hd = d["head"]
l4lib.finish("creatures/mammals/sun-bear", "creatures/mammals/", head=(hd[0] + 0.06, hd[1] - 0.02, 0.5))

# ================================================================ SPECTACLED BEAR
f = 0.72
d = base("spectacled-bear", f, 0.72)
ear_fin(d, fx=0.85, fy=0.8, fz=0.85, dy=-0.01)
claws(d, 1.2)
e = d["sculpt"]["eyes"]; ea = e["at"]; ef = e["from"]
# the SPECTACLES: a ring of cream round each eye (paints round its rim, the eye itself left dark), the ring's lower
# side running on down the side of the muzzle to the mouth's corner and on under the jaw to the throat
ex, ey, ez = ea
gx, gz = ea[0] - ef[0], ea[2] - ef[2]; gl = math.hypot(gx, gz); ux, uz = -gz / gl, gx / gl   # (the face's plane at the eye: u across, y up)
for i in range(14):
    a = 2 * math.pi * i / 14; R = 0.032
    add(d, paint(f"specs{i}", [ex + R * ux * math.sin(a), ey + R * 1.1 * math.cos(a), ez + R * uz * math.sin(a)],
                 [0.022, 0.018, 0.022], "@mark", 0.006, bone="head", mirror=True))
add(d, paint("noseBar", [ex + 0.02, ey + 0.012, 0], [0.025, 0.014, ez * 0.75], "@mark", 0.005, bone="head"))   # (between the eyes: the spectacles' bridge)
mz = shape(d, "muzzle")
for i in range(6):                       # (down the muzzle's side to the mouth)
    t = i / 5
    add(d, paint(f"cheekLine{i}", [ex + 0.01 + 0.07 * t, ey - 0.04 - 0.07 * t, ez * (0.95 - 0.25 * t)], [0.025, 0.02, 0.02], "@mark", 0.005, bone="head", mirror=True))
jw = shape(d, "jaw")
add(d, paint("chin", [jw["b"][0] - 0.03, jw["b"][1] - 0.04, 0], [0.09, 0.04, 0.07], "@mark", 0.006, bone="head"))
add(d, paint("throat", [d["neck"][3] + 0.02, d["neck"][4] - 0.17 * f, 0], [0.14, 0.06, 0.1], "@mark", 0.008, bone="neck"))
ch = shape(d, "chest")
add(d, paint("bib", [ch["c"][0] + ch["r"][0] * 0.95, ch["c"][1] + 0.02, 0], [0.08, 0.1, 0.12], "@mark", 0.008))
over(d, "bridge", color="@nose2"); over(d, "muzzle", color="@muzzle"); over(d, "jaw", color="@muzzle")
d["c"] = {"body": "#1c1612", "hump": "#211a15", "head": "#1d1713", "cheek": "#201914", "belly": "#17120f", "leg": "#15110e",
          "foot": "#120f0c", "muzzle": "#8c7a64", "nose2": "#3a2e24", "ear": "#1b1511", "earIn": "#120e0b", "tail": "#1c1612",
          "nose": "#1c1612", "eye": "#2a1a10", "lid": "#0c0806", "claw": "#6c6050", "mark": "#e4d2a6"}
d["coats"] = [{"name": "black"}, {"name": "black"}, {"name": "brown", "body": "#33241a", "hump": "#3a2a1e", "head": "#30221a", "cheek": "#36261c", "leg": "#281c14"},
              {"name": "buff-masked", "mark": "#d8b880", "muzzle": "#a08866"}]
d["_about"] = ("THE SPECTACLED BEAR, Tremarctos ornatus (Andean bear; 2026-12-21, code/tools/creaturegen/rework/living4/bears.py): reshaped "
               "from the brown bear (rig, sculpt, claws; carn/clib.py) at .72 -- 1.5-1.8 m, 0.75 m at the shoulder; the hump lowered; "
               "the SHORTEST muzzle of the bears (x .72); a shaggy black-brown coat; CREAM SPECTACLES (paints): rings round the eyes "
               "joined across the brow, running down the muzzle's sides to the mouth, a cream chin, throat and chest bib. Coats: "
               "black, brown, buff-masked. Region: none of the fauna regions (the Andes, Venezuela to Bolivia); mesoamerica at most.")
save("mammals/spectacled-bear", d)
hd = d["head"]
l4lib.finish("creatures/mammals/spectacled-bear", "creatures/mammals/", head=(hd[0] + 0.06, hd[1] - 0.02, 0.6))
