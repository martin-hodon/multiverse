# hoofed.py (2027-01-01) -- deer, antelopes, goats and wild oxen that were missing: rows on the nearest of their kin, the takin with a body of its own
from l6lib import *

NO_ANTLERS = ("^beam$", "^crown[A-C]$", "^brow$", "^bez$", "^trez$")


def crowned(d, beam, tines, color="@antler", f=1.0, tip=.75):
    """antlers as plain horns from the crown of the head: points [x, y, z, r] from its root, f the size they are given in"""
    c = shape(d, "cranium")["c"]; B = [c[0] - .012 * f, c[1] + .055 * f, .03 * f]; at = lambda P: [[B[j] + p[j] * f for j in range(3)] + [p[3] * f] for p in P]
    for i, (P, t) in enumerate([(beam, tip), *((t, .45) for t in tines)]): add(d, horned(f"ant{i}", curve(at(P), 8), color, tip="@tine", tipAt=t, when="antlers"))


def hangs(d, id, P, L, r, color, bone=None, back=-.03, mirror=True, hair="shag"):
    """long hair that hangs from the points P, each lock of the length L (or one each)"""
    for i, p in enumerate(P): l = L[i] if isinstance(L, (list, tuple)) else L; add(d, {"id": f"{id}{i}", "type": "tube", **({"bone": bone} if bone else {}), "pts": [[*p, r], [p[0] + back * .4, p[1] - l * .5, p[2] * 1.08, r * .85], [p[0] + back, p[1] - l, p[2] * 1.05, r * .25]], "k": r * .6, "color": color, "pat": hair, **({"mirror": True} if mirror else {})})


# ---- the little ones -------------------------------------------------------------------------------------------------
@look("mammals/duiker", "mouse deer", "the Java mouse-deer or chevrotain, 20 cm at the shoulder, among the smallest hoofed beasts there are, and no deer: a hunched rump on legs THIN AS PENCILS, no horns but little tusks, a great dark eye, three white stripes at the throat. In the tales of the Malays it is Sang Kancil, who fools the tiger and the crocodiles", "seasia india", .5, {"horns": False}, body="#8e5c36", front="#8e5c36", neck="#6e4a30", head="#8a5a38", muzzle="#7a5038", ear="#8a6a50", leg="#9a6840", back="#6a452c", belly="#efe4d0", throat="#f2eadc", chin="#f2eadc", white="#f6f0e4", dark="#4a3020", tusk="#efe6d0", tailc="#a87850")
def mouse_deer(d):
    drop(d, "^knot", "^blaze$", "^gland$", "^dock$"); head_scale(d, 1.12); d["sculpt"]["eyes"]["r"] *= 1.75; slimmer(d, ("fore", "hind"), .92, 1, .8); ear_fin(d, .8, .62, .95)
    grow(d, "rump", 1.08, 1.22, 1.08); move(d, "rump", 0, .012, 0); grow(d, "loin", 1, 1.25, 1.12); grow(d, "barrel", 1, 1.1, 1.08); grow(d, "belly", 1, 1.15, 1.05)
    m = shape(d, "muzzle")["c"]; grow(d, "nose", 1.25); add(d, horned("tusk", [[m[0] - .022, m[1] - .004, .0155, .0035], [m[0] - .025, m[1] - .018, .019, .0026], [m[0] - .032, m[1] - .03, .02, 0]], "@tusk", sides=5))
    for i, (x, y, z) in enumerate(((.33, .505, 0), (.3, .48, .02), (.265, .44, .03))): paints(d, f"throatS{i}", "ell", "@white", .003, c=[x, y, z], r=[.045, .009, .016], rot=[0, 0, 40], **({"mirror": True} if z else {}))
    paints(d, "under", "ell", "@belly", .012, c=[-.03, .355, 0], r=[.2, .03, .05])


