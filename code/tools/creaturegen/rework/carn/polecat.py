# THE EUROPEAN POLECAT (2026-11-21, rework/carn/polecat.py; replaces the kin "weasel at 1.4"). What makes it a polecat:
# a long low mustelid, 42 cm nose to rump and 12 cm at the shoulder, heavier than a weasel -- a thicker trunk arched over
# the loin, a BROADER blunt head, small round ears RIMMED WHITE; the coat two-toned -- dark brown-black guard hairs over
# CREAMY-YELLOW underfur that shows through on the flanks, the legs, chest and tail near black; the FACE a bandit's --
# a DARK MASK across the eyes on a PALE face: white muzzle and chin, a white band across the brow between eyes and ears.
# A 14 cm tail, dark, a little bushy. Base: the least weasel (its rig and sculpt) at 2.0, the trunk thickened and
# arched, the head broadened, the weasel's own coat pattern (fixed in metres to the weasel's size) replaced by paints.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/weasel")
scale_def(d, 2.0)
d["name"] = "polecat"; d.pop("variants", None)
d["shy"] = 5
# ---- a heavier trunk, arched over the loin
for i, (gx, gy, gz) in (("rump", (1.05, 1.18, 1.2)), ("loin", (1.05, 1.22, 1.22)), ("waist", (1.0, 1.15, 1.18)), ("chest", (1.0, 1.12, 1.15))):
    grow(d, i, gx, gy, gz)
move(d, "loin", 0, 0.006, 0); move(d, "rump", 0, 0.004, 0)
for s in shapes(d):
    if region(s) in ("fore", "hind") and s.get("type") == "cone": s["ra"] *= 1.15; s["rb"] *= 1.15
grow(d, "thigh", 1.1, 1.1, 1.15); grow(d, "paw", 1.1, 1.0, 1.1); grow(d, "foot", 1.05, 1.0, 1.1)
# ---- the head: broader and blunter, small round ears
grow(d, "cranium", 1.0, 1.08, 1.15); grow(d, "cheek", 1.05, 1.1, 1.2)
snout(d, 0.92, fz=1.15, fy=1.05)
ear_fin(d, 1.05, 0.95, 1.05, color="@ear", inner="@earIn", rimColor="@white")
for s in shapes(d):
    if s.get("type") == "fin": s["rim"] = s.get("rim", 0.002) * 1.6
head_scale(d, 1.08)

# ---- the TAIL: 14 cm, dark, a little bushy
drop(d, "tail")
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.75, ru["c"][1] + ru["r"][1] * 0.2]
tail_arc(d, root, 0.2, 1.5, 2.2, 0.012, 0.009, n=4, sway=14, speed=0.7)
tail_sweep(d, lambda t: 0.011 + 0.004 * math.sin(min(1, t * 2) * math.pi / 2) - (0.009 * ((t - 0.7) / 0.3) ** 2 if t > 0.7 else 0),
           m=10, k=0.008, kc=0.004, hair=0.15, color="@tail", fleece={"amp": 0.0015, "size": 0.006})

# ---- the coat: dark over creamy underfur, near-black legs and chest; the face mask
for s in shapes(d):
    if s.get("pat") == "weasel": s["pat"] = "agouti"
for i in ("arm", "forearm", "thigh", "shank"): over(d, i, color="@leg")
over(d, "paw", color="@leg"); over(d, "foot", color="@leg"); over(d, "chest", color="@dark")
lo, ru = shape(d, "loin"), shape(d, "rump")
# (the pale underfur showing on the flanks: soft cream paints low along the side)
for i, s in enumerate((shape(d, "waist"), lo, ru)):
    add(d, paint(f"under{i}", [s["c"][0], s["c"][1] - s["r"][1] * 0.15, s["r"][2] + 0.004], [s["r"][0] * 0.8, s["r"][1] * 0.4, 0.022], "@under", 0.014, mirror=True))
# the face: pale ground, the dark mask over the eyes, the white muzzle and brow band
e = d["sculpt"]["eyes"]["at"]; cr = shape(d, "cranium"); mz = shape(d, "muzzle")
for i in ("muzzle", "jaw"): over(d, i, color="@white")
over(d, "cheek", color="@face"); over(d, "cranium", color="@body")
add(d, paint("mask", [e[0] - 0.003, e[1] - 0.001, e[2]], [0.017, 0.009, 0.014], "@mask", 0.003, bone="head", rot=[0, 0, -10], mirror=True))
add(d, paint("bridge", [e[0] + 0.004, e[1] + 0.004, 0], [0.012, 0.006, 0.008], "@mask", 0.003, bone="head", rot=[0, 0, -15]))
add(d, paint("brow", [e[0] - 0.012, e[1] + 0.01, 0.0], [0.006, 0.0065, 0.04], "@white", 0.003, bone="head", rot=[0, 0, -20]))
add(d, paint("cheekW", [e[0] - 0.006, e[1] - 0.014, e[2] + 0.004], [0.014, 0.006, 0.012], "@white", 0.003, bone="head", rot=[0, 0, 10], mirror=True))
n = shape(d, "nose"); n["r"] = [v * 1.3 for v in n["r"]]; n["c"][0] += 0.001; n["wet"] = 0.3
w = shape(d, "whiskers"); w["len"] = [v * 0.65 for v in w["len"]] if isinstance(w.get("len"), list) else w.get("len")
d["c"].update({"body": "#3a2a20", "muzzle": "#e8e0d0", "ear": "#3a2a20", "leg": "#1a1410", "tail": "#1e1612", "eye": "#060404",
               "nose": "#2a1a16", "belly": "#2a201a", "paw": "#1a1410", "lid": "#100a08", "white": "#e8e0d0", "face": "#6a5a48",
               "mask": "#1a1410", "dark": "#22180f", "under": "#8e7650", "earIn": "#4a3a2e", "whisker": "#d8d0c4"})
d["coats"] = [{"name": "dark (wild)"}, {"name": "dark (wild)"},
              {"name": "pale (steppe-like)", "body": "#6a5440", "under": "#d4c090", "face": "#8a7a64"},
              {"name": "dusky", "body": "#2a2018", "under": "#8a7450"}]
d["_coats"] = "COATS: the wild dark polecat mostly; paler, yellower animals (the underfur showing more) and dusky ones"
d["_about"] = ("THE EUROPEAN POLECAT (2026-11-21, code/tools/creaturegen/rework/carn/polecat.py): built from the least weasel (its rig and "
               "sculpt) at 2.0 and reshaped -- the trunk 20% thicker and arched over the loin, stouter legs; a broader, blunter "
               "head (cranium and cheeks widened, the muzzle shortened to .92), small round white-rimmed ears; a 14 cm dark, "
               "slightly bushy tail (one sweep); dark brown with the creamy underfur showing low on the flanks (paints), near-black "
               "legs, chest and tail; the bandit face: a dark mask across the eyes and bridge on a pale face, white muzzle, chin, "
               "cheek patches and a white band across the brow (paints). The weasel's own coat pattern (fixed to its size) is "
               "replaced by agouti fur and paints. Written whole by its script.")
run("mammals/polecat", "polecat", d, head=0.06)
