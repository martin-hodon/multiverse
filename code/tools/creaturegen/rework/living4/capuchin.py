# THE WHITE-FACED CAPUCHIN (Cebus imitator, the Panamanian white-faced capuchin -- the organ-grinder's monkey; 2026-12-21,
# rework/living4/capuchin.py), written whole on its own rig in its standing pose the way bigmam/guenon.py is (bigB_lib,
# imported), the guenon's numbers its start. What makes it a capuchin and not a guenon or a spider monkey: STURDY and
# compact on moderate limbs, the arms no longer than the legs (it walks the branches on all fours); a big ROUND head with
# a short flat muzzle; the coat BLACK, but the face, throat, chest and the fronts of the shoulders and upper arms
# CREAM-WHITE (a pale hood); a BLACK CAP on the crown running down to a point on the forehead (the friar's hood the name
# is from); the bare face PINK; small pale ears in the cream fur; a furry, semi-prehensile TAIL as long as the body, held
# out and down with its END CURLED in a coil. 0.4 m head and body, the tail 0.45 m, 3-4 kg.
# Coats: white-faced; the tufted (brown) capuchin (Sapajus: brown, a dark cap with tufts, dark limbs).
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigB_lib import *        # noqa: F401,F403
import l4lib                  # noqa: E402

N = "capuchin"
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 34, "graze": 0.35, "shy": 7, "print": "paw",
    "rear": [-0.1, 0.33, 0, 0.11, 0.08, 0.075], "front": [0.075, 0.345, 0, 0.11, 0.085, 0.078],
    "neck": [0.15, 0.37, 0, 0.2, 0.4, 0, 0.048, 0.044],
    "head": [0.24, 0.425, 0, 0.052],
    "muzzle": [0.262, 0.405, 0, 0.296, 0.398, 0, 0.024, 0.019], "nose": [0.3, 0.405, 0, 0.006],
    "eyes": [0.278, 0.436, 0.014, 0.0055],
    "legs": {"front": [0.11, 0.32, 0.06, 0.15], "hind": [-0.13, 0.31, 0.058, 0.15], "radii": [0.029, 0.022, 0.016],
             "foot": [0.03, 0.017, 0.017], "kneeF": -1, "kneeH": 1, "bend": [1.02, 1.07], "toe": 0.02},
    "tail": {"path": [[-0.2, 0.34], [-0.29, 0.38], [-0.38, 0.37], [-0.45, 0.3], [-0.48, 0.21], [-0.46, 0.14], [-0.41, 0.12], [-0.38, 0.15], [-0.4, 0.18]],
             "r1": 0.016, "r2": 0.011, "sway": 6, "speed": 0.45},
    "gaits": {"walk": {"offsets": DIAG}},
}
F = frames(N, RIG)
S = []
H, C, FC = "@body", "@cream", "@face"
ag = {"pat": "agouti", "hair": 0.6}
# ---- the trunk: compact and sturdy, the back level; the PALE HOOD over the chest and the fronts of the shoulders
S += [
  ell("chest", [0.06, 0.35, 0], [0.105, 0.085, 0.075], H, k=0.03, rot=[0, 0, 6], **ag),
  ell("shoulder", [0.1, 0.38, 0], [0.06, 0.045, 0.078], H, k=0.025, **ag),
  ell("loin", [-0.04, 0.345, 0], [0.1, 0.065, 0.07], H, k=0.03, **ag),
  ell("belly", [0.0, 0.305, 0], [0.1, 0.03, 0.052], "@belly", k=0.025, kc=0.02),
  ell("rump", [-0.12, 0.335, 0], [0.07, 0.068, 0.072], H, k=0.03, rot=[0, 0, -10], **ag),
  ell("hoodChest", [0.15, 0.35, 0], [0.06, 0.07, 0.07], C, kc=0.02, op="paint"),
  ell("hoodShoulder", [0.13, 0.37, 0.06], [0.05, 0.06, 0.035], C, kc=0.018, op="paint", mirror=True),
]
# ---- the head: big and round, the pink bare face ringed in cream, the BLACK CAP down to a point on the forehead
S += [
  ell("neck", [0.18, 0.385, 0], [0.052, 0.05, 0.046], C, k=0.025, bone="neck", hair=0.6),
  ell("cranium", [0.236, 0.438, 0], [0.05, 0.048, 0.047], C, k=0.02, bone="head", hair=0.5),
  ell("cap", [0.228, 0.475, 0], [0.05, 0.03, 0.046], "@cap", kc=0.006, op="paint", rot=[0, 0, -12], bone="head"),   # (colour only: the crown flush)
  ell("capBack", [0.205, 0.465, 0], [0.03, 0.022, 0.036], "@cap", kc=0.012, op="paint", bone="head"),
  ell("capPoint", [0.268, 0.468, 0], [0.016, 0.012, 0.009], "@cap", kc=0.004, op="paint", rot=[0, 0, -40], bone="head"),
  ell("cheekFur", [0.255, 0.418, 0.03], [0.024, 0.026, 0.014], C, k=0.012, kc=0.008, rot=[0, -25, 0], mirror=True, bone="head", hair=0.7),
  ell("face", [0.27, 0.428, 0], [0.024, 0.03, 0.03], FC, k=0.012, kc=0.006, bone="head"),
  cone("brow", [0.287, 0.446, 0.016], [0.287, 0.446, -0.016], 0.0075, 0.0075, FC, k=0.006, kc=0.004, bone="head"),
  ell("muzzle", [0.288, 0.406, 0], [0.022, 0.019, 0.021], FC, k=0.011, kc=0.006, bone="head"),
  ell("snoutTop", [0.29, 0.418, 0], [0.016, 0.009, 0.014], FC, k=0.008, kc=0.005, rot=[0, 0, -20], bone="head"),
  sph("snout", [0.3, 0.408, 0], 0.011, FC, k=0.006, kc=0.003, bone="head"),
  ell("nostril", [0.309, 0.41, 0.0036], [0.002, 0.003, 0.0022], "@nostril", k=0.001, kc=0.001, rot=[0, 0, -25], mirror=True, bone="head"),
  ell("lip", [0.302, 0.394, 0], [0.011, 0.006, 0.013], FC, k=0.005, kc=0.003, bone="head"),
  ell("jaw", [0.28, 0.39, 0], [0.024, 0.014, 0.02], C, k=0.008, kc=0.005, bone="head", hair=0.5),
  ell("mouth", [0.304, 0.399, 0], [0.009, 0.0016, 0.011], "@nostril", kc=0.001, op="paint", bone="head"),
  ear("ear", [0.228, 0.446, 0.044], [-0.2, 0.3, 1], [-0.25, 1, 0], 0.016, 0.013, "@ear", "@earIn", cup=0.45, tip=0.6),
]
S += monkey_limbs(F, 0.6, HAND="@hand", thick=0.98, fingers=1.0)
for s_ in S:
    if s_["id"] == "thigh": s_["color"] = H