@look("mammals/muntjac", "musk deer", "the musk deer of the steep woods from Siberia to the Himalaya, 55 cm at the shoulder: no antlers, a hare's ears, hindquarters HIGHER and heavier than the fore, and in the buck two TUSKS long as a finger. Behind his navel sits the gland for whose musk, dearer than gold, half the kind was killed", "china india north", 1.1, {"antlers": False}, body="#5e4e40", back="#4c3f34", upleg="#564638", head="#6a5a4c", ear="#5a4c42", throat="#b8a890", leg="#4a3c32", muzzle="#4e4138", chin="#cfc2ae", patch="#8a7a66", belly="#8a7864", earIn="#d8ccb8", brow="#5e4e40", line="#4a3c32", spot="#9a8a74", tusk="#f0e8d4")
def musk_deer(d):
    drop(d, "^pedicle$", "^browV$", "^tail", "^under$"); ear_fin(d, 1.15, 1.3, 1.2); grow(d, "rump", 1.12, 1.3, 1.25); move(d, "rump", 0, .02, 0); grow(d, "loin", 1.05, 1.25, 1.2); grow(d, "haunch", 1.1, 1.2, 1.35); grow(d, "thigh", 1.1, 1.05, 1.2); snout(d, .9)
    for i in ids(d, "^(chest|withers|barrel|loin|rump|haunch|scapula|neckBase|neck|thigh)$"): over(d, i, pat="coarse")
    m = shape(d, "muzzle")["c"]; add(d, horned("fang", [[m[0] - .022, m[1] - .004, .0165, .0052], [m[0] - .027, m[1] - .035, .0205, .0042], [m[0] - .045, m[1] - .068, .0215, 0]], "@tusk", sides=6))
    stripe(d, "throatL", "@throat", [[.47, .575, .024, .009], [.38, .55, .034, .011], [.27, .42, .05, .012], [.24, .34, .045, .008]], .006, mirror=True); R = random.Random(2)
    for i in range(22): x = R.uniform(-.38, .12); paints(d, f"spotM{i}", "ell", "@spot", .004, c=[x, R.uniform(.39, .5), .08], r=[.011, .008, .05], mirror=True)


@look("mammals/muntjac", "pudu", "the pudu of the wet forests of Chile and the Andes, 38 cm at the shoulder, the SMALLEST DEER in the world: a round little rufous body on short thick legs, small round ears, and for antlers two bare spikes a finger long", "southamerica", .84, {"antlers": False}, body="#6e4028", back="#5c3422", upleg="#7a4a2e", head="#7e4e32", ear="#6a4632", throat="#8a5a3c", leg="#8a5a38", muzzle="#5a3a28", chin="#a88460", belly="#9a6a46", patch="#8a5a3c", earIn="#c8ae90", brow="#7e4e32", line="#6a402a", spikeC="#8a7454", tine="#d8caa8")
def pudu(d):
    drop(d, "^pedicle$", "^browV$", "^tail", "^under$"); ear_fin(d, .85, .62, 1.0); snout(d, .78, 1, 1.1); head_scale(d, 1.05); slimmer(d, ("fore", "hind"), 1.15, 1, 1.3); grow(d, "barrel", 1, 1.15, 1.15); grow(d, "belly", 1, 1.15, 1.1); grow(d, "chest", 1, 1.08, 1.12); grow(d, "neck", 1, 1.25, 1.25)
    c = shape(d, "cranium")["c"]; add(d, horned("spike", [[c[0] - .008, c[1] + .036, .016, .009], [c[0] - .026, c[1] + .07, .021, .006], [c[0] - .034, c[1] + .1, .024, 0]], "@spikeC", tip="@tine", tipAt=.6, sides=6))


@look("mammals/muntjac", "tufted deer", "the tufted deer of the high wet woods of China and Burma, 60 cm at the shoulder: a muntjac in coarse chocolate grey with a BLACK TUFT on the brow that hides the buck's tiny antlers, tusks beside it, white tips to the ears and a tail white as snow beneath", "china", 1.12, {"antlers": False}, body="#4a3e38", back="#40352f", upleg="#3c322d", head="#6a5e56", ear="#5a4e48", throat="#665a52", leg="#2e2622", muzzle="#5a4e48", chin="#b0a498", belly="#d8d0c4", patch="#f6f2ea", earIn="#efe8dc", brow="#6a5e56", line="#6a5e56", tuftC="#1e1815", tusk="#f0e8d4", white="#f2ede2")
def tufted_deer(d):
    drop(d, "^pedicle$", "^browV$"); ear_fin(d, 1, .85, 1.1); e = shape(d, "ear")["edge"]; t = max(e, key=lambda p: p[1])[:3]; paints(d, "earTipW", "sphere", "@white", .004, bone="earL", c=t, r=.022, mirror=True)
    for i in ids(d, "^(chest|withers|barrel|loin|rump|haunch|scapula|neckBase|neck|thigh)$"): over(d, i, pat="coarse")
    c = shape(d, "cranium")["c"]; add(d, {"id": "tuftT", "type": "ell", "bone": "head", "c": [c[0] - .004, c[1] + .046, 0], "r": [.036, .034, .03], "rot": [0, 0, -25], "k": .01, "color": "@tuftC", "hair": 1.0, "pat": "shag"})
    for i in range(7): a = i * .9; add(d, horned(f"tuftH{i}", [[c[0] + .02 * math.cos(a), c[1] + .055, .018 * math.sin(a), .012], [c[0] - .004 + .026 * math.cos(a), c[1] + .085, .024 * math.sin(a), .007], [c[0] - .02 + .03 * math.cos(a), c[1] + .1, .028 * math.sin(a), 0]], "@tuftC", mirror=False, sides=5))
    m = shape(d, "muzzle")["c"]; add(d, horned("fang", [[m[0] - .022, m[1] - .004, .0165, .004], [m[0] - .025, m[1] - .022, .02, .003], [m[0] - .035, m[1] - .038, .021, 0]], "@tusk", sides=5))


