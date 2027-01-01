# ESTEMMENOSUCHUS mirabilis (2026-12-21): EXTINCT -- a dinocephalian THERAPSID (on the line to mammals, not a dinosaur) of
# the Middle Permian of Russia (the Cis-Urals, Ocher), ~267 million years ago; ~3-4 m long, heavy-bodied, a big head
# (~65 cm) crowned with BRANCHED BONY HORNS: a tall pair rising up and out over the eyes (the frontal/postorbital
# horns, each forking into short tines), a pair jutting sideways from the cheeks (the jugal horns) and low knobs on the
# snout; big canine tusks; legs more upright than a pelycosaur's; a short tail; skin smooth and glandular (fossil skin
# impressions: no scales, no hair).
# Built from the dimetrodon (parts rig and sculpt): the sail, spines and scale pattern gone; the head 1.35x about its
# joint with the horns added before it; then one point map over the rig and every shape -- the limbs drawn in under the
# body (more upright, the body raised), the tail shortened -- and the whole scaled 1.15 (ilib.warp_parts).
import sys, os, math, json, copy
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import map_shape
import ilib

NAME = "estemmenosuchus"
REPO = os.path.normpath(os.path.join(HERE, "../..", "..", "..", ".."))
d = read(os.path.join(REPO, "assets/creatures/dinosaurs/dimetrodon.json"))
d["name"] = NAME
SH = d["sculpt"]["shape"]
DROP = {"sail", "spine", "mask"}
SH[:] = [s for s in SH if s["id"] not in DROP and not s["id"].startswith(("bar", "ring"))]
for s in SH:
    s.pop("pat", None); s.pop("frame", None)
byid = lambda i: next(s for s in SH if s["id"] == i)
# ---- a heavier, deeper trunk
for i, f in (("trunk", (1.05, 1.4, 1.2)), ("chest", (1.1, 1.45, 1.2)), ("hips", (1.0, 1.3, 1.15)), ("belly", (1.0, 1.5, 1.15)), ("neck", (1.1, 1.35, 1.25))):
    s = byid(i); s["r"] = [round(s["r"][k] * f[k], 4) for k in range(3)]
byid("belly")["c"][1] -= 0.04
SH[:] = [s for s in SH if s["id"] != "dorsum"]      # (its long flat ridge stood off the deeper back as a fin)
# ---- the HORNS (in the dimetrodon's head frame, before the head is scaled)
def H(id, pts, color="@horn", **kw): return ilib.horn(id, [[round(v, 4) for v in p] for p in pts], color, "head", mirror=True, up=[1, 0, 0], aspect=0.75, **kw)
SH += [
    # the tall upper horn: up and out from over the eye, forking near its middle
    H("hornUp", [[0.95, 0.6, 0.045, 0.034], [0.948, 0.67, 0.075, 0.03], [0.94, 0.74, 0.11, 0.024], [0.93, 0.8, 0.14, 0.017], [0.925, 0.85, 0.16, 0.009], [0.925, 0.875, 0.165, 0.0]]),
    H("hornUpF", [[0.942, 0.73, 0.105, 0.018], [0.975, 0.77, 0.115, 0.013], [1.005, 0.8, 0.12, 0.007], [1.02, 0.815, 0.12, 0.0]]),
    H("hornUpB", [[0.935, 0.77, 0.12, 0.016], [0.905, 0.8, 0.135, 0.011], [0.885, 0.825, 0.14, 0.006], [0.875, 0.835, 0.14, 0.0]]),
    H("hornUpT", [[0.928, 0.82, 0.15, 0.011], [0.94, 0.845, 0.185, 0.008], [0.945, 0.86, 0.205, 0.0]]),
    # the cheek (jugal) horns: out to the side and a little down, a short fork at the end
    H("hornJ", [[0.93, 0.47, 0.06, 0.03], [0.93, 0.465, 0.1, 0.026], [0.925, 0.455, 0.14, 0.019], [0.915, 0.44, 0.175, 0.011], [0.905, 0.425, 0.195, 0.0]]),
    H("hornJF", [[0.926, 0.457, 0.14, 0.012], [0.95, 0.455, 0.165, 0.008], [0.965, 0.45, 0.18, 0.0]]),
    # the snout knobs
    ilib.ell("nasalKnob", [1.13, 0.575, 0.03], [0.03, 0.022, 0.02], "@horn", k=0.012, bone="head", mirror=True),
    ilib.ell("browBoss", [0.97, 0.63, 0.05], [0.05, 0.025, 0.03], "@head", k=0.02, bone="head", mirror=True),
]
# ---- the head 1.35x about its joint (the horns with it)
J = [0.8, 0.48, 0.0]; HS = 1.35
PH = lambda p: [J[0] + (p[0] - J[0]) * HS, J[1] + (p[1] - J[1]) * HS, p[2] * HS]
for s in SH:
    if s.get("bone") == "head": map_shape(s, lambda p: PH(p[:3]), HS)
