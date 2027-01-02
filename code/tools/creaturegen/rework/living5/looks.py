# looks.py (2027-01-01) -- kinds near enough to one we have to be a row of its `variants`: each is the base's sculpt reshaped with the same
# helpers as a species (l5lib.py), and only what differs from the base is written (creatures.js sculptOver).
#   python3 rework/living5/looks.py [names]        writes the rows named (none: all) into their assets and build-checks them
import copy
from l5lib import *

LOOKS = {}
STAY = {"hoverfly"}   # (a look of its base in the same company, not a species the world casts: creatures.js ownKinds)


def look(path, name, note, scale=1.0, params=None, **colors):
    """a variant's function: it reshapes a copy of the base in the base's own metres; note: what `_variants` says of it"""
    def keep(f): LOOKS[name] = (path, note, scale, params, colors, f); return f
    return keep


def differing(a, b):
    """the sculpt of `b` as shapes over `a`'s by id"""
    A = {s["id"]: s for s in a["sculpt"]["shape"] if "id" in s}; B = {s["id"]: s for s in b["sculpt"]["shape"] if "id" in s}; rows = []
    for s in b["sculpt"]["shape"]:
        o = A.get(s.get("id"))
        if o is None: rows.append(s); continue
        d = {k: v for k, v in s.items() if o.get(k) != v} | {k: None for k in o if k not in s}
        if d: rows.append({"id": s["id"], **d})
    out = {"shape": rows + [{"id": i, "drop": True} for i in A if i not in B]} if rows or set(A) - set(B) else {}
    return out | {k: v for k, v in b["sculpt"].items() if k != "shape" and a["sculpt"].get(k) != v}


def write(name):
    path, note, scale, params, colors, f = LOOKS[name]; file = REPO + f"assets/creatures/{path}.json"; d = creaturefold.read(file); n = copy.deepcopy(d); f(n); sc = tidy(differing(d, n), 8)
    d["variants"] = {**(d.get("variants") or {}), name: {**({"own": True} if name not in STAY else {}), **({"scale": scale} if scale != 1 else {}), **({"params": params} if params else {}), "colors": colors, **({"sculpt": sc} if sc else {})}}
    words = d.get("_variants") or "VARIANTS:"; d["_variants"] = words if f" {name} (" in words else words + ("" if words.endswith(":") else ";") + f" {name} ({note})"
    creaturefold.write(file, d); check("creatures/" + path)


def paints(d, id, kind, color, kc, **kw): return add(d, {"id": id, "type": kind, "op": "paint", "color": color, "kc": kc, **kw})


def tint(d, **by):
    """the shapes whose ids match, in another colour of the table: tint(d, sock="^cannon|^knee")"""
    for col, pat in by.items():
        for i in ids(d, pat): over(d, i, color="@" + col)


# ---- hoofed and furred ----------------------------------------------------------------------------------------------
def unwoolled(d, k):
    """the llama without its fleece: neck and trunk thinner by k, the face grey, the underside white"""
    for i, f in (("chest", (.96, .94, .9)), ("barrel", (1, .9, .88)), ("belly", (1, .8, .88)), ("rump", (1, .94, .94)), ("neckBase", (.95, .95, .86)), *((f"neck{i}", (1, .86 * k, .8 * k)) for i in range(5))): grow(d, i, *f)
    tint(d, belly="^belly$", muzzle="^face$|^jaw$|^brow$", inner="^lip"); paints(d, "under", "ell", "@belly", .05, c=[-.05, .72, 0], r=[.45, .12, .25]); paints(d, "bibP", "tube", "@belly", .03, pts=[[.5, .9, 0, .12], [.57, 1.15, 0, .07], [.64, 1.4, 0, .05]])


@look("mammals/llama", "guanaco", "the wild herd of Patagonia and the high Andes from which the llama was bred: cinnamon, the underside white, the face grey, slim without the fleece", .95, body="#a86c40", muzzle="#6e665e", ear="#7c7268", leg="#c49a70", tail="#8a5630", tuft="#7a4a2a", belly="#f2eadc", inner="#e8e0d4", pad="#b08a64")
def guanaco(d): unwoolled(d, 1)


@look("mammals/llama", "vicuna", "the small wild cousin, 85 cm at the shoulder, golden fawn with a long white bib at the breast; its wool was the Inca's alone", .74, body="#c48e56", muzzle="#d2a878", ear="#c8985e", leg="#d8b88c", tail="#c48e56", tuft="#e8dcc4", belly="#f8f2e4", inner="#f0e6d4", pad="#c8a070")
def vicuna(d):
    unwoolled(d, .86); slimmer(d, ("fore", "hind"), .88, 1, .86); snout(d, .9)
    add(d, {"id": "bib", "type": "ell", "c": [.49, .8, 0], "r": [.07, .17, .09], "rot": [0, 0, 8], "k": .05, "kc": .03, "color": "@belly", "hair": 1.0})