# ---- deer ------------------------------------------------------------------------------------------------------------
@look("mammals/deer", "barasingha", "the barasingha, the swamp deer of the wet grasslands of India and Nepal, 1.2 m at the shoulder: golden brown, the neck maned, and ANTLERS OF TWELVE POINTS, as the Hindi name says: a long smooth beam that forks and forks again only near the top, and one tine over the brow", "india", 1.0, body="#a87844", back="#8c6034", upleg="#a07444", head="#98714a", ear="#a08058", throat="#b88c5c", leg="#a88458", muzzle="#7a5c40", belly="#dcc49c", patch="#dcc8a4", antler="#8a6c48", tine="#dcc89c", tailc="#b89468")
def barasingha(d):
    drop(d, *NO_ANTLERS); grow(d, "neck", 1, 1.12, 1.15); over(d, "neck", pat="coarse"); over(d, "throat", pat="coarse"); grow(d, "rumpPatch", .8, .7, .8); ear_fin(d, 1, 1.15, 1.05)
    crowned(d, [(0, 0, 0, .034), (-.08, .1, .07, .03), (-.2, .28, .2, .028), (-.25, .48, .3, .027), (-.2, .66, .34, .024), (-.09, .82, .33, .018), (.02, .93, .28, 0)],
            [[(-.02, .03, .02, .024), (.08, .07, .06, .02), (.19, .17, .09, .013), (.23, .28, .09, 0)], [(-.25, .5, .305, .022), (-.34, .62, .33, .018), (-.38, .78, .31, .012), (-.36, .9, .27, 0)], [(-.34, .62, .33, .015), (-.43, .68, .38, .011), (-.48, .78, .38, 0)], [(-.2, .66, .34, .018), (-.24, .78, .41, .013), (-.2, .9, .42, 0)], [(-.14, .76, .34, .014), (-.03, .8, .38, .01), (.04, .88, .4, 0)]], tip=.85)


@look("mammals/deer", "marsh deer", "the marsh deer of the Pantanal and the Chaco, 1.2 m at the shoulder, the largest deer of South America: fox red on long BLACK STOCKINGS, with webbed toes that spread on the mud, great white-lined ears, and thick antlers of which every branch forks again", "southamerica", .98, body="#a85a2c", back="#964c24", upleg="#9a5028", head="#a8663a", ear="#a06a44", throat="#b87a4c", leg="#1e1815", muzzle="#2a211c", belly="#c88a5c", patch="#d8a878", earIn="#f0e6d2", antler="#a08a64", tine="#e4d8b8", chin="#f0e8da", tailc="#a85a2c", nose="#14100e")
def marsh_deer(d):
    drop(d, *NO_ANTLERS); ear_fin(d, 1.1, 1.35, 1.2); tint(d, leg="^knee$|^hock", back="^rumpPatch$"); shape(d, "forearm")["bands"] = [[.6, 1, "@leg"]]; over(d, "gaskin", bands=[[.62, 1, "@leg"]])
    crowned(d, [(0, 0, 0, .036), (-.05, .09, .07, .035), (-.12, .2, .17, .033), (-.12, .32, .25, .03), (-.05, .44, .28, .023), (.02, .55, .26, 0)],
            [[(-.04, .07, .05, .027), (.05, .14, .1, .026), (.12, .24, .13, .019), (.14, .37, .12, 0)], [(.06, .15, .105, .02), (.16, .18, .14, .014), (.23, .27, .16, 0)], [(-.12, .3, .245, .026), (-.22, .41, .28, .021), (-.25, .55, .27, 0)], [(-.19, .38, .275, .017), (-.29, .4, .32, .012), (-.35, .48, .33, 0)]], tip=.8)
    paints(d, "eyeRingW", "ell", "@chin", .008, bone="head", c=[1.205, 1.555, .068], r=[.035, .03, .03], mirror=True)


