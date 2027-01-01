# THE SLOW LORIS (Nycticebus coucang, the Sunda slow loris -- and the Bengal slow loris as a coat; 2026-12-21,
# rework/living4/slow_loris.py), reshaped from the ring-tailed lemur (its quadruped primate rig, sculpt, ears, hands and
# feet; carn/clib.py helpers). What makes it a loris and not a lemur: NO TAIL (a stub hidden in the fur); a stout, round,
# woolly body on limbs of nearly EQUAL length (the lemur's hind legs the longer), carried level and slow; a ROUND head
# with a SHORT muzzle and HUGE forward EYES, each in a big DARK RING, a WHITE STRIPE between them down the nose; small
# round ears half hidden in the fur; a dark DORSAL STRIPE from the crown down the spine; dense buff-grey to red-brown
# fur, paler beneath. 0.3 m head and body.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import (load, save, shapes, shape, scale_def, snout, ear_fin, lift, grow, move, drop, over, add, paint, head_scale,   # noqa: E402
                  region)
import l4lib   # noqa: E402
l4lib.OUT = "/home/martin/store/apps/multiverse/temp/shots/living5/"

d = load("mammals/lemur")
d["name"] = "slow-loris"
f = 0.95
scale_def(d, f)
# ---- NO TAIL: the lemur's ringed one gone, the rig's a stub under the fur
drop(d, "^tail$", "^tailRoot$")
rp = shape(d, "rump")["c"]
d["tail"] = {"path": [[round(rp[0] - 0.05 * f, 4), round(rp[1] - 0.005, 4)], [round(rp[0] - 0.065 * f, 4), round(rp[1] - 0.02, 4)]], "r1": 0.008, "r2": 0.006, "sway": 2, "speed": 0.3}
# ---- level and stout: the forequarters raised to the hips' height, the trunk fuller and woollier
lift(d, -0.035 * f, -0.085 * f)
for s_ in shapes(d):                      # (the limbs woollier, stouter)
    if region(s_) in ("fore", "hind") and s_.get("type") in ("cone", "tube", "ell") and not s_.get("op"):
        for k in ("ra", "rb"):
            if k in s_: s_[k] = round(s_[k] * 1.2, 5)
        if s_.get("type") == "tube": s_["pts"] = [p[:3] + [round(p[3] * 1.2, 5)] + p[4:] for p in s_["pts"]]
for i, g in (("chest", (1.0, 1.15, 1.18)), ("loin", (1.0, 1.15, 1.2)), ("rump", (1.05, 1.1, 1.15)), ("belly", (1.0, 1.2, 1.2))):
    grow(d, i, *g)
for s in shapes(d):
    if region(s) == "body" and s.get("type") == "ell" and not s.get("op"):
        s["fleece"] = {"amp": 0.0025, "size": 0.01}
# ---- the head: ROUND, the muzzle SHORT, the eyes HUGE and forward in dark rings
e = d["sculpt"]["eyes"]
snout(d, 0.55, x0=e["at"][0] - 0.012 * f)
head_scale(d, 1.15)
grow(d, "cranium", 1.12, 1.1, 1.15); grow(d, "cheek", 1.0, 1.1, 1.15)
e["r"] = round(e["r"] * 1.5, 5); e["at"] = [round(e["at"][0] - 0.004, 4), round(e["at"][1] + 0.002, 4), round(e["at"][2] * 0.95, 4)]; e["socket"] = 1.2
e["from"] = [round(e["at"][0] - 0.04 * f, 4), e["at"][1], round(e["at"][2] * 0.55, 4)]
e["color"] = "#5a3410"
drop(d, "^mask$", "^maskP$")      # (the lemur's black triangles: the loris's rings are paint round the eyes instead)
ea = e["at"]
add(d, paint("ring", [ea[0] - 0.004, ea[1] + 0.001, ea[2]], [0.021 * f, 0.025 * f, 0.02 * f], "@ring", 0.005, bone="head", mirror=True))
add(d, paint("ringUp", [ea[0] - 0.012 * f, ea[1] + 0.016 * f, ea[2] * 0.9], [0.014 * f, 0.016 * f, 0.014 * f], "@ring", 0.005, bone="head", mirror=True))
add(d, paint("ringLow", [ea[0] - 0.002, ea[1] - 0.016 * f, ea[2] * 0.95], [0.012 * f, 0.012 * f, 0.012 * f], "@ring", 0.004, bone="head", mirror=True))
over(d, "cranium", color="@headc")
over(d, "snoutTip", color="@face"); over(d, "cap", color="@stripe")
# the WHITE STRIPE between the eyes, from the forehead down to the nose
cr = shape(d, "cranium")["c"]
for j in range(6):
    t = j / 5
    x = cr[0] + 0.01 * f + 0.05 * f * t; y = cr[1] + 0.028 * f - 0.03 * f * t
    add(d, paint(f"noseStripe{j}", [round(x, 4), round(y, 4), 0], [0.01 * f, 0.008 * f, round((0.0065 - 0.002 * t) * f, 4)], "@white", 0.002, bone="head"))
