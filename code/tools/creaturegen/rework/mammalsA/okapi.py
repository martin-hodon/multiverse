# THE OKAPI (2026-12-19, rework/mammalsA): Okapia johnstoni, the forest giraffe -- 1.55 m at the withers, ~2.2 m nose to
# rump, the head and neck carried forward. What makes it an okapi and not a small giraffe: a LONG, deep trunk on legs
# about as long as the chest is deep, the back sloping only a little from the withers to the croup; a neck of a horse's
# length, thick, no mane; a LONG narrow head with a pale face, big dark eyes and LARGE broad ears; the male's two short
# skin-covered OSSICONES with bare tips, slanting back over the brow; the coat a velvety DARK CHOCOLATE-MAROON, the face
# and cheeks cream-white, the muzzle dark; the HINDQUARTERS and upper legs barred with horizontal WHITE STRIPES on the
# dark, the lower legs white with dark rings over the hooves; a tail of 35 cm with a dark tassel. Variant `cow`: no
# ossicones (a little bigger, as okapi cows are). Base: the giraffe (its rig and sculpt) at .6, the legs cut short, the
# trunk lengthened, the neck shortened to .55, the head grown and its spots, mane and tufts gone.
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alib import *

d = load("mammals/giraffe")
scale_def(d, 0.6)
d["name"] = "okapi"; d.pop("variants", None)
for k in ("pat", "patOn", "mount", "extras"): d.pop(k, None)
d["sculpt"].pop("patScale", None)
d["shy"] = 16; d["graze"] = 1.0
d["params"] = {"bull": True}
for s in shapes(d): s.pop("pat", None)
drop(d, "mane", "maneCrest", "ossiTuft", "boss", "^tailLock", "tailBrush", "tail", "tailDock")

# ---- the NECK: .55 as long along its own line, thicker toward the head; the head carried down onto it
B = d["neck"][0:3]; E = d["neck"][3:6]
ax = [E[i] - B[i] for i in range(3)]; Ln = math.hypot(ax[0], ax[1]); u = [ax[0] / Ln, ax[1] / Ln]
NF, ROT = 0.35, math.radians(-12)     # (.35 as long, and carried 12 degrees lower)
def NK(p):
    q = [p[0] - B[0], p[1] - B[1]]; t = q[0] * u[0] + q[1] * u[1]; w = [q[0] - t * u[0], q[1] - t * u[1]]
    t2 = t * NF if t > 0 else t
    v = [t2 * u[0] + w[0], t2 * u[1] + w[1]]
    return [B[0] + v[0] * math.cos(ROT) - v[1] * math.sin(ROT), B[1] + v[0] * math.sin(ROT) + v[1] * math.cos(ROT), p[2]]
E2 = NK(E); dE = [E2[0] - E[0], E2[1] - E[1]]
for s in shapes(d):
    if region(s) == "neck":
        map_shape(s, NK)
        if s.get("type") == "tube":     # (thicker toward the head: an okapi's neck is a horse's)
            n = len(s["pts"])
            s["pts"] = [p[:3] + [round(p[3] * (1 + 0.5 * i / max(1, n - 1)), 4)] + p[4:] for i, p in enumerate(s["pts"])]
    elif region(s) == "head": map_shape(s, lambda p: [p[0] + dE[0], p[1] + dE[1], p[2]])
for k in ("at", "from"): d["sculpt"]["eyes"][k] = [d["sculpt"]["eyes"][k][0] + dE[0], d["sculpt"]["eyes"][k][1] + dE[1], d["sculpt"]["eyes"][k][2]]
d["neck"][3] += dE[0]; d["neck"][4] += dE[1]
for k in ("head", "muzzle", "nose", "eyes"):
    if isinstance(d.get(k), list): d[k][0] += dE[0]; d[k][1] += dE[1]