@look("mammals/roe-deer", "brocket", "the red brocket of the forests from Mexico to Argentina, 70 cm at the shoulder: an arched back, the head carried low, whole red but for the grey neck, and in the buck two plain SPIKES, never a branch; it slips through the thicket like a duiker and swims well", "southamerica mesoamerica", 1.02, body="#9a4a26", back="#883e20", upleg="#964826", head="#7a4a34", ear="#6a4a3a", throat="#a07a62", leg="#6a3a24", muzzle="#4a342a", chin="#e8dccb", belly="#c08a62", patch="#f2eadc", antler="#6e5a42", tine="#d8caa8", neckG="#80604e")
def brocket(d):
    drop(d, "^beam$", "^front$", "^backT$", "^pearl", "^rumpPatch$", "^scut$"); ear_fin(d, .9, .82, 1); move(d, "loin", 0, .012, 0); grow(d, "loin", 1, 1.12, 1.05); over(d, "neck", color="@neckG")
    c = shape(d, "cranium")["c"]; add(d, horned("spikeA", [[c[0] - .004, c[1] + .032, .02, .0105], [c[0] - .034, c[1] + .075, .03, .008], [c[0] - .062, c[1] + .13, .036, 0]], "@antler", tip="@tine", tipAt=.6, when="antlers", sides=7))
    r = shape(d, "rump")["c"]; add(d, {"id": "tailB", "type": "cone", "bone": "tail", "a": [r[0] - .11, r[1] + .005, 0], "b": [r[0] - .15, r[1] - .09, 0], "ra": .021, "rb": .012, "k": .012, "color": "@back", "hair": .7}); add(d, {"id": "tailW", "type": "cone", "bone": "tail", "a": [r[0] - .103, r[1] - .02, 0], "b": [r[0] - .142, r[1] - .095, 0], "ra": .018, "rb": .011, "k": .006, "color": "@patch", "hair": .7})


# ---- antelopes -------------------------------------------------------------------------------------------------------
@look("mammals/hartebeest", "hirola", "the hirola of the dry plains between Kenya and Somalia, 1.1 m at the shoulder, the last of its line, a few hundreds: sandy, a long plain face with WHITE SPECTACLES joined by a line over the brow, ringed lyre horns with no pedicel beneath, and a white tail", "africa", .9, body="#b08a5c", front="#b08a5c", neck="#ac8658", head="#a67e52", muzzle="#8a6a4c", ear="#e4dac6", leg="#a88258", belly="#c8a87c", tuft="#f0e8d8", white="#f4eee2", horn="#3a3028", earIn="#f0e8da")
def hirola(d):
    drop(d, "^pedicel$", "^ring", "^rumpPale$"); grow(d, "withers", 1, .8, .95); snout(d, .9, 1, 1.05); c = shape(d, "cranium")["c"]; x, y = c[0] + .02, c[1] + .062
    H = curve([[x, y, .03, .03], [x - .03, y + .1, .05, .03], [x - .11, y + .22, .1, .026], [x - .18, y + .33, .13, .022], [x - .2, y + .45, .125, .016], [x - .17, y + .56, .11, 0]], 18)
    add(d, horned("horn", H, "@horn", when="adult")) if "horn" not in ids(d, "^horn$") else over(d, "horn", pts=H)
    for i in range(9): p, q = H[2 + i], H[3 + i]; add(d, {"id": f"ringH{i}", "type": "tube", "bone": "head", "mirror": True, "when": "adult", "color": "@horn", "pts": [[*p[:3], p[3] * 1.16], [*[(p[j] * .55 + q[j] * .45) for j in range(3)], p[3] * 1.16]], "k": .002})
    e = d["sculpt"]["eyes"]["at"]; paints(d, "specs", "ell", "@white", .006, bone="head", c=[e[0], e[1] - .008, e[2] + .004], r=[.034, .028, .026], rot=[0, 0, -35], mirror=True); stripe(d, "specsB", "@white", [[e[0] - .012, e[1] + .02, .052, .009], [e[0] + .018, e[1] + .018, .025, .01], [e[0] + .028, e[1] + .012, 0, .011]], .005, "head", mirror=True)


