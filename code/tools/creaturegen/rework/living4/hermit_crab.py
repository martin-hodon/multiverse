# THE HERMIT CRAB (Pagurus bernhardus, the common hermit crab of Europe's shores; 2026-12-21, rework/living4/hermit_crab.py),
# reshaped from the edible crab (sea/crab: its rig, chelipeds and walking legs) TURNED to walk forward (+x: the crab was
# built facing +z, walking sideways) and given a borrowed SNAIL SHELL. What makes it a hermit crab: the soft, curled
# abdomen hidden in an empty WHELK-type shell (a high-spired coil, its aperture forward, the shell's bulk to the crab's
# left: a right-handed shell) which it drags along; only the front comes out -- a small narrow SHIELD (the head and
# thorax: longer than wide), long EYESTALKS and long antennae, the RIGHT CHELIPED BIGGER than the left (it plugs
# the shell's mouth with it), granular; two pairs of long walking legs (the last two pairs are small and stay in the
# shell: dropped). Red-brown to orange legs, the shell whatever it found (a whelk's: buff with darker spiral bands).
# ~3 cm shield, the shell 6-8 cm.
import sys, os, math, json, re
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sea2"))
from sl import S, scale_rig, write, add, sub, mul, norm, cross   # noqa: E402
from sealib import rot_xyz, mat_mul, mat_vec   # noqa: E402
import l4lib   # noqa: E402

src = read(os.path.join(l4lib.REPO, "assets/creatures/sea/crab.json"))
# ---- 1. the crab TURNED a quarter round about y: its front (+z) to +x
RY = rot_xyz([0, 90, 0])
def rp(p): return [round(v, 6) for v in mat_vec(RY, p[:3])] + list(p[3:])
def euler(M):
    """a rotation matrix's three.js XYZ Euler angles, degrees"""
    ry = math.asin(max(-1, min(1, M[0][2])))
    if abs(M[0][2]) < 0.9999999: rx, rz = math.atan2(-M[1][2], M[2][2]), math.atan2(-M[0][1], M[0][0])
    else: rx, rz = math.atan2(M[2][1], M[1][1]), 0.0
    return [round(math.degrees(a), 3) for a in (rx, ry, rz)]
def rrot(rot): return euler(mat_mul(RY, rot_xyz(rot or [0, 0, 0])))
parts = []
for p in src["parts"]:
    p = json.loads(json.dumps(p))
    if p.get("parent") == "body":
        p["pos"] = rp(p["pos"]); p["rot"] = rrot(p.get("rot"))
    parts.append(p)
shapes = []
for s in src["sculpt"]["shape"]:
    s = json.loads(json.dumps(s))
    if "c" in s: s["c"] = rp(s["c"])
    if "pts" in s: s["pts"] = [rp(q) for q in s["pts"]]
    if s["type"] in ("ell", "box"): s["rot"] = rrot(s.get("rot"))
    shapes.append(s)
# ---- 2. what a hermit crab has not: the broad carapace and its lobes, the last two pairs of walking legs
GONE = re.compile(r"^(carapace|dome|front|gastric|branch[LR]|lobe[LR]\d+|notch[LR]\d+|tooth[LR]\d+|rim|pale|sternum|abdomen|frontal[LR]?|orbit[LR])$")
LEG23 = re.compile(r"^leg[23][LR]")
shapes = [s for s in shapes if not GONE.match(s["id"]) and not LEG23.match(s.get("bone") or "")]
parts = [p for p in parts if not LEG23.match(p["id"])]
P = {p["id"]: p for p in parts}
# the leg roots drawn in to the narrow body (their shapes moved with them)
def chain_of(root):
    out = {root}
    for p in parts:
        if p.get("parent") in out: out.add(p["id"])
    for p in parts:
        if p.get("parent") in out: out.add(p["id"])
    return out
for root, zz, dx in (("leg0R", -0.034, -0.012), ("leg1R", -0.03, -0.028), ("cheR", -0.026, 0.012), ("leg0L", 0.034, -0.012), ("leg1L", 0.03, -0.028), ("cheL", 0.026, 0.012)):
    rid = root + "m" if root.startswith("leg") else root[:3] + "M" + root[3:]
    old = P[rid]["pos"]; new = [old[0] + dx, old[1], zz]; dlt = sub(new, old); P[rid]["pos"] = new
    ch = chain_of(rid)
    for s in shapes:
        if s.get("bone") in ch:
            if "c" in s: s["c"] = add(s["c"], dlt)
            if "pts" in s: s["pts"] = [add(q[:3], dlt) + q[3:] for q in s["pts"]]
