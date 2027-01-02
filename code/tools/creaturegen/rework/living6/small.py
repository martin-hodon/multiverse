# small.py (2027-01-01) -- the small ones: marsupials, insect-eaters, rodents, gliders. Rows on the nearest model but for the mara and the tenrec
import copy, random
from l6lib import *


def cut_tail(d, u, tip=.5, id="tail"):
    """the tail u of its length, its end drawn to a point"""
    s = shape(d, id); s["pts"] = s["pts"][:max(4, round(len(s["pts"]) * u))]; s["pts"][-1][3] *= tip


def plump(d, fx, fy, fz, parts=("rump", "loin", "chest")):
    for i in parts: grow(d, i, fx, fy, fz)


# ---- marsupials ------------------------------------------------------------------------------------------------------
@look("mammals/bilby", "bandicoot", "the eastern barred bandicoot of Victoria and Tasmania, 32 cm: a long pointed nose for digging out beetles, SHORT ears beside the bilby's, a short thin tail, pale bars across the rump", "australia", .84, body="#94795a", front="#987e60", head="#927858", cheek="#b8a080", ear="#a88874", earRim="#8e745a", leg="#a08a6e", foot="#c8b8a0", tail="#cdbfa8", muzzle="#b09474", bar="#ded0b2")
def bandicoot(d):
    ear_fin(d, .7, .48, .7); drop(d, "earBase"); cut_tail(d, .62); ends(d, "tail", .55, .45); over(d, "tail", bands=None, hair=None); plump(d, 1, .95, 1.02)
    for i in range(4): x = -.045 - .028 * i; paints(d, f"bar{i}", "ell", "@bar", .003, c=[x, .17, .046], r=[.0055, .05, .03], rot=[0, 0, 22], mirror=True)


@look("mammals/kinkajou", "cuscus", "the spotted cuscus of New Guinea and Cape York, 45 cm, a slow woolly climber of the night forest: round-faced, ears lost in the wool, great orange eyes with a slit of a pupil, the male cream splashed with rust; the last half of its tail is bare skin and holds on like a hand", "australia seasia", 1.05, body="#e2d4b6", head="#dccaa8", back="#dccaa6", belly="#f0e8d4", leg="#d8c6a4", limb="#dccaa6", tail="#e0d0b0", muzzle="#dcb8a0", muzzleC="#dcb0a0", ear="#d8c8a8", earIn="#d8b8a0", eye="#c8641c", nose="#d88c84", paw="#d8a08e", dark="#dccaa6", blot="#9a5228", bare="#d8947c")
def cuscus(d):
    drop(d, "^ear", "spine"); d["sculpt"]["eyes"] = {**d["sculpt"]["eyes"], "pupil": "slit", "r": .0125}; rng = random.Random(4); plump(d, 1.02, 1.08, 1.08, ("rump", "barrel", "chest")); grow(d, "cheek", 1.05, 1.1, 1.15)
    for i in range(26):
        a = math.radians(rng.uniform(10, 165)); paints(d, f"blot{i}", "sphere", "@blot", .006, c=[rng.uniform(-.17, .09), .215 + .1 * math.sin(a), .1 * math.cos(a)], r=rng.uniform(.012, .024))
    over(d, "tail", bands=[[.5, 1, "@bare"]])


# ---- insect-eaters ---------------------------------------------------------------------------------------------------
@look("mammals/mole", "golden mole", "the Cape golden mole, 11 cm, no mole at all but the elephant's far cousin in a mole's shape: no eye, no ear and no tail to be seen, a leathery wedge of a nose, two great claws to a hand, and a fur that shines bronze and green", "africa", .85, body="#6e5432", front="#6e5432", head="#74583a", cheek="#8a6c46", belly="#6a5236", leg="#6a5034", foot="#c8a898", palm="#c8a898", muzzle="#c49a8c", pad="#c49a8c", nose="#c89488", chin="#a8886a", eye="#74583a", lid="#74583a", tail="#6e5432")
def golden_mole(d):
    drop(d, "^tail", "^mclaw[034]$", "^whiskers$"); d["sculpt"]["eyes"]["r"] = .0003
    for i in ("rump", "loin", "chest", "skull", "neck"): over(d, i, wet=.45)
    plump(d, .96, 1.1, 1.06); s = shape(d, "snout"); s["ra"] *= 1.5; s["rb"] *= 1.9; s["b"][0] -= .014; drop(d, "^tooth$", "^whiskerPad$"); over(d, "noseTip", c=[.1115, .0255, 0], r=[.0035, .0042, .0062]); grow(d, "jaw", .8); move(d, "jaw", -.012, 0, 0)
    for i in ("mclaw1", "mclaw2"): P = shape(d, i)["pts"]; o = P[0][:3]; shape(d, i)["pts"] = [[*(o[j] + (p[j] - o[j]) * 1.5 for j in range(3)), p[3] * 1.7] for p in P]


