"""The two-legged hunters kept as rows (rowlib.py): by skull, crest, arms, legs and back."""
from rowlib import *

D = "dinosaurs/"
A, G, R, C, L, K, B, V = (D + n for n in ("allosaurus", "giganotosaurus", "tyrannosaur", "carnotaurus", "dilophosaurus", "coelophysis", "baryonyx", "deinonychus"))
aH, gH, rH, cH, lH, kH, bH, vH = [2.62, 2.85, 0], [3.55, 4.1, 0], [3.6, 4.0, 0], [2.34, 2.44, 0], [2.18, 2.26, 0], [1.0, 1.02, 0], [2.95, 2.45, 0], [1.1, 1.15, 0]   # (the heads' joints)
aA, gA, rA, vA = [1.62, 1.85, .33], [2.4, 2.65, .5], [2.1, 2.7, .5], [.62, .71, .11]   # (the shoulders)
HORNS = "lacrimal nasalRidge "


def teeth(y, by): return {"on": "^head/tooth", "at": [0, y, 0], "by": [1, by, 1.1]}   # (longer, from the gum at y)


# ---- on the allosaur -----------------------------------------------------------------------------------------
row(A, "ceratosaurus", "Ceratosaurus nasicornis, Late Jurassic (153-148 Ma) of North America and Portugal: 6 m, the lesser hunter beside Allosaurus -- a tall blade of a horn on the nose, two small ones over the eyes, very long upper teeth, short four-fingered hands, a deep swimmer's tail, and a row of small bony knobs down the whole back, which no other big hunter has.", .72,
    build=[legs(1.5, .92), head(aH, [1.12, 1.12, 1.05]), teeth(2.72, 1.7), arms(aA, [.7, .7, .9]), {"on": "^tail/tail(Root|Ridge|Belly)?$", "at": [-.3, 2.25, 0], "by": [1, 1.18, 1]}],
    colors={**coat(("#8a5236", "#4a2c22", "#d6c09a", "#8a4a34")), "knob": "#3a241c"},
    shapes=[horn("nasalHorn", [3.26, 2.92, 0], [3.32, 3.12, 0], [3.4, 3.26, 0], .1, mirror=False, aspect=2.6, fair=.03), horn("lacrimal", [2.9, 2.95, .08], [2.92, 3.1, .1], [2.9, 3.2, .12], .06, aspect=1.8),
            [{**k, "pts": [[p[0], p[1] - .1, *p[2:]] for p in k["pts"]]} for k in knobs("allosaurus", "knob", [1.5 - .2 * i for i in range(26)], .07, "@knob", lambda x: "body" if x > -.35 else "tail")]], drop="nasalRidge")
row(A, "megalosaurus", "Megalosaurus bucklandii, Middle Jurassic (166 Ma) of England: the first dinosaur to be given a name, in 1824; 7 m, heavy and broad, a long low head without horns or ridges, strong short arms.", .8,
    build=[legs(1.6, .9), head(aH, [1.1, .98, 1.12]), arms(aA, [.85, .9, 1.15]), wide(1.12)], colors=coat(("#6e6248", "#443a2a", "#c6b68e", "#5a4e38")), drop=HORNS)
row(A, "torvosaurus", "Torvosaurus tanneri and gurneyi, Late Jurassic (165-148 Ma) of North America and Portugal: 9.5 m, among the biggest hunters of its time; a long heavy head with a kink before the nose and blade teeth as long as a hand, upper arms thick, the forearms hardly half as long.", 1.08,
    build=[legs(1.6, .88), head(aH, [1.3, 1.14, 1.2]), teeth(2.65, 1.9), {"on": "^fore", "at": [1.54, 1.5, .38], "by": .68}, wide(1.15)], colors=coat(("#5a4438", "#2e221c", "#bca486", "#7a3a2a")),
    shapes=[horn("lacrimal", [2.96, 2.86, .09], [2.98, 3.0, .1], [2.94, 3.06, .12], .06, aspect=2)], drop="nasalRidge")
