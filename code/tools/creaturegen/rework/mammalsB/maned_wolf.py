# THE MANED WOLF (2026-12-19, rework/mammalsB/maned_wolf.py, clib.py; Chrysocyon brachyurus of the South American
# grasslands): "a fox on stilts" -- a FOX's head and body (1.05 m nose to rump) raised on VERY LONG, THIN BLACK legs, 90 cm
# at the shoulder, the tallest wild canid; HUGE upright ears, white inside; a long narrow muzzle, BLACK from the eyes to the
# nose and on the lower jaw; a red-gold coat; a BLACK MANE along the nape and down over the shoulders that stands up when
# it is alarmed; a WHITE THROAT, white inside the ears; a fairly short (45 cm) bushy tail, hanging, WHITE AT THE TIP.
# Base: the red fox (its rig and sculpt) at 1.45, lifted 0.33 m on legs of its own,
# the neck raised, the ears 1.55x, the muzzle stretched and blackened, a new tail; the mane a coat of long black hairs.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *
from slib import reg, check as scheck, render

d = load("mammals/fox")
d.pop("variants", None); d.pop("_quality", None)
scale_def(d, 1.45)
d["name"] = "maned-wolf"
lift(d, 0.33, 0.34)

# ---- the LEGS, their own (a fox's stretched were sticks without a joint): the elbow at the chest's lower edge, the wrist
# a small knob, a muscled thigh and stifle, the heel standing out behind an all but upright foot
drop(d, "arm", "forearm", "pastern", "paw", "thigh", "gaskin", "hock", "hpaw")
d["legs"]["front"][3], d["legs"]["hind"][3] = 0.21, 0.44      # (the rig's elbow and heel: 0.49 and 0.27 over the ground)
d["legs"]["foot"] = [0.05, 0.028, 0.03]
d["legs"]["bend"] = [1.004, 1.008]                             # (the bend is in the sculpt: the rig folds them hardly more)
ZF, ZH = 0.075, 0.056
def leg(id, type, bone, color, k, **kw): add(d, {"id": id, "type": type, "bone": bone, "color": color, "k": k, "mirror": True, **kw})
def toes(id, bone, x, z, r):
    for i, (dx, dz) in enumerate(((0, -1.5), (0.008, -0.5), (0.008, 0.5), (0, 1.5))):
        leg(f"{id}{i}", "ell", bone, "@black", 0.004, c=[x + dx, r[1], z + dz * r[2] * 1.05], r=r)
leg("arm", "tube", "legFLu", "@body", 0.03, pat="agouti",
    pts=[[0.262, 0.75, ZF, 0.056], [0.24, 0.63, ZF, 0.05], [0.222, 0.49, ZF, 0.037]])
