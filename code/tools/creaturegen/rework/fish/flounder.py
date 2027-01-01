# FLOUNDER (here the European plaice, Pleuronectes platessa, the flatfish of the fish counter), 40 cm. What makes it a
# flatfish: a FLAT OVAL LYING ON ITS SIDE on the bottom -- the body a thin disc in the ground plane; BOTH EYES ON THE
# TOP SIDE, close together, raised; a small twisted mouth at the front; the DORSAL and ANAL FINS a long FRINGE round
# nearly the whole edge; a short stalk and a rounded fan of a tail; brown above with bright ORANGE SPOTS, a row of bony
# knobs behind the eyes, a pale blind side below. It swims with a slow up-and-down wave.
# (Authored lying flat: x along the fish, z across its width -- the body's "depth" -- and y its thickness; so the eyes,
# mirrored across z, both sit on top, and the two edge fringes mirror each other.)
from flib import *

L = 0.4
XM, XS, XT = -0.02, -0.2, -0.32
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.008, -0.004, 0.03), (0.46, 0.02, -0.01, 0.085), (0.4, 0.028, -0.014, 0.135), (0.3, 0.034, -0.017, 0.185),
      (0.18, 0.037, -0.018, 0.21), (0.05, 0.037, -0.018, 0.215), (-0.08, 0.033, -0.016, 0.195), (-0.18, 0.027, -0.013, 0.15),
      (-0.26, 0.02, -0.01, 0.09), (-0.31, 0.015, -0.008, 0.04), (-0.34, 0.013, -0.007, 0.03)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
mid = lambda x: (top(x) + bot(x)) / 2
sh = loft(st, 11, bone, "@body", ids="trunk")
# the EYES' turrets on top, close together, the bony KNOBS in a row behind them, the small twisted mouth
sh += [
    S("ell", id="turret", c=[0.405, top(0.405) + 0.004, 0.026], r=[0.026, 0.016, 0.02], k=0.008, color="@body", mirror=True),
    S("ell", id="mouth", c=[0.5, mid(0.5) + 0.002, 0.012], r=[0.016, 0.004, 0.02], k=0.002, color="@dark", op="sub"),
    S("tube", id="gill", pts=[[0.36, top(0.36) - 0.002, 0.07, 0.003], [0.33, top(0.33) - 0.002, 0.12, 0.003], [0.335, top(0.335) - 0.006, 0.16, 0.0025]], k=0.002, color="@gill", op="sub", mirror=True),
]
for i, x in enumerate([0.36, 0.33, 0.3, 0.27]):
    sh.append(S("ell", id=f"knob{i}", c=[x, top(x) + 0.001, 0], r=[0.011, 0.007, 0.009], k=0.003, color="@knob"))
# the ORANGE SPOTS scattered over the top side (paint), and a faint arched lateral line
SP = [(0.25, 0.08), (0.2, 0.15), (0.1, 0.05), (0.08, 0.14), (-0.02, 0.09), (-0.05, 0.17), (-0.12, 0.04), (-0.15, 0.12), (-0.22, 0.07), (0.16, 0.0), (-0.03, 0.0)]
for i, (x, z) in enumerate(SP):
    sh.append(S("ell", id=f"spot{i}", c=[x, top(x), z], r=[0.026, 0.02, 0.024], k=0.001, kc=0.008, color="@spot", op="paint", mirror=True if z else None))
# the FRINGE: the dorsal and anal fins round nearly the whole edge (mirrored across the width: one edge each), the
# pectoral a little flap on top, the tail a rounded fan
fr = [[0.42, mid(0.42), hw(0.42) * 0.9]]
for x in (0.36, 0.26, 0.14, 0.02, -0.1, -0.2, -0.27):
    fr.append([x, mid(x), hw(x) + 0.03 + 0.012 * (1 - abs(x + 0.02) / 0.3)])
