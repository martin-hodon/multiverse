# hunters.py (2027-01-01) -- seals, badgers and small cats, and the whales: rows on the nearest of their kin
from l6lib import *


def pulled(d, pat, o, f):
    """the shapes that match drawn out from the point o, each axis by f (a flipper's length, a fin's height)"""
    for i in ids(d, pat): map_shape(shape(d, i), lambda p: [o[j] + (p[j] - o[j]) * f[j] for j in range(3)] + list(p[3:]))


# ---- the sea ---------------------------------------------------------------------------------------------------------
@look("sea/seal", "leopard seal", "the leopard seal of the Antarctic pack ice, 3 m, the cow larger than the bull: a long snakelike body and a great REPTILE'S HEAD with a mouth that splits it to behind the eyes, no brow; dark grey over silver, spotted at the throat. It waits under the ice edge for penguins and eats other seals", "southamerica.sea oceania.sea", 1.72, back="#5a636c", nose="#141414", nosepad="#3a4046", silver="#cdd3d6", spot="#3a4148", whisker="#b8b4ac")
def leopard_seal(d):
    drop(d, "brows")
    for s in shapes(d):
        if s.get("pat"): s["pat"] = "mottle"
    for i in ids(d, "^trunk[123]$"): ends(d, i, .9, .86)
    ends(d, "trunk0", 1.12, 1); ends(d, "trunk1", 1.02, .9); grow(d, "cranium", 1.2, 1, 1.08); grow(d, "cheek", 1.35, 1.1, 1.15); grow(d, "chin", 1.7, 1.15, 1.35); over(d, "pad", c=[.81, -.022, .024], r=[.085, .046, .038]); grow(d, "belly", 1, .8, .85)
    e = d["sculpt"]["eyes"]; e["at"] = [.722, .062, .082]; e["r"] = .0145
    drop(d, "lip"); add(d, {"id": "gape", "type": "tube", "bone": "head", "op": "sub", "color": "@nose", "k": .004, "mirror": True, "pts": [[.895, -.055, 0, .005], [.84, -.062, .045, .005], [.75, -.058, .082, .005], [.66, -.036, .104, .004]]})
    pulled(d, "^ffl|^fclaw", [.31, -.125, .125], [1.5, 1.35, 1.35])
    paints(d, "silverT", "ell", "@silver", .03, c=[.5, -.12, 0], r=[.3, .09, .16]); paints(d, "silverH", "ell", "@silver", .012, bone="head", c=[.74, -.085, 0], r=[.16, .04, .09]); paints(d, "silverB", "ell", "@silver", .04, c=[-.05, -.16, 0], r=[.5, .07, .17])
    R = random.Random(3)
    for i in range(26): x = R.uniform(.12, .66); paints(d, f"spotT{i}", "ell", "@spot", .004, c=[x, R.uniform(-.13, -.03), .13], r=[R.uniform(.008, .016), R.uniform(.006, .012), .09], mirror=True)


@look("sea/sea-lion", "fur seal", "the fur seal of the southern shores, the bull 1.9 m: darker and smaller than the sea lion, a POINTED SNOUT, longer ears, a grizzled mane and beneath the coarse coat a wool so dense that no water reaches the skin; for that wool the sealers emptied whole coasts in the years about 1800", "southamerica.sea australia.sea africa.sea oceania.sea", .84, back="#4a4038", belly="#6a5444", flip="#1e1a17", muzzle="#8a7460", nose="#141110", nosepad="#1a1614", ear="#3a302a", whisker="#efe8d8", mane="#6a5e52")
def fur_seal(d):
    snout(d, 1.18, 1, .8); over(d, "nosepad", r=[.015, .018, .021]); grow(d, "cranium", 1, 1.02, 1); pulled(d, "^ear", [.335, .886, .062], [1.45, 1.2, 1.3])
    for i in ids(d, "^trunk[BNPT]|^nape$|^cranium$|^keel$|^belly$"): over(d, i, hair=1.0, pat="agouti")
    grow(d, "nape", 1.25, 1.15, 1.25); ends(d, "trunkN", 1.08, 1.12)
    for i, (x, y, r) in enumerate(((.2, .6, .1), (.27, .72, .09), (.22, .47, .11))): paints(d, f"maneP{i}", "ell", "@mane", .03, c=[x, y, 0], r=[r, r * 1.2, .15])


