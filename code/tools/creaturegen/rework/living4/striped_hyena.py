# THE STRIPED HYENA (Hyaena hyaena; 2026-12-21, rework/living4/striped_hyena.py), reshaped from the spotted hyena (its
# rig, sculpt, ears, claws, whiskers; carn/clib.py helpers). What makes it the striped and not the spotted: a pale
# GREY-BUFF coat with thin BLACK STRIPES -- upright bands down the flanks and over the haunches, cross-bars round the legs;
# a long shaggy MANE of erectile dark-tipped hair the whole length of the back, nape to tail (the spotted's is a short
# bristly ridge on the neck); BIG POINTED ears (the spotted's are rounded); a longer, narrower muzzle, black, and a BLACK
# THROAT PATCH; a long BUSHY tail. Smaller and lighter: 0.7 m at the shoulder. Variant `aardwolf` (Proteles cristatus): .7,
# yellower, the stripes fewer -- the same frame, a stand-in for the termite-eater.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import load, save, shapes, shape, scale_def, snout, grow, move, drop, over, add, paint   # noqa: E402
import l4lib   # noqa: E402
l4lib.OUT = "/home/martin/store/apps/multiverse/temp/shots/living5/"

d = load("mammals/hyena")
d["name"] = "striped-hyena"
f = 0.92
scale_def(d, f)
for s in shapes(d):                       # (no spots)
    if s.get("pat") == "dots": s.pop("pat")
snout(d, 1.12)
for i in ("muzzle", "muzzleEnd", "jaw"): grow(d, i, 1.0, 0.94, 0.9)
grow(d, "masseter", 0.9, 0.9, 0.85); grow(d, "zyg", 1.0, 0.95, 0.9)

# ---- the EARS: big and POINTED -- each fin drawn up along its root->tip axis, narrowed toward the tip
for s in shapes(d):
    if s.get("type") == "fin" and s.get("id") == "ear":
        r0 = [sum(p[i] for p in s["root"]) / 2 for i in range(3)]
        tip = max(s["edge"], key=lambda p: p[1])
        ax = [tip[i] - r0[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in ax)); ax = [v / L for v in ax]
        def W(p):
            q = [p[i] - r0[i] for i in range(3)]; t = sum(q[i] * ax[i] for i in range(3)); perp = [q[i] - t * ax[i] for i in range(3)]
            u = max(0.0, min(1.0, t / L)); g = 1.2 - 0.75 * u ** 1.6
            return [round(r0[i] + ax[i] * t * 1.55 + perp[i] * g, 5) for i in range(3)]
        s["edge"] = [W(p) for p in s["edge"]]

# ---- the MANE: the bristles lengthened into long hair, and carried on along the spine to the tail
def back_y(x):     # (the spine's height along x, the sculpt's own: read off the trunk)
    P = [(0.36, 0.9), (0.14, 0.862), (0.0, 0.78), (-0.15, 0.715), (-0.3, 0.672), (-0.44, 0.632)]
    for (x1, y1), (x0, y0) in zip(P, P[1:]):
        if x0 <= x <= x1: return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return P[-1][1] if x < 0 else P[0][1]
for s in shapes(d):
    if s["id"].startswith("bristle"):
        a, b = s["a"], s["b"]
        s["b"] = [round(a[i] + (b[i] - a[i]) * 2.6, 4) for i in range(3)]; s["b"][1] = round(s["b"][1] + 0.01, 4)
        s["ra"] = round(s["ra"] * 1.5, 4); s["rb"] = round(s["rb"] * 1.4, 4); s["color"] = "@mane"
n = 0
x = 0.13 * f
import random
rng = random.Random(3)
while x > -0.44 * f:
    for z in (-0.012, 0.012):
        y = back_y(x / f) * f - 0.012
        L = (0.085 - 0.02 * max(0.0, (-0.25 - x / f) / 0.2)) * f * rng.uniform(0.85, 1.1)
        ang = math.radians(rng.uniform(52, 66)); zz = z * rng.uniform(0.5, 1.4)
        add(d, {"id": f"mane{n}", "type": "cone", "a": [round(x, 4), round(y, 4), round(zz, 4)],
                "b": [round(x - L * math.cos(ang) * 0.6, 4), round(y + L * math.sin(ang), 4), round(zz * 2.2, 4)], "ra": round(0.016 * f, 4), "rb": round(0.005 * f, 4),
                "k": 0.008, "kc": 0.004, "color": "@mane", "hair": 0.7})
        n += 1
    x -= 0.024 * f
over(d, "maneB", pts=[[p[0], p[1], p[2], p[3] * 1.5] for p in shape(d, "maneB")["pts"]] + [[-0.12 * f, back_y(-0.12) * f - 0.01, 0, 0.012], [-0.4 * f, back_y(-0.4) * f - 0.01, 0, 0.008]])

# ---- the STRIPES: upright black bands down the flanks and haunches (paint through the trunk, both sides), cross-bars
# round the legs; the throat's black patch
for i, (x, y, ry, rot) in enumerate(((0.12, 0.66, 0.1, 8), (0.03, 0.64, 0.11, 12), (-0.06, 0.62, 0.11, 14), (-0.15, 0.6, 0.1, 16),
                                     (-0.24, 0.57, 0.09, 20), (-0.32, 0.53, 0.08, 26), (-0.39, 0.49, 0.07, 30))):
    add(d, paint(f"stripe{i}", [round(x * f, 4), round(y * f, 4), 0], [round(0.019 * f, 4), round(ry * f, 4), 0.3], "@stripe", 0.007, rot=[0, 0, rot]))
