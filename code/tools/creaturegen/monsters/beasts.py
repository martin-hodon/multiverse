#!/usr/bin/env python3
"""THE BEASTS OF THE TALES (2027-01-01): four-legged, feathered, scaled and many-headed creatures of the world's stories, each KIN to a
creature the game has (`use`), at a `size` of its own, in its own colours, with what makes it itself added to the base's sculpt (horns,
crests, chains, a second head). The people-shaped ones: tales.py, whose publish() writes these.

    python3 code/tools/creaturegen/monsters/beasts.py [name ...]     # -> assets/creatures/monsters/*.json, registered

Everything is drawn in the base's OWN metres (x forward, y up, z to the left); `size` scales the whole afterwards."""
import copy, math, os, re, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "../rework/carn")]
from tales import ROOT, creaturefold, publish
from clib import map_shape


def base(path): return creaturefold.read(os.path.join(ROOT, "assets/creatures", path + ".json"))


def smooth(pts, n=10):
    """a centreline through points of any length (Catmull-Rom), its last radius 0 as a horn's must be"""
    P = [pts[0], *pts, pts[-1]]; out = []
    for i in range(n + 1):
        u = i / n * (len(pts) - 1); k = min(int(u), len(pts) - 2); t = u - k; a, b, c, e = P[k:k + 4]
        out.append([round(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3), 5) for j in range(4)])
    for p in out: p[3] = max(p[3], 0)
    return out


def horn(id, pts, color, bone="head", mirror=False, n=10, **k): return {"id": id, "type": "horn", "bone": bone, "pts": smooth(pts, n), "color": color, **({"mirror": True} if mirror else {}), **k}
def tube(id, pts, color, bone=None, **k): return {"id": id, "type": "tube", "pts": [list(p) for p in pts], "color": color, **({"bone": bone} if bone else {}), **k}
def ell(id, c, r, color, bone=None, **k): return {"id": id, "type": "ell", "c": list(c), "r": list(r) if isinstance(r, (list, tuple)) else [r] * 3, "color": color, **({"bone": bone} if bone else {}), **k}
def spike(id, a, b, r, color, bone=None, **k): return {"id": id, "type": "cone", "a": list(a), "b": list(b), "ra": r, "rb": r * 0.08, "color": color, **({"bone": bone} if bone else {}), **k}
def fin(id, root, edge, color, bone=None, thick=0.02, **k): return {"id": id, "type": "fin", "root": root, "edge": edge, "thick": thick, "color": color, **({"bone": bone} if bone else {}), **k}
def gone(*ids): return [{"id": i, "drop": True} for i in ids]


def ring(id, c, r, thick, tilt, color, bone=None, oval=1.0, n=16):
    """a closed band round a neck or a trunk: its plane's normal `tilt` degrees up from forward"""
    t = math.radians(tilt); pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n; v, w = math.cos(a) * r, math.sin(a) * r * oval
        pts.append([c[0] - math.sin(t) * v, c[1] + math.cos(t) * v, c[2] + w, thick])
    return tube(id, pts, color, bone)


def kin(about, of, size, colors, shapes=(), eyes=None, call=None, **k):
    """a kin species of the base `of`"""
    B = base(of)
    return {"_about": about, "use": "creatures/" + of, "size": size, "monster": True, ("c" if "c" in B else "colors"): colors, **k, **({"call": call} if call else {}),
            **({"sculpt": {"shape": list(shapes), **({"eyes": eyes} if eyes else {})}} if shapes else {}), "variants": None, **({} if "coats" in k else {"coats": None})}


def eyes_of(path, **k): return {**base(path)["sculpt"]["eyes"], **k}


def tint(of, dark, light, **own):
    """the base's colours laid between two others, each at its own lightness; `own`: named ones"""
    B = base(of); C = {k: v for k, v in (B.get("c") or B["colors"]).items() if isinstance(v, str) and v.startswith("#")}
    rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]; L = {k: sum(w * v for w, v in zip((.3, .59, .11), rgb(h))) for k, h in C.items() if k != "eye"}
    lo, hi = min(L.values()), max(L.values()); D, H = rgb(dark), rgb(light)
    return {**{k: "#" + "".join(f"{round(D[i] + (H[i] - D[i]) * (v - lo) / max(1, hi - lo)):02x}" for i in range(3)) for k, v in L.items()}, **own}


def turned(shapes, suffix, o, yaw, out=0.0, bone=None):
    """a head once more: copies of its shapes turned `yaw` about the upright through o and set `out` aside, each once more on the other side"""
    a = math.radians(yaw); res = []
    def P(p, flip): z = -p[2] if flip else p[2]; x = p[0] - o[0]; return [o[0] + x * math.cos(a) - z * math.sin(a), p[1], x * math.sin(a) + z * math.cos(a) + out]
    for s in shapes:
        for flip in ((False, True) if s.get("mirror") else (False,)):
            q = copy.deepcopy(s); map_shape(q, lambda p: P(p, flip)); q.pop("mirror", None); q.pop("bone", None)
            if q.get("type", "ell") in ("ell", "box"): r = q.get("rot", [0, 0, 0]); q["rot"] = [(-r[0] if flip else r[0]), (-r[1] if flip else r[1]) - yaw, r[2]]
            if q.get("face"): f = q["face"]; z = -f[2] if flip else f[2]; q["face"] = [f[0] * math.cos(a) - z * math.sin(a), f[1], f[0] * math.sin(a) + z * math.cos(a)]
            res.append({**q, "id": s["id"] + suffix + ("f" if flip else ""), "mirror": True, **({"bone": bone} if bone else {})})
    return res


# ---- HOUNDS, HORSES, HARES --------------------------------------------------------------------------------------------
def orthrus():
    B = base("monsters/cerberus"); ids = {s["id"] for s in B["sculpt"]["shape"]}
    return kin("ORTHRUS (2027-01-01), Cerberus's brother: the TWO-HEADED hound of the giant Geryon, who guarded the red cattle of the far west until Heracles's club. Kin of cerberus (`use`) without the middle head: tawny red-brown, a tenth smaller, the serpent for a tail kept.",
               "monsters/cerberus", 0.9, {"body": "#5a3420", "saddle": "#3a2014", "head": "#54301e", "ear": "#3a2014", "leg": "#4e2c1c", "belly": "#7a5238", "chestc": "#6e4630", "throat": "#6e4630", "mask": "#4a2a1a", "muzzle": "#3e2418", "muzzleC": "#34201a", "eye": "#f0c020", "lid": "#3a1408"},
               gone(*[i for i in ids if i + "L" in ids]), B["sculpt"]["eyes"][1:], "wolf")


def fenrir():
    return kin("FENRIR (2027-01-01), the wolf of the Norse, Loki's son, whom only the ribbon GLEIPNIR holds -- made of a cat's footfall, a woman's beard and a mountain's roots -- and who bit off Tyr's hand when they bound him; at Ragnarok he breaks loose and swallows Odin. A black-grey wolf 2.4 times a wolf's size, 2 m at the shoulder, the silver ribbon at his throat and its loose end blowing.",
               "mammals/wolf", 2.4, tint("mammals/wolf", "#0e0e12", "#5a5a62", eye="#f0b020", nose="#08080a"),
               [ring("gleipnir", [.505, .73, 0], .145, .014, 37, "#dfe6ee", "neck", .82), tube("ribbon", [[.425, .845, .02, .012], [.24, .95, .1, .013], [.1, .92, .16, .013], [-.06, .98, .2, .012], [-.2, .94, .25, .009]], "#dfe6ee", "neck"), *[spike(f"hackle{i}", [.38 - .11 * i, .8 - .025 * min(i, 3), 0], [.26 - .11 * i, .95 - .03 * i, 0], .035, "#1a1a20") for i in range(6)]])


