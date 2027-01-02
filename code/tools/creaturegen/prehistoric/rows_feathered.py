"""The feathered two-legged ones kept as rows (rowlib.py): egg thieves that were none, the one-clawed, the humped giant with the bill."""
from rowlib import *

D = "dinosaurs/"
C, G, T = (D + n for n in ("citipati", "gallimimus", "therizinosaurus"))


def plumage(back, neck, under, tip, skin, **o):
    return {**{k: back for k in ("back", "rump", "thigh", "tail", "cov", "gcov", "sec", "prim", "tert", "wpad", "covTip")}, "neck": neck, "collar": neck, "head": skin, "cheek": skin, "crown": neck, "under": under, "vent": under, "throat": under, **{k: tip for k in ("tailTip", "gcovTip", "secTip", "primTip", "tertTip")}, **o}


NK = r"^(neck|head)/|^body/neck$"
def fan(x, y, long, wide, n=8, w=.05, color="@fan", tip="@fanTip"):   # a fan of plumes at the tail's end, flat
    return [{"id": f"fan{s}", "type": "feathers", "rows": [{"at": [x + .22 * long * (1 - u), y, .002 * k], "to": [x - long * (.55 + .45 * (1 - u)), y + .02 * long, k * wide * u], "w": w, "up": [0., 1., 0.], "bone": "tail"} for u in (.02, .3, .6, .85, 1.0)], "n": n, "outline": "round", "up": [0., 1., 0.], "camber": .05, "curve": -.05, "seed": 21, "color": color, "tip": tip, "jitter": .08, "vary": .15} for s, k in (("L", 1), ("R", -1))]


row(C, "oviraptor", "Oviraptor philoceratops, Late Cretaceous (75-71 Ma) of Mongolia: 1.6 m; found in 1923 on a nest and named egg thief, though the eggs were its own; a deep short parrot's head with two points in the palate, and above the nose only a low rough crest.", .88,
    colors=plumage("#7a5638", "#a8825a", "#e0cfae", "#3a281c", "#b09070", casque="#8c6a4e", casqueHi="#8c6a4e", eye="#d8a030", bill="#4a3e34", billLo="#4a3e34"), drop=r"casque\d",
    shapes=[ell("lowCrest", [.575, 1.575, 0], [.04, .022, .014], "@casque", .012, -28)])
row(C, "gigantoraptor", "Gigantoraptor erlianensis, Late Cretaceous (96-90 Ma) of Inner Mongolia: 8 m long, 3.5 m at the hip, 2 tonnes -- an egg-thief's kin thirty times too big; long slender legs, a toothless beak, a head without a crest; giant rings of eggs half a metre long are laid to its kind.", 4.35,
    build=[legs(.95, 1.1), {"on": NK, "at": [.26, 1.16, 0], "by": [1.1, 1.18, .95]}, {"on": "^head/", "at": [.53, 1.64, 0], "by": .84}], colors=plumage("#5a5248", "#8a7e6c", "#c8bea6", "#2e2a26", "#9a6c58", eye="#c88a30"), drop=r"casque\d")
row(C, "anzu", "Anzu wyliei, Late Cretaceous (68-66 Ma) of the Dakotas and Montana: 3.5 m, the chicken from hell, named for a feathered demon of Mesopotamia; a tall thin rounded crest like a cassowary's, large sharp claws, a long tail ending in a fan.", 1.85,
    build=[{"on": NK, "at": [.26, 1.06, 0], "by": [1.08, 1.12, .92]}], colors=plumage("#26343e", "#3e6a86", "#a8b4b4", "#dfe4e0", "#4a86a8", casque="#c8a03a", casqueHi="#e6cc74", eye="#e06a2a", fan="#26343e", fanTip="#dfe4e0"), drop=r"casque\d tailFeather[LR]",
    shapes=[ell("crestA", [.57, 1.69, 0], [.085, .08, .012], "@casque", .02, -10), ell("crestB", [.54, 1.745, 0], [.07, .06, .009], "@casqueHi", .012, -14), fan(-.9, .94, .42, .2)])