@look("mammals/shrew", "solenodon", "the solenodon of Hispaniola and Cuba, 30 cm, a shrew grown as large as a rabbit and the last of its line since the dinosaurs: a long limber NOSE on a joint of gristle, long claws, a bare scaly tail, and a bite that is venomous as a snake's", "mesoamerica", 3.5, body="#5a3a24", front="#8a5a34", head="#9a6a3e", cheek="#b08a5a", flank="#8a5c36", belly="#a87c50", muzzle="#c8968a", pad="#c89a8c", nose="#d0948a", chin="#b08a68", ear="#c0948a", earIn="#d0a89c", leg="#8a6a50", foot="#c8a090", hand="#c8a090", tail="#b89a8e", claw="#d8c8b0")
def solenodon(d):
    snout(d, 1.22, .95, .9); ear_fin(d, 1.4, 1.5, 1.4); plump(d, 1, 1.05, 1.05); drop(d, "tailUnder"); ends(d, "tail", 1.3, 1.6)
    for i in ("rump", "loin", "chest", "neck", "skull"): over(d, i, hair=1.0, pat="agouti")
    for f, n in (("toeF", 4), ("toeH", 5)):
        for i in range(n): s = shape(d, f"{f}{i}"); a, b = s["a"], s["b"]; u = [b[j] - a[j] for j in range(3)]; s["ra"] *= 1.5; s["rb"] *= 1.5; add(d, horned(f"{f}{i}c", [[*b, .0005], [b[0] + u[0] * 1.2, b[1] + .0002, b[2] + u[2], .0004], [b[0] + u[0] * 2.2, .0003, b[2] + u[2] * 1.3, 0]], "@claw", bone=s["bone"], sides=5))


# ---- rodents ---------------------------------------------------------------------------------------------------------
@look("mammals/hamster", "gopher", "the pocket gopher of the American plains, 20 cm: a digger with fur-lined pockets in its cheeks, yellow teeth that stay outside the closed lips, eyes and ears next to nothing, long claws; its mounds dot every prairie", "northamerica mesoamerica", 1.5, body="#7a5636", front="#7e5a3a", head="#76543a", cheek="#8a6a48", belly="#b89a74", muzzle="#6a4a34", pad="#a88a70", chin="#b8a084", nose="#a87870", ear="#5a4232", earIn="#7a5a4a", leg="#8a6a50", foot="#d8b8a8", hand="#d8b8a8", tail="#c8a090", claw="#ece0cc")
def gopher(d):
    drop(d, "flash", "stripe", "crown", "cheekW"); ear_fin(d, .6, .35, .6); d["sculpt"]["eyes"]["r"] *= .62; plump(d, 1.06, .92, .95); over(d, "tail", pts=[[-.064, .046, 0, .0042], [-.078, .037, 0, .0036], [-.09, .027, 0, .003], [-.1, .02, 0, .0018]])
    add(d, {"id": "incisorU", "type": "ell", "bone": "head", "c": [.0872, .0372, .0017], "r": [.0016, .0058, .0016], "rot": [0, 0, 10], "k": .0004, "color": "@tooth", "mirror": True}); add(d, {"id": "incisorL", "type": "ell", "bone": "head", "c": [.0835, .0295, .0015], "r": [.0014, .005, .0014], "rot": [0, 0, -14], "k": .0004, "color": "@tooth", "mirror": True})
    for i, z in enumerate((.0165, .019, .0215, .0238)): add(d, horned(f"dig{i}", [[.039, .003, z, .0011], [.046, .0034, z + (z - .02) * .3, .0009], [.0525, .0006, z + (z - .02) * .5, 0]], "@claw", bone="footFL", sides=5))