@look("sea/porpoise", "Irrawaddy dolphin", "the Irrawaddy dolphin of the rivers and muddy coasts from Bengal to Borneo, 2.3 m: a ROUND BLUNT HEAD without a beak, a neck that turns, a small blunt fin far back, paddles for flippers, slate grey; on the Irrawaddy it drives fish into the nets of men who call it by tapping the boat", "seasia.sea seasia.fresh india.sea", 1.42, skin="#76818a", pale="#a3abb0", dark="#3c444b", grey="#8a949b")
def irrawaddy(d):
    d["sculpt"]["shade"].update(back="#66717a", belly="#a3abb0"); circles(d, "trunk")
    add(d, {"id": "melon", "type": "ell", "bone": "head", "c": [.645, .012, 0], "r": [.098, .098, .088], "k": .03, "color": "@skin"}); add(d, {"id": "jawB", "type": "ell", "bone": "head", "c": [.655, -.055, 0], "r": [.082, .042, .068], "k": .03, "color": "@skin"})
    drop(d, "mouth", "lipLine", "^brow$"); stripe(d, "mouth", "@dark", [[.735, -.046, 0, .004], [.7, -.054, .05, .004], [.645, -.04, .083, .003]], .003, "head", mirror=True)
    e = d["sculpt"]["eyes"]; e["at"] = [.61, -.012, .094]; over(d, "eyeDk", c=[.61, -.012, .094]); pulled(d, "^fin$", [-.12, .11, 0], [.68, .62, 1]); move(d, "fin", -.1, -.008, 0); over(d, "fin", color="@skin"); pulled(d, "^pect$", [.42, -.083, .06], [1.55, 1.25, 1.35]); over(d, "pect", color="@skin"); over(d, "flukes", color="@skin")
    paints(d, "neckFold", "tube", "@dark", .004, pts=[[.47, .09, .03, .0025], [.455, .05, .1, .0025], [.46, -.01, .13, .002]], mirror=True)


@look("sea/dolphin", "beaked whale", "Cuvier's beaked whale, 6.5 m, of every deep sea: a cigar with a short beak and a lip line that curves up like a goose's, a small fin far back, the old bull's head WHITE and his hide crossed by the scars of other bulls' two teeth. No mammal dives deeper: three kilometres, and over two hours on one breath", "mediterranean.sea japan.sea northamerica.sea oceania.sea", 2.38, cape="#6e625a", pale="#8a7e74", dark="#2c2826", fin="#5a5049", white="#dcd8d0", scar="#b4aca2")
def beaked_whale(d):
    d["sculpt"]["shade"] = {"back": "#5c5049", "belly": "#8a7e74", "k": .13, "at": -.11, "mode": "mix", "on": "@cape", "tol": .2}
    circles(d, "trunk"); s = shape(d, "trunk"); s["pts"] = [[p[0] if p[0] < .95 else .95 + (p[0] - .95) * .66, p[1], p[2], p[3] * (1.02 + .1 * max(0, 1 - abs(p[0] + .05) / .9))] for p in s["pts"]]
    over(d, "melon", c=[.9, .05, 0], r=[.16, .1, .12]); over(d, "jaw", c=[1.0, -.075, 0], r=[.15, .04, .062]); drop(d, "mouth"); stripe(d, "mouth", "@dark", [[1.125, -.05, 0, .005], [1.05, -.062, .06, .005], [.97, -.03, .1, .005], [.91, -.035, .125, .004]], .004, "head", mirror=True)
    pulled(d, "^fin$", [-.1, .17, 0], [.55, .52, 1]); move(d, "fin", -.42, -.035, 0); pulled(d, "^pect$", [.58, -.115, .08], [.7, .75, .75])
    paints(d, "headW", "ell", "@white", .1, bone="head", c=[.98, .03, 0], r=[.26, .17, .2]); paints(d, "napeW", "ell", "@white", .1, c=[.62, .19, 0], r=[.3, .06, .13]); paints(d, "eyeDk", "ell", "@dark", .02, c=[.865, -.02, .13], r=[.032, .024, .05])
    R = random.Random(8)
    for i in range(18):
        x = R.uniform(-.75, .5); a = R.uniform(-40, 75); L = R.uniform(.1, .24); w = next(p[3] for p in s["pts"] if p[0] <= x); at = lambda u: [x + u * L, w * math.sin(math.radians(a + u * 25)) + .005, w * math.cos(math.radians(a + u * 25))]
        for o in (0, .012): paints(d, f"scar{i}{'b' if o else 'a'}", "tube", "@scar", .0025, pts=[[q[0] + o, q[1] + o * .6, q[2], .0045] for q in (at(-.5), at(0), at(.5))], mirror=i % 2 == 0)


