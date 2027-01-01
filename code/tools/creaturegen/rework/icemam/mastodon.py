# THE AMERICAN MASTODON (Mammut americanum; 2026-12-20, rework/icemam/mastodon.py, ilib.py): EXTINCT -- the forests,
# swamps and spruce parkland of North America from ~3.5 million years ago to ~11,000 years ago; not an elephant nor a
# mammoth but a much older branch (the mammutids: cusped "breast-tooth" molars for browsing twigs and leaves). A bull
# 2.5-2.9 m at the shoulder, ~4.5 m long without the tusks, 6-8 t; LOWER and LONGER than a mammoth and more heavily
# built -- the body long and barrel-shaped, the back nearly LEVEL from shoulders to hips (no peaked hump, no high
# domed head), stout shorter legs; a LONG, LOW, FLAT skull (the forehead sloping, not a dome) carried low and forward;
# long tusks (to ~2.5 m) that leave the head forward and a little down and then curve gently UP and OUT, less spiralled
# than a mammoth's, more nearly parallel; SMALL ears; a coat of shaggy brown hair (thinner than the mammoth's).
# Base: the African elephant (its rig and sculpt) at .92: the legs .07 m shorter, the trunk 1.15x longer, the back
# levelled (withers down, rump up), the head moved forward and down with a flattened, elongated skull, the ears at .4,
# new tusks, a shorter tail; the coat: `pat: shag` + hair on the body and ilib.wool strands (shorter than the woolly
# rhino's). Coats: brown, dark, reddish; the cow (smaller, slender short tusks); young.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa  (dlib: load, scale_def, shape, over, add, drop, grow, save ...)
import ilib

S = 0.92
d = load("mammals/elephant")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
scale_def(d, S)
d["tail"]["path"] = [[x * S, y * S] for x, y in d["tail"]["path"]]
for e in d["extras"]:
    if "raw" in e and "size" in e["raw"]:
        z = e["raw"]["size"]
        for k in ("a", "b", "c"): z[k] = [v * S for v in z[k]]
        z["r"] *= S
d["name"] = "mastodon"
d["mount"] = {"h": 3.0, "speed": 1.2}
d["fur"] = True
d["sculpt"].pop("_about", None)

# ---- the build: longer and lower
ilib.shorter_legs(d, 0.07)
ilib.longer(d, 1.15)
# the back LEVELLED: the withers down, the back and rump up (no peaked shoulders, a long straight top line)
move(d, "withers", dy=-0.1); grow(d, "withers", 1.15, 0.9, 1.0)
move(d, "back", dy=0.06); grow(d, "back", 1.12, 1.0, 1.05)
over(d, "rump", rot=[0, 0, 12]); move(d, "rump", dy=0.12); grow(d, "rump", 1.05, 1.0, 1.06)
move(d, "haunch", dy=0.06)
grow(d, "belly", 1.08, 1.0, 1.06); grow(d, "chest", 1.0, 1.0, 1.04)

