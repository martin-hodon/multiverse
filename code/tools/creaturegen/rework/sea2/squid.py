# EUROPEAN SQUID (Loligo vulgaris), the mantle 30 cm, 50 cm to its arms' tips. What makes it a squid (and not the
# cuttlefish or the octopus): a LONG, slender, TORPEDO MANTLE tapering to a point behind, the two FINS together a
# RHOMBUS at its rear end (over two thirds of the mantle); a short head with BIG EYES; EIGHT short ARMS and two LONGER
# TENTACLES with suckered clubs, all held forward in a bundle; the siphon under the head; pale, translucent-looking,
# freckled red-brown with chromatophores (deeper on the back), able to flush darker.
# Authored at unit length (the arms toward +x, the mantle's point at -x), scaled by L.
import math
from sl import *

L = 0.5
st = [(0.125, 0.048, -0.046, 0.05), (0.07, 0.058, -0.056, 0.058), (-0.05, 0.063, -0.06, 0.062), (-0.18, 0.058, -0.055, 0.057),
      (-0.3, 0.047, -0.045, 0.046), (-0.4, 0.032, -0.03, 0.031), (-0.47, 0.016, -0.015, 0.015), (-0.5, 0.004, -0.004, 0.004)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.07}
sh = loft(st, 12, lambda x: "body" if x > -0.2 else "tailm", "@body", ids="mantle", pat="mottle", frame=FR)
sh += [
    # the mantle's front rim over the neck, its pointed dorsal edge; the HEAD, narrower, its EYES bulging either side
    S("ell", id="rimback", c=[0.13, 0.04, 0], r=[0.02, 0.012, 0.018], k=0.01, color="@body"),
    S("ell", id="neck", c=[0.145, 0.0, 0], r=[0.03, 0.038, 0.045], k=0.012, color="@pale"),
    S("ell", id="head", c=[0.185, 0.0, 0], r=[0.045, 0.042, 0.048], k=0.014, color="@body", pat="mottle", frame=FR),
    S("ell", id="eyebulge", c=[0.185, 0.006, 0.034], r=[0.034, 0.033, 0.024], k=0.01, color="@body", mirror=True),
    S("tube", id="siphon", pts=[[0.11, -0.045, 0, 0.016], [0.16, -0.047, 0, 0.011], [0.185, -0.045, 0, 0.008]], k=0.008, color="@pale"),
    S("ell", id="dorsum", c=[-0.1, 0.06, 0], r=[0.3, 0.02, 0.035], k=0.001, kc=0.02, color="@back", op="paint"),
    S("ell", id="belly", c=[-0.1, -0.058, 0], r=[0.4, 0.02, 0.05], k=0.001, kc=0.02, color="@pale", op="paint"),
]
# the FINS: together a rhombus over the mantle's rear two thirds -- a broad flap each side, widest a little behind the
# middle, narrowing to the point
fin = [[-0.1, 0.0, hw(-0.1) * 0.95], [-0.2, 0.012, hw(-0.2) + 0.05], [-0.32, 0.028, hw(-0.32) + 0.1], [-0.4, 0.02, hw(-0.4) + 0.075], [-0.47, 0.008, 0.04], [-0.505, 0.0, 0.004],
       [-0.45, 0.0, hw(-0.45) * 0.8], [-0.3, 0.0, hw(-0.3) * 0.85], [-0.18, 0.0, hw(-0.18) * 0.9]]
sh += F(fin, "@fin", "fin", bone="tailm", mirror=True, r=0.0035, pat="mottle", frame=FR)
# the EIGHT ARMS: short, tapering, held together in a bundle in front, the lower ones shortest; the TWO TENTACLES
# longer, thin, ending in broad suckered CLUBS
X0 = 0.215
for i in range(8):
    phi = math.radians(22.5 + 45 * i)
    cy, cz = 0.03 * math.sin(phi), 0.036 * math.cos(phi)
    ln = 0.19 if math.sin(phi) > 0 else 0.15
    pts = [[X0 - 0.01, cy * 0.8, cz * 0.8, 0.015], [X0 + ln * 0.35, cy * 1.0, cz * 1.0, 0.012], [X0 + ln * 0.7, cy * 1.05, cz * 1.05, 0.0075], [X0 + ln, cy * 0.95 - 0.004, cz * 0.95, 0.0025]]
    sh.append(S("tube", id=f"arm{i}", bone=f"arm{i}", pts=pts, k=0.002, color="@body", pat="suckers",
                frame={"o": pts[0][:3], "u": [1, 0, 0], "v": [0, -1 if cy > 0 else 1, 0], "r": 0.012}))