# ---- badgers and their like --------------------------------------------------------------------------------------------
def plain(d, *pats):
    for s in shapes(d):
        if s.get("pat") == "badger": s["pat"] = "agouti"


@look("mammals/badger", "American badger", "the American badger of the prairie, 60 cm: FLAT AND WIDE as a doormat, silvery grey, a white stripe from the nose over the crown, a black BADGE on each white cheek, long fore claws; it digs faster than a man with a spade, and now and then hunts ground squirrels together with a coyote", "northamerica mesoamerica", .92, body="#a39a8a", ear="#e8e2d4", leg="#2a2420", tail="#a08e72", white="#f0ece0", paw="#1e1a17", dark="#4a4036", badge="#1c1815", claw="#d8ccb0", tan="#c8b494")
def american_badger(d):
    plain(d); tint(d, leg="^forearm$|^shank$", dark="^cranium$|^snout$")
    for i, f in (("barrel", (1, .84, 1.22)), ("rump", (1, .85, 1.1)), ("hips", (1, .85, 1.12)), ("belly", (1, .9, 1.2)), ("fringe", (1, 1, 1.5)), ("chest", (1, .95, 1.15))): grow(d, i, *f)
    move(d, "fringe", 0, -.01, .02); over(d, "fringe", color="@tan"); over(d, "belly", color="@tan"); over(d, "cheek", color="@white"); over(d, "jaw", color="@white"); pulled(d, "^ear$", [.271, .197, .041], [1.2, 1.15, 1.2]); ends(d, "tail", 1, .8)
    stripe(d, "crownW", "@white", [[.4, .158, 0, .008], [.345, .2, 0, .01], [.29, .22, 0, .011], [.23, .24, 0, .012], [.14, .26, 0, .008]], .004); paints(d, "badge", "ell", "@badge", .004, bone="head", c=[.304, .165, .056], r=[.013, .03, .03], rot=[0, 0, -18], mirror=True); paints(d, "eyeW", "ell", "@white", .003, bone="head", c=[.335, .188, .04], r=[.014, .006, .014], rot=[0, 0, -25], mirror=True)


