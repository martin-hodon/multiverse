# PUFFERFISH (a porcupine-puffer, puffed up), 25 cm. What makes it a puffer: a ROUND body blown up like a ball, the
# skin bristling with SPINES standing out all over it; a small BEAK of four fused teeth (two plates above, two below)
# at the front; big eyes high on the head; no belly fins -- only small pectorals, a dorsal and anal set far back, and a
# little rounded tail fanning behind the ball; yellow-brown above with dark spots, a white belly.
import math
from flib import *

L = 0.25
XM, XS, XT = -0.1, -0.24, -0.33
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.025, -0.035, 0.035), (0.46, 0.085, -0.1, 0.09), (0.38, 0.145, -0.16, 0.14), (0.26, 0.185, -0.2, 0.175),
      (0.12, 0.195, -0.21, 0.185), (-0.02, 0.175, -0.19, 0.165), (-0.14, 0.125, -0.13, 0.11), (-0.23, 0.065, -0.06, 0.05),
      (-0.29, 0.042, -0.036, 0.026), (-0.33, 0.036, -0.03, 0.02)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, -0.9, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.075}       # (the trout pattern's black spots only: its origin far below)
sh = loft(st, 10, bone, "@body", ids="trunk", pat="trout", frame=FR)
# the BEAK: the four fused teeth, an upper and a lower plate each side of a slot
sh += [
    S("ell", id="lipU", c=[0.49, 0.006, 0], r=[0.03, 0.022, 0.032], k=0.008, color="@body"),
    S("ell", id="beakU", c=[0.53, -0.002, 0], r=[0.02, 0.014, 0.03], k=0.004, color="@beak"),
    S("ell", id="beakL", c=[0.527, -0.034, 0], r=[0.02, 0.014, 0.028], k=0.004, color="@beak"),
    S("ell", id="mouth", c=[0.555, -0.018, 0], r=[0.035, 0.005, 0.03], k=0.002, color="@dark", op="sub"),
    S("ell", id="gillpore", c=[0.3, 0.0, hw(0.3) + 0.002], r=[0.008, 0.016, 0.006], k=0.002, color="@dark", op="sub", mirror=True),
]
# the SPINES standing out all over the ball: rings round the body, each spine leaning back a little
n = 0
for x in (0.38, 0.28, 0.17, 0.06, -0.05, -0.14):
    cy = (top(x) + bot(x)) / 2; ry = (top(x) - bot(x)) / 2; rz = hw(x)
    for a in (-60, -25, 10, 45, 78):
        if x == 0.38 and a == 10: continue                     # (none on the eye)
        t = math.radians(a + (12 if (n % 2) else 0) * (1 if x > 0.2 else -1))
        p = [x, cy + ry * math.sin(t), rz * math.cos(t)]
        nn = [0.0, math.sin(t) / ry, math.cos(t) / rz]; m = math.hypot(nn[1], nn[2]); nn = [-0.25, nn[1] / m, nn[2] / m]
        ln = 0.05 if abs(x - 0.12) < 0.15 else 0.038
        q = [p[0] + nn[0] * ln, p[1] + nn[1] * ln, p[2] + nn[2] * ln]
        sh.append(S("horn", id=f"spine{n}", pts=[[p[0] + 0.004, p[1] - nn[1] * 0.004, p[2] - nn[2] * 0.004, 0.008], [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2, 0.0035], q + [0]],
                    color="@spine", mirror=True))
        n += 1
for i, x in enumerate((0.33, 0.12, -0.08)):                     # (a few down the back's ridge)
    sh.append(S("horn", id=f"spineD{i}", pts=[[x, top(x) - 0.004, 0, 0.008], [x - 0.012, top(x) + 0.022, 0, 0.0035], [x - 0.022, top(x) + 0.045, 0, 0]], color="@spine"))
# fins: small pectorals, the dorsal and anal set far back over the tail's stalk, a little rounded tail
sh += F([[0.29, 0.03, hw(0.29) * 0.98], [0.29, -0.04, hw(0.29) * 0.98], [0.21, -0.055, hw(0.21) + 0.045], [0.2, 0.0, hw(0.2) + 0.055], [0.22, 0.045, hw(0.22) + 0.035]], "@fin", "pectoral", mirror=True)
sh += F([[-0.17, top(-0.17) - 0.006, 0], [-0.2, top(-0.2) + 0.07, 0], [-0.25, top(-0.25) + 0.065, 0], [-0.27, top(-0.27) - 0.003, 0]], "@fin", "dorsal", bone=bone)
sh += F([[-0.17, bot(-0.17) + 0.006, 0], [-0.2, bot(-0.2) - 0.065, 0], [-0.25, bot(-0.25) - 0.06, 0], [-0.27, bot(-0.27) + 0.003, 0]], "@fin", "anal", bone=bone)
sh += F([[-0.32, 0.03, 0], [-0.4, 0.075, 0], [-0.47, 0.085, 0], [-0.5, 0.03, 0], [-0.5, -0.03, 0], [-0.47, -0.085, 0], [-0.4, -0.075, 0], [-0.32, -0.03, 0]], "@tail", "caudal", bone="tail")
eyes = {"at": [0.38, 0.075, hw(0.38) * 0.82], "from": [0.37, 0.06, 0], "r": 0.04, "color": "#060604", "iris": "#4a8a5a", "pupil": "round", "lid": "@body", "sink": 0.3, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 2.0, 0.18, degs=(1, 6, 16))
d = {
    "name": "pufferfish",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/pufferfish.py): a pufferfish (a porcupine-puffer, blown up), 25 cm -- a ROUND body puffed "
              "like a ball, bristling with SPINES standing out all over it (rings of `horn`s leaning back, a few down the back's ridge); a small BEAK of fused "
              "teeth, pale plates above and below a slot, at the front; big green eyes high on the head; no belly fins -- small pectorals, the dorsal and "
              "anal set far back over the tail's stalk, a little rounded tail; yellow-brown above with DARK SPOTS (the coat pattern `trout`, its red spots "
              "kept off), a white belly. Each fin is one membrane sheet. A slow SWIMMER (the fish's plumbing).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.4, 1.5], "speed": [0.05, 0.25], "hz": 2.0}},
    "colors": {"body": "#b89a52", "back": "#7a6434", "pale": "#f2eee2", "spine": "#e6dcb8", "beak": "#f0ead8", "fin": "#c0a868", "tail": "#a88e50", "dark": "#100c06"},
    "coats": [{"name": "porcupine-puffer"}, {"name": "puffer (grey, dark-spotted)", "body": "#8a8c84", "back": "#4e504a", "fin": "#8a8c84", "tail": "#7a7c74"},
              {"name": "puffer (golden)", "body": "#d8b04a", "back": "#a8802a", "fin": "#d8b858", "tail": "#c8a040"}],
    "parts": R.parts,
}
write("pufferfish", L, d, sh, eyes, cell=0.0045, tris=(4400, 1400), shade={"back": "@back", "belly": "@pale", "k": 0.08, "at": -0.06, "mode": "mix", "tol": 0.3})
