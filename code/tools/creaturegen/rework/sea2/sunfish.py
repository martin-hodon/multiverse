# OCEAN SUNFISH (Mola mola), 1.8 m long, 2.5 m from fin tip to fin tip. What makes it a mola: a HUGE FLAT DISC of a body,
# as deep as it is long without its fins, cut off square behind -- NO TAIL: in its place the CLAVUS, a stiff scalloped
# rudder along the whole rear edge; a very TALL, swept-back DORSAL FIN and a matching ANAL FIN set far back, the two
# beating together side to side (it swims with them); a SMALL round MOUTH of fused teeth at the blunt front, a small eye,
# small rounded pectorals, the gill opening a little hole before each; the skin thick, rough and grey, blotched paler,
# silvery below.
# Authored at unit length (snout +0.5, the clavus' edge -0.5), scaled by L.
import math
from sl import *

L = 1.8
st = [(0.5, 0.04, -0.04, 0.03), (0.475, 0.15, -0.14, 0.06), (0.41, 0.25, -0.235, 0.08), (0.3, 0.32, -0.3, 0.092), (0.14, 0.35, -0.33, 0.094),
      (-0.02, 0.345, -0.325, 0.088), (-0.16, 0.315, -0.3, 0.078), (-0.27, 0.26, -0.25, 0.066), (-0.34, 0.19, -0.18, 0.054), (-0.38, 0.11, -0.1, 0.042),
      (-0.395, 0.03, -0.03, 0.034)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.12}
sh = loft(st, 12, lambda x: "body", "@body", ids="disc", pat="mottle", frame=FR, kf=0.5)
sh += [
    # the blunt head, the small round MOUTH of fused teeth, pouting
    S("tube", id="lips", pts=[[0.47, -0.01, 0, 0.038], [0.535, -0.012, 0, 0.03]], k=0.012, color="@body"),
    S("ell", id="teeth", c=[0.556, -0.012, 0], r=[0.01, 0.02, 0.02], k=0.004, color="@tooth"),
    S("ell", id="mouth", c=[0.568, -0.012, 0], r=[0.016, 0.012, 0.012], k=0.002, color="@dark", op="sub"),
    S("ell", id="brow", c=[0.37, 0.09, 0.05], r=[0.05, 0.03, 0.03], k=0.02, color="@body", mirror=True),
    S("ell", id="gill", c=[0.25, -0.005, hw(0.25) + 0.002], r=[0.012, 0.018, 0.008], k=0.003, color="@dark", op="sub", mirror=True),
    # the paler blotches on the flanks (big soft paint patches), the silvery belly
    S("ell", id="belly", c=[0.05, -0.27, 0], r=[0.45, 0.08, 0.12], k=0.001, kc=0.06, color="@pale", op="paint"),
]
for i, (x, y) in enumerate([(0.15, 0.12), (-0.05, -0.05), (0.2, -0.15), (-0.18, 0.12), (0.02, 0.2), (-0.22, -0.13)]):
    sh.append(S("ell", id=f"blotch{i}", c=[x, y, hw(x)], r=[0.05, 0.04, 0.05], k=0.001, kc=0.03, color="@blotch", op="paint", mirror=True))
# the TALL DORSAL and ANAL FINS, far back, swept back to a point; thick and fleshy at the root, each on its own bone
dor = [[-0.1, top(-0.1) - 0.02, 0], [-0.17, top(-0.17) + 0.2, 0], [-0.25, top(-0.25) + 0.42, 0], [-0.33, top(-0.33) + 0.55, 0], [-0.37, top(-0.37) + 0.52, 0],
       [-0.36, top(-0.36) + 0.3, 0], [-0.345, top(-0.345) + 0.08, 0], [-0.34, top(-0.34) - 0.02, 0]]
sh += F(dor, "@fin", "dorsal", bone="dorsal", r=0.007, smooth=2)
ana = [[p[0], -(p[1] - top(p[0])) + bot(p[0]) * 1.0 - 0.0, 0] for p in dor]
sh += F(ana, "@fin", "anal", bone="anal", r=0.007, smooth=2)
sh += [S("ell", id="dorsalroot", c=[-0.23, top(-0.23) + 0.03, 0], r=[0.1, 0.06, 0.035], k=0.03, color="@body"),
       S("ell", id="analroot", c=[-0.23, bot(-0.23) - 0.03, 0], r=[0.1, 0.06, 0.035], k=0.03, color="@body")]
