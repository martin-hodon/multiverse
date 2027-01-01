# THE QUOKKA (2026-12-19, rework/mammalsB/quokka.py, slib.py's quadruped template): the small round wallaby of Rottnest
# Island, NOT a kangaroo in little -- 48 cm of body like a stuffed bag, hunched, the rump round and high over LONG flat
# hind feet, the short forearms reaching to the ground at the front (it grazes and creeps on all fours, and HOPS on the
# hind feet when it hurries); a ROUND face with a short blunt muzzle, a black nose, the mouth's corners turned up in the
# famous "SMILE" and plump cheeks; SHORT ROUNDED ears; small dark eyes; coarse grizzled grey-brown fur, RUSTY round the
# face and neck, paler beneath; a SHORT, sparsely furred tapering tail (28 cm) that trails behind.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.09, 0.18, 0.12, 0.11, 0.1], "front": [0.08, 0.15, 0.09, 0.085, 0.08],
    "hind": [-0.08, 0.12, 0.07, 0.07], "fore": [0.12, 0.1, 0.045, 0.045],
    "radii": [0.05, 0.022, 0.013], "foot": [0.026, 0.016, 0.019], "hfoot": 3.4, "fpaw": 0.85, "hfootW": 0.75,
    "H": [0.2, 0.185], "N": [0.262, 0.158], "nr": 0.011,
    "headForm": "rodent",
    "skull": [0.056, 0.05, 0.052], "snout": [0.034, 0.024], "cheek": [0.037, 0.032, 0.032], "ckc": [0.016, -0.02, 0.026],
    "snA": [0.018, -0.01], "skc": [-0.006, 0.002],
    "eye": [0.224, 0.2, 0.04, 0.0078], "sink": 0.55,
    "ear": {"rig": [0.184, 0.232, 0.032, 0.17, 0.265, 0.048, 0.014, 0.005], "L": 0.034, "W": 0.0205, "thick": 0.0016,
            "up": [-0.3, 0.9, 0.35], "off": [-0.002, -0.006, -0.004], "face": [0.9, 0.08, 0.42], "cup": 0.55, "tipness": 0.9},
    "whisk": {"len": [0.03, 0.045], "rows": 3, "per": 3, "r": 0.0004},
    "tl": 0.0, "tw": 0.004,
    "hair": 0.6, "kb": 0.55, "fleg": 0.8, "thigh": 1.25,
    "tail": {"phi": 205, "turn": 12, "len": 0.27, "r": [0.024, 0.005], "pts": 14, "pow": 1.3, "end": "point", "up": -0.15, "sway": 6, "speed": 0.5},
    "ftoes": {"n": 5, "claw": "@claw", "clawL": 0.006, "L": 0.01}, "htoes": {"n": 3, "claw": "@claw", "clawL": 0.01, "L": 0.022, "r": 0.004},
    "trunk": [
        # (2026-12-19 motion review, round 2: the rump and belly raised and the rump less deep -- their bottoms, with the
        #  blend, came down to the paws: a ball on the ground behind the forelegs that hid the hind legs)
        ell("rump", [-0.09, 0.195, 0], [0.12, 0.098, 0.1], "@body", k=0.04, pat="agouti"),
        ell("loin", [-0.01, 0.18, 0], [0.095, 0.095, 0.088], "@body", k=0.04, pat="agouti"),
        ell("chest", [0.075, 0.152, 0], [0.085, 0.08, 0.078], "@front", k=0.035, pat="agouti"),
        ell("belly", [-0.03, 0.115, 0], [0.12, 0.05, 0.075], "@belly", k=0.03, kc=0.012),
    ],
    "set": {"neck": {"r": [0.05, 0.05, 0.052], "pat": "agouti"}, "throat": {"r": [0.04, 0.03, 0.038]}, "skull": {"pat": "agouti"},
            # (2026-12-19 motion review: the thigh's mass on the BODY, raised and smaller -- the template thigh reached
            #  to 2 cm off the ground, a ball hanging below the paws that hid the hind legs)
            "thigh": {"pat": "agouti", "bone": "body", "c": [-0.0764, 0.13, 0.041], "r": [0.06, 0.06, 0.058]},
            "ear": {"rim": 0.002, "rimColor": "@earRim"},
            "noseTip": {"r": [0.009, 0.011, 0.014]}},
}
cols = {"body": "#7c7062", "front": "#80705e", "head": "#827060", "cheek": "#94806a", "belly": "#b8a890", "muzzle": "#8e765e", "pad": "#a08a72",
        "chin": "#c4b29a", "nose": "#141010", "tooth": "#e8dcc0", "ear": "#7a6656", "earIn": "#a08878", "earRim": "#3a302a", "leg": "#6e6052",
        "foot": "#4a3e34", "hand": "#3a302a", "claw": "#1a1614", "lid": "#1a1210", "eye": "#060404", "whisker": "#1e1a18",
        "tail": "#6a5e52", "mouth": "#2a1e1a", "rust": "#8e6a4e"}