@look("mammals/jerboa", "kangaroo rat", "the kangaroo rat of the American deserts, 12 cm and a longer tail: a jerboa's life a continent away, hopping on two long feet, SMALL round ears, a white bar over the thigh; it never drinks in its life", "northamerica", 1.12, body="#b8905c", head="#b48c5a", cheek="#f2ecdf", tail="#8a6a46", tuftB="#5a4632", tuftW="#6a523a", stripe="#f4f0e6", ear="#a08058", earIn="#caa890", face="#4a382a")
def kangaroo_rat(d):
    ear_fin(d, .62, .36, .62); grow(d, "hipStripe", 1.3, 1.2, 1); grow(d, "haunch", 1.05, 1.02, 1.08); grow(d, "cranium", 1.08, 1.05, 1.12); paints(d, "maskBar", "ell", "@face", .0015, bone="head", c=[.071, .0885, .005], r=[.0035, .004, .004], mirror=True)


@look("mammals/jerboa", "springhare", "the springhare of South and East Africa, 40 cm, a rodent built like a small kangaroo: long ears, tiny forepaws held to the breast, a thick BUSHY TAIL with a black end; by lamplight its eyes bound across the veld like thrown coals", "africa", 3.1, body="#b4834e", head="#b0804e", cheek="#c09464", muzzle="#a87a4c", ear="#9a6e44", earIn="#d0a890", leg="#c89a68", foot="#b88a5a", sole="#8a6644", tail="#b08050", tuftB="#1a1412", tuftW="#1a1412", stripe="#ecdcc0", nose="#3a2a24")
def springhare(d):
    for i in ("haunch", "torso"): grow(d, i, 1.02, 1.04, 1.02)
    ear_fin(d, 1, .92, .85); drop(d, "^tuft"); s = shape(d, "tail"); n = len(s["pts"]); s["hair"] = 1.0; s["bands"] = [[.74, 1, "@tuftB"]]
    s["pts"] = [[*p[:3], .0062 + .0042 * math.sin(math.pi * min(1, i / n * 1.1)) + (.002 if .2 < i / n < .9 else 0)] for i, p in enumerate(s["pts"])]; s["pts"][-1][3] = .002; snout(d, 1.12, 1.05, 1.05); d["sculpt"]["eyes"]["r"] *= .9


@look("mammals/jerboa", "jumping mouse", "the meadow jumping mouse of North America, 9 cm and a THREAD of a tail half as long again: a dark band down the back between yellow flanks, white below; it leaps two metres out of the grass and sleeps half the year", "northamerica", .8, body="#a87c42", head="#9a7040", cheek="#c49a5a", muzzle="#a88252", ear="#6a5236", earIn="#a88a74", leg="#d8b488", foot="#e0c8b0", sole="#d0b8a0", tail="#8a745c", stripe="#a87c42", dark="#4e3a28")
def jumping_mouse(d):
    drop(d, "^tuft"); ear_fin(d, .6, .36, .62); ends(d, "tail", .7, .3); s = shape(d, "tail"); s["pts"][-1][3] = .0004; s.pop("bands", None); paints(d, "backBand", "tube", "@dark", .003, pts=[[-.03, .068, 0, .009], [-.005, .084, 0, .01], [.02, .094, 0, .009]]); paints(d, "napeBand", "tube", "@dark", .003, bone="neck", pts=[[.02, .096, 0, .008], [.04, .108, 0, .006]])


@look("mammals/rat", "cane rat", "the greater cane rat or grasscutter of the African reeds, half a metre and 5 kg: thickset and blunt-nosed, in coarse speckled bristles, a short tail; the best-liked bush meat of West Africa, now kept in hutches", "africa", 2.0, body="#6e5634", front="#745c3a", head="#6a5436", cheek="#8a7048", muzzle="#7a6244", belly="#c8b48c", ear="#6a5240", earIn="#8a7060", leg="#6a5236", foot="#5a4634", hand="#5a4634", tail="#6e5842", tooth="#e08a34", nose="#4a382c")
def cane_rat(d):
    plump(d, .98, 1.38, 1.5); grow(d, "belly", 1, 1.3, 1.4); grow(d, "neck", 1.1, 1.3, 1.35); grow(d, "skull", 1, 1.15, 1.25); grow(d, "cheek", 1, 1.15, 1.2); snout(d, .72, 1.1, 1.5); ear_fin(d, .7, .5, .7); cut_tail(d, .45, .3); drop(d, "^ring")
    s = shape(d, "snout"); s["ra"] *= 1.2; s["rb"] *= 1.7
    for i in ("rump", "loin", "chest", "neck", "skull"): over(d, i, hair=1.0, pat="coarse")


