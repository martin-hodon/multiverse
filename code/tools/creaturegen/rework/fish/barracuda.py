# GREAT BARRACUDA (Sphyraena barracuda), 1.3 m. What makes it a barracuda: a long round torpedo (its depth a seventh
# of its length), a long pointed head with a jutting UNDERBITE (the lower jaw well past the upper) and a mouth full of
# long uneven FANGS; two small dorsal fins set FAR APART (the first spiny, over the pelvics; the second far back, over
# the anal); a big forked tail; steel-grey above, silver flanks with ~18 dark oblique BARS on the upper side and
# scattered inky black blotches low on the rear flank.
from flib import *

L = 1.3
XM, XS, XT = -0.08, -0.22, -0.325
bone = bone_by_x(XM, XS, XT)
st = [(0.475, -0.001, -0.009, 0.006), (0.45, 0.008, -0.02, 0.013), (0.41, 0.022, -0.033, 0.022), (0.34, 0.043, -0.048, 0.034),
      (0.24, 0.058, -0.058, 0.04), (0.1, 0.065, -0.062, 0.042), (-0.04, 0.063, -0.058, 0.04), (-0.16, 0.053, -0.048, 0.032),
      (-0.25, 0.039, -0.035, 0.022), (-0.31, 0.029, -0.026, 0.014), (-0.335, 0.027, -0.024, 0.012)]
sh = loft(st, 11, bone, "@body", ids="trunk")
sh += [
    S("ell", id="cheek", c=[0.33, -0.014, 0], r=[0.08, 0.042, 0.035], k=0.01, color="@body"),
    S("ell", id="crown", c=[0.4, 0.016, 0], r=[0.08, 0.014, 0.02], k=0.008, color="@back"),     # (the long flat top of the head)
    # the UNDERBITE: the lower jaw a long tapering spear running out past the upper to a knobbed tip
    S("tube", id="jaw", pts=[[0.33, -0.038, 0, 0.024], [0.42, -0.034, 0, 0.015], [0.48, -0.027, 0, 0.009], [0.505, -0.02, 0, 0.0075]], k=0.006, kc=0.003, color="@pale"),
    # the gape a little open: a dark slot between the jaws back to under the eye
    gape(st, [(0.49, -0.015), (0.46, -0.017), (0.42, -0.02), (0.38, -0.023), (0.35, -0.026)], 0.0075, inset=1.0),
    S("tube", id="gill", pts=[[0.3, 0.045, 0.032, 0.0035], [0.272, 0.015, 0.04, 0.004], [0.266, -0.02, 0.041, 0.004], [0.278, -0.045, 0.034, 0.0035], [0.3, -0.056, 0.022, 0.003]], k=0.003, color="@gill", op="sub", mirror=True),
    S("tube", id="line", pts=[[0.27, 0.03, 0.04, 0.0016], [0.1, 0.03, 0.043, 0.0016], [-0.1, 0.025, 0.039, 0.0015], [-0.3, 0.008, 0.015, 0.0014]], k=0.001, kc=0.0015, color="@line", op="paint", mirror=True),
]
# the FANGS: long uneven teeth along both jaws standing in the open gape, the biggest at the front of the lower
# (2026-11-21: a few clean white fangs standing on the dark gape line, the biggest at the front of the lower jaw)
for i, (x, h) in enumerate([(0.45, 0.013), (0.41, 0.01), (0.375, 0.009)]):
    z = surf_z(st, x, -0.012, 0.007)
    sh.append(S("horn", id=f"toothU{i}", pts=[[x, -0.01, z, 0.0034], [x - 0.001, -0.01 - h * 0.5, z, 0.0024], [x - 0.002, -0.01 - h, z, 0]], color="@tooth", mirror=True))
for i, (x, h) in enumerate([(0.485, 0.014), (0.43, 0.009)]):
    z = surf_z(st, x, -0.024, 0.007)
    sh.append(S("horn", id=f"toothL{i}", pts=[[x, -0.027, z, 0.0034], [x + 0.001, -0.027 + h * 0.5, z, 0.0024], [x + 0.002, -0.027 + h, z, 0]], color="@tooth", mirror=True))