@look("mammals/impala", "reedbuck", "the bohor reedbuck of the wet grass from Senegal to the Nile's head, 80 cm at the shoulder: fawn, a bare dark patch under each ear, a bushy tail white beneath, and the buck's short ringed horns HOOKED FORWARD at the tips. It lies close in the reeds and springs up whistling", "africa nile", .9, body="#bb9560", back="#b08852", upleg="#b28a56", limb="#b68f5a", throat="#c8a878", chin="#f0e8d6", front="#bb9560", neck="#b88e5a", head="#b48654", muzzle="#a88058", ear="#b8905e", leg="#ac8452", tail="#b48c58", belly="#f0e8d6", patch="#bb9560", tailc="#b48c58", throatW="#f0e8d6", white="#f4eee0", bald="#4a3c32", hornc="#2e2622", black="#4a3626")
def reedbuck(d):
    drop(d, "^rumpW$", "^rumpB$", "^tuft$", "^tailStripe$", "^horn0$"); s = shape(d, "tail"); grow(d, "tail", 1.7, 1.55, 1.9); move(d, "tail", -.005, -.03, 0); s["hair"] = 1.0; add(d, {"id": "tailU", "type": "ell", "bone": "tail", "c": [s["c"][0] + .018, s["c"][1] - .022, 0], "r": [s["r"][0] * .8, s["r"][1], s["r"][2] * 1.05], "rot": s.get("rot", [0, 0, 0]), "k": .008, "color": "@white", "hair": 1.0})
    x, y = .795, 1.1; H = curve([[x, y, .02, .022], [x - .035, y + .06, .034, .021], [x - .06, y + .13, .052, .017], [x - .045, y + .2, .066, .012], [x + .005, y + .245, .07, 0]], 14); add(d, horned("hornR", H, "@hornc", when="horns"))
    for i in range(6): p, q = H[1 + i], H[2 + i]; add(d, {"id": f"ringR{i}", "type": "tube", "bone": "head", "mirror": True, "when": "horns", "color": "@hornc", "pts": [[*p[:3], p[3] * 1.18], [*[(p[j] * .6 + q[j] * .4) for j in range(3)], p[3] * 1.18]], "k": .002})
    paints(d, "baldP", "ell", "@bald", .004, bone="head", c=[.715, 1.045, .05], r=[.016, .014, .02], mirror=True); paints(d, "under", "ell", "@belly", .02, c=[-.05, .645, 0], r=[.33, .035, .12])


@look("mammals/greater-kudu", "nyala", "the nyala of the thickets of southeast Africa, 1.1 m at the shoulder, the bull: slate brown, SHAGGY, a fringe hanging from chin to hindquarters and a white crest along the spine, thin white stripes, a chevron between the eyes, ORANGE SHINS, and lyre horns with pale tips. The cow is small, hornless and bright chestnut", "africa", .8, body="#4e4640", front="#4a423c", neck="#453d38", head="#554a42", muzzle="#4a3e36", ear="#8a5a38", leg="#b8743a", tail="#4a423c", fringe="#332c28", crest="#3a322d", throat="#433b36", stripe="#d8d0c2", hornc="#4a3a2c", hornT="#e8d8a8", crestW="#d8cfbe")
def nyala(d):
    drop(d, "^fringe", "^cheekSpot2$"); ear_fin(d, .9, .95, 1); tint(d, leg="^forearm$|^gaskin$")
    for i in ids(d, "^(chest|withers|barrel|loin|rump|haunch|scapula|neckBase|neck|girth|belly)$"): over(d, i, pat="coarse")
    x, y = 1.2, 1.73; H = curve([[x, y, .045, .038], [x - .07, y + .13, .09, .036], [x - .17, y + .3, .19, .032], [x - .2, y + .46, .25, .027], [x - .13, y + .62, .22, .02], [x - .05, y + .76, .17, 0]], 26); over(d, "horn", pts=H, tip="@hornT", tipAt=.9)
    neck = [(1.13, 1.5), (1.06, 1.42), (.98, 1.33), (.9, 1.24), (.82, 1.16), (.75, 1.08), (.68, 1.0)]; hangs(d, "fringeN", [(a, b, .03) for a, b in neck], [.13, .17, .2, .22, .24, .25, .25], .04, "@fringe", "neck")
    hangs(d, "fringeB", [(.58 - .115 * i, .99 + .004 * i, .1) for i in range(10)], [.25, .25, .23, .22, .21, .21, .2, .2, .19, .16], .05, "@fringe"); hangs(d, "fringeH", [(-.64, 1.0, .12), (-.72, 1.05, .09), (-.78, 1.1, .05)], .24, .045, "@fringe")
    over(d, "spineLine", pts=[[.34, 1.47, 0, .024], [.1, 1.43, 0, .022], [-.3, 1.36, 0, .022], [-.7, 1.33, 0, .022]], color="@crestW")