@look("mammals/house-mouse", "spiny mouse", "the Cairo spiny mouse, 11 cm, of stony Egypt and the Near East: sandy gold over white, large ears, a pointed face, and a back of stiff SPINES it leaves in the mouth of whatever catches it, skin and all, and grows anew", "nile neareast", 1.3, body="#b8884e", front="#ba8c54", head="#b08450", cheek="#d0aa78", belly="#f4efe4", chin="#f4efe4", muzzle="#c09a68", ear="#8a7468", earIn="#b09a90", leg="#c8a884", foot="#ecd8cc", hand="#ecd8cc", tail="#a88a78", spine="#7a5a38", white="#f6f2ea")
def spiny_mouse(d):
    drop(d, "^ring"); ear_fin(d, 1.25, 1.2, 1.25); rng = random.Random(2); paints(d, "earSpot", "ell", "@white", .0008, bone="head", c=[.021, .028, .009], r=[.0025, .004, .003], mirror=True)
    for i in range(70):
        x = rng.uniform(-.034, .004); a = math.radians(rng.uniform(-75, 75)); e = math.sqrt(max(.05, 1 - ((x + .015) / .022) ** 2)); y, z = .024 + .0152 * e * math.cos(a), .0146 * e * math.sin(a)
        add(d, horned(f"spine{i}", [[x + .0008, y - .0012 * math.cos(a), z - .0012 * math.sin(a), .00032], [x - .0022, y + .0008 * math.cos(a), z + .0008 * math.sin(a), .00028], [x - .0058, y + .0013 * math.cos(a), z + .0013 * math.sin(a), 0]], "@spine", bone="body", mirror=False, sides=3))


@sp("mammals/mara", "mammals/agouti", "southamerica")
def mara():
    d = base("mammals/agouti"); d["shy"] = 16; drop(d, "^cape", "^rumpP$", "^tail$"); lift(d, .062, .04)
    # a hare's head on a small antelope's legs
    grow(d, "rump", .95, .98, 1.02); grow(d, "barrel", .95, .95, 1); grow(d, "chest", 1, 1.1, 1.08); ear_fin(d, 1.0, 2.1, .9); s = shape(d, "ear"); s.pop("corners", None); snout(d, .72, 1.2, 1.35); head_scale(d, .9); [grow(d, i, 1, 1.15, 1.15) for i in ("face", "snout", "cheek")]; d["sculpt"]["eyes"]["r"] *= 1.35
    for i in ("gaskin", "forearm"): s = shape(d, i); s["ra"] *= 1.12
    add(d, paint("skirt", [-.155, .36, 0], [.07, .055, .1], "@dark", .012)); add(d, paint("rumpW", [-.215, .255, 0], [.05, .05, .1], "@rumpC", .008)); add(d, paint("flankO", [.02, .235, .06], [.11, .022, .03], "@rust", .02, mirror=True)); add(d, paint("cheekO", [.235, .31, .03], [.035, .016, .02], "@rust", .008, "head", mirror=True))
    add(d, {"id": "tail", "type": "ell", "bone": "body", "c": [-.222, .268, 0], "r": [.012, .008, .008], "k": .006, "color": "@dark"})
    recolor(d, body="#8c8274", head="#8c8072", muzzle="#9a8a76", rumpC="#f4efe2", belly="#efe6d4", ear="#8a7a68", earIn="#c8a898", leg="#8a7a66", foot="#5a4a3c", lip="#d8ccb8", dark="#2e2a28", rust="#b07a46", eye="#2a1a10")
    d["coats"] = [{"name": "grey and rust"}]
    d["_about"] = ("THE MARA, Dolichotis patagonum, the Patagonian hare that is no hare (2027-01-01, " + BY + "): a guinea pig's cousin grown into a small antelope of the dry pampas, 45 cm high, from the agouti's sculpt -- LONG THIN LEGS, tall ears, a blunt face with long lashes, a grizzled back "
                   "ending in a black skirt over a WHITE RUMP. Pairs keep together for life, one on watch while the other eats; many pairs put their young in one den. It walks, gallops and bounces off on all fours at once. Not found north of the Argentine.")
    return d


