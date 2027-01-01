# THE EASTERN CHIPMUNK (Tamias striatus; 2026-12-20, rework/living3/chipmunk.py), on small/slib.py's quadruped template
# (the plan of the ground squirrel, small/ground_squirrel.py, at ~.8 and reshaped). What makes it a chipmunk: a SMALL
# ground squirrel (15 cm head-body), quick and upright-headed, a round head with BIG dark eyes and small round upright
# ears; the FACE STRIPED -- a pale stripe above the eye and one below it, a dark one through it; the CHEEKS bulging with
# their pouches; FIVE DARK STRIPES down the back (one on the spine, two each side) with pale buff-white stripes between
# the outer pair, from the shoulders to the rump; the RUMP and hips RUFOUS; the belly white; a 9 cm flattened tail,
# furred but not a plume, dark beneath a grizzled edge. Coats: eastern (rufous), pale (greyer), the Siberian chipmunk
# (Eutamias sibiricus: greyer, the stripes running onto the tail's root).
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l3lib import build_quad, check, face
from slib import ell, paint, add, bushy_tail, tail_pts, tail_bones

P = {
    "rear": [-0.032, 0.042, 0.044, 0.028, 0.026], "front": [0.026, 0.042, 0.036, 0.024, 0.023],
    "hind": [-0.044, 0.034, 0.021, 0.011], "fore": [0.034, 0.033, 0.017, 0.0105],
    "radii": [0.0105, 0.0054, 0.0038], "foot": [0.0095, 0.0032, 0.005], "hfoot": 1.9, "hfootW": 0.95, "fpaw": 0.9,
    "H": [0.074, 0.058], "N": [0.102, 0.051], "nr": 0.0028,
    "skull": [0.0215, 0.0178, 0.0172], "snout": [0.0125, 0.0055], "cheek": [0.0135, 0.0115, 0.0118], "ckc": [0.006, -0.0055, 0.0085],
    "eye": [0.0845, 0.0645, 0.0128, 0.0049], "sink": 0.5,
    "ear": {"rig": [0.066, 0.074, 0.0125, 0.063, 0.084, 0.016, 0.005, 0.003], "L": 0.0085, "W": 0.0058, "thick": 0.0006,
            "off": [-0.001, -0.002, -0.001], "face": [0.85, 0.05, 0.55], "cup": 0.55, "tipness": 0.85},
    "tail": {"phi": 170, "turn": -40, "len": 0.09, "r": [0.0055, 0.0055], "pts": 12, "end": ""},
    "whisk": {"len": [0.016, 0.026], "rows": 4, "per": 4},
    "tl": 0.0028, "tw": 0.0028,
    "hair": 0.4,
    "trunk": [
        ell("rump", [-0.03, 0.043, 0], [0.042, 0.03, 0.029], "@body", k=0.013, pat="agouti"),
        ell("loin", [-0.002, 0.045, 0], [0.036, 0.027, 0.026], "@body", k=0.013, pat="agouti"),
        ell("chest", [0.028, 0.043, 0], [0.032, 0.024, 0.023], "@front", k=0.011, pat="agouti"),
        ell("belly", [-0.004, 0.027, 0], [0.047, 0.012, 0.02], "@belly", k=0.008, kc=0.003),
    ],
    "drop": ("tail",),
    "set": {"neck": {"pat": "agouti"}, "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti"}},
}
cols = {"body": "#94785a", "front": "#9a7e5e", "rump": "#a8683e", "head": "#9a7c5a", "cheek": "#c4a47c", "belly": "#f0e8dc", "muzzle": "#a88868",
        "pad": "#c8b498", "chin": "#f2ece2", "nose": "#4a3630", "tooth": "#e0b060", "ear": "#8a6e52", "earIn": "#b49478", "leg": "#a88a68",
        "foot": "#b89c7c", "hand": "#b89c7c", "tail": "#7a6650", "tailE": "#c8b8a0", "lid": "#1e1610", "eye": "#080505", "whisker": "#2a2018",
        "dark": "#2a1e16", "pale": "#ece2cc", "brownS": "#8a6040"}

# the BACK STRIPES: each a long slab of paint standing on the trunk's axis, turned round it by `ang` degrees from the spine
# (Rx: the slab's long y leans toward +z), its centre pushed out to the skin so it paints one flank only
def back_stripe(id, x0, x1, ang, axis_y, R, half, color, kc, side):
    a = math.radians(ang) * side
    c = [(x0 + x1) / 2, axis_y + R * math.cos(a), R * math.sin(a)]
    return paint(id, c, [(x1 - x0) / 2, R * 0.55, half], color, kc, rot=[math.degrees(a), 0, 0])

