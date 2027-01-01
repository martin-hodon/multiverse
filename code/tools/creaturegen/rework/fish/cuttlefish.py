# COMMON CUTTLEFISH (Sepia officinalis), the mantle 30 cm, 45 cm with its arms. A CEPHALOPOD, not a fish (base: the
# octopus, code/tools/creaturegen/sc/sea2/gen/octopus.py -- its arms' tubes on their own waving bones): a broad, FLATTENED
# OVAL MANTLE (the cuttlebone inside), a narrow FIN SKIRT running the whole length of each side; a short head with big
# eyes bulging either side; EIGHT SHORT ARMS held together in a cone in front, and two longer TENTACLES with flattened
# CLUBS at their tips, usually kept tucked between the arms; the pupil W-SHAPED (the engine's eyes have round | bar |
# slit only: "bar" stands in); the male's ZEBRA display -- pale and dark bands across the mantle and arms -- over a
# mottled brown.
# The animal is authored with its arms forward (+x) and the mantle's blunt end behind (-x), the way it swims hunting.
import math
from flib import *

L = 0.45
st = [(0.25, 0.03, -0.032, 0.05), (0.2, 0.044, -0.042, 0.07), (0.14, 0.05, -0.046, 0.085), (0.1, 0.05, -0.045, 0.088),
      (0.05, 0.064, -0.052, 0.115), (-0.05, 0.074, -0.058, 0.135), (-0.2, 0.075, -0.058, 0.137), (-0.32, 0.066, -0.05, 0.118),
      (-0.42, 0.048, -0.036, 0.085), (-0.48, 0.026, -0.02, 0.045), (-0.5, 0.01, -0.008, 0.016)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 0, 1], "r": 0.1}
sh = loft(st, 11, lambda x: "body", "@body", ids="mantle", pat="mottle", frame=FR)
# the mantle's front rim over the neck, the eyes' bulges, the siphon under the head
sh += [
    S("ell", id="rim", c=[0.07, 0.03, 0], r=[0.04, 0.035, 0.1], k=0.012, color="@body", pat="mottle", frame=FR),
    S("ell", id="eyebulge", c=[0.16, 0.022, 0.07], r=[0.04, 0.034, 0.03], k=0.012, color="@body", mirror=True),
    S("tube", id="siphon", pts=[[0.06, -0.045, 0, 0.018], [0.12, -0.05, 0, 0.012], [0.15, -0.05, 0, 0.009]], k=0.008, color="@pale"),
]
# the ZEBRA bands across the mantle's back (paint: broad soft strokes, so the surface does not crumple), and a pale
# line along the fin's base
for i, x in enumerate([0.02, -0.06, -0.14, -0.22, -0.3, -0.38]):
    sh.append(S("ell", id=f"zebra{i}", c=[x, top(x), 0], r=[0.016, 0.03, hw(x) * 0.92], rot=[0, 10 if i % 2 else -10, 0], k=0.001, kc=0.012, color="@stripe", op="paint"))
for i, x in enumerate([0.04, -0.1, -0.24, -0.36]):
    sh.append(S("ell", id=f"finline{i}", c=[x, (top(x) + bot(x)) / 2, hw(x)], r=[0.08, 0.012, 0.02], k=0.001, kc=0.01, color="@stripe", op="paint", mirror=True))
# the FIN SKIRT: one narrow sheet along each side of the whole mantle, a little wavy at its edge
skirt = [[0.075, 0.0, hw(0.075) * 0.95]]
for j, x in enumerate([0.04, -0.04, -0.12, -0.2, -0.28, -0.36, -0.43, -0.48]):
    skirt.append([x, 0.004 * (1 if j % 2 else -1), hw(x) + 0.04 - 0.012 * (x < -0.4)])
skirt += [[-0.505, 0.0, 0.02], [-0.48, 0.0, hw(-0.48) * 0.9]]
for x in (-0.4, -0.25, -0.1, 0.03):
    skirt.append([x, 0.0, hw(x) * 0.92])
sh += F(skirt, "@fin", "skirt", mirror=True)