def garmr():
    links = [ell(f"link{i}", [.59 + .008 * (i % 2), .59 - .052 * i, .012 * (-1) ** i], [.016, .032, .016], "#4a4c50", "neck") for i in range(6)]
    return kin("GARMR (2027-01-01), the hound chained before Gnipahellir, the gate of Hel in Norse belief: a blood-stained breast, a howl that all nine worlds hear when the end comes, and the god Tyr for his last enemy. 1.6 times a wolf's size, rust-black, the chest dark with blood, an iron collar with its broken chain.",
               "mammals/wolf", 1.6, tint("mammals/wolf", "#1a1210", "#5a4a42", eye="#e8481a", chestc="#6a1410", throat="#7a1a12", belly="#4a1e18", muzzle="#5a1c14", muzzleC="#4a1812"),
               [ring("collar", [.505, .73, 0], .145, .02, 37, "#4a4c50", "neck", .82), *links, *[spike(f"stud{i}", [.505 - .09 * math.cos(a), .73 + .12 * math.cos(a), .125 * math.sin(a)], [.505 - .12 * math.cos(a), .73 + .16 * math.cos(a), .175 * math.sin(a)], .016, "#8a8c90", "neck") for i, a in enumerate(math.radians(45 * k) for k in range(-3, 4))]])


def kelpie():
    weeds = []
    for i in range(9):
        t = i / 8; x, y = .5 + .78 * t, 1.66 + .42 * t; c = ("#2c5a34", "#3a6e3a", "#4a7a30")[i % 3]
        weeds.append(tube(f"weed{i}", [[x, y + .03, 0, .03], [x - .03, y - .1, .15, .026], [x - .07, y - .36 - .05 * (i % 3), .17, .02], [x - .05, y - .58 - .08 * (i % 2), .15, .006]], c, "neck", mirror=True))
    return kin("KELPIE (2027-01-01), the WATER HORSE of Scotland's lochs and rivers: a fine black horse that waits by the ford for a rider, to whose hide the hand sticks, and who gallops to the bottom with him; its mane is always dripping and, seen close, is WATER WEED. Whoever takes its bridle has its strength for himself.",
               "mammals/horse", 1.02, {"body": "#16241f", "muzzle": "#0e1a16", "ear": "#14201c", "leg": "#101c18", "foot": "#0a100e", "tail": "#2c5a34", "mane": "#2c5a34", "eye": "#7ae0a0", "nose": "#0a1210", "earIn": "#1e3a30", "sock": "#0c1613", "back": "#122019", "flank": "#1e3229"}, [*weeds, *[tube(f"tailWeed{i}", [[-1.0, 1.42, .02 * i, .035], [-1.14, 1.05, .05 * i, .035], [-1.17, .6, .07 * i, .022], [-1.12, .25, .08 * i, .006]], ("#3a6e3a", "#4a7a30", "#2c5a34")[i + 1], "tail") for i in (-1, 0, 1)]])


def airavata():
    B = base("mammals/asian-elephant"); head = [s for s in B["sculpt"]["shape"] if s.get("bone") in ("head", "trunk", "earL") and s.get("op") not in ("paint", "sub")]
    gold = "#d8a830"
    return kin("AIRAVATA (2027-01-01), the white elephant of INDRA, king of the gods, who rose from the churned ocean of milk, drinks up the waters of the underworld and sprays them out as rain: pure white, a third bigger than any elephant, with THREE HEADS and six tusks, as he stands on the Erawan shrines of Thailand and at Banteay Srei; gold on his brows and a crimson cloth on his back.",
               "mammals/asian-elephant", 1.3, tint("mammals/asian-elephant", "#a89a92", "#f8f6f0", eye="#2a3a5a", tusk="#f4ead0", tuft="#e8e4da", nail="#e0c890", earIn="#eac8bc"),
               [*turned(head, "S", [1.3, 0, 0], 48, .12), *[ell(f"brow{i}", c, [.05, .24, .16], gold, b, rot=[0, r, -8], k=.01, **m) for i, (c, r, b, m) in enumerate((([2.235, 2.34, 0], 0, "head", {}),))], ell("cloth", [-.1, 2.36, 0], [.62, .44, .72], "#a8242c", k=.01), ell("clothRim", [-.1, 2.33, 0], [.68, .42, .7], gold, k=.01)], call="elephant")


def jade_rabbit():
    return kin("THE JADE RABBIT (2027-01-01), Chang'e's companion in the MOON, who pounds the herbs of immortality under the cassia tree; China sees it in the moon's dark patches where others see a man, Japan and Korea have it pound rice cakes, and China's lunar rover Yutu bears its name. White as jade with a green shade, a red cord and a jade disc at the neck. Figures of it are sold at Mid-Autumn.",
               "mammals/rabbit", 1.15, tint("mammals/rabbit", "#a8d0b8", "#f6fbf6", eye="#d83a3a", nose="#e8a8a0", earIn="#f0c8c0", lid="#c0d8c8"), [ring("cord", [.125, .165, 0], .05, .004, 35, "#c8242a", "neck", .95), ell("disc", [.185, .128, 0], [.004, .016, .016], "#3aa070", "neck", k=.002)])


def raiju():
    bolts = [tube(f"bolt{i}", [[x, y, z, .006], [x - .035, y + .035, z * 1.5, .006], [x - .02, y + .045, z * 1.6, .006], [x - .07, y + .1, z * 2.1, .001]], "#e8f6ff", b, k=.001, **({"mirror": True} if z else {})) for i, (x, y, z, b) in enumerate(((.07, .175, .02, "body3"), (-.0, .18, .022, "body2"), (-.09, .195, .022, None), (-.18, .195, .018, None), (-.27, .165, .0, "tail"), (-.35, .15, .0, "tail")))]
    return kin("RAIJU (2027-01-01), the THUNDER BEAST of Japan, companion of Raijin: it leaps from tree to tree in a storm, falls with the lightning and leaves its claw marks on the split trunk; sleeping, it curls up in a navel, so cover yours. Drawn as a marten, a weasel, a wolf or a cat wrapped in LIGHTNING; here a big marten of blue-white fire, sparks along its back.",
               "mammals/marten", 1.9, tint("mammals/marten", "#2a5ad0", "#d8ecff", eye="#fff27a", nose="#16306a", whisker="#e8f6ff", bib="#f4fbff"), bolts)


def almiraj():
    return kin("AL-MI'RAJ (2027-01-01), the horned hare of an island in the Indian Ocean, which its people gave to Alexander for killing their dragon: a big YELLOW hare with one black horn half a metre long, from which every wild beast flees (al-Qazwini, thirteenth century).",
               "mammals/hare", 1.5, tint("mammals/hare", "#a87818", "#f8e6a0", eye="#2a1a08", nose="#6a4a1a", earTip="#1e1a10"), [horn("horn", [[.283, .315, 0, .013], [.32, .39, 0, .011], [.355, .46, 0, .007], [.385, .525, 0, 0]], "#16120e", pat="ridges")])


