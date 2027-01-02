# amphibia.py (2027-01-01) [toad newt] -- the toad from the common frog, the newt from the fire salamander: the same rigs and ways of going
import sys, os, random, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "sea2")]
from sl import F
from l5lib import *


@sp("others/toad", "others/frog")
def toad():
    d = base("others/frog"); rng = random.Random(3)
    drop(d, "^pf_(stripe|bands|flankBars)", "^ridge$", "^lidLine$", "^mask$", "^web$")
    # a heavy squat body, wide and low, a short broad head, short thick hind legs
    grow(d, "trunk", 1, 1.12, 1.3); grow(d, "belly", 1, 1.15, 1.35); grow(d, "flank", 1, 1.1, 1.45); grow(d, "hump", 1.1, .8, 1.25); grow(d, "head", .86, .98, 1.08); grow(d, "throat", .88, 1.05, 1.12); grow(d, "snout", .7, 1.05, 1.08); move(d, "snout", -.0045, 0, 0); grow(d, "eyeBump", .85, .9, .9)
    for id, f in (("thigh", 1.12), ("shank", 1.1), ("tarsus", 1.1), ("arm", 1.15)):
        for p in shape(d, id)["pts"]: p[3] *= f
    foot = [-.019, .0035, .036]
    for s in shapes(d):
        if re.match(r"^toe\d", s["id"]): s["b"] = [foot[i] + (s["b"][i] - foot[i]) * .74 for i in range(3)]; s["ra"] *= 1.15; s["rb"] *= 1.2
        s.pop("pat", None)
    for q in [{"id": "parotoid", "type": "ell", "bone": "head", "c": [.005, .0445, .0165], "r": [.0125, .0054, .0062], "rot": [0, 16, 10], "k": .0025, "color": "@gland", "mirror": True}, {"id": "browBar", "type": "ell", "bone": "head", "c": [.026, .0498, .0105], "r": [.0075, .0017, .0045], "k": .002, "color": "@back", "mirror": True}]: add(d, q)
    # the WARTS over back, flanks and thighs, each a dome half sunk in the trunk's own ellipsoid
    t = shape(d, "trunk"); a = math.radians(t["rot"][2])
    for i in range(110):
        az, el = rng.uniform(-170, 170), rng.uniform(-4, 82); u = [math.cos(math.radians(el)) * math.cos(math.radians(az)), math.sin(math.radians(el)), abs(math.cos(math.radians(el)) * math.sin(math.radians(az)))]
        q = [u[j] * t["r"][j] * 1.0 for j in range(3)]; c = [t["c"][0] + q[0] * math.cos(a) - q[1] * math.sin(a), t["c"][1] + q[0] * math.sin(a) + q[1] * math.cos(a) + .0012, q[2]]
        if c[0] > .012: continue
        r = rng.uniform(.0008, .0018); add(d, {"id": f"wart{i}", "type": "ell", "c": [round(v, 5) for v in c], "r": [r, r * .9, r], "k": .0005, "color": "@wart" if i % 3 else "@back", "mirror": True})
    for i in range(7):
        u = i / 6; add(d, {"id": f"lwart{i}", "type": "ell", "bone": "thighL", "c": [-.034 + .027 * u, .0285 - .011 * u, .0135 + .0165 * u], "r": [.0016] * 3, "k": .0009, "color": "@wart", "mirror": True})
    over(d, "pf_midline2", color="@midline")
    d["params"] = {"pupilBar": True, "pupilSlit": False, "midline": False, "spots": False, "tympS": .55}
    for p in shape(d, "mouth")["pts"]: p[0] -= .0045
    e = d["sculpt"]["eyes"]; e.update(pupil="bar", r=.0044, at=[.028, .0452, .0185]); d["sculpt"]["mesh"] = {"cell": .0009, "tris": [13000, 2400], "focus": {"head": 2}}
    recolor(d, back="#7c6242", side="#8a7250", belly="#cfc0a0", tymp="#6e5638", gland="#a07c52", wart="#a08058", mouth="#2e2216", web="#7c6242", eye="#c8642a", eyeDark="#4a2410", midline="#e8d86a", limb="#7c6242", leg="#7c6242", toe="#8a7250")
    d["coats"] = [{"name": "common toad, brown"}, {"name": "common toad, brown"}, {"name": "olive", "back": "#66643c", "side": "#7a7850", "gland": "#76704a", "wart": "#8e8a5c", "limb": "#66643c", "leg": "#66643c"}, {"name": "rust-red", "back": "#8a4e2e", "side": "#9a6444", "gland": "#96583a", "wart": "#b07650"},
                  {"name": "natterjack", "scale": .75, "params": {"midline": True}, "back": "#7a7a50", "side": "#94906a", "gland": "#a06a44", "wart": "#a8623e", "eye": "#b8c04a"}]
    d["flags"] = {**d["flags"], "shy": 1, "hopLift": {"period": 1.0, "h": .035, "phase": 3.1416}, "shore": False}
    d["_about"] = ("THE COMMON TOAD, Bufo bufo (2027-01-01, " + BY + "): the frog's sculpt made SQUAT AND HEAVY, 9 cm, with what sets a toad apart -- a dry skin covered in WARTS, a long POISON GLAND swelling behind each eye, a COPPER-RED EYE with a lying slit, short hind legs without webs to speak of: it walks and makes small hops, "
                   "never leaps. It sits all day under a stone, hunts slugs and beetles by night for thirty years in the same garden, and crosses roads in thousands on the first mild nights of March to the pond it was spawned in. Coats: brown, olive, rust-red, the natterjack (a yellow line down the back).")
    return resized(d, 1.06)


