# marine.py (2027-01-01) [elephant-seal dugong leatherback-turtle flying-fox]: three great sea beasts and the big fruit bat, on their kin's
# "parts" rigs (the seal, the manatee, the sea turtle, the bat), reshaped in the kin's own metres and brought to size at the end
from l5lib import *
import random, re


def only(d, **p):
    """the shapes as they stand for these params: `when` wrappers opened or left out, `pat` lists settled"""
    out = []
    for s in d["sculpt"]["shape"]:
        if "v" in s and "when" in s:
            if not p.get(s["when"]): continue
            s = s["v"]
        if isinstance(s.get("pat"), list): s["pat"] = next((q["v"] for q in s["pat"] if p.get(q.get("when"))), None)
        out.append({k: v for k, v in s.items() if v is not None})
    d["sculpt"]["shape"] = out; d.pop("params", None)


@sp("sea/elephant-seal", "sea/seal")
def elephant_seal():
    d = base("sea/seal"); only(d, greyseal=True); d["flags"] = {"fly": {"alt": [.5, 3], "speed": [.8, 2], "hz": .7}}
    for s in shapes(d): s.pop("pat", None)
    # a hill of blubber: the fore half swollen, the neck as thick as the chest, the flippers set out and down with it
    fat = lambda x: 1 + .36 * max(0, min(1, (x + .45) / .5)) * max(.55, min(1, (1.0 - x) / .5))
    for i in range(5): s = shape(d, f"trunk{i}"); s["pts"] = [[p[0], p[1], p[2], p[3] * fat(p[0])] for p in s["pts"]]
    grow(d, "belly", 1.05, 1.4, 1.35); grow(d, "belly2", 1.05, 1.25, 1.2)
    out = lambda p: [p[0], p[1] - .03, p[2] + .05]
    for s in shapes(d):
        if s["id"] == "arm" or re.match(r"ffl\d|fclaw", s["id"]): map_shape(s, out)
    for p in d["parts"]:
        if p["id"] in ("fflipL", "fflipR"): p["pos"][1] -= .03; p["pos"][2] += .05 if p["id"][-1] == "L" else -.05
    drop(d, "^noseGp$", "^nostrilG$", "^noseG$")
    grow(d, "cranium", 1.02, 1.12, 1.15); grow(d, "cheek", 1.1, 1.2, 1.15)
    # the TRUNK: an inflated, creased snout that overhangs the mouth, the nostrils at its drooping end
    add(d, {"id": "trunkNose", "type": "tube", "bone": "head", "pts": [[.72, .062, 0, .062], [.8, .066, 0, .066], [.875, .052, 0, .064], [.93, .012, 0, .057], [.952, -.045, 0, .05], [.945, -.095, 0, .043]], "k": .03, "color": "@back", "wet": .07})
    for i, (x, y, a) in enumerate(((.825, .068, -8), (.885, .05, -28), (.932, .01, -52), (.95, -.04, -80))): add(d, {"id": f"crease{i}", "type": "ell", "bone": "head", "op": "sub", "c": [x + .055 * math.cos(math.radians(a + 90)), y + .055 * math.sin(math.radians(a + 90)), 0], "r": [.006, .016, .06], "rot": [0, 0, a], "k": .014, "color": "@back"})
    add(d, {"id": "nostril", "type": "sphere", "bone": "head", "op": "sub", "c": [.952, -.135, .019], "r": .0125, "k": .004, "color": "@nose", "mirror": True})
    # the CHEST SHIELD: thick, pink-scarred, creased hide where bulls strike one another
    add(d, paint("shield", [.56, -.13, 0], [.2, .13, .26], "@shield", .07)); rng = random.Random(4)
    for i in range(14):
        x, a = rng.uniform(.4, .68), rng.uniform(-75, 30); r = .17 * fat(x); c = [x, -.02 + r * math.sin(math.radians(a)), r * math.cos(math.radians(a))]
        add(d, {"id": f"scar{i}", "type": "ell", "op": "paint", "c": c, "r": [.035, .006, .05], "rot": [0, 0, rng.uniform(40, 130)], "kc": .006, "color": "@scar", **({} if i % 3 else {"mirror": True}), "bone": "neck"})
    recolor(d, back="#6a5a4c", shield="#8a6a5c", scar="#b08a7c", nosepad="#4a3e38", whisker="#3a322c")
    d["sculpt"]["shade"] = {"on": "@back", "back": .92, "belly": 1.1}; d["sculpt"]["mottle"] = {"amount": .2}
    d["coats"] = [{"name": "bull, brown"}, {"name": "bull, brown"}, {"name": "bull, slate", "back": "#5a5854", "shield": "#7c6a62"}, {"name": "bull in moult, tan", "back": "#96805f", "shield": "#a08068", "scar": "#c4a08c"}]
    d["_about"] = ("THE SOUTHERN ELEPHANT SEAL, Mirounga leonina (2027-01-01, " + BY + "), a BULL of 4.7 m and some three tonnes, the largest seal there is: the grey seal's sculpt at 2.55, the fore body a hill of blubber, and on the face the TRUNK -- an inflatable, creased snout that overhangs the mouth and makes the roar with which it holds a beach. Chest and neck are a shield of "
                   "scarred hide, for bulls rear up and hack at each other's necks for the harem. The cow, a fifth of its weight, has no trunk. It dives over a mile deep for squid, two hours on one breath. Hauls out on South Georgia, Kerguelen and the coast of Patagonia; its northern cousin on California's beaches.")
    return resized(d, 2.55)


