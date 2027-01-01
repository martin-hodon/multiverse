# BASILOSAURUS cetoides (2026-12-21): EXTINCT -- an early whale (an archaeocete) of the late Eocene seas, ~41-34 million
# years ago (Tethys and the Atlantic coasts: Alabama, Egypt's Wadi Al-Hitan); ~15-18 m long but SLENDER -- serpent-long
# (its name, "king lizard", from first being taken for a reptile): a long low skull (~1.5 m) with a long snout, big
# conical front teeth and triangular serrated cheek teeth; a short neck; small paddle flippers (still elbowed); TINY HIND
# LIMBS (~60 cm, with knees and toes) at the start of the tail, too small to walk -- likely claspers in mating; a long
# tail ending in a small fluke; no dorsal fin. It swam by up-and-down undulation of the long body.
# Built with the big swimmers' helpers (sc/sea3/gen/cetlib.py, sealib): a parts rig -- the body, a head, and a chain of
# six tail bones undulating up and down (axis z) -- and the sculpt: the trunk as tubes along the bones (a round section,
# max ~1.4 m across), the head, flippers, hind limbs and fluke.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sc", "sea3", "gen")); sys.path.insert(0, HERE)
from cetlib import *                     # noqa
import ilib

NAME = "basilosaurus"
HZ = 0.35
XH, XT = 4.6, 6.4                        # (the head joint, the snout's tip)
TB = [-0.6, -2.2, -3.8, -5.2, -6.4, -7.3]   # (the tail bones' joints; the fluke on the last)
XE = -7.9                                # (the tail's tip, the fluke's back)
R = Rig()
R.add("body", None, [0, 0, 0], shape=tube_part([XH - 0.2, 0, 0], [-0.6, 0, 0], 0.6, 0.55), color="@body", anim={"axis": "z", "deg": 0.8, "speed": HZ, "phase": 1.2})
R.add("head", "body", [XH, 0, 0], shape={"shape": "sphere", "size": {"r": 0.3}}, color="@body", anim={"axis": "z", "deg": 1.5, "speed": HZ, "phase": 2.0})
par, x0 = "body", 0.0
for j, x in enumerate(TB):
    nm = f"tail{j + 1}" if j < len(TB) - 1 else "fluke"
    R.add(nm, par, [x - x0, 0, 0], shape={"shape": "sphere", "size": {"r": 0.3 - 0.04 * j}}, color="@body",
          anim={"axis": "z", "deg": 2.5 + 1.8 * j, "speed": HZ, "phase": -0.6 * j})
    par, x0 = nm, x
for side, sg in (("L", 1), ("R", -1)):
    R.add(f"pect{side}", "body", [3.7, -0.38, sg * 0.42], shape={"shape": "sphere", "size": {"r": 0.06}}, color="@body", anim={"axis": "x", "deg": sg * 6, "speed": HZ * 0.5, "phase": 0.4})

# the body's radius along x (a round section, a touch deeper than wide), the back nearly straight
def RAD(x):
    st = [(XH + 0.2, 0.42), (XH - 0.3, 0.5), (3.0, 0.58), (1.0, 0.6), (-1.0, 0.54), (-3.0, 0.42), (-5.0, 0.3), (-6.6, 0.16), (-7.4, 0.1), (XE, 0.04)]
    for (xa, ra), (xb, rb) in zip(st, st[1:]):
        if xb <= x <= xa: t = (xa - x) / (xa - xb); return ra + (rb - ra) * (t * t * (3 - 2 * t))
    return st[0][1] if x > st[0][0] else st[-1][1]
YC = lambda x: -0.06 * max(0.0, min(1.0, (x + 1.0) / 4.0))        # (the belly a little fuller forward)
cuts = [XH + 0.2, 0.0] + TB + [XE]
bones = ["body", "body"] + ["tail%d" % (j + 1) for j in range(len(TB) - 1)] + ["fluke"]
sh = []
for j in range(len(cuts) - 1):
    xa, xb = cuts[j] + (0.15 if j else 0), cuts[j + 1] - (0.15 if j < len(cuts) - 2 else 0)
    n = 7
    pts = [[xa + (xb - xa) * i / (n - 1), 0, 0] for i in range(n)]
    pts = [[p[0], YC(p[0]), 0, round(RAD(p[0]), 4)] for p in pts]
    sh.append(S("tube", id=f"trunk{j}", bone=bones[j], pts=pts, k=0.12, color="@body"))
sh.append(S("ell", id="belly", c=[1.8, -0.22, 0], r=[2.6, 0.42, 0.48], k=0.2, color="@body"))
# a low keel along the tail's last third (no dorsal fin)
sh.append(S("tube", id="keel", bone="tail4", pts=[[-4.6, 0.22, 0, 0.06], [-5.6, 0.18, 0, 0.05], [-6.5, 0.11, 0, 0.035]], k=0.06, color="@body"))