@look("mammals/sable-antelope", "roan antelope", "the roan antelope of the savanna south of the Sahara, 1.5 m at the shoulder, the largest after the elands: a strawberry-grey body, a BLACK AND WHITE MASK like a harlequin's, long ears with a dark TASSEL, a stiff dark-tipped mane and ringed horns swept back in a short strong arc. It kneels to fight", "africa nile", 1.08, body="#b0927a", back="#a8896f", upleg="#a0826a", limb="#a88a72", chin="#f4efe4", front="#b0927a", neck="#a88a72", head="#1e1816", muzzle="#ece6da", ear="#a88a70", leg="#8a6a50", tail="#4a3a30", belly="#e0d2bc", patch="#b0927a", tailc="#2a211c", mane="#4a3a30", throat="#a88a72", hornc="#2c2521", tassel="#2a201b", white="#f4efe4")
def roan(d):
    drop(d, "^throatW", "^rumpW$", "^chinW$"); ear_fin(d, 1.05, 1.35, 1.1); e = shape(d, "ear")["edge"]; t = max(e, key=lambda p: math.dist(p[:3], shape(d, "ear")["root"][0]))[:3]
    add(d, horned("tasselE", [[*[t[j] - (.02, .02, .03)[j] for j in range(3)], .014], [*t, .016], [t[0] - .03, t[1] - .035, t[2] + .05, 0]], "@tassel", "earL", sides=5))
    x, y = 1.156, 1.624; over(d, "horn", pts=curve([[x, y, .045, .046], [x - .06, y + .15, .075, .043], [x - .18, y + .32, .1, .037], [x - .35, y + .44, .115, .028], [x - .52, y + .46, .12, .017], [x - .62, y + .42, .122, 0]], 26))
    for i in ids(d, "^faceW"): grow(d, i, 1.1, 1.25, 1.1)


@look("mammals/cervicapra", "Tibetan antelope", "the chiru, the antelope of the Tibetan plateau at 5000 m, 85 cm at the shoulder: a thick fawn coat, a BLACK FACE with a swollen muzzle, black stripes down the forelegs, and the buck's horns black, thin and UPRIGHT, over half a metre, so that two in line make a unicorn. It was shot by tens of thousands for shahtoosh, the finest wool of all", "china india", 1.12, body="#c0a684", front="#c8b090", neck="#dccbb0", head="#2a221e", muzzle="#3a302a", ear="#c8b294", leg="#c8b294", back="#b09470", belly="#f4eee2", tail="#c0a684", ring="#2a221e", tailc="#c0a684", dark="#2a221e", hornc="#1e1916", white="#f4eee2")
def chiru(d):
    drop(d, "^horn$", "^hornR$", "^eyeRing$", "^gland$"); grow(d, "chest", 1, 1.12, 1.15); grow(d, "barrel", 1, 1.1, 1.15); grow(d, "neck", 1, 1.25, 1.35); grow(d, "loin", 1, 1.05, 1.1); slimmer(d, ("fore", "hind"), 1.05, 1, 1.12); ear_fin(d, .85, .8, 1)
    for i in ids(d, "^(chest|withers|barrel|loin|rump|neck|neckBase)$"): over(d, i, hair=.9)
    m = shape(d, "muzzle")["c"]; add(d, {"id": "swell", "type": "ell", "bone": "head", "c": [m[0] - .025, m[1] + .006, .016], "r": [.034, .027, .021], "rot": [0, 0, -26], "k": .01, "color": "@head", "mirror": True}); x, y = .71, 1.185
    H = curve([[x, y, .018, .0195], [x + .004, y + .14, .036, .018], [x - .012, y + .3, .066, .0155], [x + .004, y + .46, .088, .011], [x + .05, y + .6, .085, 0]], 30); add(d, horned("hornU", H, "@hornc", when="horns"))
    for i in range(14): p, q = H[1 + i], H[2 + i]; add(d, {"id": f"ringU{i}", "type": "tube", "bone": "head", "mirror": True, "when": "horns", "color": "@hornc", "pts": [[*p[:3], p[3] * 1.15], [*[(p[j] * .65 + q[j] * .35) for j in range(3)], p[3] * 1.15]], "k": .002})
    for b, x, y, h in (("legFLu", .262, .48, .11), ("legFLl", .262, .28, .1), ("legFLl", .268, .12, .07)): paints(d, f"shinS{int(y * 100)}", "ell", "@dark", .008, bone=b, c=[x + .012, y, .09], r=[.016, h, .018], mirror=True)


