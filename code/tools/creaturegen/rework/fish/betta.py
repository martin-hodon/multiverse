# SIAMESE FIGHTING FISH (Betta splendens, a veiltail male), 6.5 cm with its fins. What makes it a betta: a SMALL slim
# body (some 4.5 cm) under HUGE FLOWING FINS -- the dorsal sweeping back like a flag, the long-based anal running from
# the belly back under the tail in a deep drooping curtain, the great rounded veil of a tail, the long thin pelvic
# streamers; an upturned little mouth, a big eye; deep red with an iridescent blue sheen, the fins streaked with rays.
from flib import *

L = 0.065
XM, XS, XT = 0.18, 0.04, -0.04
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.006, -0.012, 0.012), (0.47, 0.03, -0.034, 0.03), (0.42, 0.05, -0.054, 0.042), (0.34, 0.066, -0.068, 0.05),
      (0.25, 0.072, -0.074, 0.052), (0.15, 0.07, -0.072, 0.048), (0.06, 0.06, -0.062, 0.04), (-0.01, 0.048, -0.048, 0.03),
      (-0.05, 0.04, -0.04, 0.022), (-0.07, 0.038, -0.038, 0.02)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.24}
sh = loft(st, 9, bone, "@body", ids="trunk", pat="rowscales", frame=FR, pat_x=0.38)
sh += [
    S("ell", id="cheek", c=[0.4, -0.01, 0], r=[0.07, 0.05, 0.044], k=0.01, color="@body"),
    gape(st, [(0.505, 0.004), (0.492, 0.002), (0.475, -0.004)], 0.007, inset=1.0, k=0.002),      # (the little upturned mouth)
    S("tube", id="gill", pts=[[0.37, 0.05, hw(0.37) * 0.8, 0.004], [0.345, 0.015, hw(0.345) * 0.98, 0.0045], [0.34, -0.02, hw(0.34) * 0.98, 0.0045],
                              [0.35, -0.05, hw(0.35) * 0.8, 0.004]], k=0.003, color="@gill", op="sub", mirror=True),
]
# the FINS, each one flowing sheet: the dorsal swept back like a flag, the anal a long drooping curtain from the belly
# back under the tail, the great rounded veil of a tail, the long pelvic streamers, small clear pectorals
sh += F([[0.08, top(0.08) - 0.005, 0], [0.06, top(0.06) + 0.08, 0], [0.0, 0.17, 0], [-0.1, 0.23, 0], [-0.2, 0.27, 0], [-0.28, 0.27, 0], [-0.26, 0.2, 0],
         [-0.16, 0.13, 0], [-0.07, 0.06, 0], [-0.04, top(-0.04) - 0.004, 0]], "@fin", "dorsal", bone=bone)
sh += F([[0.3, bot(0.3) + 0.006, 0], [0.26, bot(0.26) - 0.09, 0], [0.14, -0.22, 0], [0.0, -0.3, 0], [-0.14, -0.35, 0], [-0.26, -0.36, 0], [-0.3, -0.3, 0],
         [-0.2, -0.2, 0], [-0.1, -0.11, 0], [-0.05, bot(-0.05) - 0.004, 0], [0.1, bot(0.1) + 0.004, 0]], "@fin", "anal", bone=bone)
sh += F([[-0.05, 0.036, 0], [-0.12, 0.17, 0], [-0.22, 0.27, 0], [-0.34, 0.3, 0], [-0.44, 0.24, 0], [-0.5, 0.1, 0], [-0.5, -0.06, 0], [-0.45, -0.2, 0],
         [-0.34, -0.29, 0], [-0.22, -0.27, 0], [-0.12, -0.17, 0], [-0.05, -0.036, 0]], "@tail", "caudal", bone="tail", smooth=2)
sh += F([[0.33, bot(0.33) + 0.006, hw(0.33) * 0.4], [0.31, bot(0.31) + 0.004, hw(0.31) * 0.45], [0.2, -0.2, hw(0.3) * 0.8], [0.17, -0.24, hw(0.3) * 0.85], [0.19, -0.21, hw(0.3) * 0.75]],
        "@pelv", "pelvic", mirror=True)
sh += F([[0.35, -0.01, hw(0.35) * 0.95], [0.345, -0.035, hw(0.345) * 0.95], [0.27, -0.045, hw(0.27) * 1.5], [0.26, -0.02, hw(0.26) * 1.55], [0.3, 0.0, hw(0.3) * 1.3]],
        "@clear", "pectoral", mirror=True)
eyes = {"at": [0.43, 0.016, hw(0.43) * 0.85], "from": [0.41, 0.013, 0], "r": 0.026, "color": "#060404", "iris": "#a82a2a", "pupil": "round", "lid": "@body", "sink": 0.3, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 1.6, 0.07, degs=(3, 8, 12))
d = {
    "name": "betta",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/betta.py): a Siamese fighting fish, a veiltail male, 6.5 cm with its fins -- a SMALL slim "
              "body under HUGE FLOWING FINS, each one membrane sheet streaked with rays: the dorsal swept back like a flag, the long-based anal a deep drooping "
              "curtain from the belly back under the tail, the great rounded VEIL of a tail (on the tail's bone: it sways), the long thin pelvic STREAMERS, "
              "small clear pectorals; a little upturned mouth, a big eye; deep red over rowed scales with an iridescent blue back. A slow SWIMMER (the "
              "fish's plumbing; an aquarium fish). Coats: red, royal blue, black orchid, white (opaque).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.2, 0.6], "speed": [0.05, 0.2], "hz": 1.6}},
    "colors": {"body": "#a82440", "back": "#4a2a7a", "pale": "#c83a52", "fin": "#7e1c48", "tail": "#a02040", "pelv": "#b82a40", "clear": "#d8c8cc",
               "gill": "#4a1020", "dark": "#0a0406"},
    "coats": [{"name": "red veiltail"}, {"name": "royal blue", "body": "#2a4aa8", "back": "#1a2a6a", "pale": "#3a5ab8", "fin": "#2a3a9a", "tail": "#2a40a8", "pelv": "#c83a40", "gill": "#101a40"},
              {"name": "black orchid", "body": "#2a1a2a", "back": "#1a1020", "pale": "#3a2a3a", "fin": "#3a2050", "tail": "#402458", "pelv": "#5a2a6a", "gill": "#100810"},
              {"name": "opaque white", "body": "#e8e4e0", "back": "#d0ccd4", "pale": "#f0ece8", "fin": "#ece8e4", "tail": "#f0ece8", "pelv": "#e8e0dc", "gill": "#a8a0a0"}],
    "parts": R.parts,
}
write("betta", L, d, sh, eyes, cell=0.005, tris=(4400, 1400), shade={"back": "@back", "belly": "@pale", "k": 0.04, "at": 0.02, "mode": "mix", "tol": 0.3})