def extra(J, R, eyes):
    N = P["N"]
    out = [
        # the RUSTY face and neck
        paint("rustNeck", [0.15, 0.2, 0], [0.06, 0.05, 0.065], "@rust", 0.02, bone="neck"),
        paint("rustFace", [0.21, 0.18, 0], [0.05, 0.04, 0.05], "@rust", 0.015, bone="head"),
    ]
    # THE SMILE: the mouth line from under the nose back and UP to plump corners -- dark paints cut right across the
    # face (z 0: both sides at once) where the lip meets the muzzle
    sm = lambda t: [N[0] - 0.004 - 0.03 * t, N[1] - 0.022 + 0.009 * t ** 1.5]
    for i in range(10):
        t = i / 9; p, q = sm(max(0, t - 0.05)), sm(min(1, t + 0.05))
        ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) + 180          # (along the line, so the dabs join smoothly)
        out.append(paint(f"smile{i}", sm(t) + [0], [0.005, 0.0024, 0.055], "@mouth", 0.0012, bone="head", rot=[0, 0, ang]))
    out.append(ell("smileCheek", [N[0] - 0.036, N[1] - 0.008, 0.021], [0.011, 0.01, 0.009], "@pad", k=0.005, kc=0.002, bone="head", mirror=True))
    out.append(ell("nosePad", [N[0] + 0.009, N[1] + 0.002, 0], [0.008, 0.01, 0.014], "@nose", k=0.003, kc=0.001, bone="head", wet=0.2))
    # the HAUNCHES: the folded thigh bulging on the flank over the long foot, and the heel behind
    Hh, Q = J["legHLu"], J["footHL"]
    # (2026-12-19 motion review: the haunch on the BODY, not the thigh bone -- turned with the short thigh through the
    #  stride it swung down below the belly as a ball; the rump's mass stays put and the legs move under it)
    #  (and raised 3 cm, smaller: its bottom had sat at the paws' level)
    out += [ell("haunch", [Hh[0] + 0.015, Hh[1] - 0.01, 0.08], [0.07, 0.055, 0.035], "@body", k=0.03, mirror=True, rot=[0, 0, 30], pat="agouti"),
            ell("heel", [Q[0] - 0.005, 0.025, Q[2]], [0.034, 0.024, 0.02], "@leg", k=0.012, bone="footHL", mirror=True)]
    return out
coats = [{"name": "grey-brown"}, {"name": "grey-brown"},
         {"name": "darker (mainland)", "body": "#5e544a", "front": "#625648", "head": "#6e5a46", "rust": "#7e5a3e", "tail": "#544a40"},
         {"name": "joey", "scale": 0.45}]
about = ("a QUOKKA (2026-12-19, code/tools/creaturegen/rework/mammalsB/quokka.py, slib.py's quadruped template): 48 cm, a small round "
         "wallaby hunched on all fours, the round rump high over long flat hind feet, the short forearms reaching the ground; it "
         "hops on its hind feet together; a round face with a short blunt muzzle, a black nose, the mouth's corners turned up in "
         "the 'smile' with plump cheeks; short rounded dark-rimmed ears, small dark eyes; coarse grizzled grey-brown fur, rusty "
         "round face and neck, paler beneath; a short tapering tail (27 cm) trailing behind. Coats: grey-brown, darker, joey")
build_quad("quokka", P, cols, extra, about, coats=coats,
           extra={"shy": 3, "hop": {"period": 0.36, "h": 0.06, "sync": True},
                  "gaits": {"walk": {"offsets": [0, 0.3, 3.1416, 3.1416], "stride": 0.045, "lift": 0.035, "bob": 0.0},
                            "run": {"offsets": [0, 0.1, 3.1416, 3.1416], "stride": 0.1, "lift": 0.06, "bob": 0.0}}},
           mesh={"tris": [5400, 1500], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("quokka")
if "--shot" in sys.argv: render("quokka")
