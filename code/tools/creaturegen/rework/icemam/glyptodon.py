# GLYPTODON (Glyptodon clavipes and kin; 2026-12-20, rework/icemam/glyptodon.py, ilib.py's quadruped template): EXTINCT -- a
# giant armoured relative of the armadillos, the Pleistocene grasslands of South America (and north into Central America),
# ~2.5 million to ~10,000 years ago. The size of a small car: ~3.3 m long with its tail, ~1.5 m high at the top of the shell,
# ~2 t. What makes it a glyptodon: ONE great rigid DOME of a carapace (not banded like an armadillo's) -- some 1,800 fused
# bony scutes, each a little ROSETTE (a central plate ringed by smaller ones) -- high and rounded, its sides coming down low
# over the flanks so only the lower legs show, its lower rim edged with bigger marginal scutes; a short, DEEP, blunt head
# with its own bony HEAD CAP on top, a deep lower jaw, small eyes and small ears; a thick TAIL armoured in a series of
# RINGS of scutes, each ring's edge bearing blunt conical knobs, tapering to a short tube; short pillar-like legs, the hind
# feet broad with hoof-like nails (it walked on them like an elephant), the forefeet clawed.
# Written whole on ilib.py's quadruped template (mammalsB/slib.py's; the rig from these numbers, the sculpt laid on its
# joints): the armadillo's carapace plan (bigmam/armadillo.py: a dome riding high and a skirt down each flank) made rigid
# and huge, in the `osteoderms` pattern; the head shield, the tail as ONE `sweep` with dark ring bands and a knob `horn` on
# each ring's edge. Coats: tan, grey-brown, dark; young.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ilib import *

DOME_C, DOME_R = [-0.08, 0.92, 0.0], [1.22, 0.6, 0.8]
SKIRT_C, SKIRT_R = [-0.08, 0.62, 0.6], [1.12, 0.26, 0.2]
def shell():
    S = [ell("dome", DOME_C, DOME_R, "@shell", k=0.05, pat="osteoderms", frame="body"),
         ell("skirt", SKIRT_C, SKIRT_R, "@shell", k=0.12, pat="osteoderms", frame="body", mirror=True),
         # (the shell's front and back ends: steep, not pointed -- a cap over the shoulders and a cap over the hips)
         ell("capF", [0.88, 0.86, 0], [0.32, 0.46, 0.72], "@shell", k=0.14, pat="osteoderms", frame="body"),
         ell("capR", [-1.0, 0.84, 0], [0.34, 0.5, 0.74], "@shell", k=0.14, pat="osteoderms", frame="body")]
    # the MARGIN: bigger, paler marginal scutes all round the lower rim (a paint band), (a paint band on the shell itself: a raised lip stood off it as a ledge)
    S += [paint("rim", [-0.08, 0.4, 0], [1.4, 0.07, 0.9], "@edge", kc=0.03)
          ]
    # the soft underside under the shell (barely seen): skin with sparse hair
    S += [ell("belly", [-0.08, 0.5, 0], [0.95, 0.2, 0.5], "@belly", k=0.1, kc=0.04, hair=0.4)]
    return S

P = {
    "rear": [-0.55, 0.66, 0.55, 0.32, 0.5], "front": [0.45, 0.64, 0.45, 0.3, 0.46],
    "hind": [-0.6, 0.6, 0.42, 0.3], "fore": [0.55, 0.56, 0.4, 0.27],
    "radii": [0.2, 0.17, 0.15], "foot": [0.16, 0.06, 0.15], "hfoot": 1.3, "hfootW": 1.0, "fpaw": 1.0,
    "neck": [0.95, 0.66, 0, 1.12, 0.66, 0, 0.2, 0.19],
    "H": [1.25, 0.66], "N": [1.53, 0.52], "nr": 0.05,
    "skull": [0.21, 0.19, 0.17], "snout": [0.16, 0.14], "cheek": [0.15, 0.13, 0.1], "ckc": [0.06, -0.07, 0.08],
    "snA": [0.05, -0.04], "skc": [0.0, 0.02],
    "eye": [1.36, 0.72, 0.135, 0.022], "sink": 0.55, "socket": 1.15,
    "ear": {"rig": [1.18, 0.8, 0.12, 1.15, 0.86, 0.17, 0.04, 0.02], "L": 0.075, "W": 0.04, "up": [-0.3, 1, 0.5],
            "face": [0.7, 0.1, 0.7], "thick": 0.005, "cup": 0.6, "tipness": 0.6, "off": [0.0, -0.01, -0.01], "rootHalf": 0.8},
    "tl": 0, "headForm": "rodent", "headTurn": 10, "shy": 2,
    "trunk": shell(),
    "tail": {"start": [-1.3, 0.62], "phi": 186, "turn": 6, "len": 1.0, "r": [0.22, 0.07], "pow": 0.9, "n": 5, "sway": 6, "speed": 0.35,
             "pts": 20, "k": 0.08, "kc": 0.01, "lead": 0.15,
             "bands": [[round(f, 3), round(f + 0.025, 3), "#5a4a3a"] for f in [0.06 + j * 0.105 for j in range(8)]],
             "x": {"pat": "osteoderms", "frame": "body"}},
    "ftoes": {"n": 4, "L": 0.05, "r": 0.028, "spread": 0.12, "claw": "@claw", "clawL": 0.09, "color": "@foot"},
    "htoes": {"n": 5, "L": 0.03, "r": 0.03, "spread": 0.15, "claw": "@nail", "clawL": 0.045, "color": "@foot"},
    "drop": ("whiskerPad", "lip"),
    "set": {"arm": {"color": "@leg", "hair": 0.3}, "thigh": {"color": "@leg", "hair": 0.3}, "neck": {"color": "@face"}, "throat": {"color": "@chin"},
            "skull": {"color": "@face"}, "bridge": {"color": "@face"}, "snout": {"color": "@face"}, "jaw": {"color": "@chin", "r": [0.16, 0.1, 0.12]},
            "noseTip": {"color": "@nose"}, "cheek": {"color": "@face"}},
}
cols = {"shell": "#8e7a5e", "band": "#806c52", "edge": "#a8946e", "skin": "#7a6a5a", "belly": "#8a7a68", "face": "#6e5e4e", "fold": "#4e4034",
        "head": "#8e7a5e", "leg": "#5e5044", "foot": "#4e4238", "hand": "#4e4238", "claw": "#2e2620", "nail": "#6a5e4e", "nose": "#3a2e28",
        "ear": "#6a5a4a", "earIn": "#8a7462", "lid": "#2a201a", "eye": "#0a0706", "muzzle": "#6e5e4e", "chin": "#6a5a4a",
        "pad": "#6e5e4e", "cheek": "#6e5e4e", "tail": "#8e7a5e", "body": "#8e7a5e", "front": "#8e7a5e", "tooth": "#e8e0d0"}

