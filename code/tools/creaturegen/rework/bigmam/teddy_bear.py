# THE TEDDY BEAR (2026-11-21, rework/bigmam/teddy_bear.py): a PLUSH TOY, not a bear -- 32 cm tall sitting. What makes
# it the teddy: it SITS, the round bottom on the ground and the two stubby legs stuck straight out in front, big oval
# felt PADS on the soles; a round pear of a body, a little belly; short stubby arms hanging forward from the shoulders,
# felt pads on the paws; a BIG ROUND HEAD (as wide as the body), two round cupped ears high on its sides with paler felt
# insides, a short round pale MUZZLE with a SEAM down its middle, a stitched dark nose and a stitched mouth below it,
# two shiny black BUTTON EYES sewn on (standing proud, no sockets); soft golden mohair plush all over, seams on the head.
# The rig is a quadruped's (it is in the animals' world): its four legs are tiny bones hidden in the seat, nothing on
# them, so the toy sits as it is and only its head turns; every shape rides the body or the head.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bigA_lib import *

R = {"kind": "mammal", "headForm": False, "shy": 0, "graze": 0.9, "rest": 0.9, "print": "paw", "headTurn": 14,
     "rear": [-0.02, 0.07, 0, 0.06, 0.05, 0.06], "front": [0.0, 0.12, 0, 0.05, 0.05, 0.06],
     "neck": [-0.005, 0.17, 0, -0.005, 0.2, 0, 0.045, 0.045],
     "head": [0.0, 0.245, 0, 0.07], "muzzle": [0.04, 0.232, 0, 0.09, 0.228, 0, 0.03, 0.022], "nose": [0.1, 0.236, 0, 0.008],
     "ears": [-0.005, 0.3, 0.05, -0.005, 0.32, 0.06, 0.02, 0.02], "eyes": [0.058, 0.262, 0.032, 0.009],
     "legs": {"front": [0.01, 0.04, 0.03, 0.012], "hind": [-0.03, 0.04, 0.03, 0.012], "radii": [0.01, 0.008, 0.006],
              "foot": [0.008, 0.004, 0.006], "ankle": 0.004},
     "tail": {"c": [-0.07, 0.06], "R": 0.01, "a0": 3.0, "a1": 3.3, "r1": 0.008, "r2": 0.006, "n": 1, "sway": 0, "speed": 0.1},
     "gaits": {"walk": {"stride": 0.03, "lift": 0.0, "bob": 0.0}, "run": {"stride": 0.04, "lift": 0.0}}}
PL = dict(hair=0.85, pat="agouti")   # mohair plush

S = []
# ---- the body: a round pear, leaning back a little, the tummy rounded forward
S += [ell("torso", [-0.02, 0.11, 0], [0.07, 0.085, 0.08], "@body", k=0.03, rot=[0, 0, 8], **PL),
      ell("seat", [-0.025, 0.055, 0], [0.075, 0.05, 0.085], "@body", k=0.03, **PL),
      ell("tummy", [0.018, 0.095, 0], [0.05, 0.06, 0.065], "@body", k=0.03, **PL),
      paint("tummyPatch", [0.05, 0.1, 0], [0.03, 0.045, 0.045], "@pale", kc=0.01)]
# ---- the legs: stubby, straight out in front, slightly apart and splayed, the soles' oval felt pads facing forward
for side in (1,):
    S += [cone("leg", [-0.005, 0.045, 0.045], [0.1, 0.034, 0.062], 0.036, 0.031, "@body", k=0.02, mirror=True, **PL),
          ell("foot", [0.108, 0.036, 0.063], [0.018, 0.034, 0.03], "@body", k=0.012, mirror=True, **PL),
          ell("sole", [0.124, 0.037, 0.064], [0.006, 0.027, 0.022], "@pad", k=0.006, kc=0.003, mirror=True, hair=0.1),
          paint("soleSeam", [0.127, 0.037, 0.064], [0.004, 0.029, 0.024], "@seam", kc=0.0012, mirror=True)]
# ---- the arms: stubby, from the shoulders down and a little forward, the paws resting by the legs
S += [cone("arm", [-0.01, 0.15, 0.062], [0.045, 0.085, 0.085], 0.028, 0.024, "@body", k=0.016, mirror=True, **PL),
      sph("paw", [0.05, 0.08, 0.088], 0.025, "@body", k=0.01, mirror=True, **PL),
      ell("palm", [0.062, 0.074, 0.093], [0.012, 0.016, 0.014], "@pad", k=0.004, kc=0.002, rot=[0, -30, 40], mirror=True, hair=0.1)]