# ---- the head: forward and down, the skull long, low and flat (a sloping forehead, no dome)
HX, HY = 0.12, -0.26
ilib.transform(d, {"head": lambda p: [p[0] + HX, p[1] + HY, p[2]]})
move(d, "neck", dx=HX * 0.6, dy=HY * 0.6); grow(d, "neck", 1.1, 0.95, 1.0)
move(d, "dewlap", dx=HX * 0.7, dy=HY * 0.7)
sk = shape(d, "skull"); over(d, "skull", r=[sk["r"][0] * 1.22, sk["r"][1] * 0.86, sk["r"][2] * 0.98], rot=[0, 0, -6])
move(d, "skull", dx=-0.06)
fh = shape(d, "forehead"); over(d, "forehead", r=[fh["r"][0] * 1.1, fh["r"][1] * 0.82, fh["r"][2] * 0.95], rot=[0, 0, -34])
move(d, "forehead", dx=0.02, dy=-0.1)
tp = shape(d, "temple"); over(d, "temple", r=[tp["r"][0] * 1.2, tp["r"][1] * 0.7, tp["r"][2]]); move(d, "temple", dy=-0.12, dx=-0.05)
# the small ears: the fin and the rig's ear triangles at .4 about the root
ear = shape(d, "ear")
rm = [(ear["root"][0][i] + ear["root"][1][i]) / 2 for i in range(3)]
sh = lambda p: [rm[i] + (p[i] - rm[i]) * 0.4 for i in range(3)] + list(p[3:])
ear["root"] = [sh(p) for p in ear["root"]]; ear["edge"] = [sh(p) for p in ear["edge"]]
ear["thick"] *= 0.6; ear["innerRim"] *= 0.5; ear["fair"]["r"] *= 0.6
for e in d["extras"]:
    if "raw" in e and e["raw"]["id"].startswith("ear"):
        z = e["raw"]["size"]; a = z["a"]
        for k in ("b", "c"): z[k] = [a[i] + (z[k][i] - a[i]) * 0.4 for i in range(3)]
        z["r"] *= 0.6
# the TUSKS: 2.4 m, out of the sheath forward and a little down and out, then curving gently up and out, near parallel
tk = shape(d, "tusk")["pts"][0]
sx, sy, sz = tk[0], tk[1], tk[2]
TU = [[-0.08, 0.06, -0.02, 0.12], [0.0, 0.0, 0.0, 0.118], [0.36, -0.24, 0.05, 0.108], [0.76, -0.38, 0.1, 0.094],
      [1.16, -0.38, 0.13, 0.078], [1.5, -0.24, 0.15, 0.06], [1.76, -0.02, 0.15, 0.04], [1.9, 0.2, 0.13, 0.02], [1.94, 0.34, 0.11, 0.0]]
over(d, "tusk", pts=[[round(sx + u, 4), round(sy + v, 4), round(sz + w, 4), r] for u, v, w, r in TU], tip="#efe6cc", tipAt=0.75, aspect=0.95, fair=0.08, when="bull")
cow = copy.deepcopy(shape(d, "tusk")); cow["id"] = "tuskCow"; cow["when"] = "cow"
cow["pts"] = [[round(sx + u * 0.6, 4), round(sy + v * 0.6, 4), round(sz + w * 0.6, 4), r * 0.7] for u, v, w, r in TU]
add(d, cow, after="tusk")
for e in d["extras"]:
    if e.get("id") == "tusk": e["to"] = [round(sx + 1.94, 4), round(sy + 0.34, 4), round(sz + 0.11, 4)]; e["r1"] = 0.1
grow(d, "sheath", 1.1)
# the trunk shortened (the head is lower than the elephant's): its points pulled toward its root, 0.8 of their reach
for i in ("trunk", "trunkTip"):
    s = shape(d, i); r0 = shape(d, "trunk")["pts"][0]
    f = lambda p: [r0[0] + (p[0] - r0[0]) * 0.9, r0[1] + (p[1] - r0[1]) * 0.8] + list(p[2:])
    if "pts" in s: s["pts"] = [f(p) for p in s["pts"]]
    else: s["c"] = f(s["c"])
for e in d["extras"]:
    if e.get("id") == "trunk": e["arc"]["R"] *= 0.8
# a shorter tail
T0 = shape(d, "tail")["pts"][0][1]
for i in ids(d, r"^tail"):
    s = shape(d, i)
    if s.get("bone") == "tail" and "pts" in s: s["pts"] = [[p[0], T0 + (p[1] - T0) * 0.72, p[2], p[3]] for p in s["pts"]]
d["tail"]["path"] = [[x, T0 + (y - T0) * 0.72] for x, y in d["tail"]["path"]]