# the EIGHT ARMS: short and tapering, held together in a cone in front; each a tube on its own waving bone. The two
# TENTACLES, longer and thin, run out under them to flat CLUBS.
R = Rig()
R.add("body", None, [0, 0, 0], shape=tube_part([0.25 * L, 0, 0], [-0.5 * L, 0, 0], 0.06 * L, 0.03 * L))
X0 = 0.22
for i in range(8):
    phi = math.radians(22.5 + 45 * i)
    cy, cz = 0.042 * math.sin(phi), 0.058 * math.cos(phi)
    R.add(f"arm{i}", "body", [X0 * L, cy * L, cz * L], anim={"axis": "y" if i % 2 else "z", "deg": 7, "speed": 0.9, "phase": -0.7 * i})
    pts = [[X0 - 0.02, cy * 0.8, cz * 0.8, 0.016], [X0 + 0.06, cy, cz, 0.012], [X0 + 0.13, cy * 0.95 - 0.004, cz * 0.9, 0.008], [X0 + 0.19, cy * 0.8 - 0.01, cz * 0.75, 0.003]]
    if math.sin(phi) < 0: pts[-1][0] -= 0.02                 # (the lower arms a little shorter)
    sh.append(S("tube", id=f"arm{i}", bone=f"arm{i}", pts=pts, k=0.002, color="@body", pat="suckers",
                frame={"o": pts[0][:3], "u": [1, 0, 0], "v": [0, -1 if cy > 0 else 1, 0], "r": 0.012}))
    sh.append(S("ell", id=f"armband{i}", bone=f"arm{i}", c=[X0 + 0.08, cy * 0.8, cz * 0.75], r=[0.014, 0.02, 0.02], k=0.001, kc=0.006, color="@stripe", op="paint"))
for s, nm in ((1, "L"), (-1, "R")):
    R.add(f"tentacle{nm}", "body", [X0 * L, -0.03 * L, s * 0.014 * L], anim={"axis": "y", "deg": 5, "speed": 0.7, "phase": 1.0 if s > 0 else 2.4})
    sh.append(S("tube", id=f"tentacle{nm}", bone=f"tentacle{nm}", pts=[[X0 - 0.01, -0.03, s * 0.014, 0.008], [X0 + 0.09, -0.05, s * 0.016, 0.006], [X0 + 0.17, -0.06, s * 0.022, 0.005]],
                k=0.004, color="@pale"))
    sh.append(S("ell", id=f"club{nm}", bone=f"tentacle{nm}", c=[X0 + 0.2, -0.062, s * 0.024], r=[0.035, 0.008, 0.014], k=0.004, color="@body", pat="suckers",
                frame={"o": [X0 + 0.17, -0.062, s * 0.024], "u": [1, 0, 0], "v": [0, -1, 0], "r": 0.01}))
sh += [S("ell", id="crown", c=[X0, -0.002, 0], r=[0.04, 0.034, 0.048], k=0.01, color="@body")]
eyes = {"at": [0.165, 0.03, 0.094], "from": [0.16, 0.02, 0.03], "r": 0.026, "color": "#0a0806", "iris": "#c8b070", "pupil": "bar", "lid": "@body", "sink": 0.4, "bone": "body"}

d = {
    "name": "cuttlefish",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/cuttlefish.py; base: the octopus): a common cuttlefish, the mantle 30 cm, 45 cm with "
              "its arms -- a CEPHALOPOD, not a fish: a broad FLATTENED OVAL MANTLE (the cuttlebone inside), a narrow FIN SKIRT running its whole length "
              "along each side (one membrane sheet a side); a short head with big eyes bulging either side and the siphon under it; EIGHT SHORT ARMS "
              "held together in a cone in front, each a tapering tube with SUCKERS (the coat pattern `suckers`) on its own waving bone (arm0-7), and two "
              "longer pale TENTACLES running out under them to flattened, suckered CLUBS (tentacleL/R); the pupil should be W-SHAPED -- the engine's "
              "eyes have round | bar | slit only, so it is `bar`; the male's ZEBRA display, pale bands across the mantle's back and the arms, along "
              "the fin's base, over a MOTTLED brown (`mottle`). A SWIMMER (the fish's plumbing: `fly`), the arms waving out of step.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.3, 1.5], "speed": [0.1, 0.4], "hz": 0.9}},
    "colors": {"body": "#6a4a36", "back": "#4a3226", "pale": "#e8dccc", "stripe": "#e8e0d0", "fin": "#c8b8a0", "dark": "#100806"},
    "coats": [{"name": "zebra display (male)"}, {"name": "mottled (resting)", "stripe": "#8a6a52", "body": "#7a5a42"},
              {"name": "dark (alarmed)", "body": "#3a2a22", "back": "#261a14", "stripe": "#5a4a3e"},
              {"name": "pale (camouflaged on sand)", "body": "#c8b49a", "back": "#a8927a", "stripe": "#ece4d8", "fin": "#e0d4c4"}],
    "parts": R.parts,
}
write("cuttlefish", L, d, sh, eyes, cell=0.0035, tris=(5600, 1700), shade={"back": "@back", "belly": "@pale", "k": 0.03, "at": -0.02, "mode": "mix", "tol": 0.3})
