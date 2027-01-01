# LIOPLEURODON ferox, a PLIOSAUR (2026-12-21): EXTINCT -- the Middle Jurassic (Callovian, ~166-155 million years ago) seas of
# Europe; ~6-7 m long (not the 25 m of old TV): a HUGE crocodile-like head (~1.3-1.5 m, a fifth of the body), long
# jaws lined with big conical teeth (the front ones the longest, splayed), a SHORT thick neck, a deep teardrop trunk,
# FOUR big broad hydrofoil paddles (chord ~1/4 of the length, tapering to a point; the hind pair the larger), a short tapering tail. Countershaded (assumed).
# Built here with the big swimmers' helpers (sc/sea3/gen/cetlib.py, sealib) on the plesiosaurus' plan (plesio.py: the
# same trunk, tail, flapping/feathering flipper rig), at the plesiosaur's scale, then scaled 2x (ilib.warp_parts).
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sc", "sea3", "gen")); sys.path.insert(0, HERE)
from cetlib import *                     # noqa
import ilib

NAME = "pliosaur"
K = 2.0
HZ = 0.4
XH = 0.5                                # (the skull's back: the head joint; a short thick neck)
XT = XH + 0.8                          # (the snout's tip)
YH = 0.04
R = Rig()
R.add("body", None, [0, 0, 0], shape=tube_part([0.1, 0, 0], [-0.9, 0, 0], 0.3, 0.22), color="@body", anim={"axis": "z", "deg": 1.2, "speed": HZ, "phase": 1.2})
R.add("neck1", "body", [0.24, 0.02, 0], shape={"shape": "sphere", "size": {"r": 0.16}}, color="@body", anim={"axis": "y", "deg": 1.5, "speed": HZ * 0.5, "phase": 0})
R.add("head", "neck1", [XH - 0.24, YH - 0.02, 0], shape={"shape": "sphere", "size": {"r": 0.12}}, color="@body", anim={"axis": "y", "deg": 2.0, "speed": HZ * 0.5, "phase": -0.8})
R.add("tail1", "body", [-1.0, 0, 0], shape={"shape": "sphere", "size": {"r": 0.1}}, color="@body", anim={"axis": "y", "deg": 4, "speed": HZ * 0.5, "phase": 0.0})
R.add("tail2", "tail1", [-0.3, 0, 0], shape={"shape": "sphere", "size": {"r": 0.05}}, color="@body", anim={"axis": "y", "deg": 7, "speed": HZ * 0.5, "phase": -0.8})
FORE = [0.0, -0.12, 0.41]; HIND = [-0.78, -0.1, 0.3]
FLEN = {"fore": 1.15, "hind": 1.3}
SDIR = {"fore": norm([-0.32, -0.18, 1.0]), "hind": norm([-0.45, -0.18, 1.0])}
FLAP = 18
for nm, P, lag in (("fore", FORE, 0.0), ("hind", HIND, -2.3)):
    tip = add(P, mul(SDIR[nm], 0.47 * FLEN[nm]))
    for side, sg in (("L", 1), ("R", -1)):
        R.add(f"{nm}{side}", "body", [P[0], P[1], sg * P[2]], shape={"shape": "sphere", "size": {"r": 0.05}}, color="@body", anim={"axis": "x", "deg": sg * FLAP, "speed": HZ, "phase": lag})
        R.add(f"{nm}F{side}", f"{nm}{side}", [0, 0, 0], shape={"shape": "sphere", "size": {"r": 0.04}}, color="@body", anim={"axis": "z", "deg": 12, "speed": HZ, "phase": lag + 1.57})
        R.add(f"{nm}T{side}", f"{nm}F{side}", [tip[0] - P[0], tip[1] - P[1], sg * (tip[2] - P[2])], shape={"shape": "sphere", "size": {"r": 0.03}},
              color="@body", anim={"axis": "x", "deg": sg * 6, "speed": HZ, "phase": lag - 0.7})

