# THE MANATEE (West Indian manatee, Trichechus manatus), 3.0 m (2026-11-21, rework/bigmam): what makes it a manatee --
# FAT and spindle-round, broader than deep, wrinkled grey-brown skin; a small head with no ears and a short thick neck
# hardly set off; the big SQUARE BRISTLY MUZZLE, its front a broad flat pad tilted down (the split, mobile upper lip
# thick with stiff bristles), the nostrils two valves on top of the snout's tip, tiny eyes; FLIPPERS short paddles hanging
# forward and down, three NAILS at the tip; no dorsal fin; the big ROUND PADDLE tail, a flat disc. Not a seal or a
# whale: built from scratch on the cetaceans' plan (bigD_lib: a parts rig whose tail pitches, trunk tubes, faired `fin`
# sheets -- the paddle one sheet round its rim), its own muzzle of boxes and pads, whisker strands for the bristles.
from bigD_lib import *

HZ = 0.45
XT = [-0.45, -0.8, -1.02, -1.14]
XH = 0.88
PECT = [0.68, -0.24, 0.3]
R, bone_x = cet_rig(XH, PECT, XT, HZ, 0.42, 0.24, head_deg=4.0, pect_deg=10.0, degs=(2.5, 5.0, 8.0, 12.0))

# THE BODY (x, top, bottom, half width): the head small and blunt, the neck a soft narrowing, the trunk fat (broader
# than deep), the belly flatter than the back; tapering to the stock that carries the paddle
ST = [(1.36, 0.0, -0.2, 0.12), (1.27, 0.07, -0.235, 0.17), (1.14, 0.12, -0.255, 0.205), (1.0, 0.145, -0.265, 0.225),
      (0.87, 0.16, -0.28, 0.24), (0.72, 0.22, -0.33, 0.31), (0.5, 0.3, -0.39, 0.4), (0.22, 0.345, -0.42, 0.45),
      (-0.08, 0.34, -0.41, 0.44), (-0.38, 0.29, -0.34, 0.37), (-0.66, 0.2, -0.23, 0.26), (-0.88, 0.13, -0.14, 0.17),
      (-1.02, 0.085, -0.085, 0.12), (-1.12, 0.055, -0.045, 0.09), (-1.18, 0.035, -0.015, 0.06)]
RF = lambda t, b, w: 0.5 * ((t - b) / 2 + w)
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.04}
sh, back, belly, surf_z = trunk(ST, XH, XT, "@skin", k=0.06, step=0.08, ov=0.06, rf=RF)
# (the body broader than deep: flank pads widen the round tubes)
for i, (x, rx, w) in enumerate([(0.45, 0.42, 0.41), (0.0, 0.48, 0.44), (-0.45, 0.4, 0.34)]):
    sh.append(S("ell", id=f"flank{i}", bone=bone_x(x), c=[x, -0.04, 0], r=[rx, 0.3, w], k=0.12, color="@skin"))

# THE HEAD: rounded and small, the skull's top sloping down to the snout; the MUZZLE a big rounded box, its front a flat
# pad tilted down; the upper lip split into two fat bristly pads, a small lower lip under them
sh += [S("ell", id="crown", bone="head", c=[1.08, 0.03, 0], r=[0.22, 0.14, 0.18], k=0.07, color="@skin"),
       S("box", id="muzzle", bone="head", c=[1.28, -0.11, 0], r=[0.14, 0.15, 0.175], round=0.09, rot=[0, 0, -28], k=0.06, color="@skin"),
       S("ell", id="lipPad", bone="head", c=[1.35, -0.17, 0.075], r=[0.09, 0.115, 0.088], rot=[0, 0, -28], k=0.03, color="@lipC", mirror=True),
       S("ell", id="lipSplit", bone="head", c=[1.43, -0.18, 0], r=[0.04, 0.07, 0.008], rot=[0, 0, -28], k=0.012, color="@lipC", op="sub"),
       S("ell", id="lowerLip", bone="head", c=[1.22, -0.27, 0], r=[0.08, 0.035, 0.07], k=0.03, color="@lipC"),
       S("ell", id="chinFold", bone="head", c=[1.1, -0.25, 0], r=[0.1, 0.05, 0.13], k=0.04, color="@skin")]
# the NOSTRILS: two crescent valves on top of the snout's tip
sh.append(S("ell", id="nostril", bone="head", c=[1.37, 0.03, 0.04], r=[0.012, 0.01, 0.02], rot=[0, 30, 0], k=0.006, color="@nostril", op="sub", mirror=True))
sh.append(S("ell", id="nostrilRim", bone="head", c=[1.36, 0.025, 0.04], r=[0.03, 0.02, 0.03], k=0.012, color="@skin", mirror=True))
# the BRISTLES: stiff short vibrissae all over the lip pads, a few longer at the corners
sh.append({"id": "bristles", "type": "whiskers", "bone": "head", "at": [1.4, -0.16, 0.085], "dir": [0.75, -0.45, 0.5], "rows": 6, "per": 6,
           "gap": [0.022, 0.022], "fan": [20, -30], "sweep": [-30, 25], "len": [0.026, 0.034], "rowLen": [1, 1.2], "droop": 0.05, "jitter": 12,
           "r": 0.0022, "sides": 3, "color": "@bristle", "seed": 5, "normal": [0.7, -0.35, 0.62]})
sh.append({"id": "chinBristles", "type": "whiskers", "bone": "head", "at": [1.25, -0.28, 0.04], "dir": [0.4, -0.85, 0.35], "rows": 2, "per": 4,
           "gap": [0.02, 0.02], "fan": [0, -10], "sweep": [-10, 10], "len": [0.015, 0.02], "droop": 0.05, "jitter": 15,
           "r": 0.0015, "sides": 3, "color": "@bristle", "seed": 9, "normal": [0.3, -0.9, 0.3]})