row(A, "yangchuanosaurus", "Yangchuanosaurus shangyouensis, Middle to Late Jurassic (168-157 Ma) of Sichuan: 9 m, China's counterpart to Allosaurus -- a tall skull with a knob on the nose and rough ridges along it, low spines down the back, a tail half its length.", 1.02,
    build=[head(aH, [1.06, 1.22, 1]), arms(aA, [.85, .85, 1]), {"x": [[-4.8, -5.4], [-.4, -.4]]}], colors=coat(("#7c6a3a", "#3e3a20", "#d0c290", "#a8442c")),
    shapes=[ell("noseKnob", [3.36, 3.04, 0], [.09, .075, .05], "@horn", .03), ell("lacrimal", [2.87, 3.2, .085], [.1, .06, .035], "@horn", .025, 20, mirror=True),
            ridge("allosaurus", "backRidge", [("neck", 2.45, 1.7), ("body", 1.7, -.35), ("tail", -.35, -3.2)], lambda x: .1 + .08 * math.exp(-((x - .3) / 1.4) ** 2), "@back", "@ridge", thick=.05)])
row(G, "acrocanthosaurus", "Acrocanthosaurus atokensis, Early Cretaceous (115-110 Ma) of the American south: 11.5 m; spines on neck, back and tail up to half a metre tall carried a thick muscled ridge from the head to the tail, like a bison's hump drawn out; a long low head, a rough ridge over the eyes.", .9,
    colors={**coat(("#7a5a3c", "#47301f", "#ccb68c", "#8a3e26")), "crestHi": "#7e4628"},
    shapes=[ridge("giganotosaurus", "backRidge", [("neck", 3.5, 2.6), ("body", 2.6, -.5), ("tail", -.5, -5.6)], lambda x: max(.04, .16 + .5 * math.exp(-((x - 1.0) / 2.0) ** 2) + .1 * math.exp(-((x + 2) / 2) ** 2) - .34 * max(0, x - 2.6)), "@back", "@crestHi", thick=.26, sink=.2, fair=.12)], drop="lacrimal")
row(G, "concavenator", "Concavenator corcovatus, Early Cretaceous (125 Ma) of Cuenca in Spain: 6 m; two back spines in front of the hips, far taller than the rest, carried a narrow pointed hump; small knobs along the forearm may have held quills.", .47,
    build=[legs(2.3, 1.06), arms(gA, 1.15)], colors={**coat(("#8a7a54", "#4c4430", "#dacca2", "#b84a30")), "crestHi": "#d8763c", "quill": "#4c4430"},
    shapes=[ridge("giganotosaurus", "hump", [("body", 1.15, -.55)], lambda x: 1.35 * max(0, 1 - abs((x - .42) / (.78 if x > .42 else 1.0))) ** .7, "@crest", "@crestHi", thick=.16, sink=.2, lean=.1, fair=.08)], drop="lacrimal")
row(G, "carcharodontosaurus", "Carcharodontosaurus saharicus, mid Cretaceous (99-94 Ma) of North Africa: 12 m and 6 tonnes, beside Spinosaurus in the same deltas; its skull longer than a man is narrow -- 1.6 m --, low and wedge-shaped, the teeth saw-edged triangles like a great white's; the face rough, no horns.", .97,
    build=[head(gH, [1.1, .96, .9]), teeth(4.02, 1.35), {"on": "^head/(jaw|chin|jawPale|lip)", "at": [4.4, 4.0, 0], "by": [1, 1.1, 1]}], colors=coat(("#94785a", "#4e3c2c", "#dcc8a0", "#6a4a34")),
    shapes=[tube("nasalRidge", [[4.0, 4.5, .15, .1], [4.5, 4.44, .12, .1], [5.1, 4.28, .09, .08], [5.4, 4.18, .08, .05]], "@ridge", .05, mirror=True)], drop="lacrimal")

# ---- on the carnotaur ------------------------------------------------------------------------------------------
row(C, "abelisaurus", "Abelisaurus comahuensis, Late Cretaceous (74-70 Ma) of Patagonia: 7.4 m, Carnotaurus' relative and without its horns -- a longer, lower face, rough with ridges over nose and eyes; the arms as tiny.", .96,
    build=[{"on": "^head/", "at": cH, "by": [1.32, 1.0, 1.0]}], colors=coat(("#6a6a56", "#3c3e32", "#c8c0a0", "#84442e")),
    shapes=[ell("browRidge", [2.62, 2.66, .09], [.14, .035, .05], "@horn", .03, -6, mirror=True), ell("noseRough", [2.98, 2.62, 0], [.13, .03, .07], "@horn", .03, -8)], drop="horn hornBase")