PAT = "plesio"
sh = [
    S("ell", id="trunk", c=[-0.36, 0.0, 0], r=[0.74, 0.36, 0.46], k=0.1, color="@body", pat=PAT),
    S("ell", id="chest", c=[-0.04, -0.02, 0], r=[0.44, 0.29, 0.42], k=0.1, color="@body", pat=PAT),
    S("ell", id="hips", bone="body", c=[-0.84, 0.0, 0], r=[0.34, 0.22, 0.36], k=0.1, color="@body", pat=PAT),
    S("ell", id="back", c=[-0.36, 0.09, 0], r=[0.62, 0.26, 0.38], k=0.12, color="@body", pat=PAT),
    S("ell", id="belly", c=[-0.4, -0.11, 0], r=[0.64, 0.24, 0.42], k=0.1, color="@body", pat=PAT),
    # (the SHORT thick neck: barely narrower than the skull's back, flowing into the shoulders)
    S("tube", id="neck0", bone="neck1", pts=[[0.08, 0.0, 0, 0.3], [0.22, 0.02, 0, 0.25], [0.36, 0.03, 0, 0.21], [XH + 0.02, YH, 0, 0.19]], k=0.08, color="@body", pat=PAT),
    S("ell", id="neckroot", c=[0.16, -0.0, 0], r=[0.32, 0.25, 0.34], k=0.1, color="@body", pat=PAT),
]
TR = lambda x: lerpf(0.15, 0.012, ((-0.95 - x) / 0.6) ** 0.85)
for j, (xa, xb, b) in enumerate([(-0.88, -1.04, "body"), (-0.97, -1.32, "tail1"), (-1.26, -1.55, "tail2")]):
    pts = [[xa + (xb - xa) * i / 3, 0.0, 0, TR(min(-0.95, xa + (xb - xa) * i / 3))] for i in range(4)]
    sh.append(S("tube", id=f"tail{j}", bone=b, pts=pts, k=0.03, color="@body", pat=PAT))

# THE HEAD: huge, long and low like a crocodile's -- broad behind (the jaw muscles), the snout tapering to a narrow
# spatulate tip; the eyes set high and forward of the skull's back; the jaw's hinge far back; a long mouth line
H = lambda x, y, z=0.0: [x, YH + y, z]
SA, SB, RA, RB = H(XH + 0.16, 0.03), H(XT - 0.03, -0.005), 0.16, 0.055    # (the snout cone)
JA, JB, JRA, JRB = H(XH + 0.03, -0.1), H(XT - 0.04, -0.06), 0.15, 0.048
sh += [
    S("ell", id="cranium", bone="head", c=H(XH + 0.12, 0.05), r=[0.22, 0.15, 0.22], k=0.05, color="@body", pat=PAT),
    S("cone", id="snout", bone="head", a=SA, b=SB, ra=RA, rb=RB, k=0.04, color="@body", pat=PAT),
    S("ell", id="rostrum", bone="head", c=H(XT - 0.06, -0.015), r=[0.07, 0.045, 0.06], k=0.02, color="@body", pat=PAT),
    S("cone", id="jaw", bone="head", a=JA, b=JB, ra=JRA, rb=JRB, k=0.04, color="@body", pat=PAT),
    S("ell", id="chinTip", bone="head", c=H(XT - 0.07, -0.06), r=[0.07, 0.04, 0.055], k=0.02, color="@body", pat=PAT),
    S("ell", id="throatH", bone="head", c=H(XH + 0.1, -0.12), r=[0.24, 0.1, 0.17], k=0.05, color="@body", pat=PAT),
    S("ell", id="hinge", bone="head", c=H(XH + 0.0, -0.08, 0.18), r=[0.08, 0.07, 0.05], k=0.03, color="@body", pat=PAT, mirror=True),
    S("ell", id="temple", bone="head", c=H(XH + 0.06, 0.07, 0.15), r=[0.12, 0.09, 0.07], k=0.04, color="@body", pat=PAT, mirror=True),
    S("ell", id="brow", bone="head", c=H(XH + 0.24, 0.14, 0.1), r=[0.08, 0.035, 0.045], k=0.02, color="@body", pat=PAT, mirror=True),
]
MY = lambda x: lerpf(-0.06, -0.035, (x - XH) / (XT - XH))       # (the mouth's line, its height)
def jaw_z(x):
    t = max(0.0, min(1.0, (x - SA[0]) / (SB[0] - SA[0]))); r = lerpf(RA, RB, t); cy = lerpf(SA[1], SB[1], t) - YH
    dy = MY(x) - cy
    return max(0.02, math.sqrt(max(0.0, r * r - dy * dy)))
MOUTH = [H(x, MY(x), jaw_z(x) - 0.006) + [0.012] for x in (XT - 0.02, XT - 0.15, XH + 0.4, XH + 0.25, XH + 0.12)]
sh.append(S("tube", id="mouth", bone="head", pts=MOUTH, k=0.006, color="@mouth", op="sub", mirror=True))
sh.append(S("sphere", id="nostril", bone="head", c=H(XH + 0.4, 0.07, 0.03), r=0.009, k=0.004, color="@mouth", op="sub", mirror=True))
teeth = []
NT = 10
for i in range(NT):
    t = i / (NT - 1)
    for up, off in ((1, 0.0), (-1, 0.5)):
        tt = min(1.0, t + off / (NT - 1))
        x = XT - 0.03 - tt * (XT - XH - 0.2)
        z = jaw_z(x) + 0.002
        ln = 0.085 * (1.0 - 0.5 * tt) + (0.03 if i < 2 else 0)
        a = H(x, MY(x) + up * 0.006, z - 0.004)
        dvec = norm([0.25 + 0.35 * (1 - tt), -up * 0.9, 0.3])
        b = add(a, mul(dvec, ln))
        teeth.append(S("cone", id=f"tooth{'U' if up > 0 else 'L'}{i}", bone="head", a=a, b=b, ra=0.013 * (1 - 0.4 * tt), rb=0.002, k=0.003, kc=0.001,
                       color="@tooth", mirror=True))