# THE FLIPPERS: short (0.33 m) rounded paddles held out forward and down from low on the chest, three NAILS near the tip
sd = norm([0.42, -0.42, 0.8]); cdir = [1.0, 0.3, -0.2]
FLL = 0.33
chord = lambda t: 0.19 * (1 - 0.1 * t) * (1 if t < 0.55 else math.sqrt(max(0.0, 1 - ((t - 0.55) / 0.45) ** 2)) * 0.75 + 0.25)
root = [PECT[0], PECT[1], surf_z(PECT[0], PECT[1]) - 0.05]
sh.append(flipper_sheet("pect", "pectL", root, sd, cdir, FLL, chord, 0.05, "@skin", le_off=lambda t: 0.01 * math.sin(math.pi * t),
                        sweep=lambda t: 0.0, sink=0.05, fair={"r": 0.05}, n=80, m=32))
s_d = norm(sd); c_d = norm(sub(cdir, mul(s_d, dot(cdir, s_d)))); n_d = cross(c_d, s_d)
if n_d[2] < 0: n_d = mul(n_d, -1)
for i, f in enumerate([0.3, 0.0, -0.3]):
    t = 0.86 - 0.04 * abs(f) / 0.3
    mid = add(add(root, mul(s_d, t * FLL)), mul(c_d, 0.01 * math.sin(math.pi * t) - chord(t) / 2))
    p = add(add(mid, mul(c_d, f * chord(t))), mul(n_d, 0.012))
    sh.append(S("ell", id=f"nail{i}", bone="pectL", c=[round(v, 4) for v in p], r=[0.011, 0.011, 0.011], k=0.006, color="@nail", mirror=True))

# THE PADDLE: the tail a big flat ROUND disc (0.65 m across), one sheet round its rim, faired into the stock
CX, RXp, RZp = -1.42, 0.3, 0.33
edge = []
# the rim, from the left root (z +, ahead) round the back to the right root: angle phi from +x (forward) about y
N = 40
phi0 = math.radians(48)
for i in range(N + 1):
    ph = phi0 + (2 * math.pi - 2 * phi0) * i / N
    x = CX + RXp * math.cos(ph); z = RZp * math.sin(ph)
    edge.append([x, 0.01 - 0.01 * (abs(z) / RZp) ** 2, z, 1.4])
root = [[-1.12, 0.01, 0.075], [-1.12, 0.01, -0.075]]
sh.append(fin_sheet("paddle", "fluke", root, edge[1:-1], [], 0.05, "@skin", slope=0.4, n=96, rows=8, fair={"r": 0.05}, swell=[0.06, 0.14]))

# THE MARKINGS: pale scars across the back (boat propellers), a greenish film of algae on the back in one coat
sh += [paint(f"scar{i}", [-0.2 - 0.13 * i, back(-0.2 - 0.13 * i) - 0.004, 0.05], [0.02, 0.02, 0.16], "@scar", k=0.012, kc=0.012, rot=[0, 18, 0], mirror=False, bone="body")
       for i in range(3)]
sh += [paint("algae", [0.0, 0.3, 0], [0.9, 0.12, 0.3], "@algae", k=0.08, mirror=False, bone="body")]
wet(sh, 0.1)

d = {
    "name": "manatee",
    "_about": "THE MANATEE (2026-11-21, code/tools/creaturegen/rework/bigmam/manatee.py, built from scratch on the cetaceans' plan): a West Indian manatee (sea cow), 3 m -- FAT and spindle-round, broader than deep, the rough grey-brown skin mottled; a small earless head on a short thick neck hardly set off; the big SQUARE BRISTLY MUZZLE, its front a flat pad tilted down, the split upper lip two fat pads thick with short stiff bristles (whisker strands), the nostrils two valves on top of the snout's tip, tiny eyes; short paddle FLIPPERS hanging forward and down, three pale NAILS at the tip; no dorsal fin; the big ROUND PADDLE tail, one flat disc. Pale propeller scars across the back. Coats: grey, brown, algae-green. A slow swimmer (`fly`); its paddle beats up and down. Written whole by its script.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.4, 1.5], "speed": [0.4, 0.9], "hz": HZ}},
    "colors": {"skin": "#6e6a64", "lipC": "#76706a", "dark": "#2a2624", "bristle": "#d8d2c6", "nail": "#b8b0a2", "nostril": "#3a3634", "scar": "#a8a49e", "algae": "#6e6a64"},
    "coats": [{"name": "grey"}, {"name": "grey"}, {"name": "brown", "skin": "#6a5a4c", "lipC": "#72625a", "algae": "#6a5a4c"},
              {"name": "algae-green", "algae": "#5e6648"}],
    "parts": R.parts,
    "sculpt": {
        "keep": [],
        "mottle": {"amount": 0.22},
        "shade": {"back": "#64605a", "belly": "#8a8680", "k": 0.2, "at": -0.15, "mode": "mix", "on": "@skin", "tol": 0.2},
        "mesh": {"cell": 0.012, "tris": [11000, 3200], "focus": {"head": 3}, "far": 12},
        "shape": sh,
        "eyes": {"at": [1.11, 0.03, 0.17], "from": [1.11, 0.03, 0], "r": 0.009, "color": "#060606", "iris": "#2a1c12", "pupil": "round", "lid": False, "sink": 0.4, "socket": 1.05, "bone": "head"},
    },
}
save("sea/manatee", d)
if "--shot" in sys.argv: shot("creatures/sea/manatee", "manatee")