# the RIGHT cheliped much bigger (it closes the shell's mouth), the left smaller
def scale_about(ids, o, f):
    for s in shapes:
        if s.get("bone") in ids:
            if "c" in s: s["c"] = add(o, mul(sub(s["c"], o), f)); s["r"] = [v * f for v in s["r"]]
            if "pts" in s: s["pts"] = [add(o, mul(sub(q[:3], o), f)) + [q[3] * f] + q[4:] for q in s["pts"]]
    for i in ids:
        if P[i].get("parent") in ids: P[i]["pos"] = mul(P[i]["pos"], f)
B0 = P["body"]["pos"]
scale_about(chain_of("cheMR"), add(B0, P["cheMR"]["pos"]), 0.85)
scale_about(chain_of("cheML"), add(B0, P["cheML"]["pos"]), 0.62)
# the eyes, stalks and antennae: drawn back onto the shield's front, the stalks long
for s in shapes:
    if re.match(r"^(stalk|eye|antenna)[LR]$", s["id"]):
        side = 1 if s["id"].endswith("L") else -1
        mv = lambda q: [q[0] - 0.012, q[1] + 0.004, q[2] * 0.55]
        if "c" in s: s["c"] = mv(s["c"])
        if "pts" in s: s["pts"] = [mv(q) + q[3:] for q in s["pts"]]
        if s["id"].startswith("stalk"):   # (long: twice the crab's, standing up and out)
            a = s["pts"][0]; s["pts"] = [a, [a[0] + 0.004, a[1] + 0.009, a[2] + side * 0.003, 0.0034], [a[0] + 0.007, a[1] + 0.018, a[2] + side * 0.006, 0.0028]]
        if s["id"].startswith("eye"):
            a = [q for q in shapes if q["id"] == "stalk" + s["id"][-1]][0]["pts"][-1]
            s["c"] = [a[0] + 0.001, a[1] + 0.003, a[2] + side * 0.001]; s["r"] = [0.0045, 0.0042, 0.0042]
        if s["id"].startswith("antenna"):   # (long antennae sweeping out and back)
            a = s["pts"][0]; s["pts"] = [a + [], [a[0] + 0.012, a[1] + 0.006, a[2] + side * 0.01, 0.0016], [a[0] + 0.03, a[1] + 0.012, a[2] + side * 0.035, 0.0011],
                                         [a[0] + 0.04, a[1] + 0.008, a[2] + side * 0.07, 0.0006]]
            s["pts"][0] = a[:3] + [0.0018]
# ---- 3. the new front: the narrow SHIELD, the soft thorax behind it running into the shell
X0 = 0.022
shapes += [
    S("ell", id="shield", c=[X0, 0.042, 0], r=[0.03, 0.014, 0.022], k=0.004, color="@body"),
    S("ell", id="rostrum", c=[X0 + 0.028, 0.044, 0], r=[0.008, 0.005, 0.006], k=0.002, color="@body"),
    S("ell", id="thorax", c=[X0 - 0.02, 0.034, 0], r=[0.03, 0.02, 0.026], k=0.008, color="@soft"),
    S("ell", id="groove", c=[X0 - 0.006, 0.055, 0], r=[0.002, 0.004, 0.02], k=0.001, kc=0.002, color="@dark", op="paint"),
]
# ---- 4. the SHELL: a high-spired right-handed coil (a whelk's), its axis tilted back, the aperture forward at the
# crab's back, the bulk to its left
W = norm([-0.42, 1.0, 0.0]); E1 = [0.0, 0.0, -1.0]; E2 = cross(W, E1)            # (E2 points back and down: the coil runs back from the mouth)
A = [-0.045, 0.048, 0.0]                                                         # the aperture's centre
R0, r0, H, K, N = 0.036, 0.046, 0.12, math.log(22), 4.2
S0 = add(A, mul(E1, -R0))
pts = []
for i in range(64):
    t = i / 63; s_ = math.exp(-K * t); ph = 2 * math.pi * N * t
    c = add(add(S0, mul(W, H * (1 - s_))), add(mul(E1, R0 * s_ * math.cos(ph)), mul(E2, R0 * s_ * math.sin(ph))))
    pts.append([round(v, 5) for v in c] + [round(r0 * s_ + 0.0012, 5)])