# ~18 oblique dark bars on the upper flank (their tops leaning back), and the black blotches low on the rear flank
xs = [0.25 - i * 0.042 for i in range(13)]
sh += bars(xs, 0.042, 0.03, 0.012, lean=-22, kc=0.02, taper=[0.7 + 0.3 * min(1, i / 3) for i in range(13)])
for i, (x, y) in enumerate([(-0.02, -0.03), (-0.08, -0.018), (-0.13, -0.034), (-0.18, -0.02), (-0.23, -0.026), (0.04, -0.038)]):
    z = smooth_profile(st, x)[2]
    sh.append(S("ell", id=f"blot{i}", c=[x, y, z], r=[0.012, 0.009, 0.01], k=0.001, kc=0.003, color="@dark", op="paint", mirror=True))
# fins: two small dorsals far apart, the anal opposite the second, pelvics under the first, small pectorals, a big forked tail
sh += F([[0.07, 0.064, 0], [0.055, 0.13, 0], [0.035, 0.12, 0], [0.0, 0.085, 0], [-0.025, 0.066, 0], [0.02, 0.068, 0]], "@fin", "dorsal", bone=bone, smooth=0)
sh += F([[-0.16, 0.052, 0], [-0.17, 0.11, 0], [-0.19, 0.105, 0], [-0.215, 0.07, 0], [-0.24, 0.05, 0], [-0.2, 0.047, 0]], "@fin", "dorsal2", bone=bone)
sh += F([[-0.165, -0.046, 0], [-0.18, -0.1, 0], [-0.2, -0.098, 0], [-0.225, -0.066, 0], [-0.245, -0.044, 0], [-0.2, -0.042, 0]], "@fin", "anal", bone=bone)
sh += F([[0.08, -0.058, 0.016], [0.05, -0.06, 0.02], [0.0, -0.1, 0.034], [0.025, -0.104, 0.03], [0.06, -0.08, 0.024]], "@fin", "pelvic", mirror=True)
sh += F([[0.265, -0.01, 0.036], [0.255, -0.028, 0.038], [0.18, -0.045, 0.066], [0.17, -0.032, 0.068], [0.2, -0.012, 0.062], [0.25, 0.0, 0.04]], "@fin", "pectoral", mirror=True)
sh += F([[-0.315, 0.024, 0], [-0.39, 0.08, 0], [-0.475, 0.14, 0], [-0.5, 0.135, 0], [-0.46, 0.06, 0], [-0.43, 0.0, 0], [-0.46, -0.06, 0],
         [-0.5, -0.135, 0], [-0.475, -0.14, 0], [-0.39, -0.08, 0], [-0.315, -0.022, 0]], "@tail", "caudal", bone="tail", smooth=0)
eyes = {"at": [0.375, 0.022, 0.03], "from": [0.36, 0.018, 0], "r": 0.014, "color": "#0a0c0e", "iris": "#c8c4a0", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 1.4, 0.06, degs=(2, 8, 15))
d = {
    "name": "barracuda",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/barracuda.py): a great barracuda, 1.3 m -- a long round torpedo (its depth a "
              "seventh of its length), the long pointed head with a jutting UNDERBITE (the lower jaw well past the upper, its tip a knob) and the gape full "
              "of long uneven FANGS (`horn`s, the biggest at the front of the lower jaw); two small dorsal fins set FAR APART (the first spiny, over the "
              "pelvics; the second far back, over the anal), small pectorals, a big forked tail; steel-grey above, bright silver flanks with ~13 dark "
              "OBLIQUE BARS on the upper side and inky black blotches scattered low on the rear flank. Each fin is one membrane sheet. A SWIMMER.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.5, 2.0], "speed": [0.4, 1.6], "hz": 1.4}},
    "colors": {"body": "#b6bec6", "back": "#4c5a68", "pale": "#eef0f0", "bar": "#3c4652", "fin": "#5e6874", "tail": "#3a424e", "gill": "#3a424a",
               "line": "#7a8490", "tooth": "#f2f0e8", "dark": "#0c0e10"},
    "coats": [{"name": "great barracuda"}, {"name": "barracuda (greenish, inshore)", "back": "#44584c", "bar": "#34443a", "body": "#aebab0"},
              {"name": "European barracuda", "body": "#c0c4c4", "back": "#5a646a", "bar": "#5a646c"}],
    "parts": R.parts,
}
write("barracuda", L, d, sh, eyes, cell=0.0032, tris=(5000, 1500), shade={"back": "@back", "belly": "@pale", "k": 0.035, "at": 0.0, "mode": "mix", "tol": 0.3})