@look("mammals/ram", "mouflon", "the wild sheep of Corsica, Sardinia and the Near East, 75 cm at the shoulder: no wool but short red-brown hair, a pale saddle, white muzzle, socks and rump, heavy horns", .86, body="#6e3e22", fleeceB="#4a2a18", head="#6a3e26", muzzle="#e4d8c4", ear="#7a5034", leg="#3a2418", tail="#2e1c12", dirt="#e8decc", saddle="#d8ccb8", sock="#ece2d0", horn="#a08a66", earIn="#b89a80")
def mouflon(d):
    for s in shapes(d):
        if s.pop("fleece", None) and isinstance(s.get("r"), list): s["r"] = [s["r"][0], s["r"][1] * .88, s["r"][2] * .74]
    for i in ("fleece", "fleeceChest", "fleeceRump"): grow(d, i, .97, .92, .9)
    for i in ("legWool", "sleeve", "thighWool", "hsleeve"): grow(d, i, .85, 1, .8)
    drop(d, "^dag"); tint(d, sock="^h?cannon$|^h?pastern$", dirt="^breech$"); grow(d, "fleeceNeck", 1.1, .9, .9)
    paints(d, "saddle", "ell", "@saddle", .07, c=[-.12, .8, .2], r=[.06, .17, .16], rot=[0, 0, 14], mirror=True); paints(d, "saddleF", "ell", "@saddle", .06, c=[-.03, .7, .2], r=[.05, .07, .12], rot=[0, 0, -30], mirror=True)
    h = shape(d, "horn"); o = h["pts"][1]; h["pts"] = [[o[j] + (p[j] - o[j]) * (1.18 if p[2] > 0 else 1) for j in range(3)] + [p[3] * 1.05] + p[4:] for p in h["pts"]]


@look("mammals/jackal", "dhole", "the red pack dog of India, China and the Malay forests, 50 cm at the shoulder: foxy red, a short thick muzzle, rounded ears, a black brush; the pack whistles", 1.2, body="#a2623a", head="#9a5a34", saddle="#7c4828", leg="#a46c44", foot="#c08a5c", muzzleC="#8a4e2c", mask="#c48450", throat="#ecdcc4", chestc="#e8d4b8", belly="#ecdcc4", ear="#9a5428", earIn="#f0e6d4", tail="#1e1613", tip="#14100e", lip="#ece0cc", eye="#a8742a")
def dhole(d):
    snout(d, .84, 1.06, 1.1); oval_ear(d, .068, .027, [-.12, .93, .34], [.5, .1, -.86], wide=.5); s = shape(d, "tail"); s["pts"] = [[*p[:3], p[3] * (1.15 + .35 * math.sin(math.pi * i / (len(s["pts"]) - 1))), *p[4:]] for i, p in enumerate(s["pts"])]; s["hair"] = 1.0


@look("mammals/cat", "wildcat", "the European wildcat of the old forests: a quarter larger than the house cat, heavy-headed, grey-brown with faded stripes and a THICK BLUNT tail, ringed, its end black", 1.25, body="#8a7a62", head="#877861", front="#8a7a62", belly="#c8b494", muzzle="#dccfb8", ear="#85765e", leg="#8e7c60", foot="#9a8868", tail="#857660", ring="#2c241c", eye="#a8a848", nose="#c08078", dark="#1c1814")
def wildcat(d):
    s = shape(d, "tail"); n = len(s["pts"]); s.pop("thin", None); s["pts"] = [[*p[:3], max(.0155, p[3] * 1.1), *p[4:]] for p in s["pts"]]; s["hair"] = 1.0; P = s["pts"]
    paints(d, "tailEnd", "tube", "@dark", .002, bone="tail1", pts=[[*p[:3], .03] for p in P[-4:]])
    for i, k in enumerate((.42, .58, .72)): paints(d, f"tailRing{i}", "tube", "@ring", .002, bone="tail1", pts=[[*p[:3], .026] for p in P[int(n * k):int(n * k) + 2]])
    for i, f in (("chest", 1.06), ("rump", 1.05)): grow(d, i, 1, 1.05, f)


@look("mammals/vole", "lemming", "the Norway lemming of the fells, 13 cm: rounder, ears lost in the fur, a stump of a tail, black and golden; in its great years the hills run with them", 1.3, body="#b8823a", front="#3a2a1c", head="#241a14", cheek="#c89a50", belly="#dcc08a", muzzle="#3a2a1e", pad="#b89058", chin="#d8bc88", ear="#3a2a1e", leg="#b08848", tail="#a87c3c", patch="#1e1612")
def lemming(d):
    for i in ("rump", "loin", "chest", "neck"): grow(d, i, 1, 1.07, 1.1)
    ear_fin(d, .6, .5, .6); s = shape(d, "tail"); s["pts"] = s["pts"][:6]; drop(d, "tailUnder"); paints(d, "nape", "ell", "@patch", .004, c=[.02, .047, 0], r=[.018, .012, .013]); paints(d, "backLine", "ell", "@patch", .003, c=[-.02, .053, 0], r=[.03, .008, .005])


@look("mammals/golden-lion-tamarin", "marmoset", "the common marmoset of eastern Brazil, 18 cm and a longer tail: marbled grey, the tail ringed, a white blaze and WHITE TUFTS standing from the ears; it gnaws bark for gum", .78, body="#857a6c", belly="#948a7c", rump="#7c7164", mane="#5a4c40", face="#b09480", hand="#6e645a", tail="#b0a698", tailBase="#8a8072", leg="#857a6c", foot="#6e645a", ring="#3a332d", tuft="#f4f0e8")
def marmoset(d):
    for i in ("maneBase", "maneCheek", "maneNape", "maneMantle"): grow(d, i, .9, .82, .84)
    add(d, {"id": "earTuft", "type": "ell", "bone": "head", "c": [.116, .18, .026], "r": [.008, .015, .008], "rot": [-25, 0, 8], "k": .003, "kc": .002, "color": "@tuft", "hair": 1.0, "mirror": True})
    for i in range(9):
        a = math.radians(-60 + i * 25); add(d, horned(f"tuft{i}", [[.117, .18, .025, .0028], [.114 + .01 * math.sin(i * 2.1), .18 + .017 * math.sin(a + .6), .036 + .009 * math.cos(a)  , .0018], [.11 + .014 * math.sin(i * 2.1), .18 + .029 * math.sin(a + .5), .043 + .015 * math.cos(a), 0]], "@tuft", sides=4))
    paints(d, "blaze", "ell", "@tuft", .0015, bone="head", c=[.15, .187, 0], r=[.01, .006, .009])
    P = shape(d, "tail")["pts"]; step = 3
    for i in range(1, len(P) - 1, step): paints(d, f"ring{i}", "sphere", "@ring", .0012, bone="tail", c=P[i][:3], r=.0098)