# ---- the EARS: small and round, half sunk in the fur
ear_fin(d, fx=0.62, fy=0.48, fz=0.62, dy=-0.012 * f, dz=-0.002)
# ---- the DORSAL STRIPE: from the crown over the nape down the spine to the rump
def top(sh_id):
    s = shape(d, sh_id); return [s["c"][0], s["c"][1] + s["r"][1] * 0.95]
pts = [top("cranium"), top("neck"), top("chest"), top("loin"), top("rump")]
for j, (x, y) in enumerate(pts):
    bone = "head" if j == 0 else ("neck" if j == 1 else None)
    add(d, paint(f"dorsal{j}", [round(x, 4), round(y, 4), 0], [0.05 * f if j > 1 else 0.03 * f, 0.02 * f, 0.009 * f], "@stripe", 0.004, bone=bone))
d["c"].update({"headc": "#b8a488", "body": "#a8927a", "leg": "#a08a72", "belly": "#d8cab2", "face": "#c4b294", "cap": "#5a3c28", "mask": "#4a2e1c", "ring": "#4a2c1a",
               "stripe": "#5e3e28", "white": "#f2ece0", "ear": "#9a8470", "earIn": "#c4b098", "hand": "#5e4a3c", "digit": "#6a5444", "foot": "#5e4a3c",
               "nose": "#2a1c16", "eye": "#c07a18", "tail": "#a8927a"})
d["coats"] = [{"name": "Sunda (buff)"}, {"name": "Sunda (buff)"},
              {"name": "Bengal (grey)", "body": "#a8a296", "leg": "#9e9890", "face": "#dcd6cc", "belly": "#d8d2c8", "stripe": "#6a4a34"},
              {"name": "red-brown", "body": "#94664a", "leg": "#8a5e44", "face": "#d0b694", "stripe": "#4a2a18", "ring": "#3a1e10"}]
d["_about"] = ("THE SLOW LORIS, Nycticebus coucang (2026-12-21, code/tools/creaturegen/rework/living4/slow_loris.py): reshaped from the ring-tailed "
               "lemur (its quadruped primate rig, sculpt, ears, hands and feet) at .95 -- 0.3 m head and body; NO TAIL; a stout round woolly "
               "body level on limbs of nearly equal length; a ROUND head with a SHORT muzzle and HUGE forward EYES in big DARK RINGS, a WHITE "
               "STRIPE between them down the nose; small round ears half hidden; a dark DORSAL STRIPE from the crown down the spine; buff-"
               "grey fur, paler beneath. Slow and nocturnal. Coats: Sunda (buff), Bengal (grey), red-brown. Region: india (the Bengal slow "
               "loris of Assam and the north-east), china (Yunnan); the Sunda slow loris of Malaysia, Sumatra and Java.")
save("mammals/slow-loris", d)
hd = d["head"]
l4lib.finish("creatures/mammals/slow-loris", "creatures/mammals/", head=(hd[0] + 0.01, hd[1], 0.14))
