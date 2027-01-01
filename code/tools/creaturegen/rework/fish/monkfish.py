# MONKFISH (angler, Lophius piscatorius), 1.0 m. What makes it a monkfish: a HUGE, BROAD, FLAT HEAD that is most of the
# fish, the body tapering behind it to a small tail; an ENORMOUS MOUTH across the whole front, the lower jaw jutting,
# both jaws lined with long inward-pointing TEETH; the first dorsal spine a fishing rod (the ILLICIUM) tipped with a
# fleshy LURE (the esca) over the mouth, two more free spines behind it; small eyes on top of the head; a FRINGE of skin
# flaps round the jaw and along the head's edge; big fleshy arm-like pectorals, small pelvics under the throat; one soft
# dorsal and the anal far back; mottled brown above, pale below.
import math
from flib import *

L = 1.0
XM, XS, XT = 0.0, -0.18, -0.34
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.012, -0.03, 0.09), (0.47, 0.04, -0.052, 0.16), (0.4, 0.07, -0.064, 0.215), (0.3, 0.085, -0.066, 0.235),
      (0.18, 0.085, -0.062, 0.2), (0.06, 0.07, -0.052, 0.125), (-0.06, 0.052, -0.042, 0.075), (-0.18, 0.038, -0.032, 0.048),
      (-0.28, 0.03, -0.025, 0.032), (-0.35, 0.025, -0.021, 0.024)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 0, 1], "r": 0.09}
sh = loft(st, 11, bone, "@body", ids="trunk", pat="mottle", frame=FR)
def edge_x(z):
    """the head's front edge: the furthest x whose half width still reaches z"""
    x = 0.5
    while x > 0.2 and hw(x) < z: x -= 0.002
    return x
# the ENORMOUS MOUTH: the jutting lower jaw (a broad pale lip), the slot cut across the whole front between the jaws
sh += [
    S("ell", id="jaw", c=[0.455, -0.045, 0], r=[0.08, 0.026, 0.2], k=0.012, kc=0.006, color="@lip"),
    S("ell", id="mouth", c=[0.53, -0.018, 0], r=[0.1, 0.011, 0.21], k=0.002, color="@dark", op="sub"),
]
# the TEETH: long, slender, raking inward -- the lower row along the jaw's rim, the upper hanging from the snout's edge
for i, a in enumerate([4, 18, 32, 46, 60]):
    t = math.radians(a); x, z = 0.455 + 0.075 * math.cos(t), 0.19 * math.sin(t)
    sh.append(S("horn", id=f"toothL{i}", pts=[[x, -0.036, z, 0.006], [x - 0.004, -0.018, z * 0.97, 0.004], [x - 0.01, 0.0, z * 0.93, 0]], color="@tooth", mirror=True))
for i, z in enumerate([0.03, 0.075, 0.12, 0.16]):
    x = edge_x(z) - 0.006
    sh.append(S("horn", id=f"toothU{i}", pts=[[x, -0.004, z, 0.0038], [x - 0.003, -0.016, z * 0.97, 0.0025], [x - 0.008, -0.026, z * 0.94, 0]], color="@tooth", mirror=True))
# the FRINGE: little skin flaps round the jaw's edge and along the head's rim
for i, x in enumerate([0.4, 0.33, 0.26, 0.19, 0.12, 0.05]):
    z = hw(x); y = (top(x) + bot(x)) / 2 - 0.01
    sh.append(S("horn", id=f"fringe{i}", pts=[[x, y, z * 0.97, 0.008], [x - 0.008, y - 0.006, z + 0.008, 0.006], [x - 0.016, y - 0.01, z + 0.016, 0]], color="@body", mirror=True))
for i, a in enumerate([25, 50, 70]):
    t = math.radians(a); x, z = 0.455 + 0.075 * math.cos(t), 0.2 * math.sin(t)
    sh.append(S("horn", id=f"lipflap{i}", pts=[[x, -0.058, z, 0.007], [x + 0.003, -0.064, z * 1.02, 0.005], [x + 0.002, -0.072, z * 1.04, 0]], color="@body", mirror=True))