@look("mammals/oryx", "saola", "the saola of the Annamite mountains between Laos and Vietnam, 85 cm at the shoulder, unknown to science until hunters' horns were seen on a wall in 1992, and hardly ever met alive: chestnut brown, a face painted with WHITE STRIPES, and two long smooth horns nearly PARALLEL, swept back in line with the nose", "seasia", .72, body="#5a3c2a", front="#5a3c2a", neck="#54382a", head="#4e3528", muzzle="#f0eade", ear="#54382a", leg="#2a201b", back="#4a3022", belly="#7a5840", throat="#6a4a36", black="#241a16", white="#f2ece0", chin="#f2ece0", upleg="#3a2a20", hornc="#2a211c")
def saola(d):
    drop(d, "^flankBand$", "^throatStripe$", "^throatLow$", "^garter", "^blaze$", "^eyeStripe$", "^strap$", "^thighF", "^tailHair$", "^gland$"); ear_fin(d, .85, .72, 1); grow(d, "neck", 1, .88, .85); grow(d, "dorsal", .55); grow(d, "dorsalN", 1, .6, .6)
    over(d, "horn", pts=curve([[.9, 1.6, .03, .029], [.79, 1.72, .045, .027], [.64, 1.85, .062, .023], [.46, 1.97, .08, .016], [.28, 2.06, .095, 0]], 14))
    add(d, {"id": "tailS", "type": "ell", "bone": "tail", "c": [-.865, .8, 0], "r": [.026, .075, .024], "k": .015, "color": "@black", "hair": .9}); paints(d, "tailCream", "ell", "@white", .006, bone="tail", c=[-.85, .88, 0], r=[.05, .022, .05]); paints(d, "rumpStripe", "ell", "@white", .008, c=[-.77, .99, .1], r=[.03, .09, .05], rot=[0, 0, -20], mirror=True)
    e = d["sculpt"]["eyes"]["at"]; stripe(d, "faceS0", "@white", [[e[0] - .05, e[1] + .034, .05, .007], [e[0] + .01, e[1] + .026, .06, .009], [e[0] + .05, e[1] - .01, .05, .006]], .004, "head", mirror=True); stripe(d, "faceS1", "@white", [[e[0] - .09, e[1] - .07, .07, .009], [e[0] - .0, e[1] - .075, .075, .01], [e[0] + .08, e[1] - .09, .055, .008]], .004, "head", mirror=True)
    for i, (x, y, b) in enumerate(((.395, .12, "legFLl"), (-.53, .11, "legHLl"))): paints(d, f"hoofW{i}", "ell", "@white", .005, bone=b, c=[x, y, .14], r=[.05, .018, .05], mirror=True)


# ---- the mountains ---------------------------------------------------------------------------------------------------
@look("mammals/ibex", "tahr", "the Himalayan tahr of the cliffs from Kashmir to Bhutan, 95 cm at the shoulder, the ram: a wild goat without a beard in a huge straw-coloured RUFF that falls from neck and shoulders to the knees over a copper-brown body, a dark narrow face and short flat horns curved back", "india china", .98, body="#4e3526", front="#8a6e4c", neck="#9a7e58", head="#33261e", muzzle="#2a201a", ear="#3a2c22", leg="#33261e", back="#2e211a", belly="#4a3628", patch="#8a5a38", throat="#a88c64", hornc="#3a332c", mane="#a88c62", chin="#33261e", tailc="#33261e", gland="#33261e")
def tahr(d):
    drop(d, "^beard$", "^gland$", "^chinW$"); ear_fin(d, .8, .8, 1); x, y = .822, 1.043; over(d, "hornB", pts=curve([[x, y, .026, .04, .6], [x - .03, y + .1, .04, .038, .6], [x - .1, y + .18, .058, .032, .6], [x - .19, y + .2, .075, .022, .6], [x - .27, y + .17, .088, 0, .6]], 14)); H = shape(d, "hornB"); H["pts"] = [p[:4] for p in H["pts"]]
    for i in ids(d, "^(chest|withers|neck|neckBase|throat|scapula)$"): over(d, i, pat="shag", color="@mane")
    grow(d, "neck", 1, 1.15, 1.15); hangs(d, "ruffN", [(.72, .93, .07), (.66, .95, .11), (.6, .88, .14), (.53, .9, .16), (.46, .86, .18)], [.26, .34, .4, .44, .46], .062, "@mane", "neck", -.02); hangs(d, "ruffC", [(.7, .84, 0), (.62, .74, 0)], [.3, .34], .07, "@mane", "neck", -.02, False)
    hangs(d, "ruffS", [(.4, .8, .2), (.33, .78, .215), (.26, .76, .22), (.19, .74, .22)], [.42, .4, .34, .27], .06, "@mane"); hangs(d, "skirt", [(.1 - .1 * i, .66, .2) for i in range(5)], [.2, .17, .16, .15, .14], .05, "@body")