row(C, "majungasaurus", "Majungasaurus crenatissimus, Late Cretaceous (70-66 Ma) of Madagascar: 6.5 m, long in the body and very short in the leg; a short, broad, thickened snout and a single blunt horn in the middle of the forehead; it ate its own kind as well.", .84,
    build=[legs(1.6, .74), {"x": [[0, 0], [1.3, 1.62]]}, {"on": "^head/", "at": [2.66, 2.02, 0], "by": [1, 1.04, 1.16]}], colors=coat(("#7c5c40", "#42301f", "#d2ba90", "#c0562e")),
    shapes=[horn("domeHorn", [2.86, 2.16, 0], [2.87, 2.3, 0], [2.88, 2.34, 0], .08, mirror=False, blunt=.75, fair=.03)], drop="horn hornBase")

# ---- on the tyrannosaur ------------------------------------------------------------------------------------------
LEAN = [wide(.84), {"on": "^(body|front)/(belly|ribs|torso)$", "at": [1.2, 3.3, 0], "by": [1, .88, 1]}]
row(R, "tarbosaurus", "Tarbosaurus bataar, Late Cretaceous (70 Ma) of Mongolia: 10 m, Asia's tyrant; a narrower skull than Tyrannosaurus', the eyes set more to the side, and the smallest arms of them all.", .83,
    build=[{"on": HEAD, "at": rH, "by": [1.02, 1, .78]}, arms(rA, .72), wide(.94)], colors=coat(("#86704c", "#50402a", "#d4c094", "#6e3e26")))
row(R, "daspletosaurus", "Daspletosaurus torosus, Late Cretaceous (79-74 Ma) of Alberta and Montana: 9 m, heavy-built beside the slender Gorgosaurus; a broad skull with a stout horn behind and one before each eye, the face covered in flat scales, the longest arms of its family.", .74,
    build=[arms(rA, 1.3), legs(2.4, .94)], colors=coat(("#5e5650", "#343030", "#b8ac98", "#5c4438")),
    shapes=[horn("postHorn", [3.95, 4.3, .26], [3.9, 4.48, .33], [3.84, 4.52, .37], .1, blunt=.5), horn("lacrimalHorn", [4.27, 4.24, .22], [4.3, 4.44, .24], [4.28, 4.52, .25], .09, blunt=.3)])
row(R, "albertosaurus", "Albertosaurus sarcophagus, Late Cretaceous (71-68 Ma) of Alberta: 8.5 m and only 2 tonnes, long in the shin and light, a pack found together in one bed; a small triangular horn before each eye.", .69,
    build=[*LEAN, legs(2.4, 1.12), {"on": HEAD, "at": [3.6, 4.28, 0], "by": [.98, .86, .8]}], colors=coat(("#76684a", "#3c4230", "#cfc098", "#8a4630")),
    shapes=[horn("lacrimalHorn", [4.25, 4.64, .2], [4.28, 4.8, .21], [4.32, 4.86, .22], .08, aspect=1.6)])
row(R, "gorgosaurus", "Gorgosaurus libratus, Late Cretaceous (76-75 Ma) of Alberta: 8 m, a slender long-legged tyrant; rounded short horns over the eyes that point forward, a low snout.", .655,
    build=[*LEAN, legs(2.4, 1.16), {"on": HEAD, "at": [3.6, 4.38, 0], "by": [1.04, .8, .8]}, arms([2.1, 3.1, .5], 1.1)], colors={**coat(("#4f5e54", "#2c3832", "#c2bc9c", "#8a7a44")), "leg": "#48564c"},
    shapes=[horn("lacrimalHorn", [4.2, 4.72, .2], [4.34, 4.9, .21], [4.46, 4.9, .22], .1, blunt=.45)])
row(R, "alioramus", "Alioramus altai, Late Cretaceous (70 Ma) of Mongolia: 6 m, the lightest of the late tyrants -- a long, low, narrow snout with many small teeth, and along the top of it a row of bony bumps two fingers high.", .49,
    build=[*LEAN, legs(2.4, 1.2), {"on": HEAD, "at": [3.6, 4.48, 0], "by": [1.3, .66, .68]}], colors=coat(("#8a6844", "#4c3826", "#dcc49a", "#cc5a2c")),
    shapes=[horn(f"noseBump{i}", [4.66 + .17 * i, 4.56 - .032 * i, 0], [4.66 + .17 * i, 4.78 - .032 * i, 0], [4.67 + .17 * i, 4.82 - .032 * i, 0], .07, mirror=False, blunt=.6, n=4) for i in range(5)], drop="nasalRidge boss")