def jackalope():
    a = "#8a6a48"
    return kin("JACKALOPE (2027-01-01): the jackrabbit with ANTLERS that two taxidermist brothers of Douglas, Wyoming, mounted in 1932 and every bar in the American West has hung on its wall since; it answers cowboys' songs in their own voices and is caught with whisky. Horned hares are older -- Europe's Lepus cornutus of the sixteenth century, the German wolpertinger.",
               "mammals/hare", 1.1, {}, [horn("antler", [[.245, .315, .016, .0075], [.225, .37, .04, .0065], [.205, .42, .07, .0055], [.215, .475, .085, 0]], a, mirror=True), horn("tineA", [[.228, .365, .037, .005], [.262, .395, .045, .004], [.285, .43, .05, 0]], a, mirror=True, n=6), horn("tineB", [[.207, .415, .066, .005], [.17, .445, .085, .004], [.155, .48, .1, 0]], a, mirror=True, n=6)])


def golden_hind():
    gold = {s["id"]: {"id": s["id"], "color": "#f0c440", "tip": "#fff0b0"} for s in base("mammals/deer")["sculpt"]["shape"] if s["id"] in ("beam", "brow", "bez", "trez", "crownA", "crownB", "crownC")}
    return kin("THE GOLDEN HIND (2027-01-01) of Ceryneia, sacred to Artemis: a doe with a coat that shines, hoofs of bronze and, against nature, ANTLERS OF GOLD, so fast that Heracles chased it for a whole year, to the land of the north wind and back, before he took it alive. Francis Drake named his ship after another golden hind.",
               "mammals/deer", 0.98, tint("mammals/deer", "#8a5a10", "#ffe9a0", eye="#241812", nose="#3a2408", foot="#9a6a30", patch="#fff4cc", tail="#fff4cc"), list(gold.values()))


def ammit():
    croc, belly = "#4a5a34", "#b8b078"
    drop = gone("L3muzzle", "L3pad", "whiskers", "L3lipW", "L3chin", "L3jaw", "L3nose", "L4padCream", "L4lowLip", "L3noseRim", "L3noseLeather", "L3mouth", "L3philtrum", "L3underEye", "L3tear", "L3bridge", "tuft", "maneBeard")
    teeth = [spike(f"fang{s}{i}", [1.06 + .085 * i, 1.075 if s == "U" else 1.03, .075 - .007 * i], [1.065 + .085 * i, 1.02 if s == "U" else 1.085, .08 - .007 * i], .012, "#efe6cc", "head", mirror=True) for s in "UL" for i in range(5)]
    hippo = [{"id": i, "color": "#8a6a66"} for i in ("rump", "thigh", "gaskin", "hock", "hpaw", "loin")]
    return kin("AMMIT (2027-01-01), the DEVOURER of the dead in Egypt's hall of judgement: the head of a CROCODILE, the mane and forequarters of a LION, the hindquarters of a HIPPOPOTAMUS -- the three man-eaters of the Nile in one. She waits beside the scales while the heart is weighed against Maat's feather, and eats the hearts that are too heavy. No temple was hers; she stands in the Books of the Dead.",
               "mammals/lion", 1.0, {"head": croc, "bridge": croc, "mane": "#3a5a8a", "maneF": "#4a6ea0", "maneD": "#24406a", "ear": "#4a5a34", "tail": "#8a6a66", "eye": "#f0c030"},
               [*drop, *hippo, ell("snoutC", [1.2, 1.115, 0], [.31, .05, .085], croc, "head", k=.05), ell("snoutTip", [1.46, 1.125, 0], [.065, .045, .07], croc, "head", k=.03), ell("jawC", [1.17, 1.005, 0], [.3, .034, .075], belly, "head", k=.03), ell("gumC", [1.2, 1.055, 0], [.28, .018, .06], "#7a2a24", "head", k=.01), *teeth, *[ell(f"bump{i}", [1.08 + .09 * i, 1.162 - .004 * i, .035], [.03, .013, .018], "#3a4a28", "head", mirror=True) for i in range(4)], ell("nostrilC", [1.49, 1.165, .028], [.016, .01, .012], "#161a10", "head", mirror=True),
                ell("hipsH", [-.52, .78, 0], [.34, .28, .25], "#8a6a66", k=.12), ell("legsH", [-.54, .5, .15], [.14, .24, .12], "#8a6a66", "legHLu", mirror=True, k=.08)], call="crocodile")


# ---- BIRDS -----------------------------------------------------------------------------------------------------------
def stymphalian():
    return kin("STYMPHALIAN BIRD (2027-01-01), of the marsh at Stymphalus in Arcadia: as big as a crane, with BRONZE beak, claws and feathers, which it shoots off like darts, a whole flock that ate men and ruined the fields till Heracles scared them up with a bronze rattle and shot them.", "birds/crane", 1.05, tint("birds/crane", "#4a2e14", "#e0a850", eye="#e83a1a"),
               [*[spike(f"quill{i}", [-.02 - .05 * i, .76 - .012 * i, .05], [-.13 - .06 * i, .87 - .015 * i, .085], .012, "#f0c070", mirror=True) for i in range(5)], horn("crestB", [[.3, 1.14, 0, .014], [.24, 1.2, 0, .012], [.17, 1.21, 0, 0]], "#f0c070")])


def hamsa():
    gold = "#e0b030"
    return kin("HAMSA (2027-01-01), the sacred GOOSE or swan of India, mount of Brahma and Saraswati, who can part milk from water as the wise part truth from falsehood; hamsas walk in friezes round the temples of Karnataka, and, as the hintha, are the crest of the Mon and stand on posts in Burma. White, with a gold crest, a jewelled necklace and a flower in the bill.",
               "birds/swan", 1.1, {"white": "#fbf8f0", "shade": "#f0dcc0", "bill": "#e0502a", "black": gold}, [*[horn(f"crest{i}", [[.44 - .012 * i, .945, 0, .009], [.415 - .035 * i, 1.0 - .01 * i, 0, .008], [.36 - .045 * i, 1.02 - .03 * i, 0, 0]], gold, n=6) for i in range(3)], ring("necklace", [.353, .5, 0], .064, .011, 84, gold, "neck", 1.0), ell("jewel", [.415, .475, 0], .018, "#c8243a", "neck", k=.002), tube("stem", [[.6, .857, 0, .004], [.63, .83, 0, .004], [.645, .78, 0, .003]], "#3a7a3a", "head"), *[ell(f"petal{i}", [.648 + .016 * math.cos(a), .775, .016 * math.sin(a)], [.014, .009, .014], "#f0a0b8", "head", k=.002) for i, a in enumerate(k * 1.2566 for k in range(5))]])


def bennu():
    gold = "#e0b038"
    return kin("BENNU (2027-01-01), the HERON of Heliopolis, soul of Ra, who flew over the waters before the world was and broke the silence with his cry; he returned with the flood, sat on the benben stone and the persea tree, and gave the Greeks their phoenix. Twice a grey heron, in the blue of the tomb paintings, two long plumes at the nape and the SUN DISC on his head.",
               "birds/heron", 1.7, {"grey": "#3a5a9a", "dark": "#22386a", "white": "#dfe6f0", "pale": "#a8bcd8", "black": "#1a2440", "bill": "#e0a030", "leg": "#c87a3a", "eye": "#f0d040"}, [ell("disc", [.285, .935, 0], [.008, .038, .038], "#d8482a", "head", k=.002), ring("discRim", [.285, .935, 0], .038, .005, 0, gold, "head"), *[horn(f"plume{i}", [[.27, .892, z, .005], [.2, .9, z * 2.5, .005], [.11, .87, z * 4, .004], [.02, .8, z * 5, 0]], "#22386a") for i, z in enumerate((.004, -.004))]])


