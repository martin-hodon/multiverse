# THE AMERICAN PIKA (2026-12-19, rework/mammalsB/pika.py, slib.py's quadruped template): a rabbit's small cousin of the
# mountain screes, NOT a hamster -- an EGG of grey-brown fur 18 cm long, hunched, the back rising to the rump, with NO
# visible tail; very short legs, the furred hind soles longer than the fore paws; a round head carried low and forward
# with a short blunt RABBIT's muzzle (a Y-cleft upper lip, a small dark nose), a few long dark whiskers, round dark eyes;
# SHORT ROUND EARS standing up like two coins, dark-backed with a WHITE RIM. Coats: grey-brown (summer), greyer winter,
# the warmer buff of the Collared/Asian pikas, and the Ili pika (grey with rusty spots on the brow and neck).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.028, 0.05, 0.048, 0.046, 0.048], "front": [0.03, 0.046, 0.04, 0.038, 0.04],
    "hind": [-0.04, 0.03, 0.028, 0.008], "fore": [0.04, 0.028, 0.022, 0.007],
    "radii": [0.012, 0.0062, 0.0046], "foot": [0.0095, 0.0034, 0.0062], "hfoot": 2.0, "fpaw": 0.9,
    "H": [0.07, 0.056], "N": [0.104, 0.046], "nr": 0.0035,
    "skull": [0.031, 0.027, 0.028], "snout": [0.016, 0.0085], "cheek": [0.02, 0.017, 0.016], "ckc": [0.004, -0.01, 0.014],
    "snA": [0.008, -0.004], "skc": [-0.003, 0.001],
    "eye": [0.086, 0.062, 0.0182, 0.0046], "sink": 0.5, "socket": 1.1,
    "ear": {"rig": [0.06, 0.084, 0.017, 0.056, 0.1, 0.026, 0.008, 0.003], "L": 0.019, "W": 0.0155, "thick": 0.001,
            "up": [-0.25, 0.85, 0.45], "off": [-0.001, -0.002, -0.001], "face": [0.85, 0.05, 0.52], "cup": 0.5, "tipness": 1.0},
    "whisk": {"len": [0.026, 0.04], "rows": 3, "per": 4, "r": 0.0003},
    "tl": 0.003, "tw": 0.0036,
    "hair": 0.7, "kb": 0.6,
    "ftoes": {"n": 0}, "htoes": {"n": 0},
    "trunk": [
        ell("rump", [-0.028, 0.052, 0], [0.047, 0.046, 0.048], "@body", k=0.022, pat="agouti"),
        ell("loin", [0.0, 0.055, 0], [0.042, 0.043, 0.045], "@body", k=0.022, pat="agouti"),
        ell("chest", [0.03, 0.046, 0], [0.038, 0.037, 0.039], "@front", k=0.02, pat="agouti"),
        ell("belly", [-0.004, 0.026, 0], [0.052, 0.02, 0.036], "@belly", k=0.012, kc=0.004),
    ],
    "set": {"neck": {"r": [0.032, 0.03, 0.033], "pat": "agouti"}, "throat": {"r": [0.024, 0.016, 0.022]}, "skull": {"pat": "agouti"},
            "ear": {"rim": 0.0013, "rimColor": "@earRim"}},
}
cols = {"body": "#7a6e60", "front": "#7c705f", "head": "#786b5c", "cheek": "#857868", "belly": "#cfc4b2", "muzzle": "#8a7d6c", "pad": "#a89a88",
        "chin": "#d6ccbc", "nose": "#3a2e2a", "tooth": "#e8dcc0", "ear": "#3e3630", "earIn": "#6a5c50", "earRim": "#f0ebe2", "leg": "#8a7e6e",
        "foot": "#a49684", "hand": "#a49684", "lid": "#1e1612", "eye": "#060404", "whisker": "#1e1a18", "spot": "#786b5c"}
def extra(J, R, eyes):
    return [
        # the Y-cleft upper lip of a lagomorph
        ell("cleft", [0.1015, 0.0425, 0], [0.0022, 0.0035, 0.0007], "@nose", k=0.0004, bone="head", op="sub"),
        # the small dark nose, set in front of the muzzle's round end (the template's noseTip lies under it)
        ell("nosePad", [0.1075, 0.0468, 0], [0.0028, 0.0032, 0.0045], "@nose", k=0.001, kc=0.0005, bone="head", wet=0.2),
        # (the Ili pika's rusty spots: in the other coats the head's own colour)
        paint("spotBrow", [0.075, 0.08, 0], [0.012, 0.006, 0.01], "@spot", 0.003, bone="head"),
        paint("spotNeck", [0.045, 0.078, 0.012], [0.01, 0.008, 0.008], "@spot", 0.003, bone="neck", mirror=True),
    ]
coats = [{"name": "grey-brown"}, {"name": "grey-brown"},
         {"name": "winter grey", "body": "#8a8680", "front": "#8a8680", "head": "#86827c", "cheek": "#928e86", "muzzle": "#9a948c", "leg": "#9a948c", "spot": "#86827c"},
         {"name": "buff (Asian)", "body": "#9a8262", "front": "#9c8464", "head": "#96805f", "cheek": "#a28a6a", "muzzle": "#a89070", "leg": "#a88e6e", "spot": "#96805f"},
         {"name": "Ili", "scale": 1.1, "body": "#8c8a86", "front": "#8c8a86", "head": "#8a8884", "cheek": "#96948e", "muzzle": "#9a9892", "leg": "#9a9892", "spot": "#b0603a"}]
about = ("an AMERICAN PIKA (2026-12-19, code/tools/creaturegen/rework/mammalsB/pika.py, slib.py's quadruped template): 18 cm, an egg of "
         "grey-brown fur hunched up to the rump, no visible tail, very short legs (furred hind soles); a round head held low with a "
         "short blunt rabbit's muzzle, a Y-cleft lip, a few long dark whiskers, round dark eyes; short ROUND ears like coins, "
         "dark-backed with a white rim. Coats: grey-brown, winter grey, buff (Asian pikas), Ili (rusty spots on brow and neck)")
build_quad("pika", P, cols, extra, about, coats=coats, extra={"shy": 9},
           mesh={"tris": [4400, 1300], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("pika")
if "--shot" in sys.argv: render("pika")