# THE HEAD: long and low, a long tapering snout; big conical teeth in front, triangular cheek teeth behind; the nostrils
# part way back along the snout; small eyes high on the skull's sides, just ahead of the jaw's hinge
H = lambda x, y, z=0.0: [x, y, z]
SA, SB, RA, RB = H(XH + 0.35, 0.04), H(XT - 0.05, -0.02), 0.27, 0.07
JA, JB, JRA, JRB = H(XH + 0.05, -0.16), H(XT - 0.07, -0.1), 0.26, 0.06
sh += [
    S("ell", id="cranium", bone="head", c=H(XH + 0.22, 0.08), r=[0.42, 0.3, 0.36], k=0.1, color="@body"),
    S("cone", id="snout", bone="head", a=SA, b=SB, ra=RA, rb=RB, k=0.06, color="@body"),
    S("cone", id="jaw", bone="head", a=JA, b=JB, ra=JRA, rb=JRB, k=0.06, color="@pale"),
    S("ell", id="hinge", bone="head", c=H(XH + 0.05, -0.12, 0.3), r=[0.14, 0.12, 0.08], k=0.06, color="@body", mirror=True),
    S("ell", id="brow", bone="head", c=H(XH + 0.42, 0.22, 0.2), r=[0.14, 0.06, 0.07], k=0.04, color="@body", mirror=True),
]
MY = lambda x: lerpf(-0.12, -0.065, (x - XH) / (XT - XH))
def jaw_z(x):
    t = max(0.0, min(1.0, (x - SA[0]) / (SB[0] - SA[0]))); r = lerpf(RA, RB, t); cy = lerpf(SA[1], SB[1], t)
    dy = MY(x) - cy
    return max(0.03, math.sqrt(max(0.0, r * r - dy * dy)))
MOUTH = [H(x, MY(x), jaw_z(x) - 0.01) + [0.014] for x in (XT - 0.05, XT - 0.4, XH + 0.9, XH + 0.55, XH + 0.3)]
sh.append(S("tube", id="mouth", bone="head", pts=MOUTH, k=0.01, color="@mouth", op="sub", mirror=True))
sh.append(S("ell", id="nares", bone="head", c=H(XH + 0.95, 0.11, 0.035), r=[0.05, 0.015, 0.014], k=0.01, color="@mouth", op="sub", mirror=True))
teeth = []
NT = 9
for i in range(NT):
    t = i / (NT - 1)
    x = XT - 0.08 - t * (XT - XH - 0.45)
    z = jaw_z(x) + 0.0
    for up in (1, -1):
        xx = x - (0 if up > 0 else 0.07)
        if t < 0.45:      # (the front: big conical fangs, leaning forward and out)
            ln, ra = 0.16 * (1 - 0.5 * t), 0.026
            dv = norm([0.45, -up * 0.85, 0.3])
            a = H(xx, MY(xx) + up * 0.01, z - 0.004); b = add(a, mul(dv, ln))
            teeth.append(S("cone", id=f"fang{'U' if up > 0 else 'L'}{i}", bone="head", a=a, b=b, ra=ra, rb=0.003, k=0.004, kc=0.002, color="@tooth", mirror=True))
        else:            # (the cheek teeth: flat serrated triangles -- a small fin each, in the mouth's plane)
            a = H(xx, MY(xx) + up * 0.008, z)
            w, h = 0.07, 0.06
            pts = [[xx + w / 2, a[1], z], [xx - w / 2, a[1], z], [xx, a[1] - up * h, z + 0.008]]
            teeth.append(S("cone", id=f"cheekT{'U' if up > 0 else 'L'}{i}", bone="head", a=a, b=add(a, [0.0, -up * h * 1.5, 0.02]), ra=0.034, rb=0.004, k=0.004, kc=0.002,
                           color="@tooth", mirror=True))
sh += teeth

# THE FLIPPERS: small paddles (~1 m), elbowed, held down and back
def paddle(nm, root, sdir, length, chord0, bone, thick):
    def chord(t): return chord0 * (0.55 + 0.45 * math.sin(math.pi * min(1.0, t * 1.1))) * (1 - 0.6 * t ** 3) + 0.01
    cdir = sub([1, 0, 0], mul(sdir, dot([1, 0, 0], sdir)))
    ol = lambda inset, tmax: blade_outline(root, sdir, cdir, length, chord, sweep=lambda t: 0.15 * t * t, n=14, inset=inset, tmax=tmax)
    return [sheet(pts, r, "@body", bone=bone, id=f"{nm}{li}", k=0.02, mirror=True) for li, (pts, r) in enumerate([(ol(0, 1.0), 0.025), (ol(0.4, 0.8), 0.05)])]
