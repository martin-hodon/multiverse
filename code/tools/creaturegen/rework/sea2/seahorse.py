# LONG-SNOUTED SEAHORSE (Hippocampus guttulatus), 13 cm standing (15 cm stretched). What makes it a seahorse: it
# SWIMS UPRIGHT -- the trunk vertical, the belly (the male's brood pouch) bulging in front; a HORSE'S HEAD set at a
# right angle on an arched neck, a long TUBULAR SNOUT with a tiny mouth at its end, a CORONET (a little crown of knobs)
# on top, the eyes high on the head and turning on their own; the body armoured in RINGED BONY PLATES, a knob at each
# ring's corners; the PREHENSILE TAIL tapering and CURLED forward into a spiral; a small DORSAL FIN low on the back that
# flutters (it pushes the animal along), tiny pectorals behind the eye; fleshy FILAMENTS (the "mane") on the neck and
# crown; olive-brown with fine pale dots.
# Authored at unit height (y up, the snout toward +x), scaled by L.
import math
from sl import *

L = 0.13
# the centreline from the back of the head down the trunk and round the tail's spiral: (x, y, z, half depth, half width)
C = [(-0.035, 0.345, 0, 0.06, 0.044), (-0.045, 0.27, 0, 0.068, 0.048), (-0.03, 0.17, 0, 0.09, 0.058), (-0.01, 0.07, 0, 0.105, 0.064),
     (-0.012, -0.03, 0, 0.098, 0.06), (-0.035, -0.115, 0, 0.074, 0.05), (-0.065, -0.195, 0, 0.056, 0.042), (-0.085, -0.275, 0, 0.046, 0.036),
     (-0.083, -0.355, 0, 0.038, 0.03), (-0.06, -0.43, 0, 0.03, 0.024), (-0.015, -0.475, 0, 0.024, 0.019), (0.04, -0.47, 0, 0.019, 0.015),
     (0.074, -0.432, 0, 0.0155, 0.0125), (0.072, -0.39, 0, 0.0125, 0.0105), (0.045, -0.372, 0, 0.0105, 0.009), (0.024, -0.39, 0, 0.0085, 0.0075),
     (0.03, -0.413, 0, 0.007, 0.006)]
TAIL1, TAIL2 = 5, 9                                   # (the tail's bones start at these centreline points)
def bone_of(p):
    i = min(range(len(C)), key=lambda j: math.dist(p[:2], C[j][:2]))
    return "body" if i < TAIL1 else "tail1" if i < TAIL2 else "tail2"


def spline(P, n):
    """Catmull-Rom through P (tuples), n points a span"""
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for s in range(n):
            t = s / n
            out.append(tuple(.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in range(5)))
    out.append(P[-1])
    return out