leg("elbow", "ell", "legFLu", "@body", 0.02, c=[0.2, 0.5, ZF], r=[0.022, 0.032, 0.02], pat="agouti")
leg("forearm", "cone", "legFLl", "@black", 0.024, a=[0.226, 0.47, ZF], b=[0.246, 0.2, ZF], ra=0.034, rb=0.0205, kc=0.03)
leg("wrist", "ell", "legFLl", "@black", 0.012, c=[0.247, 0.178, ZF], r=[0.023, 0.032, 0.022])
leg("pastern", "cone", "legFLl", "@black", 0.012, a=[0.248, 0.16, ZF], b=[0.262, 0.045, ZF], ra=0.0195, rb=0.02)
leg("paw", "ell", "footFL", "@black", 0.012, c=[0.274, 0.024, ZF], r=[0.036, 0.021, 0.028])
toes("toe", "footFL", 0.298, ZF, [0.0165, 0.0155, 0.0115])
leg("thigh", "ell", "legHLu", "@body", 0.036, c=[-0.225, 0.675, 0.05], r=[0.092, 0.135, 0.05], rot=[0, 0, 14], pat="agouti")
leg("stifle", "ell", "legHLu", "@body", 0.03, c=[-0.188, 0.575, ZH], r=[0.045, 0.06, 0.036], pat="agouti")
leg("gaskin", "cone", "legHLu", "@body", 0.028, a=[-0.205, 0.535, ZH], b=[-0.262, 0.31, ZH], ra=0.045, rb=0.0215, pat="agouti")
leg("heel", "ell", "legHLl", "@black", 0.012, c=[-0.278, 0.288, ZH], r=[0.021, 0.03, 0.018])
leg("hock", "cone", "legHLl", "@black", 0.016, a=[-0.266, 0.28, ZH], b=[-0.236, 0.045, ZH], ra=0.0215, rb=0.0185)
leg("hpaw", "ell", "footHL", "@black", 0.012, c=[-0.222, 0.023, ZH], r=[0.034, 0.02, 0.026])
toes("htoe", "footHL", -0.2, ZH, [0.0155, 0.0145, 0.0105])
d["sculpt"]["mesh"] = {"cell": 0.0085, "tris": [8000, 2400], "focus": {"head": 4, **{f"leg{s}u": 2 for s in ("FL", "FR", "HL", "HR")}}}
# (a slimmer, deeper-chested trunk; the belly tucked up)
region_map(d, ("body",), lambda p: [p[0], p[1], p[2] * 0.92], 1.0, [1, 1, 0.92])
grow(d, "chest", 1.0, 1.12, 0.95); grow(d, "brisket", 1.0, 1.15, 1.0); move(d, "brisket", 0, -0.01, 0)
grow(d, "belly", 0.9, 0.8, 0.9); move(d, "belly", 0, 0.025, 0)

# ---- the neck held higher, the head a fox's with a longer black muzzle and huge ears
def raise_head(dy, dx):
    for s in shapes(d):
        r = region(s)
        if r == "head": map_shape(s, lambda p: [p[0] + dx, p[1] + dy, p[2]])
        elif r == "neck": map_shape(s, lambda p: [p[0] + dx * 0.5 * max(0, min(1, (p[1] - 0.83) / 0.12)), p[1] + dy * max(0, min(1, (p[1] - 0.83) / 0.12)), p[2]])
    e = d["sculpt"]["eyes"]
    for k in ("at", "from"): e[k] = [e[k][0] + dx, e[k][1] + dy, e[k][2]]
    for k in ("head", "muzzle", "nose", "eyes"):
        v = d[k]; v[0] += dx; v[1] += dy
        if k == "muzzle" and len(v) == 8: v[3] += dx; v[4] += dy
    d["ears"][0] += dx; d["ears"][1] += dy; d["ears"][3] += dx; d["ears"][4] += dy
    n = d["neck"]; n[3] += dx; n[4] += dy
raise_head(0.03, 0.0)
grow(d, "neck", 1.1, 1.18, 1.15)
for s in shapes(d):
    if s["id"] == "crest": s["ra"] *= 1.12; s["rb"] *= 1.1
head_scale(d, 0.95)
snout(d, 1.12, fz=0.9)
ear_fin(d, 1.45, 1.6, 1.45, color="@ear", inner="@earIn")
drop(d, "ruffC")
for i in ("muzzle", "jaw", "lip"): over(d, i, color="@black")
over(d, "bridge", color="@black")

# ---- the TAIL: bushy, hanging, 45 cm, white-tipped
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.75, ru["c"][1] + ru["r"][1] * 0.45]
tail_arc(d, root, 0.42, 1.95, 3.0, 0.05, 0.05, n=5, sway=10, speed=0.6)
tail_sweep(d, lambda t: 0.034 + 0.034 * math.sin(min(1, t * 1.4) * math.pi / 2) - (0.04 * ((t - 0.74) / 0.26) ** 2 if t > 0.74 else 0),
           m=12, k=0.022, kc=0.01, hair=1, pat="agouti", color="@tail", bands=[[0.78, 1.0, "@tip"]])