# the hood runs onto the shoulders and the upper arms' upper half only (a paint: the whole arm cream ran down to the wrist)
S += [ell("hoodArm", [0.112, 0.285, 0.054], [0.034, 0.052, 0.034], C, kc=0.012, op="paint", mirror=True, bone="legFLu")]
# ---- the TAIL: as long as the body, furry, out and down, its END CURLED in a coil
P = RIG["tail"]["path"]
S += [cone("tailRoot", [-0.175, 0.335, 0], [P[0][0] + 0.005, P[0][1] + 0.003, 0], 0.022, 0.016, H, k=0.008, kc=0.005, bone="tail", **ag)]
S += [sweep_tail(P, lambda g: 0.0155 - 0.0055 * g, "@tail", n=44, pat="agouti", thin=3)]

cols = {"body": "#1e1a16", "belly": "#2a2420", "cream": "#ece0c4", "cap": "#141210", "face": "#d4a08c", "nostril": "#2a1410", "ear": "#c89884",
        "earIn": "#a87868", "hand": "#1a1614", "tail": "#1c1814", "eye": "#3a2410", "lid": "#5a3a30", "leg": "#1e1a16", "foot": "#1a1614"}
eyes = {"at": [0.29, 0.437, 0.0135], "from": [0.254, 0.437, 0.007], "r": 0.0058, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.7, "socket": 1.2}
about = ("THE WHITE-FACED CAPUCHIN, Cebus imitator (the organ-grinder's monkey; 2026-12-21, code/tools/creaturegen/rework/living4/capuchin.py, "
         "written whole on its own rig in its standing pose the way bigmam/guenon.py is, bigB_lib imported): 0.4 m head and body, the "
         "tail 0.45 m. STURDY and compact on moderate limbs (the arms no longer than the legs: all fours on the branches); a big ROUND "
         "head, short flat muzzle; BLACK, but the face, throat, chest and the fronts of the shoulders and upper arms CREAM (a pale hood); "
         "a BLACK CAP on the crown down to a point on the forehead; the bare face PINK, small pale ears; a furry semi-prehensile TAIL out "
         "and down, its END CURLED. Coats: white-faced, white-faced (paler), tufted (Sapajus apella: brown, dark cap and limbs). "
         "Region: mesoamerica (Honduras to Panama; Costa Rica's forests).")
coats = [{"name": "white-faced"}, {"name": "white-faced"},
         {"name": "white-faced (yellowish)", "cream": "#e8d4a4"},
         {"name": "tufted (brown)", "body": "#5a4028", "belly": "#6a4e34", "cream": "#a88458", "cap": "#1e1410", "tail": "#3a2818",
          "leg": "#3a2818", "hand": "#1e1410", "foot": "#1e1410", "face": "#8a6a58"}]
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats},
      mesh={"cell": 0.0035, "tris": [8000, 2400], "focus": {"head": 6, "footFL": 3, "footFR": 3, "footHL": 3, "footHR": 3}})
l4lib.finish("creatures/mammals/" + N, "creatures/mammals/", head=(0.27, 0.43, 0.24))