CS = spline(C, 3)
FR = {"o": [0, 0, 0], "u": [0, -1, 0], "v": [-1, 0, 0], "r": 0.05}
sh = chain([list(p) for p in CS[:-12]], "@body", "trunk", bone=bone_of, over=1.15, pat="mottle", frame=FR)
sh += chain([list(p) for p in CS[-13:]], "@body", "tip", bone="tail2", over=1.15, k=0.004)
sh += [
    # the BROOD POUCH: the belly's bulge in front, smooth and paler
    S("ell", id="pouch", c=[0.06, -0.01, 0], r=[0.072, 0.105, 0.05], rot=[0, 0, -8], k=0.03, color="@pale"),
    S("ell", id="chest", c=[0.02, 0.17, 0], r=[0.06, 0.07, 0.05], k=0.03, color="@body", pat="mottle", frame=FR),
    # the HEAD: a deep skull behind the eye, the cheek, set at a right angle on the neck and tipped a little down
    S("ell", id="skull", c=[0.0, 0.385, 0], r=[0.075, 0.068, 0.046], rot=[0, 0, -12], k=0.02, color="@body", pat="mottle", frame=FR),
    S("ell", id="cheek", c=[0.03, 0.345, 0], r=[0.06, 0.04, 0.042], rot=[0, 0, -14], k=0.018, color="@body"),
    S("ell", id="occiput", c=[-0.045, 0.41, 0], r=[0.04, 0.05, 0.035], k=0.02, color="@body"),
    # the long TUBULAR SNOUT, a little flared at its end round the small mouth
    S("tube", id="snout", pts=[[0.06, 0.365, 0, 0.03], [0.13, 0.342, 0, 0.022], [0.2, 0.322, 0, 0.0205], [0.255, 0.307, 0, 0.022]], k=0.012, color="@body"),
    S("ell", id="lip", c=[0.262, 0.305, 0], r=[0.012, 0.024, 0.022], rot=[0, 0, -16], k=0.006, color="@body"),
    S("ell", id="mouth", c=[0.275, 0.302, 0], r=[0.009, 0.012, 0.011], rot=[0, 0, -16], k=0.002, color="@dark", op="sub"),
    # the gill cover's rim, a low ridge from below the eye down the cheek
    S("tube", id="opercle", pts=[[-0.005, 0.37, 0.043, 0.005], [-0.012, 0.34, 0.044, 0.005], [0.0, 0.315, 0.038, 0.004]], k=0.004, color="@body", mirror=True),
    # the CORONET: a short crown on top of the head, its rim a ring of knobs
    S("tube", id="coronet", pts=[[-0.035, 0.43, 0, 0.028], [-0.04, 0.47, 0, 0.021], [-0.042, 0.492, 0, 0.016]], k=0.01, color="@body"),
    S("ell", id="crowntop", c=[-0.042, 0.494, 0], r=[0.019, 0.014, 0.019], k=0.008, color="@body"),
    S("ell", id="eyeridge", c=[0.028, 0.418, 0.03], r=[0.022, 0.01, 0.012], k=0.006, color="@body", mirror=True),
]
for i, a in enumerate((0, 72, 144)):
    t = math.radians(a)
    p = [-0.042 + 0.016 * math.cos(t), 0.502, 0.016 * math.sin(t)]
    sh.append(S("horn", id=f"crown{i}", pts=[[p[0], p[1] - 0.008, p[2], 0.007], [p[0] + 0.003 * math.cos(t), p[1] + 0.008, p[2] + 0.003 * math.sin(t), 0.0045], [p[0] + 0.006 * math.cos(t), p[1] + 0.018, p[2] + 0.006 * math.sin(t), 0]],
                color="@body", mirror=True if a else None))
# the RINGS: a bony ring every so often down the trunk and tail -- a groove painted between rings, and a KNOB at each
# ring's corners (the back's and the belly's ridges, either side)
def at(s):
    """the centreline point a share s along CS, its tangent, half depth and half width"""
    f = s * (len(CS) - 1); i = min(int(f), len(CS) - 2); t = f - i
    p = [CS[i][k] + (CS[i + 1][k] - CS[i][k]) * t for k in range(5)]
    tg = norm(sub(CS[i + 1][:3], CS[i][:3]))
    return p, tg
nring = 0
s = 0.1
while s < 0.93:
    p, tg = at(s)
    nrm = [tg[1], -tg[0], 0]                      # (in the plane, toward the back: the dorsal side)
    ry, rz = p[3], p[4]
    trunk = s < 0.34
    for j, (a, f) in enumerate(((52, 0.9), (128, 0.9)) if trunk else ((50, 0.88), (130, 0.85))):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = add(add(p[:3], mul(nrm, ry * ca * f)), [0, 0, rz * sa * f])
        kr = max(0.006, 0.22 * min(ry, rz))
        sh.append(S("ell", id=f"knob{nring}_{j}", bone=bone_of(q), c=q, r=[kr, kr, kr], k=kr * 0.6, color="@knob", mirror=True))
    if trunk or nring % 2 == 0:
        sh.append(S("ell", id=f"ring{nring}", bone=bone_of(p), c=p[:3], r=[max(ry, rz) * 1.3, 0.0045, max(ry, rz) * 1.3], rot=[0, 0, math.degrees(math.atan2(tg[1], tg[0])) - 90],
                    k=0.001, kc=0.004, color="@ring", op="paint"))
    nring += 1
    s += 0.032 if trunk else 0.024 * max(0.55, p[3] / 0.05)
# the fleshy FILAMENTS of the mane: down the neck's ridge and on the crown, thin, branching a little
for i, (x, y, ln) in enumerate([(-0.07, 0.39, 0.04), (-0.08, 0.33, 0.05), (-0.088, 0.27, 0.045), (-0.09, 0.2, 0.035), (-0.055, 0.47, 0.035)]):
    sh.append(S("horn", id=f"mane{i}", pts=[[x + 0.008, y, 0.004, 0.0045], [x - ln * 0.5, y + ln * 0.25, 0.012, 0.003], [x - ln, y + ln * 0.15, 0.018, 0]], color="@mane", mirror=True))