# ---- the MANE: a raised ridge along the nape and withers, black, under a coat of long black hairs standing up
nk = shape(d, "crest")
a, b = nk["a"], nk["b"]
ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy); nx, ny = uy / L, -ux / L       # (the neck's top side: square to it, up)
if ny < 0: nx, ny = -nx, -ny
on = lambda p, r, t=0.0: [p[0] + nx * r * 0.92 + t, p[1] + ny * r * 0.92, 0]
add(d, {"id": "maneN", "type": "cone", "bone": "neck", "a": on(a, nk["ra"]), "b": on(b, nk["rb"]), "ra": 0.022, "rb": 0.03,
        "k": 0.02, "color": "@mane", "coat": 1.0})
wi = shape(d, "withers")
add(d, {"id": "maneW", "type": "ell", "c": [wi["c"][0] - 0.07, wi["c"][1] + wi["r"][1] * 1.1, 0], "r": [0.12, 0.022, 0.03], "k": 0.025, "color": "@mane", "coat": 1.0})
add(d, paint("maneP", [wi["c"][0] - 0.04, wi["c"][1] + 0.05, 0], [0.17, 0.06, 0.075], "@mane", 0.02))
add(d, paint("maneNP", on([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], 0.06), [L * 0.55, 0.035, 0.05], "@mane", 0.012, bone="neck",
             rot=[0, 0, math.degrees(math.atan2(uy, ux)) + 180]))
# ---- the black stockings from the elbow and stifle down, the white throat
add(d, paint("stockF", [0.226, 0.45, ZF], [0.06, 0.05, 0.06], "@black", 0.025, bone="legFLu", mirror=True))
add(d, paint("stockH", [-0.255, 0.31, ZH], [0.06, 0.12, 0.05], "@black", 0.025, bone="legHLu", mirror=True))
over(d, "bib", color="@body")   # (the fox's white bib: the maned wolf's white is the throat only)
d["sculpt"]["coat"] = {"gap": 0.009, "len": 0.075, "r": 0.0026, "sides": 3, "lean": 0.45, "vary": 0.35, "skirt": -1.1, "drop": 0, "face": 0.9,
                       "rise": 0.2, "base": "@mane", "tip": "@mane", "dark": 0, "hold": 0.5}
d["c"] = {"body": "#c8742c", "muzzle": "#c9a080", "ear": "#c06a2c", "leg": "#1a1412", "eye": "#c89a3a", "saddle": "#b8682a", "belly": "#d8a468",
          "chestc": "#c87a36", "throat": "#f2ede4", "mask": "#cc7a34", "head": "#cc7a32", "muzzleC": "#1a1412", "lip": "#1a1412", "nose": "#100c0c",
          "earIn": "#f2ece2", "foot": "#141010", "tail": "#c47636", "lid": "#1a1210", "tip": "#f2ede6", "black": "#161210", "mane": "#141010"}
d["coats"] = [{"name": "red-gold"}, {"name": "red-gold"},
              {"name": "paler gold", "body": "#d48c44", "head": "#d69048", "mask": "#d8924a", "saddle": "#c88040", "tail": "#d09048"},
              {"name": "pup", "scale": 0.5, "body": "#3a302a", "head": "#3a302a", "mask": "#3a302a", "saddle": "#2e2622", "tail": "#3a302a", "chestc": "#3a302a"}]
d["_coats"] = "COATS: red-gold; a paler gold; the pup (half size, near black -- the young are born dark grey-black)"
d["_about"] = ("THE MANED WOLF (2026-12-19, code/tools/creaturegen/rework/mammalsB/maned_wolf.py, clib.py): built from the red fox (its rig and "
               "sculpt) at 1.45 and reshaped -- lifted 0.33 m (90 cm at the shoulder) on long, slender legs of its own with black "
               "stockings, the chest deepened and the belly tucked up; the neck raised, the muzzle 12% longer and black from the "
               "eyes to the nose and on the jaw; huge ears (1.45-1.6x) white inside; a black mane along the nape and withers (a "
               "raised ridge under a sculpt `coat` of long black hairs) and painted over the shoulders; white throat; a 45 cm bushy "
               "hanging tail (one sweep), white-tipped. Written whole by its script.")
save("mammals/maned-wolf", d)
reg("maned-wolf")
scheck("maned-wolf")
if "--shot" in sys.argv: render("maned-wolf")
