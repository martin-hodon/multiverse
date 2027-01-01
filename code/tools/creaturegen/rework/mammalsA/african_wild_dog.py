# THE AFRICAN WILD DOG (2026-12-19, rework/mammalsA): Lycaon pictus, the painted wolf, ~0.95 m nose to rump, 0.7 m at
# the shoulder, ~25 kg. What makes it a wild dog and not a wolf: LANKY -- long thin legs under a slim, deep-chested,
# tucked-up body; a broad head with a SHORT, broad, BLACK muzzle and a black stripe up the forehead; HUGE ROUNDED EARS,
# black, standing up and facing forward; the PATCHWORK coat -- irregular blotches of black, tan-yellow and white all over
# the body and legs, no two sides alike; a bushy tail, tan at the root, black in the middle, WHITE at the tip. Base: the
# grey wolf (its rig and sculpt) at .82, the legs lifted, the trunk shortened and slimmed, the ruff gone, the muzzle cut
# and broadened, new round ears (aprim.ear), a new tail, the coat's blotches as seeded paints laid on the trunk's, neck's
# and legs' shapes (each on its shape's bone, so they walk with it).
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alib import *

d = load("mammals/wolf")
scale_def(d, 0.82)
d["name"] = "african-wild-dog"; d.pop("variants", None); d.pop("_coats", None)
d["shy"] = 9
# ---- lanky: the legs longer, the trunk shorter and slimmer, the loin tucked
lift(d, 0.075, 0.07)
shorten(d, 1.1)   # (2026-12-19 motion review round 3: 0.9 -> 1.1 -- at 0.9 the barrel was short for the lifted legs, hips to
#  shoulders .86 of the hip height (wolf 1.13, coyote 1.07): a crouched hyena, the hind feet planted behind the rump. Now ~1.05)
region_map(d, ("body",), lambda p: [p[0], p[1], p[2] * 0.86], 1.0, [1, 1, 0.86])
region_map(d, ("neck",), lambda p: [p[0], p[1], p[2] * 0.8], 1.0, [0.92, 0.9, 0.8])
grow(d, "belly", 0.85, 0.8, 0.85); grow(d, "loin", 1.0, 0.9, 0.95)
for s in shapes(d):
    # (2026-12-19 motion review: the hind shank and foot NOT thinned -- thinned like the rest they came out stick-thin
    #  below the hock, the foot a flat plank, through the walk)
    if region(s) in ("fore", "hind") and s.get("type") in ("cone", "tube") and s.get("bone") not in ("legHLl", "legHRl", "footHL", "footHR"):
        if s["type"] == "cone": s["ra"] *= 0.86; s["rb"] *= 0.86
        else: s["pts"] = [p[:3] + [p[3] * 0.86] + p[4:] for p in s["pts"]]
# ---- the head: no ruff, a broad SHORT muzzle, the cranium broad
drop(d, "ruffP0", "ruffP1", "ruffC")
grow(d, "zygo", 1.05, 1.0, 1.08)
grow(d, "cranium", 1.0, 1.0, 1.06)
snout(d, 0.86, fy=1.06, fz=1.12)
# ---- the EARS: huge and round, standing up, the hollow turned forward
# (a new round cupped sheet, alib.round_ear: its root where the wolf's was, standing up and out, the hollow forward)
old = shape(d, "ear")
rt = old["root"]; rm = [(rt[0][i] + rt[1][i]) / 2 for i in range(3)]
tip = max(old["edge"], key=lambda p: p[1])
out = [tip[i] - rm[i] for i in range(3)]
drop(d, "ear")
E = round_ear("ear", [rm[0] - 0.004, rm[1] - 0.006, rm[2] + 0.004], [out[0] * 0.4, out[1], out[2] * 1.3], [-1, 0.15, -0.25], 0.12, 0.05,
              "@ear", "@earIn", bone="earL", cup=0.3, tip=0.5, n=25, thick=0.004, rimW=0.003)
E["fair"] = {"r": 0.014, "sink": 3}
add(d, E)

