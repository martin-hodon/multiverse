# COMMON STARFISH (Asterias rubens), 20 cm across. What makes it a starfish: FIVE ARMS from a small central disc, each
# broad at its root and tapering to a blunt, slightly upturned tip, the whole star flat on the sea floor; the upper
# surface KNOBBLY -- a line of pale spines down the middle of each arm and rows of smaller knobs either side, the skin
# between rough with papillae; the MADREPORITE (a pale sieve plate) off-centre on the disc; underneath a pale groove of
# tube feet down each arm; a red eye-spot at each tip. Orange to red, brown or violet.
# Authored at unit diameter (y up, arm 0 toward +x), scaled by L.
import math
from sl import *

L = 0.2
ANG = [0, 72, 144, 216, 288]
def dirn(a): return [math.cos(math.radians(a)), 0, math.sin(math.radians(a))]
def side(a): return [-math.sin(math.radians(a)), 0, math.cos(math.radians(a))]
def arm_at(t):
    """the arm a share t from its root (r 0.06) to its tip (r 0.5): radius, the centre's height, half height, half width"""
    r = 0.06 + 0.44 * t
    hw = 0.1 * (1 - t) ** 0.85 + 0.026 * t
    hh = 0.046 * (1 - t) + 0.018 * t
    lift = 0.02 * max(0.0, (t - 0.7) / 0.3) ** 2                         # (the tip turned up a little)
    return r, hh + 0.004 + lift, hh, hw
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.12}
sh = [
    S("ell", id="disc", c=[0, 0.054, 0], r=[0.14, 0.054, 0.14], k=0.03, color="@body", pat="mottle", frame=FR),
    S("ell", id="under", c=[0, 0.0, 0], r=[0.6, 0.012, 0.6], k=0.001, kc=0.012, color="@under", op="paint"),
    S("ell", id="madreporite", c=[-0.045, 0.098, 0.035], r=[0.016, 0.006, 0.016], k=0.004, color="@madre"),
    S("ell", id="mouth", c=[0, -0.002, 0], r=[0.03, 0.012, 0.03], k=0.004, color="@dark", op="sub"),
]
for i, a in enumerate(ANG):
    bn = f"arm{i}"
    D, Sd = dirn(a), side(a)
    pts = []
    for j in range(9):
        t = j / 8
        r, cy, hh, hw = arm_at(t)
        pts.append(add(mul(D, r), [0, cy, 0]) + [hh, hw])
    sh += chain(pts, "@body", f"arm{i}_", bone=bn, over=1.2, k=0.012, pat="mottle", frame=FR)
    # the tube-feet groove underneath (paint) and the red eye-spot at the tip
    r, cy, hh, hw = arm_at(0.5)
    sh.append(S("ell", id=f"groove{i}", bone=bn, c=add(mul(D, r), [0, 0.0, 0]), r=[0.24, 0.012, 0.018], rot=[0, -a, 0], k=0.001, kc=0.006, color="@feet", op="paint"))
    r, cy, hh, hw = arm_at(1.0)
    sh.append(S("ell", id=f"tip{i}", bone=bn, c=add(mul(D, r - 0.004), [0, cy, 0]), r=[0.024, hh, hw], rot=[0, -a, 0], k=0.008, color="@body"))
    sh.append(S("ell", id=f"eyespot{i}", bone=bn, c=add(mul(D, r + 0.012), [0, cy - hh * 0.4, 0]), r=[0.007, 0.006, 0.007], k=0.002, color="@eyespot"))
    # the KNOBS: the median line of pale spines, a row of smaller knobs either side
    for j in range(10):
        t = 0.04 + 0.09 * j
        r, cy, hh, hw = arm_at(t)
        kr = 0.013 * (1 - 0.55 * t)
        sh.append(S("ell", id=f"spine{i}_{j}", bone=bn, c=add(mul(D, r), [0, cy + hh * 0.92, 0]), r=[kr, kr * 0.9, kr], k=kr * 0.5, color="@spine"))
        if j % 2 == 0 and t < 0.85:
            for sgn, nm in ((1, "a"), (-1, "b")):
                q = add(add(mul(D, r + 0.02), mul(Sd, sgn * hw * 0.62)), [0, cy + hh * 0.62, 0])
                sh.append(S("ell", id=f"knob{i}_{j}{nm}", bone=bn, c=q, r=[kr * 0.9, kr * 0.85, kr * 0.9], k=kr * 0.45, color="@knob"))

R = Rig()
R.add("body", None, [0, 0, 0], shape={"shape": "sphere", "size": {"r": 0.12}})
for i, a in enumerate(ANG):
    R.add(f"arm{i}", "body", [0.08 * math.cos(math.radians(a)), 0.03, 0.08 * math.sin(math.radians(a))], rot=[0, -a, 0],
          shape=tube_part([0, 0, 0], [0.4, 0, 0], 0.06, 0.02), anim={"axis": "z", "deg": 3, "speed": 0.15, "phase": -1.3 * i})
d = {
    "name": "starfish",
    "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/sea2/starfish.py): a common starfish (Asterias rubens), 20 cm across -- FIVE ARMS from a small "
              "central disc, each broad at its root and tapering to a blunt, slightly upturned tip (ellipsoids along each arm, sl.chain), flat on the "
              "floor; the upper surface KNOBBLY: a median line of pale SPINES down every arm and a row of smaller knobs either side, the skin between "
              "rough with papillae (the coat pattern `mottle`); the pale MADREPORITE off-centre on the disc; underneath a pale groove of tube feet down "
              "each arm and the mouth in the middle; a red EYE-SPOT at each tip. Each arm on its own bone, lifting and settling very slowly out of step. "
              "A crawler on the floor (no legs: `print: none`).",
    "kind": "parts",
    "facet": False,
    "flags": {"print": "none"},
    "colors": {"body": "#d0622a", "spine": "#f0d0a0", "knob": "#eca060", "under": "#e8b890", "feet": "#f0d8b8", "madre": "#f0c890", "eyespot": "#c01818", "dark": "#2a1408"},
    "coats": [{"name": "common starfish (orange)"}, {"name": "common starfish (red)", "body": "#b03020", "knob": "#d87a5a", "spine": "#f0c8a8"},
              {"name": "common starfish (violet)", "body": "#6a3a5a", "knob": "#a87898", "spine": "#e0c8d8", "under": "#c8a8b8"},
              {"name": "common starfish (brown)", "body": "#8a5a32", "knob": "#c09060", "spine": "#e8d0a8"}],
    "parts": scale_rig(R.parts, L),
}
write("starfish", L, d, sh, None, cell=0.006, tris=(5600, 1700))