@look("mammals/capybara", "paca", "the lowland paca of the American rain forest, 65 cm and 9 kg, by river banks at night: a round brown body, large eyes, and four ROWS OF WHITE SPOTS down each side; the finest meat of the forest, eaten by kings and presidents", "mesoamerica southamerica", .52, body="#6a3e24", head="#6a4028", muzzle="#7a5638", belly="#ece0cc", ear="#8a6450", earIn="#b08a78", leg="#7a5840", foot="#a88470", lip="#e6d8c2", nose="#5a3e34", spot="#f0e6d2", web="#8a6450", gland="#6a4028")
def paca(d):
    drop(d, "gland"); grow(d, "face", 1, .9, 1.05); grow(d, "cheek", 1.1, 1.2, 1.5); snout(d, .86); d["sculpt"]["eyes"]["r"] *= 1.5; grow(d, "rump", 1, 1.05, 1.02); paints(d, "under", "ell", "@belly", .03, c=[.02, .27, 0], r=[.42, .07, .2]); paints(d, "cheekW", "ell", "@belly", .015, bone="head", c=[.64, .44, .07], r=[.1, .035, .03], mirror=True)
    for r, (y, n, x0, sl) in enumerate(((.53, 8, .2, -.03), (.465, 11, .27, 0), (.4, 11, .27, .02), (.345, 7, .2, .03))):
        for i in range(n): u = i / (n - 1); paints(d, f"sp{r}_{i}", "ell", "@spot", .006, c=[x0 - .66 * u * (1 if n > 8 else .8), y + sl * math.sin(math.pi * u), .2], r=[.024 if i % 3 else .034, .0115, .09], mirror=True)


@look("mammals/dormouse", "chinchilla", "the chinchilla of the cold Andes of Chile and Peru, 28 cm: the thickest fur of any land beast, sixty hairs to a root, silver blue; great bare round ears, whiskers as long as a hand, a bushy tail; trapped nearly to the last for coats", "southamerica", 2.0, body="#8c949e", front="#9aa0a8", head="#8a929c", cheek="#aab0b6", belly="#f0f0ee", muzzle="#9aa0a6", pad="#c8c8c8", chin="#f0f0ee", nose="#c09a9a", ear="#8a8288", earIn="#b8a0a4", leg="#9aa0a6", foot="#d8cccc", hand="#d8cccc", tail="#7c838c", tailTip="#5a6068", ring="#8a929c", mask="#8a929c", tip="#5a6068", tipW="#6a7078")
def chinchilla(d):
    drop(d, "mask", "eyeRing"); plump(d, .95, 1.16, 1.18); grow(d, "neck", 1, 1.2, 1.2); ear_fin(d, 1.6, 1.9, 1.6); cut_tail(d, .72, .7); ends(d, "tail", 1.6, 1.9); over(d, "tail", hair=1.0); d["sculpt"]["eyes"]["r"] *= 1.15; grow(d, "belly", 1, 1.1, 1.15)
    for i in ("rump", "loin", "chest", "neck", "skull"): over(d, i, hair=.8, pat="agouti")
    w = shape(d, "whiskers"); w["len"] = [v * 1.9 for v in w["len"]]


@look("mammals/gerbil", "degu", "the degu of central Chile, 17 cm: yellow-brown with a pale ring at the eye, a BLACK BRUSH at the tail's end, orange teeth; whole villages of it run about under the matorral by day", "southamerica", 1.55, body="#7e6444", front="#84694a", head="#7c6444", cheek="#a88e66", belly="#d8c498", muzzle="#8a7250", ear="#6e625c", earIn="#9a8a84", leg="#9a8260", foot="#c8bcae", hand="#c8bcae", tail="#6a5238", tailD="#3a2c20", ring="#d0b888", tooth="#e08a34", tip="#16120f")
def degu(d):
    plump(d, 1, 1.08, 1.1); ear_fin(d, 1.3, 1.35, 1.3); s = shape(d, "tail"); n = len(s["pts"]); s["pts"] = [[*p[:3], p[3] * .75 if i < n * .6 else .0032 + .0028 * math.sin(math.pi * (i / n - .6) / .42)] for i, p in enumerate(s["pts"])]; s["pts"][-1][3] = .0012; s["bands"] = [[.62, 1, "@tip"]]; s["hair"] = .8