# ---- the TAIL: bushy, hanging, tan root, black middle, white tip
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.75, ru["c"][1] + ru["r"][1] * 0.45]
tail_arc(d, root, 0.42, 1.95, 2.95, 0.035, 0.045, n=5, sway=14, speed=0.8)
tail_sweep(d, lambda t: 0.026 + 0.03 * math.sin(min(1, t * 1.6) * math.pi / 2) - (0.028 * ((t - 0.78) / 0.22) ** 2 if t > 0.78 else 0),
           m=12, k=0.016, kc=0.008, hair=1, pat="agouti", color="@tan", bands=[[0.3, 0.66, "@black"], [0.66, 1.0, "@white"]])

# THE HAUNCH ENDS AT THE STIFLE (round 3): the wolf's thigh, lifted, hung to y .285 over the stifle -- a hyena's low haunch;
# now it ends there and the shank shows below it
th = shape(d, "thigh"); th["c"][1] = 0.44; th["r"][1] = 0.10
# A COMPACT CURSORIAL PAW (round 3): the foot [.0476, .0279, .041] read as a long flat paddle on the tan socks -- now
# [.040, .024, .030], and the paw's shapes drawn in 20 % along x about the ankle
d["legs"]["foot"] = [0.040, 0.024, 0.030]
for q in shapes(d):
    b = q.get("bone", "")
    if b.startswith("foot"):
        ax = d["legs"]["front" if b.startswith("footF") else "hind"][0]
        map_shape(q, lambda p, ax=ax: [ax + (p[0] - ax) * 0.8, p[1], p[2]], 1.0, [0.8, 1, 1])
# ---- the PATCHWORK: seeded blotches on the trunk, neck and legs (each on its shape's bone), black, tan and white
rng = random.Random(1907)
HOSTS = {"chest": 14, "loin": 16, "rump": 12, "withers": 4, "neck": 6, "scapula": 4, "thigh": 6, "arm": 4, "gaskin": 4, "forearm": 4}
def on_ell(s, u, v):
    """a point on ellipsoid / cone shape s at angles u (round the x axis) and v (along it)"""
    if s["type"] == "ell":
        c, r = s["c"], s["r"]; th = math.radians((s.get("rot") or [0, 0, 0])[2])
        x, y, z = r[0] * math.cos(v), r[1] * math.sin(v) * math.cos(u), r[2] * math.sin(v) * math.sin(u)
        return [c[0] + x * math.cos(th) - y * math.sin(th), c[1] + x * math.sin(th) + y * math.cos(th), c[2] + z]
    if s["type"] == "cone":
        t = (v / math.pi); a, b = s["a"], s["b"]; R = s["ra"] + (s["rb"] - s["ra"]) * t
        p = [a[i] + (b[i] - a[i]) * t for i in range(3)]
        return [p[0] + R * 0.3 * math.cos(u), p[1], p[2] + R * math.sin(u)]
    pts = s["pts"]; i = min(len(pts) - 1, int(v / math.pi * len(pts))); p = pts[i]
    return [p[0], p[1], p[2] + p[3] * math.sin(u)]
n = 0
PAL = ["@tan", "@tan", "@yellow", "@white", "@cream", "@black"]
LEGPAL = ["@black", "@black", "@white", "@tan"]
for hid, cnt in HOSTS.items():
    h = shape(d, hid)
    for j in range(cnt):
        side = 1 if j % 2 == 0 else -1
        u = side * rng.uniform(0.25, 2.3) if hid not in ("neck",) else side * rng.uniform(0.2, 2.0)
        v = rng.uniform(0.35, 2.8)
        p = on_ell(h, u, v)
        if h.get("mirror"): p[2] = abs(p[2]) if side > 0 else abs(p[2])   # (a mirrored host's blotch: on its own side, the mirror makes the other)
        big = 0.028 if hid in ("arm", "gaskin", "forearm", "thigh") else 0.06
        r = [big * rng.uniform(0.7, 1.4), big * rng.uniform(0.6, 1.2), big * rng.uniform(0.6, 1.2)]
        col = rng.choice(LEGPAL if hid in ("arm", "gaskin", "forearm") else PAL)
        s = {"id": f"blot{n}", "type": "ell", "op": "paint", "c": [round(x, 4) for x in p], "r": [round(x, 4) for x in r],
             "rot": [0, 0, rng.randint(-40, 40)], "kc": round(big * 0.04, 4), "color": col}   # (round 3: kc .1 -> .04 of its size: crisp patch edges, not blurred discs with halos)
        if h.get("bone"): s["bone"] = h["bone"]
        if h.get("mirror"): s["mirror"] = True
        add(d, s); n += 1