# the CLAVUS: the stiff rudder along the whole rear edge, its margin scalloped into rounded lobes (the fused fin rays)
cl = [[-0.33, top(-0.33) - 0.03, 0]]
n = 9
for i in range(n + 1):
    t = i / n
    y = (top(-0.35) - 0.03) * (1 - 2 * t)
    lobe = 0.14 if i % 2 == 0 else 0.1
    cl.append([-0.39 - lobe * math.sqrt(max(0.0, 1 - (1 - 2 * t) ** 2 * 0.55)), y, 0])
cl.append([-0.33, bot(-0.33) + 0.03, 0])
sh += F(cl, "@clavus", "clavus", bone="clavus", r=0.009, smooth=1)
sh.append(S("ell", id="clavusroot", c=[-0.39, 0, 0], r=[0.035, 0.2, 0.034], k=0.03, color="@body"))
# the small rounded PECTORALS, just behind the gill hole
sh += F([[0.23, 0.05, hw(0.23) * 0.95], [0.23, -0.04, hw(0.23) * 0.95], [0.13, -0.04, hw(0.13) + 0.05], [0.1, 0.02, hw(0.1) + 0.065], [0.14, 0.08, hw(0.14) + 0.045]],
        "@fin", "pectoral", mirror=True, r=0.004, smooth=2)
eyes = {"at": [0.365, 0.075, 0.068], "from": [0.36, 0.07, 0.0], "r": 0.02, "color": "#060606", "iris": "#8a8a80", "pupil": "round", "lid": "@body", "sink": 0.45, "bone": "body"}

R = Rig()
R.add("body", None, [0, 0, 0], shape=tube_part([0.45, 0, 0], [-0.35, 0, 0], 0.28, 0.2))
R.add("dorsal", "body", [-0.22, top(-0.22) - 0.02, 0], shape=tube_part([0, 0, 0], [-0.1, 0.4, 0], 0.04, 0.01), anim={"axis": "x", "deg": 22, "speed": 0.5, "phase": 0})
R.add("anal", "body", [-0.22, bot(-0.22) + 0.02, 0], shape=tube_part([0, 0, 0], [-0.1, -0.4, 0], 0.04, 0.01), anim={"axis": "x", "deg": 22, "speed": 0.5, "phase": math.pi})
R.add("clavus", "body", [-0.37, 0, 0], shape=tube_part([0, 0.15, 0], [0, -0.15, 0], 0.03, 0.03), anim={"axis": "y", "deg": 6, "speed": 0.5, "phase": 1.6})
d = {
    "name": "sunfish",
    "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/sea2/sunfish.py): an ocean sunfish (Mola mola), 1.8 m long, 2.5 m fin tip to fin tip -- a HUGE "
              "FLAT DISC of a body (a loft), as deep as it is long without its fins, cut off square behind: NO TAIL, in its place the CLAVUS, a stiff "
              "rudder along the whole rear edge, its margin scalloped into rounded lobes (one fleshy membrane, its own bone sculling a little); a very "
              "TALL swept-back DORSAL FIN and the matching ANAL FIN far back, thick at the root, each on its own bone, beating together side to side "
              "(the way it swims); a SMALL round pouting MOUTH with the fused teeth showing, a small eye, the gill hole before each small rounded "
              "pectoral; thick rough grey skin (`mottle`), paler blotches, silvery below. A slow SWIMMER (the fish's plumbing: `fly`).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.8, 3.0], "speed": [0.1, 0.4], "hz": 0.5}},
    "colors": {"body": "#7a8088", "back": "#565c66", "pale": "#c8ccd0", "blotch": "#9aa0a8", "fin": "#6a7078", "clavus": "#7e848c", "tooth": "#e8e4d8", "dark": "#0c0c0e"},
    "coats": [{"name": "ocean sunfish (grey)"}, {"name": "ocean sunfish (silvery, blotched)", "body": "#a8aeb4", "back": "#8a9098", "blotch": "#d8dce0", "fin": "#90969e", "clavus": "#a0a6ac"},
              {"name": "ocean sunfish (dark brown-grey)", "body": "#5a564e", "back": "#3e3a34", "blotch": "#7a766c", "fin": "#4e4a42", "clavus": "#5e5a52", "pale": "#a8a69e"}],
    "parts": scale_rig(R.parts, L),
}
write("sunfish", L, d, sh, eyes, cell=0.005, tris=(5200, 1600), shade={"back": "@back", "belly": "@pale", "k": 0.08, "at": -0.05, "mode": "mix", "tol": 0.3})
