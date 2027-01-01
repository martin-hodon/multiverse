# NEON TETRA (Paracheirodon innesi), 3.5 cm. What makes it a neon tetra: tiny and slim, a short blunt head with a
# HUGE eye; the electric BLUE-GREEN STRIPE running from the eye back to the adipose fin, the brilliant RED band under
# its rear half to the tail, silvery-white belly in front; clear, nearly invisible fins, the little adipose fin.
from flib import *

L = 0.035
XM, XS, XT = -0.05, -0.2, -0.31
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.004, -0.02, 0.012), (0.47, 0.034, -0.05, 0.034), (0.42, 0.062, -0.076, 0.052), (0.34, 0.09, -0.1, 0.064),
      (0.24, 0.106, -0.11, 0.068), (0.12, 0.108, -0.106, 0.066), (0.0, 0.096, -0.09, 0.058), (-0.12, 0.074, -0.068, 0.044),
      (-0.22, 0.05, -0.046, 0.028), (-0.3, 0.038, -0.036, 0.018), (-0.33, 0.036, -0.034, 0.016)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
sh = loft(st, 10, bone, "@body", ids="trunk")
sh += [
    S("ell", id="cheek", c=[0.38, -0.012, 0], r=[0.08, 0.075, 0.056], k=0.012, color="@body"),
    gape(st, [(0.505, -0.006), (0.49, -0.009), (0.465, -0.014)], 0.008, inset=1.0, k=0.003),
    # the RED band: the lower rear half, from mid-body to the tail
    S("ell", id="red", c=[-0.2, -0.04, 0], r=[0.32, 0.055, 0.2], k=0.001, kc=0.012, color="@red", op="paint"),
    # the NEON STRIPE: from behind the eye along the upper flank to the adipose fin
    S("tube", id="neon", pts=[[0.37, 0.03, hw(0.37) * 0.9, 0.022], [0.25, 0.03, hw(0.25) * 0.98, 0.026], [0.1, 0.022, hw(0.1) * 0.99, 0.026],
                              [-0.08, 0.012, hw(-0.08) * 0.99, 0.022], [-0.24, 0.016, hw(-0.24) * 0.95, 0.016]], k=0.002, kc=0.006, color="@neon", op="paint", mirror=True),
]
# fins: clear and faint (the dorsal mid-back, the adipose, a long anal, small pelvics, the pectorals, a forked tail)
sh += F([[0.04, top(0.04) - 0.005, 0], [0.02, top(0.02) + 0.12, 0], [-0.03, top(-0.03) + 0.11, 0], [-0.08, top(-0.08) + 0.04, 0], [-0.1, top(-0.1) - 0.004, 0]], "@fin", "dorsal", bone=bone)
xa = -0.22
sh += [S("ell", id="adipose", bone="mid", c=[xa, top(xa) + 0.008, 0], r=[0.024, 0.014, 0.006], rot=[0, 0, -12], k=0.004, color="@fin")]
sh += F([[-0.04, bot(-0.04) + 0.005, 0], [-0.06, bot(-0.06) - 0.07, 0], [-0.14, bot(-0.14) - 0.065, 0], [-0.24, bot(-0.24) - 0.02, 0], [-0.25, bot(-0.25) + 0.004, 0]], "@fin", "anal", bone=bone)
sh += F([[0.12, bot(0.12) + 0.006, hw(0.12) * 0.4], [0.1, bot(0.1) + 0.004, hw(0.1) * 0.45], [0.03, bot(0.03) - 0.05, hw(0.03) * 0.7], [0.06, bot(0.06) - 0.055, hw(0.06) * 0.6]], "@fin", "pelvic", mirror=True)
sh += F([[0.32, -0.04, hw(0.32) * 0.95], [0.315, -0.065, hw(0.315) * 0.95], [0.22, -0.09, hw(0.22) * 1.3], [0.21, -0.07, hw(0.21) * 1.35], [0.25, -0.045, hw(0.25) * 1.2]], "@fin", "pectoral", mirror=True)
sh += F([[-0.31, 0.034, 0], [-0.38, 0.09, 0], [-0.47, 0.15, 0], [-0.5, 0.14, 0], [-0.45, 0.05, 0], [-0.42, 0.0, 0], [-0.45, -0.05, 0], [-0.5, -0.14, 0],
         [-0.47, -0.15, 0], [-0.38, -0.09, 0], [-0.31, -0.034, 0]], "@tail", "caudal", bone="tail")
eyes = {"at": [0.42, 0.018, hw(0.42) * 0.85], "from": [0.4, 0.015, 0], "r": 0.04, "color": "#060608", "iris": "#3a7ad8", "pupil": "round", "lid": "@body", "sink": 0.3, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 5.0, 0.1, degs=(3, 10, 16))
d = {
    "name": "tetra",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/tetra.py): a neon tetra, 3.5 cm -- tiny and slim, a short blunt head with a HUGE eye "
              "(its iris glinting blue); the electric BLUE-GREEN STRIPE from the eye back to the adipose fin, the brilliant RED band under its rear half to "
              "the tail, a silvery-white belly in front (painted); clear, faint fins: the dorsal mid-back, the little ADIPOSE fin, a long anal, small pelvics, "
              "a forked tail. Each fin is one membrane sheet. A schooling SWIMMER (the fish's plumbing; an aquarium fish).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.2, 0.8], "speed": [0.1, 0.35], "hz": 5.0}},
    "colors": {"body": "#c4ccd0", "back": "#5a6a6a", "pale": "#f0f0f0", "neon": "#2a9af0", "red": "#d02a3a", "fin": "#c8ccd0", "tail": "#b8bcc0", "dark": "#0a0a0c"},
    "coats": [{"name": "neon tetra"}, {"name": "cardinal tetra", "red": "#d82a30", "neon": "#2a8ae8"},
              {"name": "neon tetra (at night, faded)", "neon": "#5a8aa8", "red": "#a84a50"}],
    "parts": R.parts,
}
write("tetra", L, d, sh, eyes, cell=0.006, shade={"back": "@back", "belly": "@pale", "k": 0.04, "at": 0.02, "mode": "mix", "tol": 0.3})