def roc():
    return kin("ROC (2027-01-01), the RUKH of the Arabian Nights and of Marco Polo's Madagascar: an eagle so big that it carries elephants to its young, whose egg Sinbad took for a white dome and who sank his ship with a dropped rock. Seven eagles long, the WINGS ten metres and more, earth-brown with a pale hackled neck. (The elephant bird's eggs, a third of a metre long, may have begun the tale.)",
               "birds/eagle", 7.0, {"brown": "#5a3e26", "dark": "#33241a", "warm": "#7a5836", "gold": "#e8d8b0", "pale": "#a88a62", "head": "#d8c49a", "face": "#a88a62", "tail": "#8a6a46"}, [horn(f"hackle{i}", [[.24 - .03 * i, .52 - .015 * i, z, .012], [.2 - .03 * i, .545 - .02 * i, z * 1.3, .01], [.15 - .03 * i, .55 - .025 * i, z * 1.5, 0]], "#e8d8b0", "head", mirror=z > 0, n=5) for i, z in enumerate((0, .025, .04))])


def thunderbird():
    red, teal = "#c0302a", "#2a8a8a"
    return kin("THUNDERBIRD (2027-01-01), the lord of the upper air from the Northwest Coast to the Great Lakes: the clap of its wings is the THUNDER, the blink of its eyes the lightning, and it lifts whales out of the sea to feed on. It spreads its wings at the top of Kwakwaka'wakw totem poles with the two curled horns on its head that tell it from the eagle. Black and white with the painters' red and blue-green, three times an eagle's size.",
               "birds/eagle", 3.4, {"brown": "#17171a", "dark": "#0c0c0e", "warm": "#2a2a30", "gold": red, "remex": "#1e1e24", "tip": "#e8e4d8", "pale": "#e8e4d8", "head": "#1a1a1e", "face": teal, "tail": "#e8e4d8", "tailTip": red, "cere": "#e8b030", "beak": "#e8b030", "eye": "#f0f0f0"},
               [horn("curl", [[.275, .515, .025, .014], [.25, .57, .045, .013], [.205, .595, .055, .011], [.175, .565, .055, .008], [.2, .545, .055, 0]], red, mirror=True), ell("browT", [.335, .497, .034], [.036, .009, .014], "#e8e4d8", "head", mirror=True, k=.004), *[ell(f"bar{i}", [.22 - .07 * i, .33 - .008 * i, 0], [.02, .035, .07], (red, teal)[i % 2], k=.006) for i in range(4)]])


def alicanto():
    return kin("ALICANTO (2027-01-01), the bird of the ATACAMA desert that feeds on ore: gold-eaters gleam gold, silver-eaters silver, and by night their wings light the way; a miner who follows one unseen finds the vein, a greedy one is led over the cliff. Too heavy to fly when it has fed. A metre and more tall, with long legs and eyes of its own light.",
               "birds/caracara", 1.9, tint("birds/caracara", "#9a6410", "#fff0b0", eye="#7af0ff", sec="#c8ccd4", secTip="#f4f8fc", prim="#a8b0bc", primTip="#f4f8fc", tail="#e8c040", tailTip="#f4f8fc", face="#f0a020", cere="#f0a020"), coats=[{"name": "gold-eater"}, {"name": "gold-eater"}, {"name": "silver-eater", "colors": tint("birds/caracara", "#5a6470", "#f8fbff", eye="#7af0ff", face="#a8c0d8", cere="#a8c0d8")}])


def cockatrice():
    hide, mem = "#4a6a2e", "#7a3a24"
    tail = tube("serpent", [[-.13, .3, 0, .062], [-.25, .27, 0, .05], [-.37, .17, .02, .04], [-.47, .08, .08, .032], [-.53, .06, .18, .026], [-.47, .07, .27, .02], [-.37, .1, .29, .014], [-.3, .14, .27, .008]], hide, pat="scales", k=.03)
    bone = lambda id, e: tube(id, [[.03, .33, .06, .011], [-.03, .5, .16, .009], e], hide, mirror=True)
    F = [[-.02, .68, .33, .003], [-.2, .6, .34, .003], [-.3, .43, .28, .003]]
    return kin("COCKATRICE (2027-01-01), hatched by a toad or a serpent from an egg that an old cock laid: a cock's head, comb, breast and legs, a dragon's bare WINGS and a SERPENT'S tail with a barb; its look kills, its breath withers the grass, and only the weasel, the crowing of a cock and its own face in a mirror can kill it. On English coats of arms and weather vanes since the fifteenth century; the older basilisk (basilisk.json) has no cock in it.",
               "birds/rooster", 2.0, {"body": "#6a7a2e", "breast": "#8a8a3a", "head": "#8a8a3a", "hackle": "#a8982e", "saddle": hide, "eye": "#ff3a1a", "leg": "#c8a038", "hackleTip": "#5a6a22"}, [*gone("tail", "sickleA", "sickleB", "sickleC", "saddleF", "wing", "prim", "sec", "gcov", "cov"), tail, spike("barb", [-.31, .135, .272], [-.22, .2, .25], .02, "#a82a1e"), *[bone(f"wingB{i}", e) for i, e in enumerate(F)], fin("webA", [[-.03, .5, .16], [.02, .36, .07]], [[-.02, .68, .33], [-.1, .59, .315], [-.2, .6, .34], [-.23, .48, .29], [-.3, .43, .28], [-.2, .36, .17], [-.12, .32, .07]], mem, thick=.008, mirror=True, face=[.5, .2, .8])], call="rooster")


# ---- SCALES ----------------------------------------------------------------------------------------------------------
def basilisk():
    gold = "#e8b830"
    return kin("BASILISK (2027-01-01), the KING OF SNAKES, in Pliny no longer than twelve fingers, with a white mark on its head like a crown: it goes upright, its hiss drives every other snake away, its breath burns the grass and splits the stones, its glance kills. Here a green-gold cobra-built serpent with a gold crest of points. The bird-headed basilisk of the Middle Ages is the cockatrice.",
               "others/cobra", 1.5, tint("others/cobra", "#14321c", "#c8d878", eye="#ff4a1a", tongue="#c82a2a", spec="#e8c850"), [*[spike(f"crown{i}", [.733 + .012 * math.cos(a), .417, .012 * math.sin(a)], [.731 + .019 * math.cos(a), .442 + .004 * (i % 2), .019 * math.sin(a)], .0042, gold, "head") for i, a in enumerate(k * math.pi / 4 for k in range(8))], ring("crownBand", [.733, .418, 0], .0135, .003, 90, gold, "head")], call="snake")


def flame_spirit():
    fire = ("#ffd040", "#ff8a1a", "#ff5a10")
    tongues = [horn(f"flame{i}", [[x, y, z, r], [x - .006, y + r * 1.9, z * 1.25, r * .85], [x - .016, y + r * 3.1, z * 1.2, r * .45], [x - .014, y + r * 4.4, z * 1.35, 0]], fire[i % 3], None, mirror=z > 0, n=6) for i, (x, y, z, r) in enumerate((x, .014, z, r) for x, z, r in ((.04, 0, .005), (.02, .006, .005), (.005, 0, .0065), (-.012, .006, .0055), (-.028, 0, .006), (-.043, .004, .0045)))]
    for t in tongues: t.pop("bone")
    return kin("SALAMANDER (2027-01-01), the spirit of the FIRE among Paracelsus's four elementals (1566): long before him the spotted salamander was said to live in the flames, to quench them with its cold skin and to spin the cloth that fire washes clean, which was asbestos; Francis I of France took it for his badge at Chambord. A metre of glowing red lizard with tongues of fire down its back. The animal: creatures/others/fire-salamander.",
               "others/fire-salamander", 7.0, {"back": "#c8300e", "head": "#d8400e", "limb": "#a8240c", "belly": "#ffb030", "mark": "#ffd84a", "mouth": "#3a0a04", "jaw": "#f08020", "eye": "#fff8c0"}, tongues, call="lizard")