@sp("others/newt", "others/fire-salamander")
def newt():
    d = base("others/fire-salamander"); rng = random.Random(12); K = .74
    drop(d, "^pz", "^costal", "^parotoid")
    for s in shapes(d):                                    # (a slim body, a narrow head, thin legs with long fingers)
        reg = s["id"]
        if re.match(r"^(trunk|neck|pelvis|shoulders|tailRoot)", reg): s["r"][2] *= .84; s["c"][2] *= .84
        if reg in ("headM", "snout", "cheek", "throat"): s["r"][2] *= .86; s["c"][2] *= .86
        if re.match(r"^(finger|toe)\d", reg) and "b" in s: s["b"] = [s["a"][i] + (s["b"][i] - s["a"][i]) * 1.35 for i in range(3)]
        if reg == "tail": s["pts"] = [[p[0], p[1], p[2], p[3] * .72, 1.5] for p in s["pts"]]
    over(d, "belly", r=[.037, .0062, .0088])
    d["sculpt"]["eyes"]["at"][2] *= .88; d["sculpt"]["eyes"]["r"] *= .85
    bone = lambda x: "chest" if x > .01 else "body" if x > -.04 else "caud1" if x > -.062 else "caud2" if x > -.084 else "caud3" if x > -.106 else "caud4"
    tail = lambda x: (.0108 - (-.036 - x) * .085, .0074 * .72 * 1.5 * max(0, (x + .1345) / .0985) ** .7)        # (its middle line and half height)
    up = [[x, tail(x)[0] + tail(x)[1] * .7, 0] for x in (-.046, -.066, -.086, -.106, -.13)]; rim = [(-.132, .0025), (-.118, .008), (-.1, .0088), (-.08, .0082), (-.062, .0062), (-.05, .0012)]
    for s in F(up + [[x, tail(x)[0] + tail(x)[1] + h, 0] for x, h in rim], "@crest", "tailFin", bone=bone, r=.00035): add(d, s)
    lo = [[x, tail(x)[0] - tail(x)[1] * .7, 0] for x in (-.05, -.07, -.09, -.11, -.13)]
    for s in F(lo + [[x, max(.0006, tail(x)[0] - tail(x)[1] - h), 0] for x, h in ((-.131, .001), (-.116, .004), (-.096, .004), (-.076, .0035), (-.056, .001))], "@crestLow", "tailKeel", bone=bone, r=.00035): add(d, s)
    # the cock's wedding dress: a high jagged crest from the nape to the hips, a gap, then the tail's own fin
    top = lambda x: .0204 - max(0, x - .03) * .2; J = []
    for i in range(13): x = .037 - .0058 * i; h = .0085 * math.sin(math.pi * min(1, (i + 1.5) / 9) * .5) * (1 if i < 11 else .6); J += [[x, top(x) + h * .5, 0], [x - .0026, top(x) + h, 0]]
    cr = F([[x, top(x) - .0018, 0] for x in (-.037, -.02, 0, .02, .04)] + J, "@crest", "crest", bone=bone, r=.00035, smooth=0)
    for s in cr: add(d, {**s, "when": "crest"})
    spot = lambda id, c, r, col, **kw: add(d, {"id": id, "type": "ell", "op": "paint", "bone": bone(c[0]) if "bone" not in kw else kw.pop("bone"), "c": [round(v, 5) for v in c], "r": r, "k": .0002, "kc": .0005, "color": col, **kw})
    for i in range(30):
        x = .034 - .0023 * i; r = rng.uniform(.0011, .0019); spot(f"back{i}", [x, rng.uniform(.0125, .0185), .0075], [r, r, .004], "@spot", mirror=True)
    for i in range(20): x = .035 - .0035 * i; r = rng.uniform(.0014, .0026); spot(f"belly{i}", [x, .0045, rng.uniform(-.005, .005)], [r, .003, r * .8], "@spot")
    for i in range(34): x = .05 - .0026 * i; spot(f"fleck{i}", [x, rng.uniform(.0082, .0115), .0085], [.00045, .00045, .004], "@fleck", mirror=True)
    for i in range(5): x = -.07 - .011 * i; spot(f"silver{i}", [x, tail(x)[0], 0], [.0075, .0013, .01], "@silver", when="crest")
    d["params"] = {"crest": True}
    d["colors"] = {"back": "#3a322a", "head": "#3a322a", "limb": "#40372d", "belly": "#f08a1c", "mouth": "#120e0a", "jaw": "#120e0a", "eye": "#c8a23a", "eyeDark": "#0c0a08", "crest": "#3e362c", "crestLow": "#7a5a34", "spot": "#14110e", "fleck": "#e4e0d4", "silver": "#a8b8c4"}
    d["coats"] = [{"name": "great crested newt, cock"}, {"name": "great crested newt, cock"}, {"name": "great crested newt, hen", "params": {"crest": False}, "back": "#443a2e", "crest": "#4a4032"},
                  {"name": "alpine newt", "scale": .68, "params": {"crest": False}, "back": "#3e5470", "head": "#3e5470", "limb": "#46586e", "crest": "#4a5e78", "belly": "#f26a1c", "spot": "#22303e"}, {"name": "smooth newt", "scale": .62, "back": "#8a7448", "head": "#8a7448", "limb": "#8a7448", "crest": "#9a8450", "belly": "#f0a040", "spot": "#3a2e1c"}]
    d["_about"] = ("THE GREAT CRESTED NEWT, Triturus cristatus (2027-01-01, " + BY + "), the cock in his spring dress, 14 cm: from the fire salamander's sculpt, slimmer, with a tail FLATTENED TO AN OAR between an upper and a lower fin, a HIGH JAGGED CREST down the back that breaks off at the hips, a silver streak along the tail, skin dark and warty with white "
                   "specks, the belly ORANGE blotched with black. From March to June it dances before the hens in ponds without fish; the rest of the year it lies on land under logs, crest shrunk away. Coats: cock, hen (no crest), alpine newt (blue-grey, belly plain), smooth newt.")
    return resized(d, K)


if __name__ == "__main__": main()