@look("mammals/squirrel", "giant squirrel", "the Indian or Malabar giant squirrel, 40 cm and a tail of 60: MAROON AND BLACK over cream, the largest of all the tree squirrels; it lives in the crowns and leaps six metres from tree to tree, hardly ever touching the ground", "india", 1.85, {"tufts": False}, body="#6a2a1e", front="#7a3424", head="#7a3626", cheek="#d8b48a", belly="#eedcba", muzzle="#dcbc94", pad="#e4c8a4", chin="#f0e0c4", ear="#5a241a", earIn="#a86a50", leg="#e2c49a", foot="#b89474", tail="#241614", tailT="#8a4a34", nose="#c88a80", ring="#c89a74", black="#1c1210", tuft="#6a2a1e")
def giant_squirrel(d):
    for i in ("arm",): over(d, i, color="@front")
    paints(d, "cape", "ell", "@black", .012, c=[.035, .165, 0], r=[.055, .03, .07], rot=[0, 0, 25]); paints(d, "rumpB", "ell", "@black", .014, c=[-.095, .125, 0], r=[.05, .06, .07]); ear_fin(d, 1.05, .85, 1.1); paints(d, "crownB", "ell", "@black", .006, bone="head", c=[.145, .225, 0], r=[.03, .012, .02], rot=[0, 0, -10]); paints(d, "bib", "ell", "@belly", .01, c=[.09, .085, 0], r=[.04, .035, .035])


@look("mammals/vole", "mountain beaver", "the sewellel of the wet forests from California to British Columbia, 35 cm, called a beaver though it is none: the oldest rodent living, a dark round digger with hardly a tail, a white spot under each ear, long whiskers and claws; it stacks ferns to dry before its burrow", "northamerica", 3.1, body="#4a3424", front="#4e3828", head="#4a3526", cheek="#5e4634", belly="#6e5a46", muzzle="#5a4432", pad="#8a7462", chin="#7a6652", nose="#8a6a60", ear="#4a382c", earIn="#8a7468", leg="#54402f", foot="#b09a8a", hand="#b09a8a", tail="#4a3424", white="#e8dccb", claw="#d8cab4")
def mountain_beaver(d):
    plump(d, 1, 1.06, 1.1); cut_tail(d, .3, .5); drop(d, "tailUnder"); ear_fin(d, .8, .8, .8); paints(d, "earSpot", "ell", "@white", .001, bone="head", c=[.031, .0325, .012], r=[.0026, .0028, .004], mirror=True); grow(d, "skull", 1, 1.05, 1.12); w = shape(d, "whiskers"); w["len"] = [v * 1.3 for v in w["len"]]
    for i, z in enumerate((.0088, .0102, .0118, .0132)): add(d, horned(f"dig{i}", [[.0235, .0022, z, .0007], [.0272, .0024, z + (z - .011) * .3, .0006], [.0305, .0004, z + (z - .011) * .5, 0]], "@claw", bone="footFL", sides=5))


@look("mammals/beaver", "Castoroides", "EXTINCT: the giant beaver of Ice Age North America, as long as a black bear, 2.2 m and 100 kg, until some twelve thousand years ago: gnawing teeth 15 cm long with blunt ends, for water weeds and not for trees, longer legs for its body and a NARROWER tail than a beaver's. It built no dams that anyone has found", "deep", 2.15, body="#4a3222", tail="#3a302a", tooth="#c8742e")
def castoroides(d):
    over(d, "paddle", c=[-.565, .05, 0], r=[.2, .02, .036], rot=[0, 0, 12]); grow(d, "chest", 1, 1.08, 1.05); grow(d, "muzzle", 1.1, 1.05, 1.05); grow(d, "cheek", 1.1, 1.1, 1.15); drop(d, "^incisor")
    add(d, horned("gnawU", [[.478, .158, .012, .011], [.5, .125, .012, .0105], [.5, .092, .012, .0095], [.494, .074, .012, .007]], "@tooth", up=[1, 0, 0], aspect=.8)); add(d, horned("gnawL", [[.455, .118, .01, .009], [.478, .098, .01, .0085], [.484, .084, .01, .005]], "@tooth"))


