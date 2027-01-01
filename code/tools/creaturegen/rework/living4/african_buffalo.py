# THE AFRICAN BUFFALO (Syncerus caffer, the Cape buffalo; 2026-12-21, rework/living4/african_buffalo.py), reshaped from
# the water buffalo (its rig, sculpt, ears, tail; carn/clib.py helpers) the way indian_rhino.py reshapes the white rhino.
# What makes it the Cape buffalo and not the water buffalo: the HORNS -- their bases fused across the top of the head into
# the BOSS, a heavy ridged shield, from it the horns sweep OUT and DOWN past the cheeks, then hook UP and IN, the tips
# turned up and a little back (the bull's ~1 m across); the EARS big and DROOPING below the horns, fringed; BLACK all
# over (no pale stockings, no white chevron), the bull's coat thin and the skin showing grey; a short heavy head, a broad
# wet muzzle; a deep chest, the back nearly level behind a low hump, NO big dewlap; a TUFTED tail. 1.5 m at the shoulder.
# Variant `cow`: .85, the boss open (two horn bases), the horns slighter; variant `forest` (the forest buffalo, S. c.
# nanus): .62, RED-brown, the horns small and swept back, ears with long pale fringes.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import load, save, shapes, shape, scale_def, grow, move, drop, over, add, paint, map_shape   # noqa: E402
import l4lib   # noqa: E402
l4lib.OUT = "/home/martin/store/apps/multiverse/temp/shots/living5/"

d = load("mammals/water-buffalo")
d["name"] = "african-buffalo"
d.pop("extras", None); d.pop("mount", None); d.pop("draft", None)
f = 0.95
scale_def(d, f)
d["params"] = {"cape": True, "boss": True, "forest": False}
drop(d, "^chevron$")
grow(d, "dewlap", 0.8, 0.45, 0.9); move(d, "dewlap", 0, 0.08 * f, 0); grow(d, "dewlap2", 0.8, 0.5, 0.9)
grow(d, "hump", 1.0, 0.85, 1.0)
for i in ("forehead", "poll", "face"): grow(d, i, 1.0, 1.0, 1.05)

# ---- the HORNS. Head-frame points: the poll's top; z out to the side
po = shape(d, "poll")["c"]; fh = shape(d, "forehead")["c"]
X0, Y0 = po[0] + 0.03 * f, po[1] + 0.06 * f        # (the boss's middle, on the crown)
def horn(sc, base_z, drop_, spread, up, r0, when):
    """out and down past the cheek, then up and in: (x, y, z, r) in metres, sc the size"""
    P = [(0.00, 0.00, base_z, r0), (-0.01, 0.0, base_z + 0.10, r0 * 0.95), (-0.02, -0.025, base_z + 0.2, r0 * 0.82),
         (-0.05, -drop_ * 0.75, spread * 0.72, r0 * 0.66), (-0.06, -drop_, spread * 0.92, r0 * 0.52),
         (-0.05, -drop_ * 0.8, spread * 1.0, r0 * 0.42), (-0.04, -drop_ * 0.35, spread * 1.0, r0 * 0.32),
         (-0.05, up * 0.3, spread * 0.95, r0 * 0.22), (-0.07, up * 0.75, spread * 0.86, r0 * 0.12), (-0.09, up, spread * 0.78, 0.0)]
    pts = [[round(X0 + x * sc, 4), round(Y0 + y * sc, 4), round(z * sc, 4), round(r * sc, 4)] for x, y, z, r in P]
    return {"id": "horn" if when == "boss" else "horn_" + when, "type": "horn", "bone": "head", "pts": pts, "color": "@hornc", "mirror": True,
            "up": [0, 1, 0], "tip": "@hornTip", "tipAt": 0.7, "fair": round(0.03 * sc, 4), "pat": "ridges", "when": when, "sides": 12}
drop(d, "^horn$")
HS = 1 / d["headScale"]                   # (the head's shapes are drawn x headScale about its joint: the horns' metres undone)
add(d, horn(f * HS, 0.04, 0.16, 0.42, 0.17, 0.075, "boss"))
add(d, horn(f * HS * 0.8, 0.1, 0.1, 0.4, 0.15, 0.055, "cow"))
# the forest buffalo's: short, out and swept BACK, no droop
fp = [(0.0, 0.0, 0.08, 0.05), (-0.04, 0.02, 0.14, 0.045), (-0.1, 0.04, 0.19, 0.035), (-0.17, 0.07, 0.21, 0.022), (-0.24, 0.1, 0.2, 0.0)]
add(d, {"id": "horn_forest", "type": "horn", "bone": "head", "pts": [[round(X0 + x * f * HS, 4), round(Y0 + y * f * HS - 0.02, 4), round(z * f * HS, 4), round(r * f * HS, 4)] for x, y, z, r in fp],
        "color": "@hornc", "mirror": True, "up": [0, 1, 0], "tip": "@hornTip", "tipAt": 0.6, "fair": 0.02, "pat": "ridges", "when": "forest", "sides": 10})