@look("mammals/badger", "hog badger", "the hog badger of the woods from Assam to Sumatra and China, 65 cm: a badger with a PIG'S SNOUT, long, bare and pink, that roots like one; two dark stripes through the eyes, a WHITE THROAT and a long white tail. It walks abroad by day as if nobody could harm it", "seasia india china", .95, body="#6a6258", ear="#f0ece2", leg="#2a2523", tail="#ece6d8", white="#f0ece2", paw="#2a2523", snoutP="#c89a8c", dark="#2a2422", nose="#c08c80", nost="#4a2a26", claw="#e8dcc0", grey="#8a8276")
def hog_badger(d):
    plain(d); tint(d, leg="^arm$|^forearm$|^shank$|^thigh$|^belly$|^fringe$", white="^cranium$|^cheek$|^jaw$"); snout(d, 1.22, 1, .9); s = shape(d, "snout"); s.pop("pat", None); s["color"] = "@snoutP"; n = shape(d, "nose")["c"]; over(d, "nose", r=[.009, .021, .023], rot=[0, 0, -12])
    add(d, {"id": "nostrilH", "type": "sphere", "bone": "head", "op": "sub", "color": "@nost", "c": [n[0] + .009, n[1] + .001, .009], "r": .0048, "k": .002, "mirror": True}); slimmer(d, ("fore", "hind"), 1, 1, 1.05)
    stripe(d, "eyeS", "@dark", [[.395, .148, .02, .007], [.35, .172, .036, .012], [.295, .185, .05, .014], [.24, .19, .06, .012]], .004, mirror=True); stripe(d, "cheekS", "@dark", [[.36, .14, .032, .003], [.31, .145, .055, .006], [.26, .15, .062, .005]], .003, mirror=True)
    paints(d, "throatW", "ell", "@white", .012, c=[.23, .11, 0], r=[.11, .05, .08]); P = shape(d, "tail")["pts"]; x, y = P[-1][0], P[-1][1]; shape(d, "tail")["pts"] = P + [[x - .035, y - .035, 0, .018], [x - .055, y - .07, 0, .006]]; P[-1][3] = .028