@look("mammals/beaver", "Palaeocastor", "EXTINCT: a beaver of dry land, 40 cm, that lived like a prairie dog in Nebraska 25 million years ago and dug the DEVIL'S CORKSCREWS, burrows that wind two metres down in a perfect spiral, with its front teeth; short ears, strong claws, a thin round tail", "deep", .42, body="#8a6a48", front="#8e6e4c", head="#86664a", cheek="#a08260", belly="#c8ac84", muzzle="#8a6e54", leg="#846648", foot="#6a5240", tail="#7a5e44", ear="#6a5038", claw="#d8cab0")
def palaeocastor(d):
    drop(d, "paddle", "web"); add(d, {"id": "tailThin", "type": "cone", "bone": "tail", "a": [-.36, .115, 0], "b": [-.52, .035, 0], "ra": .034, "rb": .014, "k": .02, "color": "@tail", "pat": "agouti"}); plump(d, 1.02, .9, .9); grow(d, "belly", 1, .9, .9); ear_fin(d, 1.1, 1.3, 1.1)
    for i, z in enumerate((.072, .084, .096, .108)): add(d, horned(f"dig{i}", [[.262, .018, z, .007], [.296, .021, z + (z - .09) * .3, .006], [.325, .003, z + (z - .09) * .5, 0]], "@claw", bone="footFL", sides=5))


# ---- of their own kind -----------------------------------------------------------------------------------------------
@look("mammals/chipmunk", "treeshrew", "the common treeshrew of Malaya, Sumatra and Java, 18 cm: a squirrel's body with a long POINTED SNOUT, no whiskers to speak of, a pale bar at the shoulder, a full tail held straight; neither shrew nor squirrel but near kin of ours, and fond of fermented nectar", "seasia", 1.6, body="#5e4c36", front="#64503a", rump="#7a4a2a", head="#5e4c38", cheek="#7a664c", belly="#b8864e", muzzle="#6a5640", pad="#a08a74", chin="#c0a078", nose="#8a5e54", ear="#8a6e5c", earIn="#a88a78", leg="#64503a", foot="#6a5644", hand="#6a5644", tail="#5a4a36", tailE="#7a6a50", pale="#dcc090", dark="#5e4c36", brownS="#5e4c36")
def treeshrew(d):
    circles(d, "tail")
    drop(d, "^stripe", "^face", "pouch", "^whiskers$"); snout(d, 1.55, .95, .9); ear_fin(d, 1.05, .8, 1.15); paints(d, "shoulderBar", "ell", "@pale", .0015, c=[.03, .05, .022], r=[.0028, .016, .012], rot=[0, 0, -18], mirror=True); ends(d, "tail", 1.3, 1.5)


@look("mammals/flying-squirrel", "colugo", "the Sunda colugo or flying lemur, 38 cm, which neither flies nor is a lemur: a dog's small face with huge eyes, and a cloak of skin from chin to finger ends to the TIP OF THE TAIL, the widest sail any mammal has; it glides a hundred and fifty metres and hangs on a trunk like a patch of lichen", "seasia", 2.7, body="#7e806e", front="#82846f", head="#84836f", cheek="#98947e", belly="#c89a6e", muzzle="#98907a", pad="#a89884", chin="#b8a88c", ear="#b08a7a", earIn="#c8a090", leg="#84836f", foot="#b09880", hand="#b09880", claw="#3a322a", tail="#7a7a68", tailD="#6a6a58", skin="#86846e", ring="#4a463a", fleck="#d8d8c0", eye="#5a2e14")
def colugo(d):
    snout(d, 1.3, 1.05, 1.0); ear_fin(d, .9, .75, .9); rng = random.Random(7); drop(d, "cheekW"); d["sculpt"]["eyes"]["r"] *= 1.1
    s = shape(d, "tail"); s["pts"] = [[*p[:3], p[3] * (.4 - .15 * i / 8)] for i, p in enumerate(s["pts"][:7])]; s["pts"][-1][3] = .002
    E = [[-.056, .047, .018], [-.05, .046, .03], [-.075, .046, .027], [-.1, .0465, .02], [-.125, .047, .01], [-.139, .0475, .002]]
    for sd in ("L", "R"): z = 1 if sd == "L" else -1; add(d, {"id": "tailSail" + sd, "type": "fin", "bone": "tail", "root": [[-.045, .0475, 0], [-.09, .0475, 0], [-.138, .0475, 0]], "edge": [[x, y, q * z] for x, y, q in E], "thick": .0009, "color": "@skin", "n": 24, "across": 4})
    for i in range(40): paints(d, f"fleck{i}", "sphere", "@fleck", .0012, c=[rng.uniform(-.065, .055), .066, rng.uniform(-.022, .022)], r=rng.uniform(.0025, .006))