DOWN = {"gap": .11, "len": .42, "r": .02, "sides": 3, "lean": .95, "vary": .2, "skirt": -.5, "drop": .5, "face": .55, "rise": .3, "tip": "#b09a78", "base": "#4a3826", "dark": .5, "darkTip": "#8a7050", "hold": .5}
FUR = [{"id": i, "coat": True} for i in ("hips", "torso", "ribs", "spine", "belly", "chest", "breast", "tail", "tailRoot", "tailRidge", "tailBelly", "neck", "nape", "throat", "thigh", "thighLow")]
row(R, "yutyrannus", "Yutyrannus huali, Early Cretaceous (125 Ma) of Liaoning in China: 9 m and 1.4 tonnes, the largest animal known to have worn feathers -- shaggy filaments up to 20 cm long over neck, back, arms and tail, against cold winters; a high narrow crest along the snout, three-fingered arms.", .74,
    build=[*LEAN, {"on": HEAD, "at": [3.6, 4.0, 0], "by": [1, .96, .76]}, arms(rA, 1.7)], colors={**coat(("#8a7454", "#5a4632", "#cdbd9c", "#a8482c"))},
    shapes=[{"id": "noseCrest", "type": "fin", "bone": "head", "color": "@crest", "thick": .07, "fair": .05, "root": [[4.08, 4.4, 0], [4.4, 4.32, 0], [4.75, 4.24, 0], [5.0, 4.14, 0]], "edge": [[4.1, 4.58, 0], [4.35, 4.72, 0], [4.65, 4.64, 0], [4.95, 4.38, 0], [5.03, 4.2, 0]]}, FUR], drop="nasalRidge", coat=DOWN)

# ---- on the dilophosaur ------------------------------------------------------------------------------------------
row(L, "cryolophosaurus", "Cryolophosaurus ellioti, Early Jurassic (190 Ma) of Antarctica, when forests stood there: 6.5 m, the first hunter found on that land -- its crest stands crosswise over the eyes, a furrowed fan curled forward like a comb, which won it the nickname Elvisaurus.", .94,
    build=[head(lH, [1.02, 1.3, 1.3])], colors={**coat(("#4f5a5e", "#2c3438", "#b8b8a6", "#c8502c")), "crestHi": "#e89a48"},
    shapes=[{"id": "fan", "type": "fin", "bone": "head", "color": "@crest", "tip": "@crestHi", "tipAt": .5, "thick": .035, "corners": [], "root": [[2.4, 2.37, z] for z in (-.085, -.045, 0, .045, .085)],
             "edge": [[2.4, 2.42, -.1], [2.4, 2.5, -.14], [2.42, 2.57, -.15], [2.45, 2.61, -.1], [2.465, 2.63, 0], [2.45, 2.61, .1], [2.42, 2.57, .15], [2.4, 2.5, .14], [2.4, 2.42, .1]], "fair": .02}], drop="crest")
row(L, "monolophosaurus", "Monolophosaurus jiangi, Middle Jurassic (165 Ma) of Xinjiang in China: 5.5 m; one broad hollow crest along the middle of the snout from the nostrils to behind the eyes, level on top, perhaps to make its voice carry.", .8,
    build=[legs(1.4, .92), head([2.18, 2.15, 0], [1.06, 1.25, 1.35]), wide(1.1)], colors=coat(("#76704a", "#44422a", "#cec298", "#a83e28")),
    shapes=[{"id": "comb", "type": "fin", "bone": "head", "color": "@crest", "thick": .075, "fair": .02, "root": [[2.24, 2.22, 0], [2.38, 2.24, 0], [2.52, 2.22, 0], [2.68, 2.18, 0]], "edge": [[2.2, 2.34, 0], [2.27, 2.41, 0], [2.42, 2.43, 0], [2.58, 2.41, 0], [2.7, 2.33, 0], [2.74, 2.23, 0]]}], drop="crest")
