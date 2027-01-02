"""The great flightless birds of the ages after the dinosaurs kept as rows (rowlib.py): by bill, neck, legs and size."""
from rowlib import *

B = "birds/"
T, MO, RA, GO = (B + n for n in ("terror-bird", "moa", "rail", "goose"))


def plumage(back, under, neck, head, bill, leg, wing=None, **o):
    wing = wing or back
    return {**{k: back for k in ("back", "rump", "tail", "thigh", "collar", "tert", "gcov", "cov", "wpad")}, **{k: under for k in ("under", "vent", "throat")}, "neck": neck, "head": head, "crown": head, "cheek": head, "mask": head, "ring": head, "bill": bill, "billLo": bill, "leg": leg, "sec": wing, "prim": wing, "primTip": wing, "tailTip": back, **o}


def bill(up, low, **o):   # [(x, y, half width, height / width)]
    L = lambda id, c, P: {"id": id, "type": "horn", "bone": "head", "color": c, "pts": [[x, y, 0, r, a] for x, y, r, a in P], **o}
    return [L("billUp", "@bill", up), L("billLow", "@billLo", low)]
BL = "upperBill lowerBill "
HN = r"^(head|neck\d?)/"


row(T, "gastornis", "Gastornis gigantea (Diatryma), Paleocene to Eocene (56-45 Ma) of Europe, North America and China: 2 m tall, 150 kg; long drawn as a hunter of little horses, it was a peaceful giant that cracked nuts and bit off branches -- its enormous deep beak has no hook, its toes no talons; nearest kin of geese and fowl.", .83,
    build=[{"on": "^(leg|tars)", "at": [.03, 0, .14], "by": [1.25, 1, 1.25]}, {"on": "^body/", "at": [0, 1.35, 0], "by": [1.08, 1.08, 1.2]}], colors=plumage("#54606a", "#a8b0ac", "#64747e", "#4a565e", "#d0b070", "#6a6458", eye="#c86a2a"), drop=BL,
    shapes=[bill([(.66, 2.25, .1, 1.55), (.8, 2.28, .098, 1.6), (.95, 2.25, .08, 1.75), (1.08, 2.16, .05, 1.9), (1.17, 2.06, 0, 1.9)], [(.66, 2.12, .09, 1.0), (.85, 2.09, .078, 1.1), (1.02, 2.06, .05, 1.1), (1.13, 2.05, 0, 1.0)])])
row(T, "dromornis", "Dromornis stirtoni, Late Miocene (8 Ma) of Alcoota in Australia: 3 m tall and up to 600 kg, with the elephant birds the heaviest birds of all, a thunder bird; stump-like legs with hooves for claws, wings too small to see, a huge arched beak on a small brain.", 1.2,
    build=[{"on": "^(leg|tars|foot)", "at": [.03, 0, .14], "by": [1.45, 1, 1.45]}, {"on": "^body/", "at": [0, 1.35, 0], "by": [1.18, 1.15, 1.4]}, {"on": "^neck", "at": [.4, 1.5, 0], "by": [1, 1, 1.1]}], colors=plumage("#5a4028", "#8a6844", "#6a4c30", "#8a8478", "#3e3a36", "#4a4640", eye="#3a2414"), drop=BL + "wingTip wing plume.*",
    shapes=[bill([(.66, 2.24, .09, 1.7), (.82, 2.31, .088, 1.75), (1.0, 2.3, .075, 1.8), (1.18, 2.18, .05, 1.9), (1.29, 2.02, 0, 1.9)], [(.66, 2.12, .08, 1.0), (.9, 2.09, .07, 1.2), (1.1, 2.04, .045, 1.2), (1.23, 1.99, 0, 1.0)])])