# the BOSS: the bull's fused horn bases, a broad ridged shield over the crown (two lobes meeting on the middle line)
add(d, {"id": "boss", "type": "ell", "bone": "head", "c": [round(X0 - 0.005, 4), round(Y0 - 0.005, 4), round(0.1 * f * HS, 4)], "r": [round(0.1 * f * HS, 4), round(0.05 * f * HS, 4), round(0.12 * f * HS, 4)],
        "rot": [0, 0, -18], "k": round(0.03 * f, 4), "color": "@hornc", "pat": "ridges", "mirror": True, "when": "boss"})
add(d, {"id": "bossMid", "type": "ell", "bone": "head", "c": [round(X0 - 0.01, 4), round(Y0 - 0.02, 4), 0], "r": [round(0.09 * f * HS, 4), round(0.045 * f * HS, 4), round(0.08 * f * HS, 4)],
        "rot": [0, 0, -18], "k": round(0.03 * f, 4), "color": "@hornc", "when": "boss"})
add(d, {"id": "bossC", "type": "ell", "bone": "head", "c": [round(X0 - 0.01, 4), round(Y0 - 0.03, 4), round(0.1 * f * 0.8, 4)], "r": [round(0.07 * f, 4), round(0.04 * f, 4), round(0.07 * f, 4)],
        "rot": [0, 0, -18], "k": round(0.025 * f, 4), "color": "@hornc", "mirror": True, "when": "cow"})

# ---- the EARS: big, DROOPING under the horns -- each fin swung down ~45 degrees about its root, a little bigger
for s in shapes(d):
    if s.get("type") == "fin" and s.get("id", "").startswith("ear"):
        r0 = [sum(p[i] for p in s["root"]) / len(s["root"]) for i in range(3)]
        A = math.radians(-35); ca, sa = math.cos(A), math.sin(A)
        def R(p, r0=r0):
            q = [p[i] - r0[i] for i in range(3)]
            q = [q[0] * 1.2, q[1] * 1.35, q[2] * 1.3]
            return [r0[0] + q[0] - 0.02 * f, r0[1] + q[1] * ca + q[2] * sa, r0[2] - q[1] * sa + q[2] * ca]
        map_shape(s, R, 1.1)
over(d, "nostril", color="@nose"); over(d, "nose", wet=0.3)   # (the water buffalo's nostrils had no colour: a pale cut)
# ---- black, no stockings
d["c"].update({"body": "#1e1c1b", "fore": "#201e1c", "head": "#1c1a19", "muzzle": "#262322", "leg": "#1c1a19", "foot": "#121110",
               "ear": "#1e1c1b", "earIn": "#3a3432", "tail": "#1c1a19", "tuft": "#121110", "belly": "#2a2726", "nose": "#121110",
               "hornc": "#2e2a26", "hornTip": "#141210"})
d["sculpt"]["shade"].update({"back": 0.9, "belly": 1.15})
d["coats"] = [{"name": "black"}, {"name": "black"}, {"name": "grey (thin-coated old bull)", "body": "#363433", "fore": "#383634", "head": "#2c2a29", "belly": "#3e3c3a"},
              {"name": "mud-caked", "body": "#4a3e32", "fore": "#4e4234", "leg": "#3e342a", "belly": "#54483a"}]
d["variants"] = {"cow": {"scale": 0.85, "params": {"boss": False, "cow": True}, "colors": {"body": "#2a2420", "fore": "#2c2622", "head": "#28221e"}},
                 "forest": {"scale": 0.62, "params": {"boss": False, "cape": False, "forest": True},
                            "colors": {"body": "#7a3a20", "fore": "#7e3e22", "head": "#6e341c", "leg": "#4a2414", "belly": "#8a4a2c", "ear": "#7a3a20",
                                       "earIn": "#e0d0b8", "tail": "#6a321c", "muzzle": "#3a2218", "hornc": "#3a3028"}}}
d["_variants"] = "VARIANTS: `cow` -- .85, no fused boss (two horn bases), slighter horns, brown-black; `forest` -- the forest buffalo: .62, red-brown, short swept-back horns"
d["_about"] = ("THE AFRICAN (CAPE) BUFFALO, Syncerus caffer (2026-12-21, code/tools/creaturegen/rework/living4/african_buffalo.py): reshaped from "
               "the water buffalo (its rig, sculpt, ears, tail) at .95 -- 1.5 m at the shoulder, heavy, a deep chest, a low hump, no big "
               "dewlap; BLACK all over (no stockings, no chevron); the bull's HORNS fused across the crown into the ridged BOSS, then sweeping "
               "OUT and DOWN past the cheeks and hooking UP and IN, the tips up (~1 m across); big DROOPING ears under the horns; a broad "
               "wet muzzle; a tufted tail. Variants: `cow` (.85, no boss, slighter horns), `forest` (the forest buffalo: .62, red-brown, "
               "short swept-back horns). Coats: black, grey, mud-caked. Region: none of the fauna regions (sub-Saharan Africa: the "
               "savanna and woodland from Ethiopia and Kenya to the Cape; the forest buffalo the Congo basin and West Africa).")
save("mammals/african-buffalo", d)
hd = d["head"]
l4lib.finish("creatures/mammals/african-buffalo", "creatures/mammals/", head=(hd[0] + 0.15, hd[1] - 0.05, 1.3))