@look("mammals/badger", "stink badger", "the teledu or stink badger of Java, Sumatra and Borneo, 45 cm, in truth a cousin of the skunks: dark brown with ONE WHITE STRIPE from the crown down the back, a pig's snout, hardly any tail; it turns its back and sprays green stink a metre far", "seasia", .64, body="#2c221d", ear="#2c221d", leg="#221a17", tail="#e8e2d2", white="#f0ebdc", paw="#2a2220", nose="#7a5a50", skinS="#5a443c", claw="#d8ccb0")
def stink_badger(d):
    plain(d); snout(d, 1.2, 1, .9); over(d, "snout", color="@skinS", pat="agouti"); over(d, "nose", r=[.008, .018, .02]); drop(d, "^ear$"); P = shape(d, "tail")["pts"]; shape(d, "tail")["pts"] = P[:max(3, len(P) // 2)]; ends(d, "tail", .7, .5); grow(d, "cranium", 1, 1.05, .95)
    stripe(d, "backW", "@white", [[.325, .208, 0, .01], [.29, .222, 0, .026], [.2, .24, 0, .02], [.1, .265, 0, .017], [-.06, .3, 0, .016], [-.22, .33, 0, .014], [-.36, .27, 0, .018]], .006)


# ---- the small climbers and cats --------------------------------------------------------------------------------------
@look("mammals/kinkajou", "olingo", "the olingo of the cloud forests from Nicaragua to Bolivia, 40 cm: the kinkajou's slimmer double, GREYER, with a longer pointed face, larger ears and a straight bushy tail, faintly ringed, that does NOT grasp; it visits the balsa blossoms by night for the nectar", "southamerica mesoamerica", .92, body="#8c7658", head="#84725c", back="#6a5840", belly="#d8c6a0", leg="#6e5c44", limb="#80694c", tail="#80694e", muzzleC="#8a7a66", ear="#7a6850", earIn="#c8b090", ring="#5c4a38", dark="#4e4030")
def olingo(d):
    drop(d, "^muzzleDark$"); snout(d, 1.45, 1, .9); ear_fin(d, 1.3, 1.35, 1.25); grow(d, "cranium", 1, .93, .9); grow(d, "cheek", 1, .9, .85); grow(d, "barrel", 1, .88, .85); grow(d, "chest", 1, .92, .9); grow(d, "rump", 1, .9, .88)
    y0 = .255; s = shape(d, "tail"); n = len(s["pts"]); s["pts"] = [[-.185 - .2 * (i / (n - 1)) ** .9 - .03 * i / (n - 1), y0 - .215 * (i / (n - 1)) ** 1.3, 0, .02 + .009 * math.sin(math.pi * min(1, .25 + i / n * .75))] for i in range(n)]; s["hair"] = 1.0
    s["bands"] = [[.2 + .12 * i, .245 + .12 * i, "@ring"] for i in range(7)]


@look("mammals/fossa", "jaguarundi", "the jaguarundi, from Texas to Argentina, 65 cm: a cat like an OTTER, long and low on short legs, a small flat head with round ears, one plain colour, dark grey or fox red in the same litter; it hunts by day, on the ground", "southamerica mesoamerica", .86, body="#5a5450", muzzle="#6e6660", ear="#5a5450", earBack="#4e4844", leg="#4e4946", back="#4a4542", tail="#544e4a", tip="#46413e", white="#68625c", nose="#2a2422", eye="#b08a3c", grey="#5a5450")
def jaguarundi(d):
    drop(d, "^hsole$"); snout(d, .78, 1, 1.05); grow(d, "cranium" if ids(d, "^cranium$") else "skull", 1, .95, 1.05); ear_fin(d, .78, .72, .95); ends(d, "tail", .85, 1.3)
    for i in ids(d, "^(chest|withers|loin|rump|skull|neck|cheek)$"): over(d, i, pat="agouti")


@look("mammals/clouded-leopard", "marbled cat", "the marbled cat of the rain forests from Nepal to Borneo, 50 cm, no more than a house cat's weight: the clouded leopard in little, blotched and streaked, with a short round head and a BUSHY TAIL as long as its body, carried straight out behind", "seasia india", .5, body="#a48c68", back="#927a58", leg="#a08a66", tail="#927c5a", pale="#c4ae88", white="#e8dec8", black="#2c231c", nose="#a87868", eye="#c8943c")
def marbled_cat(d):
    snout(d, .7, 1, 1); head_scale(d, .9); ear_fin(d, 1.12, 1.1, 1.05); s = shape(d, "tail"); n = len(s["pts"]); x, y = s["pts"][0][:2]; s["pts"] = [[x - .93 * i / (n - 1), y - .36 * math.sin(math.pi * .62 * i / (n - 1)), 0, .05 + .022 * math.sin(math.pi * min(1, .1 + .8 * i / n))] for i in range(n)]; s["hair"] = 1.0
    slimmer(d, ("fore", "hind"), .9, 1, .85); grow(d, "chest", 1, .93, .9); grow(d, "loin", 1, .95, .9); grow(d, "rump", 1, .93, .92)


@look("mammals/fossa", "linsang", "the banded linsang of Malaya, Sumatra, Borneo and Java, 40 cm, the tree cats' nearest kin: thin as a weasel, pale gold with dark brown BANDS over the back and rows of blotches, a pointed face and a tail as long as itself with seven or eight dark rings", "seasia", .56, body="#cdb58a", muzzle="#dccaa4", ear="#b89c74", earBack="#8a7050", leg="#c8b088", back="#c4aa7c", tail="#d4bc90", tip="#2e2018", white="#ece0c4", nose="#8a5a50", eye="#8a5a24", dark="#3a281c")
def linsang(d):
    drop(d, "^hsole$"); grow(d, "chest", 1, .86, .85); grow(d, "loin", 1, .88, .85); grow(d, "rump", 1, .88, .86); slimmer(d, ("fore", "hind"), .88, 1, .8); snout(d, 1.1, .95, .85); ear_fin(d, 1.05, 1.1, 1)
    s = shape(d, "tail"); ends(d, "tail", .85, 1.5); s["bands"] = [[.08 + .12 * i, .145 + .12 * i, "@dark"] for i in range(8)]; s.pop("tip", None)
    for i, x in enumerate((.17, .065, -.045, -.15, -.255, -.35)): paints(d, f"band{i}", "ell", "@dark", .004, c=[x, .37, 0], r=[.026, .075, .09], rot=[0, 0, 12])
    stripe(d, "neckS", "@dark", [[.44, .445, .018, .006], [.37, .4, .028, .009], [.28, .355, .036, .01]], .003, mirror=True)
    for j, (y, r) in enumerate(((.285, .012), (.25, .009))):
        for i in range(8): x = .2 - .068 * i + .03 * j; paints(d, f"blotch{j}{i}", "ell", "@dark", .003, c=[x, y + .018 * (i / 8), .05], r=[r * 1.25, r, .03], mirror=True)
    for b, x, y, z, n in (("legFLu", .215, .2, .075, 2), ("legHLu", -.28, .2, .075, 3)):
        for i in range(n): paints(d, f"{b}s{i}", "ell", "@dark", .003, bone=b, c=[x - .022 * (i % 2), y + .035 * i, z], r=[.01, .009, .025], mirror=True)


# ---- rhinoceroses ----------------------------------------------------------------------------------------------------
def unplated(d, pat): drop(d, pat); [s.__setitem__("pat", "bark") for s in shapes(d) if s.get("pat") == "osteoderms"]


@look("mammals/indian-rhinoceros", "Sumatran rhinoceros", "the Sumatran rhinoceros, the smallest and the only HAIRY one, 1.3 m at the shoulder, last of the woolly rhinoceros's line: reddish brown with a bristly coat, TWO HORNS of which the hinder is a mere knob, one deep fold behind the shoulder; it sings to itself in the mud wallow. Fewer than fifty are left", "seasia", .73, body="#6a5244", front="#6a5244", muzzle="#6e5a4e", ear="#6a5040", leg="#5a463a", foot="#4e4038", skin="#6c5446", back="#5e483a", belly="#7e685a", dust="#5e4a3e", fold="#46342c", tail="#5a4438", lip="#7a6256", horn="#3a322c", hairC="#4a3224")
def sumatran_rhino(d):
    unplated(d, "^hipPlate|^neckPlate|^bib$"); drop(d, "^horn$", "^lipTip$"); grow(d, "hump", 1, .9, .95)
    for i in ids(d, "^(barrel|saddle|withers|hump|rump|belly|chest|neck|scapula|arm|thigh|gaskin|skull|cheek)$"): over(d, i, pat="shag", hair=.8)
    add(d, horned("hornF", [[2.0, .78, 0, .115], [2.015, .95, 0, .085], [1.985, 1.1, 0, .05], [1.94, 1.19, 0, 0]], "@horn", mirror=False, sides=12)); add(d, horned("hornB", [[1.755, 1.1, 0, .1], [1.775, 1.19, 0, .07], [1.77, 1.25, 0, 0]], "@horn", mirror=False, sides=12))


@look("mammals/indian-rhinoceros", "Javan rhinoceros", "the Javan rhinoceros, once from Bengal to Java, now some seventy on one cape: a lesser, lighter Indian rhinoceros, 1.6 m at the shoulder, whose folds make a small SADDLE over the neck, the hide not studded but cracked like a MOSAIC, the horn a stump no longer than a hand; the cow has often none", "seasia india", .88, body="#77726c", front="#7c7770", muzzle="#6c6761", leg="#625e58", skin="#77726c", back="#6c6761", belly="#86807a", fold="#45403c", horn="#3a352f", lip="#6e6862")
def javan_rhino(d):
    for s in shapes(d):
        if s.get("pat") == "osteoderms" or s["id"] in ("barrel", "saddle", "withers", "neck", "chest"): s["pat"] = "bark"
    drop(d, "^neckPlate2", "^bib$", "^hump$"); head_scale(d, .9); pulled(d, "^lipTip$", shape(d, "lip")["c"], [1.3, 1.2, 1]); h = shape(d, "horn")["pts"]; o = h[0][:3]
    shape(d, "horn")["pts"] = [[o[j] + (p[j] - o[j]) * (.42 if j == 1 else .6) for j in range(3)] + [p[3] * .8] for p in h]


if __name__ == "__main__": main()