def extra(J, R, eyes):
    T = R["tail"]; e = eyes["at"]
    rad = lambda t: 0.0056 - 0.0008 * t + 0.0008 * math.sin(t * math.pi)
    tail = bushy_tail(T, rad, "@tail", fleece={"amp": 0.0009, "size": 0.003}, n=8, hair=1)
    for s in tail: s["pts"] = [p[:4] + [0.5] for p in s["pts"]]   # (flattened: wider than deep)
    tp = tail_pts(T, 10, lambda t: 0)
    S = []
    # the tail's grizzled pale edge (each side) and its dark core above
    # the five dark stripes and the two pale ones, shoulder to rump (the spine one longest)
    ay, Rr = 0.043, 0.027
    for side in (1, -1):
        sfx = "L" if side > 0 else "R"
        S += [back_stripe(f"stripeD1{sfx}", -0.058, 0.032, 30, ay, Rr, 0.0032, "@dark", 0.0012, side),
              back_stripe(f"stripeP{sfx}", -0.05, 0.03, 50, ay, Rr, 0.0026, "@pale", 0.0012, side),
              back_stripe(f"stripeD2{sfx}", -0.05, 0.028, 68, ay, Rr, 0.003, "@dark", 0.0012, side),
              back_stripe(f"stripeB{sfx}", -0.04, 0.024, 84, ay, Rr, 0.0028, "@brownS", 0.0014, side)]
    S += [back_stripe("stripeSpine", -0.066, 0.04, 0, ay + 0.001, Rr, 0.0034, "@dark", 0.0012, 1)]
    # the FACE: a dark stripe through the eye (nose to ear), a pale one above and a pale one below, a brown cheek line
    hb = dict(bone="head", mirror=True)
    S += [paint("faceDark", add(e, [-0.002, 0.0, 0.0]), [0.017, 0.0028, 0.012], "@dark", 0.0012, rot=[0, 0, -12], **hb),
          paint("facePaleUp", add(e, [-0.002, 0.0062, -0.0015]), [0.016, 0.0022, 0.012], "@pale", 0.0012, rot=[0, 0, -14], **hb),
          paint("facePaleDn", add(e, [-0.003, -0.0068, 0.0]), [0.016, 0.0025, 0.012], "@pale", 0.0012, rot=[0, 0, -10], **hb),
          paint("faceCheekLine", add(e, [-0.006, -0.0115, 0.0]), [0.012, 0.002, 0.012], "@brownS", 0.0012, rot=[0, 0, -8], **hb)]
    # the POUCHES: the cheeks swollen back toward the neck (a full-cheeked forager)
    S += [ell("pouch", add(e, [-0.012, -0.012, -0.001]), [0.012, 0.0095, 0.0085], "@cheek", k=0.004, bone="head", mirror=True)]
    # the RUFOUS rump and hips: a soft wash behind the stripes, over the haunch
    S += [paint("rufous", [-0.048, 0.036, 0], [0.03, 0.032, 0.036], "@rump", 0.012)]
    return tail + S

coats = [{"name": "eastern"}, {"name": "eastern"},
         {"name": "pale", "body": "#9e8a70", "front": "#a28e72", "rump": "#b08058", "head": "#a08c70", "tail": "#7a6854"},
         {"name": "Siberian chipmunk", "body": "#a48a64", "front": "#a88e68", "rump": "#a8845a", "head": "#a48a66", "cheek": "#d0b890",
          "tail": "#7e6a50", "brownS": "#9a7a56"}]
about = ("THE EASTERN CHIPMUNK (Tamias striatus; 2026-12-20, code/tools/creaturegen/rework/living3/chipmunk.py, small/slib.py's quadruped "
         "template on the ground squirrel's plan): a small ground squirrel, 15 cm head-body and a 9 cm tail; a round head with big "
         "dark eyes and small round upright ears; the face striped -- a dark stripe through the eye, a pale one above and one below; "
         "the cheeks bulging with their pouches; five dark stripes down the back (the spine's and two each side) with buff-white "
         "stripes between the outer pair, shoulders to rump; the rump and hips rufous, the belly white; a flattened, furred "
         "(not plumed) tail with a grizzled pale edge. Coats: eastern, pale, Siberian chipmunk")
build_quad("chipmunk", P, cols, extra, about, coats=coats, scx={"patScale": 0.08})
check("creatures/mammals/chipmunk")
if "--shot" in sys.argv: face("creatures/mammals/chipmunk", "chipmunk", 0.075, 0.06, 0.09, views="side,q,top")