row(T, "genyornis", "Genyornis newtoni, Ice Age (until 45 000 years ago) of Australia: 2 m tall, 250 kg, the last of the thunder birds, met by the first people of the continent -- a goose's broad bill and a rounded shield of horn on the brow, short thick legs; it fed on water plants, its burnt eggshells lie in the dunes.", .82,
    build=[{"on": "^(leg|tars|foot)", "at": [.03, 0, .14], "by": [1.35, 1, 1.35]}, {"on": "^body/", "at": [0, 1.35, 0], "by": [1.15, 1.12, 1.35]}, {"on": "^neck", "at": [.4, 1.5, 0], "by": [1, 1, .82]}, {"on": "^head/", "at": [.58, 2.18, 0], "by": [.72, .85, .88]}], colors=plumage("#6a5c50", "#9a8a78", "#7a6a5c", "#8a98a8", "#c8803a", "#5e564c", eye="#a8501e", shield="#a8502e"), drop=BL + "wingTip wing plume.* sheath",
    shapes=[bill([(.68, 2.22, .068, 1.1), (.8, 2.2, .07, .95), (.92, 2.16, .07, .7), (1.02, 2.12, .055, .55), (1.07, 2.1, 0, .5)], [(.68, 2.13, .062, .6), (.85, 2.11, .062, .5), (1.0, 2.085, .045, .45), (1.04, 2.085, 0, .45)]), ell("shield", [.69, 2.33, 0], [.09, .07, .06], "@shield", .03, -25)])
row(T, "bathornis", "Bathornis grallator, Late Eocene to Miocene (37-20 Ma) of the Dakotas, Wyoming and Colorado: 2 m tall, near kin of the terror birds in the north -- slender, with long wading-bird's legs on dry ground, a hooked beak of middling size, small wings; it ran down small beasts on the first American grassland.", .76,
    build=[{"y": [[0, 0], [1.1, 1.38]]}, {"on": "^(leg|tars)", "at": [.03, 0, .14], "by": [.8, 1, .8]}, {"on": "^body/", "at": [0, 1.63, 0], "by": [.9, .88, .85]}, {"on": "^neck", "at": [.4, 1.8, 0], "by": [1, 1, .72]}, {"on": "^head/", "at": [.58, 2.48, 0], "by": [.78, .74, .75]}], colors=plumage("#8a6e48", "#dccba4", "#a8885c", "#b89a6c", "#4a4238", "#b0986c", "#4a3826", eye="#d89a2a"))
row(RA, "adzebill", "Aptornis defossor, the adzebill of New Zealand's South Island, gone since about 1400 with the coming of people: 80 cm tall, 18 kg, a stout flightless bird far kin of the rails -- a massive down-curved beak with which it dug out grubs, lizards and burrowing birds, strong legs, mere stubs of wings.", 4.6,
    build=[{"on": "^(leg|tars|foot)", "at": [.003, 0, .009], "by": [1.9, 1, 2.0]}, {"on": "^foot", "at": [.005, 0, .012], "by": [.42, 1, .62]}, {"on": "^(body|wpad.)/", "at": [0, .094, 0], "by": [1.05, 1.1, 1.3]}, {"on": "^neck/", "at": [.035, .11, 0], "by": [1, 1.1, 1.3]}, {"on": "^head/", "at": [.05, .122, 0], "by": [1.15, 1.1, 1.2]}], colors=plumage("#4a3c30", "#6a5846", "#5a4a3a", "#4a3c30", "#b8a888", "#7a6a54", eye="#5a2a1a", blk="#3a2e24", wht="#5a4a3a", streak="#32281e"), drop=BL + r"fbar\d streak\d wing wingTip plume.* crownS",
    shapes=[bill([(.066, .131, .0085, 1.2), (.08, .133, .008, 1.25), (.094, .129, .0065, 1.3), (.106, .12, .004, 1.3), (.113, .109, 0, 1.3)], [(.066, .122, .0075, .8), (.082, .121, .0065, .8), (.096, .115, .0045, .8), (.107, .107, 0, .8)])])
row(GO, "cnemiornis", "Cnemiornis calcitrans, the New Zealand goose, gone since about 1400: 1 m tall, 15 to 18 kg, a goose that gave up flying on islands without hunters -- long strong legs with little web between the toes, short wings, a short deep bill to graze the dry grassland; nearest to Australia's Cape Barren goose.", 1.5,
    build=[{"y": [[0, 0], [.13, .2]]}, {"on": "^(leg|tars|foot)", "at": [.008, 0, .041], "by": [1.35, 1, 1.35]}, {"on": "^body/neck", "at": [.16, .36, 0], "by": [1, .95, 1.1]}, {"on": "^wpad", "at": [.02, .29, .1], "by": [.55, .8, .9]}, {"on": "^head/.*Bill", "at": [.27, .59, 0], "by": [.72, 1.25, 1.0]}], colors=plumage("#8a8884", "#a8a6a0", "#9a9894", "#b8b4ac", "#3a3a3a", "#8a5a4a", "#5a5854", chin="#b8b4ac", web="#8a5a4a", eye="#4a2a1a"))

if __name__ == "__main__": save()