@sp("mammals/tenrec", "mammals/hedgehog", "africa")
def tenrec():
    d = copy.deepcopy(load("mammals/hedgehog")); S = d["shape"]
    # a hedgehog's coat on another stock altogether: longer in the snout, the quills finer and standing in a crest
    for s in S:
        if s.get("color") == "#a8947c" or s.get("color") == "#120c0a": s["c"] = [s["c"][0] + .016, s["c"][1] - .003, 0]
        if s.get("color") == "#120c0a": s["r"] *= .72; s["color"] = "#5a3a34"
        if s.get("type") == "cone" and s.get("bone") == "head": s["b"] = [.176, .032, 0]; s["rb"] *= .75
        for a, b in (("#4a3b2e", "#1e1a18"), ("#9b8669", "#a88e5c"), ("#9c8870", "#2a2420"), ("#6f5b48", "#3a3028"), ("#a8947c", "#4a3c30"), ("#5a4838", "#4a3a30")):
            if s.get("color") == a: s["color"] = b
    d["coat"].update(len=.017, r=.0019, gap=.0078, tip="#3a3026", base="#1a1614", dark=.3, darkTip="#14100e", face=.8, rise=.75, skirt=-.35)
    w = next(s for s in S if s.get("type") == "whiskers"); w["at"][0] += .01
    for i, (pts, bone) in enumerate((([[.132, .0565, 0, .0052], [.112, .078, 0, .0056], [.088, .092, 0, .006]], "head"), ([[.08, .083, .034, .0055], [.03, .09, .046, .0065], [-.03, .088, .048, .0062], [-.07, .07, .042, .005]], "body"))):
        S.append({"id": f"stripe{i}", "type": "tube", "op": "paint", "bone": bone, "pts": pts, "kc": .002, "color": "#e8cc74", **({"mirror": True} if i else {})})
    # ...and along them the barbed yellow quills that make the streaks
    M = S[0]; c, r = M["c"], M["r"]; rng = random.Random(5)
    for k, (az0, n) in enumerate(((0, 15), (34, 16), (66, 15))):
        for i in range(n):
            u = .78 - 1.55 * i / (n - 1); a = math.radians(az0); e = math.sqrt(1 - u * u); p = [c[0] + r[0] * u, c[1] + r[1] * e * math.cos(a), c[2] + r[2] * e * math.sin(a)]; N = [(p[j] - c[j]) / r[j] ** 2 for j in range(3)]; l = math.hypot(*N); N = [v / l for v in N]
            for m in (-1, 1):
                q = [p[0], p[1], p[2] + m * .0022]; T = [q[j] + N[j] * .011 - (rng.uniform(.014, .021) if j == 0 else rng.uniform(-.003, .003)) for j in range(3)]
                S.append({"id": f"quill{k}_{i}{'a' if m < 0 else 'b'}", "type": "horn", "bone": "body", "pts": [[q[j] - N[j] * .004 for j in range(3)] + [.0015], [(q[j] + T[j]) / 2 + N[j] * .003 for j in range(3)] + [.0014], T + [0]], "color": "#ecd070", "sides": 4, **({"mirror": True} if k else {})})
    sk = d["skeleton"]; sk["legs"]["color"] = "#3a2e28"; sk["legs"]["footColor"] = "#8a6a58"
    d["scale"] = None; d.pop("scale")
    d["_about"] = ("THE LOWLAND STREAKED TENREC, Hemicentetes semispinosus of Madagascar's eastern rain forest (2027-01-01, " + BY + "), from the sculpted hedgehog: no relation of it, but of the elephants and the golden moles, come by the same quills on its own. 15 cm, BLACK STRIPED WITH YELLOW, a long thin snout for earthworms, a ruff of barbed quills behind "
                   "the head that it drives into an enemy's nose; and a patch of them on the back that it rubs together, calling its young in ultrasound as a cricket sings.")
    return d


if __name__ == "__main__": main()