def extra(J, R, eyes):
    S = []
    H, N = P["H"], P["N"]
    # the HEAD CAP: a bony shield over the crown and forehead, in the shell's scutes
    S += [ell("headCap", [H[0] + 0.06, H[1] + 0.14, 0], [0.2, 0.06, 0.15], "@shell", k=0.03, kc=0.01, bone="head", rot=[0, 0, -12], pat="osteoderms", frame="body")]
    # the DEEP lower jaw (a deep descending ramus under the cheek), the blunt muzzle's nostrils and mouth
    S += [ell("ramus", [H[0] + 0.05, H[1] - 0.16, 0.07], [0.12, 0.14, 0.06], "@chin", k=0.06, bone="head", mirror=True, rot=[0, 0, 15]),
          ell("nostril", [N[0] + 0.035, N[1] + 0.02, 0.03], [0.012, 0.018, 0.012], "@nose", k=0.005, bone="head", op="sub", mirror=True),
          ell("mouth", [N[0] - 0.04, N[1] - 0.1, 0], [0.1, 0.006, 0.07], "@nose", k=0.005, bone="head", op="sub")]
    # the TAIL RINGS' knobs: a blunt conical knob on the rear edge of each ring, round the top and sides
    T = R["tail"]; pts = tail_pts(T, 40, lambda t: 0.22 + (0.07 - 0.22) * t ** 0.9)
    for j in range(8):
        f = 0.06 + j * 0.105 + 0.025
        i = min(40, round(f * 40)); p = pts[i]; r = p[3]
        for k, a in enumerate((90, 40)):
            th = math.radians(a)
            base = [p[0], p[1] + r * math.sin(th) * 0.92, r * math.cos(th) * 0.92]
            nrmv = [0, math.sin(th), math.cos(th)]
            L = 0.035 + 0.02 * (1 - j / 8)
            tip = [base[0] - 0.01, base[1] + nrmv[1] * L, base[2] + nrmv[2] * L]
            rr = 0.03 * (1 - 0.4 * j / 8)
            S.append(horn(f"knob{j}_{k}", [[base[0] + 0.004, base[1] - nrmv[1] * rr, base[2] - nrmv[2] * rr, rr], base + [rr * 0.95],
                                          lerp(base, tip, 0.6) + [rr * 0.55], tip + [0.0]], "@knob", tail_bones(T)[min(len(tail_bones(T)) - 1, int(f * len(tail_bones(T))))],
                          mirror=(a != 90)))
    return S

coats = [{"name": "tan"}, {"name": "tan"},
         {"name": "grey-brown", "shell": "#7e7464", "edge": "#9a9080", "tail": "#7e7464", "head": "#7e7464", "body": "#7e7464", "front": "#7e7464"},
         {"name": "dark", "shell": "#5e4e3e", "edge": "#86765c", "tail": "#5e4e3e", "head": "#5e4e3e", "body": "#5e4e3e", "front": "#5e4e3e"},
         {"name": "young", "scale": 0.4}]
cols["knob"] = "#a08a68"
about = ("GLYPTODON (2026-12-20, code/tools/creaturegen/rework/icemam/glyptodon.py, on ilib.py's quadruped template): EXTINCT -- a giant "
         "armoured relative of the armadillos, Pleistocene South America (north into Central America), ~2.5 million to ~10,000 years ago; "
         "3.3 m long with its tail, 1.5 m high at the top of the shell. ONE great rigid DOME of a carapace (a high dome, a skirt down each "
         "flank, steep caps fore and aft; the `osteoderms` pattern: fused rosette scutes) with a paler raised margin coming down low so only "
         "the lower legs show; a short deep blunt head with a bony HEAD CAP and a deep lower jaw, small eyes and ears; a thick TAIL (one "
         "sweep) of eight armoured rings, a blunt knob on each ring's edge (`horn`s); short pillar legs, the forefeet clawed, the hind feet "
         "broad with hoof-like nails. Coats: tan, grey-brown, dark; young. Region: none (extinct; South and Central America -- the nearest "
         "of ours mesoamerica).")
build_quad("glyptodon", P, cols, extra, about, coats=coats, shade={"back": 0.9, "belly": 1.08, "on": "@shell"},
           mesh={"tris": [10000, 2800], "focus": {"head": 4, "footFL": 2, "footHL": 2}}, scx={"patScale": 1.4})
check("glyptodon")
if "--shot" in sys.argv: render("glyptodon", sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