sh += teeth

def flipper(nm, P, chord0):
    length, sdir = FLEN[nm], SDIR[nm]
    def chord(t):
        if t < 0.4: f = 0.5 + 0.5 * math.sin(0.5 * math.pi * t / 0.4)          # (2026-12-21: broad paddles, not sticks)
        else: f = math.cos(0.5 * math.pi * min(1.0, (t - 0.4) / 0.6)) ** 0.9
        return chord0 * f + 0.004
    sweep = lambda t: 0.2 * t * t
    root = [P[0] + 0.02, P[1], P[2] - 0.06]
    cdir = sub([1, 0, 0], mul(sdir, dot([1, 0, 0], sdir)))
    ol = lambda inset, tmax: blade_outline(root, sdir, cdir, length, chord, le_off=lambda t: 0.2 * chord(t) * (1 - t), sweep=sweep, n=16, inset=inset, tmax=tmax)
    span = lambda p: dot(sub(p, root), sdir) / length
    bone = lambda x: f"{nm}FL"
    bone.point = lambda p: f"{nm}TL" if span(p) > 0.47 else f"{nm}FL"
    return [sheet(pts, r, "@body", bone=bone, id=f"{nm}{li}", k=0.01, mirror=True, pat=PAT)
            for li, (pts, r) in enumerate([(ol(0, 1.0), 0.012), (ol(0.38, 0.85), 0.024), (ol(0.62, 0.55), 0.036)])]
sh += flipper("fore", FORE, 0.5)
sh += flipper("hind", HIND, 0.6)

d = {
    "name": NAME,
    "_about": ("LIOPLEURODON ferox, a PLIOSAUR (2026-12-21, code/tools/creaturegen/rework/icemam/pliosaur.py on sc/sea3/gen/cetlib.py + "
               "plesio.py's plan): EXTINCT -- Middle Jurassic (Callovian) seas of Europe, ~166 to ~155 million years ago; ~6.6 m "
               "here (current estimates 6-7 m, not the 25 m of old TV). A marine reptile, not a dinosaur. A HUGE crocodile-like "
               "head (~1.9 m: broad behind, a long tapering snout, a long mouth line, big conical teeth, the front ones longest), "
               "a SHORT thick neck, a deep broad trunk, FOUR big broad hydrofoil paddles (chord ~1/4 of the length, tapering to a point; the hind pair the larger) that fly underwater "
               "(flap + feather, the hind a third of a stroke behind), a short tapering tail; countershaded (coatpat plesio). "
               "Region: none (extinct)."),
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [1.5, 4.0], "speed": [1.4, 2.4], "hz": HZ}},
    "colors": {"body": "#3a4448", "belly": "#a8a698", "tooth": "#e4dcc4", "mouth": "#5a3030"},
    "parts": R.parts,
    "sculpt": {
        "keep": [],
        "mottle": {"amount": 0},
        "mesh": {"cell": 0.012, "tris": [11000, 3200], "focus": {"head": 3}, "far": 10},
        "shape": sh,
        "eyes": {"at": H(XH + 0.27, 0.12, 0.13), "from": H(XH + 0.27, 0.09, 0), "r": 0.024, "color": "#100c06", "iris": "#7a6a26", "pupil": "round",
                 "lid": False, "sink": 0.35, "socket": 1.05, "bone": "head"},
    },
}
# (the whole head 1.2x about its joint: huge against the trunk)
sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import map_shape
HS = 1.2
PH = lambda p: [XH + (p[0] - XH) * HS, YH + (p[1] - YH) * HS, p[2] * HS]
for s_ in sh:
    if s_.get("bone") == "head": map_shape(s_, lambda p: PH(p[:3]), HS)
E = d["sculpt"]["eyes"]; E["at"] = PH(E["at"]); E["from"] = PH(E["from"]); E["r"] *= HS
ilib.warp_parts(d, lambda p: [v * K for v in p], K)
write_to(f"sea/{NAME}", d)
ilib.reg(NAME, "sea")
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head", "sea")