E = d["sculpt"]["eyes"]; E["at"] = PH(E["at"]); E["from"] = PH(E["from"]); E["r"] *= HS * 0.9
for p in d["parts"]:
    if p["id"] == "head":
        sz = p["size"]; sz["r1"] *= HS; sz["r2"] *= HS
        for k in ("c", "b"): sz[k] = [v * HS for v in sz[k]]
# ---- one point map: the limbs drawn in under the body, the body raised, the tail shortened; then all 1.15x
Z0, ZK, LIFT, Y0 = 0.16, 0.45, 0.14, 0.4
def P(p):
    x, y, z = p[:3]
    az = abs(z); z2 = math.copysign(min(az, Z0) + max(0.0, az - Z0) * ZK, z) if az > 1e-9 else 0.0
    y2 = y + LIFT * min(1.0, max(0.0, y) / Y0)
    x2 = x if x > -0.7 else -0.7 + (x + 0.7) * 0.62
    return [x2 * 1.15, y2 * 1.15, z2 * 1.15]
ilib.warp_parts(d, P, 1.15)
for s in SH:      # (the limbs a little stouter)
    if s.get("bone", "").startswith("leg") and s["type"] == "tube":
        s["pts"] = [q[:3] + [round(q[3] * 1.2, 4)] + q[4:] for q in s["pts"]]
# ---- colours, coats
c = d["colors"]
c.update({"back": "#6a5c48", "head": "#665844", "limb": "#605240", "jaw": "#8a7a62", "belly": "#a8987a", "stripe": "#3a3024", "horn": "#8a7a5e"})
for k in ("sail", "sailMid", "sailRim", "spine", "spineTip"): c.pop(k, None)
coats = {"brown": {}, "rust": {"back": "#74503a", "head": "#704c36", "limb": "#664632", "belly": "#b49478", "horn": "#94765a"},
         "slate": {"back": "#545650", "head": "#52544e", "limb": "#4c4e48", "belly": "#9a988a", "horn": "#86826e"}}
d["coats"] = [{"name": k, **({"colors": v} if v else {})} for k, v in coats.items()]
d["variants"] = {k: {"colors": v} for k, v in coats.items()}
d["variants"]["juvenile"] = {"scale": 0.4, "colors": {}}
d["flags"]["legLen"] = round(d["flags"].get("legLen", 0.4) * 1.5, 3)
d["sculpt"]["shade"] = {"back": 0.88, "belly": 1.08, "on": "@back"}
d["_about"] = ("ESTEMMENOSUCHUS mirabilis (2026-12-21, code/tools/creaturegen/rework/icemam/estemmenosuchus.py): EXTINCT -- a dinocephalian "
               "THERAPSID (on the line to mammals; not a dinosaur, filed beside the dimetrodon) of the Middle Permian of Russia "
               "(Ocher, the Cis-Urals), ~267 million years ago; ~3.4 m here. Built from the dimetrodon: the sail and spines gone, "
               "a deeper heavier trunk, the limbs drawn in under the body and the body raised (more upright than a pelycosaur), "
               "a shorter tail; the HEAD 1.35x with BRANCHED BONY HORNS -- a tall pair rising up and out over the eyes, each "
               "forked into tines, a pair jutting sideways from the cheeks with a short fork, low knobs on the snout and brow "
               "bosses -- and big canine tusks; smooth glandular skin (no scales, no hair: fossil skin impressions), brown. "
               "Coats: brown, rust, slate; juvenile. Region: none (extinct).")
out = os.path.join(REPO, f"assets/creatures/dinosaurs/{NAME}.json")
sys.path.insert(0, os.path.join(HERE, "..", "..", "sc", "sea2", "gen"))
from sealib import dumps_def
open(out, "w").write(dumps_def(d, 4)); print("wrote", out)
ilib.reg(NAME, "dinosaurs")
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head", "dinosaurs")