def tarasque():
    mane, horn_c = "#8a5a22", "#d8c8a0"
    locks = [tube(f"lock{i}", [[.84 - .03 * (i % 2), .585 + .1 * math.cos(a), .1 * math.sin(a), .04], [.72, .575 + .22 * math.cos(a), .21 * math.sin(a), .035], [.6, .55 + .27 * math.cos(a), .26 * math.sin(a), .008]], (mane, "#a87030", "#6a4218")[i % 3], "neck") for i, a in enumerate(k * 2 * math.pi / 14 for k in range(14))]
    spikes = [spike(f"spike{i}", [x, y, z], [x * 1.12 - .03, y + .2, z * 1.45], .045, horn_c, mirror=z > 0) for i, (x, y, z) in enumerate(((-.43, .66, 0), (-.23, .79, 0), (-.02, .83, 0), (.19, .8, 0), (.39, .7, 0), (-.37, .62, .22), (-.12, .69, .285), (.13, .69, .283), (.36, .62, .226)))]
    return kin("THE TARASQUE (2027-01-01) of Tarascon on the Rhone: a dragon with a LION'S head and mane, an ox's body under a tortoise's SPIKED SHELL, a bear's feet -- six, in the legend -- and a scorpion's tail, which sank boats and ate travellers until Saint Martha tamed it with a hymn and led it into town on her girdle. Carried through Tarascon since 1474, and in Spain on Corpus Christi.",
               "others/giant-tortoise", 2.6, {"shell": "#5a6a2c", "seam": "#2a3014", "ring": "#3a441c", "inner": "#4a5824", "skin": "#a87c3c", "head": "#b8883e", "scale": "#94692e", "beak": "#3a2418", "eye": "#f0c020", "nail": "#2a2018", "wrinkle": "#7a5626"},
               [*locks, *spikes, ell("muzzleT", [.985, .53, 0], [.06, .045, .065], "#d8b070", "head", k=.03), ell("noseT", [1.04, .56, 0], [.018, .018, .028], "#2a1814", "head", k=.006), horn("hornT", [[.89, .625, .04, .018], [.88, .7, .08, .016], [.93, .76, .1, .01], [.98, .775, .1, 0]], horn_c, mirror=True), horn("fangT", [[1.01, .515, .035, .01], [1.02, .48, .038, .007], [1.02, .45, .038, 0]], "#f4ecd4", mirror=True, n=5), ell("earT", [.865, .645, .065], [.018, .035, .02], "#94692e", "head", mirror=True),
                tube("tailT", [[-.48, .34, 0, .09], [-.68, .33, 0, .075], [-.86, .45, 0, .06], [-.93, .64, 0, .048], [-.85, .8, 0, .035]], "#94692e", k=.03), horn("sting", [[-.86, .79, 0, .04], [-.78, .84, 0, .032], [-.7, .8, 0, 0]], "#2a1814", None), *[tube(f"mid{s}", [[0, .38, .28, .1], [.02, .23, .42, .095], [.03, .055, .43, .09]], "#a87c3c", k=.03, mirror=True) for s in "A"]], call="lion")


def carcolh():
    slime, hair = "#6a7a4a", "#4a3a24"; shell = [copy.deepcopy(s) for s in base("others/snail")["sculpt"]["shape"] if s.get("bone") == "shell"]
    for s in shell: map_shape(s, lambda p: [-.0074 + (p[0] + .0074) * 1.5, .004 + (p[1] - .004) * 1.5, p[2] * 1.5], 1.5)
    arms = []
    for i, a in enumerate(math.radians(d) for d in (-62, -38, -14, 14, 38, 62)):
        L = .032 + .008 * (i % 2); P = [[.025, .0035, .0015 * math.sin(a), .0024], [.027 + L * .4 * math.cos(a), .007, L * .42 * math.sin(a), .0021], [.027 + L * .8 * math.cos(a), .0019, L * .85 * math.sin(a), .0016], [.027 + L * 1.3 * math.cos(a + .25), .0012, L * 1.3 * math.sin(a + .25), 0]]
        arms.append(horn(f"arm{i}", P, slime, "head", n=8))
        arms += [spike(f"bristle{i}_{j}", [P[j][0], P[j][1] + .002, P[j][2]], [P[j][0] - .002, P[j][1] + .0052, P[j][2] + .0022 * (-1) ** j], .0005, hair, "head") for j in (1, 2)]
    return kin("LOU CARCOLH (2027-01-01) of Hastingues in Gascony: half serpent, half SNAIL as big as a house, slimy, with long HAIRY TENTACLES that reach out of its cave under the town and draw in whoever comes near; 'the Carcolh will catch you', they tell girls and children there. The shell 1.6 m high.",
               "others/snail", 48.0, {"body": slime, "sole": "#9aa06a", "tent": "#4a5a34", "eye": "#e8d020", "shell": "#5a4a34", "band": "#2a2014", "lip": "#b8a888", "ridge": "#3a2e20"}, [*shell, *arms])


def zaratan():
    sand, green = "#cdb27a", "#5a8a3a"
    palm = lambda i, x, z, h, lean: [tube(f"trunk{i}", [[x, .24, z, .008], [x + lean * .4, .24 + h * .5, z, .006], [x + lean, .24 + h, z, .005]], "#7a5a3a"), *[horn(f"frond{i}_{j}", [[x + lean, .24 + h, z, .006], [x + lean + .045 * math.cos(a), .255 + h, z + .045 * math.sin(a), .007], [x + lean + .085 * math.cos(a), .225 + h, z + .085 * math.sin(a), 0]], ("#3a7a2a", "#4a9034")[j % 2], None, n=5, aspect=2.2) for j, a in enumerate(k * math.pi / 3.5 for k in range(7))]]
    shapes = [ell("beach", [0, .2, 0], [.44, .09, .28], sand, k=.05), ell("meadow", [-.05, .245, .02], [.32, .08, .2], green, k=.04), ell("hill", [-.14, .3, -.04], [.14, .08, .11], "#4a7a32", k=.05), ell("rock", [-.17, .36, -.05], [.05, .05, .045], "#7a766c", k=.015), *palm(0, .2, .08, .17, .04), *palm(1, .26, -.06, .14, .05), *palm(2, .06, .14, .19, -.03), *[ell(f"bush{i}", [x, .3, z], r, c, k=.01) for i, (x, z, r, c) in enumerate(((.12, -.08, .035, "#3a6a2a"), (-.02, -.13, .04, "#4a8034"), (-.26, .07, .038, "#3a6a2a"), (.0, .05, .028, "#6a9a3a")))]]
    for s in shapes:
        if s.get("bone", 0) is None: s.pop("bone")
    return kin("ZARATAN (2027-01-01), the turtle so old and so big that it is taken for an ISLAND: sand, grass, palms and a hill grow on its back, sailors land, light a fire to cook -- and it dives. Sinbad's first voyage, al-Jahiz, Saint Brendan's Jasconius and the bestiary's aspidochelone all tell it; Borges gave it this name. 16 m of it here; it swims, with its island dry.",
               "sea/sea-turtle", 15.0, {"shell": "#5a5a44", "seam": "#3a3a2a", "streak": "#6a7a4a", "shell2": "#5e6a46", "skin": "#5a6a52", "yellow": "#7a8a5a", "eye": "#e8c850"}, shapes, flags={"fly": {"alt": [3.0, 8.0], "speed": [0.5, 1.0], "hz": 0.08}, "swim": True})