# ---- the coat: shaggy brown hair
for s in shapes(d):
    if s.get("type") in ("horn", "fin") or s.get("op") or s["id"].startswith("nail") or s["id"].startswith("hnail") or s["id"].startswith("tail"): continue
    b = s.get("bone")
    if b in ("legFLl", "legHLl", "footFL", "footHL"): s["pat"] = "shag"; s["hair"] = 0.08
    elif b in ("trunk",): s["hair"] = 0.06
    else: s["pat"] = "shag"; s["hair"] = 0.14
ilib.mark_coat(d, {"withers": 1.0, "back": 0.8, "rump": 0.8, "chest": 1.0, "belly": 1.3, "neck": 1.1, "dewlap": 1.4, "haunch": 0.7, "scapula": 0.8,
                   "skull": 0.6, "forehead": 0.5, "temple": 0.6, "cheek": 0.8, "arm": 0.6, "thigh": 0.6})
d["sculpt"]["coat"] = ilib.wool(0.16, 0.04, 0.008, "@body", "@woolTip", lean=0.97, drop=0.85, skirt=-0.5, face=0.3, rise=0.0, vary=0.3, dark=0.35, darkTip="#2a1a10", sparse=0.25)
d["c"].update({"body": "#5a3e2a", "skin": "#5a3e2a", "muzzle": "#4e3828", "back": "#4c3322", "belly": "#5e4230", "leg": "#3e2c20", "dust": "#38291e",
               "trunk": "#4e3828", "dark": "#2e2018", "ear": "#4a3426", "earIn": "#6a4c3a", "tail": "#3e2c20", "tuft": "#24160c",
               "tusk": "#e2d6b8", "nail": "#8a8070", "lid": "#2e1e14", "woolTip": "#7a5638"})
d["sculpt"]["shade"] = {"back": 0.9, "belly": 1.0, "low": 0.85, "on": "@skin"}
d["params"] = {"bull": True, "cow": False}
d["variants"] = {"cow": {"params": {"bull": False, "cow": True}, "scale": 0.8, "colors": {}}}
d["_variants"] = "VARIANTS: `cow`, the female -- .8 the bull's size, short slender tusks (`tuskCow`)"
d["coats"] = [{"name": "brown"}, {"name": "brown"},
              {"name": "dark", "body": "#42301f", "skin": "#42301f", "back": "#382618", "belly": "#46321f", "woolTip": "#5e4430"},
              {"name": "reddish", "body": "#6a4228", "skin": "#6a4228", "back": "#5a3820", "belly": "#6e4630", "woolTip": "#9a6a40"}]
d["young"] = {"s": 0.3, "n": 1, "side": 1.6, "hop": 0.03, "name": "mastodon calf"}
d["_about"] = ("an AMERICAN MASTODON, Mammut americanum (2026-12-20, code/tools/creaturegen/rework/icemam/mastodon.py, ilib.py): EXTINCT -- the forests "
               "and spruce parkland of North America, ~3.5 million to ~11,000 years ago; a browser of an older branch than elephants and "
               "mammoths. A bull ~2.6 m at the shoulder and ~4.5 m long without its tusks. Built from the African elephant (rig and sculpt) "
               "at .92: legs .07 m shorter and the trunk 1.15x longer (lower, longer, heavier than a mammoth), the back LEVELLED (no peaked "
               "shoulders, no hump); the head moved forward and down, its skull long, low and FLAT with a sloping forehead (no dome); SMALL "
               "ears (the fin at .4); TUSKS 2.2 m leaving the head forward and a little down and out, then curving gently up, near parallel "
               "(the cow's short and slender, `when: cow`); a shorter tail; a coat of shaggy brown hair (shag pattern + ilib.wool strands). "
               "Coats: brown, dark, reddish; variant cow; young. Region: none (extinct; North America -- the north at most).")
save("mammals/mastodon", d)
ilib.reg("mastodon")
ilib.check("mastodon")
if "--shot" in sys.argv: ilib.render("mastodon", sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