# the face: tan forehead and cheeks, the BLACK muzzle and the black stripe up the forehead to between the ears
cr = shape(d, "cranium"); mz = shape(d, "muzzle"); nose = shape(d, "nose")
add(d, paint("faceBlack", [mz["c"][0] + 0.01, mz["c"][1], 0], [mz["r"][0] * 1.5, mz["r"][1] * 1.8, mz["r"][2] * 1.9], "@black", 0.008, bone="head"))
add(d, paint("blaze", [cr["c"][0] + 0.03, cr["c"][1] + cr["r"][1] * 0.8, 0], [0.075, 0.07, 0.012], "@black", 0.004, bone="head", rot=[0, 0, -12]))
add(d, paint("throatB", [shape(d, "throat")["c"][0], shape(d, "throat")["c"][1] - 0.01, 0], [0.06, 0.05, 0.05], "@black", 0.01, bone="neck"))
over(d, "whiskers", color="#141210")

d["c"] = {"body": "#2a231e", "saddle": "#2a231e", "yellow": "#c8a456", "head": "#a8844a", "mask": "#b08c52", "muzzleC": "#1a1614", "muzzle": "#1a1614", "lip": "#1e1a16",
          "belly": "#3a3028", "chestc": "#3a3028", "throat": "#2a231e", "leg": "#a07a44", "foot": "#5a4c36", "ear": "#161412", "earIn": "#181614",
          "tail": "#2a231e", "tan": "#a8804a", "black": "#161412", "white": "#ece6d8", "cream": "#d6c8a2", "eye": "#5a3a16", "nose": "#141010",
          "lid": "#161412", "tip": "#ece6d8"}
d["coats"] = [{"name": "painted"}, {"name": "painted"},
              {"name": "dark", "tan": "#7a5e36", "yellow": "#9a7c44", "cream": "#a89878", "leg": "#6a5236"},
              {"name": "pale", "body": "#4a3e30", "saddle": "#4a3e30", "tan": "#c8a464", "yellow": "#d8b870", "cream": "#e4dcc4", "leg": "#b09868"}]
# (2026-12-19 motion review round 3: finer -- the crisper patches' edges came out as shards at the shoulder and tail root)
d["sculpt"]["mesh"] = {"tris": [10500, 2600], "focus": {"head": 4, "earL": 3, "earR": 3}}
# a shorter step for the long legs (the default .32 / .48 of the leg's reach put the hind foot behind the rump at the
# end of the stance): .26 / .40
Lg = d["legs"]["front"][1] - 0.024 - 0.02
d["gaits"] = {"walk": {"stride": round(0.26 * Lg, 4)}, "run": {"stride": round(0.40 * Lg, 4)}}
# (2026-12-19 motion review: the hind legs folded less -- at the paw default (1.032) the lifted, lanky hind leg stood
#  with its hock up by the belly and the cannon raked back ~45 degrees in every phase; a cursorial dog's hind cannon
#  is near upright at stance)
d["legs"]["bend"] = [1.008, 1.003]
d["_about"] = ("THE AFRICAN WILD DOG (2026-12-19, code/tools/creaturegen/rework/mammalsA/african_wild_dog.py): built from the grey wolf (its rig "
               "and sculpt) at .82 and reshaped -- LANKY: the legs lifted 7 cm and thinned, the trunk shortened to .9 and slimmed, the loin "
               "tucked (0.7 m at the shoulder, ~0.95 m nose to rump); the ruff gone, a broad SHORT BLACK muzzle and a black stripe up the "
               "forehead, HUGE ROUNDED black ears (alib.round_ear, 12 cm) turned forward; the PATCHWORK coat -- 94 seeded blotches of tan, yellow, white, cream and black on a black-brown ground, "
               "laid on the trunk, neck and leg shapes; a bushy hanging tail, tan at the root, black in the middle, "
               "white at the tip. Coats: painted (twice), dark, pale. Written whole by its script.")
run("mammals/african-wild-dog", "african-wild-dog", d, head=0.2)
