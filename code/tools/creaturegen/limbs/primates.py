#!/usr/bin/env python3
"""primates.py [NAME...] -- A MONKEY'S LIMBS AS LIMBS (2026-12-31). They were made of stiff pieces, each on one bone: an upper arm, a
forearm, and on the hand a short stub of wrist that stayed upright however the arm leaned over it -- a step at every wrist and
ankle, a pinch behind every knee. Here each limb is ONE `sweep` (bodyspec.js) from the shoulder or the hip into the hand or the
foot, riding all three bones, its joints eased: the forearm's and the calf's muscle, a narrow wrist, the ankle running into the
heel. Reads the pieces it replaces (and does nothing to a species that has none left: safe to run again)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, ".."))
from creaturefold import read, write, CREATURES   # noqa: E402

NAMES = ["aye-aye", "baboon", "bald-uakari", "capuchin", "colobus", "gelada", "golden-lion-tamarin", "guenon", "macaque", "mandrill",
         "proboscis-monkey", "spider-monkey"]
r4 = lambda v: [round(x, 4) for x in v]
mix = lambda a, b, t: [u + (w - u) * t for u, w in zip(a, b)]


def upper(s):
    """an upper piece's line, body end first: a tube's own points, an ellipsoid's axis with its girth"""
    if s["type"] == "tube": return [list(p) for p in s["pts"]]
    if s["type"] == "cone": return [[*s["a"], s["ra"]], [*mix(s["a"], s["b"], .5), (s["ra"] + s["rb"]) / 2]]
    (x, y, z), (rx, ry, rz) = s["c"], s["r"]
    g = (rx + rz) / 2
    return [[x, y + ry * .7, z, g * .82], [x, y + ry * .1, z, g], [x, y - ry * .55, z, g * .78]]


def limb(name, up, low, stub, end, bones, belly):
    """up, low, stub: the pieces down to the hand or foot `end` (an ellipsoid); belly: how much the muscle below the joint stands out"""
    top, knee, foot = upper(up), [*low["a"], low["ra"]], low["b"]
    top = [p for p in top if p[1] > knee[1] + (top[0][1] - knee[1]) * .12]            # (the joint itself: once, below)
    thin = (low["rb"] + stub["rb"]) / 2 * .92
    at = lambda t, r: [*mix(low["a"], foot, t), r]
    last = [end["c"][0] - end["r"][0] * (.45 if "FL" in bones[0] else .62), end["c"][1] + end["r"][1] * .25, stub["b"][2], thin * .98]
    q = {"id": name, "type": "sweep", "bones": bones, "bone": bones[0], "color": up["color"], "k": up["k"], "mirror": True, "thin": 0, "blend": 1.15,
         "pts": [r4(p) for p in [*top, [*knee[:3], knee[3] * 1.0], at(.24, low["ra"] * belly), at(.62, (low["ra"] + thin) / 2), at(.95, thin), last]]}
    for f in ("pat", "hair"):
        if f in up: q[f] = up[f]
    if low["color"] != up["color"]:
        L = [sum((u - w) ** 2 for u, w in zip(a[:3], b[:3])) ** .5 for a, b in zip(q["pts"], q["pts"][1:])]
        q["bands"] = [[round(sum(L[:len(top)]) / sum(L), 3), 1, low["color"]]]; q["bandEdge"] = round(low["ra"], 4)
    return q


def limbs(d):
    S = d["sculpt"]["shape"]; by = {s.get("id"): s for s in S}
    if not {"arm", "forearm", "wrist", "palm", "thigh", "shank", "ankle", "sole"} <= set(by): return False
    new = [limb("arm", by["arm"], by["forearm"], by["wrist"], by["palm"], ["legFLu", "legFLl", "footFL"], 1.06),
           limb("thigh", by["thigh"], by["shank"], by["ankle"], by["sole"], ["legHLu", "legHLl", "footHL"], 1.08)]
    at = min(S.index(by["arm"]), S.index(by["thigh"]))
    S[:] = [s for s in S if s.get("id") not in ("arm", "forearm", "wrist", "thigh", "shank", "ankle")]
    S[at:at] = new
    return True


if __name__ == "__main__":
    for n in sys.argv[1:] or NAMES:
        f = os.path.join(CREATURES, "mammals", n + ".json"); d = read(f)
        made = limbs(d); d.setdefault("upright", {"deg": 52, "fold": .3})   # (they sit up: skeleton.js UPRIGHT)
        write(f, d); print(n, "limbs made" if made else "has none of the old pieces")