@sp("sea/dugong", "sea/manatee")
def dugong():
    d = base("sea/manatee"); d["flags"]["fly"]["speed"] = [.5, 1.1]
    drop(d, r"^nail\d", "^paddle$", r"^scar\d", "^algae$")
    for i in range(3): grow(d, f"flank{i}", 1, .88, .86)
    # the tail a whale's: two pointed FLUKES, from the great sea cow's file
    for s in shapes(load("sea/steller-sea-cow")):
        if s["id"].startswith("fluke"): add(d, map_shape(s, lambda p: [p[0] / 3, p[1] / 3, p[2] / 3 * 1.05], 1 / 3))
    # the snout bent straight down: a broad bristled disc that ploughs the sea floor, the nostrils on top, the mouth beneath
    over(d, "muzzle", c=[1.255, -.15, 0], r=[.135, .15, .15], rot=[0, 0, -52]); over(d, "lipPad", c=[1.3, -.235, .07], r=[.075, .115, .088], rot=[0, 0, -62]); over(d, "lipSplit", c=[1.335, -.3, 0], r=[.05, .07, .008], rot=[0, 0, -62])
    over(d, "lowerLip", c=[1.17, -.285, 0], r=[.06, .035, .06]); over(d, "chinFold", c=[1.07, -.24, 0]); over(d, "nostril", c=[1.352, -.032, .035])
    over(d, "bristles", at=[1.345, -.265, .08], dir=[.45, -.8, .4], normal=[.5, -.75, .43], len=[.014, .02]); over(d, "chinBristles", at=[1.18, -.305, .035])
    add(d, {"id": "tusk", "type": "horn", "bone": "head", "mirror": True, "pts": [[1.235, -.25, .09, .012], [1.25, -.3, .102, .011], [1.262, -.335, .108, .006], [1.266, -.345, .109, 0]], "color": "@tusk", "fair": {"r": .004}})
    recolor(d, skin="#857a6c", lipC="#90826f", tusk="#e6dcc0", nail=None, scar=None, algae=None)
    d["sculpt"]["shade"].update(back="#74695c", belly="#b0a492"); d["sculpt"]["mottle"] = {"amount": .1}
    d["coats"] = [{"name": "grey-brown"}, {"name": "grey-brown"}, {"name": "slate", "skin": "#6c6c6a", "lipC": "#787674"}, {"name": "calf, pale cream", "skin": "#b8a68a", "lipC": "#c0ae94", "scale": .5}]
    d["_about"] = ("THE DUGONG, Dugong dugon (2027-01-01, " + BY + "), the sea cow of the Indian Ocean and the western Pacific, 2.8 m: from the manatee's sculpt, slimmer and smooth, its TAIL A WHALE'S with two pointed flukes where the manatee has a round paddle, no nails on the flippers, and the SNOUT BENT STRAIGHT DOWN into a bristled disc with which it roots up seagrass, leaving long furrows; a bull "
                   "shows the tips of two short TUSKS. Strictly of the sea, and the only plant-eating mammal that is. Sailors' mermaid of the Red Sea and Ceylon; its skin may have covered the Ark of Scripture.")
    return resized(d, .93)