# the DORSAL FIN, low on the back where trunk and tail meet; the tiny PECTORALS behind the eye
pb, tb = at(0.22)[0], at(0.36)[0]
sh += F([[pb[0] - pb[3] * 0.8, pb[1], 0], [pb[0] - pb[3] - 0.05, pb[1] - 0.012, 0], [tb[0] - tb[3] - 0.045, tb[1] - 0.02, 0], [tb[0] - tb[3] * 0.85, tb[1], 0]], "@fin", "dorsal", bone="dorsal", smooth=2)
sh += F([[-0.03, 0.34, 0.04], [-0.034, 0.315, 0.04], [-0.045, 0.312, 0.066], [-0.043, 0.336, 0.068]], "@fin", "pectoral", mirror=True, smooth=2)
eyes = {"at": [0.032, 0.395, 0.04], "from": [0.0, 0.39, 0.0], "r": 0.015, "color": "#4a3418", "iris": "#c8a050", "pupil": "round", "lid": "@body", "sink": 0.5, "bone": "body"}

R = Rig()
R.add("body", None, [0, 0, 0], shape=tube_part([0, 0.4, 0], [0, -0.1, 0], 0.08, 0.06))
p5, p9 = C[TAIL1], C[TAIL2]
R.add("tail1", "body", [p5[0], p5[1], 0], shape=tube_part([0, 0, 0], [p9[0] - p5[0], p9[1] - p5[1], 0], 0.05, 0.03), anim={"axis": "z", "deg": 4, "speed": 0.5, "phase": 0})
R.add("tail2", "tail1", [p9[0] - p5[0], p9[1] - p5[1], 0], shape=tube_part([0, 0, 0], [0.08, 0.02, 0], 0.03, 0.01), anim={"axis": "z", "deg": 7, "speed": 0.5, "phase": -0.8})
R.add("dorsal", "body", [pb[0] - pb[3], pb[1], 0], shape=tube_part([0, 0, 0], [0, -0.1, 0], 0.01, 0.01), anim={"axis": "y", "deg": 18, "speed": 4.0, "phase": 0})
d = {
    "name": "seahorse",
    "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/sea2/seahorse.py): a long-snouted seahorse (Hippocampus guttulatus), 13 cm standing -- it "
              "SWIMS UPRIGHT, the trunk vertical and the male's BROOD POUCH bulging in front; a HORSE'S HEAD at a right angle on an arched neck, a long "
              "TUBULAR SNOUT with a tiny mouth at its flared end, the CORONET (a short crown with a ring of knobs) on top, the gill cover's rim on the cheek; "
              "the body armoured in RINGED BONY PLATES (a groove painted between rings, a knob at each ring's corners on the back's and belly's ridges); "
              "the PREHENSILE TAIL tapering and CURLED forward into a spiral (bones tail1, tail2 tightening and easing); the small DORSAL FIN low on the "
              "back fluttering fast (its own bone), tiny pectorals behind the eye; fleshy FILAMENTS of the mane on the neck and crown; olive-brown, "
              "mottled. The trunk is ellipsoids laid along one centreline (sl.chain). A SWIMMER (the fish's plumbing: `fly`), slow.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.2, 1.2], "speed": [0.02, 0.08], "hz": 0.5}},
    "colors": {"body": "#7a6038", "back": "#56421f", "pale": "#a88a58", "knob": "#8a7046", "ring": "#4e3c1e", "mane": "#8a7a50", "fin": "#a89068", "dark": "#100a04"},
    "coats": [{"name": "long-snouted seahorse (brown)"}, {"name": "seahorse (yellow)", "body": "#d0a83a", "back": "#a8822a", "pale": "#e0c060", "knob": "#d8b448", "ring": "#9a7424", "mane": "#d0b050", "fin": "#e8d8a0"},
              {"name": "seahorse (olive green)", "body": "#5e6a34", "back": "#404a22", "pale": "#8a9050", "knob": "#6e7a40", "ring": "#343c1a", "mane": "#6e7a44"},
              {"name": "seahorse (red-orange)", "body": "#a8502a", "back": "#7a361a", "pale": "#c87848", "knob": "#b8603a", "ring": "#6a2e16", "mane": "#b86a40", "fin": "#e0b898"}],
    "parts": scale_rig(R.parts, L),
}
write("seahorse", L, d, sh, eyes, cell=0.006, tris=(5200, 1600))