row(V, "guanlong", "Guanlong wucaii, Late Jurassic (160 Ma) of Xinjiang in China: 3 m, an early forebear of the tyrants -- long three-fingered arms, a coat of thin down, and on the snout a crest as thin as a card, higher than the skull and tipped back.", .74,
    build=[head(vH, [1.25, 1.15, 1.05]), arms(vA, 1.12)], colors={**coat(("#8e6e46", "#54402c", "#dcc8a0", "#c8442a")), "crestHi": "#e8a040"},
    shapes=[{"id": "comb", "type": "fin", "bone": "head", "color": "@crest", "tip": "@crestHi", "tipAt": .45, "thick": .012, "root": [[1.2, 1.2, 0], [1.28, 1.205, 0], [1.38, 1.19, 0], [1.48, 1.17, 0]], "edge": [[1.17, 1.24, 0], [1.1, 1.34, 0], [1.16, 1.39, 0], [1.26, 1.37, 0], [1.38, 1.31, 0], [1.5, 1.22, 0]], "corners": [1]}], drop="wing[LR] sickle.* hallux.*")

# ---- on the coelophysis: the first ones ----------------------------------------------------------------------------
SHORT = {"on": "^(neck|head|snout|jaw|brow|upper|lower)/", "at": [.55, .7, 0], "by": [.84, .86, 1.1]}
row(K, "herrerasaurus", "Herrerasaurus ischigualastensis, Late Triassic (231 Ma) of Argentina: 4.5 m, one of the first big hunters among the dinosaurs -- a long narrow boxy skull with a hinged lower jaw, a short neck, long three-clawed hands.", 1.5,
    build=[SHORT, head([.95, .97, 0], [1.3, 1.7, 1.45]), arms([.52, .6, .095], 1.15), {"at": [0, .7, 0], "by": [1, 1, 1.25]}], colors=coat(("#7e5a3c", "#46301f", "#d2bc92", "#8a3a24")))
row(K, "staurikosaurus", "Staurikosaurus pricei, Late Triassic (233 Ma) of southern Brazil: 2.2 m, light and quick, a big head on a slender neck, short arms, a long stiff tail; named for the Southern Cross.", .74,
    build=[SHORT, head([.95, .97, 0], [1.12, 1.35, 1.2]), legs(.55, 1.1), arms([.52, .66, .095], .8)], colors=coat(("#8c7a4a", "#50502c", "#dccea0", "#5a5a30")))
row(K, "eoraptor", "Eoraptor lunensis, Late Triassic (231 Ma) of Argentina: 1 m, no heavier than a hen's big brother at 10 kg, near the root of all dinosaurs -- short snout, big eyes, leaf-shaped and blade teeth in one jaw, five fingers, the last two stubs.", .36,
    build=[SHORT, head([.95, .97, 0], [.98, 1.45, 1.4])], colors={**coat(("#6e7a46", "#3e4a2a", "#dcd2a2", "#4a5630")), "band": "#3e4a2a"}, eyes={"at": [.985, 1.02, .042], "from": [.97, 1.01, 0], "r": .014, "iris": "@eye", "pupil": "round", "lid": "@lid"})
row(K, "marasuchus", "Marasuchus lilloensis, Middle to Late Triassic (235 Ma) of Argentina: 50 cm with the tail, a cousin of the first dinosaurs rather than one of them -- hare-sized, long shins, chasing insects through the ferns.", .175,
    build=[legs(.55, 1.15), SHORT, head([.95, 1.05, 0], [1.05, 1.5, 1.5]), {"on": "^(body|front)/", "at": [.3, .8, 0], "by": [.9, .9, 1]}], colors=coat(("#9a7c50", "#5c4428", "#e8dcb8", "#6a5030")))

# ---- on the baryonyx ---------------------------------------------------------------------------------------------------
row(B, "suchomimus", "Suchomimus tenerensis, Early Cretaceous (125-112 Ma) of Niger: 10.5 m, a fish eater with a crocodile's metre-long snout of over a hundred teeth, a thumb claw like a sickle, and a low sail over back and hips.", 1.13,
    build=[{"x": [[3.1, 3.1], [4.0, 4.14]]}], colors={**coat(("#7c7a58", "#454630", "#d2c8a0", "#a85a34")), "crestHi": "#c88048"},
    shapes=[ridge("baryonyx", "backSail", [("body", 1.4, -.3), ("tail", -.3, -2.9)], lambda x: .03 + .42 * math.exp(-((x + .1) / 1.1) ** 2), "@back", "@crestHi", thick=.08, sink=.12, fair=.05)], drop="ridge crest")