for i, (x, y) in enumerate(((0.23, 0.58), (0.3, 0.56))):        # (two faint bars on the shoulder)
    add(d, paint(f"shBar{i}", [round(x * f, 4), round(y * f, 4), 0], [round(0.017 * f, 4), round(0.05 * f, 4), 0.3], "@stripe", 0.006, rot=[0, 0, -15]))
def bars(pre, bone, a, b, n, r, ts):
    for j, t in enumerate(ts):
        c = [a[i] + (b[i] - a[i]) * t for i in range(3)]
        add(d, paint(f"{pre}{j}", [round(v, 4) for v in c], [round(r, 4), round(0.014 * f, 4), round(r, 4)], "@stripe", 0.005, bone=bone, mirror=True, rot=[0, 0, -12]))
fa = shape(d, "forearm"); ar = shape(d, "arm")["pts"]; gk = shape(d, "gaskin"); hk = shape(d, "hock")
bars("fBar", "legFLl", fa["a"], fa["b"], 4, 0.05 * f, (0.15, 0.4, 0.65, 0.88))
bars("uBar", "legFLu", ar[1][:3], ar[2][:3], 2, 0.07 * f, (0.3, 0.75))
bars("gBar", "legHLu", gk["a"], gk["b"], 3, 0.06 * f, (0.25, 0.55, 0.85))
bars("hBar", "legHLl", hk["a"], hk["b"], 3, 0.04 * f, (0.2, 0.5, 0.8))
th = shape(d, "throat")
add(d, paint("throatPatch", [th["c"][0] + 0.03 * f, th["c"][1] - 0.035 * f, 0], [0.07 * f, 0.05 * f, 0.07 * f], "@stripe", 0.008, bone="neck"))
for i in ("throat", "brisket"): over(d, i, color="@throatc")
# ---- the TAIL: long and bushy, the hair down it light and dark mixed
for s in shapes(d):
    if s.get("bone") == "tail" and s.get("type") == "cone":
        s["ra"] = round(s["ra"] * 1.5, 4); s["rb"] = round(s["rb"] * 1.6, 4); s["color"] = "@tail"
grow(d, "brush", 1.3, 1.5, 1.3); move(d, "brush", 0, -0.04 * f, 0); over(d, "brush", color="@tip")
d["c"].update({"body": "#958a74", "leg": "#8e836e", "head": "#847a66", "cheek": "#8e8470", "mask": "#4a4236", "mask2": "#2a2520", "muzzleC": "#1e1a16",
               "throat": "#bcb19c", "throatc": "#b4a994", "belly": "#c4baa6", "mane": "#4e463c", "tail": "#8a8070", "tip": "#2a2622",
               "stripe": "#1e1a16", "ear": "#6e6658", "earRim": "#1e1a16", "earIn": "#b0a690"})
d["coats"] = [{"name": "grey-buff"}, {"name": "grey-buff"}, {"name": "sandy (desert)", "body": "#bcaa86", "leg": "#b4a280", "head": "#a49470", "mane": "#5e5040"},
              {"name": "dark grey", "body": "#86807a", "leg": "#7e7872", "head": "#746e66", "mane": "#36302a"}]
d["variants"] = {"aardwolf": {"scale": 0.68, "colors": {"body": "#c4a878", "leg": "#bca274", "head": "#a8926a", "cheek": "#b49c70", "mane": "#3e3428",
                                                       "throat": "#d0bc98", "throatc": "#c8b490", "tail": "#9a8462"}}}
d["_variants"] = "VARIANTS: `aardwolf` -- .68, a yellower coat (Proteles cristatus, the termite-eating hyena: a stand-in on the same frame)"
d["_about"] = ("THE STRIPED HYENA, Hyaena hyaena (2026-12-21, code/tools/creaturegen/rework/living4/striped_hyena.py): reshaped from the spotted "
               "hyena (its rig, sculpt, claws, whiskers) at .92 -- 0.7 m at the shoulder; the high forequarters and sloping back kept; a pale "
               "GREY-BUFF coat with thin BLACK STRIPES, upright down the flanks and haunches, cross-bars round the legs; a long shaggy dark "
               "MANE (hair cones) the whole length of the back, nape to tail; BIG POINTED ears; a longer, narrower black muzzle and a BLACK "
               "THROAT PATCH; a long BUSHY tail. Coats: grey-buff, sandy, dark grey. Variant `aardwolf` (.68, yellower). Region: "
               "nile (Egypt), neareast (the Levant, Arabia, Anatolia, Persia), india, mediterranean (the Maghreb); the aardwolf: none "
               "(East and southern Africa).")
d["sculpt"]["mesh"]["tris"] = [9000, 2600]   # (the stripes want the finer skin)
save("mammals/striped-hyena", d)
hd = d["head"]
l4lib.finish("creatures/mammals/striped-hyena", "creatures/mammals/", head=(hd[0] + 0.1, hd[1], 0.42))