@sp("sea/leatherback-turtle", "sea/sea-turtle")
def leatherback():
    d = base("sea/sea-turtle"); d["flags"]["shy"] = 5
    drop(d, r"^ray\d", "^ring$", "^vx", "^vside$", r"^cs\d", "^ms$", r"^marg", "^chinStripe$", "^throatStripe$", "^flipperClaw$", "^hook$", "^ear$", *(i for i in ids(d, "^stripe")))
    # the shell no shell of plates but a leathern barrel drawn to a point behind, seven ridges running the length of it
    R = {p["id"]: p for p in d["parts"]}; R["neck"]["pos"][0] = .292; R["head"]["pos"][0] = .083      # (joints inside the neck and the skull; the body's own scale reaches them)
    HX, HZ, Y0 = .56, .36, .105
    half = lambda x: HZ * math.sqrt(max(0, 1 - (x / HX) ** 2)) if x > -.12 else HZ * .976 * ((x + .8) / .68) ** .8 if x > -.8 else 0
    top = lambda x: .19 * math.sqrt(max(0, 1 - (x / HX) ** 2)) if x > -.12 else .1856 * ((x + .8) / .68) ** .75 if x > -.8 else 0
    ss = [HX - .012 - (HX + .76) * i / 30 for i in range(31)]
    drop(d, "^dome$"); d["sculpt"]["shape"][:0] = [{"id": f"shell{i}", "type": "ell", "color": "@shell", "k": .035, "c": [x, Y0, 0], "r": [rx, max(.02, top(x) * 1.0), max(.02, half(x) * 1.0)]} for i, (x, rx) in enumerate(((.16, .4), (-.05, .5), (-.25, .4), (-.42, .3), (-.57, .2), (-.69, .1)))]
    for i, f in enumerate((0, .36, .68, .95)):
        pts = [[x, Y0 + top(x) * math.sqrt(max(0, 1 - f * f)) + .001, half(x) * f, .008 + .013 * min(1, 6 * (i_ / 30) * (1 - i_ / 30))] for i_, x in enumerate(ss)]
        add(d, {"id": f"ridge{i}", "type": "tube", "color": "@ridge", "k": .012, "kc": .006, "pts": pts[1:-1], **({"mirror": True} if f else {})})
    over(d, "plastronRim", r=[.54, .0144, .34], c=[-.02, .0925, 0])
    # the fore-flippers clawless and enormous: together wider than the animal is long
    long = lambda p: [.23 + (p[0] - .23) * 1.25, p[1], .22 + (p[2] - .22) * 1.42]
    map_shape(shape(d, "flipper"), long)
    grow(d, "neck", 1, 1, 1); grow(d, "head", 1.02, 1.12, 1.2); grow(d, "snout", .8, 1.15, 1.25); grow(d, "jaw", 1, 1.1, 1.1); grow(d, "beak", .85, 1.1, 1.2); over(d, "beak", color="@skin")
    b = shape(d, "beak")["c"]
    add(d, {"id": "cusp", "type": "horn", "bone": "head", "mirror": True, "pts": [[b[0] + .03, b[1] + .01, .016, .009], [b[0] + .034, b[1] - .012, .017, .007], [b[0] + .033, b[1] - .03, .017, 0]], "color": "@spot", "fair": {"r": .003}})
    sk = shape(d, "head")["c"]; add(d, {"id": "crownSpot", "type": "ell", "op": "paint", "bone": "head", "c": [sk[0] - .01, sk[1] + .09, 0], "r": [.04, .03, .024], "kc": .01, "color": "@pink"})
    # the white flecks, thickest low on the sides
    rng = random.Random(8)
    for i in range(70):
        x, a = rng.uniform(-.6, .46), math.radians(90 * rng.random() ** 1.4); c = [x, Y0 + top(x) * math.sin(a), half(x) * math.cos(a)]
        add(d, {"id": f"fleck{i}", "type": "sphere", "op": "paint", "c": c, "r": rng.uniform(.008, .014), "kc": .008, "color": "@spot", "mirror": True})
    for i in range(16): add(d, {"id": f"nfleck{i}", "type": "sphere", "op": "paint", "bone": "neck" if i % 2 else "head", "c": [rng.uniform(.38, .5) if i % 2 else rng.uniform(.53, .66), rng.uniform(.17, .29), .085], "r": rng.uniform(.007, .012), "kc": .004, "color": "@spot", "mirror": True})
    recolor(d, shell="#23262c", ridge="#30343c", skin="#1e2126", plastron="#b8aeb0", spot="#b4b8ba", pink="#a87a7c", chin="#3a3e46", beak="#15171a", seam=None, streak=None, shell2=None, yellow=None, red=None, claw=None)
    d["sculpt"]["mesh"] = {"cell": .0095, "tris": [18000, 3600], "focus": {"head": 2}}
    d["coats"] = [{"name": "blue-black"}, {"name": "blue-black"}, {"name": "slate, many flecks", "shell": "#343a42", "ridge": "#434a54", "skin": "#2c3138", "spot": "#e6e8e8"}]
    d["_about"] = ("THE LEATHERBACK, Dermochelys coriacea (2027-01-01, " + BY + "), the largest living turtle, here 2.1 m from snout to shell's tip and some 450 kg: NO PLATES on its shell but a black leathern skin over a mosaic of tiny bones, drawn out to a POINT behind, with SEVEN RIDGES running its length; clawless FORE-FLIPPERS that together span more than it is long; white flecks, a pink spot on the crown and "
                   "two tooth-like cusps in the upper jaw. It swims every ocean, warm-blooded by its bulk, from the tropics to Norway and Newfoundland, after nothing but jellyfish, and comes ashore at night to lay. On the sea turtle's rig, at 1.62.")
    return resized(d, 1.62)