shapes += [
    S("tube", id="shell", pts=pts, k=0.003, color="@shell"),
    S("ell", id="mouthIn", c=add(A, [0.026, 0.0, 0.0]), r=[0.01, 0.034, 0.03], k=0.004, color="@dark", op="sub"),
    S("ell", id="lip", c=add(A, [0.02, 0.0, 0.0]), r=[0.012, 0.05, 0.048], k=0.002, kc=0.004, color="@lip", op="paint"),
]
# the shell's SPIRAL BANDS: paint dabs along the coil's line, a little above and below its middle
for i in range(6, 60, 2):
    t = i / 63; s_ = math.exp(-K * t); ph = 2 * math.pi * N * t
    c = add(add(S0, mul(W, H * (1 - s_))), add(mul(E1, R0 * s_ * math.cos(ph)), mul(E2, R0 * s_ * math.sin(ph))))
    out = norm(add(mul(E1, math.cos(ph)), mul(E2, math.sin(ph))))
    for j, up in enumerate((0.35, -0.2)):
        q = add(add(c, mul(out, r0 * s_ * 0.95)), mul(W, up * r0 * s_))
        shapes.append(S("ell", id=f"band{i}_{j}", c=[round(v, 5) for v in q], r=[r0 * s_ * 0.45] * 3, k=0.001, kc=0.003, color="@band", op="paint"))
# the shell rides the body (it is carried; the legs walk)
for s in shapes:
    if s["id"] in ("shell", "mouthIn", "lip") or s["id"].startswith("band"): s["bone"] = "body"
L = 0.45
for p in parts:
    if p.get("anim") and p["anim"].get("speed"): p["anim"]["speed"] = round(p["anim"]["speed"] * 1.3, 3)
d = {
    "name": "hermit-crab",
    "_about": ("THE HERMIT CRAB, Pagurus bernhardus (the common hermit crab; 2026-12-21, code/tools/creaturegen/rework/living4/hermit_crab.py): "
               "reshaped from the edible crab (sea/crab: rig, chelipeds, walking legs) TURNED a quarter round to walk forward, its broad "
               "carapace and last two leg pairs dropped, scaled .45: a small narrow SHIELD with a soft thorax behind, long EYESTALKS and "
               "long antennae, the RIGHT CHELIPED bigger than the left, two pairs of long walking legs; the soft abdomen hidden in "
               "a borrowed WHELK SHELL (a tube along a logarithmic coil, 4.2 whorls, its aperture forward behind the shield, the bulk to "
               "the left: right-handed), buff with darker spiral bands, a pale lip. ~3 cm shield, the shell 7 cm. Coats: red-brown, "
               "orange, olive; shells whelk-buff, periwinkle-grey, moon-snail cream. Region: europe (the Atlantic and North Sea "
               "shores), mediterranean."),
    "kind": "parts",
    "facet": False,
    "flags": {"print": "none", "legLen": round(src["flags"]["legLen"] * L, 4)},
    "colors": {"body": "#b0502a", "leg": "#c0602e", "under": "#e2caa0", "tip": "#2a1410", "eye": "#0c0a08", "dark": "#2a1a10", "soft": "#c89070",
               "shell": "#c8b490", "band": "#8a6a48", "lip": "#ece0cc"},
    "coats": [{"name": "red-brown, whelk shell"}, {"name": "red-brown, whelk shell"},
              {"name": "orange, periwinkle shell", "body": "#c8702e", "leg": "#d8823a", "shell": "#6a645c", "band": "#3e3a34", "lip": "#a8a094"},
              {"name": "olive, moon-snail shell", "body": "#7a6a3a", "leg": "#8a7a48", "shell": "#e4d8c4", "band": "#b89a78", "lip": "#f0e8dc"}],
    "parts": scale_rig(parts, L),
}
sh2 = []
for s in shapes:
    if s.get("type") == "box" and "round" in s: s = dict(s); s["round"] = s["round"] * L
    sh2.append(s)
write("hermit-crab", L, d, sh2, None, cell=0.0013, tris=(9000, 2800), extra_sculpt={"shade": {k: (v * L if k in ("k", "at") else v) for k, v in src["sculpt"]["shade"].items()}})
l4lib.finish("creatures/sea/hermit-crab", "creatures/sea/", views="side,q,front,top")