@look("mammals/capuchin", "squirrel monkey", "the lively little one of the South American forest, 30 cm, in troops of fifty and more: a white mask round the eyes, a BLACK MUZZLE, golden forearms, a black tip to the tail", .68, body="#86806a", belly="#e6dcc0", cream="#f4f0e6", cap="#5e5e4c", face="#f0e0d0", ear="#f0e4d6", hand="#e0a428", tail="#7c7662", limb="#d8a438", leg="#d8a438", foot="#e0a428", muzz="#1c1818", eye="#3a2410")
def squirrel_monkey(d):
    tint(d, muzz="^muzzle$|^snout|^lip$", body="^neck$|^hoodShoulder$|^hoodArm$|^heel$"); over(d, "hoodChest", color="@belly"); grow(d, "jaw", .85); move(d, "muzzle", -.004, 0, 0); move(d, "snout", -.004, 0, 0); grow(d, "capPoint", .6)
    for i, n in (("arm", 2), ("thigh", 9)): P = shape(d, i)["pts"]; paints(d, i + "Gold", "tube", "@limb", .01, bone=shape(d, i)["bone"], mirror=True, pts=[[*p[:3], p[3] * 1.3] for p in P[n if i == "arm" else len(P) // 2:]])
    shape(d, "tail")["bands"] = [[.8, 1, "@muzz"]]; shape(d, "tail")["hair"] = .7


# ---- feathered ------------------------------------------------------------------------------------------------------
@look("birds/goose", "Egyptian goose", "the fox goose of the Nile, painted in every tomb: buff, a chestnut mask round the eye and a spot on the breast, the wing white before green and black", .84, back="#9a7c5a", under="#d6c8ac", rump="#4a3a2e", vent="#d8a86a", neck="#cdb898", head="#d8cbb4", crown="#c8b698", cheek="#dcd0ba", throat="#e0d6c2", chin="#dcd0ba", bill="#d88a90", billLo="#d88a90", thigh="#cdbb9c", leg="#e08a84", web="#d87a78", tail="#2a221e", tailTip="#2a221e", cov="#f0ece2", covTip="#f0ece2", gcov="#8a5a3a", gcovTip="#9a6a44", sec="#3e5e48", secTip="#3e5e48", tert="#8a5230", tertTip="#9a6238", prim="#1e1c1c", primTip="#141212", wpad="#94724e", eye="#d8742a", patch="#6e3a20")
def egyptian_goose(d):
    e = d["sculpt"]["eyes"]["at"]; paints(d, "mask", "ell", "@patch", .003, bone="head", c=[e[0], e[1] - .001, e[2]], r=[.019, .015, .016], mirror=True); paints(d, "spot", "ell", "@patch", .008, c=[.2, .2, 0], r=[.05, .035, .035])
    s = shape(d, "neck"); s["pts"] = [[*p[:3], p[3] * (1 if i == 0 else .82), *p[4:]] for i, p in enumerate(s["pts"])]; grow(d, "skull", .95)
    for i in ("upperBill", "lowerBill"): s = shape(d, i); x = s["pts"][0][0]; s["pts"] = [[x + (p[0] - x) * .84, *p[1:]] for p in s["pts"]]


@look("birds/duck", "merganser", "the goosander, the fishing duck of clear rivers and lakes, the drake: long and low, white flushed with salmon, a green-black head drawn out behind in a crest, a NARROW RED BILL hooked and toothed like a saw", 1.1, flank="#f6efe2", back="#1e2122", breast="#f8f0e2", head="#14382c", rump="#8e9294", tail="#8e9294", wing="#f4f0e8", tert="#1e2122", prim="#242426", spec="#f4f0e8", bar="#f4f0e8", bill="#c02a22", nail="#1a1414", belly="#f6ece0", eye="#4a1e12")
def merganser(d):
    drop(d, "curl", "ring"); tint(d, head="^neck$")
    for i in ("bill", "lowerBill"): s = shape(d, i); x, y = s["pts"][0][:2]; s["pts"] = [[x + (p[0] - x) * 1.1, y + (p[1] - y) * .9, p[2], p[3] * .66, p[4] * (1.15 if i == "bill" else 1)] for p in s["pts"]]
    s = shape(d, "nail"); s["pts"] = [[.324, .241, 0, .004, 1], [.328, .237, 0, .003, 1], [.327, .231, 0, 0, 1]]
    for i in range(7): a = -14 + 12 * i; c = [.18, .276 - .008 * (i % 2), 0]; L = .05 + .012 * math.sin(i); add(d, horned(f"crest{i}", [[c[0] + .02, c[1], 0, .012], [c[0] - L * .5, c[1] + L * .35 * math.sin(math.radians(a)), .003 * (i % 3 - 1), .008], [c[0] - L, c[1] - .012 + L * .6 * math.sin(math.radians(a)), .006 * (i % 3 - 1), 0]], "@head", mirror=False, sides=5))
    grow(d, "hull", 1.06, .95, .94)


@look("birds/ibis", "crested ibis", "Nipponia nippon, toki, of the rice fields of Japan and China: white with a breath of rose, the bare face and legs red, a shaggy white crest falling over the neck, the black bill tipped with red", 1.28, back="#f4ece6", under="#f6efe9", rump="#f2e4dc", vent="#f6efe9", neck="#f6efe9", head="#f6efe9", crown="#f6efe9", cheek="#c8362a", throat="#c8362a", bill="#22201f", billLo="#22201f", thigh="#f6efe9", leg="#b4463a", tail="#f0d4c8", tailTip="#f0d4c8", cov="#f2e8e2", covTip="#f0e4dc", gcov="#f0e0d8", gcovTip="#f0dcd2", sec="#efcfc2", secTip="#efcfc2", prim="#eec4b6", primTip="#ecbcae", tert="#f0dcd2", tertTip="#f0dcd2", wpad="#f0e4dc", eye="#d8a030", red="#c8362a")
def crested_ibis(d):
    paints(d, "faceRed", "ell", "@red", .003, bone="head", c=[.158, .392, 0], r=[.016, .013, .03]); paints(d, "billTip", "sphere", "@red", .004, bone="head", c=[.285, .285, 0], r=.022)
    for i, (x, y, L, a) in enumerate(((.132, .408, .07, 205), (.126, .402, .085, 218), (.12, .394, .09, 228), (.116, .385, .085, 238), (.112, .376, .07, 246))):
        u = [math.cos(math.radians(a)), math.sin(math.radians(a))]
        for z in (0, .007): add(d, horned(f"plume{i}{'s' if z else ''}", [[x + .006, y, z, .006], [x + u[0] * L * .5, y + u[1] * L * .42, z * 1.3, .0045], [x + u[0] * L, y + u[1] * L, z * 1.6, 0]], "@crown", mirror=bool(z), sides=5))
    for i in ("tibia", "tarsus"): grow(d, i, 1.15)


@look("birds/starling", "myna", "the common myna, the town bird of India and Southeast Asia, now of half the warm world: brown, black-headed, bill, legs and the bare skin behind the eye yellow, a white patch in the wing", 1.15, back="#6a4630", under="#8a6248", rump="#6a4630", vent="#f0ebe0", neck="#1e1a1a", head="#1a1718", crown="#161415", cheek="#1a1718", throat="#1e1a1a", bill="#f0b020", billLo="#e8a818", thigh="#8a6248", leg="#e8b428", tail="#1e1a18", tailTip="#f0ebe0", cov="#6a4630", covTip="#6e4a34", gcov="#5e3e2a", gcovTip="#5e3e2a", sec="#3a2a20", secTip="#3e2e24", prim="#241c18", primTip="#1a1412", tert="#5a3c2a", tertTip="#5a3c2a", wpad="#6a4630", eye="#8a3a1a", patch="#f0ebe0", bare="#f0b020")
def myna(d):
    drop(d, "^spk", "^wingP", "^gloss"); over(d, "sppcov", color="@patch"); e = d["sculpt"]["eyes"]["at"]
    paints(d, "wingPatch", "ell", "@patch", .0015, bone="wpadL", c=[-.031, .054, .028], r=[.011, .003, .012], rot=[0, 0, 24], mirror=True)
    paints(d, "bare", "ell", "@bare", .0008, bone="head", c=[e[0] - .004, e[1] - .0005, e[2]], r=[.007, .0034, .006], rot=[0, 0, 8], mirror=True); paints(d, "breastDark", "ell", "@neck", .005, c=[.036, .076, 0], r=[.016, .012, .03])


@look("birds/eagle", "bateleur", "the short-tailed eagle of the African savanna, rocking on the wind like a rope-walker: black, the back and the STUMP OF A TAIL chestnut, face and feet coral red, the flight feathers silver to a black edge", .8, brown="#1a191d", dark="#17161a", warm="#2a282c", gold="#1c1b1f", beak="#2a2426", cere="#d8321e", remex="#cfcbc4", tip="#141316", tail="#8a4422", tailTip="#7a3a1c", foot="#d8381e", pale="#e8e4dc", head="#17161a", face="#d8321e", mantle="#8a4422", eye="#3a2014")
def bateleur(d):
    tint(d, mantle="^back$|^rump$"); grow(d, "nape", 1.05, 1.15, 1.2); grow(d, "crown", 1, 1.2, 1.15); s = shape(d, "tail")
    s["rows"] = [{**r, "to": [r["at"][j] + (r["to"][j] - r["at"][j]) * (.42 if j == 0 else .62) for j in range(3)]} for r in s["rows"]]


@look("birds/gull", "great skua", "the bonxie of the northern and polar coasts, a pirate that robs gulls in the air and dives at any head near its nest: dark brown, barrel-chested, a hooked black bill, a white flash in the wing", .98, back="#4e3c2c", under="#6a5440", rump="#4e3c2c", vent="#5e4a38", neck="#6e5640", head="#46362a", crown="#382a20", cheek="#4e3c2e", throat="#6a5440", bill="#1e1a18", billLo="#1e1a18", thigh="#5e4a38", leg="#1c1a1a", web="#1c1a1a", tail="#2e241c", tailTip="#2a201a", cov="#54402e", covTip="#80664a", gcov="#4a382a", gcovTip="#7a6046", sec="#3a2c22", secTip="#4a382a", prim="#241c17", primTip="#1a1410", tert="#42332a", tertTip="#5a4634", wpad="#4a382a", red="#1e1a18", ring="#2a201a", eye="#2a1810", flash="#ece4d6")
def skua(d):
    drop(d, "^wingP"); over(d, "sppcov", color="@flash"); grow(d, "breast", 1.05, 1.1, 1.12); grow(d, "skull", 1, 1.06, 1.1)
    paints(d, "flash", "ell", "@flash", .006, bone="wpadL", c=[-.15, .176, .08], r=[.03, .011, .05], rot=[0, 0, 20], mirror=True)
    shape(d, "neckA")["pts"] = [[*p[:3], p[3] * 1.14, *p[4:]] for p in shape(d, "neckA")["pts"]]
    for i in ("upperBill", "lowerBill"): s = shape(d, i); s["pts"] = [[*p[:3], p[3] * 1.15, *p[4:]] for p in s["pts"]]


# ---- scaled ---------------------------------------------------------------------------------------------------------
def along(P, s):
    """a place on a snake's axis [x, y, z, r], s metres from its front, and its heading"""
    for a, b in zip(P, P[1:]):
        l = math.dist(a[:3], b[:3])
        if s <= l: return [a[j] + (b[j] - a[j]) * s / l for j in range(4)], [(b[j] - a[j]) / l for j in range(3)]
        s -= l
    return None


def length(P): return sum(math.dist(a[:3], b[:3]) for a, b in zip(P, P[1:]))


def over_back(c, u, back, phi, f=1.0):
    """a point on the skin there: `back` metres on toward the tail, `phi` degrees from the top toward its left (+) or right"""
    side = [-u[2], 0, u[0]]; a = math.radians(phi); return [c[0] + u[0] * back + side[0] * math.sin(a) * c[3] * f, c[1] + math.cos(a) * c[3] * f, c[2] + u[2] * back + side[2] * math.sin(a) * c[3] * f]


def bands(d, axis, color, step, w, s0=0.0, s1=1.0):
    """rings round a snake, each `w` long, every `step` metres between two shares of its length"""
    L = length(axis); s, i = s0 * L, 0
    while s < s1 * L: (c, u) = along(axis, s); paints(d, f"band{i}", "ell", color, w * .25, c=c[:3], r=[w / 2, c[3] * 1.4, c[3] * 1.4], rot=[0, math.degrees(math.atan2(-u[2], u[0])), 0]); s += step; i += 1


def fatter(d, f, head=1.0):
    """a snake thicker by f in the middle and as thin as before at its ends, still lying on the ground"""
    s = shape(d, "trunk"); n = len(s["pts"])
    for i, p in enumerate(s["pts"]): u = i / (n - 1); g = 1 + (f - 1) * min(1, u / .14) * min(1, (1 - u) / .2); p[1] += p[3] * (g - 1); p[3] *= g
    if head != 1:
        for q in shapes(d):
            if region(q) == "head" and q["id"] not in ("canthus",): map_shape(q, lambda p: [.27 + (p[0] - .27) * head, p[1] * head, p[2] * head * 1.08], head)
        e = d["sculpt"]["eyes"]; e["at"] = [.27 + (e["at"][0] - .27) * head, e["at"][1] * head, e["at"][2] * head * 1.08]; e["from"] = [.27 + (e["from"][0] - .27) * head, e["from"][1] * head, e["from"][2]]; drop(d, "^tongue|^fork", "canthus")
    return s["pts"]


@look("others/cobra", "king cobra", "Ophiophagus hannah, the longest of all venomous snakes, 4 m, reared as high as a man's hip: olive-brown with pale chevron bands, a long NARROW hood without spectacles; it eats other snakes and alone of them builds a nest", 2.65, {"spect": False, "mono": False}, body="#5a5232", head="#6a6040", belly="#d8c894", chin="#e8c868", throat="#dcc070", plate="#2e2a18", eye="#b08830", bandC="#c8b888")
def king_cobra(d):
    for i in ("hoodL", "hoodR"): s = shape(d, i); s["edge"] = [[p[0], p[1], p[2] * .6, *p[3:]] for p in s["edge"]]
    bands(d, shape(d, "trunk")["pts"], "@bandC", .05, .011, .06, .97)
    for i, y in enumerate((.3, .25, .2)): paints(d, f"neckBand{i}", "ell", "@bandC", .002, bone="hood" if y > .22 else "body", c=[.64, y, 0], r=[.032, .005, .05], rot=[0, 0, 25])


SLIM = {"girth": .74, "bars": False, "collar": False}


@look("others/snake", "black mamba", "the long, slender, swift one of the African savanna, 2.6 m: olive-grey, never black but for the INSIDE OF ITS MOUTH, a narrow coffin-shaped head", 1.75, SLIM, body="#6c6a5c", head="#63614f", belly="#cfccbc", plate="#63614f", mouth="#0e0c12", tongue="#0e0c12", eye="#1e1a16", fill="#6c6a5c")
def black_mamba(d): grow(d, "skull", 1.15, 1.08, .8); grow(d, "jaw", 1.12, 1, .78)


@look("others/snake", "green mamba", "its cousin in the trees of the African coast, 2 m, leaf-green over yellow-green", 1.3, {**SLIM, "girth": .68}, body="#4ea636", head="#54ac3a", belly="#c8dc7a", plate="#3a8a2a", mouth="#e8dcd8", eye="#8a7a2a", fill="#4ea636")
def green_mamba(d): black_mamba(d)


@look("others/viper", "puff adder", "the thick slow snake of all Africa's grassland, 1 m, that lies still in the path and swells and hisses: yellow-brown with dark chevrons pointing to the tail", 1.6, body="#b08a50", head="#a07a44", belly="#e0cc98", chin="#e4d4a4", lip="#dcc690", mark="#3a2614", plate="#5a3e20", eye="#b08a3a", edge="#e8d498")
def puff_adder(d):
    P = fatter(d, 1.45, 1.22); drop(d, "pz"); L = length(P); n = 24
    for i in range(n):
        s = L * (.06 + .88 * i / n); r = along(P, s)[0][3]
        for sd in (1, -1):
            for col, off, w in (("@edge", .0062, .0016), ("@mark", 0, .0036)):
                q = []
                for phi, back in ((0, .008), (38, .002), (72, -.006), (98, -.007)):
                    c, u = along(P, s); q.append([*over_back(c, u, back * r / .018 + off, phi * sd), w * r / .018])
                paints(d, f"chev{i}{'L' if sd > 0 else 'R'}{'e' if off else ''}", "tube", col, .0006, pts=q)
    for sd in (1, -1): paints(d, f"headBar{sd}", "tube", "@mark", .0006, bone="head", pts=[[.291, .009, .004 * sd, .002], [.28, .0085, .0095 * sd, .0025], [.266, .006, .011 * sd, .002]])


@look("others/viper", "Gaboon viper", "the heaviest viper there is, of the floor of the African rain forest, 1.5 m and as thick as an arm: a carpet of buff oblongs, purple-brown hourglasses and triangles that vanishes among dead leaves; a head like a leaf with two small horns on the snout, the longest fangs of any snake", 2.3, body="#8a6a58", head="#d2b694", belly="#c8b090", chin="#d8c4a4", lip="#cdb08c", mark="#3e2630", plate="#a8886c", eye="#b8a88a", pale="#dcc49c", tan="#a88468")
def gaboon_viper(d):
    P = fatter(d, 1.75, 1.5); drop(d, "pz"); L = length(P); n = 15
    for i in range(n):
        c, u = along(P, L * (.09 + .84 * i / n)); r = c[3]; top = over_back(c, u, 0, 0); k = r / .022
        paints(d, f"oblong{i}", "tube", "@pale", .0008, pts=[[top[j] + u[j] * t * k for j in range(3)] + [.0068 * k] for t in (-.008, .008)])
        e = along(P, L * (.09 + .84 * (i + .5) / n))
        if e: t = over_back(*e, 0, 0); paints(d, f"glass{i}", "sphere", "@mark", .001, c=t, r=.0085 * k)
        for sd in (1, -1):
            for m, (phi, rr, col) in enumerate(((88, .012, "@tan"), (76, .0068, "@mark"), (100, .0062, "@mark"))): paints(d, f"tri{i}_{m}{'L' if sd > 0 else 'R'}", "sphere", col, .001, c=over_back(c, u, 0, phi * sd), r=rr * k)
    paints(d, "headLine", "tube", "@mark", .0004, bone="head", pts=[[.3, .0125, 0, .0008], [.255, .012, 0, .001]])
    for sd in (1, -1): paints(d, f"eyeWedge{sd}", "tube", "@mark", .0008, bone="head", pts=[[.292, .0095, .0085 * sd, .0012], [.272, .006, .0155 * sd, .006]])
    add(d, horned("nasal", [[.302, .0095, .0025, .0014], [.305, .0125, .0034, .001], [.3045, .0145, .004, 0]], "@head"))


@look("others/green-iguana", "marine iguana", "the one lizard that grazes in the sea, black on the black lava of the Galapagos in heaps of hundreds, white with the salt it sneezes: a BLUNT short face, a high comb, a tail flattened to an oar", .82, back="#35322f", head="#3e3a36", throat="#4a433c", dewlap="#4a433c", dewlapRim="#2a2724", belly="#5a4a40", limb="#302d2a", toe="#282522", crest="#6e675e", shield="#4a453f", tub="#55504a", band="#1e1b19", bar="#7a3a2a", ear="#2a2623", eye="#6a4a2a", salt="#d8d4cc")
def marine_iguana(d):
    for i in ids(d): s = shape(d, i); (i in ("snout", "muzzle", "cutTop", "cutChin", "cutSide", "naris")) and move(d, i, -.02, 0, 0)
    for i in ("jaw",): s = shape(d, i); s["pts"] = [[min(p[0], .249 + (p[0] - .249) * .82), *p[1:]] for p in s["pts"]]
    drop(d, "dewlap"); grow(d, "headM", .95, 1.05, 1.15); s = shape(d, "tail"); s["pts"] = [[*p[:3], p[3] * (1 if i < 3 else .92), 1 if i < 3 else 1.6] for i, p in enumerate(s["pts"])]
    for i in ("crestN", "crestC", "crestB", "comb1", "comb2"):
        s = shape(d, i); R = s["root"]; y = lambda x: min(R, key=lambda q: abs(q[0] - x))[1]; s["edge"] = [[p[0], y(p[0]) + (p[1] - y(p[0])) * 1.35, *p[2:]] for p in s["edge"]]
    paints(d, "salt", "ell", "@salt", .004, bone="head", c=[.285, .148, 0], r=[.022, .008, .014])


SAND = dict(nape="#b0905e", crest="#a88a5a", back="#b29262", belly="#dccaa4", limb="#b09060", toe="#c0a272", tailPale="#c0a476", tailOrange="#b09060", tailDark="#8e7248", lip="#8a6e48", ear="#5e4830", eye="#c88a30", spot="#d8c090", flank="#c0a070")
NEITHER = {"male": False, "female": False}


@look("others/agama", "bearded dragon", "Pogona vitticeps of Australia's red inland, 50 cm: broad and flat, a fringe of spines along the flanks and a spiny BEARD under the jaw that it swells and blackens", 1.8, NEITHER, head="#b0905c", throat="#8a7048", beard="#54402c", spine="#d8c08e", barD="#8a6a40", **SAND)
def bearded_dragon(d):
    for i in ("trunkM", "trunkF", "trunkR", "belly"): grow(d, i, 1, .92, 1.4)
    grow(d, "headM", .9, 1.0, 1.12); grow(d, "jowl", 1.05, 1.1, 1.3); drop(d, "crest"); paints(d, "beard", "ell", "@beard", .0015, bone="nape", c=[.05, .0185, 0], r=[.013, .0045, .012])
    add(d, {"id": "pouch", "type": "ell", "bone": "nape", "c": [.049, .0198, 0], "r": [.009, .0042, .0085], "k": .0015, "color": "@beard", "pat": "rowscales"})
    sp_ = lambda id, c, u, L, bone, r=.0008: add(d, horned(id, [[c[j] - u[j] * .0008 for j in range(3)] + [r], [c[j] + u[j] * L for j in range(3)] + [0]], "@spine", bone=bone, sides=4))
    for i in range(9):                                     # (the beard's fringe, from under the chin round to behind the ear)
        u = i / 8; a = math.radians(20 + 75 * u); sp_(f"beard{i}", [.0585 - .0125 * u, .0172 + .004 * u, .0035 + .0068 * math.sin(a)], [-.35 - .3 * u, -.55 + .5 * u, .55 + .3 * u], .0034, "nape")
    for i in range(7): u = i / 6; sp_(f"nape{i}", [.0455 - .004 * abs(u - .4), .0262 + .0035 * u, .0098 - .0085 * u], [-.7, .45 + .3 * u, .6 - .5 * u], .0028, "nape")
    for i in range(15): x = .03 - .0042 * i; e = math.sqrt(max(.1, 1 - ((x - .002) / .05) ** 2)); sp_(f"flank{i}", [x, .0172, .0138 * e], [-.4, .15, .9], .0032, "chest" if x > .01 else "body")
    for i in range(7):
        for sd in (1, -1): x = .03 - .0095 * i; paints(d, f"bar{i}{sd}", "ell", "@barD", .0008, bone="chest" if x > .01 else "body", c=[x, .0262, .0045 * sd], r=[.0022, .004, .0034], rot=[0, 24 * sd, 0])


@look("others/agama", "frilled lizard", "Chlamydosaurus kingii of the woods of northern Australia and New Guinea, 85 cm, with its FRILL open: a ruff of orange skin on long bones of the tongue, thrown wide to either side as it gapes, then away on its hind legs", 3.0, NEITHER, head="#8e7a5c", throat="#b0946a", frill="#c8642c", frillB="#8e6a48", rib="#e0b060", **{**SAND, "back": "#8a7454", "nape": "#8a7454", "limb": "#86704f"})
def frilled_lizard(d):
    drop(d, "crest")
    for sd in (1, -1):                                     # (each half hangs on the neck from its top round to the throat)
        root = [[.0465 - .003 * abs(math.cos(a)), .0226 + .005 * math.cos(a), .0052 * math.sin(a) * sd] for a in (math.pi * i / 8 for i in range(9))]; E = []
        for i in range(41):
            a = math.pi * i / 40; R = .0335 * (.9 + .1 * math.sin(a)) * (1 + .045 * math.sin(a * 17)); E.append([.0425 - .0045 * math.sin(a) - .002, .0235 + R * .88 * math.cos(a), R * 1.08 * math.sin(a) * sd])
        add(d, {"id": "frillL" if sd > 0 else "frillR", "type": "fin", "bone": "nape", "root": root, "edge": E, "thick": .0004, "face": [1, 0, 0], "cup": .12, "color": "@frillB", "inner": "@frill", "n": 90, "across": 8, "pat": "rowscales"})
        for i in range(1, 8): a = math.pi * i / 8; R = .031; add(d, {"id": f"rib{i}{'L' if sd > 0 else 'R'}", "type": "tube", "bone": "nape", "pts": [[.046, .0226 + .005 * math.cos(a), .0052 * math.sin(a) * sd, .0006], [.0405 - .003 * math.sin(a), .0235 + R * .86 * math.cos(a), R * 1.02 * math.sin(a) * sd, .0003]], "color": "@rib", "k": .0003})


# ---- finned ---------------------------------------------------------------------------------------------------------
@look("sea/herring", "sardine", "Sardina pilchardus of the Mediterranean and the Atlantic coast, 20 cm: rounder than the herring, blue-green above, a row of dark spots along the silver flank; shoals, nets, grills and tins", .68, body="#cfd8d8", back="#2c6a6a", pale="#f2f0e8", fin="#a8a890", tail="#6a7a6a", spot="#1c3a44", gill="#5a6a6c")
def sardine(d):
    for s in shapes(d):
        if s["id"].startswith("trunk") and s["id"] not in ("trunk0", "trunk10"): s["r"][2] *= 1.12
    for i in range(8): x = .082 - .0175 * i; paints(d, f"spot{i}", "ell", "@spot", .0008, bone="body" if x > -.02 else "mid", c=[x, .0065, .013], r=[.0026, .0023, .012], mirror=True)


@look("sea/carp", "goldfish", "Carassius auratus, bred in the ponds of Song China from a grey-green crucian carp a thousand years ago and carried to Japan and Europe: 20 cm, red gold, no barbels", .34, {"wild": False, "ogon": True}, body="#e8601c", back="#d84a14", pale="#f4a040", lip="#f0a060", fin="#f07a2c", fin2="#f48a38", tail="#f07a2c", gill="#b04414", line="#d85a1c", dark="#1a0e08")
def goldfish(d): drop(d, "^barbel"); [s["r"].__setitem__(2, s["r"][2] * 1.1) for s in shapes(d) if s["id"].startswith("trunk")]


@look("sea/perch", "tilapia", "the Nile tilapia, the food fish of the river and the African lakes, drawn in the tombs in garden ponds: 35 cm, DEEP AND FLAT as a plate, olive-grey, faint bars, one long spiny fin down the back", 1.2, body="#8e9080", back="#565a4c", pale="#d8d4c0", bar="#6c7062", fin="#747868", fin2="#a87868", pect="#b8b09a", tail="#8a7c72", gill="#4a4e42", line="#70746a")
def tilapia(d):
    drop(d, "blotch"); tail = copy.deepcopy(shape(d, "caudal")); stretch(d, 1, 1.42, 1.05); d["sculpt"]["shape"] = [tail if s["id"] == "caudal" else s for s in shapes(d)]
    for i in ("trunk8", "trunk9", "trunk10"): grow(d, i, 1, .86, 1)
    for p in shape(d, "dorsal2")["pts"][:5]: p[0] += .026      # (the two back fins one)


# ---- six-legged -----------------------------------------------------------------------------------------------------
@look("others/fly", "hoverfly", "the marmalade hoverfly of every flower bed, 11 mm, a fly dressed as a wasp: it stands still in the air, cannot sting, and its young eat greenfly", 1.5, thorax="#7a6c3c", abdomen="#f0a420", side="#f0a420", midline="#171310", head="#d8a830", face="#f0cc50", eye="#6a2418", ant="#e0a030", leg="#e0a038", wing="#c4bea8", vein="#6a5838", mouth="#8a6a2a", stripe="#4a4022", haltere="#f0d060")
def hoverfly(d):
    drop(d, "seta", "^side$", "^midline$", "^ring", "^spine"); over(d, "abdomen", c=[-.00145, .00158, 0], r=[.00235, .00052, .00098]); grow(d, "eye", 1.08, 1.02, 1.1); over(d, "scutellum", color="@face")
    for i, (x, w) in enumerate(((-.00018, .0003), (-.00092, .00013), (-.00138, .00027), (-.00202, .0001), (-.00252, .00024), (-.0034, .0003))): paints(d, f"ring{i}", "ell", "@midline", 0, bone="abdomen", c=[x, .0018, 0], r=[w, .0008, .00125])


CUTTER = dict(head="#8a3c1c", crown="#7a3418", thorax="#8e401e", gaster="#7e3618", ring="#5e2610", leg="#8a441e", ant="#8a441e", mand="#4a1e0e", eye="#0e0a08")
CARRY = "the leafcutter of the American forests, Atta, 11 mm: rust-red, a great notched head, three pairs of spines on the back, long legs; it feeds no leaf to itself but to the fungus it farms underground"


def cutter(d):
    grow(d, "head", 1.12, 1.16, 1.3); grow(d, "crown", 1.05, 1.1, 1.3); grow(d, "gaster", .74, .8, .8); move(d, "gaster", .00034, 0, 0); drop(d, "^gRing"); d["sculpt"]["shape"] = [s for s in shapes(d)]
    for s in shapes(d):
        if s["id"] == "eye": s["c"][2] *= 1.28
    add(d, {"id": "notch", "type": "ell", "bone": "head", "op": "sub", "c": [.00182, .00252, 0], "r": [.0004, .00044, .00013], "k": .00018, "color": "@head"})
    for i, (x, y, l, a) in enumerate(((.00155, .00208, .0006, 70), (.00068, .00212, .00046, 95), (-.0002, .00186, .0006, 130))): c = math.cos(math.radians(a)); s_ = math.sin(math.radians(a)); add(d, horned(f"thorn{i}", [[x, y, .00022, .00009], [x + l * c * .6, y + l * s_ * .6, .00036, .00005], [x + l * c, y + l * s_, .00046, 0]], "@thorax", bone="body", sides=5))


@look("others/ant", "leafcutter", CARRY, 1.35, **CUTTER)
def leafcutter(d): cutter(d)


@look("others/ant", "leafcutter with a leaf", "the same, carrying its piece home over its head like a green sail", 1.35, **CUTTER, leaf="#4e9a34", leafLine="#a8cc78")
def leafcutter_leaf(d):
    cutter(d); o = [.0037, .0016]; E = [[-.0002, .0001], [-.0016, .0022], [-.0038, .0036], [-.0052, .0056], [-.0046, .0078], [-.0024, .0092], [.0004, .0094], [.0026, .0084], [.0036, .0062], [.0028, .0036], [.0012, .0016], [.0003, .0001]]
    lean = lambda p: [o[0] + p[0] * .5, o[1] + p[1] * .5, p[1] * .06]
    add(d, {"id": "leaf", "type": "fin", "bone": "head", "root": [lean([-.00015, -.0001]), lean([.0002, -.0001])], "edge": [lean(p) for p in curve(E, 40)], "thick": .00006, "face": [0, 0, 1], "color": "@leaf", "n": 60, "across": 6})
    for i, (a, b) in enumerate((([0, .0001], [-.0008, .0088]), ([-.0001, .003], [-.0036, .0058]), ([-.0002, .0035], [.0024, .0066]), ([-.0004, .0055], [-.003, .0082]))):
        m = [(a[j] + b[j]) / 2 for j in (0, 1)]; add(d, {"id": f"vein{i}", "type": "tube", "bone": "head", "pts": [[*lean(p), .00009 if i == 0 else .00007] for p in (a, m, b)], "color": "@leafLine", "k": 0})


if __name__ == "__main__":
    for name in sys.argv[1:] or LOOKS: write(name)