def jormungandr():
    spines = [spike(f"spine{i}", [.36 - .055 * i, .062 - .0012 * i, 0], [.325 - .055 * i, .125 - .0035 * i, 0], .016 - .0006 * i, "#9ab8b0", f"seg{min(8, 1 + (i * 55) // 110)}") for i in range(14)]
    return kin("JORMUNGANDR (2027-01-01), the MIDGARD SERPENT, Loki's child, thrown into the sea by Odin, where it grew until it lies round the whole world with its tail in its mouth; Thor hooked it with an ox's head, and at Ragnarok they kill one another. 26 m in the open sea, sea-green over black, a ridge of spines, two swept horns, a beard of weed.",
               "sea/moray", 22.0, {"body": "#1e4a48", "back": "#0e2a30", "pale": "#5a8a78", "fin": "#2a6a60", "mouth": "#7a1a1a"}, [*spines, horn("hornJ", [[.45, .055, .024, .013], [.39, .085, .05, .011], [.31, .1, .07, .007], [.25, .125, .075, 0]], "#c8c0a0", None, mirror=True), *[horn(f"beard{i}", [[.52 - .03 * i, -.045, z, .006], [.5 - .03 * i, -.085, z * 1.3, .005], [.45 - .03 * i, -.12, z * 1.5, 0]], "#3a6a3a", "jaw", mirror=True, n=5) for i, z in enumerate((.01, .016, .02))]], eyes_of("sea/moray", r=.0125, iris="#f0d030"), flags={"fly": {"alt": [4.0, 9.0], "speed": [1.5, 3.0], "hz": 0.12}})


def tidy_bone(d):
    """no bone named: the body's"""
    for s in d.get("sculpt", {}).get("shape", []):
        if s.get("bone", 0) is None: s.pop("bone")
    return d


def leviathan():
    plates = [fin(f"plate{i}", [[x + .24, y - .05, 0], [x - .24, y - .06, 0]], [[x + .14, y + h * .6, 0], [x - .1, y + h, 0], [x - .3, y + h * .35, 0]], "#2a5a50", b, .09, face=[0, 0, 1]) for i, (x, y, h, b) in enumerate(((1.5, .5, .45, "chest"), (1.0, .55, .6, "chest"), (.45, .58, .7, None), (-.1, .58, .7, None), (-.65, .52, .62, None), (-1.2, .42, .55, None), (-2.0, .32, .48, "caud1"), (-2.9, .2, .4, "caud2")))]
    return kin("LEVIATHAN (2027-01-01) of the Book of Job and the Psalms, older still as Lotan of Ugarit, the fleeing serpent: 'his scales are his pride, shut up together as with a close seal ... out of his nostrils goeth SMOKE ... he maketh the deep to boil like a pot'. No hook draws him out. Some 18 m: plated, ridge-backed, horned, with a mouthful of teeth and eyes like the eyelids of the morning.",
               "sea/mosasaurus", 1.55, {"back": "#16382f", "head": "#1a4038", "chin": "#9ab08a", "belly": "#8aa27c", "limb": "#14322a", "spot": "#0e2620", "bar": "#0c201a", "mouth": "#a8301a", "eye": "#ff9a1a"}, [*plates, horn("hornL", [[2.95, .36, .15, .09], [2.6, .6, .3, .08], [2.2, .72, .42, .05], [1.85, .9, .46, 0]], "#b8ac88", mirror=True), horn("noseHorn", [[3.8, .22, 0, .07], [3.86, .42, 0, .05], [3.8, .58, 0, 0]], "#b8ac88", n=6), fin("frill", [[2.75, .25, .22], [2.7, -.12, .24]], [[2.35, .55, .62], [2.15, .2, .78], [2.25, -.2, .68]], "#2a6a5a", "head", .05, mirror=True, face=[.8, 0, .6])])


def cetus():
    return kin("CETUS (2027-01-01), the sea monster that Poseidon sent against Ethiopia and from which Perseus freed ANDROMEDA; Heracles killed another at Troy. Greek and Roman artists gave it a long hound's or boar's muzzle, long EARS, a crest, a beard of fins and a coiling fish's tail; early Christians painted it as Jonah's whale, and it stands in the sky as the Whale. 9 m, blue-green.",
               "sea/mosasaurus", 0.85, {"back": "#2a6a8a", "head": "#34789a", "chin": "#e0d8b8", "belly": "#d8d0a8", "limb": "#2a8a90", "spot": "#1e5272", "bar": "#1a4a68", "mouth": "#a83a30", "eye": "#f0d040"},
               [fin("earC", [[2.78, .3, .17], [2.62, .22, .2]], [[2.62, .75, .38], [2.3, .98, .5], [2.25, .6, .42]], "#3a8aa8", "head", .05, mirror=True, face=[.6, .2, .8]), *[fin(f"crest{i}", [[x + .2, y - .05, 0], [x - .2, y - .07, 0]], [[x - .02, y + h, 0], [x - .32, y + h * .8, 0]], "#d86a3a", b, .05, face=[0, 0, 1]) for i, (x, y, h, b) in enumerate(((2.35, .36, .4, "nape"), (1.9, .46, .5, "nape"), (1.4, .5, .5, "chest"), (.85, .55, .45, "chest"), (.3, .56, .4, None), (-.3, .54, .36, None), (-.9, .46, .32, None)))], ell("muzzleC", [4.1, .16, 0], [.22, .19, .2], "#34789a", "head", k=.1), horn("tuskC", [[3.95, .02, .13, .05], [4.05, .18, .24, .045], [4.02, .4, .28, 0]], "#f4ecd4", mirror=True, n=6), *[fin(f"barbel{i}", [[3.5 - .35 * i, -.06, .1], [3.3 - .35 * i, -.07, .1]], [[3.35 - .35 * i, -.45, .16], [3.15 - .35 * i, -.38, .15]], "#d86a3a", "head", .04, mirror=True, face=[0, 0, 1]) for i in range(3)]])


def apophis():
    gold = "#d8a430"
    return kin("APOPHIS (2027-01-01), Apep, the serpent of CHAOS and darkness in Egypt, who lies in wait for the sun's boat every night in the seventh hour and is cut to pieces every night by Set and the great cat of Heliopolis; an eclipse is the moment he wins, and priests trod on, burnt and stabbed his wax image. 14 m, night-black and blood-red, with the painters' gold bands.",
               "others/python", 4.0, {"body": "#1c1418", "head": "#26181c", "belly": "#8a2a20", "chin": "#a83a28", "mark": "#a8281c", "fill": "#3a1014", "pale": gold, "mouth": "#c82a1a", "tongue": "#e83a1a", "eye": "#ffd020"}, [horn("browA", [[1.735, .036, .022, .0055], [1.7, .05, .034, .005], [1.655, .058, .04, 0]], gold, mirror=True, n=6), horn("fangA", [[1.745, .012, .016, .003], [1.748, .0, .017, .0024], [1.744, -.01, .017, 0]], "#f4ecd4", mirror=True, n=5)], eyes_of("others/python", r=.0082), "snake")


# ---- MANY HEADS: the hydra's ------------------------------------------------------------------------------------------
HY = base("monsters/hydra"); ROOT_A = (1.15, 1.8)          # (where its middle neck A leaves the body)