@sp("mammals/flying-fox", "mammals/bat")
def flying_fox():
    d = base("mammals/bat"); d["flags"]["fly"] = {"alt": [6, 16], "speed": [4, 7], "hz": 2.2}
    for p in d["parts"]:
        if (p.get("anim") or {}).get("wing"): p["anim"]["speed"] = 2.2; p["anim"]["deg"] *= .85
    # a fox's head on the bat: long muzzle, great eyes, plain little ears; no tail and hardly a skin between the legs
    drop(d, "^uropat$"); ear_fin(d, .8, .62, .7)
    over(d, "snout", b=[.1005, .3385, 0], ra=.0112, rb=.0062); over(d, "nose", c=[.1066, .3385, 0], r=[.004, .0045, .005]); over(d, "jaw", c=[.084, .3325, 0], r=[.0175, .0042, .0062]); grow(d, "cheek", 1.1, .95, .95)
    add(d, {"id": "nostril", "type": "sphere", "bone": "head", "op": "sub", "c": [.1068, .3393, .0026], "r": .0013, "k": .0006, "color": "@nose", "mirror": True}); add(d, {"id": "mouth", "type": "tube", "bone": "head", "op": "sub", "pts": [[.1055, .3345, .001, .0007], [.096, .3345, .0062, .0007], [.083, .3348, .0092, .0006]], "k": .0008, "color": "@nose", "mirror": True})
    e = d["sculpt"]["eyes"]; e["r"] = .0042; e["at"][2] = .0125
    for i, f in (("torso", (1.06, 1.1, 1.06)), ("ruff", (1.15, 1.2, 1.15)), ("chest", (1, 1.15, 1.05))): grow(d, i, *f); over(d, i, hair=.8)
    over(d, "ruff", color="@mantle"); add(d, {"id": "mantle", "type": "ell", "op": "paint", "c": [.046, .345, 0], "r": [.026, .03, .04], "kc": .008, "color": "@mantle"})
    recolor(d, body="#2c221c", front="#74482a", belly="#4a3222", mantle="#94602f", head="#3a2a20", muzzle="#332520", ear="#1e1816", earIn="#3a2c28", mem="#2e2624", bone="#1c1614", eye="#a8622a", foot="#1a1412")
    for p in d["parts"]:
        if p["id"][0] == "w": p["color"] = 0x1c1614
    d["_about"] = ("THE INDIAN FLYING FOX, Pteropus medius (2027-01-01, " + BY + "), one of the largest bats, 1.2 m across the wings: the bat's sculpt and folding wings at 2.15, with a FOX'S FACE -- long muzzle, large eyes that see well by dusk, small plain ears, for it finds its way by sight and smell and not by echo -- a RUFOUS-GOLD MANTLE over dark fur, NO TAIL and hardly a skin between the legs. Hangs by the hundred "
                   "in banyans and temple trees, noisy by day, and streams out at sunset for figs and mangoes, whose seeds and pollen it carries. From the Maldives and India to Burma.")
    return resized(d, 2.15)


if __name__ == "__main__": main()