# the ILLICIUM: the first dorsal spine as a fishing rod, arching forward over the mouth, tipped with the fleshy LURE;
# two more free spines behind it
sh += [
    S("horn", id="illicium", pts=[[0.44, top(0.44) - 0.004, 0, 0.007], [0.47, 0.11, 0, 0.005], [0.52, 0.15, 0, 0.0035], [0.565, 0.155, 0, 0.0025], [0.59, 0.14, 0, 0]], color="@rod"),
    S("ell", id="esca", c=[0.592, 0.136, 0], r=[0.018, 0.014, 0.012], k=0.006, color="@lure"),
    S("horn", id="spine2", pts=[[0.38, top(0.38) - 0.003, 0, 0.006], [0.375, 0.13, 0, 0.004], [0.37, 0.17, 0, 0]], color="@rod"),
    S("horn", id="spine3", pts=[[0.28, top(0.28) - 0.003, 0, 0.006], [0.27, 0.12, 0, 0.004], [0.26, 0.15, 0, 0]], color="@rod"),
]
# bony knobs over the eyes
sh += [S("ell", id="brow", c=[0.35, top(0.35) - 0.002, 0.065], r=[0.03, 0.02, 0.022], k=0.01, color="@body", pat="mottle", frame=FR, mirror=True)]
# fins: the big fleshy arm-like pectorals out from the head's back corners, small pelvics under the throat, the soft
# dorsal and the anal far back, a broad squarish tail edged dark
sh += F([[0.14, -0.02, hw(0.14) * 0.92], [0.1, -0.04, hw(0.1) * 0.95], [0.0, -0.08, hw(0.0) + 0.12], [0.04, -0.075, hw(0.04) + 0.16], [0.1, -0.05, hw(0.1) + 0.11]],
        "@fin", "pectoral", mirror=True)
sh += F([[0.27, bot(0.27) + 0.004, 0.05], [0.24, bot(0.24) + 0.004, 0.055], [0.2, bot(0.2) - 0.03, 0.08], [0.25, bot(0.25) - 0.03, 0.075]], "@fin", "pelvic", mirror=True)
sh += F([[-0.08, top(-0.08) - 0.004, 0], [-0.1, top(-0.1) + 0.06, 0], [-0.18, top(-0.18) + 0.065, 0], [-0.27, top(-0.27) + 0.04, 0], [-0.3, top(-0.3) - 0.003, 0]], "@fin", "dorsal", bone=bone)
sh += F([[-0.12, bot(-0.12) + 0.004, 0], [-0.14, bot(-0.14) - 0.045, 0], [-0.22, bot(-0.22) - 0.05, 0], [-0.29, bot(-0.29) - 0.03, 0], [-0.31, bot(-0.31) + 0.003, 0]], "@fin", "anal", bone=bone)
sh += F([[-0.34, 0.022, 0], [-0.42, 0.06, 0], [-0.5, 0.07, 0], [-0.5, -0.06, 0], [-0.42, -0.055, 0], [-0.34, -0.02, 0]], "@tail", "caudal", bone="tail")
eyes = {"at": [0.36, top(0.36) - 0.006, 0.06], "from": [0.35, 0.0, 0.03], "r": 0.013, "color": "#0a0806", "iris": "#8a7a4a", "pupil": "round", "lid": "@body", "sink": 0.4, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 0.8, 0.08, degs=(2, 7, 12))
d = {
    "name": "monkfish",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/monkfish.py): a monkfish (angler), 1.0 m -- a HUGE BROAD FLAT HEAD that is most of the "
              "fish, the body tapering behind it to a small square tail; an ENORMOUS MOUTH slotted across the whole front, the pale lower jaw jutting, both "
              "jaws lined with long inward-raking TEETH (`horn`s); the first dorsal spine a fishing rod (the ILLICIUM) arching forward over the mouth with a "
              "fleshy LURE on its tip, two more free spines behind it; small eyes on top of the head under bony brows; a FRINGE of skin flaps round the jaw "
              "and along the head's rim; big fleshy arm-like pectorals, small pelvics under the throat, the soft dorsal and the anal far back; MOTTLED brown "
              "above (the coat pattern `mottle`), pale below. Each fin is one membrane sheet. A slow SWIMMER that lies on the bottom (the fish's plumbing).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.3, 1.5], "speed": [0.05, 0.3], "hz": 0.8}},
    "colors": {"body": "#7a6248", "back": "#4e3c2a", "pale": "#dcd0bc", "lip": "#c8b49a", "fin": "#5a4634", "tail": "#3e3024", "tooth": "#f0ece0",
               "rod": "#6a5240", "lure": "#d8b088", "dark": "#140c08"},
    "coats": [{"name": "monkfish (brown)"}, {"name": "monkfish (grey-green)", "body": "#6a6a52", "back": "#3e3e2e", "fin": "#4a4a3a", "rod": "#5a5a46"},
              {"name": "monkfish (reddish)", "body": "#8a5a42", "back": "#5a3424", "lure": "#e89a7a"}],
    "parts": R.parts,
}
write("monkfish", L, d, sh, eyes, cell=0.0035, tris=(5200, 1600), shade={"back": "@back", "belly": "@pale", "k": 0.025, "at": -0.025, "mode": "mix", "tol": 0.3})