def neck(name, f, z0, z1, keep=None, lift=0.0):
    """the hydra's middle neck again under `name`: f of its size from the root, leaning from z0 at the root to z1 at the head, all of it
    `lift` higher -> (rig extras, shapes, eyes); keep: a test on a shape's id, for a head of another kind"""
    ren = lambda v: v.replace("neckA", name) if isinstance(v, str) else [ren(x) for x in v] if isinstance(v, list) else {k: ren(x) for k, x in v.items()} if isinstance(v, dict) else v
    root = ROOT_A; cx, cy, a0, a1 = 2.3, 1.8, 3.1416, 1.2708
    def P(p):
        a = math.atan2(p[1] - cy, p[0] - cx); a = a if a > -1.5708 else a + 2 * math.pi; t = max(0, min(1, (a0 - a) / (a0 - a1)))
        return [root[0] + (p[0] - root[0]) * f, root[1] + lift + (p[1] - root[1]) * f, p[2] * f + z0 + (z1 - z0) * t]
    ex = []
    for e in HY["extras"]:
        e = ren(copy.deepcopy(e)); raw = e.get("raw")
        if name not in (e.get("id") or raw["id"]): continue
        if raw: raw["pos"] = [v * f for v in raw["pos"]]; raw["size"] = {k: v * f for k, v in raw["size"].items()}
        else: A = e["arc"]; A.update({k: A[k] * f for k in ("R", "r1", "r2", "tuft")}, c=[root[0] + (cx - root[0]) * f, cy + lift], z=z0, zEnd=z1, phase=round(z1 * 2.1 + f * 3, 2), speed=.28 + .03 * (len(name) + ord(name[-1])) % .1)
        ex.append(e)
    sh = []
    for s in HY["sculpt"]["shape"]:
        if "neckA" in s["id"] and (not keep or keep(s["id"])): s = ren(copy.deepcopy(s)); map_shape(s, P, f); sh.append(s)
    ey = []
    for e in HY["sculpt"]["eyes"]:
        if "neckA" in e["bone"]: e = ren(copy.deepcopy(e)); e["at"], e["from"], e["r"] = P(e["at"]), P(e["from"]), e["r"] * f; ey.append(e)
    return ex, sh, ey, P


def many(about, size, colors, necks, shapes=(), keep=None, eye=None, **k):
    """a hydra with these necks [(f, z0, z1, lift), ..] in place of its own three"""
    old = [s["id"] for s in HY["sculpt"]["shape"] if re.match("neck[ABC]", s["id"])]; ex, sh, ey, heads = [], [], [], []
    for i, n in enumerate(necks):
        a, b, c, P = neck("neck" + "DEFGHIJKL"[i], *n[:3], keep, n[3] if len(n) > 3 else 0); ex += a; sh += b; ey += c; heads.append(("neck" + "DEFGHIJKL"[i] + "Tuft", P, n[0]))
    if eye: ey = [{**e, "iris": eye} for e in ey]
    extra = shapes(heads) if callable(shapes) else shapes
    return tidy_bone(kin(about, "monsters/hydra", size, colors, [*gone(*old), *sh, *extra], None if keep else ey, "dragon", extras=ex + [e for e in HY["extras"] if not re.match("neck[ABC]", e.get("id") or e["raw"]["id"])]))


def wings(mem, arm, k=1.0):
    """a dragon's pair of bat's wings, raised, from the hydra's shoulders"""
    o = (.45, 1.95, .3); Q = lambda x, y, z: [o[0] + x * k, o[1] + y * k, o[2] + z * k]; w = Q(-.25, 1.15, .95); tips = [Q(-.1, 2.3, 2.3), Q(-1.1, 1.9, 2.35), Q(-1.8, 1.15, 1.95), Q(-1.9, .45, 1.2)]
    mid = lambda a, b, s: [(a[i] + b[i]) / 2 * (1 - s) + w[i] * s for i in range(3)]; edge = [tips[0]]
    for a, b in zip(tips, tips[1:]): edge += [mid(a, b, .22), b]
    return [tube("wArm", [[*o, .14 * k], [*w, .09 * k]], arm, mirror=True, k=.04), *[tube(f"wRay{i}", [[*w, .07 * k], [*mid(w, t, 0), .05 * k], [*t, .012]], arm, mirror=True) for i, t in enumerate(tips)], spike("wThumb", w, [w[0] + .25 * k, w[1] + .22 * k, w[2]], .05 * k, "#e0d8b8", mirror=True), fin("wWeb", [list(w), list(o)], [*edge, Q(-1.05, .05, .15)], mem, None, .035, mirror=True, face=[.55, .25, .8])]


def tails(zs):
    """more tails beside the hydra's own, fanned out, each ending at z"""
    T = [s for s in HY["sculpt"]["shape"] if s["id"] in ("tail", "tailV")]; out = []
    for i, z in enumerate(zs):
        for s in T: q = copy.deepcopy(s); map_shape(q, lambda p: [p[0] + .12 * abs(z) * max(0, (-1.2 - p[0]) / 2), p[1] * (1 - .06 * (i % 2)), p[2] + z * (max(0, (-1.0 - p[0])) / 2.2) ** .8 + .12 * z], .74); out.append({**q, "id": f"{s['id']}{i + 2}"})
    return out


def tiamat():
    return many("TIAMAT (2027-01-01), the salt SEA of Babylon's creation poem Enuma Elish, mother of the first gods, who rose against them as a dragon at the head of eleven monsters; Marduk split her in two 'like a dried fish' and made heaven and earth of the halves, and the Tigris and Euphrates of her eyes. No text counts her heads; the one great horned head here is the dragon-killing scenes', the five are a game's of 1975. Sea-blue, WINGED, finned, 2.9 m at the back.",
                1.25, {"body": "#1e5a7a", "front": "#2a6e8e", "leg": "#1a4c68", "foot": "#123448", "tail": "#1e5a7a", "head": "#2a7494", "belly": "#a8ccc0", "spine": "#3aa0a0", "horn": "#d8c890", "hornTip": "#7a5a2a"}, [(1.35, 0, 0)],
                [*wings("#3a8a9a", "#1a4c68", .95), *[fin(f"sail{i}", [[x + .14, y - .05, 0], [x - .14, y - .05, 0]], [[x, y + .42, 0], [x - .25, y + .36, 0]], "#3aa0a0", b, .04, face=[0, 0, 1]) for i, (x, y, b) in enumerate(((-1.7, 1.7, "tail"), (-2.1, 1.55, "tail"), (-2.5, 1.36, "tail"), (-2.85, 1.12, "tail")))]], eye="#f8e860")


def yamata():
    moss = [ell(f"moss{i}", [x, y, z], r, c, k=.05) for i, (x, y, z, r, c) in enumerate(((-.3, 1.96, .22, [.4, .14, .26], "#4a7a34"), (.25, 1.94, -.25, [.34, .14, .24], "#5a8a3a"), (-.85, 1.9, -.15, [.34, .12, .28], "#4a7a34")))]
    tree = lambda i, x, z, h: [tube(f"cedar{i}", [[x, 1.9, z, .05], [x - .04, 1.95 + h, z, .03]], "#5a3e28"), *[spike(f"needles{i}_{j}", [x - .02, 2.05 + h * (.25 + .28 * j), z], [x - .03, 2.05 + h * (.72 + .3 * j), z], .24 - .055 * j, "#2a5a30") for j in range(3)]]
    return many("YAMATA NO OROCHI (2027-01-01), the serpent of EIGHT HEADS and EIGHT TAILS, as long as eight valleys and eight hills, moss and cedars on its back, eyes red as winter cherries: it came each year for a daughter at the river Hi in Izumo, until the storm god Susanoo made it drunk from eight vats of sake, cut it up, and found in a tail the sword KUSANAGI, which is Japan's regalia still (Kojiki, 712).",
                1.15, {"body": "#3a5a3e", "front": "#44684a", "leg": "#304a34", "foot": "#24382a", "tail": "#3a5a3e", "head": "#4a6e4a", "belly": "#b8563a", "spine": "#6a2a20", "horn": "#d8ccb0"}, [(s * 0 + f, s * z0, s * z1, l) for f, z0, z1, l in ((1.22, .1, .48, .05), (1.05, .2, 1.3, .0), (.9, .32, 2.1, -.05), (.72, .22, .78, -.22)) for s in (1, -1)], [*moss, *tree(0, -.15, .1, .6), *tree(1, -.65, -.16, .5), *tree(2, .3, -.3, .42), *tails((-.35, .5, -1.0, 1.15, -1.65, 1.8, -2.3))], eye="#e8281a")