fr += [[-0.305, mid(-0.305), hw(-0.305) + 0.008], [-0.3, mid(-0.3), hw(-0.3) * 0.9]]
for x in (-0.2, -0.05, 0.1, 0.25, 0.36):
    fr.append([x, mid(x), hw(x) * 0.93])
sh += F(fr, "@fin", "fringe", bone=bone, mirror=True)
sh += F([[0.33, top(0.33) - 0.002, 0.17], [0.3, top(0.3) - 0.002, 0.18], [0.24, top(0.24) + 0.01, 0.2], [0.27, top(0.27) + 0.012, 0.175]], "@fin", "pectoral")
sh += F([[-0.33, mid(-0.33), 0.028], [-0.4, mid(-0.4), 0.075], [-0.47, mid(-0.47), 0.09], [-0.5, mid(-0.5), 0.04], [-0.505, mid(-0.505), 0.0], [-0.5, mid(-0.5), -0.04],
         [-0.47, mid(-0.47), -0.09], [-0.4, mid(-0.4), -0.075], [-0.33, mid(-0.33), -0.028]], "@tail", "caudal", bone="tail")
eyes = {"at": [0.41, top(0.41) + 0.013, 0.028], "from": [0.41, -0.02, 0.026], "r": 0.012, "color": "#0a0806", "iris": "#b89a5a", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}

# the swimmer's spine waving UP AND DOWN (about z) -- a flatfish's beat, not a fish's side-to-side
R = Rig()
x_front, x_back, br = 0.5 * L, -0.5 * L, 0.05 * L
R.add("body", None, [0, 0, 0], shape=tube_part([x_front, 0, 0], [XM * L, 0, 0], br, br * .8))
for (id, par, x0, x1, deg, ph) in [("mid", "body", XM, XS, 3, 0), ("stock", "mid", XS, XT, 8, -0.9), ("tail", "stock", XT, -0.5, 13, -1.8)]:
    px = x0 - (XM if par == "mid" else XS if par == "stock" else 0) if par != "body" else x0
    R.add(id, par, [px * L, 0, 0], shape=tube_part([0, 0, 0], [(x1 - x0) * L, 0, 0], br * .6, br * .4), anim={"axis": "z", "deg": deg, "speed": 1.2, "phase": ph})
d = {
    "name": "flounder",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/flounder.py): a flounder (the European plaice), 40 cm -- a FLAT OVAL LYING ON ITS SIDE, "
              "a thin disc in the ground plane; BOTH EYES ON THE TOP SIDE, close together on raised turrets, a row of bony KNOBS behind them, a small "
              "twisted mouth; the DORSAL and ANAL fins a long FRINGE round nearly the whole edge (one membrane sheet, mirrored to the other edge), a little "
              "pectoral flap on top, a short stalk and a rounded fan of a tail; brown above with bright ORANGE SPOTS, a pale blind side below. A SWIMMER near "
              "the bottom whose spine waves UP AND DOWN (about z), a flatfish's beat (the fish's plumbing).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.05, 0.4], "speed": [0.1, 0.4], "hz": 1.2}},
    "colors": {"body": "#7a6448", "back": "#6a5438", "pale": "#ece6dc", "spot": "#e0641e", "knob": "#9a8460", "fin": "#8a7454", "tail": "#7e6a4a",
               "gill": "#3a2e20", "dark": "#100a06"},
    "coats": [{"name": "plaice"}, {"name": "flounder (dark, plain)", "body": "#5a5040", "back": "#4a4232", "spot": "#6a5a44", "fin": "#4e4636", "tail": "#4a4232"},
              {"name": "plaice (sandy)", "body": "#a08a64", "back": "#8a7452", "spot": "#e87a2a", "fin": "#947e5a"}],
    "parts": R.parts,
}
write("flounder", L, d, sh, eyes, cell=0.0035, tris=(4400, 1400), shade={"back": "@back", "belly": "@pale", "k": 0.006, "at": 0.0, "mode": "mix", "tol": 0.3})