@sp("mammals/takin", "mammals/muskox", "china india")
def takin():
    d = base("mammals/wildebeest"); d["shy"] = 7; drop(d, "^mane", "^band", "^tailTuft$", "^boss$", "^bridge$", "^hdewclaw$", "^beard"); lift(d, -.2, -.1)
    # an ox's barrel on short thick legs, the withers humped, the head a goat's blown up: a great swollen nose with a bald black tip
    slimmer(d, ("fore", "hind"), 1.25, 1, 1.45); grow(d, "belly", 1.05, 1.25, 1.2); grow(d, "barrel", 1.08, 1.25, 1.3); grow(d, "chest", 1.02, 1.05, 1.2); grow(d, "rump", 1.1, 1.3, 1.4); grow(d, "quarter", 1.05, 1.05, 1.35); grow(d, "slope", 1, 1.05, 1.3); grow(d, "neck", 1, 1.35, 1.5); grow(d, "crest", 1, 1.35, 1.6); grow(d, "hump", 1, 1, 1.25); grow(d, "brisket", 1, 1.15, 1.3)
    shorten(d, .92); snout(d, .86, 1, 1)
    for i in ids(d): s = shape(d, i); s.update(pat="shag") if s.get("pat") == "coarse" else None
    f = shape(d, "face"); a, b = f["a"], f["b"]; f.update(ra=.088, rb=.07); add(d, {"id": "noseArch", "type": "tube", "bone": "head", "k": .03, "color": "@face", "pts": [[a[0] + .02, a[1] + .045, 0, .05], [(a[0] + b[0]) / 2 + .075, (a[1] + b[1]) / 2 + .05, 0, .068], [b[0] + .035, b[1] + .01, 0, .06]]}); grow(d, "muzzle", .95, 1, .85); grow(d, "nose", 1, .9, .72)
    c = shape(d, "skull")["c"]; x, y = c[0] + .005, c[1] + .075; over(d, "horn", pts=curve([[x + .01, y, .035, .052], [x + .03, y + .012, .1, .05], [x + .015, y + .01, .18, .042], [x - .05, y + .025, .235, .031], [x - .14, y + .075, .25, .018], [x - .2, y + .14, .245, 0]], 16), up=[0, 1, 0]); add(d, {"id": "hornBase", "type": "ell", "bone": "head", "c": [x + .005, y - .005, 0], "r": [.055, .045, .08], "k": .02, "color": "@horn"})
    t = shape(d, "tail")["pts"]; x0, y0 = t[0][:2]; n = len(t); shape(d, "tail")["pts"] = [[x0 - .03 * i / (n - 1), y0 - .17 * i / (n - 1), 0, .042 - .02 * i / (n - 1)] for i in range(n)]
    hangs(d, "skirt", [(.42 - .13 * i, .68, .19) for i in range(8)], [.2, .19, .18, .17, .17, .16, .16, .15], .055, "@shade"); hangs(d, "bib", [(.72, .8, .05), (.62, .74, .07), (.53, .68, .08)], [.17, .19, .18], .06, "@shade", "neck")
    add(d, {"id": "backLine", "type": "tube", "op": "paint", "color": "@line", "kc": .03, "pts": [[.5, 1.17, 0, .035], [.2, 1.18, 0, .04], [-.3, 1.05, 0, .04], [-.68, .95, 0, .035]]})
    recolor(d, body="#c89c50", fore="#c89c50", cape="#cfa456", band="#c89c50", face="#a87c40", head="#b88c48", muzzle="#2e2622", leg="#6e5230", tail="#5a4228", belly="#8a6636", horn="#2e2824", ear="#6a4c2c", shade="#a87c3e", line="#6a4a28", nose="#171311", tuft="#5a4228", mane="#8a6636")
    d["coats"] = [{"name": "golden"}, {"name": "golden"}, {"name": "Mishmi, dark brown", "body": "#5e4630", "cape": "#7a5c3a", "face": "#3a2c22", "head": "#4a3828", "shade": "#4a3626", "belly": "#3a2c20", "leg": "#2e241c", "line": "#2a201a"}]; d["_coats"] = "COATS: the golden takin of the Qinling, the dark one of Burma and Assam"; d.pop("variants", None); d.pop("_variants", None)
    d["_about"] = ("THE TAKIN, Budorcas taxicolor (2027-01-01, " + BY + "): the goat-antelope that looks like an OX WITH A MOOSE'S NOSE, of the steep bamboo woods from Bhutan to the Qinling, 1.2 m at the shoulder and 350 kg; from the wildebeest's sculpt -- a deep barrel on short thick legs, humped at the withers, a shaggy oily coat that needs no rain cloak, a great SWOLLEN NOSE, and horns "
                   "that spring from the brow outward and turn back and up. The golden one of the Qinling is by some held to have worn the Golden Fleece; Bhutan's national beast, pieced together by a saint, they say, from a goat's head and a cow's bones. Coats: golden, dark brown.")
    return resized(d, 1.06)


if __name__ == "__main__": main()