def xiangliu():
    skin, hair = "#d8a878", "#16120e"
    def faces(heads):
        out = []
        for i, (b, P, f) in enumerate(heads):
            E = lambda id, c, r, col, **k: ell(f"{id}{i}", P(c), [v * f for v in r], col, b, **k)
            out += [E("skull", [2.78, 3.02, 0], [.2, .25, .19], skin, k=.05), E("jaw", [2.86, 2.84, 0], [.15, .14, .14], skin, k=.05), E("nose", [2.99, 2.98, 0], [.045, .06, .035], skin, k=.02), E("hair", [2.72, 3.1, 0], [.21, .22, .2], hair, k=.01), E("knot", [2.68, 3.36, 0], [.09, .1, .09], hair, k=.02), E("lips", [2.99, 2.855, 0], [.02, .016, .05], "#a83a30", k=.004)]
            out += [E(f"{n}{s}", [x, y, z * s], r, c, k=.003) for s in (1, -1) for n, x, y, z, r, c in (("white", 2.945, 3.045, .075, [.022, .02, .032], "#f4f0e4"), ("irisM", 2.963, 3.045, .078, [.01, .016, .014], "#1a1008"), ("browM", 2.95, 3.095, .08, [.02, .01, .045], hair), ("earM", 2.77, 2.99, .19, [.035, .06, .018], skin))]
            out.append(tube(f"beard{i}", [[*P([2.96, 2.78, 0]), .05 * f], [*P([2.99, 2.62, 0]), .035 * f], [*P([2.96, 2.44, 0]), .006]], hair, b))
        return out
    return many("XIANGLIU (2027-01-01), the minister of the flood god Gonggong in the Classic of Mountains and Seas: a green SNAKE WITH NINE HUMAN HEADS that feeds on nine mountains at once; whatever it touches turns to poisoned marsh. Yu the Great killed it, and its blood so soured the ground that no grain grew, until he dug it out three times and raised the terraces of the gods there. Here on the hydra's four feet.",
                1.05, {"body": "#2e6a4e", "front": "#3a7a58", "leg": "#285a44", "foot": "#1e4434", "tail": "#2e6a4e", "head": skin, "belly": "#c8b878", "spine": "#1e4a3a"}, [(1.3, 0, 0, .05), *[(f, s * z0, s * z1, l) for f, z0, z1, l in ((1.12, .14, .62, .05), (1.0, .24, 1.25, 0), (.84, .32, 1.85, -.08), (.68, .2, .85, -.25)) for s in (1, -1)]], faces, keep=lambda i: re.search(r"N\d|T\d|sp\d", i) and "Tooth" not in i)


def balaur():
    return many("BALAUR (2027-01-01), the dragon of ROMANIAN tales, with three, seven or twelve heads, fins, feet and wings like a serpent's that has grown them: he steals the king's daughter, the sun or the waters, lives in a castle on the other shore, and the prince Fat-Frumos cuts his heads off one by one. Seven of them here, in the green and gold of icon painting.",
                1.15, {"body": "#4a6a24", "front": "#5a7c2c", "leg": "#3e5a20", "foot": "#2c4018", "tail": "#4a6a24", "head": "#6a8a2e", "belly": "#e0b848", "spine": "#c0402a", "horn": "#e8dcb8", "hornTip": "#8a3a1e"}, [(1.3, 0, 0, .05), *[(f, s * z0, s * z1, l) for f, z0, z1, l in ((1.1, .16, .72, .02), (.95, .28, 1.45, -.05), (.74, .2, .8, -.22)) for s in (1, -1)]], wings("#c0603a", "#3e5a20", 1.0), eye="#ffce2a")


def alebrije():
    dots = []; pal = ("#ffe23a", "#3af0d0", "#ffffff", "#ff7a1a", "#3a6aff")
    B = base("monsters/griffin"); S = {s["id"]: s for s in B["sculpt"]["shape"]}
    bright = {"chest": "#e8288a", "withers": "#e8288a", "loin": "#7a2ad8", "rump": "#1aa8e8", "belly": "#ffd02a", "scapula": "#ff6a1a", "arm": "#ff6a1a", "forearm": "#18b88a", "thigh": "#18b88a", "gaskin": "#e8288a", "neck": "#ff6a1a"}
    for i in range(26):
        x = .42 - .038 * i; a = i * 1.9; y, z = .86 + .165 * math.cos(a), .165 * math.sin(a)
        dots.append(ell(f"dot{i}", [x, y, z], .03 + .008 * (i % 3), pal[i % 5], k=.004))
    return kin("ALEBRIJE (2027-01-01): the dream beast that the Mexico City papier-mache maker Pedro Linares saw in a fever in 1936, walking in a wood and crying 'alebrijes!' -- donkeys with butterfly wings, roosters with bull's horns -- and made ever after; the carvers of Arrazola and San Martin Tilcajete in Oaxaca cut them from copal wood, and giant ones parade in the capital each October. A winged, horned cat with an eagle's head, every limb another colour, dotted all over.",
               "monsters/griffin", 0.8, {**tint("monsters/griffin", "#c81a7a", "#ffe23a", eye="#18e0d0"), "body": "#e8288a", "head": "#1ac8b0", "leg": "#18b88a", "tail": "#7a2ad8", "white": "#ffe23a", "cream": "#ff9a2a", "pale": "#3a8aff", "maneF": "#7a2ad8", "mane": "#3a4aff", "maneD": "#c81a7a"},
               [*[{"id": i, "color": c} for i, c in bright.items() if i in S], *dots, horn("hornA", [[.9, 1.24, .05, .022], [.88, 1.34, .1, .02], [.94, 1.43, .13, .012], [1.0, 1.45, .12, 0]], "#ffe23a", mirror=True)], call=None)


BEASTS = {"orthrus": orthrus, "fenrir": fenrir, "garmr": garmr, "kelpie": kelpie, "airavata": airavata, "jade-rabbit": jade_rabbit, "raiju": raiju, "almiraj": almiraj, "jackalope": jackalope, "golden-hind": golden_hind, "ammit": ammit, "stymphalian-bird": stymphalian, "hamsa": hamsa, "bennu": bennu, "roc": roc, "thunderbird": thunderbird, "alicanto": alicanto, "cockatrice": cockatrice, "basilisk": basilisk,
          "salamander": flame_spirit, "tarasque": tarasque, "carcolh": carcolh, "zaratan": zaratan, "jormungandr": jormungandr, "leviathan": leviathan, "cetus": cetus, "apophis": apophis, "tiamat": tiamat, "yamata-no-orochi": yamata, "xiangliu": xiangliu, "balaur": balaur, "alebrije": alebrije}

if __name__ == "__main__":
    publish({k: (lambda f=f: tidy_bone(f())) for k, f in BEASTS.items()}, sys.argv[1:], "taweret")