row(C, "caudipteryx", "Caudipteryx zoui, Early Cretaceous (125 Ma) of Liaoning in China: 80 cm, peacock-sized, one of the first dinosaurs found with true feathers -- short arms with a fringe of vaned quills too small to fly, a stub of a tail with a banded fan to spread, long runner's legs and a little square beaked head.", .5,
    build=[legs(.95, 1.12), {"on": r"tailBone", "at": [-.21, 1.09, 0], "by": [.62, 1, 1]}, {"on": "^head/", "at": [.49, 1.56, 0], "by": [1.05, .92, 1]}], colors=plumage("#9a6a3a", "#b88a54", "#ecdfc2", "#f0e6d0", "#a87a4a", eye="#2a1a10", bill="#5a4a3a", billLo="#5a4a3a", fan="#6a3e24", fanTip="#f0e6d0", band="#f0e6d0"), drop=r"casque\d tailFeather[LR]",
    shapes=[fan(-.68, 1.05, .5, .24, 7, .06), *[ell(f"fanBand{i}", [x, 1.05, 0], [.03, .05, .3], "@band", 0, bone="tail", op="paint", kc=.01) for i, x in enumerate((-.85, -.98))]])
WING = r"wing gcov pcov cov plume[AB] forearm handClaw\d "
row(G, "mononykus", "Mononykus olecranus, Late Cretaceous (70 Ma) of Mongolia: 1.2 m, a slim downy runner with owl-like hearing whose arms had shrunk to stubs with one stout claw each, enough to break open termites' nests; a small head with tiny teeth.", .265,
    build=[{"on": NK, "at": [.51, 2.11, 0], "by": [1.1, .72, 1]}, {"on": "^head/", "at": [.84, 3.2, 0], "by": [1.25, 1.25, 1.3]}, {"on": "^head/.*Bill", "at": [.96, 3.25, 0], "by": [.55, 1.1, .9]}, {"on": "^body/(trunk|breast|belly|back)", "at": [0, 1.95, 0], "by": [1, .9, .85]}], colors=plumage("#8c6844", "#a88258", "#ecdcb8", "#5a3e28", "#a88258", eye="#1a120c", bill="#a88a64", billLo="#a88a64", crown="#6a4a30", arm="#a88258", thumb="#e0cfa4"), drop=WING,
    shapes=[{"id": "stub", "type": "cone", "bone": "wingL", "color": "@arm", "a": [.3, 1.86, .24], "b": [.52, 1.66, .27], "ra": .085, "rb": .065, "k": .05, "mirror": True}, horn("thumb", [.5, 1.68, .27], [.68, 1.62, .27], [.76, 1.42, .27], .055, "@thumb", "wingL")])
BACK = [(-1.25, 2.02), (-.94, 2.4), (-.7, 2.6), (-.47, 2.74), (-.24, 2.85), (0, 2.93), (.18, 3.02)]
row(T, "deinocheirus", "Deinocheirus mirificus, Late Cretaceous (70 Ma) of Mongolia: 11 m and 6 tonnes; for fifty years only its arms were known, 2.4 m long. Then it turned out a humped giant -- tall spines carry a hump over the hips, the long low head ends in a broad duck's bill, the hands have big blunt claws to pull up water plants, and it ate fish too.", 1.78,
    build=[{"on": "^head/", "at": [.84, 4.15, 0], "by": [1.75, .85, .95]}, {"on": "^head/.*Bill", "at": [1.35, 4.12, 0], "by": [1, .8, 1.15]}], colors={**plumage("#6e5a3e", "#8a7350", "#c4b084", "#3e3222", "#9a8460"), "arm": "#7a6444", "leg": "#6a5a44", "bill": "#4a4234", "billLo": "#5a5040", "hump": "#4a3a28", "humpTip": "#a8603a", "claw": "#8a7c62", "clawTip": "#4a4234"}, drop=r"bigClaw\d",
    shapes=[sail("hump", BACK, [.1, .5, .74, .8, .66, .36, .04], "@hump", "body", .26, .2, .25, tip="@humpTip", tipAt=.7, fair=.08), ell("spoon", [1.72, 4.16, 0], [.2, .055, .2], "@bill", .05), ell("spoonLow", [1.68, 4.08, 0], [.18, .035, .17], "@billLo", .03),
            [horn(f"hook{i}", [1.33, 1.56, z], [1.5, 1.53, z], [1.64, 1.38, z], .06, "@claw", "wingL", tip="@clawTip", tipAt=.6) for i, z in enumerate((.68, .76, .84))]])

if __name__ == "__main__": save()
