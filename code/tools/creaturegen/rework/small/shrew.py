# THE COMMON SHREW (2026-11-21, rework/small/shrew.py): not a rodent but an insect-eater -- a tiny (7 cm) cylindrical
# body on short legs, the head drawn out into a LONG, narrow, pointed, mobile SNOUT reaching well past the lower jaw,
# bristling with long whiskers; minute bead eyes; the ears hidden in the velvet fur; a 4 cm tail as thick nearly to
# its end, a pencil of hair at the tip. Tricoloured: dark brown back, paler brown flanks, a grey-white belly; small
# pale feet. Coats: common shrew, the pygmy shrew (smaller, browner), the water shrew (black above, white below).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.014, 0.017, 0.022, 0.0135, 0.014], "front": [0.009, 0.0165, 0.019, 0.012, 0.0125],
    "hind": [-0.02, 0.0168, 0.0095, 0.0028], "fore": [0.012, 0.0165, 0.0075, 0.0028],
    "radii": [0.0045, 0.0026, 0.0017], "foot": [0.0038, 0.0015, 0.0022], "hfoot": 2.0, "fpaw": 0.9,
    "H": [0.025, 0.0195], "N": [0.0535, 0.0138], "nr": 0.0013,
    "skull": [0.0112, 0.0085, 0.0088], "snout": [0.005, 0.0015], "cheek": [0.0065, 0.0055, 0.0045], "ckc": [0.004, -0.003, 0.004],
    "snA": [0.004, -0.0012],
    "eye": [0.0315, 0.0218, 0.0062, 0.0009], "sink": 0.45, "socket": 1.05,
    "ear": {"rig": [0.021, 0.026, 0.0065, 0.019, 0.029, 0.009, 0.003, 0.002]},
    "tail": {"phi": 188, "turn": 12, "len": 0.042, "r": [0.0019, 0.0013], "pow": 2.5, "end": "", "pts": 14},
    "whisk": {"len": [0.009, 0.015], "rows": 4, "per": 4, "r": 0.00012},
    "tl": 0.0012, "tw": 0.0011,
    "hair": 0.3,
    "trunk": [
        ell("rump", [-0.014, 0.0172, 0], [0.023, 0.0138, 0.0142], "@body", k=0.007),
        ell("loin", [-0.002, 0.0178, 0], [0.02, 0.0135, 0.0135], "@body", k=0.007),
        ell("chest", [0.011, 0.0165, 0], [0.016, 0.0118, 0.012], "@front", k=0.006),
        ell("belly", [-0.002, 0.009, 0], [0.026, 0.006, 0.0098], "@belly", k=0.004, kc=0.0016),
        paint("flank", [-0.003, 0.0135, 0.0105], [0.03, 0.0045, 0.006], "@flank", 0.0025, mirror=True),
    ],
    "set": {"noseTip": {"r": [0.0011, 0.0012, 0.0014]}},
}
cols = {"body": "#46382e", "front": "#4a3b30", "head": "#46382e", "cheek": "#6a5442", "flank": "#7a604a", "belly": "#b0a898", "muzzle": "#4e3e32",
        "pad": "#5e4a3c", "chin": "#a8a090", "nose": "#8a6260", "tooth": "#9a3a26", "ear": "#46382e", "earIn": "#6a5040", "leg": "#6a5a4e",
        "foot": "#c8b0a0", "hand": "#c8b0a0", "tail": "#4e3e32", "lid": "#1a1410", "eye": "#0a0606", "whisker": "#bcb2a6"}
def extra(J, R, eyes):
    T = R["tail"]; pts = tail_pts(T, 4, lambda t: 0)
    return [paint("tailUnder", add(pts[2][:3], [0, -0.0016, 0]), [0.024, 0.0012, 0.0025], "@flank", 0.0008, bone="tail", rot=[0, 0, -8])]
coats = [{"name": "common shrew"}, {"name": "common shrew"},
         {"name": "pygmy shrew", "scale": 0.75, "body": "#6a4e3a", "front": "#6c503c", "head": "#6a4e3a", "flank": "#8a6a50", "muzzle": "#6e5240", "tail": "#6a4e3a"},
         {"name": "water shrew", "scale": 1.3, "body": "#1e1c1c", "front": "#201e1e", "head": "#1e1c1c", "cheek": "#2a2626", "flank": "#24201f", "muzzle": "#2a2626",
          "pad": "#3a3434", "belly": "#d8d4cc", "chin": "#dcd8d0", "tail": "#2a2626", "foot": "#a89890", "hand": "#a89890"}]
about = ("a COMMON SHREW (2026-11-21, code/tools/creaturegen/rework/small/shrew.py, slib.py's quadruped template): 7 cm head-body, a small "
         "cylindrical insect-eater on short legs; the head drawn out into a long narrow pointed snout well past the chin, bristling "
         "with whiskers, the nose pink-brown; minute bead eyes, the ears hidden in the fur; a 4 cm tail of even thickness; "
         "tricoloured -- a dark brown back, paler brown flanks, a grey-white belly -- the red-tipped teeth, small pale feet. Coats: "
         "common, pygmy (0.75x, browner), water shrew (1.3x, black above and white below)")
build_quad("shrew", P, cols, extra, about, coats=coats, mesh={"tris": [4600, 1200], "focus": {"head": 7, "footFL": 2, "footHL": 2}})
if "--shot" in sys.argv: shot("shrew")