for nm, s in (("L", 1), ("R", -1)):
    sh.append(S("tube", id=f"tentacle{nm}", bone=f"tentacle{nm}", pts=[[X0 - 0.005, -0.012, s * 0.012, 0.006], [X0 + 0.12, -0.02, s * 0.014, 0.0045], [X0 + 0.22, -0.018, s * 0.016, 0.004]],
                k=0.003, color="@pale"))
    sh.append(S("ell", id=f"club{nm}", bone=f"tentacle{nm}", c=[X0 + 0.255, -0.016, s * 0.017], r=[0.04, 0.0065, 0.011], k=0.004, color="@body", pat="suckers",
                frame={"o": [X0 + 0.22, -0.016, s * 0.017], "u": [1, 0, 0], "v": [0, -1, 0], "r": 0.008}))
sh += [S("ell", id="crown", c=[X0, 0.0, 0], r=[0.03, 0.03, 0.034], k=0.01, color="@body")]
eyes = {"at": [0.19, 0.008, 0.052], "from": [0.185, 0.006, 0.02], "r": 0.023, "color": "#06080a", "iris": "#4a5058", "pupil": "round", "lid": "@body", "sink": 0.45, "bone": "body"}

R = Rig()
R.add("body", None, [0, 0, 0], shape=tube_part([0.2, 0, 0], [-0.2, 0, 0], 0.06, 0.05))
R.add("tailm", "body", [-0.2, 0, 0], shape=tube_part([0, 0, 0], [-0.3, 0, 0], 0.05, 0.005), anim={"axis": "z", "deg": 2, "speed": 0.8, "phase": 0})
for i in range(8):
    phi = math.radians(22.5 + 45 * i)
    R.add(f"arm{i}", "body", [X0, 0.03 * math.sin(phi), 0.036 * math.cos(phi)], anim={"axis": "y" if i % 2 else "z", "deg": 5, "speed": 0.9, "phase": -0.7 * i})
for nm, s in (("L", 1), ("R", -1)):
    R.add(f"tentacle{nm}", "body", [X0, -0.012, s * 0.012], anim={"axis": "y", "deg": 4, "speed": 0.7, "phase": 1.0 if s > 0 else 2.4})
d = {
    "name": "squid",
    "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/sea2/squid.py; base: the cuttlefish's arms): a European squid (Loligo vulgaris), the "
              "mantle 30 cm, 50 cm to its arms' tips -- a LONG slender TORPEDO MANTLE tapering to a point behind (a lofted body), its two FINS together "
              "a RHOMBUS over the rear two thirds (one membrane a side, on its own waving bone); a short head with BIG EYES in pale bulges, the siphon "
              "under it; EIGHT short ARMS held together in a bundle in front, each with SUCKERS (`suckers`) on its own waving bone, and two LONGER "
              "TENTACLES ending in broad suckered CLUBS; pale and freckled red-brown with chromatophores (`mottle`), deeper along the back. A SWIMMER "
              "(the fish's plumbing: `fly`), the arms waving out of step.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.4, 2.0], "speed": [0.2, 0.8], "hz": 0.8}},
    "colors": {"body": "#d8a890", "back": "#a85a42", "pale": "#ecdcd0", "fin": "#c08470", "dark": "#100806"},
    "coats": [{"name": "European squid"}, {"name": "squid (flushed red-brown)", "body": "#a85838", "back": "#7a3420", "fin": "#b8684a", "pale": "#d8b0a0"},
              {"name": "squid (pale, translucent)", "body": "#e8d8d0", "back": "#c8a090", "fin": "#ece0d8", "pale": "#f2ece6"}],
    "parts": scale_rig(R.parts, L),
}
write("squid", L, d, sh, eyes, cell=0.004, tris=(5600, 1700), shade={"back": "@back", "belly": "@pale", "k": 0.03, "at": 0.0, "mode": "mix", "tol": 0.3})
