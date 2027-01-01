#!/usr/bin/env python3
"""platypus.py -- THE PLATYPUS' LEGS (2026-12-31), over what rework/small/platypus.py left: it stood out on four thin bent stilts with
a pinched ankle, its feet as far from the flank again as the body is wide. A platypus lies between its feet: the limbs are short
and stout, hidden in the fur to the elbow and the knee, the wrist as broad as the hand it runs into; the forefoot is a broad
fan of web, its nails lying on it to the edge, the hind foot smaller and turned out and back. Safe to run again."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, ".."))
from creaturefold import read, write, CREATURES   # noqa: E402

F = os.path.join(CREATURES, "mammals", "platypus.json"); d = read(F); S = d["sculpt"]["shape"]
r4 = lambda v: [round(x, 4) for x in v]
d["legs"]["front"][2], d["legs"]["hind"][2] = .206, .222          # (the feet .038 m nearer the body: .45 of these is the hip's z)
d["legs"]["radii"] = [.016, .014, .012]
FZ, HZ = .206 * .45, .222 * .45
OLD = ("limb", "lower", "hand", "web", "fclaw", "hfoot", "hclaw", "spur", "fore", "hindleg", "foreweb", "hindweb")
S[:] = [s for s in S if not s["id"].startswith(OLD)]


def sweep(i, bones, pts, k): return {"id": i, "type": "sweep", "bones": bones, "bone": bones[0], "color": "@leg", "k": k, "mirror": True, "hair": .5, "thin": 0, "blend": 1.2, "pts": [r4(p) for p in pts]}
def ell(i, bone, color, c, r, yaw, k=.004, kc=.0015): return {"id": i, "type": "ell", "bone": bone, "color": color, "c": r4(c), "r": r4(r), "rot": [0, yaw, 0], "k": k, "kc": kc, "mirror": True}


def foot(name, bone, at, yaw, long, wide, web, nails, nail):
    """a flat foot at the ankle `at`, pointing `yaw` degrees out from ahead: the hand, the web before it, the nails fanned over it"""
    a = math.radians(yaw); f, s = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))   # (ahead; to its outer side)
    P = lambda u, v, y: [at[0] + f[0] * u + s[0] * v, y, at[2] + f[1] * u + s[1] * v]
    S.append(ell(name + "Hand", bone, "@foot", P(long * .42, 0, .0075), [long * .55, .0075, wide * .62], -yaw, .008, .003))
    S.append(ell(name + "Web", bone, "@web", P(long * .95, 0, .0035), [long * web, .0032, wide], -yaw))
    for i in range(nails):
        t = (i - (nails - 1) / 2) / ((nails - 1) / 2); turn = a + t * .5; g = (math.cos(turn), math.sin(turn)); b = P(long * (.92 - .1 * abs(t)), t * wide * .55, .0068)
        S.append({"id": f"{name}Nail{i}", "type": "horn", "bone": bone, "color": "@claw", "mirror": True,
                  "pts": [r4([b[0] + g[0] * u * nail, y, b[2] + g[1] * u * nail, r]) for u, y, r in ((-.35, .0062, .0017), (.4, .0066, .0015), (1, .0032, 0))]})


S.append(sweep("foreleg", ["legFLu", "legFLl", "footFL"], [[.062, .046, .046, .02], [.068, .04, .072, .0175], [.071, .031, FZ, .0142], [.076, .018, FZ + .003, .0118], [.084, .009, FZ + .006, .0085]], .014))
S.append(sweep("hindleg", ["legHLu", "legHLl", "footHL"], [[-.088, .048, .05, .022], [-.095, .041, .078, .0185], [-.1, .031, HZ, .0145], [-.098, .018, HZ + .003, .0118], [-.1, .009, HZ + .006, .0085]], .014))
foot("fore", "footFL", [.079, 0, FZ + .005], 38, .024, .023, .62, 5, .0125)
foot("hind", "footHL", [-.099, 0, HZ + .005], 128, .02, .0155, .55, 5, .0105)
S.append({"id": "spur", "type": "horn", "bone": "footHL", "color": "@spur", "mirror": True, "pts": [r4([-.096, .013, HZ - .003, .002]), r4([-.1, .012, HZ - .01, .0014]), r4([-.103, .01, HZ - .015, 0])]})
write(F, d); print("platypus legs made")