d["ears"][0] += dE[0]; d["ears"][1] += dE[1]; d["ears"][3] += dE[0]; d["ears"][4] += dE[1]
# ---- the legs cut short (the fore more: the back nearly level), the trunk longer and deeper
lift(d, -0.36, -0.29)
shorten(d, 1.55)
region_map(d, ("body",), lambda p: p, 1.0)
for i, f in (("chest", (1.0, 1.12, 1.05)), ("barrel", (1.05, 1.15, 1.08)), ("belly", (1.05, 1.3, 1.08)), ("rump", (1.05, 1.1, 1.08)),
             ("haunch", (1.0, 1.1, 1.1)), ("withers", (1.0, 0.8, 1.0)), ("breast", (1.0, 1.0, 1.08))):
    grow(d, i, *f)
move(d, "belly", 0, -0.03, 0); move(d, "withers", 0, -0.03, 0)
# ---- the head: longer and bigger, the ears large and broad, the male's short ossicones slanting back
head_scale(d, 1.4)
snout(d, 1.12, fz=0.92)
ear_fin(d, 1.7, 1.6, 1.7)
over(d, "ear", inner="@earIn", rimColor="@earRim", tip=None, tipAt=None)
e = d["sculpt"]["eyes"]; e["r"] *= 1.1
o = shape(d, "ossicone"); a, b = o["a"], o["b"]
nb = [a[0] - 0.06, a[1] + 0.085, a[2] + 0.008]
over(d, "ossicone", b=nb, ra=0.024, rb=0.012, k=0.012, color="@body", when="bull")
add(d, {"id": "ossiTip", "type": "sphere", "bone": "head", "c": nb, "r": 0.011, "k": 0.003, "color": "@ossi", "mirror": True, "when": "bull"})

# ---- the TAIL: 35 cm, thin, hanging, a dark tassel
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.82, ru["c"][1] + ru["r"][1] * 0.45]
d["tail"] = {}
tail_arc(d, root, 0.3, 2.35, 3.25, 0.025, 0.018, n=4, sway=12, speed=0.7)
tail_sweep(d, lambda t: 0.022 - 0.01 * t + (0.012 * math.sin((t - 0.7) / 0.3 * math.pi) if t > 0.7 else 0), m=12, k=0.012, kc=0.006,
           color="@body", bands=[[0.72, 1.0, "@tuft"]])

# ---- the coat: the face pale; the hindquarters and upper legs barred white; white socks, dark rings over the hooves
for i in ("face", "muzzle", "lipL", "jaw"): over(d, i, color="@face")
grow(d, "jaw", 0.85, 0.8, 0.9)
over(d, "faceUp", color="@brow"); over(d, "cranium", color="@body")
mz = shape(d, "muzzle"); fu = shape(d, "faceUp")
add(d, paint("muzzleD", mz["c"], [mz["r"][0] * 1.3, mz["r"][1] * 1.1, mz["r"][2] * 1.2], "@nose", 0.01, bone="head"))
add(d, paint("bridge", [(fu["a"][0] + fu["b"][0]) / 2, (fu["a"][1] + fu["b"][1]) / 2 + 0.04, 0], [0.12, 0.035, 0.05], "@brow", 0.02, bone="head", rot=[0, 0, -26]))
for i in ("knee", "cannon", "pastern", "hcannon", "hpastern", "hock", "hockPt"): over(d, i, color="@sock")
for i in ("fetlock", "hfetlock"): over(d, i, color="@ring")
rng = random.Random(55)
th = shape(d, "thigh"); ga = shape(d, "gaskin"); rp = shape(d, "rump")
# the hindquarters: white bars across the rump, haunch and thigh (two sides alike: mirrored, painted on the body), then the gaskins
y0, y1 = ga["b"][1] + 0.05, rp["c"][1] + rp["r"][1] * 0.2
x0 = rp["c"][0] - rp["r"][0] * 1.1
x1 = th["c"][0] + th["r"][0] * 1.6
y = y1; i = 0
while y > y0:
    # (2026-12-19 review: bars 2-3 cm wide on a mesh of ~3 cm triangles came out as jagged white SHARDS -- spikes along
    #  their edges and ends; now broader and softer, fewer of them: the okapi's own bars are broad on the rump)
    w = 0.02 + 0.008 * rng.random()
    xs = x0 - 0.02 + 0.02 * rng.random(); xe = x1 + 0.08 * (1 - (y - y0) / (y1 - y0)) - 0.05 * rng.random()
    add(d, {"id": f"bar{i}", "type": "ell", "op": "paint", "c": [round((xs + xe) / 2, 4), round(y, 4), 0], "r": [round((xe - xs) / 2, 4), round(w, 4), 0.4],
            "rot": [0, 0, rng.randint(-7, 7)], "kc": 0.025, "color": "@white"})
    y -= 0.075 + 0.015 * rng.random(); i += 1