# ---- the head: big and round, on the body with hardly a neck
S += [ell("neckFill", [-0.005, 0.18, 0], [0.045, 0.03, 0.05], "@body", k=0.025, bone="neck", **PL),
      ell("skull", [0.0, 0.25, 0], [0.068, 0.066, 0.072], "@body", k=0.02, bone="head", **PL),
      ell("cheeks", [0.02, 0.232, 0], [0.05, 0.045, 0.068], "@body", k=0.02, bone="head", **PL),
      ell("muzzle", [0.068, 0.229, 0], [0.034, 0.027, 0.034], "@pale", k=0.012, kc=0.005, bone="head", hair=0.7, pat="agouti"),
      # the stitched nose: a dark rounded triangle of thread on the muzzle's top front
      ell("nose", [0.1, 0.24, 0], [0.006, 0.01, 0.015], "@nose", k=0.003, kc=0.001, bone="head", rot=[0, 0, -20], hair=0.0),
      # the stitched mouth: a line down from the nose and a wide shallow V
      paint("mouthV", [0.1, 0.222, 0], [0.004, 0.009, 0.0014], "@nose", kc=0.0008, bone="head"),
      paint("mouthL", [0.096, 0.213, 0.008], [0.004, 0.0014, 0.01], "@nose", kc=0.0008, bone="head", rot=[0, 30, -15], mirror=True),
      # the seams: down the middle of the muzzle and over the crown, and round the face
      paint("seamM", [0.03, 0.27, 0], [0.052, 0.055, 0.0012], "@seam", kc=0.0008, bone="head"),
      paint("seamC", [-0.01, 0.29, 0], [0.06, 0.03, 0.0012], "@seam", kc=0.0008, bone="head")]
# ---- the ears: round cupped discs high on the head's sides, facing forward, pale felt inside
S += [ell("ear", [-0.006, 0.305, 0.052], [0.012, 0.027, 0.027], "@body", k=0.008, bone="head", rot=[25, 0, 0], mirror=True, **PL),
      ell("earIn", [0.004, 0.304, 0.054], [0.005, 0.018, 0.018], "@pad", k=0.004, kc=0.002, bone="head", rot=[25, 0, 0], op="sub", mirror=True),
      paint("earInC", [0.004, 0.304, 0.054], [0.01, 0.019, 0.019], "@pad", kc=0.002, bone="head", rot=[25, 0, 0], mirror=True)]
# ---- a little tail stub behind
S += [sph("tail", [-0.098, 0.05, 0], 0.016, "@body", k=0.01, **PL)]
eyes = {"at": [0.06, 0.262, 0.03], "from": [0.0, 0.255, 0.0], "r": 0.0085, "iris": "#050404", "color": "#050404", "pupil": "round",
        "lid": False, "sink": 0.25, "socket": 0.9}
cols = {"body": "#c8964a", "pale": "#e8cc94", "pad": "#ead6a8", "nose": "#2a1a12", "seam": "#9a6e34", "eye": "#050404",
        "leg": "#c8964a", "foot": "#c8964a", "tail": "#c8964a", "muzzle": "#e8cc94", "ear": "#c8964a", "lid": "#9a6e34"}
coats = [{"name": "golden"},
         {"name": "honey", "body": "#b07a3a", "pale": "#dcb880", "seam": "#7a5428"},
         {"name": "cream", "body": "#e8d8b8", "pale": "#f4ead6", "pad": "#c8a878", "seam": "#b8a07a"},
         {"name": "chocolate", "body": "#6a4630", "pale": "#c8a478", "pad": "#d8b88a", "seam": "#4a3020"},
         {"name": "grey", "body": "#9a9690", "pale": "#d8d4cc", "pad": "#e0d8c8", "seam": "#706c66"}]
about = ("a TEDDY BEAR (2026-11-21, code/tools/creaturegen/rework/bigmam/teddy_bear.py: a plush toy built from scratch -- no longer a "
         "shrunk brown bear): 32 cm tall, SITTING, the round bottom on the ground and the stubby legs straight out in front with "
         "oval felt soles; a round pear of a body with a little tummy, stubby arms with felt paw pads; a big round head with "
         "round cupped ears, a pale muzzle with a seam down it, a stitched nose and mouth, two shiny black button eyes; golden "
         "mohair. Its legs are tiny hidden bones: it does not walk on them, only its head turns. Coats: golden, honey, cream, "
         "chocolate, grey")
finish("teddy-bear", R, cols, S, eyes, about, coats=coats,
       mesh={"tris": [4800, 1500], "focus": {"head": 4}}, shade={"back": 1.0, "belly": 1.04, "on": "@body"}, path="toys/teddy-bear")
if "--shot" in sys.argv: shot("teddy-bear", dirn="toys")