sh += paddle("pect", [3.75, -0.42, 0.42], norm([-0.55, -0.45, 1.0]), 1.05, 0.38, "pectL", 0.03)
sh.append(S("ell", id="pectRoot", c=[3.8, -0.38, 0.45], r=[0.22, 0.14, 0.12], k=0.08, color="@body", mirror=True))
# THE TINY HIND LIMBS: just behind the belly at the tail's start, a thigh, a shin bent at the knee and a little toed foot
HL = [-1.5, -0.5, 0.22]
knee = add(HL, [0.12, -0.22, 0.06]); ank = add(knee, [-0.24, -0.08, 0.02]); toe = add(ank, [-0.14, 0.04, 0.0])
sh += [
    S("ell", id="hipBump", bone="tail1", c=add(HL, [0, 0.06, -0.04]), r=[0.1, 0.06, 0.06], k=0.05, color="@body", mirror=True),
    S("cone", id="hthigh", bone="tail1", a=HL, b=knee, ra=0.06, rb=0.04, k=0.03, color="@body", mirror=True),
    S("cone", id="hshin", bone="tail1", a=knee, b=ank, ra=0.04, rb=0.028, k=0.02, color="@body", mirror=True),
    S("cone", id="hfoot", bone="tail1", a=ank, b=toe, ra=0.03, rb=0.012, k=0.012, color="@body", mirror=True),
]
for i, dz in enumerate((-0.03, 0.0, 0.03)):
    t0 = add(toe, [0.01, 0, dz]); sh.append(S("cone", id=f"htoe{i}", bone="tail1", a=t0, b=add(t0, [-0.07, 0.0, dz * 0.6]), ra=0.011, rb=0.004, k=0.006, color="@dark", mirror=True))
# THE FLUKE: small (~1.6 m across), swept back, on the last bone
def fluke_ol(sg):
    pts = []
    for i in range(13):
        t = i / 12
        pts.append([-7.15 - 0.45 * t ** 1.3, 0.0, sg * (0.06 + 0.78 * t)])
    for i in range(12, -1, -1):
        t = i / 12
        pts.append([-7.15 - 0.45 * t ** 1.3 - (0.32 * (1 - t) ** 0.8 + 0.04) - 0.08 * math.sin(math.pi * t), 0.0, sg * (0.06 + 0.78 * t)])
    return pts
sh.append(sheet(fluke_ol(1), 0.03, "@body", bone="fluke", id="flukeL", k=0.03))
sh.append(sheet(fluke_ol(-1), 0.03, "@body", bone="fluke", id="flukeR", k=0.03))
# countershading: a pale belly and throat
sh += [S("ell", id="bellyPale", c=[1.0, -0.58, 0], r=[4.6, 0.32, 0.7], k=0.05, kc=0.25, color="@pale", op="paint"),
       S("ell", id="tailPale", c=[-3.6, -0.36, 0], r=[2.4, 0.2, 0.5], k=0.05, kc=0.2, color="@pale", op="paint"),
       S("ell", id="throatPale", bone="head", c=[XH + 0.4, -0.3, 0], r=[0.8, 0.14, 0.32], k=0.05, kc=0.12, color="@pale", op="paint")]

d = {
    "name": NAME,
    "_about": ("BASILOSAURUS cetoides (2026-12-21, code/tools/creaturegen/rework/icemam/basilosaurus.py on sc/sea3/gen/cetlib.py): EXTINCT -- "
               "an early whale (archaeocete) of the late Eocene seas, ~41 to ~34 million years ago (Alabama, Egypt's Wadi Al-Hitan); "
               "~14.3 m here, SLENDER and serpent-long (the 'king lizard': first taken for a reptile). A long low skull (~1.6 m) with "
               "a long snout, big conical front teeth and triangular cheek teeth, the nostrils part way back; a short neck; small "
               "elbowed paddle flippers; TINY HIND LIMBS (thigh, shin, a little three-toed foot) at the tail's start; a long tail "
               "with a low keel and a small swept fluke, no dorsal fin; countershaded grey. Parts rig: body + head + six tail "
               "bones undulating up and down (axis z, the wave growing toward the fluke). Region: none (extinct)."),
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [1.5, 4.0], "speed": [1.4, 2.6], "hz": HZ}},
    "colors": {"body": "#545a5c", "pale": "#c8c6bc", "dark": "#2a2e30", "tooth": "#e4dcc4", "mouth": "#4a2a2a"},
    "parts": R.parts,
    "sculpt": {
        "keep": [],
        "mottle": {"amount": 0},
        "mesh": {"cell": 0.03, "tris": [12000, 3600], "focus": {"head": 3}, "far": 30},
        "shape": sh,
        "eyes": {"at": H(XH + 0.4, 0.12, 0.3), "from": H(XH + 0.4, 0.1, 0), "r": 0.035, "color": "#0a0806", "iris": "#3a2a1a", "pupil": "round",
                 "lid": False, "sink": 0.35, "socket": 1.05, "bone": "head"},
    },
}
write_to(f"sea/{NAME}", d)
ilib.reg(NAME, "sea")
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head", "sea")