# the forearms: white bars on the dark (on the leg's bone)
fa = shape(d, "forearm"); A, Bb = fa["a"], fa["b"]
for j in range(4):
    t = 0.3 + j * 0.19
    c = [A[k] + (Bb[k] - A[k]) * t for k in range(3)]
    add(d, {"id": f"fbar{j}", "type": "ell", "op": "paint", "bone": fa["bone"], "c": [round(x, 4) for x in c], "r": [0.12, round(0.016 + 0.004 * rng.random(), 4), 0.12],
            "rot": [0, 0, rng.randint(-8, 8)], "kc": 0.01, "color": "@white", "mirror": True})

d["c"] = {"body": "#3a221c", "face": "#e6dccb", "brow": "#5a3426", "nose": "#2a1a16", "ear": "#3a221c", "earIn": "#c8b8a2", "earRim": "#1a100c",
          "leg": "#3a221c", "sock": "#ece6da", "ring": "#2a1a16", "foot": "#1e1612", "white": "#ece6da", "tuft": "#1a100c", "ossi": "#6a5a4a",
          "eye": "#1e1410", "muzzle": "#e6dccb", "tail": "#3a221c", "mane": "#3a221c", "maneTip": "#1a100c"}
d["coats"] = [{"name": "chocolate"}, {"name": "chocolate"}, {"name": "maroon", "body": "#4a2218", "ear": "#4a2218", "leg": "#4a2218", "brow": "#6a3022"},
              {"name": "dark", "body": "#2a1a16", "ear": "#2a1a16", "leg": "#2a1a16", "brow": "#4a2a20"}]
d["variants"] = {"cow": {"scale": 1.04, "params": {"bull": False}}}
d["_variants"] = "VARIANTS: `cow` -- hornless, a little bigger"
d["sculpt"]["mesh"] = {"tris": [8200, 2300], "focus": {"head": 4, "earL": 2, "earR": 2, "legHLu": 1.8, "legHRu": 1.8}}   # (2026-12-19: the striped thighs finer -- the bars' edges came out as spikes on coarse triangles)
d["_about"] = ("THE OKAPI (2026-12-19, code/tools/creaturegen/rework/mammalsA/okapi.py): built from the giraffe (its rig and sculpt) at .6 "
               "and reshaped -- the legs cut short (the fore more: the back nearly level), the trunk lengthened 1.55 and deepened, the "
               "neck .35 as long and 12 degrees lower and thicker toward the head (no mane), the head 40% bigger and the face longer, LARGE broad ears; the "
               "bull's short skin-covered ossicones slanting back with bare tips (gated `bull`); velvety dark chocolate, the face and "
               "cheeks cream with a dark muzzle and a reddish brow, the hindquarters and upper legs barred with WHITE STRIPES (paints), "
               "white socks with dark rings over the hooves; a 35 cm tail with a dark tassel. ~1.55 m at the withers. Variant `cow`: "
               "hornless. Coats: chocolate (twice), maroon, dark. Written whole by its script.")
run("mammals/okapi", "okapi", d, head=0.45)