row(B, "irritator", "Irritator challengeri, Early Cretaceous (110 Ma) of Brazil: 7 m, slender, a narrow snout for fish and for flying reptiles, and a thin crest at the back of the head; named for the temper of those who found the skull's snout made longer with plaster by a dealer.", .76,
    build=[{"x": [[3.1, 3.1], [4.0, 4.1]]}, wide(.86), legs(1.2, 1.06)], colors={**coat(("#5c6c5e", "#33423a", "#c8c8a8", "#cc5432")), "crestHi": "#e8a050"},
    shapes=[{"id": "comb", "type": "fin", "bone": "head", "color": "@crest", "tip": "@crestHi", "tipAt": .5, "thick": .03, "fair": .02, "root": [[2.98, 2.64, 0], [3.1, 2.66, 0], [3.25, 2.63, 0], [3.42, 2.58, 0]], "edge": [[2.94, 2.72, 0], [2.96, 2.84, 0], [3.08, 2.87, 0], [3.24, 2.78, 0], [3.46, 2.63, 0]]}], drop="crest")

# ---- on the deinonychus ---------------------------------------------------------------------------------------------------
row(V, "utahraptor", "Utahraptor ostrommaysi, Early Cretaceous (135-130 Ma) of Utah: 6 m and half a tonne, a polar bear of a raptor -- thick-legged, deep-jawed, the killing claw on the second toe over 20 cm long.", 1.45,
    build=[wide(1.35), head(vH, [1.12, 1.35, 1.15]), {"on": "^leg|^foot|^toe", "at": [0, 0, .16], "by": [1.25, 1, 1.25]}, {"on": "^(body|front)/(torso|ribs|belly|chest|breast)", "at": [.4, .92, 0], "by": [1, 1.18, 1]}], colors={**coat(("#7a5c40", "#33261c", "#d0bc96", "#3a2a1e")), "wing": "#3c2a1e", "wingTip": "#d8c8a4"})
row(V, "dromaeosaurus", "Dromaeosaurus albertensis, Late Cretaceous (76-74 Ma) of Alberta: 2 m, wolf-sized; the head short, square and strong, made for a crushing bite more than its kin's.", .485,
    build=[head(vH, [.94, 1.45, 1.3])], colors={**coat(("#5c6266", "#2c3034", "#c8c8be", "#2c3034")), "wing": "#2e3238", "wingTip": "#b8b4a4"})
row(V, "troodon", "Troodon formosus and its kin (Stenonychosaurus), Late Cretaceous (77-67 Ma) of North America: 2.4 m, light and long-legged, the biggest brain for its weight of any dinosaur, large eyes turned forward to hunt at dusk, a slim snout of many small saw-edged teeth; it sat on its eggs.", .58,
    build=[legs(.6, 1.24), head([1.1, 1.29, 0], [1.02, 1.05, 1.05]), wide(.88)], colors={**coat(("#8c7a5c", "#50483a", "#e0d4b4", "#50483a")), "wing": "#564a3a", "wingTip": "#e4d8ba", "eye": "#e8c040"},
    eyes={"at": [1.19, 1.345, .05], "from": [1.165, 1.335, 0], "r": .029, "iris": "@eye", "pupil": "round", "lid": "@lid"})
FLUFF = {"gap": .016, "len": .07, "r": .0034, "sides": 3, "lean": .95, "vary": .2, "skirt": -.5, "drop": .5, "face": .55, "rise": .3, "tip": "#a86a3a", "base": "#4a3020", "dark": .5, "darkTip": "#7a4c2c", "hold": .5}
row(V, "sinornithosaurus", "Sinornithosaurus millenii, Early Cretaceous (124 Ma) of Liaoning in China: 1.1 m, crow-sized in the body, the first raptor found with its plumage, downy tufts and vaned feathers in rust, grey and black; long arms, long teeth.", .27,
    build=[{"x": [[-3, -2.3], [-.1, -.1]]}, arms(vA, 1.3), head(vH, [1.15, 1.1, 1.05])], colors={**coat(("#94603a", "#4a3428", "#dcc4a0", "#33281f")), "wing": "#33281f", "wingTip": "#b87444"}, shapes=[FUR], coat=FLUFF)

if __name__ == "__main__": save()
